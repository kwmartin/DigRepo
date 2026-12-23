"""Coverage testbench generation -- automatic input-stimulus generator for
energy/delay characterization (Binary Count / Gray Code Count / Random
Inputs). See docs/Coverage_Testbenches.md at the repo root for the full design.

Pure/headless: no Qt here. run_sim_ui.py's CoverageDialog and _on_coverage()
drive this module and handle all UI/persistence concerns.
"""

from __future__ import annotations

import random
import re
from pathlib import Path
from lib.folders import local

from lib.glbls import rd_yml
from lib.wave_data_model import Segment, transitions_to_segments, snap01, fmt_tm_expr, expr_to_abs_time

# ══════════════════════════════════════════════════════════════════════════
# circuit=async|sync lookup -- cascading .mod -> ver_lib/*.v -> aggregate .v
# ══════════════════════════════════════════════════════════════════════════

_MOD_MODULES_DIR = local('/home/martin/.xschem/mod_modules')
_VERILOG_LIB_DIR = local('/home/martin/.xschem/verilogParse/ver_lib')
_AGGREGATE_V_FILES = [
    local('/home/martin/.xschem/std28_lib/diglib28_vl.v'),
    local('/home/martin/.xschem/std28_lib/cstm_diglib28_vl.v'),
]

# The only capacitor symbol permitted at the top level of a Coverage
# testbench (std28_lib/spice/CAP.sym, template=... MODEL=CAP) -- other
# capacitor-family cells (NCAP, CAP_LD2, CAPLD_*, ...) exist in the library
# but are not allowed there per the user's guarantee.
CAP_SUBCKT_NAME = 'CAP'

_AGGREGATE_TEXT_CACHE: dict[Path, str] = {}


def _aggregate_text(path: Path) -> str:
    if path not in _AGGREGATE_TEXT_CACHE:
        try:
            _AGGREGATE_TEXT_CACHE[path] = path.read_text()
        except OSError:
            _AGGREGATE_TEXT_CACHE[path] = ''
    return _AGGREGATE_TEXT_CACHE[path]


def _circuit_from_verilog_text(text: str, module_name: str) -> str | None:
    """Search module_name's own body (module ... endmodule) for a
    `parameter circuit = "async"/"sync"/"subcirc"` declaration, handling both
    single-line and multi-line `#( parameter circuit = ... )` forms."""
    pat = re.compile(
        r'\bmodule\s+' + re.escape(module_name) + r'\b(.*?)(?:endmodule|\Z)',
        re.IGNORECASE | re.DOTALL,
    )
    m = pat.search(text)
    if not m:
        return None
    cm = re.search(r'\bcircuit\s*=\s*"(async|sync|subcirc)"', m.group(1), re.IGNORECASE)
    return cm.group(1).lower() if cm else None


def _circuit_from_mod(module_name: str) -> str | None:
    path = _MOD_MODULES_DIR / f'{module_name}.mod'
    if not path.exists():
        return None
    try:
        mod = rd_yml(str(path))
    except Exception:
        return None
    if not isinstance(mod, dict):
        return None
    for p in mod.get('params') or []:
        if isinstance(p, dict) and p.get('name') == 'circuit':
            val = str(p.get('value', '')).strip().lower()
            if val in ('async', 'sync', 'subcirc'):
                return val
    return None


def _circuit_from_ver_lib(module_name: str) -> str | None:
    path = _VERILOG_LIB_DIR / f'{module_name}.v'
    if not path.exists():
        return None
    try:
        text = path.read_text()
    except OSError:
        return None
    return _circuit_from_verilog_text(text, module_name)


_AGGREGATE_CIRCUIT_CACHE: dict[str, str | None] = {}


def _circuit_from_aggregate(module_name: str) -> str | None:
    # Remembered per module for as long as _AGGREGATE_TEXT_CACHE keeps the
    # text: the power estimate asks for each of thousands of instances, and
    # each regex search of the library took ~0.3 ms (8 s per Activity Report
    # on TST_COEFF_MLTPLY).
    if module_name in _AGGREGATE_CIRCUIT_CACHE:
        return _AGGREGATE_CIRCUIT_CACHE[module_name]
    result = None
    for path in _AGGREGATE_V_FILES:
        val = _circuit_from_verilog_text(_aggregate_text(path), module_name)
        if val is not None:
            result = val
            break
    _AGGREGATE_CIRCUIT_CACHE[module_name] = result
    return result


def circuit_param(module_name: str) -> str | None:
    """Cascading circuit=async|sync lookup for *module_name*.

    Order: ~/.xschem/mod_modules/<module>.mod's params list (cheapest, zero
    parsing) -> ~/.xschem/verilogParse/ver_lib/<module>.v (regex) -> the two
    aggregate standard-cell Verilog files (regex). The cascade exists
    because the .mod/ver_lib caches can have the parameter stripped even
    when the aggregate file still declares it (confirmed for CAP1) -- the
    two aggregate files are ground truth.

    A hierarchical module built of flip-flops declares circuit="subcirc"
    (e.g. CNTRM8, KM_CNTR4E); it is returned as "sync", as the pipeline maps
    it for the Swift simulator -- Coverage then leaves its CLK/INIT alone
    instead of driving them as data inputs.
    """
    for fn in (_circuit_from_mod, _circuit_from_ver_lib, _circuit_from_aggregate):
        val = fn(module_name)
        if val is not None:
            return 'sync' if val == 'subcirc' else val
    return None


def diglib28_circuit_param(module_name: str) -> str | None:
    """circuit=async|sync lookup restricted to the aggregate standard-cell
    library files (diglib28_vl.v / cstm_diglib28_vl.v) only.

    Unlike circuit_param(), this does NOT fall back to the .mod/ver_lib
    caches, which report a circuit=async/sync parameter for *every* module
    (including hierarchical, non-primitive ones like CNTRM8) -- not just the
    pre-characterized standard cells. Returns None for any module not
    actually declared in the aggregate library, which is the definitive
    answer to "is this one of the pre-characterized primitive cells SPICE
    power calibration is restricted to" (see docs/Power_Minimize.md).
    """
    return _circuit_from_aggregate(module_name)


# ══════════════════════════════════════════════════════════════════════════
# DUT identification
# ══════════════════════════════════════════════════════════════════════════

class DutResolutionError(Exception):
    """Raised when Coverage cannot uniquely identify the circuit=async|sync
    value for the currently-loaded circuit."""


def find_dut_circuit(top) -> str:
    """Return the circuit=async|sync value that applies to *top* (a
    SubcktInfo).

    gen_source_lines() always drives top.ports directly -- there is no
    mechanism in this codebase to drive a net nested inside a wrapped
    instance -- so top.ports is what Coverage drives regardless of which
    branch below resolves the circuit value.

    If top.name itself is a characterizable module (has a circuit=
    parameter), use it directly -- the normal case, whether top is a DUT
    symbol opened directly or a hand-built testbench whose own ports pass
    straight through to a single wrapped DUT instance.

    Otherwise, top is a wrapper schematic: identify the single top-level
    instance that is not IDL_INV*/CAP (per the user's guarantee) and use
    its own circuit= value.
    """
    circuit = circuit_param(top.name)
    if circuit is not None:
        return circuit

    candidates = [
        inst for inst in top.instances
        if not inst.get('subckt', '').upper().startswith('IDL_INV')
        and inst.get('subckt', '').upper() != CAP_SUBCKT_NAME
    ]
    if len(candidates) != 1:
        names = ', '.join(f"{i['name']} ({i['subckt']})" for i in candidates) or '(none)'
        raise DutResolutionError(
            f"Coverage needs exactly one non-IDL_INV*/non-CAP top-level "
            f"instance to identify the circuit under test; found "
            f"{len(candidates)}: {names}"
        )
    inst = candidates[0]
    circuit = circuit_param(inst['subckt'])
    if circuit is None:
        # The subcircuit is named after the symbol, which may name another
        # Verilog model (KM_ENBL_BFR2A: MODEL=ENBL_BFRC).
        from characterize_cell_power import _model_of
        model = _model_of(inst['subckt'])
        circuit = circuit_param(model) if model != inst['subckt'] else None
    if circuit is None:
        raise DutResolutionError(
            f"Could not determine circuit=async|sync for {inst['subckt']} "
            f"(instance {inst['name']})"
        )
    return circuit


_ASYNC_EXCLUDE = {'VDD', 'VSS'}
_SYNC_EXCLUDE = {'VDD', 'VSS', 'INIT', 'CP', 'CN', 'CLK'}


def driven_inputs(ports: list[str], port_dirs: dict[str, str], circuit: str) -> list[str]:
    """Return the subset of *ports* Coverage should drive, in declared
    order: input-direction ports minus the circuit-type exclusion set."""
    exclude = _SYNC_EXCLUDE if circuit == 'sync' else _ASYNC_EXCLUDE
    return [
        p for p in ports
        if port_dirs.get(p, 'in') == 'in' and p.upper() not in exclude
    ]


# ══════════════════════════════════════════════════════════════════════════
# Sequence generation -- (time_pu, value) pairs, time in period units
# ══════════════════════════════════════════════════════════════════════════

def binary_count_values(num_periods: int, nbits: int) -> list[tuple[float, int]]:
    """Counter starts at 0 at t=1*PER and increments every period,
    wrapping at 2**nbits (i.e. rolling over once num_periods exceeds
    2**nbits, per the "1 + 2**n periods" rollover)."""
    mask = (1 << nbits) - 1 if nbits > 0 else 0
    seq = [(0.0, 0)]
    for i in range(1, num_periods + 1):
        seq.append((snap01(float(i)), (i - 1) & mask))
    return seq


def gray_code(i: int) -> int:
    return i ^ (i >> 1)


def gray_count_values(num_periods: int, nbits: int) -> list[tuple[float, int]]:
    """Same timing as binary_count_values, but values follow the
    binary-to-Gray sequence i XOR (i >> 1).

    The counter must be masked to nbits *before* Gray-encoding, not after:
    masking the encoded output doesn't roll the counter over correctly
    (e.g. for nbits=3, gray_code(8) & 7 == 4, not 0 -- the wraparound has
    to happen on the underlying binary counter, gray_code(8 & 7) == 0).
    gray_code() of an nbits-masked input is always itself within nbits, so
    no separate mask on the output is needed.
    """
    mask = (1 << nbits) - 1 if nbits > 0 else 0
    seq = [(0.0, 0)]
    for i in range(1, num_periods + 1):
        seq.append((snap01(float(i)), gray_code((i - 1) & mask)))
    return seq


def random_values(num_periods: int, nbits: int, seed=None) -> list[tuple[float, int]]:
    """0 at t=0, then a freshly-randomized nbits-wide value every period
    from t=1*PER onward."""
    rng = random.Random(seed)
    seq = [(0.0, 0)]
    for i in range(1, num_periods + 1):
        val = rng.getrandbits(nbits) if nbits > 0 else 0
        seq.append((snap01(float(i)), val))
    return seq


def all_pairs_circuit(nbits: int, rng: random.Random | None = None) -> list[int]:
    """Eulerian circuit on the complete directed graph of the 2**nbits input
    vectors (no self-loops): a vertex walk starting and ending at 0 in which
    every ordered (old, new) pair with old != new appears exactly once, i.e.
    N*(N-1) transitions for N = 2**nbits. Every vertex has equal in- and
    out-degree (N-1), so the circuit always exists (Hierholzer). With *rng*
    the order the edges are taken in is shuffled, giving a different walk
    over the same set of pairs."""
    n = 1 << nbits
    if n < 2:
        return [0]
    unused = {v: [w for w in range(n) if w != v] for v in range(n)}
    if rng is not None:
        for nbrs in unused.values():
            rng.shuffle(nbrs)
    stack, walk = [0], []
    while stack:
        v = stack[-1]
        if unused[v]:
            stack.append(unused[v].pop())
        else:
            walk.append(stack.pop())
    return walk[::-1]


def single_change_circuit(nbits: int, rng: random.Random | None = None) -> list[int]:
    """Eulerian circuit over the one-input changes: a vertex walk from 0 back
    to 0 in which every (old, new) pair differing in exactly one bit appears
    once, nbits * 2**nbits transitions (the directed edges of the nbits-cube;
    in- and out-degree nbits at every vertex, so the circuit exists). For the
    toggle model, fitted on single-input switching (designer, 2026-10-28)."""
    n = 1 << nbits
    if nbits < 1:
        return [0]
    unused = {v: [v ^ (1 << k) for k in range(nbits)] for v in range(n)}
    if rng is not None:
        for nbrs in unused.values():
            rng.shuffle(nbrs)
    stack, walk = [0], []
    while stack:
        v = stack[-1]
        if unused[v]:
            stack.append(unused[v].pop())
        else:
            walk.append(stack.pop())
    return walk[::-1]


def single_change_values(num_periods: int, nbits: int, seed=None) -> list[tuple[float, int]]:
    """0 at t=0, then one step of a single_change_circuit every period: every
    one-input change once per nbits * 2**nbits periods; laps as in
    all_pairs_values."""
    rng = random.Random(seed) if seed is not None else None
    seq = [(0.0, 0)]
    lap: list[int] = []
    for i in range(1, num_periods + 1):
        if not lap:
            lap = single_change_circuit(nbits, rng)[1:] or [0]
        seq.append((snap01(float(i)), lap.pop(0)))
    return seq


def all_pairs_values(num_periods: int, nbits: int, seed=None) -> list[tuple[float, int]]:
    """0 at t=0, then one step of an all-pairs circuit (all_pairs_circuit)
    every period from t=1*PER onward, so every (old, new) input-vector pair
    occurs once per 2**nbits * (2**nbits - 1) periods -- 56 for 3 inputs.
    Successive laps reuse the circuit; with *seed* each lap is a different
    random walk over the same pairs (each lap starts and ends at 0, so laps
    join without an extra transition)."""
    rng = random.Random(seed) if seed is not None else None
    seq = [(0.0, 0)]
    lap: list[int] = []
    for i in range(1, num_periods + 1):
        if not lap:
            lap = all_pairs_circuit(nbits, rng)[1:] or [0]
        seq.append((snap01(float(i)), lap.pop(0)))
    return seq


def one_hot_values(values: list[tuple[float, int]], group_bits: list[int],
                   active: int = 1, seed=None) -> list[tuple[float, int]]:
    """Constrain a group of bits to one-hot in every value of a (time, value)
    sequence, the t=0 value included: exactly one bit of the group is at
    *active* (1, or 0 for one-cold), the others at its complement. Which bit
    is drawn at random each period (it repeats a quarter of the time for a
    4-bit group), so the group's own transitions are covered too. For a
    one-hot select (DG_MX_4X1's S[3:0]): random bits turn several selects on
    at once and short the data inputs together, which is no power the cell
    ever draws in use.

    Drivers that invert (the characterization testbenches' IDL_INV2) need
    active=0 for the DUT side to be one-hot."""
    rng = random.Random(seed)
    mask = sum(1 << b for b in group_bits)
    out = []
    for t, v in values:
        k = rng.choice(group_bits)
        group = (1 << k) if active else (mask & ~(1 << k))
        out.append((t, (v & ~mask) | group))
    return out


def complement_values(values: list[tuple[float, int]],
                      layout: list[tuple[int, bool]]) -> list[tuple[float, int]]:
    """Expand a (time, value) sequence over the independent inputs to every
    driven input: bit k of the result is independent bit layout[k][0],
    inverted when layout[k][1]. A differential pair (KM_ENBL_BFR2A's DP, DN)
    is one independent input and its complement, so the pair is never
    driven to the same level."""
    out = []
    for t, v in values:
        w = 0
        for k, (j, inv) in enumerate(layout):
            w |= (((v >> j) & 1) ^ int(inv)) << k
        out.append((t, w))
    return out


def invert_values(values: list[tuple[float, int]], nbits: int) -> list[tuple[float, int]]:
    """Complement every bit of every value in a (time, value) sequence.

    Many driven inputs feed behavioral inverters used to estimate input
    capacitance, so the value actually reaching the DUT is the complement
    of what's generated here -- this lets the DUT-side value start at 0 as
    needed ("Invert Values" in CoverageDialog).
    """
    mask = (1 << nbits) - 1 if nbits > 0 else 0
    return [(t, v ^ mask) for t, v in values]


def port_segments(
    values: list[tuple[float, int]], driven_ports: list[str], finish_pu: float
) -> dict[str, list[Segment]]:
    """Split a (time, value) integer sequence into one 1-bit Segment list
    per driven port. Bit k is the port's position in driven_ports (bit 0 =
    first port in declared order)."""
    result: dict[str, list[Segment]] = {}
    init_val = values[0][1] if values else 0
    for k, port in enumerate(driven_ports):
        toggles: list[float] = []
        prev_bit = (init_val >> k) & 1
        for t, val in values[1:]:
            bit = (val >> k) & 1
            if bit != prev_bit:
                toggles.append(t)
                prev_bit = bit
        result[port] = transitions_to_segments(
            toggles, finish_pu, init_val=(init_val >> k) & 1
        )
    return result


# ══════════════════════════════════════════════════════════════════════════
# Segments -> stimulus formats
# ══════════════════════════════════════════════════════════════════════════

COVERAGE_EDGE_PS = 1.0   # finite stimulus edge (see segments_to_pwl_points)


def spice_source_vals(
    segments_by_port: dict[str, list[Segment]], vdd_token: str, period_ps: float
) -> dict[str, dict]:
    """Convert per-port Segment lists to the {'type': 'PWL', 'points': [...]}
    spec shape SourcesDialog/gen_source_lines already consume. Edges are
    COVERAGE_EDGE_PS long, not vertical: a 720-period all-pairs run of
    TST_NA_BCD failed to converge on a vertical step."""
    from lib.pwl_wave_editor import segments_to_pwl_points
    return {
        port: {'type': 'PWL',
               'points': segments_to_pwl_points(segs, vdd_token, period_ps, tr_ps=COVERAGE_EDGE_PS)}
        for port, segs in segments_by_port.items()
    }


def merged_timespcs(segments_by_port: dict[str, list[Segment]]) -> list[dict]:
    """Merge per-port Segment lists into the TimeSpcs schema used by the
    verilogParse/Swift specs YAML: [{tm: <expr>, vls: [[port, val], ...]}].
    Every port's Segment list starts at t=0 (transitions_to_segments'
    convention), so the t=0 entry captures every port's initial value."""
    all_starts = sorted({seg.start for segs in segments_by_port.values() for seg in segs})
    entries = []
    for t in all_starts:
        vls = []
        for port, segs in segments_by_port.items():
            seg = next((s for s in segs if s.start == t), None)
            if seg is not None:
                vls.append([port, seg.value])
        if vls:
            entries.append({'tm': fmt_tm_expr(t), 'vls': vls})
    return entries


_BIT_NAME = re.compile(r'^(\w+)\[(\d+)\]$')


def combine_bus_bits(entries: list[dict]) -> list[dict]:
    """Rewrite per-bit stimulus (['AN[1]', 1], ['AN[0]', 0]) as one whole-bus
    value per bus (['AN', 2]). Swift's spec reader only takes whole-bus
    values, and gen_verilog_tb.py matches stimulus names against port names;
    iVerilog (makeTB.py) takes either. Entries must start with every bit's
    initial value (merged_timespcs' t=0 entry does)."""
    state: dict[str, dict[int, int]] = {}
    out = []
    for e in entries:
        vls, touched = [], []
        for name, val in e['vls']:
            m = _BIT_NAME.match(str(name))
            if not m:
                vls.append([name, val])
                continue
            bus = m.group(1)
            state.setdefault(bus, {})[int(m.group(2))] = int(val)
            if bus not in touched:
                touched.append(bus)
        for bus in touched:
            vls.append([bus, sum(v << i for i, v in state[bus].items())])
        out.append({'tm': e['tm'], 'vls': vls})
    return out


def merge_kept_timespcs(existing: list | None, new: list[dict], driven: set[str],
                        period_ps: float) -> list[dict]:
    """Coverage's TimeSpcs entries plus every existing entry for a port it
    does not drive (INIT, a reset, ...), in time order; entries at the same
    time are combined. Without this, writing Coverage stimulus dropped e.g.
    TST_CNTRM8's INIT pulse, leaving INIT x/z for the whole iVerilog run."""
    consts = {'PER': period_ps}

    def when(tm) -> float:
        try:
            return expr_to_abs_time(tm, consts)
        except (ValueError, TypeError):
            return float('inf')

    by_time: dict[float, dict] = {}
    for e in existing or []:
        if not isinstance(e, dict):
            continue
        vls = [list(v) for v in e.get('vls') or []
               if isinstance(v, (list, tuple)) and v and str(v[0]) not in driven]
        if vls:
            by_time.setdefault(when(e.get('tm')), {'tm': e.get('tm'), 'vls': []})['vls'] += vls
    for e in new:
        by_time.setdefault(when(e['tm']), {'tm': e['tm'], 'vls': []})['vls'] += e['vls']
    return [by_time[t] for t in sorted(by_time)]


def write_verilog_specs(
    specs_path: Path, module_name: str,
    segments_by_port: dict[str, list[Segment]],
    period_ps: float, finish_pu: float,
) -> None:
    """Write Coverage-generated stimulus into an existing (or new) specs
    YAML file, preserving any other sections (Clock, SaveNds, ...) already
    present, and the stimulus of every port Coverage does not drive."""
    from lib.glbls import wrt_yml
    data = rd_yml(str(specs_path)) if specs_path.exists() else {}
    if not isinstance(data, dict):
        data = {}
    # Constants may be a {name: value} mapping (gen_verilog_tb.py's own form)
    # or a [[name, value], ...] list (wave_edit); keep whichever form is there,
    # and use the mapping for a new file.
    consts = data.get('Constants')
    # Swift's spec reader takes integer constants only (PER: 100, not 100.0);
    # round first, as 1/FCLK in ps can come out as 250.00000000000003.
    period_ps = round(float(period_ps), 6)
    if period_ps.is_integer():
        period_ps = int(period_ps)
    if isinstance(consts, list):
        const_map = {
            str(item[0]): item[1] for item in consts
            if isinstance(item, (list, tuple)) and len(item) == 2
        }
        const_map['PER'] = period_ps
        data['Constants'] = [[k, v] for k, v in const_map.items()]
    else:
        data['Constants'] = {**(consts or {}), 'PER': period_ps}
    data['FinishTime'] = fmt_tm_expr(finish_pu)
    # A bus is written as whole-bus values; stimulus kept from an older file
    # for a driven bus (whole or per bit) is replaced, not mixed in.
    driven = set(segments_by_port)
    driven |= {m.group(1) for p in segments_by_port if (m := _BIT_NAME.match(p))}
    data['TimeSpcs'] = merge_kept_timespcs(
        data.get('TimeSpcs'), combine_bus_bits(merged_timespcs(segments_by_port)),
        driven, period_ps)
    data.setdefault('module', module_name)
    data['generated'] = True
    wrt_yml(str(specs_path), data)
