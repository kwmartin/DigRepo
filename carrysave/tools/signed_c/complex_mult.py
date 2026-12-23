# Complex product (a + jb)(c + jd) = (ac - bd) + j(ad + bc) from four narrow-to-wide multipliers
# (arch/km_coeff_mult4_signed.yml), each stopped at its carry-save pair (S3, CY3[23:0]).
# Real: CSA24_A2S1(S_ac, CY_ac, S_bd) then CSA24_A2S1(., ., CY_bd), CLA24.
# Imag: CSA24_A3(S_ad, CY_ad, S_bc) then CSA24_A3(., ., CY_bc), CLA24.  All 24-bit.
import random, sys
sys.path.insert(0, 'tools')
from km_signed_arch import Arch, YML
M = (1 << 24) - 1
sg = lambda v: (v & M) - (1 << 24) if (v >> 23) & 1 else v & M
def csa(a, b, d, sub):
  if sub: d = ~d & M
  return (a ^ b ^ d) & M, ((((a & b) | (a & d) | (b & d)) << 1) | sub) & M
arch = Arch(YML)
def pair(C, S):
  r = arch.run(C, S); return r['S3'] & M, r['CY3'] & M
def cmul(a, b, c, d):
  (s1, k1), (s2, k2) = pair(c, a), pair(d, b)          # ac, bd
  s, k = csa(s1, k1, s2, 1); s, k = csa(s, k, k2, 1); re = sg(s + k)
  (s1, k1), (s2, k2) = pair(d, a), pair(c, b)          # ad, bc
  s, k = csa(s1, k1, s2, 0); s, k = csa(s, k, k2, 0); im = sg(s + k)
  return re, im
random.seed(6)
F = 1 << 19
full = [-F, F - 1, 0, 1, -1]; sym = [-(F - 1), F - 1, 0, 1, -1]
rnd = [tuple(random.randrange(-F + 1, F) for _ in range(4)) for _ in range(20000)]
for label, vals in (('symmetric range +-(2^19-1)', sym), ('full range incl. -2^19', full)):
  cases = [(a, b, c, d) for a in vals for b in vals for c in vals for d in vals] + rnd
  er, ei, ovf = set(), set(), 0
  for a, b, c, d in cases:
    re, im = cmul(a, b, c, d)
    xr, xi = (a*c - b*d) / 2**16, (a*d + b*c) / 2**16      # exact, in O LSBs
    if abs(xr) >= 2**23 or abs(xi) >= 2**23 - 0.5: ovf += 1
    er.add(round(re - xr)); ei.add(round(im - xi))
  print(f'{label}: {len(cases)} cases; error in O LSB: real {min(er)}..{max(er)}, imag {min(ei)}..{max(ei)}; '
        f'cases whose exact result is outside 24-bit range: {ovf}')

# Optional: centre the imaginary error with +3 from the free slots (CY[0] of both CSA24_A3, CLA24 CI = 1).
def cimag3(a, b, c, d):
  (s1, k1), (s2, k2) = pair(d, a), pair(c, b)
  s, k = csa(s1, k1, s2, 0); k |= 1; s, k = csa(s, k, k2, 0); k |= 1
  return sg(s + k + 1)
ei = set()
for a, b, c, d in [(a, b, c, d) for a in sym for b in sym for c in sym for d in sym] + rnd:
  ei.add(round(cimag3(a, b, c, d) - (a*d + b*c) / 2**16))
print(f'imag with +3 from free slots: error in O LSB {min(ei)}..{max(ei)}')
