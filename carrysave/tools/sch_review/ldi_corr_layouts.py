"""Alternative placements of LDI_CORR (CarrySave docs/procedures/xschem_drawing.md item 15), scored by item 15.8.

Usage (CarrySave root): tools/sch_review/ldi_corr_layouts.py ORIGINAL.sch OUTDIR
  -> OUTDIR/altN.sch (only layouts breaking none of guidelines 1-4, 6) and OUTDIR/scores.yaml (all)
Groups (item 15.2): the datapath, the largest group (DP): the sum of sign(x_s)*x_e (ACC: XORE -> BUFX -> ANDA -> CPAA -> RA), the register that
holds it (HOLD: MXH -> RH -> BUFH) and the sum of |x_s| (SIZE: XORS -> BUFY -> ANDS -> CPAS -> RS -> BUFM). CTL makes "period 0" from CNT (input
side, 6a: at the top). The drivers (clock, INIT, signs, tie low) are under the ports. Shared code: tools/sch_review/layout_common.py.
"""
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from layout_common import Sch, GAP   # noqa: E402

S = Sch(sys.argv[1])
ACC = ['XORE[19:0]', 'BUFX[19:0]', 'ANDA[23:0]', 'CPAA', 'RA']
HOLD = ['MXH[23:0]', 'RH', 'BUFH[23:0]']
SIZE = ['XORS[18:0]', 'BUFY[18:0]', 'ANDS[23:0]', 'CPAS', 'RS', 'BUFM[11:0]']
DP = ACC + HOLD + SIZE
CTL = ['INVC[3:0]', 'AND_0', 'INVS', 'BUFS[1:0]', 'BUFL']
DRV = ['BUF_0', 'BUFIN[2:0]', 'BUFN[1:0]', 'BUFE', 'TILO_0']
assert set(DP + CTL + DRV) == set(S.inst), set(S.inst)


def L1(p, nc):
  """CTL in a row at the top; ACC and HOLD, then SIZE, in signal order below, each starting a new row, nc columns"""
  c = S.flow([CTL], S.X0, S.Y0, p)
  g = S.grid(ACC + HOLD, nc, S.X0, c[3] + 2 * GAP, p)
  S.grid(SIZE, nc, S.X0, g[3] + GAP, p)


def L2(p, nc):
  """CTL in a row at the top; ACC, SIZE and HOLD as rows of their own below, nc columns"""
  c = S.flow([CTL], S.X0, S.Y0, p)
  y = c[3] + 2 * GAP
  for part in (ACC, SIZE, HOLD):
    y = S.grid(part, nc, S.X0, y, p)[3] + GAP


def L3(p, nc):
  """CTL in a row at the top; the datapath as one grid of nc columns, all 14 blocks in signal order"""
  c = S.flow([CTL], S.X0, S.Y0, p)
  S.grid(DP, nc, S.X0, c[3] + 2 * GAP, p)


def L4(p, nc):
  """as the first arrangement, with rows at natural widths instead of common columns"""
  c = S.flow([CTL], S.X0, S.Y0, p)
  rows = lambda part: [part[i:i + nc] for i in range(0, len(part), nc)]
  S.flow(rows(ACC + HOLD) + rows(SIZE), S.X0, c[3] + 2 * GAP, p)


VARIANTS = [(L, nc) for L in (L1, L2, L3, L4) for nc in (3, 4, 5, 6)]

if __name__ == '__main__':
  res, outdir = {}, Path(sys.argv[2])
  outdir.mkdir(parents=True, exist_ok=True)
  for k, (L, nc) in enumerate(VARIANTS, 1):
    p = {}
    L(p, nc)
    S.flow([[n] for n in DRV], S.XL, S.PB, p)
    assert set(p) == set(S.inst)
    s = S.score(p, DP, CTL, DRV, [CTL])
    res[f'alt{k}'] = dict(doc=f'{L.__doc__.strip()} (nc = {nc})', **s)
    if not s['breaks']:
      S.write(p, outdir / f'alt{k}.sch')
  res['original'] = dict(doc='the generated layout (place.py)',
                         **S.score({n: (d['x'], d['y']) for n, d in S.inst.items()}, DP, CTL, DRV, [CTL]))
  yaml.safe_dump(res, open(outdir / 'scores.yaml', 'w'), sort_keys=False, width=120)
  for n, v in res.items():
    print(n, {x: v[x] for x in ('W', 'H', 'ratio', 'G', 'A', 'I', 'O', 'D', 'total')}, v['breaks'],
          'collisions', len(v['collisions']))
