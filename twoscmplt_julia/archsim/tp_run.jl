# tp_run.jl - the Julia timing/power driver: the ArchTime interface, REQUEST.json RESULT.json
# (CarrySave lib/tp_swift.py's export is the request; docs/procedures/timing_power.md S3.1).
# Plan: ~/.claude/plans/julia-tp-sim.md. A missing request file errors with the Python export
# command that produces it - Julia never calls Python.
#
#   [--summary SUM.yaml]   the compact YAML summary (plan step 4)
#   [--netlist PATH]      check F3 in-process against Julia's ArchStruct (plan step 5): the
#                         request's f3 nets per period (clock nets are already excluded from
#                         the export's f3 list, doc S2 rule 6); the power-up period's names
#                         print apart. Exits 1 on any difference.
#   [--changes C.json]    every net's power-up value and each net change (period, half, net, ps),
#                         the format of CarrySave tools/tp_run.py --net-changes (arch_run.py waveforms)
#
# usage (from the repo root):
#   env -u JULIA_BINDIR JULIA_DEPOT_PATH=/home/martin/.julia julia --startup-file=no \
#     --project=archsim archsim/tp_run.jl <in.json> <out.json> [--summary S.yaml] [--netlist P.yml]
using ArchStruct
const TpJulia = ArchStruct.TpJulia   # in the package (src/ArchStruct.jl), precompiled

"""F3 in-process (plan step 5): Julia's ArchStruct as the functional reference for the
request's f3 nets; returns the difference count (power-up period counted apart)."""
function f3_check(sim::TpJulia.TpSim, req::TpJulia.Req, netlist::String)
    s = ArchStruct.Struct(netlist)
    buses = String[]
    seen = Set{String}()
    for x in req.inputs
        nm = req.netNames[x[1]+1]
        b = nm[1:findlast('[', nm)-1]
        if !(b in seen)
            push!(buses, b); push!(seen, b)
        end
    end
    # the ArchStruct result dicts are keyed by the bus-level names (as Python's s.width /
    # tp_run.py's ref[name]); the f3 entries' names are exactly those
    saves = [x.name for x in req.f3]
    seq = [Dict(b => reduce((v, w) -> (v << 64) | w, reverse(p.b[j]); init=BigInt(0)) for (j, b) in enumerate(buses)) for p in req.periods]
    ref = ArchStruct.run_cycles(s, seq; save=saves)
    ndiff = 0
    pu = String[]
    for (k, row) in enumerate(ref)
        for (xi, x) in enumerate(req.f3)
            vtp = parse(BigInt, sim.f3[k][xi]; base=16)   # TpSim's settled bits, hex-packed
            vref = BigInt(row[x.name])                    # ArchStruct's value for the bus
            if vtp != vref
                if k == 1
                    push!(pu, x.name)
                else
                    ndiff += 1
                end
            end
        end
    end
    println("F3 (ArchStruct in-process): ", ndiff, " differences",
            isempty(pu) ? "" : "; power-up period: " * join(pu, ", "))
    return ndiff
end

function parse_args()
    length(ARGS) >= 2 || error("usage: tp_run.jl REQUEST.json RESULT.json " *
                               "[--summary SUM.yaml] [--netlist PATH] [--changes CHANGES.json]")
    summary_path = nothing
    netlist = nothing
    changes = nothing
    i = 3
    while i <= length(ARGS)
        if ARGS[i] == "--summary"
            i <= length(ARGS) - 1 || error("--summary needs a path")
            summary_path = ARGS[i+1]; i += 2
        elseif ARGS[i] == "--changes"
            i <= length(ARGS) - 1 || error("--changes needs a path")
            changes = ARGS[i+1]; i += 2
        elseif ARGS[i] == "--netlist"
            i <= length(ARGS) - 1 || error("--netlist needs a path")
            netlist = ARGS[i+1]; i += 2
        else
            error("unknown option ", ARGS[i])
        end
    end
    return ARGS[1], ARGS[2], summary_path, netlist, changes
end

(inp, outp, summary_path, netlist, changes) = parse_args()
t0 = time()
req = TpJulia.load_req(ARGS[1])
sim = TpJulia.TpSim(req)
t1 = time()
ch = changes === nothing ? nothing : TpJulia.Changes()
TpJulia.run!(sim, ch)
secs = time() - t1          # the run loop only, as ArchTime's "seconds" times it (load+compile
                            # happen before, main.swift lines 524-528)
TpJulia.write_result(outp, sim, secs)
changes === nothing || TpJulia.write_changes(changes, sim, ch)
if summary_path !== nothing
    TpJulia.write_summary(summary_path, sim)
end
println("TpJulia: ", length(req.periods), " periods, outside ", sim.outside, ", run ",
        round(secs; digits=3), " s, load+compile ", round(t1 - t0; digits=3), " s")
if netlist !== nothing
    nd = f3_check(sim, req, netlist)
    nd == 0 || error("F3: $(nd) differences")
end