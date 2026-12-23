"""Parallel radix-16 variant of the LUT multiplier (docs/designs/lut_multiplier.md, section 5):
all five table reads at once, the rows reduced by a Wallace tree of CSAs, one final
carry-propagate add. Column truncation: every row loses its bits below column `cut`
(of the 40-bit product) before the tree; `comp=True` adds a constant for the expected
value of the dropped bits. Y = P[39:20].

  rows (40-bit, before truncation):
    LUT[S[3:0]] << 0, LUT[S[7:4]] << 4, LUT[S[11:8]] << 8, LUT[S[15:12]] << 12
    split : + LUT[S[18:16]] << 16,  - LUT[8*s[19]] << 16
    signed: +/- LUT[|n|] << 16, n = S[19:16] signed (subtracted when s[19] = 1)
  The subtracted row goes through csA2S1 (inverted, +1 in the carry LSB), so it is the
  exact negative of the truncated row.

Run from the project root:   vy radix16_mult.py     or   vdb radix16_mult.py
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


class LUTMultPar(LUTMult):
  NP = 40                                      # product width

  def row(self, k, sh, idx=None, hw=NOHW, keep=None):
    """Table read LUT[k], placed as a 40-bit signed row at column sh. keep: the kept
    columns, so that only the entry bits that survive the truncation are read."""
    span = None if keep is None else (keep >> sh) & ((1 << self.NA) - 1)
    e = hw.mux16(self.lut[k], idx, span)
    return hw.wire(TwoCmplt(int(e), self.NP, signed=True) << sh, e, shift=sh)

  def rows(self, S, mode, keep, hw=NOHW):
    """Return (adds, sub, lsb): rows to add, the row to subtract (split) or None, and
    (bit, inverted row) for the first CSA's free carry LSB (signed: s[19]) or None. Rows are truncated
    to the columns in `keep`; a negated row is truncated before it is inverted."""
    tr = lambda r: hw.wire(r & keep, r, keep=keep)
    hw.step('n0')
    adds = [tr(self.row(int(S.slctBts(hi, lo)), lo, hw=hw, keep=keep)) for hi, lo in self.NIBS]
    if mode == 'split':
      adds.append(tr(self.row(int(S.slctBts(18, 16)), 16, hw=hw, keep=keep)))
      sgate = S.slctBts(19, 19, signed=True).resize(self.NP)            # 40 copies of s[19]
      e8 = hw.inp(TwoCmplt(int(self.lut[8]), self.NP, signed=True) << 16, w=self.NA, lo=16)
      sub = tr(hw.and_(e8, sgate))                                    # 0 or 8C << 16
      return adds, sub, None
    m = self.signedTopIndex(S, hw)
    top = tr(self.row(int(m), 16, idx=m, hw=hw, keep=keep))
    inv = S.slctBts(19, 19, signed=True).resize(self.NP)
    topx = hw.xor(top, inv)                    # conditional invert, +s[19] in a carry LSB
    adds.append(topx)
    return adds, None, (S.slctBts(19, 19), topx)

  def compConst(self, mode, cut):
    """Expected value of the dropped bits (each bit 1 with probability 1/2), rounded to a
    multiple of 2**cut so it fits in the kept columns."""
    if cut == 0:
      return 0
    drop = lambda lo: max(0, (1 << min(cut, lo + self.NA)) - (1 << lo)) / 2 if cut > lo else 0
    E = sum(drop(lo) for _, lo in self.NIBS)
    if mode == 'split':
      E += drop(16) - 0.5*drop(19)             # subtracted row present when s[19] = 1
    # signed: the top row is added or subtracted equally often, mean dropped value ~ 0
    return round(E / (1 << cut)) << cut

  def multPar(self, S, mode=None, cut=0, comp=False, hw=NOHW):
    """hw: a hwrec recorder, to record the hardware used (cost_gen.py)."""
    mode = mode or self.mode
    if isinstance(S, int):
      S = TwoCmplt(S, self.NB, signed=True)
    keep = ((1 << self.NP) - 1) ^ ((1 << cut) - 1)   # columns >= cut
    adds, sub, lsb = self.rows(S, mode, keep, hw)
    if comp:
      adds.append(hw.const(TwoCmplt(self.compConst(mode, cut), self.NP, signed=True)))
    s, c = self.wallace(adds, sub, lsb, hw)
    P = hw.cpa(s, c)
    return hw.wire(P.slctBts(self.NP-1, self.NB, signed=True), P, shift=-self.NB)

  @staticmethod
  def wallace(adds, sub=None, lsb=None, hw=NOHW):
    """3:2 CSA tree. A subtracted row enters the first CSA (csA2S1); otherwise `lsb`
    = (bit, inverted row) puts the bit into the first CSA's free carry LSB."""
    if sub is not None:
      s, c = hw.csa(csA2S1, adds[0], adds[1], sub)
    else:
      s, c = hw.csa(csA3, adds[0], adds[1], adds[2])
      adds = adds[1:]
      if lsb is not None:
        c = hw.orbit(c, lsb[0], like=lsb[1])
    rows = [s, c] + adds[2:]
    while len(rows) > 2:
      nxt = []
      while len(rows) >= 3:
        nxt += list(hw.csa(csA3, rows.pop(0), rows.pop(0), rows.pop(0)))
      rows = nxt + rows
    return rows[0], rows[1]


def errStudy(N=4000, seed=2):
  """Error of Y (in LSBs of Y) against the exact floor(C*S/2**20), for random C and S."""
  random.seed(seed)
  pairs = [(random.randrange(1 << 20), random.randrange(-(1 << 19), 1 << 19)) for _ in range(N)]
  m = LUTMultPar(1)
  cuts = (0, 8, 12, 14, 16, 17, 18, 19, 20)
  res = {}
  for C, sv in pairs:
    m.setC(C)
    ref = (C*sv) >> 20
    for mode in LUTMult.MODES:
      for comp in (False, True):
        for cut in cuts:
          e = int(m.multPar(sv, mode, cut, comp)) - ref
          res.setdefault((mode, comp, cut), []).append(e)
  print(f'{N} random (C, S); error e = Y - floor(C*S/2**20) in LSBs of Y')
  print(f'{"mode":7s} {"comp":5s} {"cut":>3s} {"PPbits":>6s} {"mean":>7s} {"min":>4s} {"max":>4s} {"P(e!=0)":>8s}')
  for (mode, comp, cut), es in res.items():
    ppb = sum(min(24, max(0, lo + 24 - cut)) for lo in (0, 4, 8, 12, 16)) + (24 - max(0, cut - 16) if mode == 'split' else 0)
    nz = sum(1 for e in es if e) / len(es)
    print(f'{mode:7s} {str(comp):5s} {cut:3d} {ppb:6d} {sum(es)/len(es):7.3f} {min(es):4d} {max(es):4d} {nz:8.3f}')
  return res


def main():
  # cut = 0 keeps every column: must be exact, both modes
  random.seed(1)
  m = LUTMultPar(0x80000)
  for _ in range(500):
    C = random.randrange(1 << 20); sv = random.randrange(-(1 << 19), 1 << 19)
    m.setC(C)
    for mode in LUTMult.MODES:
      assert int(m.multPar(sv, mode)) == (C*sv) >> 20 == int(m.mult(sv, mode)), f'Error: {mode} C={C:#x} S={sv}'
  print('cut = 0 exact (split and signed)\n')
  errStudy()


if __name__ == '__main__':
  main()
