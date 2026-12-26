"""Positions and wire routes for a signal-flow graph made by lib/sfg_graph.py, and the measures of a drawn figure
(docs/procedures/sfg_figures.md; plan struct-to-sfg-figures-editor.md).

  place(g, cfg)        graph -> the `figure:` nodes, branches and coeffs of tools/sfg_draw.py, all in one row
  place_stepped(g, cfg)  the same for the hardware view, in equal groups with the register below its carry-propagate adder
  measures(fig, pen)   what is too close, overlapping or uneven in a drawn figure

Placement: all elements stand on one main row, in an order with little feedback; neighbours that are connected get a straight
wire; every other wire runs in a horizontal track above (added) or below (subtracted) the row, the shortest innermost.
All positions are in grid steps. cfg: `place:` in tools/struct_sfg.yaml.
"""
from sfg_graph import NotDrawable
from collections import defaultdict

from sfg_graph import COEFFICIENT


def order(g):
  """Element order along the main row: from the netlist's order, single elements are moved while that lowers the cost
  (100 per wire going back into a sum, 1 per position a wire spans). A wire out of a delay may go back freely."""
  typ = {n: d['type'] for n, d in g['nodes'].items()}
  after = {e['src']: e['dst'] for e in g['edges'] if typ[e['src']] == 'mult'}      # a multiplier stays before its register
  after |= {e['src']: e['dst'] for e in g['edges'] if e['src'] in after.values() and typ[e['src']] != 'delay'}     # with a rounding between them
  def last(n):
    while n in after: n = after[n]
    return n
  constant = {n for n, d in g['nodes'].items() if 'constant' in d}
  seq = sorted((n for n in typ if n not in after and n not in constant), key=lambda n: typ[n] != 'input')
  ends = [(e['src'], last(e['dst'])) for e in g['edges'] if e['src'] not in after and e['src'] not in constant]

  def cost(s):
    at = {n: i for i, n in enumerate(s)}
    c = 0
    for a, b in ends:
      d = at[b] - at[a]
      c += abs(d) + (100 if d < 0 and typ[a] != 'delay' else 10 if d < 0 else 0)
    return c

  def improve(seq):
    best, better = cost(seq), True
    while better:
      better = False
      for n in list(seq):
        rest = [x for x in seq if x != n]
        c, i = min((cost(rest[:i] + [n] + rest[i:]), i) for i in range(len(rest) + 1))
        if c < best:
          seq, best, better = rest[:i] + [n] + rest[i:], c, True
    return best, seq
  def chain(n):                                          # n after the adders that lead only to it
    src = [a for a, b in ends if b == n]
    return (chain(src[0]) if len(src) == 1 and typ[src[0]] in ('adder', 'csa', 'cpa') else []) + [n]
  # a second start: each output's register after its sum, in the outputs' order
  other = [n for n in seq if typ[n] == 'input'] + [x for r in dict.fromkeys(g['outputs'].values()) for x in chain(r) if x in seq]
  other = list(dict.fromkeys(other)); other += [n for n in seq if n not in other]
  seq = min(improve(seq), improve(other), key=lambda q: q[0])[1]
  before = {r: m for m, r in after.items()}
  def line(n):
    return (line(before[n]) if n in before else []) + [n]
  return [x for n in seq for x in line(n)]


def constants(g):
  """{element: the constant that enters it}, and the graph's edges without these."""
  held = {n for n, d in g['nodes'].items() if 'constant' in d}
  return {e['dst']: e['src'] for e in g['edges'] if e['src'] in held}, [e for e in g['edges'] if e['src'] not in held]


def constant(g, n, nodes, br, at):
  """The small input of the constant n, at the grid position `at`; its wire goes to `to`."""
  d = g['nodes'][n]
  nodes[n] = {'type': 'input', 'at': at, 'label': d['label'], 'label_side': 'above', 'constant': d['constant']}
  br.append({'from': n, 'to': next(e['dst'] for e in g['edges'] if e['src'] == n)})


def number(g):
  """Where the check takes c + jd from: the two tables, or the two numbers from which the circuit makes its tables."""
  if g.get('numbers'): return {'coefficient': {'nets': g['numbers'], **g['coef']}}
  return {'tables': [g['tables'][k] for k in ('c', 'd')], **(g['coef'] if g['coef']['scale'] != 19 else {})}


def coefficient(g, m, nodes, br, at):
  """The coefficient input of the multiplier m, at the grid position `at`, its label above it."""
  n = 'C_' + m
  nodes[n] = {'type': 'input', 'at': at, 'label': COEFFICIENT, 'label_side': 'above', **number(g)}
  br.append({'from': n, 'to': m})


def finish(g, nodes, br, cfg):
  """Marks the wires of complex signals (drawn bold) and names both halves of the output, then places the gains' labels."""
  if g.get('complex'):
    for b in br:
      b['complex'] = True
    for d in nodes.values():
      if d['type'] == 'output':
        d['nets'] = g['out_nets'][d['net']]
  labels(nodes, br, cfg)


def gain_names(g, given, letter='k'):
  """{'XI0': 'k1', ...}: a name for the gains into each sum. The wires of one sum with the same shift share a name;
  `given` (the figure file's `names`, the designer's) is kept, the others are numbered in order. A sum with two different
  shifts has one entry per wire, 'IN -> XI0'."""
  net = lambda n: g['nodes'][n]['net'] or n
  names, count = {}, 0
  for n in list(g['nodes']) if g.get('layers') else order(g):
    ins = [e for e in g['edges'] if e['dst'] == n and e['shift']]
    one = len({e['shift'] for e in ins}) == 1
    for key in dict.fromkeys(net(n) if one else f"{net(e['src'])} -> {net(n)}" for e in ins):
      count += 1
      names[key] = given.get(key, f'{letter}{count}')
  shifts = {}
  for e in g['edges']:
    if e['shift']:
      k = names.get(net(e['dst'])) or names[f"{net(e['src'])} -> {net(e['dst'])}"]
      if shifts.setdefault(k, e['shift']) != e['shift']:
        raise ValueError(f'names: {k} is given to gains of different size')
      e['name'] = k
  unknown = set(given) - set(names)
  return {**names, **{k: given[k] for k in unknown}}, unknown


def new_branch(br, coeffs, cfg, a, b, e=None, **kw):
  """Appends the wire a -> b; e: the graph's edge it draws (its sign, gain and whether it is a sum/carry pair)."""
  r = {'from': a, 'to': b, **{k: v for k, v in kw.items() if v}}
  if e:
    if e['sign'] < 0: r['sign'] = '-'
    if e.get('half'): r['half'] = e['half']
    if e['shift']:
      k = e['name']
      i = len(k.rstrip('0123456789'))
      coeffs[k] = {'shift': e['shift'], 'value': 2.0 ** -e['shift'],
                   'label': '%s_{%s} = 2^{%s}' % (k[:i], k[i:], str(-e['shift']).replace('-', '−'))}
      r['gain'] = k
      if cfg['stack'] and not kw.get('via'):          # the short wires of the main row: k1 above, = 2^-3 below it
        r['stack'] = True
  br.append(r)
  return r


def place(g, cfg):
  """Returns (figure nodes, figure branches, coeffs)."""
  seq = order(g)
  fixed, edges = constants(g)
  g = {**g, 'edges': edges, 'all': g['edges']}
  pitch, row = cfg['pitch'], cfg['row']
  nxt = dict(zip(seq, seq[1:]))
  fan = defaultdict(list)
  for e in g['edges']:
    fan[e['src']].append(e)
  last_out = [o for o, s in g['outputs'].items() if s == seq[-1]][:1]
  straight = lambda e: nxt.get(e['src']) == e['dst'] and e['sign'] > 0
  # columns, one pitch apart: each element, then its exit (a dot or a bend) if any of its wires leaves the row
  col, exit_, c = {}, {}, cfg['first']
  for n in seq:
    col[n] = c; c += pitch
    if any(not straight(e) for e in fan[n]):
      exit_[n] = c; c += pitch
  # the side by which each wire enters its sum
  side = {}
  for n in seq:
    ins = [e for e in g['edges'] if e['dst'] == n and not straight(e)]
    free = ['top', 'bottom']
    ins.sort(key=lambda e: (e['sign'] > 0, abs(col[e['src']] - col[n])))
    for e in ins:
      want = 'bottom' if e['sign'] < 0 else 'top'
      s = want if want in free else free[0] if free else None
      if s is None or g['nodes'][n]['type'] == 'delay':
        raise NotDrawable(f'{n}: more wires than sides; this placement cannot draw it')
      free.remove(s); side[id(e)] = s
  # tracks: the shortest wire takes the innermost track that is free over its length
  track, busy = {}, {'top': [], 'bottom': []}
  for e in sorted((e for e in g['edges'] if id(e) in side), key=lambda e: abs(exit_[e['src']] - col[e['dst']])):
    a, b = sorted((exit_[e['src']], col[e['dst']]))
    rows, t = busy[side[id(e)]], 0
    while t < len(rows) and any(a <= q + cfg['clear'] and p - cfg['clear'] <= b for p, q in rows[t]):
      t += 1
    if t == len(rows):
      rows.append([])
    rows[t].append((a, b)); track[id(e)] = t
  y = lambda e: row + (-1 if side[id(e)] == 'top' else 1) * (cfg['first_track'] + track[id(e)] * cfg['track'])

  nodes, br, coeffs = {}, [], {}
  for n in seq:
    d = g['nodes'][n]
    nodes[n] = {'type': d['type'], 'at': [col[n], row], 'width': d['width']}
    for k in ('net', 'nets', 'pair', 'pairs', 'unsigned', 'frac'):
      if d.get(k):
        nodes[n][k] = d[k]
    if d['type'] in ('input', 'delay'):
      nodes[n]['label'] = d['net']
    if d['type'] == 'mult':
      coefficient(g, n, nodes, br, [col[n], row - cfg['coef_up']])
    if n in fixed: constant({**g, 'edges': g['all']}, fixed[n], nodes, br, [col[n], row - cfg['coef_up']])

  branch = lambda a, b, e=None, **kw: new_branch(br, coeffs, cfg, a, b, e, **kw)
  pair = lambda n: g['nodes'][n]['type'] == 'csa'
  for n in seq:
    st = [e for e in fan[n] if straight(e)]
    away = [e for e in fan[n] if not straight(e)]
    start = n
    ends_here = n == seq[-1] and last_out
    if away and len(away) + len(st) + bool(ends_here) > 1:
      start = 'P_' + n
      nodes[start] = {'type': 'dot', 'at': [exit_[n], row]}
      branch(n, start, pair=pair(n))
    for e in st:
      branch(start, e['dst'], e, pair=e['pair'])
    for s in ('top', 'bottom'):
      wires = sorted((e for e in away if side[id(e)] == s), key=lambda e: track[id(e)])
      at = start
      for i, e in enumerate(wires):
        r, bend = y(e), [exit_[n], y(e)]
        if i < len(wires) - 1:                          # the wire goes on outwards: a junction dot at this track
          j = f'T_{n}_{s}{i}'
          nodes[j] = {'type': 'dot', 'at': bend}
          branch(at, j, pair=pair(n))
          at, via = j, [[col[e['dst']], r]]
        else:
          via = [bend, [col[e['dst']], r]]
        if start == n and at == n:                      # no dot: leave to the right, then turn
          via = [[exit_[n], row]] + via
        branch(at, e['dst'], e, via=via, pair=e['pair'])
  if last_out:
    n = seq[-1]
    nodes['Out_' + last_out[0]] = {'type': 'output', 'at': [exit_.get(n, col[n]) + pitch, row], 'label': last_out[0], 'net': last_out[0]}
    branch('P_' + n if 'P_' + n in nodes else n, 'Out_' + last_out[0])
  finish(g, nodes, br, cfg)
  return nodes, br, coeffs


def place_stepped(g, cfg):
  """The hardware view in equal groups of three columns, one group per register: the carry-save adder; the
  carry-propagate adder that resolves its pair, with the register below it; the column in which the register's value rises.
  As everywhere in these figures, nothing enters an element from the right (designer, 2026-12-25): a carry-save adder takes the
  previous register (or a pair) from the left, its register's own feedback from below, any other wire from above. Returns (figure nodes, figure branches, coeffs)."""
  fixed, edges = constants(g)
  g = {**g, 'edges': edges, 'all': g['edges']}
  inc = lambda n: [e for e in g['edges'] if e['dst'] == n]
  typ = {n: d['type'] for n, d in g['nodes'].items() if n not in fixed.values()}
  regs = [n for n in order(g) if typ[n] == 'delay']
  inputs = [n for n in typ if typ[n] == 'input']
  stage, csa_of, mult, rnd = {}, {}, {}, {}
  for r in regs:
    cpa = inc(r)[0]['src'] if inc(r) else None
    if cpa in fixed: rnd[r] = cpa; cpa = inc(cpa)[0]['src']
    if typ.get(cpa) == 'mult':
      mult[r] = cpa; cpa = inc(cpa)[0]['src']
    if typ.get(cpa) != 'cpa' or len(inc(cpa)) != 1 or not inc(cpa)[0]['pair']:
      raise NotDrawable(f'{r}: not a carry-save adder, a carry-propagate adder and a register in line')
    csa_of[r] = inc(cpa)[0]['src']; stage[csa_of[r]] = (cpa, r)
  if len(inputs) != 1 or len(stage) * 3 + len(mult) + len(rnd) + 1 != len(typ):
    raise NotDrawable('the stepped layout needs one input and one carry-save adder for each register')
  p, low = cfg['pitch'], cfg['row'] + (cfg['mult_drop'] if rnd else 0)
  high = low - cfg['drop'] - (cfg['mult_drop'] if rnd else 0)
  nodes, br, coeffs, col, rise = {}, [], {}, {}, {}
  branch = lambda a, b, e=None, **kw: new_branch(br, coeffs, cfg, a, b, e, **kw)

  def node(n, at, **kw):
    d = g['nodes'][n]
    nodes[n] = {'type': d['type'], 'at': at, 'width': d['width'], **{k: d[k] for k in ('net', 'nets', 'pair', 'pairs', 'unsigned', 'frac') if d.get(k)}, **kw}
  src = inputs[0]
  node(src, [cfg['first'], high], label=g['nodes'][src]['net'])
  rise[src] = cfg['first'] + p
  x = rise[src] + p
  for r in regs:
    c = csa_of[r]
    col[c] = x
    node(c, [x, high]); node(stage[c][0], [x + p, high])
    node(r, [x + p, low], label=g['nodes'][r]['net'], label_at=[x + p - cfg['name_left'] - (len(g['nodes'][r]['net']) + 1) // 4, low])
    if r in mult:                                       # a complex multiplier between the adder and the register
      node(mult[r], [x + p, high + cfg['mult_drop']])
      coefficient(g, mult[r], nodes, br, [x + p - cfg['coef_left'], high + cfg['mult_drop']])
    if r in rnd:                                        # and a rounding below it
      node(rnd[r], [x + p, high + 2 * cfg['mult_drop']])
      constant({**g, 'edges': g['all']}, fixed[rnd[r]], nodes, br, [x + p - cfg['coef_left'] - 1, high + 2 * cfg['mult_drop']])
    rise[r] = x + 2 * p
    x += 3 * p
  sources = [src] + regs
  before = dict(zip([csa_of[r] for r in regs], sources))
  # the side each wire enters: pairs and the previous register left, own feedback below, the rest from above
  taken, near, far, back = {}, {n: [] for n in sources}, [], {}
  for e in sorted((e for e in g['edges'] if e['dst'] in col), key=lambda e: (not e['pair'], e['sign'] < 0, e['shift'])):
    d = e['dst']
    if e['pair']: s = 'left'
    elif e['sign'] > 0 and csa_of.get(e['src']) == d: s = 'below'
    elif e['sign'] > 0 and before[d] == e['src']: s = 'left'
    else: s = 'top'
    if (d, s) in taken: s = 'top'
    if (d, s) in taken:
      raise NotDrawable(f'{d}: more wires than sides; the stepped layout cannot draw it')
    taken[d, s] = e
    if s == 'top': far.append(e)
    elif s == 'below': back[e['src']] = e
    elif not e['pair']: near[e['src']].append(e)
  tracks = []                                           # above the adders, the shortest wire innermost
  level = {n: {} for n in sources}                      # source: {row: wires that leave its rising wire there}
  for n in sources:
    if near[n]: level[n][high] = near[n]
  for e in sorted(far, key=lambda e: (abs(rise[e['src']] - col[e['dst']]), e['id'])):
    a, b = sorted((rise[e['src']], col[e['dst']]))
    t = 0
    while t < len(tracks) and any(a <= q + cfg['clear'] and r - cfg['clear'] <= b for r, q in tracks[t]):
      t += 1
    if t == len(tracks): tracks.append([])
    tracks[t].append((a, b))
    level[e['src']].setdefault(high - cfg['first_track'] - t * cfg['track'], []).append(e)
  # the pair of each carry-save adder: right to its carry-propagate adder, and over it to another carry-save adder
  for c, (cpa, r) in stage.items():
    others = [e for e in g['edges'] if e['src'] == c and e['dst'] != cpa]
    at = c
    if len(others) > 1:
      raise NotDrawable(f'{c}: its pair goes to {len(others)} other adders; the stepped layout draws one')
    if others:
      left, over = col[others[0]['dst']] - cfg['enter'], high - cfg['over']
      at, mid = 'P_' + c, col[c] + p / 2
      nodes[at] = {'type': 'dot', 'at': [mid, high]}
      branch(c, at, pair=True)
      branch(at, others[0]['dst'], others[0], pair=True, via=[[mid, over], [left, over], [left, high]])
    branch(at, cpa, pair=True)
    if r in mult:
      branch(cpa, mult[r])
    if r in rnd: branch(mult[r], rnd[r])
    branch(rnd.get(r) or mult.get(r, cpa), r)
  outs = [(o, s) for o, s in g['outputs'].items() if s == regs[-1]][:1]
  for n in sources:
    c, row = rise[n], nodes[n]['at'][1]
    at, via = n, [] if row == high else [[c, row]]
    last = outs and n == regs[-1]
    if bool(last) + (n in back) + bool(level[n]) > 1:
      at, via = 'P_' + n, []
      nodes[at] = {'type': 'dot', 'at': [c, row]}
      branch(n, at)
    if n in back:
      e, under = back[n], low + cfg['under']
      branch(at, e['dst'], e, via=via + [[c, under], [col[e['dst']], under]])
    if last:
      nodes['Out_' + outs[0][0]] = {'type': 'output', 'at': [c + p, row], 'label': outs[0][0], 'net': outs[0][0]}
      branch(at, 'Out_' + outs[0][0])
    rows = sorted(level[n], reverse=True)
    for i, r in enumerate(rows):
      wires, more = level[n][r], i < len(rows) - 1
      if len(wires) + more > 1:
        j = f'T_{n}_{i}'
        nodes[j] = {'type': 'dot', 'at': [c, r]}
        branch(at, j, via=via)
        at, via = j, []
      for e in wires:
        turn = [] if at.startswith('T_') and nodes[at]['at'] == [c, r] or (at == n and row == r) else [[c, r]]
        branch(at, e['dst'], e, via=via + turn + ([] if r == high else [[col[e['dst']], r]]))
  finish(g, nodes, br, cfg)
  return nodes, br, coeffs


def segments(nodes, b):
  p = [nodes[b['from']]['at']] + b.get('via', []) + [nodes[b['to']]['at']]
  return list(zip(p, p[1:]))


def labels(nodes, br, cfg):
  """Each gain above the longest horizontal piece of its wire, as near its middle as keeps it off other wires."""
  upright = [(p[0], *sorted((p[1], q[1]))) for b in br for p, q in segments(nodes, b) if p[0] == q[0] and p[1] != q[1]]
  h, w = cfg['label_up'], cfg['label_half']
  for b in br:
    if not b.get('gain') or not b.get('via'):
      continue
    p, q = max((s for s in segments(nodes, b) if s[0][1] == s[1][1]), key=lambda s: abs(s[0][0] - s[1][0]))
    x0, x1 = sorted((p[0], q[0]))
    if cfg['stack'] and x1 - x0 < 2 * cfg['label_half']:  # a short last piece: two lines, over its visible part
      b['stack'] = True
      b['gain_at'] = [round((x0 + x1 - cfg['box_half']) * 2) / 4, p[1] - h]
      continue
    mid, y = (x0 + x1) / 2, p[1] - h
    xs = [x0 + w + i / 2 for i in range(int((x1 - x0 - 2 * w) * 2) + 1)] or [mid]
    ok = [x for x in xs if not any(abs(c - x) < w and lo < y + 1 and hi > y - 1 for c, lo, hi in upright)]
    b['gain_at'] = [min(ok or xs, key=lambda x: abs(x - mid)), y]


# ── measures of a drawn figure ────────────────────────────────────────────────────────────────────────────────────
def measures(fig, pen, cfg):
  """{measure: value}, and the list of places that break a rule as (what, x, y) in grid steps."""
  g, bad = fig.g, []
  segs = []                                             # (branch index, its signal, p, q) in cm
  source = {}
  into = {b['to']: b['from'] for b in fig.branches}
  for n in fig.points:                                  # a dot carries the signal of the element before it
    s = n
    while fig.points[s]['type'] == 'dot' and s in into:
      s = into[s]
    source[n] = s
  for i, b in enumerate(fig.branches):
    p = fig.path(b)
    segs += [(i, source[b['from']], a, c) for a, c in zip(p, p[1:])]
  say = lambda what, x, y: bad.append((what, round(x / g, 2), round(y / g, 2)))
  flat = lambda s: abs(s[2][1] - s[3][1]) < 1e-6
  span = lambda s, k: sorted((s[2][k], s[3][k]))
  crossings, near = 0, None
  for i, s in enumerate(segs):
    for t in segs[i + 1:]:
      if flat(s) != flat(t):
        h, v = (s, t) if flat(s) else (t, s)
        x, y = v[2][0], h[2][1]
        (a, b), (c, d) = span(h, 0), span(v, 1)
        if s[1] != t[1] and a + 1e-6 < x < b - 1e-6 and c + 1e-6 < y < d - 1e-6:
          crossings += 1
        continue
      k = 0 if flat(s) else 1
      (a, b), (c, d) = span(s, k), span(t, k)
      if min(b, d) - max(a, c) <= 1e-6:
        continue
      dist = abs(s[2][1 - k] - t[2][1 - k]) / g
      if dist < 1e-6:
        if s[0] != t[0]: say('wires on top of each other', max(a, c), s[2][1])
      elif s[1] != t[1] or dist > 1e-6:
        near = dist if near is None else min(near, dist)
        if dist < cfg['min_parallel'] - 1e-6: say('parallel wires too close', max(a, c), s[2][1])
  shapes = [(o, b) for k, o, b in pen.boxes if k == 'shape']
  texts = [(o, b) for k, o, b in pen.boxes if k == 'text']
  hit = lambda a, b, m=0.0: a[0] - m < b[2] and b[0] - m < a[2] and a[1] - m < b[3] and b[1] - m < a[3]
  for i, (n, a) in enumerate(shapes):
    for _, b in shapes[i + 1:]:
      if hit(a, b): say('elements overlap', a[0], a[1])
    for s in segs:
      br = fig.branches[s[0]]
      if n in (br['from'], br['to']): continue
      (x0, x1), (y0, y1) = span(s, 0), span(s, 1)
      if hit(a, (x0, y0, x1, y1)) and s[1] != source.get(n): say(f'wire through {n}', a[0], a[1])
  for i, (n, a) in enumerate(texts):
    for m, b in texts[i + 1:]:
      if hit(a, b): say(f'labels {n} and {m} overlap', a[0], a[1])
    for m, b in shapes:
      inside = a[0] > b[0] and a[1] > b[1] and a[2] < b[2] and a[3] < b[3]      # e.g. z^-1 in its box
      if hit(a, b) and not inside: say(f'label {n} touches {m}', a[0], a[1])
    for s in segs:
      (x0, x1), (y0, y1) = span(s, 0), span(s, 1)
      w = cfg['half_bold'] if fig.branches[s[0]].get('complex') else 0            # a bold line is wider, not longer
      wx, wy = (0, w) if flat(s) else (w, 0)
      if hit(a, (x0 - wx, y0 - wy, x1 + wx, y1 + wy), cfg['label_clear']): say(f'label {n} touches a wire', a[0], a[1])
  gaps = lambda v: sorted({round(b - a, 3) for a, b in zip(v, v[1:])})
  pairs = {n for b in fig.branches if b.get('pair') for n in (b['from'], b['to']) if fig.points[n]['type'] == 'dot'}
  cols = sorted({d['at'][0] for n, d in fig.nodes.items() if n not in pairs}      # columns: elements and upright single wires
                | {x for b in fig.branches if not b.get('pair') for x, y in b.get('via', [])})
  rows = sorted({round(s[2][1] / g, 3) for s in segs if flat(s)})
  return {'crossings': crossings, 'nearest parallel wires (grid steps)': near, 'gaps between columns (grid steps)': gaps(cols),
          'gaps between rows (grid steps)': gaps(rows), 'places that break a rule': len(bad)}, bad
