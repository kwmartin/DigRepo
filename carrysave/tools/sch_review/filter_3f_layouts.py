"""Alternative placements of FILTER_3F (CarrySave docs/procedures/xschem_drawing.md item 15), scored by item 15.8.

Usage (CarrySave root): tools/sch_review/filter_3f_layouts.py ORIGINAL.sch OUTDIR
  -> OUTDIR/altN.sch (only layouts breaking none of guidelines 1-4, 6) and OUTDIR/scores.yaml (all)
Groups (item 15.2): the datapath (largest, 15 blocks: per register its carry-save rows then its CLA32, row-major in
register order R1, CF (R2), R4, R3); the multipliers MLTX, MLT1, MLT3, MLT4 (input side, above the datapath, 6a); the
coefficient chain LK -> GEN (input side, at the top); the registers R1_..R4_ (fed by the datapath: right of or below
it); the drivers BUF_0 (clock), TILO_0, TIHI_0 (ties) and the load-ratio buffers BUFS2, BUFC[26:0] (item 15.5: under
the ports). Shared code: tools/sch_review/layout_common.py.
"""
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from layout_common import Sch, GAP   # noqa: E402

S = Sch(sys.argv[1])
DP = ['ADD1A', 'ADD1B', 'ADD1C', 'CPA1', 'ADD2A', 'ADD2B', 'ADD2C', 'CPA2', 'ADD4A', 'ADD4B', 'ADD4C', 'CPA4',
      'ADD3A', 'ADD3B', 'CPA3']
ML = ['MLTX', 'MLT1', 'MLT3', 'MLT4']
CH = ['LK', 'GEN']
RG = ['R1_', 'R2_', 'R4_', 'R3_']
DRV = ['BUF_0', 'TILO_0', 'TIHI_0', 'BUFS2', 'BUFC[26:0]']
DRVR = [DRV[:1], DRV[1:3], DRV[3:4], DRV[4:]]
assert set(DP + ML + CH + RG + DRV) == set(S.inst), set(S.inst) ^ set(DP + ML + CH + RG + DRV)
W = lambda fn, *a: S.size(fn, *a)[0]


def L1(p, nc, rc, mc):
  """chain at the top left, multipliers as a grid of mc columns right of it, both centred over the datapath (nc
  columns); registers rc columns right of the datapath; drivers under the ports"""
  dw = W(S.grid, DP, nc, 0, 0); tw = W(S.flow, [CH], 0, 0) + 3 * GAP + W(S.grid, ML, mc, 0, 0)
  x = S.X0 + max(0, (dw - tw) / 2)
  c = S.flow([CH], x, S.Y0, p)
  m = S.grid(ML, mc, c[2] + 3 * GAP, S.Y0, p)
  d = S.grid(DP, nc, S.X0, max(c[3], m[3]) + 2 * GAP, p)
  S.grid(RG, rc, d[2] + 3 * GAP, d[1], p)
  S.flow(DRVR, S.XL, S.PB, p)


def L2(p, nc, rc, mc):
  """chain at the top left, multipliers as a grid of mc columns below it; datapath (nc columns) below; registers rc
  columns right of the datapath; drivers under the ports"""
  c = S.flow([CH], S.X0, S.Y0, p)
  m = S.grid(ML, mc, S.X0, c[3] + 2 * GAP, p)
  d = S.grid(DP, nc, S.X0, m[3] + 2 * GAP, p)
  S.grid(RG, rc, d[2] + 3 * GAP, d[1], p)
  S.flow(DRVR, S.XL, S.PB, p)


def L3(p, nc, rc, mc):
  """chain at the top left, multipliers (mc columns) right of it, registers (rc columns) right of those; datapath
  (nc columns) below; drivers under the ports"""
  c = S.flow([CH], S.X0, S.Y0, p)
  m = S.grid(ML, mc, c[2] + 3 * GAP, S.Y0, p)
  r = S.grid(RG, rc, m[2] + 3 * GAP, S.Y0, p)
  S.grid(DP, nc, S.X0, max(c[3], m[3], r[3]) + 2 * GAP, p)
  S.flow(DRVR, S.XL, S.PB, p)


def L4(p, nc, rc, mc):
  """drivers and chain in one row at the top; multipliers (mc columns) below them; datapath (nc columns) below;
  registers rc columns right of the datapath"""
  t = S.flow([DRV + CH], S.X0, S.Y0, p)
  m = S.grid(ML, mc, S.X0, t[3] + 2 * GAP, p)
  d = S.grid(DP, nc, S.X0, m[3] + 2 * GAP, p)
  S.grid(RG, rc, d[2] + 3 * GAP, d[1], p)


VARIANTS = [(L, nc, rc, mc) for L in (L1, L2, L3, L4) for nc in (2, 3, 4) for rc in (1, 2) for mc in (2, 4)]

if __name__ == '__main__':
  res, outdir = {}, Path(sys.argv[2])
  outdir.mkdir(parents=True, exist_ok=True)
  for k, (L, nc, rc, mc) in enumerate(VARIANTS, 1):
    p = {}
    L(p, nc, rc, mc)
    assert set(p) == set(S.inst)
    s = S.score(p, DP, CH + ML, DRV, [CH, ML, RG])
    res[f'alt{k}'] = dict(doc=f'{L.__doc__.strip()} (nc = {nc}, rc = {rc}, mc = {mc})', **s)
    if not s['breaks']:
      S.write(p, outdir / f'alt{k}.sch')
  res['original'] = dict(doc='the generated layout (place.py)',
                         **S.score({n: (d['x'], d['y']) for n, d in S.inst.items()}, DP, CH + ML, DRV, [CH, ML, RG]))
  yaml.safe_dump(res, open(outdir / 'scores.yaml', 'w'), sort_keys=False, width=120)
  for n, v in res.items():
    print(n, {x: v[x] for x in ('W', 'H', 'ratio', 'G', 'A', 'I', 'O', 'D', 'total')}, v['breaks'],
          'collisions', len(v['collisions']))
