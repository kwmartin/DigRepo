#!/usr/bin/env python3
"""Put today's work on GitHub in one command, from g22 or g23, without tests: the nightly run does the tests.

    vy tools/publish.py            devsync; copy what changed into DigRepo and publish it, on g22; devsync again
    vy tools/publish.py --copy     the same without the first devsync (g22 already has everything)

It asks only what devsync asks, and whether cells that DigRepo does not have yet may become public.
Exit status 0: published, or nothing new; 1: something failed, and the last line says what.
Settings and texts: tools/publish.yaml. Document: docs/publish.md. The work on g22 is done by tools/nightly.py --quick --update.
"""
import argparse
import shlex
import socket
import subprocess
import sys
import time
from pathlib import Path
from string import Template

import yaml

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

ROOT = Path(__file__).resolve().parent.parent
CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())
TEXT = CFG['texts']


def on_publisher(args: list, **options) -> subprocess.CompletedProcess:
  """Run args in DigRepo's folder on the publishing machine: here, or over ssh. The folder is the same on both."""
  if socket.gethostname() == CFG['machine']:
    return subprocess.run(args, cwd=ROOT, stdin=subprocess.DEVNULL, **options)
  remote = f'cd {shlex.quote(str(ROOT))} && {shlex.join(args)}'
  return subprocess.run(['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=10', CFG['machine'], remote],
                        stdin=subprocess.DEVNULL, **options)


def digrepo_commit() -> str:
  """The commit of DigRepo's main on the publishing machine."""
  return on_publisher(['git', 'rev-parse', 'main'], capture_output=True, text=True).stdout.strip()


def copy_and_publish(*more: str) -> int:
  """tools/nightly.py --quick --update on the publishing machine. 0: done; 3: done, but new cells were left out."""
  return on_publisher([sys.executable, '-u', 'tools/nightly.py', '--quick', '--update', *more]).returncode


def devsync() -> bool:
  """Make g22 and g23 identical. Its questions and messages appear as usual."""
  return subprocess.run(CFG['devsync']).returncode == 0


def yes(question: str) -> bool:
  """The designer's answer; without a terminal: no."""
  return sys.stdin.isatty() and input(question).strip().lower() in ('y', 'yes')


def publish(first_devsync: bool) -> str:
  """All steps. The name of the text that says how it ended."""
  if first_devsync and not devsync():
    return 'devsync_failed'
  before = digrepo_commit()
  if not before:
    return 'no_machine'
  status = copy_and_publish()
  left_out = status == 3
  if left_out and yes(TEXT['new_cells']):
    status = copy_and_publish('--accept-new')
    left_out = False
  if status not in (0, 3):
    return 'publish_failed'
  if digrepo_commit() != before and not devsync():      # DigRepo has a new commit: the other machine gets it
    return 'second_failed'
  return 'done_without' if left_out else 'done'


def main() -> int:
  ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  ap.add_argument('--copy', action='store_true', help='without the first devsync')
  a = ap.parse_args()
  start = time.time()
  end = publish(not a.copy)
  print(setTmplt(TEXT[end], dict(seconds=round(time.time() - start))))
  return 0 if end.startswith('done') else 1


if __name__ == '__main__':
  sys.exit(main())
