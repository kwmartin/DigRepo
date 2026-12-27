"""Shared parts of the layout-review tools (CarrySave docs/procedures/xschem_drawing.md item 15): parse a generated schematic
(each instance line owns the wire and label lines after it; title and ports fixed), block footprints from the .sym
files, grid/flow placement, the item 15.8 scores, and writing. Used by the per-cell scripts (first:
tools/sch_review/cmplx_rsntr2_layouts.py); the same
logic as tools/sch_review/km_coeff_gen7_layouts.py (kept as it was used for KM_COEFF_GEN7)."""
import itertools
import re
import subprocess
from pathlib import Path

from PIL import ImageFont

STD = Path('/home/martin/.xschem/verilogParse/lib/std28_lib')
FONT = ImageFont.truetype(subprocess.run(['fc-match', '-f', '%{file}', 'Sans'], capture_output=True, text=True,
                                         check=True).stdout, 100)
TITLE_W = (-160, -40, 1020, 15)
GRID, GAP = 10, 20
TOL = 0.12      # guideline 1 approximate: 1.38..1.98 accepted, A scores the shortfall (designer accepted 2026-11-30)
hit = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
area = lambda r: (r[2] - r[0]) * (r[3] - r[1])
clip = lambda v: round(max(0.0, min(10.0, v)), 1)
bbox = lambda rs: (min(r[0] for r in rs), min(r[1] for r in rs), max(r[2] for r in rs), max(r[3] for r in rs))
snap = lambda v: GRID * round(v / GRID)
up = lambda v: GRID * -(-v // GRID)


def text_w(t, ts):
  return FONT.getlength(t) * 0.083 * ts / 0.2


def sym_box(rel):
  xs, ys = [], []
  for l in (STD / rel).read_text().split('\n'):
    m = re.match(r'([BL]) \d+ (\S+) (\S+) (\S+) (\S+)', l)
    if m:
      xs += [float(m.group(2)), float(m.group(4))]; ys += [float(m.group(3)), float(m.group(5))]
    t = re.match(r'T \{@(?:name|symname)\} (\S+) (\S+)', l)
    if t:
      ys += [float(t.group(2)) - 4, float(t.group(2)) + 12]
  return min(xs), min(ys), max(xs), max(ys)


def label_rects(lines, dx, dy):
  out = []
  for l in lines:
    c = re.match(r'C \{\S*(lab1?_pin2?)\.sym\} (\S+) (\S+) 0 (\d) .*lab=([^ }]+)', l)
    if c:
      lx, ly = float(c.group(2)) + dx, float(c.group(3)) + dy
      tw = text_w(c.group(5), 0.2 if c.group(1) == 'lab_pin2' else 0.33)
      out.append((lx + 7.5, ly - 10, lx + 7.5 + tw, ly + 6) if c.group(4) == '1' else (lx - 7.5 - tw, ly - 10, lx - 7.5, ly + 6))
  return out


class Sch:
  def __init__(self, path):
    self.head, self.inst, self.fixed, cur = [], {}, [], None
    for l in Path(path).read_text().split('\n'):
      c = re.match(r'C \{(\S+)\} (\S+) (\S+) \S+ \S+ \{.*?name=([^ }]+)', l)
      if c and not re.search(r'lab1?_(pin2?|wire)', c.group(1)):
        if re.search(r'(title|ipin|opin)\.sym', c.group(1)):
          cur = None; self.fixed.append(l); continue
        cur = c.group(4)
        self.inst[cur] = dict(sym=c.group(1), x=float(c.group(2)), y=float(c.group(3)), lines=[l], box=sym_box(c.group(1)))
      elif cur and (l.startswith('N ') or (c and re.search(r'lab1?_', c.group(1)))):
        self.inst[cur]['lines'].append(l)
      elif not self.inst and not l.startswith(('N ', 'C ')):
        self.head.append(l)
      else:
        self.fixed.append(l)
    self.FX = self.fixed_rects()
    P = self.FX[1:]
    self.X0 = max(r[2] for r in P) + 2 * GAP          # right of the port column
    self.Y0 = min(r[1] for r in P) + 10               # top-aligned with the first port
    self.PB = max(r[3] for r in P) + 2 * GAP          # below the port column
    self.XL = min(r[0] for r in P)

  def fixed_rects(self):
    out = []
    for l in self.fixed:
      c = re.match(r'C \{\S*(title|ipin|opin)\.sym\} (\S+) (\S+) ', l)
      if c and c.group(1) == 'title':
        x, y = float(c.group(2)), float(c.group(3))
        out.append((x + TITLE_W[0], y + TITLE_W[1], x + TITLE_W[2], y + TITLE_W[3]))
      elif c:
        lab = re.search(r'lab=([^ }]+)', l).group(1); x, y = float(c.group(2)), float(c.group(3))
        out.append((x - 25 - text_w(lab, 0.33), y - 10, x + 10, y + 6))
    return out + label_rects(self.fixed, 0, 0)

  def rects(self, n, x, y):
    d = self.inst[n]; b = d['box']; dx, dy = x - d['x'], y - d['y']
    return [(x + b[0], y + b[1], x + b[2], y + b[3])] + label_rects(d['lines'], dx, dy)

  def foot(self, n):
    return bbox(self.rects(n, 0, 0))

  def grid(self, names, cols, x, y, pos):
    """Row-major grid, symbols aligned per column/row, pitch on the grid; top-left at (x, y). Returns the bbox."""
    fs = [self.foot(n) for n in names]
    F0, F1 = min(f[0] for f in fs), min(f[1] for f in fs)
    cw = up(max(f[2] for f in fs) - F0 + GAP); ch = up(max(f[3] for f in fs) - F1 + GAP)
    for i, n in enumerate(names):
      r, c = divmod(i, cols)
      pos[n] = (snap(x - F0) + c * cw, snap(y - F1) + r * ch)
    rows = (len(names) + cols - 1) // cols
    return x, y, x + cols * cw - GAP, y + rows * ch - GAP

  def flow(self, rows, x, y, pos):
    """Rows of names left to right at natural widths, rows stacked. Returns the bbox."""
    yy, right = y, x
    for row in rows:
      fs = [self.foot(n) for n in row]; xx = x
      for n, f in zip(row, fs):
        pos[n] = (snap(xx - f[0]), snap(yy - f[1])); xx += f[2] - f[0] + GAP
      right = max(right, xx - GAP); yy += max(f[3] - f[1] for f in fs) + GAP
    return x, y, right, yy - GAP

  def size(self, fn, *a):
    b = fn(*a, {}); return b[2] - b[0], b[3] - b[1]

  def score(self, pos, largest, inputs, drivers, others):
    """item 15.8 scores. largest: names of the largest group; inputs: input-side blocks that should be above
    the largest group's bottom (6a: before what they feed); drivers: near the top or left (6b); others: list of
    other groups (name lists) that should be landscape (6c)."""
    el = {n: self.rects(n, *pos[n]) for n in self.inst}
    bb = bbox([r for v in el.values() for r in v] + self.FX)
    W, H = bb[2] - bb[0], bb[3] - bb[1]; ratio = W / H
    coll = [(a, b) for a, b in itertools.combinations(el, 2) if any(hit(p, q) for p in el[a] for q in el[b])]
    coll += [(a, 'title/ports') for a in el if any(hit(p, q) for p in el[a] for q in self.FX)]
    g = bbox([r for n in largest for r in el[n]]); gr = (g[2] - g[0]) / (g[3] - g[1])
    G = clip(10 * (1 - 2 * abs((g[0] + g[2]) / 2 - (bb[0] + bb[2]) / 2) / W) * (1 if gr >= 1.2 else 0.3))
    dist = 0 if 1.5 <= ratio <= 1.86 else min(abs(ratio - 1.5), abs(ratio - 1.86))
    A = clip(10 - 20 * dist)
    cy = lambda n: (el[n][0][1] + el[n][0][3]) / 2
    cx = lambda n: (el[n][0][0] + el[n][0][2]) / 2
    fi = sum(cy(n) < g[3] for n in inputs) / len(inputs) if inputs else 1
    fd = sum(cx(n) < bb[0] + 0.35 * W or cy(n) < bb[1] + 0.35 * H for n in drivers) / len(drivers) if drivers else 1
    I = clip(10 * (fi + fd) / 2)
    ob = [bbox([el[n][0] for n in o]) for o in others if len(o) > 1]
    O = clip(sum(10 if (b[2] - b[0]) / (b[3] - b[1]) >= 1.2 else 3 for b in ob) / len(ob)) if ob else 10.0
    D = clip(10 * sum(area(self.foot(n)) for n in self.inst) / (W * H) / 0.7)
    s = dict(W=round(W), H=round(H), ratio=round(ratio, 2), G=G, A=A, I=I, O=O, D=D,
             total=round(5 * G + 3 * A + 2 * I + O + D, 1), largest_ratio=round(gr, 2), collisions=coll)
    s['breaks'] = [b for b, bad in (('1 aspect %.2f' % ratio, not 1.5 - TOL <= ratio <= 1.86 + TOL),
                                    ('3/6c largest group not landscape', gr < 1.2), ('6 not centred', G < 7),
                                    ('6a/6b placement', I < 10)) if bad]
    return s

  def write(self, pos, path):
    out = self.head + self.fixed[:]
    for n, d in self.inst.items():
      dx, dy = pos[n][0] - d['x'], pos[n][1] - d['y']
      for l in d['lines']:
        m = re.match(r'N (\S+) (\S+) (\S+) (\S+) (.*)', l)
        c = re.match(r'C \{(\S+)\} (\S+) (\S+) (.*)', l)
        if m:
          x1, y1, x2, y2 = map(float, m.group(1, 2, 3, 4))
          l = f'N {x1 + dx:g} {y1 + dy:g} {x2 + dx:g} {y2 + dy:g} {m.group(5)}'
        elif c:
          l = f'C {{{c.group(1)}}} {float(c.group(2)) + dx:g} {float(c.group(3)) + dy:g} {c.group(4)}'
        out.append(l)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('\n'.join(l for l in out if l != '') + '\n')
