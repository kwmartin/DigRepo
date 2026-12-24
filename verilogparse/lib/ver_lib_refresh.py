"""Keep schematic-derived ver_lib/<Module>.v files in step with their schematics.

ver_lib/ holds two kinds of per-module Verilog file:

  * cells split from the aggregate library lib/std28_lib/diglib28_vl.v --
    module_index.update_aggregate_libraries() re-splits these whenever the
    aggregate's content hash changes;
  * cells whose symbol sets verilog_netlist=true (MTCH4, CNTRM8, CLA8, ...)
    -- xschem expands their schematic into a Verilog module, and
    lib/utils.write_modules() splits it out of whatever netlist it appeared in.

Before this module existed, nothing ever compared the second kind against
its schematic: ver_lib/X.v was only rewritten as a side effect of
netlisting some top level that contained X, so an edit to X.sch was
invisible until that happened (and never, if no current top used X).

write_modules() now records where each such module came from in a short
header at the top of the file:

    `include "TECH_DIG.inc"

    // sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/MTCH4.sch
    // sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/MTCH4.sym

scan()    reads those headers (or, for files written before headers existed,
          looks the cell up as <Module>.sym with verilog_netlist=true under
          lib/std28_lib/) and reports every module whose schematic or symbol
          is newer than its ver_lib file and has other contents than recorded
          when that file was current (.cache/ver_lib_sources.json).
refresh() re-netlists the stale (or named) schematics with batch xschem and
          splits the result back into ver_lib with write_modules().

A cell is netlisted through a one-instance wrapper of its symbol, so its
port order matches what parents instantiate (top-level netlisting would use
the schematic's pin order instead). verilog_primitive=true cells, and
header-less files that aren't xschem netlister output, are hand-written
models and are never refreshed.

module_index.update_aggregate_libraries() calls refresh() before it rebuilds
anything, so run_sim_ui.py picks up schematic edits on its own. By hand:

    vy lib/module_index.py stale              # list stale / orphaned cells
    vy lib/module_index.py refresh            # re-netlist every stale cell
    vy lib/module_index.py refresh MTCH4      # force one (or several) cells
    vy run_sim_ui.py --refresh-verilog MTCH4  # same, from SimLib
"""

import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from string import Template

_script_dir = os.path.dirname(os.path.realpath(__file__))
if 'glbls' not in sys.modules:
    _spec = importlib.util.spec_from_file_location(
        'glbls', os.path.join(_script_dir, 'glbls.py'))
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules['glbls'] = _mod
    _spec.loader.exec_module(_mod)

try:
    import lib.glbls as glbls
except ModuleNotFoundError:
    import glbls as glbls

try:
    from lib.utils import write_modules, read_provenance
except ModuleNotFoundError:
    from utils import write_modules, read_provenance

XSCHEMRC     = Path('~/.xschem/xschemrc').expanduser()
NETLIST_DIR  = Path('~/.xschem/simulations/ver_lib_refresh').expanduser()
_SYM_ROOTS   = [Path(glbls.std28_lib)]          # fallback search for header-less files
_MOD_NAME_RE = re.compile(r'\bmodule\s+([A-Za-z_][A-Za-z0-9_$]*)\b')
_VNETLIST_RE = re.compile(r'^\s*verilog_netlist\s*=\s*true\b', re.MULTILINE)
_VPRIM_RE    = re.compile(r'^\s*verilog_primitive\s*=\s*true\b', re.MULTILINE)
# Body shape xschem's Verilog netlister always emits ("(" alone on a line,
# then ANSI "input wire ..." ports). Hand-written models use the
# "module X ... (A,B,...);  input A,B;" style instead.
_XSCHEM_BODY_RE = re.compile(r'^\(\s*\n\s*(?:input|output|inout)\s+wire\b', re.MULTILINE)


# ── where a ver_lib module came from ─────────────────────────────────────────

def aggregate_modules() -> set[str]:
    """Module names defined in the aggregate library (diglib28_vl.v)."""
    agg = Path(getattr(glbls, 'libFile', '') or '')
    if not agg.is_file():
        return set()
    return set(_MOD_NAME_RE.findall(glbls.rd_file(str(agg))))


_netlisted_syms: dict[str, Path] | None = None
_primitive_syms: set[str] = set()


def _walk_syms() -> None:
    """Walk the std28_lib tree once per process: record every symbol with
    verilog_netlist=true, and every symbol with verilog_primitive=true."""
    global _netlisted_syms
    if _netlisted_syms is not None:
        return
    _netlisted_syms = {}
    for root in _SYM_ROOTS:
        for sym in root.rglob('*.sym'):
            try:
                text = glbls.rd_file(str(sym))
            except (OSError, UnicodeDecodeError):
                continue
            if _VPRIM_RE.search(text):
                _primitive_syms.add(sym.stem)
            if _VNETLIST_RE.search(text):
                _netlisted_syms.setdefault(sym.stem, sym)


def is_primitive(name: str) -> bool:
    """True if <name>.sym sets verilog_primitive=true: xschem never expands
    it, and its ver_lib/<name>.v is a hand-written model -- never refreshed."""
    _walk_syms()
    return name in _primitive_syms


def looks_netlisted(vfile: Path) -> bool:
    """True if vfile's body has the shape xschem's netlister emits."""
    try:
        return bool(_XSCHEM_BODY_RE.search(glbls.rd_file(str(vfile))))
    except (OSError, UnicodeDecodeError):
        return False


def _find_netlisted_sym(name: str) -> Path | None:
    """<name>.sym under the std28_lib tree whose K-block sets
    verilog_netlist=true and NOT verilog_primitive=true -- i.e. a cell xschem
    expands from its schematic inside a parent."""
    _walk_syms()
    return None if name in _primitive_syms else _netlisted_syms.get(name)


def _sch_for_sym(sym: Path) -> Path:
    """xschem keeps sym/ and sch/ side by side; same rule as run_sim_ui."""
    sch = Path(str(sym).replace('/sym/', '/sch/')).with_suffix('.sch')
    return sch if sch.exists() else sym.with_suffix('.sch')


def sources_for(name: str, vfile: Path | None = None) -> dict:
    """{'sch': Path, 'sym': Path | None, 'how': 'header' | 'lookup'} for a
    schematic-derived module, or {} if it isn't one.

    Never treated as schematic-derived (so never overwritten):
      * verilog_primitive=true cells -- hand-written behavioural models;
      * header-less files whose body is not xschem netlister output -- also
        hand-written (e.g. KM_SLTCH), whatever their symbol says.
    """
    if is_primitive(name):
        return {}
    if vfile is not None:
        prov = read_provenance(vfile)
        if 'sch_path' in prov:
            sym = prov.get('sym_path')
            if sym is None:
                # xschem writes no sym_path for the schematic it was asked to
                # netlist (only for expanded children); use the sym/ sibling.
                cand = Path(str(prov['sch_path']).replace('/sch/', '/sym/')).with_suffix('.sym')
                sym = cand if cand.exists() else None
            return {'sch': prov['sch_path'], 'sym': sym, 'how': 'header'}
    if vfile is not None and vfile.exists() and not looks_netlisted(vfile):
        return {}
    sym = _find_netlisted_sym(name)
    if sym is None:
        return {}
    return {'sch': _sch_for_sym(sym), 'sym': sym, 'how': 'lookup'}


# ── staleness ────────────────────────────────────────────────────────────────

def _ver_lib_files(ver_lib: Path) -> dict[str, Path]:
    """{module_name: ver_lib/<module_name>.v} -- skips parse intermediates
    (__*.v) and backups."""
    out = {}
    for vf in sorted(ver_lib.glob('*.v')):
        if not vf.name.startswith('__'):
            out[vf.stem] = vf
    return out


# What each ver_lib file was made from: {module: {'v'|'sch'|'sym': [mtime_ns, sha256]}}. A git merge or an edit undone
# gives a schematic a newer date with the same contents; such a cell is current (designer, 2026-12-23).
_SOURCES_FILE = Path(__file__).resolve().parent.parent / '.cache' / 'ver_lib_sources.json'


def _read_sources() -> dict:
    try:
        data = json.loads(_SOURCES_FILE.read_text())
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _stamp(path: Path | None, old: list | None = None) -> list | None:
    """[mtime_ns, sha256] of a file; the hash is taken from `old` while the date is the same."""
    try:
        t = path.stat().st_mtime_ns
        return list(old) if old and old[0] == t else [t, hashlib.sha256(path.read_bytes()).hexdigest()]
    except (OSError, AttributeError):
        return None


def _stamps(e: dict, old: dict | None = None) -> dict:
    old = old or {}
    return {k: _stamp(p, old.get(k)) for k, p in (('v', e['vfile']), ('sch', e['sch']), ('sym', e['sym']))}


def _same_contents(e: dict, rec: dict | None) -> bool:
    """True if the ver_lib file, its schematic and its symbol have the contents recorded when it was current."""
    now = _stamps(e, rec) if rec else {}
    return bool(rec) and all((now[k] or [0, None])[1] == (rec.get(k) or [0, None])[1] for k in now)


def _record_sources(entries) -> None:
    """Record the contents of cells that are current now."""
    data, new = _read_sources(), {}
    for e in entries:
        key = str(e['vfile'])
        s = _stamps(e, data.get(key))
        if s != data.get(key):
            new[key] = s
    if new:
        data.update(new)
        try:
            _SOURCES_FILE.parent.mkdir(exist_ok=True)
            tmp = _SOURCES_FILE.with_suffix(f'.{os.getpid()}.tmp')
            tmp.write_text(json.dumps(data, indent=0, sort_keys=True))
            os.replace(tmp, _SOURCES_FILE)
        except OSError:
            pass


_FIRST_WORD_RE = re.compile(r'^[ \t]*([A-Za-z_][A-Za-z0-9_$]*)', re.MULTILINE)


def reached(roots, ver_lib: Path) -> set[str]:
    """The ver_lib modules that `roots` contain, at any depth, themselves included."""
    files = _ver_lib_files(ver_lib)
    seen, todo = set(), [r for r in roots if r in files]
    while todo:
        name = todo.pop()
        if name not in seen:
            seen.add(name)
            todo.extend(w for w in set(_FIRST_WORD_RE.findall(glbls.rd_file(str(files[name])))) if w in files)
    return seen


def scan(ver_lib: str | Path | None = None, names=None) -> list[dict]:
    """Check schematic-derived ver_lib modules against their sources.

    Returns one dict per schematic-derived module:
      {'name', 'vfile', 'sch', 'sym', 'how',
       'status': 'current' | 'stale' | 'no_sch', 'reason'}
    Aggregate (diglib28_vl.v) cells and other modules with no schematic
    source are not listed. `names` limits the check to those modules.
    """
    ver_lib = Path(ver_lib or glbls.ver_lib)
    files = _ver_lib_files(ver_lib)
    skip = aggregate_modules()
    wanted = set(names) if names else None
    report, sources = [], _read_sources()
    for name, vf in files.items():
        if name in skip or (wanted is not None and name not in wanted):
            continue
        src = sources_for(name, vf)
        if not src:
            continue
        sch, sym = src['sch'], src['sym']
        entry = {'name': name, 'vfile': vf, 'sch': sch, 'sym': sym,
                 'how': src['how']}
        if not sch.exists():
            if src['how'] == 'lookup':
                continue      # symbol-only cell (CAP, RES, ...): nothing to netlist
            entry.update(status='no_sch', reason=f'schematic no longer exists: {sch}')
        else:
            v_mtime = vf.stat().st_mtime
            newer = [p.name for p in (sch, sym)
                     if p is not None and p.exists() and p.stat().st_mtime > v_mtime]
            if newer and not _same_contents(entry, sources.get(str(vf))):
                entry.update(status='stale',
                             reason=f'{", ".join(newer)} newer than {vf.name}')
            else:
                entry.update(status='current', reason='up to date')
        report.append(entry)
    return report


# ── refresh ──────────────────────────────────────────────────────────────────

def netlist_schematic(sch: Path, out_dir: Path = NETLIST_DIR) -> Path | None:
    """Batch-netlist one schematic to Verilog (same xschem call run_sim_ui's
    gen_verilog_netlist() uses). Returns the .v path or None."""
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / (sch.stem + '.v')
    if out.exists():
        out.unlink()                      # never mistake an old netlist for a new one
    cmd = ['xschem', '--rcfile', str(XSCHEMRC),
           '--tcl', f'set netlist_type verilog; set netlist_dir {out_dir}',
           '-b', '-x', '-q', '-n', str(sch)]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    except (subprocess.SubprocessError, OSError) as exc:
        print(f'[ver_lib] xschem failed for {sch.name}: {exc}')
        return None
    if out.exists():
        return out
    print(f'[ver_lib] xschem produced no netlist for {sch} '
          f'(exit {result.returncode}) {result.stderr.strip()[:300]}')
    return None


# A cell's module port order depends on how xschem reaches it: expanded
# inside a parent it follows the cell's SYMBOL pin order; netlisted as the
# top level it follows the SCHEMATIC's ipin/opin order instead. ver_lib must
# hold the former (that is what every parent's netlist instantiates), so a
# verilog_netlist=true cell is netlisted through a one-instance wrapper
# schematic, and the wrapper's own module is dropped before splitting.
_WRAP_PREFIX = 'VLRWRAP_'
_WRAP_SCH_TMPLT = """v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
C {$sym} 0 0 0 0 {name=x1}
"""
setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)


def netlist_as_instance(name: str, sym: Path, out_dir: Path = NETLIST_DIR) -> Path | None:
    """Netlist cell `name` the way a parent sees it: write a wrapper schematic
    holding one instance of `sym`, netlist that, and return a .v with the
    wrapper module removed (so only `name` and anything it expands remain)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    wrap_sch = out_dir / f'{_WRAP_PREFIX}{name}.sch'
    glbls.wrt_file(str(wrap_sch), setTmplt(_WRAP_SCH_TMPLT, {'sym': str(sym)}))
    raw = netlist_schematic(wrap_sch, out_dir)
    if raw is None:
        return None
    text = re.sub(rf'^[^\n]*sch_path:[^\n]*{_WRAP_PREFIX}{name}\.sch[^\n]*\n', '',
                  glbls.rd_file(str(raw)), flags=re.MULTILINE)
    text = re.sub(rf'\bmodule\s+{_WRAP_PREFIX}{name}\b.*?\bendmodule\b', '',
                  text, count=1, flags=re.DOTALL)
    out = out_dir / f'{name}.v'
    glbls.wrt_file(str(out), text)
    return out


def _split_into_ver_lib(netlist: Path, ver_lib: Path) -> list[str]:
    """write_modules() + the same post-processing run_sim_ui applies to a DUT
    netlist (bus-array power pins, `parameter circuit` defaults)."""
    root = str(Path(_script_dir).parent)              # verilogParse/
    if root not in sys.path:
        sys.path.insert(0, root)
    from lib.verilog_fixups import fix_array_power_pins, fix_row_bus_ports   # only importable as lib.*
    text = fix_array_power_pins(fix_row_bus_ports(glbls.rd_file(str(netlist))))
    written = write_modules(text, str(ver_lib))
    try:
        import circuit_defaults
        circuit_defaults.apply_circuit_defaults(written)
    except Exception as exc:                          # same policy as run_sim_ui
        print(f'[ver_lib] WARNING: circuit-default pass failed: {exc}')
    return written


def refresh(names=None, ver_lib: str | Path | None = None,
            quiet_if_none: bool = True, roots=None) -> dict:
    """Re-netlist schematic-derived modules into ver_lib.

    names=None -> every module scan() reports as stale.
    roots=[top, ...] (run_sim_ui) -> of those, only the ones these tops contain, looked for again after each pass
                   because a new netlist can contain other cells. The others are counted in one line and refreshed when
                   a test bench uses them: after a commit that touched every symbol, all 457 cells were netlisted one
                   by one at the start of one test bench (87 s, no netlist changed; 2026-12-23).
    names=[...] -> exactly those modules, stale or not (a name not yet in
                   ver_lib is looked up as <name>.sym with verilog_netlist=true).
    Returns {'ok': [...], 'fail': [...], 'no_sch': [...]}.
    """
    ver_lib = Path(ver_lib or glbls.ver_lib)
    ok, fail, no_sch = [], [], []

    if roots is not None and not names:
        tried = set()
        while True:
            report = scan(ver_lib)
            wanted = reached(roots, ver_lib)
            stale = [e['name'] for e in report if e['status'] == 'stale']
            todo = [n for n in stale if n in wanted and n not in tried]
            if not todo:
                break
            tried |= set(todo)
            why = {e['name']: e['reason'] for e in report}
            res = _refresh_cells([(e['name'], e['sch'], why[e['name']]) for e in report if e['name'] in todo], ver_lib)
            ok += res['ok']
            fail += res['fail']
        _record_sources([e for e in report if e['status'] == 'current' and e['name'] in wanted])
        left = len([n for n in stale if n not in wanted])
        if left:
            print(f'[ver_lib] {left} cell(s) with a changed schematic are not used by this test bench -- left alone')
        return {'ok': ok, 'fail': fail, 'no_sch': no_sch}

    if names:
        files = _ver_lib_files(ver_lib)
        todo = []
        for name in names:
            src = sources_for(name, files.get(name))
            if not src or not src['sch'].exists():
                why = ('hand-written model (verilog_primitive=true) -- not overwritten'
                       if is_primitive(name) else
                       'hand-written model -- not overwritten'
                       if name in files and not looks_netlisted(files[name]) else
                       f'no schematic found (not a verilog_netlist=true cell under '
                       f'{_SYM_ROOTS[0]})')
                print(f'[ver_lib] {name}: {why}')
                no_sch.append(name)
                continue
            todo.append((name, src['sch'], 'requested'))
    else:
        report = scan(ver_lib)
        todo = [(e['name'], e['sch'], e['reason'])
                for e in report if e['status'] == 'stale']
        if not todo:
            if not quiet_if_none:
                print('[ver_lib] All schematic-derived modules are current.')
            return {'ok': ok, 'fail': fail, 'no_sch': no_sch}

    res = _refresh_cells(todo, ver_lib)
    _record_sources([e for e in scan(ver_lib, res['ok']) if e['status'] == 'current'] if res['ok'] else [])
    return {**res, 'no_sch': no_sch}


def _refresh_cells(todo, ver_lib: Path) -> dict:
    """Netlist the cells of todo = [(name, schematic, reason)], several at a time, then split the netlists into
    ver_lib one by one in the given order (a netlist also holds the cells it contains)."""
    ok, fail = [], []
    netlists, jobs = {}, []                         # one netlist per source
    for name, sch, why in todo:
        # verilog_netlist=true cells: netlist through their symbol, so the
        # port order matches what a parent instantiates. Anything else in
        # ver_lib with a sch_path header (a testbench top such as TST_CNTRM8)
        # was itself netlisted as a top level: keep doing that.
        sym = _find_netlisted_sym(name)
        key = sym if sym is not None else sch
        how = f'via {sym.name}' if sym is not None else f'{sch.name} as top level'
        print(f'[ver_lib] {name}: {why} -- re-netlisting {how}')
        jobs.append((name, sch, key))
        netlists.setdefault(key, (name, sym, sch))
    with ThreadPoolExecutor(max_workers=min(8, max(1, (os.cpu_count() or 2) // 2))) as pool:
        got = dict(zip(netlists, pool.map(lambda j: netlist_as_instance(j[0], j[1]) if j[1] is not None
                                          else netlist_schematic(j[2]), netlists.values())))
    done = {}
    for name, sch, key in jobs:
        if key not in done:
            done[key] = _split_into_ver_lib(got[key], ver_lib) if got[key] else None
        written = done[key]
        if written and any(Path(w).stem == name for w in written):
            ok.append(name)
        else:
            print(f'[ver_lib] {name}: refresh FAILED (netlist of {sch.name} '
                  f'did not contain module {name})')
            fail.append(name)

    if ok:
        print(f'[ver_lib] Refreshed {len(ok)} module(s): {", ".join(ok)}')
    return {'ok': ok, 'fail': fail}
