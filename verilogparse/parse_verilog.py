import sys
import os
import re
import argparse
import yaml
import io
import shlex, subprocess
from pathlib import Path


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
ppx = pprint.PrettyPrinter(indent=2).pprint
from debug_helpers import pp

import lib.glbls as glbls
from lib.glbls import rd_file, wrt_file, rd_yml, wrt_yml
from lib.py_config import py_config

sys.path.insert(100,'/home/Dropbox/programming/Python/lib/')
from lib.lambda_fncts import *

from import_lib import import_filename

from parse_ast import *
from lib.verilog_fixups import fix_array_power_pins, fix_row_bus_ports

# the next line can be removed after installation
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# sys.path.insert(0, '/home/Dropbox/programming/Verilog/Pyverilog')

import pyverilog
from pyverilog.vparser.parser import parse as vrlg_parse
from pyverilog.vparser.ast import Node

mdlRe = re.compile(r'(`timescale.*?module (\w+?) .*?endmodule)', re.DOTALL)

def _adjust_lineno(node, offset):
    if not isinstance(node, Node):
        return
    node.lineno = max(1, node.lineno - offset)
    for child in node.children():
        _adjust_lineno(child, offset)

ast_modules = glbls.ast_modules

class NoAliasDumper(getattr(yaml, 'CSafeDumper', yaml.SafeDumper)):   # C writer, same output, 2026-11-19
    def ignore_aliases(self, data):
        return True

def _blank_comments(text: str) -> str:
    """Replace comment contents with spaces, keeping newlines and offsets intact."""
    def _blank(m):
        return ''.join(c if c == '\n' else ' ' for c in m.group(0))
    text = re.sub(r'/\*.*?\*/', _blank, text, flags=re.DOTALL)
    text = re.sub(r'//[^\n]*', _blank, text)
    return text


def _reorder_assigns_after_wire_decls(text: str) -> str:
    """Move continuous `assign` statements after all `wire` declarations.

    xschem's Verilog netlister emits bus-reconstruction `assign` statements
    before the individual `wire` declarations they reference.  pyverilog and
    iverilog both require a net to be declared before it is used.
    """
    module_re = re.compile(
        r'(\bmodule\s+\w+\b.*?\)\s*;)(.*?)(\bendmodule\b)',
        re.DOTALL | re.MULTILINE,
    )

    def _reorder_module(m):
        header, body, footer = m.group(1), m.group(2), m.group(3)
        wire_re = re.compile(r'\b(?:(?:input|output|inout)\s+)?wire\b[^;]*;', re.DOTALL)
        assign_re = re.compile(r'\bassign\b[^;]*;', re.DOTALL)
        # Match against a comment-blanked copy so `wire`/`assign` text that
        # lives inside `//` or `/* */` comments is never mistaken for code
        # (and can't have its terminating `;` swallowed from a real
        # statement further down, e.g. a commented-out multi-line assign).
        masked = _blank_comments(body)
        wire_spans = [m2.span() for m2 in wire_re.finditer(masked)]
        assign_spans = [m2.span() for m2 in assign_re.finditer(masked)]
        if not assign_spans:
            return m.group(0)
        wires = [body[s:e] for s, e in wire_spans]
        assigns = [body[s:e] for s, e in assign_spans]
        remainder = list(body)
        for s, e in wire_spans + assign_spans:
            remainder[s:e] = [c if c == '\n' else ' ' for c in body[s:e]]
        remainder = ''.join(remainder)
        remainder = re.sub(r'\n{3,}', '\n\n', remainder)
        new_body = ''.join(wires) + '\n' + ''.join(assigns) + remainder
        return header + '\n' + new_body + footer

    return module_re.sub(_reorder_module, text)


def _remove_spiceprefix_param_blocks(text: str) -> str:
    """Remove leftover Viewdraw `parameter spiceprefix = X` blocks.

    xschem emits a second Verilog parameter block for the `spiceprefix`
    template variable.  It is meaningless for Verilog simulation and prevents
    iverilog/pyverilog from parsing the module header.
    """
    # Match a standalone parameter block containing only spiceprefix.
    return re.sub(
        r'#\s*\(\s*parameter\s+spiceprefix\s*=\s*[^\)]+\)',
        '',
        text,
        flags=re.DOTALL | re.IGNORECASE,
    )


_RNG2 = r'\[\s*(-?\d+)\s*:\s*(-?\d+)\s*\]'
_DIR_KW = r'(?:input|output|inout|wire|reg|tri|logic|signed)'
_DECL_2D_RE = re.compile(
    r'\b((?:input|output|inout|wire|reg|tri|logic)\b(?:\s+' + _DIR_KW + r'\b)*)\s*'
    + _RNG2 + r'\s*' + _RNG2 + r'\s*'
    r'([A-Za-z_]\w*(?:\s*,\s*(?!' + _DIR_KW + r'\b)[A-Za-z_]\w*)*)')
_MODULE_RE = re.compile(r'\bmodule\b.*?\bendmodule\b', re.DOTALL)

# The 2-d shape of every bus _flatten_packed_2d flattens, per module: the flat [383:0] is all the
# AST, the .mod and the VCD keep, so the waveform viewer reads the shape from here to show C[15:0]
# [23:0] as 16 rows of 24 bits (designer, 2026-11-19). {module: {net: [[15, 0], [23, 0]]}}
PACKED_2D_FILE = os.path.join(glbls.ast_modules, 'packed_2d.yml')
_packed_2d = {}          # this run's modules (an empty dict: the module has no 2-d bus)


def save_packed_2d(path: str = PACKED_2D_FILE) -> None:
    """Merge this run's modules into packed_2d.yml: each module parsed now replaces its entry,
    and one with no 2-d bus any more is removed, so the file never keeps a stale shape."""
    if not _packed_2d:
        return
    try:
        with open(path) as fp:
            data = yaml.safe_load(fp) or {}
    except FileNotFoundError:
        data = {}
    for mod, nets in _packed_2d.items():
        if nets:
            data[mod] = nets
        else:
            data.pop(mod, None)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as fp:
        yaml.safe_dump(data, fp, sort_keys=True, default_flow_style=None)


def _flatten_packed_2d(text: str) -> str:
    """Rewrite packed 2-d buses as 1-d vectors so pyverilog (Verilog-2001) can parse them.

    xschem netlists 2-d bus pins (e.g. C[15:0][23:0]) as SystemVerilog packed
    arrays, `output wire [15:0][23:0] C`, which iverilog -g2012 compiles but
    pyverilog rejects.  A packed array is the same bits as a flat vector, so
    `[15:0][23:0] C` becomes `[383:0] C` and C[i][j] becomes C[i*24 + j]
    (for descending ranges; ascending ones are counted from the right bound).
    The AST therefore matches iverilog's simulation and VCD dump bit for bit.
    Only the temporary copy given to pyverilog is rewritten; the .v is unchanged.
    Constant integer indices only; anything else raises, naming the reference.
    """
    def _off(i, l, r, what):
        if not min(l, r) <= i <= max(l, r):
            raise ValueError(f'2-d bus flatten: index {i} outside [{l}:{r}] in {what}')
        return i - r if l >= r else r - i

    def _seq(l, r):
        return range(l, r - 1, -1) if l >= r else range(l, r + 1)

    def _flatten_module(mm):
        mod = mm.group(0)
        masked = _blank_comments(mod)
        dims = {}
        out, pos = [], 0
        for d in _DECL_2D_RE.finditer(masked):
            l1, r1, l2, r2 = (int(d.group(k)) for k in (2, 3, 4, 5))
            names = [n.strip() for n in d.group(6).split(',')]
            width = (abs(l1 - r1) + 1) * (abs(l2 - r2) + 1)
            for n in names:
                dims[n] = (l1, r1, l2, r2)
            out.append(mod[pos:d.start()])
            out.append(f'{mod[d.start(1):d.end(1)]} [{width - 1}:0] {mod[d.start(6):d.end(6)]}')
            pos = d.end()
        mname = re.match(r'\s*module\s+(\w+)', masked)
        if mname:
            _packed_2d[mname.group(1)] = {n: [[d[0], d[1]], [d[2], d[3]]] for n, d in dims.items()}
        if not dims:
            return mod
        out.append(mod[pos:])
        mod = ''.join(out)

        ref_re = re.compile(r'(?<![\w.$])(' + '|'.join(map(re.escape, dims)) + r')\s*'
                            r'\[([^\[\]]+)\](?:\s*\[([^\[\]]+)\])?')

        def _sel(expr, l, r, what):
            parts = [p.strip() for p in expr.split(':')]
            try:
                vals = [int(p) for p in parts]
            except ValueError:
                raise ValueError(f'2-d bus flatten: non-constant index in {what}') from None
            if len(vals) == 1:
                return [vals[0]]
            if len(vals) == 2:
                return list(_seq(vals[0], vals[1]))
            raise ValueError(f'2-d bus flatten: cannot read index in {what}')

        def _ref(m):
            name, s1, s2 = m.group(1), m.group(2), m.group(3)
            l1, r1, l2, r2 = dims[name]
            inner_w = abs(l2 - r2) + 1
            what = f'{m.group(0)!r}'
            rows = _sel(s1, l1, r1, what)
            cols = _sel(s2, l2, r2, what) if s2 is not None else list(_seq(l2, r2))
            bits = [_off(i, l1, r1, what) * inner_w + _off(j, l2, r2, what)
                    for i in rows for j in cols]
            groups = [[bits[0]]]
            for b in bits[1:]:
                if b == groups[-1][-1] - 1:
                    groups[-1].append(b)
                else:
                    groups.append([b])
            sels = [f'{name}[{g[0]}]' if len(g) == 1 else f'{name}[{g[0]}:{g[-1]}]'
                    for g in groups]
            return sels[0] if len(sels) == 1 else '{' + ','.join(sels) + '}'

        # Rewrite references outside comments only.
        masked = _blank_comments(mod)
        out, pos = [], 0
        for m in ref_re.finditer(masked):
            out.append(mod[pos:m.start()])
            out.append(_ref(m))
            pos = m.end()
        out.append(mod[pos:])
        return ''.join(out)

    return _MODULE_RE.sub(_flatten_module, text)


# currently we don't handle directives so they are commented out
def rmIncludes(in_fls):
    outFls = []
    for fl in in_fls:
        (dr, bs) = os.path.split(fl)
        out_bs = '__' + bs
        text = rd_file(fl)
        # Strip timing specify blocks.  The vendored pyverilog parser does not
        # handle path-delay expressions such as (46.3*1.0) that appear in the
        # standard-cell library, and the timing data is not needed for the
        # unified-netlist / circuit-lib extraction.
        text = re.sub(r'\bspecify\b.*?\bendspecify\b', '', text, flags=re.DOTALL)
        # Remove leftover spiceprefix parameter blocks and reorder assigns so
        # pyverilog sees declarations before their use.
        text = _remove_spiceprefix_param_blocks(text)
        text = fix_row_bus_ports(text)
        text = _flatten_packed_2d(text)
        text = _reorder_assigns_after_wire_decls(text)
        text = fix_array_power_pins(text)
        lns = text.splitlines()
        if lns and lns[0].startswith('//') and lns[0].endswith('pinOrder.yml'):
            glbls.pin_order_fl = lns[0][3:]
            lns = lns[2:]
        lns2 = []
        lns2.append('`include "TECH_DIG.inc"\n')
        for ln in lns:
            mtch = re.match(r'((?:^`.*)|(?:\${.*}))', ln)
            if mtch:
                ln = '// ' + mtch.group(1) + '\n'
            # Comment out SPICE-only .include cards that xschem carries into
            # the Verilog netlist; they are not valid Verilog syntax.
            ln = re.sub(r'^([ \t]*)\.include\b.*$', r'\1// ' + ln, ln)
            lns2.append(ln + '\n')
        outFl = os.path.join(dr, out_bs)
        wrt_file(outFl, ''.join(lns2))
        outFls.append(outFl)
    save_packed_2d()
    return outFls

def readLib(libFile):

    with open(libFile, 'r') as fp:
        code = fp.read()
    moduleIter = mdlRe.finditer(code)
    libDct = {}
    for mtch in moduleIter:
        print(f'Match: {mtch.group(2)}')
        libDct[mtch.group(2)] = mtch.group(1) + '\n'
        a = 1
    libDctFile = glbls.libDctFile
    with open(libDctFile, 'w') as fp:
        yaml.dump(libDct, fp, default_flow_style=False, indent=2,
            Dumper=NoAliasDumper, sort_keys=False)
    a = 1

def add_parents(node, parent=None):
    if not isinstance(node, Node):
        return
    node.parent = parent
    node.prnt_clss = parent.__class__.__name__
    node.clss = node.__class__.__name__
    for child in node.children():   # child is already a Node
        add_parents(child, node)


def _tech_dig_inc_dirs():
    """Folders to search for `include "TECH_DIG.inc", in order: the std28_lib submodule
    checkout inside the working repo, the std28_lib folder beside a DigRepo copy (git
    archive copies neither the submodule nor the top-level TECH_DIG.inc symlink; designer,
    2026-12-09), then the script's own folder (the working repo's symlink). First that
    actually holds the file wins; if none does, the old behaviour (script's folder)."""
    here = Path(__file__).resolve().parent
    found = [str(p) for p in (here / 'lib/std28_lib', here.parent / 'std28_lib', here)
             if (p / 'TECH_DIG.inc').is_file()]
    return found or [str(here)]


def parse_vlg(in_file):

    if not os.path.isfile(in_file):
        print(f"File {in_file} does not exist. Quitting")
        return

    if not __name__ == '__main__':
        sys.argv = [os.path.basename(__file__), in_file]

    in_fls = [in_file]

    bs_nm = Path(in_file).stem
    fl_dir = os.path.dirname(in_file) + '/'

    vpp_file = fl_dir + bs_nm + '_vpp.v'
    inc_dirs = _tech_dig_inc_dirs()
    cmd = 'vppreproc' + ''.join(' -I' + d for d in inc_dirs) + ' ' + in_file + ' -o ' + vpp_file
    Args = shlex.split(cmd)
    rtrn = subprocess.run(Args, capture_output=True)
    in_fls = [vpp_file]

    # in_fls = glbls.libFile

    fls2 = []
    try:
        fls2 = rmIncludes(in_fls)
        in_fl = fls2[0]

        ast, directives = vrlg_parse(fls2, preprocess_include=inc_dirs + [os.path.dirname(os.path.abspath(__file__))],
                                     preprocess_define=[], debuglog=None)
        _adjust_lineno(ast, ast.lineno - 1)
        add_parents(ast)
    finally:
        # Always clean up the intermediate vppreproc/rmIncludes files, even
        # if parsing raises (e.g. ParseError) — otherwise they linger next
        # to the source .v file and can end up committed by mistake.
        for fl in fls2:
            if os.path.exists(fl):
                os.remove(fl)
        if os.path.exists(vpp_file):
            os.remove(vpp_file)

    bf = io.StringIO()
    ast.show(buf=bf)
    ast_str = bf.getvalue()

    ast_dct = {}
    (dr, bs) = os.path.split(in_fl)
    name = bs.split('.')[0][2:]
    name = name.replace('_vpp','')
    ast_dct['name'] = name
    ast_dct['string'] = ast_str
    if not glbls.pin_order_fl == '':
        ast_dct['pin_order_fl'] = glbls.pin_order_fl
    ast_yml_fl = ast_modules + name + '.yml'
    wrt_yml(ast_yml_fl, ast_dct)
    ast_fl = ast_modules + name + '.ast'
    wrt_file(ast_fl, ast_str)

    file_nm = glbls.default_mod_file
    with open(file_nm, 'w') as outfp:
        ast.show(buf=outfp)

    with open(file_nm, 'r') as infp:
        modules = infp.read()

    a = 1

#     for lineno, directive in directives:
#         print('Line %d : %s' % (lineno, directive))


if __name__ == '__main__':

    parser = argparse.ArgumentParser()
    outFileDflt = ast_modules + 'save.ast'
    parser.add_argument("-o", "--output",
        default=outFileDflt, help="Directs the output to a name of your choice")

    parser.add_argument("infile")
    args = parser.parse_args()
    py_config()

    in_file = args.infile

    parse_vlg(in_file)
