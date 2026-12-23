"""Load ratio of nets of a transistor-level cell, from its xschem SPICE netlist (~/.claude/CLAUDE.md "Design decisions
and buffering", rule 3: load capacitance / input capacitance of the inverter driving the net, at most 4).

Usage (CarrySave root): vy tools/load_ratio.py [-c tools/load_ratio.yaml] [--netlist FILE] [--nets 'O0_[19:0]' ...]
Settings and texts: tools/load_ratio.yaml.

- Load: the gate area W*L*m of every MOS whose gate the net reaches, through the whole hierarchy (in the driving cell
  too, e.g. the QN inverter on QP inside S2DIFF_1X2). MOS drains/sources on the net outside the driving stage are
  counted separately ("diffusion"): pass-gate paths, whose load a gate count does not see.
- Driver: the gate area of the MOS whose drain or source is on the net, inside the instance that drives it (the
  driving inverter's input), found by following the instance pins marked *.opin down to MOS devices.
- Scale: fF per unit of gate area from cells characterized in SimLib PowerConfig/_cell_capacitances.yml
  (input_capacitances_f), the first of `calibrate`; the others are printed as a check.
"""
import argparse
import re
import sys
from functools import lru_cache
from pathlib import Path
from string import Template

import yaml

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)


def parse(path):
  """{subckt: {'ports': [...], 'out': set, 'elems': [(kind, name, nodes, cell_or_model, params)]}}; top = ''."""
  lines, cur = [], None
  for raw in Path(path).read_text().splitlines():
    if raw.startswith('+') and lines:
      lines[-1] += ' ' + raw[1:]
    elif raw.startswith('*+') and lines and lines[-1].startswith('*.'):
      lines[-1] += ' ' + raw[2:]
    else:
      lines.append(raw)
  subs = {'': {'ports': [], 'out': set(), 'elems': []}}
  cur, pend = '', None
  for ln in lines:
    t = ln.split()
    if not t:
      continue
    if t[0].lower() == '.subckt':
      cur = t[1]; subs[cur] = {'ports': t[2:], 'out': set(), 'elems': []}; continue
    if t[0].lower() == '.ends':
      cur = ''; continue
    if t[0] == '*.opin':
      subs[cur]['out'].update(n for x in t[1:] for n in x.split(',')); continue
    if t[0].startswith('*') or t[0].startswith('.'):
      continue
    pos = [x for x in t[1:] if '=' not in x]
    prm = dict(x.split('=', 1) for x in t[1:] if '=' in x)
    subs[cur]['elems'].append((t[0], pos[:-1], pos[-1], prm))
  return subs


def expand(spec):
  """'O0_[19:0]' -> ['O0_[19]', ..., 'O0_[0]']; a plain name stays."""
  m = re.fullmatch(r'(.*)\[(\d+):(\d+)\]', spec)
  if not m:
    return [spec]
  a, b = int(m.group(2)), int(m.group(3))
  return [f'{m.group(1)}[{i}]' for i in (range(a, b - 1, -1) if a >= b else range(a, b + 1))]


def main():
  ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
  ap.add_argument('-c', '--config', default='tools/load_ratio.yaml')
  ap.add_argument('--netlist')
  ap.add_argument('--nets', nargs='*')
  a = ap.parse_args()
  C = yaml.safe_load(open(a.config)); T = C['text']
  netlist = a.netlist or C['netlist']; specs = a.nets or C['nets']
  S = parse(netlist); MOS = set(C['mos_models']); SUP = set(C['supplies'])
  ev = lambda e: float(eval(str(e).strip("'"), {}, dict(C['params'])))
  area = lambda p: ev(p.get('W', 1)) * ev(p.get('L', 1)) * ev(p.get('m', 1))

  @lru_cache(maxsize=None)
  def load(sub, net):
    """(gate area, diffusion contacts) of everything inside `sub` on its local net `net`."""
    g = d = 0.0
    for name, nodes, cell, prm in S[sub]['elems']:
      if cell in MOS:
        dr, gt, sr = nodes[0], nodes[1], nodes[2]
        g += area(prm) if gt == net else 0.0
        d += (dr == net) + (sr == net)
      elif cell in S:
        for i, n in enumerate(nodes):
          if n == net:
            cg, cd = load(cell, S[cell]['ports'][i]); g += cg; d += cd
    return g, d

  @lru_cache(maxsize=None)
  def driver(sub, net):
    """(gate area of the MOS with drain/source on `net`, their diffusion count, stage path) inside the driver."""
    g = d = 0.0; path = None
    for name, nodes, cell, prm in S[sub]['elems']:
      if cell in MOS and net in (nodes[0], nodes[2]):
        g += area(prm); d += (nodes[0] == net) + (nodes[2] == net); path = path or f'{sub}'
      elif cell in S:
        for i, n in enumerate(nodes):
          p = S[cell]['ports'][i]
          if n == net and (p in S[cell]['out'] or not S[cell]['out']):   # transistor arrays mark no directions
            cg, cd, cp = driver(cell, p)
            if cg:
              g += cg; d += cd; path = path or (cp if cell == cp else f'{cell}/{cp}')
    return g, d, path

  caps = yaml.safe_load(open(C['cell_caps']))
  cal = []
  for k in C['calibrate']:
    f = (caps.get(k['model']) or {}).get('input_capacitances_f', {}).get(k['pin'])
    u = load(k['cell'], k['pin'])[0] if k['cell'] in S else 0
    if f and u:
      cal.append((k, f, u))
  if not cal:
    sys.exit('no calibration cell found in the netlist with a characterized pin')
  k0, f0, u0 = cal[0]; per = f0 / u0
  print(setTmplt(T['head'], dict(limit=C['limit'], netlist=netlist, scale=f'{per * 1e15:.5f}', cal_cell=k0['cell'],
                                 cal_pin=k0['pin'], cal_f=f'{f0 * 1e15:.4f}', cal_units=f'{u0:g}')), end='')
  for k, f, u in cal[1:]:
    print(setTmplt(T['cal_check'], dict(cell=k['cell'], pin=k['pin'], char=f'{f * 1e15:.4f}', units=f'{u:g}',
                                        pred=f'{u * per * 1e15:.4f}', err=f'{(u * per / f - 1) * 100:+.1f}')))
  print(T['table_head'], end='')
  over, over_w, w = [], [], C['wiring_f']
  for spec in specs:
    for net in expand(spec):
      top = S['']['elems']; parts = []; g = d = 0.0; dg = dd = 0.0; stage = '-'
      for name, nodes, cell, prm in top:
        if cell not in S:
          continue
        for i, n in enumerate(nodes):
          if n != net or n in SUP:
            continue
          p = S[cell]['ports'][i]; cg, cd = load(cell, p)
          if p in S[cell]['out']:
            xg, xd, xp = driver(cell, p)
            if xg:
              dg += xg; dd += xd; stage = f'{name}:{xp}'
          g += cg; d += cd
          parts.append(f'{name}.{p} {cg * per * 1e15:.2f}')
      if not dg:
        print(f'{net}: no driving stage found'); continue
      L, D = g * per, dg * per; r, rw = L / D, (L + w) / D
      over += [net] if r > C['limit'] else []; over_w += [net] if rw > C['limit'] else []
      print(setTmplt(T['row'], dict(net=f'{net:<15}', load=f'{L * 1e15:8.2f}', loadw=f'{(L + w) * 1e15:9.2f}',
                                    drv=f'{D * 1e15:9.2f}', stage=f'{stage:<36}', ratio=f'{r:6.2f}',
                                    ratiow=f'{rw:9.2f}', diff=f'{d - dd:9.0f}', parts=', '.join(parts))))
  print(T['diff_note'], end='')
  print(setTmplt(T['over'], dict(limit=C['limit'], nets=', '.join(over))) if over else
        setTmplt(T['none_over'], dict(limit=C['limit'], wiring=f'{w * 1e15:g}', nets=', '.join(over_w) or 'none')))


if __name__ == '__main__':
  main()
