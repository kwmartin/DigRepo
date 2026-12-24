"""Struct (lib/arch_netlist.py) simulated by its Swift port, ArchSim in /home/Dropbox/programming/Swift/TwosCmplt
(Sources/TwosCmplt/ArchStruct.swift): the same two's complement operations, 200-685 times faster. How to use it,
check it and extend it: docs/procedures/swift_sim.md. Settings: lib/swift_struct.yaml.

  vy SCRIPT ...                         Struct.run_cycles / Struct.step_many run in Swift (Python if Swift cannot)
  CARRYSAVE_SWIFT=0 vy SCRIPT ...       in Python (the default until 2026-12-22)
  CARRYSAVE_SWIFT=check vy SCRIPT ...   both, every net of every period compared; Python's results are returned
  Struct(yml, swift=True)               the same for one Struct, whatever the environment (False: always Python)
  Struct(yml, swift='julia'|'rust')     in that port, or PortError: never another language in its place

  vy lib/swift_struct.py status         binary, model names, sync hash: can Swift be used now?
  vy lib/swift_struct.py check [YML...] Python against Swift on random inputs (default: every structural YAML in
                                        SimLib dsp/ that Struct reads); 0 differences required
  vy lib/swift_struct.py accept         record lib/arch_netlist.py's hash after `check` passed (re-enables Swift)
  check --port julia|rust [YML...], accept --port julia|rust, status --port julia|rust: the same for that port
  vy lib/swift_struct.py gen YML...     generated code for these cells (fastest; about 1 min to rebuild)

Run from the CarrySave root.
"""
import atexit
import hashlib
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
CFG_FILE = HERE / 'swift_struct.yaml'
sys.path.insert(0, str(HERE))
from copy_folders import load_cfg         # noqa: E402
CFG = load_cfg(CFG_FILE)
PKG = Path(CFG['twoscmplt'])
BIN = PKG / CFG['binary']
PORTS = CFG['ports']                    # Julia and Rust, used only when asked for by name
_said, _ready = set(), None
_port_ready, _served = {}, {}


class PortError(RuntimeError):
  """Julia or Rust was asked for and cannot do it (no other language is used in its place)"""


def say(msg):
  """one line on stderr, once per process per message"""
  if msg not in _said:
    _said.add(msg); print(f'swift_struct: {msg}', file=sys.stderr, flush=True)


def mode(s):
  """'' (Python), '1' (Swift), 'check' (both, compared), 'julia' or 'rust' for Struct s"""
  sw = getattr(s, 'swift', None)
  if sw is None: sw = os.environ.get('CARRYSAVE_SWIFT') or '1'      # Swift is the default (designer, 2026-12-22)
  if sw in (False, '0', 'no', 'off', ''): return ''
  return sw if sw == 'check' or sw in PORTS else '1'


def exe(name):
  """a program: as given if that file exists, else by its name on PATH, else in tool_dirs (a program started from the
  desktop has a short PATH)"""
  if os.path.isabs(name) and Path(name).exists(): return name
  n = Path(name).name
  dirs = [os.environ.get('PATH', ''), *(str(Path(d).expanduser()) for d in CFG['tool_dirs'])]
  return shutil.which(n, path=os.pathsep.join(dirs)) or name


def section_hash():
  a, b = CFG['section']
  t = (HERE / 'arch_netlist.py').read_text()
  return hashlib.sha256(t[t.index(a):t.index(b)].encode()).hexdigest()


def build():
  """build ArchSim if it is missing or older than its sources; True when it can be run"""
  srcs = [PKG / f for f in CFG['sources']]
  if BIN.exists() and all(f.stat().st_mtime <= BIN.stat().st_mtime for f in srcs if f.exists()): return True
  say(f'building ArchSim in {PKG} (about 1 min)')
  try: r = subprocess.run([exe(CFG['build'][0]), *CFG['build'][1:]], cwd=PKG, capture_output=True, text=True)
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


def port_files(p):
  return [f for g in p['sources'] for f in Path(p['dir']).glob(g)]


def port_start(name, accepted=True):
  """{cmd, cwd, env} of port `name`, built if older than its sources; PortError when it cannot be used. accepted: also
  refuse a port not checked since lib/arch_netlist.py changed (its values could be wrong without any message)"""
  if accepted and CFG.get(f'accepted_{name}') != section_hash():
    raise PortError(f'{name}: lib/arch_netlist.py changed since this port was last checked: run `vy lib/swift_struct.py '
                    f'check --port {name}`, then `accept --port {name}` (docs/procedures/swift_sim.md section 6)')
  if name in _port_ready: return _port_ready[name]
  p = PORTS[name]; d = Path(p['dir'])
  env = {k: v for k, v in os.environ.items() if k not in p.get('env_drop', ())} | p.get('env', {})
  newest = max((f.stat().st_mtime for f in port_files(p)), default=None)
  if newest is None: raise PortError(f'{name}: no sources in {d}')
  cmd = [exe(p['cmd'][0]), *p['cmd'][1:]]
  if 'build' in p:
    bs = [d / b for b in p['binaries']]              # all of them: one may exist while another is still being made
    if not all(b.exists() and b.stat().st_mtime >= newest for b in bs):
      say(f'building {name} in {d}')
      try: r = subprocess.run([exe(p['build'][0]), *p['build'][1:]], cwd=d, env=env, capture_output=True, text=True)
      except OSError as e: raise PortError(f'{name}: build failed: {e}') from None
      if r.returncode: raise PortError(f'{name}: build failed: ' + (r.stderr.strip().splitlines() or ['?'])[-1][:300])
      for b in bs: os.utime(b)                      # cargo leaves an unchanged program's date as it was
    cmd[0] = str(bs[0])
  if 'image' in p:
    im = d / p['image']
    if im.exists() and im.stat().st_mtime >= newest: cmd[1:1] = ['-J', str(im)]
    else: say(f'{name}: {im} is ' + ('older than its sources' if im.exists() else 'missing') + ', so not used: the start '
              f'takes about 10 s. To make it: cd {d} && {p["image_make"]}')
  _port_ready[name] = {'cmd': cmd, 'cwd': d, 'env': env}
  return _port_ready[name]


def port_request(name, start, rq, out):
  """one request file in port `name`; '' or why it failed"""
  if not PORTS[name].get('serve'):
    r = subprocess.run(start['cmd'] + [rq, out], cwd=start['cwd'], env=start['env'], capture_output=True, text=True)
    return '' if r.returncode == 0 else (r.stderr.strip().splitlines() or [f'exit status {r.returncode}'])[-1][:300]
  if name not in _served:
    q = subprocess.Popen(start['cmd'], cwd=start['cwd'], env=start['env'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    atexit.register(lambda: (q.stdin.close(), q.wait(10)) if q.poll() is None else None)
    _served[name] = q
  q = _served[name]
  try: q.stdin.write(f'{rq}\t{out}\n'); q.stdin.flush(); a = q.stdout.readline().strip()
  except OSError as e: a = str(e)
  return '' if a == 'ok' else (a.removeprefix('error ') or 'the program ended (its message is above)')


def port_run(name, s, seq, how, save, accepted=True):
  """swift_run in the Julia or Rust port; PortError when it cannot"""
  try: start = port_start(name, accepted)
  except OSError as e: raise PortError(f'{name}: {e}') from None
  with tempfile.TemporaryDirectory(prefix='archport_') as d:
    rq, out = Path(d) / 'req.json', Path(d) / 'out.txt'
    rq.write_text(json.dumps(request(s, seq, how, save)))
    try: why = port_request(name, start, str(rq), str(out))
    except OSError as e: why = str(e)
    if why: raise PortError(f'{name} could not simulate {s.name}: {why}')
    return values(out)


def request(s, seq, how, save):
  """the request every port reads (ArchSimRun.swift)"""
  masks = {k: (1 << s.width[k]) - 1 for k in s.inputs}
  return {'yml': str(Path(s.path).resolve()), 'use_models': s.use_models, 'mode': how, 'save': save,
          'inputs': [{k: format(inp[k] & masks[k], 'x') for k in s.inputs if k in inp} for inp in seq]}


def values(out):
  """one {net: value} per period from a port's output file"""
  lines = Path(out).read_text().split('\n')
  names = lines[0].split()
  return [dict(zip(names, (int(h, 16) for h in ln.split()))) for ln in lines[1:] if ln]


def swift_run(s, seq, how, save):
  """ArchSim on Struct s: how = 'cycles' (run_cycles from the empty state) or 'steps' (step(inp, {}) each);
  returns one dict per period, or None (with the reason on stderr) if Swift could not do it"""
  with tempfile.TemporaryDirectory(prefix='archsim_') as d:
    rq, out = Path(d) / 'req.json', Path(d) / 'out.txt'
    rq.write_text(json.dumps(request(s, seq, how, save)))
    r = subprocess.run([str(BIN), 'run', str(rq), str(out)], capture_output=True, text=True)
    for ln in r.stderr.splitlines():
      if 'generated code' in ln: say(ln.strip())
    if r.returncode != 0:
      why = (r.stderr.strip().splitlines() or ['exit status %d' % r.returncode])[-1][:300]
      say(f'{s.name}: Swift could not simulate it, using Python ({why})'); return None
    return values(out)


def run(s, seq, how, save, python):
  """Struct.run_cycles / step_many through Swift when enabled; python() gives Python's full results. None: the
  caller runs Python itself."""
  m = mode(s)
  if m in PORTS: return port_run(m, s, seq, how, save)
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


def check(files, n, port=None):
  """Python against Swift (or a port) on random inputs: every net of every period. Returns the number of netlists
  that differ."""
  lang = port.capitalize() if port else 'Swift'
  sys.path.insert(0, str(HERE))
  from arch_netlist import Struct
  if not port and not build(): return 1
  nbad, rnd = 0, random.Random(1)
  for f in files:
    try: s = Struct(f)
    except Exception as e: print(f'{f}: Struct cannot read it ({str(e)[:80]}); skipped'); continue
    seq = [{k: rnd.getrandbits(s.width[k]) for k in s.inputs} for _ in range(n)]
    for k in range(min(3, n)): seq[k].update({x: 1 for x in ('INIT', 'R') if x in s.inputs})   # a reset start
    for how in ('cycles', 'steps'):
      t0 = time.time()
      py = s._run_cycles_py(seq) if how == 'cycles' else [s.step(i, {})[0] for i in seq]
      t1 = time.time()
      try: sw = port_run(port, s, seq, how, None, accepted=False) if port else swift_run(s, seq, how, None)
      except PortError as e: say(str(e)); sw = None
      t2 = time.time()
      if sw is None: print(f'{s.name} ({f.name}) {how}: {lang} could not simulate it'); nbad += 1; continue
      bad = [(k, x) for k, (a, b) in enumerate(zip(py, sw)) for x in a if a[x] != b.get(x)]
      print(f'{s.name} ({f.relative_to(CFG["simlib"]) if f.is_relative_to(CFG["simlib"]) else f}) {how}: {n} periods, {len(py[0])} nets, {len(bad)} differences;'
            f' Python {1000 * (t1 - t0) / n:.2f} ms, {lang} {1000 * (t2 - t1) / n:.3f} ms per period ({lang} incl. start-up)'
            + (f'; first: period {bad[0][0]} net {bad[0][1]}' if bad else ''), flush=True)
      nbad += bool(bad)
  return nbad


def main():
  a, port = sys.argv[1:], None
  if '--port' in a:
    k = a.index('--port'); port = a[k + 1] if len(a) > k + 1 else ''; del a[k:k + 2]
    if port not in PORTS: print(f'--port: one of {", ".join(PORTS)}'); sys.exit(2)
  if port and (not a or a[0] == 'status'):
    try: print(f'{port} can be used: ' + ' '.join(port_start(port)['cmd']))
    except PortError as e: print(f'cannot be used now: {e}'); sys.exit(1)
  elif not a or a[0] == 'status':
    ok, why = ready()
    print('Swift can be used' if ok else f'Swift cannot be used now: {why}')
    print(f'ArchSim: {BIN}; accepted hash {CFG.get("accepted_hash")}; current {section_hash()}')
  elif a[0] == 'check':
    files = [Path(x) for x in a[1:]] or structural_ymls()
    nb = check(files, CFG['check_periods'], port)
    print(f'{len(files)} netlists, {nb} with differences' + ('' if nb else '; `vy lib/swift_struct.py accept' + (f' --port {port}' if port else '') + '` records the hash'))
    sys.exit(1 if nb else 0)
  elif a[0] == 'accept':
    import re
    h = section_hash(); t = CFG_FILE.read_text()
    if port:
      CFG_FILE.write_text(re.sub(rf'(?m)^accepted_{port}: .*$', f'accepted_{port}: {h}   # {time.strftime("%Y-%m-%d %H:%M")} after check passed', t, count=1))
      print(f'accepted for {port}: lib/arch_netlist.py section hash {h}'); return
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
