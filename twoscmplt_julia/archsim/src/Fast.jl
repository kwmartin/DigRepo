# ---- Fast.jl: the type-stable fast simulator (included into the ArchStruct module) ----
#
# Handoff plan ~/.claude/plans/julia-archsim-fast-sim.md section 5: small files, each verified
# before the next; the proven port above (ArchStruct.jl, BigInt/Dict) stays untouched as the
# A/B peer and the fallback. Representation (plan sections 2 and 4, validated by
# archsim/test/test_table_adaptor.jl):
#   * every net value lives in one flat `netval::Vector{UInt64}`; net n occupies the words
#     [off[n]+1 .. off[n]+nwords(n)], nwords(n) = cld(width[n], 64); bit b of net n is
#     netval[off[n] + (b>>6) + 1], bit position b&63. The <=31-bit scalar nets take one word;
#     the 384-bit 2-D tables take six. Field k of a 16x24 table is bits 24k..24k+23, so a
#     field read is just bit gathering - the 16-coefficient layout lives in the bit numbering.
#   * model pins are at most 64 bits (checked loudly at compile time; measured maximum over
#     every netlist: 32), so a model sees plain UInt64. Registers are <= 64 bits too.
#   * no BigInt, no Dict and no per-period allocation in the hot path.
#   * the control flow mirrors step/evaluate!/settle! above exactly; only the representation
#     changes. The CarrySave lib/julia_struct.py check (every net of every period vs Python,
#     0 differences on 40 netlists) is the safety net.
#
# File order matters: types first, then the models they call, then the compiler that resolves
# roles to slots, then the runtime, then the request handler.

include("FastTypes.jl")
include("FastModels.jl")
include("FastCompile.jl")
include("FastCacheTypes.jl")
include("FastSim.jl")
include("FastCache.jl")        # the sub-cell result cache: step_into! wraps step_core!
include("FastGenSupport.jl")   # Ctx must exist first (_resolve_gen! signature)
include("FastGen.jl")                # generated evaluators register here (stub until B1)
include("FastIO.jl")