"""Module registry for the verilog → unl pipeline.

Scans every .v file in glbls.vrlg_drctrys, extracts module names, and
tracks whether each module's pipeline output is current.

Index file: glbls.twos_cmplt_dir/module_index.yml  (same dir as pipeline_deps.yml)

Format
------
generated: "2026-06-05T12:00:00+00:00"
modules:
    <ModuleName>:
        directory: <path relative to XSCHEM_BASE>
        file_name: <Module.v>
        clean: true | false
        stale_reason: "..."    # present only when not clean
duplicates:
    - <ModuleName>             # no unique canonical <ModuleName>.v source file

Public API
----------
build_index()                    -> dict  (scans dirs, writes INDEX_FILE)
read_index(force_rebuild=False)  -> dict  (reads; rebuilds if stale/missing)
module_info(name)                -> dict | None
run_pipeline_for_module(name)    -> 'success' | 'fail'
ensure_clean(name)               -> 'already_clean' | 'success' | 'fail'
update_all(roots=None)           -> tallies; roots limits the rebuild to modules
                                    those tops reach (others reported as orphans)
update_aggregate_libraries(roots=None)
                                 -> re-netlist stale schematic cells
                                    (ver_lib_refresh.refresh), re-split
                                    diglib28_vl.v if changed, then update_all
"""

import hashlib
import importlib.util
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

# ── bootstrap glbls (same pattern as deps.py) ────────────────────────────────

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

from glbls import rd_file, wrt_yml, rd_yml

try:
    import lib.deps as deps_mod
except ModuleNotFoundError:
    import deps as deps_mod
DEP_FILE, read_deps, is_stale, write_dep_entry = (
    deps_mod.DEP_FILE, deps_mod.read_deps, deps_mod.is_stale, deps_mod.write_dep_entry)

try:
    from lib.utils import separate_modules
except ModuleNotFoundError:
    from utils import separate_modules

try:
    import lib.ver_lib_refresh as ver_lib_refresh
except ModuleNotFoundError:
    import ver_lib_refresh

# ── constants ─────────────────────────────────────────────────────────────────

INDEX_FILE   = glbls.twos_cmplt_dir + 'module_index.yml'
_XSCHEM_BASE = Path(glbls.XSCHEM_BASE)
_PROJECT_DIR = Path(glbls.INSTALL_DIR)   # verilogParse root (where pipeline scripts live)

_MOD_NAME_RE = re.compile(r'\bmodule\s+([A-Za-z_][A-Za-z0-9_$]*)\b')


# ── internal helpers ──────────────────────────────────────────────────────────

def _rel_dir(abs_dir: Path) -> str:
    """Return path relative to XSCHEM_BASE, or absolute if outside it."""
    try:
        return str(abs_dir.relative_to(_XSCHEM_BASE))
    except ValueError:
        return str(abs_dir)


_FIRST_WORD_RE = re.compile(r'^[ \t]*([A-Za-z_][A-Za-z0-9_$]*)', re.MULTILINE)


def _module_refs(verilog_path: Path, known: set[str], own: str) -> set[str]:
    """Modules instantiated in a .v file: any statement whose first word is
    a known module name (instances start a line in xschem netlists and in
    the hand-written cells)."""
    try:
        text = rd_file(str(verilog_path))
    except OSError:
        return set()
    return {w for w in _FIRST_WORD_RE.findall(text) if w in known and w != own}


def ignored_modules(index: dict) -> set[str]:
    """Indexed modules of designs the designer marked `ignore: true` in
    SimLib's PowerConfig/cell_exemptions.yml (obsolete designs such as
    JK_FF_R_4X2): the cell, its model DG_<cell> and its testbench TST_<cell>.
    Not rebuilt by a full update nor reported as not clean or orphaned."""
    try:
        data = rd_yml(glbls.cell_exemptions_file) or {}
    except OSError:
        return set()
    cells = {str(k) for k, v in data.items() if isinstance(v, dict) and v.get('ignore') is True}
    return {n for n in index.get('modules', {})
            if any(n == p + c for c in cells for p in ('', 'DG_', 'TST_'))}


def reachable_modules(roots, index: dict) -> set[str]:
    """roots plus every module they instantiate, transitively, resolved
    through the index's canonical source files."""
    mods  = index.get('modules', {})
    known = set(mods)
    seen, todo = set(), [r for r in roots if r in known]
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        seen.add(name)
        vf = _verilog_path_for(mods[name])
        if vf is not None:
            todo.extend(_module_refs(vf, known, name) - seen)
    return seen


def _extract_modules_from_file(verilog_path: Path) -> list[str]:
    """Return all module names declared in a .v file."""
    try:
        text = rd_file(str(verilog_path))
    except OSError:
        return []
    return _MOD_NAME_RE.findall(text)


def _scan_verilog_dirs() -> tuple[dict, list]:
    """Scan all vrlg_drctrys and return (registry, duplicates).

    registry  : {module_name: {'directory': rel_dir, 'file_name': basename}}
                 When a module is defined in several files (e.g. a combined
                 library file like diglib28_vl.v plus per-module files), the
                 file named exactly <ModuleName>.v wins — per-module files
                 are the canonical pipeline sources.
    duplicates: sorted list of names with no unique canonical source file
                 (zero or more than one <ModuleName>.v among the definitions).
    """
    seen: dict[str, list[tuple[str, str]]] = {}   # name -> [(dir_rel, file_name)]

    for vdir in glbls.vrlg_drctrys:
        vdir_path = Path(vdir)
        if not vdir_path.is_dir():
            continue
        for vfile in sorted(vdir_path.glob('*.v')):
            # Skip preprocessed intermediates left behind by parse_verilog.py
            # (e.g. __*_vpp.v).  They share module names with the source file
            # and their stems do not match parse_verilog's output naming.
            if vfile.name.startswith('__'):
                continue
            dir_rel   = _rel_dir(vdir_path)
            file_name = vfile.name
            for mod_name in dict.fromkeys(_extract_modules_from_file(vfile)):
                seen.setdefault(mod_name, []).append((dir_rel, file_name))

    duplicates: set[str] = set()
    registry: dict = {}
    for name, entries in seen.items():
        canonical = [e for e in entries if Path(e[1]).stem == name]
        if canonical:
            if len(canonical) > 1:
                duplicates.add(name)
        elif len(entries) > 1:
            duplicates.add(name)
        chosen = canonical[0] if canonical else entries[0]
        registry[name] = {'directory': chosen[0], 'file_name': chosen[1]}

    registry = {name: registry[name] for name in sorted(registry)}
    return registry, sorted(duplicates)


def _verilog_path_for(info: dict) -> Path | None:
    """Reconstruct the absolute verilog source path from an index entry."""
    try:
        return _XSCHEM_BASE / info['directory'] / info['file_name']
    except (KeyError, TypeError):
        return None


def _retired_source(path: str | None) -> bool:
    """True if a source path recorded in pipeline_deps.yml is in no directory
    the pipeline reads now: not a verilog source directory, not glbls.sim_dir,
    and not a top level's own netlist (<project>/verilog/<top>.v).

    Such a copy never changes, so judging staleness by it keeps an old
    CircuitLib entry for good (2026-10-28: DG_DLUX_7X2 recorded at the retired
    ~/.xschem/ver_lib, built 2026-10-15 without STATE/CLKB; Swift's power came
    out at half iVerilog's).
    """
    if not path:
        return False
    parent = Path(path).resolve().parent
    live = {Path(d).resolve() for d in [*glbls.vrlg_drctrys, glbls.sim_dir]}
    return parent not in live and parent.name != 'verilog'


def _pipeline_files(module_name: str, file_stem: str | None = None) -> dict[str, Path]:
    # The .ast file is named after the *source file* stem, not the module name,
    # because parse_verilog uses Path(verilog_file).stem as the output name.
    ast_stem = file_stem if file_stem else module_name
    return {
        'ast':         Path(glbls.ast_modules) / (ast_stem + '.ast'),
        'mod':         Path(glbls.mod_modules) / (module_name + '.mod'),
        'circuit_lib': Path(glbls.twos_cmplt_dir) / (module_name + '.yml'),
        'unl':         Path(glbls.libDrctry) / (module_name + '.unl'),
    }


def _is_clean(module_name: str, deps: dict, file_stem: str | None = None,
              verilog_file: Path | None = None) -> tuple[bool, str]:
    """Return (clean, reason).

    Clean means all pipeline output files exist and the module is not stale.
    If the module is not yet in deps, this ACTUALLY checks whether every
    pipeline output is newer than the verilog source (as documented) --
    previously this branch unconditionally returned True without comparing
    anything, so any module that had never been through write_dep_entry()
    even once (confirmed live for DG_TDR_6X2, a library primitive whose
    CircuitLib entry predates pipeline_deps.yml tracking) was permanently
    reported clean no matter how many times its source changed. Treating an
    unlocatable source as stale (rather than clean) means a module gets
    processed -- and thereby becomes properly tracked -- the first time this
    runs, instead of silently never being checked again.
    """
    files = _pipeline_files(module_name, file_stem)

    missing = [label for label, p in files.items() if not p.exists()]
    if missing:
        return False, f'missing: {", ".join(missing)}'

    entry = (deps.get('modules') or {}).get(module_name)
    if entry is not None:
        # The recorded source decides, unless it is a retired copy: then the
        # index's file does (a top's netlist and its ver_lib split differ by
        # design, so the index's file can't decide for every module).
        live = verilog_file if _retired_source(entry.get('verilog')) else None
        stale, reason = is_stale(module_name, entry, live)
        if stale:
            return False, reason
        return True, 'up to date'

    if verilog_file is None or not verilog_file.exists():
        return False, 'not in deps, verilog source not found for comparison'
    stale, reason = is_stale(module_name, {'verilog': str(verilog_file)}, verilog_file)
    return (not stale), (reason if stale else 'up to date (not in deps)')


def _index_mtime() -> float | None:
    try:
        return Path(INDEX_FILE).stat().st_mtime
    except OSError:
        return None


def _any_verilog_newer_than(mtime: float) -> bool:
    """Return True if any .v file in vrlg_drctrys is newer than mtime."""
    for vdir in glbls.vrlg_drctrys:
        vdir_path = Path(vdir)
        if not vdir_path.is_dir():
            continue
        for vfile in vdir_path.glob('*.v'):
            try:
                if vfile.stat().st_mtime > mtime:
                    return True
            except OSError:
                pass
    return False


def _run_pipeline_steps(verilog_file: str, module_name: str, deps=None):
    """Run parse_verilog → parse_ast → parse_mod for one module -- only the
    steps whose fingerprint or outputs changed (deps.run_needed_steps).

    Raises RuntimeError on any step failure.
    """
    cwd = str(_PROJECT_DIR)

    def run(cmd, label):
        print(f'[module_index] {label}...')
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)
        if result.stdout.strip():
            print(result.stdout.rstrip())
        if result.returncode != 0:
            print(result.stderr.rstrip())
            raise RuntimeError(f'{label} failed (exit {result.returncode})')
        print(f'[module_index] {label} OK')

    deps_mod.run_needed_steps(module_name, verilog_file, run)
    write_dep_entry(module_name, verilog_file, deps)


def _children_first(names, index: dict) -> list[str]:
    """`names` ordered so every module comes after the modules it instantiates:
    a parent's mod step reads its cells' .mod files."""
    mods = index.get('modules', {})
    known, wanted = set(mods), set(names)
    out, seen = [], set()

    def visit(name, stack=()):
        if name in seen or name in stack:
            return
        vf = _verilog_path_for(mods[name])
        for child in sorted(_module_refs(vf, known, name)) if vf is not None else []:
            visit(child, stack + (name,))
        seen.add(name)
        if name in wanted:
            out.append(name)

    for name in sorted(wanted):
        if name in mods:
            visit(name)
    return out


def migrate_steps() -> dict:
    """One-time (2026-11-19): record step fingerprints, without rebuilding, for
    models the old check called clean -- built by the current parser scripts from
    the current .v -- and built after the last change to any file they include.
    Every other model gets its fingerprints the next time it is built."""
    index = read_index()
    deps = read_deps()
    have = deps_mod.read_steps()
    done, left = [], []
    scripts = deps_mod._parser_scripts_hash()
    for name, info in sorted(index.get('modules', {}).items()):
        entry = deps['modules'].get(name)
        vf = _verilog_path_for(info)
        if name in have:
            continue
        files = deps_mod.step_files(name, vf) if vf else {}
        outs = [files[l] for l in ('ast', 'mod', 'circuit_lib', 'unl')] if files else []
        ok = (entry is not None and vf is not None and vf.exists()
              and (entry.get('hashes') or {}).get('scripts') == scripts
              and deps_mod._file_hash(str(vf)) == (entry.get('hashes') or {}).get('verilog')
              and all(Path(o).exists() for o in outs))
        if ok:
            inc = [p.stat().st_mtime for p in deps_mod.includes(vf).values() if p is not None]
            # (the .v is compared by content above: netlisting rewrites it unchanged)
            ok = min(Path(o).stat().st_mtime for o in outs) > max(inc, default=0)
        if ok:
            deps_mod.record_steps(name, vf)
            done.append(name)
        else:
            left.append(name)
    print(f'[module_index] step fingerprints recorded for {len(done)} model(s) built by the '
          f'current scripts; {len(left)} will get them when next built.')
    return {'recorded': done, 'left': left}


# ── public API ────────────────────────────────────────────────────────────────

def build_index() -> dict:
    """Scan all vrlg_drctrys, compute pipeline cleanliness, write INDEX_FILE.

    Returns the index dict.
    """
    print('[module_index] Scanning verilog source directories...')
    registry, duplicates = _scan_verilog_dirs()

    deps = read_deps()
    modules_out: dict = {}
    for name, info in registry.items():
        file_stem = Path(info['file_name']).stem
        clean, reason = _is_clean(name, deps, file_stem, _verilog_path_for(info))
        entry: dict = {
            'directory': info['directory'],
            'file_name': info['file_name'],
            'clean':     clean,
        }
        if not clean:
            entry['stale_reason'] = reason
        modules_out[name] = entry

    index = {
        'generated': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'modules':   modules_out,
    }
    if duplicates:
        index['duplicates'] = duplicates

    wrt_yml(INDEX_FILE, index)
    n_clean = sum(1 for e in modules_out.values() if e['clean'])
    print(f'[module_index] {len(modules_out)} modules indexed, '
          f'{n_clean} clean, {len(modules_out) - n_clean} not clean.')
    if duplicates:
        print(f'[module_index] WARNING: {len(duplicates)} duplicate module name(s): '
              + ', '.join(duplicates))
    return index


def read_index(force_rebuild: bool = False) -> dict:
    """Return the module index, rebuilding it if stale or missing.

    The index is considered stale if any .v file in vrlg_drctrys has been
    modified after the index was last written.
    """
    if not force_rebuild:
        mtime = _index_mtime()
        if mtime is not None and not _any_verilog_newer_than(mtime):
            data = rd_yml(INDEX_FILE)
            if data and 'modules' in data:
                return data

    return build_index()


def module_info(name: str) -> dict | None:
    """Return the index entry for a module, or None if not found."""
    index = read_index()
    return index.get('modules', {}).get(name)


def check_all(verbose: bool = False) -> list[tuple[str, str]]:
    """Return a list of (module_name, stale_reason) for every not-clean module.

    If verbose=True, also prints a summary table.
    """
    index = read_index()
    skip = ignored_modules(index)
    not_clean = [
        (name, entry.get('stale_reason', 'not clean'))
        for name, entry in index.get('modules', {}).items()
        if not entry.get('clean') and name not in skip
    ]
    if verbose:
        modules = index.get('modules', {})
        total   = len(modules)
        n_clean = total - len(not_clean)
        print(f'[module_index] {n_clean}/{total} modules clean.')
        for name, reason in sorted(not_clean):
            info = modules[name]
            print(f'  {name:<28}  {reason:<36}  '
                  f'{info["directory"]}/{info["file_name"]}')
        dups = index.get('duplicates', [])
        if dups:
            print(f'[module_index] Duplicates: {", ".join(dups)}')
    return not_clean


def build_cells_first(name: str, verilog_file, index: dict | None = None) -> None:
    """In a new clone (glbls.own_work): build the not-clean cells below a module before the module.
    Their pin names go into glbls.pinFile, which is empty there at first; without them the module's
    connections by position would get `port: None`. The designer's own folders hold them already."""
    if not glbls.own_work:
        return
    index = index or read_index()
    mods  = index['modules']
    cells = reachable_modules(_module_refs(Path(verilog_file), set(mods), name), index) - {name}
    for cell in _children_first(cells, index):
        if not mods[cell].get('clean') and run_pipeline_for_module(cell, index) != 'success':
            raise RuntimeError(f'{cell}, a cell of {name}, could not be built')


def run_pipeline_for_module(name: str, index: dict | None = None, deps: dict | None = None) -> str:
    """Run the full pipeline for one module.

    Returns 'success' or 'fail'.  Rebuilds the index entry on success.
    deps (with index): the caller builds several models and saves both files itself, once (update_all).
    """
    if index is None:
        index = read_index()

    info = index.get('modules', {}).get(name)
    if info is None:
        print(f'[module_index] ERROR: module {name!r} not found in index.')
        return 'fail'

    verilog_file = _verilog_path_for(info)
    if verilog_file is None or not verilog_file.exists():
        print(f'[module_index] ERROR: verilog source not found for {name!r} '
              f'({verilog_file}).')
        return 'fail'

    try:
        build_cells_first(name, verilog_file, index)
        _run_pipeline_steps(str(verilog_file), name, deps)
    except RuntimeError as exc:
        print(f'[module_index] {name} FAILED: {exc}')
        return 'fail'

    # Refresh the index entry so callers see the updated clean status.
    several = deps is not None
    if not several:
        deps = read_deps()
    file_stem = Path(info['file_name']).stem
    clean, reason = _is_clean(name, deps, file_stem, verilog_file)
    index['modules'][name]['clean'] = clean
    if not clean:
        index['modules'][name]['stale_reason'] = reason
    else:
        index['modules'][name].pop('stale_reason', None)
    if not several:
        wrt_yml(INDEX_FILE, index)

    print(f'[module_index] {name} pipeline complete.')
    return 'success'


def ensure_clean(name: str) -> str:
    """Ensure a module's pipeline output is up to date.

    Returns:
        'already_clean'  — no action needed
        'success'        — pipeline ran and succeeded
        'fail'           — pipeline ran but failed
    """
    index = read_index()
    info  = (index.get('modules') or {}).get(name)

    if info is None:
        print(f'[module_index] WARNING: {name!r} not found; rebuilding index.')
        index = build_index()
        info  = (index.get('modules') or {}).get(name)
        if info is None:
            print(f'[module_index] ERROR: {name!r} not in any verilog source directory.')
            return 'fail'

    if info.get('clean'):
        return 'already_clean'

    reason = info.get('stale_reason', 'unknown')
    print(f'[module_index] {name} not clean ({reason}) — running pipeline.')
    return run_pipeline_for_module(name, index=index)


def update_all(dry_run: bool = False, roots=None) -> dict:
    """Run the pipeline for every not-clean module.

    roots=None (CLI default): every not-clean module in every vrlg_drctrys
    directory, as before.
    roots=[top, ...] (run_sim_ui): only not-clean modules reachable from
    those roots (the library cells they instantiate included). Any other
    not-clean module is an orphan for this run -- a library cell this
    testbench doesn't use, or one left over from some other top level --
    and is listed in one line each instead of being rebuilt: a parser-script
    change makes every module stale, and rebuilding the whole aggregate
    library for one testbench took half an hour (2026-10-27).

    Returns {'ok': [...], 'fail': [...], 'skip': [...], 'orphan': [...]}.
    Writes a refreshed index when done.
    """
    index      = build_index()   # always rescan so we see new .v files
    not_clean  = [(name, entry) for name, entry in index['modules'].items()
                  if not entry.get('clean')]
    # Designs marked `ignore: true` are built only when a Run names them.
    skip = ignored_modules(index)
    ignored = [n for n, _ in not_clean if n in skip]
    if roots is None and ignored:
        print(f'[module_index] {len(ignored)} ignored module(s) left alone '
              f'(ignore: true in {glbls.cell_exemptions_file}): {", ".join(sorted(ignored))}')
        not_clean = [(n, e) for n, e in not_clean if n not in skip]

    orphans = []
    if roots is not None and not_clean:
        wanted = reachable_modules(roots, index)
        orphans   = [(n, e) for n, e in not_clean if n not in wanted and n not in skip]
        not_clean = [(n, e) for n, e in not_clean if n in wanted]
        if orphans:
            import textwrap
            print(f'[module_index] {len(orphans)} not-clean module(s) not used by this '
                  f'testbench -- left alone, built when a testbench uses them '
                  f'("vy lib/module_index.py check" lists them):')
            print(textwrap.fill(', '.join(n for n, _ in orphans), width=96,
                                initial_indent='  ', subsequent_indent='  '))

    orphan_names = [n for n, _ in orphans]
    if not not_clean:
        print('[module_index] All modules clean — nothing to do.' if roots is None else
              '[module_index] All modules this testbench uses are clean — nothing to do.')
        return {'ok': [], 'fail': [], 'skip': [], 'orphan': orphan_names}

    tag = '[dry-run] ' if dry_run else ''
    print(f'[module_index] {tag}{len(not_clean)} module(s) not clean:')
    for name, entry in not_clean:
        src = f'{entry["directory"]}/{entry["file_name"]}'
        print(f'  {name:<28}  {entry.get("stale_reason","?"):<36}  {src}')

    if dry_run:
        return {'ok': [], 'fail': [], 'skip': [name for name, _ in not_clean],
                'orphan': orphan_names}

    known_broken = rd_yml(glbls.module_index_skip_file) or {}

    # Contained cells first, and each model checked again just before its turn:
    # a cell whose .mod changed makes its parents' mod step stale (2026-11-19).
    stale_now = {n for n, _ in not_clean}
    if roots is not None:
        walk = _children_first(wanted, index)     # ignored designs too, when a Run reaches them
    else:
        walk = _children_first(set(index['modules']) - skip, index)
    deps = read_deps()
    ok, fail, skip = [], [], []
    try:
        for name in walk:
            entry = index['modules'][name]
            if name not in stale_now:
                clean, reason = _is_clean(name, deps, Path(entry['file_name']).stem,
                                          _verilog_path_for(entry))
                if clean:
                    continue
                print(f'[module_index] {name}: {reason}')
            if name in known_broken:
                print(f'[module_index] SKIP {name}: known-broken '
                      f'(see lib/module_index_skip.yml)')
                skip.append(name)
                continue
            vf = _verilog_path_for(entry)
            if vf is None or not vf.exists():
                print(f'[module_index] SKIP {name}: verilog source not found ({vf})')
                skip.append(name)
                continue
            print(f'[module_index] Updating {name}...')
            result = run_pipeline_for_module(name, index=index, deps=deps)
            if result == 'success':
                ok.append(name)
            else:
                fail.append(name)
    finally:                                       # also when the window is closed or a model fails
        if ok:
            deps_mod.save_entries(deps, ok)
            wrt_yml(INDEX_FILE, index)

    print(f'[module_index] Done — {len(ok)} ok, {len(fail)} failed, {len(skip)} skipped.')
    if fail:
        print('[module_index] Failed modules (check schematics / verilog source):')
        for name in fail:
            entry = index['modules'][name]
            print(f'  {name:<28}  {entry["directory"]}/{entry["file_name"]}')
    return {'ok': ok, 'fail': fail, 'skip': skip, 'orphan': orphan_names}


def _file_hash(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 16), b''):
            h.update(chunk)
    return h.hexdigest()


def _agg_split_state_path() -> Path:
    """Sidecar recording the aggregate library's content hash as of the last
    successful re-split, kept alongside module_index.yml/pipeline_deps.yml."""
    return Path(glbls.twos_cmplt_dir) / 'agg_split_hash.txt'


def update_aggregate_libraries(dry_run: bool = False, roots=None) -> dict:
    """Bring ver_lib up to date with its sources, then update affected modules.

    ver_lib holds two kinds of per-module file, refreshed here in turn:
      1. schematic-derived cells (symbol has verilog_netlist=true): any whose
         .sch/.sym changed since ver_lib/<Module>.v is re-netlisted by
         ver_lib_refresh.refresh() (only those reachable from `roots` when given);
      2. cells split from the consolidated file glbls.libFile
         (lib/std28_lib/diglib28_vl.v): re-split when its content hash changes.
    Then update_all(roots=roots) re-runs the pipeline for every not-clean
    module (only those reachable from `roots` when given).

    Returns {'ok': [...], 'fail': [...], 'skip': [...]} tallies.
    """
    aggregate = getattr(glbls, 'libFile', None)
    if not aggregate:
        print('[module_index] ERROR: glbls.libFile is not set; cannot locate aggregate library.')
        return {'ok': [], 'fail': [], 'skip': []}
    aggregate_path = Path(aggregate)
    if not aggregate_path.exists():
        print(f'[module_index] ERROR: aggregate library not found: {aggregate}')
        return {'ok': [], 'fail': [], 'skip': []}

    ver_lib = Path(getattr(glbls, 'ver_lib', '.'))
    if dry_run:
        for e in ver_lib_refresh.scan(ver_lib):
            if e['status'] == 'stale':
                print(f'[module_index] [dry-run] Would re-netlist {e["name"]}: {e["reason"]}')
    else:
        ver_lib_refresh.refresh(ver_lib=ver_lib, roots=roots)

    if dry_run:
        print(f'[module_index] [dry-run] Would re-split {aggregate} into {ver_lib}')
    else:
        # Only re-split when the aggregate's own content has changed since the
        # last successful split. This is tracked via a dedicated content-hash
        # sidecar, NOT by scanning ver_lib for "the newest .v file" (the old
        # approach) -- ver_lib also holds top-level DUT netlists that
        # write_modules() rewrites on every single "Run Simulation" click
        # (see run_sim_ui.py's _ensure_child_libraries), completely unrelated
        # to whether the standard-cell aggregate itself changed. That made
        # "newest file in ver_lib" perpetually reflect the last DUT run rather
        # than the last aggregate split, so a real edit to the aggregate
        # (e.g. adding a STATE register to a behavioral model) was silently
        # never detected -- confirmed live: diglib28_vl.v edited, but
        # ver_lib/DG_TDR_6X2.v and CircuitLib/DG_TDR_6X2.yml never refreshed
        # across multiple "Run Simulation" clicks.
        agg_hash = _file_hash(aggregate_path)
        state_path = _agg_split_state_path()
        last_hash = state_path.read_text().strip() if state_path.exists() else None
        if agg_hash != last_hash:
            print(f'[module_index] Re-splitting {aggregate} into {ver_lib}...')
            written = separate_modules(str(aggregate_path))
            _apply_circuit_defaults(written)
            state_path.write_text(agg_hash)
            print('[module_index] Re-split complete.')
        else:
            print(f'[module_index] Aggregate up to date — skipping re-split.')

    return update_all(dry_run=dry_run, roots=roots)


def _apply_circuit_defaults(written_files):
    """Ensure every freshly-split module declares `parameter circuit` (D2).

    See Circuit_Param_Problem.md. This is a no-op for modules that already
    declare a correct `parameter circuit` (e.g. every hand-written primitive
    in diglib28_vl.v) -- circuit_defaults.apply_circuit_defaults() only
    injects one when it's actually missing.
    """
    if not written_files:
        return
    try:
        proj_dir = str(_PROJECT_DIR)
        if proj_dir not in sys.path:
            sys.path.insert(0, proj_dir)
        import circuit_defaults
        circuit_defaults.apply_circuit_defaults(written_files)
    except Exception as exc:
        print(f'[module_index] WARNING: circuit-default pass failed: {exc}')


# ── CLI entry point ───────────────────────────────────────────────────────────

def _cli():
    import argparse
    p = argparse.ArgumentParser(
        description='Module index for the verilog → unl pipeline.')
    sub = p.add_subparsers(dest='cmd')

    sub.add_parser('build',  help='Rebuild the module index from scratch.')
    sub.add_parser('check',  help='List modules whose pipeline output is not clean.')
    upd_p = sub.add_parser('update-all',
                            help='Run the pipeline for every not-clean module.')
    upd_p.add_argument('--dry-run', action='store_true',
                       help='Show what would run without running it.')
    sub.add_parser('convert-code-hashes',
                   help='One-time (2026-12-23): give the records the new code hash where the '
                        'programs that built the model did the same as today\'s (no rebuild).')
    sub.add_parser('record-steps',
                   help='One-time: record step fingerprints for models built by the '
                        'current scripts (no rebuild).')
    run_p = sub.add_parser('run',   help='Run the pipeline for a specific module.')
    run_p.add_argument('module', help='Module name (e.g. DVDR4)')
    ens_p = sub.add_parser('ensure', help='Ensure a module is clean (run pipeline if not).')
    ens_p.add_argument('module', help='Module name')
    agg_p = sub.add_parser('update-aggregate',
                            help='Re-netlist stale schematic-derived cells, re-split '
                                 'diglib28_vl.v if it changed, then update all '
                                 'affected modules.')
    agg_p.add_argument('--dry-run', action='store_true',
                       help='Show what would run without running it.')
    agg_p.add_argument('--roots', nargs='+', metavar='MODULE',
                       help='Only rebuild modules reachable from these tops.')
    sub.add_parser('stale',
                   help='List schematic-derived ver_lib cells whose .sch/.sym is '
                        'newer than ver_lib/<Module>.v, or whose schematic is gone.')
    ref_p = sub.add_parser('refresh',
                           help='Re-netlist schematic-derived cells into ver_lib '
                                'and rebuild their pipeline output.')
    ref_p.add_argument('modules', nargs='*', metavar='MODULE',
                       help='Cells to re-netlist even if current '
                            '(default: every stale cell; "all" = same).')

    args = p.parse_args()

    if args.cmd == 'build':
        build_index()
    elif args.cmd == 'check':
        check_all(verbose=True)
    elif args.cmd == 'update-all':
        update_all(dry_run=getattr(args, 'dry_run', False))
    elif args.cmd == 'convert-code-hashes':
        print(f'[module_index] step records: {deps_mod.convert_code_hashes()}')
    elif args.cmd == 'record-steps':
        migrate_steps()
    elif args.cmd == 'run':
        result = run_pipeline_for_module(args.module)
        print(f'[module_index] Result: {result}')
    elif args.cmd == 'ensure':
        result = ensure_clean(args.module)
        print(f'[module_index] Result: {result}')
    elif args.cmd == 'update-aggregate':
        res = update_aggregate_libraries(dry_run=getattr(args, 'dry_run', False),
                                         roots=args.roots)
        if res.get('fail'):         # callers (SimLib regen_power_testbench.py) stop on it
            sys.exit(1)
    elif args.cmd == 'stale':
        report = [e for e in ver_lib_refresh.scan() if e['status'] != 'current']
        if not report:
            print('[ver_lib] All schematic-derived modules are current.')
        for e in report:
            print(f'  {e["status"]:<7} {e["name"]:<28} {e["reason"]}')
    elif args.cmd == 'refresh':
        names = [m for m in args.modules if m != 'all'] or None
        res = ver_lib_refresh.refresh(names, quiet_if_none=False)
        for name in res['ok']:
            print(f'[module_index] {name}: {ensure_clean(name)}')
        if res['fail'] or res['no_sch']:
            sys.exit(1)
    else:
        p.print_help()


if __name__ == '__main__':
    _cli()
