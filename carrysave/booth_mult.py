"""Truncated radix-4 Modified Booth multiplier with a Wallace tree
(docs/designs/lut_multiplier.md, section 5.3), for comparison with the LUT multipliers.

  C : unsigned 20-bit coefficient (multiplicand), full scale 2**20
  S : signed 20-bit signal (multiplier), recoded into 10 Booth digits
  Y : P[39:20] of the 40-bit product P, truncated

Booth digit i = 0..9, from (s[2i+1], s[2i], s[2i-1]), s[-1] = 0:
  d_i = -2*s[2i+1] + s[2i] + s[2i-1]  in {-2, -1, 0, 1, 2}
  M_i = 0, C or 2C (= C << 1);  neg_i = 1 when d_i < 0 (s[2i+1] = 1 and not s[2i] = s[2i-1] = 1)
  row_i = (M_i XOR {40{neg_i}}) << 2i        # one's complement when negative
  neg row: bit 2i = neg_i, for every i        # completes the two's complement (+1 at column 2i)
Sign extension is modelled by the 40-bit rows themselves (hardware would use the usual
sign-extension constants; that changes only high columns, never the truncation error).

Column truncation: every row, and the neg row, loses its bits below column `cut`;
`comp=True` adds a constant for the expected value of the dropped bits.

Run from the project root:   vy booth_mult.py     or   vdb booth_mult.py
"""
import os, sys
import random

path_add = lambda indx, fn: (
    sys.path.insert(indx, fn) if not fn in sys.path else sys.path
)
lib_dir = os.getcwd() + "/lib/"
path_add(0, lib_dir)
path_add(100, "/home/Dropbox/programming/Python/lib")

from TwosCmpltLib import TwoCmplt, csA3
from hwrec import NOHW


class BoothMult:
  NB = 20
  NP = 40
  ND = 10              # Booth digits
  P1 = 3/8             # probability that a row bit or a neg bit is 1 (random S, C)

  def __init__(self, C):
    self.setC(C)

  def setC(self, C):
    if isinstance(C, int):
      C = TwoCmplt(C, self.NB, signed=False)
    assert C.nbits == self.NB and not C.signed, 'Error: C must be unsigned 20-bit'
    self.C = C
    self.M1 = TwoCmplt(int(C), self.NP, signed=True)   # +C, 40-bit
    self.M2 = self.M1 << 1                             # +2C

  def digits(self, S):
    """[(d_i, neg_i, sel_i)]: sel_i = 0, 1, 2 selects 0, C, 2C."""
    Sx = S.joinBts(TwoCmplt(0, 1, signed=False), signed=False)   # s[19..0], s[-1] = 0: 21 bits
    out = []
    for i in range(self.ND):
      t = Sx.slctBts(2*i + 2, 2*i)               # (s[2i+1], s[2i], s[2i-1])
      b2, b1, b0 = int(t.slctBts(2, 2)), int(t.slctBts(1, 1)), int(t.slctBts(0, 0))
      d = -2*b2 + b1 + b0
      neg = b2 & (1 - (b1 & b0))
      sel = 2 if (b1 == b0 and b1 != b2) else (1 if b1 != b0 else 0)
      out.append((d, neg, sel))
    return out

  RW = 22              # row width in hardware: 2C (21 bits) and a sign bit

  def rows(self, S, hw=NOHW):
    """Rows (sign-extended to 40 bits in value; recorded as RW-bit rows at column 2i, the
    hardware's sign-extension constants being merged into the constant row) and the neg row."""
    zero = TwoCmplt(0, self.NP, signed=True)
    rows, encs = [], []
    negrow = TwoCmplt(0, self.NP, signed=False)
    for i, (d, neg, sel) in enumerate(self.digits(S)):
      enc = hw.booth_enc((d, neg, sel))
      encs.append(enc)
      M = (zero, self.M1, self.M2)[sel]
      inv = TwoCmplt(-neg, self.NP, signed=True)  # 40 ones when neg, else 0
      rows.append(hw.booth_sel((M ^ inv) << (2*i), enc, 2*i, self.RW))
      negrow = negrow | (neg << (2*i))
    nspan = sum(1 << 2*i for i in range(self.ND))
    return rows, hw.join(TwoCmplt(int(negrow), self.NP, signed=True), encs, span=nspan)

  def compConst(self, cut):
    """Expected dropped value: row bits and neg bits each 1 with probability 3/8."""
    if cut == 0:
      return 0
    E = sum(self.P1*((1 << cut) - (1 << 2*i)) for i in range(self.ND) if 2*i < cut)
    E += sum(self.P1*(1 << 2*i) for i in range(self.ND) if 2*i < cut)
    return round(E / (1 << cut)) << cut

  @staticmethod
  def wallace(rows, hw=NOHW):
    rows = list(rows)
    lvl = 0
    while len(rows) > 2:
      nxt = []
      while len(rows) >= 3:
        nxt += list(hw.csa(csA3, rows.pop(0), rows.pop(0), rows.pop(0)))
      rows = nxt + rows
      lvl += 1
    return rows[0], rows[1], lvl

  def mult(self, S, cut=0, comp=False, trace=False, hw=NOHW):
    """hw: a hwrec recorder, to record the hardware used (cost_gen.py)."""
    if isinstance(S, int):
      S = TwoCmplt(S, self.NB, signed=True)
    keep = ((1 << self.NP) - 1) ^ ((1 << cut) - 1)
    rows, negrow = self.rows(S, hw)
    rows = [hw.wire(r & keep, r, keep=keep) for r in rows + [negrow]]
    if comp:
      rows.append(hw.const(TwoCmplt(self.compConst(cut), self.NP, signed=True)))
    s, c, lvl = self.wallace(rows, hw)
    P = hw.cpa(s, c)
    Y = hw.wire(P.slctBts(self.NP-1, self.NB, signed=True), P, shift=-self.NB)
    if trace:
      print(f'C = {self.C}  S = {int(S)}  cut {cut} comp {comp}')
      for i, (d, neg, sel) in enumerate(self.digits(S)):
        print(f'  digit {i}: d = {d:+d}  row = {rows[i]}')
      print(f'  neg row   = {rows[self.ND]}\n  {len(rows)} rows, {lvl} CSA levels, Y = {Y} ({int(Y)})')
    return Y


def ppBits(cut, nb=22, nd=10):
    """Approximate partial-product bits kept: 10 rows of 22 bits starting at column 2i,
    plus the neg bits at or above cut."""
    return sum(max(0, min(nb, 2*i + nb - cut)) for i in range(nd)) + sum(1 for i in range(nd) if 2*i >= cut)


def errStudy(N=4000, seed=2):
  """Error of Y (LSBs of Y) against floor(C*S/2**20); same pairs as the other errStudy()s."""
  random.seed(seed)
  pairs = [(random.randrange(1 << 20), random.randrange(-(1 << 19), 1 << 19)) for _ in range(N)]
  m = BoothMult(1)
  cuts = (0, 8, 12, 14, 16, 17, 18, 19, 20)
  res = {}
  for C, sv in pairs:
    m.setC(C)
    ref = (C*sv) >> 20
    for comp in (False, True):
      for cut in cuts:
        res.setdefault((comp, cut), []).append(int(m.mult(sv, cut, comp)) - ref)
  print(f'{N} random (C, S); error e = Y - floor(C*S/2**20) in LSBs of Y')
  print(f'{"comp":5s} {"cut":>3s} {"PPbits":>6s} {"mean":>7s} {"min":>4s} {"max":>4s} {"P(e!=0)":>8s}')
  for (comp, cut), es in res.items():
    nz = sum(1 for e in es if e) / len(es)
    print(f'{str(comp):5s} {cut:3d} {ppBits(cut):6d} {sum(es)/len(es):7.3f} {min(es):4d} {max(es):4d} {nz:8.3f}')
  return res


def main():
  m = BoothMult(0x80000)
  m.mult(-123457, trace=True)
  # cut = 0: exact
  random.seed(1)
  for _ in range(2000):
    C = random.randrange(1 << 20); sv = random.randrange(-(1 << 19), 1 << 19)
    m.setC(C)
    assert int(m.mult(sv)) == (C*sv) >> 20, f'Error: C={C:#x} S={sv}'
  for C in (0, 1, 0xFFFFF):
    m.setC(C)
    for sv in (-0x80000, -0x70000, -1, 0, 1, 0x7FFFF):
      assert int(m.mult(sv)) == (C*sv) >> 20, f'Error: C={C:#x} S={sv}'
  print('cut = 0 exact\n')
  errStudy()


if __name__ == '__main__':
  main()
