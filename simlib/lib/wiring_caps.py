"""Wiring capacitance for the SPICE netlist, by the digital estimator's rule.

The digital power estimate charges every net a wiring capacitance of
WIRING_FRACTION x the input-pin capacitance it drives (PowerConfig/wiring_rule.yml,
`fraction`, 0.6 since 2026-12-11; init_static_capacitance.py). xschem's schematic
netlist has no wiring at all, so SPICE and the digital estimate weren't comparable.
add_wiring_caps() adds the same capacitance to the netlist text, once per subckt type:

  - inside every hierarchical subckt, and in the flat testbench body, one
    capacitor to ground on each net the subckt owns;
  - a subckt's port nets get none: they are charged once, in the parent
    that owns them (the digital table zeroes child ports the same way);
  - leaf standard cells (.sym with verilog_primitive = true, or no X
    instances at all) get none: their insides are the characterized cell;
  - the driven capacitance of a net is the input pins of every leaf cell it
    reaches, through the child subckts' ports: a leaf pin's SPICE-measured
    input_capacitances_f in PowerConfig/_cell_capacitances.yml, keyed by the
    symbol's MODEL= (else DG_<cell>), or the 2 fF placeholder. Bus bits are
    separate SPICE nets with their own fan-out.

See docs/Power_Estimation.md §3.2.
"""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path
from string import Template

from lib.power_utils import SUPPLY_NAMES, WIRING_FRACTION
from lib.spice_netlist import (
    _ENDS_RE, _SUBCKT_RE, SubcktInfo, fix_xschem_netlist, parse_spice_subckts,
)

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

_HEADER = '* wiring capacitance (lib/wiring_caps.py): $frac x driven input capacitance, $n nets\n'
_CAP = 'CW_$k $net 0 ${c}f\n'

_SYM_PATH_RE = re.compile(r'^\*\*\s*sym_path:\s*(\S+)')
_TOP_SUBCKT_RE = re.compile(r'^\*\*\.subckt\s+(\S+)', re.IGNORECASE)
_TOP_ENDS_RE = re.compile(r'^\*\*\.ends\b', re.IGNORECASE)
_VPRIM_RE = re.compile(r'^\s*verilog_primitive\s*=\s*true', re.IGNORECASE | re.MULTILINE)
_GROUNDS = {'0', 'GND'}
_MODEL_RE = re.compile(r'\bMODEL=(\S+?)["\s]')
PLACEHOLDER_PIN_FF = 2.0   # a pin without a SPICE-measured value (as generate_default_input_capacitances.py)
_SHARED = Path(__file__).resolve().parent.parent / 'PowerConfig' / '_cell_capacitances.yml'

_prim_cache: dict[str, bool] = {}


def is_primitive_sym(sym_path: str | None) -> bool:
    """True if the .sym marks a leaf standard cell (verilog_primitive = true),
    the same test as verilogParse's ver_lib_refresh.is_primitive()."""
    if not sym_path:
        return False
    if sym_path not in _prim_cache:
        try:
            text = Path(sym_path).expanduser().read_text(errors='replace')
        except OSError:
            text = ''
        _prim_cache[sym_path] = bool(_VPRIM_RE.search(text))
    return _prim_cache[sym_path]


def _sym_paths(text: str) -> dict[str, str]:
    """{subckt name: its ** sym_path:} from xschem's expansion headers."""
    paths: dict[str, str] = {}
    last: str | None = None
    for line in text.splitlines():
        m = _SYM_PATH_RE.match(line)
        if m:
            last = m.group(1)
            continue
        m = _SUBCKT_RE.match(line)
        if m:
            if last:
                paths[m.group(1)] = last
            last = None
    return paths


def _top_name(text: str) -> str | None:
    for line in text.splitlines():
        m = _TOP_SUBCKT_RE.match(line)
        if m:
            return m.group(1)
    return None


def _port_dir(sc: SubcktInfo, port: str) -> str | None:
    return sc.port_dirs.get(port) or sc.port_dirs.get(re.sub(r'\[.*?\]$', '', port))


def _is_supply(net: str) -> bool:
    return net.upper() in SUPPLY_NAMES or net.upper() in _GROUNDS


def _sym_model(sym_path: str | None) -> str | None:
    """The Verilog module a .sym names (MODEL= in its template), or None."""
    if not sym_path:
        return None
    try:
        m = _MODEL_RE.search(Path(sym_path).expanduser().read_text(errors='replace'))
    except OSError:
        return None
    return m.group(1) if m else None


def _load_shared() -> dict:
    import yaml
    try:
        with open(_SHARED) as f:
            return yaml.load(f, Loader=getattr(yaml, 'CSafeLoader', yaml.SafeLoader)) or {}
    except OSError:
        return {}


def wiring_caps_by_subckt(text: str, shared: dict | None = None,
                          missing: set | None = None) -> dict[str, list[tuple[str, float]]]:
    """{subckt name: [(net, C in fF), ...]} for every subckt that gets
    wiring, in net order: C = WIRING_FRACTION x the leaf input-pin capacitance
    the net drives (nets driving none get no capacitor). The flat testbench body
    is listed under its **.subckt name, with all its nets (it has no parent).
    shared: _cell_capacitances.yml's contents (read when None); missing collects
    (cell, pin) given the placeholder."""
    subckts = parse_spice_subckts(fix_xschem_netlist(text))
    sym_paths = _sym_paths(text)
    top = _top_name(text)
    shared = _load_shared() if shared is None else shared
    missing = set() if missing is None else missing

    def is_leaf(name: str) -> bool:
        sc = subckts[name]
        return name != top and (not sc.instances or is_primitive_sym(sym_paths.get(name)))

    def leaf_pin_ff(name: str, port: str) -> float:
        base = re.sub(r'\[.*?\]$', '', port)
        for model in (_sym_model(sym_paths.get(name)), f'DG_{name}', name):
            pins = ((shared.get(model) or {}) if model else {}).get('input_capacitances_f') or {}
            if base in pins:
                return float(pins[base]) * 1e15
        missing.add((name, base))
        return PLACEHOLDER_PIN_FF

    memo: dict[tuple[str, int], float] = {}

    def port_load(name: str, i: int, depth: int = 0) -> float:
        """Input-pin capacitance seen into port i of subckt `name` (fF)."""
        key = (name, i)
        if key in memo:
            return memo[key]
        sc = subckts.get(name)
        memo[key] = 0.0
        if sc is None or i >= len(sc.ports) or depth > 64:
            return 0.0
        port = sc.ports[i]
        if is_leaf(name):
            c = leaf_pin_ff(name, port) if _port_dir(sc, port) == 'in' and not _is_supply(port) else 0.0
        else:
            c = net_load(sc, port, depth + 1)
        memo[key] = c
        return c

    def net_load(sc: SubcktInfo, net: str, depth: int) -> float:
        total = 0.0
        for inst in sc.instances:
            if inst['subckt'] not in subckts:
                continue
            for j, n in enumerate(inst['nets']):
                if n == net:
                    total += port_load(inst['subckt'], j, depth)
        return total

    caps: dict[str, list[tuple[str, float]]] = {}
    for name, sc in subckts.items():
        if name != top and is_leaf(name):
            continue
        nets: set[str] = set()
        for inst in sc.instances:
            nets.update(inst['nets'])
        for dev in sc.devices:
            nets.update(dev['nets'])
        owned = nets - (set() if name == top else set(sc.ports))
        entries = []
        for net in sorted(owned):
            if not net or _is_supply(net):
                continue
            c = WIRING_FRACTION * net_load(sc, net, 0)
            if c > 0.0:
                entries.append((net, c))
        caps[name] = entries
    return caps


def _instance_counts(subckts: dict[str, SubcktInfo], top: str | None) -> Counter[str]:
    """How many times each subckt is instantiated in the flattened design."""
    counts: Counter[str] = Counter()

    def walk(name: str, mult: int, depth: int) -> None:
        sc = subckts.get(name)
        if sc is None or depth > 64:
            return
        for inst in sc.instances:
            counts[inst['subckt']] += mult
            walk(inst['subckt'], mult, depth + 1)

    if top:
        counts[top] = 1
        walk(top, 1, 0)
    return counts


def add_wiring_caps(text: str, shared: dict | None = None) -> tuple[str, dict]:
    """Return (netlist text with wiring capacitors, summary).

    The capacitors go just before each subckt's .ends (the flat body's
    **.ends), to node 0. The summary has n_caps (lines written), by_subckt
    {name: (n, fF)} and flat_total_ff (summed over every instance)."""
    missing: set = set()
    caps = wiring_caps_by_subckt(text, shared, missing)
    out: list[str] = []
    current: str | None = None
    for line in text.splitlines(keepends=True):
        m = _TOP_SUBCKT_RE.match(line) or _SUBCKT_RE.match(line)
        if m:
            current = m.group(1)
        elif (_TOP_ENDS_RE.match(line) or _ENDS_RE.match(line)) and current:
            entries = caps.get(current) or []
            if entries:
                out.append(setTmplt(_HEADER, dict(frac=f'{WIRING_FRACTION:g}', n=len(entries))))
                out.extend(setTmplt(_CAP, dict(k=k, net=net, c=f'{c:g}'))
                           for k, (net, c) in enumerate(entries))
            current = None
        out.append(line)
    counts = _instance_counts(parse_spice_subckts(fix_xschem_netlist(text)), _top_name(text))
    by_subckt = {name: (len(e), sum(c for _n, c in e)) for name, e in caps.items() if e}
    summary = {
        'n_caps': sum(n for n, _c in by_subckt.values()),
        'by_subckt': by_subckt,
        'flat_total_ff': sum(ff * counts.get(name, 0) for name, (_n, ff) in by_subckt.items()),
        'placeholder_pins': sorted(missing),
    }
    return ''.join(out), summary
