# Explaining Python programs: a complete, stand-alone process

This document holds everything needed to set up a way of documenting Python programs at your own site. For each program you get a
document that explains it from the main idea down to every single line, with one worked example whose numbers you can follow in the debugger.

Nothing else is needed from the people who sent it to you: the tools, the instructions and a complete example are all in this file.

1. [What you get](#1-what-you-get)
2. [How the process works](#2-how-the-process-works)
3. [What you need](#3-what-you-need)
4. [Setting it up](#4-setting-it-up)
5. [Trying the example](#5-trying-the-example)
6. [Documenting your own program](#6-documenting-your-own-program)
7. [After a program has been edited](#7-after-a-program-has-been-edited)
8. [If something does not work](#8-if-something-does-not-work)
9. [The files](#9-the-files)

## 1. What you get

A document for each program, in this order:

| Part | What it holds |
|---|---|
| How to run it | the exact commands, and how to start the debugger |
| The calculation in short | the whole program in one table, and the main idea in plain words |
| What every subroutine does | a detailed description of each, with its line number |
| A section for each main step | the method, its formulas, and the example worked by hand |
| Stepping through the example | what to type in the debugger, and the numbers you should see |
| Words and symbols | every technical word used |
| Line by line | every line of the program, quoted and explained |

The idea behind it: **the numbers in the document are the values of the program's own variables.** You read a step, run it in the
debugger, print the variable, and see the same number. So you find out where your understanding and the program part ways.

A complete small example is included: a program that finds square roots (9.5), and its document (9.6). Look at the document first if you want
to see what the result is like.

## 2. How the process works

The explanations are written by **Claude**, an AI model made by Anthropic, working in **Claude Code**, a program that runs in a terminal and
can read, write and run the files of a project. Five things work together:

| Piece | File | What it does |
|---|---|---|
| The command | `.claude/skills/docpy/SKILL.md` | lets you type `/docpy my_program` in Claude Code to ask for a document |
| The instructions | `docs/python_docs.md` | tells Claude what a good document is: the rules, the parts, the checks |
| The template | `docs/square_root.md`, which explains `programs/square_root.py` | shows Claude, and you, what the result looks like |
| The stepping tool | `tools/step_example.py` | prints every step of an example, and starts the debugger at the right places |
| The checking tool | `tools/line_doc.py` | compares a document with its program, and corrects the line numbers after an edit |

Only the explanations need Claude. The two tools are ordinary Python programs and work without it.

## 3. What you need

- **Python 3.11 or later.** Nothing has to be installed besides Python itself. `python --version` shows the version. If your computer knows
  Python as `python3`, type that instead of `python` in every command here.
- **Claude Code**, with an account that may use it. How to install it: https://code.claude.com/docs
- **A project folder** for your programs. A git repository is best, because then you can see and undo every change, but it is not required.

This was tested on Linux. Other systems should work, but were not tried.

**Without Claude Code:** give another AI assistant the files 9.2 and 9.6 and your program, and ask it to follow the instructions; or write the
document yourself after the same instructions. The tools work either way. Only the command `/docpy` is missing then.

## 4. Setting it up

**Step 1.** Copy this file, `Document_Flow.md`, into the top folder of your project.

**Step 2.** In the same folder, make a file `unpack.py` with this text:

```python
import re
from pathlib import Path

text = Path('Document_Flow.md').read_text(encoding='utf-8')
files = re.findall(r'^<!-- file: (\S+) -->\n~~~~~\w*\n(.*?)^~~~~~$', text, re.S | re.M)
for name, content in files:
    path = Path(name)
    if path.exists():
        print('already there, left alone:', name)
        continue
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding='utf-8')
    print('written:', name)
```

It takes the files of section 9 out of this document and puts each in its place. A file that you already have is not touched.

**Step 3.** In a terminal, go to that folder and run it:

    python unpack.py

It should report seven files written. You can delete `unpack.py` afterwards.

**Step 4.** If you want Claude to document every new program that it writes, without being asked, add these lines to the file `CLAUDE.md` in the top folder
(make the file if there is none). Claude Code reads it at the start of every session:

    When you write a new Python program that is kept, read docs/python_docs.md first, and write the program's document with it.
    When you edit a program that has such a document, bring the document up to date.

**Step 5.** Start Claude Code in that folder, or start it again if it was running, and type `/docpy`. It should print a short help.

To have the command in all your projects, copy the folder `.claude/skills/docpy` to `.claude/skills` in your home folder. The other files are still needed in
each project.

## 5. Trying the example

Four commands, from the top folder of the project:

| Command | What you should see |
|---|---|
| `python programs/square_root.py` | six square roots, compared with Python's own |
| `python programs/square_root.py 2000` | every step of the square root of 2000; the last line shows 44.721359549995796 |
| `python programs/square_root.py 2000 --debug` | the same steps, then the debugger, waiting at `(Pdb)`. Type `q` to leave |
| `python tools/line_doc.py docs/square_root.md programs/square_root.py` | "0 problems": the document agrees with the program |

Then open `docs/square_root.md` and follow its section 5 in the debugger.

## 6. Documenting your own program

1. Save the program in the project, in the folder where it belongs.
2. In Claude Code, type `/docpy` and its name without `.py`, for example:

       /docpy my_program

3. Claude makes the program easy to step through, writes the document and checks it. The document is saved as `docs/my_program.md`; Claude's reply
   gives its path.
4. Read the document from the top. Type its debugger commands in a terminal, and compare the numbers.
5. **Tell Claude which sentences you do not understand,** even when it seems a small thing. This step matters most: the checks find wrong numbers,
   but only a reader finds a poor explanation. If the same kind of fault comes back, add a rule against it to `docs/python_docs.md`. Then it
   holds for every later document.

| Type in Claude Code | What happens |
|---|---|
| `/docpy my_program` | writes the document, or brings it up to date if there is one |
| `/docpy my_program keep` | the same, but the program itself is not changed |
| `/docpy` | prints a short help |

What to expect:

- **The program may be changed.** Long lines are split, so that each step has a result with a name, and the example and the `--debug` option
  are added. The results must stay the same, and Claude has to check that. Look at the changes before you keep them, or use `keep`.
- **The document is long,** because every line is explained: several times as many lines as the program. A long program also uses a good part of
  a Claude allowance.
- **Claude can be wrong.** The checks of `docs/python_docs.md`, section 4, catch wrong numbers and commands, not every wrong explanation.
- **Libraries** (modules with many separate operations and no single calculation) do not fit well yet. They would need an example for each
  operation.

## 7. After a program has been edited

Either type `/docpy` and its name again, or first correct only the line numbers yourself:

    python tools/line_doc.py docs/my_program.md path/to/my_program.py --update

This renumbers the quoted lines, the headings and the references such as "line 12", and runs the printed example again. Then it lists the lines
whose text is new or changed. Their explanations have to be rewritten, by Claude or by you. Check also the parts before "Line by line": the tool
does not know whether they are still right.

## 8. If something does not work

| What you see | What to do |
|---|---|
| `python: command not found` | type `python3` instead |
| `AttributeError` with `co_qualname` | Python is older than 3.11; install a newer one |
| `No module named 'step_example'` | `tools/step_example.py` is missing, or the program is not in a folder directly below the top folder. Line 6 of `programs/square_root.py` looks for `tools` one level up |
| `FileNotFoundError` for a file ending in `.example.json` | every program that uses the stepping tool needs this file beside it; 9.5 shows one |
| `(not reached with this input)` among the printed steps | no fault: with this input that subroutine was called fewer times than in the example |
| `/docpy` is not recognized | start Claude Code again, in the folder that contains `.claude` |
| the checking tool lists a line as "not explained" | it is new or changed; write its explanation |

## 9. The files

`unpack.py` (section 4) puts these in place. They can also be copied by hand: each is the text between the two lines of `~~~~~`.

### 9.1 The command

**`.claude/skills/docpy/SKILL.md`**

<!-- file: .claude/skills/docpy/SKILL.md -->
~~~~~markdown
---
name: docpy
description: docpy PROGRAM writes the document that explains a Python program from the main idea down to every line, saved as docs/PROGRAM.md; docpy alone prints help.
disable-model-invocation: true
argument-hint: PROGRAM [keep] | (nothing = help)
---

The user typed `/docpy $ARGUMENTS`.

**No argument:** print this help and do nothing else:

    /docpy square_root            write (or bring up to date) the document of square_root.py
    /docpy path/to/program.py     the same, for a program given by its path
    /docpy square_root keep       the same, without changing the program itself
    The document is saved as docs/<program name>.md. How it works: docs/python_docs.md

**Otherwise:**

1. Find the program. A name without a path is looked up in this project (leave out `.git`, virtual environments and `__pycache__`). Several
   matches: list them and ask which one. None: say where you looked, and stop.
2. Read `docs/python_docs.md` in full and follow it, checks included.
3. If `docs/<program name>.md` already exists, look at it first. If it was made this way, bring it up to date. If it is something else, ask
   before replacing it.
4. `keep`: do not change the program. Write the debugger route for Python's own debugger (`python -m pdb PROGRAM`).
5. Start the reply with the path of the document. Don't commit unless asked.
~~~~~

### 9.2 The instructions for Claude

**`docs/python_docs.md`**

<!-- file: docs/python_docs.md -->
~~~~~markdown
# Documenting a Python program: instructions for Claude

How a Python program is explained, so that its reader can understand it without help. **The template is `docs/square_root.md`**, which
explains `programs/square_root.py`. Read the template before writing a new document.

| Applies to | What to do |
|---|---|
| a new program that is kept | write its document together with the program |
| an existing program the user asks about | the same |
| an edited program that already has such a document | bring the document up to date (section 5) |
| a scratch program, used once and thrown away | nothing |

The document is saved as `docs/<program name>.md`.

## 1. The rules, most important first

1. **Explain the idea before the formulas and before the code.** Start from what the reader knows and say plainly what is different here.
   If the program does something the other way round from what people expect, say that first. In the template: the root is not
   calculated directly; it is caught between two numbers that are known.
2. **Work one example through with real numbers**, first by hand, then as the program calculates it. The reader must be able to find every
   number again in the debugger, under the variable name given in the document.
3. **Make the program easy to step through** (section 3), and say near the top of the document how to run it and how to start the debugger.
4. **Go from the top down:** the whole calculation in one table, then what every subroutine does, then each step in detail, then every
   line. Each level can be understood without the next one.
5. **Never assume that the reader knows a method or a term.** Say what it is, and why it is used, where it first appears. Say what each
   number is and how it was calculated.
6. **For every choice, answer "why this way?"** and, where there is a well-known alternative, "why not that?".
7. **Use plain words and short sentences**, with tables for numbers and steps.

Mistakes to avoid:

- A phrase that is meant to simplify but is not literally true. It confuses more than the full explanation.
- A comparison with another method before the method itself has been explained. The idea comes first, comparisons last.
- The instructions for the debugger far down in the document. They belong at the top.

## 2. The parts of the document, in order

| Part | What it holds |
|---|---|
| Title, contents | what the program does, in one sentence; a contents list with links; the one example used throughout |
| How to run it | the folder to start from; the exact commands to run it, print the example and start the debugger; what appears on the screen; the five debugger commands needed first |
| 1. The calculation in short | inputs and outputs; a table with one row per step: what happens, and the example's numbers. Then, for each step whose method is not obvious, a sub-section that explains the idea (rule 1) |
| 2. What every subroutine does | every `def` in the order of the file, inner ones too, with its line number: what goes in, what comes out, how it works, why it exists, who uses it. More detail is better than less |
| 3, 4, ... One section per main step | the method and its formulas; how its constants were found; the example by hand; the same numbers as the program calculates them, with the variable names |
| Stepping through the example | all debugger commands; a route in a table: where you are, what to type, what you should see; the program's printed example |
| Words and symbols | every technical word and operator used, with its meaning |
| Line by line | every line that is not blank, quoted and explained; a heading at every `def` |

The line-by-line part is written for every program, whatever its size. If another part does not suit the program, leave it out, and tell the
user which and why. A program that works on files has an example input file in place of numbers.

The line-by-line part is written so that `tools/line_doc.py` can check it:

- a quoted line: `**12: ` followed by the line in backticks and `**`, then a blank line and the explanation;
- a heading for each `def` or `class`: the name in backticks, then `(line 12)`; one inside another is written outer.inner;
- printed output: a comment `<!-- output: ARGUMENTS -->`, then a block between two lines of three backticks. The tool runs the
  program with those arguments and fills in the block.

## 3. What the program itself needs

- **One step per line, each result in a variable with a name.** A line that does four things cannot be followed in the debugger.
- **An example that uses every part.** Try several inputs, and take one that reaches all branches and terms that matter.
- **Three ways to run it:** without an input, its normal work; with an example input, every step printed with its numbers; with `--debug` as
  well, the debugger. `tools/step_example.py` does this: the program ends with `step_example.command_line(run, normal)`, and
  `<program>.example.json` beside it lists the example, the stops and the steps to print. `programs/square_root.py` shows how.

When an existing program is changed to make it easier to follow, its results must stay the same: compare old and new over all inputs, or
over a stated number of them.

## 4. Checks before the user gets it

1. The document agrees with the program: `tools/line_doc.py` reports 0 problems.
2. Every number in the hand-worked example was calculated by a program, not in the head, and equals the variable named beside it.
3. The route through the debugger was played, by feeding its commands to the program, and every value matched the document.
4. Every command in the document was run as written.
5. Read the parts before "Line by line" once as someone who has never met the method. Rewrite each sentence that relies on something not
   yet explained.

`tools/line_doc.py` checks only quoted lines, line numbers, headings and printed output. It cannot tell whether an explanation is right or
clear: that is what checks 2 to 5 are for.

## 5. Commands

Run from the project's top folder.

| Command | What it does |
|---|---|
| `python tools/line_doc.py docs/square_root.md programs/square_root.py` | checks the document against the program |
| the same with `--update` | after an edit of the program: corrects the line numbers and runs the printed examples again, then lists the lines whose explanation must be rewritten by hand |

After an edit that changes a step or a number, the parts before "Line by line" are corrected by hand too: `--update` does not know that they
are out of date.
~~~~~

### 9.3 The stepping tool

Its subroutines:

| Subroutine | What it does |
|---|---|
| `def_lines` | reads a program's text and finds the line of every `def`, and of the first statement in it, where the debugger can stop |
| `record` | runs the example once, and keeps the variables of every subroutine at the moment it returns |
| `show_example` | prints the steps from these notes. So the printed numbers are the program's own, not calculated a second time |
| `debug` | starts Python's debugger, with a stop in each subroutine listed |
| `command_line` | reads what was typed, and does one of three things: normal work, printed steps, or printed steps and the debugger |

**`tools/step_example.py`**

<!-- file: tools/step_example.py -->
~~~~~python
#!/usr/bin/env python3
"""Prints every step of one example of a program, and starts the debugger on it.

The program ends with   step_example.command_line(run, normal)   and can then be started in three ways:
  python PROGRAM.py                   normal(): its usual work
  python PROGRAM.py INPUT             run(INPUT), with every step printed
  python PROGRAM.py INPUT --debug     the same, then Python's debugger
What is printed stands in PROGRAM.example.json beside the program:
  input   the example's inputs, a list; used with --debug when no input is typed
  stops   the subroutines in which the debugger stops
  steps   one per printed step. in: the subroutine; call: which call of it, 0 = the first; what: the heading;
          values: {variable: its meaning}
A subroutine inside another, or in a class, is written outer.inner. Needs Python 3.11 or later, and nothing else."""
import argparse
import ast
import bdb
import json
import pdb
import sys
from pathlib import Path


def def_lines(program):
    """{subroutine: (line of its def, line of its first statement)}."""
    found = {}
    def walk(body, outer):
        for node in body:
            if isinstance(node, ast.ClassDef):
                walk(node.body, outer + node.name + '.')
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                described = ast.get_docstring(node) is not None and len(node.body) > 1
                first = node.body[1] if described else node.body[0]
                found[outer + node.name] = node.lineno, first.lineno
                walk(node.body, outer + node.name + '.')
    walk(ast.parse(Path(program).read_text(encoding='utf-8')).body, '')
    return found


def record(run, inputs):
    """Run once; return {subroutine: [its variables at the end of call 0, call 1, ...]}."""
    program, calls = run.__code__.co_filename, {}
    def at_return(frame, event, arg):
        if event == 'return' and frame.f_code.co_filename == program:
            name = frame.f_code.co_qualname.replace('<locals>.', '')
            calls.setdefault(name, []).append(dict(frame.f_locals))
    sys.setprofile(at_return)
    try:
        run(*inputs)
    finally:
        sys.setprofile(None)
    return calls


def show_example(run, inputs, steps):
    """Print the steps. The names are the program's variables; the numbers are those of this run."""
    calls, lines = record(run, inputs), def_lines(run.__code__.co_filename)
    print('Input:', *inputs)
    for step in steps:
        name, call = step['in'], step.get('call', 0)
        print(f'\n{name} (line {lines[name][0]}): {step["what"]}\n')
        if call >= len(calls.get(name, [])):
            print('  (not reached with this input)')
            continue
        seen = calls[name][call]
        for variable, meaning in step['values'].items():
            print(f'  {variable:>10s} = {seen.get(variable, "(not set)")!s:<22s} {meaning}')


def debug(run, inputs, stops):
    """Run in Python's debugger, stopped at the start of run and at the start of every subroutine in stops."""
    program = run.__code__.co_filename
    lines, debugger = def_lines(program), pdb.Pdb()
    for name in stops:
        debugger.set_break(program, lines[name][1])
    print('\nDebugger. It stops at the start of', run.__name__, 'and of:', ', '.join(stops))
    print('n = next line   s = step into a call   c = continue to the next stop   p NAME = print   q = quit\n')
    try:
        debugger.runcall(run, *inputs)
    except bdb.BdbQuit:
        pass


def command_line(run, normal, parse=float):
    """Read the command line and do one of the three things. parse turns a typed input into a value."""
    program = Path(run.__code__.co_filename)
    example = json.loads(program.with_suffix('.example.json').read_text(encoding='utf-8'))
    reader = argparse.ArgumentParser()
    reader.add_argument('inputs', nargs='*', type=parse, help='inputs of one example: print its steps')
    reader.add_argument('--debug', action='store_true', help='then start the debugger')
    reader.add_argument('--stops', default=','.join(example['stops']), help='subroutines to stop in, separated by commas')
    typed = reader.parse_args()
    if not typed.inputs and not typed.debug:
        normal()
        return
    inputs = typed.inputs or example['input']
    stops = [name for name in typed.stops.split(',') if name]
    unknown = [name for name in stops if name not in def_lines(program)]
    if unknown:
        reader.error(f'no subroutine {", ".join(unknown)}; there are: {", ".join(def_lines(program))}')
    show_example(run, inputs, example['steps'])
    if typed.debug:
        debug(run, inputs, stops)
~~~~~

### 9.4 The checking tool

Its subroutines:

| Subroutine | What it does |
|---|---|
| `defs` | finds the line of every `def` and `class` |
| `output` | runs the program with the arguments of a printed example, and returns what it prints |
| `update` | matches the quoted lines with the program's lines by their text, and corrects every line number |
| `check` | compares the document with the program, and lists every difference |
| `main` | reads what was typed, and does the one or the other |

**`tools/line_doc.py`**

<!-- file: tools/line_doc.py -->
~~~~~python
#!/usr/bin/env python3
"""Keeps a line-by-line explanation of a program in step with the program.

    python tools/line_doc.py DOC.md PROGRAM.py              check; exit 1 if anything is out of step
    python tools/line_doc.py DOC.md PROGRAM.py --update     renumber first, and run the printed examples again

The document quotes each program line as  **N: `the line`**  and may hold:
  - a heading with  `name` (line N)  for each def (a function inside another: outer.inner); each must have one;
  - the program's own output:  <!-- output: ARGUMENTS -->  followed by a ``` block;
  - "line N", "lines N to M", "lines N and M" in the text: numbers of this program's lines.
Checked: every quoted line equals the program's line N, every line that is not blank is quoted, every def has its heading, every
`name` (line N) is right, and every output block equals what the program prints now.
--update finds each quoted line by its text and renumbers it, the headings and the references. A line whose text changed
cannot be found: it is listed, and its explanation has to be written by hand."""
import argparse, ast, difflib, re, subprocess, sys
from pathlib import Path

QUOTE = re.compile(r'^\*\*(\d+): (`+)(.*)\2\*\*$', re.M)
NAMED = re.compile(r'`([\w.]+)` \(line (\d+)\)')
REF = re.compile(r'\blines? \d+(?:(?:, | to | and )\d+)*')
BLOCK = re.compile(r'(<!-- output: (.*?) -->\n```\n)(.*?)(^```)', re.S | re.M)


def defs(src):
  """{name: line} of every def; a function inside another is outer.inner."""
  found = {}
  def walk(body, outer):
    for n in body:
      if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
        found[outer + n.name] = n.lineno
        walk(n.body, outer + n.name + '.')
  walk(ast.parse(src).body, '')
  return found


def output(prog, args):
  r = subprocess.run([sys.executable, str(prog), *args.split()], capture_output=True, text=True, stdin=subprocess.DEVNULL)
  return (r.stdout + r.stderr).strip('\n')


def update(doc, src, prog):
  quotes = [(int(m[1]), m[3]) for m in QUOTE.finditer(doc)]
  lines = src.splitlines()
  new = {}
  for a, b, n in difflib.SequenceMatcher(None, [q for _, q in quotes], lines, autojunk=False).get_matching_blocks():
    new.update({quotes[a + i][0]: b + i + 1 for i in range(n)})
  at = lambda m: str(new.get(int(m[0]), int(m[0])))
  names = defs(src)
  out = []
  for line in doc.split('\n'):
    if q := QUOTE.match(line):
      line = f'**{new.get(int(q[1]), int(q[1]))}: {q[2]}{q[3]}{q[2]}**'
    else:
      line = REF.sub(lambda m: re.sub(r'\d+', at, m[0]), line)
      line = NAMED.sub(lambda m: f'`{m[1]}` (line {names.get(m[1], m[2])})', line)
    out.append(line)
  return BLOCK.sub(lambda m: m[1] + output(prog, m[2]) + '\n' + m[4], '\n'.join(out))


def check(doc, src, prog):
  lines, names, bad, quoted = src.splitlines(), defs(src), [], set()
  for m in QUOTE.finditer(doc):
    n = int(m[1])
    quoted.add(n)
    if n > len(lines) or lines[n - 1] != m[3]: bad.append(f'quoted line {n} is not the program\'s: {m[3].strip()[:70]}')
  bad += [f'line {i} is not explained: {l.strip()[:70]}' for i, l in enumerate(lines, 1) if l.strip() and i not in quoted]
  for m in NAMED.finditer(doc):
    if m[1] in names and names[m[1]] != int(m[2]): bad.append(f'{m[1]} is on line {names[m[1]]}, not {m[2]}')
  heads = {m[1] for l in doc.split('\n') if l.startswith('#') for m in NAMED.finditer(l)}
  bad += [f'no heading for {n} (line {k})' for n, k in names.items() if n not in heads]
  for m in REF.finditer(doc):
    bad += [f'"{m[0]}": the program has {len(lines)} lines' for k in re.findall(r'\d+', m[0]) if int(k) > len(lines)]
  bad += [f'the output shown for "{m[2]}" is not what the program prints now' for m in BLOCK.finditer(doc) if output(prog, m[2]) + '\n' != m[3]]
  if doc.count('<!-- output:') != len(BLOCK.findall(doc)): bad.append('an output comment is not followed by a ``` block')
  return bad, len(quoted), len(names)


def main():
  ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
  ap.add_argument('doc', type=Path); ap.add_argument('program', type=Path); ap.add_argument('--update', action='store_true')
  a = ap.parse_args()
  src = a.program.read_text()
  if a.update: a.doc.write_text(update(a.doc.read_text(), src, a.program))
  bad, nq, nd = check(a.doc.read_text(), src, a.program)
  print('\n'.join(bad + [f'{a.doc}: {nq} lines and {nd} functions explained; {len(bad)} problems']))
  sys.exit(1 if bad else 0)


if __name__ == '__main__':
  main()
~~~~~

### 9.5 The example program

The program, and the file that lists its example, its stops and the steps to print:

**`programs/square_root.py`**

<!-- file: programs/square_root.py -->
~~~~~python
"""Square root by repeated averaging (Heron's method), using only +, / and a comparison."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import step_example


def first_guess(number):
    """A power of two that is never below the square root, and at most twice as large."""
    exponent = math.frexp(number)[1]
    half = (exponent + 1) // 2
    guess = 2.0 ** half
    return guess


def improve(number, guess):
    """The middle between the guess and number / guess."""
    other = number / guess
    better = (guess + other) / 2
    return better


def square_root(number):
    """Improve the first guess until it no longer changes. number must be above 0."""
    if number <= 0:
        raise ValueError('the number must be above 0')
    guess = first_guess(number)
    for step in range(10):
        better = improve(number, guess)
        change = abs(better - guess)
        guess = better
        if change <= 1e-12 * guess:
            break
    return guess


def report():
    """Compare with Python's own square root."""
    for number in (0.0001, 0.5, 2, 9, 2000, 1e12):
        root = square_root(number)
        error = root / math.sqrt(number) - 1
        print(f'{number:>16} {root:>20.12f}   relative error {error:.1e}')


if __name__ == '__main__':
    step_example.command_line(square_root, report)
~~~~~

**`programs/square_root.example.json`**

<!-- file: programs/square_root.example.json -->
~~~~~json
{
  "input": [2000.0],
  "stops": ["first_guess", "improve"],
  "steps": [
    {"in": "first_guess", "what": "find a starting value",
     "values": {"exponent": "2000 is below 2^11 and not below 2^10",
                "half": "half of it, rounded up",
                "guess": "2 to that power"}},
    {"in": "improve", "call": 0, "what": "first improvement",
     "values": {"guess": "above the root", "other": "number / guess, below the root", "better": "the middle of the two"}},
    {"in": "improve", "call": 1, "what": "second improvement",
     "values": {"guess": "the last result", "other": "number / guess", "better": "the middle"}},
    {"in": "improve", "call": 2, "what": "third improvement",
     "values": {"guess": "the last result", "other": "number / guess", "better": "the middle"}},
    {"in": "square_root", "what": "the end",
     "values": {"step": "number of the last improvement, counted from 0",
                "change": "how much it still changed the guess",
                "guess": "the square root"}}
  ]
}
~~~~~

### 9.6 The example document

**`docs/square_root.md`**

<!-- file: docs/square_root.md -->
~~~~~markdown
# Square root by repeated averaging: `programs/square_root.py`

How the program finds a square root, from the idea down to every line.

- [How to run it, and how to step through it in the debugger](#how-to-run-it-and-how-to-step-through-it-in-the-debugger)

1. [The calculation in short](#1-the-calculation-in-short)
2. [What every subroutine does](#2-what-every-subroutine-does)
3. [The first guess](#3-the-first-guess)
4. [The improvements](#4-the-improvements)
5. [Stepping through the example](#5-stepping-through-the-example)
6. [Words and symbols](#6-words-and-symbols)
7. [Line by line](#7-line-by-line)

One example is used everywhere: **the square root of 2000**. Every number given for it is the value of the variable of that name in the
program.

## How to run it, and how to step through it in the debugger

Start every command from the top folder of the project. To step through the example:

    python programs/square_root.py 2000 --debug

2000 is the number whose root is wanted, and `--debug` starts the debugger. The program first prints every step with its numbers. Then it
stops before the first line of `square_root` and shows `(Pdb)`, which means that it is waiting for a command:

| Type | Effect |
|---|---|
| `n` | run the line marked `->` and go to the next one |
| `s` | step into the subroutine called on this line |
| `c` | continue to the next stop: the start of `first_guess` or of `improve` |
| `p guess` | print a variable, here guess |
| `q` | quit |

Without `--debug` the steps are printed and nothing else happens. Without a number, `python programs/square_root.py` compares the method with
Python's own square root.

## 1. The calculation in short

The input is a number above 0. The output is its square root.

| Step | What happens | Example, number = 2000 |
|---|---|---|
| **First guess** | take a power of two near the root | 64 |
| **Improve** | replace the guess by a better one | 47.625, then 44.80988, then 44.72145 |
| **Stop** | when the guess no longer changes | 44.721359549995796 |

### 1.1 The idea: the root lies between two numbers that we know

We don't calculate a root directly. We take a guess and ask what it must be multiplied by to give the number. For the guess 64 that is
2000 / 64 = 31.25, because 64 x 31.25 = 2000.

If 64 were the root, both factors would be equal. They are not: 64 is too large, so the other factor, 31.25, is too small. **The root must
lie between the two.** So we take the middle, (64 + 31.25) / 2 = 47.625, as the next guess, and do the same again. The two factors move
closer together each time, until they meet at the root.

**Why this way?** It needs only a division, an addition and a halving, and it becomes accurate very fast (section 4).

## 2. What every subroutine does

- `first_guess` (line 10). Takes the number and returns the starting value: a power of two that is never below the root and at most twice as
  large. It reads the size of the number from the way the computer stores it, so it needs no search. Used once, by `square_root`.
- `improve` (line 18). One improvement. Takes the number and the present guess, divides the one by the other, and returns the middle of the
  guess and the result. Used by `square_root`, once per step.
- `square_root` (line 25). The whole calculation. Refuses a number that is not above 0, calls `first_guess`, then calls `improve` until the
  guess stops changing, ten times at most. Returns the root.
- `report` (line 39). What runs when no number is typed: takes six numbers from very small to very large, and prints each root and how far it is
  from Python's own.

## 3. The first guess

Any guess above 0 would do, but a poor one costs extra steps. For the number 2^11, half the exponent gives a value near the root, because
2^5.5 x 2^5.5 = 2^11. `first_guess` uses this for every number:

1. Find the smallest exponent so that the number is below 2 to that power. 2000 is below 2^11 = 2048 and not below 2^10 = 1024, so
   exponent = **11**.
2. Halve it and round up: 11 / 2 = 5.5, so half = **6**.
3. The guess is 2^6 = **64**.

**Why round up?** So that the guess is never below the root. Then every later guess comes down towards the root, and never jumps about.

## 4. The improvements

Each line is one call of `improve`:

| step | guess | other = 2000 / guess | better = (guess + other) / 2 | better - root |
|---|---|---|---|---|
| 0 | 64 | 31.25 | 47.625 | 2.9 |
| 1 | 47.625 | 41.99475065616798 | 44.80987532808399 | 0.089 |
| 2 | 44.80987532808399 | 44.633018622717 | 44.7214469754005 | 0.000087 |
| 3 | 44.7214469754005 | 44.721272124761995 | 44.721359550081246 | 0.000000000085 |
| 4 | 44.721359550081246 | 44.72135954991034 | 44.721359549995796 | 0 |
| 5 | 44.721359549995796 | 44.72135954999579 | 44.721359549995796 | 0 |

**Why is it so fast?** The error after a step is the old error squared, divided by twice the guess. For step 1: the error was 2.903640, and
2.903640² / (2 x 47.625) = 0.0885, which is the error after it. Squaring a small number makes it very much smaller, so the number of
correct digits about doubles each time.

**When does it stop?** Step 5 changes nothing more (change = 0), which is below the limit of 1e-12 times the guess. The limit is not exactly 0
because for some numbers the last digit keeps changing. There are never more than ten steps; the first guess is at most twice the
root, and from there six are enough.

## 5. Stepping through the example

Other useful debugger commands: `a` prints the inputs of the subroutine, `r` runs to its end, `l` shows the program around the line, and `until`
leaves a loop. The arrow `->` marks the line that runs **next**, so a variable can be printed only after its line has been passed.

Starting with `python programs/square_root.py 2000 --debug`:

| At | Type | You should see |
|---|---|---|
| `square_root`, line 27 | `c` | line 12, the start of `first_guess` |
| `first_guess`, line 12 | `n` three times, then `p exponent, half, guess` | 11, 6, 64.0 |
| | `c` | line 20, the start of `improve` |
| `improve`, line 20 | `a` | number = 2000.0, guess = 64.0 |
| | `n` twice, then `p other, better` | 31.25, 47.625 |
| | `c` | `improve` again, for the next step |

What the program prints for the example:

<!-- output: 2000 -->
```
Input: 2000.0

first_guess (line 10): find a starting value

    exponent = 11                     2000 is below 2^11 and not below 2^10
        half = 6                      half of it, rounded up
       guess = 64.0                   2 to that power

improve (line 18): first improvement

       guess = 64.0                   above the root
       other = 31.25                  number / guess, below the root
      better = 47.625                 the middle of the two

improve (line 18): second improvement

       guess = 47.625                 the last result
       other = 41.99475065616798      number / guess
      better = 44.80987532808399      the middle

improve (line 18): third improvement

       guess = 44.80987532808399      the last result
       other = 44.633018622717        number / guess
      better = 44.7214469754005       the middle

square_root (line 25): the end

        step = 5                      number of the last improvement, counted from 0
      change = 0.0                    how much it still changed the guess
       guess = 44.721359549995796     the square root
```

## 6. Words and symbols

| Word | Meaning |
|---|---|
| **square root** | the number that, multiplied by itself, gives the number we started from |
| **power of two, 2^n** | 2 multiplied by itself n times: 2^6 = 64 |
| **exponent** | the n in 2^n |
| **`a // b`** | divide and round down: 12 // 2 = 6, 13 // 2 = 6 |
| **`a ** b`** | a to the power b |
| **1e-12** | 0.000000000001, i.e. 1 divided by 10 twelve times |
| **relative error** | the error divided by the correct value |

## 7. Line by line

Every line of the program that is not blank.

### 7.1 Description and imports

**1: `"""Square root by repeated averaging (Heron's method), using only +, / and a comparison."""`**

The program's description. The method is named after Heron of Alexandria, who described it about 2000 years ago.

**2: `import math`**

Loads Python's mathematics. It is used for the size of the number (line 12), and for the comparison in `report` (line 39).

**3: `import sys`**

Loads `sys`, used on line 6 to tell Python where else to look for modules.

**4: `from pathlib import Path`**

Loads `Path`, which represents file and folder names.

**6: `sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))`**

Adds the folder `tools` to the places where Python looks for modules. `__file__` is this program; `parents[1]` is two levels up from it, the
project's top folder.

**7: `import step_example`**

Loads `tools/step_example.py`, which prints the steps of an example and starts the debugger.

### 7.2 The calculation

#### `first_guess` (line 10)

**10: `def first_guess(number):`**

Starts the subroutine. Input: the number.

**11: `    """A power of two that is never below the square root, and at most twice as large."""`**

Its description.

**12: `    exponent = math.frexp(number)[1]`**

The computer stores a number as a fraction from 0.5 to 1 times a power of two. `math.frexp` returns these two parts, and `[1]` takes the second, the
exponent. Example: 2000 = 0.9765625 x 2^11, so exponent = 11.

**13: `    half = (exponent + 1) // 2`**

Half the exponent, rounded up: adding 1 before a division that rounds down does that. Example: (11 + 1) // 2 = 6.

**14: `    guess = 2.0 ** half`**

2 to that power. Example: 64.0.

**15: `    return guess`**

Returns the first guess.

#### `improve` (line 18)

**18: `def improve(number, guess):`**

Starts the subroutine. Inputs: the number and the present guess.

**19: `    """The middle between the guess and number / guess."""`**

Its description.

**20: `    other = number / guess`**

The other factor: guess x other = number. If the guess is too large, this is too small (section 1.1). Example: 2000 / 64 = 31.25.

**21: `    better = (guess + other) / 2`**

The middle of the two. Example: (64 + 31.25) / 2 = 47.625.

**22: `    return better`**

Returns the better guess.

#### `square_root` (line 25)

**25: `def square_root(number):`**

Starts the whole calculation. Input: the number.

**26: `    """Improve the first guess until it no longer changes. number must be above 0."""`**

Its description.

**27: `    if number <= 0:`**

Tests whether the number is 0 or negative.

**28: `        raise ValueError('the number must be above 0')`**

If so, stops with an error message. A negative number has no real root, and for 0 the guess could never reach it.

**29: `    guess = first_guess(number)`**

Gets the starting value. Example: 64.0.

**30: `    for step in range(10):`**

Repeats lines 31 to 35 with step = 0, 1, 2, ... up to 9, unless line 35 ends it earlier.

**31: `        better = improve(number, guess)`**

Gets a better guess. Example, step 0: 47.625.

**32: `        change = abs(better - guess)`**

How far the guess moved, without its sign. Example, step 0: 16.375.

**33: `        guess = better`**

The better guess becomes the present one.

**34: `        if change <= 1e-12 * guess:`**

Tests whether the guess has stopped moving. The limit is a fraction of the guess itself, so that it suits small and large numbers alike.

**35: `            break`**

Leaves the loop. Example: this happens at step 5.

**36: `    return guess`**

Returns the root. Example: 44.721359549995796.

### 7.3 The check and the start

#### `report` (line 39)

**39: `def report():`**

Starts the check. It has no inputs.

**40: `    """Compare with Python's own square root."""`**

Its description.

**41: `    for number in (0.0001, 0.5, 2, 9, 2000, 1e12):`**

Goes through six numbers, from very small to very large (1e12 is a million million).

**42: `        root = square_root(number)`**

Calculates the root with this method.

**43: `        error = root / math.sqrt(number) - 1`**

The relative error: 0 if the root equals Python's own.

**44: `        print(f'{number:>16} {root:>20.12f}   relative error {error:.1e}')`**

Prints one line. `>16` puts the number at the right of 16 characters, and `.12f` shows 12 decimals.

**47: `if __name__ == '__main__':`**

True only when this file is run directly, not when another program imports it.

**48: `    step_example.command_line(square_root, report)`**

Hands over to `tools/step_example.py`: with a number typed it shows the steps of `square_root`, and without one it runs `report`.
~~~~~
