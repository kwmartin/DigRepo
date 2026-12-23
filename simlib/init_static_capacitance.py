#!/usr/bin/env python3
"""init_static_capacitance.py — build the static capacitance table.

Usage:
    vy init_static_capacitance.py --top DVDR4

Reads:
    PowerConfig/<Top>/input_capacitances.yml
    PowerConfig/<Top>/wiring_capacitances.yml   (created with 5 fF defaults if absent)

Writes:
    PowerConfig/<Top>/capacitances.yml

Each net is flattened to single bits through the whole Resources/CircuitLib/*.yml
hierarchy (lib/net_flatten.py): a bit's capacitance is the input pins of the leaf
cells it reaches + wiring (WIRING_FRACTION x that) + its drivers' internal output
capacitance, charged once at the shallowest scope it appears in.
"""

from __future__ import annotations

import run_watch
run_watch.install()      # reports repeated reads and slow steps: docs/run_watch.md
import argparse
import sys
from pathlib import Path
from lib.folders import local

_SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(_SCRIPT_DIR / "lib"))
sys.path.insert(0, str(local("/home/martin/.xschem/verilogParse/lib")))

import glbls
from glbls import rd_yml
from cap_yaml import write_capacitances, write_wiring

from power_utils import (
    DEFAULT_WIRING_CAPAC,
    SUPPLY_NAMES,
    WIRING_FRACTION,
    build_driver_table,
    build_inst_paths,
    build_load_table,
    wiring_rule_ff,
    build_node_index_map,
    bus_bit_capac_ff,
    node_nbits,
    ordered_port_names,
    read_yml_cached,
    typical_input_cap_ff,
    walk_hierarchy,
)


POWER_CONFIG_ROOT = _SCRIPT_DIR / "PowerConfig"


def _power_config_dir(top_module: str) -> Path:
    path = POWER_CONFIG_ROOT / top_module
    path.mkdir(parents=True, exist_ok=True)
    return path


def _load_input_capacitances(top_module: str) -> dict[str, dict[str, float]]:
    path = _power_config_dir(top_module) / "input_capacitances.yml"
    if not path.exists():
        raise FileNotFoundError(
            f"Input capacitance file not found: {path}\n"
            "Create it manually or run the input-capacitance extraction flow first."
        )
    data = rd_yml(str(path)) or {}
    caps = data.get("input_capacitances", {}) or {}
    # SPICE-characterized pin capacitances (characterize_cell_power.py --apply,
    # PowerConfig/_cell_capacitances.yml <cell>.input_capacitances_f, Farads)
    # replace the 2 fF placeholders, for every design that instantiates the cell.
    shared_path = POWER_CONFIG_ROOT / "_cell_capacitances.yml"
    shared = (rd_yml(str(shared_path)) if shared_path.exists() else {}) or {}
    for cell, entry in shared.items():
        pins_f = (entry or {}).get("input_capacitances_f") or {}
        if pins_f:
            caps.setdefault(cell, {}).update({pin: float(c) * 1e15 for pin, c in pins_f.items()})
    return caps


def _write_wiring_file(
    path: Path, all_nodes: dict[tuple[int, ...], dict[int, str]]
) -> None:
    """Write a default wiring-capacitance file for the collected nodes."""
    write_wiring(path, all_nodes, DEFAULT_WIRING_CAPAC)


def _load_or_create_wiring_capacitances(
    top_module: str, all_nodes: dict[tuple[int, ...], dict[int, str]]
) -> dict[tuple[int, ...], dict[int, float]]:
    path = _power_config_dir(top_module) / "wiring_capacitances.yml"
    if path.exists():
        data = rd_yml(str(path)) or {}
        raw = data.get("wiring_capacitances", {}) or {}
        wiring: dict[tuple[int, ...], dict[int, float]] = {}
        stale_tb = False
        for key, val in raw.items():
            circ_indxs = tuple(int(x) for x in key.strip("()").split(",") if x != "")
            if len(circ_indxs) == 1:
                stale_tb = True
                continue
            wiring[circ_indxs] = {int(k): float(v) for k, v in val.items()}
        if stale_tb:
            _write_wiring_file(path, all_nodes)
            print(f"[init_static_capacitance] Pruned implicit TB scope from {path}")
        return wiring

    # Create a default wiring file.
    default: dict[tuple[int, ...], dict[int, float]] = {}
    for circ_indxs, nodes in all_nodes.items():
        default[circ_indxs] = {node_idx: float(DEFAULT_WIRING_CAPAC) for node_idx in nodes}
    _write_wiring_file(path, all_nodes)
    print(f"[init_static_capacitance] Created default wiring file: {path}")
    return default


def _collect_all_nodes(
    top_module: str, circuit_lib_dir: str
) -> tuple[dict[tuple[int, ...], dict[int, str]], dict[tuple[int, ...], set[str]]]:
    """Return node names and port names for every scope in the tree.

    Returns (nodes_by_circ, port_names_by_circ) where port_names are the
    io_port names of each CircuitLib module. Port-node capacitance is zeroed
    in child scopes because the actual driven capacitance is already counted
    at the parent level (wiring + child input loads).
    """
    nodes_by_circ: dict[tuple[int, ...], dict[int, str]] = {}
    port_names_by_circ: dict[tuple[int, ...], set[str]] = {}

    _read = read_yml_cached     # a cell's file is asked for once per instance: 36 s of parsing on TST_CMPLX_FLTR5

    for circ_indxs, _module, circ_data in walk_hierarchy(
        top_module, circuit_lib_dir, _read
    ):
        # Skip the implicit testbench scope — the DUT itself is covered by (0, 0).
        if len(circ_indxs) == 1:
            continue
        node_map = build_node_index_map(circ_data)
        nodes_by_circ[circ_indxs] = {idx: name for name, idx in node_map.items()}
        port_names_by_circ[circ_indxs] = set(ordered_port_names(circ_data))

    return nodes_by_circ, port_names_by_circ


def main():
    parser = argparse.ArgumentParser(
        description="Build the static capacitance table for a top-level circuit."
    )
    parser.add_argument("--top", required=True, help="Top-level DUT module name")
    parser.add_argument(
        "--circuit-lib-dir",
        default=glbls.twos_cmplt_dir,
        help="Directory containing CircuitLib *.yml files",
    )
    args = parser.parse_args()

    top_module = args.top
    circuit_lib_dir = Path(args.circuit_lib_dir)

    input_capacitances = _load_input_capacitances(top_module)
    if not input_capacitances:
        print(
            f"[init_static_capacitance] WARNING: no input capacitances for {top_module}",
            file=sys.stderr,
        )

    # Collect every node and each scope's io_ports.
    all_nodes, port_names_by_circ = _collect_all_nodes(
        top_module, str(circuit_lib_dir)
    )
    wiring_capacitances = _load_or_create_wiring_capacitances(top_module, all_nodes)

    # Build the load table.
    _read = read_yml_cached     # a cell's file is asked for once per instance: 36 s of parsing on TST_CMPLX_FLTR5

    # Every net is flattened to single bits through the whole hierarchy (lib/net_flatten.py): a bit's sinks are
    # the input pins of the leaf cells it reaches, its drivers the leaf outputs on it, and it is charged once, at
    # its owner (the shallowest scope it appears in); every other name of the same bit gets 0. Plan:
    # ~/.claude/plans/flattened-net-capacitance.md (designer 2026-12-11).
    import time
    t0 = time.time()
    from net_flatten import flatten
    fl = flatten(top_module, str(circuit_lib_dir), _read)
    print(f"[init_static_capacitance] flattened: {len(fl.parent)} bit names, {time.time() - t0:.0f} s", flush=True)
    owner_root = {o: r for r, o in fl.owners().items()}
    shared = (rd_yml(str(POWER_CONFIG_ROOT / "_cell_capacitances.yml"))
              if (POWER_CONFIG_ROOT / "_cell_capacitances.yml").exists() else {}) or {}
    from lib import cell_identity
    cell_by_scope = cell_identity.cell_by_scope(top_module, str(circuit_lib_dir), _read)

    def _cell_num(module: str, scope: tuple[int, ...]) -> dict | None:
        return cell_identity.numbers_for_scope(shared, module, cell_by_scope.get(scope))[0]

    c_pin_typ = typical_input_cap_ff(shared)
    nbits_by_circ = {
        ci: node_nbits(cd)
        for ci, _m, cd in walk_hierarchy(top_module, str(circuit_lib_dir), _read)
        if len(ci) > 1
    }
    missing_pins: set[tuple[str, str]] = set()

    def _pin_cap(module: str, pin: str, scope: tuple[int, ...]) -> tuple[float, float]:
        """A leaf input pin's (capacitance, plain-gate internal input capacitance), fF."""
        cap = input_capacitances.get(module, {}).get(pin)
        num = _cell_num(module, scope)
        if num is not None and num is not shared.get(module):
            var_f = (num.get("input_capacitances_f") or {}).get(pin)
            if var_f is not None:
                cap = float(var_f) * 1e15        # a variant measured on its own testbench
        if cap is None:
            missing_pins.add((module, pin))
            return 0.0, 0.0
        c_in = ((num or {}).get("input_internal_capacitances_f") or {}).get(pin)
        return float(cap), (float(c_in) * 1e15 if c_in is not None else 0.0)

    def _drv_cap(module: str, pin: str, scope: tuple[int, ...]) -> float:
        c_int = ((_cell_num(module, scope) or {}).get("output_internal_capacitances_f") or {}).get(pin)
        return float(c_int) * 1e15 if c_int is not None else 0.0

    net_caps: dict = {}

    def _net(root) -> tuple[float, float, float]:
        """(pin capacitance, plain-gate internal input capacitance, driver internal capacitance) of a net, fF."""
        if root not in net_caps:
            pc = [_pin_cap(*s) for s in fl.sinks.get(root, [])]
            net_caps[root] = (sum(p for p, _ in pc), sum(c for _, c in pc),
                              sum(_drv_cap(*d) for d in fl.drivers.get(root, [])))
        return net_caps[root]

    capacitances: dict[tuple[int, ...], dict[str, Any]] = {}
    n_bus_nodes = 0
    for circ_indxs, node_map in all_nodes.items():
        is_top_dut = len(circ_indxs) == 2  # (0, 0) after skipping the implicit TB
        port_names = port_names_by_circ.get(circ_indxs, set())
        circ_entry: dict[str, Any] = {}
        for node_idx, node_name in sorted(node_map.items()):
            nbits = nbits_by_circ.get(circ_indxs, {}).get(node_name, 1)
            # Wiring: an explicit (calibrated) wiring_capacitances.yml value is kept, per bit; the 5 fF placeholder
            # or no entry becomes WIRING_FRACTION x the capacitance the bit drives.
            explicit = wiring_capacitances.get(circ_indxs, {}).get(node_idx)
            calibrated = explicit is not None and float(explicit) != float(DEFAULT_WIRING_CAPAC)
            sinks, wires, drvs = [], [], []
            for k in range(nbits):
                root = owner_root.get((circ_indxs, node_name, k))
                if root is None or node_name in SUPPLY_NAMES or (not is_top_dut and node_name in port_names):
                    # not this bit's owner; a child scope's port is charged in its parent
                    sinks.append(0.0); wires.append(0.0); drvs.append(0.0)
                    continue
                pins, c_in, d = _net(root)
                sinks.append(pins + c_in)
                wires.append(float(explicit) if calibrated else WIRING_FRACTION * pins)
                drvs.append(d)
            bits = [s + w + d for s, w, d in zip(sinks, wires, drvs)]
            mean = lambda v: sum(v) / len(v)
            entry: dict[str, Any] = {
                "node_index": node_idx,
                "node_name": node_name,
                "sink_capac": mean(sinks),
                "wiring_capac": mean(wires),
                "total_capac": mean(bits),
            }
            if any(drvs):
                entry["driver_capac"] = mean(drvs)
            if nbits > 1:
                entry["nbits"] = nbits
                # per bit, lsb first; the estimator charges the flipped bits' sum (total_capac is their mean)
                entry["bit_capac"] = [round(b, 4) for b in bits]
                n_bus_nodes += 1
            circ_entry[node_idx] = entry
        capacitances[circ_indxs] = circ_entry

    if missing_pins:
        print(
            "[init_static_capacitance] WARNING: missing input capacitances for:",
            file=sys.stderr,
        )
        for module, pin in sorted(missing_pins):
            print(f"  {module}.{pin}", file=sys.stderr)

    # Write capacitances.yml using tuple repr keys, matching project conventions.
    # End-of-line comments annotate each circIndxs key with its hierarchical
    # instance path (e.g. "TB_TST_ACCUM3.TST_ACCUM3.ACCM0.ADDR0R").
    out_path = _power_config_dir(top_module) / "capacitances.yml"
    print(f"[init_static_capacitance] capacitances computed, {time.time() - t0:.0f} s; writing", flush=True)
    inst_paths = build_inst_paths(top_module, str(circuit_lib_dir), _read)

    write_capacitances(out_path, capacitances, inst_paths)
    print(f"[init_static_capacitance] Wrote {out_path}")

    # One-line summary.
    total_nodes = sum(len(circ) for circ in capacitances.values())
    print(
        f"[init_static_capacitance] {len(capacitances)} circuit scopes, "
        f"{total_nodes} nodes, {len(missing_pins)} missing pin capacitances; "
        f"{n_bus_nodes} bus nodes with per-bit capacitances; wiring = {WIRING_FRACTION} x driven capacitance; "
        f"{len(fl.unresolved)} kinds of unresolved port connections {dict(fl.unresolved) or ''}"
    )


if __name__ == "__main__":
    main()
