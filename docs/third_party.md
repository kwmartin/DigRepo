# tools/third_party.py: the credits page, from the licence register

`tools/third_party.py` writes `licenses/THIRD_PARTY.md`, the page that credits the code, programs and packages of other people that
DigRepo includes or uses. Everything on the page comes from the licence register `licenses/requirements.yaml`, plus one count the
program makes itself (which symbols of Xschem's own library our schematics place), so the page never disagrees with the register.
All paths here are relative to the DigRepo root, `/home/Dropbox/IC_Design/DigRepo`.

The example used throughout: a made-up register with two third-party entries (PLY, and a banner line that is not to be credited),
one patch, one program and two Python packages, and two symbols placed 12 and 5 times in 3 schematics. It is in
`tools/third_party.yaml` under `example:`.

Contents

- [How to run it](#how-to-run-it)
- [1. The calculation in short](#1-the-calculation-in-short)
- [2. What every subroutine does](#2-what-every-subroutine-does)
- [3. Stepping through the example](#3-stepping-through-the-example)
- [4. Words](#4-words)
- [5. Line by line](#5-line-by-line)

The program is short and has one simple step (fill templates), so it has no separate sections per step.

## How to run it

From the DigRepo root:

| Command | What it does |
|---|---|
| `python3 tools/third_party.py` | rewrites licenses/THIRD_PARTY.md; prints `licenses/THIRD_PARTY.md written from licenses/requirements.yaml.` or `licenses/THIRD_PARTY.md is up to date.` |
| `python3 tools/third_party.py --check` | writes nothing; exit code 0 = up to date, 1 = the page must be rewritten |
| `python3 tools/third_party.py --example` | prints the example's page, then every step with its variables |
| `python3 tools/third_party.py --example --debug` | the same, then runs the example in Python's debugger |

To change the page: change the register (`licenses/requirements.yaml`), or the wording in `tools/third_party.yaml`, run the first
command, and commit. Never edit `licenses/THIRD_PARTY.md` by hand: the next run replaces it.

The five debugger commands needed first: `c` (go on to the next stop), `n` (next line), `p NAME` (print a variable), `r` (run to the
end of this function), `q` (quit).

## 1. The calculation in short

Inputs: the register, a YAML file with groups of entries; the groups used are `third_party` (code of others in DigRepo),
`xschem_patches` (our patches to Xschem), `tools` (programs each user installs) and `python_packages` (packages installed by pip).
Input: DigRepo's tracked schematics (`.sch`), for the symbol count. Output: licenses/THIRD_PARTY.md.

| Step | Where | What happens | The example |
|---|---|---|---|
| 1 | `count_symbols` | counts every line `C {devices/NAME.sym}` in the tracked schematics (a placement of a symbol of Xschem's own library), and the schematics that have one | not run for the example: its counts are given (ipin 12, opin 5, in 3 schematics) |
| 2 | `build` | keeps the `third_party` entries whose `actions` mention `THIRD_PARTY.md` (the register's mark for "credit this") | PLY kept; the banner line, whose actions are `[nothing]`, left out |
| 3 | `rows` | fills one template per entry: a block per third-party code entry, a table row per patch, program, package and symbol | one block (PLY), rows `\| Xschem \| GPL-2.0-or-later \|`, `\| numpy \| BSD-3-Clause \|`, ... |
| 4 | `build` | fills the page template with the five parts and the number of schematics | the page printed by `--example` (section 3) |
| 5 | `main` | writes the page only if it changed and `--check` was not given | — |

Why the marker `THIRD_PARTY.md` in `actions`, and not every `third_party` entry: that group of the register also holds things that are
not credits (the old GPL symbols, Xschem's banner line, the model binary, Cython's generated files); the register's authors already wrote
"record in licenses/THIRD_PARTY.md" under exactly the entries to credit. Why count the symbols at each run rather than keep the numbers in
the register: they change whenever a schematic changes, and a count written by hand goes stale (the register's Xschem entry still says
1300 schematics; the program finds 1241 on 2026-12-19).

## 2. What every subroutine does

### `count_symbols` (line 22)

Lists the schematics git tracks in DigRepo (`git ls-files -z '*.sch'`), reads each, and finds every line that places a symbol of
Xschem's own library, with the pattern `symbol_pattern` of tools/third_party.yaml. Returns a dictionary: `symbols`, a list of
`{name, count}` from the most placed down, and `files`, how many schematics place at least one. It is separate from `build` so that the
example can give its own counts without reading files. Used by `main`.

### `rows` (line 37)

Fills one template per entry and joins the results with `sep` (a line break by default; two for the code blocks, so they are separated
by a blank line). Each entry's values start from `''` for every field the template uses, then the entry's own values replace them, so an
entry that lacks a field (a holder, say) gives an empty place instead of an error. Used by `build` five times.

### `build` (line 46)

The whole page from `value`: picks the credited `third_party` entries (step 2), makes the five parts with `rows`, and fills the page
template `templates: page` of tools/third_party.yaml with them. Used by `main` and, on the example, by `show`.

### `show` (line 63)

`--example`: prints the example's page, then every step with its variables (`show_example` of `carrysave/lib/step_by_step.py`, explained
in CarrySave's `docs/step_by_step.md`), and with `--debug` runs the example again in the debugger (`debug`, same file).

### `main` (line 76)

Reads the options; with `--example` hands over to `show`. Otherwise reads the register, counts the symbols, builds the page, and compares
it with the page on disk: the same, it says so; different with `--check`, it says so and returns 1; different without `--check`, it
writes the page.

## 3. Stepping through the example

Start it with `python3 tools/third_party.py --example --debug`. The debugger stops first at the start of `build` (line 46). (If your
`~/.pdbrc` loads `ipdb`, a line `ModuleNotFoundError: No module named 'ipdb'` may appear first; it does no harm.)

| Where you are | Type | You should see |
|---|---|---|
| line 48 | `n` six times | line 51, the test for the second entry (the banner line) |
| line 51 | `p credited[0]['what']` | `'PLY (Python Lex-Yacc)'` (the first entry was kept) |
| line 51 | `c` | stopped at line 39 of `rows`, its first call (the code blocks) |
| line 39 | `n` three times, then `p values['licence']` | `'BSD-3-Clause'` |
| line 42 | `r`, then `p __return__` | `'### PLY (Python Lex-Yacc)\n\n- Files: ...'`, the code block |
| end of `rows` | `c` three times | `rows` again, for the patches, the programs, then the packages |
| line 39 | `r`, then `p __return__` | `'\| numpy \| BSD-3-Clause \|\n\| PyYAML \| MIT \|'` |
| anywhere | `q` | the debugger ends |

The program's printed example (`--example`):

<!-- output: --example -->
```
# Third-party software and credits

This file is written by `tools/third_party.py` from the licence register `licenses/requirements.yaml`: do not edit it by
hand. DigRepo's own work is under Apache-2.0, and `std28_lib/` under LPPL-1.3c with required renaming (`LICENSE`,
`REUSE.toml`). The full licence texts are in `LICENSES/`.

## Third-party code included in DigRepo

These files are not ours. They keep their authors' copyright and licence.

### PLY (Python Lex-Yacc)

- Files: `verilogparse/ply/`
- Copyright: David M. Beazley, 2001-2022
- Licence: BSD-3-Clause (full text in `LICENSES/`)

## Our changes to Xschem

Patches to Xschem's own source code. Because they change GPL code, they are under the GPL.

| Files | What | Licence |
|---|---|---|
| `verilogparse/xschem_patches/*.patch` | our patches to xschem | GPL-2.0-or-later |

## Programs DigRepo uses but does not include

Each user installs these separately; DigRepo runs them as separate programs and does not copy their code.

| Program | Licence |
|---|---|
| Xschem | GPL-2.0-or-later |

## Python packages installed with pip

Listed in `requirements.txt` and installed from PyPI by each user; none is copied into DigRepo.

| Package | Licence |
|---|---|
| numpy | BSD-3-Clause |
| PyYAML | MIT |

## Symbols of Xschem's own library named in our schematics

3 of our schematics place symbols from Xschem's own library (`devices/`). These symbols are not copied into
DigRepo: Xschem finds them in each user's own Xschem installation (`xschem/xschemrc.tmpl` adds
`${XSCHEM_SHAREDIR}/xschem_library/devices` to the library path).

| Symbol | Placements |
|---|---|
| `devices/ipin.sym` | 12 |
| `devices/opin.sym` | 5 |


The steps of the example (above: the page it gives). The names are the program's variables;
compare them in the debugger (--example --debug).

rows (line 37): one table row per register entry

    values = {'what': 'PLY (Python Lex-Yacc)', 'where': 'verilogparse/ply/', 'holder': 'David M. Beazley, 2001-2022', 'licence': 'BSD-3-Clause', 'actions': ['record in licenses/THIRD_PARTY.md']}   the entry's fields, '' where the entry lacks one
    filled = ['### PLY (Python Lex-Yacc)\n\n- Files: `verilogparse/ply/`\n- Copyright: David M. Beazley, 2001-2022\n- Licence: BSD-3-Clause (full text in `LICENSES/`)']   the filled template of each entry

build (line 46): the whole page

  credited = [{'what': 'PLY (Python Lex-Yacc)', 'where': 'verilogparse/ply/', 'holder': 'David M. Beazley, 2001-2022', 'licence': 'BSD-3-Clause', 'actions': ['record in licenses/THIRD_PARTY.md']}]   the third-party entries whose actions name THIRD_PARTY.md
      code = ### PLY (Python Lex-Yacc)

- Files: `verilogparse/ply/`
- Copyright: David M. Beazley, 2001-2022
- Licence: BSD-3-Clause (full text in `LICENSES/`)   one block per credited entry, blank lines between
   patches = | `verilogparse/xschem_patches/*.patch` | our patches to xschem | GPL-2.0-or-later |   the rows of the patches table
     tools = | Xschem | GPL-2.0-or-later |   the rows of the programs table
  packages = | numpy | BSD-3-Clause |
| PyYAML | MIT |   the rows of the Python packages table
   symbols = | `devices/ipin.sym` | 12 |
| `devices/opin.sym` | 5 |   the rows of the symbols table
     parts = {'code': '### PLY (Python Lex-Yacc)\n\n- Files: `verilogparse/ply/`\n- Copyright: David M. Beazley, 2001-2022\n- Licence: BSD-3-Clause (full text in `LICENSES/`)', 'patches': '| `verilogparse/xschem_patches/*.patch` | our patches to xschem | GPL-2.0-or-later |', 'tools': '| Xschem | GPL-2.0-or-later |', 'packages': '| numpy | BSD-3-Clause |\n| PyYAML | MIT |', 'symbols': '| `devices/ipin.sym` | 12 |\n| `devices/opin.sym` | 5 |', 'files': 3}   what the page template is filled with
```

## 4. Words

| Word | Meaning here |
|---|---|
| register | `licenses/requirements.yaml`: one entry per component whose copyright or licence matters for releasing DigRepo |
| entry | one item of the register, a YAML mapping with keys such as `what`, `where`, `holder`, `licence`, `actions` |
| credit | naming the author and licence of something we include or use; required by most licences for included code |
| placement | one line `C {...}` in a schematic: one use of a symbol |
| template | a text with `$name` places, filled by `setTmplt` (Python's `string.Template`) |
| YAML | the text format of the register and the settings, read with `yaml.safe_load` |
| `Counter` | a Python dictionary that counts; `most_common()` gives its items from the largest count down |
| `dict.fromkeys(fields, '')` | a dictionary with every name of `fields` set to `''` |
| `a \| b` (two dictionaries) | a new dictionary with the items of `a`, replaced or added by those of `b` |
| exit code | the number a program returns to the shell: 0 = success here; `echo $?` shows it |
| docstring | the text in triple quotes at the start of a file or function, describing it |

## 5. Line by line

**1: `#!/usr/bin/env python3`**

The "shebang" line: if the file is run directly as a command, the system runs it with `python3`.

**2: `"""Writes licenses/THIRD_PARTY.md (the credits) from the licence register licenses/requirements.yaml.`**

Start of the docstring, the program's own description in triple quotes. Its first line says what the program does.

**4: `    python3 tools/third_party.py                    (DigRepo root) rewrite licenses/THIRD_PARTY.md`**

How to run it normally, from the DigRepo root.

**5: `    python3 tools/third_party.py --check            only say whether it is up to date (exit 0 = yes, 1 = no)`**

With `--check` nothing is written; the exit code says whether the page is up to date.

**6: `    python3 tools/third_party.py --example          print every step for the small example of tools/third_party.yaml`**

With `--example` the program works on the small made-up register in tools/third_party.yaml and prints every step.

**7: `    python3 tools/third_party.py --example --debug  then step through that example in Python's debugger`**

With `--debug` as well, the example then runs again in Python's debugger.

**9: `Templates, texts and the example: tools/third_party.yaml. Explained: docs/third_party.md."""`**

Where the texts are, and where the program is explained (this document). The docstring ends here.

**10: `import argparse, re, subprocess, sys`**

`argparse` reads the command-line options; `re` finds the symbol placements with a pattern; `subprocess` runs `git ls-files`; `sys` gives
`sys.exit` and `sys.path`.

**11: `from collections import Counter`**

`Counter` counts the placements of each symbol.

**12: `from pathlib import Path`**

`Path` is a file path that can be joined with `/` and read with `read_text()`.

**13: `from string import Template`**

`Template` fills `$name` places in a text (the designer's rule for generated text).

**14: `import yaml`**

`yaml` reads the YAML files.

**16: `ROOT = Path(__file__).resolve().parent.parent`**

ROOT, the DigRepo folder: this file's full path, then two folders up (tools/ → DigRepo).

**17: `setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)`**

`setTmplt(text, dictionary)` fills every `$name` of the text from the dictionary; a missing name is an error, so no place is left empty
unnoticed.

**18: `CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())`**

CFG, the settings: tools/third_party.yaml, found by changing this file's `.py` to `.yaml`.

**19: `TPL = CFG['templates']`**

TPL, the Markdown templates, a part of CFG kept under a short name.

### `count_symbols` (line 22)

**22: `def count_symbols():`**

Counts the placements of Xschem's library symbols in DigRepo's schematics.

**23: `  """How often each symbol of xschem's own library (devices/...) is placed in DigRepo's tracked schematics, and in how many."""`**

Its docstring.

**24: `  listed = subprocess.run(['git', 'ls-files', '-z', '*.sch'], cwd=ROOT, capture_output=True, text=True, check=True)`**

Asks git for the tracked schematics, run in the DigRepo folder. `-z` separates the names with a zero character, which cannot occur in a
file name; `check=True` stops the program if git fails, rather than counting nothing.

**25: `  placed = Counter()`**

placed, the count per symbol name, empty at first.

**26: `  files = 0`**

files, the number of schematics with at least one placement.

**27: `  for rel in listed.stdout.split('\0'):`**

For each name git printed (rel, a path relative to ROOT).

**28: `    if not rel:`**

The output ends with a zero character, so the last piece is empty ...

**29: `      continue`**

... and is skipped.

**30: `    found = re.findall(CFG['symbol_pattern'], (ROOT / rel).read_text(errors='replace'), re.M)`**

found, the symbol names placed in this schematic, one per placement: the pattern `^C \{devices/([^}]+)\.sym\}` matches a line starting
`C {devices/` and keeps the name between `devices/` and `.sym`. `re.M` makes `^` match at the start of every line.
`errors='replace'` keeps an odd byte from stopping the run.

**31: `    placed.update(found)`**

Adds this schematic's placements to the counts.

**32: `    files += bool(found)`**

Adds 1 if this schematic placed any (a non-empty list is true, and `True` counts as 1).

**33: `  symbols = [{'name': name, 'count': count} for name, count in placed.most_common()]`**

symbols, the counts as a list of `{name, count}`, most placed first: the form `rows` fills the symbol template from.

**34: `  return {'symbols': symbols, 'files': files}`**

The two results, with the key names `build` expects in its `value`.

### `rows` (line 37)

**37: `def rows(entries, tmpl, fields, sep='\n'):`**

Fills a template once per entry; `sep` is what goes between the results.

**38: `  """One filled template per entry, joined by sep; fields = the entry's keys the template uses ('' where missing)."""`**

Its docstring.

**39: `  filled = []`**

filled, the filled templates, empty at first.

**40: `  for e in entries:`**

For each entry (e, a dictionary from the register).

**41: `    values = dict.fromkeys(fields, '') | e`**

values: every field the template uses set to `''`, then replaced by the entry's own values. In the example's PLY entry every field is
present, and `values['licence']` is `'BSD-3-Clause'`; the extra key `actions` does no harm.

**42: `    filled.append(setTmplt(tmpl, values))`**

Fills the template and keeps the result.

**43: `  return sep.join(filled)`**

The results joined by `sep`: one row per line for a table, a blank line between code blocks.

### `build` (line 46)

**46: `def build(value):`**

Makes the whole page from `value`.

**47: `  """value = {'register': the register, 'symbols': [{name, count}], 'files': schematics}; returns THIRD_PARTY.md."""`**

Its docstring: what `value` holds.

**48: `  reg = value['register']`**

reg, the register (or, for `--example`, the example's small register).

**49: `  credited = []`**

credited, the third-party entries to credit, empty at first.

**50: `  for e in reg['third_party']:`**

For each entry of the register's `third_party` group.

**51: `    if CFG['credit_marker'] in str(e.get('actions', '')):`**

If its `actions` mention `THIRD_PARTY.md` (`credit_marker` in tools/third_party.yaml). `str()` turns the list of actions into one text to
search; an entry without actions gives `''` and is not credited.

**52: `      credited.append(e)`**

Keeps it.

**53: `  code = rows(credited, TPL['code_entry'], ('what', 'where', 'holder', 'licence'), '\n\n')`**

code, one block per credited entry (a heading, then the files, copyright and licence), with a blank line between blocks.

**54: `  patches = rows(reg['xschem_patches'], TPL['patch_row'], ('what', 'where', 'licence'))`**

patches, one table row per patch entry.

**55: `  tools = rows(reg['tools'], TPL['name_row'], ('name', 'licence'))`**

tools, one table row per program: name and licence.

**56: `  packages = rows(reg['python_packages'], TPL['name_row'], ('name', 'licence'))`**

packages, one table row per Python package, with the same template.

**57: `  symbols = rows(value['symbols'], TPL['symbol_row'], ('name', 'count'))`**

symbols, one table row per Xschem library symbol and its number of placements.

**58: `  parts = {'code': code, 'patches': patches, 'tools': tools, 'packages': packages, 'symbols': symbols,`**

parts, what the page template is filled with ...

**59: `           'files': value['files']}`**

... and the number of schematics that place Xschem library symbols.

**60: `  return setTmplt(TPL['page'], parts)`**

The page: the template `page` of tools/third_party.yaml, filled.

### `show` (line 63)

**63: `def show(a):`**

`--example`; `a` holds the options.

**64: `  """--example: print every step of build() on the example; with --debug, then run it in the debugger."""`**

Its docstring.

**65: `  sys.path.insert(0, str(ROOT / 'carrysave' / 'lib'))`**

Lets Python find `step_by_step.py` in DigRepo's copy of CarrySave's `lib/`.

**66: `  import step_by_step as sbs`**

The shared routines that print the steps and start the debugger.

**67: `  value = CFG['example']['value']`**

value, the example: the small register, symbol counts and schematic count of tools/third_party.yaml.

**68: `  print(build(value))`**

Prints the page the example gives.

**69: `  sbs.show_example(__file__, build, value, CFG, {}, {})`**

Runs `build` on the example again, recording the variables named under `example: steps:` in tools/third_party.yaml, and prints them.

**70: `  if a.debug:`**

With `--debug` ...

**71: `    stops = [s for s in a.stops.split(',') if s]`**

... stops, the functions to stop in (`--stops`, by default `rows`) ...

**72: `    sbs.debug(__file__, build, value, stops, CFG['texts']['debug_head'])`**

... and runs `build` on the example in the debugger, stopping at its start and at each of `stops`.

**73: `  return 0`**

Exit code 0.

### `main` (line 76)

**76: `def main(argv=None):`**

The program; `argv` lets a test pass options instead of the command line.

**77: `  ap = argparse.ArgumentParser()`**

The reader of the options.

**78: `  ap.add_argument('--check', action='store_true', help='only say whether THIRD_PARTY.md is up to date (exit 0 = yes)')`**

`--check`: compare only.

**79: `  ap.add_argument('--example', action='store_true', help='print every step for a small made-up register')`**

`--example`: work on the example.

**80: `  ap.add_argument('--debug', action='store_true', help='with --example: then step through it in the debugger')`**

`--debug`: with `--example`, also run the debugger.

**81: `  ap.add_argument('--stops', default=','.join(CFG['example']['stops']), help='functions to stop in, comma-separated')`**

`--stops`: where the debugger stops; the default comes from `example: stops:` in tools/third_party.yaml.

**82: `  a = ap.parse_args(argv)`**

a, the options given.

**83: `  if a.example:`**

With `--example` ...

**84: `    return show(a)`**

... only the example is run.

**85: `  register = yaml.safe_load((ROOT / CFG['register']).read_text())`**

register, licenses/requirements.yaml read into Python lists and dictionaries.

**86: `  value = {'register': register, **count_symbols()}`**

value, the register and the two counts (`**` adds the keys `symbols` and `files` from count_symbols's result).

**87: `  new = build(value)`**

new, the page.

**88: `  out = ROOT / CFG['output']`**

out, the page's path, licenses/THIRD_PARTY.md.

**89: `  old = out.read_text() if out.exists() else ''`**

old, the page on disk, or `''` the first time.

**90: `  msg = CFG['texts']`**

msg, the messages of tools/third_party.yaml.

**91: `  names = {'output': CFG['output'], 'register': CFG['register']}`**

names, the two file names the messages name.

**92: `  if new == old:`**

If nothing changed ...

**93: `    print(setTmplt(msg['up_to_date'], names))`**

... says so ...

**94: `    return 0`**

... with exit code 0.

**95: `  if a.check:`**

Changed, and `--check` given ...

**96: `    print(setTmplt(msg['out_of_date'], names))`**

... says the page must be rewritten ...

**97: `    return 1`**

... with exit code 1, and writes nothing.

**98: `  out.write_text(new)`**

Otherwise writes the new page ...

**99: `  print(setTmplt(msg['written'], names))`**

... and says so.

**100: `  return 0`**

Exit code 0.

**103: `if __name__ == '__main__':`**

True when the file is run as a program (not imported) ...

**104: `  sys.exit(main())`**

... then runs `main` and returns its exit code to the shell.
