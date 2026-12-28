"""Alternative placements of LDI_ADAPT2 and its cells LDI_RSNTR7, LDI_ERR2, LDI_CTL2 (CarrySave docs/procedures/xschem_drawing.md item 15),
scored by item 15.8.

Usage (CarrySave root): tools/sch_review/ldi_adapt2_layouts.py CELL ORIGINAL.sch OUTDIR
  -> OUTDIR/altN.sch (only layouts breaking none of guidelines 1-4, 6) and OUTDIR/scores.yaml (all)
Per cell: the groups (item 15.2), which of them together are the largest group, the input-side blocks and the drivers under the ports.
Shared code: tools/sch_review/layout_common.py.
"""
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from layout_common import Sch, GAP   # noqa: E402

LOOP = ['MLT1', 'ADD1', 'CPA1', 'R2', 'MLT2', 'ADD2', 'ADDU', 'CPA2', 'R1']
CELLS = {
    'LDI_RSNTR7': dict(groups=dict(GEN=['GEN'], LOOP=LOOP, OUT=['ADDF', 'CPAF', 'RFB', 'RS']), largest=['LOOP'], inputs=['GEN'],
                       orders=[['GEN', 'LOOP', 'OUT'], ['GEN', 'OUT', 'LOOP']], grids=[3, 4, 5], bands=[],
                       drivers=['BUF_0', 'BUFIN[3:0]', 'BUFW[22:0]', 'BUFS', 'BUFCF[26:0]', 'TILO_0', 'TIHI_0']),
    'LDI_ERR2': dict(groups=dict(ADD=['ADDA', 'ADDB', 'ADDC', 'CPAE']), largest=['ADD'], inputs=['ADDA'], orders=[['ADD']], grids=[2, 3, 4], bands=[], small=True,
                     drivers=['BUFE[26:0]', 'BUFS', 'TILO_0']),
    # COUNT: which period, how many updates; MOVE: does K1 still move; CLOSE: |K1 - K2| < 2^16, and the 16 updates in 128 when that does not count; GO: the decision
    'LDI_CTL2': dict(groups=dict(COUNT=['INVC', 'AND_EN', 'BUFEN', 'INC', 'RCNT[7:0]', 'OR_D', 'RDONE'],
                                 MOVE=['AND_W', 'BUFWE', 'MXR[19:0]', 'RKR', 'CPAR', 'BUFRS', 'XORR[19:0]', 'INVM[11:0]', 'CPAM', 'MXM', 'RMOV'],
                                 CLOSE=['INVK[19:0]', 'CPAC', 'XORC[3:0]', 'OR_C0', 'OR_C1', 'NOR_C', 'AND_T'],
                                 GO=['INVT', 'AND_H', 'INVH', 'INVR', 'OR_W', 'AND_G', 'MXG', 'RGO']),
                     largest=['MOVE'], inputs=['INVC', 'AND_EN', 'BUFEN', 'INC'], orders=[['COUNT', 'MOVE', 'CLOSE', 'GO'], ['COUNT', 'CLOSE', 'MOVE', 'GO']],
                     grids=[], bands=range(1100, 2300, 100), drivers=['BUF_0[1:0]', 'BUFIN[2:0]', 'TILO_0', 'TIHI_0']),
    # the counter and the control; the loop of each resonator; the shared error
    'LDI_ADAPT2': dict(groups=dict(CNT=['CNTR', 'BUFC[2:0]', 'BUFC3', 'CTL', 'ANDM[2:0]', 'BUFM[2:0]'], ONE=['RSN1', 'CORR1', 'UPDT1'], TWO=['RSN2', 'CORR2', 'UPDT2'],
                                   ERR=['ERR', 'RE']), largest=['ONE', 'TWO'], inputs=['CNTR'],
                       orders=[['CNT', 'ONE', 'TWO', 'ERR'], ['CNT', 'ERR', 'ONE', 'TWO'], ['CNT+ERR', 'ONE', 'TWO'], ['ERR+CNT', 'ONE', 'TWO']],
                       grids=[], bands=[1400, 1800, 2400], drivers=['BUF_0[2:0]', 'BUF_I[2:0]', 'TILO_0']),
}


def wrap(names, w):
  """The names as rows no wider than w."""
  rows, x = [[]], 0
  for n in names:
    f = S.foot(n)[2] - S.foot(n)[0]
    if rows[-1] and x + f > w: rows.append([]); x = 0
    rows[-1].append(n); x += f + GAP
  return rows


def bands(p, order, w):
  """one band per group, from the top; rows no wider than w"""
  y = S.Y0
  for part in order: y = S.flow(wrap(sum((C['groups'][g] for g in part.split('+')), []), w), S.X0, y, p)[3] + 2 * GAP


def grid(p, order, nc):
  """one grid in signal order with nc columns"""
  S.grid(sum((C['groups'][g] for g in order), []), nc, S.X0, S.Y0, p)


if __name__ == '__main__':
  cell, C, S, outdir = sys.argv[1], CELLS[sys.argv[1]], Sch(sys.argv[2]), Path(sys.argv[3])
  G, DRV = C['groups'], C['drivers']
  assert set(sum(G.values(), DRV)) == set(S.inst), set(S.inst) ^ set(sum(G.values(), DRV))
  big, others = sum((G[g] for g in C['largest']), []), [v for g, v in G.items() if g not in C['largest']]
  res = {}
  outdir.mkdir(parents=True, exist_ok=True)
  for k, (L, order, x) in enumerate([(f, o, x) for f, xs in ((grid, C['grids']), (bands, C['bands'])) for o in C['orders'] for x in xs], 1):
    p = {}
    L(p, order, x)
    S.flow([[n] for n in DRV], S.XL, S.PB, p)
    s = S.score(p, big, C['inputs'], DRV, others)
    res[f'alt{k}'] = dict(doc=f"{L.__doc__}: {', '.join(order)}; {x}", **s)
    s['breaks'] = [b for b in s['breaks'] if not (C.get('small') and x == 2)]      # item 15.1: the title block sets the width of a small cell
    if not s['breaks']: S.write(p, outdir / f'alt{k}.sch')
  res['original'] = dict(doc='the generated layout (place.py)', **S.score({n: (d['x'], d['y']) for n, d in S.inst.items()}, big, C['inputs'], DRV, others))
  yaml.safe_dump(res, open(outdir / 'scores.yaml', 'w'), sort_keys=False, width=120)
  for n, v in res.items():
    print(n, v['doc'][-60:], {x: v[x] for x in ('W', 'H', 'ratio', 'G', 'A', 'I', 'O', 'D', 'total')}, v['breaks'], 'collisions', len(v['collisions']))
