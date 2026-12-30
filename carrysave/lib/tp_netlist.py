"""One flat gate-level graph of a Struct netlist, for the timing and power simulation
(docs/procedures/timing_power.md; plan step 4).

    vy lib/tp_netlist.py NETLIST.yml [NET ...]     # summary, and the driver, sinks and load of each NET given

Struct (lib/arch_netlist.py) is only read. Every instance bit of a cell with a `file` (a sub-netlist YAML) is
replaced by its contents, recursively; what is left are leaf instance bits (`Leaf`): gates, registers and
constants. A net is one bit, named by its top-most name: 'A[3]' at the top, 'X[2]/N[0]' inside instance bit X[2].
Ports of a sub-netlist are merged with the parent nets they connect to (union-find), so a net has one name.

Per net: its driver (leaf, pin), its sinks [(leaf, pin)], and its load C_L in fF (tp_cells.net_load_fF of the
sinks' pin capacitances). A top-level output also drives `top_output_sink` (lib/tp_sim.yaml: a cell's input pin) outside.
Combinational leaves are put in topological order; a loop among them is fatal error F1.
"""
import sys
from pathlib import Path
import yaml
from arch_netlist import Struct
from tp_cells import Cells, CFG, MissingData, net_load_fF
import tp_expand

CONST_MODELS = {'tilo': 0, 'tihi': 1}


class LoopError(Exception):
  """F1: a combinational loop (docs/procedures/timing_power.md rule 3)."""


class Leaf:
  """One leaf instance bit. ins / outs: {gate-table pin name: net}; a bus pin's bit j is named 'PIN[j]'."""
  __slots__ = ('name', 'sym', 'model', 'state', 'ins', 'outs', 'bus', 'cell')

  def __init__(self, name, sym, model, state):
    self.name, self.sym, self.model, self.state = name, sym, model, state
    self.cell = None        # the netlist's cell entry, for model `lut` (its inputs and table; arch_netlist.model_out)
    self.ins, self.outs = {}, {}
    self.bus = {}           # {Struct pin key: (width, dir, [nets, bit 0 first])}, to evaluate arch_netlist.MODELS

  def __repr__(self):
    return f'{self.name} ({self.sym})'


class Flat:
  def __init__(self, yml, cells=None):
    self.cells = cells or Cells()
    self.top = Struct(yml, use_models=False)
    self.name = self.top.name
    self._up = {}                               # union-find over net names
    self._exp = {}                              # expansions by symbol path (tp_expand)
    self.leaves, self.const = [], {}            # const: {net: 0/1}
    self.inst_cell = {}                         # {instance path: cell name} of every hierarchical instance
    self._walk(self.top, '')
    self._resolve()
    self._order()

  # ---- union-find: a net's representative is its top-most (fewest '/') name ----
  def _find(self, n):
    while self._up.get(n, n) != n:
      n = self._up[n]
    return n

  def _union(self, a, b):
    ra, rb = self._find(a), self._find(b)
    if ra != rb:
      if (rb.count('/'), rb) < (ra.count('/'), ra):
        ra, rb = rb, ra
      self._up[rb] = ra

  # ---- hierarchy ----
  @staticmethod
  def _net(path, ref):
    return f'const{ref[1]}' if ref[0] == '1' else f'{path}{ref[0]}[{ref[1]}]'

  @staticmethod
  def _pin(pin, wd, k):
    """(name, bit) of bit k of a symbol pin; a pin of several nets 'CP,CN' is its separate pins, first one the highest
    bit (as arch_netlist._split)."""
    names = pin.split(',')
    return (names[len(names) - 1 - k], None) if len(names) > 1 else (pin, None if wd == 1 else k)

  @classmethod
  def _pin_key(cls, pin, wd, k):
    n, b = cls._pin(pin, wd, k)
    return n if b is None else f'{n}[{b}]'

  def _walk(self, s, path):
    for it in s.insts:
      cname = it['b']['cell']
      cell = s.y['cells'][cname]
      base = it['b']['name'].split('[')[0]
      for i in range(it['n']):
        iname = f"{path}{base}[{it['lo'] + i}]" if it['n'] > 1 or '[' in it['b']['name'] else f'{path}{base}'
        # timing: drawn (tools/port_bench.py, a ROM): `file` is a substitute with the same values; the timing and power
        # come from the gates of the cell's own schematic
        if 'file' in cell and cell.get('timing') != 'drawn':
          self.inst_cell[iname] = cname
          sub = s.sub(cname)
          for pin, chunks in it['con'].items():
            for k, ref in enumerate(chunks[i]):
              n, b = self._pin(pin, len(chunks[i]), k)
              self._union(self._net(path, ref), f'{iname}/{n}[{b or 0}]')
          self._walk(sub, f'{iname}/')
          continue
        sym = Path(cell['sym']).stem if 'sym' in cell else cname
        flop = sym in (CFG.get('flops') or {})
        if cell.get('model') == 'rec':
          continue          # a bench recorder (OUT_BUS24: writes a file, drives nothing): an instrument, not timed or charged
        if (cell.get('model') not in CONST_MODELS and sym not in self.cells.raw and not flop and 'sym' in cell):
          self.inst_cell[iname] = cname
          self._expand(it, i, iname, cell['sym'], path)     # no data of its own: a gate group, or a register bank
          continue
        lf = Leaf(iname, sym, 'flop' if flop else cell.get('model', '?'), bool(cell.get('state')))
        if lf.model == 'lut':
          lf.cell = cell        # a ported gate (tools/port_bench.py): evaluated from its truth table, as Struct does
        for pin, chunks in it['con'].items():
          wd, d = it['pins'][pin]
          lf.bus[pin] = (wd, d, [])
          for k, ref in enumerate(chunks[i]):
            (lf.outs if d == 'out' else lf.ins)[self._pin_key(pin, wd, k)] = self._net(path, ref)
            lf.bus[pin][2].append(self._net(path, ref))
        self.leaves.append(lf)

  def _expand(self, it, i, iname, sym_rel, path):
    """A combinational leaf without data: its schematic's gates (tp_expand), evaluated by their truth tables."""
    if sym_rel not in self._exp:
      self._exp[sym_rel] = tp_expand.expand(sym_rel, self.cells, set(CFG.get('flops') or {}))
    ports, gates, flips, tied_ports = self._exp[sym_rel]
    pmap = {}
    for pin, chunks in it['con'].items():
      wd = it['pins'][pin][0]
      for k, ref in enumerate(chunks[i]):
        pmap[self._pin_key(pin, wd, k)] = self._net(path, ref)
    net = lambda n: {'1': 'const1', '0': 'const0'}.get(n) or pmap.get(n) or f'{iname}/{n}'
    for gpath, sym, pins in gates:
      g = self.cells.gate(sym)
      lf = Leaf(f'{iname}/{gpath}', sym, 'table', False)
      lf.ins = {p: net(pins[p]) for p in g.inputs}
      lf.outs = {o: net(pins[o]) for o in g.outputs}
      self.leaves.append(lf)
    for port, x in tied_ports.items():              # a port driven by a tie cell: a constant leaf (CONST_MODELS)
      lf = Leaf(f'{iname}/tie_{port}', 'TI_HI' if x == '1' else 'TI_LO', 'tihi' if x == '1' else 'tilo', False)
      lf.outs = {'OUT': net(port)}
      self.leaves.append(lf)
    for fpath, sym, pins in flips:                  # a register bank's flip-flops
      fl = self.cells.flop(sym)
      lf = Leaf(f'{iname}/{fpath}', sym, 'flop', True)
      lf.ins = {p: net(n) for p, n in pins.items() if p in fl.pin_cap}
      lf.outs = {p: net(n) for p, n in pins.items() if p not in fl.pin_cap}
      self.leaves.append(lf)

  def _resolve(self):
    """Net names to representatives; drivers, sinks, constants, loads."""
    gates = []
    for lf in self.leaves:
      lf.ins = {p: self._find(n) for p, n in lf.ins.items()}
      lf.outs = {p: self._find(n) for p, n in lf.outs.items()}
      lf.bus = {k: (wd, d, [self._find(n) for n in ns]) for k, (wd, d, ns) in lf.bus.items()}
      if lf.model in CONST_MODELS:
        for n in lf.outs.values():
          self.const[n] = CONST_MODELS[lf.model]
      else:
        gates.append(lf)
    self.leaves = gates
    self.const.update({'const0': 0, 'const1': 1})
    self.driver, self.sinks, self.parallel = {}, {}, {}
    for lf in self.leaves:
      for p, n in lf.outs.items():
        if n in self.driver:                       # Struct allows identical buffers in parallel (more drive)
          self.parallel.setdefault(n, [self.driver[n]]).append((lf, p))
        else:
          self.driver[n] = (lf, p)
      for p, n in lf.ins.items():
        self.sinks.setdefault(n, []).append((lf, p))
    self.inputs = [f'{i}[{k}]' for i in self.top.inputs for k in range(self.top.width[i])]
    self.outputs = [self._find(f'{o}[{k}]') for o in self.top.outputs for k in range(self.top.width[o])]
    # an output driven only by a bench recorder (model rec, skipped above) has no driver here: not timed
    self.outputs = [n for n in self.outputs if n in self.driver or n in self.inputs or n in self.const]
    self.load = {n: self.net_load(n) for n in set(self.driver) | set(self.inputs)}
    self.mainclk = {f'{c}[0]' for c in self.top.mainclk}
    self.midclk = {f'{c}[0]' for c in self.top.midclk}

  def out_load(self, n):
    """The load one driver of net n sees: C_L / N with N identical buffers in parallel (Struct allows them)."""
    return self.load.get(n, 0.0) / len(self.parallel.get(n, [None]))

  def pin_cap(self, lf, pin):
    """Input capacitance of a leaf's pin, fF: c_w x the gate width on it (gate_table.yml widths, or a flip-flop's
    netlist)."""
    if lf.model == 'flop':
      fl = self.cells.flop(lf.sym)
      if pin not in fl.pin_cap:
        raise MissingData(f'{lf}: pin {pin} not among {lf.sym} inputs {sorted(fl.pin_cap)}')
      return fl.pin_cap[pin]
    if lf.state:
      raise MissingData(f'{lf}: register {lf.sym} not in lib/tp_sim.yaml flops')
    g = self.cells.gate(lf.sym)
    if pin not in g.pin_cap:
      raise MissingData(f'{lf}: pin {pin} not in gate_table.yml inputs {g.inputs}')
    return g.pin_cap[pin]

  def net_load(self, n):
    caps = [self.pin_cap(lf, p) for lf, p in self.sinks.get(n, [])]
    if n in self.outputs:
      caps.append(self.cells.gate(CFG['top_output_sink'][0]).pin_cap[CFG['top_output_sink'][1]])
    return net_load_fF(caps)

  # ---- topological order: gates after their inputs' drivers; a flip-flop after the drivers of its clock, clear
  # and load pins only (its data pins are sampled from the half period before) ----
  def ctl_pins(self, lf):
    """Pins a flip-flop's output depends on without a clock edge (ordering): clocks, clear, async load and its data."""
    sp = CFG['flops'][lf.sym]
    return [x for x in (sp['clock'], sp.get('clock_n'), sp.get('clear'), *(sp.get('aload') or [])) if x]

  def data_pins(self, lf):
    """Pins captured at the clock edge (setup and hold checked): all but the clocks, clear and async-load enable."""
    sp = CFG['flops'][lf.sym]
    skip = {sp['clock'], sp.get('clock_n'), sp.get('clear'), (sp.get('aload') or [None])[0]}
    return [p for p in lf.ins if p not in skip]

  def _order(self):
    comb = list(self.leaves)
    src = lambda lf: [lf.ins[p] for p in (self.ctl_pins(lf) if lf.model == 'flop' else lf.ins) if p in lf.ins]
    deps = {id(lf): {id(self.driver[n][0]) for n in src(lf) if n in self.driver} for lf in comb}
    users = {}
    for lf in comb:
      for d in deps[id(lf)]:
        users.setdefault(d, []).append(lf)
    ready = [lf for lf in comb if not deps[id(lf)]]
    left = {id(lf): len(deps[id(lf)]) for lf in comb}
    self.order = []
    while ready:
      lf = ready.pop()
      self.order.append(lf)
      for u in users.get(id(lf), []):
        left[id(u)] -= 1
        if not left[id(u)]:
          ready.append(u)
    if len(self.order) != len(comb):
      stuck = [lf for lf in comb if left[id(lf)]]
      raise LoopError(f'F1: combinational loop through {len(stuck)} gates, e.g. ' + ', '.join(map(str, stuck[:5])))

  def summary(self):
    by = {}
    for lf in self.leaves:
      by[lf.sym] = by.get(lf.sym, 0) + 1
    return {'cell': self.name, 'leaves': len(self.leaves), 'by_cell': dict(sorted(by.items())),
            'nets_driven': len(self.driver), 'inputs': len(self.inputs), 'outputs': len(self.outputs),
            'constants': sorted(n for n in self.const if not n.startswith('const')),
            'parallel_drivers': len(self.parallel), 'mainclk': sorted(self.mainclk), 'midclk': sorted(self.midclk)}

  def describe(self, n):
    d = self.driver.get(n)
    return {'net': n, 'driver': f'{d[0]}.{d[1]}' if d else ('top input' if n in self.inputs else 'constant'),
            'sinks': [f'{lf}.{p}' for lf, p in self.sinks.get(n, [])], 'top_output': n in self.outputs,
            'load_fF': round(self.load.get(n, 0.0), 4)}


if __name__ == '__main__':
  f = Flat(sys.argv[1])
  print(yaml.safe_dump(f.summary(), sort_keys=False, width=110), end='')
  for n in sys.argv[2:]:
    print(yaml.safe_dump([f.describe(n)], sort_keys=False, width=110), end='')
