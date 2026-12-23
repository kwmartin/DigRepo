#!/usr/bin/env python3
"""Look-up table generator: xschem cells holding 16 words of 20 or 24 bits, from a YAML file (docs/procedures/lut_gen.md).

  vy tools/lut_gen.py import FILE.dat --name X0 [--bits 24] [--out luts/NAME.yaml]   .dat (one hex value a line) -> table YAML
  vy tools/lut_gen.py make luts/A.yaml [luts/B.yaml ...] [--install] [--replace]
  vy tools/lut_gen.py templates                                          remake tools/lut_templates/ (rarely needed)

make writes, for each table, one word cell per value (WRD_FFD56, or WRD24_7FF5FE for 24 bits: bit i = 1 -> TI<i> is a TI_HI, 0 -> a TI_LO), the
table cell COEFFS_<name> (entry n on OUT<n>_) and LOOK_UP_<name> (table + multiplexer + register) to a new run folder
out/lut_gen/<stamp>/std28_lib/, and checks them with tools/lut_check.py. --install then copies them to std28_lib, only
if every check passed; an existing cell that differs stops the install unless --replace is given.
Settings, texts and how the templates derive from the drawings: tools/lut_gen.yaml. Run from the CarrySave root.
"""
import argparse, datetime, re, shutil, subprocess, sys
from pathlib import Path
from string import Template

import yaml

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
ROOT = Path(__file__).resolve().parent.parent
CFG = yaml.safe_load((ROOT / 'tools' / 'lut_gen.yaml').read_text())
M, N, STD = CFG['messages'], CFG['names'], Path(CFG['std28_lib'])
TDIR = ROOT / CFG['template_dir']


def hexval(v, bits):
  return f'{v:0{(bits + 3) // 4}X}'


def check_values(values, bits, where):
  if bits not in CFG['widths']:
    sys.exit(f'{where}: {bits} bits; only {CFG["widths"]} are supported')
  if len(values) != CFG['entries']:
    sys.exit(f'{where}: {len(values)} values, {CFG["entries"]} needed')
  for n, v in enumerate(values):
    if not isinstance(v, int) or not 0 <= v < 1 << bits:
      sys.exit(f'{where}: entry {n} = {v!r} is not an unsigned {bits}-bit number')


def load_table(path):
  t = yaml.safe_load(Path(path).read_text())
  if t['entries'] != CFG['entries']:
    sys.exit(f'{path}: {t["entries"]} entries; only {CFG["entries"]} is supported')
  check_values(t['values'], t['bits'], path)
  return t


def cmd_import(a):
  values = [int(s, 16) for s in Path(a.file).read_text().split()]
  check_values(values, a.bits, a.file)
  out = Path(a.out) if a.out else ROOT / 'luts' / f'{a.name.lower()}.yaml'
  lines = '\n'.join(setTmplt(CFG['value_line'], dict(hex=hexval(v, a.bits), n=n)) for n, v in enumerate(values))
  out.write_text(setTmplt(CFG['table_yaml'], dict(name=a.name, entries=CFG['entries'], bits=a.bits,
                                                  option='' if a.bits == CFG['import_bits'] else f' --bits {a.bits}',
                                                  source=Path(a.file).resolve(), values=lines)))
  assert load_table(out)['values'] == values
  print(out)


def cmd_templates(_):
  TDIR.mkdir(exist_ok=True)
  spec = CFG['templates']
  for name, s in spec.items():
    if name in ('commit', 'symbols'):
      continue
    text = subprocess.run(['git', 'show', f'{spec["commit"]}:{s["from"]}'], cwd=STD, check=True,
                          capture_output=True, text=True).stdout
    if '$' in text:
      sys.exit(f'{s["from"]}: holds a $, which string.Template would read as a name')
    for old, new in spec['symbols']:
      text = text.replace(old, new)
    text, count = re.subn(s['sub'][0], s['sub'][1], text)
    if count != s['count']:
      sys.exit(f'{name}: {count} substitutions, {s["count"]} expected')
    for old, new in s.get('edits', []):
      if text.count(old) != 1:
        sys.exit(f'{name}: {old!r} found {text.count(old)} times, 1 expected')
      text = text.replace(old, new)
    path = TDIR / f'{name}.tmpl'
    path.write_text(text.rstrip('\n') + '\n' + s.get('append', ''))
    print(setTmplt(M['template'], dict(name=name, count=count, path=path.relative_to(ROOT))))


  for bits, wide in CFG['wide'].items():
    (TDIR / str(bits)).mkdir(exist_ok=True)
    for name, s in wide.items():
      text = (TDIR / f'{name}.tmpl').read_text()
      for old, new, count in s['replace']:
        if text.count(old) != count:
          sys.exit(f'{bits}/{name}: {old!r} found {text.count(old)} times, {count} expected')
        text = text.replace(old, new)
      path = TDIR / str(bits) / f'{name}.tmpl'
      path.write_text(text + s.get('append', ''))
      print(setTmplt(M['template'], dict(name=f'{bits}/{name}', count=len(s['replace']), path=path.relative_to(ROOT))))


def fill(kind, dct, bits):
  folder = TDIR if bits == 20 else TDIR / str(bits)
  return {ext: setTmplt((folder / f'{kind}.{ext}.tmpl').read_text(), dct) for ext in ('sch', 'sym')}


def word_cell(value, bits, cell=None):
  cell = cell or setTmplt(N['word'][bits], dict(hex=hexval(value, bits)))
  ties = {f'tie_{i}': CFG['tie'][value >> i & 1] for i in range(bits)}
  return cell, fill('word', dict(ties, cell=cell), bits)


def table_cells(t):
  """{(library, cell): {'sch': text, 'sym': text}} of one table."""
  cells, words, bits = {}, {}, t['bits']
  for n, v in enumerate(t['values']):
    cell, texts = word_cell(v, bits)
    words[f'word_{n}'] = cell
    cells[N['word_lib'], cell] = texts
  cells[N['coeffs_lib'], t['coeffs_cell']] = fill('coeffs', dict(words, cell=t['coeffs_cell']), bits)
  cells[N['look_up_lib'], t['look_up_cell']] = fill('look_up', dict(cell=t['look_up_cell'], coeffs=t['coeffs_cell']), bits)
  return cells


def cmd_make(a):
  run = ROOT / CFG['run_dir'] / datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
  lib = run / 'std28_lib'
  cells, tables = {}, [load_table(p) for p in a.tables]
  for t in tables:
    new = table_cells(t)
    for key in cells.keys() & new.keys():
      if cells[key] != new[key]:
        sys.exit(f'two tables make different cells named {key[1]}')
    cells.update(new)
    print(setTmplt(M['made'], dict(table=t['name'], words=len(set(t['values'])), coeffs=t['coeffs_cell'],
                                   look_up=t['look_up_cell'], dir=lib)), flush=True)
  for (l, cell), texts in cells.items():
    for ext, text in texts.items():
      p = lib / l / ext / f'{cell}.{ext}'
      p.parent.mkdir(parents=True, exist_ok=True)
      p.write_text(text)
  if subprocess.run([sys.executable, str(ROOT / 'tools' / 'lut_check.py'), str(run), *a.tables], cwd=ROOT).returncode:
    sys.exit('checks failed: nothing installed')

  todo, differs = [], False
  for l, cell in sorted(cells):
    pairs = [(lib / l / e / f'{cell}.{e}', STD / l / e / f'{cell}.{e}') for e in ('sch', 'sym')]
    equal = [d.read_bytes() == s.read_bytes() for s, d in pairs if d.exists()]
    if all(equal):                                    # also when only the symbol was there, and is the same
      state = 'same' if len(equal) == len(pairs) else 'new'
    else:
      state = 'replaced' if a.install and a.replace else 'differs'
    differs |= state == 'differs'
    todo += pairs if state != 'same' else []
    print(setTmplt(M[state], dict(cell=f'{l}/{cell}')))
  if not a.install:
    return
  if differs:
    sys.exit('nothing installed: look at the differing cells, then give --replace')
  for s, d in todo:
    shutil.copyfile(s, d)
  print(f'installed {len(todo)} files in {STD}')


def main():
  ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  sp = ap.add_subparsers(required=True)
  p = sp.add_parser('import'); p.set_defaults(f=cmd_import)
  p.add_argument('file'); p.add_argument('--name', required=True); p.add_argument('--out')
  p.add_argument('--bits', type=int, default=CFG['import_bits'])
  p = sp.add_parser('make'); p.set_defaults(f=cmd_make)
  p.add_argument('tables', nargs='+')
  p.add_argument('--install', action='store_true'); p.add_argument('--replace', action='store_true')
  p = sp.add_parser('templates'); p.set_defaults(f=cmd_templates)
  a = ap.parse_args()
  a.f(a)


if __name__ == '__main__':
  main()
