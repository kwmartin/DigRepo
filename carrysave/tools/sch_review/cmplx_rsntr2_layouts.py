"""Alternative placements of CMPLX_RSNTR2 (CarrySave docs/procedures/xschem_drawing.md item 15), scored by item 15.8.

Usage (CarrySave root): tools/sch_review/cmplx_rsntr2_layouts.py ORIGINAL.sch OUTDIR
  -> OUTDIR/altN.sch (only layouts breaking none of guidelines 1-4, 6) and OUTDIR/scores.yaml (all)
Groups (item 15.2): the coefficient chains LR -> GENR and LQ -> GENQ (largest, 2x2), the core RSNTR_CORE
(CMPLX_REG3, fed by both tables), the clock driver BUF_0. Reference: the designer's km_lib/sch/CMPLX_RSNTR1.sch
(chains in two rows, core below, driver under the ports). Shared code: tools/sch_review/layout_common.py.
"""
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from layout_common import Sch, GAP   # noqa: E402

S = Sch(sys.argv[1])
CH = ['LR', 'GENR', 'LQ', 'GENQ']          # row-major 2x2: R chain on top, Q chain below
CORE, DRV = ['RSNTR_CORE'], ['BUF_0']
assert set(CH + CORE + DRV) == set(S.inst), set(S.inst)


def L1(p):
  """chains 2x2 (R over Q), core under the GEN column, driver under the ports (the designer's CMPLX_RSNTR1)"""
  a = S.grid(CH, 2, S.X0, S.Y0, p)
  S.flow([CORE], p['GENR'][0] + S.foot('GENR')[0], a[3] + 2 * GAP, p)
  S.flow([DRV], S.XL, S.PB, p)


def L2(p):
  """chains 2x2 on the left, core to their right, top-aligned (signal flow left to right); driver under the ports"""
  a = S.grid(CH, 2, S.X0, S.Y0, p)
  S.flow([CORE], a[2] + 2 * GAP, S.Y0, p)
  S.flow([DRV], S.XL, S.PB, p)


def L3(p):
  """chains 2x2, core centred under them; driver under the ports"""
  a = S.grid(CH, 2, S.X0, S.Y0, p)
  cw = S.size(S.flow, [CORE], 0, 0)[0]
  S.flow([CORE], S.X0 + (a[2] - S.X0 - cw) / 2, a[3] + 2 * GAP, p)
  S.flow([DRV], S.XL, S.PB, p)


def L4(p):
  """chains 2x2 with the core to their right; driver to the left of the chains' bottom row"""
  a = S.grid(CH, 2, S.X0, S.Y0, p)
  S.flow([CORE], a[2] + 2 * GAP, S.Y0, p)
  S.flow([DRV], S.XL, S.PB + 2 * GAP, p)


def L5(p):
  """driver at top left beside the chains, chains 2x2, core under the LR column"""
  d = S.flow([DRV], S.X0, S.Y0, p)
  a = S.grid(CH, 2, d[2] + 2 * GAP, S.Y0, p)
  S.flow([CORE], a[0], a[3] + 2 * GAP, p)


if __name__ == '__main__':
  res, outdir = {}, Path(sys.argv[2])
  for k, L in enumerate([L1, L2, L3, L4, L5], 1):
    p = {}
    L(p)
    assert set(p) == set(S.inst)
    s = S.score(p, CH, CH, DRV, [CORE])
    res[f'alt{k}'] = dict(doc=L.__doc__, **s)
    if not s['breaks']:
      S.write(p, outdir / f'alt{k}.sch')
  res['original'] = dict(doc='the generated layout (place.py)',
                         **S.score({n: (d['x'], d['y']) for n, d in S.inst.items()}, CH, CH, DRV, [CORE]))
  yaml.safe_dump(res, open(outdir / 'scores.yaml', 'w'), sort_keys=False, width=120)
  for n, v in res.items():
    print(n, {x: v[x] for x in ('W', 'H', 'ratio', 'G', 'A', 'I', 'O', 'D', 'total')}, v['breaks'],
          'collisions', len(v['collisions']))
