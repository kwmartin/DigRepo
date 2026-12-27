"""Alternative placements of LDI_RSNTR6 (CarrySave docs/procedures/xschem_drawing.md item 15), scored by item 15.8.

Usage (CarrySave root): tools/sch_review/ldi_rsntr6_layouts.py ORIGINAL.sch OUTDIR
  -> OUTDIR/altN.sch (only layouts breaking none of guidelines 1-4, 6) and OUTDIR/scores.yaml (all)
Groups (item 15.2): the resonator loop MLT1 -> ADD1 -> CPA1 -> R2 -> MLT2 -> ADD2 -> ADDU -> CPA2 -> R1 (LOOP) and the error path
ADDF -> CPAF -> ADDE -> CPAE (ERR); together they are the largest group (DP), row-major in signal order. The coefficient table GEN is
on the input side (6a: at the top); the output registers RFB, RE, RS (OUT) are fed by the largest group; the drivers (clock, INIT,
WS and CF buffers, tie cells) are under the ports. Reference: the generated layout. Shared code: tools/sch_review/layout_common.py.
"""
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from layout_common import Sch, GAP   # noqa: E402

S = Sch(sys.argv[1])
LOOP = ['MLT1', 'ADD1', 'CPA1', 'R2', 'MLT2', 'ADD2', 'ADDU', 'CPA2', 'R1']
ERR = ['ADDF', 'CPAF', 'ADDE', 'CPAE']
OUT = ['RFB', 'RE', 'RS']
DP = LOOP + ERR
DRV = ['BUF_0', 'BUFIN[4:0]', 'BUFW[22:0]', 'BUFS', 'BUFCF[26:0]', 'TILO_0', 'TIHI_0']
DRVR = [[n] for n in DRV]                              # one driver per row, under the ports
assert set(DP + OUT + DRV + ['GEN']) == set(S.inst), set(S.inst)


def L1(p, nc):
  """one grid in signal order, nc columns: GEN, the loop, the error path, the output registers"""
  S.grid(['GEN'] + DP + OUT, nc, S.X0, S.Y0, p)


def L2(p, nc):
  """GEN and the output registers in the top row, the loop and the error path nc columns below"""
  c = S.flow([['GEN'] + OUT], S.X0, S.Y0, p)
  S.grid(DP, nc, S.X0, c[3] + 2 * GAP, p)


def L3(p, nc):
  """rows by function in one grid of nc columns: GEN with the first half of the loop (new O1_), the second half (new O0_), the
  error path, the output registers"""
  g = S.grid(['GEN'] + LOOP[:4], nc, S.X0, S.Y0, p)
  g = S.grid(LOOP[4:], nc, S.X0, g[3] + GAP, p)
  g = S.grid(ERR, nc, S.X0, g[3] + GAP, p)
  S.grid(OUT, nc, S.X0, g[3] + GAP, p)


def L4(p, nc):
  """one grid of nc columns; the error path before the second half of the loop, which uses its result: GEN, MLT1, ADD1, CPA1, R2, MLT2,
  ADDF, CPAF, ADDE, CPAE, ADD2, ADDU, CPA2, R1, then the output registers"""
  S.grid(['GEN'] + LOOP[:5] + ERR + LOOP[5:] + OUT, nc, S.X0, S.Y0, p)


VARIANTS = [(L, nc) for L in (L1, L2, L3, L4) for nc in (3, 4, 5)]

if __name__ == '__main__':
  res, outdir = {}, Path(sys.argv[2])
  outdir.mkdir(parents=True, exist_ok=True)
  for k, (L, nc) in enumerate(VARIANTS, 1):
    p = {}
    L(p, nc)
    S.flow(DRVR, S.XL, S.PB, p)
    assert set(p) == set(S.inst)
    s = S.score(p, DP, ['GEN'], DRV, [OUT])
    res[f'alt{k}'] = dict(doc=f'{L.__doc__.strip()} (nc = {nc})', **s)
    if not s['breaks']:
      S.write(p, outdir / f'alt{k}.sch')
  res['original'] = dict(doc='the generated layout (place.py)',
                         **S.score({n: (d['x'], d['y']) for n, d in S.inst.items()}, DP, ['GEN'], DRV, [OUT]))
  yaml.safe_dump(res, open(outdir / 'scores.yaml', 'w'), sort_keys=False, width=120)
  for n, v in res.items():
    print(n, {x: v[x] for x in ('W', 'H', 'ratio', 'G', 'A', 'I', 'O', 'D', 'total')}, v['breaks'],
          'collisions', len(v['collisions']))
