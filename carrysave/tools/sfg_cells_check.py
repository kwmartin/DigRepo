"""Proves what lib/sfg_graph.py assumes about the cells it draws as one symbol (docs/struct_sfg.md section 4b). Status 1 if anything differs.

  vy tools/sfg_cells_check.py        # about 10 seconds; writes nothing

1. The real multipliers KM_CS_MULT3 and KM_CS_MULT4: S + C is exactly the sum of its rows, coefficient times one hexadecimal digit of SIG each, the lowest
   four of them cut off at the bottom. What is cut off adds up to less than 15/16 + 255/256 + 4095/4096 + 65535/65536 = 3.93 units of its last bit.
2. The complex multipliers KM_CMPLX_MULT4 and KM_CMPLX_MULT5: the difference from the exact product is less than 1 unit of the register's last bit.
3. The coefficient tables: after the clearing and the periods given in TABLES they hold 0 to 15 times the input.
"""
import random
import sys
from fractions import Fraction
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'lib')]
from arch_netlist import Struct          # noqa: E402
from sfg_graph import PRODUCTS, REAL_PRODUCTS, TABLES   # noqa: E402

LDI = 'dsp/ported/tst_ldi_rsntr4/'
# cell: (netlist, bits of the signal)
REAL = {'KM_CS_MULT3': ('dsp/km_signed/km_cs_mult3.yml', 20), 'KM_CS_MULT4': (LDI + 'km_cs_mult4.yml', 24)}
# cell: (netlist, bits of the product below the register's last bit)
COMPLEX = {'KM_CMPLX_MULT4': ('dsp/km_signed/km_cmplx_mult4.yml', 3), 'KM_CMPLX_MULT5': ('dsp/cmplx/km_cmplx_mult5.yml', 0)}
# circuit: (table cell, whether a register holds the number, {table: its input}, the other inputs that start it)
CIRCUITS = {LDI + 'ldi_rsntr4.yml': ('KM_COEFF_GEN6', 'fill', {'KC': 'KCOEF', 'CC': 'CCOEF'}),
            'dsp/cmplx/cmplx_fltr3.yml': ('KM_COEFF_GEN6', 'direct', {'RC': 'RCOEF', 'QC': 'QCOEF'}),
            'dsp/cmplx/cmplx_fltr3e.yml': ('KM_COEFF_GEN5', 'direct', {'RC': 'RCOEF', 'QC': 'QCOEF'}),
            'dsp/cmplx/cmplx_fltr5b.yml': ('KM_COEFF_GEN3', 'direct', {'RC': 'RCOEF', 'QC': 'QCOEF'})}
signed = lambda v, w: (v & ((1 << w) - 1)) - ((v >> (w - 1) & 1) << w)
table = lambda k: sum((j * k & 0xFFFFFF) << 24 * j for j in range(16))


def real(cell, cases=20000, seed=5):
  """(cases where S + C is not the sum of the rows, smallest and largest cut-off part, its limit)."""
  file, bits = REAL[cell]
  S, rng = Struct(ROOT / file), random.Random(seed)
  top_k, top_x, digits = 1 << 19, 1 << bits - 1, bits // 4            # the coefficient has 20 bits
  pairs = [(k, x) for k in (-top_k, top_k - 1) for x in (-top_x, top_x - 1, 0x777777 >> 24 - bits, -1, 0)]
  pairs += [(rng.randrange(-top_k, top_k), rng.randrange(-top_x, top_x)) for _ in range(cases)]
  got = S.run_cycles([{'SIG': x & (1 << bits) - 1, 'D': table(k)} for k, x in pairs], save=['S', 'C'])
  bad, cut = 0, []
  for (k, x), r in zip(pairs, got):
    digit = [x >> 4 * i & 15 for i in range(digits)]
    digit[-1] = (digit[-1] & 7) - (8 if x < 0 else 0)                 # the top digit with the sign
    rows = [d * k * 16 ** i >> 16 for i, d in enumerate(digit)]       # digit i counts 16^i; the result is divided by 2^16
    result = signed(r['S'] + r['C'], S.width['S'])
    bad += result != sum(rows)
    cut.append(Fraction(k * x, 1 << REAL_PRODUCTS[cell]['scale']) - result)
  return bad, float(min(cut)), float(max(cut)), float(sum(1 - Fraction(1, 16 ** i) for i in range(1, 5)))


def complex_(cell, cases=20000, seed=7):
  """Smallest and largest difference from the exact product, in units of the register's last bit; half of the signals are at an end or small."""
  file, low = COMPLEX[cell]
  how, (S, rng) = PRODUCTS[cell], (Struct(ROOT / file), random.Random(seed))
  turn, seq, want = how.get('turn'), [], []
  for i in range(cases):
    c, d = (rng.getrandbits(20) if turn else rng.randrange(-(1 << 19), 1 << 19) for _ in 'cd')
    x, y = (rng.choice([0, 1, -1, -(1 << 19), (1 << 19) - 1, rng.getrandbits(8)]) if i % 2 else rng.randrange(-(1 << 19), 1 << 19) for _ in 'xy')
    q = rng.randrange(4) if turn else 0
    seq.append({how['signal'][0]: x & 0xFFFFF, how['signal'][1]: y & 0xFFFFF, 'RC': table(c), 'QC': table(d), **({turn: q} if turn else {})})
    p = (x * c - y * d, x * d + y * c)
    for _ in range(q): p = (-p[1], p[0])
    want.append(p)
  off = []
  for r, p in zip(S.run_cycles(seq, save=['OR', 'OQ']), want):
    for o, v in zip((r['OR'], r['OQ']), p):                           # both wrap round at the number of bits the cell has
      e = Fraction(o) - Fraction(v, 1 << how['scale'])
      w = 1 << S.width['OR']
      off.append((e - w * round(e / w)) / (1 << low))
  return float(min(off)), float(max(off))


def tables(file, runs=20, seed=6):
  """How many words of the tables differ from k times the input, over all runs; and the words compared."""
  cell, kind, uses = CIRCUITS[file]
  S, rng, t_ = Struct(ROOT / file), random.Random(seed), TABLES[cell]
  low, high = (0, (1 << 20) - 1) if t_.get('unsigned') else (-(1 << 19), (1 << 19) - 1)
  seq, want = [], []
  for r in range(runs):
    now = {i: rng.randint(low, high) if r > 1 else (low, high)[r] for i in uses.values()}
    for t in range(t_[kind] + 2):
      seq.append({**{i: 0 for i in S.inputs}, **{i: v & 0xFFFFF for i, v in now.items()}, 'INITK': int(t == 0), **({'UPD': int(t == 1)} if 'update' in t_ else {})})
    want.append((len(seq) - 1, now))                     # the period in which INIT would load the start values
  res = S.run_cycles(seq)
  def word(r, t, j):                                     # a table inside the circuit has its words apart, one that goes into a cell is one number
    return r[f'{t}__{j}'] if f'{t}__{j}' in r else r[t] >> 24 * j & 0xFFFFFF
  bad = sum((word(res[at], t, j) - j * now[i]) % (1 << 24) != 0 for at, now in want for t, i in uses.items() for j in range(16))
  return bad, len(want) * len(uses) * 16


def main():
  with Pool() as pool:
    r, c, t = (pool.map_async(f, k) for f, k in ((real, REAL), (complex_, COMPLEX), (tables, CIRCUITS)))
    r, c, t = r.get(), c.get(), t.get()
  wrong = 0
  for cell, (bad, low, high, limit) in zip(REAL, r):
    print(f'{cell}: {bad} products are not the sum of the rows; cut off {low:.2f} to {high:.2f}, limit {limit:.2f}')
    wrong += bool(bad or low < 0 or high >= limit)
  for cell, (low, high) in zip(COMPLEX, c):
    print(f'{cell}: difference from the exact product {low:.2f} to {high:.2f}, limit 1')
    wrong += low <= -1 or high >= 1
  for file, (bad, words) in zip(CIRCUITS, t):
    print(f'{CIRCUITS[file][0]} in {Path(file).stem}: {bad} of {words} words of the coefficient tables differ')
    wrong += bool(bad)
  sys.exit(int(bool(wrong)))


if __name__ == '__main__':
  main()
