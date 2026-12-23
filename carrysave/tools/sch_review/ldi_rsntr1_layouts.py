"""Alternative placements of LDI_RSNTR1 (CarrySave docs/procedures/xschem_drawing.md item 15), scored by item 15.8.

Usage (CarrySave root): tools/sch_review/ldi_rsntr1_layouts.py ORIGINAL.sch OUTDIR
  -> OUTDIR/altN.sch (only layouts breaking none of guidelines 1-4, 6) and OUTDIR/scores.yaml (all)
Groups (item 15.2): the resonator datapath ring MLT1 -> ADD1 -> CPA1 -> R2 / MLT2 -> ADD2 -> CPA2 -> R1 (largest,
8 blocks, laid out 3 columns in signal order); the coefficient chain LK -> GEN
(input side, 6a: above the ring); the drivers BUF_0 (clock) and TILO_0 (tie low). Reference: the generated layout
(SimLib tools/place.py). Shared code: tools/sch_review/layout_common.py.
"""
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from layout_common import Sch, GAP   # noqa: E402

S = Sch(sys.argv[1])
DP = ['MLT1', 'ADD1', 'CPA1', 'R2', 'MLT2', 'ADD2', 'CPA2', 'R1']   # row-major, NC columns
CH = ['LK', 'GEN']
DRV = ['BUF_0', 'TILO_0']
NC = 2   # ring columns: 4 x 2 gave aspect 3.7-5.8, 3 x 3 gave 2.4 (too wide: the pitch is the widest block); 2 x 4
assert set(DP + CH + DRV) == set(S.inst), set(S.inst)


def L1(p):
  """chain in a row at the top, ring 2 x 4 below it, chain centred over the ring; drivers under the ports"""
  rw = S.size(S.grid, DP, NC, 0, 0)[0]; cw = S.size(S.flow, [CH], 0, 0)[0]
  c = S.flow([CH], S.X0 + max(0, (rw - cw) / 2), S.Y0, p)
  S.grid(DP, NC, S.X0, c[3] + 2 * GAP, p)
  S.flow([DRV], S.XL, S.PB, p)


def L2(p):
  """chain in a row at the top left, ring 2 x 4 below, left-aligned; drivers under the ports"""
  c = S.flow([CH], S.X0, S.Y0, p)
  S.grid(DP, NC, S.X0, c[3] + 2 * GAP, p)
  S.flow([DRV], S.XL, S.PB, p)


def L3(p):
  """drivers and chain in one row at the top (drivers first, at the left); ring 2 x 4 below"""
  c = S.flow([DRV + CH], S.X0, S.Y0, p)
  S.grid(DP, NC, S.X0, c[3] + 2 * GAP, p)


def L4(p):
  """chain stacked at the left (LK over GEN), ring 2 x 4 to its right, top-aligned; drivers under the ports"""
  c = S.flow([[n] for n in CH], S.X0, S.Y0, p)
  S.grid(DP, NC, c[2] + 2 * GAP, S.Y0, p)
  S.flow([DRV], S.XL, S.PB, p)


def L5(p):
  """chain in a row at the top right (above the ring's output end), ring 2 x 4 below; drivers under the ports"""
  rw = S.size(S.grid, DP, NC, 0, 0)[0]; cw = S.size(S.flow, [CH], 0, 0)[0]
  c = S.flow([CH], S.X0 + max(0, rw - cw), S.Y0, p)
  S.grid(DP, NC, S.X0, c[3] + 2 * GAP, p)
  S.flow([DRV], S.XL, S.PB, p)


def L6(p):
  """drivers and chain in one row at the top, ring 2 x 4 centred under that row"""
  c = S.flow([DRV + CH], S.X0, S.Y0, p)
  rw = S.size(S.grid, DP, NC, 0, 0)[0]
  S.grid(DP, NC, S.X0 + max(0, (c[2] - S.X0 - rw) / 2), c[3] + 2 * GAP, p)


def L7(p):
  """drivers stacked at the top left, chain in a row to their right, ring 2 x 4 under the chain"""
  d = S.flow([[n] for n in DRV], S.X0, S.Y0, p)
  c = S.flow([CH], d[2] + 2 * GAP, S.Y0, p)
  S.grid(DP, NC, c[0], max(c[3], d[3]) + 2 * GAP, p)


if __name__ == '__main__':
  res, outdir = {}, Path(sys.argv[2])
  for k, L in enumerate([L1, L2, L3, L4, L5, L6, L7], 1):
    p = {}
    L(p)
    assert set(p) == set(S.inst)
    s = S.score(p, DP, CH, DRV, [CH])
    res[f'alt{k}'] = dict(doc=L.__doc__, **s)
    if not s['breaks']:
      S.write(p, outdir / f'alt{k}.sch')
  res['original'] = dict(doc='the generated layout (place.py)',
                         **S.score({n: (d['x'], d['y']) for n, d in S.inst.items()}, DP, CH, DRV, [CH]))
  yaml.safe_dump(res, open(outdir / 'scores.yaml', 'w'), sort_keys=False, width=120)
  for n, v in res.items():
    print(n, {x: v[x] for x in ('W', 'H', 'ratio', 'G', 'A', 'I', 'O', 'D', 'total')}, v['breaks'],
          'collisions', len(v['collisions']))
