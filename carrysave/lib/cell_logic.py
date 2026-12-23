"""Logic of the leaf cells, from three independent sources (docs/designs/adders.md, step 2):

  from_devices : switch-level evaluation of the cell's transistors (global rule 2: the
                 function is derived from the devices, not from labels);
  from_verilog : the cell's Verilog model (symbol MODEL=), simulated with iverilog;
  from_gates   : the out_levels of gate_table.yml's transitions.

A truth table is {input values (tuple, in the order of `ins`): {output: 0/1}}, with
`ins` and `outs` the cell's signal pins in .subckt order. Comparison is by pin name.
"""
import itertools
import re
import subprocess
from pathlib import Path
from string import Template

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)


def signal_pins(cell, supplies):
  ins = [p for p in cell.pins if p not in supplies and cell.dirs.get(p) == 'in']
  outs = [p for p in cell.pins if p not in supplies and cell.dirs.get(p) == 'out']
  return ins, outs


# ── from the transistors ──────────────────────────────────────────────────────

def flat_devices(cells, name, nets=None, path=''):
  """All MOS devices under cell `name`, nets renamed to the top cell's pin names
  (internal nets get a path prefix). [(model, d, g, s)] (bulk ignored)."""
  c = cells[name]
  nets = nets or {p: p for p in c.pins}
  ren = lambda n: nets.get(n, f'{path}/{n}')
  out = [(m, ren(d), ren(g), ren(s)) for _, m, d, g, s, _b, _p in c.devs]
  for iname, child, cn in c.insts:
    ch = cells[child]
    out += flat_devices(cells, child, {p: ren(n) for p, n in zip(ch.pins, cn)}, f'{path}/{iname}')
  return out


def switch_eval(devs, drive):
  """Values of every node of a static CMOS network. drive = {node: 0/1} (supplies and
  inputs). A node takes the value of the driven nodes it reaches through conducting
  transistors (NMOS on at gate 1, PMOS at gate 0). 'X' when it reaches both values,
  'Z' when it reaches none. Repeated until no value changes (multi-stage cells)."""
  val = dict(drive)
  for _ in range(len(devs) + 2):
    adj = {}
    for m, d, g, s in devs:
      gv = val.get(g)
      if gv in (0, 1) and gv == (1 if m.upper() == 'NMOS' else 0):
        adj.setdefault(d, []).append(s)
        adj.setdefault(s, []).append(d)
    new = dict(drive)
    for n in {x for _, d, g, s in devs for x in (d, s)} - set(drive):
      seen, stack, got = {n}, [n], set()
      while stack:
        v = stack.pop()
        for w in adj.get(v, ()):
          if w in drive:
            got.add(drive[w])
          elif w not in seen:
            seen.add(w)
            stack.append(w)
      new[n] = got.pop() if len(got) == 1 else ('X' if got else 'Z')
    if new == val:
      return val
    val = new
  raise RuntimeError('switch-level evaluation did not settle')


def from_devices(cells, name, supplies, high=('VDD', 'VDDA')):
  devs = flat_devices(cells, name)
  ins, outs = signal_pins(cells[name], supplies)
  sup = {p: (1 if p in high else 0) for p in cells[name].pins if p in supplies}
  tt = {}
  for v in itertools.product((0, 1), repeat=len(ins)):
    val = switch_eval(devs, {**sup, **dict(zip(ins, v))})
    tt[v] = {o: val.get(o, 'Z') for o in outs}
  return tt


# ── from the Verilog model ────────────────────────────────────────────────────

def sym_model(sym):
  m = re.search(r'\bMODEL=([A-Za-z_]\w*)', Path(sym).read_text()) if sym else None
  return m.group(1) if m else None


def module_ports(vfiles, module):
  rx = re.compile(r'module\s+' + re.escape(module) + r'\s*(?:#\s*\([^)]*\))?\s*\(([^)]*)\)')
  for f in vfiles:
    m = rx.search(Path(f).expanduser().read_text())
    if m:
      return [p.strip() for p in m.group(1).split(',')], f
  return None, None


def from_verilog(cell, supplies, vcfg, workdir):
  """Truth table of the cell's Verilog model. Its ports pair with the .subckt pins by
  position (both follow the symbol's pin order); a name mismatch is reported."""
  model = sym_model(cell.sym)
  vfiles = [str(Path(f).expanduser()) for f in vcfg['files']]
  ports, vfile = module_ports(vfiles, model) if model else (None, None)
  if ports is None:
    return None, f'no Verilog module for MODEL={model}'
  if len(ports) != len(cell.pins):
    return None, f'{model} has {len(ports)} ports, the cell {len(cell.pins)} pins'
  pmap = dict(zip(cell.pins, ports))
  note = '' if all(a == b for a, b in pmap.items()) else f'ports by position {pmap}'
  ins, outs = signal_pins(cell, supplies)
  conns = [f'.{pmap[p]}(v[{len(ins) - 1 - i}])' for i, p in enumerate(ins)]
  conns += [f'.{pmap[p]}(o[{len(outs) - 1 - i}])' for i, p in enumerate(outs)]
  conns += [f".{pmap[p]}(1'b{1 if p in ('VDD', 'VDDA') else 0})" for p in cell.pins if p in supplies]
  wd = Path(workdir)
  wd.mkdir(parents=True, exist_ok=True)
  tb, exe = wd / f'tb_{cell.name}.v', wd / f'tb_{cell.name}.vvp'
  tb.write_text(setTmplt(vcfg['tb_template'], dict(
    nin1=len(ins) - 1, nout1=len(outs) - 1, model=model, conns=', '.join(conns),
    ncombo=2 ** len(ins), wait=vcfg['wait_ps'])))
  inc = [f'-I{Path(d).expanduser()}' for d in vcfg['include_dirs']]
  r = subprocess.run(['iverilog', '-g2012', *inc, '-o', str(exe), str(tb), vfile],
                     capture_output=True, text=True)
  if r.returncode:
    return None, 'iverilog: ' + r.stderr.strip().splitlines()[-1]
  r = subprocess.run(['vvp', '-n', str(exe)], capture_output=True, text=True)
  tt = {}
  for line in r.stdout.splitlines():
    m = re.fullmatch(r'TT ([01]+) ([01xz]+)', line.strip())
    if m:
      v = tuple(int(c) for c in m.group(1))
      tt[v] = {o: (int(c) if c in '01' else c.upper()) for o, c in zip(outs, m.group(2))}
  if len(tt) != 2 ** len(ins):
    return None, f'vvp printed {len(tt)} of {2 ** len(ins)} rows'
  return tt, note


# ── from gate_table.yml ───────────────────────────────────────────────────────

def from_gates(entry, ins, outs):
  """Truth table from the transitions' out_levels ([before, after] per output), rows in
  `ins` order. Rows no transition covers are absent; two rows that disagree raise."""
  gins = entry['inputs']
  if sorted(gins) != sorted(ins) or sorted(entry['outputs']) != sorted(outs):
    raise ValueError(f'gate_table pins {gins} {entry["outputs"]} != cell {ins} {outs}')
  tt = {}
  for key, t in (entry.get('transitions') or {}).items():
    a, b = (dict(zip(gins, map(int, x.split()))) for x in key.split('->'))
    for state, k in ((a, 0), (b, 1)):
      row = tuple(state[p] for p in ins)
      got = {o: lv[k] for o, lv in (t.get('out_levels') or {}).items()}
      if row in tt and any(tt[row].get(o, v) != v for o, v in got.items()):
        raise ValueError(f'gate_table transitions disagree at {dict(zip(ins, row))}')
      tt.setdefault(row, {}).update(got)
  return tt


def compare(ref, other, ins):
  """Rows where `other` differs from `ref` (rows missing in `other` are skipped)."""
  bad = []
  for row, o in ref.items():
    if row in other and any(other[row].get(k) != v for k, v in o.items()):
      bad.append((dict(zip(ins, row)), o, other[row]))
  return bad
