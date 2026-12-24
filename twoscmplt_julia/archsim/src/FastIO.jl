# ---- FastIO.jl (handoff plan section 5, file 5): the request handler for the fast path ----
#
# Same JSON-in / hex-out contract as the proven port's runRequest (ArchSimRun.swift's format,
# consumed by CarrySave's lib/julia_struct.py and lib/swift_struct.py):
#   request : {"yml": path, "use_models": bool, "mode": "cycles"|"steps",
#              "inputs": [{"NET": "hex", ...}, ...] (one dict per period, hex of any width,
#                                              already masked to the net's width by the caller),
#              "save": ["NET", ...] or null (null: every net, sorted)}
#   response: line 1 the net names, then one line per period: the hex value of each net.
# Differences from the slow handler, all internal: inputs are parsed straight into UInt64 limbs
# (no BigInt anywhere), net values come from the flat netval, and the compile is cached.

"""Parse a hex string into little-endian 64-bit limbs at `off` in `limbs`. Mirrors the slow
handler's acceptance: no leading '-', any number of hex digits, any width."""
function hexlimbs!(limbs::Vector{UInt64}, off::Int, h::String)
    isempty(h) && return nothing
    h[1] == '-' && error("negative hex input value")
    n = lastindex(h)
    i = n
    li = off
    while i > 0
        acc = zero(UInt64)
        sh = 0
        while i > 0 && sh < 64
            c = h[i]
            d = ('0' <= c <= '9') ? UInt64(c) - 0x30 :
                ('a' <= c <= 'f') ? UInt64(c) - 0x61 + 10 :
                ('A' <= c <= 'F') ? UInt64(c) - 0x41 + 10 :
                error("invalid hex digit '$c' in input value")
            acc |= UInt64(d) << sh
            sh += 4
            i = prevind(h, i)          # hex inputs are ASCII (format(x, 'x')); prevind is
        end                            # boundary-safe: firstindex - 1 == 0 ends the loop
        limbs[li + 1] = acc
        li += 1
    end
    return nothing
end

"""Mask the limbs of one input value to its width (the caller already masks; this is the guard)."""
function mask_limbs!(limbs::Vector{UInt64}, off::Int, nw::Int, width::Int)
    full = width >> 6
    rem = width & 63
    @inbounds for l in 0:nw-1
        if l > full || (l == full && rem == 0)
            limbs[off + l + 1] = zero(UInt64)
        elseif l == full && rem != 0
            limbs[off + l + 1] &= msk(rem)
        end
    end
    return nothing
end

"""Write the value of one net slice (words `off+1 .. off+nw` of `nv`) as canonical lowercase
hex: no leading zeros, "0" when zero - the same string the slow handler's `string(BigInt,
base=16)` produces."""
function wrhex(io::IOBuffer, nv::Vector{UInt64}, off::Int, nw::Int)
    w = nw
    @inbounds while w > 1 && nv[off + w] == zero(UInt64)
        w -= 1
    end
    top = nv[off + w]
    if top == zero(UInt64)
        write(io, '0')
        return nothing
    end
    started = false
    @inbounds for wi in (w - 1):-1:0
        word = nv[off + wi + 1]
        for sh in 60:-4:0
            d = Int((word >>> sh) & 0xf) + 1
            if !started
                d > 1 || continue
                started = true
            end
            write(io, HEXDIG[d])
        end
    end
    return nothing
end

const HEXDIG = "0123456789abcdef"

"""The fast request handler: compile (cached), simulate period by period, write the hex lines.
Throws on anything the slow handler would also reject; runRequest decides about fallback."""
function runRequestFast(reqfile::String, outfile::String)
    req = JSON.parse(String(read(reqfile)))
    yml = req["yml"]::String
    s = Struct(yml; use_models = get(req, "use_models", true)::Bool)
    mode = get(req, "mode", "cycles")::String
    seq = get(req, "inputs", [])
    save = get(req, "save", nothing)

    comp = compile_fast(s)
    cxr = fast_context(comp)
    nid = Dict(comp.net_name[j] => j for j in 1:comp.nnet)

    nets = save === nothing ? sort(collect(keys(s.width))) : [String(n) for n in save]
    for n in nets
        haskey(nid, n) || error("$(s.name) has no net $n")
    end
    net_ids = [nid[n] for n in nets]

    steps = mode == "steps"
    buf = IOBuffer()
    println(buf, join(nets, " "))
    top_in = cxr.top_in
    for inp_dict in seq
        fill!(top_in, zero(UInt64))
        for (k, v) in inp_dict
            ks = String(k)
            haskey(nid, ks) || error("$(s.name) has no net $ks")
            ks in s.inputs || error("$(s.name): $ks is not an input")
            ci = findfirst(==(ks), s.inputs)          # small list; period count is the hot loop
            o = comp.clin_lim[ci]
            nw = comp.net_nw[comp.inputs[ci]]
            hexlimbs!(top_in, o, String(v))
            mask_limbs!(top_in, o, nw, comp.net_w[comp.inputs[ci]])
        end
        step_period!(cxr; steps_mode = steps)
        for j in 1:length(net_ids)
            j > 1 && write(buf, ' ')
            id = net_ids[j]
            wrhex(buf, cxr.netval, comp.net_off[id], comp.net_nw[id])
        end
        write(buf, '\n')
    end
    write(outfile, take!(buf))
    return nothing
end