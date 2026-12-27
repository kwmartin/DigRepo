"""Shows one calculation of a program step by step, and runs it in the debugger. Used by the models in models/cordic/.
The program gives its own file, its main function `run`, and its settings (a YAML file) with
  example: steps:  the steps to print (in: the function; call: which call of it, 0 = first; what; values: {variable: meaning})
  texts:           example_head, example_step, example_value, example_end, debug_head
Explained line by line: docs/step_by_step.md. Documents of such programs: docs/procedures/python_docs.md."""
import ast, bdb, pdb, sys
from pathlib import Path
from string import Template

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)


def def_lines(file):
    """{function: (line of its def, line of its first statement)}; a function inside another is outer.inner."""
    found = {}
    def walk(body, outer):
        for n in body:
            if isinstance(n, ast.ClassDef): walk(n.body, outer + n.name + '.')
            if isinstance(n, ast.FunctionDef):
                first = n.body[1] if ast.get_docstring(n) else n.body[0]
                found[outer + n.name] = n.lineno, first.lineno
                walk(n.body, outer + n.name + '.')
    walk(ast.parse(Path(file).read_text()).body, '')
    return found


def record(run, value):
    """Do run(value); return {function: [its variables at the end of call 0, call 1, ...]}."""
    calls = {}
    def at_return(frame, event, arg):
        if event == 'return' and frame.f_code.co_filename == run.__code__.co_filename:
            calls.setdefault(frame.f_code.co_qualname.replace('<locals>.', ''), []).append(dict(frame.f_locals))
    sys.setprofile(at_return)
    try: run(value)
    finally: sys.setprofile(None)
    return calls


def show_example(file, run, value, cfg, head, end):
    """Print every step of run(value): the names are the program's own variables, the numbers those of this run."""
    calls, lines, txt = record(run, value), def_lines(file), cfg['texts']
    print(setTmplt(txt['example_head'], head))
    plain = lambda v: [plain(k) for k in v] if isinstance(v, (list, tuple)) else v if isinstance(v, (str, dict, type(None))) else int(v)
    for step in cfg['example']['steps']:
        name = step['in']
        seen = calls[name][step.get('call', 0)]
        print(setTmplt(txt['example_step'], dict(name=name, line=lines[name][0], what=step['what'])))
        for var, meaning in step['values'].items():
            print(setTmplt(txt['example_value'], dict(var=f'{var:>8s}', val=f'{plain(seen[var])!s:>12s}', meaning=meaning)))
    print(setTmplt(txt['example_end'], end))


def debug(file, run, value, stops, head):
    """Do run(value) in Python's debugger, stopped at the start of run and at each function named in stops."""
    lines, dbg = def_lines(file), pdb.Pdb()
    for name in stops: dbg.set_break(file, lines[name][1])
    print(setTmplt(head, dict(stops=', '.join(f'{s} ({lines[s][1]})' for s in stops))))
    try: dbg.runcall(run, value)
    except bdb.BdbQuit: pass
