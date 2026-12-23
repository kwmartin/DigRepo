"""Write docs/results.md: every circuit simulated in Python, its result, plots and data (designer, 2026-12-04).

  vy tools/results_doc.py            (CarrySave root)

Reads results/circuits.yaml (one entry per circuit) and developments.yml (one entry per result file; a circuit's
`sections` name the developments.yml sections whose files it lists). Templates in tools/results_doc.yaml.
"""
import sys
from pathlib import Path
from string import Template
import yaml

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
T = yaml.safe_load(Path('tools/results_doc.yaml').read_text())
C = yaml.safe_load(Path(T['circuits']).read_text())
D = yaml.safe_load(Path(T['developments']).read_text())
one = lambda s: ' '.join(str(s).split())
KEYS = ('png', 'md', 'txt', 'npz', 'py', 'yaml', 'yml')

rows, entries, missing = [], [], []
for n, c in enumerate(C['circuits'], 1):
  lines = []
  for p in c.get('files', []):
    lines.append(setTmplt(T['file_line'], dict(path=p, shows='')))
  for sec in c.get('sections', []):
    if sec not in D:
      missing.append(f'{c["name"]}: no developments.yml section "{sec}"'); continue
    for e in D[sec]:
      k = next(k for k in KEYS if k in e)
      lines.append(setTmplt(T['file_line'], dict(path=e[k], shows=' — ' + one(e.get('shows', '')))))
  for p in [l.split('`')[1] for l in lines]:
    if not Path(p).exists(): missing.append(f'{c["name"]}: missing file {p}')
  files = ([T['files_head']] + lines) if lines else []
  if c.get('unsaved'): files.append(setTmplt(T['unsaved_line'], dict(unsaved=one(c['unsaved']))))
  d = dict(n=n, name=one(c['name']), model=one(c.get('model', T['none'])), bench=one(c.get('bench', T['none'])),
           result=one(c['result']), design=one(c['design']), files='\n'.join(files))
  rows.append(setTmplt(T['row'], {**d, 'result': d['result'].replace('|', '\\|')}))
  entries.append(setTmplt(T['entry'], d).rstrip('\n'))
used = {s for c in C['circuits'] for s in c.get('sections', [])}
missing += [f'developments.yml section not listed by any circuit: "{s}"' for s in D if s not in used]
page = setTmplt(T['page'], dict(title=C['text']['title'], intro=one(C['text']['intro']), rows='\n'.join(rows),
                                entries='\n\n'.join(entries)))
Path(T['out']).write_text(page)
print(f'{T["out"]}: {len(rows)} circuits')
for m in missing: print('PROBLEM', m)
sys.exit(1 if missing else 0)
