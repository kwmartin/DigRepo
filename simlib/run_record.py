#!/usr/bin/env python3
"""Reproduce a characterization or verification run in run_sim_ui.py
(plan ~/.claude/plans/what-does-tc-std-and-synchronous-wilkinson.md).

A run record (YAML, a few kB) says how a run's stimulus is made -- its
generator and arguments -- what it ran on (netlist and model hashes,
conditions) and what it measured. The stimulus itself is not kept: it is
regenerated from the record and checked against the record's hash.

    vy run_record.py TstSchems/tb_equiv/<GATED>/<CASE>     # records of a kept bench, one per cell
    vy run_record.py <record.yml>                          # the run as the testbench's stimulus
    vy run_record.py <record.yml> --current-circuit        # ... on today's netlist when it changed
    vy run_record.py --restore <backup dir>                # put the testbench's own files back
    vy run_record.py <record.yml> --check                  # ... and judge it in run_sim_ui (plan 1.4)
    vy run_record.py <bench dir> --cell <CELL>             # records, then that cell's run
    vy run_record.py --list [--status MARGINAL] [--md]     # the stored results, worst first

Writing a run into NgSpice/<testbench>/ first copies the files it replaces
(sources.yml, the iVerilog spec, params.yml, options.yml, tran.yml,
spice_wiring.yml) to
~/leftovers-<date>/run-record/<testbench>/<run>/; --restore copies them
back, and moves a file that didn't exist before into that folder. Nothing
is deleted. The same inputs reach both simulators:

- SPICE (sources.yml): each pin's changes as ff_spice_bench's PWL (1 ps
  ramps centred on the event times), the bench's clock PULSE (high before
  0, falling at every PER), the supplies; params/options as the run's;
- iVerilog (VerilogSpecs/<tb>.yml): the same events at their times in ps,
  the clock starting low and toggling every PER/2 (falling at every PER),
  the inputs' start values as the original bench's;
- tran.yml: the run's step and stop (run_sim_ui uses it for this
  testbench only).

Flows covered: ff_spice_bench / ff_equivalence benches (timing cases, not
yet --directed). The others are added one at a time (plan, section 2.5).
"""

import run_watch
run_watch.install()      # reports repeated reads and slow steps: docs/run_watch.md
import argparse
import hashlib
import math
import re
import shutil
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from lib.folders import NGSPICE_DIR, local
from string import Template

import yaml

import ff_equivalence as fe
import ff_spice_bench as fb

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

SIMLIB = Path(__file__).resolve().parent
NGSPICE = NGSPICE_DIR
LIBRARY = SIMLIB / "PowerConfig/library.yml"
IVERILOG_SHARED = local("/home/Dropbox/programming/Swift/TwosCmplt/Resources/IVerilogSpcs")
SWIFT_SPECS = local("/home/Dropbox/programming/Swift/TwosCmplt/Resources/SimSpcs")
RECORD_NAME = "run_${case}_${tb}.yml"
BACKUP_DIR = "leftovers-${date}/run-record/${tb}/${run}-${time}"


def events_sha(events):
    """sha1 over the events, one 'time pin value' line each, in time order."""
    lines = [f"{float(t):.3f} {p} {v}" for t, pv in sorted(
        (float(t), pv) for t, pv in events.items()) for p, v in sorted(pv.items())]
    return hashlib.sha1("\n".join(lines).encode()).hexdigest()


def model_shas(names):
    models = fe.load_cfg()[2]
    return {n: fe.module_sha(fe.find_module(n, models)[1]) for n in names}


# ── Records ─────────────────────────────────────────────────────────────────────

def bench_records(bench):
    """A record per cell of a kept ff_equivalence bench (stimulus.yml) and
    its SPICE half (spice/: netlists, params, options, results), written
    beside the results. Returns the record paths."""
    bench = Path(bench).resolve()
    spice = bench / "spice"
    stim = yaml.safe_load((bench / "stimulus.yml").read_text())
    if "directed" in stim:
        raise SystemExit(f"{bench}: directed benches are not covered yet (plan 2.5, step 2)")
    cfg = yaml.safe_load(LIBRARY.read_text())
    per = float(stim["per_ps"])
    params, options = fb.check_conditions(spice, cfg, per)
    case = stim["timing_case"]
    res_path = spice / f"results_{case}.yml"
    results = yaml.safe_load(res_path.read_text()) if res_path.exists() else {}
    pins = stim["pins"]
    driven = pins["clock"] + pins["data"] + pins["async_high"] + pins["async_low"] + \
        pins["static_low"] + pins["static_high"]
    out = []
    for cell in (stim["ungated"], stim["gated"]):
        tb = fb.testbench_of(cell)
        netlist = (spice / f"{tb}.spice").read_text()
        nets = fb.cell_nets(cell, netlist, stim)
        r = (results.get("cells") or {}).get(cell) or {}
        rec = {
            "record": 1,
            "flow": "ff_spice_bench",
            "bench": str(bench.relative_to(SIMLIB)) if bench.is_relative_to(SIMLIB) else str(bench),
            "case": case,
            "cell": cell,
            "testbench": tb,
            "generator": {"fn": "ff_equivalence.tc_events",
                          "args": {"phase": stim["phase_per"], "periods": stim["periods"],
                                   "seed": stim["seed"]}},
            "pins": pins,
            "nets": {p: fb.pin_net(p, nets, pins) for p in driven}
                    | {p: nets[p] for p in pins["out"] if p in nets},
            "per_ps": per,
            "init_time_ps": float(stim["init_time_ps"]),
            "run_end_ps": float(stim["run_end_ps"]),
            "tran_step": cfg["conditions"]["tran_step"],
            "params": params,
            "options": options,
            "netlist_sha1": fe.module_sha(netlist),
            "models": {n: m["sha1"] for n, m in stim["models"].items()},
            "events_sha1": events_sha(stim["events_ps"]),
            "result": {k: r[k] for k in ("logic_mismatches", "min_slack_ps", "node", "edge_ps")
                       if k in r},
        }
        path = spice / setTmplt(RECORD_NAME, dict(case=case, tb=tb))
        fe.wrt(path, rec)
        print(f"record: {path}")
        out.append(path)
    return out


def regen_events(rec):
    """The run's events from its generator; refused if they differ from the
    record's hash."""
    g = rec["generator"]
    if g["fn"] != "ff_equivalence.tc_events":
        raise SystemExit(f"generator {g['fn']} not covered yet")
    a = g["args"]
    ev, run_end = fe.tc_events(rec["pins"], rec["per_ps"], rec["init_time_ps"],
                               a["phase"], a["periods"], a["seed"])
    if events_sha(ev) != rec["events_sha1"] or abs(run_end - rec["run_end_ps"]) > 1e-6:
        raise SystemExit("the regenerated events differ from the record's: "
                         "the generator changed since the run")
    return ev


def current_netlist(tb, cfg):
    """Today's netlist of the testbench schematic, as ff_spice_bench makes it."""
    from run_sim_ui import gen_spice_netlist
    root = local(cfg["symbol_root"])
    sch = root / cfg["testbench_lib"] / "sch" / f"{tb}.sch"
    with tempfile.TemporaryDirectory() as td:
        if gen_spice_netlist(sch, Path(td)) is None:
            raise SystemExit(f"xschem could not netlist {sch}")
        return (Path(td) / f"{tb}.spice").read_text()


def circuit_changes(rec, cfg):
    """What differs between the run's circuit and today's: [] if nothing."""
    diff = []
    if fe.module_sha(current_netlist(rec["testbench"], cfg)) != rec["netlist_sha1"]:
        diff.append(f"{rec['testbench']} netlist")
    now = model_shas(list(rec["models"]))
    diff += [f"Verilog model {n}" for n, s in rec["models"].items() if now[n] != s]
    return diff


# ── The testbench's files ───────────────────────────────────────────────────────

def tb_files(tb):
    proj = NGSPICE / tb
    return {"sources.yml": proj / "sources.yml",
            "params.yml": proj / "params.yml",
            "options.yml": proj / "options.yml",
            "tran.yml": proj / "tran.yml",
            "spice_wiring.yml": proj / "spice_wiring.yml",
            "VerilogSpecs.yml": proj / "VerilogSpecs" / f"{tb}.yml",
            "IVerilogSpcs.yml": IVERILOG_SHARED / f"{tb}.yml",
            "SimSpcs.yml": SWIFT_SPECS / f"{tb}.yml"}


def backup(tb, run):
    """Copy the testbench's files to a leftovers folder, with restore.yml."""
    now = datetime.now()
    dest = Path.home() / setTmplt(BACKUP_DIR, dict(
        date=now.date().isoformat(), tb=tb, run=run, time=now.strftime("%H%M%S")))
    dest.mkdir(parents=True)
    restore = {}
    for key, path in tb_files(tb).items():
        if path.exists():
            shutil.copy2(path, dest / key)
        restore[key] = {"path": str(path), "saved": path.exists()}
    fe.wrt(dest / "restore.yml", restore)
    return dest


def restore(dest):
    """Put back what backup() saved; a file that didn't exist before is
    moved into the backup folder (added/), not deleted."""
    dest = Path(dest).expanduser().resolve()
    for key, ent in yaml.safe_load((dest / "restore.yml").read_text()).items():
        path = Path(ent["path"])
        if ent["saved"]:
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dest / key, path)
            print(f"restored {path}")
        elif path.exists():
            (dest / "added").mkdir(exist_ok=True)
            shutil.move(str(path), dest / "added" / key)
            print(f"moved {path} -> {dest / 'added' / key}")


def num(t):
    """A time in ps for the iVerilog spec: an int when whole (makeTB takes
    numbers as ps)."""
    return int(t) if float(t).is_integer() else float(t)


def write_run(rec, ev):
    """The run as the testbench's sources.yml, iVerilog spec, params,
    options and tran.yml."""
    from lib.glbls import rd_yml, wrt_yml
    tb = rec["testbench"]
    files = tb_files(tb)
    files["sources.yml"].parent.mkdir(parents=True, exist_ok=True)
    pins, nets, params = rec["pins"], rec["nets"], rec["params"]
    vdd = float(params["VDD"])
    wrt_yml(str(files["params.yml"]), params)
    wrt_yml(str(files["options.yml"]), rec["options"])
    wrt_yml(str(files["tran.yml"]), {"tstep": rec["tran_step"],
                                     "tstop": f"{num(rec['run_end_ps'])}p",
                                     "tstart": 0, "tmax": None})
    # The benches run without SPICE wiring capacitance.
    wiring = rd_yml(str(files["spice_wiring.yml"])) if files["spice_wiring.yml"].exists() else {}
    wrt_yml(str(files["spice_wiring.yml"]), {**(wiring or {}), "enabled": False})

    # SPICE: ff_spice_bench's PWL per pin, its clock, the supplies.
    stim = {"pins": pins, "events_ps": ev}
    src = rd_yml(str(files["sources.yml"])) if files["sources.yml"].exists() else {}
    src = src or {}
    for pin, init, ch in fb.pin_waves(stim, params):
        src[nets[pin]] = {"type": "PWL", "points": [
            [t, v] for t, v in fb.pwl_points(init, ch, vdd)]}
    clock = {"type": "PULSE", "v1": "'VDD'", "v2": "0", "td": "0", "tr": "'TR'",
             "tf": "'TF'", "pw": "'0.5*PER - TR'", "per": "'PER'", "np": ""}
    for c in pins["clock"]:
        src[nets[c]] = dict(clock)
    src["VDD"] = {"type": "DC", "v": "'VDD'"}
    src["VSS"] = {"type": "DC", "v": "0"}
    wrt_yml(str(files["sources.yml"]), src)

    # iVerilog: the original bench's start values (all 0 but static-high
    # pins), then the events; the clock low at 0, falling at every PER.
    start = [["VDD", 1], ["VSS", 0]] + [
        [nets[p], 1 if p in pins["static_high"] else 0]
        for p in pins["data"] + pins["async_high"] + pins["async_low"] +
        pins["static_low"] + pins["static_high"]]
    timespcs = [{"tm": 0, "vls": start}] + [
        {"tm": num(t), "vls": [[nets[p], v] for p, v in pv.items()]}
        for t, pv in sorted((float(t), pv) for t, pv in ev.items())]
    per = rec["per_ps"]
    clocks = [nets[c] for c in pins["clock"]]
    inputs = [n for n, _ in start[2:]]
    outputs = [nets[p] for p in pins["out"] if p in nets]
    # The port sections gen_verilog_tb writes: a spec without them is rebuilt
    # on the first iVerilog run (the stimulus kept, the Clock not).
    spec = {"module": tb, "generated": True,
            "Constants": {"PER": num(per)},
            "Clock": [{"clkNm": c, "per": "PER", "initVal": 0,
                       "nmbPers": math.ceil(rec["run_end_ps"] / per)} for c in clocks],
            "FinishTime": num(rec["run_end_ps"]),
            "ResetRelease": "0.1*PER",
            "TimeSpcs": timespcs,
            "Signals": {n: 1 for n in clocks + inputs},
            "SaveNds": [{"name": n, "format": "b"} for n in outputs],
            "Classifications": {n: "clocks" for n in clocks}
                               | {"VDD": "power", "VSS": "power"}
                               | {n: "data_inputs" for n in inputs}
                               | {n: "outputs" for n in outputs}}
    files["VerilogSpecs.yml"].parent.mkdir(parents=True, exist_ok=True)
    wrt_yml(str(files["VerilogSpecs.yml"]), spec)


# ── The check (plan 1.4) ────────────────────────────────────────────────────────

def _float_ps(tok):
    """A SPICE time ('224.500p', '0', '1.2e-10') in ps."""
    tok = tok.strip().lower()
    for suffix, scale in (("ps", 1.0), ("p", 1.0), ("ns", 1e3), ("n", 1e3), ("f", 1e-3)):
        if tok.endswith(suffix):
            return float(tok[:-len(suffix)]) * scale
    return float(tok) * 1e12


def deck_sources(text):
    """{net: (kind, data)} for the V sources of a deck: PWL as [(t_ps, v)],
    others as their argument text (spaces normalised)."""
    lines = []
    for ln in text.splitlines():
        if ln.startswith("+") and lines:
            lines[-1] += " " + ln[1:]
        else:
            lines.append(ln)
    out = {}
    for ln in lines:
        m = re.match(r"^V\S*\s+(\S+)\s+0\s+(PWL|PULSE)?\s*\(?(.*?)\)?\s*$", ln.strip(), re.I)
        if not m or not ln.strip().upper().startswith("V"):
            continue
        net, kind, body = m.group(1), (m.group(2) or "DC").upper(), m.group(3)
        if kind == "PWL":
            tok = body.split()
            out[net] = (kind, [(_float_ps(tok[i]), float(tok[i + 1]))
                               for i in range(0, len(tok) - 1, 2)])
        else:
            out[net] = (kind, " ".join(body.split()))
    return out


def compare_sources(ref, got, tol_ps):
    """Differences between two decks' sources, [] if none."""
    bad = []
    for net, (kind, data) in ref.items():
        if net not in got:
            bad.append(f"{net}: missing")
            continue
        gk, gd = got[net]
        if gk != kind:
            bad.append(f"{net}: {gk} instead of {kind}")
        elif kind == "PWL":
            # run_sim_ui anchors a PWL at 0; the bench's already starts there
            if len(gd) != len(data):
                bad.append(f"{net}: {len(gd)} PWL points instead of {len(data)}")
            else:
                for (t0, v0), (t1, v1) in zip(data, gd):
                    if abs(t0 - t1) > tol_ps or abs(v0 - v1) > 1e-9:
                        bad.append(f"{net}: ({t1} ps, {v1}) instead of ({t0} ps, {v0})")
                        break
        elif data.replace("'", "") != gd.replace("'", ""):
            bad.append(f"{net}: {gd} instead of {data}")
    return bad


def vcd_edge_states(vcd, signal, per, init_time, run_end):
    """{falling-edge time (ps): the signal's value just before it}."""
    import timing_slack
    ids, changes = timing_slack.read_vcd(vcd)
    name = next((n for n in ids if n.split(".")[-1] == signal and n.count(".") == 1), None)
    if name is None:
        raise SystemExit(f"{vcd}: no top-level signal {signal}")
    ch = changes[ids[name]]
    out = {}
    k = math.ceil(init_time / per)
    while k * per < run_end:
        e = k * per
        before = [v for t, v in ch if t < e]
        out[round(e, 3)] = before[-1] if before else None
        k += 1
    return out


def check(rec):
    """Run the written testbench through run_sim_ui (headless) and judge it
    by plan 1.4: inputs as the original's (every edge within 0.1 ps),
    iVerilog QP at every falling edge as the bench's STATE, SPICE min slack
    within 0.25 ps at the same node and edge with 0 logic mismatches."""
    import os
    import time
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    os.environ["SIMLIB_NO_VIEWER"] = "1"
    import characterize_cells as CC
    CC._quiet_dialogs()
    import run_sim_ui as R
    tb, pins, nets = rec["testbench"], rec["pins"], rec["nets"]
    per, init_time, end = rec["per_ps"], rec["init_time_ps"], rec["run_end_ps"]
    bench = SIMLIB / rec["bench"] if not Path(rec["bench"]).is_absolute() else Path(rec["bench"])
    stim = {"pins": pins, "events_ps": regen_events(rec)}
    crit = fe.load_criteria()
    verdict = {}

    R._supply_probing.clear()
    R._behavioral_probing.clear()
    win = R.build_symbol_window(tb)
    if isinstance(win, int):
        raise SystemExit(f"run_sim_ui could not load {tb}")

    # SPICE
    win._simulator_combo.setCurrentText("Spice")
    t0 = time.time()
    win._on_run()
    raw = win._last_raw_path
    if raw is None or not Path(raw).exists() or Path(raw).stat().st_mtime < t0:
        raise SystemExit("the run_sim_ui SPICE run failed")
    deck = (NGSPICE / tb / f"{tb}_tb.sp").read_text()
    ref = deck_sources(fb.sources(stim, nets, rec["params"]))
    bad = compare_sources(ref, deck_sources(deck), 0.1)
    for need in ("save all", f".temp {rec['options']['temp']}", rec["tran_step"],
                 f"{num(end)}p"):
        if need not in deck:
            bad.append(f"deck: no '{need}'")
    verdict["inputs"] = bad
    expected = fe.edge_states(bench)
    vdd = float(rec["params"]["VDD"])
    r = fb.analyse(raw, stim, nets, expected, crit, vdd, per, init_time)
    want = rec.get("result") or {}
    sp = []
    if r["logic_mismatches"]:
        sp.append(f"{r['logic_mismatches']} logic mismatches: {r['first_mismatches'][:3]}")
    if want:
        if abs(r["min_slack_ps"] - want["min_slack_ps"]) > 0.25:
            sp.append(f"min slack {r['min_slack_ps']} ps, run {want['min_slack_ps']} ps")
        if r["node"] != want["node"] or abs(r["edge_ps"] - want["edge_ps"]) > 0.5:
            sp.append(f"at {r['node']} edge {r['edge_ps']}, run at {want['node']} edge {want['edge_ps']}")
    verdict["spice"] = sp
    print(f"[run_record] SPICE: min slack {r['min_slack_ps']} ps at {r['node']}, "
          f"edge {r['edge_ps']}; logic mismatches {r['logic_mismatches']}")

    # iVerilog
    vcd = R._VERILOG_SIM_DIR / f"{tb.lower()}_tb.vcd"
    t1 = time.time()
    win._on_run_verilog(simulator="iVerilog")
    from PySide6.QtWidgets import QApplication
    while (not vcd.exists() or vcd.stat().st_mtime < t1) and time.time() - t1 < 600:
        QApplication.processEvents()
        time.sleep(0.2)
    if not vcd.exists() or vcd.stat().st_mtime < t1:
        raise SystemExit("the run_sim_ui iVerilog run failed")
    time.sleep(1.0)
    got = vcd_edge_states(vcd, nets["QP"], per, init_time, end)
    diff = [f"edge {e:.0f} ps: QP={got.get(e)} expected {v}"
            for e, v in sorted(expected.items()) if got.get(e) != v]
    verdict["iverilog"] = diff[:10] + ([f"... {len(diff)} in all"] if len(diff) > 10 else [])
    print(f"[run_record] iVerilog: {len(expected)} edges, {len(diff)} differences")

    print(f"\n  {tb}, {rec['flow']} {rec['case']} (plan 1.4)")
    for k, v in verdict.items():
        print(f"  {k:9s} {'PASS' if not v else 'FAIL'}" + "".join(f"\n      {x}" for x in v))
    return 0 if not any(verdict.values()) else 1


# ── The results list ────────────────────────────────────────────────────────────

RESULTS_MD = SIMLIB / "docs/CHARACTERIZATION_RESULTS.md"


def fmt_value(r):
    v = r["value"]
    if v is None:
        return "-"
    if r["unit"] == "%":
        return f"{v:+.1f} %"
    if r["unit"] == "ps":
        return f"{v:.2f} ps"
    return f"{v}"


def fmt_limit(r):
    if r["limit"] is None:
        return "0" if r["check"] in ("logic_mismatches", "iverilog_equivalence",
                                     "divider_function") else "-"
    kind = yaml.safe_load((SIMLIB / "PowerConfig/result_checks.yml").read_text())["checks"][r["check"]]["kind"]
    return {"min": ">= ", "abs_max": "<= ", "zero": ""}.get(kind, "") + \
        (f"{r['limit']:g} {r['unit']}".strip())


def fmt_zero_limit(r):
    return "0" if r["check"] in ("logic_mismatches", "iverilog_equivalence", "divider_function") else fmt_limit(r)


def list_results(flows, cells, statuses, md):
    """Print (and with md write docs/CHARACTERIZATION_RESULTS.md) every stored
    result, worst margin first."""
    from lib import run_results
    rows = run_results.collect()
    sel = [r for r in rows.rows
           if (not flows or r["flow"] in flows) and (not cells or r["cell"] in cells)
           and (not statuses or r["status"] in statuses)]
    for r in sel:
        stale = f"  STALE ({r['stale']})" if r["stale"] else ""
        print(f"{r['status']:9s} {r['cell']:16s} {r['flow']:20s} {r['case']:20s} "
              f"{r['check']:22s} {fmt_value(r):>10s} {fmt_limit(r):>9s}  {r['detail']}{stale}")
        if r["status"] in ("FAIL", "MARGINAL") and r["rerun"]:
            print(f"{'':10s}re-run: {r['rerun']}")
    counts = {}
    for r in sel:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    print(f"\n{len(sel)} results: " + ", ".join(f"{k} {v}" for k, v in counts.items()) +
          f"; stale {sum(bool(r['stale']) for r in sel)}")
    if md:
        cfg = rows.cfg["md"]
        all_counts = {}
        for r in rows.rows:
            all_counts[r["status"]] = all_counts.get(r["status"], 0) + 1
        text = setTmplt(cfg["head"], dict(
            pct=f"{rows.frac * 100:g}",
            counts="\n".join(f"| {k} | {v} |" for k, v in all_counts.items())))
        for status in ("FAIL", "MARGINAL", "PASS", "NO CHECK"):
            part = [r for r in rows.rows if r["status"] == status]
            if not part:
                continue
            lines = [setTmplt(cfg["row"], dict(
                status=f"**{status}**" if status in ("FAIL", "MARGINAL") else status,
                cell=r["cell"], flow=r["flow"], case=r["case"],
                figure=r["figure"] + (f" ({r['detail']})" if r["detail"] else ""),
                value=fmt_value(r), limit=fmt_limit(r),
                current=f"**stale**: {r['stale']}" if r["stale"] else "yes",
                date=r["date"], rerun=f"`{r['rerun']}`" if r["rerun"] else ""))
                for r in part]
            text += setTmplt(cfg["section"], dict(title=status, n=len(part), rows="\n".join(lines)))
        RESULTS_MD.write_text(text)
        print(f"wrote {RESULTS_MD}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("target", nargs="?", help="a run record, or a kept bench directory")
    ap.add_argument("--current-circuit", action="store_true",
                    help="write the run although the netlist or models changed since it")
    ap.add_argument("--restore", metavar="DIR", help="a backup folder this tool wrote")
    ap.add_argument("--check", action="store_true",
                    help="then run it headless through run_sim_ui and judge it (plan 1.4)")
    ap.add_argument("--cell", help="with a bench directory: also write that cell's run")
    ap.add_argument("--list", action="store_true",
                    help="list the stored results, worst margin first")
    ap.add_argument("--md", action="store_true", help="with --list: write docs/CHARACTERIZATION_RESULTS.md")
    ap.add_argument("--flow", action="append", default=[], help="with --list: only this flow")
    ap.add_argument("--status", action="append", default=[], type=str.upper,
                    help="with --list: only this status (FAIL, MARGINAL, PASS, 'NO CHECK')")
    args = ap.parse_args(argv)
    if args.restore:
        restore(args.restore)
        return 0
    if args.list:
        list_results(args.flow, [args.cell] if args.cell else [], args.status, args.md)
        return 0
    if not args.target:
        ap.error("a record or bench directory is needed")
    target = Path(args.target)
    if target.is_dir():
        recs = bench_records(target)
        if not args.cell:
            return 0
        tb = fb.testbench_of(args.cell)
        target = next((r for r in recs if r.name.endswith(f"_{tb}.yml")), None)
        if target is None:
            raise SystemExit(f"{args.cell} is not a cell of {args.target}")

    rec = yaml.safe_load(target.read_text())
    cfg = yaml.safe_load(LIBRARY.read_text())
    ev = regen_events(rec)
    changed = circuit_changes(rec, cfg)
    if changed and not args.current_circuit:
        raise SystemExit("changed since the run: " + ", ".join(changed) +
                         "\n(--current-circuit runs it on today's circuit)")
    tb = rec["testbench"]
    dest = backup(tb, f"{rec['flow']}_{rec['case']}")
    write_run(rec, ev)
    if changed:
        print("on today's circuit; changed since the run: " + ", ".join(changed))
    print(f"{tb}: {rec['flow']} {rec['case']} written ({len(ev)} event times, "
          f"to {num(rec['run_end_ps'])} ps)")
    print(f"open:    vy run_sim_ui.py {tb}")
    print(f"restore: vy run_record.py --restore {dest}")
    return check(rec) if args.check else 0


if __name__ == "__main__":
    sys.exit(main())
