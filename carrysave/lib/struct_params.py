"""Parameters of Struct netlists: a netlist with parameters is written out as ordinary netlists with fixed numbers, one
per set of values, before anything reads it. Struct (lib/arch_netlist.py) calls resolve(); every simulator, the timing
and power programs and the schematic generator then see ordinary files. Explained in docs/struct_params.md.

  params: {W: 20}                                        in the circuit: names and default values, whole numbers
  - {name: D, width: "${W}"}                             ${...}: whole numbers, parameters, + - * / ( ) and bit(V, k)
  - {name: REG_A, cell: KM_REGS, params: {W: 24}, ...}   in the circuit that uses it: values of one instance

  vy lib/struct_params.py NETLIST.yml [W=24 ...]         write the netlist with these values out and print the file's path
  vy lib/struct_params.py NETLIST.yml [W=24 ...] --debug the same in Python's debugger, stopped at expand

Files: out/struct_expanded/<8 digits for the source's folder>/<CELL>__W24.yml, made again only when their text changes.
"""
import ast
import hashlib
import json
import os
import re
import sys
from pathlib import Path

import yaml

OUT = Path(__file__).resolve().parent.parent / 'out' / 'struct_expanded'
LOADER = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)
SLOT = re.compile(r'\$\{([^{}]*)\}')
# The entries a netlist may have. Another one is a mistake (a misspelt params:) and stops the program.
KNOWN = {
  'netlist': {'block', 'params', 'inputs', 'outputs', 'cells', 'instances', 'bench', 'coeffs', 'figure', 'draw_only'},
  'block': {'name', 'desc', 'circuit', 'top', 'width'},
  'port': {'name', 'width'},
  'cell': {'sym', 'model', 'file', 'state', 'inputs', 'table', 'timing'},
  'instance': {'name', 'cell', 'level', 'pins', 'note', 'props', 'params'},
}
_read, _uses = {}, {}


class ParamError(ValueError):
  """A mistake in a netlist's parameters; the message names the file and the place"""


def read(path):
  """The netlist in `path`, read once per process unless the file changes. The caller must not change it."""
  st = os.stat(path)
  key, stamp = str(path), (st.st_mtime_ns, st.st_size)
  if key not in _read or _read[key][0] != stamp:
    _read[key] = (stamp, yaml.load(Path(path).read_text(), Loader=LOADER))
  return _read[key][1]


def check_entries(y, path):
  """Stop at an entry that no program reads."""
  def one(kind, d, where):
    more = sorted(set(d) - KNOWN[kind])
    if more: raise ParamError(f'{path}: {where}: unknown entry {more[0]!r} (known: {", ".join(sorted(KNOWN[kind]))})')
  one('netlist', y, 'top level')
  one('block', y['block'], 'block')
  for p in y['inputs'] + y['outputs']: one('port', p, f'port {p.get("name")}')
  for c, d in y['cells'].items(): one('cell', d, f'cell {c}')
  for b in y['instances']: one('instance', b, f'instance {b.get("name")}')


def check_circuit(y, path):
  """Stop at two mistakes that would give wrong values without a message (`y` with its numbers filled in): two instances
  with one name, and a storage model without `state: true`, which would pass its input straight through."""
  from arch_netlist import SEQ                   # here, because arch_netlist itself imports this file
  names = set()
  for b in y['instances']:
    if b['name'] in names: raise ParamError(f'{path}: two instances are named {b["name"]!r}')
    names.add(b['name'])
  for c, d in y['cells'].items():
    model = d.get('model')
    if model in SEQ and model != 'rec' and not d.get('state'):      # a recorder may do without (docs/Struct.md section 8)
      raise ParamError(f'{path}: cell {c}: model {model!r} stores a value, so it needs `state: true`')


def number(text, values, where):
  """The whole number that `text`, the inside of one ${...}, stands for."""
  def val(n):
    if isinstance(n, ast.Constant) and type(n.value) is int: return n.value
    if isinstance(n, ast.Name):
      if n.id in values: return values[n.id]
      raise ParamError(f'{where}: ${{{text}}}: no parameter {n.id!r} (there are: {", ".join(values) or "none"})')
    if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub): return -val(n.operand)
    if isinstance(n, ast.BinOp):
      a, b = val(n.left), val(n.right)
      if isinstance(n.op, ast.Add): return a + b
      if isinstance(n.op, ast.Sub): return a - b
      if isinstance(n.op, ast.Mult): return a * b
      if isinstance(n.op, ast.Div):
        if b == 0 or a % b: raise ParamError(f'{where}: ${{{text}}}: {a} / {b} is not a whole number')
        return a // b
    if isinstance(n, ast.Call) and getattr(n.func, 'id', '') == 'bit' and len(n.args) == 2 and not n.keywords:
      v, k = val(n.args[0]), val(n.args[1])
      if v < 0 or k < 0: raise ParamError(f'{where}: ${{{text}}}: bit({v}, {k}): both must be 0 or more')
      return (v >> k) & 1
    raise ParamError(f'{where}: ${{{text}}}: only whole numbers, parameters, + - * / ( ) and bit(V, k) are allowed')
  try: tree = ast.parse(text.strip(), mode='eval')
  except SyntaxError: raise ParamError(f'{where}: ${{{text}}} cannot be read') from None
  return val(tree.body)


def fill(x, values, where):
  """x (text, list or dictionary) with every ${...} replaced by its number. ${i}, the number of an array's instance, is
  left for Struct."""
  if isinstance(x, str):
    return SLOT.sub(lambda m: m[0] if m[1].strip() == 'i' else str(number(m[1], values, where)), x)
  if isinstance(x, list): return [fill(v, values, where) for v in x]
  if isinstance(x, dict): return {fill(k, values, where): fill(v, values, where) for k, v in x.items()}
  return x


def values_of(y, path, given, where):
  """The parameters' values: the defaults in the netlist, replaced by the given ones."""
  defaults = y.get('params') or {}
  for source, d in ((f'{path}: params', defaults), (where, given)):
    for name, v in d.items():
      if not re.fullmatch(r'[A-Za-z_]\w*', str(name)) or name in ('i', 'bit'):
        raise ParamError(f'{source}: {name!r} cannot be a parameter name')
      if type(v) is not int: raise ParamError(f'{source}: {name} = {v!r} is not a whole number')
  for name in given:
    if name not in defaults:
      raise ParamError(f'{where}: {y["block"]["name"]} has no parameter {name!r} '
                       f'(there are: {", ".join(defaults) or "none"}); its file: {path}')
  return {**defaults, **given}


def all_values(path, given=None):
  """The values the netlist `path` is simulated with, defaults included (for the record of a run)."""
  return values_of(read(path), path, given or {}, f'{path}: given values')


def uses_params(path):
  """True when the netlist, an instance in it, or a file below it has parameters."""
  path = Path(path).resolve()
  y = read(path)
  if path not in _uses or _uses[path][0] is not y:
    files = [path.parent / d['file'] for d in y['cells'].values() if 'file' in d]
    files = [f for f in files if f.exists()]    # a missing one is reported by Struct, when it needs it
    here = 'params' in y or any('params' in b for b in y['instances'])
    _uses[path] = (y, here)                     # before looking below, so that a file naming itself does not loop
    _uses[path] = (y, here or any(uses_params(f) for f in files))
  return _uses[path][1]


def text_of(y, path, values):
  """An ordinary netlist as text: one line per port, cell and instance."""
  line = lambda v: json.dumps(v, ensure_ascii=False)
  out = [f'# Made by CarrySave lib/struct_params.py from {path}',
         f'# with {", ".join(f"{k} = {v}" for k, v in values.items()) or "no parameters of its own"}. Do not edit.',
         f'block: {line(y["block"])}']
  for part in ('inputs', 'outputs', 'instances'):
    rows = [f'{part}:'] + [f'  - {line(r)}' for r in y[part]] if y[part] else [f'{part}: []']
    if part == 'instances': out += ['cells:'] + [f'  {c}: {line(d)}' for c, d in y['cells'].items()]
    out += rows
  out += [f'{k}: {line(y[k])}' for k in y if k not in ('block', 'params', 'inputs', 'outputs', 'cells', 'instances')]
  return '\n'.join(out) + '\n'


def expand(path, given=None, where=None, above=()):
  """Write the netlist `path` with the given parameter values as an ordinary netlist; returns that file's path."""
  path = Path(path).resolve()
  if path in above: raise ParamError(f'{path}: contains itself')
  y = read(path)
  check_entries(y, path)
  values = values_of(y, path, given or {}, where or f'{path}: given values')
  parts = {k: v for k, v in y.items() if k not in ('params', 'cells', 'instances')}
  new = fill(parts, values, str(path))
  for p in new['inputs'] + new['outputs']:       # "${W}" has become "24": a width is a number
    ws = p['width'] if isinstance(p['width'], list) else [p['width']]
    ws = [int(w) if re.fullmatch(r'-?\d+', str(w)) else w for w in ws]
    if any(type(w) is not int or w < 1 for w in ws): raise ParamError(f'{path}: port {p["name"]}: width {p["width"]!r}')
    p['width'] = ws if isinstance(p['width'], list) else ws[0]
  if values: new['block']['name'] += '__' + '_'.join(f'{k}{v}' for k, v in values.items())
  cells = {c: fill(d, values, f'{path}: cell {c}') for c, d in y['cells'].items()}
  new['cells'], new['instances'] = {}, []
  for b in y['instances']:
    here = f'{path}: instance {b["name"]}'
    row = fill({k: v for k, v in b.items() if k != 'params'}, values, here)
    if row['cell'] not in cells: raise ParamError(f'{here}: no cell {row["cell"]!r} under cells:')
    cell = dict(cells[row['cell']])
    own = {k: int(v) if re.fullmatch(r'-?\d+', str(v)) else v for k, v in fill(b.get('params') or {}, values, here).items()}
    if 'file' not in cell:
      if own: raise ParamError(f'{here}: cell {row["cell"]} has no file of its own, so no parameters')
    else:
      f = (path.parent / cell['file']).resolve()
      if own or uses_params(f):
        made = expand(f, own, here, (*above, path))
        cell['file'] = str(made)
        if 'params' in read(f):                  # a cell of its own for each set of values; pins from its file
          row['cell'] += made.stem[len(read(f)['block']['name']):]
          cell.pop('sym', None)
      else: cell['file'] = str(f)
    new['cells'][row['cell']] = cell
    new['instances'].append(row)
  check_circuit(new, path)
  text = text_of(new, path, values)
  folder = hashlib.sha256(str(path.parent).encode()).hexdigest()[:8]
  made = OUT / folder / f'{new["block"]["name"]}.yml'
  if not made.exists() or made.read_text() != text:
    made.parent.mkdir(parents=True, exist_ok=True)
    part = made.with_suffix(f'.{os.getpid()}')   # renamed when complete: two processes may write it at once
    part.write_text(text)
    part.replace(made)
  return made


def resolve(path, given=None):
  """The file to read for netlist `path`: itself when nothing in it has parameters, else its expanded file."""
  if not given and not uses_params(path):
    check_entries(read(path), path)
    check_circuit(read(path), path)
    return Path(path)
  return expand(path, given)


def files_of(path):
  """The netlist and every netlist file below it, each once, as full paths."""
  todo, found = [Path(path).resolve()], []
  while todo:
    f = todo.pop()
    if f in found: continue
    found.append(f)
    todo += [(f.parent / d['file']).resolve() for d in read(f)['cells'].values() if 'file' in d]
  return found


def given_values(texts):
  """['W=24'] -> {'W': 24}"""
  out = {}
  for t in texts:
    m = re.fullmatch(r'([A-Za-z_]\w*)=(-?\d+|0x[0-9a-fA-F]+)', t)
    if not m: raise ParamError(f'{t!r}: write NAME=NUMBER, e.g. W=24')
    out[m[1]] = int(m[2], 0)
  return out


def main():
  args = [a for a in sys.argv[1:] if a != '--debug']
  if not args or args[0] in ('-h', '--help'): sys.exit(__doc__)
  given = given_values(args[1:])
  if '--debug' in sys.argv:
    import pdb
    return pdb.Pdb().runcall(expand, args[0], given)      # stops at expand's first line
  return expand(args[0], given)


if __name__ == '__main__':
  try: print(main())
  except ParamError as e: sys.exit(str(e))
