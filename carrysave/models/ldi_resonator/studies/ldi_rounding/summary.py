"""Scratch: compare the rounding variants: update biases, orbit centre, DC, tone fit, near-tone bins, amplitude."""
import numpy as np
from math import asin, pi
from pathlib import Path
here = Path('results/ldi_rounding')   # its YAML copies and .npz records stay with the results
K = 51652; k = K / 2**19; N = 16384; F = 2 * asin(K / 2**20) / (2 * pi)
n = np.arange(N); e = np.exp(2j * pi * F * n); k0 = round(F * N)
ref = np.loadtxt('out/analysis/tst_ldi_rsntr3/X.txt')
db = lambda v: 20 * np.log10(abs(v) + 1e-30)
print('variant | e_w | e_v | centre v1, w | XR, XQ mean | DC dB | tone dB | image dBc | near-tone max dB (bins k0-4..k0+4) | SFDR | SNR | |z| range (LSB)')
for name in ('r0', 'r4', 'r5', 'r65'):
  d = np.load(here / f'{name}.npz'); v1, w, XR, XQ = (d[x][2:2 + N].astype(float) for x in ('O0_', 'O1_', 'XR', 'XQ'))
  if name == 'r0':
    print('r0 equals the iVerilog record:', np.array_equal(np.column_stack([XR, XQ]), ref))
  i = np.arange(N - 1)
  bw = (w[i + 1] - w[i] + k * v1[i]).mean(); bv = (v1[i + 1] - v1[i] - k * w[i + 1]).mean()
  z = XR + 1j * XQ; a = np.vdot(e, z) / N; r = z - a * e; R = np.fft.fft(r) / N
  near = max(abs(R[q]) for q in range(k0 - 4, k0 + 5) if q != k0)
  big = np.abs(R).max(); snr = 10 * np.log10(abs(a)**2 / np.mean(abs(r)**2))
  print(f'{name} | {bw:+.3f} | {bv:+.3f} | {v1.mean():+.2f}, {w.mean():+.2f} | {XR.mean():+.2f}, {XQ.mean():+.2f} | {db(R[0]):.1f} | '
        f'{db(a):.2f} | {db(R[N - k0]) - db(a):.1f} | {db(near):.1f} | {db(a) - db(big):.1f} | {snr:.1f} | '
        f'{np.abs(z).min():.0f}..{np.abs(z).max():.0f}')
