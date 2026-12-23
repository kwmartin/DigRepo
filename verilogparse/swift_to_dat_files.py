"""swift_to_dat_files.py — Convert Swift's own Map.json/Chngs.json simulation dump to
the dat_files.yml + per-signal .dat format that wave_view.py's own
load_waveforms.load_dat_files() already reads (the same format vcd_to_dat_files.py
produces from an iVerilog VCD), so wave_view.py can display either simulator's
results identically.

Usage (library):
    from swift_to_dat_files import convert
    convert(dump_dir, module_name, specs_path, out_dir)

Usage (CLI):
    vy swift_to_dat_files.py <dump_dir> <module_name> <specs_path> <out_dir>

Signal selection mirrors wave_display.py's _collect_all_signals(): the spec's
Clock -> TimeSpcs -> SaveNds entries, in that order, plus any extra
selected_signals paths (e.g. from run_sim_ui.py's Verilog-hierarchy node picker).
Signal names/values themselves come from Chngs.yml (a flat list of {circIndxs,
nodeIndx, value, updTm, nbits, capac}); the circuit hierarchy needed to resolve a
spec name to a (circIndxs, nodeIndx) pair comes from Map.yml.

updTm timestamps in Chngs.yml are raw integer ticks in the exact same units as the
spec's PER constant -- no hidden tick multiplier (see Sim.swift's
parseTimeExpression/genClkChngs/simCircuit). Since this codebase's convention is
that PER is in picoseconds (the testbench `timescale 1ps/1fs`, same convention
vcd_to_dat_files.py uses for FinishTime), a raw updTm tick is simply 1ps -- the same
1e-12 conversion applied per-tick here instead of once for FinishTime.
"""

import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

_SCRIPT_DIR = Path(__file__).resolve().parent
_LIB_DIR    = str(_SCRIPT_DIR / 'lib') + '/'
if _LIB_DIR not in sys.path:
    sys.path.insert(0, _LIB_DIR)

from glbls import rd_yml, wrt_yml

CircKey = Tuple[int, ...]


def _spec_int(value) -> int:
    """A spec value as an integer: 5, '5', '0x20010000' or '0b101'."""
    try:
        return int(value)
    except ValueError:
        return int(value, 0)


def _is_power_rail(name: str) -> bool:
    """True for VDD/VSS power rails that should never be auto-displayed."""
    n = name.rsplit('.', 1)[-1].lower()
    return n.startswith('vd') or n.startswith('vs')


def _build_hierarchy(map_data: dict) -> Dict[CircKey, dict]:
    """Build a dict keyed by CircKey (a circIndxs tuple) with name/module/
    node_names/node_nbits/children -- mirrors wave_display.py's _build_hierarchy()."""
    nodes: Dict[CircKey, dict] = {}
    for module, info in map_data.items():
        raw_nodes = info.get('nodes', [])
        node_names: List[str] = []
        node_nbits: List[int] = []
        for n in raw_nodes:
            if isinstance(n, dict):
                node_names.append(str(n.get('name', '')))
                node_nbits.append(int(n.get('nbits', 1)))
            else:
                node_names.append(str(n))
                node_nbits.append(1)
        for inst in info.get('instances', []):
            key: CircKey = tuple(inst['circIndxs'])
            nodes[key] = {
                'name': inst['name'], 'module': module,
                'node_names': node_names, 'node_nbits': node_nbits, 'children': [],
            }
    for key in nodes:
        if len(key) > 1:
            parent = key[:-1]
            if parent in nodes:
                nodes[parent]['children'].append(key)
    for entry in nodes.values():
        entry['children'].sort()
    return nodes


def _build_constants_map(constants) -> Dict[str, float]:
    out: Dict[str, float] = {}
    if isinstance(constants, dict):
        items = constants.items()
    elif isinstance(constants, list):
        items = [(item[0], item[1]) for item in constants
                 if isinstance(item, (list, tuple)) and len(item) == 2]
    else:
        items = []
    for k, v in items:
        try:
            out[str(k)] = float(v)
        except (TypeError, ValueError):
            pass
    return out


def _expr_to_abs(value, constants: Dict[str, float]) -> float:
    """Resolve a spec time expression (e.g. '64*PER') to a plain raw-unit number."""
    if isinstance(value, (int, float)):
        return float(value)
    s = str(value).strip()
    if s in constants:
        return float(constants[s])
    try:
        return float(s)
    except ValueError:
        pass
    m = re.fullmatch(r'([+-]?\d+(\.\d+)?)\s*\*\s*([A-Za-z_]\w*)', s)
    if m and m.group(3) in constants:
        return float(m.group(1)) * constants[m.group(3)]
    raise ValueError(f'unsupported expression {value!r}')


def _is_time_zero(value, constants: Optional[Dict[str, float]]) -> bool:
    """Return True if a raw spec time expression evaluates to <= 0."""
    if isinstance(value, (int, float)):
        return float(value) <= 0
    s = str(value).strip()
    if s in (constants or {}):
        return constants[s] <= 0
    try:
        return float(s) <= 0
    except ValueError:
        pass
    m = re.fullmatch(r'([+-]?\d+(\.\d+)?)\s*\*\s*([A-Za-z_]\w*)', s)
    if m and m.group(3) in (constants or {}):
        return (float(m.group(1)) * constants[m.group(3)]) <= 0
    return False


def _collect_signals(hierarchy: Dict[CircKey, dict], chngs: list, spec: dict,
                      module_name: str = '',
                      selected_signals: Optional[List[str]] = None,
                      constants: Optional[Dict[str, float]] = None) -> Dict[str, dict]:
    """Collect the same signal set wave_display.py's _collect_all_signals() would --
    Clock -> TimeSpcs -> SaveNds -> extra selected_signals -- keyed by a
    root-prefixed display name, each mapping to {nbits, changes:[[updTm,value],...]}.

    Explicit time-0 values from the spec (Clock initVal / TimeSpcs tm<=0) are used
    as the signal's initial value even when the Swift simulator's Chngs.yml does
    not record a change at t=0 because the node already held that value.
    """
    if not hierarchy:
        return {}

    root_key  = min(hierarchy, key=len)
    root_name = hierarchy[root_key]['name']

    # ---- derive explicit initial values from the spec -----------------
    # Full root-prefixed names (matches Clock/TimeSpcs output) and leaf names
    # (used for selected hierarchical signals that are wired to a top-level port).
    init_values: Dict[str, int] = {}
    init_by_leaf: Dict[str, int] = {}
    for clk in spec.get('Clock', []):
        if isinstance(clk, dict):
            nm = str(clk.get('clkNm', 'CLK'))
            val = _spec_int(clk.get('initVal', 0))
            init_values[root_name + '.' + nm] = val
            init_by_leaf[nm] = val

    for entry in spec.get('TimeSpcs', []):
        if isinstance(entry, (list, tuple)) and len(entry) >= 2:
            # flat [NAME, value] format is implicitly at time 0
            nm = str(entry[0])
            val = _spec_int(entry[1])
            init_values[root_name + '.' + nm] = val
            init_by_leaf[nm] = val
            continue
        if not isinstance(entry, dict):
            continue
        if not _is_time_zero(entry.get('tm', 0), constants):
            continue
        for item in entry.get('vls', []):
            if isinstance(item, (list, tuple)) and len(item) >= 2:
                nm = str(item[0])
                val = _spec_int(item[1])
                init_values[root_name + '.' + nm] = val
                init_by_leaf[nm] = val

    if not chngs:
        return {}

    chngs_index: Dict[tuple, dict] = {}
    for chng in chngs:
        k = (tuple(chng['circIndxs']), chng['nodeIndx'])
        if k not in chngs_index:
            chngs_index[k] = {'nbits': chng.get('nbits', 1), 'changes': []}
        chngs_index[k]['changes'].append([chng['updTm'], chng['value']])

    root_nodes: List[str] = hierarchy[root_key]['node_names']

    def _short(name: str) -> Optional[Tuple[CircKey, int]]:
        if name in root_nodes:
            return (root_key, root_nodes.index(name))
        return None

    def _path(full_name: str) -> Optional[Tuple[CircKey, int]]:
        parts = full_name.split('.')
        # Strip a Swift-native "<root_name>." prefix (e.g. "Top.foo"), or --
        # for names coming from run_sim_ui.py's Verilog-hierarchy node picker
        # (verilog_display_nodes.yml), which uses the iVerilog VCD scope
        # convention -- a "TB_<module>.<module>." testbench-wrapper prefix
        # (e.g. "TB_TST_ACCUM3.TST_ACCUM3.ACCM0.ADDR0R.A"). Swift's own
        # hierarchy has no such wrapper (its root already IS the DUT), so
        # both prefix segments are dropped before walking the hierarchy.
        if module_name and len(parts) >= 2 \
                and parts[0] == f'TB_{module_name}' and parts[1] == module_name:
            parts = parts[2:]
        elif module_name and parts and parts[0] == module_name:
            parts = parts[1:]
        elif parts and parts[0] == root_name:
            parts = parts[1:]
        if not parts:
            return None
        current = root_key
        while len(parts) > 1:
            for child_key in hierarchy[current]['children']:
                if hierarchy[child_key]['name'] == parts[0]:
                    current = child_key
                    parts = parts[1:]
                    break
            else:
                return None
        node_names = hierarchy[current]['node_names']
        if parts[0] in node_names:
            return (current, node_names.index(parts[0]))
        return None

    ordered: List[str] = []
    name_to_ck: Dict[str, Tuple[CircKey, int]] = {}
    seen_names: Set[str] = set()
    seen_ck: Set[Tuple[CircKey, int]] = set()

    def _add(display_name: str, key: CircKey, idx: int):
        ck = (key, idx)
        if display_name not in seen_names and ck not in seen_ck \
                and not _is_power_rail(display_name):
            ordered.append(display_name)
            name_to_ck[display_name] = ck
            seen_names.add(display_name)
            seen_ck.add(ck)

    clk_names: Set[str] = set()
    for clk in spec.get('Clock', []):
        if isinstance(clk, dict):
            nm = str(clk.get('clkNm', 'CLK'))
            clk_names.add(nm)
            r = _short(nm)
            if r:
                _add(root_name + '.' + nm, r[0], r[1])

    ts_seen: Set[str] = set()
    for entry in spec.get('TimeSpcs', []):
        if isinstance(entry, (list, tuple)) and len(entry) >= 1:
            nm = str(entry[0])
            if nm not in clk_names and nm not in ts_seen:
                ts_seen.add(nm)
                r = _short(nm)
                if r:
                    _add(root_name + '.' + nm, r[0], r[1])
            continue
        if not isinstance(entry, dict):
            continue
        for item in entry.get('vls', []):
            if isinstance(item, (list, tuple)) and len(item) >= 2:
                nm = str(item[0])
                if nm in clk_names or nm in ts_seen:
                    continue
                ts_seen.add(nm)
                r = _short(nm)
                if r:
                    _add(root_name + '.' + nm, r[0], r[1])

    for nd in spec.get('SaveNds', []):
        full_name = nd.get('name', '') if isinstance(nd, dict) else str(nd)
        if not full_name:
            continue
        r = _path(full_name)
        if r is None:
            prefixed = root_name + '.' + full_name
            r = _path(prefixed)
            if r:
                full_name = prefixed
        if r:
            _add(full_name, r[0], r[1])

    for full_name in (selected_signals or []):
        r = _path(full_name)
        if r is None:
            prefixed = root_name + '.' + full_name
            r = _path(prefixed)
            if r:
                full_name = prefixed
        if r:
            _add(full_name, r[0], r[1])

    signals: Dict[str, dict] = {}
    for name in ordered:
        ck = name_to_ck[name]
        if ck in chngs_index:
            signals[name] = chngs_index[ck]
        else:
            key, idx = ck
            node_nbits = hierarchy.get(key, {}).get('node_nbits', [])
            nbits = node_nbits[idx] if idx < len(node_nbits) else 1
            default_val = init_values.get(name, 0)
            signals[name] = {'nbits': nbits, 'changes': [[0, default_val]]}

    # Apply spec-derived initial values when Chngs.yml has no t=0 record.
    # For explicitly-selected hierarchical signals, also allow a leaf-name match
    # (e.g. TB_TST_DER_3X2.TST_DER_3X2.DE1.D shares its initial value with Top.D).
    #
    # For signals with no spec time-0 entry at all, still prepend a default t=0
    # sample of 0. The Swift simulator only logs a change when a value transitions,
    # so a scalar whose first logged event is "value 1 at time T" would otherwise
    # be interpreted as starting at 1. A default 0 initial value matches Verilog's
       # default register initialization and the user's explicit initial blocks.
    for name, info in signals.items():
        init_val = init_values.get(name)
        if init_val is None:
            leaf = name.rsplit('.', 1)[-1]
            init_val = init_by_leaf.get(leaf)
        if init_val is None:
            init_val = 0
        chgs = sorted(info.get('changes', []), key=lambda tv: tv[0])
        if not chgs:
            info['changes'] = [[0, init_val]]
            continue
        if chgs[0][0] > 0:
            chgs.insert(0, [0, init_val])
        elif chgs[0][0] == 0 and chgs[0][1] != init_val:
            chgs[0][1] = init_val
        info['changes'] = chgs

    return signals


def _write_stamp(out_dir: Path, chngs_path: Path, specs_path: str) -> None:
    """Write <out_dir>/catalog.json with only the record of what these waveforms were made from (Swift's
    Chngs.json, the specs, the netlist), which wave_view.stale_data_reason compares with the files as they
    are now. Written last; it lists no signals, so out_dir must not be a folder of vcd_to_dat_files."""
    from vcd_to_dat_files import CATALOG_FILE, _catalog_stamp
    tmp = out_dir / 'catalog.tmp'
    tmp.write_text(json.dumps({'stamp': _catalog_stamp(str(chngs_path), specs_path)}))
    tmp.replace(out_dir / CATALOG_FILE)


def convert(dump_dir: str, module_name: str, specs_path: str, out_dir: str,
            selected_signals: Optional[List[str]] = None) -> Path:
    """Convert Swift's <dump_dir>/<module_name>Map.yml + Chngs.yml into
    <out_dir>/dat_files.yml + digital/*.dat + catalog.json (_write_stamp).

    selected_signals: extra node paths (any hierarchy depth) to include beyond the
    spec's Clock/TimeSpcs/SaveNds entries -- e.g. from run_sim_ui.py's
    Verilog-hierarchy node picker. Names that don't resolve are silently skipped.

    Returns the written dat_files.yml path.
    """
    out_dir_p   = Path(out_dir)
    digital_dir = out_dir_p / 'digital'
    digital_dir.mkdir(parents=True, exist_ok=True)

    dump_dir_p = Path(dump_dir)
    # Swift writes these as JSON now (saveDefMap/saveNodeChngs in
    # WaveDisplay.swift) -- large Chngs dumps were dominated by YAML
    # round-trip cost; see run_sim_ui.py's "Write Yaml" action for an
    # on-demand human-readable export.
    with open(dump_dir_p / f'{module_name}Map.json') as f:
        map_data = json.load(f) or {}
    with open(dump_dir_p / f'{module_name}Chngs.json') as f:
        chngs = json.load(f) or []
    hierarchy  = _build_hierarchy(map_data)

    spec      = rd_yml(specs_path) or {}
    constants = _build_constants_map(spec.get('Constants'))
    per_raw   = constants.get('PER', 1000.0)
    per_s     = per_raw * 1e-12  # specs PER is in ps (testbench `timescale 1ps/1fs`)

    finish_expr = spec.get('FinishTime', '64*PER')
    try:
        finish_s = _expr_to_abs(finish_expr, constants) * 1e-12
    except ValueError:
        finish_s = per_s * 64

    signals = _collect_signals(hierarchy, chngs, spec, module_name,
                                selected_signals, constants)

    digital_entries = []
    used_fnames: set[str] = set()
    for name, info in signals.items():  # already in display order
        nbits = info.get('nbits', 1)
        chgs  = sorted(info.get('changes', []), key=lambda tv: tv[0])
        if not chgs:
            continue
        fname = re.sub(r'\W+', '_', name).strip('_').lower()
        # X.SA and X.SA_ give the same name: number the later one, else its file
        # overwrites the first one's (as in vcd_to_dat_files, 2026-11-14).
        base, k = fname, 2
        while fname in used_fnames:
            fname, k = f'{base}__{k}', k + 1
        used_fnames.add(fname)

        if nbits > 1:
            # Bus: record the actual value at each change, deduped -- same
            # value-point convention vcd_to_dat_files.py uses for bus signals.
            values_s: list[tuple[float, int]] = []
            prev_val = None
            for tick, val in chgs:
                if val != prev_val:
                    values_s.append((tick * 1e-12, val))
                    prev_val = val
            with open(digital_dir / f'{fname}.dat', 'w') as fh:
                for t, v in values_s:
                    fh.write(f'{t:.9e} {v}\n')
            digital_entries.append({'label': name, 'file': fname, 'nbits': nbits})
        else:
            init_val = chgs[0][1]
            transitions_s: list[float] = []
            prev_val = init_val
            for tick, val in chgs:
                if val != prev_val:
                    transitions_s.append(tick * 1e-12)
                    prev_val = val
            with open(digital_dir / f'{fname}.dat', 'w') as fh:
                for t in transitions_s:
                    fh.write(f'{t:.9e}\n')
            digital_entries.append({'label': name, 'file': fname, 'init': init_val})

    dat_yml = {
        'period_s': per_s,
        'finish_s': finish_s,
        'digital':  digital_entries,
        'analog':   [],
    }
    dat_yml_path = out_dir_p / 'dat_files.yml'
    wrt_yml(str(dat_yml_path), dat_yml)
    _write_stamp(out_dir_p, dump_dir_p / f'{module_name}Chngs.json', specs_path)
    return dat_yml_path


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('dump_dir')
    ap.add_argument('module_name')
    ap.add_argument('specs_path')
    ap.add_argument('out_dir')
    args = ap.parse_args()
    result = convert(args.dump_dir, args.module_name, args.specs_path, args.out_dir)
    print(f'[swift_to_dat_files] Wrote {result}')
