#!/usr/bin/env python3
"""Sandbox mode for iterating the fixing rules (CarrySave docs/procedures/xschem_drawing.md section 8).

  vy tools/fix_sandbox.py CELL [--lib PATH] [--rules FILE] [--try ID,ID] [--no-view] [--fresh] [--close] [--install]

The sandbox (out/sandbox/<CELL>/) holds the rules and copies of the cell; nothing in it ever replaces a
library cell. orig/ keeps the pristine copies (the baseline; hand edits to the cell itself belong here),
work/ is regenerated from orig/ at every run (the modified .sch/.sym that xschem shows), rules.yaml is
the rules file this loop iterates on (a copy of tools/fix_in_place_rules.yaml, or --rules FILE), and
state.yaml records the xschem windows this mode opened.

The loop: run (tools/fix_in_place.py on the work copy — pin phase scoped to the sandbox with --sandbox,
no dialog, rendered; the modified .sch opened in xschem on DISPLAY=:1, one window at a time, the previous
one closed) -> view -> edit rules.yaml (or re-run with --try ID) -> run again ... until the rules are
satisfactory. Then:
  --close    close the xschem windows this mode opened (the PIDs are in state.yaml)
  --install  copy the sandbox rules.yaml over tools/fix_in_place_rules.yaml — only the rules; the sandbox
             .sch/.sym are never installed. The real change then happens by running tools/fix_in_place.py
             on the real cells, with the dry-run review of section 8.
A rule with status: enforced in rules.yaml is applied by fix_in_place.py; --try ID applies it for one run
whatever its status (a trial without editing the file). Every number a rule reads is in its params:
(grid units, 1g = one xschem grid unit).
"""
import argparse, difflib, os, shutil, signal, subprocess, sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT / 'lib'))
from copy_folders import load_cfg, xschem_rc                  # noqa: E402
CFG = load_cfg(ROOT / 'tools' / 'fix_in_place.yaml')
PY, STD = CFG['python'], Path(CFG['std28_lib'])
SANDBOX = ROOT / 'out' / 'sandbox'


def find_cell(cell, lib=None):
  """(sch, sym) of CELL in std28_lib; lib = the library folder (e.g. .../std28_lib/km_lib), else searched."""
  if lib:
    root = Path(lib)
  else:
    hits = sorted(STD.glob(f'*/sch/{cell}.sch'))
    if not hits:
      sys.exit(f'{cell}.sch not found under {STD}/*/sch/ (give --lib PATH)')
    if len(hits) > 1:
      sys.exit(f'{cell}.sch found in several libraries: {[str(h) for h in hits]} (give --lib PATH)')
    root = hits[0].parent.parent
  sch, sym = root / 'sch' / f'{cell}.sch', root / 'sym' / f'{cell}.sym'
  if not sch.exists():
    sys.exit(f'{sch} does not exist')
  return sch, sym


def load_state(sb):
  p = sb / 'state.yaml'
  return yaml.safe_load(p.read_text()) if p.exists() else {'opened': [], 'runs': []}


def save_state(sb, st):
  (sb / 'state.yaml').write_text(yaml.safe_dump(st, sort_keys=False))


def kill_opened(st):
  """Close the xschem windows this mode opened (item 15.10iv: TERM, then KILL if still alive)."""
  for pid in st.get('opened', []):
    try:
      os.kill(pid, signal.SIGTERM)
    except ProcessLookupError:
      pass
  st['opened'] = []


def main():
  ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
  ap.add_argument('cell')
  ap.add_argument('--lib', help='the library folder of the cell (default: searched under std28_lib)')
  ap.add_argument('--rules', help='the rules file to copy into the sandbox (default tools/fix_in_place_rules.yaml)')
  ap.add_argument('--try', dest='try_rules', default='',
                  help='comma-separated rule ids applied for this run whatever their status')
  ap.add_argument('--no-view', action='store_true', help='do not open xschem (report and render only)')
  ap.add_argument('--fresh', action='store_true', help='re-copy orig/ from the library (reset the baseline)')
  ap.add_argument('--close', action='store_true', help='close the xschem windows this mode opened')
  ap.add_argument('--install', action='store_true', help='copy the sandbox rules over tools/fix_in_place_rules.yaml')
  args = ap.parse_args()

  sch0, sym0 = find_cell(args.cell, args.lib)
  sb = SANDBOX / args.cell
  st = load_state(sb)

  if args.close:
    kill_opened(st)
    save_state(sb, st)
    print(f'closed the xschem windows of the sandbox {sb}')
    return 0

  if args.install:
    src, dst = sb / 'rules.yaml', ROOT / 'tools' / 'fix_in_place_rules.yaml'
    if not src.exists():
      sys.exit(f'{src} does not exist: run the sandbox first')
    d = list(difflib.unified_diff(dst.read_text().splitlines(), src.read_text().splitlines(),
                                  'installed', 'sandbox', lineterm=''))
    if d:
      print('\n'.join(d[:60]))
    else:
      print('(the sandbox rules are identical to the installed ones)')
    shutil.copy2(src, dst)
    print(f'installed the rules: {dst} — only the rules; the sandbox .sch/.sym are NOT installed')
    print('the real change now happens by running tools/fix_in_place.py on the real cells (section 8)')
    return 0

  # setup: orig/ (the baseline) and rules.yaml
  if args.fresh or not (sb / 'orig' / sch0.name).exists():
    (sb / 'orig').mkdir(parents=True, exist_ok=True)
    shutil.copy2(sch0, sb / 'orig' / sch0.name)
    if sym0.exists():
      shutil.copy2(sym0, sb / 'orig' / sym0.name)
    print(f'orig/ copied from {sch0.parent}' + ('' if sym0.exists() else f' (no {sym0.name})'))
  if not (sb / 'rules.yaml').exists():
    rules_src = Path(args.rules) if args.rules else ROOT / 'tools' / 'fix_in_place_rules.yaml'
    shutil.copy2(rules_src, sb / 'rules.yaml')
    print(f'rules copied from {rules_src}')

  # run: work/ regenerated from orig/, then fix_in_place.py on the work copy
  work = sb / 'work' / 'lib'
  (work / 'sch').mkdir(parents=True, exist_ok=True)
  (work / 'sym').mkdir(parents=True, exist_ok=True)
  shutil.copy2(sb / 'orig' / sch0.name, work / 'sch' / sch0.name)
  if (sb / 'orig' / sym0.name).exists():
    shutil.copy2(sb / 'orig' / sym0.name, work / 'sym' / sym0.name)
  cmd = [PY, str(ROOT / 'tools' / 'fix_in_place.py'), str(work / 'sch' / sch0.name), '--yes',
         '--sandbox', str(work), '--rules', str(sb / 'rules.yaml')]
  if args.try_rules:
    cmd += ['--try', args.try_rules]
  pp = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
  print(pp.stdout, end='')
  if pp.stderr:
    print(pp.stderr, end='', file=sys.stderr)
  run_dir = next((ln.split('saved in ', 1)[1] for ln in pp.stdout.splitlines() if 'saved in ' in ln), None)
  if run_dir:
    st['runs'].append(run_dir)
    save_state(sb, st)
    print(f'run folder: {run_dir} (report.txt, before.png, after.png)')

  # view: one xschem window at a time (item 15.10iv), the PID recorded so --close can close it
  if not args.no_view:
    kill_opened(st)
    env = {**os.environ, 'DISPLAY': ':1'}
    p = subprocess.Popen(['xschem', *xschem_rc(), str(work / 'sch' / sch0.name)], cwd=str(work),
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)
    st['opened'].append(p.pid)
    save_state(sb, st)
    print(f'view: opened xschem PID {p.pid} on {work / "sch" / sch0.name} (DISPLAY=:1)')

  print(f'next: edit {sb / "rules.yaml"} (or re-run with --try ID), re-run; --close and --install when satisfied')
  return pp.returncode


if __name__ == '__main__':
  sys.exit(main())