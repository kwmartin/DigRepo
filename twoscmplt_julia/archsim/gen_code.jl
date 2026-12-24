#!/usr/bin/env julia
# archsim/gen_code.jl — regenerate archsim/src/FastGen.jl and archsim/gen_set.txt
# (plan ~/.claude/plans/julia-archsim-codegen.md, phases B0-B3; Option B recursive full-tree
# codegen approved by the designer 2026-12-10).
#
# Usage (anywhere; paths resolve absolutely):
#   julia --startup-file=no --project=<TwosCmpltLib>/archsim <TwosCmpltLib>/archsim/gen_code.jl [--check] [YML...]
#
#   no YML args   regenerate from the existing gen_set.txt manifest
#   YML...        structural netlist YAMLs (use_models=true); the manifest merges them in
#   --check       rebuild the whole document in memory, compare with the committed FastGen.jl
#                 and the recorded fingerprints; nonzero exit on any drift; writes nothing
#
# What it emits: one straight-line Julia evaluator per compiled level — the exact operation
# sequence of ArchStruct.interpret_evaluate_all! (FastSim.jl) with every gather/scatter block
# id, pin slot, mask, bit position, register ordinal and width resolved to a literal at emit
# time; per-index loops unrolled. Model formulas are transcriptions of FastModels.jl
# (fire_model!/fire_seq_out!), itself transcribed from CarrySave lib/arch_netlist.py
# (swift_sim.md section 5 rule: copy the expressions, do not re-derive). Child phases keep
# calling get_ctx!/step_into! (recursion through the same dispatch); settle/power-up/frames/
# mid-edge/final assembly stay in the shared interpreted settle_half!/step_into!. Each function
# registers under its level's fingerprint (FastGenSupport.tree_fingerprints/compile_fingerprint,
# FNV-1a over every Compiled/InstC field, recursive through sub-cells); at runtime new_ctx
# resolves the registry once and run_evaluate! branches once per pass. ARCHJL_NOGEN=1 disables
# resolution entirely (kill switch). Generated code is never the correctness reference: the
# unit suite and the staged A/B compare generated vs interpreted vs the BigInt contract.
#
# Determinism: no timestamps anywhere; ymls processed sorted, levels pre-order, instances in
# plan order, so --check byte-compares stable. After any regeneration the sysimage must be
# rebuilt (build_sysimage.jl) for the image to carry the new registrations.

using ArchStruct

const HERE = @__DIR__                              # archsim/
const MANIFEST = joinpath(HERE, "gen_set.txt")
const FASTGEN = joinpath(HERE, "src", "FastGen.jl")
const CODEGEN_VERSION = "codegen-v2"

const HEADER = """# Netlists with generated code (mirrors Swift's Resources/archsim_gen.txt workflow).
# Format: one entry per line, "<absolute YAML path>[ <tree-fingerprint-hex>...]" — the trailing
# fingerprints (root first, pre-order over the sub-cell tree) are written by gen_code.jl and
# checked by --check for drift. Regenerate after any netlist change:
#   julia --startup-file=no --project=archsim archsim/gen_code.jl <YML...>
#   (then rebuild the sysimage via archsim/build_sysimage.jl)
"""

struct ManifestEntry
    path::String
    fps::Vector{UInt64}          # root first, pre-order over the sub-cell tree
end

function read_manifest()
    entries = ManifestEntry[]
    isfile(MANIFEST) || return entries
    for ln in eachline(MANIFEST)
        t = strip(String(split(ln, '#')[1]))
        isempty(t) && continue
        parts = split(t)
        push!(entries, ManifestEntry(parts[1], [parse(UInt64, p; base=16) for p in parts[2:end]]))
    end
    return entries
end

function write_manifest(entries::Vector{ManifestEntry})
    open(MANIFEST, "w") do io
        print(io, HEADER)
        for e in entries
            println(io, e.path, " ", join((string(fp; base=16) for fp in e.fps), ' '))
        end
    end
    return nothing
end

# =========================== the emitter =====================================================

hexlit(x::UInt64) = "0x" * string(x; base=16)
mask_hex(len::Int) = hexlit(ArchStruct.msk(len))

"""Slot encoding (>0 pv index, 0 const 0, -1 const 1) -> emitted Julia expression."""
function iref(slot::Int)
    slot > 0 && return "pv[$slot]"
    slot == 0 && return "zero(UInt64)"
    slot == -1 && return "one(UInt64)"
    error("bad slot encoding $slot")
end

"""Emitter state: output buffer, chosen function names (unique), emitted-fingerprint set."""
mutable struct EC
    io::IOBuffer
    names::Set{String}
    byfp::Dict{UInt64,String}
    emitted::Set{UInt64}
end
EC() = EC(IOBuffer(), Set{String}(), Dict{UInt64,String}(), Set{UInt64}())

pl(ec::EC, ind::Int, s::String) = (print(ec.io, " "^ind, s, "\n"); nothing)

function fname_for(ec::EC, cc::ArchStruct.Compiled, fp::UInt64)
    get(ec.byfp, fp, nothing) !== nothing && return ec.byfp[fp]
    b = lowercase(replace(basename(cc.path), r"[^a-z0-9]+" => "_"))
    b = replace(b, r"_+" => "_")
    b = replace(b, r"^_+" => ""); b = replace(b, r"_+$" => "")
    isempty(b) && (b = "level")
    cc.use_models || (b *= "_nomodels")
    cand = b; t = 1
    while cand in ec.names
        cand = t == 1 ? "$(b)_$(string(fp & 0xff; base=16))" : "$(b)_$(string(fp & 0xffff; base=16))_$t"
        t += 1
    end
    push!(ec.names, cand)
    ec.byfp[fp] = cand
    return cand
end

# ---- gather/scatter/copy-segment statement emitters ------------------------------------------

"""One gather segment as a literal expression reading `nv`.

`apply_dst` mirrors the two call sites of the plan: gather_pv!/gather_runs! OR the segments
left-shifted by `dst` (run assembly), while fill_limbs!'s mode-3 uses fetchrun, which returns
the segment RIGHT-ALIGNED - the wide placement there lives in the LimbDst (rel, sh), not in
the RunSpec's dst. Applying dst there would shift wide transfers by 64/128/... (zeros in
Julia) and corrupt every non-zero coefficient bus."""
function gather_term(r::ArchStruct.RunSpec, apply_dst::Bool = true)
    core = if r.net < 0
        (r.cst & one(UInt64)) == one(UInt64) ? "one(UInt64)" : "zero(UInt64)"
    elseif r.sh + r.len <= 64
        "((nv[$(r.w)] >>> $(r.sh)) & $(mask_hex(r.len)))"
    else
        "(((nv[$(r.w)] >>> $(r.sh)) | (nv[$(r.w + 1)] << $(64 - r.sh))) & $(mask_hex(r.len)))"
    end
    return (apply_dst && r.dst != 0) ? "($core << $(r.dst))" : core
end

join_terms(terms::Vector{String}) =
    isempty(terms) ? "zero(UInt64)" : join(terms, " | ")

"""gather_pv!(cx, ic, i): assign every pv slot for instance index i (empty block -> 0)."""
function emit_gather_i!(ec::EC, ind::Int, ic::ArchStruct.InstC, i::Int)
    ng = ic.ng
    for g in 1:ng
        bid = i * ng + (g - 1)
        o = ic.gp_off[bid + 1]; la = ic.gp_off[bid + 2] - 1
        terms = [gather_term(ic.pruns[t]) for t in o:la]
        pl(ec, ind, "pv[$g] = $(join_terms(terms))")
    end
    return nothing
end

"""Scatter one instance index's model outputs (scatter_model_outs! semantics, sp blocks)."""
function emit_scatter_i!(ec::EC, ind::Int, ic::ArchStruct.InstC, i::Int)
    for op in 1:ic.nout
        bid = i * ic.nout + (op - 1)
        o = ic.sp_off[bid + 1]; la = ic.sp_off[bid + 2] - 1
        o > la && continue
        slot = ic.oposlot[op]
        slot > 0 || error("$(ic.name): output pin has scatter runs but no ov slot")
        v = "ov[$slot]"
        for t in o:la
            r = ic.sruns[t]
            if r.sh + r.len <= 64                      # single-word RMW, scatter_seg! fast path
                # NB: the inverted mask is emitted as a PRE-COMPUTED 64-bit hex literal, never as
                # `~<hexlit>`: Julia types a small hex literal as the smallest integer that fits it
                # (0x8000 :: UInt16), inverts within that type, and `UInt64 & UInt16` then
                # zero-extends - clearing every bit above the literal's width. A literal whose value
                # has the high bit set is typed UInt64, so its inverse is exact. (0x0 = inverse of
                # an all-ones mask, correct.)
                mhi = hexlit(~(ArchStruct.msk(r.len) << r.sh))
                lm = mask_hex(r.len)
                pl(ec, ind, "nv[$(r.w)] = (nv[$(r.w)] & $mhi) | ((($v >>> $(r.srcsh)) & $lm) << $(r.sh))")
            else
                pl(ec, ind, "scatter_seg!(nv, $(r.w), $(r.sh), $(r.len), $(r.srcsh), $v)")
            end
        end
    end
    return nothing
end

"""Copy one instance index's child outputs into the parent nets (scatter_child_outs!, sg blocks)."""
function emit_copysg_i!(ec::EC, ind::Int, ic::ArchStruct.InstC, i::Int)
    for op in 1:ic.nout
        bid = i * ic.nout + (op - 1)
        o = ic.sg_off[bid + 1]; la = ic.sg_off[bid + 2] - 1
        for t in o:la
            s = ic.sgs[t]
            pl(ec, ind, "copysg_seg!(nv, sub.netval, $(s.cw), $(s.csh), $(s.w), $(s.sh), $(s.len))")
        end
    end
    return nothing
end

"""fill_limbs!(cx, ic, subc, i): limb-buffer fill for one kind-3 instance index."""
function emit_limbfills!(ec::EC, ind::Int, ic::ArchStruct.InstC, i::Int, subc::ArchStruct.Compiled)
    pl(ec, ind, "lim = cx.limb")
    pl(ec, ind, "fill!(lim, zero(UInt64))")
    emit_gather_i!(ec, ind, ic, i)                    # gather_pv! side effect (modes 1/2 read pv)
    nci = length(ic.cins)
    for ci in 1:nci
        e = ic.cins[ci]
        lb = subc.clin_lim[ci]                        # the CHILD's limb layout (fill_limbs! uses cc.clin_lim)
        if e.mode == 1
            e.slot > 0 || error("$(ic.name): CIEntry mode 1 with slot $(e.slot)")
            pl(ec, ind, "lim[$(lb + 1)] = pv[$(e.slot)]")
        elseif e.mode == 2
            e.slot > 0 || error("$(ic.name): CIEntry mode 2 with slot $(e.slot)")
            pl(ec, ind, "scatterbits_seg!(lim, $(lb + 1), 0, 1, ((pv[$(e.slot)] >>> $(e.sh)) & one(UInt64)))")
        elseif e.mode == 3
            bid = i * nci + (ci - 1)
            o = ic.ct_off[bid + 1]; la = ic.ct_off[bid + 2] - 1
            for t in o:la
                d = ic.ctdsts[t]
                pl(ec, ind, "scatterbits_seg!(lim, $(d.rel + 1), $(d.sh), $(d.len), $(gather_term(ic.ctruns[t], false)))")
            end
        elseif e.mode != 0
            error("$(ic.name): unknown CIEntry mode $(e.mode)")
        end
    end
    return nothing
end

# ---- model fire emitters (transcriptions of FastModels.jl fire_model! / fire_seq_out!) --------

function emit_fire!(ec::EC, ind::Int, ic::ArchStruct.InstC)
    mid = ic.mid; il = ic.inslot; os = ic.outslot
    wA, wQP, wIN_, wo = ic.wids
    for k in 1:length(il)                            # bind every gathered role to a local first
        pl(ec, ind, "_r$k = $(iref(il[k]))")         # (fire_model! binds locals too; pure reads)
    end
    R(k) = "_r$k"
    st(k, expr) = os[k] > 0 && pl(ec, ind, "ov[$(os[k])] = $expr")
    if mid == 1                                      # xor3   OUT = A ^ B ^ C
        st(1, "(($(R(1)) ⊻ $(R(2))) ⊻ $(R(3)))")
    elseif mid == 2                                  # maj3   OUT = (A&B)|(A&C)|(B&C)
        st(1, "((($(R(1)) & $(R(2))) | ($(R(1)) & $(R(3)))) | ($(R(2)) & $(R(3))))")
    elseif mid == 3                                  # xor2
        st(1, "($(R(1)) ⊻ $(R(2)))")
    elseif mid == 4                                  # buf
        st(1, R(1))
    elseif mid == 5                                  # inv    OUT = ~IN & 1
        st(1, "(~$(R(1)) & one(UInt64))")
    elseif mid == 6                                  # tilo
        st(1, "zero(UInt64)")
    elseif mid == 7                                  # tihi
        st(1, "one(UInt64)")
    elseif mid == 8                                  # mux    OUT = the sel-th data slot, past the end 0
        cnt = length(ic.aux_dslots)
        if cnt == 0
            st(1, "zero(UInt64)")
        else
            e = "zero(UInt64)"
            for k in cnt:-1:1
                e = "((($(R(1))) == $(k - 1) ? $(iref(ic.aux_dslots[k])) : $e))"
            end
            st(1, e)
        end
    elseif mid == 9 || mid == 17                     # reg / rg (combinational): QP = D
        st(1, R(1))
    elseif mid == 10 || mid == 16 || mid == 31       # jk / ter / tdr (combinational): QP = 0, QN = 1
        st(1, "zero(UInt64)"); st(2, "one(UInt64)")
    elseif mid == 11                                 # xnor2
        st(1, "(~($(R(1)) ⊻ $(R(2))) & one(UInt64))")
    elseif mid == 12                                 # nand2
        st(1, "(~($(R(1)) & $(R(2))) & one(UInt64))")
    elseif mid == 13                                 # nor2
        st(1, "(~($(R(1)) | $(R(2))) & one(UInt64))")
    elseif mid == 14                                 # se2diff (EN const-resolved at compile time)
        st(1, "(($(R(2)) != 0) ? $(R(1)) : zero(UInt64))")
        st(2, "(($(R(2)) != 0) ? (~$(R(1)) & one(UInt64)) : one(UInt64))")
    elseif mid == 15 || mid == 19 || mid == 20 || mid == 21   # der/dx/ler/dr: QP = D, QN = ~D & 1
        st(1, R(1)); st(2, "(~$(R(1)) & one(UInt64))")
    elseif mid == 18                                 # rec without state: true: DAT_BS / DATA = BS
        st(1, R(1)); st(2, R(1))
    elseif mid == 22                                 # regs (combinational): QN = ~IN_ & mask(wIN_)
        mw = mask_hex(wIN_)
        st(1, R(1)); st(2, "(~$(R(1)) & $mw)")
    elseif mid == 23 || mid == 24 || mid == 25       # csa family (_csa transcription)
        n = wA; mn = mask_hex(n)
        cin = "zero(UInt64)"
        if mid == 23                                 # csa_a3: plain sum, cin = 0
            pl(ec, ind, "_cc = $(R(3))")
        elseif mid == 24                             # csa_a2s1: invert C, cin = 1
            pl(ec, ind, "_cc = (~$(R(3)) & $mn)")
            cin = "one(UInt64)"
        else                                         # csa_a2s1e: ENBL gates the inversion, cin = 1
            length(il) >= 4 || error("$(ic.name): csa_a2s1e without ENBL")
            pl(ec, ind, "_cen = ($(R(4)) != 0)")
            pl(ec, ind, "_cc = (~($(R(3)) & (_cen ? $mn : zero(UInt64))) & $mn)")
            cin = "one(UInt64)"
        end
        pl(ec, ind, "_s = (($(R(1)) ⊻ $(R(2))) ⊻ _cc)")
        pl(ec, ind, "_sx = ((_s >>> $(n - 1)) & one(UInt64)) << $n")
        st(1, "(_s | _sx)")
        st(2, "((((($(R(1)) & $(R(2))) | ($(R(1)) & _cc)) | ($(R(2)) & _cc)) << 1) | $cin)")
    elseif mid == 26                                 # cla (_cla transcription)
        n = wA; mn = mask_hex(n)
        pl(ec, ind, "_t = ($(R(1)) + $(R(2)))")
        st(1, "((_t + $(R(3))) & $mn)")              # S
        st(2, "((_t + $(R(3))) >>> $n)")             # CO
        st(3, "(_t >>> $n)")                         # G
        st(4, "((($(R(1)) | $(R(2))) == $mn) ? one(UInt64) : zero(UInt64))")   # P
    elseif mid == 27                                 # inc (_inc transcription)
        n = wA; mn = mask_hex(n)
        pl(ec, ind, "_t = ($(R(1)) + $(R(2)))")
        st(1, "(_t & $mn)")                          # S
        st(2, "(_t >>> $n)")                         # CO
        st(3, "(($(R(1)) != $mn) ? one(UInt64) : zero(UInt64))")   # PN
    elseif mid == 28                                 # lut (_lut): constant tables
        ix = isempty(il) ? "0" : join(["(Int($(R(j))) << $(j - 1))" for j in 1:length(il)], " | ")
        pl(ec, ind, "_ix = $ix")
        for k in 1:length(ic.aux_dslots)
            st(k, "UInt64(($(ic.aux_dslots[k]) >> _ix) & 1)")
        end
    elseif mid == 29                                 # dtct_zero: ZERO = (D == 0)
        st(1, "(($(R(1)) == 0) ? one(UInt64) : zero(UInt64))")
    elseif mid == 30                                 # dbuf (DG_DIFF_BFR): QP = DP, QN = DN
        st(1, R(1)); st(2, R(2)); st(3, R(1)); st(4, R(2))
    else
        error("emitter: unknown comb model id $mid ($(ic.name)/$(ic.cell))")
    end
    return nothing
end

"""fire_seq_out! transcription: the stored value `_stv` drives the output pins."""
function emit_seqfire!(ec::EC, ind::Int, ic::ArchStruct.InstC)
    mid = ic.mid - ArchStruct.SEQ_OFF
    os = ic.outslot
    st(k, expr) = os[k] > 0 && pl(ec, ind, "ov[$(os[k])] = $expr")
    if mid == 4 || mid == 8                          # reg / rg: QP = st
        st(1, "_stv")
    elseif mid == 3                                  # regs: QN = ~st & mask(w["QP"])
        st(1, "_stv"); st(2, "(~_stv & $(mask_hex(ic.wids[2])))")
    elseif mid == 10                                 # rec: DAT_BS / DATA = st
        st(1, "_stv"); st(2, "_stv")
    else                                             # dx dr jk der ter ler: QP = st, QN = ~st & 1
        st(1, "_stv"); st(2, "(~_stv & one(UInt64))")
    end
    return nothing
end

# ---- per-level emission ------------------------------------------------------------------------

function emit_level!(ec::EC, cc::ArchStruct.Compiled, fp::UInt64, srcyml::String)
    fname = fname_for(ec, cc, fp)
    pl(ec, 0, "")
    pl(ec, 0, "# ---- level: $(basename(cc.path))  (from $(srcyml))  fingerprint $(string(fp; base=16))")
    pl(ec, 0, "function $fname(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)")
    i0 = 4
    pl(ec, i0, "nv = cx.netval")
    pl(ec, i0, "pv = cx.pv")
    pl(ec, i0, "ov = cx.ov")
    pl(ec, i0, "fill!(nv, zero(UInt64))")
    pl(ec, i0, "cx.placing && place_inputs!(cx, cx.srcvec, cx.srcbase)")

    # --- sequential models: outputs from the stored (or forced) register value ---
    nseq = length(cc.seq_insts)
    ros = zeros(Int, nseq)                           # replicate new_ctx's prefix sum (static layout)
    ro = 0
    for k in 1:nseq
        ros[k] = ro
        ro += cc.insts[cc.seq_insts[k]].n
    end
    for k in 1:nseq
        ic = cc.insts[cc.seq_insts[k]]
        pl(ec, i0, "# seq $(ic.name) (SEQ mid $(ic.mid)), n=$(ic.n), regs at off+$(ic.reg0)+i")
        for i in 0:ic.n - 1
            j = i0 + 4
            pl(ec, j, "# $(ic.name)[$(i + 1)]")
            pl(ec, j, "_stv = cx.fpres[$(ros[k] + i + 1)] ? cx.forced[$(ros[k] + i + 1)] : nxt[off + $(ic.reg0 + i)]")
            emit_seqfire!(ec, j, ic)
            emit_scatter_i!(ec, j, ic, i)
        end
    end

    # --- Moore sub-cells: a state-only step (zero inputs), outputs scattered ---
    for mi in cc.moore_insts
        ic = cc.insts[mi]
        subc = cc.subs[ic.child]
        sz = subc.st_total
        pl(ec, i0, "# moore $(ic.name) -> $(subc.name) (subs[$(ic.child)]), region size $sz")
        pl(ec, i0, "sub = get_ctx!(cx.reg, cx.comp.subs[$(ic.child)])")
        for i in 0:ic.n - 1
            j = i0 + 4
            pl(ec, j, "# $(ic.name)[$(i + 1)]")
            pl(ec, j, "step_into!(sub, cur, off + $(ic.reg0 + i * sz), nxt, cx.limb, 0, true, depth + 1)")
            emit_copysg_i!(ec, j, ic, i)
        end
    end

    # --- main loop in plan order: combinational models, then combinational sub-cells ---
    for mi in cc.comb_insts
        ic = cc.insts[mi]
        if ic.kind == 0
            pl(ec, i0, "# model $(ic.name) ($(ic.cell), mid $(ic.mid)), n=$(ic.n), ng=$(ic.ng)")
            for i in 0:ic.n - 1
                j = i0 + 4
                pl(ec, j, "# $(ic.name)[$(i + 1)]")
                emit_gather_i!(ec, j, ic, i)
                emit_fire!(ec, j, ic)
                emit_scatter_i!(ec, j, ic, i)
            end
        else
            subc = cc.subs[ic.child]
            sz = subc.st_total
            pl(ec, i0, "# subcell $(ic.name) (kind 3) -> $(subc.name) (subs[$(ic.child)]), region size $sz")
            pl(ec, i0, "sub = get_ctx!(cx.reg, cx.comp.subs[$(ic.child)])")
            for i in 0:ic.n - 1
                j = i0 + 4
                pl(ec, j, "# $(ic.name)[$(i + 1)]")
                emit_limbfills!(ec, j, ic, i, subc)
                pl(ec, j, "step_into!(sub, cur, off + $(ic.reg0 + i * sz), nxt, cx.limb, 0, false, depth + 1)")
                emit_copysg_i!(ec, j, ic, i)
            end
        end
    end
    pl(ec, 0, "end")
    pl(ec, 0, "_gen_reg!(FPK(\"$(string(fp; base=16))\"), $fname)")
    emit_settle!(ec, cc, fp, fname)
    return nothing
end

# ---- register bookkeeping (codegen-v2): settle_half!/settle_tail! and step_core!'s final loop ----
#
# Transcriptions of FastSim.jl's settle_half! (with settle_tail!) and of step_core!'s "sequential
# models' next states" loop, per level, with every gather block, register ordinal, frame index,
# clock-domain test (mainclk/midclk of the instance's clock net) and slot resolved at emit time.
# The settle function calls the level's evaluator directly (no Function-typed dispatch per pass).
# Same operation order as the interpreter; the interpreter stays the reference (ARCHJL_NOGEN=1).

"""pinval(cx, ic, slot, i) as a literal expression (slot < 1 reads 0)."""
function slot_expr(ic::ArchStruct.InstC, slot::Int, i::Int)
    slot >= 1 || return "zero(UInt64)"
    bid = i * ic.ng + (slot - 1)
    o = ic.gp_off[bid + 1]; la = ic.gp_off[bid + 2] - 1
    return join_terms([gather_term(ic.pruns[t]) for t in o:la])
end

"""new_ctx's static frame layout: per seq instance k, the register ordinal base and the cprev /
dprev frame bases (-1 when the instance has no clock pin)."""
function frame_layout(cc::ArchStruct.Compiled)
    nseq = length(cc.seq_insts)
    ro0 = zeros(Int, nseq); cp0f = fill(-1, nseq); dp0f = fill(-1, nseq)
    ro = 0; cb = 0; db = 0
    for k in 1:nseq
        ic = cc.insts[cc.seq_insts[k]]
        ro0[k] = ro; ro += ic.n
        if ic.hasck
            cp0f[k] = cb; cb += ic.n
            dp0f[k] = db; db += ic.n * ic.ng
        end
    end
    return ro0, cp0f, dp0f
end

derived(cc, ic, i) = ic.hasck && !cc.mainclk[ic.cknet[i + 1]] && !cc.midclk[ic.cknet[i + 1]]

function emit_settle!(ec::EC, cc::ArchStruct.Compiled, fp::UInt64, fname::String)
    nseq = length(cc.seq_insts)
    ro0, cp0f, dp0f = frame_layout(cc)
    hdr(f) = begin
        pl(ec, 4, "nv = cx.netval"); pl(ec, 4, "pv = cx.pv")
        pl(ec, 4, "fpres = cx.fpres"); pl(ec, 4, "forced = cx.forced")
        pl(ec, 4, "cprevf = cx.cprevf"); pl(ec, 4, "dprevf = cx.dprevf")
        for k in 1:nseq
            pl(ec, 4, "_ic$k = cx.comp.insts[$(cc.seq_insts[k])]")
        end
    end

    # --- settle_half! ---
    pl(ec, 0, "function $(fname)_settle(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)")
    hdr(nothing)
    pl(ec, 4, "loaded = cx.loaded")
    pl(ec, 4, "fill!(loaded, false)")
    pl(ec, 4, "for _ in 1:8")
    pl(ec, 8, "$fname(cx, cur, off, nxt, depth)")
    pl(ec, 8, "changed = false")
    for k in 1:nseq
        ic = cc.insts[cc.seq_insts[k]]
        for i in 0:ic.n - 1
            ro = ro0[k] + i + 1
            rs = "off + $(ic.reg0 + i)"
            if ic.clrp >= 0
                pl(ec, 8, "if $(slot_expr(ic, ic.clrp, i)) != 0 && (!fpres[$ro] || forced[$ro] != 0)   # $(ic.name)[$(i + 1)] clear")
                pl(ec, 12, "forced[$ro] = zero(UInt64); fpres[$ro] = true; changed = true")
                pl(ec, 8, "end")
            end
            if ic.ldp[1] >= 0
                pl(ec, 8, "if $(slot_expr(ic, ic.ldp[1], i)) != 0   # $(ic.name)[$(i + 1)] async load")
                pl(ec, 12, "_lv = $(ic.ldp[2] >= 0 ? slot_expr(ic, ic.ldp[2], i) : "zero(UInt64)")")
                pl(ec, 12, "if !fpres[$ro] || forced[$ro] != _lv")
                pl(ec, 16, "forced[$ro] = _lv; fpres[$ro] = true; changed = true")
                pl(ec, 12, "end")
                pl(ec, 8, "end")
            end
            if derived(cc, ic, i)
                cpi = cp0f[k] + i + 1
                pl(ec, 8, "if !loaded[$ro] && cprevf[$cpi] == 1 && $(slot_expr(ic, ic.clkpin, i)) == 0   # $(ic.name)[$(i + 1)] derived clock fell")
                for g in 1:ic.ng
                    pl(ec, 12, "pv[$g] = dprevf[$(dp0f[k] + i * ic.ng + g)]")
                end
                pl(ec, 12, "nxt[$rs] = fire_seq_nxt($(ic.mid), pv, _ic$k.nslot, nxt[$rs], _ic$k.wids)")
                pl(ec, 12, "loaded[$ro] = true; changed = true")
                pl(ec, 8, "end")
            end
        end
    end
    pl(ec, 8, "changed || break")
    pl(ec, 4, "end")
    # settle_tail!
    for k in 1:nseq
        ic = cc.insts[cc.seq_insts[k]]
        ic.hasck || continue
        for i in 0:ic.n - 1
            pl(ec, 4, "cprevf[$(cp0f[k] + i + 1)] = $(slot_expr(ic, ic.clkpin, i))   # $(ic.name)[$(i + 1)] frame")
            for g in 1:ic.ng
                pl(ec, 4, "dprevf[$(dp0f[k] + i * ic.ng + g)] = $(slot_expr(ic, g, i))")
            end
        end
    end
    pl(ec, 4, "return nothing")
    pl(ec, 0, "end")

    # --- step_core!'s sequential models' next states ---
    pl(ec, 0, "function $(fname)_final(cx::Ctx, off::Int, nxt::Vector{UInt64})")
    hdr(nothing)
    for k in 1:nseq
        ic = cc.insts[cc.seq_insts[k]]
        for i in 0:ic.n - 1
            ro = ro0[k] + i + 1
            rs = "off + $(ic.reg0 + i)"
            pl(ec, 4, "# $(ic.name)[$(i + 1)]")
            if !ic.hasck || cc.mainclk[ic.cknet[i + 1]]
                emit_gather_i!(ec, 4, ic, i)
                pl(ec, 4, "nxt[$rs] = fire_seq_nxt($(ic.mid), pv, _ic$k.nslot, fpres[$ro] ? forced[$ro] : nxt[$rs], _ic$k.wids)")
            else
                pl(ec, 4, "nxt[$rs] = fpres[$ro] ? forced[$ro] : nxt[$rs]")
                if !cc.midclk[ic.cknet[i + 1]]
                    pl(ec, 4, "nxt[off + $(ic.cp0 + i)] = cprevf[$(cp0f[k] + i + 1)]")
                    for g in 1:ic.ng
                        pl(ec, 4, "nxt[off + $(ic.dp0 + i * ic.ng + g)] = dprevf[$(dp0f[k] + i * ic.ng + g)]")
                    end
                end
            end
        end
    end
    pl(ec, 4, "return nothing")
    pl(ec, 0, "end")
    pl(ec, 0, "_gen_reg_settle!(FPK(\"$(string(fp; base=16))\"), $(fname)_settle, $(fname)_final)")
    return nothing
end

const PREAMBLE = """# ===================== AUTO-GENERATED - DO NOT EDIT =====================
# Produced by archsim/gen_code.jl ($CODEGEN_VERSION) from the compiled plans of the netlists
# listed in archsim/gen_set.txt. Regenerate:
#   julia --startup-file=no --project=archsim archsim/gen_code.jl <YML...>
# then rebuild the sysimage (archsim/build_sysimage.jl) so the image carries these registrations.
# One straight-line evaluator per level, mirroring ArchStruct.interpret_evaluate_all!
# operation-for-operation with every block id, slot, mask, position and width literal; per-index
# loops unrolled. Formulas transcribed from FastModels.jl (itself from lib/arch_netlist.py).
# The correctness reference stays the interpreter; ARCHJL_NOGEN=1 disables resolution.
FPK(hexstr::String)::UInt64 = parse(UInt64, hexstr; base=16)
"""

function build_document(trees::Vector{Tuple{String,Vector{Tuple{ArchStruct.Compiled,UInt64}}}})
    ec = EC()
    for ln in eachline(IOBuffer(PREAMBLE))
        pl(ec, 0, String(ln))
    end
    fpsmap = Dict{String,Vector{UInt64}}()
    nlev = 0
    for (yml, tfs) in trees
        pl(ec, 0, "")
        pl(ec, 0, "# ======== $yml ========")
        fps = UInt64[]
        for (cc, fp) in tfs
            push!(fps, fp)
            fp in ec.emitted && continue             # identical content+path already emitted
            push!(ec.emitted, fp)
            emit_level!(ec, cc, fp, yml)
            nlev += 1
        end
        fpsmap[yml] = fps
    end
    return String(take!(ec.io)), fpsmap, nlev
end

function collect_tree(yml::String)
    s = ArchStruct.Struct(yml; use_models = true)
    return ArchStruct.tree_fingerprints(ArchStruct.compile_fast(s))
end

function main(args::Vector{String})
    check = "--check" in args
    ymls = filter(a -> !startswith(a, "--"), args)
    old = read_manifest()
    if isempty(ymls)
        isempty(old) && error("no YML arguments and gen_set.txt is empty")
        ymls = [e.path for e in old]
    else
        # Regeneration replaces FastGen.jl wholesale, so an explicit run must KEEP every other
        # manifest entry (otherwise a listed netlist loses its registration and silently falls
        # back to the interpreter with a warn-on-stale message). To drop a netlist, edit
        # gen_set.txt by hand first, then regenerate with no arguments.
        ymls = vcat(ymls, [e.path for e in old])
    end
    ymls = sort(unique(normpath.(abspath.(ymls))))
    t0 = time()
    trees = [(y, collect_tree(y)) for y in ymls]
    text, fpsmap, nlev = build_document(trees)

    if check
        ok = true
        if !isfile(FASTGEN) || read(FASTGEN, String) != text
            println(stderr, "CHECK FAIL: src/FastGen.jl differs from the regenerated text")
            ok = false
        end
        rec = Dict(normpath(abspath(e.path)) => e.fps for e in old)
        for y in ymls
            have = get(rec, y, nothing)
            if have === nothing
                println(stderr, "CHECK FAIL: $y is missing from gen_set.txt")
                ok = false
            elseif have != fpsmap[y]
                println(stderr, "CHECK FAIL: fingerprint drift for $y (recorded vs recomputed)")
                ok = false
            end
        end
        dt = round(time() - t0; digits=1)
        if ok
            println("codegen --check OK: $nlev levels, $(length(ymls)) ymls, $(length(text)) bytes, $(dt)s")
            return 0
        end
        return 1
    end

    open(FASTGEN, "w") do io
        write(io, text)
    end
    newpaths = Set(ymls)
    merged = filter(e -> !(normpath(abspath(e.path)) in newpaths), old)
    append!(merged, [ManifestEntry(y, fpsmap[y]) for y in ymls])
    sort!(merged; by = e -> e.path)
    write_manifest(merged)
    dt = round(time() - t0; digits=1)
    println("generated: $nlev levels, $(length(ymls)) ymls, $(length(text)) bytes -> ", FASTGEN, "  ($(dt)s)")
    println("manifest: $(length(merged)) entries -> ", MANIFEST)
    println("next: rebuild the sysimage (archsim/build_sysimage.jl) so the image carries these registrations")
    return 0
end

# The unit suite (test/test_codegen_units.jl) includes this file to call emit_level! directly;
# in that case skip the CLI entry point (ARCHJL_GENCODE_LIB=1 set by the includer).
if get(ENV, "ARCHJL_GENCODE_LIB", "") != "1"
    exit(main(copy(ARGS)))
end