"""Is a test bench a digital or an analog simulation? (designer, 2026-11-07;
~/.claude/plans/analog-digital-sim-split.md)

A simulation is digital when every leaf cell under test is a digital cell with a
Verilog module, i.e. its symbol has verilog_primitive = true (the same test as
lib/wiring_caps.is_primitive_sym and verilogParse's ver_lib_refresh.is_primitive).
The walk goes down the schematics:

  - the test bench's own top-level parts with no schematic (sources, loads) are
    skipped: only the instances under test are classified;
  - an instance whose symbol is a primitive is a digital leaf: the walk stops;
  - an instance with a schematic is walked into;
  - any other circuit element (NMOS, PMOS, CAP, RES, a subcircuit symbol with
    neither a schematic nor a Verilog primitive) is an analog leaf.

A capacitor leaf (lib/sim_kind.yaml: capacitors, capacitor_types) doesn't make the bench analog: a bench
whose only analog leaf cells are capacitors is digital, its capacitors being inputs-only Verilog stubs
(designer, 2026-11-07). Labels, pins, titles and the like (_NOT_CIRCUIT) are not circuit elements.
An analog simulation is SPICE only: it must never reach the Verilog pipeline.
"""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path
from string import Template
from typing import Callable

import yaml

from lib.wiring_caps import is_primitive_sym

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

DIGITAL, ANALOG = 'digital', 'analog'

_INST_RE = re.compile(r'^C \{([^}]+)\}\s+\S+\s+\S+\s+\S+\s+\S+\s+\{(.*)', re.MULTILINE)
_NAME_RE = re.compile(r'(?:^|\s)name=(\S+)')
_TYPE_RE = re.compile(r'(?:^|[\s{])type=(\w+)')
_NOT_CIRCUIT = {'label', 'ipin', 'opin', 'iopin', 'logo', 'noconn', 'netlist_commands',
                'netlist_options', 'spice_parameters', 'show_label', 'probe', 'scope',
                'architecture', 'arch_declarations', 'use', 'package', 'attributes',
                'port_attributes', 'launcher', 'ngprobe', 'spice_probe', 'raw_data_show',
                'wire', 'connector', 'bus_tap', 'xline', 'timescale', 'verilog_preprocessor',
                'time', 'stop'}

CFG = yaml.safe_load((Path(__file__).with_suffix('.yaml')).read_text())
_CAPACITORS = set(CFG['capacitors'])
_CAPACITOR_TYPES = set(CFG['capacitor_types'])


def _sym_file(ref: str, lib_paths: list[str]) -> Path | None:
    p = Path(ref).expanduser()
    if p.is_absolute():
        return p if p.exists() else None
    for d in lib_paths:
        hit = Path(d) / ref
        if hit.exists():
            return hit.resolve()
    return None


def _sym_type(sym: Path | None) -> str:
    if sym is None:
        return ''
    try:
        st = sym.stat()
        return _type_in_file(sym, st.st_mtime_ns, st.st_size)
    except OSError:
        return ''


@lru_cache(maxsize=None)
def _type_in_file(sym: Path, _mtime_ns: int, _size: int) -> str:
    """Asked for once per instance: read again only when the file changed."""
    m = _TYPE_RE.search(sym.read_text(errors='replace'))
    return m.group(1) if m else ''


def _instances(sch: Path) -> list[tuple[str, str]]:
    """(symbol reference, instance name) of every instance placed in sch."""
    try:
        text = sch.read_text(errors='replace')
    except OSError:
        return []
    out = []
    for ref, props in _INST_RE.findall(text):
        m = _NAME_RE.search(props)
        out.append((ref, m.group(1).rstrip('}') if m else '?'))
    return out


def sim_kind(sch: Path, lib_paths: list[str],
             find_sch: Callable[[Path], Path | None]) -> tuple[str, str]:
    """(DIGITAL or ANALOG, reason) for the test bench schematic sch.
    find_sch: the .sym -> .sch rule (run_sim_ui.find_sch_for_sym)."""
    memo: dict[Path, str | None] = {}       # schematic -> None (digital) or the analog reason
    found_cell, caps = [], []

    def walk(sch_file: Path, path: str, top: bool) -> str | None:
        if not top and sch_file in memo:
            return memo[sch_file]
        if not top:
            memo[sch_file] = None               # a cycle counts as digital until shown otherwise
        why = None
        for ref, name in _instances(sch_file):
            sym = _sym_file(ref, lib_paths)
            if _sym_type(sym) in _NOT_CIRCUIT:
                continue
            here = f'{path}/{name}' if path else name
            if not top and (Path(ref).stem in _CAPACITORS or _sym_type(sym) in _CAPACITOR_TYPES):
                caps.append(here)               # a capacitor: an inputs-only stub in a digital simulation
                continue
            if sym is not None and is_primitive_sym(str(sym)):
                found_cell.append(here)
                continue
            child = find_sch(sym) if sym is not None else None
            if child is None:
                if top:
                    continue                    # the bench's own sources and loads
                why = setTmplt(CFG['msg']['analog'], {'cell': Path(ref).stem, 'path': here})
                break
            found_cell.append(here)
            why = walk(child, here, False)
            if why:
                break
        if not top:
            memo[sch_file] = why
        return why

    why = walk(Path(sch), '', True)
    if why:
        return ANALOG, why
    if not found_cell:
        return ANALOG, CFG['msg']['no_cell']
    if caps:
        return DIGITAL, setTmplt(CFG['msg']['digital_caps'], {'n': len(caps)})
    return DIGITAL, CFG['msg']['digital']


def is_analog_cell(sch: Path, lib_paths: list[str],
                   find_sch: Callable[[Path], Path | None],
                   memo: dict[Path, bool] | None = None) -> bool:
    """True when the cell drawn in schematic sch is analog: some leaf at any depth beneath it is
    neither a Verilog primitive nor a capacitor (a transistor, resistor, a subcircuit with no
    schematic) -- the same leaf rule as sim_kind, applied to a cell rather than a test bench."""
    memo = {} if memo is None else memo
    sch = Path(sch)
    if sch in memo:
        return memo[sch]
    memo[sch] = False                           # a cycle counts as digital until shown otherwise
    analog = False
    for ref, _ in _instances(sch):
        sym = _sym_file(ref, lib_paths)
        if _sym_type(sym) in _NOT_CIRCUIT:
            continue
        if Path(ref).stem in _CAPACITORS or _sym_type(sym) in _CAPACITOR_TYPES:
            continue
        if sym is not None and is_primitive_sym(str(sym)):
            continue
        child = find_sch(sym) if sym is not None else None
        if child is None or is_analog_cell(child, lib_paths, find_sch, memo):
            analog = True
            break
    memo[sch] = analog
    return analog
