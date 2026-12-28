"""Stimulus and expected values for the bench TST_<cell> of a structural cell, and the comparison after the
iVerilog run (plan ~/.claude/plans/signed-cmplx-schematic-gen.md step 6; docs/procedures/flow.md stage 8).

  vy tools/arch_vectors.py write   CELL.yml SPEC_DIR [--random N]   # SPEC_DIR/TST_<cell>.yml + expected
  vy tools/arch_vectors.py compare CELL.yml SPEC_DIR [--dat-dir D]  # D: where the recorders wrote

Vectors: the directed corners (every combination of the corner values of the inputs: for a 20-bit
coefficient/signal 0, +-1, +-(2^19 - 1) and -2^19 for signals; for a table input D[15:0][23:0] the table
k*C of a corner C) and N random ones (default 1,000; tables from random C in +-(2^19 - 1)). Vector n is
applied at (n + 1.1)*PER, 0.1 PER after a falling CLK edge (only the pins that change are written;
designer, 2026-12-07; was (n + 1.5)*PER with every pin each period), and recorded on the falling CLK edge at (n + 2)*PER, i.e. line n + 2 of each
recorder file (as for the filters); a cell with a `bench: {protocol: load, ...}` section is loaded
vector by vector instead (see km_coeff_gen5.yml) and compared on the sample lines only. Expected values: Struct (lib/arch_netlist.py) on the same YAML,
packed into recorder words by arch_netlist.recorder_words. The spec is YAML written from a dict.
"""
import argparse, itertools, math, random, sys
from pathlib import Path
from string import Template
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'lib'))
from arch_netlist import Struct, bench_name, recorder_words, word_value   # noqa: E402
from copy_folders import local            # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
PER = 2500                       # ps, as tools/dsp_schematic.yml testbench.per
F = 1 << 19
M24 = (1 << 24) - 1
table = lambda C: sum(((k * C) & M24) << (24 * k) for k in range(16))
RESULT = '$tb: $n vectors, $nw recorder words, $bad mismatches'


def corners(s, name):
  w = s.width[name]
  if s.dims.get(name) == (16, 24):
    return [table(C) for C in (-F + 1, F - 1, 0, 1, -1)]
  if w == 1:
    return [0, 1]
  m = (1 << w) - 1
  return sorted({0, 1, m, m >> 1, (m >> 1) + 1})          # 0, 1, -1, max, min (two's complement)


def rand(s, name):
  if s.dims.get(name) == (16, 24):
    return table(random.randrange(-F + 1, F))
  return random.getrandbits(s.width[name])


def vectors(s, n):
  b = s.y.get('bench')
  if b and b.get('run'):                            # free-running bench: fixed inputs only, b['run'] periods
    return [{} for _ in range(b['run'])]
  if b and b.get('segments'):
    return segments(s, b['segments'])
  ctl = {'CLK'} | set(_inits(b)) | set((b or {}).get('fixed', {}))
  names = b['data'] if b and b.get('data') else [x for x in s.inputs if x not in ctl]
  cs = {x: corners(s, x) for x in names}
  if len(list(itertools.product(*cs.values()))) <= 1000:    # every combination of the corners
    vs = [dict(zip(names, c)) for c in itertools.product(*cs.values())]
  else:                                                     # too many: each input's corners, the rest 0
    vs = [{**{y: 0 for y in names}, x: c} for x in names for c in cs[x]]
  random.seed(13)
  return vs + [{x: rand(s, x) for x in names} for _ in range(n)]


def segments(s, segs):
  """The test values of `bench: segments`, one part of the run after the other. In each part: `sine: {PIN: [amplitude, f]}` (or a list of
  such pairs: their sum) and
  `random: {PIN: amplitude}` (amplitude 1 = full scale of a signed input, f in cycles per period), and `update: {pin, value, every, from, to}`:
  every `every` periods a random number from `from` to `to` on the input `value`, held until the next one, with a 1 on `pin` in its
  first period only. `count: [PIN]` (in any part): the period number from the start of the first part, modulo 2**width.
  `hold: {PIN: {every, at, from, to}}`: a new random number in the periods whose number modulo `every` is `at`, held until the next one;
  `set: {PIN: value}`."""
  random.seed(13)
  vs, held = [], {k: v for p in s.y['bench'].get('preamble', []) for k, v in p.items()}
  for g in segs:
    u = g.get('update')
    keep = {u['value']: held[u['value']]} if u else {x['update']['value']: held[x['update']['value']] for x in segs if 'update' in x}
    for t in range(g['periods']):
      v = {x: round(sum(a * 2 ** (s.width[x] - 1) * math.cos(2 * math.pi * f * t) for a, f in (q if isinstance(q[0], list) else [q])))
           for x, q in g.get('sine', {}).items()}
      for x, a in g.get('random', {}).items():
        top = int(a * 2 ** (s.width[x] - 1)); v[x] = random.randrange(-top, top)
      if u:
        new = t % u['every'] == 0
        if new: keep[u['value']] = random.randrange(u['from'], u['to'] + 1)
        v[u['pin']] = int(new)
      v.update({x: len(vs) for x in g.get('count', [])})
      for x, h in g.get('hold', {}).items():
        if len(vs) % h['every'] == h['at']: held[x] = random.randrange(h['from'], h['to'] + 1)
        v[x] = held.get(x, 0)
      v.update(g.get('set', {}))
      held.update(keep); v.update(keep)
      vs.append({x: k & ((1 << s.width[x]) - 1) for x, k in v.items()})
  return vs


def _inits(b):
  """The bench's init pins (one name or a list)."""
  i = (b or {}).get('init')
  return [] if not i else ([i] if isinstance(i, str) else list(i))


def default_lines(s, n):
  """The recorder line of each of n vectors, by the rules of spec() below (for expected files without 'lines')."""
  b = s.y.get('bench')
  if b and b['protocol'] == 'load':
    return [2 + b['periods'] * k + b['periods'] for k in range(n)]
  if b and b['protocol'] == 'clocked':
    return [len(b.get('preamble', [])) + k + 2 for k in range(n)]
  return [k + 2 for k in range(n)]


def _tm(x):
  """A time entry's tm: x periods, to 0.1 (3.1*PER; avoids 3.1000000000000005)."""
  return f'{x:.1f}*PER'


def _changes_only(ts):
  """Time entries with only the pins whose value changes (designer, 2026-12-07): entries at the same time merged
  (a later value for a pin wins), a pin written only when its value differs from its last one, empty entries
  dropped. The entry at time 0 keeps every pin (initial values)."""
  t_of = lambda e: 0.0 if e['tm'] in (0, '0') else float(str(e['tm']).split('*')[0])
  at: dict = {}
  for e in ts:
    at.setdefault(e['tm'], {}).update({x: v for x, v in e['vls']})
  last, out = {}, []
  for tm in sorted(at, key=lambda tm: t_of({'tm': tm})):
    vls = [[x, v] for x, v in at[tm].items() if t_of({'tm': tm}) == 0 or last.get(x) != v]
    last.update(at[tm])
    if vls:
      out.append({'tm': tm, 'vls': vls})
  return out


def spec(tb, s, vs):
  """The VerilogSpecs dict and, per vector, the recorder line on which it is compared."""
  val = lambda x, v: v & 1 if s.width[x] == 1 else f'0x{v & ((1 << s.width[x]) - 1):x}'   # two's complement
  data = [x for x in s.inputs if x != 'CLK']
  b = s.y.get('bench')
  if b and b['protocol'] == 'load':           # sequential: load one data vector, then sample
    P, ld, ini = b['periods'], b['load'], b['init']
    ts = [{'tm': 0, 'vls': [['CLK', 0], ['VDD', 1], ['VSS', 0]] + [[x, val(x, 1 if x == ini else 0)] for x in data]},
          {'tm': '1.1*PER', 'vls': [[ini, 0]]}]
    lines = []
    for n, v in enumerate(vs):
      t = 2 + P * n
      ts.append({'tm': _tm(t + 0.1), 'vls': [[x, val(x, v[x])] for x in b['data']] + [[ld, 1]]})
      ts.append({'tm': _tm(t + 1.1), 'vls': [[ld, 0]]})
      lines.append(t + P)
    finish = 2 + P * len(vs) + 2
  elif b and b['protocol'] == 'clocked':      # registers: init pins high over the first edge (period 0),
    ini, fx, pre = _inits(b), b.get('fixed', {}), b.get('preamble', [])   # fixed inputs held throughout,
    first = {x: (1 if x in ini else fx.get(x, 0)) for x in data}          # preamble periods, then vector n at
    ts = [{'tm': 0, 'vls': [['CLK', 0], ['VDD', 1], ['VSS', 0]] + [[x, val(x, v)] for x, v in first.items()]},
          {'tm': '1.1*PER', 'vls': [[x, 0] for x in ini]}]              # (P + n + 1.1)*PER, sampled at the
    P = len(pre)                                                          # edge at (P + n + 2)*PER: line P + n + 2
    for n, v in enumerate(pre + vs):
      vv = {**{x: 0 for x in b.get('data', [])}, **{k: 0 for p in pre for k in p}, **v}
      keep = (lambda x: x in data) if n <= P else (lambda x: x in data and x not in ini)   # preamble sets, first vector releases, init pins
      ts.append({'tm': _tm(n + 1.1), 'vls': [[x, val(x, vv[x])] for x in vv if keep(x)]})
    lines, finish = [P + n + 2 for n in range(len(vs))], P + len(vs) + 3
  else:                                       # combinational: vector n at (n + 1.1)*PER, line n + 2
    ts = [{'tm': 0, 'vls': [['CLK', 0], ['VDD', 1], ['VSS', 0]] + [[x, val(x, 0)] for x in data]}]
    for n, v in enumerate(vs):
      ts.append({'tm': _tm(n + 1.1), 'vls': [[x, val(x, v[x])] for x in data]})
    lines, finish = [n + 2 for n in range(len(vs))], len(vs) + 3
  sp = {'module': tb, 'Constants': {'PER': PER}, 'Clock': [{'clkNm': 'CLK', 'per': 'PER'}],
        'FinishTime': f'{finish}*PER', 'ResetRelease': '1.1*PER', 'TimeSpcs': _changes_only(ts),
        'generated': True}
  if b and b.get('analog'):                   # buses the waveform viewer also draws as a curve of their
    sp['AnalogBuses'] = list(b['analog'])     # signed value (e.g. an oscillator's XR_, XQ_)
  return sp, lines


def recorders(s):
  """(instance, file name, BS bit references) of every recorder (cell model 'rec') in a top bench."""
  out = []
  for it in s.insts:
    b = it['b']
    if s.y['cells'][b['cell']].get('model') == 'rec':
      out.append((b['name'], b['props']['FILENAME'], it['con']['BS'][0]))
  return out


def write_top(s, d, exp_file, vs, expected=True):
  """Write a top bench's stimulus for the vectors vs and (expected=True) its expected recorder lines from Struct.
  Also used by tools/analyze.py with its own vectors and bench overrides."""
  tb, b = s.name, s.y['bench']
  sp, _ = spec(tb, s, vs)
  sp['module'] = tb
  (d / f'{tb}.yml').write_text(yaml.safe_dump(sp, sort_keys=False))
  if not expected:
    print(f'wrote {d}/{tb}.yml ({len(vs)} vectors; no expected values)')
    return sp
  fx, pre = b.get('fixed', {}), b.get('preamble', [])
  full = lambda v: {x: v.get(x, 0) for x in s.inputs}
  per = [{**fx, **{x: 1 for x in _inits(b)}}] + [{**fx, **p} for p in pre] + [{**full(v), **fx} for v in vs]
  res = s.run_cycles(per)
  get = lambda r, refs: sum((ref[1] if ref[0] == '1' else (r[ref[0]] >> ref[1]) & 1) << i for i, ref in enumerate(refs))
  exp = {name: {'file': fn, 'bits': len(refs), 'lines': [f'{get(r, refs):x}' for r in res]}
         for name, fn, refs in recorders(s)}
  exp_file.write_text(yaml.safe_dump({'bench': tb, 'periods': len(res), 'recorders': exp}))
  print(f'wrote {d}/{tb}.yml ({len(res)} periods) and {exp_file} ({len(exp)} recorders)')
  return sp


def write_cell(s, tb, d, exp_file, vs, expected=True):
  """Write the bench TST_<cell>'s stimulus for the vectors vs and (expected=True) its expected recorder words."""
  sp, lines = spec(tb, s, vs)
  (d / f'{tb}.yml').write_text(yaml.safe_dump(sp, sort_keys=False))
  if not expected:
    print(f'wrote {d}/{tb}.yml ({len(vs)} vectors; no expected values)')
    return sp
  words = recorder_words(s)
  full = lambda v: {x: v.get(x, 0) for x in s.inputs}
  b = s.y.get('bench')
  if b and b['protocol'] == 'clocked':     # period 0: init pins high; then preamble; vector n is period P + n + 1
    fx, pre = b.get('fixed', {}), b.get('preamble', [])
    per = [{**fx, **{x: 1 for x in _inits(b)}}] + [{**fx, **p} for p in pre] + [{**full(v), **fx} for v in vs]
    res = s.run_cycles(per)[1 + len(pre):]
  else:
    res = [s.run(**full(v)) for v in vs]
  exp = [[f'{word_value(s, r, w):06x}' for r in res] for w in words]
  exp_file.write_text(yaml.safe_dump({'cell': s.name, 'vectors': len(vs), 'lines': lines, 'words': exp}))
  print(f'wrote {d}/{tb}.yml ({len(vs)} vectors) and {exp_file} ({len(words)} recorder words)')
  return sp


def top(a, s, d, exp_file):
  """A top bench (block.top: true): its own OUT_BUS20F / OUT_BUS24F recorders write one hex line per falling
  CLK edge; line L holds the recorded bus in model period L - 1 (period 0: init pins high)."""
  tb = s.name
  b = s.y['bench']
  if a.mode == 'write':
    return write_top(s, d, exp_file, vectors(s, a.random))
  ey = yaml.safe_load(exp_file.read_text())
  bad = 0
  for name, e in ey['recorders'].items():
    f = Path(a.dat_dir) / e['file']
    rec = [ln.strip().lower() for ln in f.read_text().split('\n') if ln.strip()]
    got = rec[1:1 + len(e['lines'])]
    diff = [n for n, (x, y) in enumerate(zip(got, e['lines'])) if x != y and not (x.lstrip('0') == y.lstrip('0'))]
    miss = len(e['lines']) - len(got)
    bad += len(diff) + max(0, miss)
    print(f'  {name} ({e["file"]}): {len(got)} lines for {len(e["lines"])} periods, {len(diff)} differ'
          + (f'; first at periods {diff[:5]}' if diff else ''))
  print(setTmplt(RESULT, dict(tb=tb, n=ey['periods'], nw=len(ey['recorders']), bad=bad)))
  sys.exit(1 if bad else 0)


def main():
  ap = argparse.ArgumentParser()
  ap.add_argument('mode', choices=['write', 'compare'])
  ap.add_argument('cell'); ap.add_argument('spec_dir')
  ap.add_argument('--random', type=int, default=1000)
  ap.add_argument('--dat-dir', default=str(local('~/.xschem/simulations')))
  a = ap.parse_args()
  s = Struct(a.cell)
  tb = s.name if s.y['block'].get('top') else bench_name(s)
  words = recorder_words(s)
  d = Path(a.spec_dir); d.mkdir(parents=True, exist_ok=True)
  exp_file = d / f'{tb}.expected.yml'
  if s.y['block'].get('top'):                       # the YAML is itself a bench with recorders inside
    return top(a, s, d, exp_file)
  if a.mode == 'write':
    return write_cell(s, tb, d, exp_file, vectors(s, a.random))
  ey = yaml.safe_load(exp_file.read_text())
  exp = ey['words']
  lines = ey.get('lines') or default_lines(s, len(exp[0]))   # expected files before 2026-11-29 have no 'lines'
  bad = 0
  for k, e in enumerate(exp):
    f = Path(a.dat_dir) / f'{tb}_{k}.dat'
    rec = [ln.strip().lower() for ln in f.read_text().split('\n') if ln.strip()]
    got = [rec[i] for i in lines if i < len(rec)]
    diff = [n for n, (x, y) in enumerate(zip(got, e)) if x != y]
    bad += len(diff) + abs(len(got) - len(e))
    if diff or len(got) != len(e):
      print(f'  word {k} ({f}): {len(got)} lines for {len(e)} vectors; first mismatches at vectors {diff[:5]}')
  print(setTmplt(RESULT, dict(tb=tb, n=len(exp[0]), nw=len(exp), bad=bad)))
  sys.exit(1 if bad else 0)


if __name__ == '__main__':
  main()
