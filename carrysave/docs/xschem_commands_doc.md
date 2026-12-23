# Regenerating the xschem command list: `tools/xschem_commands_doc.py`

`tools/xschem_commands_doc.py` writes `docs/xschem_commands.md`, the list of xschem's Tcl commands with our verdict on each (designer,
2026-12-20: "I want it regenerated when xschem is updated"). The commands and their descriptions come from xschem's manual as installed
with xschem, `/usr/local/share/doc/xschem/xschem_man/developer_info.html`; the groups, verdicts and notes, and every other text of the
document, come from `tools/xschem_commands_doc.yaml`. The example throughout is the command `select_inside`.

Contents: [How to run it](#how-to-run-it-and-how-to-step-through-it-in-the-debugger) · [1. In short](#1-in-short) ·
[2. What every subroutine does](#2-what-every-subroutine-does) · [3. After an xschem update](#3-after-an-xschem-update) ·
[4. The YAML file](#4-the-yaml-file) · [5. Stepping through the example](#5-stepping-through-the-example-in-the-debugger) ·
[6. Words](#6-words) · [7. Line by line](#7-line-by-line)

## How to run it, and how to step through it in the debugger

From `/home/Dropbox/programming/Python/CarrySave` (`vy` = the project's Python, `/home/Dropbox/programming/Python/lib/venv312/bin/python3`):

| Command | What it does |
|---|---|
| `vy tools/xschem_commands_doc.py` | writes `docs/xschem_commands.md`; prints the counts, any command new in the manual or dropped from it, and a reminder if xschem is newer than the verdicts |
| `vy tools/xschem_commands_doc.py --check` | only compares the installed xschem (`xschem --version`) with `classified_for` in the YAML; exit status 0 if they match, 1 if not |
| `vy tools/xschem_commands_doc.py --example` | the example, step by step, with the program's own values |
| `vy tools/xschem_commands_doc.py --debug` | the same, then Python's debugger, stopped in `run` and at `extract`, `classify` |

In the debugger: `c` goes on to the next stop, `n` runs one line, `unt N` runs on to line N, `p NAME` prints a variable, `q` quits.

## 1. In short

| Step | What happens | The example |
|---|---|---|
| 1 | Read the manual's command reference: every `<li><kbd>syntax</kbd></li><pre>description</pre>` after the anchor `id="cmdref"` (`extract`) | 227 commands, the first `abort_operation` |
| 2 | Give each command its group, verdict and note from the YAML; a command the YAML lacks becomes "not yet classified", verdict `?` (`classify`) | `select_inside`: group Selecting, verdict L (live) |
| 3 | Write the document: the head (sections 1-4), one table per group, the tail (sections 6-7), all from the YAML's templates (`write`) | 227 commands: use 9, check 24, live 16, maybe 55, no 123 |

Why the manual is read from the installed copy and not from the web page: it is the version we actually run, it needs no network, and
an xschem update brings its own copy, so regenerating after an update picks up exactly the new version's commands.

## 2. What every subroutine does

| Subroutine | Takes | Gives | What it does |
|---|---|---|---|
| `extract` (line 19) | the manual's path | [(syntax, description lines)] | the commands of the command reference, in the manual's order |
| `classify` (line 35) | the commands | {name: (group, verdict, note)}, new, gone | the YAML's verdict for each; names new in the manual and gone from it |
| `first_sentence` (line 50) | description lines | text | the first sentence, cut to 150 characters, for the table |
| `cell` (line 58) | text | text | `|` escaped, so text fits in a Markdown table cell |
| `version` (line 63) | | text | the installed xschem's version (`XSCHEM V3.4.8RC`) |
| `write` (line 69) | commands, classes, version | the counts | writes `docs/xschem_commands.md` |
| `run` (line 90) | a command name | group, verdict | the example: read and classify, nothing written |
| `main` (line 98) | the command line | | the ways to run it |

## 3. After an xschem update

1. Run `vy tools/xschem_commands_doc.py --check`. It says whether the installed xschem is the version the verdicts were made for.
2. If not, run `vy tools/xschem_commands_doc.py`. It writes the document and names every command new in the manual (listed in the
   document under "Not yet classified", verdict `?`) and every command dropped from it.
3. Give each new command a group, a verdict and a note in `tools/xschem_commands_doc.yaml`; delete dropped ones; set `classified_for` to
   the new version (the first line of `xschem --version`).
4. Read sections 2 and 4 of `docs/xschem_commands.md` (the measured ways of calling xschem, the selection tests): they are text in the
   YAML (`texts: head`) and were measured on 3.4.8RC; try them again if the update changes how xschem is called.
5. Run the program again and commit the YAML and the document.

## 4. The YAML file

`tools/xschem_commands_doc.yaml` holds:

| Key | What it is |
|---|---|
| `manual`, `manual_url` | the installed manual, and the same page on the web |
| `start` | the anchor where the command reference starts (`id="cmdref"`) |
| `doc` | the document written, `docs/xschem_commands.md` |
| `classified_for` | the xschem version the verdicts were made for (`XSCHEM V3.4.8RC`) |
| `max_what` | the longest first sentence shown in a table (150 characters) |
| `unclassified` | the heading for commands without a verdict |
| `verdicts` | the letters and their words: U use, C check, L live, M maybe, N no, ? not yet classified |
| `groups` | each group's heading and its commands, each `[verdict, note]` |
| `example` | the example command and the debugger's stops |
| `texts` | the templates: `head` (sections 1-4 of the document), `tail` (sections 6-7), the table heading and row, the messages |

The templates are `string.Template`: `$n`, `$counts`, `$version`, `$manual`, `$date` are filled in; a literal `$` is written `$$` (the
Tcl snippets in section 2, `puts "ERR $$r"`).

## 5. Stepping through the example in the debugger

`vy tools/xschem_commands_doc.py --debug` stops in `run` at line 92.

| Where | Type | You see |
|---|---|---|
| `run`, line 92 | `c` | stops in `extract`, line 22 |
| `extract`, line 22 | `unt 30` | line 30: every command read |
| `extract`, line 30 | `p len(found), found[0][0]` | `(227, '       abort_operation')`: the syntax as in the HTML, with its leading spaces |
| | `p entries[0]` | `('abort_operation', ['Resets UI state, unselect all and abort any pending operation'])`: cleaned |
| | `c` | stops in `classify`, line 38 |
| `classify`, line 38 | `unt 46` | line 46 |
| `classify`, line 46 | `p len(known), len(names), new, gone` | `(227, 227, [], [])`: every command classified, none new, none gone |
| | `p result["select_inside"]` | `('Selecting', 'L', 'select everything wholly inside a rectangle (section 4)')` |
| | `c` | the end |

The program's printed example:

<!-- output: --example -->
```
The command list of /usr/local/share/doc/xschem/xschem_man/developer_info.html, step by step:

extract (line 19): the commands of the manual
   n_found =          227   commands found
     first = abort_operation   the first command's syntax

classify (line 35): each command with its group and verdict
  n_classified =          227   commands with a verdict
       new =           []   commands of the manual not in the YAML
      gone =           []   commands of the YAML no longer in the manual

select_inside: group Selecting, verdict L
```

## 6. Words

| Word | Meaning here |
|---|---|
| xschem command | a Tcl command starting with `xschem`; `docs/xschem_commands.md` lists them |
| manual | xschem's HTML documentation, installed in `/usr/local/share/doc/xschem/xschem_man/` |
| command reference | the part of `developer_info.html` that lists the commands, after the anchor `id="cmdref"` |
| verdict | our decision on a command: use, check, live, maybe, no (meanings in `docs/xschem_commands.md` section 1) |
| classified | given a group, a verdict and a note in the YAML |
| HTML entity | a character written as a name in HTML, such as `&lt;` for `<` |

## 7. Line by line

Every line that is not blank, with what it does.

### 7.1 Description at the top of the file

**1: `"""Writes docs/xschem_commands.md: every Tcl command of xschem's installed manual, with the group, verdict and note of`**

The description: what the program writes, from what,

**2: `tools/xschem_commands_doc.yaml. Run after every xschem update: a command new in the manual is listed as not yet classified (verdict ?) and`**

when to run it (after every xschem update) and what it says about commands added to or dropped from the manual,

**3: `named on the screen, one gone from it too. --check: only says whether the installed xschem is the version the verdicts were made for.`**

what `--check` does,

**4: `Run from the CarrySave root: vy tools/xschem_commands_doc.py. Explained in docs/xschem_commands_doc.md."""`**

and how to run it; this document.

### 7.2 Imports and settings

**5: `import argparse, collections, html, re, subprocess, sys, time`**

Standard modules: the command line, counting, HTML entities, regular expressions, running `xschem --version`, the module search path, the date.

**6: `from pathlib import Path`**

File paths.

**7: `from string import Template`**

`string.Template`, for the texts of the YAML file.

**9: `import yaml`**

YAML: the settings, verdicts and texts.

**11: `sys.path.insert(0, str(Path.cwd() / 'lib'))`**

The project's `lib/` folder is searched for modules.

**12: `import step_by_step as sbs`**

`step_by_step`: the printed example and the debugger.

**14: `CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())`**

The settings, verdicts and texts, from `tools/xschem_commands_doc.yaml` beside the program.

**15: `setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)`**

`setTmplt`: fills a template's `$name` from a dictionary.

**16: `T = CFG['texts']`**

The texts.

### 7.3 Reading and classifying

#### `extract` (line 19)

**19: `def extract(manual):`**

Reads the commands from the manual.

**20: `    """The commands of the manual's command reference, in its order: [(syntax, [description lines])]. Each is an HTML list item`**

Its description: syntax and description lines, in the manual's order;

**21: `    <li><kbd>syntax</kbd></li> followed by <pre>description</pre>, after the anchor id="cmdref"."""`**

how each command looks in the HTML.

**22: `    text = Path(manual).read_text(errors='replace')`**

The manual's HTML, as text (a stray byte is replaced, not an error).

**23: `    text = text[text.index(CFG['start']):]`**

Only what follows the anchor `id="cmdref"` (`start`): the command reference. Before it, the file-format section also uses `<li><kbd>`.

**24: `    found = re.findall(r'<li><kbd>([^<]*)</kbd></li><pre>(.*?)</pre>', text, re.S)`**

Every `<li><kbd>syntax</kbd></li><pre>description</pre>`: the syntax may hold no tag (`[^<]*`), the description runs to the first `</pre>`.

**25: `    entries = []`**

The commands found.

**26: `    for syntax, body in found:`**

For each:

**27: `        plain = html.unescape(re.sub(r'<[^>]+>', '', body))`**

the description without tags (some contain `<kbd>`), with HTML entities (`&lt;`) turned back into characters;

**28: `        lines = [line.strip() for line in plain.splitlines() if line.strip()]`**

its lines, without leading and trailing spaces, empty ones dropped;

**29: `        entries.append((html.unescape(syntax).strip(), lines))`**

kept with the syntax, cleaned the same way.

**30: `    n_found = len(entries)`**

How many were found (227 for xschem 3.4.8RC), for the example;

**31: `    first = entries[0][0] if entries else None`**

the first one's syntax, for the example.

**32: `    return entries`**

The commands.

#### `classify` (line 35)

**35: `def classify(entries):`**

Gives each command its group and verdict.

**36: `    """Each command with its group and (verdict, note) from the YAML: {name: (group, verdict, note)}; a command the YAML lacks gets the`**

Its description: from the YAML's `groups`; a command the YAML lacks is

**37: `    group 'unclassified' and verdict '?'. Also the names new in the manual and those gone from it."""`**

unclassified, verdict `?`; also the names new in the manual and gone from it.

**38: `    known = {}`**

Every classified command:

**39: `    for group in CFG['groups']:`**

for each group of the YAML,

**40: `        for name, (verdict, note) in group['commands'].items():`**

each command with its verdict and note:

**41: `            known[name] = (group['name'], verdict, note)`**

kept with the group's name.

**42: `    names = [syntax.split()[0] for syntax, _ in entries]`**

The names in the manual: the first word of each syntax.

**43: `    new = [n for n in names if n not in known]`**

In the manual but not in the YAML: new in this xschem version.

**44: `    gone = [n for n in known if n not in names]`**

In the YAML but not in the manual: dropped from xschem.

**45: `    result = {n: known.get(n, (CFG['unclassified'], '?', '')) for n in names}`**

Each command of the manual with its group, verdict and note; a new one as unclassified with verdict `?`.

**46: `    n_classified = len(names) - len(new)`**

How many have a verdict, for the example.

**47: `    return result, new, gone`**

The three results.

### 7.4 Writing

#### `first_sentence` (line 50)

**50: `def first_sentence(lines):`**

The first sentence of a command's description, for the table.

**51: `    """The manual's first sentence of a command, cut to max_what characters at a word."""`**

Its description.

**52: `    what = ' '.join(lines)`**

The description lines joined into one text;

**53: `    what = re.split(r'(?<=[a-z0-9)])\. ', what)[0]`**

up to the first full stop that ends a sentence (a period after a letter, digit or bracket, followed by a space);

**54: `    if len(what) > CFG['max_what']: what = what[:CFG['max_what'] - 3].rsplit(' ', 1)[0] + ' ...'`**

cut at a word to `max_what` (150) characters, with ` ...`, so the table stays readable.

**55: `    return what`**

The sentence.

#### `cell` (line 58)

**58: `def cell(text):`**

Makes text safe in a Markdown table.

**59: `    """Text safe in a Markdown table cell: | escaped."""`**

Its description.

**60: `    return text.replace('|', '\\|')`**

A `|` would end the cell, so it is escaped (`select instance|wire|text`).

#### `version` (line 63)

**63: `def version():`**

The installed xschem's version.

**64: `    """The installed xschem's version, the first line of xschem --version (XSCHEM V3.4.8RC)."""`**

Its description.

**65: `    out = subprocess.run(['xschem', '--version'], capture_output=True, text=True, timeout=30).stdout`**

`xschem --version`; its output.

**66: `    return out.splitlines()[0].strip() if out else 'unknown'`**

Its first line (`XSCHEM V3.4.8RC`), or `unknown`.

#### `write` (line 69)

**69: `def write(entries, classes, now):`**

Writes the document.

**70: `    """The document: the head, one table per group in the YAML's order (then the unclassified ones), the tail; returns the counts."""`**

Its description.

**71: `    counts = collections.Counter(v for _, v, _ in classes.values())`**

How many commands have each verdict.

**72: `    order = [g['name'] for g in CFG['groups']] + [CFG['unclassified']]`**

The order of the tables: the YAML's groups, then the unclassified ones.

**73: `    rows = {g: [] for g in order}`**

The rows of each table.

**74: `    for syntax, lines in entries:`**

For each command, in the manual's order:

**75: `        group, verdict, note = classes[syntax.split()[0]]`**

its group, verdict and note;

**76: `        rows[group].append(setTmplt(T['row'], dict(syntax=cell(syntax), what=cell(first_sentence(lines)),`**

its row: the syntax, the first sentence,

**77: `                                                   verdict=CFG['verdicts'][verdict], note=cell(note))))`**

the verdict's word (`use`, `check`, ...) and the note.

**78: `    tables = []`**

The tables.

**79: `    for group in order:`**

For each group:

**80: `        if not rows[group]: continue`**

none of its commands in this manual: no table (normally the unclassified group);

**81: `        head = setTmplt(T['table_head'], dict(k=len(tables) + 1, group=group, n=len(rows[group])))`**

its heading, numbered 5.1, 5.2, ... in order, with the number of commands;

**82: `        tables.append(head + '\n'.join(rows[group]) + '\n')`**

the heading and the rows.

**83: `    shown = ', '.join(f'{CFG["verdicts"][v]} {counts[v]}' for v in CFG['verdicts'] if counts[v])`**

The counts in words: `use 9, check 24, live 16, maybe 55, no 123`, only verdicts that occur.

**84: `    fill = dict(n=len(entries), counts=shown, version=now, manual=CFG['manual'], date=time.strftime('%Y-%m-%d'))`**

The values for the head and tail templates: number of commands, counts, xschem version, the manual's path, today's date.

**85: `    text = setTmplt(T['head'], fill) + '\n' + '\n'.join(tables) + setTmplt(T['tail'], fill)`**

The document: the head (sections 1 to 4), a blank line, the tables (section 5), the tail (sections 6 and 7).

**86: `    Path(CFG['doc']).write_text(text)`**

Written to `docs/xschem_commands.md`.

**87: `    return shown`**

The counts, for the screen.

### 7.5 The example

#### `run` (line 90)

**90: `def run(command):`**

The example: what the program does, without writing.

**91: `    """The example: the manual read and classified, and one command's group and verdict; nothing written."""`**

Its description.

**92: `    entries = extract(CFG['manual'])`**

The commands of the manual (`extract`);

**93: `    classes, new, gone = classify(entries)`**

classified (`classify`);

**94: `    group, verdict, note = classes[command]`**

the example command's group, verdict and note;

**95: `    return group, verdict`**

the group and verdict.

### 7.6 The program

#### `main` (line 98)

**98: `def main():`**

The program.

**99: `    """No option: write the document. --check: compare the installed version with classified_for. --example / --debug: the example."""`**

Its description: the ways to run it.

**100: `    ap = argparse.ArgumentParser(description="xschem's Tcl commands with our verdicts: docs/xschem_commands_doc.md")`**

The command line;

**101: `    ap.add_argument('--check', action='store_true', help='only say whether xschem is the version the verdicts were made for (exit 1 if not)')`**

`--check`: only compare versions;

**102: `    ap.add_argument('--example', action='store_true', help="print the steps for the YAML's example command")`**

`--example`: the example, step by step;

**103: `    ap.add_argument('--debug', action='store_true', help='then step through it in the debugger')`**

`--debug`: then the debugger;

**104: `    ap.add_argument('--stops', default=','.join(CFG['example']['stops']), help='functions to stop in, separated by commas')`**

`--stops`: where the debugger stops (from the YAML: `extract`, `classify`).

**105: `    a = ap.parse_args()`**

Read.

**106: `    now = version()`**

The installed version.

**107: `    if a.check:`**

`--check`:

**108: `        same = now == CFG['classified_for']`**

is it the version the verdicts were made for (`classified_for`)?

**109: `        print(setTmplt(T['version_ok'] if same else T['version_changed'], dict(version=now, classified=CFG['classified_for'])))`**

Said so; if not, what to do;

**110: `        sys.exit(0 if same else 1)`**

exit status 0 if it is, 1 if not, so a script can test it.

**111: `    if a.example or a.debug:`**

The example asked for:

**112: `        command = CFG['example']['command']`**

its command, from the YAML (`select_inside`);

**113: `        group, verdict = run(command)`**

its group and verdict (`run`);

**114: `        sbs.show_example(__file__, run, command, CFG, dict(manual=CFG['manual']), dict(command=command, group=group, verdict=verdict))`**

every step printed (`show_example`);

**115: `        if a.debug: sbs.debug(__file__, run, command, [s for s in a.stops.split(',') if s], T['debug_head'])`**

with `--debug`, the same in the debugger.

**116: `        return`**

Done.

**117: `    entries = extract(CFG['manual'])`**

Otherwise: the commands of the manual,

**118: `    classes, new, gone = classify(entries)`**

classified,

**119: `    shown = write(entries, classes, now)`**

the document written;

**120: `    print(setTmplt(T['written'], dict(doc=CFG['doc'], n=len(entries), counts=shown)))`**

said so, with the counts;

**121: `    if new: print(setTmplt(T['new'], dict(names=', '.join(new))))`**

new commands named (they are in the document with verdict `?`, under "Not yet classified");

**122: `    if gone: print(setTmplt(T['gone'], dict(names=', '.join(gone))))`**

dropped commands named;

**123: `    if now != CFG['classified_for']: print(setTmplt(T['version_changed'], dict(version=now, classified=CFG['classified_for'])))`**

and, if xschem is a newer version than the verdicts, what to do next.

**126: `if __name__ == '__main__':`**

Run as a program (not imported): `main`.

**127: `    main()`**

(continued)
