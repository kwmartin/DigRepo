"""Directed stimulus for the flip-flop equivalence benches (ff_equivalence.py
--directed).

Built from the cell's next-value equation L0_IN = f(data inputs, STATE)
(TstSchems/ff_generation_list.yml, docs/FlipFlop_101.md §3-4), not from random
changes:

- **Initialization**: the async controls (R, S, INIT) are pulsed in the
  clock-low phase -- asserted 0.1 PER and released 0.35 PER after a falling
  edge -- never near an active edge (INIT is used only to initialize).
- **Path cases**: for each set of up to kmax data inputs changing together
  (inputs from one clock domain change at the same time) and each state s,
  a change at the timing case's phase that changes L0_IN, in both
  directions: s -> ~s (the output changes at the edge; the gated enable
  turns on) and ~s -> s (the enable turns off).
- **Setup periods** between the cases are the fewest found by a
  breadth-first search over (input vector, state).
- **One more async pulse** mid-run, in the clock-low phase, while the state
  is the opposite of the value the control forces.
"""

import re
from collections import deque
from pathlib import Path
from lib.folders import local

import yaml

SIMLIB = Path(__file__).resolve().parent
GEN_LIST = SIMLIB / "TstSchems/ff_generation_list.yml"
ASSERT_PER, RELEASE_PER = 0.10, 0.35       # async pulse, after a falling edge


# --- the next-value equation ------------------------------------------------

_TOK = re.compile(r"\s*(?:([A-Za-z_]\w*)|(\d+)|(.))")


def _tokens(expr):
    out = []
    for name, num, op in _TOK.findall(expr):
        if name or num or op.strip():
            out.append(name or num or op)
    return out


def parse_next(expr):
    """Return f(vals: dict) -> 0/1 for a Verilog expression of ~ ! & | ^ ?: ( )."""
    toks = _tokens(expr)
    pos = 0

    def peek():
        return toks[pos] if pos < len(toks) else None

    def take(t=None):
        nonlocal pos
        tok = toks[pos]
        if t is not None and tok != t:
            raise SyntaxError(f"expected {t!r}, got {tok!r} in {expr!r}")
        pos += 1
        return tok

    def ternary():
        c = orr()
        if peek() == "?":
            take("?")
            a = ternary()
            take(":")
            b = ternary()
            return lambda v: a(v) if c(v) else b(v)
        return c

    def binary(sub, op, fn):
        def parse():
            left = sub()
            while peek() == op:
                take(op)
                right = sub()
                left = (lambda l, r: lambda v: fn(l(v), r(v)))(left, right)
            return left
        return parse

    def unary():
        t = peek()
        if t in ("~", "!"):
            take()
            x = unary()
            return lambda v: 1 - x(v)
        if t == "(":
            take("(")
            x = ternary()
            take(")")
            return x
        take()
        if t.isdigit():
            return lambda v, k=int(t) & 1: k
        return lambda v, n=t: v[n]

    andd = binary(unary, "&", lambda a, b: a & b)
    xorr = binary(andd, "^", lambda a, b: a ^ b)
    orr = binary(xorr, "|", lambda a, b: a | b)
    f = ternary()
    if pos != len(toks):
        raise SyntaxError(f"trailing tokens in {expr!r}")
    return f


def next_function(cell):
    """f(vals with STATE) for the ungated cell: from ff_generation_list.yml,
    else the model's 'assign L0_IN', else PowerConfig/ff_next_state.yml."""
    entry = (yaml.safe_load(GEN_LIST.read_text()) or {}).get(cell)
    if entry:
        return parse_next(str(entry["next_state"]))
    lib = local("~/.xschem/std28_lib/diglib28_vl.v").read_text()
    m = re.search(r"^module %s\b.*?^endmodule" % re.escape(cell), lib, re.S | re.M)
    a = re.search(r"assign\s+L0_IN\s*=\s*([^;]+);", m.group(0)) if m else None
    if a:
        return parse_next(a.group(1))
    tab = yaml.safe_load((SIMLIB / "PowerConfig/ff_next_state.yml").read_text()) or {}
    if cell in tab:
        return parse_next(str(tab[cell]))
    raise SystemExit(f"{cell}: no next-value equation (generation list, model, ff_next_state.yml)")


# --- the walk ---------------------------------------------------------------

def _reachable(f, data, v0, s0):
    """(vector, state, state just changed) that can occur, one change event
    per period."""
    n = len(data)
    vec = lambda m: {p: (m >> i) & 1 for i, p in enumerate(data)}
    seen = {(v0, s0, 0)}
    q = deque(seen)
    while q:
        m, s, _ = q.popleft()
        for m2 in range(2 ** n):
            s2 = f(vec(m2) | {"STATE": s})
            node = (m2, s2, int(s2 != s))
            if node not in seen:
                seen.add(node)
                q.append(node)
    return seen


def targets(f, data, v0, s0, kmax):
    """{(changed-input mask, s, just_changed, a, b)}: at state s -- which
    the last edge did or did not just change, so QP may still be travelling
    back through the input logic -- changing those inputs together (at most
    kmax; inputs from one clock domain change together) takes L0_IN from a
    to b != a. For a cell whose next value does not depend on the state (D,
    DL), right after an edge L0_IN equals the new state, so its ~s -> s
    direction needs two changes in one period (a pulse) and never occurs."""
    n = len(data)
    vec = lambda m: {p: (m >> i) & 1 for i, p in enumerate(data)}
    nxt = lambda m, s: f(vec(m) | {"STATE": s})
    out = set()
    for m, s, ch in _reachable(f, data, v0, s0):
        for m2 in range(2 ** n):
            d = m ^ m2
            if d and bin(d).count("1") <= kmax and nxt(m, s) != nxt(m2, s):
                out.add((d, s, ch, nxt(m, s), nxt(m2, s)))
    return out


def plan_walk(f, data, v0, s0, kmax):
    """Fewest periods covering every target. Returns [(vector, kind)], one
    per period; kind is the target or 'setup'."""
    n = len(data)
    vec = lambda m: {p: (m >> i) & 1 for i, p in enumerate(data)}
    nxt = lambda m, s: f(vec(m) | {"STATE": s})
    key = lambda m, s, ch, m2: (m ^ m2, s, ch, nxt(m, s), nxt(m2, s))
    todo = targets(f, data, v0, s0, kmax)
    node0 = (v0, s0, 0)
    seq = []
    while todo:
        prev = {node0: None}
        q = deque([node0])
        hit = None
        while q and hit is None:
            cm, cs, cc = q.popleft()
            for m2 in range(2 ** n):
                if key(cm, cs, cc, m2) in todo:
                    hit = (cm, cs, cc, m2)
                    break
                s2 = nxt(m2, cs)
                node = (m2, s2, int(s2 != cs))
                if node not in prev:
                    prev[node] = ((cm, cs, cc), m2)
                    q.append(node)
        if hit is None:
            raise RuntimeError(f"unreachable targets: {sorted(todo)}")
        cm, cs, cc, m2 = hit
        path, node = [], (cm, cs, cc)
        while prev[node] is not None:
            node, pm2 = prev[node]
            path.append(pm2)
        seq += [(vec(pm2), "setup") for pm2 in reversed(path)]
        t = key(cm, cs, cc, m2)
        seq.append((vec(m2), t))
        todo.discard(t)
        s2 = nxt(m2, cs)
        node0 = (m2, s2, int(s2 != cs))
    return seq


def directed_events(pins, per, init_time, phase, f, async_values, kmax=2):
    """Absolute time -> {pin: value}, run end, and a summary.

    async_values: {pin: forced STATE} for the async controls (R: 0, S: 1,
    INIT: the static Q0/D0 value)."""
    data = pins["data"]
    e0 = -(-init_time // per) * per                   # first edge at/after INIT_TIME
    t_edge = lambda k: e0 + (1 + k) * per              # falling edge that opens period k
    ev = {}
    asyncs = pins["async_high"] + pins["async_low"]

    def pulse(k):
        for p in asyncs:
            act = 1 if p in pins["async_high"] else 0
            ev.setdefault(round(t_edge(k) + ASSERT_PER * per, 3), {})[p] = act
            ev.setdefault(round(t_edge(k) + RELEASE_PER * per, 3), {})[p] = 1 - act
        # just before the release: both cells must hold the forced value
        ev.setdefault(round(t_edge(k) + RELEASE_PER * per - 1.0, 3), {})["__async_check"] = \
            next(iter(async_values.values()))

    k = 0
    v = {p: 0 for p in data}
    s = 0
    if asyncs:
        pulse(k)                                       # initialization
        forced = next(iter(async_values.values()))
        s = f(v | {"STATE": forced})                   # the edge closing the pulse period
        k += 1
    m0 = sum(v[p] << i for i, p in enumerate(data))
    s0_walk = s
    walk = plan_walk(f, data, m0, s, kmax)
    cases = 0
    for vec, kind in walk:
        t = round(t_edge(k) + phase * per, 3)
        ch = {p: vec[p] for p in data if vec[p] != v[p]}
        if ch:
            ev.setdefault(t, {}).update(ch)
        s = f(vec | {"STATE": s})
        v = vec
        cases += kind != "setup"
        k += 1
    if asyncs:                                         # mid-run pulse against the state
        forced = next(iter(async_values.values()))
        while s == forced:                             # a setup period toggling the state
            flips = [p for p in data if f(v | {p: 1 - v[p], "STATE": s}) != s]
            if not flips:
                break
            p = flips[0]
            v = v | {p: 1 - v[p]}
            ev.setdefault(round(t_edge(k) + phase * per, 3), {})[p] = v[p]
            s = f(v | {"STATE": s})
            k += 1
        pulse(k)
        s = f(v | {"STATE": forced})
        k += 1
    run_end = round(t_edge(k) + per / 2, 3)
    summary = {"periods": k, "path_cases": cases, "max_simultaneous": kmax,
               "path_targets": len(targets(f, data, m0, s0_walk, kmax)),
               "setup_periods": k - cases}
    return ev, run_end, summary
