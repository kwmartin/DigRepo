#!/usr/bin/env python3
"""Static timing analysis of the std28 flip-flops from their characterized
blocks (PowerConfig/block_timing.yml). Plan:
~/.claude/plans/no-put-together-a-cached-tide.md, step 3.

    vy ff_sta.py                      # every flip-flop of the pair registry
    vy ff_sta.py DG_JKDUR_7X2 DG_JKDEUR_7X2

A flip-flop (docs/FlipFlop_101.md) is asynchronous logic in front of the master
latch, then the slave latch and the output buffer. All times are from the
falling CLK edge at the cell's clock pin (CLK, or CP for a CP/CN cell, whose
CP/CN come from an S2DIFF_1X2 as in the testbenches).

- The master latch closes at the earlier of CP falling and CN rising
  (transparent while CP & ~CN). Its setup, measured from CP in a bench with
  the S2DIFF_1X2 skew, is referred to that closing moment and applied to the
  cell's own clock feeder.
- A data input X changing at time a (after the previous falling edge) must
  reach the master's D by PER + t_close - t_su(D edge):
      t_latest(X, edge) = PER + t_close - t_su(D edge) - d(X -> D)
  d(X -> D) is the worst over the characterized arcs of every block on the
  way (each arc's worst side setting), tracking the edge through inverting
  stages. slack = t_latest - arrival, for TC_std (25 ps) and TC_late (56 ps).
- Gated twins: the same path continues from D through the EXOR to E, which
  must rise e_setup before the feeder's input falls.
- Feedback (JK, T, U cells): QP/QN start when the slave opens; they reach D
  through the logic and must arrive by the same limit.
- Clock to Q: CLK -> feeder -> slave (CP -> L1) -> output buffer -> QP/QN.
Verdict per timing case (PowerConfig/ff_sta_settings.yml): PASS if the
worst slack >= the margin (3 ps ungated, 6 ps gated: the largest optimistic
STA error in the SPICE validation), FAIL if < -fail margin (2 / 5 ps: the
largest pessimistic error), else SPICE (directed SPICE decides). Delay-vs-load/slope tables are for a later timing phase.
Results: PowerConfig/ff_sta.yml.
"""

import run_watch
run_watch.install()      # reports repeated reads and slow steps: docs/run_watch.md
import argparse
import re
import subprocess
import sys
from pathlib import Path
from lib.folders import local

import yaml

SIMLIB = Path(__file__).resolve().parent
LIB = local("~/.xschem/std28_lib")
BT = SIMLIB / "PowerConfig/block_timing.yml"
REG = SIMLIB / "PowerConfig/flip_flops.yml"
VER = SIMLIB / "PowerConfig/verification.yml"
OUT = SIMLIB / "PowerConfig/ff_sta.yml"
SETTINGS = yaml.safe_load((SIMLIB / "PowerConfig/ff_sta_settings.yml").read_text())
NETDIR = SIMLIB / "TstSchems/tb_timing/sta_netlists"
LATCHES = ("LTCHSN_4X1", "LTCHSN_6X1", "LTCHR_4X1")
CLOCKS = ("CLK", "CP")
ASYNC = ("R", "S", "INIT", "Q0", "D0")


def netlist(sym):
    """xschem netlist of the cell schematic <sym>.sch (kept in NETDIR)."""
    sch = next(iter(LIB.resolve().glob(f"*/sch/{sym}.sch")), None)
    if sch is None:
        raise SystemExit(f"{sym}: no schematic")
    NETDIR.mkdir(parents=True, exist_ok=True)
    out = NETDIR / f"{sym}.spice"
    for _ in range(2):
        subprocess.run(["xschem", "-q", "-x", "-n", "-s", "-o", str(NETDIR), sch.name],
                       cwd=sch.parent, capture_output=True, timeout=120)
        if out.exists() and out.stat().st_mtime >= sch.stat().st_mtime:
            break
    return out.read_text()


def parse(text):
    """(cell input pins, cell output pins, instances [(name, subckt, {pin: net})])."""
    ports = {m.group(1): m.group(2).split() for m in
             re.finditer(r"^\.subckt (\S+) (.*)$", text, re.M)}
    top = text.split("\n.subckt", 1)[0]
    ins = [m.group(1) for m in re.finditer(r"^\*\.ipin (\S+)", top, re.M)]
    outs = [m.group(1) for m in re.finditer(r"^\*\.opin (\S+)", top, re.M)]
    inst = []
    for ln in top.splitlines():
        if not ln.startswith("X"):
            continue
        f = [x for x in ln.split() if "=" not in x]
        sub = f[-1]
        if sub in ports:
            inst.append((f[0], sub, dict(zip(ports[sub], f[1:-1]))))
    return ins, outs, inst


def arcs_of(bt, sub):
    """{(input pin, input edge): {out edge: worst delay}} of a combinational
    block; a mux's QN pin uses its QP arcs (characterized with QN = ~QP)."""
    out = {}
    for a in (bt.get(sub) or {}).get("arcs") or []:
        if a["delay_ps"] is None:
            continue
        k = (a["input"], a["input_edge"])
        d = out.setdefault(k, {})
        d[a["out_edge"]] = max(d.get(a["out_edge"], 0.0), a["delay_ps"])
    for (pin, e), d in list(out.items()):
        if pin == "QP":
            out[("QN", "rise" if e == "fall" else "fall")] = dict(d)
    return out


def propagate(bt, inst, start):
    """Worst arrival {(net, edge): t} from start {(net, edge): t} through the
    combinational blocks (latches are not passed: they are clocked). A block
    whose output also drives an EXOR1_2X1 input (a gated twin's master D)
    uses its arcs measured at that load (<block>_EXOR), when characterized."""
    exor_in = {n for _x, sub, pins in inst if sub == "EXOR1_2X1"
               for pin, n in pins.items() if pin in ("A", "B")}
    arr = dict(start)
    todo = list(start)
    while todo:
        net, e = todo.pop()
        t0 = arr[(net, e)]
        for _name, sub, pins in inst:
            if sub in LATCHES:
                continue
            outp = pins.get("OUT")
            ac = arcs_of(bt, f"{sub}_EXOR" if outp in exor_in and f"{sub}_EXOR" in bt else sub)
            if outp is None:
                continue
            for pin, n in pins.items():
                if n != net or (pin, e) not in ac:
                    continue
                for oe, d in ac[(pin, e)].items():
                    k = (outp, oe)
                    if t0 + d > arr.get(k, -1e9):
                        arr[k] = t0 + d
                        todo.append(k)
    return arr


def latch_pins(sub, pins):
    """(D, CP, CN, QP) nets of a latch instance."""
    return pins["D"], pins["CP"], pins["CN"], pins["QP"]


def clock_times(bt, inst, master, cell_ins, sym=None):
    """Times (from the falling clock pin edge) of the master's CP falling and
    CN rising, the slave opening, and a description of the feeder."""
    _d, cp, cn, _q = latch_pins(*master[1:])
    by_out = {}
    for name, sub, pins in inst:
        for p_, n in pins.items():
            p_ = {"QP": "OP", "QN": "ON"}.get(p_, p_) if sub == "DIFF_BFR1" else p_      # its outputs are QP, QN
            if p_ in ("OUTP", "OUTN", "OUT", "OP", "ON"):
                by_out.setdefault(n, (name, sub, pins, p_))
    s2 = bt["S2DIFF_1X2"]["S1_clock_splitter"]
    tb_cp_fall, tb_cn_rise = s2["in_fall_to_outp_fall_ps"], s2["in_fall_to_outn_rise_ps"]  # testbench CP/CN

    def fall_rise(net):
        """(fall time, rise time) of a clock net after the clock pin falls."""
        if net == "CLK":
            return 0.0, None
        if net == "CP" and "CP" in cell_ins:                 # cell pin, from the testbench S2DIFF_1X2
            return tb_cp_fall, None
        if net == "CN" and "CN" in cell_ins:
            return None, tb_cn_rise
        name, sub, pins, port = by_out[net]
        if sub in ("S2DIFF_1X2", "S2DIFFB_1X2", "S2DIFF2_1X2"):   # S2DIFFB_1X2 == S2DIFF_1X2
            g = bt["S2DIFF2_1X2" if sub == "S2DIFF2_1X2" else "S2DIFF_1X2"]["S1_clock_splitter"]
            return (g["in_fall_to_outp_fall_ps"], None) if port == "OUTP" else (None, g["in_fall_to_outn_rise_ps"])
        if sub in ("SE2DIFFb_1X2", "SE2DIFF_1X2"):
            g = bt[sub]
            return (g["in_fall_to_outp_fall_ps"], None) if port == "OUTP" else (None, g["in_fall_to_outn_rise_ps"])
        if sub in ("DIFF_BFR3A", "DIFF_BFR1"):               # a buffer (TDR_6X2, TLDR_6X2): OP = DP, ON = DN
            g = bt[sub]["buffer"]
            if port == "OP":
                f, _ = fall_rise(pins["DP"])
                return f + g["in_fall_to_outp_fall_ps"], None
            _, r = fall_rise(pins["DN"])
            return None, r + g["in_fall_to_outn_rise_ps"]
        if sub == "DIFF_BFRE1":                              # OP = DP, ON = DN (gated)
            g = bt["DIFF_BFRE1"]
            if port == "OP":
                f, _ = fall_rise(pins["DP"])
                return f + g["in_fall_to_outp_fall_ps"], None
            _, r = fall_rise(pins["DN"])
            return None, r + g["in_fall_to_outn_rise_ps"]
        if sub in ("INV2_1X1", "INV4_1X1"):                  # RG_3X1, KM_DX_4X2: CLK -> CN -> CP
            # measured with its load in this cell (<block>@<symbol>) where characterized
            ac = arcs_of(bt, f"{sub}@{sym}" if f"{sub}@{sym}" in bt else sub)
            f, r = fall_rise(pins["IN"])
            if f is not None:
                return None, f + ac[("IN", "fall")]["rise"]
            return r + ac[("IN", "rise")]["fall"], None
        raise ValueError(f"clock net {net}: feeder {sub} not characterized")
    cp_fall, _ = fall_rise(cp)
    _, cn_rise = fall_rise(cn)
    feeder = sorted({by_out[n][1] for n in (cp, cn) if n in by_out})
    return cp_fall, cn_rise, feeder


def analyse(cell, sym, bt, per, tcs):
    ins, outs, inst = parse(netlist(sym))
    latches = [(n, s, p) for n, s, p in inst if s in LATCHES]
    qnets = {latch_pins(s, p)[3] for _n, s, p in latches}
    master = next(l for l in latches if latch_pins(l[1], l[2])[0] not in qnets)
    slave = next(l for l in latches if latch_pins(l[1], l[2])[0] == latch_pins(master[1], master[2])[3])
    lt = bt[master[1]]
    dnet, _cp, _cn, l0 = latch_pins(master[1], master[2])
    l1 = latch_pins(slave[1], slave[2])[3]
    cp_fall, cn_rise, feeder = clock_times(bt, inst, master, ins, sym)
    t_close = min(cp_fall, cn_rise)
    skew = lt["close_skew_ps"]
    su = {"rise": lt["d_rise"]["setup_ps"] - skew, "fall": lt["d_fall"]["setup_ps"] - skew}   # from closing
    limit = {e: per + t_close - su[e] for e in su}          # latest arrival at D, per D edge
    ex = next(((n, s, p) for n, s, p in inst if s == "EXOR1_2X1"), None)
    gated = ex is not None
    if gated:
        e_net = ex[2]["OUT"]
        gname = feeder[0] if feeder else "SE2DIFFb_1X2"
        gdat = bt[gname]
        # e_setup is from the feeder's input falling (CLK pin, or DP for DIFF_BFRE1)
        e_ref = 0.0 if gname in ("SE2DIFFb_1X2", "SE2DIFF_1X2") else \
            bt["S2DIFF_1X2"]["S1_clock_splitter"]["in_fall_to_outp_fall_ps"]
        corr = SETTINGS.get("e_path_correction_ps") or {}
        e_limit = {e: per + e_ref - gdat[f"e_setup_d_{e}"]["e_setup_ps"] - float(corr.get(e, 0.0))
                   for e in ("rise", "fall")}
    data = [p for p in ins if p not in CLOCKS + ASYNC + ("CN",) and p.upper() != "VDD,VSS"]
    res = {"cell": cell, "symbol": sym, "master": master[1], "feeder": feeder,
           "t_close_ps": round(t_close, 2), "setup_from_close_ps": {e: round(v, 2) for e, v in su.items()},
           "inputs": {}}
    for x in data:
        rows = []
        for e in ("rise", "fall"):
            arr = propagate(bt, inst, {(x, e): 0.0})
            for de in ("rise", "fall"):
                if (dnet, de) not in arr:
                    continue
                d = arr[(dnet, de)]
                tl = limit[de] - d
                path = "D"
                if gated and (e_net, "rise") in arr:
                    te = e_limit[de] - arr[(e_net, "rise")]
                    if te < tl:
                        tl, path = te, "E"
                rows.append({"edge": e, "d_edge": de, "delay_to_d_ps": round(d, 2), "limit": path,
                             "t_latest_ps": round(tl, 2),
                             **{f"slack_{k}_ps": round(tl - a, 2) for k, a in tcs.items()}})
        if rows:
            res["inputs"][x] = rows
    # feedback: the slave opens at the later of its CP (the master's CN net) rising
    # and its CN (the master's CP net) falling; L1 = open + CP -> L1; QP/QN after S2D
    sl = bt[slave[1]]
    t_open = max(cn_rise, cp_fall)
    t_l1 = {e: t_open + sl[f"d_{e}"]["cp_to_l1_ps"] for e in ("rise", "fall")}
    s2d = bt["S2DIFF_1X2"]["S2D_output_buffer"]
    out_nets = {}
    for _n, sub, pins in inst:
        if sub == "S2DIFF_1X2" and pins["IN"] == l1:
            out_nets[pins["OUTP"]] = {"rise": t_l1["rise"] + s2d["in_rise_to_outp_rise_ps"],
                                      "fall": t_l1["fall"] + s2d["in_fall_to_outp_fall_ps"]}
            out_nets[pins["OUTN"]] = {"fall": t_l1["rise"] + s2d["in_rise_to_outn_fall_ps"],
                                      "rise": t_l1["fall"] + s2d["in_fall_to_outn_rise_ps"]}
    res["clock_to_l1_ps"] = {e: round(v, 2) for e, v in t_l1.items()}
    res["clock_to_q_ps"] = {n: {e: round(v, 2) for e, v in d.items()} for n, d in out_nets.items()}
    start = {(l1, e): t for e, t in t_l1.items()}
    for n, d in out_nets.items():
        start.update({(n, e): t for e, t in d.items()})
    arr = propagate(bt, inst, start)
    fb = [(arr[(dnet, de)], de) for de in ("rise", "fall") if (dnet, de) in arr
          and arr[(dnet, de)] > max(start.get((dnet, de), -1e9), -1e8) and dnet not in (l1, *out_nets)]
    if fb:
        t, de = max(fb)
        res["feedback"] = {"arrival_at_d_ps": round(t, 2), "d_edge": de,
                           "slack_ps": round(limit[de] - t, 2)}
    res["worst"] = {k: min((r[f"slack_{k}_ps"] for rs in res["inputs"].values() for r in rs), default=None)
                    for k in tcs}
    fbs = res.get("feedback", {}).get("slack_ps")
    kind = "gated" if gated else "ungated"
    margin, fmargin = SETTINGS["margin_ps"][kind], SETTINGS["fail_margin_ps"][kind]
    res["margin_ps"], res["fail_margin_ps"] = margin, fmargin
    res["verdict"] = {}
    for k in tcs:
        w = min(x for x in (res["worst"][k], fbs) if x is not None)
        res["verdict"][k] = "PASS" if w >= margin else "FAIL" if w < -fmargin else "SPICE"
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cells", nargs="*", help="model names (default: every registered pair), or the symbol of a cell outside the registry")
    args = ap.parse_args(argv)
    bt = yaml.safe_load(BT.read_text())
    reg = yaml.safe_load(REG.read_text())
    ver = yaml.safe_load(VER.read_text())
    per = float(ver["per_ps"])
    tcs = {"TC_std": float(ver["timing_cases"]["TC_std"]["phase_per"]) * per,
           "TC_late": float(ver["timing_cases"]["TC_late"]["phase_ps"])}
    cells = {}
    for pair in reg.get("pairs") or []:
        for side in ("ungated", "gated"):
            cells[pair[side]["cell"]] = pair[side]["symbol"]
    todo = args.cells or list(cells)
    results = yaml.safe_load(OUT.read_text()) if OUT.exists() else {}
    for c in todo:
        try:
            r = analyse(c, cells.get(c, c), bt, per, tcs)    # not a registered pair: c is its symbol (KM_DX_4X2)
        except Exception as exc:                 # report and go on
            print(f"{c}: not analysed: {exc}")
            continue
        results[c] = r
        w = r["worst"]
        fb = r.get("feedback", {}).get("slack_ps")
        v = r["verdict"]
        print(f"{c:15s} slack TC_std {w['TC_std']:6.2f} {v['TC_std']:5s}  TC_late {w['TC_late']:6.2f} "
              f"{v['TC_late']:5s} (margin {r['margin_ps']:.0f})"
              + (f"  feedback {fb:6.2f}" if fb is not None else ""))
    OUT.write_text(yaml.safe_dump(results, sort_keys=False, width=110))
    print(f"results: {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
