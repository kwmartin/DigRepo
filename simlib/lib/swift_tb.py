"""Adapt the Swift simulator's change dump to the vcd2swift testbench layout.

The digital power estimate (run_sim_ui.py, _compute_digital_power_core) and
everything keyed like capacitances.yml expect what vcd2swift.convert() makes
from an iVerilog VCD:

  - an implicit testbench scope at circIndxs (0,), the DUT at (0, 0) and its
    children at (0, 0, i);
  - updTm in clock periods (PER units);
  - an `id_code` per record naming the physical net, shared by every scope
    the net is visible in (a port and the net it connects to);
  - a t=0 snapshot of every signal (the VCD's initial dump), which the
    estimator skips as "not a transition".

TwosCmplt's own <M>Map.json / <M>Chngs.json have the DUT at [0], times in
ps, no id_code and only real value changes. adapt_swift() converts them;
write_tb() writes the result as SW_TB_<M>Map.json / SW_TB_<M>Chngs.json, named
apart from the iVerilog TB_<M>* files so neither simulator's staleness check
can pick up the other's output. See docs/SwiftPowerSim.md.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Callable

try:
    from lib import power_utils
except ImportError:          # lib/ itself on sys.path (command-line scripts)
    import power_utils

Key = tuple[tuple[int, ...], int]          # (circIndxs, nodeIndx)


def swift_paths(module: str, dump_dir: str | Path) -> tuple[Path, Path]:
    """TwosCmplt's own (Map, Chngs) dump files for module."""
    d = Path(dump_dir)
    return d / f'{module}Map.json', d / f'{module}Chngs.json'


def tb_paths(module: str, dump_dir: str | Path) -> tuple[Path, Path]:
    """The adapted (Map, Chngs) files written by write_tb()."""
    d = Path(dump_dir)
    return d / f'SW_TB_{module}Map.json', d / f'SW_TB_{module}Chngs.json'


def _node_names(nodes: list[Any]) -> list[str]:
    return [n['name'] if isinstance(n, dict) else str(n) for n in nodes]


CHUNK = '__w'      # TwosCmplt WideNodes.infix: a bus over 62 bits N is simulated as chunks N__w0, N__w1, ...


def saved_window(module: str, dump_dir: str | Path) -> dict | None:
    """TwosCmplt's <module>ChngsInfo.json (SimRun saveNodeChngs): {'stopped': bool, 'stop_period': k, 'stop_ps',
    'saved', 'recorded', 'limit', 'period_ps'}. When 'stopped', the saved changes end at period stop_period (SimRun's
    maxSavedChngs limit, designer 2026-12-06): the power estimate and sim_compare.py use only that window. None
    when the file is absent (an older SimRun)."""
    p = Path(dump_dir) / f'{module}ChngsInfo.json'
    return json.loads(p.read_text()) if p.exists() else None


def _unchunk(swift_map: dict) -> tuple[dict, dict[str, list[tuple[int, int, int]]]]:
    """Swift's Map with every run of chunk nodes N__w0 .. N__w<k-1> (TwosCmplt WideNodes, buses over 62 bits; in
    place of N, chunk q = the next W bits of N from its lsb) merged back into the one node N of CircuitLib; and, per
    module that had any, old node index -> (new index, bit offset, chunk width; width 0 = not a chunk)."""
    merged, remap = {}, {}
    for mod, ent in swift_map.items():
        nodes = ent.get('nodes') or []
        names = _node_names(nodes)
        if not any(CHUNK in nm for nm in names):
            merged[mod] = ent
            continue
        new_nodes, rm, i = [], [], 0
        while i < len(nodes):
            base, sep, q = names[i].rpartition(CHUNK)
            if sep and q == '0':
                j, off = i, 0
                while j < len(nodes) and names[j] == f'{base}{CHUNK}{j - i}':
                    w = nodes[j].get('nbits', 1) if isinstance(nodes[j], dict) else 1
                    rm.append((len(new_nodes), off, w))
                    off, j = off + w, j + 1
                new_nodes.append({**nodes[i], 'name': base, 'nbits': off} if isinstance(nodes[i], dict) else base)
                i = j
            else:
                rm.append((len(new_nodes), 0, 0))
                new_nodes.append(nodes[i])
                i += 1
        merged[mod] = {**ent, 'nodes': new_nodes}
        remap[mod] = rm
    return merged, remap


def _merge_chunk_chngs(swift_map: dict, remap: dict, swift_chngs: list[dict]) -> None:
    """In place: each change of a chunk N__wq becomes a change of the whole bus N (its running value with that
    chunk's bits replaced; bits not yet changed are 0, as in the t=0 snapshot), and every node index of a module
    in remap is renumbered to the merged list (_unchunk)."""
    ci2mod = {tuple(inst['circIndxs']): mod for mod, ent in swift_map.items() for inst in ent.get('instances') or []}
    width = {mod: {ni: max(o + w for n2, o, w in rm if n2 == ni) for ni, _o, w in rm if w} for mod, rm in remap.items()}
    full: dict[Key, int] = {}
    for rec in swift_chngs:
        mod = ci2mod.get(tuple(rec['circIndxs']))
        rm = remap.get(mod)
        if rm is None or rec['nodeIndx'] >= len(rm):
            continue
        ni, off, w = rm[rec['nodeIndx']]
        rec['nodeIndx'] = ni
        if w:
            k = (tuple(rec['circIndxs']), ni)
            mask = ((1 << w) - 1) << off
            full[k] = (full.get(k, 0) & ~mask) | ((rec['value'] << off) & mask)
            rec['value'], rec['nbits'] = full[k], width[mod][ni]


class _Nets:
    """Union-find over (circIndxs, nodeIndx) keys."""

    def __init__(self) -> None:
        self._parent: dict[Key, Key] = {}

    def find(self, k: Key) -> Key:
        p = self._parent.setdefault(k, k)
        if p != k:
            p = self._parent[k] = self.find(p)
        return p

    def union(self, a: Key, b: Key) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self._parent[max(ra, rb)] = min(ra, rb)


def net_ids(
    module: str,
    circuit_lib_dir: str | Path,
    read_yml: Callable[[str | Path], dict[str, Any] | None],
) -> dict[Key, str]:
    """id_code for every (circIndxs, nodeIndx) of module's TB-layout hierarchy.

    A child's port node and the parent node it is connected to (positionally,
    as Swift and init_static_capacitance.py read instance ports) get the same
    id. A port tied to a bit-select, part-select or concatenation keeps its
    own id: its events then aren't deduplicated with the parent net's, the
    same as for any node vcd2swift can't match to a VCD id_code.
    """
    nets = _Nets()
    keys: list[Key] = []
    data_by_scope: dict[tuple[int, ...], dict[str, Any]] = {}
    for ci, _mod, data in power_utils.walk_hierarchy(module, circuit_lib_dir, read_yml):
        data_by_scope[ci] = data
        node_map = power_utils.build_node_index_map(data)
        if ci == (0,):
            # The TB scope sees only the DUT's ports, in io_ports order.
            node_map = {n: i for i, n in enumerate(power_utils.ordered_port_names(data))}
        keys.extend((ci, ni) for ni in node_map.values())

    for ci, data in data_by_scope.items():
        if ci == (0,):
            for ni in range(len(power_utils.ordered_port_names(data))):
                nets.union(((0,), ni), ((0, 0), ni))
            continue
        node_map = power_utils.build_node_index_map(data)
        for i, blk in enumerate(power_utils.instance_blocks(data.get('behav_blcks'))):
            child_ci = ci + (i,)
            child = data_by_scope.get(child_ci)
            if child is None:
                continue
            child_ports = power_utils.ordered_port_names(child)
            child_map = power_utils.build_node_index_map(child)
            for j, port_node in enumerate(blk.get('ports') or []):
                if j >= len(child_ports):
                    break
                parent_nm = power_utils._connected_node_name(port_node)
                if parent_nm is None or parent_nm not in node_map:
                    continue
                nets.union((ci, node_map[parent_nm]), (child_ci, child_map[child_ports[j]]))

    root_id: dict[Key, str] = {}
    ids: dict[Key, str] = {}
    for k in keys:
        r = nets.find(k)
        ids[k] = root_id.setdefault(r, f'n{len(root_id)}')
    return ids


def _check_same_hierarchy(module: str, swift_map: dict, tb_map: dict) -> None:
    """Swift's Map must describe the CircuitLib hierarchy build_map() read:
    same instances at the same (shifted) circIndxs, same node order. The
    node order is what makes a Swift nodeIndx valid in capacitances.yml."""
    problems = []
    for mod, ent in swift_map.items():
        tb = tb_map.get(mod)
        if tb is None:
            problems.append(f'module {mod} not in the CircuitLib hierarchy')
            continue
        if _node_names(ent.get('nodes', [])) != _node_names(tb.get('nodes', [])):
            problems.append(f'{mod}: node order differs from CircuitLib')
        sw_ci = {tuple([0] + inst['circIndxs']) for inst in ent.get('instances', [])}
        tb_ci = {tuple(inst['circIndxs']) for inst in tb.get('instances', [])}
        if not sw_ci <= tb_ci:
            problems.append(f'{mod}: instances {sorted(sw_ci - tb_ci)} not in CircuitLib')
    if problems:
        raise ValueError(
            f'Swift dump for {module} does not match CircuitLib (re-run the Swift '
            f'simulation after regenerating the netlist): ' + '; '.join(problems))


def adapt_swift(
    module: str,
    dump_dir: str | Path,
    per_ps: float,
    build_map: Callable[[str, str], tuple[dict, dict]],
    circuit_lib_dir: str | Path,
    read_yml: Callable[[str | Path], dict[str, Any] | None],
) -> tuple[dict, list[dict]]:
    """(map_data, chngs) of the Swift run of module, in vcd2swift's TB layout.

    build_map is vcd2swift.build_map (passed in so the caller controls which
    glbls it is imported against; see run_sim_ui._import_vcd2swift).
    """
    map_path, chngs_path = swift_paths(module, dump_dir)
    with open(map_path) as f:
        swift_map = json.load(f)
    with open(chngs_path) as f:
        swift_chngs = json.load(f)

    tb_map, _circ_index = build_map(module, f'TB_{module}')
    swift_map, remap = _unchunk(swift_map)          # buses over 62 bits back to CircuitLib's one node each
    _check_same_hierarchy(module, swift_map, tb_map)
    if remap:
        _merge_chunk_chngs(swift_map, remap, swift_chngs)
    ids = net_ids(module, circuit_lib_dir, read_yml)
    n_tb = len(tb_map[f'TB_{module}']['nodes'])

    chngs: list[dict] = []
    first_tm: dict[Key, float] = {}

    def add(ci: tuple[int, ...], ni: int, rec: dict, t: float) -> None:
        k = (ci, ni)
        chngs.append({
            'circIndxs': list(ci), 'nodeIndx': ni, 'value': rec['value'],
            'updTm': t, 'nbits': rec.get('nbits', 1), 'capac': 0,
            'id_code': ids.get(k, f'x{ci}:{ni}'),
        })
        first_tm.setdefault(k, t)

    for rec in swift_chngs:
        ci = (0,) + tuple(rec['circIndxs'])
        ni = rec['nodeIndx']
        t = rec['updTm'] / per_ps
        add(ci, ni, rec, t)
        if ci == (0, 0) and ni < n_tb:
            add((0,), ni, rec, t)      # the TB scope's copy of a DUT port

    # The VCD's initial dump: every node, at t=0, before its first change.
    snapshot = []
    for ent in tb_map.values():
        for inst in ent['instances']:
            ci = tuple(inst['circIndxs'])
            for ni, nd in enumerate(ent['nodes']):
                if first_tm.get((ci, ni), 1.0) > 0.0:
                    snapshot.append({
                        'circIndxs': list(ci), 'nodeIndx': ni, 'value': 0, 'updTm': 0.0,
                        'nbits': nd.get('nbits', 1) if isinstance(nd, dict) else 1,
                        'capac': 0, 'id_code': ids.get((ci, ni), f'x{ci}:{ni}'),
                    })
    chngs = snapshot + chngs
    chngs.sort(key=lambda r: r['updTm'])        # stable: snapshot first at t=0
    return tb_map, chngs


def write_tb(module: str, dump_dir: str | Path, map_data: dict, chngs: list[dict]) -> tuple[Path, Path]:
    """Write SW_TB_<module>Map.json / SW_TB_<module>Chngs.json."""
    map_path, chngs_path = tb_paths(module, dump_dir)
    with open(map_path, 'w') as f:
        json.dump(map_data, f)
    with open(chngs_path, 'w') as f:
        json.dump(chngs, f)
    return map_path, chngs_path
