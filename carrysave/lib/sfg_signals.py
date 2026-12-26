"""The signals of a figure: which wires, names and pins belong together (docs/sfg_view.md section 2).

  signals(arch)   figure file (its edits applied) -> {point: signal}, {signal: {'ends': [point, ...], 'names': [text, ...]}}
  levels(arch)    block view -> how its signals continue in the cells below and in the circuit above

A point is an input, output, dot, element or block pin, as in the figure's branches; a wire has the signal of both its ends. In a block
view a signal is a net of the netlist, all its bits together, also where a name such as "NEG »" stands in place of a wire. In a math or
hardware view it is what one element gives; inputs with the same label are one signal. Constants belong to no signal.
"""
import re

from sfg_blocks import MARK


def net(text):
  """The net of a text beside a wire: WS[27:4] -> WS, 4{NEG} -> NEG; None for a constant."""
  t = text.strip(f'{MARK} ')
  m = re.fullmatch(r"(?:\d+\{)?([A-Za-z_][\w.]*)(?:\[[\d:]+\])*\}?", t)
  if not m and not re.fullmatch(r"0|\d+'b[01]+", t):
    raise ValueError(f'a text that is neither a net nor a constant: {text}')
  return m and m[1]


def signals(arch):
  nodes, branches = arch['figure']['nodes'], arch['figure']['branches']
  into = {b['to']: b['from'] for b in branches if nodes.get(b['to'], {}).get('type') in (None, 'dot', 'output', 'tip')}
  after = {}
  for b in branches: after.setdefault(b['from'], b['to'])
  points = {p for b in branches for p in (b['from'], b['to'])} | {n for n, d in nodes.items() if d['type'] in ('input', 'output')}
  points |= {f'{n}.{p}' for n, d in nodes.items() if d['type'] == 'block' for p in d['ports']}

  def root(p):
    while p in into: p = into[p]
    return p

  def shown(p):
    """The text that names the signal at p, the beginning of a wire or a pin without one; and the texts it is searched by."""
    if p not in nodes:                                   # a block's pin
      box, port = p.split('.', 1)
      spec = nodes[box]['ports'][port]
      return spec[3] if len(spec) > 3 else nodes.get(after.get(p), {}).get('label')
    d = nodes[p]
    if d['type'] == 'tip':                               # a short wire that begins with a name: the name stands at the pin it goes to
      return shown(after[p]) if p in after else None
    if d['type'] == 'output':                            # without a wire: "OUT = 0" or bits by name
      return d.get('takes') or d['label'].partition(' = ')[2] or d['label']
    return d.get('label') or name(p, d)

  def name(n, d):
    if d.get('net'):
      return f"{d['net']}[{d['width'] + d['frac'] - 1}:{d['frac']}]" if d.get('frac') else d['net']
    return f"({', '.join(map(str, d['pair']))})" if d.get('pair') else n

  block, of, info = arch.get('view') == 'block', {}, {}
  for p in sorted(points):
    r = root(p)
    text = shown(r)
    if block:
      s = net(text) if text else None
    else:
      s = text if r in nodes and nodes[r]['type'] != 'block' else r
    if s is None: continue
    of[p] = s
    i = info.setdefault(s, {'ends': [], 'names': []})
    if p not in nodes or nodes[p]['type'] not in ('dot', 'tip'): i['ends'].append(p)
    also = [text] + ([nodes[p]['label']] if p in nodes and nodes[p]['type'] == 'output' else [])
    i['names'] += [t for t in dict.fromkeys(q.strip(f'{MARK} ') for q in also if q) if t not in i['names']]
  if not block:                                          # an element's inputs belong to the wires that end there, its output to itself
    for b in branches:
      if b['to'] in nodes and nodes[b['to']]['type'] not in ('dot', 'output', 'tip'):
        s = of[b['from']]
        if b['to'] not in info[s]['ends']: info[s]['ends'].append(b['to'])
  return of, info


def levels(arch):
  """({block: [[pin of the cell, signal or None for a constant, the bits as text], ...]}, {input or output of the circuit: [signal, ...]}).
  A signal at a pin of a cell goes on, inside the cell, as the input or output with the name of the pin."""
  nodes, (of, info) = arch['figure']['nodes'], signals(arch)
  into = {b['to']: b['from'] for b in arch['figure']['branches']}
  start = {b['from']: b['to'] for b in arch['figure']['branches']}

  def text(n, port):                                     # the bits at a pin: its own text, or that of its whole wire
    spec = nodes[n]['ports'][port]
    if len(spec) > 3: return spec[3]
    p = f'{n}.{port}'
    while p in into: p = into[p]
    if p in nodes: return nodes[p]['label']
    box, port = p.split('.', 1)
    spec = nodes[box]['ports'][port]
    return spec[3] if len(spec) > 3 else nodes[start[p]]['label']

  def names(label):                                      # A of A[7:4]; of a pin that joins several, OP,ON (highest bit first), those that are meant
    m = re.match(r'([\w,]+)(?:\[(\d+)(?::(\d+))?\])?', label)
    each = m[1].split(',')[::-1]
    return each if len(each) == 1 or not m[2] else each[int(m[3] or m[2]):int(m[2]) + 1]
  pins, ports = {}, {}
  for n, d in nodes.items():
    if d['type'] == 'block':
      pins[n] = [[q, of.get(f'{n}.{p}'), text(n, p).strip(f'{MARK} ')] for p, spec in d['ports'].items() for q in names(spec[2])]
    elif d['type'] in ('input', 'output'):
      seen = ports.setdefault(net(d['label'].partition(' = ')[0]), [])
      if n in of and of[n] not in seen: seen.append(of[n])
  return pins, ports


def compare(arch, S):
  """The signals of a block view against the netlist: (differences as text, points compared)."""
  import sfg_blocks
  nets, (of, _) = {}, signals(arch)
  bad = list(sfg_blocks.check(arch, S, nets)[0])
  for p, true in nets.items():
    got = {of[p]} if p in of else set()
    if got != true: bad.append(f'{p}: signal {sorted(got)}, netlist {sorted(true)}')
  bad += [f'{p}: not in the netlist' for p in of if ('.' in p or arch['figure']['nodes'][p]['type'] == 'output') and p not in nets]
  return bad, len(nets)
