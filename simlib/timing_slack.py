#!/usr/bin/env python3
"""Settling slack of a simulation: how long before each active clock edge
the last node change happened.

    vy timing_slack.py RUN.vcd [--per 100] [--init 100] [--scope tb.dut_u]

The active edges are the falling clock edges at every multiple of PER. A
change of any node at time t (after INIT_TIME) has

    slack = PER - (t mod PER),

the time left to the next edge; a change exactly on an edge starts the new
period (slack PER). The figure of merit is the minimum slack over all nodes
and edges, reported with the node and the edge that set it, and to be
maximized (PowerConfig/verification.yml, approved 2026-10-20).

Events come from an iVerilog VCD (vcd_events). The SPICE bench supplies its
own (node, t) list with the same meaning, so slack() serves both.
"""

import run_watch
run_watch.install()      # reports repeated reads and slow steps: docs/run_watch.md
import argparse
import math
from pathlib import Path

from vcd.reader import TokenKind, tokenize

_UNIT_PS = {"s": 1e12, "ms": 1e9, "us": 1e6, "ns": 1e3, "ps": 1.0, "fs": 1e-3}


def read_vcd(path):
    """({name: id}, {id: [(t_ps, value or None)]}) for every dumped signal;
    value None is x/z. Names are full dotted scope paths."""
    scope, ids, changes = [], {}, {}
    t, ps_per_tick = 0, 1.0
    with open(path, "rb") as f:
        for tok in tokenize(f):
            k = tok.kind
            if k == TokenKind.TIMESCALE:
                ts = tok.timescale
                unit = ts.unit.value if hasattr(ts.unit, "value") else str(ts.unit)
                ps_per_tick = float(ts.magnitude.value) * _UNIT_PS[unit]
            elif k == TokenKind.SCOPE:
                scope.append(tok.scope.ident)
            elif k == TokenKind.UPSCOPE:
                scope.pop()
            elif k == TokenKind.VAR:
                ids[".".join(scope + [tok.var.reference])] = tok.var.id_code
                changes.setdefault(tok.var.id_code, [])
            elif k == TokenKind.CHANGE_TIME:
                t = tok.time_change
            elif k in (TokenKind.CHANGE_SCALAR, TokenKind.CHANGE_VECTOR):
                ch = tok.scalar_change if k == TokenKind.CHANGE_SCALAR else tok.vector_change
                try:
                    v = int(ch.value)
                except (TypeError, ValueError):
                    v = None
                changes.setdefault(ch.id_code, []).append((t * ps_per_tick, v))
    return ids, changes


def vcd_events(path, init_time, scope="", exclude=()):
    """(events, unknown): events are (name, t_ps) for every value change of
    a signal under `scope` after init_time; a signal's first value (start-up)
    is not a change. `exclude` names signals whose VCD id is skipped -- every
    alias of a bench-driven clock. unknown lists (name, t_ps) of signals that
    go x/z after init_time."""
    ids, changes = read_vcd(path)
    skip = {ids[n] for n in exclude if n in ids}
    events, unknown = [], []
    pre = scope + "." if scope else ""
    for name, code in sorted(ids.items()):
        if not name.startswith(pre) or code in skip:
            continue
        last = None
        for t, v in changes[code]:
            if v is None:
                if t > init_time:
                    unknown.append((name, t))
                continue
            if last is not None and v != last and t > init_time:
                events.append((name, t))
            last = v
    return events, unknown


def slack(events, per, init_time):
    """Summary of the slack of (name, t_ps) events: the minimum with its
    node and edge, and the minimum at each edge (edge time -> (slack, node,
    t)), edges at multiples of per."""
    per_edge = {}
    for name, t in events:
        if t <= init_time:
            continue
        k = math.floor(round(t / per, 9)) + 1          # the next falling edge
        s = round(k * per - t, 6)
        e = round(k * per, 6)
        if e not in per_edge or s < per_edge[e][0]:
            per_edge[e] = (s, name, t)
    return summary(per_edge, per, len(events))


def summary(per_edge, per, n_events):
    """The minimum of a per-edge table {edge: (slack, node, t)}."""
    if not per_edge:
        return {"min_slack_ps": None, "per_edge": {}}
    e, (s, name, t) = min(per_edge.items(), key=lambda kv: (kv[1][0], kv[0]))
    return {"min_slack_ps": s, "min_slack_per": round(s / per, 4),
            "node": name, "t_ps": t, "edge_ps": e,
            "n_events": n_events, "per_edge": per_edge}


def read_raw(path):
    """(names, data) of an ngspice binary raw file (real, one plot): data
    is an nPoints x nVariables float64 array; names as in the header."""
    import numpy as np
    raw = Path(path).read_bytes()
    i = raw.index(b"Binary:\n") + len(b"Binary:\n")
    head = raw[:i].decode("latin-1").splitlines()
    nv = int(next(h for h in head if h.startswith("No. Variables:")).split(":")[1])
    npt = int(next(h for h in head if h.startswith("No. Points:")).split(":")[1])
    k = head.index("Variables:")
    names = [h.split("\t")[2] for h in head[k + 1:k + 1 + nv]]
    data = np.frombuffer(raw, dtype="<f8", count=npt * nv, offset=i).reshape(npt, nv)
    return names, data


def falling_edges(t, v, level, after):
    """Times (ps) where v falls through level, after `after`, interpolated."""
    import numpy as np
    i = np.nonzero((v[:-1] >= level) & (v[1:] < level))[0]
    te = t[i] + (v[i] - level) * (t[i + 1] - t[i]) / (v[i] - v[i + 1])
    return [float(x) for x in te if x > after]


def band_settling(t, nodes, edges, band, ref_before):
    """SPICE events: for each node (name -> voltage array on time t, ps) and
    each edge, the time the node last came back inside +/-band of its value
    `ref_before` ps before the edge, within the period ending at that edge.
    Returns ({edge: (slack, node, t_settle)}, events)."""
    import numpy as np
    per_edge, events, prev = {}, [], None
    for e in edges:
        lo = 0 if prev is None else int(np.searchsorted(t, prev, "right"))
        hi = int(np.searchsorted(t, e - ref_before, "right"))
        prev = e
        if hi - lo < 2:
            continue
        for name, v in nodes.items():
            seg = np.abs(v[lo:hi] - v[hi - 1]) > band
            if not seg.any():
                continue
            j = lo + int(np.nonzero(seg)[0][-1]) + 1      # first sample back inside
            ts = float(t[min(j, len(t) - 1)])
            events.append((name, ts))
            s = round(e - ts, 3)
            if e not in per_edge or s < per_edge[e][0]:
                per_edge[e] = (s, name, ts)
    return per_edge, events


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("vcd")
    ap.add_argument("--per", type=float, default=100.0)
    ap.add_argument("--init", type=float, default=100.0)
    ap.add_argument("--scope", default="")
    ap.add_argument("--exclude", action="append", default=[])
    a = ap.parse_args(argv)
    ev, unk = vcd_events(Path(a.vcd), a.init, a.scope, a.exclude)
    r = slack(ev, a.per, a.init)
    print(f"events {len(ev)}, min slack {r['min_slack_ps']} ps "
          f"({r.get('min_slack_per')} PER) at {r.get('node')} t={r.get('t_ps')} "
          f"edge {r.get('edge_ps')}; x/z after INIT: {len(unk)}")


if __name__ == "__main__":
    main()
