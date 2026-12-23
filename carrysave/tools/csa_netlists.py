"""Netlist (spice and Verilog) every std28_lib schematic that contains a carry-save cell of
tools/csa_rename.yaml, directly or below. For the before/after check of docs/records/csa_rename_2026-11-26.md.

  vy tools/csa_netlists.py OUT_DIR          # netlists into OUT_DIR/{spice,verilog}/
  vy tools/csa_netlists.py OUT_DIR --list   # only list the schematics
"""
import re, sys, subprocess
from pathlib import Path
import yaml

CFG = yaml.safe_load((Path(__file__).parent / 'csa_rename.yaml').read_text())
STD28 = Path(CFG['std28'])
REF = re.compile(r'^C \{([^}]+)\.sym\}', re.M)


def all_names():
  """Every old and new name in the map, plus the archived cells."""
  s = set(CFG['archive'])
  for f in CFG['families']:
    s |= set(f['cells']) | set(f['cells'].values())
  return s


def schematics():
  """cell name -> .sch path, for every non-archived std28_lib schematic."""
  out = {}
  for sch in STD28.glob('*/sch/*.sch'):
    if sch.parts[-3] != 'archive':
      out.setdefault(sch.stem, sch)
  return out


def affected():
  """Schematics whose hierarchy reaches a carry-save cell (the cells themselves included)."""
  schs = schematics()
  kids = {c: {Path(m).name for m in REF.findall(p.read_text(errors='ignore'))} for c, p in schs.items()}
  hit = set(all_names()) & set(schs)
  grew = True
  while grew:
    new = {c for c, k in kids.items() if c not in hit and k & hit}
    hit |= new
    grew = bool(new)
  return sorted((c, schs[c]) for c in hit)


def netlist(sch, kind, out_dir):
  out_dir.mkdir(parents=True, exist_ok=True)
  cmd = ['xschem', '--rcfile', CFG['xschemrc'],
         '--tcl', f'set netlist_type {kind}; set netlist_dir {out_dir}',
         '-b', '-x', '-q', '-n', str(sch)]
  r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
  ext = {'spice': '.spice', 'verilog': '.v'}[kind]
  ok = (out_dir / (sch.stem + ext)).exists()
  return ok, r.stderr.strip()[:200]


def main():
  out = Path(sys.argv[1])
  cells = affected()
  for c, p in cells:
    print(p.relative_to(STD28))
  print(f'{len(cells)} schematics')
  if '--list' in sys.argv:
    return
  bad = 0
  for c, p in cells:
    for kind in ('spice', 'verilog'):
      ok, err = netlist(p, kind, out / kind)
      if not ok:
        bad += 1
        print(f'FAILED {kind} {c}: {err}')
  print(f'done, {bad} failures')


if __name__ == '__main__':
  main()
