#!/usr/bin/env python3
"""Write a tutorial's Markdown and PDF from its YAML, running every command it shows (designer, 2026-12-10).

    vy tools/tutorial_doc.py docs/tutorials/timing_power_tutorial.yaml [--no-run] [--no-pdf]

Content: the tutorial's YAML (docs/tutorials/*.yaml, its header says the fields); templates: tools/tutorial_doc.yaml.
Each step with `cmd` runs in bash from the CarrySave root, after the tutorial's `setup` lines (a step with
`setup: true` shows them). Verified: the exit status equals the step's `exit` (default 0), the output contains every
`expect` string and matches every `values` regular expression; the first group of each regex becomes a value
($name) for the prose of this and later steps. Prose fields are string.Template text (a literal $ is written $$).
Outputs captured in out/tutorial/<name>/capture.yaml; --no-run reuses them (text changes only).
Writes the YAML's `out_md`, then `out_pdf` by pandoc --pdf-engine=pdflatex. Exit 1 on any failure (nothing written).
"""
import argparse, datetime, os, platform, re, subprocess, sys, time
from pathlib import Path
from string import Template
import yaml

ROOT = Path(__file__).resolve().parent.parent
setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
T = yaml.safe_load((ROOT / 'tools/tutorial_doc.yaml').read_text())


def run(script):
  env = {k: v for k, v in os.environ.items() if k not in T['clear_env']}
  t0 = time.time()
  r = subprocess.run(['bash', '-c', script], cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
  return {'out': r.stdout.rstrip('\n'), 'exit': r.returncode, 'secs': round(time.time() - t0, 1)}


def excerpt(out, show):
  """(text, description) of the lines shown: show = all, or {head: N, tail: M}."""
  lines = out.split('\n') if out else []
  n = len(lines)
  if show == 'all' or n <= show.get('head', 0) + show.get('tail', 0):
    return '\n'.join(lines), setTmplt(T['shown_all'], {'n': n})
  h, t = show.get('head', 0), show.get('tail', 0)
  mid = [setTmplt(T['omitted'], {'n': n - h - t})]
  if t:
    return '\n'.join(lines[:h] + mid + lines[-t:]), setTmplt(T['shown_part'], {'head': h, 'tail': t, 'n': n})
  return '\n'.join(lines[:h] + mid), setTmplt(T['shown_head'], {'head': h, 'n': n})


def table(rows, vals, widths=None):
  """A pipe table; widths: relative column widths (pandoc takes them from the dashes of the separator line)."""
  rows = [[setTmplt(str(c), vals) for c in r] for r in rows]
  head = [setTmplt(T['table_row'], {'cells': ' | '.join(rows[0])}), setTmplt(T['table_row'], {'cells': ' | '.join('-' * (3 * w) for w in (widths or [1] * len(rows[0])))})]
  return '\n'.join(head + [setTmplt(T['table_row'], {'cells': ' | '.join(r)}) for r in rows[1:]])


def main(argv=None):
  ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
  ap.add_argument('tutorial'); ap.add_argument('--no-run', action='store_true'); ap.add_argument('--no-pdf', action='store_true')
  a = ap.parse_args(argv)
  src = Path(a.tutorial)
  Y = yaml.safe_load(src.read_text())
  cap_file = ROOT / T['capture_dir'] / src.stem / 'capture.yaml'
  if a.no_run:
    cap = yaml.safe_load(cap_file.read_text())
  else:
    cap = {'date': datetime.date.today().isoformat(), 'machine': platform.node(), 'steps': {}}
  vals = {'date': cap['date'], 'machine': cap['machine']}
  setup = '\n'.join(Y['setup'])
  bad, body, n = [], [], 0
  for sec in Y['sections']:
    parts = [setTmplt(T['section'], {'heading': sec['heading'], 'text': setTmplt(sec.get('text', ''), vals).rstrip('\n')})]
    if 'table' in sec:
      parts.append(table(sec['table'], vals, sec.get('widths')) + '\n')
    for st in sec.get('steps', []):
      n += 1
      sid = st['id']
      cmd_shown = (setup + '\n' + st['cmd']) if st.get('setup') else st['cmd']
      if not a.no_run:
        print(f'step {n} ({sid}) ...', flush=True)
        cap['steps'][sid] = run(setup + '\n' + st['cmd'])
      r = cap['steps'][sid]
      if r['exit'] != st.get('exit', 0):
        bad.append(f"step {n} ({sid}): exit {r['exit']}, expected {st.get('exit', 0)}; output ends:\n{r['out'][-1500:]}")
      for e in st.get('expect', []):
        if e not in r['out']:
          bad.append(f'step {n} ({sid}): output lacks "{e}"')
      for k, rx in st.get('values', {}).items():
        m = re.search(rx, r['out'])
        if m:
          vals[k] = m.group(1)
        else:
          bad.append(f'step {n} ({sid}): value {k}: no match for /{rx}/')
      vals['secs'] = r['secs']
      try:
        f = lambda k: setTmplt(st.get(k, ''), vals).strip()
        out, shown = excerpt(r['out'], st.get('show', 'all'))
        ob = setTmplt(T['out_block'], {'shown': shown, 'secs': r['secs'], 'out': out}) if r['out'] else T['no_out_block'] + '\n'
        parts.append(setTmplt(T['step'], {'n': n, 'title': f('title'), 'goal': f('goal'),
                                          'cmd_block': setTmplt(T['cmd_block'], {'cmd': cmd_shown, 'where': st.get('where', T['where_default'])}),
                                          'out_block': ob, 'explain': f('explain')}))
      except (KeyError, ValueError) as e:
        bad.append(f'step {n} ({sid}): prose template: {e!r}')
    if 'after' in sec:
      parts.append(setTmplt(sec['after'], vals))
    body.append('\n'.join(parts))
  if not a.no_run:
    cap_file.parent.mkdir(parents=True, exist_ok=True)
    cap_file.write_text(yaml.safe_dump(cap, sort_keys=False, allow_unicode=True, width=120))
  if bad:
    print('FAILED, nothing written:\n' + '\n'.join(bad))
    return 1
  md, pdf = ROOT / Y['out_md'], ROOT / Y['out_pdf']
  regen = f"vy tools/tutorial_doc.py {src.as_posix()}"
  gen = setTmplt(T['generated'], {'src': src.as_posix(), 'generator': 'tools/tutorial_doc.py', 'machine': cap['machine'],
                                  'date': cap['date'], 'regen': regen, 'pdf': Y['out_pdf']})
  md.parent.mkdir(parents=True, exist_ok=True)
  md.write_text(setTmplt(T['page'], {'title': Y['title'], 'subtitle': Y['subtitle'], 'date': cap['date'],
                                     'generated': gen.rstrip('\n'), 'body': '\n'.join(body)}))
  print(f'{n} steps verified; wrote {md}')
  if not a.no_pdf:
    r = subprocess.run(['pandoc', str(md), '-o', str(pdf), '--pdf-engine=pdflatex'], cwd=md.parent, capture_output=True, text=True)
    if r.returncode != 0:
      print('pandoc failed:\n' + r.stderr[-3000:])
      return 1
    print(f'wrote {pdf}' + (f'\npandoc warnings:\n{r.stderr.strip()}' if r.stderr.strip() else ''))
  return 0


if __name__ == '__main__':
  sys.exit(main())
