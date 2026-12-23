"""Copy the manifest's selection from the source repos into DigRepo: stage, check, commit.

usage: sync.py                 opens the window sync/deps_ui.py: choose, dry-run and update there
       sync.py --sources FILE [--dry-run] [--no-commit] [--accept-new]
       sync.py --sources FILE --check
       sync.py --sources FILE --add-extra SOURCE PATH... [--note TEXT]
       sync.py --sources FILE --remove-extra SOURCE PATH...
       sync.py --sources FILE --move-aside SOURCE PATH...
       sync.py --example [--debug [--stops F,G]]
  FILE: dev-only YAML, source name -> repo path (never copied); without --sources: sources_file in deps_ui.yaml.
  --only NAME...: only these sources; the copies of the others stay as they are.
The selection of a source is: its manifest files/dirs/cells, plus its entries in sync/extras.yaml (files
or folders added by hand), plus, for a source with `roots:` (testbench cells), the closure: every cell of
that source used by the roots, the extras and every staged schematic, followed through every level. The
closure's cells are recorded in sync/selection.lock.yaml (generated) with each source's SHA.
A source with `marks: true` follows sync/updates.yml instead (written by sync/deps_ui.py; sync/marks.py):
included cells are updated, excluded ones removed, all other files of the copy stay as they are.
Steps: 1 refuse if DigRepo has uncommitted changes or a source isn't a git repo; 2 stage each source's
selection from its committed HEAD (git archive; working-tree edits are never copied); 3 closure of the
sources with roots; a cell not in the lock file yet is held (exit 3) unless --accept-new; 4 dependency
check: every symbol a staged .sch uses, and the schematic of every staged symbol it uses, is staged or is
xschem's own; 5 run DigRepo's unit tests on the staged tree; 6 only if 3-5 pass: replace DigRepo's copy,
move files dropped from the selection aside (work/removed/<stamp>/, never deleted), write the lock file,
commit with the source SHAs. Exit 0 = committed or nothing to do; 1 = refused (nothing changed);
3 = held: new cells need --accept-new (nothing changed).
--move-aside: take files or folders out of the copy of a source with marks, and commit that.
--check: exit 0 if no selected file changed in any source since the SHA in the lock file and
manifest.yaml/extras.yaml are unchanged, else 1 (reads git and the lock file only).
--example: a sync of a tiny made-up source in a throw-away folder, every step printed (example: in
sync.yaml); with --debug, then the same run in the debugger. Explained: docs/sync.md."""
import argparse, fnmatch, hashlib, importlib.util, io, os, posixpath, re, shutil, subprocess, sys, tarfile
import tempfile, time
from contextlib import redirect_stdout
from pathlib import Path
from string import Template
import yaml

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)
SYNC = Path(__file__).resolve().parent
ROOT = SYNC.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(SYNC))
import digpaths  # noqa: E402
import marks  # noqa: E402

CFG = yaml.safe_load((SYNC / 'sync.yaml').read_text())
REF = re.compile(r'^C \{([^}]*)\}', re.M)
SCH_ATTR = re.compile(r'schematic=([^\s}"]+)')
LOCK = SYNC / 'selection.lock.yaml'
UPDATES = SYNC / 'updates.yml'


def git(repo, *args, binary=False):
  """Run git in repo; return its output (text, or bytes when binary). Stops the program if git fails."""
  r = subprocess.run(['git', '-C', str(repo), *args], capture_output=True, check=True)
  if binary:
    return r.stdout
  return r.stdout.decode()


def rel(path):
  """A path inside DigRepo, written from DigRepo's top folder (shorter, and the same on every machine)."""
  path = Path(path)
  if ROOT in path.parents:
    return str(path.relative_to(ROOT))
  return str(path)


def cell_of(r):
  """(top folder, cell name) of a file path: km_lib/sym/X.sym -> ('km_lib', 'X')."""
  p = Path(r)
  return p.parts[0], p.name.split('.')[0]


def excluded(r, excl):
  """True if the path matches one of the exclude patterns."""
  return any(fnmatch.fnmatch(r, x) for x in excl)


def select(repo, spec):
  """Tracked paths of the source chosen by the rules of one manifest entry (files, dirs, cells)."""
  tracked = [l for l in git(repo, 'ls-files').splitlines() if l]
  excl = spec.get('exclude', [])
  out = set(f for f in spec.get('files', []) if f in tracked)
  for d in spec.get('dirs', []):
    out |= {r for r in tracked if r.startswith(d + '/') and not excluded(r, excl)}
  for d, cells in (spec.get('cells') or {}).items():
    names = set(cells)
    out |= {r for r in tracked if r.startswith(d + '/') and not excluded(r, excl) and cell_of(r)[1] in names}
  chosen = sorted(out)
  missing = sorted(set(spec.get('files', [])) - set(tracked))
  return chosen, missing


def stage(repo, rels, dst, follow=()):
  """Copy the named paths (None = all) of the source's HEAD commit into the folder dst.
  follow: the extras. One that is a link to a full path is copied as the contents of the file it leads to."""
  dst.mkdir(parents=True, exist_ok=True)
  if rels is not None and not rels:
    return
  data = git(repo, 'archive', 'HEAD', *(['--', *rels] if rels else []), binary=True)
  if data:
    with tarfile.open(fileobj=io.BytesIO(data)) as t:
      links = [m for m in t if m.issym() and m.name in follow and Path(m.linkname).is_absolute()]
      t.extractall(dst, [m for m in t if m not in links], filter='data')
      for m in links:
        (dst / m.name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(m.linkname, dst / m.name)


def dep_check(lib, sharedir, roots=(), only=None):
  """Return manifest lines for what staged schematics need but the stage lacks.
  A ref resolves like xschem does: file-relative when it starts with '../' or './' (from the
  referring schematic's folder), else against xschem_library, xschem_library/devices, the extra
  roots (xschem_roots: stage-relative xschem_library_path roots) and the dest folder itself.
  only: check these schematics of lib, not all."""
  libpath = [Path(sharedir) / 'xschem_library', Path(sharedir) / 'xschem_library' / 'devices', *roots, lib]
  need = {}
  names = {f.name for f in lib.rglob('*') if f.is_file()}
  def found(ref, sch):
    if ref.startswith('../') or ref.startswith('./'):
      return (sch.parent / ref).resolve()
    return next(((d / ref) for d in libpath if (d / ref).is_file()), None)
  for sch in sorted(lib.rglob('*.sch') if only is None else [lib / r for r in only]):
    for ref in REF.findall(sch.read_text(errors='replace')):
      p = found(ref, sch)
      parts = Path(ref).parts
      user = str(sch.relative_to(lib))
      if p is None:
        need.setdefault(ref, set()).add(user)
        continue
      if lib in p.parents and p.suffix == '.sym':
        m = SCH_ATTR.search(p.read_text(errors='replace'))
        cand = Path(m.group(1)).name if m else Path(ref).with_suffix('.sch').name
        if cand not in names and len(parts) > 1:
          need.setdefault(f'{parts[0]}/sch/{cand}', set()).add(user)
  return need


def report_missing(repo, lib, need, spec, roots=()):
  """Follow the missing items through the source (every level) and print them as manifest lines.
  Return True if anything is missing; a schematic the source lacks too (a primitive or Verilog-only
  symbol, e.g. spice/sym/NMOS.sym) is not."""
  tracked = set(l for l in git(repo, 'ls-files').splitlines() if l)
  cells, unknown, seen = {}, {}, set()
  while need:
    add = []
    for ref, users in need.items():
      if ref in seen:
        continue
      seen.add(ref)
      folder, cell = cell_of(ref)
      if ref not in tracked:
        if ref.endswith('.sym'):
          unknown.setdefault(ref, set()).update(users)
        continue  # a missing .sch: the symbol is a primitive or Verilog-only, nothing to copy
      hits = [r for r in tracked if r.startswith(folder + '/') and cell_of(r)[1] == cell]
      cells.setdefault(folder, set()).add(cell)
      add += hits
    if not add:
      break
    stage(repo, add, lib)
    need = {k: v for k, v in dep_check(lib, CFG['xschem_sharedir'], roots).items() if k not in seen}
  if not cells and not unknown:
    return False
  print(CFG['missing_head'])
  for folder in sorted(cells):
    tag = '' if folder in (spec.get('cells') or {}) else '   # folder not in the manifest yet'
    print(f'    {folder}: [{", ".join(sorted(cells[folder]))}]{tag}')
  if unknown:
    print('  Not in the source repo at all (fix at the source):')
    for ref, users in sorted(unknown.items()):
      print(f'    {ref}    # used by {len(users)}, e.g. {sorted(users)[0]}')
  return True


def head_files(repo):
  """Paths tracked in the source's HEAD commit (what git archive HEAD copies)."""
  return [l for l in git(repo, 'ls-tree', '-r', '--name-only', 'HEAD').splitlines() if l]


def cat_files(repo, rels):
  """{rel: text} of the HEAD blobs named, read in one git cat-file --batch call."""
  if not rels:
    return {}
  rels = list(rels)
  ask = ''.join(f'HEAD:{r}\n' for r in rels).encode()
  data = subprocess.run(['git', '-C', str(repo), 'cat-file', '--batch'], input=ask, capture_output=True, check=True).stdout
  out, pos = {}, 0
  for r in rels:
    eol = data.index(b'\n', pos)
    head = data[pos:eol].split()
    pos = eol + 1
    if len(head) == 3:
      size = int(head[2])
      out[r] = data[pos:pos + size].decode(errors='replace')
      pos += size + 1
  return out


def extra_files(tracked, entries, excl=()):
  """Expand the extras entries (a tracked file, or a folder = every tracked file under it, minus
  the exclude patterns) -> (files, entries that match nothing)."""
  files, missing = set(), []
  tset = set(tracked)
  for e in entries or []:
    p = str(e['path']).rstrip('/')
    if p in tset:
      files.add(p)
      continue
    under = {r for r in tracked if r.startswith(p + '/') and not excluded(r, excl)}
    if under:
      files |= under
    else:
      missing.append(p)
  return files, missing


def cell_index(tracked, spec):
  """(folder, cell) -> its tracked files, for the folders the closure may draw from: every top
  folder of the source except the whole `dirs:` folders (those are copied whole anyway)."""
  excl = spec.get('exclude', [])
  whole = set(spec.get('dirs', []))
  idx = {}
  for r in tracked:
    p = Path(r)
    if len(p.parts) > 1 and p.parts[0] not in whole and not excluded(r, excl):
      idx.setdefault(cell_of(r), []).append(r)
  return idx


def closure(repo, spec, seeds, sharedir):
  """Cells of the source needed by the seeds, followed through every level.
  seeds: [(ref, user)], refs written in staged or root schematics (library-path refs such as
  km_lib/sym/X.sym). A ref resolves as xschem does: xschem's own libraries first, then this source.
  A symbol's schematic= attribute names a further cell. Returns {(folder, cell): first user}."""
  tracked = head_files(repo)
  tset = set(tracked)
  idx = cell_index(tracked, spec)
  shared = [Path(sharedir) / 'xschem_library', Path(sharedir) / 'xschem_library' / 'devices']
  found, work = {}, list(seeds)
  while work:
    syms, schs, nxt = [], [], []
    for ref, user in work:
      if ref.startswith('../') or ref.startswith('./') or ref not in tset:
        continue
      if any((d / ref).is_file() for d in shared):
        continue
      key = cell_of(ref)
      if key in idx and key not in found:
        found[key] = user
        schs += [r for r in idx[key] if r.endswith('.sch')]
      if ref.endswith('.sym'):
        syms.append((ref, user))
    text = cat_files(repo, set(schs) | {r for r, _ in syms})
    for r in schs:
      for ref in REF.findall(text.get(r, '')):
        if ref.startswith('../') or ref.startswith('./'):
          ref = posixpath.normpath(posixpath.join(posixpath.dirname(r), ref))
        nxt.append((ref, r))
    for r, user in syms:
      m = SCH_ATTR.search(text.get(r, ''))
      if m and m.group(1) in tset and cell_of(m.group(1)) not in found:
        nxt.append((m.group(1), user))
    work = nxt
  return found


def staged_refs(st, dests):
  """[(ref, user)] of every component ref in the staged schematics of the given dest folders."""
  out = []
  for d in dests:
    for sch in sorted((st / d).rglob('*.sch')):
      user = str(sch.relative_to(st))
      out += [(ref, user) for ref in REF.findall(sch.read_text(errors='replace'))]
  return out


def sha256(path):
  """SHA-256 of a file's bytes, or None if there is no such file."""
  if not path.is_file():
    return None
  return hashlib.sha256(path.read_bytes()).hexdigest()


def load_yaml(path):
  """The YAML file's content, or {} if it is missing or empty."""
  if not path.is_file():
    return {}
  return yaml.safe_load(path.read_text()) or {}


def write_lock(shas, cells):
  """Write sync/selection.lock.yaml: per source its SHA and (sources with roots) the closure's cells."""
  sources = {}
  for n, s in shas.items():
    sources[n] = {'sha': s}
    if n in cells:
      sources[n]['cells'] = {f: sorted(c) for f, c in sorted(cells[n].items())}
  lock = {'manifest_sha256': sha256(SYNC / 'manifest.yaml'), 'extras_sha256': sha256(SYNC / 'extras.yaml'),
          'updates_sha256': sha256(UPDATES), 'sources': sources}
  before = load_yaml(LOCK)
  names = yaml.safe_load((SYNC / 'manifest.yaml').read_text())
  skipped = {n: s for n, s in (before.get('sources') or {}).items() if n in names and n not in shas}
  if skipped:  # --only: what is recorded of the other sources stays, so --check still sees what they lack
    lock['sources'] = {n: {**skipped, **sources}[n] for n in names if n in {**skipped, **sources}}
    lock.update({k: before.get(k) for k in ('manifest_sha256', 'extras_sha256')})
  text = yaml.safe_dump(lock, sort_keys=False, width=110, default_flow_style=None)
  LOCK.write_text(CFG['lock_header'] + text)


def lock_cells(lock, name):
  """{(folder, cell)} the lock file records for one source."""
  entry = (lock.get('sources') or {}).get(name) or {}
  return {(f, c) for f, cs in (entry.get('cells') or {}).items() for c in cs}


def check(sources, manifest, extras):
  """--check: is a sync needed? Exit 0 = up to date, 1 = needed. Reads git and the lock file only."""
  lock = load_yaml(LOCK)
  if not lock:
    print(CFG['check_no_lock'])
    return 1
  stale = []
  for f in ('manifest', 'extras'):
    if lock.get(f'{f}_sha256') != sha256(SYNC / f'{f}.yaml'):
      stale.append(setTmplt(CFG['check_edited'], {'file': f'sync/{f}.yaml'}))
  P = digpaths.table(ROOT)
  for name, spec in manifest.items():
    repo = Path(sources[name])
    old = ((lock.get('sources') or {}).get(name) or {}).get('sha')
    head = git(repo, 'rev-parse', 'HEAD').strip()
    if spec.get('marks'):
      if old != head or lock.get('updates_sha256') != sha256(UPDATES):
        todo = marks_plan(name, repo, spec, P[spec['dest']].relative_to(ROOT))
        if todo['add'] or todo['change'] or todo['remove']:
          stale.append(setTmplt(CFG['check_marks'], {'name': name, **{k: len(todo[k]) for k in ('add', 'change', 'remove')}}))
      continue
    if old == head:
      continue
    if not old:
      stale.append(setTmplt(CFG['check_new_source'], {'name': name}))
      continue
    changed = [l for l in git(repo, 'diff', '--name-only', old, head).splitlines() if l]
    tracked = head_files(repo)
    sel = set(select(repo, spec)[0])
    sel |= extra_files(tracked, extras.get(name), spec.get('exclude', []))[0]
    keys = lock_cells(lock, name) | {(f, c) for f, cs in (spec.get('roots') or {}).items() for c in cs}
    sel |= {r for k, rs in cell_index(tracked, spec).items() if k in keys for r in rs}
    dest_rel = P[spec['dest']].relative_to(ROOT)
    sel |= {str(Path(p).relative_to(dest_rel)) for p in git(ROOT, 'ls-files', str(dest_rel)).splitlines() if p}
    hits = sorted(c for c in changed if c in sel)
    if hits:
      stale.append(setTmplt(CFG['check_changed'], {'name': name, 'n': len(hits), 'old': old[:10],
                                                  'head': head[:10], 'first': hits[0]}))
  if stale:
    print('\n'.join(stale))
    return 1
  print(CFG['check_up_to_date'])
  return 0


def marks_plan(name, repo, spec, dest_rel):
  """What the marks of sync/updates.yml mean for one source at its last commit (marks.plan)."""
  choice = marks.choice_at_head(name, repo, ROOT, str(dest_rel), CFG['xschem_sharedir'], stage, SYNC)
  return marks.plan(choice, ROOT, str(dest_rel), spec.get('exclude', []))


def stage_marks(name, repo, spec, st, dest_rel, extra):
  """Step 2 for a source with marks: st holds DigRepo's own copy already; take the excluded files out of it
  and put the new and changed files of the included cells (and the extras) in.
  Returns (files now staged, marks.plan's result)."""
  todo = marks_plan(name, repo, spec, dest_rel)
  for r in todo['remove']:
    if r not in extra:
      (st / dest_rel / r).unlink()  # inside this run's own staging folder
  stage(repo, sorted({*todo['add'], *todo['change'], *extra}), st / dest_rel, extra)
  for key, values in todo['problems']:
    print(f'{name}: ' + setTmplt(CFG[key], values))
  counts = {k: len(todo[k]) for k in ('add', 'change', 'remove', 'left')}
  cells = sum(len(c) for c in todo['cells'].values())
  print(setTmplt(CFG['marks_line'], {'name': name, 'cells': cells, **counts}))
  staged = {str(p.relative_to(st / dest_rel)) for p in (st / dest_rel).rglob('*') if p.is_file()}
  return staged, todo


def marks_dep_check(name, lib, todo, roots):
  """Step 4 for a source with marks: every symbol an included schematic uses is staged. Schematics without a
  mark are only counted. Returns True if something is missing."""
  included = [r for r in (*todo['add'], *todo['change'], *todo['same']) if r.endswith('.sch')]
  need = dep_check(lib, CFG['xschem_sharedir'], roots, included)
  bad = {ref: users for ref, users in need.items() if ref.endswith('.sym')}   # no .sch: a primitive
  for ref, users in sorted(bad.items()):
    print(setTmplt(CFG['marks_missing'], {'name': name, 'sch': sorted(users)[0], 'ref': ref}))
  others = [r for r in todo['left'] if r.endswith('.sch')]
  lacking = {u for ref, users in dep_check(lib, CFG['xschem_sharedir'], roots, others).items()
             if ref.endswith('.sym') for u in users}
  if lacking:
    print(setTmplt(CFG['marks_leftover'], {'name': name, 'n': len(lacking)}))
  return bool(bad)


def move_aside(manifest, name, paths):
  """--move-aside: take files or folders out of the copy of a source with marks, and commit only that. A file
  that was moved by hand already is taken as moved."""
  spec = manifest.get(name) or {}
  if not spec.get('marks'):
    print(setTmplt(CFG['aside_not_marks'], {'name': name}))
    return 1
  P = digpaths.table(ROOT)
  dest_rel = P[spec['dest']].relative_to(ROOT)
  aside = P['work'] / 'removed' / time.strftime('%Y-%m-%d_%H%M%S')
  where = [str(dest_rel / p.rstrip('/')) for p in paths]
  n = 0
  for path in where:
    tracked = [r for r in git(ROOT, 'ls-files', path).splitlines() if r]
    if not tracked or Path(path) == dest_rel:
      print(setTmplt(CFG['aside_nothing'], {'name': name, 'path': path}))
      return 1
    n += len(tracked)
  for path in where:
    for r in git(ROOT, 'ls-files', path).splitlines():
      if (ROOT / r).is_file():
        (aside / r).parent.mkdir(parents=True, exist_ok=True)
        shutil.move(ROOT / r, aside / r)
  values = {'name': name, 'paths': ', '.join(paths), 'n': n, 'aside': rel(P['work'] / 'removed')}
  msg = setTmplt(CFG['aside_msg'], values)
  subprocess.run(['git', '-C', str(ROOT), 'commit', '-q', '-m', msg, '--', *where], check=True)
  print(msg)
  return 0


def edit_extras(sources, name, paths, note, remove=False):
  """--add-extra / --remove-extra: change sync/extras.yaml (each path checked against the source)."""
  extras = load_yaml(SYNC / 'extras.yaml')
  entries = list(extras.get(name) or [])
  have = {str(e['path']).rstrip('/') for e in entries}
  bad = False
  if remove:
    gone = {p.rstrip('/') for p in paths}
    for p in sorted(gone - have):
      print(setTmplt(CFG['extras_not_listed'], {'name': name, 'path': p}))
      bad = True
    entries = [e for e in entries if str(e['path']).rstrip('/') not in gone]
  else:
    if name not in sources:
      print(setTmplt(CFG['extras_no_source'], {'name': name}))
      return 1
    tracked = head_files(Path(sources[name]))
    for p in paths:
      p = p.rstrip('/')
      if p in have:
        print(setTmplt(CFG['extras_already'], {'name': name, 'path': p}))
        continue
      files, missing = extra_files(tracked, [{'path': p}])
      if missing:
        print(setTmplt(CFG['extras_untracked'], {'name': name, 'path': p}))
        bad = True
        continue
      entries.append({'path': p, 'added': time.strftime('%Y-%m-%d'), 'note': note or ''})
      print(setTmplt(CFG['extras_added'], {'name': name, 'path': p, 'n': len(files)}))
  if entries:
    extras[name] = entries
  else:
    extras.pop(name, None)
  body = yaml.safe_dump(extras, sort_keys=False) if extras else ''
  (SYNC / 'extras.yaml').write_text(CFG['extras_header'] + body)
  return 1 if bad else 0


def run_tests(tree):
  """Run DigRepo's unit tests (tests/) inside the staged tree: (passed, last line of their report)."""
  tests = tree / 'tests'
  if not tests.is_dir():
    return True, 'no tests/ folder'
  r = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', str(tests), '-t', str(tree)],
                     capture_output=True, text=True, cwd=tree)
  return r.returncode == 0, (r.stdout + r.stderr).strip().splitlines()[-1:]


def stage_rules(sources, manifest, extras, st, P):
  """Step 2: stage each source's rule-based selection plus its extras into the staging folder st.
  Returns (shas, plan, ex_keys, todos, bad): plan = [(source, dest folder, set of staged paths)],
  todos = {source with marks: marks.plan's result}."""
  shas, plan, ex_keys, todos, bad = {}, [], {}, {}, False
  for name, spec in manifest.items():
    repo = Path(sources[name])
    if git(repo, 'status', '--porcelain', '--untracked-files=no').strip():
      print(f'note: {name} has uncommitted changes; only its HEAD is copied')
    shas[name] = git(repo, 'rev-parse', 'HEAD').strip()
    rels, missing = select(repo, spec)
    ex, ex_missing = extra_files(head_files(repo), extras.get(name), spec.get('exclude', []))
    if missing:
      print(f'{name}: manifest files not tracked in the source: {missing}')
      bad = True
    if ex_missing:
      print(setTmplt(CFG['extras_missing'], {'name': name, 'paths': ex_missing}))
      bad = True
    rels = sorted(set(rels) | ex)
    ex_keys[name] = {cell_of(r) for r in ex if '/' in r}
    dest_rel = P[spec['dest']].relative_to(ROOT)
    if spec.get('marks'):
      staged, todos[name] = stage_marks(name, repo, spec, st, dest_rel, ex)
      bad = bad or bool(todos[name]['problems'])
      plan.append((name, dest_rel, staged))
      continue
    if (st / dest_rel).exists():
      shutil.rmtree(st / dest_rel)  # inside this run's own staging folder
    stage(repo, rels, st / dest_rel, ex)
    print(f'{name} @ {shas[name][:10]}: {len(rels)} files staged -> {dest_rel}/')
    plan.append((name, dest_rel, set(rels)))
  return shas, plan, ex_keys, todos, bad


def grow(sources, manifest, plan, ex_keys, todos, st, accept_new):
  """Step 3: for each source with roots, stage every cell the roots, the extras and the staged
  schematics need (the closure). Cells not in the lock file yet are held unless accept_new.
  Changes plan in place; returns (cells, held, news, lefts, bad)."""
  lock = load_yaml(LOCK)
  cells, held, news, lefts, bad = {}, False, [], [], False
  for i, (name, dest_rel, rels) in enumerate(plan):
    spec = manifest[name]
    if name in todos:
      cells[name], new = todos[name]['cells'], todos[name]['new']
      news += new
      lefts += todos[name]['gone']
      if new and not accept_new:
        held = True
        print(setTmplt(CFG['held_head'], {'name': name, 'n': len(new)}) + ''.join(f'\n    {k}' for k in new))
      continue
    if 'roots' not in spec:
      continue
    repo = Path(sources[name])
    idx = cell_index(head_files(repo), spec)
    seeds = []
    for folder, names in (spec.get('roots') or {}).items():
      for c in names:
        if (folder, c) not in idx:
          print(setTmplt(CFG['root_missing'], {'name': name, 'cell': f'{folder}/{c}'}))
          bad = True
        else:
          seeds.append((idx[(folder, c)][0], 'root'))
    seeds += [(r, 'staged symbol') for r in sorted(rels) if r.endswith('.sym')]
    seeds += staged_refs(st, [d for _, d, _ in plan])
    found = closure(repo, spec, seeds, CFG['xschem_sharedir'])
    before = lock_cells(lock, name)
    new = sorted(k for k in found if k not in before and k not in ex_keys[name])  # extras: approved
    left = sorted(before - set(found))
    news += [f'{f}/{c}' for f, c in new]
    lefts += [f'{f}/{c}' for f, c in left]
    if new and not accept_new:
      held = True
      print(setTmplt(CFG['held_head'], {'name': name, 'n': len(new)}))
      for k in new:
        print(f'    {k[0]}/{k[1]}    # needed by {found[k]}')
    add = sorted({r for k in found for r in idx[k]} - rels)
    stage(repo, add, st / dest_rel)
    plan[i] = (name, dest_rel, rels | set(add))
    cells[name] = {}
    for f, c in found:
      cells[name].setdefault(f, set()).add(c)
    print(setTmplt(CFG['closure_line'], {'name': name, 'cells': len(found), 'files': len(add),
                                         'new': len(new), 'left': len(left)}))
  return cells, held, news, lefts, bad


def apply_plan(plan, st, aside):
  """Step 6: make DigRepo's copied folders equal to the stage. A file no longer selected is moved
  to aside (never deleted). Returns (added, changed, removed) file counts."""
  added = changed = removed = 0
  for name, dest_rel, rels in plan:
    have = {str(Path(p).relative_to(dest_rel)) for p in git(ROOT, 'ls-files', str(dest_rel)).splitlines() if p}
    for r in sorted(have - rels):
      src = ROOT / dest_rel / r
      tgt = aside / dest_rel / r
      tgt.parent.mkdir(parents=True, exist_ok=True)
      shutil.move(src, tgt)
      removed += 1
      print(f'removed from selection, moved aside: {dest_rel / r} -> {rel(tgt)}')
    for r in sorted(rels):
      s = st / dest_rel / r
      t = ROOT / dest_rel / r
      if not t.exists():
        added += 1
      elif t.read_bytes() != s.read_bytes():
        changed += 1
      else:
        continue
      t.parent.mkdir(parents=True, exist_ok=True)
      shutil.copy2(s, t)
  return added, changed, removed


def sync(a, sources, manifest, extras, others=()):
  """Steps 1 to 6 of a sync (see the top of this file). Returns the exit code.
  others: the manifest entries left out by --only; their copies are only checked against the new stage."""
  P = digpaths.table(ROOT)
  own = str(UPDATES.relative_to(ROOT))  # the marks: committed with the sync that follows them
  if [l for l in git(ROOT, 'status', '--porcelain', '--untracked-files=no').splitlines() if l[3:] != own]:
    print('refused: DigRepo has uncommitted changes')
    return 1
  stamp = a.stamp or time.strftime('%Y-%m-%d_%H%M%S')
  st = P['work'] / 'staging' / stamp
  stage(ROOT, None, st)  # DigRepo's own HEAD; each source's dest is then replaced below
  roots = [st / r for r in CFG.get('xschem_roots', ())]  # stage-relative xschem_library_path roots
  shas, plan, ex_keys, todos, bad = stage_rules(sources, manifest, extras, st, P)
  cells, held, news, lefts, bad_roots = grow(sources, manifest, plan, ex_keys, todos, st, a.accept_new)
  bad = bad or bad_roots
  for name, dest_rel, rels in plan:
    if name in todos:
      bad = marks_dep_check(name, st / dest_rel, todos[name], roots) or bad
      continue
    need = dep_check(st / dest_rel, CFG['xschem_sharedir'], roots)
    if need and report_missing(Path(sources[name]), st / dest_rel, need, manifest[name], roots):
      bad = True
  for name, spec in dict(others).items():
    lib = st / P[spec['dest']].relative_to(ROOT)
    need = dep_check(lib, CFG['xschem_sharedir'], roots) if lib.is_dir() and not spec.get('marks') else {}
    if need and report_missing(Path(sources[name]), lib, need, spec, roots):
      bad = True
  ok, msg = run_tests(st)
  print(f'unit tests: {"pass" if ok else "FAIL"} ({msg})')
  if bad or not ok:
    print(f'refused: nothing changed in DigRepo (stage kept in {rel(st)})')
    return 1
  if held:
    print(setTmplt(CFG['held_tail'], {'stage': rel(st)}))
    return 3
  if a.dry_run:
    print(f'dry run: stage in {rel(st)}')
    return 0
  added, changed, removed = apply_plan(plan, st, P['work'] / 'removed' / stamp)
  write_lock(shas, cells)
  marks.finish(todos, SYNC)
  dests = [str(d) for _, d, _ in plan]
  dests += [own] if UPDATES.is_file() else []
  subprocess.run(['git', '-C', str(ROOT), 'add', '-A', '--', *dests, str(LOCK.relative_to(ROOT))], check=True)
  if not git(ROOT, 'status', '--porcelain').strip():
    print('nothing to commit: DigRepo already matches the sources')
    return 0
  if a.no_commit:
    print('applied, not committed (--no-commit)')
    return 0
  cell_lines = setTmplt(CFG['commit_cells'], {'new': ', '.join(news) or '-', 'left': ', '.join(lefts) or '-'})
  sha_lines = '\n'.join(f'  {n} {s}' for n, s in shas.items())
  msg = setTmplt(CFG['commit_msg'], {'sources': ', '.join(shas), 'added': added, 'changed': changed,
                                     'removed': removed, 'shas': sha_lines, 'cells': cell_lines})
  subprocess.run(['git', '-C', str(ROOT), 'commit', '-q', '-m', msg], check=True)
  print(f'committed: added {added}, changed {changed}, removed {removed}')
  return 0


def example(top):
  """--example: build the example of sync.yaml in the folder top: a source repo, and a DigRepo made of
  this DigRepo's sync/, digpaths.py, paths.yaml and .gitignore, synced once already. Then the source
  is changed and committed. Returns (the example DigRepo's sync.py as a module, the arguments to show)."""
  ex = CFG['example']
  os.environ.update(ex['git_env'])  # fixed names and dates: the same commit SHAs on every run
  src = top / 'source'
  dig = top / 'DigRepo'
  for path, text in ex['source'].items():
    (src / path).parent.mkdir(parents=True, exist_ok=True)
    (src / path).write_text(text)
  git(top, 'init', '-q', '-b', 'main', str(src))
  git(src, 'add', '-A')
  git(src, 'commit', '-q', '-m', 'example source')
  dig.mkdir()
  for f in ('digpaths.py', 'paths.yaml', '.gitignore'):
    shutil.copy2(ROOT / f, dig / f)
  skip = shutil.ignore_patterns('tests', '__pycache__', 'extras.yaml', 'selection.lock.yaml', 'manifest.yaml',
                                'updates.yml')
  shutil.copytree(SYNC, dig / 'sync', ignore=skip)
  (dig / 'sync/manifest.yaml').write_text(yaml.safe_dump(ex['manifest'], sort_keys=False))
  (dig / 'sync/extras.yaml').write_text(CFG['extras_header'] + yaml.safe_dump(ex['extras'], sort_keys=False))
  sources = top / 'sources.yaml'
  sources.write_text(yaml.safe_dump({name: str(src) for name in ex['manifest']}))
  git(top, 'init', '-q', '-b', 'main', str(dig))
  git(dig, 'add', '-A')
  git(dig, 'commit', '-q', '-m', 'example DigRepo')
  spec = importlib.util.spec_from_file_location('sync_example', dig / 'sync/sync.py')
  copy = importlib.util.module_from_spec(spec)
  spec.loader.exec_module(copy)
  with redirect_stdout(io.StringIO()):  # the first sync is set-up; only the second one is shown
    copy.main(['--sources', str(sources), '--accept-new', '--stamp', 'first'])
  for path, text in ex['change'].items():
    (src / path).write_text(text)
  git(src, 'commit', '-q', '-am', 'example change')
  return copy, ['--sources', str(sources), '--accept-new', '--stamp', 'example']


def show(a):
  """--example: print every step of the example's sync; with --debug, then run it again in the debugger."""
  sys.path.insert(0, str(ROOT / 'carrysave' / 'lib'))
  import step_by_step as sbs
  top = Path(tempfile.mkdtemp(prefix='sync_example_'))
  copy, args = example(top)
  sbs.show_example(copy.__file__, copy.main, args, CFG, {}, {})
  if a.debug:
    top2 = Path(tempfile.mkdtemp(prefix='sync_example_'))
    copy2, args2 = example(top2)
    stops = [s for s in a.stops.split(',') if s]
    head = setTmplt(CFG['texts']['debug_head'], {'top': top2, 'stops': '$stops'})
    sbs.debug(copy2.__file__, copy2.main, args2, stops, head)
  return 0


def main(argv=None):
  if argv is None and len(sys.argv) == 1:
    import deps_ui
    return deps_ui.main()
  ap = argparse.ArgumentParser()
  ap.add_argument('--sources')
  ap.add_argument('--dry-run', action='store_true', help='stage and check only')
  ap.add_argument('--only', nargs='+', metavar='SOURCE', help='only these sources')
  ap.add_argument('--no-commit', action='store_true', help='apply to the tree, do not commit')
  ap.add_argument('--accept-new', action='store_true', help='publish cells the closure newly needs')
  ap.add_argument('--check', action='store_true', help='only report whether a sync is needed (exit 0 = no)')
  ap.add_argument('--add-extra', nargs='+', metavar='SOURCE PATH', help='add paths to sync/extras.yaml')
  ap.add_argument('--remove-extra', nargs='+', metavar='SOURCE PATH', help='remove paths from sync/extras.yaml')
  ap.add_argument('--move-aside', nargs='+', metavar='SOURCE PATH', help='take files or folders out of the copy')
  ap.add_argument('--note', default='', help='with --add-extra: why the paths are added')
  ap.add_argument('--stamp', help='name of the staging folder (default: date and time)')
  ap.add_argument('--example', action='store_true', help='print every step of a small made-up sync')
  ap.add_argument('--debug', action='store_true', help='with --example: then step through it in the debugger')
  ap.add_argument('--stops', default=','.join(CFG['example']['stops']), help='functions to stop in, comma-separated')
  a = ap.parse_args(argv)
  if a.example:
    return show(a)
  if not a.sources:
    a.sources = Path(load_yaml(SYNC / 'deps_ui.yaml')['sources_file']).expanduser()
  sources = yaml.safe_load(Path(a.sources).read_text())
  manifest = yaml.safe_load((SYNC / 'manifest.yaml').read_text())
  others = {}
  if a.only:
    if set(a.only) - set(manifest):
      ap.error(f'--only: not in the manifest: {sorted(set(a.only) - set(manifest))}')
    others = {n: s for n, s in manifest.items() if n not in a.only}
    manifest = {n: s for n, s in manifest.items() if n in a.only}
  extras = load_yaml(SYNC / 'extras.yaml')
  if a.add_extra or a.remove_extra:
    args = a.add_extra or a.remove_extra
    if len(args) < 2:
      print(CFG['extras_usage'])
      return 1
    return edit_extras(sources, args[0], args[1:], a.note, remove=bool(a.remove_extra))
  if a.move_aside:
    if len(a.move_aside) < 2:
      print(CFG['aside_usage'])
      return 1
    return move_aside(manifest, a.move_aside[0], a.move_aside[1:])
  if a.check:
    return check(sources, manifest, extras)
  return sync(a, sources, manifest, extras, others)


if __name__ == '__main__':
  sys.exit(main())
