"""Float64 reference of the LDI resonator LDI_RSNTR3 (docs/designs/ldi_resonator.md, "Float reference"), for comparison with the
bit-accurate cases of models/ldi_resonator/ldi_rsntr3_model.py.

  vy models/ldi_resonator/ldi_reference_float.py [--fx N,... (designer, 2026-12-02): instead of the float loop, every add, subtract and multiply in the loop in 24-bit
two's complement: v1, w are 24-bit integers in units of 2^-N output LSB (start 262144*2^N); the coefficient is 24 bits,
k = K24/2^23; each product k*x is exact in float64 (at most 47 bits) and rounded to the nearest integer (floor(p + 0.5));
every sum wraps to 24 bits (wraps are counted). XR, XQ are computed in float64 from the integer state and scaled by
2^-N. Records <case>_fx24f<N>_X.txt (outputs unrounded) and <case>_fx24f<N>q_X.txt (outputs rounded to integers).
K24: for a case of models/ldi_resonator/ldi_rsntr3_model.yaml, round(K28/16), K28 = KCOEF*256 + KFRAC; for a case named pP (e.g. p64),
round(2*sin(pi/P)*2^23), the 24-bit coefficient nearest to exactly P periods per cycle, and the record is the largest
whole number of P-sample periods within fft_n samples.
--n N (designer, 2026-12-02): every record has N samples instead (e.g. 262080 = 4095*64 = 1638*160, the same FFT
length for p64 and p160).

The loop of the cell without any rounding, in IEEE double precision, with the case's coefficient as a real number:
k = K28/2^27 (KCOEF + KFRAC/256 over 2^19), c = sqrt(1 - k^2/4):
    w' = w - k*v1,   v1' = v1 + k*w',   XR = (w + w')/2,   XQ = c*v1     (XR, XQ one period behind, as in the cell)
from (v1, w) = (262144, 0). Two records of fft_n samples (after skip), as models/ldi_resonator/ldi_rsntr3_model.py writes them:
    <case>_float_X.txt    XR, XQ unrounded;
    <case>_floatq_X.txt   XR, XQ rounded to the nearest integer (output quantization only).
For each: the tone fitted at the maximizing frequency, removed; the remainder's power (DC and image bins removed) in
total, within +-4 and +-64 bins of the tone, and beyond +-1000 bins; the plot by lib/anal_functs.py (out/ldi_dither/).
"""
import sys, math, subprocess
from string import Template
import numpy as np
sys.path.insert(0, 'tools'); sys.path.insert(0, 'models/ldi_resonator'); sys.path.insert(0, 'lib')
import ldi_rsntr3_model as L

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
LINE = '$name  F $F  tone $tone dB  remainder $tot dB  within 4: $p4 %  within 64: $p64 %  beyond 1000: $far dB'
OUT = L.ROOT / L.CFG['paths']['out']
cases = {c['name']: c for c in L.CFG['cases']}


def run(k, c, n):
  v, w = float(L.CFG['start']['v1']), float(L.CFG['start']['w'])
  XR, XQ = np.empty(n), np.empty(n)
  xr = xq = 0.0
  for i in range(n):
    XR[i], XQ[i] = xr, xq
    w2 = w - k * v
    xr, xq = (w + w2) / 2, c * v
    v, w = v + k * w2, w2
  return XR, XQ


def wrap24(x):
  return ((x + 2**23) % 2**24) - 2**23


def run_fx(k, c, n, N):
  """Loop in ideal 24-bit two's complement, N fraction bits; outputs in float64, in output LSB."""
  v, w = int(L.CFG['start']['v1']) << N, int(L.CFG['start']['w']) << N
  XR, XQ = np.empty(n), np.empty(n)
  xr = xq = 0.0; s = 2.0**-N; wraps = 0
  for i in range(n):
    XR[i], XQ[i] = xr, xq
    w2 = wrap24(w - math.floor(k * v + 0.5))
    xr, xq = (w + w2) / 2 * s, c * v * s
    v2 = wrap24(v + math.floor(k * w2 + 0.5))
    wraps += (w2 != w - math.floor(k * v + 0.5)) + (v2 != v + math.floor(k * w2 + 0.5))
    v, w = v2, w2
  return XR, XQ, wraps


def breakdown(z, F0):
  N = len(z); n = np.arange(N)
  amp = lambda f: abs(np.vdot(np.exp(2j * np.pi * f * n), z))
  lo, hi, g = F0 - 2 / N, F0 + 2 / N, (math.sqrt(5) - 1) / 2
  for _ in range(90):
    m1, m2 = hi - g * (hi - lo), lo + g * (hi - lo); lo, hi = (m1, hi) if amp(m1) < amp(m2) else (lo, m2)
  F = (lo + hi) / 2; e = np.exp(2j * np.pi * F * n); a = np.vdot(e, z) / N
  P = np.abs(np.fft.fft(z - a * e) / N)**2
  k0 = round(F * N); d = np.minimum((n - k0) % N, (k0 - n) % N); P[0] = 0; P[(N - k0) % N] = 0
  tot = P.sum()
  return F, a, dict(F=f'{F:.12f}', tone=f'{20 * math.log10(abs(a)):.2f}', tot=f'{10 * math.log10(tot):.2f}',
                    p4=f'{100 * P[d <= 4].sum() / tot:.1f}', p64=f'{100 * P[d <= 64].sum() / tot:.1f}',
                    far=f'{10 * math.log10(P[d > 1000].sum()):.2f}')


args = sys.argv[1:]
fx = nfix = None
while args and args[0] in ('--fx', '--n'):
  if args[0] == '--fx': fx = [int(t) for t in args[1].split(',')]
  else: nfix = int(args[1])
  args = args[2:]
for name in args:
  sk, nf = L.CFG['skip'], L.CFG['fft_n']
  if name[0] == 'p' and name[1:].isdigit():
    P = int(name[1:]); K24 = round(2 * math.sin(math.pi / P) * 2**23); nf = nf // P * P
  else:
    K, KF, C, CF, F = L.coefficients(cases[name]); K24 = round((K * 256 + KF) / 16)
  if fx is None:
    k = (K * 256 + KF) / 2**27
  else:
    k = K24 / 2**23; F = math.asin(k / 2) / math.pi
    if nfix: nf = nfix
    print(f'{name}: K24 = {K24}, k = {k:.10f}, F = {F:.12f} (1/F = {1 / F:.6f}), {nf} samples', flush=True)
  c = math.sqrt(1 - k * k / 4)
  runs = []
  if fx is None:
    runs.append(('float', run(k, c, nf + sk)))
  else:
    for N in fx:
      XR, XQ, wraps = run_fx(k, c, nf + sk, N)
      print(f'{name}_fx24f{N}: {wraps} wraps', flush=True)
      runs.append((f'fx24f{N}', (XR, XQ)))
  for base, (XR, XQ) in runs:
    for tag, xr, xq, fmt in ((base, XR[sk:], XQ[sk:], '%.9f'), (base + 'q', np.rint(XR[sk:]), np.rint(XQ[sk:]), '%d')):
      lab = f'{name}_{tag}'
      txt = OUT / f'{lab}_X.txt'
      np.savetxt(txt, np.column_stack([xr, xq]), fmt=fmt)
      Fm, _, r = breakdown(xr + 1j * xq, F)
      print(setTmplt(LINE, dict(name=f'{lab:22s}', **r)), flush=True)
      subprocess.run([L.CFG['paths']['python'], str(L.ROOT / 'lib/anal_functs.py'), '--freq', repr(Fm), '--report',
                      str(OUT / f'{lab}_fit.yml'), '--png', str(OUT / f'{lab}.png'), '--no-show']
                     + [str(o) for o in L.CFG['anal_functs']] + [str(txt)], check=True, stdout=subprocess.DEVNULL)
