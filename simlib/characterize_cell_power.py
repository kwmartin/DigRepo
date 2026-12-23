#!/usr/bin/env python3
"""Characterize an async cell's supply energy per input transition, from SPICE.

Reads a transition-class spec (PowerConfig/<Top>/power_classes.yml), splits the
cell's supply energy in the SPICE .raw file into one window per clock period,
labels each period by its (old, new) input vector -- sampled at sample_frac*PER
into the period before and the period itself, the same rule the Verilog power
model in pwr_diglib28_vl.v uses -- and reports energy statistics per vector
pair and per class. See docs/Verilog_Power_Estimate.md, "Async cells:
transition-class power models".

Writes PowerConfig/<Top>/transition_energy.yml. With --apply, also upserts
each class's equivalent capacitance C_k = mean_E_k / (0.5*VDD^2) into the
shared PowerConfig/_cell_capacitances.yml under the spec's `cell`, which is
what the digital power estimate charges each toggle of the fictitious E_* reg.

    vy characterize_cell_power.py --top TST_FADDR_3X2            # report only
    vy characterize_cell_power.py --top TST_FADDR_3X2 --apply    # + shared cell table
    vy characterize_cell_power.py --top TST_HADDRA --auto        # the whole flow

--auto runs the whole flow after a SPICE run of the characterization
testbench (All Input Pairs coverage, Probe Power on the cell):
  1. writes power_classes.yml from the testbench netlist, the cell's Verilog
     module and the run's params, if it doesn't exist yet (init_spec);
  2. with `class_mode: auto` in the spec (the default for a generated spec),
     rebuilds the class table by merging (old->new) input pairs whose
     measured energies lie within +-merge_tol of each other (auto_classes);
  3. calibrates (--apply) and generates the Verilog power model.
"""
from __future__ import annotations

import run_watch
run_watch.install()      # reports repeated reads and slow steps: docs/run_watch.md
import argparse
import os
import re
from pathlib import Path
from lib.folders import NGSPICE_DIR, home_dir
from string import Template

import numpy as np

import init_static_capacitance as isc   # puts lib/ on sys.path
from lib import cell_inventory  # noqa: E402
from pwr_classes import _bits, _pred_env, _vector, classify, pair_key  # noqa: F401

glbls = isc.glbls
rd_yml = glbls.rd_yml
wrt_yml = glbls.wrt_yml

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

_SHARED_CELL_CAPAC_PATH = isc.POWER_CONFIG_ROOT / "_cell_capacitances.yml"

_HDR_TMPLT = """\
$cell: $n_used periods used ($n_skipped skipped), PER = $per_ps ps, VDD = $vdd V
Power = energy in the period / PER, after removing output-load energy.
"""
_TBL_HDR = "  $label  $n  $mean  $lo  $hi  $spread\n"
_TBL_ROW = "  $label  $n  $mean  $lo  $hi  $spread\n"
_PIN_ROW = "  $pin  $n edges  $cap fF  (std $spread%)\n"


def _stats(e: list[float], per_s: float) -> dict:
    p = np.array(e) / per_s
    mean = float(p.mean())
    spread = float(max(p.max() - mean, mean - p.min()) / mean * 100) if mean else 0.0
    return {'n': len(e), 'mean_uw': mean * 1e6, 'min_uw': float(p.min()) * 1e6,
            'max_uw': float(p.max()) * 1e6, 'spread_pct': spread,
            'mean_energy_j': float(np.mean(e))}


def leakage_energy_fn(spec: dict, top: str | None = None):
    """(old_vec, new_vec) -> leakage energy (J) in one period, from the
    cell's leakage_w (characterize_leakage.py --apply): the mean of the two
    states' static power times PER. Period energies have it taken out, so
    class and toggle energies are dynamic only and don't depend on PER (the
    estimator adds leakage separately). None when the cell has no leakage_w
    for these inputs."""
    shared = (rd_yml(str(_SHARED_CELL_CAPAC_PATH)) if _SHARED_CELL_CAPAC_PATH.exists() else {}) or {}
    # the cell this testbench measures, so a variant takes its own leakage
    entry, _ = cell_inventory.cell_numbers(shared, spec.get('cell'),
                                           cell_inventory.measured_cell(top) if top else None)
    lw = (entry or {}).get('leakage_w') or {}
    names = list(spec['inputs'])
    if not lw or list(lw.get('inputs') or []) != names:
        print(f"[characterize_cell_power] {spec.get('cell')}: no leakage_w for inputs {names}; "
              'period energies keep their leakage (run characterize_leakage.py --apply)')
        return None
    by_state, mean = lw.get('by_state') or {}, float(lw['mean'])
    per = float(spec['per_ps']) * 1e-12
    fmt = lambda v: format(v, '0%db' % len(names))
    p = lambda v: float(by_state.get(fmt(v), mean))
    return lambda old, new: 0.5 * (p(old) + p(new)) * per


def period_energies(spec: dict, spec_dir: Path):
    """Return [(k, old_vec, new_vec, E_cell_J, load_J)] for every usable period."""
    from lib.raw_load import RawRead

    raw = RawRead(str((spec_dir / spec['raw_file']).resolve()))
    tr = lambda nm: np.array(raw.get_trace(nm).get_wave(0))
    t = tr('time')
    vdd_v = float(spec['vdd_v'])
    per = float(spec['per_ps']) * 1e-12
    names = list(spec['inputs'])
    vin = {nm: tr(sig) for nm, sig in spec['inputs'].items()}
    i_sup = sum(tr(sig) for sig in spec['supply_traces'])
    p_inst = -i_sup * tr(spec.get('vdd_trace', 'v(vdd)'))

    def vec_at(ts: float) -> int | None:
        bits = {}
        for nm in names:
            v = float(np.interp(ts, t, vin[nm]))
            if abs(v - vdd_v / 2) < 0.3 * vdd_v:   # not at a clean logic level
                return None
            bits[nm] = int(v > vdd_v / 2)
        return _vector(bits, names)

    def energy(t0: float, t1: float) -> float:
        m = (t >= t0) & (t <= t1)
        return float(np.trapezoid(p_inst[m], t[m]))

    frac = float(spec.get('sample_frac', 0.8))
    n_per = int(np.floor(t[-1] / per + 1e-9))
    loads = {out: float(o.get('load_f', 0.0)) for out, o in spec['outputs'].items()}
    out_tr = {o: tr(sig) for o, sig in (spec.get('output_traces') or {}).items()}
    leak = leakage_energy_fn(spec, spec_dir.name)
    rows, skipped = [], 0
    for k in range(max(1, int(spec.get('skip_periods', 1))), n_per):
        old, new = vec_at((k - 1 + frac) * per), vec_at((k + frac) * per)
        if old is None or new is None:
            skipped += 1
            continue
        if out_tr:
            # Measured output toggles (no logic expression needed).
            toggled = [o for o, w in out_tr.items()
                       if (np.interp((k - 1 + frac) * per, t, w) > vdd_v / 2)
                       != (np.interp((k + frac) * per, t, w) > vdd_v / 2)]
        else:
            _, env = classify(_bits(old, names), _bits(new, names), spec)
            toggled = [o for o in loads if env['d' + o]]
        load = sum(0.5 * loads[o] * vdd_v ** 2 for o in toggled)
        e_leak = leak(old, new) if leak else 0.0
        rows.append((k, old, new, energy(k * per, (k + 1) * per) - e_leak, load))
    return rows, skipped


def input_capacitances(spec: dict, spec_dir: Path) -> dict[str, dict]:
    """Pin capacitance of each input in spec['input_drive_traces'], from the
    charge its driver delivers in every period the input toggles:
    C = mean |integral of i over the period| / VDD."""
    from lib.raw_load import RawRead

    drives = spec.get('input_drive_traces') or {}
    if not drives:
        return {}
    raw = RawRead(str((spec_dir / spec['raw_file']).resolve()))
    tr = lambda nm: np.array(raw.get_trace(nm).get_wave(0))
    t = tr('time')
    vdd = float(spec['vdd_v'])
    per = float(spec['per_ps']) * 1e-12
    frac = float(spec.get('sample_frac', 0.8))
    n_per = int(np.floor(t[-1] / per + 1e-9))
    out = {}
    for pin, sig in drives.items():
        i, v = tr(sig), tr(spec['inputs'][pin])
        lvl = [float(np.interp((k + frac) * per, t, v)) > vdd / 2 for k in range(n_per)]
        q = []
        for k in range(max(1, int(spec.get('skip_periods', 1))), n_per):
            if lvl[k] != lvl[k - 1]:
                m = (t >= k * per) & (t <= (k + 1) * per)
                q.append(abs(float(np.trapezoid(i[m], t[m]))))
        if q:
            c = np.array(q) / vdd
            out[pin] = {'n': len(q), 'cap_f': float(c.mean()),
                        'spread_pct': float(c.std() / c.mean() * 100)}
    return out


def characterize(spec: dict, spec_dir: Path) -> dict:
    names = list(spec['inputs'])
    per = float(spec['per_ps']) * 1e-12
    rows, skipped = period_energies(spec, spec_dir)
    by_pair: dict[tuple[int, int], list[float]] = {}
    by_class: dict[str, list[float]] = {}
    unclassified = []
    for k, old, new, e, load in rows:
        e_cell = e - load
        by_pair.setdefault((old, new), []).append(e_cell)
        cls, _ = classify(_bits(old, names), _bits(new, names), spec)
        if cls is None:
            unclassified.append(k)
            continue
        by_class.setdefault(cls, []).append(e_cell)

    fmt = lambda v: format(v, '0%db' % len(names))
    pairs = {}
    for (old, new), e in sorted(by_pair.items()):
        cls, _ = classify(_bits(old, names), _bits(new, names), spec)
        pairs[f'{fmt(old)}->{fmt(new)}'] = {'class': cls, **_stats(e, per)}
    order = ['idle'] + [c['name'] for c in spec['classes']]
    classes = {c: _stats(by_class[c], per) for c in order if c in by_class}
    return {'cell': spec['cell'], 'inputs': names, 'vdd_v': spec['vdd_v'],
            'per_ps': spec['per_ps'], 'n_used': len(rows), 'n_skipped': skipped,
            'unclassified_periods': unclassified, 'classes': classes, 'pairs': pairs,
            'input_capacitances': input_capacitances(spec, spec_dir)}


# ── Spec generation and automatic classes ──────────────────────────────────────

_NGSPICE_ROOT = NGSPICE_DIR          # .../NgSpice/<Top>/ project dirs


def _subckts(netlist: str) -> dict[str, tuple[list[str], list[list[str]]]]:
    """{name: (pins, [instance/device token lists])} from a SPICE netlist,
    continuation lines joined; comment and directive lines dropped. Lines
    outside any .subckt (xschem's top level) are collected under ''."""
    lines = []
    for ln in netlist.splitlines():
        if ln.startswith('+') and lines:
            lines[-1] += ' ' + ln[1:]
        elif ln.strip() and not ln.startswith('*'):
            lines.append(ln)
    out, cur = {'': ([], [])}, ''
    for ln in lines:
        tok = ln.split()
        if tok[0].lower() == '.subckt':
            cur = tok[1]
            out[cur] = ([t for t in tok[2:] if '=' not in t], [])
        elif tok[0].lower() == '.ends':
            cur = ''
        elif not tok[0].startswith('.'):
            out[cur][1].append(tok)
    return out


def _inst(tok: list[str]) -> tuple[str, list[str], str]:
    """(name, nets, model) of an X instance line."""
    plain = [t for t in tok if '=' not in t]
    return plain[0], plain[1:-1], plain[-1]


_SI = {'f': 'e-15', 'p': 'e-12', 'n': 'e-9', 'u': 'e-6', 'm': 'e-3', 'k': 'e3'}


def _spice_value(text: str, params: dict[str, str]) -> float:
    """A SPICE value or quoted expression ('k*0.7F'), SI suffixes allowed,
    with `params` (name -> value text) as its variables."""
    expr = re.sub(r'(?<![\w.])(\d+\.?\d*|\.\d+)([fpnumkFPNUMK])(?![a-zA-Z0-9_])',
                  lambda m: m.group(1) + _SI[m.group(2).lower()], text.strip().strip("'\"{}"))
    env = {k: _spice_value(v, {}) for k, v in params.items() if k != text}
    return float(eval(expr, {'__builtins__': {}}, env))


def _params_of(tok: list[str]) -> dict[str, str]:
    return dict(t.split('=', 1) for t in tok if '=' in t)


def _module_text(cell: str) -> tuple[str, str]:
    """(header, body) of `cell`: diglib28_vl.v, cstm_diglib28_vl.v, else ver_lib/<cell>.v."""
    from gen_pwr_model import original_module
    return original_module(cell)


_DECL_RE = re.compile(r'\b(input|output|inout)\s+(?:wire\s+|reg\s+)?(?:\[\s*(\d+)\s*:\s*(\d+)\s*\]\s*)?')


def _bus_bits(name: str, msb: str | None, lsb: str | None) -> list[str]:
    """S, 3, 0 -> ['S[3]', 'S[2]', 'S[1]', 'S[0]'] (the SPICE pin names); a
    scalar stays as it is."""
    if msb is None:
        return [name]
    hi, lo = int(msb), int(lsb)
    step = -1 if hi >= lo else 1
    return [f'{name}[{i}]' for i in range(hi, lo + step, step)]


def _port_decls(cell: str) -> list[tuple[str, str]]:
    """[(pin, 'input'|'output'|'inout')] of `cell` in port order, buses
    expanded to one entry per bit. Handles both header styles: ANSI
    (`input wire [3:0] S,` in the port list -- DG_MX_4X1) and a plain port
    list with `input A,B;` declarations in the body."""
    header, body = _module_text(cell)
    header, body = re.sub(r'//.*', '', header), re.sub(r'//.*', '', body)
    m = re.search(r'\)\s*\((.*)\)\s*;', header, re.S) or re.search(r'\((.*)\)\s*;', header, re.S)
    plist = m.group(1) if m else ''
    out: list[tuple[str, str]] = []
    if _DECL_RE.search(plist):
        # ANSI: a name inherits the last direction/width given before it.
        direction, msb, lsb = 'input', None, None
        for item in plist.split(','):
            d = _DECL_RE.search(item)
            if d:
                direction, msb, lsb = d.group(1), d.group(2), d.group(3)
                item = item[d.end():]
            name = item.strip()
            if name:
                out += [(b, direction) for b in _bus_bits(name, msb, lsb)]
        return out
    # Plain port list; directions (and widths) from the body declarations.
    decl: dict[str, tuple[str, str | None, str | None]] = {}
    for d in re.finditer(r'^\s*(input|output|inout)\s+(?:wire\s+|reg\s+)?'
                         r'(?:\[\s*(\d+)\s*:\s*(\d+)\s*\]\s*)?([^;]+);', body, re.M):
        for name in d.group(4).split(','):
            if name.strip():
                decl[name.strip()] = (d.group(1), d.group(2), d.group(3))
    for name in (n.strip() for n in plist.split(',')):
        if name:
            direction, msb, lsb = decl.get(name, ('input', None, None))
            out += [(b, direction) for b in _bus_bits(name, msb, lsb)]
    return out


def _verilog_ports(cell: str) -> tuple[list[str], dict[str, str]]:
    """(input pins without supplies, {output: assign expression}) of `cell`
    in diglib28_vl.v. Bus pins are per bit (S[3]..S[0])."""
    decls = _port_decls(cell)
    ins = [n for n, d in decls if d == 'input' and n.upper() not in ('VDD', 'VSS')]
    declared = [n for n, d in decls if d == 'output']
    header, body = _module_text(cell)
    text = re.sub(r'//.*', '', body)
    # assign [#(delay) | #delay] OUT = expr;  -- the delay is optional
    exprs = {m.group(1): ' '.join(m.group(2).split())
             for m in re.finditer(r'^\s*assign\s+(?:#\s*\((?:[^()]|\([^()]*\))*\)\s*|#\s*\S+\s+)?'
                                  r'(\w+)\s*=\s*([^;]+);', text, re.M)}
    # Every declared output, with its logic expression when there is a
    # simple assign for it (None otherwise -- the toggle model doesn't need it).
    outs = {o: exprs.get(o) for o in (declared or list(exprs))}
    return ins, outs


def _py_expr(vexpr: str | None, ins: list[str]) -> str | None:
    """A Verilog assign expression as one Python can evaluate on 0/1 inputs
    (`c ? a : b` becomes `(a if c else b)`), or None when it can't be --
    the outputs are measured from their SPICE traces anyway, and auto
    classes are (old->new) pairs that need no expression."""
    if not vexpr:
        return None
    e = vexpr
    m = re.fullmatch(r'(.+?)\?(.+):(.+)', e)
    if m:
        e = f'(({m.group(2).strip()}) if ({m.group(1).strip()}) else ({m.group(3).strip()}))'
    try:
        for v in range(1 << len(ins)):
            env = {nm: (v >> k) & 1 for k, nm in enumerate(ins)}
            int(eval(e, {'__builtins__': {}}, env))
    except Exception:
        return None
    return e


def _verilog_port_order(cell: str) -> list[str]:
    """`cell`'s module port list, in order, buses per bit."""
    return [n for n, _d in _port_decls(cell)]


def _param(params: dict, name: str) -> float:
    v = str(params[name]).strip().strip("'\"")
    return float(v)


def _model_of(spice_cell: str) -> str:
    """Verilog module of a SPICE subcircuit: the MODEL= of the library symbol
    of that name (what a design's Verilog instantiates), else the subcircuit
    itself if diglib28_vl.v defines it."""
    import gen_pwr_model
    src = gen_pwr_model.SRC_LIB.read_text() + gen_pwr_model.CSTM_LIB.read_text()
    defined = lambda m: bool(re.search(r'^module\s+%s\b' % re.escape(m), src, re.M))
    lib = gen_pwr_model.SRC_LIB.parent
    models = [m.group(1) for sym in sorted(lib.glob(f'*/sym/{spice_cell}.sym'))
              if (m := re.search(r'\bMODEL=(\w+)', sym.read_text(errors='ignore')))]
    # Same-named symbols in two libraries can disagree (INV16_1X1: diglib28
    # says DG_INV16_1X1, which no module defines; km_lib says DG_INV16):
    # prefer a MODEL that diglib28_vl.v defines. The symbol beats a module
    # named like the subcircuit (KM_EMX_4X1.sym: MODEL=DG_EMX_4X1, though
    # diglib28_vl.v also has a KM_EMX_4X1 module).
    for model in models:
        if defined(model):
            return model
    if defined(spice_cell):
        return spice_cell
    return models[0] if models else spice_cell


def init_spec(top: str) -> dict:
    """Build power_classes.yml for characterization testbench `top` from
    <NgSpice>/<top>/<top>.spice (xschem netlist), the DUT's diglib28_vl.v
    module and <top>/params.yml. The DUT is the one X instance that isn't an
    IDL_INV* driver/load; its input nets' IDL drivers give
    input_drive_traces, the IDL loads on its outputs give load_f (their CIN),
    and the stimulus/dummy-load rails become zero_nodes."""
    proj = _NGSPICE_ROOT / top
    netlist = (proj / f'{top}.spice').read_text()
    subs = _subckts(netlist)
    sub_params = {ln.split()[1]: _params_of(ln.split()[2:]) for ln in netlist.splitlines()
                  if ln.lower().startswith('.subckt ')}
    body = subs[top][1] if top in subs else subs[''][1]
    insts = [_inst(t) for t in body if t[0][0] in 'Xx']
    inst_params = {t[0]: _params_of(t) for t in body if t[0][0] in 'Xx'}
    duts = [i for i in insts if not i[2].upper().startswith('IDL_')]
    if len(duts) != 1:
        raise ValueError(f'expected one non-IDL_* instance in {top}, found {[d[0] for d in duts]}')
    dut_name, dut_nets, spice_cell = duts[0]
    pin_net = dict(zip(subs[spice_cell][0], dut_nets))
    # The SPICE subcircuit is named after the symbol (NAND2_2X1); the Verilog
    # module and the _cell_capacitances.yml key are its MODEL (DG_NAND2_2X1).
    cell = _model_of(spice_cell)
    in_pins, outs = _verilog_ports(cell)
    if any(p not in pin_net for p in in_pins):
        # A pin named differently in the symbol and the Verilog module
        # (SE2DIFF_1X2: E vs ENBL). The symbol instantiates the module by
        # position (@pinlist), so match the two port lists by position.
        order = _verilog_port_order(cell)
        if len(order) == len(dut_nets):
            pin_net = dict(zip(order, dut_nets))
    out_pins = [o for o in outs if o in pin_net]

    drives, loads, zero = {}, {}, []
    for name, nets, model in insts:
        if not model.upper().startswith('IDL_') or len(nets) < 2:
            continue
        n_in, n_out = nets[0], nets[1]
        for pin in in_pins:
            if pin_net.get(pin) == n_out:
                drives[pin] = f'i(b.{name.lower()}.blim)'
                zero.append(n_in)
        for pin in out_pins:
            if pin_net.get(pin) == n_in:
                env = {**sub_params.get(model, {}), **inst_params.get(name, {})}
                # The value is the last token that isn't a k=v parameter
                # (IDL_INV1 now writes `CIN IN VSS 1.84F m=1`).
                cin = next((_spice_value([x for x in t if '=' not in x][-1], env)
                            for t in subs[model][1]
                            if t[0].upper() == 'CIN'), 0.0) if model in subs else 0.0
                loads[pin] = loads.get(pin, 0.0) + cin
                zero.append(n_out)
    # A capacitor wired straight to an output (TST_SE2DIFFB_1X2: CLD1 OP VSS
    # 1.8F) is a load too; without it its energy would count as the cell's.
    for t in body:
        if t[0][0] not in 'Cc' or len(t) < 4:
            continue
        for pin in out_pins:
            if pin_net.get(pin) in t[1:3]:
                loads[pin] = loads.get(pin, 0.0) + _spice_value(
                    [x for x in t[3:] if '=' not in x][0], {})

    params = rd_yml(str(proj / 'params.yml')) or {}
    per_ps = (1e12 / _param(params, 'FCLK')) if 'FCLK' in params else _param(params, 'PER') * 1e12
    cfg_dir = isc._power_config_dir(top)
    return {
        'cell': cell,
        'raw_file': os.path.relpath(proj / f'{top}.raw', cfg_dir),
        'vdd_v': _param(params, 'VDD'),
        'per_ps': round(per_ps, 6),
        'sample_frac': 0.8,
        'skip_periods': 1,
        'inputs': {p: f'v({pin_net[p].lower()})' for p in in_pins},
        'input_drive_traces': drives,
        'vdd_trace': 'v(vdd)',
        'supply_traces': [f'i(vcp_{dut_name.lower()}_vdd)'],
        'outputs': {o: {'expr': _py_expr(outs[o], in_pins), 'load_f': loads.get(o, 0.0)}
                    for o in out_pins},
        'output_traces': {o: f'v({pin_net[o].lower()})' for o in out_pins},
        'zero_nodes': sorted(set(zero)),
        'class_mode': 'auto',
        'merge_tol': 0.10,
        'classes': [],
    }


# Fields of power_classes.yml that come from the testbench netlist: re-read on every fit, so a
# changed testbench (a bigger dummy load, designer 2026-11-20) is never fitted with its old loads.
# The rest (model, classes, class_mode, merge_tol, sample_frac, skip_periods) is kept.
_NETLIST_FIELDS = ('raw_file', 'vdd_v', 'per_ps', 'inputs', 'input_drive_traces', 'vdd_trace',
                   'supply_traces', 'output_traces', 'zero_nodes')


def refresh_from_netlist(spec: dict, top: str, spec_path: Path) -> dict:
    """spec with its netlist fields, and each output's load_f, taken from the current netlist;
    written back when anything changed (one line per change printed)."""
    fresh = init_spec(top)
    changed = []
    for key in _NETLIST_FIELDS:
        if spec.get(key) != fresh.get(key):
            changed.append(f'{key}: {spec.get(key)} -> {fresh.get(key)}')
            spec[key] = fresh.get(key)
    outs = spec.setdefault('outputs', {})
    for o, f in fresh['outputs'].items():
        old = (outs.get(o) or {}).get('load_f')
        if old != f['load_f']:
            changed.append(f'outputs.{o}.load_f: {old} -> {f["load_f"]}')
        outs.setdefault(o, {'expr': f['expr']})['load_f'] = f['load_f']
    if changed:
        write_spec(spec, spec_path)
        for c in changed:
            print(f'[characterize_cell_power] {spec_path.parent.name}: testbench changed, {c}')
    return spec


def pair_means(spec: dict, spec_dir: Path) -> dict[str, float]:
    """{'old->new': mean energy (J), load energy removed} of every input
    change seen in the testbench's run."""
    names = list(spec['inputs'])
    per_pair = {**spec, 'classes': []}      # classify() -> None for every change
    rows, _ = period_energies(per_pair, spec_dir)
    by_pair: dict[str, list[float]] = {}
    for _k, old, new, e, load in rows:
        if old != new:
            by_pair.setdefault(pair_key(_bits(old, names), _bits(new, names)), []).append(e - load)
    return {k: float(np.mean(v)) for k, v in by_pair.items()}


def auto_classes(spec: dict, spec_dir: Path) -> tuple[list[dict], list[str]]:
    """One class per group of (old->new) pairs whose mean energies lie within
    +-merge_tol of the group's centre (greedy, ascending energy). Returns
    (classes named E_01.. in ascending energy, pairs never seen in the run)."""
    names = list(spec['inputs'])
    by_pair = pair_means(spec, spec_dir)
    means = sorted((m, k) for k, m in by_pair.items())
    tol = float(spec.get('merge_tol', 0.10))
    groups: list[list[tuple[float, str]]] = []
    for m, k in means:
        if groups and m <= groups[-1][0][0] * (1 + tol) / (1 - tol):
            groups[-1].append((m, k))
        else:
            groups.append([(m, k)])
    classes = [{'name': f'E_{i + 1:02d}', 'pairs': [k for _m, k in g]}
               for i, g in enumerate(groups)]
    n = len(names)
    every = {format(o, f'0{n}b') + '->' + format(w, f'0{n}b')
             for o in range(1 << n) for w in range(1 << n) if o != w}
    return classes, sorted(every - set(by_pair))


def model_testbenches(model: str) -> list[str]:
    """The testbenches with a class spec (PowerConfig/<tb>/power_classes.yml,
    not a toggle model) for `model`: one per cell of the model measured."""
    out = []
    for tb in sorted(cell_inventory.producers().get(model, ())):
        path = isc._power_config_dir(tb) / 'power_classes.yml'
        s = (rd_yml(str(path)) if path.exists() else None) or {}
        if s.get('cell') == model and s.get('model') != 'toggle' and s.get('class_mode') != 'manual':
            out.append(tb)
    return out


def shared_classes(specs: dict[str, tuple[dict, Path]], ref_tb: str) -> list[dict]:
    """One set of classes for a model measured on several cells (designer,
    2026-10-27): the common refinement of each cell's own auto_classes. Two
    (old->new) pairs share a class only if every cell put them in the same
    class, so in every cell a class is at least as tight as its own grouping.
    Named E_01.. in ascending mean energy of the reference cell (ref_tb)."""
    own, means = {}, {}
    for tb, (spec, d) in specs.items():
        if not pair_means(spec, d):
            raise SystemExit(f'{tb}: its run ({spec["raw_file"]}) has no input changes: a later '
                             f'run replaced the characterization run; vy characterize_cells.py {tb}')
        classes, _ = auto_classes(spec, d)
        own[tb] = {k: c['name'] for c in classes for k in c['pairs']}
        means[tb] = pair_means(spec, d)
    order = [ref_tb] + [tb for tb in specs if tb != ref_tb]
    groups: dict[tuple, list[str]] = {}
    for k in sorted(set().union(*own.values())):
        groups.setdefault(tuple(own[tb].get(k) for tb in order), []).append(k)

    def energy(pairs):
        for tb in order:
            seen = [means[tb][k] for k in pairs if k in means[tb]]
            if seen:
                return float(np.mean(seen))
        return 0.0
    ranked = sorted(groups.values(), key=energy)
    return [{'name': f'E_{i + 1:02d}', 'pairs': g} for i, g in enumerate(ranked)]


def fit_shared(model: str, tbs: list[str], shared: dict) -> None:
    """Write the model's shared classes into every cell's spec, then fit and
    apply each cell on them (this script with --shared-done), the reference
    cell first: it writes the model's Verilog power model."""
    import subprocess, sys as _sys
    paths = {tb: isc._power_config_dir(tb) / 'power_classes.yml' for tb in tbs}
    specs = {tb: (rd_yml(str(p)), p.parent) for tb, p in paths.items()}
    on = (shared.get(model) or {}).get('characterized_on')
    ref_tb = next((tb for tb in tbs if cell_inventory.measured_cell(tb) == on), tbs[0])
    classes = shared_classes(specs, ref_tb)
    print(f"[characterize_cell_power] {model}: {len(classes)} classes shared by "
          f"{', '.join(tbs)} (each cell's own: "
          + ', '.join(f"{tb} {len(auto_classes(s, d)[0])}" for tb, (s, d) in specs.items()) + ')')
    for tb, (spec, _d) in specs.items():
        spec['classes'], spec['class_mode'] = classes, 'shared'
        spec['shared_with'] = [ref_tb] + [t for t in tbs if t != ref_tb]   # the reference first
        spec.pop('reference_testbench', None)
        write_spec(spec, paths[tb])
    for tb in [ref_tb] + [t for t in tbs if t != ref_tb]:
        print(f'[characterize_cell_power] --- {tb} ---', flush=True)
        subprocess.run([_sys.executable, str(Path(__file__).resolve()), '--top', tb,
                        '--auto', '--shared-done'], check=False)


def write_spec(spec: dict, path: Path) -> None:
    """Write a spec with a header comment (yaml.safe_dump, insertion order)."""
    import yaml
    hdr = setTmplt(_SPEC_HDR, {'cell': spec['cell']})
    path.write_text(hdr + yaml.safe_dump(spec, sort_keys=False, default_flow_style=None, width=100))


_SPEC_HDR = """# Transition-class power model spec for $cell -- generated by
# characterize_cell_power.py --auto (see docs/Verilog_Power_Estimate.md, "Async
# cells: transition-class power models"). Edit freely: with class_mode: auto
# the classes are rebuilt from the SPICE run on every --auto; set
# class_mode: manual to keep a hand-edited class table.
"""


def report(res: dict) -> str:
    out = setTmplt(_HDR_TMPLT, {'cell': res['cell'], 'n_used': res['n_used'],
                                'n_skipped': res['n_skipped'], 'per_ps': res['per_ps'],
                                'vdd': res['vdd_v']})

    def table(title: str, rows: dict, label_of) -> str:
        s = '\n' + title + '\n'
        s += setTmplt(_TBL_HDR, {'label': f"{'':<22}", 'n': f"{'n':>4}",
                                 'mean': f"{'mean uW':>8}", 'lo': f"{'min':>7}",
                                 'hi': f"{'max':>7}", 'spread': f"{'spread':>7}"})
        for key, st in rows.items():
            s += setTmplt(_TBL_ROW, {
                'label': f'{label_of(key, st):<22}', 'n': f"{st['n']:>4}",
                'mean': f"{st['mean_uw']:>8.2f}", 'lo': f"{st['min_uw']:>7.2f}",
                'hi': f"{st['max_uw']:>7.2f}", 'spread': f"{st['spread_pct']:>6.0f}%"})
        return s

    out += table('Per class:', res['classes'], lambda k, st: k)
    out += table(f"Per (old->new) pair, bits {'/'.join(res['inputs'])}:", res['pairs'],
                 lambda k, st: f"{k}  {st['class'] or '?'}")
    if res.get('input_capacitances'):
        out += '\nInput pin capacitance (charge per edge / VDD):\n'
        for pin, st in res['input_capacitances'].items():
            out += setTmplt(_PIN_ROW, {'pin': f'{pin:<6}', 'n': f"{st['n']:>4}",
                                       'cap': f"{st['cap_f'] * 1e15:.3f}",
                                       'spread': f"{st['spread_pct']:.0f}"})
    if res['unclassified_periods']:
        out += f"\nUnclassified periods (no class matched): {res['unclassified_periods']}\n"
    return out


FIT_BLOCK = 16      # periods per block for the toggle-fit error


def characterize_toggle(spec: dict, spec_dir: Path) -> dict:
    """Plain-gate model: input-pin capacitances plus, per output, the cell's
    energy per output toggle (load energy removed), as an equivalent internal
    capacitance C_int = mean E / (0.5*VDD^2). Output toggles are read from
    the SPICE output voltages (sampled at sample_frac*PER, like the inputs),
    so no logic expression is needed. Input-change (internal) and
    output-toggle capacitances come from one least-squares fit over all
    periods."""
    from lib.raw_load import RawRead

    raw = RawRead(str((spec_dir / spec['raw_file']).resolve()))
    tr = lambda nm: np.array(raw.get_trace(nm).get_wave(0))
    t = tr('time')
    vdd = float(spec['vdd_v'])
    per = float(spec['per_ps']) * 1e-12
    frac = float(spec.get('sample_frac', 0.8))
    i_sup = sum(tr(sig) for sig in spec['supply_traces'])
    p_inst = -i_sup * tr(spec.get('vdd_trace', 'v(vdd)'))
    traces = {n: tr(sig) for n, sig in {**spec['inputs'], **spec['output_traces']}.items()}

    def level(name: str, ts: float) -> int | None:
        v = float(np.interp(ts, t, traces[name]))
        return None if abs(v - vdd / 2) < 0.3 * vdd else int(v > vdd / 2)

    outs = list(spec['output_traces'])
    ins = list(spec['inputs'])
    loads = {o: float(spec['outputs'][o].get('load_f', 0.0)) for o in outs}
    leak = leakage_energy_fn(spec, spec_dir.name)
    rows, skipped = [], 0
    n_per = int(np.floor(t[-1] / per + 1e-9))
    for k in range(max(1, int(spec.get('skip_periods', 1))), n_per):
        t0, t1 = (k - 1 + frac) * per, (k + frac) * per
        lv = {n: (level(n, t0), level(n, t1)) for n in traces}
        if any(a is None or b is None for a, b in lv.values()):
            skipped += 1
            continue
        m = (t >= k * per) & (t <= (k + 1) * per)
        e_leak = (leak(_vector({n: lv[n][0] for n in ins}, ins),
                       _vector({n: lv[n][1] for n in ins}, ins)) if leak else 0.0)
        rows.append((float(np.trapezoid(p_inst[m], t[m])) - e_leak,
                     [n for n in ins if lv[n][0] != lv[n][1]],
                     [(o, lv[o][1]) for o in outs if lv[o][0] != lv[o][1]]))

    # One non-negative least-squares fit over every period with a change:
    #   E - load energy = sum(changed inputs) Ci_int + sum(toggled outputs) Co_int
    # (both as 0.5*C*VDD^2). Fitting the two together matters when several
    # inputs change at once (random stimulus of a wide cell): first taking
    # Ci_int from the no-toggle periods and subtracting it from the toggle
    # periods over-subtracted (DG_MX_4X1: Co_int -4 fF).
    from scipy.optimize import nnls
    half = 0.5 * vdd ** 2
    fit_rows = [(e, ch, tg) for e, ch, tg in rows if ch or tg]
    a = np.array([[float(n in ch) for n in ins] + [float(any(o == x for x, _v in tg)) for o in outs]
                  for _e, ch, tg in fit_rows]) * half
    b = np.array([e - sum(half * loads[o] for o, _v in tg) for e, _ch, tg in fit_rows])
    # A small penalty on the input terms: where an input change always comes
    # with an output toggle (an inverter) the two columns are identical, and
    # the energy then goes to the output toggle -- the model's main term.
    lam = 1e-3 * float(np.sqrt(len(fit_rows))) * half
    a_pen = np.vstack([a, np.hstack([lam * np.eye(len(ins)), np.zeros((len(ins), len(outs)))])])
    b_pen = np.concatenate([b, np.zeros(len(ins))])
    sol, _ = nnls(a_pen, b_pen) if len(fit_rows) else (np.zeros(len(ins) + len(outs)), 0.0)
    c_in = dict(zip(ins, map(float, sol[:len(ins)])))
    c_out = dict(zip(outs, map(float, sol[len(ins):])))
    # Fit error over blocks of FIT_BLOCK periods: per period it is large by
    # construction (the supply charges a rising output, not a falling one,
    # while the model charges each toggle half), and it is the energy over
    # many periods that the estimate has to get right.
    nb = len(fit_rows) // FIT_BLOCK
    if nb:
        blk = lambda v: v[:nb * FIT_BLOCK].reshape(nb, FIT_BLOCK).sum(axis=1)
        mb, fb = blk(b), blk(a @ sol)
        fit_err = float(np.sqrt(np.mean((fb - mb) ** 2)) / abs(np.mean(mb)) * 100) if np.mean(mb) else 0.0
    else:
        fit_err = 0.0
    in_es: dict[str, list[float]] = {n: [] for n in ins}
    quiet = []
    for e, changed, toggled in rows:
        if changed and not toggled:
            quiet.append(e)
        for n in changed:
            in_es[n].append(e)

    # Per-output statistics of the cell energy left after the load and the
    # fitted input part (for the report; the capacitance is the fit's).
    per_out: dict[str, list[float]] = {o: [] for o in outs}
    by_edge: dict[str, dict[str, list[float]]] = {o: {'rise': [], 'fall': []} for o in outs}
    for e, changed, toggled in rows:
        if not toggled:
            continue
        e_cell = (e - sum(half * loads[o] for o, _v in toggled)
                  - sum(half * c_in[n] for n in changed))
        for o, new_v in toggled:
            per_out[o].append(e_cell / len(toggled))
            by_edge[o]['rise' if new_v else 'fall'].append(e_cell / len(toggled))
    outputs = {}
    for o, es in per_out.items():
        if es:
            st = _stats(es, per)
            st['internal_cap_f'] = c_out[o]
            # Rising and falling edges differ a lot (the supply delivers the
            # charge on a rising output), so `spread` mixes two populations;
            # these show each one.
            st['by_edge'] = {d: _stats(v, per) for d, v in by_edge[o].items() if v}
            outputs[o] = st
    input_internal = {n: {'n': len(v), 'internal_cap_f': c_in[n]} for n, v in in_es.items() if v}
    used = len(rows)
    return {'cell': spec['cell'], 'model': 'toggle', 'inputs': list(spec['inputs']),
            'vdd_v': spec['vdd_v'], 'per_ps': spec['per_ps'], 'n_used': used,
            'n_skipped': skipped, 'outputs': outputs, 'input_internal': input_internal,
            'no_toggle_periods': _stats(quiet, per) if quiet else None,
            'fit_rms_pct': fit_err,
            'input_capacitances': input_capacitances(spec, spec_dir)}


def report_toggle(res: dict) -> str:
    lines = [f"{res['cell']}: plain-gate model, {res['n_used']} periods used "
             f"({res['n_skipped']} skipped), PER = {res['per_ps']} ps, VDD = {res['vdd_v']} V"]
    for o, st in res['outputs'].items():
        edges = ', '.join(f"{d} {e['n']} x {e['mean_uw']:.3f} uW (spread {e['spread_pct']:.0f}%)"
                          for d, e in st.get('by_edge', {}).items())
        lines.append(f"  output {o}: {st['n']} toggles, {st['mean_uw']:.3f} uW/period, "
                     f"C_int {st['internal_cap_f'] * 1e15:.3f} fF  [{edges}]")
    q = res.get('no_toggle_periods')
    if q:
        lines.append(f"  inputs changed, no output toggle: {q['n']} periods, "
                     f"{q['mean_uw']:.3f} uW/period")
    lines.append(f"  least-squares fit (input changes + output toggles): rms error "
                 f"{res.get('fit_rms_pct', 0.0):.1f}% of the energy per {FIT_BLOCK} periods")
    for pin, st in (res.get('input_internal') or {}).items():
        lines.append(f"  pin {pin} internal: {st['internal_cap_f'] * 1e15:.3f} fF per change "
                     f"({st['n']} changes)")
    for pin, st in (res.get('input_capacitances') or {}).items():
        lines.append(f"  pin {pin}: {st['n']} edges, {st['cap_f'] * 1e15:.3f} fF "
                     f"(spread {st['spread_pct']:.0f}%)")
    return '\n'.join(lines)


def apply_shared_toggle(res: dict, top: str | None = None) -> dict[str, float]:
    """Upsert the plain-gate model into _cell_capacitances.yml under the
    cell: input_capacitances_f and output_internal_capacitances_f (the
    latter added by init_static_capacitance.py to the net each output
    drives). Under variants[<symbol>] when testbench `top` measures another
    cell of the model than the one its entry was measured on."""
    shared = (rd_yml(str(_SHARED_CELL_CAPAC_PATH)) if _SHARED_CELL_CAPAC_PATH.exists() else {}) or {}
    cell = cell_inventory.shared_slot(shared, res['cell'],
                                      cell_inventory.measured_cell(top) if top else None)
    internal = {o: st['internal_cap_f'] for o, st in res['outputs'].items()}
    in_internal = {p: st['internal_cap_f'] for p, st in (res.get('input_internal') or {}).items()}
    pins = {pin: st['cap_f'] for pin, st in (res.get('input_capacitances') or {}).items()}
    # Replace, not merge: a re-run may name the pins differently (S3 before
    # DG_MX_4X1 got bus ports, S[3] after), and a stale key would stay.
    for key, vals in (('output_internal_capacitances_f', internal),
                      ('input_internal_capacitances_f', in_internal),
                      ('input_capacitances_f', pins)):
        if vals:
            cell[key] = vals
    wrt_yml(str(_SHARED_CELL_CAPAC_PATH), shared)
    return {**{f'out {o}': c for o, c in internal.items()},
            **{f'pin {p} internal': c for p, c in in_internal.items()},
            **{f'pin {p}': c for p, c in pins.items()}}


def apply_shared(res: dict, top: str | None = None) -> dict[str, float]:
    """Upsert C_k = mean_E_k / (0.5*VDD^2) for every non-idle class into
    _cell_capacitances.yml under the cell's name (under variants[<symbol>]
    as in apply_shared_toggle)."""
    vdd = float(res['vdd_v'])
    caps = {cls: st['mean_energy_j'] / (0.5 * vdd ** 2)
            for cls, st in res['classes'].items() if cls != 'idle'}
    shared = (rd_yml(str(_SHARED_CELL_CAPAC_PATH)) if _SHARED_CELL_CAPAC_PATH.exists() else {}) or {}
    cell = cell_inventory.shared_slot(shared, res['cell'],
                                      cell_inventory.measured_cell(top) if top else None)
    # Replace, not merge: a re-run can have fewer classes, and a stale E_nn
    # left behind would belong to some other set of pairs.
    cell['capacitances_f'] = caps
    pins = {pin: st['cap_f'] for pin, st in (res.get('input_capacitances') or {}).items()}
    if pins:
        cell.setdefault('input_capacitances_f', {}).update(pins)
    wrt_yml(str(_SHARED_CELL_CAPAC_PATH), shared)
    return {**caps, **{f'pin {p}': c for p, c in pins.items()}}


def _drop_class_model(top: str, spec_path: Path) -> None:
    """Retire a transition-class model before a --toggle calibration of the
    same cell (e.g. an 8-input mux first calibrated --auto): its spec, its
    Verilog power model, its power_models.yml swap entry and its class
    capacitances. Everything removed is backed up first."""
    import shutil
    from datetime import date
    import gen_pwr_model
    cell = (rd_yml(str(spec_path)) or {}).get('cell')
    backup = home_dir() / f'leftovers-{date.today().isoformat()}' / 'class-to-toggle' / top
    backup.mkdir(parents=True, exist_ok=True)
    pm_path = _NGSPICE_ROOT / top / 'power_models.yml'
    for f in (spec_path, gen_pwr_model.PWR_LIB, pm_path, _SHARED_CELL_CAPAC_PATH):
        if f.exists():
            shutil.copy2(f, backup / f.name)
    spec_path.rename(backup / (spec_path.name + '.moved'))
    if cell and gen_pwr_model.PWR_LIB.exists():
        pat = re.compile(r'\n`ifdef PWR_%s\n.*?`endif // PWR_%s\n' % (cell, cell), re.S)
        gen_pwr_model.PWR_LIB.write_text(pat.sub('\n', gen_pwr_model.PWR_LIB.read_text()))
    if cell and pm_path.exists():
        swap = [str(c) for c in ((rd_yml(str(pm_path)) or {}).get('swap') or []) if str(c) != cell]
        pm_path.write_text(setTmplt('swap: [$cells]\n', {'cells': ', '.join(swap)}))
    shared = (rd_yml(str(_SHARED_CELL_CAPAC_PATH)) if _SHARED_CELL_CAPAC_PATH.exists() else {}) or {}
    if cell in shared:
        shared[cell].pop('capacitances_f', None)
        wrt_yml(str(_SHARED_CELL_CAPAC_PATH), shared)
    print(f'[characterize_cell_power] {cell}: class model retired for the toggle model '
          f'(backups in {backup})')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--top', required=True, help='characterization testbench, e.g. TST_FADDR_3X2')
    ap.add_argument('--spec', help='spec file (default PowerConfig/<top>/power_classes.yml)')
    ap.add_argument('--apply', action='store_true',
                    help='write class capacitances into PowerConfig/_cell_capacitances.yml')
    ap.add_argument('--auto', action='store_true',
                    help='whole flow: create the spec if missing, rebuild auto classes, '
                         'apply, and generate the Verilog power model')
    ap.add_argument('--shared-done', action='store_true',
                    help=argparse.SUPPRESS)     # fit_shared: the classes are already written
    ap.add_argument('--toggle', action='store_true',
                    help='plain-gate flow (INV/BUF/NAND/NOR): create the spec if missing, '
                         'measure input-pin capacitances and the energy per output toggle, '
                         'apply; no classes, no power model')
    args = ap.parse_args()

    cfg_dir = isc._power_config_dir(args.top)
    spec_path = Path(args.spec) if args.spec else cfg_dir / 'power_classes.yml'
    if args.toggle:
        if spec_path.exists() and (rd_yml(str(spec_path)) or {}).get('model') != 'toggle':
            _drop_class_model(args.top, spec_path)
        if not spec_path.exists():
            spec = init_spec(args.top)
            spec['model'] = 'toggle'
            for key in ('class_mode', 'merge_tol'):
                spec.pop(key, None)
            write_spec(spec, spec_path)
            print(f'[characterize_cell_power] created {spec_path}')
        spec = refresh_from_netlist(rd_yml(str(spec_path)), args.top, spec_path)
        res = characterize_toggle(spec, spec_path.parent)
        out_path = cfg_dir / 'transition_energy.yml'
        wrt_yml(str(out_path), res)
        print(report_toggle(res))
        print(f'[characterize_cell_power] wrote {out_path}')
        caps = apply_shared_toggle(res, args.top)
        print(f"[characterize_cell_power] {_SHARED_CELL_CAPAC_PATH}: {res['cell']} <- "
              + ', '.join(f'{k}={v * 1e15:.3f} fF' for k, v in caps.items()))
        import subprocess, sys as _sys
        if not (cfg_dir / 'input_capacitances.yml').exists():
            subprocess.run([_sys.executable,
                            str(isc._SCRIPT_DIR / 'generate_default_input_capacitances.py'),
                            '--top', args.top], check=False)
        subprocess.run([_sys.executable, str(isc._SCRIPT_DIR / 'init_static_capacitance.py'),
                        '--top', args.top], check=False)
        return
    if args.auto and not spec_path.exists():
        write_spec(init_spec(args.top), spec_path)
        print(f'[characterize_cell_power] created {spec_path}')
    spec = refresh_from_netlist(rd_yml(str(spec_path)), args.top, spec_path)
    # A variant (SE2DIFFb_1X2 of DG_SE2DIFF_1X2, whose entry was measured on
    # SE2DIFF_1X2) is fitted on the reference cell's classes: the model has
    # one Verilog power model, whose E_* regs those classes define.
    shared_now = (rd_yml(str(_SHARED_CELL_CAPAC_PATH)) if _SHARED_CELL_CAPAC_PATH.exists() else {}) or {}
    ref_tb = cell_inventory.reference_testbench(args.top, spec['cell'], shared_now)
    # A model with several class-fitted cells shares one finer set of classes
    # (shared_classes, designer 2026-10-27): all its cells are refitted.
    if args.auto and not args.shared_done and spec.get('class_mode') in ('auto', 'reference', 'shared'):
        tbs = model_testbenches(spec['cell'])
        if len(tbs) > 1:
            fit_shared(spec['cell'], tbs, shared_now)
            return
    if ref_tb and spec.get('class_mode') != 'shared':
        ref_spec = rd_yml(str(isc._power_config_dir(ref_tb) / 'power_classes.yml')) or {}
        spec['classes'], spec['class_mode'] = ref_spec.get('classes') or [], 'reference'
        spec['reference_testbench'] = ref_tb
        write_spec(spec, spec_path)
        print(f"[characterize_cell_power] {args.top} measures a variant of {spec['cell']}: "
              f"fitted on the classes of {ref_tb}, its Verilog power model left as it is")
    if args.auto and spec.get('class_mode') == 'auto':
        spec['classes'], unseen = auto_classes(spec, spec_path.parent)
        write_spec(spec, spec_path)
        print(f"[characterize_cell_power] {len(spec['classes'])} auto classes "
              f"(merge_tol {spec.get('merge_tol', 0.10)}) written to {spec_path}")
        if unseen:
            print(f'[characterize_cell_power] WARNING: pairs never seen in this run '
                  f'(no energy charged for them): {unseen}')
    if args.auto:
        args.apply = True
    res = characterize(spec, spec_path.parent)
    out_path = cfg_dir / 'transition_energy.yml'
    wrt_yml(str(out_path), res)
    print(report(res))
    print(f'[characterize_cell_power] wrote {out_path}')
    if args.apply:
        caps = apply_shared(res, args.top)
        print(f"[characterize_cell_power] {_SHARED_CELL_CAPAC_PATH}: {res['cell']} <- "
              + ', '.join(f'{k}={v * 1e15:.3f} fF' for k, v in caps.items()))
        # Rebuild this testbench's capacitances.yml so the new pin values reach
        # its input nets (other designs pick them up on their next rebuild).
        import subprocess, sys as _sys
        if not (cfg_dir / 'input_capacitances.yml').exists():
            subprocess.run([_sys.executable,
                            str(isc._SCRIPT_DIR / 'generate_default_input_capacitances.py'),
                            '--top', args.top], check=False)
        r = subprocess.run([_sys.executable, str(isc._SCRIPT_DIR / 'init_static_capacitance.py'),
                            '--top', args.top], check=False)
        if r.returncode:
            print(f'[characterize_cell_power] WARNING: capacitances.yml rebuild failed for '
                  f'{args.top} (run the iVerilog pipeline once, then re-run --apply)')
    if args.auto:
        import gen_pwr_model
        rel = spec_path.resolve()
        rel = rel.relative_to(isc._SCRIPT_DIR) if rel.is_relative_to(isc._SCRIPT_DIR) else rel
        try:
            if not ref_tb:      # a variant keeps the reference cell's model
                out = gen_pwr_model.write_module(spec, f'SimLib/{rel}')
                print(f"[characterize_cell_power] wrote PWR_{spec['cell']} model to {out}")
        except ValueError as exc:
            # A ver_lib cell (not in diglib28_vl.v) has no Verilog power model
            # yet; Swift synthesizes its E_* events without one.
            print(f"[characterize_cell_power] WARNING: no iVerilog power model for "
                  f"{spec['cell']} ({exc}); Swift power still uses its classes")
        # Swap the model in for this testbench's iVerilog runs: add the cell to
        # <proj>/power_models.yml, keeping any other cells already listed.
        pm_path = _NGSPICE_ROOT / args.top / 'power_models.yml'
        pm = (rd_yml(str(pm_path)) if pm_path.exists() else {}) or {}
        swap = [str(c) for c in (pm.get('swap') or [])]
        if spec['cell'] not in swap:
            swap.append(spec['cell'])
            pm_path.write_text(setTmplt('swap: [$cells]\n', {'cells': ', '.join(swap)}))
            print(f"[characterize_cell_power] added {spec['cell']} to {pm_path}")
        else:
            print(f"[characterize_cell_power] {pm_path} already swaps {spec['cell']}")


if __name__ == '__main__':
    main()
