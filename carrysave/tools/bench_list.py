"""List every test bench generated from YAML (CarrySave / SimLib design flow) and how to run and check it.

  vy tools/bench_list.py [TEXT]        # only benches whose name, circuit or YAML file name contains TEXT
                                        #   e.g. vy tools/bench_list.py CMPLX
  vy tools/bench_list.py --fzf [TEXT]  # fuzzy search with fzf (TEXT = starting query); Enter prints the entry

Run from the CarrySave root (docs/procedures/flow.md 3.7, "Which bench name"). Sources, all in SimLib dsp/:
- structural cells (`instances:`, not top): bench = `bench: {name: ...}` in the YAML, else TST_<block name>
  (the rule of lib/arch_netlist.py bench_name()); made by tools/arch_bench.py;
- top benches (`block: {top: true}`, SimLib dsp/tb/): the YAML is the bench, named by its block name;
- filters (`registers:`/`operations:` format, dsp/filter_*.yml): TST_<block name>, made by
  SimLib tools/dsp_schematic.py --testbench.
For each: the DUT cell, the YAML, whether the bench schematic exists in std28_lib km_tb_lib, whether SimLib
Testbenches/<BENCH>/VerilogSpecs holds a verified stimulus (<BENCH>.expected.yml beside it), the run command
(`sim BENCH`) and the check command. Texts: tools/bench_list.yaml.
"""
import datetime
import sys
from pathlib import Path
from string import Template

import yaml

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
sys.path.append(str(Path(__file__).resolve().parent.parent / 'lib'))
from copy_folders import load_cfg         # noqa: E402
T = load_cfg(Path(__file__).with_suffix('.yaml'))
SIM, STD, CS = Path(T['simlib']), Path(T['std28_lib']), T['carrysave']


PERIPH = ('OUT_BUS', 'TI_', 'BUF', 'INV')       # recorders, ties, buffers: not the circuit under test


def loads(f):
  """None if lib/arch_netlist.py Struct reads the YAML (it can be generated), else the first line of the error."""
  sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'lib'))
  from arch_netlist import Struct
  try:
    Struct(f)
    return None
  except Exception as e:                      # any failure means the bench cannot be generated from it now
    return str(e).split('\n')[0][:160]


def benches():
  """(bench, cell, kind, yaml path) for every bench-producing YAML in SimLib dsp/, or (None, err, None, path)."""
  out = []
  for f in sorted((SIM / 'dsp').rglob('*.yml')):
    try:
      y = yaml.safe_load(f.read_text()) or {}
    except yaml.YAMLError as e:
      out.append((None, str(e).split('\n')[0], None, f)); continue
    blk = y.get('block') or {}
    name = blk.get('name')
    if not isinstance(y, dict) or not name:
      continue
    if 'instances' in y:
      if blk.get('top'):
        cells = []
        for i in y['instances']:
          c = str(i.get('cell', ''))
          if not c.startswith(PERIPH) and c not in cells:
            cells.append(c)
        out.append((name, ', '.join(cells) or '?', 'top', f))
      else:
        out.append(((y.get('bench') or {}).get('name') or f'TST_{name}', name, 'cell', f))
    elif 'registers' in y or 'operations' in y:
      out.append((f'TST_{name}', name, 'filter', f))
  return out


def describe(bench, cell, kind, f):
  sch = STD / 'km_tb_lib' / 'sch' / f'{bench}.sch'
  spec = SIM / 'Testbenches' / bench / 'VerilogSpecs'
  exp = spec / f'{bench}.expected.yml'
  d = dict(path=sch, yaml=f, simlib=SIM, carrysave=CS, bench=bench, stem=f.stem)
  sch_t = setTmplt(T['present'] if sch.exists() else T['absent'], d)
  if exp.exists():
    spec_t = setTmplt(T['spec_verified'], dict(d, path=spec, date=datetime.date.fromtimestamp(exp.stat().st_mtime)))
  elif (spec / f'{bench}.yml').exists():
    spec_t = setTmplt(T['spec_unverified'], dict(d, path=spec))
  else:
    spec_t = setTmplt(T['spec_absent'], dict(d, path=spec))
  check = setTmplt(T['check_filter'] if kind == 'filter' else T['check_struct'], d)
  err = loads(f) if kind != 'filter' else None
  if err:
    check = setTmplt(T['stale'], dict(err=err))
  return setTmplt(T['entry'], dict(bench=bench, cell=cell, kind=T['kinds'][kind], yaml=f, sch=sch_t, spec=spec_t,
                                  check=check))


def label(b):
  """One line per bench for matching and for fzf: name, circuit(s), YAML file name (not its folder)."""
  return f'{b[0]}  <-  {b[1]}  [{b[3].name}]'


def main():
  import argparse
  import subprocess
  ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0], epilog=__doc__.split('\n\n', 1)[1],
                               formatter_class=argparse.RawDescriptionHelpFormatter)
  ap.add_argument('text', nargs='?', default='',
                  help='show only benches whose name, circuit or YAML file name contains TEXT (case ignored), '
                       'e.g. CMPLX or RSNTR')
  ap.add_argument('--fzf', action='store_true',
                  help='choose interactively with fzf (fuzzy search; TEXT is the starting query); the preview pane '
                       'shows the full entry, Enter prints it')
  ap.add_argument('--show', metavar='BENCH', help='print the entry of exactly this bench (used by the fzf preview)')
  a = ap.parse_args()
  allb = benches()
  good = [b for b in allb if b[0]]
  if a.show:
    rows = [b for b in good if b[0] == a.show]
  elif a.fzf:
    lines = '\n'.join(label(b) for b in sorted(good, key=lambda b: b[0]))
    me = f'{sys.executable} {Path(__file__).resolve()}'
    r = subprocess.run(['fzf', '--query', a.text, '--preview', me + ' --show {1}', '--preview-window', 'down,60%',
                        '--header', T['fzf_header']], input=lines, text=True, stdout=subprocess.PIPE)
    if r.returncode != 0 or not r.stdout.strip():
      return
    rows = [b for b in good if b[0] == r.stdout.split()[0]]
  else:
    pat = a.text.lower()
    rows = [b for b in good if pat in label(b).lower()]
  out = [] if a.show else [setTmplt(T['head'], dict(n=len(rows), simlib=SIM))]
  out += [describe(*b) for b in sorted(rows, key=lambda b: b[0])]
  if not a.show:
    out += [setTmplt(T['broken'], dict(yaml=b[3], err=b[1])) for b in allb if not b[0]]
  sys.stdout.write(''.join(out))


if __name__ == '__main__':
  main()
