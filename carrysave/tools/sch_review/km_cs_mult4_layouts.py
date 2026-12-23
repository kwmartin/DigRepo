"""Alternative placements of KM_CS_MULT4 (CarrySave docs/procedures/xschem_drawing.md item 15), scored by item 15.8.

Usage (CarrySave root): tools/sch_review/km_cs_mult4_layouts.py ORIGINAL.sch OUTDIR
  -> OUTDIR/altN.sch and OUTDIR/scores.yaml
Why: the generated layout (SimLib tools/place.py, 2026-12-03, score 106.4) put COEFFMUX in the carry-save grid's
top row; item 15.10x (KM_CS_MULT3, designer's hand fix): the carry-save rows are the group, a landscape grid in
signal order, the input-side COEFFMUX centred above them. Groups: rows CSA0..CSA4 (largest; tree order: level 1
CSA0, CSA1, level 2 CSA2, level 3 CSA3, level 4 CSA4); COEFFMUX (input side, 6a); TILO_0 (tie) and the 7 sign
buffers BUFS* (load ratio, 2026-12-03; drivers, 6b: top or left).
Shared code: tools/sch_review/layout_common.py.
"""
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from layout_common import Sch, GAP   # noqa: E402

S = Sch(sys.argv[1])
CS = ['CSA0', 'CSA1', 'CSA2', 'CSA3', 'CSA4']
MUX = ['COEFFMUX']
SB = ['BUFS0A', 'BUFS0B', 'BUFS1A', 'BUFS1B', 'BUFS2', 'BUFS3', 'BUFS4']
DRV = ['TILO_0'] + SB
assert set(CS + MUX + DRV) == set(S.inst), set(S.inst)
W = lambda fn, *a: S.size(fn, *a)[0]


def L1(p, nc):
  """COEFFMUX centred above the rows (nc columns, signal order); TILO_0 and the sign buffers under the ports
  (buffers as a column)"""
  gw = W(S.grid, CS, nc, 0, 0); mw = W(S.flow, [MUX], 0, 0)
  m = S.flow([MUX], S.X0 + max(0, (gw - mw) / 2), S.Y0, p)
  S.grid(CS, nc, S.X0, m[3] + 2 * GAP, p)
  S.flow([[d] for d in DRV], S.XL, S.PB, p)


def L2(p, nc):
  """COEFFMUX centred above the rows (nc columns); the sign buffers as a 2-column grid under the ports, TILO_0 above them"""
  gw = W(S.grid, CS, nc, 0, 0); mw = W(S.flow, [MUX], 0, 0)
  m = S.flow([MUX], S.X0 + max(0, (gw - mw) / 2), S.Y0, p)
  S.grid(CS, nc, S.X0, m[3] + 2 * GAP, p)
  t = S.flow([['TILO_0']], S.XL, S.PB, p)
  S.grid(SB, 2, S.XL, t[3] + GAP, p)


def L3(p, nc):
  """COEFFMUX with the sign buffers (a 2-column grid) to its left at the top, rows (nc columns) below; TILO_0 under the ports"""
  b = S.grid(SB, 2, S.X0, S.Y0, p)
  m = S.flow([MUX], b[2] + 3 * GAP, S.Y0, p)
  S.grid(CS, nc, S.X0, max(b[3], m[3]) + 2 * GAP, p)
  S.flow([['TILO_0']], S.XL, S.PB, p)


VARIANTS = [(L, nc) for L in (L1, L2, L3) for nc in (2, 3)]

if __name__ == '__main__':
  res, outdir = {}, Path(sys.argv[2])
  outdir.mkdir(parents=True, exist_ok=True)
  for k, (L, nc) in enumerate(VARIANTS, 1):
    p = {}
    L(p, nc)
    assert set(p) == set(S.inst)
    s = S.score(p, CS, MUX, DRV, [])
    res[f'alt{k}'] = dict(doc=f'{L.__doc__.strip()} (nc = {nc})', **s)
    S.write(p, outdir / f'alt{k}.sch')
  res['original'] = dict(doc='the generated layout (place.py)',
                         **S.score({n: (d['x'], d['y']) for n, d in S.inst.items()}, CS, MUX, DRV, []))
  yaml.safe_dump(res, open(outdir / 'scores.yaml', 'w'), sort_keys=False, width=120)
  for n, v in res.items():
    print(n, {x: v[x] for x in ('W', 'H', 'ratio', 'G', 'A', 'I', 'O', 'D', 'total')}, v['breaks'],
          'collisions', len(v['collisions']))
