"""Generate tests/twoscmplt_vectors.yaml: the unit-test vectors for the two's-complement libraries.

  vy tools/tc_vectors_gen.py [--n 40] [--seed 20261209] [--out tests/twoscmplt_vectors.yaml]

Run from the CarrySave root. The expected outputs are computed once with lib/TwosCmpltLib.py (the
reference implementation) and frozen in the YAML, so each library's runner - the Python
tests/test_twoscmplt_vectors.py, the Swift TwosCmpltVectors (Swift repo) and a later Julia runner -
only computes every case with its own library and compares. Cases: N seeded random per operation
from the tools/cmp_swift_twoscmplt.py generator (OPS, gen_case - one source of truth for the
operation semantics, imported below), plus a deterministic edge set per operation kind. Division
and modulo by zero are excluded for mod/fmod (Swift stops on a precondition there; Python raises).
"""
import argparse
import importlib.util
import random
import sys
from datetime import date
from pathlib import Path
from string import Template

import yaml

lib_dir = str(Path.cwd() / 'lib') + '/'
sys.path.insert(0, lib_dir)

# Load the comparison tool as a module (its argparse runs only under __main__) to reuse its OPS,
# gen_case, Case and enc: one source of truth for the operation semantics on every runner.
_spec = importlib.util.spec_from_file_location('cmp_tool', Path(__file__).parent / 'cmp_swift_twoscmplt.py')
_cmp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_cmp)
OPS, gen_case, Case, enc, MOD_OPS = _cmp.OPS, _cmp.gen_case, _cmp.Case, _cmp.enc, _cmp.MOD_OPS


def E(v, n, s=False):
  """One operand as a YAML dict: v the masked bit pattern (0..2^n-1), n the width, s the signed flag."""
  return {'v': v, 'n': n, 's': s}


def to_yaml(c):
  """A cmp_swift case (operand lists [v, n, s]) to the YAML dict form {v, n, s}."""
  d = {'op': c['op']}
  for f in ('a', 'b', 'c3'):
    if f in c:
      d[f] = {'v': c[f][0], 'n': c[f][1], 's': bool(c[f][2])}
  for f in ('i', 'k', 'k2'):
    if f in c:
      d[f] = c[f]
  if 'segs' in c:
    d['segs'] = [{'v': s[0], 'n': s[1], 's': bool(s[2])} if isinstance(s, list) else s
                 for s in c['segs']]
  if 'list' in c:
    d['list'] = [{'v': x[0], 'n': x[1], 's': bool(x[2])} for x in c['list']]
  return d


def to_cmp(d):
  """The YAML dict form back to the cmp_swift case form, for the library call (Case)."""
  c = {'op': d['op']}
  tc = lambda x: [x['v'], x['n'], 1 if x['s'] else 0]
  for f in ('a', 'b', 'c3'):
    if f in d:
      c[f] = tc(d[f])
  for f in ('i', 'k', 'k2'):
    if f in d:
      c[f] = d[f]
  if 'segs' in d:
    c['segs'] = [tc(s) if isinstance(s, dict) else s for s in d['segs']]
  if 'list' in d:
    c['list'] = [tc(x) for x in d['list']]
  return c


# Deterministic edge operands (the random generator's pattern() mixes 0, 1, all-ones, 100..0 and
# 011..1 at 30 %; these sets fix the interesting combinations per operation kind).
TT_EDGES = [  # (a, b): equal and mixed widths, unsigned and signed
  (E(0, 8), E(0, 8)), (E(255, 8), E(255, 8)), (E(128, 8), E(128, 8)),
  (E(128, 8, True), E(1, 8)), (E(1, 8), E(255, 8)), (E(0, 8), E(255, 8)),
  (E(255, 8), E(1, 8, True)), (E(128, 8, True), E(128, 8, True)),
  (E(0, 16), E(0, 16, True)), (E(65535, 16), E(65535, 16)),
  (E(32768, 16, True), E(32767, 16, True)), (E(32768, 16, True), E(1, 16)),
  (E(1, 16, True), E(65535, 16)),
]
CSA_EDGES = [  # (a, b, c3), all one width (csA3 requires equal widths)
  (E(0, 8), E(0, 8), E(0, 8)), (E(255, 8), E(255, 8), E(255, 8)),
  (E(128, 8), E(128, 8), E(128, 8)), (E(128, 8, True), E(1, 8, True), E(255, 8, True)),
]
TI_EDGES = [  # (a, i)
  (E(255, 8), 0), (E(255, 8), 255), (E(128, 8, True), 1), (E(128, 8, True), -1),
  (E(1, 8), -1), (E(0, 8), 0), (E(255, 8), 128), (E(0, 8, True), -128), (E(0, 8), -1),
]


def t_edges(op):
  """(operand, extra fields) pairs for the one-operand ops, per family (see gen_case's T kind)."""
  a255u, a128s, a1u, a0u = E(255, 8), E(128, 8, True), E(1, 8), E(0, 8)
  if op in ('shl', 'shr'):
    return [(a255u, {'k': 0}), (a255u, {'k': 7}), (a255u, {'k': 11}),
            (a128s, {'k': 1}), (a1u, {'k': 8})]
  if op in ('resize', 'trunc', 'setNbits', 'setNbitsNM'):
    return [(a255u, {'k': 1}), (a255u, {'k': 8}), (a255u, {'k': 16}), (a128s, {'k': 4})]
  if op in ('slct', 'selBits'):
    return [(a255u, {'k': 7, 'k2': 0}), (a255u, {'k': 7, 'k2': 7}),
            (a128s, {'k': 3, 'k2': 0}), (a255u, {'k': 0, 'k2': 0})]
  if op == 'setBits':
    return [(a255u, {'k': 7, 'k2': 4, 'i': 1}), (a255u, {'k': 3, 'k2': 0, 'i': 5}),
            (a128s, {'k': 7, 'k2': 7, 'i': -1})]
  if op == 'selBit':
    return [(a255u, {'k': 0}), (a255u, {'k': 7}), (a128s, {'k': 3})]
  if op == 'setBit':
    return [(a255u, {'k': 0, 'k2': 1}), (a255u, {'k': 7, 'k2': 0}), (a128s, {'k': 3, 'k2': 1})]
  if op == 'set':
    return [(a255u, {'i': 0}), (a255u, {'i': -1}), (a255u, {'i': 127}),
            (a255u, {'i': -128}), (a255u, {'i': 255})]
  return [(a255u, {}), (a128s, {}), (a1u, {}), (a0u, {})]


def l_edges(op):
  """Cases for the list ops (concat, csAddN, csAdd2Subt1, csAdd3Subt1)."""
  if op == 'concat':
    return [{'segs': [E(255, 8), E(128, 8, True), -1, E(1, 4)]},
            {'segs': [E(0, 4), E(15, 4)]},
            {'segs': [-1, E(1, 4)]}]
  cnt = {'csAddN': 3, 'csAdd2Subt1': 3, 'csAdd3Subt1': 4}[op]
  return [{'list': [E(255, 8) for _ in range(cnt)]},
          {'list': [E(128, 8, True)] + [E(1, 8)] * (cnt - 1)},
          {'list': [E(0, 8)] * cnt}]


def gen_edges_for(op):
  """The deterministic edge cases of one operation, in the YAML dict form."""
  kind = OPS[op][0]
  out = []
  if kind == 'TT':
    if op == 'csa':
      for a, b, c3 in CSA_EDGES:
        out.append({'op': op, 'a': a, 'b': b, 'c3': c3})
    else:
      for a, b in TT_EDGES:
        if op in MOD_OPS and b['v'] == 0:
          continue
        d = {'op': op, 'a': a, 'b': b}
        if op in ('multN', 'multNt'):
          d['k'] = a['n'] + b['n'] - 1   # the largest shift the product allows
        out.append(d)
  elif kind == 'TI':
    for a, i in TI_EDGES:
      if op in MOD_OPS and i & ((1 << a['n']) - 1) == 0:
        continue
      out.append({'op': op, 'a': a, 'i': i})
  elif kind == 'T':
    out.extend({'op': op, 'a': a, **extra} for a, extra in t_edges(op))
  else:
    out.extend({'op': op, **d} for d in l_edges(op))
  return out


HEADER = Template('''\
# $path - unit-test vectors for the two's-complement libraries (Python lib/TwosCmpltLib.py,
# Swift SharedTypes/TwoCmplt.swift, and the Julia library once it exists).
# Generated by tools/tc_vectors_gen.py --n $n --seed $seed on $date; do not edit by hand.
# The expected outputs were computed with the Python library (the reference) and are frozen here:
# each runner computes every case with its own library and compares, field by field.
#
# A case: id, op (the operation name; see OPS in tools/cmp_swift_twoscmplt.py), operands, expect.
#   operands a/b/c3: {v, n, s} - v = the masked bit pattern (0..2^n-1), n = nbits, s = signed.
#   i/k/k2: plain ints; segs: list of operand dicts or plain ints; list: list of operand dicts.
#   expect: a TwoCmplt {v, n, s, o, c, z} (o = ovflw, c = crry, z = zero),
#           a pair {p: [r0, r1]} (a CSA sum and carry), or a scalar {x: value}.
# Division and modulo by zero are excluded for mod/fmod (Swift stops on a precondition there).
''')


def main():
  ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
  ap.add_argument('--n', type=int, default=40, help='random cases per operation')
  ap.add_argument('--seed', type=int, default=20261209)
  ap.add_argument('--out', default='tests/twoscmplt_vectors.yaml')
  args = ap.parse_args()
  rng = random.Random(args.seed)
  cases = []
  for op in OPS:
    seq = 0
    for _ in range(args.n):
      cc = gen_case(rng, op)
      d = to_yaml(cc)
      d['id'] = f'{op}_{seq:04d}'
      seq += 1
      d['expect'] = enc(OPS[op][1](Case(cc)))
      cases.append(d)
    for d in gen_edges_for(op):
      d['id'] = f'{op}_e{seq:04d}'
      seq += 1
      d['expect'] = enc(OPS[op][1](Case(to_cmp(d))))
      cases.append(d)
  out = Path(args.out)
  out.parent.mkdir(parents=True, exist_ok=True)
  today = date.today().isoformat()
  header = HEADER.substitute(path=out, n=args.n, seed=args.seed, date=today)
  meta = {'generated': today,
          'reference': 'lib/TwosCmpltLib.py TwoCmplt (Python, the reference implementation)',
          'seed': args.seed, 'random_per_op': args.n, 'cases': len(cases)}
  body = yaml.safe_dump({'meta': meta, 'cases': cases}, sort_keys=False, width=120)
  out.write_text(header + body)
  print(f'{len(cases)} cases ({args.n} random + edge set per op, {len(OPS)} ops) -> {out}')
  return 0


if __name__ == '__main__':
  sys.exit(main())