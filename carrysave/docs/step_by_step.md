# Showing a calculation step by step: `lib/step_by_step.py`

How a program prints every step of one calculation, and stops in the debugger at the steps you name.

- [How to run it](#how-to-run-it)

1. [The idea in short](#1-the-idea-in-short)
2. [What every subroutine does](#2-what-every-subroutine-does)
3. [What a program must supply](#3-what-a-program-must-supply)
4. [Words](#4-words)
5. [Line by line](#5-line-by-line)

The example used everywhere is `models/cordic/radix16b_model.py` with phase 1693607 (`docs/radix16b_model.md`).

## How to run it

This file is a module: it is not run itself, but used by a program. Three programs use it: `models/cordic/radix16_model.py`,
`models/cordic/radix16b_model.py`, and verilogParse `check_circlib.py`. From the CarrySave folder:

    vy models/cordic/radix16b_model.py 1693607
    vy models/cordic/radix16b_model.py 1693607 --debug

The first prints the steps (`show_example`). The second then starts the debugger (`debug`). `vy` is the project's Python.

To look inside this module while it works, type `s` in the debugger at the line of the program that calls it:

    vdb models/cordic/radix16b_model.py 1693607
    b 155
    c
    s

`vdb` is your alias for Python's debugger; `b 155` sets a stop at line number 155 of the program, where it calls `show_example`.

## 1. The idea in short

You would expect a program that explains its steps to be full of print commands. Here the calculation contains none. It runs as
usual, and **Python itself reports every subroutine that ends**, with all its variables. The steps are printed afterwards from these notes.

| Step | What happens | Example |
|---|---|---|
| 1 | Run the calculation and note the variables of each subroutine when it ends (`record`) | `stage1` ended twice: the first time with `result` = 6762722, the second with 4963242 |
| 2 | Find the line where each subroutine starts (`def_lines`) | `stage1` starts at line number 58 |
| 3 | Print the steps listed in the program's YAML file (`show_example`) | the heading of `stage1`, then `main = 6858369` and so on |
| 4 | If asked, run it again in the debugger, with a stop in each subroutine named (`debug`) | stops at line numbers 43, 60 and 73 |

**Why this way?** The printed numbers are those the program really used, not a second calculation that could differ. And the calculation stays short
and easy to read.

## 2. What every subroutine does

- `def_lines` (line 13). Reads a program's text and returns, for each subroutine, the line of its `def` and the line of its first statement.
  So the line numbers printed and the stops are right after any edit.
- `def_lines.walk` (line 16). Its inner part: goes through a list of statements, notes each `def`, and looks inside it for further ones.
- `record` (line 27). Runs the calculation once and returns the variables of every subroutine at the end of each of its calls.
- `record.at_return` (line 30). Its inner part, which Python calls at every call and return.
- `show_example` (line 39). Prints the steps. Which steps and variables, and the words beside them, come from the program's YAML file.
- `debug` (line 53). Runs the calculation in Python's debugger, stopped at its first line and in each subroutine named.

## 3. What a program must supply

- A main function with one input, such as `run(acc)`.
- In its YAML file, `example: steps:`. Each step has `in` (the subroutine), `call` (0 = its first call, 1 = the second; 0 if left out), `what` (a heading)
  and `values` (the variables to print, each with its meaning).
- In its YAML file, `texts:`, with `example_head`, `example_step`, `example_value`, `example_end` and `debug_head`.

`models/cordic/radix16b_model.yaml` is an example to copy. **The first statement of a subroutine where the debugger should stop must not define a
`lambda`** (a small function on one line): the debugger would stop there again at each use of it.

## 4. Words

| Word | Meaning |
|---|---|
| **module** | A Python file whose subroutines are used by other programs. |
| **statement** | One instruction of a program. |
| **docstring** | The text between triple quotes at the start of a file or subroutine: its description. |
| **breakpoint, stop** | A line at which the debugger halts and waits for your commands. |
| **frame** | Python's record of a subroutine that is running: its variables and its place in the program. |

## 5. Line by line

After an edit of the program, `vy tools/line_doc.py docs/step_by_step.md lib/step_by_step.py --update` corrects the line numbers here,
and lists the lines whose explanation has to be rewritten.

**1: `"""Shows one calculation of a program step by step, and runs it in the debugger. Used by the models in models/cordic/.`**

Starts the file's description: what it does and who uses it.

**2: ``The program gives its own file, its main function `run`, and its settings (a YAML file) with``**

What the program that uses it must supply (section 3).

**3: `  example: steps:  the steps to print (in: the function; call: which call of it, 0 = first; what; values: {variable: meaning})`**

The steps to print, and the parts of each step.

**4: `  texts:           example_head, example_step, example_value, example_end, debug_head`**

The texts to print, in which names such as `$var` are filled in.

**5: `Explained line by line: docs/step_by_step.md. Documents of such programs: docs/procedures/python_docs.md."""`**

Where this is explained, and the rules for such documents. The triple quotes end the description.

**6: `import ast, bdb, pdb, sys`**

Loads `ast`, which reads Python text; `bdb` and `pdb`, Python's debugger; and `sys`, used to ask Python for reports.

**7: `from pathlib import Path`**

Loads `Path`, used to read the program's text.

**8: `from string import Template`**

Loads `Template`, which fills in text containing `$name` placeholders.

**10: `setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)`**

Defines a small function that replaces each `$name` in a text by the value for `name` in a dictionary.

#### `def_lines` (line 13)

**13: `def def_lines(file):`**

Starts `def_lines`. Input: the file name of a program.

**14: `    """{function: (line of its def, line of its first statement)}; a function inside another is outer.inner."""`**

The description. A subroutine inside another gets both names, e.g. `record.at_return`.

**15: `    found = {}`**

Starts with an empty dictionary.

#### `def_lines.walk` (line 16)

**16: `    def walk(body, outer):`**

Starts the inner function. Inputs: a list of statements, and the name of the enclosing subroutine with a dot, or nothing at the top level.

**17: `        for n in body:`**

Goes through the statements.

**18: `            if isinstance(n, ast.ClassDef): walk(n.body, outer + n.name + '.')`**

Looks inside a class as well: its subroutines get the class's name in front, e.g. `Update.load_k` in `models/ldi_resonator/ldi_adapt1_model.py`.

**19: `            if isinstance(n, ast.FunctionDef):`**

Looks only at those that are a `def`.

**20: `                first = n.body[1] if ast.get_docstring(n) else n.body[0]`**

The first statement that does something: the second if the subroutine starts with a docstring, otherwise the first.

**21: `                found[outer + n.name] = n.lineno, first.lineno`**

Stores the two line numbers under the full name. Example: `stage1` gets 58 and 60.

**22: `                walk(n.body, outer + n.name + '.')`**

Looks for further subroutines inside this one.

**23: `    walk(ast.parse(Path(file).read_text()).body, '')`**

Reads the program's text, turns it into a list of statements, and starts `walk` on them.

**24: `    return found`**

Returns the dictionary.

#### `record` (line 27)

**27: `def record(run, value):`**

Starts `record`. Inputs: the calculation, as a function, and its input.

**28: `    """Do run(value); return {function: [its variables at the end of call 0, call 1, ...]}."""`**

The description of what is returned.

**29: `    calls = {}`**

Starts with an empty dictionary.

#### `record.at_return` (line 30)

**30: `    def at_return(frame, event, arg):`**

Starts the inner function. Inputs: the running subroutine, what happened, and the returned value, which is not used.

**31: `        if event == 'return' and frame.f_code.co_filename == run.__code__.co_filename:`**

Acts only when a subroutine ends, and only if it is in the same file as the calculation (not in numpy, for example).

**32: `            calls.setdefault(frame.f_code.co_qualname.replace('<locals>.', ''), []).append(dict(frame.f_locals))`**

Stores a copy of its variables under its name. `co_qualname` is the full name, from which `<locals>.` is removed. `setdefault` makes an empty list the first
time a name is seen, and `append` adds this call to it.

**33: `    sys.setprofile(at_return)`**

Asks Python to call `at_return` from now on.

**34: `    try: run(value)`**

Runs the calculation. Its result is not needed.

**35: `    finally: sys.setprofile(None)`**

Stops the reports again, even if the calculation failed.

**36: `    return calls`**

Returns the notes.

#### `show_example` (line 39)

**39: `def show_example(file, run, value, cfg, head, end):`**

Starts `show_example`. Inputs: the program's file name, its calculation and the input, its settings, and the values for the first and last lines printed.

**40: `    """Print every step of run(value): the names are the program's own variables, the numbers those of this run."""`**

The description.

**41: `    calls, lines, txt = record(run, value), def_lines(file), cfg['texts']`**

Three preparations: the notes of one run, the line numbers, and the texts.

**42: `    print(setTmplt(txt['example_head'], head))`**

Prints the first line, filled in with the values of `head`.

**43: `    plain = lambda v: [plain(k) for k in v] if isinstance(v, (list, tuple)) else v if isinstance(v, (str, dict, type(None))) else int(v)`**

Defines a small function that turns a value into plain numbers, so that 5 is printed and not `np.int64(5)`. For a list it does so for every item.
Text, dictionaries and `None` are printed as they are (2026-12-17, for a program whose values are names: `check_circlib.py` in verilogParse).

**44: `    for step in cfg['example']['steps']:`**

Goes through the steps listed in the settings.

**45: `        name = step['in']`**

The subroutine that this step is about.

**46: `        seen = calls[name][step.get('call', 0)]`**

Takes the notes of the right call of it.

**47: `        print(setTmplt(txt['example_step'], dict(name=name, line=lines[name][0], what=step['what'])))`**

Prints the step's heading.

**48: `        for var, meaning in step['values'].items():`**

Goes through the variables to show.

**49: `            print(setTmplt(txt['example_value'], dict(var=f'{var:>8s}', val=f'{plain(seen[var])!s:>12s}', meaning=meaning)))`**

Prints one variable: name, value, meaning. `>8s` and `>12s` put them at the right of columns 8 and 12 characters wide.

**50: `    print(setTmplt(txt['example_end'], end))`**

Prints the last line, filled in with the values of `end`.

#### `debug` (line 53)

**53: `def debug(file, run, value, stops, head):`**

Starts `debug`. Inputs as for `show_example`, with `stops`, the list of subroutines to stop in, and `head`, the text to print first.

**54: `    """Do run(value) in Python's debugger, stopped at the start of run and at each function named in stops."""`**

The description.

**55: `    lines, dbg = def_lines(file), pdb.Pdb()`**

Gets the line numbers, and makes a debugger.

**56: `    for name in stops: dbg.set_break(file, lines[name][1])`**

Sets a stop at the first statement of each subroutine in the list.

**57: `    print(setTmplt(head, dict(stops=', '.join(f'{s} ({lines[s][1]})' for s in stops))))`**

Prints the heading, with the stops and their line numbers.

**58: `    try: dbg.runcall(run, value)`**

Runs the calculation in the debugger, which halts at its first statement.

**59: `    except bdb.BdbQuit: pass`**

Typing `q` makes the debugger raise `BdbQuit`. It is caught here, so that the program ends quietly.
