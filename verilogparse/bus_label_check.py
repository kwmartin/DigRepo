"""bus_label_check.py — detect xschem net labels using the old Viewdraw-style
`[MSB..LSB]` bus-range syntax instead of xschem's own `[MSB:LSB]` syntax.

xschem matches net labels by literal string, so a bus wired with `FRQ[33..0]`
in one place and `FRQ[33:0]` in another creates two completely separate,
unconnected nets -- the `..` side is permanently floating (x/z) with no
elaboration error, since Verilog/SPICE never require a net to be driven.
This is exactly the class of bug found in TST_ACCUM3.sch (ACCM0's FRQ pin
wired via the typo'd label, leaving it undriven for the whole run) -- see
Circuit_Param_Problem.md-adjacent session notes. `..` also appears to be a
literal leftover of the original Viewdraw CAD tool's bus-range notation
(several of these .sch files carry a "converted from Viewdraw V51" header),
never fully converted to xschem's `:` convention.

Usage (library):
    from bus_label_check import sch_paths_from_verilog, find_bus_label_typos_in_hierarchy
    hits = find_bus_label_typos_in_hierarchy(sch_paths_from_verilog(netlist_text))

Usage (CLI):
    vy bus_label_check.py <file.sch> [<file.sch> ...]
"""

import re
import sys
from pathlib import Path

_LAB_ATTR_RE = re.compile(r'\blab=([^\s}]+)')
_DOUBLEDOT_RANGE_RE = re.compile(r'\[(\d+)\.\.(\d+)\]')
_SCH_PATH_RE = re.compile(r'^//\s*sch_path:\s*(\S.*)$', re.MULTILINE)


def find_bus_label_typos(sch_path) -> list[dict]:
    """Scan one .sch file's `lab=` attributes for a `[MSB..LSB]` bus range.

    A `lab=` value can be a comma-separated list of net names on a single
    wire/pin (e.g. `lab=VDD,VSS`); each token is checked independently.

    Returns one dict per hit: {'file', 'line', 'bad_label', 'suggested_label'}.
    Duplicate (file, line, bad_label) hits are not deduped here -- a single
    label can legitimately appear on both a wire (`N ...`) and its attached
    `lab_pin.sym` instance at the same coordinate, and reporting both lines
    is harmless (they're the same fix either way).
    """
    hits: list[dict] = []
    try:
        text = Path(sch_path).read_text()
    except OSError:
        return hits

    for lineno, line in enumerate(text.splitlines(), start=1):
        for m in _LAB_ATTR_RE.finditer(line):
            for tok in m.group(1).split(','):
                bm = _DOUBLEDOT_RANGE_RE.search(tok)
                if not bm:
                    continue
                fixed = tok[:bm.start()] + f'[{bm.group(1)}:{bm.group(2)}]' + tok[bm.end():]
                hits.append({
                    'file': str(sch_path), 'line': lineno,
                    'bad_label': tok, 'suggested_label': fixed,
                })
    return hits


def find_bus_label_typos_in_hierarchy(sch_paths) -> list[dict]:
    """find_bus_label_typos() over every path in sch_paths, deduplicated,
    skipping any that don't exist (e.g. a stale sch_path comment)."""
    hits: list[dict] = []
    seen: set[str] = set()
    for p in sch_paths:
        p = str(p)
        if p in seen:
            continue
        seen.add(p)
        if Path(p).exists():
            hits.extend(find_bus_label_typos(p))
    return hits


def sch_paths_from_verilog(verilog_text: str) -> list[str]:
    """Extract every `// sch_path: ...` comment xschem's Verilog netlister
    emits for each expanded module in a flattened netlist blob (e.g. the
    text embedded in TB_<module>.v), deduplicated, first-seen order."""
    seen: list[str] = []
    for m in _SCH_PATH_RE.finditer(verilog_text):
        p = m.group(1).strip()
        if p not in seen:
            seen.append(p)
    return seen


def format_hits(hits: list[dict]) -> str:
    lines = [
        f'  {h["file"]}:{h["line"]}  {h["bad_label"]} -> should be {h["suggested_label"]}'
        for h in hits
    ]
    return '\n'.join(lines)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(f'usage: {sys.argv[0]} <file.sch> [<file.sch> ...]')
    all_hits = find_bus_label_typos_in_hierarchy(sys.argv[1:])
    if not all_hits:
        print('[bus_label_check] No [MSB..LSB]-style bus label typos found.')
    else:
        print(f'[bus_label_check] {len(all_hits)} bus label typo(s) found:')
        print(format_hits(all_hits))
        sys.exit(1)
