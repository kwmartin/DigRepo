"""Gate models from SimLib's gate_table.yml (docs/designs/adders.md, step 4).

A timing arc is (input, input edge) -> (output, output edge), from the transitions in
which only that input changes and the output switches. Edges are 'r' (rise) and 'f'
(fall). Each side-input state gives a delay curve dly_ps at the table's load widths
(input widths driven; 0, 54, 432); the arc's delay at a load is the largest of those
curves there, each interpolated piecewise-linearly (and extrapolated linearly past the
last point). The curve of each output is gate_table's dly_out_ps[output]: dly_ps is the
latest of the switching outputs (SimLib gate_line.py), e.g. FADDR_3X2's SUM for its COUT
too. dly1() keeps dly_ps, as sta_margin.py uses it. Whether a gate inverts follows from
the edges: an arc with r->f only is negative unate, r->r only positive, both non-unate
(e.g. FADDR's SUM).
"""
from bisect import bisect_right


def interp(xs, ys, x):
  """Piecewise-linear through (xs, ys), linear extrapolation at both ends."""
  i = min(max(bisect_right(xs, x) - 1, 0), len(xs) - 2)
  x0, x1, y0, y1 = xs[i], xs[i + 1], ys[i], ys[i + 1]
  return y0 + (y1 - y0) * (x - x0) / (x1 - x0)


class Gate:
  def __init__(self, name, entry, loads):
    self.name, self.ins, self.outs = name, entry['inputs'], entry['outputs']
    self.loads = [float(w) for w in entry.get('load_widths', loads)]
    self.widths = {p: float(w) for p, w in entry['widths'].items()}
    self.curves = {}           # (in, in_edge, out, out_edge) -> [dly_ps curve per side state]
    self.sides = {}            # same key -> [side-input state per curve]
    self.curves_max = {}       # same key -> [dly_ps curves] (latest output; sta_margin's view)
    for key, t in (entry.get('transitions') or {}).items():
      dly = t.get('dly_ps')
      if not dly or not t.get('switching'):
        continue
      a, b = (x.split() for x in key.split('->'))
      changed = [i for i, (x, y) in enumerate(zip(a, b)) if x != y]
      if len(changed) != 1:
        continue
      i = changed[0]
      ie = 'r' if b[i] == '1' else 'f'
      side = {p: int(v) for j, (p, v) in enumerate(zip(self.ins, a)) if j != i}
      for o in t['switching']:
        lv = t['out_levels'][o]
        k = (self.ins[i], ie, o, 'r' if lv[1] == 1 else 'f')
        own = (t.get('dly_out_ps') or {}).get(o, dly)
        self.curves.setdefault(k, []).append([float(d) for d in own])
        self.curves_max.setdefault(k, []).append([float(d) for d in dly])
        self.sides.setdefault(k, []).append(side)

  def delay(self, inp, ie, out, oe, load):
    """Delay (ps) of one arc at a load (input width driven); None if no such arc."""
    cs = self.curves.get((inp, ie, out, oe))
    return max(interp(self.loads, c, load) for c in cs) if cs else None

  def arcs(self, inp, ie):
    """[(out, out_edge)] that input edge can cause."""
    return [(o, oe) for (i, e, o, oe) in self.curves if i == inp and e == ie]

  def unate(self, inp, out):
    """'neg', 'pos' or 'non' (both senses occur), from the arcs."""
    s = {e == oe for (i, e, o, oe) in self.curves if i == inp and o == out}
    return 'non' if len(s) == 2 else ('pos' if True in s else 'neg')

  def dly1(self, inp, out, idx=1):
    """sta_margin.py's DLY1: the largest dly_ps[idx] over single-input transitions."""
    vals = [c[idx] for (i, _, o, _), cs in self.curves_max.items() if i == inp and o == out for c in cs]
    return max(vals) if vals else None


def load_gates(table, names):
  loads = table.get('load_widths', [0, 54, 432])
  return {n: Gate(n, table['gates'][n], loads) for n in names}
