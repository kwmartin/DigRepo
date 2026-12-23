"""Alternative placements of LDI_RSNTR4 (CarrySave docs/procedures/xschem_drawing.md item 15), scored by item 15.8.

Usage (CarrySave root): tools/sch_review/ldi_rsntr3_layouts.py ORIGINAL.sch OUTDIR
  -> OUTDIR/altN.sch (only layouts breaking none of guidelines 1-4, 6) and OUTDIR/scores.yaml (all)
Groups (item 15.2): the resonator ring MLT1 -> ADD1 -> CPA1 -> R2 / MLT2 -> ADD2 -> CPA2 -> R1 (largest, 8 blocks,
row-major in signal order); the coefficient chain LK, LC -> GEN, GENC (input side, 6a: above the ring); the
quadrature outputs MLT3 -> CPA3, ADDZ -> R3, R4 (fed by the ring: beside or below it); the drivers BUF_0 (clock) and
TILO_0 (tie low) and the load-ratio buffers BUFW[22:0], BUFS (item 15.5: buffers in the driver group,
in three rows under the ports). Reference: the generated layout (SimLib tools/place.py). Shared code:
tools/sch_review/layout_common.py.
Copy of tools/sch_review/ldi_rsntr3_layouts.py; drivers BUFS (BUF6_1X1, WS[27]) and BUFW[22:0] (BUF4_1X1, WS[26:4]).
"""
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from layout_common import Sch, GAP   # noqa: E402

S = Sch(sys.argv[1])
DP = ['MLT1', 'ADD1', 'CPA1', 'R2', 'MLT2', 'ADD2', 'CPA2', 'R1']
CH = ['LK', 'LC', 'GEN', 'GENC']
QO = ['MLT3', 'CPA3', 'ADDZ', 'R3', 'R4']
DRV = ['BUF_0', 'TILO_0', 'BUFS', 'BUFW[22:0]']
DRVR = [DRV[:1], DRV[2:3], DRV[3:], DRV[1:2]]   # driver rows under the ports: BUF_0, BUFS, BUFW (wide labels), TILO_0 (beside BUF_0 its Z label met R2's)
assert set(DP + CH + QO + DRV) == set(S.inst), set(S.inst)
W = lambda fn, *a: S.size(fn, *a)[0]


def L1(p, nc, qc):
  """chain in a row at the top (centred over the ring), ring nc columns below, quadrature group qc columns under
  the ring; drivers under the ports"""
  rw = W(S.grid, DP, nc, 0, 0); cw = W(S.flow, [CH], 0, 0)
  c = S.flow([CH], S.X0 + max(0, (rw - cw) / 2), S.Y0, p)
  r = S.grid(DP, nc, S.X0, c[3] + 2 * GAP, p)
  S.grid(QO, qc, S.X0, r[3] + 2 * GAP, p)
  S.flow(DRVR, S.XL, S.PB, p)


def L2(p, nc, qc):
  """chain as a 2 x 2 grid at the top left, ring nc columns below it, quadrature group qc columns right of the
  ring (top-aligned with it); drivers under the ports"""
  c = S.grid(CH, 2, S.X0, S.Y0, p)
  r = S.grid(DP, nc, S.X0, c[3] + 2 * GAP, p)
  S.grid(QO, qc, r[2] + 3 * GAP, r[1], p)
  S.flow(DRVR, S.XL, S.PB, p)


def L3(p, nc, qc):
  """chain in a row at the top, ring nc columns below at the left, quadrature group qc columns right of the
  ring; drivers under the ports"""
  c = S.flow([CH], S.X0, S.Y0, p)
  r = S.grid(DP, nc, S.X0, c[3] + 2 * GAP, p)
  S.grid(QO, qc, r[2] + 3 * GAP, r[1], p)
  S.flow(DRVR, S.XL, S.PB, p)


def L4(p, nc, qc):
  """drivers and chain in one row at the top; ring nc columns below, quadrature group qc columns right of it"""
  c = S.flow([DRV + CH], S.X0, S.Y0, p)
  r = S.grid(DP, nc, S.X0, c[3] + 2 * GAP, p)
  S.grid(QO, qc, r[2] + 3 * GAP, r[1], p)


def L5(p, nc, qc):
  """chain as a 2 x 2 grid at the top left, quadrature group qc columns at the top right; ring nc columns below,
  centred under both; drivers under the ports"""
  c = S.grid(CH, 2, S.X0, S.Y0, p)
  q = S.grid(QO, qc, c[2] + 3 * GAP, S.Y0, p)
  rw = W(S.grid, DP, nc, 0, 0)
  S.grid(DP, nc, S.X0 + max(0, (q[2] - S.X0 - rw) / 2), max(c[3], q[3]) + 2 * GAP, p)
  S.flow(DRVR, S.XL, S.PB, p)


VARIANTS = [(L, nc, qc) for L in (L1, L2, L3, L4, L5) for nc in (2, 3) for qc in (2, 3, 5)]

if __name__ == '__main__':
  res, outdir = {}, Path(sys.argv[2])
  outdir.mkdir(parents=True, exist_ok=True)
  for k, (L, nc, qc) in enumerate(VARIANTS, 1):
    p = {}
    L(p, nc, qc)
    assert set(p) == set(S.inst)
    s = S.score(p, DP, CH, DRV, [CH, QO])
    res[f'alt{k}'] = dict(doc=f'{L.__doc__.strip()} (nc = {nc}, qc = {qc})', **s)
    if not s['breaks']:
      S.write(p, outdir / f'alt{k}.sch')
  res['original'] = dict(doc='the generated layout (place.py)',
                         **S.score({n: (d['x'], d['y']) for n, d in S.inst.items()}, DP, CH, DRV, [CH, QO]))
  yaml.safe_dump(res, open(outdir / 'scores.yaml', 'w'), sort_keys=False, width=120)
  for n, v in res.items():
    print(n, {x: v[x] for x in ('W', 'H', 'ratio', 'G', 'A', 'I', 'O', 'D', 'total')}, v['breaks'],
          'collisions', len(v['collisions']))
