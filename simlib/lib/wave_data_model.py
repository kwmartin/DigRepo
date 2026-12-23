"""Shared digital-waveform data model.

Used by verilogParse's wave_view.py/waveform_edit.py and Swift/TwosCmplt's
tools/wave_view.py/waveform_edit.py -- previously four independently-forked
copies of these same classes/helpers, unified here as part of the
cross-project waveform-widget consolidation (see the "Consolidate waveform
viewer/editor functionality" plan). DigitalWaveRow's constructor is the
union of all four prior shapes; every existing call site across the four
files already passes editable/nbits/fmt as keywords, so this is a
drop-in replacement with no call-site changes required.
"""

from __future__ import annotations

import math
import re
import string
from dataclasses import dataclass


@dataclass
class Segment:
    """One constant stretch of a digital wave. value is an int (0/1, or a bus value), or
    for X/Z from a Verilog dump (designer, 2026-11-14): 'x'/'z' for one bit, or a bit
    string, MSB first, for a bus ('000z'). Waves built from 0/1 toggles never hold a str."""
    start: float
    end: float
    value: int | str


def is_unknown(v) -> bool:
    """True when any bit of the value is X."""
    return isinstance(v, str) and 'x' in v


def is_highz(v) -> bool:
    """True when every bit of the value is Z."""
    return isinstance(v, str) and v != '' and set(v) == {'z'}


def fmt_4state(bits: str, fmt: str = 'hex') -> str:
    """Text for a bus value holding X/Z bits (MSB first), X and Z in upper case so they
    stand out from the 0x prefix (0xX, 0x1Z). hex: one digit per 4 bits, 'X' if any of its
    bits is X, 'Z' if all are Z, 'X' if it mixes Z with 0/1 (no value, as GTKWave shows
    it), else the hex digit. bin: the bits. dec/sdec: 'X' if any bit is X, else 'Z'."""
    if fmt == 'bin':
        return '0b' + bits.upper()
    if fmt in ('dec', 'sdec'):
        return 'X' if 'x' in bits else 'Z'
    pad = (-len(bits)) % 4
    padded = (bits[0] if bits and bits[0] in 'xz' else '0') * pad + bits
    digits = []
    for i in range(0, len(padded), 4):
        nib = padded[i:i + 4]
        if 'x' in nib:
            digits.append('X')
        elif set(nib) == {'z'}:
            digits.append('Z')
        elif 'z' in nib:
            digits.append('X')          # part Z, part 0/1: not a value
        else:
            digits.append(format(int(nib, 2), 'x'))
    return '0x' + ''.join(digits)


def snap01(t: float) -> float:
    return round(t * 10.0) / 10.0


def build_constants_map(constants_list) -> dict[str, float]:
    constants_map: dict[str, float] = {}
    for item in constants_list or []:
        if isinstance(item, (list, tuple)) and len(item) == 2:
            nm, val = item
            if isinstance(val, (int, float)):
                constants_map[str(nm)] = float(val)
    return constants_map


def expr_to_abs_time(value, constants: dict[str, float]) -> float:
    if isinstance(value, (int, float)):
        return float(value)
    s = str(value).strip()
    if s == "":
        raise ValueError("empty expression")
    if s in constants:
        return float(constants[s])
    if re.fullmatch(r"[+-]?\d+(\.\d+)?", s):
        return float(s)
    m = re.fullmatch(r"([+-]?\d+(\.\d+)?)\s*\*\s*([A-Za-z_]\w*)", s)
    if m:
        mult = float(m.group(1))
        name = m.group(3)
        if name not in constants:
            raise ValueError(f"unknown constant '{name}' in expression '{s}'")
        return mult * float(constants[name])
    raise ValueError(f"unsupported expression '{s}'")


def expr_to_period_units(value, constants: dict[str, float]) -> float:
    per_val = float(constants["PER"])
    abs_val = expr_to_abs_time(value, constants)
    return abs_val / per_val


def transitions_to_segments(
    transitions_pu: list[float], finish_tm: float, init_val: int = 0
) -> list[Segment]:
    times = [0.0] + sorted(transitions_pu) + [finish_tm]
    segs, val = [], init_val
    for i in range(len(times) - 1):
        s, e = times[i], times[i + 1]
        if e > s:
            segs.append(Segment(s, e, val))
        val = 1 - val
    return segs


def values_to_segments(
    values_pu: list[tuple[float, int]], finish_tm: float
) -> list[Segment]:
    """Like transitions_to_segments, but for multi-bit buses: each entry
    carries its own value directly instead of toggling 0/1.
    """
    if not values_pu:
        return []
    values_pu = sorted(values_pu, key=lambda tv: tv[0])
    starts = [0.0] + [t for t, _ in values_pu[1:]]
    ends = starts[1:] + [finish_tm]
    segs = []
    for (s, e, (_, v)) in zip(starts, ends, values_pu):
        if e > s:
            segs.append(Segment(s, e, v))
    return segs


def counting_sequence_values(
    start: int, final: int, var_incr: int, time_incr: float, nbits: int,
    repeat_until: float | None = None,
) -> list[tuple[float, int]]:
    """Pure (time, value) sequence generator for the "Generate Counting
    Sequence" dialog -- extracted from Swift/TwosCmplt's
    GenerateCountingSequenceDialog.get_sequence(), which mixed this loop
    with Qt widget reads and validation dialogs. `final` is a count (the
    loop runs `range(final)`), not an inclusive upper bound. The caller is
    responsible for validating `time_incr > 0` and the start/final/var_incr
    relationship before calling -- this function assumes valid input.

    repeat_until (designer, 2026-11-14): keep counting instead of stopping after
    `final` values -- after the last value the count starts again at `start`
    (start 0, final 16: ... 0xe, 0xf, 0x0, 0x1 ...) -- with one value every
    time_incr for every time before repeat_until (the end of the simulation).
    """
    sequence: list[tuple[float, int]] = []
    n = final
    if repeat_until is not None and time_incr > 0 and final > 0:
        n = max(final, int(math.ceil(repeat_until / time_incr - 1e-9)))
    for i in range(n):
        tm = 0.0 if i == 0 else i * time_incr
        raw = start + (i % final) * var_incr
        val = raw & ((1 << nbits) - 1) if nbits > 0 else raw
        sequence.append((snap01(tm), int(val)))
    if repeat_until is not None:
        sequence = [tv for tv in sequence if tv[0] < repeat_until] or sequence[:1]
    return sequence


def clock_sequence_values(
    init_val: int, delay: float, period: float, finish: float
) -> list[tuple[float, int]]:
    """(time, value) toggle sequence for a 1-bit signal, used by the
    counting-sequence dialog in place of start/final/increment. The clock
    starts at `delay`: init_val is held for `delay`, then the signal toggles
    every period/2, first at delay + period/2 -- the same as makeTB's clock
    and ClockWaveRow. The dialog restricts period to multiples of 0.2 so every
    edge lands on the 0.1 grid; times are still snapped in case it doesn't.
    """
    init_val = 1 if init_val else 0
    sequence: list[tuple[float, int]] = [(0.0, init_val)]
    half = period / 2.0
    if half <= 0:
        return sequence
    val = init_val
    k = 1
    while True:
        tm = snap01(delay + k * half)
        if tm >= finish:
            break
        val = 1 - val
        sequence.append((tm, val))
        k += 1
    return sequence


def fmt_tm_expr(t: float, per_name: str = "PER") -> int | str:
    t = snap01(t)
    if abs(t) < 1e-12:
        return 0
    if abs(t - round(t)) < 1e-9:
        return f"{int(round(t))}*{per_name}"
    return f"{t:.1f}*{per_name}"


def alpha_name_from_index(idx: int) -> str:
    letters = string.ascii_uppercase
    result = ""
    while True:
        result = letters[idx % 26] + result
        idx = idx // 26 - 1
        if idx < 0:
            break
    return result


class WaveRow:
    def __init__(self, label_text: str):
        self.label_text = label_text


class ClockWaveRow(WaveRow):
    def __init__(self, label_text: str = "CLK"):
        super().__init__(label_text)
        self.start_high = False
        self.per_expr = "PER"
        self.delay_expr = 0
        self.period = 1.0
        self.delay = 0.0

    def value_for_time(self, t: float) -> int:
        init_val = 1 if self.start_high else 0
        if t < self.delay:
            return init_val
        local_t = t - self.delay
        if self.period <= 0:
            return init_val
        phase = local_t % self.period
        if phase < (0.5 * self.period):
            return init_val
        return 1 - init_val

    def toggle_start_value(self):
        self.start_high = not self.start_high


class DigitalWaveRow(WaveRow):
    def __init__(self, label_text: str, segments: list[Segment],
                 editable: bool = False, nbits: int = 1, fmt: str = "hex"):
        super().__init__(label_text)
        self.segments = segments
        self.editable = editable
        self.nbits = nbits
        self.fmt = fmt  # one of: hex, dec, sdec, bin (only used when nbits > 1)

    def toggle_start_value(self):
        if self.nbits > 1:
            return
        for seg in self.segments:
            if isinstance(seg.value, int):          # X/Z (str) stays as it is
                seg.value = 1 - seg.value


# --------------------------------------------------------------------------- 2-d buses
# A 2-d bus such as C[15:0][23:0] reaches the viewer flat (C [383:0], packed row-major: C[k][j]
# is bit off(k)*24 + off(j)); its dat_files.yml entry carries `dims: [[15, 0], [23, 0]]`.
# The viewer shows it as a group row (collapsed at load: one bold line, no values) and one hex
# row per element C[15] ... C[0] (designer, 2026-11-19).

def _dim_offset(i: int, left: int, right: int) -> int:
    """Bit-group offset of index i in a range [left:right] (as parse_verilog flattens it)."""
    return i - right if left >= right else right - i


def dim_indices(left: int, right: int) -> list[int]:
    """The indices of [left:right] in display order (left first: C[15] ... C[0])."""
    step = -1 if left >= right else 1
    return list(range(left, right + step, step))


def element_value(v, offset: int, width: int, nbits: int):
    """Element `offset` (width bits, counted from bit 0) of a flat bus value: an int stays an
    int; a bit string (MSB first, holding X/Z) gives the element's bit string, or an int when
    the element itself has no X/Z."""
    lo = offset * width
    if isinstance(v, int):
        return (v >> lo) & ((1 << width) - 1)
    bits = v.rjust(nbits, '0') if len(v) < nbits else v[-nbits:]
    sub = bits[nbits - lo - width: nbits - lo]
    return int(sub, 2) if set(sub) <= {'0', '1'} else sub


def split_2d(segments: list[Segment], dims, nbits: int) -> list[tuple[int, list[Segment]]]:
    """[(outer index, segments of that element)] in display order; equal neighbouring values
    are merged."""
    (l1, r1), (l2, r2) = dims
    width = abs(l2 - r2) + 1
    out = []
    for k in dim_indices(l1, r1):
        off = _dim_offset(k, l1, r1)
        segs: list[Segment] = []
        for s in segments:
            val = element_value(s.value, off, width, nbits)
            if segs and segs[-1].value == val and abs(segs[-1].end - s.start) < 1e-12:
                segs[-1].end = s.end
            else:
                segs.append(Segment(s.start, s.end, val))
        out.append((k, segs))
    return out


class GroupWaveRow(WaveRow):
    """The group row of a 2-d bus: `elements` are its DigitalWaveRows (one per outer index, in
    display order), each with `.group` set to this row. `expanded`: the drop-down is open;
    `hidden`: elements the user hid (kept, shown again by Show all)."""
    def __init__(self, label_text: str, dims, elements: list[DigitalWaveRow]):
        super().__init__(label_text)
        self.dims = dims
        self.elements = elements
        self.expanded = False
        self.hidden: set = set()
        for e in elements:
            e.group = self

    def shown_elements(self) -> list[DigitalWaveRow]:
        return [e for e in self.elements if e not in self.hidden] if self.expanded else []


def group_from_flat(label: str, segments: list[Segment], dims, nbits: int,
                    fmt: str = 'hex') -> GroupWaveRow:
    """A GroupWaveRow for a flat 2-d bus (label C, dims [[15, 0], [23, 0]]): its group label
    is C[15:0][23:0], its elements C[15] ... C[0], each width bits wide in `fmt`."""
    (l1, r1), (l2, r2) = dims
    width = abs(l2 - r2) + 1
    elements = [DigitalWaveRow(f'{label}[{k}]', segs, nbits=width, fmt=fmt)
                for k, segs in split_2d(segments, dims, nbits)]
    return GroupWaveRow(f'{label}[{l1}:{r1}][{l2}:{r2}]', dims, elements)
