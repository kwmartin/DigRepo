"""Carry-save-accumulator variant of the LUT multiplier (docs/designs/lut_multiplier.md, 5.2):
the serial algorithm of section 3, but the accumulator is kept as a (sum, carry) pair, so
each step is one row of full adders (a CSA) instead of a carry-propagate add (CPA). One CPA
at the end. Truncation (>> 4) is applied to the sum and carry separately, which drops the
carry out of their low 4 bits; three ways of handling that:

  guard=0, exact=False : plain; the dropped carry is lost (result can be low)
  guard=g              : the accumulator keeps g extra LSBs (width 24 + g)
  exact=True           : the carry out of s[3:0] + c[3:0] (a 4-bit carry chain) is fed
                         into the next CSA's free carry LSB, or the final CPA's carry-in
                         when that slot is taken; the result is then exact.

Step 5 (top nibble), both modes:
  split : (s, c) = CSA(s>>4, c>>4, LUT[S[18:16]]); (s, c) = CSA_a+b-c(s, c, LUT[8*s[19]])
  signed: (s, c) = CSA(s>>4, c>>4, LUT[|n|])  if s[19] = 0
          (s, c) = CSA_a+b-c(s>>4, c>>4, LUT[|n|])  if s[19] = 1
Then P = s + c (+ carry-in), Y = P[23+g : 4+g].

Run from the project root:   vy csacc_mult.py     or   vdb csacc_mult.py
"""
import os, sys
import random

path_add = lambda indx, fn: (
    sys.path.insert(indx, fn) if not fn in sys.path else sys.path
)
lib_dir = os.getcwd() + "/lib/"
path_add(0, lib_dir)
path_add(100, "/home/Dropbox/programming/Python/lib")

from TwosCmpltLib import TwoCmplt, csA3, csA2S1
from lut_mult import LUTMult
from hwrec import NOHW


class LUTMultCSAcc(LUTMult):

  def entry(self, k, W, g, signed=False, idx=None, hw=NOHW):
    """Table read LUT[k], at width W, moved up by the g guard bits."""
    e = hw.mux16(self.lut[k], idx)
    return hw.wire(TwoCmplt(int(e), W, signed=signed) << g, e, shift=g)

  def multCSA(self, S, mode=None, guard=0, exact=False, trace=False, hw=NOHW):
    """hw: a hwrec recorder, to record the hardware used (cost_gen.py)."""
    mode = mode or self.mode
    assert mode in self.MODES, f'Error: mode {mode!r} not in {self.MODES}'
    if isinstance(S, int):
      S = TwoCmplt(S, self.NB, signed=True)
    g = guard
    W = self.NA + g
    tr = []
    sh4 = lambda x: hw.wire(x >> 4, x, shift=-4)

    # steps 1-4: unsigned W-bit (sum, carry); s + c < 16*C*2**g < 2**W, so no wrap
    hw.step('n0')
    if mode == 'signed':
      m = self.signedTopIndex(S, hw)            # |n|, -8 -> 1000 = 8; depends on S only
    s = self.entry(int(S.slctBts(3, 0)), W, g, hw=hw)
    c = hw.const(TwoCmplt(0, W, signed=False))
    tr.append(('S[ 3: 0]', s, c, 0))
    for hi, lo in self.NIBS[1:]:
      hw.step(f'n{lo//4}')
      k = hw.carry4(s, c) if exact else None
      s, c = hw.csa(csA3, sh4(s), sh4(c), self.entry(int(S.slctBts(hi, lo)), W, g, hw=hw))
      if exact:
        c = hw.orbit(c, k)                     # free carry LSB takes the lost carry
      tr.append((f'S[{hi:2d}:{lo:2d}]', s, c, int(k) if exact else 0))

    # step 5: signed W-bit from here
    hw.step('n4')
    k = hw.carry4(s, c) if exact else None
    a = hw.wire(TwoCmplt(int(s >> 4), W, signed=True), s, shift=-4)
    b = hw.wire(TwoCmplt(int(c >> 4), W, signed=True), c, shift=-4)
    cin = None
    if mode == 'split':
      top = self.entry(int(S.slctBts(18, 16)), W, g, signed=True, hw=hw)
      sgate = S.slctBts(19, 19, signed=True).resize(W)                 # W copies of s[19]
      e8 = hw.inp(TwoCmplt(int(self.lut[8]), W, signed=True) << g)   # 8C = C << 3, wiring
      sub = hw.and_(e8, sgate)                                       # 0 or 8C
      s, c = hw.csa(csA3, a, b, top)
      if exact:
        c = hw.orbit(c, k)
      s, c = hw.csa(csA2S1, s, c, sub)         # 4 operands: two CSA rows
    else:
      e = self.entry(int(m), W, g, signed=True, idx=m, hw=hw)
      inv = S.slctBts(19, 19, signed=True).resize(W)                   # W copies of s[19]
      ex = hw.xor(e, inv)                      # conditional invert
      s, c = hw.csa(csA3, a, b, ex)
      c = hw.orbit(c, S.slctBts(19, 19), like=ex)   # carry LSB = s[19] completes the negation
      cin = k                                  # so the lost carry goes to the CPA carry-in
    tr.append(('top', s, c, int(k) if exact else 0))

    hw.step('cpa')
    P = hw.cpa(s, c, cin=cin)                  # the one carry-propagate add
    Y = hw.wire(P.slctBts(W-1, 4+g, signed=True), P, shift=-(4+g))
    if trace:
      print(f'mode {mode}, guard {g}, exact {exact}: S = {int(S)}')
      for lbl, ss, cc, kk in tr:
        print(f'  {lbl:9s} s = {ss}  c = {cc}  k = {kk}')
      print(f'  Y = {Y} ({int(Y)})')
    return Y


def errStudy(N=4000, seed=2):
  """Error of Y (LSBs of Y) against floor(C*S/2**20); same pairs as radix16_mult.errStudy."""
  random.seed(seed)
  pairs = [(random.randrange(1 << 20), random.randrange(-(1 << 19), 1 << 19)) for _ in range(N)]
  m = LUTMultCSAcc(1)
  variants = [(g, False) for g in (0, 1, 2, 3, 4)] + [(0, True)]
  res = {}
  for C, sv in pairs:
    m.setC(C)
    ref = (C*sv) >> 20
    for mode in LUTMult.MODES:
      for g, ex in variants:
        res.setdefault((mode, g, ex), []).append(int(m.multCSA(sv, mode, g, ex)) - ref)
  print(f'{N} random (C, S); error e = Y - floor(C*S/2**20) in LSBs of Y')
  print(f'{"mode":7s} {"guard":>5s} {"exact":>5s} {"width":>5s} {"mean":>7s} {"min":>4s} {"max":>4s} {"P(e!=0)":>8s}')
  for (mode, g, ex), es in res.items():
    nz = sum(1 for e in es if e) / len(es)
    print(f'{mode:7s} {g:5d} {str(ex):>5s} {24+g:5d} {sum(es)/len(es):7.3f} {min(es):4d} {max(es):4d} {nz:8.3f}')
  return res


def main():
  m = LUTMultCSAcc(0x80000)
  for mode in LUTMult.MODES:
    m.multCSA(-123457, mode, exact=True, trace=True)

  # exact=True must equal the serial CPA algorithm and floor(C*S/2**20), both modes
  random.seed(1)
  for _ in range(2000):
    C = random.randrange(1 << 20); sv = random.randrange(-(1 << 19), 1 << 19)
    m.setC(C)
    for mode in LUTMult.MODES:
      assert int(m.multCSA(sv, mode, exact=True)) == (C*sv) >> 20 == int(m.mult(sv, mode)), \
        f'Error: {mode} C={C:#x} S={sv}'
  for C in (0, 1, 0xFFFFF):
    m.setC(C)
    for sv in (-0x80000, -0x70000, -1, 0, 1, 0x7FFFF):
      for mode in LUTMult.MODES:
        assert int(m.multCSA(sv, mode, exact=True)) == (C*sv) >> 20, f'Error: {mode} C={C:#x} S={sv}'
  print('exact=True is exact (split and signed)\n')
  errStudy()


if __name__ == '__main__':
  main()
