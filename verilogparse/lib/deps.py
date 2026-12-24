"""Pipeline dependency tracking for the verilog → unl pipeline.

Dep file: glbls.twos_cmplt_dir/pipeline_deps.yml  (CircuitLib)

Format
------
directories:
    stage_1_verilog_sources: [list of search dirs]
    stage_2_ast_modules:     path
    stage_3_mod_modules:     path
    stage_4_circuit_lib:     path          # <module>.yml  (processed mod copy)
    stage_5_unl_modules:     path          # <module>.unl
modules:
    <ModuleName>:
        verilog:    /absolute/path/to/Module.v
        timestamps:
            verilog:     float   # mtime of each file at last successful run
            ast:         float
            mod:         float
            circuit_lib: float
            unl:         float
        hashes:
            verilog: sha256hex  # content hash of the .v
            scripts: sha256hex  # combined hash of the parser scripts (kept for old readers)

Staleness check (2026-11-19)
----------------------------
By step fingerprints, kept in STEPS_FILE (pipeline_steps.json, same directory):
each step reruns only when something it reads changed -- see "step fingerprints"
below. The timestamps and hashes above are still written but no longer decide.
"""

import ast
import hashlib
import importlib.util
import json
import os
import re
import sys
import time
import warnings
from pathlib import Path

_script_dir = os.path.dirname(os.path.realpath(__file__))
if 'glbls' not in sys.modules:
    _spec = importlib.util.spec_from_file_location('glbls',
                                                    os.path.join(_script_dir, 'glbls.py'))
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules['glbls'] = _mod
    _spec.loader.exec_module(_mod)

try:
    import lib.glbls as glbls
except ModuleNotFoundError:
    import glbls as glbls

from glbls import rd_yml, wrt_yml

DEP_FILE = glbls.twos_cmplt_dir + 'pipeline_deps.yml'


# ── directory header ──────────────────────────────────────────────────────────

def _get_dep_dirs():
    return {
        'stage_1_verilog_sources': glbls.vrlg_drctrys + [glbls.sim_dir],
        'stage_2_ast_modules':     glbls.ast_modules,
        'stage_3_mod_modules':     glbls.mod_modules,
        'stage_4_circuit_lib':     glbls.twos_cmplt_dir,
        'stage_5_unl_modules':     glbls.libDrctry,
    }


# ── file utilities ────────────────────────────────────────────────────────────

def _file_mtime(path):
    try:
        return Path(path).stat().st_mtime
    except OSError:
        return None


def _file_hash(path):
    """Return SHA-256 hex digest, or None if the file is unreadable."""
    try:
        h = hashlib.sha256()
        with open(path, 'rb') as f:
            for chunk in iter(lambda: f.read(65536), b''):
                h.update(chunk)
        return h.hexdigest()
    except OSError:
        return None


_SCRIPT_DIR = Path(__file__).resolve().parent.parent


def _parser_scripts_hash() -> str | None:
    """Return a combined SHA-256 hash of the parser scripts.

    Any edit to parse_verilog.py, parse_ast.py, parse_mod.py, or lib/utils.py
    invalidates cached pipeline outputs so the next run regenerates them.
    lib/utils.py holds copy_mod_to_circlib, which writes CircuitLib: its fix
    splitting xschem's {CP,CN} pin pairs (8bf67c2) never reached
    CircuitLib/KM_CNTR8D.yml, built the day before, so Swift's 8-bit counter
    never counted (TST_CNTR8D, 2026-10-28).
    """
    files = [
        _SCRIPT_DIR / 'parse_verilog.py',
        _SCRIPT_DIR / 'parse_ast.py',
        _SCRIPT_DIR / 'parse_mod.py',
        _SCRIPT_DIR / 'lib' / 'utils.py',
    ]
    h = hashlib.sha256()
    for path in files:
        file_hash = _file_hash(str(path))
        if file_hash is None:
            return None
        h.update(file_hash.encode())
    return h.hexdigest()


# ── dep file I/O ──────────────────────────────────────────────────────────────

def read_deps():
    try:
        deps = rd_yml(DEP_FILE) or {}
    except FileNotFoundError:
        deps = {}
    deps.setdefault('directories', _get_dep_dirs())
    deps.setdefault('modules', {})
    return deps


def save_deps(deps):
    deps['directories'] = _get_dep_dirs()
    wrt_yml(DEP_FILE, deps)


def write_dep_entry(module_name, verilog_file, deps=None):
    """Record timestamps and verilog content hash after a successful pipeline run.
    deps: the caller's copy of the records, changed here and saved by the caller (save_entries), once for all its
    models: rewriting the file for every model took a third of the time of a rebuild (2026-12-23)."""
    verilog_file = str(Path(verilog_file).resolve())
    ast_stem     = Path(verilog_file).stem
    ast_file     = glbls.ast_modules     + ast_stem + '.ast'
    mod_file     = glbls.mod_modules     + module_name + '.mod'
    circlib_file = glbls.twos_cmplt_dir  + module_name + '.yml'
    unl_file     = glbls.libDrctry       + module_name + '.unl'

    own = deps is None
    if own:
        deps = read_deps()
    deps['modules'][module_name] = {
        'verilog': verilog_file,
        'timestamps': {
            'verilog':     _file_mtime(verilog_file),
            'ast':         _file_mtime(ast_file),
            'mod':         _file_mtime(mod_file),
            'circuit_lib': _file_mtime(circlib_file),
            'unl':         _file_mtime(unl_file),
        },
        'hashes': {
            'verilog': _file_hash(verilog_file),
            'scripts': _parser_scripts_hash(),
        },
    }
    if own:
        save_deps(deps)
    print(f'[deps] Updated entry: {module_name}')


def save_entries(deps, names):
    """Save the records of `names` from deps; those of other models stay as they are in the file now."""
    now = read_deps()
    for n in names:
        if n in deps['modules']:
            now['modules'][n] = deps['modules'][n]
    save_deps(now)


# ── step fingerprints (designer, 2026-11-19) ──────────────────────────────────
# Plan: ~/.claude/plans/model-rebuild-content-fingerprints.md
#
# A model is built by three steps: verilog (parse_verilog.py: .v -> .ast),
# ast (parse_ast.py: .ast -> .mod) and mod (parse_mod.py: .mod -> CircuitLib
# .yml + .unl). Each step's fingerprint is a set of parts, one SHA-256 per
# thing it reads: its own code, its data files, its input, the files the .v
# includes (TECH_DIG.inc's gate delays end up in the .ast) and, for the mod
# step, the .mod of every contained cell. A step reruns only when a part or
# one of its recorded outputs differs, so an edit that leaves the .ast as it
# was stops after the verilog step ("early cutoff").
#
# The parts live in STEPS_FILE (JSON beside pipeline_deps.yml): ~25,000 lines
# of hashes in pipeline_deps.yml would make every read of that file (pure-
# Python YAML) take seconds.

STEPS_FILE = glbls.twos_cmplt_dir + 'pipeline_steps.json'
STEPS = ('verilog', 'ast', 'mod')

# The verilogParse code each step loads (sys.modules after a run, 2026-11-19);
# tests/test_step_fingerprints.py fails when a step loads a file not listed.
_COMMON_CODE = ['circuit_lookup.py', 'debug_helpers.py', 'lib/IOyaml.py',
                'lib/__init__.py', 'lib/glbls.py', 'lib/lambda_fncts.py',
                'lib/utils.py', 'ply/__init__.py', 'ply/lex.py', 'ply/yacc.py']
_PYVERILOG = ['pyverilog/__init__.py', 'pyverilog/vparser/__init__.py',
              'pyverilog/vparser/ast.py', 'pyverilog/vparser/lexer.py',
              'pyverilog/vparser/parser.py', 'pyverilog/vparser/preprocessor.py']
STEP_CODE = {
    'verilog': _COMMON_CODE + ['parse_verilog.py', 'parse_ast.py', 'lib/py_config.py',
                               'lib/verilog_fixups.py'] + _PYVERILOG,
    'ast':     _COMMON_CODE + ['parse_ast.py'],
    # parse_mod also imports parse_verilog and pyverilog, but calls them only to
    # build a missing contained cell, which has fingerprints of its own.
    'mod':     _COMMON_CODE + ['parse_mod.py', 'parse_ast.py', 'my_pdb.py',
                               'lib/py_config.py', 'lib/verilog_fixups.py'],
}
STEP_CODE_EXCLUDED = {'mod': ['parse_verilog.py'] + _PYVERILOG}
_IMPORT_LIB = str(_SCRIPT_DIR / 'import_lib.py')   # every step imports it (this repo's own copy since 2026-12-23)
STEP_OUT = {'verilog': ('ast', 'ast_yml'), 'ast': ('mod',), 'mod': ('circuit_lib', 'unl')}
_STEP_SCRIPT = {'verilog': 'parse_verilog.py', 'ast': 'parse_ast.py', 'mod': 'parse_mod.py'}
_INCLUDE_RE = re.compile(r'^[ \t]*`include\s+"([^"]+)"', re.MULTILINE)

_hash_cache: dict = {}


def _hash(path) -> str | None:
    """SHA-256 of a file (None if missing), cached while its size and mtime stay the same.
    A file changed in the last 2 s is always hashed afresh: mtimes are recorded only to a
    few ms, so a same-size rewrite within that time would otherwise reuse the old hash."""
    import time
    try:
        st = os.stat(path)
    except OSError:
        return None
    if time.time() - st.st_mtime < 2:
        return _file_hash(str(path))
    key = (str(path), st.st_mtime_ns, st.st_size, st.st_ino)
    if key not in _hash_cache:
        _hash_cache[key] = _file_hash(str(path))
    return _hash_cache[key]


def _step_data(step: str) -> list[str]:
    if step == 'verilog':
        return [str(_SCRIPT_DIR / 'lib' / 'verilog_fixups.yml'),
                str(_SCRIPT_DIR / 'parse_verilog.cfg')]
    # ast / mod steps: the pin-order file is fingerprinted per entry (_pin_parts), not as a whole
    # -- one bench's pins changing used to make every model look changed (2026-11-20)
    return []


_pins_cache: dict = {'key': None, 'data': {}}


def _pin_table() -> dict:
    """The combined pin-order file (glbls.pinFile) as {cell: entry}, reread when it changes."""
    import yaml
    try:
        st = os.stat(glbls.pinFile)
    except OSError:
        return {}
    key = (st.st_mtime_ns, st.st_size, st.st_ino)
    if _pins_cache['key'] != key or time.time() - st.st_mtime < 2:
        with open(glbls.pinFile) as fp:
            _pins_cache['data'] = yaml.load(fp, Loader=getattr(yaml, 'CSafeLoader', yaml.SafeLoader)) or {}
        _pins_cache['key'] = key
    return _pins_cache['data']


_MODULEDEF_RE = re.compile(r'ModuleDef:\s+(\w+)')


def _pin_parts(names) -> dict[str, str]:
    """{'pins:<name>': sha256} of the pin-order entries the steps look up for these cells: the
    name itself and, as parse_mod's _pin_names_by_position also tries, without DG_ / DIG_."""
    keys = set()
    for n in names:
        keys.add(n)
        for pre in ('DG_', 'DIG_'):
            if n.startswith(pre):
                keys.add(n[len(pre):])
    if _pin_table is _PIN_TABLE_FN:          # not replaced (tests replace it with a dict)
        digs, none = _pin_digests(), _pin_digest(None)
        return {f'pins:{k}': digs.get(k, none) for k in sorted(keys)}
    table = _pin_table()
    return {f'pins:{k}': _pin_digest(table.get(k)) for k in sorted(keys)}


_PIN_TABLE_FN = _pin_table


def _pin_digest(entry) -> str:
    return hashlib.sha256(repr(entry).encode()).hexdigest()


# {cell: _pin_digest(entry)} of the pin-order file, kept between processes (2026-11-28):
# loading the 0.5 MB file took 0.33 s in every pipeline process. Keyed by the file's
# content hash; the digests are exactly those computed from the loaded table.
_PIN_DIGESTS_FILE = Path(__file__).resolve().parent.parent / '.cache' / 'pin_digests.json'
_pin_digests_mem: dict = {'sha': None, 'digests': {}}


def _pin_digests() -> dict:
    sha = _hash(glbls.pinFile)
    if sha is None:
        return {}
    if _pin_digests_mem['sha'] == sha:
        return _pin_digests_mem['digests']
    try:
        with open(_PIN_DIGESTS_FILE) as fp:
            data = json.load(fp)
        if isinstance(data, dict) and data.get('sha') == sha:
            _pin_digests_mem.update(data)
            return _pin_digests_mem['digests']
    except (OSError, ValueError):
        pass
    digests = {k: _pin_digest(v) for k, v in _pin_table().items()}
    _pin_digests_mem.update(sha=sha, digests=digests)
    try:
        _PIN_DIGESTS_FILE.parent.mkdir(exist_ok=True)
        tmp = _PIN_DIGESTS_FILE.with_suffix(f'.{os.getpid()}.tmp')
        with open(tmp, 'w') as fp:
            json.dump(_pin_digests_mem, fp, sort_keys=True)
        os.replace(tmp, _PIN_DIGESTS_FILE)
    except OSError:
        pass
    return digests


def _file_code_hash(step: str) -> str:
    """Hash of the step's program files as they are, comments included (the recorded one until 2026-12-23)."""
    h = hashlib.sha256()
    for rel in STEP_CODE[step]:
        h.update(f'{rel}={_hash(_SCRIPT_DIR / rel)};'.encode())
    h.update(f'import_lib={_hash(_IMPORT_LIB)}'.encode())
    return h.hexdigest()


# What a step's code does, not how its files are written (designer, 2026-12-23): an edit of lib/glbls.py that no
# step uses had made all 375 models out of date, and 63 were rebuilt, unchanged, in 86 s. The hash covers
#   - every program file of the step without comments and spacing (docstrings stay: ply reads grammar rules there);
#   - of lib/glbls.py: its functions, classes and other statements, and the VALUES of the settings that the step's
#     programs name (a computed setting is judged by its value). `if`/`for` blocks count through those values.
# _GLBLS_NOT_INPUT: settings that only say where something else is written; the first depends on the test bench.
_GLBLS = 'lib/glbls.py'
_GLBLS_NOT_INPUT = {'iverilog_specs_dir', 'iverilog_specs_dir_shared', 'specs_dir', 'spcs_dir', 'vpython'}


def _glbls_names(tree) -> set[str]:
    """The names of lib/glbls.py that a program uses: glbls.X, getattr(glbls, 'X'), from lib.glbls import X."""
    names = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == 'glbls':
            names.add(n.attr)
        elif isinstance(n, ast.ImportFrom) and (n.module or '').split('.')[-1] == 'glbls':
            names |= {a.name for a in n.names}
        elif (isinstance(n, ast.Call) and getattr(n.func, 'id', '') == 'getattr' and len(n.args) > 1
              and getattr(n.args[0], 'id', '') == 'glbls' and isinstance(n.args[1], ast.Constant)):
            names.add(n.args[1].value)
    return names


def _glbls_part(text: str, names: set[str]) -> str:
    """What the names used from lib/glbls.py (its text given) stand for."""
    code, used = [], set(names)
    for n in ast.parse(text).body:
        if isinstance(n, (ast.If, ast.For)):
            continue
        targets = n.targets if isinstance(n, ast.Assign) else [n.target] if isinstance(n, ast.AnnAssign) else []
        if targets and all(isinstance(t, ast.Name) for t in targets):
            continue                                   # a setting: by its value, below
        code.append(ast.dump(n))
        used |= {m.id for m in ast.walk(n) if isinstance(m, ast.Name)}    # settings its functions use
    space = {'__name__': 'glbls_values', '__file__': str(_SCRIPT_DIR / _GLBLS)}
    exec(compile(text, space['__file__'], 'exec'), space)
    base = str(space.get('XSCHEM_BASE', ''))
    plain = (str, int, float, bool, type(None), list, tuple, dict, Path)
    values = [f'{k}={space[k]!r}'.replace(base, '<base>') if base else f'{k}={space[k]!r}'
              for k in sorted(used - _GLBLS_NOT_INPUT) if isinstance(space.get(k, print), plain) and not k.startswith('__')]
    if '*' in names:
        values.append(ast.dump(ast.parse(text)))       # everything may be used
    return '\n'.join(code + values)


def _behaviour_hash(step: str, read=None) -> str:
    """The hash described above. read(rel): the text of a program file (default: as it is now)."""
    def as_now(rel):
        path = Path(_IMPORT_LIB) if rel == 'import_lib.py' else _SCRIPT_DIR / rel
        return path.read_text() if path.is_file() else ''
    read = read or as_now
    h, names = hashlib.sha256(), set()
    for rel in STEP_CODE[step] + ['import_lib.py']:
        if rel != _GLBLS:
            with warnings.catch_warnings():
                warnings.simplefilter('ignore')        # an old '\\s' in a program's text
                tree = ast.parse(read(rel))
            names |= _glbls_names(tree)
            h.update(f'{rel}={ast.dump(tree)};'.encode())
    h.update(_glbls_part(read(_GLBLS), names).encode())
    return h.hexdigest()


_CODE_CACHE_FILE = Path(__file__).resolve().parent.parent / '.cache' / 'code_hashes.json'
_code_mem: dict = {}


def _code_hash(step: str) -> str:
    """_behaviour_hash, kept between processes under everything it is calculated from."""
    key = hashlib.sha256('|'.join([step, _file_code_hash(step), _file_hash(__file__) or '', str(_SCRIPT_DIR), sys.version,
                                   os.environ.get('VERILOGPARSE_WORK', '')]).encode()).hexdigest()
    if key not in _code_mem:
        try:
            _code_mem.update(json.loads(_CODE_CACHE_FILE.read_text()))
        except (OSError, ValueError):
            pass
    if key not in _code_mem:
        _code_mem[key] = _behaviour_hash(step)
        try:
            _CODE_CACHE_FILE.parent.mkdir(exist_ok=True)
            tmp = _CODE_CACHE_FILE.with_suffix(f'.{os.getpid()}.tmp')
            tmp.write_text(json.dumps(dict(list(_code_mem.items())[-60:])))
            os.replace(tmp, _CODE_CACHE_FILE)
        except OSError:
            pass
    return _code_mem[key]


def convert_code_hashes(write: bool = True) -> dict:
    """One-time (2026-12-23): records made with _file_code_hash get the new hash, without a rebuild, when the programs
    that built the model did the same as today's: every version of the programs in git is tried. The others keep their
    record, and are rebuilt when a test bench uses them. Returns {'converted': n, 'already': n, 'left': n}."""
    import subprocess
    git = lambda *a: subprocess.run(['git', *a], cwd=_SCRIPT_DIR, capture_output=True, text=True, check=True).stdout
    now = {s: _code_hash(s) for s in STEPS}
    files = sorted({f for s in STEPS for f in STEP_CODE[s]} | {'import_lib.py'})
    own_import = Path(_IMPORT_LIB).read_text()         # before 2026-12-23 it was not in this repo
    same: dict = {s: {_file_code_hash(s)} for s in STEPS}
    for rev in git('log', '--since=2026-11-19', '--format=%H', '--', *files).split():
        texts = {}
        def read(rel):
            if rel not in texts:
                try:
                    texts[rel] = git('show', f'{rev}:{rel}')
                except subprocess.CalledProcessError:
                    if rel != 'import_lib.py':
                        raise
                    texts[rel] = own_import
            return texts[rel]
        for s in STEPS:
            try:
                if _behaviour_hash(s, read) != now[s]:
                    continue
                h = hashlib.sha256()
                for rel in STEP_CODE[s]:
                    h.update(f'{rel}={hashlib.sha256(read(rel).encode()).hexdigest()};'.encode())
                h.update(f'import_lib={hashlib.sha256(read("import_lib.py").encode()).hexdigest()}'.encode())
                same[s].add(h.hexdigest())
            except (subprocess.CalledProcessError, SyntaxError):
                continue
    data, n = read_steps(), {'converted': 0, 'already': 0, 'left': 0}
    for rec in data.values():
        for s in STEPS:
            parts = (rec.get(s) or {}).get('parts')
            if not parts:
                continue
            kind = 'already' if parts.get('code') == now[s] else 'converted' if parts.get('code') in same[s] else 'left'
            n[kind] += 1
            if kind == 'converted':
                parts['code'] = now[s]
    if write and n['converted']:
        save_steps(data)
    return n


def _short(path: str) -> str:
    return str(path).replace(str(Path.home()), '~')


def step_files(module_name: str, verilog_file) -> dict[str, str]:
    """The step inputs/outputs of a model, by label."""
    stem = Path(verilog_file).stem
    return {
        'ast':         glbls.ast_modules + stem + '.ast',
        'ast_yml':     glbls.ast_modules + stem + '.yml',
        'mod':         glbls.mod_modules + module_name + '.mod',
        'circuit_lib': glbls.twos_cmplt_dir + module_name + '.yml',
        'unl':         glbls.libDrctry + module_name + '.unl',
    }


def includes(verilog_file) -> dict[str, Path | None]:
    """{name: path} of every file a model includes: TECH_DIG.inc, which
    parse_verilog.rmIncludes adds to every model, and each `include in the .v,
    recursively; looked up beside the including file, then in verilogParse
    (where vppreproc and pyverilog run). None: not found."""
    found: dict = {}
    todo = [('TECH_DIG.inc', _SCRIPT_DIR)]
    try:
        todo += [(n, Path(verilog_file).parent)
                 for n in _INCLUDE_RE.findall(Path(verilog_file).read_text(errors='replace'))]
    except OSError:
        pass
    while todo:
        name, here = todo.pop()
        if name in found:
            continue
        path = next((p for p in (here / name, _SCRIPT_DIR / name) if p.is_file()), None)
        found[name] = path
        if path is not None:
            todo += [(n, path.parent) for n in _INCLUDE_RE.findall(path.read_text(errors='replace'))]
    return found


_cells_cache: dict = {}
# {sha256 of a .mod: its cells}, kept between processes (2026-11-28): loading the .mod files
# took 2.8 s of the 5.2 s "Updating cell models" step in run_sim_ui even when nothing had
# changed. Keyed by content, so an entry can never be stale; outside every repo, git-ignored.
_CELLS_CACHE_FILE = Path(__file__).resolve().parent.parent / '.cache' / 'mod_cells.json'
_cells_cache_loaded = False


def _load_cells_cache() -> None:
    global _cells_cache_loaded
    _cells_cache_loaded = True
    try:
        with open(_CELLS_CACHE_FILE) as fp:
            data = json.load(fp)
        if isinstance(data, dict):
            _cells_cache.update(data)
    except (OSError, ValueError):
        pass


def _save_cells_cache() -> None:
    try:
        _CELLS_CACHE_FILE.parent.mkdir(exist_ok=True)
        tmp = _CELLS_CACHE_FILE.with_suffix(f'.{os.getpid()}.tmp')
        with open(tmp, 'w') as fp:
            json.dump(_cells_cache, fp, sort_keys=True)
        os.replace(tmp, _CELLS_CACHE_FILE)
    except OSError:
        pass


def cells(mod_file) -> list[str]:
    """The cells a .mod instantiates (its behav_blcks' module names)."""
    h = _hash(mod_file)
    if h is None:
        return []
    if not _cells_cache_loaded:
        _load_cells_cache()
    if h not in _cells_cache:
        import yaml
        with open(mod_file) as fp:
            d = yaml.load(fp, Loader=getattr(yaml, 'CSafeLoader', yaml.SafeLoader)) or {}
        blks = d.get('behav_blcks') if isinstance(d, dict) else None
        _cells_cache[h] = sorted({b['module'] for b in blks or []
                                  if isinstance(b, dict) and isinstance(b.get('module'), str)})
        _save_cells_cache()
    return _cells_cache[h]


def step_parts(step: str, module_name: str, verilog_file) -> dict[str, str]:
    """{part: sha256} of everything `step` reads for this model ('missing' for an absent file)."""
    f = step_files(module_name, verilog_file)
    parts = {'code': _code_hash(step)}
    for p in _step_data(step):
        parts[f'data:{_short(p)}'] = _hash(p) or 'missing'
    if step == 'verilog':
        parts['input'] = _hash(verilog_file) or 'missing'
        for name, path in includes(verilog_file).items():
            parts[f'include:{name}'] = (_hash(path) if path else None) or 'missing'
    elif step == 'ast':
        parts['input'] = _hash(f['ast']) or 'missing'
        # parse_ast checks the entries of every module in the .ast (a library .ast holds many)
        # and, copying the .mod to CircuitLib, those of the cells they contain
        try:
            own = set(_MODULEDEF_RE.findall(Path(f['ast']).read_text(errors='replace')))
        except OSError:
            own = set()
        parts.update(_pin_parts(own | {module_name} | set(cells(f['mod']))))
    else:
        parts['input'] = _hash(f['mod']) or 'missing'
        for c in cells(f['mod']):
            parts[f'cell:{c}'] = _hash(glbls.mod_modules + c + '.mod') or 'missing'
        parts.update(_pin_parts({module_name} | set(cells(f['mod']))))
    return parts


def read_steps() -> dict:
    try:
        with open(STEPS_FILE) as fp:
            return json.load(fp)
    except (OSError, ValueError):
        return {}


_steps_cache: dict = {'key': None, 'data': {}}


def _read_steps_cached() -> dict:
    """read_steps() for checks only (do not modify the result): reread when the file changes."""
    try:
        st = os.stat(STEPS_FILE)
        key = (st.st_mtime_ns, st.st_size, st.st_ino)
    except OSError:
        return {}
    if _steps_cache['key'] != key:
        _steps_cache['data'], _steps_cache['key'] = read_steps(), key
    return _steps_cache['data']


def save_steps(data: dict) -> None:
    tmp = STEPS_FILE + '.tmp'
    with open(tmp, 'w') as fp:
        json.dump(data, fp, indent=1, sort_keys=True)
    os.replace(tmp, STEPS_FILE)


def _record(module_name: str, verilog_file, step: str) -> dict:
    f = step_files(module_name, verilog_file)
    return {'parts': step_parts(step, module_name, verilog_file),
            'out': {lbl: _hash(f[lbl]) for lbl in STEP_OUT[step]}}


def record_steps(module_name: str, verilog_file, steps=STEPS) -> None:
    """Record the fingerprints of `steps` from the files as they are now."""
    data = read_steps()
    rec = data.setdefault(module_name, {})
    for step in steps:
        rec[step] = _record(module_name, verilog_file, step)
    save_steps(data)


# Outputs compared by content with the record, not only for being present: the record
# (pipeline_steps.json, in TwosCmplt's git) reaches the other machine by devsync, the
# outputs (~/.xschem/ast_modules, mod_modules) do not. On g23 an .ast of 2026-10-14 for the
# old KM_REGS18 schematic matched a record g22 made from its rebuilt .ast, so the verilog step
# was never rerun and every Edit Inputs rebuilt KM_REGS18 from the old .ast (designer,
# 2026-11-27). Not the mod step's outputs: gen_verilog_tb edits the CircuitLib .yml and .unl.
_CHECKED_OUT = {'verilog': ('ast', 'ast_yml'), 'ast': ('mod',)}


def _out_mismatch(step: str, f: dict, r: dict) -> str | None:
    """The reason `step` must rerun because of its outputs, or None: an output missing,
    or (for _CHECKED_OUT) not the file the record says the step wrote."""
    out = r.get('out') or {}
    for lbl in STEP_OUT[step]:
        if not os.path.exists(f[lbl]):
            return f'{step} step: {lbl} missing'
        if lbl in _CHECKED_OUT.get(step, ()) and lbl in out and _hash(f[lbl]) != out[lbl]:
            return f'{step} step: {lbl} is not the file the record says it wrote'
    return None


def output_mismatches() -> dict[str, list[str]]:
    """{model: [reason]} of every recorded model whose .ast, .ast YAML or .mod is present
    but differs from the record (missing ones are left to the normal check). For
    run_sim_ui.py's start-up check; those models are rebuilt when next used."""
    try:
        import module_index as mi
    except ImportError:
        from lib import module_index as mi
    mods = (mi.read_index() or {}).get('modules', {})
    bad: dict[str, list[str]] = {}
    for name, rec in read_steps().items():
        vf = mi._verilog_path_for(mods[name]) if name in mods else None
        if vf is None:
            continue
        f = step_files(name, vf)
        for step, lbls in _CHECKED_OUT.items():
            out = (rec.get(step) or {}).get('out') or {}
            for lbl in lbls:
                cur = _hash(f[lbl])
                if cur is not None and lbl in out and cur != out[lbl]:
                    bad.setdefault(name, []).append(Path(f[lbl]).name)
    return bad


def first_stale_step(module_name: str, verilog_file, rec: dict | None = None):
    """(step, reason) of the first step that must rerun, or (None, 'up to date')."""
    if rec is None:
        rec = _read_steps_cached().get(module_name) or {}
    f = step_files(module_name, verilog_file)
    for step in STEPS:
        r = rec.get(step)
        if not r:
            return step, f'{step} step: no fingerprint recorded'
        now, old = step_parts(step, module_name, verilog_file), r.get('parts') or {}
        changed = sorted(k for k in set(now) | set(old) if now.get(k) != old.get(k))
        if changed:
            more = f' and {len(changed) - 3} more' if len(changed) > 3 else ''
            return step, f'{step} step: {", ".join(changed[:3])}{more} changed'
        # Outputs: see _CHECKED_OUT. The last outputs may be edited on purpose:
        # gen_verilog_tb propagates circuit=sync into a top's CircuitLib .yml and .unl.
        why = _out_mismatch(step, f, r)
        if why:
            return step, why
    return None, 'up to date'


def run_needed_steps(module_name: str, verilog_file, run_step) -> list[str]:
    """Run, in order, only the steps whose fingerprint or outputs differ from the
    record; each step's fingerprint is taken after the previous step ran, so an
    unchanged output stops the chain. run_step(cmd, label) runs one command and
    raises on failure. Returns the steps run."""
    verilog_file = str(Path(verilog_file).resolve())
    f = step_files(module_name, verilog_file)
    args = {'verilog': verilog_file, 'ast': f['ast'], 'mod': f['mod']}
    ran = []
    for step in STEPS:
        data = read_steps()
        rec = data.get(module_name) or {}
        r = rec.get(step)
        if (r and r.get('parts') == step_parts(step, module_name, verilog_file)
                and _out_mismatch(step, f, r) is None):
            continue
        run_step([glbls.vpython, _STEP_SCRIPT[step], args[step]],
                 f'{_STEP_SCRIPT[step][:-3]} ({Path(args[step]).name})')
        ran.append(step)
        data = read_steps()
        data.setdefault(module_name, {})[step] = _record(module_name, verilog_file, step)
        save_steps(data)
    skipped = [s for s in STEPS if s not in ran]
    if skipped:
        print(f'[deps] {module_name}: {", ".join(skipped)} step(s) up to date, not rerun')
    return ran


# ── staleness check ───────────────────────────────────────────────────────────

def is_stale(module_name, entry, verilog_file=None):
    """Return (is_stale: bool, reason: str).

    Decided by the step fingerprints (first_stale_step, 2026-11-19): stale when
    something a step reads -- its code, data files, input, the .v's included
    files, a contained cell's .mod -- or one of its outputs differs from what
    was recorded when it last ran. The reason names the step and the parts,
    e.g. "verilog step: include:TECH_DIG.inc changed".

    verilog_file: the caller's current netlist path, if it has one in hand
    (e.g. run_pipeline_if_needed, right after regenerating it); defaults to
    the path recorded at the last run. The .v is compared by content, so a
    copy at another path with the same text is not stale.
    """
    if verilog_file is None:
        verilog_file = entry.get('verilog')
    if not verilog_file:
        return True, 'no verilog path recorded'
    if not Path(verilog_file).exists():
        return True, 'verilog unreadable'
    step, reason = first_stale_step(module_name, verilog_file)
    return step is not None, reason


def stale_modules(deps):
    """Return [(name, entry, reason)] for every stale module in deps."""
    result = []
    for name, entry in deps.get('modules', {}).items():
        stale, reason = is_stale(name, entry)
        if stale:
            result.append((name, entry, reason))
    return result
