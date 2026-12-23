"""Compare before/after netlists of tools/csa_netlists.py once old names are mapped to new ones
(the success criterion of docs/records/csa_rename_2026-11-26.md item 6).

  vy tools/csa_compare.py BEFORE_DIR AFTER_DIR FAMILY [FAMILY ...]

Lines naming the netlist's date, user or file paths are left out of the comparison.
"""
import re, sys
from pathlib import Path
import yaml

CFG = yaml.safe_load((Path(__file__).parent / 'csa_rename.yaml').read_text())
SKIP = re.compile(r'^\s*(\*\*|//)\s*(sch_path|sym_path|.*\d\d:\d\d:\d\d|.*netlist created)', re.I)


def mapping(fams):
  m = {}
  for f in CFG['families']:
    if f['name'] in fams:
      m.update(f['cells'])
  return m


def norm(text, pats):
  out = []
  for ln in text.splitlines():
    if SKIP.match(ln):
      continue
    for p, n in pats:
      ln = p.sub(n, ln)
    if ln.startswith('+') and out:   # spice continuation: wrapping depends on the name's length
      out[-1] += ' ' + ln[1:]
    else:
      out.append(ln)
  return [' '.join(ln.split()) for ln in out]


def main():
  before, after, fams = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
  m = mapping(fams)
  pats = [(re.compile(r'(?<![A-Za-z0-9_])' + re.escape(o) + r'(?![A-Za-z0-9_])'), n) for o, n in m.items()]
  bad = same = 0
  for b in sorted(before.glob('*/*')):
    a = after / b.parent.name / (m.get(b.stem, b.stem) + b.suffix)
    if not a.exists():
      print(f'MISSING {a}')
      bad += 1
      continue
    lb, la = norm(b.read_text(errors='replace'), pats), norm(a.read_text(errors='replace'), pats)
    if lb == la:
      same += 1
      continue
    bad += 1
    diff = [f'    - {x}\n    + {y}' for x, y in zip(lb, la) if x != y][:3]
    print(f'DIFFERS {b.parent.name}/{b.name} ({len(lb)} vs {len(la)} lines)\n' + '\n'.join(diff))
  print(f'{same} identical, {bad} different or missing')


if __name__ == '__main__':
  main()
