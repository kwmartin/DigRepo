"""Check KM_COEFF_GEN7 (SimLib dsp/cmplx/km_coeff_gen7.yml): the coefficient dither (CarrySave
docs/designs/signed_coefficient.md, "Coefficient dither"). Run from the CarrySave root:  vy tools/signed_c/gen7_check.py

  1. FRAC = 0: KM_COEFF_GEN7 gives the same UPD and table C as KM_COEFF_GEN6 in every period (COEFF changing).
  2. For fixed (COEFF, FRAC), 256 refills: at every period where UPD is high, the table holds exactly
     k*(COEFF + DCI_m), k = 0..15, where DCI_m is the carry out of the m-th accumulator step
     (acc <= (acc + FRAC) mod 256, acc = 0 after INIT); and DCI_m = 1 in exactly FRAC of the 256 refills.
Pass: 0 mismatches in both."""
import random, sys
from pathlib import Path
from string import Template
sys.path.insert(0, str(Path.cwd() / 'lib'))
from arch_netlist import Struct   # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
CMPLX = Path('/home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx')
M24 = (1 << 24) - 1
F = 1 << 19
ents = lambda t: [(t >> (24 * k)) & M24 for k in range(16)]
LINE1 = 'FRAC = 0 against KM_COEFF_GEN6: $n periods, $bad mismatches'
LINE2 = ('COEFF $c FRAC $f: $r refills, table mismatches $bad (DCI lag $lag), DCI = 1 in $ones of 256 '
         '(expected $f)')


def check1(g6, g7, n=600):
  random.seed(2)
  seq, bad = [], 0
  for i in range(n):
    c = random.randrange(-F + 2, F - 1) if i % 37 == 0 or i == 0 else c
    seq.append({'COEFF': c & (2 ** 20 - 1), 'INIT': int(i == 0), 'CLK': 0})
  # run_cycles = step chained from the empty state (one Swift run each with CARRYSAVE_SWIFT=1)
  for r6, r7 in zip(g6.run_cycles(seq), g7.run_cycles([{**inp, 'FRAC': 0} for inp in seq])):
    bad += r6['C'] != r7['C'] or r6['UPD'] != r7['UPD']
  print(setTmplt(LINE1, dict(n=n, bad=bad)), flush=True)
  return bad


def check2(g7, c, f, refills=256):
  tabs = []
  for r in g7.run_cycles([{'COEFF': c & (2 ** 20 - 1), 'FRAC': f, 'INIT': int(i == 0), 'CLK': 0}
                          for i in range(16 * (refills + 2) + 1)]):
    if r['UPD']: tabs.append(ents(r['C']))
  acc, dci = 0, []
  for _ in range(len(tabs) + 2):
    dci.append((acc + f) >> 8); acc = (acc + f) & 255
  best = None
  for lag in range(0, 3):                           # which accumulator step the table at UPD-high holds
    bad = 0
    for m, t in enumerate(tabs[2:], 2):
      e = [(k * (c + dci[m - lag])) & M24 for k in range(16)]
      bad += t != e
    if best is None or bad < best[0]: best = (bad, lag)
  # DCI as the circuit made it: 1 where the table at UPD-high is k*(COEFF + 1), counted over 256 refills
  plus1 = [k * (c + 1) & M24 for k in range(16)]
  ones = sum(t == plus1 for t in tabs[2:258]) if f else 0
  print(setTmplt(LINE2, dict(c=c, f=f, r=len(tabs) - 2, bad=best[0], lag=best[1], ones=ones)), flush=True)
  return best[0] + (ones != f)


def main():
  g6, g7 = Struct(CMPLX / 'km_coeff_gen6.yml'), Struct(CMPLX / 'km_coeff_gen7.yml')
  bad = check1(g6, g7)
  for c, f in ((521763, 105), (-193987, 113), (51389, 54), (F - 2, 255), (-F + 1, 1), (12345, 0)):
    bad += check2(g7, c, f)
  print('PASS' if bad == 0 else f'FAIL ({bad})')
  sys.exit(1 if bad else 0)


if __name__ == '__main__':
  main()
