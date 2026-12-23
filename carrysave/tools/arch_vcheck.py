"""Connectivity check of a generated cell (plan ~/.claude/plans/signed-cmplx-schematic-gen.md step 5): the
Verilog that xschem netlists from the schematic must connect every instance pin, bit by bit, to the nets
its structural YAML file says (the role of LVS: layout versus schematic).

  vy tools/arch_vcheck.py CELL.yml NETLIST.v [CELL.yml NETLIST.v ...]

NETLIST.v: `xschem -n` output (netlist_type verilog) of the cell's schematic; only the cell's own module
is read. Checked: the module's ports (names, widths), the set of instances (arrays expanded as xschem
names them, NAME[7:0] -> NAME_7 .. NAME_0), each instance's cell, and every bit of every pin. Constant
bits are the tie nets Z (0) and H (1). Prints the differences; exit 1 if any.
"""
import re
import sys
from pathlib import Path
from string import Template

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'lib'))
from arch_netlist import STD28, SUPPLY, Struct, parallel_arrays, parse_sym, pinkey   # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
TIE = {0: 'Z', 1: 'H'}
PDIMS = {}                       # 2-D ports of the module being checked: name -> (entries, width)
LINE = '$cell: $ninst instances, $nbits pin bits compared, $nbad differences'


def split_top(s):
  """Split on commas outside braces."""
  out, depth, cur = [], 0, ''
  for ch in s:
    if ch == '{': depth += 1
    if ch == '}': depth -= 1
    if ch == ',' and depth == 0:
      out.append(cur.strip()); cur = ''
    else:
      cur += ch
  return out + [cur.strip()] if cur.strip() else out


def expand(arg):
  """A Verilog connection -> bit names, MSB first."""
  arg = arg.strip()
  if arg.startswith('{'):
    return [b for part in split_top(arg[1:-1]) for b in expand(part)]
  if arg == 'VDD,VSS':
    return [arg]
  m = re.fullmatch(r'(\w+)((?:\[\d+\])*)\[(\d+):(\d+)\]', arg)
  if m:
    hi, lo = int(m[3]), int(m[4]); step = -1 if hi >= lo else 1
    return [f'{m[1]}{m[2]}[{i}]' for i in range(hi, lo + step, step)]
  return [arg]


def module(vtext, name):
  m = re.search(rf'^module {name}\b(.*?)^endmodule', vtext, re.S | re.M)
  if not m: sys.exit(f'module {name} not found')
  body = m[1]
  ports = {}
  for w, n in re.findall(r'^\s*(?:input|output) wire (\[[^ ]*\] )?\s*(\w+(?:,\w+)*)', body, re.M):
    dims = [int(a) - int(b) + 1 for a, b in re.findall(r'\[(\d+):(\d+)\]', w or '')]
    for part in (n.split(',') if n != 'VDD,VSS' else [n]):     # 'OP,ON': two 1-bit ports
      ports[part] = (dims[0] * dims[1] if len(dims) == 2 else dims[0]) if dims else 1
      if len(dims) == 2: PDIMS[part] = tuple(dims)
  insts = {}
  for cell, iname, args in re.findall(r"^(\w+)(?: #\(.*?\))?\s+(\w+) \((.*?)\);\s*$", body, re.M | re.S):
    insts[iname] = (cell, [expand(a) for a in split_top(args)])
  return ports, insts


def bitname(s, r):
  if r[0] == '1':
    return TIE[r[1]]
  net, b = r
  if net in s.dims:
    w = s.dims[net][1]; return f'{net}[{b // w}][{b % w}]'
  return net if s.width[net] == 1 else f'{net}[{b}]'


def model_name(cell, path):
  """Module name the netlist uses for a cell: the .sym's MODEL= (e.g. DG_EXOR1_3X1), else the cell name."""
  if not path.exists(): return cell
  m = re.search(r'MODEL=(\w+)', path.read_text())
  return m[1] if m else cell


def check(yml, vfile):
  s = Struct(yml)
  ports, insts = module(Path(vfile).read_text(), s.name)
  bad, nbits = [], 0
  want = {io['name']: s.width[io['name']] for io in s.y['inputs'] + s.y['outputs']}
  for p, w in want.items():
    if p not in ports: bad.append(f'port {p} missing')
    elif ports[p] != w: bad.append(f'port {p}: {ports[p]} bits, YAML {w}')
  if 'VDD,VSS' not in ports: bad.append('port VDD,VSS missing')
  out_dir = Path(vfile).resolve().parent.parent / 'km_lib'
  expected, dirs_of = {}, {'DG_TILO': {'OUT': 'out'}, 'DG_TIHI': {'OUT': 'out'}}
  merged = parallel_arrays(s.y)          # drawn as one array by the generator: BUF_24 -> BUF[3:0] member 0
  for it in s.insts:
    b = it['b']; cell = b['cell']
    if b['name'] in merged:
      arr, k = merged[b['name']]
      b, it = dict(b, name=arr), dict(it, n=1, lo=k)
    rel = s.y['cells'][cell].get('sym', f'km_lib/sym/{cell}.sym')
    path = out_dir / 'sym' / Path(rel).name
    path = path if path.exists() else STD28 / rel
    order = [pinkey(p['name'])[0] for p in parse_sym(path)]
    base = re.sub(r'\[.*', '', b['name'])
    for i in range(it['n']):
      iname = f'{base}_{it["lo"] + i}' if it['n'] > 1 or '[' in b['name'] else base
      dirs_of[model_name(cell, path)] = {pinkey(p['name'])[0]: p['dir'] for p in parse_sym(path)}
      expected[iname] = (model_name(cell, path), order,
                         {k: [bitname(s, r) for r in reversed(ch[i])] for k, ch in it['con'].items()})
  # constants: the generator adds TILO_Z / TIHI_H when the file drives neither Z nor H
  used = {e for _, _, pins in expected.values() for bits in pins.values() for e in bits}
  for net, cell, iname in (('Z', 'DG_TILO', 'TILO_Z'), ('H', 'DG_TIHI', 'TIHI_H')):
    if net in used and not any(r[0] == net for r in s.driver if s.driver[r]) and iname in insts:
      expected[iname] = (cell, [pinkey(p['name'])[0] for p in parse_sym(STD28 / f"diglib28/sym/{'TI_LO' if net == 'Z' else 'TI_HI'}.sym")],
                         {'OUT': [net]})
  # every net read must be driven (a module input or an instance output)
  bitnames = lambda p, w: ([f'{p}[{k}][{j}]' for k in range(PDIMS[p][0]) for j in range(PDIMS[p][1])] if p in PDIMS
                           else [p] if w == 1 else [f'{p}[{i}]' for i in range(w)])
  driven = {b for p, w in ports.items() for b in bitnames(p, w)}
  reads = []
  for iname, (vcell, args) in insts.items():
    if iname not in expected: continue
    order = expected[iname][1]
    dirs = dirs_of.get(vcell, {})
    for k, got in zip(order, args):
      if k == SUPPLY: continue
      (driven.update if dirs.get(k) == 'out' else reads.append)(got if dirs.get(k) == 'out' else (iname, k, got))
  for iname, k, got in reads:
    miss = [b for b in got if b not in driven and b not in ('VSS', 'VDD') and not re.fullmatch(r"\d+'b[01]+", b)]
    if miss: bad.append(f'{iname}.{k}: reads {miss[:3]} which nothing drives')
  for iname in sorted(set(expected) | set(insts)):
    if iname not in insts: bad.append(f'{iname}: missing in the netlist'); continue
    if iname not in expected: bad.append(f'{iname}: not in the YAML'); continue
    mcell, order, pins = expected[iname]
    vcell, args = insts[iname]
    if vcell != mcell: bad.append(f'{iname}: cell {vcell}, YAML {mcell}')
    if len(args) > len(order) and any(',' in k and k != SUPPLY for k in order):   # a comma pin 'OP,ON' netlisted
      merged, it_a = [], iter(args)                                              # as separate arguments
      for k in order:
        n = k.count(',') + 1 if ',' in k and k != SUPPLY else 1
        merged.append([b for _ in range(n) for b in next(it_a, [])])
      args = merged
    if len(args) != len(order): bad.append(f'{iname}: {len(args)} connections, symbol has {len(order)}'); continue
    for k, got in zip(order, args):
      if k == SUPPLY:
        if got not in (['VDD,VSS'], ['VDD', 'VSS']): bad.append(f'{iname}.{k}: {got}')
        continue
      nbits += len(pins[k])
      got = [{'VSS': 'Z', 'VDD': 'H'}.get(g, g) if e in ('Z', 'H') else g for g, e in zip(got, pins[k])] \
            + got[len(pins[k]):]                       # a constant may be the supply itself (VSS = 0, VDD = 1)
      if got != pins[k]:
        diff = [(a, b) for a, b in zip(got, pins[k]) if a != b][:3]
        bad.append(f'{iname}.{k}: {len(got)} bits vs {len(pins[k])}; first differences {diff}')
  print(setTmplt(LINE, dict(cell=s.name, ninst=len(expected), nbits=f'{nbits:,}', nbad=len(bad))))
  for x in bad[:20]: print('  ' + x)
  return len(bad)


if __name__ == '__main__':
  a = sys.argv[1:]
  if not a or len(a) % 2: sys.exit(__doc__)
  sys.exit(1 if sum(check(a[i], a[i + 1]) for i in range(0, len(a), 2)) else 0)
