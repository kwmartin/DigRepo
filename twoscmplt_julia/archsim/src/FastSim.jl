# ---- FastSim.jl (handoff plan section 5, file 4): the type-stable runtime ----
#
# Mirrors the proven port's step / evaluate! / settle! control flow exactly (ArchStruct.jl
# lines ~536-733, hand-ported from lib/arch_netlist.py's Struct.step); only the data
# representation changed (flat Vector{UInt64} nets, integer-indexed compiled plans). Plan
# section 5's staging applies: verified on real netlists combinational-only, then tables, then
# sub-cells, then sequential/clocked - every net of every period against the old port, and
# finally the whole-netlist CarrySave check (lib/julia_struct.py check, 0 differences).
#
# State convention: each Compiled's state region is st_total UInt64 slots; inside the region
# based at vector index `off`: index off+1 is the populated flag (standing in for Python's
# absent-vs-empty state dict), registers at off+reg0+i, carried cprev at off+cp0+i, carried
# dprev (ng slots per register) at off+dp0+(i-1)*ng+1 .., and a kind-2/3 instance's child
# regions at off+reg0+i*sub.st_total ... During one step the working area IS the destination
# vector `nxt`: Python's mutable `st` and its end-of-step `nxt` agree entry by entry here,
# because every entry Python's nxt has is written explicitly and the destination is seeded with
# the incoming state at the start of EVERY step_into! call (Python rebuilds `st` from the
# incoming dict on every call; entries Python lacks then inherit, never read anew).
#
# Allocation discipline (plan section 2): no BigInt, no Dict and no per-period allocation in
# the hot path - buffers live in the Ctx, nets move through precompiled RunSpec / ScatterRun /
# CopySeg / LimbDst segments, and the settle locals (forced, cprev, dprev, loaded) are
# preallocated per level. Recursion into sub-cells writes the child's next state straight into
# disjoint slots of the same destination vector; last writer wins, exactly Python's subst
# persistence and the moore recompute.

"""Per-Compiled runtime buffers. Sub-cell contexts are shared across parents (calls are strictly
sequential - a tree, never concurrent), like the parser's CACHE shares Structs."""
mutable struct Ctx
    comp::Compiled
    reg::Dict{Compiled,Ctx}       # context registry, the same object shared by every Ctx
    netval::Vector{UInt64}        # this level's nets (comp.nword words)
    top_in::Vector{UInt64}        # root only: packed request inputs (clim_n limbs)
    pv::Vector{UInt64}            # gathered input slots of the instance being evaluated
    ov::Vector{UInt64}            # model outputs
    limb::Vector{UInt64}          # child-input limb buffer (maxtmp words, one of them slack)
    forced::Vector{UInt64}        # async-clear/load held values, per kind-1 register ordinal
    fpres::BitVector              # whether that register is forced this step
    loaded::BitVector             # derived-clock register already loaded this half-period
    cprevf::Vector{UInt64}        # clock value at the end of the previous period (frame)
    dprevf::Vector{UInt64}        # input values at the end of the previous period (frame)
    ro0::Vector{Int}              # per seq instance: 0-based register ordinal of index 0
    cp0f::Vector{Int}             # per seq instance: 0-based cprev frame block (-1 when no clock pin)
    dp0f::Vector{Int}             # per seq instance: 0-based dprev frame block (-1 as above)
    srcvec::Vector{UInt64}        # the input-limb source of the current step (caller-owned)
    srcbase::Int
    placing::Bool                 # false on a Moore evaluate! call (Python's empty inputs dict)
    evalfn::Union{Nothing,Function}  # generated evaluator for this level (resolved at construction;
                                     # nothing = the interpreter) - FastGenSupport._resolve_gen!
    cur::Vector{UInt64}           # root only: incoming state
    nxt::Vector{UInt64}           # root only: outgoing state
    zvec::Vector{UInt64}          # root only: static zeros (steps mode's incoming state)
    cmode::Int                    # result cache variant (FastCache.jl): 0 off, 1 lru4, 2 period, 3 hash, 4 both
    sites::Dict{Int,CSite}        # lru4/period: one CSite per call site (absolute state offset)
    htab::Union{Nothing,HTab}     # hash: the table of this Compiled
    settlefn::Union{Nothing,Function}  # generated settle_half! for this level (codegen-v2), or nothing
    finalfn::Union{Nothing,Function}   # generated final next-state loop of step_core!, or nothing
end

function new_ctx(comp::Compiled, reg::Dict{Compiled,Ctx}; root::Bool = false)
    nseq = length(comp.seq_insts)
    ro0 = zeros(Int, nseq)
    cp0f = fill(-1, nseq)
    dp0f = fill(-1, nseq)
    ro = 0; cb = 0; db = 0
    for k in 1:nseq
        ic = comp.insts[comp.seq_insts[k]]
        ro0[k] = ro
        ro += ic.n
        if ic.hasck
            cp0f[k] = cb; cb += ic.n
            dp0f[k] = db; db += ic.n * ic.ng
        end
    end
    e0 = zeros(UInt64, 0)
    cx = Ctx(comp, reg,
             zeros(UInt64, comp.nword),
             root ? zeros(UInt64, comp.clim_n) : e0,
             zeros(UInt64, max(comp.maxpin, 1)),
             zeros(UInt64, max(comp.maxout, 1)),
             zeros(UInt64, comp.maxtmp),
             zeros(UInt64, comp.fz_forced),
             falses(max(comp.fz_forced, 1)),
             falses(max(comp.nreg, 1)),
             zeros(UInt64, comp.fz_cprev),
             zeros(UInt64, comp.fz_dprev),
             ro0, cp0f, dp0f,
             e0, 0, true, nothing,
             root ? zeros(UInt64, comp.st_total) : e0,
             root ? zeros(UInt64, comp.st_total) : e0,
             root ? zeros(UInt64, comp.st_total) : e0,
             cache_mode(), Dict{Int,CSite}(), nothing, nothing, nothing)
    cx.cmode >= 3 && (cx.htab = HTab(comp))
    _resolve_gen!(cx)                     # plan julia-archsim-codegen.md B0: generated dispatch
    return cx
end

"""The context of a request's root netlist (registry seeded with itself)."""
function fast_context(comp::Compiled)
    reg = Dict{Compiled,Ctx}()
    cx = new_ctx(comp, reg; root=true)
    reg[comp] = cx
    return cx
end

"""Context of a sub-cell, created on first use and shared afterwards."""
function get_ctx!(reg::Dict{Compiled,Ctx}, comp::Compiled)
    haskey(reg, comp) && return reg[comp]
    cx = new_ctx(comp, reg)
    reg[comp] = cx
    return cx
end

# ---- segment execution ----------------------------------------------------------------------

@inline function gather_runs!(pruns::Vector{RunSpec}, o::Int, e::Int, nv::Vector{UInt64})::UInt64
    acc = zero(UInt64)
    @inbounds for t in o:e
        r = pruns[t]
        acc |= fetchrun(r, nv) << r.dst
    end
    return acc
end

"""Gather all of an instance's slots for index i into cx.pv (block id = i*ng + slot-1)."""
@inline function gather_pv!(cx::Ctx, ic::InstC, i::Int)
    ng = ic.ng
    @inbounds for g in 1:ng
        bid = i * ng + (g - 1)
        cx.pv[g] = gather_runs!(ic.pruns, ic.gp_off[bid + 1], ic.gp_off[bid + 2] - 1, cx.netval)
    end
    return nothing
end

"""The value of one gathered slot (-1 reads 0, Python's pin_of on an absent pin)."""
@inline function pinval(cx::Ctx, ic::InstC, slot::Int, i::Int)::UInt64
    slot >= 1 || return zero(UInt64)
    bid = i * ic.ng + (slot - 1)
    return gather_runs!(ic.pruns, ic.gp_off[bid + 1], ic.gp_off[bid + 2] - 1, cx.netval)
end

"""Place packed input limbs (src at sbase, this Compiled's clin_lim layout) into netval."""
@inline function place_inputs!(cx::Ctx, src::Vector{UInt64}, sbase::Int)
    comp = cx.comp
    @inbounds for ci in 1:comp.ninp
        net = comp.inputs[ci]
        nw = comp.net_nw[net]
        o = comp.net_off[net]
        s = sbase + comp.clin_lim[ci]
        for l in 0:nw-1
            cx.netval[o + l + 1] = src[s + l + 1]
        end
    end
    return nothing
end

"""Fill the child-input limb buffer for one kind-2/3 instance index (CIEntry modes 0..3)."""
function fill_limbs!(cx::Ctx, ic::InstC, cc::Compiled, i::Int)
    lim = cx.limb
    fill!(lim, zero(UInt64))
    gather_pv!(cx, ic, i)
    nci = length(ic.cins)
    @inbounds for ci in 1:nci
        e = ic.cins[ci]
        lb = cc.clin_lim[ci]                 # 0-based first limb of this child input
        if e.mode == 1
            lim[lb + 1] = cx.pv[e.slot]
        elseif e.mode == 2
            scatterbits!(lim, lb + 1, 0, 1, (cx.pv[e.slot] >>> e.sh) & one(UInt64))
        elseif e.mode == 3
            bid = i * nci + (ci - 1)
            for t in ic.ct_off[bid + 1]:ic.ct_off[bid + 2] - 1
                d = ic.ctdsts[t]
                scatterbits!(lim, d.rel + 1, d.sh, d.len, fetchrun(ic.ctruns[t], cx.netval))
            end
        end
    end
    return nothing
end

"""Scatter one kind-0/1 instance index's model outputs into the nets (sp blocks, id = i*nout+op)."""
@inline function scatter_model_outs!(cx::Ctx, ic::InstC, i::Int)
    @inbounds for op in 1:ic.nout
        val = cx.ov[ic.oposlot[op]]
        bid = i * ic.nout + (op - 1)
        for t in ic.sp_off[bid + 1]:ic.sp_off[bid + 2] - 1
            scatter1!(cx.netval, ic.sruns[t], val)
        end
    end
    return nothing
end

"""Copy one kind-2/3 instance index's child outputs into the parent nets (sg blocks)."""
@inline function scatter_child_outs!(cx::Ctx, subcx::Ctx, ic::InstC, i::Int)
    cnv = subcx.netval
    @inbounds for op in 1:ic.nout
        bid = i * ic.nout + (op - 1)
        for t in ic.sg_off[bid + 1]:ic.sg_off[bid + 2] - 1
            copysg!(cx.netval, cnv, ic.sgs[t])
        end
    end
    return nothing
end

# ---- one evaluation pass (Python's evaluate!) ------------------------------------------------

"""One evaluation pass, dispatched: the level's generated evaluator when one resolved, else
the proven interpreter (plan julia-archsim-codegen.md phase B0; both must agree bit-for-bit).
The branch resolves once per pass; the per-instance work inside each arm is what codegen
specializes."""
@inline function run_evaluate!(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    f = cx.evalfn
    return f === nothing ? interpret_evaluate_all!(cx, cur, off, nxt, depth) :
           f(cx, cur, off, nxt, depth)
end

function interpret_evaluate_all!(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    comp = cx.comp
    insts = comp.insts
    fill!(cx.netval, zero(UInt64))
    cx.placing && place_inputs!(cx, cx.srcvec, cx.srcbase)

    # sequential models: outputs from the stored (or forced) register value
    for k in 1:length(comp.seq_insts)
        ic = insts[comp.seq_insts[k]]
        for i in 0:ic.n-1
            ro = cx.ro0[k] + i + 1                      # 1-based frame index
            stv = cx.fpres[ro] ? cx.forced[ro] : nxt[off + ic.reg0 + i]
            fire_seq_out!(ic.mid, stv, ic.wids, ic.outslot, cx.ov)
            scatter_model_outs!(cx, ic, i)
        end
    end

    # Moore sub-cells: a state-only step (Python passes an empty inputs dict), outputs scattered
    for mi in comp.moore_insts
        ic = insts[mi]
        sub = get_ctx!(cx.reg, comp.subs[ic.child])
        sz = sub.comp.st_total
        for i in 0:ic.n-1
            boff = off + ic.reg0 + i * sz
            step_into!(sub, cur, boff, nxt, cx.limb, 0, true, depth + 1)
            scatter_child_outs!(cx, sub, ic, i)
        end
    end

    # main loop in list order: combinational models, then combinational sub-cells
    for mi in comp.comb_insts
        ic = insts[mi]
        if ic.kind == 0
            for i in 0:ic.n-1
                gather_pv!(cx, ic, i)
                fire_model!(ic.mid, cx.pv, ic.wids, ic.inslot, ic.aux_dslots, ic.outslot, cx.ov)
                scatter_model_outs!(cx, ic, i)
            end
        else
            sub = get_ctx!(cx.reg, comp.subs[ic.child])
            sz = sub.comp.st_total
            for i in 0:ic.n-1
                fill_limbs!(cx, ic, sub.comp, i)
                boff = off + ic.reg0 + i * sz
                step_into!(sub, cur, boff, nxt, cx.limb, 0, false, depth + 1)
                scatter_child_outs!(cx, sub, ic, i)
            end
        end
    end
    return nothing
end

# ---- settle (Python's settle!) ----------------------------------------------------------------

"""Remember the clock and input values at the end of a settling pass (Python's settle! tail)."""
function settle_tail!(cx::Ctx)
    comp = cx.comp
    for k in 1:length(comp.seq_insts)
        ic = comp.insts[comp.seq_insts[k]]
        ic.hasck || continue
        cb = cx.cp0f[k]; db = cx.dp0f[k]
        ng = ic.ng
        for i in 0:ic.n-1
            cx.cprevf[cb + i + 1] = pinval(cx, ic, ic.clkpin, i)
            gather_pv!(cx, ic, i)
            base = db + i * ng
            for g in 1:ng
                cx.dprevf[base + g] = cx.pv[g]
            end
        end
    end
    return nothing
end

function settle_half!(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64}, depth::Int)
    fs = cx.settlefn                     # generated for this level (gen_code.jl emit_settle!)?
    fs === nothing || return fs(cx, cur, off, nxt, depth)
    comp = cx.comp
    fill!(cx.loaded, false)
    for _ in 1:8
        run_evaluate!(cx, cur, off, nxt, depth)
        changed = false
        for k in 1:length(comp.seq_insts)
            ic = comp.insts[comp.seq_insts[k]]
            ng = ic.ng
            for i in 0:ic.n-1
                ro = cx.ro0[k] + i + 1
                rs = off + ic.reg0 + i
                # active async clear: force the output to 0 within the period
                c = ic.clrp
                if c >= 0
                    cv = pinval(cx, ic, c, i)
                    if cv != 0 && (!cx.fpres[ro] || cx.forced[ro] != 0)
                        cx.forced[ro] = zero(UInt64)
                        cx.fpres[ro] = true
                        changed = true
                    end
                end
                # active async load (INIT->D0, INIT->SET_, R->D): hold the loaded value
                a1 = ic.ldp[1]
                if a1 >= 0
                    av = pinval(cx, ic, a1, i)
                    if av != 0
                        a2 = ic.ldp[2]
                        lv = a2 >= 0 ? pinval(cx, ic, a2, i) : zero(UInt64)
                        if !cx.fpres[ro] || cx.forced[ro] != lv
                            cx.forced[ro] = lv
                            cx.fpres[ro] = true
                            changed = true
                        end
                    end
                end
                # derived clock: load once when its net fell since the last evaluation
                if ic.hasck
                    cn = ic.cknet[i + 1]
                    if !comp.mainclk[cn] && !comp.midclk[cn] && !cx.loaded[ro]
                        if cx.cprevf[cx.cp0f[k] + i + 1] == 1 && pinval(cx, ic, ic.clkpin, i) == 0
                            db = cx.dp0f[k]
                            base = db + i * ng
                            for g in 1:ng
                                cx.pv[g] = cx.dprevf[base + g]
                            end
                            nxt[rs] = fire_seq_nxt(ic.mid, cx.pv, ic.nslot, nxt[rs], ic.wids)
                            cx.loaded[ro] = true
                            changed = true
                        end
                    end
                end
            end
        end
        changed || break
    end
    settle_tail!(cx)
    return nothing
end

# ---- one clock period (Python's step) ----------------------------------------------------------

"""
Simulate one period: logic from the inputs and register outputs, then the registers load at the
falling edge of CLK. `cur` is the incoming state region (base `off`), `nxt` the destination;
they may be different vectors (cycles mode) or the same layout over zeros (steps mode). Inputs
arrive packed in `src` at `sbase` following this Compiled's clin_lim layout; `zero_inputs`
stands in for Python's empty inputs dict (a Moore evaluate! call).
"""
function step_core!(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64},
                    src::Vector{UInt64}, sbase::Int, zero_inputs::Bool, depth::Int)
    depth <= 16 || error("$(cx.comp.name): simulation hierarchy deeper than 16 levels")
    comp = cx.comp
    insts = comp.insts
    cx.srcvec = src
    cx.srcbase = sbase
    cx.placing = !zero_inputs

    # net values from the inputs (evaluate! re-places them on every pass, as Python rebuilds v)
    fill!(cx.netval, zero(UInt64))
    cx.placing && place_inputs!(cx, src, sbase)

    # Seed this level's state region from the incoming state: Python's step() builds a fresh
    # `st` copy from the incoming dict on EVERY call, and a parent's evaluate! calls the child
    # step once per settle iteration with the same incoming state - so each call must start from
    # `cur`, never from the previous call's result left in `nxt`. (Without this, a sub-cell with
    # registers that no D0PIN resets - dvdr4's der/ter inside gen6's X4 - loaded its first call's
    # next state into the second call's st and diverged.)
    stn = comp.st_total
    @inbounds for t in 1:stn
        nxt[off + t] = cur[off + t]
    end

    # power-up (diglib28_vl.v initial blocks): dx starts at D0, regs at SET_, ler at D;
    # every other flip-flop at 0 - only when this level was not produced before (Python:
    # isempty(state), which the populated flag of the INCOMING state stands in for; NB: the
    # destination was just zero-filled, so its flag must not be the test)
    if cur[off + 1] == 0
        for k in 1:length(comp.seq_insts)
            ic = insts[comp.seq_insts[k]]
            d = ic.d0p
            d >= 0 || continue
            for i in 0:ic.n-1
                nxt[off + ic.reg0 + i] = pinval(cx, ic, d, i)
            end
        end
    end

    # clock and input values at the end of the previous period
    fill!(cx.fpres, false)
    for k in 1:length(comp.seq_insts)
        ic = insts[comp.seq_insts[k]]
        ic.hasck || continue
        cb = cx.cp0f[k]; db = cx.dp0f[k]
        ng = ic.ng
        for i in 0:ic.n-1
            cx.cprevf[cb + i + 1] = cur[off + ic.cp0 + i]
            base_s = off + ic.dp0 + i * ng
            base_f = db + i * ng
            for g in 1:ng
                cx.dprevf[base_f + g] = cur[base_s + g]
            end
        end
    end

    # first half: CLK low, after the falling edge
    settle_half!(cx, cur, off, nxt, depth)

    # rising edge of CLK: registers on its complement (midclk) load now; the port tests index 0
    anymid = false
    for k in 1:length(comp.seq_insts)
        insts[comp.seq_insts[k]].is_mid && (anymid = true)
    end
    if anymid
        for k in 1:length(comp.seq_insts)
            ic = insts[comp.seq_insts[k]]
            ic.is_mid || continue
            ng = ic.ng
            for i in 0:ic.n-1
                ro = cx.ro0[k] + i + 1
                stv = cx.fpres[ro] ? cx.forced[ro] : nxt[off + ic.reg0 + i]
                db = cx.dp0f[k]
                base = db + i * ng
                for g in 1:ng
                    cx.pv[g] = cx.dprevf[base + g]
                end
                nxt[off + ic.reg0 + i] = fire_seq_nxt(ic.mid, cx.pv, ic.nslot, stv, ic.wids)
            end
        end
        # second half: CLK high
        settle_half!(cx, cur, off, nxt, depth)
    end

    # Moore sub-cells' next states (outputs discarded, as Python's final loop ignores them)
    for mi in comp.moore_insts
        ic = insts[mi]
        sub = get_ctx!(cx.reg, comp.subs[ic.child])
        sz = sub.comp.st_total
        for i in 0:ic.n-1
            fill_limbs!(cx, ic, sub.comp, i)
            boff = off + ic.reg0 + i * sz
            step_into!(sub, cur, boff, nxt, cx.limb, 0, false, depth + 1)
        end
    end

    # sequential models' next states (generated for this level when finalfn is set)
    ff = cx.finalfn
    if ff !== nothing
        ff(cx, off, nxt)
        @goto seqdone
    end
    for k in 1:length(comp.seq_insts)
        ic = insts[comp.seq_insts[k]]
        ng = ic.ng
        for i in 0:ic.n-1
            ro = cx.ro0[k] + i + 1
            gather_pv!(cx, ic, i)
            rs = off + ic.reg0 + i
            cur_v = cx.fpres[ro] ? cx.forced[ro] : nxt[rs]
            cn = ic.hasck ? ic.cknet[i + 1] : -1
            if !ic.hasck || comp.mainclk[cn]
                # CLK domain: loads at the coming falling edge
                nxt[rs] = fire_seq_nxt(ic.mid, cx.pv, ic.nslot, cur_v, ic.wids)
            else
                # mid-period or derived clock: already handled during settling
                nxt[rs] = cur_v
                if !comp.midclk[cn]
                    nxt[off + ic.cp0 + i] = cx.cprevf[cx.cp0f[k] + i + 1]
                    db = cx.dp0f[k]
                    base_s = off + ic.dp0 + i * ng
                    base_f = db + i * ng
                    for g in 1:ng
                        nxt[base_s + g] = cx.dprevf[base_f + g]
                    end
                end
            end
        end
    end

    @label seqdone
    nxt[off + 1] = 1                     # this level produced a state (Python: nxt non-empty)
    return nothing
end

"""One request period at the root: seed the destination with the incoming state (Python's `st`
starts as the incoming register entries; the zero vector stands in for the empty state dict of
steps mode), run the step, swap for cycles mode. Afterwards the period's net values are in
cx.netval (hex conversion is FastIO's job). Entries Python's nxt lacks inherit the incoming
value here where Python reads them as absent - only carried cprev/dprev of main-clock and
mid-clock registers do, and those are never read observably: derived-edge loads exclude both,
and the settling tail refreshes the frames before any mid-edge use."""
function step_period!(cxr::Ctx; steps_mode::Bool = false)
    PERIOD[] += 1                        # the result cache's period stamp (FastCache.jl)
    curv = steps_mode ? cxr.zvec : cxr.cur
    copyto!(cxr.nxt, curv)
    step_into!(cxr, curv, 0, cxr.nxt, cxr.top_in, 0, false, 0)
    if !steps_mode                       # cycles mode: the outgoing state becomes the incoming
        tmp = cxr.cur                    # (written out: `(a, b = c, d)` would parse as a tuple)
        cxr.cur = cxr.nxt
        cxr.nxt = tmp
    end
    return nothing
end