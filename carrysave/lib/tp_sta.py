"""Static timing analysis of a flat graph (lib/tp_netlist.Flat), per half period; docs/procedures/timing_power.md
rule 6, plan step 5.

Arc delay of a gate from input p to output o: over every table transition in which p changes and o switches, at the
output's load, the largest (late) and the smallest (early). Sources of half h (A: h = 0, B: h = 1): the clock input
at h x PER/2, the bench inputs whose change falls in that half, and every flip-flop whose clock, clear or load pin
is reached (Q at that pin's arrival + clock-to-Q, smallest / largest over outputs and edges). late = max over a
gate's inputs of (late arrival + late arc), early = min of (early arrival + early arc). Independent of the vectors:
every vector change in half h must lie between its early and late arrival (rule 6).
"""
from tp_cells import CFG


def arcs(g, cl):
  """{(p, o): (early, late)} for gate g (tp_cells.Gate) with output loads cl."""
  out = {}
  for tr in g.e['transitions'].values():
    if not tr.get('switching'):
      continue
    changing = [p for p, c in zip(g.inputs, tr['code'].split()) if c != '0']
    for o in tr['switching']:
      d = g.delay_ps(tr, cl, o)
      for p in changing:
        lo, hi = out.get((p, o), (d, d))
        out[(p, o)] = (min(lo, d), max(hi, d))
  return out


def sta(flat, t_in, h=0, per=None):
  """{net: (early, late, (leaf, pin) of the late path)} for half h; t_in: {input name: time it changes, ps}."""
  clk = CFG['clock_input']
  half = per / 2 if per else float('inf')
  arr = {}
  for n in flat.inputs:
    name = n[:n.index('[')]
    if name == clk:
      tt = 0.0 if h == 0 else half
    elif name in t_in and (t_in[name] < half) == (h == 0):
      tt = t_in[name]
    else:
      continue
    arr[n] = (tt, tt, None)
  cache = {}
  for lf in flat.order:
    if lf.model == 'flop':
      fl = flat.cells.flop(lf.sym)
      src = [(arr[lf.ins[p]], p) for p in flat.ctl_pins(lf) if p in lf.ins and lf.ins[p] in arr]
      if not src:
        continue
      e0 = min(a[0] for a, _ in src)
      l0, via = max((a[1], p) for a, p in src)
      for o, n in lf.outs.items():
        ds = [fl.clock_to_q(o, edge, flat.out_load(n), flat.cells) for edge in ('rise', 'fall')]
        arr[n] = (e0 + min(ds), l0 + max(ds), (lf, via))
      continue
    g = flat.cells.gate(lf.sym)
    key = (lf.sym, tuple(sorted((o, round(flat.out_load(n), 6)) for o, n in lf.outs.items())))
    if key not in cache:
      cache[key] = arcs(g, {o: flat.out_load(n) for o, n in lf.outs.items()})
    ac = cache[key]
    for o, n in lf.outs.items():
      best = None
      for p in g.inputs:
        a = arr.get(lf.ins[p])
        if a is None or (p, o) not in ac:
          continue
        lo, hi = ac[(p, o)]
        e, l = a[0] + lo, a[1] + hi
        if best is None:
          best = [e, l, (lf, p)]
        else:
          best[0] = min(best[0], e)
          if l > best[1]:
            best[1], best[2] = l, (lf, p)
      if best:
        arr[n] = tuple(best)
  return arr


def path(flat, arr, n):
  """The late path to net n: [(net, late arrival, through 'leaf.pin')], back to its source."""
  out = []
  while n in arr:
    e, l, via = arr[n]
    out.append((n, l, f'{via[0]}.{via[1]}' if via else 'bench input'))
    if via is None:
      break
    n = via[0].ins[via[1]]
    if len(out) > 10000:
      break
  return out[::-1]
