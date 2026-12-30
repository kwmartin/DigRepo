"""Arch Sim: simulate an iVerilog bench with the architectural simulation, functional or with timing and power.

  vy tools/arch_run.py BENCH --mode functional|timing [--engine swift|python|julia|rust] [--no-iverilog-check] [--save NODE,...] [--fresh]

Run from the CarrySave root. Called by the Sim UI (SimLib run_sim_ui.py, Simulators `Arch Sim` and
`Arch Sim + Timing`); plan ~/.claude/plans/arch-sim-simulator-ui.md, Part A (designer 2026-12-14). Steps:
1. the netlist, as Run Simulation makes it for iVerilog, without running iVerilog (SimLib tools/iv_run.py --no-run);
2. the port (tools/port_bench.py). With check_iverilog in arch_run.yaml (off since 2026-12-22, designer) a timing run
   also compares with the last iVerilog run, check (c), when that run used this schematic and this stimulus;
3. the functional run (Struct, lib/arch_netlist.py), periods from the stimulus's FinishTime, written as
   <bench>_arch.vcd in iVerilog's scopes (TB_<bench>.<bench>.<net>); a period's changes at its input-change time
   (zero delay), with the nets inside instances (inner_nets);
4. timing mode: tools/tp_inventory.py (a cell without data stops, exit 3, rule 1 of timing_power.md) beside
   tools/tp_run.py (its reports in out/tp/<cell>/) in the engine (a port: tp_run.py --port), and the VCD is rewritten
   with every net's change at its time from that engine's net changes (one change per net per half-period: glitches
   are not simulated, rule 2). An engine not in timed_events (tools/arch_run.yaml) runs this step in the first one
   listed there. The functional run of step 3 uses the engine itself (all four, 2026-12-24): when Julia or Rust cannot run,
   the simulation stops and says why (exit 2); another language is never used in its place.
Steps 1 and 2 are reused when no file they read has changed (ready(); `inputs` in arch_run.yaml; --fresh runs them).
In timing mode the functional run is made only when the timing step cannot run: tp_run.py checks every value with Struct.
The waveform file is replaced only when the run ends, so a viewer showing the last run is not told that it is out of
date while this one runs. --save (the Sim UI, Save All Nodes not ticked): only these nodes, or everything below an
instance, named as in the viewer (TB_<bench>.<bench>.X1.ACM); the bench's own ports always.
The checks that use Struct (against iVerilog, and F3) run in Swift unless the engine is python.
Exit: 0 done; 1 differences (against iVerilog, or F3); 2 stopped before simulating; 3 cells without timing data.
"""
import argparse, fnmatch, hashlib, json, os, subprocess, sys, time
from pathlib import Path
from string import Template
import yaml

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / 'lib')); sys.path.insert(0, str(ROOT / 'tools'))
import fast_yaml                         # noqa: E402,F401  (yaml.safe_load with libyaml)
from arch_netlist import Struct, _split  # noqa: E402
import port_bench, swift_struct, tp_power_tree, tp_run  # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
from copy_folders import load_cfg            # noqa: E402
CFG = load_cfg(Path(__file__).with_suffix('.yaml'))
MSG = CFG['msg']
say = lambda key, **d: print(setTmplt(MSG[key], d), flush=True)


def run(step, cmd, bench, ok=(0,), cwd=None):
  r = subprocess.run(cmd, cwd=cwd)
  if r.returncode not in ok:
    say('stopped', bench=bench, step=step, code=r.returncode)
    sys.exit(1 if r.returncode == 1 else 2)
  return r.returncode


def inputs_now(bench):
  """{file: [time ns, size]} of every file steps 1 and 2 may read (`inputs` in arch_run.yaml)."""
  c, out = CFG['inputs'], {}
  suf = tuple(c['suffixes'])
  def scan(d, deep):
    for e in os.scandir(d):
      if e.is_dir():
        if deep and e.name not in ('.git', '__pycache__') and not e.is_symlink():
          scan(e.path, deep)
      elif e.name.endswith(suf) and e.is_file():
        st = e.stat(); out[e.path] = [st.st_mtime_ns, st.st_size]
  trees = [os.path.abspath(d) for d in c['trees'] if os.path.isdir(d)]       # a DigRepo copy lacks some of them
  for d in trees:
    if not any(d.startswith(t + '/') for t in trees):
      scan(d, True)
  for d in c['folders']:
    if os.path.isdir(d):
      scan(d, False)
  for f in c['files']:
    f = setTmplt(f, dict(bench=bench))
    out[f] = [os.stat(f).st_mtime_ns, os.stat(f).st_size] if os.path.exists(f) else None
  return out


def made_now(bench):
  """{file: SHA-256} of what steps 1 and 2 make: the compiled bench source and the ported netlists."""
  sub = dict(bench=bench, lbench=bench.lower())
  fs = [Path(port_bench.CFG['sim_dir']) / f'{bench}_tb.v']
  for d in ('master_dir', 'copy_dir'):
    fs += sorted(Path(setTmplt(port_bench.CFG[d], sub)).glob('*.yml'))
  return {str(f): sha(f) for f in fs}


def sha(f):
  return hashlib.sha256(Path(f).read_bytes()).hexdigest() if Path(f).exists() else None


class Vcd:
  """A VCD in iVerilog's scopes: TB_<bench> holds the bench's ports, TB_<bench>.<bench> every net (sub-scopes for
  nets inside instances, path a/b/n). Times in fs (iVerilog's timescale)."""
  def __init__(self, bench, widths, ports, aliases=None):
    """aliases {name: (net, lo, width)}: an instance pin shown in its instance's scope as bits lo.. of a net
    (pin_aliases; designer 2026-12-14: the viewer asks for TST_INCA.INC_6.A as iVerilog dumps it)."""
    self.bench, self.ports, self.ids, self.lines = bench, ports, {}, []
    self.al = {a: x for a, x in (aliases or {}).items() if x[0] in widths and a not in widths}
    self.w = {**widths, **{a: x[2] for a, x in self.al.items()}}
    self.of = {}
    for a, (n, lo, wd) in self.al.items():
      self.of.setdefault(n, []).append((a, lo, wd))
  def _id(self, k):
    s, k = '', k + 1
    while k:
      k, r = divmod(k - 1, 94)
      s += chr(33 + r)
    return s
  def header(self):
    tree = {}
    for n in self.w:
      *path, leaf = n.split('/')
      d = tree
      for p in path:
        d = d.setdefault(p, {})
      d[leaf] = n
    out = ['$timescale 1fs $end', f'$scope module TB_{self.bench} $end']
    def var(n, leaf):
      if n not in self.ids:
        self.ids[n] = self._id(len(self.ids))
      w = self.w[n]
      return f'$var wire {w} {self.ids[n]} {leaf}' + (f' [{w - 1}:0]' if w > 1 else '') + ' $end'
    pid = {}
    for n in self.ports:
      out.append(var(n, n)); pid[n] = self.ids[n]
    out.append(f'$scope module {self.bench} $end')
    def walk(d):
      for k, v in d.items():
        if isinstance(v, dict):
          out.append(f'$scope module {k} $end'); walk(v); out.append('$upscope $end')
        elif v in pid:                       # a port: the same variable, a second reference
          out.append(f'$var wire {self.w[v]} {pid[v]} {k}' + (f' [{self.w[v] - 1}:0]' if self.w[v] > 1 else '') + ' $end')
        else:
          out.append(var(v, k))
    walk(tree)
    out += ['$upscope $end', '$upscope $end', '$enddefinitions $end']
    return out
  def value(self, n, v):
    return (f'{v}{self.ids[n]}' if self.w[n] == 1 else f'b{v:b} {self.ids[n]}')
  def write(self, path, events):
    """events: [(time ps, net, value)], any order; the first value of each net at time 0 is its start."""
    head = self.header()
    body, cur = [], None
    for t, n, v in sorted(events, key=lambda e: e[0]):
      fs = int(round(t * 1000))
      if fs != cur:
        body.append(f'#{fs}'); cur = fs
      body.append(self.value(n, v))
      for a, lo, wd in self.of.get(n, ()):
        body.append(self.value(a, (v >> lo) & ((1 << wd) - 1)))
    Path(path).write_text('\n'.join(head + body) + '\n')


def pin_aliases(top):
  """{inst/path/PIN: (net, lo, width)} for every instance pin of the ported netlist TOP and its sub-cell files
  (`file:`), nets named as in the flat graph (inst/path/NET); a pin wired to a constant or a concatenation is left out."""
  import re, yaml
  out = {}
  def walk(f, pre):
    d = yaml.safe_load(Path(f).read_text())
    cells = d.get('cells') or {}
    for i in d.get('instances') or []:
      c = cells.get(i['cell']) or {}
      for pin, e in (i.get('pins') or {}).items():
        m = re.fullmatch(r'(\w+)(?:\[(\d+)(?::(\d+))?\])?', str(e))
        if not m:
          continue
        hi = m[2]; lo = m[3] if m[3] is not None else hi
        out[f"{pre}{i['name']}/{pin}"] = (pre + m[1], int(lo or 0), (int(hi) - int(lo) + 1) if hi else None)
      if c.get('file'):
        walk(Path(f).parent / c['file'], f"{pre}{i['name']}/")
  walk(top, '')
  return out


def widths_aliases(al, widths):
  """Each pin resolved to a net of the flat graph: a pin wired to a port of its cell goes through that port's own
  pin one level up (INC_6/INC_1/A = INC_6/A[7:4] = A[7:4]); an unsliced pin takes its net's width."""
  out = {}
  def res(a, depth=0):
    if a in out or depth > 50:
      return out.get(a)
    n, lo, wd = al[a]
    if n in widths:
      r = (n, lo, wd if wd else widths[n])
    elif n in al and (up := res(n, depth + 1)):
      r = (up[0], up[1] + lo, wd if wd else up[2])
    else:
      return None
    out[a] = r
    return r
  for a in al:
    res(a)
  return out


def wanted(save, bench):
  """keep(net): whether --save asks for net X1/ACM; None = every net. The names' bench scopes are dropped."""
  if not save:
    return None
  pre = f'TB_{bench}.{bench}.'
  want = {n.removeprefix(pre).split('[')[0].replace('.', '/') for n in save}
  return lambda n: any(n[:i] in want for i in [len(n)] + [i for i, c in enumerate(n) if c == '/'])


def kept(widths, aliases, ports, keep):
  """widths and aliases reduced to what keep asks for, the ports, and the nets the kept aliases are slices of."""
  if keep is None:
    return widths, aliases
  al = {a: x for a, x in aliases.items() if keep(a)}
  src = {x[0] for x in al.values()} | set(ports)
  return {n: w for n, w in widths.items() if n in src or keep(n)}, al


def inner_nets(s, res, swift, need=None):
  """Nets inside instances, all levels: ({path/net: width}, one {path/net: value} per period). Struct returns only its
  own nets; each inner cell with a netlist of its own (`file:`) is the same step() on its pin values, so it is run
  again on the values its parent gave those pins (TST_CORDIC4, 2026-12-17: 290 cells, outputs equal, 0 differences).
  Instance arrays (name[hi:lo]) are left out. need(path): whether anything in that instance is wanted."""
  widths, vals = {}, [{} for _ in res]
  bit = lambda v, r: r[1] if r[0] == '1' else (v[r[0]] >> r[1]) & 1
  def walk(s, res, pre):
    for it in s.insts:
      cell = it['b']['cell']; c = s.y['cells'][cell]
      if 'file' not in c or 'model' in c or it['n'] != 1:
        continue
      sub, path = s.sub(cell), f"{pre}{it['b']['name']}/"
      if need and not need(path):
        continue
      sub.swift = swift
      ins = {k: ch[0] for k, ch in it['con'].items() if it['pins'][k][1] == 'in'}
      r = sub.run_cycles([_split({k: sum(bit(v, x) << i for i, x in enumerate(ch)) for k, ch in ins.items()}, sub)
                          for v in res])
      for n, w in sub.width.items():
        widths[path + n] = w
      for d, x in zip(vals, r):
        d.update({path + n: v for n, v in x.items()})
      walk(sub, r, path)
  walk(s, res, '')
  return widths, vals


def functional(bench, spec, top, engine, inner=False, need=None):
  s = Struct(top, swift={'swift': True, 'python': False}.get(engine, engine))   # 'julia', 'rust': that port, or PortError
  per, vecs = tp_run.read_bench(spec, s.inputs)
  t0 = time.time()
  res = s.run_cycles([v for v, _ in vecs])
  secs = time.time() - t0
  s.inner = {}
  if inner:
    if len(vecs) > CFG['inner_max_periods']:
      say('inner_skipped', n=len(vecs), most=CFG['inner_max_periods'])
    else:
      say('inner', bench=bench)
      s.inner, vals = inner_nets(s, res, s.swift, need)
      res = [{**d, **r} for d, r in zip(vals, res)]
  events, prev = [], {}
  for k, ((inp, tin), r) in enumerate(zip(vecs, res)):
    changed = [i for i in s.inputs if prev.get(i) != inp[i]]
    tk = k * per + (min(tin[i] for i in changed) if changed and k else 0.0)
    for n, v in {**r, **inp}.items():
      if prev.get(n) != v:
        t = k * per + tin[n] if n in inp and k else tk
        events.append((t, n, v)); prev[n] = v
  return s, per, len(vecs), events, secs


def timed_events(changes, widths):
  """The Python engine's per-bit changes as bus values: bit 'n[j]' of a net n; nets inside instances keep their
  path (a/b/n). Each change flips its bit (one transition per net per half)."""
  per, bits = changes['per'], {b: v for b, v in sorted(changes['init'].items()) if b.endswith(']')}   # sorted: one VCD for every engine
  bus = lambda b: b[:b.rindex('[')]
  w = {}
  for b in bits:
    n = bus(b); w[n] = max(w.get(n, 1), int(b[b.rindex('[') + 1:-1]) + 1)
  val = {n: 0 for n in w}
  for b, v in bits.items():
    val[bus(b)] |= v << int(b[b.rindex('[') + 1:-1])
  events = [(0.0, n, v) for n, v in val.items()]
  for k, h, b, t in sorted((e for e in changes['events'] if e[2] in bits), key=lambda e: (e[0] * per + e[3], e[2])):
    n, j = bus(b), int(b[b.rindex('[') + 1:-1])
    val[n] ^= 1 << j
    events.append((k * per + t, n, val[n]))
  return w, events


def deeper_tree(text, tree_file):
  """tp_run.py's output with its power tree (min_depth levels) printed as deep as fits in max_lines (arch_run.yaml)."""
  c = CFG['power_tree']
  tree = yaml.safe_load(Path(tree_file).read_text())
  show = lambda d: tp_power_tree.show(tree, d, 0, 'name')
  first = best = show(c['min_depth'])
  d = c['min_depth']
  while True:
    d += 1
    t = show(d)
    if t == best or len(t.splitlines()) > c['max_lines']:
      break
    best = t
  return text.replace(first, best)


def main():
  ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
  ap.add_argument('bench')
  ap.add_argument('--mode', choices=('functional', 'timing'), required=True)
  ap.add_argument('--engine', choices=('swift', 'python', 'julia', 'rust'), default='swift')
  ap.add_argument('--no-iverilog-check', action='store_true')
  ap.add_argument('--save', default='', help='nodes or instances to save, comma-separated (default: every net)')
  ap.add_argument('--fresh', action='store_true', help='make the netlist, the port and the iVerilog check again')
  ap.add_argument('--power-from', type=int, metavar='K', help='timing mode: count power from period K on (tools/tp_run.py)')
  ap.add_argument('--power-periods', type=int, metavar='N', help='timing mode: count power over N periods')
  a = ap.parse_args()
  b, lb = a.bench, a.bench.lower()
  sub = dict(bench=b, lbench=lb)
  engine = a.engine
  if engine not in CFG['engines'][a.mode]:
    engine = CFG['engines'][a.mode][0]
    say('fallback', engine=a.engine, mode=a.mode, used=engine)
  fengine = engine                          # the functional run's engine (step 3)
  if fengine not in CFG['engines']['functional']:
    fengine = CFG['engines']['functional'][0]
    say('fallback', engine=engine, mode='functional', used=fengine)
  # Struct in the port's check and in F3: Swift unless Python was chosen (Python took 74 s each, TST_CORDIC4)
  os.environ['CARRYSAVE_SWIFT'] = '0' if engine == 'python' else '1'
  save = [n for n in a.save.split(',') if n]
  keep = wanted(save, b)
  names = [n.removeprefix(f'TB_{b}.{b}.').replace('.', '/') + '/' for n in save]
  need = (lambda path: any(n.startswith(path) or path.startswith(n) for n in names)) if save else None
  py = CFG['python']
  # 1. the netlist, without running iVerilog
  ready_f = ROOT / 'out' / 'arch' / lb / 'ready.json'
  ready = json.loads(ready_f.read_text()) if ready_f.exists() and not a.fresh else {}
  before = inputs_now(b)
  same = bool(ready) and ready['inputs'] == before and ready['made'] == made_now(b)
  if not same:
    say('netlist', bench=b)
    run('netlist', [py, 'tools/iv_run.py', b, '--no-run'], b, cwd=CFG['simlib'])
  # 2. the port; timing mode: check (c) against the last iVerilog run when it is current
  spec = Path(setTmplt(port_bench.CFG['spec'], sub))
  src = Path(port_bench.CFG['sim_dir']) / f'{b}_tb.v'
  vcd_iv = Path(port_bench.CFG['sim_dir']) / f'{lb}_tb.vcd'
  compare = a.mode == 'timing' and CFG['check_iverilog'] and not a.no_iverilog_check
  if compare:
    sch = port_bench.schematic_of(src, b)
    why = (f'no iVerilog run ({vcd_iv})' if not vcd_iv.exists() else
           f'{spec.name} is newer than the iVerilog run' if spec.stat().st_mtime > vcd_iv.stat().st_mtime else
           f'{sch.name} is newer than the iVerilog run' if sch and sch.stat().st_mtime > vcd_iv.stat().st_mtime else None)
    if why:
      say('stale', why=why); compare = False
  checked = [sha(spec), vcd_iv.stat().st_mtime_ns, vcd_iv.stat().st_size] if compare else None
  if same and (not compare or ready.get('checked') == checked):
    say('reused', bench=b, when=ready['when'], check=' and the check against iVerilog' if compare else '')
  else:
    say('port', bench=b, opt='' if compare else ' --no-compare')
    run('port' + (' and iVerilog check' if compare else ''),
        [py, 'tools/port_bench.py', b] + (['--if-current'] if compare else ['--no-compare']) + (['--no-check'] if same else []), b)
    after = inputs_now(b)
    edited = [f for f in {*before, *after} if before.get(f) != after.get(f)
              and not any(fnmatch.fnmatch(f, p) for p in CFG['inputs']['written'])]
    if edited:                              # changed while the steps ran: not known which version they read
      ready_f.unlink(missing_ok=True)
    else:
      ready_f.parent.mkdir(parents=True, exist_ok=True)
      ready_f.write_text(json.dumps({'when': time.strftime('%Y-%m-%d %H:%M:%S'), 'checked': checked, 'made': made_now(b), 'inputs': after}))
  top = Path(setTmplt(port_bench.CFG['master_dir'], sub)) / f'{lb}.yml'
  arch_vcd = Path(setTmplt(CFG['arch_vcd'], sub))
  al = pin_aliases(top)

  def write_functional():
    """Step 3: the functional run and its waveforms."""
    s, per, n, events, secs = functional(b, spec, top, fengine, inner=True, need=need)
    ports = s.inputs + s.outputs
    # an inner cell's pin wired to a net or a slice is an alias of it; its other nets are written as their own
    w = dict(s.width); wa = widths_aliases(al, {**w, **{n: x for n, x in s.inner.items() if n not in al}})
    w.update({n: x for n, x in s.inner.items() if n not in wa})
    w, wa = kept(w, wa, ports, keep)
    Vcd(b, w, ports, wa).write(part, [e for e in events if e[1] in w])
    part.replace(arch_vcd)
    say('functional', bench=b, n=n, per=f'{per:g}', engine=fengine, secs=f'{secs:.2f}', vcd=arch_vcd)
  part = arch_vcd.with_suffix('.part')       # renamed when complete
  if a.mode == 'functional':
    write_functional()
    return 0
  # 4. timing and power
  # cells simulated as another circuit with the same function (port_bench.yaml): their timing and power are not the drawn cell's
  subst = [m['pattern'] for k in ('rom_models', 'structural_models') for m in port_bench.CFG[k]
           if m.get('not_as_drawn') and (top.parent / f"{m['pattern'].lower()}.yml").exists()]
  if subst: say('not_as_drawn', cells=', '.join(subst))
  if engine not in CFG['timed_events']:     # no per-net change times from this engine
    say('timing_in_python', engine=engine, used=CFG['timed_events'][0])
    engine = CFG['timed_events'][0]
  say('timing', bench=b, engine=engine)
  nc = ROOT / setTmplt(CFG['net_changes'], sub)
  cmd = [py, 'tools/tp_run.py', str(top), str(spec), '--periods', '0', '--top', '0', '--order', 'name',
         '--depth', str(CFG['power_tree']['min_depth'])]
  nc.parent.mkdir(parents=True, exist_ok=True)
  cmd += ['--net-changes', str(nc)] + ([] if engine == 'python' else ['--port', engine])
  for opt, v in (('--power-from', a.power_from), ('--power-periods', a.power_periods)):
    cmd += [] if v is None else [opt, str(v)]
  tp = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)   # shown when it ends
  inv = subprocess.run([py, 'tools/tp_inventory.py', str(top)], capture_output=True, text=True)
  inv_out = inv.stdout + inv.stderr
  if inv.returncode:
    tp.kill(); tp.wait()
    lines = [ln.strip() for ln in inv_out.splitlines() if 'MISSING' in ln or 'missing' in ln]
    est = ', '.join(f'{c} {t:g} s' for c, t in CFG['characterized_s'].items())
    write_functional()
    say('missing', bench=b, cells='\n'.join(lines) or inv_out.strip(), estimate=f'measured before: {est}')
    return 3
  out, code = tp.communicate()[0], tp.returncode
  if 'registering it' in inv_out:           # the inventory added a flip-flop tp_run.py had not seen
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    out, code = r.stdout, r.returncode
  if not code:
    out = deeper_tree(out, ROOT / tp_run.CFG['out_dir'] / lb / 'power_tree.yaml')
  print(out, end='', flush=True)
  if code:
    write_functional()
    say('stopped', bench=b, step='timing (tools/tp_run.py)', code=code)
    return 1
  s = Struct(top)
  w, ev = timed_events(json.loads(nc.read_text()), s.width)
  tports = [p for p in s.inputs + s.outputs if p in w]
  w, wa = kept(w, widths_aliases(al, w), tports, keep)
  ev = [e for e in ev if e[1] in w]
  Vcd(b, w, tports, wa).write(part, ev)
  part.replace(arch_vcd)
  say('timed_vcd', bench=b, events=len(ev) - len(w), vcd=arch_vcd)
  return 0


if __name__ == '__main__':
  try:
    sys.exit(main())
  except swift_struct.PortError as e:
    say('port_failed', bench=sys.argv[1], why=e)
    sys.exit(2)
