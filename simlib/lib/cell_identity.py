"""Which cell (xschem symbol) each instance of a design is.

The power estimate walks CircuitLib, which knows an instance only by its
Verilog module (the symbol's MODEL=): an SE2DIFFb_1X2 instance is
DG_SE2DIFF_1X2 there, as is an SE2DIFF_1X2. The schematic says which symbol
it is: `C {diglib28/sym/SE2DIFFb_1X2.sym} ... {name=X3 ...}`. cell_by_scope()
reads each parent's schematic and gives the symbol of every instance, indexed
as power_utils.walk_hierarchy() indexes them. lib/cell_inventory.cell_numbers()
then picks that cell's numbers (docs/Library_Characterization.md S5).

Pure/headless: no Qt.
"""
from __future__ import annotations

import re
from pathlib import Path
from lib.folders import local
from typing import Any, Callable

from lib import cell_inventory as ci
from lib import flip_flops as ff
from lib import power_utils

VER_LIB = local('/home/martin/.xschem/verilogParse/ver_lib')
_SCH_PATH_RE = re.compile(r'^//\s*sch_path:\s*(\S+)', re.M)
_BUS_SUFFIX = re.compile(r'\[[^\]]*\]$')


def schematic_of(module: str) -> Path | None:
    """The schematic xschem netlisted `module` from: the `// sch_path:` line
    of ver_lib/<module>.v, else <lib>/sch/<module>.sch under the xschem
    libraries (lib.flip_flops.SCH_ROOTS)."""
    v = VER_LIB / f'{module}.v'
    if v.exists():
        m = _SCH_PATH_RE.search(v.read_text(errors='replace')[:4000])
        if m and Path(m.group(1)).exists():
            return Path(m.group(1))
    for root in ff.SCH_ROOTS:
        for s in sorted(Path(root).glob(f'*/sch/{module}.sch')):
            return s
    return None


def _base(name: str) -> str:
    """An instance name without its bus suffix (x1[3:0] -> x1)."""
    return _BUS_SUFFIX.sub('', name)


def instance_cells(module: str, _cache: dict[str, dict[str, str]] = {}) -> dict[str, str]:
    """{instance name: cell} of the instances in `module`'s schematic
    ({} when it has none: a library cell's behavioural model)."""
    if module not in _cache:
        sch = schematic_of(module)
        _cache[module] = ({_base(i['name']): i['cell'] for i in ci.instances(sch) if i['name']}
                          if sch else {})
    return _cache[module]


def cell_by_scope(
    top_module: str,
    circuit_lib_dir: str | Path,
    read_yml: Callable[[str | Path], dict[str, Any] | None],
) -> dict[tuple[int, ...], str | None]:
    """{circIndxs: cell} for every instance scope below the DUT, None where the
    parent's schematic doesn't name it. Indexed exactly as
    power_utils.walk_hierarchy (children in behav_blcks order)."""
    circuit_lib_dir = Path(circuit_lib_dir)
    out: dict[tuple[int, ...], str | None] = {}
    top_data = read_yml(circuit_lib_dir / f'{top_module}.yml')
    if top_data is None:
        return out

    def _dfs(module: str, data: dict, indxs: tuple[int, ...], visited: set[str]) -> None:
        if module in visited:
            return
        visited = visited | {module}
        names = instance_cells(module)
        for i, blk in enumerate(power_utils.instance_blocks(data.get('behav_blcks'))):
            child_data = read_yml(circuit_lib_dir / f"{blk['module']}.yml")
            if child_data is None:
                continue
            child = indxs + (i,)
            out[child] = names.get(_base(str(blk['name'])))
            _dfs(blk['module'], child_data, child, visited)

    _dfs(top_module, top_data, (0, 0), set())
    return out


def numbers_for_scope(shared: dict, model: str | None, cell: str | None) -> tuple[dict | None, str | None]:
    """(entry, note) for one instance: the numbers lib.cell_inventory picks
    for its cell, None for an ideal driver (it contributes nothing), and a
    note when the cell has no numbers of its own."""
    if cell and ci.is_behavioural(cell):
        return None, f'{cell}: ideal driver, not counted'
    entry, measured_on = ci.cell_numbers(shared, model or '', cell)
    if entry is None:
        return None, None
    if cell and measured_on and measured_on != cell:
        return entry, f'{cell} uses the numbers of {measured_on} ({model})'
    return entry, None
