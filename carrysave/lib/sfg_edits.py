"""Changing the appearance of a signal-flow-graph figure: the operations behind the mouse editor tools/sfg_edit.py, without any
window (docs/procedures/sfg_figures.md; plan struct-to-sfg-figures-editor.md).

  applied(arch)     the figure with its `edits:` section in effect, and the edits that no longer fit
  Drawing(arch)     a figure being edited: move_line, move_nodes, move_label, add_bend, remove_bend, reset_wire, align,
                    distribute, undo, redo; edits() is what goes into the file

Only positions change here; nodes, branches, signs and gains never do, so an edit cannot change the circuit.
All positions are [column, row] in grid steps. A wire's points are its two elements' centres with its bends (`via`) between;
two neighbouring points always share a column or a row.

  edits:
    nodes:  {CS2: [57, 20]}                       # an element's or dot's position
    wires:  {P_XRG2 -> CS1: [[70, 28], [30, 28]]} # all bends of a wire
    labels: {P_XRG2 -> CS1: [50, 26]}             # a gain's label, or a register's name (XRG0: [24, 17])
"""
import copy

import yaml

EPS = 1e-6
STUB = {'delay': 3, 'input': 2, 'output': 2, 'block': 2, 'pin': 2}     # straight piece kept at an element with fixed sides


class Flow(yaml.SafeDumper):
  """One line per node and branch: a collection that holds no mapping is written in braces."""

  def represent_mapping(self, tag, mapping, flow_style=None):
    inner = any(isinstance(v, dict) or isinstance(v, list) and any(isinstance(x, dict) for x in v) for v in mapping.values())
    return super().represent_mapping(tag, mapping, flow_style=not inner)

  def represent_sequence(self, tag, sequence, flow_style=None):
    return super().represent_sequence(tag, sequence, flow_style=not any(isinstance(x, dict) for x in sequence))


def dump(data):
  return yaml.dump(data, Dumper=Flow, sort_keys=False, allow_unicode=True, width=200)


def keys(branches):
  """A name for each branch, 'A -> B'; a second wire between the same two gets ' #2'."""
  seen, out = {}, []
  for b in branches:
    k = f"{b['from']} -> {b['to']}"
    seen[k] = seen.get(k, 0) + 1
    out.append(k if seen[k] == 1 else f'{k} #{seen[k]}')
  return out


def place(d, at):
  """Puts node d at `at`; a block takes its pins and its title along."""
  dx, dy = at[0] - d['at'][0], at[1] - d['at'][1]
  d['at'] = [num(at[0]), num(at[1])]
  if d['type'] == 'block' and (dx or dy):
    for p in d.get('ports', {}).values(): p[1] = num(p[1] + (dy if p[0] in ('left', 'right') else dx))
    if d.get('label_at'): d['label_at'] = [num(d['label_at'][0] + dx), num(d['label_at'][1] + dy)]


def end(nodes, name):
  """(position, type) of a wire's end: a node, or a block's pin BLOCK.port."""
  if name in nodes: return list(nodes[name]['at']), nodes[name]['type']
  box, p = name.split('.', 1)
  d = nodes[box]
  side, at = d['ports'][p][:2]
  (x, y), (w, h) = d['at'], d['size']
  return {'left': [x - w / 2, at], 'right': [x + w / 2, at], 'top': [at, y - h / 2], 'bottom': [at, y + h / 2]}[side], 'pin'


def owner(nodes, name):
  """The node a wire's end belongs to."""
  return name if name in nodes else name.split('.', 1)[0]


def num(v):
  """2.0 -> 2, 2.5 -> 2.5 (short numbers in the file)."""
  v = round(v, 3)
  return int(v) if v == int(v) else v


def simplify(p):
  """Without repeated points and points in the middle of a straight piece. The ends stay."""
  p = [list(q) for q in p]
  i = 1
  while i < len(p) - 1:
    a, b, c = p[i - 1], p[i], p[i + 1]
    if (abs(a[0] - b[0]) < EPS and abs(a[1] - b[1]) < EPS) or any(abs(a[k] - b[k]) < EPS and abs(b[k] - c[k]) < EPS for k in (0, 1)):
      del p[i]; i = max(1, i - 1)
    else:
      i += 1
  if len(p) > 2 and all(abs(p[-1][k] - p[-2][k]) < EPS for k in (0, 1)):
    del p[-2]
  return p


def square(p):
  """Points made orthogonal again after an end has moved: the bend next to an end follows it; if that is not enough, a bend
  is added."""
  p = [list(q) for q in p]
  if len(p) > 2:
    for a, b, c in ((0, 1, 2), (-1, -2, -3)):
      if min(abs(p[a][k] - p[b][k]) for k in (0, 1)) > EPS:
        k = 0 if abs(p[b][1] - p[c][1]) < EPS else 1     # b keeps the coordinate it shares with c
        p[b][k] = p[a][k]
  out = [p[0]]
  for q in p[1:]:
    a = out[-1]
    if min(abs(a[0] - q[0]), abs(a[1] - q[1])) > EPS:
      if len(p) == 2:
        m = num((a[0] + q[0]) / 2)
        out += [[m, a[1]], [m, q[1]]]
      else:
        out.append([q[0], a[1]])
    out.append(q)
  return simplify(out)


def applied(arch):
  """(arch with its edits in effect, names of the edits that fit nothing in the figure)."""
  arch = copy.deepcopy(arch)
  e, f = arch.get('edits') or {}, arch['figure']
  names = dict(zip(keys(f['branches']), f['branches']))
  unused = []
  for n, at in (e.get('nodes') or {}).items():
    if n in f['nodes']: place(f['nodes'][n], at)
    else: unused.append(n)
  for k, via in (e.get('wires') or {}).items():
    if k in names: names[k]['via'] = [list(q) for q in via]
    else: unused.append(k)
  for k, at in (e.get('labels') or {}).items():
    if k in names: names[k]['gain_at'] = list(at)
    elif k in f['nodes']: f['nodes'][k]['label_at'] = list(at)
    else: unused.append(k)
  if e.get('nodes') or e.get('wires'):
    for b in f['branches']:                              # elements the generator has moved since the edit
      via = square([end(f['nodes'], b['from'])[0], *b.get('via', []), end(f['nodes'], b['to'])[0]])[1:-1]
      b['via'] = via
      if not via: del b['via']
  return arch, sorted(set(unused))


class Drawing:
  def __init__(self, arch):
    self.arch = arch                                     # as in the file: generated figure and edits
    self.now, self.unused = applied(arch)
    self.old, self.new = [], []                          # undo and redo: earlier and later positions
    self.held = None

  @property
  def nodes(self): return self.now['figure']['nodes']

  @property
  def branches(self): return self.now['figure']['branches']

  # ---- undo ----
  def state(self):
    return ({n: list(d['at']) for n, d in self.nodes.items()}, [copy.deepcopy(b.get('via', [])) for b in self.branches],
            [copy.copy(b.get('gain_at')) for b in self.branches], {n: copy.copy(d.get('label_at')) for n, d in self.nodes.items() if d['type'] != 'block'})

  def restore(self, s):
    for n, at in s[0].items(): place(self.nodes[n], at)
    for b, via, g in zip(self.branches, s[1], s[2]):
      for k, v in (('via', copy.deepcopy(via)), ('gain_at', copy.copy(g))):
        if v: b[k] = v
        else: b.pop(k, None)
    for n, at in s[3].items():
      if at: self.nodes[n]['label_at'] = list(at)
      else: self.nodes[n].pop('label_at', None)

  def begin(self):
    """Start of one change (a mouse press): drag operations start again from here at each mouse movement."""
    self.held = self.state()

  def again(self):
    self.restore(self.held)

  def commit(self):
    """End of one change; nothing is recorded if nothing moved."""
    if self.held is not None and self.held != self.state():
      self.old.append(self.held); self.new.clear()
    self.held = None

  def undo(self):
    if self.old: self.new.append(self.state()); self.restore(self.old.pop())

  def redo(self):
    if self.new: self.old.append(self.state()); self.restore(self.new.pop())

  # ---- wires ----
  def points(self, i):
    b = self.branches[i]
    return [end(self.nodes, b['from'])[0]] + [list(q) for q in b.get('via', [])] + [end(self.nodes, b['to'])[0]]

  def set_points(self, i, p):
    via = [[num(x), num(y)] for x, y in simplify(p)[1:-1]]
    if via: self.branches[i]['via'] = via
    else: self.branches[i].pop('via', None)

  def seg_axis(self, p, j):
    """0 if segment j (from point j to j + 1) is horizontal, 1 if vertical."""
    return 0 if abs(p[j][1] - p[j + 1][1]) < EPS else 1

  def anchors(self):
    """Where each gain's label sits: fraction along its wire's longest horizontal piece, and height above it."""
    out = {}
    for i, b in enumerate(self.branches):
      s = self.longest(i)
      if b.get('gain_at') and s:
        (x0, y), (x1, _) = s
        out[i] = ((b['gain_at'][0] - x0) / (x1 - x0), b['gain_at'][1] - y, s)
    return out

  def longest(self, i):
    p = self.points(i)
    flat = [(p[j], p[j + 1]) for j in range(len(p) - 1) if self.seg_axis(p, j) == 0 and abs(p[j][0] - p[j + 1][0]) > EPS]
    return max(flat, key=lambda s: abs(s[0][0] - s[1][0])) if flat else None

  def follow(self, before):
    """Labels go with their wires."""
    for i, (t, up, was) in before.items():
      s = self.longest(i)
      if s and s != was:
        (x0, y), (x1, _) = s
        self.branches[i]['gain_at'] = [num(round((x0 + t * (x1 - x0)) * 2) / 2), num(y + up)]

  def follow_names(self, moved):
    for n, (dx, dy) in moved.items():
      at = self.nodes[n].get('label_at')
      if at and self.nodes[n]['type'] != 'block': self.nodes[n]['label_at'] = [num(at[0] + dx), num(at[1] + dy)]

  def move_line(self, i, j, d):
    """Moves segment j of wire i sideways by d. Pieces in line with it across dots move too, and those dots; wires that leave
    the line at a dot stretch. At an element the wire stays connected: it gets a bend."""
    labels = self.anchors()
    pts = [self.points(k) for k in range(len(self.branches))]
    ax = self.seg_axis(pts[i], j)
    m = 1 - ax                                           # the coordinate that changes
    at = {}                                              # element: [(wire, True at its start)]
    for k, b in enumerate(self.branches):
      at.setdefault(b['from'], []).append((k, True)); at.setdefault(b['to'], []).append((k, False))
    group, todo, dots = {(i, j)}, [(i, j)], set()
    while todo:
      k, s = todo.pop()
      for ends, name in ((s == 0, self.branches[k]['from']), (s == len(pts[k]) - 2, self.branches[k]['to'])):
        if not ends or end(self.nodes, name)[1] != 'dot' or name in dots:
          continue
        dots.add(name)
        for q, start in at[name]:
          t = 0 if start else len(pts[q]) - 2
          if self.seg_axis(pts[q], t) == ax and (q, t) not in group:
            group.add((q, t)); todo.append((q, t))
    for k in {k for k, _ in group}:
      p, b = pts[k], self.branches[k]
      new = [list(q) for q in p]
      for s in {s for q, s in group if q == k}:
        new[s][m] = p[s][m] + d; new[s + 1][m] = p[s + 1][m] + d
      for e, step, name in ((0, 1, b['from']), (len(p) - 1, -1, b['to'])):
        typ = end(self.nodes, name)[1]
        if name in dots or abs(new[e][m] - p[e][m]) < EPS:
          continue
        stub, bend = list(p[e]), list(new[e])        # an element's end stays: [element, (stub), bend, ...]
        way = p[e + step][ax] - p[e][ax]
        if typ in STUB:
          if abs(way) <= STUB[typ] + 1:
            return False                                 # too short to turn beside the element
          stub[ax] = bend[ax] = p[e][ax] + (STUB[typ] if way > 0 else -STUB[typ])
        new[e] = [stub, bend] if step == 1 else [bend, stub]
        new[e] = ([p[e]] + new[e]) if step == 1 else (new[e] + [p[e]])
      flat = []
      for q in new:
        flat += q if isinstance(q[0], list) else [q]
      pts[k] = flat
    for n in dots:
      self.nodes[n]['at'][m] = num(self.nodes[n]['at'][m] + d)
    for k, b in enumerate(self.branches):
      pts[k][0], pts[k][-1] = end(self.nodes, b['from'])[0], end(self.nodes, b['to'])[0]
      self.set_points(k, pts[k])
    self.follow(labels)
    return True

  def slide_axis(self, n):
    """A dot moves only along the straight wire it sits on: 0 columns, 1 rows, None: freely."""
    ends = []
    for k, b in enumerate(self.branches):
      p = self.points(k)
      if b['from'] == n: ends.append((b['to'], self.seg_axis(p, 0), p[1]))
      if b['to'] == n: ends.append((b['from'], self.seg_axis(p, len(p) - 2), p[-2]))
    at = self.nodes[n]['at']
    for ax in (0, 1):
      side = [q[ax] - at[ax] for _, a, q in ends if a == ax]
      if any(s < 0 for s in side) and any(s > 0 for s in side):
        return ax
    return None

  def move_nodes(self, names, dx, dy):
    """Moves elements; wires between two of them move whole, the others stay connected and orthogonal."""
    names = set(names)
    for b in self.branches:                              # a short wire that ends at a name goes with its box
      for a, t in ((b['from'], b['to']), (b['to'], b['from'])):
        if owner(self.nodes, a) in names and end(self.nodes, t)[1] == 'tip': names.add(t)
    if len(names) == 1:
      n = next(iter(names))
      ax = self.slide_axis(n) if self.nodes[n]['type'] == 'dot' else None
      if ax == 0: dy = 0
      if ax == 1: dx = 0
      if ax is not None and (dx or dy):                  # the wires that leave the straight one here go with the dot
        for k, b in enumerate(self.branches):
          p = self.points(k)
          for name, j in ((b['from'], 0), (b['to'], len(p) - 2)):
            if name == n and self.seg_axis(p, j) != ax:
              return self.move_line(k, j, dx or dy)
    if not dx and not dy:
      return
    labels = self.anchors()
    pts = [self.points(k) for k in range(len(self.branches))]
    for n in names:
      place(self.nodes[n], [self.nodes[n]['at'][0] + dx, self.nodes[n]['at'][1] + dy])
    for k, b in enumerate(self.branches):
      p, ends = pts[k], (owner(self.nodes, b['from']) in names, owner(self.nodes, b['to']) in names)
      if all(ends):
        p = [[x + dx, y + dy] for x, y in p]
      elif any(ends):
        i, step = (0, 1) if ends[0] else (len(p) - 1, -1)
        m = 1 - self.seg_axis(p, 0 if ends[0] else len(p) - 2)     # the bend next to it follows across its segment
        p[i] = [p[i][0] + dx, p[i][1] + dy]
        if len(p) > 2:
          p[i + step][m] += (dx, dy)[m]
        elif abs(p[0][m] - p[1][m]) > EPS:                          # a straight wire gets a step in its middle
          mid = round((p[0][1 - m] + p[1][1 - m]) / 2)
          a, c = list(p[0]), list(p[1])
          a[1 - m] = c[1 - m] = mid
          p = [p[0], a, c, p[1]]
      self.set_points(k, p)
    self.follow(labels)
    self.follow_names({n: (dx, dy) for n in names})

  def add_bend(self, i, j, where, step=2):
    """A step in segment j at column (or row) `where`: the part after it moves by `step`."""
    p = self.points(i)
    ax = self.seg_axis(p, j)
    lo, hi = sorted((p[j][ax], p[j + 1][ax]))
    if not lo < where < hi:
      return False
    typ = end(self.nodes, self.branches[i]['to'])[1]
    labels = self.anchors()
    a = list(p[j]); a[ax] = where
    b = list(a); b[1 - ax] += step
    c = list(p[j + 1]); c[1 - ax] += step
    if j + 1 < len(p) - 1:
      p[j + 1:j + 2] = [a, b, c]                         # the next bend moves with this part
    else:
      back = STUB.get(typ, 3) * (1 if p[j + 1][ax] > p[j][ax] else -1)
      if abs(p[j + 1][ax] - where) <= abs(back):
        return False
      c[ax] -= back
      d = list(p[j + 1]); d[ax] -= back
      p[j + 1:j + 1] = [a, b, c, d]
    self.set_points(i, p)
    self.follow(labels)
    return True

  def remove_bend(self, i, j):
    """Straightens the wire at segment j: takes out two bends if the ends allow it."""
    p, best = self.points(i), None
    for k in range(max(1, j - 1), min(len(p) - 2, j + 2)):
      rest = p[:k] + p[k + 2:]
      q = square(rest)
      if len(q) < len(p) and (best is None or len(q) < len(best)):
        best = q
    if best is None:
      return False
    labels = self.anchors()
    self.set_points(i, best)
    self.follow(labels)
    return True

  def reset_wire(self, i):
    """Back to the generated route and label place."""
    g = self.arch['figure']['branches'][i]
    b = self.branches[i]
    b.pop('gain_at', None)
    if g.get('gain_at'): b['gain_at'] = list(g['gain_at'])
    ends = [end(self.nodes, b['from'])[0], end(self.nodes, b['to'])[0]]
    self.set_points(i, square([ends[0], *copy.deepcopy(g.get('via', [])), ends[1]]))

  def move_label(self, what, at):
    """what: ('gain', branch number) or ('name', node)."""
    at = [num(at[0]), num(at[1])]
    if what[0] == 'gain': self.branches[what[1]]['gain_at'] = at
    else: self.nodes[what[1]]['label_at'] = at

  # ---- several at once ----
  def align(self, names, k):
    """Same column (k = 0) or row (k = 1): that of the element most of them already share, else the middle one's."""
    v = sorted(self.nodes[n]['at'][k] for n in names)
    to = max(v, key=lambda x: (v.count(x), -abs(x - v[len(v) // 2])))
    for n in names:
      d = to - self.nodes[n]['at'][k]
      if d: self.move_nodes([n], *((d, 0) if k == 0 else (0, d)))

  def distribute(self, names, k):
    """Equal gaps between the first and the last, in the direction k, to the nearest half step."""
    names = sorted(names, key=lambda n: self.nodes[n]['at'][k])
    a, b = (self.nodes[n]['at'][k] for n in (names[0], names[-1]))
    for i, n in enumerate(names[1:-1], 1):
      d = round((a + (b - a) * i / (len(names) - 1)) * 2) / 2 - self.nodes[n]['at'][k]
      if d: self.move_nodes([n], *((d, 0) if k == 0 else (0, d)))

  def distribute_lines(self, segs):
    """Equal gaps between parallel wire segments [(wire, segment)]."""
    pos = lambda s: (lambda p, j: p[j][1 - self.seg_axis(p, j)])(self.points(s[0]), s[1])
    segs = sorted(segs, key=pos)
    a, b = pos(segs[0]), pos(segs[-1])
    for i, s in enumerate(segs[1:-1], 1):
      d = round((a + (b - a) * i / (len(segs) - 1)) * 2) / 2 - pos(s)
      if d: self.move_line(*s, d)

  # ---- the file ----
  def edits(self):
    """What differs from the generated figure, and the edits that fit nothing (kept)."""
    f = self.arch['figure']
    out = {'nodes': {}, 'wires': {}, 'labels': {}}
    for n, d in self.nodes.items():
      if list(d['at']) != list(f['nodes'][n]['at']): out['nodes'][n] = d['at']
      if d['type'] != 'block' and d.get('label_at') and d.get('label_at') != f['nodes'][n].get('label_at'): out['labels'][n] = d['label_at']
    for k, b, g in zip(keys(self.branches), self.branches, f['branches']):
      if b.get('via', []) != g.get('via', []): out['wires'][k] = b.get('via', [])
      if b.get('gain_at') and b.get('gain_at') != g.get('gain_at'): out['labels'][k] = b['gain_at']
    old = self.arch.get('edits') or {}
    for kind in out:
      out[kind].update({k: v for k, v in (old.get(kind) or {}).items() if k in self.unused})
    return {k: v for k, v in copy.deepcopy(out).items() if v}

  def save(self, path):
    """Rewrites the figure file with these edits; its comment lines at the top stay."""
    head = []
    for line in path.read_text().splitlines(True):
      if not line.startswith('#'): break
      head.append(line)
    self.arch = {**self.arch, 'edits': self.edits()}
    path.write_text(''.join(head) + dump(self.arch))
