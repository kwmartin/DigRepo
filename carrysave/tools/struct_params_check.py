#!/usr/bin/env python3
"""Check of lib/struct_params.py: netlists with parameters against the same circuits with fixed numbers, every net the
two have in common, in Python, Swift, Julia and Rust; then the mistakes that must stop a program.

  vy tools/struct_params_check.py [--engines python,swift]      from the CarrySave root; exit 1 if anything is wrong

Pairs, mistakes and texts: tools/struct_params_check.yaml. Document: docs/struct_params.md.
"""
import argparse
import random
import sys
import tempfile
from pathlib import Path
from string import Template

import yaml

sys.path[:0] = ['lib']
import struct_params                             # noqa: E402
from arch_netlist import Struct                  # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
CFG = yaml.safe_load(Path('tools/struct_params_check.yaml').read_text())
ENGINE = {'python': False, 'swift': True}        # the others by name: never another language in their place


def compare(pair, engine):
  """Differences between the two netlists of `pair` over random inputs, INIT high in the first period."""
  a = Struct(pair['with'], swift=ENGINE.get(engine, engine), params=pair.get('values'))
  b = Struct(pair['fixed'], swift=ENGINE.get(engine, engine))
  if (a.inputs, a.outputs) != (b.inputs, b.outputs): return 1, 0, 'ports differ'
  rnd = random.Random(CFG['seed'])
  seq = [{k: rnd.getrandbits(a.width[k]) for k in a.inputs} for _ in range(CFG['periods'])]
  if 'INIT' in a.inputs: seq = [{**x, 'INIT': int(n == 0)} for n, x in enumerate(seq)]
  ra, rb = a.run_cycles(seq), b.run_cycles(seq)
  nets = sorted(set(ra[0]) & set(rb[0]))
  only = sorted(set(ra[0]) ^ set(rb[0]))
  bad = [(n, k) for n, (x, y) in enumerate(zip(ra, rb)) for k in nets if x[k] != y[k]]
  return len(bad) + len(only), len(nets), f'first: {bad[0]}' if bad else f'in one of them only: {only}' if only else ''


def mistake(case, folder):
  """'' when the wrong netlist of `case` stops with a message holding all the words it must, else what happened."""
  for name, text in case['files'].items(): (folder / name).write_text(text)
  try: Struct(folder / next(iter(case['files'])), params=case.get('values'))
  except struct_params.ParamError as e:
    lacks = [w for w in case['words'] if w not in str(e)]
    return f'the message lacks {lacks}: {e}' if lacks else ''
  except Exception as e: return f'{type(e).__name__}: {e}'
  return 'accepted'


def main():
  ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
  ap.add_argument('--engines', default='python,swift,julia,rust')
  a = ap.parse_args()
  wrong = 0
  for engine in a.engines.split(','):
    for pair in CFG['pairs']:
      n, nets, note = compare(pair, engine)
      print(setTmplt(CFG['texts']['pair'], dict(name=pair['name'], engine=engine, periods=CFG['periods'], nets=nets, n=n, note=note)))
      wrong += n > 0 or nets == 0
  for case in CFG['mistakes']:
    with tempfile.TemporaryDirectory() as d: why = mistake(case, Path(d))
    print(setTmplt(CFG['texts']['mistake'], dict(name=case['name'], result=f'WRONG, {why}' if why else 'stopped')))
    wrong += bool(why)
  print(setTmplt(CFG['texts']['end'], dict(n=wrong)))
  return int(wrong > 0)


if __name__ == '__main__':
  sys.exit(main())
