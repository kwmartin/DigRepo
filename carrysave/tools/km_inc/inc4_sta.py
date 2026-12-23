"""Hand STA of KM_INC4's carry path CI -> CO, before and after the designer's change (gate_table.yml delays at the
net loads, C_L = (1 + 0.6) x the sinks' input pins; all A bits 1, so the carry propagates)."""
import sys; sys.path.insert(0, 'lib')
import tp_cells as c
C = c.Cells()
pc = lambda sym, pin: C.gate(sym).pin_cap[pin]
load = lambda sinks: c.net_load_fF([pc(s, p) for s, p in sinks])

def dly(sym, pin, others, rise, cl):
  g = C.gate(sym); st = dict(others); old = [0 if p == pin else st[p] for p in g.inputs]
  new = [1 if p == pin else st[p] for p in g.inputs]
  if not rise: old, new = new, old
  t = g.trans(old, new); return g.delay_ps(t, {o: cl for o in g.outputs})

CI_old = [('INV4_1X1', 'IN'), ('NAND1_2X1', 'A'), ('NAND1_2X1', 'A'), ('NAND1_3X1', 'A'), ('NAND1_3X1', 'A')]
CI_new = CI_old[:4]
CIN_old = [('MXN1_3X1', 'S')]
CIN_new = CIN_old + [('NOR2_3X1', 'A')]
for rise in (True, False):
  e = 'CI rises' if rise else 'CI falls'
  # old: CI -> NAND4 (NAND1_3X1, B=C=1) -> INV0 (INV8_1X1) -> CO (next block's CI, old loads)
  l1, l2 = load([('INV8_1X1', 'IN')]), load(CI_old)
  d1 = dly('NAND1_3X1', 'A', {'B': 1, 'C': 1}, rise, l1); d2 = dly('INV8_1X1', 'IN', {}, not rise, l2)
  print(f'{e}  old: NAND1_3X1 {d1:5.1f} ps (C_L {l1:.2f} fF) + INV8_1X1 {d2:5.1f} ps (C_L {l2:.2f} fF) = {d1 + d2:5.1f} ps')
  # new: CI -> INV1 (INV4_1X1) -> CIN -> NOR0 (NOR2_3X1, B=C=0) -> BUF0 (BUF8_1X1) -> CO
  l1, l2, l3 = load(CIN_new), load([('BUF8_1X1', 'IN')]), load(CI_new)
  d1 = dly('INV4_1X1', 'IN', {}, rise, l1); d2 = dly('NOR2_3X1', 'A', {'B': 0, 'C': 0}, not rise, l2)
  d3 = dly('BUF8_1X1', 'IN', {}, rise, l3)
  print(f'{e}  new: INV4_1X1 {d1:5.1f} (C_L {l1:.2f}) + NOR2_3X1 {d2:5.1f} (C_L {l2:.2f}) + BUF8_1X1 {d3:5.1f} (C_L {l3:.2f}) = {d1 + d2 + d3:5.1f} ps')
  print(f'          INV4_1X1 on CIN alone before: {dly("INV4_1X1", "IN", {}, rise, load(CIN_old)):5.1f} ps (C_L {load(CIN_old):.2f})')
for s in ('NAND1_3X1', 'NOR2_3X1', 'INV4_1X1', 'BUF8_1X1', 'INV8_1X1', 'MXN1_3X1', 'NAND1_2X1'):
  print(s, {p: round(v, 3) for p, v in C.gate(s).pin_cap.items()}, C.gate(s).pin_cap_src)
# alternative: NOR0 drives CO directly (no BUF0)
for rise in (True, False):
  l3 = load(CI_new); l1 = load(CIN_new)
  d1 = dly('INV4_1X1', 'IN', {}, rise, l1); d2 = dly('NOR2_3X1', 'A', {'B': 0, 'C': 0}, not rise, l3)
  g = C.gate('NOR2_3X1'); st = [1, 0, 0] if rise else [0, 0, 0]
  print(f"{'CI rises' if rise else 'CI falls'}  no BUF8: INV4_1X1 {d1:5.1f} + NOR2_3X1 {d2:5.1f} (C_L {l3:.2f}) = {d1 + d2:5.1f} ps")
for s, pin_o, others, rise in (('NOR2_3X1', 'A', {'B': 0, 'C': 0}, False), ('BUF8_1X1', 'IN', {}, True)):
  g = C.gate(s); print(s, 'energy fJ, CO step', round(g.energy_fJ(g.trans(*( ([1 if p == pin_o else others[p] for p in g.inputs], [0 if p == pin_o else others[p] for p in g.inputs]) if not rise else ([0], [1]))), {o: load(CI_new) for o in g.outputs}), 2))
print('--- recommendations')
mxs = load([('MXN1_3X1', 'S')])
for s, oth in (('NAND1_3X1', {'B': 1, 'C': 1}), ('NAND2_3X1', {'B': 1, 'C': 1}), ('NAND1_2X1', {'B': 1}), ('NAND2_2X1', {'B': 1})):
  try:
    r = [dly(s, 'A', oth, rr, mxs) for rr in (True, False)]
    print(f'{s} A -> MXN S (C_L {mxs:.2f}): rise {r[0]:.1f} fall {r[1]:.1f} ps; A pin {C.gate(s).pin_cap["A"]:.3f} fF ratio {mxs / C.gate(s).pin_cap["A"]:.1f}')
  except Exception as e: print(s, e)
ci = load(CI_new)
r = [dly('AND2_2X1', 'A', {'B': 1}, rr, ci) for rr in (True, False)]
print(f'AND2_2X1 A -> KM_INC4 CI (C_L {ci:.2f}): rise {r[0]:.1f} fall {r[1]:.1f}')
ci2 = load([('INV4_1X1', 'IN'), ('NAND2_2X1', 'A'), ('NAND2_2X1', 'A'), ('NAND2_3X1', 'A')])
print(f'CI load after upsizing: {ci2:.2f} fF (was {ci:.2f})')
print('BUF8_1X1 rise', round(dly('BUF8_1X1', 'IN', {}, True, ci2), 1), 'was', round(dly('BUF8_1X1', 'IN', {}, True, ci), 1))
print('NOR2_3X1 (no BUF) rise', round(dly('NOR2_3X1', 'A', {'B': 0, 'C': 0}, False, ci2), 1), 'was', round(dly('NOR2_3X1', 'A', {'B': 0, 'C': 0}, False, ci), 1))
print('AND2_2X1 rise', round(dly('AND2_2X1', 'A', {'B': 1}, True, ci2), 1))
