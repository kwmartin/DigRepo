#!/usr/bin/env python3
"""Latch power: energy per pin toggle, fitted from SPICE (docs/Library_Characterization.md).

A latch's stored value is its output: in the Verilog models STR is QP (one
VCD variable), so the flip-flop flow's internal STATE node has nothing to fit
(quiet-ticking-latches.md). A latch is characterized like a plain gate
instead: an internal energy per toggle of each input (clock, data) and of
each output, as C = 2E/VDD^2, stored as input_internal_capacitances_f and
output_internal_capacitances_f, which the estimate adds to the nets
(init_static_capacitance.py).

For a latch testbench TST_<cell> (gen_tst_schematic.py --ff-cells):

  1. characterization run: the clock periodic (low, rising at PER/2, falling
     at each period); the async pins (R, S, SN, INIT, ...) pulsed once at
     the start, then held inactive (they are used at initialization only;
     INIT active from 0 to 10 ps); in a latch with INIT, SN is the DC value
     INIT loads, held at 1 throughout;
     each data pin random at k + 0.10 and k + 0.30 (latch opaque) and at
     k + 0.75 PER (transparent), so data moves in both phases and can change
     and return while the latch is closed;
  2. SPICE (cell supply probed) and iVerilog on that stimulus; the toggles
     of every pin counted per period from the change list;
  3. leakage (characterize_leakage.py, frozen transient) and the outputs'
     dummy loads (1/2 CL VDD^2 per output toggle) taken out of each period's
     energy; the rest fitted, least squares, to the toggle counts;
  4. check, out of sample: a second run on the flip-flop flow's standard
     stimulus (quiet, then a binary count), its quiet and active windows and
     its whole run predicted from the fit and compared with SPICE (25 %).

    vy characterize_latch.py TST_LTCHR_3X1             # characterize, check, store
    vy characterize_latch.py TST_LTCHR_3X1 --dry       # don't store
"""
from __future__ import annotations

import run_watch
run_watch.install()      # reports repeated reads and slow steps: docs/run_watch.md
import argparse
import os
import random
import sys
import time
from collections import Counter
from pathlib import Path
from lib.folders import local
from string import Template

_SIMLIB = Path(__file__).resolve().parent
sys.path.insert(0, str(_SIMLIB))
import characterize_ff as cff  # noqa: E402

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

N_PERIODS = 128            # random periods in the characterization run
# Data changes: twice while the latch is opaque (clock low, 0-0.5 PER), so a
# pulse can come and go without reaching QP, and once while it is
# transparent. With one change per phase every data change reaches QP, and
# the fit can't tell the data pin's energy from the output's.
SLOTS = (0.10, 0.30, 0.75)
TOL = 0.25                 # out-of-sample agreement
LEAK_SAMPLES = 8           # frozen-transient leakage samples

FIT_ROW = '    $pin  $c fF  ($n toggles)'
CHK_ROW = '    $name  SPICE $spice uW  predicted $pred uW  $err'


def latch_stimulus(roles: dict, cfg: dict, n_rand: int, seed: int
                   ) -> tuple[int, dict[str, tuple[int, list[float]]]]:
    """(periods, {port: (initial, toggle times in PER)}): async pins pulsed
    once, static pins held, data random at k + SLOTS."""
    ff = cfg['flip_flops']
    rng = random.Random(seed)
    n = 1 + n_rand + 1
    pulse = float(ff['async_pulse_per'])
    out: dict[str, tuple[int, list[float]]] = {}
    for p in roles['async_high']:
        out[p] = (1, [pulse])
    for p in roles['async_low']:
        out[p] = (0, [pulse])
    for p in roles.get('static_low') or []:
        out[p] = (0, [])
    for p in roles.get('static_high') or []:
        out[p] = (1, [])
    for p in roles['data']:
        v, tg = 0, []
        for k in range(1, n - 1):
            for s in SLOTS:
                b = rng.randint(0, 1)
                if b != v:
                    tg.append(k + s)
                    v = b
        out[p] = (0, tg)
    for p in roles.get('inverted') or []:
        if p in out:
            init, tg = out[p]
            out[p] = (1 - init, tg)
    return n, out


def simulate(win, R, tb: str, cfg: dict, roles: dict, inst_name: str,
             ins: list[str], out_pins: list[str], seq=None):
    """Write the stimulus, run SPICE (no wiring capacitance, as the flip-flop
    flow) and iVerilog. Returns (periods, per-period energy J, per-period
    toggle counts by the cell's pin names)."""
    import numpy as np
    import lib.glbls as glbls
    from PySide6.QtWidgets import QApplication
    from lib.raw_load import RawRead
    n = cff.write_stimulus(win, R, roles, cfg, seq)
    # the iVerilog run of an earlier call rebuilds the hierarchy and drops
    # the probe; adding it when it is there would take it off
    probe = f'xdut.{inst_name.lower()}'
    if probe not in R._supply_probing:
        win._add_supply_probe(probe, silent=True)
    tran = glbls.sim_params.setdefault('tran', {})
    saved = {k: tran.get(k) for k in ('tstop', 'tstep')}
    tran['tstop'], tran['tstep'] = f'{n}*PER', cfg['conditions']['tran_step']
    wiring_was = win._spice_wiring_enabled()
    win._save_spice_wiring_state(enabled=False)
    t0 = time.time()
    try:
        win._simulator_combo.setCurrentText('Spice')
        win._on_run()
    finally:
        for k, v in saved.items():
            tran.pop(k, None) if v is None else tran.__setitem__(k, v)
        win._save_spice_wiring_state(enabled=wiring_was)
    raw = win._last_raw_path
    if raw is None or not Path(raw).exists() or Path(raw).stat().st_mtime < t0:
        raise RuntimeError('SPICE run failed')
    vcd = local('~/.xschem/simulations') / f'{tb.lower()}_tb.vcd'
    t1 = time.time()
    win._on_run_verilog(simulator='iVerilog')
    while (not vcd.exists() or vcd.stat().st_mtime < t1) and time.time() - t1 < 600:
        QApplication.processEvents()
        time.sleep(0.2)
    loaded = win._load_digital_chngs(tb, 'iVerilog')
    if loaded is None:
        raise RuntimeError('iVerilog change list not available')
    chngs, _per_ps, _dump_dir, chngs_path = loaded
    mapd = __import__('json').loads(chngs_path.with_name(
        chngs_path.name.replace('Chngs.json', 'Map.json')).read_text())
    lookup = {}
    for _mod, ent in mapd.items():
        names = [x if isinstance(x, str) else x['name'] for x in ent.get('nodes') or []]
        for i in ent.get('instances') or []:
            for ni, nm in enumerate(names):
                lookup[(tuple(i['circIndxs']), ni)] = nm
    count = set(ins) | set(out_pins)
    per = float(cfg['conditions']['per_ps']) * 1e-12
    rr = RawRead(str(raw), verbose=False)
    t = np.array(rr.get_trace('time').get_wave(0))
    p = -np.array(rr.get_trace(f'i(vcp_{inst_name.lower()}_vdd)').get_wave(0)) \
        * np.array(rr.get_trace('v(vdd)').get_wave(0))
    energy, counts = [], []
    for k in range(n):
        m = (t >= k * per) & (t <= (k + 1) * per)
        energy.append(float(np.trapezoid(p[m], t[m])))
        counts.append(R._count_transitions_in_window(chngs, lookup, k, k + 1, 1.0, count))
    return n, energy, counts


def fit(energy, counts, pins, leak_j, loads_j, first, last):
    """Least squares: energy - leakage - output loads = sum c_pin n_pin, over
    periods first..last-1. Returns ({pin: C F}, rms relative error, [(k, measured, fitted)])."""
    import numpy as np
    ks = list(range(first, last))
    a = np.array([[counts[k].get(q, 0) for q in pins] for k in ks], dtype=float)
    y = np.array([energy[k] - leak_j - sum(loads_j.get(o, 0.0) * counts[k].get(o, 0) for o in loads_j)
                  for k in ks])
    sol, *_ = np.linalg.lstsq(a, y, rcond=None)
    pred = a @ sol
    tot = np.array([energy[k] for k in ks])
    fitted = pred + (tot - y)
    rms = float(np.sqrt(np.mean((fitted - tot) ** 2)) / np.mean(np.abs(tot)))
    return dict(zip(pins, sol)), rms, list(zip(ks, tot, fitted))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('tb', help='the latch testbench, e.g. TST_LTCHR_3X1')
    ap.add_argument('--dry', action='store_true', help="don't store the result")
    ap.add_argument('--seed', type=int, default=1)
    args = ap.parse_args()
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    os.environ['SIMLIB_NO_VIEWER'] = '1'
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication(sys.argv)   # noqa: F841
    import characterize_cells as CC
    CC._quiet_dialogs()
    import run_sim_ui as R
    import yaml
    from lib import cell_inventory, flip_flops
    from lib.glbls import rd_yml, wrt_yml
    from lib.spice_netlist import fix_xschem_netlist, parse_spice_subckts

    cfg = cff.load_config()
    vdd = float(cfg['conditions']['vdd_v'])
    per = float(cfg['conditions']['per_ps']) * 1e-12
    R._supply_probing.clear()
    R._behavioral_probing.clear()
    win = R.build_symbol_window(args.tb)
    if isinstance(win, int):
        raise RuntimeError(f'could not load {args.tb}')
    win._simulator_combo.setCurrentText('Spice')
    inst_name, cell, _inst = cff._dut(win, R, flip_flops)
    ins = [p for p in win._top.ports if win._top.port_dirs.get(p, 'in') == 'in'
           and p.upper() not in ('VDD', 'VSS')]
    out_pins = [p for p, d in win._top.port_dirs.items() if d == 'out']
    netlist = Path(win._netlist_path).read_text()
    subs = parse_spice_subckts(fix_xschem_netlist(netlist))
    roles = cff.tb_roles(ins, cff.trace_inputs(subs, args.tb, inst_name, ins), cfg)
    # In a latch with INIT, SN is the value INIT loads: a DC input that never
    # changes (designer, 2026-10-23), held at 1 so INIT loads QP = ~SN = 0, the
    # model's initial value. Without INIT (LTCHSN_4X1) SN is an asynchronous set.
    if any(p.upper() == 'INIT' for p in roles['async_high']):
        for p in [q for q in roles['async_low'] if q.upper() == 'SN']:
            roles['async_low'].remove(p)
            roles.setdefault('static_high', []).append(p)
    print(f'[characterize_latch] {args.tb} ({cell}): clock {roles["clock"]} '
          f'{list(roles["complement"].values())}, async {roles["async_high"] + roles["async_low"]}, '
          f'data {roles["data"]}, outputs {out_pins}')
    loads, _zero = cff._loads(netlist, {o: o for o in out_pins}, inst_name)
    loads_j = {o: 0.5 * c * vdd ** 2 for o, c in loads.items()}

    # 1-2: characterization run
    seq = latch_stimulus(roles, cfg, N_PERIODS, args.seed)
    n, energy, counts = simulate(win, R, args.tb, cfg, roles, inst_name, ins, out_pins, seq)

    # 3: leakage (frozen transient on this run), then the fit
    import characterize_leakage as cl
    # one frozen operating point per distinct state of the run; a sample of
    # them is enough for the mean, as for a flip-flop pair
    leak = cl.measure_sync(args.tb, max_samples=LEAK_SAMPLES)
    leak['top'] = args.tb
    if not args.dry:
        cl.apply_shared(leak)
    leak_w = float(leak['mean'])
    leak_j = leak_w * per
    pins = [q for q in [roles['clock'], *roles['complement'].values(), *roles['data'], *out_pins]
            if any(c.get(q) for c in counts[2:n - 1])]
    # Pins whose toggle counts are proportional over the run can't be told
    # apart by the fit: refuse rather than split their energy arbitrarily.
    import numpy as np
    a = np.array([[c.get(q, 0) for q in pins] for c in counts[2:n - 1]], dtype=float)
    if np.linalg.matrix_rank(a) < len(pins):
        raise RuntimeError(f'toggle counts of {pins} are not independent over the run: '
                           'the stimulus does not separate them')
    caps_j, rms, _rows = fit(energy, counts, pins, leak_j, loads_j, 2, n - 1)
    caps_f = {q: 2 * e / vdd ** 2 for q, e in caps_j.items()}
    tot = Counter()
    for c in counts[2:n - 1]:
        tot.update(c)
    print(f'[characterize_latch] fit over {n - 3} periods, leakage {leak_w * 1e9:.1f} nW, '
          f'rms error per period {rms * 100:.1f} %:')
    for q in pins:
        print(setTmplt(FIT_ROW, {'pin': f'{q:6s}', 'c': f'{caps_f[q] * 1e15:8.3f}', 'n': tot[q]}))

    # 4: out of sample, the flip-flop flow's standard stimulus. A fresh
    # window: after the iVerilog run the hierarchy is the Verilog one, and
    # the SPICE probe can't be put back on it.
    R._supply_probing.clear()
    R._behavioral_probing.clear()
    win = R.build_symbol_window(args.tb)
    win._simulator_combo.setCurrentText('Spice')
    n2, e2, c2 = simulate(win, R, args.tb, cfg, roles, inst_name, ins, out_pins, None)
    predict = lambda k: leak_j + sum(caps_j[q] * c2[k].get(q, 0) for q in pins) + \
        sum(loads_j[o] * c2[k].get(o, 0) for o in loads_j)
    still = {*out_pins, *roles['data']}
    quiet = [k for k in range(2, n2 - 1) if not any(c2[k].get(q) for q in still)]
    active = [k for k in range(2, n2 - 1) if any(c2[k].get(o) for o in out_pins)]
    checks = []
    for name, ks in (('quiet', quiet), ('active', active), ('whole run', list(range(2, n2 - 1)))):
        if not ks:
            continue
        sp = sum(e2[k] for k in ks) / (len(ks) * per)
        pr = sum(predict(k) for k in ks) / (len(ks) * per)
        err = pr / sp - 1 if sp else None
        checks.append({'name': name, 'periods': len(ks), 'spice_w': float(sp), 'predicted_w': float(pr),
                       'error': float(err) if err is not None else None})
        print(setTmplt(CHK_ROW, {'name': f'{name:9s}', 'spice': f'{sp * 1e6:8.3f}',
                                 'pred': f'{pr * 1e6:8.3f}',
                                 'err': f'{err * 100:+6.1f} %' if err is not None else '-'}))
    worst = max((abs(c['error']) for c in checks if c['error'] is not None and c['name'] != 'quiet'),
                default=None)
    ok = worst is not None and worst <= TOL
    print(f'[characterize_latch] out of sample (active, whole run): worst {worst * 100:.1f} % '
          f'-> {"pass" if ok else "FAIL"}' if worst is not None else '[characterize_latch] no check windows')

    result = {'cell': cell, 'testbench': args.tb, 'date': time.strftime('%Y-%m-%d'),
              'seed': args.seed, 'periods': n - 3, 'leakage_w': leak_w, 'rms_per_period': float(rms),
              'internal_capacitances_f': {q: float(v) for q, v in caps_f.items()},
              'toggles': {q: int(tot[q]) for q in pins}, 'check': checks, 'pass': ok}
    out = cff.POWER_CONFIG / args.tb / 'latch_fit.yml'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(yaml.safe_dump(result, sort_keys=False))
    if not args.dry:
        if not ok:
            print('[characterize_latch] not stored: the out-of-sample check failed')
            return 1
        shared = rd_yml(str(cell_inventory.SHARED)) or {}
        slot = cell_inventory.shared_slot(shared, cell, cell_inventory.measured_cell(args.tb))
        slot['input_internal_capacitances_f'] = {q: float(caps_f[q]) for q in pins if q not in out_pins}
        slot['output_internal_capacitances_f'] = {q: float(caps_f[q]) for q in pins if q in out_pins}
        slot['power_model'] = 'latch toggle (characterize_latch.py)'
        wrt_yml(str(cell_inventory.SHARED), shared)
        print(f'[characterize_latch] stored under {cell} in {cell_inventory.SHARED.name}')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
