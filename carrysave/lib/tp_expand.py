"""Expand a leaf cell that has no data of its own into cells that have (docs/procedures/timing_power.md rule 1, last
item): its schematic is netlisted by xschem and walked down to subcircuits that are in gate_table.yml.

    vy lib/tp_expand.py SYM_PATH MODEL [N]      # check: N random inputs, the expansion against arch_netlist.MODELS

SYM_PATH as in a netlist YAML (km_lib/sym/CLA32.sym); netlists are written to out/tp/netlists/. The expanded gates are
evaluated by their truth tables, taken from the gate table's out_levels (Gate.truth), so the check also tests the
table's logic against the model.
"""
import random, re, subprocess, sys, tempfile
from pathlib import Path
from arch_netlist import STD28, MODELS
from copy_folders import xschem_rc
from tp_cells import Cells, CFG, ROOT, MissingData

SUPPLIES = {'VDD': 1, 'VSS': 0, 'VDDA': 1, 'VSSA': 0}
DEVICES = set()       # subcircuits with device lines of their own (filled by parse)
TIES = {'TI_HI': 1, 'TI_LO': 0}     # tie cells: their OUT net is the constant, as CONST_MODELS at the top level


class Unregistered(MissingData):
  """A characterized flip-flop missing from lib/tp_sim.yaml flops; .sym names it (tools/tp_inventory.py registers it
  with tools/tp_add_flop.py)."""
  def __init__(self, sym, msg):
    super().__init__(msg)
    self.sym = sym


def outdated(out, sch):
  """True if the netlist OUT is missing, or older than SCH or any schematic it was made from (its `** sch_path:` lines).
  Until 2026-12-30 only SCH was looked at: KM_RG16's flip-flops changed and the ROM's netlist kept the old ones."""
  if not out.exists():
    return True
  made = out.stat().st_mtime
  used = [Path(p) for p in re.findall(r'^\*\* sch_path: (\S+)', out.read_text(), re.M)]
  return any(not p.exists() or p.stat().st_mtime > made for p in [sch, *used])


def netlist(sym_rel):
  sch = STD28 / sym_rel.replace('/sym/', '/sch/').replace('.sym', '.sch')
  if not sch.exists():
    raise MissingData(f'{sym_rel}: no schematic {sch}')
  odir = ROOT / CFG['out_dir'] / 'netlists'
  odir.mkdir(parents=True, exist_ok=True)
  out = odir / f'{sch.stem}.spice'
  if outdated(out, sch):
    # made in a folder of its own and moved when complete: tp_run.py and tp_inventory.py run at the same time
    # (tools/arch_run.py), and one read the file the other was still writing (2026-12-24)
    with tempfile.TemporaryDirectory(dir=odir) as d:
      subprocess.run(['xschem', *xschem_rc(), '-q', '-x', '-n', '-s', '-o', d, sch.name], cwd=sch.parent,
                     capture_output=True, timeout=120)
      if (Path(d) / out.name).exists():
        (Path(d) / out.name).replace(out)
  if not out.exists():
    raise MissingData(f'{sym_rel}: xschem wrote no netlist')
  return out.read_text()


def sym_path(sym):
  """km_lib/sym/KM_DX_4X2.sym for KM_DX_4X2: the first library under STD28 that has it."""
  hit = sorted(STD28.glob(f'*/sym/{sym}.sym'))
  if not hit:
    raise MissingData(f'{sym}: no symbol under {STD28}')
  return str(hit[0].relative_to(STD28))


def input_widths(sym):
  """{input pin: total transistor gate width on it} of a cell, from its netlist (SimLib gate_line.width)."""
  from import_lib import import_filename
  from tp_cells import SIMLIB
  if str(SIMLIB) not in sys.path:
    sys.path.append(str(SIMLIB))                 # gate_line's own imports (tech_calibrate, ...); after CarrySave's
  gl = sys.modules.get('gate_line') or import_filename(str(SIMLIB / 'gate_line.py'))
  text = netlist(sym_path(sym))
  head = next(ln for ln in _joined(text.splitlines()) if ln.startswith('**.subckt'))
  body = text.split('\n.subckt', 1)[0]
  top = '.subckt ' + head[len('**.subckt '):] + '\n' + '\n'.join(
      ln for ln in body.splitlines() if ln and not ln.startswith('*')) + '\n.ends\n'
  subs = gl.subckts(top + text)
  ins = [p for ln in body.splitlines() if ln.startswith('*.ipin') for p in ln.split()[1].split(',')]
  return {p: gl.width(subs, sym, p) for p in ins if p not in SUPPLIES}


def _joined(lines):
  """Lines with '+' (or '*+' in the commented header) continuations joined."""
  out = []
  for ln in lines:
    if out and (ln.startswith('+') or ln.startswith('*+')):
      out[-1] += ' ' + ln.lstrip('*+')
    else:
      out.append(ln)
  return out


def parse(text):
  """(top ports, top instances, {subckt: (ports, instances)}); an instance is (name, subckt, [nets])."""
  lines = _joined(text.splitlines())
  inst = lambda ln: (lambda f: (f[0], f[-1], f[1:-1]))([x for x in ln.split() if '=' not in x])
  head = next(ln for ln in lines if ln.startswith('**.subckt'))
  top_ports = head.split()[2:]
  top_ports = [p for q in top_ports for p in q.split(',')]
  subs, cur, top = {}, None, []
  for ln in lines:
    if ln.startswith('.subckt'):
      f = ln.split(); cur = f[1]; subs[cur] = ([x for x in f[2:] if '=' not in x], [])
    elif ln.startswith('.ends'):
      cur = None
    elif ln.startswith('X'):
      (subs[cur][1] if cur else top).append(inst(ln))
    elif cur and ln.strip() and ln[0] not in '*.+':
      DEVICES.add(cur)                              # a transistor (or other device) line: not a pure cell netlist
  return top_ports, top, subs


def verilog_module(sub):
  """The Verilog module (symbol MODEL=) of a subcircuit whose symbol has verilog_netlist=true, else None. Such a cell is
  a leaf of the architectural simulation when its schematic has transistors (KM_TRN arrays or devices only): the
  expansion never goes below it (designer, 2026-12-09). A module made of cells (CLA8) is still expanded."""
  hit = sorted(STD28.glob(f'*/sym/{sub}.sym'))
  if not hit:
    return None
  txt = hit[0].read_text()
  if 'verilog_netlist=true' not in txt:
    return None
  m = re.search(r'MODEL=(\w+)', txt)
  return m.group(1) if m else sub


def expand(sym_rel, cells, flops=()):
  """(ports, gates, flips, tied_ports): gates and flips are [(path, symbol, {pin: net})] of the cell's schematic's
  gate-table cells and of its flip-flops (symbols in `flops`), nets named as in the cell (its ports keep their names,
  internal nets get the instance path); supplies and internal tie-cell nets are '1' / '0'; tied_ports {port: '1'/'0'}
  are ports driven by a tie cell (TI_HI, TI_LO)."""
  # A characterized flip-flop that is not registered (lib/tp_sim.yaml flops): the timing engines cannot simulate an
  # unregistered flop (no flop spec), and expanding it into its body only dead-ends at its transistor-level latches -
  # stop and name the registration gap (docs/procedures/add_circuit.md section 1: a cell that IS characterized but not
  # registered stops the run too). A registered flop never reaches here (tp_netlist.Flat treats it as a leaf).
  stem = Path(sym_rel).stem
  if stem in cells.ffs:
    ff = cells.ffs[stem]
    raise Unregistered(stem, f'{sym_rel}: register {stem} is characterized (ff_sta {ff.get("cell", "?")}) but not '
                             f'in lib/tp_sim.yaml flops - vy tools/tp_inventory.py registers it by itself '
                             f'(tools/tp_add_flop.py {stem} --write)')
  ports, top, subs = parse(netlist(sym_rel))
  out, flips, tied = [], [], {}

  def walk(instances, nmap, path):
    for name, sub, nets in instances:
      if sub not in subs:
        raise MissingData(f'{sym_rel}: {path}{name}: subcircuit {sub} not in the netlist')
      sports, body = subs[sub]
      conn = dict(zip(sports, [nmap(n) for n in nets]))
      if sub in TIES:
        tied[conn['OUT']] = str(TIES[sub])
      elif sub in flops:
        flips.append((f'{path}{name}', sub, {p: n for p, n in conn.items() if p not in SUPPLIES}))
      elif sub in cells.ffs:
        # A characterized flip-flop that is not registered (lib/tp_sim.yaml flops): the timing engines cannot
        # simulate an unregistered flop, and walking into it only dead-ends at its latches - name the gap.
        # (The same check as at the top of expand(), for a flop reached as a sub-instance inside a bank.)
        ff = cells.ffs[sub]
        raise Unregistered(sub, f'{sym_rel}: {path}{name} ({sub}): register {sub} is characterized (ff_sta '
                                f'{ff.get("cell", "?")}) but not in lib/tp_sim.yaml flops - vy tools/tp_inventory.py '
                                f'registers it by itself (tools/tp_add_flop.py {sub} --write)')
      elif sub in cells.raw:
        out.append((f'{path}{name}', sub, {p: n for p, n in conn.items() if p not in SUPPLIES}))
      elif all(p in SUPPLIES for p in sports):
        continue                                    # dummies (KM_DMMYP2): supplies only
      elif any(p in SUPPLIES and conn[p] != str(SUPPLIES[p]) for p in sports):
        print(f'tp_expand: {sym_rel}: {path}{name} ({sub}) skipped: its supply pins are not on the supplies '
              f'({", ".join(f"{p}={conn[p]}" for p in sports if p in SUPPLIES)})', file=sys.stderr)
        continue                                    # unpowered (a stray instance: KM_REXS24's KM_BFR_ENBL)
      elif verilog_module(sub) and (sub in DEVICES or not body or any(b[1].startswith('KM_TRN') for b in body)):
        raise MissingData(f'{sym_rel}: {path}{name} ({sub}): has a Verilog module ({verilog_module(sub)}) '
                          f'but no gate-table data')
      elif sub in DEVICES or sub.startswith('KM_TRN') or not body:
        raise MissingData(f'{sym_rel}: {path}{name} ({sub}): transistors outside any characterized cell')
      else:
        inner = f'{path}{name}/'
        walk(body, lambda n, c=conn, q=inner: c.get(n, SUPPLIES.get(n, f'{q}{n}')), inner)

  walk(top, lambda n: str(SUPPLIES[n]) if n in SUPPLIES else n, '')
  tied_ports = {n: v for n, v in tied.items() if n in ports}
  tied = {n: v for n, v in tied.items() if n not in ports}   # a tied port stays a net, driven by a constant leaf
  if tied:
    tie = lambda lst: [(p, s, {k: tied.get(n, n) for k, n in pins.items()}) for p, s, pins in lst]
    out, flips = tie(out), tie(flips)
  return ports, out, flips, tied_ports


def evaluate(gates, cells, given, ties=None):
  """Values of every net from `given` {net: 0/1}, the gates in any order (repeated until settled)."""
  v = dict(given, **{'1': 1, '0': 0})
  v.update({n: int(x) for n, x in (ties or {}).items()})
  todo = list(gates)
  for _ in range(len(todo) + 1):
    left = []
    for path, sym, pins in todo:
      g = cells.gate(sym)
      if all(pins[p] in v for p in g.inputs):
        outs = g.truth[tuple(v[pins[p]] for p in g.inputs)]
        for o, x in outs.items():
          v[pins[o]] = x
      else:
        left.append((path, sym, pins))
    if not left:
      return v
    todo = left
  raise MissingData('expansion does not settle (a loop, or an undriven net)')


def check(sym_rel, model, n=200, seed=1):
  """The expansion against MODELS[model] on n random inputs; returns the number of mismatches."""
  from arch_netlist import parse_sym, pinkey
  cells = Cells()
  ports, gates, _, tied_ports = expand(sym_rel, cells)
  pins = [(pinkey(p['name']), p['dir']) for p in parse_sym(STD28 / sym_rel)]
  pins = [(k, wd, d) for (k, wd), d in pins if wd]
  bit = lambda k, wd, j: k if wd == 1 else f'{k}[{j}]'
  rnd, bad = random.Random(seed), 0
  for _ in range(n):
    p = {k: rnd.getrandbits(wd) for k, wd, d in pins if d == 'in'}
    if model == 'mux':                               # one-hot selects (KM_DEC_2X4 inside): any 4-bit S is valid
      pass
    w = {k: wd for k, wd, d in pins}
    ref = MODELS[model](p, w)
    v = evaluate(gates, cells, {bit(k, wd, j): (p[k] >> j) & 1 for k, wd, d in pins if d == 'in' for j in range(wd)},
                 tied_ports)
    for k, wd, d in pins:
      if d == 'out' and sum(v[bit(k, wd, j)] << j for j in range(wd)) != ref[k] & ((1 << wd) - 1):
        bad += 1
  return len(gates), bad


if __name__ == '__main__':
  ng, bad = check(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 200)
  print(f'{sys.argv[1]}: {ng} gates; {bad} output mismatches against model {sys.argv[2]}')
