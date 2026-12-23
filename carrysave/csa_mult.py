"""Carry-save multiply of two 20-bit numbers, built only from TwoCmplt methods
and the CSA primitives in lib/TwosCmpltLib.py.

  C : unsigned 20-bit coefficient, full scale 2**20 (0x80000 = 0.5)
  S : signed 20-bit two's-complement signal, bits s[19]..s[0]

  Y = -C*s[19]*2**19 + C*S[18:0]       (= C*S, 40 bits, exact)
  Yout = Y[39:20]                      (truncated, 20-bit two's complement)

Partial products (all 40-bit signed TwoCmplt):
  PP_i = (C & {40{s[i]}}) << i,  i = 0..18   (added)
  PP_19 = (C & {40{s[19]}}) << 19            (subtracted: the sign bit's weight is -2**19)
They are reduced to a (sum, carry) pair by a Wallace tree of 3:2 CSAs; the
subtracted term goes through csA2S1 (a + b - c: c inverted, +1 in the carry LSB).
One carry-propagate add (s + c) gives the 40-bit product.

Run from the project root:   vy csa_mult.py     or   vdb csa_mult.py
"""
import os, sys
from pathlib import Path
import random

path_add = lambda indx, fn: (
    sys.path.insert(indx, fn) if not fn in sys.path else sys.path
)
lib_dir = os.getcwd() + "/lib/"
path_add(0, lib_dir)
path_add(100, "/home/Dropbox/programming/Python/lib")

from TwosCmpltLib import TwoCmplt, csA3, csA2S1
from hwrec import NOHW

NB = 20          # operand width
NP = 2*NB        # product width


def partialProducts(C, S, hw=NOHW):
  """Return (adds, sub): adds = [PP_0..PP_18], sub = PP_19 (to be subtracted)."""
  Cx = hw.inp(TwoCmplt(int(C), NP, signed=True), w=NB)   # C zero-extended to 40 bits
  pps = []
  for i in range(NB):
    # 1-bit signed field: s[i]=1 reads as -1, so resize sign-extends it to 40 ones (an AND-gate row)
    gate = S.slctBts(i, i, signed=True).resize(NP)
    g = hw.and_(Cx, gate)
    pp = hw.wire(g << i, g, shift=i)
    pps.append(pp)
  return pps[:NB-1], pps[NB-1]


def wallace(adds, sub, hw=NOHW, quiet=False):
  """Reduce the addends minus `sub` to (sum, carry) with 3:2 CSAs."""
  # first CSA takes the subtracted sign-bit row: PP_0 + PP_1 - PP_19
  s, c = hw.csa(csA2S1, adds[0], adds[1], sub)
  rows = [s, c] + adds[2:]
  lvl = 1
  if not quiet: print(f'level {lvl}: csA2S1 -> {len(rows)} rows')
  while len(rows) > 2:
    nxt = []
    while len(rows) >= 3:
      a, b, cc = rows.pop(0), rows.pop(0), rows.pop(0)
      s, c = hw.csa(csA3, a, b, cc)
      nxt += [s, c]
    rows = nxt + rows                 # 0..2 leftovers pass straight through
    lvl += 1
    if not quiet: print(f'level {lvl}: -> {len(rows)} rows')
  return rows[0], rows[1]


def linear(adds, sub, hw=NOHW, quiet=False):
  """Linear (array) reduction: each CSA adds one new row to the running (sum, carry)."""
  s, c = hw.csa(csA2S1, adds[0], adds[1], sub)     # PP_0 + PP_1 - PP_19
  lvl = 1
  for pp in adds[2:]:
    s, c = hw.csa(csA3, s, c, pp)
    lvl += 1
  if not quiet: print(f'linear: {lvl} CSAs in series -> 2 rows')
  return s, c


def csaMult(C, S, tree=wallace, hw=NOHW, quiet=False):
  """hw: a hwrec recorder, to record the hardware used (cost_gen.py)."""
  adds, sub = partialProducts(C, S, hw)
  s, c = tree(adds, sub, hw, quiet)
  P = hw.cpa(s, c)                    # carry-propagate add, 40-bit
  Y = P.slctBts(NP-1, NB, signed=True)   # truncate: keep bits [39:20]
  return Y, P


def check(C, S):
  Y, P = csaMult(C, S)
  ref = (int(C)*int(S)) >> NB         # floor = truncation of two's complement
  assert int(P) == int(C)*int(S), f'Error: P {int(P)} != C*S {int(C)*int(S)}'
  assert int(Y) == ref, f'Error: Y {int(Y)} != {ref}'
  print(f'C={int(C):#07x}  S={int(S):8d}  Y={int(Y):8d}  {Y}\n')
  return Y


def main():
  C = TwoCmplt(0x80000, NB, signed=False)          # 0.5 of full scale
  for sv in (0, 1, -1, 3, -3, 0x7FFFF, -0x80000, 123457, -123457):
    S = TwoCmplt(sv, NB, signed=True)
    Y = check(C, S)
    assert int(Y) == int(S) >> 1, 'Error: C = 0.5 must give Y = S >> 1'

  # other coefficients and signals
  random.seed(1)
  for _ in range(200):
    C = TwoCmplt(random.randrange(1 << NB), NB, signed=False)
    S = TwoCmplt(random.randrange(-(1 << (NB-1)), 1 << (NB-1)), NB, signed=True)
    Y, P = csaMult(C, S)
    assert int(Y) == (int(C)*int(S)) >> NB
  print('all checks passed')

  # Wallace tree against linear array: same product, different (sum, carry) pairs and depth
  C = TwoCmplt(0x80000, NB, signed=False)
  S = TwoCmplt(-123457, NB, signed=True)
  adds, sub = partialProducts(C, S)
  sw, cw = wallace(list(adds), sub)
  sl, cl = linear(list(adds), sub)
  print(f'wallace sum   {sw}\nwallace carry {cw}')
  print(f'linear  sum   {sl}\nlinear  carry {cl}')
  assert int(sw + cw) == int(sl + cl) == int(C)*int(S)
  for _ in range(200):
    C = TwoCmplt(random.randrange(1 << NB), NB, signed=False)
    S = TwoCmplt(random.randrange(-(1 << (NB-1)), 1 << (NB-1)), NB, signed=True)
    assert csaMult(C, S, wallace) == csaMult(C, S, linear)
  print('wallace and linear agree')


if __name__ == '__main__':
  main()
