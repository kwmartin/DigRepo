"""Cell data for the timing and power simulation (docs/procedures/timing_power.md, rules 1 and 4).

    vy lib/tp_cells.py          # check(): the interpolation reproduces every measured table value

Combinational cells come from SimLib TechCal/std28/gate_table.yml, read with SimLib lib/gate_table.py
(loaded by import_filename, so no SimLib path enters sys.path). Each cell is measured at its own loads
(`load_widths`, in width units; inverters and buffers since 2026-12-08 at 0, 54, 2, 4 and 8 x the input of
their output inverter, and 432 widths), so values are looked up by load with gate_table.at_load, never by
their position in the list. Flip-flops (PowerConfig/ff_sta.yml) and clocked dividers (TechCal/std28/
sync_table.yml) are returned as their raw entries for now: their hold time and energy are not characterized.

Units: capacitance fF, delay ps, energy fJ, power nW.
"""
import re
from pathlib import Path
import yaml
from import_lib import import_filename

ROOT = Path(__file__).resolve().parent.parent
# libyaml's C loader when installed: the same data as yaml.safe_load (checked on every SimLib file read here,
# 2026-12-08), 4 times faster (gate_table.yml: 0.78 s instead of 2.92 s)
from fast_yaml import load as load_yaml   # noqa: E402
from copy_folders import load_cfg            # noqa: E402
CFG = load_cfg(ROOT / 'lib/tp_sim.yaml')
SIMLIB = Path(CFG['simlib'])
gt = import_filename(str(SIMLIB / 'lib/gate_table.py'))


class MissingData(Exception):
  """A cell or transition the tables do not have: the run stops (rule 1)."""


class Gate:
  """One combinational cell of gate_table.yml."""

  def __init__(self, name, entry, c_w_fF, vdd):
    self.name, self.e, self.vdd = name, entry, vdd
    self.inputs, self.outputs = entry['inputs'], entry['outputs']
    self.loads = [w * c_w_fF for w in entry['load_widths']]
    self.pin_cap = {p: w * c_w_fF for p, w in entry['widths'].items()}   # input capacitance per pin, fF (Cells.gate
    # replaces each by its SPICE-measured value where one exists, rule 4)
    sw = [t['dly_ps'][0] for t in (entry.get('transitions') or {}).values() if t.get('switching')]
    # tau: input changes within tau of the first form one transition (Power_Estimation.md 7.3 D2: one gate
    # delay); the cell's smallest no-load delay
    self.tau = min(sw) if sw else 0.0

  @property
  def truth(self):
    """{input state tuple: {output: level}}, from the transitions' out_levels ([before, after]); every simulated
    state appears, as the start or end of some transition."""
    if not hasattr(self, '_truth'):
      tt = {}
      for key, t in (self.e.get('transitions') or {}).items():
        old, new = (tuple(int(x) for x in s.split()) for s in key.split(' -> '))
        for st, i in ((old, 0), (new, 1)):
          lv = {o: t['out_levels'][o][i] for o in self.outputs}
          if tt.setdefault(st, lv) != lv:
            raise MissingData(f'{self.name}: out_levels disagree for state {st}')
      self._truth = tt
    return self._truth

  def leak_nW(self, state):
    """Leakage power in input state `state` (tuple of 0/1 in `inputs` order)."""
    return self.e['leakage_nW'][' '.join(map(str, state))]

  def trans(self, old, new):
    """The table's transition from input state `old` to `new` (tuples), None if they are equal."""
    if tuple(old) == tuple(new):
      return None
    key = ' '.join(map(str, old)) + ' -> ' + ' '.join(map(str, new))
    t = self.e['transitions'].get(key)
    if t is None:
      raise MissingData(f'{self.name}: transition {key} not in gate_table.yml')
    return t

  def delay_ps(self, t, cl, out=None):
    """Delay of switching transition t from its earliest changing input; cl = {output: load fF}.
    out given and the table has that output's own delay (dly_out_ps, cells with several outputs): to that output,
    at its own load. Otherwise to the latest changing output (dly_ps), measured with equal loads on every output,
    at the largest switching output's load (conservative)."""
    own = (t.get('dly_out_ps') or {}).get(out)
    if own:
      return gt.at_load(own, self.loads, cl[out])
    return gt.at_load(t['dly_ps'], self.loads, max(cl[o] for o in t['switching']))

  def energy_parts_fJ(self, t, cl):
    """(internal, switching) parts of energy_fJ: internal = 1/2 VDD^2 C(0) (the cell's own nodes), switching = the
    rest, from the output loads. A transition with no switching output is all internal."""
    e = self.energy_fJ(t, cl)
    if not t['switching']:
      return e, 0.0
    ei = 0.5 * self.vdd ** 2 * t['c_fF'][0]
    return ei, e - ei

  def energy_fJ(self, t, cl):
    """Energy dissipated by transition t, E = 1/2 VDD^2 C (leakage excluded, as in the table).
    Switching: C = C(0) + sum over switching outputs o of (C(L_o) - C(0)) / n, n = number of switching
    outputs, which equals the table's C(L) when every load is L. Non-switching: C at the mean output load."""
    c = t['c_fF']
    if t['switching']:
      c0, n = c[0], len(t['switching'])
      cap = c0 + sum(gt.at_load(c, self.loads, cl[o]) - c0 for o in t['switching']) / n
    else:
      cap = gt.at_load(c, self.loads, sum(cl[o] for o in self.outputs) / len(self.outputs))
    return 0.5 * self.vdd ** 2 * cap


class Flop:
  """One flip-flop (lib/tp_sim.yaml `flops`): timing from ff_sta.yml, energy and leakage from _cell_capacitances.yml,
  hold from its master latch (block_timing.yml), pin capacitances from its netlist's gate widths (c_w x width, as
  gate_table.yml's). Times in ps from the falling edge at its own clock pin."""

  def __init__(self, sym, spec, ff, en, bt, pin_cap, vdd, ref_per):
    self.name, self.spec, self.vdd, self.pin_cap = sym, spec, vdd, pin_cap
    var = (en.get('variants') or {}).get(sym) or {}      # measured on this symbol itself (TLDR_6X2 in DG_TDR_6X2), as SimLib sta_margin.py cell_energy
    caps = var.get('capacitances_f') or en.get('capacitances_f') or {}
    self.c_state = caps.get('STATE', 0.0) * 1e15
    self.c_clkb = (caps.get('CLKB', 0.0) + caps.get('CP', 0.0) + caps.get('CN', 0.0)) * 1e15   # per clock edge: CP and CN change with it
    self.leak_nW = (var.get('leakage_w') or en['leakage_w'])['mean'] * 1e9
    # ff_sta.yml counts from the falling CLK of its bench. A cell with CP, CN pins gets them there through an S2DIFF_1X2
    # (SimLib ff_sta.py clock_times), which is a gate of its own here: its delay is taken off, or it would count twice.
    dp = bt['S2DIFF_1X2']['S1_clock_splitter']['in_fall_to_outp_fall_ps'] if spec.get('clock_n') else 0.0
    self.tcq = {o: {e: x - dp for e, x in d.items()} for o, d in (ff.get('clock_to_q_ps') or {}).items()}
    self.tl1 = {e: x - dp for e, x in (ff.get('clock_to_l1_ps') or {}).items()}
    # t_latest at period PER = t_latest(ref) + PER - ref (ff_sta.py: PER + t_close - t_su - d); kept as the offset
    self.setup_off = {}
    for pin, rows in (ff.get('inputs') or {}).items():
      for r in rows:
        k = (pin, r['edge'])
        self.setup_off[k] = min(self.setup_off.get(k, 1e9), r['t_latest_ps'] - ref_per - dp)
    lat = bt[ff['master']]
    self.hold = max(lat[d]['hold_ps'] for d in ('d_rise', 'd_fall') if d in lat)

  def clock_to_q(self, out, edge, cl, cells):
    """Clock pin falling -> output `out` changing to `edge` ('rise'/'fall'), at output load cl (fF) where the output
    is a buffer (RG_3X1: clock_to_l1 + the buffer's table delay); else ff_sta.yml's value (its bench load)."""
    if out in self.tcq:
      return self.tcq[out][edge]
    buf = cells.gate(self.spec['out_buffer'])
    tr = buf.trans((0,), (1,)) if edge == 'rise' else buf.trans((1,), (0,))
    return self.tl1[edge] + buf.delay_ps(tr, {buf.outputs[0]: cl})

  def setup_limit(self, pin, edge):
    """Latest change of `pin` ending in `edge`, before the capturing edge, ps (negative: before it), at any period."""
    return self.setup_off.get((pin, edge), self.setup_off.get((pin, 'rise'), -20.0))


class Cells:
  """All cell data. gate(sym) -> Gate; ff(sym), sync(sym) -> raw entries; MissingData if absent."""

  def __init__(self):
    tab = load_yaml((SIMLIB / CFG['gate_table']).read_text())
    self.c_w_fF = tab['c_w_F_per_width'] * 1e15
    self.common_loads = tab['load_widths']
    self.raw = tab['gates']
    # one-hot input groups (SimLib TechCal/gate_line.yml one_hot): states outside them were not simulated
    self.one_hot = load_yaml((SIMLIB / 'TechCal/gate_line.yml').read_text()).get('one_hot') or {}
    self._gates = {}
    self.ffs = {e['symbol']: e for e in load_yaml((SIMLIB / CFG['ff_sta']).read_text()).values()
                if isinstance(e, dict) and 'symbol' in e}
    self.syncs = load_yaml((SIMLIB / CFG['sync_table']).read_text())['cells']
    # SPICE-measured input pin capacitances (rule 4, designer 2026-12-08: used whenever they exist), keyed by the
    # Verilog module a symbol names (its template's MODEL=, e.g. EXOR_3X1 -> DG_EXOR1_3X1), else by the symbol
    self._en = load_yaml((SIMLIB / 'PowerConfig/_cell_capacitances.yml').read_text())
    self._syms = {}
    self._ffcaps = load_yaml((ROOT / 'lib/tp_ff_pin_caps.yaml').read_text())
    for sp in sorted(Path(CFG['std_lib']).glob('*/sym/*.sym')):
      self._syms.setdefault(sp.stem, sp)

  def gate(self, sym):
    if sym not in self._gates:
      if sym not in self.raw:
        raise MissingData(f'{sym}: not in gate_table.yml; characterize it: vy gate_line.py std28 {sym} --all (SimLib)')
      e = dict(self.raw[sym])
      e.setdefault('load_widths', self.common_loads)
      g = self._gates[sym] = Gate(sym, e, self.c_w_fF, CFG['vdd'])
      g.one_hot = self.one_hot.get(sym)
      g.pin_cap, g.pin_cap_src = self.measured(sym, g.pin_cap)
    return self._gates[sym]

  def module(self, sym):
    """The Verilog module of a symbol: MODEL= in its .sym template (std28_lib), else the symbol's own name."""
    sp = self._syms.get(sym)
    m = sp and re.search(r'MODEL=(\S+?)["\s]', sp.read_text())
    return m.group(1) if m else sym

  def measured(self, sym, caps, key=None):
    """(pin capacitances fF, {pin: 'spice' or 'gate_table'}): caps (width x c_w) with every pin that has a SPICE-measured
    value (PowerConfig/_cell_capacitances.yml input_capacitances_f, entry `key` or the symbol's module; for a flip-flop
    without one, lib/tp_ff_pin_caps.yaml by symbol) replaced by it."""
    meas = {}
    for k in (key, self.module(sym), sym):
      meas = ((self._en.get(k) or {}).get('input_capacitances_f') or {}) if k else {}
      if meas:
        break
    meas = {p: v * 1e15 for p, v in meas.items()}
    ff = (self._ffcaps.get(sym) or {}).get('pins') or {}     # flip-flops: tools/tp_ff_pin_caps.py, by symbol
    meas.update({p: v['C_fF'] for p, v in ff.items() if p not in meas})
    out = {p: meas.get(p, c) for p, c in caps.items()}
    return out, {p: ('spice' if p in meas else 'gate_table') for p in caps}

  def flop(self, sym):
    """Flop data for a symbol of lib/tp_sim.yaml `flops`."""
    if not hasattr(self, '_flops'):
      self._flops = {}
      self._bt = load_yaml((SIMLIB / 'PowerConfig/block_timing.yml').read_text())
      self._ffall = load_yaml((SIMLIB / CFG['ff_sta']).read_text())
    if sym not in self._flops:
      spec = (CFG.get('flops') or {}).get(sym)
      if spec is None:
        raise MissingData(f'{sym}: not in lib/tp_sim.yaml flops')
      for key, src in ((spec['ff_sta'], self._ffall), (spec['energy'], self._en)):
        if key not in src:
          raise MissingData(f'{sym}: {key} missing (ff_sta.yml / _cell_capacitances.yml)')
      import tp_expand
      pins = tp_expand.input_widths(sym)
      caps, src = self.measured(sym, {p: w * self.c_w_fF for p, w in pins.items()}, spec['energy'])
      self._flops[sym] = Flop(sym, spec, self._ffall[spec['ff_sta']], self._en[spec['energy']], self._bt,
                              caps, CFG['vdd'], CFG['ff_reference_per_ps'])
      self._flops[sym].pin_cap_src = src
    return self._flops[sym]

  def ff(self, sym):
    if sym not in self.ffs:
      raise MissingData(f'{sym}: no ff_sta.yml entry')
    return self.ffs[sym]

  def sync(self, sym):
    if sym not in self.syncs:
      raise MissingData(f'{sym}: not in sync_table.yml')
    return self.syncs[sym]


def net_load_fF(pin_caps_fF):
  """Load of a net: its input pins + wiring, wiring = fraction x those pins, `fraction` read from SimLib's
  PowerConfig/wiring_rule.yml (`wiring_rule` in lib/tp_sim.yaml; 0.6, designer 2026-12-11), the one place the rule
  is set for tp, iVerilog (init_static_capacitance.py) and SPICE (Add Wiring Capacitance). Was 2 fF + 1 fF per pin."""
  return sum(pin_caps_fF) * (1.0 + wiring_fraction())


def wiring_fraction(_memo={}):
  """`fraction` of SimLib's PowerConfig/wiring_rule.yml (read once)."""
  if 'f' not in _memo:
    import yaml
    with open(Path(CFG["simlib"]) / CFG["wiring_rule"]) as fh:
      _memo['f'] = float(yaml.safe_load(fh)['fraction'])
  return _memo['f']


def check(rel=1e-12):
  """At each cell's measured loads, delay_ps and energy_fJ (every output at that load) must give the table's
  dly_ps and 1/2 VDD^2 c_fF. Relative tolerance `rel` only for floating-point rounding (a + (b - a) may differ
  from b in the last bit). Returns the number of values checked; raises AssertionError on the first mismatch."""
  cells, n = Cells(), 0
  for sym in cells.raw:
    g = cells.gate(sym)
    for key, t in (g.e.get('transitions') or {}).items():
      old, new = (tuple(int(x) for x in s.split()) for s in key.split(' -> '))
      assert g.trans(old, new) is t, (sym, key)
      for i, x in enumerate(g.loads):
        cl = {o: x for o in g.outputs}
        pairs = [(g.energy_fJ(t, cl), 0.5 * g.vdd ** 2 * t['c_fF'][i], 'energy')]
        if t['switching']:
          pairs.append((g.delay_ps(t, cl), t['dly_ps'][i], 'delay'))
        for got, want, what in pairs:
          assert abs(got - want) <= rel * max(abs(want), 1e-30), (sym, key, what, x, got, want)
          n += 1
  return len(cells.raw), n


if __name__ == '__main__':
  ncell, nval = check()
  print(f'check: {ncell} cells, {nval} delay and energy values reproduced at their measured loads')
