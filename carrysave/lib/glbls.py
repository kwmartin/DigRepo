import os,sys
import importlib
from pathlib import Path
import re
import importlib
import yaml
import ruyaml
from ruyaml import YAML
from ruyaml.representer import RoundTripRepresenter
from enum import Enum

# The C parser (libyaml) when PyYAML has it: the same results on every
# project YAML file, about 6x faster (2026-10-27).
class PrettySafeLoader(getattr(yaml, 'CSafeLoader', yaml.SafeLoader)):
    def construct_python_tuple(self, node):
        return tuple(self.construct_sequence(node))

PrettySafeLoader.add_constructor(
    u'tag:yaml.org,2002:python/tuple',
    PrettySafeLoader.construct_python_tuple)

# SafeLoader's default bool resolver follows YAML 1.1 (on/off/yes/no/y/n all
# count as booleans), which silently turns real pin/net names like "ON"/"OFF"
# (e.g. DIFF_BFRE, KM_OSC_STG*) into Python True/False on read. Narrow it to
# YAML 1.2-style true/false only, matching what every writer in this codebase
# already assumes.
PrettySafeLoader.yaml_implicit_resolvers = {
    k: [(tag, regexp) for tag, regexp in v if tag != 'tag:yaml.org,2002:bool']
    for k, v in PrettySafeLoader.yaml_implicit_resolvers.items()
}
PrettySafeLoader.add_implicit_resolver(
    'tag:yaml.org,2002:bool',
    re.compile(r'^(?:true|True|TRUE|false|False|FALSE)$'),
    list('tTfF'))

class NoAliasDumper(yaml.SafeDumper):
    def ignore_aliases(self, data):
        return True

class NonAliasingRTRepresenter(RoundTripRepresenter):
    def ignore_aliases(self, data):
        return True

INSTALL_DIR   = Path(__file__).resolve().parent.parent   # .../SimLib/
PROJECT_ROOT  = INSTALL_DIR
XSCHEM_BASE   = Path('~/.xschem').expanduser()           # /home/martin/.xschem/

lck1 = 0
lck2 = 0

mstrPwFile = '/home/Dropbox/programming/Python/TLS/remoteHealth/lib/masterPw.yaml'

def wrt(var, val):
    global lck1, lck2
    while lck1 or ky:
        continue
    lck1 = 1
    ky = 1
    while lck2:
        continue
    lck2 = 1
    # breakpoint()
    globals()[var] = val
    lck2 = 0
    lck1 = 0

def rd(var):
    # breakpoint()
    global lck1, lck2
    while lck1:
        continue
    lck1 = 1
    while lck2:
        continue
    lck2 = 1
    val = globals()[var]
    lck2 = 0
    lck1 = 0
    return val

def imprt_fl(flnm,  nm):
  modname = Path(flnm).stem
  import importlib.util, sys
  spec = importlib.util.spec_from_file_location(modname, flnm)
  module = importlib.util.module_from_spec(spec)
  sys.modules[nm] = module
  spec.loader.exec_module(module)
  return module

import fcntl

def wrt_wth_lck(flnm, data):
  # Open the file in write mode
  with open(flnm, "a") as fp:
    # Acquire exclusive lock on the file
    fcntl.flock(fp.fileno(), fcntl.LOCK_EX)

    # Perform operations on the file
    fp.seek(0)
    fp.truncate()
    fp.write(data)

    # Release the lock
    fcntl.flock(fp.fileno(), fcntl.LOCK_UN)
  aa=0

def rd_yml(flnm):
  with open(flnm, 'r') as fp:
    dct = yaml.load(fp, Loader=PrettySafeLoader)
  return dct

def wrt_yml(flnm, data):
    yaml = YAML()
    yaml.default_flow_style = False
    # Tune these to match the exact layout nyml accepts
    yaml.indent(mapping=4, sequence=4, offset=2)
    yaml.Representer = NonAliasingRTRepresenter
    yaml.explicit_start = False

    with open(flnm, "w") as fp:
        yaml.dump(data, fp)


def flow_list(lst):
    """Return a ruyaml sequence that serializes as an inline flow list: [a, b, ...]"""
    from ruyaml.comments import CommentedSeq
    s = CommentedSeq(lst)
    s.fa.set_flow_style()
    return s


def wrt_file(flnm, data):
  wrt_wth_lck(flnm, data)
  aa=0

def rd_file(flnm):
  with open(flnm, 'r') as fp:
    #print(f"Just opened {flnm} at position {fp.tell()}")
    fp.seek(0)
    data = fp.read().rstrip()
  return(data)

def sv2glbls(var_name):
  """Persist the current in-memory value of var_name into lib/glbls.py.
  Usage: sv2glbls('var_name') or sv2glbls('glbls.var_name')"""
  import ast as _ast
  if '.' in var_name:
    var_name = var_name.split('.')[-1]
  val = globals()[var_name]

  # Runtime-only state is kept in an untracked file so gupf stays clean.
  if var_name in {'supply_meas_results', 'supply_meas_window'}:
    runtime_path = Path(__file__).resolve().parent / 'runtime_state.py'
    data = rd_file(runtime_path) if runtime_path.exists() else ''
    lines = data.split('\n') if data else []
    tree = _ast.parse(data or 'pass')
    start_line = end_line = None
    for node in tree.body:
      if isinstance(node, _ast.Assign):
        for target in node.targets:
          if isinstance(target, _ast.Name) and target.id == var_name:
            start_line = node.lineno - 1
            end_line = node.end_lineno - 1
            break
      elif isinstance(node, _ast.AnnAssign):
        if isinstance(node.target, _ast.Name) and node.target.id == var_name:
          start_line = node.lineno - 1
          end_line = node.end_lineno - 1
      if start_line is not None:
        break
    new_assignment = f'{var_name} = {repr(val)}'
    if start_line is not None:
      lines[start_line:end_line + 1] = [new_assignment]
    else:
      lines.append(new_assignment)
    wrt_file(runtime_path, '\n'.join(lines))
    return

  glbls_path = str(Path(__file__).resolve())
  data = rd_file(glbls_path)
  lines = data.split('\n')
  tree = _ast.parse(data)
  start_line = end_line = None
  for node in tree.body:
    if isinstance(node, _ast.Assign):
      for target in node.targets:
        if isinstance(target, _ast.Name) and target.id == var_name:
          start_line = node.lineno - 1
          end_line = node.end_lineno - 1
          break
    elif isinstance(node, _ast.AnnAssign):
      if isinstance(node.target, _ast.Name) and node.target.id == var_name:
        start_line = node.lineno - 1
        end_line = node.end_lineno - 1
    if start_line is not None:
      break
  new_assignment = f'{var_name} = {repr(val)}'
  if start_line is not None:
    lines[start_line:end_line + 1] = [new_assignment]
  else:
    for i, line in enumerate(lines):
      if line.strip().startswith('__all__'):
        lines.insert(i, new_assignment)
        break
    else:
      lines.append(new_assignment)
  wrt_file(glbls_path, '\n'.join(lines))

def rfsh_glbls():
  """Reload lib/glbls.py so all in-memory variable values match the file.

  node_states_persist / supply_meas_results / supply_meas_window live in their
  own dedicated files and are pulled in via `from lib.X import Y` -- reloading
  only this module does not re-execute those submodules, so `from` rebinds to
  whatever object sys.modules already holds for them (their process-start
  snapshot, not the latest on-disk content written by sv2glbls/_sv2node_states_persist).
  Reload them first so this module's `from` picks up the fresh values.
  """
  import importlib, sys
  for _sub in ('lib.node_states_persist', 'lib.runtime_state'):
    if _sub in sys.modules:
      importlib.reload(sys.modules[_sub])
  importlib.reload(sys.modules[__name__])

__all__=['imprt_fl', 'rd_yml', 'wrt_yml', 'wrt_wth_lck', 'wrt_file', 'rd_file']
