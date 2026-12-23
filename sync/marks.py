"""The part of a sync that follows the marks of sync/updates.yml (written by sync/deps_ui.py).

Used by sync/sync.py for a source whose manifest entry says `marks: true`. The rules of the marks are in
sync/dep_graph.py (Choice, compare), so the window's dry run and a sync always agree. Difference: a sync reads the
source's last commit, the window the files as they are now. Explained in docs/deps_ui.md."""
import tempfile
from pathlib import Path

import yaml

import dep_graph
from dep_graph import EXCLUDE, INCLUDE, PARTIAL


def read_marks(name, sync_dir):
  """{cell: mark} of one source from updates.yml in the folder sync_dir; no file: no marks."""
  updates = sync_dir / 'updates.yml'
  data = (yaml.safe_load(updates.read_text()) or {}) if updates.is_file() else {}
  return {key: mark for mark, keys in (data.get(name) or {}).items() for key in keys or []}


def settings(name, sync_dir):
  """The source's entry in sync_dir/deps_ui.yaml: its folders, test benches and Verilog model files."""
  repos = yaml.safe_load((sync_dir / 'deps_ui.yaml').read_text())['repos']
  return next(r for r in repos if r['name'] == name and 'folders' in r)


def choice_at_head(name, repo, digrepo, dest, sharedir, stage, sync_dir, cfg=None, given=None):
  """The marks applied to the graph of the source's last commit. stage: sync.py's stage(); sync_dir: the folder
  with updates.yml and deps_ui.yaml. cfg, given: the settings and marks when they don't come from these files."""
  cfg = cfg or settings(name, sync_dir)
  repo = Path(repo).resolve()
  tracked = set(dep_graph.git_blobs(repo, 'ls-tree', '-r', 'HEAD'))
  wanted = [f for f in cfg['folders'] if any(t.startswith(f + '/') for t in tracked)]
  wanted += [f for f in cfg['verilog_models'] if f in tracked]
  with tempfile.TemporaryDirectory(prefix='sync_marks_') as top:
    copy = Path(top) / repo.name                            # same name: schematics write ../std28_lib/...
    stage(repo, wanted, copy)
    graph = dep_graph.Graph(copy, cfg, sharedir, '/nonexistent')
    graph.scan()
  graph.repo = repo
  graph.add_files(dep_graph.copy_blobs(digrepo, dest))
  return dep_graph.Choice(graph, read_marks(name, sync_dir) if given is None else given)


def plan(choice, digrepo, dest, barred=()):
  """What the sync does: dep_graph.compare() plus
  cells    the included cells, {folder: [names]}, for the lock file
  new      included cells of which DigRepo has no file yet; gone: cells whose files are removed
  problems reasons to refuse, as (key of the text in sync.yaml, values)
  done     cells and folders whose Exclude has no more to do after the update (done())"""
  graph = choice.graph
  out = dep_graph.compare(choice, digrepo, dest, barred)
  have = dep_graph.copy_blobs(digrepo, dest)
  cells = {}
  for key in choice.of(INCLUDE):
    cells.setdefault(str(Path(key).parent), []).append(Path(key).name)
  added, removed = set(out['add']), set(out['remove'])
  out['cells'] = cells
  out['new'] = [k for k in choice.of(INCLUDE)
                if added & set(graph.cells[k].files) and not any(f in have for f in graph.cells[k].files)]
  out['gone'] = [k for k in choice.of(EXCLUDE) if removed & set(graph.cells[k].files)]
  problems = [('marks_barred', {'file': f}) for f in out['barred']]
  source = set(dep_graph.git_blobs(graph.repo, 'ls-tree', '-r', 'HEAD'))
  for key in choice.of(INCLUDE):
    problems += [('marks_not_committed', {'file': f}) for f in graph.cells[key].files if f not in source]
  for key, mark in choice.marks.items():
    if key not in graph.cells:
      if key not in (graph.cfg['name'], graph.cfg['bench_folder']):
        problems.append(('marks_unknown', {'cell': key, 'mark': mark}))
    elif mark == INCLUDE:
      faults, blocked = choice.problems(key)
      problems += [('marks_fault', {'cell': key, 'file': f.ref, 'where': f.where}) for _, f in faults]
      problems += [('marks_blocked', {'cell': key, 'other': k}) for k in blocked]
  out['problems'] = problems
  out['done'] = done(choice)
  return out


def done(choice):
  """The Exclude marks that are not needed once their files are gone from DigRepo: a file without a mark is never copied.
  An Exclude stays if another mark would bring the cell back: a test bench whose folder or repo is marked, a cell
  beneath an included or partial one."""
  graph = choice.graph
  others = {k: m for k, m in choice.marks.items() if m != EXCLUDE}
  after = dep_graph.Choice(graph, others)
  above = others.get(graph.cfg['bench_folder']) or others.get(graph.cfg['name'])
  return [k for k, m in choice.marks.items() if m == EXCLUDE and after.status(k)[0] is None
          and not (k in graph.benches and above in (INCLUDE, PARTIAL))]


def finish(plans, sync_dir):
  """After an update: take the Exclude marks that are done out of updates.yml. plans: {source: plan()'s result}."""
  updates = sync_dir / 'updates.yml'
  if not any(p['done'] for p in plans.values()):
    return
  text = updates.read_text()
  data = yaml.safe_load(text)
  for name, todo in plans.items():
    if todo['done']:
      data[name]['exclude'] = [k for k in data[name]['exclude'] if k not in todo['done']]
  head = ''.join(line for line in text.splitlines(True) if line.startswith('#'))
  updates.write_text(head + yaml.safe_dump(data, sort_keys=False, width=110))
