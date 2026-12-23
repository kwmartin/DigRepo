# Is the quadrant rotation of KM_CMPLX_MULT3 still needed? Runs arch/km_complex_mult_signed.yml (signed
# tables, no rotation) separately for each of the 16 combinations of signal quadrant (a + jb) and
# coefficient quadrant (c + jd). Quadrants as in CmplxMlt.mult2 (Swift TwosCmplt, cmplx_mult.swift):
#   Q0: re > 0, im >= 0;  Q1: re <= 0, im > 0;  Q2: re < 0, im <= 0;  Q3: re >= 0, im < 0.
# Each combination: every corner signal (3, plus -2^19 in Q2) with every corner coefficient (3), and
# 300 random signal/coefficient pairs; c, d within +-(2^19 - 1), a, b full range.
# Bounds (not rounded): each product's O - exact lies in (-4, 0] O LSB (km_signed_arch.py: O - floor = -3..0),
# so RE = O_ac - O_bd has error in (-4, +4) and IM = O_ad + O_bc in (-8, 0].
#   vy tools/signed_c/quadrants.py          (from the project root)
import random, sys
sys.path.insert(0, 'tools')
from km_complex_arch import Arch, YML, exact
A = Arch(YML)
F = 1 << 19


def quad(r, q):
  if r > 0 and q >= 0: return 0
  if r <= 0 and q > 0: return 1
  if r < 0 and q <= 0: return 2
  if r >= 0 and q < 0: return 3
  return None                                   # r = q = 0


def draw(qd, lo):                               # random point of quadrant qd, components >= lo
  while True:
    r, q = random.randrange(lo, F), random.randrange(lo, F)
    if quad(r, q) == qd: return r, q


random.seed(8)
corner = {0: [(F - 1, 0), (1, 0), (F - 1, F - 1)], 1: [(0, F - 1), (0, 1), (-F + 1, F - 1)],
          2: [(-F + 1, 0), (-1, 0), (-F + 1, -F + 1)], 3: [(0, -F + 1), (0, -1), (F - 1, -F + 1)]}
fails, tot = 0, 0
print('signal coefficient: error in O LSB')
for qs in range(4):
  for qc in range(4):
    sig = corner[qs] + [(-F, 0)] * (qs == 2) + [draw(qs, -F) for _ in range(300)]
    cof = corner[qc] + [draw(qc, -F + 1) for _ in range(300)]
    er, ei = set(), set()
    for k, (a, b) in enumerate(sig):
      for c, d in (cof if k < 4 else [cof[k % len(cof)]]):
        r, x = A.run(a, b, c, d), exact(a, b, c, d)
        er.add(r['RE'] - x['RE']); ei.add(r['IM'] - x['IM'])
    ok = -4 < min(er) and max(er) < 4 and -8 < min(ei) and max(ei) <= 0
    fails += not ok
    print(f' Q{qs}  Q{qc}   ok={ok}  RE {min(er):+.3f}..{max(er):+.3f}  IM {min(ei):+.3f}..{max(ei):+.3f}')
print(f'{fails} of 16 quadrant combinations outside -4 < RE err < +4, -8 < IM err <= 0')
sys.exit(1 if fails else 0)
