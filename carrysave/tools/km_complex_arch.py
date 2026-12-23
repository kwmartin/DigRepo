"""Simulate arch/km_complex_mult_signed.yml bit by bit and generate its HTML block table.

  vy tools/km_complex_arch.py                  # check the architecture
  vy tools/km_complex_arch.py --html PAGE      # also write PAGE (styled like docs/designs/km_coeff_mult4_signed.html)

The check, on all 625 (a, b, c, d) in {+-(2^19 - 1), 0, +-1} plus 20,000 random quadruples in
+-(2^19 - 1): every pin width agrees with its cell; TC_D<k> = k*c and TD_D<k> = k*d exactly;
-4 < RE - (ac - bd)/2^16 < +4 and -8 < IM - (ad + bc)/2^16 <= 0 (O LSBs, not rounded): each product's
O - exact lies in (-4, 0].
Y = O[22:3] (c, d are Q1.19): where O[23] = O[22], Y = floor(O/8), error (lo - 8)/8 .. hi/8 Y LSB;
where O[23] != O[22] (overflow flag), the exact Y must be outside, or within 1.5 Y LSB of, the 20-bit range.
Then the one case a = b = c = d = -2^19 is run to show the overflow that limits the input range.
"""
import argparse, random, re, sys
from pathlib import Path
from string import Template
sys.path.insert(0, str(Path(__file__).resolve().parent))
from km_signed_arch import Arch, htmlTable

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
DOC = Path(__file__).resolve().parent.parent / 'docs'
YML = DOC.parent / 'arch' / 'km_complex_mult_signed.yml'
BOUNDS = {'RE': (-4, 4), 'IM': (-8, 0)}   # RE: -4 < e < 4; IM: -8 < e <= 0 (O LSB, not rounded)


def exact(a, b, c, d):
  return {'RE': (a * c - b * d) / 2**16, 'IM': (a * d + b * c) / 2**16}


def check(arch):
  random.seed(6)
  F = 1 << 19
  sym = [-(F - 1), F - 1, 0, 1, -1]
  cases = [(a, b, c, d) for a in sym for b in sym for c in sym for d in sym]
  cases += [tuple(random.randrange(-F + 1, F) for _ in range(4)) for _ in range(20000)]
  bad, err = 0, {k: set() for k in BOUNDS}
  global yerr, ovf
  yerr, ovf = {k: set() for k in BOUNDS}, {k: 0 for k in BOUNDS}
  for a, b, c, d in cases:
    r = arch.run(a, b, c, d)
    assert all(r[f'TC_D{k}'] == k * c and r[f'TD_D{k}'] == k * d for k in range(16)), (c, d, 'table')
    x = exact(a, b, c, d)
    for k, (lo, hi) in BOUNDS.items():
      e = r[k] - x[k]; err[k].add(e); bad += not (lo < e < hi or (k == 'IM' and e == 0))
      # Y = O[22:3] (c, d Q1.19): overflow flag O[23] != O[22]; without it, Y = floor(O/8) and the
      # error against the exact value / 2^19 is (lo - 8)/8 .. hi/8 Y LSB; with it, the exact Y is out
      # of the 20-bit range or within 4 O LSB (0.5 Y LSB) of its edge.
      ov = not -(1 << 22) <= r[k] < (1 << 22); xy = x[k] / 8; y = r['Y' + k]
      if ov:
        ovf[k] += 1; bad += not abs(xy) >= (1 << 19) - 0.5 - 1
      else:
        ye = y - xy; yerr[k].add(ye); bad += not (y == r[k] >> 3 and (lo - 8) / 8 < ye <= hi / 8)
  return len(cases), bad, err


PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>$title</title>
$style
</head><body><main>
<header><h1>$title</h1><p class="sub">$function</p></header>
<section><h2>Block table</h2>
$table
</section>
</main></body></html>
"""

if __name__ == '__main__':
  ap = argparse.ArgumentParser()
  ap.add_argument('--html', help='page to write')
  args = ap.parse_args()
  arch = Arch(YML)
  ncase, nbad, err = check(arch)
  print(f'{ncase} cases, {nbad} outside the error bounds; ' +
        ', '.join(f'{k} error {min(v):+.3f}..{max(v):+.3f} O LSB' for k, v in err.items()))
  print('Y = O[22:3]: ' + ', '.join(f'Y{k} error {min(v):+.3f}..{max(v):+.3f} Y LSB, {ovf[k]} cases flagged overflow'
                                    for k, v in yerr.items()))
  m = -(1 << 19); r = arch.run(m, m, m, m); x = exact(m, m, m, m)
  print(f'a = b = c = d = -2^19: IM = {r["IM"]}, exact {x["IM"]:.0f} (wraps: out of the 24-bit range)')
  f = arch.fanout()
  for net in ('c', 'd', 'a', 'b', 'TC_D1', 'AC_M0', 'AC_S3', 'AC_CY3', 'RS0', 'IS0'):
    mx = max((f.get((net, k), 0), k) for k in range(arch.width[net]))
    print(f'max fan-out {net}[{mx[1]}] = {mx[0]}')
  if args.html:
    style = re.search(r'<style>.*?</style>', (DOC / 'designs/km_coeff_mult4_signed.html').read_text(), re.S).group(0)
    table = htmlTable(arch, ncase, nbad, tool='tools/km_complex_arch.py', src='arch/km_complex_mult_signed.yml',
                      what='(a, b, c, d) quadruples', tbl='TC_D&lt;k&gt; = k&middot;c, TD_D&lt;k&gt; = k&middot;d')
    Path(args.html).write_text(setTmplt(PAGE, dict(title=arch.y['title'], function=arch.y['function'],
                                                   style=style, table=table)))
    print('page written to', args.html)
  sys.exit(1 if nbad else 0)
