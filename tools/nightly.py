#!/usr/bin/env python3
"""Every night on g22: update DigRepo, test it, and put a new snapshot on GitHub.

    vy tools/nightly.py            the whole job; the timer digrepo-nightly runs this at 03:11
    vy tools/nightly.py --quick    on g22: put DigRepo's last commit on GitHub now, without sync and without tests
    vy tools/nightly.py --quick --update    the same, after copying what changed in the source repositories; still without tests
                                   (tools/publish.py runs this; exit status 3: cells new to DigRepo were left out)
    vy tools/nightly.py --status   how the last run ended (from g23 too: it asks g22)
    vy tools/nightly.py --try      everything except publishing: GitHub and DigRepo stay as they are

Everything is done in a new clone, so DigRepo and GitHub change only after all tests have passed (with --quick:
after the check for secrets; the next night tests that snapshot). It never asks anything. Exit status 0: published, or nothing new; 1: failed or refused, and nothing was published.
Settings: tools/nightly.yaml. Document: docs/nightly.md. Timer: tools/install_nightly.sh.
"""
import argparse
import fcntl
import os
import re
import shutil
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
RUN_NAME = re.compile(r'\d{4}-\d\d-\d\d_\d{6}')


class Stop(Exception):
  """A step failed: nothing is published."""


class Night:
  """One run. root: DigRepo; sources: {name: folder} of the source repositories; publish: False for --try;
  quick: True for --quick; update: True for --update; accept_new: True for --accept-new."""

  def __init__(self, root: Path, sources: Path, cfg: dict, publish: bool, quick: bool = False, update: bool = False,
               accept_new: bool = False):
    self.root, self.sources, self.cfg, self.publish = root, sources, cfg, publish
    self.quick, self.update, self.accept_new = quick, update, accept_new
    self.text = cfg['texts']
    self.folder = root / cfg['folder']
    self.stamp = time.strftime('%Y-%m-%d_%H%M%S')
    self.run_folder = self.folder / 'runs' / self.stamp
    self.logs = self.folder / 'logs' / self.stamp
    self.untested = self.folder / 'untested'     # holds the snapshot that --quick published, until a night has tested it
    self.lines = []                              # what result.txt says besides the first line
    self.waiting = False                         # cells wait for the designer's approval

  def say(self, text: str, **values) -> None:
    line = setTmplt(self.text[text], values)
    self.lines.append(line)
    print(line, flush=True)

  def environment(self) -> dict:
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    extra = [str(Path(p).expanduser()) for p in self.cfg['path_add']]
    env['PATH'] = os.pathsep.join(extra + [env.get('PATH', '/usr/local/bin:/usr/bin:/bin')])
    env.update(GIT_TERMINAL_PROMPT='0', GIT_SSH_COMMAND='ssh -o BatchMode=yes -o ConnectTimeout=30')   # never ask
    return env

  def command(self, step: str, args: list, folder: Path, good=(0,)) -> tuple[int, str]:
    """Run args in folder with its output in logs/<step>.log. (exit status, output); Stop unless the status is in good."""
    log = self.logs / f'{step}.log'
    limit = self.cfg['limits_s'].get(step.split('_')[0], self.cfg['limits_s']['git'])
    with open(log, 'a') as fh:
      try:
        status = subprocess.run([str(a) for a in args], cwd=folder, env=self.environment(), stdout=fh,
                                stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, timeout=limit).returncode
      except subprocess.TimeoutExpired:
        raise Stop(setTmplt(self.text['step'], dict(step=step, why=setTmplt(self.text['stopped'], dict(limit=limit)), log=log)))
    output = log.read_text(errors='replace')
    if status not in good:
      raise Stop(setTmplt(self.text['step'], dict(step=step, why=setTmplt(self.text['status'], dict(status=status)), log=log)))
    return status, output

  def git(self, folder: Path, *args, good=(0,)) -> str:
    """A git command's output; Stop with its error unless its exit status is in good."""
    r = subprocess.run(['git', '-C', str(folder), *args], env=self.environment(), capture_output=True, text=True,
                       errors='replace', stdin=subprocess.DEVNULL, timeout=self.cfg['limits_s']['git'])
    if r.returncode not in good:
      raise Stop(f'git {args[0]}: {r.stderr.strip()[-300:]}')
    return r.stdout.strip()

  def clone(self) -> Path:
    """Step 1: a new clone of DigRepo's committed main."""
    clone = self.run_folder / 'sync'
    self.git(self.root, 'clone', '-q', '--no-checkout', str(self.root), str(clone))
    self.git(clone, 'checkout', '-q', '-B', 'main', 'refs/remotes/origin/main')
    for key in ('user.name', 'user.email'):       # the sync commits in the clone under the same name as in DigRepo
      value = self.git(self.root, 'config', '--get', key, good=(0, 1))
      if value:
        self.git(clone, 'config', key, value)
    return clone

  def usable_sources(self) -> list[str]:
    """The sources whose repository is on its main branch: an open iteration must not be published."""
    names = []
    for name, folder in yaml.safe_load(self.sources.read_text()).items():
      branch = self.git(Path(folder).expanduser(), 'branch', '--show-current')
      if branch in self.cfg['source_branches']:
        names.append(name)
      else:
        self.say('left_out', name=name, branch=branch or '(none)')
    return names

  def sync(self, clone: Path) -> None:
    """Step 2: sync/sync.py in the clone. Cells that are new to DigRepo wait for the designer; the rest goes on."""
    manifest = yaml.safe_load((clone / 'sync' / 'manifest.yaml').read_text())
    names = [n for n in self.usable_sources() if n in manifest]
    if not names:
      raise Stop(self.text['no_source'])
    program = [sys.executable, 'sync/sync.py', '--sources', self.sources]
    status, _ = self.command('sync_check', [*program, '--check', '--only', *names], clone, good=(0, 1))
    if status == 0:
      return self.say('up_to_date')
    accept = ['--accept-new'] if self.accept_new else []
    status, output = self.command('sync', [*program, *accept, '--only', *names], clone, good=(0, 3))
    if status == 3:                               # held: cells of a source with marks
      self.waiting = True
      self.say('held')
      if self.update:
        self.say('new_cells', cells=', '.join(l.split()[0] for l in output.splitlines() if l.startswith('    ')))
      names = [n for n in names if not manifest[n].get('marks')]
      if not names:
        return
      _, output = self.command('sync_others', [*program, '--only', *names], clone)
    self.say('synced', last=output.strip().splitlines()[-1])

  def snapshot(self, clone: Path) -> tuple[str, bool]:
    """Step 3: (the snapshot of the clone's files, whether it is new). Its parent is the last snapshot."""
    ref = self.cfg['snapshot_ref']
    self.git(clone, 'fetch', '-q', str(self.root), f'+{ref}:{ref}')
    last = self.git(clone, 'rev-parse', ref)
    if self.git(clone, 'rev-parse', f'{last}^{{tree}}') == self.git(clone, 'rev-parse', 'HEAD^{tree}'):
      return last, False
    message = setTmplt(self.text['snapshot'], dict(date=time.strftime('%F'), main=self.git(clone, 'rev-parse', '--short', 'HEAD')))
    return self.git(clone, 'commit-tree', 'HEAD^{tree}', '-p', last, '-m', message), True

  def check_secrets(self, clone: Path, new: str) -> None:
    """Step 4: Stop if the snapshot, or the history that is pushed with it, holds something secret."""
    secret = self.cfg['secret']
    names = self.git(clone, 'ls-tree', '-r', '--name-only', new).splitlines()
    found = [n for n in names if re.search(secret['names'], n)]
    patterns = [a for p in secret['contents'] for a in ('-e', p)]
    found += self.git(clone, 'grep', '-lE', *patterns, new, good=(0, 1)).splitlines()
    found += self.git(clone, 'log', '--format=%h (history)', new, '--', *secret['history']).splitlines()
    if found:
      raise Stop(setTmplt(self.text['secret'], dict(what=', '.join(found[:5]))))

  def test(self, clone: Path, new: str) -> None:
    """Step 5: all tests, in another new clone that holds only the snapshot, as a user of GitHub gets it."""
    test = self.run_folder / 'test'
    self.git(clone, 'branch', '-q', 'snapshot', new)
    self.git(clone, 'clone', '-q', '--single-branch', '--branch', 'snapshot', str(clone), str(test))
    self.command('setup', ['sh', 'setup.sh'], test)
    status, output = self.command('test', [test / '.venv/bin/python', 'tools/test_clone.py'], test, good=(0, 1))
    self.say('tests', last=output.strip().splitlines()[-1] if output.strip() else '-')
    if status:
      failed = [l for l in output.splitlines() if l.startswith('FAIL')]
      raise Stop('; '.join(failed[:3]) or setTmplt(self.text['status'], dict(status=status)))

  def on_github(self) -> str:
    """The commit GitHub has now ('' for an empty repository)."""
    return self.git(self.root, 'ls-remote', self.cfg['remote'], f'refs/heads/{self.cfg["remote_branch"]}').split('\t')[0]

  def push(self, clone: Path, new: str) -> None:
    """Step 6: the snapshot goes to GitHub, never with force, and never DigRepo's main."""
    self.git(clone, 'push', '-q', self.cfg['remote'], f'{new}:refs/heads/{self.cfg["remote_branch"]}')
    self.git(self.root, 'fetch', '-q', str(clone), f'{new}:{self.cfg["snapshot_ref"]}')

  def update_main(self, clone: Path) -> None:
    """Step 7: DigRepo's main gets the sync's commit, if nothing has happened there meanwhile. Never a Stop."""
    new = self.git(clone, 'rev-parse', 'HEAD')
    if self.git(self.root, 'rev-parse', 'refs/heads/main') == new:
      return
    try:
      if self.git(self.root, 'branch', '--show-current') != 'main':
        raise Stop('it is on another branch')
      self.git(self.root, 'fetch', '-q', str(clone), 'main')
      self.git(self.root, 'merge', '-q', '--ff-only', new)
      self.say('main_moved', new=new[:7])
    except Stop as why:
      self.say('main_kept', why=' '.join(str(why).split()))

  def tidy(self) -> None:
    """Delete the oldest run folders, made by this program, beyond `keep`."""
    runs = sorted(p for p in (self.folder / 'runs').iterdir()
                  if RUN_NAME.fullmatch(p.name) and p.is_dir() and not p.is_symlink())
    for old in runs[:-self.cfg['keep']]:
      shutil.rmtree(old, ignore_errors=True)

  def quick_steps(self) -> str:
    """--quick: steps 1, 3, 4 and 6 only, with --update also 2 and 7; the first line of the result."""
    changed = self.git(self.root, 'diff', '--name-only', 'HEAD').splitlines()
    if changed:
      self.say('not_committed', files=', '.join(changed[:5]) + (' ...' if len(changed) > 5 else ''))
    clone = self.clone()
    if self.update:
      self.sync(clone)
    new, is_new = self.snapshot(clone)
    short = new[:7]
    if not is_new and self.on_github() == new:
      if self.update and self.publish:
        self.update_main(clone)
      return setTmplt(self.text['nothing'], dict(new=short))
    self.check_secrets(clone, new)
    if not self.publish:
      return setTmplt(self.text['tried_quick'], dict(new=short))
    self.untested.write_text(new)                # before the push: if this run is cut off, the night tests once too often, not too seldom
    self.push(clone, new)
    if self.update:
      self.update_main(clone)
    return setTmplt(self.text['published_quick'], dict(new=short))

  def is_untested(self, new: str) -> bool:
    """Whether --quick published this snapshot and no night has tested it yet."""
    return self.untested.is_file() and self.untested.read_text().strip() == new

  def steps(self) -> str:
    """The whole job; the first line of the result."""
    clone = self.clone()
    self.sync(clone)
    new, is_new = self.snapshot(clone)
    short = new[:7]
    if not is_new and not self.is_untested(new) and self.on_github() == new:
      if self.publish:
        self.update_main(clone)
      return setTmplt(self.text['nothing'], dict(new=short))
    self.check_secrets(clone, new)
    self.test(clone, new)
    if not self.publish:
      return setTmplt(self.text['tried'], dict(new=short))
    self.push(clone, new)
    self.untested.unlink(missing_ok=True)
    self.update_main(clone)
    return setTmplt(self.text['published'], dict(new=short))

  def run(self) -> int:
    """All steps, result.txt, and a message on the screen if the designer is needed. The exit status."""
    self.run_folder.mkdir(parents=True)
    self.logs.mkdir(parents=True)
    start, status = time.time(), 0
    try:
      result = self.quick_steps() if self.quick else self.steps()
    except (Stop, OSError, subprocess.SubprocessError) as why:
      result, status = setTmplt(self.text['failed'], dict(why=why)), 1
    text = setTmplt(self.text['result'], dict(
      result=result, start=time.strftime('%F %H:%M', time.localtime(start)), minutes=f'{(time.time() - start) / 60:.1f}',
      machine=socket.gethostname(), lines='\n'.join(self.lines), logs=self.logs))
    (self.logs / 'result.txt').write_text(text)
    (self.folder / 'result.txt').write_text(text)
    if self.publish and not self.quick:
      (self.folder / 'night.txt').write_text(text)          # kept until the next night, whatever --quick does in the daytime
    print(result, flush=True)
    if status or self.waiting and not self.update:
      self.notify(result)
    self.tidy()
    return 3 if self.waiting and self.update and not status else status

  def notify(self, result: str) -> None:
    """A message on the screen that stays until it is clicked. Without a screen: nothing."""
    try:
      subprocess.run(['notify-send', '-u', 'critical', setTmplt(self.text['title'], dict(result=result[:80])),
                      '\n'.join(self.lines)], timeout=20, capture_output=True)
    except (OSError, subprocess.SubprocessError):
      pass


def show_status(cfg: dict) -> int:
  """Print result.txt of the last run on the publishing machine, and night.txt if the last night was another run."""
  file = ROOT / cfg['folder'] / 'result.txt'
  night = file.with_name('night.txt')
  if socket.gethostname() != cfg['machine']:
    r = subprocess.run(['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=10', cfg['machine'], sys.executable, str(Path(__file__).resolve()), '--status'],
                       capture_output=True, text=True, stdin=subprocess.DEVNULL)
    text = r.stdout or r.stderr
  else:
    text = file.read_text() if file.is_file() else ''
    if night.is_file() and night.read_text() != text:
      text += cfg['texts']['last_night'] + night.read_text()
  print(text.strip() or setTmplt(cfg['texts']['no_result'], dict(file=file)))
  return 0 if text.startswith('OK') else 1


def main() -> int:
  ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  ap.add_argument('--status', action='store_true', help='how the last run ended')
  ap.add_argument('--try', dest='attempt', action='store_true', help='everything except publishing')
  ap.add_argument('--quick', action='store_true', help='publish the last commit now, without sync and tests')
  ap.add_argument('--update', action='store_true', help='with --quick: first copy what changed in the source repositories')
  ap.add_argument('--accept-new', action='store_true', help='with --update: also copy cells that DigRepo does not have yet')
  a = ap.parse_args()
  if a.update and not a.quick or a.accept_new and not a.update:
    ap.error(CFG['texts']['options'])
  if a.status:
    return show_status(CFG)
  if not a.attempt and socket.gethostname() != CFG['machine']:
    print(setTmplt(CFG['texts']['not_here'], dict(machine=CFG['machine'])))
    return 1
  sources = yaml.safe_load((ROOT / 'sync' / 'deps_ui.yaml').read_text())['sources_file']
  folder = ROOT / CFG['folder']
  folder.mkdir(parents=True, exist_ok=True)
  with open(folder / 'lock', 'w') as lock:
    try:
      fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
      print(CFG['texts']['busy'])
      return 1
    return Night(ROOT, Path(sources).expanduser(), CFG, not a.attempt, a.quick, a.update, a.accept_new).run()


if __name__ == '__main__':
  sys.exit(main())
