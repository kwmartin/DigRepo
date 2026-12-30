"""Port a bench simulated in iVerilog to the architectural simulation (Struct, lib/arch_netlist.py) and check it.

  vy tools/port_bench.py BENCH [--spec FILE] [--vcd FILE] [--no-compare] [--if-current]      (CarrySave root)

Run the bench in iVerilog first (run_sim_ui, or verilogParse makeTB.py). Then, with iVerilog as the reference:
1. The circuit iVerilog compiled (~/.xschem/simulations/<bench>_tb.v; modules not in it from ver_lib) is walked
   from the bench module BENCH down. Each sub-module becomes, in this order of preference:
   a word-level model (tools/port_bench.yaml word_models: e.g. KM_INC4 -> inc), with its gate expansion as the
   cell's `file` (Struct(..., use_models=False) uses it); a structural model written by hand (port_bench.yaml structural_models:
   QD_BUS21, a behavioural recorder); a ROM (rom_models: QD_ROM20, its words read from its Verilog); a built-in model (tools/v2struct.py MODEL_OF); its own
   structural YAML (a module with instances, recursively); or, for a logic gate, a `lut` cell whose truth table
   comes from the gate's own Verilog (tools/gate_luts.py).
2. Every word model is certified against its cell's gate expansion (exhaustive up to exhaustive_bits input bits,
   random beyond), once per source version; recorded in lib/port_certified.yaml. A word model that fails is not
   used: the cell is simulated gate by gate, and the failure is reported.
3. The YAMLs are written to SimLib dsp/ported/<bench>/ (master) and copied to CarrySave dsp/ported/<bench>/.
4. Struct runs the bench's stimulus (its VerilogSpecs, tools/tp_run.py read_bench) one period per bench period;
   every output of the bench module is compared with iVerilog's value read from the dump just before the period
   ends (before its clock edge). Success: 0 differences in every period (designer, 2026-12-14). First the dump's
   own clock and inputs are checked against the stimulus (other_stimulus): a run with another one is not compared.

Plan: ~/.claude/plans/port-bench-iverilog-to-struct.md. Procedure: docs/procedures/add_circuit.md.
"""
import functools
import argparse, datetime, hashlib, random, re, shutil, subprocess, sys
from pathlib import Path
from string import Template

import yaml

sys.path.insert(0, str(Path.cwd() / 'lib'))
sys.path.insert(0, str(Path.cwd() / 'tools'))
import fast_yaml                             # noqa: E402,F401  (yaml.safe_load with libyaml)
from arch_netlist import ALOAD, CLEAR, PARALLEL_MODELS, STD28, SUPPLY, Struct, model_out, parse_sym, pinkey   # noqa: E402
from arch_vcheck import expand, split_top    # noqa: E402
import gate_luts                             # noqa: E402
import v2struct                              # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
from copy_folders import load_cfg            # noqa: E402
CFG = load_cfg(Path(__file__).with_suffix('.yaml'))


@functools.lru_cache(maxsize=None)           # 2,008 calls on TST_CORDIC4, each reading the whole bench source
def module_text(name, bench_src):
  """(file, text) holding `module NAME`: the compiled bench source first, then ver_lib."""
  for f in (bench_src, Path(CFG['ver_lib']) / f'{name}.v'):
    if f.exists():
      t = f.read_text(errors='replace')
      if re.search(rf'^module {name}\b', t, re.M): return f, t
  return None, None


@functools.lru_cache(maxsize=None)
def instances(name, bench_src):
  f, t = module_text(name, bench_src)
  if t is None: return None
  return [mod for mod, _, _ in v2struct.module(t, name)[2]]


def net_check(top, bench_src):
  """Nets driven by two outputs, and nets read but driven by nothing (cell_check.md checks A2, A4), in TOP and
  every module below it that the compiled bench source defines; one line per finding. iVerilog accepts both
  silently (x where two drivers disagree, z on an undriven net)."""
  idx, found, seen, todo = v2struct.sym_index(), [], set(), [top]
  while todo:
    name = todo.pop()
    if name in seen: continue
    seen.add(name)
    f, t = module_text(name, bench_src)
    if t is None: continue
    ports, wires, insts = v2struct.module(t, name)
    drawn = v2struct.placed(t, name)
    drv, read, par = {}, {}, {}           # par: driver -> (model, its inputs) for buf / inv
    for d, n, dims in ports:
      if n == SUPPLY or n in ('VDD', 'VSS'): continue
      bits = ([n] if not dims else [f'{n}[{k}]' for k in range(dims[0])] if len(dims) == 1
              else [f'{n}[{k}][{j}]' for k in range(dims[0]) for j in range(dims[1])])   # 2-D: D[15:0][23:0]
      for b in bits:
        if d == 'input': drv.setdefault(b, []).append(f'input port {n}')
        else: read.setdefault(b, []).append(f'output port {n}')
    for mod, iname, args in insts:
      if mod not in idx: continue
      if instances(mod, bench_src) and not structural_model(mod): todo.append(mod)    # a modelled module's own wiring is not simulated
      spins = parse_sym(STD28 / v2struct.symbol_of(mod, iname, idx, drawn))
      av = v2struct.by_pin([pinkey(q['name']) for q in spins], args)
      order = [(pinkey(q['name'])[0], q['dir']) for q in spins]
      ins = tuple(b for (k, d), bits in zip(order, av) if d == 'in' and k != SUPPLY for b in bits)
      for (k, d), bits in zip(order, av):
        if k == SUPPLY: continue
        for b in bits:
          if b in ('VDD', 'VSS') or "'b" in b: continue
          (drv if d == 'out' else read).setdefault(b, []).append(f'{iname}.{k}')
          if d == 'out' and builtin(mod) in PARALLEL_MODELS: par[f'{iname}.{k}'] = (builtin(mod), ins)
    for b, ds in sorted(drv.items()):
      # buffers or inverters in parallel, all on the same input, are one stronger driver (Struct allows them:
      # lib/arch_netlist.py PARALLEL_MODELS; KM_COEFF_GEN6's five BUFFR on CLKB)
      if len(ds) > 1 and not (all(x in par for x in ds) and len({par[x] for x in ds}) == 1): found.append(f'{name}: net {b} driven by {len(ds)}: {", ".join(ds)}')
    for b, rs in sorted(read.items()):
      if b not in drv: found.append(f'{name}: net {b} read by {", ".join(rs[:4])}{" ..." if len(rs) > 4 else ""} but driven by nothing')
  return found


def schematic_of(bench_src, name):
  m = re.search(rf'// sch_path: (\S+/{name}\.sch)', bench_src.read_text(errors='replace'))
  return Path(m[1]) if m else None


def word_model(mod):
  return next((w['model'] for w in CFG['word_models'] if re.fullmatch(w['pattern'], mod)), None)


def structural_model(mod):
  """The structural YAML text of a module that Verilog describes by behaviour (structural_models in port_bench.yaml), or None."""
  return next((setTmplt(w['text'], {'name': mod}) for w in CFG['structural_models'] if re.fullmatch(w['pattern'], mod)), None)


def rom_model(mod, bench_src):
  """The structural YAML text of a ROM (rom_models in port_bench.yaml), or None if MOD is not one. Its words are read from
  the lines `rom[i] = N'dV;` of its Verilog module, so they are written in one place only. Each output bit is 2^(a-4)
  16-to-1 multiplexers whose data are the words' bits, one more on their outputs, then `latency` registers."""
  w = next((r for r in CFG['rom_models'] if re.fullmatch(r['pattern'], mod)), None)
  if w is None: return None
  f, t = module_text(mod, bench_src)
  if t is None: raise ValueError(f'{mod}: no Verilog module, so no ROM words')
  body = re.search(rf'^module {mod}\b.*?^endmodule', t, re.S | re.M)[0]
  found = re.findall(r"\brom\[(\d+)\]\s*=\s*(\d+)'d(\d+)\s*;", body)
  words = {int(i): int(v) for i, _, v in found}
  n, width = w['words'], w['width']
  if len(found) != n or set(words) != set(range(n)) or {int(b) for _, b, _ in found} != {width} or max(words.values()) >> width:
    raise ValueError(f'{mod} ({f}): expected rom[0] to rom[{n - 1}], once each, {width} bits; found {len(found)} words')
  rows = []
  for addr, out in w['ports'].items():
    for b in range(width):
      for k in range(n // 16):
        bits = ''.join(str(words[16 * k + j] >> b & 1) for j in reversed(range(16)))
        rows.append(setTmplt(w['first'], dict(addr=addr, out=out, b=b, k=k, bits=bits)))
      rows.append(setTmplt(w['second'], dict(addr=addr, out=out, b=b)))
    for r in range(w['latency']):
      rows.append(setTmplt(w['register'], dict(out=out, r=r, src=f'{out}_M' if r == 0 else f'{out}_R{r - 1}',
                                               dst=out if r == w['latency'] - 1 else f'{out}_R{r}')))
  return setTmplt(w['text'], {'name': mod, 'src': f, 'instances': ''.join(rows).rstrip()}) + '\n'


def gate_files_text(gate_yml, seen=None):
  """The text of a gate file and of every sub-cell file it names (`file:` in its cells), recursively."""
  seen = set() if seen is None else seen
  f = Path(gate_yml)
  if f in seen or not f.exists():
    return ''
  seen.add(f)
  t = f.read_text()
  cells = (yaml.safe_load(t) or {}).get('cells') or {}
  return t + ''.join(gate_files_text(f.parent / c['file'], seen) for c in cells.values() if isinstance(c, dict) and c.get('file'))


def builtin(mod):
  return next((m for pat, m in v2struct.MODEL_OF if re.fullmatch(pat, mod)), None)


def is_moore(path):
  """True when no output of the structural cell PATH depends combinationally on an input: its outputs come only
  from its registers (KM_LRG20), so the parent may treat it as a state cell (`state: true`) and a feedback loop
  through it is not combinational."""
  s = Struct(path)
  reached = {(i, k) for i in s.inputs for k in range(s.width[i])}
  for _ in range(3):
    for it in s.insts:
      if s.y['cells'][it['b']['cell']].get('state'): continue
      ins = [r for k, ch in it['con'].items() if it['pins'][k][1] == 'in' for c in ch for r in c]
      if any(r in reached for r in ins):
        reached.update(r for k, ch in it['con'].items() if it['pins'][k][1] == 'out' for c in ch for r in c)
  return not any((o, k) in reached for o in s.outputs for k in range(s.width[o]))


def async_inputs(s, memo=None):
  """The inputs of Struct S that reach an asynchronous load or clear pin (lib/arch_netlist.py ALOAD, CLEAR)
  through buffers, inverters, single-to-differential cells or sub-cells' such inputs."""
  memo = {} if memo is None else memo
  if s.path in memo: return memo[s.path]
  memo[s.path] = set()
  hot = set()                                   # nets (name) that reach an async pin
  for _ in range(4):
    for it in s.insts:
      cell = s.y['cells'][it['b']['cell']]
      m = cell.get('model')
      pins = set()
      if m in ALOAD: pins.add(ALOAD[m][0])
      if m in CLEAR: pins.add(CLEAR[m])
      if m in ('buf', 'inv', 'se2diff'):
        if any(r[0] in hot for k, c in it['con'].items() if it['pins'][k][1] == 'out' for x in c for r in x):
          pins.add('IN')
      if m == 'dbuf':
        pins |= {i for i, o in (('DP', 'QP'), ('DP', 'OP'), ('DN', 'QN'), ('DN', 'ON')) if any(r[0] in hot for x in it['con'].get(o, []) for r in x)}
      if 'file' in cell and not (s.use_models and m):
        pins |= async_inputs(s.sub(it['b']['cell']), memo)
      for k in pins:
        for x in it['con'].get(k, []):
          hot.update(r[0] for r in x if r[0] != '1')
  memo[s.path] = {i for i in s.inputs if i in hot}
  return memo[s.path]


def lut_of(mod):
  try:
    return gate_luts.lookup(mod)
  except ValueError as e:
    print(f'  {mod}: no truth table ({e})')
    return None


class Porter:
  def __init__(self, bench, out_dir):
    self.bench, self.out = bench, out_dir
    self.src = Path(CFG['sim_dir']) / f'{bench}_tb.v'
    self.files, self.used = {}, {}            # module -> yml file name; module -> how it is simulated
    cf = Path.cwd() / CFG['certified']
    self.cert = yaml.safe_load(cf.read_text()) if cf.exists() else {}
    self.certified_now = []

  def build(self, name, gates_only=False):
    """Write NAME's structural YAML (its word-model sub-cells kept as models unless gates_only); return its file."""
    key = (name, gates_only)
    if key in self.files: return self.files[key]
    subs, models, state = {}, {}, []
    for mod in dict.fromkeys(instances(name, self.src) or []):
      wm = None if gates_only else word_model(mod)
      if wm:
        subs[mod] = self.build(mod, gates_only=True)
        if self.certify(mod, wm, self.out / subs[mod]):
          models[mod] = wm; self.used[mod] = f'word model {wm} (gate expansion {subs[mod]})'
        else:
          self.used[mod] = f'gates ({subs[mod]}): word model {wm} FAILED certification'
      elif structural_model(mod):
        subs[mod] = f'{mod.lower()}.yml'
        (self.out / subs[mod]).write_text(structural_model(mod))
        if is_moore(self.out / subs[mod]): state.append(mod)
        self.used[mod] = f'structural model {subs[mod]} (structural_models, tools/port_bench.yaml)'
      elif rom_model(mod, self.src):
        subs[mod] = f'{mod.lower()}.yml'
        (self.out / subs[mod]).write_text(rom_model(mod, self.src))
        state.append(mod)                       # its outputs are registers
        self.used[mod] = f'ROM {subs[mod]} (rom_models, tools/port_bench.yaml; words from its Verilog)'
      elif builtin(mod):
        self.used[mod] = f'built-in model {builtin(mod)}'
      elif instances(mod, self.src):
        subs[mod] = self.build(mod, gates_only)
        if is_moore(self.out / subs[mod]):
          state.append(mod)
        self.used.setdefault(mod, f'structural {subs[mod]}' + (' (outputs from registers: state)' if mod in state else ''))
      else:
        self.used.setdefault(mod, 'lut (tools/gate_luts.py)')
    f, _ = module_text(name, self.src)
    text, notes, ni, nc = v2struct.convert(f, name, subs, state, lut_of, models)
    for w in CFG['rom_models']:               # Arch Sim + Timing reads the drawn gates (lib/tp_netlist.py), not `file`
      if w.get('timing'):
        text = re.sub(rf"^(  {w['pattern']}: \{{.*)\}}$", rf"\1, timing: {w['timing']}}}", text, flags=re.M)
    fname = f'{name.lower()}{".gates" if gates_only and word_model(name) else ""}.yml'
    head = setTmplt(CFG['head'], dict(name=name, bench=self.bench, src=f))
    (self.out / fname).write_text(head + text.split('\n', 3)[3] if text.startswith('#') else head + text)
    for n in notes: print(f'  {name}: {n}')
    self.files[key] = fname
    return fname

  def certify(self, mod, model, gate_yml):
    """Word model MODEL of module MOD against its gate expansion; cached by the source's SHA-256."""
    f, t = module_text(mod, self.src)
    body = re.search(rf'^module {mod}\b.*?^endmodule', t, re.S | re.M)[0]
    # the certificate holds while the module, its gate expansion (with the lut tables) and the models are unchanged
    # and the gate files of its sub-cells (2026-12-14: KM_INC8 kept a failure made with a wrong KM_INC4 expansion)
    sha = hashlib.sha256((body + gate_files_text(gate_yml)
                          + (Path.cwd() / 'lib/arch_netlist.py').read_text()).encode()).hexdigest()
    c = self.cert.get(mod)
    if c and c['sha256'] == sha and c['model'] == model:
      return c['mismatches'] == 0
    s = Struct(gate_yml)
    w = dict(s.width)
    nbits = sum(w[i] for i in s.inputs)
    if nbits <= CFG['exhaustive_bits']:
      cases = range(1 << nbits); how = 'exhaustive'
    else:
      rng = random.Random(1); cases = [rng.getrandbits(nbits) for _ in range(CFG['random_cases'])]; how = 'random'
    bad, first = 0, None
    for v in cases:
      p, sh = {}, 0
      for i in s.inputs:
        p[i] = (v >> sh) & ((1 << w[i]) - 1); sh += w[i]
      ref = s.run(**p)
      got = model_out({'model': model}, p, w)
      diff = [o for o in s.outputs if got.get(o) != ref[o]]
      if diff:
        bad += 1; first = first or {'inputs': p, 'outputs': diff}
    self.cert[mod] = {'model': model, 'sha256': sha, 'source': str(f), 'cases': len(cases), 'how': how,
                      'mismatches': bad, 'date': datetime.date.today().isoformat(),
                      **({'first': str(first)} if first else {})}
    self.certified_now.append(mod)
    (Path.cwd() / CFG['certified']).write_text(
      '# Word-level models certified against their cells\' gate expansion by tools/port_bench.py; do not edit.\n'
      + yaml.safe_dump(self.cert, sort_keys=True))
    print(f'  certified {mod} as {model}: {len(cases)} cases ({how}), {bad} mismatches')
    return bad == 0


def read_vcd(path, scope, names):
  """{name: [(time, value or None for x/z)]} of the signals NAMES in the VCD scope SCOPE (a list of scope names)."""
  ids, stack, changes, t = {}, [], {}, 0
  tscale = 1.0
  with open(path) as fh:
    it = iter(fh)
    for line in it:
      w = line.split()
      if not w: continue
      if w[0] == '$timescale':
        txt = line if '$end' in line else line + next(it)
        m = re.search(r'(\d+)\s*(fs|ps|ns|us)', txt)
        tscale = int(m[1]) * {'fs': 1e-3, 'ps': 1, 'ns': 1e3, 'us': 1e6}[m[2]]
      elif w[0] == '$scope': stack.append(w[2])
      elif w[0] == '$upscope': stack.pop()
      elif w[0] == '$var' and stack == scope and w[4] in names: ids[w[3]] = w[4]
      elif w[0] == '$enddefinitions': break
    for line in it:
      c = line[0] if line else ''
      if c == '#': t = int(line[1:]) * tscale
      elif c == 'b':
        v, i = line[1:].split()
        if i in ids: changes.setdefault(ids[i], []).append((t, int(v, 2) if re.fullmatch('[01]+', v) else None))
      elif c in '01xzXZ':
        i = line[1:].strip()
        if i in ids: changes.setdefault(ids[i], []).append((t, int(c) if c in '01' else None))
  return changes


def value_at(ch, t):
  v = None
  for tt, vv in ch:
    if tt > t: break
    v = vv
  return v


def other_stimulus(ch, spec, per, vecs, width):
  """(why, unchecked): why = how the dump whose changes are ch was made with another stimulus than spec (None: no
  difference found); unchecked = the inputs and clocks the dump does not hold. Contents, not file dates: a stimulus
  copied from the other machine keeps its old date (designer, 2026-12-22, TST_CMPLX_FLTR5: 14,618 false differences)."""
  y = yaml.safe_load(Path(spec).read_text())
  tm = lambda x: float(eval(str(x), {'__builtins__': {}}, {'PER': per}))
  clocks = {c['clkNm']: tm(c.get('per', 'PER')) for c in y.get('Clock') or []}
  unchecked = [c for c in clocks if c not in ch]
  end = None
  for c, p in clocks.items():
    ups = [t for t, v in ch.get(c, []) if v == 1]
    if len(ups) > 2 and abs(ups[2] - ups[1] - p) > 1:
      return f'its clock {c} has a period of {ups[2] - ups[1]:g} ps, the stimulus {p:g} ps', unchecked
    if c in ch: end = ch[c][-1][0]
  n_run = len(vecs)
  if end is not None and 'FinishTime' in y:
    if abs(end - tm(y['FinishTime'])) > per:
      return f'it ran for {end / per:.0f} periods, the stimulus for {tm(y["FinishTime"]) / per:.0f}', unchecked
    n_run = min(n_run, int(end / per))
  for i in (vecs[0][0] if vecs else ()):
    if i in clocks: continue
    if i not in ch:
      unchecked.append(i); continue
    k, v, c = 0, None, ch[i]
    for n in range(n_run):
      t = (n + 1) * per - CFG['sample_before_end_ps']
      while k < len(c) and c[k][0] <= t: v = c[k][1]; k += 1
      want = vecs[n][0][i] & ((1 << width[i]) - 1)
      if v is not None and v != want:
        return f'its input {i} is {v:#x} in period {n}, the stimulus {want:#x}', unchecked
  return None, unchecked


def stop(msg):
    """End without a comparison: exit code 2 (1 = differences found, 0 = none), so a caller such as
    the Sim UI's Arch Sim button can tell a stopped port from a failed comparison."""
    print(msg, file=sys.stderr, flush=True)
    sys.exit(2)

def main():
  ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
  ap.add_argument('bench'); ap.add_argument('--spec'); ap.add_argument('--vcd')
  ap.add_argument('--no-compare', action='store_true', help='write and certify only')
  ap.add_argument('--if-current', action='store_true',
                  help='an iVerilog run with another stimulus: say so and end without comparing, exit 0 (arch_run.py)')
  ap.add_argument('--no-check', action='store_true', help='skip step 0 (cell_check.py and the net check)')
  a = ap.parse_args()
  b, lb = a.bench, a.bench.lower()
  sub = dict(bench=b, lbench=lb)
  master = Path(setTmplt(CFG['master_dir'], sub)); master.mkdir(parents=True, exist_ok=True)
  pr = Porter(b, master)
  if not pr.src.exists(): stop(f'{pr.src}: no compiled bench source; run the bench in iVerilog first')
  print(f'{b}: circuit from {pr.src}')
  sch = schematic_of(pr.src, b)
  if sch and sch.exists() and sch.stat().st_mtime > pr.src.stat().st_mtime:
    stop(f'{sch} is newer than {pr.src}: rerun the bench in iVerilog first')
  rep = Path(setTmplt(CFG['report_dir'], sub)); rep.mkdir(parents=True, exist_ok=True)
  if not a.no_check:
    # step 0: the design rule checks before porting - tools/cell_check.py (docs/procedures/cell_check.md C1-C4:
    # instances against modules, missing modules, syntax, changed models' lint) on the bench's schematic, and
    # the net check (A2, A4) on every module iVerilog compiled
    bad = []
    if sch:
      cell = f'{sch.parent.parent.name}/{b}'
      r = subprocess.run([sys.executable, 'tools/cell_check.py', cell, '--out', str(rep / 'cell_check')],
                         capture_output=True, text=True)
      last = [ln for ln in r.stdout.splitlines() if ln.strip()][-1:] or ['(no output)']
      print(f'  cell_check.py {cell}: {last[0]}')
      if r.returncode:     # each finding in full (designer 2026-12-14: the count alone named no instance), then the report
        report = rep / 'cell_check' / 'cell_check.txt'
        found = [ln.strip() for ln in (report.read_text().splitlines() if report.exists() else r.stdout.splitlines())
                 if ln.lstrip().startswith('[')]
        for ln in found: print(f'    {ln}')
        print(f'    report: {report}')
        bad.append(f'cell_check.py: findings, see {report}')
    nets = net_check(b, pr.src)
    print(f'  net check (two drivers, no driver): {len(nets)} finding(s)')
    for ln in nets: print(f'    {ln}')
    bad += nets
    if bad: stop(f'{b}: not ported: fix the schematic, rerun iVerilog, run this again (or --no-check)')
  top = pr.build(b)
  copy = Path(setTmplt(CFG['copy_dir'], sub)); copy.mkdir(parents=True, exist_ok=True)
  for f in sorted(master.glob('*.yml')): shutil.copy2(f, copy / f.name)
  print(f'wrote {master}/ ({len(list(master.glob("*.yml")))} files), copied to {copy}/')
  for m, how in sorted(pr.used.items()): print(f'  {m}: {how}')
  if a.no_compare: return
  try:
    s = Struct(master / top)
  except ValueError as e:     # a wiring error iVerilog accepts silently (a net driven twice, an input never driven)
    stop(f'{b}: the circuit cannot be simulated by Struct: {e}\n(iVerilog runs it, but a net driven twice is x '
             f'where the drivers disagree, and an undriven input is z; fix the schematic, rerun iVerilog, run this again)')
  spec = Path(a.spec or setTmplt(CFG['spec'], sub))
  vcd = Path(a.vcd or Path(CFG['sim_dir']) / f'{lb}_tb.vcd')
  if not vcd.exists(): stop(f'{vcd}: no iVerilog run to compare with; run the bench in iVerilog first')
  if sch and sch.exists() and sch.stat().st_mtime > vcd.stat().st_mtime:    # Arch Sim rewrites pr.src without a run
    stop(f'{sch} is newer than the iVerilog run {vcd}: run the bench in iVerilog again')
  import tp_run
  per, vecs = tp_run.read_bench(spec, s.inputs)
  # compared: every net of the bench module that the dump holds, its outputs and its internal nets (a bench
  # with recorders may have none; the recorded nets are internal), inputs left out. A recorder's output is the recorded
  # net one period late (arch_netlist.SEQ 'rec'), so it stands in for a recorded net that was not saved
  nets = [n for n in s.width if n not in s.inputs]
  clocks = {c['clkNm'] for c in yaml.safe_load(spec.read_text()).get('Clock') or []}
  dump = read_vcd(vcd, [f'TB_{b}', b], set(nets) | set(s.inputs) | clocks)
  why, unchecked = other_stimulus(dump, spec, per, vecs, s.width)
  if why:
    msg = setTmplt(CFG['other_stimulus'], dict(bench=b, vcd=vcd, spec=spec, why=why)).rstrip()
    if not a.if_current: stop(msg)
    print(msg); return
  if unchecked:
    late = spec.stat().st_mtime > vcd.stat().st_mtime
    print(setTmplt(CFG['unchecked'], dict(names=', '.join(unchecked))).rstrip()
          + (f'\n  WARNING: {spec} is newer than the iVerilog run: rerun iVerilog if these changed' if late else ''))
  ch = {n: c for n, c in dump.items() if n in nets}
  res = s.run_cycles([v for v, _ in vecs])
  missing = [o for o in s.outputs if o not in ch]
  if missing: stop(f'{vcd}: outputs {missing} not in scope TB_{b}.{b}')
  recout = set()                                # recorder outputs
  via = set()                                   # recorded nets covered by their recorder's saved output
  lost = []                                     # recorded nets compared neither directly nor through their recorder
  for it in s.insts:
    if s.y['cells'][it['b']['cell']].get('model') != 'rec': continue
    pin_nets = lambda d: {r[0] for k, c in it['con'].items() if it['pins'][k][1] == d and k != 'CLK' for x in c for r in x if r[0] != '1'}
    recout |= pin_nets('out')
    if not pin_nets('out') & set(ch) or not s.y['cells'][it['b']['cell']].get('state'):
      lost += sorted(n for n in pin_nets('in') if n in nets and n not in ch and n not in lost)
    else: via |= pin_nets('in')
  if lost: stop(f'{vcd}: recorded nets {lost} were not saved, nor were their recorders\' outputs: they cannot be compared. '
                'Display them (or tick Save All Nodes) in the main window and rerun iVerilog')
  by_rec = [n for n in nets if n not in ch and n in via]
  skipped = [n for n in nets if n not in ch and n not in via]
  if by_rec: print(f'  not saved by iVerilog, compared through their recorders: {", ".join(by_rec)}')
  if skipped: print(f'  not saved by iVerilog, so not compared: {", ".join(skipped)}')
  nets = [n for n in nets if n in ch]
  # printed apart, not counted (as tools/tp_run.py, docs/procedures/timing_power.md rule 6): the power-up
  # period, and the periods in which an asynchronous load or clear input rises mid-period - Struct's
  # period-granular model shows such a load one period late
  ai = async_inputs(s)
  apart = {0} | {n for n, (v, t) in enumerate(vecs) for i in ai
                 if v[i] and t[i] > 0 and (n == 0 or not vecs[n - 1][0][i])}
  diffs, xs, aside = [], 0, []
  for n, r in enumerate(res):
    t = (n + 1) * per - CFG['sample_before_end_ps']
    for o in nets:
      ref = value_at(ch[o], t)
      if ref is None: xs += 1
      if ref != r[o]:
        late = o in recout and n - 1 in apart     # a recorder shows a period set apart one period later
        (aside if n in apart or late else diffs).append({'period': n, 'output': o, 'iverilog': ref, 'struct': r[o]})
  (rep / 'compare.yaml').write_text(yaml.safe_dump(
    {'bench': b, 'spec': str(spec), 'vcd': str(vcd), 'per_ps': per, 'periods': len(res), 'outputs': s.outputs, 'nets_compared': len(nets), 'compared': nets, 'compared_through_recorders': by_rec, 'not_saved': skipped,
     'differences': len(diffs), 'x_or_z_reference_values': xs,
     'async_inputs': sorted(ai), 'periods_apart': sorted(apart), 'differences_apart': aside, 'used': pr.used, 'listed': diffs}, sort_keys=False))
  print(f'{b}: {len(res)} periods of {per:g} ps, {len(nets)} nets compared (outputs {s.outputs}): {len(diffs)} differences'
        + (f' ({xs} reference values x/z)' if xs else '') + f'; report {rep}/compare.yaml')
  print(f'  apart, not counted (power-up, and {sorted(ai) or "no"} async inputs rising mid-period): periods '
        f'{sorted(apart)}, {len(aside)} differences')
  for d in diffs[:CFG['max_listed']]:
    fmt = lambda v: 'x' if v is None else f'{v:#x}'
    print(f"  period {d['period']}: {d['output']} iVerilog {fmt(d['iverilog'])} Struct {fmt(d['struct'])}")
  sys.exit(1 if diffs else 0)


if __name__ == '__main__':
  main()
