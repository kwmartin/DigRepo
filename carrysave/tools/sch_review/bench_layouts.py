"""Alternative placements of a structural test bench TST_<CELL> (CarrySave docs/procedures/xschem_drawing.md items 15, 16iii).

Usage (CarrySave root): tools/sch_review/bench_layouts.py BENCH.sch OUTDIR
  -> OUTDIR/altN.sch (only layouts breaking none of guidelines 1-4, 6) and OUTDIR/scores.yaml (all)

A bench is one DUT, recorders (OUT_BUS*), tie cells and the port column (item 11). Layout rule (item 16iii): DUT right
of the port column, recorders right of the DUT and top-aligned with it, tie cells under the port column. The
alternatives vary the recorders' grid (columns, row- or column-major order). Before placement, labels written bit by
bit (C[0][23],C[0][22],...,C[0][0]) are rejoined into ranges (C[0][23:0]); item 16i leaves two-dimensional names as
written, so the generator did not. Each alternative must netlist identically (checked by the caller).

Scores (item 15.8), each 0..10: G recorder group (the largest) landscape and centred horizontally; A drawing
width:height 1.5..1.86; I DUT left of the recorders and top-aligned (16iii), ties under the ports; O 10 (no other
groups); D compactness. Total = 5G + 3A + 2I + O + D (out of 120). Block sizes and parsing as
tools/sch_review/km_coeff_gen7_layouts.py.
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
TITLE_W = (-160, -40, 1020, 15)
GRID, GAP, BAND = 10, 20, 80          # BAND: label-to-label space ports -> DUT -> recorders (SimLib testbench: gap 80)
TOL = 0.12                            # guideline 1 approximate, as km_coeff_gen7_layouts.py (designer accepted, 2026-11-30)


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


def join2d(lab):
  """C[0][23],C[0][22],...,C[0][0] -> C[0][23:0] (consecutive bits of one 2-D name, descending or ascending)."""
  parts, out, i = lab.split(','), [], 0
  while i < len(parts):
    m = re.fullmatch(r'(.+\])\[(\d+)\]', parts[i])
    j = i
    if m:
      while j + 1 < len(parts):
        n = re.fullmatch(re.escape(m.group(1)) + r'\[(\d+)\]', parts[j + 1])
        step = int(parts[j].rsplit('[', 1)[1][:-1]) - int(n.group(1)) if n else 0
        if n and abs(step) == 1 and (j == i or step == first):
          first = step; j += 1
        else:
          break
    if j > i:
      lo = parts[j].rsplit('[', 1)[1][:-1]
      out.append(f'{m.group(1)}[{m.group(2)}:{lo}]')
    else:
      out.append(parts[i])
    i = j + 1
  return ','.join(out)


src = Path(sys.argv[1]).read_text().split('\n')
head, inst, fixed, cur, joined = [], {}, [], None, 0
for l in src:
  if 'lab=' in l:
    lab = re.search(r'lab=([^ }]+)', l).group(1); new = join2d(lab)
    if new != lab:
      l = l.replace('lab=' + lab, 'lab=' + new); joined += 1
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
  d = inst[n]; b = d['box']; dx, dy = x - d['x'], y - d['y']
  return [(x + b[0], y + b[1], x + b[2], y + b[3])] + label_rects(d['lines'], dx, dy)


def foot(n):
  r = rects(n, 0, 0)
  return min(a[0] for a in r), min(a[1] for a in r), max(a[2] for a in r), max(a[3] for a in r)


def fixed_rects():
  out = []
  for l in fixed:
    c = re.match(r'C \{\S*(title|ipin|opin)\.sym\} (\S+) (\S+) ', l)
    if c and c.group(1) == 'title':
      x, y = float(c.group(2)), float(c.group(3))
      out.append((x + TITLE_W[0], y + TITLE_W[1], x + TITLE_W[2], y + TITLE_W[3]))
    elif c:
      lab = re.search(r'lab=([^ }]+)', l).group(1); x, y = float(c.group(2)), float(c.group(3))
      out.append((x - 25 - text_w(lab, 0.33), y - 10, x + 10, y + 6))
  return out + label_rects(fixed, 0, 0)


snap = lambda v: GRID * round(v / GRID)
REC = sorted([n for n, d in inst.items() if 'OUT_BUS' in d['sym']], key=lambda n: int(re.findall(r'\d+', n)[-1]))
TIES = [n for n, d in inst.items() if re.search(r'TI_(LO|HI)', d['sym'])]
DUT = [n for n in inst if n not in REC + TIES]
FX = fixed_rects()
PORTS = [r for r in FX[1:]]
X0 = max(r[2] for r in PORTS) + BAND
Y0 = min(r[1] for r in PORTS) + 10
PB = max(r[3] for r in PORTS) + 2 * GAP
XL = min(r[0] for r in PORTS)


def place(cols, colmajor, pos):
  """DUT right of the ports (top-aligned), recorders in a grid of `cols` columns right of the DUT, ties under the ports."""
  x = X0
  for n in DUT:
    f = foot(n); pos[n] = (snap(x - f[0]), snap(Y0 - f[1])); x += f[2] - f[0] + BAND
  fs = [foot(n) for n in REC]
  up = lambda v: GRID * -(-v // GRID)                 # pitch rounded up to the grid: even spacing
  F0, F1 = min(f[0] for f in fs), min(f[1] for f in fs) # one origin per column / row: symbols aligned
  cw = up(max(f[2] for f in fs) - F0 + BAND); ch = up(max(f[3] for f in fs) - F1 + GAP)
  rows = (len(REC) + cols - 1) // cols
  for i, n in enumerate(REC):
    r, c = (i % rows, i // rows) if colmajor else divmod(i, cols)
    pos[n] = (snap(x - F0) + c * cw, snap(Y0 - F1) + r * ch)
  y = PB
  for n in TIES:
    f = foot(n); pos[n] = (snap(XL - f[0]), snap(y - f[1])); y += f[3] - f[1] + GAP


hit = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
area = lambda r: (r[2] - r[0]) * (r[3] - r[1])
clip = lambda v: round(max(0.0, min(10.0, v)), 1)
bbox = lambda rs: (min(r[0] for r in rs), min(r[1] for r in rs), max(r[2] for r in rs), max(r[3] for r in rs))


def score(pos):
  el = {n: rects(n, *pos[n]) for n in inst}
  bb = bbox([r for v in el.values() for r in v] + FX)
  W, H = bb[2] - bb[0], bb[3] - bb[1]; ratio = W / H
  coll = [(a, b) for a, b in itertools.combinations(el, 2) if any(hit(p, q) for p in el[a] for q in el[b])]
  coll += [(a, 'title/ports') for a in el if any(hit(p, q) for p in el[a] for q in FX)]
  g = bbox([r for n in REC for r in el[n]]); gr = (g[2] - g[0]) / (g[3] - g[1])
  G = clip(10 * (1 - 2 * abs((g[0] + g[2]) / 2 - (bb[0] + bb[2]) / 2) / W) * (1 if gr >= 1.2 else 0.3))
  dist = 0 if 1.5 <= ratio <= 1.86 else min(abs(ratio - 1.5), abs(ratio - 1.86))
  A = clip(10 - 20 * dist)
  dut = bbox([el[n][0] for n in DUT])
  I = clip(5 * (dut[2] <= g[0] and abs(dut[1] - g[1]) < 40) + 5 * all(el[n][0][0] < X0 for n in TIES))
  D = clip(10 * sum(area(foot(n)) for n in inst) / (W * H) / 0.7)
  s = dict(W=round(W), H=round(H), ratio=round(ratio, 2), G=G, A=A, I=I, O=10.0, D=D,
           total=round(5 * G + 3 * A + 2 * I + 10 + D, 1), rec_ratio=round(gr, 2), collisions=coll)
  s['breaks'] = [b for b, bad in (('1 aspect %.2f' % ratio, not 1.5 - TOL <= ratio <= 1.86 + TOL),
                                  ('16iii placement', I < 10)) if bad]
  # item 16iii governs benches over guideline 6 (designer 2026-11-30): centring and the recorder grid's own
  # shape are scored (G) but not breaks
  return s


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
  outdir, res, k = Path(sys.argv[2]), {}, 0
  print(f'labels rejoined: {joined}; DUT {DUT}; recorders {len(REC)}; ties {TIES}')
  for cols in range(1, len(REC) + 1):
    for cm in (False, True):
      if cols == 1 and cm:
        continue
      k += 1; pos = {}
      place(cols, cm, pos)
      s = score(pos)
      res[f'alt{k}'] = dict(doc=f'recorders {cols} columns, ' + ('column-major' if cm else 'row-major'), **s)
      if not s['breaks']:
        write(pos, outdir / f'alt{k}.sch')
  res['original'] = dict(doc='the generated layout', **score({n: (d['x'], d['y']) for n, d in inst.items()}))
  yaml.safe_dump(res, open(outdir / 'scores.yaml', 'w'), sort_keys=False, width=120)
  for n, v in res.items():
    if not v['breaks'] or n == 'original':
      print(n, v['doc'], {x: v[x] for x in ('W', 'H', 'ratio', 'G', 'A', 'I', 'D', 'total')}, 'collisions', len(v['collisions']))
