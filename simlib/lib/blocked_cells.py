"""Cells that must not be simulated until fixed (designer, 2026-11-19).

lib/blocked_cells.yaml lists them with the reason. blocked_instances() walks a test bench's
schematics, every instance at every depth (the bench's own top level included), and returns one
line per placed instance of a listed cell, naming the cell, its instance path, the schematic that
places it and the reason. run_sim_ui aborts any Run Simulation (Spice, iVerilog or Swift) that
gets a non-empty answer.

The walk uses lib/sim_kind.py's helpers: the same instances, symbol lookup and .sym -> .sch rule.
"""
from __future__ import annotations

from pathlib import Path
from string import Template
from typing import Callable

import yaml

from lib.sim_kind import _instances, _sym_file

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())


def blocked_instances(sch: Path, lib_paths: list[str],
                      find_sch: Callable[[Path], Path | None],
                      blocked: dict[str, str] | None = None) -> list[str]:
    """One line per placed instance of a blocked cell under schematic sch (none: [])."""
    blocked = CFG['blocked'] if blocked is None else blocked
    memo: dict[Path, list[tuple[str, str, Path]]] = {}   # schematic -> (rel. path, cell, placed in)

    def walk(sch_file: Path, stack: tuple) -> list[tuple[str, str, Path]]:
        if sch_file in memo:
            return memo[sch_file]
        if sch_file in stack:                  # a schematic that contains itself: stop
            return []
        hits = []
        for ref, name in _instances(sch_file):
            cell = Path(ref).stem
            if cell in blocked:
                hits.append((name, cell, sch_file))
            sym = _sym_file(ref, lib_paths)
            child = find_sch(sym) if sym is not None else None
            if child is not None:
                hits += [(f'{name}/{p}', c, s) for p, c, s in walk(child, stack + (sch_file,))]
        memo[sch_file] = hits
        return hits

    return [setTmplt(CFG['item'], dict(cell=c, path=p, where=s, why=blocked[c]))
            for p, c, s in walk(Path(sch), ())]
