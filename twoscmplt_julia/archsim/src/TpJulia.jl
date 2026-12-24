# TpJulia.jl - the Julia timing/power simulation of structural SimLib netlists, from the
# Python-produced ArchTime export: out/tp/<cell>/archtime_in.json, written by CarrySave's
# lib/tp_swift.py export() (schema in ~/.claude/plans/julia-tp-sim.md appendix).
# Plan: julia-tp-sim.md - step 3 is the period loop below, a hand-written transliteration of
# TimedSim.step (CarrySave lib/tp_sim.py) / ArchTime (TwosCmplt Examples/ArchTime/main.swift)'s
# arithmetic in the same order (the discipline of CarrySave's docs/procedures/timing_power.md
# S3.1). JSON null = NaN throughout (ArchTime's convention: tp_swift.py _nonan() writes NaN as
# null). Data indices (net ids, output indices, pin indices, transition keys) are 0-based as
# exported; Julia array positions are 1-based (index = data index + 1).
module TpJulia

using JSON

export GateTrans, GateType, FFType, Leaf, PeriodInput, StaRow, F3Net, Req, load_req
export GateC, TpSim, run!, write_result, write_summary, Changes, write_changes

# ============================== loader ==============================

struct GateTrans
    key::Int                 # old << nin | new
    sw::Vector{Int}          # switching output indices (0-based)
    dly::Vector{Float64}     # shared delay ps per load-axis entry (aligned with GateType.loads);
                             # empty iff sw empty
    dlyOut::Vector{Union{Missing,Vector{Float64}}}
    # per output: missing (no own delay -> use `dly` at the largest switching output's load,
    # tp_cells.py:80-83) or a delay table ps per load-axis entry (dly_out_ps)
    c::Vector{Float64}       # capacitance c_fF per load-axis entry (aligned with GateType.loads)
end

struct GateType
    name::String
    nin::Int
    nout::Int
    loads::Vector{Float64}
    truth::Vector{Int}       # 2^nin entries, bit i = input i in gate_table order; -1 = undefined
    leak::Vector{Float64}    # leakage_nW per input state (null -> NaN)
    tau::Float64
    oneHot::Vector{Int}      # input indices of one-hot selects (0-based)
    rank::Vector{Int}        # rank per input in name order
    trans::Vector{GateTrans}
end

struct FFType
    name::String
    next::Int                 # 0 = d, 1 = toggle, 2 = load_enable, 3 = jk, 4 = load_toggle
    pD::Int; pT::Int; pL::Int; pJ::Int; pK::Int; ck::Int; clr::Int; alEn::Int; alVal::Int
    initPin::Int; initVal::Int
    gated::Bool
    cState::Float64; cClkb::Float64; leak::Float64; hold::Float64
    data::Vector{Int}         # data pin indices into the leaf's input list
    dataNames::Vector{String}
    setup::Vector{Vector{Float64}}   # per data pin: [rise, fall] setup limit ps
end

struct Leaf
    name::String
    flop::Bool
    tidx::Int                 # the export's "type": index into gates (gate) or flops (flop)
    ins::Vector{Int}          # input net ids, in the gate type's input order
    outs::Vector{Int}         # output net ids
    pol::Vector{Int}          # 1 if QP (flops); empty for gates
    tcq::Vector{Vector{Float64}}  # per output [rise, fall] clock-to-Q ps (flops); NaN = none
    cl::Vector{Float64}       # C_L per output (gates); empty for flops
    meanCl::Float64           # mean output load (NaN = none)
    sym::String
end

struct PeriodInput
    a::Vector{Vector{UInt64}} # half-A bus values, 64-bit words, the lowest first (after TimedSim._held, as exported)
    b::Vector{Vector{UInt64}} # half-B bus values
    t::Vector{Float64}        # change time per bus, ps (null -> NaN)
    sa::Int                   # STA window index for half A (-1 = power-up period)
    sb::Int
end

struct StaRow
    early::Vector{Float64}    # earliest arrival ps per net (null -> NaN)
    late::Vector{Float64}     # latest arrival ps per net
end

struct F3Net
    name::String
    nets::Vector{Int}         # bit net ids
end

struct Req
    per::Float64              # T_PER, ps
    hv2::Float64              # 0.5 * VDD^2
    nNets::Int
    netNames::Vector{String}
    load::Vector{Float64}     # C_L, fF, per net
    consts::Vector{Pair{Int,Int}}   # the export's "const": [netId, value]
    inputs::Vector{NTuple{4,Int}}   # [netId, busIdx, bitIdx, isClock]
    nBuses::Int
    gates::Vector{GateType}
    flops::Vector{FFType}
    leaves::Vector{Leaf}
    outputs::Vector{Int}
    periods::Vector{PeriodInput}
    sta::Vector{StaRow}
    f3::Vector{F3Net}
end

f64(x) = x === nothing ? NaN : Float64(x)
i64(x) = Int(x)
fv(a) = [f64(x) for x in a]
iv(a) = [i64(x) for x in a]

function load_gate(g)::GateType
    trans = [GateTrans(i64(t["key"]), iv(t["sw"]), fv(t["dly"]),
                       [x === nothing ? missing :
                        (x isa AbstractVector ? fv(x) :
                         error("dlyOut entry is neither null nor a list")) for x in t["dlyOut"]],
                       fv(t["c"]))
             for t in g["trans"]]
    return GateType(g["name"], i64(g["nin"]), i64(g["nout"]), fv(g["loads"]), iv(g["truth"]),
                    fv(g["leak"]), f64(g["tau"]), iv(g["oneHot"]), iv(g["rank"]), trans)
end

function load_flop(f)::FFType
    return FFType(f["name"], i64(f["next"]),
                  i64(f["pD"]), i64(f["pT"]), i64(f["pL"]), i64(f["pJ"]), i64(f["pK"]), i64(f["ck"]), i64(f["clr"]),
                  i64(f["alEn"]), i64(f["alVal"]), i64(f["initPin"]), i64(f["initVal"]),
                  Bool(f["gated"]),
                  f64(f["cState"]), f64(f["cClkb"]), f64(f["leak"]), f64(f["hold"]),
                  iv(f["data"]), [String(s) for s in f["dataNames"]],
                  [fv(v) for v in f["setup"]])
end

function load_leaf(l)::Leaf
    return Leaf(l["name"], Bool(l["flop"]), i64(l["type"]), iv(l["ins"]), iv(l["outs"]),
                iv(l["pol"]), [fv(v) for v in l["tcq"]], fv(l["cl"]), f64(l["meanCl"]),
                l["sym"])
end

"""A bus value given as hex text, as 64-bit words, the lowest first: a bus may have any width."""
buswords(hex::AbstractString) =
    [parse(UInt64, hex[max(1, e - 15):e]; base=16) for e in length(hex):-16:1]

"""Load an archtime_in.json (the request ArchTime reads) into Julia structures."""
function load_req(path::String)::Req
    d = JSON.parsefile(path)
    return Req(f64(d["per"]), f64(d["hv2"]), i64(d["nNets"]), [String(s) for s in d["netNames"]],
               fv(d["load"]),
               [Pair(i64(c[1]), i64(c[2])) for c in d["const"]],
               [NTuple{4,Int}(i64(x) for x in inp) for inp in d["inputs"]],
               i64(d["nBuses"]),
               [load_gate(g) for g in d["gates"]],
               [load_flop(f) for f in d["flops"]],
               [load_leaf(l) for l in d["leaves"]],
               iv(d["outputs"]),
               [PeriodInput([buswords(x) for x in p["a"]], [buswords(x) for x in p["b"]], fv(p["t"]), i64(p["sa"]), i64(p["sb"]))
                for p in d["periods"]],
               [StaRow(fv(r[1]), fv(r[2])) for r in d["sta"]],
               [F3Net(n["name"], iv(n["nets"])) for n in d["f3"]])
end

# ============================== compiled gate ==============================

struct GateC
    name::String
    nin::Int; nout::Int; nL::Int
    tau::Float64
    ohMask::Int; hasOH::Bool
    truth::Vector{Int}
    leak::Vector{Float64}
    rank::Vector{Int}
    loads::Vector{Float64}
    dense::Union{Vector{Int},Nothing}   # nin <= 8: transition index by (old<<nin)|new, -1 none
    sparse::Dict{Int,Int}                # nin > 8: same
    c::Vector{Float64}                   # nT*nL, capacitance fF
    dly::Vector{Float64}                 # nT*nL, delay ps (NaN when the transition has none)
    swOff::Vector{Int}                   # nT+1 cumulative counts; transition k uses swF[swOff[k]+1:swOff[k+1]]
    swF::Vector{Int}                     # switching output indices (0-based)
    ownOff::Vector{Int}                  # nT*nout: (k-1)*nout + (o+1) -> ownF start (1-based) or -1
    ownF::Vector{Float64}
end

function compile_gate(g::GateType)::GateC
    nL = length(g.loads)
    nT = length(g.trans)
    dense = g.nin <= 8 ? fill(-1, 1 << (2 * g.nin)) : nothing
    sparse = Dict{Int,Int}()
    c = fill(NaN, nT * nL); dly = fill(NaN, nT * nL)
    swOff = zeros(Int, nT + 1); swF = Int[]
    ownOff = fill(-1, nT * g.nout); ownF = Float64[]
    for (k, t) in enumerate(g.trans)
        ki = k - 1
        if g.nin <= 8
            dense[t.key + 1] = ki
        else
            sparse[t.key] = ki
        end
        if length(t.c) != nL || (!isempty(t.dly) && length(t.dly) != nL)
            error("MissingData: $(g.name): a transition's c_fF or dly_ps does not have one value per load")
        end
        for i in 1:nL
            c[ki * nL + i] = t.c[i]
            if i <= length(t.dly)
                dly[ki * nL + i] = t.dly[i]
            end
        end
        for o in t.sw
            push!(swF, o)
        end
        swOff[k + 1] = length(swF)
        for (oi, x) in enumerate(t.dlyOut)
            if x isa Vector{Float64} && !isempty(x)
                if length(x) != nL
                    error("MissingData: $(g.name): a dly_out_ps does not have one value per load")
                end
                ownOff[ki * g.nout + oi] = length(ownF) + 1
                append!(ownF, x)
            end
        end
    end
    ohMask = isempty(g.oneHot) ? 0 : reduce(|, (1 << i for i in g.oneHot); init=0)
    return GateC(g.name, g.nin, g.nout, nL, g.tau, ohMask, !isempty(g.oneHot),
                 g.truth, g.leak, g.rank, g.loads, dense, sparse, c, dly, swOff, swF, ownOff, ownF)
end

@inline function lookup(g::GateC, old::Int, new::Int)
    key = (old << g.nin) | new
    return g.nin <= 8 ? g.dense[key + 1] : get(g.sparse, key, -1)
end

function keyText(g::GateC, old::Int, new::Int)
    f(x) = join((string((x >> i) & 1) for i in 0:g.nin-1), " ")
    return "$(f(old)) -> $(f(new))"
end

# atLoad (SimLib lib/gate_table.py via tp_cells): straight lines between measured loads, the
# last segment's line beyond them (ArchTime main.swift atLoad, same arithmetic)
function atLoad(vals::AbstractVector{<:Real}, loads::AbstractVector{<:Real}, x::Real)::Float64
    n = length(loads)
    for i in 1:(n-1)
        if x <= loads[i+1] || i == n-1
            a, b = loads[i], loads[i+1]
            return vals[i] + (vals[i+1] - vals[i]) * (x - a) / (b - a)
        end
    end
    return Float64(vals[1])
end

# ============================== the simulation ==============================

const IN, SW, LK, CK = 0, 1, 2, 3     # per-leaf energy parts: internal, switching, leakage, clock

mutable struct TpSim
    r::Req
    gates::Vector{GateC}
    per::Float64
    hv2::Float64
    nLeaves::Int
    nNets::Int
    lFlop::Vector{Bool}
    lType::Vector{Int}          # 0-based index into gates or flops
    lMean::Vector{Float64}
    lInOff::Vector{Int}         # 1-based offsets: leaf li's inputs = lIns[lInOff[li]:lInOff[li+1]-1]
    lIns::Vector{Int}
    lOutOff::Vector{Int}
    lOuts::Vector{Int}
    lCl::Vector{Float64}       # output loads (flops: zeros, as in ArchTime)
    load::Vector{Float64}      # C_L per net
    v::Vector{UInt8}
    old::Vector{UInt8}
    q::Vector{UInt8}           # flip-flop states, per leaf
    qInit::BitVector
    pend::Vector{Int}          # per leaf: -1, or the input state held while one-hot inputs are not
    tStamp::Vector{Int}
    tVal::Vector{Float64}
    tList::Vector{Int}
    halfId::Int
    last::Vector{Float64}      # net -> time of its last change on the run's time axis
    t0::Float64
    period::Int
    chT::Vector{Float64}       # scratch: one gate's changes
    chP::Vector{Int}
    stT::Vector{Float64}       # scratch: transition steps
    stS::Vector{Int}
    outT::Vector{Float64}      # scratch: output switch times of one gate (NaN = none)
    eInputs::Float64
    eGates::Float64
    eFlops::Float64
    eFlopNets::Float64
    eLeak::Float64
    nTrans::Int
    nGrouped::Int
    nFallback::Int
    nGlitch::Int
    nHeld::Int
    nMerged::Int
    leafE::Vector{Float64}     # 4 parts per leaf; leaf li at 4*(li-1)+k+1, INPUTS_NODE at li = nLeaves+1
    leafTouched::BitVector
    symIdx::Dict{String,Int}
    syms::Vector{String}
    byCell::Vector{Float64}
    cellTouched::BitVector
    leafSym::Vector{Int}
    setup::Vector{Union{Nothing,Tuple{Float64,Int,Int}}}   # (slack, period, data-pin index)
    hold::Vector{Union{Nothing,Tuple{Float64,Int,Int}}}
    late::Vector{Tuple{Float64,Int}}   # per output: (latest arrival, period), (-1.0, -1) = never
    tRows::Vector{Float64}     # per period: latest output arrival (NaN = none)
    outside::Int
    f3::Vector{Vector{String}} # per period: hex strings of the F3 nets
    outTA::Vector{Float64}     # outputs' half-A arrival times of the current period
    lkHalf::Vector{Float64}    # per gate leaf: leakage of one half in its current input state (NaN = not known)
    foOff::Vector{Int}         # fan-out: net n (0-based) drives leaves fo[foOff[n+1]:foOff[n+2]-1]
    fo::Vector{Int}
    dStamp::Vector{Int}        # per leaf: = halfId when one of its inputs has changed in this half
end

function TpSim(r::Req)
    gates = [compile_gate(g) for g in r.gates]
    nLeaves = length(r.leaves)
    nNets = r.nNets
    ins = Int[]; outs = Int[]; cl = Float64[]
    inOff = [1]; outOff = [1]; sy = Int[]
    symIdx = Dict{String,Int}(); syms = String[]
    for lf in r.leaves
        append!(ins, lf.ins); push!(inOff, inOff[end] + length(lf.ins))
        append!(outs, lf.outs); push!(outOff, outOff[end] + length(lf.outs))
        append!(cl, lf.flop ? zeros(Float64, length(lf.outs)) : lf.cl)
        if !haskey(symIdx, lf.sym)
            symIdx[lf.sym] = length(syms) + 1
            push!(syms, lf.sym)
        end
        push!(sy, symIdx[lf.sym])
    end
    mi = maximum((g.nin for g in gates); init=1)
    mo = maximum((g.nout for g in gates); init=1)
    return TpSim(r, gates, r.per, r.hv2, nLeaves, nNets,
                 [lf.flop for lf in r.leaves], [lf.tidx for lf in r.leaves],
                 [lf.meanCl for lf in r.leaves],
                 inOff, ins, outOff, outs, cl, r.load,
                 zeros(UInt8, nNets), zeros(UInt8, nNets),
                 zeros(UInt8, nLeaves), falses(nLeaves), fill(-1, nLeaves),
                 zeros(Int, nNets), zeros(Float64, nNets), Int[], 0,
                 fill(-Inf, nNets), 0.0, 0,
                 zeros(Float64, mi), zeros(Int, mi),
                 zeros(Float64, mi + 2), zeros(Int, mi + 2),
                 fill(NaN, mo),
                 0.0, 0.0, 0.0, 0.0, 0.0,
                 0, 0, 0, 0, 0, 0,
                 fill(0.0, 4 * (nLeaves + 1)), falses(nLeaves + 1),
                 symIdx, syms, zeros(length(syms)), falses(length(syms)), sy,
                 fill(nothing, nLeaves), fill(nothing, nLeaves),
                 fill((-1.0, -1), length(r.outputs)), Float64[],
                 0, Vector{Vector{String}}(),
                 Float64[NaN for _ in 1:length(r.outputs)], fill(NaN, nLeaves),
                 fanout(ins, inOff, nLeaves, nNets)..., zeros(Int, nLeaves))
end

# net -> the leaves it drives, as offsets (CSR); a leaf reading a net on two pins is listed twice
function fanout(ins::Vector{Int}, inOff::Vector{Int}, nLeaves::Int, nNets::Int)
    cnt = zeros(Int, nNets + 1)
    for li in 1:nLeaves, i in inOff[li]:inOff[li+1]-1
        cnt[ins[i]+2] += 1
    end
    off = cumsum(cnt) .+ 1
    fo = zeros(Int, length(ins)); pos = copy(off)
    for li in 1:nLeaves, i in inOff[li]:inOff[li+1]-1
        n = ins[i]; fo[pos[n+1]] = li; pos[n+1] += 1
    end
    return off, fo
end

@inline insRange(sim::TpSim, li::Int) = sim.lInOff[li]:sim.lInOff[li+1]-1

@inline function state(a::Vector{UInt8}, sim::TpSim, li::Int)::Int
    b = sim.lInOff[li]
    s = 0
    @inbounds for i in b:sim.lInOff[li+1]-1
        s |= Int(a[sim.lIns[i]+1]) << (i - b)
    end
    return s
end

@inline function addLeaf!(sim::TpSim, li::Int, k::Int, x::Float64)
    sim.leafTouched[li] = true
    sim.leafE[4 * (li-1) + k + 1] += x
end

@inline inT(sim::TpSim, n::Int) = sim.tStamp[n+1] == sim.halfId

function setT!(sim::TpSim, n::Int, x::Float64)
    if sim.tStamp[n+1] != sim.halfId
        sim.tStamp[n+1] = sim.halfId
        push!(sim.tList, n)
        @inbounds for j in sim.foOff[n+1]:sim.foOff[n+2]-1
            sim.dStamp[sim.fo[j]] = sim.halfId
        end
    end
    sim.tVal[n+1] = x
end

busbit(w::Vector{UInt64}, k::Int) = (k >> 6) < length(w) ? UInt8((w[(k >> 6) + 1] >> (k & 63)) & 1) : 0x00

function setInputs!(sim::TpSim, vals::Vector{Vector{UInt64}}, h::Int)
    fill!(sim.v, 0x00)
    for c in sim.r.consts
        sim.v[c.first+1] = UInt8(c.second)
    end
    for x in sim.r.inputs
        sim.v[x[1]+1] = x[4] == 1 ? UInt8(h) : busbit(vals[x[2]+1], x[3])
    end
end

# TimedSim._flop_q: new state on the clock's fall (from prev, the half before), unless a clear
# or async load is active at that edge; then forced by an active clear / async load (from v).
function flopQ(sim::TpSim, li::Int, ft::FFType, prev::Union{Vector{UInt8},Nothing}, timed::Bool)
    qq = sim.q[li]
    loaded = false
    ins = @view sim.lIns[insRange(sim, li)]
    ck = ft.ck >= 0 ? Int(ins[ft.ck+1]) : -1
    if ck >= 0 && prev !== nothing && prev[ck+1] == 1 && sim.v[ck+1] == 0
        tck = (timed && inT(sim, ck)) ? sim.tVal[ck+1] : 0.0
        atEdge(n) = (timed && inT(sim, n) && sim.tVal[n+1] > tck) ? prev[n+1] : sim.v[n+1]
        if ft.next == 0
            qq = prev[Int(ins[ft.pD+1])+1]
        elseif ft.next == 1
            qq = UInt8(xor(qq, prev[Int(ins[ft.pT+1])+1]))
        elseif ft.next == 2
            qq = prev[Int(ins[ft.pL+1])+1] != 0 ? prev[Int(ins[ft.pD+1])+1] : qq
        elseif ft.next == 4   # load_toggle: L ? D : Q xor T
            qq = prev[Int(ins[ft.pL+1])+1] != 0 ? prev[Int(ins[ft.pD+1])+1] : UInt8(xor(qq, prev[Int(ins[ft.pT+1])+1]))
        else                  # jk: Q ? ~K : J (lib/tp_sim.py NEXT)
            qq = qq != 0 ? UInt8(xor(prev[Int(ins[ft.pK+1])+1], 0x01)) : prev[Int(ins[ft.pJ+1])+1]
        end
        if ft.clr >= 0 && atEdge(Int(ins[ft.clr+1])) != 0
            qq = UInt8(0)
        end
        if ft.alEn >= 0 && atEdge(Int(ins[ft.alEn+1])) != 0
            qq = atEdge(Int(ins[ft.alVal+1]))
        end
        loaded = true
    end
    if ft.clr >= 0 && sim.v[Int(ins[ft.clr+1])+1] != 0
        qq = UInt8(0)
    end
    if ft.alEn >= 0 && sim.v[Int(ins[ft.alEn+1])+1] != 0
        qq = sim.v[Int(ins[ft.alVal+1])+1]
    end
    return qq, loaded
end

function gateOut!(sim::TpSim, li::Int, g::GateC, s::Int)
    bits = g.truth[s+1]
    if bits < 0
        error("MissingData: $(sim.r.leaves[li].name) ($(g.name)): input state $s not in the gate table")
    end
    ob = sim.lOutOff[li]
    @inbounds for k in 0:g.nout-1
        sim.v[sim.lOuts[ob+k]+1] = UInt8((bits >> k) & 1)
    end
end

function setFlopOuts!(sim::TpSim, li::Int, qq::UInt8)
    lf = sim.r.leaves[li]
    ob = sim.lOutOff[li]
    for k in 0:length(lf.outs)-1
        sim.v[sim.lOuts[ob+k]+1] = lf.pol[k+1] == 1 ? qq : UInt8(1 - qq)
    end
end

@inline function swapHalf!(sim::TpSim)
    sim.v, sim.old = sim.old, sim.v
end

# TimedSim.power_up: start state and the settled values of half B of period 0
function powerUp!(sim::TpSim, vals::Vector{Vector{UInt64}})
    for h in 0:1
        setInputs!(sim, vals, h)
        for li in 1:sim.nLeaves
            if sim.lFlop[li]
                ft = sim.r.flops[sim.lType[li]+1]
                if !sim.qInit[li]
                    ins = @view sim.lIns[insRange(sim, li)]
                    sim.q[li] = ft.initPin >= 0 ? sim.v[Int(ins[ft.initPin+1])+1] : UInt8(ft.initVal)
                    sim.qInit[li] = true
                end
                (qq, _) = flopQ(sim, li, ft, h == 0 ? nothing : sim.old, false)
                sim.q[li] = qq
                setFlopOuts!(sim, li, sim.q[li])
            else
                g = sim.gates[sim.lType[li]+1]
                s = state(sim.v, sim, li)
                if g.hasOH && count_ones(s & g.ohMask) != 1
                    error("MissingData: $(sim.r.leaves[li].name) ($(g.name)): selects not one-hot at power-up; no start value for its output")
                end
                gateOut!(sim, li, g, s)
                sim.lkHalf[li] = g.leak[s+1] * sim.per / 2 * 1e-6
            end
        end
        swapHalf!(sim)
    end
    sim.period = 0
end

# (internal, switching) energy of transition k1 (1-based) at leaf li (tp_cells.Gate.energy_parts_fJ)
function energyParts(sim::TpSim, g::GateC, k1::Int, li::Int)
    cs = (k1-1) * g.nL
    nsw = g.swOff[k1+1] - g.swOff[k1]
    if nsw == 0
        return (sim.hv2 * atLoad(@view(g.c[cs+1:cs+g.nL]), g.loads, sim.lMean[li]), 0.0)
    end
    c0 = g.c[cs+1]
    ssum = 0.0
    for y in (g.swOff[k1]+1):g.swOff[k1+1]
        o = g.swF[y]
        ssum += atLoad(@view(g.c[cs+1:cs+g.nL]), g.loads, sim.lCl[sim.lOutOff[li]+o]) - c0
    end
    e = sim.hv2 * (c0 + ssum / nsw)
    ei = sim.hv2 * c0
    return (ei, e - ei)
end

# delay of transition k1 at leaf li to output o (0-based) (tp_cells.Gate.delay_ps)
function delay(sim::TpSim, g::GateC, k1::Int, li::Int, o::Int)::Float64
    own = g.ownOff[(k1-1) * g.nout + (o+1)]
    if own >= 0
        return atLoad(@view(g.ownF[own:own+g.nL-1]), g.loads, sim.lCl[sim.lOutOff[li]+o])
    end
    mx = -Inf
    for y in (g.swOff[k1]+1):g.swOff[k1+1]
        cl = sim.lCl[sim.lOutOff[li]+g.swF[y]]
        if cl > mx
            mx = cl
        end
    end
    cs = (k1-1) * g.nL
    return atLoad(@view(g.dly[cs+1:cs+g.nL]), g.loads, mx)
end

# TimedSim.half: one timed half; values, times (period ps), energies and register checks
function half!(sim::TpSim, vals::Vector{Vector{UInt64}}, tin::Vector{Float64}, h::Int)
    r = sim.r
    tStart = h == 0 ? 0.0 : sim.per / 2
    setInputs!(sim, vals, h)
    sim.halfId += 1
    empty!(sim.tList)
    for x in r.inputs
        n = x[1]
        if sim.old[n+1] != sim.v[n+1]
            if x[4] == 1
                setT!(sim, n, tStart)
            else
                tt = tin[x[2]+1]
                if isnan(tt)
                    error("MissingData: input $(r.netNames[n+1]): no change time")
                end
                setT!(sim, n, tt)
            end
            sim.eInputs += sim.hv2 * sim.load[n+1]
            addLeaf!(sim, sim.nLeaves + 1, SW, sim.hv2 * sim.load[n+1])
        end
    end
    for li in 1:sim.nLeaves
        if sim.lFlop[li]
            flopHalf!(sim, li, h)
            continue
        end
        g = sim.gates[sim.lType[li]+1]
        base = sim.pend[li]
        if base < 0                              # no input changed this half: outputs and leakage as before
            quiet = sim.dStamp[li] != sim.halfId
            el = sim.lkHalf[li]
            if quiet && !isnan(el)
                @inbounds for k in sim.lOutOff[li]:sim.lOutOff[li+1]-1
                    sim.v[sim.lOuts[k]+1] = sim.old[sim.lOuts[k]+1]
                end
                sim.eLeak += el; addLeaf!(sim, li, LK, el)
                continue
            end
        end
        ins = @view sim.lIns[insRange(sim, li)]
        s = state(sim.v, sim, li)
        if g.hasOH && count_ones(s & g.ohMask) != 1
            # no select (or two) on: the output floats and keeps its value; the input changes wait
            if base < 0
                sim.pend[li] = state(sim.old, sim, li)
            end
            for k in sim.lOutOff[li]:sim.lOutOff[li+1]-1
                sim.v[sim.lOuts[k]+1] = sim.old[sim.lOuts[k]+1]
            end
            el = g.leak[sim.pend[li]+1] * sim.per / 2 * 1e-6
            if isnan(el)
                error("MissingData: $(r.leaves[li].name) ($(g.name)): no leakage for state $(sim.pend[li])")
            end
            sim.eLeak += el; addLeaf!(sim, li, LK, el); sim.nHeld += 1
            continue
        end
        gateOut!(sim, li, g, s)
        el = g.leak[s+1] * sim.per / 2 * 1e-6
        if isnan(el)
            error("MissingData: $(r.leaves[li].name) ($(g.name)): no leakage for state $s")
        end
        sim.eLeak += el; addLeaf!(sim, li, LK, el)
        sim.lkHalf[li] = el
        cur = 0
        nc = 0
        if base >= 0                             # released: changes from the last valid state;
            sim.pend[li] = -1                    # earlier-half changes count from this half's start
            cur = base
            for i in 0:g.nin-1
                ii = Int(ins[i+1])
                if ((s >> i) & 1) != ((base >> i) & 1)
                    nc += 1
                    sim.chT[nc] = inT(sim, ii) ? sim.tVal[ii+1] : tStart
                    sim.chP[nc] = i
                end
            end
        else
            cur = state(sim.old, sim, li)
            for i in 0:g.nin-1
                ii = Int(ins[i+1])
                if inT(sim, ii)
                    nc += 1
                    sim.chT[nc] = sim.tVal[ii+1]
                    sim.chP[nc] = i
                end
            end
        end
        if nc == 0
            continue
        end
        if nc > 1                                # sorted by (time, pin rank), as Python's tuples
            for k in 2:nc
                t = sim.chT[k]; p = sim.chP[k]
                j = k - 1
                while j >= 1 && (sim.chT[j] > t || (sim.chT[j] == t && g.rank[sim.chP[j]+1] > g.rank[p+1]))
                    sim.chT[j+1] = sim.chT[j]; sim.chP[j+1] = sim.chP[j]; j -= 1
                end
                sim.chT[j+1] = t; sim.chP[j+1] = p
            end
        end
        for o in 0:g.nout-1
            sim.outT[o+1] = NaN
        end
        put(m::Int, p0::Int) = (m & ~(1 << p0)) | (Int(sim.v[Int(ins[p0+1])+1]) << p0)
        e = 0.0
        i = 0
        while i < nc
            gn = 1
            while i + gn < nc && sim.chT[i+gn+1] <= sim.chT[i+1] + g.tau
                gn += 1
            end
            tgt = cur
            for k in (i+1):(i+gn)
                tgt = put(tgt, sim.chP[k])
            end
            tRef = sim.chT[i+1]
            # one-hot: merge changes until the state is valid again, timed from the change that
            # makes it valid (break-before-make)
            while g.hasOH && count_ones(tgt & g.ohMask) != 1 && i + gn < nc
                kpos = i + gn + 1
                gn += 1
                tgt = put(tgt, sim.chP[kpos])
                tRef = sim.chT[kpos]
                sim.nMerged += 1
            end
            lo = i + 1
            hi = i + gn
            i += gn
            ns = 1
            sim.stT[1] = tRef; sim.stS[1] = tgt
            if gn > 1
                if lookup(g, cur, tgt) >= 0
                    sim.nGrouped += 1
                else
                    # D3 fallback: single changes, in time order
                    sim.nFallback += 1
                    ns = 0
                    mid = cur
                    if g.hasOH
                        # a multiplexer: data before the selects move, the selects together when
                        # the new one turns on, data after
                        tOh = -Inf; minOh = Inf; anyOh = false
                        for k in lo:hi
                            if (g.ohMask >> sim.chP[k]) & 1 == 1
                                anyOh = true
                                tOh = max(tOh, sim.chT[k])
                                minOh = min(minOh, sim.chT[k])
                            end
                        end
                        for k in lo:hi
                            if (g.ohMask >> sim.chP[k]) & 1 == 0 && (!anyOh || sim.chT[k] < minOh)
                                mid = put(mid, sim.chP[k])
                                ns += 1; sim.stT[ns] = sim.chT[k]; sim.stS[ns] = mid
                            end
                        end
                        if anyOh
                            for k in lo:hi
                                if (g.ohMask >> sim.chP[k]) & 1 == 1
                                    mid = put(mid, sim.chP[k])
                                end
                            end
                            ns += 1; sim.stT[ns] = tOh; sim.stS[ns] = mid
                            for k in lo:hi
                                if (g.ohMask >> sim.chP[k]) & 1 == 0 && sim.chT[k] >= minOh
                                    mid = put(mid, sim.chP[k])
                                    tp = sim.chT[k]
                                    ns += 1
                                    sim.stT[ns] = tp >= tOh ? max(tp, tOh) : tp
                                    sim.stS[ns] = mid
                                end
                            end
                        end
                    else
                        for k in lo:hi
                            mid = put(mid, sim.chP[k])
                            ns += 1; sim.stT[ns] = sim.chT[k]; sim.stS[ns] = mid
                        end
                    end
                end
            end
            for x in 1:ns
                ts = sim.stT[x]; nxt = sim.stS[x]
                if nxt == cur
                    continue
                end
                k1 = lookup(g, cur, nxt)
                if k1 < 0
                    error("MissingData: $(g.name): transition $(keyText(g, cur, nxt)) not in gate_table.yml")
                end
                k1 += 1                       # lookup is 0-based; energyParts/delay take 1-based
                cur = nxt
                sim.nTrans += 1
                ei, es = energyParts(sim, g, k1, li)
                e += ei + es
                addLeaf!(sim, li, IN, ei); addLeaf!(sim, li, SW, es)
                for y in (g.swOff[k1]+1):g.swOff[k1+1]
                    o = g.swF[y]
                    sim.outT[o+1] = ts + delay(sim, g, k1, li, o)
                end
            end
        end
        sim.eGates += e
        sim.byCell[sim.leafSym[li]] += e; sim.cellTouched[sim.leafSym[li]] = true
        ob = sim.lOutOff[li]
        for k in 0:g.nout-1
            n = sim.lOuts[ob+k]
            if sim.v[n+1] != sim.old[n+1]
                if isnan(sim.outT[k+1])
                    error("ModelTableMismatch: $(r.leaves[li].name) ($(g.name)): model switches output $k, the gate table does not")
                end
                setT!(sim, n, sim.outT[k+1])
            elseif !isnan(sim.outT[k+1])
                sim.nGlitch += 1
            end
        end
    end
end

# TimedSim._flop_half: one timed half's flip-flop, with setup/hold and its energies
function flopHalf!(sim::TpSim, li::Int, h::Int)
    r = sim.r
    lf = r.leaves[li]
    ft = r.flops[lf.tidx+1]
    ins = @view sim.lIns[insRange(sim, li)]
    q0 = sim.q[li]
    (qq, loaded) = flopQ(sim, li, ft, sim.old, true)
    sim.q[li] = qq
    el = ft.leak * sim.per / 2 * 1e-6
    sim.eLeak += el; addLeaf!(sim, li, LK, el)
    ck = ft.ck >= 0 ? Int(ins[ft.ck+1]) : -1
    if ck >= 0 && inT(sim, ck) && !ft.gated
        sim.eFlops += sim.hv2 * ft.cClkb; addLeaf!(sim, li, CK, sim.hv2 * ft.cClkb)
    end
    tq = nothing
    if loaded
        tc = sim.tVal[ck+1]
        tq = tc
        cap = sim.t0 + tc                            # the capture edge on the run's time axis
        lim = sim.t0 + (h == 0 ? 0.0 : sim.per / 2) - sim.per
        for (j, pi) in enumerate(ft.data)
            n = Int(ins[pi+1])
            if sim.last[n+1] > lim
                slack = cap + ft.setup[j][sim.old[n+1] != 0 ? 1 : 2] - sim.last[n+1]
                if sim.setup[li] === nothing || slack < sim.setup[li][1]
                    sim.setup[li] = (slack, sim.period, j - 1)
                end
            end
            if inT(sim, n)                           # a data pin changing in the capture half
                hs = sim.tVal[n+1] - (tc + ft.hold)
                if sim.hold[li] === nothing || hs < sim.hold[li][1]
                    sim.hold[li] = (hs, sim.period, j - 1)
                end
            end
        end
    end
    for pin in (ft.clr, ft.alEn)
        if pin >= 0
            n = Int(ins[pin+1])
            if sim.v[n+1] != 0 && inT(sim, n)
                tq = tq === nothing ? sim.tVal[n+1] : max(tq, sim.tVal[n+1])
            end
        end
    end
    setFlopOuts!(sim, li, qq)
    if qq != q0
        if tq === nothing
            error("MissingData: $(lf.name) ($(lf.sym)): Q changed with no clock, clear or load change in this half")
        end
        sim.eFlops += sim.hv2 * ft.cState + (ft.gated ? 2 * sim.hv2 * ft.cClkb : 0.0)
        addLeaf!(sim, li, IN, sim.hv2 * ft.cState)
        addLeaf!(sim, li, CK, ft.gated ? 2 * sim.hv2 * ft.cClkb : 0.0)
        sim.byCell[sim.leafSym[li]] += sim.hv2 * ft.cState; sim.cellTouched[sim.leafSym[li]] = true
        for k in 0:length(lf.outs)-1
            n = lf.outs[k+1]
            d = lf.tcq[k+1][sim.v[n+1] != 0 ? 1 : 2]
            if isnan(d)
                error("MissingData: $(lf.name) ($(lf.sym)): no clock-to-Q for output $k")
            end
            setT!(sim, n, tq + d)
            sim.eFlopNets += sim.hv2 * sim.load[n+1]
            addLeaf!(sim, li, SW, sim.hv2 * sim.load[n+1])
        end
    end
end

# end of a half: last-change times, the STA-window check (outside), values settle (v <-> old)
function endHalf!(sim::TpSim, key::Int)
    for n in sim.tList
        sim.last[n+1] = sim.t0 + sim.tVal[n+1]
    end
    if key >= 0
        row = sim.r.sta[key+1]
        for n in sim.tList
            tv = sim.tVal[n+1]
            ee = row.early[n+1]; ll = row.late[n+1]
            if isnan(ee) || isnan(ll) || !(ee - 1e-9 <= tv <= ll + 1e-9)
                sim.outside += 1
            end
        end
    end
    swapHalf!(sim)
end

# F3 row: the settled values of the F3 nets, hex-packed (4 bits per char, most significant first)
function f3Row!(sim::TpSim)
    row = String[]
    for x in sim.r.f3
        w = length(x.nets)
        k = ((w + 3) ÷ 4) * 4 - 4
        str = ""
        while k >= 0
            nib = 0
            for b in 0:3
                if k + b < w
                    nib |= Int(sim.old[x.nets[k+b+1]+1]) << b
                end
            end
            str *= string(nib, base=16)
            k -= 4
        end
        push!(row, isempty(str) ? "0" : str)
    end
    push!(sim.f3, row)
end

# TimedSim.step's period loop: power-up on period 0, then halves A and B
# --changes (CarrySave tools/arch_run.py timed waveforms): every net's value after power-up and each
# net change (period, half, net 0-based, ps in the period), as tools/tp_run.py python_loop's net_changes
mutable struct Changes
    init::Vector{UInt8}
    ev::Vector{Tuple{Int,Int,Int,Float64}}
end
Changes() = Changes(UInt8[], Tuple{Int,Int,Int,Float64}[])

function record!(ch::Changes, sim::TpSim, k::Int, h::Int)
    for n in sim.tList
        push!(ch.ev, (k, h, n, sim.tVal[n+1]))
    end
end

function run!(sim::TpSim, ch::Union{Nothing,Changes}=nothing)
    for (k, p) in enumerate(sim.r.periods)
        if k == 1
            powerUp!(sim, p.b)
            f3Row!(sim)
            ch === nothing || (ch.init = copy(sim.old))
            continue
        end
        sim.period += 1
        sim.t0 = Float64(sim.period) * sim.per
        half!(sim, p.a, p.t, 0)
        ch === nothing || record!(ch, sim, k - 1, 0)
        for (j, n) in enumerate(sim.r.outputs)
            sim.outTA[j] = inT(sim, n) ? sim.tVal[n+1] : NaN
        end
        endHalf!(sim, p.sa)
        half!(sim, p.b, p.t, 1)
        ch === nothing || record!(ch, sim, k - 1, 1)
        mx = NaN
        for (j, n) in enumerate(sim.r.outputs)
            tt = inT(sim, n) ? sim.tVal[n+1] : sim.outTA[j]
            if isnan(tt)
                continue
            end
            if tt > sim.late[j][1]
                sim.late[j] = (tt, k - 1)
            end
            if isnan(mx) || tt > mx
                mx = tt
            end
        end
        push!(sim.tRows, mx)
        endHalf!(sim, p.sb)
        f3Row!(sim)
    end
end

# ============================== result writer ==============================

# NaN -> NaN, Infinity -> Infinity (as ArchTime's hand-written JSON; Python's json reads them)
function num(x::Float64)
    if isnan(x)
        return "NaN"
    elseif isinf(x)
        return x > 0 ? "Infinity" : "-Infinity"
    else
        return string(x)
    end
end
num(x::Int) = string(x)

function jstr(x::String)
    io = IOBuffer()
    print(io, '"')
    for c in x
        if c == '"' || c == '\\'
            print(io, '\\', c)
        elseif c < ' '
            print(io, "\\u", string(UInt32(c); base=16, pad=4))
        else
            print(io, c)
        end
    end
    print(io, '"')
    return String(take!(io))
end

# the format of CarrySave tools/tp_run.py --net-changes: {per, init: {net: value}, events: [[period, half, net, ps]]}
function write_changes(path::String, sim::TpSim, ch::Changes)
    names = [jstr(n) for n in sim.r.netNames]
    io = IOBuffer()
    print(io, "{\"per\": ", num(sim.per), ", \"init\": {")
    print(io, join((names[n] * ": " * string(v) for (n, v) in enumerate(ch.init)), ", "))
    print(io, "},\n\"events\": [")
    print(io, join(("[$(k), $(h), $(names[n+1]), $(num(t))]" for (k, h, n, t) in ch.ev), ",\n"))
    print(io, "]}\n")
    write(path, String(take!(io)))
end

function write_result(path::String, sim::TpSim, secs::Float64)
    io = IOBuffer()
    print(io, "{\"seconds\": ", num(secs), ", \"outside\": ", sim.outside, ",\n")
    print(io, "\"e\": {\"inputs\": ", num(sim.eInputs), ", \"gates\": ", num(sim.eGates),
          ", \"flops\": ", num(sim.eFlops), ", \"flop_nets\": ", num(sim.eFlopNets),
          ", \"leakage\": ", num(sim.eLeak), "},\n")
    print(io, "\"n\": {\"transitions\": ", sim.nTrans, ", \"grouped\": ", sim.nGrouped,
          ", \"fallback\": ", sim.nFallback, ", \"glitches\": ", sim.nGlitch,
          ", \"onehot_held\": ", sim.nHeld, ", \"onehot_merged\": ", sim.nMerged, "},\n")
    cells = [("\"$(sim.syms[i])\": ", num(sim.byCell[i])) for i in 1:length(sim.syms) if sim.cellTouched[i]]
    print(io, "\"byCell\": {", join((a * b for (a, b) in cells), ", "), "},\n")
    rows = String[]
    for li in 1:sim.nLeaves+1
        if !sim.leafTouched[li]
            continue
        end
        idx = li == sim.nLeaves + 1 ? -1 : li - 1
        push!(rows, "[$idx, [" * join((num(sim.leafE[4*(li-1)+k+1]) for k in 0:3), ", ") * "]]")
    end
    print(io, "\"leaf\": [", join(rows, ",\n"), "],\n")
    for (name, recs) in (("setup", sim.setup), ("hold", sim.hold))
        items = [rec === nothing ? "" : "[$(li-1), $(num(rec[1])), $(rec[2]), $(rec[3])]"
                 for (li, rec) in enumerate(recs) if rec !== nothing]
        print(io, "\"$name\": [", join(items, ", "), "],\n")
    end
    print(io, "\"late\": [", join(["[$(sim.r.outputs[j]), $(num(sim.late[j][1])), $(sim.late[j][2])]"
                                   for j in 1:length(sim.r.outputs)], ", "), "],\n")
    print(io, "\"tRows\": [", join((num(x) for x in sim.tRows), ", "), "],\n")
    print(io, "\"f3\": [", join(["[" * join(("\"" * fr * "\"" for fr in f3row), ", ") * "]"
                                 for f3row in sim.f3], ",\n"), "]}")
    write(path, String(take!(io)))
end

# Compact YAML summary (plan step 4): mean energies by kind and mean power as tools/tp_run.py's
# power.yaml (uW = fJ / T_PER * 1e3), the counts, the worst setup/hold slack and the latest
# output arrival. The critical path is NOT in it: the export carries no via/path data (that
# stays in Python's tp_sta.path / timing.yaml). Hand-written YAML (strings quoted - net names
# contain brackets).
function write_summary(path::String, sim::TpSim)
    r = sim.r
    m = length(r.periods) - 1                      # periods charged (power-up not charged)
    tot = sim.eInputs + sim.eGates + sim.eFlops + sim.eFlopNets + sim.eLeak
    io = IOBuffer()
    println(io, "periods_charged: ", m)
    println(io, "per_ps: ", num(r.per))
    println(io, "mean_energy_fJ:")
    for (k, v) in (("inputs", sim.eInputs), ("gates", sim.eGates), ("flops", sim.eFlops),
                   ("flop_nets", sim.eFlopNets), ("leakage", sim.eLeak), ("total", tot))
        println(io, "  ", k, ": ", num(v / m))
    end
    println(io, "mean_power_uW: ", num(tot / m / r.per * 1e3))
    println(io, "outside: ", sim.outside)
    println(io, "counts:")
    println(io, "  transitions: ", sim.nTrans)
    println(io, "  grouped: ", sim.nGrouped)
    println(io, "  fallback: ", sim.nFallback)
    println(io, "  glitches: ", sim.nGlitch)
    println(io, "  onehot_held: ", sim.nHeld)
    println(io, "  onehot_merged: ", sim.nMerged)
    for (which, recs) in (("worst_setup", sim.setup), ("worst_hold", sim.hold))
        li = 0
        best = nothing
        for (i, rec) in enumerate(recs)
            if rec !== nothing && (best === nothing || rec[1] < best[1])
                best = rec; li = i
            end
        end
        if best === nothing
            println(io, which, ": null")
        else
            println(io, which, ":")
            println(io, "  flop: \"", r.leaves[li].name, "\"")
            println(io, "  slack_ps: ", num(best[1]))
            println(io, "  period: ", best[2])
            println(io, "  pin: \"", r.flops[r.leaves[li].tidx+1].dataNames[best[3]+1], "\"")
        end
    end
    jmax = 0
    tmax = -Inf
    for j in 1:length(r.outputs)
        if sim.late[j][2] >= 0 && sim.late[j][1] > tmax
            tmax = sim.late[j][1]; jmax = j
        end
    end
    if jmax == 0
        println(io, "latest_output: null")
    else
        println(io, "latest_output:")
        println(io, "  net: \"", r.netNames[r.outputs[jmax]+1], "\"")
        println(io, "  ps: ", num(tmax))
        println(io, "  period: ", sim.late[jmax][2])
    end
    write(path, String(take!(io)))
end

end # module