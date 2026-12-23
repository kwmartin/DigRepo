#!/usr/bin/env python3
"""Switch label symbols in the source repos' schematics (one-off, 2026-12-18; settings in swap_label_syms.yaml).

usage: swap_label_syms.py count
       swap_label_syms.py run --out DIR [--dry-run] [--repo NAME] [--limit N]

count    how many tracked .sch files and placements each old symbol has, per repo; nothing is written.
run      for each tracked, unchanged .sch that places an old symbol: netlist it (SPICE and Verilog), change only
         its "C {OLD}" lines to "C {NEW}", netlist it again, and write the original back if a netlist differs.
         --dry-run writes the changed copies under DIR/new/ instead of in place (the repos are not touched).
         DIR gets the netlists (net/), any diffs, and log.txt.
"""
import argparse
import difflib
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from string import Template

import yaml

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
HERE = Path(__file__).resolve().parent
CFG = yaml.safe_load((HERE / 'swap_label_syms.yaml').read_text())
TXT = CFG['texts']
SWAP = CFG['swap']
OLD_RE = re.compile(r'^C \{(' + '|'.join(re.escape(old) for old in SWAP) + r')\}', re.M)


def tracked_sch(root):
  """Tracked .sch files of a repo (relative paths) and the set of those with uncommitted changes."""
  listed = subprocess.run(['git', 'ls-files', '-z', '*.sch'], cwd=root, capture_output=True, text=True, check=True)
  files = [p for p in listed.stdout.split('\0') if p]
  status = subprocess.run(['git', 'status', '--porcelain', '-z', '--', '*.sch'], cwd=root,
                          capture_output=True, text=True, check=True)
  dirty = {entry[3:] for entry in status.stdout.split('\0') if entry}
  return files, dirty


def scan(root):
  """Per file that places an old symbol: {path: {old: placements}}, and the dirty set."""
  files, dirty = tracked_sch(root)
  found = {}
  for rel in files:
    text = (Path(root) / rel).read_text(errors='replace')
    hits = OLD_RE.findall(text)
    if hits:
      per_old = {old: hits.count(old) for old in SWAP if old in hits}
      found[rel] = per_old
  return found, dirty


def count(_args):
  """Print the counts per repo and old symbol."""
  total_files = total_pl = 0
  for repo, root in CFG['repos'].items():
    found, dirty = scan(root)
    n_dirty = sum(1 for rel in found if rel in dirty)
    print(setTmplt(TXT['count_head'], dict(repo=repo, root=root, files=len(found), dirty=n_dirty)))
    for old, new in SWAP.items():
      files = [rel for rel in found if old in found[rel]]
      placements = sum(found[rel][old] for rel in files)
      print(setTmplt(TXT['count_line'], dict(old=old, new=new, files=len(files), placements=placements)))
    for rel in sorted(rel for rel in found if rel in dirty):
      print(setTmplt(TXT['dirty_line'], dict(path=rel)))
    total_files += len(found)
    total_pl += sum(sum(v.values()) for v in found.values())
  print(setTmplt(TXT['count_total'], dict(files=total_files, placements=total_pl)))


def netlist(sch, out_dir, kind):
  """Netlist sch with xschem into out_dir ('v' Verilog, 'spice' SPICE); its lines without comments, sorted."""
  out_dir.mkdir(parents=True, exist_ok=True)
  name = f'{sch.stem}.{kind}'
  flag = '-w' if kind == 'v' else '-s'
  cmd = ['xschem', '-q', '-x', '-n', flag, '-o', str(out_dir), '-N', name, str(sch)]
  done = subprocess.run(cmd, cwd=CFG['xschem_cwd'], capture_output=True, text=True, timeout=CFG['xschem_timeout'])
  produced = out_dir / name
  if not produced.exists() or produced.stat().st_size == 0:     # xschem exits 10 even on success: check the file
    raise RuntimeError(f'no {kind} netlist (exit {done.returncode}) {(done.stderr or done.stdout).strip()[:150]}')
  lines = produced.read_text(errors='replace').splitlines()
  kept = [ln.rstrip() for ln in lines if ln.strip() and not ln.startswith(tuple(CFG['comment_prefixes']))]
  return sorted(kept)


def write_atomic(path, text):
  """Write text to path through a temporary file, so a parallel xschem never reads half a file."""
  tmp = path.with_name(path.name + '.swap_tmp')
  tmp.write_text(text)
  os.replace(tmp, path)


def swap_text(text):
  """The schematic text with each "C {OLD}" replaced by "C {NEW}"."""
  return OLD_RE.sub(lambda m: 'C {' + SWAP[m.group(1)] + '}', text)


def one_file(repo, root, rel, out, dry):
  """Switch one schematic; returns (status, log line)."""
  src = Path(root) / rel
  net_dir = out / 'net' / repo / rel
  original = src.read_text()
  n = len(OLD_RE.findall(original))
  try:
    before = {kind: netlist(src, net_dir / 'before', kind) for kind in ('spice', 'v')}
  except (RuntimeError, subprocess.TimeoutExpired) as err:
    return 'nonet', setTmplt(TXT['file_same_before'], dict(repo=repo, path=rel, error=err))
  changed = swap_text(original)
  target = out / 'new' / repo / rel if dry else src
  target.parent.mkdir(parents=True, exist_ok=True)
  sibling_sym = src.with_suffix('.sym')            # xschem takes port order and parameters from it
  if dry and sibling_sym.exists():
    target.with_suffix('.sym').write_bytes(sibling_sym.read_bytes())
  write_atomic(target, changed)
  for kind in ('spice', 'v'):
    try:
      after = netlist(target, net_dir / 'after', kind)
    except (RuntimeError, subprocess.TimeoutExpired) as err:
      after = [f'<<{err}>>']
    if after != before[kind]:
      if not dry:
        write_atomic(src, original)
      diff_file = net_dir / f'{kind}.diff'
      diff_file.write_text('\n'.join(difflib.unified_diff(before[kind], after, 'before', 'after', lineterm='')))
      return 'reverted', setTmplt(TXT['file_differs'], dict(repo=repo, path=rel, kind=kind, diff=diff_file))
  return 'ok', setTmplt(TXT['file_ok'], dict(repo=repo, path=rel, n=n))


def check_new_symbols():
  """Stop if a new symbol is missing; warn if it is not committed."""
  root = Path(CFG['new_symbol_root'])
  for new in sorted(set(SWAP.values())):
    path = root / new
    if not path.exists():
      sys.exit(setTmplt(TXT['missing_new'], dict(path=path)))
    tracked = subprocess.run(['git', 'ls-files', '--error-unmatch', new], cwd=root, capture_output=True)
    if tracked.returncode != 0:
      print(setTmplt(TXT['untracked_new'], dict(path=path)), flush=True)


def run(args):
  """Switch every eligible schematic, in parallel, and log each result."""
  check_new_symbols()
  out = Path(args.out).resolve()
  out.mkdir(parents=True, exist_ok=True)
  jobs, skipped = [], 0
  for repo, root in CFG['repos'].items():
    if args.repo and repo != args.repo:
      continue
    found, dirty = scan(root)
    for rel in sorted(found):
      if rel in dirty:
        skipped += 1
        continue
      jobs.append((repo, root, rel))
  if args.limit:
    jobs = jobs[:args.limit]
  tally = {'ok': 0, 'reverted': 0, 'nonet': 0}
  log_path = out / 'log.txt'
  with open(log_path, 'w') as log, ThreadPoolExecutor(CFG['jobs']) as pool:
    results = pool.map(lambda job: one_file(*job, out, args.dry_run), jobs)
    for status, line in results:
      tally[status] += 1
      log.write(line + '\n')
      log.flush()
      if status != 'ok':
        print(line, flush=True)
  mode = 'dry run' if args.dry_run else 'run'
  print(setTmplt(TXT['summary'], dict(mode=mode, ok=tally['ok'], reverted=tally['reverted'],
                                      nonet=tally['nonet'], skipped=skipped, log=log_path)))


def main():
  parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  sub = parser.add_subparsers(dest='cmd', required=True)
  sub.add_parser('count')
  p_run = sub.add_parser('run')
  p_run.add_argument('--out', required=True)
  p_run.add_argument('--dry-run', action='store_true')
  p_run.add_argument('--repo', choices=list(CFG['repos']))
  p_run.add_argument('--limit', type=int)
  args = parser.parse_args()
  {'count': count, 'run': run}[args.cmd](args)


if __name__ == '__main__':
  main()
