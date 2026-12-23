"""Alternative placements of KM_COEFF_MUX4 (CarrySave docs/procedures/xschem_drawing.md item 15), scored by item 15.8.

Usage (CarrySave root): tools/sch_review/km_coeff_mux4_layouts.py ORIGINAL.sch OUTDIR
  -> OUTDIR/altN.sch (only layouts breaking none of guidelines 1-4, 6) and OUTDIR/scores.yaml (all)
Why: the generated layout (SimLib tools/place.py, 2026-12-03) is a staircase 2,344 x 792 (aspect 2.96, breaks 1).
Groups (item 15.2): the six table muxes MX0..MX5 (largest, one kind; order = the SIG nibble they decode);
the select buffers BUF[7:0], BUFA[22:8], BUFB[22:8] (driver, 6b: top or left; input side, 6a). Since 2026-12-03 the
muxes of V2..V5 are split into L and H halves (load ratio of the selects).
Shared code: tools/sch_review/layout_common.py.
"""
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from layout_common import Sch, GAP   # noqa: E402

S = Sch(sys.argv[1])
MX = ['MX0[7:0]', 'MX1[11:0]', 'MX2L[7:0]', 'MX2H[7:0]', 'MX3L[9:0]', 'MX3H[9:0]', 'MX4L[11:0]', 'MX4H[11:0]',
      'MX5L[11:0]', 'MX5H[11:0]']
DRV = ['BUF[7:0]', 'BUFA[22:8]', 'BUFB[22:8]']
assert set(MX + DRV) == set(S.inst), set(S.inst)


def L1(p, nc):
  """muxes nc columns right of the ports, row-major in nibble order; select buffers under the ports"""
  S.grid(MX, nc, S.X0, S.Y0, p)
  S.flow([[d] for d in DRV], S.XL, S.PB, p)


def L2(p, nc):
  """select buffers in a row at the top; muxes nc columns below"""
  b = S.flow([DRV], S.X0, S.Y0, p)
  S.grid(MX, nc, S.X0, b[3] + 2 * GAP, p)


def L3(p, nc):
  """select buffers at the top left beside the first mux row: buffers, then muxes nc columns to their right"""
  b = S.flow([DRV], S.X0, S.Y0, p)
  S.grid(MX, nc, b[2] + 3 * GAP, S.Y0, p)


VARIANTS = [(L, nc) for L in (L1, L2, L3) for nc in (1, 2, 3)]

if __name__ == '__main__':
  res, outdir = {}, Path(sys.argv[2])
  outdir.mkdir(parents=True, exist_ok=True)
  for k, (L, nc) in enumerate(VARIANTS, 1):
    p = {}
    L(p, nc)
    assert set(p) == set(S.inst)
    s = S.score(p, MX, DRV, DRV, [])
    res[f'alt{k}'] = dict(doc=f'{L.__doc__.strip()} (nc = {nc})', **s)
    S.write(p, outdir / f'alt{k}.sch')
  res['original'] = dict(doc='the generated layout (place.py)',
                         **S.score({n: (d['x'], d['y']) for n, d in S.inst.items()}, MX, DRV, DRV, []))
  yaml.safe_dump(res, open(outdir / 'scores.yaml', 'w'), sort_keys=False, width=120)
  for n, v in res.items():
    print(n, {x: v[x] for x in ('W', 'H', 'ratio', 'G', 'A', 'I', 'O', 'D', 'total')}, v['breaks'],
          'collisions', len(v['collisions']))
