#!/usr/bin/env python3
"""Characterize a whole standard-cell library: status, plan and run, stages S1-S7.

The one command of docs/Library_Characterization.md. It works out what each cell
still needs and runs only that, with the stage tools:

  S1  inventory      async cells, flip-flop pairs (PowerConfig/flip_flops.yml),
                     unpaired flip-flops in use, exemptions
  S2  testbenches    gen_tst_schematic.py --cells (async) / --ff-cells (pairs)
  S3-S5 async        characterize_cells.py (SPICE, fit, leakage, re-fit);
                     cells calibrated before leakage existed: leakage + re-fit
  S6  flip-flops     characterize_ff.py --pair, gated twin first
  S7  documents      flip_flops.py --doc

    vy characterize_library.py --status          # what is done, stale, to do (no runs)
    vy characterize_library.py --plan            # what a run would do
    vy characterize_library.py                   # do it
    vy characterize_library.py --stages S6,S7    # only some stages
    vy characterize_library.py --redo            # also re-run stale cells

Hand calibrations are kept: a flip-flop pair calibrated by hand reports
"calibrated (hand)" and is re-checked only with --redo, which writes
spice_calibration.auto.yml beside the hand file. The report goes to the
terminal and to PowerConfig/library_status.yml.
"""
from __future__ import annotations

import run_watch
run_watch.install()      # reports repeated reads and slow steps: docs/run_watch.md
import argparse
import subprocess
import sys
import time
from pathlib import Path
from lib.folders import local
from string import Template

import yaml

_SIMLIB = Path(__file__).resolve().parent
sys.path.insert(0, str(_SIMLIB))
POWER_CONFIG = _SIMLIB / 'PowerConfig'
STATUS_FILE = POWER_CONFIG / 'library_status.yml'
STAGES = ['S2', 'S3', 'S4', 'S5', 'S6', 'S7']

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

_ROW = '  $a  $b  $c  $d  $e\n'
_HEAD = '\n$title\n'
_SUMMARY = ('\n$n_async async cells: $a_ok calibrated, $a_leak need leakage, $a_stale stale, '
            '$a_todo to do, $a_blk blocked, $a_def deferred or exempt, $a_none without a testbench\n'
            '$n_pairs flip-flop pairs: $p_ok calibrated, $p_stale stale, $p_todo to do, '
            '$p_model need a Verilog model\n'
            '$n_unpaired flip-flops in use without a pair (docs/FlipFlopDev.md); '
            '$n_exempt exempt designs/blocks\n')


def _vy() -> str:
    return sys.executable


def _rd(path: Path) -> dict:
    return (yaml.safe_load(path.read_text()) or {}) if path.exists() else {}


# ── S1: status ─────────────────────────────────────────────────────────────────

def async_status() -> list[dict]:
    """characterize_cells.cell_status() plus leakage: a calibrated cell
    without leakage_w still has leakage inside its energies."""
    import characterize_cells as cc
    shared = _rd(POWER_CONFIG / '_cell_capacitances.yml')
    rows = cc.cell_status()
    for r in rows:
        ent = shared.get(r['cell']) or shared.get(r['cell'].removeprefix('DG_')) or {}
        r['leakage'] = bool(ent.get('leakage_w'))
        if r['state'] == 'calibrated' and not r['leakage']:
            r['state'] = 'needs leakage'
    return rows


def pair_status(cfg: dict) -> list[dict]:
    """One row per allowed pair: models, testbenches, calibration."""
    import characterize_ff as cf
    import gen_tst_schematic as g
    from lib import flip_flops as ff
    shared = _rd(POWER_CONFIG / '_cell_capacitances.yml')
    sch_dir = local(_rd(_SIMLIB / 'tst_schematics.yml')['sch_dir'])
    rows = []
    for pair in ff.registry().get('pairs') or []:
        row = {'pair': f"{pair['ungated']['cell']} / {pair['gated']['cell']}",
               'ungated': pair['ungated']['cell'], 'state': 'calibrated', 'notes': []}
        rows.append(row)
        problems, hand, missing_tb, stale = [], False, [], []
        for side in ('gated', 'ungated'):
            c = pair[side]
            cell, tb = c['cell'], c.get('testbench')
            problems += [f'{cell}: {p}' for p in cf.model_problems(cell, side == 'gated', cfg)]
            if not tb or not (sch_dir / f'{tb}.sch').exists():
                missing_tb.append(tb or f'TST_{cell.removeprefix("DG_")}')
            calib = _rd(POWER_CONFIG / str(tb) / 'spice_calibration.yml')
            ent = shared.get(cell) or {}
            done = bool(calib.get('windows')) and 'STATE' in (ent.get('capacitances_f') or {}) \
                and bool(ent.get('leakage_w'))
            if not done:
                row['state'] = 'to do'
                continue
            if not calib.get('generated'):
                hand = True
            src = calib.get('source') or {}
            if src.get('model_sha') and src['model_sha'] != cf.model_sha(cell, cfg):
                stale.append(f'{cell} model changed')
            elif calib.get('generated') and not src.get('model_sha'):
                stale.append(f'{cell}: no record of the model it was calibrated from')
            sym = g.cell_symbol(cell)
            sch = g.LIB_ROOT / str(sym or '').replace('/sym/', '/sch/').replace('.sym', '.sch')
            cal_path = POWER_CONFIG / str(tb) / 'spice_calibration.yml'
            if sym and sch.is_file() and sch.stat().st_mtime > cal_path.stat().st_mtime:
                stale.append(f'{sch.name} changed')
        if problems:
            row['state'] = 'needs model'
            row['notes'] += problems
        elif row['state'] == 'calibrated' and stale:
            row['state'] = 'STALE'
            row['notes'] += stale
        elif row['state'] == 'calibrated' and hand:
            row['state'] = 'calibrated (hand)'
        if missing_tb:
            row['notes'].append('testbench to generate: ' + ', '.join(missing_tb))
        row['missing_tb'] = missing_tb
    return rows


def status(cfg: dict) -> dict:
    from lib import flip_flops as ff
    use, allowed = ff.usage(), ff.allowed_cells()
    unpaired = sorted((c for c in use if c not in allowed and ff.kind_of(c) == 'flip-flop'),
                      key=lambda c: -len(use[c]))
    return {'date': time.strftime('%Y-%m-%d %H:%M'), 'async': async_status(),
            'pairs': pair_status(cfg),
            'unpaired_flip_flops': {c: len(use[c]) for c in unpaired},
            'exempt': ff.exempt_modules()}


def report(st: dict) -> str:
    out = setTmplt(_HEAD, dict(title='Async cells (S2-S5)'))
    rows = st['async']
    w = [max(len(str(r[k])) for r in rows + [{'cell': 'cell', 'tb': 'testbench', 'model': 'model',
                                                  'state': 'state'}]) for k in ('cell', 'tb', 'model', 'state')]
    for r in [{'cell': 'cell', 'tb': 'testbench', 'model': 'model', 'state': 'state', 'note': 'note'}] + rows:
        if r['state'] == 'calibrated' and r is not rows[0] and r['cell'] != 'cell':
            continue          # calibrated cells: in the counts only
        out += setTmplt(_ROW, dict(a=str(r['cell']).ljust(w[0]), b=str(r['tb']).ljust(w[1]),
                                   c=str(r['model']).ljust(w[2]), d=str(r['state']).ljust(w[3]),
                                   e=r.get('note', '')))
    out += setTmplt(_HEAD, dict(title='Flip-flop pairs (S2, S6)'))
    for r in st['pairs']:
        out += setTmplt(_ROW, dict(a=r['pair'].ljust(28), b=r['state'].ljust(18), c='', d='',
                                   e='; '.join(r['notes'])))
    if st['unpaired_flip_flops']:
        out += setTmplt(_HEAD, dict(title='Flip-flops in use without a pair (S1; docs/FlipFlopDev.md)'))
        out += '  ' + ', '.join(f'{c} ({n})' for c, n in st['unpaired_flip_flops'].items()) + '\n'
    cnt = lambda rows, s: sum(r['state'] == s for r in rows)
    a, p = st['async'], st['pairs']
    out += setTmplt(_SUMMARY, dict(
        n_async=len(a), a_ok=cnt(a, 'calibrated'), a_leak=cnt(a, 'needs leakage'),
        a_stale=cnt(a, 'STALE'), a_todo=cnt(a, 'to do'), a_blk=cnt(a, 'blocked'),
        a_def=cnt(a, 'deferred') + cnt(a, 'exempt'),
        a_none=cnt(a, 'no testbench'), n_pairs=len(p),
        p_ok=cnt(p, 'calibrated') + cnt(p, 'calibrated (hand)'), p_stale=cnt(p, 'STALE'),
        p_todo=cnt(p, 'to do'), p_model=cnt(p, 'needs model'),
        n_unpaired=len(st['unpaired_flip_flops']), n_exempt=len(st['exempt'])))
    return out


# ── Plan and run ───────────────────────────────────────────────────────────────

def plan(st: dict, redo: bool) -> list[tuple[str, str, list[str]]]:
    """[(stage, description, command)] for what is missing (and stale, with redo)."""
    import gen_tst_schematic as g
    steps = []
    sch_dir = local(_rd(_SIMLIB / 'tst_schematics.yml')['sch_dir'])
    # S2: async testbenches for cells that have none yet; flip-flop testbenches of pairs.
    new_async = [r['cell'] for r in st['async'] if r['state'] == 'to do' and r['tb'] != '-'
                 and r['cell'] not in g.EXISTING_TESTBENCHES
                 and not (sch_dir / f"{r['tb']}.sch").exists()]
    if new_async:
        steps.append(('S2', f'async testbenches for {len(new_async)} cells',
                      [_vy(), 'gen_tst_schematic.py', '--cells', *new_async]))
    ff_tb = [f"DG_{tb.removeprefix('TST_')}" for r in st['pairs'] if r['state'] != 'needs model'
             for tb in r.get('missing_tb') or []]
    if ff_tb:
        steps.append(('S2', f'flip-flop testbenches {", ".join(ff_tb)}',
                      [_vy(), 'gen_tst_schematic.py', '--ff-cells', *ff_tb]))
    # S3-S5: async cells to calibrate (SPICE, fit, leakage, re-fit).
    todo = [r['tb'] for r in st['async']
            if r['tb'] != '-' and (r['state'] == 'to do' or (redo and r['state'] == 'STALE'))]
    if todo:
        steps.append(('S3', f'async SPICE + fit + leakage for {len(todo)} cells',
                      [_vy(), 'characterize_cells.py', *todo]))
    # S4/S5: calibrated before leakage: leakage, then the same fit again from the raw.
    for r in st['async']:
        if r['state'] == 'needs leakage':
            spec = _rd(POWER_CONFIG / r['tb'] / 'power_classes.yml')
            fit = '--toggle' if spec.get('model') == 'toggle' else '--apply'
            steps.append(('S4', f"leakage for {r['cell']}",
                          [_vy(), 'characterize_leakage.py', r['tb'], '--apply']))
            steps.append(('S5', f"re-fit {r['cell']} without leakage",
                          [_vy(), 'characterize_cell_power.py', '--top', r['tb'], fit]))
    # S6: flip-flop pairs.
    for r in st['pairs']:
        if r['state'] == 'to do' or (redo and r['state'] in ('STALE', 'calibrated (hand)')):
            steps.append(('S6', f"calibrate pair {r['pair']}",
                          [_vy(), 'characterize_ff.py', '--pair', r['ungated']]))
    steps.append(('S7', 'flip-flop tables in docs/Flip_Flops.md', [_vy(), 'flip_flops.py', '--doc']))
    return steps


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--status', action='store_true', help='report only')
    ap.add_argument('--plan', action='store_true', help='report and list what a run would do')
    ap.add_argument('--stages', help=f'comma-separated subset of {",".join(STAGES)}')
    ap.add_argument('--redo', action='store_true', help='also re-run stale cells and hand-calibrated pairs')
    args = ap.parse_args()
    import characterize_ff as cf
    cfg = cf.load_config()
    st = status(cfg)
    print(report(st), end='')
    if args.status:
        _write_status(st)
        return
    steps = plan(st, args.redo)
    if args.stages:
        want = {s.strip().upper() for s in args.stages.split(',')}
        # S3 runs S4 and S5 for new cells too; selecting any of them selects it.
        steps = [s for s in steps if s[0] in want or (s[0] == 'S3' and want & {'S4', 'S5'})]
    print('\nPlan:' if steps else '\nNothing to do.')
    for stage, desc, cmd in steps:
        print(f'  {stage}  {desc}\n        {" ".join(Path(c).name if i == 0 else c for i, c in enumerate(cmd))}')
    if args.plan:
        return
    results = []
    for stage, desc, cmd in steps:
        print(f'\n=== {stage}: {desc} ===', flush=True)
        r = subprocess.run(cmd, cwd=str(_SIMLIB))
        results.append((stage, desc, r.returncode))
    print('\n=== run summary ===')
    for stage, desc, rc in results:
        print(f"  {'OK  ' if rc == 0 else 'FAIL'}  {stage}  {desc}")
    st = status(cfg)
    print(report(st), end='')
    _write_status(st)


def _write_status(st: dict) -> None:
    from lib.glbls import wrt_yml
    wrt_yml(str(STATUS_FILE), st)
    print(f'\n[characterize_library] status written to {STATUS_FILE.relative_to(_SIMLIB)}')


if __name__ == '__main__':
    main()
