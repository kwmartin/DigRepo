"""Compare the Python and Swift two's-complement libraries, case by case.

  vy tools/cmp_swift_twoscmplt.py [--n 400] [--seed 1] [--outdir out/cmp_swift]
                                  [--swift-repo /home/Dropbox/programming/Swift/TwosCmplt]

Run from the CarrySave root. Steps:
  1. Generates random cases for every operation in OPS (N per operation, seeded): widths 1-24,
     signed and unsigned, with the edge patterns 0, 1, all ones, 100..0 and 011..1 mixed in.
  2. Writes them to OUTDIR/cases.json, builds and runs the Swift executable TwosCmpltCompare
     (Sources/TwosCmpltCompare/main.swift in the Swift repo), which writes OUTDIR/results_swift.json.
  3. Computes the same cases with lib/TwosCmpltLib.py and compares each result field by field:
     a TwoCmplt by bit pattern (v), nbits (n), signed (s), ovflw (o), crry (c), zero (z); a pair
     (csA3 / csAdd) by both; a scalar (bool, int, float, string) by value.
  4. Prints one line per operation and writes OUTDIR/report.yaml (every mismatch kind with up to
     three examples). Exit status 1 when anything differs.

JSON, not YAML, carries the cases and results: the Swift side reads it with Foundation alone.
Not covered: % and floorMod by 0 (Swift stops on a precondition there; Python raises).
"""
import argparse
import json
import random
import subprocess
import sys
from pathlib import Path

import yaml

lib_dir = str(Path.cwd() / 'lib') + '/'
sys.path.insert(0, lib_dir)
from TwosCmpltLib import (TwoCmplt, Glbls, csA3, concatSegs, csAddN, csAdd2Subt1,   # noqa: E402
                          csAdd3Subt1)

MAXW = 24


def with_mode(attr, val, fn):
  old = getattr(Glbls, attr)
  setattr(Glbls, attr, val)
  try:
    return fn()
  finally:
    setattr(Glbls, attr, old)


def iadd(a, b):
  a += b
  return a


def isub(a, b):
  a -= b
  return a


# op name -> (operand kind, Python computation). Kinds: 'TT' two TwoCmplt, 'TI' TwoCmplt and int,
# 'T' one TwoCmplt (k, k2, i as the op needs), 'L' a list. The Swift side has the same names.
OPS = {
  'add': ('TT', lambda c: c.a + c.b),
  'sub': ('TT', lambda c: c.a - c.b),
  'mul': ('TT', lambda c: c.a * c.b),
  'div': ('TT', lambda c: c.a / c.b),
  'mod': ('TT', lambda c: c.a % c.b),
  'fdiv': ('TT', lambda c: c.a // c.b),
  'fmod': ('TT', lambda c: c.a.floorMod(c.b)),
  'and': ('TT', lambda c: c.a & c.b),
  'or': ('TT', lambda c: c.a | c.b),
  'xor': ('TT', lambda c: c.a ^ c.b),
  'eq': ('TT', lambda c: c.a == c.b),
  'ne': ('TT', lambda c: c.a != c.b),
  'lt': ('TT', lambda c: c.a < c.b),
  'le': ('TT', lambda c: c.a <= c.b),
  'gt': ('TT', lambda c: c.a > c.b),
  'ge': ('TT', lambda c: c.a >= c.b),
  'iadd': ('TT', lambda c: iadd(c.a, c.b)),
  'isub': ('TT', lambda c: isub(c.a, c.b)),
  'join': ('TT', lambda c: c.a.joinBts(c.b)),
  'csa': ('TT', lambda c: csA3(c.a, c.b, c.c3)),
  'multN': ('TT', lambda c: c.a.multN(c.b, rshift=c.k)),
  'multNt': ('TT', lambda c: with_mode('roundMode', 'trunc', lambda: c.a.multN(c.b, rshift=c.k))),
  'mulT': ('TT', lambda c: with_mode('mltTruncate', True, lambda: c.a * c.b)),
  'addS': ('TT', lambda c: with_mode('addMode', 'saturate', lambda: c.a + c.b)),
  'subS': ('TT', lambda c: with_mode('addMode', 'saturate', lambda: c.a - c.b)),
  'addI': ('TI', lambda c: c.a + c.i),
  'subI': ('TI', lambda c: c.a - c.i),
  'mulI': ('TI', lambda c: c.a * c.i),
  'divI': ('TI', lambda c: c.a / c.i),
  'modI': ('TI', lambda c: c.a % c.i),
  'fdivI': ('TI', lambda c: c.a // c.i),
  'fmodI': ('TI', lambda c: c.a.floorMod(c.i)),
  'andI': ('TI', lambda c: c.a & c.i),
  'orI': ('TI', lambda c: c.a | c.i),
  'xorI': ('TI', lambda c: c.a ^ c.i),
  'eqI': ('TI', lambda c: c.a == c.i),
  'neI': ('TI', lambda c: c.a != c.i),
  'ltI': ('TI', lambda c: c.a < c.i),
  'leI': ('TI', lambda c: c.a <= c.i),
  'gtI': ('TI', lambda c: c.a > c.i),
  'geI': ('TI', lambda c: c.a >= c.i),
  'iaddI': ('TI', lambda c: iadd(c.a, c.i)),
  'isubI': ('TI', lambda c: isub(c.a, c.i)),
  'raddI': ('TI', lambda c: c.i + c.a),
  'rsubI': ('TI', lambda c: c.i - c.a),
  'rmulI': ('TI', lambda c: c.i * c.a),
  'neg': ('T', lambda c: -c.a),
  'inv': ('T', lambda c: ~c.a),
  'abs': ('T', lambda c: abs(c.a)),
  'shl': ('T', lambda c: c.a << c.k),
  'shr': ('T', lambda c: c.a >> c.k),
  'sgnd': ('T', lambda c: c.a.sgnd()),
  'unsgnd': ('T', lambda c: c.a.unsgnd()),
  'resize': ('T', lambda c: c.a.resize(c.k)),
  'trunc': ('T', lambda c: c.a.trunc(c.k)),
  'slct': ('T', lambda c: c.a.slctBts(c.k, c.k2)),
  'selBit': ('T', lambda c: c.a.selBit(c.k)),
  'selBits': ('T', lambda c: c.a.selBits(c.k, c.k2)),
  'andR': ('T', lambda c: c.a.andR()),
  'orR': ('T', lambda c: c.a.orR()),
  'xorR': ('T', lambda c: c.a.xorR()),
  'toDbl': ('T', lambda c: c.a.toDbl()),
  'hex': ('T', lambda c: c.a.hex()),
  'bin': ('T', lambda c: c.a.bin()),
  'getBts': ('T', lambda c: c.a.getBts()),
  'setBit': ('T', lambda c: c.a.setBit(c.k2, c.k)),
  'setBits': ('T', lambda c: c.a.setBits(c.i, c.k, c.k2)),
  'set': ('T', lambda c: c.a.set(c.i)),
  'setNbits': ('T', lambda c: c.a.setNbits(c.k)),
  'setNbitsNM': ('T', lambda c: c.a.resize(c.k)),   # Swift setNbits(nbits:), non-mutating
  'concat': ('L', lambda c: concatSegs(c.segs)),
  'csAddN': ('L', lambda c: csAddN(c.lst)),
  'csAdd2Subt1': ('L', lambda c: csAdd2Subt1(c.lst)),
  'csAdd3Subt1': ('L', lambda c: csAdd3Subt1(c.lst)),
}
MOD_OPS = {'mod', 'fmod', 'modI', 'fmodI'}   # never by 0 (Swift precondition)


def pattern(rng, n):
  m = (1 << n) - 1
  edges = [0, 1, m, 1 << (n - 1), (1 << (n - 1)) - 1]
  return rng.choice(edges) if rng.random() < 0.3 else rng.randrange(1 << n)


def operand(rng, n=None):
  n = n or rng.randint(1, MAXW)
  return [pattern(rng, n), n, rng.randint(0, 1)]


def an_int(rng, n):
  r = 1 << (n + 1)
  return rng.choice([0, 1, -1]) if rng.random() < 0.15 else rng.randint(-r, r)


def gen_case(rng, op):
  kind = OPS[op][0]
  c = {'op': op}
  if kind == 'TT':
    if op == 'csa':
      n = rng.randint(1, MAXW)
      c['a'], c['b'], c['c3'] = operand(rng, n), operand(rng, n), operand(rng, n)
      return c
    c['a'], c['b'] = operand(rng), operand(rng)
    while op in MOD_OPS and c['b'][0] == 0:
      c['b'] = operand(rng)
    if op in ('multN', 'multNt'):
      c['k'] = rng.randint(0, c['a'][1] + c['b'][1] - 1)
  elif kind == 'TI':
    c['a'] = operand(rng)
    n = c['a'][1]
    c['i'] = an_int(rng, n)
    while op in MOD_OPS and c['i'] & ((1 << n) - 1) == 0:
      c['i'] = an_int(rng, n)
  elif kind == 'T':
    c['a'] = operand(rng)
    n = c['a'][1]
    if op in ('shl', 'shr'):
      c['k'] = 70 if rng.random() < 0.05 else rng.randint(0, n + 3)
    elif op in ('resize', 'trunc', 'setNbits', 'setNbitsNM'):
      c['k'] = rng.randint(1, MAXW)
    elif op in ('slct', 'selBits', 'setBits'):
      hi = rng.randint(0, n - 1)
      c['k'], c['k2'] = hi, rng.randint(0, hi)
      c['i'] = rng.randint(-1024, 1024)
    elif op in ('selBit', 'setBit'):
      c['k'], c['k2'] = rng.randint(0, n - 1), rng.randint(0, 1)
    elif op == 'set':
      c['i'] = an_int(rng, n + 1)
  else:
    if op == 'concat':
      c['segs'] = [operand(rng, rng.randint(1, 8)) if rng.random() < 0.6 else rng.randint(-40, 40)
                   for _ in range(rng.randint(1, 4))]
    else:
      n = rng.randint(1, MAXW)
      cnt = {'csAddN': rng.randint(3, 6), 'csAdd2Subt1': 3, 'csAdd3Subt1': 4}[op]
      c['list'] = [operand(rng, n) for _ in range(cnt)]
  return c


class Case:
  """A case's operands as Python objects (fresh TwoCmplt each time, since some ops mutate)."""
  def __init__(self, c):
    t = lambda x: TwoCmplt(x[0], x[1], signed=bool(x[2]))
    self.a = t(c['a']) if 'a' in c else None
    self.b = t(c['b']) if 'b' in c else None
    self.c3 = t(c['c3']) if 'c3' in c else None
    self.i, self.k, self.k2 = c.get('i', 0), c.get('k', 0), c.get('k2', 0)
    self.segs = [s if isinstance(s, int) else t(s) for s in c.get('segs', [])]
    self.lst = [t(x) for x in c.get('list', [])]


def enc(r):
  if isinstance(r, TwoCmplt):
    return {'v': int(r.val), 'n': r.nbits, 's': bool(r.signed), 'o': bool(r.ovflw),
            'c': bool(r.crry), 'z': bool(r.zero)}
  if isinstance(r, tuple):
    return {'p': [enc(x) for x in r]}
  return {'x': r}


def diff_fields(p, s):
  """Names of the fields that differ between a Python and a Swift result."""
  if 'p' in p and 'p' in s:
    return sorted({f'{j}.{f}' for j in (0, 1) for f in diff_fields(p['p'][j], s['p'][j])})
  if set(p) != set(s):
    return ['kind']
  return [f for f in p if p[f] != s[f]]


def main():
  ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
  ap.add_argument('--n', type=int, default=400, help='cases per operation')
  ap.add_argument('--seed', type=int, default=1)
  ap.add_argument('--outdir', default='out/cmp_swift')
  ap.add_argument('--swift-repo', default='/home/Dropbox/programming/Swift/TwosCmplt')
  args = ap.parse_args()
  out = Path(args.outdir)
  out.mkdir(parents=True, exist_ok=True)

  rng = random.Random(args.seed)
  cases = [gen_case(rng, op) for op in OPS for _ in range(args.n)]
  (out / 'cases.json').write_text(json.dumps(cases))

  repo = args.swift_repo
  subprocess.run(['swift', 'build', '--product', 'TwosCmpltCompare'], cwd=repo, check=True,
                 stdout=subprocess.DEVNULL)
  bindir = subprocess.run(['swift', 'build', '--show-bin-path'], cwd=repo, check=True,
                          capture_output=True, text=True).stdout.strip()
  subprocess.run([f'{bindir}/TwosCmpltCompare', str((out / 'cases.json').resolve()),
                  str((out / 'results_swift.json').resolve())], check=True)
  swift = json.loads((out / 'results_swift.json').read_text())
  assert len(swift) == len(cases), f'{len(swift)} Swift results for {len(cases)} cases'

  report, total_bad = {}, 0
  for c, s in zip(cases, swift):
    op = c['op']
    try:
      p = enc(OPS[op][1](Case(c)))
    except Exception as e:   # noqa: BLE001 - a Python error is a result to report
      p = {'err': f'{type(e).__name__}: {e}'}
    ent = report.setdefault(op, {'cases': 0, 'mismatches': 0, 'fields': {}, 'examples': []})
    ent['cases'] += 1
    d = diff_fields(p, s) if 'err' not in p and 'err' not in s else ['error']
    if d:
      ent['mismatches'] += 1
      total_bad += 1
      key = ','.join(d)
      ent['fields'][key] = ent['fields'].get(key, 0) + 1
      if sum(1 for e in ent['examples'] if e['fields'] == key) < 3:
        ent['examples'].append({'fields': key, 'case': c, 'python': p, 'swift': s})

  (out / 'report.yaml').write_text(yaml.safe_dump(report, sort_keys=False, width=120))
  print(f'{len(cases)} cases, {len(OPS)} operations, {total_bad} mismatches; report: {out / "report.yaml"}')
  for op, e in report.items():
    flag = '' if not e['mismatches'] else f"  MISMATCH {e['mismatches']}: {e['fields']}"
    print(f"  {op:12s} {e['cases']:5d}{flag}")
  return 1 if total_bad else 0


if __name__ == '__main__':
  sys.exit(main())
