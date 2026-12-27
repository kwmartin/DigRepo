#!/usr/bin/env python3
"""Checks the Struct netlists of the two Cordic rotations against their Python models, and their load ratios.

    vy tools/cordic_struct_check.py [r16|bf14 ...] [--loads]      (CarrySave root; default both)

  r16   dsp/cordic/cordic_r16.yml  against models/cordic/radix16_model.py (widths `chosen`)
  bf14  dsp/cordic/cordic_bf14.yml against models/cordic/butterfly_model.py (Cordic3)

1. All 2^20 phases: the netlist's own connections evaluated with numpy, registers as wires.
2. Clocked: random phases, one per clock, with Struct.run_cycles (lib/arch_netlist.py), which also checks the latency.
3. --loads: size, and every net whose load ratio is over the limit (pin capacitances as in tools/tp_run.py).
r16: the final signed X and Y, 21 bits (its netlist negates them). bf14: before the output inversion, as sizes.
Settings and texts: tools/cordic_struct_check.yaml. Exit 1 on any difference."""
import random, re, sys
from pathlib import Path
from string import Template
import numpy as np
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'lib'), str(ROOT / 'models/cordic')]
from arch_netlist import Struct, model_out   # noqa: E402
import butterfly_model as bm                 # noqa: E402
import radix16_model as r16                  # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())
TXT = CFG['texts']


def inputs(name, P):
  """The netlist's inputs at phases P: table outputs after the one swap, fine phase, sector bits."""
  s0, s1, s2 = (P >> 17) & 1, (P >> 18) & 1, (P >> 19) & 1
  sl = ((P >> 13) & 15) ^ (15 * s0)
  TX, TY = r16.tables(20, r16.CFG['chosen']['drop']) if name == 'r16' else (np.array(bm.XT), np.array(bm.YT))
  swap = (s0 ^ s1) == 1
  d = {'ZP': P & 0x1FFF, 'REV': s1, 'X0': np.where(swap, TY[sl], TX[sl]), 'Y0': np.where(swap, TX[sl], TY[sl])}
  return {**d, 'INVX': s1 ^ s2, 'INVY': s2, 'INIT': 0 * P} if name == 'r16' else {**d, 'S0': s0}


def reference(name, P):
  if name == 'r16': return tuple(v & 0x1FFFFF for v in r16.run(P))
  return tuple(abs(v) for v in bm.run(P))


def evaluate(s, inp, n):
  """Struct s on vectors of n input values; a register passes its input through."""
  v = {}
  for k in s.inputs:
    for b in range(s.width[k]):
      v[k, b] = (inp[k] >> b) & 1 if k in inp else np.zeros(n, dtype=np.int64)
  get = lambda refs: sum(((np.int64(r[1]) if r[0] == '1' else v[r]) << i for i, r in enumerate(refs)), np.zeros(n, dtype=np.int64))
  for it in s.insts:
    cell = s.y['cells'][it['b']['cell']]
    w = {k: x[0] for k, x in it['pins'].items()}
    for i in range(it['n']):
      p = {k: get(ch[i]) for k, ch in it['con'].items() if w and it['pins'][k][1] == 'in'}
      m = cell.get('model')
      if 'model' not in cell:
        out = evaluate(s.sub(it['b']['cell']), p, n)
      elif m == 'cla':
        t = p['A'] + p['B'] + p['CI']
        out = {'S': t & ((1 << w['A']) - 1), 'CO': t >> w['A'], 'G': t * 0, 'P': t * 0}     # G, P are not used
      else:
        out = model_out(cell, p, w)
      for k, ch in it['con'].items():
        if it['pins'][k][1] == 'out':
          for j, r in enumerate(ch[i]):
            v[r] = (out[k] >> j) & 1
  return {o: get([(o, b) for b in range(s.width[o])]) for o in s.outputs}


def all_phases(name, s, chunk=1 << 17):
  bad = 0
  for a in range(0, 1 << 20, chunk):
    P = np.arange(a, a + chunk)
    o = evaluate(s, inputs(name, P), chunk)
    X, Y = reference(name, P)
    bad += int(((o['X'] != X) | (o['Y'] != Y)).sum())
  print(setTmplt(TXT['phases'], dict(name=name, n=1 << 20, bad=bad)))
  return bad


def clocked(name, s, c):
  rnd = random.Random(1)
  P = np.array([rnd.randrange(1 << 20) for _ in range(CFG['clocked_phases'])])
  d, adv, lat, n = inputs(name, P), c['advance'], c['latency'], len(P)
  seq = []
  for t in range(n + adv + lat):
    at = lambda k, i: int(d[k][i]) if 0 <= i < n else 0
    seq.append({'CLK': 0, **{k: at(k, t - (adv if k in ('X0', 'Y0') else 0)) for k in d}})
  res = s.run_cycles(seq, save=['X', 'Y'])
  X, Y = reference(name, P)
  bad = sum(res[i + adv + lat]['X'] != X[i] or res[i + adv + lat]['Y'] != Y[i] for i in range(n))
  print(setTmplt(TXT['clocked'], dict(name=name, n=n, bad=bad, lat=lat)))
  return bad


def loads(name, c):
  from tp_netlist import Flat
  f = Flat(ROOT / c['file'])
  by = {}
  for lf in f.leaves: by[lf.sym] = by.get(lf.sym, 0) + 1
  ff = sum(by.pop(sym) for sym in {lf.sym for lf in f.leaves if lf.model == 'flop'})
  print(setTmplt(TXT['size'], dict(name=name, ff=ff, gates=sum(by.values()), by=', '.join(f'{k} {v}' for k, v in sorted(by.items())))))
  over, inside = [], 0
  for n, (lf, pin) in f.driver.items():
    m = re.search(r'(\d+)[A-Z]?_\d', lf.sym)
    k = 4 if lf.model == 'flop' else int(m[1]) if m else 2
    if lf.sym.startswith(('FADDR', 'EXOR_3', 'AB_', 'KM_')): k = 2
    load = sum(f.pin_cap(g, p) for g, p in f.sinks.get(n, []))
    ratio = load / (k / 2 * CFG['inv2_fF'])
    if ratio > CFG['max_ratio']:
      if f.inst_cell.get(lf.name.split('/X')[0], '').startswith(('CLA', 'CSA')): inside += 1      # a library cell's own gate
      else: over.append((ratio, n, load, lf))
  print(setTmplt(TXT['loads'], dict(name=name, max=CFG['max_ratio'], bad=len(over), lib=inside, nets=len(f.driver))))
  seen = {}
  for ratio, n, load, lf in sorted(over, key=lambda x: -x[0]):
    key = re.sub(r'\d+', '#', n), lf.sym
    if key in seen: continue
    seen[key] = 1
    print(setTmplt(TXT['load'], dict(net=n, ratio=f'{ratio:.1f}', load=f'{load:.2f}', drv=f'{lf.name} {lf.sym}')))


def main():
  args = [a for a in sys.argv[1:] if not a.startswith('--')]
  bad = 0
  for name in args or CFG['circuits']:
    c = CFG['circuits'][name]
    s = Struct(ROOT / c['file'])
    bad += all_phases(name, s) + clocked(name, s, c)
    if '--loads' in sys.argv: loads(name, c)
  sys.exit(1 if bad else 0)


if __name__ == '__main__':
  main()
