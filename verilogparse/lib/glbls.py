import os,sys
import re
import importlib
from pathlib import Path
import yaml
import ruyaml
from ruyaml import YAML
from ruyaml.representer import RoundTripRepresenter
from enum import Enum

class PrettySafeLoader(getattr(yaml, 'CSafeLoader', yaml.SafeLoader)):   # C reader (libyaml), 2026-11-19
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

class NoAliasDumper(getattr(yaml, 'CSafeDumper', yaml.SafeDumper)):   # C writer, same output, 2026-11-19
    def ignore_aliases(self, data):
        return True

class SingleQuotedDumper(getattr(yaml, 'CSafeDumper', yaml.SafeDumper)):   # C writer, same output, 2026-11-19
    def ignore_aliases(self, data):
        return True

def single_quoted_str_representer(dumper, data):
    # Always use single-quoted style
    return dumper.represent_scalar('tag:yaml.org,2002:str', data, style="'")

SingleQuotedDumper.add_representer(str, single_quoted_str_representer)

class NonAliasingRTRepresenter(RoundTripRepresenter):
    def ignore_aliases(self, data):
        return True

lck1 = 0
lck2 = 0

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

import contextlib
import errno
import tempfile

@contextlib.contextmanager
def atomic_open(flnm, mode='w'):
  """Open flnm for writing so that a reader sees the old file or the new one,
  never a half-written one: write a hidden temporary file beside it, then
  rename it into place (os.replace). A batch run rewriting pinOrder.yml while
  regen_power_testbench.py read it gave a YAML ScannerError (2026-10-28).
  Follows symlinks, keeps the file's mode, and refuses a read-only file as
  open() did (ver_lib/*.v copies are 0444)."""
  path = os.path.realpath(flnm)
  try:
    st_mode = os.stat(path).st_mode & 0o7777
    if not os.access(path, os.W_OK):
      raise PermissionError(errno.EACCES, os.strerror(errno.EACCES), flnm)
  except FileNotFoundError:
    umask = os.umask(0)
    os.umask(umask)
    st_mode = 0o666 & ~umask
  fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path),
                             prefix='.' + os.path.basename(path) + '.', suffix='.tmp')
  try:
    with os.fdopen(fd, mode) as fp:
      yield fp
      fp.flush()
      os.fsync(fp.fileno())
    os.chmod(tmp, st_mode)
    os.replace(tmp, path)
  except BaseException:
    with contextlib.suppress(FileNotFoundError):
      os.unlink(tmp)
    raise

def wrt_wth_lck(flnm, data):
  # Replaced in one step, so no lock is needed for readers.
  with atomic_open(flnm) as fp:
    fp.write(data)

INSTALL_DIR = Path(__file__).resolve().parent.parent   # .../verilogParse/
PROJECT_ROOT = INSTALL_DIR
XSCHEM_BASE = INSTALL_DIR.parent                       # ~/.xschem/

lib_dir     = str(INSTALL_DIR / 'lib') + '/'
modules_dir = str(INSTALL_DIR / 'modules') + '/'

# Working folders, written by the programs (designer, 2026-12-23): the designer's own where both exist;
# elsewhere (a DigRepo clone on another computer) work/ beside this copy, which git ignores there.
# VERILOGPARSE_WORK=<folder> names another one, to try a clone here without touching the designer's.
_work_xschem = Path('/home/martin/.xschem')
_work_swift = Path('/home/Dropbox/programming/Swift/TwosCmplt/Resources')
_work_env = os.environ.get('VERILOGPARSE_WORK')
own_work = bool(_work_env) or not ((_work_xschem / 'ast_modules').is_dir() and _work_swift.is_dir())
if own_work:
    _work_xschem = _work_swift = Path(_work_env).resolve() if _work_env else INSTALL_DIR.parent / 'work'
_run_base = _work_xschem if own_work else XSCHEM_BASE

proj_dir    = str(XSCHEM_BASE / 'proj_lib') + '/'
sim_dir     = str(_run_base / 'simulations') + '/'
spcs_dir    = str(_run_base / 'modules') + '/'
data_dir    = str(_run_base / 'data') + '/'

out_file        = ''
base_name       = ''
input_spcs      = {}
input_spcs_file = ''
yml_spcs_file   = ''

netDrctry = '/home/martin/.xschem/verilogParse/netLists/'
LineLength = 48
ast_modules = str(_work_xschem / 'ast_modules') + '/'
astStore = str(_work_xschem / 'ast_store') + '/'
mod_modules = str(_work_xschem / 'mod_modules') + '/'
mod_test_drctry = str(_work_xschem / 'mod_test_modules') + '/'

# std28_lib base: the submodule checkout inside the working repo, or — in a DigRepo copy,
# where git archive ships neither the submodule nor the top-level TECH_DIG.inc symlink —
# the std28_lib folder beside the verilogparse copy (designer, 2026-12-09). The first that
# holds diglib28's pinOrder.yml wins; the working-repo path stays the default.
_std28_cands = (INSTALL_DIR / 'lib/std28_lib', INSTALL_DIR.parent / 'std28_lib')
std28_lib = next((str(p) + '/' for p in _std28_cands
                  if (p / 'diglib28/pin/pinOrder.yml').is_file()),
                 str(INSTALL_DIR / 'lib/std28_lib') + '/')

libs = [ \
              std28_lib + 'diglib28/', \
              '/home/martin/.xschem/dig_lib/', \
              std28_lib + 'cstmdig28/', \
              std28_lib + 'km_lib/', \
              '/home/martin/.xschem/proj_lib/', \
              '/home/martin/.xschem/yalsim_lib/' \
              ]
#              '/home/martin/.xschem/std_dig_lib/', \

vrlg_drctrys = [ \
              '/home/martin/.xschem/dig_lib/', \
              std28_lib, \
              str(INSTALL_DIR / 'ver_lib') + '/', \
              ]

vrlg_drcts = [ \
              '/home/martin/.xschem/dig_lib/', \
              std28_lib, \
              '/home/martin/IC_Design/Verilog/', \
              ]

pinOrdrFls = [ \
              '/home/martin/.xschem/dig_lib/pin/pinOrder.yml', \
              std28_lib + 'diglib28/pin/pinOrder.yml', \
              std28_lib + 'cstmdig28/pin/pinOrder.yml', \
              '/home/martin/.xschem/proj_lib/pin/pinOrder.yml', \
              '/home/martin/.xschem/yalsim_lib/pin/pinOrder.yml' \
              ]
#              '/home/martin/.xschem/std28_lib/diglib28/pin/pinOrder.yml', \
#              '/home/martin/.xschem/std_dig_lib/pin/pinOrder.yml', \ # This file is missing VSS everywhere
libDrctry = str(_work_xschem / 'unl_modules') + '/'
ver_lib = str(INSTALL_DIR / 'ver_lib') + '/'
pinFile = ast_modules + 'pinOrder.yml'

# Modules whose schematic instantiations may carry intentional per-instance
# parameters beyond the default "name" and "MODEL".  The instance-cleanup
# script uses this map to decide which extra attributes to preserve.
module_intentional_instance_params = {
    'coeffPre': ['nbits'],
    'coeffMlt': ['nbits'],
    # SPICE subckt parameters (see diglib28/sym/symbol_params.yml and
    # SPICE_SUBCKT_PARAMS_PLAN.md): IDL_INV uses DG_INV4_1X1, IDL_INV1 uses
    # DG_INV2_1X1.  Keep per-instance overrides (e.g. IF=300u) on cleanup.
    'DG_INV4_1X1': ['IR', 'IF'],
    'DG_INV2_1X1': ['IR', 'IF', 'k'],
}

# Additional schematic-library directory names (siblings of the directories in
# `libs`) that should be scanned by fix_circuit_params.py for instance cleanup.
extra_sch_scan_dirs = ['km_tb_lib']
mdlsDrctry = '/home/Dropbox/programming/julia/JuliaFiles/lib/modules/'
# libFile = '/home/martin/.xschem/yalsim_lib/diglib.v'  # TODO: consolidate into std28_lib submodule
libDctFile = ast_modules + 'libDctFile.yaml'
# dg_lib = '/home/martin/.xschem/proj_lib/lib/diglib28_vl.v'  # TODO: consolidate into std28_lib submodule
# dig_lib_dir = '/home/martin/.xschem/std_dig_lib/'  # TODO: consolidate into std28_lib submodule
# ver_dir = '/home/martin/IC_Design/Verilog/'  # TODO: consolidate into std28_lib submodule
libFile = std28_lib + 'diglib28_vl.v'  # temporary consolidated path; verify callers
verilog_fixups_file = lib_dir + 'verilog_fixups.yml'
module_index_skip_file = lib_dir + 'module_index_skip.yml'
# Designer's list of obsolete designs (entries with `ignore: true`), shared
# with SimLib's cell_inventory.py and sim_compare.py.
cell_exemptions_file = str(Path.home() / 'IC_Design/Testbenches/NgSpice/SimLib/PowerConfig/cell_exemptions.yml')
if not os.path.exists(cell_exemptions_file):
    cell_exemptions_file = str(INSTALL_DIR.parent / 'simlib/PowerConfig/cell_exemptions.yml')   # DigRepo's copy
twos_cmplt_dir = str(_work_swift / 'CircuitLib') + '/'
specs_dir = str(_work_swift / 'SimSpcs') + '/'
# Shared IVerilogSpcs copy, kept up to date for Swift (utils.sync_all_specs).
iverilog_specs_dir_shared = str(_work_swift / 'IVerilogSpcs') + '/'
# The iVerilog main spec: SimLib's run_sim_ui sets VERILOG_SPECS_DIR to
# <NgSpice>/<tb_name>/VerilogSpecs/ for every child it launches; CLI runs
# without it keep the shared location.
iverilog_specs_dir = os.environ.get('VERILOG_SPECS_DIR') or iverilog_specs_dir_shared
if not iverilog_specs_dir.endswith('/'):
    iverilog_specs_dir += '/'
default_mod_file=ast_modules + 'circMods.yml'
mods_lst = ast_modules + 'mods_list.yml'
if own_work:                               # a new clone has none of them yet
    vrlg_drctrys.append(str(INSTALL_DIR.parent / 'verilog') + '/')   # DigRepo's folder for other modules
    vrlg_drcts.append(str(INSTALL_DIR.parent / 'verilog') + '/')
    for _d in (ast_modules, astStore, mod_modules, mod_test_drctry, libDrctry, twos_cmplt_dir, specs_dir,
               iverilog_specs_dir_shared, sim_dir, spcs_dir, data_dir):
        os.makedirs(_d, exist_ok=True)
    libs, vrlg_drctrys, vrlg_drcts, pinOrdrFls = ([_p for _p in _l if os.path.exists(_p)]   # the libraries it has
                                                  for _l in (libs, vrlg_drctrys, vrlg_drcts, pinOrdrFls))
    if not os.path.exists(pinFile):
        with atomic_open(pinFile) as _fp:
            _fp.write('{}\n')
pinOrdrDct = {}
add_mod = True
mods = []
modsDct = {}
unlDct = {}
cMods = []
mk_pin_file = True
show_toks = False
debug = False

FIXPINS = True
pin_order_fl = ''
eps = 2.22044604925e-16
vpython = '/home/Dropbox/programming/Python/lib/venv312/bin/python3'
if own_work or not os.path.exists(vpython):
    vpython = sys.executable               # the Python running now, e.g. DigRepo's .venv
# xschem's settings: DigRepo's own in a clone (written by its setup.sh), else the user's
xschemrc = INSTALL_DIR.parent / 'xschem' / 'xschemrc'
if not xschemrc.is_file():
    xschemrc = Path('~/.xschem/xschemrc').expanduser()
compile_files = False

clck_start = 0
period = 1000

genSwiftSpcs = True

opr_map = { \
  'Uplus:': 'Uplus:',
  'Uminus:': 'Uminus:',
  'Ulnot:': 'Ulnot:',
  'Unot:': 'Unot:',
  'Uand:': 'Uand:',
  'Unand:': 'Unand:',
  'Unor:': 'Unor:',
  'Uxor:': 'Uxor:',
  'Uxnor:': 'Uxnor:',
  'Power:': 'BPower:',
  'Time:': 'BTime:',
  'Divide:': 'BDivide:',
  'Mod:': 'BMod:',
  'Plus:': 'BPlus:',
  'Minus:': 'BMinus:',
  'Sll:': 'BSll:',
  'Srl:': 'BSrl:',
  'Sla:': 'BSla:',
  'Sra:': 'Sra:',
  'LessThan:': 'BLessThan:',
  'GreaterThan:': 'BGreaterThan:',
  'LessEq:': 'BLessEq:',
  'GreaterEq:': 'BGreaterEq:',
  'Eq:': 'BEq:',
  'NotEq:': 'BNotEq:',
  'Eql:': 'BEql:',
  'NotEql:': 'BNotEql:',
  'And:': 'BAnd:',
  'Xor:': 'BXor:',
  'Xnor:': 'BXnor:',
  'Or:': 'BOr:',
  'Land:': 'BLand:',
  'Lor:': 'BLor:',
  'Cond:': 'BCond:'}

opr_lu = {
  'Uplus:': 'uplus',
  'Uminus:': 'uminus',
  'Ulnot:': 'unotLgc',
  'Unot:': 'unot',
  'Uand:': 'uand',
  'Unand:': 'unand',
  'Unor:': 'unor',
  'Uxor:': 'uxor',
  'Uxnor:': 'uxnor',
  'Power:': 'power',
  'Time:': 'times',
  'Divide:': 'divide',
  'Mod:': 'modular',
  'Plus:': 'plus',
  'Minus:': 'minus',
  'Sll:': 'shftlLgc',
  'Srl:': 'shftrLgc',
  'Sla:': 'shftlArth',
  'Sra:': 'shftrArth',
  'LessThan:': 'lessthan',
  'GreaterThan:': 'grtrthan',
  'LessEq:': 'lesseq',
  'GreaterEq:': 'grtreq',
  'Eq:': 'eq',
  'NotEq:': 'noteq',
  'Eql:': 'eqLgc',
  'NotEql:': 'noteqLgc',
  'And:': 'and',
  'Xor:': 'xor',
  'Xnor:': 'xnor',
  'Or:': 'or',
  'Land:': 'andLgc',
  'Lor:': 'orLgc',
  'Cond:': 'cond'
}

stmnt_lu = {
  'BlockingSubstitution:': 'blck_st',
  'NonblockingSubstitution:': 'nonblck_st',
  'IfStatement:': 'if_st',
  'ForStatement:': 'for_st',
  'WhileStatement:': 'while_st',
  'CaseStatement:': 'case_st',
  'CasexStatement:': 'casex_st',
  'CasezStatement:': 'casez_st',
  'UniqueCaseStatement:': 'unqcase_st',
  'Case:': 'case',
  'Block:': 'block',
  'SBlock:': 'spcfy_blck',
  'Initial:': 'initial_st',
  'EventStatement:': 'event_st',
  'WaitStatement:': 'wait_st',
  'ForeverStatement:': 'forever_st',
  'DelayStatement:': 'delay_st',
  'InstanceList:': 'instances_lst',
  'Instance:': 'instance_st',
  'ParallelBlock:': 'prll_blck',
  'SingleStatement:': 'sngle_st',
  'SpcfyStmnt:': 'spcfy_st'
}

gates = [
  'and',
  'nand',
  'or',
  'nor',
  'xor',
  'xnor',
  'buf',
  'not'
]

expr_types = [
  'bexpr',
  'uexpr',
  'sexpr'
]

def rd_yml(flnm):
  with open(flnm, 'r') as fp:
    dct = yaml.load(fp, Loader=PrettySafeLoader)
  return dct

def wrtyml(flnm, data):
  with atomic_open(flnm) as fp:
    yaml.dump(data, fp, default_flow_style=False, indent=4,
      Dumper=NoAliasDumper, sort_keys=False)
  aa=0

def wrt_yml(flnm, data):
    yaml = YAML()
    yaml.default_flow_style = False
    # Tune these to match the exact layout nyml accepts
    yaml.indent(mapping=4, sequence=4, offset=2)
    yaml.Representer = NonAliasingRTRepresenter
    yaml.explicit_start = False

    with atomic_open(flnm) as fp:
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
  """Reload lib/glbls.py so all in-memory variable values match the file."""
  import importlib, sys
  importlib.reload(sys.modules[__name__])

__all__=['imprt_fl', 'rd_yml', 'wrt_yml', 'wrtyml', 'wrt_wth_lck', 'wrt_file', 'rd_file', 'sv2glbls', 'rfsh_glbls', 'flow_list', 'PROJECT_ROOT']
