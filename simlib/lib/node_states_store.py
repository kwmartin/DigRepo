"""Load and save the per-machine Save/Display node states (git-ignored).

File: lib/node_states_persist.json
    {"version": 2,
     "gates": {GATE: {INST_PATH: {NODE: {"save": bool, "display": bool}}}}}
GATE is '<top name>:<kind>' (e.g. 'TST_CNTRM8:spice'); INST_PATH is the
hierarchy path ('xdut.x1.x2'); NODE a node of that instance.

Only states that differ from the default are stored. The default (see
sim_common._init_states_recursive) is save=False (save=True before
2026-12-11), and display=True only for an output port of the top level. A node
missing from the file has its default.

In memory (glbls.node_states_persist) the states keep their old shape:
    {GATE: {(INST_PATH, NODE): {"save": bool, "display": bool}}}

Before 2026-12-11 the states were written as Python source,
lib/node_states_persist.py, holding every node: it reached 729 MB
(TST_CNTRM8, 7.3 million nodes) and compiling it on import took ~40 GB of
RAM, freezing the machine. load_node_states() converts that file once, with a
text scan that never compiles it, and renames it to node_states_persist.py.old.
"""
import json
import os
import re
from pathlib import Path

_LIB_DIR = Path(__file__).resolve().parent
JSON_PATH = _LIB_DIR / 'node_states_persist.json'
_OLD_PY_PATH = _LIB_DIR / 'node_states_persist.py'

# Old file: node_states_persist = {'GATE': {('INST', 'NODE'): {'save': B, 'display': B}, ...}, ...}
_OLD_GATE_RE = re.compile(r"(?:node_states_persist = \{|\}, )'([^']+)': \{")
_OLD_ENTRY_RE = re.compile(
    r"\('([^']*)', '([^']*)'\): \{'save': (True|False), 'display': (True|False)\}")


def _from_json(data: dict) -> dict:
    out = {}
    for gate, by_path in data.get('gates', {}).items():
        out[gate] = {(path, node): {'save': bool(st['save']), 'display': bool(st['display'])}
                     for path, nodes in by_path.items() for node, st in nodes.items()}
    return out


def _migrate_old_py() -> dict:
    """Convert the old Python-source file without compiling it. Keeps every
    state that can differ from the default: save=False, display=True, and all
    states of the top level (whose output ports default to display=True).
    Positional keys such as (0,), from an older format, were already stale
    and are dropped."""
    text = _OLD_PY_PATH.read_text(encoding='utf-8')
    starts = [(m.group(1), m.end()) for m in _OLD_GATE_RE.finditer(text)]
    persist: dict = {}
    for i, (gate, pos) in enumerate(starts):
        end = starts[i + 1][1] if i + 1 < len(starts) else len(text)
        kept = {}
        for m in _OLD_ENTRY_RE.finditer(text, pos, end):
            path, node, save, display = m.groups()
            save, display = save == 'True', display == 'True'
            if not save or display or '.' not in path:
                kept[(path, node)] = {'save': save, 'display': display}
        persist[gate] = kept
    return persist


def save_node_states(persist: dict) -> None:
    """Write {GATE: {(INST_PATH, NODE): state}} (already reduced to the
    non-default states) to lib/node_states_persist.json, atomically."""
    gates: dict = {}
    for gate, states in persist.items():
        by_path = gates.setdefault(gate, {})
        for key, st in states.items():
            if len(key) != 2:          # stale positional key from an older format
                continue
            path, node = key
            by_path.setdefault(path, {})[node] = {'save': bool(st['save']),
                                                  'display': bool(st['display'])}
    tmp = JSON_PATH.with_suffix('.json.tmp')
    tmp.write_text(json.dumps({'version': 2, 'gates': gates}, indent=1) + '\n', encoding='utf-8')
    os.replace(tmp, JSON_PATH)


def load_node_states() -> dict:
    """Return {GATE: {(INST_PATH, NODE): state}} from lib/node_states_persist.json;
    on first use, convert the old lib/node_states_persist.py (see module doc)."""
    if JSON_PATH.exists():
        try:
            return _from_json(json.loads(JSON_PATH.read_text(encoding='utf-8')))
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            print(f'[node_states] {JSON_PATH} unreadable ({exc}); using defaults')
            return {}
    if _OLD_PY_PATH.exists():
        try:                     # another process may be converting it at the same time
            persist = _migrate_old_py()
            save_node_states(persist)
            os.replace(_OLD_PY_PATH, _OLD_PY_PATH.with_suffix('.py.old'))
        except FileNotFoundError:
            return load_node_states() if JSON_PATH.exists() else {}
        n = sum(len(v) for v in persist.values())
        print(f'[node_states] converted {_OLD_PY_PATH.name} to {JSON_PATH.name}: '
              f'{len(persist)} gates, {n} non-default states kept; old file renamed '
              f'{_OLD_PY_PATH.name}.old')
        return persist
    return {}
