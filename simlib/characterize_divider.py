#!/usr/bin/env python3
"""Clock cells, dividers and clock selectors: speed and power from SPICE
(quiet-ticking-latches.md, group D).

For a cell in TechCal/divider.yml (its clock pins, the clock edge each output
toggles on, or `both` for a selector's output that follows the clock, pins
held at DC, the Verilog model's initial values):

- **Clock-to-output delay:** from the triggering clock edge (50 %) to each
  output's next crossing (50 %), rise and fall, mean over the measured periods,
  at the gate table's three loads (docs/StaticAnalysis_101.md 2.3). The clock pins are
  driven as a matched pair by IDL_INV1 at the technology's IR, IF (edges TR0, TF0).
- **Maximum frequency:** the shortest clock period at which every output toggles
  exactly once after each of its triggering edges, before the next one, with a
  full swing (designer, 2026-10-23); bisection, at each load. The clock edges are
  TR0/TF0, so at the limit the clock itself barely reaches the rails.
- **Power:** energy per clock cycle drawn from VDD (the drivers have their own
  supply), less leakage (an .op at each clock level); at the nominal period and,
  as an out-of-sample check, at other periods (within 25 %).
- **Start:** the model's initial block, as .ic (designer: a special case, the
  dividers have no reset).

Results: TechCal/<tech>/sync_table.yml. With --apply, the energy per cycle at no
load goes to PowerConfig/_cell_capacitances.yml as the clock pin's internal
capacitance per toggle (C = E / VDD^2: two clock toggles per cycle), with the
leakage, so the estimate charges it on every clock edge.

    vy characterize_divider.py std28 DVD2_2X1             # measure, report, write the table
    vy characterize_divider.py std28 DVD2_2X1 --apply     # also store the power numbers
"""
from __future__ import annotations

import run_watch
run_watch.install()      # reports repeated reads and slow steps: docs/run_watch.md
import argparse
import datetime
import subprocess
import sys
from pathlib import Path
from string import Template

import numpy as np
import yaml

SIMLIB = Path(__file__).resolve().parent
sys.path.insert(0, str(SIMLIB))
import gate_line as gl  # noqa: E402
from tech_calibrate import si  # noqa: E402

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

TECHCAL = SIMLIB / 'TechCal'
SETTINGS = yaml.safe_load((TECHCAL / 'divider.yml').read_text())
TMPL = (TECHCAL / 'divider.sp.tmpl').read_text()

DRIVER = "XDRV_$pin N_$pin $pin VDDI VSS IDL_INV1 IR='IRP' IF='IFP' k=$k\nVN_$pin N_$pin 0 $source"
# the IDL inverts: its input is the complement of the level wanted
PULSE = "PULSE($v1 $v2 $td 1p 1p 'PER/2-1p' 'PER'$np)"
TRAN = "tran $step $stop\nwrite $raw $saves"
CLOCK_RUN = ("The clock (true pin) is high before time 0, falls at k PER and rises at "
             "(k + 1/2) PER, PER = $per; $n periods.")
CLOCK_HELD = ("The clock runs $n periods, then stops with the true pin at $lev and the cell "
              "settles: leakage, from the last $tail.")

LOAD = "CL_$pin $pin VSS $cl"
STATIC_SRC = "VS_$pin $pin 0 $v"
ROW = '  $what  $vals'


def deck_text(cfg, tc, cell, spec, sch, ports, subs, idl, cl: float, per_ps: float, name: str,
              held: int | None = None) -> str:
    """A transient deck: the clock running, or with `held` (0 or 1) running
    leak_settle periods and then stopping with the true clock pin at that
    level (leakage). An .op would not do: it can land on the symmetric,
    metastable point of cross-coupled stages (DVD2_QD: RP = RN, 1 mA)."""
    s, vdd = SETTINGS, float(cfg['vdd'])
    tp, cp = spec['clock']
    k = f"{2:g}"
    # The true pin high before time 0, falling at 0, rising at PER/2 and
    # falling at each period (designer, 2026-10-24). The IDL inverts, so its
    # input is the complement. After NP pulses a PULSE source stays at v1:
    # stopping with the true pin low needs v1 the other way round.
    hi, lo_ = "'VDD'", '0'
    if held is None or held == 1:
        v = {tp: (lo_, hi), cp: (hi, lo_)}
        td = '0'
    else:
        v = {tp: (hi, lo_), cp: (lo_, hi)}
        td = "'PER/2'"
    np_ = '' if held is None else f" {s['leak_settle']}"
    src = {p: setTmplt(PULSE, {'v1': v[p][0], 'v2': v[p][1], 'td': td, 'np': np_}) for p in (tp, cp)}
    drivers = [setTmplt(DRIVER, {'pin': p, 'k': k, 'source': src[p]}) for p in (tp, cp)]
    drivers += [setTmplt(STATIC_SRC, {'pin': p, 'v': f'{vdd * x:g}'})
                for p, x in (spec.get('static') or {}).items()]
    outs = list(spec['outputs'])
    lo = lambda p: p.lower()
    saves = ' '.join([f'v({lo(p)})' for p in (tp, cp, *outs)] + ['i(vvdd)'])
    stop = s['n_periods'] * per_ps if held is None else (s['leak_settle'] + 1) * per_ps + si(s['leak_hold']) * 1e12
    analysis = setTmplt(TRAN, {'step': s['tran_step'], 'stop': f'{stop:g}p',
                               'raw': f'{Path(name).stem}.raw', 'saves': saves})
    clock_text = (setTmplt(CLOCK_RUN, {'per': f'{per_ps:g}p', 'n': s['n_periods']}) if held is None
                  else setTmplt(CLOCK_HELD, {'lev': held, 'n': s['leak_settle'], 'tail': s['leak_tail']}))
    return setTmplt(TMPL, {
        'cell': cell, 'technology': cfg['technology'], 'date': datetime.date.today().isoformat(),
        'deck_dir': s['deck_dir'], 'deck': name, 'ir': f"{tc['IR_A']:.5g}", 'i_f': f"{tc['IF_A']:.5g}",
        'per': f'{per_ps:g}p', 'clock_text': clock_text, 'cl': f'{cl:.4g}',
        'ic_text': ', '.join(f'{p} = {v}' for p, v in spec['initial'].items()) or 'none',
        'options': ' '.join([cfg['options'], 'noopiter']).strip(), 'temp_c': cfg['temp_c'],
        'model_includes': '\n'.join(f'.include {m}' for m in cfg['models']),
        'param_lines': '\n'.join(f'+ {a}={b}' for a, b in cfg['params'].items() if a != 'VDD'),
        'vdd': cfg['vdd'], 'idl_source': f"TechCal/{cfg['technology']}/{gl.IDL_SOURCE}",
        'idl_subckts': idl, 'schematic': str(sch),
        'cell_subckts': gl.subckt_text(subs, gl.needed(subs, cell)),
        'dut_nodes': ' '.join(ports),
        'load_caps': '\n'.join(setTmplt(LOAD, {'pin': o, 'cl': f'{cl:.4g}'}) for o in outs),
        'drivers': '\n'.join(drivers),
        # the model's initial block (designer: the dividers have no reset)
        'ic_block': ('.ic ' + ' '.join(f'v({lo(p)})={vdd * x:g}' for p, x in spec['initial'].items()))
                    if spec.get('initial') else '* no initial values (combinational on its clocks)',
        'analysis': analysis, 'osdi': cfg['osdi'],
    })


def run(ddir: Path, name: str, text: str) -> dict[str, np.ndarray]:
    from lib.raw_load import RawRead
    (ddir / name).write_text(text)
    raw = ddir / f'{Path(name).stem}.raw'
    if raw.exists():
        raw.unlink()
    subprocess.run(['ngspice', '-b', name], cwd=ddir, capture_output=True, text=True, timeout=600)
    if not raw.exists():
        raise RuntimeError(f'{name}: ngspice wrote no {raw.name}')
    rr = RawRead(str(raw), verbose=False)
    return {n.lower(): np.array(rr.get_trace(n).get_wave(0)) for n in rr.get_trace_names()}


def crossings(t, v, thr, rising: bool | None = None) -> np.ndarray:
    s = np.sign(v - thr)
    i = np.where(np.diff(s) != 0)[0]
    tc = t[i] + (thr - v[i]) * (t[i + 1] - t[i]) / (v[i + 1] - v[i])
    if rising is None:
        return tc
    return tc[(v[i + 1] > v[i]) == rising]


def analyse(w, spec, vdd, per, skip, n) -> dict:
    """Delays, correctness and energy per cycle of one run."""
    thr = SETTINGS['threshold'] * vdd
    t = w['time']
    tp = spec['clock'][0].lower()
    lo, hi = skip * per, n * per
    edges = {'fall': crossings(t, w[f'v({tp})'], thr, False), 'rise': crossings(t, w[f'v({tp})'], thr, True)}
    edges['both'] = np.sort(np.concatenate([edges['fall'], edges['rise']]))
    edges = {k: e[(e >= lo) & (e < hi - 0.5 * per)] for k, e in edges.items()}
    delays: dict[str, dict[str, list[float]]] = {}
    ok = True
    for o, edge in spec['outputs'].items():
        oc = crossings(t, w[f'v({o.lower()})'], thr)
        ov = w[f'v({o.lower()})']
        d = {'rise': [], 'fall': []}
        ev = edges[edge]
        step = 0.5 * per if edge == 'both' else per
        for a, b in zip(ev, list(ev[1:]) + [ev[-1] + step]):
            inside = oc[(oc > a) & (oc < b)]
            if len(inside) != 1:                  # exactly one toggle after each triggering edge
                ok = False
                continue
            tc = inside[0]
            rising = float(np.interp(tc + 1e-13, t, ov)) > thr
            d['rise' if rising else 'fall'].append(tc - a)
        delays[o] = d
        # and a full swing: within 10 % of each rail in the measured window
        w_o = ov[(t >= lo) & (t <= hi)]
        if w_o.min() > 0.1 * vdd or w_o.max() < 0.9 * vdd:
            ok = False
    m = (t >= lo) & (t <= hi)
    e = float(np.trapezoid(-w['i(vvdd)'][m] * vdd, t[m]))
    return {'ok': ok, 'delays': delays, 'energy_per_cycle': e / (n - skip)}


def leakage(ddir, cfg, tc, cell, spec, sch, ports, subs, idl) -> float:
    """Mean static power with the clock stopped at each level, after the cell
    has settled (the last leak_tail of the hold), W."""
    s, vdd = SETTINGS, float(cfg['vdd'])
    per_ps = si(s['period']) * 1e12
    vals = []
    for lev in (0, 1):
        name = f'{cell}_leak{lev}.sp'
        w = run(ddir, name, deck_text(cfg, tc, cell, spec, sch, ports, subs, idl, 0.0, per_ps, name, held=lev))
        t = w['time']
        m = t >= t[-1] - si(s['leak_tail'])
        vals.append(float(np.mean(-w['i(vvdd)'][m])) * vdd)
    return float(np.mean(vals))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('tech')
    ap.add_argument('cells', nargs='+')
    ap.add_argument('--apply', action='store_true', help='store the power numbers in _cell_capacitances.yml')
    args = ap.parse_args()
    s = SETTINGS
    cfg = yaml.safe_load((TECHCAL / args.tech / 'tech.yml').read_text())
    tc = yaml.safe_load((TECHCAL / args.tech / 'tech_constants.yml').read_text())
    isubs = gl.subckts((TECHCAL / args.tech / gl.IDL_SOURCE).read_text())
    ddir = TECHCAL / args.tech / s['deck_dir']
    ddir.mkdir(exist_ok=True)
    vdd, per0 = float(cfg['vdd']), si(s['period'])
    loads = [w * tc['c_w_F_per_width'] for w in s['load_widths']]
    table_path = TECHCAL / args.tech / s['table']
    table = yaml.safe_load(table_path.read_text()) if table_path.exists() else {}
    table.setdefault('cells', {})
    rc = 0
    for cell in args.cells:
        spec = s['cells'][cell]
        sch, ports, inputs, outputs, subs = gl.cell_netlist(cfg, cell, ddir)
        idl_text = gl.subckt_text(isubs, [m for m in gl.needed(isubs, 'IDL_INV1') if m not in subs])
        n, skip = int(s['n_periods']), int(s['skip_periods'])

        def at(cl, per_ps, tag):
            name = f'{cell}_{tag}.sp'
            w = run(ddir, name, deck_text(cfg, tc, cell, spec, sch, ports, subs, idl_text, cl, per_ps, name))
            return analyse(w, spec, vdd, per_ps * 1e-12, skip, n)

        leak = leakage(ddir, cfg, tc, cell, spec, sch, ports, subs, idl_text)
        res = {'clock': spec['clock'], 'outputs': spec['outputs'], 'initial': spec['initial'],
               'leakage_nW': leak * 1e9, 'loads_fF': [c * 1e15 for c in loads], 'period_ps': per0 * 1e12,
               'delay_ps': {}, 'energy_per_cycle_fJ': [], 'dynamic_C_per_cycle_fF': [], 'fmax_GHz': [],
               'correct_at_nominal': [], 'check': []}
        for li, cl in enumerate(loads):
            r = at(cl, per0 * 1e12, f'L{li}')
            res['correct_at_nominal'].append(r['ok'])
            e_dyn = r['energy_per_cycle'] - leak * per0
            res['energy_per_cycle_fJ'].append(r['energy_per_cycle'] * 1e15)
            res['dynamic_C_per_cycle_fF'].append(e_dyn / vdd ** 2 * 1e15)
            for o, d in r['delays'].items():
                for edge, v in d.items():
                    res['delay_ps'].setdefault(o, {}).setdefault(edge, []).append(
                        round(float(np.mean(v)) * 1e12, 3) if v else None)
            # maximum frequency: bisection on the period
            lo_ps, hi_ps = s['fmax_bounds']
            if not at(cl, hi_ps, f'L{li}_fmax')['ok']:
                res['fmax_GHz'].append(None)
            else:
                while hi_ps - lo_ps > s['fmax_resolution']:
                    mid = 0.5 * (lo_ps + hi_ps)
                    lo_ps, hi_ps = (lo_ps, mid) if at(cl, mid, f'L{li}_fmax')['ok'] else (mid, hi_ps)
                res['fmax_GHz'].append(round(1e3 / hi_ps, 2))
        # out of sample: energy per cycle at other periods, no load
        e0 = res['dynamic_C_per_cycle_fF'][0]
        for f in s['check_periods']:
            p_ps = per0 * 1e12 * f
            r = at(loads[0], p_ps, f'chk{f:g}')
            e = (r['energy_per_cycle'] - leak * p_ps * 1e-12) / vdd ** 2 * 1e15
            res['check'].append({'period_ps': p_ps, 'dynamic_C_per_cycle_fF': e, 'correct': r['ok'],
                                 'vs_nominal': e / e0 - 1 if e0 else None})
        worst = max(abs(c['vs_nominal']) for c in res['check'])
        res['pass'] = bool(all(res['correct_at_nominal']) and worst <= s['check_tol']
                           and all(c['correct'] for c in res['check']))
        res['date'] = datetime.date.today().isoformat()
        table['cells'][cell] = res
        print(f'[characterize_divider] {cell}: leakage {leak * 1e9:.1f} nW, '
              f"divides correctly at {per0 * 1e12:g} ps: {res['correct_at_nominal']}")
        print(setTmplt(ROW, {'what': 'loads (fF)            ', 'vals': [round(c * 1e15, 3) for c in loads]}))
        for o, d in res['delay_ps'].items():
            for edge, v in d.items():
                print(setTmplt(ROW, {'what': f'{o} {edge:4s} delay (ps)     ', 'vals': v}))
        print(setTmplt(ROW, {'what': 'dynamic C/cycle (fF)  ',
                             'vals': [round(x, 3) for x in res['dynamic_C_per_cycle_fF']]}))
        print(setTmplt(ROW, {'what': 'fmax (GHz)            ', 'vals': res['fmax_GHz']}))
        for c in res['check']:
            print(setTmplt(ROW, {'what': f"check at {c['period_ps']:g} ps        ",
                                 'vals': f"{c['dynamic_C_per_cycle_fF']:.3f} fF/cycle "
                                         f"({c['vs_nominal'] * 100:+.1f} %), correct {c['correct']}"}))
        print(f"[characterize_divider] {cell}: {'pass' if res['pass'] else 'FAIL'}")
        rc |= not res['pass']
        if args.apply and res['pass']:
            from lib import cell_inventory as ci
            from lib.glbls import rd_yml, wrt_yml
            cells = ci.library_cells()
            model = cells[cell]['model']
            shared = rd_yml(str(ci.SHARED)) or {}
            slot = ci.shared_slot(shared, model, cell)
            # energy per cycle on the true clock pin: two toggles per cycle,
            # each 1/2 C VDD^2, so C per toggle = E / VDD^2
            slot['input_internal_capacitances_f'] = {spec['clock'][0]: e0 * 1e-15}
            slot['leakage_w'] = {'mean': leak, 'method': '.op at each clock level (characterize_divider.py)',
                                 'temp_c': cfg['temp_c'], 'vdd_v': vdd}
            slot['power_model'] = 'divider: energy per clock cycle on the clock pin (characterize_divider.py)'
            wrt_yml(str(ci.SHARED), shared)
            print(f'[characterize_divider] stored under {model} in {ci.SHARED.name}')
    table_path.write_text(yaml.safe_dump(table, sort_keys=False, width=100))
    return rc


if __name__ == '__main__':
    sys.exit(main())
