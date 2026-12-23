#!/usr/bin/env python3
"""Static timing margin of every sync data input of a design, for choosing
flip-flops to clock-gate. Plan: ~/.claude/plans/sta-margin-for-clock-gating.md.

    vy sta_margin.py --check DUT [DUT ...]   # step 1: delay-data coverage of each design
    vy sta_margin.py --nets DUT [DUT ...]    # step 2: flat bit-level nets, drivers and loads checked
    vy sta_margin.py --margins DUT [--brute] # steps 3-6: setup margin of every sync data input
    vy sta_margin.py --margins DUT --sim RAW # step 10: STA against a SPICE run (opt-in, slow)
    vy sta_margin.py --gating DUT [DUT ...]  # step 7: flip-flops that may be clock-gated (n = 1)
    vy sta_margin.py --power DUT --vcd VCD   # step 8: power removed by gating each one (n = 1)
    vy sta_margin.py --write DUT --tb TB [--vcd VCD]  # step 9: files in PowerConfig/<TB>/

--check walks the CircuitLib hierarchy of DUT (the module the test bench
instantiates) and sorts every leaf instance by its cell (xschem symbol):
  async : in TechCal/std28/gate_table.yml (DLY1 = dly_ps[1]);
  sync  : a flip-flop / latch with PowerConfig/ff_sta.yml or sync_table.yml data;
  missing: no delay data. For these it names the characterization test bench
           (TST_<cell>) and the command that adds the cell, if one exists.
The sync cells' pins are listed with their role (clock / control / data,
from PowerConfig/sta_settings.yml) for the designer to confirm.
"""
from __future__ import annotations

import run_watch
run_watch.install()      # reports repeated reads and slow steps: docs/run_watch.md
import argparse
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from lib.folders import local
from string import Template

_SIMLIB = Path(__file__).resolve().parent
sys.path.insert(0, str(_SIMLIB / 'lib'))
sys.path.insert(0, str(local('/home/martin/.xschem/verilogParse/lib')))

import glbls                                   # noqa: E402
from glbls import rd_yml                       # noqa: E402
import power_utils                             # noqa: E402
from cell_identity import cell_by_scope        # noqa: E402
from cell_inventory import library_cells       # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)

GATE_TABLE = _SIMLIB / 'TechCal' / 'std28' / 'gate_table.yml'
SYNC_TABLE = _SIMLIB / 'TechCal' / 'std28' / 'sync_table.yml'
FF_STA = _SIMLIB / 'PowerConfig' / 'ff_sta.yml'
SETTINGS = _SIMLIB / 'PowerConfig' / 'sta_settings.yml'


def _read(p):
    """The file's data, kept in memory (a cell's file is asked for once per instance): never modify it."""
    data = power_utils.read_yml_cached(p)
    if data is None and not Path(p).exists():
        raise FileNotFoundError(p)
    return data


def _tb_exists(cell: str) -> str | None:
    for d in (_SIMLIB / 'TstSchems', _SIMLIB / 'Testbenches', _SIMLIB / 'sch'):
        hit = next(d.rglob(f'TST_{cell}.sch'), None) if d.is_dir() else None
        if hit:
            return str(hit)
    return None


def coverage(dut: str, settings: dict) -> dict:
    lib_dir = Path(glbls.twos_cmplt_dir)
    gates = (_read(GATE_TABLE) or {}).get('gates', {})
    ff_sta = _read(FF_STA) or {}
    sync_tab = (_read(SYNC_TABLE) or {}).get('cells', {})
    cells_info = library_cells()
    cells = cell_by_scope(dut, lib_dir, _read)
    ff_models = {v.get('cell') for v in ff_sta.values() if isinstance(v, dict)}
    ff_syms = {v.get('symbol') for v in ff_sta.values() if isinstance(v, dict)}
    borrowed = settings.get('borrowed_sync_timing') or {}
    roles = settings.get('pin_roles', {})

    out = {'async': Counter(), 'sync': {}, 'missing': {}, 'unnamed': Counter()}
    for indxs, module, data in power_utils.walk_hierarchy(dut, lib_dir, _read):
        if len(indxs) <= 2 or list(power_utils.instance_blocks(data.get('behav_blcks'))):
            continue                                   # tb / dut scope, or not a leaf
        cell = cells.get(indxs)
        if cell is None:
            out['unnamed'][module] += 1
            continue
        kind = (cells_info.get(cell) or {}).get('circuit')
        if cell in gates:
            out['async'][cell] += 1
        elif kind == 'sync' or module in ff_models or cell in sync_tab:
            e = out['sync'].setdefault(cell, {'module': module, 'count': 0,
                                              'ff_sta': cell in ff_syms or borrowed.get(cell) in ff_syms,
                                              'borrowed': borrowed.get(cell),
                                              'sync_table': cell in sync_tab,
                                              'pins': {}})
            e['count'] += 1
            if not e['pins']:
                for pin, d in power_utils.port_directions(data).items():
                    role = next((r for r, names in roles.items() if pin in names),
                                'data' if d.lower().startswith('in') else 'output')
                    e['pins'][pin] = role
        else:
            e = out['missing'].setdefault(cell, {'module': module, 'kind': kind,
                                                 'count': 0, 'testbench': _tb_exists(cell)})
            e['count'] += 1
    return out


# ── step 2: flat, bit-level nets ─────────────────────────────────────────────

def _int(v):
    if isinstance(v, dict):
        v = v.get('value')
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def _range(width) -> list[int] | None:
    """[hi, ..., lo] bit indices of a width field, None for a scalar."""
    if not width or len(width) < 2:
        return None
    hi, lo = _int(width[0]), _int(width[1])
    if hi is None or lo is None or (hi == 0 and lo == 0 and not isinstance(width[0], dict)):
        return None
    step = -1 if hi >= lo else 1
    return list(range(hi, lo + step, step))


def _widths(data: dict) -> dict[str, list[int] | None]:
    """{net or port name: bit indices (MSB first) or None} of a module."""
    w: dict[str, list[int] | None] = {}
    for group in data.get('decls') or []:
        for d in group if isinstance(group, list) else []:
            if isinstance(d, dict) and d.get('name'):
                w[d['name']] = _range(d.get('width'))
    for p in data.get('io_ports') or []:
        if isinstance(p, dict) and p.get('name') and 'width' in p:
            w[p['name']] = _range(p.get('width'))
    return w


def _bits(name: str, rng: list[int] | None) -> list[str]:
    return [name] if rng is None else [f'{name}[{i}]' for i in rng]


def _node_bits(node, widths: dict, warn: list) -> list[str]:
    """The parent's bit names (MSB first) an instance-port entry connects to."""
    if isinstance(node, dict) and 'node' in node:
        node = node['node']
    if isinstance(node, str):
        return _bits(node, widths.get(node))
    k, n = node.get('kind'), node.get('name')
    if k == 'ident':
        return _bits(n, widths.get(n))
    if k == 'bit':
        return [f'{n}[{_int(node["sgmnts"][0])}]']
    if k == 'slice':
        return _bits(n, _range(node['sgmnts']))
    if k == 'concat':
        return [b for s in node['sgmnts'] for b in _node_bits(s, widths, warn)]
    warn.append(f'node kind {k!r} not handled: {node}')
    return []


VER_LIB = local('/home/martin/.xschem/verilogParse/ver_lib')
_KEYWORDS = {'input', 'output', 'inout', 'wire', 'reg', 'logic', 'signed'}


def verilog_port_order(module: str, _cache: dict = {}) -> list[str] | None:
    """Port names of `module` in its Verilog header order (instances connect
    by position; CircuitLib sorts the ports of ANSI-style headers)."""
    if module in _cache:
        return _cache[module]
    f = VER_LIB / f'{module}.v'
    order = None
    if f.is_file():
        txt = re.sub(r'//[^\n]*|/\*.*?\*/', ' ', f.read_text(errors='replace'), flags=re.S)
        m = re.search(r'\bmodule\s+' + re.escape(module) + r'\b\s*(#\s*\((?:[^()]|\([^()]*\))*\))?\s*\(', txt)
        if m:
            depth, i = 1, m.end()
            while depth and i < len(txt):
                depth += {'(': 1, ')': -1}.get(txt[i], 0)
                i += 1
            hdr = re.sub(r'\[[^\]]*\]', ' ', txt[m.end():i - 1])
            order = [t for t in re.findall(r'[A-Za-z_][A-Za-z0-9_$]*', hdr) if t not in _KEYWORDS]
    _cache[module] = order
    return order


class _UF:
    def __init__(self):
        self.p: dict = {}

    def find(self, x):
        p = self.p.setdefault(x, x)
        while p != x:
            self.p[x] = self.p.setdefault(p, p)
            x, p = p, self.p[p]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[rb] = ra


def flatten(dut: str) -> dict:
    """Flat bit-level netlist of DUT.

    Returns {'leaves': {scope: {'module', 'cell', 'pins': {pin_bit: net},
    'dirs': {pin_bit: input|output}}}, 'ports': {dut_port_bit: (dir, net)},
    'names': {net: shortest hierarchical name}, 'warn': [...]}. A net is the
    union-find root of (scope, bit name); instance ports connect by position,
    a concatenation (the VDD,VSS bundle) spanning as many child port bits as
    it has bits."""
    lib_dir = Path(glbls.twos_cmplt_dir)
    cells = cell_by_scope(dut, lib_dir, _read)
    uf, warn, leaves, hier_names = _UF(), [], {}, {}
    cache: dict[str, dict | None] = {}

    def rd(m):
        if m not in cache:
            cache[m] = _read(lib_dir / f'{m}.yml')
        return cache[m]

    def port_bits(data):
        w = _widths(data)
        dirs = power_utils.port_directions(data)
        out = []
        names = power_utils.ordered_port_names(data)
        order = verilog_port_order(data.get('module', ''))
        if order and sorted(order) == sorted(names):
            names = order
        elif order is None:
            warn.append(f"{data.get('module')}: no Verilog in ver_lib, CircuitLib port order used")
        else:
            warn.append(f"{data.get('module')}: Verilog ports {order} != CircuitLib {names}")
        for p in names:
            out += [(b, dirs.get(p, '?')) for b in _bits(p, w.get(p))]
        return out

    def walk(module, data, scope, path):
        w = _widths(data)
        blks = list(power_utils.instance_blocks(data.get('behav_blcks')))
        if not blks:
            leaves[scope] = {'module': module, 'cell': cells.get(scope),
                             'path': path, 'pins': {}, 'dirs': {}}
            for b, d in port_bits(data):
                leaves[scope]['pins'][b] = (scope, b)
                leaves[scope]['dirs'][b] = d
            return
        for i, blk in enumerate(blks):
            child = rd(blk['module'])
            if child is None:
                warn.append(f'{path}/{blk["name"]}: module {blk["module"]} not in CircuitLib')
                continue
            cscope = scope + (i,)
            cbits = [b for b, _ in port_bits(child)]
            k = 0
            for entry in blk.get('ports') or []:
                for pb in _node_bits(entry, w, warn):
                    if k >= len(cbits):
                        warn.append(f'{path}/{blk["name"]}: more connections than pins')
                        break
                    uf.union((scope, pb), (cscope, cbits[k]))
                    hier_names.setdefault((scope, pb), f'{path}/{pb}' if path else pb)
                    k += 1
            if k < len(cbits):
                warn.append(f'{path}/{blk["name"]} ({blk["module"]}): '
                            f'{len(cbits) - k} pins unconnected: {cbits[k:]}')
            walk(blk['module'], child, cscope, f'{path}/{blk["name"]}' if path else blk['name'])

    top = rd(dut)
    if top is None:
        raise SystemExit(f'{dut} not in CircuitLib {lib_dir}')
    walk(dut, top, (0, 0), '')
    ports = {}
    for b, d in port_bits(top):
        ports[b] = (d, uf.find(((0, 0), b)))
        hier_names[((0, 0), b)] = b
    for lf in leaves.values():
        lf['pins'] = {p: uf.find(n) for p, n in lf['pins'].items()}
    names: dict = {}
    for key, nm in hier_names.items():
        r = uf.find(key)
        if r not in names or (nm.count('/'), len(nm)) < (names[r].count('/'), len(names[r])):
            names[r] = nm
    return {'leaves': leaves, 'ports': ports, 'names': names, 'warn': warn}


POWER = {'VDD', 'VSS', 'VDDIO', 'VSSIO'}


def net_check(flat: dict) -> dict:
    """Drivers and loads per flat net (power nets left out): undriven nets,
    nets with two or more drivers, nets driven but never used."""
    drv, load = defaultdict(list), defaultdict(list)
    for d, (dirn, net) in flat['ports'].items():
        if d.split('[')[0] in POWER:
            continue
        (drv if dirn == 'input' else load)[net].append(('PORT', d))
    for scope, lf in flat['leaves'].items():
        for pin, net in lf['pins'].items():
            if pin.split('[')[0] in POWER:
                continue
            (drv if lf['dirs'][pin] == 'output' else load)[net].append((lf['path'], pin))
    const = {net for d, (_, net) in flat['ports'].items() if d.split('[')[0] in POWER}
    nets = (set(drv) | set(load)) - const
    return {'const': const, 'nets': len(nets), 'drv': drv, 'load': load,
            'undriven': sorted(n for n in nets if not drv[n]),
            'multi': sorted(n for n in nets if len(drv[n]) > 1),
            'unused': sorted(n for n in nets if drv[n] and not load[n])}


NETS = """## $dut: flat nets
$n_leaves leaf instances, $n_nets signal nets ($n_ports port bits), $n_arcs leaf pins.
undriven: $undriven
two or more drivers: $multi
driven, never used: $unused
warnings: $warn
"""


def nets_report(dut: str) -> str:
    flat = flatten(dut)
    c = net_check(flat)
    nm = lambda ns: ', '.join(flat['names'].get(n, str(n)) for n in ns) or 'none'
    multi = '; '.join(f"{flat['names'].get(n, n)} <- {c['drv'][n]}" for n in c['multi']) or 'none'
    return setTmplt(NETS, {
        'dut': dut, 'n_leaves': len(flat['leaves']), 'n_nets': c['nets'],
        'n_ports': len(flat['ports']),
        'n_arcs': sum(len(lf['pins']) for lf in flat['leaves'].values()),
        'undriven': nm(c['undriven']), 'multi': multi, 'unused': nm(c['unused']),
        'warn': ('\n  ' + '\n  '.join(flat['warn'])) if flat['warn'] else 'none'})


REPORT = """## $dut
leaf instances: $n_async async with DLY1 ($n_async_cells cells), $n_sync sync ($n_sync_cells cells),
$n_missing with no delay data ($n_missing_cells cells), $n_unnamed not identified.
$body
"""


def report(dut: str, c: dict) -> str:
    lines = []
    if c['missing']:
        lines.append('\nNo delay data (the run would stop here):')
        for cell, e in sorted(c['missing'].items()):
            tb = e['testbench'] or 'no TST_ test bench found'
            lines.append(f"  {cell:16} {e['module']:18} x{e['count']:<4} circuit={e['kind']}  {tb}")
    if c['sync']:
        lines.append('\nSync cells (pin roles to confirm):')
        for cell, e in sorted(c['sync'].items()):
            src = 'ff_sta' if e['ff_sta'] else ('sync_table' if e['sync_table'] else 'NO TIMING')
            if e.get('borrowed'):
                src += f" (borrowed from {e['borrowed']})"
            pins = ' '.join(f'{p}:{r}' for p, r in e['pins'].items())
            lines.append(f"  {cell:16} x{e['count']:<4} {src:10} {pins}")
    if c['unnamed']:
        lines.append('\nNot identified (schematic does not name them): '
                     + ', '.join(f'{m} x{n}' for m, n in c['unnamed'].items()))
    return setTmplt(REPORT, {
        'dut': dut, 'body': '\n'.join(lines),
        'n_async': sum(c['async'].values()), 'n_async_cells': len(c['async']),
        'n_sync': sum(e['count'] for e in c['sync'].values()), 'n_sync_cells': len(c['sync']),
        'n_missing': sum(e['count'] for e in c['missing'].values()),
        'n_missing_cells': len(c['missing']),
        'n_unnamed': sum(c['unnamed'].values())})

# ── steps 3-6: arcs, loops, longest path, margins ───────────────────────────

SYM_DIR = local('~/.xschem/std28_lib/diglib28/sym')
VERIFICATION = _SIMLIB / 'PowerConfig' / 'verification.yml'


def gate_arcs(cell: str, gate: dict, ref_w: float, _cache: dict = {}) -> dict:
    """{(input, output): delay ps}: the largest delay at the load of input width
    ref_w (DLY1: 54) over the transitions in which only that input changes and
    the output switches (single-input changes, designer 2026-11-21). The delay
    is interpolated in the cell's own loads (gate_table.at_load): inverters and
    buffers are measured at loads scaled to their size since 2026-12-08, so
    dly_ps[1] is not at width 54 for them."""
    from gate_table import at_load
    if cell in _cache:
        return _cache[cell]
    ins, arcs = gate['inputs'], {}
    lw = gate['load_widths']
    for key, t in (gate.get('transitions') or {}).items():
        dly = t.get('dly_ps')
        if not dly or not t.get('switching'):
            continue
        a, b = (x.split() for x in key.split('->'))
        changed = [p for p, x, y in zip(ins, a, b) if x != y]
        if len(changed) != 1:
            continue
        for o in t['switching']:
            key2 = (changed[0], o)
            arcs[key2] = max(arcs.get(key2, 0.0), float(at_load(dly, lw, ref_w)))
    _cache[cell] = arcs
    return arcs


def _sym_pins(cell: str) -> list[str] | None:
    from pin_order import parse_sym_pin_order
    f = SYM_DIR / f'{cell}.sym'
    r = parse_sym_pin_order(f) if f.is_file() else None
    return r[0] if r else None


def sync_timing(cell: str, inst_pins: list[str], settings: dict, per_ff: float,
                _cache: dict = {}) -> dict | None:
    """Timing of a sync cell from ff_sta.yml, keyed by the instance's pin names:
    {'src', 'borrowed', 'c2q': {out: ps}, 'setup': {data pin: ps}} where
    setup = per_ff - min t_latest (the time before the next edge at the cell's
    clock pins by which the pin must have settled, worst edge)."""
    key = (cell, tuple(inst_pins))
    if key in _cache:
        return _cache[key]
    borrowed = (settings.get('borrowed_sync_timing') or {}).get(cell)
    src = borrowed or cell
    ent = next((v for v in (_read(FF_STA) or {}).values()
                if isinstance(v, dict) and v.get('symbol') == src), None)
    res = None
    if ent:
        sp = [p for p in (_sym_pins(src) or []) if p not in POWER]
        ip = [p for p in inst_pins if p not in POWER]
        ren = dict(zip(sp, ip)) if len(sp) == len(ip) else {p: p for p in sp}
        res = {'src': ent['cell'] + f' ({src})', 'borrowed': borrowed,
               'c2q': {ren.get(o, o): max(d.values()) for o, d in ent.get('clock_to_q_ps', {}).items()},
               'setup': {ren.get(p, p): per_ff - min(r['t_latest_ps'] for r in rows)
                         for p, rows in (ent.get('inputs') or {}).items()
                         if isinstance(rows, list) and rows}}
    _cache[key] = res
    return res


BLOCK_TIMING = _SIMLIB / 'PowerConfig' / 'block_timing.yml'


def _gate_pin_map(gt: dict, lf: dict) -> dict | None:
    """{gate_table pin: instance pin}. Equal names first; the rest paired in order
    per direction (gate_table E = Verilog ENBL of DIFF_BFRE). None if they differ in number."""
    out = {}
    for names, d in ((gt['inputs'], 'input'), (gt['outputs'], 'output')):
        inst = [p for p in lf['pins'] if p not in POWER and lf['dirs'][p] == d]
        left_g = [n for n in names if n not in inst]
        left_i = [p for p in inst if p not in names]
        if len(left_g) != len(left_i):
            return None
        out.update({n: n for n in names if n in inst})
        out.update(dict(zip(left_g, left_i)))
    return out


def enable_setup(cell: str, settings: dict) -> tuple[float, str] | None:
    """Setup of a clock gate's enable before its clock input falls, from
    block_timing.yml (e_setup, worst D edge), possibly borrowed (sta_settings.yml)."""
    src = ((settings.get('clock_gate_enable_setup') or {}).get(cell) or {}).get('borrowed_from', cell)
    bt = (_read(BLOCK_TIMING) or {}).get(src) or {}
    vals = [bt[k]['e_setup_ps'] for k in ('e_setup_d_rise', 'e_setup_d_fall') if k in bt]
    return (max(vals), src) if vals else None


def timing_graph(dut: str, settings: dict, swap: dict | None = None, _flat: dict = {}) -> dict:
    """Step 3: arcs between flat nets, start points and end points of DUT.
    swap = {scope: cell}: analyse those sync instances as another cell (a twin).

    The clock is traced forward from the clock ports (pin_roles clock) through
    gates; latency(net) = the latest DLY1 sum from the port. A gate on the clock
    path with an input that is not a clock net is a clock gate: that input is an
    end point (its enable must settle e_setup before the gate's clock input falls).
    Times are from the active edge at the clock port: a flip-flop launches at
    latency(its clock pin) + clock-to-Q and captures at period + latency - setup."""
    if dut not in _flat:
        _flat[dut] = flatten(dut)
    flat = _flat[dut]
    swap = swap or {}
    c = net_check(flat)
    gtable = _read(GATE_TABLE) or {}
    gates = gtable.get('gates', {})
    idx = int(settings.get('delay_index', 1))
    ref_w = gtable['load_widths'][idx] if gates else 0   # the common loads' width (54 for DLY1)
    roles = settings.get('pin_roles', {})
    role = lambda p: next((r for r, ns in roles.items() if p.split('[')[0] in ns), None)
    per_ff = float((_read(VERIFICATION) or {}).get('per_ps', 100.0))
    starts, ends, missing = {}, {}, defaultdict(list)
    garcs = []                                  # (src, dst, d, scope, pin, out)
    for scope, lf in flat['leaves'].items():
        cell = swap.get(scope, lf['cell'])
        if cell in gates:
            pm = _gate_pin_map(gates[cell], lf)
            if pm is None:
                missing[f'{cell} pins {gates[cell]["inputs"] + gates[cell]["outputs"]} '
                        f'do not match the instance'].append(lf['path'])
                continue
            for (p, o), d in gate_arcs(cell, gates[cell], ref_w).items():
                garcs.append((lf['pins'][pm[p]], lf['pins'][pm[o]], d, scope, pm[p], pm[o]))
    # clock tree, forward from the clock ports
    lat = {net: 0.0 for b, (d, net) in flat['ports'].items() if d == 'input' and role(b) == 'clock'}
    changed = True
    while changed:
        changed = False
        for src, dst, d, *_ in garcs:
            if src in lat and lat[src] + d > lat.get(dst, -1.0):
                lat[dst] = lat[src] + d
                changed = True
    clock_nets = set(lat)
    arcs = defaultdict(list)
    for src, dst, d, scope, p, o in garcs:
        if dst not in clock_nets:               # data never enters the clock tree
            arcs[src].append((dst, d, scope, p, o))
    # clock gates: gates driving a clock net from a non-clock (enable) input
    clock_gates = {}
    for src, dst, d, scope, p, o in garcs:
        if dst in clock_nets and src not in clock_nets and src not in c['const']:
            lf = flat['leaves'][scope]
            cin = [lat[n] for q, n in lf['pins'].items() if n in clock_nets and lf['dirs'][q] == 'input']
            es = enable_setup(lf['cell'], settings)
            if es is None:
                missing[f"{lf['cell']} enable setup (block_timing.yml)"].append(lf['path'])
                continue
            ends[(scope, p)] = (src, es[0], min(cin), 'clock gate')
            clock_gates[scope] = {'cell': lf['cell'], 'enable': p, 'setup_from': es[1]}
    ff_scopes = set()
    for scope, lf in flat['leaves'].items():
        cell, pins = swap.get(scope, lf['cell']), lf['pins']
        if cell in gates:
            continue
        st = sync_timing(cell, list(pins), settings, per_ff)
        if st is None:
            missing[cell].append(lf['path'])
            continue
        ff_scopes.add(scope)
        ck = [pins[p] for p in pins if role(p) == 'clock']
        if not all(n in lat for n in ck):
            missing[f'{cell} clock pin not reached from a clock port'].append(lf['path'])
            continue
        l_ff = max(lat[n] for n in ck)
        for p, net in pins.items():
            r = role(p)
            if r == 'clock':
                continue
            if lf['dirs'][p] == 'output':
                if p in st['c2q']:
                    starts[net] = ('sync', scope, p, l_ff + st['c2q'][p])
                else:
                    missing[f'{cell} clock-to-Q {p}'].append(lf['path'])
            elif r is None and net not in c['const']:
                if p in st['setup']:
                    ends[(scope, p)] = (net, st['setup'][p], l_ff, 'sync')
                else:
                    missing[f'{cell} setup {p}'].append(lf['path'])
    pi_t = float(settings.get('primary_input_arrival_ps', 0.0))
    for b, (d, net) in flat['ports'].items():
        if d == 'input' and net not in c['const'] and net not in clock_nets \
                and role(b) not in ('clock', 'power'):
            starts.setdefault(net, ('input', None, b, pi_t))
    for br in settings.get('loop_breaks') or []:
        path, pin = br.rsplit('/', 1)
        for src in list(arcs):
            arcs[src] = [a for a in arcs[src]
                         if not (flat['leaves'][a[2]]['path'] == path and a[4] == pin)]
    return {'flat': flat, 'arcs': arcs, 'starts': starts, 'ends': ends, 'ff_scopes': ff_scopes,
            'missing': dict(missing), 'clock_nets': clock_nets, 'latency': lat,
            'clock_gates': clock_gates, 'per_ff': per_ff}


def find_loops(arcs: dict) -> list[list]:
    """Step 4: strongly connected components of more than one net (or a self arc)."""
    index, low, on, stack, out, n = {}, {}, set(), [], [], [0]
    nodes = set(arcs) | {a[0] for lst in arcs.values() for a in lst}
    for root in nodes:
        if root in index:
            continue
        work = [(root, iter(arcs.get(root, ())))]
        index[root] = low[root] = n[0]; n[0] += 1; stack.append(root); on.add(root)
        while work:
            v, it = work[-1]
            for a in it:
                w = a[0]
                if w not in index:
                    index[w] = low[w] = n[0]; n[0] += 1; stack.append(w); on.add(w)
                    work.append((w, iter(arcs.get(w, ()))))
                    break
                if w in on:
                    low[v] = min(low[v], index[w])
            else:
                work.pop()
                if work:
                    low[work[-1][0]] = min(low[work[-1][0]], low[v])
                if low[v] == index[v]:
                    comp = []
                    while True:
                        w = stack.pop(); on.discard(w); comp.append(w)
                        if w == v:
                            break
                    if len(comp) > 1 or any(a[0] == v for a in arcs.get(v, ())):
                        out.append(comp)
    return out


def longest_paths(g: dict, k: float) -> tuple[dict, dict]:
    """Step 5: arrival(n) = max(start offset + (1+k) * sum of arc delays), in
    topological order (Kahn), keeping the predecessor arc of each maximum."""
    arcs, starts = g['arcs'], g['starts']
    indeg = Counter(a[0] for lst in arcs.values() for a in lst)
    nodes = set(arcs) | set(indeg) | set(starts)
    arr = {n: s[3] for n, s in starts.items()}
    pred: dict = {}
    order = [n for n in nodes if not indeg[n]]
    i = 0
    while i < len(order):
        v = order[i]; i += 1
        for a in arcs.get(v, ()):
            w, d = a[0], a[1]
            if v in arr and arr[v] + (1 + k) * d > arr.get(w, float('-inf')):
                arr[w], pred[w] = arr[v] + (1 + k) * d, (v,) + a[1:]
            indeg[w] -= 1
            if not indeg[w]:
                order.append(w)
    for n, s in starts.items():           # a start driven by gates keeps the later time
        if pred.get(n) and arr[n] < s[3]:
            arr[n] = s[3]; pred.pop(n)
    return arr, pred


def trace(n, pred: dict) -> list:
    """Predecessor arcs back to the start: [(src, delay, scope, pin, out), ...]."""
    out = []
    while n in pred:
        p = pred[n]; out.append(p); n = p[0]
    return out[::-1]


def margins(dut: str, settings: dict, swap: dict | None = None) -> dict:
    """Step 6: MARGIN-I-J = period + latency(I) - (1+K)*D - offset(J) - setup(I) per end point I."""
    g = timing_graph(dut, settings, swap)
    if g['missing']:
        return {'graph': g, 'loops': [], 'rows': []}
    loops = find_loops(g['arcs'])
    if loops:
        return {'graph': g, 'loops': loops, 'rows': []}
    k, per = float(settings.get('kmargin', 0.25)), float(settings.get('period_ps', 100))
    arr, pred = longest_paths(g, k)
    rows, nm = [], g['flat']['names']
    for (scope, pin), (net, setup, l_cap, kind) in g['ends'].items():
        lf = g['flat']['leaves'][scope]
        if net not in arr:
            rows.append({'scope': scope, 'path': lf['path'], 'pin': pin, 'net': nm.get(net, str(net)),
                         'start': None, 'D': 0.0, 'offset': 0.0, 'setup': setup, 'latency': l_cap,
                         'kind': kind, 'margin': None, 'steps': []})
            continue
        steps = trace(net, pred)
        j = steps[0][0] if steps else net
        st = g['starts'][j]
        D = sum(s[1] for s in steps)
        rows.append({'scope': scope, 'path': lf['path'], 'pin': pin, 'net': nm.get(net, str(net)),
                     'start': (st[0], g['flat']['leaves'][st[1]]['path'] if st[1] else None, st[2]),
                     'D': D, 'offset': st[3], 'setup': setup, 'latency': l_cap, 'kind': kind,
                     'margin': per + l_cap - arr[net] - setup,
                     'steps': [(g['flat']['leaves'][s[2]]['path'], s[3], s[4], s[1]) for s in steps]})
    return {'graph': g, 'loops': [], 'rows': rows, 'k': k, 'per': per}


def brute_force(g: dict, k: float) -> dict:
    """Every path from every start, by depth-first search (small designs only):
    {net: worst arrival}. Must equal longest_paths()."""
    best: dict = {}

    def dfs(n, t, depth):
        if t > best.get(n, float('-inf')):
            best[n] = t
        if depth > 200:
            raise SystemExit('brute force: path deeper than 200 (loop?)')
        for a in g['arcs'].get(n, ()):
            dfs(a[0], t + (1 + k) * a[1], depth + 1)
    for n, s in g['starts'].items():
        dfs(n, s[3], 0)
    return best


MARGINS = """## $dut: setup margins, period $per ps, KMARGIN $k
MARGIN-I-J = period + clk(I) - (1 + KMARGIN) * D - J off - setup of I; times from the CLK port edge.
clk = clock arrival (DLY1 sum of the clock tree) at the cell's clock pin; J off = clk(J) +
clock-to-Q, or the input's arrival. D = the gates' DLY1 on the worst path; setup from
ff_sta.yml (a clock-gate enable: block_timing.yml e_setup before its clock input falls).
$clock
$borrowed
$table
Per flip-flop (minimum over its data pins):
$per_ff
"""


def margins_report(dut: str, settings: dict) -> str:
    m = margins(dut, settings)
    g = m['graph']
    if g['missing']:
        return f'## {dut}: timing data missing, run stopped\n' + '\n'.join(
            f'  {c}: {", ".join(p)}' for c, p in g['missing'].items())
    if m['loops']:
        nm = g['flat']['names']
        return f'## {dut}: combinational loops (cut them with loop_breaks in sta_settings.yml)\n' + \
            '\n'.join('  ' + ', '.join(nm.get(n, str(n)) for n in L) for L in m['loops'])
    rows = sorted(m['rows'], key=lambda r: (r['margin'] is None, r['margin'] if r['margin'] is not None else 0))
    lines = [f"{'end point I':24} {'net':12} {'start J':22} {'D':>6} {'J off':>6} {'clk I':>6} {'setup':>6} {'margin':>7}  path"]
    for r in rows:
        j = '-' if r['start'] is None else (f"{r['start'][1]}/{r['start'][2]}" if r['start'][1] else f"in {r['start'][2]}")
        mg = 'no path' if r['margin'] is None else f"{r['margin']:7.2f}"
        path = ' > '.join(f"{p.split('/')[-1]}.{i}>{o} {d:.2f}" for p, i, o, d in r['steps'])
        lines.append(f"{r['path'] + '/' + r['pin']:24} {r['net']:12} {j:22} {r['D']:6.2f} "
                     f"{r['offset']:6.2f} {r['latency']:6.2f} {r['setup']:6.2f} {mg:>7}  {path}")
    ff: dict = {}
    for r in rows:
        if r['margin'] is not None and (r['path'] not in ff or r['margin'] < ff[r['path']][0]):
            ff[r['path']] = (r['margin'], r['pin'])
    cells = {g['flat']['leaves'][s]['cell'] for s in g['ff_scopes']}
    bor = [f"{c} uses {b}'s timing (borrowed)" for c, b in
           (settings.get('borrowed_sync_timing') or {}).items() if c in cells]
    return setTmplt(MARGINS, {
        'dut': dut, 'per': m['per'], 'k': m['k'],
        'clock': 'Clock gates: ' + ('; '.join(f"{g['flat']['leaves'][sc]['path']} ({v['cell']}, enable "
                 f"{v['enable']}, setup from {v['setup_from']})" for sc, v in g['clock_gates'].items())
                 or 'none') + '. Clock arrival at the flip-flops: ' + ', '.join(
                 f'{x:.2f}' for x in sorted({round(g['latency'][n], 2) for sc in g['ff_scopes']
                 for p, n in g['flat']['leaves'][sc]['pins'].items() if n in g['latency']})) + ' ps.',
        'borrowed': ('Note: ' + '; '.join(bor) + '.') if bor else '',
        'table': '\n'.join(lines),
        'per_ff': '\n'.join(f'  {p:24} {v[0]:7.2f}  ({v[1]})' for p, v in sorted(ff.items(), key=lambda x: x[1][0]))})

SIM = """## $dut: STA arrival (KMARGIN 0) against SPICE, $raw
Times from the falling edge of the clock port $ref (STA includes the clock tree's
delay); 50 % crossings, cycles before INIT falls left out. Pass: no net later than STA.
$table
$n_sw nets switch; $n_late later than STA (FAIL if > 0); pessimism $pmin..$pmax ps.
Never switching (not checked): $never
"""


def sim_check(dut: str, raw: str, settings: dict) -> str:
    """Step 10: every net's latest simulated 50 % crossing in a cycle must not
    come after its STA arrival with KMARGIN 0 (STA is a bound). Opt-in: a
    SPICE run is slow, the usual check of a design is iVerilog."""
    import numpy as np
    from timing_slack import read_raw
    names, d = read_raw(raw)
    col = {n.lower(): i for i, n in enumerate(names)}
    t = d[:, 0] * 1e12
    half = float(np.median(d[:, col['v(vdd)']])) / 2 if 'v(vdd)' in col else 0.4

    def crossings(v, falling=False):
        i = np.nonzero((v[:-1] >= half) & (v[1:] < half) if falling
                       else (v[:-1] - half) * (v[1:] - half) < 0)[0]
        return t[i] + (half - v[i]) * (t[i + 1] - t[i]) / (v[i + 1] - v[i])

    g = timing_graph(dut, dict(settings, kmargin=0.0))
    arr, _ = longest_paths(g, 0.0)
    nm, flat = g['flat']['names'], g['flat']
    prefixes = {n[2:].split('.')[0] for n in col if n.startswith('v(') and '.' in n}

    def rawname(name, pre):
        parts = name.lower().split('/')
        inner = '.'.join(['x' + p for p in parts[:-1]] + [parts[-1]])
        return next((c for c in (f'v({pre}.{inner})', f'v({parts[-1]})') if c in col), None)
    pre = max(prefixes, key=lambda p: sum(rawname(nm.get(n, ''), p) is not None
                                          and '.' in rawname(nm.get(n, ''), p) for n in arr))
    ref = next(n for n, l in g['latency'].items() if l == 0.0)      # the clock port
    edges = crossings(d[:, col[rawname(nm[ref], pre)]], falling=True)
    tinit = float(t[np.nonzero(d[:, col['v(init)']] < half)[0][0]]) if 'v(init)' in col else 0.0
    rows, never, late, pess = [], [], 0, []
    for net, a in sorted(arr.items(), key=lambda x: -x[1]):
        if net in g['clock_nets']:
            continue
        r = rawname(nm.get(net, ''), pre)
        if r is None:
            never.append(nm.get(net, str(net)) + ' (not saved)')
            continue
        tc = crossings(d[:, col[r]])
        worst, n = None, 0
        for k in range(len(edges) - 1):
            if edges[k] < tinit:
                continue
            m = tc[(tc > edges[k]) & (tc <= edges[k + 1])]
            if len(m):
                n += 1
                worst = max(worst or 0.0, float(m[-1] - edges[k]))
        if worst is None:
            never.append(nm[net])
            continue
        late += worst > a + 1e-6
        pess.append(a - worst)
        rows.append(f'{nm[net]:16} {a:9.2f} {worst:9.2f} {a - worst:9.2f} {n:7d}'
                    + ('  LATER THAN STA' if worst > a + 1e-6 else ''))
    return setTmplt(SIM, {
        'dut': dut, 'raw': raw, 'ref': nm[ref],
        'table': f"{'net':16} {'STA ps':>9} {'sim ps':>9} {'STA-sim':>9} {'cycles':>7}\n" + '\n'.join(rows),
        'n_sw': len(rows), 'n_late': late,
        'pmin': f'{min(pess):.1f}' if pess else '-', 'pmax': f'{max(pess):.1f}' if pess else '-',
        'never': ', '.join(never) or 'none'})


# ── step 7: gating feasibility, one flip-flop at a time (n = 1) ─────────────

FLIP_FLOPS = _SIMLIB / 'PowerConfig' / 'flip_flops.yml'


def twins(settings: dict) -> dict:
    """{ungated symbol: gated twin symbol}: flip_flops.yml pairs + twins_extra."""
    t = {p['ungated']['symbol']: p['gated']['symbol']
         for p in (_read(FLIP_FLOPS) or {}).get('pairs', [])
         if isinstance(p, dict) and p.get('ungated') and p.get('gated')}
    t.update(settings.get('twins_extra') or {})
    return t


def _worst(rows):
    r = [x for x in rows if x['margin'] is not None]
    return min(r, key=lambda x: x['margin']) if r else None


GATING = """## $dut: clock gating one flip-flop at a time (n = 1), period $per ps, KMARGIN $k
A flip-flop is replaced by its self-clock-gated twin and the whole design re-analysed:
(a) its own data pins with the twin's setup, (b) every path it launches with the twin's
clock-to-Q. Feasible when the worst margin of the design stays >= 0.
$borrowed
Worst margin as drawn: $base
$table
All feasible ones together: $together
"""


def gating_report(dut: str, settings: dict) -> str:
    base = margins(dut, settings)
    g = base['graph']
    if g['missing'] or base['loops']:
        return margins_report(dut, settings)
    tw, ff = twins(settings), {}
    for scope in g['ff_scopes']:
        ff.setdefault(scope, g['flat']['leaves'][scope])
    lines = [f"{'flip-flop':16} {'cell':10} {'twin':10} {'own':>7} {'own gated':>9} "
             f"{'design':>7}  {'limited by':24} feasible"]
    feasible = {}
    for scope, lf in sorted(ff.items(), key=lambda x: x[1]['path']):
        twin = tw.get(lf['cell'])
        own = _worst([r for r in base['rows'] if r['scope'] == scope])
        if twin is None:
            label = 'is gated' if lf['cell'] in tw.values() else 'none'
            lines.append(f"{lf['path']:16} {lf['cell']:10} {label:10} {own['margin']:7.2f}")
            continue
        m = margins(dut, settings, {scope: twin})
        if m['graph']['missing']:
            lines.append(f"{lf['path']:16} {lf['cell']:10} {twin:10} no timing for the twin: "
                         + ', '.join(m['graph']['missing']))
            continue
        w = _worst(m['rows'])
        ow = _worst([r for r in m['rows'] if r['scope'] == scope])
        ok = w['margin'] >= 0
        if ok:
            feasible[scope] = twin
        lines.append(f"{lf['path']:16} {lf['cell']:10} {twin:10} {own['margin']:7.2f} "
                     f"{ow['margin']:9.2f} {w['margin']:7.2f}  {w['path'] + '/' + w['pin']:24} "
                     f"{'yes' if ok else 'NO'}")
    together = 'none feasible'
    if feasible:
        w = _worst(margins(dut, settings, feasible)['rows'])
        together = (f"{len(feasible)} flip-flops, worst margin {w['margin']:.2f} ps at "
                    f"{w['path']}/{w['pin']} ({'feasible' if w['margin'] >= 0 else 'NOT feasible'})")
    bw = _worst(base['rows'])
    used = {lf['cell'] for lf in ff.values()} | set(feasible.values())
    bor = [f"{c} uses {b}'s timing (borrowed)" for c, b in
           (settings.get('borrowed_sync_timing') or {}).items() if c in used]
    return setTmplt(GATING, {
        'dut': dut, 'per': base['per'], 'k': base['k'],
        'borrowed': ('Note: ' + '; '.join(bor) + '.') if bor else '',
        'base': f"{bw['margin']:.2f} ps at {bw['path']}/{bw['pin']}",
        'table': '\n'.join(lines), 'together': together})

# ── step 8: power removed by gating one flip-flop (n = 1) ───────────────────

CELL_CAPS = _SIMLIB / 'PowerConfig' / '_cell_capacitances.yml'


def _sym_model(cell: str) -> str | None:
    f = SYM_DIR / f'{cell}.sym'
    m = re.search(r'MODEL=(\w+)', f.read_text(errors='replace')) if f.is_file() else None
    return m.group(1) if m else None


def cell_energy(cell: str, vdd: float) -> dict | None:
    """Calibrated energy model of a sync cell (docs/Power_Estimation.md §5):
    clock fJ per period (CP and CN each change twice), fJ per state change,
    leakage W. A symbol calibrated as a variant of its model uses the variant."""
    caps = _read(CELL_CAPS) or {}
    ent = caps.get(_sym_model(cell) or '')
    if not ent:
        return None
    var = (ent.get('variants') or {}).get(cell) or {}
    if not var and ent.get('characterized_on') not in (None, cell):
        return None                    # the model was calibrated on another symbol
    c = var.get('capacitances_f') or ent.get('capacitances_f') or {}
    lk = var.get('leakage_w') or ent.get('leakage_w') or {}
    h = 0.5 * vdd * vdd * 1e15
    return {'src': f"{_sym_model(cell)}{' variant ' + cell if var else ''}",
            'clk_fj': h * 2 * (c.get('CP', 0.0) + c.get('CN', 0.0) + c.get('CLKB', 0.0)),
            'state_fj': h * c.get('STATE', 0.0),
            'leak_w': float(lk.get('frozen_mean', lk.get('mean', 0.0)))}


def vcd_activity(vcd: str, paths: list[str]) -> tuple[dict, int]:
    """Changes of each flip-flop's QP per clock cycle after INIT falls (falling
    CLK edges counted), from an iVerilog VCD: ({path: a}, cycles)."""
    from timing_slack import read_vcd
    ids, ch = read_vcd(vcd)
    sig = lambda suffix: next((ids[k] for k in sorted(ids, key=len) if k.endswith(suffix)), None)
    t0 = 0.0
    if sig('.INIT'):
        t0 = next((t for t, v in ch[sig('.INIT')] if v in ('0', 0)), 0.0)
    clk = ch.get(sig('.CLK'), [])
    edges = [t for (t, v), (_, p) in zip(clk[1:], clk[:-1]) if v in ('0', 0) and p in ('1', 1) and t > t0]
    n = max(len(edges), 1)
    act = {}
    for p in paths:
        q = sig('.' + p.replace('/', '.') + '.QP')
        act[p] = None if q is None else sum(1 for t, _ in ch[q][1:] if t > t0) / n
        c = sig('.' + p.replace('/', '.') + '.CP')
        # clock duty: CP changes per cycle / 2 (1 for a free-running clock, less
        # behind a block clock gate such as DIFF_BFRE)
        act[p + '#clk'] = 1.0 if c is None else sum(1 for t, _ in ch[c][1:] if t > t0) / n / 2
    return act, len(edges)


POWER_RPT = """## $dut: power removed by clock-gating one flip-flop (n = 1), period $per ps
Energy per cycle = clock duty * clock part + a * state-change part (+ leakage * period), from the
calibrated models (PowerConfig/_cell_capacitances.yml); a = changes of QP per cycle in
$vcd ($cycles cycles after INIT). saved = ungated - gated; break-even a where saved = 0.
$models
$table
Total saved by the feasible ones (step 7): $total uW of $base uW for these flip-flops.
Not included: the clock-net load of the pins (gated and ungated assumed equal), and the
flip-flops' outputs (the same in both).
"""


def gating_data(dut: str, vcd: str | None, settings: dict) -> dict:
    """Steps 6-8 as data: the ungated margins, and per flip-flop (n = 1) its twin,
    margins when swapped, activity and power (when a VCD is given)."""
    base = margins(dut, settings)
    g = base['graph']
    if g['missing'] or base['loops']:
        return {'base': base, 'ffs': [], 'cycles': 0, 'models': set()}
    per, tw = base['per'], twins(settings)
    vdd = float((_read(VERIFICATION) or {}).get('vdd_v', 0.8))
    bor = settings.get('borrowed_sync_timing') or {}
    ffs = {s: g['flat']['leaves'][s] for s in g['ff_scopes']}
    act, cycles = vcd_activity(vcd, [lf['path'] for lf in ffs.values()]) if vcd else ({}, 0)
    out, models = [], set()
    for scope, lf in sorted(ffs.items(), key=lambda x: x[1]['path']):
        cell, twin = lf['cell'], tw.get(lf['cell'])
        own = _worst([r for r in base['rows'] if r['scope'] == scope])
        e = {'scope': list(scope), 'path': lf['path'], 'cell': cell, 'twin': twin,
             'gated_already': cell in tw.values(), 'margin_ps': own['margin'],
             'activity': act.get(lf['path'])}
        if twin:
            m = margins(dut, settings, {scope: twin})
            w = _worst(m['rows'])
            ow = _worst([r for r in m['rows'] if r['scope'] == scope])
            e.update({'margin_gated_own_ps': ow['margin'], 'margin_gated_design_ps': w['margin'],
                      'limited_by': f"{w['path']}/{w['pin']}", 'timing_ok': w['margin'] >= 0})
            # each cell's own calibration; if either side has none, the borrowed pair for both
            u_cell, g_cell = cell, twin
            eu, eg = cell_energy(u_cell, vdd), cell_energy(g_cell, vdd)
            if (eu is None or eg is None) and cell in bor:
                u_cell, g_cell = bor[cell], tw.get(bor[cell])
                eu, eg = cell_energy(u_cell, vdd), cell_energy(g_cell, vdd)
            a = e['activity']
            f = e['clock_duty'] = act.get(lf['path'] + '#clk', 1.0)
            if eu and eg:
                models.add(f"{cell} -> {u_cell} ({eu['src']}), twin -> {g_cell} ({eg['src']})")
                d_state = eg['state_fj'] - eu['state_fj']
                fix = f * (eu['clk_fj'] - eg['clk_fj']) + (eu['leak_w'] - eg['leak_w']) * per * 1e3
                e['break_even_activity'] = fix / d_state if d_state > 0 else None
                e['energy_model_borrowed'] = u_cell != cell
            if eu and eg and a is not None:
                pu = (f * eu['clk_fj'] + a * eu['state_fj']) / per * 1e3 + eu['leak_w'] * 1e6
                pg = (f * eg['clk_fj'] + a * eg['state_fj']) / per * 1e3 + eg['leak_w'] * 1e6
                e.update({'p_idle': 1 - a, 'power_ungated_uw': pu, 'power_gated_uw': pg,
                          'saved_uw': pu - pg, 'saved_pct': 100 * (pu - pg) / pu})
            e['recommended'] = bool(e.get('timing_ok') and (e.get('saved_uw') or 0) > 0)
        out.append(e)
    rec = {tuple(e['scope']): e['twin'] for e in out if e.get('recommended')}
    together = _worst(margins(dut, settings, rec)['rows']) if rec else None
    return {'base': base, 'ffs': out, 'cycles': cycles, 'models': models,
            'together': None if together is None else
            {'margin_ps': together['margin'], 'at': f"{together['path']}/{together['pin']}"}}


def power_report(dut: str, vcd: str, settings: dict) -> str:
    gd = gating_data(dut, vcd, settings)
    if not gd['ffs']:
        return margins_report(dut, settings)
    bor = settings.get('borrowed_sync_timing') or {}
    lines = [f"{'flip-flop':16} {'a':>6} {'ungated uW':>10} {'gated uW':>9} {'saved uW':>9} "
             f"{'saved %':>7} {'break-even a':>12} {'timing':>7}"]
    total = base_uw = 0.0
    for e in gd['ffs']:
        if not e['twin']:
            continue
        if 'saved_uw' not in e:
            lines.append(f"{e['path']:16} no energy model or no QP in the VCD")
            continue
        if e['recommended']:
            total += e['saved_uw']
        base_uw += e['power_ungated_uw']
        lines.append(f"{e['path']:16} {e['activity']:6.3f} {e['power_ungated_uw']:10.2f} "
                     f"{e['power_gated_uw']:9.2f} {e['saved_uw']:9.2f} {e['saved_pct']:7.1f} "
                     f"{e['break_even_activity']:12.3f} {'ok' if e['timing_ok'] else 'FAILS':>7}")
    return setTmplt(POWER_RPT, {
        'dut': dut, 'per': gd['base']['per'], 'vcd': vcd, 'cycles': gd['cycles'],
        'models': 'Models: ' + '; '.join(sorted(gd['models'])) +
                  ('  (borrowed: no calibration of the drawn cell)'
                   if any(e.get('energy_model_borrowed') for e in gd['ffs']) else ''),
        'table': '\n'.join(lines), 'total': f'{total:.2f}', 'base': f'{base_uw:.2f}'})


# ── step 9: output files ────────────────────────────────────────────────────

CANDIDATES_MD = """# Clock-gating candidates: $dut in $tb

Written by `vy sta_margin.py --write $dut --tb $tb` on $date (plan
~/.claude/plans/sta-margin-for-clock-gating.md, steps 6-9). Data: `gating_candidates.yml`
and `timing_margins.yml` in this folder.

- Period $per ps, KMARGIN $k: margin = period - (1 + KMARGIN) * D - clock-to-Q - setup.
- Activity a = changes of QP per clock cycle in `$vcd` ($cycles cycles).
- Gating one flip-flop (n = 1) replaces it by its self-clock-gated twin; it is
  recommended when the design still meets timing and the power saved is > 0.
$notes

| flip-flop | cell | twin | margin ps | gated: margin ps | a | saved uW | saved % | recommended |
|---|---|---|---:|---:|---:|---:|---:|---|
$rows

Recommended: $n_rec flip-flops, $saved uW saved of $total uW (these flip-flops, at $per ps).
All recommended ones gated together: $together.
"""


def write_outputs(dut: str, tb: str, vcd: str | None, settings: dict) -> list[Path]:
    """Step 9: PowerConfig/<tb>/timing_margins.yml, gating_candidates.yml and .md."""
    import datetime
    import yaml
    gd = gating_data(dut, vcd, settings)
    base = gd['base']
    if not gd['ffs']:
        raise SystemExit(margins_report(dut, settings))
    folder = _SIMLIB / 'PowerConfig' / tb
    folder.mkdir(exist_ok=True)
    date = datetime.date.today().isoformat()
    r2 = lambda x: None if x is None else round(float(x), 3)
    k = base['k']
    head = {'dut': dut, 'testbench': tb, 'date': date, 'period_ps': base['per'], 'kmargin': k,
            'delay_index': int(settings.get('delay_index', 1)),
            'borrowed_sync_timing': {c: b for c, b in (settings.get('borrowed_sync_timing') or {}).items()
                                     if c in {e['cell'] for e in gd['ffs']} | {e['twin'] for e in gd['ffs']}}}
    tm = dict(head, end_points=[{
        'scope': list(r['scope']), 'instance': r['path'], 'pin': r['pin'], 'net': r['net'],
        'start': None if r['start'] is None else
                 {'kind': r['start'][0], 'instance': r['start'][1], 'pin': r['start'][2]},
        'D_ps': r2(r['D']), 'start_offset_ps': r2(r['offset']), 'setup_ps': r2(r['setup']),
        'margin_ps': r2(r['margin']),
        'margin_k0_ps': None if r['margin'] is None else r2(r['margin'] + k * r['D']),
        'path': [{'instance': p, 'from': i, 'to': o, 'ps': r2(d)} for p, i, o, d in r['steps']]}
        for r in sorted(base['rows'], key=lambda r: (r['margin'] is None, r['margin'] or 0))])
    ffs = sorted(gd['ffs'], key=lambda e: -(e.get('saved_uw') or float('-inf')))
    tg = gd['together'] and {'margin_ps': r2(gd['together']['margin_ps']), 'at': gd['together']['at']}
    gc = dict(head, vcd=vcd, cycles=gd['cycles'], models=sorted(gd['models']), n=1,
              all_recommended_together=tg, groups=[
        {'bits': [e['path']], 'n': 1, **{kk: (r2(v) if isinstance(v, float) else v)
                                          for kk, v in e.items() if kk != 'path'}}
        for e in ffs])
    files = [folder / 'timing_margins.yml', folder / 'gating_candidates.yml', folder / 'gating_candidates.md']
    hdr = '# Written by sta_margin.py (plan ~/.claude/plans/sta-margin-for-clock-gating.md); do not edit.\n'
    files[0].write_text(hdr + yaml.safe_dump(tm, sort_keys=False, width=100))
    files[1].write_text(hdr + yaml.safe_dump(gc, sort_keys=False, width=100))
    # the .md is filled from the YAML just written
    gcy = yaml.safe_load(files[1].read_text())
    f = lambda v, fmt: '-' if v is None else format(v, fmt)
    rows = [f"| {g['bits'][0]} | {g['cell']} | {g['twin'] or ('is gated' if g['gated_already'] else 'none')} "
            f"| {f(g['margin_ps'], '.2f')} | {f(g.get('margin_gated_design_ps'), '.2f')} "
            f"| {f(g['activity'], '.3f')} | {f(g.get('saved_uw'), '.2f')} | {f(g.get('saved_pct'), '.1f')} "
            f"| {'yes' if g.get('recommended') else ('-' if not g['twin'] else 'no VCD' if g.get('saved_uw') is None else 'no')} |"
            for g in gcy['groups']]
    rec = [g for g in gcy['groups'] if g.get('recommended')]
    notes = [f'- Timing borrowed: {c} uses {b} ({"ff_sta.yml"}).' for c, b in gcy['borrowed_sync_timing'].items()]
    notes += [f'- Energy model: {m}.' for m in gcy['models']]
    notes.append('- Not included: area, the clock-net load of the pins (assumed equal), groups n > 1.')
    files[2].write_text(setTmplt(CANDIDATES_MD, {
        'dut': dut, 'tb': tb, 'date': date, 'per': gcy['period_ps'], 'k': gcy['kmargin'],
        'vcd': gcy['vcd'] or 'no VCD', 'cycles': gcy['cycles'], 'notes': '\n'.join(notes),
        'rows': '\n'.join(rows), 'n_rec': len(rec),
        'together': 'none' if not gcy['all_recommended_together'] else
                    f"worst margin {gcy['all_recommended_together']['margin_ps']:.2f} ps at "
                    f"{gcy['all_recommended_together']['at']}",
        'saved': f"{sum(g['saved_uw'] for g in rec):.2f}",
        'total': f"{sum(g.get('power_ungated_uw') or 0 for g in gcy['groups'] if g['twin']):.2f}"}))
    return files


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--check', nargs='+', metavar='DUT')
    g.add_argument('--nets', nargs='+', metavar='DUT', help='step 2: flat nets and their check')
    g.add_argument('--margins', nargs='+', metavar='DUT', help='steps 3-6: setup margin per data input')
    g.add_argument('--gating', nargs='+', metavar='DUT', help='step 7: which flip-flops may be clock-gated')
    g.add_argument('--power', metavar='DUT', help='step 8: power removed by gating each flip-flop (needs --vcd)')
    g.add_argument('--write', metavar='DUT', help='step 9: write PowerConfig/<TB>/timing_margins.yml, '
                   'gating_candidates.yml/.md (needs --tb; --vcd for power)')
    ap.add_argument('--vcd', metavar='VCD', help='with --power / --write: iVerilog run giving each flip-flop its activity')
    ap.add_argument('--tb', metavar='TB', help='with --write: the test bench (PowerConfig/<TB>/)')
    ap.add_argument('--brute', action='store_true', help='with --margins: check against every path')
    ap.add_argument('--sim', metavar='RAW', help='with --margins (one DUT): check STA against a SPICE '
                    'run (opt-in; slow, the usual check is iVerilog)')
    a = ap.parse_args()
    settings = _read(SETTINGS) or {}
    if a.write:
        if not a.tb:
            ap.error('--write needs --tb')
        for f in write_outputs(a.write, a.tb, a.vcd, settings):
            print('written', f.relative_to(_SIMLIB))
        return
    if a.power:
        if not a.vcd:
            ap.error('--power needs --vcd')
        print(power_report(a.power, a.vcd, settings))
        return
    if a.gating:
        for dut in a.gating:
            print(gating_report(dut, settings))
        return
    if a.margins:
        for dut in a.margins:
            print(margins_report(dut, settings))
            if a.brute:
                g = timing_graph(dut, settings)
                k = float(settings.get('kmargin', 0.25))
                arr, _ = longest_paths(g, k)
                bf = brute_force(g, k)
                bad = [n for n in set(arr) | set(bf) if abs(arr.get(n, -1e9) - bf.get(n, -1e9)) > 1e-9]
                print(f'brute force: {len(bf)} nets, {len(bad)} differ from the longest-path pass')
            if a.sim:
                print(sim_check(dut, a.sim, settings))
        return
    if a.nets:
        for dut in a.nets:
            print(nets_report(dut))
        print('next: step 3 (sta-margin-for-clock-gating.md), timing arcs')
        return
    for dut in a.check:
        print(report(dut, coverage(dut, settings)))
    print('next: add the missing cells (gate_line.py), confirm the pin roles in '
          'PowerConfig/sta_settings.yml')


if __name__ == '__main__':
    main()
