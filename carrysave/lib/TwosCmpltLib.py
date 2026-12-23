import os,sys
import math
from math import *
import cmath
import inspect
from pathlib import Path
import copy

path_add = lambda indx, fn: (
    sys.path.insert(indx, fn) if not fn in sys.path else sys.path
)

cwd = Path.cwd()
directories = list(cwd.parts)
proj_name = directories[-1]
proj_dir = os.getcwd() + "/"
lib_dir = proj_dir + "lib/"
path_add(0, lib_dir)

from import_lib import import_filename

glbls = import_filename(lib_dir + "glbls.py")
from glbls import rd_file, wrt_file, rd_yml, wrt_yml

lambda_fncts = import_filename(lib_dir + "lambda_fncts.py")
from lambda_fncts import *

mk1 = lambda d, k1: (d*(k1<<4))>>8
mk2 = lambda d, k1, k2: (d*(k1<<4) + d*k2)>>8
mk3 = lambda d, k0: (d*k0)>>8
gtbt = lambda a, n: 1 if (a & (1 << n)) != 0 else 0
gtLSnb = lambda a: a&0xF
gtMSnb = lambda a: (a&0xF0)>>4
mlt8 = lambda a, b: ((a&0xFF) * (b&0xFF))
mlt8shftn = lambda a, b, n: (mlt8(a, b) << n)
slct8n = lambda a, n: (a & (0xFF << n)) >> n

cmpl2int = lambda x, n: ((x&((1<<(n-1))-1)) - (x&(1<<(n-1))))
int2cmpl = lambda x, n: (x&((1<<n)-1))
cmplInvrt = lambda x, n: (int2cmpl(-cmpl2int(x, n), n))
cmplMlt = lambda A, B, n: (cmpl2int(A,n) * cmpl2int(B,n))&((1<<(2*n))-1)
cmplMltb = lambda A, B, n: ((cmpl2int(A,n) * cmpl2int(B,n))&((1<<(2*n))-1))>>n
invx = lambda x, N: (~x)&((1<<N)-1)
msk = lambda n: ((1<<n) - 1)
i20 = lambda x: hex((~(x&((1<<20)-1)) + 1)&((1<<20)-1))
i24 = lambda x: hex((~(x&((1<<24)-1)) + 1)&((1<<24)-1))
iv = lambda x, n: hex((~(x&((1<<n)-1)) + 1)&((1<<n)-1))
fnd = lambda fn: print(f"({fn.__code__.co_filename}: {fn.__code__.co_firstlineno})")

xs = lambda x, fsOvrf0, n: cmath.rect(x, 2*pi*n/fsOvrf0)

# Carry-save adders (3:2 compressors). Each returns (sum, carry), carry already
# shifted left, so that sum + carry (mod 2**nbits) is:
# Names: A<n> adds n inputs, S<n> subtracts n, p<k>/m<k> adds/subtracts a constant k.
#   csA3:     a + b + c          csA3p1: a + b + c + 1
#   csA2S1m1: a + b - c - 1      csA2S1: a + b - c
#   csS3m2:   -a - b - c - 2
# Each subtracted input is inverted (-x = ~x + 1, so it costs -1); the carry's
# LSB is the one free slot, worth +1. So with s subtracted inputs one CSA reaches
# only offsets -s and -s + 1; any other constant goes in the final add.
# All three inputs must be TwoCmplt of the same width (checked by _csChk).
def _csChk(a, b, c):
  for x in (a, b, c):
    assert isinstance(x, TwoCmplt), f'Error: CSA input {x!r} is a {type(x).__name__}, not a TwoCmplt'
  assert a.nbits == b.nbits == c.nbits, \
    f'Error: CSA input widths differ: {a.nbits}, {b.nbits}, {c.nbits} bits'

def csA3(a, b, c):
  _csChk(a, b, c)
  sum = (a^b^c) & a.msk
  crry = ((a&b | a&c | b&c)<<1) & a.msk
  return (sum, crry)

def csA3p1(a, b, c):
  _csChk(a, b, c)
  sum = (a^b^c) & a.msk
  crry = (((a&b | a&c | b&c)<<1) | 1) & a.msk
  return (sum, crry)

def csA2S1m1(a, b, c):
  _csChk(a, b, c)
  ci = (~c) & a.msk
  sum = (a^b^ci) & a.msk
  crry = ((a&b | a&ci | b&ci)<<1) & a.msk
  return (sum, crry)

def csA2S1(a, b, c):
  # breakpoint()
  _csChk(a, b, c)
  ci = (~c) & a.msk
  sum = (a^b^ci) & a.msk
  crry = (((a&b | a&ci | b&ci)<<1) | 1) & a.msk
  return (sum, crry)

def csS3m2(a, b, c):
  _csChk(a, b, c)
  ai = (~a) & a.msk
  bi = (~b) & a.msk
  ci = (~c) & a.msk
  sum = ai^bi^ci
  crry = ((ai&bi | ai&ci | bi&ci)<<1) | 1
  return (sum, crry)

# Swift-named carry-save sums (TwosCmplt.csAddN, csAdd2Subt1, csAdd3Subt1): each ends with
# the carry-propagate add, so the result is the plain sum at the inputs' width.
def csAddN(csin):
  s, c = csA3(csin[0], csin[1], csin[2])
  for nxt in csin[3:]:
    s, c = csA3(s, c, nxt)
  return s + c

def csAdd2Subt1(csin):
  s, c = csA2S1(csin[0], csin[1], csin[2])   # a + b - c
  return s + c

def csAdd3Subt1(csin):
  s, c = csA3(csin[0], csin[1], csin[2])
  s, c = csA2S1(s, c, csin[3])               # a + b + c - d
  return s + c

def stgkr(rl, xin, k, n):
  kp = TwoCmplt(k + 8, nbits=4, signed = False)
  t3 = (xin<<3) if kp&8 != 0 else TwoCmplt(0, nbits=n, signed=False)
  t2 = (xin<<2) if kp&4 != 0 else TwoCmplt(0, nbits=n, signed=False)
  t1 = (xin<<1) if kp&2 != 0 else TwoCmplt(0, nbits=n, signed=False)
  t0 = (xin) if kp&1 != 0 else TwoCmplt(0, nbits=n, signed=False)
  xs = (xin<<3)

  # (s0, c0) = csA3(xin, t3, t2)
  (s2, c2) = csA3(t3, t2, t1)
  (s3, c3) = csA2S1(c2, t0, xs)
  (s4, c4) = csS3m2(s2, s3, c3)
  (s5, c5) = csA3p1(s4, c4, rl)

  sum = s5 + c5 + 1
  return sum

def stgkq(qd, xin, k, n):
  kp = TwoCmplt(k + 8, nbits=4, signed = False)
  t3 = (xin<<3) if kp&8 != 0 else TwoCmplt(0, nbits=n, signed=False)
  t2 = (xin<<2) if kp&4 != 0 else TwoCmplt(0, nbits=n, signed=False)
  t1 = (xin<<1) if kp&2 != 0 else TwoCmplt(0, nbits=n, signed=False)
  t0 = (xin) if kp&1 != 0 else TwoCmplt(0, nbits=n, signed=False)
  xs = (xin<<3)

  # (s0, c0) = csA3(sin, t3, t2)
  (s2, c2) = csA3(t3, t2, t1)
  (s3, c3) = csA2S1(c2, t0, xs)
  (s4, c4) = csA3(s2, s3, c3)
  (s5, c5) = csA3(s4, c4, qd)

  sum = s5 + c5
  return sum

def stgk1(xin, k, n):
  kp = TwoCmplt(k + 8, nbits=4, signed = False)
  t3 = (xin<<3) if kp&8 != 0 else TwoCmplt(0, nbits=n, signed=False)
  t2 = (xin<<2) if kp&4 != 0 else TwoCmplt(0, nbits=n, signed=False)
  t1 = (xin<<1) if kp&2 != 0 else TwoCmplt(0, nbits=n, signed=False)
  t0 = (xin) if kp&1 != 0 else TwoCmplt(0, nbits=n, signed=False)
  out = -(xin << 3) + t0 + t1 + t2 + t3
  return out

def mult4pi(xin):
  (s0, c0) = csA3(xin<<3, xin<<2, xin>>1)
  tst = s0 + c0
  (s1, c1) = csA3(s0, c0, xin>>4)
  (s2, c2) = csA3(s1, c1, xin>>8)
  return (s2>>4, c2>>4)

def rotate(rl, qd, k=1):
  (s1, c1) = mult4pi(qd)
  trm1 = TwoCmplt(s1 + c1, nbits=24, signed=True) >> 9
  rlo = stgkr(rl, trm1, k, 24)
  (s2, c2) = mult4pi(rl)
  trm3 = TwoCmplt(s2 + c2, nbits=24, signed=True) >> 9
  qdo = stgkq(qd, trm3, k, 24)
  return (rlo, qdo)

class TwoCmplt(object):
  msk = ((1<<16)-1)
  def __init__(self, val=None, nbits=16, signed=False):
    # Defaults match the Swift library: 16 bits, unsigned.
    # As in Swift, a negative val makes the result signed, whatever signed says.
    if val is None:
      val = 0
    if isinstance(val, TwoCmplt):
      val = int(val)
    if val < 0:
      signed = True
    object.__setattr__(self, 'nbits', nbits)
    object.__setattr__(self, 'signed', signed)
    object.__setattr__(self, 'msk', (1 << nbits) - 1)
    # Change 4 flags (as Swift): ovflw = the exact result did not fit; crry = carry out of the top bit
    object.__setattr__(self, 'ovflw', False)
    object.__setattr__(self, 'crry', False)
    self.val = val & self.msk

  def __setattr__(self, name, val):
    if name in ('nbits', 'signed', 'msk', 'ovflw', 'crry'):   # bools are ints: never mask them
        object.__setattr__(self, name, val)
    elif isinstance(val, TwoCmplt):
      self.__dict__[name] = int(val)
    elif isinstance(val, int):
      self.__dict__[name] = val & self.msk
    else:
      self.__dict__[name] = val

  def __repr__(self):
    return str(self)

  def __str__(self):
    # Hex padded to ceil(nbits/4) digits, then the nbits-wide bit pattern.
    return f'0x{int(self.val):0{(self.nbits + 3)//4}x} ({self.bts()})'

  def __format__(self, format_spec):
    rtrn = format(str(self), format_spec)
    return rtrn

  def __int__(self):
    if self.signed:
      val = cmpl2int(self.val, self.nbits)
    else:
      val = self.val
    return val

  def __len__(self):
    return self.nbits

  # Comparisons (2026-12-04, as Swift): <, <=, >, >= compare the signed values; == also needs
  # equal widths (Swift ==), an int compares by value only; != is not ==.
  def _cmpVals(self, other):
    if isinstance(other, int):
      return int(self), other
    if isinstance(other, TwoCmplt):
      return int(self), int(other)
    return None

  def __eq__(self, other):
    if isinstance(other, int):
      return int(self) == other
    if not isinstance(other, TwoCmplt):
      return NotImplemented
    return int(self) == int(other) and self.nbits == other.nbits

  def __ne__(self, other):
    eq = self.__eq__(other)
    return eq if eq is NotImplemented else not eq

  def __lt__(self, other):
    v = self._cmpVals(other)
    return NotImplemented if v is None else v[0] < v[1]

  def __le__(self, other):
    v = self._cmpVals(other)
    return NotImplemented if v is None else v[0] <= v[1]

  def __gt__(self, other):
    v = self._cmpVals(other)
    return NotImplemented if v is None else v[0] > v[1]

  def __ge__(self, other):
    v = self._cmpVals(other)
    return NotImplemented if v is None else v[0] >= v[1]

  def __hash__(self):
    # consistent with ==: equal value and width hash alike
    return hash((int(self), self.nbits))

  @property
  def zero(self):
    """Change 4 (designer, 2026-12-04): True when the value is 0; computed, so never stale."""
    return self.val == 0

  def _addSub(self, other, sub, rev=False):
    """Change 4: the one add/subtract behind + - += -= and int - x, the same rules as addSub in
    /home/Dropbox/programming/Swift/TwosCmplt/Sources/TwosCmplt/Operators.swift.
    Width: the wider operand's (an int takes self's); signed if either operand is (rule 2).
    ovflw: the exact result does not fit; crry: the carry out of the N-bit add pa + pb
    (subtract: pa + ~pb + 1, so crry = 1 means no borrow), pa, pb the operands' N-bit patterns.
    rev: other - self (other an int)."""
    N = max(self.nbits, other.nbits) if isinstance(other, TwoCmplt) else self.nbits
    a, b = int(self), int(other)
    if rev:
      a, b = b, a
    m = (1 << N) - 1
    exact = a - b if sub else a + b
    pa, pb = a & m, b & m
    raw = pa + ((~pb) & m) + 1 if sub else pa + pb
    r = _mk(exact, N, signed=_sgn(self, other))
    r.ovflw = not _fits(exact, N, r.signed)
    r.crry = bool((raw >> N) & 1)
    if r.ovflw and Glbls.addMode == 'saturate':
      r.val = _clamp(exact, N, r.signed)   # as Swift States.addMode = .saturate
    return r

  def __add__(self, other):
    return self._addSub(other, sub=False)

  # + and * commute, so int + TwoCmplt and int * TwoCmplt reuse them
  def __radd__(self, other):
    return self.__add__(other)

  def __rmul__(self, other):
    return self.__mul__(other)

  def __iadd__(self, other):
    return self._addSub(other, sub=False)

  def __sub__(self, other):
    return self._addSub(other, sub=True)

  def __rsub__(self, other):
    return self._addSub(other, sub=True, rev=True)

  def __isub__(self, other):
    return self._addSub(other, sub=True)

  def __neg__(self):
    a = -int(self)
    r = _mk(a, self.nbits, signed=True)
    r.ovflw = not _fits(a, self.nbits, True)   # change 4: -(-128) in 8 bits
    return r

  def __abs__(self):
    # abs of the signed value; abs(-2**(nbits-1)) wraps back to itself, as in hardware
    a = abs(int(self))
    r = _mk(a, self.nbits, signed=self.signed)
    r.ovflw = not _fits(a, self.nbits, self.signed)   # change 4
    return r

  def __invert__(self):
    a = ~self.val
    return _mk(a, self.nbits, signed=self.signed)

  def _bitwise(self, other, op):
    # Width: the wider operand's. Signed if either operand is (a negative int counts as signed).
    sgn = _sgn(self, other)
    if isinstance(other, TwoCmplt):
      N = max(self.nbits, other.nbits)
      # sign-extend a narrower signed operand to N bits before combining
      va = int2cmpl(int(self), N)
      vb = int2cmpl(int(other), N)
    elif isinstance(other, int):
      N = self.nbits
      va = self.val
      vb = other & ((1 << N) - 1)
    else:
      assert False, f"Error: unsupported operand type {type(other).__name__}"
    return _mk(op(va, vb), N, signed=sgn)

  def __and__(self, other):
    return self._bitwise(other, lambda x, y: x & y)

  def __or__(self, other):
    return self._bitwise(other, lambda x, y: x | y)

  def __xor__(self, other):
    return self._bitwise(other, lambda x, y: x ^ y)

  __rand__ = __and__
  __ror__ = __or__
  __rxor__ = __xor__

  def __rshift__(self, other):
    nshft = int(other)
    a = int(self)>>nshft
    return _mk(a, self.nbits, signed=self.signed)

  def __lshift__(self, other):
    # Change 4 (designer, 2026-12-04), as Swift: never widens; ovflw when value * 2**shift does not fit
    a = int(self) << int(other)
    r = _mk(a, self.nbits, signed=self.signed)
    r.ovflw = not _fits(a, self.nbits, self.signed)
    return r

  # shft is an alias for __lshift__
  def shft(self, other):
    return self.__lshift__(other)

  def __mul__(self, other):
    # An int operand is taken at self's width and signedness, as in the comparisons.
    if isinstance(other, int):
      other = TwoCmplt(other, self.nbits, signed=self.signed)
    a = int(self)
    b = int(other)
    vl = a*b
    N = self.nbits + other.nbits
    sgn = self.signed | other.signed
    if _mltTruncate():
      # Change 6 (designer, 2026-12-04), as Swift: max(na, nb) bits, the top bits of the full
      # product, (a * b) >> min(na, nb)
      vl = vl >> min(self.nbits, other.nbits)
      N = max(self.nbits, other.nbits)
    rtrn = _mk(vl, N, signed=sgn)
    rtrn.ovflw = not _fits(vl, N, sgn)   # change 4
    return rtrn

  def multN(self, other, rshift=None):
    if isinstance(other, int):
      other = TwoCmplt(other, self.nbits, signed=self.signed)
    a = int(self)
    b = int(other)
    vl = a*b
    N = self.nbits + other.nbits
    sgn = self.signed | other.signed
    if rshift:
      # Change 6, as Swift multN: round (add 2**(rshift-1)) unless Glbls.roundMode == 'trunc'
      if Glbls.roundMode == 'round':
        vl = vl + (1 << (rshift - 1))
      vl = vl>>rshift
      N = N - rshift
    rtrn = _mk(vl, N, signed=sgn)
    rtrn.ovflw = not _fits(vl, N, sgn)   # change 4
    return rtrn

  def _divOperand(self, other):
    if isinstance(other, int):
      other = TwoCmplt(other, self.nbits, signed=self.signed)
    return other, max(self.nbits, other.nbits), _sgn(self, other)

  def __truediv__(self, other):
    """/ as Swift: integer quotient truncated toward zero, the wider width, signed if either is.
    Divide by 0 saturates (signed: the largest value if self > 0, else the most negative;
    unsigned: all ones) and sets ovflw."""
    other, N, sgn = self._divOperand(other)
    a, b = int(self), int(other)
    if b == 0:
      q = ((1 << (N - 1)) - 1 if a > 0 else -(1 << (N - 1))) if sgn else (1 << N) - 1
      r = _mk(q, N, signed=sgn)
      r.ovflw = True
      return r
    q = abs(a) // abs(b)
    q = q if (a < 0) == (b < 0) else -q
    r = _mk(q, N, signed=sgn)
    r.ovflw = not _fits(q, N, sgn)   # -2**(N-1) / -1
    return r

  def __floordiv__(self, other):
    """// : integer quotient rounded toward minus infinity (floor), as Swift floorDiv; the wider
    width, signed if either is. Divide by 0 saturates as / does and sets ovflw."""
    other, N, sgn = self._divOperand(other)
    a, b = int(self), int(other)
    if b == 0:
      return self.__truediv__(other)
    q = a // b
    r = _mk(q, N, signed=sgn)
    r.ovflw = not _fits(q, N, sgn)   # -2**(N-1) // -1
    return r

  def floorDiv(self, other):
    """Floor division by its Swift name (x.floorDiv(y)); the same as x // y."""
    return self.__floordiv__(other)

  def floorMod(self, other):
    """Remainder with the sign of the divisor, a - b * floor(a / b) (designer, 2026-12-04), so that
    (a // b) * b + a.floorMod(b) == a; the wider width, signed if either is; mod 0 raises.
    % keeps Swift's sign of the dividend and pairs with /."""
    other, N, sgn = self._divOperand(other)
    a, b = int(self), int(other)
    if b == 0:
      raise ZeroDivisionError('TwoCmplt floorMod 0')
    return _mk(a % b, N, signed=sgn)

  def __mod__(self, other):
    """% as Swift: remainder with the sign of self (a - b * trunc(a / b)); the wider width."""
    other, N, sgn = self._divOperand(other)
    a, b = int(self), int(other)
    if b == 0:
      raise ZeroDivisionError('TwoCmplt % 0')
    rem = abs(a) % abs(b)
    return _mk(rem if a >= 0 else -rem, N, signed=sgn)

  # Reductions, as Swift's prefix &&, |, ^ (and its andR(), orR(), xorR()): 1 or 0
  def andR(self):
    return 1 if self.val == self.msk else 0

  def orR(self):
    return 1 if self.val != 0 else 0

  def xorR(self):
    return bin(self.val).count('1') & 1

  # Swift-named methods (2026-12-04), same behaviour as in the Swift library
  def selBit(self, n):
    return (self.val >> n) & 1

  def selBits(self, n1, n2):
    return self.slctBts(n1, n2)

  def setBit(self, val, n1):
    """Sets bit n1 to val & 1, in place (Swift: mutating); returns self."""
    self.val = (self.val & ~(1 << n1)) | ((val & 1) << n1)
    return self

  def setBits(self, val, n1, n2):
    """Sets bits n1..n2 to val, in place (Swift: mutating); returns self."""
    assert n1 >= n2, f'Error: first arg: {n1} must be >= second arg: {n2}'
    m = (1 << (n1 - n2 + 1)) - 1
    self.val = (self.val & ~(m << n2)) | ((val & m) << n2)
    return self

  def set(self, value):
    """Sets the value, wrapped to nbits, in place; returns self."""
    self.val = value
    return self

  def setNbits(self, n):
    """Changes the width in place, keeping the value (sign-extended or wrapped); returns self."""
    val = int(self)
    object.__setattr__(self, 'nbits', n)
    object.__setattr__(self, 'msk', (1 << n) - 1)
    if val < 0:
      object.__setattr__(self, 'signed', True)
    self.val = val
    return self

  def toDbl(self):
    """The signed value as a float (Swift divides by 2**exp; exp is 0 here)."""
    return float(int(self))

  def bin(self):
    return self.bts()

  def hex(self):
    return f'{self.val:0{(self.nbits + 3)//4}x}'

  def display(self):
    return f'value: 0b{self.bts()}, nbits: {self.nbits}, exp: 0, signed: {self.signed}'

  def sgnd(self):
    return _mk(self.val, self.nbits, signed=True)

  def unsgnd(self):
    return _mk(self.val, self.nbits, signed=False)

  def slctBts(self, n1, n2, signed=False):
    assert n1 >= n2, f'Error: first arg: {n1} must be >= second arg: {n2}'
    sz = n1 - n2 + 1
    msk = (1<<sz)-1
    bts = (self.val >> n2)&msk
    rtrn = _mk(bts, sz, signed=signed)
    return rtrn

  def getBts(self):
    rtrn = _mk(self.val, self.nbits, signed=False)
    return rtrn

  def joinBts(self, other, signed=None):
    vl1 = (self.val)<<(other.nbits)
    vl = vl1 | other.val
    N = self.nbits + other.nbits
    if not signed == None:
      sgn = signed
    else:
      sgn = self.signed | other.signed
    rtrn = _mk(vl, N, signed=sgn)
    return rtrn

  def resize(self, n: int):
    val = int(self)
    self = _mk(val, n, self.signed)
    return self

  def bts(self, fmt=None):
    # Bits without '0b', padded with leading 0's to nbits; bts('short') drops the padding.
    if fmt == 'short':
      return f'{self.val:b}'
    return f'{self.val:0{self.nbits}b}'

  def trunc(self, n):
    msk = (1<<n)-1
    val = (self.val)&msk
    rtrn = _mk(val, n, signed=self.signed)
    return rtrn

def _sgn(a, b):
  """Rule 2 (designer, 2026-12-04): a result is signed if either operand is signed.
  A plain int operand counts as signed when it is negative (as TwoCmplt(int) would be)."""
  if isinstance(b, TwoCmplt):
    return a.signed or b.signed
  return a.signed or b < 0

class Glbls:
  """Library-wide modes, named as in the Swift library (TwosCmplt Glbls and States).
  mltTruncate: True, 'true' or 1 makes * keep max(na, nb) bits, the top bits of the product
  (change 6, designer 2026-12-04). roundMode: 'round' (default, as Swift) or 'trunc', for multN.
  addMode: 'overflow' (default) or 'saturate', for + and -."""
  mltTruncate = False
  roundMode = 'round'
  addMode = 'overflow'   # 'saturate': + and - clamp an overflowing result (Swift States.addMode)

def _clamp(x, nbits, signed):
  """The representable value nearest to x (saturating arithmetic)."""
  lo, hi = (-(1 << (nbits - 1)), (1 << (nbits - 1)) - 1) if signed else (0, (1 << nbits) - 1)
  return min(max(x, lo), hi)

def _mltTruncate():
  v = Glbls.mltTruncate
  return v is True or v == 1 or (isinstance(v, str) and v.strip().lower() == 'true')

def _fits(x, nbits, signed):
  """Change 4: whether the integer x can be held in nbits with the given signedness."""
  if signed:
    return -(1 << (nbits - 1)) <= x < (1 << (nbits - 1))
  return 0 <= x < (1 << nbits)

def _mk(val, nbits, signed=False):
  """A result of an operation: val wrapped to nbits, with the signedness the operation's rule gives.
  Masking first keeps a negative val from forcing signed (that rule is for values given by the user)."""
  return TwoCmplt(val & ((1 << nbits) - 1), nbits, signed=signed)

def floorDiv(a, b):
  """Floor division as a free function, as Swift floorDiv(a, b): the same as a // b."""
  return a // b

def floorMod(a, b):
  """Floor remainder as a free function, as Swift floorMod(a, b): the same as a.floorMod(b)."""
  return a.floorMod(b)

def _intSegBits(n):
  """Width of a plain-int segment (concatSegs, as Swift): n >= 0: its bit length, at least 1
  (0 is one 0 bit); n < 0: the fewest two's-complement bits, (~n).bit_length() + 1."""
  return max(n.bit_length(), 1) if n >= 0 else (~n).bit_length() + 1

def concatSegs(sgs):
  """Concatenates segments, first segment in the most significant bits. A segment is a TwoCmplt
  (its nbits bits) or a plain int (_intSegBits bits; a negative int counts as signed). The result
  is signed if any segment is (rule 2). The caller's list is not changed."""
  val, N, sgn = 0, 0, False
  for s in sgs:
    if isinstance(s, TwoCmplt):
      n, v, sg = s.nbits, s.val, s.signed
    else:
      n = _intSegBits(s)
      v, sg = s & ((1 << n) - 1), s < 0
    val, N, sgn = (val << n) | v, N + n, sgn or sg
  return _mk(val, N, signed=sgn)

def test():
  xin = TwoCmplt(-11,8, signed=True)
  cf = TwoCmplt(200,8,signed=False)
  sm = cf*xin
  sm2 = sm>>8
  sm_int = int(sm2)

  xin_bts = xin.val
  bts1 = xin.slctBts(7,4)
  bts0 = xin.slctBts(3,0)
  trm1 = (bts1*cf).joinBts(TwoCmplt(0,4, signed=True))
  trm0 = (bts0*cf)
  mlt0 = trm1 + trm0
  print(f'mlt0: {mlt0}')

  a = TwoCmplt(-11, 8, signed=True)
  sm1 = a + 3
  assert sm1 == TwoCmplt(-8, 8, signed=True), f'Error, sm1 != -8'

  sm2 = a + TwoCmplt(3,4, signed=True)
  assert sm2 == TwoCmplt(-8, 8, signed=True), f'Error, sm2 != -8'

  print(f'sm1: {sm1}, sm2: {sm2}')

  c = TwoCmplt(255, 8, signed=False)
  sm2 = c + TwoCmplt(3, 8, signed=True)

  sb1 = 3 - a
  print(f'sb1: {sb1}')

  d = a.slctBts(4,1)

  e = TwoCmplt(16,6, signed=True)
  f = a*e

  g = a.multN(e, rshift=6)

  h = a.joinBts(e)

  i = a>> 4

  x = TwoCmplt(250,8, signed=True)
  k = TwoCmplt(100,8, signed=True)
  x_k = x*k
  sm = x_k>>8

  b = TwoCmplt(127, 20, signed=True)
  assert b.bts() == '00000000000001111111', f'Error, b.bts(): {b.bts()}'
  assert b.bts('short') == '1111111', f"Error, b.bts('short'): {b.bts('short')}"
  assert a.bts() == '11110101', f'Error, a.bts(): {a.bts()}'
  assert TwoCmplt(0, 4, signed=True).bts() == '0000', f'Error, TwoCmplt(0,4, signed=True).bts(): {TwoCmplt(0,4, signed=True).bts()}'

  assert str(b) == '0x0007f (00000000000001111111)', f'Error, str(b): {str(b)}'
  assert str(a) == '0xf5 (11110101)', f'Error, str(a): {str(a)}'
  assert str(TwoCmplt(14, 8, signed=True)) == '0x0e (00001110)', f'Error, str(TwoCmplt(14,8, signed=True)): {TwoCmplt(14,8, signed=True)}'
  assert str(TwoCmplt(5, 6, signed=True)) == '0x05 (000101)', f'Error, str(TwoCmplt(5,6, signed=True)): {TwoCmplt(5,6, signed=True)}'
  assert repr(a) == str(a), f'Error, repr(a): {repr(a)}'
  assert repr([TwoCmplt(5, 6, signed=True)]) == '[0x05 (000101)]', f'Error, repr([TwoCmplt(5,6, signed=True)]): {[TwoCmplt(5,6, signed=True)]}'
  assert f'{a}' == str(a), f'Error, f-string of a: {a}'

  # slctBts(hi, lo): bits hi..lo of a = 11110101, as an unsigned (hi-lo+1)-bit value
  s = a.slctBts(4, 1)
  assert (s.bts(), s.nbits, s.signed) == ('1010', 4, False), f'Error, a.slctBts(4,1): {s}'
  s = a.slctBts(7, 4)
  assert (s.bts(), s.nbits) == ('1111', 4), f'Error, a.slctBts(7,4): {s}'
  s = a.slctBts(0, 0)
  assert (s.bts(), s.nbits) == ('1', 1), f'Error, a.slctBts(0,0): {s}'
  s = a.slctBts(7, 0)
  assert (s.val, s.nbits) == (a.val, 8), f'Error, a.slctBts(7,0): {s}'
  s = a.slctBts(7, 4, signed=True)
  assert (int(s), s.signed) == (-1, True), f'Error, a.slctBts(7,4,signed=True): {s}'
  try:
    a.slctBts(1, 4)
    assert False, 'Error, a.slctBts(1,4) should raise AssertionError'
  except AssertionError as err:
    assert 'must be >=' in str(err), f'Error, a.slctBts(1,4): {err}'

  # joinBts: self's bits above other's; signed if either is, unless given
  e = TwoCmplt(16, 6, signed=True)
  j = a.joinBts(e)
  assert (j.bts(), j.nbits, j.signed) == ('11110101010000', 14, True), f'Error, a.joinBts(e): {j}'
  j = a.joinBts(e, signed=False)
  assert (j.val, j.signed) == (0b11110101010000, False), f'Error, a.joinBts(e, signed=False): {j}'
  u1 = TwoCmplt(0b10, 2, signed=False)
  u2 = TwoCmplt(0b011, 3, signed=False)
  j = u1.joinBts(u2)
  assert (j.bts(), j.nbits, j.signed) == ('10011', 5, False), f'Error, u1.joinBts(u2): {j}'
  j = a.slctBts(7, 4).joinBts(a.slctBts(3, 0))
  assert (j.val, j.nbits) == (a.val, 8), f'Error, rejoining a\'s nibbles: {j}'

  # Arithmetic on a = -11 (8 bits); results wrap to the width shown
  def chk(r, v, n, sgn, nm):
    assert (int(r), r.nbits, r.signed) == (v, n, sgn), \
      f'Error, {nm}: {r} = {int(r)}, {r.nbits} bits, signed={r.signed}'
  u = TwoCmplt(255, 8, signed=False)
  chk(a + 3, -8, 8, True, 'a + 3')
  chk(a + TwoCmplt(3, 4, signed=True), -8, 8, True, 'a + TwoCmplt(3,4, signed=True)')
  chk(a + TwoCmplt(127, 8, signed=True), 116, 8, True, 'a + 127 (wraps)')
  chk(u + TwoCmplt(3, 8), 2, 8, False, 'unsigned 255 + unsigned 3 (wraps)')
  chk(a - 3, -14, 8, True, 'a - 3')
  chk(3 - a, 14, 8, True, '3 - a')
  chk(a - TwoCmplt(120, 8, signed=True), 125, 8, True, 'a - 120 (wraps)')
  x = TwoCmplt(5, 8, signed=True)
  y = x
  x += 3
  chk(x, 8, 8, True, 'x += 3')
  assert int(y) == 5, f'Error, x += 3 changed y, an alias of x: {y}'
  x -= 10
  chk(x, -2, 8, True, 'x -= 10')
  chk(-a, 11, 8, True, '-a')
  chk(-TwoCmplt(-128, 8, signed=True), -128, 8, True, '-(-128) (wraps)')
  chk(~a, 10, 8, True, '~a')
  chk(a & 0xF, 5, 8, True, 'a & 0xF')
  chk(a | TwoCmplt(16, 6, signed=True), -11, 8, True, 'a | 16')
  chk(a ^ 0xFF, 10, 8, True, 'a ^ 0xFF')
  chk(a >> 4, -1, 8, True, 'a >> 4 (arithmetic)')
  chk(u >> 4, 15, 8, False, 'unsigned 255 >> 4')
  chk(a << 2, -44, 8, True, 'a << 2')
  chk(a << 10, 0, 8, True, 'a << 10 (never widens, change 4)')
  assert (a << 10).ovflw, 'Error, a << 10 does not set ovflw'
  chk(a * e, -176, 14, True, 'a * 16 (6 bits)')
  chk(a.multN(e, rshift=6), -3, 8, True, 'a.multN(16, rshift=6)')
  chk((TwoCmplt(250, 8, signed=True) * TwoCmplt(100, 8, signed=True)) >> 8, -3, 16, True, '(-6 * 100) >> 8')

  # Fixed 2026-11-24: abs, int + / * TwoCmplt, int * operand, bitwise width and signedness
  chk(abs(a), 11, 8, True, 'abs(-11)')
  chk(abs(TwoCmplt(5, 8, signed=True)), 5, 8, True, 'abs(5)')
  chk(abs(TwoCmplt(-128, 8, signed=True)), -128, 8, True, 'abs(-128) (wraps)')
  chk(abs(u), 255, 8, False, 'abs(unsigned 255)')
  chk(3 + a, -8, 8, True, '3 + a')
  chk(3 * a, -33, 16, True, '3 * a')
  chk(a * 3, -33, 16, True, 'a * 3')
  chk(a * -2, 22, 16, True, 'a * -2')
  chk(a.multN(3, rshift=2), -8, 14, True, 'a.multN(3, rshift=2), rounded: (-33 + 2) >> 2 (change 6)')
  chk(u & 0xF, 15, 8, False, 'unsigned 255 & 0xF stays unsigned')
  chk(u | TwoCmplt(1, 8, signed=True), -1, 8, True, 'unsigned | signed is signed (rule 2)')
  chk(0xF & a, 5, 8, True, '0xF & a')
  chk(TwoCmplt(1, 4, signed=True) | TwoCmplt(0x100, 12, signed=True), 0x101, 12, True, '4-bit | 12-bit is 12 bits')
  chk(TwoCmplt(-1, 4, signed=True) & TwoCmplt(0x0F0, 12, signed=True), 0x0F0, 12, True, 'signed -1 (4 bits) sign-extends to 12 bits')
  chk(TwoCmplt(15, 4, signed=False) & TwoCmplt(0x0F0, 12, signed=False), 0, 12, False,
      'unsigned 15 (4 bits) zero-extends to 12 bits')

  # Carry-save adders: sum + carry (mod 2**n) equals the stated sum, for random
  # inputs of several widths and both signednesses (seeded, so failures repeat)
  import random
  rng = random.Random(1)
  csFns = [(csA3, 'a + b + c', lambda a, b, c: a + b + c),
           (csA3p1, 'a + b + c + 1', lambda a, b, c: a + b + c + 1),
           (csA2S1m1, 'a + b - c - 1', lambda a, b, c: a + b - c - 1),
           (csA2S1, 'a + b - c', lambda a, b, c: a + b - c),
           (csS3m2, '-a - b - c - 2', lambda a, b, c: -a - b - c - 2)]
  for n in (1, 4, 8, 20, 24):
    for sgn in (True, False):
      for _ in range(200):
        x, y, z = [TwoCmplt(rng.randrange(1 << n), n, signed=sgn) for _ in range(3)]
        for fn, nm, ref in csFns:
          s, cy = fn(x, y, z)
          got = (s.val + cy.val) & ((1 << n) - 1)
          want = ref(x.val, y.val, z.val) & ((1 << n) - 1)
          assert got == want, f'Error, {fn.__name__}({x}, {y}, {z}) gives {got:#x}, not {nm} = {want:#x} ({n} bits)'
          assert (s.nbits, cy.nbits) == (n, n), f'Error, {fn.__name__} output widths {s.nbits}, {cy.nbits}, not {n}'

  # Carry-save adders reject mismatched widths and plain ints
  for fn, *_ in csFns:
    for args, why in [((TwoCmplt(1, 8, signed=True), TwoCmplt(1, 8, signed=True), TwoCmplt(1, 12, signed=True)), 'widths differ'),
                      ((TwoCmplt(1, 8, signed=True), 1, TwoCmplt(1, 8, signed=True)), 'not a TwoCmplt')]:
      try:
        fn(*args)
        assert False, f'Error, {fn.__name__} should reject: {why}'
      except AssertionError as err:
        assert why in str(err), f'Error, {fn.__name__}: {err}'

  # Constructor (2026-12-04, to match Swift): default 16 bits unsigned; a negative value forces signed
  d = TwoCmplt(127)
  assert (d.nbits, d.signed, int(d)) == (16, False, 127), f'Error, TwoCmplt(127): {d.nbits} bits, signed={d.signed}'
  assert (TwoCmplt().val, TwoCmplt().nbits) == (0, 16), 'Error, TwoCmplt() is not 0, 16 bits'
  chk(TwoCmplt(-5, 8), -5, 8, True, 'TwoCmplt(-5, 8): negative forces signed')
  chk(TwoCmplt(-5, 8, signed=False), -5, 8, True, 'TwoCmplt(-5, 8, signed=False): negative still forces signed')
  chk(TwoCmplt(250, 8), 250, 8, False, 'TwoCmplt(250, 8) is unsigned')
  chk(TwoCmplt(250, 8, signed=True), -6, 8, True, 'TwoCmplt(250, 8, signed=True)')
  # Results of operations take the operation's signedness, even when the Python value is negative
  chk(~TwoCmplt(5, 8), 250, 8, False, '~ unsigned 5 stays unsigned')
  chk(TwoCmplt(3, 8) - TwoCmplt(5, 8), 254, 8, False, 'unsigned 3 - 5 wraps, stays unsigned')

  # Rule 2 (designer, 2026-12-04): a result is signed if either operand is; a negative int counts as signed
  s1 = TwoCmplt(1, 8, signed=True)
  u200 = TwoCmplt(200, 8)
  chk(u200 + s1, -55, 8, True, 'unsigned 200 + signed 1 is signed')
  chk(s1 + u200, -55, 8, True, 'signed 1 + unsigned 200 is signed')
  chk(u200 - s1, -57, 8, True, 'unsigned 200 - signed 1 is signed')
  chk(s1 - u200, 57, 8, True, 'signed 1 - unsigned 200 is signed')
  chk(3 - u200, 59, 8, False, 'int 3 - unsigned 200 stays unsigned')
  chk(u200 + (-1), -57, 8, True, 'unsigned 200 + int -1 is signed')
  chk(u200 + 1, 201, 8, False, 'unsigned 200 + int 1 stays unsigned')
  xx = TwoCmplt(200, 8); xx += s1
  chk(xx, -55, 8, True, 'unsigned += signed is signed')
  xx = TwoCmplt(200, 8); xx -= s1
  chk(xx, -57, 8, True, 'unsigned -= signed is signed')
  chk(u200 ^ s1, -55, 8, True, 'unsigned ^ signed is signed')
  chk(u200 & s1, 0, 8, True, 'unsigned & signed is signed')
  chk(u200 & -1, -56, 8, True, 'unsigned & int -1 is signed')
  chk(u200 * TwoCmplt(-1, 8), -200, 16, True, 'unsigned 200 * signed -1')
  chk(u200 * -1, -200, 16, True, 'unsigned 200 * int -1 (signed)')
  s, cy = csA3(u200, s1, TwoCmplt(0, 8))
  assert s.signed and cy.signed, 'Error, csA3 with a signed input gives unsigned outputs'
  u3 = TwoCmplt(3, 4)
  assert concatSegs([u3, s1]).signed and not concatSegs([u3, u3]).signed, 'Error, concatSegs signedness (rule 2)'
  segs = [u3, s1]; concatSegs(segs)
  assert len(segs) == 2, 'Error, concatSegs emptied the caller\'s list'

  # Change 3 (designer, 2026-12-04): multiply uses the signed values; the same cases as the Swift
  # unit test testMultiplySignedValues (Tests/TwosCmpltTests/TwosCmpltTests.swift)
  m1 = TwoCmplt(-1, 4, signed=True)
  chk(m1 * m1, 1, 8, True, '-1 * -1 (4 bits)')
  chk(u200 * TwoCmplt(3, 8), 600, 16, False, 'unsigned 200 * unsigned 3')
  chk(u200 * 3, 600, 16, False, 'unsigned 200 * int 3')

  # Change 4 (designer, 2026-12-04): ovflw = exact result does not fit; crry = carry out of the
  # top bit (subtract: 1 = no borrow); zero computed. Same cases as Swift testFlags.
  def flg(r, v, ov, cy, nm):
    assert (int(r), r.ovflw, r.crry) == (v, ov, cy), \
      f'Error, {nm}: {int(r)}, ovflw={r.ovflw}, crry={r.crry}; expected {v}, {ov}, {cy}'
  s127, sm1 = TwoCmplt(127, 8, signed=True), TwoCmplt(-1, 8)
  flg(s127 + 1, -128, True, False, 'signed 127 + 1')
  flg(sm1 + sm1, -2, False, True, 'signed -1 + -1')
  u255 = TwoCmplt(255, 8)
  flg(u255 + 1, 0, True, True, 'unsigned 255 + 1')
  assert (u255 + 1).zero and not u255.zero, 'Error, zero flag'
  flg(TwoCmplt(3, 8) - TwoCmplt(5, 8), 254, True, False, 'unsigned 3 - 5 (borrow)')
  flg(TwoCmplt(5, 8) - TwoCmplt(3, 8), 2, False, True, 'unsigned 5 - 3 (no borrow)')
  flg(u200 + s1, -55, True, False, 'unsigned 200 + signed 1 (201 does not fit signed 8 bits)')
  xx = TwoCmplt(127, 8, signed=True); xx += 1
  flg(xx, -128, True, False, 'signed 127 += 1')
  flg(a << 2, -44, False, False, '-11 << 2')
  flg(a << 4, 80, True, False, '-11 << 4 = -176 does not fit')
  flg(u200 << 1, 144, True, False, 'unsigned 200 << 1 = 400 does not fit')
  flg(-TwoCmplt(-128, 8), -128, True, False, '-(-128)')
  flg(u200 * 3, 600, False, False, 'unsigned 200 * 3 (full width fits)')

  # Change 6 (designer, 2026-12-04): result width the wider operand's; multiply the sum, or with
  # Glbls.mltTruncate the wider width keeping the top bits. Same cases as Swift testWidths.
  chk(TwoCmplt(15, 4) & TwoCmplt(0x0F0, 12), 0, 12, False, 'unsigned 4-bit & 12-bit is 12 bits')
  chk(TwoCmplt(-11, 8).multN(TwoCmplt(16, 6, signed=True), rshift=6), -3, 8, True, 'multN(-11, 16, 6): (-176 + 32) >> 6')
  for flag in (True, 'true', 1):
    Glbls.mltTruncate = flag
    chk(TwoCmplt(-64, 8) * TwoCmplt(64, 12, signed=True), -16, 12, True, f'truncating (mltTruncate={flag!r}) 8-bit -64 * 12-bit 64: -4096 >> 8')
  chk(TwoCmplt(1024, 12, signed=True) * TwoCmplt(64, 8, signed=True), 256, 12, True, 'truncating 1024 * 64: 65536 >> 8')
  Glbls.mltTruncate = False
  chk(TwoCmplt(-64, 8) * TwoCmplt(64, 12, signed=True), -4096, 20, True, 'full 8-bit * 12-bit is 20 bits')

  # Parity with Swift (2026-12-04): /, %, saturating add, reductions, comparisons, Swift-named
  # methods. Same cases as Swift testParity (Tests/TwosCmpltTests/TwosCmpltTests.swift).
  s8 = lambda v: TwoCmplt(v, 8, signed=True)
  chk(TwoCmplt(-7, 8) / s8(2), -3, 8, True, '-7 / 2 truncates toward 0')
  chk(TwoCmplt(-7, 8) % s8(2), -1, 8, True, '-7 % 2 has the sign of -7')
  chk(TwoCmplt(7, 8) % s8(-2), 1, 8, True, '7 % -2')
  flg(u200 / TwoCmplt(0, 8), 255, True, False, 'unsigned 200 / 0 saturates to all ones')
  flg(s8(-5) / s8(0), -128, True, False, '-5 / 0 saturates to the most negative')
  flg(s8(5) / s8(0), 127, True, False, '5 / 0 saturates to the largest')
  flg(s8(-128) / s8(-1), -128, True, False, '-128 / -1 overflows')
  chk(u200 / 3, 66, 8, False, 'unsigned 200 / int 3')
  Glbls.addMode = 'saturate'
  flg(s8(127) + 1, 127, True, False, 'saturating 127 + 1')
  flg(s8(-128) - 1, -128, True, True, 'saturating -128 - 1')
  flg(TwoCmplt(255, 8) + 1, 255, True, True, 'saturating unsigned 255 + 1')
  flg(TwoCmplt(3, 8) - TwoCmplt(5, 8), 0, True, False, 'saturating unsigned 3 - 5')
  Glbls.addMode = 'overflow'
  assert (TwoCmplt(0xFF, 8).andR(), TwoCmplt(0xFE, 8).andR(), TwoCmplt(0, 8).orR(), TwoCmplt(0b1011, 4).xorR()) == (1, 0, 0, 1), 'Error, reductions'
  x = TwoCmplt(-11, 8)
  assert x.selBit(0) == 1 and x.selBits(7, 4).val == 15, 'Error, selBit / selBits'
  chk(x.setBit(0, 0), -12, 8, True, 'setBit(0, 0) of -11')
  chk(x.setBits(0b11, 3, 2), -4, 8, True, 'setBits(3, 3, 2) of -12')
  chk(TwoCmplt(0, 8).set(300), 44, 8, False, 'set(300) wraps to 8 bits')
  chk(TwoCmplt(-11, 8).setNbits(12), -11, 12, True, 'setNbits(12) sign-extends')
  chk(TwoCmplt(-11, 8).setNbits(4), 5, 4, True, 'setNbits(4) keeps the low 4 bits')
  assert (u200.toDbl(), TwoCmplt(-11, 8).toDbl()) == (200.0, -11.0), 'Error, toDbl'
  assert (TwoCmplt(-11, 8).hex(), TwoCmplt(-11, 8).bin()) == ('f5', '11110101'), 'Error, hex / bin'
  assert TwoCmplt(5, 8) != TwoCmplt(5, 12) and TwoCmplt(5, 8) == s8(5) and TwoCmplt(5, 8) == 5, 'Error, == (width and value)'
  assert TwoCmplt(255, 8) != -1 and TwoCmplt(255, 8) != s8(-1), 'Error, unsigned 255 is not -1'
  assert u200 < 300 and u200 > -1 and s8(-1) < u200, 'Error, comparison with an int'
  chk(3 - u200, 59, 8, False, 'int 3 - unsigned 200 wraps')
  chk(10 + u200, 210, 8, False, 'int 10 + unsigned 200')
  chk(2 * u200, 400, 16, False, 'int 2 * unsigned 200')
  flg(abs(s8(-128)), -128, True, False, 'abs(-128) overflows')
  chk(u200.sgnd(), -56, 8, True, 'sgnd'); chk(s8(-11).unsgnd(), 245, 8, False, 'unsgnd')
  chk(s8(-11).resize(12), -11, 12, True, 'resize(12)'); chk(s8(-11).trunc(4), 5, 4, True, 'trunc(4)')
  flg(TwoCmplt(1, 8) << 70, 0, True, False, '1 << 70 overflows')
  chk(s8(-11) >> 70, -1, 8, True, '-11 >> 70')
  q = [TwoCmplt(v, 8) for v in (1, 2, 3, 4)]
  assert (int(csAddN(q)), int(csAdd2Subt1([q[3], q[1], q[0]])), int(csAdd3Subt1(q))) == (10, 5, 2), 'Error, csAddN / csAdd2Subt1 / csAdd3Subt1'

  # Floor division (designer, 2026-12-04): // and floorDiv round toward minus infinity.
  # Same cases as Swift testFloorDivConcat.
  chk(TwoCmplt(-7, 8) // s8(2), -4, 8, True, '-7 // 2 = -4 (/ gives -3)')
  chk(TwoCmplt(7, 8).floorDiv(s8(-2)), -4, 8, True, '7 floorDiv -2 = -4')
  chk(floorDiv(TwoCmplt(7, 8), s8(-2)), -4, 8, True, 'floorDiv(7, -2) = -4')
  chk(TwoCmplt(7, 8) // s8(2), 3, 8, True, '7 // 2')
  chk(TwoCmplt(-8, 8) // s8(2), -4, 8, True, '-8 // 2 (exact)')
  chk(u200 // 3, 66, 8, False, 'unsigned 200 // int 3')
  chk(TwoCmplt(-7, 4) // TwoCmplt(2, 8), -4, 8, True, '-7 (4 bits) // 2 (8 bits) is 8 bits')
  flg(s8(-5) // s8(0), -128, True, False, '-5 // 0 saturates as /')
  flg(s8(-128) // s8(-1), -128, True, False, '-128 // -1 overflows')
  chk(TwoCmplt(-7, 8).floorMod(s8(2)), 1, 8, True, '-7 floorMod 2 = 1 (% gives -1)')
  chk(floorMod(TwoCmplt(7, 8), s8(-2)), -1, 8, True, 'floorMod(7, -2) = -1')
  chk(u200.floorMod(3), 2, 8, False, 'unsigned 200 floorMod int 3')
  for av, bv in ((-7, 2), (7, -2), (-7, -2), (7, 2), (-128, 3)):
    q, r = s8(av) // s8(bv), s8(av).floorMod(s8(bv))
    assert int(q) * bv + int(r) == av, f'Error, (a // b) * b + floorMod(a, b) != a for {av}, {bv}'
  # concatSegs with plain-int segments (designer, 2026-12-04)
  chk(concatSegs([TwoCmplt(3, 4), 5]), 0b0011101, 7, False, 'concat 4-bit 3, int 5 (3 bits)')
  chk(concatSegs([TwoCmplt(1, 2), -1]), 3, 3, True, 'concat 2-bit 1, int -1 (1 bit): 011, signed')
  chk(concatSegs([-3, TwoCmplt(0, 2)]), -12, 5, True, 'concat int -3 (3 bits 101), 2-bit 0: 10100')
  chk(concatSegs([TwoCmplt(1, 1), 0]), 2, 2, False, 'concat 1-bit 1, int 0 (one 0 bit)')

  cf = TwoCmplt(200,8,signed=False)
  sm = cf*a
  sm2 = sm>>8
  sm_int = int(sm2)

  return 0

if __name__ == '__main__':
  test()
  a = 1
