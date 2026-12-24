"""Vector-based timing and energy, half period by half period, on a flat graph (lib/tp_netlist.Flat);
docs/procedures/timing_power.md rules 2-6; plan step 5.

A period is two halves, as Struct.step (lib/arch_netlist.py) evaluates it: A after the falling CLK edge (t = 0),
B after the rising edge (t = PER/2). The clock input (`clock_input`, lib/tp_sim.yaml) is a bench input that falls at
0 and rises at PER/2, so clock buffers and inverters are gates like any other. In each half, from the settled
values of the half before ("old") to this half's ("new"), the leaves are taken in topological order:
  - a bench input that changes in this half (its time from the bench spec) costs 1/2 VDD^2 C_L (Power_Estimation.md
    7.3 D5);
  - a gate takes its changed inputs in time order; changes within tau of the first form one transition (D2), a
    transition the table lacks is split into single changes (D3, fallback). E = 1/2 VDD^2 C at the output loads;
    an output switches at the transition's first change + its delay. One transition per net per half (rule 2):
    the net changes at the time of the last transition that switched its driver's output, if its value differs;
  - a flip-flop whose clock pin falls in this half loads from its pins' values of the half before (Struct's dprev),
    Q at t_clock + clock-to-Q; an active clear / async load forces Q (at its pin's time + clock-to-Q, or the clock's).
    Energy 1/2 VDD^2 (C_STATE per Q change + C_CLKB per clock pin change, gated twins: 2 x C_CLKB per Q change) and
    1/2 VDD^2 C_L for each change of a net it drives (D5). Setup: the last change of each data pin before this half,
    against the capture edge + the flop's setup limit; hold: a change of a data pin in this half, against the
    capture edge + hold;
  - leakage: each gate's leakage_nW in its new state, each flip-flop's mean, x PER/2.
Times in ps from the start of the period (the falling CLK edge at the CLK pin); energy in fJ.
"""
from arch_netlist import MODELS, model_out
from tp_cells import CFG, MissingData

NW_PS_TO_FJ = 1e-6       # 1 nW x 1 ps = 1e-21 J = 1e-6 fJ
NEXT = {'d': lambda v, q: v['D'], 'toggle': lambda v, q: q ^ v['T'], 'load_enable': lambda v, q: v['D'] if v['L'] else q,
        # JK (DG_JKER_4X2, diglib28_vl.v: self-clock-gated JK, "Q <= Q ? ~K : J" on the falling edge; the clear R is
        # applied by _flop_q). K is usually wired to Q (the update-pulse generator of KM_COEFF_GEN5).
        'jk': lambda v, q: ((~v['K']) & 1) if q else v['J'],
        # load / toggle (DG_TDR_6X2: TDR_6X2 with its load input called LI, TLDR_6X2 with it called D)
        'load_toggle': lambda v, q: (v['LI'] if 'LI' in v else v['D']) if v['L'] else q ^ v['T']}


class ModelTableMismatch(Exception):
  """The model and the gate table disagree on whether an output switches: a bug in one of them."""


class TimedSim:
  def __init__(self, flat, per_ps):
    self.f, self.per, self.vdd, self.cells = flat, per_ps, CFG['vdd'], flat.cells
    self.clk = CFG['clock_input']
    self.gates = {lf.name: flat.cells.gate(lf.sym) for lf in flat.order if lf.model != 'flop'}
    self.flops = {lf.name: flat.cells.flop(lf.sym) for lf in flat.order if lf.model == 'flop'}
    self.cl = {lf.name: {o: flat.out_load(n) for o, n in lf.outs.items()} for lf in flat.order}
    self.old = None            # settled values of the last half
    self.q = {}                # flip-flop states
    self.last = {}             # net -> time of its last change, ps, on the run's time axis
    self.t0 = 0.0              # start of the current period on that axis
    self.period = -1
    self.pend = {}             # gate -> its last valid input state while its one-hot inputs are not (output held)

  # ---- values ----
  def _inputs(self, v, inp, half):
    for n in self.f.inputs:
      name, k = n[:-1].split('[')
      v[n] = (0 if half == 0 else 1) if name == self.clk else (inp.get(name, 0) >> int(k)) & 1

  def _gate_out(self, lf, v):
    if lf.model == 'table':
      g = self.gates[lf.name]
      return {lf.outs[o]: x for o, x in g.truth[tuple(v[lf.ins[p]] for p in g.inputs)].items()}
    p = {k: sum(v[n] << j for j, n in enumerate(ns)) for k, (wd, d, ns) in lf.bus.items() if d == 'in'}
    w = {k: wd for k, (wd, d, ns) in lf.bus.items()}
    out = model_out(lf.cell, p, w) if lf.model == 'lut' else MODELS[lf.model](p, w)
    return {n: (out[k] >> j) & 1 for k, (wd, d, ns) in lf.bus.items() if d == 'out' for j, n in enumerate(ns)}

  def _flop_q(self, lf, v, prev, loaded, t=None):
    """New state of flip-flop lf: loaded on its clock's fall (from prev, the half before), unless a clear or async
    load is active at that edge (its value before it changes, if it changes after the clock arrives); then forced
    by an active clear or async load (from v, this half)."""
    sp = CFG['flops'][lf.sym]
    q = self.q[lf.name]
    ck = lf.ins.get(sp['clock'])
    if ck is not None and prev is not None and prev[ck] == 1 and v[ck] == 0:
      tck = (t or {}).get(ck, 0.0)
      at_edge = lambda n: prev[n] if t is not None and n in t and t[n] > tck else v[n]
      q = NEXT[sp['next']]({p: prev[n] for p, n in lf.ins.items()}, q)
      if sp.get('clear') and at_edge(lf.ins[sp['clear']]):
        q = 0
      if sp.get('aload') and at_edge(lf.ins[sp['aload'][0]]):
        q = at_edge(lf.ins[sp['aload'][1]])
      loaded.add(lf.name)
    if sp.get('clear') and v[lf.ins[sp['clear']]]:
      q = 0
    if sp.get('aload') and v[lf.ins[sp['aload'][0]]]:
      q = v[lf.ins[sp['aload'][1]]]
    return q

  def _flop_out(self, lf, q):
    return {n: (q if o == 'QP' else 1 - q) for o, n in lf.outs.items()}

  def power_up(self, inp):
    """Start state (Struct's power-up: init pins, else 0) and the settled values of half B of period 0."""
    v = {}
    for half in (0, 1):
      v = dict(self.f.const)
      self._inputs(v, inp, half)
      for lf in self.f.order:
        if lf.model == 'flop':
          if lf.name not in self.q:
            ini = CFG['flops'][lf.sym]['init']
            self.q[lf.name] = v[lf.ins[ini]] if isinstance(ini, str) else ini
          self.q[lf.name] = self._flop_q(lf, v, self.old, set())
          v.update(self._flop_out(lf, self.q[lf.name]))
        else:
          g = self.gates[lf.name]
          if g.one_hot and sum(v[lf.ins[p]] for p in g.one_hot) != 1:
            raise MissingData(f'{lf}: selects not one-hot at power-up; no start value for its output')
          v.update(self._gate_out(lf, v))
      self.old = v
    self.period = 0
    return v

  # ---- one timed half ----
  def half(self, inp, t_in, h, acc):
    """Half h (0 = A, 1 = B) of the current period: values, times (period ps), energies and register checks into
    acc. Returns (new values, {net: time})."""
    f, old, hv2 = self.f, self.old, 0.5 * self.vdd ** 2
    t_start = 0.0 if h == 0 else self.per / 2
    v = dict(f.const)
    self._inputs(v, inp, h)
    t = {}
    for n in f.inputs:
      if old[n] != v[n]:
        name = n[:n.index('[')]
        t[n] = t_start if name == self.clk else t_in[name]
        acc['e']['inputs'] += hv2 * f.load.get(n, 0.0)
        _leaf(acc, INPUTS_NODE, SW, hv2 * f.load.get(n, 0.0))
    for lf in f.order:
      if lf.model == 'flop':
        self._flop_half(lf, v, t, h, acc)
        continue
      g, cl = self.gates[lf.name], self.cl[lf.name]
      base = self.pend.get(lf.name)
      if g.one_hot and sum(v[lf.ins[p]] for p in g.one_hot) != 1:
        # no select (or two) on: the output floats and keeps its value (pass-gate multiplexer); the input changes wait
        if base is None:
          self.pend[lf.name] = {p: old[lf.ins[p]] for p in g.inputs}
        for n in lf.outs.values():
          v[n] = old[n]
        el = g.leak_nW(tuple(self.pend[lf.name][p] for p in g.inputs)) * self.per / 2 * NW_PS_TO_FJ
        acc['e']['leakage'] += el
        _leaf(acc, lf.name, LK, el)
        acc['n']['onehot_held'] = acc['n'].get('onehot_held', 0) + 1
        continue
      new = self._gate_out(lf, v)
      v.update(new)
      el = g.leak_nW(tuple(v[lf.ins[p]] for p in g.inputs)) * self.per / 2 * NW_PS_TO_FJ
      acc['e']['leakage'] += el
      _leaf(acc, lf.name, LK, el)
      if base is not None:                          # released: changes from the last valid state; those made in an
        del self.pend[lf.name]                      # earlier half count from the start of this one
        cur = dict(base)
        ch = sorted((t.get(lf.ins[p], t_start), p) for p in g.inputs if v[lf.ins[p]] != base[p])
      else:
        cur = {p: old[lf.ins[p]] for p in g.inputs}
        ch = sorted((t[lf.ins[p]], p) for p in g.inputs if lf.ins[p] in t)
      if not ch:
        continue
      out_t, e, i = {}, 0.0, 0
      while i < len(ch):
        grp = [ch[i]]
        while i + len(grp) < len(ch) and ch[i + len(grp)][0] <= ch[i][0] + g.tau:
          grp.append(ch[i + len(grp)])
        tgt = dict(cur)
        for _, p in grp:
          tgt[p] = v[lf.ins[p]]
        t_ref = grp[0][0]
        # one-hot inputs (KM_MX_4X1 selects): a state with none or two selects on was not simulated (its output
        # floats or fights); changes are merged until the state is valid again, timed from the change that makes it
        # valid (break-before-make: the output follows when the new path turns on)
        while g.one_hot and sum(tgt[p] for p in g.one_hot) != 1 and i + len(grp) < len(ch):
          nxt_c = ch[i + len(grp)]
          grp.append(nxt_c)
          tgt[nxt_c[1]] = v[lf.ins[nxt_c[1]]]
          t_ref = nxt_c[0]
          acc['n']['onehot_merged'] = acc['n'].get('onehot_merged', 0) + 1
        i += len(grp)
        steps = [(t_ref, tgt)]
        if len(grp) > 1:
          key = ' '.join(str(cur[p]) for p in g.inputs) + ' -> ' + ' '.join(str(tgt[p]) for p in g.inputs)
          if key in g.e['transitions']:
            acc['n']['grouped'] += 1
          else:                                     # D3 fallback: single changes, in time order
            acc['n']['fallback'] += 1
            steps, mid = [], dict(cur)
            if g.one_hot:                           # a multiplexer: data before the selects move, the selects
              oh = [c for c in grp if c[1] in g.one_hot]      # together when the new one turns on, data after
              t_oh = max(tp for tp, _ in oh) if oh else None
              order = ([c for c in grp if c[1] not in g.one_hot and (t_oh is None or c[0] < min(x[0] for x in oh))]
                       + ([(t_oh, tuple(p for _, p in oh))] if oh else [])
                       + [c for c in grp if c[1] not in g.one_hot and t_oh is not None and c[0] >= min(x[0] for x in oh)])
              for tp, ps in order:
                for p in (ps if isinstance(ps, tuple) else (ps,)):
                  mid = {**mid, p: v[lf.ins[p]]}
                steps.append((max(tp, t_oh) if t_oh is not None and not isinstance(ps, tuple) and tp >= t_oh else tp, mid))
            else:
              for tp, p in grp:
                mid = {**mid, p: v[lf.ins[p]]}
                steps.append((tp, mid))
        for ts, nxt in steps:
          tr = g.trans(tuple(cur[p] for p in g.inputs), tuple(nxt[p] for p in g.inputs))
          cur = nxt
          if tr is None:
            continue
          acc['n']['transitions'] += 1
          ei, es = g.energy_parts_fJ(tr, cl)
          e += ei + es
          _leaf(acc, lf.name, IN, ei)
          _leaf(acc, lf.name, SW, es)
          for o in tr['switching']:
            out_t[o] = ts + g.delay_ps(tr, cl, o)
      acc['e']['gates'] += e
      acc['by_cell'][lf.sym] = acc['by_cell'].get(lf.sym, 0.0) + e
      for o, n in lf.outs.items():
        if v[n] != old[n]:
          if o not in out_t:
            raise ModelTableMismatch(f'{lf}: model switches {o}, the gate table does not')
          t[n] = out_t[o]
        elif o in out_t:
          acc['n']['glitches'] += 1
    for n, tv in t.items():
      self.last[n] = self.t0 + tv
    self.old = v
    return v, t

  def _flop_half(self, lf, v, t, h, acc):
    fl, sp, hv2 = self.flops[lf.name], CFG['flops'][lf.sym], 0.5 * self.vdd ** 2
    old = self.old
    loaded = set()
    q0 = self.q[lf.name]
    q = self._flop_q(lf, v, old, loaded, t)
    self.q[lf.name] = q
    ck = lf.ins.get(sp['clock'])
    acc['e']['leakage'] += fl.leak_nW * self.per / 2 * NW_PS_TO_FJ
    _leaf(acc, lf.name, LK, fl.leak_nW * self.per / 2 * NW_PS_TO_FJ)
    if ck in t and not fl.spec['gated']:
      acc['e']['flops'] += hv2 * fl.c_clkb
      _leaf(acc, lf.name, CK, hv2 * fl.c_clkb)
    tq = None
    if lf.name in loaded:
      tc = t[ck]
      tq = tc
      cap = self.t0 + tc                            # the capture edge on the run's time axis
      for p in self.f.data_pins(lf):
        n = lf.ins[p]
        if n in self.last and self.last[n] > self.t0 + (0 if h == 0 else self.per / 2) - self.per:
          edge = 'rise' if old[n] else 'fall'
          slack = cap + fl.setup_limit(p, edge) - self.last[n]
          r = acc['setup'].get(lf.name)
          if r is None or slack < r[0]:
            acc['setup'][lf.name] = (slack, self.period, p)
        if n in t:                                  # a data pin changing in the capture half
          hs = t[n] - (tc + fl.hold)
          r = acc['hold'].get(lf.name)
          if r is None or hs < r[0]:
            acc['hold'][lf.name] = (hs, self.period, p)
    for x in ('clear', 'aload'):
      pin = sp.get(x)
      pin = pin[0] if isinstance(pin, list) else pin
      if pin and v[lf.ins[pin]] and lf.ins[pin] in t:
        tq = t[lf.ins[pin]] if tq is None else max(tq, t[lf.ins[pin]])
    out = self._flop_out(lf, q)
    v.update(out)
    if q != q0:
      if tq is None:
        raise MissingData(f'{lf}: Q changed with no clock, clear or load change in this half')
      acc['e']['flops'] += hv2 * fl.c_state + (2 * hv2 * fl.c_clkb if fl.spec['gated'] else 0.0)
      _leaf(acc, lf.name, IN, hv2 * fl.c_state)
      _leaf(acc, lf.name, CK, 2 * hv2 * fl.c_clkb if fl.spec['gated'] else 0.0)
      acc['by_cell'][lf.sym] = acc['by_cell'].get(lf.sym, 0.0) + hv2 * fl.c_state
      for o, n in lf.outs.items():
        edge = 'rise' if out[n] else 'fall'
        t[n] = tq + fl.clock_to_q(o, edge, self.f.out_load(n), self.cells)
        acc['e']['flop_nets'] += hv2 * self.f.load.get(n, 0.0)
        _leaf(acc, lf.name, SW, hv2 * self.f.load.get(n, 0.0))

  def step(self, inp, t_in, acc):
    """One period (halves A and B) of inputs inp (Struct's period), changes at t_in {input: ps}. The first call
    only powers up. Returns (values after half B, {net: time} per half) or None."""
    if self.old is None:
      self.power_up(inp)
      self._prev_inp = inp                          # period 1's half A holds this period's inputs (_held)
      return None
    self.period += 1
    self.t0 = self.period * self.per
    ta = {k: x for k, x in t_in.items() if x < self.per / 2}
    va, tA = self.half({**self._held(inp, ta), }, t_in, 0, acc)
    vb, tB = self.half(inp, t_in, 1, acc)
    return vb, (tA, tB)

  def _held(self, inp, ta):
    """Half A's inputs: those changing at or after PER/2 keep the previous period's value."""
    prev = getattr(self, '_prev_inp', inp)
    self._prev_inp = inp
    return {k: (inp[k] if k in ta or k == self.clk else prev.get(k, inp[k])) for k in inp}


IN, SW, LK, CK = range(4)    # per-leaf energy parts: internal, switching (load nets), leakage, clock (flip-flop C_CLKB)
INPUTS_NODE = '(bench inputs)'


def _leaf(acc, name, k, x):
  r = acc['leaf'].get(name)
  if r is None:
    r = acc['leaf'][name] = [0.0, 0.0, 0.0, 0.0]
  r[k] += x


def new_acc():
  return {'leaf': {}, 'e': {'inputs': 0.0, 'gates': 0.0, 'flops': 0.0, 'flop_nets': 0.0, 'leakage': 0.0}, 'by_cell': {},
          'n': {'transitions': 0, 'grouped': 0, 'fallback': 0, 'glitches': 0}, 'setup': {}, 'hold': {}}
