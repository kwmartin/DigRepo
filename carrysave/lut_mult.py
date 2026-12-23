"""20-bit x 20-bit multiply with a 16-entry lookup table, 4 bits of S at a time,
the accumulator truncated to 24 bits after each step. See docs/designs/lut_multiplier.md.

  C : unsigned 20-bit coefficient, full scale 2**20 (0x80000 = 0.5)
  S : signed 20-bit two's-complement signal
  Y : floor(C*S / 2**20), 20-bit two's complement

LUT[k] = C*k, k = 0..15, unsigned 24-bit, built by repeated addition.

Steps 1-4 (both modes), S[15:0] in unsigned nibbles, least significant first:
  acc = LUT[S[3:0]];  acc = (acc >> 4) + LUT[S[7:4]];  ...  + LUT[S[15:12]]
Step 5, the top nibble, one of two modes:
  'split' : acc = (acc >> 4) + LUT[S[18:16]] - LUT[8*s[19]]   (3 operands: csA2S1, then s + c)
  'signed': n = S[19:16] read as signed 4-bit (-8..7), m = |n| as a 4-bit pattern (1..8)
            acc = (acc >> 4) + LUT[n]        if s[19] = 0
            acc = (acc >> 4) - LUT[m]        if s[19] = 1   (invert LUT[m], carry-in 1)
Step 6: Y = acc[23:4]

Run from the project root:   vy lut_mult.py     or   vdb lut_mult.py
"""
import os, sys
import random

path_add = lambda indx, fn: (
    sys.path.insert(indx, fn) if not fn in sys.path else sys.path
)
lib_dir = os.getcwd() + "/lib/"
path_add(0, lib_dir)
path_add(100, "/home/Dropbox/programming/Python/lib")

from TwosCmpltLib import TwoCmplt, csA2S1
from hwrec import NOHW


class LUTMult:
  NB = 20                                      # operand width
  NA = 24                                      # accumulator / LUT width
  NIBS = ((3, 0), (7, 4), (11, 8), (15, 12))   # unsigned 4-bit fields of S[15:0]
  MODES = ('split', 'signed')

  def __init__(self, C, mode='split'):
    assert mode in self.MODES, f'Error: mode {mode!r} not in {self.MODES}'
    self.mode = mode
    self.trace = []                            # (label, acc) of the last multiply
    self.setC(C)

  def setC(self, C, hw=NOHW):
    """Set the coefficient and rebuild the table (done once per coefficient).
    hw: a hwrec recorder, to record the table build as setup hardware."""
    if isinstance(C, int):
      C = TwoCmplt(C, self.NB, signed=False)
    assert C.nbits == self.NB and not C.signed, 'Error: C must be unsigned 20-bit'
    self.C = C
    hw.setup(True)
    self.lut = self.mkLUT(C, hw)
    hw.setup(False)

  def mkLUT(self, C, hw=NOHW):
    """LUT[k] = C*k, k = 0..15, unsigned 24-bit (15*C < 2**24). Even entries are shifts;
    the odd ones take 7 adds in 2 levels: 3=2+1, 5=4+1, 7=8-1, 9=8+1, 11=8+3, 13=12+1, 15=16-1
    (16C - C is computed mod 2**24, exact since 15C fits)."""
    L = [None]*16
    L[0] = TwoCmplt(0, self.NA, signed=False)
    L[1] = hw.inp(C.resize(self.NA), w=self.NB)
    sh = lambda x, n: hw.wire(x << n, x, shift=n)
    L[2], L[4], L[8] = sh(L[1], 1), sh(L[1], 2), sh(L[1], 3)
    C16 = sh(L[1], 4)
    L[3] = hw.cpa(L[2], L[1])
    L[5] = hw.cpa(L[4], L[1])
    L[7] = hw.cpa(L[8], L[1], sub=True)
    L[9] = hw.cpa(L[8], L[1])
    L[15] = hw.cpa(C16, L[1], sub=True)
    L[6], L[12], L[10], L[14] = sh(L[3], 1), sh(L[3], 2), sh(L[5], 1), sh(L[7], 1)
    L[11] = hw.cpa(L[8], L[3])
    L[13] = hw.cpa(L[12], L[1])
    hw.table(15, self.NA)
    for k in range(16):
      assert int(L[k]) == int(C)*k, f'Error: LUT[{k}]'
    return L

  def signedTopIndex(self, S, hw=NOHW):
    """|n| of the signed top nibble n = S[19:16] (4-bit pattern; -8 wraps to 1000 = 8).
    Computed in the first step, since it depends on S only."""
    n = S.slctBts(19, 16, signed=True)
    return hw.neg4(abs(n).getBts(), n)

  def lowNibbles(self, S, hw=NOHW):
    """Steps 1-4: S[15:0], unsigned 24-bit accumulator, truncated by >> 4 before each add."""
    hw.step('n0')
    acc = hw.mux16(self.lut[int(S.slctBts(3, 0))])
    self.trace.append((f'S[ 3: 0]={int(S.slctBts(3, 0)):2d}', acc))
    for hi, lo in self.NIBS[1:]:
      hw.step(f'n{lo//4}')
      nib = S.slctBts(hi, lo)
      e = hw.mux16(self.lut[int(nib)])
      acc = hw.cpa(hw.wire(acc >> 4, acc, shift=-4), e)
      self.trace.append((f'S[{hi:2d}:{lo:2d}]={int(nib):2d}', acc))
    return acc

  def topSplit(self, acc, S, hw=NOHW):
    """Step 5, 'split': + LUT[S[18:16]] - LUT[8*s[19]], three operands through one CSA."""
    hw.step('n4')
    nib = S.slctBts(18, 16)                                         # 0..7
    e = hw.mux16(self.lut[int(nib)])
    b = hw.wire(TwoCmplt(int(e), self.NA, signed=True), e)
    sgate = S.slctBts(19, 19, signed=True).resize(self.NA)            # 24 copies of s[19]
    c = hw.and_(hw.inp(TwoCmplt(int(self.lut[8]), self.NA, signed=True)), sgate)  # 0 or 8C
    a = hw.wire(TwoCmplt(int(acc >> 4), self.NA, signed=True), acc, shift=-4)
    s, cy = hw.csa(csA2S1, a, b, c)            # a + b - c, carry-save
    acc = hw.cpa(s, cy)                        # carry-propagate add
    self.trace.append((f'S[18:16]={int(nib):2d} s19*8={8*int(S.slctBts(19, 19)):2d}', acc))
    return acc

  def topSigned(self, acc, S, m, hw=NOHW):
    """Step 5, 'signed': S[19:16] as a signed index; negative indices subtract LUT[|n|].
    m = |n| from signedTopIndex()."""
    hw.step('n4')
    e = hw.mux16(self.lut[int(m)], m)
    b = hw.wire(TwoCmplt(int(e), self.NA, signed=True), e)
    inv = S.slctBts(19, 19, signed=True).resize(self.NA)   # 24 zeros, or 24 ones when s[19] = 1
    bx = hw.xor(b, inv)                        # conditional invert of the table output
    cin = S.slctBts(19, 19).resize(self.NA)      # carry-in = s[19] completes the negation
    a = hw.wire(TwoCmplt(int(acc >> 4), self.NA, signed=True), acc, shift=-4)
    acc = hw.cpa(a, bx, cin=cin)               # one adder with carry-in
    self.trace.append((f'S[19:16]={int(S.slctBts(19, 16, signed=True)):2d} |n|={int(m):2d}', acc))
    return acc

  def mult(self, S, mode=None, trace=False, hw=NOHW):
    """Y = floor(C*S / 2**20), 20-bit two's complement. mode overrides self.mode.
    hw: a hwrec recorder, to record the hardware used (cost_gen.py)."""
    mode = mode or self.mode
    assert mode in self.MODES, f'Error: mode {mode!r} not in {self.MODES}'
    if isinstance(S, int):
      S = TwoCmplt(S, self.NB, signed=True)
    self.trace = []
    if mode == 'signed':
      hw.step('n0')
      m = self.signedTopIndex(S, hw)
    acc = self.lowNibbles(S, hw)
    acc = self.topSplit(acc, S, hw) if mode == 'split' else self.topSigned(acc, S, m, hw)
    Y = hw.wire(acc.slctBts(self.NA-1, 4, signed=True), acc, shift=-4)   # step 6: bits [23:4]
    if trace:
      print(f'mode {mode}: C = {self.C}  S = {S} ({int(S)})')
      for lbl, a in self.trace:
        print(f'  {lbl:22s} acc = {a}')
      print(f'  Y = {Y}  ({int(Y)})')
    return Y


def main():
  # worked example, both modes
  m = LUTMult(0x80000)                         # 0.5 of full scale
  for mode in LUTMult.MODES:
    Y = m.mult(-123457, mode=mode, trace=True)
    assert int(Y) == -123457 >> 1

  # every top nibble, both modes
  random.seed(1)
  for top in range(16):
    for _ in range(20):
      C = random.randrange(1 << 20)
      sv = TwoCmplt((top << 16) | random.randrange(1 << 16), 20, signed=True)
      m.setC(C)
      for mode in LUTMult.MODES:
        assert int(m.mult(sv, mode)) == (C*int(sv)) >> 20, f'Error: {mode} C={C:#x} S={int(sv)}'

  # random and extreme values, both modes
  for _ in range(2000):
    C = random.randrange(1 << 20)
    sv = random.randrange(-(1 << 19), 1 << 19)
    m.setC(C)
    for mode in LUTMult.MODES:
      assert int(m.mult(sv, mode)) == (C*sv) >> 20, f'Error: {mode} C={C:#x} S={sv}'
  for C in (0, 1, 0xFFFFF):
    m.setC(C)
    for sv in (-0x80000, -0x70000, -1, 0, 1, 0x7FFFF):
      for mode in LUTMult.MODES:
        assert int(m.mult(sv, mode)) == (C*sv) >> 20, f'Error: {mode} C={C:#x} S={sv}'
  print('all checks passed (split and signed)')


if __name__ == '__main__':
  main()
