#!/usr/bin/env python3
"""Delete instance MODEL values that only repeat their symbol's default (designer, 2026-11-25).

xschem writes an instance's Verilog line as `@MODEL ... @name (...)`: the instance's own MODEL
attribute, else the symbol's template value. An own MODEL equal to the template changes nothing
today, but it is copied with the instance into new schematics, and once the symbol is swapped it
makes the parent call the old cell's module (TST_COEFF_MLTPLY, 2026-11-25). This deletes every
such redundant value, so the symbol's default is used.

    vy strip_instance_models.py                 # dry run over the whole library
    vy strip_instance_models.py --apply         # write the changes
    vy strip_instance_models.py A.sch B.sch     # only these schematics (with or without --apply)

Only redundant values are deleted. A MODEL that differs from the symbol's is never touched: on a
digital cell with a schematic it is listed as an error (lib/model_check.py stops digital runs on
it); on a leaf cell (another size or variant) or an analog cell (designer, 2026-11-25) it is
normally intended, and is only counted. A schematic that is not
committed in git, or has uncommitted changes, is left alone and listed, so every change made here
can be undone with git. Text: strip_instance_models.yaml. How-to: docs/Instance_MODEL.md.
"""
from __future__ import annotations

import run_watch
run_watch.install()      # reports repeated reads and slow steps: docs/run_watch.md
import argparse
import re
import subprocess
import sys
from pathlib import Path
from lib.folders import local
from string import Template

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib.model_check import _symbol_model                      # noqa: E402
from lib.sim_common import find_sch_for_sym, parse_xschem_lib_paths  # noqa: E402
from lib.sim_kind import _sym_file, is_analog_cell             # noqa: E402
from lib.wiring_caps import is_primitive_sym                   # noqa: E402

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())
MSG = CFG['msg']

_INST_START = re.compile(r'^C \{([^}]+)\}[^{\n]*\{', re.MULTILINE)
_NAME_RE = re.compile(r'(?:^|\s)name=([^\s}]+)')
# MODEL=<value> as one attribute: preceded by start or white space, an unquoted value
_MODEL_RE = re.compile(r'(^|\s)MODEL=([^\s"\\{}]+)(?=\s|$)')
_ANY_MODEL_RE = re.compile(r'(?:^|\s)MODEL=')
# A line starting another schematic object: an attribute block whose braces don't balance (e.g. a
# title written {{name=l1 ...}) runs into the next objects -- such a block is skipped, not followed
_NEXT_OBJECT_RE = re.compile(r'\n(?:[CNLBTPAKSGEFV] |v \{)')


def _props_end(text: str, start: int) -> int:
    """Index of the '}' closing the attribute block whose '{' is at text[start - 1]."""
    depth, i = 1, start
    while i < len(text):
        c = text[i]
        if c == '\\':
            i += 2
            continue
        if c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return -1


_ANALOG: dict[Path, bool] = {}            # schematic -> is_analog_cell, shared by all files


def scan(text: str, sch: Path, lib_paths: list[str]) -> tuple[str, dict]:
    """(text with redundant instance MODELs deleted, what was found)."""
    out, pos = [], 0
    res = {'deleted': 0, 'wrong': [], 'variant': 0, 'unquoted': [], 'nosym': 0, 'malformed': 0}
    for m in _INST_START.finditer(text):
        a = m.end()
        if a < pos:
            continue                       # inside the block of an instance just changed
        b = _props_end(text, a)
        if b < 0 or _NEXT_OBJECT_RE.search(text, a, b):
            res['malformed'] += 1          # unbalanced braces: leave it, go on with the next line
            continue
        props = text[a:b]
        if not _ANY_MODEL_RE.search(props):
            continue
        ref = m.group(1)
        line = text.count('\n', 0, m.start()) + 1
        nm = _NAME_RE.search(props)
        info = {'sch': str(sch), 'line': line, 'inst': nm.group(1) if nm else '?', 'sym': ref}
        own = _MODEL_RE.search(props)
        if own is None:
            res['unquoted'].append(info)
            continue
        sym = _sym_file(ref, lib_paths)
        if sym is None:
            res['nosym'] += 1
            continue
        sym_model = _symbol_model(sym)
        model = own.group(2)
        if sym_model is None:
            continue                       # the instance's MODEL is the only one: keep it
        if model != sym_model:
            child = None if is_primitive_sym(str(sym)) else find_sch_for_sym(sym)
            if child is not None and not is_analog_cell(child, lib_paths, find_sch_for_sym, _ANALOG):
                res['wrong'].append(dict(info, model=model, sym_model=sym_model))
            else:
                res['variant'] += 1
            continue
        # Delete " MODEL=x" (the white space before it too; at the start, the one after it)
        s, e = own.start(), own.end()
        if own.group(1) == '' and e < len(props) and props[e].isspace():
            e += 1
        out.append(text[pos:a] + props[:s] + props[e:])
        pos = b
        res['deleted'] += 1
    out.append(text[pos:])
    return ''.join(out), res


def _git_state(root: Path) -> tuple[set[Path], set[Path]]:
    """(tracked files, files with uncommitted changes) of the git repository at root."""
    def run(*args):
        return subprocess.run(['git', '-C', str(root), *args], capture_output=True,
                              text=True, check=True).stdout.splitlines()
    top = Path(run('rev-parse', '--show-toplevel')[0])
    tracked = {(top / p).resolve() for p in run('ls-files')}
    dirty = {(top / ln[3:].split(' -> ')[-1]).resolve() for ln in run('status', '--porcelain')}
    return tracked, dirty


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('sch', nargs='*', type=Path, help='schematics (default: the whole library)')
    ap.add_argument('--apply', action='store_true', help='write the changes (default: dry run)')
    args = ap.parse_args(argv)

    library = local(CFG['library'])
    if args.sch:
        files = [p.resolve() for p in args.sch]
    else:
        files = sorted(p.resolve() for p in library.rglob('*.sch')
                       if not set(p.relative_to(library).parts[:-1]) & set(CFG['skip_dirs']))
    lib_paths = parse_xschem_lib_paths()
    tracked, dirty = _git_state(library)

    changed, skipped, wrong, unquoted = [], [], [], []
    variant = nosym = malformed = 0
    for sch in files:
        text = sch.read_text(encoding='utf-8', errors='surrogateescape')
        new, res = scan(text, sch, lib_paths)
        wrong += res['wrong']
        unquoted += res['unquoted']
        variant += res['variant']
        nosym += res['nosym']
        malformed += res['malformed']
        if not res['deleted']:
            continue
        if sch not in tracked or sch in dirty:
            skipped.append((sch, res['deleted']))
            continue
        changed.append((sch, res['deleted']))
        if args.apply:
            sch.write_text(new, encoding='utf-8', errors='surrogateescape')

    lines = [setTmplt(MSG['title'], {'library': library, 'n_sch': len(files)}),
             MSG['mode_apply'] if args.apply else MSG['mode_dry'], '']
    rel = lambda p: str(Path(p).relative_to(library)) if Path(p).is_relative_to(library) else str(p)
    file_msg = MSG['file'] if args.apply else MSG['file_dry']
    lines += [setTmplt(file_msg, {'sch': rel(s), 'n': n}) for s, n in changed]
    n_del = sum(n for _, n in changed)
    lines.append(setTmplt(MSG['total'], {'n_del': n_del, 'n_files': len(changed)})
                 if changed else MSG['none'])
    if skipped:
        lines += ['', setTmplt(MSG['skipped_head'], {'n': len(skipped),
                                                    'n_del': sum(n for _, n in skipped)})]
        lines += [setTmplt(MSG['skipped'], {'sch': rel(s), 'n': n}) for s, n in skipped]
    if wrong:
        lines += ['', setTmplt(MSG['wrong_head'], {'n': len(wrong)})]
        lines += [setTmplt(MSG['wrong_template' if w['model'] == Path(w['sym']).stem else 'wrong'],
                           dict(w, sch=rel(w['sch']))) for w in wrong]
    if unquoted:
        lines += ['', setTmplt(MSG['unquoted_head'], {'n': len(unquoted)})]
        lines += [setTmplt(MSG['unquoted'], dict(u, sch=rel(u['sch']))) for u in unquoted]
    lines += ['', setTmplt(MSG['variant'], {'n': variant})]
    if nosym:
        lines.append(setTmplt(MSG['nosym'], {'n': nosym}))
    if malformed:
        lines.append(setTmplt(MSG['malformed'], {'n': malformed}))
    print('\n'.join(lines))
    return 0


if __name__ == '__main__':
    sys.exit(main())
