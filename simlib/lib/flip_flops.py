"""Allowed flip-flops: gated/ungated pairs (PowerConfig/flip_flops.yml).

Designs analyzed or optimized for power may use only flip-flops that come in
a pair (docs/Flip_Flops.md). This module loads the registry, finds the sync cells
of a design that aren't allowed, gives the pair leakage (the gated cell's
quiet window), and scans the xschem schematics for sync-cell use.
"""
from __future__ import annotations

import glob
import os
import re
from collections import defaultdict
from pathlib import Path
from lib.folders import local
from typing import Any

import yaml

_SIMLIB = Path(__file__).resolve().parent.parent
REGISTRY = _SIMLIB / 'PowerConfig' / 'flip_flops.yml'
LIB_FILES = [local('/home/martin/.xschem/std28_lib/diglib28_vl.v'),
             local('/home/martin/.xschem/std28_lib/cstm_diglib28_vl.v')]
SCH_ROOTS = [str(local(p)) for p in ('/home/martin/.xschem/verilogParse/lib/std28_lib',
             '/home/martin/.xschem/proj_lib', '/home/martin/.xschem/xschem_library')]


def registry(path: Path = REGISTRY) -> dict[str, Any]:
    return yaml.safe_load(path.read_text()) or {}


def allowed_cells(reg: dict | None = None) -> dict[str, dict]:
    """{cell: pair} for every ungated and gated cell of a pair."""
    reg = registry() if reg is None else reg
    return {p[side]['cell']: p for p in reg.get('pairs') or [] for side in ('ungated', 'gated')}


def partner(cell: str, reg: dict | None = None) -> str | None:
    pair = allowed_cells(reg).get(cell)
    if not pair:
        return None
    return pair['gated']['cell'] if pair['ungated']['cell'] == cell else pair['ungated']['cell']


def library_modules() -> dict[str, str]:
    """{module: circuit param} of the aggregate standard-cell libraries."""
    out: dict[str, str] = {}
    for f in LIB_FILES:
        if not f.exists():
            continue
        for m in re.finditer(r'(?ms)^\s*module\s+(\w+)(.*?)^\s*endmodule', f.read_text(errors='replace')):
            c = re.search(r'circuit\s*=\s*"(\w+)"', m.group(2))
            out[m.group(1)] = c.group(1) if c else ''
    return out


def sync_cells() -> set[str]:
    return {m for m, c in library_modules().items() if c == 'sync'}


def exempt_modules(reg: dict | None = None) -> dict[str, str]:
    """{module: reason} of the exempt designs/blocks (docs/Flip_Flops.md)."""
    reg = registry() if reg is None else reg
    return {str(e['module']): str(e.get('reason', '')) for e in reg.get('exempt') or []}


def exempt_scopes(type_by_scope: dict[tuple[int, ...], str],
                  reg: dict | None = None) -> dict[str, list]:
    """{exempt module: [circIndxs, ...]} for the exempt modules in a design
    (the top included)."""
    ex = exempt_modules(reg)
    found: dict[str, list] = defaultdict(list)
    for ci, mod in sorted(type_by_scope.items()):
        if len(ci) >= 2 and mod in ex:
            found[mod].append(ci)
    return dict(found)


def violations(type_by_scope: dict[tuple[int, ...], str],
               reg: dict | None = None, sync: set[str] | None = None) -> dict[str, list]:
    """{cell: [circIndxs, ...]} for each sync cell in the design that isn't
    one of an allowed pair and isn't inside an exempt module (or an exempt
    top)."""
    reg = registry() if reg is None else reg
    allowed = allowed_cells(reg)
    sync = sync_cells() if sync is None else sync
    ex_scopes = {tuple(ci) for cis in exempt_scopes(type_by_scope, reg).values() for ci in cis}
    bad: dict[str, list] = defaultdict(list)
    for ci, mod in sorted(type_by_scope.items()):
        if mod in sync and mod not in allowed \
                and not any(ci[:k] in ex_scopes for k in range(2, len(ci) + 1)):
            bad[mod].append(ci)
    return dict(bad)


def quiet_power_w(calib: dict, clock_pins: list[str]) -> float | None:
    """Mean power of a calibration's clock-only windows (transitions only on
    clock pins), weighted by duration; None if it has none."""
    num = den = 0.0
    for w in calib.get('windows') or []:
        tr = {k for k, v in (w.get('transitions') or {}).items() if v}
        if tr and tr <= set(clock_pins):
            dur = float(w['n_periods'])
            num += float(w['measured_power_w']) * dur
            den += dur
    return num / den if den else None


def pair_leakage_w(cell: str, reg: dict | None = None,
                   power_config: Path = _SIMLIB / 'PowerConfig') -> tuple[float, str] | None:
    """(leakage W, source) for a cell of a pair: the gated cell's quiet
    window, which is essentially all leakage (docs/Flip_Flops.md). None when the
    cell isn't in a pair or the gated testbench has no quiet window."""
    reg = registry() if reg is None else reg
    pair = allowed_cells(reg).get(cell)
    if not pair:
        return None
    tb = pair['gated'].get('testbench')
    path = power_config / str(tb) / 'spice_calibration.yml'
    if not tb or not path.exists():
        return None
    w = quiet_power_w(yaml.safe_load(path.read_text()) or {}, reg.get('clock_pins') or [])
    return (w, f'{tb} quiet window') if w is not None else None


def kind_of(cell: str, reg: dict | None = None) -> str:
    reg = registry() if reg is None else reg
    for k in reg.get('kinds') or []:
        if re.search(k['pattern'], cell):
            return k['kind']
    return 'flip-flop'


def usage() -> dict[str, set[str]]:
    """{sync cell: {schematic names}} over the xschem libraries: designs
    only, leaving out testbenches (TST_*, tst_*) and the cells' own
    schematics (a latch inside DR_3X2.sch)."""
    mods = library_modules()
    sync = {m for m, c in mods.items() if c == 'sync'}
    sym_model: dict[str, str] = {}
    for r in SCH_ROOTS:
        for s in glob.glob(r + '/**/*.sym', recursive=True):
            try:
                m = re.search(r'\bMODEL=(\w+)', Path(s).read_text(errors='replace'))
            except OSError:
                continue
            if m:
                sym_model.setdefault(Path(s).stem, m.group(1))
    users: dict[str, set[str]] = defaultdict(set)
    seen: set[str] = set()
    for r in SCH_ROOTS:
        for s in glob.glob(r + '/**/*.sch', recursive=True):
            real, name = os.path.realpath(s), Path(s).stem
            if real in seen or name.upper().startswith('TST_') \
                    or name in mods or f'DG_{name}' in mods:
                seen.add(real)
                continue
            seen.add(real)
            text = Path(s).read_text(errors='replace')
            for m in re.finditer(r'^C \{([^}]+)\}[^\n]*\{([^}]*)\}', text, re.M):
                mm = re.search(r'\bMODEL=(\w+)', m.group(2))
                model = mm.group(1) if mm else sym_model.get(Path(m.group(1)).stem)
                if model in sync:
                    users[model].add(name)
    return dict(users)
