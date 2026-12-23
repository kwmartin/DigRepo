"""Check the documentation (designer, 2026-12-04; plan docs-consolidation-carrysave-2026-12-04 step 8).

  vy tools/docs_check.py        (CarrySave root; settings in tools/docs_check.yaml; about 1 s)

1. Every docs/... path named anywhere in the repo exists (paths of other repos listed in the settings are skipped;
   one written "SimLib docs/..." is checked in SimLib, `simlib` in the settings: 2026-12-13).
2. Every procedure document of this project in ~/.claude/PROCEDURES.yaml exists.
3. Every script (scripts_glob) is named in the documentation (docs_glob); the ones that are not are listed.
Exit status 1 if check 1 or 2 fails; check 3 is a list to work through, not a failure.
"""
import re, sys
from pathlib import Path
import yaml

S = yaml.safe_load(Path('tools/docs_check.yaml').read_text())
skip = lambda p: any(part in S['skip_dirs'] for part in p.parts)
files = lambda globs: sorted({p for g in globs for p in Path('.').glob(g) if p.is_file() and not skip(p)})

bad = []
for f in files(S['scan_glob']):
  for m in re.finditer(r"(?<![A-Za-z0-9_])(?:/home/Dropbox/programming/Python/CarrySave/)?(docs/[A-Za-z0-9_./-]*[A-Za-z0-9_])",
                       f.read_text(errors='ignore')):
    p = m.group(1)
    if any(c in p for c in '$*<') or p in S['other_repos'] or m.start() and f.read_text(errors='ignore')[m.start()-1] == '/':
      continue
    before = f.read_text(errors='ignore')[max(0, m.start() - 8):m.start()]
    root = Path(S['simlib']) if before.rstrip('`').endswith('SimLib ') else Path('.')
    if not (root / p).exists(): bad.append(f'{f}: {root / p if root != Path(".") else p} does not exist')
P = yaml.safe_load(Path(S['procedures']).read_text())
procs = [x for x in P['procedures'] if x.get('project') == S['project']]
for x in procs:
  if not Path(x['doc']).exists(): bad.append(f'procedure {x["name"]}: {x["doc"]} does not exist')
text = '\n'.join(p.read_text(errors='ignore') for p in files(S['docs_glob']))
undoc = [str(p) for p in files(S['scripts_glob']) if p.name not in text]
print(f'1-2. paths, and the {len(procs)} procedure documents of this project: {len(bad)} problems')
for b in bad: print('  ' + b)
print(f'3. scripts not named in the documentation: {len(undoc)}')
for u in undoc: print('  ' + u)
sys.exit(1 if bad else 0)
