'''
Take ast output (save.ast currently in .xschem/ast_modules) as produced by Ply parser
(https://github.com/dabeaz/ply), (unfortunately no longer supported, should be re-done using
PyParsing - https://github.com/pyparsing/pyparsing), and produce close to final output (circMods.yml
also currently stored in .xschem/ast_modules) which is close to (but need additional transformation
using cnvrt2jsime.py) to produce final yml files capturing hierarchical structures emphasizing bus
connections
'''

import os
from pathlib import Path
import sys
from ply.lex import lex
from ply.lex import TOKEN
from ply.yacc import yacc
import yaml
import json
import re

try:
    import debugpy
except ImportError:
    debugpy = None

import lib.glbls as glbls
import circuit_lookup
from lib.glbls import rd_file, wrt_file, rd_yml, wrt_yml, wrtyml
from lib.utils import *
from lib.IOyaml import *

import argparse
import difflib
import inspect
sys.path.insert(100,'/home/Dropbox/programming/Python/lib/')
from import_lib import import_filename

gtsrc = lambda fn: inspect.getsource(fn)
gtsig = lambda fn: inspect.signature(fn)
gtprms = lambda fn: list(inspect.signature(fn).parameters.items())

# Power-supply port names: pyverilog sometimes groups adjacent identifiers in a
# port argument list as a Concat (e.g. "IP, IN" → Concat(IP, IN)).  For power
# supplies that grouping is intentional; for data signals it must be expanded.
_PS_PORT_NAMES = frozenset({'VDD', 'VSS', 'GND', 'GNDD', 'VCC', 'AVDD', 'AVSS'})

# xschem bit-blasts bus port connections into brace-lists of individually
# numbered signals (e.g. {FRQ33,...,FRQ0}), which is genuine Verilog Concat
# syntax -- there is no upstream reconstruction into a Partselect. Matches a
# trailing bit number so segments can be checked against a declared bus width.
_BIT_SUFFIX_RE = re.compile(r'^([A-Za-z_][A-Za-z0-9_]*?)(\d+)$')


def _decl_width(decl):
    """Return (msb, lsb) for a Wire/Reg decl or io_port with a real declared
    width, else None. decl_sig's 'width' is a wrapped {'kind':'width',...}
    dict; io_port's 'width' is already the flat [msb, lsb] value list --
    normalize both.
    """
    w = decl.get('width')
    if isinstance(w, dict) and w.get('kind') == 'width':
        w = w.get('width')
    if not (isinstance(w, (list, tuple)) and len(w) == 2):
        return None
    try:
        return (int(w[0]['value']), int(w[1]['value']))
    except (KeyError, TypeError, ValueError):
        return None


def _collapse_bitblast_bus(sgmnts, wires):
    """If every segment is a plain ident '<prefix><bitnum>' for one common
    prefix, and that prefix is a declared bus (in `wires`) whose bit numbers
    run msb..lsb across exactly these segments in order, return a synthetic
    slice node for the whole bus. Otherwise return None.
    """
    if not sgmnts:
        return None
    # A run of two or more bit selects of one declared bus, descending by one
    # ({C[47], C[46], ..., C[24]}, a packed 2-d entry C[1][23:0] after
    # flattening) is the slice C[47:24], also when it is only part of the bus
    # (2026-12-04, plan wide-nodes-swift-sim-2026-12-04.md: uncollapsed, an
    # output group became a wire assigned the wrong way round).
    if len(sgmnts) >= 2 and all(isinstance(sg, dict) and sg.get('kind') == 'bit'
                                and len(sg.get('sgmnts') or []) == 1
                                and isinstance(sg['sgmnts'][0], int) for sg in sgmnts):
        name = sgmnts[0].get('name')
        bits = [sg['sgmnts'][0] for sg in sgmnts]
        width = wires.get(name)
        if (width is not None and width[0] >= width[1]
                and all(sg.get('name') == name for sg in sgmnts)
                and bits == list(range(bits[0], bits[0] - len(bits), -1))
                and width[1] <= bits[-1] and bits[0] <= width[0]):
            return {'kind': 'slice', 'name': name, 'sgmnts': [bits[0], bits[-1]]}
        return None
    if not all(isinstance(sg, dict) and sg.get('kind') == 'ident'
               for sg in sgmnts):
        return None

    parsed = []
    for sg in sgmnts:
        m = _BIT_SUFFIX_RE.match(sg['name'])
        if not m:
            return None
        parsed.append((m.group(1), int(m.group(2))))

    prefix = parsed[0][0]
    if any(p != prefix for p, _ in parsed):
        return None

    width = wires.get(prefix)
    if width is None:
        return None
    msb, lsb = width
    expected = list(range(msb, lsb - 1, -1)) if msb >= lsb else list(range(msb, lsb + 1))
    if [n for _, n in parsed] != expected:
        return None

    return {'kind': 'slice', 'name': prefix, 'sgmnts': [msb, lsb]}


def _segment_width(sg, wires):
    """Return the bit width of one concat segment, or None if it can't be
    determined (caller should fall back to explode rather than guess)."""
    if not isinstance(sg, dict):
        return None
    kind = sg.get('kind')
    if kind == 'ident':
        w = wires.get(sg.get('name', ''))
        if w is not None:
            msb, lsb = w
            return abs(msb - lsb) + 1
        return 1
    if kind == 'bit':
        return 1
    if kind == 'slice':
        sgs = sg.get('sgmnts')
        if isinstance(sgs, (list, tuple)) and len(sgs) == 2:
            try:
                msb, lsb = int(sgs[0]), int(sgs[1])
                return abs(msb - lsb) + 1
            except (TypeError, ValueError):
                return None
    return None


def _fresh_concat_wire_name(base, wires, used_names):
    """Return a wire name not already used as a declared bus or by an earlier
    synthesized concat wire in this module."""
    name = f'__concat_{base}'
    n = 0
    while name in wires or name in used_names:
        n += 1
        name = f'__concat_{base}_{n}'
    used_names.add(name)
    return name


def _mod_instance_list(mod):
    """Return the module's top-level instance/behavior list (whichever of
    'behav_blcks'/'components' actually holds one -- see _resolve_instance_concats),
    creating an empty list under 'components' if neither currently does (e.g.
    the grammar's `components: {}` default-empty-dict case)."""
    for key in ('behav_blcks', 'components'):
        val = mod.get(key)
        if isinstance(val, list):
            return val
    mod['components'] = []
    return mod['components']


def _resolve_concat_port(prt, node, wires, mod, inst, port_index, used_names):
    """Decide what a concat-kind port connection actually is, using the
    module's declared bus widths (`wires`) -- not a hardcoded signal name.
    Returns a list of port dicts to splice in place of `prt`.
    """
    sgmnts = node.get('sgmnts', [])

    if all(isinstance(sg, dict) and sg.get('name', '') in _PS_PORT_NAMES
           for sg in sgmnts):
        return [prt]                                    # power bundle: keep whole

    collapsed = _collapse_bitblast_bus(sgmnts, wires)
    if collapsed is not None:
        return [{'port': prt.get('port'), 'node': collapsed}]   # bit-blasted bus: one slice

    # Positional multi-pin symbol group (e.g. xschem pin pair "IP,IN" or
    # "CP,CN" in a latch symbol).  These are not Verilog value expressions;
    # each segment must map to a separate child module port.  Keep the
    # concat intact so downstream tools can expand it using the symbol/module
    # pin order.  This applies only to positional arguments (port: None) where
    # every segment is a simple scalar identifier.
    # One net repeated ({Z,Z,...,Z}) is a replication onto one bus port, never a
    # pin group (2026-12-04: KM_REGS24 SET_[23:0] in LDI_RSNTR4 got 24 ports).
    # The same holds when only some nets repeat: CORDIC_ANGLEB's CSA_D input
    # {K13,MS,MS,...,K2,K1,T3,O,Z,...} got 24 ports, which put its SUM on MS
    # (2026-12-17). A pin group names each net once.
    names = [sg.get('name') for sg in sgmnts if isinstance(sg, dict)]
    repeated = len(set(names)) < len(names)
    if prt.get('port') in (None, 'None') and not repeated and all(
            isinstance(sg, dict) and sg.get('kind') == 'ident' for sg in sgmnts):
        return [prt]

    # Genuine concatenation expression (e.g. {C1R, ADDR1R_[15:0]}) used as a
    # port-connection value. In real Verilog a positional argument always maps
    # to exactly one port regardless of expression complexity -- it never fans
    # out across multiple ports the way a merged power-pin bundle does.
    # Synthesize a hidden internal wire sized to the concat's total width,
    # assign it from the original segments (reusing the already-working
    # rvalue-concat evaluation path: RValueYAML -> Expr.concat -> joinBts),
    # and connect that ONE wire to the port instead of exploding per-segment.
    widths = [_segment_width(sg, wires) for sg in sgmnts]
    if sgmnts and all(w is not None for w in widths):
        total = sum(widths)
        inst_name = inst.get('name', 'inst') if isinstance(inst, dict) else 'inst'
        wire_name = _fresh_concat_wire_name(f'{inst_name}_{port_index}', wires, used_names)
        wires[wire_name] = (total - 1, 0)

        decls = mod.setdefault('decls', [])
        if not isinstance(decls, list):
            decls = mod['decls'] = []
        decls.append([{
            'kind': 'Wire', 'name': wire_name, 'signed': 'False',
            'width': {'kind': 'width', 'width': [
                {'kind': 'int', 'value': total - 1},
                {'kind': 'int', 'value': 0},
            ]},
            'length': [],
        }])

        _mod_instance_list(mod).append({
            'kind': 'assign',
            'lvalue': {'kind': 'ident', 'name': wire_name},
            'rvalue': {'concats': list(sgmnts)},
            'delay': 0,
        })

        return [{'port': prt.get('port'), 'node': {'kind': 'ident', 'name': wire_name}}]

    # A segment's width couldn't be determined -- fall back to the old
    # (imperfect but previously-working) explode behavior rather than guessing.
    return [{'port': prt.get('port'), 'node': sg} for sg in sgmnts]


def _resolve_instance_concats(mod):
    """Resolve every instance's concat-kind port connections for one fully-
    parsed module. p_instance (fired per-instance) doesn't have access to the
    module's own bus declarations, which is what's needed to tell a
    bit-blasted bus apart from a genuine multi-signal concat -- so this runs
    once per module, after decls/io_ports and instances are both available.

    Bus widths can come from either the module's port list (e.g. a bus
    passed straight through, `input wire [33:0] FRQ`) or its internal
    Wire/Reg decls -- both are checked. `decls` is a list of decl-groups
    (each itself a list of decl_items), so it's flattened first.
    """
    wires = {}
    flat_decls = [d for grp in (mod.get('decls') or []) for d in
                  (grp if isinstance(grp, list) else [grp])]
    for decl in (mod.get('io_ports') or []) + flat_decls:
        if isinstance(decl, dict) and decl.get('kind') in ('Wire', 'Reg'):
            width = _decl_width(decl)
            if width is not None:
                wires[decl['name']] = width

    # Synthesized concat wires are also valid first-class wires for the purposes
    # of bus-width inference, because an earlier instance may have created a
    # hidden wire that a later instance references by name.  Include them so
    # _segment_width can resolve widths that depend on them.
    for blk_list in (mod.get('components'), mod.get('behav_blcks')):
        if not isinstance(blk_list, list):
            continue
        for inst in blk_list:
            if not (isinstance(inst, dict) and inst.get('kind') == 'instance'
                    and isinstance(inst.get('ports'), list)):
                continue
            for prt in inst['ports']:
                if not isinstance(prt, dict):
                    continue
                node = prt.get('node')
                if isinstance(node, dict) and node.get('kind') == 'ident':
                    nm = node.get('name', '')
                    if nm.startswith('__concat_'):
                        wires.setdefault(nm, (0, 0))

    used_names = set()
    for blk_list in (mod.get('components'), mod.get('behav_blcks')):
        if not isinstance(blk_list, list):
            continue
        for inst in blk_list:
            if not (isinstance(inst, dict) and 'ports' in inst
                    and inst.get('kind') != 'gate'):
                continue
            new_ports = []
            for port_index, prt in enumerate(inst['ports']):
                node = prt.get('node') if isinstance(prt, dict) else None
                if isinstance(node, dict) and node.get('kind') == 'concat':
                    new_ports.extend(_resolve_concat_port(
                        prt, node, wires, mod, inst, port_index, used_names))
                else:
                    new_ports.append(prt)
            inst['ports'] = new_ports
    return mod

def gtfile(ob):
    fl = None
    try:
        fl = inspect.getfile(ob)
    except TypeError:
        fl = inspect.getfile(type(ob))
    return fl

# Set up a logging object
import logging
logging.basicConfig(
    level = logging.DEBUG,
    filename = "parselog.txt",
    filemode = "w",
    format = "%(filename)10s:%(lineno)4d:%(message)s"
)
log = logging.getLogger()

import pprint
pppp = pprint.PrettyPrinter(indent=2)
def pr(obj):
    pprint.PrettyPrinter(indent=2).pprint(obj)

from debug_helpers import *
from lib.lambda_fncts import *

states = (
  ('string','exclusive'),
)

# --- Tokenizer

# All tokens must be named in advance.
tokens = ( 'COMMA', 'PLUS', 'MINUS', 'TIMES', 'DIVIDE', 'LPAREN', 'RPAREN', 'COLON', 'DOT',
           'NAME', 'NUMBER', 'PORT', 'PORTARG', 'POINTER', 'CONCAT', 'LCONCAT', 'STRINGCNST', 'INTCNST', 'AT',
           'FLOATCNST', 'CONSTANT', 'IDENT', 'PARTSLCT','MODULE', 'IOPORT', 'OUTPUT', 'INPUT', 'INOUT', 'WIRE',
           'REG', 'WIDTH', 'DECL', 'INTEGER', 'REAL', 'INSTLST', 'PARAMARG', 'PARAMLST', 'INSTANCE', 'PORTLST',
           'TRUE', 'FALSE', 'PARAM', 'LOCALPARAM', 'TIMEOP', 'DIVIDEOP', 'SOURCE', 'DESCRIPT', 'DISABLE',
           'LSHIFT', 'RSHIFT', 'LSHIFTA', 'RSHIFTA',
           'NOT', 'OR', 'AND', 'NOR', 'NAND', 'XOR', 'XNOR',
           'PLUSOP', 'MINUSOP', 'STRING', 'SYSTRING',
           'LOR', 'LAND',
           'UNOT', 'ULNOT', 'UOR', 'UAND', 'UMINUS',
           # 'UNOTOP', 'ULNOTOP', 'UOROP', 'UANDOP',
           'LBRACE', 'RBRACE', 'SYSTCALL',
           'LENGTH', 'DIMENSIONS', 'C_FLOAT', 'DEC', 'DELAYSTMNT', 'DELAYRF', 'ASSIGNLST', 'ASSIGN', 'DEASSIGN',
           'NAB_C', 'LVAL', 'RVAL', 'SPCBLCK', 'SPCSTMNT', 'SRCSGS',
           'DSTSGS', 'SGNL', 'DELAYSPCS', 'DELAYSPC', 'FULL', 'PARALLEL', 'SENS', 'SENSLIST', 'SENSTYP',
           'IFBLCK', 'WHILEBLCK', 'FORBLCK', 'CASEBLCK', 'CASE', 'BLOCK', 'SINGLEST', 'BLCKSBST', 'NOBLCKSBST',
           'HAS_ELSE', 'NO_ELSE', 'ENDBLK', 'ENDSYS',
           'LVALUE', 'RVALUE', 'COND', 'NONE', 'IF', 'ELSE', 'SYSCALL', 'REALTM', 'TIMEFRMT', 'TIME',
           'LESS', 'GRTR', 'LESSEQ', 'GRTREQ', 'EQ', 'NEQ', 'EQL', 'NEQL',
           'ALWAYS', 'INITIAL', 'PTHSPCFY', 'PTHLN', 'COLONTYP' )

tokens = tokens + (
        'FLOATNUMBER', 'STRING_LITERAL',
        'INTNUMBER_DEC', 'SIGNED_INTNUMBER_DEC',
        'INTNUMBER_HEX', 'SIGNED_INTNUMBER_HEX',
        'INTNUMBER_OCT', 'SIGNED_INTNUMBER_OCT',
        'INTNUMBER_BIN', 'SIGNED_INTNUMBER_BIN',
)

# Expression Precedence
# Reference: http://hp.vector.co.jp/authors/VA016670/verilog/index.html
precedence = (
    # <- Weak
    ('right', 'IFBLCK', 'NO_ELSE'),
    ('right', 'BLOCK', 'HAS_ELSE'),
    ('left', 'LOR'),
    ('left', 'LAND'),
    ('left', 'OR', 'NOR'),
    ('left', 'XOR', 'XNOR'),
    ('left', 'EQ', 'NEQ', 'EQL', 'NEQL'),
    ('left', 'LESS', 'GRTR', 'LESSEQ', 'GRTREQ'),
    ('left', 'LSHIFT', 'RSHIFT', 'LSHIFTA', 'RSHIFTA'),
    ('left', 'AND', 'NAND', 'NAB_C'),
    ('left', 'PLUS', 'MINUS'),
    ('left', 'TIMES', 'DIVIDE'),
    ('right', 'UAND', 'UMINUS', 'UNOT', 'ULNOT', 'UMINUS'),
    ('left', 'SYSCALL', 'INTCNST', 'FLOATCNST', 'STRINGCNST'),
    # -> Strong
)

# Ignored characters
t_ignore = ' \t'

# Token matching rules are written as regexs
t_PLUS = r'\+'
t_MINUS = r'-'
t_TIMES = r'\*'
t_DIVIDE = r'/'


# t_UAND = r'\&'
# t_UOR = r'\|'
# t_ULNOT = r'!'
# t_UNOT = r'~'
t_LPAREN = r'\('
t_RPAREN = r'\)'
t_LBRACE = r'\['
t_RBRACE = r'\]'
t_COMMA = r','
t_COLON = r':'
t_DOT = r'\.'
# t_NAME = r'[a-zA-Z_][a-zA-Z0-9_.]*'

bin_number = '[0-9]*\'[bB][0-1xXzZ?][0-1xXzZ?_]*'
signed_bin_number = '[0-9]*\'[sS][bB][0-1xZzZ?][0-1xXzZ?_]*'
octal_number = '[0-9]*\'[oO][0-7xXzZ?][0-7xXzZ?_]*'
signed_octal_number = '[0-9]*\'[sS][oO][0-7xXzZ?][0-7xXzZ?_]*'
hex_number = '[0-9]*\'[hH][0-9a-fA-FxXzZ?][0-9a-fA-FxXzZ?_]*'
signed_hex_number = '[0-9]*\'[sS][hH][0-9a-fA-FxXzZ?][0-9a-fA-FxXzZ?_]*'

decimal_number = '([0-9]*\'[dD][0-9xXzZ?][0-9xXzZ?_]*)|([0-9][0-9_]*)'
signed_decimal_number = '[0-9]*\'[sS][dD][0-9xXzZ?][0-9xXzZ?_]*'

t_C_FLOAT = r'((\d+)(\.\d+)([eE](\+|-)?(\d+))? | (\d+)[eE](\+|-)?(\d+))([lL]|[fF])?'
t_DEC = r'(\d+)(\.\d+)'

exponent_part = r"""([eE][-+]?[0-9]+)"""
fractional_constant = r"""([0-9]*\.[0-9]+)|([0-9]+\.)"""
float_number = '((((' + fractional_constant + ')' + \
    exponent_part + '?)|([0-9]+' + exponent_part + ')))'

simple_escape = r"""([a-zA-Z\\?'"])"""
octal_escape = r"""([0-7]{1,3})"""
hex_escape = r"""(x[0-9a-fA-F]+)"""
escape_sequence = r"""(\\(""" + simple_escape + '|' + octal_escape + '|' + hex_escape + '))'
string_char = r"""([^"\\\n]|""" + escape_sequence + ')'
string_literal = '"' + string_char + '*"'

identifier1 = r"""(([a-zA-Z_])([a-zA-Z_0-9$])*)|((\\\S)(\S)*)"""
identifier = r'(([a-zA-Z_])([a-zA-Z_0-9$])*)'

@TOKEN(string_literal)
def t_STRING_LITERAL(t):
    return t

@TOKEN(float_number)
def t_FLOATNUMBER(t):
    return t

@TOKEN(signed_bin_number)
def t_SIGNED_INTNUMBER_BIN(t):
    return t

@TOKEN(bin_number)
def t_INTNUMBER_BIN(t):
    return t

@TOKEN(signed_octal_number)
def t_SIGNED_INTNUMBER_OCT(t):
    return t

@TOKEN(octal_number)
def t_INTNUMBER_OCT(t):
    return t

@TOKEN(signed_hex_number)
def t_SIGNED_INTNUMBER_HEX(t):
    return t

@TOKEN(hex_number)
def t_INTNUMBER_HEX(t):
    return t

@TOKEN(signed_decimal_number)
def t_SIGNED_INTNUMBER_DEC(t):
    return t

@TOKEN(decimal_number)
def t_INTNUMBER_DEC(t):
    return t

def t_SENS(t):
    r'Sens:'
    return t

def t_SENSLIST(t):
    r'SensList:'
    return t

def t_PORTARG(t):
    r'PortArg:'
    return t

def t_PORT(t):
    r'Port:'
    return t

def t_POINTER(t):
    r'Pointer:'
    return t

def t_CONCAT(t):
    r'Concat:'
    return t

def t_LCONCAT(t):
    r'LConcat:'
    return t

def t_STRINGCNST(t):
    r'StringConst:'
    t.lexer.code_start = t.lexer.lexpos+1        # Record the starting position
    t.lexer.level = 1                          # Initial brace level
    t.lexer.begin('string')                     # Enter 'ccode' state
    return t

def t_string_finish(t):
    r'\(at'
    t.lexer.level -= 1

    # If closing bracket, return the code fragment
    if t.lexer.level == 0:
         t.value = t.lexer.lexdata[t.lexer.code_start:t.lexer.lexpos-4]
         t.type = "SYSTRING"
         t.lexer.lineno += t.value.count('\n')
         t.lexer.lexpos = t.lexer.lexpos-4
         t.lexer.begin('INITIAL')           
         return t

# string
def t_string_string(t):
    r'(.*?)(?=\(at)'
    aa=0

def t_INTCNST(t):
    r'IntConst:'
    return t

def t_FLOATCNST(t):
    r'FloatConst:'
    return t

def t_CONSTANT(t):
    r'Constant:'
    return t

def t_AT(t):
    r'at'
    return t

def t_IDENT(t):
    r'Identifier:'
    return t

def t_PARTSLCT(t):
    r'Partselect:'
    return t

def t_TIMEOP(t):
    r'Times:'
    return t

def t_PLUSOP(t):
    r'Plus:'
    return t

def t_MINUSOP(t):
    r'Minus:'
    return t

def t_DIVIDEOP(t):
    r'Divide:'
    return t

def t_LSHIFT(t):
    r'Sll:'
    return t

def t_RSHIFT(t):
    r'Srl:'
    return t

def t_LSHIFTA(t):
    r'Sla:'
    return t

def t_RSHIFTA(t):
    r'Sra:'
    return t

def t_UAND(t):
    r'Uand:'
    return t

def t_UOR(t):
    r'Uor:'
    return t

def t_UNOT(t):
    r'Unot:'
    return t

def t_ULNOT(t):
    r'Ulnot:'
    return t

def t_UMINUS(t):
    r'Uminus:'
    return t

def t_XOR(t):
    r'Xor:'
    return t

def t_XNOR(t):
    r'Xnor:'
    return t

# A function can be used if there is an associated action.
# Write the matching regex in the docstring.

def p_const_val_intnum(p):
    'const_val : intnumber'
    p[0] = {'kind': 'int', 'value': p[1]}
    p.set_lineno(0, p.lineno(1))

def p_const_val_floatnum(p):
    'const_val : floatnumber'
    p[0] = {'kind': 'float', 'value': p[1]}
    p.set_lineno(0, p.lineno(1))

def p_const_val_stringliteral(p):
    'const_val : stringliteral'
    p[0] = {'kind': 'str', 'value': p[1]}
    p.set_lineno(0, p.lineno(1))

def p_floatnumber(p):
    'floatnumber : FLOATNUMBER'
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))

def p_intnumber(p):
    """intnumber : INTNUMBER_DEC
    | SIGNED_INTNUMBER_DEC
    | INTNUMBER_BIN
    | SIGNED_INTNUMBER_BIN
    | INTNUMBER_OCT
    | SIGNED_INTNUMBER_OCT
    | INTNUMBER_HEX
    | SIGNED_INTNUMBER_HEX
    """
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))

def p_stringliteral(p):
    'stringliteral : STRING_LITERAL'
    p[0] = p[1][1:-1]  # strip \" and \"
    p.set_lineno(0, p.lineno(1))

def t_NUMBER(t):
    r'\d+'
    t.value = int(t.value)
    return t

def t_MODULE(t):
    r'ModuleDef:'
    return t

def t_ALWAYS(t):
    r'Always:'
    return t

def t_INITIAL(t):
    r'Initial:'
    return t

def t_IOPORT(t):
    r'Ioport:'
    return t

def t_OUTPUT(t):
    r'Output:'
    return t

def t_INPUT(t):
    r'Input:'
    return t

def t_INOUT(t):
    r'Inout:'
    return t

def t_WIRE(t):
    r'Wire:'
    return t

def t_REG(t):
    r'Reg:'
    return t

def t_WIDTH(t):
    r'Width:'
    return t

def t_LENGTH(t):
    r'Length:'
    return t

def t_DIMENSIONS(t):
    r'Dimensions:'
    return t

def t_DECL(t):
    r'Decl:'
    return t

def t_INTEGER(t):
    r'Integer:'
    return t

def t_REAL(t):
    r'Real:'
    return t

def t_SPCBLCK(t):
    r'SBlock:'
    return t

def t_SPCSTMNT(t):
    r'SpcfyStmnt:'
    return t

def t_SRCSGS(t):
    r'SrcSgnls:'
    return t

def t_FULL(t):
    r'full'
    return t

def t_PARALLEL(t):
    r'parallel'
    return t

def t_DSTSGS(t):
    r'DstSgnls:'
    return t

def t_SGNL(t):
    r'Sgnl:'
    return t

def t_DELAYSPCS(t):
    r'DelaySpcs:'
    return t

def t_DELAYSPC(t):
    r'DelaySpc:'
    return t

def t_INSTLST(t):
    r'InstanceList:'
    return t

def t_PARAMARG(t):
    r'ParamArg:'
    return t

def t_PARAMLST(t):
    r'Paramlist:'
    return t

def t_INSTANCE(t):
    r'Instance:'
    return t

def t_PORTLST(t):
    r'Portlist:'
    return t

def t_TRUE(t):
    r'True'
    return t

def t_FALSE(t):
    r'False'
    return t

def t_PARAM(t):
    r'Parameter:'
    return t

def t_LOCALPARAM(t):
    r'Localparam:'
    return t

def t_SOURCE(t):
    r'Source:'
    return t

def t_SYSCALL(t):
    r'SystemCall:'
    return t

def t_TIMEFRMT(t):
    r'timeformat'
    return t

def t_REALTM(t):
    r'realtime'
    return t

def t_TIME(t):
    r'time'
    return t

def t_DESCRIPT(t):
    r'Description:'
    return t

def t_DELAYRF(t):
    r'DelayRiseFall:'
    return t

def t_DELAYSTMNT(t):
    r'DelayStatement:'
    return t

def t_ASSIGNLST(t):
    r'Assignlist:'
    return t

def t_ASSIGN(t):
    r'Assign:'
    return t

def t_DEASSIGN(t):
    r'Deassign:'
    return t

def t_LVAL(t):
    r'Lvalue:'
    return t

def t_RVAL(t):
    r'Rvalue:'
    return t

def t_OR(t):
    r'Or:'
    return t

def t_NOR(t):
    r'Nor:'
    return t

def t_AND(t):
    r'And:'
    return t

def t_NAND(t):
    r'Nand:'
    return t

def t_NAB_C(t):
    r'Nab_c:'
    return t

def t_HAS_ELSE(t):
    r'HasElse'
    return t

def t_NO_ELSE(t):
    r'NoElse'
    return t

def t_ENDBLK(t):
    r'EndBlk:'
    return t

def t_ENDSYS(t):
    r'EndSysCall:'
    return t

def t_BLOCK(t):
    r'Block:'
    return t

def t_IFBLCK(t):
    r'IfStatement:'
    return t

def t_WHILEBLCK(t):
    r'WhileStatement:'
    return t

def t_FORBLCK(t):
    r'ForStatement:'
    return t

def t_CASEBLCK(t):
    r'CaseStatement:'
    return t

def t_CASE(t):
    r'Case:'
    return t

def t_SINGLEST(t):
    r'SingleStatement:'
    return t

def t_BLCKSBST(t):
    r'BlockingSubstitution:'
    return t

def t_NOBLCKSBST(t):
    r'NonblockingSubstitution:'
    return t

def t_LVALUE(t):
    r'Lvalue:'
    return t

def t_RVALUE(t):
    r'Rvalue:'
    return t

def t_COND(t):
    r'Cond:'
    return t

def t_LOR(t):
    r'Lor:'
    return t

def t_LAND(t):
    r'Land:'
    return t

def t_LESS(t):
    r'LessThan:'
    return t

def t_GRTR(t):
    r'GreaterThan:'
    return t

def t_LESSEQ(t):
    r'LessEq:'
    return t

def t_GRTREQ(t):
    r'GreaterEq:'
    return t

def t_EQ(t):
    r'Eq:'
    return t

def t_NEQ(t):
    r'NotEq:'
    return t

def t_EQL(t):
    r'Eql:'
    return t

def t_NEQL(t):
    r'NotEql:'
    return t

def t_NONE(t):
    r'None'
    return t

def t_DISABLE(t):
    r'Disable:'
    return t

def t_IF(t):
    r'IF'
    return t

def t_ELSE(t):
    r'ELSE'
    return t

def t_COLONTYP(t):
    r'pluscolon | minuscolon | colon | Pluscolon: | Minuscolon: | Colon:'
    return t

def t_SENSTYP(t):
    r'negedge | posedge | all | level | Negedge: | Posedge: | All: | Level:'
    return t

def t_PTHSPCFY(t):
    r'PthSpcfy:'
    return t

def t_PTHLN(t):
    r"'(?:pluscolon|minuscolon|colon)'.*?no"
    return t

def t_NAME(t):
    r'[a-zA-Z_][a-zA-Z0-9_.]*'
    return t

# Ignored token with an action associated with it
def t_ignore_newline(t):
    r'\n+'
    t.lexer.lineno += t.value.count('\n')

# Error handler for illegal characters
def t_error(t):
    if glbls.show_toks:
        print(f'Illegal character {t.value[0]!r}')
    t.lexer.skip(1)

def p_error(p):
    if glbls.show_toks:
        if p is not None:
            print(f'Syntax error at {p.value!r}')
        else:
            print(f'Syntax error:')

def p_at_item(p):
    '''
    at_item : LPAREN AT intnumber RPAREN
    '''
    p[0] = p[3]
    p.set_lineno(0, p.lineno(2))
    aa=0

def p_int_const(p):
    '''
    int_const : INTCNST intnumber at_item
    '''
    try:
        val = int(p[2])
    except ValueError as ex:
        val = p[2]
    p[0] = {'kind': 'int', 'value': val}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_str_const(p):
    '''
    str_const : STRINGCNST SYSTRING at_item
    '''
    p[0] = {'kind': 'str', 'value': p[2]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_ident_item(p):
    '''
    ident_item : IDENT NAME at_item
    '''
    p[0] = {'kind': 'ident', 'name': p[2]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_ident_list(p):
    '''
    ident_list : ident_list ident_item
    '''
    p[0] = p[1] + [p[2]]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_ident_list_one(p):
    '''
    ident_list : ident_item
    '''
    p[0] = [p[1]]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_bit_item(p):
    '''
    bit_item : POINTER at_item ident_item int_const
               | POINTER at_item ident_item ident_item
    '''
    if p[4]['kind'] == 'int':
        p[0] = {'kind': 'bit', 'name': p[3]['name'], 'sgmnts': [int(p[4]['value'])]}
    elif p[4]['kind'] == 'ident':
        p[0] = {'kind': 'bit', 'name': p[3]['name'], 'sgmnts': [p[4]['name']]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_val_item(p):
    '''
    val_item : constant
               | arith_expr
    '''
    # note: constant starts with the type, such as IntConst:, const_val is only the value
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_slice_item(p):
    '''
    slice_item : PARTSLCT at_item ident_item val_item val_item
    '''
    p[0] = {'kind': 'slice', 'name': p[3]['name'], 'sgmnts': [p[4], p[5]]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_leaf_item(p):
    '''
    leaf_item : ident_item
              | bit_item
              | slice_item
    '''
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_node(p):
    '''
    node : leaf_item
         | concat_item
    '''
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_node_list(p):
    '''
    node_list : node_list node
    '''
    p[0] = p[1] + [p[2]]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_concat_item(p):
    '''
    concat_item : CONCAT at_item node_list
    '''
    p[0] = {'kind': 'concat', 'sgmnts': p[3]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_port(p):
    '''
    port :  port_name node
    '''
    p[0] = {'port': p[1], 'node': p[2]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_port_list(p):
    '''
    port_list : port_list port
    '''
    p[0] = p[1] + [p[2]]
    p.set_lineno(0, p.lineno(1))
    aa=0

# def p_port(p):
#     '''
#     port : ident_item
#          | bit_item
#          | slice_item
#     '''
#     p[0] = p[1]
#     p.set_lineno(0, p.lineno(1))
#     aa=0

# def p_port_list_one(p):
#     'port_list : port'
#     p[0] = [p[1]]
#     aa=0

def p_port_name(p):
    'port_name : PORTARG name at_item'
    p[0] = p[2]
    p.set_lineno(0, p.lineno(1))
    aa=0

# def p_port_arg(p):
#     'port_arg : port_name port'
#     if not p[2] == []:
#         p[0] = {'kind': 'port', 'name': p[1]['name'], 'sgmnts': [p[2]]}
#     else:
#         p[0] = {'kind': 'port', 'name': p[1]['name']}
#     p.set_lineno(0, p.lineno(1))
#     aa=0

# def p_port_concat(p):
#     'port_concat : port_name CONCAT at_item port port_list'
#     p[0] = {'kind': 'concat', 'name': p[1]['name'], 'sgmnts': [p[4]] + p[5]}
#     p.set_lineno(0, p.lineno(1))
#     aa=0

# def p_ports(p):
#     '''
#     ports : ports port
#     '''
#     p[0] = p[1] + [p[2]]
#     p.set_lineno(0, p.lineno(1))
#     aa=0

# def p_ports_unit(p):
#     '''
#     ports : port_arg
#           | port_concat
#     '''
#     p[0] = [p[1]]
#     p.set_lineno(0, p.lineno(1))

def p_float_const(p):
    '''
    float_const : FLOATCNST C_FLOAT at_item
                | FLOATCNST DEC at_item
                | FLOATCNST floatnumber at_item
   '''
    p[0] = {'kind': 'float', 'value': float(p[2])}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_operator(p):
    '''
    operator : PLUSOP
             | MINUSOP
             | TIMEOP
             | DIVIDEOP
    '''
    p[0] = p[1]
    aa=0

def p_constant(p):
    '''
    constant : int_const
             | float_const
             | str_const
             | const_val
             | ident_item
    '''
    p[0] = p[1]
    a = 0

def p_unary_op(p):
    '''
    unary_op : PLUSOP
             | MINUSOP %prec UMINUS
             | UNOT
             | ULNOT
             | UAND
             | UOR
             | UMINUS
    '''
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_cmpr_op(p):
    '''
    cmpr_op : LESS
             | GRTR
             | LESSEQ
             | GRTREQ
             | EQ
             | NEQ
             | EQL
             | NEQL
             | LOR
             | LAND
    '''
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_unary_expr(p):
    '''
    unary_expr : unary_op at_item expression
    '''
    opr = 'U' + p[1] if (not p[1].startswith('U')) else p[1]
    p[0] = {'kind': 'uexpr', 'oper': opr, 'args': [p[3]]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_gate_item(p):
    '''
    gate_item : OR
              | AND
              | NOR
              | NAND
              | XOR
              | XNOR
              | NAB_C
    '''
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_gate_expr(p):
    '''
    gate_expr : gate_item at_item ident_item ident_item
              | gate_item at_item ident_item expression
              | gate_item at_item expression ident_item
              | gate_item at_item expression expression
    '''
    p[0] = {'kind': 'gt_expr', 'oper': p[1], 'args': [p[3], p[4]]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_expression(p):
    '''
    expression : arith_expr
               | shift_expr
               | gate_expr
               | cond_expr
               | cmpr_expr
               | unary_expr
               | int_const
               | float_const
               | str_const
               | ident_item
               | slice_item
               | bit_item
               | concat
               | system_call
    '''
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_arith_expr(p):
    '''
    arith_expr : operator at_item expression expression
    '''
    p[0] = {'kind': 'bexpr', 'oper': p[1], 'args': [p[3], p[4]]}
    p.set_lineno(0, p.lineno(1))
    aa=0

# Level 5
def p_shift_expr_sll(p):
    'shift_expr : LSHIFT at_item expression expression'
    p[0] = {'kind': 'sexpr', 'oper': p[1], 'args': [p[3], p[4]]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_shift_expr_srl(p):
    'shift_expr : RSHIFT at_item expression expression'
    p[0] = {'kind': 'sexpr', 'oper': p[1], 'args': [p[3], p[4]]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_shift_expr_sla(p):
    'shift_expr : LSHIFTA at_item expression expression'
    p[0] = {'kind': 'sexpr', 'oper': p[1], 'args': [p[3], p[4]]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_shift_expr_sra(p):
    'shift_expr : RSHIFTA at_item expression expression'
    p[0] = {'kind': 'sexpr', 'oper': p[1], 'args': [p[3], p[4]]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_cond_expr(p):
    '''
    cond_expr : COND at_item expression expression expression
    '''
    if isinstance(p[3], dict):
        p[0] = {'kind': 'cndexpr', 'args': [p[3], p[4], p[5]]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_cmpr_expr(p):
    '''
    cmpr_expr : cmpr_op at_item expression expression
    '''
    p[0] = {'kind': 'cmpr_expr', 'oper': p[1], 'args': [p[3], p[4]]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_cmpr_expr_gate(p):
    '''
    cmpr_expr : gate_expr
    '''
    p[0] = {'kind': 'cmpr_gate', 'gate': p[1]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_cmpr_expr_ident(p):
    '''
    cmpr_expr : ident_item
    '''
    p[0] = {'kind': 'cmpr_ident', 'node': p[1]['name']}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_cmpr_expr_unary(p):
    '''
    cmpr_expr : unary_expr
    '''
    p[0] = {'kind': 'cmpr_unary', 'arg': p[1]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_cmpr_expr_int(p):
    '''
    cmpr_expr : int_const
    '''
    p[0] = {'kind': 'cmpr_int', 'arg': p[1]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_lconcat(p):
    '''
    lconcat : LCONCAT at_item LBRACE concatlist RBRACE
           | LCONCAT at_item ident_list
           | LCONCAT at_item
    '''
    if len(p) == 6:
        p[0] = p[4]
    elif len(p) == 4:
        p[0] = [c['name'] for c in p[3]]
    elif len(p) == 3:
        p[0] = p[2]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_lvalue_ident(p):
    '''
    lvalue : LVAL at_item ident_item
    '''
    p[0] = {'lvalue': p[3]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_lvalue_point(p):
    '''
    lvalue : LVAL at_item bit_item
    '''
    p[0] = {'lvalue': ('point', p[3])}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_lvalue_select(p):
    '''
    lvalue : LVAL at_item slice_item
    '''
    p[0] = {'lvalue': ('select', p[3])}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_lvalue_concat(p):
    '''
    lvalue : LVAL at_item lconcat
    '''
    if isinstance(p[3], tuple):
        p[0] = {'lvalue': ('lconcat', list(p[3]))}
    if isinstance(p[3], list):
        p[0] = {'lvalue': ('lconcat', p[3])}
    elif isinstance(p[3], dict):
        p[0] = {'lvalue': ('lconcat', p[3].get('lvalue'))}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_concat(p):
    '''
    concat : CONCAT at_item LBRACE concatlist RBRACE
           | CONCAT at_item ident_list
           | CONCAT at_item
    '''
    if len(p) == 6:
        p[0] = {'concats': p[4]}
    elif len(p) == 4:
        p[0] = {'concats': [c['name'] for c in p[3]]}
    elif len(p) == 3:
        p[0] = {'concats': []}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_concatlist(p):
    'concatlist : concatlist COMMA expression'
    p[0] = p[1] + [p[3]]
    p.set_lineno(0, p.lineno(1))

def p_concatlist_one(p):
    'concatlist : expression'
    p[0] = [p[1]]
    p.set_lineno(0, p.lineno(1))

def p_rvalue(p):
    '''
    rvalue : RVAL at_item expression
           | RVAL at_item concat
    '''
    p[0] = {'rvalue': p[3]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_assign(p):
    '''
    assign : ASSIGN at_item lvalue rvalue delay_stmnt
    '''
    dct = {'kind': 'assign'}
    dct.update({'lvalue': p[3]['lvalue']})
    dct.update({'rvalue': p[4]['rvalue']})

    if isinstance(p[4]['rvalue'], dict) and 'ident' in p[4]['rvalue']:
        dct.update({'rvalue': [p[4]['rvalue']]})
    elif isinstance(p[4]['rvalue'], list):
        dct.update({'rvalue': [p[4]]})
    else:
        dct.update({'rvalue': p[4]['rvalue']}) # it was one or more concats

    if (isinstance(p[5], dict) and 'kind' in p[5]) and \
        (p[5]['kind'] == 'bexpr' or p[5]['kind'] == 'uexpr'):
            # see if we can evaluate once at parse time so multiple run time evals don't occur
        val = try_eval(p[5])
        if not val == None:
            delay = val
        else:
            delay = p[5]
    elif (isinstance(p[5], dict) and 'kind' in p[5]) and \
        (p[5]['kind'] == 'float' or p[5]['kind'] == 'int'):
        delay = p[5]['delay']
    elif isinstance(p[5], list) and len(p[5]) == 2:
        # #(rise, fall): delay is [rise, fall], as for a gate primitive
        delay = [p[5][0]['delay'], p[5][1]['delay']]
    elif (isinstance(p[5], list) and not p[5] == [] and 'kind' in p[5][0]) and \
        ((p[5][0]['kind'] == 'float' or p[5][0]['kind'] == 'int')):
        delay = p[5][0]['delay']
    else:
        delay = 0
    dct.update({'delay': delay})

    p[0] = dct
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_assigns(p):
    '''
    assigns : assigns assign
            | assign
    '''
    if len(p) == 3:
        p[0] = p[1] + [p[2]]
    elif len(p) == 2:
        p[0] = [p[1]]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_assignlist(p):
    '''
    assignlist : ASSIGNLST at_item assigns
    '''
    p[0] = p[3]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_deassign(p):
    '''
    deassign : DEASSIGN at_item lvalue
    '''
    p[0] = p[3]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_name(p):
    '''
    name : NAME
         | NONE
    '''
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_param_arg(p):
    '''
    param_arg : PARAMARG name at_item int_const
              | PARAMARG name at_item str_const
              | PARAMARG name at_item float_const
              | PARAMARG name at_item ident_item
              | PARAMARG name at_item arith_expr
              | PARAMARG
    '''
    if len(p) == 5:
        dct = dict(p[4])   # copy — don't mutate the shared ident_item dict
        if dct.get('kind') == 'ident':
            # ident_item has {'kind':'ident','name': identifier_value};
            # preserve the identifier as 'value' before overwriting 'name'
            # with the parameter name so both are retained.
            dct['value'] = dct['name']
        dct['name'] = p[2]
        p[0] = dct
    else:
        p[0] = None
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_param_arg_list_empty(p):
    'param_arg_list : empty'
    p[0] = []
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_param_arg_list(p):
    '''
    param_arg_list : param_arg_list param_arg
    '''
    p[0] = p[1] + [p[2]]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_param_list_start(p):
    'param_list_start : PARAMLST at_item'
    pass

def p_param(p):
    '''
    param : decl_start PARAM io_item rval_item expression
    '''

    typ = p[5]['kind']
    if typ == 'int':
        p[0] = {'kind': 'int', 'name': p[3]['name'], 'value': int(p[5]['value'])}
    elif typ == 'float':
        p[0] = {'kind': 'float', 'name': p[3]['name'], 'value': float(p[5]['value'])}
    elif typ == 'str':
        p[0] = {'kind': 'str', 'name': p[3]['name'], 'value': p[5]['value']}
    elif typ == 'ident':
        p[0] = {'kind': 'str', 'name': p[3]['name'], 'value': p[5]['name']}
    else:
        p[0] = {'kind': p[5]['kind'], 'name': p[3]['name'], 'value': p[5]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_param_nodecl(p):
    '''
    param : PARAM io_item rval_item expression
    '''

    typ = p[4]['kind']
    if typ == 'int':
        p[0] = {'kind': 'int', 'name': p[2]['name'], 'value': int(p[4]['value'])}
    elif typ == 'float':
        p[0] = {'kind': 'float', 'name': p[2]['name'], 'value': float(p[4]['value'])}
    elif typ == 'str':
        p[0] = {'kind': 'str', 'name': p[2]['name'], 'value': p[4]['value']}
    elif typ == 'ident':
        p[0] = {'kind': 'str', 'name': p[2]['name'], 'value': p[4]['name']}
    else:
        p[0] = {'kind': p[4]['kind'], 'name': p[2]['name'], 'value': p[4]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_param_list(p):
    '''
    param_list : param_list param
    '''
    p[0] = p[1] + [p[2]]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_params(p):
    '''
    params : param_list_start param_list
           | param_list_start
    '''
    # Mark the default circuit so infer_circuit_type() knows it is allowed to
    # overwrite it with a behavior-based inference.  Explicit Verilog
    # `parameter circuit = "..."` declarations are left untouched.
    _circuit_param = {'kind': 'str', 'name': 'circuit', 'value': 'sync', '_inferred': True}
    _delay_param   = {'kind': 'Int', 'name': 'delay',   'value': 5}
    if len(p) == 3:
        existing_params = p[2]
        # Only add defaults if circuit wasn't explicitly declared in the Verilog
        if not any(p.get('name') == 'circuit' for p in existing_params):
            p[0] = existing_params + [_circuit_param, _delay_param]
        else:
            p[0] = existing_params + [_delay_param]
    else:
        p[0] = [_circuit_param, _delay_param]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_localparam(p):
    '''
    localparam : LOCALPARAM io_item rval_item expression
    '''

    typ = p[4]['kind']
    if typ == 'int':
        p[0] = {'kind': 'int', 'name': p[2]['name'], 'value': int(p[4]['value'])}
    elif typ == 'float':
        p[0] = {'kind': 'float', 'name': p[2]['name'], 'value': float(p[4]['value'])}
    elif typ == 'str':
        p[0] = {'kind': 'str', 'name': p[2]['name'], 'value': p[4]['value']}
    elif typ == 'ident':
        p[0] = {'kind': 'str', 'name': p[2]['name'], 'value': p[4]['name']}
    else:
        p[0] = {'kind': p[4]['kind'], 'name': p[2]['name'], 'value': p[4]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_io_item(p):
    '''
    io_item : NAME COMMA FALSE at_item
    io_item : NAME COMMA TRUE at_item
    io_item : NAME COMMA NAME at_item
    '''
    p[0] = {'kind': p[3], 'name': p[1]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_io_item_noname(p):
    '''
    io_item : NAME at_item
    '''
    p[0] = {'kind': p[1], 'name': ''}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_integer_item_init(p):
    '''
    integer_item : NAME COMMA TRUE at_item width_item rvalue
    '''
    p[0] = {'kind': 'integer', 'name': p[1], 'width': p[5]['width'], 'init': p[6]['rvalue']['value']}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_integer_item(p):
    '''
    integer_item : NAME COMMA TRUE at_item width_item
    '''
    p[0] = {'kind': 'integer', 'name': p[1], 'width': p[5]['width']}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_real_item(p):
    '''
    real_item : NAME COMMA TRUE at_item width_item
    real_item : NAME COMMA FALSE at_item width_item
    '''
    p[0] = {'kind': 'real', 'name': p[1], 'value': p[5]['width']}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_width_item(p):
    '''
    width_item : WIDTH at_item val_item val_item
   '''
    p[0] = {'kind': 'width', 'width': [p[3], p[4]]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_length_item(p):
    '''
    length_item : LENGTH at_item val_item val_item
    '''
    p[0] = {'kind': 'length', 'value': [p[3], p[4]]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_dimensions(p):
    'dimensions : dimensions length_item'
    p[0] = p[1] + [p[2]]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_dimensions_one(p):
    'dimensions : DIMENSIONS at_item length_item'
    p[0] = [p[3]]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_dimensions_empty(p):
    'dimensions : empty'
    p[0] = []
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_io_port_wire(p):
    '''
    io_port : IOPORT at_item INPUT io_item WIRE io_item
            | IOPORT at_item OUTPUT io_item WIRE io_item
            | IOPORT at_item INOUT io_item WIRE io_item
    '''
    p[0] = {'kind': 'Wire', 'name': p[4]['name'], 'direct': p[3],
        'signed': p[4]['kind']}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_io_port_reg(p):
    '''
    io_port : IOPORT at_item INPUT io_item REG io_item
            | IOPORT at_item OUTPUT io_item REG io_item
            | IOPORT at_item INOUT io_item REG io_item
    '''
    p[0] = {'kind': 'Reg', 'name': p[4]['name'], 'direct': p[3],
        'signed': p[4]['kind']}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_io_port_wbus(p):
    '''
    io_port : IOPORT at_item INPUT io_item width_item WIRE io_item width_item
            | IOPORT at_item OUTPUT io_item width_item WIRE io_item width_item
            | IOPORT at_item INOUT io_item width_item WIRE io_item width_item
    '''
    p[0] = {'kind': 'Wire', 'name': p[4]['name'], 'direct': p[3],
        'signed': p[4]['kind'], 'width': p[5]['width']}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_io_port_rbus(p):
    '''
    io_port : IOPORT at_item INPUT io_item width_item REG io_item width_item
            | IOPORT at_item OUTPUT io_item width_item REG io_item width_item
            | IOPORT at_item INOUT io_item width_item REG io_item width_item
    '''
    p[0] = {'kind': 'Reg', 'name': p[4]['name'], 'direct': p[3],
        'signed': p[4]['kind'], 'width': p[5]['width']}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_io_port_bus(p):
    '''
    io_port : IOPORT at_item INPUT io_item width_item
            | IOPORT at_item OUTPUT io_item width_item
            | IOPORT at_item INOUT io_item width_item
    '''
    p[0] = {'kind': 'Wire', 'name': p[4]['name'], 'direct': p[3],
        'signed': p[4]['kind'], 'width': p[5]['width']}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_io_port_simple(p):
    '''
    io_port : IOPORT at_item INPUT io_item
            | IOPORT at_item OUTPUT io_item
            | IOPORT at_item INOUT io_item
    '''
    p[0] = {'kind': 'Wire', 'name': p[4]['name'], 'direct': p[3],
        'signed': p[4]['kind']}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_io_port_notype(p):
    '''
    io_port : PORT NAME COMMA NAME at_item
            | PORT NAME COMMA NONE at_item
    '''
    p[0] = {'name': p[2]}
    p.set_lineno(0, p.lineno(1))
    aa=0

# def p_io_port_list_unit(p):
#     '''
#     io_port_list : io_port
#     '''
#     p[0] = [p[1]]
#     aa=0

def p_io_port_list(p):
    '''
    io_port_list : io_port_list io_port
    '''
    p[0] = p[1] + [p[2]]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_io_port_list_empty(p):
    '''
    io_port_list : empty
    '''
    p[0] = []
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_io_port_start(p):
    'io_port_start : PORTLST at_item'
    pass

def p_io_ports(p):
    '''
    io_ports : io_port_start io_port_list
    '''
    p[0] = p[2]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_rval_item(p):
    'rval_item : RVAL at_item'
    pass

def p_decl_start(p):
    'decl_start : DECL at_item'
    pass

def p_decl_sig(p):
    '''
    decl_sig : WIRE io_item width_item dimensions
             | REG io_item width_item dimensions
             | WIRE io_item dimensions
             | REG io_item  dimensions
             | INPUT io_item  dimensions
             | OUTPUT io_item  dimensions
             | INOUT io_item  dimensions
             | INTEGER integer_item
             | REAL real_item
    '''
    if len(p) == 5:
        if p[1] == 'Wire:':
            p[0] = {'kind': 'Wire', 'name': p[2]['name'], 'signed': p[2]['kind'], 'width': p[3], 'length': p[4]}
        elif p[1] == 'Reg:':
            p[0] = {'kind': 'Reg', 'name': p[2]['name'], 'signed': p[2]['kind'], 'width': p[3], 'length': p[4]}
    elif len(p) == 4:
        if p[1] == 'Wire:':
            p[0] = {'kind': 'Wire', 'name': p[2]['name'], 'signed': p[2]['kind'], 'width': (0, 0), 'length': p[3]}
        elif p[1] == 'Reg:':
            p[0] = {'kind': 'Reg', 'name': p[2]['name'], 'signed': p[2]['kind'], 'width': (0, 0), 'length': p[3]}
        elif p[1] == 'Input:':
            p[0] = {'kind': 'Input', 'name': p[2]['name'], 'signed': p[2]['kind'], 'width': (0, 0), 'length': p[3]}
        elif p[1] == 'Output:':
            p[0] = {'kind': 'Output', 'name': p[2]['name'], 'signed': p[2]['kind'], 'width': (0, 0), 'length': p[3]}
        elif p[1] == 'Inout:':
            p[0] = {'kind': 'Inout', 'name': p[2]['name'], 'signed': p[2]['kind'], 'width': (0, 0), 'length': p[3]}
    elif len(p) == 3:
        if p[1] == 'Integer:':
            p[0] = {'kind': 'Integer', 'name': p[2]['name'], 'signed': p[2]['kind'], 'width': p[2]['width']}
            aa=0
        elif p[1] == 'Real:':
            p[0] = {'kind': 'Real', 'name': p[2]['name'], 'signed': p[2]['kind'], 'width': p[2]['value']}
            aa=0
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_decl_item(p):
    '''
    decl_item : decl_sig
    '''
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_decl_localparam(p):
    '''
    decl_item : localparam
    '''
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

'''
def p_decl_list_empty(p):
    'decl_list : empty'
    p[0] = []
    aa=0
'''

def p_decl_list(p):
    'decl_list : decl_list decl_item'
    p[0] = p[1] + [p[2]]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_instance_start(p):
    'instance_start : INSTLST NAME at_item param_arg_list'
    pass

def p_decls(p):
    '''
    decls : decls decl
    decls : empty
    '''
    if len(p) == 3:
        p[0] = p[1] + [p[2]]
    else:
        p[0] = [p[1]]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_decl(p):
    'decl : decl_start decl_list'
    p[0] = p[2]
    p.set_lineno(0, p.lineno(1))
    aa=0

# --------------------------------------------------------------------------

def p_delay_stmnt_int(p):
    '''
    delay_stmnt : DELAYSTMNT at_item int_const
    '''
    if len(p) == 3:
        p[0] = 0
    elif len(p) == 4:
        p[0] = [{'kind': 'int', 'delay': p[3]['value']}]
        aa=0
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_delay_stmnt_float(p):
    '''
    delay_stmnt : DELAYSTMNT at_item float_const
    '''
    if len(p) == 3:
        p[0] = 0
    elif len(p) == 4:
        p[0] = [{'kind': 'float', 'delay': int(p[3]['value'])}]
        aa=0
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_delay_stmnt_arith(p):
    '''
    delay_stmnt : DELAYSTMNT at_item arith_expr
    '''
    if len(p) == 3:
        p[0] = 0
    elif len(p) == 4:
        try:
            value = float(eval_expr(p[3], {}))
            p[0] = [{'kind': 'float', 'delay': value}]
        except (KeyError, TypeError, ValueError):
            p[0] = [{'kind': 'float', 'delay': p[3]}]
        aa=0
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_delay_stmnt_rise_fall(p):
    '''
    delay_stmnt : DELAYRF at_item delay_value delay_value
    '''
    p[0] = [{'kind': 'float', 'delay': p[3]}, {'kind': 'float', 'delay': p[4]}]
    p.set_lineno(0, p.lineno(1))

def p_delay_value(p):
    '''
    delay_value : int_const
                | float_const
                | arith_expr
    '''
    # one value of #(rise, fall); evaluated when it can be, as in p_delay_stmnt_arith
    if p[1].get('kind') in ('int', 'float'):
        p[0] = p[1]['value']
    else:
        try:
            p[0] = float(eval_expr(p[1], {}))
        except (KeyError, TypeError, ValueError):
            p[0] = p[1]
    p.set_lineno(0, p.lineno(1))

def p_delay_stmnt_none(p):
    '''
    delay_stmnt : empty
    '''
    p[0] = []
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_number(p):
    '''
    number : DEC
           | NUMBER
           | FLOATNUMBER
           | intnumber
    '''
    p[0] = p[1]

def p_delay_spc(p):
    '''
    delay_spc : DELAYSPC LPAREN int_const RPAREN at_item expression
                | DELAYSPC LPAREN float_const RPAREN at_item expression
                | DELAYSPC LPAREN NAME number number RPAREN at_item expression
    '''
    if p[3][0] == 'IntConst:':
        p[0] = {'kind': 'float', 'delay': float(p[2][1])}
    elif p[3][0] == 'FloatConst:':
        p[0] = {'kind': 'float', 'delay': p[2][1]}
    elif len(p) == 9:
        p[0] = {'kind': 'float', 'delay': float(p[4])*float(p[5])}
    else:
        p[0] = p[3]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_delay_spcs(p):
    '''
    delay_spcs : delay_spc delay_spc
              | delay_spc
    '''
    if len(p) == 3:
        p[0] = [p[1], p[2]]
    elif len(p) == 2:
        p[0] = [p[1]]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_delay_expr(p):
    '''
    delay_expr : DELAYSPCS at_item delay_spcs
    '''
    p[0] = p[3]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_spc_type(p):
    '''
    spc_type : FULL
             | PARALLEL
    '''
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_const_item(p):
    '''
    const_item : CONSTANT FULL at_item
             | CONSTANT PARALLEL at_item
    '''
    p[0] = p[2]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_spcfy_stmnt(p):
    '''
    spcfy_stmnt : SPCSTMNT spc_type at_item src_sgnls dst_sgnls delay_expr const_item
    '''
    p[0] = {'kind': 'specify', 'variant': p[2], \
            'delay_expr': p[6][0]}
    p[0].update(p[4])
    p[0].update(p[5])
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_spcfy_stmnts(p):
    '''
    spcfy_stmnts : spcfy_stmnts spcfy_stmnt
                 | spcfy_stmnt
    '''
    if len(p) ==  3:
        p[0] = p[1] + [p[2]]
    elif len(p) ==  2:
        p[0] = [p[1]]
    p.set_lineno(0, p.lineno(1))
    aa=0


def p_spcfy_blck(p):
    '''
    spcfy_blck : SPCBLCK NAME at_item spcfy_stmnts
               | SPCBLCK NONE at_item spcfy_stmnts
    '''
    p[0] = p[4]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_edge_type(p):
    '''
    edge_type : SENSTYP
    '''
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_src_sgnls(p):
    '''
    src_sgnls : SRCSGS edge_type at_item sgnls_list
    '''
    p[0] = {'src_sgnls': p[4], 'edge': p[2]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_dst_sgnls(p):
    '''
    dst_sgnls : DSTSGS at_item sgnls_list
              | DSTSGS at_item ident_item ident_item pthspcfy
    '''
    if len(p) == 4:
        p[0] = {'dst_sgnls': p[3]}
    elif len(p) == 6:
        p[0] = {'dst_sgnls': [p[3]['name'], p[4]['name']], 'pth_spc': p[5][1]}
    p.set_lineno(0, p.lineno(1))
    aa=0


def p_sgnls_list(p):
    '''
    sgnls_list : sgnls_list sgnl_item
               | sgnl_item
    '''
    if len(p) == 3:
        p[0] = p[1] + p[2]
    elif len(p) == 2:
        p[0] = p[1]
    else:
        p[0] = []
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_sgnl_item(p):
    '''
    sgnl_item : SGNL NAME at_item IDENT NAME at_item
    '''
    p[0] = [p[2]]
    p.set_lineno(0, p.lineno(1))
    aa=0

#____________________________________________________
# place holders for now
def p_casex_statement(p):
    '''
    casex_statement : NONE
    '''
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_casez_statement(p):
    '''
    casez_statement : NONE
    '''
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_unique_case_statement(p):
    '''
    unique_case_statement : NONE
    '''
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_event_statement(p):
    '''
    event_statement : NONE
    '''
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_wait_statement(p):
    '''
    wait_statement : NONE
    '''
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_forever_statement(p):
    '''
    forever_statement : NONE
    '''
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_namedblock(p):
    '''
    namedblock : NONE
    '''
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_parallelblock(p):
    '''
    parallelblock : NONE
    '''
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

#____________________________________________________

def p_single_statement(p):
    '''
    single_statement : SINGLEST at_item system_call
    '''
    p[0] = p[3]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_single_statement_delay(p):
    '''
    single_statement : SINGLEST at_item delay_stmnt
    '''
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_single_statement_disable(p):
    '''
    single_statement : SINGLEST at_item DISABLE NAME at_item
    '''
    p[0] = {'kind': 'disable', 'name': p[4]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_exec(p):
    """
    exec : always
        | initial
        | spcfy_blck
        | instance
        | assign
        | assignlist
        | deassign
        | decl
    """
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_stmnt(p):
    '''
    stmnt : if_statement
        | case_statement
        | casex_statement
        | casez_statement
        | unique_case_statement
        | for_statement
        | while_statement
        | event_statement
        | wait_statement
        | forever_statement
        | block
        | namedblock
        | parallelblock
        | blck_st
        | noblck_st
        | single_statement
    '''
    p[0] = p[1]['stmnts'] if isinstance(p[1], dict) and 'stmnts' in p[1] else p[1]

    p.set_lineno(0, p.lineno(1))
    aa=0

#        | assign              # for now only allowing as execs at top level
#        | assignlist
#        | deassign

# Restricted statements allowed as if-body
def p_if_body_stmnt(p):
    """if_body_stmnt : if_statement
                     | case_statement
                     | casex_statement
                     | casez_statement
                     | unique_case_statement
                     | for_statement
                     | while_statement
                     | event_statement
                     | wait_statement
                     | forever_statement
                     | block
                     | namedblock
                     | parallelblock
                     | blck_st
                     | noblck_st
                     | single_statement
                     | deassign
    """
    if isinstance(p[1], dict):
        if 'stmnts' in p[1]:
            p[0] = p[1]['stmnts']
        else:
            p[0] = [p[1]]
    else:
        p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_blk_stmnt(p):
    '''
    blk_stmnt : if_statement
        | case_statement
        | casex_statement
        | casez_statement
        | unique_case_statement
        | for_statement
        | while_statement
        | event_statement
        | wait_statement
        | block
        | namedblock
        | blck_st
        | noblck_st
        | single_statement
        | assign
        | deassign
    '''
    p[0] = p[1]['stmnts'] if isinstance(p[1], dict) and 'stmnts' in p[1] else p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_blck_st(p):
    '''
    blck_st : BLCKSBST at_item lvalue rvalue delay_stmnt
    '''
    if p[5]:
        p[0] = {'kind': 'blckst', 'lvalue': p[3]['lvalue'], \
            'rvalue': p[4]['rvalue'], 'delay': p[5][0]}
    else:
        p[0] = {'kind': 'blckst', 'lvalue': p[3]['lvalue'], 'rvalue': p[4]['rvalue']}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_noblck_st(p):
    '''
    noblck_st : NOBLCKSBST at_item lvalue rvalue  delay_stmnt
    '''
    if p[5]:
        p[0] = {'kind': 'noblckst', 'lvalue': p[3]['lvalue'], \
            'rvalue': p[4]['rvalue'], 'delay': p[5][0]}
    else:
        p[0] = {'kind': 'noblckst', 'lvalue': p[3]['lvalue'], 'rvalue': p[4]['rvalue']}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_blck_item(p):
    '''
    blck_item : blk_stmnt
    '''
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_blck_list(p):
    '''
    blck_list : blck_list blck_item
              | blck_item
    '''
    if len(p) == 3:
        p[0] = p[1] + [p[2]]
    elif len(p) == 2:
        p[0] = [p[1]]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_block(p):
    '''
    block : BLOCK NONE at_item blck_list ENDBLK
    '''
    p[0] = {'kind': 'block', 'stmnts': p[4]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_block_named(p):
    '''
    block : BLOCK NAME at_item blck_list ENDBLK
    '''
    p[0] = {'kind': 'block', 'name': p[2], 'stmnts': p[4]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_block_empty(p):
    '''
    block : BLOCK NONE at_item ENDBLK
          | BLOCK NAME at_item ENDBLK
    '''
    p[0] = {'kind': 'block', 'stmnts': []}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_execs(p):
    '''
    execs : execs exec
          | exec
          |
    '''
    if len(p) == 1:
        p[0] = None
        return
    if len(p) == 3:
        if isinstance(p[2], list):
            p[0] = p[1] + p[2]
        else:
            p[0] = p[1] + [p[2]]
    elif len(p) == 2:
        if isinstance(p[1], list):
            p[0] = p[1]
        else:
            p[0] = [p[1]]

    p.set_lineno(0, p.lineno(1))
    aa=0

def p_stmnts(p):
    '''
    stmnts : stmnts stmnt
          | stmnt
          |
    '''
    if len(p) == 3:
        if isinstance(p[2], list):
            p[0] = p[1] + p[2]
        else:
            p[0] = p[1] + [p[2]]
    elif len(p) == 2:
        if isinstance(p[1], list):
            p[0] = p[1]
        else:
            p[0] = [p[1]]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_forpre(p):
    '''
    forpre : blck_st
    '''
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_forpost(p):
    '''
    forpost : blck_st
    '''
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_for_statement(p):
    '''
    for_statement : FORBLCK at_item forpre cond forpost stmnts
    '''
    p[0] = {'kind': 'forst', 'cmpr_expr': p[4], 'pre': p[3], 'post': p[5], 'body': p[6]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_if_statement_two(p):
    '''
    if_statement : IFBLCK HAS_ELSE at_item cmpr_expr if_body_stmnt if_body_stmnt
    '''
    p[0] = {'kind': 'ifst', 'cmpr_expr': p[4], 'iftrue': p[5], 'ifelse': p[6]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_if_statement(p):
    '''
    if_statement : IFBLCK NO_ELSE at_item cmpr_expr if_body_stmnt
    '''
    p[0] = {'kind': 'ifst', 'cmpr_expr': p[4], 'iftrue': p[5]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_if_statement_two_bare(p):
    '''
    if_statement : IFBLCK at_item cmpr_expr if_body_stmnt if_body_stmnt
    '''
    p[0] = {'kind': 'ifst', 'cmpr_expr': p[3], 'iftrue': p[4], 'ifelse': p[5]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_if_statement_bare(p):
    '''
    if_statement : IFBLCK at_item cmpr_expr if_body_stmnt
    '''
    p[0] = {'kind': 'ifst', 'cmpr_expr': p[3], 'iftrue': p[4]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_while_statement(p):
    '''
    while_statement : WHILEBLCK at_item cond stmnts
    '''
    p[0] = {'kind': 'whlst', 'cmpr_expr': p[3], 'body': p[4]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_cond(p):
    '''
    cond : expression
    '''
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_case_statement_start(p):
    'case_statement_start : CASEBLCK at_item'
    pass

def p_case_items(p):
    'case_items : case_items case_item'
    p[0] = p[1] + [p[2]]
    p.set_lineno(0, p.lineno(1))

def p_case_items_one(p):
    'case_items : case_item'
    p[0] = [p[1]]
    p.set_lineno(0, p.lineno(1))

def p_case_expr(p):
    'case_expr : expression'
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))

def p_case_statement(p):
    'case_statement : case_statement_start case_expr case_items'
    p[0] = {'kind': 'casest', 'case_cmpr': p[2], 'cases': p[3]}
    p.set_lineno(0, p.lineno(1))

def p_case_execs(p):
    'case_execs : case_execs case_exec'
    p[0] = p[1] + [p[2]]
    p.set_lineno(0, p.lineno(1))

def p_case_execs_one(p):
    'case_execs : case_exec'
    p[0] = [p[1]]
    p.set_lineno(0, p.lineno(1))

def p_case_exec(p):
    'case_exec : stmnt'
    p[0] = [p[1]]
    p.set_lineno(0, p.lineno(1))

def p_case_item(p):
    '''
    case_item : CASE at_item constant case_execs
    '''
    p[0] = {'kind': 'case_item', 'constant': p[3], 'execs': p[4]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_sens_item(p):
    '''
    sens_item : SENS SENSTYP at_item ident_item
    '''
    # p[0] = [p[2], p[4]['name']]
    p[0] = {'edge': p[2], 'node': p[4]['name']}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_sens_item_none(p):
    '''
    sens_item : SENS SENSTYP at_item
    '''
    p[0] = [p[2], None]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_sens_list(p):
    '''
    sens_list : sens_list sens_item
              | sens_item
    '''
    if len(p) == 3:
        p[0] = p[1] + [p[2]]
    elif len(p) == 2:
        p[0] = [p[1]]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_sens_spec(p):
    '''
    sens_spec : SENSLIST at_item sens_list
    '''
    p[0] = p[3]
    p.set_lineno(0, p.lineno(1))
    aa=0

def _read_signals(node, found=None):
    """Names of the signals a statement reads, in first-seen order: what
    Verilog's @(*) is sensitive to -- right-hand sides, conditions, case
    expressions and indices, not the names assigned or delays."""
    if found is None:
        found = []
    if isinstance(node, list):
        for item in node:
            _read_signals(item, found)
    elif isinstance(node, dict):
        kind = node.get('kind')
        name = (node.get('node') if kind == 'cmpr_ident'
                else node.get('name') if kind in ('ident', 'bit', 'slice') else None)
        if isinstance(name, str) and name not in found:
            found.append(name)
        for key, val in node.items():
            if key not in ('lvalue', 'delay', 'delay_expr'):
                _read_signals(val, found)
    return found


def _expand_star_sens(sens, stmnts):
    """@(*) is parsed as ['all', None]; Swift reads one {edge, node} per
    signal (as @(D or STATE) is written), so @(*) becomes the signals the
    block reads (DG_REG_3X1's `always @(*) QP = STATE;` -> STATE)."""
    if not isinstance(sens, list):
        return sens
    out = []
    for item in sens:
        if isinstance(item, list) and len(item) == 2 and item[1] is None:
            out.extend({'edge': item[0], 'node': nm} for nm in _read_signals(stmnts))
        else:
            out.append(item)
    return out


def p_always(p):
    'always : ALWAYS at_item sens_spec stmnt'
    p[3] = _expand_star_sens(p[3], p[4])
    if isinstance(p[4], list):
        p[0] = {'kind': 'always', 'onlyif': p[3], 'stmnts': p[4]}
    elif isinstance(p[3], dict) and p[4]['kind'] == 'block':
        p[0] = {'kind': 'always', 'onlyif': p[3], 'stmnts': p[4]['stmnts']}
    else:
        p[0] = {'kind': 'always', 'onlyif': p[3], 'stmnts': p[4]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_initial(p):
    'initial : INITIAL at_item stmnt'
    if isinstance(p[3], list):
        p[0] = {'kind': 'initial', 'stmnts': p[3]}
    elif isinstance(p[3], dict) and p[3]['kind'] == 'block':
        p[0] = {'kind': 'initial', 'stmnts': p[3]['stmnts']}
    else:
        p[0] = {'kind': 'initial', 'stmnts': p[3]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_pthspcfy(p):
    '''
    pthspcfy : PTHSPCFY COLONTYP at_item COLONTYP at_item
    '''
    p[0] = ('pthspc', p[2])

def p_sys_args(p):
    '''
    sys_args : sys_args sys_arg
    '''
    p[0] = p[1] + [p[2]]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_sys_args_one(p):
    '''
    sys_args : sys_arg
    '''
    p[0] = [p[1]]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_sys_args_none(p):
    '''
    sys_args : empty
    '''
    p[0] = []
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_sys_arg(p):
    '''
    sys_arg : int_const
              | str_const
              | float_const
              | ident_item
              | bit_item
              | slice_item
              | concat
              | arith_expr
              | unary_expr
              | system_call
    '''
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_sys_arg_string(p):
    '''
    sys_arg : STRING
    '''
    p[0] = p[1]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_sys_arg_str(p):
    '''
    sys_arg : STRINGCNST stringliteral
    '''
    p[0] = {'kind': 'str', 'value': p[2]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_system_call_tm(p):
    '''
    system_call : SYSCALL TIME at_item ENDSYS
    '''
    p[0] = {'kind': 'sys_tm', 'name': p[2]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_system_call_realtm(p):
    '''
    system_call : SYSCALL REALTM at_item ENDSYS
    '''
    p[0] = {'kind': 'sys_rltm', 'name': p[2]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_system_call_frmt(p):
    '''
    system_call : SYSCALL TIMEFRMT at_item sys_args ENDSYS
    '''
    p[0] = {'kind': 'sys_frmt', 'name': p[2], 'args': p[4]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_system_call_noargs(p):
    '''
    system_call : SYSCALL NAME at_item ENDSYS
    '''
    p[0] = {'kind': 'syscall', 'name': p[2]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_system_call(p):
    '''
    system_call : SYSCALL NAME at_item sys_args ENDSYS
    '''
    p[0] = {'kind': 'syscall', 'name': p[2], 'value': p[4]}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_instance(p):
    '''
    instance : instance_start INSTANCE io_item param_arg_list port_list
    '''
    if len(p) == 6:
        delay = None
        typ = 'instance'
        if (isinstance(p[4], list) and not p[4] == []):
            params = p[4]
            for param in params:
                match param['kind']:
                    case 'bexpr', 'uexpr':
                        val = try_eval(p[4][0])
                        if not val == None:
                            delay = val
                        else:
                            delay = p[4]
                    case 'str':
                        if param['name'] == 'circuit':
                            typ = param['value']
                        elif param['name'] == 'delay':
                            delay = float(param['value'])
        else:
            params = None
        if p[3]['kind'] in glbls.gates:
            prts = []
            for prt in p[5]:
                if 'sgmnts' in prt:
                    prts.append(prt['sgmnts'][0]['name'])
                elif 'node' in prt:
                    nd = prt['node']
                    if isinstance(nd, dict) and 'name' in nd:
                        prts.append(nd['name'])
                    elif isinstance(nd, str):
                        prts.append(nd)
                    else:
                        prts.append(nd)
                else:
                    prts.append(prt)
            p[0] = {'kind': 'gate', 'name': p[3]['name'], 'gate': p[3]['kind'],
                'ports': prts}
            if not params is None:
                p[0].update({'delay': params})
        else:
            # prt is always {'port':.., 'node':..} from p_port; whether a
            # concat should stay whole, collapse to a bus slice, or explode
            # into per-signal ports needs the module's own Wire/Reg widths,
            # which aren't available here — that decision is made once per
            # module by _resolve_instance_concats() (see p_module_def).
            prts = []
            for prt in p[5]:
                node = prt.get('node') if isinstance(prt, dict) else None
                kind = node.get('kind') if isinstance(node, dict) else None
                match kind:
                    case 'ident' | 'bit' | 'slice' | 'concat':
                        prts.append(prt)
                    case _:
                        prts.append(prt)
            p[0] = {'kind': typ, 'name': p[3]['name'], 'module': p[3]['kind'],
                'params': params, 'ports': prts}
        if not delay is None:
            p[0].update({'delay': delay})
    elif len(p) == 1:
        p[0] = {}
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_instance_list(p):
    '''
    instance_list : instance_list instance
    '''
    p[0] = p[1] + [p[2]]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_module_def(p):
    '''
    module_def : MODULE NAME at_item params io_ports decls instance_list
    '''
    if len(p) == 7:
        p[0] = {'kind': 'verilog', 'module': p[2], 'params': p[4], 'io_ports': p[5], \
            'decls': p[6], 'components': {}}
    elif len(p) == 8:
        p[0] = {'kind': 'verilog', 'module': p[2], 'params': p[4], 'io_ports': p[5], \
            'decls': p[6], 'components': p[7]}
    _resolve_instance_concats(p[0])
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_module_def_fnc(p):
    '''
    module_def : MODULE NAME at_item params io_ports decls execs
    '''
    if len(p) == 7:
        p[0] = {'kind': 'verilog', 'module': p[2], 'params': p[4], 'io_ports': p[5], \
            'decls': p[6], 'behav_blcks': {}}
    elif len(p) == 8:
        p[0] = {'kind': 'verilog', 'module': p[2], 'params': p[4], 'io_ports': p[5], \
            'decls': p[6], 'behav_blcks': p[7]}
    _resolve_instance_concats(p[0])
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_module_lst_strt(p):
    'module_lst_strt : SOURCE at_item DESCRIPT at_item'
    pass

def p_module_list(p):
    '''
    module_list : module_list module_def
                | module_def
    '''
    if len(p) == 3:
        p[0] = p[1] + [p[2]]
    elif len(p) == 2:
        p[0] = [p[1]]
    p.set_lineno(0, p.lineno(1))
    aa=0

def p_modules(p):
    'modules : module_lst_strt module_list'
    p[0] = p[2]
    p.set_lineno(0, p.lineno(1))

def p_unit(p):
    '''
    node_list : node
    port_list : port
    param_arg_list : param_arg
    instance_list : instance
    param_list : param
    io_ports : io_port
    io_port_list : io_port
    decl_list : decl_item
    decls : decl
    '''
    p[0] = [p[1]]
    p.set_lineno(0, p.lineno(1))

def p_empty(p):
    'empty :'
    pass

class NoAliasDumper(getattr(yaml, 'CSafeDumper', yaml.SafeDumper)):   # C writer, same output, 2026-11-19
    def ignore_aliases(self, data):
        return True

class PrettySafeLoader(getattr(yaml, 'CSafeLoader', yaml.SafeLoader)):   # C reader (libyaml), 2026-11-19
    def construct_python_tuple(self, node):
        return tuple(self.construct_sequence(node))

PrettySafeLoader.add_constructor(
    u'tag:yaml.org,2002:python/tuple',
    PrettySafeLoader.construct_python_tuple)

def ordrCmpPrts(cmp, pinOrdDct):
    pins = pinOrdDct.get(cmp['kind'])
    if not pins:
        return
    ports = cmp['ports']
    nmbPins = len(pins)
    nmbPorts = len(ports)
    if ports[0]['name'] == 'None': # ports are already ordered
        for i in range(nmbPins):
            ports[i]['name']=pins[i][0]
            ports[i]['kind']=pins[i][1]
            ports[i]['value'] = pins[i][3]
        if nmbPorts > nmbPins:
            for i in range(nmbPins, nmbPorts):
                ports[i]['name'] = ports[i]['sgmnts'][0]['name']
                ports[i]['kind'] = 'Input'
                ports[i]['value'] = [0,0]
        cmp['ports'] = ports
        return cmp
#    ports.sort(key=lambda prt: [pin[2] for pin in pins if pin[0] == prt['name']][0]) # doesn't works as pins undef
    new_ports = []
    for pin in pins:
        nm = pin[0]
        port_lst = [prt for prt in ports if prt['name'] == nm]
        assert port_lst != [], 'Port ordering failed; mislabelled port'
        new_port = port_lst[0]
        new_port['kind'] = pin[1]
        if isinstance(pin[3][0], str):
            mtch = re1.match(pin[3][0])
            try:
                nm = mtch.group(1)
                val = [prm['value'] for prm in cmp['params'] if prm['name'] == nm][0]
                new_port['value'] = [val-1, pin[3][1]]
            except:
                new_port['value'] = pin[3]
        else:
            new_port['value'] = pin[3]
        new_ports.append(new_port)
    if nmbPorts > nmbPins:
        for i in range(nmbPins, nmbPorts):
            ports[i]['name'] = ports[i]['sgmnts'][0]['name']
            ports[i]['kind'] = 'Input'
            ports[i]['value'] = [0,0]
    cmp['ports'] = new_ports
    return cmp

def parse_val(val_dct):
    match val_dct['kind']:
        case 'int':
            val = f"{val_dct['value']}"
        case 'str':
            val = val_dct['value']
        case 'ident':
            val = val_dct['name']
    return val

def get_direct(name, mod):
    for (i,port) in enumerate(mod['io_ports']):
        if port['name'] != name:
            continue
        if 'direct' in port:
            return port['direct']
        found = False
        for dcls in mod['decls']:
            for dcl in dcls:
                if dcl['name'] == port['name']:
                    direct = dcl['kind']
                    mod['io_ports'][i]['direct'] = dcl['kind']
                    found = True
                    break
            if found == True:
                break
        if found == True:
            break
    assert found == True, 'Can not ascertain direction of pin'
    return direct

class PinOrderError(Exception):
    """pinOrder cannot be reconciled with actual module ports."""
    pass


def _pin_name_set(pins):
    """Extract port name set from pinOrder entries, expanding 'VDD,VSS'."""
    names = set()
    for pin in pins:
        for part in pin[0].split(','):
            part = part.strip()
            if part:
                names.add(part.upper())
    return names


def _port_name_set(io_ports):
    """Extract port name set from io_ports list."""
    return {port['name'].upper() for port in io_ports if port.get('name')}


def _int_range(rng):
    """A pinOrder width ([], [19, 0], [['19', '0']]) or a port's width values as a tuple of
    ints; () for a scalar; None when a bound is not an integer (a parameter expression)."""
    if rng and isinstance(rng[0], (list, tuple)):
        rng = rng[0]
    try:
        return tuple(int(v) for v in rng)
    except (TypeError, ValueError):
        return None


def _refresh_pin_widths(mod, pins):
    """Give each pinOrder pin the width its Verilog port now has, keeping the pin order.
    Only integer widths are compared. Returns True if any pin changed."""
    ports = {p['name'].upper(): p for p in mod['io_ports'] if p.get('name')}
    changed = False
    for pin in pins:
        port = ports.get(pin[0].strip().upper())
        if port is None or ',' in pin[0]:
            continue
        sgs = port.get('width', [])
        if any(sg.get('kind') not in ('int', 'str') for sg in sgs):
            continue
        new = [sg['value'] for sg in sgs]
        old_r, new_r = _int_range(pin[3] if len(pin) > 3 else []), _int_range(new)
        if old_r is None or new_r is None or old_r == new_r:
            continue
        print(f"[pin_order] STALE: {mod['module']} pin {pin[0]} width {pin[3]} -> {new}")
        pin[3:] = [new]
        changed = True
    return changed


def make_pin_order(mod, pinOrdDct):
    pin_nmb = 0
    pins = []
    for (i,port) in enumerate(mod['io_ports']):
        sgs = []
        if 'width' in port:
            for sg in port['width']:
                match sg['kind']:
                    case 'int' | 'str':
                        sgs.append(sg['value'])
                    case 'bexpr':
                        match sg['oper']:
                            case 'Minus:':
                                opr = '-'
                            case 'Plus:':
                                opr = '+'
                            case 'Times:':
                                opr = '+'
                            case _:
                                opr = '-'
                        new_sg = parse_val(sg['args'][0]) + opr +  parse_val(sg['args'][1])
                        sgs.append(new_sg)
                aa=0
        if not 'direct' in port:
            found = False
            for dcls in mod['decls']:
                for dcl in dcls:
                    if dcl['name'] == port['name']:
                        direct = dcl['kind']
                        mod['io_ports'][i]['direct'] = dcl['kind']
                        found = True
                        break
                    if found == True:
                        break
                if found == True:
                    break
            assert found == True, 'Can not ascertain direction of pin'
        else:
            match port['direct']:
                case 'Input:': 
                    direct = 'Input'
                case 'Output:':
                    direct = 'Output'
                case 'Inout:':
                    direct = 'Inout'
        pin = [port['name'], direct, pin_nmb, sgs]
        pins.append(pin)
        pin_nmb += 1
    pinOrdDct[mod['module']] = pins
    pinOrdDct = {k: pinOrdDct[k] for k in sorted(pinOrdDct)}
    write_pin_order(glbls.pinFile, pinOrdDct)
    aa=0
    return pins

_SUPPLY_LAST = ('VDD', 'VSS')    # always the last ports, in this order


def fix(mods, pinOrdDct):
    for mod in mods:
        pins = pinOrdDct.get(mod['module'])
        if pins == None:
            print(f"{mod['module']} not in pinOrdDct, will generate a pinorder from verilog order")
            # Assume mod is from a verilog file so make a new pinOrder
            # dct from the order of porst in mod['io_ports']
            pins = make_pin_order(mod, pinOrdDct)
        io_ports = mod['io_ports']
        if not io_ports or io_ports == [] or not pins or pins == []:
            continue
        # Validate pinOrder entry against actual io_ports; regenerate if stale.
        if _pin_name_set(pins) != _port_name_set(io_ports):
            print(f"[pin_order] STALE: {mod['module']} pinOrder "
                  f"{sorted(_pin_name_set(pins))} != ports {sorted(_port_name_set(io_ports))} "
                  f"— regenerating from Verilog")
            pins = make_pin_order(mod, pinOrdDct)
            if _pin_name_set(pins) != _port_name_set(io_ports):
                raise PinOrderError(
                    f"{mod['module']}: regenerated pinOrder still mismatched.\n"
                    f"  pinOrder: {sorted(_pin_name_set(pins))}\n"
                    f"  io_ports: {sorted(_port_name_set(io_ports))}"
                )
        # Same names but a different width is stale too (designer, 2026-11-18: a packed
        # 2-d bus C[15:0][23:0], flattened to C[383:0], kept its old [23:0] entry).
        if _refresh_pin_widths(mod, pins):
            write_pin_order(glbls.pinFile, {k: pinOrdDct[k] for k in sorted(pinOrdDct)})
        # (No early exit when every pin is a combined pair: the Verilog
        # header order isn't the standard order -- e.g. KM_AND2_DIFF declares
        # VDD,VSS before OP,ON -- and parents connect by position.)
        # Match every plain pin first (fuzzy, as before), then resolve each
        # combined pin (e.g. 'VDD,VSS', or a differential pair like 'CP,CN')
        # by matching its constituent names exactly against the io_ports not
        # already consumed. Build the result in pinOrder order, expanding each
        # combined pin *at its own position*: appending combined pins after
        # all plain pins (as this used to) is only right when the combined pin
        # is last, as 'VDD,VSS' always is -- for CNTRE4/KM_CNTR4E/KM_SLTCH it
        # moved 'CP,CN' from third to after QP, and parents connect to these
        # ports by position.
        plain = {}          # index in pins -> matched io_port
        combined_idx = []
        for k, pin in enumerate(pins):
            if ',' in pin[0]:   # combined pin -- resolved below
                combined_idx.append(k)
                continue
            scored = [(difflib.SequenceMatcher(None, prt['name'].upper(), pin[0].upper()).ratio(), prt)
                      for prt in io_ports]
            best_ratio, best_prt = max(scored, key=lambda x: x[0])
            if glbls.show_toks and best_ratio < 1.0:
                print(f"ratio: {best_ratio:.3f}, pin: {pin[0]}, matched: {best_prt['name']}")
            if best_ratio >= 0.65:
                plain[k] = best_prt
            else:
                try:
                    assert False, 'Port ordering failed; mislabelled port'
                except AssertionError as ex:
                    if glbls.show_toks:
                        print(f"Error: {ex}")
                        breakpoint()
                    raise

        expanded = {}       # index in pins -> [io_port, ...] of a combined pin
        if combined_idx:
            used_names = {p['name'].upper() for p in plain.values()}
            remaining = [p for p in io_ports if p['name'].upper() not in used_names]
            for k in combined_idx:
                parts = []
                for part in pins[k][0].split(','):
                    part = part.strip().upper()
                    for i, prt in enumerate(remaining):
                        if prt['name'].upper() == part:
                            parts.append(prt)
                            del remaining[i]
                            break
                expanded[k] = parts

        new_io_ports = []
        for k in range(len(pins)):
            if k in plain:
                new_io_ports.append(plain[k])
            else:
                new_io_ports.extend(expanded.get(k, []))

        # Project standard: VDD,VSS are always the last two ports, in that
        # order, whatever position the symbol's pinOrder gives them.
        # Parents that connect by name (port: FRQ, ...) are unaffected; a
        # parent that connects by position follows the *symbol's* pin order,
        # so a symbol that breaks the standard is reported for fixing.
        supplies = [p for name in _SUPPLY_LAST for p in new_io_ports
                    if p['name'].upper() == name]
        standard = [p for p in new_io_ports
                    if p['name'].upper() not in _SUPPLY_LAST] + supplies
        if standard != new_io_ports:
            print(f"[pin_order] {mod['module']}: pinOrder puts "
                  f"{'/'.join(_SUPPLY_LAST)} before other pins -- moved them last "
                  f"(project standard); renumber the symbol's pins to match, or a "
                  f"parent that connects by position will be miswired")
        new_io_ports = standard

        mod['io_ports'] = new_io_ports
        '''
        cmps = mod['components']
        for i, cmp in enumerate(cmps):
            ordrCmpPrts(cmp, pinOrdDct)
            cmps[i] = cmp
            aa=0
        mod['components'] = cmps
        '''
        aa=0
    return mods

def arg2val(arg):
    match arg['kind']:
        case 'int':
            val = int(arg['value'])
        case 'float':
            val = float(arg['value'])
        case _:
            val = None
    return val

def try_eval(evl_dct):
    match evl_dct['kind']:
        case 'bexpr':
            match evl_dct['oper']:
                case 'Times:':
                    try:
                        args0 = arg2val(evl_dct['args'][0])
                        args1 = arg2val(evl_dct['args'][1])
                        if args0 == None or args1 == None:
                            return None
                        else:
                            val = args0 * args1
                    except:
                        return None
                case 'Plus:':
                    try:
                        args0 = arg2val(evl_dct['args'][0])
                        args1 = arg2val(evl_dct['args'][1])
                        if args0 == None or args1 == None:
                            return None
                        else:
                            val = args0 + args1
                    except:
                        return None
                case 'Minus:':
                    try:
                        args0 = arg2val(evl_dct['args'][0])
                        args1 = arg2val(evl_dct['args'][1])
                        if args0 == None or args1 == None:
                            return None
                        else:
                            val = args0 - args1
                    except:
                        return None
                case 'Divide:':
                    try:
                        args0 = arg2val(evl_dct['args'][0])
                        args1 = arg2val(evl_dct['args'][1])
                        if args0 == None or args1 == None:
                            return None
                        else:
                            if not args1 > glbls.eps:
                                return None
                            val = args0 / args1
                    except:
                        return None
                case _:
                    return None
        case 'uexpr':
            match evl_dct['oper']:
                case 'Uminus:', 'Minus:':
                    try:
                        args0 = arg2val(evl_dct['args'][0])
                        if args0 == None:
                            return None
                        else:
                            val = -args0
                    except:
                        return None
                case _:
                    return None
    return val

pinOrdrFls = glbls.pinOrdrFls

re1 = re.compile(r'(\w+)-1')

ast_modules = glbls.ast_modules

# Lexer and parser are expensive to build (PLY regenerates tables).
# Cache them so run_all() pays the cost once instead of once per file.
_lex_cache = None
_parser_cache = {}   # keyed by start symbol


class _SilentLog:
    """Drop-in PLY errorlog that suppresses all output."""
    def warning(self, *a, **kw): pass
    def error(self, *a, **kw): pass
    def info(self, *a, **kw): pass
    def debug(self, *a, **kw): pass

_SILENT_LOG = _SilentLog()


def _ply_errorlog():
    return None if glbls.show_toks else _SILENT_LOG


def _get_lexer():
    global _lex_cache
    if _lex_cache is None:
        _lex_cache = lex(debug=glbls.show_toks, errorlog=_ply_errorlog())
    return _lex_cache


_pin_table = {'key': None, 'data': {}}


def _prepare_yml(md_flnm):
    """Copy a just-written .mod to CircuitLib -- what `vy prepare_yml.py <md_flnm>` did, but
    without starting a second Python for every .mod (about 1 s each; designer, 2026-11-19).

    Like that separate program, copy_mod_to_circlib gets the pin-order table as
    glbls.pinFile holds it now (parse_ast may rewrite the file between .mod files), and
    parse_ast's own glbls.pinOrdrDct is left as it was."""
    import time
    st = os.stat(glbls.pinFile)
    key = (st.st_mtime_ns, st.st_size, st.st_ino)
    # (mtimes are kept to a few ms: a file changed in the last 2 s is always reread)
    if _pin_table['key'] != key or time.time() - st.st_mtime < 2:
        _pin_table['data'], _pin_table['key'] = read_pin_order(glbls.pinFile) or {}, key
    saved = glbls.pinOrdrDct
    glbls.pinOrdrDct = _pin_table['data']
    try:
        copy_mod_to_circlib(md_flnm, Path(md_flnm).stem)
    finally:
        glbls.pinOrdrDct = saved


def _get_parser(start_sym):
    if start_sym not in _parser_cache:
        _parser_cache[start_sym] = yacc(
            debug=glbls.show_toks,
            start=start_sym,
            errorlog=_ply_errorlog(),
        )
    return _parser_cache[start_sym]


def get_inst_nms(mods):
    cmp_names = []
    for mod in mods:
        if not 'components' in mod or mod['components'] is None:
            continue
        for cmp in mod['components']:
            if not cmp['kind'] == 'verilog':
                continue
            if not cmp['module'] in cmp_names:
                cmp_names.append(cmp['module'])
    glbls.cmp_names = cmp_names
    return cmp_names

def make_pinorder_fl():
    pinOrdrDct = read_pin_order(glbls.pinFile)
    for pinOrdrFl in glbls.pinOrdrFls:
        pinOrdrDct2 = read_pin_order(pinOrdrFl)
        pinOrdrDct = {**pinOrdrDct2, **pinOrdrDct}
        aa=0

    pinOrdrDct = {k: pinOrdrDct[k] for k in sorted(pinOrdrDct)}
    write_pin_order(glbls.pinFile, pinOrdrDct)
    aa=0

# Nodes whose children are closed by a sentinel line (add_endblk_markers). SystemCall:
# its arguments run until the sentinel, so `$signed(X) >>> 2` keeps the 2 as the shift's
# operand instead of a second argument of $signed (2026-11-25, TST_COEFF_MLTPLY).
_END_MARKER = {'Block:': 'EndBlk:', 'SystemCall:': 'EndSysCall:'}


def add_endblk_markers(text):
    """Insert 'EndBlk:' sentinel lines after each Block: node's children
    (and 'EndSysCall:' after each SystemCall:'s arguments, see _END_MARKER).

    The pyverilog show() format uses indentation to encode tree structure.
    PLY ignores whitespace, so we explicitly mark where each Block: ends
    by inserting 'EndBlk:' when indentation returns to the Block's level.
    This resolves the shift-reduce conflict for nested if-statements
    appearing as else-clauses inside blocks.
    """
    lines = text.splitlines()
    result = []
    # Stack entries: (indent, is_block) — is_block True for 'Block:' lines
    stack = []

    for line in lines:
        stripped = line.lstrip()
        if not stripped:
            continue
        indent = len(line) - len(stripped)

        # Close any open entries at >= this indent level before adding line
        while stack and stack[-1][0] >= indent:
            popped_indent, kind = stack.pop()
            if kind:
                result.append(' ' * popped_indent + kind)

        result.append(line)
        stack.append((indent, _END_MARKER.get(stripped.split(':', 1)[0] + ':')))

    # Flush any remaining open blocks
    while stack:
        popped_indent, kind = stack.pop()
        if kind:
            result.append(' ' * popped_indent + kind)

    return '\n'.join(result)

# start = 'assignlist'
# start = 'spcfy_blck'
start = 'modules'
# start = 'module_def'

_LEAKED_DECL_KINDS = ('Input', 'Output', 'Inout', 'Wire', 'Reg', 'Integer', 'Real')


def reclassify_leaked_decls(mod):
    """Move decl_item dicts that leaked into behav_blcks back into decls.

    Root cause: `p_exec` (grammar) lists `decl` as a valid `exec` alternative,
    and `module_def : ... decls execs` requires all decls to precede all execs
    in a single derivation. pyverilog's ast dump does not guarantee that order —
    for a purely-behavioral module whose `Decl:` blocks (Input/Output/...) come
    *after* its first `assign`/`always` in the dump (e.g. DG_AND2_2X1, where
    Assignlist precedes both Decl: blocks), the parser reduces `decls` via the
    `decls: empty` alternative (giving the degenerate `[None]`) before it ever
    sees a Decl, then swallows the trailing Decl blocks into `execs` instead —
    via the `exec: decl` alternative. `p_execs` then flattens each decl's bare
    decl_item list directly into the top-level list
    (`isinstance(p[2], list): p[0] = p[1] + p[2]`), so individual
    `{kind: Input, name: ...}` items end up as loose top-level `behav_blcks`
    entries. Swift's CircDef decoder rejects `kind: Input`/`Output` there
    outright, and even where it tolerates a leaked kind (`Reg`/`Integer`, via
    the `.regblck` case), CircDef.toNodesArryVal() only reads node widths from
    `decls` — so a leaked `Reg`/`Wire` silently gets no properly-sized node.

    This reclassifies any such leaked decl_item found in behav_blcks back into
    decls (grouped by kind, appended after any decls the parser did capture),
    and drops the `[None]` placeholder decls picks up from the `empty` rule.
    Must run before infer_circuit_type(), which would otherwise misclassify a
    module using the "all_gates" rule due to spurious Input/Output entries in
    behav_blcks.
    """
    behav = mod.get('behav_blcks')
    if not isinstance(behav, list):
        return

    clean = []
    leaked_by_kind = {}
    leaked_order = []
    for item in behav:
        if isinstance(item, dict) and item.get('kind') in _LEAKED_DECL_KINDS:
            kind = item['kind']
            if kind not in leaked_by_kind:
                leaked_by_kind[kind] = []
                leaked_order.append(kind)
            leaked_by_kind[kind].append(item)
        else:
            clean.append(item)

    decls = [g for g in (mod.get('decls') or []) if g]  # drop `[None]` from `decls: empty`

    if not leaked_order and len(decls) == len(mod.get('decls') or []):
        return  # nothing leaked, nothing to normalize

    mod['behav_blcks'] = clean
    for kind in leaked_order:
        decls.append(leaked_by_kind[kind])
    mod['decls'] = decls


_INSTANCE_KINDS = ('instance', 'async', 'sync', 'subcirc')


def _instance_circuit(blk, mods_by_name, visiting):
    """circuit value of one child instance block, or None if unknown.

    Order: the instance's own override (.circuit("...") in the netlist, which
    the parser stores as a `circuit` param or as the block's kind), then a
    sibling module parsed from the same source (inferred first, recursively),
    then the module's upstream declaration (circuit_lookup.declared_value).
    """
    for prm in blk.get('params') or []:
        if isinstance(prm, dict) and prm.get('name') == 'circuit' \
                and prm.get('value') in circuit_lookup.VALID_VALUES:
            return prm['value']
    if blk.get('kind') in circuit_lookup.VALID_VALUES:
        return blk['kind']
    child = blk.get('module')
    sibling = (mods_by_name or {}).get(child)
    if sibling is not None and child not in visiting:
        infer_circuit_type(sibling, mods_by_name, visiting | {child})
        for prm in sibling.get('params') or []:
            if prm.get('name') == 'circuit':
                return prm.get('value')
    return circuit_lookup.declared_value(child)


def infer_circuit_type(mod, mods_by_name=None, visiting=frozenset()):
    """Infer 'circuit' param when it was not explicitly declared in Verilog.

    A parameter is treated as explicit if it exists in mod['params'] without
    the '_inferred' marker set by p_params().  Explicit declarations are
    honored so that symbol template values like circuit=sync survive.

    mods_by_name: the other modules parsed from the same source ({name:
    mod}), so a structural module's children can be classified first.

    Rules, in order:
      - explicit `parameter circuit` in this parse → kept
      - declared upstream (circuit_values.yml, ver_lib/<M>.v, aggregate cell
        library; see circuit_lookup.py) → that value. This is what keeps a
        submodule embedded in an xschem netlist -- which can never carry its
        own `parameter circuit` (Circuit_Param_Problem.md) -- from being
        re-inferred and overwriting its correct ver_lib value.
      - any always block (edge or level sensitive) → 'sync'
      - child instances → derived from the children: all async → 'async',
        otherwise (a sync/subcirc child, or one whose value is unknown)
        → 'subcirc'. Gates and assigns alongside them count as async.
      - only gate primitives / assign-based combinational logic → 'async'
      - no behavioral content at all → 'async'
    """
    params = mod.get('params') or []

    # Honor an explicit Verilog `parameter circuit = "..."` declaration.
    explicit = [p for p in params if p.get('name') == 'circuit' and not p.get('_inferred')]
    if explicit:
        # Remove any leftover _inferred marker from previous runs.
        for p in params:
            p.pop('_inferred', None)
        return

    circuit_val = circuit_lookup.declared_value(mod.get('module', ''))

    behav = mod.get('behav_blcks')
    if circuit_val is None:
        circuit_val = 'async'
        has_always = False
        child_vals = []

        for blk in behav or []:
            if not isinstance(blk, dict):
                continue
            kind = blk.get('kind')
            if kind == 'always':
                has_always = True
            elif kind in _INSTANCE_KINDS and blk.get('module'):
                val = _instance_circuit(blk, mods_by_name, visiting | {mod.get('module')})
                if val is None:
                    print(f"[infer_circuit_type] {mod.get('module')}: circuit value of "
                          f"{blk.get('name')} ({blk.get('module')}) unknown -- "
                          f"treating it as not async")
                child_vals.append(val)
            # gate / assign / specify / initial: combinational or annotation only

        if has_always:
            # Both edge-sensitive and level-sensitive always blocks are sequential
            circuit_val = 'sync'
        elif child_vals:
            circuit_val = circuit_lookup.combine(child_vals)
        else:
            # Gate primitives, continuous assignments, or nothing at all
            circuit_val = 'async'

    # Replace any inferred placeholder or add a new circuit param.
    new_params = [p for p in params if p.get('name') != 'circuit']
    mod['params'] = [{'kind': 'str', 'name': 'circuit', 'value': circuit_val}] + new_params

def parse_ast(in_fil):
    global start
    lexer = _get_lexer()
    
    # in_dct = rd_yml(in_fil)
    # modules = in_dct['string']

    # We have deprecated in_dct which only containted name: and string:; we don't need yaml for this
    # and it made looking at the ast string much more difficult

    if in_fil.endswith('yml'):
        in_fil = in_fil.replace('yml', 'ast')
    modules = rd_file(in_fil)

    lns = modules.splitlines()
    mod_strts = [i for (i,ln) in enumerate(lns) if ln.startswith('    ModuleDef:')]
    mod_ends = mod_strts[1:] + [len(lns)]
    mods = []
    nm_re = re.compile(r'.*?ModuleDef: ([^\s\(]*).*')

    name = ''
    for i in range(len(mod_strts)):
        mod_lns = lns[mod_strts[i]:mod_ends[i]]
        mtch = nm_re.match(mod_lns[0])
        base_nm = mtch.group(1)
        if i == 0:
            name = base_nm

        md = '\n'.join(mod_lns) + '\n'

        md_flnm = glbls.astStore + base_nm + '.ast'
        wrt_file(md_flnm, md)

        mods.append(md)
        aa=0

    pin_fil = glbls.pinFile

    # parseIn = parseIn1
    # parseIn = modules

    parseIn = add_endblk_markers(modules)

    if parseIn.startswith('Source:'):
        start = 'modules'
    elif parseIn.startswith('    ModuleDef:') or parseIn.startswith('ModuleDef:'):
        start = 'module_def'

    parser = _get_parser(start)

    lexer.input(parseIn)

    if glbls.show_toks:
        for tok in lexer:
            print(tok)

    # yacc.yacc(debug=True)

    parse_rtrn = parser.parse(parseIn, debug=glbls.show_toks)
    if mods is None:
        return None

    # pr(mods)

    if glbls.mk_pin_file == True:
        make_pinorder_fl()

    if isinstance(parse_rtrn, list):
        mods = parse_rtrn
        glbls.mod_names = [mod['module'] for mod in mods if mod.get('module')]
        glbls.inst_names = get_inst_nms(mods)

        if mods != [] and mods[0].get('module'):
            # Recover decls leaked into behav_blcks (execs-before-Decls AST
            # order) BEFORE fix() — make_pin_order() needs them for port
            # directions and crashes on the degenerate [None] placeholder.
            for mod in mods:
                reclassify_leaked_decls(mod)
            if glbls.FIXPINS:
                pinOrdrDct = read_pin_order(pin_fil)
                newMods = fix(mods, pinOrdrDct)
                # note mods is modified so newMods == mods after fixing pins

            outFile = ast_modules + 'circMods.yml'

            writeYaml(outFile, mods)

            mods_by_name = {m.get('module'): m for m in mods if isinstance(m, dict)}
            for mod in mods:
                reclassify_leaked_decls(mod)
                infer_circuit_type(mod, mods_by_name)
                base_nm = mod['module']
                md_flnm = glbls.mod_modules + base_nm + '.mod'
                wrtyml(md_flnm, mod)

                _prepare_yml(md_flnm)

                aa=0

        aa=0
        return glbls.mod_names
    elif isinstance(parse_rtrn, dict):
        mod = parse_rtrn
        reclassify_leaked_decls(mod)
        infer_circuit_type(mod)
        base_nm = mod['module']
        md_flnm = glbls.mod_modules + base_nm + '.mod'
        wrtyml(md_flnm, mod)

        _prepare_yml(md_flnm)
        aa=0
        return base_nm

def run_all():
    import glob
    ast_files = sorted(glob.glob(glbls.ast_modules + '*.ast'))
    results = []
    for path in ast_files:
        try:
            result = parse_ast(path)
            if result is None:
                results.append(('FAIL', path, 'parser returned None (syntax error)'))
            else:
                results.append(('PASS', path, ''))
        except Exception as e:
            results.append(('FAIL', path, str(e)))

    os.makedirs('tests', exist_ok=True)
    out_path = os.path.join('tests', 'parse_ast_results.txt')
    lines = []
    n_pass = sum(1 for r in results if r[0] == 'PASS')
    n_fail = len(results) - n_pass
    for status, path, msg in results:
        name = os.path.basename(path)
        if msg:
            lines.append(f'{status}  {name}  -- {msg}')
        else:
            lines.append(f'{status}  {name}')
    lines.append('')
    lines.append(f'{n_pass} passed, {n_fail} failed out of {len(results)} files')
    wrt_file(out_path, '\n'.join(lines) + '\n')
    print(f'Results written to {out_path}  ({n_pass} passed, {n_fail} failed)')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument("infile", nargs='?', default=None)
    parser.add_argument(
        "-a", "--all",
        action="store_true",
        help="Parse all *.ast files in glbls.ast_modules and write pass/fail to tests/parse_ast_results.txt",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help="Directs the output to a name of your choice",
    )
    args = parser.parse_args()
    if args.all:
        run_all()
    else:
        if not args.infile:
            parser.error("infile is required unless --all is specified")
        # A syntax error leaves the parse empty and no .mod is written; exit 1 so the
        # pipeline reports it instead of recording the step as done (2026-11-25: a stale
        # TST_COEFF_MLTPLY.mod survived a "parse_ast OK" this way).
        if parse_ast(args.infile) is None:
            print(f'parse_ast: ERROR: {args.infile} did not parse (syntax error); no .mod written',
                  file=sys.stderr)
            sys.exit(1)
