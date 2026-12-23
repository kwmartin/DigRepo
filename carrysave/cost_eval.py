"""Approximate delay and area of the multiplier designs from high-level block metrics
(docs/designs/lut_multiplier.md, section 6).

  cost_metrics.yaml : delay and area of each block (placeholders until technology data)
  cost_designs.yaml : each design as phases / stages / blocks
  cost_report.yaml  : text of the report
Output: the report on the console and in out/cost_report.md.

Change a metric or a design in the YAML and rerun:
  vy cost_eval.py                     # defaults
  vy cost_eval.py -m other_metrics.yaml -o out/other.md
For scripts and optimizers: evaluate(metrics, designs) returns the numbers.

A design is either hand-written (`phases`, section 6.4) or generated from the models by
cost_gen.py (`graph`: recorded blocks with their inputs, section 6.9).
"""
import os
import math
import argparse
from pathlib import Path
from string import Template
import yaml

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
clog2 = lambda w: math.ceil(math.log2(w)) if w > 1 else 0


def rdYml(fn):
  with open(fn) as f:
    return yaml.safe_load(f)


def blkDelay(blocks, name, w=1):
  b = blocks[name]
  return b.get('d0', 0) + b.get('d_bit', 0)*w + b.get('d_log', 0)*clog2(w)


def blkArea(blocks, name, w=1):
  b = blocks[name]
  return b.get('a0', 0) + b.get('a_bit', 0)*w + b.get('a_nlog', 0)*w*clog2(w)


def entryDelay(blocks, e):
  return e.get('d', 1) * blkDelay(blocks, e['blk'], e.get('w', 1))


def entryArea(blocks, e):
  return e.get('n', 1) * blkArea(blocks, e['blk'], e.get('w', 1))


def phaseCost(blocks, ph):
  """(critical-path delay, area) of one phase: stages in series, blocks of a stage in parallel."""
  dly = sum(max(entryDelay(blocks, e) for e in st) for st in ph['stages'])
  area = sum(entryArea(blocks, e) for st in ph['stages'] for e in st)
  area += sum(entryArea(blocks, e) for e in ph.get('extra', []))
  return dly, area


ZERO = ('join',)          # recorded wiring nodes: no delay, no area
AREA_ONLY = ('tbl',)      # storage: area, no delay


def nodeDelay(blocks, n):
  return 0 if n['blk'] in ZERO + AREA_ONLY else blkDelay(blocks, n['blk'], n['w'])


def nodeArea(blocks, n):
  return 0 if n['blk'] in ZERO else blkArea(blocks, n['blk'], n['w'])


def graphTiming(blocks, nodes, clocked):
  """Arrival time and critical predecessor of every node (nodes in topological order).
  Clocked: inputs from another step come from a register (arrival 0)."""
  byid = {n['id']: n for n in nodes}
  arr, pred = {}, {}
  for n in nodes:
    ins = [i for i in n['ins'] if not clocked or byid[i]['step'] == n['step']]
    t0, p = max(((arr[i], i) for i in ins), default=(0, None))
    arr[n['id']] = t0 + nodeDelay(blocks, n)
    pred[n['id']] = p
  return arr, pred


def critPath(nodes, arr, pred, ids=None):
  byid = {n['id']: n for n in nodes}
  ids = ids if ids is not None else list(arr)
  i = max(ids, key=lambda k: arr[k]) if ids else None
  path = []
  while i is not None:
    n = byid[i]
    if n['blk'] not in ZERO:
      path.append(f"{n['blk']}({n['w']})")
    i = pred[i]
  return ' -> '.join(reversed(path))


def graphCost(metrics, d):
  """(latency, period, area, path) of a recorded design."""
  blocks = metrics['blocks']
  nodes = d['graph']
  arr, pred = graphTiming(blocks, nodes, d.get('clocked'))
  if not d.get('clocked'):
    return max(arr.values()), None, sum(nodeArea(blocks, n) for n in nodes), critPath(nodes, arr, pred)
  steps = list(dict.fromkeys(n['step'] for n in nodes if n['blk'] not in AREA_ONLY))
  sidx = {s: k for k, s in enumerate(steps)}
  mc = d.get('multicycle', {}) or {}
  sdel = {s: max([arr[n['id']] for n in nodes if n['step'] == s], default=0) for s in steps}
  period = max(sdel[s]/mc.get(s, 1) for s in steps) + blkDelay(blocks, 'reg')
  lat = sum(mc.get(s, 1) for s in steps) * period
  # hardware shared between steps: per block type, the largest area any step needs
  per = {}
  for n in nodes:
    if n['blk'] in AREA_ONLY:
      continue
    k = (n['step'], n['blk'])
    per[k] = per.get(k, 0) + nodeArea(blocks, n)
  area = sum(max(v for (s, b), v in per.items() if b == blk) for blk in {b for _, b in per})
  area += sum(nodeArea(blocks, n) for n in nodes if n['blk'] in AREA_ONLY)
  # registers: the values crossing each step boundary; the widest boundary sets the count
  last = {}
  for n in nodes:
    for i in n['ins']:
      last[i] = max(last.get(i, 0), sidx[n['step']])
  byid = {n['id']: n for n in nodes}
  bits = max([sum(byid[i]['ow'] for i, l in last.items() if sidx[byid[i]['step']] <= k < l)
              for k in range(len(steps) - 1)], default=0)
  area += blkArea(blocks, 'reg', bits) + blkArea(blocks, 'ctrl')
  worst = max(steps, key=lambda s: sdel[s]/mc.get(s, 1))
  path = critPath(nodes, arr, pred, [n['id'] for n in nodes if n['step'] == worst])
  return lat, period, area, f'step {worst}: {path}; {bits} register bits'


def evalDesign(metrics, d):
  blocks = metrics['blocks']
  if 'graph' in d:
    lat, period, area, path = graphCost(metrics, d)
    sdel = sarea = 0
    if d.get('setup_graph'):
      sg = d['setup_graph']
      sarr, _ = graphTiming(blocks, sg, False)
      sdel, sarea = max(sarr.values(), default=0), sum(nodeArea(blocks, n) for n in sg)
    if metrics['options'].get('include_setup_area'):
      area += sarea
    return dict(name=d['name'], source=d.get('source', ''), err=d.get('err'), lat=lat,
                per=period, area=area, at=area*lat, sdel=sdel, sarea=sarea, path=path)
  costs = [phaseCost(blocks, ph) for ph in d['phases']]
  area = sum(a for _, a in costs)
  if d.get('clocked'):
    perCycle = [dl/ph['cycles'] if ph.get('multicycle') else dl for (dl, _), ph in zip(costs, d['phases'])]
    period = max(perCycle) + blkDelay(blocks, 'reg')
    cycles = sum(ph['cycles'] for ph in d['phases'])
    lat = cycles*period
  else:
    assert all(ph['cycles'] == 1 for ph in d['phases']), f"Error: {d['name']}: combinational phases must have cycles 1"
    period = None
    lat = sum(dl for dl, _ in costs)
  sdel, sarea = phaseCost(blocks, d['setup']) if 'setup' in d else (0, 0)
  if metrics['options'].get('include_setup_area'):
    area += sarea
  return dict(name=d['name'], source=d.get('source', ''), err=d.get('err'),
              lat=lat, per=period, area=area, at=area*lat, sdel=sdel, sarea=sarea, path=None)


def evaluate(metrics, designs):
  """List of result dicts, one per design, with relative columns against the baseline."""
  res = [evalDesign(metrics, d) for d in designs['designs']]
  bl = metrics['options'].get('baseline')
  base = next((r for r in res if r['name'] == bl), res[0])
  for r in res:
    r['latr'] = r['lat']/base['lat']
    r['arear'] = r['area']/base['area']
    r['atr'] = r['at']/base['at']
  return res, base['name']


def report(res, baseline, txt, files):
  f1 = lambda x: f'{x:.1f}'
  f2 = lambda x: f'{x:.2f}'
  rows = []
  for r in res:
    rows.append(setTmplt(txt['row'], dict(
      name=r['name'], err=f"{100*r['err']:.1f} %" if r['err'] else '0',
      lat=f1(r['lat']), per=f1(r['per']) if r['per'] else '-', area=f1(r['area']),
      at=f'{r["at"]:.0f}', latr=f2(r['latr']), arear=f2(r['arear']), atr=f2(r['atr']),
      sdel=f1(r['sdel']) if r['sdel'] else '-', sarea=f1(r['sarea']) if r['sarea'] else '-')))
  order = ', '.join(r['name'] for r in sorted(res, key=lambda r: r['at']))
  parts = [f"# {txt['title']}", setTmplt(txt['intro'], dict(baseline=baseline, **files)).rstrip(),
           txt['header'].rstrip() + '\n' + '\n'.join(rows), setTmplt(txt['ranking'], dict(order=order))]
  paths = [setTmplt(txt['path'], dict(name=r['name'], path=r['path'])) for r in res if r['path']]
  if paths:
    parts += [txt['paths_title'], '\n'.join(paths)]
  return '\n\n'.join(parts) + '\n'


def main():
  ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
  ap.add_argument('-m', '--metrics', default='cost_metrics.yaml')
  ap.add_argument('-d', '--designs', default='cost_designs.yaml')
  ap.add_argument('-r', '--report', default='cost_report.yaml')
  ap.add_argument('-o', '--out', default='out/cost_report.md')
  a = ap.parse_args()
  metrics, designs, txt = rdYml(a.metrics), rdYml(a.designs), rdYml(a.report)
  res, baseline = evaluate(metrics, designs)
  md = report(res, baseline, txt, dict(metrics=a.metrics, designs=a.designs))
  Path(a.out).parent.mkdir(parents=True, exist_ok=True)
  Path(a.out).write_text(md)
  print(md)
  print(f'written to {a.out}')


if __name__ == '__main__':
  main()
