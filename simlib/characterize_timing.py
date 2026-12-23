#!/usr/bin/env python3
"""Block timing characterization for static timing analysis of the
flip-flops (plan: ~/.claude/plans/no-put-together-a-cached-tide.md).

    vy characterize_timing.py LTCHSN_4X1          # run, analyse, record
    vy characterize_timing.py LTCHSN_4X1 --again  # re-analyse the kept raw

Settings are in PowerConfig/block_timing_arcs.yml; results go to
PowerConfig/block_timing.yml. The SPICE deck and raw file are kept in
TstSchems/tb_timing/<BLOCK>/ so a run can be audited and re-analysed.

LTCHSN_4X1 (the latch of every R/S flip-flop), master position:
  CLK -> S2DIFF_1X2 -> CP/CN -> latch; D driven by MXN1_3X1; QP (L0) loaded
  by the slave latch, which drives an S2DIFF_1X2 output buffer.
  Each test: a prep period sets D to the opposite value early; in the test
  period D changes delta before the falling CLK edge (delta < 0: after it).
  delta is measured from the latch's D pin (50 %) to its CP pin (50 %).
  - setup: the smallest delta > 0 from which on (larger delta) the new value
    is captured and QP settles (band) 2 ps before the next edge;
  - hold: the smallest h from which on (D changing h or more after the
    edge) the old value is held and QP stays in its band;
  - D -> QP while transparent, clock-open -> QP, and the clock -> QP
    push-out as delta shrinks.
"""

import run_watch
run_watch.install()      # reports repeated reads and slow steps: docs/run_watch.md
import argparse
import re
import sys
from pathlib import Path
from lib.folders import NGSPICE_DIR, local
from string import Template

import numpy as np
import yaml

import timing_slack
from lib.templates import testbench_tb

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

SIMLIB = Path(__file__).resolve().parent
NGSPICE = NGSPICE_DIR
ARCS = SIMLIB / "PowerConfig/block_timing_arcs.yml"
RESULTS = SIMLIB / "PowerConfig/block_timing.yml"
TB_DIR = SIMLIB / "TstSchems/tb_timing"
CONDITIONS_TB = NGSPICE / "TST_DLUR_6X2"          # params.yml / options.yml at library conditions
TR_PS = 1.0

_LATCH_TOP = """\
XS1 CLK CP CN VDD VSS S2DIFF_1X2
XDRV VDD DIN DIN D VDD VSS MXN1_3X1
XM D SN CP CN L0 VDD VSS LTCHSN_4X1
XSL L0 SN CN CP L1 VDD VSS LTCHSN_4X1
XO L1 QN QP VDD VSS S2DIFF_1X2"""
_PWL = "V${net} ${net} 0 PWL(${points})"
_CLK = "VCLK CLK 0 PULSE('VDD' 0 0 'TR' 'TF' '0.5*PER - TR' 'PER')"
_DC = "V${net} ${net} 0 ${val}"


def subckts(path):
    """Every .subckt ... .ends block of one xschem netlist or a list of them,
    each subckt name once (the first one found)."""
    paths = path if isinstance(path, list) else [path]
    seen, out = set(), []
    for pth in paths:
        text = local(pth).read_text()
        for m in re.finditer(r"^\.subckt (\S+).*?^\.ends", text, re.S | re.M):
            if m.group(1) not in seen:
                seen.add(m.group(1))
                out.append(m.group(0))
    return "\n".join(out)


def pwl(init, changes, vdd):
    pts = [f"0 {init * vdd}"]
    v = init
    for t, nv in changes:
        pts += [f"{t - TR_PS / 2:.3f}p {v * vdd}", f"{t + TR_PS / 2:.3f}p {nv * vdd}"]
        v = nv
    return " ".join(pts)


def latch_schedule(cfg, deltas=None):
    """Tests [(target, delta, prep_edge, test_edge)] and the D (pin) schedule.
    D = ~DIN through the (inverting) driver; its delay is measured, not assumed."""
    per = float(cfg["per_ps"])
    if deltas is None:
        g = cfg["delta_ps"]
        deltas = list(np.round(np.arange(g["start"], g["stop"] - 1e-9, -g["step"]), 3))
        deltas += [float(x) for x in cfg.get("extra_delta_ps") or []]
    tests, din, k = [], [], 2
    for d in deltas:
        for target in (1, 0):
            tp, tt = k * per, (k + 1) * per
            din.append((tp - 75.0, target))        # D = 1 - target (DIN = target)
            din.append((tt - d - 5.0, 1 - target))  # D = target, ~5 ps driver delay
            tests.append({"target": target, "delta_sched": d, "prep_edge": tp,
                          "test_edge": tt})
            k += 2
    return tests, din, (k + 1) * per


def run_latch(cfg, arcs, params, options, work, models, again, block="LTCHSN_4X1",
              deltas=None, tag="", rows_only=False):
    """One latch run. The surroundings come from cfg['top'] (LTCHSN_4X1: the
    built-in _LATCH_TOP); the async input is pulsed active at the start
    (cfg['start_pulse'], default SN low) and held inactive."""
    from run_ngspice import run_batch_fifo
    from run_sim_ui import gen_options_lines, gen_param_lines
    tests, din, t_end = latch_schedule(cfg, deltas)
    vdd = float(params["VDD"])
    name = f"{block}{tag}"
    raw = work / f"{name}.raw"
    if not again:
        reset = float(str(params["RESET_TM"]).rstrip("p"))
        top = cfg.get("top", _LATCH_TOP)
        (work / f"{name}_TB.spice").write_text(
            subckts(cfg.get("netlist_source", arcs["netlist_source"])) + "\n" + top + "\n")
        sp = cfg.get("start_pulse", {"net": "SN", "active": 0})
        act = int(sp["active"])
        src = [setTmplt(_PWL, dict(net="DIN", points=pwl(1, din, vdd))),
               setTmplt(_PWL, dict(net=sp["net"], points=pwl(act, [(reset, 1 - act)], vdd))),
               _CLK,
               setTmplt(_DC, dict(net="VDD", val="'VDD'")),
               setTmplt(_DC, dict(net="VSS", val="0"))]
        src += [setTmplt(_DC, dict(net=n, val=f"{float(v) * vdd}")) for n, v in (cfg.get("dc") or {}).items()]
        src = "\n".join(src)
        step = arcs["tran_max_step"]
        text = setTmplt(testbench_tb, dict(
            symbol_name=f"{name}_TB", options_lines=gen_options_lines(options),
            param_lines=gen_param_lines(params),
            analysis_csparams=f".csparam __tstop__={t_end}p",
            source_lines=src, set_lines="set numdgt=6",
            save_lines="save v(clk) v(d) v(l0) v(l1) v(cp) v(cn)",
            analysis_cmd=f"tran {step} $&__tstop__ 0 {step}",
            raw_file=raw))
        (work / f"{name}_run.sp").write_text(text)
        print(f"[characterize_timing] {name}: {len(tests)} tests, {t_end / 1000:.1f} ns", flush=True)
        run_batch_fifo(text, models, cwd=str(work), timeout=3600)
    rows = analyse_latch(cfg, arcs, tests, raw, vdd, rows_only=True)
    return rows if rows_only else summarize_latch(rows, float(cfg["pushout_limit_ps"]))


def run_latch_coarse_fine(cfg, arcs, params, options, work, models, again, block):
    """Coarse sweep, then a fine one around the setup, capture and hold
    boundaries it finds (and the baseline / transparent / clock-open points)."""
    g = cfg["coarse_ps"]
    coarse = list(np.round(np.arange(g["start"], g["stop"] - 1e-9, -g["step"]), 3))
    coarse += [float(x) for x in cfg.get("extra_delta_ps") or []]
    rows = run_latch(cfg, arcs, params, options, work, models, again, block, coarse,
                     "_coarse", rows_only=True)
    s = summarize_latch(rows, float(cfg["pushout_limit_ps"]))
    off = float(np.median([r["delta"] - r["delta_sched"] for r in rows]))   # measured - scheduled
    st, win = float(cfg["fine_step_ps"]), float(cfg["fine_window_ps"])
    fine = set()
    for k in ("d_rise", "d_fall"):
        for b in (s[k]["setup_ps"], s[k]["capture_limit_ps"],
                  -s[k]["hold_ps"] if s[k]["hold_ps"] is not None else None):
            if b is not None:
                fine |= {round(b - off + d, 3) for d in np.arange(-win, win + 1e-9, st)}
    fine = sorted(fine, reverse=True)
    rows += run_latch(cfg, arcs, params, options, work, models, again, block, fine,
                      "_fine", rows_only=True)
    out = summarize_latch(rows, float(cfg["pushout_limit_ps"]))
    out["sweep"] = {"coarse_tests": len(coarse) * 2, "fine_tests": len(fine) * 2,
                    "coarse_step_ps": g["step"], "fine_step_ps": st}
    return out


def crossings(t, v, level, rising):
    s = v - level
    idx = np.nonzero((s[:-1] < 0) & (s[1:] >= 0) if rising else (s[:-1] > 0) & (s[1:] <= 0))[0]
    return t[idx] + (t[idx + 1] - t[idx]) * (-s[idx]) / (s[idx + 1] - s[idx])


def analyse_latch(cfg, arcs, tests, raw, vdd, rows_only=False):
    names, data = timing_slack.read_raw(raw)
    t = data[:, names.index("time")] * 1e12
    w = {n.lower(): data[:, j] for j, n in enumerate(names)}
    v = lambda n: w[f"v({n})"]
    half, band = vdd / 2, float(arcs["band_vdd_fraction"]) * vdd
    per = float(cfg["per_ps"])
    # times from the latch's own CP pin (designer, 2026-10-21): it closes on CP
    # falling, opens on CP rising; the splitter is a block of its own
    clk_fall = crossings(t, v("cp"), half, False)
    clk_rise = crossings(t, v("cp"), half, True)
    near = lambda arr, x, win: arr[np.argmin(np.abs(arr - x))] if len(arr) and \
        np.min(np.abs(arr - x)) < win else None
    cap = float(cfg["capture_at_ps"])
    lim = float(cfg["settle_limit_before_next_edge_ps"])
    rows = []
    for ts in tests:
        T = near(clk_fall, ts["test_edge"] + 6.0, 6.0)
        dsched = ts["test_edge"] - ts["delta_sched"]
        tD = near(crossings(t, v("d"), half, ts["target"] == 1), dsched, 20.0)
        if T is None or tD is None:
            continue
        i_cap = np.searchsorted(t, T + cap)
        l0 = v("l0")
        got = int(l0[i_cap] > half)
        new = got == ts["target"]
        final = vdd * got
        win = (t >= tD) & (t <= T + per - lim)
        out = np.nonzero(np.abs(l0[win] - final) > band)[0]
        settle = t[win][out[-1]] if len(out) else tD
        lx = crossings(t, l0, half, ts["target"] == 1)
        lx = lx[(lx >= tD - 1) & (lx <= T + cap)]
        # hold: old value kept and L0 never left the old value's band after the edge
        old = vdd * (1 - ts["target"])
        after = (t >= T) & (t <= T + cap)
        glitch = float(np.max(np.abs(l0[after] - old))) if after.any() else 0.0
        l1x = crossings(t, v("l1"), half, ts["target"] == 1)
        l1x = l1x[(l1x > T - 60) & (l1x < T + 60)]
        rise_before = clk_rise[clk_rise < T]
        cnr = crossings(t, v("cn"), half, True)
        cnr = cnr[(cnr > T - 15) & (cnr < T + 15)]
        rows.append({
            "close_skew": round(float(T - cnr[np.argmin(np.abs(cnr - T))]), 3) if len(cnr) else None,
            "target": ts["target"], "delta": round(float(T - tD), 3),
            "delta_sched": ts["delta_sched"],
            "captured_new": bool(new),
            "settled_ok": bool(settle <= T + per - lim),
            "held_old": bool(got != ts["target"] and glitch <= band),
            "t_q_after_edge": round(float(lx[0] - T), 3) if len(lx) else None,
            "t_l1_after_edge": round(float(l1x[0] - T), 3) if len(l1x) else None,
            "t_q_after_d": round(float(lx[0] - tD), 3) if len(lx) else None,
            "t_q_after_open": round(float(lx[0] - rise_before[-1]), 3)
            if len(lx) and len(rise_before) else None})
    if rows_only:
        return rows
    return summarize_latch(rows, float(cfg["pushout_limit_ps"]))


def summarize_latch(rows, pushout_limit):
    sk = [r["close_skew"] for r in rows if r.get("close_skew") is not None]
    out = {"tests": len(rows), "pushout_limit_ps": pushout_limit,
           # CP falling minus CN rising at the closing edge, in this bench: the
           # latch closes at the earlier of the two (transparent while CP & ~CN)
           "close_skew_ps": round(float(np.median(sk)), 2) if sk else None}
    for target, name in ((1, "rise"), (0, "fall")):
        r = sorted((x for x in rows if x["target"] == target), key=lambda x: -x["delta"])
        # setup: walking down from the largest delta, the last delta still passing
        su = None
        for x in r:
            if x["delta"] <= 0:
                break
            if x["captured_new"] and x["settled_ok"]:
                su = x["delta"]
            else:
                break
        # hold: walking up from the most negative delta (D after CP), the last
        # still holding; it may lie at delta > 0 (negative hold: D may change
        # that long before CP falls and the old value is still held)
        hd = None
        for x in reversed(r):
            if x["held_old"]:
                hd = -x["delta"]
            else:
                break
        base = [x["t_l1_after_edge"] for x in r if 25 <= x["delta"] <= 45 and x["t_l1_after_edge"]]
        base = float(np.median(base)) if base else None
        # setup by push-out: walking down, the last delta whose L1 delay is within the limit
        sp = None
        for x in r:
            if x["delta"] <= 0 or base is None:
                break
            if x["captured_new"] and x["t_l1_after_edge"] is not None and \
                    x["t_l1_after_edge"] - base <= pushout_limit:
                sp = x["delta"]
            else:
                break
        transp = [x["t_q_after_d"] for x in r if 30 <= x["delta"] <= 45 and x["t_q_after_d"]]
        opened = [x["t_q_after_open"] for x in r if x["delta"] > 60 and x["t_q_after_open"]]
        out[f"d_{name}"] = {
            "setup_ps": sp, "capture_limit_ps": su, "hold_ps": hd,
            "cp_to_l1_ps": round(base, 2) if base is not None else None,
            "d_to_q_transparent_ps": round(float(np.median(transp)), 2) if transp else None,
            "cp_open_to_q_ps": round(float(np.median(opened)), 2) if opened else None,
            "pushout": [{"delta_ps": x["delta"], "l0_after_edge_ps": x["t_q_after_edge"],
                         "l1_after_edge_ps": x["t_l1_after_edge"],
                         "captured_new": x["captured_new"]}
                        for x in r if -2 <= x["delta"] <= 20]}
    return out


_SPLIT_TOP = """\
XS1 CLK CP CN VDD VSS S2DIFF_1X2
XM D SN CP CN L0 VDD VSS LTCHSN_4X1
XSL L0 SN CN CP L1 VDD VSS LTCHSN_4X1
XS2D L1 OUTP OUTN VDD VSS S2DIFF_1X2
XIDLP OUTP OUTP_L VDD VSS IDL_INV1 IR=75u IF=75u
CLDP OUTP_L VSS 5F m=1
XIDLN OUTN OUTN_L VDD VSS IDL_INV1 IR=75u IF=75u
CLDN OUTN_L VSS 5F m=1"""


def run_splitter(cfg, arcs, params, options, work, models, again, block="S2DIFF_1X2"):
    """A splitter / differential buffer in its contexts (block_timing_arcs.yml):
    cfg 'top' (default: S2DIFF_1X2 as S1 and as S2D) and cfg 'contexts'
    [{name, in_p, in_n, out_p, out_n, n_inverted}] (default: S1 and S2D)."""
    from run_ngspice import run_batch_fifo
    from run_sim_ui import gen_options_lines, gen_param_lines
    per, n = float(cfg["per_ps"]), int(cfg["periods"])
    vdd = float(params["VDD"])
    raw = work / f"{block}.raw"
    t_end = (n + 1) * per
    if not again:
        reset = float(str(params["RESET_TM"]).rstrip("p"))
        (work / f"{block}_TB.spice").write_text(
            subckts(cfg["netlist_source"]) + "\n" + cfg.get("top", _SPLIT_TOP) + "\n")
        # D toggles every period in the clock-low phase, so L1 toggles at each falling CP
        d = [(k * per + 25.0, (k + 1) % 2) for k in range(1, n)]
        src = "\n".join([
            setTmplt(_PWL, dict(net="D", points=pwl(0, d, vdd))),
            setTmplt(_PWL, dict(net="SN", points=pwl(0, [(reset, 1)], vdd))),
            _CLK,
            setTmplt(_DC, dict(net="VDD", val="'VDD'")),
            setTmplt(_DC, dict(net="VSS", val="0"))])
        step = arcs["tran_max_step"]
        text = setTmplt(testbench_tb, dict(
            symbol_name=f"{block}_TB", options_lines=gen_options_lines(options),
            param_lines=gen_param_lines(params),
            analysis_csparams=f".csparam __tstop__={t_end}p",
            source_lines=src, set_lines="set numdgt=6",
            save_lines="save v(clk) v(cp) v(cn) v(l1) v(outp) v(outn)"
            + "".join(f" v({n})" for n in cfg.get("save_extra") or []),
            analysis_cmd=f"tran {step} $&__tstop__ 0 {step}", raw_file=raw))
        (work / f"{block}_run.sp").write_text(text)
        run_batch_fifo(text, models, cwd=str(work), timeout=1800)
    names, data = timing_slack.read_raw(raw)
    t = data[:, names.index("time")] * 1e12
    w = {nm.lower(): data[:, j] for j, nm in enumerate(names)}
    v = lambda nm: w[f"v({nm})"]
    half = vdd / 2

    def arc(src_net, rising, dst_net, dst_rising):
        e = crossings(t, v(src_net), half, rising)
        x = crossings(t, v(dst_net), half, dst_rising)
        d = [x[(x > a) & (x < a + per / 2)][0] - a for a in e[2:-1]
             if ((x > a) & (x < a + per / 2)).any()]
        return round(float(np.median(d)), 2) if d else None

    def slope(net, rising):
        """10-90 % transition time of a net, median over its edges."""
        lo, hi = 0.1 * vdd, 0.9 * vdd
        a = crossings(t, v(net), lo if rising else hi, rising)
        b = crossings(t, v(net), hi if rising else lo, rising)
        d = [b[b > x][0] - x for x in a[2:-1] if (b > x).any() and b[b > x][0] - x < 30]
        return round(float(np.median(d)), 2) if d else None
    out = {}
    ctxs = cfg.get("contexts") or [
        {"name": "S1_clock_splitter", "in_p": "clk", "in_n": "clk", "out_p": "cp", "out_n": "cn", "n_inverted": True},
        {"name": "S2D_output_buffer", "in_p": "l1", "in_n": "l1", "out_p": "outp", "out_n": "outn", "n_inverted": True}]
    for c_ in ctxs:
        ctx, inp, inn, op, on, ninv = (c_["name"], c_["in_p"], c_["in_n"], c_["out_p"], c_["out_n"],
                                       c_.get("n_inverted", True))
        # keys as the S2DIFF ones: 'in_rise' = the input of OUTP rising; OUTN's
        # input edge is the opposite one when OUTN is inverting
        r = {"in_rise_to_outp_rise_ps": arc(inp, True, op, True),
             "in_fall_to_outp_fall_ps": arc(inp, False, op, False),
             "in_rise_to_outn_fall_ps": arc(inn, True, on, False) if ninv else arc(inn, False, on, False),
             "in_fall_to_outn_rise_ps": arc(inn, False, on, True) if ninv else arc(inn, True, on, True),
             "in_slope_rise_ps": slope(inp, True), "in_slope_fall_ps": slope(inp, False)}
        r["skew_at_in_rise_ps"] = round(r["in_rise_to_outn_fall_ps"] - r["in_rise_to_outp_rise_ps"], 2)
        r["skew_at_in_fall_ps"] = round(r["in_fall_to_outn_rise_ps"] - r["in_fall_to_outp_fall_ps"], 2)
        out[ctx] = r
    return out


_GATED_TOP = """\
XEX EIN VSS E VDD VSS EXOR1_2X1
XS1 CLK E CP CN VDD VSS SE2DIFFb_1X2
XDRV VDD DIN DIN D VDD VSS MXN1_3X1
XM D SN CP CN L0 VDD VSS LTCHSN_4X1
XSL L0 SN CN CP L1 VDD VSS LTCHSN_4X1
XO L1 QN QP VDD VSS S2DIFF_1X2"""


def gated_schedule(cfg):
    """Per test (two periods): prep -- E high early, D = v captured at its
    edge; after it (low phase) E low and D = ~v; test -- E rises delta before
    the falling edge. Then 4 periods with E falling while CLK is high."""
    per = float(cfg["per_ps"])
    g = cfg["delta_ps"]
    deltas = list(np.round(np.arange(g["start"], g["stop"] - 1e-9, -g["step"]), 3))
    tests, ein, din, k = [], [], [], 2
    for d in deltas:
        for target in (1, 0):
            tp, tt = k * per, (k + 1) * per
            v = 1 - target
            ein.append((tp - 90.0, 1))
            din.append((tp - 85.0, 1 - v))         # D = v (DIN inverted by the driver)
            ein.append((tp + 10.0, 0))
            din.append((tp + 15.0, 1 - target))    # D = target, E low: master closed
            ein.append((tt - d - 3.0, 1))          # E rises ~delta before the edge
            tests.append({"target": target, "delta_sched": d, "test_edge": tt})
            k += 2
    efall = []
    for j in range(4):                              # E high, then falling while CLK high
        tp = (k + j) * per
        ein.append((tp + 10.0, 1))
        ein.append((tp + 75.0, 0))
        efall.append(tp + 75.0)
    k += 4
    return tests, ein, din, efall, (k + 1) * per


def run_gated(cfg, arcs, params, options, work, models, again, block="SE2DIFFb_1X2"):
    """Gated clock feeder (SE2DIFFb_1X2; DIFF_BFRE1 with cfg 'top'). Arcs and the
    E setup are timed from cfg 'ref_net' (default: the CLK pin); OUTP arcs from
    'in_p', OUTN arcs from 'in_n' ('in_n_inverted': OUTN moves opposite to it)."""
    from run_ngspice import run_batch_fifo
    from run_sim_ui import gen_options_lines, gen_param_lines
    tests, ein, din, efall, t_end = gated_schedule(cfg)
    vdd = float(params["VDD"])
    per = float(cfg["per_ps"])
    raw = work / f"{block}.raw"
    ref, in_p, in_n = cfg.get("ref_net", "clk"), cfg.get("in_p", "clk"), cfg.get("in_n", "clk")
    n_inv = bool(cfg.get("in_n_inverted", True))
    if not again:
        reset = float(str(params["RESET_TM"]).rstrip("p"))
        (work / f"{block}_TB.spice").write_text(
            subckts(cfg["netlist_source"]) + "\n" + cfg.get("top", _GATED_TOP) + "\n")
        evs = sorted(ein)
        src = "\n".join([
            setTmplt(_PWL, dict(net="EIN", points=pwl(0, evs, vdd))),
            setTmplt(_PWL, dict(net="DIN", points=pwl(1, sorted(din), vdd))),
            setTmplt(_PWL, dict(net="SN", points=pwl(0, [(reset, 1)], vdd))),
            _CLK,
            setTmplt(_DC, dict(net="VDD", val="'VDD'")),
            setTmplt(_DC, dict(net="VSS", val="0"))])
        step = arcs["tran_max_step"]
        text = setTmplt(testbench_tb, dict(
            symbol_name=f"{block}_TB", options_lines=gen_options_lines(options),
            param_lines=gen_param_lines(params),
            analysis_csparams=f".csparam __tstop__={t_end}p",
            source_lines=src, set_lines="set numdgt=6",
            save_lines="save " + " ".join(f"v({n})" for n in dict.fromkeys(
                ["clk", "e", "cp", "cn", "d", "l0", "l1", ref, in_p, in_n])),
            analysis_cmd=f"tran {step} $&__tstop__ 0 {step}", raw_file=raw))
        (work / f"{block}_run.sp").write_text(text)
        print(f"[characterize_timing] {block}: {len(tests)} tests, {t_end / 1000:.1f} ns", flush=True)
        run_batch_fifo(text, models, cwd=str(work), timeout=3600)
    names, data = timing_slack.read_raw(raw)
    t = data[:, names.index("time")] * 1e12
    w = {nm.lower(): data[:, j] for j, nm in enumerate(names)}
    v = lambda nm: w[f"v({nm})"]
    half = vdd / 2
    cf, cr = crossings(t, v(ref), half, False), crossings(t, v(ref), half, True)
    pf, pr = crossings(t, v(in_p), half, False), crossings(t, v(in_p), half, True)
    nf, nr = crossings(t, v(in_n), half, False), crossings(t, v(in_n), half, True)
    er, ef = crossings(t, v("e"), half, True), crossings(t, v("e"), half, False)
    near = lambda arr, x, win: arr[np.argmin(np.abs(arr - x))] if len(arr) and \
        np.min(np.abs(arr - x)) < win else None
    first_after = lambda arr, a, lim: (arr[(arr > a) & (arr < a + lim)][0] - a) \
        if ((arr > a) & (arr < a + lim)).any() else None
    cap, lim_po = float(cfg["capture_at_ps"]), float(cfg["pushout_limit_ps"])
    cpr, cpf = crossings(t, v("cp"), half, True), crossings(t, v("cp"), half, False)
    cnr, cnf = crossings(t, v("cn"), half, True), crossings(t, v("cn"), half, False)
    rows, in_arcs, e_arcs = [], {"p_r": [], "p_f": [], "n_f": [], "n_r": []}, {"p_r": [], "n_f": []}
    for ts in tests:
        T = near(cf, ts["test_edge"] + cfg.get("ref_offset_ps", 0.0), 6.0)
        tE = near(er, ts["test_edge"] - ts["delta_sched"], 10.0)
        if T is None or tE is None:
            continue
        got = int(v("l0")[np.searchsorted(t, T + cap)] > half)
        l1 = crossings(t, v("l1"), half, ts["target"] == 1)
        d1 = first_after(l1, T - 30, 90)
        rows.append({"target": ts["target"], "delta": round(float(T - tE), 3),
                     "captured_new": got == ts["target"],
                     "l1_after_edge": None if d1 is None else round(float(d1 - 30), 3)})
        # prep period: E high around both CLK edges -> IN -> OUT arcs
        tp = ts["test_edge"] - per
        o = cfg.get("ref_offset_ps", 0.0)
        ap_, bp_ = near(pr, tp - per / 2 + o, 6.0), near(pf, tp + o, 6.0)
        an_, bn_ = (near(nr, tp - per / 2 + o, 6.0), near(nf, tp + o, 6.0)) if n_inv else \
            (near(nf, tp - per / 2 + o, 6.0), near(nr, tp + o, 6.0))
        for key, arr, ref in (("p_r", cpr, ap_), ("n_f", cnf, an_), ("p_f", cpf, bp_), ("n_r", cnr, bn_)):
            if ref is not None:
                x = first_after(arr, ref, 30)
                if x is not None:
                    in_arcs[key].append(x)
        # E rising while CLK is high -> E -> OUT arcs
        if 5 < T - tE < 45:
            for key, arr in (("p_r", cpr), ("n_f", cnf)):
                x = first_after(arr, tE, 30)
                if x is not None:
                    e_arcs[key].append(x)
    ef_arcs = {"p_f": [], "n_r": []}
    for te in efall:
        x0 = near(ef, te + 3.0, 10.0)
        if x0 is not None:
            for key, arr in (("p_f", cpf), ("n_r", cnr)):
                x = first_after(arr, x0, 30)
                if x is not None:
                    ef_arcs[key].append(x)
    med = lambda a: round(float(np.median(a)), 2) if a else None
    out = {"context": cfg.get("context", "gated twin clock feeder: CLK in, E from EXOR1_2X1, "
                              "master+slave clock pins"),
           "in_rise_to_outp_rise_ps": med(in_arcs["p_r"]), "in_fall_to_outp_fall_ps": med(in_arcs["p_f"]),
           "in_rise_to_outn_fall_ps": med(in_arcs["n_f"]), "in_fall_to_outn_rise_ps": med(in_arcs["n_r"]),
           "e_rise_to_outp_rise_ps": med(e_arcs["p_r"]), "e_rise_to_outn_fall_ps": med(e_arcs["n_f"]),
           "e_fall_to_outp_fall_ps": med(ef_arcs["p_f"]), "e_fall_to_outn_rise_ps": med(ef_arcs["n_r"])}
    out["skew_at_in_rise_ps"] = round(out["in_rise_to_outn_fall_ps"] - out["in_rise_to_outp_rise_ps"], 2)
    out["skew_at_in_fall_ps"] = round(out["in_fall_to_outn_rise_ps"] - out["in_fall_to_outp_fall_ps"], 2)
    for target, name in ((1, "d_rise"), (0, "d_fall")):
        r = sorted((x for x in rows if x["target"] == target), key=lambda x: -x["delta"])
        base = [x["l1_after_edge"] for x in r if 55 <= x["delta"] <= 61 and x["l1_after_edge"] is not None]
        base = float(np.median(base)) if base else None
        su = cl = None
        pushout_ok = True
        for x in r:                                  # walking down from E early
            if not x["captured_new"]:
                break
            cl = x["delta"]
            pushout_ok = pushout_ok and base is not None and x["l1_after_edge"] is not None \
                and x["l1_after_edge"] - base <= lim_po
            if pushout_ok:
                su = x["delta"]
        out[f"e_setup_{name}"] = {
            "e_setup_ps": su, "capture_limit_ps": cl,
            "clk_to_l1_ps": round(base, 2) if base is not None else None,
            "pushout": [{"delta_ps": x["delta"], "l1_after_edge_ps": x["l1_after_edge"],
                         "captured_new": x["captured_new"]} for x in r if x["delta"] <= 45]}
    return out


def comb_schedule(f, inputs, slot, all_sides=False):
    """For each input X: one setting of the others that lets X change OUT
    (from the Verilog function), then X toggled up and down. Returns the pin
    schedule {pin: [(t, v)]} and the measured toggles [(t, pin, out_after)]."""
    sched = {p: [] for p in inputs}
    cur = {p: 0 for p in inputs}
    toggles, t = [], slot
    for x in inputs:
        others = [p for p in inputs if p != x]
        sides = [{p: (m >> i) & 1 for i, p in enumerate(others)} for m in range(2 ** len(others))]
        sides = [sd for sd in sides if f(sd | {x: 0}) != f(sd | {x: 1})]
        for side in (sides if all_sides else sides[:1]):
            for p, val in (side | {x: 0}).items():  # set up the others (and X = 0)
                if cur[p] != val:
                    sched[p].append((t, val))
                    cur[p] = val
            t += slot
            for val in (1, 0):                       # X up, then down
                sched[x].append((t, val))
                cur[x] = val
                toggles.append((t, x, f(cur), {p: cur[p] for p in others}))
                t += slot
    return sched, toggles, t + slot


def run_comb(cfg, arcs, params, options, work, models, again, block):
    from run_ngspice import run_batch_fifo
    from run_sim_ui import gen_options_lines, gen_param_lines
    import ff_directed
    f = ff_directed.parse_next(cfg["function"])
    inputs = list(cfg["inputs"])
    vdd = float(params["VDD"])
    slot = 50.0
    sched, toggles, t_end = comb_schedule(f, inputs, slot, bool(cfg.get("all_sides")))
    raw = work / f"{block}.raw"
    if not again:
        drivers = "\n".join(f"XDRV_{p} {p}_N {p} VDD VSS INV2_1X1" for p in inputs)
        top = "\n".join([cfg["instance"], cfg["load"], drivers, cfg.get("extra", ""),
                          "VCLKL CLKL 0 0" if "CLKL" in cfg["load"] else ""])
        (work / f"{block}_TB.spice").write_text(
            subckts(cfg.get("netlist_source", arcs["combinational_netlist_source"])) + "\n" + top + "\n")
        src = [setTmplt(_PWL, dict(net=f"{p}_N", points=pwl(1, [(tt, 1 - v) for tt, v in sched[p]], vdd)))
               for p in inputs]           # the driver inverts: pin = ~PWL
        src += [setTmplt(_DC, dict(net="VDD", val="'VDD'")), setTmplt(_DC, dict(net="VSS", val="0"))]
        step = arcs["tran_max_step"]
        text = setTmplt(testbench_tb, dict(
            symbol_name=f"{block}_TB", options_lines=gen_options_lines(options),
            param_lines=gen_param_lines(params),
            analysis_csparams=f".csparam __tstop__={t_end}p",
            source_lines="\n".join(src), set_lines="set numdgt=6",
            save_lines="save " + " ".join(f"v({p})" for p in inputs) + " v(out)",
            analysis_cmd=f"tran {step} $&__tstop__ 0 {step}", raw_file=raw))
        (work / f"{block}_run.sp").write_text(text)
        run_batch_fifo(text, models, cwd=str(work), timeout=600)
    names, data = timing_slack.read_raw(raw)
    t = data[:, names.index("time")] * 1e12
    w = {nm.lower(): data[:, j] for j, nm in enumerate(names)}
    v = lambda nm: w[f"v({nm.lower()})"]
    half = vdd / 2
    out = {"model": cfg["model"], "function": cfg["function"], "macro": cfg["macro"], "arcs": []}
    for t0, x, o_after, side in toggles:
        rising_in = sched[x][[tt for tt, _ in sched[x]].index(t0)][1] == 1
        a = crossings(t, v(x), half, rising_in)
        a = a[(a > t0 - 20) & (a < t0 + 30)]
        b = crossings(t, v("out"), half, o_after == 1)
        if not len(a):
            continue
        b = b[(b > a[0]) & (b < a[0] + slot)]
        out["arcs"].append({"input": x, "input_edge": "rise" if rising_in else "fall",
                            "out_edge": "rise" if o_after else "fall", "side": side,
                            "delay_ps": round(float(b[0] - a[0]), 2) if len(b) else None})
    d = [a_["delay_ps"] for a_ in out["arcs"] if a_["delay_ps"] is not None]
    rise = [a_["delay_ps"] for a_ in out["arcs"] if a_["out_edge"] == "rise" and a_["delay_ps"]]
    fall = [a_["delay_ps"] for a_ in out["arcs"] if a_["out_edge"] == "fall" and a_["delay_ps"]]
    out["max_out_rise_ps"] = max(rise) if rise else None
    out["max_out_fall_ps"] = max(fall) if fall else None
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("block", help="a block of PowerConfig/block_timing_arcs.yml (LTCHSN_4X1, "
                    "S2DIFF_1X2, SE2DIFFb_1X2, a combinational block, its _EXOR variant ...)")
    ap.add_argument("--again", action="store_true", help="re-analyse the kept raw file")
    args = ap.parse_args(argv)
    arcs = yaml.safe_load(ARCS.read_text())
    params = yaml.safe_load((CONDITIONS_TB / "params.yml").read_text())
    options = yaml.safe_load((CONDITIONS_TB / "options.yml").read_text())
    comb = arcs.get("combinational", {})
    cfg = comb.get(args.block) or arcs[args.block]
    params["FCLK"] = f"{1e12 / float(cfg.get('per_ps', 100.0)):g}"
    work = TB_DIR / args.block
    work.mkdir(parents=True, exist_ok=True)
    models = None
    if not args.again:
        from run_ngspice import load_models
        models = load_models()
    allres = yaml.safe_load(RESULTS.read_text()) if RESULTS.exists() else {}
    if args.block in comb:
        res = run_comb(cfg, arcs, params, options, work, models, args.again, args.block)
    elif "coarse_ps" in cfg:
        res = run_latch_coarse_fine(cfg, arcs, params, options, work, models, args.again, args.block)
    else:
        if args.block in ("SE2DIFFb_1X2", "DIFF_BFRE1", "SE2DIFF_1X2"):
            res = run_gated(cfg, arcs, params, options, work, models, args.again, args.block)
        elif args.block == "LTCHSN_4X1":
            res = run_latch(cfg, arcs, params, options, work, models, args.again)
        else:
            res = run_splitter(cfg, arcs, params, options, work, models, args.again, args.block)
    allres[args.block] = res
    RESULTS.write_text(yaml.safe_dump(allres, sort_keys=False, width=100))
    if not args.block.startswith("LTCH"):
        print(yaml.safe_dump(res, sort_keys=False))
        print(f"results: {RESULTS}")
        return 0
    for k in ("d_rise", "d_fall"):
        r = res[k]
        print(f"  D {k[2:]:4s}: setup {r['setup_ps']} ps (capture limit {r['capture_limit_ps']}), "
              f"hold {r['hold_ps']} ps, CP->L1 {r['cp_to_l1_ps']} ps, "
              f"D->QP {r['d_to_q_transparent_ps']} ps, CP open->QP {r['cp_open_to_q_ps']} ps")
    print(f"results: {RESULTS}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
