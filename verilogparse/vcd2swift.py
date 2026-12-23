"""vcd2swift.py — Convert iVerilog VCD output to wave_display.py data files.

Generates {circuit_name}Map.json and {circuit_name}Chngs.json in dumpDir,
using CircuitLib for module hierarchy/port info and its own VCD reader (build_chngs).
JSON, not YAML, because Chngs can run into the tens of thousands of events
and the YAML round-trip dominates runtime at that size -- see the write
site below for the human-readable-YAML-on-demand alternative.

Usage:
    vy vcd2swift.py <vcd_path> <module_name> <circuit_name> <per_value>

    module_name:  DUT module type (e.g. DVDR4)
    circuit_name: top-level VCD scope name (e.g. TB_DVDR4)
    per_value:    clock period in VCD time units (used to normalize timestamps)
"""

import json
import sys
import os
from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent
_LIB_DIR    = str(_SCRIPT_DIR / 'lib') + '/'
if _LIB_DIR not in sys.path:
    sys.path.insert(0, _LIB_DIR)

import glbls
from glbls import rd_yml, wrt_yml

import re


# ── CircuitLib helpers ──────────────────────────────────────────────────────

def _extract_int(val):
    """Return integer from a plain int or a {kind: int, value: N} dict."""
    if isinstance(val, int):
        return val
    if isinstance(val, dict) and val.get('kind') == 'int':
        try:
            return int(val['value'])
        except (KeyError, TypeError, ValueError):
            pass
    return None


def _nbits_from_width(width):
    """Extract nbits from a CircuitLib io_port width field ([hi, lo])."""
    if not width or not isinstance(width, list) or len(width) != 2:
        return 1
    hi = _extract_int(width[0])
    lo = _extract_int(width[1])
    if hi is not None and lo is not None:
        return max(1, hi - lo + 1)
    return 1  # parametric width — fall back to 1


def _nodes_from_io_ports(io_ports):
    """Return [(name, nbits)] from a CircuitLib io_ports list."""
    nodes = []
    for port in (io_ports or []):
        if not isinstance(port, dict):
            continue
        name = port.get('name', '')
        if not name:
            continue
        nbits = _nbits_from_width(port.get('width'))
        nodes.append((name, nbits))
    return nodes


# 'subcirc': an instance whose .circuit(...) override is "subcirc" (a
# composite built of flip-flops, e.g. TST_CNTRM8's CNTRM8). Without it the
# Map stopped at that instance and every event below it was dropped.
INSTANCE_BLOCK_KINDS = {'instance', 'async', 'sync', 'subcirc'}


def _instances_from_behav_blcks(behav_blcks):
    """Return [(inst_name, module_type)] for all instance entries in behav_blcks.

    CircuitLib YAML may represent instances as kind='instance', kind='async',
    or kind='sync' depending on the netlisting source. All three are
    hierarchical instances that should appear in the scope tree.
    """
    result = []
    for blk in (behav_blcks or []):
        if isinstance(blk, dict) and blk.get('kind') in INSTANCE_BLOCK_KINDS:
            inst_name   = blk.get('name', '')
            module_type = blk.get('module', '')
            if inst_name and module_type:
                result.append((inst_name, module_type))
    return result


def _nodes_for_map(nodes):
    """Convert [(name, nbits)] → Map.yml node list (str or {name, nbits} dict)."""
    result = []
    for name, nbits in nodes:
        result.append({'name': name, 'nbits': nbits} if nbits > 1 else name)
    return result


def build_node_index_map(circ_data):
    """Build a node-name -> index map matching Swift's toNodesArryVal().

    Order:
      1. io_ports in document order.
      2. Reg/Wire declarations in document order; if a name already exists
         from io_ports its index is unchanged.
      3. VDD and VSS appended only if absent.
    """
    node_map = {}

    # 1. IO ports.
    for port in circ_data.get('io_ports', []) or []:
        if not isinstance(port, dict):
            continue
        name = port.get('name', '')
        if name and name not in node_map:
            node_map[name] = len(node_map)

    # 2. Declarations.
    for group in circ_data.get('decls', []) or []:
        if not isinstance(group, list):
            continue
        for decl in group:
            if not isinstance(decl, dict):
                continue
            kind = decl.get('kind', '')
            if kind not in ('Reg', 'Wire'):
                continue
            name = decl.get('name', '')
            if not name:
                continue
            if name in node_map:
                continue
            node_map[name] = len(node_map)

    # 3. Implicit power rails.
    for supply in ('VDD', 'VSS'):
        if supply not in node_map:
            node_map[supply] = len(node_map)

    return node_map

# ── Map.yml builder ─────────────────────────────────────────────────────────

def _dfs(module_type, parent_circIndxs, parent_scope_path,
         map_data, circ_index, visited, cells):
    """Recursive DFS through CircuitLib to populate map_data and circ_index.
    cells: {module type: (node_map, instances), or None}, filled here, so that a cell's file is
    read once and not once per instance (2,592 times for DG_AND2_2X1 in TST_LDI_RSNTR4, 2026-12-22)."""
    circ_file = glbls.twos_cmplt_dir + module_type + '.yml'
    if module_type not in cells:
        circ_data = rd_yml(circ_file)
        cells[module_type] = None if circ_data is None else (
            build_node_index_map(circ_data), _instances_from_behav_blcks(circ_data.get('behav_blcks', [])))
    if cells[module_type] is None:
        print(f'[vcd2swift] WARNING: {module_type} not in CircuitLib ({circ_file}), skipping')
        return

    node_map, instances = cells[module_type]
    node_map  = dict(node_map)         # its own copy: the VCD may add nodes to one instance
    nodes     = [(name, 1) for name in node_map.keys()]
    inst_name = parent_scope_path[-1]  # instance name = last element of path

    # circ_index entry for VCD matching
    circ_index[parent_scope_path] = {
        'circIndxs': parent_circIndxs,
        'nodes':     nodes,          # [(name, nbits)] for nodeIndx lookup
        'node_map':  node_map,       # name -> Swift/CircuitLib node index
    }

    # map_data entry grouped by module type
    if module_type not in map_data:
        map_data[module_type] = {
            'instances': [],
            'nodes':     _nodes_for_map(nodes),
        }
    map_data[module_type]['instances'].append({
        'circIndxs': list(parent_circIndxs),
        'name':      inst_name,
    })

    if module_type in visited:
        return
    visited = visited | {module_type}

    for i, (sub_inst, sub_type) in enumerate(instances):
        _dfs(sub_type,
             parent_circIndxs + (i,),
             parent_scope_path + (sub_inst,),
             map_data, circ_index, visited, cells)


def build_map(module_name, circuit_name):
    """Build Map.yml data and circ_index from CircuitLib.

    module_name:  DUT module type (e.g. 'DVDR4')
    circuit_name: TB module name  (e.g. 'TB_DVDR4')

    Returns (map_data, circ_index) where:
      map_data    → serialised as *Map.yml
      circ_index  → {scope_path_tuple: {'circIndxs': tuple, 'nodes': [(name, nbits)]}}
    """
    circ_file = glbls.twos_cmplt_dir + module_name + '.yml'
    circ_data = rd_yml(circ_file)
    if circ_data is None:
        raise RuntimeError(
            f'[vcd2swift] DUT module {module_name} not found in CircuitLib: {circ_file}\n'
            f'  Run: vy update_unl.py <path/to/{module_name}.v>'
        )

    dut_nodes = _nodes_from_io_ports(circ_data.get('io_ports', []))

    map_data  = {}
    circ_index = {}

    # TB scope at circIndxs (0,) — its visible signals are the DUT's ports
    tb_scope  = (circuit_name,)
    map_data[circuit_name] = {
        'instances': [{'circIndxs': [0], 'name': circuit_name}],
        'nodes':     _nodes_for_map(dut_nodes),
    }
    tb_node_map = {name: i for i, (name, _) in enumerate(dut_nodes)}
    circ_index[tb_scope] = {
        'circIndxs': (0,),
        'nodes':     dut_nodes,
        'node_map':  tb_node_map,
    }

    # DUT instance at circIndxs (0, 0).
    # gen_verilog_tb.py instantiates the DUT with the same name as the module type.
    dut_scope = (circuit_name, module_name)
    _dfs(module_name, (0, 0), dut_scope, map_data, circ_index, set(), {})

    return map_data, circ_index


# ── VCD parser / Chngs.yml builder ──────────────────────────────────────────

# Picoseconds per VCD time unit for each timescale unit string.
_UNIT_TO_PS = {
    'fs': 0.001, 'ps': 1.0, 'ns': 1_000.0,
    'us': 1_000_000.0, 'ms': 1_000_000_000.0, 's': 1e12,
}


def _compact_add(compact, id_code, upd_tm, val):
    """One VCD change, once (not once per scope as in chngs): signal number, time, value."""
    n = compact['sig_of'].get(id_code)
    if n is None:
        n = compact['sig_of'][id_code] = len(compact['ids'])
        compact['ids'].append(id_code)
    compact['sig'].append(n)
    compact['t'].append(upd_tm)
    compact['val'].append(val)


def write_compact(path, compact):
    """<circuit>Chngs.npz (designer 2026-12-01, SimLib power speed-up): the same events as Chngs.json,
    ~10x smaller and loaded in a fraction of the time. Arrays: sig (int32, signal number per change),
    t (float64, updTm in PER), val (int64; 0 where the value needs more than 63 bits), big_idx (int64)
    and big_val (decimal strings): those values, by change number (TST_LDI_RSNTR3: 144 of 8.4 M, e.g. a
    recorder's file-name register; one string array for all values was 3.9 GB), ids (str, the VCD id_code
    of each signal), occ (one JSON string: per signal, its [circIndxs, nodeIndx, nbits] occurrences in
    Chngs.json order). Chngs.json's events are, change by change in file order, one dict per occurrence
    of the change's signal, with capac 0."""
    import numpy as np
    lim = 1 << 63
    big = [(i, v) for i, v in enumerate(compact['val']) if not -lim <= v < lim]
    vals = compact['val']
    if big:
        vals = list(vals)
        for i, _v in big:
            vals[i] = 0
    val = np.array(vals, dtype=np.int64)
    big_idx = np.array([i for i, _v in big], dtype=np.int64)
    big_val = np.array([str(v) for _i, v in big] or [''])[:len(big)]
    occ = [[[list(r['circIndxs']), r['nodeIndx'], r['nbits']] for r in compact['entries'][i]]
           for i in compact['ids']]
    tmp = path + '.tmp.npz'
    np.savez(tmp, sig=np.array(compact['sig'], dtype=np.int32), t=np.array(compact['t'], dtype=np.float64),
             val=val, big_idx=big_idx, big_val=big_val, ids=np.array(compact['ids']),
             occ=np.array(json.dumps(occ)))
    os.replace(tmp, path)


def _write_json_list(path, items, chunk=200_000):
    """The same bytes as json.dump(items, f), about 10x faster: json.dump encodes in pure Python
    (303 of the 437 s, profiled, of TST_LDI_RSNTR3's 10.9 M-event Chngs.json, designer 2026-12-01),
    json.dumps uses the C encoder; done in chunks so the whole 1.4 GB string is never in memory."""
    with open(path, 'w') as f:
        f.write('[')
        for i in range(0, len(items), chunk):
            if i:
                f.write(', ')
            f.write(json.dumps(items[i:i + chunk])[1:-1])
        f.write(']')


def _index_var(circ_index, id_to_entries, seen_entries, scope_path, id_code, size, reference):
    """One $var of the VCD header: the (circIndxs, nodeIndx, nbits) it is in the change list, appended to
    id_to_entries[id_code] once per (scope, node). A node not in CircuitLib (internal, testbench) is added to its
    scope's entry. Shared by build_chngs and index_counts, so both name a signal's scopes the same way, in the
    same order."""
    entry = circ_index.get(scope_path)
    if entry is None:
        return
    node_map = entry.get('node_map', {})
    node_idx = node_map.get(reference)
    if node_idx is None:
        node_idx = len(entry['nodes'])
        entry['nodes'].append((reference, size))
        node_map[reference] = node_idx
    rec = {'circIndxs': entry['circIndxs'], 'nodeIndx': node_idx, 'nbits': size}
    if id_code not in id_to_entries:
        id_to_entries[id_code] = []
    key = (id_code, entry['circIndxs'], node_idx)
    if key not in seen_entries:
        seen_entries.add(key)
        id_to_entries[id_code].append(rec)


def _reconcile_map(map_data, circ_index):
    """Copy the internal nodes found in the VCD header (circ_index) into map_data."""
    circIndxs_to_module = {}
    for mod_type, mod_entry in map_data.items():
        for inst in mod_entry['instances']:
            circIndxs_to_module[tuple(inst['circIndxs'])] = mod_type
    for idx_entry in circ_index.values():
        mod_type = circIndxs_to_module.get(idx_entry['circIndxs'])
        if mod_type is None:
            continue
        existing = map_data[mod_type]['nodes']
        existing_names = {(n['name'] if isinstance(n, dict) else n) for n in existing}
        for name, nbits in idx_entry['nodes']:
            if name not in existing_names:
                existing.append({'name': name, 'nbits': nbits} if nbits > 1 else name)
                existing_names.add(name)


def index_counts(count_dir, module_name, circuit_name, dump_dir):
    """The counts of a run counted during the simulation (Rust vcd_count, folder count_dir; SimLib
    docs/Power_Estimation.md, plan i-would-like-to-sorted-cupcake): write <circuit>Map.json, as convert() does,
    and count_dir/occ.json: per counted signal (in header order), its [circIndxs, nodeIndx, nbits] occurrences in
    the change list's order (the $var lines replayed through _index_var, as build_chngs does). Seconds."""
    import pathlib
    count_dir = pathlib.Path(count_dir)
    header = json.loads((count_dir / 'header.json').read_text())
    map_data, circ_index = build_map(module_name, circuit_name)
    id_to_entries, seen = {}, set()
    for scope, s, size, ref in header['vars']:
        _index_var(circ_index, id_to_entries, seen, tuple(scope), header['signals'][s][0], size, ref)
    _reconcile_map(map_data, circ_index)
    occ = [[[list(r['circIndxs']), r['nodeIndx'], r['nbits']] for r in id_to_entries.get(code, [])]
           for code, _w, _b in header['signals']]
    map_path = dump_dir + circuit_name + 'Map.json'
    with open(map_path, 'w') as f:
        json.dump(map_data, f)
    tmp = count_dir / 'occ.json.tmp'
    tmp.write_text(json.dumps(occ))
    os.replace(tmp, count_dir / 'occ.json')
    print(f'[vcd2swift] Wrote {map_path} and {count_dir / "occ.json"}')
    return map_path


def build_chngs(vcd_path, circ_index, per_value_ps, compact=None):
    """Parse VCD and return list of change dicts for *Chngs.yml.
    compact (optional, a dict): also filled with each change once, for write_compact().

    per_value_ps: clock period in picoseconds (matches the TB's \\`timescale 1ps unit).
    The VCD $timescale is parsed to compute the correct tick→period-unit conversion.

    A VCD id_code can appear in multiple scopes (shared net). Each scope where the
    signal is a known port gets its own entry in Chngs.yml, so the user can view the
    signal at any level of the hierarchy.
    """
    id_to_entries   = {}   # vcd id_code → list of {circIndxs, nodeIndx, nbits}
    seen_entries    = set()   # (id_code, circIndxs, nodeIndx) already in id_to_entries
    scope_stack     = []
    chngs           = []
    current_time    = 0
    vcd_ps_per_tick = 1.0  # overwritten when $timescale token is seen

    def add_var(scope_path, id_code, size, reference):
        _index_var(circ_index, id_to_entries, seen_entries, scope_path, id_code, size, reference)

    def add_change(id_code, val):
        entries = id_to_entries.get(id_code)
        if not entries:
            return
        upd_tm = current_time * vcd_ps_per_tick / per_value_ps
        if compact is not None:
            _compact_add(compact, id_code, upd_tm, val)
        for e in entries:
            chngs.append({
                'circIndxs': list(e['circIndxs']),
                'nodeIndx':  e['nodeIndx'],
                'value':     val,
                'updTm':     upd_tm,
                'nbits':     e['nbits'],
                'capac':     0,
                'id_code':   id_code,
            })

    # Our own VCD reader (designer 2026-12-01; was pyvcd's tokenize, 80 of the 437 s, profiled, of
    # TST_LDI_RSNTR3's conversion). Header: whitespace tokens up to $enddefinitions $end ($timescale
    # may span lines). Body: one item per line, as iVerilog writes it: #time, scalar <v><id>,
    # vector b<bits> <id>, real/string r.. s.. (ignored, as before), $keyword lines (skipped;
    # $comment up to its $end).
    with open(vcd_path, 'r', encoding='ascii', errors='replace') as f:
        head = []
        for line in f:
            head.append(line)
            if '$enddefinitions' in line:
                break
        else:
            # pyvcd also refused such files (e.g. zero-filled .vcd files in ~/.xschem/simulations)
            raise ValueError(f'[vcd2swift] {vcd_path}: no $enddefinitions, not a complete VCD header')
        toks = ' '.join(head).split()
        i, n = 0, len(toks)
        while i < n:
            t = toks[i]
            j = i + 1
            while j < n and toks[j] != '$end':
                j += 1
            body = toks[i + 1:j]
            if t == '$timescale':
                m = re.fullmatch(r'(\d+)\s*([a-z]+)', ''.join(body))
                if m:
                    vcd_ps_per_tick = int(m.group(1)) * _UNIT_TO_PS.get(m.group(2), 1.0)
            elif t == '$scope':
                scope_stack.append(body[1])
            elif t == '$upscope':
                if scope_stack:
                    scope_stack.pop()
            elif t == '$var':
                # $var <type> <size> <id_code> <reference> [<bit index>] $end
                add_var(tuple(scope_stack), body[2], int(body[1]), body[3])
            i = j + 1

        in_comment = False
        for line in f:
            if in_comment:
                in_comment = '$end' not in line
                continue
            c = line[:1]
            if c == '#':
                current_time = int(line[1:])
            elif c in '01':
                add_change(line[1:].strip(), int(c))
            elif c in 'bB':
                bits, _, idc = line[1:].partition(' ')
                try:
                    val = int(bits, 2)
                except ValueError:
                    continue   # a bit is x/z: no record, as for scalars
                add_change(idc.strip(), val)
            elif c == '$':
                in_comment = line.startswith('$comment') and '$end' not in line
            # x/z scalars: no record, the net keeps its last known value, so
            # 0 -> x -> 1 is one transition (0 -> 1, when the 1 appears) and
            # 1 -> x -> 1 none. Writing x as 0 made the power estimate charge
            # 0 -> x -> 1 twice (designer, 2026-10-28). A net that starts as x
            # gets its first record when it resolves.

    if compact is not None:
        compact['entries'] = id_to_entries
    return chngs


# ── Public entry point ───────────────────────────────────────────────────────

def _write_iverilog_spec(module_name, circuit_name, specs_lib):
    """Copy the module spec to specs_lib/{circuit_name}.yml with PER=1.

    wave_display.py reads PER from the spec to normalise Chngs.yml times.
    Our times are already in period units, so PER must be 1 to avoid a second
    division that would compress all waveforms to near t=0.

    Specs live in the new IVerilogSpcs/SimSpcs directories; fall back to the
    legacy ~/.xschem/modules/ path if those are not configured.
    """
    candidate_dirs = []
    if getattr(glbls, 'iverilog_specs_dir', None):
        candidate_dirs.append(glbls.iverilog_specs_dir)
    if getattr(glbls, 'specs_dir', None):
        candidate_dirs.append(glbls.specs_dir)

    spec = None
    for src_dir in candidate_dirs:
        src = src_dir + module_name + '.yml'
        try:
            spec = rd_yml(src)
        except FileNotFoundError:
            spec = None
        if spec is not None:
            break

    if spec is None:
        print(f'[vcd2swift] No spec found for {module_name}; skipping PER=1 copy')
        return

    # Overwrite PER to 1 so wave_display.py skips re-normalisation.
    constants = spec.get('Constants')
    if isinstance(constants, dict):
        constants['PER'] = 1
    elif isinstance(constants, list):
        spec['Constants'] = [[k, (1 if k == 'PER' else v)] for k, v in constants]
    else:
        spec['Constants'] = {'PER': 1}

    os.makedirs(specs_lib, exist_ok=True)
    out_path = specs_lib.rstrip('/') + '/' + circuit_name + '.yml'
    wrt_yml(out_path, spec)
    print(f'[vcd2swift] Wrote spec  {out_path}')


def _write_context(module_name, circuit_name, vcd_path, dump_dir, per_value_ps, specs_lib):
    """Write a context file to specs_lib so iverilog_runner.py can re-simulate."""
    ctx = {
        'module_name':  module_name,
        'circuit_name': circuit_name,
        'vcd_path':     vcd_path,
        'dump_dir':     dump_dir,
        'per_value_ps': per_value_ps,
        'specs_lib':    specs_lib,
    }
    ctx_path = specs_lib.rstrip('/') + '/' + circuit_name + '_context.yml'
    wrt_yml(ctx_path, ctx)
    print(f'[vcd2swift] Wrote context {ctx_path}')


def convert(vcd_path, module_name, circuit_name, dump_dir, per_value_ps,
            specs_lib=None):
    """Generate *Map.json, *Chngs.json, and a PER=1 spec from a VCD file.

    vcd_path:      path to iVerilog .vcd output file
    module_name:   DUT module type name (e.g. 'DVDR4')
    circuit_name:  top-level scope / circuit name (e.g. 'TB_DVDR4')
    dump_dir:      directory to write Map.json and Chngs.json (should end with '/')
    per_value_ps:  clock period in picoseconds (the PER value from the TB dialog)
    specs_lib:     directory to write the PER=1 spec for wave_display.py (optional)
    """
    if not os.path.isfile(vcd_path):
        raise FileNotFoundError(f'[vcd2swift] VCD not found: {vcd_path}')

    per_value_ps = float(per_value_ps) if per_value_ps else 1000.0

    print(f'[vcd2swift] Building Map from CircuitLib for {module_name}…')
    map_data, circ_index = build_map(module_name, circuit_name)

    print(f'[vcd2swift] Parsing VCD: {vcd_path}')
    compact = {'sig_of': {}, 'ids': [], 'sig': [], 't': [], 'val': []}
    chngs = build_chngs(vcd_path, circ_index, per_value_ps, compact)

    # Reconcile: copy any internal nodes discovered during VCD parsing into map_data.
    _reconcile_map(map_data, circ_index)

    # Map/Chngs are machine-generated and machine-consumed only (never hand
    # edited), and Chngs.yml in particular can run into the tens of thousands
    # of events -- ruyaml's round-trip YAML dumper takes ~9s to write and
    # PyYAML's pure-Python loader ~11s to read back a file that size, versus
    # ~0.2s combined for the equivalent JSON. Written as JSON here; a
    # human-readable YAML copy can still be produced on demand (see
    # run_sim_ui.py's "Write Yaml" Simulation-menu action) without paying
    # this cost on every simulation/measurement.
    map_path = dump_dir + circuit_name + 'Map.json'
    with open(map_path, 'w') as f:
        json.dump(map_data, f)
    print(f'[vcd2swift] Wrote {map_path}')

    chngs_path = dump_dir + circuit_name + 'Chngs.json'
    _write_json_list(chngs_path, chngs)
    print(f'[vcd2swift] Wrote {chngs_path}  ({len(chngs)} events)')
    # Written after Chngs.json, so it is never older than it (readers check mtimes).
    npz_path = dump_dir + circuit_name + 'Chngs.npz'
    write_compact(npz_path, compact)
    print(f'[vcd2swift] Wrote {npz_path}  ({len(compact["sig"])} changes)')

    if specs_lib:
        _write_iverilog_spec(module_name, circuit_name, specs_lib)
        _write_context(module_name, circuit_name, vcd_path, dump_dir, per_value_ps, specs_lib)


# ── CLI ──────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('vcd_path')
    ap.add_argument('module_name',  help='DUT module type (e.g. DVDR4)')
    ap.add_argument('circuit_name', help='Top VCD scope name (e.g. TB_DVDR4)')
    ap.add_argument('per_value',    type=float, help='Clock period in picoseconds')
    args = ap.parse_args()

    _iverilog_cfg_path = '/home/Dropbox/programming/Swift/TwosCmplt/swift_iverilog_config.yaml'
    _swift_cfg_path    = '/home/Dropbox/programming/Swift/TwosCmplt/Config.yaml'
    ivcfg    = rd_yml(_iverilog_cfg_path) or {}
    maincfg  = rd_yml(_swift_cfg_path) or {}
    dump_dir  = maincfg.get('directories', {}).get(
                    'dumpDir',
                    '/home/Dropbox/programming/Swift/TwosCmplt/Resources/DumpDir/')
    specs_lib = ivcfg.get('directories', {}).get(
                    'specsLib',
                    '/home/Dropbox/programming/Swift/TwosCmplt/Resources/IVerilogSpcs/')

    convert(args.vcd_path, args.module_name, args.circuit_name,
            dump_dir, args.per_value, specs_lib=specs_lib)
