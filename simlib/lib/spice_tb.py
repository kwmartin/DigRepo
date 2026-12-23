"""SPICE test-bench generation (options, params, DUT, sources, saves, analysis line), the PWL and source-value
utilities, and ngspice output filtering. Analog simulation code. Moved verbatim from run_sim_ui.py (stage 2 of
~/.claude/plans/analog-digital-sim-split.md).
"""

import re
from pathlib import Path
from collections import defaultdict
from string import Template
import lib.glbls as glbls
from lib.glbls import rd_file, wrt_file, rd_yml, wrt_yml
from lib.templates import testbench_tb
from lib.tb_parser import strip_bus_brackets
from lib.spice_netlist import SubcktInfo
from lib.sim_common import (
    _ANALYSIS_CMD_RE,
    _CONTROL_RE,
    _LET_AN_RE,
    _archive_to_dir,
    _extract_control_block,
    _node_states,
    _ordered_children,
    full_save_on,
    any_nosave,
    node_is_saved,
)

# ══════════════════════════════════════════════════════════════════════════════
# Group 4b — Testbench generation
# ══════════════════════════════════════════════════════════════════════════════

# A pre_osdi line (the compiled transistor models ngspice loads) in a .control block.
_PRE_OSDI_RE = re.compile(r'^[ \t]*pre_osdi\b[^\n]*\n?', re.IGNORECASE | re.MULTILINE)


def _splice_pre_osdi(kept_ctrl: str, new_ctrl: str) -> str:
    """The kept (customised) .control block with its pre_osdi lines replaced by the template's.

    The model library belongs to the netlist header (.include of std28_models.inc), which is always
    regenerated; a customised block that kept the old pre_osdi left the two inconsistent (SimLib
    f383003a, 2026-12-02: 99 benches failed with "Unknown model type std28_bsimimg")."""
    new_lines = ''.join(m.group(0) if m.group(0).endswith('\n') else m.group(0) + '\n'
                        for m in _PRE_OSDI_RE.finditer(new_ctrl))
    if not new_lines:
        return kept_ctrl
    m = _PRE_OSDI_RE.search(kept_ctrl)
    at = m.start() if m else kept_ctrl.index('\n') + 1          # where the old line was, else after .control
    body = _PRE_OSDI_RE.sub('', kept_ctrl)
    at = min(at, len(body))
    return body[:at] + new_lines + body[at:]

def gen_options_lines(options: dict) -> str:
    """Return .option and .temp lines from an options dict."""
    opts = {k: v for k, v in options.items() if k != 'temp'}
    parts = ['.option ' + ' '.join(f'{k}={v}' for k, v in opts.items())] if opts else []
    if 'temp' in options:
        parts.append(f'.temp {options["temp"]}')
    return '\n'.join(parts)


def gen_param_lines(params: dict) -> str:
    """Return a .param block from a params dict."""
    if not params:
        return ''
    lines = ['.param'] + [f'+ {k}={v}' for k, v in params.items()]
    return '\n'.join(lines)


def gen_dut_line(sym_name: str, ports: list[str], source_vals: dict | None = None) -> str:
    """Return the XDUT instance line for the DUT.

    For NODE-type sources the port is connected to the named net rather than
    its own port name, e.g. J→QN produces XDUT QN … JKR_4X2.
    """
    nets = []
    for port in ports:
        spec = source_vals.get(port, {}) if source_vals else {}
        if isinstance(spec, dict) and spec.get('type') == 'NODE':
            node = spec.get('node', '').strip()
            nets.append(node if node else port)
        else:
            nets.append(port)
    return 'XDUT ' + ' '.join(nets) + ' ' + sym_name


_CLK_EXACT = frozenset({'CLK', 'CL', 'CK', 'CP'})
_RESET_TOKS = ('INIT', 'RESET', 'RST')
_ACTIVE_LOW_RE = re.compile(r'_?[NB]$')


def _port_type(port: str) -> str:
    """Return 'clk', 'reset', or 'other' based on port name (case-insensitive)."""
    pu = port.upper()
    if pu in _CLK_EXACT or 'CLK' in pu or 'CLOCK' in pu:
        return 'clk'
    if any(tok in pu for tok in _RESET_TOKS):
        return 'reset'
    return 'other'


def _suggest_source_spec(port: str, direction: str, params: dict) -> dict:
    """Suggest a default source spec dict for a DUT port.

    Power/ground ports → DC.
    Clock-like names (CLK, CL, CK, CP, CLOCK, …) → PULSE from clk_defaults.
    Reset/init-like names (INIT, RESET, RST, …) → PULSE from reset_defaults.
      Active-low variants (ending in N/B or _N/_B) have V1↔V2 swapped.
    Everything else → DC 0.
    """
    if direction == 'out':
        return {'type': 'DC', 'v': ''}
    pu = port.upper()
    if 'VDD_18' in pu or 'VDD18' in pu:
        return {'type': 'DC', 'v': "'VDD_18'"}
    if pu in ('VDD', 'VDDA', 'VDDIO', 'VDD_DIG'):
        return {'type': 'DC', 'v': "'VDD'"}
    if pu in ('VSS', 'GND', 'VSSA', 'VSSB', 'VSSIO'):
        return {'type': 'DC', 'v': '0'}
    ptype = _port_type(port)
    if ptype == 'clk':
        return {'type': 'PULSE', **glbls.clk_defaults}
    if ptype == 'reset':
        spec = {'type': 'PULSE', **glbls.reset_defaults}
        if _ACTIVE_LOW_RE.search(pu):
            spec['v1'], spec['v2'] = spec['v2'], spec['v1']
        return spec
    return {'type': 'DC', 'v': '0'}


_BUS_PORT_RE = re.compile(r'^(.*)\[(\d+)\]$')


def _detect_buses(
    ports: list[str], port_dirs: dict[str, str]
) -> dict[str, list[tuple[int, str]]]:
    """Group ports named NAME[n] into buses, keyed by NAME.

    Only groups with more than one member, all of them input ports, are
    returned — output/monitor buses (e.g. QD_[...]) are skipped since there's
    nothing to drive. Members are sorted MSB-first (descending bit index).
    """
    groups: dict[str, list[tuple[int, str]]] = defaultdict(list)
    for port in ports:
        m = _BUS_PORT_RE.match(port)
        if m:
            groups[m.group(1)].append((int(m.group(2)), port))
    buses = {}
    for base, members in groups.items():
        if len(members) < 2:
            continue
        if any(port_dirs.get(p, 'in') != 'in' for _, p in members):
            continue
        buses[base] = sorted(members, key=lambda t: -t[0])
    return buses


def gen_set_lines(set_vals: dict) -> str:
    """Return ngspice 'set' commands for the .control block."""
    return '\n'.join(f'set {k}={v}' for k, v in set_vals.items())


def _source_net_name(port: str, internal_nets: set[str] | None = None) -> str:
    """Resolve the real flattened SPICE net name for a DUT top-level port.

    Same inconsistency as _flat_raw_name(), on the source-generation side:
    xschem sometimes keeps bracket notation in the flattened net a bus port
    connects to (TST_CMPL12's real net is 'IN[0]', bracketed) and sometimes
    strips it (TST_ACCUM3's real net is 'FRQ33'). Unlike _flat_raw_name(),
    this runs before simulation, so there's no .raw file to check — but
    SubcktInfo.internal_nets (every net the flattened body actually
    references that isn't itself a declared port) already reveals which
    form this design uses: if the stripped form shows up there, that's the
    net the DUT body really connects to; otherwise the port name itself
    (brackets and all) is the real net, since a net matching the port name
    literally is excluded from internal_nets by construction.
    """
    if internal_nets is not None:
        stripped = strip_bus_brackets(port)
        if stripped.lower() in internal_nets:
            return stripped
    return port


def gen_source_lines(ports: list[str], port_dirs: dict, source_vals: dict,
                      internal_nets: set[str] | None = None) -> str:
    """Return V-source lines for all DUT ports that have a non-empty source spec."""
    lines = []
    for port in ports:
        spec = source_vals.get(port, {})
        # source_vals is keyed on the port name as parsed (may carry xschem's
        # bus brackets, e.g. 'FRQ[5]'); resolve which form the flattened DUT
        # body actually uses per-design instead of assuming (see
        # _source_net_name).
        net = _source_net_name(port, internal_nets)
        if isinstance(spec, str):                    # backward compat: plain string
            if spec.strip():
                lines.append(f'V{net} {net} 0 {spec.strip()}')
            continue
        if not isinstance(spec, dict):
            continue
        stype = spec.get('type', 'DC')
        if stype == 'DC':
            v = _spice_level(spec.get('v', ''))
            if v:
                lines.append(f'V{net} {net} 0 {v}')
        elif stype == 'PULSE':
            v1  = spec.get('v1',  '0')
            v2  = spec.get('v2',  "'VDD'")
            td  = spec.get('td',  '0')
            tr  = spec.get('tr',  '1p')
            tf  = spec.get('tf',  '1p')
            pw  = spec.get('pw',  '4p')
            per = spec.get('per', '10p')
            np_ = spec.get('np',  '').strip()
            args = ' '.join([_spice_level(v1), _spice_level(v2)]
                            + [_spice_expr(a) for a in (td, tr, tf, pw, per)])
            if np_:
                args += f' {_spice_expr(np_)}'
            lines.append(f'V{net} {net} 0 PULSE({args})')
        elif stype == 'SINE':
            vo    = spec.get('vo',    '0')
            va    = spec.get('va',    "'VDD'")
            freq  = spec.get('freq',  '1g')
            td    = spec.get('td',    '0')
            theta = spec.get('theta', '0')
            phase = spec.get('phase', '0')
            args = ' '.join(_spice_expr(a) for a in (vo, va, freq, td, theta, phase))
            lines.append(f'V{net} {net} 0 SIN({args})')
        elif stype == 'PWL':
            points = spec.get('points', [])
            if points:
                try:
                    starts_at_zero = _spice_val_to_float(str(points[0][0])) == 0.0
                except ValueError:
                    starts_at_zero = False
                if not starts_at_zero:
                    # Anchor every PWL source at t=0 so its value is defined
                    # from the start of the simulation, holding whatever
                    # value the (now second) point specifies.
                    points = [['0', points[0][1]]] + list(points)
                pwl_lines = [f'V{net} {net} 0 PWL(']
                pwl_lines += [f'+ {_spice_expr(t)} {_spice_level(v)}' for t, v in points]
                pwl_lines[-1] += ')'
                lines.append('\n'.join(pwl_lines))
        elif stype == 'NODE':
            pass  # connection is made via the XDUT net list; no source needed
        elif stype == 'placeholder':
            lines.append(f'* PLACEHOLDER: V{net} {net} 0 ???  ; edit this line manually')
    return '\n'.join(lines)


def _collect_hier_saves(
    sc: SubcktInfo, path_prefix: str, ngspice_prefix: str, nodes: list[str]
):
    """Append ngspice save paths for all internal voltage nodes with save=True.

    path_prefix  — xdut-rooted key into _node_states (e.g. 'xdut.xinv_idl')
    ngspice_prefix — actual ngspice hierarchy path without 'xdut.' (e.g. 'xinv_idl').
                     Empty string for the flat DUT top level where all instances
                     appear directly in the testbench (no XDUT wrapper).

    Ports are skipped — they are named by their testbench-level net.
    Parallel instances contribute only one representative entry.
    """
    sc_states = _node_states.get(path_prefix, {})
    for node in sc.internal_nets:
        if node_is_saved(sc_states.get(node, {})):
            if ngspice_prefix:
                nodes.append(f'v({ngspice_prefix}.{node.lower()})')
            else:
                nodes.append(f'v({node.lower()})')
    for _, child_sc, inst_suffix, _, _ in _ordered_children(sc):
        child_ng = f'{ngspice_prefix}.{inst_suffix}' if ngspice_prefix else inst_suffix
        _collect_hier_saves(
            child_sc, f'{path_prefix}.{inst_suffix}', child_ng, nodes
        )


def _collect_vsrc_saves(
    sc: SubcktInfo, path_prefix: str, ngspice_prefix: str, nodes: list[str]
):
    """Append explicit save commands for V-source branch currents with save=True.

    These are needed even with 'save all' because ngspice does not write branch
    currents unless .options savecurrents is set or explicit save i(...) commands
    are present.  Walking the hierarchy ensures every VPRB1-style permanent
    V-source inside subcircuits is covered.
    """
    sc_states = _node_states.get(path_prefix, {})
    for vsrc in sc.vsrcs:
        inode = f'I({vsrc})'
        if node_is_saved(sc_states.get(inode, {})):
            if ngspice_prefix:
                nodes.append(f'i(v.{ngspice_prefix}.{vsrc.lower()})')
            else:
                nodes.append(f'i({vsrc.lower()})')
    for _, child_sc, inst_suffix, _, _ in _ordered_children(sc):
        child_ng = f'{ngspice_prefix}.{inst_suffix}' if ngspice_prefix else inst_suffix
        _collect_vsrc_saves(
            child_sc, f'{path_prefix}.{inst_suffix}', child_ng, nodes
        )


def _chunk_save_tokens(tokens: list[str], max_per_statement: int = 900) -> list[str]:
    """Split a token list into multiple 'save v(a) v(b) …' statements.

    ngspice's ``save`` command silently rejects the entire statement with
    "save: too many args." once the argument count exceeds an internal cap
    (~1000 — see LOTS in ngspice's cpdefs.h).  ``save`` is cumulative across
    separate statements, so splitting into multiple back-to-back calls is
    safe.
    """
    if not tokens:
        return []
    lines: list[str] = []
    for start in range(0, len(tokens), max_per_statement):
        group = tokens[start:start + max_per_statement]
        lines.append('save ' + ' '.join(group))
    return lines


def gen_save_lines(top: SubcktInfo, source_vals: dict | None = None) -> str:
    """Return save command(s) for nodes marked save=True across the full hierarchy.

    The testbench template has no XDUT wrapper — DUT instances appear at the
    testbench top level, so ngspice paths have no 'xdut.' prefix.

    With Save All Nodes on (sim_common.full_save_on(): the Main UI switch, or
    any headless run), emit 'save all' (run_sim_ui then replaces it by the
    explicit list of lib/save_list.py). Otherwise build an explicit list of
    the nodes whose Save or Display box is ticked (sim_common.node_is_saved);
    the supply-current probes are added by run_sim_ui._on_run. If nothing is
    ticked, the top-level ports are saved, since ngspice with no `save`
    statement at all would save every node.

    Always appends explicit 'save i(v.path.vsrc)' lines for the saved V-source
    branch currents so they reach the raw file even without savecurrents.
    """
    vsrc_nodes: list[str] = []
    _collect_vsrc_saves(top, 'xdut', '', vsrc_nodes)
    vsrc_line = ('save ' + ' '.join(vsrc_nodes)) if vsrc_nodes else ''

    if not full_save_on() or any_nosave():          # exclusions: node by node (node_is_saved)
        nodes: list[str] = []
        top_states = _node_states.get('xdut', {})
        internal_nets = {n.lower() for n in top.internal_nets}
        port_tokens = [f'v({_source_net_name(p, internal_nets).lower()})' for p in top.ports]
        for port, token in zip(top.ports, port_tokens):
            if node_is_saved(top_states.get(port, {})):
                nodes.append(token)
        _collect_hier_saves(top, 'xdut', '', nodes)
        if not nodes and not vsrc_nodes:
            nodes = port_tokens
        # Chunk into multiple save statements (ngspice ~900 arg limit).
        save_stmts = _chunk_save_tokens(nodes)
        if vsrc_line:
            save_stmts.append(vsrc_line)
        return '\n'.join(save_stmts)

    # Save All Nodes: 'save all'.
    if vsrc_line:
        return f'save all\n{vsrc_line}'
    return 'save all'


def _ui_save_tokens(top: SubcktInfo) -> list[str]:
    """Return bare 'save'-statement tokens for every node currently marked
    Display=True or Save=True in _node_states, across the whole hierarchy.

    This is File Mode's equivalent of gen_save_lines() — used to fold the
    Node table's current selections (and actions like Probe Children)
    straight into an existing hand-authored testbench's save list on every
    Run, instead of relying on the Diagnostics dialog's reactive 'Add to
    save list' fix after a run has already missed them.

    Token conventions match _diag_token_from_raw_sig() / the existing
    hand-curated save list: top-level ports use their real flattened
    lowercase net name (see _source_net_name — bracketed or stripped
    depending on the design), internal nodes use the dotted ngspice
    hierarchy path, and V-source branch currents use 'v.<path>.<vsrc>'.
    """
    tokens: list[str] = []

    top_states = _node_states.get('xdut', {})
    internal_nets = {n.lower() for n in top.internal_nets}
    for port in top.ports:
        st = top_states.get(port, {})
        if node_is_saved(st):
            tokens.append(_source_net_name(port, internal_nets).lower())

    def _walk(sc: SubcktInfo, path_prefix: str, ngspice_prefix: str):
        sc_states = _node_states.get(path_prefix, {})
        for node in sc.internal_nets:
            st = sc_states.get(node, {})
            if node_is_saved(st):
                token = f'{ngspice_prefix}.{node.lower()}' if ngspice_prefix else node.lower()
                tokens.append(token)
        for vsrc in sc.vsrcs:
            st = sc_states.get(f'I({vsrc})', {})
            if node_is_saved(st):
                token = (f'v.{ngspice_prefix}.{vsrc.lower()}' if ngspice_prefix
                          else f'v.{vsrc.lower()}')
                tokens.append(token)
        for _, child_sc, inst_suffix, _, _ in _ordered_children(sc):
            child_ng = f'{ngspice_prefix}.{inst_suffix}' if ngspice_prefix else inst_suffix
            _walk(child_sc, f'{path_prefix}.{inst_suffix}', child_ng)

    _walk(top, 'xdut', '')
    return tokens


def _eng_fmt(val: float, unit: str) -> str:
    """Format val in the most readable engineering prefix for unit."""
    abs_val = abs(val)
    if abs_val >= 1e-3:
        return f'{val * 1e3:+.4f} m{unit}'
    if abs_val >= 1e-6:
        return f'{val * 1e6:+.4f} µ{unit}'
    if abs_val >= 1e-9:
        return f'{val * 1e9:+.4f} n{unit}'
    if abs_val >= 1e-12:
        return f'{val * 1e12:+.4f} p{unit}'
    return f'{val:+.4e} {unit}'


def _save_measurement(meas_path: 'Path', category: str, key: str, data: dict):
    """Upsert one measurement result into Measurements.yml.

    Creates the file if absent; updates an existing entry with the same key.
    """
    try:
        existing = rd_yml(str(meas_path)) if meas_path.exists() else {}
        if not isinstance(existing, dict):
            existing = {}
    except Exception:
        existing = {}
    cat = existing.get(category)
    if not isinstance(cat, dict):
        cat = {}
    cat[key] = data
    existing[category] = cat
    try:
        wrt_yml(str(meas_path), existing)
    except Exception as exc:
        print(f'[measurements] write failed: {exc}')


# ── initial node voltages (<bench>/nodeset.yml) ──────────────────────────────
# Plan: ~/.claude/plans/nodeset-initial-node-voltages.md (designer, 2026-11-07).

NODESET_FILE  = 'nodeset.yml'
NODESET_MODES = ('nodeset', 'ic')
_NODESET_FMT  = Path(__file__).with_name('nodeset.yaml')
_BUS_RANGE_RE = re.compile(r'^(.*)\[(\d+):(\d+)\]$')

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)


def load_nodeset(proj_dir: Path) -> dict:
    """<bench>/nodeset.yml as {'mode': 'nodeset'|'ic', 'nodes': {name: value}}.
    A missing or empty file gives no nodes (and nothing is written)."""
    path = Path(proj_dir) / NODESET_FILE
    data = rd_yml(str(path)) if path.exists() else None
    data = data if isinstance(data, dict) else {}
    mode = str(data.get('mode', 'nodeset')).strip().lower()
    if mode not in NODESET_MODES:
        print(f'[nodeset] {path}: mode {mode!r} is not one of {NODESET_MODES}; using nodeset')
        mode = 'nodeset'
    nodes = data.get('nodes') or {}
    nodes = {str(k).strip(): str(v).strip() for k, v in nodes.items()
             if str(k).strip() and str(v).strip()} if isinstance(nodes, dict) else {}
    return {'mode': mode, 'nodes': nodes}


def save_nodeset(proj_dir: Path, nodeset: dict):
    """Write <bench>/nodeset.yml (an empty node list means no nodeset lines)."""
    wrt_yml(str(Path(proj_dir) / NODESET_FILE),
            {'mode': nodeset.get('mode', 'nodeset'), 'nodes': dict(nodeset.get('nodes', {}))})


def expand_node_range(name: str) -> list[str]:
    """'xosc.php[0:3]' -> xosc.php[0] .. xosc.php[3] (in the order written);
    anything else is one name."""
    m = _BUS_RANGE_RE.match(name)
    if not m:
        return [name]
    base, a, b = m.group(1), int(m.group(2)), int(m.group(3))
    step = 1 if b >= a else -1
    return [setTmplt('$b[$i]', {'b': base, 'i': i}) for i in range(a, b + step, step)]


def netlist_node_names(top: SubcktInfo) -> set[str]:
    """Every node name ngspice knows in the flattened netlist, lower case: the top-level ports
    (as _source_net_name resolves them), top-level internal nets, and every subcircuit's internal
    nets under its instance path (xosc.php[0], xosc.xosc[0].xph_bf1[0].initn)."""
    names: set[str] = set()
    internal = {n.lower() for n in top.internal_nets}
    for port in top.ports:
        names.add(_source_net_name(port, internal).lower())

    def walk(sc: SubcktInfo, prefix: str, seen: tuple):
        for net in sc.internal_nets:
            names.add(f'{prefix}.{net.lower()}' if prefix else net.lower())
        for inst in sc.instances:
            child = sc.children.get(inst['subckt'])
            if child is None or child.name in seen:
                continue
            path = f"{prefix}.{inst['name'].lower()}" if prefix else inst['name'].lower()
            walk(child, path, seen + (child.name,))

    walk(top, '', (top.name,))
    return names


def gen_nodeset_lines(nodeset: dict, top: SubcktInfo | None = None) -> str:
    """The .nodeset (or .ic) lines for a nodeset dict from load_nodeset, '' when it has no nodes.
    Bus ranges are expanded; values go through _spice_expr (VDD -> 'VDD', as sources.yml).
    With top given, a node not in the netlist is reported and left out."""
    nodes = nodeset.get('nodes') or {}
    if not nodes:
        return ''
    fmt   = rd_yml(str(_NODESET_FMT))
    mode  = nodeset.get('mode', 'nodeset')
    known = netlist_node_names(top) if top is not None else None
    items = []
    for name, value in nodes.items():
        for node in expand_node_range(name.lower()):
            if known is not None and node not in known:
                print(f'[nodeset] {node} is not a node of the netlist; left out')
                continue
            items.append(setTmplt(fmt['item'], {'node': node, 'value': _spice_expr(value)}))
    if not items:
        return ''
    n = int(fmt['per_line'])
    chunks = [' '.join(items[i:i + n]) for i in range(0, len(items), n)]
    lines = [setTmplt(fmt['comment'], {'mode': mode}),
             setTmplt(fmt['first'], {'directive': fmt['directive'][mode], 'items': chunks[0]})]
    lines += [setTmplt(fmt['cont'], {'items': c}) for c in chunks[1:]]
    return '\n'.join(lines)


def nodeset_uic(nodeset: dict, sim_type: str) -> str:
    """' uic' for the tran line when the nodeset is in ic mode and has nodes, else ''."""
    if sim_type != 'tran' or nodeset.get('mode') != 'ic' or not nodeset.get('nodes'):
        return ''
    return rd_yml(str(_NODESET_FMT))['uic']


def gen_testbench(sym_name: str, proj_dir: Path, top: SubcktInfo,
                  params: dict, options: dict, source_vals: dict,
                  set_vals: dict,
                  sim_type: str, sim_analysis_params: dict) -> Path:
    """Write and return the path of the generated testbench.

    Output: proj_dir/<sym_name>_tb.sp
    """
    raw_file          = str(proj_dir / (sym_name + '.raw'))
    nodeset           = load_nodeset(proj_dir)
    analysis_cmd      = (build_analysis_line(sim_type, sim_analysis_params)
                         + nodeset_uic(nodeset, sim_type))
    analysis_csparams = _gen_analysis_csparams(sim_type, sim_analysis_params)
    source_lines      = gen_source_lines(top.ports, top.port_dirs, source_vals,
                                         {n.lower() for n in top.internal_nets})
    # The initial node voltages follow the sources; with no nodeset.yml nothing is added,
    # so every other bench's testbench stays byte-identical.
    nodeset_lines     = gen_nodeset_lines(nodeset, top)
    if nodeset_lines:
        source_lines = (setTmplt('$src\n\n$ns', {'src': source_lines, 'ns': nodeset_lines})
                        if source_lines else nodeset_lines)

    text = Template(testbench_tb).substitute(
        symbol_name       = sym_name,
        options_lines     = gen_options_lines(options),
        param_lines       = gen_param_lines(params),
        source_lines      = source_lines,
        set_lines         = gen_set_lines(set_vals),
        save_lines        = gen_save_lines(top, source_vals),
        analysis_csparams = analysis_csparams,
        analysis_cmd      = analysis_cmd,
        raw_file          = raw_file,
    )

    tb_path = proj_dir / (sym_name + '_tb.sp')
    if tb_path.exists():
        existing_text = rd_file(str(tb_path))
        existing_ctrl = _extract_control_block(existing_text)
        new_ctrl      = _extract_control_block(text)
        if (existing_ctrl is not None and new_ctrl is not None
                and existing_ctrl.strip() != new_ctrl.strip()):
            # User has customised the control block — preserve it but always
            # splice in the current analysis line so sim params take effect,
            # and the template's pre_osdi line so the models match the header.
            # Strip legacy "let __xxx__ = ..." lines left by old code paths.
            cleaned_ctrl = _splice_pre_osdi(_LET_AN_RE.sub('', existing_ctrl), new_ctrl)
            updated_ctrl = _ANALYSIS_CMD_RE.sub(
                analysis_cmd.rstrip('\n'), cleaned_ctrl, count=1)
            text = _CONTROL_RE.sub(updated_ctrl, text, count=1)
        if existing_text != text:
            arch = _archive_to_dir(tb_path)
            print(f'[run_sim_ui] Archived previous testbench: archives/{arch.name}')
    wrt_file(str(tb_path), text)
    return tb_path


def _has_param_refs(v: str) -> bool:
    """True if v contains standalone .param identifier tokens (needs .csparam)."""
    s = str(v).strip().strip('{}').strip()
    if not s:
        return False
    if re.match(r'^\$&__[a-z]+__$', s, re.IGNORECASE):
        return False
    normalized = re.sub(r'\$&', '', s)
    converted  = re.sub(r'\b([A-Za-z_][A-Za-z_0-9]*)\b', '\x00', normalized)
    return converted != normalized


def _csparam_ref(field: str, v: str) -> str:
    """Return $&__field__ if v has .param refs, else return v stripped of artifacts."""
    s = str(v).strip().strip('{}').strip()
    return f'$&__{field}__' if _has_param_refs(s) else s


def _gen_analysis_csparams(sim_type: str, params: dict) -> str:
    """Return concatenated .csparam __field__='expr' lines for expression params."""
    _blank = lambda v: not v or str(v).strip().lower() in ('none', '')
    if sim_type == 'tran':
        fields = [('tstep', '1p'), ('tstop', '10n'), ('tstart', ''), ('tmax', '')]
    elif sim_type == 'ac':
        fields = [('nd', '10'), ('fstart', '1k'), ('fstop', '100g')]
    elif sim_type == 'dc':
        fields = [('vstart', '0'), ('vstop', '1'), ('vincr', '0.01')]
    else:
        fields = []
    lines = []
    for field, default in fields:
        raw = params.get(field, default)
        if _blank(raw):
            continue
        v = str(raw).strip().strip('{}').strip()
        if v and _has_param_refs(v):
            lines.append(f".csparam __{field}__='{v}'\n")
    return ''.join(lines)


def build_analysis_line(sim_type: str, params: dict) -> str:
    """Return the single-line ngspice analysis command for use inside .control.

    Expression parameters are referenced via $&__field__; the expressions are
    placed in the deck as .csparam __field__='EXPR' by gen_testbench.
    """
    if sim_type == 'tran':
        _blank = lambda v: not v or str(v).strip().lower() in ('none', '')
        tstep  = _csparam_ref('tstep',  params.get('tstep', '1p'))
        tstop  = _csparam_ref('tstop',  params.get('tstop', '10n'))
        ts_raw = params.get('tstart', '')
        tm_raw = params.get('tmax',   '')
        tstart = '' if _blank(ts_raw) else _csparam_ref('tstart', str(ts_raw).strip())
        tmax   = '' if _blank(tm_raw) else _csparam_ref('tmax',   str(tm_raw).strip())
        parts = ['tran', tstep, tstop]
        if tstart and tstart != '0':
            parts.append(tstart)
            if tmax:
                parts.append(tmax)
        elif tmax:
            parts += ['0', tmax]
        return ' '.join(parts)

    if sim_type == 'ac':
        nd     = _csparam_ref('nd',     params.get('nd',    '10'))
        fstart = _csparam_ref('fstart', params.get('fstart', '1k'))
        fstop  = _csparam_ref('fstop',  params.get('fstop', '100g'))
        return f"ac {params.get('variation','dec')} {nd} {fstart} {fstop}"

    if sim_type == 'dc':
        vstart = _csparam_ref('vstart', params.get('vstart', '0'))
        vstop  = _csparam_ref('vstop',  params.get('vstop',  '1'))
        vincr  = _csparam_ref('vincr',  params.get('vincr',  '0.01'))
        return f"dc {params.get('srcnam','V1')} {vstart} {vstop} {vincr}"

    if sim_type == 'op':
        return 'op'

    return sim_type


def _project_tran_path(proj_dir: Path | None) -> Path | None:
    """A testbench's own tran settings, NgSpice/<tb>/tran.yml, if it has one
    (written by run_record.py for a regenerated characterization run)."""
    if proj_dir is None:
        return None
    path = Path(proj_dir) / 'tran.yml'
    return path if path.exists() else None


def analysis_params(sim_type: str, proj_dir: Path | None) -> dict:
    """The analysis parameters for a run: the testbench's tran.yml for a
    .tran when it has one, else the global glbls.sim_params."""
    own = _project_tran_path(proj_dir) if sim_type == 'tran' else None
    if own is not None:
        return dict(rd_yml(str(own)) or {})
    return glbls.sim_params.get(sim_type, {})


# ══════════════════════════════════════════════════════════════════════════════
# Group 4c-extra — PWL source utilities
# ══════════════════════════════════════════════════════════════════════════════

_SPICE_UNITS: dict[str, float] = {
    'f': 1e-15, 'p': 1e-12, 'n': 1e-9, 'u': 1e-6,
    'µ': 1e-6, 'm': 1e-3, 'k': 1e3, 'meg': 1e6, 'g': 1e9, 't': 1e12,
}


def _spice_val_to_float(s: str) -> float:
    """Convert a SPICE value string to a float in SI units ('24p' → 24e-12)."""
    s = s.strip().lower()
    try:
        return float(s)
    except ValueError:
        pass
    for suffix in ('meg', 'f', 'p', 'n', 'u', 'µ', 'm', 'k', 'g', 't'):
        if s.endswith(suffix):
            try:
                return float(s[:-len(suffix)]) * _SPICE_UNITS[suffix]
            except ValueError:
                break
    raise ValueError(f'Cannot parse SPICE value: {s!r}')


def _spice_expr(val) -> str:
    """A source parameter as ngspice must read it: a number ('0', '24p',
    '1e-9') or a value already in quotes or braces is kept; anything else
    ('1*PER', 'VDD', 'RESET_TM+2*PER') is single-quoted, so the designer
    types 1*PER in the source dialogs, not '1*PER' (designer, 2026-10-28)."""
    s = str(val).strip()
    if not s or s[0] in "'{":
        return s
    try:
        _spice_val_to_float(s)
        return s
    except ValueError:
        return f"'{s}'"


def _spice_level(val) -> str:
    """A digital source level: 1 is logic high, 'VDD', not 1 V; 0 stays 0 V.
    Waveforms are written in 1s, 0s and PERs, not absolute voltages and
    times (designer, 2026-10-28)."""
    return "'VDD'" if str(val).strip() == '1' else _spice_expr(val)


def _waveform_expr_to_ps(expr, constants_map: dict) -> float:
    """Evaluate a waveform_edit time expression to picoseconds.

    Convention: PER=1 in the YAML means 1 picosecond per grid unit.
    '5*PER' with PER=1  →  5.0 ps.
    """
    if isinstance(expr, (int, float)):
        return float(expr)
    s = str(expr).strip()
    m = re.match(r'^([+-]?\d+(?:\.\d+)?)\s*\*\s*([A-Za-z_]\w*)$', s)
    if m:
        return float(m.group(1)) * constants_map.get(m.group(2), 1.0)
    try:
        return float(s)
    except ValueError:
        return 0.0


def _waveform_yaml_to_pwl(dct: dict, port: str, vdd_v: str,
                           tr_s: float = 1e-12) -> list | None:
    """Convert waveform_edit YAML (PER=1 ↔ 1 ps) to [[t_str, v_str], …].

    Returns None when no transitions are found for *port*.
    Each transition is rendered as a linear ramp of duration *tr_s* seconds.
    """
    constants_map: dict[str, float] = {}
    for item in dct.get('Constants', []):
        if isinstance(item, (list, tuple)) and len(item) == 2:
            try:
                constants_map[str(item[0])] = float(item[1])
            except (TypeError, ValueError):
                pass

    finish_ps = _waveform_expr_to_ps(dct.get('FinishTime', '24*PER'), constants_map)

    transitions: list[tuple[float, int]] = []
    for entry in dct.get('TimeSpcs', []):
        t_ps = _waveform_expr_to_ps(entry.get('tm', 0), constants_map)
        for item in entry.get('vls', []):
            if isinstance(item, (list, tuple)) and len(item) == 2:
                if str(item[0]) == port:
                    transitions.append((t_ps, int(item[1])))

    if not transitions:
        return None

    transitions.sort(key=lambda x: x[0])
    if transitions[0][0] > 0.0:
        transitions.insert(0, (0.0, transitions[0][1]))

    def _v(val: int) -> str:
        return '0' if val == 0 else vdd_v

    points: list[tuple[float, str]] = [(0.0, _v(transitions[0][1]))]
    for i in range(1, len(transitions)):
        t_s      = transitions[i][0] * 1e-12
        v_before = _v(transitions[i - 1][1])
        v_after  = _v(transitions[i][1])
        if v_before != v_after:
            t_rise = max(points[-1][0] + 1e-15, t_s - tr_s)
            points.append((t_rise, v_before))
            points.append((t_s,    v_after))

    t_end_s = finish_ps * 1e-12
    v_last  = _v(transitions[-1][1])
    if t_end_s > points[-1][0]:
        points.append((t_end_s, v_last))

    return [[f'{t:.6e}', v] for t, v in points]


# ngspice -b prints one "Reference value : <t>" progress line per saved time
# point (131,571 for a 13 ns TST_CNTRM8 run) -- dropped before echoing stdout.
_NG_PROGRESS_RE = re.compile(r'^\s*Reference value\s*:.*\n?', re.MULTILINE)


def _quiet_ngspice_stdout(stdout: str) -> str:
    """ngspice stdout without its per-time-point progress lines (replaced by
    one line saying how many were dropped)."""
    n = len(_NG_PROGRESS_RE.findall(stdout))
    if not n:
        return stdout
    return _NG_PROGRESS_RE.sub('', stdout).rstrip('\n') + (
        f'\n[run_sim_ui] ({n:,} ngspice "Reference value" progress lines not shown)\n')
