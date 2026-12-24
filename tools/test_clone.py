#!/usr/bin/env python3
"""Run every test of a DigRepo clone and say what passed.

    .venv/bin/python tools/test_clone.py              everything
    .venv/bin/python tools/test_clone.py --quick      the program tests and one test bench (about a minute)
    .venv/bin/python tools/test_clone.py CORDIC       only the tests with CORDIC in their name
    .venv/bin/python tools/test_clone.py --all-inputs CMPLX_FLTR5     with the slower inputs that change all the time
    .venv/bin/python tools/test_clone.py --list       the names, without running anything

Tests are found by their files: <folder>/tests/test_*.py, and every test bench that has a schematic and expected
values (simlib/Testbenches/<bench>/VerilogSpecs/<bench>.expected.yml). Everything runs in the clone's own folders,
without a screen. Exit status 1 if a test failed. Settings: tools/test_clone.yaml. Document: docs/test_clone.md.
"""
import argparse
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from string import Template

import yaml

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / 'work'
CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())
TEXT = CFG['texts']
SCHEMATICS = ROOT / 'std28_lib' / 'km_tb_lib' / 'sch'
BENCHES = ROOT / 'simlib' / 'Testbenches'
QUICKER = ROOT / 'tools' / 'test_benches'        # inputs and expected values used instead of those in BENCHES
all_inputs = False                              # --all-inputs: do not use QUICKER


def program_tests() -> list[dict]:
  """One entry for each test file and each program of test_clone.yaml."""
  tests = []
  for folder, how in CFG['test_files'].items():
    run_in = ROOT / how.get('run_in', folder)
    for f in sorted((ROOT / folder / 'tests').glob('test_*.py')):
      tests.append(dict(name=f'{folder}/{f.stem}', run_in=run_in, args=[str(f)], together=how['together']))
  for p in CFG['programs']:
    tests.append(dict(name=p['name'], run_in=ROOT / p['run_in'], args=p['args'], together=True))
  return tests


def bench_folder(bench: str) -> Path:
  """The folder with the bench's inputs and expected values: the quicker ones if there are any."""
  quicker = QUICKER / bench
  return quicker if quicker.is_dir() and not all_inputs else BENCHES / bench / 'VerilogSpecs'


def inputs_file(bench: str) -> Path:
  return bench_folder(bench) / f'{bench}.yml'


def expected_file(bench: str) -> Path:
  return bench_folder(bench) / f'{bench}.expected.yml'


def bench_tests() -> list[str]:
  """The benches with a schematic and expected values, and those of run_only."""
  names = {f.name.removesuffix('.expected.yml') for f in BENCHES.glob('*/VerilogSpecs/*.expected.yml')}
  names |= set(CFG['run_only'])
  return sorted(n for n in names if (SCHEMATICS / f'{n}.sch').is_file())


def environment() -> dict:
  """The clone's own folders, no screen."""
  env = {k: v for k, v in os.environ.items() if k not in ('DISPLAY', 'WAYLAND_DISPLAY', 'PYTHONPATH', 'VERILOG_SPECS_DIR')}
  env.update(QT_QPA_PLATFORM='offscreen', VERILOGPARSE_WORK=str(WORK))
  for who in ('AUTHOR', 'COMMITTER'):          # the sync tests commit in temporary repositories
    env.setdefault(f'GIT_{who}_NAME', 'test')
    env.setdefault(f'GIT_{who}_EMAIL', 'test@localhost')
  return env


def run(run_in: Path, args: list, log: Path, limit: float) -> tuple[str, str]:
  """Run Python with args; its output goes to log. ('', output) if it ended well, else (what went wrong, output)."""
  with open(log, 'w') as fh:
    try:
      status = subprocess.run([sys.executable, *args], cwd=run_in, env=environment(), stdout=fh,
                              stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, timeout=limit).returncode
    except subprocess.TimeoutExpired:
      status = None
  output = log.read_text(errors='replace')
  if status is None:
    return setTmplt(TEXT['stopped'], dict(limit=limit)), output
  return (setTmplt(TEXT['status'], dict(status=status, log=log)) if status else ''), output


def same(got: str, want: str) -> bool:
  """Equal hexadecimal words, whatever their leading zeros and capitals."""
  return got.lower().lstrip('0') == want.lower().lstrip('0')


def recorders(bench: str, exp: dict) -> list[tuple[str, list]]:
  """[(recorder file, [(line, expected word), ...])] of an .expected.yml file; lines are counted from 0.
  CarrySave tools/arch_vectors.py writes two forms: `words` with `lines` for a cell, `recorders` for a whole bench."""
  if 'recorders' in exp:
    return [(r['file'], list(enumerate(r['lines'], start=1))) for r in exp['recorders'].values()]
  return [(f'{bench}_{k}.dat', list(zip(exp['lines'], words))) for k, words in enumerate(exp['words'])]


def compare(bench: str, exp: dict, folder: Path, since: float) -> tuple[bool, str]:
  """(all right?, text): the recorder files in folder, written after `since`, against the expected values."""
  good = total = 0
  first = ''
  for file, wanted in recorders(bench, exp):
    path = folder / file
    if not path.is_file() or path.stat().st_mtime < since:
      return False, setTmplt(TEXT['no_file'], dict(file=path))
    lines = path.read_text().split()
    for line, want in wanted:
      got = lines[line] if line < len(lines) else 'nothing'
      total += 1
      if same(got, str(want)):
        good += 1
      elif not first:
        first = setTmplt(TEXT['first_wrong'], dict(file=file, line=line, got=got, want=want))
  return total > 0 and good == total, setTmplt(TEXT['values'], dict(good=good, total=total)) + first


def files_outside() -> list[str]:
  """Files and folders outside the clone in the simulator's command file (a leftover folder name in a program)."""
  words = (WORK / 'simulations' / 'in_files').read_text().replace('+', ' ').split()
  return sorted({w for w in words if w.startswith('/') and not Path(w).is_relative_to(ROOT)})


def load(file: Path) -> dict:
  """A YAML file, with the fast loader if there is one."""
  return yaml.load(file.read_text(), getattr(yaml, 'CSafeLoader', yaml.SafeLoader))


@contextmanager
def replaced(file: Path, text: str):
  """While in use, file holds text; afterwards it is as before (removed if it did not exist)."""
  before = file.read_text() if file.is_file() else None
  file.parent.mkdir(parents=True, exist_ok=True)
  file.write_text(text)
  try:
    yield
  finally:
    if before is None:
      file.unlink(missing_ok=True)
    else:
      file.write_text(before)


@contextmanager
def prepared(bench: str):
  """While the bench is simulated: the test's own inputs, and only the clock in the waveform file.
  Without a list of displayed nodes the simulator saves every signal, which the comparison never reads. Inputs and
  signals chosen in the window are put back afterwards."""
  inputs = inputs_file(bench)
  if not inputs.is_file():
    yield
    return
  project = WORK / 'testbenches' / bench
  clock = load(inputs)['Clock'][0]['clkNm']
  with (replaced(project / 'VerilogSpecs' / f'{bench}.yml', inputs.read_text()),
        replaced(project / 'verilog_display_nodes.yml', yaml.safe_dump([f'TB_{bench}.{bench}.{clock}']))):
    yield


def test_bench(bench: str, logs: Path) -> tuple[bool, str]:
  """Simulate a bench as the window's Run Simulation does (simlib/tools/iv_run.py), then compare."""
  since = time.time() - 1
  with prepared(bench):
    wrong, output = run(ROOT / 'simlib', ['tools/iv_run.py', bench], logs / f'{bench}.log', CFG['limits_s']['bench'])
  print('\n'.join('      ' + ln for ln in output.splitlines() if ln.startswith('[sim_run]')), flush=True)      # the run's yml file and inputs
  if wrong:
    return False, wrong
  outside = files_outside()
  if outside:
    return False, setTmplt(TEXT['outside'], dict(files=', '.join(outside)))
  if not expected_file(bench).is_file():
    return True, TEXT['ran']
  return compare(bench, load(expected_file(bench)), WORK / 'simulations', since)


def test_program(test: dict, logs: Path) -> tuple[bool, str]:
  """Run a program test; a part that it skipped (a line starting with SKIPPED) is shown."""
  log = logs / (test['name'].replace('/', '.') + '.log')
  wrong, output = run(test['run_in'], test['args'], log, CFG['limits_s']['program'])
  skipped = [ln.strip() for ln in output.splitlines() if ln.startswith('SKIPPED')]
  return not wrong, wrong or '; '.join(skipped)


class Report:
  """Prints one line for each finished test and counts them."""

  def __init__(self):
    self.count = {'pass': 0, 'FAIL': 0, 'skip': 0}

  def line(self, result: str, name: str, seconds: float, detail: str) -> None:
    self.count[result] += 1
    print(setTmplt(TEXT['line'], dict(result=result, time=f'{seconds:6.1f}', name=name,
                                      detail=f': {detail}' if detail else '')), flush=True)

  def do(self, name: str, test, *args) -> None:
    """Run test(*args) and report it. A test that cannot even be run has failed."""
    start = time.monotonic()
    try:
      good, detail = test(*args)
    except Exception as e:  # noqa: BLE001 -- one test must not stop the others
      good, detail = False, f'{type(e).__name__}: {e}'
    self.line('pass' if good else 'FAIL', name, time.monotonic() - start, detail)


def choose(args) -> tuple[list[dict], list[str], dict]:
  """(program tests, benches, {name: reason}) to run and to skip, for the command line."""
  programs, benches, skipped = program_tests(), bench_tests(), {}
  if args.names:
    wanted = lambda name: any(n.lower() in name.lower() for n in args.names)
    programs = [t for t in programs if wanted(t['name'])]
    needed = {CFG['needs'][t['name']] for t in programs if t['name'] in CFG['needs']}
    benches = [b for b in benches if wanted(b) or b in needed]
  if args.quick:
    benches = [b for b in benches if b in CFG['quick']]
  for name in [t['name'] for t in programs] + benches:
    if name in CFG['skip']:
      skipped[name] = CFG['skip'][name]
  benches = [b for b in benches if b not in skipped]
  for t in programs:
    bench = CFG['needs'].get(t['name'])
    if bench and bench not in benches and not (WORK / 'CircuitLib' / f'{bench}.yml').is_file():
      skipped.setdefault(t['name'], setTmplt(TEXT['needs'], dict(bench=bench)))
  return [t for t in programs if t['name'] not in skipped], benches, skipped


def main() -> int:
  ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  ap.add_argument('names', nargs='*', metavar='NAME', help='only tests with NAME in their name')
  ap.add_argument('--quick', action='store_true', help='the program tests and one test bench')
  ap.add_argument('--all-inputs', action='store_true', help='not the quicker inputs of tools/test_benches')
  ap.add_argument('--list', action='store_true', help='print the names of the tests and stop')
  args = ap.parse_args()
  global all_inputs
  all_inputs = args.all_inputs
  programs, benches, skipped = choose(args)
  if not programs and not benches and not skipped:
    print(setTmplt(TEXT['nothing'], dict(names=' or '.join(args.names))))
    return 1
  if args.list:
    print('\n'.join([t['name'] for t in programs] + benches + [f'{n} (skipped: {why})' for n, why in skipped.items()]))
    return 0

  logs = WORK / 'tests' / time.strftime('%Y-%m-%d_%H%M%S')
  logs.mkdir(parents=True, exist_ok=True)
  start, report = time.monotonic(), Report()
  print(setTmplt(TEXT['head'], dict(root=ROOT, programs=len(programs), benches=len(benches), logs=logs)), flush=True)
  for name, why in skipped.items():
    report.line('skip', name, 0, why)

  later = [t for t in programs if t['name'] in CFG['needs']]          # these use the models that a bench builds
  first = [t for t in programs if t not in later]
  one_by_one = lambda tests: [report.do(t['name'], test_program, t, logs) for t in tests]
  with ThreadPoolExecutor(CFG['at_once']) as pool:
    jobs = [pool.submit(one_by_one, [t for t in first if not t['together']])]
    jobs += [pool.submit(one_by_one, [t]) for t in first if t['together']]
    [j.result() for j in jobs]
  for bench in benches:                          # one at a time: they share the files in work/simulations
    print(setTmplt(TEXT['start'], dict(name=bench)), flush=True)
    report.do(bench, test_bench, bench, logs)
  one_by_one(later)

  n = report.count
  print(setTmplt(TEXT['end'], dict(passed=n['pass'], failed=n['FAIL'], skipped=n['skip'],
                                   time=f'{time.monotonic() - start:.0f}')))
  return 1 if n['FAIL'] else 0


if __name__ == '__main__':
  sys.exit(main())
