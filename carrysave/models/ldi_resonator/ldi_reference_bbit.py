"""LDI resonator with every add, subtract and multiply in B-bit two's complement, outputs included.

Per period (structure of LDI_RSNTR2, docs/designs/ldi_resonator.md), all integers in units of 2^-F output unit, F = B - 20:
    w'  = w  - Q(K*v1 / 2^(B-1))        k = K/2^(B-1), K a B-bit coefficient
    v1' = v1 + Q(K*w' / 2^(B-1))
    XR  = Qout((w + w') / 2)            output: 20-bit integer (drop F fraction bits)
    XQ  = Qout(Q(C*v1 / 2^(B-1)))       c = C/2^(B-1), C = round(sqrt(1 - k^2/4) * 2^(B-1))
Q, Qout: floor (truncation: the bits below are dropped, as the cell does; no rounding hardware exists).
Every sum is wrapped to B bits; wraps are counted. Registers load the whole B-bit sum (nothing dropped there).
Runs B = 20 (like the current cell, without KM_CS_MULT3's extra truncation e = 0..3) and B = 24 for each case.
K: pP = round(2 sin(pi/P) 2^(B-1)); a case of models/ldi_resonator/ldi_rsntr3_model.yaml = round(K28 / 2^(28-B)).
Start (v1, w) = (262144, 0) output units; 262,080 samples after 2 skipped; no plots.
Records out/ldi_allwidth/<case>_B<B>_X.txt (XR, XQ). Doc: docs/designs/ldi_resonator.md, "24-bit arithmetic everywhere".

  vy models/ldi_resonator/ldi_reference_bbit.py p64 p160 half_gain_r65 f160_r65 f20_r65      (about 25 s)
"""
import sys, math
from string import Template
import numpy as np
sys.path.insert(0, 'tools'); sys.path.insert(0, 'models/ldi_resonator')
import ldi_rsntr3_model as L

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
LINE = ('$case  B=$B  K=$K  1/F=$P  wraps=$wr  tone $tone dB  remainder $tot dB  '
        'largest spur $spur dB (SFDR $sfdr dB)  largest within 0.005 cyc/sample of tone $near dB')
cases = {c['name']: c for c in L.CFG['cases']}
NS, SKIP = 262080, 2


def coef(name, B):
  if name[0] == 'p':
    return round(2 * math.sin(math.pi / int(name[1:])) * 2**(B - 1))
  K, KF, *_ = L.coefficients(cases[name])
  return round((K * 256 + KF) / 2**(28 - B))


def run(K, B):
  F, h = B - 20, B - 1
  C = round(math.sqrt(1 - (K / 2**h)**2 / 4) * 2**h)
  wrap = lambda x: ((x + 2**(B - 1)) % 2**B) - 2**(B - 1)
  q = lambda p: p >> h
  qo = lambda x: x >> F
  half = lambda x: x >> 1
  v, w = L.CFG['start']['v1'] << F, L.CFG['start']['w'] << F
  n = NS + SKIP
  XR, XQ = np.empty(n), np.empty(n)
  xr = xq = 0; wr = 0
  for i in range(n):
    XR[i], XQ[i] = xr, xq
    a = w - q(K * v); w2 = wrap(a); wr += a != w2
    xr, xq = qo(half(w + w2)), qo(q(C * v))
    b = v + q(K * w2); v2 = wrap(b); wr += b != v2
    v, w = v2, w2
  return XR[SKIP:], XQ[SKIP:], wr


def measure(z, F0):
  N = len(z); n = np.arange(N)
  amp = lambda f: abs(np.vdot(np.exp(2j * np.pi * f * n), z))
  lo, hi, g = F0 - 2 / N, F0 + 2 / N, (math.sqrt(5) - 1) / 2
  for _ in range(90):
    m1, m2 = hi - g * (hi - lo), lo + g * (hi - lo); lo, hi = (m1, hi) if amp(m1) < amp(m2) else (lo, m2)
  Fm = (lo + hi) / 2; e = np.exp(2j * np.pi * Fm * n); a = np.vdot(e, z) / N
  P = np.abs(np.fft.fft(z - a * e) / N)**2
  k0 = round(Fm * N); d = np.minimum((n - k0) % N, (k0 - n) % N); P[0] = 0; P[(N - k0) % N] = 0
  db = lambda x: 10 * math.log10(x)
  tone = 20 * math.log10(abs(a)); spur = db(P.max())
  return dict(tone=f'{tone:.2f}', tot=f'{db(P.sum()):.2f}', spur=f'{spur:.2f}', sfdr=f'{tone - spur:.1f}',
              near=f'{db(P[d <= round(0.005 * N)].max()):.2f}')


if __name__ == '__main__':
  OUT = L.ROOT / 'out/ldi_allwidth'
  OUT.mkdir(parents=True, exist_ok=True)
  for name in sys.argv[1:]:
    for B in (20, 24):
        K = coef(name, B); k = K / 2**(B - 1); F0 = math.asin(k / 2) / math.pi
        XR, XQ, wr = run(K, B)
        np.savetxt(OUT / f'{name}_B{B}_X.txt', np.column_stack([XR, XQ]), fmt='%d')
        print(setTmplt(LINE, dict(case=f'{name:14s}', B=B, K=K, P=f'{1 / F0:.6f}', wr=wr,
                                  **measure(XR + 1j * XQ, F0))), flush=True)
