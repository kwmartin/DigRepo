"""ply table cache (ply/yacc.py _cached_lrtable; designer, 2026-11-19).

For each grammar the pipeline builds -- pyverilog's Verilog parser and parse_ast's two start
symbols -- the tables loaded from the cache must equal the tables ply computes afresh, and a
changed grammar must get a different cache key.

    vy tests/test_ply_table_cache.py        (from verilogParse; plain asserts, no pytest needed)
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'lib'))

import ply.yacc as yacc          # noqa: E402

_built = []
_orig_cached = yacc._cached_lrtable


def _spy(grammar, log):
    """Record each grammar with its cached tables and freshly computed ones."""
    lr = _orig_cached(grammar, log)
    fresh = yacc.LRTable(grammar, log)
    _built.append((grammar, lr, fresh))
    return lr


def _build_all():
    from pyverilog.vparser.parser import VerilogParser
    VerilogParser(debug=False)
    import parse_ast
    for start in ('modules', 'module_def'):
        parse_ast._parser_cache.pop(start, None)
        parse_ast._get_parser(start)


def test_tables_equal_fresh():
    _build_all()            # fills the cache if empty (ply alters a grammar while building
                            # its tables, so fresh tables are compared on a new grammar below)
    yacc._cached_lrtable = _spy
    try:
        _build_all()
    finally:
        yacc._cached_lrtable = _orig_cached
    assert len(_built) == 3, len(_built)
    for grammar, lr, fresh in _built:
        assert lr.lr_action == fresh.lr_action, grammar.Start
        assert lr.lr_goto == fresh.lr_goto, grammar.Start
        assert lr.lr_productions is grammar.Productions
    assert len({yacc._grammar_key(g) for g, _, _ in _built}) == 3


def test_key_follows_grammar():
    grammar = _built[0][0]
    key = yacc._grammar_key(grammar)
    p = next(p for p in grammar.Productions if p is not None)
    saved = p.prod
    p.prod = saved + ('EXTRA',)
    try:
        assert yacc._grammar_key(grammar) != key
    finally:
        p.prod = saved
    assert yacc._grammar_key(grammar) == key


if __name__ == '__main__':
    test_tables_equal_fresh()
    test_key_follows_grammar()
    print('2 tests passed')
