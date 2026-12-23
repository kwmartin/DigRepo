"""Alternative placements of CSA28_A2S1E (CarrySave docs/procedures/xschem_drawing.md item 15), scored by item 15.8.

Usage (CarrySave root): tools/sch_review/csa28_a2s1e_layouts.py ORIGINAL.sch OUTDIR
  -> OUTDIR/altN.sch (only layouts breaking none of guidelines 1-4, 6) and OUTDIR/scores.yaml (all)
Why: the generated layout (SimLib tools/place.py, 2026-12-03) put the buffers BFR[27:0] and BUF_1 at the bottom
(breaks 6a/6b). Groups (item 15.2): the adder row MAJ, XOR (largest, horizontal: side by side); the C-input chain
ND[27:0] -> BFR[27:0] (input side, 6a: above the adders); drivers BUFE (ENBL), TIHI_0 (CRY[0] = 1), BUF_1 (sign copy)
(item 15.5: under the ports, or in the top row). Shared code: tools/sch_review/layout_common.py.
"""
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from layout_common import Sch, GAP   # noqa: E402

S = Sch(sys.argv[1])
AD = ['MAJ[27:0]', 'XOR[27:0]']
CH = ['ND[27:0]', 'BFR[27:0]']
DRV = ['BUFE', 'TIHI_0', 'BUF_1']
assert set(AD + CH + DRV) == set(S.inst), set(S.inst)
W = lambda fn, *a: S.size(fn, *a)[0]


def L1(p, drows):
  """chain in a row at the top, centred over the adders side by side; drivers under the ports"""
  aw = W(S.grid, AD, 2, 0, 0); cw = W(S.flow, [CH], 0, 0)
  c = S.flow([CH], S.X0 + max(0, (aw - cw) / 2), S.Y0, p)
  S.grid(AD, 2, S.X0, c[3] + 2 * GAP, p)
  S.flow(drows, S.XL, S.PB, p)


def L2(p, drows):
  """chain in a row at the top left, adders side by side below; drivers under the ports"""
  c = S.flow([CH], S.X0, S.Y0, p)
  S.grid(AD, 2, S.X0, c[3] + 2 * GAP, p)
  S.flow(drows, S.XL, S.PB, p)


def L3(p, drows):
  """drivers and chain in one row at the top; adders side by side below"""
  c = S.flow([DRV + CH], S.X0, S.Y0, p)
  S.grid(AD, 2, S.X0, c[3] + 2 * GAP, p)


def L4(p, drows):
  """chain as a column (ND above BFR) at the top left, adders side by side below; drivers under the ports"""
  c = S.grid(CH, 1, S.X0, S.Y0, p)
  S.grid(AD, 2, S.X0, c[3] + 2 * GAP, p)
  S.flow(drows, S.XL, S.PB, p)


DROWS = {'1 row': [DRV], '2 rows': [DRV[:2], DRV[2:]], '3 rows': [[d] for d in DRV]}
VARIANTS = [(L, k) for L in (L1, L2) for k in DROWS] + [(L3, '1 row')] + [(L4, k) for k in DROWS]

if __name__ == '__main__':
  res, outdir = {}, Path(sys.argv[2])
  outdir.mkdir(parents=True, exist_ok=True)
  for k, (L, dk) in enumerate(VARIANTS, 1):
    p = {}
    L(p, DROWS[dk])
    assert set(p) == set(S.inst)
    s = S.score(p, AD, CH, DRV, [CH])
    res[f'alt{k}'] = dict(doc=f'{L.__doc__.strip()} (drivers: {dk})', **s)
    if not s['breaks']:
      S.write(p, outdir / f'alt{k}.sch')
  res['original'] = dict(doc='the generated layout (place.py)',
                         **S.score({n: (d['x'], d['y']) for n, d in S.inst.items()}, AD, CH, DRV, [CH]))
  yaml.safe_dump(res, open(outdir / 'scores.yaml', 'w'), sort_keys=False, width=120)
  for n, v in res.items():
    print(n, {x: v[x] for x in ('W', 'H', 'ratio', 'G', 'A', 'I', 'O', 'D', 'total')}, v['breaks'],
          'collisions', len(v['collisions']))
