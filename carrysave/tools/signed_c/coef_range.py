# Input range of the complex multiplier arch/km_complex_mult_signed.yml (decision 2026-11-27):
# the coefficient software keeps c and d within +-(2^19 - 1); the signals a and b use the full
# 20-bit range, -2^19 included. Checks that no output then wraps, and shows why two MSBs of IM
# cannot detect the one overflow that exists when c = d = -2^19 is allowed.
#   vy tools/signed_c/coef_range.py          (from the project root)
import random, sys
sys.path.insert(0, 'tools')
from km_complex_arch import Arch, YML, exact
A = Arch(YML)
F = 1 << 19
full = [-F, F - 1, -F + 1, 0, 1, -1]          # signal corners, -2^19 included
sym = [-F + 1, F - 1, 0, 1, -1]               # coefficient corners, +-(2^19 - 1)
random.seed(7)
cases = [(a, b, c, d) for a in full for b in full for c in sym for d in sym]
cases += [(random.randrange(-F, F), random.randrange(-F, F), random.randrange(-F + 1, F),
           random.randrange(-F + 1, F)) for _ in range(2000)]
er, ei, wrap = set(), set(), 0
for q in cases:
  r, x = A.run(*q), exact(*q)
  e_re, e_im = r['RE'] - x['RE'], r['IM'] - x['IM']
  er.add(e_re); ei.add(e_im); wrap += abs(e_re) > 8 or abs(e_im) > 8
print(f'a, b full range; c, d within +-(2^19-1): {len(cases)} cases, {wrap} wrapped; '
      f'error in O LSB: RE {min(er):+.3f}..{max(er):+.3f}, IM {min(ei):+.3f}..{max(ei):+.3f}')
assert wrap == 0 and -4 < min(er) and max(er) < 4 and -8 < min(ei) and max(ei) <= 0   # derived bounds, not rounded

# All four inputs full range: the one overflow, and the most negative valid IM.
allf = [(a, b, c, d) for a in full for b in full for c in full for d in full]
ovf = [q for q in allf if exact(*q)['IM'] >= 2**23]
ok = [A.run(*q)['IM'] for q in allf if exact(*q)['IM'] < 2**23]
print(f'all inputs full range ({len(allf)} cases): overflow only for {ovf}, IM = {A.run(*ovf[0])["IM"]} '
      f'(bits 23:22 = 10); most negative valid IM = -2^23 + {min(ok) + 2**23} (bits 23:22 also 10)')
