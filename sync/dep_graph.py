"""The dependency graph of a source repo, and what the marks in it (include, exclude, partial) mean.

Used by sync/deps_ui.py; no window code here. Explained in docs/deps_ui.md.

Graph    read from the schematics (.sch) and symbols (.sym) themselves at every call of scan(), so it is
         never out of date. A cell is 'folder/NAME' (km_lib/CLA8); its files are folder/sch/NAME.sch and
         folder/sym/NAME.sym; its uses are the cells whose symbols it places.
Choice   the marks set by hand ({key: mark}) and what follows from them for every other cell (status())."""
import fnmatch
import re
import subprocess
from collections import Counter, namedtuple
from functools import lru_cache
from pathlib import Path
from string import Template

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

INCLUDE, EXCLUDE, PARTIAL, IGNORE = 'include', 'exclude', 'partial', 'ignore'
MARKS = (INCLUDE, EXCLUDE, PARTIAL)

# a component line of a schematic: C {symbol} x y rot flip {attributes, possibly on several lines}
COMPONENT = re.compile(r'^C \{([^}]*)\}([^\n]*(?:\n(?![A-Z] )[^\n]*)*)', re.M)
SCHEMATIC = re.compile(r'schematic=\\?"?([^\s}"\\]+)')        # attribute: the schematic of a symbol
VERILOG_INCLUDE = re.compile(r'include[^\n]*?abs_sym_path\s+([^\s\]]+)')   # attribute: a Verilog file
MODEL = re.compile(r'\bMODEL=(\w+)')                            # attribute: the Verilog module's name
MODULE = re.compile(r'^\s*module\s+(\w+)', re.M)
TYPE = re.compile(r'^(?:K \{)?type=(\w+)', re.M)
LIBRARY_LINE = re.compile(r'^\s*append\s+XSCHEM_LIBRARY_PATH\s+:(\S+)', re.M)

# where: the file that names the missing file; ref: the name as written there; found: '' or the full path
# of the file outside the repo that xschem would use on this machine
Fault = namedtuple('Fault', 'where ref found')


class Cell:
  """One cell: its files, the cells it uses, its kind (bench, circuit, symbol, label, verilog, file), its faults.
  Kind file: a file of DigRepo's copy that is neither a schematic nor a symbol; its key is its path."""

  def __init__(self, key):
    self.key = key
    self.files = []
    self.uses = []
    self.kind = 'symbol'
    self.faults = []

  @property
  def name(self):
    """The cell's name without its folder."""
    return Path(self.key).stem if self.key.endswith(('.sch', '.sym')) else self.key.rsplit('/', 1)[-1]


def git(repo, *args):
  """Output of a git command in repo, as text."""
  r = subprocess.run(['git', '-C', str(repo), *args], capture_output=True, check=True)
  return r.stdout.decode()


@lru_cache(maxsize=None)
def natural(s):
  """Sort key that puts CLA8 before CLA16."""
  return [(0, int(p), '') if p.isdigit() else (1, 0, p.lower()) for p in re.split(r'(\d+)', s) if p]


@lru_cache(maxsize=None)
def key_of(path):
  """km_lib/sym/CLA8.sym -> km_lib/CLA8; a file that is not in a sch or sym folder keeps its folder.
  A file in the other kind's folder (km_lib/sym/X.sch) is a cell of its own, named by its whole path:
  most such files are leftovers, so it belongs to a branch only where a schematic really uses it."""
  p = Path(path)
  folder = p.parent
  if folder.name in ('sch', 'sym'):
    if p.suffix != '.' + folder.name:
      return str(path)
    folder = folder.parent
  return str(folder / p.stem)


def library_folders(xschemrc, sharedir):
  """The folders of XSCHEM_LIBRARY_PATH in the user's xschemrc: where xschem looks on this machine."""
  rc = Path(xschemrc).expanduser()
  if not rc.is_file():
    return []
  names = LIBRARY_LINE.findall(rc.read_text(errors='replace'))
  return [Path(n.replace('${XSCHEM_SHAREDIR}', str(sharedir))).expanduser() for n in names]


class Graph:
  """All cells of one source repo. cfg: this repo's entry in deps_ui.yaml."""

  def __init__(self, repo, cfg, sharedir, xschemrc):
    self.repo = Path(repo).resolve()
    self.cfg = cfg
    self.own = [Path(sharedir) / 'xschem_library', Path(sharedir) / 'xschem_library' / 'devices']
    self.outside = library_folders(xschemrc, sharedir)
    self.cells = {}
    self.stamp = None
    self.benches = []                                       # the test benches, in natural order

  def _paths(self):
    """Every schematic, symbol and top-level Verilog model file, relative to the repo."""
    out = []
    for folder in self.cfg['folders']:
      for sub in ('sch', 'sym'):
        out += (self.repo / folder / sub).glob('*.sch')
        out += (self.repo / folder / sub).glob('*.sym')
      out += (self.repo / folder).glob('*.sym')        # custom_devs keeps its symbols without a sym folder
    out += [self.repo / f for f in self.cfg['verilog_models']]
    return sorted(p for p in out if p.is_file())

  def _stamp(self, paths):
    """Changes whenever a file is added, removed or saved."""
    out = []
    for p in paths:
      s = p.stat()
      out.append((str(p), s.st_mtime_ns, s.st_size))
    return out

  def _resolve(self, ref):
    """What xschem finds for a name written in a schematic: a path in this repo, '' (xschem's own file),
    or None (not in the repo and not part of xschem). Remembered, as the same names come back often."""
    if ref not in self.resolved:
      self.resolved[ref] = self._look_up(ref)
    return self.resolved[ref]

  def _look_up(self, ref):
    """_resolve without the memory."""
    inside = re.sub(r'^(\.\./)+(' + re.escape(self.repo.name) + '/)?', '', ref)
    if inside in self.texts:
      return inside
    if any((d / ref).is_file() for d in self.own):
      return ''
    return None

  def _outside(self, ref):
    """Full path of the file outside the repo that this machine's xschem uses for ref, or ''."""
    if Path(ref).is_absolute():
      return ref if Path(ref).is_file() else ''
    return next((str(d / ref) for d in self.outside if (d / ref).is_file()), '')

  def scan(self, always=False):
    """Read all files again if any of them changed, or always. Returns True if the graph was rebuilt."""
    paths = self._paths()
    stamp = self._stamp(paths)
    if stamp == self.stamp and not always:
      return False
    self.stamp = stamp
    self.texts = {str(p.relative_to(self.repo)): p.read_text(errors='replace') for p in paths}
    self.resolved = {}
    models = {}                                          # Verilog module -> the model file that defines it
    for f in self.cfg['verilog_models']:
      for m in MODULE.findall(self.texts.get(f, '')):
        models.setdefault(m, f)
    self.cells = {}
    for f in self.cfg['verilog_models']:
      if f in self.texts:
        cell = self.cells[f] = Cell(f)
        cell.files, cell.kind = [f], 'verilog'
    for f in self.texts:
      if f not in self.cells:
        self.cells.setdefault(key_of(f), Cell(key_of(f))).files.append(f)
    self.benches = self._find_benches()
    for bench in self.benches:
      own = f'{self.cfg["bench_folder"]}/sch/{self.cells[bench].name}.sym'
      if own in self.cells:                                 # its symbol, saved beside the schematic
        self.cells[bench].files += self.cells.pop(own).files
    for cell in list(self.cells.values()):
      if cell.kind != 'verilog':
        self._read_cell(cell, models)
    return True

  def _read_cell(self, cell, models):
    """Fill in uses, kind and faults of one cell from the text of its files."""
    uses = set()
    has_schematic = False
    names = {cell.name}
    for f in cell.files:
      text = self.texts[f]
      if f.endswith('.sym'):
        t = TYPE.search(text)
        if t and t.group(1) == 'label':
          cell.kind = 'label'
        names |= set(MODEL.findall(text))
        m = SCHEMATIC.search(text)
        target = m and self._resolve(m.group(1))           # may be absent: a symbol with only a model
        if target:
          uses.add(key_of(target))
          has_schematic = True
        beside = f[:-4] + '.sch'                          # without the attribute xschem looks beside the symbol
        if not m and beside in self.texts and f'{cell.key.rsplit("/", 1)[0]}/sch/{cell.name}.sch' not in self.texts:
          uses.add(key_of(beside))
          has_schematic = True
        for ref in VERILOG_INCLUDE.findall(text):
          if self._resolve(ref) is None:
            cell.faults.append(Fault(f, ref, self._outside(ref)))
        continue
      has_schematic = True
      for ref, attributes in COMPONENT.findall(text):
        m = SCHEMATIC.search(attributes)
        for r in [ref] + ([m.group(1)] if m else []):
          target = self._resolve(r)
          if target is None:
            fault = Fault(f, r, self._outside(r))
            if fault not in cell.faults:
              cell.faults.append(fault)
          elif target:
            uses.add(key_of(target))
    if not (has_schematic and cell.key.startswith(self.cfg['bench_folder'] + '/')):
      uses |= {models[n] for n in names if n in models}
    if has_schematic and cell.kind != 'label':
      cell.kind = 'circuit'
    if cell.key in self.benches:
      cell.kind = 'bench'
    uses.discard(cell.key)
    cell.uses = sorted((u for u in uses if u in self.cells), key=self.order)

  def _find_benches(self):
    """The cells of bench_folder that start with bench_prefix and have a schematic, in natural order."""
    folder, start = self.cfg['bench_folder'], self.cfg['bench_prefix']
    found = [k for k, c in self.cells.items()
             if k.startswith(f'{folder}/{start}') and f'{folder}/sch/{c.name}.sch' in c.files]
    return sorted(found, key=natural)

  def add_files(self, paths):
    """Make a cell of kind file for each path (files of DigRepo's copy) that no cell has yet."""
    known = {f for c in self.cells.values() for f in c.files}
    for f in paths:
      if f not in known:
        cell = self.cells[f] = Cell(f)
        cell.files, cell.kind = [f], 'file'

  def order(self, key):
    """Order of the children of a branch: circuits, plain symbols, labels, Verilog models; then by name."""
    if key.endswith('.v'):
      rank = 3
    elif key.startswith('custom_devs/'):
      rank = 2
    else:
      rank = 0 if any(f.endswith('.sch') for f in self.cells[key].files) else 1
    return rank, natural(key.rsplit('/', 1)[-1])

  def reach(self, start, stop=()):
    """The cells of start and everything beneath them; a cell in stop is not entered."""
    seen, work = {}, [(k, None) for k in start]
    while work:
      key, user = work.pop(0)
      if key in seen or key in stop or key not in self.cells:
        continue
      seen[key] = user
      work += [(u, key) for u in self.cells[key].uses]
    return seen                                            # {cell: the cell through which it was reached}

  def faults(self, bench):
    """[(chain of cells from the test bench down, Fault)] for everything beneath a test bench."""
    seen = self.reach([bench])
    out = []
    for key in seen:
      for fault in self.cells[key].faults:
        chain = [key]
        while seen[chain[0]]:
          chain.insert(0, seen[chain[0]])
        out.append((chain, fault))
    return out

  def full(self, path):
    """Fully qualified name of a file of the repo."""
    return str(self.repo / path)


class Choice:
  """The marks set by hand on one graph, and what they mean for every cell.

  A mark belongs to a cell, not to one place in the tree: the cell has it wherever it appears.
  Order, strongest first: the cell's own mark; needed by an included cell; beneath a partial one; beneath an
  excluded one. So excluding a branch never takes away what an included test bench needs."""

  def __init__(self, graph, marks=None):
    self.graph = graph
    self.marks = dict(marks or {})
    self.refresh()

  def refresh(self):
    """Work out the state of every cell from the marks."""
    g = self.graph
    top, folder = g.cfg['name'], g.cfg['bench_folder']
    group = self.marks.get(folder) or self.marks.get(top)
    benches = {}
    for b in g.benches:
      mark = self.marks.get(b) or group
      if mark == INCLUDE and b not in self.marks and any(self.problems(b)):
        mark = None                                       # a faulty bench doesn't follow its folder
      benches[b] = mark
    self.own = {k: m for k, m in self.marks.items() if k in g.cells}
    self.state = {}
    for mark in (EXCLUDE, PARTIAL, INCLUDE):                # the stronger one overwrites the weaker one
      start = [k for k, m in {**benches, **self.own}.items() if m == mark]
      stop = {k for k, m in self.own.items() if m != mark and (mark, m) != (INCLUDE, IGNORE)}
      for key, user in g.reach(start, stop).items():
        self.state[key] = (mark, user)
    for key, mark in self.own.items():
      if mark != IGNORE or self.state.get(key, (None, None))[0] != INCLUDE:   # needed: stronger than ignore
        self.state[key] = (mark, None)
    self.state[folder] = (self.marks.get(folder) or self.marks.get(top), None)
    self.state[top] = (self.marks.get(top), None)

  def status(self, key):
    """(mark or None, set by hand here?)"""
    mark = self.state.get(key, (None, None))[0]
    return (None if mark == IGNORE else mark), key in self.marks

  def of(self, mark):
    """The cells whose state is mark, sorted."""
    return sorted((k for k, (m, _) in self.state.items() if m == mark and k in self.graph.cells), key=natural)

  def needed_by(self, key):
    """The included test benches (or other cells included by hand) that use the cell."""
    if key not in self.marks and self.status(key)[0] in (None, EXCLUDE):
      return []                                             # no included cell reaches it
    tops = [k for k, (m, user) in self.state.items() if m == INCLUDE and user is None and k in self.graph.cells]
    return sorted((k for k in tops if k != key and key in self.graph.reach([k])), key=natural)

  def problems(self, key):
    """Why a cell can't be included: faults beneath it, and cells beneath it marked exclude by hand."""
    beneath = self.graph.reach([key])
    blocked = [k for k in beneath if k != key and self.marks.get(k) == EXCLUDE]
    return self.graph.faults(key), blocked

  def set(self, key, mark):
    """Give a cell or a folder its own mark; None takes its own mark away."""
    if mark is None:
      self.marks.pop(key, None)
    else:
      self.marks[key] = mark
    self.refresh()

  def clear_beneath(self, key):
    """Take away every mark set by hand beneath a branch ('... all' in the context menu)."""
    g = self.graph
    if key == g.cfg['name']:
      beneath = set(self.marks)
    elif key == g.cfg['bench_folder']:
      beneath = set(g.reach(g.benches))
    else:
      beneath = set(g.reach([key]))
    self.marks = {k: m for k, m in self.marks.items() if k not in beneath or k == key}
    self.refresh()


def unmarked(choice, copies):
  """The files of DigRepo's copy that have no mark: {group: {cell: its files in the copy}}, in natural order.
  The group is the folder the cell is in; '.' is the top folder of the copy."""
  cell_of = {f: k for k, c in choice.graph.cells.items() for f in c.files}
  out = {}
  for f in sorted(copies, key=natural):
    key = cell_of.get(f)
    if key and not choice.status(key)[0]:
      out.setdefault(str(Path(key).parent), {}).setdefault(key, []).append(f)
  return out


def git_blobs(repo, *args):
  """{path: content hash} from git ls-tree or git ls-files; equal hashes mean equal files."""
  out = {}
  for line in git(repo, *args).splitlines():
    info, path = line.split('\t', 1)
    fields = info.split()
    out[path] = fields[2] if args[0] == 'ls-tree' else fields[1]
  return out


def copy_blobs(digrepo, dest):
  """{path in dest: content hash} of DigRepo's copy of one repo; a file moved aside, but not committed yet, is gone."""
  tracked = git_blobs(digrepo, 'ls-files', '-s', dest)
  return {p.removeprefix(f'{dest}/'): h for p, h in tracked.items() if (Path(digrepo) / p).is_file()}


def compare(choice, digrepo, dest, barred=()):
  """What an update of DigRepo's folder dest would do with this choice. Nothing is changed.
  Returns lists of paths: add, change, remove, same, manual (partial, differs), left (in DigRepo, no mark),
  uncommitted (needed, but its latest version is not committed in the source, so not copied),
  barred (needed, but the manifest's exclude patterns forbid it: never copied)."""
  g = choice.graph
  source = git_blobs(g.repo, 'ls-tree', '-r', 'HEAD')
  copy = copy_blobs(digrepo, dest)
  edited = {l[3:].split(' -> ')[-1].strip('"') for l in git(g.repo, 'status', '--porcelain', '-uall').splitlines()}
  files = lambda mark: [f for k in choice.of(mark) for f in g.cells[k].files]
  out = {n: [] for n in ('add', 'change', 'remove', 'same', 'manual', 'left', 'uncommitted', 'barred')}
  for f in files(INCLUDE):
    if any(fnmatch.fnmatch(f, pattern) for pattern in barred):
      out['barred'].append(f)
      continue
    if f in edited or f not in source:
      out['uncommitted'].append(f)
    if f not in source:
      continue
    if f not in copy:
      out['add'].append(f)
    else:
      out['same' if source[f] == copy[f] else 'change'].append(f)
  out['remove'] = [f for f in files(EXCLUDE) if f in copy]
  out['manual'] = [f for f in files(PARTIAL) if source.get(f) != copy.get(f)]
  marked = set(files(INCLUDE)) | set(files(EXCLUDE)) | set(files(PARTIAL))
  out['left'] = [f for f in copy if f not in marked]
  return {n: sorted(v) for n, v in out.items()}


def changes(choice, digrepo, dest):
  """What is different in DigRepo's copy, for the column Change of the window: ({cell: its states}, {cell: Counter of
  the states beneath it}, Counter of the states of all files). The states are those of sync/prog_graph.py."""
  from prog_graph import CHANGED, DROPPED, NEW, UNCOMMITTED, count_below
  found = compare(choice, digrepo, dest)
  parts = ((NEW, 'add'), (CHANGED, 'change'), (CHANGED, 'manual'), (DROPPED, 'remove'), (UNCOMMITTED, 'uncommitted'))
  cell_of = {f: k for k, c in choice.graph.cells.items() for f in c.files}
  state, total = {}, Counter()
  for name, part in parts:
    for f in found[part]:
      total[name] += 1
      if name not in state.setdefault(cell_of[f], []):
        state[cell_of[f]].append(name)
  users = {}
  for key, cell in choice.graph.cells.items():
    for used in cell.uses:
      users.setdefault(used, []).append(key)
  return state, count_below(state, users), total
