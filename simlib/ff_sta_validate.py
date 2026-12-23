#!/usr/bin/env python3
"""Step 4 of ~/.claude/plans/no-put-together-a-cached-tide.md: validate the
static timing analysis (ff_sta.py) against SPICE on whole flip-flops.

    vy ff_sta_validate.py DG_JKDUR_7X2 DG_JKDEUR_7X2 ...

For each data input X and edge, SPICE finds the latest time after the
falling clock edge at which X may change and the flip-flop still captures
correctly, with QP pushed out by at most pushout_ps over an early change --
the criteria of the STA. That is compared with the STA's t_latest.

Each test is two periods: (1) force the state (U = 1, L = 1, LI = the state);
(2) the other inputs take the test setting early (25 ps), then X changes at
t_c. Tested settings: L0_IN equal to the state before the change and
different after it (the state has to change: the latch path, and in a gated
twin the E path). Up to `max_contexts` settings per (X, edge); the worst
counts. t_c sweeps coarse (2 ps) around the STA value, then fine (0.25 ps)
around each boundary.

Success (plan): |STA - SPICE| <= 1 ps for every input and edge, and the STA
never later (optimistic) than SPICE by more than 0.5 ps.
Results: PowerConfig/ff_sta_validation.yml.
"""

import run_watch
run_watch.install()      # reports repeated reads and slow steps: docs/run_watch.md
import argparse
import sys
import tempfile
from pathlib import Path

import numpy as np
import yaml

import ff_directed as fd
import ff_spice_bench as fb
import timing_slack

SIMLIB = Path(__file__).resolve().parent
OUT = SIMLIB / "PowerConfig/ff_sta_validation.yml"
PER, EARLY, CAPTURE, PUSHOUT = 100.0, 25.0, 45.0, 1.0
COARSE, FINE, FINE_WIN = 2.0, 0.25, 2.0


def contexts(f, data, x, rising, load_pin, max_n):
    """[(vector dict, state)]: X at its pre-value, L0_IN == state before the
    change and != state after it. Diverse: both states first."""
    others = [p for p in data if p != x]
    found = {0: [], 1: []}
    for s in (0, 1):
        for m in range(2 ** len(others)):
            v = {p: (m >> i) & 1 for i, p in enumerate(others)} | {x: 0 if rising else 1}
            w = dict(v); w[x] ^= 1
            if f(v | {"STATE": s}) == s and f(w | {"STATE": s}) != s:
                found[s].append(v)
    out = []
    for k in range(max_n):
        for s in (0, 1):
            if k < len(found[s]) and len(out) < max_n:
                out.append((found[s][k], s))
    return out


def schedule(tests, data, load_pin, e0):
    """Events {t: {pin: v}} and per test (test edge, expected state)."""
    ev, marks = {}, []
    k = 1
    for v, s, x, tc in tests:
        t0 = e0 + k * PER                              # period 1: force the state
        ev.setdefault(t0 + EARLY, {}).update({p: 0 for p in data} | {"U": 1, "L": 1, load_pin: s})
        t1 = t0 + PER                                  # period 2: the test
        ev.setdefault(t1 + EARLY, {}).update(dict(v))
        ev.setdefault(round(t1 + tc, 3), {})[x] = 1 - v[x]
        marks.append((t1 + PER, 1 - s))                # captured at this edge: the new state
        k += 2
    return ev, marks, e0 + (k + 1) * PER


def run(cell, stim0, spice, tests, data, load_pin, models, cfg, params, options):
    tb = fb.testbench_of(cell)
    netlist = (spice / f"{tb}.spice").read_text()
    nets, _ = fb.dut_nets(netlist)
    nets = fb.by_position(cell, nets)
    if cell == stim0["gated"]:
        for g, u in (stim0.get("alias") or {}).items():
            if u not in nets and g in nets:
                nets[u] = nets[g]
    e0 = float(stim0["init_time_ps"])
    ev, marks, end = schedule(tests, data, load_pin, e0)
    stim = dict(stim0) | {"events_ps": ev, "run_end_ps": end}
    vdd = float(params["VDD"])
    with tempfile.TemporaryDirectory() as td:
        raw = Path(td) / f"{tb}.raw"
        from run_ngspice import run_batch_fifo
        run_batch_fifo(fb.deck(tb, stim, nets, params, options, cfg, raw), models,
                       cwd=str(spice), timeout=3600)
        names, d = timing_slack.read_raw(raw)
    t = d[:, names.index("time")] * 1e12
    w = {n.lower(): d[:, j] for j, n in enumerate(names)}
    qp = w[f"v({nets['QP'].lower()})"]
    clk = w[f"v({fb.pin_net(stim0['pins']['clock'][0], nets, stim0['pins']).lower()})"]
    edges = np.asarray(timing_slack.falling_edges(t, clk, vdd / 2, e0))
    res = []
    for (edge, want), (v, s, x, tc) in zip(marks, tests):
        e = edges[np.argmin(np.abs(edges - edge))]
        got = int(qp[np.searchsorted(t, e + CAPTURE)] > vdd / 2)
        sgn = (qp - vdd / 2) if want else (vdd / 2 - qp)
        idx = np.nonzero((t > e - 30) & (t < e + CAPTURE) & (np.r_[False, (sgn[:-1] < 0) & (sgn[1:] >= 0)]))[0]
        res.append({"ok": got == want, "q_after_edge": float(t[idx[0]] - e) if len(idx) else None})
    return res


def boundary(rows, push):
    """Latest t_c still passing: correct capture, QP push-out <= push over the
    earliest t_c of the same setting."""
    rows = sorted(rows, key=lambda r: r["tc"])
    base = next((r["q"] for r in rows if r["ok"] and r["q"] is not None), None)
    last = None
    for r in rows:
        if r["ok"] and base is not None and r["q"] is not None and r["q"] - base <= push:
            last = r["tc"]
        else:
            break
    return last


def validate(cell, gated, max_n, models):
    sta = yaml.safe_load((SIMLIB / "PowerConfig/ff_sta.yml").read_text())[cell]
    bench = SIMLIB / f"TstSchems/tb_directed/{gated}/TC_std"
    stim0 = yaml.safe_load((bench / "stimulus.yml").read_text())
    spice = (bench / "spice").resolve()
    cfg = yaml.safe_load((SIMLIB / "PowerConfig/library.yml").read_text())
    params, options = fb.check_conditions(spice, cfg, PER)
    data = stim0["pins"]["data"]
    load_pin = "LI" if "LI" in data else "D"
    f = fd.next_function(stim0["ungated"])
    targets = []
    for xs, rows in sta["inputs"].items():
        # the STA names pins as the schematic; the stimulus as the model (JK cells: LI = D)
        x = xs if xs in data else ("D" if xs == "LI" and load_pin == "D" else None)
        if x is None:
            continue
        for e in ("rise", "fall"):
            st = [r["t_latest_ps"] for r in rows if r["edge"] == e]
            if st:
                for v, s in contexts(f, data, x, e == "rise", load_pin, max_n):
                    targets.append((x, e, min(st), v, s))
    # coarse
    tests = [(v, s, x, round(float(stl + dt), 3)) for x, e, stl, v, s in targets
             for dt in np.arange(-8.0, 12.0 + 1e-9, COARSE)]
    tests = [tt for tt in tests if 30.0 <= tt[3] <= 95.0]
    r1 = run(cell, stim0, spice, tests, data, load_pin, models, cfg, params, options)
    rows = {}
    for (v, s, x, tc), r in zip(tests, r1):
        rows.setdefault((x, tuple(sorted(v.items())), s), []).append({"tc": tc, "ok": r["ok"], "q": r["q_after_edge"]})
    # fine, around each coarse boundary
    fine = []
    for (x, vk, s), rr in rows.items():
        b = boundary(rr, PUSHOUT)
        if b is not None:
            fine += [(dict(vk), s, x, round(float(b + dt), 3)) for dt in np.arange(-FINE_WIN, FINE_WIN + COARSE + 1e-9, FINE)]
    if fine:
        r2 = run(cell, stim0, spice, fine, data, load_pin, models, cfg, params, options)
        for (v, s, x, tc), r in zip(fine, r2):
            rows[(x, tuple(sorted(v.items())), s)].append({"tc": tc, "ok": r["ok"], "q": r["q_after_edge"]})
    out = {}
    for x, e, stl, v, s in targets:
        b = boundary(rows[(x, tuple(sorted(v.items())), s)], PUSHOUT)
        k = f"{x} {e}"
        cur = out.setdefault(k, {"sta_t_latest_ps": stl, "spice_t_latest_ps": None, "settings": []})
        cur["settings"].append({"vector": v, "state": s, "spice_t_latest_ps": b})
        if b is not None and (cur["spice_t_latest_ps"] is None or b < cur["spice_t_latest_ps"]):
            cur["spice_t_latest_ps"] = b
    for k, c in out.items():
        if c["spice_t_latest_ps"] is not None:
            c["sta_minus_spice_ps"] = round(c["sta_t_latest_ps"] - c["spice_t_latest_ps"], 2)
            c["pass"] = abs(c["sta_minus_spice_ps"]) <= 1.0 and c["sta_minus_spice_ps"] <= 0.5
    return {"tests": len(tests) + len(fine), "inputs": out}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cells", nargs="+")
    ap.add_argument("--max-contexts", type=int, default=3)
    ap.add_argument("--out", help="results file (default PowerConfig/ff_sta_validation.yml); "
                    "one per process when cells run in parallel")
    args = ap.parse_args(argv)
    reg = yaml.safe_load((SIMLIB / "PowerConfig/flip_flops.yml").read_text())
    gated_of = {p[s]["cell"]: p["gated"]["cell"] for p in reg["pairs"] for s in ("ungated", "gated")}
    from run_ngspice import load_models
    models = load_models()
    for c in args.cells:
        r = validate(c, gated_of[c], args.max_contexts, models)
        out = Path(args.out) if args.out else OUT
        allr = yaml.safe_load(out.read_text()) if out.exists() else {}
        allr[c] = r
        out.write_text(yaml.safe_dump(allr, sort_keys=False, width=110))
        print(f"== {c}: {r['tests']} tests")
        for k, v in r["inputs"].items():
            print(f"   {k:8s} STA {v['sta_t_latest_ps']:7.2f}  SPICE {v['spice_t_latest_ps']!s:>7}  "
                  f"diff {v.get('sta_minus_spice_ps', '-')!s:>6}  {'PASS' if v.get('pass') else 'FAIL'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
