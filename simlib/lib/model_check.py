"""Instances whose MODEL doesn't name their own cell (designer, 2026-11-14).

In xschem's Verilog netlist an instance is written as `@MODEL ... @name (...)`, so the
module the parent calls is the instance's MODEL (its own attribute, else the symbol's
template default), not the symbol's file name. For a cell with a schematic the pipeline
builds a module named after the cell (KM_MX_16X16B.sch -> module KM_MX_16X16B), so a MODEL
left over from a copied or swapped symbol makes the parent call another module: one that
doesn't exist (the pipeline fails with "'KM_MX_16X1B' not in any verilog source
directory", naming no instance), or an old one (the simulation silently uses it instead
of this schematic).

model_mismatches walks the bench's hierarchy as lib/sim_kind.py does and reports every
instance of a non-primitive symbol with a schematic whose MODEL differs from the cell
name, with the file and line to change. Analog cells (a transistor or other non-digital leaf
beneath them, lib/sim_kind.is_analog_cell) are not checked or walked into: their MODEL often
differs from the symbol by design (designer, 2026-11-25). Primitives (verilog_primitive = true) are not
checked: a leaf placed with another size's model (INV1_1X1.sym with MODEL=DG_INV2_1X1)
is normal. Only digital (Verilog) benches need it: a SPICE netlist calls @symname.
Messages: lib/model_check.yaml.
"""
from __future__ import annotations

import re
from pathlib import Path
from string import Template
from typing import Callable

import yaml

from lib.sim_kind import _NOT_CIRCUIT, _sym_file, _sym_type, is_analog_cell
from lib.wiring_caps import is_primitive_sym

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

CFG = yaml.safe_load((Path(__file__).with_suffix('.yaml')).read_text())

_INST_RE = re.compile(r'^C \{([^}]+)\}\s+\S+\s+\S+\s+\S+\s+\S+\s+\{(.*)')
_NAME_RE = re.compile(r'(?:^|[\s{])name=([^\s}]+)')
_MODEL_RE = re.compile(r'(?:^|[\s{])MODEL=([^\s}]+)')
_TEMPLATE_RE = re.compile(r'^template="([^"]*)"', re.MULTILINE)


def _symbol_model(sym: Path) -> str | None:
    try:
        m = _TEMPLATE_RE.search(sym.read_text(errors='replace'))
    except OSError:
        return None
    n = _MODEL_RE.search(m.group(1)) if m else None
    return n.group(1) if n else None


def model_mismatches(sch: Path, lib_paths: list[str],
                     find_sch: Callable[[Path], Path | None]) -> list[dict]:
    """One dict per instance whose MODEL differs from its cell's name:
    sch, line, inst, sym (reference as placed), cell, model, sym_model (the symbol's template
    MODEL), where: 'delete' (own MODEL over a right symbol default), 'instance' (own MODEL,
    symbol default also wrong or missing) or 'symbol' (no own MODEL, the template is wrong)."""
    found: list[dict] = []
    seen: set[Path] = set()
    analog: dict[Path, bool] = {}

    def walk(sch_file: Path):
        if sch_file in seen:
            return
        seen.add(sch_file)
        try:
            lines = sch_file.read_text(errors='replace').splitlines()
        except OSError:
            return
        for lineno, line in enumerate(lines, 1):
            m = _INST_RE.match(line)
            if not m:
                continue
            ref, props = m.groups()
            sym = _sym_file(ref, lib_paths)
            if sym is None or _sym_type(sym) in _NOT_CIRCUIT or is_primitive_sym(str(sym)):
                continue
            child = find_sch(sym)
            if child is None:
                continue
            if is_analog_cell(child, lib_paths, find_sch, analog):
                continue                   # analog: MODEL often differs from the symbol (designer, 2026-11-25)
            own = _MODEL_RE.search(props)
            sym_model = _symbol_model(sym)
            model = own.group(1) if own else sym_model
            if model and model != sym.stem:
                name = _NAME_RE.search(props)
                # 'delete': the instance's own MODEL overrides a symbol default that is right --
                # deleting it from the instantiation is the fix (designer, 2026-11-25).
                where = ('symbol' if not own else
                         'delete' if sym_model == sym.stem else 'instance')
                found.append({'sch': str(sch_file), 'line': lineno,
                              'inst': name.group(1) if name else '?', 'sym': ref,
                              'cell': sym.stem, 'model': model, 'where': where,
                              'sym_model': sym_model or '', 'sym_file': str(sym)})
            walk(child)

    walk(Path(sch))
    return found


def items(found: list[dict]) -> list[str]:
    """One line per mismatch: where it is and exactly what to change."""
    return [setTmplt(CFG['msg'][f['where']], f) for f in found]


def report(found: list[dict]) -> list[str]:
    """Printable lines for model_mismatches' result (empty when there is nothing)."""
    if not found:
        return []
    return ([setTmplt(CFG['msg']['head'], {'n': len(found)})]
            + ['  ' + i for i in items(found)] + [CFG['msg']['tail']])
