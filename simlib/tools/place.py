"""Placement of a structural cell's instances by fuzzy design rules (plan ~/.claude/plans/schematic-placement-fuzzy.md;
designer's reference layouts: std28_lib km_lib/sch/CMPLX_REG2.sch, CMPLX_REG2A.sch; rules: CarrySave
doc/dsp_generate.md item 10).

Each block is a rectangle (its symbol plus the label text on each side). Six structured strategies place the
main blocks (a columns, b rows, c grid, d arrays, d2 wide arrays, f chains); peripheral blocks (tie cells, small
buffers and inverters) then go into free space, first under the port column. The best one is then annealed
(e annealed), which replaces it only if it costs less than 90 % of it.
Since 2026-11-30 (plan ~/.claude/plans/simlib-generator-item15-layout.md) the cost that chooses is score15():
the item 15.8 score of CarrySave doc/dsp_generate.md, Total = 5G + 3A + 2I + O + D out of 120, plus a hard
penalty for overlapping blocks: cost15 = 8 * overlap + (120 - Total) / 120. The width is no longer capped at the
title block (item 10i). A group strategy (s_groups: the largest same-cell group as a landscape grid under a band
of the other blocks) is tried in many variants. The older weighted cost below is still computed for reference:

  frame      parts beyond the title's right edge (the title's width is the frame)     weight W['frame']
  overlap    overlapping blocks (labels included) or closer than the clearance        W['overlap']
  aspect     |width / height - target| / target                                       W['aspect']
  flow       driver -> load pairs not in reading order (load above, or in the same band  W['flow']
             and left of its driver); peripherals and register outputs (feedback) exempt
  align      blocks whose left edge and top edge line up with no other block           W['align']
  wire       mean distance between connected blocks / the blocks' own size                  W['wire']
  arrays     same-cell blocks not on one row or one column                            W['arrays']
  emphasis   main blocks' centroid away from the centre of the drawing                W['emphasis']
  balance    visual-weight (area) centroid away from the centre                       W['balance']
  holes      empty fraction of a coarse grid over the drawing                         W['holes']
  spread     blocks farther than the clearance from their nearest neighbour (loose)   W['spread']
"""
import math
import random
import re

W = {'frame': 8.0, 'overlap': 8.0, 'aspect': 1.0, 'flow': 3.0, 'wire': 1.5, 'arrays': 3.0,
     'emphasis': 0.7, 'balance': 0.7, 'holes': 1.0, 'spread': 3.0, 'align': 3.0}
PERIPH = ('TI_LO', 'TI_HI', 'BUF', 'INV')


class Block:
  def __init__(self, name, cell, w, h, lv, ins, outs):
    self.name, self.cell, self.w, self.h, self.lv = name, cell, w, h, lv
    self.ins, self.outs = set(ins), set(outs)
    self.periph = any(cell.startswith(p) for p in PERIPH) and w * h < 60000
    self.state = False                       # a register: its outputs are feedback, exempt from reading order
    self.x = self.y = 0.0


def edges(blocks):
  """(driver, load) pairs through shared nets."""
  out = []
  for a in blocks:
    for b in blocks:
      if a is not b and a.outs & b.ins:
        out.append((a, b))
  return out


def cost(blocks, frame, target, gap, parts=False):
  x0f, y0f, x1f = frame
  xs0, ys0 = min(b.x for b in blocks), min(b.y for b in blocks)
  xs1, ys1 = max(b.x + b.w for b in blocks), max(b.y + b.h for b in blocks)
  Wd, Ht = xs1 - min(xs0, x0f), ys1 - min(ys0, y0f)
  diag = math.hypot(Wd, Ht)
  t = {}
  t['frame'] = (max(0.0, xs1 - x1f) + max(0.0, x0f - xs0) + max(0.0, y0f - ys0)) / (x1f - x0f)
  ov = 0.0
  for i, a in enumerate(blocks):
    for b in blocks[i + 1:]:
      dx = min(a.x + a.w, b.x + b.w) - max(a.x, b.x) + gap
      dy = min(a.y + a.h, b.y + b.h) - max(a.y, b.y) + gap
      if dx > 0 and dy > 0: ov += dx * dy
  t['overlap'] = min(1.0, ov / max(1.0, sum(b.w * b.h for b in blocks)))
  t['aspect'] = min(1.0, abs(Wd / Ht - target) / target)
  E = edges(blocks)
  def before(a, b):                                         # a before b in reading order: above, or same band and left
    if a.y + a.h <= b.y + 1: return True                    # a ends above b's top
    if b.y + b.h <= a.y + 1: return False                   # b entirely above a
    return a.x + a.w / 2 <= b.x + b.w / 2 + 1               # overlapping rows: left first
  EM = [(a, b) for a, b in E if not a.periph and not b.periph and not a.state]   # peripherals anywhere (rule 3);
                                                                                    # register outputs are feedback
  t['flow'] = sum(1 for a, b in EM if not before(a, b)) / len(EM) if EM else 0.0
  movable = [b for b in blocks if b.name != 'PORTS']
  lefts, tops = [round(b.x) for b in movable], [round(b.y) for b in movable]
  t['align'] = (sum(1 for b in movable if lefts.count(round(b.x)) == 1 and tops.count(round(b.y)) == 1)
                / len(movable)) if len(movable) > 1 else 0.0
  size = math.sqrt(sum(b.w * b.h for b in blocks))           # the blocks' own scale, not the drawing's
  t['wire'] = min(1.0, (sum(math.hypot(a.x + a.w / 2 - b.x - b.w / 2, a.y + a.h / 2 - b.y - b.h / 2) for a, b in E)
               / len(E) / (3 * size))) if E else 0.0
  def egap(a, b):                                           # edge-to-edge distance between two blocks
    return max(b.x - (a.x + a.w), a.x - (b.x + b.w), b.y - (a.y + a.h), a.y - (b.y + b.h), 0.0)
  near = [min(egap(a, b) for b in blocks if b is not a) for a in blocks] if len(blocks) > 1 else [0.0]
  t['spread'] = min(1.0, sum(max(0.0, g - gap) for g in near) / len(near) / (5 * gap))
  groups = {}
  for b in blocks:
    groups.setdefault(b.cell, []).append(b)
  mis = [min(max(b.y for b in g) - min(b.y for b in g), max(b.x for b in g) - min(b.x for b in g)) / diag
         for g in groups.values() if len(g) > 1]
  t['arrays'] = min(1.0, sum(mis) / len(mis) * 4) if mis else 0.0
  cx, cy = (xs0 + xs1) / 2, (ys0 + ys1) / 2
  main = [b for b in blocks if not b.periph] or blocks
  wsum = sum(b.w * b.h for b in main)
  mx = sum((b.x + b.w / 2) * b.w * b.h for b in main) / wsum
  my = sum((b.y + b.h / 2) * b.w * b.h for b in main) / wsum
  t['emphasis'] = math.hypot(mx - cx, my - cy) / (diag / 2)
  asum = sum(b.w * b.h for b in blocks)
  ax = sum((b.x + b.w / 2) * b.w * b.h for b in blocks) / asum
  ay = sum((b.y + b.h / 2) * b.w * b.h for b in blocks) / asum
  t['balance'] = math.hypot(ax - cx, ay - cy) / (diag / 2)
  n, empty = 8, 0
  for i in range(n):
    for j in range(n):
      gx, gy = xs0 + (i + 0.5) * (xs1 - xs0) / n, ys0 + (j + 0.5) * (ys1 - ys0) / n
      if not any(b.x <= gx <= b.x + b.w and b.y <= gy <= b.y + b.h for b in blocks):
        empty += 1
  t['holes'] = empty / n / n
  total = sum(W[k] * v for k, v in t.items())
  return (total, t) if parts else total


TITLE_H = 135          # title block height above the drawing area: frame y0 = title y + 110; top = title y - 25
TOL = 0.12             # guideline 1 approximate: 1.38..1.98 accepted (doc/dsp_generate.md item 15.1)


def groups_of(main):
  """Same-cell main blocks that have something in common (item 15.2), two or more: {cell: [blocks in natural
  name order]}. In a set of three or more, a member lacking an input net that more than half of the members share
  is not part of the group (KM_COEFF_GEN7: RG0, INIT on UPD, is the accumulator, not one of the table registers
  RG1..RG15, which all take INIT)."""
  g = {}
  for b in main:
    g.setdefault(b.cell, []).append(b)
  out = {}
  for c, v in g.items():
    if len(v) >= 3:
      cnt = {}
      for b in v:
        for n in b.ins:
          cnt[n] = cnt.get(n, 0) + 1
      common = {n for n, k in cnt.items() if k > len(v) / 2}
      v = [b for b in v if common <= b.ins]
    if len(v) >= 2:
      out[c] = sorted(v, key=lambda b: natural(b.name))
  return out


def ports_block(pbox):
  """The port column as a block (peripheral, fixed)."""
  px, py, pw, ph = pbox
  b = Block('PORTS', 'PORTS', pw, ph, -1, set(), set()); b.x, b.y = px, py; b.periph = True
  return b


def score15(blocks, frame, target=1.5, fixed=None):
  """item 15.8 of CarrySave doc/dsp_generate.md, each criterion 0..10; returns (total, parts, breaks).
  G largest group (most same-cell main blocks) centred horizontally, x0.3 unless landscape (width:height >= 1.2);
    with no group, the main blocks' centroid is used and the shape factor is 1.
  A drawing width:height (title block included) in 1.5..1.86: 10 - 20 * distance outside.
  I input-side main blocks (outside the largest group, level not above the group's) centred above the group's
    bottom (6a); peripherals within the left or top 35 % (6b).
  O other groups landscape (10 if width:height >= 1.2, else 3), mean.   D footprint / bounding box / 0.7."""
  main = [b for b in blocks if not b.periph and b.name != 'PORTS']
  per = [b for b in blocks if b.periph and b.name != 'PORTS']
  fx = fixed or [(frame[0], frame[1] - TITLE_H, frame[2], frame[1])]   # title block and port column (sch_geom)
  x0 = min([r[0] for r in fx] + [b.x for b in blocks]); y0 = min([r[1] for r in fx] + [b.y for b in blocks])
  x1 = max([r[2] for r in fx] + [b.x + b.w for b in blocks]); y1 = max([r[3] for r in fx] + [b.y + b.h for b in blocks])
  W, H = x1 - x0, y1 - y0; ratio = W / H
  clip = lambda v: max(0.0, min(10.0, v))
  box = lambda bs: (min(b.x for b in bs), min(b.y for b in bs), max(b.x + b.w for b in bs), max(b.y + b.h for b in bs))
  gs = groups_of(main)
  big = max(gs.values(), key=len) if gs else (main or blocks)
  g = box(big); gr = (g[2] - g[0]) / max(1.0, g[3] - g[1])
  shape = (1 if gr >= 1.2 else 0.3) if gs else 1
  G = clip(10 * (1 - 2 * abs((g[0] + g[2]) / 2 - (x0 + x1) / 2) / W) * shape)
  dist = 0 if 1.5 <= ratio <= 1.86 else min(abs(ratio - 1.5), abs(ratio - 1.86))
  A = clip(10 - 20 * dist)
  glv = min(b.lv for b in big)
  inp = [b for b in main if b not in big and b.lv <= glv] if gs else []
  fi = sum(b.y + b.h / 2 < g[3] for b in inp) / len(inp) if inp else 1
  fd = sum(b.x + b.w / 2 < x0 + 0.35 * W or b.y + b.h / 2 < y0 + 0.35 * H for b in per) / len(per) if per else 1
  I = clip(10 * (fi + fd) / 2)
  ob = [box(v) for v in gs.values() if v is not big]
  O = sum(10 if (b[2] - b[0]) / max(1.0, b[3] - b[1]) >= 1.2 else 3 for b in ob) / len(ob) if ob else 10.0
  D = clip(10 * sum(b.w * b.h for b in blocks if b.name != 'PORTS') / (W * H) / 0.7)
  total = 5 * G + 3 * A + 2 * I + O + D
  small = max(b.x + b.w for b in blocks) <= frame[2] and ratio > 1.86 + TOL   # title sets the aspect (item 15.1)
  brk = [k for k, bad in (('1 aspect %.2f' % ratio, not small and not 1.5 - TOL <= ratio <= 1.86 + TOL),
                          ('3/6c largest group not landscape', bool(gs) and gr < 1.2), ('6 not centred', G < 7),
                          ('6a/6b placement', I < 10)) if bad]
  parts = dict(G=round(G, 1), A=round(A, 1), I=round(I, 1), O=round(O, 1), D=round(D, 1), ratio=round(ratio, 2),
               dist=round(dist, 3))
  if small:
    parts['note'] = 'small cell: the title block sets the aspect (item 15.1)'
  return total, parts, brk


def cost15(blocks, frame, target, gap, fixed=None):
  """Hard overlap penalty + the item 15.8 shortfall: lower is better."""
  ov = 0.0
  for i, a in enumerate(blocks):
    for b in blocks[i + 1:]:
      dx = min(a.x + a.w, b.x + b.w) - max(a.x, b.x) + gap
      dy = min(a.y + a.h, b.y + b.h) - max(a.y, b.y) + gap
      if dx > 0 and dy > 0: ov += dx * dy
  ov = min(1.0, ov / max(1.0, sum(b.w * b.h for b in blocks)))
  total, parts, _ = score15(blocks, frame, target, fixed)
  # + 0.02 * distance outside 1.5..1.86: A stops at 0, this still prefers the nearer aspect (km_coeff_mux3)
  return W['overlap'] * ov + (120 - total) / 120 + 0.02 * min(parts['dist'], 20)


def _grid(bs, cols, x, y, gap):
  """Grid of blocks, row-major, symbols aligned per column and row, pitch on the 10g grid. Returns the bbox."""
  up = lambda v: 10 * math.ceil(v / 10)
  cw, ch = up(max(b.w for b in bs) + gap), up(max(b.h for b in bs) + gap)
  for i, b in enumerate(bs):
    r, c = divmod(i, cols)
    b.x, b.y = x + c * cw, y + r * ch
  rows = math.ceil(len(bs) / cols)
  return x, y, x + cols * cw - gap, y + rows * ch - gap


def rect_cols(n):
  """Column counts for a grid of n blocks that keep it roughly rectangular (item 15 guideline 3): the last row at
  least 75 % full (15 -> 3, 4, 5, 8, 15; 8 -> 2, 4, 8)."""
  return [c for c in range(1, n + 1) if n % c == 0 or n % c >= 0.75 * c]


def near(cands, want):
  """The candidate nearest to want (ties: the larger)."""
  return min(cands, key=lambda c: (abs(c - want), -c))


def s_groups_variants(main):
  """Parameters of the group strategy: (largest-group columns, other-group column rule, singles' columns, band)."""
  gs = groups_of(main)
  if not gs:
    return []
  big = max(gs.values(), key=len); n = len(big)
  members = {id(b) for g in gs.values() for b in g}
  singles = [b for b in main if id(b) not in members]
  sc = sorted({len(singles), math.ceil(len(singles) / 2), math.ceil(len(singles) / 3)} - {0}) or [1]
  sc = sorted({near(rect_cols(len(singles)), s) for s in sc}) if singles else [1]
  return [(gc, oc, s, band, al) for gc in rect_cols(n) for oc in ('square', 'two_rows') for s in sc
          for band in ('row', 'stack') for al in ('left', 'centre')]


def s_groups(main, x0, y0, gap, v):
  """item 15: the other groups and the single blocks in a band on top (6a: they feed the largest group), side by
  side ('row') or one under another ('stack'); the largest group as a grid of v[0] columns below, centred under
  the band (or the band centred over it)."""
  gc, oc, sc, band, al = v
  gs = groups_of(main)
  big = max(gs.values(), key=len)
  others = [g for g in gs.values() if g is not big]
  members = {id(b) for g in gs.values() for b in g}       # a group's outliers (RG0) are single blocks
  singles = sorted([b for b in main if id(b) not in members], key=lambda b: (b.lv, natural(b.name)))
  units = []                                            # (blocks, columns) placed in the band, in level order
  for g in sorted(others, key=lambda g: min(b.lv for b in g)):
    want = math.sqrt(len(g)) if oc == 'square' else len(g) / 2
    units.append((g, near([c for c in rect_cols(len(g)) if c >= want] or rect_cols(len(g)), want)))
  if singles:
    units.append((singles, sc))
  x, y, bx1, by1 = x0, y0, x0, y0
  for bs, cols in units:
    bb = _grid(bs, cols, x, y, gap)
    bx1, by1 = max(bx1, bb[2]), max(by1, bb[3])
    if band == 'row':
      x = bb[2] + 2 * gap
    else:
      y = bb[3] + 2 * gap
  top = (by1 + 2 * gap) if units else y0
  gw = _grid(big, gc, 0, 0, gap)[2]
  bw = bx1 - x0
  gx = x0 + max(0.0, (bw - gw) / 2)
  if gw > bw and units and al == 'centre':              # centre the band over a wider group
    for bs, _ in units:
      for b in bs:
        b.x += (gw - bw) / 2
  _grid(big, gc, gx, top, gap)


# ---- strategies: each sets x, y of the main blocks, origin (x0, y0), frame right edge x1 ----
def natural(name):
  """RG2 before RG10."""
  return [int(t) if t.isdigit() else t for t in re.split(r'(\d+)', name)]


def stages(main):
  lv = sorted({b.lv for b in main})
  return [sorted([b for b in main if b.lv == l], key=lambda b: natural(b.name)) for l in lv]


def s_columns(main, x0, y0, x1, gap):
  x, y, rowh = x0, y0, 0.0
  for col in stages(main):
    cw = max(b.w for b in col); ch = sum(b.h + gap for b in col) - gap
    if x + cw > x1 and x > x0:
      x, y, rowh = x0, y + rowh + 2 * gap, 0.0
    yy = y
    for b in col:
      b.x, b.y = x, yy; yy += b.h + gap
    x += cw + gap; rowh = max(rowh, ch)


def s_rows(main, x0, y0, x1, gap):
  y = y0
  for row in stages(main):
    x, rh = x0, 0.0
    for b in row:
      if x + b.w > x1 and x > x0:
        x, y = x0, y + rh + gap; rh = 0.0
      b.x, b.y = x, y; x += b.w + gap; rh = max(rh, b.h)
    y += rh + gap


def s_grid(main, x0, y0, x1, gap):
  order = sorted(main, key=lambda b: (b.lv, b.cell, natural(b.name)))
  area = sum((b.w + gap) * (b.h + gap) for b in order)
  width = min(x1 - x0, math.sqrt(area * 1.5))
  x, y, rh = x0, y0, 0.0
  for b in order:
    if x + b.w > x0 + width and x > x0:
      x, y = x0, y + rh + gap; rh = 0.0
    b.x, b.y = x, y; x += b.w + gap; rh = max(rh, b.h)


def s_arrays(main, x0, y0, x1, gap):
  """Columns per stage; inside a stage, the blocks of one cell as a near-square array (e.g. 16 -> 4 x 4),
  in natural name order, row by row."""
  x, y, rowh = x0, y0, 0.0
  for col in stages(main):
    groups = {}
    for b in col:
      groups.setdefault(b.cell, []).append(b)
    grids = []
    for g in groups.values():
      nc = max(1, math.ceil(math.sqrt(len(g))))
      while nc > 1 and nc * (max(b.w for b in g) + gap) > x1 - x0:
        nc -= 1
      grids.append((g, nc))
    cw = max(nc * (max(b.w for b in g) + gap) - gap for g, nc in grids)
    if x + cw > x1 and x > x0:
      x, y, rowh = x0, y + rowh + 2 * gap, 0.0
    yy = y
    for g, nc in grids:
      bw, bh = max(b.w for b in g), max(b.h for b in g)
      for n, b in enumerate(g):
        b.x, b.y = x + (n % nc) * (bw + gap), yy + (n // nc) * (bh + gap)
      yy += math.ceil(len(g) / nc) * (bh + gap)
    x += cw + gap; rowh = max(rowh, yy - y)


def index_of(name):
  """Trailing number of an instance name (CXRG3 -> 3, RG2 -> 2); names without one sort last."""
  m = re.search(r'(\d+)$', name)
  return (int(m[1]) if m else 10 ** 6, natural(name))


def s_chains(main, x0, y0, x1, gap):
  """The largest group of identical main blocks (e.g. four CMPLX_REG2) as rows in index order; each row holds
  the member and, to its left, the main blocks that drive it (e.g. CXCS2 -> RG2). Other blocks go below."""
  groups = {}
  for b in main:
    groups.setdefault(b.cell, []).append(b)
  big = max(groups.values(), key=len)
  if len(big) < 2:
    return s_columns(main, x0, y0, x1, gap)
  rows, used = [], set()
  for g in sorted(big, key=lambda b: index_of(b.name)):
    drv = [d for d in main if d not in big and id(d) not in used and d.outs & g.ins]
    drv = sorted(drv, key=lambda d: index_of(d.name))
    used |= {id(d) for d in drv}
    rows.append(drv + [g])
  ncol = max(len(r) for r in rows)
  colw = [0.0] * ncol
  for r in rows:                                  # right-align: the group member in the last column
    for k, b in enumerate(r):
      c = ncol - len(r) + k
      colw[c] = max(colw[c], b.w)
  y = y0
  for r in rows:
    for k, b in enumerate(r):
      c = ncol - len(r) + k
      b.x, b.y = x0 + sum(colw[:c]) + c * gap, y
    y += max(b.h for b in r) + gap
  rest = [b for b in main if b not in big and id(b) not in used]
  if rest:
    s_rows(rest, x0, y + gap, x1, gap)


def s_arrays_wide(main, x0, y0, x1, gap):
  """As s_arrays, but each same-cell group uses as many columns as fit in the frame width."""
  x, y = x0, y0
  for col in stages(main):
    groups = {}
    for b in col:
      groups.setdefault(b.cell, []).append(b)
    for g in groups.values():
      bw, bh = max(b.w for b in g), max(b.h for b in g)
      nc = max(1, min(len(g), int((x1 - x0 + gap) // (bw + gap))))
      for n, b in enumerate(g):
        b.x, b.y = x0 + (n % nc) * (bw + gap), y + (n // nc) * (bh + gap)
      y += math.ceil(len(g) / nc) * (bh + gap)
    y += gap


def place_periph(per, main, px0, py0, pw, x1, gap):
  """Peripheral blocks: first under the port column (x px0, from py0, width pw), then below everything."""
  y, ybot = py0, max([b.y + b.h for b in main] or [py0])
  x2 = px0
  for b in per:
    if b.w <= pw or not main:
      b.x, b.y = px0, y; y += b.h + gap
    else:
      b.x, b.y = x2, ybot + gap; x2 += b.w + gap


def anneal(blocks, main, frame, target, gap, region, seed=1, steps=3000):
  """region = (xmin, ymin): main blocks stay right of the port column and below the title."""
  rnd = random.Random(seed)
  xmin, ymin = region
  cur = cost(blocks, frame, target, gap); best = (cur, [(b.x, b.y) for b in blocks])
  T = 0.2
  for k in range(steps):
    a = rnd.choice(main)
    old = [(b.x, b.y) for b in blocks]
    if rnd.random() < 0.5 and len(main) > 1:
      b = rnd.choice(main)
      a.x, a.y, b.x, b.y = b.x, b.y, a.x, a.y            # swap two blocks
    elif rnd.random() < 0.5 and len(main) > 1:              # snap an edge to another block's edge
      b = rnd.choice([m for m in main if m is not a])
      if rnd.random() < 0.5: a.x = b.x
      else: a.y = b.y
    else:
      a.x = round((a.x + rnd.choice((-1, 1)) * rnd.choice((gap, 2 * gap, a.w / 2))) / 10) * 10
      a.y = round((a.y + rnd.choice((-1, 1)) * rnd.choice((gap, 2 * gap, a.h / 2))) / 10) * 10
    if any(m.x < xmin or m.y < ymin for m in main):
      for b, (x, y) in zip(blocks, old): b.x, b.y = x, y
      continue
    c = cost(blocks, frame, target, gap)
    if c < cur or rnd.random() < math.exp((cur - c) / T):
      cur = c
      if c < best[0]: best = (c, [(b.x, b.y) for b in blocks])
    else:
      for b, (x, y) in zip(blocks, old): b.x, b.y = x, y
    T *= 0.999
  for b, (x, y) in zip(blocks, best[1]): b.x, b.y = x, y


def place(blocks, frame, ports_box, target=1.5, gap=40, log=None, fixed=None):
  """frame = (x0, y0, x1): the title's left, the top of the drawing area, the title's right edge.
  ports_box = (x, y, w, h) of the port column. Returns {strategy: cost} and leaves the best placement set."""
  px, py, pw, ph = ports_box
  ports = ports_block(ports_box)
  main = [b for b in blocks if not b.periph]; per = [b for b in blocks if b.periph]
  allb = blocks + [ports]
  if not main: main, per = per, []
  mx0 = px + pw + 2 * gap
  results = {}
  for name, fn in (('a columns', s_columns), ('b rows', s_rows), ('c grid', s_grid), ('d arrays', s_arrays),
                   ('d2 wide arrays', s_arrays_wide), ('f chains', s_chains)):
    fn(main, mx0, frame[1], frame[2], gap)
    place_periph(per, main, px, py + ph + 2 * gap, pw, frame[2], gap)
    results[name] = (cost15(allb, frame, target, gap, fixed), [(b.x, b.y) for b in blocks])
  gbest = None                                          # the group strategy: the best of its variants
  for v in s_groups_variants(main):
    s_groups(main, mx0, frame[1], gap, v)
    place_periph(per, main, px, py + ph + 2 * gap, pw, frame[2], gap)
    c = cost15(allb, frame, target, gap, fixed)
    if gbest is None or c < gbest[0]:
      gbest = (c, [(b.x, b.y) for b in blocks], v)
  if gbest:
    results['g groups'] = gbest[:2]
  # annealing (cost of 2026-11-27) is no longer run: it was never used (irregular placements, 2026-11-27)
  best = min(results, key=lambda k: results[k][0])
  for b, (x, y) in zip(blocks, results[best][1]): b.x, b.y = x, y
  place.last = dict(strategy=best, variant=gbest[2] if gbest and best == 'g groups' else None,
                    score=score15(allb, frame, target, fixed))
  return {k: round(v[0], 3) for k, v in results.items()}, best
