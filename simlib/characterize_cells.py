#!/usr/bin/env python3
"""Characterize async cells in batch: SPICE run + power calibration per cell.

For each characterization testbench (TST_<cell>, made by
gen_tst_schematic.py --cells/--all-async, or a hand-built one):

  1. load it as the NgSpice Sim UI would (netlist, hierarchy, project dir),
     offscreen -- run_sim_ui.build_symbol_window();
  2. probe the cell's supply current (Probe Power on the cell instance);
  3. write Coverage stimulus: all (old, new) input pairs, three laps (at least
     130 periods), for up to 4 inputs; 512 random periods above that;
  4. run SPICE for exactly that long;
  5. calibrate with characterize_cell_power.py: a plain gate (INV/BUF/NAND/
     NOR) gets input-pin capacitances plus an energy per output toggle
     (--toggle), every other cell its transition-class model (--auto);
     then characterize_leakage.py --apply measures the cell's static power
     (.op per input vector) and the same fit runs again without it.

Every dialog the UI would show is printed and answered automatically, so a
run never blocks. A summary at the end lists what each cell got and what
needs a look.

    vy characterize_cells.py TST_NAND2_2X1 TST_SNGL2DIFF_1X2 TST_NAB_C TST_NA_BCD
    vy characterize_cells.py --all                     # every async cell
    vy characterize_cells.py --spice-only TST_NAND2_2X1  # stop after step 4
    vy characterize_cells.py --status                  # what's done, stale, to do
    vy characterize_cells.py --all --redo              # re-run every cell

See docs/Async_Cell_Characterization.md.
"""
from __future__ import annotations

import run_watch
run_watch.install()      # reports repeated reads and slow steps: docs/run_watch.md
import argparse
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from lib.folders import home_dir, local

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
# Automated runs open no waveform viewer (run_sim_ui.py checks this): an
# offscreen viewer is never seen, and its process held the caller's pipe.
os.environ['SIMLIB_NO_VIEWER'] = '1'
_SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(_SCRIPT_DIR))

PLAIN_GATE_RE = re.compile(r'^DG_(INV|BUF|NAND|NOR)\d')
ALL_PAIRS_MAX_INPUTS = 4
RANDOM_PERIODS = 512
MIN_PERIODS = 130
LAPS = 3
SEED = 1
SPICE_TIMEOUT_S = 1800
# tran step for the runs. ngspice's smallest timestep scales with it, and
# at the UI's 0.1p every run longer than ~30 ns failed ("Timestep too
# small ... 1.25e-25" -- below double resolution at that time), whatever
# the cell or seed. 1p runs to the end; on TST_NAND2_2X1 (0-30 ns) it moves
# the VDD energy by 0.03% and a driver's pin energy by 0.6% vs 0.1p.
TRAN_STEP = '1p'


def coverage_settings(n_inputs: int, seed: int = SEED, laps: int = LAPS) -> dict:
    if n_inputs <= ALL_PAIRS_MAX_INPUTS:
        n = 1 << n_inputs
        periods = max(MIN_PERIODS, laps * n * (n - 1))
        return {'mode': 'all_pairs', 'num_periods': periods, 'seed': seed, 'invert': False}
    return {'mode': 'random', 'num_periods': RANDOM_PERIODS, 'seed': seed, 'invert': False}


# On a failed SPICE run, retry with these (seed, laps): another seed visits
# the pairs in another order; fewer laps is the last resort (every lap
# still covers every pair). (Before TRAN_STEP, runs past ~30 ns failed.)
RETRIES = [(SEED, LAPS), (2, LAPS), (3, LAPS), (2, 2), (2, 1)]


def _quiet_dialogs() -> None:
    """Print every message box instead of showing it (offscreen exec() would
    block); question() answers No, a custom box returns with no button."""
    from PySide6.QtWidgets import QMessageBox

    def say(kind):
        def f(_parent, title, text, *a, **k):
            print(f'    [{kind}] {title}: {str(text).splitlines()[0][:160]}')
            return QMessageBox.No if kind == 'question' else QMessageBox.Ok
        return staticmethod(f)
    for kind in ('critical', 'warning', 'information', 'question'):
        setattr(QMessageBox, kind, say(kind))
    QMessageBox.exec = lambda self: print(
        f'    [dialog] {self.windowTitle()}: {self.text().splitlines()[0][:160] if self.text() else ""}')
    # lib/fit_dialog.show_text (StatusLine.dialog: errors of run_sim_ui's long texts) is a QDialog.exec(), which
    # waited forever offscreen: sim_compare.py hung on TST_LDI_RSNTR1's swift_tb error (2026-12-06). Printed in full.
    from lib import fit_dialog
    fit_dialog.show_text = lambda _parent, title, text, level='warning': print(f'    [{level}] {title}: {text}')


def run_spice(tb_name: str) -> tuple[bool, str, dict]:
    """Steps 1-4 for one testbench, retrying per RETRIES when SPICE fails."""
    tried = []
    for seed, laps in RETRIES:
        ok, msg, info = run_spice_once(tb_name, seed, laps)
        if ok or 'SPICE' not in msg:      # only SPICE failures are worth a retry
            if tried:
                msg += f' (after failed seed/laps {tried})'
            return ok, msg, info
        tried.append((seed, laps))
    return False, f'SPICE failed for every seed/laps in {tried}', {}


def run_spice_once(tb_name: str, seed: int, laps: int) -> tuple[bool, str, dict]:
    """Steps 1-4 for one testbench. Returns (ok, message, info)."""
    import run_sim_ui as R
    import lib.coverage as coverage
    import lib.glbls as glbls

    R._supply_probing.clear()
    R._behavioral_probing.clear()
    R.ngspice_timeout = SPICE_TIMEOUT_S
    win = R.build_symbol_window(tb_name)
    if isinstance(win, int):
        return False, f'could not load {tb_name}', {}
    # The UI reopens on the last simulator used; the SPICE hierarchy (IDL_*
    # drivers as themselves, not their Verilog stand-ins) is the one to probe.
    win._simulator_combo.setCurrentText('Spice')
    top = win._top
    cells = [i for i in top.instances
             if not i.get('subckt', '').upper().startswith('IDL_')
             and i.get('subckt', '').upper() != coverage.CAP_SUBCKT_NAME]
    if len(cells) != 1:
        return False, f'expected one cell instance, found {[i["name"] for i in cells]}', {}
    inst = cells[0]
    inst_path = f"xdut.{inst['name'].lower()}"
    win._add_supply_probe(inst_path, silent=True)
    if not (R._supply_probing or R._behavioral_probing):
        return False, f'could not probe the supply of {inst_path}', {}

    circuit = coverage.find_dut_circuit(top)
    driven = coverage.driven_inputs(top.ports, top.port_dirs, circuit)
    per_s = R._per_from_params(win._params)
    if not driven or not per_s:
        return False, f'no driven inputs ({driven}) or no PER ({per_s})', {}
    import characterize_cell_power as ccp
    extra = stimulus_constraints(ccp._model_of(inst.get('subckt', '')), driven)
    # A complement pin isn't an independent input: coverage is over the others.
    settings = coverage_settings(len(driven) - len(extra.get('complements') or []), seed, laps)
    settings.update(extra)
    # A count assigns its bits by position in the driven list (bit 0 first).
    driven = settings.pop('order', driven)
    # Coverage replaces the project's stimulus: keep what was there.
    import shutil
    from datetime import date
    backup = home_dir() / f'leftovers-{date.today().isoformat()}' / 'characterize-cells' / tb_name
    for f in ('sources.yml', 'coverage.yml'):
        src = win._proj_dir / f
        if src.exists():
            backup.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, backup / f)
    win._apply_coverage(driven, settings, per_s)

    tran = glbls.sim_params.setdefault('tran', {})
    saved = {k: tran.get(k) for k in ('tstop', 'tstep')}
    tran['tstop'] = f"{settings['num_periods'] + 1}*PER"
    tran['tstep'] = TRAN_STEP
    try:
        t0 = time.time()
        win._on_run()
        dt = time.time() - t0
    finally:
        for k, v in saved.items():
            if v is None:
                tran.pop(k, None)
            else:
                tran[k] = v
    raw = win._last_raw_path
    # A failed run still leaves a partial .raw: require it to reach the end
    # of the stimulus.
    if raw is None or not Path(raw).exists() or Path(raw).stat().st_mtime < t0 \
            or _raw_end_s(raw) < settings['num_periods'] * per_s:
        return False, f'SPICE failed (seed {seed}, {laps} laps)', {}
    kind = settings['mode'] + (' one-hot ' + ','.join(settings['one_hot']['ports'])
                               if settings.get('one_hot') else '') + \
        (' complements ' + ','.join('/'.join(pq) for pq in settings['complements'])
         if settings.get('complements') else '')
    return True, f'SPICE {kind} {settings["num_periods"]} periods (seed {seed}) in {dt:.0f} s', {
        'cell': inst.get('subckt'), 'inputs': driven, 'raw': str(raw), **settings}


def _raw_end_s(raw) -> float:
    from lib.raw_load import RawRead
    t = RawRead(str(raw)).get_trace('time').get_wave(0)
    return float(t[-1]) if len(t) else 0.0


def calibrate(tb_name: str, cell: str, n_inputs: int = 0) -> tuple[bool, str]:
    """Step 5: characterize_cell_power.py --toggle (plain gate) or --auto, then
    characterize_leakage.py --apply and the same fit again.
    `cell` is the SPICE subcircuit (symbol) name; the plain-gate test uses
    its Verilog MODEL (NAND2_2X1 -> DG_NAND2_2X1)."""
    import characterize_cell_power as ccp
    model = ccp._model_of(cell or '')
    # Above ALL_PAIRS_MAX_INPUTS the run can't visit every (old, new) pair,
    # and a class model charges nothing for a pair it never saw: use the
    # toggle model (energy per input and per output toggle) instead.
    # model: toggle in characterize_cells.yml forces it (a cell characterized
    # on one-input changes only, `single`).
    forced = ((_config().get('stimulus') or {}).get(model) or {}).get('model')
    mode = '--toggle' if (forced == 'toggle' or PLAIN_GATE_RE.match(model)
                          or n_inputs > ALL_PAIRS_MAX_INPUTS) else '--auto'
    fit = lambda: subprocess.run([sys.executable, str(_SCRIPT_DIR / 'characterize_cell_power.py'),
                                  '--top', tb_name, mode],
                                 capture_output=True, text=True, cwd=str(_SCRIPT_DIR))
    # The first fit writes power_classes.yml if it's new; the leakage .op
    # sweep needs it, and the second fit takes the leakage out of the
    # period energies (characterize_leakage.py, docs/Power_Estimation.md §6.7).
    r = fit()
    if r.returncode == 0:
        lk = subprocess.run([sys.executable, str(_SCRIPT_DIR / 'characterize_leakage.py'),
                             tb_name, '--apply'],
                            capture_output=True, text=True, cwd=str(_SCRIPT_DIR))
        if lk.returncode != 0 or 'FAILED' in lk.stdout:
            return False, ('leakage: ' + (lk.stdout + lk.stderr).strip().splitlines()[-1])[:200]
        r = fit()
    tail = (r.stdout + r.stderr).strip().splitlines()
    warn = [l for l in tail if 'WARNING' in l]
    msg = f"{mode[2:]}: " + (warn[0] if warn else (tail[-1] if tail else ''))
    return r.returncode == 0, msg[:200]


def _config() -> dict:
    import yaml
    path = _SCRIPT_DIR / 'characterize_cells.yml'
    return (yaml.safe_load(path.read_text()) or {}) if path.exists() else {}


def blocked_cells() -> dict[str, str]:
    """{cell: reason} from characterize_cells.yml: cells --all leaves out."""
    return _config().get('blocked') or {}


def stimulus_constraints(cell: str, driven: list[str]) -> dict:
    """Extra Coverage settings for `cell` from characterize_cells.yml.
    one_hot: <bus> becomes {'ports': the driven stimulus ports of that bus's
    bits (SN[3].. for S[3:0], see gen_tst_schematic._stim_name), 'active': 0}
    -- the IDL_INV2 drivers invert, so a one-hot select needs a one-cold
    stimulus."""
    cfg = (_config().get('stimulus') or {}).get(cell) or {}
    extra = {}
    if cfg.get('one_hot'):
        bus = re.escape(str(cfg['one_hot']))
        ports = [p for p in driven if re.fullmatch(rf'{bus}(N|_STIM)\[\d+\]', p)]
        if len(ports) < 2:
            raise ValueError(f'{cell}: one_hot {cfg["one_hot"]}: no stimulus ports for it in {driven}')
        extra['one_hot'] = {'ports': ports, 'active': 0}
    # complements: [[DP, DN], ...] -- the cell's differential pairs; the
    # second pin's stimulus is the first's inverse (designer, 2026-10-26).
    port = lambda pin: next((p for p in driven if re.fullmatch(rf'{re.escape(pin)}(N|_STIM)', p)), None)
    pairs = [[port(a), port(b)] for a, b in cfg.get('complements') or []]
    if any(None in pq for pq in pairs):
        raise ValueError(f'{cell}: complements {cfg["complements"]}: a pin has no stimulus port in {driven}')
    if pairs:
        extra['complements'] = pairs
    # count: [A, B0] -- a binary count over the cell's inputs, low bits first
    # (bus A counts A[0] first), seen at the cell as 0, 1, ... (inverted for the
    # drivers), `laps` times. 'order' is the driven ports in count-bit order.
    if cfg.get('count'):
        order = []
        for name in cfg['count']:
            bits = sorted((int(m.group(1)), p) for p in driven
                          if (m := re.fullmatch(rf'{re.escape(name)}(?:N|_STIM)\[(\d+)\]', p)))
            if bits:
                order += [p for _i, p in bits]
            elif (p := port(name)) is not None:
                order.append(p)
            else:
                raise ValueError(f'{cell}: count {cfg["count"]}: {name} has no stimulus port in {driven}')
        if sorted(order) != sorted(driven):
            raise ValueError(f'{cell}: count {cfg["count"]} covers {order}, not every driven input {driven}')
        extra.update({'mode': 'binary', 'invert': True, 'order': order,
                      'num_periods': int(cfg.get('laps', 1)) << len(order)})
    # single: <laps> -- every one-input change once per lap, n * 2**n periods
    # (coverage.single_change_values), for the toggle model.
    if cfg.get('single'):
        n = len(driven) - len(extra.get('complements') or [])
        extra.update({'mode': 'single', 'num_periods': int(cfg['single']) * n << n})
    return extra


_STATUS_ROW = '$cell  $tb  $model  $state  $note'


_SPEC_OWNER: dict | None = None


def _spec_owner() -> dict[str, str]:
    """{model: testbench} from every PowerConfig/TST_*/power_classes.yml `cell:` line."""
    global _SPEC_OWNER
    if _SPEC_OWNER is None:
        _SPEC_OWNER = {}
        for spec in sorted((_SCRIPT_DIR / 'PowerConfig').glob('TST_*/power_classes.yml')):
            m = re.search(r'^cell:\s*(\S+)', spec.read_text(errors='ignore'), re.M)
            if m:
                _SPEC_OWNER.setdefault(m.group(1), spec.parent.name)
    return _SPEC_OWNER


def cell_status() -> list[dict]:
    """One row per async cell of diglib28_vl.v: its testbench, its power
    model, and whether it is calibrated, stale or can't be done."""
    import gen_tst_schematic as g
    from lib.glbls import rd_yml
    shared = rd_yml(str(_SCRIPT_DIR / 'PowerConfig' / '_cell_capacitances.yml')) or {}
    blocked = blocked_cells()
    import lib.cell_inventory as ci
    exempt = ci.exemptions()
    rows = []
    for cell in g.async_cells():
        row = {'cell': cell, 'tb': '-', 'model': '-', 'state': 'no testbench', 'note': ''}
        rows.append(row)
        sym = g.cell_symbol(cell)
        if cell in g.EXISTING_TESTBENCHES:
            row['tb'] = g.EXISTING_TESTBENCHES[cell]
        elif sym is None:
            row['note'] = f'no symbol with MODEL={cell}'
        else:
            pins = g.symbol_pins(sym)
            ins = [n for n, d, *_ in pins if d == 'in' and n.upper() != g.SUPPLY]
            outs = [n for n, d, *_ in pins if d == 'out']
            if not ins or not outs:
                row['note'] = f'{len(ins)} inputs, {len(outs)} outputs: nothing to characterize'
            else:
                row['tb'] = 'TST_' + cell.removeprefix('DG_')
                # A cell calibrated on a testbench named otherwise (DG_INV16_1X1 on TST_INV16,
                # ENBL_BFRC on TST_KM_ENBL_BFR2A): the bench whose fit spec names the cell.
                sch_dir = local(rd_yml(str(_SCRIPT_DIR / 'tst_schematics.yml'))['sch_dir'])
                if not (sch_dir / f"{row['tb']}.sch").exists():
                    owner = _spec_owner().get(cell)
                    if owner and (sch_dir / f'{owner}.sch').exists():
                        row['tb'] = owner
        entry = shared.get(cell) or shared.get(cell.removeprefix('DG_')) or {}
        spec_path = _SCRIPT_DIR / 'PowerConfig' / row['tb'] / 'power_classes.yml'
        spec = rd_yml(str(spec_path)) if spec_path.exists() else {}
        if entry.get('capacitances_f'):
            row['model'] = f"classes ({len(entry['capacitances_f'])})"
        elif entry.get('output_internal_capacitances_f'):
            row['model'] = 'toggle'
        # The designer's decisions, as cell_inventory.py and docs/CELL_COVERAGE.md read them
        # (PowerConfig/cell_deferred.yml, cell_exemptions.yml): never calibrated by
        # characterize_library or the nightly run (2026-11-20).
        stem = Path(sym).stem if sym else cell
        why_later = ci.deferred_reason(stem, cell)
        why_never = exempt.get(stem) or exempt.get(cell)
        if cell in blocked:
            row['state'] = 'blocked'
            row['note'] = ' '.join(blocked[cell].split())
        elif why_never and row['model'] == '-':
            row['state'], row['note'] = 'exempt', ' '.join(str(why_never).split())[:120]
        elif why_later and row['model'] == '-':
            row['state'], row['note'] = 'deferred', ' '.join(why_later.split())[:120]
        elif row['model'] != '-':
            row['state'] = 'calibrated'
            # Stale: the cell's schematic changed after the calibration.
            done = spec_path.parent / 'transition_energy.yml'
            sch = g.LIB_ROOT / str(sym or '').replace('/sym/', '/sch/').replace('.sym', '.sch')
            if sym and done.exists() and sch.is_file() and sch.stat().st_mtime > done.stat().st_mtime:
                row['state'] = 'STALE'
                row['note'] = f'{sch.name} changed after the calibration'
        elif row['tb'] != '-':
            row['state'] = 'to do'
        if spec and not entry and row['state'] == 'to do':
            row['note'] = 'has a spec but no capacitances yet'
    return rows


def print_status() -> None:
    from string import Template
    setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
    rows = cell_status()
    w = {k: max(len(k), *(len(r[k]) for r in rows)) for k in ('cell', 'tb', 'model', 'state')}
    pad = lambda r: {**{k: r[k].ljust(w[k]) for k in w}, 'note': r['note']}
    print(setTmplt(_STATUS_ROW, pad({'cell': 'cell', 'tb': 'testbench', 'model': 'model',
                                      'state': 'state', 'note': 'note'})))
    for r in rows:
        print(setTmplt(_STATUS_ROW, pad(r)))
    count = lambda st: sum(r['state'] == st for r in rows)
    print(setTmplt('\n$n async cells: $ok calibrated, $stale stale, $todo to do, $blk blocked, '
                   '$none without a testbench',
                   dict(n=len(rows), ok=count('calibrated'), stale=count('STALE'),
                        todo=count('to do'), blk=count('blocked'), none=count('no testbench'))))


def calibrated_cells() -> set[str]:
    """Cells with an entry in PowerConfig/_cell_capacitances.yml: --all
    leaves them alone (FADDR_3X2, HADDRA.. were calibrated by hand)."""
    from lib.glbls import rd_yml
    return set(rd_yml(str(_SCRIPT_DIR / 'PowerConfig' / '_cell_capacitances.yml')) or {})


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('testbenches', nargs='*', help='e.g. TST_NAND2_2X1 TST_NAB_C')
    ap.add_argument('--all', action='store_true',
                    help='every async cell (gen_tst_schematic.py testbench names)')
    ap.add_argument('--spice-only', action='store_true', help='stop after the SPICE run')
    ap.add_argument('--status', action='store_true',
                    help='list every async cell: testbench, model, calibrated / stale / to do')
    ap.add_argument('--redo', action='store_true',
                    help='with --all: also re-run cells that are already calibrated')
    args = ap.parse_args()
    if args.status:
        print_status()
        return

    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication(sys.argv)   # noqa: F841 -- keeps Qt alive
    _quiet_dialogs()

    names = list(args.testbenches)
    if args.all:
        import gen_tst_schematic as g
        done = set() if args.redo else calibrated_cells()
        blocked = blocked_cells()
        for cell in g.async_cells():
            if cell in blocked:
                print(f'{cell}: blocked -- skipped (characterize_cells.yml)')
                continue
            if cell in done or cell.removeprefix('DG_') in done:
                print(f'{cell}: already calibrated -- skipped (--redo to re-run)')
                continue
            if cell in g.EXISTING_TESTBENCHES:
                names.append(g.EXISTING_TESTBENCHES[cell])
            else:
                tb = g.cell_testbench(cell)
                if tb:
                    names.append(tb['name'])
    summary = []
    for tb_name in dict.fromkeys(names):
        print(f'\n=== {tb_name} ===')
        try:
            ok, msg, info = run_spice(tb_name)
        except Exception as exc:          # one bad cell must not stop the batch
            ok, msg, info = False, f'{type(exc).__name__}: {exc}', {}
        line = f'{tb_name:24} {info.get("cell", "?"):18} {msg}'
        if ok and not args.spice_only:
            cok, cmsg = calibrate(tb_name, info.get('cell', ''), len(info.get('inputs') or []))
            ok = ok and cok
            line += f' | {cmsg}'
        summary.append(('OK  ' if ok else 'FAIL') + ' ' + line)
        print(summary[-1])
    print('\n=== summary ===')
    print('\n'.join(summary))
    if any(line.startswith('FAIL') for line in summary):
        sys.exit(1)


if __name__ == '__main__':
    main()
