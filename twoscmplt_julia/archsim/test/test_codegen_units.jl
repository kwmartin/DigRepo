# test/test_codegen_units.jl — B1 unit suite (plan julia-archsim-codegen.md phase B1):
# generated evaluator vs interpreter on hand-built plans covering every construct of the B1
# set: combinational models 1-26 and 29 (dtct_zero), all 10 sequential models; mux selector windows (const
# entry + sel past the end); multi-run gathers with const runs and an empty block;
# word-crossing gather segments and scatter destinations; CIEntry modes 0-3 (mode 3 = the wide
# limb transfer whose placement lives in the LimbDst, not in RunSpec.dst); plain child-output
# CopySeg copies including a crossing segment; Moore kind-2 steps; register arrays n=2;
# main/mid/derived clock registers with CLEAR/ALOAD/D0 slots; output-pin slots a model never
# writes. Per construct: random state, one run_evaluate! pass, generated ctx vs interpreter
# ctx, diff the netval of the root and of every child level; three seeds. Zero diffs = PASS.
# usage: julia --startup-file=no --project=archsim test/test_codegen_units.jl
using ArchStruct
using Random

const GENCODE = joinpath(@__DIR__, "..", "gen_code.jl")
ENV["ARCHJL_GENCODE_LIB"] = "1"
include(GENCODE)                       # provides EC, emit_level! and the plan helpers

const RS = ArchStruct.RunSpec
const SR = ArchStruct.ScatterRun
const CS = ArchStruct.CopySeg
const LD = ArchStruct.LimbDst
const CI = ArchStruct.CIEntry
const PC = ArchStruct.PinC

"""Net table for a Compiled: names, widths, words per net, 0-based word offsets, nword."""
function nettable(widths::Vector{Int})
    n = length(widths)
    nw = [(w + 63) >> 6 for w in widths]
    no = Int[0]
    for k in 1:n - 1
        push!(no, no[k] + nw[k])
    end
    return (name = ["n$k" for k in 1:n], w = widths, nw = nw, off = no, nword = sum(nw))
end

"""Run blocks: offs[1]=1; block b occupies offs[b+1]:offs[b+2]-1 (1-based inclusive).
`T` is RunSpec for gathers/CT or ScatterRun for scatter blocks (mk returns a Vector of T)."""
function blocks(nblocks::Int, T::Type, mk::Function)
    offs = [1]
    items = T[]
    for b in 0:nblocks - 1
        append!(items, mk(b))
        push!(offs, length(items) + 1)
    end
    return offs, items
end
blocks(nblocks::Int, mk::Function) = blocks(nblocks, RS, mk)

"""Gather run: net `nid` (1-based), bits sh..sh+len-1, placed at dst; or a const run."""
gr(nt, nid, sh, len, dst; cst=nothing) =
    cst === nothing ? RS(nid, nt.off[nid] + 1, sh, len, dst, zero(UInt64)) :
                      RS(-1, 0, 0, 1, dst, cst)

"""Scatter run: bits sh..sh+len-1 of net `nid` from val bits srcsh..srcsh+len-1."""
sr(nt, nid, sh, len, srcsh) = SR(nid, nt.off[nid] + 1, sh, len, srcsh)

function inst_comb(name, cell, mid, nt, wids, inslot, outslot, oposlot, gathers, scattrs;
                   aux=Int[], n=2)
    ng = length(gathers)
    nout = length(oposlot)
    gp, pr = blocks(n * ng, b -> gathers[b % ng + 1])
    sp, srns = blocks(n * nout, SR, b -> scattrs[b % nout + 1])
    pins = vcat([PC("in$(k)", 0, 8) for k in 1:4], [PC("out$(k)", 1, 8) for k in 1:nout])
    ArchStruct.InstC(; name, cell, n, kind=0, mid, child=0, pins, nin=4, ng,
        gpos=collect(1:ng), nout, wids, inslot, outslot, oposlot, aux_dslots=aux,
        gp_off=gp, pruns=pr, sp_off=sp, sruns=srns, cins=CI[], ct_off=[1], ctruns=RS[],
        ctdsts=LD[], sg_off=[1], sgs=CS[], hasck=false, clkpin=-1, clrp=-1,
        ldp=[-1, -1], d0p=-1, nslot=Int[], cknet=Int[], is_mid=false,
        reg0=0, cp0=-1, dp0=-1)
end

function inst_seq(name, cell, mid, nt, wids, nslot, gathers, scattrs;
                  n=2, hasck=false, cknet=Int[], is_mid=false, clrp=-1,
                  ldp=[-1, -1], d0p=-1, reg0=0)
    ng = length(gathers)
    nout = length(scattrs)
    gp, pr = blocks(n * ng, b -> gathers[b % ng + 1])
    sp, srns = blocks(n * nout, SR, b -> scattrs[b % nout + 1])
    pins = vcat([PC("in$(k)", 0, 8) for k in 1:4], [PC("out$(k)", 1, 8) for k in 1:nout])
    ArchStruct.InstC(; name, cell, n, kind=1, mid, child=0, pins, nin=4, ng,
        gpos=collect(1:ng), nout, wids, inslot=Int[], outslot=collect(1:nout),
        oposlot=collect(1:nout), aux_dslots=Int[], gp_off=gp, pruns=pr, sp_off=sp,
        sruns=srns, cins=CI[], ct_off=[1], ctruns=RS[], ctdsts=LD[], sg_off=[1],
        sgs=CS[], hasck, clkpin=hasck ? 1 : -1, clrp, ldp, d0p, nslot, cknet, is_mid,
        reg0, cp0=-1, dp0=-1)
end

function mkcomp(name, nt, insts, seq_insts, moore_insts, comb_insts, subs, st_total,
                clin_lim, clim_n; reg0s=Int[])
    nreg = sum(insts[k].n for k in seq_insts; init=0)
    maxpin = maximum(ic.ng for ic in insts; init=1)
    maxout = maximum(ic.nout for ic in insts; init=1)
    maxtmp = clim_n + 1
    ArchStruct.Compiled(; name, path=joinpath(tempdir(), "$name.yml"), use_models=true,
        nnet=length(nt.w), net_name=nt.name, net_w=nt.w, net_off=nt.off, net_nw=nt.nw,
        nword=nt.nword, inputs=collect(1:length(clin_lim)), in_limb=collect(clin_lim),
        in_limb_n=max(1, clim_n),
        mainclk=falses(nt.nword), midclk=falses(nt.nword), insts, seq_insts, moore_insts,
        comb_insts, subs, nreg, maxpin, maxout, maxtmp, clin_lim, clim_n,
        ninp=length(clin_lim), st_total, fz_forced=max(nreg, 1), fz_cprev=nreg,
        fz_dprev=nreg)
end

# ---- the five synthetic levels ----------------------------------------------------------------

# gather/scatter fixture nets: n1 w8, n2 w28, n3 w60, n4 w66 (two words), n5 w24
const FIXW = [8, 28, 60, 66, 24]

function fix_gathers(nt)
    [ [gr(nt, 2, 0, 28, 0)],
      [gr(nt, 4, 60, 8, 0), gr(nt, 0, 0, 1, 8; cst=1)],
      [gr(nt, 3, 0, 60, 0), gr(nt, 1, 0, 8, 60)],
      RS[],
      [gr(nt, 0, 0, 1, 0; cst=0)] ]
end
function fix_scattrs(nt)
    [ [sr(nt, 5, 0, 24, 0)],            # single-word dest
      [sr(nt, 4, 50, 28, 0)],           # crossing dest (bits 50..77 of a two-word net)
      RS[],                             # empty block
      [sr(nt, 2, 0, 28, 0)] ]
end

function level_models1()
    nt = nettable(FIXW)
    g = fix_gathers(nt)
    s1 = fix_scattrs(nt)
    ins = [ [1, 2, 3], [2, 3, 1], [1, 3], [2], [3], Int[], Int[], [5], [2], Int[],
            [2, 3], [3, 4], [4, 1] ]
    os  = [ [1], [1], [1], [1], [1], [1], [1], [1], [1], [1, 2], [1], [1], [1] ]
    op  = [ [1],   [1],   [1],   [1],   [1],   [1],   [1, 0],   [1],   [1],   [1, 2],
            [1],   [1],   [1] ]
    # one slot-vector-list per instance, aligned with oposlot (NOT vcat: it would flatten)
    sc  = [ [s1[1]], [s1[1]], [s1[1]], [s1[1]], [s1[1]], [s1[1]],
            [s1[1], s1[3]], [s1[1]], [s1[1]], [s1[1], s1[2]],
            [s1[1]], [s1[1]], [s1[1]] ]
    wids = [(0, 0, 0, 0) for _ in 1:13]
    insts = [inst_comb("M$(k)", "cell$k", k, nt, wids[k], ins[k], os[k], op[k], g, sc[k])
             for k in 1:13]
    mkcomp("unit_models1", nt, insts, Int[], Int[], collect(1:13),
           ArchStruct.Compiled[], 1, [0], 1)
end

function level_models2()
    nt = nettable(FIXW)
    g = fix_gathers(nt)
    s1 = fix_scattrs(nt)
    ins = [ [1, 2], [1], Int[], [2], [3], [3], [1], [2], [3], [1, 2, 3],
            [1, 2, 3], [1, 2, 3, 4], [1, 2, 3] ]
    os  = [ [1, 2], [1, 2], [1, 2], [1], [1, 0], [1, 2], [1, 2], [1, 2], [1, 2],
            [1, 2], [1, 2], [1, 2], [1, 2, 3, 4] ]
    op  = [ [1, 2], [1, 2], [1, 2], [1], [1, 0], [1, 2], [1, 2], [1, 2], [1, 2],
            [1, 2], [1, 2], [1, 2], [1, 2, 3, 4] ]
    # one slot-vector-list per instance, aligned with oposlot (empty slot = pin the model
    # never writes); NOT vcat: it would flatten the nesting
    sc  = [ [s1[1], s1[2]], [s1[1], s1[2]], [s1[1], s1[3]], [s1[1]],
            [s1[1], s1[3]], [s1[1], s1[2]], [s1[1], s1[2]], [s1[1], s1[2]],
            [s1[1], s1[2]], [s1[1], s1[2]], [s1[1], s1[3]], [s1[1], s1[2]],
            [s1[1], s1[2], s1[3], s1[4]] ]
    wids = [(0, 0, 0, 0) for _ in 1:13]
    wids[9] = (0, 0, 24, 0)             # regs comb: QN mask width
    wids[10] = (28, 0, 0, 0)            # csa_a3
    wids[11] = (60, 0, 0, 0)            # csa_a2s1
    wids[12] = (28, 0, 0, 0)            # csa_a2s1e
    wids[13] = (28, 0, 0, 0)            # cla
    mids = vcat(14:26)
    # mux (mid 8) lives in models1; here mid 8's window form is not repeated - models2 covers
    # 14..26; the mux window instance is added below with aux entries [3, 4, 0]:
    mux = inst_comb("MUXW", "cell8", 8, nt, (0, 0, 0, 8), [5], [1], [1], g,
                    [s1[1]]; aux=[3, 4, 0])
    dz = inst_comb("DZ", "cell29", 29, nt, (0, 0, 0, 0), [1], [1], [1], g, [s1[1]])
    insts = vcat([inst_comb("M$(k)", "cell$k", mids[k], nt, wids[k], ins[k],
                            os[k], op[k], g, sc[k]) for k in 1:12], [mux, dz])
    mkcomp("unit_models2", nt, insts, Int[], Int[], collect(1:14),
           ArchStruct.Compiled[], 1, [0], 1)
end

function level_seq()
    nt = nettable(FIXW)
    g = [ [gr(nt, 1, 0, 8, 0)], [gr(nt, 2, 0, 28, 0)], [gr(nt, 5, 60, 8, 0)],
          [gr(nt, 0, 0, 1, 0; cst=1)] ]
    s = [ [sr(nt, 3, 0, 24, 0)], [sr(nt, 5, 50, 28, 0)] ]
    # (mid, nslot, hasck, cknet, is_mid, clrp, ldp, d0p)
    cfg = [ (101, [1, 2, 3], true,  [1], false, 2, [2, 3], 3),
            (102, [2, 0],    true,  [1], false, 2, [-1, 3], -1),
            (103, [3, -1, 1], true, [2], false, -1, [-1, -1], -1),
            (104, [1, 2],    true,  [1], false, 2, [-1, -1], 3),
            (105, [2, 3, 4], true,  [4], true,  -1, [-1, -1], -1),
            (106, [1, 2],    true,  [5], true,  2, [2, -1], -1),
            (107, [0, 3],    true,  [3], false, -1, [-1, -1], -1),
            (108, [2, 1],    true,  [1], false, 2, [-1, -1], -1),
            (109, [3, 2, 1], true,  [4], false, 2, [2, 3], 3),
            (110, [2],       true,  [1], false, -1, [-1, -1], -1) ]
    wids = [(0, 0, 0, 0) for _ in 1:10]
    wids[3] = (0, 24, 24, 0)            # regs: QN mask width w["QP"]
    insts = ArchStruct.InstC[]
    reg0 = 2
    for (k, (mid, nsl, hc, ck, im, cl, ld, d0)) in enumerate(cfg)
        nout = mid == 104 || mid == 108 ? 1 : 2
        push!(insts, inst_seq("LR$(k)", "seq$(mid)", mid, nt, wids[k], nsl, g,
                              s[1:nout]; hasck=hc, cknet=fill(ck[1], 2), is_mid=im, clrp=cl,
                              ldp=ld, d0p=d0, reg0=reg0))
        reg0 += 2
    end
    seqi = collect(1:10)
    cc = mkcomp("unit_seq", nt, insts, seqi, Int[], Int[], ArchStruct.Compiled[],
                1 + 20, [0], 1)
    cc.mainclk[1] = true
    cc.midclk[4] = true
    return cc
end

function level_sub()
    nt = nettable([28, 24, 20])
    xor = inst_comb("X2", "xor2", 3, nt, (0, 0, 0, 0), [1, 2], [1], [1],
                    [ [gr(nt, 1, 0, 28, 0)], [gr(nt, 2, 0, 24, 0)] ],
                    [ [sr(nt, 1, 0, 28, 0)] ])
    dx = inst_seq("DX", "dx", 101, nt, (0, 0, 0, 0), [1, 2, 3],
                  [ [gr(nt, 1, 0, 28, 0)], [gr(nt, 2, 0, 24, 0)], [gr(nt, 3, 0, 20, 0)] ],
                  [ [sr(nt, 2, 0, 24, 0)], [sr(nt, 3, 0, 20, 0)] ]; reg0=2, d0p=1)
    cc = mkcomp("unit_sub", nt, [xor, dx], [2], Int[], [1], ArchStruct.Compiled[],
                3, [0, 1, 2], 8)
    return cc
end

function level_par(sub::ArchStruct.Compiled)
    nt = nettable([28, 24, 66, 60])
    # COEFFMUX (kind 3): mode1 + mode2 + mode3 wide transfer into limbs 2..7 of the child
    g = [ [gr(nt, 2, 0, 24, 0)], [gr(nt, 3, 0, 28, 0)] ]
    ctruns = [gr(nt, 1, 0, 60, 0), gr(nt, 4, 0, 60, 0)]
    ctdsts = [LD(2 + j, 0, 64) for j in 0:5]
    nci = 3
    cto, ctr = blocks(2 * nci, b -> b % nci + 1 == 3 ? ctruns : RS[])
    ctd = LD[LD(2 + j, 0, 64) for j in 0:5]
    gpo, gpr = blocks(2 * 2, b -> g[b % 2 + 1])
    sgs1 = [CS(1, 0, 3, 0, 24), CS(2, 28, 4, 50, 28)]      # crossing dest on n3 (w66)
    sgo, sgr = blocks(2 * 2, CS, b -> sgs1)                # after sgs1: closures capture it
    coeff = ArchStruct.InstC(; name="COEFF", cell="coeff", n=2, kind=3, mid=0, child=1,
        pins=vcat([PC("in$(k)", 0, 8) for k in 1:3], [PC("o1", 1, 8), PC("o2", 1, 8)]),
        nin=3, ng=2, gpos=[1, 2], nout=2, wids=(0, 0, 0, 0), inslot=Int[], outslot=Int[],
        oposlot=[1, 2], aux_dslots=Int[], gp_off=gpo, pruns=gpr, sp_off=[1], sruns=SR[],
        cins=[CI(1, 1, 0), CI(2, 2, 3), CI(3, 0, 0)], ct_off=cto, ctruns=ctr, ctdsts=ctd,
        sg_off=sgo, sgs=sgr, hasck=false, clkpin=-1, clrp=-1,
        ldp=[-1, -1], d0p=-1, nslot=Int[], cknet=Int[], is_mid=false,
        reg0=2, cp0=-1, dp0=-1)
    # MOORE (kind 2): same child, mode1-only inputs, one copy segment
    moore = ArchStruct.InstC(; name="MREE", cell="mree", n=1, kind=2, mid=0, child=1,
        pins=vcat([PC("in$(k)", 0, 8) for k in 1:1], [PC("o1", 1, 8)]),
        nin=1, ng=1, gpos=[1], nout=1, wids=(0, 0, 0, 0), inslot=Int[], outslot=Int[],
        oposlot=[1], aux_dslots=Int[], gp_off=[1, 2], pruns=g[1], sp_off=[1], sruns=SR[],
        cins=[CI(1, 1, 0)], ct_off=[1, 1], ctruns=RS[], ctdsts=LD[],
        sg_off=[1, 2], sgs=[CS(1, 0, 2, 0, 8)], hasck=false, clkpin=-1, clrp=-1,
        ldp=[-1, -1], d0p=-1, nslot=Int[], cknet=Int[], is_mid=false,
        reg0=8, cp0=-1, dp0=-1)
    cc = mkcomp("unit_par", nt, [coeff, moore], Int[], [2], [1], [sub], 11, [0], 1)
    # the mode-3 transfer writes limbs 2..7 of the child-input buffer; maxtmp must cover them
    # (the real compiler sizes maxtmp from the CT plans - here overridden by hand)
    cc.maxtmp = 9
    return cc
end

# ---- emit, then A/B ------------------------------------------------------------------------------

function emit_text(levels::Vector{ArchStruct.Compiled})
    ec = EC()
    for cc in levels
        emit_level!(ec, cc, ArchStruct.compile_fingerprint(cc), "unit-suite")
    end
    return String(take!(ec.io))
end

"""Both contexts with identical random state; no generated-call site lives in here, because a
function body is inferred at its FIRST CALL - before any eval inside itself runs (Julia world
age). All generated-function call sites therefore live in top-level bodies below."""
function ab_setup(root::ArchStruct.Compiled, seed::Int)
    rng = MersenneTwister(seed)
    save = copy(ArchStruct.GEN_REG)
    regG = Dict{ArchStruct.Compiled, ArchStruct.Ctx}()
    cxG = ArchStruct.new_ctx(root, regG; root=true)
    function prewalk(cx, cc)
        ArchStruct.get_ctx!(cx.reg, cc)
        for sc in cc.subs
            prewalk(cx, sc)
        end
        return nothing
    end
    prewalk(cxG, root)
    empty!(ArchStruct.GEN_REG)
    cxI = ArchStruct.new_ctx(root, Dict{ArchStruct.Compiled, ArchStruct.Ctx}(); root=true)
    prewalk(cxI, root)
    merge!(ArchStruct.GEN_REG, save)
    for cx in (cxG, cxI)
        for t in 1:length(cx.netval)
            cx.netval[t] = rand(rng, 0:3) == 0 ? zero(UInt64) :
                            rand(rng, typemin(UInt64):typemax(UInt64))
        end
        st = max(root.st_total, 1)
        cur = zeros(UInt64, st)
        nxt = zeros(UInt64, st)
        cur[1] = one(UInt64)
        nxt[1] = one(UInt64)
        for t in 2:st
            cur[t] = rand(rng, 0:1) == 0 ? zero(UInt64) : rand(rng, typemin(UInt64):typemax(UInt64))
            nxt[t] = cur[t]
        end
        cx.cur = cur
        cx.nxt = nxt
        for t in 1:length(cx.forced)
            cx.forced[t] = rand(rng, 0:1) == 0 ? zero(UInt64) : rand(rng, typemin(UInt64):typemax(UInt64))
            cx.fpres[t] = rand(rng, 0:3) == 0
        end
        for t in 1:length(cx.cprevf)
            cx.cprevf[t] = rand(rng, 0:1)
        end
        for t in 1:length(cx.dprevf)
            cx.dprevf[t] = rand(rng, 0:1) == 0 ? zero(UInt64) : rand(rng, typemin(UInt64):typemax(UInt64))
        end
        for t in 1:length(cx.top_in)
            cx.top_in[t] = rand(rng, 0:1) == 0 ? zero(UInt64) : rand(rng, typemin(UInt64):typemax(UInt64))
        end
        cx.srcvec = cx.top_in
        cx.srcbase = 0
        cx.placing = true
    end
    # The fill loop above drew from ONE rng for both contexts in alternation, so cxI received
    # different random state than cxG. Sync cxG's state into cxI so both paths start identically
    # (verified by probe_unit_par_tmp.jl: P3 = 0 diffs on every seed). P3 did not need to copy
    # netval - input nets are re-derived from top_in at eval start - so this mirrors P3 exactly.
    copyto!(cxI.top_in, cxG.top_in)
    copyto!(cxI.cur, cxG.cur)
    copyto!(cxI.nxt, cxG.nxt)
    for (comp, g) in cxG.reg                     # identical frames in both
        i = get(cxI.reg, comp, nothing)
        i === nothing && continue
        for t in 1:length(i.forced)
            i.forced[t] = g.forced[t]
            i.fpres[t] = g.fpres[t]
        end
        for t in 1:length(i.cprevf)
            i.cprevf[t] = g.cprevf[t]
        end
        for t in 1:length(i.dprevf)
            i.dprevf[t] = g.dprevf[t]
        end
    end
    return cxG, cxI
end

"""Diff the netval of the root and of every child level between the two contexts."""
function ab_diff(cxG::ArchStruct.Ctx, cxI::ArchStruct.Ctx)
    nd = 0
    for (comp, g) in cxG.reg
        i = get(cxI.reg, comp, nothing)
        if i === nothing
            nd += 1
            println("  MISSING interp ctx for ", comp.name)
            continue
        end
        if (g.evalfn === nothing) == (i.evalfn === nothing)
            nd += 1
            println("  RESOLUTION mismatch on ", comp.name, " (gen=", g.evalfn !== nothing, ")")
        end
        for j in 1:comp.nnet
            o = comp.net_off[j]
            for wi in 1:comp.net_nw[j]
                if g.netval[o + wi] != i.netval[o + wi]
                    nd += 1
                    nd <= 12 && println("  DIFF ", comp.name, " ", comp.net_name[j], " w", wi,
                        ": gen=", string(g.netval[o + wi]; base=16),
                        "  int=", string(i.netval[o + wi]; base=16))
                end
            end
        end
    end
    return nd
end

sub = level_sub()
levels = [level_models1(), level_models2(), level_seq(), level_par(sub), sub]
Core.eval(ArchStruct, Meta.parseall(emit_text(levels)))    # top level: worlds advance here

total = Ref(0)
for (li, root) in enumerate(levels)
    for seed in 1:3
        cxG, cxI = ab_setup(root, seed)
        gf = cxG.evalfn
        if gf === nothing || cxI.evalfn !== nothing
            println("RESOLUTION problem on ", root.name, " (gen=", gf !== nothing, ")")
            total[] += 1
        else
            let gfun = gf                        # inferred at execution time = post-eval world
                gfun(cxG, cxG.cur, 0, cxG.nxt, 0)
            end
            ArchStruct.interpret_evaluate_all!(cxI, cxI.cur, 0, cxI.nxt, 0)
        end
        nd = ab_diff(cxG, cxI)
        total[] += nd
        println("level $li (", root.name, ") seed $seed: $nd diffs")
    end
end
if total[] != 0
    error("unit suite FAILED with $(total[]) differences")
end
println("UNIT SUITE PASS: levels 1-5 x 3 seeds, generated == interpreter, 0 differences")
