"""Alternative placements of LDI_UPDT (CarrySave docs/procedures/xschem_drawing.md item 15), scored by item 15.8.

Usage (CarrySave root): tools/sch_review/ldi_updt_layouts.py ORIGINAL.sch OUTDIR
  -> OUTDIR/altN.sch (only layouts breaking none of guidelines 1-4, 6) and OUTDIR/scores.yaml (all)
Groups (item 15.2), each a band of rows in signal order: CTL, the control made from CNT (input side, 6a: at the top); PGR, the register P and the
divisor DV; MUL, the shared multiplier (largest group, in the middle); NGR, the register MUN; KGR, the register K with its limits. The drivers (clock,
INIT, ties) are under the ports. Shared code: tools/sch_review/layout_common.py.
"""
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from layout_common import Sch, GAP   # noqa: E402

S = Sch(sys.argv[1])
CTL = ['INVC[3:0]', 'AND_LP', 'BUFLP', 'AND_LK', 'BUFLK', 'AND_LM', 'BUFLM', 'AND_U4', 'RU', 'AND_F1', 'AND_F2', 'NOR_F', 'BUFNF', 'BUFC3[1:0]', 'BUFS[1:0]']
PGR = ['BUFP[11:0]', 'INVP[11:0]', 'CPAD', 'CPAL', 'BUFR', 'MXR[11:0]', 'MXP[11:0]', 'RP[11:0]', 'CPAV', 'BUFV', 'ORV[11:0]']
MUL = ['MXD_3', 'MXD_2', 'MXD_1', 'MXD_0', 'BUFD[3:0]', 'MXC[24:0]', 'BUFMC[24:0]', 'AR0[24:0]', 'AR1[24:0]', 'AR2[24:0]', 'AR3[24:0]', 'BUFG[3:0]',
       'CSA1', 'CSA2', 'ANDP[27:0]', 'BUFSG', 'CSA3', 'CPAM', 'RM', 'RMH[7:0]']
NGR = ['CSAN', 'CPAN', 'MXN[19:0]', 'RN']
KGR = ['BUFKB[23:0]', 'CPAK', 'INVKS', 'ORH1', 'ORH2', 'ORH4', 'ORH3', 'ORL1', 'ORL3', 'ORL2', 'AND_HI', 'BUFHI', 'AND_NL', 'BUFNL', 'INVLO', 'ORK[22:0]',
       'ANDK[22:0]', 'ORK19', 'MXK[23:0]', 'RK', 'BUFK[19:0]']
DRV = ['BUF_0', 'BUFKP[1:0]', 'BUFIN[5:0]', 'TILO_0', 'TIHI_0']
assert set(CTL + PGR + MUL + NGR + KGR + DRV) == set(S.inst), set(S.inst) ^ set(CTL + PGR + MUL + NGR + KGR + DRV)


def wrap(names, w):
  """The names as rows no wider than w."""
  rows, x = [[]], 0
  for n in names:
    f = S.foot(n)[2] - S.foot(n)[0]
    if rows[-1] and x + f > w: rows.append([]); x = 0
    rows[-1].append(n); x += f + GAP
  return rows


def bands(p, w, parts):
  y = S.Y0
  for part in parts: y = S.flow(wrap(part, w), S.X0, y, p)[3] + 2 * GAP


def L1(p, w):
  """bands from the top: CTL, P and DV, the multiplier, MUN, K"""
  bands(p, w, [CTL, PGR, MUL, NGR, KGR])


def L2(p, w):
  """bands from the top: CTL, P and DV with MUN after them, the multiplier, K"""
  bands(p, w, [CTL, PGR + NGR, MUL, KGR])


def L3(p, w):
  """bands from the top: CTL, P and DV, the multiplier with MUN after it, K"""
  bands(p, w, [CTL, PGR, MUL + NGR, KGR])


def L4(p, w):
  """bands from the top: CTL, K, the multiplier, P and DV with MUN after them"""
  bands(p, w, [CTL, KGR, MUL, PGR + NGR])


VARIANTS = [(L, w) for L in (L1, L2, L3, L4) for w in (1900, 2050, 2200, 2350)]

if __name__ == '__main__':
  res, outdir = {}, Path(sys.argv[2])
  outdir.mkdir(parents=True, exist_ok=True)
  for k, (L, w) in enumerate(VARIANTS, 1):
    p = {}
    L(p, w)
    S.flow([[n] for n in DRV], S.XL, S.PB, p)
    assert set(p) == set(S.inst)
    s = S.score(p, MUL, CTL, DRV, [CTL, PGR, NGR, KGR])
    res[f'alt{k}'] = dict(doc=f'{L.__doc__.strip()} (rows up to {w}g wide)', **s)
    if not s['breaks']:
      S.write(p, outdir / f'alt{k}.sch')
  res['original'] = dict(doc='the generated layout (place.py)',
                         **S.score({n: (d['x'], d['y']) for n, d in S.inst.items()}, MUL, CTL, DRV, [CTL, PGR, NGR, KGR]))
  yaml.safe_dump(res, open(outdir / 'scores.yaml', 'w'), sort_keys=False, width=120)
  for n, v in res.items():
    print(n, {x: v[x] for x in ('W', 'H', 'ratio', 'G', 'A', 'I', 'O', 'D', 'total')}, v['breaks'],
          'collisions', len(v['collisions']))
