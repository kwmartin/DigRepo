"""Reading and writing a cell's entry in TechCal/<tech>/gate_table.yml
(docs/StaticAnalysis_101.md section 2; docs/Power_Estimation.md section 7).

A cell's `transitions` hold one entry per input transition, keyed by the
independent inputs' levels before and after, in pin order:

    '1 0 1 -> 1 1 1'   (FADDR_3X2, pins CIN A B: A rises, CIN and B held at 1)

Every simulated transition has an entry, switching or not. Static timing
wants the slowest transition of each change code; slowest_per_code() derives
it, with the fields the per-code `lines` had before 2026-10-23.

Pure: no SPICE, no Qt.
"""
from __future__ import annotations

# a change code's levels before and after: 0 held (at `hold`), 1 rising, 2 falling
_LEVELS = {1: (0, 1), 2: (1, 0)}


def transition_key(codes: dict[str, int], holds: dict[str, int]) -> str:
    """'<before> -> <after>' over the inputs of `codes`, in their order."""
    lv = [_LEVELS.get(c, (holds.get(p), holds.get(p))) for p, c in codes.items()]
    return (" ".join(str(a) for a, _ in lv) + " -> " + " ".join(str(b) for _, b in lv))


def code_of(codes: dict[str, int]) -> str:
    """The change code, '0 1 0' (1 rising, 2 falling, 0 held)."""
    return " ".join(str(c) for c in codes.values())


def loads_fF(table: dict, cell: str) -> list[float]:
    """The loads a cell's transitions were measured at, in fF."""
    lw = table["gates"][cell].get("load_widths", table["load_widths"])
    return [w * table["c_w_F_per_width"] * 1e15 for w in lw]


def at_load(vals: list[float], loads: list[float], x: float) -> float:
    """vals (measured at loads, ascending, any one unit) at load x: straight
    lines between the measured loads, the last segment's line beyond them.
    Each cell has its own loads since 2026-12-08 (inverters and buffers: 0, 2, 4
    and 8 x their output inverter's input), so a value is looked up by load,
    never by its position in the list."""
    for i in range(1, len(loads)):
        if x <= loads[i] or i == len(loads) - 1:
            a, b = loads[i - 1], loads[i]
            return vals[i - 1] + (vals[i] - vals[i - 1]) * (x - a) / (b - a)
    return vals[0]


def k_all(c_fF: list[float], loads_fF: list[float]) -> float:
    """Least-squares slope of C against the load on every output, fF/fF."""
    n = len(c_fF)
    mx, my = sum(loads_fF) / n, sum(c_fF) / n
    sxx = sum((x - mx) ** 2 for x in loads_fF)
    return sum((x - mx) * (y - my) for x, y in zip(loads_fF, c_fF)) / sxx


def slowest_per_code(entry: dict) -> dict[str, dict]:
    """{code: the switching transition with the largest Dly1}, for static
    timing. The first of equal ones wins, as in the order they were run."""
    out: dict[str, dict] = {}
    for t in (entry.get("transitions") or {}).values():
        if t.get("switching") and (t["code"] not in out
                                   or t["dly_ps"][1] > out[t["code"]]["dly_ps"][1]):
            out[t["code"]] = t
    return out


def switching(entry: dict) -> dict[str, dict]:
    """{key: transition} of the transitions that switch an output."""
    return {k: t for k, t in (entry.get("transitions") or {}).items() if t.get("switching")}


def non_switching(entry: dict) -> dict[str, dict]:
    """{key: transition} of the transitions that switch no output."""
    return {k: t for k, t in (entry.get("transitions") or {}).items() if not t.get("switching")}
