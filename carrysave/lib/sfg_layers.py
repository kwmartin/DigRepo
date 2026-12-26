"""Placing the signal-flow graph of a circuit with real products, such as a resonator: elements in columns by signal order
(docs/struct_sfg.md section 4b; the older placements of filters: lib/sfg_place.py).

  place(g, cfg)   graph of lib/sfg_graph.py -> (figure nodes, figure branches, coeffs)

The columns, rows and wires are found by lib/sfg_blocks.py place(), as for the block view. Here each element becomes a box for it, with
one pin at the left, one above and one below; which wire takes which pin is tried out: the cheapest drawing is kept (cost).
As in all these figures nothing enters an element from the right. cfg: `place:` with `layers:` in tools/struct_sfg.yaml.
"""
from itertools import permutations

import sfg_blocks
import sfg_place
from sfg_graph import NotDrawable

HALF = 2                                                 # half the width kept for an element, in grid steps


def boxes(g, sides, cfg):
  """The elements as boxes for sfg_blocks.place(). sides: {element: the side ('left', 'top', 'bottom') of each of its wires}."""
  out, far = {}, cfg['side']
  pair = lambda e: '-' if e['pair'] else ''
  for n, d in g['nodes'].items():
    if d['type'] == 'input': continue
    ins = [e for e in g['edges'] if e['dst'] == n]
    used = sides[n]
    # rows above the middle: a wire that enters there, a register's name, or a coefficient's circle and its name
    up = 4 if d['type'] == 'mult' else 2 if d['type'] == 'delay' else 1
    if 'top' in used: up = max(up, far)
    down = far if 'bottom' in used else 1
    y = {'left': up, 'top': up - far, 'bottom': up + far}
    x = {'left': -HALF, 'top': 0, 'bottom': 0}
    out[n] = {'rows': {**{f"i{e['id']}": y[s] for e, s in zip(ins, used)}, 'out': up}, 'middle': up, 'high': up + down + 1,
              'wide': 2 * HALF, 'x': {**{f"i{e['id']}": x[s] for e, s in zip(ins, used)}, 'out': HALF},
              'ins': [{'id': f"i{e['id']}", 'label': '', 'net': 'gain' if e['shift'] else '', 'from': (e['src'], None if g['nodes'][e['src']]['type'] == 'input' else 'out')} for e in ins],
              'outs': [{'id': 'out', 'label': '', 'net': ''}], 'state': d['type'] == 'delay', 'count': 1, 'cell': ''}
  return out


def draw(g, sides, cfg):
  """Nodes and branches with these sides."""
  first = {}                                             # an element whose output is several outputs of the circuit: the first one is drawn
  for o, n in g['outputs'].items(): first.setdefault(n, o)
  b = {'boxes': boxes(g, sides, cfg), 'inputs': {n: {'net': n} for n, d in g['nodes'].items() if d['type'] == 'input'},
       'outputs': [{'id': o, 'label': o, 'net': '', 'from': (n, 'out')} for n, o in first.items()]}
  width = lambda t, kind: 2 * cfg['label_half'] if t == 'gain' else 2.2 * len(t)
  nodes, br, _ = sfg_blocks.place(b, cfg, width)
  edges = {f"{e['dst']}.i{e['id']}": e for e in g['edges']}
  side = {f"{n}.i{e['id']}": s for n, ss in sides.items() for e, s in zip([e for e in g['edges'] if e['dst'] == n], ss)}
  place = {n: d['at'] for n, d in nodes.items()}
  out, coeffs, wires = {}, {}, []
  for n, d in nodes.items():
    e = g['nodes'].get(n) or g['nodes'].get(n[3:] if n.startswith('In_') else None)
    if n.startswith('Out_') or not e: out[n] = {k: v for k, v in d.items() if k != 'style'}
    else:
      name = n[3:] if e['type'] == 'input' else n
      out[name] = {'type': e['type'], 'at': d['at'], 'width': e['width'], **{k: e[k] for k in ('net', 'nets', 'pair', 'pairs', 'frac', 'constant', 'unsigned', 'takes', 'inverted') if e.get(k) and (k != 'pair' or all(e[k]))}}
      if e['type'] in ('input', 'delay'): out[name]['label'] = e['net'] or e['label']
    if n.startswith('Out_'): out[n]['net'] = out[n]['label']
  for n, d in g['nodes'].items():
    if d['type'] == 'mult':
      x, y = out[n]['at']
      if g.get('complex'):
        sfg_place.coefficient(g, n, out, wires, [x, y - cfg['coef_up']])
        continue
      c = d['coefficient']
      out['C_' + n] = {'type': 'input', 'at': [x, y - cfg['coef_up']], 'label': c['name'], 'label_side': 'above', 'coefficient': {'net': c['net'], 'scale': c['scale']}}
      wires.append({'from': 'C_' + n, 'to': n})
  into = {b_['to']: b_['from'] for b_ in br}
  def source(p):
    while p in into: p = into[p]
    return p.split('.')[0]
  after = {}
  for q in br: after.setdefault(q['from'], []).append(q['to'])
  def carried(p):
    """The graph's edges that a wire to the point p leads to."""
    return [edges[p]] if p in edges else [e for q in after.get(p, []) for e in carried(q)]
  for w in br:
    a, z = w['from'].removeprefix('In_') if w['from'].startswith('In_') else w['from'].split('.')[0], w['to']
    via = [*w.get('via', [])]
    e = edges.get(z)
    if e and side[z] != 'left':                          # into the element from above or below
      x, y = place[e['dst']]
      via.append([x, y + (-1 if side[z] == 'top' else 1) * cfg['side'] * cfg['row']])
    far = carried(z)                                     # double as long as both the sum and the carry are needed further on
    pair = any(f['pair'] for f in far) or {f.get('half') for f in far} >= {'SUM', 'CRY'}
    sfg_place.new_branch(wires, coeffs, cfg, a, e['dst'] if e else z, e, via=via, pair=pair)
  return out, wires, coeffs


def cost(nodes, br, cfg):
  """How bad a drawing is: crossings, bends, length of the wires, and subtracted wires that enter above."""
  w, segs, into = cfg['weights'], [], {b['to']: b['from'] for b in br if nodes[b['to']]['type'] == 'dot'}
  def source(n):
    while n in into: n = into[n]
    return n
  bends = below = 0
  for b in br:
    s = sfg_place.segments(nodes, b)
    segs += [(source(b['from']), p, q) for p, q in s if p != q]
    bends += len(s) - 1
    below += b.get('sign') == '-' and s[-1][0][1] < s[-1][1][1]
  flat = [q for q in segs if q[1][1] == q[2][1]]
  up = [q for q in segs if q[1][0] == q[2][0]]
  cross = sum(h[0] != v[0] and min(h[1][0], h[2][0]) < v[1][0] < max(h[1][0], h[2][0]) and min(v[1][1], v[2][1]) < h[1][1] < max(v[1][1], v[2][1]) for h in flat for v in up)
  return (w['crossing'] * cross + w['bend'] * bends + w['below'] * below
          + w['length'] * sum(abs(p[0] - q[0]) + abs(p[1] - q[1]) for _, p, q in segs))


def place(g, cfg):
  """The cheapest drawing: starting from wires in the netlist's order, the sides of one element after the other are tried out."""
  ways = {}
  for n, d in g['nodes'].items():
    if d['type'] == 'input': continue
    ins = [e for e in g['edges'] if e['dst'] == n]
    if len(ins) > (3 if d['type'] in ('adder', 'csa', 'cpa') else 1):
      raise NotDrawable(f'{n}: more wires than sides; this placement cannot draw it')
    ways[n] = [p for p in permutations(('left', 'top', 'bottom'), len(ins)) if 'left' in p or not ins]
  sides = {n: w[0] for n, w in ways.items()}

  def attempt(s):
    try:
      made = draw(g, s, cfg)
    except ValueError:                                   # no way found for the wires
      return float('inf'), None
    return cost(*made[:2], cfg), made
  best, made = attempt(sides)
  better = True
  while better:
    better = False
    for n, w in ways.items():
      for p in w:
        if p == sides[n]: continue
        c, m = attempt({**sides, n: p})
        if c < best - 1e-6: best, made, sides, better = c, m, {**sides, n: p}, True
  if not made:
    raise NotDrawable('no way found for the wires')
  nodes, br, coeffs = made
  sfg_place.finish(g, nodes, br, cfg)
  return nodes, br, coeffs
