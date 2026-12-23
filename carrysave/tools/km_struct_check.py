"""Check the structural cell files (SimLib dsp/km_signed/*.yml, plan signed-cmplx-schematic-gen step 3)
against the checked architecture netlists arch/km_coeff_mult4_signed.yml and arch/km_complex_mult_signed.yml.

  vy tools/km_struct_check.py            # all checks (minutes: run in the background)
  vy tools/km_struct_check.py --quick    # 1/100 of the random cases

Each check must give 0 mismatches:
  CSA16_A3       gate-level structure (EXOR_3X1, AB_AC_BC arrays) = its model csa_a3, 20,000 random vectors
  KM_COEFF_MUX3  V0..V4 = the table entries selected by the nibbles of SIG, 20,000 random (table, SIG)
  KM_COEFF_GEN5  D[k] = k*COEF exactly, the corners and 20,000 random COEF in +-(2^19 - 1)
  KM_COEFF_MULT5 O = O of the netlist, on the netlist checker's 200,042 cases
  KM_CMPLX_MULT4 with two KM_COEFF_GEN5: OR = RE, OQ = IM of the complex netlist, flags, its 20,625 cases
"""
import argparse, random, sys
from pathlib import Path
from string import Template
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'lib'))
from arch_netlist import Arch, Struct   # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
CELLS = Path('/home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/km_signed')
F = 1 << 19
M24 = (1 << 24) - 1
LINE = '$name: $n cases, $bad mismatches'
table = lambda C: sum(((k * C) & M24) << (24 * k) for k in range(16))
flag = lambda o: ((o >> 23) ^ (o >> 22)) & 1


def report(name, n, bad):
  print(setTmplt(LINE, dict(name=name, n=f'{n:,}', bad=bad)), flush=True)
  return bad


def main():
  ap = argparse.ArgumentParser()
  ap.add_argument('--quick', action='store_true')
  q = ap.parse_args().quick
  nr = 200 if q else 20000
  random.seed(11)
  bad = 0

  csa = Struct(CELLS / 'csa16_a3.yml', use_models=False)
  m = 0
  for _ in range(nr):
    a, b, c = (random.randrange(1 << 16) for _ in range(3))
    r = csa.run(a, b, c)
    s = a ^ b ^ c; s |= ((s >> 15) & 1) << 16
    m += r['SUM'] != s or r['CRY'] != (((a & b) | (a & c) | (b & c)) << 1)
  bad += report('CSA16_A3 (gates vs model)', nr, m)

  mux = Struct(CELLS / 'km_coeff_mux3.yml')
  m = 0
  for _ in range(nr):
    D = random.getrandbits(384); S = random.randrange(1 << 20)
    e = lambda k: (D >> (24 * k)) & M24
    r = mux.run(SIG=S, D=D)
    m += (r['V0'] != e(S & 15) >> 16 or r['V1'] != e((S >> 4) & 15) >> 12 or r['V2'] != e((S >> 8) & 15) >> 8
          or r['V3'] != e((S >> 12) & 15) >> 4 or r['V4'] != e((S >> 16) & 7))
  bad += report('KM_COEFF_MUX3', nr, m)

  gen = Struct(CELLS / 'km_coeff_gen5.yml')
  cs = [-F + 1, F - 1, 0, 1, -1] + [random.randrange(-F + 1, F) for _ in range(nr)]
  m = sum(gen.run(COEF=C, UPD=0, INIT=0, CLK=0)['D'] != table(C) for C in cs)
  bad += report('KM_COEFF_GEN5', len(cs), m)

  # single product: the cases of tools/km_signed_arch.py check() (seed 5)
  arch = Arch(ROOT / 'arch' / 'km_coeff_mult4_signed.yml')
  mult = Struct(CELLS / 'km_coeff_mult5.yml')
  random.seed(5)
  ext = [-(1 << 19), (1 << 19) - 1, -3, -1, 0, 1, 3]
  cases = [(c, s) for c in ext[1:] for s in ext] + [(random.randrange(-F + 1, F), random.randrange(-F, F))
                                                    for _ in range(200000 // (100 if q else 1))]
  m = 0
  for C, S in cases:
    r = mult.run(SIG=S, D=table(C))
    m += r['O'] != arch.run(C, S)['O'] & M24
  bad += report('KM_COEFF_MULT5 vs netlist', len(cases), m)

  # complex: the cases of tools/km_complex_arch.py check() (seed 6), tables from KM_COEFF_GEN5
  carch = Arch(ROOT / 'arch' / 'km_complex_mult_signed.yml')
  cm = Struct(CELLS / 'km_cmplx_mult4.yml')
  random.seed(6)
  sym = [-(F - 1), F - 1, 0, 1, -1]
  cases = [(a, b, c, d) for a in sym for b in sym for c in sym for d in sym]
  cases += [tuple(random.randrange(-F + 1, F) for _ in range(4)) for _ in range(20000 // (100 if q else 1))]
  m = 0
  for a, b, c, d in cases:
    tc, td = (gen.run(COEF=x, UPD=0, INIT=0, CLK=0)['D'] for x in (c, d))
    r, x = cm.run(XR=a, XQ=b, RC=tc, QC=td), carch.run(a, b, c, d)
    m += (r['OR'] != x['RE'] & M24 or r['OQ'] != x['IM'] & M24
          or r['OVFR'] != flag(r['OR']) or r['OVFQ'] != flag(r['OQ']))
  bad += report('KM_CMPLX_MULT4 + 2 KM_COEFF_GEN5 vs netlist', len(cases), m)
  sys.exit(1 if bad else 0)


if __name__ == '__main__':
  main()
