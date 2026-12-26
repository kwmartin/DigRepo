"""A Struct netlist (docs/Struct.md) as a signal-flow graph, its equations, and the check of a drawn figure against the
netlist's simulation (docs/procedures/sfg_figures.md; plan struct-to-sfg-figures-editor.md).

  graph(S)            the hardware graph: one node per register, carry-save adder, carry-propagate adder and complex multiplier;
                      cells with a netlist of their own are looked into; real and imaginary halves become one complex signal
  math(g)             the same with each sum/carry pair as one value: one node per sum
  equations(g)        one line of text per sum and register
  check(fig, S)       the figure AS DRAWN, evaluated in integers, against Struct.run_cycles: number of differences

A node: {type: input | delay | csa | cpa | adder | mult, net, width}; complex: nets and pairs name both halves. An edge: {id, src, dst, sign, shift, pair}; shift s > 0 is the
gain 2^-s (arithmetic shift right), s < 0 the gain 2^-s = 2^|s|; pair: a sum/carry pair, drawn as one double line.
Whatever is not recognised stops with a message: a figure is never a guess.
"""
import random
from fractions import Fraction
from math import floor
from os.path import commonprefix

# model: (data inputs with their signs, data outputs, node type); the sum/carry pair counts as one value
MODELS = {
  'csa_a3': ({'A': 1, 'B': 1, 'C': 1}, 'csa'),
  'csa_a2s1': ({'A': 1, 'B': 1, 'C': -1}, 'csa'),
  'csa_a2s1e': ({'A': 1, 'B': 1, 'C': -1}, 'csa'),       # only with ENBL tied to 1
  'cla': ({'A': 1, 'B': 1, 'CI': 1}, 'cpa'),
  'regs': ({'IN_': 1}, 'delay'),
  'reg': ({'D': 1}, 'delay'),
  'rg': ({'D': 1}, 'delay'),
  'dx': ({'D': 1}, 'delay'),
  'dr': ({'D': 1}, 'delay'),
}
# complex multipliers, not looked into: OR + jOQ = (XR + jXQ)(c + jd) / 2**scale, c and d integers, RC and QC their tables (k*c, k = 0..15).
# signal: the pins XR and XQ. turn: a pin with a number of quarter turns, the coefficient is then (c + jd) * j**turn, c and d without a sign, and the
# result is rounded: its error is below 1 (tools/sfg_cells_check.py)
PRODUCTS = {'KM_CMPLX_MULT4': {'scale': 16, 'signal': ('XR', 'XQ')}, 'KM_CMPLX_MULT5': {'scale': 20, 'signal': ('SIGR', 'SIGQ'), 'turn': 'QD'}}
# real multipliers with a coefficient table, not looked into: S + C = coefficient * SIG / 2**scale - e, 0 <= e < 3.94 (four of the rows of each
# are cut off, by 4, 8, 12 and 16 bits, so e < 15/16 + 255/256 + 4095/4096 + 65535/65536; tools/sfg_cells_check.py proves both statements)
REAL_PRODUCTS = {n: {'signal': 'SIG', 'table': 'D', 'pair': {'S': 'SUM', 'C': 'CRY'}, 'scale': 16} for n in ('KM_CS_MULT3', 'KM_CS_MULT4')}
# the cells that make such a table, k times the number at pin `number`, k = 0..15, and the registers that hold the number. fill: periods from the
# clearing until the table is full, the number held by such a register; direct: the same, the number straight from an input; update: the pin that starts it
TABLES = {'KM_COEFF_GEN6': {'number': 'COEFF', 'table': 'C', 'clear': 'INIT', 'fill': 16, 'direct': 32},
          'KM_COEFF_GEN3': {'number': 'COEFF', 'table': 'C', 'clear': 'INIT', 'direct': 32, 'unsigned': True},
          'KM_COEFF_GEN5': {'number': 'COEF', 'table': 'D', 'clear': 'INIT', 'direct': 4, 'update': 'UPD'},
          'KM_COEFF_GEN7': {'changes': 'it adds a dither to its coefficient, which so changes while the circuit runs'}}
HOLDS = {'KM_LRG20': {'number': 'D', 'held': 'QP', 'clear': 'INIT'}}
COEFFICIENT = 'c + jd'                                  # what the figure and the equations call it
OUT = {'csa': 'SUM', 'cpa': 'S', 'delay': 'QP'}        # the output pin that names the node's net
CONTROL = {'CLK', 'INIT', 'SET_', 'D0', 'R'}           # register pins that are not part of the arithmetic
WIRING = {'buf', 'tilo', 'tihi'}                       # followed through, not drawn


class NotDrawable(ValueError):
  """The netlist holds something this program does not know how to draw."""


class Scopes:
  """The netlist S and the netlists of its cells, seen as one: a place in it is a path of instance names, () = S itself."""

  def __init__(self, S):
    self.S, self.items, self.structs = S, {}, {(): S}

  def struct(self, path):
    if path not in self.structs:
      up = self.struct(path[:-1])
      self.structs[path] = up.sub(self.item(path)['b']['cell'])
    return self.structs[path]

  def item(self, path):
    up = path[:-1]
    if up not in self.items:
      insts = self.struct(up).insts
      self.items[up] = {**{it['b']['name'].split('[')[0]: it for it in insts}, **{it['b']['name']: it for it in insts}}
    return self.items[up][path[-1]]

  def cell(self, path):
    return self.struct(path[:-1]).y['cells'][self.item(path)['b']['cell']]

  def opened(self, path):
    """Is this instance a cell with a netlist of its own that is looked into?"""
    return 'file' in self.cell(path) and self.cell(path).get('model') not in MODELS and self.item(path)['b']['cell'] not in {**PRODUCTS, **REAL_PRODUCTS, **TABLES, **HOLDS}

  def elements(self, path=()):
    """The path of every instance that is not opened, in the netlists' order."""
    for it in self.struct(path).insts:
      p = path + (it['b']['name'],)
      if self.opened(p) and it['n'] == 1:
        yield from self.elements(p)
      else:
        yield p

  def top_net(self, path, pin):
    """The net of the whole circuit that an output pin drives; None if the net stays inside a cell."""
    r, path = self.item(path)['con'][pin][0][0], path[:-1]
    while path:
      if r[0] not in self.struct(path).outputs:
        return None
      r, path = self.item(path)['con'][r[0]][0][r[1]], path[:-1]
    return r[0]

  def inner(self, path, pin):
    """The name of the net at this pin where it leaves the cells it is inside of, for a net that top_net() does not find."""
    r, path = self.item(path)['con'][pin][0][0], path[:-1]
    while path and r[0] in self.struct(path).outputs:
      r, path = self.item(path)['con'][r[0]][0][r[1]], path[:-1]
    return r[0]

  def trace(self, path, r):
    """The origin of one bit: ('1', value) or ((instance or input, pin), bit), followed back through buffers, ties and cells."""
    while r[0] != '1':
      drv = self.struct(path).driver[r]
      if drv is None:                                  # an input of this netlist
        if not path:
          return ((r[0], None), r[1])
        r, path = self.item(path)['con'][r[0]][0][r[1]], path[:-1]
        continue
      inst, idx, pin, k = drv
      it, at = self.item(path + (inst,)), path + (inst,)
      model = self.cell(at).get('model')
      if model == 'buf':
        r = it['con']['IN'][idx - it['lo']][k]
      elif model in ('tilo', 'tihi'):
        return ('1', int(model == 'tihi'))
      elif self.opened(at) and it['n'] == 1:
        r, path = (pin, k), at
      else:
        return (('.'.join(at), pin), (idx - it['lo']) * it['pins'][pin][0] + k)
    return r


def recognise(bits, src_width, where):
  """What a word of traced bits (lowest first) is: None (all zero), (source, shift right), or (('1', None), value) for a constant.
  A word filled with zeros above an input takes this input as a number without a sign: the source is then (input, 'unsigned')."""
  zero = [b == ('1', 0) for b in bits]
  if all(zero):
    return None
  if all(b[0] == '1' for b in bits):
    return ('1', None), sum(b[1] << k for k, b in enumerate(bits))
  z = zero.index(False)                                # how many zeros below the signal
  rest = bits[z:]
  above = zero[::-1].index(False)                      # and above it
  if above and rest[0][0] != '1' and rest[0][0][1] is None and rest[-above - 1][1] == src_width(rest[0][0]) - 1:
    (i, _), sh = recognise(bits[:-above], src_width, where)
    return (i, 'unsigned'), sh
  srcs = {b[0] for b in rest}
  if len(srcs) != 1 or '1' in srcs:
    raise NotDrawable(f'{where}: bits of several signals or constants in one word: {sorted(map(str, srcs))}')
  src, ks = rest[0][0], [b[1] for b in rest]
  n = 1
  while n < len(ks) and ks[n] == ks[n - 1] + 1:
    n += 1
  tail = ks[n:]                                        # what follows the rising run: must repeat the sign bit
  if ks[n - 1] >= src_width(src):
    raise NotDrawable(f'{where}: takes bit {ks[n - 1]} of {src[0]}, which has {src_width(src)} meaningful bits')
  if any(k != ks[n - 1] for k in tail) or (tail and ks[n - 1] != src_width(src) - 1):
    raise NotDrawable(f'{where}: bits {ks} of {src[0]} are neither a shift nor a sign extension')
  if z and ks[0]:
    raise NotDrawable(f'{where}: shifted both ways')
  return src, ks[0] - z


def graph(S):
  """The hardware graph of Struct S. A circuit with a complex multiplier becomes a graph of complex signals (fold)."""
  N = Scopes(S)
  nodes, edges, used, tables, numbers, coefs, start, narrow, signs_of, kind = {}, [], set(), {}, {}, {}, {}, {}, {}, {}
  found = {'.'.join(p): p for p in N.elements()}

  def width(src):
    inst, pin = src
    if pin is None:
      return S.width[inst]
    it = N.item(found[inst])
    if inst in narrow:
      return narrow[inst]
    return it['pins'][pin][0] * it['n']

  def word(path, pin):
    return [N.trace(path[:-1], r) for ch in N.item(path)['con'][pin] for r in ch]

  def add(src, dst, sign, shift, pin, port, pair=False):
    edges.append({'id': len(edges), 'src': src, 'dst': dst, 'sign': sign, 'shift': shift, 'pair': pair,      # id: the same in math()
                  'pin': pin, 'port': port})

  def coefficient(name, path, pin):
    """The input whose number the table at this pin of the multiplier `name` holds: followed back through the table's cell and its register."""
    def whole(path, pin, cells, out):
      bits = word(path, pin)
      inst = bits[0][0][0]
      if inst not in found or N.item(found[inst])['b']['cell'] not in cells \
         or bits != [((inst, cells[N.item(found[inst])['b']['cell']].get(out, 'C')), k) for k in range(len(bits))]:
        raise NotDrawable(f'{name}: its coefficient table is not made by one of the cells {list(TABLES)} from a register {list(HOLDS)} or an input')
      return found[inst], cells[N.item(found[inst])['b']['cell']]
    table, t = whole(path, pin, TABLES, 'table')
    if 'changes' in t: raise NotDrawable(f"{N.item(table)['b']['cell']}: {t['changes']}")
    if t.get('unsigned', False) != kind.get('extra', {}).get('unsigned', False): raise NotDrawable(f'{name}: signed and unsigned coefficients mixed')
    bits, clear, fill = word(table, t['number']), [word(table, t['clear'])], t['direct']
    if bits[0][0][1] is not None:                        # not an input: a register that holds it
      reg, h = whole(table, t['number'], HOLDS, 'held')
      bits, fill = word(reg, h['number']), t.get('fill', t['direct'])
      clear.append(word(reg, h['clear']))
    i = bits[0][0][0]
    if bits != [((i, None), k) for k in range(S.width[i])] or clear[0] != clear[-1] or clear[0][0][0][0] not in S.inputs:
      raise NotDrawable(f'{name}: its coefficient is not a whole input, loaded while an input clears the table')
    now = {'clear': clear[0][0][0][0]}
    if 'update' in t:
      u = word(table, t['update'])[0]
      if u[0][0] not in S.inputs: raise NotDrawable(f'{name}: the update of its coefficient table is not an input')
      now['update'] = u[0][0]
    for k, v in now.items():
      if start.setdefault(k, v) != v: raise NotDrawable(f'{name}: the coefficient tables are prepared by different inputs, {start[k]} and {v}')
    start['fill'] = max(start.get('fill', 0), fill)
    used.add(i)
    return i

  for name, path in found.items():                       # an adder whose top bits are all 0 at its inputs: only the bits below count
    if N.cell(path).get('model') == 'cla':
      ends = [max([k + 1 for k, b in enumerate(word(path, p)) if b != ('1', 0)], default=0) for p in 'AB']
      if 0 < max(ends) < N.item(path)['pins']['A'][0]: narrow[name] = max(ends)
  for name, path in found.items():
    it, cell = N.item(path), N.cell(path)
    model = cell.get('model')
    if model in WIRING:
      continue
    if it['b']['cell'] in {**TABLES, **HOLDS}:           # part of a coefficient: coefficient()
      continue
    if it['b']['cell'] in REAL_PRODUCTS:
      how = REAL_PRODUCTS[it['b']['cell']]
      signs, typ = {how['signal']: 1}, 'mult'
      ports = {v: k for k, v in how['pair'].items()}
      nodes[name] = {'type': typ, 'net': None, 'width': it['pins'][ports['SUM']][0], 'scale': how['scale'],
                     'pair': [N.top_net(path, ports[p]) for p in ('SUM', 'CRY')],
                     'takes': it['pins'][how['signal']][0]}
      coefs[name] = coefficient(name, path, how['table'])
    elif it['b']['cell'] in PRODUCTS:
      how = PRODUCTS[it['b']['cell']]
      signs, typ = dict.fromkeys(how['signal'], 1), 'mult'
      nodes[name] = {'type': typ, 'net': None, 'width': it['pins'][how['signal'][0]][0], 'scale': how['scale']}
      extra = {}
      if 'turn' in how:
        q = word(path, how['turn'])
        if q != [((q[0][0][0], None), k) for k in range(len(q))]: raise NotDrawable(f"{name}.{how['turn']}: not an input of the circuit")
        extra = {'turn': q[0][0][0], 'unsigned': True}
      if kind.setdefault('extra', extra) != extra: raise NotDrawable(f'{name}: its coefficient is not the same as that of the other multipliers')
      for pin, coef in (('RC', 'c'), ('QC', 'd')):
        bits = word(path, pin)
        t, into = bits[0][0][0], tables
        if bits[0][0][1] is not None:                    # not an input: made inside from a number
          t, into = coefficient(name, path, pin), numbers
        elif bits != [((t, None), k) for k in range(len(bits))]:
          raise NotDrawable(f'{name}.{pin}: not a whole coefficient table that is an input of the circuit')
        if into.setdefault(coef, t) != t:
          raise NotDrawable(f'{name}.{pin}: a second table of {coef}: {t}, {into[coef]}')
        used.add(t)
    elif model not in MODELS:
      raise NotDrawable(f"{S.name}: {name}: a cell of kind {model or cell.get('file')} cannot be drawn yet")
    else:
      if model == 'csa_a2s1e' and word(path, 'ENBL')[0] != ('1', 1):
        raise NotDrawable(f'{name}: it subtracts only while its pin ENBL is 1, and ENBL is not tied to 1')
      signs, typ = MODELS[model]
      data = next(iter(signs))
      nodes[name] = {'type': typ, 'net': N.top_net(path, OUT[typ]) if typ != 'csa' else None, 'width': narrow.get(name, it['pins'][data][0] * it['n'])}
      if typ == 'cpa' and not nodes[name]['net']: nodes[name]['label'] = N.inner(path, 'S')
      if typ == 'csa':
        nodes[name]['pair'] = [N.top_net(path, p) for p in ('SUM', 'CRY')]
    nodes[name] |= {'cell': it['b']['cell'], 'inst': [name]}
    terms = []
    for pin, sign in signs.items():
      got = recognise(word(path, pin)[:narrow.get(name)], width, f'{name}.{pin}')
      if got and got[0][0] == '1':                       # a constant: a small input of its own
        c = f'K_{name}'
        if typ != 'cpa' or c in nodes: raise NotDrawable(f'{name}.{pin}: a constant there cannot be drawn yet')
        nodes[c] = {'type': 'input', 'net': None, 'width': N.item(path)['pins'][pin][0], 'constant': [got[1]], 'inst': [c]}
        add(c, name, sign, 0, pin, None)
      elif got:
        (inst, port), sh = got
        if port in (None, 'unsigned') and (inst in S.inputs) and (port or sh > 0):
          if signs_of.setdefault(inst, port) != port: raise NotDrawable(f'{inst} is taken with a sign in one place and without in another')
        if port == 'unsigned': port = None
        if coefs.get(inst): port = REAL_PRODUCTS[N.item(found[inst])['b']['cell']]['pair'].get(port, port)
        if port == 'QN' and name in coefs and not sh:    # the opposite of a register, less 1: -x - 1; the check counts the 1
          port, sign = 'QP', -sign
          nodes[name]['inverted'] = True
        terms.append(((inst, port), sh, sign, pin))
    halves = {(s[0], s[1]): (sh, sg) for s, sh, sg, _ in terms if s[1] in ('SUM', 'CRY')}
    called = dict(zip(PRODUCTS[it['b']['cell']]['signal'], ('XR', 'XQ'))) if it['b']['cell'] in PRODUCTS else {}
    for (inst, port), sh, sg, pin in terms:
      pin = called.get(pin, pin)
      if port in ('SUM', 'CRY'):
        other = halves.get((inst, 'CRY' if port == 'SUM' else 'SUM'))
        if other is None and not sh:                     # its other half goes into another adder
          add(inst, name, sg, 0, pin, port)
          edges[-1]['half'] = port
          continue
        if other != (0, 1) or (sh, sg) != (0, 1):
          raise NotDrawable(f'{name}: the sum and carry of {inst} do not arrive unshifted and added')
        if port == 'SUM':
          add(inst, name, 1, 0, pin, port, True)
      elif port in (None, 'S', 'QP') or (port in ('OR', 'OQ') and typ in ('delay', 'cpa')):
        add(inst, name, sg, sh, pin, port)
      else:
        raise NotDrawable(f'{name}: uses output {port} of {inst}, which is not arithmetic data')
      if port is None:
        used.add(inst)
  for i in S.inputs:
    if i in used and i not in [*tables.values(), *numbers.values(), *coefs.values()]:
      nodes[i] = {'type': 'input', 'net': i, 'width': S.width[i], 'inst': [i], **({'unsigned': True} if signs_of.get(i) else {})}
  outs = {}
  for o in S.outputs:
    got = recognise([N.trace((), (o, k)) for k in range(S.width[o])], width, f'output {o}')
    if not got or got[1] or got[0][1] not in (None, 'S', 'QP'):
      raise NotDrawable(f'output {o} is not a whole word of an element')
    outs[o] = got[0][0]
  controls = [i for i in S.inputs if i not in used]
  g = {'name': S.name, 'nodes': nodes, 'edges': edges, 'outputs': outs, 'controls': controls, 'tables': tables}
  if (tables or numbers) and any(e.get('half') for e in edges) or bool(tables) + bool(numbers) + bool(coefs) > 1:
    raise NotDrawable('coefficients of several kinds in one circuit, or halves of a complex sum and carry on separate ways')
  if start: start |= loads(N, found, start)
  if coefs:
    return scaled(g, coefs, start)
  if not (tables or numbers):
    if any('constant' in d for d in nodes.values()): raise NotDrawable('a constant in a circuit without a multiplier cannot be drawn yet')
    return g
  rounded(g)
  g['coef'] = kind['extra']
  if numbers: g |= {'numbers': [numbers['c'], numbers['d']], 'start': start}
  return fold(g)


def rounded(g):
  """A sum between a complex product and its register, as for rounding: counted in units of the register's last bit, as in scaled()."""
  for n in [e['dst'] for e in g['edges'] if g['nodes'][e['src']]['type'] == 'mult' and g['nodes'][e['dst']]['type'] == 'cpa']:
    s = {e['shift'] for e in g['edges'] if e['src'] == n}
    if len(s) != 1 or min(s) < 0: raise NotDrawable(f'{n}: its result is taken with different shifts: {sorted(s)}')
    f = s.pop()
    g['nodes'][n]['frac'] = f; g['nodes'][n]['width'] -= f
    for e in g['edges']:
      if e['src'] == n: e['shift'] -= f
      if e['dst'] == n and 'constant' in g['nodes'][e['src']]: g['nodes'][e['src']]['constant'] = [v / (1 << f) for v in g['nodes'][e['src']]['constant']]
      elif e['dst'] == n: e['shift'] += f


def loads(N, found, start):
  """The start values: {'load': the input that loads them, 'values': {input: the register's net}}."""
  by, values = set(), {}
  for name, path in found.items():
    pins = N.item(path)['pins']
    if N.cell(path).get('model') != 'regs': continue
    get = lambda pin: [N.trace(path[:-1], r) for ch in N.item(path)['con'][pin] for r in ch]
    by.add(get('INIT')[0])
    v = get('SET_') if 'SET_' in pins else [('1', 0)]
    if v[0][0] != '1': values[v[0][0][0]] = N.top_net(path, 'QP')
  if len(by) != 1 or next(iter(by))[0][1] is not None or next(iter(by))[0][0] == start['clear']:
    raise NotDrawable('the registers do not load their start values by one input of their own')
  return {'load': next(iter(by))[0][0], 'values': values}


def scaled(g, coefs, start):
  """A sum that a product enters has bits below the last bit of the registers. Every such element gets `frac`, the number of these bits,
  and its value is counted in units of the registers' last bit; then the state enters it and a register takes it without a gain.
  coefs: {multiplier: input}. A multiplier's coefficient is the input's number / 2**scale."""
  nodes, edges = g['nodes'], g['edges']
  out = lambda n: [e for e in edges if e['src'] == n]
  frac = {}
  def low(n):
    """The bits that everything behind n leaves out."""
    if n not in frac:
      ends = [e for e in out(n) if nodes[e['dst']]['type'] in ('delay', 'mult')]        # a sum that also goes to another sum: with a gain
      s = {e['shift'] for e in ends} or {low(e['dst']) if e['pair'] or e.get('half') else e['shift'] for e in out(n)}
      if len(s) != 1 or min(s) < 0: raise NotDrawable(f'{n}: its result is taken with different shifts: {sorted(s)}')
      frac[n] = s.pop()
    return frac[n]
  todo, seen = list(coefs), set()
  while todo:
    n = todo.pop(); seen.add(n); low(n)
    for e in out(n):
      if nodes[e['dst']]['type'] not in ('csa', 'cpa'): continue
      if not (e['pair'] or e.get('half')) and e['dst'] not in frac:      # a sum behind a register's sum: it enters without a gain
        frac[e['dst']] = max(0, frac[n] - e['shift'])
      if e['dst'] not in seen: todo.append(e['dst'])
  for e in edges:                                        # what a multiplier leaves out is part of its scale
    e['shift'] += (0 if e['dst'] in coefs else frac.get(e['dst'], 0)) - frac.get(e['src'], 0)
  for n, f in frac.items():
    nodes[n]['frac'] = f; nodes[n]['width'] -= f
  short = {}
  for i in dict.fromkeys(coefs.values()):                # KCOEF -> k
    s = i.upper().replace('COEFF', '').replace('COEF', '').strip('_').lower()
    short[i] = next(x for x in (s, 'k', i) if x and x not in short.values())
  scale = {}
  for m, i in coefs.items():
    nodes[m]['scale'] += frac[m]
    if scale.setdefault(i, nodes[m]['scale']) != nodes[m]['scale']:
      raise NotDrawable(f'{i} is used with two scales, 2^{scale[i]} and 2^{nodes[m]["scale"]}')
    nodes[m]['coefficient'] = {'name': short[i], 'net': i, 'scale': scale[i]}
  return {**g, 'layers': True, 'coefficients': {i: {'name': short[i], 'scale': s} for i, s in scale.items()}, 'start': start}


def fold(g):
  """One complex graph from the real and imaginary halves: starting at the complex multipliers, which say what is real and what is
  imaginary, the two halves are followed back pin by pin and must be alike (same signs, shifts and pairs). Anything else stops."""
  into = {n: {e['pin']: e for e in g['edges'] if e['dst'] == n} for n in g['nodes']}
  typ = {n: d['type'] for n, d in g['nodes'].items()}
  twin, todo = {}, []
  for m in [n for n in typ if typ[n] == 'mult']:
    x = into[m]
    if set(x) != {'XR', 'XQ'} or x['XR']['shift'] or x['XQ']['shift']:
      raise NotDrawable(f'{m}: its inputs XR and XQ are not two whole words')
    todo.append((x['XR']['src'], x['XQ']['src']))
    took = {p: [e['dst'] for e in g['edges'] if e['src'] == m and e['port'] == p] for p in ('OR', 'OQ')}
    if len(took['OR']) != 1 or len(took['OQ']) != 1:
      raise NotDrawable(f'{m}: its product does not go to one register pair')
    todo.append((took['OR'][0], took['OQ'][0]))
  while todo:
    a, b = todo.pop()
    if a in twin and twin[a] == b:
      continue
    if a == b or a in twin or b in twin or b in twin.values() or a in twin.values() or typ[a] != typ[b]:
      raise NotDrawable(f'{a} and {b} are not the real and the imaginary half of one signal')
    twin[a] = b
    if {p: (e['sign'], e['shift'], e['pair']) for p, e in into[a].items()} != {p: (e['sign'], e['shift'], e['pair']) for p, e in into[b].items()}:
      raise NotDrawable(f'{a} and {b}: the real and the imaginary half are not alike')
    for p, e in into[a].items():
      f = into[b][p]
      if typ[e['src']] != 'mult':
        todo.append((e['src'], f['src']))
      elif (e['src'], e['port'], f['port']) != (f['src'], 'OR', 'OQ'):
        raise NotDrawable(f'{a} and {b} do not load the two halves of one product')
  alone = [n for n in typ if typ[n] != 'mult' and n not in twin and n not in twin.values()]
  if alone:
    raise NotDrawable(f'not part of the complex signals: {alone}')
  same = lambda a, b: commonprefix([a, b]) or f'{a}/{b}'                      # XI0R, XI0Q -> XI0
  called, nodes = {}, {}
  for n, d in g['nodes'].items():
    if n in twin.values():
      continue
    if typ[n] == 'mult':
      called[n] = n.replace('.', '_')
      nodes[called[n]] = {**d}
      continue
    o = g['nodes'][twin[n]]
    called[n] = same(n, twin[n]).replace('.', '_')
    new = {**d, 'inst': [n, twin[n]]}
    if 'constant' in d:
      new |= {'constant': d['constant'] + o['constant']}
      new['label'] = ' + j'.join('½' if v == 0.5 else f'{v:g}' for v in new['constant'])
    elif d.get('label') and o.get('label'): new['label'] = same(d['label'], o['label'])
    if d.get('unsigned') != o.get('unsigned'): raise NotDrawable(f'{n} and {twin[n]}: one has a sign, the other has not')
    if d['net'] and o['net']:
      new |= {'net': same(d['net'], o['net']), 'nets': [d['net'], o['net']]}
    if d['type'] == 'csa': del new['pair']
    if d['type'] == 'csa' and all(d['pair'] + o['pair']):
      new |= {'pair': [same(*p) for p in zip(d['pair'], o['pair'])], 'pairs': [d['pair'], o['pair']]}
    nodes[called[n]] = new
  names = [d['label'] for d in nodes.values() if d.get('label') and 'constant' not in d]
  for d in nodes.values():                                # the same name in two cells says nothing
    if d.get('label') and names.count(d['label']) > 1 or d.get('label') and d['label'] in [q['net'] for q in nodes.values()]: del d['label']
  if len(set(called.values())) != len(called):
    raise NotDrawable(f'two elements get the same name: {sorted(called.values())}')
  edges = []
  for e in g['edges']:
    if e['dst'] not in called or e['pin'] == 'XQ':
      continue
    e = {**e, 'src': called[e['src']], 'dst': called[e['dst']]}
    if nodes[e['src']]['type'] == 'mult':              # the bits the register takes are part of the product's scale
      nodes[e['src']]['scale'] += e['shift']; e['shift'] = 0
      if g['coef'].setdefault('scale', nodes[e['src']]['scale']) != nodes[e['src']]['scale']:
        raise NotDrawable(f"{e['src']}: its product is divided by 2^{nodes[e['src']]['scale']}, another one by 2^{g['coef']['scale']}")
    edges.append(e)
  outs, nets = {}, {}
  by = {}
  for o, n in g['outputs'].items():
    by.setdefault(n, []).append(o)
  for a, b in twin.items():
    for x, y in zip(by.get(a, []), by.get(b, []), strict=True):
      outs[same(x, y)] = called[a]; nets[same(x, y)] = [x, y]
  outs = {x: outs[x] for x in sorted(outs, key=lambda x: list(g['outputs']).index(nets[x][0]))}
  odd = not any(d['type'] == 'input' and 'constant' not in d for d in nodes.values())
  return {**g, 'nodes': nodes, 'edges': edges, 'outputs': outs, 'out_nets': nets, 'complex': True, **({'layers': True} if odd else {})}


def math(g):
  """One node per sum: a carry-propagate adder that only resolves a pair is merged into the adder that made the pair."""
  g = whole_pairs(g)
  inc = lambda n: [e for e in g['edges'] if e['dst'] == n]
  alias = {}
  nodes = {n: dict(d) for n, d in g['nodes'].items()}
  for n, d in g['nodes'].items():
    if d['type'] == 'cpa' and len(inc(n)) == 1 and inc(n)[0]['pair']:
      alias[n] = inc(n)[0]['src']
      nodes[alias[n]] |= {k: d[k] for k in ('net', 'nets', 'frac', 'label') if k in d}
      del nodes[n]
  for d in nodes.values():
    if d['type'] in ('csa', 'cpa'):
      d['type'] = 'adder'
    d.pop('pair', None); d.pop('pairs', None)
  edges = [{**e, 'src': alias.get(e['src'], e['src']), 'pair': False} for e in g['edges'] if e['dst'] not in alias]
  for m in [n for n, d in nodes.items() if d.get('coefficient')]:      # (-x)*k into a sum: -(x*k)
    ins, outs = [e for e in edges if e['dst'] == m], [e for e in edges if e['src'] == m]
    if ins[0]['sign'] < 0 and all(nodes[e['dst']]['type'] == 'adder' for e in outs):
      for e in ins + outs: e['sign'] = -e['sign']
  return {**g, 'nodes': nodes, 'edges': edges, 'outputs': {o: alias.get(s, s) for o, s in g['outputs'].items()}}


def whole_pairs(g):
  """Two adders that take the sum and the carry of one pair one after the other become one sum, together with the adder before them if that
  one goes nowhere else and three terms are left."""
  nodes, edges = dict(g['nodes']), [dict(e) for e in g['edges']]
  first = lambda: next((e for e in edges if e.get('half') == 'SUM'), None)

  def join(p, q):
    """Puts the adder p into q. True if p's pair goes to q only."""
    if [(e['dst'], e['pair']) for e in edges if e['src'] == p] != [(q, True)]: return False
    edges[:] = [{**e, 'dst': q} if e['dst'] == p else e for e in edges if e['src'] != p]
    del nodes[p]
    return True
  while s := first():
    c = next(e for e in edges if e.get('half') == 'CRY' and e['src'] == s['src'] and e['sign'] == s['sign']
             and any(f['pair'] and {f['src'], f['dst']} == {e['dst'], s['dst']} for f in edges))
    p, q = (s['dst'], c['dst']) if any(f['src'] == s['dst'] and f['dst'] == c['dst'] for f in edges) else (c['dst'], s['dst'])
    if not join(p, q): raise NotDrawable(f"{p}, {q}: the sum and the carry of {s['src']} are not added one after the other")
    edges.remove(next(e for e in edges if e['id'] == c['id']))
    s = next(e for e in edges if e['id'] == s['id'])
    del s['half']; s['pair'] = True
    for e in [e for e in edges if e['dst'] == q and e['pair'] and nodes[e['src']]['type'] == 'csa']:
      if not any(f.get('half') for f in edges if f['dst'] == e['src']) and sum(f['dst'] in (q, e['src']) for f in edges) <= 4: join(e['src'], q)
  return {**g, 'nodes': nodes, 'edges': edges}


def term(name, shift):
  return name if not shift else f'{name}/{1 << shift}' if shift > 0 else f'{1 << -shift}*{name}'


def equations(g):
  """['XI0 = X0 + IN/8 - X2/8', ..., "X0' = XI0", ...]; X' is the value after the clock edge."""
  def label(n):
    if g['nodes'][n].get('coefficient'):
      e = next(e for e in g['edges'] if e['dst'] == n)
      return ('-' if e['sign'] < 0 else '') + g['nodes'][n]['coefficient']['name'] + '*' + label(e['src'])
    if g['nodes'][n]['type'] == 'mult':
      return f"({COEFFICIENT})*" + label(next(e['src'] for e in g['edges'] if e['dst'] == n))
    return g['nodes'][n]['net'] or g['nodes'][n].get('label') or n
  lines = []
  for typ in (('csa', 'cpa', 'adder'), ('delay',)):
    for n, d in g['nodes'].items():
      if d['type'] in typ:
        ts = sorted((e for e in g['edges'] if e['dst'] == n), key=lambda e: (e['sign'] < 0, e['shift']))
        text = ''.join((' - ' if e['sign'] < 0 else ' + ') + term(label(e['src']), e['shift']) for e in ts)
        lines.append(f"{label(n)}{chr(39) if d['type'] == 'delay' else ''} = {text[3:] if text.startswith(' + ') else text.strip()}")
  return lines


# ── the check: the figure as drawn, against the netlist's simulation ───────────────────────────────────────────────
RUN = 250                                               # periods of one run: arch['start'], see check


def active(arch, periods):
  """Whether the figure is compared in each period: not while coefficient tables fill and start values are loaded."""
  st = arch.get('start')
  return [not st or t % RUN > st['fill'] + 1 for t in range(periods)]


def check(arch, S, periods=2000, seed=1, show=True):
  """Evaluates `arch`'s figure (nodes, branches, signs, gains: nothing from graph() above), for random inputs, and compares every
  node that names a net with that net, in every period. Returns (differences, nodes compared, largest error of a product).

  Everything but a product is evaluated in integers and must be equal. A product is evaluated exactly (fractions) and the register
  that takes it may differ from it, rounded down, by 1: the multipliers truncate. Such a register then goes on with the netlist's
  value, so that this 1 is not counted again in later periods. A complex signal is two values, real and imaginary.
  With arch['start'] (coefficients that must first fill their tables, registers with start values) the periods are divided into runs, each
  with new random coefficients and start values; the comparison starts when the registers have been loaded, from the netlist's values."""
  f = arch['figure']
  nodes, inc = f['nodes'], {}
  for b in f['branches']:
    inc.setdefault(b['to'], []).append(b)
  nodes = {n: d for n, d in nodes.items() if d['type'] == 'input' or n in inc}     # a lone dot only marks a junction
  for n, d in nodes.items():
    want = 2 if d['type'] == 'mult' else 1
    if d['type'] not in ('adder', 'csa', 'cpa', 'input') and len(inc[n]) != want:
      raise NotDrawable(f'figure: {n} ({d["type"]}) has {len(inc[n])} incoming wires, not {want}')
  nets = {n: d.get('nets') or [d['net']] for n, d in nodes.items() if d.get('nets') or d.get('net')}
  pairs = {n: d.get('pairs') or [d['pair']] for n, d in nodes.items() if d.get('pair')}
  tables = {n: d['tables'] for n, d in nodes.items() if d.get('tables')}           # coefficient inputs: a table k*c, k = 0..15
  halves = range(max(len(v) for v in [*nets.values(), *pairs.values(), *tables.values()]))
  coefs = {n: {**d['coefficient'], 'nets': d['coefficient'].get('nets') or [d['coefficient']['net']]} for n, d in nodes.items() if d['type'] == 'input' and d.get('coefficient')}
  turns = {n: d.get('turn') or (d.get('coefficient') or {}).get('turn') for n, d in nodes.items()}      # quarter turns of a complex coefficient
  plain = {i for n, d in nodes.items() for i in [*(d.get('tables') or []), *(coefs[n]['nets'] if n in coefs else [])] if d.get('unsigned') or (d.get('coefficient') or {}).get('unsigned')}
  over = lambda i, bits: (0, (1 << bits) - 1) if i in plain else (-(1 << bits - 1), (1 << bits - 1) - 1)       # the numbers it can be
  given = {n: [Fraction(x) for x in d['constant']] for n, d in nodes.items() if d.get('constant')}
  low = {n: d.get('frac', 0) for n, d in nodes.items()}   # bits of the net below the last bit of the figure's value
  wrong = [n for v in (nets, pairs, tables, given, {n: c['nets'] for n, c in coefs.items()}) for n, x in v.items() if len(x) != len(halves)]
  if wrong:
    raise NotDrawable(f'figure: complex and real signals mixed: {wrong}')
  default = max(S.width[v[0]] for v in nets.values())
  width = {n: d.get('width') or (S.width[nets[n][0]] if n in nets else default) for n, d in nodes.items()}
  signed = lambda v, w: (v & ((1 << w) - 1)) - ((v >> (w - 1) & 1) << w)
  shift = {k: c['shift'] for k, c in arch.get('coeffs', {}).items()}
  order, done = [], {n for n, d in nodes.items() if d['type'] in ('input', 'delay')}
  rest = [n for n in nodes if n not in done]
  while rest:                                           # evaluation order; a loop without a delay cannot be ordered
    ready = [n for n in rest if all(b['from'] in done for b in inc[n])]
    if not ready:
      raise NotDrawable(f'figure: a loop without a delay through {rest}')
    order += ready; done |= set(ready)
    rest = [n for n in rest if n not in done]
  inside = set()                                        # of these, the ones that name a net: from there on the netlist's value
  exact = set()                                         # elements that carry an unrounded product
  for n in order:
    if nodes[n]['type'] == 'mult' or any(b['from'] in exact and b['from'] not in inside for b in inc[n]):
      exact.add(n)
      if n in nets or n in pairs: inside.add(n)
  rounds = {n for n, d in nodes.items() if d['type'] == 'delay' and inc[n][0]['from'] in exact - inside}
  if any(n not in nets for n in rounds):
    raise NotDrawable(f'figure: a register that takes a product names no net: {rounds - set(nets)}')

  def start_of(b):
    a = b['from']
    while nodes[a]['type'] == 'dot': a = inc[a][0]['from']
    return a

  def arrives(b, v, h):
    """What the wire b brings: its source's value with the gain and the sign drawn on it."""
    a, s = start_of(b), shift[b['gain']] if b.get('gain') else 0
    x = v[b['from']][h] if not b.get('half') else half(a, b['half'], h)
    if b.get('half'):                                     # the signs on the way from the element
      up = b
      while nodes[up['from']]['type'] == 'dot':
        up = inc[up['from']][0]
        if up.get('sign') == '-': x = -x
    if s: x = x / Fraction(2) ** s
    if not (a in coefs or a in tables or a in given or a in exact - inside):     # what the adder has no bits for is dropped, as in the circuit
      q = 1 if nodes[b['to']]['type'] == 'mult' else 1 << 60 if nodes[b['to']]['type'] == 'dot' else 1 << low[b['to']]
      x = Fraction(floor(x * q), q)
    return -x if b.get('sign') == '-' else x

  def total(n, v):
    if nodes[n]['type'] == 'mult':
      x, y = ([arrives(b, v, h) for h in halves] for b in inc[n])
      if nodes[n].get('takes'):                           # a real multiplier: the bits it takes, and an inverted input -x - 1 drawn as -x
        i = 0 if start_of(inc[n][0]) not in coefs else 1
        one = 0 if not nodes[n].get('inverted') else -1 if inc[n][i].get('sign') == '-' else 1
        w = nodes[n]['takes']
        q = [signed(int(u) + one, w) if one <= 0 else -signed(-int(u) - one, w) for u in (x, y)[i]]
        x, y = (q, y) if not i else (x, q)
      return [x[0] * y[0] - x[1] * y[1], x[0] * y[1] + x[1] * y[0]] if len(halves) == 2 else [x[0] * y[0]]
    out = []
    for h in halves:
      t = 0
      for b in inc[n]:
        t += arrives(b, v, h)
      out.append(t if n in exact else t if nodes[n]['type'] == 'dot' else fit(t, n))
    return out

  def fit(x, n):
    """x with the bits that element n has."""
    return Fraction(signed(floor(x * (1 << low[n])), width[n] + low[n]), 1 << low[n])

  def half(n, which, h):
    """The sum or the carry of a pair alone, from the netlist: the pair as a whole is compared where it is made."""
    if n not in pairs: raise NotDrawable(f'figure: a wire {which} from {n}, which has no sum and carry')
    return Fraction(signed(res[now_at][pairs[n][h][which == 'CRY']], width[n] + low[n]), 1 << low[n])

  data = [x for n, d in nodes.items() if d['type'] == 'input' and n in nets for x in nets[n]]
  words = [t for v in tables.values() for t in v]
  rng = random.Random(seed)
  seq = [{i: 0 if i in data or i in words or t else int(i != 'CLK') for i in S.inputs} for t in range(periods)]   # period 0: controls 1
  number = [{} for _ in range(periods)]                 # each table's coefficient, an integer; its value is number / 2^19
  for t in range(1, periods):
    big = rng.random() < 0.5                            # half the words over the full range, half small
    seq[t].update({i: rng.getrandbits(S.width[i] if big else 6) for i in data})
    for i in dict.fromkeys(words):
      entries, bits = S.dims[i]
      number[t][i] = c = rng.randint(0, (1 << 20) - 1) if i in plain else rng.randint(1 - (1 << 19), (1 << 19) - 1)
      seq[t][i] = sum((k * c & (1 << bits) - 1) << bits * k for k in range(entries))
    if words: seq[t].update({q: rng.randrange(4) for q in dict.fromkeys(turns.values()) if q})
  st, on = arch.get('start'), active(arch, periods)
  if st:
    # the first two runs: the largest and the smallest coefficient
    for t in range(periods):
      r, k = divmod(t, RUN)
      if not k: 
        now = {i: rng.randint(*over(i, S.width[i])) if r >= 2 else over(i, S.width[i])[1 - r] for c in coefs.values() for i in c['nets']}
        turn = {q: rng.randrange(4) for q in dict.fromkeys(turns.values()) if q}
      seq[t].update({i: 0 for i in S.inputs if i not in data}); number[t] = now
      seq[t].update({i: v & (1 << S.width[i]) - 1 for i, v in now.items()})
      seq[t].update({**turn, **{i: rng.getrandbits(S.width[i]) for i in st['values']}})
      seq[t][st['clear']], seq[t][st['load']] = int(not k), int(k == st['fill'] + 1)
      if 'update' in st: seq[t][st['update']] = int(k == 1)
  save = sorted({x for v in nets.values() for x in v} | {x for v in pairs.values() for p in v for x in p})
  res = S.run_cycles(seq, save=save)
  state = {n: [0 for _ in halves] for n, d in nodes.items() if d['type'] == 'delay'}
  bad, first, worst = 0, {}, 0

  def netlist(n, t):
    """The netlist's value of element n in period t, in the figure's units; None if it names no net."""
    raw = [res[t][x] for x in nets[n]] if n in nets else [res[t][a] + res[t][b] for a, b in pairs[n]] if n in pairs else None
    return raw and [w if nodes[n].get('unsigned') else Fraction(signed(w, width[n] + low[n]), 1 << low[n]) for w in raw]

  def turned(x, n, t):
    """The complex coefficient x after its quarter turns."""
    for _ in range(seq[t][turns[n]] if turns[n] else 0): x = [-x[1], x[0]]
    return x

  def differ(n, t, got, want):
    nonlocal bad
    bad += 1
    first.setdefault(n, (t, got, want))
  for t in range(periods):
    if not on[t]: continue
    now_at = t
    if st and not on[t - 1]:
      state = {n: [signed(res[t][x], width[n]) for x in nets[n]] for n in state}
    v = dict(state)
    for n, d in nodes.items():
      if n in coefs:
        v[n] = turned([Fraction(number[t][i], 1 << coefs[n]['scale']) for i in coefs[n]['nets']], n, t)
      elif n in given:
        v[n] = given[n]
      elif n in tables:
        v[n] = turned([Fraction(number[t].get(i, 0), 1 << d.get('scale', 19)) for i in tables[n]], n, t)
      elif d['type'] == 'input':
        v[n] = [seq[t][i] if d.get('unsigned') else signed(seq[t][i], width[n]) for i in nets[n]]
    for n in order:
      v[n] = total(n, v)
      if n in inside:                                   # compared here; the elements behind it take the netlist's value
        real = netlist(n, t)
        off = [signed(floor(a) - floor(b), width[n]) for a, b in zip(real, v[n])]
        worst = max(worst, *map(abs, off))
        if max(map(abs, off)) > 1:
          differ(n, t, v[n], real)
        v[n] = real
    for n in nodes:
      if n in tables or n in coefs or n in given or n in inside: continue
      want = netlist(n, t)
      if want is not None and want != v[n]:
        differ(n, t, v[n], want)
    new = {n: total(n, v) if t else [0 for _ in halves] for n in state}   # period 0 clears the registers
    for n in rounds:
      if t and t + 1 < periods and on[t + 1]:
        real = [signed(res[t + 1][x], width[n]) for x in nets[n]]
        off = [signed(floor(a) - floor(b), width[n]) for a, b in zip(real, new[n])]
        worst = max(worst, *map(abs, off))
        if max(map(abs, off)) > 1:
          differ(n, t + 1, new[n], real)
        new[n] = real
    state = new
  compared = [n for n in nodes if n in nets or n in pairs]
  if show:
    for n, (t, got, want) in first.items():
      print(f'  DIFFERENT: {n} in period {t}: figure {got}, netlist {want}')
    print(f'check: {bad} differences ({len(compared)} elements x {sum(on)} periods, random inputs)'
          + (f'; largest error of a product {worst} (allowed: 1)' if rounds or inside else ''))
  return bad, compared, worst
