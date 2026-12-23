# Narrow-to-wide chain: CSA16(V0,V1,V2) -> CSA20(.,.,V3) -> CSA24(.,.,V4) -> CSA24_A2S1E -> CLA24.
# Each CSA of width w keeps its carry out (carry vector w+1 bits); the next stage sign-extends
# s from bit w-1 and c from bit w.  C and SIG signed 20-bit.
import random
def m(v, w): return v & ((1 << w) - 1)
def sx(v, frm, to):                       # sign-extend a frm-bit field to `to` bits
  v = m(v, frm); return m(v - (1 << frm) if v >> (frm - 1) else v, to)
def csa(a, b, d, w):                      # w-bit inputs -> s (w bits), c (w+1 bits)
  return m(a ^ b ^ d, w), m(((a & b) | (a & d) | (b & d)) << 1, w + 1)
def run(C, SIG):
  D = [m(k * C, 24) for k in range(16)]
  u = SIG & 0xFFFFF
  V = [D[(u >> 4*j) & 15] >> (16 - 4*j) for j in range(4)] + [D[(u >> 16) & 7]]
  # Vj keeps 8+4j bits (sign at bit 7+4j); V4 keeps 24
  s, c = csa(sx(V[0], 8, 16), sx(V[1], 12, 16), V[2], 16)        # 8 + 4 copies
  s, c = csa(sx(s, 16, 20), sx(c, 17, 20), V[3], 20)             # 4 + 3 copies
  s, c = csa(sx(s, 20, 24), sx(c, 21, 24), V[4], 24)             # 4 + 3 copies
  e = (u >> 19) & 1
  s, c = csa(s, m(c, 24), m(~(D[8] if e else 0), 24), 24); c = m(c, 24) | 1   # CSA24_A2S1E
  o = m(s + c, 24)                                               # CLA24
  return o - (1 << 24) if o >> 23 else o
random.seed(4)
ext = [-(1 << 19), (1 << 19) - 1, -3, -1, 0, 1, 3]
cases = [(C, S) for C in ext for S in ext] + [(random.randrange(-(1 << 19), 1 << 19),
         random.randrange(-(1 << 19), 1 << 19)) for _ in range(200000)]
bad = sum(not (-3 <= run(C, S) - ((C * S) >> 16) <= 0) for C, S in cases)
print('%d cases, %d outside -3..0' % (len(cases), bad))
