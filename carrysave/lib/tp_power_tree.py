#!/usr/bin/env python3
"""Power breakdown of a timing and power run (docs/procedures/timing_power.md, rule 11) as a hierarchy tree and by group.

build(flat, acc, m, per) turns tp_sim's per-leaf energies (acc['leaf'], {leaf: [internal, switching, leakage, clock] fJ
summed over m periods}) into a tree of mean energy per period, summed up the instance paths, plus four groups (clock
network, registers, combinational, bench inputs). show(tree, depth, top) prints it; the text comes from the templates
in lib/tp_sim.yaml `messages`.

  vy lib/tp_power_tree.py out/tp/<cell>/power_tree.yaml [--depth N] [--top K] [--order name]   print a saved tree again
  tools/tp_run.py also writes out/tp/<cell>/power_tree.html (lib/tp_power_tree.html: an icicle chart, click to zoom)
"""
import re
import argparse
import sys
from pathlib import Path
from string import Template

import yaml

lib_dir = Path.cwd() / 'lib'
sys.path.insert(0, str(lib_dir))
from tp_sim import INPUTS_NODE                       # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
CFG = yaml.safe_load((lib_dir / 'tp_sim.yaml').read_text())
MSG = CFG['messages']
PARTS = ('internal', 'switching', 'leakage', 'clock')
GROUPS = ('clock network', 'registers', 'combinational', 'bench inputs')


def clock_network(flat):
  """Gates on the clock paths: walking back from every flip-flop clock pin through single-input gates (buffers,
  inverters) and differential buffers (model dbuf: DP and DN are one signal and its complement) up to a bench input or a flip-flop output (a derived clock's register belongs to the registers)."""
  todo, seen, gates = [], set(), set()
  for lf in flat.leaves:
    if lf.model == 'flop':
      sp = CFG['flops'][lf.sym]
      todo += [lf.ins[p] for p in (sp['clock'], sp.get('clock_n')) if p and p in lf.ins]
  while todo:
    n = todo.pop()
    if n in seen:
      continue
    seen.add(n)
    for d in [flat.driver[n]] + list(flat.parallel.get(n, [])) if n in flat.driver else []:
      g = d[0]
      if g.model != 'flop' and (len(g.ins) == 1 or g.model == 'dbuf'):
        gates.add(g.name)
        todo += list(g.ins.values())
  return gates


def build(flat, acc, m, per):
  """The tree (nested dicts: name, cell, fJ per part, children) and the groups, in fJ per period (mean of m)."""
  clk = clock_network(flat)
  kind = {lf.name: ('registers' if lf.model == 'flop' else 'clock network' if lf.name in clk else 'combinational')
          for lf in flat.leaves}
  sym = {lf.name: lf.sym for lf in flat.leaves}
  root = {'name': flat.name, 'cell': flat.name, 'fJ': [0.0] * 4, 'children': {}}
  groups = {g: [0.0] * 4 for g in GROUPS}
  for name, parts in acc['leaf'].items():
    e = [x / m for x in parts]
    grp = 'bench inputs' if name == INPUTS_NODE else kind[name]
    groups[grp] = [a + b for a, b in zip(groups[grp], e)]
    node, path = root, ''
    segs = [name] if name == INPUTS_NODE else name.split('/')
    for k, seg in enumerate(segs):
      node['fJ'] = [a + b for a, b in zip(node['fJ'], e)]
      path = seg if not path else f'{path}/{seg}'
      last = k == len(segs) - 1
      cell = (sym.get(name, '') if last else flat.inst_cell.get(path, '')) if name != INPUTS_NODE else ''
      node = node['children'].setdefault(seg, {'name': seg, 'cell': cell, 'fJ': [0.0] * 4, 'children': {}})
    node['fJ'] = [a + b for a, b in zip(node['fJ'], e)]

  def tidy(nd):
    kids = sorted(nd['children'].values(), key=lambda c: -sum(c['fJ']))
    out = {'name': nd['name'], 'cell': nd['cell'], **{p: round(x, 6) for p, x in zip(PARTS, nd['fJ'])},
           'total': round(sum(nd['fJ']), 6)}
    if kids:
      out['children'] = [tidy(c) for c in kids]
    return out
  return {'per_ps': per, 'periods': m, 'unit': 'fJ per period (mean); power = fJ / per_ps * 1e3 uW',
          'parts': {'internal': 'gates: 1/2 VDD^2 C(0) per transition; flip-flops: 1/2 VDD^2 C_STATE per Q change',
                    'switching': 'gates: 1/2 VDD^2 (C(L) - C(0)); flip-flops and bench inputs: 1/2 VDD^2 C_L of the nets driven',
                    'leakage': 'leakage_nW of the state x T_PER',
                    'clock': 'flip-flops: 1/2 VDD^2 C_CLKB per clock edge (self-gated: 2 x per Q change)'},
          'groups': {g: {**{p: round(x, 6) for p, x in zip(PARTS, v)}, 'total': round(sum(v), 6)} for g, v in groups.items()},
          'tree': tidy(root)}


def check(doc, total_fJ):
  """Every node = the sum of its children (1e-6 fJ, the rounding); the top and the groups = total_fJ."""
  bad = []
  def walk(nd):
    if 'children' in nd:
      s = sum(c['total'] for c in nd['children'])
      if abs(s - nd['total']) > 1e-6 * (1 + len(nd['children'])):
        bad.append(nd['name'])
      for c in nd['children']:
        walk(c)
  walk(doc['tree'])
  g = sum(v['total'] for v in doc['groups'].values())
  return bad, doc['tree']['total'] - total_fJ, g - total_fJ


def _natural(nd):
  """Sort key: names in alphabetical order, digit runs as numbers (INC_2 before INC_10)."""
  return [(0, int(t), '') if t.isdigit() else (1, 0, t) for t in re.split(r'(\d+)', nd['name'])]


def show(doc, depth=2, top=8, order='power'):
  """The tree as text to depth `depth`; per node its `top` largest children (0 = all), the rest summed;
  `order` 'power' (largest first) or 'name' (alphabetical, digit runs as numbers)."""
  per, tot = doc['per_ps'], doc['tree']['total']
  uw = lambda fj: f'{fj / per * 1e3:10.1f}'
  bar = lambda x: '█' * round(20 * x / tot) if tot else ''
  win = doc.get('window')
  lines = [setTmplt(MSG['tree_head_window' if win else 'tree_head'], {'window': win,'cell': doc['tree']['name'], 'uw': f'{tot / per * 1e3:.1f}', 'fj': f'{tot:.1f}',
                                       'per': per, 'm': doc['periods']}),
           setTmplt(MSG['tree_cols'], {'name': 'instance  cell'.ljust(44)})]

  def row(nd, pre, label):
    return setTmplt(MSG['tree_row'], {'name': (pre + label)[:44].ljust(44), **{p: uw(nd[p]) for p in PARTS},
                                       'total': uw(nd['total']), 'pct': f'{100 * nd["total"] / tot:5.1f}',
                                       'bar': bar(nd['total'])})

  def walk(nd, pre, d):
    kids = nd.get('children', [])
    if d >= depth or not kids:
      return
    shown, rest = (kids[:top], kids[top:]) if top else (kids, [])
    if order == 'name':
      shown = sorted(shown, key=_natural)
    if rest:
      shown = shown + [{'name': f'(others, {len(rest)})', 'cell': '',
                        **{p: sum(c[p] for c in rest) for p in PARTS + ('total',)}}]
    for i, c in enumerate(shown):
      end = i == len(shown) - 1
      lines.append(row(c, pre + ('└─ ' if end else '├─ '), f"{c['name']}  {c['cell']}".rstrip()))
      walk(c, pre + ('   ' if end else '│  '), d + 1)
  lines.append(row(doc['tree'], '', doc['tree']['name']))
  walk(doc['tree'], '', 0)
  lines.append(setTmplt(MSG['tree_groups'], {}))
  for g, v in doc['groups'].items():
    lines.append(row({**v, 'name': g}, '  ', g))
  return '\n'.join(lines)


def html(doc):
  """The interactive icicle chart (lib/tp_power_tree.html filled with the tree as JSON)."""
  import json
  tmpl = (lib_dir / 'tp_power_tree.html').read_text()
  title = f"{doc['tree']['name']}: power by block, {doc['tree']['total'] / doc['per_ps'] * 1e3:.1f} uW"
  return setTmplt(tmpl, {'title': title, 'data': json.dumps(doc)})


def main():
  ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  ap.add_argument('tree', help='out/tp/<cell>/power_tree.yaml')
  ap.add_argument('--depth', type=int, default=2)
  ap.add_argument('--top', type=int, default=8, help='largest children shown per node; the rest summed; 0 = all')
  ap.add_argument('--order', choices=('power', 'name'), default='power', help='children largest first, or by name')
  a = ap.parse_args()
  print(show(yaml.safe_load(Path(a.tree).read_text()), a.depth, a.top, a.order))


if __name__ == '__main__':
  main()
