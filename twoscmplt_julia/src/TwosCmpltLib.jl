"""
    TwosCmpltLib

Fast two's-complement fixed-point arithmetic, compatible with the Python library
(CarrySave lib/TwosCmpltLib.py, class `TwoCmplt`) and the Swift library (TwosCmplt
Sources/SharedTypes/TwoCmplt.swift). Verified case by case against the shared vectors
(CarrySave tests/twoscmplt_vectors.yaml) by test/runtests.jl.

A `TwoCmplt` is an isbits immutable struct: the masked bit pattern in `val::Int64`, the
width `nbits`, the `signed` flag, and the `ovflw`/`crry` flags set by the producing
operation (`zero` is computed). Semantics follow the Python reference exactly:
`+`/`-` take the wider operand's width and are signed if EITHER operand is signed;
`*` and `multN` give `na+nb` bits of the signed values; `<<` never widens; `>>` is
arithmetic on the signed value; `%` keeps the sign of the dividend and `mod`/`floormodq`
the sign of the divisor; `/` and `fdivq` saturate on a zero divisor while `%`/`floormodq`
throw; modes (truncate, round, saturate) are keyword arguments, not globals.

Limits: nbits <= 63 (the signed range fits Int64). Sums are exact while the operands fit
Int64; products are exact while na+nb <= 63 bits. The vectors use widths 1-24.
"""
module TwosCmpltLib

export TwoCmplt, zero, sgnval, msk, cmpl2int, int2cmpl,
       add, sub, mul, divq, fdivq, remq, floormodq, multN,
       neg, inv, absq, concatSegs,
       csA3, csA3p1, csA2S1m1, csA2S1, csS3m2, csAddN, csAdd2Subt1, csAdd3Subt1,
       sgnd, unsgnd, resize, trunc, setNbits, setBit, setBits, set,
       slctBts, selBit, selBits, joinBts, getBts,
       andR, orR, xorR, toDbl, hex, bin, bts

struct TwoCmplt
    val::Int64
    nbits::UInt8
    signed::Bool
    ovflw::Bool
    crry::Bool
end

# The struct's implicit inner constructor TwoCmplt(val, nbits, signed, ovflw, crry) is the
# raw one (no masking): internal results are masked by `mk` before they get here.

"""
    TwoCmplt(val; nbits = 16, signed = false)

The user constructor: masks `val` to `nbits`; a negative `val` forces `signed` (as in
Python `__init__` and Swift `init`). Operation results are built with `mk` instead, which
masks first so a negative value never forces signed.
"""
TwoCmplt(val::Integer; nbits::Integer = 16, signed::Bool = false) =
    TwoCmplt(Int64(val) & msk(nbits), UInt8(nbits), signed || val < 0, false, false)

"""msk(n): the n-bit mask (1<<n)-1 as Int64, computed in UInt64 (avoids the signed-shift
trap at n=63, where `Int64(1) << 63` is negative)."""
@inline msk(n::Integer) = reinterpret(Int64, (oneunit(UInt64) << n) - oneunit(UInt64))

"""mk(val, n, sgn[, ov, cy]): a result — `val` masked to n bits, width n, signedness sgn,
flags ov (ovflw) and cy (crry)."""
@inline mk(val::Int64, n::Integer, sgn::Bool, ov::Bool = false, cy::Bool = false) =
    TwoCmplt(val & msk(n), UInt8(n), sgn, ov, cy)

@inline cmpl2int(x::Int64, n::Integer) = (x & msk(n - 1)) - (x & (Int64(1) << (n - 1)))
@inline int2cmpl(x::Integer, n::Integer) = x & msk(n)
@inline sgnval(a::TwoCmplt) = a.signed ? cmpl2int(a.val, a.nbits) : a.val
@inline zero(a::TwoCmplt) = a.val == 0

@inline function fits(x::Int64, n::Integer, sgn::Bool)
    sgn ? (-(Int64(1) << (n - 1)) <= x <= (Int64(1) << (n - 1)) - 1) : (0 <= x <= msk(n))
end

@inline function clampv(x::Int64, n::Integer, sgn::Bool)
    lo, hi = sgn ? (-(Int64(1) << (n - 1)), (Int64(1) << (n - 1)) - 1) : (0, msk(n))
    min(max(x, lo), hi)
end

# ---------------------------------------------------------------- add / sub
# Python _addSub: N the wider width (an int takes self's); exact the signed sum/difference;
# pa, pb the N-bit patterns; raw = pa+pb (add) or pa + (~pb & m) + 1 (sub, so crry = 1 means
# no borrow); ovflw = the exact result does not fit; crry = bit N of raw; :saturate mode
# clamps an overflowing result.
function addsub(sa::Int64, sb::Int64, N::Int64, sgn::Bool, sub::Bool, mode::Symbol)
    m = msk(N)
    pa, pb = sa & m, sb & m
    exact = sub ? sa - sb : sa + sb
    raw = sub ? pa + (~pb & m) + 1 : pa + pb
    ov = !fits(exact, N, sgn)
    cy = ((raw >> N) & 1) == 1
    v = (ov && mode === :saturate) ? clampv(exact, N, sgn) : exact & m
    mk(v, N, sgn, ov, cy)
end

add(a::TwoCmplt, b::TwoCmplt; mode::Symbol = :overflow) =
    addsub(sgnval(a), sgnval(b), Int64(max(a.nbits, b.nbits)), a.signed | b.signed, false, mode)
sub(a::TwoCmplt, b::TwoCmplt; mode::Symbol = :overflow) =
    addsub(sgnval(a), sgnval(b), Int64(max(a.nbits, b.nbits)), a.signed | b.signed, true, mode)
add(a::TwoCmplt, b::Int64; mode::Symbol = :overflow) =
    addsub(sgnval(a), b, Int64(a.nbits), a.signed | (b < 0), false, mode)
sub(a::TwoCmplt, b::Int64; mode::Symbol = :overflow) =
    addsub(sgnval(a), b, Int64(a.nbits), a.signed | (b < 0), true, mode)
add(a::Int64, b::TwoCmplt; mode::Symbol = :overflow) = add(b, a; mode = mode)
# Python __rsub__ (int - TwoCmplt): rev swaps the operands of the subtract.
sub(a::Int64, b::TwoCmplt; mode::Symbol = :overflow) =
    addsub(a, sgnval(b), Int64(b.nbits), (a < 0) | b.signed, true, mode)

# ---------------------------------------------------------------- mul / multN
function mul(a::TwoCmplt, b::TwoCmplt; truncate::Bool = false)
    N0 = Int64(a.nbits) + Int64(b.nbits)
    sgn = a.signed | b.signed
    vl = sgnval(a) * sgnval(b)
    if truncate   # Python change 6 / Swift: max(na,nb) bits, the top bits of the product
        vl >>= min(a.nbits, b.nbits)
        N0 = max(Int64(a.nbits), Int64(b.nbits))
    end
    mk(vl, N0, sgn, !fits(vl, N0, sgn))
end
# An int operand is taken at self's width and signedness (Python __mul__, _divOperand).
mul(a::TwoCmplt, b::Int64; truncate::Bool = false) =
    mul(a, TwoCmplt(b; nbits = a.nbits, signed = a.signed); truncate = truncate)

function multN(a::TwoCmplt, b::TwoCmplt; rshift::Int64 = 0, roundmode::Symbol = :round)
    N0 = Int64(a.nbits) + Int64(b.nbits)
    sgn = a.signed | b.signed
    vl = sgnval(a) * sgnval(b)
    N = N0
    if rshift != 0   # Python `if rshift:` — rshift 0 means no shift at all
        vl = roundmode === :round ? vl + (Int64(1) << (rshift - 1)) : vl
        vl >>= rshift
        N = N0 - rshift
    end
    mk(vl, N, sgn, !fits(vl, N, sgn))
end
multN(a::TwoCmplt, b::Int64; kwargs...) =
    multN(a, TwoCmplt(b; nbits = a.nbits, signed = a.signed); kwargs...)

# ---------------------------------------------------------------- div / mod
# Python __truediv__: quotient truncated toward zero, the wider width, signed if either;
# divide by 0 saturates (signed: largest if a > 0 else most negative; unsigned: all ones)
# and sets ovflw.
function divq(a::TwoCmplt, b::TwoCmplt)
    N = Int64(max(a.nbits, b.nbits))
    sgn = a.signed | b.signed
    sa, sb = sgnval(a), sgnval(b)
    if sb == 0
        q = sgn ? (sa > 0 ? (Int64(1) << (N - 1)) - 1 : -(Int64(1) << (N - 1))) : msk(N)
        return mk(q, N, sgn, true)
    end
    q = div(sa, sb)   # Julia div truncates toward zero
    mk(q, N, sgn, !fits(q, N, sgn))
end
divq(a::TwoCmplt, b::Int64) = divq(a, TwoCmplt(b; nbits = a.nbits, signed = a.signed))

# Python __floordiv__: floor quotient; by 0, the same as __truediv__.
function fdivq(a::TwoCmplt, b::TwoCmplt)
    N = Int64(max(a.nbits, b.nbits))
    sgn = a.signed | b.signed
    sa, sb = sgnval(a), sgnval(b)
    sb == 0 && return divq(a, b)
    q = fld(sa, sb)   # Julia fld floors
    mk(q, N, sgn, !fits(q, N, sgn))
end
fdivq(a::TwoCmplt, b::Int64) = fdivq(a, TwoCmplt(b; nbits = a.nbits, signed = a.signed))

# Python __mod__ (%): remainder with the sign of the dividend; 0 raises.
function remq(a::TwoCmplt, b::TwoCmplt)
    sb = sgnval(b)
    sb == 0 && throw(DivideError("TwoCmplt % 0"))
    mk(rem(sgnval(a), sb), Int64(max(a.nbits, b.nbits)), a.signed | b.signed)
end
remq(a::TwoCmplt, b::Int64) = remq(a, TwoCmplt(b; nbits = a.nbits, signed = a.signed))

# Python floorMod: remainder with the sign of the divisor, a - b * floor(a/b); 0 raises.
function floormodq(a::TwoCmplt, b::TwoCmplt)
    sb = sgnval(b)
    sb == 0 && throw(DivideError("TwoCmplt floorMod 0"))
    mk(mod(sgnval(a), sb), Int64(max(a.nbits, b.nbits)), a.signed | b.signed)
end
floormodq(a::TwoCmplt, b::Int64) = floormodq(a, TwoCmplt(b; nbits = a.nbits, signed = a.signed))

# ---------------------------------------------------------------- unary
neg(a::TwoCmplt) = mk(-sgnval(a), a.nbits, true, !fits(-sgnval(a), a.nbits, true))
inv(a::TwoCmplt) = mk(~a.val, a.nbits, a.signed)
absq(a::TwoCmplt) = mk(abs(sgnval(a)), a.nbits, a.signed,
                       !fits(abs(sgnval(a)), a.nbits, a.signed))

# ---------------------------------------------------------------- bitwise
# Python _bitwise: N the wider width; signed operands sign-extended to N as patterns before
# combining; signed if either (a negative int counts as signed). With an int operand N =
# self's width, va = self's raw pattern, vb = int & mask.
@inline function bw(a::TwoCmplt, b::TwoCmplt, opfn::Function)
    N = Int64(max(a.nbits, b.nbits))
    mk(opfn(int2cmpl(sgnval(a), N), int2cmpl(sgnval(b), N)), N, a.signed | b.signed)
end
@inline function bwi(a::TwoCmplt, i::Int64, opfn::Function)
    mk(opfn(a.val, i & msk(a.nbits)), a.nbits, a.signed | (i < 0))
end
and(a::TwoCmplt, b::TwoCmplt) = bw(a, b, (x, y) -> x & y)
or(a::TwoCmplt, b::TwoCmplt) = bw(a, b, (x, y) -> x | y)
xoro(a::TwoCmplt, b::TwoCmplt) = bw(a, b, (x, y) -> x ⊻y)
and(a::TwoCmplt, i::Int64) = bwi(a, i, (x, y) -> x & y)
or(a::TwoCmplt, i::Int64) = bwi(a, i, (x, y) -> x | y)
xoro(a::TwoCmplt, i::Int64) = bwi(a, i, (x, y) -> x ⊻y)

# ---------------------------------------------------------------- shifts
# Python __lshift__: the EXACT value sa*2^k (arbitrary precision) is masked for the result
# and tested for fits — an Int64 shift would wrap and misreport ovflw for far shifts
# (the vectors include k up to 70). Exactness: sa == 0 -> 0; k >= n -> the pattern is 0 and
# |exact| >= 2^n never fits; k < n -> Int128 holds sa*2^k (|sa| < 2^n, n <= 63).
function shl(a::TwoCmplt, k::Integer)
    sa = sgnval(a)
    n = a.nbits
    sa == 0 && return mk(0, n, a.signed, false)
    k >= n && return mk(0, n, a.signed, true)
    ex = Int128(sa) << k
    ov = if a.signed
            !(-(Int128(1) << (n - 1)) <= ex <= (Int128(1) << (n - 1)) - 1)
         else
            !(0 <= ex <= Int128(msk(n)))
         end
    mk(Int64(ex & msk(n)), n, a.signed, ov)
end

# Python __rshift__: arithmetic shift of the exact signed value; k >= 64 sign-fills.
function shr(a::TwoCmplt, k::Integer)
    sa = sgnval(a)
    mk(k >= 64 ? (sa < 0 ? -1 : 0) : sa >> k, a.nbits, a.signed)
end

# ---------------------------------------------------------------- comparisons
# Python: < <= > >= compare the signed values; == also needs equal widths (an int compares
# by value only); != is not ==. Flags are never compared.
Base.:(==)(a::TwoCmplt, b::TwoCmplt) = sgnval(a) == sgnval(b) && a.nbits == b.nbits
Base.:(==)(a::TwoCmplt, b::Int64) = sgnval(a) == b
Base.:(==)(a::Int64, b::TwoCmplt) = a == sgnval(b)
Base.:(!=)(a::TwoCmplt, b::TwoCmplt) = !(a == b)
Base.:(!=)(a::TwoCmplt, b::Int64) = !(a == b)
Base.:(!=)(a::Int64, b::TwoCmplt) = !(a == b)
Base.:<(a::TwoCmplt, b::TwoCmplt) = sgnval(a) < sgnval(b)
Base.:<(a::TwoCmplt, b::Int64) = sgnval(a) < b
Base.:<(a::Int64, b::TwoCmplt) = a < sgnval(b)
Base.:<=(a::TwoCmplt, b::TwoCmplt) = sgnval(a) <= sgnval(b)
Base.:<=(a::TwoCmplt, b::Int64) = sgnval(a) <= b
Base.:<=(a::Int64, b::TwoCmplt) = a <= sgnval(b)
Base.:>(a::TwoCmplt, b::TwoCmplt) = sgnval(a) > sgnval(b)
Base.:>(a::TwoCmplt, b::Int64) = sgnval(a) > b
Base.:>(a::Int64, b::TwoCmplt) = a > sgnval(b)
Base.:>=(a::TwoCmplt, b::TwoCmplt) = sgnval(a) >= sgnval(b)
Base.:>=(a::TwoCmplt, b::Int64) = sgnval(a) >= b
Base.:>=(a::Int64, b::TwoCmplt) = a >= sgnval(b)

# ---------------------------------------------------------------- operators
Base.:+(a::TwoCmplt, b::TwoCmplt) = add(a, b)
Base.:-(a::TwoCmplt, b::TwoCmplt) = sub(a, b)
Base.:+(a::TwoCmplt, b::Int64) = add(a, b)
Base.:-(a::TwoCmplt, b::Int64) = sub(a, b)
Base.:+(a::Int64, b::TwoCmplt) = add(b, a)
Base.:-(a::Int64, b::TwoCmplt) = sub(a, b)
Base.:*(a::TwoCmplt, b::TwoCmplt) = mul(a, b)
Base.:*(a::TwoCmplt, b::Int64) = mul(a, b)
Base.:*(a::Int64, b::TwoCmplt) = mul(b, a)
Base.:/(a::TwoCmplt, b::TwoCmplt) = divq(a, b)
Base.:/(a::TwoCmplt, b::Int64) = divq(a, b)
Base.:%(a::TwoCmplt, b::TwoCmplt) = remq(a, b)
Base.:%(a::TwoCmplt, b::Int64) = remq(a, b)
Base.:&(a::TwoCmplt, b::TwoCmplt) = and(a, b)
Base.:&(a::TwoCmplt, b::Int64) = and(a, b)
Base.:|(a::TwoCmplt, b::TwoCmplt) = or(a, b)
Base.:|(a::TwoCmplt, b::Int64) = or(a, b)
Base.xor(a::TwoCmplt, b::TwoCmplt) = xoro(a, b)
Base.xor(a::TwoCmplt, b::Int64) = xoro(a, b)
Base.:<<(a::TwoCmplt, k::Integer) = shl(a, k)
Base.:>>(a::TwoCmplt, k::Integer) = shr(a, k)
Base.:-(a::TwoCmplt) = neg(a)
Base.:~(a::TwoCmplt) = inv(a)
Base.abs(a::TwoCmplt) = absq(a)

# ---------------------------------------------------------------- reductions, bits
andR(a::TwoCmplt) = Int(a.val == msk(a.nbits))
orR(a::TwoCmplt) = Int(a.val != 0)
xorR(a::TwoCmplt) = count_ones(a.val) & 1
selBit(a::TwoCmplt, n::Integer) = Int((a.val >> n) & 1)

function slctBts(a::TwoCmplt, n1::Integer, n2::Integer; signed::Bool = false)
    n1 >= n2 || throw(ArgumentError("slctBts: first arg n1 must be >= n2"))
    sz = n1 - n2 + 1
    mk((a.val >> n2) & msk(sz), sz, signed)
end
selBits(a::TwoCmplt, n1::Integer, n2::Integer) = slctBts(a, n1, n2)
joinBts(a::TwoCmplt, b::TwoCmplt) =
    mk(a.val << b.nbits | b.val, Int64(a.nbits) + Int64(b.nbits), a.signed | b.signed)
getBts(a::TwoCmplt) = mk(a.val, a.nbits, false)

setBit(a::TwoCmplt, val::Integer, n1::Integer) =
    mk((a.val & ~(Int64(1) << n1)) | ((val & 1) << n1), a.nbits, a.signed)

function setBits(a::TwoCmplt, val::Integer, n1::Integer, n2::Integer)
    n1 >= n2 || throw(ArgumentError("setBits: first arg n1 must be >= n2"))
    m = msk(n1 - n2 + 1)
    mk((a.val & ~(m << n2)) | ((val & m) << n2), a.nbits, a.signed)
end

# Python set: masks the value, keeps the signed flag (does NOT force signed for a negative).
set(a::TwoCmplt, value::Integer) = mk(value, a.nbits, a.signed)

# Python setNbits: keeps the value (sign-extended), forces signed when the value is negative.
function setNbits(a::TwoCmplt, n::Integer)
    v = sgnval(a)
    mk(v, n, a.signed || v < 0)
end

# Python resize: keeps the signed flag as-is.
resize(a::TwoCmplt, n::Integer) = mk(sgnval(a), n, a.signed)

# Python trunc: masks to n bits, keeps the signed flag.
trunc(a::TwoCmplt, n::Integer) = mk(a.val, n, a.signed)

sgnd(a::TwoCmplt) = mk(a.val, a.nbits, true)
unsgnd(a::TwoCmplt) = mk(a.val, a.nbits, false)

# ---------------------------------------------------------------- converts
toDbl(a::TwoCmplt) = Float64(sgnval(a))
hex(a::TwoCmplt) = string(a.val, base = 16, pad = div(Int(a.nbits) + 3, 4))
bin(a::TwoCmplt) = string(a.val, base = 2, pad = Int(a.nbits))
bts(a::TwoCmplt) = bin(a)

# Python _intSegBits: a plain-int segment's width — n >= 0: its bit length, at least 1;
# n < 0: the fewest two's-complement bits, (~n).bit_length() + 1.
@inline intSegBits(n::Int64) = n >= 0 ? max(64 - leading_zeros(n), 1) : (64 - leading_zeros(~n)) + 1

function concatSegs(segs)
    val, N, sgn = Int64(0), Int64(0), false
    for s in segs
        n, v, sg = if s isa TwoCmplt
                       Int64(s.nbits), s.val, s.signed
                   else
                       nn = intSegBits(s); nn, s & msk(nn), s < 0
                   end
        val, N, sgn = (val << n) | v, N + n, sgn | sg
    end
    mk(val, N, sgn)
end

# ---------------------------------------------------------------- carry-save adders
# Python csA3 & co: patterns at one common width (checked); sum = XOR, carry = majority
# shifted left one, masked; signedness = OR of the inputs (the Python _bitwise chain gives
# the same); flags false. csS3m2 in Python returns raw ints; here everything is TwoCmplt.
@inline function _csChk(a::TwoCmplt, b::TwoCmplt, c::TwoCmplt)
    a.nbits == b.nbits == c.nbits ||
        throw(ArgumentError("CSA input widths differ: $(a.nbits), $(b.nbits), $(c.nbits)"))
    return a.nbits
end

function csA3(a::TwoCmplt, b::TwoCmplt, c::TwoCmplt)
    n = _csChk(a, b, c)
    m = msk(n)
    sgn = a.signed | b.signed | c.signed
    sum = mk((a.val ⊻b.val ⊻c.val) & m, n, sgn)
    crry = mk((((a.val & b.val) | (a.val & c.val) | (b.val & c.val)) << 1) & m, n, sgn)
    (sum, crry)
end

function csA3p1(a::TwoCmplt, b::TwoCmplt, c::TwoCmplt)
    n = _csChk(a, b, c)
    m = msk(n)
    sgn = a.signed | b.signed | c.signed
    sum = mk((a.val ⊻b.val ⊻c.val) & m, n, sgn)
    maj = (a.val & b.val) | (a.val & c.val) | (b.val & c.val)
    crry = mk(((maj << 1) | 1) & m, n, sgn)
    (sum, crry)
end

function csA2S1m1(a::TwoCmplt, b::TwoCmplt, c::TwoCmplt)
    n = _csChk(a, b, c)
    m = msk(n)
    sgn = a.signed | b.signed | c.signed
    ci = ~c.val & m
    sum = mk((a.val ⊻b.val ⊻ci) & m, n, sgn)
    maj = (a.val & b.val) | (a.val & ci) | (b.val & ci)
    crry = mk((maj << 1) & m, n, sgn)
    (sum, crry)
end

function csA2S1(a::TwoCmplt, b::TwoCmplt, c::TwoCmplt)
    n = _csChk(a, b, c)
    m = msk(n)
    sgn = a.signed | b.signed | c.signed
    ci = ~c.val & m
    sum = mk((a.val ⊻b.val ⊻ci) & m, n, sgn)
    maj = (a.val & b.val) | (a.val & ci) | (b.val & ci)
    crry = mk(((maj << 1) | 1) & m, n, sgn)
    (sum, crry)
end

function csS3m2(a::TwoCmplt, b::TwoCmplt, c::TwoCmplt)
    n = _csChk(a, b, c)
    m = msk(n)
    sgn = a.signed | b.signed | c.signed
    ai, bi, ci = ~a.val & m, ~b.val & m, ~c.val & m
    sum = mk((ai ⊻bi ⊻ci) & m, n, sgn)
    maj = (ai & bi) | (ai & ci) | (bi & ci)
    crry = mk(((maj << 1) | 1) & m, n, sgn)
    (sum, crry)
end

# Swift-named sums: each ends with the carry-propagate add, so the result is the plain sum
# at the inputs' width (Python csAddN & co, with the add's flags).
function csAddN(csin)
    s, c = csA3(csin[1], csin[2], csin[3])
    for i in 4:length(csin)
        s, c = csA3(s, c, csin[i])
    end
    add(s, c)
end

function csAdd2Subt1(csin)
    s, c = csA2S1(csin[1], csin[2], csin[3])   # a + b - c
    add(s, c)
end

function csAdd3Subt1(csin)
    s, c = csA3(csin[1], csin[2], csin[3])
    s, c = csA2S1(s, c, csin[4])               # a + b + c - d
    add(s, c)
end

end # module TwosCmpltLib