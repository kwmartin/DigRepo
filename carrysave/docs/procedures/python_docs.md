# Documenting a Python program (procedure python-docs)

How a Python program that Claude writes is explained, so that the designer can understand it without help (designer, 2026-12-16).

**The template is `docs/radix16_model.md`**, which explains `models/cordic/radix16_model.py`. Both are in
`/home/Dropbox/programming/Python/CarrySave`. Look at the template before writing a new document.

| Applies to | What to do |
|---|---|
| a new program that is kept, in any project | write its document together with the program |
| an existing program the designer asks about | the same |
| an edited program that already has such a document | bring the document up to date (section 5) |
| a scratch program, or one used once and thrown away | nothing |

The document is `docs/<program name>.md` in the program's own repository. If that repository has a list of its documents, add it there
(CarrySave: `docs/documents.md`).

## How to ask for a document

In Claude Code, type:

    /docpy radix16_model

with the name of your program in place of `radix16_model` (without `.py`), or its path. Claude then writes the document. It is **saved as a file**,
`docs/<program name>.md` in the program's repository; for this example
`/home/Dropbox/programming/Python/CarrySave/docs/radix16_model.md`. It is not printed on the screen: the reply gives the file's full path.

| Type in Claude Code | What happens |
|---|---|
| `/docpy my_program` | writes the document; if there is one already, brings it up to date |
| `/docpy my_program keep` | the same, but the program itself is not changed |
| `/docpy` | prints a short help |

From a new Python file to a finished document:

1. Save the program in a repository, in the folder where it belongs.
2. Type `/docpy` and its name in Claude Code.
3. Claude makes the program easy to step through (section 3), writes the document (section 2) and checks it (section 4).
4. Read the document from the top. Type its debugger commands in a terminal, and compare the numbers.
5. Say which sentences are not clear; Claude rewrites them. Then ask for a commit.
6. After you edit the program, type `/docpy` and its name again.

For a new program that Claude writes itself, nothing needs to be typed: the document comes with it.

What to expect:

- **The program may be changed:** an example and a `--debug` option are added, and long lines are split so that each step has a named
  result. Its results stay the same. With `keep` it is left alone, and the document uses Python's own debugger (the alias `vdb`).
- **The document is long:** the template has about 1,800 lines for a program of 280 lines.
- **Libraries** (modules with many separate operations and no single calculation, such as `lib/TwosCmpltLib.py`) are not covered yet. They need
  an example for each main operation.

There is no command for this in a plain terminal, because the explanations have to be written by Claude. The command is defined in
`/home/martin/.claude/skills/docpy/SKILL.md`, which only points to this document.

The rest of this document tells Claude how to do it.

## 1. The rules, most important first

1. **Explain the idea before the formulas and before the code.** Start from what the reader knows and say plainly what is different here.
   If the program does something the other way round from what people expect, that is the first thing to say. In the template it is:
   normally you start with the angle and calculate its sine; stage 1 chooses the sine first, and the angle follows from it.
2. **Work one example through with real numbers**, first by hand from the formulas, then as the program calculates it. The reader must
   be able to find every number again in the debugger, under the variable name given in the document.
3. **Make the program easy to step through** (section 3), and say near the top of the document how to run it and how to start the debugger.
4. **Go from the top down:** the whole calculation in one table, then what every subroutine does, then each step in detail, then every
   line. Each level can be understood without the next one.
5. **Never assume that the reader knows a method or a term.** Say what it is, and why it is used, where it first appears. Say what each
   number is and how it was calculated.
6. **For every choice, answer "why this way?"** and, where there is a well-known alternative, "why not that?".
7. **Use plain words and short sentences**, with tables for numbers and steps.

What went wrong while the template was written, to be avoided:

- The document called arcsin(d/256) "only the name of the angle". An angle has no name; arcsin(d/256) is a number, the size of the angle.
  A phrase that is meant to simplify must still be literally true.
- The main idea of stage 1 came after the comparison with Cordic, and so was missed. The idea comes first, comparisons last.
- How to start the debugger was explained 300 lines down and was not found. It belongs at the top.

## 2. The parts of the document, in order

| Part | What it holds | In the template |
|---|---|---|
| Title, contents | what the program does, in one sentence; a contents list with links, including "How to run it"; the one example used throughout | top |
| How to run it | the folder to start from; the exact commands to run it, print the example and start the debugger; what appears on the screen; the five debugger commands needed first | "How to run it, ..." |
| 1. The calculation in short | inputs and outputs; a table with one row per step: what happens, and the example's numbers. **Then, for each step whose method is not obvious, a sub-section that explains the idea** (rule 1) | 1, 1.1 |
| 2. What every subroutine does | every `def` in the order of the file, inner ones too, with its line number. Detailed: what goes in, what comes out, how it works, why it exists, who uses it. More detail is better than less | 2 |
| 3, 4, ... One section per main step | the method and its formulas; how its constants were found; the example by hand; the same numbers as the program calculates them, with the variable names; what looks different in the debugger | 3, 4 |
| Stepping through the example | all debugger commands; a route in a table: where you are, what to type, what you should see; the program's printed example | 5 |
| Words and symbols | every technical word and operator used, with its meaning | 6 |
| Line by line | every line that is not blank, quoted and explained; a heading at every `def` | 7 |

The size follows the program: one with a single simple step needs no separate section 3, and one that only moves files has an example
input file in place of numbers. No part is left out without telling the designer which and why.

**The line-by-line part is written for every new program that has a calculation or logic to explain** (designer,
2026-12-16; qualified 2026-12-21: line-by-line documentation is only needed for complicated procedures. A simple
orchestrator tool - one that only drives other programs, each documented in its own place, such as
`tools/roundtrip.py` in `docs/roundtrip.md` - gets the structural parts of section 2 and names the omitted parts
and why, in place of the every-line part).

The line-by-line part is written so that `tools/line_doc.py` can check it:

- a quoted line: `**12: ` followed by the line in backticks and `**`, then a blank line and the explanation;
- a heading for each `def`: the name in backticks, then `(line 12)`; a subroutine inside another is written outer.inner, e.g.
  `stage1.half`;
- printed output: a comment `<!-- output: ARGUMENTS -->`, then a block between two lines of three backticks. The tool runs the program with
  those arguments and fills in the block.

## 3. What the program itself needs

- **One step per line, each result in a variable with a name.** A line that does four things cannot be followed in the debugger.
- **An example that uses every part.** Try several inputs and take one that reaches all branches and terms that matter. In the template, d = 5
  uses all five shifted copies.
- **Three ways to run it:** without an input, its normal work; with an example input, every step printed with its numbers; with `--debug`
  as well, Python's debugger, stopped at the start and at the subroutines listed in `--stops`.
- **The example, the printed steps and their texts are in the program's YAML file** (`example:` in
  `models/cordic/radix16_model.yaml`).

The subroutines for this are in `lib/step_by_step.py` (since 2026-12-17; before, in `models/cordic/radix16_model.py`), explained in
`docs/step_by_step.md`: `show_example` and `debug`. Use them, do not copy them. `models/cordic/radix16b_model.py` is the shortest example.
The first statement of a subroutine in `--stops` must not define a `lambda`: the debugger would stop there again at each use of it.

When an existing program is changed to make it easier to follow, its results must stay the same: compare old and new over all inputs, or
over a stated number of them.

## 4. Checks before the designer gets it

1. The document agrees with the program: `tools/line_doc.py` reports 0 problems (section 5).
2. Every number in the hand-worked example was calculated by a program, not in the head, and equals the variable named beside it.
3. The route through the debugger was played, by feeding its commands to the program, and every value matched the document.
4. Every command in the document was run as written.
5. Read sections 1 to 4 once as someone who has never met the method. Each sentence that relies on something not yet explained is
   rewritten.

`tools/line_doc.py` checks only quoted lines, line numbers, headings and printed output. It cannot tell whether an explanation is right or
clear: that is what checks 2 to 5 are for.

## 5. Commands

Run from `/home/Dropbox/programming/Python/CarrySave`; `vy` is the designer's alias for the project's Python. For a program in another
repository, give full paths.

| Command | What it does |
|---|---|
| `vy tools/line_doc.py docs/radix16_model.md models/cordic/radix16_model.py` | checks the document against the program: every quoted line, every line number, a heading for every `def`, the printed examples |
| the same with `--update` | after an edit of the program: first corrects the line numbers and runs the printed examples again, then lists the lines whose explanation must be rewritten by hand |
| `vy tools/docs_check.py` | CarrySave only: checks the paths named in the documentation |

After an edit that changes a step or a number, sections 1 to 5 of the document are corrected by hand too: `--update` does not know that
they are out of date.
