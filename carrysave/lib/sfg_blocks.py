"""The block view of a Struct netlist: every cell one level down is a box with its pins, every bus a wire
(docs/procedures/sfg_figures.md; plan draw-every-struct-cell.md).

  figure(S, cfg, width)  netlist -> the `figure:` nodes and branches of tools/sfg_draw.py, and the pins left out
  check(arch, S)         every connection read back from the figure's boxes, wires and texts, against the netlist's
  touching(fig)          places where a reader would join the wires of two signals

A bit is (net, number), or ('1', value) for a constant, as in Struct. Buffers are followed through: a bit stands for the bit before
the buffer. A row of equal cells (LR_19 ... LR_0) is one box if each pin's bits are one word in order, or the same for all cells;
the latter pin is marked "(all 20)". If each cell's pin takes one bit from each of several buses, every bit of the pin is drawn as
a pin of its own, D[3] (of 20): bit 3 of all 20 cells. A pin made of several signals is drawn as several pins, each with the bits it takes.
Signals called KC__0 ... KC__15, as iVerilog writes the words of an array, are taken as the array KC[15:0] (arrays).
cfg: `blocks:` in tools/struct_sfg.yaml. In place(), heights are in rows; positions in the figure are in grid steps.
"""
import copy
import re
from bisect import bisect_right, insort
from collections import defaultdict
from itertools import groupby
from string import Template

MARK = '»'                               # T3 » at an output, » T3 at an input: joined by name, without a wire
WIRING = ('buf', 'tilo', 'tihi')
setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)


# ── reading the netlist ───────────────────────────────────────────────────────────────────────────────────────────
def arrays(S):
  """S with its nets X__0 ... X__n of equal width known as one array X as well; S itself is not changed. words: {X__k: (X, first bit)}."""
  if hasattr(S, 'words'): return S
  found = defaultdict(dict)
  for net in S.width:
    m = re.fullmatch(r'(.+)__(\d+)', net)
    if m and net not in S.dims and net not in S.inputs and net not in S.outputs: found[m[1]][int(m[2])] = net
  S = copy.copy(S)
  S.width, S.dims, S.words = dict(S.width), dict(S.dims), {}
  for x, nets in found.items():
    w = {S.width[n] for n in nets.values()}
    if x in S.width or len(nets) < 2 or len(w) > 1 or set(nets) != set(range(len(nets))): continue
    w = w.pop()
    S.width[x], S.dims[x] = len(nets) * w, (len(nets), w)
    S.words.update({n: (x, k * w) for k, n in nets.items()})
  return S


def elements(S):
  """Single cells {id: {cell, stem, k, pins: {pin: (direction, [bits, lowest first])}}} with buffers followed through, the bits of
  each output, and the number of buffers."""
  root, els, buffers = {}, {}, 0
  for it in S.insts:
    cell = it['b']['cell']
    model = S.y['cells'][cell].get('model')
    if model in WIRING:
      buffers += it['n'] if model == 'buf' else 0
      for i in range(it['n']):
        for k, r in enumerate(it['con']['OUT'][i]):
          root[r] = it['con']['IN'][i][k] if model == 'buf' else ('1', int(model == 'tihi'))
      continue
    for i in range(it['n']):
      array = '[' in it['b']['name']
      if array:
        stem, k = it['b']['name'].split('[')[0], it['lo'] + i
      else:
        stem, k = re.fullmatch(r'(.*?)(\d*)', it['b']['name']).groups()
      name = f'{stem}[{k}]' if array else f'{stem}{k}'
      if name in els:
        raise ValueError(f'{S.name}: two cells would be called {name}')
      els[name] = {'cell': cell, 'stem': stem, 'array': array, 'k': int(k) if k != '' else None,
                   'pins': {p: (it['pins'][p][1], ch[i]) for p, ch in it['con'].items()}}

  def source(r):
    while r in root:
      r = root[r]
    return r
  def word(b):                                           # KC__3, bit 5 -> KC, bit 3*24 + 5
    x = S.words.get(b[0])
    return (x[0], x[1] + b[1]) if x else b
  for el in els.values():
    el['pins'] = {p: (d, [word(source(r) if d == 'in' else r) for r in bits]) for p, (d, bits) in el['pins'].items()}
  outs = {o: [word(source((o, k))) for k in range(S.width[o])] for o in S.outputs}
  return els, outs, buffers


def left_out(S, els, outs):
  """({(cell id, pin): why} for the pins that are not drawn, the bits that are used). Not drawn: clock, reset, unused outputs, and
  the cells that only make the clock."""
  clock = S.mainclk | S.midclk
  why = {}
  for n, el in els.items():
    ins = [b for d, bits in el['pins'].values() if d == 'in' for b in bits]
    if any(b[0] in clock for b in ins) and all(b[0] in clock or b[0] == '1' for b in ins) \
       and all(b[0] in clock for d, bits in el['pins'].values() if d == 'out' for b in bits):
      why.update({(n, p): 'clock' for p in el['pins']})
  for n, el in els.items():
    for p, (d, bits) in el['pins'].items():
      if d == 'in' and all(b[0] in clock for b in bits):
        why[n, p] = 'clock'
      elif d == 'in' and all(b[0] == 'INIT' for b in bits) and 'INIT' in S.inputs:
        why[n, p] = 'reset'
  used = {b for n, el in els.items() for p, (d, bits) in el['pins'].items() if d == 'in' and (n, p) not in why for b in bits}
  used |= {b for bits in outs.values() for b in bits}
  for n, el in els.items():
    for p, (d, bits) in el['pins'].items():
      if d == 'out' and not used & set(bits):
        why.setdefault((n, p), 'unused')
  return why, used


def left_list(S):
  """The pins left out as the figure file lists them: {cell.pin: why}, or cell.pin.bit for part of an output."""
  els, outs, _ = elements(S)
  why, used = left_out(S, els, outs)
  left = {f'{n}.{p}': w for (n, p), w in why.items()}
  for n, el in els.items():
    for p, (d, bits) in el['pins'].items():
      if d == 'out' and (n, p) not in why:
        left.update({f'{n}.{p}.{k + j}': 'unused' for k, r in parts(bits, lambda b: 0) if not used & set(r) for j in range(len(r))})
  return left


def rows(els, why):
  """Cells drawn as one box: [(ids, lowest number first; {pin: 'word', 'each' or a tuple of these, one for each bit}, empty for a
  single cell)]."""
  def bit(x, y):
    return 'each' if x == y else 'word' if x[0] != '1' and y == (x[0], x[1] + 1) else None
  def step(a, b):
    how = {}
    for p, (d, x) in els[a]['pins'].items():
      y = els[b]['pins'][p][1]
      if ((a, p) in why) != ((b, p) in why): return None
      if x[0][0] != '1' and y == [(n, k + len(x)) for n, k in x]: how[p] = 'word'
      elif y == x and d == 'in': how[p] = 'each'
      elif (a, p) in why: how[p] = 'left'
      else:
        how[p] = tuple(bit(*q) for q in zip(x, y))
        if d == 'out' or None in how[p]: return None
    return how
  drawn = [n for n in els if any((n, p) not in why for p in els[n]['pins'])]
  kind = lambda n: (els[n]['cell'], els[n]['stem'], els[n]['array'], els[n]['k'] is not None)
  first = {}
  for n in drawn: first.setdefault(kind(n), len(first))
  groups = []
  for _, same in groupby(sorted(drawn, key=lambda n: (first[kind(n)], els[n]['k'] or 0)), key=kind):
    ids, how = [], {}
    for n in same:
      h = step(ids[-1], n) if ids and els[n]['k'] == els[ids[-1]]['k'] + 1 else None
      if h is not None and (not how or h == how):
        ids.append(n); how = h
      else:
        if ids: groups.append((ids, how))
        ids, how = [n], {}
    groups.append((ids, how))
  return groups


def text(S, bits):
  """Bits (lowest first) of one net, one repeated bit, or constants, in the netlist's own notation: SUM[23:0], 4{NEG}, 0."""
  if bits[0][0] == '1':
    return '0' if not any(v for _, v in bits) else f"{len(bits)}'b" + ''.join(str(v) for _, v in reversed(bits))
  (net, lo), hi = bits[0], bits[-1][1]
  if len(bits) > 1 and lo == hi:
    return f'{len(bits)}{{{text(S, bits[:1])}}}'
  if net in S.dims:
    w = S.dims[net][1]
    if lo % w == 0 and hi % w == w - 1:
      return f'{net}[{hi // w}:{lo // w}]' if hi // w > lo // w else f'{net}[{lo // w}][{w - 1}:0]'
    return f'{net}[{lo // w}][{hi % w}:{lo % w}]' if hi > lo else f'{net}[{lo // w}][{lo % w}]'
  if S.width[net] == 1:
    return net
  return f'{net}[{hi}:{lo}]' if hi > lo else f'{net}[{lo}]'


def parts(bits, of):
  """A word cut into the longest pieces that are one net's bits in order, one bit repeated, or constants: [(first, piece)].
  of(bit): the driving pin of a bit; a piece has one driver."""
  out = []
  for k, b in enumerate(bits):
    if out:
      p = out[-1][1]
      const = b[0] == '1' and p[0][0] == '1'
      up = b[0] != '1' and b == (p[-1][0], p[-1][1] + 1) and (len(p) == 1 or p[1] != p[0]) and of(b) == of(p[0])
      again = b == p[-1] and (len(p) == 1 or p[1] == p[0])
      if const or up or again:
        p.append(b); continue
    out.append((k, [b]))
  return out


def pin_label(p, k, r, runs):
  """D, or D[7:4] for a piece r from bit k on, if the pin has several."""
  return p if len(runs) == 1 else f'{p}[{k + len(r) - 1}:{k}]' if len(r) > 1 else f'{p}[{k}]'


def read(S):
  """{boxes: {name: {cell, count, ins, outs, state}}, inputs, outputs, buffers}; a pin is {id, label, net (its bits as text), from}."""
  els, outs, buffers = elements(S)
  why, used = left_out(S, els, outs)
  driver, boxes, words = {}, {}, {}
  for ids, how in rows(els, why):
    el = els[ids[0]]
    cell = S.y['cells'][el['cell']]
    name = ids[0] if len(ids) == 1 else f"{el['stem']}[{els[ids[-1]]['k']}:{el['k']}]"
    box = boxes[name] = {'cell': el['cell'], 'count': len(ids), 'ins': [], 'outs': [], 'state': bool(cell.get('state')) or 'file' in cell}
    words[name] = []
    for p, (d, bits) in el['pins'].items():
      if (ids[0], p) in why: continue
      if isinstance(how.get(p), tuple):
        for j, h in reversed(list(enumerate(how[p]))):
          words[name].append((f'{p}[{j}]', [els[n]['pins'][p][1][j] for n in (ids if h == 'word' else ids[:1])], h == 'each', True))
        continue
      word = [b for n in (ids if how.get(p) == 'word' else ids[:1]) for b in els[n]['pins'][p][1]]
      if d == 'in':
        words[name].append((p, word, how.get(p) == 'each', False)); continue
      runs = parts(word, lambda b: 0)
      for k, r in reversed(runs):
        if used & set(r):
          box['outs'].append({'id': f'{p}_{k}', 'label': pin_label(p, k, r, runs), 'net': text(S, r)})
          driver.update({b: (name, f'{p}_{k}') for b in r})
  inputs = {}
  for i in S.inputs:
    bits = [(i, k) for k in range(S.width[i])]
    if used & set(bits):
      inputs[i] = {'net': text(S, bits)}
      driver.update({b: (i, None) for b in bits})
  of = driver.get
  for name, box in boxes.items():
    for p, word, each, bitwise in words[name]:
      runs = parts(word, of)
      for k, r in reversed(runs):
        if each: label = pin_label(p, k, r, runs) + f" (all {box['count']})"
        elif not bitwise: label = pin_label(p, k, r, runs)
        elif len(runs) == 1: label = f"{p} (of {box['count']})"
        else: label = f'{p} (cells {k + len(r) - 1}:{k})' if len(r) > 1 else f'{p} (cell {k})'
        box['ins'].append({'id': re.sub(r'\W', '_', f'{p}_{k}'), 'label': label, 'net': text(S, r), 'from': of(r[0])})
  outputs = []
  for o, bits in outs.items():
    for k, r in reversed(parts(bits, of)):
      outputs.append({'id': f'{o}_{k}', 'label': text(S, [(o, k + j) for j in range(len(r))]), 'net': text(S, r), 'from': of(r[0])})
  return {'boxes': boxes, 'inputs': inputs, 'outputs': outputs, 'buffers': buffers}


# ── placing ───────────────────────────────────────────────────────────────────────────────────────────────────────
def layers(g):
  """{box or input: column}. A wire out of a register may go back; every other wire goes to a later column."""
  succ = defaultdict(set)
  for n, b in g['boxes'].items():
    for p in b['ins']:
      if p['from'] and p['from'][0] != n: succ[p['from'][0]].add(n)
  names = [*g['inputs'], *g['boxes']]
  reach = {}
  for n in names:
    seen, todo = set(), [n]
    while todo:
      for m in succ[todo.pop()] - seen: seen.add(m); todo.append(m)
    reach[n] = seen
  state = lambda n: n in g['boxes'] and g['boxes'][n]['state']
  fwd = {n: {m for m in succ[n] if not (n in reach[m] and state(n))} for n in names}
  done, on = set(), []

  def visit(n):                                          # a loop without a register: cut where it is found
    on.append(n)
    for m in sorted(fwd[n], key=names.index):
      if m in on: fwd[n].discard(m)
      elif m not in done: visit(m)
    on.pop(); done.add(n)
  for n in names:
    if n not in done: visit(n)
  col = {n: 0 if n in g['inputs'] else 1 for n in names}
  for _ in names:
    for n in names:
      for m in fwd[n]: col[m] = max(col[m], col[n] + 1)
  after = {m for n in names for m in fwd[n]}
  for n in g['boxes']:                                   # a box nothing leads to stands just before the first box it feeds
    if n not in after and fwd[n]: col[n] = min(col[m] for m in fwd[n]) - 1
  for i in g['inputs']:                                  # an input stands beside the first box it feeds: no long wire
    if fwd[i]: col[i] = min(col[m] for m in fwd[i]) - 1
  least = min(col.values(), default=0)
  return {n: c - least for n, c in col.items()}


def settle(want, height, weight):
  """Tops of a stack of items in order, none above row 0, as near as possible to `want` (weighted least squares)."""
  off, at = [], 0
  for h in height: off.append(at); at += h
  blocks = []
  for w, o, k in zip(want, off, weight):
    blocks.append([(w - o) * k, k, 1])
    while len(blocks) > 1 and blocks[-2][0] / blocks[-2][1] > blocks[-1][0] / blocks[-1][1]:
      a = blocks.pop(); blocks[-1] = [x + y for x, y in zip(blocks[-1], a)]
  y = [round(s / k) for s, k, n in blocks for _ in range(n)]
  return [max(0, a) + o for a, o in zip(y, off)]


def tracks(nets):
  """A track for the upright wire of each net in the space between two columns. nets: {name: (rows on the left, rows on the right)}.
  Returns ({name: track}, None), or (None, row) if two nets block each other: the row of a right-hand pin to move. The order is the
  one with the fewest crossings that a local search finds."""
  need = {n: (l, r) for n, (l, r) in nets.items() if len(set(l) | set(r)) > 1}
  low = {n: min(l + r) for n, (l, r) in need.items()}
  high = {n: max(l + r) for n, (l, r) in need.items()}
  first = {(b, a) for a in need for b in need if a != b and set(need[a][1]) & set(need[b][0])}   # b's upright must be left of a's

  left = {(a, b): 1000 * ((b, a) in first) + sum(low[b] < y < high[b] for y in need[a][1]) + sum(low[a] < y < high[a] for y in need[b][0])
          for a in need for b in need if a != b}         # the cost of a standing left of b
  seq, better = sorted(need, key=lambda n: (min(need[n][1] or need[n][0]), str(n))), True
  while better:
    better = False
    for n in list(seq):                                  # n to the place where it costs least
      i = seq.index(n)
      gain, best = 0, (0, i)
      for j in range(i + 1, len(seq)):
        gain += left[seq[j], n] - left[n, seq[j]]; best = min(best, (gain, j))
      gain = 0
      for j in range(i - 1, -1, -1):
        gain += left[n, seq[j]] - left[seq[j], n]; best = min(best, (gain, j))
      if best[0] < 0: seq.pop(i); seq.insert(best[1], n); better = True
  for i, a in enumerate(seq):
    for b in seq[i + 1:]:
      if (b, a) in first: return None, min(set(need[a][1]) & set(need[b][0]))
  at = {}
  for n in seq:                                          # as far left as the order and the wires already there allow
    at[n] = max([0] + [at[m] + 1 for m in at if (low[n] <= high[m] and low[m] <= high[n]) or (m, n) in first])
  return at, None


def crossed(ends):
  """How many of the straight lines (y left, y right) cross."""
  k, above = 0, []
  for _, y in sorted(ends):
    k += len(above) - bisect_right(above, y); insort(above, y)
  return k


def straighten(items, top, high, ports, hops, column, sweeps):
  """Moves items to free rows, also past others in their column, and passing wires as a whole, as long as that saves bends (2, or 3
  where a wire only passes) or crossings (1). Changes top, and the order in items."""
  row = lambda s: top[s[0]] + ports[s]
  by = defaultdict(list)
  for (c, d), (l, r) in hops.items(): by[c].append((l[0], r))
  chains = [[(('via', d, c)) for (c, d2), (l, _) in hops.items() if d2 == d and l[0][0] == ('via', d, c)] for d in dict.fromkeys(d for _, d in hops)]     # in a fixed order: the same drawing at every run

  def cost(c):
    k, ends = 0, []
    for l, r in by[c]:
      y, ys = row(l), [row(s) for s in r]
      if r and y not in ys: k += 2
      k += sum(3 for s, q in zip(r, ys) if q != y and isinstance(s[0], tuple) and s[0][0] == 'via' and isinstance(l[0], tuple))
      k += 0.01 * sum(abs(y - q) for q in ys)
      ends += [(y, q) for q in ys]
    return k + crossed(ends)
  now = {}                                               # cost of each space as it stands

  def attempt(to):                                       # {item: new row}: kept only if there is room and it is better
    if min(to.values()) < 0 or any(m not in to and y < top[m] + high[m] and top[m] < y + high[n]
                                   for n, y in to.items() for m in items[column(n)]): return False
    near = {c for n in to for c in (column(n) - 1, column(n))}
    for c in near - now.keys(): now[c] = cost(c)
    old = {n: top[n] for n in to}
    top.update(to)
    new = {c: cost(c) for c in near}
    if sum(new.values()) < sum(now[c] for c in near) - 1e-6: now.update(new); return True
    top.update(old); return False
  other = defaultdict(list)
  for l, r in hops.values():
    for a in l:
      for b in r: other[a[0]].append((a, b)); other[b[0]].append((b, a))
  def joined(n, without):                                # the items that straight wires hold together with n
    seen, todo = {n}, [n]
    while todo:
      for a, b in other[todo.pop()]:
        if row(a) == row(b) and b[0] not in seen and b[0] != without: seen.add(b[0]); todo.append(b[0])
    return seen
  for _ in range(sweeps):
    better = False
    for chain in filter(None, chains):
      ends = [row(s) for a, b in ((a, b) for n in chain for a, b in other[n]) for s in (a, b)]
      for y in sorted({*ends, *range(max(0, min(ends) - 8), max(ends) + 9)}): better |= top[chain[0]] != y and attempt({n: y for n in chain})
    for n in list(other):
      for mine, theirs in other[n]:
        y = row(theirs) - ports[mine]
        if y == top[n]: continue
        up = y - top[n]
        better |= (attempt({n: y}) or attempt({m: top[m] + up for m in joined(n, theirs[0])})
                   or any(attempt({n: y + k}) for k in (1, -1, 2, -2, 3, -3) if abs(k) < abs(up)))      # not in line, but nearer
    if not better: break
  for c in items: items[c].sort(key=top.get)


def title(box):
  return box['cell'] + (f" ×{box['count']}" if box['count'] > 1 else '')


def place(g, cfg, width):
  """The figure's nodes and branches. width(text, kind): a text's width in grid steps, kind 'pin', 'net', 'cell' or 'name'."""
  col = layers(g)
  last = max(col.values(), default=0) + 1
  items = defaultdict(list)                              # column: its boxes, inputs, outputs and passing wires, top to bottom
  high, ports = {}, {}                                   # item: rows it takes; (item, pin): its row in the item
  for n, c in col.items():
    items[c].append(n)
    if n in g['inputs']:
      high[n], ports[n, None] = cfg['end_rows'], 0
      continue
    b = g['boxes'][n]
    if 'rows' in b:                                      # an element of a signal-flow graph (lib/sfg_layers.py)
      ports.update({(n, p): y for p, y in b['rows'].items()}); high[n] = b['high']
      continue
    for side in ('ins', 'outs'):
      for i, p in enumerate(b[side]): ports[n, p['id']] = cfg['name_rows'] + cfg['title_rows'] + i
    high[n] = cfg['name_rows'] + cfg['title_rows'] + max(len(b['ins']), len(b['outs']))
  out_col = {}                                           # an output stands in the column after the box it comes from
  for o in g['outputs']:
    n = ('out', o['id'])
    out_col[n] = col[o['from'][0]] + 1 if o['from'] else last
    items[out_col[n]].append(n); high[n] = cfg['end_rows']; ports[n, None] = 0
  nets = defaultdict(list)                               # driving pin -> the pins it goes to
  for n, b in g['boxes'].items():
    for p in b['ins']:
      if p['from']: nets[p['from']].append((n, p['id']))
  for o in g['outputs']:
    if o['from']: nets[o['from']].append((('out', o['id']), None))
  column = lambda n: col[n] if not isinstance(n, tuple) else out_col[n] if n[0] == 'out' else n[2]
  far_apart = {}                                         # pin -> its driving pin, joined by name instead of a wire
  if len(g['boxes']) > cfg['names_over']:
    passed = lambda a, b: b - a - 1 if b > a else a - b + 1       # columns of boxes a wire from column a to column b passes
    for d in list(nets):
      far_apart.update({s: d for s in nets[d] if passed(col[d[0]], column(s[0])) >= cfg['names_from']})
      nets[d] = [s for s in nets[d] if s not in far_apart]
      if not nets[d]: del nets[d]
  hops = {}                                              # (column c, net): (pins on the left, pins on the right) of the space after c
  back = {}                                              # net: its pins in the driver's column or before
  for d, sinks in nets.items():
    c0, far = col[d[0]], max(column(n) for n, _ in sinks)
    for c in range(c0 + 1, far):                         # a wire that passes a column takes a row in it
      items[c].append(('via', d, c)); high['via', d, c] = 1; ports[('via', d, c), None] = 0
    for c in range(c0, max(far, c0 + 1)):
      hops[c, d] = ([d] if c == c0 else [(('via', d, c), None)],
                    [s for s in sinks if column(s[0]) == c + 1] + ([(('via', d, c + 1), None)] if c + 1 < far else []))
    behind = [s for s in sinks if column(s[0]) <= c0]
    if behind: back[d] = behind
  near = defaultdict(list)                               # item: [(its pin, other item, other pin, weight)]
  for left, right in hops.values():
    for a in left:
      for b in right:
        w = cfg['straight'] if isinstance(a[0], tuple) and isinstance(b[0], tuple) else 1
        near[a[0]].append((a[1], *b, w)); near[b[0]].append((b[1], *a, w))
  top = {}
  for c in items:
    y = 0
    for n in items[c]: top[n] = y; y += high[n]
  row = lambda n, p: top[n] + ports[n, p]

  def crossings():
    k = 0
    for c in range(last):
      e = [(row(*a), row(*b)) for (c1, _), (l, r) in hops.items() if c1 == c for a in l for b in r]
      k += crossed(e)
    return k

  def middle(n, side):
    v = sorted(row(m, q) - ports[n, p] for p, m, q, _ in near[n] if (column(m) - column(n)) * side > 0)
    return (v[(len(v) - 1) // 2] + v[len(v) // 2]) / 2 if v else top[n]
  best = None
  for sweep in range(cfg['sweeps']):                     # order in each column: by the middle of what each item connects to
    side = -1 if sweep % 2 == 0 else 1
    for c in sorted(items, reverse=side > 0):
      want = {n: middle(n, side) for n in items[c]}
      items[c].sort(key=want.get)
      ns = items[c]
      top.update(zip(ns, settle([want[n] for n in ns], [high[n] for n in ns], [1] * len(ns))))
    k = crossings()
    if best is None or k < best[0]: best = (k, {c: list(v) for c, v in items.items()}, dict(top))
  items, top = defaultdict(list, best[1]), dict(best[2])

  def wish(n):                                           # one straight wire is worth more than several nearly straight ones
    if not near[n]: return top[n], 1
    most = max(w for *_, w in near[n])
    v = [row(m, q) - ports[n, p] for p, m, q, w in near[n] if w == most]
    return min(v, key=lambda y: abs(y - sum(v) / len(v))), most
  for sweep in range(cfg['sweeps']):
    for c in sorted(items, reverse=sweep % 2 == 1):
      ns = items[c]
      want = [wish(n) for n in ns]
      top.update(zip(ns, settle([w for w, _ in want], [high[n] for n in ns], [k for _, k in want])))
  straighten(items, top, high, ports, hops, column, cfg['sweeps'])
  up = min(top.values())
  for n in top: top[n] -= up

  def space(c):
    """{net: (rows on the left, rows on the right)} of the space after column c, with the wires that go back below."""
    out = {d: ([row(*p) for p in l], [row(*p) for p in r]) for (c1, d), (l, r) in hops.items() if c1 == c}
    for d, sinks in back.items():
      if c == col[d[0]]: out[d][0].append(deep[d])
      here = [row(*s) for s in sinks if column(s[0]) == c + 1]
      if here: out[d] = ([], here + [deep[d]])
    return out
  for _ in range(cfg['tries']):
    deep, taken = {}, []                                 # row of each wire that goes back: below everything it passes
    span = {d: (min(column(s[0]) for s in back[d]) - 1, col[d[0]] + 1) for d in back}
    for d in sorted(back, key=lambda d: span[d][1] - span[d][0]):
      a, b = span[d]
      deep[d] = max([top[n] + high[n] for c in range(a, b + 1) for n in items.get(c, [])] + [t + 1 for a2, b2, t in taken if a2 <= b and a <= b2])
      taken.append((a, b, deep[d]))
    where, stuck = {}, None
    for c in range(-1, last):
      where[c], y = tracks(space(c))
      if y is not None: stuck = (c + 1, y); break
    if not stuck: break
    c, y = stuck                                         # two wires block each other: this item and those below it one row down
    i = next(i for i, n in enumerate(items[c]) if top[n] <= y < top[n] + high[n])
    top[items[c][i]] += 1
    for a, b in zip(items[c][i:], items[c][i + 1:]): top[b] = max(top[b], top[a] + high[a])
  else:
    raise ValueError('block view: no way found for the wires')

  # from rows and columns to grid steps; each column wide enough for its boxes and the texts beside the pins
  R, T = cfg['row'], cfg['track']
  net_of = {(n, p['id']): p['net'] for n, b in g['boxes'].items() for p in b['outs']}
  net_of.update({(i, None): d['net'] for i, d in g['inputs'].items()})
  shown = {(n, p['id']): p['net'] for n, b in g['boxes'].items() for p in b['outs']}      # (item, pin): the text beside it
  shown.update({(n, p['id']): p['net'] for n, b in g['boxes'].items() for p in b['ins'] if not p['from'] or p['net'] != net_of[p['from']]})
  shown.update({(('out', o['id']), None): o['net'] for o in g['outputs'] if o['from'] and o['net'] != net_of[o['from']]})
  shown.update({s: f'{MARK} {t}' for s, t in ((s, net_of[d] if s not in shown else shown[s]) for s, d in far_apart.items())})
  shown.update({d: f'{net_of[d]} {MARK}' for d in far_apart.values() if d in shown})
  for d, sinks in nets.items():                          # a wire that only goes to an output of the same name: the name once
    if len(sinks) == 1 and sinks[0][0][0] == 'out' and d in shown and d not in far_apart.values() \
       and shown[d] == next(o['label'] for o in g['outputs'] if o['id'] == sinks[0][0][1]): del shown[d]
  even = lambda w: 2 * int(-(-w // 2))
  wide = {}
  for n, b in g['boxes'].items():
    if 'wide' in b: wide[n] = b['wide']; continue
    a, z = [max((width(p['label'], 'pin') for p in b[s]), default=0) for s in ('ins', 'outs')]
    wide[n] = even(max(a + z, width(title(b), 'cell'), width(n, 'name')) + cfg['pin_space'])
  drives = set(net_of)
  room = lambda c, right: even(max((width(t, 'net') + cfg['net_space'] for (n, p), t in shown.items()
                                    if column(n) == c and ((n, p) in drives) == right), default=0))
  X, X0, x = {}, {}, 0                                   # column: its left and right edge; space after c: x of its track 0
  for c in range(-1, last + 1):
    if c >= 0:
      ends = [even(width(g['inputs'][n]['net'], 'cell')) + 4 for n in items[c] if c and n in g['inputs']]    # an input's name and circle
      ends += [even(width(o['label'], 'cell')) + 2 for o in g['outputs'] if c < last and out_col['out', o['id']] == c]       # an output's name
      X[c] = (x, x + max([wide.get(n, 0) for n in items[c]] + ends, default=0)); x = X[c][1]
    if c < last:
      gap = cfg['before'] if where[c] else cfg['before'] / 2     # no upright wire: only room for the texts and an arrow
      X0[c] = x + room(c, True) + gap
      x = X0[c] + T * max(where[c].values(), default=0) + gap + room(c + 1, False)
  nodes, pin = {}, {}                                    # pin: (item, pin) -> its name in the figure, its place
  for n, b in g['boxes'].items():
    x0 = X[col[n]][0] + even(X[col[n]][1] - X[col[n]][0] - wide[n]) // 2
    if 'rows' in b:                                      # its middle; its pins are places beside it
      nodes[n] = {'at': [x0 + wide[n] / 2, (top[n] + b['middle']) * R]}
      pin.update({(n, p['id']): (f"{n}.{p['id']}", (x0 + wide[n] / 2 + b['x'][p['id']], row(n, p['id']) * R)) for s in ('ins', 'outs') for p in b[s]})
      continue
    y = (top[n] + cfg['name_rows']) * R
    h = (cfg['title_rows'] + max(len(b['ins']), len(b['outs']))) * R      # from half a row above the title
    key = re.sub(r'\W+', '_', n).strip('_')
    while key in nodes: key += '_'
    nodes[key] = {'type': 'block', 'at': [x0 + wide[n] / 2, y + h / 2 - R / 2], 'size': [wide[n], h], 'label': title(b),
                  'label_at': [x0 + wide[n] / 2, y], 'style': 'cells', 'name': n, 'ports': {}, 'expr': {p['id']: '' for p in b['outs']}}
    for s, side, xp in (('ins', 'left', x0), ('outs', 'right', x0 + wide[n])):
      for p in b[s]:
        yp = row(n, p['id']) * R
        nodes[key]['ports'][p['id']] = [side, yp, p['label']] + ([shown[n, p['id']]] if (n, p['id']) in shown else []) + ([] if p.get('from', True) else ['level'])
        pin[n, p['id']] = (f"{key}.{p['id']}", (xp, yp))
  for i, d in g['inputs'].items():
    pin[i, None] = (f'In_{i}', (X[col[i]][1], top[i] * R))
    nodes[f'In_{i}'] = {'type': 'input', 'at': list(pin[i, None][1]), 'label': d['net'], 'style': 'cells'}
  for o in g['outputs']:
    n, key = ('out', o['id']), f"Out_{o['id']}"
    x = X[out_col[n]][0]
    if o['from']:                                        # no further than needed: past its own text and the upright wires in its row
      c, d = out_col[n] - 1, o['from']
      ups = [X0[c] + T * where[c][m] for m, (l, r) in space(c).items() if m in where[c] and min(l + r) <= top[n] <= max(l + r)]
      x = min(x, 2 * cfg['before'] + max([pin[d][1][0] + (even(width(shown[d], 'net')) if d in shown else 0), *ups])
              + (even(width(shown[n, None], 'net')) if (n, None) in shown else 0))
    pin[n, None] = (key, (x, top[n] * R))
    nodes[key] = {'type': 'output', 'at': list(pin[n, None][1]), 'label': o['label'] if o['from'] else f"{o['label']} = {o['net']}", 'style': 'cells'}
    if (n, None) in shown: nodes[key]['takes'] = shown[n, None]

  # wires: the straight pieces of each net, joined into a tree with dots where three or more meet
  branches, dots = [], 0
  tips = {**{s: -1 for s in far_apart}, **{d: 1 for d in far_apart.values() if d not in nets and d in shown}}
  for k, (s, way) in enumerate(tips.items()):            # a short wire at each end that is joined by name
    key, (x, y) = pin[s]
    tip = f'Tip{k + 1}'
    nodes[tip] = {'type': 'tip', 'at': [x + way * (even(width(shown[s], 'net')) + 2), y]}
    branches.append({'from': tip, 'to': key} if way < 0 else {'from': key, 'to': tip})
  for d, sinks in nets.items():
    pieces, start = set(), pin[d][1]

    def go(p, q):
      if p != q: pieces.add((min(p, q), max(p, q)))
    under = []                                           # x of the uprights that reach the row of the wire going back
    for c in range(-1, last):
      l, r = space(c).get(d, ([], []))
      if not l + r: continue
      xl = start[0] if c == col[d[0]] else X[c][0] if c >= 0 else 0
      ends = {row(*s): pin[s][1][0] for s in sinks if column(s[0]) == c + 1}
      if d not in where[c]:
        go((xl, l[0] * R), (ends.get(r[0], X[c + 1][1]), r[0] * R)); continue
      xt = X0[c] + T * where[c][d]
      ys = sorted({y * R for y in l + r})
      for a, b in zip(ys, ys[1:]): go((xt, a), (xt, b))
      for y in set(l) - {deep.get(d)}: go((xl, y * R), (xt, y * R))
      for y in set(r) - {deep.get(d)}: go((xt, y * R), (ends.get(y, X[c + 1][1]), y * R))
      if deep.get(d) in l + r: under.append(xt)
    for a, b in zip(under, under[1:]): go((a, deep[d] * R), (b, deep[d] * R))
    points = {p for s in pieces for p in s}
    points |= {(p[0], a[1]) for a, b in pieces for p, q in pieces if a[1] == b[1] and p[0] == q[0] and a[0] <= p[0] <= b[0] and p[1] <= a[1] <= q[1]}
    link = defaultdict(set)
    for a, b in pieces:
      k = 0 if a[1] == b[1] else 1
      on = sorted(p for p in points if p[1 - k] == a[1 - k] and a[k] <= p[k] <= b[k])
      for p, q in zip(on, on[1:]): link[p].add(q); link[q].add(p)
    named = {start: pin[d][0], **{pin[s][1]: pin[s][0] for s in sinks}}
    todo = [(start, q) for q in link[start]]
    while todo:
      p, q = todo.pop(0)
      way = [p, q]
      while q not in named and len(link[q]) == 2:
        q = next(m for m in link[q] if m != way[-2]); way.append(q)
      if q not in named:
        if len(link[q]) == 1: raise ValueError(f'block view: a wire of {d} ends nowhere, at {q}')
        dots += 1
        named[q] = f'Dot{dots}'; nodes[named[q]] = {'type': 'dot', 'at': list(q)}
        todo += [(q, m) for m in sorted(link[q]) if m != way[-2]]
      br = {'from': named[p], 'to': named[q]}
      via = [list(b) for a, b, c in zip(way, way[1:], way[2:]) if (a[0] == b[0]) != (b[0] == c[0])]
      if via: br['via'] = via
      branches.append(br)
  bottom = max([(top[n] + high[n]) * R for n in top] + [y * R for y in deep.values()])
  return nodes, branches, bottom


def figure(S, cfg, width):
  """{left: pins not drawn, figure: {nodes, branches, notes}} of the netlist S."""
  S = arrays(S)
  g = read(S)
  nodes, branches, bottom = place(g, cfg, width)
  left = left_list(S)
  unused = ', '.join(sorted({f"{k.split('.')[0]} {k.split('.')[1]}" for k, w in left.items() if w == 'unused' and k.count('.') == 1}))
  gone = [w for w, there in ((cfg['words']['clock'], 'clock' in left.values()), (cfg['words']['reset'], 'reset' in left.values()),
                             (setTmplt(cfg['words']['buffers'], {'n': g['buffers']}), g['buffers']),
                             (setTmplt(cfg['words']['unused'], {'pins': unused}), unused)) if there]
  lines = [S.name] + ([setTmplt(cfg['words']['gone'], {'what': ', '.join(gone)})] if gone else [])
  if any(d['type'] == 'tip' for d in nodes.values()): lines.append(setTmplt(cfg['words']['names'], {'mark': MARK}))
  return {'view': 'block', 'left': left, 'figure': {'nodes': nodes, 'branches': branches, 'notes': [{'at': [0, bottom + cfg['row']], 'lines': lines}]}}


# ── checking the figure ───────────────────────────────────────────────────────────────────────────────────────────
def check(arch, S, nets=None):
  """Every connection read back from what the figure shows: the texts of boxes, pins and wires, and which wire ends where. Returns
  (differences, bits compared); a difference is a line of text. arch['left']: the pins left out (left_list).
  nets: a dictionary that gets {pin or output of the figure: the nets that the netlist, not the figure, connects to it}."""
  S = arrays(S)
  els, outs, _ = elements(S)
  true = {('out', o, k): b for o, bs in outs.items() for k, b in enumerate(bs)}
  true.update({(n, p, k): b for n, el in els.items() for p, (d, bs) in el['pins'].items() for k, b in enumerate(bs)})
  nodes, bad, into, shown = arch['figure']['nodes'], [], {}, {}
  for b in arch['figure']['branches']:
    if b['to'] in into: bad.append(f"{b['to']} has two wires")
    into[b['to']] = b['from']
  start = {b['from']: b['to'] for b in arch['figure']['branches']}

  def name(box, p):                                      # the text on an output pin's wire, or of the output it goes to; None: neither
    spec = nodes[box]['ports'][p]
    return spec[3] if len(spec) > 3 else nodes.get(start.get(f'{box}.{p}'), {}).get('label')
  bits = lambda t: [('1', 0)] if t == '0' else S.bits(t.strip(f'{MARK} '))
  marked = {b for d in nodes.values() for p, s in d.get('ports', {}).items() if p in d['expr'] and len(s) > 3 and s[3].endswith(MARK) for b in bits(s[3])}
  marked |= {b for d in nodes.values() if d['type'] == 'input' for b in bits(d['label'])}

  def wire(n):                                           # the text at the start of the wire that ends at n; None: no wire
    seen = set()
    while n in into and n not in seen: seen.add(n); n = into[n]
    if '.' in n:
      box, p = n.split('.', 1)
      return name(box, p) if p in nodes[box]['expr'] else None
    return nodes[n]['label'] if nodes[n]['type'] == 'input' else None

  def taken(n, own):                                     # the bits a pin takes: its own text, which must be on its wire, or the whole wire
    w = wire(n)
    if own and own.startswith(MARK):
      got = bits(own)
      if w is not None or set(got) - marked: bad.append(f'{n}: {own} has no source, or a wire too'); return None
      return got
    if w is None:
      if n not in into and own and re.match(r"0$|\d+'b", own): return bits(own)
      bad.append(f'{n}: no signal'); return None
    got = bits(own or w)
    if set(got) - set(bits(w)): bad.append(f'{n}: takes {own} from the wire {w}'); return None
    return got

  def tell(what, keys, got, own, at):                    # note bit by bit what the figure says about its point `at`
    if nets is not None: nets.setdefault(at, set()).update(true[k][0] for k in keys if k in true and true[k][0] != '1')
    got = got * len(keys) if own == '0' else got
    if len(got) != len(keys): bad.append(f'{what}: {len(got)} bits for {len(keys)}'); return
    for key, b in zip(keys, got):
      if key in shown: bad.append(f'{key} is drawn twice')
      shown[key] = b
  for n, d in nodes.items():
    if d['type'] == 'output':
      label, _, const = d['label'].partition(' = ')
      own = const or d.get('takes')
      got = taken(n, own)
      if got is not None: tell(n, [('out', *m) for m in bits(label)], got, own, n)
    if d['type'] != 'block': continue
    m = re.fullmatch(r'(.*)\[(\d+):(\d+)\]', d['name'])
    span = range(int(m[3]), int(m[2]) + 1) if m else []
    ids = [[f'{m[1]}[{k}]' for k in span], [f'{m[1]}{k}' for k in span]][f'{m[1]}[{m[3]}]' not in els] if m else [d['name']]
    cell, _, count = d['label'].partition(' ×')
    if int(count or 1) != len(ids) or any(i not in els or els[i]['cell'] != cell for i in ids):
      bad.append(f'{n}: {d["label"]} is not {d["name"]}'); continue
    for p, spec in d['ports'].items():
      q = re.fullmatch(r'([\w,]+)(?:\[(\d+)(?::(\d+))?\])?( \(all \d+\)| \(of \d+\)| \(cells? (\d+)(?::(\d+))?\))?', spec[2])
      if q[1] not in els[ids[0]]['pins']: bad.append(f'{n}: no pin {q[1]}'); continue
      size = len(els[ids[0]]['pins'][q[1]][1])
      hi, lo = (int(q[2]), int(q[3] or q[2])) if q[2] else (size * (1 if q[4] else len(ids)) - 1, 0)
      own = spec[3] if len(spec) > 3 else None          # spec[4], 'level': a constant, written beside the pin
      if p in d['expr'] and not name(n, p): bad.append(f'{n}.{p}: its wire has no name'); continue
      got = bits(name(n, p)) if p in d['expr'] else taken(f'{n}.{p}', own)
      if got is None: continue
      if q[4] and '(all' not in q[4]:                    # one bit of the pin in several cells
        cells = ids if q[5] is None else ids[int(q[6] or q[5]):int(q[5]) + 1]
        tell(f'{n}.{spec[2]}', [(i, q[1], hi) for i in cells], got, own, f'{n}.{p}'); continue
      for i in ids if q[4] else [None]:
        tell(f'{n}.{spec[2]}', [(i or ids[k // size], q[1], k % size) for k in range(lo, hi + 1)], got, own, f'{n}.{p}')
  gone = {k for k in true if k[0] != 'out' and (f'{k[0]}.{k[1]}' in arch['left'] or f'{k[0]}.{k[1]}.{k[2]}' in arch['left'])}
  why, used = left_out(S, els, outs)
  bad += [f'{k} is left out without a reason' for k in sorted(gone)
          if k[:2] not in why and not (els[k[0]]['pins'][k[1]][0] == 'out' and true[k] not in used)]
  for k in true:
    if k in gone and k in shown: bad.append(f'{k} is drawn and listed as left out')
    elif k not in gone and shown.get(k) != true[k]: bad.append(f'{k}: drawn {shown.get(k)}, netlist {true[k]}')
  bad += [f'{k} is not in the netlist' for k in shown if k not in true]
  return bad, len(shown)


def touching(fig):
  """Places where a wire's end or corner lies on the wire of another signal: a reader would join them."""
  into = {b['to']: b['from'] for b in fig.branches}

  def first(n):
    while n in into: n = into[n]
    return n
  segs = []
  for b in fig.branches:
    p = [fig.points[b['from']]['xy'], *[(x * fig.g, y * fig.g) for x, y in b.get('via', [])], fig.points[b['to']]['xy']]
    segs += [(first(b['from']), a, c) for a, c in zip(p, p[1:])]
  on = lambda p, a, c: all(min(a[k], c[k]) - 1e-6 <= p[k] <= max(a[k], c[k]) + 1e-6 for k in (0, 1))
  return sorted({(s, t, p) for s, a, c in segs for t, d, e in segs if s != t for p in (a, c) if on(p, d, e)})
