"""Structural run of the resonator with coefficient dither, CMPLX_RSNTR2 (SimLib dsp/cmplx/cmplx_rsntr2.yml), against
CMPLX_RSNTR1 (no dither), as in the bench: INITK in period 0, INIT in period 17 (loads XR0 = 262144, XQ0 = 0), then
N free-running periods. c28 = round(cos(2 pi/P) 2^27), d28 = round(sin(2 pi/P) 2^27); CMPLX_RSNTR2 gets
RCOEF = c28 >> 8, RFRAC = c28 & 255 (likewise d); CMPLX_RSNTR1 gets RCOEF = floor(cos(2 pi/P) 2^19) (= c28 >> 8).
Prints |X| - 262144 (mean over one rotation) at checkpoints.
  vy tools/signed_c/rsntr2_run.py N P [P ...]        (from the CarrySave root)"""
import math, sys
from pathlib import Path
from string import Template
sys.path.insert(0, str(Path.cwd() / 'lib'))
from arch_netlist import Struct   # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
CMPLX = Path('/home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx')
M20 = (1 << 20) - 1
LINE = '$cell P $P: RCOEF $rc RFRAC $rf QCOEF $qc QFRAC $qf; |X| - 262144 at $cps: $vals'


def run(cell, P, N, dither):
  s = Struct(CMPLX / f'{cell.lower()}.yml')
  c28, d28 = round(math.cos(2 * math.pi / P) * 2 ** 27), round(math.sin(2 * math.pi / P) * 2 ** 27)
  fx = {'RCOEF': (c28 >> 8) & M20, 'QCOEF': (d28 >> 8) & M20, 'XR0': 262144, 'XQ0': 0, 'CLK': 0}
  if dither: fx.update(RFRAC=c28 & 255, QFRAC=d28 & 255)
  seq = [{**fx, 'INITK': 1}] + [dict(fx) for _ in range(16)] + [{**fx, 'INIT': 1}] + [dict(fx) for _ in range(N)]
  mags = []
  for i, r in enumerate(s.run_cycles(seq, save=['XR', 'XQ'])):      # one Swift run with CARRYSAVE_SWIFT=1
    if i > 18: mags.append(math.hypot(s.signed(r, 'XR'), s.signed(r, 'XQ')))
  w = int(abs(P)) + 1
  cps = [n for n in (N // 8, N // 4, N // 2, N) if n >= w]
  win = lambda n: mags[max(0, n - w):n]
  vals = ' '.join(f'{sum(win(n)) / len(win(n)) - 262144:+7.1f}' for n in cps)
  print(setTmplt(LINE, dict(cell=cell, P=P, rc=c28 >> 8, rf=(c28 & 255) if dither else '-', qc=d28 >> 8,
                            qf=(d28 & 255) if dither else '-', cps='/'.join(map(str, cps)), vals=vals)), flush=True)


if __name__ == '__main__':
  N = int(sys.argv[1])
  for P in (float(p) for p in sys.argv[2:]):
    run('CMPLX_RSNTR1', P, N, False)
    run('CMPLX_RSNTR2', P, N, True)
