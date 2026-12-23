"""Hardware recording for the bit-accurate models (docs/designs/lut_multiplier.md, section 6.9).

Every hardware operation of a model goes through an `hw` object:
  Hw        : computes the value only (the default; the models behave as before)
  HwRecord  : also records a graph of blocks (block name, width, inputs, step),
              from which cost_eval.py computes delay and area.

Widths come from *column spans*: each recorded value carries a bit mask of the columns
that can be non-zero, set where a value enters (inp, mux16, booth_sel, const) and moved by
wire(). A CSA counts full adders (columns with 3 inputs) and half adders (2 inputs) from
the spans of its inputs, so the counts do not depend on the data.
Constants created by sign extension and negation (the ones of an inverted row outside
its span) are assumed merged into one constant row and not counted.
"""
from TwosCmpltLib import TwoCmplt, csA3, csA3p1, csA2S1

pop = lambda x: bin(x).count('1')


class Hw:
  """Pass-through: values only."""
  def step(self, name): pass
  def setup(self, on): pass
  def inp(self, x, w=None, lo=0): return x
  def const(self, x): return x
  def wire(self, y, src, shift=0, keep=None, span=None): return y
  def join(self, y, srcs, span=None): return y
  def table(self, n, w): pass
  def mux16(self, entry, idx=None, span=None): return entry
  def and_(self, x, gate): return x & gate
  def xor(self, x, mask): return x ^ mask
  def neg4(self, m, n): return m
  def csa(self, fn, a, b, c): return fn(a, b, c)
  def cpa(self, a, b, cin=None, sub=False):
    v = a - b if sub else a + b
    return v if cin is None else v + cin
  def carry4(self, s, c):
    lo = s.slctBts(3, 0).resize(5) + c.slctBts(3, 0).resize(5)
    return lo.slctBts(4, 4)
  def orbit(self, c, k, like=None): return c | int(k)
  def booth_enc(self, d, src=None): return d
  def booth_sel(self, row, enc, lo, w): return row


NOHW = Hw()


class _Tok:
  """Holder for a non-TwoCmplt value (a Booth digit) so it can carry metadata."""
  def __init__(self, v): self.v = v


class HwRecord(Hw):
  def __init__(self):
    self.nodes, self.setupNodes = [], []
    self.meta = {}             # id(obj) -> (obj, node id or None, span)
    self.cur = 'main'
    self.insetup = False
    self.nid = 0

  # ---- bookkeeping
  def _copy(self, v):
    return TwoCmplt(int(v), v.nbits, signed=v.signed)

  def _span(self, x):
    m = self.meta.get(id(x))
    if m is not None:
      return m[2]
    return (1 << x.nbits) - 1 if isinstance(x, TwoCmplt) else 0

  def _node(self, x):
    m = self.meta.get(id(x))
    return m[1] if m is not None else None

  def _set(self, v, node, span):
    if isinstance(v, TwoCmplt):
      span &= (1 << v.nbits) - 1
    self.meta[id(v)] = (v, node, span)
    return v

  def _add(self, blk, w, ins, ow=0):
    ins = sorted({i for i in ins if i is not None})
    self.nid += 1
    nd = dict(id=self.nid, blk=blk, w=int(w), ins=ins, ow=int(ow),
              step='setup' if self.insetup else self.cur)
    (self.setupNodes if self.insetup else self.nodes).append(nd)
    return self.nid

  # ---- structure
  def step(self, name): self.cur = name
  def setup(self, on): self.insetup = on

  def inp(self, x, w=None, lo=0):
    w = x.nbits if w is None else w
    return self._set(self._copy(x), None, ((1 << w) - 1) << lo)

  def const(self, x):
    return self._set(self._copy(x), None, x.val)

  def wire(self, y, src, shift=0, keep=None, span=None):
    sp = self._span(src) if span is None else span
    if span is None:
      sp = sp << shift if shift >= 0 else sp >> -shift
    if keep is not None:
      sp &= keep
    return self._set(self._copy(y), self._node(src), sp)

  def join(self, y, srcs, span=None):
    sp = span if span is not None else 0
    if span is None:
      for s in srcs: sp |= self._span(s)
    nd = self._add('join', 1, [self._node(s) for s in srcs], pop(sp))
    return self._set(self._copy(y) if isinstance(y, TwoCmplt) else y, nd, sp)

  def table(self, n, w):
    """Table storage: part of the design, even when recorded during the table build."""
    s, self.insetup = self.insetup, False
    self._add('tbl', n*w, [])
    self.insetup = s

  # ---- blocks
  def mux16(self, entry, idx=None, span=None):
    """Table read. span: the entry bits actually used (e.g. those above a truncation)."""
    sp = (1 << entry.nbits) - 1 if span is None else span
    nd = self._add('mux16', pop(sp), [self._node(idx)] if idx is not None else [], pop(sp))
    return self._set(self._copy(entry), nd, sp)

  def and_(self, x, gate):
    sp = self._span(x)
    nd = self._add('and', pop(sp), [self._node(x), self._node(gate)], pop(sp))
    return self._set(self._copy(super().and_(x, gate)), nd, sp)

  def xor(self, x, mask):
    sp = self._span(x)
    nd = self._add('xor', pop(sp), [self._node(x), self._node(mask)], pop(sp))
    return self._set(self._copy(super().xor(x, mask)), nd, sp)

  def neg4(self, m, n):
    nd = self._add('neg4', 1, [self._node(n)], 4)
    return self._set(self._copy(m), nd, 0xF)

  def csa(self, fn, a, b, c):
    s, cy = fn(a, b, c)
    sa, sb, sc = self._span(a), self._span(b), self._span(c)
    three = sa & sb & sc
    two = (sa & sb) | (sa & sc) | (sb & sc)
    nfa, nha = pop(three), pop(two & ~three)
    ss = sa | sb | sc
    # the constant +1 in the carry LSB: csA3p1 at column 0; csA2S1 completes the negation
    # of c, which in hardware goes in at the lowest column of c's span
    one = 1 if fn is csA3p1 else ((sc & -sc) or 1) if fn is csA2S1 else 0
    cs = ((two << 1) | one) & a.msk
    ins = [self._node(a), self._node(b), self._node(c)]
    if nfa:
      nd = self._add('fa', nfa, ins)
      if nha:
        self._add('ha', nha, ins)
    elif nha:
      nd = self._add('ha', nha, ins)
    else:
      nd = self._add('join', 1, ins)
    # separate zero-cost output nodes, so that registers count sum and carry bits once each
    ns = self._add('join', 1, [nd], pop(ss & a.msk))
    nc = self._add('join', 1, [nd], pop(cs))
    return self._set(self._copy(s), ns, ss), self._set(self._copy(cy), nc, cs)

  def cpa(self, a, b, cin=None, sub=False):
    v = super().cpa(a, b, cin, sub)
    sp = self._span(a) | self._span(b)
    lo = (sp & -sp).bit_length() - 1 if sp else 0
    hi = sp.bit_length() - 1
    w = max(1, hi - lo + 1)
    ins = [self._node(a), self._node(b)] + ([self._node(cin)] if cin is not None else [])
    if sub:
      ins.append(self._add('xor', pop(self._span(b)), [self._node(b)], 0))
    res = ((1 << v.nbits) - 1) & ~((1 << lo) - 1)
    nd = self._add('cpa', w, ins, pop(res))
    return self._set(self._copy(v), nd, res)

  def carry4(self, s, c):
    k = super().carry4(s, c)
    nd = self._add('carry4', 1, [self._node(s), self._node(c)], 1)
    return self._set(self._copy(k), nd, 1)

  def orbit(self, c, k, like=None):
    """k into c's free LSB. When k completes the negation of an inverted row `like`,
    hardware puts it at that row's lowest column instead (the value is the same)."""
    v = super().orbit(c, k)
    sl = self._span(like) if like is not None else 1
    sp = self._span(c) | ((sl & -sl) or 1)
    nd = self._add('join', 1, [self._node(c), self._node(k)], pop(sp))
    return self._set(self._copy(v), nd, sp)

  def booth_enc(self, d, src=None):
    nd = self._add('booth_enc', 1, [self._node(src)] if src is not None else [], 3)
    t = _Tok(d)
    self.meta[id(t)] = (t, nd, 0)
    return t

  def booth_sel(self, row, enc, lo, w):
    sp = ((1 << w) - 1) << lo
    nd = self._add('booth_sel', w, [self._node(enc)], w)
    return self._set(self._copy(row), nd, sp)
