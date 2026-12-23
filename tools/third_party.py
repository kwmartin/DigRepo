#!/usr/bin/env python3
"""Writes licenses/THIRD_PARTY.md (the credits) from the licence register licenses/requirements.yaml.

    python3 tools/third_party.py                    (DigRepo root) rewrite licenses/THIRD_PARTY.md
    python3 tools/third_party.py --check            only say whether it is up to date (exit 0 = yes, 1 = no)
    python3 tools/third_party.py --example          print every step for the small example of tools/third_party.yaml
    python3 tools/third_party.py --example --debug  then step through that example in Python's debugger

Templates, texts and the example: tools/third_party.yaml. Explained: docs/third_party.md."""
import argparse, re, subprocess, sys
from collections import Counter
from pathlib import Path
from string import Template
import yaml

ROOT = Path(__file__).resolve().parent.parent
setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())
TPL = CFG['templates']


def count_symbols():
  """How often each symbol of xschem's own library (devices/...) is placed in DigRepo's tracked schematics, and in how many."""
  listed = subprocess.run(['git', 'ls-files', '-z', '*.sch'], cwd=ROOT, capture_output=True, text=True, check=True)
  placed = Counter()
  files = 0
  for rel in listed.stdout.split('\0'):
    if not rel:
      continue
    found = re.findall(CFG['symbol_pattern'], (ROOT / rel).read_text(errors='replace'), re.M)
    placed.update(found)
    files += bool(found)
  symbols = [{'name': name, 'count': count} for name, count in placed.most_common()]
  return {'symbols': symbols, 'files': files}


def rows(entries, tmpl, fields, sep='\n'):
  """One filled template per entry, joined by sep; fields = the entry's keys the template uses ('' where missing)."""
  filled = []
  for e in entries:
    values = dict.fromkeys(fields, '') | e
    filled.append(setTmplt(tmpl, values))
  return sep.join(filled)


def build(value):
  """value = {'register': the register, 'symbols': [{name, count}], 'files': schematics}; returns THIRD_PARTY.md."""
  reg = value['register']
  credited = []
  for e in reg['third_party']:
    if CFG['credit_marker'] in str(e.get('actions', '')):
      credited.append(e)
  code = rows(credited, TPL['code_entry'], ('what', 'where', 'holder', 'licence'), '\n\n')
  patches = rows(reg['xschem_patches'], TPL['patch_row'], ('what', 'where', 'licence'))
  tools = rows(reg['tools'], TPL['name_row'], ('name', 'licence'))
  packages = rows(reg['python_packages'], TPL['name_row'], ('name', 'licence'))
  symbols = rows(value['symbols'], TPL['symbol_row'], ('name', 'count'))
  parts = {'code': code, 'patches': patches, 'tools': tools, 'packages': packages, 'symbols': symbols,
           'files': value['files']}
  return setTmplt(TPL['page'], parts)


def show(a):
  """--example: print every step of build() on the example; with --debug, then run it in the debugger."""
  sys.path.insert(0, str(ROOT / 'carrysave' / 'lib'))
  import step_by_step as sbs
  value = CFG['example']['value']
  print(build(value))
  sbs.show_example(__file__, build, value, CFG, {}, {})
  if a.debug:
    stops = [s for s in a.stops.split(',') if s]
    sbs.debug(__file__, build, value, stops, CFG['texts']['debug_head'])
  return 0


def main(argv=None):
  ap = argparse.ArgumentParser()
  ap.add_argument('--check', action='store_true', help='only say whether THIRD_PARTY.md is up to date (exit 0 = yes)')
  ap.add_argument('--example', action='store_true', help='print every step for a small made-up register')
  ap.add_argument('--debug', action='store_true', help='with --example: then step through it in the debugger')
  ap.add_argument('--stops', default=','.join(CFG['example']['stops']), help='functions to stop in, comma-separated')
  a = ap.parse_args(argv)
  if a.example:
    return show(a)
  register = yaml.safe_load((ROOT / CFG['register']).read_text())
  value = {'register': register, **count_symbols()}
  new = build(value)
  out = ROOT / CFG['output']
  old = out.read_text() if out.exists() else ''
  msg = CFG['texts']
  names = {'output': CFG['output'], 'register': CFG['register']}
  if new == old:
    print(setTmplt(msg['up_to_date'], names))
    return 0
  if a.check:
    print(setTmplt(msg['out_of_date'], names))
    return 1
  out.write_text(new)
  print(setTmplt(msg['written'], names))
  return 0


if __name__ == '__main__':
  sys.exit(main())
