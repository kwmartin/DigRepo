# KM_COEFF_MULT4 structure (doc section 8.1) with C and SIG both signed 20-bit.
# V[j] = D[SIG[4j+3:4j]] >> (16-4j), j=0..3; V4 = D[SIG[18:16]];
# chain of three CSA24_A3, then CSA24_A2S1E (- SIG[19]*8C), then CLA24. All 24-bit.
import random
M = (1 << 24) - 1
def sgn(v): v &= M; return v - (1 << 24) if v >> 23 else v
def csa(a, b, d): return (a ^ b ^ d) & M, (((a & b) | (a & d) | (b & d)) << 1) & M
def run(C, SIG, signfill):
  D = [(k * C) & M for k in range(16)]                       # 24-bit table entries
  def shr(v, n):                                             # V[j]: right shift by n
    return (sgn(v) >> n) & M if signfill else v >> n         # sign copies / zero fill
  u = SIG & 0xFFFFF
  V = [shr(D[(u >> 4*j) & 15], 16 - 4*j) for j in range(4)] + [D[(u >> 16) & 7]]
  s, c = csa(V[4], V[3], V[2]); s, c = csa(s, c, V[1]); s, c = csa(s, c, V[0])
  e = (u >> 19) & 1                                          # CSA24_A2S1E: A + B - e*D[8]
  s, c = csa(s, c, (~(D[8] if e else 0)) & M); c |= 1        # inverted input, CRY[0] = 1
  return sgn(s + c)                                          # CLA24, CI = 0
random.seed(2)
ext = [-(1 << 19), (1 << 19) - 1, -1, 1, 0, 3, -3]
cases = [(C, S) for C in ext for S in ext] + [(random.randrange(-(1 << 19), 1 << 19),
         random.randrange(-(1 << 19), 1 << 19)) for _ in range(200000)]
for fill in (False, True):
  bad = errs = 0
  for C, S in cases:
    err = run(C, S, fill) - ((C * S) >> 16)                  # vs floor(C*SIG/2^16)
    errs |= 1 << (err + 8) if -8 <= err <= 8 else 0
    bad += not (-3 <= err <= 0)
  print('sign copies' if fill else 'zero fill  ', ': %d cases, %d outside -3..0' % (len(cases), bad))
