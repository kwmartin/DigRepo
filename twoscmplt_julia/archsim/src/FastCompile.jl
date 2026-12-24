# ---- FastCompile.jl (handoff plan section 5, file 2): compile(s::Struct) -> Compiled ----
#
# Turns the parsed netlist (the proven port's Struct: YAML dicts, per-instance bit refs) into
# the flat integer-indexed form FastSim runs on. Everything resolvable statically is resolved
# here: net ids and word offsets, bit-extraction segments per (instance,index,gather-slot),
# insertion segments per (instance,index,output-pin), model roles to slots, the kind-1
# clock/clear/load/D0 slots, the child interfaces of the sub-cell kinds, and the recursive
# state layout.
#
# Classification mirrors the proven port's `step` exactly (ArchStruct.jl lines ~570-580 and
# ~603-616), including the gate-level (use_models=false) corner where a state cell with a file
# becomes a Moore sub-cell even when its model is in SEQ:
#   kind 2: is_state && has file && !(use_models && SEQ has model)   Moore sub-cell
#   kind 1: is_state && SEQ has model                                sequential model
#   kind 3: has file && !(use_models && has model)                   combinational sub-cell
#   kind 0: otherwise                                                combinational model
#
# Widths and the wide buses (measured over every netlist, 2026-12-09): registers and model
# quantities are <= 64 bits; the 384-bit coefficient tables cross instance and sub-cell
# boundaries as whole named values (KM_COEFF_MUX3's D input, KM_COEFF_GEN5/6's C/D outputs),
# so three mechanisms carry them without any BigInt or single-value intermediate:
#   * the mux model consumes only the selected wo-bit window (Python's (D >> sel*wo) & mask):
#     each window [k*wo, (k+1)*wo) of the pin's refs is pre-gathered as its own slot
#     (`aux_dslots`); a sel past the end reads 0, as the shift does past the end of the bus;
#   * a wide bare child input transfers run by run from the parent's netval into the packed
#     child-input limb buffer (CIEntry mode 3; `_split` never touches these - a comma pin is
#     only as wide as it has parts);
#   * a sub-cell's outputs copy straight from the child's netval into the parent's nets as
#     Compile-time Split CopySegs (wide-safe; a comma join maps each parent bit to its part's
#     child bit - Python's _join! sum equals this because overlapping joins are rejected and
#     disjoint OR equals sum).
# Only consumed quantities are gathered at all (into `ng` slots per instance index), so an
# unconsumed wide pin costs nothing.
#
# Guards - the plan's "fail loudly instead of silently truncating", made compile-time so they
# fire before any period runs:
#   * kind-0/1 output pins <= 64 bits (their scatter source is one UInt64 model result);
#   * every gathered/consumed scalar quantity <= 64 bits (a mux window <= wo <= 64);
#   * csa/cla operand width 1..63 (their SUM/CRY carry one extra bit);
#   * every required model role present on an input pin of the instance;
#   * a bare child input's parent pin width equals the child input's width; a comma pin's
#     joined fields are disjoint (overlapping fields would make Python's _join! sum carry,
#     which segment copying cannot reproduce);
#   * every segment/run stays inside its net's words; hierarchy acyclic and <= 16 deep.

const COMPCACHE = Dict{Tuple{String,Bool},Compiled}()

"""Compile a loaded Struct, caching by (path, use_models) like the port's sub-cell CACHE."""
function compile_fast(s::Struct; use_cache::Bool = true)
    key = (normpath(abspath(s.path)), s.use_models)
    if use_cache && haskey(COMPCACHE, key)
        return COMPCACHE[key]
    end
    c = _compile(s, String[normpath(abspath(s.path))], 0)
    if use_cache
        COMPCACHE[key] = c
    end
    return c
end

# NB: the ancestor stack is a Vector, not a Set: pop!(::Set) removes an arbitrary member, which
# corrupts the chain (false cycles); pop!(::Vector) is the LIFO undo of the matching push!.
function _get_sub(cs::Struct, ancestors::Vector{String}, depth::Int)
    cp = normpath(abspath(cs.path))
    cp in ancestors &&
        error("netlist hierarchy cycle at $cp; path=" * join(ancestors, " | ") * " > $cp")
    key = (cs.path, cs.use_models)
    if haskey(COMPCACHE, key)
        return COMPCACHE[key]
    end
    push!(ancestors, cp)
    # NB: `y = try ... finally end` (the try as an rvalue) - a catch-less try block with the
    # assignment as a statement scopes the body separately in Julia and loses the binding.
    c = try
        _compile(cs, ancestors, depth + 1)
    finally
        pop!(ancestors)
    end
    COMPCACHE[key] = c
    return c
end

# ---- bit-ref grouping ----------------------------------------------------------------------

"""Group `refs` (LSB first) into maximal runs of consecutive bits of one net (chunked to
<= 64 bits); emit one RunSpec per run/chunk plus one per constant ref. `dst` is the run's
position in the assembled value / the child input's bit position."""
function build_gather!(pruns::Vector{RunSpec}, refs::Vector{BitRef}, nid::Dict{String,Int},
                       net_off::Vector{Int}, net_nw::Vector{Int}, who::String)
    L = length(refs)
    j = 1
    while j <= L
        r0 = refs[j]
        dst = j - 1
        if r0.net == "1"
            push!(pruns, RunSpec(-1, 0, 0, 1, dst, UInt64(r0.bit)))
            j += 1
            continue
        end
        haskey(nid, r0.net) || error("$who: net $(r0.net) is not a declared net")
        net = nid[r0.net]
        b0 = r0.bit
        0 <= b0 < net_nw[net] * 64 || error("$who: bit $b0 of $(r0.net) outside its width")
        k = j
        while k < L && refs[k+1].net == r0.net && refs[k+1].bit == b0 + (k - j) + 1
            k += 1
        end
        # chunk the run at 64 bits; each chunk's source stays within two words of its net
        m = j
        while m <= k
            clen = min(64, k - m + 1)
            bm = refs[m].bit
            w = net_off[net] + (bm >> 6) + 1
            wl = net_off[net] + ((bm + clen - 1) >> 6) + 1
            wl <= net_off[net] + net_nw[net] || error("$who: run leaves the net's words")
            push!(pruns, RunSpec(net, w, bm & 63, clen, m - 1, zero(UInt64)))
            m += clen
        end
        j = k + 1
    end
    return nothing
end

"""Group `refs` into ScatterRuns (singleUInt64 sources, kinds 0/1). Segments whose target is
the pseudo-net "1" are dropped: the slow port writes them into a Dict key no reader ever sees."""
function build_scatter!(sruns::Vector{ScatterRun}, refs::Vector{BitRef}, nid::Dict{String,Int},
                        net_off::Vector{Int}, net_nw::Vector{Int}, who::String)
    L = length(refs)
    j = 1
    while j <= L
        r0 = refs[j]
        srcsh = j - 1
        if r0.net != "1"
            haskey(nid, r0.net) || error("$who: net $(r0.net) is not a declared net")
            net = nid[r0.net]
            b0 = r0.bit
            k = j
            while k < L && refs[k+1].net == r0.net && refs[k+1].bit == b0 + (k - j) + 1
                k += 1
            end
            len = k - j + 1
            w = net_off[net] + (b0 >> 6) + 1
            wlast = net_off[net] + ((b0 + len - 1) >> 6) + 1
            wlast <= net_off[net] + net_nw[net] || error("$who: run leaves the net's words")
            push!(sruns, ScatterRun(net, w, b0 & 63, len, srcsh))
            j = k + 1                    # past the run (was j += 1: an n-bit run became n overlapping runs)
        else
            j += 1
        end
    end
    return nothing
end

"""Mode-3 child-input transfer: group the wide bare pin's `refs` into runs (<= 64 bits each,
chunked), emitting the parent-side fetch RunSpec and the limb-buffer target together. Bit j of
the child input's value lands at limb `rel = lb + (j>>6)` bit `j&63` of the buffer."""
function build_ct!(ctruns::Vector{RunSpec}, ctdsts::Vector{LimbDst}, refs::Vector{BitRef},
                   nid::Dict{String,Int}, net_off::Vector{Int}, net_nw::Vector{Int},
                   lb::Int, who::String)
    L = length(refs)
    j = 1
    while j <= L
        r0 = refs[j]
        dst = j - 1
        if r0.net == "1"
            push!(ctruns, RunSpec(-1, 0, 0, 1, dst, UInt64(r0.bit)))
            push!(ctdsts, LimbDst(lb + (dst >> 6), dst & 63, 1))
            j += 1
            continue
        end
        haskey(nid, r0.net) || error("$who: net $(r0.net) is not a declared net")
        net = nid[r0.net]
        b0 = r0.bit
        0 <= b0 < net_nw[net] * 64 || error("$who: bit $b0 of $(r0.net) outside its width")
        k = j
        while k < L && refs[k+1].net == r0.net && refs[k+1].bit == b0 + (k - j) + 1
            k += 1
        end
        m = j
        while m <= k
            clen = min(64, k - m + 1)
            bm = refs[m].bit
            w = net_off[net] + (bm >> 6) + 1
            wl = net_off[net] + ((bm + clen - 1) >> 6) + 1
            wl <= net_off[net] + net_nw[net] || error("$who: run leaves the net's words")
            push!(ctruns, RunSpec(net, w, bm & 63, clen, m - 1, zero(UInt64)))
            push!(ctdsts, LimbDst(lb + ((m - 1) >> 6), (m - 1) & 63, clen))
            m += clen
        end
        j = k + 1
    end
    return nothing
end

"""Child net + child bit behind pin-value bit j (0-based): a plain pin (`ivs` empty) maps j
to bit j of child net `cid`; a comma join maps j into the unique disjoint field interval
(lo, hi_exclusive, child id), _split MSB first with part t sitting at bits L-t ..."""
@inline function seg_src(cid::Int, ivs::Vector{Tuple{Int,Int,Int}}, j::Int, who::String)
    if isempty(ivs)
        return cid, j
    end
    for iv in ivs
        iv[1] <= j < iv[2] && return iv[3], j - iv[1]
    end
    error("$who: joined output bit $j is not covered by its fields")
end

"""Sub-cell output path: turn the parent output pin's `refs` (LSB first) into CopySegs reading
the child's netval. Const-target refs are dropped as everywhere else."""
function build_sgs!(sgs::Vector{CopySeg}, refs::Vector{BitRef}, cc::Compiled, cid::Int,
                    ivs::Vector{Tuple{Int,Int,Int}}, who::String,
                    nid::Dict{String,Int}, net_off::Vector{Int}, net_nw::Vector{Int})
    L = length(refs)
    j = 1
    while j <= L
        r0 = refs[j]
        if r0.net == "1"
            j += 1
            continue
        end
        cid0, sb0 = seg_src(cid, ivs, j - 1, who)
        # extend while: same child net, consecutive child bits, consecutive parent bits.
        # The cap keeps len = k-j+1 <= 64: (k-j) < 63 stops at k = j+63, len 64 - one more
        # and the 65-bit segment would overflow copysg!'s two-word funnel (msk(65) = all-ones,
        # v >>> 64 = 0) and corrupt the bits across the word boundary.
        k = j
        while k < L && (k - j) < 63
            rk = refs[k+1]
            rk.net == "1" && break
            ck, sk = seg_src(cid, ivs, k, who)      # position k is 0-based -> ref k+1
            (ck == cid0 && sk == sb0 + (k - j + 1)) || break
            rk.net == refs[j].net && rk.bit == refs[j].bit + (k - j + 1) || break
            k += 1
        end
        len = k - j + 1                            # <= 64
        net = nid[refs[j].net]
        b0 = refs[j].bit
        cw = cc.net_off[cid0] + (sb0 >> 6) + 1
        w = net_off[net] + (b0 >> 6) + 1
        cw_need = ((sb0 & 63) + len > 64) ? (sb0 >> 6) + 2 : (sb0 >> 6) + 1
        cw_need <= cc.net_nw[cid0] ||
            error("$who: a $(len)-bit segment leaves child net $(cc.net_name[cid0])'s words")
        dw_need = ((b0 & 63) + len > 64) ? (b0 >> 6) + 2 : (b0 >> 6) + 1
        dw_need <= net_nw[net] ||
            error("$who: a $(len)-bit segment leaves net $(refs[j].net)'s words")
        push!(sgs, CopySeg(cw, sb0 & 63, w, b0 & 63, len))
        j = k + 1
    end
    return nothing
end

# ---- the compiler --------------------------------------------------------------------------

const IVS_EMPTY = Tuple{Int,Int,Int}[]      # read-only marker for "plain pin, no join fields"

function _compile(s::Struct, ancestors::Vector{String}, depth::Int)
    um = s.use_models
    who0 = s.name
    depth <= 16 || error("$who0: hierarchy deeper than 16 levels")

    # --- nets: sorted names, 1-based ids, 0-based word offsets ---
    names = sort(collect(keys(s.width)))
    nnet = length(names)
    nid = Dict(n => i for (i, n) in enumerate(names))
    net_w = [s.width[n] for n in names]
    net_nw = [cld(w, 64) for w in net_w]
    net_off = Vector{Int}(undef, nnet)
    off = 0
    for i in 1:nnet
        net_off[i] = off
        off += net_nw[i]
    end
    nword = off
    inputs = [nid[nm] for nm in s.inputs]
    in_limb = Vector{Int}(undef, length(inputs))
    acc = 0
    for (ci, net) in enumerate(inputs)
        in_limb[ci] = acc
        acc += net_nw[net]
    end
    in_limb_n = acc
    # child-input limb buffer layout: one region per own input net, in Struct order
    clin_lim = Vector{Int}(undef, length(inputs))
    clim = 0
    for (ci, net) in enumerate(inputs)
        clin_lim[ci] = clim
        clim += net_nw[net]
    end
    clim_n = clim
    mainclk = falses(nnet)
    midclk = falses(nnet)
    for nm in s.mainclk
        haskey(nid, nm) && (mainclk[nid[nm]] = true)
    end
    for nm in s.midclk
        haskey(nid, nm) && (midclk[nid[nm]] = true)
    end

    # --- instances ---
    insts = InstC[]
    subs = Compiled[]
    subidx = Dict{String,Int}()          # child path -> position in subs
    sizehint!(insts, length(s.insts))

    for it in s.insts
        b = it.b
        bname = b["name"]::String
        cname = b["cell"]::String
        celldef = s.y["cells"][cname]::Dict
        m = get(celldef, "model", "")::String
        is_state = get(celldef, "state", false)
        has_file = haskey(celldef, "file")
        has_seqm = haskey(SEQ, m)                      # raw, as the port tests it
        kind = if is_state && has_file && !(um && has_seqm)
                    2
                 elseif is_state && has_seqm
                    1
                 elseif has_file && !(um && haskey(celldef, "model"))
                    3
                 else
                    0
                 end
        who = "$who0:$bname.$cname"

        pin_names = sort(collect(keys(it.pins)))
        wmap = Dict(pn => it.pins[pn][1] for pn in pin_names)          # all pins, name -> width
        in_pins = String[pn for pn in pin_names if it.pins[pn][2] == "in"]
        out_pins = String[pn for pn in pin_names if it.pins[pn][2] == "out"]
        nin = length(in_pins)
        nout = length(out_pins)
        imap = Dict(pn => i for (i, pn) in enumerate(in_pins))         # 1-based pin ordinal
        n = it.n

        # --- gather slots: only consumed scalars, each <= 64 bits; specs are 1-based
        # inclusive ref ranges [lo:hi] of the pin's per-index chunk ---
        specs = Tuple{String,Int,Int}[]
        gpos = fill(-1, nin)                   # pin ordinal -> slot (1-based), -1 not gathered
        pinslot = Dict{String,Int}()           # pin name -> slot (dedup)
        function add_pin_slot(pn::String, why::String)
            haskey(pinslot, pn) && return pinslot[pn]
            wmap[pn] <= 64 || error("$who: $why pin $pn wider than 64 bits")
            push!(specs, (pn, 1, wmap[pn]))
            gpos[imap[pn]] = length(specs)
            pinslot[pn] = length(specs)
            return length(specs)
        end
        function add_window(pn::String, k::Int, wo::Int)
            wd = wmap[pn]
            push!(specs, (pn, k * wo + 1, min((k + 1) * wo, wd)))
            return length(specs)
        end

        # --- scatter plan (kinds 0/1): block id = i*nout + poo; kinds 2/3 leave every block
        # empty (all sentinels 1 -> the range [1:0]), their outputs are CopySeg segments ---
        sp_off = fill(1, nout * n + 1)
        sruns = ScatterRun[]
        oid = 1
        if kind == 0 || kind == 1
            for i in 0:n-1
                for (poo, pn) in enumerate(out_pins)
                    sp_off[oid] = length(sruns) + 1
                    build_scatter!(sruns, it.con[pn][i+1], nid, net_off, net_nw, "$who.$pn[$i]")
                    oid += 1
                end
            end
        end
        sp_off[oid] = length(sruns) + 1

        # --- defaults for the kind-specific fields ---
        mid = 0
        child = 0
        wA = get(wmap, "A", 0); wQP = get(wmap, "QP", 0)
        wIN_ = get(wmap, "IN_", 0); wo = 0
        inslot = Int[]; outslot = Int[]; oposlot = fill(0, nout)
        aux_dslots = Int[]
        cins = CIEntry[]; ct_off = Int[]; ctruns = RunSpec[]; ctdsts = LimbDst[]
        sg_off = Int[]; sgs = CopySeg[]
        hasck = false; clkpin = -1; clrp = -1; ldp = [-1, -1]; d0p = -1
        nslot = Int[]; cknet = fill(-1, n); is_mid = false
        reg0 = 0; cp0 = -1; dp0 = -1

        if kind == 0
            for pn in out_pins
                wmap[pn] <= 64 || error("$who: output pin $pn wider than 64 bits")
            end
            mid = comb_mid(m)
            mid != 0 || error("$who: model '$m' is not one of the fast models")
            if m == "mux"
                sel = haskey(imap, "S") ? "S" :
                      (haskey(imap, "SL") ? "SL" : error("$who: mux has neither an S nor an SL pin"))
                inslot = [add_pin_slot(sel, "mux select")]
                wo = haskey(wmap, "OUT") ? wmap["OUT"] : wmap["O"]
                1 <= wo <= 64 || error("$who: mux window width $wo outside 1..64")
                aux = Int[]
                if haskey(imap, "D")                       # bus form: windows of the D pin
                    k = 0
                    while k * wo < wmap["D"]
                        push!(aux, add_window("D", k, wo))
                        k += 1
                    end
                else                                       # per-entry form: the D[k] pins
                    dk = Tuple{Int,String}[]
                    for pn in pin_names
                        mm = match(r"^D\[(\d+)\]$", pn)
                        mm === nothing || haskey(imap, pn) || continue
                        push!(dk, (parse(Int, mm.captures[1]), pn))
                    end
                    isempty(dk) && error("$who: mux has no data pins")
                    sort!(dk)
                    [dk[t][1] == t - 1 for t in 1:length(dk)] ||
                        error("$who: mux D[k] pins are not contiguous from 0")
                    for (_, pn) in dk
                        push!(aux, add_pin_slot(pn, "mux data"))
                    end
                end
                aux_dslots = aux
            elseif m == "inc"                      # _inc: the carry-in pin is CI or INC (p.get default 0)
                ci = haskey(imap, "CI") ? add_pin_slot("CI", "inc carry in") :
                     (haskey(imap, "INC") ? add_pin_slot("INC", "inc carry in") : 0)
                inslot = [add_pin_slot("A", "inc A"), ci]
            elseif m == "rec"                      # a recorder without state: true: BS (p.get default 0)
                inslot = [haskey(imap, "BS") ? add_pin_slot("BS", "rec bus") : 0]
            elseif m == "lut"                      # _lut: inputs in the cell's `inputs` order, tables in aux
                inslot = [add_pin_slot(String(x), "lut input") for x in celldef["inputs"]]
                length(inslot) <= 5 || error("$who: lut with more than 5 inputs")
            elseif m == "se2diff"
                haskey(imap, "IN") || error("$who: se2diff has no IN pin")
                en = haskey(imap, "ENBL") ? add_pin_slot("ENBL", "se2diff enable") :
                     (haskey(imap, "E") ? add_pin_slot("E", "se2diff enable") : -1)  # const 1
                inslot = [add_pin_slot("IN", "se2diff input"), en]
            else
                inslot = Int[]
                for r in R_IN[m]
                    haskey(imap, r) || error("$who: model $m role $r has no input pin")
                    push!(inslot, add_pin_slot(r, "model $m role $r"))
                end
            end
            # output roles -> ov slots; rec writes only the pins that exist
            roles = R_OUT[m]
            if m == "lut"                          # the outputs the table names, their tables in aux
                roles = sort(String[String(k) for k in keys(celldef["table"])])
                aux_dslots = Int[Int(celldef["table"][r]) for r in roles]
            end
            outslot = collect(1:length(roles))
            if m == "rec"
                outslot = [haskey(wmap, r) ? k : 0 for (k, r) in enumerate(roles)]
            end
            # every output pin must be produced by the model (the port's put! would KeyError)
            roleof = Dict(r => k for (k, r) in enumerate(roles))
            for (poo, pn) in enumerate(out_pins)
                haskey(roleof, pn) ||
                    error("$who: output pin $pn is not produced by model $m ($roles)")
                oposlot[poo] = roleof[pn]
            end
            if m in ("csa_a3", "csa_a2s1", "csa_a2s1e", "cla", "inc")
                1 <= wA <= 63 || error("$who: model $m needs a 1..63-bit A pin (got $wA)")
            end
        elseif kind == 1
            for pn in out_pins
                wmap[pn] <= 64 || error("$who: output pin $pn wider than 64 bits")
            end
            mid = seq_mid(m)                    # the SEQ space, not the comb one (nine names collide)
            mid != 0 || error("$who: sequential model '$m' is not one of the fast models")
            outslot = collect(1:length(RS_OUT[m]))
            roleof1 = Dict(r => k for (k, r) in enumerate(RS_OUT[m]))
            for (poo, pn) in enumerate(out_pins)
                haskey(roleof1, pn) ||
                    error("$who: output pin $pn is not produced by SEQ $m ($(RS_OUT[m]))")
                oposlot[poo] = roleof1[pn]
            end
            opt = get(RS_OPT, m, Set{String}())
            nslot = Int[]
            for r in RS_NXT[m]
                if haskey(imap, r)
                    push!(nslot, add_pin_slot(r, "SEQ $m role $r"))
                elseif r == "LI" && haskey(imap, "D")       # tdr: TLDR_6X2 calls LI D
                    push!(nslot, add_pin_slot("D", "SEQ $m role $r"))
                elseif r in opt
                    push!(nslot, 0)                         # the constant 0 (Python's get default)
                else
                    error("$who: SEQ $m role $r has no input pin")
                end
            end
            ckname = get(RS_CLOCK, m, "CLK")
            if haskey(imap, ckname)
                hasck = true
                clkpin = add_pin_slot(ckname, "clock")
                for i in 0:n-1
                    r1 = it.con[ckname][i+1][1]
                    r1.net == "1" && error("$who: clock pin tied to a constant")
                    cknet[i+1] = nid[r1.net]
                end
                is_mid = midclk[cknet[1]]
            end
            clrname = get(RS_CLR, m, "")
            clrp = (clrname != "" && haskey(imap, clrname)) ? add_pin_slot(clrname, "clear") : -1
            ld = get(RS_ALOAD, m, nothing)
            if ld !== nothing
                ldp[1] = haskey(imap, ld[1]) ? add_pin_slot(ld[1], "async load sense") : -1
                ldp[2] = haskey(imap, ld[2]) ? add_pin_slot(ld[2], "async load value") : -1
            end
            d0n = get(RS_D0, m, nothing)
            d0p = (d0n !== nothing && haskey(imap, d0n)) ? add_pin_slot(d0n, "power-up D0") : -1
            wQP = get(wmap, "QP", 0)
        else
            # kinds 2 and 3: the child interface
            cs = subcell(s, cname)
            cc = _get_sub(cs, ancestors, depth)
            key = normpath(abspath(cs.path))
            if !haskey(subidx, key)
                push!(subs, cc)
                subidx[key] = length(subs)
            end
            child = subidx[key]
            cmap = Dict(cc.net_name[j] => j for j in 1:cc.nnet)
            nci = length(cc.inputs)
            # child inputs: bare parent pin wins, then a comma split (_split), else constant 0
            cins = CIEntry[]
            for cin in cc.inputs
                cnm = cc.net_name[cin]
                if haskey(imap, cnm)
                    cw = cc.net_w[cin]
                    wmap[cnm] == cw ||
                        error("$who: pin $cnm width $(wmap[cnm]) != child input width $cw")
                    if cw <= 64
                        push!(cins, CIEntry(1, add_pin_slot(cnm, "child input $cnm"), 0))
                    else
                        push!(cins, CIEntry(3, 0, 0))       # wide: direct transfer, built below
                    end
                else
                    hit = false
                    for pn in in_pins
                        occursin(',', pn) || continue
                        parts = split(pn, ',')
                        t = findfirst(==(cnm), parts)
                        if t !== nothing
                            push!(cins, CIEntry(2, add_pin_slot(pn, "comma pin $pn"), length(parts) - t))
                            hit = true
                            break
                        end
                    end
                    hit || push!(cins, CIEntry(0, 0, 0))
                end
            end
            # mode-3 transfers per (index, child input): block id = i*nci + ci
            ct_off = fill(1, nci * n + 1)
            ctoid = 1
            for i in 0:n-1
                for ci in 1:nci
                    ct_off[ctoid] = length(ctruns) + 1
                    if cins[ci].mode == 3
                        cnm = cc.net_name[cc.inputs[ci]]
                        build_ct!(ctruns, ctdsts, it.con[cnm][i+1], nid, net_off, net_nw,
                                  cc.clin_lim[ci], "$who.$cnm[$i]")
                    end
                    ctoid += 1
                end
            end
            ct_off[ctoid] = length(ctruns) + 1
            # outputs: CopySegs from the child's netval; block id = i*nout + poo
            # the join field intervals (MSB first, as _split/_join): part t sits at L-t
            sg_off = fill(1, nout * n + 1)
            sgoid = 1
            for i in 0:n-1
                for (poo, pn) in enumerate(out_pins)
                    sg_off[sgoid] = length(sgs) + 1
                    if occursin(',', pn)
                        parts = split(pn, ',')
                        L = length(parts)
                        ivs = Tuple{Int,Int,Int}[]            # (lo, hi_exclusive, child id)
                        for (t, qn) in enumerate(parts)
                            haskey(cmap, qn) || error("$who: joined output $qn is not a child net")
                            sh = L - t
                            push!(ivs, (sh, sh + cc.net_w[cmap[qn]], cmap[qn]))
                        end
                        sort!(ivs)
                        for t in 2:length(ivs)
                            ivs[t-1][2] <= ivs[t][1] ||
                                error("$who: comma pin $pn joins overlapping fields (OR != Python's sum)")
                        end
                        build_sgs!(sgs, it.con[pn][i+1], cc, 0, ivs, "$who.$pn[$i]",
                                   nid, net_off, net_nw)
                    else
                        haskey(cmap, pn) || error("$who: output pin $pn is not a child net")
                        cid = cmap[pn]
                        wmap[pn] == cc.net_w[cid] ||
                            error("$who: output pin $pn width $(wmap[pn]) != child net width $(cc.net_w[cid])")
                        build_sgs!(sgs, it.con[pn][i+1], cc, cid, IVS_EMPTY, "$who.$pn[$i]",
                                   nid, net_off, net_nw)
                    end
                    sgoid += 1
                end
            end
            sg_off[sgoid] = length(sgs) + 1
        end

        # --- gather blocks over the slots: block id = i*ng + (slot-1) ---
        ng = length(specs)
        gp_off = Vector{Int}(undef, ng * n + 1)
        pruns = RunSpec[]
        oid = 1
        for i in 0:n-1
            for (pn, lo, hi) in specs
                gp_off[oid] = length(pruns) + 1
                build_gather!(pruns, it.con[pn][i+1][lo:hi], nid, net_off, net_nw,
                             "$who.$pn[$i]")
                oid += 1
            end
        end
        gp_off[oid] = length(pruns) + 1

        push!(insts, InstC(; name = bname, cell = cname, n = n, kind = kind, mid = mid,
                           child = child,
                           pins = [PinC(pn, it.pins[pn][2] == "in" ? 0 : 1, wmap[pn]) for pn in pin_names],
                           nin = nin, ng = ng, gpos = gpos, nout = nout,
                           wids = (wA, wQP, wIN_, wo),
                           inslot = inslot, outslot = outslot, oposlot = oposlot,
                           aux_dslots = aux_dslots, gp_off = gp_off, pruns = pruns,
                           sp_off = sp_off, sruns = sruns, cins = cins,
                           ct_off = ct_off, ctruns = ctruns, ctdsts = ctdsts,
                           sg_off = sg_off, sgs = sgs,
                           hasck = hasck, clkpin = clkpin, clrp = clrp, ldp = ldp, d0p = d0p,
                           nslot = nslot, cknet = cknet, is_mid = is_mid,
                           reg0 = reg0, cp0 = cp0, dp0 = dp0))
    end

    # --- state layout walk (Julia 1-based state vectors; index 1 of every subtree is the
    # "produced last step" flag standing in for Python's absent-vs-empty state dict) ---
    slot = 2
    nreg = 0
    fz_cprev = 0
    fz_dprev = 0
    for ic in insts
        if ic.kind == 1
            ic.reg0 = slot
            slot += ic.n
            nreg += ic.n
        end
    end
    for ic in insts
        if ic.kind == 1 && ic.hasck
            ic.cp0 = slot
            slot += ic.n
            fz_cprev += ic.n
        end
    end
    for ic in insts
        if ic.kind == 1 && ic.hasck
            ic.dp0 = slot
            slot += ic.n * ic.ng
            fz_dprev += ic.n * ic.ng
        end
    end
    for ic in insts
        if ic.kind == 2 || ic.kind == 3
            ic.reg0 = slot
            slot += ic.n * subs[ic.child].st_total
        end
    end
    st_total = slot

    seq_insts = [i for (i, ic) in enumerate(insts) if ic.kind == 1]
    moore_insts = [i for (i, ic) in enumerate(insts) if ic.kind == 2]
    comb_insts = [i for (i, ic) in enumerate(insts) if ic.kind == 0 || ic.kind == 3]
    maxpin = max(1, maximum(ic.ng for ic in insts; init = 0))
    maxout = max(1, maximum(max(ic.nout, length(ic.outslot)) for ic in insts; init = 0))   # a model may write more roles than the symbol has pins
    maxtmp = maximum(subs[ic.child].clim_n for ic in insts if ic.kind == 2 || ic.kind == 3; init = 0) + 1

    return Compiled(; name = s.name, path = s.path, use_models = um, nnet = nnet,
                    net_name = names, net_w = net_w, net_off = net_off, net_nw = net_nw,
                    nword = nword, inputs = inputs, in_limb = in_limb, in_limb_n = in_limb_n,
                    mainclk = mainclk, midclk = midclk, insts = insts,
                    seq_insts = seq_insts, moore_insts = moore_insts, comb_insts = comb_insts,
                    subs = subs, nreg = nreg, maxpin = maxpin, maxout = maxout, maxtmp = maxtmp,
                    clin_lim = clin_lim, clim_n = clim_n, ninp = length(inputs),
                    st_total = st_total,
                    fz_forced = nreg, fz_cprev = fz_cprev, fz_dprev = fz_dprev)
end

"""Feature summary of a compiled netlist (dev verification and representative selection)."""
function fast_features(c::Compiled)
    kinds = zeros(Int, 4)
    for ic in c.insts
        kinds[ic.kind + 1] += 1
    end
    ntab = count(w -> w > 64, c.net_w)
    nwide = maximum(c.net_w; init = 0)
    return (name = c.name, nnet = c.nnet, ninst = length(c.insts), widest = nwide,
            n_tables = ntab, kind_counts = kinds, nreg = c.nreg, nsubs = length(c.subs),
            st_total = c.st_total)
end