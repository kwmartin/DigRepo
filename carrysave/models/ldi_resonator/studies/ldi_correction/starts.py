"""Close-in spurs of LDI_RSNTR3 cases over five start states (docs/designs/ldi_resonator.md, "Correction word").

  vy models/ldi_resonator/studies/ldi_correction/starts.py CASE ...      (CarrySave root; cases from models/ldi_resonator/ldi_rsntr3_model.yaml)

For each case and start state (v1, w): the fast bit-exact model of models/ldi_resonator/ldi_rsntr3_model.py (correction word, dither and
rounding constants as the case sets them), N = 262,144 samples of XR + jXQ; the tone fitted at the frequency that
maximizes it (golden-section search within ±2 bins of the case's F), subtracted, the remainder's FFT with the DC and
image bins removed. Prints, per start state: SFDR (tone / largest remaining bin, dB), SNR (tone power / remainder
power, dB), near-tone (largest bin within ±64 bins of the tone, dB re 1 LSB).
"""
import sys, math
from string import Template
import numpy as np
sys.path.insert(0, 'tools'); sys.path.insert(0, 'models/ldi_resonator'); sys.path.insert(0, 'lib')
import ldi_rsntr3_model as L

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
LINE = '$name  SFDR $sfdr  SNR $snr  near-tone $near'
N = 262144
STARTS = [(262144, 0), (262000, 120), (261000, 5000), (250000, -7000), (200000, 0)]
cases = {c['name']: c for c in L.CFG['cases']}


def figs(XR, XQ, F0):
  z = (XR[2:2 + N] + 1j * XQ[2:2 + N]).astype(complex); n = np.arange(N)
  amp = lambda f: abs(np.vdot(np.exp(2j * np.pi * f * n), z))
  lo, hi, g = F0 - 2 / N, F0 + 2 / N, (math.sqrt(5) - 1) / 2
  for _ in range(90):
    m1, m2 = hi - g * (hi - lo), lo + g * (hi - lo); lo, hi = (m1, hi) if amp(m1) < amp(m2) else (lo, m2)
  F = (lo + hi) / 2; e = np.exp(2j * np.pi * F * n); a = np.vdot(e, z) / N; r = z - a * e
  R = np.abs(np.fft.fft(r) / N); k0 = round(F * N); R[0] = 0; R[(N - k0) % N] = 0   # without DC and image
  near = max(R[(k0 + q) % N] for q in range(-64, 65) if q)
  return 20 * math.log10(abs(a) / R.max()), 10 * math.log10(abs(a)**2 / np.mean(abs(r)**2)), 20 * math.log10(near)


for name in sys.argv[1:]:
  cs = cases[name]
  K, KF, C, CF, F = L.coefficients(cs)
  rnd, corr, pd = cs.get('round') or [0, 0], cs.get('corr'), cs.get('pdither')
  m = L.Model(L.Tables(K, 0 if corr or pd else KF), L.Tables(C, CF), rnd[0], rnd[1], corr, KF, pd,
              L.Tables(K + 1, 0) if pd == 'table' else None)
  o = np.array([figs(*m.run(N + 2, v, w, L.PRE + 1)[2:], F) for v, w in STARTS])
  fmt = lambda col: ' '.join(f'{x:5.1f}' for x in col)
  print(setTmplt(LINE, dict(name=f'{name:16s}', sfdr=fmt(o[:, 0]), snr=fmt(o[:, 1]), near=fmt(o[:, 2]))), flush=True)
