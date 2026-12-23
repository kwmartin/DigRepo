#!/usr/bin/env python3
"""Randomized equivalence check for a flip-flop pair (ungated vs gated twin).

    vy ff_equivalence.py DG_<UNGATED> DG_<GATED> --tc TC_std [--save]
    vy ff_equivalence.py --tb TstSchems/tb_equiv/<GATED>/<CASE>
    vy ff_equivalence.py DG_<UNGATED> DG_<GATED> [--changes 300] [--seed N]

The verification (`--tc`) follows PowerConfig/verification.yml, approved
by the designer 2026-10-20: inputs change only at the timing case's phase
after each falling edge (TC_std 0.25 PER, TC_late 0.56 PER); the report is
a table of logic mismatches, coverage of every data-input x STATE class,
and the settling slack of each cell -- PER - (t mod PER) for every change
of every node in the VCD, minimum over the run (timing_slack.py) -- with
PASS/FAIL against the approved limits. `--save` keeps the bench (tb.v,
stimulus.yml, results.yml) in TstSchems/tb_equiv/<GATED>/<CASE>/; `--tb`
re-runs a kept bench against the current models without regenerating it,
and refuses if PER, INIT_TIME or the criteria changed since it was built.
`--models FILE` adds a model file searched first (e.g. a renamed archived
model, for a migration check).

Without --tc, the original check runs in a temporary bench (criteria not
approved; kept for comparison): both cells are put in one iVerilog
testbench and driven with identical random stimulus: data changes in both
clock phases, never on a clock edge, and one asynchronous-control pulse
early in the run. The falling clock edges compare the outputs. The run
reports

- mismatches:  falling-edge samples where the cells' outputs differ
  (must be 0), and the same for the models' STATE (must be 0),
- state changes: the two models' final `chngs` counters (must be equal),
- CLKB toggles: internal clock-toggle counts (the gated cell's must be
  strictly fewer).

Pin roles (clock, asynchronous controls, static pins) come from the
`flip_flops` section of `PowerConfig/library.yml`; everything else is
data. The models are read from `cell_models` there. A stand-alone compile
needs -I ~/.xschem/verilogParse (TECH_DIG.inc) for the technology macros (INIT_TIME,
*_C2Q, DLY_MLTPLY -- docs/Library_Characterization.md).
"""

import run_watch
run_watch.install()      # reports repeated reads and slow steps: docs/run_watch.md
import argparse
import hashlib
import math
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from string import Template

import yaml

import timing_slack

SIMLIB = Path(__file__).resolve().parent
INC_DIR = Path.home() / ".xschem/verilogParse"   # TECH_DIG.inc (link to the current technology file)


def load_cfg():
    c = yaml.safe_load((SIMLIB / "PowerConfig/library.yml").read_text())
    ff = c["flip_flops"]
    per = float(c["conditions"]["per_ps"])
    models = [Path(str(f).replace("~", str(Path.home())))
              for f in (c.get("cell_models") or [])]
    models = [m for m in models if m.exists()]
    models += [Path.home() / ".xschem/std28_lib/diglib28_vl.v",
               Path.home() / ".xschem/std28_lib/cstm_diglib28_vl.v"]
    return ff, per, list(dict.fromkeys(models))


def find_module(name, files):
    """Return (ports, body, path) for the module, or raise. The body runs
    to the next endmodule."""
    for p in files:
        m = re.search(r"module\s+%s\s*#\s*\([^)]*\)\s*\((.*?)\)\s*;"
                      % re.escape(name), p.read_text(), re.S)
        if m:
            e = re.search(r"\bendmodule\b", p.read_text()[m.end():], re.S)
            body = p.read_text()[m.end():m.end() + e.start()]
            ports = [q.strip() for q in m.group(1).replace("\n", " ").split(",")
                     if q.strip()]
            return ports, body, p
    raise SystemExit(f"module {name} not found in {', '.join(map(str, files))}")


def port_directions(name, ports, body):
    """Classify each port input/output from the module body declarations."""
    dirs = {}
    for kind in ("input", "output", "inout"):
        for m in re.finditer(r"\b%s\b(?:\s+(?:reg|wire)\b)?([^;]*);"
                             % kind, body):
            for q in m.group(1).split(","):
                q = q.strip()
                if q in ports:
                    dirs[q] = kind
    missing = set(ports) - set(dirs)
    if missing:
        raise SystemExit(f"{name}: cannot read the direction of {sorted(missing)}"
                         " from the module body")
    return dirs


def split_roles(ports, ff):
    """Clock (and its complement), async controls, static pins, data."""
    clock = [p for p in ports if p in set(ff.get("clock_pins") or [])]
    comp = [p for p in ports
            for c in clock if p == (ff.get("clock_complement") or {}).get(c)]
    split = {"clock": clock, "comp": comp, "async_high": [], "async_low": [],
             "static_low": [], "static_high": [], "data": []}
    skip = ("VDD", "VSS") + tuple(clock) + tuple(comp)
    for p in ports:
        if p in skip:
            continue
        for role in ("async_high", "async_low", "static_low", "static_high"):
            if p in set(ff.get(role) or []):
                split[role].append(p)
                break
        else:
            split["data"].append(p)
    return split


def stim_events(pins, per, init_time, changes, seed):
    """Absolute-time -> {pin: value}. Data in both clock phases, never on
    an edge; async controls pulse once, early."""
    rng = random.Random(seed)
    ev = {}

    def add(t, pin, val):
        ev.setdefault(round(t, 1), {})[pin] = val

    for i, pin in enumerate(pins["async_high"] + pins["async_low"]):
        on = init_time + (2 + i) * per + rng.choice((10.0, 15.0, 20.0, 25.0))
        hi = pin in pins["async_high"]
        add(on, pin, 1 if hi else 0)
        add(on + 20.0, pin, 0 if hi else 1)

    phases = (5.0, 15.0, 25.0, 35.0, per / 2 + 5.0, per / 2 + 15.0,
              per / 2 + 25.0, per / 2 + 35.0)
    for k in range(changes):
        t = init_time + (2 + k) * per + phases[rng.randrange(len(phases))]
        add(t, rng.choice(pins["data"]), rng.choice((0, 1)))
    run_end = init_time + (2 + changes) * per + per / 2
    return ev, run_end


def body_flags(u, g):
    """Whether both models have chngs, STATE, and a real reg CLKB."""
    has_clkb = r"\breg\s+(?:\[[^\]]*\]\s*)?CLKB\b"
    return ("chngs" in u[2] and "chngs" in g[2],
            "STATE" in u[2] and "STATE" in g[2],
            bool(re.search(has_clkb, u[2])) and bool(re.search(has_clkb, g[2])))


def gen_tb(u, g, pins, per, init_time, changes, seed, alias=None):
    """u, g: (name, ports, body, file). Returns the testbench text."""
    alias = alias or {}
    ev, run_end = stim_events(pins, per, init_time, changes, seed)
    has_chngs, has_state, count_clkb = body_flags(u, g)
    outs = pins["out"]
    L = []
    ap = L.append

    ap("`timescale 1ps/1fs")
    ap("module tb;")
    driven = (pins["clock"] + pins["comp"] + pins["async_high"]
              + pins["async_low"] + pins["static_low"] + pins["static_high"]
              + pins["data"])
    for p in driven:
        ap(f"  reg {p};")
    ap("  reg VDD, VSS;")
    for out in outs:
        ap(f"  wire u{out}, g{out};")
    for name, dut in ((u[0], "u"), (g[0], "g")):
        ports = u[1] if dut == "u" else g[1]
        conns = []
        for p in ports:
            # the twin may rename a pin (TDER: D -> LI); both cells then
            # get the ungated pin's net
            net = alias.get(p, p) if dut == "g" else p
            conns.append(
                f".{p}({'VDD' if p == 'VDD' else 'VSS' if p == 'VSS'
                        else net if net in driven or net in pins['comp']
                        else f'{dut}{p}'})")
        ap(f"  {name} dut_{dut} ({', '.join(conns)});")
    ap("  integer UCNT, GCNT;")
    ap("")
    ap("  initial begin")
    ap("    UCNT = 0; GCNT = 0;")
    ap("    VDD = 1; VSS = 0;")
    for p in pins["clock"]:
        ap(f"    {p} = 0;")
    for p in pins["comp"]:
        ap(f"    {p} = 1;")
    for p in pins["async_high"]:
        ap(f"    {p} = 0;")
    for p in pins["async_low"]:
        ap(f"    {p} = 1;")
    for p in pins["static_low"]:
        ap(f"    {p} = 0;")
    for p in pins["static_high"]:
        ap(f"    {p} = 1;")
    for p in pins["data"]:
        ap(f"    {p} = 0;")
    ap(f"    #{init_time:.1f}")
    t_prev = init_time
    for t in sorted(ev):
        ap(f"    #{t - t_prev:.1f}")
        t_prev = t
        for pin, val in ev[t].items():
            ap(f"    {pin} = {val};")
    ap(f"    #{run_end - t_prev:.1f} $display(\"EQ END %0t %0d %0d %0d %0d\", "
       f"$time, UCNT, GCNT{', dut_u.chngs, dut_g.chngs' if has_chngs and has_state else ''});")
    ap("    $finish;")
    ap("  end")
    ap("")
    clk = pins["clock"][0]
    ap(f"  always #{per / 2:.1f} {clk} = ~{clk};")
    for c in pins["comp"]:
        ap(f"  always @({clk}) {c} = ~{clk};")
    cmp_outs = " || ".join(f"dut_u.{o} !== dut_g.{o}" for o in outs)
    fmt = " ".join(f"%b" for _ in outs)
    args = ", ".join(f"dut_u.{o}" for o in outs) + ", " \
        + ", ".join(f"dut_g.{o}" for o in outs)
    ap(f"  always @(negedge {clk})")
    ap(f"    if ({cmp_outs})")
    ap(f"      $display(\"EQ MISMATCH %0t U={fmt} G={fmt}\", $time, {args});")
    if has_state:
        ap(f"  always @(negedge {clk})")
        ap("    if (dut_u.STATE !== dut_g.STATE)")
        ap("      $display(\"EQ STATEMISMATCH %0t U=%b G=%b\", $time, "
           "dut_u.STATE, dut_g.STATE);")
    if count_clkb:
        ap("  always @(dut_u.CLKB) UCNT = UCNT + 1;")
        ap("  always @(dut_g.CLKB) GCNT = GCNT + 1;")
    ap("endmodule")
    return "\n".join(L) + "\n"


def report(out, has_chngs, has_state, count_clkb, args):
    lines = out.splitlines()
    end = [ln for ln in lines if "EQ END" in ln]
    mism = [ln for ln in lines if "EQ MISMATCH" in ln]
    smism = [ln for ln in lines if "EQ STATEMISMATCH" in ln]
    print(f"  output mismatches: {len(mism)}")
    for ln in mism[:10]:
        print("   ", ln)
    if has_state:
        print(f"  STATE mismatches: {len(smism)}")
        for ln in smism[:10]:
            print("   ", ln)
    ok = not mism and not (smism and has_state)

    ucnt = gcnt = uch = gch = None
    if end:
        f = end[-1].split()
        if count_clkb:
            ucnt, gcnt = int(f[-4]), int(f[-3])
        if has_chngs and has_state:
            uch, gch = int(f[-2]), int(f[-1])
    if has_chngs and has_state:
        print(f"  state changes (chngs): ungated {uch}, gated {gch}"
              + ("  equal" if uch == gch else "  *** NOT EQUAL ***"))
        if uch != gch:
            ok = False
    if count_clkb:
        print(f"  CLKB toggles: ungated {ucnt}, gated {gcnt}"
              + ("  OK (gated < ungated)" if gcnt < ucnt
                 else "  *** NOT FEWER ***"))
        if gcnt >= ucnt:
            ok = False
    print("EQUIVALENCE: PASS" if ok else "EQUIVALENCE: FAIL")
    return ok


# ---------------------------------------------------------------------------
# Timing-case bench (PowerConfig/verification.yml): inputs change only at the
# approved phase after each falling edge; the bench is kept and re-runnable;
# the report is the approved logic, coverage and settling-slack table.

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

CRITERIA = SIMLIB / "PowerConfig/verification.yml"
BENCH_DIR = SIMLIB / "TstSchems/tb_equiv"
DIRECTED_DIR = SIMLIB / "TstSchems/tb_directed"   # --directed benches (ff_directed.py)
IVERILOG_FLAGS = ["-g2012"]     # as the design flow (2-d buses need SystemVerilog-2012); no -gspecify

_TB = """\
`timescale 1ps/1fs
// Equivalence bench ${ungated} vs ${gated}, timing case ${tc}
// (inputs change ${phase_per} PER after each falling edge), seed ${seed}.
// Generated by ff_equivalence.py --save; re-run with --tb, never edited.
module tb;
${regs}
  reg VDD, VSS;
${wires}
  ${ungated} dut_u (${u_conns});
  ${gated} dut_g (${g_conns});
  integer UCNT, GCNT;

  initial begin
    $$dumpfile("tb.vcd");
    $$dumpvars(0, tb);
    UCNT = 0; GCNT = 0;
    VDD = 1; VSS = 0;
${init}
    #${init_time}
${events}
    #${tail} $$display("EQ END %0t %0d %0d %0d %0d", $$time, UCNT, GCNT, ${u_chngs}, ${g_chngs});
    $$finish;
  end

  always #${half} ${clk} = ~${clk};
${comps}
  always @(negedge ${clk}) begin
    if (${cmp_outs})
      $$display("EQ MISMATCH %0t U=${fmt} G=${fmt}", $$time, ${mism_args});
${state_cmp}
    $$display("EQ EDGE %0t ${edge_fmt}", $$time, ${edge_args});
  end
${clkb_cnt}
endmodule
"""
_STATE_CMP = """\
    if (dut_u.STATE !== dut_g.STATE)
      $$display("EQ STATEMISMATCH %0t U=%b G=%b", $$time, dut_u.STATE, dut_g.STATE);"""
_CLKB_CNT = """\
  always @(dut_u.CLKB) UCNT = UCNT + 1;
  always @(dut_g.CLKB) GCNT = GCNT + 1;"""
_REG = "  reg ${p};"
_WIRE = "  wire u${o}, g${o};"
_SET = "    ${p} = ${v};"
_DELAY = "    #${d}"
_COMP_CLK = "  always @(${clk}) ${c} = ~${clk};"


def load_criteria():
    c = yaml.safe_load(CRITERIA.read_text())
    if c.get("status") != "approved":
        raise SystemExit(f"{CRITERIA}: status is {c.get('status')!r}; the "
                         "criteria must be approved before a bench runs")
    return c


def file_sha(p):
    return hashlib.sha1(Path(p).read_bytes()).hexdigest()


def module_sha(body):
    return hashlib.sha1(body.encode()).hexdigest()


def tc_events(pins, per, init_time, phase, periods, seed):
    """Absolute time -> {pin: value}: at `phase` PER after every falling
    edge each data pin flips with probability 1/2; the async controls are
    asserted in the second period and released one period later, then
    pulsed (one period) at random, about once in 25 periods."""
    rng = random.Random(seed)
    ev = {}
    e0 = math.ceil(init_time / per - 1e-9) * per    # the first edge at or after INIT_TIME
    val = {p: 0 for p in pins["data"]}
    asyncs = pins["async_high"] + pins["async_low"]
    on = {p: False for p in asyncs}
    for k in range(periods):
        t = round(e0 + (1 + k) * per + phase * per, 3)
        for p in asyncs:
            act = 1 if p in pins["async_high"] else 0
            if on[p]:
                ev.setdefault(t, {})[p] = 1 - act
                on[p] = False
            elif k == 1 or (k > 2 and rng.random() < 1 / 25):
                ev.setdefault(t, {})[p] = act
                on[p] = True
        for p in pins["data"]:
            if rng.random() < 0.5:
                val[p] ^= 1
                ev.setdefault(t, {})[p] = val[p]
    run_end = round(e0 + (1 + periods) * per + per / 2, 3)
    return ev, run_end


def _conns(name_ports, dut, driven, comp, alias):
    out = []
    for p in name_ports:
        net = alias.get(p, p) if dut == "g" else p
        out.append(f".{p}({'VDD' if p == 'VDD' else 'VSS' if p == 'VSS' else net if net in driven or net in comp else dut + p})")
    return ", ".join(out)


_ASYNC_CHECK = '''    $$display("EQ ASYNC %0t ${v} %b %b", $$time, dut_u.QP, dut_g.QP);'''


def gen_tb_tc(u, g, pins, per, init_time, tc, phase, ev, run_end, seed, alias):
    has_chngs, has_state, count_clkb = body_flags(u, g)
    outs, clk = pins["out"], pins["clock"][0]
    driven = (pins["clock"] + pins["comp"] + pins["async_high"] + pins["async_low"]
              + pins["static_low"] + pins["static_high"] + pins["data"])
    init_val = ({p: 0 for p in pins["clock"]} | {p: 1 for p in pins["comp"]}
                | {p: 0 for p in pins["async_high"]} | {p: 1 for p in pins["async_low"]}
                | {p: 0 for p in pins["static_low"]} | {p: 1 for p in pins["static_high"]}
                | {p: 0 for p in pins["data"]})
    lines, t_prev = [], init_time
    for t in sorted(ev):
        lines.append(setTmplt(_DELAY, dict(d=f"{t - t_prev:.3f}")))
        t_prev = t
        lines += [setTmplt(_SET, dict(p=p, v=v)) for p, v in ev[t].items()
                  if p != "__async_check"]
        if "__async_check" in ev[t]:            # ff_directed.py: the async control acted
            lines.append(setTmplt(_ASYNC_CHECK, dict(v=ev[t]["__async_check"])))
    edge_pins = pins["data"] + pins["async_high"] + pins["async_low"]
    # the state for coverage: STATE, or QP of an old model without it
    q = "dut_u.STATE" if has_state else "dut_u.QP" if "QP" in outs else None
    edge_args = ", ".join(edge_pins + ([q] if q else []))
    return setTmplt(_TB, dict(
        ungated=u[0], gated=g[0], tc=tc, phase_per=phase, seed=seed,
        regs="\n".join(setTmplt(_REG, dict(p=p)) for p in driven),
        wires="\n".join(setTmplt(_WIRE, dict(o=o)) for o in outs),
        u_conns=_conns(u[1], "u", driven, pins["comp"], alias),
        g_conns=_conns(g[1], "g", driven, pins["comp"], alias),
        init="\n".join(setTmplt(_SET, dict(p=p, v=v)) for p, v in init_val.items()),
        init_time=f"{init_time:.3f}", events="\n".join(lines),
        tail=f"{run_end - t_prev:.3f}",
        u_chngs="dut_u.chngs" if has_chngs and has_state else "0",
        g_chngs="dut_g.chngs" if has_chngs and has_state else "0",
        half=f"{per / 2:.3f}", clk=clk,
        comps="\n".join(setTmplt(_COMP_CLK, dict(clk=clk, c=c)) for c in pins["comp"]),
        cmp_outs=" || ".join(f"dut_u.{o} !== dut_g.{o}" for o in outs),
        fmt=" ".join("%b" for _ in outs),
        mism_args=", ".join([f"dut_u.{o}" for o in outs] + [f"dut_g.{o}" for o in outs]),
        state_cmp=setTmplt(_STATE_CMP, {}) if has_state else "",
        edge_fmt=" ".join(f"{p}=%b" for p in edge_pins) + (" STATE=%b" if q else ""),
        edge_args=edge_args,
        clkb_cnt=setTmplt(_CLKB_CNT, {}) if count_clkb else ""))


def coverage(lines, pins):
    """Classes (data values x STATE) seen at falling edges with every async
    control inactive, against all 2^n x 2 classes."""
    seen = set()
    for ln in lines:
        if not ln.startswith("EQ EDGE"):
            continue
        kv = dict(f.split("=") for f in ln.split()[3:])
        if any(kv[p] == "1" for p in pins["async_high"]) or \
           any(kv[p] == "0" for p in pins["async_low"]):
            continue
        if "x" in "".join(kv.values()):
            continue
        seen.add(tuple(kv[p] for p in pins["data"]) + ((kv["STATE"],) if "STATE" in kv else ()))
    has_q = any("STATE=" in ln for ln in lines if ln.startswith("EQ EDGE"))
    total = 2 ** (len(pins["data"]) + (1 if has_q else 0))
    async_seen = any(any(f"{p}=1" in ln for p in pins["async_high"])
                     or any(f"{p}=0" in ln for p in pins["async_low"])
                     for ln in lines if ln.startswith("EQ EDGE"))
    return len(seen), total, async_seen or not (pins["async_high"] + pins["async_low"])


def simulate(bench, u, g, td):
    """Compile the kept tb.v with the current models and run it in td (the
    VCD lands there); returns the bench's output lines."""
    sim = str(Path(td) / "ff_equiv")
    cmd = (["iverilog"] + IVERILOG_FLAGS + ["-I", str(INC_DIR), "-o", sim]
           + [str(f) for f in dict.fromkeys((u[3], g[3]))] + [str(bench / "tb.v")])
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("iverilog failed:\n" + r.stderr)
    r = subprocess.run(["vvp", sim], capture_output=True, text=True, cwd=td)
    return r.stdout.splitlines()


def edge_states(bench):
    """{falling-edge time (ps): the ungated cell's STATE (or QP) just before
    the edge} from a kept bench -- the expected values for the SPICE bench."""
    _, _, models = load_cfg()
    stim = yaml.safe_load((bench / "stimulus.yml").read_text())
    cells = []
    for name in (stim["ungated"], stim["gated"]):
        f = find_module(name, models)
        cells.append((name, f[0], f[1], f[2]))
    with tempfile.TemporaryDirectory() as td:
        lines = simulate(bench, cells[0], cells[1], td)
    out = {}
    for ln in lines:
        if ln.startswith("EQ EDGE") and "STATE=" in ln:
            kv = dict(f.split("=") for f in ln.split()[3:])
            if kv["STATE"] in "01":
                # $time is printed in the bench's precision (fs, timescale
                # 1ps/1fs): convert to ps, the unit of the SPICE edges. (Before
                # 2026-10-21 the keys were fs, so the SPICE logic check found no
                # edge and checked nothing.)
                out[round(float(ln.split()[2]) / 1000.0, 3)] = int(kv["STATE"])
    return out


def run_bench(bench, u, g, pins, per, init_time, crit):
    """Compile the kept tb.v with the current models, run it in a temp dir
    (the VCD is not kept), and return the results dict."""
    with tempfile.TemporaryDirectory() as td:
        lines = simulate(bench, u, g, td)
        has_chngs, has_state, count_clkb = body_flags(u, g)
        drv = [f"tb.{c}" for c in pins["clock"] + pins["comp"]] \
            if crit["figure_of_merit"].get("exclude_driven_clock") else []
        cells = {}
        for dut, cell in (("u", u), ("g", g)):
            ev, unk = timing_slack.vcd_events(Path(td) / "tb.vcd", init_time,
                                              f"tb.dut_{dut}", drv)
            cells[cell[0]] = (timing_slack.slack(ev, per, init_time), unk)
    mism = [ln for ln in lines if ln.startswith("EQ MISMATCH")]
    smism = [ln for ln in lines if ln.startswith("EQ STATEMISMATCH")]
    end = [ln for ln in lines if ln.startswith("EQ END")]
    f = end[-1].split() if end else []
    ucnt, gcnt, uch, gch = (int(x) for x in f[-4:]) if end else (None,) * 4
    seen, total, async_ok = coverage(lines, pins)
    achk = [ln.split()[3:] for ln in lines if ln.startswith("EQ ASYNC")]
    lim = timing_limit_ps(crit, per)
    res = {"mismatches": len(mism), "state_mismatches": len(smism),
           "first_mismatches": (mism + smism)[:10],
           "coverage": {"classes_seen": seen, "classes_total": total,
                        "percent": round(100.0 * seen / total, 1),
                        "async_exercised": async_ok},
           "async_checks": {"count": len(achk),
                            "ok": sum(a[1] == a[0] and a[2] == a[0] for a in achk)},
           "cells": {}}
    for name, (s, unk) in cells.items():
        worst = sorted(s["per_edge"].items(), key=lambda kv: (kv[1][0], kv[0]))[:10]
        res["cells"][name] = {
            "min_slack_ps": s["min_slack_ps"], "min_slack_per": s.get("min_slack_per"),
            "node": s.get("node"), "edge_ps": s.get("edge_ps"),
            "x_after_init": len(unk),
            "chngs": uch if name == u[0] else gch,
            "clkb_toggles": ucnt if name == u[0] else gcnt,
            "worst_edges": [{"edge_ps": e, "slack_ps": v[0], "node": v[1]} for e, v in worst]}
    slack_ok = all(c["min_slack_ps"] is not None and c["min_slack_ps"] >= lim
                   and not c["x_after_init"] for c in res["cells"].values())
    res["logic_pass"] = not mism and not smism and (not has_chngs or uch == gch)
    res["coverage_pass"] = (res["coverage"]["percent"]
                            >= float(crit["coverage"]["required_percent"]) and async_ok)
    res["timing_pass"] = slack_ok
    res["pass"] = res["logic_pass"] and res["coverage_pass"] and res["timing_pass"]
    return res


def timing_limit_ps(crit, per):
    """The approved minimum slack (ps): timing_min_slack_ps, or
    timing_min_slack_per x PER."""
    f = crit["failure"]
    if "timing_min_slack_ps" in f:
        return float(f["timing_min_slack_ps"])
    return float(f["timing_min_slack_per"]) * per


def print_table(res, tc, per):
    cov = res["coverage"]
    cov_txt = (f"path cases {cov['path_cases']}/{cov['path_targets']} in {cov['periods']} periods"
               if "path_cases" in cov else
               f"coverage {cov['classes_seen']}/{cov['classes_total']} ({cov['percent']} %)")
    print(f"\n  timing case {tc}: mismatches {res['mismatches']}, STATE mismatches "
          f"{res['state_mismatches']}, {cov_txt}, "
          f"async {'yes' if cov['async_exercised'] else 'NO'}")
    print(f"  {'cell':16s} {'min slack':>10s} {'PER':>6s}  {'node':28s} {'edge':>8s} "
          f"{'chngs':>6s} {'CLKB':>6s}")
    for name, c in res["cells"].items():
        print(f"  {name:16s} {c['min_slack_ps']:>8.1f}ps {c['min_slack_per']:>6.3f}  "
              f"{c['node'] or '-':28s} {c['edge_ps']:>8.1f} {c['chngs']!s:>6s} "
              f"{c['clkb_toggles']!s:>6s}")
    print(f"  logic {'PASS' if res['logic_pass'] else 'FAIL'}, coverage "
          f"{'PASS' if res['coverage_pass'] else 'FAIL'}, timing "
          f"{'PASS' if res['timing_pass'] else 'FAIL'}  ->  "
          f"{'PASS' if res['pass'] else 'FAIL'}")


def wrt(path, data):
    path.write_text(yaml.safe_dump(data, sort_keys=False, width=100))


def registry_alias(ungated, gated):
    """Pin renames from the pair registry: `pins` text like
    'L, D (LI on the gated cell), ...' means the gated cell calls D 'LI'."""
    pairs = yaml.safe_load((SIMLIB / "PowerConfig/flip_flops.yml").read_text()
                           ).get("pairs") or []
    alias = {}
    for pr in pairs:
        cells = {pr.get("ungated", {}).get("cell"),
                 pr.get("gated", {}).get("cell")}
        if cells == {ungated, gated}:
            for m in re.finditer(r"(\w+) \((\w+) on the gated cell\)",
                                 str(pr.get("pins") or "")):
                alias[m.group(2)] = m.group(1)
    return alias


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("ungated", nargs="?", help="ungated cell name, e.g. DG_TR_FF")
    ap.add_argument("gated", nargs="?", help="gated twin, e.g. DG_TER_3X2")
    ap.add_argument("--changes", type=int, default=300,
                    help="random changes (default bench) or periods (--tc)")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--alias", action="append", metavar="GATEDPIN=NET",
                    help="the gated cell renames a pin (TDER: LI=D); the "
                         "ungated pin's net drives it")
    ap.add_argument("--tc", metavar="CASE",
                    help="timing-case bench from PowerConfig/verification.yml "
                         "(e.g. TC_std, TC_late)")
    ap.add_argument("--directed", action="store_true",
                    help="with --tc: directed stimulus from the next-value equation "
                         "(ff_directed.py) instead of random changes; kept in "
                         "TstSchems/tb_directed/")
    ap.add_argument("--max-simultaneous", type=int, default=2, metavar="K",
                    help="with --directed: path cases change up to K inputs together")
    ap.add_argument("--save", action="store_true",
                    help="with --tc: keep the bench in TstSchems/tb_equiv/<GATED>/<CASE>/")
    ap.add_argument("--tb", metavar="DIR",
                    help="re-run a kept bench against the current models, "
                         "without regenerating it")
    ap.add_argument("--models", action="append", default=[], metavar="FILE",
                    help="extra Verilog model file, searched first")
    args = ap.parse_args(argv)

    ff, per, models = load_cfg()
    models = [Path(m).resolve() for m in args.models] + models
    init_time = float(re.search(
        r"`define\s+INIT_TIME\s+([\d.]+)",
        (INC_DIR / "TECH_DIG.inc").read_text()).group(1))

    if args.tb:
        return rerun(Path(args.tb).resolve(), per, init_time, models)
    if not (args.ungated and args.gated):
        ap.error("the ungated and gated cell names are required")

    u_file = find_module(args.ungated, models)
    g_file = find_module(args.gated, models)
    uports = set(u_file[0])
    alias = dict(a.split("=", 1) for a in (args.alias or []))
    if not alias:
        alias = registry_alias(args.ungated, args.gated)
    # the twin may rename a pin (TDER: D -> LI); map it back
    gports = {alias.get(p, p) for p in g_file[0]}
    if uports != gports:
        raise SystemExit(
            f"pin lists differ after aliases {alias}: "
            f"{sorted(uports ^ gports)}")

    dirs = port_directions(args.ungated, u_file[0], u_file[1])
    ins = [p for p in u_file[0] if dirs[p] != "output"]
    outs = [p for p in u_file[0] if dirs[p] == "output"]
    pins = split_roles(ins, ff)     # port order, so a seed is reproducible
    pins["out"] = outs
    u = (args.ungated, u_file[0], u_file[1], u_file[2])
    g = (args.gated, g_file[0], g_file[1], g_file[2])
    if not pins["data"]:
        raise SystemExit(f"{args.ungated} has no data pins to stimulate")
    print(f"pins: clock {pins['clock']}{pins['comp']}, "
          f"async {pins['async_high']}/{pins['async_low']}, "
          f"static {pins['static_low']}/{pins['static_high']}, "
          f"data {pins['data']}")

    if args.tc:
        return new_bench(args, u, g, pins, per, init_time, alias)

    with tempfile.TemporaryDirectory() as td:
        tb = Path(td) / "tb_ff_equiv.v"
        tb.write_text(gen_tb(u, g, pins, per, init_time,
                             args.changes, args.seed, alias))
        sim = str(Path(td) / "ff_equiv")
        cmd = (["iverilog"] + IVERILOG_FLAGS + ["-I", str(INC_DIR), "-o", sim]
               + [str(f) for f in dict.fromkeys((u[3], g[3]))] + [str(tb)])
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode:
            raise SystemExit("iverilog failed:\n" + r.stderr)
        print(f"testbench: {tb} (temporary; use --tc CASE --save to keep a bench)")
        r = subprocess.run(["vvp", sim], capture_output=True, text=True)
        has_chngs, has_state, count_clkb = body_flags(u, g)
        if not has_state:
            print("NOTE: an ungated model without STATE (old-style, e.g. "
                  "DG_TDR_6X2) skips the STATE/chngs checks", file=sys.stderr)
        ok = report(r.stdout, has_chngs, has_state, count_clkb, args)
    return 0 if ok else 1


def _provenance(u, g, per, init_time):
    return {"per_ps": per, "init_time_ps": init_time,
            "criteria_sha1": file_sha(CRITERIA),
            "iverilog_flags": IVERILOG_FLAGS,
            "models": {u[0]: {"file": str(u[3]), "sha1": module_sha(u[2])},
                       g[0]: {"file": str(g[3]), "sha1": module_sha(g[2])}}}


def new_bench(args, u, g, pins, per, init_time, alias):
    crit = load_criteria()
    per = verification_per(crit, per)
    tcs = crit["timing_cases"]
    if args.tc not in tcs:
        raise SystemExit(f"timing case {args.tc!r} not in {CRITERIA.name}: {sorted(tcs)}")
    tc = tcs[args.tc]
    phase = (float(tc["phase_per"]) if "phase_per" in tc
             else float(tc["phase_ps"]) / per)
    directed = None
    if args.directed:
        import ff_directed
        forced = {p: 0 for p in pins["async_high"] + pins["async_low"]}
        for p in forced:                       # R -> 0, S -> 1, INIT -> the static init value
            if p.upper().startswith("S"):
                forced[p] = 1
            elif p.upper().startswith("INIT"):
                forced[p] = 1 if pins["static_high"] else 0
        ev, run_end, directed = ff_directed.directed_events(
            pins, per, init_time, phase, ff_directed.next_function(u[0]), forced,
            args.max_simultaneous)
        print(f"directed: {directed['periods']} periods "
              f"({directed['path_cases']} path cases, {directed['setup_periods']} setup/async)")
    else:
        ev, run_end = tc_events(pins, per, init_time, phase, args.changes, args.seed)
    text = gen_tb_tc(u, g, pins, per, init_time, args.tc, phase, ev, run_end,
                     args.seed, alias)
    stim = {"ungated": u[0], "gated": g[0], "timing_case": args.tc,
            "phase_per": phase, "seed": args.seed,
            "periods": directed["periods"] if directed else args.changes,
            "alias": alias, "pins": pins} | _provenance(u, g, per, init_time) | \
        {"events_ps": {float(t): v for t, v in sorted(ev.items())},
         "run_end_ps": run_end} | ({"directed": directed} if directed else {})
    if args.save:
        bench = (DIRECTED_DIR if directed else BENCH_DIR) / g[0] / args.tc
        bench.mkdir(parents=True, exist_ok=True)
        (bench / "tb.v").write_text(text)
        wrt(bench / "stimulus.yml", stim)
        print(f"bench kept: {bench}")
        return finish(bench, u, g, pins, per, init_time, crit, stim)
    with tempfile.TemporaryDirectory() as td:
        (Path(td) / "tb.v").write_text(text)
        return finish(Path(td), u, g, pins, per, init_time, crit, stim, keep=False)


def verification_per(crit, library_per):
    """The verification clock period: verification.yml per_ps, else library.yml's."""
    return float(crit.get("per_ps") or library_per)


def rerun(bench, per, init_time, models):
    crit = load_criteria()
    per = verification_per(crit, per)
    stim = yaml.safe_load((bench / "stimulus.yml").read_text())
    stale = [k for k, now in (("per_ps", per), ("init_time_ps", init_time),
                              ("criteria_sha1", file_sha(CRITERIA)))
             if stim[k] != now]
    if stale:
        raise SystemExit(f"{bench}: {', '.join(stale)} changed since the bench "
                         "was built; regenerate it (--tc CASE --save)")
    u_file = find_module(stim["ungated"], models)
    g_file = find_module(stim["gated"], models)
    u = (stim["ungated"], u_file[0], u_file[1], u_file[2])
    g = (stim["gated"], g_file[0], g_file[1], g_file[2])
    for c in (u, g):
        if module_sha(c[2]) != stim["models"][c[0]]["sha1"]:
            print(f"NOTE: {c[0]} model changed since the bench was built")
    return finish(bench, u, g, stim["pins"], per, init_time, crit, stim)


def finish(bench, u, g, pins, per, init_time, crit, stim, keep=True):
    res = run_bench(bench, u, g, pins, per, init_time, crit)
    if stim.get("directed"):                   # coverage = every path case, not 2^n classes
        d = stim["directed"]
        res["coverage"] = {"path_cases": d["path_cases"], "path_targets": d["path_targets"],
                           "periods": d["periods"],
                           "async_exercised": res["async_checks"]["count"] > 0
                           and res["async_checks"]["ok"] == res["async_checks"]["count"]}
        res["coverage_pass"] = (d["path_cases"] == d["path_targets"]
                                and res["coverage"]["async_exercised"])
        res["pass"] = res["logic_pass"] and res["coverage_pass"] and res["timing_pass"]
    print_table(res, stim["timing_case"], per)
    if keep:
        wrt(bench / "results.yml",
            {"bench": str(bench.relative_to(SIMLIB)),
             "timing_case": stim["timing_case"]}
            | _provenance(u, g, per, init_time) | res)
        print(f"results: {bench / 'results.yml'}")
    return 0 if res["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())