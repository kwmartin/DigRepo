"""Alternative placements of LDI_ADAPT1 (CarrySave docs/procedures/xschem_drawing.md item 15), scored by item 15.8.

Usage (CarrySave root): tools/sch_review/ldi_adapt1_layouts.py ORIGINAL.sch OUTDIR
  -> OUTDIR/altN.sch (only layouts breaking none of guidelines 1-4, 6) and OUTDIR/scores.yaml (all)
Groups (item 15.2): the loop RSN (resonator) -> CORR (correlator) -> UPDT (new k) -> RSN, the largest group; the period counter CNTR with its
buffers BUFC[3:0]; the drivers (clock, INIT, tie low) under the ports. Shared code: tools/sch_review/layout_common.py.
"""
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from layout_common import Sch, GAP   # noqa: E402

S = Sch(sys.argv[1])
LOOP, CNT, DRV = ['RSN', 'CORR', 'UPDT'], ['CNTR', 'BUFC[3:0]'], ['BUF_0', 'BUF_I', 'TILO_0']
assert set(LOOP + CNT + DRV) == set(S.inst), set(S.inst)


def L1(p, g):
  """the counter and its buffers at the top; the loop in a row below: RSN, CORR, UPDT"""
  c = S.flow([CNT], S.X0, S.Y0, p)
  S.grid(LOOP, 3, S.X0, c[3] + g, p)


def L2(p, g):
  """the loop in a row at the top: RSN, CORR, UPDT; the counter and its buffers below"""
  r = S.grid(LOOP, 3, S.X0, S.Y0, p)
  S.flow([CNT], S.X0, r[3] + g, p)


def L3(p, g):
  """RSN and CORR at the top; the counter with its buffers and UPDT below"""
  r = S.flow([LOOP[:2]], S.X0, S.Y0, p)
  S.flow([CNT + LOOP[2:]], S.X0, r[3] + g, p)


def L4(p, g):
  """the counter, its buffers and CORR at the top; UPDT and RSN below"""
  r = S.flow([CNT + ['CORR']], S.X0, S.Y0, p)
  S.flow([['UPDT', 'RSN']], S.X0, r[3] + g, p)


VARIANTS = [(L, g) for L in (L1, L2, L3, L4) for g in (GAP, 3 * GAP)]

if __name__ == '__main__':
  res, outdir = {}, Path(sys.argv[2])
  outdir.mkdir(parents=True, exist_ok=True)
  for k, (L, g) in enumerate(VARIANTS, 1):
    p = {}
    L(p, g)
    S.flow([[n] for n in DRV], S.XL, S.PB, p)
    assert set(p) == set(S.inst)
    s = S.score(p, LOOP, ['CNTR'], DRV, [CNT])
    res[f'alt{k}'] = dict(doc=f'{L.__doc__.strip()} (rows {g}g apart)', **s)
    S.write(p, outdir / f'alt{k}.sch') if not s['breaks'] else None
  res['original'] = dict(doc='the generated layout (place.py)',
                         **S.score({n: (d['x'], d['y']) for n, d in S.inst.items()}, LOOP, ['CNTR'], DRV, [CNT]))
  yaml.safe_dump(res, open(outdir / 'scores.yaml', 'w'), sort_keys=False, width=120)
  for n, v in res.items():
    print(n, {x: v[x] for x in ('W', 'H', 'ratio', 'G', 'A', 'I', 'O', 'D', 'total')}, v['breaks'],
          'collisions', len(v['collisions']))
