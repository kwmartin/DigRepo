"""
    ArchStruct

Julia port of CarrySave's `Struct` (lib/arch_netlist.py) — the bit-accurate cycle-by-cycle
simulator of the structural SimLib YAML netlists; the Julia peer of the Swift port (ArchSim).
Ported by hand from lib/arch_netlist.py, expression for expression (docs/procedures/
swift_sim.md section 5); verified by CarrySave lib/julia_struct.py check (every net of every
period, 0 differences required).

Net values are `BigInt` bit patterns — Python's ints are arbitrary precision and the netlists
carry 384-bit 2-D buses (e.g. D[15:0][23:0]), so Int64 does not suffice. The simulation works
on plain bit patterns, exactly as Python's Struct does.
"""
module ArchStruct

using YAML
using JSON

export Struct, runRequest, modelNames

"""The cell library: the environment variable TWOSCMLTPLIB_STD28, else std28_lib beside this package (a DigRepo copy),
else the designer's. The Swift and Rust ports use the same rule. A function: a constant would keep the value of the
moment this module was compiled."""
function std28()
    e = get(ENV, "TWOSCMLTPLIB_STD28", "")
    isempty(e) || return e
    beside = joinpath(dirname(dirname(dirname(@__DIR__))), "std28_lib")
    return isdir(beside) ? beside : "/home/martin/.xschem/verilogParse/lib/std28_lib"
end
const SUPPLY = "VDD,VSS"

"""A Python bit reference: ("1", v) is a constant bit (net == "1", bit = its value); otherwise
(net, bit_index), the bit's position within the net."""
struct BitRef
    net::String
    bit::Int
end

"""A state key: Python's (name, i) register key, and its ('cprev', key) / ('dprev', key) entries."""
struct StKey
    kind::Symbol        # :reg, :cprev, :dprev
    name::String
    i::Int
end

const ARITH = r"(\d+)\+(\d+)"   # 3+16 -> 19, after ${i} is filled in
const PINRE = r"([A-Za-z_]\w*?)((?:\[\d+(?::\d+)?\](?:_?\[\d+(?::\d+)?\])*)?)$"
const TOKRE = r"\s*(\d+'b[01]+|\d+|[A-Za-z_]\w*|[{}\[\],:])"

function tokens(s::String)
    out = String[]
    t = strip(s)
    while !isempty(t)
        m = match(TOKRE, t)
        m === nothing && error("bad expression \"$s\"")
        push!(out, m.captures[1])
        t = strip(t[lastindex(m.match) + 1:end])
    end
    return out
end

# ---- .sym pin parsing (parse_sym, pinkey) ----

function parse_sym(path::String)
    pins = NamedTuple{(:name, :dir, :num, :x, :y), Tuple{String, String, Int, Float64, Float64}}[]
    for ln in eachline(path)
        m = match(r"B 5 (\S+) (\S+) (\S+) (\S+) \{(.*)\}", ln)
        m === nothing && continue
        pr = Dict(m2.captures[1] => m2.captures[2] for m2 in eachmatch(r"(\w+)=(\S+)", m.captures[5]))
        push!(pins, (name = pr["name"], dir = pr["dir"],
                     num = parse(Int, get(pr, "sim_pinnumber", "0")),
                     x = (parse(Float64, m.captures[1]) + parse(Float64, m.captures[3])) / 2,
                     y = (parse(Float64, m.captures[2]) + parse(Float64, m.captures[4])) / 2))
    end
    return sort(pins; by = p -> p.num)
end

"""'A[19:0]' -> ("A", 20); 'D[15][23:0]' -> ("D[15]", 24); 'D[15:0][23:0]' -> ("D", 384); 'CI' -> ("CI", 1)."""
function pinkey(name::String)
    if name == SUPPLY
        return SUPPLY, 0
    end
    if occursin(',', name)
        return name, count(==(','), name) + 1
    end
    m = match(PINRE, name)
    m === nothing && error("bad pin name $name")
    base = m.captures[1]
    raw = [(c.captures[1], c.captures[2]) for c in eachmatch(r"\[(\d+)(?::(\d+))?\]", m.captures[2])]
    if isempty(raw)
        return base, 1
    elseif length(raw) == 1
        hi = parse(Int, raw[1][1])
        lo = raw[1][2] === nothing ? hi : parse(Int, raw[1][2])
        return base, hi - lo + 1
    else
        a_s, b_s = raw[1]
        hi_s, lo_s = raw[2]
        a = parse(Int, a_s)
        hi = parse(Int, hi_s)
        lo = lo_s === nothing ? hi : parse(Int, lo_s)
        if b_s === nothing            # D[15][23:0]: one element, its own pin
            return "$base[$a]", hi - lo + 1
        end
        return base, (a - parse(Int, b_s) + 1) * (hi - lo + 1)
    end
end

# ---- the Struct ----

struct Inst
    b::Dict{String,Any}
    n::Int
    lo::Int
    con::Dict{String,Vector{Vector{BitRef}}}
    pins::Dict{String,Tuple{Int,String}}
end

mutable struct Struct
    name::String
    path::String
    y::Dict{String,Any}
    use_models::Bool
    width::Dict{String,Int}
    dims::Dict{String,Tuple{Int,Int}}
    inputs::Vector{String}
    outputs::Vector{String}
    cells::Dict{String,Dict{String,Tuple{Int,String}}}
    insts::Vector{Inst}
    mainclk::Set{String}
    midclk::Set{String}
    late::Vector{Tuple{String,String,Vector{BitRef}}}
    bufin::Dict{BitRef,Vector{BitRef}}
    driver::Dict{BitRef,Union{Nothing,Tuple{String,Int,String,Int},Tuple{Symbol,String}}}
    state::Set{BitRef}
end

const CACHE = Dict{Tuple{String,Bool},Struct}()

function subcell(s::Struct, c::String)
    f = normpath(abspath(joinpath(dirname(s.path), s.y["cells"][c]["file"])))
    key = (f, s.use_models)
    haskey(CACHE, key) || (CACHE[key] = Struct(f; use_models = s.use_models))
    return CACHE[key]
end

function cellPins(s::Struct, c::String, d::Dict)
    if haskey(d, "sym") && isfile(joinpath(std28(), d["sym"]))
        pins = Dict{String,Tuple{Int,String}}()
        for p in parse_sym(joinpath(std28(), d["sym"]))
            k, wd = pinkey(p.name)
            k != SUPPLY && (pins[k] = (wd, p.dir))
        end
        return pins
    elseif haskey(d, "file")
        sub = subcell(s, c)
        return merge(Dict(i => (sub.width[i], "in") for i in sub.inputs),
                     Dict(o => (sub.width[o], "out") for o in sub.outputs))
    end
    error("$c: needs an existing sym or a file")
end

function declare!(s::Struct)
    for b in s.y["instances"]
        for (pin, e) in b["pins"]
            s.cells[b["cell"]][pin][2] != "out" && continue
            m0 = match(r"^\s*\{?\s*(\w+)", e)
            m0 === nothing && error("$(b["name"]).$pin: cannot read the output expression")
            haskey(s.dims, m0.captures[1]) && continue    # a declared 2-D output, e.g. D[5][23:0]
            m2 = match(r"^\s*(\w+)\[(\d+):(\d+)\]\[(\d+):(\d+)\]\s*$", e)   # an internal 2-D net
            if m2 !== nothing
                m2.captures[1] in s.inputs && error("$(b["name"]).$pin drives the input $(m2.captures[1])")
                s.dims[m2.captures[1]] = (parse(Int, m2.captures[2]) + 1, parse(Int, m2.captures[4]) + 1)
                s.width[m2.captures[1]] = s.dims[m2.captures[1]][1] * s.dims[m2.captures[1]][2]
                continue
            end
            trimmed = replace(e, r"^[{}\s]+|[{}\s]+$" => "")
            parts = split(trimmed, r"\s*,\s*")
            for part in parts
                m = match(r"^([A-Za-z_]\w*)(?:\[(\d+)(?::(\d+))?\])?$", strip(part))
                m === nothing && error("$(b["name"]).$pin: output $e must be nets or slices")
                # a plain name alone takes the pin's width; inside a concatenation it is one bit
                wd = m.captures[2] === nothing ?
                     (length(parts) == 1 ? s.cells[b["cell"]][pin][1] : 1) :
                     parse(Int, m.captures[2]) + 1
                m.captures[1] in s.inputs && error("$(b["name"]).$pin drives the input $(m.captures[1])")
                s.width[m.captures[1]] = max(get(s.width, m.captures[1], 0), wd)
            end
        end
    end
    s.driver = Dict(BitRef(i, k) => nothing for i in s.inputs for k in 0:s.width[i]-1)
    # state cells (registers, the update-pulse JK): their outputs exist before they are evaluated,
    # so a feedback path (JK K = its own QP) is allowed; evaluated in list order like the rest
    s.state = Set{BitRef}()
    for b in s.y["instances"]
        if get(s.y["cells"][b["cell"]], "state", false)
            for (pin, e) in b["pins"]
                if s.cells[b["cell"]][pin][2] == "out"
                    for r in bits(s, e)
                        s.driver[r] = (:state, b["name"])
                        push!(s.state, r)
                    end
                end
            end
        end
    end
end

setTmplt(e::String, i::Int) = replace(e, r"\$\{i\}" => string(i))

function arith_sub(e::String)
    # Julia 1.13: replace's do-block form is broken (MethodError); the pair form passes the
    # matched substring, and the match is \d+\+\d+, so split it on '+'
    replace(e, ARITH => s -> begin
        a, b = split(String(s), "+")
        string(parse(Int, a) + parse(Int, b))
    end)
end

function connect(s::Struct, b::Dict)
    m = match(r"^(\w+)\[(\d+):(\d+)\]$", b["name"])
    lo, n = m === nothing ? (0, 1) :
             (parse(Int, m.captures[3]), parse(Int, m.captures[2]) - parse(Int, m.captures[3]) + 1)
    pins = s.cells[b["cell"]]
    Set(keys(b["pins"])) == Set(keys(pins)) ||
        error("$(b["name"]): pins $(sort(collect(keys(b["pins"])))) != cell $(b["cell"]) pins $(sort(collect(keys(pins))))")
    celldef = s.y["cells"][b["cell"]]
    is_state = get(celldef, "state", false)
    con = Dict{String,Vector{Vector{BitRef}}}()
    for (pin, e) in b["pins"]
        wd, d = pins[pin]
        if occursin(r"\$\{i\}", e)         # per-instance template: ${i} = instance index
            chunks = [bits(s, arith_sub(setTmplt(e, lo + i))) for i in 0:n-1]
            refs = vcat(chunks...)
            all(length(ch) == wd for ch in chunks) ||
                error("$(b["name"]).$pin: template gives $(length(chunks[1])) bits for a $(wd)-bit pin x $(n)")
        else
            refs = bits(s, e)
            (length(refs) == wd || length(refs) == n * wd) ||
                error("$(b["name"]).$pin: $(length(refs)) bits for a $(wd)-bit pin x $(n)")
            chunks = length(refs) == wd ? fill(refs, n) : [refs[i * wd + 1:(i + 1) * wd] for i in 0:n-1]
        end
        if d == "in" && !is_state
            for r in refs
                r.net != "1" && !haskey(s.driver, r) &&
                    error("$(b["name"]).$pin: $(r.net)[$(r.bit)] used before it is driven")
            end
        elseif d == "in"                    # a register's input may be driven later in the list
            push!(s.late, (b["name"], pin, [r for r in refs if r.net != "1"]))
        end
        con[pin] = chunks
    end
    for (pin, chunks) in con
        pins[pin][2] != "out" && continue
        for (i, ch) in enumerate(chunks)
            for (j, r) in enumerate(ch)
                par = get(celldef, "model", "") == "buf" && get(s.bufin, r, nothing) == con["IN"][i]
                if r in s.state && get(s.driver, r, nothing) == (:state, b["name"])
                    # pass: the state cell's own output bit
                elseif par                  # parallel identical buffers (more drive): allowed
                    continue
                elseif (haskey(s.driver, r) && s.driver[r] !== nothing) || r.net in s.inputs
                    error("$(b["name"]).$pin: $(r.net)[$(r.bit)] driven twice")
                end
                s.driver[r] = (b["name"], i - 1 + lo, pin, j - 1)
                if get(celldef, "model", "") == "buf"
                    s.bufin[r] = con["IN"][i]
                end
            end
        end
    end
    return Inst(b, n, lo, con, pins)
end

# ---- expressions -> list of bit refs (net, i) or constants, LSB first ----

function item(s::Struct, t::Vector{String}, p::Int)
    if all(isdigit, t[p]) && !isempty(t[p]) && p + 1 <= length(t) && t[p+1] == "{"
        n = parse(Int, t[p])
        r, p = concat(s, t, p + 1)
        return repeat(r, n), p
    end
    if t[p] == "{"
        return concat(s, t, p)
    end
    if occursin("'b", t[p])
        n, v = split(t[p], "'b")
        v = lpad(v, parse(Int, n), '0')          # 4'b1 is 0001, as in Python (rjust)
        return [BitRef("1", parse(Int, ch)) for ch in reverse(v)], p + 1
    end
    name = t[p]
    p += 1
    haskey(s.width, name) || error("$(s.name): net $name not driven")
    idx = Tuple{Int,Int}[]
    while p <= length(t) && t[p] == "["
        a = parse(Int, t[p+1]); p += 2
        b = a
        if p <= length(t) && t[p] == ":"
            b = parse(Int, t[p+1]); p += 2
        end
        @assert t[p] == "]"
        p += 1
        push!(idx, (a, b))
    end
    if haskey(s.dims, name)                 # 2-D: [k] or [a:b], then optional [hi:lo]
        n, w = s.dims[name]
        base = [(w - 1, 0)]
        first2 = isempty(idx) ? vcat([(n - 1, 0)], base) : vcat(idx, base)
        (a, b) = first2[1]
        (hi, lo) = first2[2]
        return [BitRef(name, k * w + j) for k in b:a for j in lo:hi], p
    end
    hi, lo = isempty(idx) ? (s.width[name] - 1, 0) : idx[1]
    0 <= lo <= hi < s.width[name] || error("$(s.name): $name[$hi:$lo] out of range")
    return [BitRef(name, k) for k in lo:hi], p
end

function concat(s::Struct, t::Vector{String}, p::Int)
    @assert t[p] == "{"
    p += 1
    parts = Vector{BitRef}[]
    while true
        r, p = item(s, t, p)
        push!(parts, r)
        if t[p] == ","
            p += 1
            continue
        end
        @assert t[p] == "}"
        return [b for part in reverse(parts) for b in part], p + 1
    end
end

function bits(s::Struct, expr::String)
    t = tokens(expr)
    r, p = item(s, t, 1)
    p == length(t) + 1 || error("trailing tokens in \"$expr\"")
    return r
end

function Struct(ymlfile::String; use_models::Bool = true)
    y = YAML.load_file(ymlfile)
    s = Struct(String(y["block"]["name"]), ymlfile, y, use_models,
               Dict{String,Int}(), Dict{String,Tuple{Int,Int}}(), String[], String[],
               Dict{String,Dict{String,Tuple{Int,String}}}(), Inst[], Set{String}(), Set{String}(),
               Tuple{String,String,Vector{BitRef}}[], Dict{BitRef,Vector{BitRef}}(),
               Dict{BitRef,Union{Nothing,Tuple{String,Int,String,Int},Tuple{Symbol,String}}}(),
               Set{BitRef}())
    for io in vcat(y["inputs"], y["outputs"])
        wd = io["width"]
        if wd isa AbstractVector           # [16, 24] = D[15:0][23:0]
            s.dims[io["name"]] = (wd[1], wd[2])
            wd = wd[1] * wd[2]
        end
        s.width[io["name"]] = wd
    end
    s.inputs = [i["name"] for i in y["inputs"]]
    s.outputs = [o["name"] for o in y["outputs"]]
    s.cells = Dict(c => cellPins(s, c, d) for (c, d) in y["cells"])
    declare!(s)
    s.insts = [connect(s, b) for b in y["instances"]]
    # clock nets: CLK itself, then everything its buffers/inverters drive (4 passes)
    # a cell clocked by a differential pair has inputs CP, CN and no CLK: CP is its CLK, CN the complement
    pair = !("CLK" in s.inputs) && "CP" in s.inputs
    s.mainclk = pair ? Set(["CP"]) : "CLK" in s.inputs ? Set(["CLK"]) : Set{String}()
    pair && "CN" in s.inputs && push!(s.midclk, "CN")
    for _ in 1:4
        for it in s.insts
            celldef = s.y["cells"][it.b["cell"]]
            m = get(celldef, "model", "")
            src = m == "buf" ? ("IN", "OUT") : m == "se2diff" ? ("IN", "OUTP") : m == "dbuf" ? ("DP", haskey(it.con, "QP") ? "QP" : "OP") : nothing
            if src !== nothing && haskey(it.con, src[1]) && it.con[src[1]][1][1].net in s.mainclk
                for ch in it.con[src[2]]
                    push!(s.mainclk, ch[1].net)
                end
            end
            inv = m == "se2diff" ? ("IN", "OUTN") : m == "inv" ? ("IN", "OUT") : m == "dbuf" ? ("DP", haskey(it.con, "QN") ? "QN" : "ON") : nothing
            if inv !== nothing && haskey(it.con, inv[1]) && it.con[inv[1]][1][1].net in s.mainclk
                for ch in it.con[inv[2]]
                    push!(s.midclk, ch[1].net)
                end
            end
        end
    end
    for (name, pin, refs) in s.late
        miss = [r for r in refs if !haskey(s.driver, r)]
        isempty(miss) || error("$(s.name): $name.$pin: $(miss[1].net)[$(miss[1].bit)] never driven")
    end
    for o in s.outputs
        miss = [i for i in 0:s.width[o]-1 if !haskey(s.driver, BitRef(o, i))]
        isempty(miss) || error("$(s.name): output $o bits $miss not driven")
    end
    return s
end

# ---- built-in models: {pin key: BigInt} -> {pin key: BigInt}; w = {pin key: width} ----

function _csa(p::Dict{String,BigInt}, w::Dict{String,Int}, inv::Bool, cin::BigInt, enbl::Bool = false)
    n = w["A"]
    m = (BigInt(1) << n) - 1
    a, b, c = p["A"], p["B"], p["C"]
    if enbl
        c = ~(c & (p["ENBL"] != 0 ? m : zero(BigInt))) & m
    elseif inv
        c = ~c & m
    end
    s = a ⊻ b ⊻ c
    s = s | (((s >> (n - 1)) & 1) << n)     # SUM[n]: buffered copy of SUM[n-1] (sign)
    return Dict("SUM" => s, "CRY" => (((a & b) | (a & c) | (b & c)) << 1) | cin)
end

function _cla(p::Dict{String,BigInt}, w::Dict{String,Int})
    n = w["A"]
    m = (BigInt(1) << n) - 1
    t = p["A"] + p["B"]
    g = t >> n
    pr = (p["A"] | p["B"]) == m ? one(BigInt) : zero(BigInt)
    return Dict("S" => (t + p["CI"]) & m, "CO" => (t + p["CI"]) >> n, "G" => g, "P" => pr)
end

function _inc(p::Dict{String,BigInt}, w::Dict{String,Int})
    n = w["A"]
    m = (BigInt(1) << n) - 1
    t = p["A"] + get(p, "CI", get(p, "INC", zero(BigInt)))
    return Dict("S" => t & m, "CO" => t >> n, "PN" => p["A"] != m ? one(BigInt) : zero(BigInt))
end

"""_lut: idx = sum(p[inputs[j]] << j); each output = (table >> idx) & 1 (the cell's `inputs`, `table`)."""
function _lut(p::Dict{String,BigInt}, celldef)
    ix = 0
    for (j, k) in enumerate(celldef["inputs"])
        ix |= Int(p[String(k)]) << (j - 1)
    end
    return Dict(String(o) => (BigInt(t) >> ix) & 1 for (o, t) in celldef["table"])
end

"""MODELS[model](p, w); lut reads its table from the cell entry (lib/arch_netlist.py model_out)."""
model_out(celldef, p, w) = celldef["model"] == "lut" ? _lut(p, celldef) : MODELS[celldef["model"]](p, w)

function _mux(p::Dict{String,BigInt}, w::Dict{String,Int})
    sel = haskey(p, "S") ? p["S"] : p["SL"]
    out = haskey(w, "OUT") ? "OUT" : "O"
    if haskey(w, "D")                       # one data bus, D[n-1:0] (one bit per entry)
        wo = w[out]
        return Dict(out => (p["D"] >> (sel * wo)) & ((BigInt(1) << wo) - 1))
    end
    return Dict(out => p["D[$sel]"])        # one pin per entry, D[k][..]
end

const MODELS = Dict{String,Function}(
    "xor3"    => (p, w) -> Dict("OUT" => p["A"] ⊻ p["B"] ⊻ p["C"]),
    "maj3"    => (p, w) -> Dict("OUT" => (p["A"] & p["B"]) | (p["A"] & p["C"]) | (p["B"] & p["C"])),
    "xor2"    => (p, w) -> Dict("OUT" => p["A"] ⊻ p["B"]),
    "buf"     => (p, w) -> Dict("OUT" => p["IN"]),
    "inv"     => (p, w) -> Dict("OUT" => ~p["IN"] & 1),
    "tilo"    => (p, w) -> Dict("OUT" => zero(BigInt)),
    "tihi"    => (p, w) -> Dict("OUT" => one(BigInt)),
    "dtct_zero" => (p, w) -> Dict("ZERO" => p["D"] == 0 ? one(BigInt) : zero(BigInt)),   # KM_DTCT_ZERO
    "mux"     => _mux,
    "reg"     => (p, w) -> Dict("QP" => p["D"]),
    "jk"      => (p, w) -> Dict("QP" => zero(BigInt), "QN" => one(BigInt)),
    "xnor2"   => (p, w) -> Dict("OUT" => ~(p["A"] ⊻ p["B"]) & 1),
    "nand2"   => (p, w) -> Dict("OUT" => ~(p["A"] & p["B"]) & 1),
    "nor2"    => (p, w) -> Dict("OUT" => ~(p["A"] | p["B"]) & 1),
    "se2diff" => (p, w) -> begin
        en = get(p, "ENBL", get(p, "E", one(BigInt)))
        Dict("OUTP" => en != 0 ? p["IN"] : zero(BigInt),
             "OUTN" => en != 0 ? ~p["IN"] & 1 : one(BigInt))
    end,
    "der"     => (p, w) -> Dict("QP" => p["D"], "QN" => ~p["D"] & 1),
    "ter"     => (p, w) -> Dict("QP" => zero(BigInt), "QN" => one(BigInt)),
    "tdr"     => (p, w) -> Dict("QP" => zero(BigInt), "QN" => one(BigInt)),
    "dbuf"    => (p, w) -> Dict("QP" => p["DP"], "QN" => p["DN"], "OP" => p["DP"], "ON" => p["DN"]),   # DG_DIFF_BFR
    "rg"      => (p, w) -> Dict("QP" => p["D"]),
    "rec"     => (p, w) -> Dict(k => get(p, "BS", zero(BigInt)) for k in keys(w) if k in ("DAT_BS", "DATA")),   # without state: true
    "dx"      => (p, w) -> Dict("QP" => p["D"], "QN" => ~p["D"] & 1),
    "ler"     => (p, w) -> Dict("QP" => p["D"], "QN" => ~p["D"] & 1),
    "dr"      => (p, w) -> Dict("QP" => p["D"], "QN" => ~p["D"] & 1),
    "regs"    => (p, w) -> Dict("QP" => p["IN_"], "QN" => ~p["IN_"] & ((BigInt(1) << w["IN_"]) - 1)),
    "csa_a3"   => (p, w) -> _csa(p, w, false, zero(BigInt)),
    "csa_a2s1" => (p, w) -> _csa(p, w, true, one(BigInt)),
    "csa_a2s1e" => (p, w) -> _csa(p, w, false, one(BigInt), true),
    "cla"     => _cla,
    "inc"     => _inc,
    "lut"     => (p, w) -> error("lut: called through model_out (needs the cell table)"),
)

# ---- sequential models: (out, next) — out(state, w) the outputs from the stored value,
# next(p, state, w) the value loaded at the clock edge (falling edge of CLK) ----

struct SeqModel
    out::Function
    nxt::Function
end

const SEQ = Dict{String,SeqModel}(
    "dx" => SeqModel((st, w) -> Dict("QP" => st, "QN" => ~st & 1),
                     (p, st, w) -> p["INIT"] != 0 ? p["D0"] : p["D"]),
    "dr" => SeqModel((st, w) -> Dict("QP" => st, "QN" => ~st & 1),
                     (p, st, w) -> p["R"] != 0 ? zero(BigInt) : p["D"]),
    "regs" => SeqModel((st, w) -> Dict("QP" => st, "QN" => ~st & ((BigInt(1) << w["QP"]) - 1)),
                       (p, st, w) -> p["INIT"] != 0 ? get(p, "SET_", zero(BigInt)) : p["IN_"]),
    "reg" => SeqModel((st, w) -> Dict("QP" => st),
                      (p, st, w) -> p["INIT"] != 0 ? zero(BigInt) : p["D"]),
    "jk" => SeqModel((st, w) -> Dict("QP" => st, "QN" => ~st & 1),
                     (p, st, w) -> p["R"] != 0 ? zero(BigInt) : (st != 0 ? ~p["K"] & 1 : p["J"])),
    "der" => SeqModel((st, w) -> Dict("QP" => st, "QN" => ~st & 1),
                      (p, st, w) -> p["R"] != 0 ? zero(BigInt) : p["D"]),
    "ter" => SeqModel((st, w) -> Dict("QP" => st, "QN" => ~st & 1),
                      (p, st, w) -> p["R"] != 0 ? zero(BigInt) : st ⊻ p["T"]),
    # DG_TDR_6X2: Q <= L ? LI : Q xor T, R clears
    "tdr" => SeqModel((st, w) -> Dict("QP" => st, "QN" => ~st & 1),
                      (p, st, w) -> p["R"] != 0 ? zero(BigInt) : p["L"] != 0 ? get(() -> p["D"], p, "LI") : st ⊻ p["T"]),
    "rg" => SeqModel((st, w) -> Dict("QP" => st),
                     (p, st, w) -> p["INIT"] != 0 ? zero(BigInt) : p["D"]),
    "ler" => SeqModel((st, w) -> Dict("QP" => st, "QN" => ~st & 1),
                      (p, st, w) -> (p["R"] != 0 || p["L"] != 0) ? p["D"] : st),
    # recorder (OUT_BUS20, OUT_BUS24: always @(negedge CLK) DATA <= BS): the recorded bus one period late
    "rec" => SeqModel((st, w) -> Dict(k => st for k in keys(w) if k in ("DAT_BS", "DATA")),
                      (p, st, w) -> p["BS"]),
)

const CLEAR = Dict("dr" => "R", "der" => "R", "ter" => "R", "tdr" => "R", "rg" => "INIT", "reg" => "INIT", "jk" => "R")
const ALOAD = Dict("dx" => ("INIT", "D0"), "regs" => ("INIT", "SET_"), "ler" => ("R", "D"))
const CLOCK = Dict("ler" => "CLK", "dx" => "CLK", "dr" => "CLK", "regs" => "CLK", "reg" => "CLK",
                   "jk" => "CLK", "der" => "CP", "ter" => "CP", "tdr" => "CP", "rg" => "CLK", "rec" => "CLK")
# power-up (diglib28_vl.v initial blocks): dx starts at D0 (KM_REGS* at SET_; DG_LER_4X2 at D);
# every other flip-flop at 0
const D0PIN = Dict("dx" => "D0", "regs" => "SET_", "ler" => "D")

modelNames() = sort(collect(union(keys(MODELS), keys(SEQ))))

"""Inputs for a sub-cell: a comma pin 'A,B' of the symbol -> the sub-file's inputs A, B (MSB first)."""
function _split(p::Dict{String,BigInt})
    q = Dict{String,BigInt}()
    for (k, v) in p
        names = occursin(',', k) ? split(k, ',') : [k]
        for (i, n) in enumerate(names)
            q[n] = length(names) > 1 ? (v >> (length(names) - i)) & 1 : v
        end
    end
    return q
end

"""Outputs of a sub-cell -> the symbol's pins, joining separate outputs into a comma pin."""
function _join!(out::Dict{String,BigInt}, pins::Dict{String,Tuple{Int,String}})
    for k in keys(pins)
        if occursin(',', k) && !haskey(out, k)
            names = split(k, ',')
            out[k] = sum(out[n] << (length(names) - i) for (i, n) in enumerate(names); init = zero(BigInt))
        end
    end
    return out
end

"""Assemble a value from bit refs, LSB first; ("1", v) refs contribute the constant bit v."""
function getbits(v::Dict{String,BigInt}, refs::Vector{BitRef})
    s = zero(BigInt)
    for (i, r) in enumerate(refs)
        b = r.net == "1" ? BigInt(r.bit) : (get(v, r.net, zero(BigInt)) >> r.bit) & 1
        s |= b << (i - 1)
    end
    return s
end

"""Write instance `it`'s instance `i` outputs into the net values (bit by bit, as Python's put)."""
function put!(v::Dict{String,BigInt}, it::Inst, i::Int, out::Dict{String,BigInt})
    for (k, ch) in it.con
        it.pins[k][2] != "out" && continue
        for (j, r) in enumerate(ch[i])
            bit = (out[k] >> (j - 1)) & 1
            v[r.net] = (get(v, r.net, zero(BigInt)) & ~(BigInt(1) << r.bit)) | (bit << r.bit)
        end
    end
end

# ---- combinational evaluation (Struct.run): one pass in list order ----

function run(s::Struct, inp::Dict{String,BigInt})
    v = Dict{String,BigInt}(k => (get(inp, k, zero(BigInt)) & ((BigInt(1) << s.width[k]) - 1)) for k in s.inputs)
    for it in s.insts
        celldef = s.y["cells"][it.b["cell"]]
        w = Dict(k => x[1] for (k, x) in it.pins)
        for i in 1:it.n
            p = Dict(k => getbits(v, ch[i]) for (k, ch) in it.con if it.pins[k][2] == "in")
            out = if haskey(celldef, "model") && (s.use_models || !haskey(celldef, "file"))
                model_out(celldef, p, w)
            else
                _join!(run(subcell(s, it.b["cell"]), _split(p)), it.pins)
            end
            put!(v, it, i, out)
        end
    end
    return Dict(k => get(v, k, zero(BigInt)) for k in keys(s.width))
end

# ---- clocked simulation: one call = one clock period (Struct.step) ----
# Logic from the inputs and register outputs, then the registers load at the falling edge of CLK.
# Registers whose clock comes from CLK through buffers (mainclk) load at every period boundary; a
# register on a derived clock loads at a boundary only if its clock net fell (1 in the period
# before, 0 in this one), taking its input from the period before the edge. An active clear
# (R / INIT high) forces the output to 0 within the period. The logic is re-evaluated until
# clears and derived loads settle. Returns (all nets, next state).

function step(s::Struct, inp::Dict{String,BigInt}, state::Dict{StKey,Any})
    st = Dict(k => v for (k, v) in state if k.kind == :reg)
    v = Dict{String,BigInt}()
    seqs, moore = [], []
    subst = Dict{StKey,Any}()
    for it in s.insts
        celldef = s.y["cells"][it.b["cell"]]
        m = get(celldef, "model", "")
        is_state = get(celldef, "state", false)
        w = Dict(k => x[1] for (k, x) in it.pins)
        if is_state && haskey(celldef, "file") && !(s.use_models && haskey(SEQ, m))
            push!(moore, it)
        elseif is_state && haskey(SEQ, m)
            push!(seqs, (it, celldef, w))
        end
    end
    forced_get(f::Dict{StKey,BigInt}, key::StKey) = get(f, key, get(st, key, zero(BigInt)))

    function evaluate!(forced::Dict{StKey,BigInt})
        empty!(v)
        for k in s.inputs
            v[k] = get(inp, k, zero(BigInt)) & ((BigInt(1) << s.width[k]) - 1)
        end
        for (it, celldef, w) in seqs
            for i in 1:it.n
                put!(v, it, i, SEQ[celldef["model"]].out(forced_get(forced, StKey(:reg, it.b["name"], i - 1)), w))
            end
        end
        for it in moore
            sub = subcell(s, it.b["cell"])
            for i in 1:it.n
                (o, _) = step(sub, Dict{String,BigInt}(), get(state, StKey(:reg, it.b["name"], i - 1), Dict{StKey,Any}()))
                put!(v, it, i, _join!(o, it.pins))
            end
        end
        for it in s.insts
            celldef = s.y["cells"][it.b["cell"]]
            m = get(celldef, "model", "")
            is_state = get(celldef, "state", false)
            is_state && (haskey(celldef, "file") || haskey(SEQ, m)) && continue
            w = Dict(k => x[1] for (k, x) in it.pins)
            for i in 1:it.n
                p = Dict(k => getbits(v, ch[i]) for (k, ch) in it.con if it.pins[k][2] == "in")
                key = StKey(:reg, it.b["name"], i - 1)
                if haskey(celldef, "file") && !(s.use_models && haskey(celldef, "model"))
                    sub = subcell(s, it.b["cell"])
                    (o, ns) = step(sub, _split(p), get(state, key, Dict{StKey,Any}()))
                    subst[key] = ns
                    put!(v, it, i, _join!(o, it.pins))
                else
                    put!(v, it, i, model_out(celldef, p, w))
                end
            end
        end
    end

    pin_of(it::Inst, i::Int, pin::String) = haskey(it.con, pin) ? getbits(v, it.con[pin][i]) : zero(BigInt)
    function clk_net(it::Inst, i::Int, m::String)
        ck = get(it.con, get(CLOCK, m, "CLK"), nothing)
        return (ck === nothing || isempty(ck[i])) ? "" : ck[i][1].net
    end

    forced = Dict{StKey,BigInt}()      # state held by an active async clear or load
    cprev, dprev = Dict{StKey,BigInt}(), Dict{StKey,Dict{String,BigInt}}()
    if isempty(state)                  # power-up (diglib28_vl.v initial blocks): dx starts at D0
        for (it, celldef, w) in seqs   # (KM_REGS* at SET_; ler at D); every other flip-flop at 0
            d0 = get(D0PIN, celldef["model"], nothing)
            if d0 !== nothing && haskey(it.con, d0)
                for i in 1:it.n
                    st[StKey(:reg, it.b["name"], i - 1)] = getbits(inp, it.con[d0][i])
                end
            end
        end
    end
    for (it, celldef, w) in seqs       # clock and input values at the end of the previous period
        for i in 1:it.n
            cprev[StKey(:reg, it.b["name"], i - 1)] = get(state, StKey(:cprev, it.b["name"], i - 1), zero(BigInt))
            dprev[StKey(:reg, it.b["name"], i - 1)] = get(state, StKey(:dprev, it.b["name"], i - 1), Dict{String,BigInt}())
        end
    end

    function settle!(half::Int)
        """Evaluate; apply clears; load derived-clock registers whose clock fell since the last evaluation."""
        loaded = Set{StKey}()
        for _ in 1:8
            evaluate!(forced)
            changed = false
            for (it, celldef, w) in seqs
                m = celldef["model"]
                for i in 1:it.n
                    key = StKey(:reg, it.b["name"], i - 1)
                    clr, ld = get(CLEAR, m, nothing), get(ALOAD, m, nothing)
                    # Python: forced.get(key) != 0 — a missing key reads as None, i.e. "not forced
                    # yet", so the clear fires; a 0 default here would read as "already forced to 0"
                    if clr !== nothing && pin_of(it, i, clr) != 0 && (!haskey(forced, key) || forced[key] != 0)
                        forced[key] = zero(BigInt)
                        changed = true
                    end
                    if ld !== nothing && pin_of(it, i, ld[1]) != 0 &&
                       (!haskey(forced, key) || forced[key] != pin_of(it, i, ld[2]))
                        forced[key] = pin_of(it, i, ld[2])
                        changed = true
                    end
                    ck = get(it.con, get(CLOCK, m, "CLK"), nothing)
                    if ck !== nothing && !(ck[i][1].net in s.mainclk) &&
                       !(ck[i][1].net in s.midclk) && !(key in loaded)
                        if get(cprev, key, zero(BigInt)) == 1 && getbits(v, ck[i]) == 0
                            st[key] = SEQ[m].nxt(dprev[key], get(st, key, zero(BigInt)), w)
                            push!(loaded, key)
                            changed = true
                        end
                    end
                end
            end
            changed || break
        end
        for (it, celldef, w) in seqs   # remember clock and input values for the next edge
            m = celldef["model"]
            for i in 1:it.n
                ck = get(it.con, get(CLOCK, m, "CLK"), nothing)
                if ck !== nothing
                    cprev[StKey(:reg, it.b["name"], i - 1)] = getbits(v, ck[i])
                    dprev[StKey(:reg, it.b["name"], i - 1)] =
                        Dict(k => getbits(v, ch[i]) for (k, ch) in it.con if it.pins[k][2] == "in")
                end
            end
        end
    end

    settle!(0)                         # first half: CLK low, after the falling edge
    mids = [(t, cd, w) for (t, cd, w) in seqs if clk_net(t, 1, cd["model"]) in s.midclk]
    if !isempty(mids)                  # rising edge of CLK: registers on its complement load
        for (it, celldef, w) in mids
            for i in 1:it.n
                key = StKey(:reg, it.b["name"], i - 1)
                st[key] = SEQ[celldef["model"]].nxt(dprev[key], forced_get(forced, key), w)
            end
        end
        settle!(1)                     # second half: CLK high
    end

    nxt = copy(subst)
    for it in moore
        sub = subcell(s, it.b["cell"])
        for i in 1:it.n
            p = Dict(k => getbits(v, ch[i]) for (k, ch) in it.con if it.pins[k][2] == "in")
            _, ns = step(sub, _split(p), get(state, StKey(:reg, it.b["name"], i - 1), Dict{StKey,Any}()))
            nxt[StKey(:reg, it.b["name"], i - 1)] = ns
        end
    end
    for (it, celldef, w) in seqs
        m = celldef["model"]
        for i in 1:it.n
            key = StKey(:reg, it.b["name"], i - 1)
            p = Dict(k => getbits(v, ch[i]) for (k, ch) in it.con if it.pins[k][2] == "in")
            cur = forced_get(forced, key)
            ck = get(it.con, get(CLOCK, m, "CLK"), nothing)
            if ck === nothing || ck[i][1].net in s.mainclk
                nxt[key] = SEQ[m].nxt(p, cur, w)   # CLK domain: loads at the coming falling edge
            else
                nxt[key] = cur                     # mid-period or derived clock: already handled
                if !(ck[i][1].net in s.midclk)
                    nxt[StKey(:cprev, it.b["name"], i - 1)] = cprev[key]
                    nxt[StKey(:dprev, it.b["name"], i - 1)] = dprev[key]
                end
            end
        end
    end
    return Dict(k => get(v, k, zero(BigInt)) for k in keys(s.width)), nxt
end

function run_cycles(s::Struct, seq::Vector{Dict{String,BigInt}}; state=nothing, save=nothing)
    st = state === nothing ? Dict{StKey,Any}() : state
    res = Vector{Dict{String,BigInt}}()
    for inp in seq
        r, st = step(s, inp, st)
        push!(res, r)
    end
    return save === nothing ? res : [Dict(k => x[k] for k in save) for x in res]
end

function step_many(s::Struct, inputs::Vector{Dict{String,BigInt}}; save=nothing)
    res = [step(s, i, Dict{StKey,Any}())[1] for i in inputs]
    return save === nothing ? res : [Dict(k => x[k] for k in save) for x in res]
end

function signed(s::Struct, r::Dict{String,BigInt}, net::String)
    wd = s.width[net]
    return (r[net] >> (wd - 1)) != 0 ? r[net] - (BigInt(1) << wd) : r[net]
end

# ---- the ArchSim-style request handler ----
# Request (JSON): {"yml": path, "use_models": true, "mode": "cycles" | "steps",
#                  "inputs": [{"NET": "hex", ...}, ...]  (one dict per period, values as hex of any
#                                                          width, already masked to the net's width),
#                  "save": ["NET", ...] or null (null: every net)}
# Output (text): line 1 the net names, then one line per period: the hex value of each net.

function runRequestSlow(reqfile::String, outfile::String)
    req = JSON.parse(String(read(reqfile)))
    yml = req["yml"]::String
    s = Struct(yml; use_models = get(req, "use_models", true)::Bool)
    mode = get(req, "mode", "cycles")::String
    seq = get(req, "inputs", [])
    save = get(req, "save", nothing)
    nets = save === nothing ? sort(collect(keys(s.width))) : [String(n) for n in save]
    for n in nets
        haskey(s.width, n) || error("$(s.name) has no net $n")
    end
    buf = IOBuffer()
    println(buf, join(nets, " "))
    state = Dict{StKey,Any}()
    steps = mode == "steps"
    for inp_dict in seq
        inp = Dict{String,BigInt}()
        for (k, h) in inp_dict
            haskey(s.width, k) || error("$(s.name) has no net $k")
            k in s.inputs || error("$(s.name): $k is not an input")
            h = String(h)
            h[1] == '-' && error("$(s.name): input $k given as a negative hex value")
            inp[k] = parse(BigInt, h, base = 16) & ((BigInt(1) << s.width[k]) - 1)
        end
        (r, nxt) = step(s, inp, steps ? Dict{StKey,Any}() : state)
        println(buf, join((string(r[n], base = 16) for n in nets), " "))
        steps || (state = nxt)
    end
    write(outfile, take!(buf))
    return nothing
end

"""The request handler: the fast type-stable simulator first (handoff plan
julia-archsim-fast-sim.md), the proven BigInt port above as the fallback. With ARCHJL_STRICT=1
in the environment (what CarrySave's lib/julia_struct.py check sets) a fast-path failure is
re-thrown instead of falling back, so a check can never pass silently on the slow path."""
function runRequest(reqfile::String, outfile::String)
    if get(ENV, "ARCHJL_STRICT", "") == "1"
        return runRequestFast(reqfile, outfile)
    end
    try
        return runRequestFast(reqfile, outfile)
    catch e
        println(stderr, "julia_struct: fast path failed (",
                sprint(showerror, e)[1:min(end, 200)], "); using the BigInt port")
        return runRequestSlow(reqfile, outfile)
    end
end

# The fast type-stable simulator (handoff plan julia-archsim-fast-sim.md section 5). Included
# here per the plan; the BigInt port above stays the fallback and the A/B comparison peer.
include("Fast.jl")

# The timing/power port (archsim/tp_run.jl), inside the package so that its compiled code is cached
# with the package instead of being compiled again, inside the timed loop, on every run.
include("TpJulia.jl")
precompile(TpJulia.load_req, (String,))
precompile(TpJulia.TpSim, (TpJulia.Req,))
precompile(TpJulia.run!, (TpJulia.TpSim,))
precompile(TpJulia.write_result, (String, TpJulia.TpSim, Float64))
precompile(TpJulia.write_summary, (String, TpJulia.TpSim))

end # module ArchStruct