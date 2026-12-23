"""Critical path of each incrementer output in TST_INCA, traced back through the timed net changes (period P)."""
import json, sys, re
from pathlib import Path
sys.path.insert(0, 'lib')
from tp_netlist import Flat
f = Flat('/home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/ported/tst_inca/tst_inca.yml')
ev = json.load(open('out/arch/tst_inca/net_changes.json'))['events']
P = int(sys.argv[1]) if len(sys.argv) > 1 else 1
last = {}
for p, h, n, t in ev:
  if p == P:
    last[n] = max(last.get(n, -1), t)
for bus in ('S', 'SB', 'SC', 'SD'):
  bits = {n: t for n, t in last.items() if re.fullmatch(bus + r'\[\d+\]', n)}
  if not bits:
    print(bus, 'no changes'); continue
  n = max(bits, key=bits.get)
  out_bits = [f.driver.get(f._find(n), (None,))[0] for n in [n]]
  chain = []
  net, t = f._find(n), bits[n]
  while net in f.driver:
    lf, pin = f.driver[net]
    ins = [(last.get(x, -1), x) for x in lf.ins.values()]
    ta, src = max(ins)
    chain.append((lf.name, lf.sym, net, t, len(f.sinks.get(net, [])), f.out_load(net) * 1e15))
    if ta < 0: break
    net, t = src, ta
  chain.reverse()
  print(f'\n{bus}: latest bit {n} at {bits[n]:.1f} ps; {len(chain)} gates')
  prev = chain[0][3] if False else None
  for name, sym, net, t, fo, cl in chain:
    print(f'  {t:7.1f}  {name:40s} {sym:12s} -> {net:28s} fanout {fo:2d}  C_L {cl:5.2f} fF')
