"""The dependencies of the programs in the source repos that sync/manifest.yaml copies by file and folder.

Used by sync/deps_ui.py; no window code here. Explained in docs/deps_ui.md, section 9.

Programs  one graph for all these repos together, as a program of one repo uses modules of another. A node is a file
          'simlib/lib/folders.py', a folder 'verilogparse/ver_lib/' (named in sync/prog_deps.yaml) or a Swift module
          'twoscmplt_swift:ArchSim'. What a file uses is read from the file itself: what it imports or includes, and the
          files it names in its text. What can't be read there is in sync/prog_deps.yaml.
States    what is different between a source and DigRepo's copy: STATES below. State and use together tell which
          programs a change concerns (beneath()).
Only files that changed since the last scan() are read again."""
import ast
import re
import sys
import warnings
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PurePosixPath

from dep_graph import copy_blobs, git, git_blobs, natural

# changed      in DigRepo, but the source's last commit has another version
# new          copied by the next update; DigRepo does not have it yet
# dropped      in DigRepo, but no longer copied: the next update moves it aside
# uncommitted  edited in the source since its last commit: an update copies the committed version
# missing      a file in DigRepo imports it, but the manifest does not copy it
# not_copied   a file in DigRepo names it in its text, but the manifest does not copy it. Often on purpose: the program
#              writes it, or works without it. Shown, but not counted in the rows above it
STATES = CHANGED, NEW, DROPPED, UNCOMMITTED, MISSING, NOT_COPIED = \
    'changed', 'new', 'dropped', 'uncommitted', 'missing', 'not_copied'

CODE = ('.py', '.sh', '.jl', '.rs')                         # files that can be programs or modules; Swift: whole modules
NAMED = re.compile(r'[\w./-]+\.(?:py|sh|jl|ya?ml|json|toml|inc|cfg|txt|dat|v|awk)\b')   # a file name in a text
BUILT = re.compile(r'\b(?:release|debug)/(\w+)')            # a program built from Swift or Rust: .build/release/ArchSim
COMMENT = re.compile(r'(?:^|(?<=\s))#.*')
RUST_COMMENT = re.compile(r'//.*')
RUST_MOD = re.compile(r'^\s*(?:pub(?:\([^)]*\))?\s+)?mod\s+(\w+)\s*;', re.M)
RUST_USE = re.compile(r'\b(crate|super|self|\w+_lib)::(\w+)(?:::(\w+))?')
RUST_MAIN = re.compile(r'^\s*(?:pub\s+)?fn\s+main\s*\(', re.M)
JULIA_USING = re.compile(r'^\s*(?:using|import)\s+\.*(\w+)', re.M)
JULIA_STRING = re.compile(r'"([^"\n]*)"')
BESIDE = ('.yaml', '.yml', '.json', '.html')                # a program's own settings and page: arch_run.py, arch_run.yaml
PROJECT = {'.rs': ('Cargo.toml', 'Cargo.lock'), '.jl': ('Project.toml', 'Manifest.toml')}   # what building it needs
SWIFT_TARGET = re.compile(r'\.(target|executableTarget|testTarget)\s*\(\s*name:\s*"(\w+)"')
JULIA_MODULE = re.compile(r'^\s*module\s+\w+', re.M)
STDLIB = set(sys.stdlib_module_names)
MAIN, LINES = 'main', 'lines'                               # how a file runs: read_python


def named(text):
  """The refs in one text of a program: ('name', file name), ('built', program), ('folder', name). A folder counts where it
  is a whole part of a relative path, or the end of a full one: '/x/Testbenches/NgSpice' does not mean SimLib's Testbenches."""
  refs = [('name', n) for n in NAMED.findall(text)] + [('built', n) for n in BUILT.findall(text)]
  if not re.search(r'\s', text.strip()):
    parts = [p for p in text.strip().split('/') if p]
    refs += [('folder', p) for p in (parts[-1:] if text.strip()[:1] in '/~' else parts)]
  return refs


def read_python(text):
  """(refs, how it runs) of a Python file. refs: ('import', module, level, names) and those of named().
  How it runs: MAIN, it has an `if __name__ == '__main__'` part; LINES, it has other statements that run; '' neither.
  Documentation strings are left out: they mention programs that the file does not use."""
  with warnings.catch_warnings():
    warnings.simplefilter('ignore')
    try:
      tree = ast.parse(text)
    except SyntaxError:
      return [], ''
  refs, documentation = [], set()
  for node in ast.walk(tree):
    if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
      documentation.add(id(node.value))
    if isinstance(node, ast.Import):
      refs += [('import', a.name, 0, ()) for a in node.names]
    elif isinstance(node, ast.ImportFrom):
      refs.append(('import', node.module or '', node.level, tuple(a.name for a in node.names)))
    elif isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in documentation:
      refs += named(node.value)
  definitions = (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Assign, ast.AnnAssign)
  body = [n for n in tree.body if not isinstance(n, definitions) and id(getattr(n, 'value', None)) not in documentation]
  if any(isinstance(n, ast.If) and '__name__' in ast.unparse(n.test) for n in body):
    return refs, MAIN
  runs = any(isinstance(n, (ast.For, ast.While, ast.With, ast.Expr)) and not is_path_line(n) for n in body)
  return refs, LINES if runs else ''


def is_path_line(node):
  """True for a line such as sys.path.insert(...), which modules have too."""
  return isinstance(node, ast.Expr) and 'path' in ast.unparse(node)[:40]


def read_rust(text):
  """The same for Rust: `mod x;` and the modules named in paths such as crate::archsim::R."""
  text = RUST_COMMENT.sub('', text)
  refs = [('mod', m) for m in RUST_MOD.findall(text)]
  refs += [('path', *m) for m in sorted(set(RUST_USE.findall(text)))]
  return refs, MAIN if RUST_MAIN.search(text) else ''


def read_julia(text):
  """The same for Julia: the files it includes and the modules it uses. One that defines a module is not run by itself."""
  text = COMMENT.sub('', text)
  refs = [('include' if s.endswith('.jl') else kind, n) for s in JULIA_STRING.findall(text) for kind, n in named(s) if kind == 'name'] + [('using', m) for m in JULIA_USING.findall(text)]
  return refs, '' if JULIA_MODULE.search(text) else LINES


def read_plain(text):
  """The same for a settings file or a shell script: the files named outside its comments."""
  words = COMMENT.sub('', text).replace('"', ' ').replace("'", ' ').replace(',', ' ').split()
  return [ref for w in words for ref in named(w)], LINES


READERS = {'.py': read_python, '.rs': read_rust, '.jl': read_julia, '.sh': read_plain, '.yaml': read_plain, '.yml': read_plain}


def balanced(text, start):
  """The text from the bracket at start to the one that closes it."""
  depth = 0
  for i in range(start, len(text)):
    depth += (text[i] == '(') - (text[i] == ')')
    if depth == 0:
      return text[start:i + 1]
  return text[start:]


def swift_targets(text):
  """{module: (kind, folder, modules it uses)} from Package.swift; kind: target, executableTarget or testTarget."""
  text = '\n'.join(re.sub(r'(?<!:)//.*', '', line) for line in text.splitlines())
  out, end = {}, 0
  for m in SWIFT_TARGET.finditer(text):
    if m.start() < end:                                     # .target(name: ...) among the dependencies of another one
      continue
    body = balanced(text, text.index('(', m.start()))
    end = m.start() + len(body)
    kind, name = m.groups()
    path = re.search(r'\bpath:\s*"([^"]+)"', body)
    folder = path.group(1) if path else ('Tests/' if kind == 'testTarget' else 'Sources/') + name
    used = re.search(r'\bdependencies:\s*\[(.*?)\]', body, re.S)
    out[name] = kind, folder, re.findall(r'"(\w+)"', used.group(1)) if used else []
  return {n: (kind, folder, [u for u in used if u in out]) for n, (kind, folder, used) in out.items()}


def count_below(state, users):
  """{key: Counter of the states of everything beneath it}, from {key: its STATES} and {key: what uses it}."""
  below = defaultdict(Counter)
  for key, found in state.items():
    if found[0] == NOT_COPIED:
      continue
    above, work = set(), list(users.get(key, ()))
    while work:
      user = work.pop()
      if user not in above and user != key:
        above.add(user)
        work += users.get(user, ())
    for user in above:
      below[user][found[0]] += 1
  return below


class Node:
  """One row of the tree. imports: what it can't run without; names: the files its text names or prog_deps.yaml lists."""

  def __init__(self, key, repo, path, kind):
    self.key, self.repo, self.path, self.kind = key, repo, path, kind   # kind: module, file, folder, swift
    self.imports, self.names = [], []
    self.program = self.test = False

  @property
  def uses(self):
    """Everything it uses: code first, then other files, each in natural order."""
    order = lambda k: (k.endswith('/') or not k.endswith(CODE), natural(k))
    return sorted({*self.imports, *self.names}, key=order)


class Programs:
  """The graph of all repos that the manifest copies by file and folder.

  repos: their entries in deps_ui.yaml (name, dest, look_in); sources: {name: folder}; digrepo: DigRepo's folder;
  select(name, folder): the files the manifest copies, and those it names that the source does not have;
  extra: the content of sync/prog_deps.yaml."""

  def __init__(self, repos, sources, digrepo, select, extra=None):
    self.repos = {r['name']: r for r in repos}
    self.folders = {n: Path(sources[n]).expanduser().resolve() for n in self.repos}
    self.digrepo, self.select, self.extra = Path(digrepo), select, extra or {}
    self.read = {}                                          # key -> (time, size, refs, runs): files already read
    self.stamp = None

  def full(self, key):
    """Full name of a file in its source repo."""
    node = self.nodes[key]
    return str(self.folders[node.repo] / node.path)

  # ── reading ───────────────────────────────────────────────────────────────

  def scan(self, always=False):
    """Read what changed since the last time. Returns True if anything did."""
    stamp = self._read_git()
    if stamp == self.stamp and not always:
      return False
    self.stamp = stamp
    if always:
      self.read = {}
    made = tuple(self.extra.get('generated') or ())
    self.by_name = defaultdict(list)                        # file name -> [(repo, path)], without what the programs write
    for repo, files in self.files.items():
      for path in files:
        if not f'{repo}/{path}'.startswith(made) or path in self.selected[repo]:
          self.by_name[path.rsplit('/', 1)[-1]].append((repo, path))
    self.settings = {repo: self._settings(repo) for repo in self.repos}
    self.nodes, self.unclear = {}, defaultdict(dict)        # unclear: {key: {name that fits several files: those files}}
    for repo in self.repos:
      self._swift(repo)
    self.wrong = []                                         # entries of prog_deps.yaml that fit nothing
    for name in [k for keys in (self.extra.get('folders') or {}).values() for k in keys]:
      if self._find(name) is None:
        self.wrong.append(name)
    work = [self._node(repo, path) for repo in self.repos for path in sorted(self.selected[repo])]
    work += [self._node(repo, path) for repo in self.repos for path in sorted(set(self.copy[repo]) - self.selected[repo])]
    self._listed(work)
    done = set()
    while work:
      node = work.pop()
      if node.key in done:
        continue
      done.add(node.key)
      self._read_node(node)
      work += [self.nodes[k] for k in node.imports if k not in done]   # an imported file that is not copied is read too
    self._users()
    self._states()
    return True

  def _read_git(self):
    """What git knows of the sources and of DigRepo's copy. Returns a stamp that changes when a file does."""
    self.files, self.head, self.copy, self.selected, self.edited, self.absent = {}, {}, {}, {}, {}, {}
    with ThreadPoolExecutor() as pool:                      # git does the work: all repos at once
      stamps = list(pool.map(self._read_repo, self.folders))
    return stamps

  def _read_repo(self, name):
    """_read_git for one repo."""
    folder = self.folders[name]
    status = [(l[:2], l[3:].split(' -> ')[-1].strip('"')) for l in
              git(folder, 'status', '--porcelain', '-uall').splitlines()]
    self.head[name] = git_blobs(folder, 'ls-tree', '-r', 'HEAD')
    self.edited[name] = {p for _, p in status}
    untracked = {p for code, p in status if code == '??'}
    self.files[name] = {p for p in {*self.head[name], *untracked} if (folder / p).is_file()}
    self.copy[name] = copy_blobs(self.digrepo, self.repos[name]['dest'])
    selected, self.absent[name] = self.select(name, folder)
    self.selected[name] = set(selected)
    stamp = [name, hash(frozenset(self.head[name].items())), hash(frozenset(self.copy[name].items())),
              frozenset(self.selected[name]), frozenset(status)]
    stamp += [self._time(name, p) for p in sorted(self.edited[name])]
    return stamp

  def _time(self, repo, path):
    """(time, size) of a file; None if it is gone."""
    f = self.folders[repo] / path
    if not f.is_file():
      return None
    s = f.stat()
    return s.st_mtime_ns, s.st_size

  def _node(self, repo, path):
    """The node of a file, made if there is none yet."""
    key = f'{repo}/{path}'
    if key not in self.nodes:
      node = self.nodes[key] = Node(key, repo, path, 'module' if path.endswith(CODE) else 'file')
      name = path.rsplit('/', 1)[-1]
      node.test = name.startswith('test_') or bool({'tests', 'test', 'Tests'} & set(path.split('/')[:-1]))
    return self.nodes[key]

  def _swift(self, repo):
    """A node for each module of a Swift package. Package.swift names the modules, not which file uses which file."""
    package = self.folders[repo] / 'Package.swift'
    if 'Package.swift' not in self.files[repo]:
      return
    for name, (kind, folder, used) in swift_targets(package.read_text(errors='replace')).items():
      node = self.nodes[f'{repo}:{name}'] = Node(f'{repo}:{name}', repo, folder, 'swift')
      node.program, node.test = kind == 'executableTarget', kind == 'testTarget'
      node.imports = [f'{repo}:{u}' for u in used]
      node.names = [self._node(repo, p).key for p in sorted(self.selected[repo]) if p.startswith(folder + '/')]
      if node.program or node.test:
        node.names += [self._node(repo, p).key for p in ('Package.swift', 'Package.resolved') if p in self.files[repo]]

  def _listed(self, work):
    """The uses listed in prog_deps.yaml; a name that ends in / is a folder: all files of it that are copied."""
    for user, used in (self.extra.get('uses') or {}).items():
      if self._find(user) is None:
        self.wrong.append(user)
        continue
      for name in used:
        node = self._find(name)
        if node is None:
          self.wrong.append(name)
          continue
        self._find(user).names.append(node.key)
        work.append(node)

  def _find(self, key):
    """The node with a key written as in prog_deps.yaml, or None."""
    if key in self.nodes:
      return self.nodes[key]
    repo, _, path = key.partition('/')
    if repo not in self.repos:
      return None
    if path.endswith('/'):
      inside = [p for p in sorted(self.selected[repo]) if p.startswith(path)]
      if inside:
        node = self.nodes[key] = Node(key, repo, path, 'folder')
        node.names = [self._node(repo, p).key for p in inside]
        return node
      return None
    return self._node(repo, path) if path in self.files[repo] else None

  def _read_node(self, node):
    """Fill in what a file uses."""
    suffix = PurePosixPath(node.path).suffix
    if node.kind not in ('module', 'file') or suffix not in READERS or node.path not in self.files[node.repo]:
      return
    if node.kind == 'file' and node.path not in self.settings[node.repo]:
      return
    time = self._time(node.repo, node.path)
    if self.read.get(node.key, (None,))[0] != time:
      text = (self.folders[node.repo] / node.path).read_text(errors='replace')
      self.read[node.key] = (time, *READERS[suffix](text))
    _, refs, runs = self.read[node.key]
    node.program = node.kind == 'module' and not node.path.endswith('__init__.py') and runs
    skip = set((self.extra.get('not_used') or {}).get(node.key, ()))
    imports, names = {}, {k: None for k in self._beside(node, runs)}
    for ref in refs:
      into = names if ref[0] in ('name', 'built', 'folder') else imports
      for target in self._resolve(node, ref):
        if target.key != node.key and target.key not in skip:
          into[target.key] = None
    node.imports = list({**dict.fromkeys(node.imports), **imports})
    node.names = [k for k in {**dict.fromkeys(node.names), **names} if k not in imports]

  def _beside(self, node, runs):
    """Files that belong to a code file without being named: its settings (same name, other ending), and for a Rust or
    Julia program the files above it that say how to build it."""
    if node.kind != 'module':
      return []
    stem, _, suffix = node.path.rpartition('.')
    out = [f'{stem}{end}' for end in BESIDE if f'{stem}{end}' in self.files[node.repo]]
    folder = PurePosixPath(node.path).parent
    for above in [folder, *folder.parents] if runs else []:
      found = [str(above / f) for f in PROJECT.get('.' + suffix, ()) if str(above / f) in self.files[node.repo]]
      out += found
    return [self._node(node.repo, p).key for p in out]

  def _settings(self, repo):
    """The settings files whose text is searched for file names: those beside the programs, not the data."""
    folders = set(self.repos[repo]['look_in'])
    return {p for p in self.selected[repo] if (p.rsplit('/', 1)[0] if '/' in p else '.') in folders}

  # ── from a name to a file ─────────────────────────────────────────────────

  def _resolve(self, node, ref):
    """The nodes of one reference; none for a package that is not in these repos."""
    kind = ref[0]
    if kind == 'import':
      return self._python(node, *ref[1:])
    if kind in ('name', 'include'):
      found = self._named(node, ref[1])
      return [found] if found else []
    if kind == 'built':
      swift = [self.nodes[f'{r}:{ref[1]}'] for r in self.repos if f'{r}:{ref[1]}' in self.nodes]
      return swift or [n for r in self.repos for n in self._first(r, [f'src/bin/{ref[1]}.rs'])]
    if kind == 'folder':
      keys = (self.extra.get('folders') or {}).get(ref[1], ())
      keys = [k for k in keys if k.startswith(node.repo + '/')] or keys
      return [n for n in map(self._find, keys) if n]
    folder = PurePosixPath(node.path).parent
    if kind == 'mod':
      top = folder if PurePosixPath(node.path).name in ('lib.rs', 'main.rs', 'mod.rs') else folder / PurePosixPath(node.path).stem
      return self._first(node.repo, [f'{top}/{ref[1]}.rs', f'{top}/{ref[1]}/mod.rs'])
    if kind == 'path':
      where, first, second = ref[1:]
      top = PurePosixPath('src') if where == 'crate' or where.endswith('_lib') else folder
      found = self._first(node.repo, [f'{top}/{first}/{second}.rs'])
      found += self._first(node.repo, [f'{top}/{first}.rs', f'{top}/{first}/mod.rs'])
      return found + (self._first(node.repo, ['src/lib.rs']) if where.endswith('_lib') else [])
    return self._first(node.repo, [f'{folder}/{ref[1]}.jl', f'{folder}/src/{ref[1]}.jl', f'{folder.parent}/src/{ref[1]}.jl'])

  def _first(self, repo, paths):
    """[the node of the first of these files that exists]"""
    for path in (str(PurePosixPath(p)) for p in paths):
      if path in self.files[repo]:
        return [self._node(repo, path)]
    return []

  def _python(self, node, module, level, names):
    """import MODULE, or from MODULE import NAMES: the module's file, and each name that is a file of its own."""
    if not level and module.split('.')[0] in STDLIB:
      return []
    folder = PurePosixPath(node.path).parent
    if level:
      for _ in range(level - 1):
        folder = folder.parent
      base = '/'.join(p for p in (str(folder), module.replace('.', '/')) if p and p != '.')
      paths = [base] + [f'{base}/{n}' for n in names]
      return [n for p in paths for n in self._first(node.repo, [f'{p}.py', f'{p}/__init__.py'])]
    found = [n for name in names for n in self._module(node, f'{module}.{name}', False)]
    return found + self._module(node, module, not found)

  def _module(self, node, module, anywhere):
    """The file of a Python module: beside the user, in the folders of look_in, then in the other repos the same way.
    anywhere: else a file of that name in any folder of the user's repo, for programs that add a folder while running."""
    path = module.replace('.', '/')
    folder = str(PurePosixPath(node.path).parent)
    for repo in [node.repo] + [r for r in self.repos if r != node.repo]:
      for top in ([folder] if repo == node.repo else []) + self.repos[repo]['look_in']:
        found = self._first(repo, [f'{top}/{path}{end}' for end in ('.py', '/__init__.py')])
        if found:
          return found + self._packages(repo, top, path)
    if '.' in module:                                       # a.b, where b may be a name inside a.py
      return self._module(node, module.rsplit('.', 1)[0], anywhere) if anywhere else []
    own = [p for r, p in self.by_name.get(f'{path}.py', ()) if r == node.repo]
    if anywhere and len(own) > 1:
      self.unclear[node.key][f'{path}.py'] = [f'{node.repo}/{p}' for p in own]
    return [self._node(node.repo, own[0])] if anywhere and len(own) == 1 else []

  def _packages(self, repo, top, path):
    """The __init__.py files Python runs on the way to a module: importing a/b/c.py runs those of a and a/b."""
    parts = path.split('/')[:-1]
    return [n for i in range(len(parts)) for n in self._first(repo, [f'{top}/{"/".join(parts[:i + 1])}/__init__.py'])]

  def _named(self, node, name):
    """The file a text names: the nearest that fits. One in the same folder comes first, then one of the same repo, then
    one of the others; within a repo a file that is copied, then one in the folders of look_in. None if it stays unclear."""
    ending = name.lstrip('./')
    fits = [(r, p) for r, p in self.by_name.get(ending.rsplit('/', 1)[-1], ()) if p == ending or p.endswith('/' + ending)]
    if not fits:
      return None
    folder = str(PurePosixPath(node.path).parent)

    def far(place):
      repo, path = place
      look = self.repos[repo]['look_in']
      where = str(PurePosixPath(path[:-len(ending)] or '.'))
      return (repo != node.repo, where != folder if repo == node.repo else True, path not in self.selected[repo],
              look.index(where) if where in look else len(look))
    ranks = Counter(far(p) for p in fits)
    best = min(fits, key=far)
    if ranks[far(best)] > 1:
      self.unclear[node.key][name] = [f'{r}/{p}' for r, p in fits]
      return None
    return self._node(*best)

  # ── what follows from it ──────────────────────────────────────────────────

  def _users(self):
    """users: what uses each node; reached: everything a program or a test uses, itself included."""
    self.users = defaultdict(set)
    for node in self.nodes.values():
      for used in node.uses:
        self.users[used].add(node.key)
    imported = {k for n in self.nodes.values() if not n.test for k in n.imports}
    more = set(self.extra.get('programs') or ())
    libraries = set(self.extra.get('libraries') or ())
    for node in self.nodes.values():
      in_digrepo = node.kind == 'swift' or node.path in self.selected[node.repo] or node.path in self.copy[node.repo]
      alone = node.key not in imported
      library = bool(libraries & set(node.path.split('/')[:-1]))
      runs = bool(node.program) and (alone or (node.program == MAIN and not library))
      node.program = in_digrepo and (node.key in more or runs)
    self.reached = set()
    work = [n.key for n in self.nodes.values() if n.program or (n.test and n.kind != 'file')]
    while work:
      key = work.pop()
      if key not in self.reached:
        self.reached.add(key)
        work += self.nodes[key].uses

  def programs(self, repo):
    """The programs of a repo: what can be run and no other module imports, and every file with a part
    `if __name__ == '__main__'` that is not in a folder of modules (libraries: in prog_deps.yaml)."""
    return self._sorted(n.key for n in self.nodes.values() if n.repo == repo and n.program and not n.test)

  def tests(self, repo):
    """The test programs and test modules of a repo that no other test imports."""
    used = {k for n in self.nodes.values() if n.test for k in n.imports}
    return self._sorted(n.key for n in self.nodes.values()
                        if n.repo == repo and n.test and n.kind != 'file' and n.key not in used
                        and (n.kind == 'swift' or n.path in self.selected[repo] or n.path in self.copy[repo]))

  def unused(self, repo):
    """{folder: [keys]} of the files in DigRepo, or copied by the next update, that no program or test leads to."""
    out = {}
    for path in sorted(self.selected[repo] | set(self.copy[repo]), key=natural):
      key = f'{repo}/{path}'
      if key not in self.reached:
        out.setdefault(str(PurePosixPath(path).parent), []).append(key)
    return out

  @staticmethod
  def _sorted(keys):
    """Keys in natural order, the files in the top folder of the repo first."""
    return sorted(keys, key=lambda k: (k.count('/') > 1, natural(k)))

  def reach(self, start):
    """Everything the nodes of start use, level by level, themselves included."""
    seen, work = set(), list(start)
    while work:
      key = work.pop()
      if key not in seen:
        seen.add(key)
        work += self.nodes[key].uses
    return seen

  # ── what is different in DigRepo ──────────────────────────────────────────

  def _states(self):
    """state: {key: its STATES}; below: {key: Counter of the states of everything beneath it}."""
    self.state = {}
    for key, node in self.nodes.items():
      if node.kind in ('module', 'file'):
        found = self._state(node)
        if found:
          self.state[key] = found
    self.below = count_below(self.state, self.users)

  def _state(self, node):
    """The STATES of one file, the most important first."""
    copy, head = self.copy[node.repo].get(node.path), self.head[node.repo].get(node.path)
    out = []
    if node.path in self.selected[node.repo]:
      if copy is None:
        out.append(NEW)
      elif head != copy:
        out.append(CHANGED)
      if node.path in self.edited[node.repo]:
        out.append(UNCOMMITTED)
    elif copy is not None:
      out.append(DROPPED)
    else:
      importers = [k for k in self.users[node.key] if node.key in self.nodes[k].imports]
      out.append(MISSING if importers else NOT_COPIED)
    return out

  def total(self, repo):
    """Counter of the states of a repo's own files."""
    return Counter(found[0] for key, found in self.state.items()
                   if self.nodes[key].repo == repo and found[0] != NOT_COPIED)

  def inside(self, keys):
    """Counter of the states of these files and everything beneath them, each file once."""
    return Counter(self.state[k][0] for k in self.reach(keys) if k in self.state and self.state[k][0] != NOT_COPIED)

  def due(self, repo):
    """The files of a repo that differ from DigRepo's copy, or are not committed, in natural order."""
    return self._sorted(k for k, found in self.state.items() if self.nodes[k].repo == repo and found[0] != NOT_COPIED)

  def plan(self, repo):
    """What an update does with a repo: the same parts as marks.plan(), and missing: used, but not copied."""
    out = {'add': [], 'change': [], 'remove': [], 'uncommitted': [], 'missing': []}
    parts = {NEW: 'add', CHANGED: 'change', DROPPED: 'remove', UNCOMMITTED: 'uncommitted', MISSING: 'missing'}
    for key, found in self.state.items():
      if self.nodes[key].repo == repo:
        for state in found:
          if state in parts:
            out[parts[state]].append(self.nodes[key].path)
    out = {part: sorted(files, key=natural) for part, files in out.items()}
    out['same'] = [p for p in self.selected[repo] if self.head[repo].get(p) == self.copy[repo].get(p)]
    out['absent'] = list(self.absent[repo])
    return out
