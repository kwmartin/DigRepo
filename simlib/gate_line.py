#!/usr/bin/env python3
"""The gate timing and power table (docs/StaticAnalysis_101.md section 2): the
leakage of every input state, and one entry per input transition.

    vy gate_line.py std28 NAND2_2X1 A=1          # A rising, B held
    vy gate_line.py std28 NAND2_2X1 A=2 B=2      # both falling
    vy gate_line.py std28 NAND2_2X1 --all        # every transition
    vy gate_line.py std28 --table                # --all for every cell in table_cells
    vy gate_line.py std28 NAND2_2X1 A=1 --no-run # write the decks only

Each input is given its code: 0 no change (the default), 1 rising, 2 falling.
An input left at 0 is held; every setting of the held inputs gets its own deck,
and is its own transition: the table's `transitions`, keyed by the inputs'
levels before and after ('1 0 1 -> 1 1 1'), switching or not
(docs/Power_Estimation.md section 7). The slowest transition of each code, for
static timing, is derived from them (lib/gate_table.slowest_per_code).
C0..C2 have the leakage removed: the start state's leakage power before the
edge, the end state's after it.

Inputs: TechCal/<tech>/tech.yml, TechCal/<tech>/tech_constants.yml (from
tech_calibrate.py) and TechCal/gate_line.yml. Writes into TechCal/<tech>/gates/:
  <cell>.spice                  xschem's netlist of the cell
  <cell>_leakage.sp             an op per input state: the leakage powers
  <cell>_<A1_Bh1...>.sp         one deck per setting of the held inputs
  *.log                         ngspice's output
Every deck runs directly: cd TechCal/<tech>/gates && ngspice -b <deck>.
The results go into TechCal/<tech>/gate_table.yml.
"""

import run_watch
run_watch.install()      # reports repeated reads and slow steps: docs/run_watch.md
import argparse
import datetime
import itertools
import re
import subprocess
import sys
from pathlib import Path
from lib.folders import local
from string import Template

import yaml

from tech_calibrate import si
from lib import gate_table

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)

SIMLIB = Path(__file__).resolve().parent
TECHCAL = SIMLIB / "TechCal"
SETTINGS = yaml.safe_load((TECHCAL / "gate_line.yml").read_text())
IDL_SOURCE = "TST_INVRTR_subckts.spice"   # tech_calibrate.py's copy of IDL_INV1

DRIVER = """XDRV_$pin N_$pin $pin VDDI VSS $idl IR='IRP' IF='IFP' k=$k
VDRV_$pin N_$pin 0 $source"""
SIM = """
* ---- sim $n: $load_name
$alter
save $saves
tran $tran_step $period
$meas
* the energy dissipated in the gate's transistors: |ids x vds| of each
let pdiss = 0 * time
$pdiss
meas tran ediss INTEG pdiss FROM=0 TO=$period
* a sane solution: the number of transistors with |vds| above the limit
let vbad = 0 * time
$vbad
meas tran nbad MAX vbad
* less the leakage: the start state's before the edge, the end state's after it
let c = 2 * (ediss - $eleak) / $vdd^2
* the energy into the gate through all its terminals (VSS is at 0 V)
let pin = $vdd * -i(vvdd)
$pin
meas tran ein INTEG pin FROM=0 TO=$period
echo "sim $n ($load_name, CL = $cl):$echo_dly  C = $$&c  (E dissipated $$&ediss J, leakage $eleak J, E in $$&ein J)"
$results
echo "RESULT $n c - $$&c"
echo "RESULT $n ediss - $$&ediss"
echo "RESULT $n ein - $$&ein"
echo "RESULT $n nbad - $$&nbad\""""
STATE = """
* ---- state $pins = $key
$alter
reset
op
let pleak = 0
$pdiss
let vbad = 0
$vbad
echo "state $pins = $key: leakage $$&pleak W"
echo "RESULT 0 leak $tag $$&pleak"
echo "RESULT 0 nbad $tag $$&vbad\""""
MEAS_IN = "meas tran tin_$p WHEN v($p)=$thr CROSS=1"
MEAS_OUT = """meas tran tout_$p WHEN v($p)=$thr CROSS=LAST
meas tran v0_$p FIND v($p) AT=0
meas tran v1_$p FIND v($p) AT=$period
let dly_$p = tout_$p - tin"""
RESULT_OUT = """echo "RESULT $n dly $pin $$&dly_$p"
echo "RESULT $n v0 $pin $$&v0_$p"
echo "RESULT $n v1 $pin $$&v1_$p\""""
# abs: the model reports ids and vds in opposite senses for a device whose netlist
# drain is its source in use (a PMOS with its drain on VDD), and a channel always
# dissipates
PDISS = "let $v = $v + $m * abs(@$d[ids] * @$d[vds])"   # m: device_mults()
VBAD = "let vbad = vbad + (abs(@$d[vds]) gt $lim)"
PIN_IN = "let pin = pin + v($p) * -@b.xdrv_$p.blim[i]"
PIN_OUT = "let pin = pin + v($p) * -@c.cl_$p[i]"
EARLIER = """if tin_$p < tin
  let tin = tin_$p
end"""
LEAK_COMMENT = "*           state $pins = $key  $p nW  for $t"


def subckts(text):
    """{NAME: (ports, body lines, default parameters)} of the .subckt blocks
    in text (xschem's "VDD,VSS" port label is two ports)."""
    out, cur = {}, None
    for l in text.splitlines():
        t = l.split()
        if not t or l.startswith("*"):
            continue
        if t[0].lower() == ".subckt":
            cur = t[1].upper()
            out[cur] = ([q for p in t[2:] if "=" not in p for q in p.split(",")], [],
                        " ".join(p for p in t[2:] if "=" in p))
        elif t[0].lower() == ".ends":
            cur = None
        elif cur:
            out[cur][1].append(l)
    return out


def instance(line):
    """(nodes, subckt, multiplicity) of an X line."""
    t = line.split()
    nodes = [x for x in t[1:] if "=" not in x]
    m = re.search(r"\bm=([0-9.]+)", line, re.I)
    return nodes[:-1], nodes[-1].upper(), float(m.group(1)) if m else 1.0


def width(subs, name, net):
    """Total transistor gate width on net inside subckt name, through the
    hierarchy, in units of F1 (W='F1*12' is 12)."""
    name = name.upper()   # subckts() keys are upper case (SE2DIFFb_1X2)
    w = 0.0
    for l in subs[name][1]:
        t = l.split()
        if t[0][0] in "NnMm" and len(t) > 5 and t[2].upper() == net.upper():
            m = re.search(r"\bW='?F1\*([0-9.]+)", l)
            if m is None:
                sys.exit(f"{name}: no W='F1*n' on {t[0]}")
            # W is one finger's width; NF fingers are netlisted as m copies (designer, 2026-11-20)
            mult_m = re.search(r"\bm=([0-9.]+)", l)
            fingers = re.search(r"\bNF=([0-9.]+)", l)
            w += float(m.group(1)) * (float(mult_m.group(1)) if mult_m else 1.0) \
                * (float(fingers.group(1)) if fingers else 1.0)
        elif t[0][0] in "Xx":
            nodes, sub, mult = instance(l)
            if sub in subs:
                w += mult * sum(width(subs, sub, p) for p, n in zip(subs[sub][0], nodes)
                                if n.upper() == net.upper())
    return w


def drive_width(subs, name, net, tied=None):
    """Total gate width (W x NF x m, units of F1) of the transistors whose drain
    or source is on net inside subckt name, through the hierarchy, leaving out
    those whose gate is tied to a supply (always off: INV1_1X1's XTARY2): for an
    output, the input width of the inverter that drives it (BUF80_1X1's OUT:
    4 x INV20_1X1 = 2160). tied: the nets of subckt name on a supply."""
    name = name.upper()
    tied = {s.upper() for s in SETTINGS["supplies"]} if tied is None else tied
    w = 0.0
    for l in subs[name][1]:
        t = l.split()
        if t[0][0] in "NnMm" and len(t) > 5 and net.upper() in (t[1].upper(), t[3].upper()) \
                and t[2].upper() not in tied:
            m = re.search(r"\bW='?F1\*([0-9.]+)", l)
            if m is None:
                sys.exit(f"{name}: no W='F1*n' on {t[0]}")
            mult_m = re.search(r"\bm=([0-9.]+)", l)
            fingers = re.search(r"\bNF=([0-9.]+)", l)
            w += float(m.group(1)) * (float(mult_m.group(1)) if mult_m else 1.0) \
                * (float(fingers.group(1)) if fingers else 1.0)
        elif t[0][0] in "Xx":
            nodes, sub, mult = instance(l)
            if sub in subs:
                sub_tied = {p.upper() for p, n in zip(subs[sub][0], nodes) if n.upper() in tied}
                w += mult * sum(drive_width(subs, sub, p, sub_tied)
                                for p, n in zip(subs[sub][0], nodes) if n.upper() == net.upper())
    return w


def cell_loads(subs, cell, outputs):
    """(load widths, load names) of a cell's simulations: the common
    load_widths, or for the scaled_loads groups (inverters, buffers) 0, 2, 4,
    8 x the input width of the inverter that drives the output (designer,
    2026-12-08: the loads grow with the output inverter's size)."""
    s = SETTINGS
    sc = s.get("scaled_loads") or {}
    if cell not in {c for g in sc.get("groups", []) for c in s["table_cells"].get(g, [])}:
        return list(s["load_widths"]), list(s["load_names"])
    if len(outputs) != 1:
        sys.exit(f"{cell}: scaled loads need one output, not {' '.join(outputs)}")
    w = drive_width(subs, cell, outputs[0])
    if not w:
        sys.exit(f"{cell}: no transistor drives {outputs[0]}")
    # the common loads too, so that values there (sta_margin.py's DLY1 at c_w x 54)
    # stay measured, not interpolated (a straight line from 0 to 2 x is 7 % low
    # for INV2_1X1's delay at width 54)
    names = dict(zip(s["load_widths"], s["load_names"]))
    for k in sc["multiples"]:
        names.setdefault(k * w, setTmplt("$k x output inverter input ($w)",
                                         {"k": f"{k:g}", "w": f"{w:g}"}))
    lw = sorted(names)
    return lw, [names[x] for x in lw]


def device_mults(subs, name, path):
    """(ngspice path, m) of every transistor in subckt name, instance path
    (n.xdut.xtary_0.nmn2); brackets are replaced as in subckt_text. m is the
    transistor's parallel multiplier: ngspice's @dev[ids] is the current of ONE
    of the m devices (2026-12-08: NMOS at Vgs = Vds = 0.8 V, m=4: @ids 1.2627e-4 A,
    supply 5.0508e-4 A), so a dissipation sum must multiply by m. NF is not
    needed: @ids already includes the fingers (NF=4: @ids = supply current)."""
    name = name.upper()
    out = []
    for l in subs[name][1]:
        t = l.split()
        inst = clean(t[0]).lower()
        if t[0][0] in "NnMm" and len(t) > 5:
            mult = re.search(r"\bm=([0-9.]+)", l)
            out.append((setTmplt("$k.$p.$i", {"k": inst[0], "p": path, "i": inst}),
                        float(mult.group(1)) if mult else 1.0))
        elif t[0][0] in "Xx" and instance(l)[1] in subs:
            if instance(l)[2] != 1:
                sys.exit(f"{name}: {t[0]} has m != 1; its dissipation is not handled")
            out += device_mults(subs, instance(l)[1], setTmplt("$p.$i", {"p": path, "i": inst}))
    return out


def devices(subs, name, path):
    """ngspice paths of every transistor in subckt name (device_mults without m)."""
    return [d for d, _ in device_mults(subs, name, path)]


def clean(inst):
    """xschem's XTARY[0] -> XTARY_0: ngspice's @device[param] can't parse the brackets."""
    return re.sub(r"\[(\d+)\]", r"_\1", inst)


def needed(subs, name, seen=None):
    """name and every subckt it instantiates, callees first."""
    name = name.upper()
    seen = [] if seen is None else seen
    for l in subs[name][1]:
        if l[0] in "Xx" and instance(l)[1] in subs and instance(l)[1] not in seen:
            needed(subs, instance(l)[1], seen)
    if name not in seen:
        seen.append(name)
    return seen


def subckt_text(subs, names):
    return "\n".join(setTmplt(".subckt $n $p $d\n$b\n.ends", {
        "n": n, "p": " ".join(subs[n][0]), "d": subs[n][2],
        "b": "\n".join(re.sub(r"^\S+", lambda m: clean(m.group(0)), l) for l in subs[n][1])})
        for n in names)


def cell_netlist(cfg, cell, ddir):
    """(ports, inputs, outputs, subckts) of the cell, from xschem's netlist."""
    lib = local(cfg["cell_library"]).resolve()
    sch = next((lib / d / "sch" / f"{cell}.sch" for d in cfg["cell_dirs"]
                if (lib / d / "sch" / f"{cell}.sch").exists()), None)
    if sch is None:
        sys.exit(f"{cell}: no schematic in {lib}/{{{','.join(cfg['cell_dirs'])}}}/sch")
    out = ddir / f"{cell}.spice"
    # xschem's exit status is nonzero even on success: test for the netlist
    p = subprocess.run(["xschem", "-q", "-x", "-n", "-s", "-o", str(ddir), sch.name],
                       cwd=sch.parent, capture_output=True, text=True, timeout=120)
    if not out.exists() or out.stat().st_mtime < sch.stat().st_mtime:
        sys.exit(f"xschem did not netlist {sch}:\n{p.stdout}{p.stderr}")
    text = out.read_text()
    head = re.search(r"^\*\*\.subckt (\S+) (.*)$", text, re.M)
    body = text[head.end():text.index("**.ends")]
    ports = head.group(2).replace(",", " ").split()
    pins = lambda kind: [q for m in re.finditer(rf"^\*\.{kind} (\S+)", body, re.M)
                         for q in m.group(1).split(",")]
    inputs = [q for q in pins("ipin") if q not in SETTINGS["supplies"]]
    subs = subckts(text.replace("**.subckt", ".subckt").replace("**.ends", ".ends"))
    return sch, ports, inputs, pins("opin"), subs


def levels(code, hold):
    return {0: (hold, hold), 1: (0, 1), 2: (1, 0)}[code]


def pin_levels(codes, holds, comp):
    """{pin: (level before, level after)} of every input pin; a complementary
    pin (comp: {pin: true pin}) is the inverse of its true pin."""
    lv = {p: levels(c, holds.get(p)) for p, c in codes.items()}
    lv.update({c: (1 - lv[t][0], 1 - lv[t][1]) for c, t in comp.items()})
    return lv


def valid_state(cell, st):
    """False for an input state the cell must never see: the pins listed for it
    under `one_hot` (TechCal/gate_line.yml) are not exactly one high. A pass-gate
    multiplexer with two selects on shorts two data inputs together; with none
    on, its output floats."""
    pins = (SETTINGS.get("one_hot") or {}).get(cell)
    return not pins or sum(st[p] for p in pins) == 1


def state_key(lv):
    """{A: 0, B: 1} -> '0 1' (the table's key for an input state)."""
    return " ".join(str(v) for v in lv.values())


def safe(p):
    """A pin's name as a deck node and vector name: ngspice reads D[0] in a vector
    or device name as an index, so bus bits become D_0 (2026-12-08, KM_MX_4X1).
    The DUT is connected by position, so its nodes can take these names."""
    return p.replace("[", "_").replace("]", "")


def common_dict(cfg, tc, cell, sch, ports, inputs, subs, idl, widths, deck):
    """The parts of a deck the leakage and line decks share."""
    s = SETTINGS
    k = lambda p: f"{s['idl_k_ref'] * widths[p] / s['idl_ref_width']:.4g}"
    return {
        "cell": cell, "technology": cfg["technology"], "date": datetime.date.today().isoformat(),
        "deck_dir": s["deck_dir"], "deck": deck,
        "ir": f"{tc['IR_A']:.5g}", "i_f": f"{tc['IF_A']:.5g}",
        "options": " ".join([cfg["options"], s.get("deck_options", "")]).strip(),
        "temp_c": cfg["temp_c"],
        "model_includes": "\n".join(setTmplt(".include $m", {"m": m}) for m in cfg["models"]),
        "param_lines": "\n".join(setTmplt("+ $k=$v", {"k": k, "v": v})
                                 for k, v in cfg["params"].items() if k != "VDD"),
        "vdd": cfg["vdd"],
        "idl_source": f"TechCal/{cfg['technology']}/{IDL_SOURCE}",
        "idl_subckts": idl,
        "schematic": str(sch),
        "gate_subckts": subckt_text(subs, needed(subs, cell)),
        "dut_nodes": " ".join(safe(p) for p in ports),
        "osdi": cfg["osdi"],
        "driver": lambda p, source: setTmplt(DRIVER, {"pin": safe(p), "idl": s["idl_cell"],
                                                      "k": k(p), "source": source}),
        "pdiss": lambda v: "\n".join(setTmplt(PDISS, {"v": v, "d": d, "m": f"{m:g}"})
                                     for d, m in device_mults(subs, cell, "xdut")),
        "vbad": "\n".join(setTmplt(VBAD, {"d": d, "lim": f"{s['vds_limit'] * float(cfg['vdd']):g}"})
                           for d in devices(subs, cell, "xdut")),
    }


def leak_dict(cfg, com, inputs, comp):
    """The leakage deck: an op per state of the independent inputs."""
    vdd = float(cfg["vdd"])
    lo = lambda p: safe(p).lower()
    indep = [p for p in inputs if p not in comp]
    states = []
    for st in itertools.product((0, 1), repeat=len(indep)):
        st = dict(zip(indep, st))
        if not valid_state(com["cell"], st):
            continue
        lv = {p: v[0] for p, v in pin_levels(dict.fromkeys(indep, 0), st, comp).items()}
        states.append(setTmplt(STATE, {
            "pins": " ".join(indep), "key": state_key(st), "tag": state_key(st).replace(" ", "_"),
            # the IDL inverts: its input is the complement of the level wanted
            "alter": "\n".join(setTmplt("alterparam vd_$p = $v", {"p": lo(p), "v": f"{vdd * (1 - lv[p]):g}"})
                               for p in inputs),
            "pdiss": com["pdiss"]("pleak"), "vbad": com["vbad"]}))
    return {**com,
            "level_params": "\n".join(setTmplt("+ VD_$p=0", {"p": safe(p)}) for p in inputs),
            "drivers": "\n".join(com["driver"](p, setTmplt("'VD_$p'", {"p": safe(p)})) for p in inputs),
            "states": "\n".join(states)}


def line_dict(cfg, tc, com, inputs, outputs, subs, widths, codes, holds, comp, leak, leak_deck,
              lw, lnames):
    """A line deck: one simulation per load (lw, as input widths; lnames) of one
    setting of the held inputs. codes, holds: of the independent inputs; leak:
    {state key: leakage power, W}."""
    s, vdd = SETTINGS, float(cfg["vdd"])
    thr = f"{s['threshold'] * vdd:g}"
    loads = [w * tc["c_w_F_per_width"] for w in lw]
    edge, period = si(s["edge_at"]), si(s["period"])
    lo = lambda p: safe(p).lower()
    lvs = pin_levels(codes, holds, comp)
    changing = [p for p in inputs if lvs[p][0] != lvs[p][1]]
    start = {p: lvs[p][0] for p in codes}
    end = {p: lvs[p][1] for p in codes}
    eleak = leak[state_key(start)] * edge + leak[state_key(end)] * (period - edge)
    ps = lambda t: f"{t * 1e12:g}p"

    def drv(p):
        v0, v1 = lvs[p]
        # the IDL inverts: its input is the complement of the level wanted
        return com["driver"](p, setTmplt("PWL(0 $v0 $e $v0 $e1 $v1)", {
            "v0": f"{vdd * (1 - v0):g}", "v1": f"{vdd * (1 - v1):g}",
            "e": s["edge_at"], "e1": ps(edge + si(s["driver_edge"]))}))

    meas = [setTmplt(MEAS_IN, {"p": lo(p), "thr": thr}) for p in changing]
    meas.append(setTmplt("let tin = tin_$p", {"p": lo(changing[0])}))
    meas += [setTmplt(EARLIER, {"p": lo(p)}) for p in changing[1:]]
    meas += [setTmplt(MEAS_OUT, {"p": lo(o), "thr": thr, "period": s["period"]}) for o in outputs]
    sims = []
    for n, (cl, name) in enumerate(zip(loads, lnames), 1):
        sims.append(setTmplt(SIM, {
            "n": n, "load_name": name, "cl": f"{cl:.4g}",
            "alter": "" if n == 1 else setTmplt("alterparam cl = $c\nreset", {"c": f"{cl:.4g}"}),
            "saves": " ".join([f"v({lo(p)})" for p in inputs + outputs] + ["i(vvdd)"]
                              + [f"@b.xdrv_{lo(p)}.blim[i]" for p in inputs]
                              + [f"@c.cl_{lo(o)}[i]" for o in outputs]
                              + [f"@{d}[{v}]" for d in devices(subs, com["cell"], "xdut")
                                 for v in ("ids", "vds")]),
            "tran_step": s["tran_step"], "period": s["period"], "vdd": cfg["vdd"],
            "meas": "\n".join(meas),
            "pdiss": com["pdiss"]("pdiss"), "vbad": com["vbad"],
            "eleak": f"{eleak:.6g}",
            "pin": "\n".join([setTmplt(PIN_IN, {"p": lo(p)}) for p in inputs]
                              + [setTmplt(PIN_OUT, {"p": lo(o)}) for o in outputs]),
            "echo_dly": "".join(setTmplt("  Dly($o) = $$&dly_$l", {"o": o, "l": lo(o)})
                                for o in outputs),
            "results": "\n".join(setTmplt(RESULT_OUT, {"n": n, "pin": o, "p": lo(o)})
                                 for o in outputs)}))
    held = lambda p: setTmplt("held at $h", {"h": holds[p]})
    edges = {1: "rising", 2: "falling"}
    leak_line = lambda lv, t: setTmplt(LEAK_COMMENT, {
        "pins": " ".join(codes), "key": state_key(lv), "p": f"{leak[state_key(lv)] * 1e9:.4g}", "t": t})
    comment = lambda p: (setTmplt("*   $p  width $w  code $c  ($e)", {
        "p": p, "w": f"{widths[p]:g}", "c": codes[p],
        "e": edges[codes[p]] if codes[p] else held(p)}) if p in codes else
        setTmplt("*   $p  width $w  the complement of $t", {"p": p, "w": f"{widths[p]:g}", "t": comp[p]}))
    return {**com,
            "input_comments": "\n".join(comment(p) for p in inputs),
            "leak_deck": leak_deck,
            "leak_comment": "\n".join([leak_line(start, "0 to " + s["edge_at"]),
                                       leak_line(end, s["edge_at"] + " to " + s["period"])]),
            "period": s["period"], "edge_at": s["edge_at"],
            "load_comment": "\n".join(
                setTmplt("*   sim $n: CL = $cl (c_w x $w, $name)", {
                    "n": n, "cl": f"{cl:.4g}", "w": f"{w:g}", "name": name})
                for n, (cl, w, name) in enumerate(zip(loads, lw, lnames), 1)),
            "load_caps": "\n".join(setTmplt("CL_$o $o VSS 'CL'", {"o": o}) for o in outputs),
            "drivers": "\n".join(drv(p) for p in inputs),
            "sims": "\n".join(sims)}


def run(ddir, deck):
    """{sim: {(kind, pin): value or None}} from the deck's RESULT lines (sim 0:
    the leakage deck's states)."""
    p = subprocess.run(["ngspice", "-b", deck], cwd=ddir, capture_output=True, text=True)
    (ddir / deck).with_suffix(".log").write_text(p.stdout + p.stderr)
    res = {}
    for l in p.stdout.splitlines():
        t = l.split()
        if len(t) in (4, 5) and t[0] == "RESULT":
            res.setdefault(int(t[1]), {})[(t[2], t[3])] = float(t[4]) if len(t) == 5 else None
    return res


def outcome(res, outputs, vdd, nsim):
    """{switching outputs, dly (if any switch), c, ediss, ein} of one deck of
    nsim simulations (one per load)."""
    sims = range(1, nsim + 1)
    if any(res.get(n, {}).get((k, "-")) is None for n in sims
           for k in ("c", "ediss", "ein", "nbad")):
        return None
    if any(res[n][("nbad", "-")] for n in sims):
        return "bad"
    sw = [o for o in outputs
          if None not in (res[1].get(("v0", o)), res[1].get(("v1", o)))
          and abs(res[1][("v1", o)] - res[1][("v0", o)]) > vdd / 2]
    out = {k: [res[n][(k, "-")] for n in sims] for k in ("c", "ediss", "ein")}
    out["sw"] = sw
    # each output's logic level before and after (sim 1)
    out["levels"] = {o: [round(res[1][(v, o)] / vdd) for v in ("v0", "v1")] for o in outputs
                     if None not in (res[1].get(("v0", o)), res[1].get(("v1", o)))}
    out["dly"] = [max(res[n][("dly", o)] for o in sw) for n in sims] if sw else None
    # each output's own delay, when several switch: their difference is the skew
    out["dly_out"] = {o: [res[n][("dly", o)] for n in sims] for o in sw} if len(sw) > 1 else None
    return out


def energies(r):
    """The table's energy fields of one outcome."""
    return {"out_levels": r["levels"],
            "c_fF": [round(c * 1e15, 4) for c in r["c"]],
            "e_diss_fJ": [round(e * 1e15, 5) for e in r["ediss"]],
            "e_in_fJ": [round(e * 1e15, 5) for e in r["ein"]]}


def do_codes(a, codes):
    """Write and run the decks of one change code, one per setting of the
    held inputs; put each in the table's transitions."""
    inputs, outputs, vdd, g, comp = a["inputs"], a["outputs"], a["vdd"], a["g"], a["comp"]
    ddir, today = a["ddir"], datetime.date.today().isoformat()
    indep = list(codes)
    key = " ".join(str(codes[p]) for p in indep)
    held = [p for p in indep if not codes[p]]
    for hv in itertools.product((0, 1), repeat=len(held)):
        holds = dict(zip(held, hv))
        lvs = pin_levels(codes, holds, {})
        if not all(valid_state(a["cell"], {p: lvs[p][i] for p in indep}) for i in (0, 1)):
            continue
        tag = "_".join(f"{p}{codes[p]}" if codes[p] else f"{p}h{holds[p]}" for p in indep)
        deck = f"{a['cell']}_{tag}.sp"
        com = common_dict(a["cfg"], a["tc"], a["cell"], a["sch"], a["ports"], inputs,
                          a["subs"], a["idl"], a["widths"], deck)
        (ddir / deck).write_text(setTmplt((TECHCAL / "gate_line.sp.tmpl").read_text(), line_dict(
            a["cfg"], a["tc"], com, inputs, outputs, a["subs"], a["widths"], codes, holds, comp,
            a["leak"], a["leak_deck"], a["load_widths"], a["load_names"])))
        if a["no_run"]:
            print(f"wrote {ddir / deck}")
            continue
        r = outcome(run(ddir, deck), outputs, vdd, len(a["load_widths"]))
        if r is None:
            sys.exit(f"{deck}: ngspice did not report every result; see {(ddir / deck).with_suffix('.log')}")
        if r == "bad":
            sys.exit(f"{deck}: a transistor's |vds| exceeds {SETTINGS['vds_limit']} x VDD: "
                     f"not a sane solution; see {(ddir / deck).with_suffix('.log')}")
        tkey = gate_table.transition_key(codes, holds)
        t = {"code": key, "held": holds, "switching": r["sw"], **energies(r)}
        cw = a["tc"]["c_w_F_per_width"]
        if r["sw"]:
            loads = [w * cw * 1e15 for w in a["load_widths"]]
            t["k_all"] = round(gate_table.k_all(t["c_fF"], loads), 4)
            t["dly_ps"] = [round(d * 1e12, 4) for d in r["dly"]]
            if r["dly_out"]:
                t["dly_out_ps"] = {o: [round(d * 1e12, 4) for d in v] for o, v in r["dly_out"].items()}
            print(f"  {deck}: {tkey}: {' '.join(r['sw'])} switches, Dly1 {r['dly'][1] * 1e12:.3f} ps, "
                  f"C {' '.join(f'{c * 1e15:.3f}' for c in r['c'])} fF, K {t['k_all']:.3f}")
            # check: charging or discharging CL through the gate dissipates
            # 0.5 CL VDD^2 in it, so C rises by CL per switching output
            exp = [w * cw * len(r["sw"]) for w in a["load_widths"]]
            print("    check: " + ", ".join(
                setTmplt("C$i - C0 = $d fF", {"i": i, "d": f"{(r['c'][i] - r['c'][0]) * 1e15:.3f}"})
                for i in range(1, len(exp))) + "; the loads alone give "
                + ", ".join(f"{e * 1e15:.3f} fF" for e in exp[1:]))
        else:
            print(f"  {deck}: {tkey}: no output changes, C {' '.join(f'{c * 1e15:.3f}' for c in r['c'])} fF")
        t.update({"deck": f"{SETTINGS['deck_dir']}/{deck}", "date": today})
        g["transitions"][tkey] = t
        # check: over a transition and its reverse the gate stores nothing, so
        # the energy dissipated in the pair equals the energy into it through its pins
        before, _, after = tkey.partition(" -> ")
        rev = g["transitions"].get(f"{after} -> {before}")
        if rev and r["sw"] and rev.get("switching"):
            for n in range(len(r["ediss"])):
                d = r["ediss"][n] * 1e15 + rev["e_diss_fJ"][n]
                e = r["ein"][n] * 1e15 + rev["e_in_fJ"][n]
                print(f"    check: {tkey} and back, sim {n + 1}: E dissipated {d:.4f} fJ, "
                      f"E in {e:.4f} fJ ({d / e - 1:+.1%})")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("tech", help="folder under TechCal/, e.g. std28")
    ap.add_argument("cell", nargs="?", help="the gate's symbol name, e.g. NAND2_2X1")
    ap.add_argument("codes", nargs="*", help="PIN=code, code 0 (held), 1 (rising) or 2 (falling)")
    ap.add_argument("--all", action="store_true", help="every transition of the gate")
    ap.add_argument("--no-run", action="store_true", help="write the decks only")
    ap.add_argument("--table", action="store_true",
                    help="--all for every cell in table_cells (TechCal/gate_line.yml)")
    args = ap.parse_args(argv)
    if args.table:
        # one process per cell: a cell that fails stops only itself
        failed = []
        for cell in (c for cells in SETTINGS["table_cells"].values() for c in cells):
            print(f"##### {cell}", flush=True)
            if subprocess.run([sys.executable, __file__, args.tech, cell, "--all"]).returncode:
                failed.append(cell)
        print("failed: " + (" ".join(failed) or "none"))
        return 1 if failed else 0
    if args.cell is None:
        sys.exit("give a cell, or --table")
    tdir = TECHCAL / args.tech
    cfg = yaml.safe_load((tdir / "tech.yml").read_text())
    tc = yaml.safe_load((tdir / "tech_constants.yml").read_text())
    ddir = tdir / SETTINGS["deck_dir"]
    ddir.mkdir(exist_ok=True)
    vdd = float(cfg["vdd"])

    sch, ports, inputs, outputs, subs = cell_netlist(cfg, args.cell, ddir)
    comp = (SETTINGS.get("complements") or {}).get(args.cell, {})
    if not set(comp) | set(comp.values()) <= set(inputs):
        sys.exit(f"{args.cell}: complements {comp} are not all inputs ({' '.join(inputs)})")
    indep = [p for p in inputs if p not in comp]
    if args.all == bool(args.codes):
        sys.exit("give either PIN=code ... or --all")
    todo = [dict(zip(indep, c)) for c in itertools.product((0, 1, 2), repeat=len(indep))
            if 0 < sum(map(bool, c)) <= SETTINGS["max_changing"]] if args.all else []
    if args.codes:
        codes = dict.fromkeys(indep, 0)
        for c in args.codes:
            pin, _, code = c.partition("=")
            if pin not in codes or code not in ("0", "1", "2"):
                sys.exit(f"{c}: expected PIN=0|1|2 with PIN one of {' '.join(indep)}")
            codes[pin] = int(code)
        if not any(codes.values()):
            sys.exit("no input changes")
        todo = [codes]
    widths = {p: width(subs, args.cell, p) for p in inputs}
    isubs = subckts((tdir / IDL_SOURCE).read_text())
    idl = subckt_text(isubs, [n for n in needed(isubs, SETTINGS["idl_cell"]) if n not in subs])

    tpath = tdir / SETTINGS["table"]
    table = yaml.safe_load(tpath.read_text()) if tpath.exists() else None
    table = table or {"technology": cfg["technology"],
                      "c_w_F_per_width": tc["c_w_F_per_width"],
                      "load_widths": SETTINGS["load_widths"], "gates": {}}
    g = table["gates"].setdefault(args.cell, {})
    lw, lnames = cell_loads(subs, args.cell, outputs)
    if not args.no_run and g.get("load_widths", table.get("load_widths")) != lw:
        g.pop("transitions", None)        # measured at other loads: none of them kept
    g.update({"inputs": indep, "outputs": outputs, "widths": widths})
    if comp:
        g["complements"] = comp
    g.setdefault("leakage_nW", {})
    # the loads this cell's transitions were measured at (c_w x width)
    if not args.no_run:
        g["load_widths"] = lw
    # one entry per transition (2026-10-23); the per-code lines and the
    # non-switching entries of the old format are replaced by them
    if not args.no_run:
        g.pop("lines", None)
        g.pop("non_switching", None)
        if args.all:
            g["transitions"] = {}
    g.setdefault("transitions", {})

    # the leakage of every input state, which the line decks subtract
    leak_deck = f"{args.cell}_leakage.sp"
    com = common_dict(cfg, tc, args.cell, sch, ports, inputs, subs, idl, widths, leak_deck)
    (ddir / leak_deck).write_text(setTmplt((TECHCAL / "gate_leak.sp.tmpl").read_text(),
                                           leak_dict(cfg, com, inputs, comp)))
    print(f"wrote {ddir / leak_deck}")
    if args.no_run:
        if not g["leakage_nW"]:
            print("no leakage in the table yet: run once without --no-run")
            return 1
        leak = {k: v * 1e-9 for k, v in g["leakage_nW"].items()}
    else:
        res = run(ddir, leak_deck).get(0, {})
        leak = {k.replace("_", " "): v for (kind, k), v in res.items() if kind == "leak"}
        bad = [k for (kind, k), v in res.items() if kind == "nbad" and v != 0]
        if bad:
            sys.exit(f"{leak_deck}: states {' '.join(bad)} have a transistor's |vds| above "
                     f"{SETTINGS['vds_limit']} x VDD: not a sane solution")
        nvalid = sum(valid_state(args.cell, dict(zip(indep, st)))
                     for st in itertools.product((0, 1), repeat=len(indep)))
        if len(leak) < nvalid or None in leak.values():
            sys.exit(f"{leak_deck}: ngspice did not report every state; see "
                     f"{(ddir / leak_deck).with_suffix('.log')}")
        g["leakage_nW"] = {k: round(v * 1e9, 4) for k, v in sorted(leak.items())}
        print("leakage (" + " ".join(indep) + "): "
              + ", ".join(f"{k} {v * 1e9:.4g} nW" for k, v in sorted(leak.items())))

    a = {"cfg": cfg, "tc": tc, "cell": args.cell, "sch": sch, "ports": ports, "inputs": inputs,
         "outputs": outputs, "subs": subs, "idl": idl, "widths": widths, "vdd": vdd, "g": g,
         "ddir": ddir, "leak": leak, "leak_deck": leak_deck, "no_run": args.no_run, "comp": comp,
         "load_widths": lw, "load_names": lnames}
    for codes in todo:
        do_codes(a, codes)
    if not args.no_run:
        # the table's own load_widths: the common one (cells may have their own,
        # and readers look values up by load: gate_table.at_load)
        table["load_widths"] = list(SETTINGS["load_widths"])
        tpath.write_text(yaml.safe_dump(table, sort_keys=False, default_flow_style=None))
        print(f"  -> {tpath}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
