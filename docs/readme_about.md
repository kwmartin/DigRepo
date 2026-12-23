# tools/readme_about.py: the description of DigRepo, from YAML into README.md

`tools/readme_about.py` copies the description of DigRepo, kept in `docs/about.yaml`, into `README.md`, between the lines
`<!-- about:begin -->` and `<!-- about:end -->`. All paths here are relative to the DigRepo root,
`/home/Dropbox/IC_Design/DigRepo`.

The example used throughout: a made-up README of five lines with an old description, and a description of one section, both in
`tools/readme_about.yaml` under `example:`.

Contents

- [How to run it](#how-to-run-it)
- [1. The calculation in short](#1-the-calculation-in-short)
- [2. What every subroutine does](#2-what-every-subroutine-does)
- [3. Stepping through the example](#3-stepping-through-the-example)
- [4. Words](#4-words)
- [5. Line by line](#5-line-by-line)

The program is short and has one simple step, so it has no separate sections per step (the template's sections 3 and 4).

## How to run it

From the DigRepo root:

| Command | What it does |
|---|---|
| `.venv/bin/python tools/readme_about.py` | rewrites the description in README.md from docs/about.yaml; prints `README.md rewritten from docs/about.yaml.` or `README.md is up to date.` |
| `.venv/bin/python tools/readme_about.py --check` | writes nothing; exit code 0 = up to date, 1 = README.md must be rewritten, 2 = a marker line is missing |
| `.venv/bin/python tools/readme_about.py --example` | prints the example's new README, then every step with its variables |
| `.venv/bin/python tools/readme_about.py --example --debug` | the same, then runs the example in Python's debugger |

To change the description: edit `docs/about.yaml`, run the first command, and commit both files. Never edit the part of README.md
between the markers by hand: the next run replaces it.

The five debugger commands needed first: `c` (go on to the next stop), `n` (next line), `p NAME` (print a variable), `r` (run to the
end of this function), `q` (quit).

## 1. The calculation in short

Input: docs/about.yaml, a list `sections:`; each section has a `heading` and, all optional, `paragraphs`, `numbered`, `bullets` and
`after` (paragraphs after the lists). Input: README.md as it is. Output: README.md with the text between the markers replaced.

| Step | Where | What happens | The example |
|---|---|---|---|
| 1 | `section` | each section becomes Markdown: `## heading`, the paragraphs, `1.`/`2.` numbered items, `- ` bullets, the after-paragraphs, separated by blank lines | `## Goals`, `It has two goals.`, `1. teaching` / `2. low power`, `- fast`, `More below.` |
| 2 | `render` | the sections, separated by blank lines, between the two marker lines | one section |
| 3 | `splice` | finds the markers in the README text and puts the new block in place of everything from the begin marker to the end of the end marker | start = 7, stop = 37, tail = 55 |
| 4 | `main` | writes README.md only if the text changed and `--check` was not given | — |

Where the example's numbers come from. The README text is `# Demo\n<!-- about:begin -->\nold text\n<!-- about:end -->\n## Install\n`
(`\n` is one line-break character). Positions are counted in characters from 0:

- start = 7: `# Demo` is 6 characters, plus its line break.
- stop = 37: 7 + 20 (`<!-- about:begin -->`) + 1 (line break) + 9 (`old text` and its line break) = 37.
- tail = 55: 37 + 18 (`<!-- about:end -->`) = 55. The line break after the end marker belongs to the text that is kept.

Why markers rather than generating all of README.md: the rest of README.md (install, keeping in sync, status) is kept by hand and holds
commands; markers let both live in one file without moving that text into YAML. Why not a template of the whole README: every `$` in its
commands would have to be written `$$`.

## 2. What every subroutine does

### `section` (line 21)

Gets one section of docs/about.yaml (a dictionary) and returns its Markdown text. Each part is made from a template of
tools/readme_about.yaml (`templates:`), so the format (for example `##` or `###` headings) is changed there, not in the code. Lists
are kept as blocks whose items are on consecutive lines, because a blank line between items would make Markdown space the list out.
Used by `render`.

### `render` (line 33)

Gets the whole description and returns the text that goes into README.md, markers included. The markers are part of the block so that
the next run finds the block again. Used by `build`.

### `splice` (line 40)

Gets the README text and the new block, and returns the README text with the block in place. If a marker is missing, or the end marker
comes first, it returns `None` and nothing is written: guessing where the description belongs could overwrite hand-written text.
Used by `build`.

### `build` (line 50)

The whole calculation, `render` and then `splice`, as one function of one value, because `step_by_step.show_example` and
`step_by_step.debug` (in carrysave/lib/step_by_step.py) run a function of one value. Used by `main` and `show`.

### `show` (line 57)

`--example`: prints the example's result, then the variables listed under `example: steps:` in tools/readme_about.yaml, each with its
meaning. With `--debug`, runs the example in Python's debugger, stopped at the start of `build` and in each function named in `--stops`.

### `main` (line 70)

Reads the options; with `--example`, calls `show`. Otherwise loads docs/about.yaml and README.md, calls `build`, and then: a missing
marker stops with exit code 2; an unchanged text says "up to date" (exit 0); with `--check` a changed text says "out of date" (exit 1);
otherwise README.md is written.

## 3. Stepping through the example

Start it with `.venv/bin/python tools/readme_about.py --example --debug`. The debugger stops first at the start of `build`. (If your
`~/.pdbrc` loads `ipdb`, a line `ModuleNotFoundError: No module named 'ipdb'` may appear first; it does no harm.)

| Where you are | Type | You should see |
|---|---|---|
| start of `build` | `c` | stopped at line 23 of `section` |
| line 23 (not run yet) | `n`, then `p heading` | `'## Goals'` |
| in `section` | `c` | stopped at line 42 of `splice` |
| line 42 | `n` four times, then `p start, stop, tail` | `(7, 37, 55)` |
| line 47 | `r`, then `p __return__[:30]` | `'# Demo\n<!-- about:begin -->\n\n#'` |
| anywhere | `q` | the debugger ends |

The program's printed example (`--example`):

<!-- output: --example -->
```
# Demo
<!-- about:begin -->

## Goals

It has two goals.

1. teaching
2. low power

- fast

More below.

<!-- about:end -->
## Install


The steps of the example (above: the new README it gives). The names are the program's variables;
compare them in the debugger (--example --debug).

section (line 21): one section of the description as Markdown

   heading =     ## Goals   the heading line
  paragraphs = ['It has two goals.']   the paragraphs before the lists
  numbered = ['1. teaching', '2. low power']   the numbered list, one item per line
   bullets =   ['- fast']   the bulleted list
     lists = ['1. teaching\n2. low power', '- fast']   each non-empty list as one block of lines
     parts = ['## Goals', 'It has two goals.', '1. teaching\n2. low power', '- fast', 'More below.']   the blocks, in order; joined by blank lines

render (line 33): all sections, inside the markers

  sections = ['## Goals\n\nIt has two goals.\n\n1. teaching\n2. low power\n\n- fast\n\nMore below.']   one text per section

splice (line 40): the old description replaced by the new one

     start =            7   position of the begin marker in the README text
      stop =           37   position of the end marker
      tail =           55   first position after the end marker
```

## 4. Words

| Word | Meaning here |
|---|---|
| marker | one of the two lines `<!-- about:begin -->` and `<!-- about:end -->` in README.md; HTML comments, so they do not show when the Markdown is displayed |
| block | the generated description with its two markers |
| template | a text with `$name` places, filled by `setTmplt` (Python's `string.Template`) |
| YAML | the text format of the settings and content files, read with `yaml.safe_load` |
| exit code | the number a program returns to the shell: 0 = success here; `echo $?` shows it |
| `None` | Python's "no value" |
| docstring | the text in triple quotes at the start of a file or function, describing it |

## 5. Line by line

**1: `#!/usr/bin/env python3`**

The "shebang" line: if the file is run directly as a command, the system runs it with `python3`.

**2: `"""Writes the description of DigRepo (docs/about.yaml) into README.md, between <!-- about:begin --> and <!-- about:end -->.`**

Start of the docstring, the program's own description in triple quotes. Its first line says what the program does.

**4: `    .venv/bin/python tools/readme_about.py                    (DigRepo root) rewrite that part of README.md`**

How to run it normally, from the DigRepo root, with DigRepo's own Python in `.venv/`.

**5: `    .venv/bin/python tools/readme_about.py --check            only say whether README.md is up to date (exit 0 = yes, 1 = no)`**

With `--check` nothing is written; the exit code says whether README.md is up to date.

**6: `    .venv/bin/python tools/readme_about.py --example          print every step for the small example of tools/readme_about.yaml`**

With `--example` the program works on a small made-up README (in tools/readme_about.yaml) and prints every step.

**7: `    .venv/bin/python tools/readme_about.py --example --debug  then step through that example in Python's debugger`**

With `--debug` as well, the example then runs again in Python's debugger.

**9: `Templates, texts and the example: tools/readme_about.yaml. Explained: docs/readme_about.md."""`**

Where the texts are, and where the program is explained (this document). The docstring ends here.

**10: `import argparse, sys`**

`argparse` reads the command-line options; `sys` gives `sys.exit` and `sys.path`.

**11: `from pathlib import Path`**

`Path` is a file path that can be joined with `/` and read with `read_text()`.

**12: `from string import Template`**

`Template` fills `$name` places in a text (the designer's rule for generated text).

**13: `import yaml`**

`yaml` reads the YAML files.

**15: `ROOT = Path(__file__).resolve().parent.parent`**

ROOT, the DigRepo folder: this file's full path, then two folders up (tools/ → DigRepo).

**16: `setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)`**

`setTmplt(text, dictionary)` fills every `$name` of the text from the dictionary; a missing name is an error, so no place is left empty unnoticed.

**17: `CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())`**

CFG, the settings: tools/readme_about.yaml, found by changing this file's `.py` to `.yaml`.

**18: `TPL = CFG['templates']`**

TPL, the Markdown templates, a part of CFG kept under a short name.

### `section` (line 21)

**21: `def section(sec):`**

`section` turns one entry of `sections:` in docs/about.yaml into Markdown text.

**22: `  """One section of about.yaml as Markdown: heading, paragraphs, numbered list, bullets, after-paragraphs."""`**

Its docstring lists the parts, in the order they are written.

**23: `  heading = setTmplt(TPL['heading'], {'text': sec['heading']})`**

The heading: template `## $text` with the section's heading, e.g. `## Goals`.

**24: `  paragraphs = [setTmplt(TPL['paragraph'], {'text': p}) for p in sec.get('paragraphs', [])]`**

Each paragraph, through template `$text` (unchanged now; the template is there so a paragraph format can be changed in YAML). `sec.get(key, [])` gives an empty list when the section has no such key, so every part is optional except the heading.

**25: `  numbered = [setTmplt(TPL['numbered'], {'n': n, 'text': t}) for n, t in enumerate(sec.get('numbered', []), 1)]`**

`enumerate(..., 1)` counts the items from 1, so the numbered list is `1. teaching`, `2. low power`.

**26: `  bullets = [setTmplt(TPL['bullet'], {'text': t}) for t in sec.get('bullets', [])]`**

Each bullet item gets `- ` in front.

**27: `  after = [setTmplt(TPL['paragraph'], {'text': p}) for p in sec.get('after', [])]`**

The paragraphs that come after the lists, through the same template as the first paragraphs.

**28: `  lists = ['\n'.join(items) for items in (numbered, bullets) if items]`**

Each list that is not empty becomes one block, its items on lines of their own (`\n` is a line break). Markdown needs list items on consecutive lines; the blocks themselves are separated by blank lines in line 30.

**29: `  parts = [heading] + paragraphs + lists + after`**

All blocks in the order they are written. `+` joins Python lists here, not text.

**30: `  return '\n\n'.join(parts)`**

The blocks joined with a blank line between them (`\n\n`), which Markdown needs between a heading, a paragraph and a list.

### `render` (line 33)

**33: `def render(about):`**

`render` makes the whole description from the loaded docs/about.yaml.

**34: `  """The whole description: every section, blank lines between them, inside the begin and end markers."""`**

Its docstring.

**35: `  sections = [section(sec) for sec in about['sections']]`**

Each section's text, in the order of the YAML file.

**36: `  body = '\n\n'.join(sections)`**

The sections joined by blank lines.

**37: `  return setTmplt(TPL['block'], {'begin': CFG['begin'], 'body': body, 'end': CFG['end']})`**

Template `block`, `$begin` blank line `$body` blank line `$end`: the description inside the two marker lines, so a later run finds it again.

### `splice` (line 40)

**40: `def splice(readme, block):`**

`splice` puts the new description into the README text in place of the old one.

**41: `  """readme with everything from the begin marker to the end marker replaced by block; None if a marker is missing."""`**

Its docstring. Everything between the markers is replaced, the markers included (the block brings its own).

**42: `  start = readme.find(CFG['begin'])`**

start: where the begin marker starts in the text (counted in characters from 0); -1 if it is not there.

**43: `  stop = readme.find(CFG['end'])`**

stop: where the end marker starts.

**44: `  if start < 0 or stop < start:`**

A missing marker, or an end marker before the begin marker: nothing can be replaced safely.

**45: `    return None`**

`None` tells `main` to stop with a message, and README.md is not touched.

**46: `  tail = stop + len(CFG['end'])`**

tail: the first character after the end marker: `stop` plus the length of `<!-- about:end -->` (18 characters).

**47: `  return setTmplt(TPL['splice'], {'head': readme[:start], 'block': block, 'tail': readme[tail:]})`**

Template `splice`, `${head}${block}${tail}`: the text before the begin marker, the new block, and the text after the end marker.

### `build` (line 50)

**50: `def build(value):`**

`build` is the whole calculation in one call: from the description and the README text to the new README text. It is what the example and the debugger run.

**51: `  """value = {'about': the description loaded from YAML, 'readme': the README text}; returns the new README text."""`**

Its docstring; the input is one dictionary, because `step_by_step` passes one value to the function it runs.

**52: `  block = render(value['about'])`**

block, the description inside its markers.

**53: `  new = splice(value['readme'], block)`**

new, the README text with the block in place, or `None` if a marker is missing.

**54: `  return new`**

Returns it.

### `show` (line 57)

**57: `def show(a):`**

`show` runs the example (`--example`), and with `--debug` the debugger.

**58: `  """--example: print every step of build() on the example; with --debug, then run it in the debugger."""`**

Its docstring.

**59: `  sys.path.insert(0, str(ROOT / 'carrysave' / 'lib'))`**

The helpers `show_example` and `debug` are in carrysave/lib/step_by_step.py; their folder is put first in Python's search path.

**60: `  import step_by_step as sbs`**

Loads them under the short name `sbs`.

**61: `  value = CFG['example']['value']`**

value, the example from tools/readme_about.yaml (`example: value:`), the same kind of dictionary `build` gets from `main`.

**62: `  print(build(value))`**

Prints the new README text the example gives.

**63: `  sbs.show_example(__file__, build, value, CFG, {}, {})`**

`show_example` runs `build(value)`, records every variable of `section`, `render` and `splice` at their ends, and prints those listed under `example: steps:` with their meanings.

**64: `  if a.debug:`**

Only with `--debug`.

**65: `    stops = [s for s in a.stops.split(',') if s]`**

The functions to stop in, from `--stops` (default `section,splice`, from `example: stops:`); empty names are dropped.

**66: `    sbs.debug(__file__, build, value, stops, CFG['texts']['debug_head'])`**

`debug` runs `build(value)` in Python's debugger, stopped at the start of `build` and at the first line of each stop function, after printing `debug_head`.

**67: `  return 0`**

Exit code 0.

### `main` (line 70)

**70: `def main(argv=None):`**

`main` reads the options and does the normal run. `argv=None` means the command line; a list can be given instead (from a test).

**71: `  ap = argparse.ArgumentParser()`**

The option reader.

**72: `  ap.add_argument('--check', action='store_true', help='only say whether README.md is up to date (exit 0 = yes)')`**

`--check`: only report.

**73: `  ap.add_argument('--example', action='store_true', help='print every step for a small made-up README')`**

`--example`: the made-up example.

**74: `  ap.add_argument('--debug', action='store_true', help='with --example: then step through it in the debugger')`**

`--debug`: with `--example`, the debugger too.

**75: `  ap.add_argument('--stops', default=','.join(CFG['example']['stops']), help='functions to stop in, comma-separated')`**

`--stops`: the stop functions, comma-separated.

**76: `  a = ap.parse_args(argv)`**

a holds the options, e.g. `a.check` is `True` when `--check` was given.

**77: `  if a.example:`**

With `--example`, nothing else is done.

**78: `    return show(a)`**

The exit code of `show` (0).

**79: `  about = yaml.safe_load((ROOT / CFG['about']).read_text())`**

about, docs/about.yaml (path from `about:` in tools/readme_about.yaml) loaded as Python lists and dictionaries.

**80: `  readme = ROOT / CFG['readme']`**

readme, the path of README.md.

**81: `  old = readme.read_text()`**

old, its present text.

**82: `  new = build({'about': about, 'readme': old})`**

new, the text it should have.

**83: `  msg = CFG['texts']`**

msg, the message templates (`texts:`).

**84: `  if new is None:`**

A marker is missing.

**85: `    print(setTmplt(msg['no_markers'], {'readme': CFG['readme'], 'begin': CFG['begin'], 'end': CFG['end']}))`**

Says which marker lines are needed, and stops.

**86: `    return 2`**

Exit code 2, different from "out of date" (1), so a script can tell the two apart.

**87: `  if new == old:`**

Nothing would change.

**88: `    print(setTmplt(msg['up_to_date'], {'readme': CFG['readme']}))`**

Says so, whatever the options.

**89: `    return 0`**

Exit code 0.

**90: `  if a.check:`**

Out of date, and only `--check` was asked for.

**91: `    print(setTmplt(msg['out_of_date'], {'readme': CFG['readme'], 'about': CFG['about']}))`**

Says what to run.

**92: `    return 1`**

Exit code 1.

**93: `  readme.write_text(new)`**

Writes the new text into README.md. Only the part between the markers differs from before.

**94: `  print(setTmplt(msg['written'], {'readme': CFG['readme'], 'about': CFG['about']}))`**

Says so.

**95: `  return 0`**

Exit code 0.

**98: `if __name__ == '__main__':`**

True when the file is run as a program, not imported.

**99: `  sys.exit(main())`**

Runs `main` and passes its return value to the shell as the exit code.
