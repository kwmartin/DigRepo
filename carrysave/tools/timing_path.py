#!/usr/bin/env python3
"""Critical timing path of a clocked bench from its iVerilog simulation (plan
~/.claude/plans/timing-path-a-from-simulation.md; docs/procedures/flow.md 3.7).

  vy tools/timing_path.py BENCH [--vcd FILE] [--top DUT] [--periods N0:N1] [--sweep] [--out FILE]

(CarrySave root.) Reads the bench's last iVerilog dump (`~/.xschem/simulations/<bench>_tb.vcd`). Every leaf
instance's cell is identified by its pin names against the Verilog models (ver_lib first, as iVerilog does),
which gives each pin's direction and which cells are flip-flops (`circuit = "sync"`).
- Arrival at a flip-flop data input in period n: the last change of its REAL value sequence (0/1 only; x/z and
  returns to the same value ignored) between this period's and the next period's clock edge at that flip-flop.
- Needed period = arrival - the capturing clock edge's arrival at that flip-flop (+ setup, 0 for these models).
- Walk back from the worst endpoint by simulation events: a net's driver is an output pin that changed at the
  same moment and whose non-z changes all appear in the net's history (this also finds the active driver of a
  tri-state node); then that cell's latest-changing input, until a flip-flop output.
--sweep: bisect PER on a scratch copy of the verified stimulus (SimLib Testbenches/<BENCH>/VerilogSpecs), run
iVerilog (verilogParse makeTB.py) and compare (tools/arch_vectors.py); then rerun at the original PER so the
simulation folder is as before. Never writes the verified stimulus or the run folder.
Texts and settings: tools/timing_path.yaml (string.Template)."""
import argparse, bisect, re, shutil, subprocess, sys
from collections import defaultdict
from pathlib import Path
from string import Template
import os

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT / 'lib'))
from copy_folders import load_cfg         # noqa: E402
CFG = load_cfg(Path(__file__).with_suffix('.yaml'))
FS = 1000          # VCD times are kept as integer fs; ps = fs / FS


# ---------------------------------------------------------------- cell models
def read_models(first=()):
  """{module: (inputs, outputs, sync)} from the files in first (the bench's compiled source, which holds every
  module of the run, recorders included), then ver_lib/*.v, then diglib28_vl.v (the first found wins)."""
  models = {}
  files = []
  for p in list(first) + CFG['paths']['models']:
    p = Path(p)
    files += sorted(p.glob('*.v')) if p.is_dir() else ([p] if p.exists() else [])
  for f in files:
    try:
      txt = f.read_text(errors='replace')
    except OSError:
      continue
    txt = re.sub(r'//.*', '', txt)
    for m in re.finditer(r'\bmodule\s+(\w+)(.*?)\bendmodule', txt, re.S):
      name, body = m.group(1), m.group(2)
      if name in models:
        continue
      ins, outs = set(), set()
      for d in re.finditer(r'\b(input|output|inout)\b\s*(?:reg|wire)?\s*(?:\[[^\]]*\])?\s*([\w\s,]+?)(?=[;)]|\binput\b|\boutput\b)', body):
        names = {x.strip() for x in d.group(2).split(',') if x.strip()}
        (ins if d.group(1) == 'input' else outs).update(names)
      sync = bool(re.search(r'circuit\s*=\s*"sync"', body) or re.search(r'always\s*@\s*\(\s*(neg|pos)edge', body))
      models[name] = (frozenset(ins), frozenset(outs), sync)
  return models


_INST = re.compile(r'^\s*(\w+)\s*(?:#\s*\(.*?\)\s*)?\s+(\w+)\s*\(', re.M)
_KEYWORDS = {'module', 'input', 'output', 'inout', 'wire', 'reg', 'assign', 'always', 'initial', 'integer',
             'parameter', 'specify', 'if', 'else', 'begin', 'end', 'function', 'task', 'localparam', 'genvar'}


def iverilog_sources(sim_dir, bench):
  """The model sources in iVerilog's order, from in_files of the last run: the listed files, then the -y library
  folders, then the -l library files. Falls back to the bench's compiled source if in_files is of another bench."""
  f = sim_dir / 'in_files'
  lines = [x for x in f.read_text().split('\n') if x.strip()] if f.exists() else []   # it starts with an empty line
  if not lines or Path(lines[0].strip()).name != f'{bench}_tb.v':
    return [sim_dir / f'{bench}_tb.v']
  files = [Path(x.strip()) for x in lines if x.strip() and not x.startswith(('-', '+'))]
  ylib = [Path(x[2:].strip()) for x in lines if x.startswith('-y ')]
  llib = [Path(x[2:].strip()) for x in lines if x.startswith('-l ')]
  return files + ylib + llib


def module_insts(name, sim_dir, bench, cache={}):
  """{instance: cell type} of a structural module: from this bench's compiled source (<bench>_tb.v, which
  holds every module of the run), else ver_lib/<name>.v. Other benches' sources are never read."""
  if name not in cache:
    files = [Path(sim_dir) / f'{bench}_tb.v', Path(sim_dir) / f'{name}.v',
             Path(CFG['paths']['models'][0]) / f'{name}.v']
    cache[name] = {}
    for f in files:
      if not f.exists():
        continue
      txt = re.sub(r'//.*', '', f.read_text(errors='replace'))
      m = re.search(rf'\bmodule\s+{re.escape(name)}\b(.*?)\bendmodule', txt, re.S)
      if m:
        cache[name] = {inst: typ for typ, inst in _INST.findall(m.group(1)) if typ not in _KEYWORDS}
        break
  return cache[name]


def scope_types(kinds, root, root_type, sim_dir, bench):
  """{scope path: cell type}, resolved from the root module down through the instances."""
  types = {root: root_type}
  for s in sorted((s for s, k in kinds.items() if k == 'module' and s.startswith(root + '.')),
                  key=lambda s: s.count('.')):
    parent, inst = s.rsplit('.', 1)
    if parent in types:
      t = module_insts(types[parent], sim_dir, bench).get(inst)
      if t:
        types[s] = t
  return types


def cell_of(varnames, models, cache={}):
  """The model whose pins are all among this leaf's variables, the one with the most pins."""
  key = frozenset(varnames)
  if key not in cache:
    best = None
    for name, (ins, outs, sync) in models.items():
      pins = ins | outs
      if pins and pins <= key and outs and (best is None or len(pins) > len(best[1][0] | best[1][1])):
        best = (name, (ins, outs, sync))
    cache[key] = best
  return cache[key]


# ---------------------------------------------------------------- VCD
def read_vcd(path, clk_name):
  scopes, kinds, stack = defaultdict(list), {}, []
  ids_wanted, times, vals, vec, last = set(), defaultdict(list), defaultdict(list), {}, {}
  scale = 1
  with open(path) as f:
    for line in f:
      t = line.split()
      if not t:
        continue
      if t[0] == '$timescale':
        ts = t[1] if len(t) > 1 and t[1] != '$end' else next(f).split()[0]
        num = int(re.match(r'\d+', ts).group(0)); unit = ts.lstrip('0123456789')
        scale = num * {'fs': 1, 'ps': 1000, 'ns': 1000000}[unit]
      elif t[0] == '$scope':
        stack.append(t[2]); kinds['.'.join(stack)] = t[1]
      elif t[0] == '$upscope':
        stack.pop()
      elif t[0] == '$var':
        w = int(t[2])
        if w == 1:                            # a scalar: a pin or the clock
          scopes['.'.join(stack)].append((t[4], t[3]))
          ids_wanted.add(t[3])
        elif t[1] == 'wire' and len(t) > 5 and re.fullmatch(r'\[\d+:\d+\]', t[5]):   # a vector pin: per bit
          msb, lsb = map(int, t[5][1:-1].split(':'))
          bits = list(range(msb, lsb - 1, -1)) if msb >= lsb else list(range(msb, lsb + 1))
          vec[t[3]] = (w, [f'{t[3]}[{b}]' for b in bits])
          for b in bits:
            scopes['.'.join(stack)].append((f'{t[4]}[{b}]', f'{t[3]}[{b}]'))
      elif t[0] == '$enddefinitions':
        break
    now = 0
    for line in f:
      c = line[0]
      if c == '#':
        now = int(line[1:]) * scale
      elif c in '01xzXZ':
        k = line[1:].strip()
        if k in ids_wanted:
          times[k].append(now); vals[k].append(c.lower())
      elif c in 'bB':
        v, k = line[1:].split()
        if k in vec:
          w, names = vec[k]
          v = v.lower().rjust(w, v[0] if v[0] in 'xz' else '0')[-w:]
          for ch, nm in zip(v, names):
            if last.get(nm) != ch:
              last[nm] = ch; times[nm].append(now); vals[nm].append(ch)
  return scopes, kinds, times, vals


class Sim:
  def __init__(self, vcd, clk):
    self.scopes, self.kinds, self.times, self.vals = read_vcd(vcd, clk)
    clk_id = next(v for s, l in self.scopes.items() for n, v in l if f'{s}.{n}' == clk)
    want = '0' if CFG['clock']['active_edge'] == 'fall' else '1'
    tt, vv = self.times[clk_id], self.vals[clk_id]
    self.edges = [tt[i] for i in range(1, len(tt)) if vv[i] == want and vv[i - 1] != want]
    self.per = self.edges[1] - self.edges[0]
    self.real_cache = {}

  def real(self, vid):
    """(times, values) of the real value sequence: 0/1 only, a change only when the value differs."""
    if vid not in self.real_cache:
      rt, rv, last = [], [], None
      for t, v in zip(self.times.get(vid, []), self.vals.get(vid, [])):
        if v in '01' and v != last:
          rt.append(t); rv.append(v); last = v
      self.real_cache[vid] = (rt, rv)
    return self.real_cache[vid]

  def last_before(self, ts, t_hi, t_lo):
    """Index of the last entry of sorted ts in [t_lo, t_hi), or None."""
    i = bisect.bisect_left(ts, t_hi) - 1
    return i if i >= 0 and ts[i] >= t_lo else None


# ---------------------------------------------------------------- analysis
def leaves_of(sim, models, top, types):
  """{leaf scope: (cell, inputs {pin: id}, outputs {pin: id}, sync)} for leaf scopes under top. The cell type
  comes from the Verilog sources (types); the pin-name match is only a fallback."""
  children = defaultdict(set)
  for s, k in sim.kinds.items():
    if k == 'module' and '.' in s:
      children[s.rsplit('.', 1)[0]].add(s)
  out, supply = {}, set(CFG['supply_pins'])
  for s, k in sim.kinds.items():
    if k != 'module' or children.get(s) or not s.startswith(top):
      continue
    var = dict(sim.scopes.get(s, []))
    c = (types[s], models[types[s]]) if types.get(s) in models else cell_of(var, models)
    if not c:
      continue
    name, (ins, outs, sync) = c
    base = lambda p: p.split('[', 1)[0]
    out[s] = (name, {p: v for p, v in var.items() if base(p) in ins - supply},
              {p: v for p, v in var.items() if base(p) in outs}, sync)
  return out


def endpoints(sim, leaves, p0, p1):
  """[(needed_fs, arrival_fs, capture_fs, scope, pin, period, x_end_fs)] for every flip-flop data input."""
  res, setup = [], CFG['clock']['setup_ps'] * FS
  for s, (cell, ins, outs, sync) in leaves.items():
    if not sync:
      continue
    ck = next((ins[p] for p in CFG['clock']['clock_pins'] if p in ins), None)
    if ck is None:
      continue
    want = '0' if CFG['clock']['active_edge'] == 'fall' else '1'
    ct, cv = sim.times[ck], sim.vals[ck]
    cedges = [ct[i] for i in range(1, len(ct)) if cv[i] == want and cv[i - 1] != want]
    def arr(n):     # this flip-flop's clock edge in period n (absolute), or None
      i = bisect.bisect_left(cedges, sim.edges[n])
      return cedges[i] if i < len(cedges) and cedges[i] < sim.edges[n] + sim.per else None
    for pin in [q for q in ins if q.split('[', 1)[0] in CFG['clock']['data_pins']]:
      vid = ins[pin]
      rt, _ = sim.real(vid)
      raw_t, raw_v = sim.times.get(vid, []), sim.vals.get(vid, [])
      for n in range(p0, p1):
        c0, c1 = arr(n), arr(n + 1)
        if c0 is None or c1 is None:
          continue
        i = sim.last_before(rt, c1, c0)
        if i is None:
          continue
        a = rt[i] - sim.edges[n]
        cap = c1 - sim.edges[n + 1]
        j = sim.last_before(raw_t, c1, rt[i])          # x/z after the last real change, inside the window
        xe = None
        k = bisect.bisect_left(raw_t, rt[i] + 1)
        while k < len(raw_t) and raw_t[k] < c1:
          if raw_v[k] in 'xz':
            nxt = raw_t[k + 1] if k + 1 < len(raw_t) else c1
            xe = min(nxt, c1) - sim.edges[n]
          k += 1
        res.append((a - cap + setup, a, cap, s, pin, n, xe))
  return res


def out_index(sim, leaves):
  """{time: [(leaf scope, output pin, id)]} of every output change, built once for all walks."""
  outpins = defaultdict(list)
  for s, (cell, ins, outs, sync) in leaves.items():
    for p, vid in outs.items():
      for t in sim.times.get(vid, []):
        outpins[t].append((s, p, vid))
  return outpins


def walk(sim, leaves, outpins, scope, pin, t_end, t_floor, limit=400):
  """[(abs time, leaf scope, pin, cell)] from the endpoint back to a flip-flop output or an input."""
  cell, ins, outs, sync = leaves[scope]
  vid = ins[pin]
  ts = sim.times.get(vid, [])
  i = sim.last_before(ts, t_end + 1, t_floor)
  if i is None:
    return []
  t = ts[i]
  path = [(t, scope, pin, cell)]
  for _ in range(limit):
    hist = list(zip(sim.times.get(vid, []), sim.vals.get(vid, [])))
    hset, drv, sub = set(hist), None, None
    for s, p, ovid in outpins.get(t, []):
      if s == path[-1][1]:                # never the cell whose input is being traced (zero-delay cells)
        continue
      own = list(zip(sim.times[ovid], sim.vals[ovid]))
      if ovid == vid or own == hist:       # the same wire
        drv = (s, p)
        break
      if sub is None and all(e in hset for e in own if e[1] != 'z'):
        sub = (s, p)                       # an active driver of a tri-state node
    drv = drv or sub
    if drv is None:
      break
    s, p = drv
    dcell, dins, douts, dsync = leaves[s]
    path.append((t, s, p, dcell))
    if dsync:
      break
    best = None
    for ip, ivid in dins.items():          # inputs changing at the same instant count: some models have no delay
      its = sim.times.get(ivid, [])
      k = bisect.bisect_right(its, t) - 1
      if k >= 0 and its[k] >= t_floor and (best is None or its[k] > best[0]):
        best = (its[k], ip, ivid)
    if best is None:
      break
    t, ip, vid = best
    path.append((t, s, ip, dcell))
  return path[::-1]


def launch(sim, leaves, path, n):
  """(f, launch offset fs): f = 0 for a path launched by the active (falling) edge that starts period n, 0.5 for
  one launched by the other edge at mid-period; the offset is the start time after that bench edge."""
  t0, s, p, c = path[0]
  ref = t0                               # a bench input: its own change time
  if leaves[s][3]:                       # a flip-flop output: the last change of its clock before the path starts
    ins = leaves[s][1]
    ck = next((ins[q] for q in CFG['clock']['clock_pins'] if q in ins), None)
    if ck is not None:
      ts = sim.times[ck]
      i = bisect.bisect_right(ts, t0) - 1
      if i >= 0:
        ref = ts[i]
  ph = (ref - sim.edges[n]) % sim.per    # near mid-period = launched by the other (rising) edge
  f = 0.5 if sim.per / 4 < ph < 3 * sim.per / 4 else 0.0
  return f, t0 - (sim.edges[n] + f * sim.per)


def needed(f, lc, delay, cap):
  """The shortest period: launch offset + path delay must fit in (1 - f) periods + the capture offset."""
  return (lc + delay - cap) / (1 - f) + CFG['clock']['setup_ps'] * FS


# ---------------------------------------------------------------- sweep
def run_bench(bench, spec_dir):
  """iVerilog with the stimulus in spec_dir, then compare; returns (mismatches, words) or None."""
  P = CFG['paths']
  env = dict(os.environ, VERILOG_SPECS_DIR=str(spec_dir.resolve()) + '/')
  r = subprocess.run([P['python'], 'makeTB.py', bench], cwd=P['verilogparse'], env=env, capture_output=True,
                     text=True, timeout=1800)
  sys.path.insert(0, str(ROOT / 'tools'))
  import bench_list
  y = next((b[3] for b in bench_list.benches() if b[0] == bench), None)
  r = subprocess.run([P['python'], 'tools/arch_vectors.py', 'compare', str(y), str(spec_dir)], cwd=ROOT,
                     capture_output=True, text=True, timeout=600)
  m = re.search(r'(\d+) vectors, (\d+) recorder words, (\d+) mismatches', r.stdout)
  return (int(m.group(3)), int(m.group(1)) * int(m.group(2))) if m else None


def sweep(bench, est_ps, per_ps):
  P = CFG['paths']
  spec = Path(P['simlib']) / 'Testbenches' / bench / 'VerilogSpecs'
  work = ROOT / P['scratch'] / f'{bench}_sweep'
  work.mkdir(parents=True, exist_ok=True)
  for f in (f'{bench}.yml', f'{bench}.expected.yml'):
    shutil.copy2(spec / f, work / f)
  text = (work / f'{bench}.yml').read_text()
  def at(per):
    (work / f'{bench}.yml').write_text(re.sub(r'(?m)^(\s*PER:\s*)\d+(\.\d+)?\s*$', rf'\g<1>{per}', text, count=1))
    return run_bench(bench, work)
  res, step, maxr = {}, CFG['sweep']['resolution_ps'], CFG['sweep']['max_runs']
  hi = int(-(-est_ps * 1.25 // step) * step); lo = int(est_ps * 0.75 // step * step)
  for p in (hi, lo):
    res[p] = at(p)
  runs = 2
  ok = lambda r: r is not None and r[0] == 0
  while not ok(res[hi]) and hi < per_ps and runs < maxr:          # raise hi until it passes
    hi = int(min(per_ps, hi * 1.5) // step * step); res[hi] = at(hi); runs += 1
  while ok(res[lo]) and lo > 5 * step and runs < maxr:             # lower lo until it fails
    lo = int(lo / 1.5 // step * step); res[lo] = at(lo); runs += 1
  while ok(res[hi]) and res[lo] and res[lo][0] > 0 and hi - lo > step and runs < maxr:
    mid = (hi + lo) // 2 // step * step or lo + step
    if mid in (hi, lo):
      mid = lo + step
    res[mid] = at(mid); runs += 1
    if res[mid][0] == 0:
      hi = mid
    else:
      lo = mid
  at(int(round(per_ps)))           # leave the simulation folder as it was (the original PER)
  return hi, lo, res, runs + 1


# ---------------------------------------------------------------- report
def main():
  ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
  ap.add_argument('bench')
  ap.add_argument('--vcd'); ap.add_argument('--top', default='DUT'); ap.add_argument('--periods')
  ap.add_argument('--sweep', action='store_true'); ap.add_argument('--out')
  a = ap.parse_args()
  P = CFG['paths']
  vcd = Path(a.vcd or Path(P['sim_dir']) / f'{a.bench.lower()}_tb.vcd')
  tb = f'TB_{a.bench}'
  sim = Sim(vcd, f'{tb}.CLK')
  top = f'{tb}.{a.bench}.{a.top}' if f'{tb}.{a.bench}.{a.top}' in sim.kinds else f'{tb}.{a.bench}'
  p0, p1 = (map(int, a.periods.split(':')) if a.periods else (CFG['first_period'], len(sim.edges) - 2))
  models = read_models(iverilog_sources(Path(P['sim_dir']), a.bench))
  types = scope_types(sim.kinds, tb, tb, P['sim_dir'], a.bench)
  leaves = leaves_of(sim, models, f'{tb}.{a.bench}', types)   # the whole bench: recorders are endpoints too
  untyped = sum(1 for s in leaves if s not in types)
  if untyped:
    print(f'note: {untyped} leaf instance(s) typed by pin names only (no Verilog source found)')
  eps = endpoints(sim, leaves, p0, p1)
  if not eps:
    sys.exit('no flip-flop data input with a change in the periods analysed')
  eps.sort(key=lambda e: e[1] - e[2], reverse=True)   # by arrival - own capture clock (a first estimate)
  per_ep, cands = defaultdict(int), []
  for e in eps:                                       # each endpoint's latest periods, then the latest overall
    if per_ep[(e[3], e[4])] < CFG['walk']['periods_per_endpoint']:
      per_ep[(e[3], e[4])] += 1; cands.append(e)
  cands = cands[:CFG['walk']['candidates']]
  outpins = out_index(sim, leaves)
  walked = []
  for _, arr, cap, scope, pin, n, _x in cands:
    pth = walk(sim, leaves, outpins, scope, pin, sim.edges[n] + arr, sim.edges[n])
    if not pth:
      continue
    f, lc = launch(sim, leaves, pth, n)
    walked.append((needed(f, lc, sim.edges[n] + arr - pth[0][0], cap), arr, cap, scope, pin, n, f, lc, pth))
  walked.sort(key=lambda w: w[0], reverse=True)
  need, arr, cap, scope, pin, n, f, lc, path = walked[0]
  ps = lambda fs: f'{fs / FS:.1f}'
  bscope = f'{tb}.{a.bench}'
  rel = lambda s: (s[len(top) + 1:] if s.startswith(top + '.') else       # inside the DUT: from the DUT
                   s[len(bscope) + 1:] if s.startswith(bscope + '.') else s)  # elsewhere in the bench: from the bench
  e0 = sim.edges[n]
  cell_rows, prev = [], None
  for t, s, p, c in path:
    cell_rows.append(setTmplt(CFG['cell_row'], dict(t=ps(t - e0), pin=f'{rel(s)}.{p}', cell=c,
                                                    dt='' if prev is None else ps(t - prev))))
    prev = t
  runs = []                                  # consecutive runs of one top-level block along the path
  for t, s, p, c in path:
    b = rel(s).split('.')[0]
    if runs and runs[-1][0] == b:
      runs[-1][1] = t; runs[-1][2].add(c)
    else:
      runs.append([b, t, {c}])
  block_rows, prev = [], e0
  for b, t, cells in runs:
    cells = sorted(cells)
    block_rows.append(setTmplt(CFG['block_row'], dict(block=b, cell=', '.join(cells) if len(cells) <= 2 else
                                                     f'{len(cells)} cell types', t=ps(t - e0), dt=ps(t - prev))))
    prev = t
  seen, next_rows = {(scope, pin)}, []
  for w in walked[1:]:
    if (w[3], w[4]) in seen:
      continue
    seen.add((w[3], w[4]))
    next_rows.append(setTmplt(CFG['next_row'], dict(pin=f'{rel(w[3])}.{w[4]}', period=w[5], arr=ps(w[1]),
                                                   launch=CFG['launch_word'][str(w[6])], need=ps(w[0]))))
    if len(next_rows) == CFG['next_endpoints']:
      break
  xs = [e for e in eps if e[6] is not None]
  if xs:
    xw = max(xs, key=lambda e: e[6] - e[2])
    x_text = setTmplt(CFG['x_text'], dict(n=len({(e[3], e[4]) for e in xs}), pin=f'{rel(xw[3])}.{xw[4]}',
                                          end=ps(xw[6]), period=xw[5], per_x=ps(xw[6] - xw[2])))
  else:
    x_text = CFG['x_none']
  sweep_line = CFG['sweep_none']
  if a.sweep:
    hi, lo, res, nruns = sweep(a.bench, need / FS, sim.per / FS)
    lo_failed = bool(res.get(lo)) and res[lo][0] > 0
    if lo_failed:
      sweep_line = setTmplt(CFG['sweep_line'], dict(nruns=nruns, **{'pass': hi}, fail=lo, fail_n=res[lo][0],
                                                    words=res[lo][1]))
    else:
      sweep_line = setTmplt(CFG['sweep_nofail'], dict(nruns=nruns, lo=min(res)))
    if lo_failed and hi < need / FS:
      sweep_line += CFG['sweep_luck']
  start = f'{rel(path[0][1])}.{path[0][2]}' if path else '?'
  rep = setTmplt(CFG['report'], dict(
      bench=a.bench, dut=f"{top.rsplit('.', 1)[-1]} = {types.get(top, '?')}", vcd=vcd, per=ps(sim.per), p0=p0, p1=p1 - 1,
      models=', '.join(Path(m).name for m in P['models']), est=ps(need),
      formula=setTmplt(CFG['formula'][str(f)], dict(arr=ps(arr), cap=ps(cap), lc=ps(lc), d=ps(sim.edges[n] + arr - path[0][0]),
                                                   setup=CFG['clock']['setup_ps'])),
      setup=CFG['clock']['setup_ps'], endpoint=f'{rel(scope)}.{pin}', period=n, sweep_line=sweep_line,
      start=start, block_rows='\n'.join(block_rows), cell_rows='\n'.join(cell_rows),
      next_rows='\n'.join(next_rows), x_text=x_text))
  out = Path(a.out or ROOT / P['out_dir'] / f'{a.bench}.md')
  out.parent.mkdir(parents=True, exist_ok=True)
  out.write_text(rep)
  print(rep)
  print(f'written: {out}')


if __name__ == '__main__':
  main()
