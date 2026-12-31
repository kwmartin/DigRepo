"""The digital (Verilog) flow: Verilog netlists, the ast_modules/pinOrder.yml check and its repair, the
Verilog hierarchy from .mod files, the verilogParse pipeline, iVerilog/Swift specs, VCD changes and transition
counting. Never used for an analog bench (lib/sim_kind.py). Moved verbatim from run_sim_ui.py (stage 2 of
~/.claude/plans/analog-digital-sim-split.md).
"""

import sys
import os
import re
import shutil
import subprocess
import yaml
from datetime import datetime
from pathlib import Path
from lib.folders import NGSPICE_DIR, home_dir, local, local_text
from collections import defaultdict, Counter
from typing import Any
import lib.glbls as glbls
from lib.glbls import rd_file, rd_yml, wrt_yml, sv2glbls
from lib.spice_netlist import SubcktInfo
from lib.sim_common import (
    _XSCHEMRC,
)

_SCRIPT_DIR   = Path(__file__).resolve().parent.parent    # SimLib/ (this file is in SimLib/lib/)
_VENV_PYTHON = str(local('/home/Dropbox/programming/Python/lib/venv312/bin/python3'))

def gen_verilog_netlist(sch_file: Path, out_dir: Path) -> Path | None:
    """Run xschem -b -x -q -n (netlist_type=verilog) to produce a Verilog netlist.

    Returns the generated .v file path, or None on failure.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        'xschem',
        '--rcfile', str(_XSCHEMRC),
        '--tcl', f'set netlist_type verilog; set netlist_dir {out_dir}',
        '-b', '-x', '-q', '-n',
        str(sch_file),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    candidate = out_dir / (sch_file.stem + '.v')
    if candidate.exists():
        return candidate
    if result.returncode not in (0, 10):
        print(f'[run_sim_ui] xschem exited {result.returncode}')
        print(result.stderr[:600])
    return None


_PIN_ORDER_PATH = local('/home/martin/.xschem/ast_modules/pinOrder.yml')


def _expand_pinorder_entry(base_name: str, bus_range: list) -> list[str]:
    """Expand an ast_modules/pinOrder.yml entry's name to per-bit port names.

    bus_range is that entry's 4th field: [] for a scalar pin, or a bus
    range for a bus, e.g. ['COS', [['11', '0']]] -> ['COS[11]', ...,
    'COS[0]']. Matches the bracket style SPICE .subckt headers use for
    expanded buses.

    Two shapes are observed in practice: nested list-of-one-pair with
    string values, [['11', '0']] (schematic-derived entries), and a flat
    two-element list with int values, [11, 0] (entries auto-generated from
    Verilog port order when no prior pinOrder.yml entry exists).
    """
    if not bus_range:
        return [base_name]
    pair = bus_range[0] if isinstance(bus_range[0], (list, tuple)) else bus_range
    hi, lo = (int(v) for v in pair)
    step = -1 if hi >= lo else 1
    return [f'{base_name}[{i}]' for i in range(hi, lo + step, step)]


def validate_hierarchy_pin_orders(subckts: dict[str, SubcktInfo]) -> list[str]:
    """Check every subcircuit's SPICE .subckt header ports against the
    ast_modules/pinOrder.yml entry.  Returns a list of mismatch descriptions
    (empty if all match or pinOrder entry is absent).

    This catches stale pinOrder entries in subcircuits that were not re-parsed
    by parse_ast in this run (e.g. a subcircuit whose schematic was edited but
    whose Verilog wasn't re-characterized yet).
    """
    if not _PIN_ORDER_PATH.exists():
        return []
    pin_orders = rd_yml(str(_PIN_ORDER_PATH)) or {}
    errors: list[str] = []
    for name, info in sorted(subckts.items()):
        pins = pin_orders.get(name)
        if pins is None:
            continue
        pin_names = set()
        for pin in pins:
            bus_range = pin[3] if len(pin) > 3 else []
            for part in pin[0].split(','):
                part = part.strip()
                if part:
                    for expanded in _expand_pinorder_entry(part, bus_range):
                        pin_names.add(expanded.upper())
        ports = joined_ports_as_verilog([p.upper() for p in info.ports], pin_names)
        spice_ports = spice_ports_as_verilog(set(ports), pin_names)
        if pin_names != spice_ports:
            errors.append(_pin_mismatch_line(name, pin_names, spice_ports))
    return errors


def joined_ports_as_verilog(ports: list[str], pin_names: set[str]) -> list[str]:
    """SPICE ports (in their order) with those of a pin that joins several buses named as in Verilog.

    ROM_DCDR20B has one pin O255_[19:0],O254_[19:0],...,O0_[19:0]. SPICE lists its bits O255_[19] ... O0_[0];
    verilogParse's fix_joined_ports (lib/verilog_fixups.py) makes one bus of them, O255_JOIN[5119:0], in the
    same order. So the bits from O255_[...] on, as many as the bus is wide, are O255_JOIN[5119] ... [0]. They
    are left alone if there are too few, or if one of them is a pin of its own in pin_names: the difference
    is then reported.
    """
    widths = Counter(n[:n.index('[')] for n in pin_names if '[' in n)
    out = list(ports)
    for join, width in widths.items():
        first = join.removesuffix('JOIN')
        if first == join or any(p.startswith(f'{join}[') for p in ports):
            continue
        start = next((i for i, p in enumerate(ports) if p.startswith(f'{first}[')), None)
        if start is None or start + width > len(ports) or pin_names & set(ports[start:start + width]):
            continue
        out[start:start + width] = [f'{join}[{i}]' for i in range(width - 1, -1, -1)]
    return out


_SPICE_2D_RE = re.compile(r'^(.+?)\[(\d+)\]\[(\d+)\]$')


def spice_ports_as_verilog(spice_ports: set[str], pin_names: set[str]) -> set[str]:
    """SPICE port names in the form the Verilog flow gives the same bits (designer, 2026-11-18).

    SPICE keeps 2-D bus bits as B[i][j]. In Verilog a bus drawn index first (pins D[15][23:0] ...
    D[0][23:0]) is renamed by the local xschem patch to D15_[23:0] ..., and a bus drawn range first
    (one pin C[15:0][23:0]) is a packed port that parse_verilog flattens to C[383:0], C[i][j] being
    C[(i - lo1) * width2 + (j - lo2)]. Which of the two happened to a bus is read from pin_names
    (the pinOrder.yml names): any name B<i>_[...] means index first. 1-D and scalar names are kept.
    """
    groups: dict[str, list[tuple[int, int]]] = {}
    out = set()
    for name in spice_ports:
        m = _SPICE_2D_RE.match(name)
        if m:
            groups.setdefault(m.group(1), []).append((int(m.group(2)), int(m.group(3))))
        else:
            out.add(name)
    for base, bits in groups.items():
        rows = {i for i, _ in bits}
        if any(n.startswith(f'{base}{i}_[') for i in rows for n in pin_names):
            out.update(f'{base}{i}_[{j}]' for i, j in bits)          # index first: D15_[23]
        else:
            lo1 = min(rows)
            lo2 = min(j for _, j in bits)
            width2 = max(j for _, j in bits) - lo2 + 1
            out.update(f'{base}[{(i - lo1) * width2 + (j - lo2)}]' for i, j in bits)  # packed: C[383]
    return out


def _pin_mismatch_line(name: str, pin_names: set[str], spice_ports: set[str], show: int = 4) -> str:
    """One short line per mismatched cell: counts and a few differing names.

    Shown in a dialog, so it must stay short (designer, 2026-11-18: listing every pin of five
    2-D-bus cells made the 'Pin Order Mismatch' dialog 11 415 pixels tall, its OK button off the
    screen)."""
    only_po = sorted(pin_names - spice_ports)
    only_sp = sorted(spice_ports - pin_names)

    def few(names):
        return ', '.join(names[:show]) + (f' … (+{len(names) - show})' if len(names) > show else '')
    parts = [f'{name}: {len(pin_names)} pinOrder pins, {len(spice_ports)} SPICE ports']
    if only_po:
        parts.append(f'only in pinOrder: {few(only_po)}')
    if only_sp:
        parts.append(f'only in SPICE: {few(only_sp)}')
    return '; '.join(parts)


# ══════════════════════════════════════════════════════════════════════════════
# Group 3b — Verilog hierarchy (from verilogParse's mod_modules/*.mod)
# ══════════════════════════════════════════════════════════════════════════════

_MOD_MODULES_DIR = local('/home/martin/.xschem/mod_modules')

_MOD_DIR_MAP = {'Input:': 'in', 'Output:': 'out', 'Inout:': 'inout'}

# Behavioral-block kinds in verilogParse .mod files that represent an instance
# of another module.  'instance' is the explicit kind; 'async'/'sync' blocks
# are always-block wrappers around module instantiations; 'subcirc'/'subcircq'
# are subcircuit instantiations from mixed-mode netlists.
_MOD_INST_KINDS = {'instance', 'async', 'sync', 'subcirc', 'subcircq'}

# Canonical per-module Verilog sources produced by splitting the aggregate
# standard-cell library (diglib28_vl.v).  Used as a fallback source of internal
# nets when the .mod cache is stale or missing declarations.
_VERILOG_LIB_DIR = local('/home/martin/.xschem/verilogParse/ver_lib')

# Match "reg/wire/logic [<range>] id1, id2, id3;" declarations. Anchored to
# the start of the (stripped) line so it only matches standalone internal
# declarations (this generator's style always emits those as "wire NAME ;"
# starting the line) and never an ANSI port-list line (which always starts
# with input/output/inout) -- otherwise, since a Verilog port-list header
# has no semicolons between individual ports, an unanchored match can span
# the entire header as one "declaration" and mis-extract names from it.
_VERILOG_DECL_RE = re.compile(
    r'^\s*(?:reg|wire|logic)\b'
    r'(?:\s+signed)?'
    r'(?:\s*\[[^\]]+\])?'
    r'\s*([^;]+);',
    re.IGNORECASE | re.MULTILINE,
)


def _flatten_mod_decls(decls) -> list[dict]:
    """mod['decls'] is a list of decl-groups, each itself a list of decl_items
    (one Verilog `Decl:` block can hold more than one declaration) — flatten."""
    flat: list[dict] = []
    for grp in decls or []:
        if isinstance(grp, list):
            flat.extend(d for d in grp if isinstance(d, dict))
        elif isinstance(grp, dict):
            flat.append(grp)
    return flat


def _verilog_declared_nets(verilog_file: Path) -> set[str]:
    """Return all identifiers declared by reg/wire/logic statements in a Verilog file."""
    nets: set[str] = set()
    try:
        text = rd_file(str(verilog_file))
    except Exception:
        return nets
    # Remove // line comments; block comments are uncommon in these netlists.
    text = re.sub(r'//.*$', '', text, flags=re.MULTILINE)
    for m in _VERILOG_DECL_RE.finditer(text):
        decl = m.group(1)
        for token in decl.split(','):
            token = token.strip()
            if not token:
                continue
            # Drop optional bus-width suffix (e.g. foo[3:0]).
            token = re.sub(r'\s*\[[^\]]+\]\s*$', '', token)
            if token and re.match(r'^[A-Za-z_]\w*$', token):
                nets.add(token)
    return nets


def _verilog_internal_nets(name: str, ports: set[str]) -> list[str]:
    """Return internal nets declared in the canonical Verilog source for *name*."""
    candidate = _VERILOG_LIB_DIR / f'{name}.v'
    if not candidate.exists():
        return []
    declared = _verilog_declared_nets(candidate)
    return sorted(declared - ports)


def _load_mod_dict(name: str, cache: dict[str, dict | None]) -> dict | None:
    if name not in cache:
        path = _MOD_MODULES_DIR / f'{name}.mod'
        cache[name] = rd_yml(str(path)) if path.exists() else None
    return cache[name]


def _mod_width(w) -> tuple[int, int] | None:
    """(hi, lo) of a .mod 'width' entry: a port's [{kind: int, value: 23}, {kind: int, value: 0}]
    or a declaration's {kind: width, width: [...]}; None for a scalar or a non-number range."""
    if isinstance(w, dict):
        w = w.get('width')
    if not isinstance(w, list) or len(w) != 2:
        return None
    if not all(isinstance(x, dict) and x.get('kind') == 'int' for x in w):
        return None
    try:
        return int(w[0]['value']), int(w[1]['value'])
    except (KeyError, TypeError, ValueError):
        return None


def _mod_to_subckt(name: str, cache: dict[str, dict | None],
                    visited: set[str]) -> SubcktInfo | None:
    mod = _load_mod_dict(name, cache)
    if mod is None or name in visited:
        return None
    visited = visited | {name}

    ports: list[str] = []
    port_dirs: dict[str, str] = {}
    for p in mod.get('io_ports') or []:
        pname = p.get('name') if isinstance(p, dict) else None
        if not pname:
            continue
        ports.append(pname)
        port_dirs[pname] = _MOD_DIR_MAP.get(p.get('direct'), 'inout')

    # Exclude names already in `ports`: old-style (non-ANSI) Verilog modules
    # commonly redeclare a port's net type right after its input/output
    # statement (e.g. `output QP, QN; wire QP, QN;`, seen in DG_TDER_6X2) --
    # that redeclaration is a legitimate, redundant style, not a second,
    # separate internal node, but parse_ast.py's decls list has no way to
    # tell the two apart, so it must be filtered out here.
    port_set = set(ports)
    internal_nets = [
        d['name'] for d in _flatten_mod_decls(mod.get('decls'))
        if d.get('kind') in ('Wire', 'Reg') and d.get('name')
        and d['name'] not in port_set
    ]

    # The .mod cache can lag behind edits to the aggregate standard-cell library
    # (e.g. newly added reg declarations are not reflected).  Use the canonical
    # per-module Verilog source as a fallback/additional source of internal nets.
    internal_nets = list(dict.fromkeys(
        internal_nets + _verilog_internal_nets(name, port_set)
    ))
    # parse_ast.py names each concatenation wired to a port (`{Z0,C[22],...}`)
    # __concat_<instance>_<n>. The simulated netlist (xschem's) has no such net, so it
    # can never be in the waveform file: not offered in the Nodes table (designer, 2026-11-25).
    internal_nets = [n for n in internal_nets if not n.startswith(_CONCAT_PREFIX)]

    instances = [
        {'name': blk.get('name', ''), 'subckt': blk.get('module', ''), 'nets': []}
        for blk in (mod.get('behav_blcks') or [])
        if isinstance(blk, dict)
            and blk.get('kind') in _MOD_INST_KINDS
            and blk.get('module')
    ]

    # Bus ranges for the Nodes table (designer, 2026-11-20): RG_ is shown as RG_[23:0]
    widths = {p['name']: w for p in mod.get('io_ports') or []
              if isinstance(p, dict) and p.get('name') and (w := _mod_width(p.get('width')))}
    widths.update({d['name']: w for d in _flatten_mod_decls(mod.get('decls'))
                   if d.get('name') and d['name'] not in widths
                   and (w := _mod_width(d.get('width')))})

    sc = SubcktInfo(name=name, ports=ports, port_dirs=port_dirs,
                     instances=instances, devices=[], internal_nets=internal_nets,
                     widths=widths)

    for inst in instances:
        child_name = inst['subckt']
        if child_name and child_name not in sc.children and child_name not in visited:
            child = _mod_to_subckt(child_name, cache, visited)
            if child is not None:
                sc.children[child_name] = child
    return sc


_CONCAT_PREFIX = '__concat_'   # parse_ast.py's names for port concatenations


def build_verilog_hierarchy(module_name: str) -> SubcktInfo | None:
    """Build a SubcktInfo tree from mod_modules/*.mod, mirroring build_hierarchy
    but sourced from the Verilog pipeline instead of the SPICE netlist.

    Reads .mod files directly rather than importing verilogParse's own
    parse_mod.get_mdl(): verilogParse has its own lib/glbls.py, and since this
    module already does `import lib.glbls as glbls` at load time, an
    in-process `import parse_mod` would silently reuse the already-cached
    lib.glbls instead of verilogParse's (Python's import cache is keyed by
    dotted name, not file path) — this sidesteps that collision entirely.
    """
    return _mod_to_subckt(module_name, cache={}, visited=set())


def analog_instances(module_name: str) -> list[str]:
    """Every instance below module_name netlisted as circuit="analog" (its .mod block kind),
    as 'TOP.PATH.INST (MODULE)'. iVerilog and Swift simulate digital cells only: any analog
    cell in their simulation is a fatal error (designer, 2026-11-18). build_verilog_hierarchy
    leaves such instances out, which used to hide the error (TST_COEFF_GEN's KM_COEFF_GEN2_1)."""
    found: list[str] = []
    cache: dict[str, dict | None] = {}

    def walk(name: str, path: str, visited: frozenset):
        mod = _load_mod_dict(name, cache)
        if mod is None or name in visited:
            return
        for blk in mod.get('behav_blcks') or []:
            if not isinstance(blk, dict) or not blk.get('module'):
                continue
            ipath = f"{path}.{blk.get('name', '')}"
            if blk.get('kind') == 'analog':
                found.append(f"{ipath} ({blk['module']})")
            elif blk.get('kind') in _MOD_INST_KINDS:
                walk(blk['module'], ipath, visited | {name})

    walk(module_name, module_name, frozenset())
    return found



# ── Every cell of a digital simulation must have a Verilog module (designer, 2026-11-19) ──
_MODULE_INDEX_YML = local('/home/Dropbox/programming/Swift/TwosCmplt/Resources/CircuitLib/module_index.yml')
_XSCHEM_BASE = local('/home/martin/.xschem')
_SIM_ERROR_YAML = Path(__file__).with_name('sim_error.yaml')
_NOT_CELLS = frozenset({
    'module', 'endmodule', 'input', 'output', 'inout', 'wire', 'reg', 'assign', 'always',
    'initial', 'parameter', 'localparam', 'integer', 'real', 'time', 'begin', 'end', 'if', 'else',
    'case', 'endcase', 'for', 'while', 'repeat', 'forever', 'generate', 'endgenerate', 'genvar',
    'function', 'endfunction', 'task', 'endtask', 'specify', 'endspecify', 'defparam',
    'supply0', 'supply1', 'tri', 'wait', 'disable', 'force', 'release', 'fork', 'join',
    # Verilog's built-in gates and switches
    'and', 'or', 'nand', 'nor', 'xor', 'xnor', 'buf', 'not', 'bufif0', 'bufif1', 'notif0',
    'notif1', 'pullup', 'pulldown', 'nmos', 'pmos', 'rnmos', 'rpmos', 'cmos', 'rcmos', 'tran',
    'rtran', 'tranif0', 'tranif1', 'rtranif0', 'rtranif1'})
_CELL_INST_RE = re.compile(
    r'^[ \t]*([A-Za-z_]\w*)(?:\s*#\s*\((?:[^()]|\([^()]*\))*\)\s*|\s+)(\\\S+|[A-Za-z_]\w*)\s*(?:\[[^\]]*\]\s*)?\(',
    re.M)


def _module_bodies(path: Path) -> dict[str, str]:
    """{module name: body} of a Verilog file, comments and specify blocks removed."""
    try:
        text = Path(path).read_text(errors='replace')
    except OSError:
        return {}
    text = re.sub(r'/\*.*?\*/', ' ', text, flags=re.S)
    text = re.sub(r'//[^\n]*', '', text)
    text = re.sub(r'\bspecify\b.*?\bendspecify\b', ' ', text, flags=re.S)
    return {m.group(1): m.group(2) for m in
            re.finditer(r'^\s*module\s+(\w+)(.*?)^\s*endmodule', text, re.M | re.S)}


def missing_verilog_modules(verilog_file: Path) -> dict[str, list[str]]:
    """{MODULE: [instance paths]} of every cell, at any depth below the test bench's netlist,
    that no Verilog module defines (the netlist's own modules, then verilogParse's
    module_index.yml, which the pipeline and iverilog use). A cell placed in a digital
    simulation is digital; one with no module aborts the simulation (designer, 2026-11-19).
    Each module is looked into once, so a missing cell's paths are those under the first
    path of each cell that places it."""
    index = (rd_yml(str(_MODULE_INDEX_YML)) or {}).get('modules', {}) \
        if _MODULE_INDEX_YML.exists() else {}
    upper = {k.upper(): k for k in index}
    local = _module_bodies(verilog_file)
    files: dict[Path, dict[str, str]] = {}

    def body_of(name: str) -> str | None:
        if name in local:
            return local[name]
        info = index.get(name) or index.get(upper.get(name.upper(), ''))
        if not info:
            return None
        d = Path(info.get('directory', ''))
        path = (d if d.is_absolute() else _XSCHEM_BASE / d) / info.get('file_name', '')
        if path not in files:
            files[path] = _module_bodies(path)
        return files[path].get(name, files[path].get(upper.get(name.upper(), name), ''))

    missing: dict[str, list[str]] = {}
    seen: set[str] = set()

    def walk(name: str, path: str):
        if name in seen:
            return
        seen.add(name)
        for m in _CELL_INST_RE.finditer(body_of(name) or ''):
            child, inst = m.group(1), m.group(2)
            if child.lower() in _NOT_CELLS:
                continue
            ipath = f'{path}.{inst}'
            if body_of(child) is None:
                missing.setdefault(child, []).append(ipath)
            else:
                walk(child, ipath)

    top = Path(verilog_file).stem
    walk(top, top)
    return {k: missing[k] for k in sorted(missing)}


def _sim_error_text() -> dict:
    return yaml.load(local_text(_SIM_ERROR_YAML.read_text()), Loader=glbls.PrettySafeLoader) or {}


def record_needs_verilog(missing: dict[str, list[str]], source: str) -> str | None:
    """Add the cells to cnvrtViewDrw's list of digital cells that need a Verilog module
    (review/digital_needs_verilog.{yaml,md}); returns the .md path, or None if it failed."""
    import importlib.util
    try:
        spec = importlib.util.spec_from_file_location(
            'cnvrt_needsverilog', local(_sim_error_text()['needs_verilog_py']))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.add(missing, source)
    except Exception as exc:
        print(f'[run_sim_ui] could not update the needs-Verilog list: {exc}')
        return None


def sim_log(proj_dir: Path, text: str) -> Path:
    """Append a time-stamped entry to the test bench's simulation log, <proj>/verilog/sim.log."""
    log = Path(proj_dir) / 'verilog' / 'sim.log'
    log.parent.mkdir(parents=True, exist_ok=True)
    with open(log, 'a') as fp:
        fp.write(f'[{datetime.now().isoformat(timespec="seconds")}] {text.rstrip()}\n')
    return log


def write_sim_error(reason: str, module: str, simulator: str, proj_dir: Path,
                    items: list[str] | None = None, details: str = '',
                    netlist: Path | str = '') -> tuple[Path, str]:
    """Write SimError.md (cnvrtViewDrw/review/) for an aborted digital simulation, log it and
    print it. reason: a key of sim_error.yaml `reasons`. Returns (SimError.md path, the first
    lines of the abort dialog: where SimError.md is)."""
    from string import Template
    setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
    cfg = _sim_error_text()
    r = cfg['reasons'][reason]
    path = local(cfg['sim_error_md'])
    log = Path(proj_dir) / 'verilog' / 'sim.log'
    items_md = ''.join(f'- {i}\n' for i in (items or []))
    details_md = f'## Output\n\n```\n{details.rstrip()}\n```\n' if details.strip() else ''
    text = setTmplt(cfg['document'], dict(
        title=r['title'], module=module, simulator=simulator, netlist=netlist or '-',
        when=datetime.now().isoformat(timespec='seconds'), log=log, why=r['why'],
        items=items_md, fix=r['fix'], details=details_md))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    sim_log(proj_dir, f'ABORTED {simulator} {module}: {r["title"]}\n  ' + '\n  '.join(items or [])
            + f'\n  details: {path}')
    print(f'[run_sim_ui] ABORTED: {r["title"]}; {path}')
    head = setTmplt(cfg['dialog_head'], dict(simulator=simulator, module=module, sim_error_md=path))
    return path, head


_VERILOG_KEYWORDS = frozenset({
    'module', 'endmodule', 'input', 'output', 'inout', 'wire', 'reg',
    'assign', 'always', 'initial', 'parameter', 'localparam', 'integer',
    'begin', 'end', 'if', 'else', 'case', 'endcase', 'for', 'generate',
    'endgenerate', 'function', 'endfunction', 'task', 'endtask',
})


_VERILOG_INST_RE = re.compile(
    r'^\s*([A-Za-z_]\w*)\s*(?:#\s*\()?.*\)\s*;'
)


def _verilog_module_refs(verilog_file: Path) -> set[str]:
    """Return the set of module names instantiated in a Verilog netlist.

    Conservative heuristic for xschem-exported hierarchical netlists: lines
    that start with an identifier, optionally followed by #( ... ) parameters,
    and end with ); are treated as instantiations.  Verilog keywords and
    declarations are excluded.
    """
    refs: set[str] = set()
    try:
        text = rd_file(str(verilog_file))
    except Exception:
        return refs
    for raw in text.splitlines():
        line = re.sub(r'//.*', '', raw)
        m = _VERILOG_INST_RE.match(line)
        if not m:
            continue
        name = m.group(1)
        if name in _VERILOG_KEYWORDS:
            continue
        refs.add(name)
    return refs


def _parse_vcd_final_chngs(vcd_path: Path) -> dict[str, int | str]:
    """Return {hierarchical_signal_name: final_value} for every integer variable named 'chngs'.

    Lightweight text-only parser — no dependency on the pyvcd package.  The
    returned keys are dotted VCD scope paths ending in '.chngs' (e.g.
    'TB_TST_DER_3X2.TST_DER_3X2.DE1.chngs').

    A value is an int when the VCD recorded a defined final value, or the
    literal string 'x'/'z' when it never left Verilog's undefined state
    (e.g. the module's `integer chngs;` was never initialized -- `x + 1`
    stays `x` forever, so the counter can never become a real number).
    Entries are never dropped just because they're undefined; the caller
    decides how to surface that.
    """
    scope_stack: list[str] = []
    id_to_name: dict[str, str] = {}
    last_values: dict[str, int | str] = {}

    with open(vcd_path, 'r', encoding='utf-8') as f:
        for raw in f:
            line = raw.strip()
            if not line:
                continue

            if line.startswith('$scope'):
                parts = line.split()
                if len(parts) >= 3:
                    scope_stack.append(parts[2])
            elif line.startswith('$upscope'):
                if scope_stack:
                    scope_stack.pop()
            elif line.startswith('$var'):
                parts = line.split()
                # $var <type> <size> <id> <name> [<reference>] $end
                if len(parts) >= 5 and parts[4] == 'chngs':
                    scope = '.'.join(scope_stack)
                    id_to_name[parts[3]] = f'{scope}.chngs'
            elif line.startswith('b') and ' ' in line:
                # Vector value change: b<value> <id>
                val_part, id_code = line.rsplit(' ', 1)
                name = id_to_name.get(id_code)
                if name is None:
                    continue
                val_bits = val_part[1:]  # drop leading 'b'
                try:
                    value: int | str = int(val_bits, 2) if val_bits else 0
                except ValueError:
                    # Undefined ('x') or high-impedance ('z') bits -- e.g. an
                    # `integer chngs;` that was never given an initial value.
                    # Record it as-is rather than silently dropping the signal.
                    value = val_bits or 'x'
                last_values[name] = value

    return last_values


def _reconcile_tstop_and_finishtime(module_name: str) -> str | None:
    """Keep glbls.sim_params['tran']['tstop'] and <module>.yml's FinishTime in
    sync, favoring whichever side was edited more recently.

    tstop is a single global default shared across every module; FinishTime
    is per-module (edited via the Edit Sigs / wave editor, saved to
    IVerilogSpcs/<module>.yml). When they disagree for the module currently
    open, the more recently edited side wins and overwrites the other side's
    stored value -- for tstop that means overwriting the shared default, same
    as any other change made through the Sim Params dialog.

    Returns a one-line description of what changed, or None if nothing did
    (values already match, or module_name has no specs file yet).
    """
    spec_path = _iverilog_specs_dir() / f'{module_name}.yml'
    if not spec_path.exists():
        return None

    data = rd_yml(str(spec_path)) or {}
    finish_time = data.get('FinishTime')
    tstop = glbls.sim_params.get('tran', {}).get('tstop')
    if finish_time is None or tstop is None or str(finish_time) == str(tstop):
        return None

    tstop_ts  = float(getattr(glbls, 'tstop_saved_at', 0.0) or 0.0)
    finish_ts = spec_path.stat().st_mtime

    if tstop_ts >= finish_ts:
        data['FinishTime'] = tstop
        wrt_yml(str(spec_path), data)
        return (f'tstop was edited more recently — updated FinishTime in '
                f'{module_name}.yml: {finish_time} → {tstop}')
    else:
        glbls.sim_params.setdefault('tran', {})['tstop'] = finish_time
        sv2glbls('sim_params')
        glbls.tstop_saved_at = finish_ts
        sv2glbls('tstop_saved_at')
        return (f'FinishTime in {module_name}.yml was edited more recently — '
                f'updated tstop: {tstop} → {finish_time}')


def _count_transitions_in_window(
    chngs: list[dict],
    node_name_lookup: dict[tuple[tuple[int, ...], int], str],
    t_start_per: float,
    t_end_per: float,
    time_scale: float,
    node_names: set[str],
) -> dict[str, int]:
    """Count real transitions per node name within [t_start_per, t_end_per).

    Reuses the same window-filter + physical-edge dedup logic as
    _compute_power_from_digital (half-open interval, skip the implicit
    testbench wrapper (0,), dedup by (id_code, rounded time)) but counts
    per resolved node name instead of accumulating energy per circuit scope.
    When one physical edge is recorded at multiple hierarchy scopes, the
    shallowest scope's name is used (same preference as the energy path).
    Only names in `node_names` are counted/returned.
    """
    events_by_key: dict[Any, list[tuple[tuple[int, ...], dict]]] = defaultdict(list)
    for ev in chngs:
        t = ev.get('updTm')
        if t is None:
            continue
        t_per = t * time_scale
        if not (t_start_per <= t_per < t_end_per):
            continue
        ci = tuple(ev.get('circIndxs', []))
        if ci == (0,):
            continue
        ni = ev.get('nodeIndx')
        if ni is None:
            continue
        id_code = ev.get('id_code')
        if id_code is None:
            key = ('__no_id__', round(float(t_per), 12), len(events_by_key))
        else:
            key = (id_code, round(float(t_per), 12))
        events_by_key[key].append((ci, ev))

    counts: Counter = Counter()
    for occurrences in events_by_key.values():
        ci, ev = min(occurrences, key=lambda pair: len(pair[0]))
        name = node_name_lookup.get((ci, ev.get('nodeIndx')))
        if name and name in node_names:
            counts[name] += 1
    return dict(counts)


def _index_node_times(chngs: list[dict]) -> dict[tuple, list[float]]:
    """(circIndxs, nodeIndx) -> every updTm recorded for that node, in one
    pass over the change list (see _count_scope_node_transitions)."""
    index: dict[tuple, list[float]] = {}
    for ev in chngs:
        t = ev.get('updTm')
        if t is None:
            continue
        key = (tuple(ev.get('circIndxs', [])), ev.get('nodeIndx'))
        index.setdefault(key, []).append(t)
    return index


def _count_scope_node_transitions(
    chngs: list[dict], ci: tuple[int, ...], node_idx: int,
    t_start_per: float, t_end_per: float, time_scale: float,
    times_index: dict | None = None,
) -> int:
    """Count real transitions of one specific (ci, node_idx) node within
    [t_start_per, t_end_per). Unlike _count_transitions_in_window, this
    stays scope-specific rather than collapsing by bare node name, so a
    name shared across several instances (e.g. STATE) is counted per
    instance -- used by the Activity Report to restrict each flip-flop's
    own 'chngs' figure to a user-chosen window instead of the VCD's
    always-whole-run `integer chngs` accumulator, which can't be windowed
    at all.

    times_index (from _index_node_times(chngs)) makes each call a dict
    lookup instead of a scan of every event -- the report calls this once
    per flip-flop (3823 x 1.6 M events for TST_COEFF_MLTPLY)."""
    if times_index is not None:
        times = times_index.get((tuple(ci), node_idx), [])
    else:
        times = [
            ev.get('updTm') for ev in chngs
            if tuple(ev.get('circIndxs', [])) == ci and ev.get('nodeIndx') == node_idx
            and ev.get('updTm') is not None
        ]
    if not times:
        return 0
    first_t = min(times)  # initial $dumpvars snapshot, not a real transition
    return sum(
        1 for t in times
        if t != first_t and t_start_per <= t * time_scale < t_end_per
    )


_GEN_VERILOG_TB_SCRIPT = local('/home/martin/.xschem/verilogParse/gen_verilog_tb.py')
_GEN_VERILOG_TB_DIR    = _GEN_VERILOG_TB_SCRIPT.parent
_MAKE_TB_SCRIPT        = _GEN_VERILOG_TB_DIR / 'makeTB.py'
_WAVE_VIEW_SCRIPT       = _GEN_VERILOG_TB_DIR / 'wave_view.py'
_NATIVE_VIEWER_DATA_DIR = _GEN_VERILOG_TB_DIR / 'NativeViewerData'


def _ensure_pipeline_core(verilog_file: Path, module_name: str, env: dict) -> tuple[bool, str]:
    """Run gen_verilog_tb.py --ensure-tb (the parse_verilog -> parse_ast ->
    parse_mod -> CircuitLib pipeline) for one module. Shared core used by both
    SimMainWindow._ensure_pipeline (status bar / dialog) and the headless
    startup auto-repair path. Returns (success, stderr_text)."""
    pipeline_cmd = [
        _VENV_PYTHON, str(_GEN_VERILOG_TB_SCRIPT),
        str(verilog_file),
        '--ensure-tb',
    ]
    result = subprocess.run(
        pipeline_cmd, cwd=str(_GEN_VERILOG_TB_DIR), env=env,
        capture_output=True, text=True,
    )
    if result.stdout.strip():
        print(result.stdout.rstrip())
    if result.returncode != 0:
        stderr_text = result.stderr.rstrip()
        print(f'[run_sim_ui] pipeline ensure failed for {module_name} '
              f'(exit {result.returncode}):\n{stderr_text}')
        return False, stderr_text
    return True, ''


def child_lib_fingerprint(verilog_file: Path) -> str:
    """What _sync_child_verilog_libraries() reads, in one hash (2026-11-28): the netlist's
    content, plus the path, size and mtime of every other input -- std28_lib's .sch/.sym/
    .v/.inc (diglib28_vl.v included), ver_lib's .v, and verilogParse's own .py/.yml (parser
    scripts, circuit_values.yml) one level down. About 6300 stats, 0.02 s. Equal before
    and after a Run means the sync would find nothing to do, so Run Simulation skips it."""
    import hashlib
    h = hashlib.sha256()
    try:
        h.update(Path(verilog_file).read_bytes())
    except OSError:
        return ''
    vp = _GEN_VERILOG_TB_DIR
    walks = [(vp / 'lib' / 'std28_lib', ('.sch', '.sym', '.v', '.inc'), True),
             (vp / 'ver_lib', ('.v',), True),
             (vp, ('.py', '.yml', '.yaml'), False),
             (vp / 'lib', ('.py', '.yml', '.yaml'), False)]
    for root, exts, deep in walks:
        for dp, dn, fn in os.walk(root):
            dn[:] = sorted(d for d in dn
                           if d not in ('.git', '__pycache__', '.cache')) if deep else []
            for f in sorted(fn):
                if f.endswith(exts):
                    p = os.path.join(dp, f)
                    try:
                        st = os.stat(p)
                    except OSError:
                        continue
                    h.update(f'{p}\0{st.st_size}\0{st.st_mtime_ns}\n'.encode())
    return h.hexdigest()


def _sync_child_verilog_libraries(referenced: set[str],
                                   verilog_file: Path | None = None) -> None:
    """Re-split the aggregate library and run the pipeline for referenced children.

    iVerilog / Swift testbenches reference standard-cell modules whose canonical
    per-module Verilog lives in ~/.xschem/verilogParse/ver_lib.  That
    directory is produced by splitting the aggregate diglib28_vl.v file.
    After the aggregate library is edited, this routine re-splits it and
    ensures the parse_verilog → parse_ast → parse_mod pipeline is current
    for every child module the top-level netlist references.

    A child symbol whose K-block sets verilog_netlist=true (e.g. a custom
    cell like KM_CNTR4E) isn't referenced opaquely -- xschem expands its
    own schematic and inlines a full nested `module ... endmodule` block
    for it directly into the top-level DUT's own generated .v file,
    instead of emitting a separate per-module file the way diglib28_vl.v's
    aggregate does. If verilog_file is given, that top-level netlist is
    split too (same write_modules() splitter diglib28_vl.v uses), so any
    such inlined child becomes its own ver_lib/<Child>.v and is
    resolvable the very first time it's used -- not just after some
    separate step has folded it into the aggregate library.

    Note: run_sim_ui.py already imports SimLib's own `lib` package, so we
    carefully load verilogParse/lib/module_index.py in an isolated import
    namespace and temporarily point `lib.glbls` at verilogParse's glbls while
    it runs.  Everything is restored in the finally block.

    Free function (shared by SimMainWindow._ensure_child_libraries and the
    headless startup auto-repair path) -- does not touch `self`.
    """
    if not referenced:
        return

    import importlib.util
    import io
    import types

    _vp_lib_dir = _GEN_VERILOG_TB_DIR / 'lib'
    _vp_lib_str = str(_vp_lib_dir)
    _path_inserted = False

    # Snapshot SimLib's lib modules so we can restore them afterward.
    _orig_lib      = sys.modules.get('lib')
    _orig_lib_glbls = sys.modules.get('lib.glbls')

    try:
        # Load verilogParse glbls under a unique private module name.
        _vp_glbls_name = 'run_sim_ui._vp_glbls'
        if _vp_glbls_name in sys.modules:
            del sys.modules[_vp_glbls_name]
        _spec = importlib.util.spec_from_file_location(
            _vp_glbls_name, str(_vp_lib_dir / 'glbls.py'))
        _vp_glbls = importlib.util.module_from_spec(_spec)
        sys.modules[_vp_glbls_name] = _vp_glbls
        _spec.loader.exec_module(_vp_glbls)

        # Build a temporary `lib` package pointing at verilogParse/lib.
        _vp_lib_pkg = types.ModuleType('lib')
        _vp_lib_pkg.__path__ = [_vp_lib_str]
        _vp_lib_pkg.glbls = _vp_glbls
        sys.modules['lib'] = _vp_lib_pkg
        sys.modules['lib.glbls'] = _vp_glbls

        if _vp_lib_str not in sys.path:
            sys.path.insert(0, _vp_lib_str)
            _path_inserted = True
        else:
            _path_inserted = False

        # Make sure a cached SimLib module_index is not reused.
        if 'module_index' in sys.modules:
            del sys.modules['module_index']
        import module_index

        # Split any child modules xschem inlined into the top-level netlist
        # (verilog_netlist=true symbols) out into ver_lib, before scanning
        # for what's clean/missing -- otherwise a child used here for the
        # first time is invisible to module_index no matter how the
        # aggregate library's own staleness check turns out below.
        if verilog_file is not None:
            from lib.utils import write_modules, read_provenance
            from lib.verilog_fixups import fix_array_power_pins, fix_row_bus_ports
            text = fix_array_power_pins(fix_row_bus_ports(Path(verilog_file).read_text()))
            # Split and fix in a scratch folder, then copy into ver_lib only the files whose
            # final text differs (2026-11-28): every Run Simulation rewrote all of them twice
            # (split, then circuit pass) although nothing had changed.
            import tempfile
            with tempfile.TemporaryDirectory(prefix='vlsplit_') as tmp:
                written = write_modules(text, tmp + '/')
                # Ensure any schematic-expanded module xschem just inlined (e.g.
                # a hierarchical adder/register-bank wrapper) declares
                # `parameter circuit` -- xschem's own netlister can never emit
                # this for such modules (see Circuit_Param_Problem.md); no-op
                # for anything that already declares it correctly. It reads only
                # each file's own text and the circuit-value table, so the
                # scratch folder gives the same result as ver_lib.
                try:
                    _cd_dir = str(_GEN_VERILOG_TB_DIR)
                    if _cd_dir not in sys.path:
                        sys.path.insert(0, _cd_dir)
                    import circuit_defaults
                    circuit_defaults.apply_circuit_defaults(written)
                except Exception as exc:
                    print(f'[run_sim_ui] WARNING: circuit-default pass failed: {exc}')
                n_new, kept = 0, []
                for src in map(Path, written):
                    dst = Path(_vp_glbls.ver_lib) / src.name
                    new = src.read_text()
                    # One writer per module (designer, 2026-12-11): a module that
                    # verilogParse lib/ver_lib_refresh.py wrote through its symbol
                    # (header with sym_path; ports in the symbol's pin order, as every
                    # parent instantiates it) is not overwritten by this netlist's own
                    # top level, which xschem writes in the schematic's port order
                    # with no sym_path: TST_CMPLX_FLTR3E.v flipped between the two on
                    # every Run. ver_lib_refresh re-netlists it when its .sch/.sym change.
                    if dst.exists() and 'sym_path' not in read_provenance(src) \
                            and 'sym_path' in read_provenance(dst):
                        kept.append(src.stem)
                        continue
                    try:
                        if dst.read_text() == new:
                            continue
                    except OSError:
                        pass
                    if dst.exists():
                        dst.chmod(0o644)
                    dst.write_text(new)
                    dst.chmod(0o444)      # write_modules' read-only lock
                    n_new += 1
                print(f'[run_sim_ui] {Path(verilog_file).name}: '
                      f'{n_new} of {len(written)} module file(s) changed in ver_lib'
                      + (f'; kept the symbol-derived {", ".join(kept)}' if kept else ''))

        # Re-split the aggregate library so per-module .v files pick up edits
        # made to the consolidated source (or to the child schematics that
        # feed it).
        # Also re-netlists any schematic-derived ver_lib cell whose .sch/.sym
        # changed (ver_lib_refresh.py), and only rebuilds not-clean modules
        # this top actually reaches -- anything else in ver_lib is reported as
        # an orphan instead of failing on every startup.
        roots = set(referenced)
        if verilog_file is not None:
            roots.add(Path(verilog_file).stem)
        module_index.update_aggregate_libraries(roots=roots)

        # Modules already known to be clean by the dependency index can be
        # skipped.  New or previously-untracked children are forced through
        # the pipeline so stale .mod/.unl files are rebuilt.
        index = module_index.read_index()
        # Every module the test bench reaches, at any depth, children before their parents: a
        # grandchild re-netlisted into ver_lib (KM_RG24 inside KM_COEFF_GEN2, 2026-11-19) was
        # never rebuilt when only the direct children were looked at.
        mods = index.get('modules', {})
        known = set(mods)
        order, seen = [], set()

        def _post(name):
            if name in seen or name not in known:
                return
            seen.add(name)
            vf = module_index._verilog_path_for(mods[name])
            for sub in sorted(module_index._module_refs(vf, known, name) if vf else ()):
                _post(sub)
            order.append(name)
        for r in sorted(referenced):
            _post(r)
        for child in order:
            info = index.get('modules', {}).get(child)
            if info and info.get('clean'):
                continue

            buf = io.StringIO()
            old_stdout, old_stderr = sys.stdout, sys.stderr
            sys.stdout = sys.stderr = buf
            try:
                result = module_index.run_pipeline_for_module(child, index=index)
            finally:
                sys.stdout, sys.stderr = old_stdout, old_stderr

            if result == 'fail':
                print(buf.getvalue().rstrip())
                print(f'[run_sim_ui] Child pipeline failed for {child}')

        # Remove cached references so later SimLib imports aren't confused.
        sys.modules.pop('module_index', None)
        sys.modules.pop('lib.deps', None)
        sys.modules.pop('lib.utils', None)
        sys.modules.pop('deps', None)
        sys.modules.pop('utils', None)
        sys.modules.pop('lib.ver_lib_refresh', None)
        sys.modules.pop('ver_lib_refresh', None)
    except Exception as exc:
        print(f'[run_sim_ui] Child pipeline update error: {exc}')
    finally:
        # Restore SimLib's `lib` package and, if appropriate, glbls.
        if _orig_lib is not None:
            sys.modules['lib'] = _orig_lib
        else:
            sys.modules.pop('lib', None)
        if _orig_lib_glbls is not None:
            sys.modules['lib.glbls'] = _orig_lib_glbls
        else:
            sys.modules.pop('lib.glbls', None)
        if _path_inserted:
            try:
                sys.path.remove(_vp_lib_str)
            except ValueError:
                pass


def _auto_repair_stale_pin_orders(sym_name: str, sch_file: Path, pdir: Path) -> bool:
    """Attempt to fix a stale ast_modules/pinOrder.yml by regenerating the
    Verilog netlist and re-running the parse_verilog -> parse_ast -> parse_mod
    pipeline for this DUT and any child modules it references -- the same
    sequence _on_run_verilog runs on every Verilog-mode simulation. A stale
    pinOrder.yml entry means the schematic changed (e.g. a pin was added)
    since the module was last Verilog-characterized; this brings the cache
    up to date instead of hard-blocking launch with a Pin Order Mismatch
    dialog. Caller must re-run validate_hierarchy_pin_orders() afterward --
    a True return means the pipeline ran cleanly, not that the mismatch is
    actually gone (e.g. the Verilog source itself may still disagree with
    the schematic)."""
    print(f'[run_sim_ui] Stale pinOrder.yml detected; running Verilog pipeline for {sym_name}...')
    verilog_dir = pdir / 'verilog'
    verilog_file = gen_verilog_netlist(sch_file, verilog_dir)
    if verilog_file is None:
        print(f'[run_sim_ui] Could not generate Verilog netlist for {sym_name}; '
              f'cannot auto-repair pinOrder.yml')
        return False

    env = dict(os.environ)
    env['PYTHONPATH'] = str(_GEN_VERILOG_TB_DIR) + (
        ':' + env['PYTHONPATH'] if 'PYTHONPATH' in env else '')

    referenced = _verilog_module_refs(verilog_file)
    _sync_child_verilog_libraries(referenced, verilog_file)

    ok, _ = _ensure_pipeline_core(verilog_file, sym_name, env)
    return ok

_GEN_DEFAULT_INPUT_CAPS_SCRIPT = _SCRIPT_DIR / 'generate_default_input_capacitances.py'
_INIT_STATIC_CAPACITANCE_SCRIPT = _SCRIPT_DIR / 'init_static_capacitance.py'
_SOLVE_SPICE_CALIBRATION_SCRIPT = _SCRIPT_DIR / 'solve_spice_calibration.py'
_REGEN_POWER_TB_SCRIPT = _SCRIPT_DIR / 'regen_power_testbench.py'

# Authoritative specs directories for the TwosCmplt digital toolchain.
# These mirror verilogParse's glbls.iverilog_specs_dir / glbls.specs_dir.
# The iVerilog main spec lives in <NgSpice>/<tb_name>/VerilogSpecs/: the main
# window sets VERILOG_SPECS_DIR, which every verilogParse child inherits (its
# glbls reads the same variable). IVerilogSpcs stays as the shared copy Swift
# uses; it is a one-time migration source and is kept in sync if present.
_IVERILOG_SPECS_DIR_SHARED = local('/home/Dropbox/programming/Swift/TwosCmplt/Resources/IVerilogSpcs')


def _iverilog_specs_dir() -> Path:
    d = os.environ.get('VERILOG_SPECS_DIR')
    return Path(d) if d else _IVERILOG_SPECS_DIR_SHARED


def _set_verilog_specs_dir(proj_dir: Path) -> None:
    d = Path(proj_dir) / 'VerilogSpecs'
    d.mkdir(parents=True, exist_ok=True)
    os.environ['VERILOG_SPECS_DIR'] = str(d) + '/'


# Checked-in copies of the testbench folders' iVerilog specs, in the same
# layout: <NgSpice>/<TB>/VerilogSpecs/<TB>.yml <-> SimLib/Testbenches/<TB>/
# VerilogSpecs/<TB>.yml. The testbench folder is the working copy; the
# testbench folders aren't in git or synced between g22 and g23 (designer,
# 2026-10-27).
_CHECKED_IN_SPECS_DIR = _SCRIPT_DIR / 'Testbenches'


def _checked_in_spec(target: Path) -> Path | None:
    """SimLib's copy of a testbench folder's spec, or None when target is not
    <NgSpice>/<TB>/VerilogSpecs/<file> (e.g. the shared IVerilogSpcs)."""
    try:
        rel = target.resolve().relative_to(NGSPICE_DIR.resolve())
    except ValueError:
        return None
    if len(rel.parts) != 3 or rel.parts[1] != 'VerilogSpecs' or rel.parts[0] == _SCRIPT_DIR.name:
        return None
    return _CHECKED_IN_SPECS_DIR / rel


_SWIFT_SPECS_DIR    = local('/home/Dropbox/programming/Swift/TwosCmplt/Resources/SimSpcs')
# Legacy location kept only for one-time migration when the new files don't exist.
_LEGACY_VERILOG_SPECS_DIR = local('/home/martin/.xschem/modules')
_VERILOG_SIM_DIR   = local('/home/martin/.xschem/simulations')
# Exit code of Edit Input Signals (gen_verilog_tb.py --review-only) and the
# Waveform Editor (TwosCmplt/tools/wave_display.py) meaning "inputs saved".
_EXIT_INPUTS_SAVED = 10

# parse_verilog.cfg chooses the simulator and viewer; Run Simulation is the
# only place a Verilog simulation runs, so it reads that choice here.
_PARSE_VERILOG_CFG = _GEN_VERILOG_TB_DIR / 'parse_verilog.cfg'

_SWIFT_CFG_PATH      = local('/home/Dropbox/programming/Swift/TwosCmplt/Config.yaml')
_SWIFT_IVERILOG_CFG  = local('/home/Dropbox/programming/Swift/TwosCmplt/swift_iverilog_config.yaml')
_WAVE_DISPLAY_PY     = local('/home/Dropbox/programming/Swift/TwosCmplt/tools/wave_display.py')


def _verilog_sim_viewer_config() -> tuple[str, str]:
    """Read (simulator, viewer) from parse_verilog.cfg, same defaults as gen_verilog_tb.py."""
    cfg = (rd_yml(str(_PARSE_VERILOG_CFG)) if _PARSE_VERILOG_CFG.exists() else {}) or {}
    return cfg.get('simulator', 'iVerilog'), cfg.get('viewer', 'GtkWave')


def _set_parse_verilog_simulator(simulator: str):
    """Keep parse_verilog.cfg's simulator key in sync with the UI selection.

    gen_verilog_tb.py reads parse_verilog.cfg to decide where to write specs
    (SimSpcs for Swift, IVerilogSpcs for iVerilog) and which simulator the
    review dialog should default to. Without this, choosing iVerilog in the
    SimLib UI still left the config set to Swift, so the review dialog and
    auto-generated specs defaulted to the wrong simulator.
    """
    if not _PARSE_VERILOG_CFG.exists():
        return
    if simulator in ('Arch Sim', 'Arch Sim + Timing'):
        simulator = 'iVerilog'    # Arch Sim uses iVerilog's stimulus and testbench; gen_verilog_tb.py knows only
                                  # iVerilog and Swift (designer 2026-12-14, CarrySave tools/arch_run.py)
    cfg = rd_yml(str(_PARSE_VERILOG_CFG)) or {}
    if cfg.get('simulator') == simulator:
        return
    cfg['simulator'] = simulator
    try:
        wrt_yml(str(_PARSE_VERILOG_CFG), cfg)
        print(f'[run_sim_ui] Updated parse_verilog.cfg simulator → {simulator}')
    except Exception as exc:
        print(f'[run_sim_ui] Could not update parse_verilog.cfg: {exc}')


_SHARED_SPEC_SECTIONS = ['Constants', 'Clock', 'FinishTime', 'TimeSpcs', 'SaveNds']


def _sync_specs_sections(source: dict, target: dict) -> dict:
    """Merge shared waveform sections from source into target.

    Overwrites entire shared sections with the source values. This is safe
    when the target is stale or ungenerated and we want the waveform editor's
    latest edits (which are saved to SimSpcs) to reach iVerilog.
    """
    merged = dict(target)
    for section in _SHARED_SPEC_SECTIONS:
        if section in source:
            merged[section] = source[section]
    return merged


def _spec_stimulus(spec: dict) -> dict:
    """The stimulus a spec gives, comparable between two specs: Constants
    (numbers as floats), Clock (initVal 0 when absent), FinishTime, and
    TimeSpcs in time order with times in ps -- makeTB sorts TimeSpcs by
    time, so the same entries in another order (text order puts '10*PER'
    before '2*PER') are the same stimulus."""
    c = spec.get('Constants') or {}
    if isinstance(c, list):
        c = {str(x[0]): x[1] for x in c if isinstance(x, (list, tuple)) and len(x) == 2}
    per = float(c.get('PER', 1) or 1)

    def ps(tm):
        if isinstance(tm, (int, float)):
            return float(tm)
        t = str(tm).replace(' ', '')
        if t == 'PER':
            return per
        if t.endswith('*PER'):
            return float(t[:-4]) * per
        if t.startswith('PER*'):
            return float(t[4:]) * per
        return t
    clocks = [{**{'initVal': 0}, **dict(k)} for k in spec.get('Clock') or []]
    return {'Constants': {k: float(v) if isinstance(v, (int, float)) else v for k, v in c.items()},
            'Clock': clocks, 'FinishTime': spec.get('FinishTime'),
            'TimeSpcs': sorted(((ps(e.get('tm')), sorted(map(tuple, e.get('vls') or [])))
                                for e in spec.get('TimeSpcs') or []),
                               key=lambda x: (str(type(x[0])), x[0]))}


_STIMULUS_SECTIONS = ('Constants', 'Clock', 'FinishTime', 'TimeSpcs')


def _whole_int_constants(consts):
    """Constants with each whole-number float as an int (PER: 100.0 -> 100):
    Swift's spec reader takes integer constants only, and stopped on
    TST_NAB_C's PER: 100.0. Mapping or [[name, value], ...] list form kept."""
    fix = lambda v: int(v) if isinstance(v, float) and v.is_integer() else v
    if isinstance(consts, dict):
        return {k: fix(v) for k, v in consts.items()}
    if isinstance(consts, list):
        return [[c[0], fix(c[1])] if isinstance(c, (list, tuple)) and len(c) == 2 else c
                for c in consts]
    return consts


def _sync_swift_from_iverilog(swift: Path, iverilog: Path, module_name: str) -> None:
    """The iVerilog spec is the source of the stimulus (designer,
    2026-10-27): before a Swift run, when the Swift spec (SimSpcs) gives
    other stimulus, its Constants, Clock, FinishTime and TimeSpcs are
    replaced by the iVerilog spec's -- a section the iVerilog spec doesn't
    have is removed (TST_CMPL12's Swift spec clocked its INVRT data input).
    The old Swift spec is kept in ~/leftovers-<date>/spec-sync/<module>/.
    Whole-number float constants are written as ints in the Swift spec,
    even when the stimulus already agrees (_whole_int_constants).
    Never the other way: an earlier "newer file wins" rule copied a
    tool-rewritten Swift spec over the iVerilog one."""
    if not (swift.exists() and iverilog.exists()):
        return
    sdata, idata = rd_yml(str(swift)) or {}, rd_yml(str(iverilog)) or {}
    if not idata.get('TimeSpcs'):
        return
    same = _spec_stimulus(sdata) == _spec_stimulus(idata)
    consts = sdata.get('Constants')
    if same and repr(_whole_int_constants(consts)) == repr(consts):
        return
    import datetime
    import shutil
    keep = (home_dir() / f'leftovers-{datetime.date.today().isoformat()}' / 'spec-sync'
            / module_name / f'{swift.parent.name}-{datetime.datetime.now():%H%M%S}.yml')
    keep.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(swift, keep)
    synced = dict(sdata)
    for section in (() if same else _STIMULUS_SECTIONS):
        if section in idata:
            synced[section] = idata[section]
        else:
            synced.pop(section, None)
    if 'Constants' in synced:
        synced['Constants'] = _whole_int_constants(synced['Constants'])
    synced['generated'] = True
    wrt_yml(str(swift), synced)
    if same:
        print(f'[run_sim_ui] {module_name}: Swift spec constants written as whole numbers '
              f'(old Swift spec: {keep})')
    else:
        print(f'[run_sim_ui] {module_name}: the Swift spec gave other stimulus than the iVerilog '
              f'spec: copied from {iverilog.parent.name}/{iverilog.name} (old Swift spec: {keep})')


def _import_vcd2swift():
    """Import verilogParse's vcd2swift against verilogParse/lib/glbls.py.

    vcd2swift.py does a bare `import glbls` (`from glbls import rd_yml, ...`),
    and two other glbls.py files can win that lookup: SimLib/lib/glbls.py,
    whose directory view_waveforms.py puts at the *front* of sys.path when the
    SPICE viewer opens, and the leftover ~/.xschem/glbls.py. Either one lacks
    twos_cmplt_dir, so the VCD conversion fails ("module 'glbls' has no
    attribute 'twos_cmplt_dir'"). Re-ordering sys.path only helps when the
    directory is absent, so instead load verilogParse/lib/glbls.py by file
    path and bind it as 'glbls' before (re)importing vcd2swift.
    """
    import importlib.util
    lib_dir = _GEN_VERILOG_TB_DIR / 'lib'
    for _p in (str(lib_dir), str(_GEN_VERILOG_TB_DIR)):
        if _p in sys.path:
            sys.path.remove(_p)
        sys.path.insert(0, _p)
    cur = sys.modules.get('glbls')
    if cur is None or Path(getattr(cur, '__file__', '') or '').resolve() != (lib_dir / 'glbls.py').resolve():
        spec = importlib.util.spec_from_file_location('glbls', lib_dir / 'glbls.py')
        mod = importlib.util.module_from_spec(spec)
        sys.modules['glbls'] = mod
        spec.loader.exec_module(mod)
        sys.modules.pop('vcd2swift', None)   # it bound names from the old glbls
    import vcd2swift
    return vcd2swift


def _ensure_specs_file(module_name: str, simulator: str) -> Path:
    """_ensure_specs_file_in_folder, with the iVerilog spec kept in step with
    its checked-in copy (_CHECKED_IN_SPECS_DIR): restored from it when the
    testbench folder has none, and copied into it when the folder's differs.
    Every run passes through here, so a spec written by the waveform editor
    or a verilogParse child reaches SimLib at the next run."""
    iv = _iverilog_specs_dir() / f'{module_name}.yml'
    saved = _checked_in_spec(iv)
    if saved is not None and not iv.exists() and saved.exists():
        iv.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(saved, iv)
        print(f'[run_sim_ui] Restored {iv} from {saved}')
    target = _ensure_specs_file_in_folder(module_name, simulator)
    # A bench verified by CarrySave tools/arch_bench.py (its <bench>.expected.yml beside the
    # spec): the checked-in spec is the verified stimulus and is never overwritten by an edit
    # (designer, 2026-11-27: an edit with INIT and INITK swapped replaced it silently).
    verified = saved is not None and (saved.parent / f'{module_name}.expected.yml').exists()
    if verified and iv.exists() and saved.exists() and saved.read_bytes() != iv.read_bytes():
        print(f'[run_sim_ui] WARNING: {iv} differs from the verified stimulus {saved} '
              f'(written by CarrySave tools/arch_bench.py); the run uses your edit, the verified '
              f'file is kept. To go back: cp {saved} {iv}')
    elif saved is not None and iv.exists() and (
            not saved.exists() or saved.read_bytes() != iv.read_bytes()):
        saved.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(iv, saved)
        print(f'[run_sim_ui] Copied {iv.name} → {saved} (commit it in SimLib)')
    return target


def _ensure_specs_file_in_folder(module_name: str, simulator: str) -> Path:
    """Return the authoritative specs path for module_name/simulator.

    If the new specs file does not exist but the legacy
    ~/.xschem/modules/<module>.yml does, copy it to the new location so
    existing configurations keep working without forcing the user through
    the review dialog again.

    If the target file is missing or lacks the generated:true marker but the
    other simulator's specs file exists and is generated, shared waveform
    sections are synced from the other simulator first. This lets the
    waveform editor (which saves to SimSpcs) drive iVerilog runs too.
    """
    target = (_SWIFT_SPECS_DIR if simulator == 'Swift'
              else _iverilog_specs_dir()) / f'{module_name}.yml'
    other = (_iverilog_specs_dir() if simulator == 'Swift'
             else _SWIFT_SPECS_DIR) / f'{module_name}.yml'

    if not target.exists() and simulator != 'Swift':
        shared = _IVERILOG_SPECS_DIR_SHARED / f'{module_name}.yml'
        if shared.exists() and shared.resolve() != target.resolve():
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(shared.read_text())
            print(f'[run_sim_ui] Migrated {shared} → {target}')

    if not target.exists():
        legacy = _LEGACY_VERILOG_SPECS_DIR / f'{module_name}.yml'
        if legacy.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(legacy.read_text())
            print(f'[run_sim_ui] Migrated legacy specs → {target}')

    if simulator == 'Swift':
        _sync_swift_from_iverilog(target, other, module_name)

    # Sync from the other simulator's generated specs when this target is stale.
    if other.exists():
        other_data = rd_yml(str(other)) or {}
        if other_data.get('generated', False):
            target_data = rd_yml(str(target)) if target.exists() else {}
            if target_data is None:
                target_data = {}
            if not target_data.get('generated', False):
                synced = _sync_specs_sections(other_data, target_data)
                synced['generated'] = True
                synced.setdefault('module', module_name)
                wrt_yml(str(target), synced)
                print(f'[run_sim_ui] Synced {other.name} → {target.name}')
                return target

    # The waveform editor refuses to save input-waveform edits unless the spec
    # carries the generated:true marker. Make sure existing auto-generated specs
    # (which may predate that marker) are tagged so edits are not silently lost.
    if target.exists():
        data = rd_yml(str(target)) or {}
        needs_write = False
        if not data.get('generated', False):
            data['generated'] = True
            needs_write = True
        if data.get('module') != module_name:
            data['module'] = module_name
            needs_write = True
        if needs_write:
            wrt_yml(str(target), data)
            print(f'[run_sim_ui] Tagged specs as generated → {target}')
    return target


def _swift_paths() -> dict:
    """Resolve Swift toolchain paths the same way gen_verilog_tb.py does."""
    swift_cfg = (rd_yml(str(_SWIFT_CFG_PATH)) if _SWIFT_CFG_PATH.exists() else {}) or {}
    swift_iverilog_cfg = (
        rd_yml(str(_SWIFT_IVERILOG_CFG)) if _SWIFT_IVERILOG_CFG.exists() else {}
    ) or {}
    return {
        'dump_dir': swift_cfg.get('directories', {}).get(
            'dumpDir', str(local('/home/Dropbox/programming/Swift/TwosCmplt/Resources/DumpDir')) + '/'),
        'iverilog_specs': swift_iverilog_cfg.get('directories', {}).get(
            'specsLib', str(_IVERILOG_SPECS_DIR_SHARED) + '/'),
        'sim_runner': swift_cfg.get('fileNames', {}).get(
            'simRunner', str(local('/home/Dropbox/programming/Swift/TwosCmplt/.build/debug/SimRun'))),
    }


_VLOG_ERR_RE = re.compile(r'^(?P<file>/\S+?\.v):(?P<line>\d+):\s*(?P<msg>.*)$')
_VLOG_MOD_RE = re.compile(r'^\s*module\s+(\w+)')
_VLOG_INST_LINE_RE = re.compile(r'^\s*(\w+)\s*(?:#\s*\(.*?\)\s*\)\s*)?(\\?\S+)\s*\(')


from string import Template  # noqa: E402  explanation templates
_VLOG_PORT_RE = re.compile(r'^\s*(input|output|inout)\b\s*(?:wire|reg|logic)?\s*(?:\[[^\]]*\]\s*)?(.*?)[,;)]?\s*$')
_VLOG_WIRE_RE = re.compile(r'^\s*(wire|reg|logic)\b\s*(?:\[[^\]]*\]\s*)?([^;]*);')


def _declared_as(lines: list[str], start: int, end: int, name: str) -> list[str]:
    """Every declaration of `name` in the module on lines start..end (1-based): ports, wires and
    instance names, as words for an explanation (sim_error.yaml `uses`)."""
    cfg = _sim_error_text()['uses']
    out = []
    for l in lines[start - 1:end]:
        im = _VLOG_INST_LINE_RE.match(l)
        if im and im.group(1) not in _VERILOG_KEYWORDS and im.group(2) == name:
            out.append(Template(cfg['instance']).substitute(name=name, model=im.group(1)))
            continue
        for rx, key in ((_VLOG_PORT_RE, 'port'), (_VLOG_WIRE_RE, 'wire')):
            m = rx.match(l)
            if m and name in [n.strip() for n in m.group(2).split(',')]:
                out.append(Template(cfg[key]).substitute(name=name, kind=m.group(1)))
                break
    return out


def explain_verilog_error(msg: str, d: dict, lines: list[str], span: tuple[int, int]) -> str:
    """A plain explanation and fix for a known compiler message (sim_error.yaml `explain`), or ''."""
    for ex in _sim_error_text().get('explain', []):
        m = re.search(ex['match'], msg)
        if m:
            g = dict(d, **m.groupdict())
            if 'name' in g:
                uses = _declared_as(lines, span[0], span[1], g['name'])
                g['uses'] = ' and '.join(uses) if uses else g['name']
            return Template(ex['text']).safe_substitute(g)
    return ''


def locate_verilog_errors(errs: list[str]) -> list[str]:
    """For each 'file.v:N: message' compiler error, say where it is in the circuit: the module
    containing line N, the instance on it, the instance path from the top module of the file and
    the module's schematic (sim_error.yaml `location`). Lines that name no file are kept as they are."""
    from string import Template
    setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
    cfg = _sim_error_text()
    texts: dict[str, list[str]] = {}
    out = []
    for e in errs:
        m = _VLOG_ERR_RE.match(e.strip())
        if not m or not os.path.exists(m['file']):
            out.append(e)
            continue
        lines = texts.setdefault(m['file'], rd_file(m['file']).splitlines())
        n = int(m['line'])
        # every module's span, and the instances (type, name) inside it
        mods, cur = {}, None
        for i, l in enumerate(lines, 1):
            mm = _VLOG_MOD_RE.match(l)
            if mm:
                cur = mm.group(1)
                mods[cur] = {'start': i, 'insts': []}
                continue
            if cur and l.strip().startswith('endmodule'):
                mods[cur]['end'] = i
                cur = None
                continue
            im = _VLOG_INST_LINE_RE.match(l) if cur else None
            if im and im.group(1) not in _VERILOG_KEYWORDS:
                mods[cur]['insts'].append((im.group(1), im.group(2)))
        here = next((k for k, v in mods.items() if v['start'] <= n <= v.get('end', 10**9)), None)
        if here is None:
            out.append(e)
            continue
        im = _VLOG_INST_LINE_RE.match(lines[n - 1])
        # path from the top: climb through the module that places `here` (first placement found)
        path, mod = [], here
        for _ in range(len(mods)):
            parent = next(((k, nm) for k, v in mods.items() for t, nm in v['insts'] if t == mod), None)
            if parent is None:
                break
            path.insert(0, parent[1])
            mod = parent[0]
        path.insert(0, mod)
        if im and im.group(1) not in _VERILOG_KEYWORDS:
            path.append(im.group(2))
        schs = sorted(local(cfg['schematic_dirs']).glob(f'*/sch/{here}.sch'))
        sch = str(schs[0]) if schs else f'{here}.sch (not found)'
        d = dict(message=re.sub(r'^error:\s*', '', m['msg'].strip()), module=here, sch=sch, path=' → '.join(path))
        if im and im.group(1) not in _VERILOG_KEYWORDS:
            d.update(inst=im.group(2), model=im.group(1))
            loc = setTmplt(cfg['location'], d)
        else:
            loc = setTmplt(cfg['location_no_inst'], d)
        why = explain_verilog_error(d['message'], d, lines, (mods[here]['start'], mods[here].get('end', len(lines))))
        out.append(loc + ('\n' + why if why else ''))
    return out


_SCH_INST_RE = re.compile(r'^C \{([^}]+\.sym)\}\s+\S+\s+\S+\s+\S+\s+\S+\s+\{(.*)\}\s*$')
_SYM_INDEX: dict[str, Path] = {}


def _sym_model_and_pins(sym: Path) -> tuple[str, list[str], str]:
    """(template MODEL, pin bits in sim_pinnumber order, pin names as drawn) of an xschem symbol."""
    text = rd_file(str(sym))
    t = re.search(r'template="(.*?)"', text, re.S)
    m = re.search(r'\bMODEL=([\w$]+)', t.group(1)) if t else None
    pins = []
    for i, l in enumerate(text.splitlines()):
        b = re.match(r'^B 5 .*\{(.*)\}', l)
        if not b:
            continue
        name = re.search(r'\bname=(\S+)', b.group(1))
        num = re.search(r'\bsim_pinnumber=(\d+)', b.group(1))
        if name:
            pins.append((int(num.group(1)) if num else 10**6, i, name.group(1)))
    bits = []
    for _, _, name in sorted(pins):
        for part in name.split(','):
            r = re.match(r'^(\w+)\[(\d+):(\d+)\]$', part)
            if r:
                a, z = int(r[2]), int(r[3])
                step = 1 if z >= a else -1
                bits += [f'{r[1]}[{k}]' for k in range(a, z + step, step)]
            else:
                bits.append(part)
    return (m.group(1) if m else ''), bits, ' '.join(n for _, _, n in sorted(pins))


def _symbol_of_model(model: str, sym_root: Path) -> Path | None:
    """The std28_lib symbol whose template MODEL is `model` (index built once)."""
    if not _SYM_INDEX:
        for s in sorted(sym_root.glob('*/sym/*.sym')):
            try:
                mm = _sym_model_and_pins(s)[0]
            except Exception:
                continue
            if mm:
                _SYM_INDEX.setdefault(mm.upper(), s)
    return _SYM_INDEX.get(model.upper())


def fix_instance_models(netlist: Path) -> list[str]:
    """Correct instances whose own MODEL= (in the instantiation) names a model whose pins differ
    from the symbol they place: in `netlist` and in ver_lib/<module>.v, the instance gets the
    symbol's MODEL. Schematics are found from xschem's '// sch_path:' comments. Returns one
    explicit fix instruction per corrected instance (sim_error.yaml model_fix); [] if none."""
    from string import Template
    setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
    cfg = _sim_error_text()
    root = local(cfg['schematic_dirs'])
    text = rd_file(str(netlist))
    schs = dict((m[2], Path(m[1])) for m in re.finditer(
        r'^// sch_path:\s*(\S+)\s*\n(?:.*\n)*?module\s+(\w+)', text, re.M))
    msgs, fixes = [], []          # fixes: (module, instance, bad, good)
    for module, sch in schs.items():
        if not sch.exists():
            continue
        for line in rd_file(str(sch)).splitlines():
            c = _SCH_INST_RE.match(line)
            if not c:
                continue
            attrs = c.group(2)
            bad = re.search(r'\bMODEL=([\w$]+)', attrs)
            inst = re.search(r'\bname=([^\s}]+)', attrs)
            sym = root / c.group(1)
            if not bad or not inst or not sym.exists():
                continue
            good, good_pins, good_names = _sym_model_and_pins(sym)
            bad = bad.group(1)
            if not good or good.upper() == bad.upper():
                continue
            other = _symbol_of_model(bad, root)
            bad_pins, bad_names = _sym_model_and_pins(other)[1:] if other else (None, '')
            if bad_pins == good_pins:
                continue          # same pins: a deliberate variant, left alone
            fixes.append((module, inst.group(1), bad, good))
            msgs.append(setTmplt(cfg['model_fix'], dict(
                sch=sch, cell=module, inst=inst.group(1), bad=bad, good=good,
                sym=c.group(1), good_pins=good_names,
                bad_pins=bad_names if bad_pins else '(no symbol has this MODEL)')))
    if not fixes:
        return []

    def patch(t: str, module: str, inst: str, bad: str, good: str) -> str:
        span = re.search(rf'^module\s+{re.escape(module)}\b.*?^endmodule', t, re.M | re.S)
        if not span:
            return t
        body = re.sub(rf'^(\s*){re.escape(bad)}(\s*(?:#\s*\(.*?\)\s*\)\s*)?{re.escape(inst)}\s*\()',
                      rf'\g<1>{good}\g<2>', span.group(0), flags=re.M)
        return t[:span.start()] + body + t[span.end():]

    for module, inst, bad, good in fixes:
        text = patch(text, module, inst, bad, good)
    netlist.write_text(text)
    for module in {f[0] for f in fixes}:
        v = local(cfg['ver_lib']) / f'{module}.v'
        if v.exists():
            t = rd_file(str(v))
            for m, inst, bad, good in fixes:
                if m == module:
                    t = patch(t, m, inst, bad, good)
            mode = v.stat().st_mode          # ver_lib files are read-only: keep that
            v.chmod(mode | 0o200)
            try:
                v.write_text(t)
            finally:
                v.chmod(mode)
    return msgs
