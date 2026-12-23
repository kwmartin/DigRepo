# LUT multiplier with C and S both 20-bit two's complement.
import random
def w(v, W):                      # wrap to W-bit two's complement
  v &= (1 << W) - 1
  return v - (1 << W) if v >> (W - 1) else v
def csa(a, b, d, Wc):             # sum 24 bits, carry Wc bits
  return w(a ^ b ^ d, 24), w(((a & b) | (a & d) | (b & d)) << 1, Wc)
random.seed(1)
ext = [-(1 << 19), (1 << 19) - 1, -1, 1, 0]
cases = [(C, S) for C in ext for S in ext] + \
        [(random.randrange(-(1 << 19), 1 << 19), random.randrange(-(1 << 19), 1 << 19)) for _ in range(200000)]
bad = {'resolved': 0, 'cs24': 0, 'cs25': 0}; lutmax = 0
for C, S in cases:
  LUT = [w(k * C, 24) for k in range(16)]
  assert all(LUT[k] == k * C for k in range(16))          # 24 bits hold 15*C exactly
  nib = [(S >> (4 * j)) & 15 for j in range(4)]
  top3, s19 = (S >> 16) & 7, (S >> 19) & 1
  ref = (C * S) >> 16                                      # floor(C*S / 2^16)
  # resolved accumulator (CPA every step), split top nibble
  acc = LUT[nib[0]]
  for j in range(1, 4): acc = w((acc >> 4) + LUT[nib[j]], 24)
  acc = w((acc >> 4) + LUT[top3] - LUT[8 * s19], 24)
  bad['resolved'] += acc != ref
  # carry-save accumulator, steps 1-4 only, carry vector 24 or 25 bits
  ref4 = (C * (S & 0xFFFF)) >> 12
  for Wc in (24, 25):
    s, c = LUT[nib[0]], 0
    for j in range(1, 4): s, c = csa(s >> 4, c >> 4, LUT[nib[j]], Wc)
    err = (s + c) - ref4                 # carry-save truncation gives -3..0
    bad['cs%d' % Wc] += not (-3 <= err <= 0)
print(len(cases), 'cases; failures:', bad)
