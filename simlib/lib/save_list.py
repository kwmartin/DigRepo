"""Replace `save all` with an explicit save list that leaves out device-internal nodes.

`save all` makes ngspice keep, and write, every OSDI transistor's internal nodes (names with
'#': `xosc.xph_bf[0].nmn1#di`). ngspice has no switch to leave them out (`nointernals`, as
`set` or `.option`, with `save all` or `save allv`: tested 2026-11-08, no effect on OSDI
nodes). An explicit `save` list of the circuit's nodes and branch currents gives the same
vectors with the same values without them. TST_OSC_GF, 3.2 ns: 128 vectors instead of 1166,
values identical, ngspice peak RAM 35 MB instead of 192 MB, run time unchanged, 6.6 MB raw.

The list is built from the deck as ngspice sees it:
  - the netlist files the testbench includes (`.inc`/`.include` of a file holding a
    `.subckt` or an xschem `**.subckt` header); the body of a commented `**.subckt TOP` is
    top level, as for ngspice;
  - the testbench's own top-level element lines (sources, XDUT).
Saved: every node voltage at every level and every instance copy (spice_tb.netlist_node_names),
and the branch current of every V, E, H and L element (`i(vvdda)` at top level,
`i(v.xosc.vprb)` inside subcircuits). Other `save` lines (supply probes, Display/Save nodes)
stay, and add to this list. Device currents from `.options savecurrents` (`@c.xosc.cby[i]`)
are written by ngspice with the explicit list too (checked).

When the list can't be built, the text is returned unchanged (`save all`) with the reason;
lib/raw_strip.py still drops the '#' vectors after the run.

VALIDATED ONLY ON TST_OSC_GF (designer, 2026-11-08). If a run shows a signal missing, or any
other problem with this approach, STOP and re-examine it (compare with `save all`:
tests/check_save_list.py) before going on.

Plan: ~/.claude/plans/vectorized-marinating-snail.md (part 4).
"""
from __future__ import annotations

import os
import re
from pathlib import Path

from lib.sim_common import build_hierarchy
from lib.spice_netlist import _join_continuations, parse_spice_subckts
from lib.spice_tb import _chunk_save_tokens, netlist_node_names

DECK = '__DECK__'
BRANCH_TYPES = 'VEHLB'          # elements whose branch current `save all` writes (B: behavioural sources, the IDL drivers' i(b.x.blim); missing until 2026-11-20)
SOURCE_TYPES = 'VIBEGFH'        # top-level sources: nodes = first two tokens
_SAVE_ALL_RE = re.compile(r'^[ \t]*save[ \t]+all[ \t]*$', re.IGNORECASE | re.MULTILINE)
_INC_RE = re.compile(r'^\s*\.inc(?:lude)?\s+(\S+)', re.IGNORECASE)
_SUBCKT_HDR_RE = re.compile(r'^\s*\*{0,2}\.subckt\b', re.IGNORECASE | re.MULTILINE)
_CTRL_RE = re.compile(r'^\s*\.control\b.*?^\s*\.endc\b', re.IGNORECASE | re.MULTILINE | re.DOTALL)
_GROUND = {'0', 'gnd', 'gnd!'}


def _included_netlists(tb_text: str, base_dir: Path) -> list[str]:
    texts = []
    for line in tb_text.splitlines():
        m = _INC_RE.match(line)
        if not m:
            continue
        p = Path(os.path.expanduser(m.group(1).strip('"\'')))
        if not p.is_absolute():
            p = base_dir / p
        if p.suffix.lower() in ('.mdl', '.lib', '.osdi') or not p.is_file():
            continue
        text = p.read_text(errors='replace')
        if _SUBCKT_HDR_RE.search(text):
            texts.append(text)
    return texts


def _split_top(text: str) -> tuple[list[str], list[str]]:
    """(subcircuit definition lines, top-level element lines) of a deck text."""
    subckt, top, depth = [], [], 0
    for line in _join_continuations(text.splitlines()):
        s = line.strip()
        low = s.lower()
        if low.startswith('.subckt'):
            depth += 1
        if depth:
            subckt.append(line)
            if low.startswith('.ends'):
                depth -= 1
        elif s and s[0] not in '*.+':
            top.append(line)
    return subckt, top


def save_tokens(tb_text: str, base_dir) -> list[str]:
    """Explicit save tokens equivalent to `save all` minus device-internal nodes.
    Raises ValueError when the deck can't be read."""
    base_dir = Path(base_dir)
    deck = _CTRL_RE.sub('', tb_text)
    sub_lines, top_lines = [], []
    for text in _included_netlists(deck, base_dir) + [deck]:
        s, t = _split_top(text)
        sub_lines += s
        top_lines += t
    if not top_lines:
        raise ValueError('no top-level elements found')
    # Top-level sources are handled here: their value (PULSE(...), expressions) may hold
    # spaces, so the parser would take parts of it for nets. Their first two tokens are
    # their (output) nodes; the branch current of V/E/H/L is saved under its own name.
    sources = [ln for ln in top_lines if ln.split()[0][0].upper() in SOURCE_TYPES]
    others = [ln for ln in top_lines if ln.split()[0][0].upper() not in SOURCE_TYPES]
    wrapped = '\n'.join(sub_lines + [f'.subckt {DECK}'] + others + ['.ends'])
    subckts = parse_spice_subckts(wrapped)
    top = build_hierarchy(subckts, DECK)
    if top is None:
        raise ValueError('hierarchy could not be built')

    nodes = {n for n in netlist_node_names(top) if n not in _GROUND}
    currents: list[str] = []
    for line in sources:
        tok = line.split()
        nodes.update(n.lower() for n in tok[1:3] if n.lower() not in _GROUND)
        if tok[0][0].upper() in BRANCH_TYPES:
            currents.append(f'i({tok[0].lower()})')

    def walk(sc, path: str, seen: tuple):
        for dev in sc.devices:
            letter = dev['name'][0].lower()
            if letter.upper() in BRANCH_TYPES:
                name = dev['name'].lower()
                currents.append(f'i({letter}.{path}.{name})' if path else f'i({name})')
        for inst in sc.instances:
            child = sc.children.get(inst['subckt'])
            if child is None or child.name in seen:
                continue
            p = f"{path}.{inst['name'].lower()}" if path else inst['name'].lower()
            walk(child, p, seen + (child.name,))

    walk(top, '', (top.name,))
    if not nodes:
        raise ValueError('no nodes found')
    return [f'v({n})' for n in sorted(nodes)] + list(dict.fromkeys(currents))


def replace_save_all(tb_text: str, base_dir) -> tuple[str, str]:
    """(new text, message). Every `save all` line is replaced by the explicit list;
    the text is unchanged when it has no `save all` or the list can't be built."""
    if not _SAVE_ALL_RE.search(tb_text):
        return tb_text, ''
    try:
        tokens = save_tokens(tb_text, base_dir)
    except Exception as exc:                      # keep `save all`; raw_strip still cleans up
        return tb_text, f'explicit save list not built ({exc}); keeping save all'
    lines = '\n'.join(_chunk_save_tokens(tokens))
    new = _SAVE_ALL_RE.sub(lambda m: lines, tb_text, count=1)
    new = _SAVE_ALL_RE.sub('', new)               # a second `save all`, if any
    return new, f'save all -> explicit list of {len(tokens)} vectors (no device-internal nodes)'
