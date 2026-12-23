#!/usr/bin/env python3
"""The cell inventory (docs/Library_Characterization.md S1): is every library cell
characterized on its own circuit?

    vy cell_inventory.py              # summary, and the cells still to do
    vy cell_inventory.py --all        # every cell
    vy cell_inventory.py SE2DIFFb_1X2 # one cell
    vy cell_inventory.py --backfill   # record characterized_on in _cell_capacitances.yml
    vy cell_inventory.py --md         # write docs/CELL_COVERAGE.md
    vy cell_inventory.py --same-circuit D_FF_3X2 TDR_5X2   # the same circuit as the cell their model was measured on?
    vy cell_inventory.py --same-circuit --apply             # every such cell; record the same ones
    vy cell_inventory.py --vs-gate-table TST_S2DIFF_1X2   # its energies against the gate table
    vy cell_inventory.py --variants   # cells sharing a model: do their numbers agree (25 %)?

A cell is covered when a testbench in km_tb_lib characterizes its own circuit,
exempt when PowerConfig/cell_exemptions.yml says why not, and otherwise to do.
See lib/cell_inventory.py.
"""
from __future__ import annotations

import run_watch
run_watch.install()      # reports repeated reads and slow steps: docs/run_watch.md
import argparse
import sys
from collections import Counter
from pathlib import Path
from string import Template

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import cell_inventory as ci  # noqa: E402

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

ROW = '$cell  $lib  $model  $circuit  designs=$designs  $status  $detail'
VAR_ROW = '$model  $cell  vs $ref  $figure  $value  vs $ref_value  $rel  $verdict'


def show(rows: dict[str, dict]) -> None:
    for c, r in rows.items():
        detail = ', '.join(r['testbenches']) if r['status'] == 'covered' else r['note']
        if r['numbers_from'] and r['numbers_from'] != c:
            detail += f"; numbers measured on {r['numbers_from']}"
        print(setTmplt(ROW, {'cell': f'{c:18s}', 'lib': f"{r['lib']:9s}",
                             'model': f"{r['model']:18s}", 'circuit': f"{r['circuit'] or '-':5s}",
                             'designs': f"{r['designs']:<3d}", 'status': f"{r['status']:7s}",
                             'detail': detail}))


MD = '''# $title

$intro
| Status | Cells | Uses in designs |
|---|---|---|
$summary

## $todo_head ($n_todo cells)

$todo_note
| Cell | Library | Model | Kind | Uses | Why |
|---|---|---|---|---|---|
$todo

## $deferred_head ($n_deferred cells)

| Cell | Library | Model | Kind | Uses | Reason |
|---|---|---|---|---|---|
$deferred

## $exempt_head ($n_exempt cells)

| Cell | Library | Model | Uses | Reason |
|---|---|---|---|---|
$exempt

## $covered_head ($n_covered cells)

$covered_note
| Cell | Library | Model | Kind | Uses | Testbench | Numbers from |
|---|---|---|---|---|---|---|
$covered
'''
SUM_ROW = '| $status | $n | $uses |'
TODO_ROW = '| **$cell** | $lib | $model | $kind | $uses | $why |'
EXEMPT_ROW = '| $cell | $lib | $model | $uses | $why |'
COV_ROW = '| $cell | $lib | $model | $kind | $uses | $tbs | $frm |'


def write_md(inv: dict[str, dict], path: Path) -> None:
    """docs/CELL_COVERAGE.md: the cells characterized and those not, the latter first."""
    import yaml
    text = yaml.safe_load(ci.COVERAGE_TEXT.read_text())
    by = lambda st: sorted(((c, r) for c, r in inv.items() if r['status'] == st),
                           key=lambda cr: (-cr[1]['designs'], cr[0]))
    base = lambda c, r: {'cell': c, 'lib': r['lib'], 'model': r['model'],
                         'kind': r['circuit'] or '-', 'uses': r['designs'], 'why': r['note']}
    rows = lambda st, tmpl: '\n'.join(setTmplt(tmpl, base(c, r)) for c, r in by(st))
    covered = '\n'.join(setTmplt(COV_ROW, {
        **base(c, r), 'tbs': ', '.join(r['testbenches']),
        'frm': r['numbers_from'] if r['numbers_from'] and r['numbers_from'] != c else ''})
        for c, r in by('covered'))
    labels = (('NOT characterized', 'to do'), ('deferred', 'deferred'),
              ('exempt', 'exempt'), ('characterized', 'covered'))
    summary = '\n'.join(setTmplt(SUM_ROW, {
        'status': f'**{lab}**' if st == 'to do' else lab, 'n': len(by(st)),
        'uses': sum(r['designs'] for _, r in by(st))}) for lab, st in labels)
    path.write_text(setTmplt(MD, {
        **text, 'summary': summary,
        'n_todo': len(by('to do')), 'todo': rows('to do', TODO_ROW),
        'n_deferred': len(by('deferred')), 'deferred': rows('deferred', TODO_ROW.replace('**', '')),
        'n_exempt': len(by('exempt')), 'exempt': rows('exempt', EXEMPT_ROW),
        'n_covered': len(by('covered')), 'covered': covered}))


VS_HEAD = '$top ($cell, inputs $inputs): load $load fF per output, C = 2E/VDD^2 in fF'
VS_COLS = '  $cycle  $sw  $gate  $meas  $rm  $pins  $rp  $cls  $rc'
VS_SUM = ('  switching cycles against the gate table (median, worst): VDD $mm, $xm; '
          'VDD + input pins $mp, $xp; class model $mc, $xc  -> $verdict')


VS_EDGE = ('  warning: input $pin edges $tr / $tf ps (10-90 %), the gate table\'s $tr0 / $tf0 ps; '
           'energies differ with input slope (short-circuit current), so a difference is expected')


def input_edges(spec: dict, spec_dir: Path) -> dict[str, tuple]:
    """{input: (median 10-90 % rise time, fall time)} in s, from the testbench's run."""
    import numpy as np
    from lib.raw_load import RawRead
    raw = RawRead(str((spec_dir / spec['raw_file']).resolve()))
    t = np.array(raw.get_trace('time').get_wave(0))
    vdd = float(spec['vdd_v'])

    def cross(v, th):
        i = np.where(np.diff((v > th).astype(int)) != 0)[0]
        return [(t[j] + (th - v[j]) * (t[j + 1] - t[j]) / (v[j + 1] - v[j]), v[j + 1] > v[j]) for j in i]

    out = {}
    for n, sig in spec['inputs'].items():
        v = np.array(raw.get_trace(sig).get_wave(0))
        lo, hi = cross(v, 0.1 * vdd), cross(v, 0.9 * vdd)
        rise = [next((b for b, u in hi if u and b > a), None) for a, up in lo if up]
        rise = [b - a for (a, up), b in zip([x for x in lo if x[1]], rise) if b is not None]
        fall = [next((a for a, u in lo if not u and a > b), None) for b, up in hi if not up]
        fall = [a - b for (b, up), a in zip([x for x in hi if not x[1]], fall) if a is not None]
        out[n] = (float(np.median(rise)) if rise else None, float(np.median(fall)) if fall else None)
    return out


def pin_energies(spec: dict, spec_dir: Path) -> dict[int, float] | None:
    """{period k: energy (J) into the cell through its input pins}, from the
    drivers' currents (spec input_drive_traces: the current through each IDL's
    output source, BLIM, which delivers -v * i), or None if not saved."""
    import numpy as np
    from lib.raw_load import RawRead
    drv = spec.get('input_drive_traces') or {}
    if set(drv) != set(spec['inputs']):
        return None
    raw = RawRead(str((spec_dir / spec['raw_file']).resolve()))
    tr = lambda nm: np.array(raw.get_trace(nm).get_wave(0))
    t = tr('time')
    p = -sum(tr(i) * tr(spec['inputs'][n]) for n, i in drv.items())
    per = float(spec['per_ps']) * 1e-12
    out = {}
    for k in range(int(np.floor(t[-1] / per + 1e-9))):
        m = (t >= k * per) & (t <= (k + 1) * per)
        out[k] = float(np.trapezoid(p[m], t[m]))
    return out


def vs_gate_table(tops: list[str], tech: str) -> int:
    """Each testbench's energies against TechCal/<tech>/gate_table.yml (ci.vs_gate_table)."""
    import yaml
    import characterize_cell_power as ccp
    table = yaml.safe_load((Path(__file__).resolve().parent / 'TechCal' / tech / 'gate_table.yml').read_text())
    cw = float(table['c_w_F_per_width'])
    tc = yaml.safe_load((Path(__file__).resolve().parent / 'TechCal' / tech / 'tech_constants.yml').read_text())
    tr0, tf0 = float(tc['TR0_s']), float(tc['TF0_s'])
    pct = lambda r: f'{r * 100:+6.1f} %' if r is not None else '      -'
    ff = lambda c: f'{c * 1e15:7.3f}' if c is not None else '      -'
    bad = 0
    for top in tops:
        spec_dir = ci.SHARED.parent / top
        spec = yaml.safe_load((spec_dir / 'power_classes.yml').read_text())
        cell = ci.measured_cell(top)
        gate = table['gates'].get(cell)
        if gate is None:
            print(f'{top}: {cell} is not in the gate table')
            bad += 1
            continue
        te = spec_dir / 'transition_energy.yml'
        te = (yaml.safe_load(te.read_text()) or {}) if te.exists() else {}
        rows, _ = ccp.period_energies(spec, spec_dir)
        r = ci.vs_gate_table(rows, spec, gate, cw, gate.get('load_widths', table['load_widths']),
                             te.get('pairs'), te.get('classes'), pin_energies(spec, spec_dir))
        print(setTmplt(VS_HEAD, {'top': top, 'cell': cell, 'load': f"{r['load_f'] * 1e15:.3f}",
                                 'inputs': ', '.join(f'{k}={v}' if k != v else k
                                                     for k, v in r['inputs'].items())}))
        print(setTmplt(VS_COLS, {'cycle': f"{'cycle (' + ' '.join(gate['inputs']) + ')':22s}",
                                 'sw': f"{'switching':12s}", 'gate': '   gate', 'meas': '     VDD',
                                 'rm': '       ', 'pins': '+ pins', 'rp': '       ',
                                 'cls': '  class', 'rc': ''}))
        for c in r['cycles']:
            print(setTmplt(VS_COLS, {'cycle': f"{c['a'] + ' <-> ' + c['b']:22s}",
                                     'sw': f"{','.join(c['switching']) or '-':12s}",
                                     'gate': ff(c['gate']), 'meas': f"{ff(c['meas']):>8s}",
                                     'rm': pct(c['rel_meas']), 'pins': ff(c['meas_pins']),
                                     'rp': pct(c['rel_pins']), 'cls': ff(c['cls']), 'rc': pct(c['rel_cls'])}))
        # Pass/fail is on the energy dissipated (VDD + input pins), the gate
        # table's measure; VDD's alone when the drivers' currents aren't saved.
        # The class model counts VDD only (a pass-gate input's energy is left
        # to its driver, through the pin capacitance), so it is shown, not judged.
        fig = r['max_pins'] if r['max_pins'] is not None else r['max_meas']
        worst = abs(fig) if fig is not None else 0.0
        ok = bool(r['cycles']) and worst <= 0.25
        bad += not ok
        print(setTmplt(VS_SUM, {'mm': pct(r['median_meas']), 'xm': pct(r['max_meas']),
                                'mp': pct(r['median_pins']), 'xp': pct(r['max_pins']),
                                'mc': pct(r['median_cls']), 'xc': pct(r['max_cls']),
                                'verdict': 'pass' if ok else ('no closed cycles' if not r['cycles'] else 'FAIL')}))
        for n, (tr_, tf_) in input_edges(spec, spec_dir).items():
            if tr_ is None or tf_ is None or abs(tr_ / tr0 - 1) > 0.25 or abs(tf_ / tf0 - 1) > 0.25:
                print(setTmplt(VS_EDGE, {'pin': n, 'tr': f'{tr_ * 1e12:.1f}' if tr_ else '-',
                                         'tf': f'{tf_ * 1e12:.1f}' if tf_ else '-',
                                         'tr0': f'{tr0 * 1e12:.1f}', 'tf0': f'{tf0 * 1e12:.1f}'}))
        print()
    return 1 if bad else 0


SAME_ROW = '$cell  vs $ref  $verdict  $why  devices $na / $nb$pins$diff'
EQ_HEAD = """# Cells that are the same circuit as a characterized cell, and take its
# numbers (docs/Library_Characterization.md, "Cell and model"). Written by
# `vy cell_inventory.py --same-circuit --apply` (lib/cell_equiv.py): the two
# netlists, flattened to transistors, have the same devices and wiring with
# net and instance names ignored and the pins matched by name.
#
# <cell>: {same_as: <characterized cell>, checked: <date>, how: <method>}

"""


def same_circuit(inv: dict[str, dict], cells: list[str], apply: bool) -> int:
    """Each cell against the cell its model was measured on (ci.inventory's
    numbers_from); with apply, record the same ones."""
    import yaml
    from datetime import date
    from lib import cell_equiv
    if not cells:
        cells = [c for c, r in inv.items() if r['status'] == 'to do'
                 and r['numbers_from'] and r['numbers_from'] != c]
    lib_cells = ci.library_cells()
    found = {}
    for c in cells:
        ref = inv[c]['numbers_from']
        if not ref or ref == c:
            print(f'{c}: no other cell measured for {inv[c]["model"]}')
            continue
        r = cell_equiv.compare(ci.schematic(c, lib_cells), ci.schematic(ref, lib_cells),
                               ci.symbol(c, lib_cells), ci.symbol(ref, lib_cells))
        diff = ''.join(f"\n      {k}: {a} vs {b}" for k, (a, b) in r['count_diff'].items())
        print(setTmplt(SAME_ROW, {'cell': f'{c:14s}', 'ref': f'{ref:14s}',
                                  'verdict': 'SAME     ' if r['same'] else 'DIFFERENT',
                                  'why': r['why'], 'na': r['devices'][0], 'nb': r['devices'][1],
                                  'pins': ('  (pins by position: ' + ', '.join(f'{b}={a}' for b, a in
                                           r['pin_map'].items()) + ')') if r['pin_map'] else '',
                                  'diff': diff}))
        if r['same']:
            found[c] = {'same_as': ref, 'checked': date.today().isoformat(),
                        'how': 'lib/cell_equiv.py: flattened netlists, devices and wiring'}
    if apply and found:
        rec = {**ci.equivalents(), **found}
        ci.EQUIVALENTS.write_text(EQ_HEAD + yaml.safe_dump(rec, sort_keys=True, width=100))
        print(f'recorded {len(found)} in {ci.EQUIVALENTS}')
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('cells', nargs='*', help='cells to show')
    ap.add_argument('--all', action='store_true', help='show every cell')
    ap.add_argument('--backfill', action='store_true',
                    help="record each _cell_capacitances.yml entry's characterized_on (the "
                         'cell its testbench measured), where it is missing')
    ap.add_argument('--vs-gate-table', nargs='+', metavar='TESTBENCH',
                    help="a testbench's energies against the gate table, per closed cycle "
                         '(A -> B -> A) at its load; within 25 %% passes')
    ap.add_argument('--tech', default='std28', help='technology of the gate table (TechCal/<tech>)')
    ap.add_argument('--same-circuit', nargs='*', metavar='CELL',
                    help='is each cell (default: every cell still to do whose model was measured '
                         'on another cell) the same circuit as that cell? (lib/cell_equiv.py)')
    ap.add_argument('--apply', action='store_true',
                    help='with --same-circuit: record the same ones in PowerConfig/cell_equivalents.yml')
    ap.add_argument('--md', action='store_true',
                    help='write docs/CELL_COVERAGE.md: the cells characterized and those not')
    ap.add_argument('--variants', action='store_true',
                    help="each cell's own numbers against those of the cell its model was "
                         'measured on (agree within 25 %%)')
    args = ap.parse_args()
    if args.variants:
        import init_static_capacitance as isc
        rows = ci.variant_report(isc.rd_yml(str(ci.SHARED)) or {})
        fmt = lambda v, name: (f'{v * 1e9:8.1f} nW' if name == 'leakage' else f'{v * 1e15:8.2f} fF') \
            if v is not None else '       -'
        for r in rows:
            print(setTmplt(VAR_ROW, {
                'model': f"{r['model']:18s}", 'cell': f"{r['cell']:14s}", 'ref': f"{r['measured_on'] or '?':14s}",
                'figure': f"{r['figure']:15s}", 'value': fmt(r['cell_value'], r['figure']),
                'ref_value': fmt(r['ref_value'], r['figure']),
                'rel': f"{r['rel'] * 100:+6.0f} %" if r['rel'] is not None else '     - ',
                'verdict': 'agree' if r['agree'] else ('DIFFER' if r['rel'] is not None else 'no reference')}))
        print(f"{len(rows)} figures, {sum(r['rel'] is not None and not r['agree'] for r in rows)} differ by more than 25 %")
        return 0
    if args.backfill:
        import init_static_capacitance as isc   # the YAML reader/writer the characterization scripts use
        shared = isc.rd_yml(str(ci.SHARED)) or {}
        done, unclear = ci.backfill(shared)
        for model, cell in sorted(done.items()):
            print(f'{model:20s} characterized_on: {cell}')
        for model, by_cell in sorted(unclear.items()):
            print(f'{model:20s} not set: measured on several cells {by_cell}')
        if done:
            isc.wrt_yml(str(ci.SHARED), shared)
        print(f'{len(done)} entries recorded, {len(unclear)} left unset, in {ci.SHARED}')
        return 0
    if args.vs_gate_table:
        return vs_gate_table(args.vs_gate_table, args.tech)
    inv = ci.inventory()
    if args.same_circuit is not None:
        return same_circuit(inv, args.same_circuit, args.apply)
    if args.md:
        write_md(inv, ci.COVERAGE_MD)
        print(f'wrote {ci.COVERAGE_MD}')
        return 0
    if args.cells:
        missing = [c for c in args.cells if c not in inv]
        if missing:
            print(f'not library cells: {", ".join(missing)}')
        show({c: inv[c] for c in args.cells if c in inv})
        return 0
    n = Counter(r['status'] for r in inv.values())
    print(f"{len(inv)} cells: {n['covered']} covered, {n['exempt']} exempt, "
          f"{n['deferred']} deferred, {n['to do']} to do")
    show(inv if args.all else
         dict(sorted(((c, r) for c, r in inv.items() if r['status'] == 'to do'),
                     key=lambda cr: -cr[1]['designs'])))
    return 0


if __name__ == '__main__':
    sys.exit(main())
