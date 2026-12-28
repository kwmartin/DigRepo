#!/usr/bin/env python3
"""The shortest clock period of Struct netlists, by static timing analysis (lib/tp_sta.py).

    vy tools/shortest_period.py NETLIST.yml ... [--top N] [--path] [--cells]      (CarrySave root)

For every register bank: period = latest data - earliest capturing clock + setup, over all paths, whatever the inputs do; the largest is the
circuit's. --top N: the N slowest banks (default 6); --path: every gate of the slowest path; --cells: the path summed up per block.
Settings: tools/shortest_period.yaml. Cell data and rules: docs/procedures/timing_power.md. Paths that never switch in use are counted too."""
import argparse, re, sys
from pathlib import Path
from string import Template
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'lib')]
from tp_netlist import Flat                  # noqa: E402
from tp_sta import path, sta                 # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())
TXT, PER = CFG['texts'], CFG['per_ps']
num = lambda x: f'{x:7.1f}'


def banks_of(f):
  """{register bank: its slowest bit}, and the arrival times of all nets."""
  names = {n[:n.index('[')] for n in f.inputs}
  arr = sta(f, {k: CFG['input_change'] * PER for k in names if k not in CFG['constant']}, 0, PER)
  banks = {}
  for lf in f.leaves:
    if lf.model != 'flop': continue
    fl = f.cells.flop(lf.sym)
    clocks = [arr[lf.ins[p]][0] for p in f.ctl_pins(lf) if p in lf.ins and lf.ins[p] in arr]
    if not clocks: continue
    for p in f.data_pins(lf):
      if lf.ins[p] not in arr: continue
      late = arr[lf.ins[p]][1]
      setup = -min(fl.setup_limit(p, e) for e in ('rise', 'fall'))
      bank = re.sub(r'\[\d+\].*', '', lf.name)
      row = dict(need=late - min(clocks) + setup, late=late, clock=min(clocks), setup=setup, net=lf.ins[p])
      if bank not in banks or row['need'] > banks[bank]['need']: banks[bank] = row
  return banks, arr


def main():
  ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  ap.add_argument('netlists', nargs='+')
  ap.add_argument('--top', type=int, default=6)
  ap.add_argument('--path', action='store_true')
  ap.add_argument('--cells', action='store_true')
  args = ap.parse_args()
  for net in args.netlists:
    f = Flat(Path(net).resolve())
    banks, arr = banks_of(f)
    order = sorted(banks, key=lambda b: -banks[b]['need'])
    slow, flops = banks[order[0]], sum(lf.model == 'flop' for lf in f.leaves)
    print(setTmplt(TXT['head'], dict(circuit=f.name, gates=len(f.leaves) - flops, flops=flops, need=num(slow['need']).strip(), bank=order[0], net=slow['net'])))
    for b in order[:args.top]:
      print(setTmplt(TXT['bank'], dict(bank=b, **{k: num(banks[b][k]) for k in ('need', 'late', 'clock', 'setup')})))
    if not (args.path or args.cells): continue
    print(TXT['path_head'])
    before, rows = 0.0, []
    for n, late, via in path(f, arr, slow['net']):
      block = '/'.join(re.split(r'[/.]', via)[:2]) if args.cells else via
      if args.cells and rows and rows[-1][0] == block: rows[-1][1:] = [late, rows[-1][2] + late - before, n]
      else: rows.append([block, late, late - before, n])
      before = late
    for block, late, step, n in rows: print(setTmplt(TXT['step'], dict(late=num(late), step=num(step), cell=block, via=n)))


if __name__ == '__main__': main()
