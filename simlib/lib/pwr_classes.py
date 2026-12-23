"""Transition-class classification for async-cell power models.

One source of truth for how an (old, new) input-vector pair is mapped to a
power class of PowerConfig/<TST_CELL>/power_classes.yml. Used by
characterize_cell_power.py to calibrate each class's energy from SPICE and by
pwr_events.py to synthesize the E_* class events of a digital simulation, so
calibration and estimate can't disagree about which class a change belongs
to. See docs/Verilog_Power_Estimate.md, "Async cells: transition-class power
models".

Stdlib only, so it imports the same way from run_sim_ui.py (lib.pwr_classes)
and from the command-line scripts (lib/ on sys.path).
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Callable


def _vector(bits: dict[str, int], names: list[str]) -> int:
    v = 0
    for nm in names:
        v = (v << 1) | bits[nm]
    return v


def _bits(vec: int, names: list[str]) -> dict[str, int]:
    n = len(names)
    return {nm: (vec >> (n - 1 - k)) & 1 for k, nm in enumerate(names)}


def _pred_env(old: dict, new: dict, spec: dict) -> dict:
    """Names a class `when` predicate can use for one (old, new) pair."""
    env = {}
    for nm in old:
        env[nm + '0'] = old[nm]
        env[nm] = new[nm]
    env['d'] = sum(old[nm] != new[nm] for nm in old)
    env['rise'] = sum(new[nm] > old[nm] for nm in old)
    env['fall'] = sum(new[nm] < old[nm] for nm in old)
    for out, o in spec['outputs'].items():
        if not o.get('expr'):       # no logic expression (measured outputs only)
            continue
        v0 = int(eval(o['expr'], {'__builtins__': {}}, dict(old))) & 1
        v1 = int(eval(o['expr'], {'__builtins__': {}}, dict(new))) & 1
        env[out + '0'], env[out], env['d' + out] = v0, v1, v0 != v1
    return env


def pair_key(old: dict, new: dict) -> str:
    """'<old bits>-><new bits>', inputs in spec order (first = leftmost)."""
    return ''.join(str(old[n]) for n in old) + '->' + ''.join(str(new[n]) for n in new)


def classify(old: dict, new: dict, spec: dict) -> tuple[str | None, dict]:
    """First class whose `when` predicate holds, or whose `pairs` list holds
    this (old, new) pair (auto-generated classes use `pairs`)."""
    env = _pred_env(old, new, spec)
    if env['d'] == 0:
        return 'idle', env
    key = pair_key(old, new)
    for cls in spec['classes']:
        if 'pairs' in cls:
            if key in cls['pairs']:
                return cls['name'], env
        elif eval(cls['when'], {'__builtins__': {}}, env):
            return cls['name'], env
    return None, env


def load_cell_specs(
    power_config_root: str | Path,
    read_yml: Callable[[str], dict[str, Any] | None],
) -> dict[str, tuple[dict, Path]]:
    """{cell: (spec, path)} for every PowerConfig/*/power_classes.yml.

    A spec lives in its characterization testbench's folder (e.g.
    PowerConfig/TST_HADDRA/) and names its cell under `cell:`, so the cell ->
    spec lookup has to scan. Two specs claiming one cell is an error: which
    one calibrated _cell_capacitances.yml would be ambiguous. A variant's spec
    (another cell of the same model, `reference_testbench` set) uses the
    reference cell's classes and defines none, so it is skipped
    (docs/Library_Characterization.md, "Numbers per cell"). Cells sharing one set
    of classes (`class_mode: shared`) all carry it; the reference cell's spec,
    first in `shared_with`, is the one taken.
    """
    specs: dict[str, tuple[dict, Path]] = {}
    for path in sorted(Path(power_config_root).glob('*/power_classes.yml')):
        spec = read_yml(str(path))
        if not isinstance(spec, dict) or not spec.get('cell') or spec.get('reference_testbench'):
            continue
        if spec.get('class_mode') == 'shared' and (spec.get('shared_with') or [path.parent.name])[0] \
                != path.parent.name:
            continue
        cell = str(spec['cell'])
        if cell in specs:
            raise ValueError(
                f'two power_classes.yml specs for cell {cell}: {specs[cell][1]} and {path}')
        specs[cell] = (spec, path)
    return specs
