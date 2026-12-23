"""Rewrite part-selects whose direction is opposite to their wire's declaration.

xschem declares every bus wire high-to-low from the bit numbers on its labels
(wire [7:0] CLP), but copies a label such as CLP[0:7] into an instance's port
connection unchanged; Verilog rejects that ("Part select CLP[0:7] indices
reversed"). An ascending label is deliberate when the port is ascending
(KM_DVD16: output [0:7] OP), so CLP[0:7] is rewritten bit by bit as
{CLP[0],CLP[1],...,CLP[7]}: CLP[0] still connects to OP[0], as drawn
(designer, 2026-11-22; TST_COEFF_MLTPLY).
"""
from __future__ import annotations

import re

_MODULE_RE = re.compile(r'\bmodule\b.*?\bendmodule\b', re.S)
_DECL_RE = re.compile(
    r'\b(?:wire|input|output|inout|reg|logic)\b(?:\s+(?:wire|reg|logic|signed))*'
    r'\s*\[\s*(\d+)\s*:\s*(\d+)\s*\]\s*([^;()]*?);')
_SEL_RE = re.compile(r'(?<![\w.$\\])([A-Za-z_]\w*)\[\s*(\d+)\s*:\s*(\d+)\s*\]')


def _fix_module(text: str) -> tuple[str, list[str]]:
    ascending: dict[str, bool] = {}
    for m in _DECL_RE.finditer(text):
        hi, lo = int(m.group(1)), int(m.group(2))
        if hi == lo:
            continue
        for name in re.split(r'\s*,\s*', m.group(3).strip()):
            name = name.split('=')[0].strip()
            if re.fullmatch(r'[A-Za-z_]\w*', name):
                ascending[name] = hi < lo
    decl_spans = [m.span() for m in _DECL_RE.finditer(text)]
    changed: list[str] = []

    def _sub(m: re.Match) -> str:
        if any(a <= m.start() < b for a, b in decl_spans):
            return m.group(0)               # the declaration itself
        name, a, b = m.group(1), int(m.group(2)), int(m.group(3))
        if name not in ascending or a == b or (a < b) == ascending[name]:
            return m.group(0)
        step = 1 if b > a else -1
        changed.append(m.group(0))
        return '{' + ','.join(f'{name}[{i}]' for i in range(a, b + step, step)) + '}'

    return _SEL_RE.sub(_sub, text), changed


def fix_reversed_part_selects(text: str) -> tuple[str, list[str]]:
    """Return (text, rewritten selects), module by module (declarations are
    per module)."""
    changed: list[str] = []

    def _one(m: re.Match) -> str:
        new, ch = _fix_module(m.group(0))
        changed.extend(ch)
        return new

    return _MODULE_RE.sub(_one, text), changed
