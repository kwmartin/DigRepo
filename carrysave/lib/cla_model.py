"""Hierarchical models of the Generate-Propagate Adders CLA1 ... CLA24 (docs/designs/adders.md).

Step 1 (plan steps 0-11 in docs/designs/adders.md): read xschem SPICE netlists into
  {cell: Cell}, where a Cell holds its pins (in .subckt order), pin directions (from the
  *.ipin / *.opin comments), sub-circuit instances [(name, cell, nets)] and devices
  [(name, model, d, g, s, b, params)]. Instances connect by position against the child's
  .subckt pins. The top-level circuit (the netlisted schematic itself) appears only as
  "**.subckt NAME ports" ... "**.ends" comments; its body is read the same way.
"""
import re
from collections import Counter
from pathlib import Path

MOS_MODELS = {'PMOS', 'NMOS', 'pmos', 'nmos'}


class Cell:
  def __init__(self, name, pins, sch=None, sym=None):
    self.name, self.pins, self.sch, self.sym = name, pins, sch, sym
    self.dirs = {}           # pin -> 'in' | 'out' | 'inout'
    self.insts = []          # (inst name, cell name, [nets])
    self.devs = []           # (dev name, model, d, g, s, b, {param: value})

  def children(self):
    return Counter(c for _, c, _ in self.insts)

  def body_text(self):
    """Instances and devices, names included, for comparing two definitions."""
    return sorted(map(repr, self.insts)) + sorted(map(repr, self.devs))


def _split_pins(txt):
  """'VDD,VSS A[1],A[0] CI' -> ['VDD', 'VSS', 'A[1]', 'A[0]', 'CI']."""
  return [p for p in re.split(r'[\s,]+', txt.strip()) if p]


def _logical_lines(path):
  """SPICE lines with '+' continuations joined; comment continuations '*+' are joined
  to the comment line before them. Yields (text, is_comment)."""
  cur = None
  for raw in Path(path).expanduser().read_text().splitlines():
    s = raw.rstrip()
    if s.startswith('*+') and cur is not None and cur[1]:
      cur = (cur[0] + ' ' + s[2:], True)
    elif s.startswith('+') and cur is not None and not cur[1]:
      cur = (cur[0] + ' ' + s[1:], False)
    else:
      if cur is not None:
        yield cur
      cur = (s, s.startswith('*'))
  if cur is not None:
    yield cur


def _parse_element(cell, line):
  tok = line.split()
  pos = [t for t in tok if '=' not in t]
  prm = dict(t.split('=', 1) for t in tok if '=' in t)
  if tok[0][0] in 'Xx':
    cell.insts.append((tok[0], pos[-1], pos[1:-1]))
  elif len(pos) >= 6 and pos[5] in MOS_MODELS:
    cell.devs.append((pos[0], pos[5], *pos[1:5], prm))
  else:
    raise ValueError(f'{cell.name}: element not understood: {line}')


def parse_spice(path):
  """{cell name: Cell} of one xschem netlist, and the name of its top-level cell."""
  cells, top, cur, sch, sym = {}, None, None, None, None
  for line, is_cmt in _logical_lines(path):
    s = line.strip()
    if not s:
      continue
    if is_cmt:
      m = re.match(r'\*\* (sch|sym)_path:\s*(\S+)', s)
      if m and m.group(1) == 'sch':
        sch = str(Path(m.group(2)).resolve())
      elif m:
        sym = str(Path(m.group(2)).resolve())
      elif s.startswith('**.subckt '):
        name, *rest = s[len('**.subckt '):].split(None, 1)
        cur = cells[name] = Cell(name, _split_pins(rest[0] if rest else ''), sch)
        top = name
      elif s.startswith('**.ends'):
        cur = None
      elif cur is not None and re.match(r'\*\.(ipin|opin|iopin)\b', s):
        kind, _, rest = s[2:].partition(' ')
        for p in _split_pins(rest):
          cur.dirs[p] = {'ipin': 'in', 'opin': 'out', 'iopin': 'inout'}[kind]
      continue
    low = s.lower()
    if low.startswith('.subckt '):
      _, name, *pins = s.split()
      cur = cells[name] = Cell(name, pins, sch, sym)
      sch = sym = None
    elif low.startswith('.ends'):
      cur = None
    elif low.startswith('.'):
      continue                     # .include, .param, .end, ...
    elif cur is not None:
      _parse_element(cur, s)
  return cells, top


def load_netlists(paths):
  """Cells of several netlists; the first definition of a cell wins.
  Returns (cells, tops, diffs) with diffs = [(cell, netlist, what)] for cells that a later
  netlist defines differently (pins or body)."""
  cells, tops, diffs = {}, [], []
  for p in paths:
    cs, top = parse_spice(p)
    tops.append(top)
    for name, c in cs.items():
      if name not in cells:
        cells[name] = c
        continue
      ref = cells[name]
      if ref.pins != c.pins:
        diffs.append((name, p, 'pins'))
      elif ref.body_text() != c.body_text():
        diffs.append((name, p, 'body'))
  return cells, tops, diffs


def sch_children(sch):
  """Counter of the symbols instantiated in an xschem .sch (devices/* and custom_devs/*, xschem's own symbols, excluded)."""
  out = Counter()
  for line in Path(sch).read_text().splitlines():
    m = re.match(r'C \{([^}]+)\.sym\}', line)
    if m and not m.group(1).startswith(('devices/', 'custom_devs/')):
      out[m.group(1).rsplit('/', 1)[-1]] += 1
  return out


def hier_cells(cells, root, is_leaf):
  """Cells reachable from root, children before parents, leaves excluded."""
  order, seen = [], set()

  def walk(n):
    if n in seen or is_leaf(n):
      return
    seen.add(n)
    for _, c, _ in cells[n].insts:
      walk(c)
    order.append(n)
  walk(root)
  return order


# ── step 2: flat gate-level netlist and bit-parallel logic simulation ─────────

def flatten(cells, top, is_leaf, supplies):
  """Leaf instances of `top` with their nets: {'gates': [(path, cell, {pin: net})],
  'ports': [top signal pins], 'dirs': {port: dir}}. Top pins keep their names; an
  internal net is '<instance path>/<net>'. Supply pins are left out."""
  gates = []

  def walk(name, nets, path):
    for iname, child, cn in cells[name].insts:
      ch = cells[child]
      sub = {p: nets.get(n, f'{path}/{n}' if path else n) for p, n in zip(ch.pins, cn)}
      ipath = f'{path}/{iname}' if path else iname
      if is_leaf(child):
        gates.append((ipath, child, {p: n for p, n in sub.items() if p not in supplies}))
      else:
        walk(child, sub, ipath)
  c = cells[top]
  walk(top, {p: p for p in c.pins}, '')
  ports = [p for p in c.pins if p not in supplies]
  return {'gates': gates, 'ports': ports, 'dirs': {p: c.dirs.get(p) for p in ports}}


def minterm_fn(tt, ins, out):
  """Bit-parallel evaluator of one output: f(values by input pin, mask) -> int."""
  ones = [row for row, o in tt.items() if o[out] == 1]

  def f(v, mask):
    acc = 0
    for row in ones:
      t = mask
      for p, b in zip(ins, row):
        t &= v[p] if b else ~v[p]
      acc |= t
    return acc & mask
  return f


def simulate(flat, logic, inputs, mask):
  """Values of every net, bit-parallel: bit k of each int is vector k.
  logic = {cell: (ins, outs, {out: fn})}; inputs = {top input pin: int}."""
  val = dict(inputs)
  pending = list(flat['gates'])
  while pending:
    rest = []
    for g in pending:
      _, cell, pins = g
      ins, outs, fns = logic[cell]
      if all(pins[p] in val for p in ins):
        v = {p: val[pins[p]] for p in ins}
        for o in outs:
          val[pins[o]] = fns[o](v, mask)
      else:
        rest.append(g)
    if len(rest) == len(pending):
      raise RuntimeError(f'{len(rest)} gates never get all inputs (loop or undriven net)')
    pending = rest
  return val


def bus(prefix, n):
  return [f'{prefix}[{i}]' for i in range(n)]


def pack(words, n):
  """Operand values (one per vector) -> {bit i: int with bit k = bit i of words[k]}."""
  out = [0] * n
  for k, w in enumerate(words):
    for i in range(n):
      if (w >> i) & 1:
        out[i] |= 1 << k
  return out


def unpack(bits, nvec):
  """Inverse of pack: [int per bit] -> [word per vector]."""
  words = [0] * nvec
  for i, b in enumerate(bits):
    k = 0
    while b:
      if b & 1:
        words[k] |= 1 << i
      b >>= 1
      k += 1
  return words


# ── step 3: complexity and logic depth ────────────────────────────────────────

def _num(expr, params):
  """A SPICE size expression such as 'F1*15' with params {'F1': 1}."""
  return float(eval(str(expr).strip("'"), {'__builtins__': {}}, dict(params)))


def leaf_devices(cells, name, params, nets=None, path=''):
  """MOS devices under a leaf: [(model, d, g, s, W, m)], nets as in cell_logic.flat_devices."""
  c = cells[name]
  nets = nets or {p: p for p in c.pins}
  ren = lambda n: nets.get(n, f'{path}/{n}')
  out = [(m, ren(d), ren(g), ren(s), _num(p['W'], params), int(_num(p.get('m', 1), params)))
         for _, m, d, g, s, _b, p in c.devs]
  for iname, child, cn in c.insts:
    ch = cells[child]
    out += leaf_devices(cells, child, params, {p: ren(n) for p, n in zip(ch.pins, cn)}, f'{path}/{iname}')
  return out


def leaf_stats(cells, name, params, supplies):
  """{'devices': instances, 'units': sum of m, 'width': sum W*m, 'pin_width': {pin: W*m
  of the gates on it}, 'nf': set of NF values}."""
  devs = leaf_devices(cells, name, params)
  pins = [p for p in cells[name].pins if p not in supplies]
  return {'devices': len(devs), 'units': sum(m for *_, m in devs),
          'width': sum(w * m for *_, w, m in devs),
          'pin_width': {p: sum(w * m for _, _, g, _, w, m in devs if g == p) for p in pins}}


def complexity(cells, name, is_leaf, leaf_info, _memo=None):
  """Recursive, memoized: {'leaves': Counter, 'devices', 'units', 'width'} of a cell."""
  memo = {} if _memo is None else _memo
  if name in memo:
    return memo[name]
  if is_leaf(name):
    li = leaf_info[name]
    r = {'leaves': Counter({name: 1}), **{k: li[k] for k in ('devices', 'units', 'width')}}
  else:
    r = {'leaves': Counter(), 'devices': 0, 'units': 0, 'width': 0.0}
    for _, child, _ in cells[name].insts:
      cr = complexity(cells, child, is_leaf, leaf_info, memo)
      r['leaves'] += cr['leaves']
      for k in ('devices', 'units', 'width'):
        r[k] += cr[k]
  memo[name] = r
  return r


def depends(tt, ins, i, out):
  """True if output `out` changes with input ins[i] for some state of the others."""
  return any(tt[r][out] != tt[r[:i] + (1 - r[i],) + r[i + 1:]][out] for r in tt)


def logic_depth(flat, tts):
  """Gates on the longest path from any top input to each net (unit delay per gate),
  with arcs only where the output depends on the input. Returns (depth, pred)."""
  arcs = []
  for path, cell, pins in flat['gates']:
    ins, outs, tt = tts[cell]
    for i, p in enumerate(ins):
      for o in outs:
        if depends(tt, ins, i, o):
          arcs.append((pins[p], pins[o], path))
  depth = {p: 0 for p in flat['ports'] if flat['dirs'][p] == 'in'}
  pred, changed = {}, True
  while changed:                       # Bellman-Ford style; the netlist has no loops
    changed = False
    for a, b, path in arcs:
      if a in depth and depth[a] + 1 > depth.get(b, -1):
        depth[b], pred[b] = depth[a] + 1, (a, path)
        changed = True
  return depth, pred


def depth_from(flat, tts, src):
  """Gates on the longest path from top input `src` to each net it reaches."""
  only = dict(flat, dirs={p: ('in' if p == src else 'x') for p in flat['ports']})
  return logic_depth(only, tts)[0]


def subckt_text(path):
  """The .subckt ... .ends blocks of a netlist, verbatim (the top-level body left out)."""
  out, inside = [], False
  for line in Path(path).expanduser().read_text().splitlines():
    low = line.strip().lower()
    if low.startswith('.subckt '):
      inside = True
    if inside:
      out.append(line)
    if inside and low.startswith('.ends'):
      inside = False
  return '\n'.join(out)


def cell_subckt(cell, supplies):
  """A .subckt for a cell that a netlist has only as its top level (e.g. CLA24): pins are
  the signal pins in order, then the supplies; the body is its parsed instances."""
  sig = [p for p in cell.pins if p not in supplies]
  sup = [p for p in cell.pins if p in supplies]
  lines = [f".subckt {cell.name} {' '.join(sig + sup)}"]
  lines += [f"{name} {' '.join(nets)} {child}" for name, child, nets in cell.insts]
  if cell.devs:
    raise ValueError(f'{cell.name}: top-level devices are not written')
  return '\n'.join(lines + ['.ends'])
