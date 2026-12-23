#!/usr/bin/env python3
"""Register activity of a timing and power run (docs/procedures/timing_power.md, rule 13): how often each register changes.

counts(flat, sim, acc) recovers each flip-flop's number of Q changes from tp_sim's per-leaf energies: a flip-flop's
internal part (acc['leaf'][name][IN]) is 1/2 VDD^2 C_STATE per Q change and nothing else (TimedSim._flop_half), in
Python and in every port (Swift ArchTime, Julia TpJulia, Rust tpsim), so no simulator needed a counter of its own.
build(...) groups the flip-flops into registers (the bus of their first output net, e.g. KCFF[0..19] -> KCFF) and
divides by the clocks charged (the periods after power-up). html(doc) draws the table (lib/tp_reg_activity.html):
one line per register, most active first, a bar and its label = bit changes / (bits x clocks); then one line per
flip-flop, label = its changes / clocks. Text and settings: lib/tp_sim.yaml `reg_activity`.

  vy lib/tp_reg_activity.py results/<cell>/register_activity.yaml     the HTML again from a saved report
"""
import argparse
import re
import sys
from pathlib import Path
from string import Template

import yaml

lib_dir = Path.cwd() / 'lib'
sys.path.insert(0, str(lib_dir))
from tp_sim import IN                                # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
CFG = yaml.safe_load((lib_dir / 'tp_sim.yaml').read_text())
RA = CFG['reg_activity']
BIT = re.compile(r'\[\d+\]$')


def counts(flat, sim, acc):
  """{flip-flop leaf: (Q changes, register name)}."""
  hv2 = 0.5 * sim.vdd ** 2
  out = {}
  for lf in flat.leaves:
    fl = sim.flops.get(lf.name)
    if fl is None:
      continue
    e = acc['leaf'].get(lf.name, (0.0,))[IN]
    n = round(e / (hv2 * fl.c_state))
    if abs(n * hv2 * fl.c_state - e) > 1e-6 * max(1.0, e):
      raise ValueError(f'{lf.name}: internal energy {e} fJ is not a whole number of Q changes')
    q = lf.outs[next(iter(lf.outs))]
    out[lf.name] = (n, BIT.sub('', q))
  return out


def build(flat, sim, acc, m, per):
  """The report: registers and flip-flops, most active first; m = clocks charged."""
  c = counts(flat, sim, acc)
  regs = {}
  for name, (n, reg) in c.items():
    r = regs.setdefault(reg, [0, 0])
    r[0] += n
    r[1] += 1
  rnd = lambda x: round(x, 6)
  return {'cell': flat.name, 'clocks': m, 'per_ps': per, 'note': RA['note'],
          'registers': [{'name': k, 'bits': b, 'changes': n, 'per_clock': rnd(n / (b * m))}
                        for k, (n, b) in sorted(regs.items(), key=lambda kv: (-kv[1][0] / kv[1][1], kv[0]))],
          'flip_flops': [{'name': k, 'register': reg, 'changes': n, 'per_clock': rnd(n / m)}
                         for k, (n, reg) in sorted(c.items(), key=lambda kv: (-kv[1][0], kv[0]))]}


def _rows(items, label):
  top = max([x['per_clock'] for x in items], default=0.0) or 1.0
  return '\n'.join(setTmplt(RA['row'], {'name': x['name'], 'extra': setTmplt(label, x), 'pct': f"{100 * x['per_clock'] / top:.2f}",
                                        'val': f"{x['per_clock']:.4f}"}) for x in items)


def html(doc):
  tmpl = (lib_dir / 'tp_reg_activity.html').read_text()
  return setTmplt(tmpl, {'title': setTmplt(RA['title'], doc), 'note': doc['note'],
                         'reg_head': setTmplt(RA['reg_head'], {'n': len(doc['registers'])}),
                         'ff_head': setTmplt(RA['ff_head'], {'n': len(doc['flip_flops'])}),
                         'reg_rows': _rows(doc['registers'], RA['reg_extra']),
                         'ff_rows': _rows(doc['flip_flops'], RA['ff_extra'])})


def summary(doc, k=5):
  """One printed line: the k most active registers."""
  top = ', '.join(f"{x['name']} {x['per_clock']:.3f}" for x in doc['registers'][:k])
  return setTmplt(CFG['messages']['reg_activity'], {'n': len(doc['registers']), 'ff': len(doc['flip_flops']),
                                                     'clocks': doc['clocks'], 'top': top})


def main():
  ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  ap.add_argument('report', help='results/<cell>/register_activity.yaml')
  a = ap.parse_args()
  p = Path(a.report)
  doc = yaml.safe_load(p.read_text())
  p.with_suffix('.html').write_text(html(doc))
  print(summary(doc))
  print(p.with_suffix('.html'))


if __name__ == '__main__':
  main()
