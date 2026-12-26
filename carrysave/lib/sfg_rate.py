"""Rating of a figure, 0 to 10: how well it is spaced, how long its wires are, whether its labels are clear (docs/sfg_rate.md).

  vy lib/sfg_rate.py dsp/cmplx/km_coeff_gen6_sfg_block.yaml     # each rule's score, the worst places, the rating
  vy lib/sfg_rate.py --cases                                    # figures the designer judged: is the worse one rated lower?

rate(fig, pen) returns {rating, faults, rules: {rule: (score, places)}} for a figure of tools/sfg_draw.py that has been drawn.
Rules, weights and limits: lib/sfg_rate.yaml. A new rule is a function here with the rule's name, and an entry there.
"""
import argparse
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean, pstdev

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(ROOT / 'lib'), str(ROOT / 'tools')) if p not in sys.path]
import sfg_blocks                        # noqa: E402
import sfg_draw                          # noqa: E402
import sfg_edits                         # noqa: E402
import sfg_place                         # noqa: E402

CFG = yaml.safe_load((ROOT / 'lib/sfg_rate.yaml').read_text())
PLACE = yaml.safe_load((ROOT / 'tools/struct_sfg.yaml').read_text())['place']
EPS = 1e-6


def fall(v, full, zero):
  """1 up to `full`, falling in a straight line to 0 at `zero` (or the other way round if zero < full)."""
  return min(1.0, max(0.0, (zero - v) / (zero - full)))


def apart(a, b):
  """The distance between two boxes (x0, y0, x1, y1); 0 if they touch or overlap."""
  dx, dy = max(a[0] - b[2], b[0] - a[2], 0), max(a[1] - b[3], b[1] - a[3], 0)
  return (dx * dx + dy * dy) ** 0.5


class Seen:
  """What the rules look at: elements, texts, arrows and wires as boxes in cm."""

  def __init__(self, fig, pen):
    self.fig, g = fig, fig.g
    self.shapes = {n: b for kind, n, b in pen.boxes if kind == 'shape' and fig.nodes[n]['type'] not in ('dot', 'tip')}
    self.texts = [(t, b) for kind, t, b in pen.boxes if kind == 'text']
    self.into = {b['to']: b['from'] for b in fig.branches if fig.points[b['to']]['type'] in ('dot', 'pin', 'output', 'tip')}
    self.wires, self.arrows = defaultdict(list), []      # signal: its straight pieces; the arrowheads
    for b in fig.branches:
      p = fig.path(b)
      self.wires[self.source(b['from'])] += [tuple(sorted((a, c))) for a, c in zip(p, p[1:]) if a != c]
      if ('arrow', p[-1]) in pen.drawn:
        (x, y), (ux, uy), k = p[-1], sfg_draw.unit(p[-2], p[-1]), sfg_draw.STYLE['arrow']
        w, n = k['width'] / 2, k['length']
        self.arrows.append((min(x, x - ux * n) - abs(uy) * w, min(y, y - uy * n) - abs(ux) * w,
                            max(x, x - ux * n) + abs(uy) * w, max(y, y - uy * n) + abs(ux) * w))
    self.runs = [(s, *r) for s, pieces in self.wires.items() for r in self.joined(pieces)]
    self.columns = []                                    # elements whose widths overlap stand in one column
    for n, b in sorted(self.shapes.items(), key=lambda q: q[1][0]):
      if self.columns and b[0] < self.columns[-1][1] - EPS:
        self.columns[-1][1] = max(self.columns[-1][1], b[2]); self.columns[-1][2].append(n)
      else: self.columns.append([b[0], b[2], [n]])

  def source(self, n):
    while n in self.into: n = self.into[n]
    return n

  @staticmethod
  def joined(pieces):
    """The pieces of one signal, those in line with each other as one."""
    out = []
    for k in (0, 1):
      rows = defaultdict(list)
      for a, b in pieces:
        if abs(a[1 - k] - b[1 - k]) < EPS: rows[round(a[1 - k], 4)].append(sorted((a[k], b[k])))
      for at, spans in rows.items():
        spans.sort()
        cur = spans[0]
        for s in spans[1:] + [[float('inf')] * 2]:
          if s[0] <= cur[1] + EPS: cur[1] = max(cur[1], s[1]); continue
          out.append(((cur[0], at), (cur[1], at)) if k == 0 else ((at, cur[0]), (at, cur[1]))); cur = s
    return out


# ── the rules: each returns (score, [(how bad, x, y, what)]) ──────────────────────────────────────────────────────
def even(gaps, r):
  """Score of a list of (gap, x, y): their spread divided by their mean."""
  v = [q[0] for q in gaps]
  if len(v) < 2 or mean(v) < EPS: return 1.0, []
  return fall(pstdev(v) / mean(v), r['free'], r['zero']), sorted(((abs(a - mean(v)), x, y, f'gap {a:.1f} cm, mean {mean(v):.1f}') for a, x, y in gaps), reverse=True)


def column_spacing(s, r):
  return even([(b[0] - a[1], a[1], s.shapes[a[2][0]][1]) for a, b in zip(s.columns, s.columns[1:])], r)


def row_spacing(s, r):
  gaps = []
  for _, _, names in s.columns:
    v = sorted((s.shapes[n] for n in names), key=lambda b: b[1])
    for a, b in zip(v, v[1:]):
      rows = {round(p[1], 3) for _, p, q in s.runs if abs(p[1] - q[1]) < EPS and a[3] < p[1] < b[1] and p[0] < a[2] and q[0] > a[0]}
      if b[1] > a[3]: gaps.append((max(0, b[1] - a[3] - r['wire'] * len(rows)), a[0], a[3]))
  return even(gaps, r)


def near(pairs, items, r):
  """Score of a rule about distances: the share of items without anything nearer than r['near']."""
  bad = {}
  for item, d, box, what in pairs:
    if d < r['near'] - EPS and (item not in bad or d < bad[item][0]): bad[item] = (d, box[0], box[1], what)
  return 1 - len(bad) / max(1, items), sorted(bad.values())


def crowding(s, r):
  def pairs():
    names = list(s.shapes)
    for i, n in enumerate(names):
      for m in names[i + 1:]: yield n, apart(s.shapes[n], s.shapes[m]), s.shapes[n], f'{n} and {m}'
      own = {s.source(b['from']) for b in s.fig.branches if n in (b['from'].split('.')[0], b['to'].split('.')[0])}
      for w, a, b in s.runs:
        if w not in own: yield n, apart(s.shapes[n], (*a, *b)), s.shapes[n], f'{n} and the wire of {w}'
  return near(pairs(), len(s.shapes), r)


def wire_length(s, r):
  size = lambda a, b: abs(a[0] - b[0]) + abs(a[1] - b[1])
  runs = [(size(a, b), a, w) for w, a, b in s.runs]
  total = sum(q[0] for q in runs)
  long = sorted(((n, *a, f'{n:.1f} cm, wire of {w}') for n, a, w in runs if n > r['free']), reverse=True)
  return sum(n * fall(n, r['free'], r['zero']) for n, _, _ in runs) / total if total else 1.0, long


def input_wires(s, r):
  far = []
  for n, d in s.fig.nodes.items():
    if d['type'] != 'input': continue
    x = d['xy'][0]
    ends = [s.fig.points[b['to']]['xy'][0] for b in s.fig.branches if s.source(b['from']) == n and s.fig.points[b['to']]['type'] != 'dot']
    if ends: far.append((max(0, min(ends) - x), x, d['xy'][1], n))
  return (mean(fall(q[0], r['free'], r['zero']) for q in far) if far else 1.0,
          sorted(((q[0], q[1], q[2], f'{q[0]:.1f} cm from {q[3]} to its first element') for q in far if q[0] > r['free']), reverse=True))


def output_wires(s, r):
  far = []
  for n, d in s.fig.nodes.items():
    if d['type'] != 'output' or n not in s.into: continue
    x, y = s.fig.points[s.source(n)]['xy']
    far.append((max(0, d['xy'][0] - x), x, y, n))
  return (mean(fall(q[0], r['free'], r['zero']) for q in far) if far else 1.0,
          sorted(((q[0], q[1], q[2], f'{q[0]:.1f} cm from its element to {q[3]}') for q in far if q[0] > r['free']), reverse=True))


def label_arrow(s, r):
  return near(((i, apart(b, a), b, t) for i, (t, b) in enumerate(s.texts) for a in s.arrows), len(s.texts), r)


def label_box(s, r):
  def gap(t, b):                                         # inside: to the nearest side; outside: to the box
    inside = min(t[0] - b[0], t[1] - b[1], b[2] - t[2], b[3] - t[3])
    return inside if inside > 0 else apart(t, b)
  return near(((i, gap(b, a), b, f'{t} and {n}') for i, (t, b) in enumerate(s.texts) for n, a in s.shapes.items()), len(s.texts), r)


def label_wire(s, r):
  return near(((i, apart(b, (*a, *c)) - sfg_draw.STYLE['wire'] / 2, b, f'{t} and the wire of {w}')
               for i, (t, b) in enumerate(s.texts) for w, a, c in s.runs), len(s.texts), r)


def label_label(s, r):
  return near(((i, apart(b, c), b, f'{t} and {u}') for i, (t, b) in enumerate(s.texts) for j, (u, c) in enumerate(s.texts) if i != j), len(s.texts), r)


def crossings(s, r):
  flat = [q for q in s.runs if abs(q[1][1] - q[2][1]) < EPS]
  up = [q for q in s.runs if abs(q[1][1] - q[2][1]) >= EPS]
  at = [(1, v[1][0], h[1][1], f'{h[0]} and {v[0]}') for h in flat for v in up
        if h[0] != v[0] and h[1][0] + EPS < v[1][0] < h[2][0] - EPS and v[1][1] + EPS < h[1][1] < v[2][1] - EPS]
  return fall(len(at) / max(1, len(s.wires)), 0, r['zero']), at


def bends(s, r):
  first, bad, ends = {b['to']: b for b in s.fig.branches}, [], 0
  for b in s.fig.branches:
    if s.fig.points[b['to']]['type'] in ('dot', 'tip'): continue
    way, n = s.fig.path(b), b['from']
    while s.fig.points[n]['type'] == 'dot' and n in first:
      way = s.fig.path(first[n])[:-1] + way; n = first[n]['from']
    turns = [p for p in zip(way, way[1:], way[2:]) if (abs(p[0][0] - p[1][0]) < EPS) != (abs(p[1][0] - p[2][0]) < EPS)]
    ends += 1
    if len(turns) > (r['forward'] if way[-1][0] > way[0][0] else r['back']):
      bad.append((len(turns), *turns[0][1], f"{len(turns)} bends, {n} -> {b['to']}"))
  return 1 - len(bad) / max(1, ends), sorted(bad, reverse=True)


def emptiness(s, r):
  boxes = [*s.shapes.values(), *(b for _, b in s.texts), *((*a, *b) for _, a, b in s.runs)]
  if not boxes: return 1.0, []
  k, x0, y0 = r['raster'], min(b[0] for b in boxes), min(b[1] for b in boxes)
  cells = {(i, j) for b in boxes for i in range(int((b[0] - x0) / k), int((b[2] - x0) / k) + 1) for j in range(int((b[1] - y0) / k), int((b[3] - y0) / k) + 1)}
  share = len(cells) / ((max(i for i, _ in cells) + 1) * (max(j for _, j in cells) + 1))
  return fall(share, r['full'], r['low']), [(share, x0, y0, f'{100 * share:.0f} % of the paper used')]


def readable(s, r):
  boxes = [*s.shapes.values(), *(b for _, b in s.texts), *((*a, *b) for _, a, b in s.runs)]
  if not boxes: return 1.0, []
  w, h = max(b[2] for b in boxes) - min(b[0] for b in boxes), max(b[3] for b in boxes) - min(b[1] for b in boxes)
  pt = r['pt'] * min(1, r['page'][0] / w, r['page'][1] / h)
  return fall(pt, r['full'], r['zero']), [(pt, 0, 0, f"{w:.0f} x {h:.0f} cm: {r['pt']} pt becomes {pt:.1f} pt on the page")]


def rate(fig, pen):
  """{rating, faults: [(what, column, row)], rules: {rule: (score, places in grid steps)}}."""
  s = Seen(fig, pen)
  faults = sfg_place.measures(fig, pen, PLACE)[1]
  faults += [(f'the wires of {a} and {b} touch', x / fig.g, y / fig.g) for a, b, (x, y) in sfg_blocks.touching(fig)] if fig.arch.get('view') == 'block' else []
  rules = {}
  for name, r in CFG['rules'].items():
    score, places = globals()[name.replace('-', '_')](s, r)
    rules[name] = (score, [(what, x / fig.g, y / fig.g) for _, x, y, what in places])
  weight = {n: CFG['weights'][CFG['rules'][n]['class']] for n in rules}
  mark = 10 * sum(weight[n] * v[0] for n, v in rules.items()) / sum(weight.values())
  return {'rating': max(0.0, mark - CFG['penalty'] * min(len(faults), CFG['most_faults'])), 'faults': faults, 'rules': rules}


def rate_file(path):
  """rate() of a figure file, with its saved edits."""
  import cairo
  arch, _ = sfg_edits.applied(yaml.safe_load(Path(path).read_text()))
  fig = sfg_draw.Fig(arch)
  ctx = cairo.Context(cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None)); ctx.scale(sfg_draw.PT, sfg_draw.PT)
  return rate(fig, sfg_draw.draw(ctx, fig))


def lines(got):
  """The rating as printed: each rule that is not fully met, with its worst places."""
  out = [f"rating {got['rating']:.1f} of 10, faults {len(got['faults'])}"]
  out += [f'  fault: {what}, column {x:.0f}, row {y:.0f}' for what, x, y in got['faults'][:CFG['worst']]]
  for n, (score, places) in sorted(got['rules'].items(), key=lambda q: q[1][0]):
    if score > 0.995: continue
    out.append(f"  {score:.2f} {n}: {CFG['rules'][n]['text']}")
    out += [f'         {what}, column {x:.0f}, row {y:.0f}' for what, x, y in places[:CFG['worst']]]
  return out


def cases():
  """Whether each figure judged worse is rated lower than its better one, in all and by the rule named."""
  ok = True
  for c in CFG['cases']:
    a, b = rate_file(ROOT / c['worse']), rate_file(ROOT / c['better'])
    x, y = a['rules'][c['rule']][0], b['rules'][c['rule']][0]
    good = a['rating'] < b['rating'] and x < y
    ok &= good
    print(f"{'ok ' if good else 'NOT'} {c['worse']}: rating {a['rating']:.1f} -> {b['rating']:.1f}, {c['rule']} {x:.2f} -> {y:.2f}  ({c['why']})")
  return ok


def main():
  ap = argparse.ArgumentParser(description='Rating of figures, 0 to 10.')
  ap.add_argument('figures', nargs='*', help='figure files written by tools/struct_sfg.py')
  ap.add_argument('--cases', action='store_true', help='check the rules against the figures the designer judged')
  a = ap.parse_args()
  if a.cases: sys.exit(0 if cases() else 1)
  for f in a.figures:
    print(f); print('\n'.join(lines(rate_file(f))))


if __name__ == '__main__':
  main()
