#!/usr/bin/env python3
"""SPICE half of the flip-flop pair verification: the transistor circuits of
both cells under the stimulus of a kept iVerilog bench.

    vy ff_spice_bench.py TstSchems/tb_equiv/<GATED>/<CASE> [--netlist]

Each cell runs in its calibration testbench netlist (TST_<cell>: the DUT
with the IDL_INV1 + 5 fF dummy loads), driven by PWL sources built from the
bench's stimulus.yml events, so SPICE and iVerilog see the same input
sequence. The report (PowerConfig/verification.yml, approved 2026-10-20):

- logic: QP (and QN) just before every falling clock edge against the
  iVerilog STATE at that edge; any difference fails;
- timing: for every saved node and every edge, the time the node last came
  back inside +/-10 % VDD of its pre-edge value; slack = edge - that time;
  the minimum over nodes and edges is the figure of merit (to be
  maximized), with the deciding node named; below the approved limit fails. The gating
  cost is slack(ungated) - slack(gated).

The netlists, params.yml and options.yml are kept in <bench>/spice/ (made
once, or again with --netlist) so a re-run uses the same circuit; the raw
files are not kept. Results go to <bench>/spice/results.yml.
"""

import run_watch
run_watch.install()      # reports repeated reads and slow steps: docs/run_watch.md
import argparse
import re
import sys
import tempfile
from pathlib import Path
from lib.folders import NGSPICE_DIR, local
from string import Template

import numpy as np
import yaml

import ff_equivalence as fe
import timing_slack
from lib.templates import testbench_tb

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

SIMLIB = Path(__file__).resolve().parent
NGSPICE = NGSPICE_DIR
LIBRARY = SIMLIB / "PowerConfig/library.yml"
TR_PS = 1.0                 # input and clock transition time, as the testbenches' TR/TF

_PWL = "V${pin} ${net} 0 PWL(${points})"
_DC = "V${net} ${net} 0 ${val}"
_CLK = "V${net} ${net} 0 PULSE('VDD' 0 0 'TR' 'TF' '0.5*PER - TR' 'PER')"


def testbench_of(cell):
    """The registry's testbench for the cell -- a generated one may stand
    beside a hand-built TST_<cell> (TST_JKR_4X2_CAL, TST_DLUX_7X2_CAL) --
    else TST_<cell>."""
    from lib import flip_flops
    pair = flip_flops.allowed_cells().get(cell)
    for side in ("ungated", "gated"):
        if pair and pair[side]["cell"] == cell:
            return pair[side]["testbench"]
    return "TST_" + cell.removeprefix("DG_")


def ensure_netlists(spice, cells, cfg, again):
    """TST_<cell>.spice for each cell in spice/, from the km_tb_lib
    schematic; params.yml/options.yml from the gated cell's testbench."""
    from run_sim_ui import gen_spice_netlist
    root = local(cfg["symbol_root"])
    spice.mkdir(parents=True, exist_ok=True)
    for cell in cells:
        tb = testbench_of(cell)
        if again or not (spice / f"{tb}.spice").exists():
            sch = root / cfg["testbench_lib"] / "sch" / f"{tb}.sch"
            if gen_spice_netlist(sch, spice) is None:
                raise SystemExit(f"xschem could not netlist {sch}")
            print(f"netlist: {spice / (tb + '.spice')}")
    for name in ("params.yml", "options.yml"):
        if again or not (spice / name).exists():
            src = NGSPICE / testbench_of(cells[1]) / name
            (spice / name).write_text(src.read_text())


def check_conditions(spice, cfg, per):
    """The kept params/options must match the library's conditions; the
    clock period is the verification's (FCLK set from it)."""
    p = yaml.safe_load((spice / "params.yml").read_text())
    o = yaml.safe_load((spice / "options.yml").read_text())
    c = cfg["conditions"]
    bad = []
    if float(p["VDD"]) != float(c["vdd_v"]):
        bad.append(f"VDD {p['VDD']} != {c['vdd_v']}")
    if float(o["temp"]) != float(c["temp_c"]):
        bad.append(f"temp {o['temp']} != {c['temp_c']}")
    if bad:
        raise SystemExit(f"{spice}: params/options differ from library.yml: {bad}")
    p["FCLK"] = f"{1e12 / per:g}"
    return p, o


def dut_nets(netlist):
    """{subckt port: top net} for the flip-flop instance -- the one top-level
    instance that is not an IDL_* dummy load or a source (XDUT in the hand
    testbenches, XFF in gen_tst_schematic.py's) -- and the subckt name."""
    top = netlist.split("\n.subckt", 1)[0]
    toks = next(t for t in ([x for x in m.group(1).split() if "=" not in x]
                            for m in re.finditer(r"^X\S+\s+(.*)$", top, re.M))
                if not t[-1].upper().startswith(("IDL_", "S2DIFF")))
    sub = toks[-1]
    ports = re.search(r"^\.subckt\s+%s\s+(.*)$" % re.escape(sub), netlist, re.M).group(1).split()
    return dict(zip(ports, toks[:-1])), sub


def by_position(cell, nets):
    """Add the Verilog port names the subckt names differently (DUX/DLUX:
    model D0, symbol Q0). Pins connect by position (the symbol's
    sim_pinnumber order), so the Verilog port at index i is subckt port i."""
    vports, _, _ = fe.find_module(cell, fe.load_cfg()[2])
    sports = list(nets)
    if len(vports) != len(sports):
        raise SystemExit(f"{cell}: {len(vports)} Verilog ports, {len(sports)} subckt ports")
    return {**{v: nets[s] for v, s in zip(vports, sports) if v not in nets}, **nets}


def pin_net(pin, nets, pins):
    """The top net on a Verilog pin (the Verilog clock CP is the
    schematic's CLK). A CP/CN cell's testbench makes CP/CN from its own CLK
    through an S2DIFF_1X2: the clock is driven there, never on CP itself."""
    if pin in pins["clock"] and "__tb_clk__" in nets:
        return nets["__tb_clk__"]
    if pin in nets:
        return nets[pin]
    if pin in pins["clock"]:
        for p in ("CLK", "CP"):
            if p in nets:
                return nets[p]
    raise SystemExit(f"pin {pin} not on the DUT ports {sorted(nets)}")


def pwl_points(init, changes, vdd):
    """PWL points [(time, value)] (ps): each change is a TR ramp centred on
    its time."""
    pts = [("0", f"{init * vdd}")]
    v = init
    for t, nv in changes:
        pts += [(f"{t - TR_PS / 2:.3f}p", f"{v * vdd}"), (f"{t + TR_PS / 2:.3f}p", f"{nv * vdd}")]
        v = nv
    return pts


def pwl(init, changes, vdd):
    """PWL text (ps) from pwl_points."""
    return " ".join(f"{t} {v}" for t, v in pwl_points(init, changes, vdd))


def pin_waves(stim, params):
    """(pin, initial level, [(t_ps, level)]) for every driven pin but the
    clock: data and async pins from the bench's events. Async controls also
    reset the cell at the start (0 to RESET_TM), as the calibration
    testbenches do: the models start reset."""
    pins = stim["pins"]
    reset = float(str(params["RESET_TM"]).rstrip("p"))
    ev = {float(t): v for t, v in stim["events_ps"].items()}
    waves = []
    for pin in pins["data"] + pins["async_high"] + pins["async_low"] + \
            pins["static_low"] + pins["static_high"]:
        hi = pin in pins["async_high"]
        lo = pin in pins["async_low"]
        init = 1 if hi or pin in pins["static_high"] else 0
        ch = [(reset, 0)] if hi else []
        if lo:
            init, ch = 0, [(reset, 1)]
        ch += [(t, v[pin]) for t, v in sorted(ev.items()) if pin in v]
        waves.append((pin, init, ch))
    return waves


def sources(stim, nets, params):
    """Source lines: PWL for data and async pins (pin_waves), the library
    clock, the supplies."""
    pins, vdd = stim["pins"], float(params["VDD"])
    lines = []
    for pin, init, ch in pin_waves(stim, params):
        lines.append(setTmplt(_PWL, dict(pin=pin, net=pin_net(pin, nets, pins),
                                         points=pwl(init, ch, vdd))))
    for c in pins["clock"]:
        lines.append(setTmplt(_CLK, dict(net=pin_net(c, nets, pins))))
    lines += [setTmplt(_DC, dict(net="VDD", val="'VDD'")),
              setTmplt(_DC, dict(net="VSS", val="0"))]
    return "\n".join(lines)


def cell_nets(cell, netlist, stim):
    """{Verilog pin: top net} for the cell in its testbench netlist: the
    DUT's ports, the Verilog names by position, the testbench clock behind
    an S2DIFF_1X2, and the gated twin's renamed pins (stim alias)."""
    nets, _ = dut_nets(netlist)
    nets = by_position(cell, nets)
    top = netlist.split("\n.subckt", 1)[0]
    if re.search(r"^X\S+ CLK CP CN ", top, re.M):     # testbench S2DIFF_1X2: CLK -> CP/CN
        nets["__tb_clk__"] = "CLK"
    if cell == stim["gated"]:                        # the twin renames a pin (TDER: LI = D)
        for gpin, unet in (stim.get("alias") or {}).items():
            if unet not in nets and gpin in nets:
                nets[unet] = nets[gpin]
    return nets


def deck(tb, stim, nets, params, options, cfg, raw):
    from run_sim_ui import gen_options_lines, gen_param_lines
    return setTmplt(testbench_tb, dict(
        symbol_name=tb, options_lines=gen_options_lines(options),
        param_lines=gen_param_lines(params),
        analysis_csparams=f".csparam __tstop__={stim['run_end_ps']}p",
        source_lines=sources(stim, nets, params),
        set_lines="set numdgt=6", save_lines="save all",
        analysis_cmd=f"tran {cfg['conditions']['tran_step']} $&__tstop__",
        raw_file=raw))


def analyse(raw, stim, nets, expected, crit, vdd, per, init_time):
    allnames, data = timing_slack.read_raw(raw)
    t = data[:, allnames.index("time")] * 1e12
    wave = {n: data[:, j] for j, n in enumerate(allnames)
            if n != "time" and not n.lower().startswith("i(")
            and "#branch" not in n.lower()}
    names = list(wave)
    key = {n.lower(): n for n in names}
    v = lambda net: wave[key.get(f"v({net.lower()})", key.get(net.lower()))]
    clk = pin_net(stim["pins"]["clock"][0], nets, stim["pins"])
    edges = timing_slack.falling_edges(t, v(clk), vdd / 2, init_time + per / 2)
    excl = {f"v({clk.lower()})", clk.lower()} if crit["figure_of_merit"].get(
        "exclude_driven_clock") else set()
    excl |= {str(x).lower() for x in crit["spice"].get("exclude_nodes") or []}
    nodes = {n: w for n, w in wave.items() if n.lower() not in excl}
    band = float(crit["spice"]["band_vdd_fraction"]) * vdd
    per_edge, events = timing_slack.band_settling(t, nodes, edges, band, TR_PS)
    s = timing_slack.summary(per_edge, per, len(events))
    # logic: QP/QN just before each edge against the iVerilog STATE
    mism = []
    checked = 0
    qp, qn = nets.get("QP"), nets.get("QN")
    for e in edges:
        k = round(e / per) * per
        if k not in expected:
            continue
        checked += 1
        i = int(np.searchsorted(t, e - TR_PS)) - 1
        got = int(v(qp)[i] > vdd / 2)
        bad = got != expected[k] or (qn and int(v(qn)[i] > vdd / 2) == got)
        if bad:
            mism.append(f"edge {k:.0f} ps: QP={got} expected {expected[k]}")
    worst = sorted(per_edge.items(), key=lambda kv: (kv[1][0], kv[0]))[:10]
    if checked == 0:
        raise SystemExit("no SPICE edge matched an expected state: the logic check would be empty")
    return {"edges": len(edges), "edges_checked": checked, "logic_mismatches": len(mism),
            "first_mismatches": mism[:10],
            "min_slack_ps": s["min_slack_ps"], "min_slack_per": s.get("min_slack_per"),
            "node": s.get("node"), "edge_ps": s.get("edge_ps"),
            "worst_edges": [{"edge_ps": round(e, 3), "slack_ps": x[0], "node": x[1]}
                            for e, x in worst]}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("bench", help="a kept bench, TstSchems/tb_equiv/<GATED>/<CASE>")
    ap.add_argument("--netlist", action="store_true",
                    help="netlist the testbench schematics again")
    ap.add_argument("--timeout", type=float, default=1800)
    args = ap.parse_args(argv)

    from run_ngspice import load_models, run_batch_fifo
    bench = Path(args.bench).resolve()
    spice = bench / "spice"
    cfg = yaml.safe_load(LIBRARY.read_text())
    crit = fe.load_criteria()
    stim = yaml.safe_load((bench / "stimulus.yml").read_text())
    if stim["criteria_sha1"] != fe.file_sha(fe.CRITERIA):
        raise SystemExit(f"{bench}: the criteria changed since the bench was built")
    per, init_time = float(stim["per_ps"]), float(stim["init_time_ps"])
    cells = [stim["ungated"], stim["gated"]]
    ensure_netlists(spice, cells, cfg, args.netlist)
    params, options = check_conditions(spice, cfg, per)
    vdd = float(params["VDD"])
    expected = fe.edge_states(bench)
    if not expected:
        raise SystemExit(f"{bench}: no expected edge states from iVerilog")
    models = load_models()
    lim = fe.timing_limit_ps(crit, per)

    res = {"bench": str(bench.relative_to(SIMLIB)) if bench.is_relative_to(SIMLIB) else str(bench), "timing_case": stim["timing_case"],
           "criteria_sha1": stim["criteria_sha1"], "band_vdd_fraction":
           crit["spice"]["band_vdd_fraction"], "cells": {}}
    for cell in cells:
        tb = testbench_of(cell)
        netlist = (spice / f"{tb}.spice").read_text()
        res.setdefault("netlist_sha1", {})[tb] = fe.module_sha(netlist)
        nets = cell_nets(cell, netlist, stim)
        with tempfile.TemporaryDirectory() as td:
            raw = Path(td) / f"{tb}.raw"
            text = deck(tb, stim, nets, params, options, cfg, raw)
            (spice / f"{tb}_{stim['timing_case']}.sp").write_text(text)
            print(f"[ff_spice_bench] {tb}: ngspice …", flush=True)
            run_batch_fifo(text, models, cwd=str(spice), timeout=args.timeout)
            r = analyse(raw, stim, nets, expected, crit, vdd, per, init_time)
        r["pass"] = (r["logic_mismatches"] == 0 and r["min_slack_ps"] is not None
                     and r["min_slack_ps"] >= lim)
        res["cells"][cell] = r
    su, sg = (res["cells"][c]["min_slack_ps"] for c in cells)
    res["gating_cost_ps"] = round(su - sg, 3) if None not in (su, sg) else None
    res["pass"] = all(c["pass"] for c in res["cells"].values())
    fe.wrt(spice / f"results_{stim['timing_case']}.yml", res)

    print(f"\n  SPICE, timing case {stim['timing_case']} (band "
          f"±{crit['spice']['band_vdd_fraction']:.0%} VDD)")
    print(f"  {'cell':16s} {'edges':>6s} {'logic':>6s} {'min slack':>10s} {'PER':>6s}  node")
    for cell, c in res["cells"].items():
        print(f"  {cell:16s} {c['edges']:>6d} {c['logic_mismatches']:>6d} "
              f"{c['min_slack_ps']:>8.1f}ps {c['min_slack_per']:>6.3f}  {c['node']} "
              f"(edge {c['edge_ps']:.1f})  {'PASS' if c['pass'] else 'FAIL'}")
    print(f"  gating cost (slack ungated - gated): {res['gating_cost_ps']} ps  ->  "
          f"{'PASS' if res['pass'] else 'FAIL'}")
    print(f"results: {spice / ('results_' + stim['timing_case'] + '.yml')}")
    return 0 if res["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
