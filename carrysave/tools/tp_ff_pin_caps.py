#!/usr/bin/env python3
"""Flip-flop input pin capacitances from the SPICE runs that already exist (docs/procedures/timing_power.md, rule 4).

    vy tools/tp_ff_pin_caps.py            # writes lib/tp_ff_pin_caps.yaml
    vy tools/tp_ff_pin_caps.py TLDR_6X2   # measures only the named ff_benches cells; the others keep their saved values

SimLib PowerConfig/_cell_capacitances.yml has no input_capacitances_f for the flip-flops. Their calibration testbenches
(`ff_benches` in lib/tp_sim.yaml) drive each input straight from a voltage source, whose current is saved in the
testbench's .raw file; the source drives nothing else, so its charge over an input edge is the pin's (the method of
/home/martin/IC_Design/Testbenches/NgSpice/SimLib/docs/Power_Estimation.md §6.5, with the source in place of the IDL_INV2 driver):

    C_pin = mean over edges of |Q| / VDD,   Q = integral of i(v<net>) from 20 ps before the pin's crossing of VDD/2
            to 20 ps before the next crossing of any source-driven input (at most 400 ps)

The charge includes what the cell's internal switching feeds back to the pin (Miller), as for the combinational cells.
Edges in the first 5 ps (initial settling) are skipped; the reset pins have one edge, their release at 10 ps. A pin with
no edge, or driven by a testbench cell rather than a source (DER_4X2's CP, CN: an S2DIFF_1X2), is left out, so it keeps
its gate-table value.

A flip-flop with no calibration testbench of its own (`ff_composed` in lib/tp_sim.yaml, e.g. KM_DX_4X2, which is not
DX_4X2: one S2DIFF_1X2 and INV2/INV4 clock and init inverters instead of two S2DIFF_1X2) gets each input port's
capacitance from its devices: the sum of the SPICE-measured pins (SimLib _cell_capacitances.yml input_capacitances_f) of
the sub-cells on the port's net, read from its subcircuit in a SPICE netlist. A port with any unmeasured sub-cell pin
is left out.

A pin still without a value (no edge, driven by a testbench cell, an unmeasured device) is estimated from its
transistor gates (designer, 2026-12-11): C_pin = n_gates x C_gate, n_gates the MOSFET gates (x m) on the pin's net
through the subcircuit hierarchy of the cell's netlist, C_gate the median of C_pin / n_gates over the measured clock and
data pins (more than one edge) of the ff_benches cells.

A flip-flop listed in `ff_borrowed` takes the named pins of another flip-flop measured above, when its device netlist
shows the same devices on those nets (KM_DEX_4X2's CLK and D are DEX_4X2's).
"""
import re
import sys
from pathlib import Path
from string import Template
import numpy as np
import yaml

ROOT = Path(__file__).resolve().parent.parent
CFG = yaml.safe_load((ROOT / 'lib/tp_sim.yaml').read_text())
SIMLIB = Path(CFG['simlib'])
sys.path.insert(0, str(SIMLIB))
from timing_slack import read_raw   # noqa: E402  (SimLib's ngspice binary raw reader)

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
HEAD = """# Flip-flop input pin capacitances, fF, measured from existing SPICE runs by tools/tp_ff_pin_caps.py
# (method in its docstring; docs/procedures/timing_power.md rule 4). Read by lib/tp_cells.py after SimLib's
# PowerConfig/_cell_capacitances.yml. Generated: do not edit by hand.
"""
LINE = '  $mod $pin  $c fF  (rise $r, fall $f, $n edges, $tb)'
SKIP = '  $mod $pin  left out: $why'
COMP = '  $mod $pin  $c fF  (sum of $u)'
GCAL = 'C per transistor gate: median $cg fF over $n measured clock and data pins (range $lo - $hi fF)'
GATE = '  $mod $pin  $c fF  (estimated: $n transistor gates x $cg fF)'
BORR = '  $mod $pin  $c fF  (borrowed from $src: same devices on the same net)'


def measure(tb, sub, vdd):
  ng = SIMLIB.parent
  sp = (ng / tb / f'{tb}.spice').read_text()
  ports = re.search(rf'^\.subckt {sub} (.*)$', sp, re.M | re.I).group(1).split()
  inst = next(ln.split() for ln in sp.splitlines() if ln[:1] in 'Xx' and ln.split()[-1].upper() == sub.upper())
  pin_net = dict(zip(ports, inst[1:]))
  names, d = read_raw(ng / tb / f'{tb}.raw')
  col = {n.lower(): k for k, n in enumerate(names)}
  t = d[:, 0]
  ins = [p for p in ports if p not in ('VDD', 'VSS') and not p.startswith('Q')]
  srcd = [p for p in ins if f'i(v{pin_net[p].lower()})' in col]
  cross = {}
  for p in srcd:
    v = d[:, col[f'v({pin_net[p].lower()})']]
    k = np.nonzero(np.diff(np.sign(v - vdd / 2)))[0]
    cross[p] = [(t[i] + (vdd / 2 - v[i]) * (t[i + 1] - t[i]) / (v[i + 1] - v[i]), bool(v[i + 1] > v[i]))
                for i in k if t[i] > 5e-12]
  allc = np.array(sorted(c for p in srcd for c, _ in cross[p]))
  res, skipped = {}, {}
  for p in ins:
    if p not in srcd:
      skipped[p] = f'net {pin_net[p]} is driven by a testbench cell, not a source'
      continue
    if not cross[p]:
      skipped[p] = f'net {pin_net[p]} never changes in {tb}'
      continue
    cur = d[:, col[f'i(v{pin_net[p].lower()})']]
    q = {True: [], False: []}
    for tc, up in cross[p]:
      nxt = allc[allc > tc + 1e-12]
      t0, t1 = tc - 20e-12, min((nxt[0] if len(nxt) else t[-1]) - 20e-12, tc + 400e-12)
      m = (t >= t0) & (t <= t1)
      q[up].append(abs(np.trapezoid(cur[m], t[m])))
    cr = round(float(np.mean(q[True])) / vdd * 1e15, 4) if q[True] else None
    cf = round(float(np.mean(q[False])) / vdd * 1e15, 4) if q[False] else None
    res[p] = {'C_fF': round(float(np.mean([c for c in (cr, cf) if c is not None])), 4), 'rise_fF': cr, 'fall_fF': cf,
              'n_edges': len(q[True]) + len(q[False])}
  return res, skipped


def composed(sub, netlist):
  """{port: (C fF, [sub-cell.pin ...])}, {port: why left out}: a subcircuit's input ports from its devices' measured pins."""
  sp = (SIMLIB.parent / netlist).read_text().splitlines()
  subs, cur = {}, None
  for ln in sp:
    w = ln.split()
    if w and w[0].lower() == '.subckt':
      cur = w[1].upper(); subs[cur] = (w[2:], [])
    elif w and w[0].lower() == '.ends':
      cur = None
    elif cur and w and w[0][:1] in 'Xx':
      subs[cur][1].append(w)
  en = yaml.load((SIMLIB / 'PowerConfig/_cell_capacitances.yml').read_text(), Loader=yaml.CSafeLoader)
  syms = {}
  for f in sorted(Path(CFG['std_lib']).glob('*/sym/*.sym')):
    syms.setdefault(f.stem.upper(), f)
  def module(cell):
    m = cell in syms and re.search(r'MODEL=(\S+?)["\s]', syms[cell].read_text())
    return m.group(1) if m else cell
  ports, insts = subs[sub.upper()]
  res, skipped = {}, {}
  for port in ports:
    if port in ('VDD', 'VSS') or port.startswith('Q'):
      continue
    c, used, miss = 0.0, [], []
    for w in insts:
      cell = w[-1].upper()
      cports = [x for x in subs.get(cell, ([], []))[0]]
      meas = (en.get(module(cell)) or {}).get('input_capacitances_f') or {}
      for cp, net in zip(cports, w[1:-1]):
        if net == port:
          if cp in meas:
            c += meas[cp] * 1e15; used.append(f'{w[0]}({cell}).{cp}')
          else:
            miss.append(f'{w[0]}({cell}).{cp}')
    if miss or not used:
      skipped[port] = f'no measured value for {miss or "any device"}'
    else:
      res[port] = (round(c, 4), used)
  return res, skipped


def subckts(netlist):
  """{SUBCKT: (ports, [instance or device word lists])} of a SPICE file (path beside SimLib)."""
  subs, cur = {}, None
  for ln in (SIMLIB.parent / netlist).read_text().splitlines():
    w = ln.split()
    if w and w[0].lower() == '.subckt':
      cur = w[1].upper(); subs[cur] = ([x for x in w[2:] if '=' not in x], [])
    elif w and w[0].lower() == '.ends':
      cur = None
    elif cur and w and w[0][:1] in 'XxNnMm':
      subs[cur][1].append(w)
  return subs


def gate_count(subs, sub, port):
  """MOSFET gates (x m) on `port` of subcircuit `sub`, through its hierarchy."""
  ports, insts = subs[sub.upper()]
  n = 0
  for w in insts:
    if w[0][:1] in 'NnMm':
      if w[2] == port:
        m = next((x.split('=')[1] for x in w if x.lower().startswith('m=')), '1')
        n += int(float(m))
    else:
      nets = [x for x in w[1:-1] if '=' not in x]
      cell = next((x for x in reversed(w[1:]) if '=' not in x), '').upper()
      if cell in subs:
        n += sum(gate_count(subs, cell, cp) for cp, net in zip(subs[cell][0], nets) if net == port)
  return n


def main(only=()):
  """Every cell, or only the named ff_benches cells ONLY (the saved values of the rest are kept, the C per gate too)."""
  path = ROOT / 'lib/tp_ff_pin_caps.yaml'
  out = yaml.safe_load(path.read_text()) if only else {}
  unknown = [m for m in only if m not in CFG['ff_benches']]
  if unknown:
    sys.exit(f'not in ff_benches (lib/tp_sim.yaml): {", ".join(unknown)}')
  benches = {m: b for m, b in CFG['ff_benches'].items() if not only or m in only}
  comp = {} if only else CFG['ff_composed']
  saved_cg = [r['C_fF'] / r['gates'] for e in out.values() for r in e['pins'].values() if r.get('gates')]
  for mod, (sub, netlist) in comp.items():
    res, skipped = composed(sub, netlist)
    out[mod] = {'netlist': netlist, 'pins': {p: {'C_fF': c, 'from': u} for p, (c, u) in res.items()}}
    for p, (c, u) in res.items():
      print(setTmplt(COMP, {'mod': mod, 'pin': p, 'c': c, 'u': ', '.join(u)}))
    for p, why in skipped.items():
      print(setTmplt(SKIP, {'mod': mod, 'pin': p, 'why': why}))
  for mod, (tb, sub) in benches.items():
    res, skipped = measure(tb, sub, CFG['vdd'])
    out[mod] = {'testbench': tb, 'pins': res}
    for p, r in res.items():
      print(setTmplt(LINE, {'mod': mod, 'pin': p, 'c': r['C_fF'], 'r': r['rise_fF'], 'f': r['fall_fF'],
                            'n': r['n_edges'], 'tb': tb}))
    for p, why in skipped.items():
      print(setTmplt(SKIP, {'mod': mod, 'pin': p, 'why': why}))
  for mod, b in ({} if only else CFG.get('ff_borrowed', {})).items():
    src = out[b['from']]
    out[mod] = {'borrowed_from': b['from'], 'testbench': src['testbench'],
                'pins': {p: src['pins'][p] for p in b['pins'] if p in src['pins']}}
    for p in b['pins']:
      print(setTmplt(BORR, {'mod': mod, 'pin': p, 'src': b['from'],
                            'c': src['pins'][p]['C_fF'] if p in src['pins'] else 'not measured'}))
  # pins still without a value: their transistor gates x the median C per gate of the measured pins
  ratios, todo = [], []
  for mod, (tb, sub) in benches.items():
    subs = subckts(f'{tb}/{tb}.spice')
    for p, r in out[mod]['pins'].items():
      n = gate_count(subs, sub, p)
      if r.get('n_edges', 0) > 1 and n:
        ratios.append(r['C_fF'] / n)
    todo.append((mod, f'{tb}/{tb}.spice', sub))
  todo += [(mod, netlist, sub) for mod, (sub, netlist) in comp.items()]
  cg = float(np.median(saved_cg if only else ratios))
  if not only: print(setTmplt(GCAL, {'cg': round(cg, 4), 'n': len(ratios), 'lo': round(min(ratios), 4), 'hi': round(max(ratios), 4)}))
  for mod, netlist, sub in todo:
    subs = subckts(netlist)
    for p in subs[sub.upper()][0]:
      if p in ('VDD', 'VSS') or p.startswith('Q') or p in out[mod]['pins']:
        continue
      n = gate_count(subs, sub, p)
      out[mod]['pins'][p] = {'C_fF': round(n * cg, 4), 'gates': n, 'from': 'transistor gates x median C per gate'}
      print(setTmplt(GATE, {'mod': mod, 'pin': p, 'c': round(n * cg, 4), 'n': n, 'cg': round(cg, 4)}))
  path.write_text(HEAD + yaml.safe_dump(out, sort_keys=False, width=120))


if __name__ == '__main__':
  main(sys.argv[1:])
