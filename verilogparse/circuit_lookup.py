"""circuit_lookup.py — one answer to "what is module M's circuit value?".

Used by parse_ast.infer_circuit_type() and circuit_defaults
._derive_from_children(), so a module's own value and the value its parents
derive from it come from the same place.

declared_value(M) looks, in order, at:
  1. circuit_values.yml (module -> async|sync|subcirc), the user's override;
  2. ver_lib/M.v's own `parameter circuit = "..."`;
  3. the aggregate cell libraries (std28_lib/diglib28_vl.v, then
     std28_lib/cstm_diglib28_vl.v), where every hand-written primitive declares it.

It deliberately never reads mod_modules/M.mod or CircuitLib/M.yml: those are
pipeline outputs, and a wrong value there (e.g. a submodule parsed out of an
xschem netlist that carries no `parameter circuit`) must not feed back into
the next inference.

combine(values) is the hierarchical rule: a module whose children are all
async is async; anything else -- a sync or subcirc child, or a child whose
value is unknown -- makes it subcirc (which prepare_yml/copy_mod_to_circlib
map to sync for the Swift simulator).
"""

import re
from pathlib import Path

import lib.glbls as glbls

_INSTALL_DIR = Path(glbls.INSTALL_DIR)
_CIRCUIT_VALUES_YML = _INSTALL_DIR / 'circuit_values.yml'
_AGGREGATE_FILES = (Path(glbls.libFile), _INSTALL_DIR / 'lib' / 'std28_lib' / 'cstm_diglib28_vl.v')
VALID_VALUES = ('async', 'sync', 'subcirc')

_text_cache: dict = {}
_overrides = None


def _read(path: Path) -> str:
    if path not in _text_cache:
        _text_cache[path] = path.read_text() if path.exists() else ''
    return _text_cache[path]


def _module_value(text: str, module_name: str):
    """`parameter circuit = "x"` in module_name's header within text."""
    for m in re.finditer(rf'\bmodule\s+{re.escape(module_name)}\b', text):
        cm = re.search(r'parameter\s+circuit\s*=\s*"(\w+)"', text[m.start():m.start() + 500])
        if cm:
            return cm.group(1)
    return None


def _load_overrides() -> dict:
    global _overrides
    if _overrides is None:
        data = glbls.rd_yml(str(_CIRCUIT_VALUES_YML)) if _CIRCUIT_VALUES_YML.exists() else None
        _overrides = {k: v for k, v in (data or {}).items() if v in VALID_VALUES}
    return _overrides


def declared_value(module_name: str):
    """The circuit value module_name is declared with anywhere upstream of
    the parser, or None if it isn't declared anywhere."""
    value = _load_overrides().get(module_name)
    if value:
        return value
    value = _module_value(_read(Path(glbls.ver_lib) / f'{module_name}.v'), module_name)
    if value in VALID_VALUES:
        return value
    for agg in _AGGREGATE_FILES:
        value = _module_value(_read(agg), module_name)
        if value in VALID_VALUES:
            return value
    return None


def combine(values) -> str:
    """async only if every child is known to be async; otherwise subcirc."""
    values = list(values)
    if values and all(v == 'async' for v in values):
        return 'async'
    return 'subcirc'
