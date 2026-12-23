"""Scratch: are the close-in differences between dither cases robust over start states? (tone fit at the measured F)"""
import sys, math
import numpy as np
sys.path.insert(0, 'tools'); sys.path.insert(0, 'models/ldi_resonator'); sys.path.insert(0, 'lib')
import ldi_rsntr3_model as L
N = 262144
cases = {c['name']: c for c in L.CFG['cases']}


def figs(XR, XQ):
  z = (XR[2:2 + N] + 1j * XQ[2:2 + N]).astype(complex); n = np.arange(N)
  amp = lambda f: abs(np.vdot(np.exp(2j * np.pi * f * n), z))
  lo, hi, g = 0.01568 - 1e-5, 0.01569 + 1e-5, (math.sqrt(5) - 1) / 2
  for _ in range(90):
    m1, m2 = hi - g * (hi - lo), lo + g * (hi - lo); lo, hi = (m1, hi) if amp(m1) < amp(m2) else (lo, m2)
  F = (lo + hi) / 2; e = np.exp(2j * np.pi * F * n); a = np.vdot(e, z) / N; r = z - a * e
  R = np.abs(np.fft.fft(r) / N); k0 = round(F * N); R[0] = 0; R[(N - k0) % N] = 0   # without DC and image
  near = max(R[(k0 + q) % N] for q in range(-64, 65) if q)
  return 20 * math.log10(abs(a) / R.max()), 10 * math.log10(abs(a)**2 / np.mean(abs(r)**2)), 20 * math.log10(near)


starts = [(262144, 0), (262000, 120), (261000, 5000), (250000, -7000), (200000, 0)]
for name in ('none', 'loop', 'loop_half'):
  K, KF, C, CF, F = L.coefficients(cases[name]); m = L.Model(L.Tables(K, KF), L.Tables(C, CF))
  out = []
  for v, w in starts:
    V, W, XR, XQ = m.run(N + 2, v, w, 18); out.append(figs(XR, XQ))
  o = np.array(out)
  print(f'{name:10s} SFDR (no DC, image) {np.round(o[:, 0], 1)}  SNR {np.round(o[:, 1], 1)}  near-tone (±64 bins) dB {np.round(o[:, 2], 1)}')
