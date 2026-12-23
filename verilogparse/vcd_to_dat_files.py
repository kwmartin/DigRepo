"""vcd_to_dat_files.py — Convert iVerilog VCD output to the dat_files.yml +
per-signal .dat format that wave_view.py's own load_waveforms.load_dat_files()
already reads.

Usage (library):
    from vcd_to_dat_files import convert
    convert(vcd_path, specs_path, out_dir)

Usage (CLI):
    vy vcd_to_dat_files.py <vcd_path> <specs_path> <out_dir>

Scalar (1-bit) signals are written as a bare transition-time list (one float
per line); bus (multi-bit) signals are written as explicit "<time> <value>"
pairs, with an 'nbits' key added to their dat_files.yml digital entry so
load_waveforms.load_dat_files() knows to parse them as value points rather
than 0/1 toggles.

X and Z (designer, 2026-11-14; ~/.claude/plans/vectorized-marinating-snail.md part 6):
they are kept, not skipped, so the viewer draws them (X red, Z yellow) instead of
holding the last 0/1 value. A scalar with any x/z is written as "<time> <value>"
pairs (0/1/x/z) with `values: true` in its dat_files.yml entry; a bus value with
x/z bits is written as its bit string, MSB first, nbits long (`000z`). Signals
with only 0/1 values are written exactly as before, and a signal that is never
0/1 is written too (all x/z) instead of being dropped.
"""

import json
import os
import re
import sys
from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent
_LIB_DIR    = str(_SCRIPT_DIR / 'lib') + '/'
if _LIB_DIR not in sys.path:
    sys.path.insert(0, _LIB_DIR)

import glbls
from glbls import rd_yml, wrt_yml
from vcd.reader import tokenize, TokenKind

_UNIT_TO_S = {
    's': 1.0, 'ms': 1e-3, 'us': 1e-6, 'ns': 1e-9, 'ps': 1e-12, 'fs': 1e-15,
}


def _build_constants_map(constants) -> dict[str, float]:
    out: dict[str, float] = {}
    if isinstance(constants, dict):
        items = constants.items()
    elif isinstance(constants, list):
        items = [(item[0], item[1]) for item in constants
                 if isinstance(item, (list, tuple)) and len(item) == 2]
    else:
        items = []
    for k, v in items:
        try:
            out[str(k)] = float(v)
        except (TypeError, ValueError):
            pass
    return out


def _expr_to_abs(value, constants: dict[str, float]) -> float:
    """Resolve a specs-YAML time expression (e.g. '64*PER') to a plain number."""
    if isinstance(value, (int, float)):
        return float(value)
    s = str(value).strip()
    if s in constants:
        return float(constants[s])
    try:
        return float(s)
    except ValueError:
        pass
    m = re.fullmatch(r'([+-]?\d+(\.\d+)?)\s*\*\s*([A-Za-z_]\w*)', s)
    if m and m.group(3) in constants:
        return float(m.group(1)) * constants[m.group(3)]
    raise ValueError(f'unsupported expression {value!r}')


def _is_real(val) -> bool:
    """A plain 0/1 (scalar) or integer (bus) value, not x/z."""
    return isinstance(val, int)


def _vector_bits(value: str, size: int) -> str:
    """A VCD vector value holding x/z, as an nbits-long lower-case bit string.
    VCD left-extends with x or z when the leftmost character is x or z, else with 0."""
    s = value.lower()
    if len(s) >= size:
        return s[-size:]
    fill = s[0] if s[0] in 'xz' else '0'
    return fill * (size - len(s)) + s


def _parse_vcd_signals(vcd_path: str, ids: dict | None = None):
    """Return (timescale_seconds, {full_name: [(tick, value), ...]},
    {full_name: nbits}, {full_name: tick_went_unknown}, {full_name: [msb, lsb]}) for every signal in
    the VCD, keyed by its full dotted scope path.

    Values are ints, or for x/z: 'x'/'z' (scalar) or a bit string (_vector_bits).
    The fourth dict tracks signals currently sitting in an unrecovered x/z
    state: a name enters it the moment a change event for it can't be parsed
    as a plain int, and leaves it the moment a later valid 0/1 change arrives.
    Whatever remains in it once the file is fully parsed is, by construction,
    still x/z as of the last VCD event -- including names that never had a
    single valid value at all.

    ids: if given, filled with {VCD id code: [full names]}: names sharing an id are one
    signal recorded under several names (a port and the net it connects to).
    """
    scope_stack: list[str] = []
    id_to_names: dict[str, list[str]] = {}
    changes: dict[str, list[tuple[int, int]]] = {}
    sizes: dict[str, int] = {}
    ranges: dict[str, list[int]] = {}      # declared [msb, lsb] of a bus (O [23:0])
    stuck_since: dict[str, int] = {}
    current_time = 0
    ts_seconds = 1e-12

    with open(vcd_path, 'rb') as f:
        for tok in tokenize(f):
            kind = tok.kind

            if kind == TokenKind.TIMESCALE:
                ts = tok.timescale
                unit_str = ts.unit.value if hasattr(ts.unit, 'value') else str(ts.unit)
                ts_seconds = float(ts.magnitude.value) * _UNIT_TO_S.get(unit_str, 1e-12)

            elif kind == TokenKind.SCOPE:
                scope_stack.append(tok.scope.ident)

            elif kind == TokenKind.UPSCOPE:
                if scope_stack:
                    scope_stack.pop()

            elif kind == TokenKind.VAR:
                var = tok.var
                full_name = '.'.join(list(scope_stack) + [var.reference])
                id_to_names.setdefault(var.id_code, []).append(full_name)
                changes.setdefault(full_name, [])
                sizes[full_name] = var.size
                if isinstance(var.bit_index, tuple):
                    ranges[full_name] = [int(var.bit_index[0]), int(var.bit_index[1])]

            elif kind == TokenKind.CHANGE_TIME:
                current_time = tok.time_change

            elif kind == TokenKind.CHANGE_SCALAR:
                sc = tok.scalar_change
                names = id_to_names.get(sc.id_code)
                if not names:
                    continue
                try:
                    val = int(sc.value)
                except (ValueError, TypeError):
                    val = str(sc.value).lower()[:1]          # 'x' or 'z', kept for the viewer
                    for name in names:
                        stuck_since.setdefault(name, current_time)
                        changes[name].append((current_time, val))
                    continue
                for name in names:
                    changes[name].append((current_time, val))
                    stuck_since.pop(name, None)

            elif kind == TokenKind.CHANGE_VECTOR:
                vc = tok.vector_change
                names = id_to_names.get(vc.id_code)
                if not names:
                    continue
                if not isinstance(vc.value, int):
                    for name in names:                        # contains x/z, kept for the viewer
                        stuck_since.setdefault(name, current_time)
                        changes[name].append(
                            (current_time, _vector_bits(str(vc.value), sizes.get(name, 1))))
                    continue
                for name in names:
                    changes[name].append((current_time, vc.value))
                    stuck_since.pop(name, None)

    if ids is not None:
        ids.update(id_to_names)
    return ts_seconds, changes, sizes, stuck_since, ranges


def _merge_bit_timelines(bit_changes: dict[int, list[tuple[int, int]]],
                          msb: int, lsb: int) -> list[tuple[int, int]]:
    """Combine per-bit (tick, 0/1) timelines into one (tick, combined_value)
    timeline, recomputing the combined value at every tick where any bit
    changes. Bit `b`'s value occupies bit position (b - lsb) of the result.
    """
    cur = {b: 0 for b in bit_changes}
    events: list[tuple[int, int, int]] = []
    for b, chgs in bit_changes.items():
        for tick, val in chgs:
            if _is_real(val):                       # x/z bits count as 0 here, as before
                events.append((tick, b, val))
    events.sort(key=lambda e: e[0])

    merged: list[tuple[int, int]] = []
    prev_combined = None
    i = 0
    while i < len(events):
        tick = events[i][0]
        while i < len(events) and events[i][0] == tick:
            _, b, val = events[i]
            cur[b] = val
            i += 1
        combined = 0
        for b in range(lsb, msb + 1):
            combined |= (cur.get(b, 0) & 1) << (b - lsb)
        if combined != prev_combined:
            merged.append((tick, combined))
            prev_combined = combined
    return merged


def _synthesize_dead_buses(candidate_names: set[str], changes: dict, sizes: dict):
    """xschem bit-blasts bus ports into individually-numbered per-bit wires
    (see the matching fix in verilogParse's parse_ast.py) that are declared
    alongside the bus net in the *same* module -- so the usual case is that a
    dead bus's real per-bit siblings live at its own scope. But a bus port
    can also have an outer testbench-level copy (wired straight through to
    the DUT's own port) that is itself dead while the *DUT's own* copy, one
    scope level deeper, is where the real per-bit siblings actually are.

    For each dead bus in `candidate_names`, try its own scope first, then
    fall back to a same-named counterpart one level deeper.

    Only reaches beyond a bus's own scope for buses that actually need it --
    unrelated circuits/signals are unaffected, so this doesn't widen which
    signals are shown in general.

    Returns ({name: [(tick, value), ...]}, {name: [source_bit_names]}) -- the
    second dict records which underlying per-bit signals each reconstructed
    bus's data actually came from, for stuck-signal reporting.
    """
    synthesized: dict[str, list[tuple[int, int]]] = {}
    sources: dict[str, list[str]] = {}
    # Indexes built on the first dead bus (a scan of every name per dead bus took minutes
    # once convert_all made every recorded signal a candidate; 2026-12-07):
    # by_last[(depth, last part)] -> scopes; bits[(scope, prefix)] -> {bit number: name}
    # for each one-bit name scope.prefix<digits> (every split of a trailing digit run).
    by_last: dict | None = None
    bits_ix: dict = {}
    for name in candidate_names:
        nbits = sizes.get(name, 1)
        if nbits <= 1 or any(_is_real(v) for _, v in changes.get(name, [])):
            continue  # scalar, or already has real (0/1) data of its own
        if by_last is None:
            by_last = {}
            for d in changes:
                sc_, _, last = d.rpartition('.')
                by_last.setdefault((d.count('.'), last), []).append(sc_)
                if sizes.get(d, 1) != 1:
                    continue
                m = re.search(r'\d+$', last)
                if not m:
                    continue
                for k in range(m.start(), len(last)):
                    bits_ix.setdefault((sc_, last[:k]), {})[int(last[k:])] = d
        scope, base = name.rsplit('.', 1)
        depth = name.count('.') + 1
        candidate_scopes = [scope] + by_last.get((depth, base), [])
        for scope2 in candidate_scopes:
            bit_names: dict[int, str] = bits_ix.get((scope2, base), {})
            if len(bit_names) != nbits:
                continue  # doesn't look like a clean one-bit-per-signal bus
            bits = {b: changes[d] for b, d in bit_names.items()}
            merged = _merge_bit_timelines(bits, max(bits), min(bits))
            if merged:
                synthesized[name] = merged
                sources[name] = list(bit_names.values())
                break
    return synthesized, sources


def _report_stuck_signals(candidates: set[str], synthesized: dict,
                           synth_sources: dict, stuck_since: dict,
                           finish_s: float, ts_seconds: float) -> list[str]:
    """Print -- and return -- a clear warning for any displayed signal that
    is permanently unconnected/undriven, or that goes to x/z partway through
    the run and never recovers. These are drawn in the viewer as X (red) / Z
    (yellow) since 2026-11-14 (see module docstring); this list is the summary. The returned
    lines let a caller (e.g. run_sim_ui.py) surface this somewhere more
    visible than stderr, in addition to the print here for CLI/log use."""
    lines = []
    for name in sorted(candidates):
        lines += _stuck_lines(name, synthesized, synth_sources, stuck_since,
                              finish_s, ts_seconds)

    if lines:
        print('[vcd_to_dat_files] STUCK/UNCONNECTED SIGNALS:', file=sys.stderr)
        for ln in lines:
            print(ln, file=sys.stderr)

    return lines


def _stuck_lines(name: str, synthesized: dict, synth_sources: dict, stuck_since: dict,
                 finish_s: float, ts_seconds: float) -> list[str]:
    """_report_stuck_signals' lines for one signal (none when it is fine)."""
    lines = []
    if name in synthesized:
        lines.append(
            f'  {name}: top-level port itself never driven directly; '
            f'value reconstructed from {", ".join(sorted(synth_sources[name]))}'
        )
        check_names = synth_sources[name]
    else:
        check_names = [name]

    stuck = {n: stuck_since[n] for n in check_names if n in stuck_since}
    if stuck:
        earliest = min(stuck.values())
        n_stuck, n_total = len(stuck), len(check_names)
        if earliest == 0 and n_stuck == n_total:
            lines.append(
                f'  {name}: never resolved -- permanently unconnected/'
                f'undriven (x/z for the whole run)'
            )
        else:
            bits_note = f' ({n_stuck}/{n_total} bits)' if n_total > 1 else ''
            lines.append(
                f'  {name}: went unknown (x/z) at {earliest * ts_seconds:.3e}s '
                f'and never recovered{bits_note} (run ends at {finish_s:.3e}s)'
            )
    return lines


# 2-d buses (designer, 2026-11-19): the VCD has C[15:0][23:0] only as C [383:0]; parse_verilog
# records each module's 2-d buses in packed_2d.yml, and the dat_files.yml entry gets their shape
# (`dims: [[15, 0], [23, 0]]`) so the viewer can show one row per C[k].
_MOD_DIR = Path(glbls.mod_modules)
_PACKED_2D_FILE = Path(glbls.ast_modules) / 'packed_2d.yml'


def _instances_of(module: str, cache: dict) -> dict:
    """{instance name: module} of a module, from its .mod file ({} if there is none)."""
    if module not in cache:
        insts = {}
        f = _MOD_DIR / f'{module}.mod'
        if f.exists():
            for blk in (rd_yml(str(f)) or {}).get('behav_blcks') or []:
                if isinstance(blk, dict) and blk.get('module') and blk.get('name'):
                    insts[blk['name']] = blk['module']
        cache[module] = insts
    return cache[module]


def _scope_module(scopes: list[str], cache: dict) -> str | None:
    """The module of a VCD scope path (TB_X, X, INST, ...): each scope is an instance of the
    module above it (from that module's .mod). The test bench has no .mod of its own as a rule;
    then its DUT instance is named after its module (TB_X.X)."""
    mod = None
    for sc in scopes:
        nxt = _instances_of(mod, cache).get(sc) if mod else None
        if nxt is None and (_MOD_DIR / f'{sc}.mod').exists() and (mod is None or not cache.get(mod)):
            nxt = sc                     # the test bench itself, or a DUT its TB .mod does not list
        if nxt is None and mod is not None:
            return None
        mod = nxt
    return mod


def signal_dims(name: str, nbits: int, packed: dict, cache: dict) -> list | None:
    """[[l1, r1], [l2, r2]] for a 2-d bus signal (full VCD name), else None. The shape must
    account for exactly nbits bits."""
    parts = name.split('.')
    if len(parts) < 2 or nbits < 2:
        return None
    mod = _scope_module(parts[:-1], cache)
    dims = (packed.get(mod) or {}).get(parts[-1]) if mod else None
    if not dims:
        return None
    (l1, r1), (l2, r2) = dims
    if (abs(l1 - r1) + 1) * (abs(l2 - r2) + 1) != nbits:
        print(f'[vcd_to_dat_files] {name}: packed_2d.yml shape {dims} is not {nbits} bits: shown flat')
        return None
    return [[l1, r1], [l2, r2]]


# Set by each convert() call: the selected signals that aren't in the VCD and so
# aren't shown. Empty when no selection was given.
MISSING_SELECTED: list[str] = []


def _wants_analog(name: str, buses: list[str]) -> bool:
    base = re.sub(r'\[.*$', '', name.split('.')[-1])
    return base in buses


SAMPLE_BEFORE_EDGE = 0.05   # bus curves: sampled at the active clock edge - 0.05*PER (designer 2026-11-20)


def clock_sample_times(specs: dict, constants: dict[str, float], finish_s: float) -> dict | None:
    """When a bus drawn as a curve is sampled: just before each active edge of the main clock
    (the first Clock entry of the specs), at edge - SAMPLE_BEFORE_EDGE*PER, i.e. 0.95 of the way
    through each period, when the logic has settled (designer, 2026-11-20). The clock's
    activeEdge is 'rise' (default) or 'fall'. The test bench clock (makeTB clkTmplt) starts at
    initVal and toggles every PER/2 after delay. Returns {clock, edge, before, times_s} or None."""
    clocks = [c for c in (specs.get('Clock') or []) if isinstance(c, dict)]
    if not clocks:
        return None
    clk = clocks[0]
    per = _expr_to_abs(clk.get('per', 'PER'), constants) * 1e-12
    delay = _expr_to_abs(clk.get('delay', 0), constants) * 1e-12
    edge = str(clk.get('activeEdge', 'rise')).lower()
    init = int(clk.get('initVal', 0)) & 1
    # the first toggle (delay + PER/2) goes to !initVal: a rise when initVal is 0
    first = delay + per / 2 if (edge == 'rise') == (init == 0) else delay + per
    times, t = [], first
    while t <= finish_s + 1e-15:
        ts = t - SAMPLE_BEFORE_EDGE * per
        if ts >= 0:
            times.append(ts)
        t += per
    return {'clock': str(clk.get('clkNm')), 'edge': edge, 'before': SAMPLE_BEFORE_EDGE,
            'times_s': times}


def sample_bus(values_s: list, times_s: list) -> list:
    """The bus's value (int, or a str holding x/z) at each of times_s; values_s: (t, value)."""
    out, i, cur = [], 0, None
    for t in times_s:
        while i < len(values_s) and values_s[i][0] <= t:
            cur = values_s[i][1]
            i += 1
        out.append(cur)
    return out


def curve_samples(samples: list, times_s: list, nbits: int, step_s: float, finish_s: float,
                  signed: bool = True) -> list:
    """A staircase on a uniform step_s grid (what AnalogDataPipeline draws): each sample held
    from its time until the next one; 0 before the first sample and for x/z values."""
    half, full = 1 << (nbits - 1), 1 << nbits
    n = max(1, int(finish_s / step_s) + 1)
    out, j, cur = [], 0, 0
    for k in range(n):
        tk = k * step_s
        while j < len(times_s) and times_s[j] <= tk + 1e-15:
            v = samples[j]
            cur = v if isinstance(v, int) else 0
            if signed and cur >= half:
                cur -= full
            j += 1
        out.append(cur)
    return out


def _write_analog_bus(out_dir: Path, name: str, fname: str, nbits: int, values_s: list,
                      per_s: float, finish_s: float, sampling: dict | None,
                      points_per_period: int = 20) -> dict:
    """analog/<fname>_a.dat: the bus's signed (two's complement) value sampled just before each
    active clock edge (sampling, clock_sample_times), drawn as a staircase on a
    PER/points_per_period grid up to finish_s, as AnalogDataPipeline reads it (time_step header).
    Without a clock, every change is drawn. x/z values are drawn as 0.
    Returns its dat_files.yml analog signal entry."""
    step = per_s / points_per_period
    if sampling:
        times = sampling['times_s']
        out = curve_samples(sample_bus(values_s, times), times, nbits, step, finish_s)
        when = f", before {sampling['clock']} {sampling['edge']}"
    else:
        times = [t for t, _ in values_s]
        out = curve_samples([v for _, v in values_s], times, nbits, step, finish_s)
        when = ''
    adir = out_dir / 'analog'
    adir.mkdir(exist_ok=True)
    with open(adir / f'{fname}_a.dat', 'w') as fh:
        fh.write(f'time_step: {step * 1e12:.6g} ps\n')
        fh.write('\n'.join(str(v) for v in out) + '\n')
    return {'label': f'{name} (signed{when})', 'file': f'{fname}_a'}


def _write_dat(digital_dir: Path, fname: str, chgs: list, nbits: int,
               ts_seconds: float) -> tuple[dict, list | None]:
    """Write digital/<fname>.dat for one signal's time-sorted (tick, value) changes. Returns its
    dat_files.yml fields other than label/file ({'nbits'}, {'values': True} or {'init'}) and,
    for a bus, its deduped (time_s, value) list (for _write_analog_bus)."""
    if nbits > 1:
        # Bus: record the actual value at each change, deduped, so the
        # viewer can render it as a bus (not toggle-inferred like a
        # scalar). The first recorded value doubles as the initial value.
        values_s: list[tuple[float, int]] = []
        prev_val = None
        for tick, val in chgs:
            if val != prev_val:
                values_s.append((tick * ts_seconds, val))
                prev_val = val
        with open(digital_dir / f'{fname}.dat', 'w') as fh:
            for t, v in values_s:
                fh.write(f'{t:.9e} {v}\n')
        return {'nbits': nbits}, values_s
    if not all(_is_real(v) for _, v in chgs):
        # Scalar with x/z: explicit "<time> <value>" pairs (0/1/x/z).
        pts: list[tuple[float, object]] = []
        prev_val = None
        for tick, val in chgs:
            if val != prev_val:
                pts.append((tick * ts_seconds, val))
                prev_val = val
        with open(digital_dir / f'{fname}.dat', 'w') as fh:
            for t, v in pts:
                fh.write(f'{t:.9e} {v}\n')
        return {'values': True}, None
    init_val = chgs[0][1]
    transitions_s: list[float] = []
    prev_val = init_val
    for tick, val in chgs:
        if val != prev_val:
            transitions_s.append(tick * ts_seconds)
            prev_val = val
    with open(digital_dir / f'{fname}.dat', 'w') as fh:
        for t in transitions_s:
            fh.write(f'{t:.9e}\n')
    return {'init': init_val}, None


def convert(vcd_path: str, specs_path: str, out_dir: str,
            selected_signals: list[str] | None = None) -> tuple[Path, list[str]]:
    """Convert a VCD file into <out_dir>/dat_files.yml + digital/*.dat.

    selected_signals: if given (non-empty), extract exactly these full VCD
    signal paths (any scope depth) instead of the default top-level-only
    heuristic -- e.g. from run_sim_ui.py's Verilog-hierarchy node picker.
    Signals not found in the VCD are silently skipped.

    Returns (dat_files.yml path, stuck_signal_report_lines) -- the second
    element is whatever _report_stuck_signals() found (possibly empty), for
    a caller to surface somewhere more visible than the stderr print.
    """
    out_dir_p   = Path(out_dir)
    digital_dir = out_dir_p / 'digital'
    digital_dir.mkdir(parents=True, exist_ok=True)

    MISSING_SELECTED.clear()
    specs     = rd_yml(specs_path) or {}
    # Buses also drawn as an analog curve of their signed value (specs AnalogBuses, e.g. [SIG];
    # designer, 2026-11-20): matched on the name's last part, without its bit range
    analog_buses = [str(b) for b in specs.get('AnalogBuses') or []]
    analog_entries: list[dict] = []
    constants = _build_constants_map(specs.get('Constants'))
    per_ps    = constants.get('PER', 1000.0)
    per_s     = per_ps * 1e-12  # specs PER is in ps (testbench `timescale 1ps/1fs`)

    finish_expr = specs.get('FinishTime', '64*PER')
    try:
        finish_s = _expr_to_abs(finish_expr, constants) * 1e-12
    except ValueError:
        finish_s = per_s * 64

    sampling = clock_sample_times(specs, constants, finish_s)
    ts_seconds, changes, sizes, stuck_since, ranges = _parse_vcd_signals(vcd_path)

    if selected_signals:
        # Explicit selection (e.g. from run_sim_ui.py's Verilog-hierarchy
        # node picker) -- any scope depth, exactly what was asked for.
        # Preserve the caller's order (top-down hierarchy order from the
        # Node table) instead of an alphabetical resort -- otherwise every
        # Display click reshuffles the whole viewer by dotted-name string
        # order, which has no relation to hierarchy depth and made newly
        # checked lower-level nodes appear to jump to arbitrary rows.
        # C[3], C[0] of a 2-d bus C (run_sim_ui's Nodes drop-down, 2026-11-19): C is
        # recorded whole, so it is extracted once and `shown` names the elements to show.
        shown: dict[str, list[int]] = {}
        names = []
        for name in selected_signals:
            m = re.fullmatch(r'(.+)\[(\d+)\]', name)
            if name not in changes and m and m.group(1) in changes:
                shown.setdefault(m.group(1), []).append(int(m.group(2)))
                name = m.group(1)
            names.append(name)
        ordered_names = list(dict.fromkeys(name for name in names if name in changes))
        # Selected names the VCD doesn't record (e.g. a VCD older than the
        # netlist that added them); the caller lists them (designer, 2026-11-22).
        MISSING_SELECTED[:] = list(dict.fromkeys(n for n in names if n not in changes))
    else:
        # Testbenches dump every internal node in every submodule recursively;
        # restrict to the TB's own top-level scope (its ports) to avoid flooding
        # the viewer with hundreds of internal nodes. Deeper probing requires
        # an explicit selected_signals list (see above) -- except for
        # reconstructing a dead top-level bus port's value from its per-bit
        # siblings one level deeper (see _synthesize_dead_buses).
        ordered_names = sorted(name for name in changes if name.count('.') == 1)
        shown = {}

    candidates = set(ordered_names)
    # Each AnalogBuses name draws one curve: its highest-level match only, so a
    # selected MULT.O doesn't add a second O curve beside the top-level O
    # (designer, 2026-11-22).
    analog_names: set[str] = set()
    for bus in analog_buses:
        hits = [nm for nm in ordered_names if _wants_analog(nm, [bus])]
        if hits:
            top = min(nm.count('.') for nm in hits)
            analog_names.update(nm for nm in hits if nm.count('.') == top)
    synthesized, synth_sources = _synthesize_dead_buses(candidates, changes, sizes)
    stuck_report = _report_stuck_signals(candidates, synthesized, synth_sources,
                                          stuck_since, finish_s, ts_seconds)

    digital_entries = []
    used_fnames: set[str] = set()
    packed = (rd_yml(str(_PACKED_2D_FILE)) or {}) if _PACKED_2D_FILE.exists() else {}
    mod_cache: dict = {}
    for name in ordered_names:
        chgs = synthesized.get(name) or changes.get(name)
        if not chgs:
            continue
        chgs = sorted(chgs, key=lambda tc: tc[0])
        fname = re.sub(r'\W+', '_', name).strip('_').lower()
        # X.SA and X.SA_ (or A[1] and A_1) give the same name: number the later one,
        # else its file overwrites the first one's (seen 2026-11-14, KM_MX_16X1C's SA/SA_).
        base, k = fname, 2
        while fname in used_fnames:
            fname, k = f'{base}__{k}', k + 1
        used_fnames.add(fname)
        nbits = sizes.get(name, 1)
        fields, values_s = _write_dat(digital_dir, fname, chgs, nbits, ts_seconds)
        entry = {'label': name, 'file': fname, **fields}
        if nbits > 1:
            if name in analog_names:
                analog_entries.append(_write_analog_bus(out_dir_p, name, fname, nbits, values_s,
                                                        per_s, finish_s, sampling))
            if name in ranges and abs(ranges[name][0] - ranges[name][1]) + 1 == nbits:
                entry['range'] = ranges[name]      # bit numbers of the viewer's Bits rows
            dims = signal_dims(name, nbits, packed, mod_cache)
            if dims:
                entry['dims'] = dims
                if name in shown:
                    entry['shown'] = shown[name]
        digital_entries.append(entry)

    dat_yml = {
        'period_s': per_s,
        'finish_s': finish_s,
        'digital':  digital_entries,
        'analog':   [{'signals': [e]} for e in analog_entries],
    }
    if sampling:            # the viewer's right-click "Show as analog curve" samples the same way
        dat_yml['sampling'] = sampling
    dat_yml_path = out_dir_p / 'dat_files.yml'
    wrt_yml(str(dat_yml_path), dat_yml)
    return dat_yml_path, stuck_report


# ── Convert once, select many times (designer, 2026-12-07) ─────────────────────
# convert() reads the whole VCD for every selection: 117 s for TST_FILTER_3F's 341 MB dump,
# on every Display click. convert_all() reads it once after a run and writes every recorded
# signal's .dat file plus catalog.json (since 2026-12-22 ensure(), only the displayed ones); select() then writes dat_files.yml for a selection
# from the catalog alone, in well under a second.

CATALOG_FILE = 'catalog.json'
_CATALOG_VERSION = 2     # 2 (2026-12-14): specs values hash, netlist fingerprint


def _mtime_ns(path) -> int:
    try:
        return Path(path).stat().st_mtime_ns
    except OSError:
        return 0


def specs_values_hash(specs_path) -> str | None:
    """SHA-256 of the specs file's values (parsed, keys sorted), so a re-save that changes only
    the YAML layout (designer 2026-12-14: `- [VDD, 1]` against `- - VDD / - 1`) keeps the hash."""
    import hashlib
    try:
        data = rd_yml(str(specs_path))
    except Exception:
        return None
    return hashlib.sha256(json.dumps(data, sort_keys=True, default=str).encode()).hexdigest()


_SCH_PATH_RE = re.compile(r'^//\s*sch_path:\s*(\S+)', re.M)
_XSCHEMRC = Path('~/.xschem/xschemrc').expanduser()


def netlist_fingerprint(top_sch) -> tuple[str, dict] | None:
    """Netlist <top_sch> with xschem (Verilog, as SimLib lib/verilog_flow.gen_verilog_netlist does)
    into a temporary directory and return (SHA-256 of the netlist without its // comment lines and
    blank lines, {schematic: mtime_ns} for every schematic its `// sch_path:` lines name), or None
    when xschem writes no netlist. A schematic edit that changes no connectivity (moving a wire or
    a label) keeps the hash (designer 2026-12-14). About 0.1 s for TST_INCA."""
    import hashlib, subprocess, tempfile
    top_sch = Path(top_sch)
    if not top_sch.exists():
        return None
    with tempfile.TemporaryDirectory(prefix='netlist_fp_') as tmp:
        try:
            subprocess.run(['xschem', '--rcfile', str(_XSCHEMRC),
                            '--tcl', f'set netlist_type verilog; set netlist_dir {tmp}',
                            '-b', '-x', '-q', '-n', str(top_sch)],
                           capture_output=True, text=True, timeout=60)
        except (OSError, subprocess.TimeoutExpired):
            return None
        out = Path(tmp) / (top_sch.stem + '.v')
        if not out.exists():
            return None
        text = out.read_text(errors='replace')
    body = '\n'.join(ln.rstrip() for ln in text.splitlines()
                     if ln.strip() and not ln.lstrip().startswith('//'))
    schs = dict.fromkeys([str(top_sch)] + _SCH_PATH_RE.findall(text))
    return (hashlib.sha256(body.encode()).hexdigest(),
            {s: _mtime_ns(s) for s in schs})


def _bench_top_sch(specs_path) -> Path | None:
    """The top schematic of the bench whose specs these are: the first `// sch_path:` line of
    <bench>/verilog/<module>.v, <bench> being the folder holding VerilogSpecs/."""
    sp = Path(specs_path)
    try:
        module = (rd_yml(str(sp)) or {}).get('module') or sp.stem
        head = (sp.parent.parent / 'verilog' / f'{module}.v').open(errors='replace').read(4096)
    except Exception:
        return None
    m = _SCH_PATH_RE.search(head)
    return Path(m.group(1)) if m else None


def _catalog_stamp(vcd_path: str, specs_path: str, netlist: bool = True) -> dict:
    """What a catalog was made from: the VCD (size, time), the specs (time and values hash;
    period, finish time, AnalogBuses), packed_2d.yml (time; 2-d bus shapes) and, with netlist,
    the bench's netlist fingerprint (netlist_fingerprint; None when no schematic is known), which
    wave_view.stale_data_reason compares to tell whether the schematics changed since."""
    stamp = {'version': _CATALOG_VERSION,
             'vcd': [str(vcd_path), Path(vcd_path).stat().st_size, _mtime_ns(vcd_path)],
             'specs': [str(specs_path), _mtime_ns(specs_path), specs_values_hash(specs_path)],
             'packed_2d': _mtime_ns(_PACKED_2D_FILE)}
    if netlist:
        top = _bench_top_sch(specs_path)
        fp = netlist_fingerprint(top) if top else None
        stamp['netlist'] = ({'top': str(top), 'hash': fp[0], 'schematics': fp[1]} if fp else None)
    return stamp


def _fresh_key(stamp: dict) -> tuple:
    """The parts of a stamp the catalog's content depends on: not the specs' time (a layout-only
    re-save) and not the netlist (the VCD already records what was simulated)."""
    specs = stamp.get('specs') or [None, None, None]
    return (stamp.get('version'), stamp.get('vcd'), stamp.get('packed_2d'),
            specs[0], specs[2] if len(specs) > 2 else None)


def catalog_fresh(vcd_path: str, specs_path: str, out_dir: str) -> bool:
    """True when <out_dir>/catalog.json was made (ensure, convert_all) from this VCD and specs as
    they are now. Whether it holds the selection too: covers()."""
    cat = Path(out_dir) / CATALOG_FILE
    if not cat.exists():
        return False
    try:
        with open(cat) as fh:
            stamp = json.load(fh).get('stamp') or {}
        return _fresh_key(stamp) == _fresh_key(_catalog_stamp(vcd_path, specs_path, netlist=False))
    except (OSError, ValueError):
        return False


def convert_all(vcd_path: str, specs_path: str, out_dir: str) -> Path:
    """Read the VCD once and write digital/<f>.dat for every recorded signal (one file per
    VCD id: names sharing an id share it), analog/<f>_a.dat for every bus named in the specs'
    AnalogBuses, and <out_dir>/catalog.json listing them with each one's stuck-signal lines.
    Returns the catalog's path. Use select() afterwards. Since 2026-12-22 ensure() converts only
    the displayed signals; this is its fallback when vcd_filter is not built."""
    return _convert_into(vcd_path, vcd_path, specs_path, out_dir)


def _convert_into(src_vcd: str, vcd_path: str, specs_path: str, out_dir: str, asked: set[str] | None = None,
                  top: bool = False, old: dict | None = None, refilter=None) -> Path:
    """convert_all's work on src_vcd, a VCD made from vcd_path or vcd_path itself. asked: only these names (top: and
    the test bench's own) become catalog entries, added to old, the catalog made earlier from the same VCD (None: a new
    one). refilter(buses) gives a VCD that also holds the one-bit signals those valueless buses may be made of."""
    out_dir_p = Path(out_dir)
    digital_dir = out_dir_p / 'digital'
    digital_dir.mkdir(parents=True, exist_ok=True)
    specs = rd_yml(specs_path) or {}
    analog_buses = [str(b) for b in specs.get('AnalogBuses') or []]
    constants = _build_constants_map(specs.get('Constants'))
    per_s = constants.get('PER', 1000.0) * 1e-12
    try:
        finish_s = _expr_to_abs(specs.get('FinishTime', '64*PER'), constants) * 1e-12
    except ValueError:
        finish_s = per_s * 64
    sampling = clock_sample_times(specs, constants, finish_s)
    stamp = old['stamp'] if old else _catalog_stamp(vcd_path, specs_path)

    ids: dict[str, list[str]] = {}
    ts_seconds, changes, sizes, stuck_since, ranges = _parse_vcd_signals(src_vcd, ids)
    wanted = set(changes)
    if asked is not None:
        wanted = {n for n in changes if n in asked or (top and n.count('.') == 1)}
        dead = [n for n in wanted if sizes.get(n, 1) > 1 and not any(_is_real(v) for _, v in changes[n])]
        if dead and refilter is not None:
            ids.clear()
            ts_seconds, changes, sizes, stuck_since, ranges = _parse_vcd_signals(refilter(dead), ids)
    print(f'[vcd_to_dat_files] {len(wanted)} names to convert, {len(ids)} VCD ids read', flush=True)
    id_of = {n: i for i, names in ids.items() for n in names}
    synthesized, synth_sources = _synthesize_dead_buses(wanted, changes, sizes)

    packed = (rd_yml(str(_PACKED_2D_FILE)) or {}) if _PACKED_2D_FILE.exists() else {}
    mod_cache: dict = {}
    written: dict = {}            # id (or ('synth', name)) -> (fname, fields, values_s)
    analog_written: dict = {}     # same key -> analog file name
    signals: dict[str, dict] = dict(old['signals']) if old else {}
    analog: dict[str, dict] = dict(old['analog']) if old else {}
    stuck: dict[str, list[str]] = dict(old['stuck']) if old else {}
    used_fnames: set[str] = {e['file'] for e in signals.values()}
    for n_done, name in enumerate(sorted(wanted), 1):
        key = ('synth', name) if name in synthesized else id_of.get(name, ('name', name))
        nbits = sizes.get(name, 1)
        if key not in written:
            chgs = synthesized.get(name) or changes.get(name)
            if not chgs:
                continue
            chgs = sorted(chgs, key=lambda tc: tc[0])
            fname = re.sub(r'\W+', '_', name).strip('_').lower()
            base, k = fname, 2
            while fname in used_fnames:
                fname, k = f'{base}__{k}', k + 1
            used_fnames.add(fname)
            fields, values_s = _write_dat(digital_dir, fname, chgs, nbits, ts_seconds)
            written[key] = (fname, fields, values_s if _wants_analog(name, analog_buses)
                            else None)
        fname, fields, values_s = written[key]
        entry = {'label': name, 'file': fname, **fields}
        if nbits > 1:
            if name in ranges and abs(ranges[name][0] - ranges[name][1]) + 1 == nbits:
                entry['range'] = ranges[name]
            dims = signal_dims(name, nbits, packed, mod_cache)
            if dims:
                entry['dims'] = dims
            if _wants_analog(name, analog_buses):
                if key not in analog_written:
                    if values_s is None:    # id first written under a non-AnalogBuses name
                        chgs = sorted(synthesized.get(name) or changes[name], key=lambda tc: tc[0])
                        values_s = _write_dat(digital_dir, fname, chgs, nbits, ts_seconds)[1]
                    analog_written[key] = _write_analog_bus(out_dir_p, '', fname, nbits,
                                                            values_s, per_s, finish_s,
                                                            sampling)['file']
                when = (f", before {sampling['clock']} {sampling['edge']}" if sampling else '')
                analog[name] = {'label': f'{name} (signed{when})', 'file': analog_written[key]}
        signals[name] = entry
        lines = _stuck_lines(name, synthesized, synth_sources, stuck_since, finish_s, ts_seconds)
        if lines:
            stuck[name] = lines
        if n_done % 20000 == 0:
            print(f'[vcd_to_dat_files] {n_done}/{len(wanted)} names written', flush=True)

    catalog = {'stamp': stamp, 'period_s': per_s, 'finish_s': finish_s, 'sampling': sampling,
               'signals': signals, 'analog': analog, 'stuck': stuck}
    if asked is not None:         # without 'asked' a catalog holds every signal of the VCD
        catalog['asked'] = sorted(asked | set((old or {}).get('asked') or []))
        catalog['top'] = bool(top or (old or {}).get('top'))
    cat_path = out_dir_p / CATALOG_FILE
    tmp = cat_path.with_suffix('.tmp')
    with open(tmp, 'w') as fh:
        json.dump(catalog, fh)
    tmp.replace(cat_path)         # written last: a catalog that exists is complete
    return cat_path


# ── Convert only what is displayed (designer, 2026-12-22) ──────────────────────
# convert_all() holds every signal of the VCD in memory and writes a file for each. ensure() has the Rust program
# vcd_filter copy the displayed signals into a small VCD first and converts that; a signal displayed later is
# filtered out then and added to the catalog.
VCD_FILTER_BIN = os.environ.get('VCD_FILTER_BIN',
                                '/home/Dropbox/programming/Rust/TwosCmplt_Lib/target/release/vcd_filter')


def filter_built() -> bool:
    """Whether vcd_filter is there, so that ensure() need not convert the whole VCD."""
    return os.access(VCD_FILTER_BIN, os.X_OK)


def _asked_names(selected_signals) -> set[str]:
    """The names to look for in the VCD: each selected one, and for 'A[3]' also the bus A (as select())."""
    names = set()
    for n in map(str, selected_signals or []):
        names.add(n)
        m = re.fullmatch(r'(.+)\[(\d+)\]', n)
        if m:
            names.add(m.group(1))
    return names


def _not_covered(cat: dict, selected_signals) -> tuple[set[str], bool]:
    """(names, whether the test bench's own signals) of the selection that this catalog has not looked for yet."""
    if 'asked' not in cat:
        return set(), False
    return _asked_names(selected_signals) - set(cat['asked']), not selected_signals and not cat.get('top')


def covers(vcd_path: str, specs_path: str, out_dir: str, selected_signals: list[str] | None = None) -> bool:
    """True when select() can show the selection without reading the VCD."""
    if not catalog_fresh(vcd_path, specs_path, out_dir):
        return False
    with open(Path(out_dir) / CATALOG_FILE) as fh:
        return _not_covered(json.load(fh), selected_signals) == (set(), False)


def ensure(vcd_path: str, specs_path: str, out_dir: str, selected_signals: list[str] | None = None) -> None:
    """Convert what the selection needs and the catalog does not hold yet; use select() afterwards."""
    import subprocess, tempfile
    old = None
    names, top = _asked_names(selected_signals), not selected_signals
    if catalog_fresh(vcd_path, specs_path, out_dir):
        with open(Path(out_dir) / CATALOG_FILE) as fh:
            old = json.load(fh)
        names, top = _not_covered(old, selected_signals)
        if not names and not top:
            return
    if not filter_built():
        print(f'[vcd_to_dat_files] {VCD_FILTER_BIN} is not built (cargo build --release --bin vcd_filter, in '
              'TwosCmplt_Lib): converting every signal of the VCD instead, which is slow for a large one', flush=True)
        convert_all(vcd_path, specs_path, out_dir)
        return
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='filter_', dir=out_dir) as tmp:
        keep = Path(tmp) / 'keep'
        keep.write_text('\n'.join(sorted(names)) + '\n')

        def run(out: str, *opts) -> str:
            subprocess.run([VCD_FILTER_BIN, str(vcd_path), str(keep), f'{tmp}/{out}', *opts,
                            *(['--top'] if top else [])], check=True)
            return f'{tmp}/{out}'

        def refilter(buses: list[str]) -> str:
            sib = Path(tmp) / 'siblings'
            sib.write_text('\n'.join(buses) + '\n')
            return run('bits.vcd', '--siblings', str(sib))

        _convert_into(run('shown.vcd'), vcd_path, specs_path, out_dir, names, top, old, refilter)


def select(out_dir: str, selected_signals: list[str] | None = None) -> tuple[Path, list[str]]:
    """Write <out_dir>/dat_files.yml for selected_signals from catalog.json (convert_all),
    without reading the VCD. Same selection rules and result as convert(): (dat_files.yml
    path, stuck-signal lines); sets MISSING_SELECTED."""
    out_dir_p = Path(out_dir)
    with open(out_dir_p / CATALOG_FILE) as fh:
        cat = json.load(fh)
    signals, analog = cat['signals'], cat['analog']
    MISSING_SELECTED.clear()
    shown: dict[str, list[int]] = {}
    if selected_signals:
        names = []
        for name in selected_signals:
            m = re.fullmatch(r'(.+)\[(\d+)\]', name)
            if name not in signals and m and m.group(1) in signals:
                shown.setdefault(m.group(1), []).append(int(m.group(2)))
                name = m.group(1)
            names.append(name)
        ordered_names = list(dict.fromkeys(n for n in names if n in signals))
        MISSING_SELECTED[:] = list(dict.fromkeys(n for n in names if n not in signals))
    else:
        ordered_names = sorted(n for n in signals if n.count('.') == 1)

    # each AnalogBuses name draws one curve: its highest-level selected match only
    hits = [n for n in ordered_names if n in analog]
    analog_entries = []
    if hits:
        bases: dict[str, list[str]] = {}
        for n in hits:
            bases.setdefault(re.sub(r'\[.*$', '', n.split('.')[-1]), []).append(n)
        keep = set()
        for group in bases.values():
            top = min(n.count('.') for n in group)
            keep.update(n for n in group if n.count('.') == top)
        analog_entries = [analog[n] for n in ordered_names if n in keep]

    digital_entries = []
    for name in ordered_names:
        entry = dict(signals[name])
        if 'dims' in entry and name in shown:
            entry['shown'] = shown[name]
        digital_entries.append(entry)

    stuck_lines = [ln for n in sorted(ordered_names) for ln in cat['stuck'].get(n, [])]
    if stuck_lines:
        print('[vcd_to_dat_files] STUCK/UNCONNECTED SIGNALS:', file=sys.stderr)
        for ln in stuck_lines:
            print(ln, file=sys.stderr)

    dat_yml = {'period_s': cat['period_s'], 'finish_s': cat['finish_s'],
               'digital': digital_entries,
               'analog': [{'signals': [e]} for e in analog_entries]}
    if cat.get('sampling'):
        dat_yml['sampling'] = cat['sampling']
    dat_yml_path = out_dir_p / 'dat_files.yml'
    wrt_yml(str(dat_yml_path), dat_yml)
    return dat_yml_path, stuck_lines


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('vcd_path')
    ap.add_argument('specs_path')
    ap.add_argument('out_dir')
    args = ap.parse_args()
    result, _stuck = convert(args.vcd_path, args.specs_path, args.out_dir)
    print(f'[vcd_to_dat_files] Wrote {result}')
