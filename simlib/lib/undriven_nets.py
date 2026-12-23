"""Nets inside a cell that nothing drives (designer, 2026-11-19).

undriven_nets(netlist) reads the Verilog netlist xschem wrote for a test bench and, for every module
defined in it (the bench and each cell netlisted from a schematic), lists the nets whose only
connections are instance input pins: not a port of that module, never assigned, and on no output or
inout pin. In a digital simulation such a net floats (z) and everything after it is unknown (x):
SIG19 in KM_COEFF_MUX1 made TST_COEFF_GEN's output O unknown for a whole run.

Pins are matched by position, as iverilog matches them: an instance's connections are split like
makeTB.py splits xschem's pin pairs (`{ A,B}` -> `A, B`) and paired with the instantiated module's
ports in declaration order. Port directions come from that module's Verilog: in the netlist, or in
the library files of lib/undriven_nets.yaml. An instance whose module isn't found, or whose
connection count doesn't match its ports, counts as driving all its nets (no false alarms).
A net named <base><n> in a cell that also has a bus <base>[hi:lo] covering n gets a suggestion:
"did you mean <base>[<n>]?".
"""
from __future__ import annotations

import re
from pathlib import Path
from lib.folders import local
from string import Template

import yaml

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())

_MODULE_RE = re.compile(r'\bmodule\s+([A-Za-z_]\w*)(.*?)\bendmodule\b', re.S)
_SCH_RE = re.compile(r'//\s*sch_path:\s*(\S+)\s*$')
_PAIR_RE = re.compile(r'\{ (\w+),(\w+)\}')            # makeTB.py re1: xschem's pin pairs
_IDENT_RE = re.compile(r"(?<![\w'$])([A-Za-z_]\w*)")
_DIRS = ('input', 'output', 'inout')
_KEYWORDS = {'module', 'endmodule', 'input', 'output', 'inout', 'wire', 'reg', 'assign',
             'parameter', 'localparam', 'always', 'initial', 'begin', 'end', 'specify',
             'endspecify', 'supply0', 'supply1', 'tri', 'integer', 'genvar', 'generate',
             'endgenerate', 'function', 'endfunction', 'task', 'endtask', 'defparam', 'signed'}


def _strip_comments(text: str) -> str:
    text = re.sub(r'/\*.*?\*/', ' ', text, flags=re.S)
    return re.sub(r'//[^\n]*', '', text)


def _split_top(s: str, sep: str = ',') -> list[str]:
    """Split s at sep outside (), [] and {}."""
    out, depth, cur = [], 0, []
    for ch in s:
        if ch in '([{':
            depth += 1
        elif ch in ')]}':
            depth -= 1
        if ch == sep and depth == 0:
            out.append(''.join(cur)); cur = []
        else:
            cur.append(ch)
    out.append(''.join(cur))
    return [x.strip() for x in out if x.strip()]


def _balanced(s: str, start: int) -> int:
    """Index just past the parenthesis group opening at s[start] == '('."""
    depth = 0
    for i in range(start, len(s)):
        if s[i] == '(':
            depth += 1
        elif s[i] == ')':
            depth -= 1
            if depth == 0:
                return i + 1
    return len(s)


def _header(body: str) -> tuple[str, str]:
    """(port list text, rest of the module) of a module body following its name."""
    i = 0
    s = body.lstrip()
    off = len(body) - len(s)
    if s.startswith('#'):
        j = s.index('(')
        i = _balanced(s, j)
        s2 = s[i:].lstrip()
        off += len(s) - len(s2) + 0
        s = s2
        i = 0
    if not s.startswith('('):
        return '', s
    end = _balanced(s, 0)
    return s[1:end - 1], s[end:].lstrip(' ;\n')


def parse_ports(body: str) -> tuple[list[tuple[str, str]], str]:
    """([(port, direction)] in declaration order, the module's text after its header)."""
    plist, rest = _header(body)
    ports: list[tuple[str, str]] = []
    if re.search(r'\b(input|output|inout)\b', plist):            # ANSI header
        direction = None
        for item in _split_top(plist):
            m = re.match(r'(input|output|inout)\b(.*)', item, re.S)
            if m:
                direction, item = m.group(1), m.group(2)
            name = re.sub(r'\b(wire|reg|signed|logic)\b', ' ', item)
            name = re.sub(r'\[[^\]]*\]', ' ', name).split()
            if name and direction:
                ports.append((name[-1], direction))
        return ports, rest
    names = [re.sub(r'\[[^\]]*\]', '', p).strip() for p in _split_top(plist)]
    dirs: dict[str, str] = {}
    for m in re.finditer(r'\b(input|output|inout)\b([^;]*);', rest):
        for n in _split_top(re.sub(r'\b(wire|reg|signed)\b|\[[^\]]*\]', ' ', m.group(2))):
            dirs[n.split()[-1] if n.split() else n] = m.group(1)
    return [(n, dirs.get(n, '')) for n in names if n], rest


def _modules(text: str) -> dict[str, tuple[str, str]]:
    """{module: (body, sch_path or '')} of every module in Verilog text."""
    out = {}
    lines_before = text
    for m in _MODULE_RE.finditer(text):
        before = lines_before[:m.start()].rstrip().splitlines()[-3:]
        sch = next((s.group(1) for s in (_SCH_RE.search(l) for l in reversed(before)) if s), '')
        out[m.group(1)] = (m.group(2), sch)
    return out


class _Library:
    """Port lists of modules not defined in the netlist: the library files, then ver_lib."""
    def __init__(self):
        self._mods: dict[str, str] = {}
        for f in CFG['libraries']:
            try:
                text = _strip_comments(local(f).read_text(errors='replace'))
            except OSError:
                continue
            for name, (body, _) in _modules(text).items():
                self._mods.setdefault(name, body)

    def ports(self, name: str) -> list[tuple[str, str]] | None:
        if name not in self._mods:
            f = local(CFG['ver_lib']) / f'{name}.v'
            if not f.exists():
                return None
            body = _modules(_strip_comments(f.read_text(errors='replace'))).get(name)
            if body is None:
                return None
            self._mods[name] = body[0]
        return parse_ports(self._mods[name])[0]


def _instances(rest: str):
    """(module, instance, [connections]) of every instance statement in a module's text."""
    for stmt in _split_top(rest, ';'):
        s = stmt.strip()
        m = re.match(r'([A-Za-z_]\w*)\s*', s)
        if not m or m.group(1) in _KEYWORDS:
            continue
        mod, i = m.group(1), m.end()
        if s[i:].startswith('#'):
            j = s.index('(', i)
            i = _balanced(s, j)
        m2 = re.match(r'\s*([A-Za-z_][\w\[\]]*)\s*\(', s[i:])
        if not m2:
            continue
        start = i + m2.end() - 1
        args = s[start + 1:_balanced(s, start) - 1]
        conns = []
        for a in _split_top(args):
            p = _PAIR_RE.fullmatch(a)
            conns += [p.group(1), p.group(2)] if p else [a]
        yield mod, m2.group(1), conns


def _bases(expr: str) -> set[str]:
    return {n for n in _IDENT_RE.findall(re.sub(r"\[[^\]]*\]|\d+'[bBdDhHoO][0-9a-fA-FxXzZ_]+", ' ', expr))}


def _buses(text: str) -> dict[str, tuple[int, int]]:
    """{name: (hi, lo)} of 1-d buses declared in a module (ports or wires)."""
    out = {}
    for m in re.finditer(r'\b(?:input|output|inout|wire)\b[^;\n]*?\[(\d+):(\d+)\]\s*([A-Za-z_]\w*)', text):
        out.setdefault(m.group(3), (int(m.group(1)), int(m.group(2))))
    return out


def undriven_nets(netlist: Path | str) -> list[str]:
    """One message line per undriven net in the netlist's modules ([] if none)."""
    text = Path(netlist).read_text(errors='replace')
    mods = _modules(text)
    clean = {n: (_strip_comments(b), s) for n, (b, s) in mods.items()}
    lib = _Library()
    port_cache: dict[str, list | None] = {}

    def callee_ports(name):
        if name not in port_cache:
            port_cache[name] = parse_ports(clean[name][0])[0] if name in clean else lib.ports(name)
        return port_cache[name]

    lines = []
    for name, (body, sch) in clean.items():
        ports, rest = parse_ports(body)
        driven = {p for p, d in ports if d in ('input', 'inout')}
        for m in re.finditer(r'\bassign\s+(.*?)=', rest):
            driven |= _bases(m.group(1))
        loads: dict[str, list[str]] = {}
        for mod, inst, conns in _instances(rest):
            cp = callee_ports(mod)
            named = [re.fullmatch(r'\.\s*(\w+)\s*\((.*)\)', c, re.S) for c in conns]
            if all(named) and cp is not None:            # .PIN( net ) connections: by name
                dirs = dict(cp)
                pairs = [((n.group(1), dirs.get(n.group(1), '')), n.group(2)) for n in named]
            elif not any(named) and cp is not None and len(cp) == len(conns):
                pairs = list(zip(cp, conns))             # by position, as iverilog does
            else:
                pairs = None
            if pairs is None or not all(d for (_, d), _ in pairs):
                for c in conns:
                    driven |= _bases(re.sub(r'^\.\s*\w+', '', c))   # unknown pins: may drive
                continue
            for (pin, d), c in pairs:
                if d in ('output', 'inout'):
                    driven |= _bases(c)
                else:
                    for b in _bases(c):
                        loads.setdefault(b, []).append(f'{inst}.{pin}')
        buses = _buses(body)
        for net in sorted(set(loads) - driven):
            hint = ''
            m = re.fullmatch(r'(.*?[A-Za-z_])(\d+)', net)
            if m and m.group(1) in buses:
                hi, lo = buses[m.group(1)]
                if min(hi, lo) <= int(m.group(2)) <= max(hi, lo):
                    hint = setTmplt(CFG['hint'], dict(bus=f'{m.group(1)}[{hi}:{lo}]',
                                                      suggest=f'{m.group(1)}[{m.group(2)}]'))
            lines.append(setTmplt(CFG['item'], dict(cell=name, sch=sch or 'no sch_path',
                                                    net=net, pins=', '.join(loads[net]), hint=hint)))
    return lines
