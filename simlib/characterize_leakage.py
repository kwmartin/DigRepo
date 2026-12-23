#!/usr/bin/env python3
"""Characterize a cell's static (leakage) power from SPICE: one .op per input vector.

For a characterization testbench TST_<cell> that already has its transition
energies (PowerConfig/TST_<cell>/power_classes.yml) and a probed netlist
(TST_<cell>_probed.spice, written whenever the cell's supply is probed),
every PWL stimulus source is replaced by a DC source and one ngspice run
steps through the input vectors with `alter` + `op`, printing the cell's
supply-probe current. Same .temp, VDD and models as the transient run.

    vy characterize_leakage.py TST_FADDR_3X2 TST_NAND2_2X1   # measure, report
    vy characterize_leakage.py --all --apply                 # every cell with a spec
    vy characterize_leakage.py --status                      # which cells lack leakage_w

--apply stores, under the cell in PowerConfig/_cell_capacitances.yml:

    leakage_w: {mean: <W>, by_state: {'010': <W>, ...}, temp_c: 53, vdd_v: 0.8}

where a state is the input vector in power_classes.yml `inputs` order
(first = MSB), the same as transition_energy.yml pair keys. Cells with more
than --max-inputs inputs get --n-random random vectors instead of all 2^n.
"""
from __future__ import annotations

import run_watch
run_watch.install()      # reports repeated reads and slow steps: docs/run_watch.md
import argparse
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from lib.folders import NGSPICE_DIR
from string import Template

import init_static_capacitance as isc   # puts lib/ on sys.path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib.spice_netlist import fix_xschem_netlist, parse_spice_subckts  # noqa: E402
from lib import cell_inventory  # noqa: E402

glbls = isc.glbls
rd_yml, wrt_yml = glbls.rd_yml, glbls.wrt_yml
setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

_NGSPICE_ROOT = NGSPICE_DIR
_SHARED = isc.POWER_CONFIG_ROOT / '_cell_capacitances.yml'

_DECK = '''* $top leakage: one .op per input vector (characterize_leakage.py)
$header
.inc $netlist
$sources
.control
$pre_osdi
set numdgt=6
$steps
.endc
.end
'''
_STEP = '''$alters
$run
$pins
'''
_MAX_LEAK_W = 1e-3        # a cell's static power above this is a bad solve
_CONTENTION_X = 20.0      # contention: this many times the lowest state ...
_CONTENTION_MIN_W = 10e-6  # ... and above this (a stack-effect gate spans 3-500 nW)
_REPORT = '''$cell leakage at $temp_c C, VDD = $vdd V, $n states: mean $mean_nw nW
(min $min_nw nW at $min_state, max $max_nw nW at $max_state)$contention
'''

_PWL_SRC_RE = re.compile(r'^(V\S+)\s+(\S+)\s+(\S+)\s+PWL\s*\(', re.IGNORECASE)
_TRACE_RE = re.compile(r'^\s*[vi]\(\s*(.+?)\s*\)\s*$', re.IGNORECASE)


def _testbench_parts(tb_text: str) -> tuple[str, list[tuple[str, str, str]], str]:
    """(header up to the netlist .inc, [(source, node+, node-) of every PWL
    source], the pre_osdi line). Constant sources (VVDD, VVSS) stay in the
    rest of the deck, which is kept apart from the PWL bodies."""
    lines = tb_text.splitlines()
    header, sources, keep, pre_osdi = [], [], [], ''
    i, seen_inc = 0, False
    while i < len(lines):
        ln = lines[i]
        if not seen_inc:
            if re.match(r'^\s*\.inc\s', ln, re.IGNORECASE):
                seen_inc = True
            else:
                header.append(ln)
            i += 1
            continue
        m = _PWL_SRC_RE.match(ln)
        if m:
            sources.append((m.group(1), m.group(2), m.group(3)))
            i += 1
            while i < len(lines) and lines[i].startswith('+'):
                i += 1
            continue
        if re.match(r'^\s*\.control\b', ln, re.IGNORECASE):
            while i < len(lines) and not re.match(r'^\s*\.endc\b', lines[i], re.IGNORECASE):
                if lines[i].strip().startswith('pre_osdi'):
                    pre_osdi = lines[i].strip()
                i += 1
            i += 1
            continue
        if not re.match(r'^\s*\.end\b', ln, re.IGNORECASE):
            keep.append(ln)
        i += 1
    return '\n'.join(header + keep), sources, pre_osdi


def _input_drives(netlist: str, sources: list[tuple[str, str, str]],
                  nets: dict[str, str]) -> dict[str, tuple[str, bool]]:
    """{input: (source name, inverted)}: each cell input is driven either by
    a stimulus source directly, or through one IDL inverter from it."""
    src_by_node = {n.upper(): v for v, n, _m in sources}
    top = next(iter(parse_spice_subckts(fix_xschem_netlist(netlist)).values()), None)
    inv_in = {}
    for inst in (top.instances if top else []):
        if inst['subckt'].upper().startswith('IDL_INV') and len(inst['nets']) >= 2:
            inv_in[inst['nets'][1].upper()] = inst['nets'][0].upper()
    drives = {}
    for name, net in nets.items():
        n = net.upper()
        if n in src_by_node:
            drives[name] = (src_by_node[n], False)
        elif inv_in.get(n) in src_by_node:
            drives[name] = (src_by_node[inv_in[n]], True)
        else:
            raise ValueError(f'input {name} ({net}): no stimulus source drives it')
    return drives


def _states(n: int, max_inputs: int, n_random: int, seed: int = 1) -> list[int]:
    if n <= max_inputs:
        return list(range(2 ** n))
    rng = random.Random(seed)
    return sorted(rng.sample(range(2 ** n), n_random))


def raw_path_for(top: str, spec: dict, raw_dir: Path | None = None) -> Path:
    """The characterization .raw: <raw_dir>/<top>/<top>.raw, or the spec's
    raw_file (relative to its folder)."""
    if raw_dir is not None:
        return Path(raw_dir) / top / f'{top}.raw'
    return (isc._power_config_dir(top) / spec['raw_file']).resolve()


def observed_states(spec: dict, raw: Path) -> list[int]:
    """Input vectors the transient characterization held, sampled at
    (k + sample_frac)*PER like characterize_cell_power.period_energies.
    Only these are legal: a one-hot select or a differential pair driven
    to some other vector is in contention, not leaking."""
    import numpy as np
    from lib.raw_load import RawRead
    from pwr_classes import _vector
    rr = RawRead(str(raw))
    tr = lambda nm: np.array(rr.get_trace(nm).get_wave(0))
    t = tr('time')
    vdd = float(spec['vdd_v'])
    per = float(spec['per_ps']) * 1e-12
    frac = float(spec.get('sample_frac', 0.8))
    names = list(spec['inputs'])
    vin = {nm: tr(sig) for nm, sig in spec['inputs'].items()}
    seen = set()
    for k in range(max(1, int(spec.get('skip_periods', 1))), int(np.floor(t[-1] / per + 1e-9))):
        ts = (k + frac) * per
        lv = {nm: float(np.interp(ts, t, vin[nm])) for nm in names}
        if all(abs(v - vdd / 2) >= 0.3 * vdd for v in lv.values()):
            seen.add(_vector({nm: int(v > vdd / 2) for nm, v in lv.items()}, names))
    return sorted(seen)


def measure(top: str, max_inputs: int = 6, n_random: int = 64,
            raw_dir: Path | None = None) -> dict:
    """Run the .op sweep for one testbench; return the leakage result.
    States are those the transient run held when its .raw is there, else
    all 2^n (or a random sample above max_inputs)."""
    spec_path = isc._power_config_dir(top) / 'power_classes.yml'
    spec = rd_yml(str(spec_path)) or {}
    proj = _NGSPICE_ROOT / top
    netlist_path = proj / f'{top}_probed.spice'
    if not netlist_path.exists():
        raise FileNotFoundError(f'{netlist_path.name} missing: probe the cell supply and run once')
    netlist = netlist_path.read_text()
    tb_text = (proj / f'{top}_tb.sp').read_text()
    header, sources, pre_osdi = _testbench_parts(tb_text)

    names = list(spec['inputs'])
    nets = {k: _TRACE_RE.match(v).group(1) for k, v in spec['inputs'].items()}
    probes = [t for t in spec.get('supply_traces') or []]
    for t in probes:
        vname = _TRACE_RE.match(t).group(1)
        if not re.search(r'^' + re.escape(vname) + r'\s', netlist, re.IGNORECASE | re.MULTILINE):
            raise ValueError(f'{t}: no such probe source in {netlist_path.name}')
    drives = _input_drives(netlist, sources, nets)
    vdd = float(spec.get('vdd_v', 0.8))
    m = re.search(r'^\s*\.temp\s+(\S+)', tb_text, re.IGNORECASE | re.MULTILINE)
    temp_c = float(m.group(1)) if m else 27.0

    raw = raw_path_for(top, spec, raw_dir)
    if raw.exists():
        states, states_from = observed_states(spec, raw), 'transient'
    else:
        states, states_from = _states(len(names), max_inputs, n_random), 'all/random'
        print(f'[characterize_leakage] {top}: no {raw.name}; using {len(states)} '
              f'unconstrained states (contention states would leak hugely)')
    fmt = lambda v: format(v, '0%db' % len(names))
    ctx = dict(top=top, header=header, netlist=netlist_path, pre_osdi=pre_osdi, sources=sources,
               names=names, nets=nets, drives=drives, probes=probes, vdd=vdd, proj=proj)
    by_state = _sweep(ctx, [fmt(v) for v in states], 'op')
    # A DC solve can land on a spurious solution (DG_NOR1_3X1 at 111: +3.9 mA
    # out of the cell). Implausible states are re-measured by a transient from
    # zero (uic) that settles 1 ns, averaging its last 200 ps.
    odd = [st for st, w in by_state.items() if w <= 0 or w > _MAX_LEAK_W]
    if odd:
        print(f'[characterize_leakage] {top}: .op implausible at {odd}; re-measuring by transient')
        by_state.update(_sweep(ctx, odd, 'tran'))
        still = [st for st in odd if by_state[st] <= 0 or by_state[st] > _MAX_LEAK_W]
        for st in still:
            print(f'[characterize_leakage] {top}: dropped state {st} ({by_state.pop(st):.3g} W)')
    if not by_state:
        raise RuntimeError(f'{top}: no state measured')
    # Contention: a state whose static current is far above the cell's
    # lowest and tens of uW (DG_DIFF_BFR with DP = DN: ~100 uW against
    # 0.3 uW) is an input combination a real design doesn't hold; it is kept
    # in by_state but left out of the mean the estimator charges.
    lo = min(by_state.values())
    contention = sorted(st for st, w in by_state.items()
                        if w > max(_CONTENTION_X * lo, _CONTENTION_MIN_W))
    normal = [w for st, w in by_state.items() if st not in contention]
    res = {'cell': spec['cell'], 'top': top, 'temp_c': temp_c, 'vdd_v': vdd,
           'inputs': names, 'n_states': len(by_state), 'states_from': states_from,
           'mean': sum(normal) / len(normal), 'by_state': by_state}
    if contention:
        res['contention_states'] = contention
        res['mean_all_states'] = sum(by_state.values()) / len(by_state)
    return res


def _sweep(ctx: dict, states: list[str], analysis: str) -> dict[str, float]:
    """{state: static power (W)} from one ngspice run over `states`, each a
    bit string in ctx['names'] order; analysis 'op' or 'tran' (see measure)."""
    steps = []
    for bits in states:
        alters = []
        for name, b in zip(ctx['names'], bits):
            src, inverted = ctx['drives'][name]
            level = (b == '1') != inverted
            alters.append(setTmplt('alter $src = $val',
                                   dict(src=src.lower(), val=ctx['vdd'] if level else 0)))
        # One quoted print per pin: a bus pin (s[3]) breaks an unquoted print.
        pins = '\n'.join(setTmplt('print v("$n")', dict(n=ctx['nets'][k])) for k in ctx['names'])
        if analysis == 'op':
            run = setTmplt('op\necho LEAKVEC $state\nprint $probes',
                           dict(state=bits, probes=' '.join(ctx['probes'])))
        else:
            meas = '\n'.join(setTmplt('meas tran ileak$j avg $p from=800p to=1000p\n'
                                      'echo LEAKI $$&ileak$j', dict(j=j, p=p))
                             for j, p in enumerate(ctx['probes']))
            run = setTmplt('tran 1p 1000p uic\necho LEAKVEC $state\n$meas',
                           dict(state=bits, meas=meas))
        steps.append(setTmplt(_STEP, dict(alters='\n'.join(alters), run=run, pins=pins)))
    deck = setTmplt(_DECK, dict(
        top=ctx['top'], header=ctx['header'], netlist=str(ctx['netlist']),
        pre_osdi=ctx['pre_osdi'],
        sources='\n'.join(setTmplt('$v $p $m DC 0', dict(v=v, p=p, m=mm))
                          for v, p, mm in ctx['sources']),
        steps=''.join(steps)))
    with tempfile.TemporaryDirectory() as d:
        deck_path = Path(d) / f"{ctx['top']}_leak.sp"
        deck_path.write_text(deck)
        out = subprocess.run(['ngspice', '-b', str(deck_path)], cwd=str(ctx['proj']),
                             capture_output=True, text=True, timeout=3600)
    out = out.stdout + out.stderr
    names, vdd = ctx['names'], ctx['vdd']
    by_state: dict[str, float] = {}
    pin_v = {ctx['nets'][k].lower(): k for k in names}
    cur = None
    for ln in out.splitlines():
        mv = re.match(r'^\s*LEAKVEC\s+([01]+)', ln)
        if mv:
            cur, by_state[mv.group(1)] = mv.group(1), 0.0
            continue
        mi = (re.match(r'^\s*i\(\S+\)\s*=\s*(\S+)', ln, re.IGNORECASE)
              or re.match(r"^[ \t]*LEAKI[ \t]+(\S+)", ln))
        if mi and cur is not None:
            by_state[cur] += -float(mi.group(1)) * vdd   # E = integral of -i*v(vdd)
            continue
        # Self-check: each input pin sits at the vector's logic level.
        mp = re.match(r'^\s*v\((\S+)\)\s*=\s*(\S+)', ln, re.IGNORECASE)
        if mp and cur is not None and mp.group(1).lower() in pin_v:
            name = pin_v[mp.group(1).lower()]
            want = cur[names.index(name)] == '1'
            if (float(mp.group(2)) > vdd / 2) != want:
                raise RuntimeError(f"{ctx['top']}: input {name} = {mp.group(2)} V in state {cur}")
    if len(by_state) != len(states):
        raise RuntimeError(f"{ctx['top']}: {len(by_state)} of {len(states)} states measured "
                           f'({analysis})\n' + out[-3000:])
    return by_state


def report(res: dict) -> str:
    lo = min(res['by_state'], key=res['by_state'].get)
    hi = max(res['by_state'], key=res['by_state'].get)
    nw = lambda w: f'{w * 1e9:.2f}'
    return setTmplt(_REPORT, dict(
        cell=res['cell'], temp_c=f"{res['temp_c']:g}", vdd=f"{res['vdd_v']:g}",
        n=res['n_states'], mean_nw=nw(res['mean']), min_nw=nw(res['by_state'][lo]),
        min_state=lo, max_nw=nw(res['by_state'][hi]), max_state=hi,
        contention=(setTmplt(' contention, not in the mean: $c', dict(c=', '.join(res['contention_states'])))
                    if res.get('contention_states') else '')))


def apply_shared(res: dict) -> None:
    """Store leakage_w for the cell. A flip-flop of an allowed pair keeps
    the pair figure (the gated quiet window, docs/Flip_Flops.md) as its mean;
    this measurement goes to frozen_mean."""
    from lib import flip_flops
    pair = flip_flops.pair_leakage_w(res['cell']) if res.get('method') == 'frozen transient' else None
    if pair:
        res = {**res, 'frozen_mean': res['mean'], 'mean': pair[0], 'source': pair[1]}
    shared = (rd_yml(str(_SHARED)) if _SHARED.exists() else {}) or {}
    entry = {'mean': res['mean'], 'by_state': res['by_state'],
             'temp_c': res['temp_c'], 'vdd_v': res['vdd_v']}
    if 'inputs' in res:
        entry['inputs'] = res['inputs']
    for key in ('method', 'frozen_mean', 'source'):
        if key in res:
            entry[key] = res[key]
    if res.get('contention_states'):
        entry['contention_states'] = res['contention_states']
    # under variants[<symbol>] when this testbench measures another cell of the model
    cell_inventory.shared_slot(shared, res['cell'],
                               cell_inventory.measured_cell(res.get('top', '')))['leakage_w'] = entry
    wrt_yml(str(_SHARED), shared)

# ── Flip-flops (circuit=sync): frozen-transient leakage ─────────────────────────
# A flip-flop's static power depends on the state it holds, which a DC solve
# can't be told. Instead the calibration testbench's own transient is run to
# a sample time t, every stimulus source is frozen at its value there, and the
# DUT's supply current is averaged once settled. Samples at (k + 1/4) and
# (k + 3/4) PER catch both clock levels and both stored values.

_SYNC_DECK = """* $top leakage frozen at $t_ps ps (characterize_leakage.py)
$header
.inc $netlist
$sources
$keep
.control
$pre_osdi
tran 2p $t_end
meas tran ileak avg $probe from=$t_from to=$t_end
echo LEAKI $$&ileak
$outs
.endc
.end
"""
_SYNC_OUT = 'meas tran q$j find v($net) at=$t_at\necho LEAKQ $net $$&q$j'
_BASE_DECK = """* $top baseline for frozen-transient leakage (characterize_leakage.py)
$header
.inc $netlist
$tb_rest
.control
$pre_osdi
tran 2p $t_end
write $raw $saves
.endc
.end
"""
_SETTLE_S = 1e-9          # hold after the freeze
_AVG_S = 300e-12          # averaging window at the end of the hold
_SRC_RE = re.compile(r'^(V\S+)\s+(\S+)\s+(\S+)\s+(.*)$', re.IGNORECASE)


def sync_cell(top: str) -> tuple[str, str] | None:
    """(cell type, instance name) of the testbench's one circuit=sync
    primitive directly under the top, or None."""
    import coverage
    clib = isc.glbls.twos_cmplt_dir
    read = lambda q: rd_yml(str(q)) if Path(q).exists() else None
    found = []
    try:
        top_data = read(Path(clib) / f'{top}.yml')
    except Exception:
        return None
    from power_utils import instance_blocks
    for blk in instance_blocks((top_data or {}).get('behav_blcks')):
        if coverage.diglib28_circuit_param(blk['module']) == 'sync':
            found.append((blk['module'], blk['name']))
    return found[0] if len(found) == 1 else None


def _tb_sources(tb_text: str) -> tuple[str, list[tuple[str, str, str]], list[str], str, str]:
    """(header up to the netlist .inc, [(name, node+, node-)] of every
    time-varying source, the other lines after the .inc, pre_osdi, PER expr).
    A source is time-varying when it has PULSE/PWL/SIN; supplies stay."""
    lines = tb_text.splitlines()
    i = next(k for k, ln in enumerate(lines) if re.match(r'^\s*\.inc\s', ln, re.IGNORECASE))
    header, rest = lines[:i], lines[i + 1:]
    sources, keep, pre_osdi = [], [], ''
    k = 0
    while k < len(rest):
        ln = rest[k]
        if re.match(r'^\s*\.control\b', ln, re.IGNORECASE):
            while k < len(rest) and not re.match(r'^\s*\.endc\b', rest[k], re.IGNORECASE):
                if rest[k].strip().startswith('pre_osdi'):
                    pre_osdi = rest[k].strip()
                k += 1
            k += 1
            continue
        full = ln
        while k + 1 < len(rest) and rest[k + 1].startswith('+'):
            k += 1
            full += ' ' + rest[k][1:]
        m = _SRC_RE.match(full)
        if m and re.search(r'\b(PULSE|PWL|SIN)\s*\(', m.group(4), re.IGNORECASE):
            sources.append((m.group(1), m.group(2), m.group(3)))
        elif not re.match(r'^\s*\.end\b', full, re.IGNORECASE):
            keep.append(full)
        k += 1
    return '\n'.join(header), sources, keep, pre_osdi


def _run_deck(deck: str, cwd: Path, name: str) -> str:
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / name
        path.write_text(deck)
        r = subprocess.run(['ngspice', '-b', str(path)], cwd=str(cwd),
                           capture_output=True, text=True, timeout=1800)
    return r.stdout + r.stderr


def _spread(samples: list, n: int | None) -> list:
    """At most n samples: one per distinct input vector (the first, in time
    order), then n of those spread evenly over the run, the first (the
    quiet section) included. None keeps every sample."""
    if not n:
        return samples
    seen, uniq = set(), []
    for tk, levels in samples:
        key = tuple(sorted(levels.items()))
        if key not in seen:
            seen.add(key)
            uniq.append((tk, levels))
    if len(uniq) <= n:
        return uniq
    return [uniq[round(i * (len(uniq) - 1) / (n - 1))] for i in range(n)] if n > 1 else uniq[:1]


def measure_sync(top: str, max_samples: int | None = None) -> dict:
    """Frozen-transient leakage of a flip-flop calibration testbench.
    max_samples limits the frozen runs (_spread): for a cell of an allowed
    pair the result is only a cross-check, the pair's leakage being the
    gated cell's quiet window."""
    import numpy as np
    from lib.raw_load import RawRead
    found = sync_cell(top)
    if not found:
        raise ValueError('no single circuit=sync cell under the top')
    cell, inst = found
    proj = _NGSPICE_ROOT / top
    netlist_path = proj / f'{top}_probed.spice'
    if not netlist_path.exists():
        raise FileNotFoundError(f'{netlist_path.name} missing: probe the cell supply and run once')
    netlist = netlist_path.read_text()
    probe_src = f'VCP_X{inst}_VDD'
    if not re.search(r'^' + re.escape(probe_src) + r'\s', netlist, re.IGNORECASE | re.MULTILINE):
        raise ValueError(f'{probe_src}: no supply probe on X{inst} in {netlist_path.name}')
    probe = f'i({probe_src.lower()})'
    tb_text = (proj / f'{top}_tb.sp').read_text()
    header, sources, keep, pre_osdi = _tb_sources(tb_text)
    if not sources:
        raise ValueError('no time-varying stimulus source in the testbench')
    # VDD and PER from the flip-flop calibration; a latch testbench
    # (characterize_latch.py) has none, and the defaults apply.
    cpath = isc._power_config_dir(top) / 'spice_calibration.yml'
    calib = (rd_yml(str(cpath)) or {}) if cpath.exists() else {}
    vdd = float(calib.get('vdd_v', 0.8))
    per = float(calib.get('per_ps', 100.0)) * 1e-12
    m = re.search(r'^\s*\.temp\s+(\S+)', tb_text, re.IGNORECASE | re.MULTILINE)
    temp_c = float(m.group(1)) if m else 27.0
    m = re.search(r"__tstop__\s*=\s*'(\d+)\s*\*\s*PER'", tb_text)
    n_per = int(m.group(1)) if m else 16

    subckts = parse_spice_subckts(fix_xschem_netlist(netlist))
    top_sc = subckts.get(top)
    xi = next((x for x in (top_sc.instances if top_sc else [])
               if x['name'].upper() == f'X{inst}'.upper()), None)
    child = subckts.get(xi['subckt']) if xi else None
    if xi:
        # The netlist is what was simulated; CircuitLib can be stale
        # (TST_TDER_6X2: SPICE TDER_6X2, CircuitLib DG_TDR_6X2).
        import characterize_cell_power as ccp
        model = ccp._model_of(xi['subckt'])
        if model and model != cell:
            print(f'[characterize_leakage] {top}: X{inst} is {xi["subckt"]} (MODEL {model}) '
                  f'in the netlist but {cell} in CircuitLib; using {model}')
            cell = model
    outs = [net for port, net in zip(child.ports, xi['nets'])
            if child.port_dirs.get(port) == 'out'] if child else []

    with tempfile.TemporaryDirectory() as d:
        raw = Path(d) / 'base.raw'
        nodes = [p for _v, p, _m in sources]
        # Everything after the netlist .inc but the .control block, sources
        # (with their + continuation lines) as written.
        lines = tb_text.splitlines()
        i_inc = next(k for k, ln in enumerate(lines) if re.match(r'^\s*\.inc\s', ln, re.I))
        rest = '\n'.join(lines[i_inc + 1:])
        rest = re.sub(r'(?ims)^\s*\.control\b.*?^\s*\.endc\b[^\n]*\n?', '', rest)
        rest = re.sub(r'(?im)^\s*\.end\b\s*$', '', rest)
        out = _run_deck(setTmplt(_BASE_DECK, dict(
            top=top, header=header, netlist=str(netlist_path), tb_rest=rest,
            pre_osdi=pre_osdi, t_end=f'{n_per * per:.6g}', raw=str(raw),
            saves=' '.join(f'v({n})' for n in nodes))), proj, f'{top}_base.sp')
        if not raw.exists():
            raise RuntimeError('baseline run failed\n' + out[-2000:])
        rr = RawRead(str(raw))
        t = np.array(rr.get_trace('time').get_wave(0))
        wav = {n: np.array(rr.get_trace(f'v({n})').get_wave(0)) for n in nodes}

    samples = []
    for k in range(1, n_per):
        for frac in (0.25, 0.75):
            tk = (k + frac) * per
            lv = {n: float(np.interp(tk, t, w)) for n, w in wav.items()}
            if all(min(abs(v), abs(v - vdd)) < 0.1 * vdd for v in lv.values()):
                samples.append((tk, {n: int(v > vdd / 2) for n, v in lv.items()}))
    samples = _spread(samples, max_samples)
    by_state: dict[str, list[float]] = {}
    for tk, levels in samples:
        t_end = tk + _SETTLE_S
        srcs = []
        for v, p, mm in sources:
            mask = t <= tk
            pts = list(zip(t[mask], wav[p][mask]))
            thin = [pts[0]] + [pt for a, pt in zip(pts, pts[1:]) if abs(pt[1] - a[1]) > 1e-4]
            hold = vdd if levels[p] else 0.0
            body = ' '.join(f'{a:.6g} {b:.6g}' for a, b in thin) + f' {tk:.6g} {hold:.6g} {t_end:.6g} {hold:.6g}'
            srcs.append(setTmplt('$v $p $m PWL($body)', dict(v=v, p=p, m=mm, body=body)))
        out = _run_deck(setTmplt(_SYNC_DECK, dict(
            top=top, t_ps=f'{tk * 1e12:.0f}', header=header, netlist=str(netlist_path),
            sources='\n'.join(srcs), keep='\n'.join(keep), pre_osdi=pre_osdi,
            t_end=f'{t_end:.6g}', t_from=f'{t_end - _AVG_S:.6g}', probe=probe,
            outs='\n'.join(setTmplt(_SYNC_OUT, dict(j=j, net=n, t_at=f'{t_end - 2e-12:.6g}'))
                           for j, n in enumerate(outs)))), proj, f'{top}_leak.sp')
        mi = re.search(r"^[ \t]*LEAKI[ \t]+(\S+)", out, re.MULTILINE)
        if not mi:
            print(f'[characterize_leakage] {top}: sample at {tk * 1e12:.0f} ps failed')
            continue
        q = dict(re.findall(r"^[ \t]*LEAKQ[ \t]+(\S+)[ \t]+(\S+)", out, re.MULTILINE))
        key = ' '.join(f'{n.upper()}={levels[n]}' for n in sorted(levels)) + ' | ' + ' '.join(
            f'{n.upper()}={int(float(v) > vdd / 2)}' for n, v in sorted(q.items()))
        by_state.setdefault(key, []).append(-float(mi.group(1)) * vdd)
    by_state_w = {kk: sum(v) / len(v) for kk, v in by_state.items()
                  if 0 < sum(v) / len(v) < _MAX_LEAK_W}
    if not by_state_w:
        raise RuntimeError(f'{top}: no sample measured')
    lo = min(by_state_w.values())
    contention = sorted(kk for kk, w in by_state_w.items()
                        if w > max(_CONTENTION_X * lo, _CONTENTION_MIN_W))
    normal = [w for kk, w in by_state_w.items() if kk not in contention]
    res = {'cell': cell, 'top': top, 'temp_c': temp_c, 'vdd_v': vdd,
           'method': 'frozen transient', 'n_samples': len(samples),
           'n_states': len(by_state_w), 'mean': sum(normal) / len(normal),
           'by_state': by_state_w}
    if contention:
        res['contention_states'] = contention
    return res


def sync_tops() -> list[str]:
    """Flip-flop calibration testbenches: a solved spice_calibration.yml and
    one circuit=sync cell under the top."""
    out = []
    for p in sorted(isc.POWER_CONFIG_ROOT.glob('TST_*/spice_calibration.yml')):
        calib = rd_yml(str(p)) or {}
        if calib.get('solve_for') and calib.get('windows') and sync_cell(p.parent.name):
            out.append(p.parent.name)
    return out


def spec_tops() -> list[str]:
    return sorted(p.parent.name for p in isc.POWER_CONFIG_ROOT.glob('TST_*/power_classes.yml'))


def print_status() -> None:
    shared = (rd_yml(str(_SHARED)) if _SHARED.exists() else {}) or {}
    for top in spec_tops() + sync_tops():
        pc = isc._power_config_dir(top) / 'power_classes.yml'
        cell = ((rd_yml(str(pc)) or {}).get('cell') if pc.exists()
                else (sync_cell(top) or ('?',))[0])
        lw = (shared.get(cell) or {}).get('leakage_w')
        print(f'  {top:22s} {cell or "?":18s} '
              + (f"{lw['mean'] * 1e9:9.2f} nW" if lw else '   (none)'))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('tops', nargs='*', help='characterization testbenches, e.g. TST_FADDR_3X2')
    ap.add_argument('--all', action='store_true',
                    help='every testbench with a power_classes.yml, and every solved '
                         'flip-flop calibration testbench')
    ap.add_argument('--apply', action='store_true', help='store leakage_w in _cell_capacitances.yml')
    ap.add_argument('--status', action='store_true', help='list leakage_w per cell and stop')
    ap.add_argument('--max-inputs', type=int, default=6, help='all 2^n vectors up to this many inputs')
    ap.add_argument('--n-random', type=int, default=64, help='random vectors above --max-inputs')
    ap.add_argument('--max-samples', type=int, default=None, metavar='N',
                    help='flip-flops: at most N frozen-transient samples, one per distinct '
                         'input vector, spread over the run (default: all)')
    ap.add_argument('--raw-dir', type=Path,
                    help='read <dir>/<top>/<top>.raw for the legal input states '
                         '(default: the spec raw_file)')
    args = ap.parse_args()
    if args.status:
        print_status()
        return
    tops = spec_tops() + sync_tops() if args.all else args.tops
    failed = []
    applied: dict[str, dict] = {}     # cell -> result written (one cell, several testbenches)
    for top in tops:
        try:
            if (isc._power_config_dir(top) / 'power_classes.yml').exists():
                res = measure(top, args.max_inputs, args.n_random, args.raw_dir)
            else:
                res = measure_sync(top, args.max_samples)
        except Exception as exc:   # report and go on with the next cell
            print(f'[characterize_leakage] {top}: FAILED: {exc}')
            failed.append(top)
            continue
        wrt_yml(str(isc._power_config_dir(top) / 'leakage.yml'), res)
        print(report(res), end='')
        prev = applied.get(res['cell'])
        if prev and prev['n_states'] >= res['n_states']:
            print(f"[characterize_leakage] {res['cell']}: keeping {prev['top']} "
                  f"({prev['n_states']} states) over {top} ({res['n_states']})")
            continue
        applied[res['cell']] = res
        if args.apply:
            apply_shared(res)
    if failed:
        print(f'[characterize_leakage] failed: {", ".join(failed)}')
    if args.apply and len(failed) < len(tops):
        print(f'[characterize_leakage] {_SHARED}: leakage_w written')


if __name__ == '__main__':
    main()
