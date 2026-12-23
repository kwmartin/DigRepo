#!/usr/bin/env python3
"""Characterization of the Generate-Propagate Adders CLA1 ... CLA24 (docs/designs/adders.md).

  vy cla_char.py --step 1     # read the netlists; check instance counts against the .sch
  vy cla_char.py --step 2     # leaf logic (devices, Verilog, gate_table); CLA bit model vs A+B+CI
  vy cla_char.py --step 3     # complexity (cells, transistors, width) and logic depth
  vy cla_char.py --step 4     # gate arcs (load-interpolated, rise/fall); DLY1 vs sta_margin.py
  vy cla_char.py --step 5     # flat and hierarchical STA (rise/fall and DLY1); hier = flat
  vy cla_char.py --step 6     # SPICE (ngspice, in the scratchpad) vs STA on CLA8; step 7: CLA24
  vy cla_char.py --step 8     # leakage over random operands (gate_table leakage_nW)
  vy cla_char.py --step 9     # energy per addition (event-driven); SPICE check on CLA8 (background)
  vy cla_char.py --step 10    # generator (lib/cla_gen.py): rebuild check, any width, split sweep, cost fit

Settings and report text: cla_char.yaml. Run from the project root.
"""
import argparse
import itertools
import json
import random
import re
import statistics
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from string import Template

import yaml

sys.path.insert(0, str(Path.cwd() / 'lib'))
import cla_model as cm                                  # noqa: E402
import cell_logic as cl                                 # noqa: E402
import cell_models as cmod                              # noqa: E402
import cla_sta as sta                                   # noqa: E402
import cla_energy as ce                                 # noqa: E402
from TwosCmpltLib import TwoCmplt                       # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
Loader = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)


def rdYml(fn):
  with open(Path(fn).expanduser()) as f:
    return yaml.load(f, Loader=Loader)


def gate_names(cfg):
  return set(rdYml(cfg['gate_table'])['gates'])


def step1(cfg):
  """Read the netlists, compare cells defined twice, compare instance counts with .sch."""
  R = cfg['report']
  gates = gate_names(cfg)
  cells, tops, diffs = cm.load_netlists(cfg['netlists'])
  is_leaf = lambda n: n in gates
  hier = [n for n in cells if not is_leaf(n) and cells[n].insts]
  ndev = [n for n in cells if not is_leaf(n) and not cells[n].insts]
  out = [setTmplt(R['step1_head'], dict(ref=cfg['netlists'][0], ncells=len(cells),
                                        nleaf=sum(map(is_leaf, cells)), nhier=len(hier),
                                        ndev=len(ndev))).rstrip()]
  ok = True
  for name in cfg['cells']:
    c = cells[name]
    ch = c.children()
    if c.sch and Path(c.sch).is_file():
      sch_ok = cm.sch_children(c.sch) == ch
      sch = 'same' if sch_ok else f'DIFFERENT {dict(cm.sch_children(c.sch))}'
    else:
      sch_ok, sch = False, 'no .sch found'
    ok &= sch_ok
    missing = [k for k in ch if k not in cells]
    ok &= not missing
    insts = ', '.join(f'{n} {k}' for k, n in sorted(ch.items()))
    if missing:
      insts += f'  MISSING {missing}'
    out.append(setTmplt(R['step1_cell'], dict(cell=name, insts=insts, sch=sch)))
  relevant = set()
  for name in cfg['cells']:
    relevant |= set(cm.hier_cells(cells, name, is_leaf))
  for name, other, what in diffs:
    out.append(setTmplt(R['step1_diff'], dict(cell=name, other=other, what=what)))
    if name in relevant:
      ok = False                  # a CLA cell itself differs between netlists
  out.append(setTmplt(R['step1_tail'], dict(verdict='PASS' if ok else 'FAIL')))
  return '\n'.join(out), ok


def width(ports):
  """Bits of a CLA from its ports, and its A, B, S pin lists (LSB first)."""
  if 'A' in ports:
    return 1, ['A'], ['B'], ['S']
  n = sum(p.startswith('A[') for p in ports)
  return n, cm.bus('A', n), cm.bus('B', n), cm.bus('S', n)


def expr(tt, ins, out):
  """Sum of products of an output, for the report."""
  rows = [r for r, o in tt.items() if o[out] == 1]
  if len(rows) == 2 ** len(ins) - 1 and len(ins) > 1:
    zero = next(r for r in tt if tt[r][out] == 0)
    return '~(' + '&'.join(p if b else '~' + p for p, b in zip(ins, zero)) + ')'
  return ' | '.join('&'.join(p if b else '~' + p for p, b in zip(ins, r)) for r in rows) or '0'


def leaf_logic(cfg, cells, gates_tab, used):
  """Truth tables of the leaf cells used, from the devices; checked against Verilog and
  gate_table. Returns (logic for simulate, report lines, ok)."""
  R, sup = cfg['report_step2'], cfg['supplies']
  logic, lines, ok = {}, [], True
  for name in sorted(used):
    c = cells[name]
    ins, outs = cl.signal_pins(c, sup)
    tdev = cl.from_devices(cells, name, sup)
    dev_ok = all(v in (0, 1) for o in tdev.values() for v in o.values())
    tver, note = cl.from_verilog(c, sup, cfg['verilog'], cfg['step2']['workdir'])
    tgt = cl.from_gates(gates_tab[name], ins, outs)
    bad_v = cl.compare(tdev, tver, ins) if tver else None
    bad_g = cl.compare(tdev, tgt, ins)
    ver = 'n/a: ' + note if tver is None else ('= devices' if not bad_v else f'DIFFERS {bad_v[:2]}')
    gt = (f'= devices ({len(tgt)}/{2 ** len(ins)} rows)' if not bad_g else f'DIFFERS {bad_g[:2]}')
    ok &= dev_ok and tver is not None and not bad_v and not bad_g
    fn = '; '.join(f'{o} = {expr(tdev, ins, o)}' for o in outs) if dev_ok else f'X/Z in {tdev}'
    lines.append(setTmplt(R['leaf'], dict(cell=name, fn=fn, dev='OK' if dev_ok else 'X/Z', ver=ver,
                                          gt=gt, note=f'  [{note}]' if tver and note else '')))
    logic[name] = (ins, outs, {o: cm.minterm_fn(tdev, ins, o) for o in outs})
  return logic, lines, ok


def check_cla(cfg, cells, name, logic, is_leaf):
  """Simulate one CLA on all or random vectors; compare with TwoCmplt arithmetic."""
  s2 = cfg['step2']
  flat = cm.flatten(cells, name, is_leaf, cfg['supplies'])
  n, A, B, S = width(flat['ports'])
  nin = 2 * n + 1
  if nin <= s2['exhaustive_max_inputs']:
    vecs = [(v & (2 ** n - 1), (v >> n) & (2 ** n - 1), v >> (2 * n)) for v in range(2 ** nin)]
    how = 'all'
  else:
    rnd = random.Random(s2['seed'])
    vecs = [(rnd.getrandbits(n), rnd.getrandbits(n), rnd.getrandbits(1)) for _ in range(s2['random_vectors'])]
    vecs += [(2 ** n - 1, 0, 1), (2 ** n - 1, 0, 0), (2 ** n - 1, 1, 0)]  # the longest carry
    how = f'random, seed {s2["seed"]}, + full carry chains'
  nv = len(vecs)
  mask = (1 << nv) - 1
  inputs = dict(zip(A, cm.pack([a for a, _, _ in vecs], n)))
  inputs.update(zip(B, cm.pack([b for _, b, _ in vecs], n)))
  inputs['CI'] = cm.pack([c for _, _, c in vecs], 1)[0]
  val = cm.simulate(flat, logic, inputs, mask)
  s = cm.unpack([val[p] for p in S], nv)
  co, g, p = (cm.unpack([val[x]], nv) for x in ('CO', 'G', 'P'))
  bad = {'sco': 0, 'g': 0, 'p': 0}
  U = lambda x: TwoCmplt(x, n + 1, signed=False)
  for k, (a, b, c) in enumerate(vecs):
    ref = int(U(a) + U(b) + U(c))                  # n+1 bits: S and CO
    bad['sco'] += (s[k] | co[k] << n) != ref
    bad['g'] += g[k] != (int(U(a) + U(b)) >> n)     # block generates: carry out with CI = 0
    bad['p'] += p[k] != int((a | b) == 2 ** n - 1)  # every bit propagates or generates
  res = {k: 'OK' if v == 0 else f'{v} WRONG' for k, v in bad.items()}
  line = setTmplt(cfg['report_step2']['cla'], dict(cell=name, nvec=nv, how=how, **res))
  return line, not any(bad.values())


def step2(cfg):
  gates_tab = rdYml(cfg['gate_table'])['gates']
  is_leaf = lambda n: n in gates_tab
  cells, _, _ = cm.load_netlists(cfg['netlists'])
  used = {c for name in cfg['cells'] for _, c, _ in cm.flatten(cells, name, is_leaf, cfg['supplies'])['gates']}
  logic, lines, ok = leaf_logic(cfg, cells, gates_tab, used)
  out = [cfg['report_step2']['head']] + lines
  for name in cfg['cells']:
    line, good = check_cla(cfg, cells, name, logic, is_leaf)
    out.append(line)
    ok &= good
  out.append(setTmplt(cfg['report_step2']['tail'], dict(verdict='PASS' if ok else 'FAIL')))
  return '\n'.join(out), ok


def step3(cfg):
  """Complexity (recursive, checked against a flat count) and logic depth of each CLA."""
  R, sup, prm = cfg['report_step3'], cfg['supplies'], cfg['size_params']
  gates_tab = rdYml(cfg['gate_table'])['gates']
  is_leaf = lambda n: n in gates_tab
  cells, _, _ = cm.load_netlists(cfg['netlists'])
  flats = {n: cm.flatten(cells, n, is_leaf, sup) for n in cfg['cells']}
  used = sorted({c for f in flats.values() for _, c, _ in f['gates']})
  info, tts, out, ok = {}, {}, [R['head'].rstrip()], True
  for name in used:
    info[name] = li = cm.leaf_stats(cells, name, prm, sup)
    ins, outs = cl.signal_pins(cells[name], sup)
    tts[name] = (ins, outs, cl.from_devices(cells, name, sup))
    gw = {p: float(w) for p, w in gates_tab[name]['widths'].items()}
    same = all(abs(li['pin_width'][p] - gw[p]) < 1e-9 for p in gw)
    ok &= same
    out.append(setTmplt(R['leaf'], dict(cell=name, devices=li['devices'], units=li['units'],
                                        width=f"{li['width']:g}",
                                        pins={p: f'{w:g}' for p, w in li['pin_width'].items()},
                                        gt='same' if same else f'DIFFERENT {gw}')))
  memo, res = {}, {}
  for name in cfg['cells']:
    c = cm.complexity(cells, name, is_leaf, info, memo)
    flat = flats[name]
    fl = Counter(cell for _, cell, _ in flat['gates'])
    fdev = sum(info[cell]['devices'] for _, cell, _ in flat['gates'])
    fsame = fl == c['leaves'] and fdev == c['devices']
    ok &= fsame
    n, _, _, S = width(flat['ports'])
    d, _ = cm.logic_depth(flat, tts)
    dc = cm.depth_from(flat, tts, 'CI')
    sbit = max(S, key=lambda s: (d[s], S.index(s)))
    res[name] = dict(n=n, leaves=dict(c['leaves']), devices=c['devices'], units=c['units'],
                     width=c['width'], depth={'S': d[sbit], 'S_bit': sbit, 'CO': d['CO'], 'G': d['G'],
                                              'P': d['P'], 'CI_to_S': max(dc[s] for s in S),
                                              'CI_to_CO': dc['CO']})
    out.append(setTmplt(R['cla'], dict(
      cell=name, devices=c['devices'], units=c['units'], width=f"{c['width']:g}",
      leaves=', '.join(f'{k} {v}' for k, v in sorted(c['leaves'].items())),
      ds=d[sbit], sbit=sbit, dco=d['CO'], dg=d['G'], dp=d['P'],
      dcs=res[name]['depth']['CI_to_S'], dcc=dc['CO'], flat='same' if fsame else 'DIFFERENT')))
  out.append(setTmplt(R['tail'], dict(verdict='PASS' if ok else 'FAIL')))
  return '\n'.join(out), ok, res


def leaves_used(cfg, cells, is_leaf):
  return sorted({c for n in cfg['cells'] for _, c, _ in cm.flatten(cells, n, is_leaf, cfg['supplies'])['gates']})


def step4(cfg):
  """Arcs of every leaf used; DLY1 (load 54, worst edge) checked against sta_margin.py."""
  R, s4 = cfg['report_step4'], cfg['step4']
  table = rdYml(cfg['gate_table'])
  is_leaf = lambda n: n in table['gates']
  cells, _, _ = cm.load_netlists(cfg['netlists'])
  used = leaves_used(cfg, cells, is_leaf)
  gates = cmod.load_gates(table, used)
  code = setTmplt(s4['ref_script'], dict(idx=s4['dly1_index'], cells=repr(used)))
  r = subprocess.run([sys.executable, '-c', code], cwd=s4['simlib'], capture_output=True, text=True)
  if r.returncode:
    raise SystemExit('sta_margin reference failed: ' + r.stderr.strip()[-400:])
  ref = json.loads(r.stdout.strip().splitlines()[-1])
  out, ok, res = [setTmplt(R['head'], dict(load=s4['show_load']))], True, {}
  for name in used:
    g = gates[name]
    arcs, res[name] = [], {}
    for (i, ie, o, oe) in sorted(g.curves):
      d = g.delay(i, ie, o, oe, s4['show_load'])
      arcs.append(f'{i}>{o} {ie}{oe} {d:.2f}')
      res[name][f'{i}>{o} {ie}{oe}'] = {'load_widths': g.loads,
                                        'dly_ps': [max(c[k] for c in g.curves[(i, ie, o, oe)])
                                                   for k in range(len(g.loads))],
                                        'unate': g.unate(i, o)}
    mine = {f'{i}>{o}': g.dly1(i, o, s4['dly1_index']) for i in g.ins for o in g.outs if g.dly1(i, o) is not None}
    same = mine.keys() == ref[name].keys() and all(abs(mine[k] - ref[name][k]) <= s4['tol_ps'] for k in mine)
    ok &= same
    mono = [k for k, cs in g.curves.items() for c in cs if any(b < a for a, b in zip(c, c[1:]))]
    out.append(setTmplt(R['leaf'], dict(cell=name, arcs=', '.join(arcs),
                                        dly1='same' if same else f'DIFFERENT mine {mine} ref {ref[name]}',
                                        mono=f'  NON-MONOTONIC in load: {mono}' if mono else '')))
  out.append(setTmplt(R['tail'], dict(verdict='PASS' if ok else 'FAIL')))
  return '\n'.join(out), ok, res


def step5(cfg):
  """Flat and hierarchical STA of each CLA; hierarchical must equal flat."""
  R, s5, sup = cfg['report_step5'], cfg['step5'], cfg['supplies']
  table = rdYml(cfg['gate_table'])
  is_leaf = lambda n: n in table['gates']
  cells, _, _ = cm.load_netlists(cfg['netlists'])
  gates = cmod.load_gates(table, leaves_used(cfg, cells, is_leaf))
  ext, tol = float(s5['out_load_width']), s5['tol_ps']
  rnd = random.Random(s5['seed'])
  out = [setTmplt(R['head'], dict(ext=f'{ext:g}', nrand=s5['random_cases'])).rstrip()]
  ok, res, paths = True, {}, []
  mds = {m: sta.Mode(gates, m) for m in ('rf', 'dly1')}
  calf = Path(cfg['spice']['calibration'])
  if calf.is_file():               # step 6's calibration: reported, not checked here
    scale = {tuple(k.split()): v['factor'] for k, v in rdYml(calf)['factors'].items()}
    hcal = sta.Hier(cells, sta.Mode(gates, 'rf', scale), sup)
  else:
    hcal = None
  hiers = {m: sta.Hier(cells, md, sup) for m, md in mds.items()}
  for name in cfg['cells']:
    flat = cm.flatten(cells, name, is_leaf, sup)
    pins_in = [q for q in flat['ports'] if flat['dirs'][q] == 'in']
    pins_out = [q for q in flat['ports'] if flat['dirs'][q] == 'out']
    r, same = {}, True
    for m, md in mds.items():
      cases = [[(q, e, 0.0) for q in pins_in for e in md.edges]]
      cases += [[(q, e, rnd.uniform(0, s5['random_max_ps'])) for q in pins_in for e in md.edges]
                for _ in range(s5['random_cases'])]
      top = hiers[m].top(name, ext)
      for k, case in enumerate(cases):
        farr, pred = sta.flat_sta(flat, md, case, ext)
        fo = {(q, e): farr[(q, e)] for q in pins_out for e in md.edges if (q, e) in farr}
        ho = sta.apply_model(top, case)
        same &= fo.keys() == ho.keys() and all(abs(fo[x] - ho[x]) <= tol for x in fo)
        if k == 0:
          r[m] = (fo, farr, pred, top)
    ok &= same
    fo, farr, pred, top = r['rf']
    worst = max(fo, key=fo.get)
    best_of = lambda q, o: max((v for (p, e), v in o.items() if p == q), default=None)
    ci = {k: d for e in ('r', 'f') for k, d in top.get(('CI', e), {}).items()}
    S = width(flat['ports'])[3]
    cis = max(d for (q, _), d in ci.items() if q in S)
    cic = max(d for (q, _), d in ci.items() if q == 'CO')
    cisl = fo[worst] - max(ci.values())
    dfo = r['dly1'][0]
    if hcal:
      zero = [(q, e, 0.0) for q in pins_in for e in ('r', 'f')]
      co_ = sta.apply_model(hcal.top(name, ext), zero)
      cw = max(co_, key=co_.get)
      ccal = {'worst': {'pin': cw[0], 'edge': cw[1], 'ps': round(co_[cw], 3)},
              'CO_ps': round(best_of('CO', co_), 3)}
      cal_txt = f"{cw[0]} {cw[1]} {co_[cw]:.2f}, CO {best_of('CO', co_):.2f}"
    else:
      ccal, cal_txt = None, 'none (run step 6)'
    dworst = max(dfo, key=dfo.get)
    res[name] = {'worst': {'pin': worst[0], 'edge': worst[1], 'ps': round(fo[worst], 3)},
                 'CO_ps': round(best_of('CO', fo), 3), 'G_ps': round(best_of('G', fo), 3),
                 'P_ps': round(best_of('P', fo), 3),
                 'dly1_worst': {'pin': dworst[0], 'ps': round(dfo[dworst], 3)},
                 'CI_to_S_ps': round(cis, 3), 'CI_to_CO_ps': round(cic, 3), 'CI_slack_ps': round(cisl, 3),
                 'out_arrivals_ps': {f'{q} {e}': round(v, 3) for (q, e), v in sorted(fo.items())},
                 'calibrated': ccal}
    out.append(setTmplt(R['cla'], dict(
      cell=name, wo=worst[0], we=worst[1], wt=f'{fo[worst]:.2f}', co=f"{best_of('CO', fo):.2f}",
      g=f"{best_of('G', fo):.2f}", p=f"{best_of('P', fo):.2f}", dw=f'{dfo[dworst]:.2f}', dwo=dworst[0],
      cis=f'{cis:.2f}', cic=f'{cic:.2f}', cisl=f'{cisl:.2f}', same='yes' if same else 'NO',
      nm=hiers['rf'].nmodels[name], cal=cal_txt)))
    if name in s5['trace_cells']:
      tr = sta.trace(pred, farr, worst)
      res[name]['critical_path'] = [dict(gate=g, cell=c, pin=f'{pp} {ie}', out=f'{o} {oe}', d=round(d, 3),
                                         t=round(tt, 3)) for g, c, pp, ie, o, oe, d, tt in tr]
      paths.append(setTmplt(R['path_head'], dict(cell=name, wo=worst[0], we=worst[1], wt=f'{fo[worst]:.2f}')))
      paths += [setTmplt(R['path_row'], dict(t=f'{tt:7.2f}', d=f'{d:5.2f}', gate=g, cell=c, pin=pp, ie=ie,
                                             out=o, oe=oe)) for g, c, pp, ie, o, oe, d, tt in tr]
  out += paths
  out.append(setTmplt(R['tail'], dict(verdict='PASS' if ok else 'FAIL')))
  return '\n'.join(out), ok, res


def spice_node(pin):
  """A[7] -> a7: plain node names at the deck's top level (ngspice's v() reads [] as an index)."""
  return pin.replace('[', '').replace(']', '').lower()


def spice_check(cfg, cell, stepno, fit):
  """Steps 6/7: SPICE delays of single-input changes against the hierarchical STA arcs.
  Every net on each traced STA path is measured too; with fit=True (step 6) the stage
  ratios give the calibration factors, else (step 7) the saved factors are only applied."""
  sp, R, sup = cfg['spice'], cfg['report_step6'], cfg['supplies']
  table = rdYml(cfg['gate_table'])
  is_leaf = lambda n: n in table['gates']
  cells, _, _ = cm.load_netlists(cfg['netlists'])
  gates = cmod.load_gates(table, leaves_used(cfg, cells, is_leaf))
  ext = float(cfg['step5']['out_load_width'])
  md = sta.Mode(gates, 'rf')
  H = sta.Hier(cells, md, sup)
  top = H.top(cell, ext)
  flat = cm.flatten(cells, cell, is_leaf, sup)
  ports = set(flat['ports'])
  node = lambda net: spice_node(net) if net in ports else ('xdut.' + net.replace('/', '.')).lower()
  c = cells[cell]
  ins, outs = H.ins_outs(cell)
  n, A, B, S = width(ins + outs)
  ref = Path(sp['ref_deck']).read_text().splitlines()
  i0 = next(i for i, l in enumerate(ref) if l.startswith(sp['header_from']))
  i1 = next(i for i, l in enumerate(ref) if l.startswith(sp['header_to']))
  header = '\n'.join(ref[i0:i1])
  osdi = next(l for l in ref if l.startswith('pre_osdi'))
  subckts = cm.subckt_text(cfg['netlists'][0])
  if not re.search(r'^\.subckt\s+' + re.escape(cell) + r'\s', subckts, re.M | re.I):
    subckts += '\n' + cm.cell_subckt(c, sup)       # the netlist's top level (e.g. CLA24)
  half, edge, vdd = sp['vdd'] / 2, sp['edge_ps'], sp['vdd']
  cl_ = sp['c_w_F_per_width'] * ext
  wd = Path(sp['workdir']) / f"step{stepno}_{cell}_{time.strftime('%Y%m%d_%H%M%S')}"
  wd.mkdir(parents=True)
  meas_pins = [S[-1] if m == 'S_msb' else m for m in sp['measure']]
  bits = lambda a, b, ci: {**{A[i]: (a >> i) & 1 for i in range(n)},
                           **{B[i]: (b >> i) & 1 for i in range(n)}, 'CI': ci}
  bit = lambda q: n if q == 'CO' else S.index(q)
  jobs = []
  for tst in sp['tests'][cell]:
    v0, v1 = bits(*tst['before']), bits(*tst['after'])
    ch = [q for q in ins if v0[q] != v1[q]]
    if len(ch) != 1:
      raise SystemExit(f"{tst['name']}: {len(ch)} inputs change; exactly one must")
    inp = ch[0]
    ie = 'r' if v1[inp] else 'f'
    s0, s1 = sum(tst['before']), sum(tst['after'])
    exp = {q: ((s0 >> bit(q)) & 1, (s1 >> bit(q)) & 1) for q in meas_pins}
    farr, pred = sta.flat_sta(flat, md, [(inp, ie, 0.0)], ext)
    paths, netk = {}, {}
    for q in meas_pins:
      oe = 'r' if exp[q][1] else 'f'
      tr = []
      key = (q, oe)
      while key in pred:                 # (net, edge, gate cell, STA stage delay)
        path, gcell, _, n_in, e_in, _, d = pred[key]
        tr.append((key[0], key[1], gcell, d))
        key = (n_in, e_in)
      paths[q] = tr[::-1]
      for net, *_ in paths[q]:
        netk.setdefault(net, len(netk))
    drivers = []
    for q in ins:
      k = sp['idl_k_ref'] * H.in_width(cell, q) / sp['idl_ref_width']
      nd = spice_node(q)
      drivers.append(f"XDRV_{nd} N_{nd} {nd} VDDI VSS IDL_INV1 IR='IRP' IF='IFP' k={k:.4g}")
      a, b = vdd * (1 - v0[q]), vdd * (1 - v1[q])          # IDL_INV1 inverts
      if q == inp:
        drivers.append(f'VDRV_{nd} N_{nd} 0 PWL(0 {a} {edge}p {a} {edge + 1}p {b})')
      else:
        drivers.append(f'VDRV_{nd} N_{nd} 0 {a}')
    meas = [setTmplt(sp['meas_out'], dict(n=spice_node(q), half=half, stop=sp['stop_ps'])).rstrip()
            for q in meas_pins]
    meas += [setTmplt(sp['meas_net'], dict(k=k, n=node(net), half=half)).rstrip() for net, k in netk.items()]
    deck = setTmplt(sp['deck'], dict(
      cell=cell, test=tst['name'], ref=sp['ref_deck'], header=header, netlist=cfg['netlists'][0],
      subckts=subckts, dutnets=' '.join(spice_node(q) for q in c.pins if q not in sup) + ' VDD VSS',
      loads='\n'.join(f'CL_{spice_node(q)} {spice_node(q)} VSS {cl_:.4e}' for q in outs),
      drivers='\n'.join(drivers), osdi=osdi, step=sp['step_ps'], stop=sp['stop_ps'],
      inp=spice_node(inp), half=half, meas='\n'.join(meas)))
    f = wd / f"{cell}_{tst['name']}.sp"
    f.write_text(deck)
    log = open(f.with_suffix('.log'), 'w')
    jobs.append((tst, inp, ie, exp, paths, netk, f,
                 subprocess.Popen(['ngspice', '-b', f.name], cwd=wd, stdout=log, stderr=subprocess.STDOUT), log))
  meas_rows, stages = [], defaultdict(list)
  for tst, inp, ie, exp, paths, netk, f, proc, log in jobs:
    proc.wait()
    log.close()
    txt = f.with_suffix('.log').read_text()
    got = {k: float(v) for k, v in re.findall(r'^(\w+)\s*=\s*([-+0-9.eE]+)', txt, re.M)}
    seen = set()
    for q in meas_pins:
      prev = 0.0
      for net, oe, gcell, d in paths[q]:
        t_ = got.get(f'dq_{netk[net]}')
        if t_ is None:
          prev = None
          continue
        if prev is not None and net not in seen:
          stages[(gcell, oe)].append((t_ * 1e12 - prev, d))
        seen.add(net)
        prev = t_ * 1e12
      meas_rows.append((tst, inp, ie, q, exp[q], got.get(f'dly_{spice_node(q)}'),
                        got.get(f'vend_{spice_node(q)}'), f))
  calf = Path(sp['calibration'])
  out = [setTmplt(R['head'], dict(stepno=stepno, cell=cell, ext=f'{ext:g}', tolpct=f"{100 * sp['tol_frac']:g}"))]
  if fit:
    scale, cal = {}, {}
    for (gcell, oe), lst in sorted(stages.items()):
      r = sorted(s / d for s, d in lst if d > 0)
      scale[(gcell, oe)] = statistics.median(r)
      cal[f'{gcell} {oe}'] = {'factor': round(scale[(gcell, oe)], 4), 'n': len(r),
                              'min': round(r[0], 4), 'max': round(r[-1], 4)}
    calf.parent.mkdir(exist_ok=True)
    calf.write_text(yaml.safe_dump({'source': f'cla_char.py --step 6 on {cell}, decks in {wd}',
                                    'date': time.strftime('%Y-%m-%d'), 'factors': cal}, sort_keys=False))
    out.append(R['cal_head'])
    out += [setTmplt(R['cal'], dict(cell=k.split()[0], oe=k.split()[1], f=v['factor'], n=v['n'], lo=v['min'],
                                    hi=v['max'])) for k, v in cal.items()]
  else:
    cal = rdYml(calf)['factors']
    scale = {tuple(k.split()): v['factor'] for k, v in cal.items()}
  topc = sta.Hier(cells, sta.Mode(gates, 'rf', scale), sup).top(cell, ext)
  rows, npass, ntot = [], 0, 0
  for tst, inp, ie, q, (e0, e1), dly, vend, f in meas_rows:
    oe = 'r' if e1 else 'f'
    ntot += 1
    st = top.get((inp, ie), {}).get((q, oe))
    stc = topc.get((inp, ie), {}).get((q, oe))
    if e0 == e1 or dly is None or vend is None or (vend > half) != bool(e1) or st is None:
      why = 'no switch expected' if e0 == e1 else ('no STA arc' if st is None else f'SPICE failed ({f.name})')
      out.append(setTmplt(R['row'], dict(test=tst['name'], inp=inp, ie=ie, out=q, oe=oe, sp='-', st='-', err='-',
                                         stc='-', errc='-', verdict='FAIL: ' + why)))
      continue
    sp_ps = dly * 1e12
    err, errc = (st - sp_ps) / sp_ps, (stc - sp_ps) / sp_ps
    good = abs(errc) <= sp['tol_frac']
    npass += good
    rows.append(dict(test=tst['name'], inp=inp, ie=ie, out=q, oe=oe, spice_ps=round(sp_ps, 3), sta_ps=round(st, 3),
                     err_pct=round(100 * err, 2), sta_cal_ps=round(stc, 3), err_cal_pct=round(100 * errc, 2)))
    out.append(setTmplt(R['row'], dict(test=tst['name'], inp=inp, ie=ie, out=q, oe=oe, sp=f'{sp_ps:.2f}',
                                       st=f'{st:.2f}', err=f'{100 * err:+.1f}', stc=f'{stc:.2f}',
                                       errc=f'{100 * errc:+.1f}', verdict='ok' if good else 'OUT')))
  ok = npass == ntot
  out.append(setTmplt(R['tail'], dict(stepno=stepno, verdict='PASS' if ok else 'FAIL', npass=npass, n=ntot)))
  return '\n'.join(out), ok, {cell: {'rows': rows, 'workdir': str(wd), 'calibrated': True}}


def step6(cfg):
  return spice_check(cfg, 'CLA8', 6, fit=True)


def step7(cfg):
  return spice_check(cfg, 'CLA24', 7, fit=False)


def leak_key(entry, state):
  """gate_table leakage key of a state {pin: 0/1}: values in the table's input order."""
  return ' '.join(str(state[p]) for p in entry['inputs'])


def leak_vectors(flat, logic, leak, gt, inputs, nv):
  """Leakage (nW) of each of nv vectors (bit-parallel inputs), and the total per cell."""
  mask = (1 << nv) - 1
  val = cm.simulate(flat, logic, inputs, mask)
  per_vec, bycell = [0.0] * nv, Counter()
  for _, c, pins in flat['gates']:
    ins = logic[c][0]
    for st in itertools.product((0, 1), repeat=len(ins)):
      m = mask
      for p, b in zip(ins, st):
        m &= val[pins[p]] if b else ~val[pins[p]]
      if not m:
        continue
      lv = leak[c][leak_key(gt[c], dict(zip(ins, st)))]
      bycell[c] += lv * bin(m).count('1')
      k = 0
      while m:
        if m & 1:
          per_vec[k] += lv
        m >>= 1
        k += 1
  return per_vec, bycell


def step8(cfg):
  """Leakage of each CLA over random operands, from the bit model's gate input states."""
  R, s8, sup = cfg['report_step8'], cfg['step8'], cfg['supplies']
  gt = rdYml(cfg['gate_table'])['gates']
  is_leaf = lambda n: n in gt
  cells, _, _ = cm.load_netlists(cfg['netlists'])
  logic, _, _ = leaf_logic(cfg, cells, gt, set(leaves_used(cfg, cells, is_leaf)))
  leak = {c: {k: float(v) for k, v in gt[c]['leakage_nW'].items()} for c in logic}
  out, ok, res = [setTmplt(R['head'], dict(nvec=s8['random_vectors']))], True, {}
  # independent check on CLA1: states written out from A, B, CI, no netlist or simulator
  states, hand_ok = [], True
  flat1 = cm.flatten(cells, 'CLA1', is_leaf, sup)
  for a, b, ci in itertools.product((0, 1), repeat=3):
    lk = lambda c, st: leak[c][leak_key(gt[c], st)]
    hand = lk('AND2_2X1', {'A': a, 'B': b}) + lk('OR2_2X1', {'A': a, 'B': b}) + \
           lk('FADDR_3X2', {'CIN': ci, 'A': a, 'B': b})
    val = cm.simulate(flat1, logic, {'A': a, 'B': b, 'CI': ci}, 1)
    model = sum(lk(c, {p: val[pins[p]] for p in logic[c][0]}) for _, c, pins in flat1['gates'])
    hand_ok &= abs(hand - model) < 1e-9
    states.append(f'{a}{b}{ci}: {hand:.1f}')
  ok &= hand_ok
  for name in cfg['cells']:
    flat = cm.flatten(cells, name, is_leaf, sup)
    n, A, B, S = width(flat['ports'])
    rnd = random.Random(s8['seed'])
    vecs = [(rnd.getrandbits(n), rnd.getrandbits(n), rnd.getrandbits(1)) for _ in range(s8['random_vectors'])]
    vecs += [(2 ** n - 1, 0, 1), (2 ** n - 1, 0, 0), (0, 0, 0), (2 ** n - 1, 2 ** n - 1, 1)]
    nv = len(vecs)
    inputs = dict(zip(A, cm.pack([v[0] for v in vecs], n)))
    inputs.update(zip(B, cm.pack([v[1] for v in vecs], n)))
    inputs['CI'] = cm.pack([v[2] for v in vecs], 1)[0]
    per_vec, bycell = leak_vectors(flat, logic, leak, gt, inputs, nv)
    mean = sum(per_vec) / nv
    bound = sum(max(leak[c].values()) for _, c, _ in flat['gates'])
    res[name] = {'mean_uW': round(mean / 1e3, 4), 'min_uW': round(min(per_vec) / 1e3, 4),
                 'max_uW': round(max(per_vec) / 1e3, 4), 'bound_uW': round(bound / 1e3, 4),
                 'per_bit_uW': round(mean / 1e3 / n, 4),
                 'by_cell_uW': {c: round(v / nv / 1e3, 4) for c, v in bycell.most_common()}}
    out.append(setTmplt(R['cla'], dict(cell=name, mean=f'{mean / 1e3:.3f}', perbit=f'{mean / 1e3 / n:.3f}',
                                       lo=f'{min(per_vec) / 1e3:.3f}', hi=f'{max(per_vec) / 1e3:.3f}',
                                       bound=f'{bound / 1e3:.3f}',
                                       bycell=', '.join(f'{c} {v / nv / 1e3:.2f}' for c, v in bycell.most_common()))))
  out.insert(1, setTmplt(R['hand'], dict(verdict='same' if hand_ok else 'DIFFERENT', states=', '.join(states))))
  out.append(setTmplt(R['tail'], dict(verdict='PASS' if ok else 'FAIL')))
  return '\n'.join(out), ok, res


def calibration(cfg):
  calf = Path(cfg['spice']['calibration'])
  if not calf.is_file():
    raise SystemExit(f'{calf} missing: run step 6 first')
  return {tuple(k.split()): v['factor'] for k, v in rdYml(calf)['factors'].items()}


def vec_inputs(vecs, n, A, B):
  """[(a, b, ci)] -> per-vector {input net: 0/1}."""
  return [{**{A[i]: (a >> i) & 1 for i in range(n)}, **{B[i]: (b >> i) & 1 for i in range(n)}, 'CI': ci}
          for a, b, ci in vecs]


def energy_run(flat, logic, gt, tts, gates, leak, cfg, vecs, scale):
  """Event-driven run over a vector sequence. Returns per-transition dynamic fJ, per-vector
  leakage nW, by-cell fJ, toggles (timed, zero-delay), wrong sums, late settles, misses."""
  s9 = cfg['step9']
  T, ext = float(s9['period_ps']), float(cfg['step5']['out_load_width'])
  n, A, B, S = width(flat['ports'])
  es = ce.EventSim(flat, gt, tts, gates, ext, cfg['spice']['vdd'], scale)
  vin = vec_inputs(vecs, n, A, B)
  val = cm.simulate(flat, logic, vin[0], 1)
  dyn, bycell, tog_t, tog_z, wrong, late = [], Counter(), 0, 0, 0, 0
  for j in range(1, len(vecs)):
    ref = cm.simulate(flat, logic, vin[j], 1)
    tog_z += sum(val[k] != ref[k] for k in ref)
    e, bc, tg, tl = es.run(val, vin[j], j * T)
    dyn.append(e)
    bycell += bc
    tog_t += tg
    late += tl - j * T > T
    wrong += any(val[k] != ref[k] for k in ref)
  nv = len(vecs)
  inputs = {q: cm.pack([v[q] for v in vin], 1)[0] for q in vin[0]}
  lk, _ = leak_vectors(flat, logic, leak, gt, inputs, nv)
  return dyn, lk, bycell, (tog_t, tog_z), wrong, late, sum(es.misses.values())


def energy_deck(cfg, cell, cells, H, vin, k):
  """A SPICE deck driving the vector sequence vin (one per period) into cell."""
  sp, s9, sup = cfg['spice'], cfg['step9'], cfg['supplies']
  T = s9['period_ps']
  ref = Path(sp['ref_deck']).read_text().splitlines()
  i0 = next(i for i, l in enumerate(ref) if l.startswith(sp['header_from']))
  i1 = next(i for i, l in enumerate(ref) if l.startswith(sp['header_to']))
  subckts = cm.subckt_text(cfg['netlists'][0])
  c = cells[cell]
  if not re.search(r'^\.subckt\s+' + re.escape(cell) + r'\s', subckts, re.M | re.I):
    subckts += '\n' + cm.cell_subckt(c, sup)
  ins, outs = H.ins_outs(cell)
  vdd, ext = sp['vdd'], float(cfg['step5']['out_load_width'])
  drivers = []
  for q in ins:
    kk = sp['idl_k_ref'] * H.in_width(cell, q) / sp['idl_ref_width']
    nd = spice_node(q)
    drivers.append(f"XDRV_{nd} N_{nd} {nd} VDDI VSS IDL_INV1 IR='IRP' IF='IFP' k={kk:.4g}")
    pts, cur = [f'0 {vdd * (1 - vin[0][q])}'], vin[0][q]
    for j in range(1, len(vin)):
      if vin[j][q] != cur:
        pts += [f'{j * T}p {vdd * (1 - cur)}', f'{j * T + 1}p {vdd * (1 - vin[j][q])}']
        cur = vin[j][q]
    drivers.append(f"VDRV_{nd} N_{nd} 0 PWL({' '.join(pts)})")
  stop = len(vin) * T
  meas = setTmplt(s9['deck_meas'], dict(vdd=vdd, stop=stop)).rstrip()
  return setTmplt(sp['deck'], dict(
    cell=cell, test=f'energy deck {k}', ref=sp['ref_deck'], header='\n'.join(ref[i0:i1]),
    netlist=cfg['netlists'][0], subckts=subckts,
    dutnets=' '.join(spice_node(q) for q in c.pins if q not in sup) + ' VDD VSS',
    loads='\n'.join(f"CL_{spice_node(q)} {spice_node(q)} VSS {sp['c_w_F_per_width'] * ext:.4e}" for q in outs),
    drivers='\n'.join(drivers), osdi=next(l for l in ref if l.startswith('pre_osdi')), step=sp['step_ps'],
    stop=stop, inp=spice_node(ins[0]), half=vdd / 2, meas=meas)).replace(
      f'meas tran tin WHEN v({spice_node(ins[0])})={vdd / 2} CROSS=1\n', '')


def step9(cfg):
  """Dynamic energy per addition of each CLA; SPICE check on one CLA (closed cycles)."""
  R, s9, sup = cfg['report_step9'], cfg['step9'], cfg['supplies']
  table = rdYml(cfg['gate_table'])
  gt = table['gates']
  is_leaf = lambda n: n in gt
  cells, _, _ = cm.load_netlists(cfg['netlists'])
  used = leaves_used(cfg, cells, is_leaf)
  gates = cmod.load_gates(table, used)
  logic, _, _ = leaf_logic(cfg, cells, gt, set(used))
  tts = {c: (logic[c][0], logic[c][1], cl.from_devices(cells, c, sup)) for c in used}
  leak = {c: {k: float(v) for k, v in gt[c]['leakage_nW'].items()} for c in used}
  scale = calibration(cfg)
  T = float(s9['period_ps'])
  out = [setTmplt(R['head'], dict(nvec=s9['random_vectors'], per=s9['period_ps']))]
  ok, res = True, {}
  for name in cfg['cells']:
    flat = cm.flatten(cells, name, is_leaf, sup)
    n = width(flat['ports'])[0]
    rnd = random.Random(s9['seed'])
    vecs = [(rnd.getrandbits(n), rnd.getrandbits(n), rnd.getrandbits(1)) for _ in range(s9['random_vectors'] + 1)]
    dyn, lk, bycell, (tt_, tz), wrong, late, miss = energy_run(flat, logic, gt, tts, gates, leak, cfg, vecs, scale)
    nadd = len(dyn)
    edyn = sum(dyn) / nadd
    eleak = sum(lk[1:]) / nadd * T * 1e-6               # nW x ps -> fJ
    ok &= wrong == 0 and late == 0
    res[name] = {'dynamic_fJ': round(edyn, 3), 'dynamic_fJ_per_bit': round(edyn / n, 3),
                 'leakage_fJ_at_period': round(eleak, 3), 'period_ps': T,
                 'toggles_timed_over_zero_delay': round(tt_ / tz, 4), 'misses': miss,
                 'by_cell_fJ': {c: round(v / nadd, 3) for c, v in bycell.most_common()}}
    out.append(setTmplt(R['cla'], dict(
      cell=name, edyn=f'{edyn:.2f}', perbit=f'{edyn / n:.2f}', eleak=f'{eleak:.2f}', per=s9['period_ps'],
      glitch=f'{tt_ / tz:.3f}', sums='yes' if wrong == 0 else f'{wrong} WRONG', late=late, miss=miss,
      bycell=', '.join(f'{c} {v / nadd:.1f}' for c, v in bycell.most_common()))))
  # SPICE check
  cell = s9['spice_cell']
  flat = cm.flatten(cells, cell, is_leaf, sup)
  n, A, B, _ = width(flat['ports'])
  H = sta.Hier(cells, sta.Mode(gates, 'rf'), sup)
  wd = Path(cfg['spice']['workdir']) / f"step9_{cell}_{time.strftime('%Y%m%d_%H%M%S')}"
  wd.mkdir(parents=True)
  rnd = random.Random(s9['seed'] + 1)
  jobs = []
  for k in range(s9['spice_decks']):
    vecs = [(rnd.getrandbits(n), rnd.getrandbits(n), rnd.getrandbits(1)) for _ in range(s9['spice_vectors'] + 1)]
    vecs.append(vecs[0])                                  # closed cycle
    dyn, lk, *_ = energy_run(flat, logic, gt, tts, gates, leak, cfg, vecs, scale)
    py_dyn, py_lk = sum(dyn), sum(lk) * T * 1e-6
    f = wd / f'{cell}_energy{k}.sp'
    f.write_text(energy_deck(cfg, cell, cells, H, vec_inputs(vecs, n, A, B), k))
    log = open(f.with_suffix('.log'), 'w')
    jobs.append((k, py_dyn, py_lk, f, subprocess.Popen(['ngspice', '-b', f.name], cwd=wd, stdout=log,
                                                         stderr=subprocess.STDOUT), log))
  out.append(setTmplt(R['spice_head'], dict(cell=cell, ndeck=s9['spice_decks'], nv=s9['spice_vectors'] + 1,
                                            per=s9['period_ps'])))
  rows = []
  for k, py_dyn, py_lk, f, proc, log in jobs:
    proc.wait()
    log.close()
    m = re.search(r'^e_tot\s*=\s*([-+0-9.eE]+)', f.with_suffix('.log').read_text(), re.M)
    if not m:
      ok = False
      out.append(setTmplt(R['spice_row'], dict(k=k, sp='-', py='-', dyn='-', lk='-', err='-',
                                               verdict=f'FAIL: SPICE failed ({f.name})')))
      continue
    spj = float(m.group(1)) * 1e15
    py = py_dyn + py_lk
    err = (py - spj) / spj
    good = abs(err) <= s9['tol_frac']
    ok &= good
    rows.append(dict(deck=k, spice_fJ=round(spj, 2), python_fJ=round(py, 2), dynamic_fJ=round(py_dyn, 2),
                     leakage_fJ=round(py_lk, 2), err_pct=round(100 * err, 2)))
    out.append(setTmplt(R['spice_row'], dict(k=k, sp=f'{spj:.1f}', py=f'{py:.1f}', dyn=f'{py_dyn:.1f}',
                                             lk=f'{py_lk:.1f}', err=f'{100 * err:+.1f}',
                                             verdict='ok' if good else 'OUT')))
  res['spice_check'] = {'cell': cell, 'workdir': str(wd), 'rows': rows}
  out.append(setTmplt(R['tail'], dict(verdict='PASS' if ok else 'FAIL')))
  return '\n'.join(out), ok, res


def clog2(w):
  return (w - 1).bit_length()


def profile_case(prof, n, A, B, edges):
  """Input arrivals [(pin, edge, ps)] of one step10 profile; CI arrives with bit 0."""
  k = prof['kind']
  if k == 'const':
    t = [prof['ps']] * n
  elif k == 'ramp':
    t = [prof['ps_per_bit'] * (i if prof['ps_per_bit'] >= 0 else i - (n - 1)) for i in range(n)]
  elif k == 'hump':
    h = (n - 1) / 2 or 1
    t = [prof['peak_ps'] * (1 - abs(i - h) / h) for i in range(n)]
  else:
    raise ValueError(f'profile kind {k}')
  return [(q, e, t[i]) for i in range(n) for q in (A[i], B[i]) for e in edges] + \
         [('CI', e, t[0]) for e in edges]


def step10(cfg):
  """Generated CLAs: rebuild check against the drawn ones; any width; split sweep; cost fit."""
  import numpy as np
  import cla_gen as cg
  R, s10, s5, sup = cfg['report_step10'], cfg['step10'], cfg['step5'], cfg['supplies']
  table = rdYml(cfg['gate_table'])
  gt = table['gates']
  is_leaf = lambda n: n in gt
  cells, _, _ = cm.load_netlists(cfg['netlists'])
  used = leaves_used(cfg, cells, is_leaf)
  gates = cmod.load_gates(table, used)
  logic, _, ok = leaf_logic(cfg, cells, gt, set(used))
  tts = {c: (logic[c][0], logic[c][1], cl.from_devices(cells, c, sup)) for c in used}
  leak = {c: {k: float(v) for k, v in gt[c]['leakage_nW'].items()} for c in used}
  info = {c: cm.leaf_stats(cells, c, cfg['size_params'], sup) for c in used}
  ext, tol = float(s5['out_load_width']), s5['tol_ps']
  mds = {m: sta.Mode(gates, m) for m in ('rf', 'dly1')}
  hiers = {m: sta.Hier(cells, md, sup) for m, md in mds.items()}
  hcal = sta.Hier(cells, sta.Mode(gates, 'rf', calibration(cfg)), sup)
  memo = {}
  cplx = lambda name: cm.complexity(cells, name, is_leaf, info, memo)
  ports = lambda name: [q for q in cells[name].pins if q not in sup]
  ins = lambda name: [q for q in ports(name) if cells[name].dirs[q] == 'in']

  def outs_t(H, name, case, which=('S', 'CO')):
    o = sta.apply_model(H.top(name, ext), case)
    return max(v for (q, _), v in o.items() if q.split('[')[0] in which)

  chk_cfg = {**cfg, 'step2': {**cfg['step2'], 'random_vectors': s10['check_vectors']}}
  fn_bad = []

  def func(name):
    _, good = check_cla(chk_cfg, cells, name, logic, is_leaf)
    if not good:
      fn_bad.append(name)
    return 'OK' if good else 'WRONG'

  out, res = [setTmplt(R['head'], dict(ext=f'{ext:g}')).rstrip()], {'rebuild': {}, 'widths': {}, 'sweep': {}}
  # rebuild check
  rnd = random.Random(s5['seed'])
  for ref in cfg['cells']:
    n = width(ports(ref))[0]
    gen = cg.cla_build(cells, n)
    cr, cgn = cplx(ref), cplx(gen)
    lv, dv = cr['leaves'] == cgn['leaves'], cr['devices'] == cgn['devices']
    wd = abs(cr['width'] - cgn['width']) < 1e-9
    dmax, ncase = 0.0, 0
    for m, md in mds.items():
      cases = [[(q, e, 0.0) for q in ins(ref) for e in md.edges]]
      cases += [[(q, e, rnd.uniform(0, s5['random_max_ps'])) for q in ins(ref) for e in md.edges]
                for _ in range(s5['random_cases'])]
      for case in cases:
        a = sta.apply_model(hiers[m].top(ref, ext), case)
        b = sta.apply_model(hiers[m].top(gen, ext), case)
        dmax = max(dmax, max(abs(a[k] - b[k]) for k in a) if a.keys() == b.keys() else float('inf'))
        ncase += 1
    good = lv and dv and wd and dmax <= tol
    ok &= good
    res['rebuild'][ref] = {'generated': gen, 'same': good, 'sta_max_diff_ps': round(dmax, 6)}
    out.append(setTmplt(R['rebuild'], dict(gen=gen, ref=ref, lv='same' if lv else 'DIFFERENT',
                                           dv='same' if dv else 'DIFFERENT', wd='same' if wd else 'DIFFERENT',
                                           dt=f'{dmax:.3g}', ncase=ncase, verdict='same' if good else 'FAIL')))
  # widths with the default structure
  zero_case = lambda name: [(q, e, 0.0) for q in ins(name) for e in ('r', 'f')]
  rows = {}
  for n in s10['widths']:
    name = cg.cla_build(cells, n)
    c = cplx(name)
    flat = cm.flatten(cells, name, is_leaf, sup)
    _, A, B, _ = width(flat['ports'])
    rv = random.Random(s10.get('seed', s5['seed']))
    vl = [(rv.getrandbits(n), rv.getrandbits(n), rv.getrandbits(1)) for _ in range(s10['leak_vectors'])]
    inputs = dict(zip(A, cm.pack([v[0] for v in vl], n)))
    inputs.update(zip(B, cm.pack([v[1] for v in vl], n)))
    inputs['CI'] = cm.pack([v[2] for v in vl], 1)[0]
    pv, _ = leak_vectors(flat, logic, leak, gt, inputs, len(vl))
    ve = [(rv.getrandbits(n), rv.getrandbits(n), rv.getrandbits(1)) for _ in range(s10['energy_vectors'] + 1)]
    dyn, _, _, _, wrong, late, _ = energy_run(flat, logic, gt, tts, gates, leak, cfg, ve, calibration(cfg))
    fn = func(name) + ('' if wrong == 0 else f', event sim {wrong} WRONG') + (f', {late} late' if late else '')
    ok &= wrong == 0
    zc = zero_case(name)
    r = dict(n=n, split=cg.default_split(n) if n >= 3 else None, delay_ps=round(outs_t(hcal, name, zc), 3),
             delay_uncal_ps=round(outs_t(hiers['rf'], name, zc), 3), CO_ps=round(outs_t(hcal, name, zc, ('CO',)), 3),
             devices=c['devices'], width=c['width'], leakage_uW=round(sum(pv) / len(pv) / 1e3, 4),
             dynamic_fJ=round(sum(dyn) / len(dyn), 3), function=fn)
    rows[n] = r
    res['widths'][name] = r
    out.append(setTmplt(R['width_row'], dict(cell=name, split=r['split'] or '-', d=f"{r['delay_ps']:.2f}",
                                             du=f"{r['delay_uncal_ps']:.2f}", co=f"{r['CO_ps']:.2f}",
                                             dev=r['devices'], wd=f"{r['width']:g}", lk=f"{r['leakage_uW']:.3f}",
                                             e=f"{r['dynamic_fJ']:.1f}", fn=fn)))
  # fit (cost_metrics.yaml form)
  ws = [n for n in rows if n >= s10['fit_min_width']]
  X = np.array([[1, clog2(w)] for w in ws], float)
  y = np.array([rows[w]['delay_ps'] for w in ws])
  (d0, dl), *_ = np.linalg.lstsq(X, y, rcond=None)
  rd = {w: round(float(v), 2) for w, v in zip(ws, y - X @ [d0, dl])}
  Xa = np.array([[1, w, w * clog2(w)] for w in ws], float)
  ya = np.array([rows[w]['width'] for w in ws])
  (a0, ab, an), *_ = np.linalg.lstsq(Xa, ya, rcond=None)
  ra = {w: round(float(100 * v / yy), 2) for w, v, yy in zip(ws, ya - Xa @ [a0, ab, an], ya)}
  res['fit'] = {'widths': ws, 'delay_ps': {'d0': round(float(d0), 3), 'd_log': round(float(dl), 3), 'residuals': rd},
                'width': {'a0': round(float(a0), 2), 'a_bit': round(float(ab), 3), 'a_nlog': round(float(an), 3),
                          'residuals_pct': ra}}
  out.append(setTmplt(R['fit_head'], dict(wmin=s10['fit_min_width'])))
  out.append(setTmplt(R['fit_d'], dict(d0=f'{d0:.2f}', dlog=f'{dl:.2f}', res=rd)))
  out.append(setTmplt(R['fit_a'], dict(a0=f'{a0:.1f}', abit=f'{ab:.2f}', anlog=f'{an:.3f}', res=ra)))
  # split sweep
  srows, nbad0 = [], len(fn_bad)
  for n in s10['sweep_widths']:
    names = {lo: cg.cla_build(cells, n, split=lo) for lo in range(1, n)}
    for name in names.values():
      func(name)
    res['sweep'][n] = {}
    for prof in s10['profiles']:
      flat_ports = ports(names[1])
      _, A, B, _ = width(flat_ports)
      case = profile_case(prof, n, A, B, ('r', 'f'))
      d = {lo: outs_t(hcal, nm, case) for lo, nm in names.items()}
      order = sorted(d, key=d.get)
      dflt = cg.default_split(n)
      res['sweep'][n][prof['name']] = {'fastest': [[lo, round(d[lo], 2)] for lo in order[:3]],
                                       'default': [dflt, round(d[dflt], 2)]}
      srows.append(setTmplt(R['sweep_row'], dict(n=n, prof=prof['name'], dflt=dflt, dd=f'{d[dflt]:.2f}',
                                                 best=', '.join(f'{lo}: {d[lo]:.2f}' for lo in order[:3]))))
  nsw = sum(n - 1 for n in s10['sweep_widths'])
  out.append(setTmplt(R['sweep_head'], dict(fn=f'{nsw} cells, ' + (
    'all OK' if len(fn_bad) == nbad0 else f'WRONG: {fn_bad[nbad0:]}'))))
  out += srows
  ok &= not fn_bad
  out.append(setTmplt(R['tail'], dict(verdict='PASS' if ok else 'FAIL')))
  return '\n'.join(out), ok, res


def save_results(cfg, key, res):
  """Merge one step's results into the results file (cla_char.yaml: results)."""
  fn = Path(cfg['results'])
  data = rdYml(fn) if fn.is_file() else {}
  data[key] = res
  fn.parent.mkdir(exist_ok=True)
  fn.write_text(yaml.safe_dump(data, sort_keys=False, width=100))
  print(f'results: {fn} [{key}]')


def main():
  ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  ap.add_argument('--step', type=int, required=True)
  ap.add_argument('--cfg', default='cla_char.yaml')
  a = ap.parse_args()
  cfg = rdYml(a.cfg)
  txt, ok, *res = {1: step1, 2: step2, 3: step3, 4: step4, 5: step5, 6: step6, 7: step7, 8: step8, 9: step9, 10: step10}[a.step](cfg)
  print(txt)
  if res and ok:
    save_results(cfg, f'step{a.step}', res[0])
  sys.exit(0 if ok else 1)


if __name__ == '__main__':
  main()
