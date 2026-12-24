# ---- FastGenSupport.jl (plan julia-archsim-codegen.md, phase B0): fingerprint, registry, dispatch ----
#
# The generated-code layer (phase B onward): archsim/gen_code.jl emits archsim/src/FastGen.jl,
# which registers one straight-line evaluator per generated Compiled level under that level's
# fingerprint. This file holds the fingerprint hash (deterministic FNV-1a over a serialization
# of everything the emitter bakes, recursive through sub-cells, memoized per Compiled object),
# the registry, the kill switch (ARCHJL_NOGEN=1, read once at load, like lib/julia_struct.py's
# ARCHJL_STRICT counterpart), the gen-set manifest loader (for the warn-on-stale path), and the
# resolver hooked into Ctx construction.
#
# Fingerprint rules: explicit FNV-1a with Swift's offset basis (Sources/TwosCmplt/
# ArchStructCodegen.swift); Base.hash is never used (it is not stable across Julia versions);
# strings hash as UTF-8 bytes with a terminator; every InstC/Compiled field participates, so
# any change that could alter emitted code changes the fingerprint (a missed dependency would
# mean stale-but-matching fingerprints - the worst failure mode; the B2 audit walks this list
# against the emitter's consumption list).

# NB: this const is baked into the precompile cache at first load, so an ARCHJL_NOGEN=1 run
# against a cached module would otherwise silently keep generated code; _resolve_gen! therefore
# ALSO reads the env at runtime (cheap: once per Ctx construction, never per period).
const NOGEN = get(ENV, "ARCHJL_NOGEN", "") == "1"

"""Registry: compiled-tree fingerprint -> generated evaluator function."""
const GEN_REG = Dict{UInt64,Function}()

"""Registry (codegen-v2): fingerprint -> the level's generated settle_half! and final next-state loop."""
const GEN_SETTLE = Dict{UInt64,Tuple{Function,Function}}()

"""Register a level's generated register bookkeeping (from FastGen.jl at include time)."""
function _gen_reg_settle!(fp::UInt64, fsettle::Function, ffinal::Function)
    GEN_SETTLE[fp] = (fsettle, ffinal)
    return nothing
end

"""Register a generated evaluator (called from the generated FastGen.jl at include time)."""
function _gen_reg!(fp::UInt64, f::Function)
    GEN_REG[fp] = f
    return nothing
end

# ---- FNV-1a mixing --------------------------------------------------------------------------

const FP_BASIS = 0xcbf29ce484222325
const FP_PRIME = 0x100000001b3

@inline function _mxb(h::UInt64, b::UInt8)::UInt64
    (h ⊻ UInt64(b)) * FP_PRIME
end

@inline function _mixi(h::UInt64, x::Int)::UInt64
    ux = reinterpret(UInt64, x)
    for _ in 1:8
        h = _mxb(h, UInt8(ux & 0xff))
        ux >>= 8
    end
    return h
end

@inline function _mixu(h::UInt64, x::UInt64)::UInt64
    for _ in 1:8
        h = _mxb(h, UInt8(x & 0xff))
        x >>= 8
    end
    return h
end

@inline function _mixs(h::UInt64, s::AbstractString)::UInt64
    for b in codeunits(s)
        h = _mxb(h, b)
    end
    return _mixi(h, -1)                       # terminator: ("ab","") != ("a","b")
end

@inline function _mixb(h::UInt64, b::Bool)::UInt64
    _mxb(h, b ? 0x01 : 0x00)
end

@inline function _mixints(h::UInt64, v::Vector{Int})::UInt64
    h = _mixi(h, length(v))
    for x in v
        h = _mixi(h, x)
    end
    return h
end

@inline function _mixstrs(h::UInt64, v::Vector{String})::UInt64
    h = _mixi(h, length(v))
    for s in v
        h = _mixs(h, s)
    end
    return h
end

@inline function _mixbits(h::UInt64, bv::BitVector)::UInt64
    h = _mixi(h, length(bv))
    @inbounds for i in 1:length(bv)
        h = _mxb(h, bv[i] ? 0x01 : 0x00)
    end
    return h
end

@inline function _mixrs(h::UInt64, v::Vector{RunSpec})::UInt64
    h = _mixi(h, length(v))
    for r in v
        h = _mixi(h, r.net); h = _mixi(h, r.w); h = _mixi(h, r.sh)
        h = _mixi(h, r.len); h = _mixi(h, r.dst); h = _mixu(h, r.cst)
    end
    return h
end

@inline function _mixsrs(h::UInt64, v::Vector{ScatterRun})::UInt64
    h = _mixi(h, length(v))
    for r in v
        h = _mixi(h, r.net); h = _mixi(h, r.w); h = _mixi(h, r.sh)
        h = _mixi(h, r.len); h = _mixi(h, r.srcsh)
    end
    return h
end

@inline function _mixsgs(h::UInt64, v::Vector{CopySeg})::UInt64
    h = _mixi(h, length(v))
    for s in v
        h = _mixi(h, s.cw); h = _mixi(h, s.csh); h = _mixi(h, s.w)
        h = _mixi(h, s.sh); h = _mixi(h, s.len)
    end
    return h
end

@inline function _mixcts(h::UInt64, v::Vector{LimbDst})::UInt64
    h = _mixi(h, length(v))
    for d in v
        h = _mixi(h, d.rel); h = _mixi(h, d.sh); h = _mixi(h, d.len)
    end
    return h
end

@inline function _mixcins(h::UInt64, v::Vector{CIEntry})::UInt64
    h = _mixi(h, length(v))
    for e in v
        h = _mixi(h, e.mode); h = _mixi(h, e.slot); h = _mixi(h, e.sh)
    end
    return h
end

@inline function _mixpins(h::UInt64, v::Vector{PinC})::UInt64
    h = _mixi(h, length(v))
    for p in v
        h = _mixs(h, p.name); h = _mixi(h, p.dir); h = _mixi(h, p.width)
    end
    return h
end

function _mixinst!(h::UInt64, ic::InstC)::UInt64
    h = _mixs(h, ic.name); h = _mixs(h, ic.cell)
    h = _mixi(h, ic.n); h = _mixi(h, ic.kind); h = _mixi(h, ic.mid); h = _mixi(h, ic.child)
    h = _mixpins(h, ic.pins)
    h = _mixi(h, ic.nin); h = _mixi(h, ic.ng); h = _mixints(h, ic.gpos); h = _mixi(h, ic.nout)
    h = _mixi(h, ic.wids[1]); h = _mixi(h, ic.wids[2]); h = _mixi(h, ic.wids[3]); h = _mixi(h, ic.wids[4])
    h = _mixints(h, ic.inslot); h = _mixints(h, ic.outslot); h = _mixints(h, ic.oposlot)
    h = _mixints(h, ic.aux_dslots)
    h = _mixints(h, ic.gp_off); h = _mixrs(h, ic.pruns)
    h = _mixints(h, ic.sp_off); h = _mixsrs(h, ic.sruns)
    h = _mixcins(h, ic.cins)
    h = _mixints(h, ic.ct_off); h = _mixrs(h, ic.ctruns); h = _mixcts(h, ic.ctdsts)
    h = _mixints(h, ic.sg_off); h = _mixsgs(h, ic.sgs)
    h = _mixb(h, ic.hasck); h = _mixi(h, ic.clkpin); h = _mixi(h, ic.clrp)
    h = _mixi(h, ic.ldp[1]); h = _mixi(h, ic.ldp[2]); h = _mixi(h, ic.d0p)
    h = _mixints(h, ic.nslot); h = _mixints(h, ic.cknet); h = _mixb(h, ic.is_mid)
    h = _mixi(h, ic.reg0); h = _mixi(h, ic.cp0); h = _mixi(h, ic.dp0)
    return h
end

"""
Deterministic fingerprint of a compiled level: FNV-1a over the serialization above, covering
every field of the Compiled/InstC structures (over-covering is deliberate - under-covering
would allow stale-but-matching fingerprints). Sub-cell fingerprints are mixed in recursively
and memoized per Compiled object, so shared sub-trees hash once. Version-tagged ("ARCHSIM-FP"):
bump the tag whenever the serialized meaning of a field changes.
"""
function compile_fingerprint(c::Compiled, seen::Dict{Compiled,UInt64}=Dict{Compiled,UInt64}())
    haskey(seen, c) && return seen[c]
    h = _mixs(FP_BASIS, "ARCHSIM-FP-v1")
    h = _mixs(h, c.name); h = _mixs(h, normpath(abspath(c.path))); h = _mixb(h, c.use_models)
    h = _mixi(h, c.nnet)
    h = _mixstrs(h, c.net_name)
    h = _mixints(h, c.net_w); h = _mixints(h, c.net_off); h = _mixints(h, c.net_nw)
    h = _mixi(h, c.nword)
    h = _mixints(h, c.inputs); h = _mixints(h, c.in_limb); h = _mixi(h, c.in_limb_n)
    h = _mixbits(h, c.mainclk); h = _mixbits(h, c.midclk)
    h = _mixints(h, c.seq_insts); h = _mixints(h, c.moore_insts); h = _mixints(h, c.comb_insts)
    h = _mixi(h, c.nreg); h = _mixi(h, c.maxpin); h = _mixi(h, c.maxout); h = _mixi(h, c.maxtmp)
    h = _mixints(h, c.clin_lim); h = _mixi(h, c.clim_n); h = _mixi(h, c.ninp)
    h = _mixi(h, c.st_total); h = _mixi(h, c.fz_forced); h = _mixi(h, c.fz_cprev); h = _mixi(h, c.fz_dprev)
    for ic in c.insts
        h = _mixinst!(h, ic)
    end
    for sc in c.subs
        h = _mixu(h, compile_fingerprint(sc, seen))
    end
    seen[c] = h
    return h
end


# ---- gen-set manifest (warn-on-stale path; mirrors Swift's Resources/archsim_gen.txt) --------

const GENSET_FILE = joinpath(dirname(@__DIR__), "gen_set.txt")
const GENSET = Ref{Union{Nothing,Set{String}}}(nothing)

function _genset()::Set{String}
    s = GENSET[]
    if s === nothing
        s = Set{String}()
        if isfile(GENSET_FILE)
            for ln in eachline(GENSET_FILE)
                t = strip(split(ln, '#')[1])
                isempty(t) && continue
                push!(s, normpath(abspath(first(split(t)))) )
            end
        end
        GENSET[] = s
    end
    return s
end

"""Resolve the generated evaluator for a level once, at Ctx construction (plan: dispatch)."""
function _resolve_gen!(cx::Ctx)
    (NOGEN || get(ENV, "ARCHJL_NOGEN", "") == "1") && return nothing
    comp = cx.comp
    fp = compile_fingerprint(comp)
    if haskey(GEN_REG, fp)
        cx.evalfn = GEN_REG[fp]
        if haskey(GEN_SETTLE, fp)
            cx.settlefn, cx.finalfn = GEN_SETTLE[fp]
        end
    elseif normpath(abspath(comp.path)) in _genset()
        println(stderr, "julia_struct: no generated evaluator for ", comp.name,
                " (", basename(comp.path), ") - fingerprint changed or never generated;",
                " interpreting; regenerate with archsim/gen_code.jl")
    end
    return nothing
end

"""All distinct fingerprints in a compiled tree (root first, pre-order); for gen_code.jl.
compile_fingerprint memoizes through sub-cells, so the collection walk reuses that memo rather
than recomputing (an earlier version checked the memo before hashing and therefore returned
only the root)."""
function tree_fingerprints(c::Compiled)::Vector{Tuple{Compiled,UInt64}}
    seen = Dict{Compiled,UInt64}()
    compile_fingerprint(c, seen)              # fills `seen` for the whole tree
    out = Tuple{Compiled,UInt64}[]
    visited = Set{Compiled}()
    function visit!(cc::Compiled)
        cc in visited && return
        push!(visited, cc)
        push!(out, (cc, seen[cc]))
        for sc in cc.subs
            visit!(sc)
        end
        return nothing
    end
    visit!(c)
    return out
end