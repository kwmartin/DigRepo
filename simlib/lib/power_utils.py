"""Power-minimization helpers — static capacitance initialization.

Operates on CircuitLib YAML data already loaded into memory.  I/O (reading
and writing YAML files) is the responsibility of the caller so this module
can be used from SimLib, verilogParse, or tests without assuming a particular
YAML backend.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any


SUPPLY_NAMES = {"VDD", "VSS", "VDDA", "VSSA", "VDDH"}
DEFAULT_WIRING_CAPAC = 5  # fF -- the old flat placeholder; see wiring_rule_ff()
WIRING_BASE_FF = 2.0       # wiring rule: fixed part ...
WIRING_PER_INPUT_FF = 1.0  # ... plus this per input pin on the net
# Since 2026-12-11 (designer): a net's wiring is WIRING_FRACTION x the input-pin capacitance it drives (the leaf
# input pins it reaches). The value is set in ONE place, PowerConfig/wiring_rule.yml (`fraction`), read here, by
# lib/wiring_caps.py (SPICE) and by CarrySave's tp; iVerilog keeps a calibrated wiring_capacitances.yml value.
WIRING_RULE_PATH = Path(__file__).resolve().parent.parent / "PowerConfig" / "wiring_rule.yml"


def _wiring_fraction() -> float:
    import yaml
    with open(WIRING_RULE_PATH) as f:
        return float(yaml.safe_load(f)["fraction"])


WIRING_FRACTION = _wiring_fraction()


def wiring_rule_ff(n_inputs: int) -> float:
    """Default wiring capacitance of a net with n_inputs input pins on it:
    2 fF + 1 fF per input (replaces the flat 5 fF placeholder)."""
    return WIRING_BASE_FF + WIRING_PER_INPUT_FF * n_inputs


# Bus nets (nbits > 1) are charged per flipped bit with a simple rule: each bit
# drives one input of typical size -- the mean of the characterized input pins
# below TYPICAL_PIN_MAX_FF (larger ones are big drivers or pins that fan out
# inside the cell). TYPICAL_PIN_FALLBACK_FF is that mean on 2026-10-15.
TYPICAL_PIN_MAX_FF = 1.0
TYPICAL_PIN_FALLBACK_FF = 0.54


def typical_input_cap_ff(shared: dict[str, Any]) -> float:
    """Mean input-pin capacitance (fF) of the 'small' characterized inputs in
    _cell_capacitances.yml (``shared``): every input_capacitances_f value
    below TYPICAL_PIN_MAX_FF."""
    vals = []
    for entry in (shared or {}).values():
        pins = (entry or {}).get("input_capacitances_f") if isinstance(entry, dict) else None
        for v in (pins or {}).values():
            try:
                ff = float(v) * 1e15
            except (TypeError, ValueError):
                continue
            if 0.0 < ff < TYPICAL_PIN_MAX_FF:
                vals.append(ff)
    return sum(vals) / len(vals) if vals else TYPICAL_PIN_FALLBACK_FF


def bus_bit_capac_ff(c_pin_typ_ff: float) -> float:
    """Capacitance charged per flipped bit of a bus net: the wiring rule for one
    input plus one typical input pin."""
    return wiring_rule_ff(1) + c_pin_typ_ff


def node_nbits(circ_data: dict[str, Any]) -> dict[str, int]:
    """{node name: bit width} for the multi-bit nodes of a CircuitLib module
    (io_ports and Reg/Wire decls; widths from CircuitLib, not from Chngs,
    whose nbits also covers string parameters). Array decls are left out --
    build_node_index_map expands them to scalar names -- and so are supplies.
    A parameterized width counts as 1 bit."""
    out: dict[str, int] = {}
    for port in circ_data.get("io_ports", []) or []:
        if isinstance(port, dict) and port.get("name") not in SUPPLY_NAMES:
            n = _nbits_from_width(port.get("width"))
            if n > 1:
                out[port["name"]] = n
    for group in circ_data.get("decls", []) or []:
        if not isinstance(group, list):
            continue
        for decl in group:
            if not isinstance(decl, dict) or decl.get("kind") not in ("Reg", "Wire"):
                continue
            name = decl.get("name", "")
            if not name or name in SUPPLY_NAMES or decl.get("length"):
                continue
            width = decl.get("width")
            if isinstance(width, dict):          # decls: {kind: width, width: [hi, lo]}
                width = width.get("width")
            n = _nbits_from_width(width)
            if n > 1:
                out[name] = n
    return out


def _extract_int(val: Any) -> int | None:
    """Return an integer from a plain int or a {kind: int, value: N} dict."""
    if isinstance(val, int) and not isinstance(val, bool):
        return val
    if isinstance(val, dict) and val.get("kind") == "int":
        try:
            return int(val["value"])
        except (KeyError, TypeError, ValueError):
            pass
    return None


def _nbits_from_width(width: Any) -> int:
    """Return bit width from a CircuitLib width field ([hi, lo])."""
    if not width or not isinstance(width, list) or len(width) != 2:
        return 1
    hi = _extract_int(width[0])
    lo = _extract_int(width[1])
    if hi is not None and lo is not None:
        return max(1, hi - lo + 1)
    return 1


def _port_name(port: dict[str, Any]) -> str:
    """Return the name of an io_ports entry."""
    return port.get("name", "") if isinstance(port, dict) else ""


def port_directions(circ_data: dict[str, Any]) -> dict[str, str]:
    """Return {port_name: 'input' | 'output'} for a CircuitLib module.

    Two YAML shapes exist in CircuitLib:
      - Full: io_ports entries carry ``direct: 'Input:'`` / ``'Output:'``.
      - Minimal: io_ports entries are bare names; direction is taken from
        ``decls`` groups whose declaration kind is ``Input`` or ``Output``.
    Supply pins (VDD, VSS, …) are classified as inputs but are excluded from
    capacitive loads by SUPPLY_NAMES.
    """
    directions: dict[str, str] = {}

    # Full format: direct field present.
    for port in circ_data.get("io_ports", []) or []:
        if not isinstance(port, dict):
            continue
        name = port.get("name", "")
        if not name:
            continue
        direct = port.get("direct", "")
        if isinstance(direct, str):
            if direct.startswith("Input"):
                directions[name] = "input"
            elif direct.startswith("Output"):
                directions[name] = "output"

    # Minimal format: fall back to decls groups.
    for group in circ_data.get("decls", []) or []:
        if not isinstance(group, list):
            continue
        for decl in group:
            if not isinstance(decl, dict):
                continue
            name = decl.get("name", "")
            kind = decl.get("kind", "")
            if not name or name in directions:
                continue
            if kind == "Input":
                directions[name] = "input"
            elif kind == "Output":
                directions[name] = "output"

    return directions


def ordered_port_names(circ_data: dict[str, Any]) -> list[str]:
    """Return io_ports in document order (the order instance ports follow)."""
    names: list[str] = []
    for port in circ_data.get("io_ports", []) or []:
        name = _port_name(port)
        if name:
            names.append(name)
    return names


def build_node_index_map(circ_data: dict[str, Any]) -> dict[str, int]:
    """Build a node-name -> index map matching Swift's toNodesArryVal().

    Order:
      1. io_ports in document order.
      2. Reg/Wire declarations in document order; if a name already exists
         from io_ports its index is unchanged.
      3. VDD and VSS appended only if absent.

    Array declarations are expanded to indexed names (``name[i]``) exactly as
    Swift does.  Widths are resolved from the YAML ``width`` field.
    """
    node_map: dict[str, int] = {}

    # 1. IO ports.
    for port in circ_data.get("io_ports", []) or []:
        if not isinstance(port, dict):
            continue
        name = port.get("name", "")
        if name and name not in node_map:
            node_map[name] = len(node_map)

    # 2. Declarations.
    for group in circ_data.get("decls", []) or []:
        if not isinstance(group, list):
            continue
        for decl in group:
            if not isinstance(decl, dict):
                continue
            kind = decl.get("kind", "")
            if kind not in ("Reg", "Wire"):
                continue
            name = decl.get("name", "")
            if not name:
                continue

            # Parameter expressions are not evaluated here; the width field is
            # normally [0, 0] for scalar cells.  If a real parameter appears we
            # fall back to 1 bit, which is safe for indexing purposes.
            nbits = _nbits_from_width(decl.get("width"))

            # Array expansion.
            lengths = decl.get("length")
            if lengths and isinstance(lengths, list):
                first_len = lengths[0]
                if isinstance(first_len, dict):
                    lo_bound = _extract_int(first_len.get("value", [None, None])[0])
                    hi_bound = _extract_int(first_len.get("value", [None, None])[1])
                else:
                    lo_bound = None
                    hi_bound = None
                if lo_bound is not None and hi_bound is not None:
                    lo = min(lo_bound, hi_bound)
                    hi = max(lo_bound, hi_bound)
                    for i in range(lo, hi + 1):
                        indexed = f"{name}[{i}]"
                        if indexed not in node_map:
                            node_map[indexed] = len(node_map)
                    continue

            if name in node_map:
                # Swift updates the existing node in place; index stays same.
                continue
            node_map[name] = len(node_map)

    # 3. Implicit power rails.
    for supply in ("VDD", "VSS"):
        if supply not in node_map:
            node_map[supply] = len(node_map)

    return node_map


def _connected_node_name(port_node: Any) -> str | None:
    """Return the parent node name attached to an instance port entry.

    Instance ports in CircuitLib YAML are usually wrapped as
    ``{port: None, node: {kind: ident, name: ...}}``.  This function unwraps
    that layer, then handles ``kind: ident``, ``kind: concat`` (ignored), and
    bare strings.
    """
    if isinstance(port_node, str):
        return port_node
    if not isinstance(port_node, dict):
        return None

    # Unwrap {port: ..., node: ...} wrapper if present.
    if "node" in port_node and isinstance(port_node["node"], (dict, str)):
        port_node = port_node["node"]
        if isinstance(port_node, str):
            return port_node

    kind = port_node.get("kind", "")
    if kind == "ident":
        return port_node.get("name", "")
    if kind == "concat":
        # Concatenated supply bundles do not represent a single switched node.
        return None
    return None


def iter_instance_input_loads(
    parent_circ_data: dict[str, Any],
    child_circ_data: dict[str, Any],
    instance_ports: list[Any],
) -> Iterator[tuple[str, str]]:
    """Yield (parent_node_name, child_pin_name) for child input pins.

    The i-th entry in ``instance_ports`` corresponds to the i-th entry of the
    child module's ``io_ports`` list.  Only input pins are reported; supply
    pins are skipped.
    """
    child_ports = ordered_port_names(child_circ_data)
    child_dirs = port_directions(child_circ_data)

    for i, parent_port_node in enumerate(instance_ports):
        if i >= len(child_ports):
            continue
        child_pin = child_ports[i]
        if child_dirs.get(child_pin) != "input":
            continue
        if child_pin in SUPPLY_NAMES:
            continue
        parent_node = _connected_node_name(parent_port_node)
        if parent_node is None or parent_node in SUPPLY_NAMES:
            continue
        yield (parent_node, child_pin)


def iter_instance_output_drivers(
    parent_circ_data: dict[str, Any],
    child_circ_data: dict[str, Any],
    instance_ports: list[Any],
) -> Iterator[tuple[str, str]]:
    """Yield (parent_node_name, child_pin) for child *output* pins -- the
    counterpart of iter_instance_input_loads(): which instance drives which
    parent net."""
    child_ports = ordered_port_names(child_circ_data)
    child_dirs = port_directions(child_circ_data)
    for i, parent_port_node in enumerate(instance_ports):
        if i >= len(child_ports):
            continue
        child_pin = child_ports[i]
        if child_dirs.get(child_pin) != "output":
            continue
        parent_node = _connected_node_name(parent_port_node)
        if parent_node is None or parent_node in SUPPLY_NAMES:
            continue
        yield (parent_node, child_pin)


def instance_blocks(behav_blcks: list[Any] | None) -> Iterator[dict[str, Any]]:
    """Yield child-instance blocks from a circuit's behav_blcks list.

    Child instances appear as ``kind: instance`` in some CircuitLib files and
    as ``kind: async`` / ``kind: sync`` / ``kind: subcirc`` in others (the last
    for a hierarchical/mixed child that isn't purely combinational -- e.g. one
    containing its own synchronous sub-instances). Only entries that carry
    both a ``module`` name and an instance ``name`` are treated as
    hierarchical instances.  Their order in the YAML is the order used by
    Swift when assigning child circuit indices.
    """
    for blk in behav_blcks or []:
        if not isinstance(blk, dict):
            continue
        if blk.get("kind") not in ("instance", "async", "sync", "subcirc"):
            continue
        if not blk.get("module") or not blk.get("name"):
            continue
        yield blk


def walk_hierarchy(
    top_module: str,
    circuit_lib_dir: str | Path,
    read_yml: Callable[[str | Path], dict[str, Any] | None],
    tb_name: str | None = None,
) -> Iterator[tuple[tuple[int, ...], str, dict[str, Any]]]:
    """Walk the CircuitLib hierarchy and yield (circIndxs, module, circ_data).

    Mirrors vcd2swift.py's ``build_map()`` indexing:
      - An implicit testbench scope is placed at ``(0,)``.
      - The DUT itself is at ``(0, 0)``.
      - Children are enumerated ``(0, 0, 0)``, ``(0, 0, 1)``, … in the order they
        appear in ``behav_blcks``.

    ``read_yml`` is a callable that takes a file path and returns the parsed
    dict, or None if the file is missing.
    """
    circuit_lib_dir = Path(circuit_lib_dir)
    read_file, seen = read_yml, {}

    def read_yml(path):                 # each file once per walk, not once per instance
        if path not in seen:
            seen[path] = read_file(path)
        return seen[path]

    top_path = circuit_lib_dir / f"{top_module}.yml"
    top_data = read_yml(top_path)
    if top_data is None:
        raise FileNotFoundError(f"Top module not found in CircuitLib: {top_path}")

    tb = tb_name or f"TB_{top_module}"

    # Implicit testbench scope.
    yield ((0,), tb, top_data)

    # DUT scope.
    yield ((0, 0), top_module, top_data)

    def _dfs(
        module: str,
        circ_data: dict[str, Any],
        circ_indxs: tuple[int, ...],
        visited_modules: set[str],
    ) -> Iterator[tuple[tuple[int, ...], str, dict[str, Any]]]:
        if module in visited_modules:
            return
        visited_modules = visited_modules | {module}

        for i, blk in enumerate(instance_blocks(circ_data.get("behav_blcks"))):
            child_module = blk["module"]
            child_name = blk["name"]
            child_path = circuit_lib_dir / f"{child_module}.yml"
            child_data = read_yml(child_path)
            if child_data is None:
                # Missing child library — warn and continue.
                continue
            child_indxs = circ_indxs + (i,)
            yield (child_indxs, child_module, child_data)
            yield from _dfs(child_module, child_data, child_indxs, visited_modules)

    yield from _dfs(top_module, top_data, (0, 0), set())


def build_inst_paths(
    top_module: str,
    circuit_lib_dir: str | Path,
    read_yml: Callable[[str | Path], dict[str, Any] | None],
    tb_name: str | None = None,
) -> dict[tuple[int, ...], str]:
    """Return ``{circIndxs: dot.separated.instance.path}`` for every scope.

    The root path is the TB module name.  Each subsequent component is the
    instance name from the parent's ``behav_blcks[i]['name']``, matching
    gen_verilog_tb.py's convention that the DUT instance name equals the DUT
    module name.  The implicit TB scope ``(0,)`` is included in the returned
    dict so callers can look up any circIndxs without special-casing the root.
    """
    circuit_lib_dir = Path(circuit_lib_dir)
    tb = tb_name or f"TB_{top_module}"

    paths: dict[tuple[int, ...], str] = {}
    paths[(0,)] = tb
    paths[(0, 0)] = f"{tb}.{top_module}"

    top_data = read_yml(circuit_lib_dir / f"{top_module}.yml")
    if top_data is None:
        return paths

    def _dfs(
        module: str,
        circ_data: dict[str, Any],
        circ_indxs: tuple[int, ...],
        current_path: str,
        visited_modules: set[str],
    ) -> None:
        if module in visited_modules:
            return
        visited_modules = visited_modules | {module}
        for i, blk in enumerate(instance_blocks(circ_data.get("behav_blcks"))):
            child_module = blk["module"]
            child_name = blk["name"]
            child_indxs = circ_indxs + (i,)
            child_path = f"{current_path}.{child_name}"
            paths[child_indxs] = child_path
            child_data = read_yml(circuit_lib_dir / f"{child_module}.yml")
            if child_data is None:
                continue
            _dfs(child_module, child_data, child_indxs, child_path, visited_modules)

    _dfs(top_module, top_data, (0, 0), paths[(0, 0)], set())
    return paths


_YML_CACHE: dict[str, tuple[int, int, Any]] = {}


def read_yml_cached(path: str | Path) -> Any:
    """rd_yml(path), or None if the file doesn't exist, kept in memory until
    the file's mtime or size changes. The power estimate walks the CircuitLib
    hierarchy several times per instance; re-parsing the same files was
    47,541 YAML loads (about 60 s) per Activity Report on TST_COEFF_MLTPLY.
    The returned data is shared between callers: read it, never modify it."""
    from lib.glbls import rd_yml
    key = str(path)
    try:
        st = Path(key).stat()
    except OSError:
        _YML_CACHE.pop(key, None)
        return None
    hit = _YML_CACHE.get(key)
    if hit is not None and hit[0] == st.st_mtime_ns and hit[1] == st.st_size:
        return hit[2]
    data = rd_yml(key)
    _YML_CACHE[key] = (st.st_mtime_ns, st.st_size, data)
    return data


_CAP_TABLES: dict[str, tuple[int, int, tuple]] = {}


def _cap_tables_from_yaml(path: str) -> tuple:
    """capacitance_tables' five lookups from the parsed YAML (any layout)."""
    from lib.glbls import rd_yml
    raw_caps = (rd_yml(path) or {}).get('capacitances', {})
    cap_lookup: dict[tuple[tuple[int, ...], int], float] = {}
    node_name_lookup: dict[tuple[tuple[int, ...], int], str] = {}
    regs_cap_override: dict[tuple[tuple[int, ...], int], float] = {}
    # Bus nodes (init_static_capacitance.py writes nbits > 1): their
    # total_capac is per bit, charged once per flipped bit.
    bus_nodes: set[tuple[tuple[int, ...], int]] = set()
    bit_caps: dict[tuple[tuple[int, ...], int], list[float]] = {}   # bus: per-bit fF, lsb first
    for ckey, circ_entry in raw_caps.items():
        try:
            ci = tuple(int(x) for x in ckey.strip('()').split(',') if x != '')
        except Exception:
            continue
        for ni_str, entry in circ_entry.items():
            try:
                ni = int(ni_str)
                cap_lookup[(ci, ni)] = float(entry.get('total_capac', 0.0))
                node_name_lookup[(ci, ni)] = str(entry.get('node_name', ''))
                if int(entry.get('nbits', 1) or 1) > 1:
                    bus_nodes.add((ci, ni))
                    if entry.get('bit_capac'):
                        bit_caps[(ci, ni)] = [float(x) for x in entry['bit_capac']]
                if 'regs_total_capac' in entry:
                    regs_cap_override[(ci, ni)] = float(entry['regs_total_capac'])
            except Exception:
                continue
    return cap_lookup, node_name_lookup, regs_cap_override, bus_nodes, bit_caps


def capacitance_tables(path: str | Path) -> tuple[dict, dict, dict, set]:
    """The lookups the digital power estimate builds from PowerConfig/<M>/capacitances.yml,
    keyed by (circIndxs tuple, nodeIndx): (total_capac in fF, node_name, regs_total_capac in fF,
    bus nodes with nbits > 1). Built once per file version (mtime and size) and kept in memory:
    TST_LDI_RSNTR3's 8.6 MB file took 2.5 s to parse plus about 1 s to tabulate on every
    Measure -> Power (designer 2026-12-01). Returns copies, so callers may edit them. Not via
    read_yml_cached, so the raw YAML (much larger than these tables) is not kept as well."""
    key = str(path)
    try:
        st = Path(key).stat()
    except OSError:
        _CAP_TABLES.pop(key, None)
        return {}, {}, {}, set()
    hit = _CAP_TABLES.get(key)
    if hit is None or hit[0] != st.st_mtime_ns or hit[1] != st.st_size:
        from lib.cap_yaml import read_tables
        hit = (st.st_mtime_ns, st.st_size, read_tables(key) or _cap_tables_from_yaml(key))
        _CAP_TABLES[key] = hit
    a, b, c, d, _e = hit[2]
    return dict(a), dict(b), dict(c), set(d)


def bit_capac_table(path: str | Path) -> dict[tuple[tuple[int, ...], int], list[float]]:
    """{(circIndxs, nodeIndx): per-bit capacitance in fF, lsb first} of the bus nodes of capacitances.yml that
    carry bit_capac (init_static_capacitance.py since 2026-12-11); their total_capac is the bits' mean."""
    capacitance_tables(path)
    hit = _CAP_TABLES.get(str(path))
    return dict(hit[2][4]) if hit else {}


def inst_path_to_circ_indxs(
    top_module: str,
    circuit_lib_dir: str | Path,
    read_yml: Callable[[str | Path], dict[str, Any] | None],
    inst_path: str,
    root_key: str = "vdut",
) -> tuple[int, ...] | None:
    """Convert an instance path to the CircuitLib ``circIndxs`` tuple.

    Instance paths follow the viewer convention, e.g. ``vdut``, ``vdut.DE1``,
    ``vdut.DE1.XLAT``.  The implicit DUT scope is ``(0, 0)`` and children are
    indexed by their position in ``behav_blcks``.

    Returns ``None`` if any path component cannot be resolved.  Matching is
    case-insensitive because the UI lower-cases instance names while CircuitLib
    preserves the original Verilog casing.
    """
    parts = inst_path.split(".")
    if not parts or parts[0] != root_key:
        return None
    if len(parts) == 1:
        return (0, 0)

    circuit_lib_dir = Path(circuit_lib_dir)

    def _find_child(parent_data: dict[str, Any], child_name: str) -> tuple[int, dict[str, Any]] | None:
        target = child_name.lower()
        for i, blk in enumerate(instance_blocks(parent_data.get("behav_blcks"))):
            if blk.get("name", "").lower() == target:
                return i, blk
        return None

    parent_data = read_yml(circuit_lib_dir / f"{top_module}.yml")
    if parent_data is None:
        return None

    circ_indxs: tuple[int, ...] = (0, 0)
    for child_name in parts[1:]:
        found = _find_child(parent_data, child_name)
        if found is None:
            return None
        idx, blk = found
        circ_indxs = circ_indxs + (idx,)
        child_module = blk.get("module")
        if not child_module:
            return None
        parent_data = read_yml(circuit_lib_dir / f"{child_module}.yml")
        if parent_data is None:
            return None

    return circ_indxs


def leaf_output_drivers(
    module: str,
    pin: str,
    circuit_lib_dir: str | Path,
    read_yml: Callable[[str | Path], dict[str, Any] | None],
    _visited: frozenset[str] = frozenset(),
    scope: tuple[int, ...] | None = None,
) -> list[tuple]:
    """The leaf cells' output pins behind ``module``'s output ``pin``:
    ``[(leaf_module, leaf_pin), ...]``. A leaf (no child instances) is its
    own driver; a hierarchical block is followed down through whichever
    child instance drives ``pin``. Given ``module``'s circIndxs as ``scope``,
    each entry also has the leaf's: ``(leaf_module, leaf_pin, leaf_scope)``."""
    data = read_yml(Path(circuit_lib_dir) / f"{module}.yml")
    if data is None:
        return []
    blks = list(instance_blocks(data.get("behav_blcks")))
    if not blks:
        return [(module, pin)] if scope is None else [(module, pin, scope)]
    if module in _visited:
        return []
    found: list[tuple] = []
    for i, blk in enumerate(blks):
        child_data = read_yml(Path(circuit_lib_dir) / f"{blk['module']}.yml")
        if child_data is None:
            continue
        for parent_node, child_pin in iter_instance_output_drivers(
            data, child_data, blk.get("ports", []) or []
        ):
            if parent_node == pin:
                found += leaf_output_drivers(blk["module"], child_pin, circuit_lib_dir,
                                             read_yml, _visited | {module},
                                             None if scope is None else scope + (i,))
    return found


def build_driver_table(
    top_module: str,
    circuit_lib_dir: str | Path,
    read_yml: Callable[[str | Path], dict[str, Any] | None],
    with_scope: bool = False,
) -> dict[tuple[int, ...], dict[int, list[tuple]]]:
    """``{circIndxs: {nodeIndx: [(leaf_module, leaf_output_pin), ...]}}``
    -- the leaf-cell outputs driving each node (counterpart of
    build_load_table, for per-cell internal output capacitances). A child
    block's output is followed down to the leaf cell that drives it, since
    that output is a port inside the block and charged only here, in the
    scope that owns the net. with_scope adds the leaf's circIndxs to each
    entry, so its cell can be looked up (lib/cell_identity.py)."""
    _cache: dict[str, dict[str, Any] | None] = {}
    _read_uncached = read_yml

    def read_yml(path: str | Path) -> dict[str, Any] | None:
        if str(path) not in _cache:
            _cache[str(path)] = _read_uncached(path)
        return _cache[str(path)]

    drivers: dict[tuple[int, ...], dict[int, list[tuple[str, str]]]] = {}
    for circ_indxs, module, circ_data in walk_hierarchy(top_module, circuit_lib_dir, read_yml):
        if len(circ_indxs) == 1:
            continue
        node_map = build_node_index_map(circ_data)
        drivers.setdefault(circ_indxs, {idx: [] for idx in node_map.values()})
        for i, blk in enumerate(instance_blocks(circ_data.get("behav_blcks"))):
            child_data = read_yml(Path(circuit_lib_dir) / f"{blk['module']}.yml")
            if child_data is None:
                continue
            for parent_node, child_pin in iter_instance_output_drivers(
                circ_data, child_data, blk.get("ports", []) or []
            ):
                node_idx = node_map.get(parent_node)
                if node_idx is not None:
                    drivers[circ_indxs][node_idx] += leaf_output_drivers(
                        blk["module"], child_pin, circuit_lib_dir, read_yml,
                        scope=circ_indxs + (i,) if with_scope else None)
    return drivers


def build_load_table(
    top_module: str,
    circuit_lib_dir: str | Path,
    read_yml: Callable[[str | Path], dict[str, Any] | None],
    with_scope: bool = False,
) -> dict[tuple[int, ...], dict[int, list[tuple]]]:
    """Build a table of child-module input-pin loads per parent node.

    Returns ``{circIndxs: {nodeIndx: [(child_module, child_pin), ...]}}``;
    with_scope adds the child's circIndxs: ``(child_module, child_pin,
    child_indxs)``.
    The table can then be combined with ``input_capacitances.yml`` to compute
    ``sink_capac`` for each node.
    """
    loads: dict[tuple[int, ...], dict[int, list[tuple[str, str]]]] = {}

    for circ_indxs, module, circ_data in walk_hierarchy(
        top_module, circuit_lib_dir, read_yml
    ):
        # Skip the implicit testbench scope — it has no instances of its own.
        if len(circ_indxs) == 1:
            continue

        node_map = build_node_index_map(circ_data)
        loads.setdefault(circ_indxs, {idx: [] for idx in node_map.values()})

        for i, blk in enumerate(instance_blocks(circ_data.get("behav_blcks"))):
            child_module = blk["module"]
            child_path = Path(circuit_lib_dir) / f"{child_module}.yml"
            child_data = read_yml(child_path)
            if child_data is None:
                continue
            for parent_node, child_pin in iter_instance_input_loads(
                circ_data, child_data, blk.get("ports", []) or []
            ):
                node_idx = node_map.get(parent_node)
                if node_idx is None:
                    continue
                loads[circ_indxs][node_idx].append(
                    (child_module, child_pin, circ_indxs + (i,)) if with_scope
                    else (child_module, child_pin))

    return loads
