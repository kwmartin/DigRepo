# gen_verilog_tb.py
# Generate a first-iteration specs YAML and TB template Verilog from an
# xschem-exported Verilog netlist, without needing xschem or manual editing.
# Usage: vy gen_verilog_tb.py <path/to/MODULE.v> [--per N] [--finish EXPR] [--auto] [--sandbox]

import sys
import os
import re
import math
import time
import argparse
import hashlib
import subprocess
from pathlib import Path

# ── path setup ────────────────────────────────────────────────────────────────
_SCRIPT_DIR = Path(__file__).resolve().parent
_LIB_DIR = str(_SCRIPT_DIR / 'lib') + '/'
if _LIB_DIR not in sys.path:
    sys.path.insert(0, _LIB_DIR)

import glbls
from glbls import rd_file, wrt_file, rd_yml, wrt_yml, flow_list
from lib.utils import sync_all_specs, _merge_time_spcs
from lib.deps import write_dep_entry, read_deps, is_stale, run_needed_steps
from lib.verilog_fixups import fix_array_power_pins, fix_row_bus_ports
import circuit_defaults
import bus_label_check

# ── Swift viewer constants ────────────────────────────────────────────────────
_SWIFT_CFG_PATH      = '/home/Dropbox/programming/Swift/TwosCmplt/Config.yaml'
_SWIFT_IVERILOG_CFG  = '/home/Dropbox/programming/Swift/TwosCmplt/swift_iverilog_config.yaml'
_WAVE_DISPLAY_PY     = '/home/Dropbox/programming/Swift/TwosCmplt/tools/wave_display.py'
_swift_cfg           = rd_yml(_SWIFT_CFG_PATH) or {}
_swift_iverilog_cfg  = rd_yml(_SWIFT_IVERILOG_CFG) or {}
_SWIFT_DUMP_DIR      = _swift_cfg.get('directories', {}).get(
                           'dumpDir',
                           '/home/Dropbox/programming/Swift/TwosCmplt/Resources/DumpDir/')
_SWIFT_IVERILOG_SPCS = _swift_iverilog_cfg.get('directories', {}).get(
                           'specsLib',
                           '/home/Dropbox/programming/Swift/TwosCmplt/Resources/IVerilogSpcs/')
_SWIFT_SIM_RUNNER    = _swift_cfg.get('fileNames', {}).get(
                           'simRunner',
                           '/home/Dropbox/programming/Swift/TwosCmplt/.build/debug/SimRun')

# ══════════════════════════════════════════════════════════════════════════════
# Group 1 — Argument handling
# ══════════════════════════════════════════════════════════════════════════════

def parse_args():
    p = argparse.ArgumentParser(
        description='Generate TB specs YAML + template Verilog from a Verilog netlist.')
    p.add_argument('verilog_file',
                   help='Expanded Verilog netlist (e.g. ../simulations/QD_DDFS5.v)')
    p.add_argument('--per', type=int, default=1000,
                   help='Clock period PER (default: 1000)')
    p.add_argument('--finish', default='64*PER',
                   help='FinishTime expression (default: 64*PER)')
    p.add_argument('--auto', action='store_true',
                   help='Skip review dialog and write files immediately')
    p.add_argument('--force', action='store_true',
                   help='Overwrite specs files even if they lack the generated:true marker')
    p.add_argument('--sandbox', action='store_true',
                   help='Write outputs to ../Sandbox/{modules,simulations}/ instead of production dirs')
    p.add_argument('--review-only', action='store_true',
                   help='Skip the pipeline and open the review dialog using existing .unl/CircuitLib files')
    p.add_argument('--ensure-pipeline', action='store_true',
                   help='Internal: run the pipeline only if stale, then exit (no dialog/write)')
    p.add_argument('--ensure-tb', action='store_true',
                   help='Internal: run the pipeline if stale, then refresh the TB template '
                        'if its embedded netlist snapshot is stale (e.g. after a schematic '
                        'instance rename). Also regenerates the specs file, but only if its '
                        'classified ports no longer match the module\'s current I/O ports -- '
                        'otherwise leaves it untouched. Exits without a dialog.')
    return p.parse_args()


# ══════════════════════════════════════════════════════════════════════════════
# Group 1b — Output path resolution
# ══════════════════════════════════════════════════════════════════════════════

# Sandbox root is one level above the project dir (i.e. ~/.xschem/Sandbox/)
_SANDBOX_ROOT = _SCRIPT_DIR.parent / 'Sandbox'


def _ensure_dir(path):
    """Create directory (and parents) if it does not already exist."""
    Path(path).mkdir(parents=True, exist_ok=True)


def resolve_out_paths(module_name, sandbox=False, simulator='iVerilog'):
    """
    Return (specs_path, tb_path) for the two output files.

    Production (default):
        simulator=iVerilog:
            specs → glbls.iverilog_specs_dir/<module>.yml  (<tb>/VerilogSpecs/ when
                    launched from run_sim_ui, else Resources/IVerilogSpcs/)
        simulator=Swift:
            specs → glbls.specs_dir/<module>.yml           (Resources/SimSpcs/)
        TB    → glbls.sim_dir/TB_<module>.v               (~/.xschem/simulations/)

    Sandbox (--sandbox):
        specs → ../Sandbox/modules/<module>.yml
        TB    → ../Sandbox/simulations/TB_<module>.v
    Both sandbox subdirectories are created automatically.
    """
    if sandbox:
        specs_dir = _SANDBOX_ROOT / 'modules'
        sim_dir   = _SANDBOX_ROOT / 'simulations'
        _ensure_dir(specs_dir)
        _ensure_dir(sim_dir)
        specs_path = str(specs_dir / f'{module_name}.yml')
        tb_path    = str(sim_dir   / f'TB_{module_name}.v')
        print(f'[gen_verilog_tb] SANDBOX mode — outputs under {_SANDBOX_ROOT}')
    else:
        specs_dir  = glbls.specs_dir if simulator == 'Swift' else glbls.iverilog_specs_dir
        _ensure_dir(Path(specs_dir))
        specs_path = specs_dir + module_name + '.yml'
        tb_path    = glbls.sim_dir + 'TB_' + module_name + '.v'
    return specs_path, tb_path


# ══════════════════════════════════════════════════════════════════════════════
# Group 2 — Pipeline execution
# ══════════════════════════════════════════════════════════════════════════════

def extract_module_name(verilog_file):
    """Return the first module name that has port declarations (input/output).
    Skips TB wrapper modules whose port list is empty."""
    text = rd_file(verilog_file)
    module_starts = [(m.start(), m.group(1))
                     for m in re.finditer(r'^\s*module\s+(\w+)', text, re.MULTILINE)]
    if not module_starts:
        raise ValueError(f'No module declaration found in {verilog_file}')
    for i, (start, name) in enumerate(module_starts):
        end = module_starts[i + 1][0] if i + 1 < len(module_starts) else len(text)
        if re.search(r'\b(input|output)\b', text[start:end]):
            return name
    return module_starts[0][1]


_SPICE_INCLUDE_RE = re.compile(r'^([ \t]*)\.include\b.*$', re.MULTILINE)


def _comment_out_spice_includes(verilog_file):
    """Comment out any stray SPICE `.include` directives in a Verilog netlist.

    xschem's Verilog netlister can carry a SPICE-only `.include` card over
    verbatim (e.g. a schematic text symbol that's only needed for SPICE
    simulation), which isn't valid Verilog syntax and breaks pyverilog's
    parser. Comment such lines out in place instead of requiring a schematic
    edit — the include is only needed for the SPICE simulation path.
    """
    text = rd_file(verilog_file)

    def _comment(m):
        indent = m.group(1)
        return (f'{indent}// [gen_verilog_tb] SPICE-only directive commented out '
                f'(not valid Verilog; only needed for SPICE simulation):\n'
                f'{indent}// {m.group(0).strip()}')

    new_text, n = _SPICE_INCLUDE_RE.subn(_comment, text)
    if n:
        wrt_file(verilog_file, new_text)
        print(f'[gen_verilog_tb] Commented out {n} SPICE .include directive(s) '
              f'in {Path(verilog_file).name}')


def _reorder_assigns_after_wire_decls(text: str) -> str:
    """Move each `assign` that uses a net declared later to after that declaration.

    xschem's Verilog netlister emits bus-reconstruction `assign` statements
    before the individual `wire` declarations they reference.  iverilog (and
    pyverilog) require a net to be declared before it is used.  So, in each
    module, an `assign` that names a net whose declaration (input/output/
    inout/wire/reg/integer/parameter/localparam statement, outside any
    task/function) comes later is moved to just after the last such
    declaration -- one statement per line, indentation kept.  Nothing else
    moves, and a module already in a legal order is returned unchanged, so
    the source file isn't rewritten at all.

    The old version moved every wire and assign to the top of the body: for
    an old-style module (`module M (A, B); input A; output B; ...`) that put
    the assigns before the input/output declarations of the ports they use
    (iverilog: "Unable to bind ... Check for declaration after use") --
    143 of the 569 ver_lib/ and simulations/ files -- joined them onto one
    line, and its unanchored `wire` match could cut the `wire ...;` out of an
    `input wire ...;` declaration.
    """
    module_re = re.compile(
        r'(\bmodule\s+\w+\b.*?\)\s*;)(.*?)(\bendmodule\b)',
        re.DOTALL | re.MULTILINE,
    )
    # Statement-level matches only (anchored at line start), each with the
    # rest of its line and newline, so moved text keeps its own lines.
    decl_re = re.compile(
        r'^[ \t]*(input|output|inout|wire|reg|integer|parameter|localparam)\b([^;]*);[^\n]*\n?',
        re.MULTILINE)
    assign_re = re.compile(r'^[ \t]*assign\b[^;]*;[^\n]*\n?', re.MULTILINE)
    sub_re = re.compile(r'\b(task|function)\b.*?\b(endtask|endfunction)\b', re.DOTALL)
    ident_re = re.compile(r'[A-Za-z_]\w*')
    not_names = {'wire', 'reg', 'signed', 'unsigned', 'integer', 'tri', 'supply0', 'supply1'}

    def _declared(rest):
        """Names declared by the text after the keyword: `[3:0] A, B = 1`."""
        rest = re.sub(r'\[[^\]]*\]', ' ', rest)
        names = []
        for item in rest.split(','):
            item = item.split('=')[0]
            words = [w for w in ident_re.findall(item) if w not in not_names]
            if words:
                names.append(words[-1])
        return names

    def _reorder_module(m):
        header, body, footer = m.group(1), m.group(2), m.group(3)
        subs = [(t.start(), t.end()) for t in sub_re.finditer(body)]
        inside = lambda pos: any(s0 <= pos < s1 for s0, s1 in subs)
        decls = [(d.start(), d.end(), set(_declared(d.group(2))))
                 for d in decl_re.finditer(body) if not inside(d.start())]
        moves = []      # (assign match, insert position)
        for a in assign_re.finditer(body):
            if inside(a.start()):
                continue
            used = set(ident_re.findall(a.group(0)))
            later = [end for start, end, names in decls if start > a.start() and names & used]
            if later:
                moves.append((a, max(later)))
        if not moves:
            return m.group(0)
        inserts = {}
        for a, at in moves:
            line = a.group(0) if a.group(0).endswith('\n') else a.group(0) + '\n'
            inserts.setdefault(at, []).append(line)
        removed = {a.start(): a.end() for a, _ in moves}
        out, pos = [], 0
        for cut in sorted(set(removed) | set(inserts)):
            out.append(body[pos:cut])
            pos = cut
            if cut in inserts:
                out.append(''.join(inserts[cut]))
            if cut in removed:
                pos = removed[cut]
        out.append(body[pos:])
        return header + ''.join(out) + footer

    return module_re.sub(_reorder_module, text)


def _reorder_assigns_in_file(verilog_file):
    """In-place reorder of assigns after wire declarations in a netlist file."""
    text = rd_file(verilog_file)
    new_text = _reorder_assigns_after_wire_decls(text)
    if new_text != text:
        wrt_file(verilog_file, new_text)
        print(f'[gen_verilog_tb] Reordered assigns after wire declarations '
              f'in {Path(verilog_file).name}')


def _fix_array_power_pins_in_file(verilog_file):
    """In-place fix of xschem's $array= power-pin rotation bug (see
    lib/verilog_fixups.yml / lib/verilog_fixups.py)."""
    text = rd_file(verilog_file)
    new_text = fix_array_power_pins(fix_row_bus_ports(text))
    if new_text != text:
        wrt_file(verilog_file, new_text)
        print(f'[gen_verilog_tb] Applied netlist fixups (row-bus ports, array power pins) '
              f'in {Path(verilog_file).name}')


def _run_step(cmd, label):
    """Run a subprocess command; print stdout; raise RuntimeError on failure."""
    print(f'[gen_verilog_tb] {label}...')
    result = subprocess.run(cmd, capture_output=True, text=True,
                            cwd=str(_SCRIPT_DIR))
    if result.stdout.strip():
        print(result.stdout.rstrip())
    if result.returncode != 0:
        print(result.stderr.rstrip())
        raise RuntimeError(f'{label} failed (exit {result.returncode})')
    print(f'[gen_verilog_tb] {label} OK')


def run_pipeline(verilog_file, module_name):
    """Run parse_verilog → parse_ast → parse_mod (which also copies to CircuitLib) → write .unl."""

    _comment_out_spice_includes(verilog_file)
    _reorder_assigns_in_file(verilog_file)
    _fix_array_power_pins_in_file(verilog_file)

    # Only the steps whose fingerprint or outputs changed (lib/deps.py, 2026-11-19).
    run_needed_steps(module_name, verilog_file, _run_step)

    write_dep_entry(module_name, verilog_file)


def run_pipeline_if_needed(verilog_file, module_name):
    """Run the pipeline only if the dependency manifest says it is stale."""
    verilog_file = str(Path(verilog_file).resolve())
    deps = read_deps()
    entry = deps.get('modules', {}).get(module_name)
    if entry is not None:
        stale, reason = is_stale(module_name, entry, verilog_file=verilog_file)
        if not stale:
            print(f'[gen_verilog_tb] pipeline up to date for {module_name} ({reason})')
            return
        print(f'[gen_verilog_tb] pipeline stale for {module_name}: {reason}')
    else:
        print(f'[gen_verilog_tb] no pipeline dependency entry for {module_name}; running pipeline')
    run_pipeline(verilog_file, module_name)


def load_unl(module_name):
    """Load and return the module dict from <libDrctry>/<module>.unl."""
    unl_path = glbls.libDrctry + module_name + '.unl'
    data = rd_yml(unl_path)
    if isinstance(data, dict) and module_name in data:
        return data[module_name]
    return data


def _lookup_port_nbits(module_name, port_names):
    """Return {port_name: nbits} for the given ports from the module's .unl file."""
    try:
        unl_mod = load_unl(module_name)
    except Exception:
        return {p: 1 for p in port_names}
    if not unl_mod:
        return {p: 1 for p in port_names}
    result = {}
    for name in port_names:
        nbits = 1
        for p in (unl_mod.get('inPrts') or []):
            if p.get('port') == name:
                nbits = p.get('nbits') or 1
                break
        result[name] = nbits
    return result


def _resolve_time_expr(expr, constants):
    """Resolve a time expression ('N*CONST', 'CONST', plain number) to a float."""
    if isinstance(expr, (int, float)):
        return float(expr)
    s = str(expr).strip()
    try:
        return float(s)
    except ValueError:
        pass
    if s in constants:
        return float(constants[s])
    m = re.match(r'^(\d+\.?\d*)\*(\w+)$', s)
    if m:
        return float(m.group(1)) * float(constants.get(m.group(2), 1))
    m = re.match(r'^(\w+)\*(\d+\.?\d*)$', s)
    if m:
        return float(constants.get(m.group(1), 1)) * float(m.group(2))
    return 1.0


def _circuit_value(params):
    """Return the string value of the 'circuit' param in a params list, or None."""
    for p in (params or []):
        if p.get('name') == 'circuit':
            val = p.get('value')
            return str(val) if val is not None else None
    return None


def _ensure_top_level_circuit(unl_module, original_netlist, module_name):
    """Propagate a sub-instance circuit value up to the top-level module.

    xschem's Verilog netlister emits instance-level `circuit` parameters (e.g.
    `DG_DLUSR_7X2 #( .circuit("sync") ) ...`) but does not add a module-level
    `parameter circuit` declaration to the generated top-level testbench module.
    Swift's simulator needs the top-level module itself to carry `circuit` so it
    can build a sequential evaluation order.

    If the original Verilog netlist declares `parameter circuit = "..."` in the
    top-level module header, that explicit value is left unchanged.  Otherwise the
    top-level value is derived from its immediate instances:
      - if any top-level instance is (or defaults to) `sync`, the top-level
        becomes `sync`
      - only if every top-level instance is `async` does the top-level stay `async`
      - if no instance is `sync` but at least one is neither `sync` nor `async`
        (i.e. `subcirc` -- a hierarchical/mixed block, not purely combinational),
        the top-level becomes `subcirc` too, matching circuit_defaults.py's own
        _derive_from_children rule (all-async -> async, else -> subcirc)
      - a module with no sub-instances defaults to `async`

    Instance params take priority; if an instance has no `circuit` override, the
    referenced module's own `circuit` parameter is looked up from its `.unl` file.

    The returned module dict is the same object, modified in place.
    """
    # Honor an explicit module-level `parameter circuit = "..."` in the netlist.
    explicit = _extract_declared_params(module_name, original_netlist)
    if explicit is not None and 'circuit' in explicit:
        return unl_module

    def _instance_circuit(circ):
        """Return effective circuit value for one top-level instance."""
        val = _circuit_value(circ.get('params'))
        if val is not None:
            return val
        ref_module = circ.get('module')
        if ref_module:
            try:
                ref = load_unl(ref_module)
            except Exception:
                ref = None
            if ref:
                val = _circuit_value(ref.get('params'))
                if val is not None:
                    return val
        return 'async'

    params = unl_module.get('params') or []
    saw_sync = False
    saw_non_async = False  # e.g. 'subcirc' -- not purely combinational

    for field in ('cCircs', 'sCircs', 'aCircs', 'behav_blcks'):
        for circ in (unl_module.get(field) or []):
            if field == 'behav_blcks' and not isinstance(circ, dict):
                continue
            if 'module' not in circ and 'ports' not in circ:
                continue
            val = _instance_circuit(circ)
            if val == 'sync':
                saw_sync = True
                break
            elif val != 'async':
                saw_non_async = True
        if saw_sync:
            break

    # Mirrors circuit_defaults.py's own _derive_from_children rule: all-async
    # (or no instances at all) -> async, any 'sync' -> sync, otherwise (a mix
    # including e.g. 'subcirc') -> subcirc -- the top level can't stay 'async'
    # just because no instance is literally 'sync'.
    if saw_sync:
        top_circuit = 'sync'
    elif saw_non_async:
        top_circuit = 'subcirc'
    else:
        top_circuit = 'async'

    new_params = [p for p in params if p.get('name') != 'circuit']
    unl_module['params'] = [{'kind': 'str', 'name': 'circuit', 'value': top_circuit}] + new_params
    return unl_module


# ══════════════════════════════════════════════════════════════════════════════
# Group 3 — Port classification  (pure, no I/O)
# ══════════════════════════════════════════════════════════════════════════════

_RESET_RE = re.compile(r'^(INIT|RST|RESET|NRST)$', re.IGNORECASE)


def is_clock_port(name):
    return name.lower().startswith('cl')


def is_power_port(name):
    return name.lower()[:2] in ('vs', 'vd', 'vc')


def is_reset_port(name):
    return bool(_RESET_RE.match(name))


def classify_ports(unl_module):
    """
    Partition inPrts/outPrts into five buckets.
    Returns dict: {clocks, power, resets, data_inputs, outputs}
    each containing a list of port dicts from the .unl file.
    """
    result = {'clocks': [], 'power': [], 'resets': [],
              'data_inputs': [], 'outputs': []}
    for port in unl_module.get('inPrts', []):
        name = port['port']
        if is_clock_port(name):
            result['clocks'].append(port)
        elif is_power_port(name):
            result['power'].append(port)
        elif is_reset_port(name):
            result['resets'].append(port)
        else:
            result['data_inputs'].append(port)
    for port in unl_module.get('outPrts', []):
        result['outputs'].append(port)
    return result


# ══════════════════════════════════════════════════════════════════════════════
# Group 4 — Specs YAML generation
# ══════════════════════════════════════════════════════════════════════════════

def _power_init_val(name):
    """VSS ports → 0, VDD/VCC ports → 1."""
    return 0 if name.lower().startswith('vs') else 1


def build_time_specs(classified, reset_release='PER'):
    """
    Return TimeSpcs list.
    t=0            : power ports to 0/1, reset ports to 1, clocks and data_inputs to 0.
    t=reset_release: release reset ports to 0.
    """
    t0_vals = []
    for p in classified['power']:
        t0_vals.append(flow_list([p['port'], _power_init_val(p['port'])]))
    for p in classified['resets']:
        t0_vals.append(flow_list([p['port'], 1]))
    for p in classified['clocks']:
        t0_vals.append(flow_list([p['port'], 0]))
    for p in classified['data_inputs']:
        t0_vals.append(flow_list([p['port'], 0]))

    specs = [{'tm': 0, 'vls': t0_vals}]

    release = [flow_list([p['port'], 0]) for p in classified['resets']]
    if release:
        specs.append({'tm': reset_release, 'vls': release})

    return specs


# Top-level sections build_specs_dict() generates; any other section of an
# existing specs file belongs to another tool and survives the dialog's Save.
_DIALOG_SPECS_KEYS = {'module', 'generated', 'Constants', 'Clock', 'FinishTime',
                      'ResetRelease', 'TimeSpcs', 'Signals', 'SaveNds', 'Classifications'}


def build_specs_dict(module_name, classified, per, finish, reset_release='0.1*PER'):
    """Assemble the complete specs dict consumed by makeTB.py."""
    specs = {
        'module': module_name,
        'generated': True,
        'Constants': {'PER': per},
    }
    if classified['clocks']:
        specs['Clock'] = [{'clkNm': p['port'], 'per': 'PER'}
                          for p in classified['clocks']]
    specs['FinishTime'] = finish
    specs['ResetRelease'] = reset_release
    specs['TimeSpcs'] = build_time_specs(classified, reset_release)

    # Signals: {port: nbits} — tells wave_edit.py which ports to display and their width.
    # Power ports (VDD/VSS) are intentionally excluded: they appear in TimeSpcs for
    # makeTB.py but should not be shown as editable waveform rows.
    signals = {}
    for cat in ('clocks', 'resets', 'data_inputs'):
        for p in classified[cat]:
            signals[p['port']] = p.get('nbits') or 1
    if signals:
        specs['Signals'] = signals

    # SaveNds: output ports to capture in the simulation display file.
    # Default format: 'b' for 1-bit signals, 'h' (hex) for multi-bit.
    if classified['outputs']:
        specs['SaveNds'] = [
            {'name': p['port'], 'format': 'b' if (p.get('nbits') or 1) == 1 else 'h'}
            for p in classified['outputs']
        ]

    # Classifications: persists port categories so the dialog restores them on reopen.
    specs['Classifications'] = {p['port']: key
                                 for key in _CAT_KEYS
                                 for p in classified[key]}

    return specs


def _backup_existing(path):
    """Rotate an existing file to <path>_bu1, _bu2, etc."""
    p = Path(path)
    if not p.exists():
        return
    for i in range(1, 100):
        bu = Path(str(p) + f'_bu{i}')
        if not bu.exists():
            p.rename(bu)
            print(f'[gen_verilog_tb] Backed up existing file → {bu.name}')
            return


def write_specs_file(specs_dict, out_path, force=False):
    p = Path(out_path)
    if p.exists():
        existing = rd_yml(str(p)) or {}
        if not existing.get('generated', False) and not force:
            print(f'[gen_verilog_tb] skipped {out_path} — file lacks generated:true marker '
                  f'(manual edits preserved); use --force to overwrite')
            return
    _backup_existing(out_path)
    wrt_yml(out_path, specs_dict)
    print(f'[gen_verilog_tb] Wrote specs: {out_path}')


def _sync_all_after_write(specs_dict, module_name, written_path, force=False):
    """Propagate shared sections to all other specs files for this module.

    If force is True, temporarily add generated:true to the source dict so
    sync_all_specs can overwrite manually-edited target files too.
    """
    if force:
        specs_dict = dict(specs_dict)
        specs_dict['generated'] = True
    sync_all_specs(specs_dict, module_name, skip_path=written_path)


def _specs_ports_mismatch(specs_path, unl_module):
    """Compare an existing specs file's classified ports against the module's
    current true I/O ports (from the freshly-reloaded .unl).

    Returns (extra, missing) port-name sets if they differ -- extra: ports
    the specs file classifies that are no longer real I/O ports (e.g. a
    schematic edit turned a port into an internal wire); missing: current
    real I/O ports the specs file has no classification for at all (e.g. a
    newly-added or newly-exposed port, or CLK never classified as a clock).
    Returns None if the specs file doesn't exist yet, isn't a generated
    specs file, or its ports already match.
    """
    p = Path(specs_path)
    if not p.exists():
        return None
    existing = rd_yml(str(p)) or {}
    if not existing.get('generated', False):
        return None  # purely hand-authored file; not our business to judge
    classified_ports = set(existing.get('Classifications', {}) or {})
    current_ports = {port['port'] for port in unl_module.get('inPrts', [])}
    current_ports |= {port['port'] for port in unl_module.get('outPrts', [])}
    if not current_ports:
        return None
    extra = classified_ports - current_ports
    missing = current_ports - classified_ports
    # An output classified as an input (clock, reset, data, power) is stale too: the TB
    # would drive it (designer, 2026-11-18: TST_COEFF_GEN's carry output C_24 as a clock).
    classes = existing.get('Classifications', {}) or {}
    extra |= {p['port'] for p in unl_module.get('outPrts', [])
              if classes.get(p['port']) not in (None, 'outputs')}
    if extra or missing:
        return extra, missing
    return None


# ══════════════════════════════════════════════════════════════════════════════
# Group 5 — TB Verilog template generation
# ══════════════════════════════════════════════════════════════════════════════

def port_width_str(port):
    """Return '[N:0] ' for multi-bit ports, '' for scalar."""
    nbits = port.get('nbits') or 1
    return f'[{nbits - 1}:0] ' if nbits > 1 else ''


def build_wire_reg_decls(classified):
    """
    Return Verilog declaration block:
      outputs → wire declarations
      all inputs (power, clocks, resets, data) → reg declarations
    """
    lines = []
    for p in classified['outputs']:
        lines.append(f'wire {port_width_str(p)}{p["port"]} ;')
    for grp in ('power', 'clocks', 'resets', 'data_inputs'):
        for p in classified[grp]:
            lines.append(f'reg {port_width_str(p)}{p["port"]} ;')
    return '\n'.join(lines)


def _extract_declared_params(module_name, verilog_text):
    """Return the set of parameter names declared in module_name, or None if not found."""
    starts = list(re.finditer(r'^\s*module\s+(\w+)\b', verilog_text, re.MULTILINE))
    for i, m in enumerate(starts):
        if m.group(1) == module_name:
            end = starts[i + 1].start() if i + 1 < len(starts) else len(verilog_text)
            return set(re.findall(r'\bparameter\s+(\w+)\s*=', verilog_text[m.start():end]))
    return None


def build_param_block(unl_module, allowed_params=None):
    """
    Return Verilog parameter block '#(\\n.param ( val )\\n)' or '' if none.
    String parameter values are double-quoted.
    If allowed_params is given, only include params whose names are in that set.
    """
    params = unl_module.get('params', [])
    if not params:
        return ''
    if allowed_params is not None:
        params = [p for p in params if p['name'] in allowed_params]
    if not params:
        return ''
    inner = []
    for i, p in enumerate(params):
        val = p['value']
        if isinstance(val, str):
            val = f'"{val}"'
        sep = '' if i == len(params) - 1 else ' ,'
        inner.append(f'.{p["name"]} ( {val} ){sep}')
    return '#(\n' + '\n'.join(inner) + '\n)'


def build_port_connections(unl_module):
    """
    Return named port connection lines for all in/out ports.
    Multi-bit ports are connected as PORT[N:0].
    """
    all_ports = (list(unl_module.get('inPrts', []))
                 + list(unl_module.get('outPrts', [])))
    lines = []
    for i, p in enumerate(all_ports):
        name  = p['port']
        nbits = p.get('nbits') or 1
        conn  = f'{name}[{nbits - 1}:0]' if nbits > 1 else name
        sep   = ',' if i < len(all_ports) - 1 else ''
        lines.append(f' .{name}( {conn} ){sep}')
    return '\n'.join(lines)


def build_tb_module(module_name, classified, unl_module, original_netlist=None):
    """Assemble the full TB wrapper Verilog with ${TB_HEADER} / ${TB_BODY}."""
    allowed = _extract_declared_params(module_name, original_netlist) if original_netlist else None
    param_block = build_param_block(unl_module, allowed_params=allowed)
    decls = build_wire_reg_decls(classified)
    conns = build_port_connections(unl_module)
    tb_name = 'TB_' + module_name

    parts = [
        f'// Generated by gen_verilog_tb.py  (module: {module_name})',
        '`timescale 1ps / 1fs',
        '${TB_HEADER}',
        f'module {tb_name}',
        '(',
        '',
        ');',
        decls,
        '',
        '${TB_BODY}',
        '',
        module_name,
    ]
    if param_block:
        parts.append(param_block)
    parts += [
        f'{module_name} ( ',
        conns,
        ');',
        '',
        'endmodule',
    ]
    return '\n'.join(parts)


def _tb_source_hash_path(tb_path):
    return str(tb_path) + '.src.sha256'


def _write_tb_source_hash(original_netlist_text, tb_path):
    """Record the hash of the netlist snapshot embedded in TB_<module>.v,
    so tb_template_stale() can later tell whether the schematic has since
    diverged from what this TB file was built from."""
    h = hashlib.sha256(original_netlist_text.encode()).hexdigest()
    wrt_file(_tb_source_hash_path(tb_path), h)


def tb_template_stale(verilog_file, tb_path):
    """True if TB_<module>.v's embedded netlist snapshot no longer matches
    the schematic's current Verilog netlist -- e.g. after an instance was
    renamed in the schematic -- or if it hasn't been generated yet.
    """
    if not Path(tb_path).exists():
        return True
    hash_path = _tb_source_hash_path(tb_path)
    if not Path(hash_path).exists():
        return True
    try:
        stored = rd_file(hash_path).strip()
    except Exception:
        return True
    current = hashlib.sha256(rd_file(verilog_file).encode()).hexdigest()
    return current != stored


def _bus_label_warnings_path(tb_path):
    return str(tb_path) + '.bus_label_warnings.yml'


def _check_bus_label_typos(original_netlist_text, tb_path):
    """Scan every schematic this TB's netlist was expanded from for the
    `[MSB..LSB]` vs `[MSB:LSB]` bus-label typo (see bus_label_check.py) --
    a silent, no-elaboration-error wiring bug that leaves a net permanently
    x/z. Always (re)writes the sidecar warnings file, even when clean, so a
    fixed schematic doesn't leave a stale warning behind for a later reader
    (e.g. run_sim_ui.py) to find.
    """
    sch_paths = bus_label_check.sch_paths_from_verilog(original_netlist_text)
    hits = bus_label_check.find_bus_label_typos_in_hierarchy(sch_paths)
    wrt_yml(_bus_label_warnings_path(tb_path), hits)
    if hits:
        print(f'[gen_verilog_tb] WARNING: {len(hits)} bus-label typo(s) found '
              f'(net silently disconnected -- no elaboration error, just x/z):')
        print(bus_label_check.format_hits(hits))
    return hits


def _warn_waveform_issues(parent, module_name, bus_label_hits, stuck_lines):
    """Show one QMessageBox combining both warning classes -- schematic
    net-label typos (bus_label_check.py) and VCD signals stuck at x/z for
    the whole run (vcd_to_dat_files.py's stuck-signal report) -- so they
    can't be missed the way the old stderr-only prints could be."""
    if not bus_label_hits and not stuck_lines:
        return
    from PySide6.QtWidgets import QMessageBox
    sections = []
    if bus_label_hits:
        lines = [
            f'  {h["file"]}:{h["line"]}  {h["bad_label"]} → should be '
            f'{h["suggested_label"]}'
            for h in bus_label_hits
        ]
        sections.append(
            'Schematic net-label typo — a bus wired with "[MSB..LSB]" instead '
            'of "[MSB:LSB]" creates a silently disconnected, permanently x/z net '
            '(no elaboration error):\n' + '\n'.join(lines)
        )
    if stuck_lines:
        sections.append(
            'Signal(s) stuck at x/z for the entire run — dropped from the '
            'Waveform Viewer:\n' + '\n'.join(stuck_lines)
        )
    QMessageBox.warning(parent, f'Waveform data warnings — {module_name}',
                         '\n\n'.join(sections))


def write_tb_file(tb_module_str, original_netlist_text, out_path):
    """Write TB_<module>.v = TB wrapper + blank line + full original netlist."""
    # xschem writes 'parameter spiceprefix = X' with a bare identifier; iverilog
    # can't evaluate it as a default value.  Quote it as a string.
    cleaned = re.sub(r'(\bparameter\s+spiceprefix\s*=\s*)X\b', r'\1"X"',
                     original_netlist_text)
    cleaned = _reorder_assigns_after_wire_decls(cleaned)
    # Separately declared rows of a 2-d bus get their own names (no-op if
    # run_pipeline already fixed the netlist file in place).
    cleaned = fix_row_bus_ports(cleaned)
    content = tb_module_str + '\n\n' + cleaned
    wrt_file(out_path, content)
    _write_tb_source_hash(original_netlist_text, out_path)
    print(f'[gen_verilog_tb] Wrote TB template: {out_path}')
    _check_bus_label_typos(original_netlist_text, out_path)


# ══════════════════════════════════════════════════════════════════════════════
# Group 5b — Launch wave editor
# ══════════════════════════════════════════════════════════════════════════════

# Exit code meaning "inputs were saved -- hand back to the Main UI". Shared
# with TwosCmplt/tools/wave_display.py (Waveform Editor) and SimLib's
# run_sim_ui.py (which raises itself when this dialog exits with it).
EXIT_INPUTS_SAVED = 10


def launch_wave_editor(module_name, specs_path):
    """
    Open the unified waveform editor (TwosCmplt/tools/wave_display.py --edit)
    as a non-blocking GUI process.

    Returns the Popen object so the caller can monitor / terminate it.
    """
    twoscmplt_root = Path(glbls.twos_cmplt_dir).parent.parent
    wave_display = twoscmplt_root / 'tools' / 'wave_display.py'
    config_path = twoscmplt_root / 'Config.yaml'
    cmd = [
        glbls.vpython,
        str(wave_display),
        '--config', str(config_path),
        '--edit',
        module_name,
        '--spec', str(specs_path),
    ]
    proc = subprocess.Popen(cmd, cwd=str(twoscmplt_root))
    print(f'[gen_verilog_tb] Wave editor opened (specs: {specs_path})')
    return proc


# ══════════════════════════════════════════════════════════════════════════════
# Group 6 — PySide6 review / edit dialog
# ══════════════════════════════════════════════════════════════════════════════

_CAT_KEYS = ['clocks', 'power', 'resets', 'data_inputs', 'outputs']
_CAT_LABELS = ['clock', 'power', 'reset', 'data_input', 'output']
_LABEL_TO_KEY = dict(zip(_CAT_LABELS, _CAT_KEYS))

_FMT_LABEL_TO_CODE = {
    'hex':            'h',
    'decimal':        'd',
    'signed decimal': 's',
    'binary':         'b',
}
_FMT_CODE_TO_LABEL = {v: k for k, v in _FMT_LABEL_TO_CODE.items()}

# GTKWave trace attribute values (from analyzer.h TraceEntFlagBits):
#   TR_HEX_B=1, TR_DEC_B=2, TR_BIN_B=3, TR_OCT_B=4, TR_RJUSTIFY_B=5, TR_SIGNED_B=10
#   attribute = bitmask of (1 << bit) values; @22 = hex+rjust, @28 = bin+rjust, etc.
_FMT_CODE_TO_GTKW_ATTR = {
    'h': '@22',   # TR_HEX_B | TR_RJUSTIFY_B
    'd': '@24',   # TR_DEC_B | TR_RJUSTIFY_B
    's': '@424',  # TR_DEC_B | TR_RJUSTIFY_B | TR_SIGNED_B
    'b': '@28',   # TR_BIN_B | TR_RJUSTIFY_B
}
_1BIT_GTKW_ATTR = '@28'   # single-bit signals: binary + right-justify


def _time_expr_to_periods(expr, per_val):
    """Return the period-unit value of a time expression like '8*PER' or 1000."""
    if isinstance(expr, (int, float)):
        return float(expr) / float(per_val)
    expr_str = str(expr).strip()
    if not expr_str:
        return 0.0
    # Direct PER multiplication, e.g. '8*PER', '0.1*PER'
    m = re.fullmatch(r'([+-]?\d+(?:\.\d+)?)\s*\*\s*PER', expr_str, re.I)
    if m:
        return float(m.group(1))
    # Bare constant in the same units as PER
    try:
        return float(expr_str) / float(per_val)
    except ValueError:
        pass
    # General arithmetic expression with PER replaced by 1 (period units)
    safe_expr = expr_str.replace('PER', '1')
    if re.fullmatch(r'[\d\s\+\-\*\/\(\)\.]+', safe_expr):
        return float(eval(safe_expr))
    raise ValueError(f"Cannot parse time expression: {expr!r}")


def _finish_time_in_periods(finish_expr, per_val):
    """Return FinishTime as a float in PER units."""
    return _time_expr_to_periods(finish_expr, per_val)


def _make_view_sim_gtkw(fst_path, module_name, rows, combos_list, fmt_combos,
                        finish_expr, per_str):
    """Generate a .gtkw save file next to fst_path and return its path."""
    from PySide6.QtWidgets import QApplication

    gtkw_w, gtkw_h = 1400, 900
    screen = QApplication.primaryScreen().availableGeometry()
    pos_x  = max(0, (screen.width()  - gtkw_w) // 2)
    pos_y  = max(0, (screen.height() - gtkw_h) // 2)

    try:
        finish_t = float(_finish_time_in_periods(finish_expr, per_str)) * float(per_str)
    except Exception:
        finish_t = None
    wave_px = gtkw_w - 280
    zoom = -math.log2(finish_t / wave_px) if finish_t and finish_t > 0 else -20.0

    tb_scope = f'TB_{module_name}'
    sig_lines = []
    for row, combo, fc in zip(rows, combos_list, fmt_combos):
        if _LABEL_TO_KEY[combo.currentText()] == 'power':
            continue
        port  = row['port']['port']
        nbits = row['port'].get('nbits') or 1
        if nbits == 1:
            sig_lines.append((_1BIT_GTKW_ATTR, f'{tb_scope}.{port}'))
        else:
            fmt_code = _FMT_LABEL_TO_CODE.get(fc.currentText(), 'h') if fc else 'h'
            attr     = _FMT_CODE_TO_GTKW_ATTR.get(fmt_code, '@22')
            sig_lines.append((attr, f'{tb_scope}.{port}[{nbits-1}:0]'))

    marker_row = f'*{zoom:.6f} 0' + ' -1' * 27
    parts = [
        '[*] Generated by gen_verilog_tb.py',
        '[timestart] 0',
        f'[size] {gtkw_w} {gtkw_h}',
        f'[pos] {pos_x} {pos_y}',
        marker_row,
        '[sst_expanded] 0',
    ]
    prev_attr = None
    for attr, signame in sig_lines:
        if attr != prev_attr:
            parts.append(attr)
            prev_attr = attr
        parts.append(signame)
    parts += ['[pattern_trace] 0', '[pattern_trace] 0', '']

    gtkw_path = str(Path(fst_path).with_suffix('.gtkw'))
    Path(gtkw_path).write_text('\n'.join(parts))
    return gtkw_path


def _load_t0_vals_from(path):
    """Return {port_name: value_str} merged from every tm=0 TimeSpcs entry of
    one file. Waveform Editor saves can write more than one separate tm=0
    block (e.g. one for CLK/VDD/VSS, another for the remaining ports) rather
    than a single consolidated entry -- merge all of them instead of
    returning on the first match, or ports in a later block (like a plain
    data input) would be silently missed entirely."""
    import yaml as _yaml
    vals: dict[str, str] = {}
    try:
        with open(path) as f:
            data = _yaml.safe_load(f)
        if not data:
            return {}
        for entry in (data.get('TimeSpcs') or []):
            if not isinstance(entry, dict):
                continue
            tm = entry.get('tm')
            if tm == 0 or str(tm) == '0':
                for v in (entry.get('vls') or []):
                    vals[str(v[0])] = str(v[1])
    except Exception:
        pass
    return vals


def _load_existing_init_vals(specs_path):
    """Return {port_name: value_str} from the tm=0 TimeSpcs entry.

    Checks the primary spec file first, then falls back to consumer spec
    files (SimSpcs, Sandbox).  For each port, the first non-zero value
    found across all sources wins — this preserves hand-tuned values like
    FRQ=0x40000000 even when gen_verilog_tb resets the primary to 0.
    """
    module_name = Path(specs_path).stem
    sandbox_path = str(
        Path(glbls.spcs_dir).parent / 'Sandbox' / 'modules' / f'{module_name}.yml'
    )
    candidate_paths = [
        specs_path,
        glbls.specs_dir + module_name + '.yml',
        sandbox_path,
    ]

    merged: dict[str, str] = {}
    for path in candidate_paths:
        if not Path(path).exists():
            continue
        for name, val in _load_t0_vals_from(path).items():
            if name not in merged:
                merged[name] = val          # first occurrence wins
            elif merged[name] in ('0', '0x0') and val not in ('0', '0x0'):
                merged[name] = val          # prefer non-zero over zero default
    return merged


def _load_existing_save_nds_fmts(specs_path):
    """Return {port_name: format_code} from SaveNds in the specs file, if present."""
    import yaml as _yaml
    p = Path(specs_path)
    if not p.exists():
        return {}
    try:
        with open(p) as f:
            data = _yaml.safe_load(f)
        if not data:
            return {}
        return {e['name']: e.get('format', 'h')
                for e in (data.get('SaveNds') or [])
                if isinstance(e, dict) and 'name' in e}
    except Exception:
        return {}


def _load_existing_specs_settings(specs_path):
    """Return (classifications, per, finish, reset_release) from an existing
    specs file.

    classifications: {port_name: category_key} or None
    per:            int or None
    finish:         str or None
    reset_release:  str or None
    Returns (None, None, None, None) if the file is absent or unreadable.
    """
    import yaml as _yaml
    p = Path(specs_path)
    if not p.exists():
        return None, None, None, None
    try:
        with open(p) as f:
            data = _yaml.safe_load(f)
        if not data:
            return None, None, None, None
        classifications = data.get('Classifications') or None
        # Constants may be dict {'PER': n} or list [['PER', n]]
        per = None
        constants = data.get('Constants')
        if isinstance(constants, dict):
            per = constants.get('PER')
        elif isinstance(constants, list):
            for item in constants:
                if isinstance(item, (list, tuple)) and len(item) == 2 and item[0] == 'PER':
                    per = item[1]
                    break
        finish = data.get('FinishTime')
        reset_release = data.get('ResetRelease')
        return classifications, per, finish, reset_release
    except Exception:
        return None, None, None, None


def _default_init_val(port_name, category):
    """Default t=0 value string for a port based on its category."""
    upper = port_name.upper()
    if category == 'power':
        return '0' if upper.startswith('VS') else '1'
    if category == 'resets':
        return '1'
    return '0'


_VERILOG_LIT_RE = re.compile(r'^\d+([hdboHDBO])([0-9a-fA-F_]+)$')
_VERILOG_BASE   = {'h': 16, 'H': 16, 'd': 10, 'D': 10,
                   'b': 2,  'B': 2,  'o': 8,  'O': 8}


def _parse_init_val(text):
    """
    Convert init-value text to Python int.
    Accepts: plain decimal, 0x hex, 0b binary, and
    Verilog-style <width><radix><digits> (e.g. '34d1073741824', '8hFF').
    Returns the string unchanged if nothing matches.
    """
    text = text.strip()
    try:
        return int(text, 0)
    except (ValueError, TypeError):
        pass
    m = _VERILOG_LIT_RE.match(text)
    if m:
        try:
            return int(m.group(2).replace('_', ''), _VERILOG_BASE[m.group(1)])
        except ValueError:
            pass
    return text


_HELP_HTML = """
<h2>Test Bench Generation &mdash; Typical Flow</h2>
<p>This tool defines the inputs of simulation testbenches generated from a parsed Verilog netlist.
The simulator and waveform viewer are selected by <code>parse_verilog.cfg</code>
(see <b>Configuration</b> below).</p>

<h3>Steps</h3>
<ol>
  <li><b>Generate Verilog from schematic.</b><br>
      It is assumed that Verilog has been generated from the schematic of the module
      being tested using xschem or an equivalent tool.</li>

  <li><b>Review and edit the port list.</b><br>
      Check the port classifications in the table (inputs, outputs, clocks, resets,
      power). Often no changes are needed, but verify on the first run.</li>

  <li><b>Waveform column &rarr; Edit</b> (clock and data_input rows).<br>
      <i>Clock:</i> the same Clock Sequence dialog as the Waveform Editor
      &mdash; Initial, Period and Delay in PER; the clock starts at Delay, so
      its first edge is at Delay&nbsp;+&nbsp;Period/2.<br>
      <i>1-bit data_input:</i> an Initial toggle and a list of Change Times
      (PER, truncated to 0.1); the signal toggles at each one. Typing a time
      adds the next line.<br>
      <i>Bus data_input:</i> an Initial value and (Change Time, Value) rows;
      Enter after a Value adds the next row.<br>
      Enter on an empty time finishes; <b>Clear</b> removes every change,
      leaving just the initial value. The edits are written on Save Inputs
      or Edit Waves.</li>

  <li><b>Click Edit Waves</b> (optional but recommended on first run).<br>
      Saves this window's settings, then opens the Waveform Editor for
      graphical editing of the input waveforms. Its <b>Save Inputs</b>
      (Ctrl+S) saves the waveforms and this window's settings, closes both
      windows and returns to the Main UI.</li>

  <li><b>Click Save Inputs</b> (Ctrl+S, when not using Edit Waves).<br>
      Writes the simulation specification YAML and the testbench template
      (<code>TB_&lt;module&gt;.v</code>), closes this window and returns to
      the Main UI. <b>Close</b>, the window's X, Ctrl+Q and Esc close
      <i>without</i> saving.</li>

  <li><b>Simulate from the Main UI.</b><br>
      Press <b>Run Simulation</b> in the Main UI (it has keyboard focus after
      Save Inputs, so Enter works). It runs the simulator and opens the
      waveform viewer with the inputs and outputs. This window does not
      simulate.</li>
</ol>

<h3>Configuration (<code>parse_verilog.cfg</code>)</h3>
<p>The YAML file <code>parse_verilog.cfg</code> (in the same directory as this script)
controls simulator and viewer selection. It is displayed at startup if
<code>interactive: true</code> is set.</p>
<table cellpadding="4" border="1" style="border-collapse:collapse">
  <tr><th>Key</th><th>Values</th><th>Effect</th></tr>
  <tr><td><code>simulator</code></td><td><code>iVerilog</code> (default), <code>Swift</code></td>
      <td>Selects the simulator (the Main UI's Simulator box sets it)</td></tr>
  <tr><td><code>viewer</code></td><td><code>GtkWave</code> (default), <code>Swift</code></td>
      <td>Selects the waveform viewer the Main UI opens after a run</td></tr>
  <tr><td><code>interactive</code></td><td><code>true</code> / <code>false</code></td>
      <td>If true, shows the config dialog on startup</td></tr>
</table>
<p>Example for Swift simulation and viewing:</p>
<pre>interactive: true
simulator: Swift
viewer: Swift</pre>

<h3>Menu Items</h3>
<ul>
  <li><b>File &rarr; Review Specs</b> &mdash; Opens the simulation specification
      YAML file in your preferred editor (<code>$EDITOR</code> environment
      variable, default: <code>nano</code>). The spec file controls clock periods,
      finish time, stimulus signals (<code>TimeSpcs</code>), and which nodes to
      save to the output.</li>
  <li><b>Help &rarr; Help</b> &mdash; Shows this window.</li>
</ul>

<h3>Keyboard Shortcuts</h3>
<table cellpadding="4">
  <tr><td><b>Ctrl+S</b></td><td>Save Inputs (save, close, back to Main UI)</td></tr>
  <tr><td><b>Ctrl+Q</b></td><td>Close without saving</td></tr>
  <tr><td><b>F1</b></td><td>Help</td></tr>
</table>

<h3>Generated Files</h3>
<ul>
  <li><b>TB_&lt;module&gt;.v</b> &mdash; Testbench template; <code>${TB_HEADER}</code>
      and <code>${TB_BODY}</code> placeholders are filled in by
      <code>makeTB.py</code> at run time (iVerilog mode only).</li>
  <li><b>&lt;module&gt;.yml</b> (<code>&lt;tb&gt;/VerilogSpecs/</code> for iVerilog,
      SimSpcs for Swift) &mdash; Simulation specification: clock
      definition, finish time, input stimulus, and nodes to save.</li>
  <li><b>CircuitLib/&lt;module&gt;.yml</b> &mdash; Processed copy of the parsed
      module description, written automatically by the pipeline (operator names
      normalised for Swift; <code>subcirc</code> mapped to <code>sync</code>).
      Replaces the manual <code>prepare_yml.py</code> step.</li>
  <li><b>CircuitLib/pipeline_deps.yml</b> &mdash; Dependency manifest updated after
      every successful pipeline run.  Use <code>update_unl.py&nbsp;--check</code>
      to identify stale modules.</li>
  <li><b>&lt;module&gt;_tb.vcd / .fst</b> &mdash; Waveform output from an iVerilog
      simulation run, viewable in GTKWave or wave_display.py.</li>
  <li><b>&lt;module&gt;Map.json / &lt;module&gt;Chngs.json</b> &mdash; Waveform output
      from a Swift simulation run, read by wave_display.py.</li>
</ul>

<h3>Keeping CircuitLib Up To Date</h3>
<p>Every successful pipeline run (whether from this GUI or from the command line)
automatically updates <code>CircuitLib/pipeline_deps.yml</code>.
Use <code>update_unl.py</code> from the command line to inspect and repair stale modules:</p>
<pre>vy update_unl.py --check                 # list stale modules
vy update_unl.py --update-all --dry-run  # preview what would run
vy update_unl.py --update-all            # re-run all stale modules
vy update_unl.py path/to/MODULE.v        # re-run one module</pre>
<p>Staleness is detected by comparing the verilog source mtime to the value recorded
at last run. If only the mtime changed (e.g. after <code>git checkout</code>) but
the file content is the same, the module is not considered stale.</p>
"""


def _show_gen_inputs_dialog(module_name, specs_path, parent_dlg):
    """Modal dialog: add a CodeLoop section or merge loop iterations into TimeSpcs."""
    from PySide6.QtWidgets import (
        QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
        QLineEdit, QCheckBox, QPushButton, QMessageBox,
    )
    from PySide6.QtCore import QSettings

    settings = QSettings('verilogParse', 'gen_verilog_tb')

    dlg = QDialog(parent_dlg)
    dlg.setWindowTitle('Gen Inputs')
    dlg.setModal(True)

    form = QFormLayout()

    signals_edit = QLineEdit()
    signals_edit.setPlaceholderText('Input name or comma-separated list')
    form.addRow('Input(s):', signals_edit)

    init_edit = QLineEdit('0')
    init_edit.setPlaceholderText('Initial value (integer)')
    form.addRow('Init:', init_edit)

    final_edit = QLineEdit()
    final_edit.setPlaceholderText('Number of iterations (auto-computed)')
    form.addRow('Final:', final_edit)

    timeincr_edit = QLineEdit('1*PER')
    timeincr_edit.setPlaceholderText('Time per step (e.g. 1*PER or 1000)')
    form.addRow('Time Incr:', timeincr_edit)

    varincr_edit = QLineEdit('1')
    varincr_edit.setPlaceholderText('Value increment per step')
    form.addRow('Var Incr:', varincr_edit)

    merge_cb = QCheckBox('Merge into TimeSpcs')
    merge_cb.setChecked(settings.value('gen_inputs_dialog/merge', False, type=bool))

    btn_row = QHBoxLayout()
    cancel_btn = QPushButton('Cancel')
    accept_btn = QPushButton('Accept')
    btn_row.addStretch()
    btn_row.addWidget(cancel_btn)
    btn_row.addWidget(accept_btn)

    root = QVBoxLayout(dlg)
    root.addLayout(form)
    root.addSpacing(8)
    root.addWidget(merge_cb)
    root.addSpacing(8)
    root.addLayout(btn_row)

    def _update_final():
        names = [s.strip() for s in signals_edit.text().split(',') if s.strip()]
        if not names:
            return
        nbits_map = _lookup_port_nbits(module_name, names)
        if len(names) == 1:
            nb = nbits_map.get(names[0], 1)
            default_final = 16 if nb == 1 else (1 << nb)
        else:
            ntotal = sum(nbits_map.get(n, 1) for n in names)
            default_final = 1 << ntotal
        final_edit.setText(str(default_final))

    signals_edit.editingFinished.connect(_update_final)
    cancel_btn.clicked.connect(dlg.reject)

    def _on_accept():
        names_raw = signals_edit.text().strip()
        if not names_raw:
            QMessageBox.warning(dlg, 'Gen Inputs', 'Enter at least one input signal name.')
            return
        names = [s.strip() for s in names_raw.split(',') if s.strip()]

        try:
            var_init = int(init_edit.text().strip())
        except ValueError:
            QMessageBox.warning(dlg, 'Gen Inputs', 'Init must be an integer.')
            return

        try:
            final_val = int(final_edit.text().strip())
            if final_val <= 0:
                raise ValueError
        except ValueError:
            QMessageBox.warning(dlg, 'Gen Inputs', 'Final must be a positive integer.')
            return

        timeincr_str = timeincr_edit.text().strip() or '1*PER'

        try:
            var_incr = int(varincr_edit.text().strip())
        except ValueError:
            QMessageBox.warning(dlg, 'Gen Inputs', 'Var Incr must be an integer.')
            return

        is_merge = merge_cb.isChecked()

        if not Path(specs_path).exists():
            QMessageBox.warning(dlg, 'Gen Inputs',
                                'Specs file not found — click Save Inputs or Edit Waves first.')
            return

        specs = rd_yml(specs_path) or {}
        settings.setValue('gen_inputs_dialog/merge', is_merge)

        if not is_merge:
            cl = {'init': var_init, 'final': final_val,
                  'timeIncr': timeincr_str, 'varIncr': var_incr}
            if len(names) == 1:
                cl['var'] = names[0]
            else:
                cl['concats'] = names
            specs['CodeLoop'] = cl
        else:
            constants = specs.get('Constants') or {}
            time_incr_f = _resolve_time_expr(timeincr_str, constants)
            if time_incr_f <= 0:
                QMessageBox.warning(dlg, 'Gen Inputs',
                                    'Time Incr must resolve to a positive value.')
                return
            specs.pop('CodeLoop', None)
            nbits_map = _lookup_port_nbits(module_name, names)

            # Build per-iteration TimeSpcs entries
            incoming_ts = []
            for i in range(final_val):
                tm_i = 0 if i == 0 else int(round(i * time_incr_f))
                count = var_init + i * var_incr
                if len(names) == 1:
                    sig_vals = {names[0]: count}
                else:
                    # MSB-first packing — matches Verilog {sig_a, sig_b, …} = count
                    sig_vals = {}
                    remaining = sum(nbits_map.get(n, 1) for n in names)
                    for s in names:
                        nb = nbits_map.get(s, 1)
                        remaining -= nb
                        mask = (1 << nb) - 1
                        sig_vals[s] = (count >> remaining) & mask
                vls = [
                    flow_list([sig, hex(val) if isinstance(val, int) and val > 1 else val])
                    for sig, val in sig_vals.items()
                ]
                incoming_ts.append({'tm': tm_i, 'vls': vls})

            existing = list(specs.get('TimeSpcs') or [])
            specs['TimeSpcs'] = _merge_time_spcs(incoming_ts, existing)

        wrt_yml(specs_path, specs)
        sync_all_specs(specs, module_name, skip_path=specs_path)
        dlg.accept()

    accept_btn.clicked.connect(_on_accept)
    dlg.exec()


# Shared dialogs (wave_seq_dialog: the Waveform Editor's clock/count dialog).
_SIMLIB_LIB = '/home/martin/IC_Design/Testbenches/NgSpice/SimLib/lib'


def _fmt_per(t):
    """PER time expression: 0, 'PER', '4*PER' or '2.5*PER'."""
    t = round(float(t), 1)
    if t == 0:
        return 0
    if t == 1:
        return 'PER'
    return f'{t:g}*PER'


def _lost_time_entries(disk, specs, new_per, new_finish, reset_port_names_now, edited_ports):
    """(tm, port, value) of every non-t0 TimeSpcs setting on disk that the new specs
    no longer contain and that this save was not meant to remove: not the old
    reset-release entry, not at or after the new FinishTime, not a port in
    edited_ports. Empty list = safe to write (designer, 2026-12-01)."""
    def settings(spc):
        out = set()
        for e in spc.get('TimeSpcs') or []:
            tm = e.get('tm', 0)
            if tm == 0 or str(tm) == '0':
                continue
            for v in e.get('vls') or []:
                if v:
                    out.add((str(tm), str(v[0]), str(v[1]) if len(v) > 1 else ''))
        return out

    def periods(expr):
        try:
            return _time_expr_to_periods(expr, new_per)
        except Exception:
            return None

    old_release = periods(disk.get('ResetRelease', 'PER'))
    finish = periods(new_finish)
    lost = []
    for tm, port, val in sorted(settings(disk) - settings(specs)):
        p = periods(tm)
        if port in edited_ports:
            continue
        if port in reset_port_names_now and p is not None and old_release is not None \
                and abs(p - old_release) < 1e-9:
            continue
        if p is not None and finish is not None and p >= finish:
            continue
        lost.append((tm, port, val))
    return lost


def _apply_waveform_edits(specs, disk, pending_clock, pending_data, per_val):
    """Fold Edit Input Signals' Waveform-column edits into a freshly built specs
    dict. build_specs_dict() writes bare Clock entries ({clkNm, per: PER}), so
    each clock keeps its on-disk per/delay unless edited here; initVal always
    follows the clock's t=0 value. SeqParams (Count Sequence dialog values)
    is carried over from disk. A data_input port with pending change times
    has all its non-t0 entries replaced by them."""
    if disk.get('SeqParams'):
        specs['SeqParams'] = disk['SeqParams']

    t0_vals = {}
    for e in specs.get('TimeSpcs') or []:
        if e.get('tm', 0) == 0:
            t0_vals.update({v[0]: v[1] for v in e.get('vls') or []})
    disk_clk = {c.get('clkNm'): c for c in (disk.get('Clock') or []) if isinstance(c, dict)}
    for clk in specs.get('Clock') or []:
        nm = clk.get('clkNm')
        for k in ('per', 'delay', 'nmbPers', 'activeEdge'):   # activeEdge: rise|fall, bus curves
            if k in disk_clk.get(nm, {}):
                clk[k] = disk_clk[nm][k]
        if nm in pending_clock:
            prm = pending_clock[nm]
            clk['per'] = _fmt_per(prm['period'])
            clk['delay'] = _fmt_per(prm['delay'])
            clk.pop('nmbPers', None)   # makeTB recomputes it from FinishTime
        if nm in t0_vals:
            clk['initVal'] = int(_parse_init_val(str(t0_vals[nm])) or 0) & 1

    if not pending_data:
        return
    ts = specs.get('TimeSpcs') or []
    t0 = [e for e in ts if e.get('tm', 0) == 0]
    rest = []
    for e in ts:
        if e.get('tm', 0) == 0:
            continue
        vls = [v for v in e.get('vls') or [] if v[0] not in pending_data]
        if vls:
            rest.append(dict(e, vls=vls))
    for port, changes in pending_data.items():
        for t, val in changes:
            if isinstance(val, int) and val > 1:
                val = hex(val)
            entry = next((e for e in rest
                          if abs(_time_expr_to_periods(e['tm'], per_val) - t) < 1e-6), None)
            if entry is None:
                entry = {'tm': _fmt_per(t), 'vls': []}
                rest.append(entry)
            entry['vls'].append(flow_list([port, val]))
    rest.sort(key=lambda e: _time_expr_to_periods(e['tm'], per_val))
    specs['TimeSpcs'] = t0 + rest


def show_review_dialog(module_name, classified, per, finish,
                       specs_path, tb_path, tb_str, original_netlist,
                       sandbox=False, viewer='GtkWave', simulator='iVerilog',
                       proj_dir=None):
    """
    Modal dialog: review/edit port classifications and t=0 init values.
    Save writes files + launches wave editor but keeps the dialog open.
    Close (or Ctrl+W) closes the dialog.
    """
    from PySide6.QtWidgets import (
        QApplication, QDialog, QVBoxLayout, QHBoxLayout, QLabel,
        QLineEdit, QTableWidget, QTableWidgetItem,
        QGroupBox, QComboBox, QHeaderView, QPushButton, QDialogButtonBox,
        QWidget, QMenuBar, QTextBrowser,
    )
    from PySide6.QtGui import QKeySequence, QShortcut, QIntValidator, QAction
    from PySide6.QtCore import QSettings, Qt, QTimer

    app = QApplication.instance() or QApplication(sys.argv)
    from change_times_dialog import ChangeTimesDialog
    if _SIMLIB_LIB not in sys.path:
        sys.path.append(_SIMLIB_LIB)   # appended: SimLib/lib has its own glbls.py
    from wave_seq_dialog import GenerateCountingSequenceDialog

    # ── Inner dialog for multi-bit init values ────────────────────────────────
    class _InitValueDialog(QDialog):
        def __init__(self, port_name, nbits, current_value, parent=None):
            super().__init__(parent)
            self.setWindowTitle(f'Init value — {port_name}  ({nbits} bits)')
            self.result_value = current_value
            self._updating = False

            layout = QVBoxLayout(self)
            layout.addWidget(QLabel(
                f'<b>{port_name}</b> &nbsp; ({nbits} bits)'
                f'<br><small style="color:#888">Enter decimal, 0x hex, or 0b binary</small>'
            ))

            def _row(lbl, attr, placeholder):
                h = QHBoxLayout()
                h.addWidget(QLabel(lbl))
                edit = QLineEdit(placeholder)
                h.addWidget(edit)
                setattr(self, attr, edit)
                layout.addLayout(h)
                return edit

            self._dec = _row('Decimal:', '_dec', str(current_value))
            self._hex = _row('Hex:    ', '_hex', hex(current_value))
            if nbits <= 32:
                self._bin = _row('Binary: ', '_bin', bin(current_value))
            else:
                self._bin = None

            self._err = QLabel('')
            self._err.setStyleSheet('color: #ff6b6b; font-size: 11px;')
            layout.addWidget(self._err)

            bbox = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
            bbox.accepted.connect(self._accept)
            bbox.rejected.connect(self.reject)
            layout.addWidget(bbox)

            self._dec.textEdited.connect(lambda _: self._sync('dec'))
            self._hex.textEdited.connect(lambda _: self._sync('hex'))
            if self._bin:
                self._bin.textEdited.connect(lambda _: self._sync('bin'))

        def _sync(self, source):
            if self._updating:
                return
            self._updating = True
            try:
                if source == 'dec':
                    v = int(self._dec.text().strip(), 10)
                elif source == 'hex':
                    t = self._hex.text().strip()
                    v = int(t, 16) if not t.lower().startswith('0x') else int(t, 0)
                else:
                    t = self._bin.text().strip()
                    v = int(t, 2) if not t.lower().startswith('0b') else int(t, 0)
                self._err.setText('')
                if source != 'dec': self._dec.setText(str(v))
                if source != 'hex': self._hex.setText(hex(v))
                if self._bin and source != 'bin': self._bin.setText(bin(v))
            except ValueError:
                pass
            finally:
                self._updating = False

        def _accept(self):
            try:
                self.result_value = int(self._dec.text().strip(), 10)
                self.accept()
            except ValueError:
                self._err.setText('Enter a valid decimal integer')

    # ── Multi-bit cell widget: label + "…" button ─────────────────────────────
    class _MultiBitWidget(QWidget):
        def __init__(self, port_name, nbits, initial_value, parent_dlg):
            super().__init__()
            self._value = initial_value
            self._nbits = nbits
            self._port_name = port_name
            self._parent_dlg = parent_dlg

            h = QHBoxLayout(self)
            h.setContentsMargins(4, 0, 4, 0)
            self._lbl = QLabel(hex(initial_value))
            self._lbl.setMinimumWidth(
                self._lbl.fontMetrics().horizontalAdvance(hex((1 << nbits) - 1)) + 8)
            btn = QPushButton('…')
            btn.setFixedWidth(26)
            h.addWidget(self._lbl)
            h.addWidget(btn)
            btn.clicked.connect(self._edit)

        def _edit(self):
            dlg = _InitValueDialog(self._port_name, self._nbits,
                                   self._value, self._parent_dlg)
            if dlg.exec() == QDialog.Accepted:
                self._value = dlg.result_value
                self._lbl.setText(hex(self._value))

        def get_value(self):
            return self._value

        def set_value(self, value):
            self._value = value
            self._lbl.setText(hex(self._value))

    # ── Build dialog ──────────────────────────────────────────────────────────
    existing_vals     = _load_existing_init_vals(specs_path)
    existing_save_fmts = _load_existing_save_nds_fmts(specs_path)

    # Restore port classifications, PER, FinishTime, and ResetRelease from
    # the existing specs file so the dialog shows the same state as the last
    # Generate. A specs file with no ResetRelease entry (pre-dates this
    # field) falls back to the current default rather than the old hardcoded
    # 'PER', so opening+saving an older testbench picks up the new default.
    reset_release = '0.1*PER'
    saved_cls, saved_per, saved_finish, saved_reset_release = _load_existing_specs_settings(specs_path)
    if saved_per is not None:
        per = int(saved_per)
    if saved_finish is not None:
        finish = str(saved_finish)
    if saved_reset_release is not None:
        reset_release = str(saved_reset_release)
    if saved_cls:
        new_classified = {k: [] for k in _CAT_KEYS}
        seen = set()
        for key in _CAT_KEYS:
            for p in classified[key]:
                name = p['port']
                if name in seen:
                    continue
                seen.add(name)
                target = saved_cls.get(name, key)
                if target not in _CAT_KEYS:
                    target = key
                new_classified[target].append(p)
        classified = new_classified

    dlg = QDialog()
    dlg.setWindowTitle(f'Edit Input Signals — {module_name}')
    dlg.resize(820, 560)
    _dlg_settings = QSettings('verilogParse', 'gen_verilog_tb')
    _dlg_geom = _dlg_settings.value('review_dialog/geometry')
    if _dlg_geom:
        dlg.restoreGeometry(_dlg_geom)
    root = QVBoxLayout(dlg)
    root.setContentsMargins(6, 2, 6, 6)

    menu_bar = QMenuBar(dlg)
    file_menu = menu_bar.addMenu('File')
    save_act = QAction('Save Inputs', dlg)
    save_act.setShortcut(QKeySequence('Ctrl+S'))
    file_menu.addAction(save_act)
    review_specs_act = QAction('Review Specs', dlg)
    file_menu.addAction(review_specs_act)
    help_menu = menu_bar.addMenu('Help')
    help_act = QAction('Help', dlg)
    help_menu.addAction(help_act)
    root.setMenuBar(menu_bar)

    # Constants row
    cgrp = QGroupBox('Constants')
    crow = QHBoxLayout(cgrp)
    crow.addWidget(QLabel('PER:'))
    per_edit = QLineEdit(str(per))
    per_edit.setFixedWidth(80)
    # Whole numbers only: a stray character (e.g. "2500/") made on_save's int() fail
    # and Edit Waves open nothing (designer 2026-12-05).
    per_edit.setValidator(QIntValidator(1, 10**9))
    crow.addWidget(per_edit)
    # Unit shown explicitly (designer 2026-12-01): PER is in Verilog time units,
    # which are 1 ps (`timescale 1ps / 1fs written by this script).
    crow.addWidget(QLabel('ps (Verilog Time Units)'))
    crow.addSpacing(24)
    crow.addWidget(QLabel('FinishTime:'))
    finish_edit = QLineEdit(finish)
    finish_edit.setFixedWidth(130)
    crow.addWidget(finish_edit)
    crow.addSpacing(24)
    crow.addWidget(QLabel('Reset Release:'))
    reset_release_edit = QLineEdit(reset_release)
    reset_release_edit.setFixedWidth(90)
    reset_release_edit.setToolTip(
        'Time expression at which reset-classified ports (e.g. INIT) release '
        'from their t=0 value back to 0. Applies to all reset ports together.'
    )
    crow.addWidget(reset_release_edit)
    crow.addStretch()
    root.addWidget(cgrp)

    # Port table
    pgrp = QGroupBox('Port Classifications and initial values  (edit as needed)')
    pvbox = QVBoxLayout(pgrp)

    rows = []
    for key, label in zip(_CAT_KEYS, _CAT_LABELS):
        for p in classified[key]:
            rows.append({'port': p, 'orig_key': key, 'label': label})

    tbl = QTableWidget(len(rows), 6)
    # Column indices: 3 Format, 4 Waveform (Edit), 5 Init value.
    tbl.setHorizontalHeaderLabels(['Port', 'Width', 'Classification', 'Format', 'Waveform',
                                   'Init value (t=0)'])
    hdr = tbl.horizontalHeader()
    hdr.setSectionResizeMode(0, QHeaderView.ResizeToContents)
    hdr.setSectionResizeMode(1, QHeaderView.ResizeToContents)
    hdr.setSectionResizeMode(2, QHeaderView.Interactive)
    tbl.setColumnWidth(2, 150)
    # Format / Waveform / Init widths are fitted to their contents once the
    # rows exist (below); Interactive so they can still be dragged wider.
    for col in (3, 4, 5):
        hdr.setSectionResizeMode(col, QHeaderView.Interactive)
    tbl.setEditTriggers(QTableWidget.NoEditTriggers)

    combos_list = []
    fmt_combos  = []   # None for 1-bit, QComboBox for >1-bit
    init_edits  = []   # None for outputs, QLineEdit for 1-bit, _MultiBitWidget for >1
    # Snapshot of each port's Init-value widget as populated from the specs
    # file at dialog-open time. on_save() compares against this to tell
    # "user actually edited this field in this dialog" from "field is just
    # showing what was already on disk when the dialog opened" -- the latter
    # must defer to whatever is on disk *now*, since e.g. the Waveform Editor
    # may have changed this port's t=0 value more recently than this dialog's
    # stale snapshot (see on_save()).
    baseline_init_vals: dict[str, int] = {}
    for i, row in enumerate(rows):
        p         = row['port']
        nbits     = p.get('nbits') or 1
        port_name = p['port']
        category  = row['orig_key']

        tbl.setItem(i, 0, QTableWidgetItem(port_name))
        tbl.setItem(i, 1, QTableWidgetItem(str(nbits)))

        combo = QComboBox()
        combo.addItems(_CAT_LABELS)
        combo.setCurrentText(row['label'])
        tbl.setCellWidget(i, 2, combo)
        combos_list.append(combo)

        # Format column
        if nbits == 1:
            fmt_item = QTableWidgetItem('bit')
            fmt_item.setFlags(Qt.ItemIsEnabled)
            tbl.setItem(i, 3, fmt_item)
            fmt_combos.append(None)
        else:
            fc = QComboBox()
            fc.addItems(['hex', 'decimal', 'signed decimal', 'binary'])
            existing_code = existing_save_fmts.get(port_name)
            if existing_code and existing_code in _FMT_CODE_TO_LABEL:
                fc.setCurrentText(_FMT_CODE_TO_LABEL[existing_code])
            tbl.setCellWidget(i, 3, fc)
            fmt_combos.append(fc)

        if category == 'outputs':
            item = QTableWidgetItem('')
            item.setFlags(Qt.NoItemFlags)
            tbl.setItem(i, 5, item)
            init_edits.append(None)
        else:
            raw_default = existing_vals.get(port_name,
                                            _default_init_val(port_name, category))
            int_default = _parse_init_val(str(raw_default))
            if not isinstance(int_default, int):
                int_default = 0
            baseline_init_vals[port_name] = int_default & ((1 << nbits) - 1)

            if nbits == 1:
                ie = QLineEdit(str(int_default & 1))
                ie.setValidator(QIntValidator(0, 1))
                ie.setFixedWidth(ie.fontMetrics().horizontalAdvance('00') + 16)
                tbl.setCellWidget(i, 5, ie)
                init_edits.append(ie)
            else:
                mbw = _MultiBitWidget(port_name, nbits, int_default, dlg)
                tbl.setCellWidget(i, 5, mbw)
                tbl.setRowHeight(i, mbw.sizeHint().height())
                init_edits.append(mbw)

    # Waveform column: Edit opens the clock dialog (clock rows) or the
    # change-times dialog (data_input rows). Edits are kept in pending_* until
    # a save (Save Inputs / Edit Waves) writes them to the spec.
    pending_clock: dict[str, dict] = {}
    pending_data: dict[str, list] = {}
    edit_btns = []
    for i, (row, combo) in enumerate(zip(rows, combos_list)):
        eb = QPushButton('Edit')
        eb.setAutoDefault(False)
        eb.clicked.connect(lambda _=False, i=i: on_edit_row(i))
        # The table re-shows cell widgets, so hide the button inside a holder.
        holder = QWidget()
        hl = QHBoxLayout(holder)
        hl.setContentsMargins(2, 0, 2, 0)
        hl.addWidget(eb)
        tbl.setCellWidget(i, 4, holder)
        edit_btns.append(eb)

        def _sync_edit_btn(text, eb=eb):
            eb.setVisible(text in ('clock', 'data_input'))
        combo.currentTextChanged.connect(_sync_edit_btn)
        _sync_edit_btn(combo.currentText())

    for col in (3, 4, 5):
        tbl.resizeColumnToContents(col)
        tbl.setColumnWidth(col, tbl.columnWidth(col) + 12)

    pvbox.addWidget(tbl)
    root.addWidget(pgrp)


    # Buttons
    btn_row          = QHBoxLayout()
    edit_sigs_btn    = QPushButton('Edit Waves')
    if simulator not in ('Swift', 'iVerilog'):
        edit_sigs_btn.setEnabled(False)
        edit_sigs_btn.setToolTip('Waveform editing is only available when simulator is set to iVerilog or Swift')
    save_inputs_btn  = QPushButton('Save Inputs')
    close_btn        = QPushButton('Close')
    btn_row.addStretch()
    btn_row.addWidget(edit_sigs_btn)
    btn_row.addWidget(save_inputs_btn)
    btn_row.addWidget(close_btn)
    root.addLayout(btn_row)

    # Track whether the user explicitly asked to save before closing.
    dlg._save_requested = False

    def _save_and_close():
        # Saved here, so _on_dialog_finished mustn't save (and pop the YAML) again.
        dlg._save_requested = False
        if on_save(open_yaml=False) is False:
            return                     # save refused: keep the dialog open
        dlg.done(EXIT_INPUTS_SAVED)

    def _close_without_saving():
        dlg._save_requested = False
        dlg.reject()

    QShortcut(QKeySequence('Ctrl+Q'), dlg).activated.connect(_close_without_saving)
    QShortcut(QKeySequence(Qt.Key_F1), dlg).activated.connect(
        lambda: _show_review_help(dlg)
    )
    save_inputs_btn.clicked.connect(_save_and_close)
    close_btn.clicked.connect(_close_without_saving)

    # Waveform Editor process. Saving there closes it with EXIT_INPUTS_SAVED,
    # which saves this dialog too and hands back to the Main UI.
    _editor_proc: list[subprocess.Popen | None] = [None]
    _editor_timer = QTimer(dlg)
    _editor_timer.setInterval(250)

    def _check_editor():
        p = _editor_proc[0]
        if p is None or p.poll() is None:
            return
        _editor_timer.stop()
        _editor_proc[0] = None
        if p.returncode == EXIT_INPUTS_SAVED:
            _save_and_close()

    _editor_timer.timeout.connect(_check_editor)

    def _on_dialog_finished():
        # Only save when _save_requested is set (Save Inputs / Ctrl+S save
        # directly and clear it).
        # Close, the X button, Ctrl+Q, and Escape discard changes.
        if getattr(dlg, '_save_requested', False):
            on_save(open_yaml=False)
        QSettings('verilogParse', 'gen_verilog_tb').setValue(
            'review_dialog/geometry', dlg.saveGeometry()
        )
        _editor_timer.stop()
        if _editor_proc[0] is not None and _editor_proc[0].poll() is None:
            _editor_proc[0].terminate()

    dlg.finished.connect(_on_dialog_finished)

    def on_save(open_yaml=True):
        new_per           = int(per_edit.text())
        new_finish        = finish_edit.text().strip()
        new_reset_release = reset_release_edit.text().strip()

        new_classified = {k: [] for k in _CAT_KEYS}
        for row, combo in zip(rows, combos_list):
            key = _LABEL_TO_KEY[combo.currentText()]
            new_classified[key].append(row['port'])

        specs = build_specs_dict(module_name, new_classified, new_per, new_finish,
                                  new_reset_release)

        # Override SaveNds formats with whatever the user selected in the Format column.
        save_nds = []
        for row, combo, fc in zip(rows, combos_list, fmt_combos):
            if _LABEL_TO_KEY[combo.currentText()] != 'outputs':
                continue
            port_name = row['port']['port']
            nbits = row['port'].get('nbits') or 1
            fmt_code = _FMT_LABEL_TO_CODE.get(fc.currentText(), 'h') if fc is not None else 'b'
            save_nds.append({'name': port_name, 'format': fmt_code})
        if save_nds:
            specs['SaveNds'] = save_nds

        t0_entry = next((e for e in specs['TimeSpcs'] if e['tm'] == 0), None)
        if t0_entry is not None:
            # Re-read *this exact file's* current t=0 values fresh, right now
            # -- not the `existing_vals` snapshot taken when this dialog
            # opened -- so an external edit made since then (e.g. a Waveform
            # Editor save) isn't clobbered by a field this dialog session
            # never actually touched. Only overwrite a port's on-disk value
            # when its widget genuinely differs from the baseline it was
            # populated with, i.e. the user really edited it here.
            #
            # Deliberately _load_t0_vals_from(specs_path) here, NOT
            # _load_existing_init_vals(specs_path): the latter also merges in
            # SimSpcs/Sandbox copies of this module and prefers any non-zero
            # value found there over a zero here -- meant to protect hand-
            # tuned values (e.g. FRQ=0x40000000) from being reset to a 0
            # placeholder, but it can't distinguish that from a port whose
            # real, intended value legitimately IS 0 (e.g. TIN here) while a
            # stale copy in one of those other files still has an old
            # nonzero value -- exactly the case this block exists to protect
            # against, so consulting those secondary files here would defeat
            # the whole point.
            fresh_disk_vals = _load_t0_vals_from(specs_path)
            t0_vals = []
            for row, combo, ie in zip(rows, combos_list, init_edits):
                if _LABEL_TO_KEY[combo.currentText()] == 'outputs':
                    continue
                port_name = row['port']['port']
                nbits = row['port'].get('nbits') or 1
                if isinstance(ie, QLineEdit):
                    val = _parse_init_val(ie.text())
                elif ie is not None:
                    val = ie.get_value()   # int from _MultiBitWidget
                else:
                    val = 0
                if not isinstance(val, int):
                    val = 0
                val = val & ((1 << nbits) - 1)

                baseline = baseline_init_vals.get(port_name)
                # What's on disk after this save is the new baseline, so a value
                # the Waveform Editor changes later isn't overridden by this
                # dialog's (now already saved) widget value.
                baseline_init_vals[port_name] = val
                if baseline is not None and val == baseline and port_name in fresh_disk_vals:
                    fresh_val = _parse_init_val(str(fresh_disk_vals[port_name]))
                    if isinstance(fresh_val, int):
                        val = fresh_val & ((1 << nbits) - 1)
                        baseline_init_vals[port_name] = val

                # Store multi-bit values as hex strings for readability
                if nbits > 1 and val > 1:
                    val = hex(val)
                t0_vals.append(flow_list([port_name, val]))
            t0_entry['vls'] = t0_vals

        # Preserve non-t0 TimeSpcs entries from the existing file so that
        # edge times edited in wave_edit.py are not overwritten by a Save here.
        # Drop any preserved entries that are at or beyond the new FinishTime
        # so that reducing FinishTime actually shortens the simulation window.
        if Path(specs_path).exists():
            existing = rd_yml(specs_path)
            if existing:
                # The reset-release entry (built above from the Reset Release
                # field) must win over whatever stale copy is on disk -- like
                # t0_entry above, it's a dialog-controlled value that should
                # always take effect on Save, not something wave_edit.py
                # hand-edits. Identify it by port set (every port in the
                # entry is currently classified as a reset port) rather than
                # by its old fixed 'tm' value, since that's exactly what's
                # now user-editable.
                # Only the entry AT the old ResetRelease time is that copy
                # (designer, 2026-12-01): a bench may set its reset ports in
                # other periods too (TST_LDI_RSNTR3: INIT in every period, the
                # INIT pulse in period 17), and dropping every reset-only entry
                # deleted 317 of its 319 entries without a word.
                reset_port_names = {p['port'] for p in new_classified['resets']}
                old_release = existing.get('ResetRelease', 'PER')

                def _is_old_release(e):
                    if not (e.get('vls') and {v[0] for v in e['vls']} <= reset_port_names):
                        return False
                    try:
                        return abs(_time_expr_to_periods(e.get('tm'), new_per)
                                   - _time_expr_to_periods(old_release, new_per)) < 1e-9
                    except Exception:
                        return str(e.get('tm')) == str(old_release)

                existing_non_t0 = [
                    e for e in (existing.get('TimeSpcs') or [])
                    if e.get('tm', 0) != 0 and not _is_old_release(e)
                ]
                if existing_non_t0:
                    finish_time = float(_finish_time_in_periods(new_finish, new_per))
                    clipped = []
                    for entry in existing_non_t0:
                        tm_expr = entry.get('tm')
                        try:
                            tm_per = _time_expr_to_periods(tm_expr, new_per)
                        except Exception:
                            clipped.append(entry)
                            continue
                        if tm_per < finish_time:
                            clipped.append(entry)
                        else:
                            print(f'[gen_verilog_tb] dropped TimeSpcs entry at t={tm_expr} '
                                  f'(>= FinishTime={new_finish})')
                    existing_non_t0 = clipped

                if existing_non_t0:
                    t0 = next((e for e in specs['TimeSpcs'] if e.get('tm', 0) == 0), None)
                    fresh_reset_release = [e for e in specs['TimeSpcs']
                                           if e.get('tm', 0) != 0]
                    specs['TimeSpcs'] = ([t0] if t0 else []) + fresh_reset_release + existing_non_t0

        edited_ports_this_save = list(pending_data)   # ports whose change times were edited here
        _apply_waveform_edits(specs, _disk_specs(), pending_clock, pending_data, new_per)
        pending_clock.clear()
        pending_data.clear()

        # Sections this dialog doesn't generate (AnalogBuses written by SimLib's
        # sine_stimulus.py, CodeLoop, ...) are kept from the file on disk; Save
        # used to drop them (designer, 2026-11-20). A section it generates but
        # left out this time (e.g. Clock, no clock ports) stays out.
        if Path(specs_path).exists():
            on_disk = rd_yml(specs_path) or {}
            for key, val in on_disk.items():
                if key not in specs and key not in _DIALOG_SPECS_KEYS:
                    specs[key] = val

        # Guard (designer, 2026-12-01): refuse to write if a non-t0 time entry
        # on disk would disappear without the user having edited it here. Allowed
        # to go: the old reset-release entry (rewritten from the Reset Release
        # field), entries at or after the new FinishTime (printed above), and
        # every entry of a port whose change times were edited in this dialog.
        lost = _lost_time_entries(_disk_specs(), specs, new_per, new_finish,
                                  reset_port_names_now={p['port'] for p in new_classified['resets']},
                                  edited_ports=set(edited_ports_this_save))
        if lost:
            from PySide6.QtWidgets import QMessageBox
            shown = '\n'.join(f'  t = {tm}: {port} = {val}' for tm, port, val in lost[:12])
            more = f'\n  ... and {len(lost) - 12} more' if len(lost) > 12 else ''
            QMessageBox.critical(
                dlg, f'Save refused — {module_name}',
                f'Saving would delete {len(lost)} time entr{"y" if len(lost) == 1 else "ies"} '
                f'of {Path(specs_path).name} that were not edited here:\n\n{shown}{more}\n\n'
                'Nothing was written. This is a bug in gen_verilog_tb.py on_save(); '
                'report it with the bench name.')
            return False

        write_specs_file(specs, specs_path, force=False)
        _sync_all_after_write(specs, module_name, specs_path, force=False)
        write_tb_file(tb_str, original_netlist, tb_path)
        if open_yaml:
            on_review_specs()
        return True

    save_act.triggered.connect(_save_and_close)

    # ── Waveform column: clock and change-times dialogs ──────────────────────
    def _per_val():
        try:
            return float(per_edit.text())
        except ValueError:
            return 1000.0

    def _disk_specs():
        return (rd_yml(specs_path) or {}) if Path(specs_path).exists() else {}

    def _init_of(i):
        ie = init_edits[i]
        if isinstance(ie, QLineEdit):
            v = _parse_init_val(ie.text())
        elif ie is not None:
            v = ie.get_value()
        else:
            v = 0
        return v if isinstance(v, int) else 0

    def _set_init(i, val):
        ie = init_edits[i]
        if isinstance(ie, QLineEdit):
            ie.setText(str(val & 1))
        elif ie is not None:
            ie.set_value(val)

    def _disk_changes(port):
        """Non-t0 (time in PER, value) entries for port in the spec on disk."""
        per_v, out = _per_val(), []
        for e in (_disk_specs().get('TimeSpcs') or []):
            tm = e.get('tm', 0)
            if tm == 0 or str(tm) == '0':
                continue
            for v in e.get('vls') or []:
                if v and v[0] == port:
                    val = _parse_init_val(str(v[1]))
                    out.append((round(_time_expr_to_periods(tm, per_v), 6),
                                val if isinstance(val, int) else 0))
        return sorted(out)

    def on_edit_row(i):
        port = rows[i]['port']['port']
        nbits = rows[i]['port'].get('nbits') or 1
        finish_pu = _finish_time_in_periods(finish_edit.text().strip(), _per_val())
        if combos_list[i].currentText() == 'clock':
            params = pending_clock.get(port)
            if params is None:
                clk = next((c for c in (_disk_specs().get('Clock') or [])
                            if c.get('clkNm') == port), {})
                params = {
                    'period': _time_expr_to_periods(clk.get('per', 'PER'), _per_val()),
                    'delay': _time_expr_to_periods(clk.get('delay', 0), _per_val()),
                }
            params = dict(params, init=_init_of(i) & 1)
            cd = GenerateCountingSequenceDialog(port, 1, finish_pu, initial_value=_init_of(i),
                                                parent=dlg, params=params, replace_note=False)
            if cd.exec() == QDialog.Accepted:
                pending_clock[port] = cd.params()
                _set_init(i, pending_clock[port]['init'])
            return
        changes = pending_data.get(port)
        if changes is None:
            changes = _disk_changes(port)
        fc = fmt_combos[i]
        fmt_code = _FMT_LABEL_TO_CODE.get(fc.currentText(), 'h') if fc is not None else 'b'
        ctd = ChangeTimesDialog(port, nbits, fmt_code, _init_of(i), changes, finish_pu,
                                _parse_init_val, dlg)
        if ctd.exec() == QDialog.Accepted:
            pending_data[port] = ctd.result_changes
            _set_init(i, ctd.result_init)

    def on_edit_waves():
        # Save first so the editor shows this dialog's current PER, FinishTime
        # and init values (and, on a new testbench, the TB template exists).
        if _editor_proc[0] is None or _editor_proc[0].poll() is not None:
            on_save(open_yaml=False)
            _editor_proc[0] = launch_wave_editor(module_name, specs_path)
            _editor_timer.start()

    edit_sigs_btn.clicked.connect(on_edit_waves)

    _TERM_EDITORS = {'nano', 'vim', 'vi', 'nvim', 'neovim', 'emacs', 'micro', 'pico', 'joe'}

    def on_review_specs():
        editor = os.environ.get('EDITOR', 'nano')
        if Path(editor).name in _TERM_EDITORS:
            for term, flag in [('x-terminal-emulator', '-e'), ('gnome-terminal', '--'),
                                ('konsole', '-e'), ('xfce4-terminal', '-e'), ('xterm', '-e')]:
                try:
                    subprocess.Popen([term, flag, editor, specs_path])
                    return
                except FileNotFoundError:
                    continue
        subprocess.Popen([editor, specs_path])

    def _show_review_help(parent=None):
        help_dlg = QDialog(parent or dlg)
        help_dlg.setWindowTitle('Test Bench Generation — Help')
        help_dlg.resize(660, 560)
        vb = QVBoxLayout(help_dlg)
        browser = QTextBrowser()
        browser.setOpenExternalLinks(True)
        browser.setHtml(_HELP_HTML)
        vb.addWidget(browser)
        close_help = QPushButton('Close')
        close_help.clicked.connect(help_dlg.close)
        vb.addWidget(close_help)
        help_dlg.exec()

    review_specs_act.triggered.connect(on_review_specs)
    help_act.triggered.connect(_show_review_help)

    return dlg.exec()


# ══════════════════════════════════════════════════════════════════════════════
# Group 7 — Entry point
# ══════════════════════════════════════════════════════════════════════════════

def _load_unl_or_fail(module_name):
    """Load .unl module dict, exiting with a clear message if missing."""
    try:
        unl_module = load_unl(module_name)
    except Exception as exc:
        sys.exit(f'[gen_verilog_tb] ERROR: could not load .unl for {module_name}: {exc}')
    if not unl_module:
        sys.exit(f'[gen_verilog_tb] ERROR: no .unl data for {module_name}; run the pipeline first')
    return unl_module


def _prepare_tb_build(module_name, verilog_file):
    """Load the current .unl, correct its top-level circuit param from the
    fresh netlist, and build the TB module string.

    Shared by the interactive review flow and the non-interactive TB-template
    refresh (regenerate_tb_only) -- both need the same up-to-date tb_str /
    original_netlist built from whatever the schematic currently looks like.
    """
    import copy
    unl_module       = _load_unl_or_fail(module_name)
    unl_before       = copy.deepcopy(unl_module)
    original_netlist = rd_file(verilog_file)
    _ensure_top_level_circuit(unl_module, original_netlist, module_name)

    # The netlist embedded into TB_<module>.v is read straight from xschem's
    # fresh output, never through write_modules()'s split step -- so unlike
    # ver_lib/*.v, it never gets circuit_defaults.py's parameter-circuit
    # injection at all. Apply the same pass here, to every module in the
    # blob except the top-level one (whose value _ensure_top_level_circuit
    # just derived above with more careful sync-propagation logic than this
    # pass's per-module rule -- must not have that pre-empted by injecting
    # a value into the embedded copy first).
    original_netlist = circuit_defaults.apply_circuit_defaults_to_text(
        original_netlist, exclude={module_name}
    )

    # Persist the corrected top-level circuit back to the .unl and CircuitLib files
    # so downstream tools see the propagated value, not the bare inferred async default.
    # Each file is written only when its data changes (2026-11-28): the two ruyaml writes
    # took 0.9 s of the 1.7 s this step costs on every Run Simulation.
    unl_path = glbls.libDrctry + module_name + '.unl'
    try:
        with open(unl_path) as fp:
            keyed = fp.readline().startswith(module_name + ':')   # load_unl's {module: ...} form
    except OSError:
        keyed = False
    circuit = _circuit_value(unl_module.get('params'))
    written = []
    if unl_module != unl_before or not keyed:
        wrt_yml(unl_path, {module_name: unl_module})
        written.append(f'{module_name}.unl')
    try:
        circlib_mod = rd_yml(glbls.twos_cmplt_dir + module_name + '.yml')
        if isinstance(circlib_mod, dict):
            new_params = [p for p in (circlib_mod.get('params') or [])
                          if p.get('name') != 'circuit'] + [
                              {'kind': 'str', 'name': 'circuit', 'value': circuit}
                          ]
            if new_params != circlib_mod.get('params'):
                circlib_mod['params'] = new_params
                wrt_yml(glbls.twos_cmplt_dir + module_name + '.yml', circlib_mod)
                written.append(f'CircuitLib/{module_name}.yml')
    except Exception as exc:
        print(f'[gen_verilog_tb] WARNING: could not update CircuitLib/{module_name}.yml: {exc}')
    if written:
        print(f'[gen_verilog_tb] Propagated circuit={circuit} to {" and ".join(written)}')
    else:
        print(f'[gen_verilog_tb] circuit={circuit} already in {module_name}.unl and '
              f'CircuitLib/{module_name}.yml -- not rewritten')

    classified = classify_ports(unl_module)
    tb_str     = build_tb_module(module_name, classified, unl_module, original_netlist)
    return unl_module, original_netlist, classified, tb_str


def regenerate_tb_only(module_name, verilog_file, tb_path,
                        specs_path=None, per=1000, finish='64*PER'):
    """Rebuild TB_<module>.v from the current schematic netlist.

    Normally never touches the specs file, so it's safe to call
    automatically (e.g. from --ensure-tb) without risking a manually-edited
    or saved-waveform specs file being overwritten with freshly-derived
    defaults -- a schematic edit that only changes internal wiring shouldn't
    discard the user's stimulus/classification work.

    The one exception: if `specs_path` is given and its classified port set
    no longer matches the module's current I/O ports (a schematic edit
    added, removed, or repurposed a port -- e.g. an internal wire that used
    to be classified as a data input, or a real port like CLK never
    classified at all), the ENTIRE simulation built from that specs file is
    wrong regardless of what else it contains: a bad top-level port list
    means nothing in TimeSpcs/Signals/SaveNds is trustworthy either, so
    there is nothing left to protect. In that case the specs file is
    regenerated from scratch (Constants.PER/FinishTime/ResetRelease carried
    over from the stale file when present), overriding the normal
    no-clobber rule.
    """
    unl_module, original_netlist, classified, tb_str = _prepare_tb_build(
        module_name, verilog_file)
    write_tb_file(tb_str, original_netlist, tb_path)

    if specs_path is None:
        return
    mismatch = _specs_ports_mismatch(specs_path, unl_module)
    if mismatch is None:
        return
    extra, missing = mismatch
    detail = []
    if extra:
        detail.append(f'no longer real ports: {sorted(extra)}')
    if missing:
        detail.append(f'unclassified real ports: {sorted(missing)}')
    print(f'[gen_verilog_tb] {specs_path} I/O ports out of sync with the current '
          f'schematic ({"; ".join(detail)}) -- regenerating despite the normal '
          f'no-clobber rule, since a wrong port list invalidates the whole spec')
    existing = rd_yml(str(specs_path)) or {}
    constants = existing.get('Constants') or {}
    if isinstance(constants, list):     # [[name, value], ...] form (SimLib Coverage, wave_edit)
        constants = {str(c[0]): c[1] for c in constants
                     if isinstance(c, (list, tuple)) and len(c) == 2}
    new_per = int(float(constants.get('PER', per)))
    new_finish = existing.get('FinishTime', finish)
    new_reset_release = existing.get('ResetRelease', '0.1*PER')
    specs_dict = build_specs_dict(module_name, classified, new_per, new_finish, new_reset_release)
    # A stimulus written before the ports were ever classified -- e.g. SimLib's
    # Coverage generator filling the iVerilog specs from SPICE mode -- only
    # lacks Classifications; if every port it drives is a current real input,
    # keep it rather than replacing it with default stimulus.
    old_ts = existing.get('TimeSpcs') or []
    driven = {str(v[0]) for e in old_ts for v in (e.get('vls') or [])
              if isinstance(v, (list, tuple)) and v}
    real_inputs = {p['port'] for p in unl_module.get('inPrts', [])}
    if old_ts and not extra and driven and driven <= real_inputs:
        # Default t=0 values (power ports, resets, ...) for every port the old
        # stimulus doesn't drive, then the old stimulus itself.
        default_t0 = [v for v in specs_dict['TimeSpcs'][0]['vls'] if v[0] not in driven]
        old_ts = [dict(e) for e in old_ts]
        if old_ts[0].get('tm') in (0, '0'):
            old_ts[0]['vls'] = default_t0 + list(old_ts[0].get('vls') or [])
        else:
            old_ts.insert(0, {'tm': 0, 'vls': default_t0})
        specs_dict['TimeSpcs'] = old_ts
        print(f'[gen_verilog_tb] kept existing TimeSpcs ({len(old_ts)} entries) '
              f'for {sorted(driven)}')
    write_specs_file(specs_dict, specs_path, force=True)
    _sync_all_after_write(specs_dict, module_name, specs_path, force=True)


def _postprocess_and_open_review(module_name, verilog_file, specs_path, tb_path,
                                  per, finish, sandbox, viewer, simulator, auto, force):
    """Common tail: propagate circuit=, classify ports, then open review dialog or write files."""
    unl_module, original_netlist, classified, tb_str = _prepare_tb_build(module_name, verilog_file)

    if not auto:
        proj_dir = Path(verilog_file).parent.parent
        return show_review_dialog(module_name, classified, per, finish,
                                  specs_path, tb_path, tb_str, original_netlist,
                                  sandbox=sandbox, viewer=viewer,
                                  simulator=simulator, proj_dir=proj_dir)

    specs_dict = build_specs_dict(module_name, classified, per, finish)
    write_specs_file(specs_dict, specs_path, force=force)
    if not sandbox:
        _sync_all_after_write(specs_dict, module_name, specs_path)
    write_tb_file(tb_str, original_netlist, tb_path)

    print(f'\n[gen_verilog_tb] Done.')
    print(f'  Specs : {specs_path}')
    print(f'  TB    : {tb_path}')
    if not sandbox:
        print(f'  Next  : vy makeTB.py {module_name}')


def main():
    args = parse_args()
    verilog_file = os.path.abspath(args.verilog_file)

    if not os.path.isfile(verilog_file):
        sys.exit(f'[gen_verilog_tb] ERROR: file not found: {verilog_file}')

    module_name = extract_module_name(verilog_file)
    print(f'[gen_verilog_tb] Top module: {module_name}')

    _parse_cfg  = rd_yml(str(_SCRIPT_DIR / 'parse_verilog.cfg')) or {}
    _viewer     = _parse_cfg.get('viewer', 'GtkWave')
    _simulator  = _parse_cfg.get('simulator', 'iVerilog')

    specs_path, tb_path = resolve_out_paths(module_name, sandbox=args.sandbox,
                                             simulator=_simulator)

    if args.ensure_pipeline:
        run_pipeline_if_needed(verilog_file, module_name)
        return

    if args.ensure_tb:
        run_pipeline_if_needed(verilog_file, module_name)
        if tb_template_stale(verilog_file, tb_path):
            print(f'[gen_verilog_tb] TB template stale for {module_name} — '
                  f'refreshing from current schematic netlist')
            regenerate_tb_only(module_name, verilog_file, tb_path,
                                specs_path=specs_path, per=args.per, finish=args.finish)
        else:
            print(f'[gen_verilog_tb] TB template up to date for {module_name}')
            # The TB template can be up to date (embedded netlist snapshot
            # unchanged) while the specs file's port classifications have
            # still drifted (e.g. hand-edited, or a prior run only got as
            # far as the pipeline refresh) -- check independently.
            unl_module = _load_unl_or_fail(module_name)
            mismatch = _specs_ports_mismatch(specs_path, unl_module)
            if mismatch is not None:
                regenerate_tb_only(module_name, verilog_file, tb_path,
                                    specs_path=specs_path, per=args.per, finish=args.finish)
        return

    if not args.review_only:
        run_pipeline_if_needed(verilog_file, module_name)
    result = _postprocess_and_open_review(module_name, verilog_file, specs_path, tb_path,
                                          args.per, args.finish, args.sandbox,
                                          _viewer, _simulator, args.auto, args.force)
    if result == EXIT_INPUTS_SAVED:
        sys.exit(EXIT_INPUTS_SAVED)


if __name__ == '__main__':
    main()
