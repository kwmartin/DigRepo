"""Energy per addition: event-driven timing simulation of a flattened CLA (docs/designs/adders.md,
step 9).

Each gate input change (all changes of one gate at one instant together) is one
gate_table transition "before -> after" (input states in gate_table's order). Its dynamic
energy is 0.5 * c_fF * VDD^2, with c_fF (leakage already removed by gate_line.py)
interpolated at the gate's output load (the mean of its outputs' loads for FADDR_3X2).
Leakage is not in it: add step 8's leakage of each settled state times the time spent.

Outputs change after the transition's own delay (dly_out_ps of that output, at its load,
times the step 6 calibration factor), with inertial delay: a pending output change is
dropped when the inputs return before it happens, so short glitches are filtered as a
gate filters them. A transition missing from gate_table (4 inputs changing at once, for
KM_NA_BCD) gets the gate's largest energy and the slowest single-input delay; these are
counted.
"""
import heapq
from collections import Counter, defaultdict

from cell_models import interp


class EventSim:
  def __init__(self, flat, gt, tts, gates, ext, vdd, scale=None):
    """flat: cla_model.flatten(); gt: gate_table 'gates'; tts: {cell: (ins, outs, truth
    table)} from the devices; gates: cell_models.Gate objects; ext: load on top outputs."""
    self.vdd, self.scale = vdd, scale or {}
    self.gates = []
    load = defaultdict(float)
    for _, cell, pins in flat['gates']:
      for p in gates[cell].ins:
        load[pins[p]] += gates[cell].widths[p]
    for q in flat['ports']:
      if flat['dirs'][q] == 'out':
        load[q] += ext
    self.load = load
    self.fanout = defaultdict(list)
    for k, (path, cell, pins) in enumerate(flat['gates']):
      ins, outs, tt = tts[cell]
      e = gt[cell]
      trans = {}
      for key, t in (e.get('transitions') or {}).items():
        trans[key] = t
      g = {'path': path, 'cell': cell, 'ins': ins, 'outs': outs, 'tt': tt, 'pins': pins,
           'gorder': e['inputs'], 'trans': trans, 'loads': [float(x) for x in e['load_widths']],
           'gate': gates[cell], 'oload': sum(load[pins[o]] for o in outs) / len(outs)}
      cs = [t['c_fF'] for t in trans.values() if t.get('c_fF')]
      g['e_worst'] = max(0.5 * interp(g['loads'], c, g['oload']) for c in cs) * vdd ** 2 if cs else 0.0
      self.gates.append(g)
      for p in ins:
        self.fanout[pins[p]].append(k)
    self.misses = Counter()

  def _key(self, g, old, new):
    f = lambda st: ' '.join(str(st[p]) for p in g['gorder'])
    return f(old) + ' -> ' + f(new)

  def _delay(self, g, t, o, edge, changed, old):
    """Delay of output o: the transition's own, else the slowest single-input arc."""
    sc = self.scale.get((g['cell'], edge), 1.0)
    d = (t.get('dly_out_ps') or {}).get(o) if t else None
    if d:
      return interp(g['loads'], d, self.load[g['pins'][o]]) * sc
    cand = [g['gate'].delay(p, 'r' if not old[p] else 'f', o, edge, self.load[g['pins'][o]]) for p in changed]
    cand = [c for c in cand if c is not None]
    return (max(cand) if cand else 0.0) * sc

  def run(self, val, changes, t0):
    """Apply input changes {net: value} at time t0 to the settled values `val` (changed in
    place); run to quiescence. Returns (dynamic energy fJ, {cell: fJ}, toggles, t_last)."""
    q, seq, pend = [], [0], {}             # pend[net] = (token, value)

    def schedule(t, net, v):
      seq[0] += 1
      pend[net] = (seq[0], v)
      heapq.heappush(q, (t, seq[0], net, v))
    for net, v in changes.items():
      if val[net] != v:
        schedule(t0, net, v)
    energy, bycell, toggles, t_last = 0.0, Counter(), 0, t0
    while q:
      t = q[0][0]
      old = {}
      while q and q[0][0] - t < 1e-9:
        _, tok, net, v = heapq.heappop(q)
        if pend.get(net, (None,))[0] != tok:
          continue                           # superseded (inertial delay)
        del pend[net]
        if val[net] != v:
          old.setdefault(net, val[net])
          val[net] = v
      changed_nets = [n for n in old if old[n] != val[n]]
      if not changed_nets:
        continue
      toggles += len(changed_nets)
      t_last = t
      hit = sorted({k for n in changed_nets for k in self.fanout[n]})
      for k in hit:
        g = self.gates[k]
        pins = g['pins']
        o_st = {p: old.get(pins[p], val[pins[p]]) for p in g['ins']}
        n_st = {p: val[pins[p]] for p in g['ins']}
        chg = [p for p in g['ins'] if o_st[p] != n_st[p]]
        if not chg:
          continue
        tr = g['trans'].get(self._key(g, o_st, n_st))
        if tr and tr.get('c_fF'):
          e = 0.5 * interp(g['loads'], tr['c_fF'], g['oload']) * self.vdd ** 2
        else:
          e = g['e_worst']
          self.misses[g['cell']] += 1
        energy += e
        bycell[g['cell']] += e
        newo = g['tt'][tuple(n_st[p] for p in g['ins'])]
        for o in g['outs']:
          net = pins[o]
          target = newo[o]
          cur = pend[net][1] if net in pend else val[net]
          if target != cur:
            if target == val[net]:
              del pend[net]                  # inputs returned before the output changed
            else:
              schedule(t + self._delay(g, tr, o, 'r' if target else 'f', chg, o_st), net, target)
    return energy, bycell, toggles, t_last
