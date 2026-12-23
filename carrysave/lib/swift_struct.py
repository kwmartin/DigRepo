"""Struct (lib/arch_netlist.py) simulated by its Swift port, ArchSim in /home/Dropbox/programming/Swift/TwosCmplt
(Sources/TwosCmplt/ArchStruct.swift): the same two's complement operations, 200-685 times faster. How to use it,
check it and extend it: docs/procedures/swift_sim.md. Settings: lib/swift_struct.yaml.

  vy SCRIPT ...                         Struct.run_cycles / Struct.step_many run in Swift (Python if Swift cannot)
  CARRYSAVE_SWIFT=0 vy SCRIPT ...       in Python (the default until 2026-12-22)
  CARRYSAVE_SWIFT=check vy SCRIPT ...   both, every net of every period compared; Python's results are returned
  Struct(yml, swift=True)               the same for one Struct, whatever the environment (False: always Python)

  vy lib/swift_struct.py status         binary, model names, sync hash: can Swift be used now?
  vy lib/swift_struct.py check [YML...] Python against Swift on random inputs (default: every structural YAML in
                                        SimLib dsp/ that Struct reads); 0 differences required
  vy lib/swift_struct.py accept         record lib/arch_netlist.py's hash after `check` passed (re-enables Swift)
  vy lib/swift_struct.py gen YML...     generated code for these cells (fastest; about 1 min to rebuild)

Run from the CarrySave root.
"""
import hashlib
import json
import os
import random
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
CFG_FILE = HERE / 'swift_struct.yaml'
CFG = yaml.safe_load(CFG_FILE.read_text())
PKG = Path(CFG['twoscmplt'])
BIN = PKG / CFG['binary']
_said, _ready = set(), None


def say(msg):
  """one line on stderr, once per process per message"""
  if msg not in _said:
    _said.add(msg); print(f'swift_struct: {msg}', file=sys.stderr, flush=True)


def mode(s):
  """'' (Python), '1' (Swift) or 'check' (both, compared) for Struct s"""
  sw = getattr(s, 'swift', None)
  if sw is None: sw = os.environ.get('CARRYSAVE_SWIFT') or '1'      # Swift is the default (designer, 2026-12-22)
  if sw in (False, '0', 'no', 'off', ''): return ''
  return 'check' if sw == 'check' else '1'


def section_hash():
  a, b = CFG['section']
  t = (HERE / 'arch_netlist.py').read_text()
  return hashlib.sha256(t[t.index(a):t.index(b)].encode()).hexdigest()


def build():
  """build ArchSim if it is missing or older than its sources; True when it can be run"""
  srcs = [PKG / f for f in CFG['sources']]
  if BIN.exists() and all(f.stat().st_mtime <= BIN.stat().st_mtime for f in srcs if f.exists()): return True
  say(f'building ArchSim in {PKG} (about 1 min)')
  try: r = subprocess.run(CFG['build'], cwd=PKG, capture_output=True, text=True)
  except OSError as e: say(f'ArchSim build failed: {e}'); return False      # no Swift on this machine: Python
  if r.returncode != 0 or not BIN.exists():
    say('ArchSim build failed: ' + (r.stderr or r.stdout).strip().splitlines()[-1][:200]); return False
  return True


def ready():
  """(True, '') when Swift can be used: ArchSim built, it knows every Python model, lib/arch_netlist.py unchanged
  since the port was last accepted; else (False, why)"""
  global _ready
  if _ready is None:
    sys.path.insert(0, str(HERE))
    import arch_netlist as A
    if not build(): _ready = (False, 'ArchSim could not be built')
    else:
      sw = set(subprocess.run([str(BIN), '--models'], capture_output=True, text=True).stdout.split())
      miss = sorted((set(A.MODELS) | set(A.SEQ)) - sw)
      if miss: _ready = (False, f'models in lib/arch_netlist.py that the Swift port lacks: {", ".join(miss)} '
                                 '(docs/procedures/swift_sim.md, "Extending")')
      elif CFG.get('accepted_hash') != section_hash():
        _ready = (False, 'lib/arch_netlist.py changed since the Swift port was last checked: run '
                         '`vy lib/swift_struct.py check`, then `accept` (docs/procedures/swift_sim.md)')
      else: _ready = (True, '')
  return _ready


def swift_run(s, seq, how, save):
  """ArchSim on Struct s: how = 'cycles' (run_cycles from the empty state) or 'steps' (step(inp, {}) each);
  returns one dict per period, or None (with the reason on stderr) if Swift could not do it"""
  masks = {k: (1 << s.width[k]) - 1 for k in s.inputs}
  req = {'yml': str(Path(s.path).resolve()), 'use_models': s.use_models, 'mode': how, 'save': save,
         'inputs': [{k: format(inp[k] & masks[k], 'x') for k in s.inputs if k in inp} for inp in seq]}
  with tempfile.TemporaryDirectory(prefix='archsim_') as d:
    rq, out = Path(d) / 'req.json', Path(d) / 'out.txt'
    rq.write_text(json.dumps(req))
    r = subprocess.run([str(BIN), 'run', str(rq), str(out)], capture_output=True, text=True)
    for ln in r.stderr.splitlines():
      if 'generated code' in ln: say(ln.strip())
    if r.returncode != 0:
      why = (r.stderr.strip().splitlines() or ['exit status %d' % r.returncode])[-1][:300]
      say(f'{s.name}: Swift could not simulate it, using Python ({why})'); return None
    lines = out.read_text().split('\n')
  names = lines[0].split()
  return [dict(zip(names, (int(h, 16) for h in ln.split()))) for ln in lines[1:] if ln]


def run(s, seq, how, save, python):
  """Struct.run_cycles / step_many through Swift when enabled; python() gives Python's full results. None: the
  caller runs Python itself."""
  m = mode(s)
  if not m: return None
  ok, why = ready()
  if not ok: say(f'using Python: {why}'); return None
  if m == '1': return swift_run(s, seq, how, save)
  t0 = time.time(); py = python(); t1 = time.time()
  sw = swift_run(s, seq, how, None); t2 = time.time()
  if sw is None: return py if save is None else [{k: x[k] for k in save} for x in py]
  bad = [(k, n) for k, (a, b) in enumerate(zip(py, sw)) for n in a if a[n] != b.get(n)]
  if len(py) != len(sw): bad.append((min(len(py), len(sw)), 'number of periods'))
  print(f'swift_struct check {s.name}: {len(py)} periods, {len(py[0]) if py else 0} nets, {len(bad)} differences; '
        f'Python {t1 - t0:.2f} s, Swift {t2 - t1:.2f} s' + (f'; first: period {bad[0][0]} net {bad[0][1]}' if bad else ''),
        file=sys.stderr, flush=True)
  return py if save is None else [{k: x[k] for k in save} for x in py]


# ---- command line ----
def structural_ymls():
  out = []
  for f in sorted((Path(CFG['simlib']) / 'dsp').rglob('*.yml')):
    y = yaml.safe_load(f.read_text())
    if isinstance(y, dict) and 'instances' in y and not y.get('block', {}).get('top'): out.append(f)
  return out


def check(files, n):
  """Python against Swift on random inputs: every net of every period. Returns the number of netlists that differ."""
  sys.path.insert(0, str(HERE))
  from arch_netlist import Struct
  if not build(): return 1
  nbad, rnd = 0, random.Random(1)
  for f in files:
    try: s = Struct(f)
    except Exception as e: print(f'{f}: Struct cannot read it ({str(e)[:80]}); skipped'); continue
    seq = [{k: rnd.getrandbits(s.width[k]) for k in s.inputs} for _ in range(n)]
    for k in range(min(3, n)): seq[k].update({x: 1 for x in ('INIT', 'R') if x in s.inputs})   # a reset start
    for how in ('cycles', 'steps'):
      t0 = time.time()
      py = s._run_cycles_py(seq) if how == 'cycles' else [s.step(i, {})[0] for i in seq]
      t1 = time.time(); sw = swift_run(s, seq, how, None); t2 = time.time()
      if sw is None: print(f'{s.name} ({f.name}) {how}: Swift could not simulate it'); nbad += 1; continue
      bad = [(k, x) for k, (a, b) in enumerate(zip(py, sw)) for x in a if a[x] != b.get(x)]
      print(f'{s.name} ({f.relative_to(CFG["simlib"])}) {how}: {n} periods, {len(py[0])} nets, {len(bad)} differences;'
            f' Python {1000 * (t1 - t0) / n:.2f} ms, Swift {1000 * (t2 - t1) / n:.3f} ms per period (Swift incl. start-up)'
            + (f'; first: period {bad[0][0]} net {bad[0][1]}' if bad else ''), flush=True)
      nbad += bool(bad)
  return nbad


def main():
  a = sys.argv[1:]
  if not a or a[0] == 'status':
    ok, why = ready()
    print('Swift can be used' if ok else f'Swift cannot be used now: {why}')
    print(f'ArchSim: {BIN}; accepted hash {CFG.get("accepted_hash")}; current {section_hash()}')
  elif a[0] == 'check':
    files = [Path(x) for x in a[1:]] or structural_ymls()
    nb = check(files, CFG['check_periods'])
    print(f'{len(files)} netlists, {nb} with differences' + ('' if nb else '; `vy lib/swift_struct.py accept` records the hash'))
    sys.exit(1 if nb else 0)
  elif a[0] == 'accept':
    import re
    h = section_hash(); t = CFG_FILE.read_text()
    t = re.sub(r'(?m)^accepted_hash: .*$', f'accepted_hash: {h}', t, count=1)
    t = re.sub(r'(?m)^accepted_note: .*$', f'accepted_note: {time.strftime("%Y-%m-%d %H:%M")} after check passed', t, count=1)
    CFG_FILE.write_text(t); print(f'accepted lib/arch_netlist.py section hash {h}')
  elif a[0] == 'gen':
    if not build(): sys.exit(1)
    r = subprocess.run([str(BIN), 'gen', *[str(Path(x).resolve()) for x in a[1:]]], text=True)
    if r.returncode == 0 and build(): print('rebuilt ArchSim with the generated code')
  else:
    print(__doc__); sys.exit(2)


if __name__ == '__main__':
  main()
