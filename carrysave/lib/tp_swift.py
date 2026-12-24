"""The timing and power simulation (lib/tp_sim.TimedSim) run by the Swift executable ArchTime
(docs/procedures/timing_power.md section 3; plan step 7).

    vy tools/tp_run.py NETLIST.yml BENCH.yml --swift          # ArchTime runs the periods
    vy tools/tp_run.py NETLIST.yml BENCH.yml --swift check    # both; every result compared (to 1e-9 relative)

Python still builds the flat graph (lib/tp_netlist.Flat), the cell data (lib/tp_cells) and the STA windows
(lib/tp_sta); this module turns them into tables (export) that need no netlist parsing and no Python model in Swift:
  - a gate type per (symbol, model, pins): its truth table over every input state (bit i = input i in gate_table.yml
    order), from the gate table's states ('table' leaves) or from arch_netlist.MODELS (model leaves), its leakage
    per state, its transitions (index old << n | new) with switching outputs, delays and capacitances, tau, one-hot
    pins, and each input's rank in name order (TimedSim sorts changes by (time, pin name));
  - a flip-flop type per (symbol, pins): next-state kind, pin indices, energy, hold, setup limits per data pin;
  - per leaf: nets, output loads (Flat.out_load), mean output load, clock-to-Q per output and edge;
  - per period: the inputs of half A (TimedSim._held) and half B, their change times, the STA window keys.
ArchTime (TwosCmplt Examples/ArchTime/main.swift) does TimedSim.step's arithmetic in the same order and returns acc
(new_acc's fields), the latest output arrivals, the vector-vs-STA count and the values of Struct's nets (for F3).
"""
import json, math, os, subprocess, sys, time
from pathlib import Path
from string import Template
import yaml
import swift_struct
from copy_folders import load_cfg
from tp_cells import CFG, MissingData
from tp_sim import INPUTS_NODE, ModelTableMismatch

HERE = Path(__file__).resolve().parent
SCFG = swift_struct.CFG
PKG = Path(SCFG['twoscmplt'])
BIN = PKG / '.build/release/ArchTime'
SRC = PKG / 'Examples/ArchTime/main.swift'
BUILD = [*SCFG['build'][:-2], 'ArchTime', SCFG['build'][-1]]     # swiftly run swift build -c release --product ArchTime +6.2.1
NAN = float('nan')


def build():
  """Build ArchTime if missing or older than its source."""
  if BIN.exists() and SRC.stat().st_mtime <= BIN.stat().st_mtime:
    return
  print(f'tp_swift: building ArchTime in {PKG} (about 1 min)', file=sys.stderr, flush=True)
  r = subprocess.run([swift_struct.exe(BUILD[0]), *BUILD[1:]], cwd=PKG, capture_output=True, text=True)
  if r.returncode != 0 or not BIN.exists():
    raise RuntimeError('ArchTime build failed:\n' + (r.stderr or r.stdout)[-3000:])


def _state(bits):
  return sum(b << i for i, b in enumerate(bits))


def _gate_type(sim, lf, g):
  """Tables of one gate type (see the module docstring)."""
  ins, outs = list(g.inputs), list(lf.outs)
  if set(lf.ins) != set(ins):
    raise MissingData(f'{lf}: pins {sorted(lf.ins)} differ from gate_table.yml inputs {ins}')
  n = len(ins)
  if n > 16:
    raise MissingData(f'{lf}: {n} inputs, too many for a truth table')
  oi = {o: k for k, o in enumerate(outs)}
  truth = []
  if lf.model == 'table':
    tt = g.truth
    for s in range(1 << n):
      lv = tt.get(tuple((s >> i) & 1 for i in range(n)))
      truth.append(-1 if lv is None else _state([lv[o] for o in outs]))
  else:                                     # arch_netlist.MODELS on a copy of the leaf whose nets are its pin names
    class Syn:
      model, cell = lf.model, lf.cell
      bus = {k: (wd, d, [(k if wd == 1 else f'{k}[{j}]') for j in range(len(ns))]) for k, (wd, d, ns) in lf.bus.items()}
    for s in range(1 << n):
      v = {p: (s >> i) & 1 for i, p in enumerate(ins)}
      r = sim._gate_out(Syn, v)
      truth.append(_state([r[o] for o in outs]))
  leak = [g.e['leakage_nW'].get(' '.join(str((s >> i) & 1) for i in range(n)), NAN) for s in range(1 << n)]
  trans = []
  for key, t in (g.e.get('transitions') or {}).items():
    old, new = (_state([int(x) for x in st.split()]) for st in key.split(' -> '))
    for o in t['switching']:
      if o not in oi:
        raise ModelTableMismatch(f'{lf}: table output {o} not among the leaf outputs {outs}')
    own = t.get('dly_out_ps') or {}
    trans.append({'key': (old << n) | new, 'sw': [oi[o] for o in t['switching']], 'dly': t.get('dly_ps') or [],
                  'dlyOut': [own.get(o) or None for o in outs], 'c': t['c_fF']})
  rank = {p: r for r, p in enumerate(sorted(ins))}
  return {'name': g.name, 'nin': n, 'nout': len(outs), 'loads': g.loads, 'truth': truth, 'leak': leak, 'tau': g.tau,
          'oneHot': [ins.index(p) for p in (g.one_hot or [])], 'rank': [rank[p] for p in ins], 'trans': trans}


def _flop_type(f, lf, fl):
  sp = CFG['flops'][lf.sym]
  ins = list(lf.ins)
  ix = lambda p: ins.index(p) if p in ins else -1
  ini = sp['init']
  al = sp.get('aload') or [None, None]
  dp = f.data_pins(lf)
  return {'name': lf.sym, 'next': ['d', 'toggle', 'load_enable', 'jk', 'load_toggle'].index(sp['next']),
          'pD': ix('D') if 'D' in ins else ix('LI'), 'pT': ix('T'), 'pL': ix('L'), 'pJ': ix('J'), 'pK': ix('K'), 'ck': ix(sp['clock']),
          'clr': ix(sp['clear']) if sp.get('clear') else -1,
          'alEn': ix(al[0]) if al[0] else -1, 'alVal': ix(al[1]) if al[1] else -1,
          'initPin': ix(ini) if isinstance(ini, str) else -1, 'initVal': 0 if isinstance(ini, str) else int(ini),
          'gated': bool(fl.spec['gated']), 'cState': fl.c_state, 'cClkb': fl.c_clkb, 'leak': fl.leak_nW, 'hold': fl.hold,
          'data': [ins.index(p) for p in dp], 'dataNames': dp,
          'setup': [[fl.setup_limit(p, 'rise'), fl.setup_limit(p, 'fall')] for p in dp]}


def export(f, sim, s, vecs, per, sta_fn):
  """The request ArchTime reads: {graph, cell tables, periods, STA windows, F3 nets}."""
  ids, names = {}, []

  def nid(n):
    if n not in ids:
      ids[n] = len(names)
      names.append(n)
    return ids[n]

  for n in f.const:
    nid(n)
  for n in f.inputs:
    nid(n)
  gtypes, ftypes, gkey, fkey, leaves = [], [], {}, {}, []
  for lf in f.order:
    if lf.model == 'flop':
      fl = sim.flops[lf.name]
      k = (lf.sym, tuple(lf.ins), tuple(lf.outs))
      if k not in fkey:
        fkey[k] = len(ftypes)
        ftypes.append(_flop_type(f, lf, fl))
      tcq = []
      for o, n in lf.outs.items():
        row = []
        for edge in ('rise', 'fall'):
          try:
            row.append(fl.clock_to_q(o, edge, f.out_load(n), f.cells))
          except (MissingData, KeyError):
            row.append(NAN)
        tcq.append(row)
      leaves.append({'name': lf.name, 'flop': True, 'type': fkey[k], 'ins': [nid(n) for n in lf.ins.values()],
                     'outs': [nid(n) for n in lf.outs.values()], 'pol': [1 if o == 'QP' else 0 for o in lf.outs],
                     'tcq': tcq, 'cl': [], 'meanCl': 0.0, 'sym': lf.sym})
      continue
    g = sim.gates[lf.name]
    k = (lf.sym, lf.model, tuple(lf.ins), tuple(lf.outs))
    if k not in gkey:
      gkey[k] = len(gtypes)
      gtypes.append(_gate_type(sim, lf, g))
    cl = sim.cl[lf.name]
    try:
      mean = sum(cl[o] for o in g.outputs) / len(g.outputs)
    except KeyError:
      mean = NAN
    leaves.append({'name': lf.name, 'flop': False, 'type': gkey[k], 'ins': [nid(lf.ins[p]) for p in g.inputs],
                   'outs': [nid(n) for n in lf.outs.values()], 'pol': [], 'tcq': [], 'cl': [cl[o] for o in lf.outs],
                   'meanCl': mean, 'sym': lf.sym})
  have = set(names)
  buses = list(f.top.inputs)
  clk = CFG['clock_input']
  inputs = []
  for n in f.inputs:
    name, k = n[:-1].split('[')
    inputs.append([ids[n], buses.index(name), int(k), int(name == clk)])
  # periods: half A's inputs as TimedSim._held gives them, half B's, change times; STA window keys
  periods, prev, sta_keys, sta_rows = [], None, {}, []

  def sta_key(h, t_in):
    key = (h, tuple(sorted(t_in.items())))
    if key not in sta_keys:
      arr = sta_fn(f, t_in, h, per)
      early, late = [NAN] * len(names), [NAN] * len(names)
      for n, (e, l, _) in arr.items():
        if n in ids:
          early[ids[n]], late[ids[n]] = e, l
      sta_keys[key] = len(sta_rows)
      sta_rows.append([early, late])
    return sta_keys[key]

  for k, (inp, t_in) in enumerate(vecs):
    vb = [inp.get(b, 0) for b in buses]
    if any(x < 0 for x in vb):
      raise ValueError(f'period {k}: a negative input value')
    vb = [f'{x:x}' for x in vb]                      # hex text: a bus may be wider than an integer of the ports (D: 384 bits)
    if k == 0:
      periods.append({'a': vb, 'b': vb, 't': [0.0] * len(buses), 'sa': -1, 'sb': -1})
      prev = inp                                    # period 1's half A holds the power-up inputs (TimedSim._held)
      continue
    ta = {x: y for x, y in t_in.items() if y < per / 2}
    p = prev if prev is not None else inp
    held = {x: (inp[x] if x in ta or x == clk else p.get(x, inp[x])) for x in inp}
    prev = inp
    periods.append({'a': [f'{held.get(b, 0):x}' for b in buses], 'b': vb, 't': [float(t_in.get(b, NAN)) for b in buses],
                    'sa': sta_key(0, t_in), 'sb': sta_key(1, t_in)})
  clocks = set(s.mainclk) | set(s.midclk)
  f3 = []
  for name, w in s.width.items():
    bits = [f'{name}[{j}]' for j in range(w)]
    if name not in clocks and all(b in have for b in bits):
      f3.append({'name': name, 'nets': [ids[b] for b in bits]})
  return {'per': per, 'hv2': 0.5 * sim.vdd ** 2, 'nNets': len(names), 'netNames': names,
          'load': [f.load.get(n, 0.0) for n in names], 'const': [[ids[n], v] for n, v in f.const.items()],
          'inputs': inputs, 'nBuses': len(buses), 'gates': gtypes, 'flops': ftypes, 'leaves': leaves,
          'outputs': [ids[n] for n in f.outputs], 'periods': periods, 'sta': sta_rows, 'f3': f3}


def port_cmd(port, fin, fout, changes=None):
  """(command, cwd, env) of the Julia or Rust port on a request, from tools/tp_ports_check.yaml (the ports' one list),
  with its --changes option when changes is given."""
  p = load_cfg(HERE.parent / 'tools' / 'tp_ports_check.yaml')['ports'][port]
  if 'build' in swift_struct.PORTS[port] and not os.environ.get(p['bin_env']):
    swift_struct.port_start(port, accepted=False)      # the functional run, started at the same time, may still be building it
  sub = {'inp': str(fin), 'out': str(fout), 'changes': str(changes)}
  if 'bin_default' in p:
    sub['rs_bin'] = sub['sw_bin'] = os.environ.get(p['bin_env']) or p['bin_default']
  env = dict(os.environ, **p.get('env', {}))
  for k in p.get('env_drop', []):
    env.pop(k, None)
  cmd = [Template(c).substitute(sub) for c in p['cmd'] + (p.get('changes_args', []) if changes else [])]
  cmd[0] = swift_struct.exe(cmd[0])
  return cmd, p.get('cwd'), env


def run(f, sim, s, vecs, per, sta_fn, odir, changes=None, port='swift'):
  """ArchTime (or port 'julia' / 'rust', tools/tp_ports_check.yaml) on vecs: (acc as tp_sim.new_acc fills it,
  {output net: (latest ps, period)}, t_rows, outside, [{name: value} per period] of Struct's nets for F3, seconds
  {export, swift, read}). changes: a path; the port writes every net change there (tp_run.py --net-changes)."""
  if port == 'swift':
    build()
  t0 = time.time()
  req = export(f, sim, s, vecs, per, sta_fn)
  fin = odir / 'archtime_in.json'
  fout = odir / ('archtime_out.json' if port == 'swift' else f'archtime_out_{port}.json')
  fin.write_text(json.dumps(_nonan(req), allow_nan=False))
  t1 = time.time()
  if port == 'swift':
    cmd, cwd, env = [str(BIN), str(fin), str(fout)] + (['--changes', str(changes)] if changes else []), None, None
  else:
    cmd, cwd, env = port_cmd(port, fin, fout, changes)
  r = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd, env=env)
  t2 = time.time()
  if r.returncode != 0:
    msg = (r.stdout + r.stderr).strip()
    raise (ModelTableMismatch if 'ModelTableMismatch' in msg else MissingData)(f'{port} port: ' + msg)
  o = json.loads(fout.read_text())
  lv = req['leaves']
  acc = {'leaf': {}, 'e': o['e'], 'by_cell': o['byCell'], 'n': {k: v for k, v in o['n'].items()
                                                                 if k in ('transitions', 'grouped', 'fallback', 'glitches') or v},
         'setup': {}, 'hold': {}}
  for i, parts in o['leaf']:
    acc['leaf'][INPUTS_NODE if i < 0 else lv[i]['name']] = parts
  for which in ('setup', 'hold'):
    for i, slack, period, pin in o[which]:
      acc[which][lv[i]['name']] = (slack, period, req['flops'][lv[i]['type']]['dataNames'][pin])
  names = req['netNames']
  late = {names[n]: (tv, None if pk < 0 else pk) for n, tv, pk in o['late']}
  vals = [{x['name']: int(h, 16) for x, h in zip(req['f3'], row)} for row in o['f3']]
  t3 = time.time()
  return acc, late, o['tRows'], o['outside'], vals, {'export': t1 - t0, 'swift': t2 - t1, 'read': t3 - t2,
                                                      'swift_sim': o['seconds']}


def _nonan(x):
  """NaN -> null (JSON has no NaN; ArchTime reads null as NaN)."""
  if isinstance(x, float):
    return None if math.isnan(x) else x
  if isinstance(x, dict):
    return {k: _nonan(v) for k, v in x.items()}
  if isinstance(x, (list, tuple)):
    return [_nonan(v) for v in x]
  return x


def compare(py, sw, rel=1e-9):
  """Differences between two nested results (dicts, lists, numbers): [(path, python, swift)]."""
  bad = []

  def eq(a, b):
    if isinstance(a, float) or isinstance(b, float):
      if a is None or b is None:
        return a is b
      if math.isnan(a) and math.isnan(b):
        return True
      return abs(a - b) <= rel * max(1.0, abs(a))
    return a == b

  def walk(p, a, b):
    if isinstance(a, dict) and isinstance(b, dict):
      for k in set(a) | set(b):
        if k not in a or k not in b:
          bad.append((f'{p}/{k}', a.get(k), b.get(k)))
        else:
          walk(f'{p}/{k}', a[k], b[k])
    elif isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
      if len(a) != len(b):
        bad.append((f'{p} length', len(a), len(b)))
      for k, (x, y) in enumerate(zip(a, b)):
        walk(f'{p}[{k}]', x, y)
    elif not eq(a, b):
      bad.append((p, a, b))
  walk('', py, sw)
  return bad
