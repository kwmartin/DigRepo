# test_tp_load.jl - step 2 gate of plans/julia-tp-sim.md: load the three fixtures'
# archtime_in.json, check the loaded counts against the step-1 appendix and structural
# validity. Run from the repo root:
#   env -u JULIA_BINDIR JULIA_DEPOT_PATH=/home/martin/.julia julia --startup-file=no \
#     --project=archsim archsim/test/test_tp_load.jl
include(joinpath(@__DIR__, "..", "src", "TpJulia.jl"))
using .TpJulia

const BASE = "/home/Dropbox/programming/Python/CarrySave/out/tp"

# (nNets, gates, flops, leaves, periods, sta windows, f3 nets) - measured from the fixtures
# 2026-12-10 (plan appendix, "Fixture counts")
const EXPECTED = Dict(
    "csa16_a3"   => (84, 3, 0, 33, 1128, 4, 5),
    "filter_3e"  => (1316, 14, 1, 1068, 515, 4, 39),
    "ldi_rsntr4" => (9158, 23, 6, 8666, 320, 4, 57),
)

function check_cell(c::String)
    req = load_req(joinpath(BASE, c, "archtime_in.json"))
    n = req.nNets
    # counts vs the step-1 appendix
    @assert (n, length(req.gates), length(req.flops), length(req.leaves),
             length(req.periods), length(req.sta), length(req.f3)) == EXPECTED[c] "$(c): counts"
    # structural validity
    # net ids and type indices are 0-based, as exported (Julia indexing uses id + 1)
    @assert length(req.netNames) == n && length(req.load) == n
    @assert all(0 <= o <= n - 1 for o in req.outputs)
    @assert all(0 <= nid <= n - 1 for (nid, v) in req.consts)
    for inp in req.inputs
        @assert 0 <= inp[1] <= n - 1 && 0 <= inp[2] < req.nBuses && 0 <= inp[3]
    end
    for p in req.periods
        @assert length(p.a) == req.nBuses && length(p.b) == req.nBuses && length(p.t) == req.nBuses
        @assert -1 <= p.sa < length(req.sta) && -1 <= p.sb < length(req.sta)
    end
    for r in req.sta
        @assert length(r.early) == n && length(r.late) == n
    end
    for l in req.leaves
        @assert l.tidx >= 0
        @assert all(0 <= i <= n - 1 for i in l.ins) && all(0 <= i <= n - 1 for i in l.outs)
        if l.flop
            @assert l.tidx < length(req.flops)
            @assert length(l.tcq) == length(l.outs) && isempty(l.cl)
        else
            @assert l.tidx < length(req.gates)
            g = req.gates[l.tidx + 1]   # 0-based id -> 1-based Julia index
            @assert length(l.cl) == g.nout == length(l.outs)
            @assert isempty(l.tcq)
            @assert length(g.truth) == 2^g.nin && length(g.leak) == 2^g.nin
            @assert all(0 <= i <= g.nin - 1 for i in vcat(g.oneHot, g.rank))
            for t in g.trans
                @assert all(0 <= i < g.nout for i in t.sw)
                @assert length(t.dlyOut) == g.nout
                # measured over all 5146 fixture transitions: c always per load axis; dly empty
                # iff sw empty (no switching -> no delay), else per load axis
                @assert length(t.c) == length(g.loads)
                @assert isempty(t.dly) == isempty(t.sw)
                @assert isempty(t.sw) || length(t.dly) == length(g.loads)
            end
        end
    end
    for f in req.flops
        @assert length(f.data) == length(f.dataNames) && length(f.setup) == length(f.data)
        @assert all(length(s) == 2 for s in f.setup)
        # -1 = the pin is absent on this flop type (tp_swift.py _flop_type's ix sentinel)
        @assert all(i -> -1 <= i, (f.pD, f.pT, f.pL, f.ck, f.clr, f.alEn, f.alVal, f.initPin))
    end
    for fn in req.f3
        @assert all(0 <= i <= n - 1 for i in fn.nets)
    end
    println(rpad(c, 12), ": nets ", n, " gates ", length(req.gates), " flops ", length(req.flops),
            " leaves ", length(req.leaves), " periods ", length(req.periods), " sta ", length(req.sta),
            " f3 ", length(req.f3), " inputs ", length(req.inputs), " consts ", length(req.consts),
            " outputs ", length(req.outputs), " -> OK")
end

for c in keys(EXPECTED)
    check_cell(c)
end
println("TP LOAD CHECK PASS: 3 cells")