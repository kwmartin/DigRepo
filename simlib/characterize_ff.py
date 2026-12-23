#!/usr/bin/env python3
"""Automated flip-flop calibration: stimulus, SPICE + iVerilog, windows, solve.

Stage S6 of docs/Library_Characterization.md. For a flip-flop calibration
testbench (TST_<cell>, made by `gen_tst_schematic.py --ff-cells` or by hand
in the TST_DR_3X2 convention):

  1. pin roles from the testbench's input pins: clock (CLK, or CP with CN
     driven inverted), asynchronous set/reset/init pins (pulsed at the
     start), static pins (static_low/static_high: held constant), data
     (everything else) -- PowerConfig/library.yml;
  2. the standard stimulus, written to the SPICE sources and the iVerilog
     (and Swift) spec alike: an async pulse, data held 0 (quiet), data
     alternating all-1/all-0 (active), data held 1 (T/JK cells toggle);
     static pins held at their level throughout;
  3. SPICE with the flip-flop's supply probed, and iVerilog;
  4. transitions per period from the change list; the quiet window (no
     state, output or data change) and the active window (state changes
     every period), each 2-4 periods; SPICE power over each from the probe;
  5. spice_calibration.yml: windows and counts, known values (data pins 0:
     the stimulus sources charge them; outputs = the dummy load's input
     capacitance in the netlist; an ungated cell's clock pins = its gated
     twin's), the model's internal nodes to solve (proportional ones merged:
     a gated cell's CLKB into STATE), regs_total_capac auto, zero_nodes =
     the dummy-load nets;
  6. characterize_leakage.py (frozen transient), then
     solve_spice_calibration.py --apply.

A hand-made spice_calibration.yml (no `generated: true`) is never
overwritten: the result goes to spice_calibration.auto.yml and is solved
dry (a regression check against the hand calibration).

    vy characterize_ff.py TST_DES_3X2              # one testbench
    vy characterize_ff.py --pair DG_DS_3X2          # gated twin first, then the ungated cell
    vy characterize_ff.py --pair DG_DR_3X2 --dry    # no --apply (regression)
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
from collections import Counter
from pathlib import Path
from lib.folders import NGSPICE_DIR, home_dir, local
from typing import Any

import yaml

_SIMLIB = Path(__file__).resolve().parent
sys.path.insert(0, str(_SIMLIB))
CONFIG = _SIMLIB / 'PowerConfig' / 'library.yml'
POWER_CONFIG = _SIMLIB / 'PowerConfig'
LEAK_SAMPLES_PAIRED = 4     # frozen-transient leakage samples for a cell of an allowed pair


def load_config(path: Path = CONFIG) -> dict:
    return yaml.safe_load(path.read_text()) or {}


# ── Pure parts (unit-tested) ──────────────────────────────────────────────────

def pin_roles(inputs: list[str], cfg: dict) -> dict[str, Any]:
    """{'clock': CLK|CP, 'complement': {CP: CN}, 'async_high': [...],
    'async_low': [...], 'static_high': [...], 'static_low': [...],
    'data': [...]} from the testbench's input pins."""
    ff = cfg['flip_flops']
    up = {p.upper(): p for p in inputs}
    clock = next((up[c] for c in ff['clock_pins'] if c in up), None)
    if clock is None:
        raise ValueError(f'no clock pin among {inputs} (expected one of {ff["clock_pins"]})')
    comp = {clock: up[c] for k, c in (ff.get('clock_complement') or {}).items()
            if k == clock.upper() and c in up}
    used = {clock, *comp.values()}
    a_hi = [p for p in inputs if p.upper() in ff['async_high'] and p not in used]
    a_lo = [p for p in inputs if p.upper() in ff['async_low'] and p not in used]
    s_hi = [p for p in inputs if p.upper() in (ff.get('static_high') or []) and p not in used]
    s_lo = [p for p in inputs if p.upper() in (ff.get('static_low') or []) and p not in used]
    data = [p for p in inputs if p not in used and p not in a_hi and p not in a_lo
            and p not in s_hi and p not in s_lo]
    return {'clock': clock, 'complement': comp, 'async_high': a_hi, 'async_low': a_lo,
            'static_high': s_hi, 'static_low': s_lo, 'data': data}


def trace_inputs(subs: dict, top_name: str, dut: str, inputs: list[str]
                 ) -> dict[str, tuple[str | None, bool]]:
    """{testbench input: (flip-flop pin it reaches, inverted)}. A pin wired
    straight to the flip-flop, or through a chain of one-in one-out driver
    cells (TST_TDER_IN_6X2: LIN -> IDL_INV -> IDL_INV -> L); a name with
    'INV' in it inverts. (None, False) when the path isn't such a chain
    (a clock through a single-to-differential buffer)."""
    top = subs.get(top_name)
    insts = top.instances if top else []
    ff = next((i for i in insts if i['name'] == dut), None)
    ff_sc = subs.get(ff['subckt']) if ff else None
    pin_of = dict(zip(ff['nets'], ff_sc.ports)) if ff and ff_sc else {}
    out: dict[str, tuple[str | None, bool]] = {}
    for p in inputs:
        net, inv, seen = p, False, set()
        while net not in pin_of and net not in seen:
            seen.add(net)
            drv = []
            for i in insts:
                sc = subs.get(i['subckt'])
                if i['name'] == dut or not sc or net not in i['nets']:
                    continue
                k = i['nets'].index(net)
                if k < len(sc.ports) and sc.port_dirs.get(sc.ports[k]) == 'in':
                    outs = [n for n, q in zip(i['nets'], sc.ports) if sc.port_dirs.get(q) == 'out']
                    drv.append((i['subckt'], outs))
            if len(drv) != 1 or len(drv[0][1]) != 1:
                break
            inv ^= 'INV' in drv[0][0].upper()
            net = drv[0][1][0]
        out[p] = (pin_of.get(net), inv) if net in pin_of else (None, False)
    return out


def tb_roles(inputs: list[str], traced: dict[str, tuple[str | None, bool]], cfg: dict) -> dict:
    """pin_roles by the flip-flop pin each testbench input reaches (INITIN ->
    INIT is a reset), in testbench names; 'inverted' lists the inputs whose
    path inverts."""
    by = {p: (traced.get(p) or (None, False))[0] or p for p in inputs}
    r = pin_roles(list(by.values()), cfg)
    back = {v: k for k, v in by.items()}
    tb = lambda names: [back.get(n, n) for n in names]
    return {'clock': back.get(r['clock'], r['clock']),
            'complement': {back.get(k, k): back.get(v, v) for k, v in r['complement'].items()},
            'async_high': tb(r['async_high']), 'async_low': tb(r['async_low']),
            'static_high': tb(r.get('static_high') or []), 'static_low': tb(r.get('static_low') or []),
            'data': tb(r['data']),
            'inverted': sorted(p for p in inputs if (traced.get(p) or (None, False))[1]),
            'pin_name': by}


def stimulus(roles: dict, cfg: dict) -> tuple[int, dict[str, tuple[int, list[float]]]]:
    """(periods, {port: (initial value, [toggle times in PER])}) for every
    non-clock input. Data: 0 for quiet_periods; a binary count for
    active_periods (data pin i = bit i, so a lone D pin alternates); then
    toggle_periods with the toggle-enabling pins (T, J, K by the flip-flop's
    pin name) at 1 and other data at 0. Update-enable pins (enable_pins, U)
    are held at 1 through the binary count and take no bit, so the other
    data pins count and STATE changes every period (U low would hold it).
    Values change at k + data_phase.
    Static pins (static_high/static_low) hold a constant level, no toggles."""
    ff = cfg['flip_flops']
    ph, q, a, h = (float(ff['data_phase']), int(ff['quiet_periods']),
                   int(ff['active_periods']), int(ff['toggle_periods']))
    n = 1 + q + a + h + 1
    out: dict[str, tuple[int, list[float]]] = {}
    pulse = float(ff['async_pulse_per'])
    for p in roles['async_high']:
        out[p] = (1, [pulse])
    for p in roles['async_low']:
        out[p] = (0, [pulse])
    for p in roles.get('static_low') or []:
        out[p] = (0, [])
    for p in roles.get('static_high') or []:
        out[p] = (1, [])
    tpins = {t.upper() for t in ff.get('toggle_pins') or []}
    epins = {e.upper() for e in ff.get('enable_pins') or []}
    pin_name = roles.get('pin_name') or {}
    counted = [p for p in roles['data'] if pin_name.get(p, p).upper() not in epins]
    for p in roles['data']:
        enables_toggle = pin_name.get(p, p).upper() in tpins
        if p in counted:
            i = counted.index(p)
            active = [((j + 1) >> i) & 1 for j in range(a)]
        else:
            active = [1] * a
        vals = ([0] * (1 + q) + active
                + [int(enables_toggle)] * h + [int(enables_toggle)])
        out[p] = (0, [k + ph for k in range(1, n) if vals[k] != vals[k - 1]])
    # A testbench input that reaches the flip-flop inverted gets the
    # opposite level, so the flip-flop pin sees the standard sequence.
    for p in roles.get('inverted') or []:
        if p in out:
            init, tg = out[p]
            out[p] = (1 - init, tg)
    return n, out


def find_windows(per_period: list[dict[str, int]], still: set[str], cfg: dict
                 ) -> tuple[tuple[int, int] | None, tuple[int, int] | None]:
    """(quiet, active) as (first period, periods). per_period[k] counts the
    transitions in [k, k+1). Quiet: no change of any node in `still` (STATE,
    outputs, data, async pins). Active: STATE changes. Longest run of each,
    capped at window_max, at least window_min; period 0 (reset) is skipped."""
    ff = cfg['flip_flops']
    lo, hi = int(ff['window_min']), int(ff['window_max'])

    def best(pred) -> tuple[int, int] | None:
        runs, start = [], None
        for k in range(1, len(per_period) + 1):
            ok = k < len(per_period) and pred(per_period[k])
            if ok and start is None:
                start = k
            if not ok and start is not None:
                runs.append((start, k - start))
                start = None
        runs = [(s, min(n, hi)) for s, n in runs if n >= lo]
        return max(runs, key=lambda r: (r[1], -r[0])) if runs else None

    quiet = best(lambda c: not any(c.get(n, 0) for n in still))
    active = best(lambda c: c.get('STATE', 0) > 0)
    return quiet, active


def merge_proportional(unknowns: list[str], windows: list[dict]) -> tuple[list[str], list[str]]:
    """(kept, merged): an unknown whose counts are proportional to an earlier
    one's in every window can't be told apart from it; it is dropped (known
    0) and the earlier one absorbs its energy. Order sets priority (STATE
    first keeps STATE)."""
    kept: list[str] = []
    merged: list[str] = []
    vec = lambda n: [float((w.get('transitions') or {}).get(n, 0)) for w in windows]
    for u in unknowns:
        v = vec(u)
        if not any(v):
            merged.append(u)
            continue
        for k in kept:
            kv = vec(k)
            ratios = {round(a / b, 9) for a, b in zip(v, kv) if b} if any(kv) else set()
            if all((a == 0) == (b == 0) for a, b in zip(v, kv)) and len(ratios) == 1:
                merged.append(u)
                break
        else:
            kept.append(u)
    return kept, merged


def build_calibration(top: str, cfg: dict, windows: list[dict], roles: dict,
                      outputs: dict[str, float], internal: list[str],
                      clock_known: dict[str, float] | None, zero_nodes: list[str],
                      clocks: list[str] | None = None) -> dict:
    """spice_calibration.yml content. `clocks` are the cell's own clock pins
    (default: the testbench clock and its complement). clock_known None:
    the clock pins are re-fitted from the quiet window (leakage_adjust_known)
    -- a gated cell, or an ungated one with no internal clock CLKB in its
    model (DG_TDR_6X2), whose clock energy is all on its pins; else the
    ungated cell's clock pins come from its gated twin."""
    cond = cfg['conditions']
    clocks = clocks or [roles['clock'], *roles['complement'].values()]
    known = {p: 0.0 for p in roles['data'] + roles['async_high'] + roles['async_low']
             + (roles.get('static_high') or []) + (roles.get('static_low') or [])}
    known.update(outputs)
    order = sorted(internal, key=lambda n: (n != 'STATE', n))
    solve, merged = merge_proportional(order, windows)
    known.update({m: 0.0 for m in merged})
    calib = {'top': top, 'vdd_v': cond['vdd_v'], 'per_ps': cond['per_ps'], 'generated': True,
             'windows': windows, 'known_capacitances_f': known, 'solve_for': solve,
             'overrides': {'zero_nodes': zero_nodes, 'regs_total_capac': {'STATE': 'auto'}}}
    if clock_known is None:
        known.update({c: 0.0 for c in clocks})
        calib['leakage_adjust_known'] = clocks
    else:
        known.update({c: float(clock_known.get(c.upper(), 0.0)) for c in clocks})
    if merged:
        calib['merged_unknowns'] = merged
    return calib


def spice_value(text: str, params: dict[str, str] | None = None) -> float:
    """'1.84F' -> 1.84e-15; "'k*0.45F'" with k from params."""
    units = {'f': 1e-15, 'p': 1e-12, 'n': 1e-9, 'u': 1e-6, 'm': 1e-3, 'k': 1e3}
    t = text.strip().strip("'\"")
    for k, v in sorted((params or {}).items(), key=lambda kv: -len(kv[0])):
        t = re.sub(r'\b%s\b' % re.escape(k), str(v), t)
    t = re.sub(r'(\d(?:\.\d*)?(?:e[-+]?\d+)?)\s*(meg|[fpnumk])\b',
               lambda m: f'({m.group(1)}*{1e6 if m.group(2).lower() == "meg" else units[m.group(2).lower()]})',
               t, flags=re.I)
    return float(eval(t, {'__builtins__': {}}, {}))


def model_text(cell: str, cfg: dict) -> str | None:
    """The cell's Verilog module text from the library's model files."""
    for f in cfg.get('cell_models') or []:
        p = Path(f).expanduser()
        if p.exists():
            m = re.search(r'(?ms)^\s*module\s+%s\b.*?^\s*endmodule' % re.escape(cell),
                          p.read_text(errors='replace'))
            if m:
                return m.group(0)
    return None


def model_sha(cell: str, cfg: dict) -> str | None:
    import hashlib
    text = model_text(cell, cfg)
    return hashlib.sha256(text.encode()).hexdigest()[:16] if text else None


def model_problems(cell: str, gated: bool, cfg: dict) -> list[str]:
    """What the cell's Verilog model lacks for the flow: STATE (both), ENBL
    and CLKB (the gated cell); [] when it's usable."""
    text = model_text(cell, cfg)
    if text is None:
        return ['no Verilog model']
    need = ['STATE'] + (['ENBL', 'CLKB'] if gated else [])
    return [f'no reg {n}' for n in need if not re.search(r'\breg\b[^;]*\b%s\b' % n, text)]


# ── Runs (headless UI) ──────────────────────────────────────────────────────────

def _segments(init: int, toggles: list[float], finish: float):
    from lib.wave_data_model import transitions_to_segments
    return transitions_to_segments(toggles, finish, init_val=init)


def write_stimulus(win, R, roles: dict, cfg: dict,
                   seq: tuple[int, dict[str, tuple[int, list[float]]]] | None = None) -> int:
    """SPICE sources and the iVerilog/Swift spec, the same sequence: `seq`
    (periods, {port: (initial, toggle times in PER)}), by default the
    standard one (stimulus()). Returns the number of periods."""
    import lib.coverage as coverage
    from lib.glbls import rd_yml, wrt_yml
    n, toggles = seq if seq is not None else stimulus(roles, cfg)
    finish = float(n)
    segs = {p: _segments(init, tg, finish) for p, (init, tg) in toggles.items()}
    per_s = R._per_from_params(win._params)
    period_ps = per_s * 1e12
    vdd = R._vdd_token(win._params)
    vals = coverage.spice_source_vals(segs, vdd, period_ps)
    clk = roles['clock']
    # The clock is high before time 0 (the DC operating point), falls at 0,
    # rises at PER/2 and falls at each period (designer, 2026-10-24; the
    # testbench's CLK where a splitter makes CP, CN). The iVerilog clock
    # (initVal 0, rising at PER/2) is the same from time 0.
    vals[clk] = {'type': 'PULSE', 'v1': f"'{vdd}'", 'v2': '0',
                 'td': '0', 'tr': "'TF'", 'tf': "'TR'", 'pw': "'0.5*PER'",
                 'per': "'PER'", 'np': ''}
    for cn in roles['complement'].values():
        vals[cn] = {**vals[clk], 'v1': '0', 'v2': f"'{vdd}'", 'tr': "'TR'", 'tf': "'TF'"}
    win._source_vals.update(vals)
    if win._parsed_tb is not None:
        R.update_parsed_sources(win._parsed_tb, win._source_vals)
    else:
        wrt_yml(str(win._sources_path), win._source_vals)
    vfile = win._gen_verilog_netlist_for_dut()
    if vfile is None:
        raise RuntimeError('no Verilog netlist for the testbench')
    module = vfile.stem
    clocks = [{'clkNm': clk, 'per': 'PER', 'initVal': 0}] + [
        {'clkNm': cn, 'per': 'PER', 'initVal': 1} for cn in roles['complement'].values()]
    for vsim in ('iVerilog', 'Swift'):
        spec = R._ensure_specs_file(module, vsim) if vsim == 'iVerilog' or \
            (R._SWIFT_SPECS_DIR / f'{module}.yml').exists() else None
        if spec is None:
            continue
        coverage.write_verilog_specs(spec, module, segs, period_ps, finish)
        data = rd_yml(str(spec)) or {}
        data['Clock'] = clocks
        wrt_yml(str(spec), data)
    return n


def _dut(win, R, flip_flops) -> tuple[str, str, dict]:
    """(SPICE instance name, cell, instance) of the one flip-flop under the top."""
    import characterize_cell_power as ccp
    sync = flip_flops.sync_cells()
    found = []
    for inst in win._top.instances:
        sub = inst.get('subckt', '')
        model = sub if sub in sync else ccp._model_of(sub)
        if model in sync:
            found.append((inst['name'], model, inst))
    if len(found) != 1:
        raise RuntimeError(f'expected one flip-flop under the top, found {[f[:2] for f in found]}')
    return found[0]


def _params(text: str, subckt: str, inst: str) -> dict[str, str]:
    """An instance's parameters: the subckt's defaults ('.subckt IDL_INV1 IN OUT
    VDD VSS IR=75u IF=75u k=2'), overridden by the instance line's own
    ('XINV_IDL100 QP QP_L VDD VSS IDL_INV1 ... k=4')."""
    kv = lambda line: dict(t.split('=', 1) for t in line.split() if '=' in t)
    out: dict[str, str] = {}
    head = re.search(rf'^\.subckt\s+{re.escape(subckt)}\s.*$', text, re.M | re.I)
    if head:
        out.update(kv(head.group(0)))
    line = re.search(rf'^{re.escape(inst)}\s.*$', text, re.M | re.I)
    if line:
        out.update(kv(line.group(0)))
    return out


def _loads(netlist: str, outputs: dict[str, str], dut: str) -> tuple[dict[str, float], list[str]]:
    """({output pin: load input capacitance F}, [load nets]) from the
    netlist: every cell the output drives (other than the flip-flop), with
    an IDL_* dummy load's input capacitor read from the netlist, or a real
    cell's characterized input-pin capacitance (TST_TDER_IN_6X2's INV2
    loads); and the nets those loads drive."""
    import characterize_cell_power as ccp
    from lib.glbls import rd_yml
    from lib.spice_netlist import fix_xschem_netlist, parse_spice_subckts
    shared = rd_yml(str(POWER_CONFIG / '_cell_capacitances.yml')) or {}
    fixed = fix_xschem_netlist(netlist)
    subs = parse_spice_subckts(fixed)
    top = next(iter(subs.values()))
    caps, zero = {}, []
    for pin, net in outputs.items():
        for inst in top.instances:
            sc = subs.get(inst['subckt'])
            if inst['name'] == dut or not sc or net not in inst['nets']:
                continue
            k = inst['nets'].index(net)
            port = sc.ports[k] if k < len(sc.ports) else ''
            if sc.port_dirs.get(port) != 'in':
                continue
            if inst['subckt'].upper().startswith('IDL_'):
                # parse_spice_subckts keeps a capacitor's value as its 'type'.
                # its value can be an expression in the instance's parameters ('k*0.46F')
                prm = _params(fixed, inst['subckt'], inst['name'])
                c = sum(spice_value(dev['type'], prm) for dev in sc.devices
                        if dev['name'][0].upper() == 'C' and port in dev['nets'][:2]
                        and 'VSS' in [n.upper() for n in dev['nets'][:2]])
            else:
                pins = (shared.get(ccp._model_of(inst['subckt'])) or {}).get('input_capacitances_f') or {}
                c = float(pins.get(port, 0.0))
            caps[pin] = caps.get(pin, 0.0) + c
            zero += [n for n, p in zip(inst['nets'], sc.ports)
                     if sc.port_dirs.get(p) == 'out' and n not in zero]
    return caps, zero


def _stimulus_files(tb: str) -> list[Path]:
    import run_sim_ui as R
    return [NGSPICE_DIR / tb / 'sources.yml', NGSPICE_DIR / tb / 'coverage.yml',
            NGSPICE_DIR / tb / 'VerilogSpecs' / f'{tb}.yml',
            R._IVERILOG_SPECS_DIR_SHARED / f'{tb}.yml', R._SWIFT_SPECS_DIR / f'{tb}.yml']


def run(tb: str, cfg: dict, clock_known: dict[str, float] | None, dry: bool) -> dict:
    """One testbench. A hand-calibrated one (its spice_calibration.yml has
    no `generated: true`) is a regression run: its stimulus files are
    backed up and put back afterwards, and the result goes to
    spice_calibration.auto.yml, solved dry."""
    import shutil
    from datetime import date
    from lib.glbls import rd_yml
    target = POWER_CONFIG / tb / 'spice_calibration.yml'
    hand = target.exists() and not (rd_yml(str(target)) or {}).get('generated')
    if not hand:
        return _run(tb, cfg, clock_known, dry)
    backup = home_dir() / f'leftovers-{date.today().isoformat()}' / 'characterize-ff' / tb
    # One sub-folder per source folder: the iVerilog and Swift specs share a name.
    keep = lambda f: backup / f.parent.name / f.name
    saved = []
    for f in _stimulus_files(tb):
        if f.exists():
            keep(f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, keep(f))
            saved.append(f)
    try:
        return _run(tb, cfg, clock_known, dry)
    finally:
        for f in saved:
            shutil.copy2(keep(f), f)
        print(f'[characterize_ff] {tb}: hand testbench stimulus restored (copies in {backup})')


def _run(tb: str, cfg: dict, clock_known: dict[str, float] | None, dry: bool) -> dict:
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    os.environ['SIMLIB_NO_VIEWER'] = '1'      # no waveform viewer (run_sim_ui.py)
    import numpy as np
    import characterize_cells as CC
    CC._quiet_dialogs()
    import run_sim_ui as R
    from lib import flip_flops
    from lib.glbls import rd_yml, wrt_yml
    from lib.raw_load import RawRead

    R._supply_probing.clear()
    R._behavioral_probing.clear()
    win = R.build_symbol_window(tb)
    if isinstance(win, int):
        raise RuntimeError(f'could not load {tb}')
    win._simulator_combo.setCurrentText('Spice')
    inst_name, cell, inst = _dut(win, R, flip_flops)
    ins = [p for p in win._top.ports if win._top.port_dirs.get(p, 'in') == 'in'
           and p.upper() not in ('VDD', 'VSS')]
    out_pins = [p for p, d in win._top.port_dirs.items() if d == 'out']   # SPICE top, before the runs
    from lib.spice_netlist import fix_xschem_netlist, parse_spice_subckts
    subs = parse_spice_subckts(fix_xschem_netlist(Path(win._netlist_path).read_text()))
    roles = tb_roles(ins, trace_inputs(subs, tb, inst_name, ins), cfg)
    static = [*(roles.get('static_high') or []), *(roles.get('static_low') or [])]
    print(f'[characterize_ff] {tb}: clock {roles["clock"]}, async {roles["async_high"] + roles["async_low"]}, '
          f'data {roles["data"]}' + (f', static {static}' if static else '')
          + (f', inverted {roles["inverted"]}' if roles['inverted'] else ''))
    n = write_stimulus(win, R, roles, cfg)

    # SPICE, cell supply probed.
    win._add_supply_probe(f'xdut.{inst_name.lower()}', silent=True)
    import lib.glbls as glbls
    tran = glbls.sim_params.setdefault('tran', {})
    saved = {k: tran.get(k) for k in ('tstop', 'tstep')}
    tran['tstop'], tran['tstep'] = f'{n}*PER', cfg['conditions']['tran_step']
    t0 = time.time()
    # The calibration is defined without SPICE wiring capacitance: the
    # digital table charges each net's wiring separately, so a fit with
    # wiring would fold the output wiring into STATE and count it twice.
    # The project's Simulation -> Add Wiring Capacitance switch is put back.
    wiring_was = win._spice_wiring_enabled()
    win._save_spice_wiring_state(enabled=False)
    try:
        win._on_run()
    finally:
        for k, v in saved.items():
            tran.pop(k, None) if v is None else tran.__setitem__(k, v)
        win._save_spice_wiring_state(enabled=wiring_was)
    raw = win._last_raw_path
    if raw is None or not Path(raw).exists() or Path(raw).stat().st_mtime < t0:
        raise RuntimeError('SPICE run failed')
    if win._last_run_wiring():
        raise RuntimeError(f'{tb}: the calibration SPICE run had wiring capacitance')

    # iVerilog on the same stimulus.
    module = tb
    vcd = local('~/.xschem/simulations') / f'{tb.lower()}_tb.vcd'
    t1 = time.time()
    win._on_run_verilog(simulator='iVerilog')
    from PySide6.QtWidgets import QApplication
    while (not vcd.exists() or vcd.stat().st_mtime < t1) and time.time() - t1 < 600:
        QApplication.processEvents()
        time.sleep(0.2)
    loaded = win._load_digital_chngs(module, 'iVerilog')
    if loaded is None:
        raise RuntimeError('iVerilog change list not available')
    chngs, _per_ps, dump_dir, chngs_path = loaded
    mapd = __import__('json').loads(chngs_path.with_name(
        chngs_path.name.replace('Chngs.json', 'Map.json')).read_text())
    lookup = {}
    for mod, ent in mapd.items():
        names = [x if isinstance(x, str) else x['name'] for x in ent.get('nodes') or []]
        for i in ent.get('instances') or []:
            for ni, nm in enumerate(names):
                lookup[(tuple(i['circIndxs']), ni)] = nm
    internal = [nm for nm in cfg['flip_flops']['internal_nodes']
                if nm in [x if isinstance(x, str) else x['name']
                          for x in (mapd.get(cell) or {}).get('nodes') or []]]
    # The cell's own clock pins and the testbench nets on them: a testbench
    # may drive the clock through a buffer (TST_TDR_IN_6X2: CLK -> S2D -> CP/CN).
    xi = inst      # the SPICE instance (win._top is the Verilog hierarchy after the iVerilog run)
    ff_sc = subs.get(xi['subckt'])
    ck_names = {c.upper() for c in cfg['flip_flops']['clock_pins']} | \
        {c.upper() for c in (cfg['flip_flops'].get('clock_complement') or {}).values()}
    clock_net = {net: port for port, net in zip(ff_sc.ports if ff_sc else [], xi['nets'])
                 if port.upper() in ck_names}
    clocks = sorted(clock_net.values())
    count_names = set(ins) | set(out_pins) | set(internal) | set(clock_net)

    def _counts(k: int) -> dict[str, int]:
        c = R._count_transitions_in_window(chngs, lookup, k, k + 1, 1.0, count_names)
        return {clock_net.get(nm, nm) if nm not in ins else nm: v for nm, v in c.items()} | \
            {clock_net[nm]: v for nm, v in c.items() if nm in clock_net}
    per_period = [_counts(k) for k in range(n)]
    still = {'STATE', *out_pins, *roles['data'], *roles['async_high'], *roles['async_low'],
             *(roles.get('static_high') or []), *(roles.get('static_low') or [])}
    quiet, active = find_windows(per_period, still, cfg)
    if quiet is None or active is None:
        raise RuntimeError(f'no {"quiet" if quiet is None else "active"} window found: {per_period}')

    # SPICE power over each window, from the cell's supply probe.
    rr = RawRead(str(raw), verbose=False)
    trn = f'i(vcp_{inst_name.lower()}_vdd)'
    t = np.array(rr.get_trace('time').get_wave(0))
    p = -np.array(rr.get_trace(trn).get_wave(0)) * np.array(rr.get_trace('v(vdd)').get_wave(0))
    per = float(cfg['conditions']['per_ps']) * 1e-12
    windows = []
    for name, (k0, nk) in (('quiet', quiet), ('active', active)):
        m = (t >= k0 * per) & (t <= (k0 + nk) * per)
        e = float(np.trapezoid(p[m], t[m]))
        cnt = Counter()
        for k in range(k0, k0 + nk):
            cnt.update(per_period[k])
        windows.append({'name': name, 'start_after': {'value': float(k0), 'unit': 'PER'},
                        'n_periods': float(nk), 'measured_power_w': e / (nk * per),
                        'transitions': {k: int(v) for k, v in sorted(cnt.items()) if v}})

    netlist = Path(win._netlist_path).read_text()
    loads, zero = _loads(netlist, {pin: pin for pin in out_pins}, inst_name)
    if clock_known is not None and not any((w['transitions'] or {}).get('CLKB') for w in windows):
        # No internal clock toggles (DG_TDR_6X2's model has none, even if a
        # stale node list names CLKB): the clock energy is on the pins.
        clock_known = None
    calib = build_calibration(tb, cfg, windows, roles, loads, internal, clock_known, zero, clocks)
    calib['source'] = {'cell': cell, 'model_sha': model_sha(cell, cfg),
                       'date': time.strftime('%Y-%m-%d'), 'spice_wiring': False}

    # Never overwrite a hand calibration.
    target = POWER_CONFIG / tb / 'spice_calibration.yml'
    hand = target.exists() and not (rd_yml(str(target)) or {}).get('generated')
    if hand:
        target = target.with_name('spice_calibration.auto.yml')
    target.parent.mkdir(parents=True, exist_ok=True)
    wrt_yml(str(target), calib)
    print(f'[characterize_ff] {tb} ({cell}): quiet {quiet}, active {active} -> {target.name}')
    for w in windows:
        print(f"    {w['name']:6s} {w['measured_power_w'] * 1e6:9.3f} uW  {w['transitions']}")

    # Leakage, then the solve (which needs the testbench's capacitance
    # tables, normally built at its first digital Measure).
    vy = sys.executable
    if not (POWER_CONFIG / tb / 'capacitances.yml').exists():
        for tool in ('generate_default_input_capacitances.py', 'init_static_capacitance.py'):
            subprocess.run([vy, str(_SIMLIB / tool), '--top', tb], cwd=str(_SIMLIB), check=False)
    # In an allowed pair the frozen-transient leakage is only a cross-check
    # (the pair's leakage is the gated quiet window), so a few samples do.
    paired = cell in flip_flops.allowed_cells()
    subprocess.run([vy, str(_SIMLIB / 'characterize_leakage.py'), tb]
                   + (['--max-samples', str(LEAK_SAMPLES_PAIRED)] if paired else [])
                   + ([] if dry or hand else ['--apply']),
                   cwd=str(_SIMLIB), check=False)
    args = [vy, str(_SIMLIB / 'solve_spice_calibration.py'), '--top', tb, '--calib', str(target)]
    if not (dry or hand):
        args.append('--apply')
    subprocess.run(args, cwd=str(_SIMLIB), check=False)
    return {'tb': tb, 'cell': cell, 'calibration': str(target), 'hand': hand}


def solved_clock(cell: str) -> dict[str, float]:
    """The clock-pin capacitances the cell's calibration stored (F)."""
    from lib.glbls import rd_yml
    shared = rd_yml(str(POWER_CONFIG / '_cell_capacitances.yml')) or {}
    caps = (shared.get(cell) or {}).get('capacitances_f') or {}
    return {k: float(v) for k, v in caps.items() if k in ('CLK', 'CP', 'CN')}


def pair_cfg(cfg: dict, pair: dict | None) -> dict:
    """cfg with the pair's own enable_pins (PowerConfig/flip_flops.yml, e.g. L of LR/LER, a load enable)
    added to library.yml's, for this pair only: other pairs use L as a mux select (DLR) or load (TLDR)."""
    extra = (pair or {}).get('enable_pins') or []
    if not extra:
        return cfg
    out = dict(cfg); out['flip_flops'] = dict(cfg['flip_flops'])
    out['flip_flops']['enable_pins'] = list(cfg['flip_flops'].get('enable_pins') or []) + list(extra)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('tops', nargs='*', help='flip-flop testbenches (gated cells use --pair)')
    ap.add_argument('--pair', metavar='CELL', help='a cell of an allowed pair: gated twin first')
    ap.add_argument('--dry', action='store_true', help='solve without --apply')
    args = ap.parse_args()
    cfg = load_config()
    from lib import flip_flops
    if args.pair:
        pair = flip_flops.allowed_cells().get(args.pair)
        if not pair:
            raise SystemExit(f'{args.pair} is not in an allowed pair (PowerConfig/flip_flops.yml)')
        pc = pair_cfg(cfg, pair)
        run(pair['gated']['testbench'], pc, None, args.dry)
        run(pair['ungated']['testbench'], pc, solved_clock(pair['gated']['cell']), args.dry)
        return
    for tb in args.tops:
        cell = next((c for c, p in flip_flops.allowed_cells().items()
                     if tb in (p['gated'].get('testbench'), p['ungated'].get('testbench'))), None)
        pair = flip_flops.allowed_cells().get(cell) if cell else None
        gated = pair is not None and pair['gated']['testbench'] == tb
        run(tb, pair_cfg(cfg, pair), None if (gated or pair is None) else solved_clock(pair['gated']['cell']), args.dry)


if __name__ == '__main__':
    main()
