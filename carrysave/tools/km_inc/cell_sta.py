"""Static timing of one combinational cell from its schematic: longest input -> output path, each gate's slowest
gate-table delay over its switching transitions at its own load (C_L = (1 + wiring) x the sinks' input pins; a cell
output gets the bench's assumed external load, lib/tp_sim.yaml top_output_sink). Prints the critical path with each
stage's load ratio (load / the driver's input pin capacitance, design rule 3: at most 4).
  vy tools/km_inc/cell_sta.py km_lib/sym/CLA24.sym [N]     N: also the N worst outputs' arrivals"""
import sys
from collections import defaultdict
sys.path.insert(0, 'lib')
import tp_cells as c, tp_expand
C = c.Cells()
sym = sys.argv[1]
ports, gates, flips, tied = tp_expand.expand(sym, C)
sinks, drv = defaultdict(list), {}
for path, s, pins in gates:
  g = C.gate(s)
  for p, n in pins.items():
    (drv.__setitem__(n, (path, s, p)) if p in g.outputs else sinks[n].append((s, p)))
ext = 0.915     # one INV2_1X1 input outside the cell (lib/tp_sim.yaml top_output_sink)
def load(n):
  return c.net_load_fF([C.gate(s).pin_cap[p] for s, p in sinks[n]] + ([ext] if not sinks[n] else []))
def worst(s, out, cl):
  g = C.gate(s)
  return max((g.delay_ps(t, {o: cl for o in g.outputs}, out) for t in g.e['transitions'].values()
              if out in (t.get('switching') or [])), default=0.0)
arr, via = {}, {}
def at(n):
  if n in arr: return arr[n]
  if n not in drv: arr[n] = 0.0; return 0.0
  path, s, op = drv[n]; pins = [x for x in gates if x[0] == path][0][2]
  g = C.gate(s); ins = [(at(pins[p]), pins[p]) for p in g.inputs if pins[p] not in ('0', '1')]
  t0, src = max(ins) if ins else (0.0, None)
  arr[n] = t0 + worst(s, op, load(n)); via[n] = (src, path, s, ins); return arr[n]
outs = [n for n in drv if not sinks[n]]
sys.setrecursionlimit(10000)
for n in outs: at(n)
top = sorted(outs, key=lambda n: -arr[n])
k = int(sys.argv[2]) if len(sys.argv) > 2 else 6
print(f'{sym}: {len(gates)} gates; worst outputs: ' + ', '.join(f'{n} {arr[n]:.1f}' for n in top[:k]))
n, chain = top[0], []
while n in via:
  src, path, s, ins = via[n]; chain.append((n, path, s, ins)); n = src
for n, path, s, ins in reversed(chain):
  cl = load(n); g = C.gate(s); cin = min(g.pin_cap.values())
  print(f'  {arr[n]:7.1f}  +{arr[n] - max(ins)[0]:5.1f}  {path:22s} {s:11s} -> {n:18s} C_L {cl:5.2f} fF  ratio {cl / cin:5.1f}')
