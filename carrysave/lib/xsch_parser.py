"""Reads xschem schematic (.sch) and symbol (.sym) files with a PLY lexer and grammar, and writes them back.
It reads the records v, G, K, V, S, F, E, N, C, T, B, L, P and A; a file with an embedded symbol ([ ]) is reported as unsupported.
Settings and texts: xsch_parser.yaml. Explained: docs/xsch_parser.md. The language it starts: docs/schem_transforms.md section 5.
Run from the project root: no path = check the whole library; a folder = check it; a file = every step of reading it."""

import argparse, re, sys, time
from pathlib import Path
from string import Template

import yaml
import ply.lex as lex
import ply.yacc as yacc

lib_dir = Path.cwd() / 'lib'
sys.path.insert(0, str(lib_dir))
from copy_folders import load_cfg
import step_by_step as sbs

CFG = load_cfg(Path(__file__).with_suffix('.yaml'))
setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
RECORDS = {rec: dict(spec, fields=re.findall(r'\$(\w+)', spec['template'])) for rec, spec in CFG['records'].items()}
TYPE_OF = {rec: spec['item'].upper() for rec, spec in RECORDS.items()}       # 'N' -> 'WIRE'
ATTR = re.compile(r'(\w+)\s*=\s*("(?:\\.|[^"\\])*"|\S*)')                    # key=value, the value quoted or up to a space


class ParseError(Exception):
    """A file that the lexer or the grammar cannot read; the message names the line."""


class Unsupported(ParseError):
    """A file with a record the parser does not read yet (CFG later:)."""


# ---- the lexer: text -> tokens ----
tokens = ('PROP', 'NUM', 'NL') + tuple(sorted(set(TYPE_OF.values())))
t_ignore = ' \t'


def t_PROP(t):
    r'\{(?:\\[\s\S]|[^\\}])*\}'
    t.lexer.lineno += t.value.count('\n')
    t.value = t.value[1:-1]
    return t


def t_NUM(t):
    r'[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?'
    return t


def t_NL(t):
    r'(?:[^\n{]*\})?[ \t]*\n+'
    t.lexer.lineno += t.value.count('\n')
    return t


def t_VERSION(t):
    r'[A-Za-z\[\]]'
    if t.value in CFG['later']: raise Unsupported(f'line {t.lineno}: record {t.value} is not read yet')
    if t.value not in TYPE_OF: raise ParseError(f'line {t.lineno}: unknown record {t.value}')
    t.type = TYPE_OF[t.value]
    return t


def t_error(t):
    raise ParseError(f'line {t.lineno}: unexpected character {t.value[0]!r}')


# ---- the grammar: tokens -> records ----
def p_file(p):
    'file : records'
    p[0] = p[1]


def p_records_more(p):
    'records : records record'
    p[1].append(p[2])
    p[0] = p[1]


def p_records_one(p):
    'records : record'
    p[0] = [p[1]]


def p_record(p):
    '''record : VERSION PROP NL
              | GLOBAL PROP NL
              | WIRE NUM NUM NUM NUM PROP NL
              | INSTANCE PROP NUM NUM NUM NUM PROP NL
              | TEXT PROP NUM NUM NUM NUM NUM NUM PROP NL
              | BOX NUM NUM NUM NUM NUM PROP NL
              | LINE NUM NUM NUM NUM NUM PROP NL
              | ARC NUM NUM NUM NUM NUM NUM PROP NL
              | POLYGON NUM NUM numbers PROP NL'''
    p[0] = make_item(p)


def p_numbers_more(p):
    'numbers : numbers NUM'
    p[1].append(p[2])
    p[0] = p[1]


def p_numbers_one(p):
    'numbers : NUM'
    p[0] = [p[1]]


def p_error(tok):
    if tok is None: raise ParseError('unexpected end of file')
    raise ParseError(f'line {tok.lineno}: unexpected {tok.type} {tok.value!r}')


def make_item(p):
    """One record as a dict: its letter, item name, fields named by its template, line, and raw text."""
    rec = p[1]
    last = len(p) - 1
    values = [p[k] for k in range(2, last)]
    if rec == 'P' and len(values[2]) != 2 * int(values[1]): raise ParseError(f'line {p.lineno(1)}: polygon of {values[1]} points has {len(values[2])} numbers')
    item = dict(rec=rec, item=RECORDS[rec]['item'])
    item.update(zip(RECORDS[rec]['fields'], values))
    start = p.lexpos(1)
    end = p.lexpos(last) + len(p[last])
    item['line'] = p.lineno(1)
    item['raw'] = p.lexer.lexdata[start:end]
    return item


LEXER = lex.lex()
PARSER = yacc.yacc(write_tables=False, debug=False)


# ---- reading, writing, checking ----
def tokens_of(text):
    """The tokens of a text, for showing the lexer at work (parse() does not need it)."""
    lx = LEXER.clone()
    lx.lineno = 1
    lx.input(text)
    toks = list(iter(lx.token, None))
    n = len(toks)
    end = next(k for k, t in enumerate(toks) if t.type == 'NL')
    first = [f'{t.type}:{t.value}' for t in toks[:end]]
    return toks


def parse(text):
    """Read one file's text; return its records, a list of dicts in file order. Raises ParseError."""
    LEXER.lineno = 1
    missing = not text.endswith('\n')
    padded = text + '\n' if missing else text
    items = PARSER.parse(padded, lexer=LEXER)
    if missing: items[-1]['raw'] = items[-1]['raw'][:-1]
    n = len(items)
    kinds = ''.join([i['rec'] for i in items])
    return items


def attrs(prop):
    """The key=value pairs of a property string, as a dict; quotes around a value are kept."""
    pairs = dict(ATTR.findall(prop))
    return pairs


def write(items):
    """The canonical text of the records: each record's template filled from its fields, one record per line."""
    flat = [{k: ' '.join(v) if isinstance(v, list) else v for k, v in i.items()} for i in items]
    lines = [setTmplt(RECORDS[i['rec']]['template'], i) for i in flat]
    n = len(lines)
    text = '\n'.join(lines) + '\n'
    return text


def fields(items):
    """The records without line and raw text: what must stay the same when a file is written and read again."""
    return [{k: v for k, v in i.items() if k not in ('line', 'raw')} for i in items]


def round_trip(text, items):
    """Three checks of one file: the raw texts tile it; reading the written text gives the same records; byte-identical."""
    canon = write(items)
    raws = [i['raw'] for i in items]
    tiles = int(''.join(raws) == text)
    again = parse(canon)
    same = int(fields(again) == fields(items))
    identical = int(canon == text)
    return dict(tiles=tiles, same=same, identical=identical)


def verdict(text):
    """The verdict on one file's text (the first of CFG verdicts: that applies) and a detail, e.g. the error message."""
    if not text.startswith('v '): return 'foreign', text[:20].split('\n')[0]
    try:
        items = parse(text)
    except Unsupported as err:
        return 'unsupported', str(err)
    except ParseError as err:
        return 'error', str(err)
    checks = round_trip(text, items)
    if not checks['tiles']: return 'gaps', ''
    if not checks['same']: return 'changed', ''
    return ('canonical' if checks['identical'] else 'spacing'), ''


def check_tree(root):
    """Read every .sch and .sym under root; print how many files get each verdict; write the report YAML."""
    t0 = time.time()
    files = sorted(p for p in root.rglob('*') if p.suffix in ('.sch', '.sym') and p.is_file())
    found = {name: [] for name in CFG['verdicts']}
    for path in files:
        text = path.read_text(errors='surrogateescape')
        name, detail = verdict(text)
        found[name].append(f'{path.relative_to(root)}  {detail}'.strip())
    secs = f'{time.time() - t0:.1f}'
    print(setTmplt(CFG['texts']['summary_head'], dict(files=len(files), root=root, secs=secs)))
    for name, meaning in CFG['verdicts'].items():
        print(setTmplt(CFG['texts']['summary_row'], dict(count=f'{len(found[name]):6d}', verdict=f'{name}: {meaning}')))
    report = Path(CFG['report'])
    report.parent.mkdir(parents=True, exist_ok=True)
    keep = CFG['report_files']
    summary = {name: dict(count=len(paths), meaning=CFG['verdicts'][name], files=paths[:keep]) for name, paths in found.items()}
    report.write_text(yaml.safe_dump(dict(root=str(root), files=len(files), seconds=float(secs), verdicts=summary), sort_keys=False))
    print(setTmplt(CFG['texts']['summary_end'], dict(report=report)))
    return found


def run(text):
    """The example chain for one text: its tokens, its records, every record's key=value pairs, the round-trip checks."""
    toks = tokens_of(text)
    items = parse(text)
    pairs = [attrs(i['prop']) for i in items]
    checks = round_trip(text, items)
    return checks


# ---- the program ----
def main():
    """No path or a folder: check every file. A file (or --example, or --debug alone: the example): every step of reading it."""
    ap = argparse.ArgumentParser(description='Reads xschem .sch and .sym files with PLY: docs/xsch_parser.md')
    ap.add_argument('path', nargs='?', help='a .sch or .sym file: print every step of reading it; a folder: check every file in it '
                                            '(default: the library of xsch_parser.yaml)')
    ap.add_argument('--example', action='store_true', help="print every step of reading the YAML's example")
    ap.add_argument('--debug', action='store_true', help='then step through it in the debugger (without a file: the example)')
    ap.add_argument('--stops', default=','.join(CFG['example']['stops']), help='functions to stop in, separated by commas')
    a = ap.parse_args()
    path = Path(a.path) if a.path else None
    if not (a.debug or a.example) and (path is None or path.is_dir()): return check_tree(path or Path(CFG['library']))
    text = path.read_text(errors='surrogateescape') if path else CFG['example']['text']
    stops = [s for s in a.stops.split(',') if s]
    unknown = [s for s in stops if s not in sbs.def_lines(__file__)]
    if unknown: ap.error(f'no function {", ".join(unknown)}; there are: {", ".join(sbs.def_lines(__file__))}')
    found = verdict(text)
    if found[0] in ('foreign', 'unsupported', 'error'): ap.exit(1, f'{found[0]}: {found[1]}\n')
    sbs.show_example(__file__, run, text, CFG, dict(chars=len(text)), dict(verdict=found[0]))
    if a.debug: sbs.debug(__file__, run, text, stops, CFG['texts']['debug_head'])


if __name__ == '__main__':
    main()
