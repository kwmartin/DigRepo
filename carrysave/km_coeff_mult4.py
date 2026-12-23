"""Bit-accurate model of the schematic km_lib/sch/KM_COEFF_MULT4.sch (netlist
~/.xschem/simulations/KM_COEFF_MULT4.v), one function per schematic, built from TwoCmplt
and the CSA primitives of lib/TwosCmpltLib.py.

  O = KM_COEFF_MULT4(SIG, D):  O ~ floor(C*SIG / 2**16), 24-bit two's complement,
  D[k] = k*C (24-bit unsigned, C unsigned 20-bit, from KM_COEFF_GEN*), SIG signed 20-bit.
  Y = O[23:4] is the 20-bit result floor(C*SIG / 2**20) of docs/designs/lut_multiplier.md.

fixed=False models the schematics as they are; fixed=True models them after the changes
listed in fixSteps (the doc's mode `split`, parallel, column cut 16).
Run from the project root:   vy km_coeff_mult4.py [out.txt]
  out.txt: lines "C SIG O" in hex from an iverilog run of the netlist; checked bit for bit.
"""
import os, sys, random

path_add = lambda indx, fn: (
    sys.path.insert(indx, fn) if not fn in sys.path else sys.path
)
lib_dir = os.getcwd() + "/lib/"
path_add(0, lib_dir)
path_add(100, "/home/Dropbox/programming/Python/lib")

from TwosCmpltLib import TwoCmplt, csA3, csA2S1, csA2S1m1
from radix16_mult import LUTMultPar

NA = 24
U = lambda v, n=NA: TwoCmplt(int(v), n, signed=False)


def mkD(C):
  """KM_COEFF_GEN*: D[k] = k*C, k = 0..15, 24-bit unsigned."""
  return [U(k*C) for k in range(16)]


def KM_CMPL20(INVRT, IN):
  """OUT = IN XOR {20{INVRT}} (MXB4: INVRTN=0 selects INN)."""
  return IN ^ U((1 << 20) - 1 if INVRT else 0, 20)


def KM_COEFF_MUX2(SIG, D, fixed):
  """V[4] = D[USIG[18:16]]; V[3..0] = D[USIG[4j+3:4j]] >> (16-4j) (zero-filled, Z[...]).
  fixed: CMPL0 removed, USIG = SIG."""
  USIG = SIG if fixed else KM_CMPL20(int(SIG.slctBts(19, 19)), SIG)
  V = [D[int(USIG.slctBts(4*j + 3, 4*j))] >> (16 - 4*j) for j in range(4)]
  V.append(D[int(USIG.slctBts(18, 16))])
  return V                                     # V[0] .. V[4]


def CSA24_A3(A, B, C):
  """24 full adders; S[23:0], CRY[23:0] (CRY[0] = 0) as used by KM_CS_MULT2."""
  return csA3(A, B, C)


def CSA8S_A2S1EM1(A, B, C, ENBL):
  """8-bit slice: CB = NAND(C, ENBL); SUM = A^B^CB, CRY = maj(A, B, CB)."""
  CB = ~(C & U(0xFF if ENBL else 0, 8)) & U(0xFF, 8)
  return A ^ B ^ CB, (A & B) | (A & CB) | (B & CB)


def CSA24_A2S1E(A, B, C, ENBL, fixed):
  """Three CSA8S_A2S1EM1 slices. As drawn: slice bit i gets C[i+1] (bit 23 gets Z0 = 0), CRY[0] = Z0 = 0,
  i.e. A + B - ENBL*(C >> 1) - 1. fixed: C[23:16], C[15:8], C[7:0], CRY[0] = TI_HI,
  i.e. A + B - ENBL*C (csA2S1)."""
  Cs = C if fixed else (C >> 1) & U((1 << 23) - 1)
  S, K = [], []
  for lo in (0, 8, 16):
    s, k = CSA8S_A2S1EM1(A.slctBts(lo + 7, lo), B.slctBts(lo + 7, lo), Cs.slctBts(lo + 7, lo), ENBL)
    S.append(s); K.append(k)
  SUM = S[2].joinBts(S[1]).joinBts(S[0])
  CRY = K[2].joinBts(K[1]).joinBts(K[0])        # CRY[24:1]
  CRY = (CRY << 1) & U((1 << NA) - 1) | U(1 if fixed else 0)
  return SUM, CRY


def KM_CS_MULT2(SIG, D, fixed):
  V = KM_COEFF_MUX2(SIG, D, fixed)
  S0, C0 = CSA24_A3(V[4], V[3], V[2])
  S1, C1 = CSA24_A3(S0, C0, V[1])
  S2, C2 = CSA24_A3(S1, C1, V[0])
  CC = D[8] if fixed else D[1]                 # CSADDR4 pin C: D[8][23:0] / {Z[15],D[1][22:0]}
  return CSA24_A2S1E(S2, C2, CC, int(SIG.slctBts(19, 19)), fixed)


def KM_COEFF_MULT4(SIG, D, fixed=False):
  """CLA24 (CI = VSS) of the carry-save pair; O = SUM, signed 24-bit."""
  if isinstance(SIG, int):
    SIG = U(SIG & 0xFFFFF, 20)
  S, C = KM_CS_MULT2(SIG, D, fixed)
  return TwoCmplt(int(S + C) & 0xFFFFFF, NA, signed=True)


def kmFixed(C, SIG):
  """The fixed multiplier in algorithm form (no gate structure):
  O = sum_j floor(C*SIG[4j+3:4j] / 2**(16-4j)), j = 0..3,  + C*SIG[18:16]  - 8*C*s[19]."""
  u = SIG & 0x7FFFF
  O = sum((C*((u >> 4*j) & 15)) >> (16 - 4*j) for j in range(4)) + C*(u >> 16)
  O -= 8*C*((SIG >> 19) & 1)
  return TwoCmplt(O, NA, signed=True)


fixSteps = """
KM_COEFF_MUX2.sch : delete CMPL0 (KM_CMPL20) with its labels g23 (SIG[19]) and g25 (USIG[19:0])
                    and its SIG[19:0] input label; rename the five USIG labels to SIG:
                    g110 USIG[18:16], g27 USIG[15:12], g68 USIG[11:8], g45 USIG[7:4], g90 USIG[3:0].
KM_CS_MULT2.sch   : label g53 (CSADDR4 pin C) "Z[15],D[1][22:0]"  ->  "D[8][23:0]".
CSA24_A2S1E.sch    : g17 "Z0,C[23:17]" -> "C[23:16]";  g19 "C[16:9]" -> "C[15:8]";
                    g28 "C[8:1]" -> "C[7:0]";  TILO0 (TI_LO) -> TI_HI (diglib28/sym/TI_HI.sym),
                    so BUF_1 drives CRY[0] = 1.
"""


def chkSim(fn, fixed):
  n = bad = 0
  for ln in open(fn):
    c, s, o = (int(x, 16) for x in ln.split())
    m = int(KM_COEFF_MULT4(s, mkD(c), fixed)) & 0xFFFFFF
    n += 1
    if m != o:
      bad += 1
      if bad <= 5:
        print(f'  mismatch C={c:05x} SIG={s:05x}: netlist {o:06x}, model {m:06x}')
  print(f'{fn}: {n} vectors, {bad} mismatches (fixed={fixed})')
  return bad


def errStudy(N=20000, seed=3):
  """Error of O and of Y = O[23:4] against floor(C*SIG/2**16) and floor(C*SIG/2**20)."""
  random.seed(seed)
  par = LUTMultPar(1)
  res = {}
  for _ in range(N):
    C, sv = random.randrange(1 << 20), random.randrange(-(1 << 19), 1 << 19)
    D = mkD(C)
    for fixed in (False, True):
      O = KM_COEFF_MULT4(sv, D, fixed)
      if fixed:
        assert int(O) == int(kmFixed(C, sv)), 'Error: kmFixed'
        par.setC(C)                            # doc section 5.1: mode split, column cut 16
        assert int(O.slctBts(23, 4, signed=True)) == int(par.multPar(sv, 'split', 16)), \
          'Error: differs from LUTMultPar split, cut 16'
      eO = int(O) - ((C*sv) >> 16)
      eY = int(O.slctBts(23, 4, signed=True)) - ((C*sv) >> 20)
      r = res.setdefault(fixed, ([], []))
      r[0].append(eO); r[1].append(eY)
  for fixed, (eO, eY) in res.items():
    print(f'fixed={fixed!s:5s}  O err min/max {min(eO)}/{max(eO)} mean {sum(eO)/N:.3f};'
          f'  Y err min/max {min(eY)}/{max(eY)}, P(eY!=0) {sum(e != 0 for e in eY)/N:.3f}')


def main():
  for fn, fixed in zip(sys.argv[1:], (False, True)):
    chkSim(fn, fixed)
  errStudy()
  print(fixSteps)


if __name__ == '__main__':
  main()
