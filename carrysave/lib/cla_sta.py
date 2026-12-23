"""Static timing of the CLAs, flat and hierarchical (docs/designs/adders.md, step 5).

Arrival times are kept per edge: 'r'/'f' in the load-interpolated rise/fall mode ('rf'),
a single edge 'x' in the DLY1 mode ('dly1', as sta_margin.py: worst edge, load 54).
The load on a net is the sum of the gate_table input widths of the gate pins on it, plus
`ext` (an input width) on each output port of the top cell.

Hierarchical: each cell is reduced once per output-load context to an abstract model
  {(input, edge): {(output, edge): longest delay}},
built from its children's models only (a leaf's model is its gate arcs). Longest-path
arrival times are max-plus linear in the input arrivals, so the model is exact: the
hierarchical result equals the flat one for any input arrivals.
"""
from collections import defaultdict

NEG = float('-inf')


class Mode:
  def __init__(self, gates, mode='rf', scale=None):
    """scale = {(cell, out edge): factor} (step 6 calibration; rise/fall mode only)."""
    self.gates, self.mode, self.scale = gates, mode, scale or {}
    self.edges = ('r', 'f') if mode == 'rf' else ('x',)

  def arcs(self, cell, inp, ie, load):
    """[(out, out_edge, delay)] of a gate input edge at its output load(s) {out: load}."""
    g = self.gates[cell]
    if self.mode == 'rf':
      return [(o, oe, g.delay(inp, ie, o, oe, load[o]) * self.scale.get((cell, oe), 1.0))
              for o, oe in g.arcs(inp, ie)]
    return [(o, 'x', g.dly1(inp, o)) for o in g.outs if g.dly1(inp, o) is not None]


# ── flat ──────────────────────────────────────────────────────────────────────

def flat_sta(flat, md, arr_in, ext):
  """Latest arrival per (net, edge) of a flattened cell, and the predecessor of each:
  pred[(net, e)] = (gate path, cell, in pin, in net, in edge, out pin, delay)."""
  gates = flat['gates']
  outs_top = {p for p in flat['ports'] if flat['dirs'][p] == 'out'}
  load = defaultdict(float)
  driver = {}
  for k, (path, cell, pins) in enumerate(gates):
    g = md.gates[cell]
    for p in g.ins:
      load[pins[p]] += g.widths[p]
    for o in g.outs:
      driver[pins[o]] = k
  for n in outs_top:
    load[n] += ext
  arr = {(n, e): t for n, e, t in arr_in}
  pred = {}
  indeg = [sum(pins[p] in driver for p in md.gates[cell].ins) for _, cell, pins in gates]
  fanout = defaultdict(list)
  for k, (_, cell, pins) in enumerate(gates):
    for p in md.gates[cell].ins:
      if pins[p] in driver:
        fanout[driver[pins[p]]].append(k)
  ready = [k for k, d in enumerate(indeg) if d == 0]
  done = 0
  while ready:
    k = ready.pop()
    done += 1
    path, cell, pins = gates[k]
    g = md.gates[cell]
    oload = {o: load[pins[o]] for o in g.outs}
    for p in g.ins:
      for ie in md.edges:
        t = arr.get((pins[p], ie))
        if t is None:
          continue
        for o, oe, d in md.arcs(cell, p, ie, oload):
          key = (pins[o], oe)
          if t + d > arr.get(key, NEG):
            arr[key] = t + d
            pred[key] = (path, cell, p, pins[p], ie, o, d)
    for j in fanout[k]:
      indeg[j] -= 1
      if indeg[j] == 0:
        ready.append(j)
  if done != len(gates):
    raise RuntimeError('combinational loop in the flat netlist')
  return arr, pred


def trace(pred, arr, key):
  """The path ending at (net, edge): [(gate path, cell, in pin, in edge, out pin, out edge,
  delay, arrival)], from the start."""
  out = []
  while key in pred:
    path, cell, p, n_in, ie, o, d = pred[key]
    out.append((path, cell, p, ie, o, key[1], d, arr[key]))
    key = (n_in, ie)
  return out[::-1]


# ── hierarchical ──────────────────────────────────────────────────────────────

class Hier:
  def __init__(self, cells, md, supplies):
    self.cells, self.md, self.sup = cells, md, set(supplies)
    self.memo, self.nmodels = {}, defaultdict(int)
    self._w, self._order = {}, {}

  def is_leaf(self, n):
    return n in self.md.gates

  def ins_outs(self, n):
    if self.is_leaf(n):
      g = self.md.gates[n]
      return g.ins, g.outs
    c = self.cells[n]
    sig = [p for p in c.pins if p not in self.sup]
    return [p for p in sig if c.dirs.get(p) == 'in'], [p for p in sig if c.dirs.get(p) == 'out']

  def insts(self, n):
    """[(inst name, child, {child pin: net})] without supply pins."""
    out = []
    for iname, child, nets in self.cells[n].insts:
      cp = self.cells[child].pins
      out.append((iname, child, {p: x for p, x in zip(cp, nets) if p not in self.sup}))
    return out

  def in_width(self, n, pin):
    """Input width of a pin: the gate_table widths of the gate pins it reaches."""
    if self.is_leaf(n):
      return self.md.gates[n].widths.get(pin, 0.0)
    if (n, pin) not in self._w:
      w = 0.0
      for _, child, pm in self.insts(n):
        ci, _ = self.ins_outs(child)
        w += sum(self.in_width(child, p) for p in ci if pm.get(p) == pin)
      self._w[(n, pin)] = w
    return self._w[(n, pin)]

  def order(self, n):
    """Instances of n in topological order (an instance after the drivers of its inputs)."""
    if n not in self._order:
      ii = self.insts(n)
      drv = {}
      for k, (_, child, pm) in enumerate(ii):
        for o in self.ins_outs(child)[1]:
          drv[pm[o]] = k
      seen, order = set(), []

      def visit(k, stack=()):
        if k in seen:
          return
        if k in stack:
          raise RuntimeError(f'{n}: instance-level loop through {ii[k][0]}')
        _, child, pm = ii[k]
        for p in self.ins_outs(child)[0]:
          if pm.get(p) in drv:
            visit(drv[pm[p]], stack + (k,))
        seen.add(k)
        order.append(ii[k])
      for k in range(len(ii)):
        visit(k)
      self._order[n] = order
    return self._order[n]

  def model(self, n, loads):
    """Abstract model of cell n with the output loads loads = ((out pin, width), ...)."""
    key = (n, loads)
    if key in self.memo:
      return self.memo[key]
    ins, outs = self.ins_outs(n)
    ld = dict(loads)
    m = {}
    if self.is_leaf(n):
      for p in ins:
        for ie in self.md.edges:
          m[(p, ie)] = {(o, oe): d for o, oe, d in self.md.arcs(n, p, ie, ld)}
    else:
      for p in ins:
        for ie in self.md.edges:
          arr = self.propagate(n, ld, {(p, ie): 0.0})
          m[(p, ie)] = {k: t for k, t in arr.items() if k[0] in outs}
    self.memo[key] = m
    self.nmodels[n] += 1
    return m

  def propagate(self, n, ld, arr_in):
    """Arrivals at n's nets from arrivals at its inputs, through the children's models."""
    _, outs = self.ins_outs(n)
    load = defaultdict(float)
    for _, child, pm in self.insts(n):
      for p in self.ins_outs(child)[0]:
        load[pm[p]] += self.in_width(child, p)
    for o in outs:
      load[o] += ld.get(o, 0.0)
    arr = dict(arr_in)
    for _, child, pm in self.order(n):
      ci, co = self.ins_outs(child)
      m = self.model(child, tuple((o, load[pm[o]]) for o in co))
      for p in ci:
        for ie in self.md.edges:
          t = arr.get((pm[p], ie))
          if t is None:
            continue
          for (o, oe), d in m[(p, ie)].items():
            k = (pm[o], oe)
            if t + d > arr.get(k, NEG):
              arr[k] = t + d
    return arr

  def top(self, n, ext):
    _, outs = self.ins_outs(n)
    return self.model(n, tuple((o, ext) for o in outs))


def apply_model(m, arr_in):
  """Output arrivals from a cell model and input arrivals [(pin, edge, t)]."""
  out = {}
  for p, e, t in arr_in:
    for k, d in m.get((p, e), {}).items():
      if t + d > out.get(k, NEG):
        out[k] = t + d
  return out
