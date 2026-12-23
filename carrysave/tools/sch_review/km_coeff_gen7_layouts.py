"""Alternative placements of KM_COEFF_GEN7 (CarrySave docs/procedures/xschem_drawing.md item 15), with the item 15.8 scores.

Usage (CarrySave root): tools/sch_review/km_coeff_gen7_layouts.py ORIGINAL.sch OUTDIR
  -> OUTDIR/altN.sch (only layouts breaking none of guidelines 1-4, 6) and OUTDIR/scores.yaml (all)

Derived from tools/sch_review/km_coeff_gen6_layouts.py (KM_COEFF_GEN6 review), with:
- block sizes read from each instance's .sym (B, L, P lines; T lines for @name/@symname), not a table;
- every instance line owns the wire and label lines that follow it (the layout written by SimLib
  tools/struct_schematic.py), so a block moves with its stub wires and labels; title and ports stay fixed;
- the five criteria of item 15.8 computed: Total = 5G + 3A + 2I + O + D (out of 120), each 0..10:
    G  largest group (C table: TILO[23:0], RG1..RG15) horizontal and centred: 10*(1 - 2*|dx|/W), dx = horizontal
       offset of its centre from the drawing's centre, W = drawing width; x0.3 if its width:height < 1.2
    A  whole drawing (title block included) width:height in 1.5..1.86: 10 - 20*(distance outside the range)
    I  input-side blocks (ring, datapath) above the C table (6a), drivers within the top 35 % or left 35 % (6b):
       10 * (fraction of input-side blocks + fraction of drivers) / 2
    O  other groups (ring, datapath) landscape: 10 if width:height >= 1.2, else 3; mean over the groups
    D  compactness: 10 * (sum of block footprints / bounding-box area) / 0.7, at most 10
  Collisions (label rectangles overlapping) are listed, not scored (item 15.8: fixed after placement).
"""
import itertools
import re
import subprocess
import sys
from pathlib import Path

import yaml
from PIL import ImageFont

STD = Path('/home/martin/.xschem/verilogParse/lib/std28_lib')
FONT = ImageFont.truetype(subprocess.run(['fc-match', '-f', '%{file}', 'Sans'], capture_output=True, text=True,
                                         check=True).stdout, 100)
TITLE_W = (-160, -40, 1020, 15)               # title.sym extent relative to its origin (item 10i)
GRID, GAP = 10, 20
TOL = 0.12      # guideline 1 is approximate (item 15: "all approximate"; 1.5-1.86 is "the target"): 1.38..1.98 accepted, A scores the shortfall (assumption, 2026-11-30)


def text_w(t, ts):
  """Text width in g at text size ts (SimLib tools/dsp_schematic.py text_w(): 0.083 at size 0.2)."""
  return FONT.getlength(t) * 0.083 * ts / 0.2


def sym_box(rel):
  """Body extent (x0, y0, x1, y1) of a symbol, relative to its origin, from its B/L/P/T lines."""
  xs, ys = [], []
  for l in (STD / rel).read_text().split('\n'):
    m = re.match(r'([BL]) \d+ (\S+) (\S+) (\S+) (\S+)', l)
    if m:
      xs += [float(m.group(2)), float(m.group(4))]; ys += [float(m.group(3)), float(m.group(5))]
    t = re.match(r'T \{@(?:name|symname)\} (\S+) (\S+)', l)
    if t:
      ys += [float(t.group(2)) - 4, float(t.group(2)) + 12]
  return min(xs), min(ys), max(xs), max(ys)


# ---- parse: each component line owns the N and label lines after it ----
src = Path(sys.argv[1]).read_text().split('\n')
head, inst, fixed, cur = [], {}, [], None
for l in src:
  c = re.match(r'C \{(\S+)\} (\S+) (\S+) \S+ \S+ \{.*?name=([^ }]+)', l)
  if c and not re.search(r'lab_(pin2?|wire)', c.group(1)):
    if re.search(r'(title|ipin|opin)\.sym', c.group(1)):
      cur = None; fixed.append(l); continue
    cur = c.group(4)
    inst[cur] = dict(sym=c.group(1), x=float(c.group(2)), y=float(c.group(3)), lines=[l], box=sym_box(c.group(1)))
  elif cur and (l.startswith('N ') or (c and 'lab_' in c.group(1))):
    inst[cur]['lines'].append(l)
  elif not inst and not l.startswith(('N ', 'C ')):
    head.append(l)
  else:
    fixed.append(l)


def label_rects(lines, dx, dy):
  out = []
  for l in lines:
    c = re.match(r'C \{\S*(lab_pin2?)\.sym\} (\S+) (\S+) 0 (\d) .*lab=([^ }]+)', l)
    if c:
      lx, ly = float(c.group(2)) + dx, float(c.group(3)) + dy
      tw = text_w(c.group(5), 0.33 if c.group(1) == 'lab_pin' else 0.2)
      out.append((lx + 7.5, ly - 10, lx + 7.5 + tw, ly + 6) if c.group(4) == '1' else (lx - 7.5 - tw, ly - 10, lx - 7.5, ly + 6))
  return out


def rects(n, x, y):
  """Element rectangles of instance n with its origin at (x, y): body + each label text."""
  d = inst[n]; b = d['box']; dx, dy = x - d['x'], y - d['y']
  return [(x + b[0], y + b[1], x + b[2], y + b[3])] + label_rects(d['lines'], dx, dy)


def foot(n):
  r = rects(n, 0, 0)
  return min(a[0] for a in r), min(a[1] for a in r), max(a[2] for a in r), max(a[3] for a in r)


def fixed_rects():
  out = []
  for l in fixed:
    c = re.match(r'C \{\S*(title|ipin|opin)\.sym\} (\S+) (\S+) .*?(?:lab=([^ }]+))?', l)
    if c and c.group(1) == 'title':
      x, y = float(c.group(2)), float(c.group(3))
      out.append((x + TITLE_W[0], y + TITLE_W[1], x + TITLE_W[2], y + TITLE_W[3]))
    elif c:
      lab = re.search(r'lab=([^ }]+)', l).group(1); x, y = float(c.group(2)), float(c.group(3))
      out.append((x - 25 - text_w(lab, 0.33), y - 10, x + 10, y + 6))
  out += label_rects(fixed, 0, 0)
  return out


snap = lambda v: GRID * round(v / GRID)


def grid(names, cols, x, y, pos):
  """Row-major grid; cell = largest footprint + GAP; top-left at (x, y). Returns the bbox."""
  fs = [foot(n) for n in names]
  cw = max(f[2] - f[0] for f in fs) + GAP; ch = max(f[3] - f[1] for f in fs) + GAP
  for i, (n, f) in enumerate(zip(names, fs)):
    r, c = divmod(i, cols)
    pos[n] = (snap(x + c * cw - f[0]), snap(y + r * ch - f[1]))
  rows = (len(names) + cols - 1) // cols
  return x, y, x + cols * cw - GAP, y + rows * ch - GAP


def flow(rows, x, y, pos):
  """Rows of names left to right at natural widths, rows stacked. Returns the bbox."""
  yy, right = y, x
  for row in rows:
    fs = [foot(n) for n in row]; xx = x
    for n, f in zip(row, fs):
      pos[n] = (snap(xx - f[0]), snap(yy - f[1])); xx += f[2] - f[0] + GAP
    right = max(right, xx - GAP); yy += max(f[3] - f[1] for f in fs) + GAP
  return x, y, right, yy - GAP


def size(fn, *a):
  b = fn(*a, {}); return b[2] - b[0], b[3] - b[1]


# ---- groups (item 15.2) ----
G1 = ['TILO[23:0]'] + [f'RG{k}' for k in range(1, 16)]                    # the table C[0..15]: largest group
RING = [f'D_{k}' for k in range(8)]                                       # phase ring PH[15:0]
DP = ['X4', 'CLA_ACC', 'ACC_[7:0]', 'X1', 'CLA1', 'RG0']                  # UPD, dither accumulator, CF, SUM, RSUM
DRV = ['S2DIFF', 'BUFFR_[4:0]', 'BUF_U', 'BUF_S', 'TIHI_H', 'TILO_Z']     # clock drivers, buffers, tie cells
assert set(G1 + RING + DP + DRV) == set(inst), set(inst) ^ set(G1 + RING + DP + DRV)
FX = fixed_rects()
X0 = max(r[2] for r in FX[1:] if r[0] < 400) + 2 * GAP                    # right of the port column
Y0 = min(r[1] for r in FX[1:]) + 10                                       # top-aligned with the first port
PB = max(r[3] for r in FX[1:] if r[0] < 400) + 2 * GAP                    # below the port column
XL = min(r[0] for r in FX[1:])


def L1(pos):
  """ring 4x2 top left, datapath 3x2 top right, C table 4x4 below; drivers under the ports (KM_COEFF_GEN6's chosen pattern)"""
  a = grid(RING, 4, X0, Y0, pos)
  b = grid(DP, 3, a[2] + 2 * GAP, Y0, pos)
  grid(G1, 4, X0, max(a[3], b[3]) + 2 * GAP, pos)
  flow([[n] for n in DRV], XL, PB, pos)


def L2(pos):
  """datapath as one row of 6 on top, ring 4x2 under it on the left, C table 4x4 below; drivers under the ports"""
  b = flow([DP], X0, Y0, pos)
  a = grid(RING, 4, X0, b[3] + 2 * GAP, pos)
  grid(G1, 4, X0, a[3] + 2 * GAP, pos)
  flow([[n] for n in DRV], XL, PB, pos)


def L3(pos):
  """drivers in a row along the top, datapath 3x2 and ring 4x2 side by side below them, C table 4x4 centred at the bottom"""
  d = flow([DRV], X0, Y0, pos)
  b = grid(DP, 3, X0, d[3] + 2 * GAP, pos)
  a = grid(RING, 4, b[2] + 2 * GAP, d[3] + 2 * GAP, pos)
  gw = size(grid, G1, 4, 0, 0)[0]
  grid(G1, 4, X0 + max(0, (a[2] - X0 - gw) / 2), max(a[3], b[3]) + 2 * GAP, pos)


def L4(pos):
  """datapath 3x2 top left, ring 4x2 top right, C table 4x4 below; drivers two per row under the ports"""
  b = grid(DP, 3, X0, Y0, pos)
  a = grid(RING, 4, b[2] + 2 * GAP, Y0, pos)
  grid(G1, 4, X0, max(a[3], b[3]) + 2 * GAP, pos)
  flow([DRV[i:i + 2] for i in range(0, len(DRV), 2)], XL, PB, pos)


def L5(pos):
  """datapath 3x2 on top, ring 4x2 under it, C table 4x4 at the bottom, all left-aligned; drivers under the ports"""
  b = grid(DP, 3, X0, Y0, pos)
  a = grid(RING, 4, X0, b[3] + 2 * GAP, pos)
  grid(G1, 4, X0, a[3] + 2 * GAP, pos)
  flow([[n] for n in DRV], XL, PB, pos)


def L6(pos):
  """ring 4x2 on top, datapath 3x2 under it, C table 4x4 at the bottom, upper groups centred over the table; drivers under the ports"""
  gw = size(grid, G1, 4, 0, 0)[0]
  rw = size(grid, RING, 4, 0, 0)[0]; dw = size(grid, DP, 3, 0, 0)[0]
  a = grid(RING, 4, X0 + (gw - rw) / 2, Y0, pos)
  b = grid(DP, 3, X0 + (gw - dw) / 2, a[3] + 2 * GAP, pos)
  grid(G1, 4, X0, b[3] + 2 * GAP, pos)
  flow([[n] for n in DRV], XL, PB, pos)


def L7(pos):
  """datapath as one row of 6 on top, ring 4x2 centred under it, C table 4x4 at the bottom; drivers two per row under the ports"""
  gw = size(grid, G1, 4, 0, 0)[0]; rw = size(grid, RING, 4, 0, 0)[0]
  b = flow([DP], X0, Y0, pos)
  a = grid(RING, 4, X0 + (gw - rw) / 2, b[3] + 2 * GAP, pos)
  grid(G1, 4, X0, a[3] + 2 * GAP, pos)
  flow([DRV[i:i + 2] for i in range(0, len(DRV), 2)], XL, PB, pos)


def L8(pos):
  """drivers in a row along the top, then datapath 3x2, ring 4x2, C table 4x4, stacked and left-aligned"""
  d = flow([DRV], X0, Y0, pos)
  b = grid(DP, 3, X0, d[3] + 2 * GAP, pos)
  a = grid(RING, 4, X0, b[3] + 2 * GAP, pos)
  grid(G1, 4, X0, a[3] + 2 * GAP, pos)


def L9(pos):
  """datapath 3x2 on top, ring as one row of 8 under it, C table 4x4 at the bottom, left-aligned; drivers under the ports"""
  b = grid(DP, 3, X0, Y0, pos)
  a = grid(RING, 8, X0, b[3] + 2 * GAP, pos)
  grid(G1, 4, X0, a[3] + 2 * GAP, pos)
  flow([[n] for n in DRV], XL, PB, pos)


def L10(pos):
  """ring as one row of 8 on top, datapath 3x2 centred under it, C table 4x4 at the bottom; drivers under the ports"""
  gw = size(grid, G1, 4, 0, 0)[0]; dw = size(grid, DP, 3, 0, 0)[0]
  a = grid(RING, 8, X0, Y0, pos)
  b = grid(DP, 3, X0 + (gw - dw) / 2, a[3] + 2 * GAP, pos)
  grid(G1, 4, X0, b[3] + 2 * GAP, pos)
  flow([[n] for n in DRV], XL, PB, pos)


def L11(pos):
  """datapath 3x2 top left with the drivers in two rows of 3 to its right, ring row of 8, C table 4x4 at the bottom"""
  b = grid(DP, 3, X0, Y0, pos)
  flow([DRV[:3], DRV[3:]], b[2] + 2 * GAP, Y0, pos)
  a = grid(RING, 8, X0, b[3] + 2 * GAP, pos)
  grid(G1, 4, X0, a[3] + 2 * GAP, pos)


def L12(pos):
  """ring row of 8 on top, datapath 3x2 left-aligned under it, C table 4x4 at the bottom; drivers two per row under the ports"""
  a = grid(RING, 8, X0, Y0, pos)
  b = grid(DP, 3, X0, a[3] + 2 * GAP, pos)
  grid(G1, 4, X0, b[3] + 2 * GAP, pos)
  flow([DRV[i:i + 2] for i in range(0, len(DRV), 2)], XL, PB, pos)


def L13(pos):
  """datapath 2x3 top left, ring 4x2 to its right, C table 4x4 below, left-aligned; drivers under the ports"""
  b = grid(DP, 2, X0, Y0, pos)
  a = grid(RING, 4, b[2] + 2 * GAP, Y0, pos)
  grid(G1, 4, X0, max(a[3], b[3]) + 2 * GAP, pos)
  flow([[n] for n in DRV], XL, PB, pos)


def L14(pos):
  """ring 4x2 top left, datapath 2x3 to its right, C table 4x4 below; drivers under the ports"""
  a = grid(RING, 4, X0, Y0, pos)
  b = grid(DP, 2, a[2] + 2 * GAP, Y0, pos)
  grid(G1, 4, X0, max(a[3], b[3]) + 2 * GAP, pos)
  flow([[n] for n in DRV], XL, PB, pos)


def L15(pos):
  """datapath 2x3 top left, ring 4x2 to its right, C table 4x4 centred under both; drivers two per row under the ports"""
  b = grid(DP, 2, X0, Y0, pos)
  a = grid(RING, 4, b[2] + 2 * GAP, Y0, pos)
  gw = size(grid, G1, 4, 0, 0)[0]
  grid(G1, 4, X0 + max(0, (a[2] - X0 - gw) / 2), max(a[3], b[3]) + 2 * GAP, pos)
  flow([DRV[i:i + 2] for i in range(0, len(DRV), 2)], XL, PB, pos)


def L16(pos):
  """ring 4x2 top left with the ring's drivers row (S2DIFF, BUFFR) under it, datapath 2x3 to the right, C table 4x4 below"""
  a = grid(RING, 4, X0, Y0, pos)
  d = flow([DRV], X0, a[3] + 2 * GAP, pos)
  b = grid(DP, 2, max(a[2], d[2]) + 2 * GAP, Y0, pos)
  grid(G1, 4, X0, max(d[3], b[3]) + 2 * GAP, pos)


def breaks(s):
  """Guidelines 1-4 and 6 (item 15.9) a layout breaks: 1 aspect, 3/6c table not landscape, 6 table off-centre
  (G < 7), 6a/6b input-side blocks or drivers misplaced (I < 10)."""
  out = []
  if not 1.5 - TOL <= s['ratio'] <= 1.86 + TOL: out.append('1 aspect %.2f' % s['ratio'])
  if s['table_ratio'] < 1.2: out.append('3/6c table not landscape')
  if s['G'] < 7: out.append('6 table not centred')
  if s['I'] < 10: out.append('6a/6b placement')
  return out


hit = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
area = lambda r: (r[2] - r[0]) * (r[3] - r[1])
clip = lambda v: round(max(0.0, min(10.0, v)), 1)


def bbox(rs):
  return min(r[0] for r in rs), min(r[1] for r in rs), max(r[2] for r in rs), max(r[3] for r in rs)


def score(pos):
  el = {n: rects(n, *pos[n]) for n in inst}
  bb = bbox([r for v in el.values() for r in v] + FX)
  W, H = bb[2] - bb[0], bb[3] - bb[1]; ratio = W / H
  coll = [(a, b) for a, b in itertools.combinations(el, 2) if any(hit(p, q) for p in el[a] for q in el[b])]
  coll += [(a, 'title/ports') for a in el if any(hit(p, q) for p in el[a] for q in FX)]
  gb = {k: bbox([r for n in g for r in el[n]]) for k, g in (('G1', G1), ('RING', RING), ('DP', DP))}
  g1 = gb['G1']; g1r = (g1[2] - g1[0]) / (g1[3] - g1[1])
  hoff = abs((g1[0] + g1[2]) / 2 - (bb[0] + bb[2]) / 2)
  G = clip(10 * (1 - 2 * hoff / W) * (1 if g1r >= 1.2 else 0.3))
  dist = 0 if 1.5 <= ratio <= 1.86 else min(abs(ratio - 1.5), abs(ratio - 1.86))
  A = clip(10 - 20 * dist)
  cy = lambda n: (el[n][0][1] + el[n][0][3]) / 2
  cx = lambda n: (el[n][0][0] + el[n][0][2]) / 2
  fi = sum(cy(n) < g1[1] for n in RING + DP) / len(RING + DP)
  fd = sum(cx(n) < bb[0] + 0.35 * W or cy(n) < bb[1] + 0.35 * H for n in DRV) / len(DRV)
  I = clip(10 * (fi + fd) / 2)
  O = clip(sum(10 if (b[2] - b[0]) / (b[3] - b[1]) >= 1.2 else 3 for k, b in gb.items() if k != 'G1') / 2)
  fp = sum(area(foot(n)) for n in inst)
  D = clip(10 * fp / (W * H) / 0.7)
  return dict(W=round(W), H=round(H), ratio=round(ratio, 2), G=G, A=A, I=I, O=O, D=D,
              total=round(5 * G + 3 * A + 2 * I + O + D, 1), table_ratio=round(g1r, 2), collisions=coll)


def write(pos, path):
  out = head + fixed[:]
  for n, d in inst.items():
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


if __name__ == '__main__':
  res, outdir = {}, Path(sys.argv[2])
  for k, L in enumerate([L1, L2, L3, L4, L5, L6, L7, L8, L9, L10, L11, L12, L13, L14, L15, L16], 1):
    pos = {}
    L(pos)
    assert set(pos) == set(inst), set(inst) ^ set(pos)
    s = score(pos)
    res[f'alt{k}'] = dict(doc=L.__doc__, breaks=breaks(s), **s)
    if not res[f'alt{k}']['breaks']:
      write(pos, outdir / f'alt{k}.sch')                 # only layouts that break none of 1-4, 6 are kept
  res['original'] = dict(doc='the generated layout (place.py)', **score({n: (d['x'], d['y']) for n, d in inst.items()}))
  yaml.safe_dump(res, open(outdir / 'scores.yaml', 'w'), sort_keys=False, width=120)
  for k, v in res.items():
    print(k, {x: v[x] for x in ('W', 'H', 'ratio', 'G', 'A', 'I', 'O', 'D', 'total', 'table_ratio')},
          'breaks:', v.get('breaks'), 'collisions:', len(v['collisions']), v['collisions'][:4])
