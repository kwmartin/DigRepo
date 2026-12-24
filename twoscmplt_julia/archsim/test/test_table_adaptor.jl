# Test of the 2-D-bus adaptor the fast simulator relies on (handoff plan
# ~/.claude/plans/julia-archsim-fast-sim.md section 4; validated 2026-12-09, recreated 2026-12-09).
#
# A 16x24 table net D[15:0][23:0] is 384 bits: field k (coefficient k, 0-based) occupies flat bits
# 24k..24k+23. Part 1 reproduces the validated BigInt adaptor. Part 2 checks the same mapping
# through the flat UInt64 word storage the shipping simulator uses (net n owns words
# [off+1 .. off+cld(width,64)]; bit b is netval[off+(b>>6)+1], bit position b&63).
#
# Run from the TwosCmpltLib root:
#   julia --startup-file=no test/test_table_adaptor.jl

using Random

const Table = NTuple{16, UInt32}          # 16 coefficients of 24 bits (32-bit lanes)
const MASK24 = (BigInt(1) << 24) - 1

to_table(v::BigInt)  = ntuple(k -> UInt32((v >> (24*(k-1))) & MASK24), 16)
from_table(t::Table) = begin v = BigInt(0); for k in 1:16; v |= BigInt(t[k]) << (24*(k-1)); end; v end
getbit(v::BigInt, b) = (v >> b) & 1

# --- the flat-word storage the fast simulator uses -------------------------------

"""Words a net of `width` bits occupies: cld(width, 64)."""
nwords(width::Int) = cld(width, 64)

"""Bit `b` of a net stored in `words` (0-based word index within the net, little-endian)."""
flat_getbit(words::Vector{UInt64}, b::Int) = (words[(b >> 6) + 1] >> (b & 63)) & 1

"""Set bit `b` of `words` to `bit` (0/1)."""
function flat_setbit!(words::Vector{UInt64}, b::Int, bit::UInt64)
    w = (b >> 6) + 1
    words[w] = (words[w] & ~(one(UInt64) << (b & 63))) | ((bit & 1) << (b & 63))
end

"""The 16 fields of a 384-bit table net, read from flat words."""
flat_fields(words::Vector{UInt64}) = ntuple(k -> begin
    lo = 24*(k-1)                       # field k starts at flat bit 24(k-1)
    v = UInt64(0)
    for j in 0:23
        v |= UInt64(flat_getbit(words, lo + j)) << j
    end
    UInt32(v)
end, 16)

# --- cases: zeros, all-ones, a per-field pattern, single-bit walks ----------------

cases = Vector{BigInt}()
push!(cases, BigInt(0))
push!(cases, (BigInt(1) << 384) - 1)
# per-field pattern: field k = (k*7+3) mod 256, plus the top bit of field 15
pat = sum(BigInt((7k + 3) % 256) << (24k) for k in 0:15) | (BigInt(1) << 383)
push!(cases, pat)
for b in 0:383                          # single-bit walks
    push!(cases, BigInt(1) << b)
end
# a few pseudo-random 384-bit values
s = MersenneTwister(42)
rnd384() = begin
    ws = [rand(s, UInt64) for _ in 1:6]
    sum(BigInt(ws[w]) << (64(w-1)) for w in 1:6) & ((BigInt(1) << 384) - 1)
end
append!(cases, [rnd384() for _ in 1:8])

nbad = 0
for v in cases
    t = to_table(v)
    # value -> table -> value round trip
    from_table(t) == v || (println("round trip failed for ", string(v, base=16)[1:17], "..."); global nbad += 1)
    # every field fits 24 bits (UInt32 lane) and matches the flat words. The words are built
    # here by plain shifts (a path independent of flat_setbit!/flat_getbit) so the bit-level
    # comparison below is not self-referential.
    words = [UInt64((v >> (64w)) & ((BigInt(1) << 64) - 1)) for w in 0:nwords(384)-1]
    for b in 0:383
        (flat_getbit(words, b) == getbit(v, b)) || (println("bit $b mismatch"); global nbad += 1)
    end
    ft = flat_fields(words)
    ft == t || (println("flat fields differ from adaptor fields"); global nbad += 1)
    # hex round trip (the I/O boundary)
    parse(BigInt, string(v, base=16), base=16) == v || (println("hex round trip failed"); global nbad += 1)
end

# flat set/get bit-exactness on one value, bit by bit
v = cases[3]
words = fill(zero(UInt64), nwords(384))
for b in 0:383
    flat_setbit!(words, b, UInt64(getbit(v, b)))
end
for b in 0:383
    flat_getbit(words, b) == getbit(v, b) || (println("setbit/getbit mismatch at $b"); global nbad += 1)
end

if nbad == 0
    println("test_table_adaptor: PASS ($(length(cases)) values x bit-level checks)")
else
    println("test_table_adaptor: FAIL ($nbad problems)")
    exit(1)
end