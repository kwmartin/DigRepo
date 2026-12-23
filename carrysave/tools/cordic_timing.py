#!/usr/bin/env python3
"""Timing and power of the two Cordic rotations (dsp/cordic/cordic_r16.yml, cordic_bf14.yml) with the same phases.

    vy tools/cordic_timing.py [r16|bf14 ...]      (CarrySave root; default both)

1. Stimulus: the phase sequences of tools/cordic_timing.yaml as bench files (VerilogSpecs format) in out/cordic_timing/.
2. Static timing (lib/tp_sta.py): for each register bank, the shortest clock period its slowest bit allows
   = latest data - earliest capturing clock + setup. Independent of the stimulus.
3. Power: tools/tp_run.py --swift for each circuit and sequence, which also checks every value against Struct (F3).
Writes out/cordic_timing/report.yaml. Rules: docs/procedures/timing_power.md. Exit 1 if a tp_run check fails."""
import os, random, re, subprocess, sys
from pathlib import Path
from string import Template
import numpy as np
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'lib'), str(ROOT / 'tools')]
import cordic_struct_check as csc            # noqa: E402
from tp_netlist import Flat                  # noqa: E402
from tp_sta import path, sta                 # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())
TXT, PER, OUT = CFG['texts'], CFG['per_ps'], ROOT / CFG['out']


def phases(seq):
  n = CFG['periods']
  if 'step' in seq: return np.arange(n) * seq['step'] % (1 << 20)
  rnd = random.Random(seq['seed'])
  return np.array([rnd.randrange(1 << 20) for _ in range(n)])


def write_spec(name, c, label, seq):
  d, n, adv = csc.inputs(name, phases(seq)), CFG['periods'], c['advance']
  at = lambda k, t: int(d[k][max(0, t - (adv if k in ('X0', 'Y0') else 0))])
  spcs = [dict(tm=0, vls=[['CLK', 0], ['VDD', 1], ['VSS', 0], *([k, at(k, 0)] for k in d)])]
  spcs += [dict(tm=f"{t + CFG['input_change']}*PER", vls=[[k, at(k, t)] for k in d]) for t in range(1, n)]
  p = OUT / f'{name}_{label}.yml'
  p.write_text(setTmplt(TXT['spec_head'], dict(circuit=c['file'], text=seq['text'])) +
               yaml.safe_dump(dict(module=f'TST_CORDIC_{name.upper()}', Constants=dict(PER=PER), FinishTime=f'{n}*PER', TimeSpcs=spcs),
                              sort_keys=False, default_flow_style=None, width=160))
  return p, list(d)


def stages(name, f, inputs):
  """Per register bank: the bit that needs the longest period; and the slowest path of all."""
  arr = sta(f, {k: CFG['input_change'] * PER for k in inputs if k not in CFG['constant']}, 0, PER)
  banks = {}
  for lf in f.leaves:
    if lf.model != 'flop': continue
    fl = f.cells.flop(lf.sym)
    clock = arr[lf.ins[f.ctl_pins(lf)[0]]][0]
    for p in f.data_pins(lf):
      if lf.ins[p] not in arr: continue
      late = arr[lf.ins[p]][1]
      setup = -min(fl.setup_limit(p, e) for e in ('rise', 'fall'))
      bank = re.split(r'\[', lf.name)[0]
      row = dict(need=late - clock + setup, late=late, clock=clock, setup=setup, net=lf.ins[p])
      if bank not in banks or row['need'] > banks[bank]['need']: banks[bank] = row
  worst = max(banks, key=lambda b: banks[b]['need'])
  return banks, path(f, arr, banks[worst]['net'])


def power(name, f, spec):
  r = subprocess.run([sys.executable, 'tools/tp_run.py', csc.CFG['circuits'][name]['file'], str(spec), '--periods', '0', '--swift', '--no-reg-activity'],
                     cwd=ROOT, env={**os.environ, 'CARRYSAVE_SWIFT': '1'}, capture_output=True, text=True)
  (OUT / f'{spec.stem}.log').write_text(r.stdout + r.stderr)
  if r.returncode: print(r.stdout[-3000:], r.stderr[-3000:])
  d = ROOT / 'out/tp' / f.name.lower()
  tree = yaml.safe_load((d / 'power_tree.yaml').read_text())
  return r.returncode, yaml.safe_load((d / 'power.yaml').read_text()), tree


def main():
  OUT.mkdir(parents=True, exist_ok=True)
  rep, bad = {}, 0
  for name in sys.argv[1:] or csc.CFG['circuits']:
    c = csc.CFG['circuits'][name]
    f = Flat(ROOT / c['file'])
    specs = {label: write_spec(name, c, label, seq) for label, seq in CFG['sequences'].items()}
    banks, slow = stages(name, f, next(iter(specs.values()))[1])
    num = lambda x: round(float(x), 1)
    for b, r in banks.items():
      print(setTmplt(TXT['stage'], dict(circuit=name, bank=b, **{k: num(r[k]) for k in ('late', 'clock', 'setup', 'need')})))
    print(setTmplt(TXT['path'], dict(circuit=name)))
    for net, late, via in slow: print(setTmplt(TXT['step'], dict(late=num(late), net=net, via=via)))
    ff = sum(lf.model == 'flop' for lf in f.leaves)
    rep[name] = dict(flip_flops=ff, other_gates=len(f.leaves) - ff, shortest_period_ps={b: num(r['need']) for b, r in banks.items()}, power={})
    for label, (spec, _) in specs.items():
      code, p, tree = power(name, f, spec)
      bad |= code
      e = p['mean_energy_fJ']
      rep[name]['power'][label] = dict(uW=p['mean_power_uW'], energy_fJ=e)
      print(setTmplt(TXT['power'], dict(circuit=name, seq=label, uw=p['mean_power_uW'], per=PER, fj=num(sum(e.values())), leak=num(e['leakage']))), flush=True)
  (OUT / 'report.yaml').write_text(yaml.safe_dump(rep, sort_keys=False, width=110))
  sys.exit(1 if bad else 0)


if __name__ == '__main__':
  main()
