"""Generator of Generate-Propagate Adders of any width (step 10, docs/designs/adders.md).

The structure is copied from the drawn CLA1 ... CLA24 (docs/designs/adders.md section 1):
  - CLA1: G = A.B (AND2_2X1), P = A+B (OR2_2X1), S and CO from FADDR_3X2.
  - CLA2: two CLA1, carry rippling; G by KM_NAB_C2_3X1 + inverter, P by AND2_2X1,
    CO = ~(G + CI.P0.P1) by KM_NA_BCD + inverter.
  - CLAn, n >= 3: a low block of `split` bits and a high block of n - split bits, whose CI
    is the low block's CO. G = G1 + P1.G0, CO = G + P.CI (KM_NAB_C2_3X1 + inverter each),
    P = P0.P1 (AND2_2X1; a second AND2_2X1 for the CO gate when `pdup`).
Every cell built is a cla_model.Cell added to `cells` (leaf cells must already be there).
"""
from cla_model import Cell, bus

SUP = ['VDD', 'VSS']


def default_split(n):
  """Bits of the low block: half for a power of 2, else n - 2**floor(log2 n) (CLA24: 8 + 16)."""
  p = 1 << (n.bit_length() - 1)
  return n // 2 if p == n else n - p


def default_inv(n):
  return 'INV6_1X1' if n > 16 else 'INV2_1X1'


def default_pdup(n):
  return n > 4


def cla_pins(n):
  """Pins of an n-bit CLA (LSB last in the buses, as xschem writes them)."""
  A, B, S = (bus(x, n)[::-1] if n > 1 else [x] for x in 'ABS')
  return A + B + ['CI', 'CO', 'G', 'P'] + S + SUP


def _bits(n, x, lo=0):
  """Nets of bits lo .. lo+n-1 of bus x, MSB first (the order of cla_pins)."""
  return [f'{x}[{i}]' for i in range(lo + n - 1, lo - 1, -1)]


def cla_name(n, split=None, inv_cell=None, pdup=None, prefix='GCLA'):
  """Name of a generated cell: prefix + n, plus a suffix for each non-default choice."""
  name = f'{prefix}{n}'
  if n >= 3 and split is not None and split != default_split(n):
    name += f'_s{split}'
  if n >= 2 and inv_cell is not None and inv_cell != default_inv(n):
    name += '_' + inv_cell.split('_')[0].lower()
  if n >= 3 and pdup is not None and pdup != default_pdup(n):
    name += f'_p{int(pdup)}'
  return name


def _sub(cells, n, lo, nets_sig, prefix):
  """Pin nets of an instance of the default n-bit sub-block covering bits lo .. lo+n-1."""
  name = cla_build(cells, n, prefix=prefix)
  ci, co, g, p = nets_sig
  if n == 1:
    a, b, s = f'A[{lo}]', f'B[{lo}]', f'S[{lo}]'
    return name, [a, b, ci, co, g, p, s] + SUP
  return name, _bits(n, 'A', lo) + _bits(n, 'B', lo) + [ci, co, g, p] + _bits(n, 'S', lo) + SUP


def cla_build(cells, n, split=None, inv_cell=None, pdup=None, prefix='GCLA'):
  """Add an n-bit CLA (and its sub-blocks, all with default choices) to cells; its name."""
  name = cla_name(n, split, inv_cell, pdup, prefix)
  if name in cells:
    return name
  c = Cell(name, cla_pins(n))
  c.dirs = {q: 'in' for q in c.pins if q[0] in 'AB' or q in ('CI', *SUP)}
  c.dirs.update({q: 'out' for q in c.pins if q not in c.dirs})
  inv = inv_cell or default_inv(n)
  if n == 1:
    c.insts = [('XOR1', 'OR2_2X1', ['A', 'B', 'P'] + SUP),
               ('XAND1', 'AND2_2X1', ['A', 'B', 'G'] + SUP),
               ('XFADDR1', 'FADDR_3X2', ['CI', 'A', 'B', 'S', 'CO'] + SUP)]
  elif n == 2:
    s0, n0 = _sub(cells, 1, 0, ('CI', 'C_0', 'G0', 'P0'), prefix)
    s1, n1 = _sub(cells, 1, 1, ('C_0', 'C_1', 'G1', 'P1'), prefix)
    c.insts = [('XAND1', 'AND2_2X1', ['P0', 'P1', 'P'] + SUP),
               ('XCLA1_0', s0, n0), ('XCLA1_1', s1, n1),
               ('XINV3', inv, ['CON', 'CO'] + SUP),
               ('XINV1', inv, ['GN', 'G'] + SUP),
               ('XNAB_C1', 'KM_NAB_C2_3X1', ['G0', 'P1', 'G1', 'GN'] + SUP),
               ('XGT_1', 'KM_NA_BCD', ['G', 'CI', 'P0', 'P1', 'CON'] + SUP)]
  else:
    lo = split or default_split(n)
    if not 1 <= lo < n:
      raise ValueError(f'split {lo} of a {n}-bit CLA')
    dup = default_pdup(n) if pdup is None else pdup
    s0, n0 = _sub(cells, lo, 0, ('CI', 'C0', 'G0', 'P0'), prefix)
    s1, n1 = _sub(cells, n - lo, lo, ('C0', 'C1', 'G1', 'P1'), prefix)
    pc = 'PC' if dup else 'P'
    c.insts = [('XAND1', 'AND2_2X1', ['P0', 'P1', 'P'] + SUP),
               ('XNAB_C3', 'KM_NAB_C2_3X1', ['CI', pc, 'G', 'CON'] + SUP),
               ('XINV3', inv, ['CON', 'CO'] + SUP),
               ('XINV1', inv, ['GN', 'G'] + SUP),
               ('XNAB_C1', 'KM_NAB_C2_3X1', ['G0', 'P1', 'G1', 'GN'] + SUP),
               ('XADDR0', s0, n0), ('XADDR1', s1, n1)]
    if dup:
      c.insts.append(('XAND2', 'AND2_2X1', ['P0', 'P1', 'PC'] + SUP))
  cells[name] = c
  return name
