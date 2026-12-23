#!/usr/bin/env python3
"""devsync: make g22 and g23 identical. Run it at the start and at the end of every session, on either
machine, the same way (designer, 2026-11-07). How to use it and exactly what it does: DEV_PROCESS.md,
beside this file; the repositories and messages: devsync.yaml.

  devsync              synchronize
  devsync --dry-run    say what would be done; change nothing
  devsync --id         this machine's state number (64 bits) and each repository's identifier; changes nothing
  devsync --check      both machines' state numbers: SAME or DIFFERENT, and which repositories; changes nothing

Exit status 0 when g22 and g23 are identical, 1 otherwise.
"""
import argparse
import datetime
import hashlib
import os
import shlex
import socket
import subprocess
import sys
import time

import yaml
from string import Template

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)
HERE = os.path.dirname(os.path.realpath(__file__))
CFG = yaml.safe_load(open(os.path.join(HERE, 'devsync.yaml')))
TEST = os.environ.get('DEVSYNC_TEST')    # tests only: a folder holding g22/ and g23/ copies of the repos; no ssh
ME = os.environ.get('DEVSYNC_MACHINE') or socket.gethostname()   # DEVSYNC_MACHINE: tests only
MACHINES = CFG['machines']
TRUTH = CFG['truth']
NOHOOK = ['-c', 'core.hooksPath=/dev/null']   # devsync moves the commits itself: no post-commit push
DRY = False
GEN, FETCHED = {}, {}   # per repo: changes made so far; per (machine, repo): GEN at its last fetch
KEPT = set()       # machines whose std28_lib edits on main the designer kept: register on g22 after the sync
ASK_EDITS = True   # the second pass (after register) asks nothing
DRY_ITER = set()   # dry run: (machine, repo name) on an iteration; its uncommitted files would go into the iteration

class Stop(Exception):
  """The designer must act (the message printed says how); this repository stays NOT synchronized."""

def say(key, **kw):
  print(setTmplt(CFG['msg'][key], kw), flush=True)

def ask(key, choices, **kw):
  if not sys.stdin.isatty() and not TEST:     # a test pipes its answers in
    say('no_tty')
    raise Stop
  while True:
    try:
      a = input(setTmplt(CFG['msg'][key], kw)).strip()
    except (EOFError, KeyboardInterrupt):
      print()
      return None
    if a in choices:
      return a

def ask_name(key, default, **kw):
  """A name typed by the designer (letters, digits, _ . -); Enter gives default."""
  while True:
    try:
      a = input(setTmplt(CFG['msg'][key], {**kw, 'default': default})).strip()
    except (EOFError, KeyboardInterrupt):
      print()
      return None
    a = a or default
    if all(ch.isalnum() or ch in '_.-' for ch in a):
      return a

def other(m):
  return [x for x in MACHINES if x != m][0]

def loc(m, path):
  """Where path is on machine m (in a test, inside DEVSYNC_TEST/m)."""
  return os.path.join(TEST, m) + path if TEST else path

def url(m, path):
  """How the other machine reaches repository path on m."""
  return loc(m, path) if TEST else f'{m}:{path}'

def run(m, cmd, cwd=None, env=None):
  """Run cmd (a list) on machine m: here, or over ssh."""
  if TEST or m == ME:
    if cwd and not os.path.isdir(cwd):
      return subprocess.CompletedProcess(cmd, 1, '', f'{cwd}: no such folder')
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, errors='replace', stdin=subprocess.DEVNULL,
                          env={**os.environ, **(env or {})})
  line = (f'cd {shlex.quote(cwd)} && ' if cwd else '') + shlex.join(cmd)
  return subprocess.run(['ssh', *CFG['ssh'], m, line], capture_output=True, text=True, errors='replace',
                        stdin=subprocess.DEVNULL)    # never the designer's typed answers

def changes_branches(args):
  """Whether git args can move a branch (so the other machine's last fetch is out of date)."""
  a = list(args)
  while a[:1] == ['-c']:
    a = a[2:]
  if a[0] == 'fetch':
    return not any(x.startswith('+refs/heads/*:refs/remotes/') for x in a)
  return a[0] in ('commit', 'merge', 'reset', 'switch') or (a[0] == 'branch' and '--show-current' not in a)

def git(m, repo, *args):
  if changes_branches(args):
    GEN[repo['name']] = GEN.get(repo['name'], 0) + 1
  return run(m, ['git', *args], cwd=loc(m, repo['path']))

def out(m, repo, *args):
  return git(m, repo, *args).stdout.strip()

def err(r):
  lines = (r.stderr or r.stdout).strip().splitlines()
  return lines[-1] if lines else f'exit status {r.returncode}'

def head(m, repo, ref='HEAD'):
  r = git(m, repo, 'rev-parse', '--verify', '-q', ref + '^{commit}')
  return r.stdout.strip() if r.returncode == 0 else None

def branch(m, repo):
  return out(m, repo, 'branch', '--show-current')

def is_anc(m, repo, a, b):
  return git(m, repo, 'merge-base', '--is-ancestor', a, b).returncode == 0

def has(m, repo, sha):
  return git(m, repo, 'cat-file', '-e', sha + '^{commit}').returncode == 0

def keep_out():
  return [f':(exclude){p}' for p in CFG['local_only']]

def dirty(m, repo):
  """Uncommitted changes (new files included, local_only left out), as paths."""
  if (m, repo['name']) in DRY_ITER:
    return []
  r = git(m, repo, 'status', '--porcelain', '--untracked-files=all', '--', '.', *keep_out())
  files = [l[3:] for l in r.stdout.splitlines() if l.strip()]
  sub = repo.get('submodule')
  if sub and any((m, r['name']) in DRY_ITER for r in CFG['repos'] if r['path'] == os.path.join(repo['path'], sub)):
    files = [f for f in files if f != sub]     # the reset would put the submodule back at main
  return files

def listed(files, n=8):
  return ', '.join(files[:n]) + (' ...' if len(files) > n else '')

def stamp():
  return datetime.datetime.now().isoformat(timespec='seconds')

# --- the steps ---------------------------------------------------------------------------------------

def reachable():
  if TEST:
    return
  o = other(ME)
  r = subprocess.run(['ssh', *CFG['ssh'], o, 'true'], capture_output=True, text=True, errors='replace',
                     stdin=subprocess.DEVNULL)
  if r.returncode:
    say('unreachable', other=o, err=err(r))
    sys.exit(1)

def check_repo(repo):
  for m in MACHINES:
    if git(m, repo, 'rev-parse', '--git-dir').returncode:
      say('missing', machine=m, path=repo['path'])
      raise Stop
    if not branch(m, repo):
      say('detached', machine=m, name=repo['name'], head=(head(m, repo) or '?')[:8], path=repo['path'])
      raise Stop

def xschem_running(m):
  if TEST:
    return os.path.exists(os.path.join(TEST, m, 'xschem.running'))
  return run(m, ['pgrep', '-x', 'xschem']).returncode == 0

def parent_of(repo):
  for r in CFG['repos']:
    if r.get('submodule') and os.path.join(r['path'], r['submodule']) == repo['path']:
      return r
  return None

def close_iterations(repo):
  """Step 2: an open iteration is saved on its branch (iterate.py reset); std28_lib goes back to main."""
  for m in MACHINES:
    b = branch(m, repo)
    if not b.startswith('iter/'):
      continue
    if DRY:
      say('would_reset', machine=m, branch=b)
      DRY_ITER.add((m, repo['name']))
      continue
    if xschem_running(m):
      say('xschem', machine=m, branch=b)
      raise Stop
    r = iterate(m, repo, 'reset')
    GEN[repo['name']] = GEN.get(repo['name'], 0) + 1
    if branch(m, repo).startswith('iter/'):
      say('reset_failed', machine=m, branch=b, out=(r.stdout + r.stderr).rstrip())
      raise Stop
    say('reset', machine=m, branch=b)

def iterate(m, repo, *args):
  """Run cnvrtViewDrw's lib/iterate.py on machine m."""
  cmd, env = [CFG['python'], CFG['iterate'], *args], None
  if TEST:                                     # iterate.py's own test options: a scratch std28_lib
    cmd += ['--std28', loc(m, repo['path']), '--force']
    env = {'ITER_MACHINE': m, 'ITER_VERILOGPARSE': loc(m, parent_of(repo)['path'])}
  return run(m, cmd, cwd=os.path.dirname(os.path.dirname(CFG['iterate'])), env=env)

def edits_on_main(repo):
  """Step 2b: std28_lib edited on main without an iteration. The designer keeps the edits in main (committed in
  step 3; register runs on g22 after the sync) or saves them as an iteration (iterate.py start + reset)."""
  if not ASK_EDITS:
    return
  for m in MACHINES:
    if branch(m, repo) != repo.get('branch', 'main'):
      continue
    files = dirty(m, repo)
    if not files:
      continue
    if DRY:
      say('would_ask_edits', machine=m, n=len(files), files=listed(files))
      continue
    say('edits', machine=m, n=len(files), files=listed(files, 20))
    a = ask('ask_edits', ['k', 's'])
    if a is None:
      say('aborted', name=repo['name'])
      raise Stop
    if a == 'k':
      KEPT.add(m)
      say('edits_kept', machine=m)
      continue
    name = ask_name('ask_iter_name', datetime.datetime.now().strftime(CFG['edits_name']))
    if name is None:
      say('aborted', name=repo['name'])
      raise Stop
    if xschem_running(m):
      say('xschem_edits', machine=m)
      raise Stop
    r1 = iterate(m, repo, 'start', name, '--carry-ver')
    r2 = iterate(m, repo, 'reset') if branch(m, repo).startswith('iter/') else None
    GEN[repo['name']] = GEN.get(repo['name'], 0) + 1
    if branch(m, repo) != repo.get('branch', 'main') or dirty(m, repo):
      say('save_failed', machine=m, name=name,
          out=(r1.stdout + r1.stderr + (r2.stdout + r2.stderr if r2 else '')).rstrip())
      raise Stop
    say('edits_saved', machine=m, branch=branch_of(m, name), name=name)

def branch_of(m, name):
  return setTmplt(CFG['iter_branch'], {'machine': m, 'name': name})

def register():
  """After a sync where the designer kept std28_lib edits on main: lib/merge.py register on g22 (the changed
  cells checked again, out/ takes their files, as iterate.py keep does)."""
  if TEST:
    say('register_test')
    return
  cnv = os.path.dirname(os.path.dirname(CFG['iterate']))
  say('register', machine=TRUTH)
  r = run(TRUTH, [CFG['python'], os.path.join(cnv, 'lib', 'merge.py'), 'register'], cwd=cnv)
  print('\n'.join('  | ' + l for l in (r.stdout + r.stderr).splitlines() if not l.startswith('next:')), flush=True)
  if r.returncode:
    say('register_failed', machine=TRUTH)

def precheck(repo):
  """A repository's own check before its uncommitted files are committed (devsync.yaml `precheck`, a script
  in the repository run with `python`; designer, 2026-11-17): cnvrtViewDrw's lib/handsaved.py lists files in
  out/ that no converter tool wrote (saved by hand from xschem). A failing check stops this repository, so
  nothing hand-saved is committed into out/. Skipped on a machine that doesn't have the script yet."""
  if TEST or not repo.get('precheck'):
    return
  script = os.path.join(repo['path'], repo['precheck'])
  for m in MACHINES:
    if run(m, ['test', '-f', script]).returncode:
      say('precheck_missing', machine=m, script=script)
      continue
    r = run(m, [CFG['python'], script], cwd=repo['path'])
    if r.returncode:
      print('\n'.join('  | ' + l for l in (r.stdout + r.stderr).splitlines() if not l.startswith('next:')), flush=True)
      say('precheck_stop', machine=m, name=repo['name'], script=script)
      raise Stop

def postcheck(look=False):
  """Each repository's check after the sync (devsync.yaml `postcheck`, a script in the repository run with
  `python` on both machines; designer, 2026-12-08): SimLib's tools/check_models.py checks that the compiled
  std28 models, outside git, are the build whose SHA-256 is committed (g22 ran without them from 2026-12-02).
  A failure makes the result DIFFERENT. Skipped on a machine without the script. TwosCmplt_Rust's
  tools/build_tools.py builds the programs whose source is newer (designer, 2026-12-22); with look, or in a dry
  run, a script gets `postcheck_look`'s arguments, with which it must change nothing.
  Returns True when every check passed."""
  ok = True
  for repo in CFG['repos']:
    if not repo.get('postcheck'):
      continue
    for m in MACHINES:
      script = loc(m, os.path.join(repo['path'], repo['postcheck']))
      if run(m, ['test', '-f', script]).returncode:
        say('postcheck_missing', machine=m, script=script)
        continue
      args = repo.get('postcheck_look', []) if look or DRY else []
      r = run(m, [CFG['python'], script, *args], cwd=loc(m, repo['path']))
      if r.returncode:
        print('\n'.join('  | ' + l for l in (r.stdout + r.stderr).splitlines()), flush=True)
        say('postcheck_fail', machine=m, name=repo['name'], script=repo['postcheck'])
        ok = False
      elif r.stdout.strip():
        print('  ' + r.stdout.strip().splitlines()[-1], flush=True)   # the check's own one line
  return ok

def commit_dirty(m, repo):
  """Step 3: every uncommitted change (local_only left out) is committed on the current branch."""
  files = dirty(m, repo)
  if not files:
    return
  if DRY:
    say('would_commit', machine=m, n=len(files), files=listed(files))
    return
  git(m, repo, 'add', '-A', '--', '.', *keep_out())
  r = git(m, repo, *NOHOOK, 'commit', '-q', '-m',
          setTmplt(CFG['commit'], {'machine': m, 'date': stamp(), 'files': listed(files, 20)}))
  if r.returncode:
    say('commit_failed', machine=m, err=err(r))
    raise Stop
  say('committed', machine=m, n=len(files), sha=head(m, repo)[:8], files=listed(files))

def fetch(m, repo):
  """Copy the other machine's branches into refs/remotes/<other>/* on m (no file or branch of m changes)."""
  o, gen = other(m), GEN.get(repo['name'], 0)
  if FETCHED.get((m, repo['name'])) == gen:     # nothing moved since m's last fetch
    return
  r = git(m, repo, 'fetch', '-q', '--no-tags', url(o, repo['path']), f'+refs/heads/*:refs/remotes/{o}/*')
  if r.returncode:
    say('fetch_failed', machine=m, other=o, err=err(r))
    raise Stop
  FETCHED[(m, repo['name'])] = gen

def ff(m, repo, target, to, quiet_fail=False):
  old = head(m, repo)
  r = git(m, repo, 'merge', '-q', '--ff-only', to)
  if r.returncode:
    if quiet_fail:
      return False
    say('ff_failed', machine=m, branch=target, err=err(r))
    raise Stop
  say('ff', machine=m, branch=target, old=old[:8], new=head(m, repo)[:8])
  return True

def catch_up(m, repo, target):
  """Before committing: fast-forward m if it is only behind (refused, and left, if a change of m's is in the way)."""
  fetch(m, repo)
  mine, theirs = head(m, repo, target), head(m, repo, f'refs/remotes/{other(m)}/{target}')
  if theirs and mine != theirs and is_anc(m, repo, mine, theirs):
    ff(m, repo, target, theirs, quiet_fail=True)

def choose_branch(repo):
  """The branch both machines end on: devsync.yaml's, or g22's; asked when the machines differ."""
  b = {m: branch(m, repo) for m in MACHINES}
  if repo.get('branch'):
    target = repo['branch']
  elif b[MACHINES[0]] == b[MACHINES[1]]:
    target = b[TRUTH]
  else:
    say('branches_differ', b22=b['g22'], b23=b['g23'])
    if DRY:
      return b[TRUTH]
    a = ask('ask_branch', '123', b22=b['g22'], b23=b['g23'])
    if a not in ('1', '2'):
      say('aborted', name=repo['name'])
      raise Stop
    target = b['g22'] if a == '1' else b['g23']
  for m in MACHINES:
    if b[m] == target or DRY:
      continue
    commit_dirty(m, repo)                      # the work on the branch being left stays on it
    if not head(m, repo, f'refs/heads/{target}'):
      git(m, repo, 'fetch', '-q', '--no-tags', url(other(m), repo['path']), f'{target}:{target}')
    r = git(m, repo, 'switch', '-q', target)
    if r.returncode:
      say('switch_failed', machine=m, branch=target, err=err(r))
      raise Stop
    say('switched', machine=m, branch=target)
  return target

def log_only(m, repo, base, tip):
  lines = git(m, repo, 'log', '--format=    %h %ci %s', f'{base}..{tip}').stdout.rstrip().splitlines()
  return '\n'.join(lines[:20] + (['    ...'] if len(lines) > 20 else [])) or '    (none)'

def try_merge(repo, target):
  """On g22, merge the other machine's commits; True when git merged them with no conflict."""
  t, o = TRUTH, other(TRUTH)
  r = git(t, repo, *NOHOOK, 'merge', '-q', '--no-ff', '--no-edit', '-m',
          setTmplt(CFG['merge_commit'], {'other': o, 'branch': target}), f'refs/remotes/{o}/{target}')
  if r.returncode == 0:
    say('merged', truth=t, other=o, branch=target, sha=head(t, repo)[:8])
    return True
  return False

def resolve(repo, target):
  """Decision B (designer, 2026-11-07): show the conflict, let the designer change things, then let them
  choose which machine overwrites the other, or abort."""
  t, o = TRUTH, other(TRUTH)
  theirs = f'refs/remotes/{o}/{target}'
  for attempt in (1, 2):
    if try_merge(repo, target):
      return
    bad = out(t, repo, 'diff', '--name-only', '--diff-filter=U').split()
    git(t, repo, 'merge', '--abort')
    if attempt == 2:
      break
    base = out(t, repo, 'merge-base', target, theirs)
    only = {t: log_only(t, repo, base, target), o: log_only(t, repo, base, theirs)}
    diffs = []
    for f in bad:
      d = git(t, repo, 'diff', '--no-color', theirs, target, '--', f).stdout.rstrip().splitlines()
      d = d[next((i for i, l in enumerate(d) if l.startswith('@@')), 0):]   # the changed lines only
      diffs += [f'    {f}'] + [f'      {l}' for l in d[:40]] + (['      ...'] if len(d) > 40 else [])
    say('diverged', name=repo['name'], branch=target, c22=only['g22'], c23=only['g23'],
        diffs='\n'.join(diffs) or '    (none listed)')
    if ask('make_changes', ('',)) is None:
      say('aborted', name=repo['name'])
      raise Stop
    for m in MACHINES:                         # the designer's changes, committed and fetched like any others
      commit_dirty(m, repo)
    fetch(t, repo)
    mine, other_tip = head(t, repo, target), head(t, repo, theirs)
    if mine == other_tip or is_anc(t, repo, other_tip, mine):
      return
    if is_anc(t, repo, mine, other_tip):
      ff(t, repo, target, other_tip)
      return
  a = ask('ask_overwrite', '123')
  if a not in ('1', '2'):
    say('aborted', name=repo['name'])
    raise Stop
  winner = 'g23' if a == '1' else 'g22'
  loser = other(winner)
  saved = setTmplt(CFG['saved_branch'], {'machine': loser, 'date': datetime.date.today().isoformat()})
  git(loser, repo, 'branch', '-f', saved, target)                       # the loser's commits, kept
  git(winner, repo, 'fetch', '-q', '--no-tags', url(loser, repo['path']), f'+{saved}:refs/heads/{saved}')
  fetch(loser, repo)
  r = git(loser, repo, 'reset', '-q', '--keep', f'refs/remotes/{winner}/{target}')
  if r.returncode:
    say('ff_failed', machine=loser, branch=target, err=err(r))
    raise Stop
  say('saved', loser=loser, winner=winner, saved=saved, branch=target, sha=head(loser, repo)[:8])

def carry(repo):
  """iter/* and diverged/* branches: copied to the other machine, fast-forward only."""
  for m in MACHINES:
    o = other(m)
    fetch(m, repo)                             # refs/remotes/<o>/* up to date (skipped when it is)
    theirs = set(out(m, repo, 'for-each-ref', '--format=%(refname:lstrip=3) %(objectname)',
                     *[f'refs/remotes/{o}/{f}' for f in CFG['carried']]).splitlines())
    mine = set(out(m, repo, 'for-each-ref', '--format=%(refname:lstrip=2) %(objectname)',
                   *[f'refs/heads/{f}' for f in CFG['carried']]).splitlines())
    if theirs <= mine:                         # m has every one of them already
      continue
    refs = [f'refs/heads/{f}/*:refs/heads/{f}/*' for f in CFG['carried']]
    r = git(m, repo, 'fetch', '-q', '--no-tags', url(other(m), repo['path']), *refs)
    if r.returncode or 'rejected' in r.stderr:
      say('carried_refused', machine=m, refs=', '.join(f + '/*' for f in CFG['carried']),
          out='\n'.join('    ' + l for l in r.stderr.strip().splitlines()))

def transfer(repo, target):
  """Step 4: g22 takes g23's commits (fast-forward, or merge), then g23 takes g22's (fast-forward)."""
  t, o = TRUTH, other(TRUTH)
  if DRY:
    return dry_transfer(repo, target)
  fetch(t, repo)
  mine, theirs = head(t, repo, target), head(t, repo, f'refs/remotes/{o}/{target}')
  if theirs and mine != theirs:
    if is_anc(t, repo, mine, theirs):
      ff(t, repo, target, theirs)
    elif not is_anc(t, repo, theirs, mine):
      resolve(repo, target)
  fetch(o, repo)
  mine, theirs = head(o, repo, target), head(o, repo, f'refs/remotes/{t}/{target}')
  if mine != theirs and is_anc(o, repo, mine, theirs):
    ff(o, repo, target, theirs)
  carry(repo)
  if head(t, repo) == head(o, repo):
    say('same', head=head(t, repo)[:8])

def dry_transfer(repo, target):
  """What transfer would do; a machine with uncommitted files gets a commit first, so it is never only behind."""
  t, o = TRUTH, other(TRUTH)
  tip = {m: head(m, repo, target) for m in MACHINES}
  new = {m: bool(dirty(m, repo)) for m in MACHINES}
  if tip[t] == tip[o]:
    if new[t] or new[o]:
      say('would_fetch' if not (new[t] and new[o]) else 'would_diverge', machine=t if new[t] else o,
          other=o if new[t] else t, branch=target, truth=t)
    else:
      say('same', head=(tip[t] or '?')[:8])
  elif tip[o] and has(t, repo, tip[o]) and is_anc(t, repo, tip[o], tip[t]) and not new[o]:
    say('would_fetch', machine=t, other=o, branch=target)
  elif tip[t] and has(o, repo, tip[t]) and is_anc(o, repo, tip[t], tip[o]) and not new[t]:
    say('would_fetch', machine=o, other=t, branch=target)
  else:
    say('would_diverge', branch=target, truth=t)

def sync_repo(repo):
  check_repo(repo)
  if repo.get('iterations'):
    close_iterations(repo)
    edits_on_main(repo)
  target = choose_branch(repo)
  if not DRY:
    for m in (TRUTH, other(TRUTH)):
      catch_up(m, repo, target)
  precheck(repo)
  for m in MACHINES:
    commit_dirty(m, repo)
  transfer(repo, target)
  return target

def sync_all():
  stopped = set()
  for repo in CFG['repos']:
    say('repo', name=repo['name'])
    sub = os.path.join(repo['path'], repo['submodule']) if repo.get('submodule') else None
    if sub in stopped:                         # its submodule isn't synchronized: leave its record alone
      stopped.add(repo['path'])
      continue
    try:
      sync_repo(repo)
    except Stop:
      stopped.add(repo['path'])
  return stopped

# --- the result --------------------------------------------------------------------------------------

def state(repo, notes):
  """{machine: (branch, head, clean, submodule ok)} and whether the two are identical; submodule
  problems are added to notes."""
  st = {}
  for m in MACHINES:
    sub_ok = True
    if repo.get('submodule'):
      link = out(m, repo, 'ls-tree', 'HEAD', repo['submodule']).split()
      sub = {'path': os.path.join(repo['path'], repo['submodule'])}
      subhead = head(m, sub)
      sub_ok = bool(link) and link[2] == subhead
      if not sub_ok:
        notes.append(setTmplt(CFG['msg']['submodule'], {'machine': m, 'sub': repo['submodule'],
                     'subhead': (subhead or '?')[:8], 'name': repo['name'], 'link': link[2][:8] if link else '?'}))
    DRY_ITER.clear()                           # the table shows the files as they are now
    st[m] = (branch(m, repo), head(m, repo), not dirty(m, repo), sub_ok)
  a, b = st[MACHINES[0]], st[MACHINES[1]]
  return st, a[0] == b[0] and a[1] == b[1] and a[2] and b[2] and a[3] and b[3]

def table(results):
  say('table_head')
  for repo, st, same in results:
    for m in MACHINES:
      br, h, clean, sub_ok = st[m]
      say('table_row', name=repo['name'].ljust(14), machine=m.ljust(7), branch=br.ljust(27),
          head=(h or '?')[:8], clean=('yes' if clean else 'NO ').ljust(5),
          state='MATCH' if same else 'DIFFERENT' + ('' if sub_ok else ' (submodule)'))

def github(results):
  """Decision C: everything identical, so g22 pushes each repository's branch to GitHub; g23 refreshes its
  record of GitHub (origin/*)."""
  for repo, st, _ in results:
    br = st[TRUTH][0]
    if repo.get('github') is False:   # no GitHub repository yet (devsync.yaml)
      say('github', name=repo['name'], branch=br, result='not pushed (github: false)')
      continue
    if head(TRUTH, repo, f'refs/remotes/origin/{br}') == st[TRUTH][1]:
      say('github', name=repo['name'], branch=br, result='already up to date')   # GitHub had it at the last push
      if head(other(TRUTH), repo, f'refs/remotes/origin/{br}') != st[TRUTH][1]:
        git(other(TRUTH), repo, 'fetch', '-q', '--no-tags', 'origin')
      continue
    r = git(TRUTH, repo, 'push', '--porcelain', 'origin', br)
    if r.returncode:
      say('github_failed', name=repo['name'], branch=br, err=err(r))
      continue
    say('github', name=repo['name'], branch=br, result='already up to date' if '[up to date]' in r.stdout else 'pushed from g22')
    git(other(TRUTH), repo, 'fetch', '-q', '--no-tags', 'origin')

def verify(results):
  """cnvrtViewDrw's check that out/ and std28_lib agree. Its result depends only on the commits of
  cnvrtViewDrw and std28_lib (both identical and clean by now), so it is run again only when they moved
  since its last success; that pair is kept in verilogParse's git folder (not in the repository)."""
  heads = ' '.join(st[ME][1] for repo, st, _ in results if repo['name'] in CFG['verify_heads'])
  vp = next(r for r in CFG['repos'] if r.get('submodule'))
  memo = os.path.join(out(ME, vp, 'rev-parse', '--absolute-git-dir'), 'devsync-verified')
  try:
    if open(memo).read().strip() == heads:
      say('verified', heads=heads)
      return True
  except OSError:
    pass
  say('verify')
  r = run(ME, [CFG['python'], CFG['verify'], 'verify'], cwd=os.path.dirname(os.path.dirname(CFG['verify'])))
  text = (r.stdout + r.stderr).rstrip()
  print('\n'.join('  ' + l for l in text.splitlines()))
  ok = r.returncode == 0 and 'not checked' not in text
  if ok:
    with open(memo, 'w') as fp:
      fp.write(heads + '\n')
  return ok

def iterations():
  std = next((r for r in CFG['repos'] if r.get('iterations')), None)
  if not std:
    return
  rows = out(ME, std, 'for-each-ref', '--format=%(refname:short) %(committerdate:short)', 'refs/heads/iter').splitlines()
  if rows:
    say('iterations')
    for row in rows:
      b, d = row.split()
      say('iteration', branch=b, date=d)

def xschem_updates():
  """New xschem commits on GitHub, on each machine (designer, 2026-11-15): one line each, never an error.
  A dry run only compares with the last fetch."""
  cmd = CFG.get('xschem_check')
  if not cmd or TEST:
    return
  say('xschem_head')
  for m in MACHINES:
    r = run(m, [cmd] + (['--no-fetch'] if DRY else []))
    line = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ''
    if r.returncode in (0, 10, 1) and line:
      say('xschem_update', machine=m, line=line)
    else:
      say('xschem_missing', machine=m, err=err(r) or f'exit {r.returncode}')

# --- the state number (DEV_PROCESS.md 2.5; designer, 2026-11-07) -------------------------------------

def repo_id(m, repo):
  """64-bit identifier (16 hex digits) of a repository's state on m: SHA-256 over its name, checked-out
  branch, HEAD, every uncommitted entry with its content's hash (local_only and ignored files left out),
  and its iter/* and diverged/* branches."""
  lines = [repo['name'], branch(m, repo), head(m, repo) or '-']
  r = git(m, repo, 'status', '--porcelain', '-z', '--untracked-files=all', '--', '.', *keep_out())
  fields, entries, i = r.stdout.split('\0'), [], 0
  while i < len(fields):
    e = fields[i]
    i += 1
    if not e:
      continue
    if e[0] in 'RC':                           # a staged rename or copy: the original path follows
      i += 1
    entries.append((e[3:], e[:2]))
  files = [p for p, xy in entries if 'D' not in xy and p != repo.get('submodule')]
  hashes = {}
  if files:
    h = git(m, repo, 'hash-object', '--', *files)
    if h.returncode == 0:
      hashes = dict(zip(files, h.stdout.split()))
    else:                                      # one unreadable path: hash the others one by one
      for f in files:
        h = git(m, repo, 'hash-object', '--', f)
        hashes[f] = h.stdout.strip() if h.returncode == 0 else 'unreadable'
  for p, xy in sorted(entries):
    lines.append(f'{xy} {p} ' + hashes.get(p, 'deleted' if 'D' in xy else 'submodule'))
  lines += out(m, repo, 'for-each-ref', '--format=%(refname) %(objectname)',
               *[f'refs/heads/{f}' for f in CFG['carried']]).splitlines()
  return hashlib.sha256('\n'.join(lines).encode()).hexdigest()[:16]

def state_id(m):
  """{repository name: identifier} on m, and their XOR (the machine's state number)."""
  ids = {repo['name']: repo_id(m, repo) for repo in CFG['repos']}
  total = 0
  for v in ids.values():
    total ^= int(v, 16)
  return ids, f'{total:016x}'

def show_id():
  ids, total = state_id(ME)
  for name, v in ids.items():
    say('id_row', name=name.ljust(14), id=v)
  say('id', machine=ME, id=total)

def check():
  """Both machines' state numbers; True when they are the same."""
  reachable()
  both = {m: state_id(m) for m in MACHINES}
  for name in both[MACHINES[0]][0]:
    a, b = both[MACHINES[0]][0][name], both[MACHINES[1]][0][name]
    say('check_row', name=name.ljust(14), a=a, b=b, state='same' if a == b else 'DIFFERENT')
  same = both[MACHINES[0]][1] == both[MACHINES[1]][1]
  same = postcheck(look=True) and same         # files outside git that the repositories need (SimLib's models)
  say('check_total', a=both[MACHINES[0]][1], b=both[MACHINES[1]][1], state='SAME' if same else 'DIFFERENT')
  return same

def main():
  global DRY
  ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  ap.add_argument('--dry-run', action='store_true', help='say what would be done; change nothing')
  ap.add_argument('--id', action='store_true', help="this machine's state number; changes nothing")
  ap.add_argument('--check', action='store_true', help="both machines' state numbers; changes nothing")
  a = ap.parse_args()
  DRY = a.dry_run
  t0 = time.time()
  if ME not in MACHINES:
    say('not_machine', here=ME, machines=', '.join(MACHINES))
    sys.exit(1)
  if a.id:
    show_id()
    sys.exit(0)
  if a.check:
    say('check_head', a=MACHINES[0].ljust(16), b=MACHINES[1].ljust(16))
    ok = check()
    say('took', s=round(time.time() - t0, 1))
    sys.exit(0 if ok else 1)
  say('start', here=ME, other=other(ME), dry=CFG['msg']['dry'] if DRY else '')
  reachable()
  global ASK_EDITS
  stopped = sync_all()
  if KEPT and not stopped and not DRY:         # kept edits: checked on g22, then the results synchronized too
    register()
    ASK_EDITS = False
    say('second_pass')
    stopped = sync_all()
  results, notes = [], []
  for repo in CFG['repos']:
    try:
      check_repo(repo)
    except Stop:
      continue
    st, same = state(repo, notes)
    results.append((repo, st, same))
  table(results)
  for n in notes:
    print(n)
  ok = not stopped and len(results) == len(CFG['repos']) and all(s for _, _, s in results)
  if ok and not DRY and not TEST:
    github(results)
    ok = verify(results)
  ok = postcheck() and ok                      # after the sync: both machines have the committed expectations
  iterations()
  xschem_updates()
  if not DRY:
    numbers = {m: state_id(m)[1] for m in MACHINES}
    say('numbers', a=numbers[MACHINES[0]], b=numbers[MACHINES[1]])
  say('match' if ok else 'differ', n=len(results))
  say('took', s=round(time.time() - t0))
  sys.exit(0 if ok else 1)

if __name__ == '__main__':
  main()
