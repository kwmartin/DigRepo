# ---- FastCacheTypes.jl: the result cache's types (before FastSim.jl, whose Ctx holds them);
# the cache itself and its description: FastCache.jl ----

const NSLOT = 4
const PERIOD = Ref(0)               # incremented by step_period! (the "period" variant's stamp)
const CCALLS = Ref(0)
const CHITS = Ref(0)

mutable struct CSite
    n::Int                          # filled slots
    tick::Int
    use::Vector{Int}                # last-use tick per slot
    zin::Vector{Bool}
    stamp::Vector{Int}
    inp::Vector{UInt64}             # slot s: words (s-1)*ni+1 .. s*ni
    st::Vector{UInt64}              # (s-1)*ns+1 ..
    nst::Vector{UInt64}
    nv::Vector{UInt64}              # (s-1)*nw+1 ..
end
CSite(k::Int, ni::Int, ns::Int, nw::Int) = CSite(0, 0, zeros(Int, k), fill(false, k), zeros(Int, k),
    zeros(UInt64, k * ni), zeros(UInt64, k * ns), zeros(UInt64, k * ns), zeros(UInt64, k * nw))

const HCAP = 1 << 12                 # entries per Compiled before the table is emptied

"""The hash table of a Compiled: hash -> entry; entries in one CSite used as a flat store."""
mutable struct HTab
    idx::Dict{UInt64,Int}
    store::CSite
end
HTab(comp) = HTab(Dict{UInt64,Int}(), CSite(16, comp.clim_n, comp.st_total, comp.nword))   # grows to HCAP

"""Double the capacity of a CSite used as a hash store (entries keep their slot numbers)."""
function grow!(st::CSite, ni::Int, ns::Int, nw::Int)
    k = 2 * length(st.use)
    resize!(st.use, k); resize!(st.zin, k); resize!(st.stamp, k)
    resize!(st.inp, k * ni); resize!(st.st, k * ns); resize!(st.nst, k * ns); resize!(st.nv, k * nw)
    return nothing
end

