#!/usr/bin/env python3
"""Writes the description of DigRepo (docs/about.yaml) into README.md, between <!-- about:begin --> and <!-- about:end -->.

    .venv/bin/python tools/readme_about.py                    (DigRepo root) rewrite that part of README.md
    .venv/bin/python tools/readme_about.py --check            only say whether README.md is up to date (exit 0 = yes, 1 = no)
    .venv/bin/python tools/readme_about.py --example          print every step for the small example of tools/readme_about.yaml
    .venv/bin/python tools/readme_about.py --example --debug  then step through that example in Python's debugger

Templates, texts and the example: tools/readme_about.yaml. Explained: docs/readme_about.md."""
import argparse, sys
from pathlib import Path
from string import Template
import yaml

ROOT = Path(__file__).resolve().parent.parent
setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())
TPL = CFG['templates']


def section(sec):
  """One section of about.yaml as Markdown: heading, paragraphs, numbered list, bullets, after-paragraphs."""
  heading = setTmplt(TPL['heading'], {'text': sec['heading']})
  paragraphs = [setTmplt(TPL['paragraph'], {'text': p}) for p in sec.get('paragraphs', [])]
  numbered = [setTmplt(TPL['numbered'], {'n': n, 'text': t}) for n, t in enumerate(sec.get('numbered', []), 1)]
  bullets = [setTmplt(TPL['bullet'], {'text': t}) for t in sec.get('bullets', [])]
  after = [setTmplt(TPL['paragraph'], {'text': p}) for p in sec.get('after', [])]
  lists = ['\n'.join(items) for items in (numbered, bullets) if items]
  parts = [heading] + paragraphs + lists + after
  return '\n\n'.join(parts)


def render(about):
  """The whole description: every section, blank lines between them, inside the begin and end markers."""
  sections = [section(sec) for sec in about['sections']]
  body = '\n\n'.join(sections)
  return setTmplt(TPL['block'], {'begin': CFG['begin'], 'body': body, 'end': CFG['end']})


def splice(readme, block):
  """readme with everything from the begin marker to the end marker replaced by block; None if a marker is missing."""
  start = readme.find(CFG['begin'])
  stop = readme.find(CFG['end'])
  if start < 0 or stop < start:
    return None
  tail = stop + len(CFG['end'])
  return setTmplt(TPL['splice'], {'head': readme[:start], 'block': block, 'tail': readme[tail:]})


def build(value):
  """value = {'about': the description loaded from YAML, 'readme': the README text}; returns the new README text."""
  block = render(value['about'])
  new = splice(value['readme'], block)
  return new


def show(a):
  """--example: print every step of build() on the example; with --debug, then run it in the debugger."""
  sys.path.insert(0, str(ROOT / 'carrysave' / 'lib'))
  import step_by_step as sbs
  value = CFG['example']['value']
  print(build(value))
  sbs.show_example(__file__, build, value, CFG, {}, {})
  if a.debug:
    stops = [s for s in a.stops.split(',') if s]
    sbs.debug(__file__, build, value, stops, CFG['texts']['debug_head'])
  return 0


def main(argv=None):
  ap = argparse.ArgumentParser()
  ap.add_argument('--check', action='store_true', help='only say whether README.md is up to date (exit 0 = yes)')
  ap.add_argument('--example', action='store_true', help='print every step for a small made-up README')
  ap.add_argument('--debug', action='store_true', help='with --example: then step through it in the debugger')
  ap.add_argument('--stops', default=','.join(CFG['example']['stops']), help='functions to stop in, comma-separated')
  a = ap.parse_args(argv)
  if a.example:
    return show(a)
  about = yaml.safe_load((ROOT / CFG['about']).read_text())
  readme = ROOT / CFG['readme']
  old = readme.read_text()
  new = build({'about': about, 'readme': old})
  msg = CFG['texts']
  if new is None:
    print(setTmplt(msg['no_markers'], {'readme': CFG['readme'], 'begin': CFG['begin'], 'end': CFG['end']}))
    return 2
  if new == old:
    print(setTmplt(msg['up_to_date'], {'readme': CFG['readme']}))
    return 0
  if a.check:
    print(setTmplt(msg['out_of_date'], {'readme': CFG['readme'], 'about': CFG['about']}))
    return 1
  readme.write_text(new)
  print(setTmplt(msg['written'], {'readme': CFG['readme'], 'about': CFG['about']}))
  return 0


if __name__ == '__main__':
  sys.exit(main())
