"""Scratch: predict the image (-F) and DC lines of XR + jXQ of LDI_RSNTR3 from the design values, and compare with a
joint least-squares fit (tone, image, DC) of the record results/ldi_dither/none_X.txt (KCOEF 51652, CCOEF 523652)."""
import cmath, math
import numpy as np

K, C = 51652, 523652
x = np.loadtxt('results/ldi_dither/none_X.txt'); z = x[:, 0] + 1j * x[:, 1]; N = len(z); n = np.arange(N)
k = K / 2**19
F_formula = 2 * math.asin(k / 2) / (2 * math.pi)
# measured frequency: largest fitted tone
amp = lambda f: abs(np.vdot(np.exp(2j * np.pi * f * n), z))
lo, hi, g = F_formula - 2 / N, F_formula + 2 / N, (math.sqrt(5) - 1) / 2
for _ in range(90):
  m1, m2 = hi - g * (hi - lo), lo + g * (hi - lo); lo, hi = (m1, hi) if amp(m1) < amp(m2) else (lo, m2)
F = (lo + hi) / 2
e = np.exp(2j * np.pi * F * n)
B = np.column_stack([e, np.conj(e), np.ones(N)])
(a, b, d), *_ = np.linalg.lstsq(B, z, rcond=None)
pol = lambda v: f'{abs(v):.4f} at {math.degrees(cmath.phase(v)):+.2f} deg ({v.real:+.4f} {v.imag:+.4f}j)'
print(f'F: formula {F_formula:.12f}, measured {F:.12f} cycles/sample')
print('fit  tone :', pol(a))
print('fit  image:', pol(b), f'= {20*math.log10(abs(b)/abs(a)):.2f} dBc')
print('fit  DC   :', pol(d))
# image prediction: XR = R cos(th), XQ = (1 + eps) R sin(th)  ->  z = (1 + eps/2) R e^{j th} - (eps/2) R e^{-j th}
c_exact = math.sqrt(1 - (K / 2**20)**2)        # XR's amplitude / v1's amplitude (exact quadrature output z)
eps = (C / 2**19) / c_exact - 1                 # XQ = (C/2^19) v1: its amplitude relative to XR's
b_pred = -(eps / 2) * np.conj(a) * abs(a) / abs(a) / (1 + eps / 2)
print(f'pred image: eps = CCOEF/2^19 / c - 1 = {C / 2**19:.9f} / {c_exact:.9f} - 1 = {eps:.3e};',
      pol(b_pred), f'= {20*math.log10(abs(b_pred)/abs(a)):.2f} dBc')
# DC prediction: centre of the orbit from the mean rounding errors (docs/designs/ldi_resonator.md), each predicted a priori:
# floor of O to Y = O[22:3] loses O[2:0]: mean 3.5/8 = 0.4375 Y LSB; KM_CS_MULT3's four shifted rows (16, 12, 8, 4 bits)
# each lose their fraction, mean (1 - 2^-s)/2 O LSB, except when the nibble selects D[0] = 0 (1 in 16).
rows = sum((1 - 2**-s) / 2 for s in (16, 12, 8, 4)) * 15 / 16
e_v = -(3.5 + rows) / 8
e_w = e_v - k                                  # MLT1 multiplies ~v1 = -v1 - 1: -k more
v1c, wc = e_w / k, -e_v / k
print(f'pred mean rounding: e_v = -(3.5 + {rows:.3f})/8 = {e_v:.4f}, e_w = e_v - k = {e_w:.4f} Y LSB')
print(f'pred centre (v1, w) = (e_w/k, -e_v/k) = ({v1c:.2f}, {wc:.2f});  XQ mean ~ c*v1 + e_v = {c_exact*v1c + e_v:.2f}')
