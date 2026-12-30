import re

import lib.glbls as glbls
from lib.glbls import rd_yml


def _split_top_level_args(port_list):
    args = []
    depth = 0
    current = []
    for ch in port_list:
        if ch in '{[(':
            depth += 1
        elif ch in '}])':
            depth -= 1
        if ch == ',' and depth == 0:
            args.append(''.join(current))
            current = []
        else:
            current.append(ch)
    args.append(''.join(current))
    return args


_MODULE_RE = re.compile(r'\bmodule\b.*?\bendmodule\b', re.DOTALL)
# One row of a 2-d bus declared on its own, as xschem writes it: `[15][23:0] D`.
_ROW_DECL_RE = re.compile(
    r'\b(input|output|inout|wire)\b(\s+wire\b)?(\s*)\[\s*(\d+)\s*\](\s*\[\s*\d+\s*:\s*\d+\s*\])'
    r'(\s*)([A-Za-z_]\w*)\b')


def _blank_comments(text):
    """Comment contents replaced by spaces, so offsets still match `text`."""
    def _blank(m):
        return ''.join(c if c == '\n' else ' ' for c in m.group(0))
    text = re.sub(r'/\*.*?\*/', _blank, text, flags=re.DOTALL)
    return re.sub(r'//[^\n]*', _blank, text)


# A port xschem writes for one symbol pin that joins several buses: `input wire [19:0],O254_[19:0],...,O0_[19:0] O255_,`
_JOINED_PORT_RE = re.compile(
    r'^([ \t]*)(input|output|inout)[ \t]+wire[ \t]+\[(\d+):(\d+)\],((?:\w+\[\d+:\d+\],?)+)'
    r'[ \t]+(\w+)([ \t]*,?)[ \t]*$', re.MULTILINE)


def fix_joined_ports(text):
    """Give a port that joins several buses a legal form.

    ROM_DCDR20B has one symbol pin for its 256 words, O255_[19:0],O254_[19:0],...,O0_[19:0]. xschem writes
        input wire [19:0],O254_[19:0],...,O0_[19:0] O255_,
    which no Verilog reader accepts, while the parent connects one concatenation of all the bits. The port
    becomes one bus of the total width, in the same place, and the buses are wires joined to it:
        input wire [5119:0] O255_JOIN,
        wire [19:0] O255_ ;  ...  assign { O255_, O254_, ..., O0_ } = O255_JOIN ;
    (an output the other way round). Raises ValueError for an inout, a bus named twice or a name in use.
    """
    def _fix_module(mm):
        mod, added = mm.group(0), []
        mod_name = re.match(r'module\s+(\w+)', mod).group(1)

        def _port(m):
            indent, direct, hi, lo, rest, first, end = m.groups()
            buses = [(first, int(hi), int(lo))] + [(n, int(h), int(l)) for n, h, l in
                                                  re.findall(r'(\w+)\[(\d+):(\d+)\]', rest)]
            port = f'{first}JOIN'
            if direct == 'inout' or len({b[0] for b in buses}) != len(buses) \
                    or re.search(rf'\b{port}\b', mod):
                raise ValueError(f'{mod_name}: cannot rewrite the joined port {first} ({direct})')
            width = sum(abs(h - l) + 1 for _, h, l in buses)
            cat = '{ ' + ', '.join(b[0] for b in buses) + ' }'
            added.extend(f'wire [{h}:{l}] {n} ;' for n, h, l in buses)
            added.append(f'assign {cat} = {port} ;' if direct == 'input' else f'assign {port} = {cat} ;')
            return f'{indent}{direct} wire [{width - 1}:0] {port}{end}'

        new = _JOINED_PORT_RE.sub(_port, mod)
        if not added:
            return mod
        header_end = re.search(r'^\);[ \t]*$', new, re.MULTILINE).end()
        return new[:header_end] + '\n' + '\n'.join(added) + new[header_end:]

    return _MODULE_RE.sub(_fix_module, text) if _JOINED_PORT_RE.search(text) else text


def fix_row_bus_ports(text):
    """Give each separately declared row of a 2-d bus its own name.

    A cell whose symbol has one pin per row of a 2-d bus (KM_MX_16X24: pins
    D[15][23:0] ... D[0][23:0]) is netlisted by xschem as one port per row,
    every one of them named D:

        input wire [15][23:0] D,      ->   input wire [23:0] D_15,
        input wire [14][23:0] D,      ->   input wire [23:0] D_14,

    which Verilog rejects ('D' has already been declared).  xschem also
    declares an internal net built only from row labels from one row
    (`wire [8][23:0] D ;`).  Each row k becomes its own vector NAME_k:
    port lines are renamed in place (so instantiation by position is
    unchanged), an internal row-declared net is replaced by one
    `wire [H:L] NAME_k ;` per row it uses, and every reference NAME[k][j]
    becomes NAME_k[j] (NAME[k][a:b] -> NAME_k[a:b], NAME[k] -> NAME_k).
    The schematic is not changed.  Fully declared 2-d buses
    (`[15:0][23:0] C`) are left alone.  Raises ValueError where a reference
    cannot be renamed (non-constant row, bare NAME) or a new name collides.
    Ports that join several buses are rewritten first (fix_joined_ports).
    """
    text = fix_joined_ports(text)

    def _fix_module(mm):
        mod = mm.group(0)
        masked = _blank_comments(mod)
        decls = list(_ROW_DECL_RE.finditer(masked))
        if not decls:
            return mod
        names = {d.group(7) for d in decls}
        mod_name = re.match(r'module\s+(\w+)', mod).group(1)
        ports = {}   # name -> set of rows declared as ports
        rng = {}     # name -> '[H:L]'
        for d in decls:
            n = d.group(7)
            rng.setdefault(n, re.sub(r'\s+', '', d.group(5)))
            if d.group(1) != 'wire':
                ports.setdefault(n, set()).add(int(d.group(4)))
        # Rows referenced anywhere in the module body.
        ref_re = re.compile(r'(?<![\w.$])(' + '|'.join(map(re.escape, sorted(names))) + r')\b'
                            r'(\s*\[([^\[\]]*)\](?:\s*\[([^\[\]]*)\])?)?')
        used = {n: set() for n in names}
        decl_spans = [(d.start(7), d.end(7)) for d in decls]
        refs = []
        for m in ref_re.finditer(masked):
            if (m.start(1), m.end(1)) in decl_spans:
                continue
            n, idx1, idx2 = m.group(1), m.group(3), m.group(4)
            if idx1 is None or not idx1.strip().isdigit():
                raise ValueError(f'{mod_name}: cannot rename {m.group(0).strip()!r} '
                                 f'(needs a constant row index of {n})')
            used[n].add(int(idx1))
            refs.append((m, n, int(idx1), idx2))
        for n in names:
            for k in ports.get(n, set()) | used[n]:
                if re.search(r'\b' + re.escape(f'{n}_{k}') + r'\b', masked):
                    raise ValueError(f'{mod_name}: {n}_{k} already exists; cannot rename {n}[{k}]')
        edits = []   # (start, end, replacement)
        declared = set()
        for d in decls:
            n, k = d.group(7), int(d.group(4))
            if d.group(1) == 'wire' and not d.group(2):
                # internal net: replace the whole `wire [k][H:L] NAME ;` statement
                # (the first one declares every row used; any others go)
                end = masked.index(';', d.end()) + 1
                rows = [] if n in declared else sorted(used[n] - ports.get(n, set()), reverse=True)
                declared.add(n)
                new = '\n'.join(f'wire {rng[n]} {n}_{r} ;' for r in rows)
                edits.append((d.start(), end, new))
            else:
                edits.append((d.start(), d.end(),
                              f'{d.group(1)}{d.group(2) or ""} {rng[n]} {n}_{k}'))
        for m, n, k, idx2 in refs:
            edits.append((m.start(), m.end(),
                          f'{n}_{k}' if idx2 is None else f'{n}_{k}[{idx2.strip()}]'))
        for s, e, new in sorted(edits, reverse=True):
            mod = mod[:s] + new + mod[e:]
        return mod

    return _MODULE_RE.sub(_fix_module, text)


def fix_array_power_pins(text, registry=None):
    """Fix xschem's $array= power-pin rotation bug (see lib/verilog_fixups.yml).

    Instances of a registered module dropped one of their two trailing
    VDD/VSS args, rotating the surviving one across the array instead of
    supplying both. Only touches instantiations that end in exactly one
    bare VDD or VSS arg (not already the correct `..., VDD, VSS` pair).
    """
    if registry is None:
        registry = rd_yml(glbls.verilog_fixups_file)

    for module_name in registry:
        stmt_re = re.compile(r'\b' + re.escape(module_name) + r'\b[^;]*?;', re.DOTALL)

        def _fix(m):
            stmt = m.group(0)
            parens = list(re.finditer(r'\(([^()]*)\)', stmt))
            if not parens:
                return stmt
            last_paren = parens[-1]
            port_list = last_paren.group(1)
            args = _split_top_level_args(port_list)
            if len(args) < 2:
                return stmt
            last_arg = args[-1].strip()
            prev_arg = args[-2].strip()
            if last_arg not in ('VDD', 'VSS') or prev_arg in ('VDD', 'VSS'):
                return stmt
            prefix = port_list.rpartition(',')[0]
            new_port_list = prefix + ',  VDD  ,  VSS  '
            start, end = last_paren.span(1)
            return stmt[:start] + new_port_list + stmt[end:]

        text = stmt_re.sub(_fix, text)

    return text
