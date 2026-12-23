"""Alternative placements of KM_COEFF_GEN6 (CarrySave docs/procedures/xschem_drawing.md item 15), with coordinate-based scores.
Usage: tools/sch_review/km_coeff_gen6_layouts.py ORIGINAL.sch OUTDIR      -> OUTDIR/altN/KM_COEFF_GEN6.sch, OUTDIR/scores.yaml"""
import re, sys, subprocess, itertools, yaml
from pathlib import Path
from PIL import ImageFont

FONT = ImageFont.truetype(subprocess.run(['fc-match', '-f', '%{file}', 'Sans'], capture_output=True, text=True,
                                         check=True).stdout, 100)
def text_w(t, ts):            # SimLib tools/dsp_schematic.py text_w(): TEXT_SCALE 0.083 at text size 0.2
    return FONT.getlength(t) * 0.083 * ts / 0.2

# symbol -> (pin x span, pin y span, name text above the origin?)
SIZE = {'DER_4X2': (80, 110, 0), 'KM_RG24': (140, 90, 0), 'CLA24': (140, 110, 0), 'KM_RG20': (140, 90, 0),
        'KM_DVDR4': (80, 90, 0), 'SE2DIFF_1X2': (60, 50, 15), 'BUF20_1X1': (60, 50, 15), 'BUF4_1X1': (60, 50, 15),
        'TI_LO': (60, 50, 15), 'TI_HI': (60, 50, 15)}
TITLE = (30, 30, 1210, 85)                     # title.sym at (190,70): x-160..x+1020, its texts y-40..y+15
GRID, GAP = 10, 20

src = open(sys.argv[1]).read().split('\n')
inst, order = {}, []
for l in src:
    m = re.match(r'C \{\S*/(\w+)\.sym\} (\S+) (\S+) .*name=(\S+)', l)
    if m and m.group(1) in SIZE:
        inst[m.group(4)] = dict(sym=m.group(1), x=float(m.group(2)), y=float(m.group(3)), lines=[])
        order.append(m.group(4))

def owner(x, y):
    for n, d in inst.items():
        w, h, _ = SIZE[d['sym']]
        if d['x'] - 15 <= x <= d['x'] + w + 15 and d['y'] <= y <= d['y'] + h:
            return n

fixed = []                                     # title, ports and their labels: unchanged
for l in src:
    m = re.match(r'N (\S+) (\S+) ', l)
    c = re.match(r'C \{(\S+)\} (\S+) (\S+) (.*)', l)
    o = None
    if m:
        o = owner(float(m.group(1)), float(m.group(2)))
    elif c:
        nm = re.search(r'name=(\S+)', c.group(4)).group(1)
        o = nm if nm in inst else (owner(float(c.group(2)), float(c.group(3))) if 'lab_pin' in c.group(1) else None)
    (inst[o]['lines'] if o else fixed).append(l)

# merge the four parallel CLK -> CLKB buffers into one array instance (item 15ii)
for n in ('BUF_25', 'BUF_26', 'BUF_27'):
    del inst[n]
inst['BUFFR_[0:3]'] = inst.pop('BUF_24')
inst['BUFFR_[0:3]']['lines'] = [l.replace('name=BUF_24 ', 'name=BUFFR_[0:3] ') for l in inst['BUFFR_[0:3]']['lines']]

def rects(n, x, y):
    """Element rectangles (x0, y0, x1, y1) of instance n placed at origin (x, y): block + each label text."""
    d = inst[n]; w, h, top = SIZE[d['sym']]; dx, dy = x - d['x'], y - d['y']
    out = [(x, y - top, x + w, y + h + 12)]
    for l in d['lines']:
        c = re.match(r'C \{\S*(lab_pin2?)\.sym\} (\S+) (\S+) 0 (\d) .*lab=(\S+)', l)
        if c:
            lx, ly, ts = float(c.group(2)) + dx, float(c.group(3)) + dy, 0.33 if c.group(1) == 'lab_pin' else 0.2
            tw = text_w(c.group(5), ts)
            out.append((lx + 7.5, ly - 10, lx + 7.5 + tw, ly + 6) if c.group(4) == '1' else
                       (lx - 7.5 - tw, ly - 10, lx - 7.5, ly + 6))
    return out

def foot(n):
    """Footprint of n relative to its origin: (left, top, right, bottom) offsets."""
    r = rects(n, 0, 0)
    return min(a[0] for a in r), min(a[1] for a in r), max(a[2] for a in r), max(a[3] for a in r)

snap = lambda v: GRID * round(v / GRID)
def grid(names, cols, x, y, pos):
    """Row-major grid of names; cell = largest footprint + GAP; top-left of the grid at (x, y). Returns bbox."""
    fs = [foot(n) for n in names]
    cw = max(f[2] - f[0] for f in fs) + GAP; ch = max(f[3] - f[1] for f in fs) + GAP
    for i, (n, f) in enumerate(zip(names, fs)):
        r, c = divmod(i, cols)
        pos[n] = (snap(x + c * cw - f[0]), snap(y + r * ch - f[1]))
    rows = (len(names) + cols - 1) // cols
    return x, y, x + cols * cw - GAP, y + rows * ch - GAP

def flow(rows, x, y, pos, align=None):
    """Rows of names, each row left to right at natural widths, rows stacked. Returns bbox."""
    yy, right = y, x
    for row in rows:
        fs = [foot(n) for n in row]; xx = x
        for n, f in zip(row, fs):
            pos[n] = (snap(xx - f[0]), snap(yy - f[1])); xx += f[2] - f[0] + GAP
        right = max(right, xx - GAP); yy += max(f[3] - f[1] for f in fs) + GAP
    return x, y, right, yy - GAP

def size(fn, *a):
    """bbox size of a placement without keeping it."""
    b = fn(*a, {}); return b[2] - b[0], b[3] - b[1]

G1 = ['TILO[23:0]'] + [f'RG{k}' for k in range(1, 16)]            # C[0..15]
RING = [f'D_{k}' for k in range(8)]
G3 = ['X4', 'X1', 'CLA1', 'RG0']                                   # UPD -> CF -> SUM -> RSUM
DRV = ['S2DIFF', 'BUFFR_[0:3]', 'BUF_S', 'TIHI_H', 'TILO_Z']      # clock drivers, buffers, tie cells
X0, Y0, PB = 340, 120, 310                                         # right of ports; top; below the ports

def L1(pos):
    """datapath row on top, ring 4x2 centred, C grid 4x4 below: flow top to bottom; drivers under the ports"""
    gw = size(grid, G1, 4, 0, 0)[0]; rw = size(grid, RING, 4, 0, 0)[0]
    b = flow([G3], X0, Y0, pos)
    a = grid(RING, 4, X0 + (gw - rw) / 2, b[3] + 2 * GAP, pos)
    grid(G1, 4, X0, a[3] + 2 * GAP, pos)
    flow([[n] for n in DRV], 60, PB, pos)
def L2(pos):
    """C grid 4x4 on top; ring 4x2 and datapath 2x2 side by side below it; drivers under the ports"""
    c = grid(G1, 4, X0, Y0, pos)
    a = grid(RING, 4, X0, c[3] + 2 * GAP, pos)
    flow([G3[:2], G3[2:]], a[2] + 2 * GAP, c[3] + 2 * GAP, pos)
    flow([[n] for n in DRV], 60, PB, pos)
def L3(pos):
    """drivers in a row along the top; datapath 2x2 under the ports, ring 4x2 beside it; C grid 4x4 centred below"""
    d = flow([DRV], X0, Y0, pos)
    b = flow([G3[:2], G3[2:]], 60, PB, pos)
    a = grid(RING, 4, b[2] + 2 * GAP, PB, pos)
    gw = size(grid, G1, 4, 0, 0)[0]
    grid(G1, 4, 60 + (a[2] - 60 - gw) / 2, max(a[3], b[3]) + 2 * GAP, pos)
def L4(pos):
    """datapath 2x2 and drivers 3+2 side by side on top; ring 4x2 centred below; C grid 4x4 centred at the bottom"""
    b = flow([G3[:2], G3[2:]], X0, Y0, pos)
    d = flow([DRV[:3], DRV[3:]], b[2] + 2 * GAP, Y0, pos)
    gw = size(grid, G1, 4, 0, 0)[0]; rw = size(grid, RING, 4, 0, 0)[0]
    a = grid(RING, 4, X0 + (gw - rw) / 2, max(b[3], d[3]) + 2 * GAP, pos)
    grid(G1, 4, X0, a[3] + 2 * GAP, pos)

def fixed_rects():
    out = [TITLE]
    for l in fixed:
        c = re.match(r'C \{\S*(lab_pin2?|ipin|opin)\.sym\} (\S+) (\S+) 0 (\d) .*lab=(\S+)', l)
        if c:
            x, y, tw = float(c.group(2)), float(c.group(3)), text_w(c.group(5), 0.33)
            right = (c.group(1).startswith('lab') and c.group(4) == '1')
            out.append((x + 7.5, y - 10, x + 7.5 + tw, y + 6) if right else (x - 25 - tw, y - 10, x + 5, y + 6))
    return out

hit = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
area = lambda r: (r[2] - r[0]) * (r[3] - r[1])

def score(pos):
    el = {n: rects(n, *pos[n]) for n in inst}
    fx = fixed_rects()
    allr = [r for v in el.values() for r in v] + fx
    bb = (min(r[0] for r in allr), min(r[1] for r in allr), max(r[2] for r in allr), max(r[3] for r in allr))
    W, H = bb[2] - bb[0], bb[3] - bb[1]; ratio = W / H
    coll = [(a, b) for a, b in itertools.combinations(el, 2) if any(hit(p, q) for p in el[a] for q in el[b])]
    coll += [(a, 'title/ports') for a in el if any(hit(p, q) for p in el[a] for q in fx)]
    dist = 0 if 1.5 <= ratio <= 1.86 else min(abs(ratio - 1.5), abs(ratio - 1.86))
    fp = sum(area((foot(n)[0], foot(n)[1], foot(n)[2], foot(n)[3])) for n in inst)
    g1 = [r for n in G1 for r in el[n]]
    gx = (min(r[0] for r in g1) + max(r[2] for r in g1)) / 2; gy = (min(r[1] for r in g1) + max(r[3] for r in g1)) / 2
    off = ((gx - (bb[0] + bb[2]) / 2) ** 2 + (gy - (bb[1] + bb[3]) / 2) ** 2) ** .5 / (0.5 * (W * W + H * H) ** .5)
    g1w = max(r[2] for r in g1) - min(r[0] for r in g1); g1h = max(r[3] for r in g1) - min(r[1] for r in g1)
    clip = lambda v: round(max(0.0, min(10.0, v)), 1)
    return dict(W=round(W), H=round(H), ratio=round(ratio, 2), collisions=coll,
                a_aspect=clip(10 - 20 * dist), c_collisions=clip(10 - 3 * len(coll)),
                d_compact=clip(10 * fp / (W * H) / 0.7), fill=round(fp / (W * H), 2), f_central=clip(10 * (1 - off)), g1_ratio=round(g1w / g1h, 2),
                G_middle_horiz=clip(10 * (1 - 2 * off) * (1 if g1w / g1h >= 1.2 else 0.3)))

def write(pos, path):
    out = []
    for l in fixed:
        out.append(l)
    for n, d in inst.items():
        dx, dy = pos[n][0] - d['x'], pos[n][1] - d['y']
        for l in d['lines']:
            m = re.match(r'N (\S+) (\S+) (\S+) (\S+) (.*)', l)
            c = re.match(r'C \{(\S+)\} (\S+) (\S+) (.*)', l)
            if m:
                x1, y1, x2, y2 = map(float, m.group(1, 2, 3, 4))
                l = f'N {x1+dx:g} {y1+dy:g} {x2+dx:g} {y2+dy:g} {m.group(5)}'
            elif c:
                l = f'C {{{c.group(1)}}} {float(c.group(2))+dx:g} {float(c.group(3))+dy:g} {c.group(4)}'
            out.append(l)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('\n'.join(out) + '\n')

res = {}
for k, L in enumerate([L1, L2, L3, L4], 1):
    pos = {}
    L(pos)
    assert set(pos) == set(inst), set(inst) ^ set(pos)
    write(pos, Path(sys.argv[2]) / f'alt{k}' / 'KM_COEFF_GEN6.sch')
    res[f'alt{k}'] = dict(doc=L.__doc__, **score(pos))
yaml.safe_dump(res, open(Path(sys.argv[2]) / 'scores.yaml', 'w'), sort_keys=False, width=120)
for k, v in res.items():
    print(k, {x: v[x] for x in ('W', 'H', 'ratio', 'fill', 'a_aspect', 'c_collisions', 'd_compact', 'f_central')},
          v['collisions'][:6])
