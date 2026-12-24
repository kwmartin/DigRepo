# ---- FastTypes.jl (handoff plan section 5, file 1): the concrete types of the fast simulator ----
#
# Representation (plan sections 2 and 4, validated 2026-12-09; test/test_table_adaptor.jl):
#   * every net value lives in one flat `netval::Vector{UInt64}`; net n occupies the words
#     [net_off[n]+1 .. net_off[n]+net_nw[n]] (net_off 0-based, Julia 1-based indexing).
#   * bit b of net n is netval[net_off[n] + (b>>6) + 1], bit position b&63. A 384-bit 2-D
#     table net takes six words; field k of the 16x24 table is flat bits 24k..24k+23, so a
#     field read is plain bit gathering - the coefficient layout lives in the bit numbering.
#   * model pins and registers are <= 64 bits (compile-checked, loud error otherwise), so a
#     model sees plain UInt64; no BigInt, no Dict and no per-period allocation in the hot path.
#
# The control flow mirrors the proven port above (step/evaluate!/settle!) exactly; only the
# data representation changes. All structs here are concrete (every field typed, no `Any`);
# they hold arrays, so they are not `isbits` - the plan's isbits wording means "no Any",
# checked per field in the dev verification (see the compile step's checks).

"""Length-`len` bit mask (len 1..64; 64 gives all-ones)."""
@inline msk(len::Int)::UInt64 = len >= 64 ? typemax(UInt64) : (one(UInt64) << len) - one(UInt64)

"""
One bit-extraction segment of a gathered pin value. The segment reads `len` consecutive bits of
one net (flat bits `sh..sh+len-1` of word `w`, which may span into word `w+1`) and places them
left-shifted by `dst` into the assembled pin value. `net == -1` marks a constant segment whose
bit value is `cst` (0 or 1). Built at compile time; executed without allocation.
"""
struct RunSpec
    net::Int
    w::Int
    sh::Int
    len::Int
    dst::Int
    cst::UInt64
end

"""Read one segment from `nv` (right-aligned to bit 0)."""
@inline function fetchrun(r::RunSpec, nv::Vector{UInt64})::UInt64
    r.net < 0 && return r.cst & one(UInt64)
    lo = @inbounds nv[r.w]
    @inbounds if r.sh + r.len <= 64
        return (lo >>> r.sh) & msk(r.len)
    else
        return ((lo >>> r.sh) | (nv[r.w + 1] << (64 - r.sh))) & msk(r.len)
    end
end

"""
One bit-insertion segment of a scattered pin value: `len` consecutive destination net bits
(starting at flat bit `sh` of word `w`) take bits `srcsh..srcsh+len-1` of the source value.
Const-target segments (Python's ("1", v) refs on an output) are dropped at compile time: the
slow port writes them into a pseudo-net "1" that no reader ever sees.
"""
struct ScatterRun
    net::Int
    w::Int
    sh::Int
    len::Int
    srcsh::Int
end

"""Write one segment from `val` into `nv` (single-word fast path; per-bit across a word edge)."""
@inline function scatter1!(nv::Vector{UInt64}, r::ScatterRun, val::UInt64)
    return scatter_seg!(nv, r.w, r.sh, r.len, r.srcsh, val)
end

"""Field-taking form of `scatter1!` (the codegen emits calls with constant integers)."""
@inline function scatter_seg!(nv::Vector{UInt64}, w::Int, sh::Int, len::Int, srcsh::Int, val::UInt64)
    bits = (val >>> srcsh) & msk(len)
    @inbounds if sh + len <= 64
        m = msk(len) << sh
        nv[w] = (nv[w] & ~m) | (bits << sh)
    else
        for b in 0:len-1
            nb = sh + b
            wo = w + (nb >> 6)
            po = nb & 63
            bv = (val >>> (srcsh + b)) & one(UInt64)
            nv[wo] = (nv[wo] & ~(one(UInt64) << po)) | (bv << po)
        end
    end
    return nothing
end

"""One pin of an instance: name, direction (0 in, 1 out) and width in bits."""
struct PinC
    name::String
    dir::Int
    width::Int
end

"""
A direct child-net -> parent-net bit segment (the output path of the sub-cell kinds): `len`
(<= 64) consecutive bits of child net `cw`'s word, read from word `cw` at bit `csh` (may span
into `cw+1`), written into parent netval word `w` at bit `sh` (may span into `w+1`). Wide
outputs (a 384-bit coefficient bus) never touch a UInt64 intermediate; the slow port's
_join! sum equals these segments because overlapping joins are rejected at compile time
(disjoint fields: OR == sum) and const-target refs are dropped exactly as the port's invisible
writes into the pseudo-net "1" are.
"""
struct CopySeg
    cw::Int
    csh::Int
    w::Int
    sh::Int
    len::Int
end

@inline function copysg!(pnv::Vector{UInt64}, cnv::Vector{UInt64}, s::CopySeg)
    return copysg_seg!(pnv, cnv, s.cw, s.csh, s.w, s.sh, s.len)
end

"""Field-taking form of `copysg!` (the codegen emits calls with constant integers)."""
@inline function copysg_seg!(pnv::Vector{UInt64}, cnv::Vector{UInt64},
                             cw::Int, csh::Int, w::Int, sh::Int, len::Int)
    v = @inbounds if csh + len <= 64
        (cnv[cw] >>> csh) & msk(len)
    else
        ((cnv[cw] >>> csh) | (cnv[cw + 1] << (64 - csh))) & msk(len)
    end
    @inbounds if sh + len <= 64
        m = msk(len) << sh
        pnv[w] = (pnv[w] & ~m) | (v << sh)
    else
        lo = 64 - sh                           # spans into w+1 (compile-checked to exist)
        # bits sh..63 of word w take the low lo bits of v (was: bits 0..lo-1, unshifted -
        # it overwrote the field below; CarrySave docs/future_work.md item 7, fixed 2026-12-14)
        pnv[w] = (pnv[w] & ~(~zero(UInt64) << sh)) | (v << sh)
        pnv[w + 1] = (pnv[w + 1] & ~msk(len - lo)) | (v >>> lo)
    end
    return nothing
end

"""
Where a fetched bit-run lands in the child-input limb buffer: limb offset `rel` (0-based,
within the child input's region), bit `sh` inside that limb, `len` <= 64 bits (may span into
the next limb; the buffer carries one slack word so the last span is safe).
"""
struct LimbDst
    rel::Int
    sh::Int
    len::Int
end

"""Write the right-aligned `len`-bit `val` into `buf` at word `wb` bit `sh` (spanning wb+1)."""
@inline function scatterbits!(buf::Vector{UInt64}, wb::Int, sh::Int, len::Int, val::UInt64)
    return scatterbits_seg!(buf, wb, sh, len, val)
end

"""Field-taking form of `scatterbits!` (the codegen emits calls with constant integers)."""
@inline function scatterbits_seg!(buf::Vector{UInt64}, wb::Int, sh::Int, len::Int, val::UInt64)
    @inbounds if sh + len <= 64
        m = msk(len) << sh
        buf[wb] = (buf[wb] & ~m) | (val << sh)
    else
        lo = 64 - sh                          # spans into wb+1 (slack word guarantees it exists)
        # bits sh..63 of word wb take the low lo bits of val (was: bits 0..lo-1, unshifted)
        buf[wb] = (buf[wb] & ~(~zero(UInt64) << sh)) | (val << sh)
        buf[wb + 1] = (buf[wb + 1] & ~msk(len - lo)) | (val >>> lo)
    end
    return nothing
end

"""
How one child-input net of a sub-cell instance is filled. The modes that go through the
gathered parent pin values `pv` need the pin <= 64 bits; wide pins (a 384-bit bus entering
KM_COEFF_MUX3 as "D") transfer directly, run by run, into the child-input limb buffer:
  mode 0 = constant 0 (the parent has no such pin; Python's get(inp, k, 0))
  mode 1 = the whole gathered parent pin (bare name; its width equals the child input's,
           both <= 64, checked at compile time) - slot is the gather slot
  mode 2 = bit `sh` of the gathered parent pin (the comma-pin split of _split: names MSB
           first, name t takes bit L-t) - slot is the gather slot
  mode 3 = direct transfer of a wide bare pin: the blocks in ct_off give (RunSpec fetch runs
           over the parent netval, LimbDst targets) per instance index; slot/sh unused
"""
struct CIEntry
    mode::Int
    slot::Int
    sh::Int
end

"""
A compiled instance. `kind`: 0 combinational model, 1 sequential model (register bank, a SEQ
model), 2 Moore sub-cell (state + file, no SEQ model), 3 combinational sub-cell (file, no
model). `mid` is the model id (FastModels) for kinds 0/1; `child` indexes the owning
Compiled's `subs` for kinds 2/3. State: kind 1 owns `n` register slots from `reg0`; kinds 2/3
own `n` child state regions of `subs[child].st_total` slots each from `reg0`.

Gathered inputs: only the bits a model actually consumes are gathered, into `ng` slots per
instance index (pv[g+1] = slot g+1). Wide pins are fine as long as the consumed part fits:
the mux bus form pre-gathers each selector window (bits [k*wo, (k+1)*wo) of the pin value,
Python's (D >> sel*wo) & mask(wo)) as its own slot listed in `aux_dslots`. `gpos[p]` maps
input-pin ordinal p (1-based, sorted pin order, inputs only) to its gather slot, -1 when the
pin is not consumed.

Mutable only during compilation (the state-layout walk assigns reg0 and friends); the runtime
never writes an InstC field. All fields concrete.
"""
mutable struct InstC
    name::String
    cell::String
    n::Int
    kind::Int
    mid::Int
    child::Int
    pins::Vector{PinC}              # sorted by name (inputs and outputs interleaved; dir says which)
    nin::Int
    ng::Int                         # gather slots per instance index (pv size for this instance)
    gpos::Vector{Int}               # input-pin ordinal (1-based) -> gather slot (1-based), -1 not gathered
    nout::Int
    wids::NTuple{4,Int}             # (wA, wQP, wIN_, wo) widths the model expressions need
    inslot::Vector{Int}             # model input roles -> pv slot (>0), const 0 (=0), const 1 (=-1)
    outslot::Vector{Int}            # model output roles -> ov slot (>0); 0 = the model writes none
    oposlot::Vector{Int}            # per output pin -> ov slot (kinds 0/1 scatter sources)
    aux_dslots::Vector{Int}         # mux: the data pv slots ordered by selector value (windows or D[k] pins)
    gp_off::Vector{Int}             # gather blocks: slot g of index i reads pruns[gp_off[id]+1:gp_off[id+1]], id = i*ng+g
    pruns::Vector{RunSpec}
    sp_off::Vector{Int}             # scatter blocks: out pin op of index i writes sruns[sp_off[id]+1:sp_off[id+1]], id = i*nout+op
    sruns::Vector{ScatterRun}
    cins::Vector{CIEntry}           # kinds 2/3: one per child input net (child Compiled order)
    ct_off::Vector{Int}             # kinds 2/3 mode-3 blocks: id = i*ncins+ci -> ctruns/ctdsts[ct_off[id+1] : ct_off[id+2]-1]
    ctruns::Vector{RunSpec}         # kinds 2/3: parent-side fetch runs, paired with ctdsts
    ctdsts::Vector{LimbDst}
    sg_off::Vector{Int}             # kinds 2/3 outputs: block id = i*nout+op -> sgs[sg_off[id+1] : sg_off[id+2]-1]
    sgs::Vector{CopySeg}            # kinds 2/3: child-netval -> parent-netval segments (wide-safe)
    # kind 1 only:
    hasck::Bool                     # a clock pin is connected
    clkpin::Int                     # gather slot of the clock pin (-1 none)
    clrp::Int                       # gather slot of CLEAR[model] (-1 none)
    ldp::Vector{Int}                # gather slots of ALOAD[model]'s two pins (-1 none each)
    d0p::Int                        # gather slot of D0PIN[model] (-1 none)
    nslot::Vector{Int}              # SEQ nxt roles -> gather slot in the gathered inputs / dprev block (>0), 0 const 0, -1 const 1
    cknet::Vector{Int}              # per index i: the clock net id (-1 no pin)
    is_mid::Bool                    # index-0 clock net in midclk (the port tests index 0 for the whole instance)
    reg0::Int                       # kind 1: first register slot; kinds 2/3: first child state region
    cp0::Int                        # kind 1 with a clock pin: first carried-cprev slot (-1 none)
    dp0::Int                        # kind 1 with a clock pin: first carried-dprev slot (-1 none; n*ng slots)

    function InstC(; name::String, cell::String, n::Int, kind::Int, mid::Int, child::Int,
                   pins::Vector{PinC}, nin::Int, ng::Int, gpos::Vector{Int}, nout::Int,
                   wids::NTuple{4,Int}, inslot::Vector{Int}, outslot::Vector{Int},
                   oposlot::Vector{Int}, aux_dslots::Vector{Int}, gp_off::Vector{Int},
                   pruns::Vector{RunSpec}, sp_off::Vector{Int}, sruns::Vector{ScatterRun},
                   cins::Vector{CIEntry}, ct_off::Vector{Int}, ctruns::Vector{RunSpec},
                   ctdsts::Vector{LimbDst}, sg_off::Vector{Int}, sgs::Vector{CopySeg},
                   hasck::Bool, clkpin::Int, clrp::Int, ldp::Vector{Int}, d0p::Int,
                   nslot::Vector{Int}, cknet::Vector{Int}, is_mid::Bool, reg0::Int,
                   cp0::Int, dp0::Int)
        new(name, cell, n, kind, mid, child, pins, nin, ng, gpos, nout, wids, inslot,
            outslot, oposlot, aux_dslots, gp_off, pruns, sp_off, sruns, cins, ct_off,
            ctruns, ctdsts, sg_off, sgs, hasck, clkpin, clrp, ldp, d0p, nslot, cknet,
            is_mid, reg0, cp0, dp0)
    end
end

"""
A compiled netlist: the flat, integer-indexed form the fast simulator runs on. Net names are
sorted, so ids are stable (1-based); `net_name` maps id -> name for I/O. `st_total` state slots
describe the whole subtree: index 1 is the "produced last step" flag (standing in for Python's
absent-vs-empty state dict), then this level's registers, carried cprev/dprev, then the child
regions of the kind-2/3 instances, each `n * subs[child].st_total` slots deep.
"""
mutable struct Compiled
    name::String
    path::String
    use_models::Bool
    nnet::Int
    net_name::Vector{String}
    net_w::Vector{Int}              # bits per net
    net_off::Vector{Int}            # 0-based word offset into netval
    net_nw::Vector{Int}             # words per net
    nword::Int                      # total words of netval
    inputs::Vector{Int}             # net ids in Struct order
    in_limb::Vector{Int}            # 0-based limb offset of each input in the packed input layout
    in_limb_n::Int                  # total limbs of the packed input layout
    mainclk::BitVector              # per net id
    midclk::BitVector
    insts::Vector{InstC}
    seq_insts::Vector{Int}          # indices into insts, kind 1, list order
    moore_insts::Vector{Int}        # indices into insts, kind 2, list order
    comb_insts::Vector{Int}         # indices into insts evaluated by the main loop (not kind 1/2)
    subs::Vector{Compiled}          # compiled sub-cells (CACHE-shared across parents)
    nreg::Int                       # own kind-1 register slots
    maxpin::Int                     # max gather slots ng over instances (pv sizing)
    maxout::Int                     # max output-pin count (ov sizing)
    maxtmp::Int                     # max child-input limb-buffer words over kind-2/3 instances (+1 slack word)
    clin_lim::Vector{Int}           # per own input net: 0-based limb offset in a parent's child-input buffer
    clim_n::Int                     # limbs needed for one instance index's child inputs (buf size - 1 slack)
    ninp::Int                       # own input-net count (children fill these)
    st_total::Int                   # state slots of this level's subtree
    fz_forced::Int                  # frame: forced values (nreg)
    fz_cprev::Int
    fz_dprev::Int

    function Compiled(; name::String, path::String, use_models::Bool, nnet::Int,
                      net_name::Vector{String}, net_w::Vector{Int}, net_off::Vector{Int},
                      net_nw::Vector{Int}, nword::Int, inputs::Vector{Int},
                      in_limb::Vector{Int}, in_limb_n::Int, mainclk::BitVector,
                      midclk::BitVector, insts::Vector{InstC}, seq_insts::Vector{Int},
                      moore_insts::Vector{Int}, comb_insts::Vector{Int},
                      subs::Vector{Compiled}, nreg::Int, maxpin::Int, maxout::Int,
                      maxtmp::Int, clin_lim::Vector{Int}, clim_n::Int, ninp::Int,
                      st_total::Int, fz_forced::Int, fz_cprev::Int, fz_dprev::Int)
        new(name, path, use_models, nnet, net_name, net_w, net_off, net_nw, nword,
            inputs, in_limb, in_limb_n, mainclk, midclk, insts, seq_insts, moore_insts,
            comb_insts, subs, nreg, maxpin, maxout, maxtmp, clin_lim, clim_n, ninp,
            st_total, fz_forced, fz_cprev, fz_dprev)
    end
end

