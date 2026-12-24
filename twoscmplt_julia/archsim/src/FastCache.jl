# ---- FastCache.jl: the sub-cell result cache (idea 2.5 of SimLib docs/Fast_Simulation.md) ----
#
# A sub-cell's step is a pure function of (its input limbs, the Moore flag, its incoming state
# region cur[off+1 .. off+st_total]): step_core! seeds the destination region from `cur`, resets
# every per-step buffer of the Ctx, and its result is the destination region plus the sub-cell's
# netval (the parent reads its outputs from there). So a repeated call with the same key can copy
# the stored result instead of evaluating the sub-cell and everything below it. Swift (ArchStruct
# cache) and Rust (TwosCmplt_Lib sim.rs) do this with 4 LRU slots per call site.
#
# ARCHJL_CACHE selects the variant (read when a context is made):
#   lru4   4 slots per call site (the absolute state offset `off` identifies the
#          site), inputs and state compared word by word, least recently used slot replaced
#   period 1 slot per call site, key = inputs only, valid within the current period (the
#          incoming state is constant during one period)
#   hash   (default) one table per Compiled shared by all its call sites and periods: a 64-bit hash of
#          inputs + state finds the entry, verified word by word
#   both   lru4 first, then the hash table (both updated on a miss)
#   0      off (every call evaluated)
# ARCHJL_STATS=1 prints calls and hits at the end of a request.

# types and counters: FastCacheTypes.jl (Ctx holds them)

function cache_mode()::Int
    m = get(ENV, "ARCHJL_CACHE", "hash")
    m == "lru4" && return 1
    m == "period" && return 2
    m == "hash" && return 3
    m == "both" && return 4
    m == "0" && return 0
    error("ARCHJL_CACHE=$m: expected lru4, period, hash or 0")
end

@inline function _eqw(a::Vector{UInt64}, ab::Int, b::Vector{UInt64}, bb::Int, n::Int)::Bool
    @inbounds for t in 1:n
        a[ab + t] == b[bb + t] || return false
    end
    return true
end

@inline function _cpw!(d::Vector{UInt64}, db::Int, s::Vector{UInt64}, sb::Int, n::Int)
    @inbounds for t in 1:n
        d[db + t] = s[sb + t]
    end
    return nothing
end

"""Find a stored result in the slots of one site; on a hit copy it out and return true."""
function site_hit!(cx::Ctx, site::CSite, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64},
                   src::Vector{UInt64}, sbase::Int, zin::Bool, mode::Int)::Bool
    comp = cx.comp
    ni = comp.clim_n; ns = comp.st_total; nw = comp.nword
    @inbounds for s in 1:site.n
        site.zin[s] == zin || continue
        if mode == 2
            site.stamp[s] == PERIOD[] || continue
        else
            _eqw(site.st, (s - 1) * ns, cur, off, ns) || continue
        end
        zin || _eqw(site.inp, (s - 1) * ni, src, sbase, ni) || continue
        _cpw!(nxt, off, site.nst, (s - 1) * ns, ns)
        _cpw!(cx.netval, 0, site.nv, (s - 1) * nw, nw)
        site.tick += 1
        site.use[s] = site.tick
        return true
    end
    return false
end

function site_put!(cx::Ctx, site::CSite, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64},
                   src::Vector{UInt64}, sbase::Int, zin::Bool)
    comp = cx.comp
    ni = comp.clim_n; ns = comp.st_total; nw = comp.nword
    k = length(site.use)
    if site.n < k
        site.n += 1
        s = site.n
    else
        s = argmin(site.use)
    end
    site.zin[s] = zin
    site.stamp[s] = PERIOD[]
    zin || _cpw!(site.inp, (s - 1) * ni, src, sbase, ni)
    _cpw!(site.st, (s - 1) * ns, cur, off, ns)
    _cpw!(site.nst, (s - 1) * ns, nxt, off, ns)
    _cpw!(site.nv, (s - 1) * nw, cx.netval, 0, nw)
    site.tick += 1
    site.use[s] = site.tick
    return nothing
end

# ---- variant "hash": one table per Compiled ----

function key_hash(cx::Ctx, cur::Vector{UInt64}, off::Int, src::Vector{UInt64}, sbase::Int, zin::Bool)::UInt64
    comp = cx.comp
    h = zin ? 0x9e3779b97f4a7c15 : 0xcbf29ce484222325
    @inbounds for t in 1:comp.st_total
        h = (h ⊻ cur[off + t]) * 0x100000001b3
        h ⊻= h >>> 29
    end
    if !zin
        @inbounds for t in 1:comp.clim_n
            h = (h ⊻ src[sbase + t]) * 0x100000001b3
            h ⊻= h >>> 29
        end
    end
    return h
end

function hash_hit!(cx::Ctx, ht::HTab, h::UInt64, cur, off, nxt, src, sbase, zin)::Bool
    s = get(ht.idx, h, 0)
    s == 0 && return false
    comp = cx.comp
    ni = comp.clim_n; ns = comp.st_total; nw = comp.nword
    st = ht.store
    @inbounds begin
        st.zin[s] == zin || return false
        _eqw(st.st, (s - 1) * ns, cur, off, ns) || return false
        zin || _eqw(st.inp, (s - 1) * ni, src, sbase, ni) || return false
    end
    _cpw!(nxt, off, st.nst, (s - 1) * ns, ns)
    _cpw!(cx.netval, 0, st.nv, (s - 1) * nw, nw)
    return true
end

function hash_put!(cx::Ctx, ht::HTab, h::UInt64, cur, off, nxt, src, sbase, zin)
    comp = cx.comp
    ni = comp.clim_n; ns = comp.st_total; nw = comp.nword
    st = ht.store
    s = get(ht.idx, h, 0)
    if s == 0
        if st.n >= length(st.use)
            if length(st.use) < HCAP
                grow!(st, ni, ns, nw)
            else
                empty!(ht.idx)
                st.n = 0
            end
        end
        st.n += 1
        s = st.n
        ht.idx[h] = s
    end
    st.zin[s] = zin
    zin || _cpw!(st.inp, (s - 1) * ni, src, sbase, ni)
    _cpw!(st.st, (s - 1) * ns, cur, off, ns)
    _cpw!(st.nst, (s - 1) * ns, nxt, off, ns)
    _cpw!(st.nv, (s - 1) * nw, cx.netval, 0, nw)
    return nothing
end

# ---- the entry point every sub-cell call goes through ----

"""One step of a sub-cell (or the root), through the result cache when the context has one.
The root (depth 0) is never cached: its inputs change every period."""
function step_into!(cx::Ctx, cur::Vector{UInt64}, off::Int, nxt::Vector{UInt64},
                    src::Vector{UInt64}, sbase::Int, zero_inputs::Bool, depth::Int)
    mode = cx.cmode
    if depth == 0 || mode == 0
        return step_core!(cx, cur, off, nxt, src, sbase, zero_inputs, depth)
    end
    CCALLS[] += 1
    if mode == 3
        ht = cx.htab::HTab
        h = key_hash(cx, cur, off, src, sbase, zero_inputs)
        if hash_hit!(cx, ht, h, cur, off, nxt, src, sbase, zero_inputs)
            CHITS[] += 1
            return nothing
        end
        step_core!(cx, cur, off, nxt, src, sbase, zero_inputs, depth)
        hash_put!(cx, ht, h, cur, off, nxt, src, sbase, zero_inputs)
        return nothing
    end
    site = get(cx.sites, off, nothing)
    if site === nothing
        comp = cx.comp
        site = CSite(mode == 2 ? 1 : NSLOT, comp.clim_n, comp.st_total, comp.nword)
        cx.sites[off] = site
    elseif site_hit!(cx, site, cur, off, nxt, src, sbase, zero_inputs, mode)
        CHITS[] += 1
        return nothing
    end
    if mode == 4
        ht = cx.htab::HTab
        h = key_hash(cx, cur, off, src, sbase, zero_inputs)
        if hash_hit!(cx, ht, h, cur, off, nxt, src, sbase, zero_inputs)
            CHITS[] += 1
        else
            step_core!(cx, cur, off, nxt, src, sbase, zero_inputs, depth)
            hash_put!(cx, ht, h, cur, off, nxt, src, sbase, zero_inputs)
        end
        site_put!(cx, site, cur, off, nxt, src, sbase, zero_inputs)
        return nothing
    end
    step_core!(cx, cur, off, nxt, src, sbase, zero_inputs, depth)
    site_put!(cx, site, cur, off, nxt, src, sbase, zero_inputs)
    return nothing
end
