"""Shared by the analog and the digital simulation programs: symbol and schematic lookup, SPICE
netlisting, project folders, the SPICE hierarchy, node states and probes, the operating-point display, small
UI helpers. Moved verbatim from run_sim_ui.py (stage 2 of ~/.claude/plans/analog-digital-sim-split.md).

init_node_states rebinds the node-state tables (_key_to_path, _path_to_key, _type_by_instances, _current_gate,
_group_parallel_instances): other modules read and set them as sim_common.<name>, never by copying the name.
"""

import os
import re
import resource
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from lib.folders import NGSPICE_DIR, local, local_text
from collections import defaultdict
import lib.glbls as glbls
from lib.glbls import rd_file, wrt_file, rd_yml, wrt_yml, sv2glbls, rfsh_glbls
from lib.tb_parser import strip_bus_brackets
from lib.spice_netlist import SubcktInfo, _SUBCKT_RE, _ENDS_RE, _XINST_RE, _join_continuations

_SCRIPT_DIR   = Path(__file__).resolve().parent.parent    # SimLib/ (this file is in SimLib/lib/)
_NGSPICE_ROOT = NGSPICE_DIR                     # .../NgSpice/

_XSCHEMRC     = local('~/.xschem/xschemrc')
_SYS_XSCHEMRC = Path('/usr/local/share/xschem/xschemrc')
_DIG_LIB_SEL  = local('~/.xschem/dig_lib_sel.tcl')


def _write_dig_lib_sel() -> None:
    """Write ~/.xschem/dig_lib_sel.tcl from the dig_lib_path config value.

    xschemrc sources this file at the third XSCHEM_LIBRARY_PATH position so
    xschem uses whichever digital library is currently selected.
    """
    path = globals().get('dig_lib_path')
    if not path:
        return
    _DIG_LIB_SEL.write_text(f'append XSCHEM_LIBRARY_PATH :{path}\n')


# ══════════════════════════════════════════════════════════════════════════════
# Group 1b — File-mode detection and testbench helpers
# ══════════════════════════════════════════════════════════════════════════════

# Known digital cell libraries; symbols from these default to the iVerilog simulator.
_DIGITAL_LIB_TOKENS = frozenset({
    'std28_lib', 'dig_lib', 'std_dig_lib', 'ver_lib',
})

_SPICE_EXTS   = frozenset({'.sp', '.spice', '.cir', '.circ'})
_CONTROL_RE   = re.compile(r'\.control\b.*?\.endc\b', re.IGNORECASE | re.DOTALL)
_ANALYSIS_CMD_RE = re.compile(
    r'^[ \t]*(?:\*[ \t]*)?\.?(tran|ac|dc|op)\b[^\n]*',
    re.IGNORECASE | re.MULTILINE)
_LET_AN_RE = re.compile(
    r'^[ \t]*let\s+__[a-z]+__\s*=[^\n]*\n?',
    re.IGNORECASE | re.MULTILINE)


def _extract_control_block(text: str) -> str | None:
    m = _CONTROL_RE.search(text)
    return m.group(0) if m else None


def _is_digital_library(sym_file: Path | None) -> bool:
    """Return True if the symbol lives under a known digital cell library."""
    if sym_file is None:
        return False
    path_lower = str(sym_file).lower()
    return any(token in path_lower for token in _DIGITAL_LIB_TOKENS)


def _is_file_mode(arg: str) -> bool:
    """True when arg is a path to an existing SPICE testbench file."""
    return Path(arg).suffix.lower() in _SPICE_EXTS


def _archive_to_dir(tb_path: Path) -> Path:
    """Copy tb_path into <parent>/archives/ with a timestamp suffix; return archive path."""
    archives = tb_path.parent / 'archives'
    archives.mkdir(exist_ok=True)
    ts   = datetime.now().strftime('%Y%m%d_%H%M%S')
    dest = archives / f'{tb_path.stem}_{ts}{tb_path.suffix}'
    shutil.copy2(tb_path, dest)
    return dest



def parse_tb_for_sym_and_netlist(
    tb_path: Path,
) -> tuple[str, Path | None, Path | None]:
    """Extract sym_name, netlist_path, and raw_file_path from an existing testbench.

    Scans for:
      - XDUT … <sym_name> (last non-param token on the XDUT line)
      - .inc / .include <path>          → separate netlist file for hierarchy
      - write <path> in .control block  → expected raw output file

    Fallbacks:
      sym_name    — tb_path.stem with '_tb' suffix stripped
      netlist     — <proj_dir>/<sym_name>.{spice,sp,cir,circ} if any exist
      raw_path    — None (caller uses <proj_dir>/<sym_name>.raw)
    """
    text     = rd_file(str(tb_path))
    proj_dir = tb_path.parent

    sym_name:      str         = ''
    netlist_path:  Path | None = None
    raw_file_path: Path | None = None

    _xdut_re  = re.compile(r'^\s*XDUT\s+(.*)', re.IGNORECASE)
    _inc_re   = re.compile(r'^\s*\.inc(?:lude)?\s+(\S+)', re.IGNORECASE)
    _write_re = re.compile(r'^\s*write\s+(\S+)', re.IGNORECASE)

    for line in text.splitlines():
        if not sym_name:
            m = _xdut_re.match(line)
            if m:
                tokens = [t for t in m.group(1).split() if '=' not in t]
                if tokens:
                    sym_name = tokens[-1]
        if netlist_path is None:
            m = _inc_re.match(line)
            if m:
                raw_p = m.group(1).strip().strip('"\'')
                p = Path(raw_p)
                if not p.is_absolute():
                    p = (proj_dir / p).resolve()
                if p.exists():
                    netlist_path = p
        if raw_file_path is None:
            m = _write_re.match(line)
            if m:
                raw_p = m.group(1).strip().strip('"\'')
                p = Path(raw_p)
                if not p.is_absolute():
                    p = (proj_dir / p).resolve()
                raw_file_path = p

    if not sym_name:
        stem = tb_path.stem
        sym_name = stem[:-3] if stem.endswith('_tb') else stem

    if netlist_path is None:
        for ext in ('.spice', '.sp', '.cir', '.circ'):
            candidate = proj_dir / (sym_name + ext)
            if candidate.exists():
                netlist_path = candidate
                break

    return sym_name, netlist_path, raw_file_path


# ══════════════════════════════════════════════════════════════════════════════
# Group 2 — xschem symbol finding and netlist generation
# ══════════════════════════════════════════════════════════════════════════════

def parse_xschem_lib_paths(xschemrc: Path = _XSCHEMRC) -> list[str]:
    """Parse XSCHEM_LIBRARY_PATH from ~/.xschem/xschemrc and any sourced files.

    Handles the project's pattern of:
        set XSCHEM_LIBRARY_PATH {}
        append XSCHEM_LIBRARY_PATH :/some/path
        source ~/.xschem/dig_lib_sel.tcl   ← followed recursively
        ...
    Expands ${XSCHEM_SHAREDIR} and ~ and returns only existing directories.
    """
    home = str(Path.home())

    def _collect(tcl_file: Path, sharedir: str, seen: set, raw_paths: list) -> None:
        if tcl_file in seen or not tcl_file.exists():
            return
        seen.add(tcl_file)
        text = tcl_file.read_text(errors='replace')
        # Process append and source directives in document order so that
        # sourced files are inserted at the right position in the path, not
        # appended after all appends from the current file.
        combined = re.compile(
            r'^\s*(?:'
            r'(?P<append>append\s+XSCHEM_LIBRARY_PATH\s+(.*))'
            r'|(?P<source>source\s+(\S+))'
            r')',
            re.MULTILINE,
        )
        for m in combined.finditer(text):
            if m.group('append') is not None:
                raw = m.group(2).strip().strip('"\'').lstrip(':').strip()
                if not raw or raw.startswith('#'):
                    continue
                raw = raw.replace('${XSCHEM_SHAREDIR}', sharedir).replace('~', home)
                if raw:
                    raw_paths.append(raw)
            else:
                sourced = m.group(4).strip('"\'').replace('~', home)
                _collect(Path(sourced).expanduser(), sharedir, seen, raw_paths)

    text = xschemrc.read_text(errors='replace') if xschemrc.exists() else ''
    m = re.search(r'^\s*set\s+XSCHEM_SHAREDIR\s+(\S+)', text, re.MULTILINE)
    sharedir = m.group(1) if m else '/usr/local/share/xschem'

    raw_paths: list[str] = []
    _collect(xschemrc, sharedir, set(), raw_paths)

    result: list[str] = []
    for p in raw_paths:
        expanded = str(Path(p).expanduser().resolve())
        if Path(expanded).is_dir() and expanded not in result:
            result.append(expanded)
    return result


def find_symbol_file(sym_name: str, lib_paths: list[str] | None = None) -> Path | None:
    """Return the best matching <sym_name>.sym from lib_paths (searched recursively).

    Prefers a match whose corresponding .sch file also exists (sym/ → sch/).
    Falls back to the first match if no sym+sch pair is found.
    """
    if lib_paths is None:
        lib_paths = parse_xschem_lib_paths()
    target  = sym_name if sym_name.endswith('.sym') else sym_name + '.sym'
    first_hit: Path | None = None
    for lib_dir in lib_paths:
        for hit in Path(lib_dir).rglob(target):
            hit = hit.resolve()
            if first_hit is None:
                first_hit = hit
            sch = find_sch_for_sym(hit)
            if sch is not None:
                return hit          # prefer the hit that also has a .sch
    return first_hit


def find_sch_for_sym(sym_file: Path) -> Path | None:
    """Return the .sch counterpart for a .sym file.

    xschem places sym and sch files in parallel sym/ and sch/ directories.
    Tries replacing /sym/ with /sch/ in the path first, then same directory.
    """
    sch = Path(str(sym_file).replace('/sym/', '/sch/')).with_suffix('.sch')
    if sch.exists():
        return sch
    fallback = sym_file.with_suffix('.sch')
    return fallback if fallback.exists() else None


def find_sch_in_library(sym_name: str, lib_paths: list[str]) -> Path | None:
    """Search for <sym_name>.sch directly in lib_paths (recursive).

    Used as a fallback when no .sym file exists — e.g. for testbench schematics
    that have ipin/opin ports but haven't had a symbol generated yet.
    """
    target = (sym_name + '.sch') if not sym_name.endswith('.sch') else sym_name
    for lib_dir in lib_paths:
        for hit in Path(lib_dir).rglob(target):
            return hit.resolve()
    return None


def find_pin_order(
    sym_name: str,
    lib_paths: list[str],
) -> tuple[list[str], dict[str, str]] | None:
    """Return canonical port order for sym_name from its .sym file's sim_pinnumber.

    Uses find_symbol_file to locate <sym_name>.sym.  Parses sim_pinnumber
    attributes to build the canonical (ports, port_dirs) tuple.

    Side effect: creates/updates <sym_dir>/../pin/pinOrder.yml to match the
    sym file.  Prints a one-line notice when the yml is created or updated.

    Returns None if the sym file cannot be found and no pinOrder.yml entry exists.
    """
    from lib.pin_order import parse_sym_pin_order, load_pin_order_yml, save_pin_order_yml

    sym_file = find_symbol_file(sym_name, lib_paths)

    if sym_file is not None:
        result = parse_sym_pin_order(sym_file)
        if result is not None:
            sym_ports, sym_dirs = result
            pin_yml = sym_file.parent.parent / 'pin' / 'pinOrder.yml'
            existing = load_pin_order_yml(pin_yml).get(sym_name)
            if existing != sym_ports:
                action = 'Updating' if existing is not None else 'Creating'
                print(f'[pin_order] {action} pinOrder.yml entry for {sym_name}')
                save_pin_order_yml(pin_yml, sym_name, sym_ports, sym_dirs)
            return sym_ports, sym_dirs

    # sym file not found or has no sim_pinnumber — try pinOrder.yml as fallback
    if sym_file is not None:
        pin_yml = sym_file.parent.parent / 'pin' / 'pinOrder.yml'
        existing = load_pin_order_yml(pin_yml).get(sym_name)
        if existing:
            dirs = {p: 'in' for p in existing}
            return existing, dirs

    # Search all lib_paths for a pinOrder.yml that mentions sym_name
    from lib.pin_order import load_pin_order_yml
    for lib_dir in lib_paths:
        for pin_yml in Path(lib_dir).rglob('pinOrder.yml'):
            entry = load_pin_order_yml(pin_yml).get(sym_name)
            if entry:
                dirs = {p: 'in' for p in entry}
                return entry, dirs

    return None


def build_pin_order_cache(
    all_subckt_names: list[str],
    sym_name: str,
    lib_paths: list[str],
) -> dict[str, list[str]]:
    """Build/validate the persistent subckt_pin_orders cache in glbls.

    For each subcircuit name, looks up canonical port order via find_pin_order.
    Fatal error if the top-level DUT (sym_name) cannot be resolved.
    Updates glbls.subckt_pin_orders and persists via sv2glbls if anything changed.
    Returns the updated cache dict.
    """
    changed = False
    for name in all_subckt_names:
        result = find_pin_order(name, lib_paths)
        if result is None and name == sym_name:
            raise SystemExit(
                f'[pin_order] Fatal: cannot determine pin order for top-level DUT {name}'
            )
        if result is None:
            print(f'[pin_order] Warning: no pin order for {name}; using netlist order')
            continue
        ports, _ = result
        if glbls.subckt_pin_orders.get(name) != ports:
            glbls.subckt_pin_orders[name] = ports
            changed = True
    if changed:
        sv2glbls('subckt_pin_orders')
    return dict(glbls.subckt_pin_orders)


def reorder_subckt_header(
    netlist_text: str,
    sym_name: str,
    canonical_ports: list[str],
) -> str:
    """Defensively patch the first .subckt <sym_name> header to canonical port order.

    If the header already matches canonical_ports the text is returned unchanged.
    Prints a one-line notice when a reordering is actually applied.
    """
    pattern = re.compile(
        r'^(\.subckt\s+' + re.escape(sym_name) + r')\s+(\S[^\n]*)',
        re.IGNORECASE | re.MULTILINE,
    )

    def _replacer(m: re.Match) -> str:
        current = m.group(2).split()
        if current == canonical_ports:
            return m.group(0)
        if set(current) != set(canonical_ports):
            # Canonical list (from .sym file) has different ports than the
            # netlist — likely a stale sym with bus notation (e.g. INV[0:10])
            # while the sch now uses expanded names (INV0…INV10).  Do not
            # overwrite; the netlist order is authoritative.
            print(
                f'[pin_order] Skipping reorder of {sym_name}: '
                f'sym ports {canonical_ports} do not match netlist ports {current}'
            )
            return m.group(0)
        print(
            f'[pin_order] Reordering {sym_name} .subckt header: '
            f'{current} → {canonical_ports}'
        )
        return m.group(1) + ' ' + ' '.join(canonical_ports)

    return pattern.sub(_replacer, netlist_text, count=1)


def gen_spice_netlist(sch_file: Path, out_dir: Path) -> Path | None:
    """Run xschem -b -s -x -q -n to produce a SPICE netlist.

    Returns the generated .spice/.sp file path, or None on failure.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        'xschem',
        '--rcfile', str(_XSCHEMRC),
        '--tcl', f'set netlist_dir {out_dir}',
        '-b', '-s', '-x', '-q', '-n',
        str(sch_file),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    stem = sch_file.stem
    for ext in ('.spice', '.sp'):
        candidate = out_dir / (stem + ext)
        if candidate.exists():
            return candidate
    if result.returncode not in (0, 10):
        print(f'[run_sim_ui] xschem exited {result.returncode}')
        print(result.stderr[:600])
    return None


def generate_symbol_from_schematic(sch_file: Path) -> Path | None:
    """Auto-generate a missing top-level DUT .sym from its .sch.

    Runs xschem's make_symbol (the same Tcl proc behind "Make symbol from
    schematic"), moves the result from alongside the .sch into the sibling
    sym/ directory, and numbers its pins via assign_pin_numbers so pin-order
    resolution (find_pin_order) can find it. Only ever called when no .sym
    exists yet, so make_symbol's overwrite-confirmation path never triggers.

    Returns the new .sym path, or None on any failure -- callers should
    fall back to today's existing "no symbol" handling.
    """
    from lib.pin_order import assign_pin_numbers

    cmd = [
        'xschem',
        '--rcfile', str(_XSCHEMRC),
        # --tcl runs before startup (for xschemrc variables); --command runs
        # after startup completes, once make_symbol and its supporting
        # globals (symbol_width, XSCHEM_SHAREDIR) are actually defined.
        '--command', f'make_symbol {{{sch_file}}}',
        '-b', '-q',
    ]
    try:
        subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    except (subprocess.SubprocessError, OSError) as exc:
        print(f'[run_sim_ui] make_symbol failed: {exc}')
        return None

    raw_sym = sch_file.with_suffix('.sym')
    if not raw_sym.exists():
        print(f'[run_sim_ui] make_symbol did not produce {raw_sym}')
        return None

    sch_str = str(sch_file)
    if '/sch/' in sch_str:
        target = Path(sch_str.replace('/sch/', '/sym/')).with_suffix('.sym')
    else:
        target = raw_sym  # no sch/ sibling convention here; leave in place

    if target != raw_sym:
        target.parent.mkdir(parents=True, exist_ok=True)
        raw_sym.replace(target)

    assign_pin_numbers(target)
    return target


# ══════════════════════════════════════════════════════════════════════════════
# Group 2b — Project directory management
# ══════════════════════════════════════════════════════════════════════════════

def project_dir(sym_name: str) -> Path:
    """Return the per-symbol project directory under NgSpice/."""
    return _NGSPICE_ROOT / sym_name


def load_or_init_yml(path: Path, defaults: dict) -> dict:
    """Load YAML from path; if missing, write defaults and return them.

    If the file exists but is missing keys that are now in defaults (e.g. a
    newly-added parameter), the missing keys are merged in and the file is
    updated so subsequent runs don't need this repair step.
    """
    if path.exists():
        loaded = rd_yml(str(path))
        merged = {**defaults, **loaded}   # defaults fill gaps; loaded values win
        if merged != dict(loaded):
            wrt_yml(str(path), merged)
        return merged
    wrt_yml(str(path), dict(defaults))
    return dict(defaults)


def setup_project(sym_name: str) -> tuple[Path, dict, dict, dict]:
    """Create project dir and load (or initialise) params.yml, options.yml, set.yml.

    Returns (proj_dir, params, options, set_vals).
    """
    pdir = project_dir(sym_name)
    pdir.mkdir(parents=True, exist_ok=True)
    params   = load_or_init_yml(pdir / 'params.yml',  glbls.tb_params)
    options  = load_or_init_yml(pdir / 'options.yml', glbls.tb_options)
    set_vals = load_or_init_yml(pdir / 'set.yml',     glbls.tb_set)
    return pdir, params, options, set_vals


def fix_model_subckt_names(netlist_text: str, lib_paths: list[str], top: str = '') -> str:
    """Rename .subckt definitions that use Verilog model= names to their SPICE sym names.

    xschem 3.4.8RC emits `.subckt DG_SNGL2DIFF_1X2` (the `model=` template
    attribute) while instance lines reference `S2DIFF_1X2` (the @symname).
    This detects orphan definitions — defined but never instantiated — and
    checks whether the name matches a `model=` attribute in a .sym file whose
    stem IS referenced.  If so, the definition is renamed to the sym stem.
    `top` (the bench or cell itself, never instantiated) is not looked up: each search reads
    the libraries' .sym files.
    """
    # Light parse: collect defined names and all referenced subcircuit types.
    defined: list[str] = []
    referenced: set[str] = set()
    _sub_re  = re.compile(r'^\s*\.subckt\s+(\S+)', re.IGNORECASE)
    _xinst_re = re.compile(r'^\s*X\S+\s+(.*)', re.IGNORECASE)
    _ends_re  = re.compile(r'^\s*\.ends\b', re.IGNORECASE)

    # An instance's cell name is its last token, often on a `+` continuation line: join them first
    # (2026-12-17: 57 cells of TST_CORDIC4 counted as orphans, 7 s of searching).
    for line in re.sub(r'\n\+', ' ', netlist_text).splitlines():
        m = _sub_re.match(line)
        if m:
            defined.append(m.group(1))
            continue
        m = _xinst_re.match(line)
        if m:
            tokens = [t for t in m.group(1).split() if '=' not in t]
            if tokens:
                referenced.add(tokens[-1])

    orphans = [n for n in defined if n not in referenced and n.lower() != top.lower()]
    if not orphans:
        return netlist_text

    renames: dict[str, str] = {}
    for orphan in orphans:
        _model_re = re.compile(r'\bmodel=' + re.escape(orphan) + r'\b')
        for lib_dir in lib_paths:
            found = False
            for sym_path in Path(lib_dir).rglob('*.sym'):
                try:
                    sym_text = sym_path.read_text(errors='replace')
                except OSError:
                    continue
                if not _model_re.search(sym_text):
                    continue
                stem = sym_path.stem
                if stem in referenced:
                    renames[orphan] = stem
                    print(f'[fix_netlist] Renaming .subckt {orphan} → {stem} '
                          f'(Verilog model= in {sym_path.name})')
                found = True
                break
            if found:
                break

    for orphan, stem in renames.items():
        pattern = re.compile(
            r'^(\.subckt\s+)' + re.escape(orphan) + r'\b',
            re.IGNORECASE | re.MULTILINE,
        )
        netlist_text = pattern.sub(lambda m, s=stem: m.group(1) + s, netlist_text)

    return netlist_text



def build_hierarchy(subckts: dict[str, SubcktInfo], top_name: str) -> SubcktInfo | None:
    """Recursively attach child SubcktInfo objects into each node's .children dict."""
    top = subckts.get(top_name)
    if top is None:
        # Case-insensitive fallback
        for k, v in subckts.items():
            if k.lower() == top_name.lower():
                top = v
                break
    if top is None:
        return None
    _attach_children(top, subckts, visited=set())
    return top


def _attach_children(sc: SubcktInfo, subckts: dict[str, SubcktInfo], visited: set[str]):
    visited.add(sc.name)
    for inst in sc.instances:
        child_name = inst['subckt']
        if child_name not in sc.children and child_name in subckts and child_name not in visited:
            child = subckts[child_name]
            sc.children[child_name] = child
            _attach_children(child, subckts, visited.copy())


# ══════════════════════════════════════════════════════════════════════════════
# Group 4 — Node selection state
# ══════════════════════════════════════════════════════════════════════════════

# _node_states[inst_path][node_name] = {'save': bool, 'display': bool}
# inst_path examples: 'xdut', 'xdut.xltch0', 'xdut.xltch1'
# Parallel instances (identical nets) share the first representative's inst_path.
_node_states:  dict[str, dict[str, dict[str, bool]]] = {}

# Save All Nodes (designer, 2026-12-11). Off: a SPICE run saves only the nodes
# whose Save or Display box is ticked, plus the supply-current probes
# (Measure -> Power, Probe Children), so results stay small. On: every node is
# saved, as needed by whole-circuit power estimation and calibration. Set by
# the Main UI's Save All Nodes switch (per bench, <bench>/save_prefs.yml);
# always on in headless runs (SIMLIB_NO_VIEWER: characterize_cells.py,
# characterize_ff.py, characterize_latch.py, run_record.py, sim_compare.py).
_full_save: bool = False


def set_full_save(on: bool) -> None:
    global _full_save
    _full_save = bool(on)


def full_save_on() -> bool:
    return _full_save or bool(os.environ.get('SIMLIB_NO_VIEWER'))


def node_is_saved(state: dict) -> bool:
    """True when a node's voltage (or V-source current) goes into the SPICE
    results: its Save or Display box is ticked, or Save All Nodes is on and the
    node is not excluded from it ('nosave': cleared by hand or by a Clear in the
    Circuit Hierarchy menu while Save All Nodes is on; designer 2026-12-14).
    Headless runs (SIMLIB_NO_VIEWER) save everything, exclusions or not."""
    if os.environ.get('SIMLIB_NO_VIEWER'):
        return True
    return ((_full_save and not state.get('nosave'))
            or bool(state.get('save')) or bool(state.get('display')))


def any_nosave() -> bool:
    """True when Save All Nodes has exclusions that a UI run must honour (then the
    save list is written node by node instead of 'save all')."""
    if os.environ.get('SIMLIB_NO_VIEWER'):
        return False
    return any(st.get('nosave') for states in _node_states.values() for st in states.values())


def clear_nosave() -> None:
    """Drop every exclusion (Save All Nodes switched on or off starts afresh)."""
    for states in _node_states.values():
        for st in states.values():
            st.pop('nosave', None)
_inst_subckt:  dict[str, SubcktInfo] = {}   # inst_path → SubcktInfo
_label_to_inst_path: dict[str, str]  = {}   # wave-group display label → inst_path

_supply_probing: dict[str, list[tuple[str, str, str]]] = {}
# inst_path → [(port_name, original_net, vsrc_name), ...]
# VCP n+ is on the DUT-side so i(VCP) > 0 for normal supply current drawn.

_behavioral_probing: dict[str, list[tuple[str, str]]] = {}
# inst_path → selected for digital power estimation (iVerilog / Swift).
# These are set by the hierarchy-tree context menu in digital mode and
# pre-check the corresponding rows in the Power Measurement dialog.

# Hierarchy-tree grouping behaviour.  Spice instances with identical net
# connections are folded into one tree item labelled TYPE (×N).  Verilog
# hierarchy (.mod-based) keeps every instantiation on its own line so the
# digital-mode tree matches the per-instance VCD scope view.
_group_parallel_instances: bool = True

# Power-supply rail names excluded from "Display All" (case-insensitive match).
_SUPPLY_RAIL_NODES: frozenset[str] = frozenset({
    'VDD', 'VDDA', 'VSS', 'VSSA', 'VDDH', 'VCC', 'VCCH',
})


# Persistent-index maps — built by _build_key_maps, used to round-trip
# between _node_states and the tuple-keyed glbls.node_states_persist dict.
_key_to_path:      dict[tuple, tuple[str, str]] = {}  # tuple_key → (inst_path, node)
_path_to_key:      dict[tuple[str, str], tuple] = {}  # (inst_path, node) → tuple_key
_type_by_instances: dict[tuple, str]            = {}  # tuple(sorted inst names) → type name
_current_gate:     str = ''                           # top-level gate name in use
_root_path:        str = ''                           # its instance path ('xdut' / 'vdut')


def _sorted_nodes(sc: SubcktInfo) -> list[str]:
    """Natural-sort list of all nodes (ports + internals + V-source currents)."""
    return sorted(list(sc.ports) + sc.internal_nets + [f'I({v})' for v in sc.vsrcs],
                  key=_natural_sort_key)


def _ordered_children(sc: SubcktInfo) -> list[tuple]:
    """Return (label, child_sc, inst_suffix, is_parallel, count) in stable sorted order.

    Instance names are the sole traversal key — circuit type strings are not
    needed.  Instances are grouped by SubcktInfo object identity (same object
    means same type), then groups are sorted by their alphabetically earliest
    instance name.  Within each group instances are sorted by name.
    """
    # inst_name → SubcktInfo; type string is only an indirect lookup key
    inst_to_sc: dict[str, SubcktInfo] = {
        inst['name']: sc.children[inst['subckt']]
        for inst in sc.instances
        if inst['subckt'] in sc.children
    }
    # Group by SubcktInfo identity so all instances of the same type land together
    by_sc_id: dict[int, list[dict]] = defaultdict(list)
    for inst in sc.instances:
        if inst['name'] in inst_to_sc:
            by_sc_id[id(inst_to_sc[inst['name']])].append(inst)
    # Sort groups by the alphabetically earliest instance name in each group
    sorted_groups = sorted(
        by_sc_id.values(),
        key=lambda insts: sorted(i['name'].lower() for i in insts)[0],
    )
    result = []
    for insts in sorted_groups:
        child_sc = inst_to_sc[insts[0]['name']]
        sorted_insts = sorted(insts, key=lambda x: x['name'].lower())
        if _group_parallel_instances and _instances_parallel(insts):
            rep = sorted_insts[0]
            result.append((child_sc.name, child_sc, rep['name'].lower(), True, len(insts)))
        else:
            for inst in sorted_insts:
                result.append((inst['name'], child_sc, inst['name'].lower(), False, 1))
    return result


def _build_key_maps(top_sc: SubcktInfo, root_key: str = 'xdut') -> tuple[dict, dict, dict]:
    """Build bijection between persist keys and (inst_path, node_name) pairs,
    plus a reverse-lookup dict from sorted instance-name tuples to circuit types.

    Persist keys are simply the (inst_path, node_name) pair itself, so restore
    is immune to hierarchy reordering (sibling instances added/removed/reordered,
    or nodes added/removed from a subckt no longer misattribute stale positional
    indices to the wrong node — see git history for the bug this replaced).

    Returns (key_to_path, path_to_key, type_by_instances).
    type_by_instances: {tuple(sorted_inst_names): circuit_type_name}
    """
    key_to_path:       dict[tuple, tuple[str, str]] = {}
    path_to_key:       dict[tuple[str, str], tuple] = {}
    type_by_instances: dict[tuple, str]             = {}

    def _walk(sc: SubcktInfo, inst_path: str):
        for node in _sorted_nodes(sc):
            key = (inst_path, node)
            key_to_path[key] = (inst_path, node)
            path_to_key[(inst_path, node)] = key
        # Accumulate type_by_instances for each distinct type at this level
        by_type: dict[str, list[str]] = {}
        for inst in sc.instances:
            if inst['subckt'] in sc.children:
                by_type.setdefault(inst['subckt'], []).append(inst['name'])
        for type_name, inst_names in by_type.items():
            type_by_instances[tuple(sorted(inst_names))] = type_name
        for _, child_sc, inst_suffix, _, _ in _ordered_children(sc):
            _walk(child_sc, f'{inst_path}.{inst_suffix}')

    _walk(top_sc, root_key)
    return key_to_path, path_to_key, type_by_instances


def _sv2node_states_persist():
    """Write glbls.node_states_persist to lib/node_states_persist.json
    (format: lib/node_states_store.py)."""
    from lib.node_states_store import save_node_states
    save_node_states(getattr(glbls, 'node_states_persist', {}))


def _top_out_ports() -> set[str]:
    """Output ports of the top level (_root_path): the only nodes whose
    default (see _init_states_recursive) is display=True; every node's
    default is save=False (since 2026-12-11; before, save=True)."""
    top_sc = _inst_subckt.get(_root_path)
    return {p for p, d in top_sc.port_dirs.items() if d == 'out'} if top_sc else set()


def _persist_node_states():
    """Store the states that differ from the default (_default_node_state) in
    glbls.node_states_persist[_current_gate] and write the file. A node left
    out has its default when restored, so the file stays small however large
    the hierarchy (TST_CNTRM8: 7.3 million nodes)."""
    if not _current_gate or not _path_to_key:
        return
    out_ports = _top_out_ports()
    gate_dict: dict[tuple, dict] = {}
    for (inst_path, node), key in _path_to_key.items():
        state = _node_states.get(inst_path, {}).get(node)
        if state is None:
            continue
        default_display = inst_path == _root_path and node in out_ports
        if state['save'] or state['display'] != default_display or state.get('nosave'):
            gate_dict[key] = dict(state)
    persist = dict(getattr(glbls, 'node_states_persist', {}))
    persist[_current_gate] = gate_dict
    glbls.node_states_persist = persist
    try:
        _sv2node_states_persist()
    except Exception as exc:
        print(f'[run_sim_ui] node_states_persist save failed: {exc}')


def init_node_states(top: SubcktInfo, root_key: str = 'xdut', kind: str = 'spice') -> dict:
    """Walk hierarchy and initialise save/display states for every node.

    On first run (or when the hierarchy changes), defaults are applied:
      - save    = False for all nodes (saved anyway if displayed, or with Save All Nodes)
      - display = True for top-level output ports only
    The states that differ from these defaults are persisted to
    glbls.node_states_persist (file lib/node_states_persist.json), keyed by
    (inst_path, node).  On later runs they are restored onto the defaults;
    stored keys no longer in the hierarchy are dropped and the file rewritten.

    `root_key` is the instance-path root ('xdut' for Spice, 'vdut' for
    Verilog) and `kind` namespaces the persisted-state dict so a Spice
    subckt and a Verilog module that happen to share a name (e.g. the DUT's
    own top-level name) don't clobber each other's save/display choices.

    Returns {'first_init': bool, 'dropped': int} describing whether this call
    reset any display/save choices, so callers that swap the visible hierarchy
    (e.g. `_on_run_verilog` switching from the Spice to the Verilog domain) can
    surface it to the user instead of leaving it only as a terminal print.
    """
    global _key_to_path, _path_to_key, _type_by_instances, _current_gate, _group_parallel_instances
    global _root_path
    _node_states.clear()
    _inst_subckt.clear()
    _current_gate = f'{top.name}:{kind}'
    _root_path = root_key
    _group_parallel_instances = (kind == 'spice')
    _init_states_recursive(top, inst_path=root_key, is_top=True)
    _key_to_path, _path_to_key, _type_by_instances = _build_key_maps(top, root_key=root_key)

    rfsh_glbls()
    persisted = getattr(glbls, 'node_states_persist', {})
    gate_dict = persisted.get(_current_gate, {})

    # Only states that differ from the default are stored (lib/node_states_store.py),
    # so an empty gate_dict is a gate seen before whose states are all default.
    if _current_gate in persisted:
        # Partial restore: apply saved state for every key still in the new
        # hierarchy.  Nodes added since the last save get their defaults; nodes
        # removed are simply gone.  This keeps display/save choices intact when
        # the schematic changes slightly (e.g. a signal renamed or removed).
        dropped: list[tuple] = []
        for key, state in gate_dict.items():
            if key in _key_to_path:
                inst_path, node = _key_to_path[key]
                if inst_path in _node_states and node in _node_states[inst_path]:
                    _node_states[inst_path][node] = dict(state)
            else:
                dropped.append(key)
        if dropped:
            print(f'[node_states] Dropped {len(dropped)} stale key(s) '
                  f'from {_current_gate}:')
            for key in dropped[:20]:
                print(f'  {key}')
            if len(dropped) > 20:
                print(f'  … and {len(dropped) - 20} more')
        if dropped:
            # Hierarchy changed — re-persist so the stale keys are dropped
            # (new nodes need nothing: a node not stored has its default).
            _persist_node_states()
        return {'first_init': False, 'dropped': len(dropped)}
    else:
        # First run — persist defaults
        _persist_node_states()
        return {'first_init': True, 'dropped': 0}


def _init_states_recursive(sc: SubcktInfo, inst_path: str, is_top: bool):
    states: dict[str, dict[str, bool]] = {}
    out_ports = {p for p, d in sc.port_dirs.items() if d == 'out'}
    for node in list(sc.ports) + sc.internal_nets:
        display = is_top and (node in out_ports)
        states[node] = {'save': False, 'display': display}
    for vsrc in sc.vsrcs:
        states[f'I({vsrc})'] = {'save': False, 'display': False}
    _node_states[inst_path] = states
    _inst_subckt[inst_path] = sc

    for _, child_sc, inst_suffix, _, _ in _ordered_children(sc):
        _init_states_recursive(child_sc, f'{inst_path}.{inst_suffix}', is_top=False)


def get_node_states(inst_path: str) -> dict[str, dict[str, bool]]:
    return _node_states.get(inst_path, {})


def collect_save_nodes() -> dict[str, list[str]]:
    """Return {inst_path: [node, ...]} for every node that is saved (node_is_saved)."""
    return {
        path: [node for node, st in states.items() if node_is_saved(st)]
        for path, states in _node_states.items()
    }


def collect_display_nodes() -> dict[str, list[str]]:
    """Return {inst_path: [node, ...]} for every node with display=True."""
    return {
        path: [node for node, st in states.items() if st['display']]
        for path, states in _node_states.items()
    }


def _instances_parallel(instances: list[dict]) -> bool:
    """True if all instances of a type connect to identical nets (purely parallel)."""
    if len(instances) <= 1:
        return False
    ref = instances[0]['nets']
    return all(inst['nets'] == ref for inst in instances[1:])


def _flat_raw_name(node: str, available: set[str] | None = None) -> str:
    """Lower-case a node/port name for use in a flat top-level v(...) signal.

    xschem's exported '**.subckt <top>' pin-list comment declares bus ports/nets
    with bracket notation (e.g. 'QD_[17]'), but whether the actual flattened
    instantiation line — and therefore the .raw file — keeps that bracket
    notation or uses the bracket-free form ('QD_17') is NOT consistent across
    designs: confirmed directly, TST_ACCUM3.raw uses v(frq0) (stripped) while
    TST_CMPL12.raw uses v(out[0]) (bracketed). When the actual set of .raw
    trace names is known (post-simulation), prefer whichever form is really
    present instead of guessing. Falls back to the historical stripped-bracket
    guess when `available` isn't supplied (e.g. building display state before
    a simulation has run, when there's no .raw file yet to check against) —
    check_raw_coverage() still catches a genuine miss either way.
    Only the true top level (ngspice_path == '') needs this: genuine hierarchical
    internal nodes (v(inst.path.node[i])) keep their brackets in ngspice's own
    dotted naming and must not be stripped.
    """
    if available is not None:
        bracketed = node.lower()
        if f'v({bracketed})' in available:
            return bracketed
    return strip_bus_brackets(node).lower()


def _collect_display_wave_groups(
    top: SubcktInfo, available: set[str] | None = None,
) -> list[dict]:
    """Build ordered signal groups for the waveform viewer.

    Returns [{'label': str, 'waves': [(display_label, raw_trace_name), ...]}, ...]
    for every circuit instance that has at least one display=True node.

    Distinct instances of the same type (different net connections) each get their
    own group labelled by instance name.  Parallel instances (identical connections,
    e.g. M=2 transistor arrays) share one group labelled by circuit type.
    Also populates _label_to_inst_path for the viewer→UI sync callback.

    `available`: lower-cased .raw trace names (from _load_raw_trace_names),
    when known, so flat top-level bus ports resolve to whichever bracket
    convention that specific .raw file actually uses (see _flat_raw_name).
    """
    _label_to_inst_path.clear()
    top_port_to_raw = {p: f'v({_flat_raw_name(p, available)})' for p in top.ports}
    groups: list[dict] = []
    # The **.subckt wrapper is always a comment — no 'xdut.' prefix in raw signal names.
    _collect_groups_recursive(top, top_port_to_raw, groups, 'xdut', top.name, '', available)
    return [g for g in groups if g['waves']]


def _collect_groups_recursive(
    sc: SubcktInfo,
    port_to_raw: dict[str, str],
    groups: list[dict],
    inst_path: str,      # key into _node_states, always 'xdut'-rooted
    group_label: str,    # display label, e.g. 'JKR_4X2' or 'XLTCH0'
    ngspice_path: str,   # actual ngspice signal prefix ('' at flat-file-mode root)
    available: set[str] | None = None,  # lower-cased .raw trace names, if known
):
    display_nodes = [
        node for node, st in _node_states.get(inst_path, {}).items()
        if st.get('display', False)
    ]
    if display_nodes:
        waves = []
        for node in display_nodes:
            if node.startswith('I(') and node.endswith(')'):
                # Branch current through a V-source: I(VNAME) → i(v.path.vname)
                vsrc = node[2:-1].lower()
                if ngspice_path:
                    raw_sig = f'i(v.{ngspice_path}.{vsrc})'
                else:
                    raw_sig = f'i({vsrc})'
            elif node in port_to_raw:
                raw_sig = port_to_raw[node]                          # port → parent net
            elif ngspice_path:
                raw_sig = f'v({ngspice_path}.{node.lower()})'       # internal node (hierarchical)
            else:
                raw_sig = f'v({_flat_raw_name(node, available)})'   # internal node (flat top)
            waves.append((f'{group_label}: {node}', raw_sig))
        groups.append({'label': group_label, 'waves': waves})
        _label_to_inst_path[group_label] = inst_path

    # Walk child instances in canonical sorted order (inst_suffix = representative name)
    inst_by_name = {i['name'].lower(): i for i in sc.instances}
    for child_label, child_sc, inst_suffix, _, _ in _ordered_children(sc):
        inst = inst_by_name.get(inst_suffix)
        if inst is None:
            continue
        child_path = f'{inst_path}.{inst_suffix}'
        child_ngspice = f'{ngspice_path}.{inst_suffix}' if ngspice_path else inst_suffix
        child_p2r: dict[str, str] = {}
        for child_port, parent_net in zip(child_sc.ports, inst['nets']):
            if parent_net in port_to_raw:
                child_p2r[child_port] = port_to_raw[parent_net]
            elif ngspice_path:
                child_p2r[child_port] = f'v({ngspice_path}.{parent_net.lower()})'
            else:
                child_p2r[child_port] = f'v({parent_net.lower()})'
        _collect_groups_recursive(child_sc, child_p2r, groups, child_path, child_label,
                                  child_ngspice, available)


def check_netlist_port_consistency(top: SubcktInfo) -> list[dict]:
    """Check A: every declared top-level port should resolve to a real net.

    xschem's exported '**.subckt <top>' pin-list comment can drift from the
    actual flattened net names used to wire up top-level instances (this is
    the bus-bracket class of bug _flat_raw_name/strip_bus_brackets already
    compensates for). Findings that resolve once brackets are stripped are
    the known, already-handled case and are not reported — only genuinely
    unresolved mismatches are, since those indicate a real problem.
    """
    real_nets = {n.lower() for inst in top.instances for n in inst['nets']}
    real_nets.update(n.lower() for dev in top.devices for n in dev['nets'])
    findings: list[dict] = []
    for port in top.ports:
        if port.lower() in real_nets:
            continue
        if strip_bus_brackets(port).lower() in real_nets:
            continue   # already auto-handled by strip_bus_brackets — not worth flagging
        findings.append({
            'kind':       'netlist_mismatch',
            'reason':     'no_matching_net',
            'severity':   'warning',
            'signal':     port,
            'message':    (f"Pin '{port}' of {top.name} is connected to nothing: no wire "
                            f"or label named '{port}' reaches a device or instance."),
            'suggestion': (f"In {top.name}.sch, label the net that should carry "
                            f"'{port}' with '{port}' (e.g. a driver's input), or "
                            f"remove the pin."),
            'fixable':    False,
        })
    return findings


def _diag_token_from_raw_sig(raw_sig: str) -> str:
    """Turn a raw ngspice signal name ('v(frq33)', 'i(v.path.vname)') into the
    bare token a `save` statement expects ('frq33', 'v.path.vname')."""
    m = re.match(r'^[a-z]+\(([^)]+)\)$', raw_sig, re.IGNORECASE)
    return m.group(1) if m else raw_sig


def _load_raw_trace_names(raw_path: Path) -> set[str] | None:
    """Return the lower-cased trace names in a .raw file, or None on failure."""
    from lib.raw_load import RawRead
    try:
        raw = RawRead(str(raw_path))
    except Exception:
        return None
    return {n.lower() for n in raw.get_trace_names()}


def check_raw_coverage(raw_path: Path, signal_groups: list[dict]) -> list[dict]:
    """Check B: every requested display signal should exist in the .raw file.

    Cause-agnostic catch-all for view_waveforms.py's load_raw_waves(), which
    silently drops any requested trace not found in the .raw (bare
    'except: pass') — this surfaces those misses instead of a blank viewer.
    """
    present = _load_raw_trace_names(raw_path)
    if present is None:
        return []

    findings: list[dict] = []
    for grp in signal_groups:
        for label, raw_sig in grp.get('waves', []):
            if raw_sig.lower() in present:
                continue
            group_label, _, node = label.partition(': ')
            inst_path = _label_to_inst_path.get(group_label)
            save_flag = node_is_saved(_node_states.get(inst_path, {}).get(node, {}))
            findings.append({
                'kind':        'raw_missing',
                'reason':      'not_in_save_list' if save_flag else 'save_disabled',
                'severity':    'warning',
                'signal':      raw_sig,
                'label':       label,
                'inst_path':   inst_path,
                'node':        node,
                'message':     (f'Requested signal {raw_sig} (for display: {label}) '
                                 f'is not present in {raw_path.name}.'),
                'suggestion':  ('Not included in the testbench\'s `save` statement — '
                                 'add it and re-run.' if save_flag else
                                 'Marked save=False and also not found — turn off '
                                 'Display, or enable Save and re-run.'),
                'fixable':     True,
                'fix_actions': ['add_to_save', 'turn_off_display'],
            })
    return findings


def check_saved_nodes(top: SubcktInfo) -> list[dict]:
    """Check C: every (inst_path, node) in _node_states must resolve to a real
    node in the freshly built hierarchy.

    Runs after ``init_node_states`` has rebuilt ``_path_to_key`` from the new
    ``SubcktInfo`` tree.  Any persisted state whose key is no longer present
    indicates a node that was renamed or removed when the schematic changed.
    Display=True stale nodes are warnings (they will cause blank viewer
    traces); Save-only stale nodes are info (visible but not alarming).
    """
    live_keys = set(_path_to_key.keys())
    findings: list[dict] = []
    for inst_path, states in _node_states.items():
        for node, state in states.items():
            if (inst_path, node) in live_keys:
                continue
            ng_prefix = _ngspice_inst_path(inst_path)
            token = f'{ng_prefix}.{node.lower()}' if ng_prefix else node.lower()
            is_display = state.get('display', False)
            findings.append({
                'kind':        'stale_node',
                'reason':      'stale_node',
                'severity':    'warning' if is_display else 'info',
                'signal':      token,
                'inst_path':   inst_path,
                'node':        node,
                'message':     (f"'{inst_path}.{node}' is in the Save/Display list but no "
                                f"longer exists in the netlist (renamed or removed when "
                                f"the schematic changed)."),
                'suggestion':  ("Untick it in the Nodes panel, or tick the node that "
                                "replaced it."),
                'fixable':     False,
                'fix_actions': [],
            })
    return findings


def _read_viewer_wave_order(viewer) -> dict[str, list[str]]:
    """Return {subplot_label: [raw_trace_name, ...]} for each named subplot."""
    order: dict[str, list[str]] = {}
    for _, lbl, sp in viewer._subplot_rows:
        if lbl is not None:
            order[lbl.text()] = [
                getattr(w, 'raw_trace_name', None) or w.label_text
                for w in sp.analog_waves
            ]
    return order


def _natural_sort_key(s: str) -> list:
    """Key for natural (human) sort: letter runs compare alphabetically,
    digit runs compare numerically — so INV9 < INV10 < INV11."""
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r'(\d+)', s)]


# ── Supply-current probing helpers ────────────────────────────────────────────

_SUPPLY_PREFIXES = ('vdd', 'vdda', 'vddh', 'vcc')

# Friendlier display names for probe/supply net names shown in the power table.
_NET_DISPLAY_NAMES = {
    'vprb1': 'IDL_INV',
    'vdd':   'SUPPLY',
}


def _net_display(net: str) -> str:
    """Return the power-table signal label for a probed net, e.g. 'I(VDD)' -> 'SUPPLY'."""
    friendly = _NET_DISPLAY_NAMES.get(net.lower())
    return friendly if friendly else f'I({net})'


def _spice_safe(name: str) -> str:
    """Return a SPICE-safe identifier by collapsing non-alphanumeric chars to _."""
    safe = re.sub(r'[^A-Za-z0-9]', '_', name)
    return re.sub(r'_+', '_', safe).strip('_')


def _ngspice_inst_path(inst_path: str) -> str:
    """Return the ngspice hierarchy path for inst_path (always 'xdut'-rooted).

    The top **.subckt wrapper is always a comment, so 'xdut' is never a real
    ngspice instance.  Strip it to get the actual hierarchy path.
    """
    if inst_path == 'xdut':
        return ''
    return inst_path[len('xdut.'):]   # e.g. 'xinv_idl[0]' or 'xflipflop.xlatch0'


def detect_supply_ports(sc: SubcktInfo, inst_nets: list[str]) -> list[tuple[str, str]]:
    """Return [(port_name, connected_net)] for ports whose connected net is a supply.

    Supply nets are identified by case-insensitive prefix match against _SUPPLY_PREFIXES.
    inst_nets are the actual net names this instance connects to in its parent.
    For the DUT itself (xdut) pass sc.ports as inst_nets.
    """
    result = []
    for port, net in zip(sc.ports, inst_nets):
        if any(net.lower().startswith(pfx) for pfx in _SUPPLY_PREFIXES):
            result.append((port, net))
    return result


def _rename_tokens_in_line(line: str, token_map: dict[str, str]) -> str:
    """Replace net-name tokens in a SPICE X-instance line using token_map.

    Leaves the first token (instance name) and the last non-param token
    (subcircuit name) unchanged; remaps all net tokens in between.
    """
    nl = '\n' if line.endswith('\n') else ''
    tokens = line.rstrip('\n').split()
    if len(tokens) < 3:
        return line
    # Locate subckt name: rightmost token with no '='
    subckt_idx = len(tokens) - 1
    for i in range(len(tokens) - 1, 0, -1):
        if '=' not in tokens[i]:
            subckt_idx = i
            break
    result = [tokens[0]]  # instance name — unchanged
    for i, tok in enumerate(tokens[1:], start=1):
        if i == subckt_idx or '=' in tok:
            result.append(tok)
        else:
            result.append(token_map.get(tok, tok))
    return ' '.join(result) + nl


def _ng_error_context(tb_text: str, proj_dir: Path, err_text: str) -> str | None:
    """Find the failing line from a ngspice 'new internal line no. N' error.

    ngspice's 'new internal' numbering counts non-blank, non-comment lines with
    continuation lines joined, after inlining .inc circuit files but ignoring model
    .include directives.  Returns a short context string, or None if not locatable.
    """
    nos = [int(m) for m in re.findall(r'new internal line no\.\s*(\d+)', err_text)]
    if not nos:
        return None
    target = nos[0]

    _inc_re = re.compile(r'^\s*\.inc(?:lude)?\s+["\']?(\S+?)["\']?\s*$', re.IGNORECASE)

    # Expand .inc circuit files inline; skip .include model files (.mdl)
    flat: list[str] = []

    def _expand(text: str, base: Path, depth: int = 0) -> None:
        if depth > 8:
            return
        for line in text.splitlines():
            m = _inc_re.match(line)
            if m:
                raw = local_text(m.group(1)).replace('~', str(Path.home()))
                p = Path(raw) if Path(raw).is_absolute() else base / raw
                if p.suffix.lower() == '.mdl':
                    pass  # model files not counted in 'new internal' numbering
                else:
                    try:
                        _expand(p.read_text(), p.parent, depth + 1)
                    except OSError:
                        flat.append(line)
            else:
                flat.append(line)

    _expand(tb_text, proj_dir)

    # Build internal lines: strip blank/comment lines, join continuations
    internal: list[str] = []
    pending: str | None = None
    for line in flat:
        s = line.strip()
        if not s or s[0] == '*':
            continue
        if s[0] == '+' and pending is not None:
            pending += ' ' + s[1:].strip()
        else:
            if pending is not None:
                internal.append(pending)
            pending = s
    if pending is not None:
        internal.append(pending)

    if not (1 <= target <= len(internal)):
        return None

    lo = max(0, target - 3)
    hi = min(len(internal), target + 2)
    lines = [
        f'{"→" if i + lo + 1 == target else " "} [{i + lo + 1}] {internal[i + lo]}'
        for i in range(hi - lo)
    ]
    return 'Failing line (ngspice internal #{}):\n{}'.format(target, '\n'.join(lines))


def _inject_tb_probes(tb_text: str, specs: list[tuple[str, str, str]]) -> str:
    """Inject supply-current probe V-sources into testbench text for the DUT (xdut).

    specs: [(port_name, original_net, vsrc_name), ...]
    Inserts VCP lines above the XDUT instance line and renames its supply net tokens.
    Adds .options savecurrents before the .control block.

    VCP n+ is on the DUT-side → positive i(vcp) for supply current drawn by the DUT.
    """
    net_map  = {net: f'{net}_XDUT_' for _, net, _ in specs}
    vcp_lines = [
        f'{vsrc}  {net}_XDUT_  {net}  0\n'
        for _, net, vsrc in specs
    ]
    _xdut_re     = re.compile(r'^\s*XDUT\s', re.IGNORECASE)
    _ctrl_re     = re.compile(r'^\s*\.control\b', re.IGNORECASE)
    _savecurr_re = re.compile(r'\.options\s+savecurrents\b', re.IGNORECASE)
    has_savecurr = bool(_savecurr_re.search(tb_text))

    out: list[str] = []
    for line in tb_text.splitlines(keepends=True):
        if _xdut_re.match(line):
            out.extend(vcp_lines)
            out.append(_rename_tokens_in_line(line, net_map))
        elif not has_savecurr and _ctrl_re.match(line):
            out.append('.options savecurrents\n')
            has_savecurr = True
            out.append(line)
        else:
            out.append(line)
    return ''.join(out)


def _inject_netlist_probes(
    netlist_text: str,
    probed: dict[str, list[tuple[str, str, str, str]]],
) -> str:
    """Inject supply-current probe V-sources into a netlist for nested instances.

    probed: {parent_subckt_name: [(inst_name, port_name, orig_net, vsrc_name), ...]}

    For each parent subckt block, renames supply net tokens on the instance lines and
    inserts VCP source lines immediately above each modified instance line.
    Multiple ports sharing the same supply net get one VCP (the net is renamed once).
    """
    if not probed:
        return netlist_text

    # Normalise lookup to lower-case keys; deduplicate by orig_net within each inst
    lookup: dict[str, dict[str, list[tuple[str, str]]]] = {}
    for parent_name, entries in probed.items():
        d: dict[str, list[tuple[str, str]]] = {}
        for inst_name, _port, orig_net, vsrc_name in entries:
            key = inst_name.lower()
            # Keep only first vsrc_name per orig_net per instance
            existing_nets = {enet for enet, _ in d.get(key, [])}
            if orig_net not in existing_nets:
                d.setdefault(key, []).append((orig_net, vsrc_name))
        lookup[parent_name.lower()] = d

    lines = _join_continuations(netlist_text.splitlines(keepends=True))
    out: list[str] = []
    current_subckt: str | None = None

    for line in lines:
        m_sub = _SUBCKT_RE.match(line)
        if m_sub:
            current_subckt = m_sub.group(1).lower()
            out.append(line)
            continue
        if _ENDS_RE.match(line):
            current_subckt = None
            out.append(line)
            continue

        # Match instances either inside a .subckt block or at the flat level
        # ('__flat__' sentinel is used by _build_probe_specs for flat-file-mode top level).
        if current_subckt is not None and current_subckt in lookup:
            active_key: str | None = current_subckt
        elif current_subckt is None and '__flat__' in lookup:
            active_key = '__flat__'
        else:
            active_key = None

        if active_key is not None:
            m_x = _XINST_RE.match(line)
            if m_x:
                inst_key = m_x.group(1).lower()
                net_entries = lookup[active_key].get(inst_key)
                if net_entries:
                    safe = _spice_safe(inst_key.upper())
                    net_map = {orig: f'{orig}_{safe}_' for orig, _ in net_entries}
                    for orig_net, vsrc_name in net_entries:
                        intermed = f'{orig_net}_{safe}_'
                        out.append(f'{vsrc_name}  {intermed}  {orig_net}  0\n')
                    out.append(_rename_tokens_in_line(line, net_map))
                    continue
        out.append(line)
    return ''.join(out)


def _build_probe_specs() -> dict[str, list[tuple[str, str, str, str]]]:
    """Build the probed dict for _inject_netlist_probes from _supply_probing.

    Excludes 'xdut' (handled separately by _inject_tb_probes).
    Returns {parent_subckt_name: [(inst_name, port_name, orig_net, vsrc_name), ...]}
    """
    result: dict[str, list] = {}
    for inst_path, specs in _supply_probing.items():
        if inst_path == 'xdut' or '.' not in inst_path:
            continue
        parent_path = inst_path.rsplit('.', 1)[0]
        inst_name   = inst_path.rsplit('.', 1)[1]
        parent_sc   = _inst_subckt.get(parent_path)
        if parent_sc is None:
            continue
        # The top-level **.subckt wrapper is always a comment (never a real .subckt),
        # so _inject_netlist_probes must inject at the file's flat (top) level.
        if parent_path == 'xdut':
            parent_name = '__flat__'
        else:
            parent_name = parent_sc.name
        for port_name, orig_net, vsrc_name in specs:
            result.setdefault(parent_name, []).append(
                (inst_name, port_name, orig_net, vsrc_name)
            )
    return result


def _supply_wave_group(flat_file_mode: bool) -> dict | None:
    """Build the 'Supply Current' waveform group from active _supply_probing.

    VCP sources added for DUT-level probes live in the testbench flat level.
    VCP sources for nested instances live inside the parent's .subckt block.
    ngspice signal paths differ accordingly.
    Returns None when no probing is active.
    """
    if not _supply_probing:
        return None
    waves: list[tuple[str, str]] = []
    for inst_path, specs in _supply_probing.items():
        inst_tag = _spice_safe(inst_path.rsplit('.', 1)[-1].upper())

        # Strip the leading 'xdut.' — there is no XDUT instance in ngspice.
        # VCP for direct DUT children is at testbench top level (no prefix).
        # VCP for deeper instances lives inside their parent subckt.
        path_no_xdut = inst_path.removeprefix('xdut.')
        ngspice_prefix = path_no_xdut.rsplit('.', 1)[0] if '.' in path_no_xdut else ''

        for _port, orig_net, vsrc_name in specs:
            display_label = f'{inst_tag}: {_net_display(orig_net)}'
            vsrc_lo = vsrc_name.lower()
            if ngspice_prefix:
                raw_sig = f'i(v.{ngspice_prefix}.{vsrc_lo})'
            else:
                raw_sig = f'i({vsrc_lo})'
            waves.append((display_label, raw_sig))

    # Behavioural subcircuits: signal paths were pre-computed at probe-add time.
    for _inst_path, sigs in _behavioral_probing.items():
        waves.extend(sigs)

    return {'label': 'Supply Current', 'waves': waves} if waves else None


def _supply_meas_signals() -> list[tuple[str, str]]:
    """Return (display_label, raw_ngspice_signal) for all active probes."""
    signals: list[tuple[str, str]] = []
    for inst_path, specs in _supply_probing.items():
        inst_tag = _spice_safe(inst_path.rsplit('.', 1)[-1].upper())
        path_no_xdut = inst_path.removeprefix('xdut.')
        ngspice_prefix = path_no_xdut.rsplit('.', 1)[0] if '.' in path_no_xdut else ''
        for _port, orig_net, vsrc_name in specs:
            label   = f'{inst_tag}: {_net_display(orig_net)}'
            vsrc_lo = vsrc_name.lower()
            raw_sig = f'i(v.{ngspice_prefix}.{vsrc_lo})' if ngspice_prefix else f'i({vsrc_lo})'
            signals.append((label, raw_sig))
    for inst_path, sigs in _behavioral_probing.items():
        for label, raw_sig in sigs:
            signals.append((label, raw_sig))
    return signals


def _apply_wave_order(
    signal_groups: list[dict],
    wave_order: dict[str, list[str]],
) -> list[dict]:
    """Return signal_groups with waves in natural sort order.

    wave_order is accepted for API compatibility but not used for within-group
    ordering: since signals cannot be manually reordered within a subplot, any
    saved order is always auto-generated and may reflect a stale sort. Natural
    sort is always applied so IDL9 < IDL10 regardless of what was saved.
    """
    result = []
    for grp in signal_groups:
        ordered = sorted(grp.get('waves', []), key=lambda x: _natural_sort_key(x[0]))
        result.append({'label': grp.get('label', ''), 'waves': ordered})
    return result


# ══════════════════════════════════════════════════════════════════════════════
# Group 4c — Post-simulation result display
# ══════════════════════════════════════════════════════════════════════════════

def _parse_op_raw(raw_file: Path) -> dict[str, float]:
    """Parse a binary ngspice .raw file from .op analysis (pure Python, no numpy).

    Returns {signal_name: value}, e.g. {'v(out)': 0.799963}.
    ngspice writes little-endian doubles, one per saved variable, for op analysis.
    """
    import struct
    with open(raw_file, 'rb') as f:
        data = f.read()
    sep = b'Binary:\n'
    idx = data.find(sep)
    if idx == -1:
        return {}
    header  = data[:idx].decode('ascii', errors='replace')
    payload = data[idx + len(sep):]
    variables: list[str] = []
    in_vars = False
    for line in header.splitlines():
        ls = line.strip()
        if ls.lower() == 'variables:':
            in_vars = True
        elif in_vars and ls:
            parts = ls.split()
            if len(parts) >= 2:
                variables.append(parts[1])
    n = len(variables)
    if n == 0 or len(payload) < n * 8:
        return {}
    values = struct.unpack(f'<{n}d', payload[:n * 8])
    return dict(zip(variables, values))


def read_op_results(raw_file: Path, top: SubcktInfo, set_vals: dict) -> dict:
    """Parse op results for all display nodes across the full hierarchy.

    Returns {label: {node: voltage}} for every instance that has at least
    one display node checked.
    """
    raw_vals  = _parse_op_raw(raw_file)
    raw_lower = {k.lower(): v for k, v in raw_vals.items()}

    # Port voltages for the top DUT are at testbench level (no prefix)
    top_port_v: dict[str, float | None] = {}
    for node in top.ports:
        top_port_v[node.upper()] = raw_lower.get(f'v({_flat_raw_name(node)})')

    # The **.subckt wrapper is always a comment — no 'xdut.' prefix.
    results: dict[str, dict] = {}
    _collect_op_recursive(top, 'xdut', top_port_v, raw_lower, results, '')
    return results


def _collect_op_recursive(sc: SubcktInfo, inst_path: str,
                           port_v: dict[str, float | None],
                           raw_lower: dict[str, float],
                           results: dict,
                           ngspice_path: str) -> None:
    """Walk hierarchy, collecting display-node voltages resolved to raw net values.

    inst_path   — key into _node_states (always 'xdut'-rooted)
    ngspice_path — actual ngspice signal prefix ('' at flat-file-mode root)
    """
    states        = _node_states.get(inst_path, {})
    display_nodes = [n for n, st in states.items() if st.get('display', False)]

    if display_nodes:
        circ = {}
        for node in display_nodes:
            if node in sc.ports:
                val = port_v.get(node.upper())
            elif ngspice_path:
                val = raw_lower.get(f'v({ngspice_path}.{node.lower()})')
            else:
                val = raw_lower.get(f'v({_flat_raw_name(node)})')
            if val is not None:
                circ[node] = val
        if circ:
            result_key = ngspice_path if ngspice_path else sc.name
            results[result_key] = circ

    by_type: dict[str, list[dict]] = {}
    for inst in sc.instances:
        by_type.setdefault(inst['subckt'], []).append(inst)
    for child_type, insts in by_type.items():
        child_sc = sc.children.get(child_type)
        if child_sc is None:
            continue
        reps = insts[:1] if _instances_parallel(insts) else insts
        for inst in reps:
            inst_suffix   = inst['name'].lower()
            child_path    = f'{inst_path}.{inst_suffix}'
            child_ngspice = f'{ngspice_path}.{inst_suffix}' if ngspice_path else inst_suffix
            child_port_v: dict[str, float | None] = {}
            for port, parent_net in zip(child_sc.ports, inst['nets']):
                if parent_net.upper() in port_v:
                    child_port_v[port.upper()] = port_v[parent_net.upper()]
                elif ngspice_path:
                    child_port_v[port.upper()] = raw_lower.get(
                        f'v({ngspice_path}.{parent_net.lower()})')
                else:
                    child_port_v[port.upper()] = raw_lower.get(f'v({parent_net.lower()})')
            _collect_op_recursive(child_sc, child_path, child_port_v, raw_lower,
                                  results, child_ngspice)


def write_op_yaml(path: Path, results: dict, numdgt: int = 6) -> None:
    lines = []
    for circuit, nodes in results.items():
        lines.append(f'{circuit}:')
        for node, val in nodes.items():
            lines.append(f'    {node}: {val:.{numdgt - 1}e}')
    wrt_file(str(path), '\n'.join(lines))


def open_in_editor(path: Path | list[Path]) -> None:
    """Open one or more files in the configured editor.

    When given a list, all paths are passed to a single editor invocation
    (one process, one batch of tabs) rather than one subprocess per file —
    geany's single-instance IPC races when multiple `geany <file>` calls are
    fired back-to-back, making tab focus nondeterministic. Passed as a list,
    geany opens them together and reliably focuses the *last* path given, so
    callers should put the file they want front-and-center last.
    """
    import os
    editor = os.environ.get('EDITOR', 'geany')
    paths = path if isinstance(path, list) else [path]
    subprocess.Popen([editor, *(str(p) for p in paths)])


# ══════════════════════════════════════════════════════════════════════════════
# Group 5 — PySide6 UI
# ══════════════════════════════════════════════════════════════════════════════

def _require_pyside6():
    try:
        from PySide6.QtWidgets import QApplication
        return True
    except ImportError:
        print('[run_sim_ui] PySide6 is required but not found.')
        return False


def _per_from_params(params: dict) -> float | None:
    """Return the clock period in seconds, or None if it cannot be determined.

    Tries 1/FCLK first, then a directly numeric PER param.
    Returns None when neither is found so callers can warn the user.
    """
    fclk_key = next((k for k in params if k.upper() == 'FCLK'), None)
    if fclk_key:
        try:
            return 1.0 / float(params[fclk_key])
        except (ValueError, ZeroDivisionError):
            pass
    per_key = next((k for k in params if k.upper() == 'PER'), None)
    if per_key:
        try:
            return float(params[per_key])
        except (ValueError, TypeError):
            pass
    return None


_PWR_UNIT_FACTORS_S = {'ps': 1e-12, 'ns': 1e-9, 'µs': 1e-6}


def _spec_to_periods(spec: tuple[float, str], T: float) -> float:
    """Convert a (value, unit) timing spec -- unit is 'PER' or an absolute
    time unit ('ps'/'ns'/'µs') -- into a period count, given the clock
    period T in seconds. Shared conversion used for both the 'Start after'
    and duration/'N periods' fields wherever either may be given in
    absolute time instead of periods (Measure -> Power, Activity Rprt)."""
    val, unit = spec
    if unit == 'PER':
        return float(val)
    factor = _PWR_UNIT_FACTORS_S.get(unit, 1e-12)
    return (float(val) * factor) / T if T else 0.0


def _vdd_token(params: dict) -> str:
    """Resolve the circuit's VDD param into a PWL/SPICE-ready value token:
    a bare numeric literal passed through as-is, or a symbolic name/expression
    quoted so SPICE evaluates it (e.g. "'VDD'")."""
    vdd_raw = str(params.get('VDD', '0.8'))
    if vdd_raw.startswith("'"):
        return vdd_raw
    try:
        float(vdd_raw)
        return vdd_raw
    except ValueError:
        return f"'{vdd_raw}'"


_TERM_EDITORS = {'nano', 'vim', 'vi', 'nvim', 'neovim', 'emacs', 'micro', 'pico', 'joe'}


def _open_in_editor(path: Path) -> None:
    """Open path in $EDITOR; terminal editors get a terminal window. Same
    logic as gen_verilog_tb.py's on_review_specs()."""
    editor = os.environ.get('EDITOR', 'nano')
    if Path(editor).name in _TERM_EDITORS:
        for term, flag in [('x-terminal-emulator', '-e'), ('gnome-terminal', '--'),
                           ('konsole', '-e'), ('xfce4-terminal', '-e'), ('xterm', '-e')]:
            try:
                subprocess.Popen([term, flag, editor, str(path)])
                return
            except FileNotFoundError:
                continue
    subprocess.Popen([editor, str(path)])


# Every timed status-bar message stays this much longer than its call asks
# for, so it can be read and copied before it disappears. A newer message
# still replaces it at once; timeout 0 (stay until replaced) is unchanged.
_STATUS_EXTRA_MS = 10_000


def _make_status_bar():
    """QStatusBar whose showMessage() adds _STATUS_EXTRA_MS to timed messages."""
    from PySide6.QtWidgets import QStatusBar

    class _LongerStatusBar(QStatusBar):
        def showMessage(self, text, timeout=0):
            super().showMessage(text, timeout + _STATUS_EXTRA_MS if timeout > 0 else 0)

    return _LongerStatusBar()


def _children_cpu() -> float:
    """User + system CPU seconds of every child process reaped so far
    (includes their own reaped children, e.g. makeTB.py's iverilog/vvp).
    Take the difference across one run to get that run's CPU time."""
    ru = resource.getrusage(resource.RUSAGE_CHILDREN)
    return ru.ru_utime + ru.ru_stime


# ══════════════════════════════════════════════════════════════════════════════
# Group 5b — Hierarchy utilities
# ══════════════════════════════════════════════════════════════════════════════

def _count_instances(top: SubcktInfo) -> dict[str, int]:
    """Return total instance count per subcircuit type across the whole design."""
    counts: dict[str, int] = {}
    _walk_count(top, counts)
    return counts


def _walk_count(sc: SubcktInfo, counts: dict[str, int]):
    for inst in sc.instances:
        counts[inst['subckt']] = counts.get(inst['subckt'], 0) + 1
    for child in sc.children.values():
        _walk_count(child, counts)


def _find_subckt(top: SubcktInfo, name: str) -> SubcktInfo | None:
    if top.name == name:
        return top
    for child in top.children.values():
        result = _find_subckt(child, name)
        if result:
            return result
    return None
