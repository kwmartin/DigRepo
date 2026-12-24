# ---- FastModels.jl (handoff plan section 5, file 3): the UInt64 models ----
#
# Transcribed expression-for-expression from the proven port's MODELS / SEQ dicts
# (ArchStruct.jl, which was itself hand-ported from lib/arch_netlist.py lines ~212-297 and
# verified net-by-net by CarrySave's lib/julia_struct.py check - docs/procedures/swift_sim.md
# section 5: copy the expressions, do not re-derive them). Gathered pin values are already
# masked to their pin width by the compiled bit refs, so each model works on plain UInt64.
# Masking discipline: wherever the Python expression masks (~x & 1, & m, & ((1<<w)-1)), the
# UInt64 form masks identically; unmasked high bits of a model result are harmless because the
# scatter plan writes exactly the referenced bit positions.
#
# Model ids: combinational models 1..length(FCOMB) in FCOMB order; sequential models
# 100+1..100+length(FSEQ) in FSEQ order. Slot encodings (inslot/nslot/outslot):
#   > 0  the value at that 1-based position of the gathered-input / dprev / ov vector
#   = 0  the constant 0        = -1  the constant 1
# Role names below exist for the compile-time resolution and for reading; fire functions use
# positions only. No closures anywhere: helpers are top-level @inline functions so the hot
# path allocates nothing (plan section 2).

const FCOMB = ("xor3", "maj3", "xor2", "buf", "inv", "tilo", "tihi", "mux", "reg", "jk",
               "xnor2", "nand2", "nor2", "se2diff", "der", "ter", "rg", "rec", "dx", "ler",
               "dr", "regs", "csa_a3", "csa_a2s1", "csa_a2s1e", "cla", "inc", "lut", "dtct_zero",
               "dbuf", "tdr")

const FSEQ = ("dx", "dr", "regs", "reg", "jk", "der", "ter", "rg", "ler", "rec", "tdr")

const SEQ_OFF = 100

"""Model name -> id (0 = unknown). Mirrors the union of Python's MODELS and SEQ keys.
NB: eleven names (dx dr regs reg jk der ter rg ler rec tdr) are in BOTH dicts - Python picks SEQ for
state instances and MODELS otherwise - so callers must use comb_mid/seq_mid, which pick the
space the instance kind implies; model_id alone cannot disambiguate."""
function model_id(name::String)
    i = findfirst(==(name), FCOMB)
    i === nothing || return i
    j = findfirst(==(name), FSEQ)
    j === nothing || return 0
    return SEQ_OFF + j
end

"""Combinational-model name -> id 1..length(FCOMB); 0 when unknown or SEQ-only."""
function comb_mid(name::String)
    i = findfirst(==(name), FCOMB)
    return i === nothing ? 0 : i
end

"""Sequential-model name -> id SEQ_OFF+1..; 0 when unknown."""
function seq_mid(name::String)
    j = findfirst(==(name), FSEQ)
    return j === nothing ? 0 : SEQ_OFF + j
end

is_seq_mid(m::Int) = m > SEQ_OFF

# ---- role tables: ordered input / output pin names per model -------------------------------

const R_IN = Dict{String,Vector{String}}(
    "xor3"    => ["A", "B", "C"],
    "maj3"    => ["A", "B", "C"],
    "xor2"    => ["A", "B"],
    "buf"     => ["IN"],
    "inv"     => ["IN"],
    "tilo"    => String[],
    "tihi"    => String[],
    "mux"     => ["SEL", "D"],          # per-entry D[k] pins resolve through aux_dslots instead
    "reg"     => ["D"],
    "jk"      => String[],
    "xnor2"   => ["A", "B"],
    "nand2"   => ["A", "B"],
    "nor2"    => ["A", "B"],
    "se2diff" => ["IN", "EN"],          # EN = ENBL, else E, else the constant 1
    "der"     => ["D"],
    "ter"     => String[],
    "rg"      => ["D"],
    "rec"     => ["BS"],                # BS, else the constant 0 (resolved in FastCompile)
    "dx"      => ["D"],
    "ler"     => ["D"],
    "dr"      => ["D"],
    "regs"    => ["IN_"],
    "csa_a3"   => ["A", "B", "C"],
    "csa_a2s1" => ["A", "B", "C"],
    "csa_a2s1e" => ["A", "B", "C", "ENBL"],
    "cla"     => ["A", "B", "CI"],
    "inc"     => ["A", "CI"],           # CI, else INC, else the constant 0 (resolved in FastCompile)
    "lut"     => String[],              # the cell's `inputs` list (resolved in FastCompile)
    "dtct_zero" => ["D"],
    "dbuf"    => ["DP", "DN"],
    "tdr"     => String[],
)

const R_OUT = Dict{String,Vector{String}}(
    "xor3"    => ["OUT"],  "maj3"    => ["OUT"],  "xor2"    => ["OUT"],
    "buf"     => ["OUT"],  "inv"     => ["OUT"],  "tilo"    => ["OUT"],
    "tihi"    => ["OUT"],  "mux"     => ["OUT"],  "reg"     => ["QP"],
    "jk"      => ["QP", "QN"], "xnor2" => ["OUT"], "nand2"  => ["OUT"],
    "nor2"    => ["OUT"],  "se2diff" => ["OUTP", "OUTN"], "der" => ["QP", "QN"],
    "ter"     => ["QP", "QN"], "rg"  => ["QP"],   "rec"     => ["DAT_BS", "DATA"],
    "dx"      => ["QP", "QN"], "ler" => ["QP", "QN"], "dr"  => ["QP", "QN"],
    "regs"    => ["QP", "QN"], "csa_a3" => ["SUM", "CRY"], "csa_a2s1" => ["SUM", "CRY"],
    "csa_a2s1e" => ["SUM", "CRY"], "cla" => ["S", "CO", "G", "P"],
    "inc" => ["S", "CO", "PN"], "lut" => ["OUT"],   # lut: the cell's table keys (FastCompile)
    "dtct_zero" => ["ZERO"],
    "dbuf" => ["QP", "QN", "OP", "ON"], "tdr" => ["QP", "QN"],
)

# ---- sequential models: outputs from the stored value, and the edge load --------------------

const RS_OUT = Dict{String,Vector{String}}(
    "dx" => ["QP", "QN"], "dr" => ["QP", "QN"], "regs" => ["QP", "QN"], "reg" => ["QP"],
    "jk" => ["QP", "QN"], "der" => ["QP", "QN"], "ter" => ["QP", "QN"], "rg" => ["QP"],
    "ler" => ["QP", "QN"], "rec" => ["DAT_BS", "DATA"], "tdr" => ["QP", "QN"],
)

# nxt(p, st): the value loaded at the clock edge; roles in this order, read from the gathered
# inputs (main-clock load) or from the dprev snapshot (derived-clock edges). Optional roles
# default to the constant 0 (Python: get(p, "SET_", 0)).
const RS_NXT = Dict{String,Vector{String}}(
    "dx" => ["INIT", "D0", "D"], "dr" => ["R", "D"], "regs" => ["INIT", "SET_", "IN_"],
    "reg" => ["INIT", "D"], "jk" => ["R", "K", "J"], "der" => ["R", "D"],
    "ter" => ["R", "T"], "rg" => ["INIT", "D"], "ler" => ["R", "L", "D"],
    "rec" => ["BS"], "tdr" => ["R", "L", "LI", "T"],
)

const RS_OPT = Dict("regs" => Set(["SET_"]))       # roles that may be absent -> const 0

# CLEAR / ALOAD / CLOCK / D0PIN, exactly as ArchStruct.jl (from lib/arch_netlist.py)
const RS_CLR   = Dict("dr" => "R", "der" => "R", "ter" => "R", "tdr" => "R", "rg" => "INIT",
                      "reg" => "INIT", "jk" => "R")
const RS_ALOAD = Dict("dx" => ("INIT", "D0"), "regs" => ("INIT", "SET_"), "ler" => ("R", "D"))
const RS_CLOCK = Dict("ler" => "CLK", "dx" => "CLK", "dr" => "CLK", "regs" => "CLK",
                      "reg" => "CLK", "jk" => "CLK", "der" => "CP", "ter" => "CP", "tdr" => "CP", "rg" => "CLK",
                      "rec" => "CLK")
const RS_D0    = Dict("dx" => "D0", "regs" => "SET_", "ler" => "D")

@inline rslot(e::Int, vec::Vector{UInt64})::UInt64 =
    e > 0 ? @inbounds(vec[e]) : (e == 0 ? zero(UInt64) : one(UInt64))

@inline function setw!(ov::Vector{UInt64}, slot::Int, v::UInt64)
    slot > 0 && (ov[slot] = v)
    return nothing
end

# ---- the combinational models ---------------------------------------------------------------
# Positions in inslot/os follow R_IN[mid] / R_OUT[mid]; wids = (wA, wQP, wIN_, wo).

function fire_model!(mid::Int, pv::Vector{UInt64}, wids::NTuple{4,Int},
                     inslot::Vector{Int}, aux::Vector{Int}, os::Vector{Int},
                     ov::Vector{UInt64})
    if mid == 1                                   # xor3: OUT = A ^ B ^ C
        setw!(ov, os[1], rslot(inslot[1], pv) ⊻ rslot(inslot[2], pv) ⊻ rslot(inslot[3], pv))
    elseif mid == 2                               # maj3: OUT = (A&B)|(A&C)|(B&C)
        a = rslot(inslot[1], pv); b = rslot(inslot[2], pv); c = rslot(inslot[3], pv)
        setw!(ov, os[1], (a & b) | (a & c) | (b & c))
    elseif mid == 3                               # xor2
        setw!(ov, os[1], rslot(inslot[1], pv) ⊻ rslot(inslot[2], pv))
    elseif mid == 4                               # buf
        setw!(ov, os[1], rslot(inslot[1], pv))
    elseif mid == 5                               # inv: OUT = ~IN & 1
        setw!(ov, os[1], ~rslot(inslot[1], pv) & one(UInt64))
    elseif mid == 6                               # tilo
        setw!(ov, os[1], zero(UInt64))
    elseif mid == 7                               # tihi
        setw!(ov, os[1], one(UInt64))
    elseif mid == 8                               # mux: OUT = the sel-th data slot; a sel past
        sel = rslot(inslot[1], pv)                # the end reads 0, as Python's (D >> (sel*wo))
        v = sel < length(aux) ? rslot(aux[Int(sel) + 1], pv) : zero(UInt64)   # & mask does past the
        setw!(ov, os[1], v)                       # end of the bus (the D[k] form would KeyError)
    elseif mid == 9 || mid == 17                  # reg / rg (combinational): QP = D
        setw!(ov, os[1], rslot(inslot[1], pv))
    elseif mid == 10 || mid == 16 || mid == 31    # jk / ter / tdr (combinational): QP = 0, QN = 1
        setw!(ov, os[1], zero(UInt64)); setw!(ov, os[2], one(UInt64))
    elseif mid == 11                              # xnor2
        setw!(ov, os[1], ~(rslot(inslot[1], pv) ⊻ rslot(inslot[2], pv)) & one(UInt64))
    elseif mid == 12                              # nand2
        setw!(ov, os[1], ~(rslot(inslot[1], pv) & rslot(inslot[2], pv)) & one(UInt64))
    elseif mid == 13                              # nor2
        setw!(ov, os[1], ~(rslot(inslot[1], pv) | rslot(inslot[2], pv)) & one(UInt64))
    elseif mid == 14                              # se2diff: EN resolved at compile time (default 1)
        en = rslot(inslot[2], pv) ≠ 0
        inp = rslot(inslot[1], pv)
        setw!(ov, os[1], en ? inp : zero(UInt64))
        setw!(ov, os[2], en ? (~inp & one(UInt64)) : one(UInt64))
    elseif mid == 15 || mid == 19 || mid == 20 || mid == 21   # der / dx / ler / dr: QP = D, QN = ~D & 1
        d = rslot(inslot[1], pv)
        setw!(ov, os[1], d); setw!(ov, os[2], ~d & one(UInt64))
    elseif mid == 18                              # rec without state: true: DAT_BS / DATA = BS
        x = rslot(inslot[1], pv)
        setw!(ov, os[1], x); setw!(ov, os[2], x)
    elseif mid == 22                              # regs (combinational): QP = IN_, QN = ~IN_ & mask(wIN_)
        x = rslot(inslot[1], pv)
        setw!(ov, os[1], x); setw!(ov, os[2], ~x & msk(wids[3]))
    elseif mid == 23 || mid == 24 || mid == 25    # csa family (_csa transcription)
        n = wids[1]                               # w["A"]; n <= 63 checked at compile time
        m = msk(n)
        a = rslot(inslot[1], pv); b = rslot(inslot[2], pv); c = rslot(inslot[3], pv)
        cin = zero(UInt64)
        if mid == 23                              # csa_a3: plain sum, cin = 0
            # c unchanged
        elseif mid == 24                          # csa_a2s1: subtract (invert C), cin = 1
            c = ~c & m; cin = one(UInt64)
        else                                      # csa_a2s1e: ENBL gates the inversion, cin = 1
            en = rslot(inslot[4], pv) ≠ 0
            c = ~(c & (en ? m : zero(UInt64))) & m
            cin = one(UInt64)
        end
        s = a ⊻ b ⊻ c
        s |= ((s >>> (n - 1)) & one(UInt64)) << n          # SUM[n]: buffered sign copy
        setw!(ov, os[1], s)
        setw!(ov, os[2], (((a & b) | (a & c) | (b & c)) << 1) | cin)
    elseif mid == 26                              # cla (_cla transcription)
        n = wids[1]                               # w["A"]; n <= 63 checked at compile time
        m = msk(n)
        a = rslot(inslot[1], pv); b = rslot(inslot[2], pv)
        ci = rslot(inslot[3], pv)
        t = a + b
        setw!(ov, os[1], (t + ci) & m)                      # S
        setw!(ov, os[2], (t + ci) >>> n)                    # CO
        setw!(ov, os[3], t >>> n)                           # G
        setw!(ov, os[4], ((a | b) == m) ? one(UInt64) : zero(UInt64))   # P
    elseif mid == 27                              # inc (_inc transcription): t = A + CI
        n = wids[1]
        m = msk(n)
        a = rslot(inslot[1], pv)
        t = a + rslot(inslot[2], pv)
        setw!(ov, os[1], t & m)                              # S
        setw!(ov, os[2], t >>> n)                            # CO
        setw!(ov, os[3], a != m ? one(UInt64) : zero(UInt64))   # PN
    elseif mid == 28                              # lut (_lut): idx = sum(input j << j); aux = tables
        ix = 0
        for j in 1:length(inslot)
            ix |= Int(rslot(inslot[j], pv)) << (j - 1)
        end
        for k in 1:length(aux)
            setw!(ov, os[k], UInt64((aux[k] >> ix) & 1))
        end
    elseif mid == 29                              # dtct_zero (KM_DTCT_ZERO): ZERO = (D == 0)
        setw!(ov, os[1], rslot(inslot[1], pv) == 0 ? one(UInt64) : zero(UInt64))
    elseif mid == 30                              # dbuf (DG_DIFF_BFR): QP = DP, QN = DN
        dp = rslot(inslot[1], pv); dn = rslot(inslot[2], pv)
        setw!(ov, os[1], dp); setw!(ov, os[2], dn); setw!(ov, os[3], dp); setw!(ov, os[4], dn)     # OP, ON: DIFF_BFR3A
    else
        error("fire_model!: unknown model id $mid")
    end
    return nothing
end

# ---- the sequential models ------------------------------------------------------------------

"""SEQ out(st): the outputs written from the stored (or forced) register value."""
function fire_seq_out!(mid::Int, st::UInt64, wids::NTuple{4,Int}, os::Vector{Int}, ov::Vector{UInt64})
    if mid == SEQ_OFF + 4 || mid == SEQ_OFF + 8   # reg / rg: QP = st only
        setw!(ov, os[1], st)
    elseif mid == SEQ_OFF + 3                     # regs: QN = ~st & mask(w["QP"])
        setw!(ov, os[1], st); setw!(ov, os[2], ~st & msk(wids[2]))
    elseif mid == SEQ_OFF + 10                    # rec: DAT_BS / DATA = st
        setw!(ov, os[1], st); setw!(ov, os[2], st)
    else                                          # dx dr jk der ter ler: QP = st, QN = ~st & 1
        setw!(ov, os[1], st); setw!(ov, os[2], ~st & one(UInt64))
    end
    return nothing
end

"""SEQ nxt(p, st): the value a register loads at its edge. `p` is read through nslot from the
gathered inputs (main-clock load) or from the dprev snapshot (derived-clock edge)."""
function fire_seq_nxt(mid::Int, p::Vector{UInt64}, nslot::Vector{Int}, st::UInt64,
                      wids::NTuple{4,Int})::UInt64
    if mid == SEQ_OFF + 1                         # dx: INIT ? D0 : D
        i0 = rslot(nslot[1], p); return i0 ≠ 0 ? rslot(nslot[2], p) : rslot(nslot[3], p)
    elseif mid == SEQ_OFF + 2                     # dr: R ? 0 : D
        return rslot(nslot[1], p) ≠ 0 ? zero(UInt64) : rslot(nslot[2], p)
    elseif mid == SEQ_OFF + 3                     # regs: INIT ? SET_ : IN_
        return rslot(nslot[1], p) ≠ 0 ? rslot(nslot[2], p) : rslot(nslot[3], p)
    elseif mid == SEQ_OFF + 4 || mid == SEQ_OFF + 8   # reg / rg: INIT ? 0 : D
        return rslot(nslot[1], p) ≠ 0 ? zero(UInt64) : rslot(nslot[2], p)
    elseif mid == SEQ_OFF + 5                     # jk: R ? 0 : (st ? ~K & 1 : J)
        rslot(nslot[1], p) ≠ 0 && return zero(UInt64)
        st ≠ 0 && return (~rslot(nslot[2], p)) & one(UInt64)
        return rslot(nslot[3], p)
    elseif mid == SEQ_OFF + 6                     # der: R ? 0 : D
        return rslot(nslot[1], p) ≠ 0 ? zero(UInt64) : rslot(nslot[2], p)
    elseif mid == SEQ_OFF + 7                     # ter: R ? 0 : st ^ T   (roles R, T)
        rslot(nslot[1], p) ≠ 0 && return zero(UInt64)
        return st ⊻ rslot(nslot[2], p)
    elseif mid == SEQ_OFF + 10                    # rec: BS
        return rslot(nslot[1], p)
    elseif mid == SEQ_OFF + 11                    # tdr: R ? 0 : L ? LI : st ^ T   (roles R, L, LI, T)
        rslot(nslot[1], p) ≠ 0 && return zero(UInt64)
        return rslot(nslot[2], p) ≠ 0 ? rslot(nslot[3], p) : st ⊻ rslot(nslot[4], p)
    else                                          # ler: (R | L) ? D : st
        return (rslot(nslot[1], p) ≠ 0 || rslot(nslot[2], p) ≠ 0) ? rslot(nslot[3], p) : st
    end
end