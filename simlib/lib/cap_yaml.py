"""Fast writers of PowerConfig/<bench>/capacitances.yml and wiring_capacitances.yml (init_static_capacitance.py).

The files are byte for byte what lib/glbls.py wrt_yml() writes (tests/test_cap_yaml.py), but the general YAML writer
needs several minutes for a large design (TST_CMPLX_FLTR5: 61 MB). The layout is fixed, so it is filled in here from
templates; only the names are passed to wrt_yml's writer, each different one once, for its quoting rules.
"""
from __future__ import annotations

import functools
import io
from string import Template

import yaml
from ruyaml import YAML

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

SCOPE = "    $key:$note\n"
NODE = "        '$idx':\n"
FIELD = '            $name: $value\n'
BITS = '            $name:\n$items'
BIT = '              - $value\n'
WIRE = "        '$idx': $value\n"


@functools.lru_cache(maxsize=None)
def scalar(v) -> str:
    """v as the YAML writer writes it."""
    if type(v) is int:
        return str(v)
    buf = io.StringIO()
    y = YAML()
    y.width = 1 << 20
    y.dump({'k': v}, buf)
    return buf.getvalue()[3:].rstrip('\n')


def number(v) -> str:
    """A float or int; the ordinary cases without the YAML writer."""
    if type(v) is float:
        r = repr(v)
        if '.' in r and 'e' not in r:
            return r
    return scalar(v)


def write_capacitances(path, capacitances: dict, inst_paths: dict) -> None:
    """{circIndxs: {node index: entry}}; each scope's line ends with its instance path as a comment."""
    bit, field = Template(BIT).substitute, Template(FIELD).substitute
    bits, node, scope = Template(BITS).substitute, Template(NODE).substitute, Template(SCOPE).substitute
    with open(path, 'w') as fp:
        fp.write('capacitances:\n')
        column = None                   # the comments start two spaces after the first one's line, or later
        for ci, circ in sorted(capacitances.items()):
            p, line = inst_paths.get(ci), repr(ci) + ('' if circ else ' {}')
            if p and column is None:
                column = len(line) + 2
            out = [scope(key=repr(ci), note=('' if circ else ' {}')
                         + (' ' * max(1, column - len(line)) + f'# {p}' if p else ''))]
            for idx, entry in circ.items():
                out.append(node(idx=idx))
                for name, v in entry.items():
                    if isinstance(v, list):
                        out.append(bits(name=name, items=''.join([bit(value=number(b)) for b in v])))
                    else:
                        out.append(field(name=name, value=scalar(v) if isinstance(v, str) else number(v)))
            fp.write(''.join(out))


def read_tables(path):
    """(total_capac, node_name, regs_total_capac, bus nodes, bit_capac) of a capacitances.yml, keyed by
    (circIndxs, node index), as power_utils.capacitance_tables makes them from the parsed YAML; about 5 times
    faster. None when the file has any line that is not in the layout above (edited by hand, say): then the caller
    parses it as YAML."""
    from lib.glbls import PrettySafeLoader
    cap, names, regs, bus, bits = {}, {}, {}, set(), {}
    known = {}                                      # written name -> name
    key, ci, lst = None, None, None
    with open(path) as fp:
        if fp.readline() != 'capacitances:\n':
            return None
        try:
            for ln in fp:
                if ln.startswith('              - '):
                    if lst is None:
                        return None
                    lst.append(float(ln[16:]))
                elif ln.startswith('            ') and ln[12] not in ' #':
                    name, _, v = ln[12:].partition(':')
                    v, lst = v.strip(), None
                    if name == 'total_capac':
                        cap[key] = float(v)
                    elif name == 'node_name':
                        n = known.get(v)
                        if n is None:
                            n = known[v] = str(yaml.load(v, Loader=PrettySafeLoader)) if v else 'None'    # a net named ON stays 'ON'
                        names[key] = n
                    elif name == 'nbits':
                        if int(v) > 1:
                            bus.add(key)
                    elif name == 'bit_capac':
                        if v:
                            return None
                        lst = bits[key] = []
                    elif name == 'regs_total_capac':
                        regs[key] = float(v)
                elif ln.startswith("        '") and ln.endswith("':\n"):
                    key, lst = (ci, int(ln[9:-3])), None
                    if key in cap:
                        return None
                    cap[key], names[key] = 0.0, ''
                elif ln.startswith('    (') and '):' in ln:
                    ci, lst = tuple(int(x) for x in ln[5:ln.index('):')].split(',') if x.strip()), None
                    rest = ln[ln.index('):') + 2:].strip()
                    if rest and rest[0] != '#' and rest.split('#')[0].strip() != '{}':
                        return None
                else:
                    return None
        except (ValueError, IndexError, yaml.YAMLError):
            return None
    if any(k not in bus for k in bits):
        bits = {k: v for k, v in bits.items() if k in bus}
    return cap, names, regs, bus, {k: v for k, v in bits.items() if v}


def write_wiring(path, nodes_by_circ: dict, value: float) -> None:
    """The default wiring file: every node of every scope at the same value."""
    wire, scope = Template(WIRE).substitute, Template(SCOPE).substitute
    with open(path, 'w') as fp:
        fp.write('wiring_capacitances:\n')
        for ci, nodes in nodes_by_circ.items():
            fp.write(scope(key=repr(ci), note='' if nodes else ' {}')
                     + ''.join([wire(idx=i, value=number(value)) for i in nodes]))
