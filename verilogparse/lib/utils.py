# Usage:
#   vy lib/utils.py --add-tech-inc /home/martin/.xschem/ver_lib/
#   vy lib/utils.py mylib.v                   # original behaviour unchanged

import os, sys
from pathlib import Path
from importlib import reload
import re
import importlib.util
from string import Template

script_dir = os.path.dirname(os.path.realpath(__file__))
path = os.path.join(script_dir, "glbls.py")
name = "glbls"
if not name in sys.modules:
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)

try:
    import lib.glbls as glbls
except ModuleNotFoundError as err:
    import glbls as glbls

from glbls import rd_file, wrt_file, rd_yml, wrt_yml

def grep_file(expr, filename):
    pattern = re.compile(expr)

    lns = []
    with open(filename, "r", encoding="utf-8") as f:
        for line in f:
            if pattern.search(line):
                lns.append(line)
    return lns

def get_bs(file_nm):
  return Path(file_nm).stem

def get_kys(dct):
  return list(dct.keys())

def re_ld(module_nm):
  reload(module_nm)

def find_file(filename, directories):
    for directory in directories:
        path = Path(directory) / filename
        if path.is_file():
            return path
    return None

def separate_modules(fl_nm):
    inp_str = rd_file(fl_nm)
    out_drctry = glbls.ver_lib
    written_files = write_modules(inp_str, out_drctry)
    return written_files

_PROVENANCE_RE = re.compile(r'^[ \t]*//[ \t]*(sch_path|sym_path):[ \t]*(\S+)', re.MULTILINE)
_PROVENANCE_TMPLT = '// $key: $path\n'
setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)


def _provenance_header(preamble: str) -> str:
    """Return '// sch_path: ...' / '// sym_path: ...' lines for the module
    whose netlist text is preceded by `preamble` (the text between the
    previous module's endmodule and this module's `module` keyword).
    Paths are resolved, so xschem's '.../xschem_library/../std28_lib/...'
    becomes the real file path. Empty string if xschem wrote none."""
    found = {}
    for key, raw in _PROVENANCE_RE.findall(preamble):
        found[key] = str(Path(raw).expanduser().resolve())   # last one wins
    lines = [setTmplt(_PROVENANCE_TMPLT, {'key': k, 'path': found[k]})
             for k in ('sch_path', 'sym_path') if k in found]
    return ''.join(lines) + ('\n' if lines else '')


def read_provenance(verilog_file) -> dict:
    """Read the provenance header write_modules() puts at the top of a
    ver_lib/<Module>.v file: {'sch_path': Path, 'sym_path': Path} (either
    key may be absent; {} for files split from diglib28_vl.v or written
    before headers existed)."""
    try:
        head = '\n'.join(rd_file(str(verilog_file)).splitlines()[:6])
    except (OSError, UnicodeDecodeError):
        return {}
    return {k: Path(p) for k, p in _PROVENANCE_RE.findall(head)}


_MODULE_BODY_RE = re.compile(r'\bmodule\s+([A-Za-z_][A-Za-z0-9_$]*)\b(.*?)\bendmodule\b', re.DOTALL)
_FIRST_WORD_RE = re.compile(r'^[ \t]*([A-Za-z_][A-Za-z0-9_$]*)', re.MULTILINE)


def analog_modules(verilog_text: str) -> dict[str, str]:
    """{module: why} for every module of a netlist that is analog: it instantiates a
    transistor (lib/analog_devices.yml), or a module of the same netlist that does."""
    import yaml
    with open(Path(__file__).with_name('analog_devices.yml')) as fp:
        devices = set((yaml.safe_load(fp) or {}).get('transistors') or [])
    uses = {m.group(1): set(_FIRST_WORD_RE.findall(m.group(2)))
            for m in _MODULE_BODY_RE.finditer(verilog_text)}
    why = {name: f'contains {", ".join(sorted(words & devices))}'
           for name, words in uses.items() if words & devices}
    grew = True
    while grew:
        grew = False
        for name, words in uses.items():
            hit = sorted((words & set(why)) - {name})
            if name not in why and hit:
                why[name] = f'contains {", ".join(hit)}'
                grew = True
    return why


_COMMENT_RE = re.compile(r'//[^\n]*|/\*.*?\*/', re.DOTALL)
_BIT_PAIR_RE = re.compile(r'\{\s*(\w+(?:\[\d+\])?)\s*,\s*(\w+(?:\[\d+\])?)\s*\}')
_SUPPLIES = {'VDD', 'VDDA', 'VDD_HI', 'VSS', 'VSSA'}        # as Swift's CircDef.swift (supplyNames)
_INSTANCE_RE = re.compile(r'^[ \t]*([A-Za-z_]\w*)\s*(?:#\s*\(|[A-Za-z_]\w*\s*\()', re.MULTILINE)


def _close_paren(text: str, start: int) -> int:
    """text[start] is '('; the position of its ')', or -1."""
    depth = 0
    for i in range(start, len(text)):
        depth += (text[i] == '(') - (text[i] == ')')
        if depth == 0:
            return i
    return -1


def _split_commas(text: str) -> list[str]:
    """Split at the commas that are outside every bracket; the spaces are kept."""
    parts, depth, start = [], 0, 0
    for i, ch in enumerate(text):
        depth += (ch in '([{') - (ch in ')]}')
        if ch == ',' and depth == 0:
            parts.append(text[start:i])
            start = i + 1
    return parts + [text[start:]]


def _ports(module_text: str) -> list[tuple[str, bool]]:
    """Per port of a module, in order: its name, and True if it is one bit wide ([] if the ports can't be read).
    Reads both styles: `(input wire [1:0] D, ...)` and `(D, ...); input [1:0] D;`."""
    text = _COMMENT_RE.sub(' ', module_text)
    m = re.search(r'\bmodule\s+\w+\s*(#\s*)?\(', text)
    if not m:
        return []
    i = m.end() - 1
    end = _close_paren(text, i)
    if m.group(1):                                        # that was the parameter list
        i = text.find('(', end)
        end = _close_paren(text, i) if i != -1 and end != -1 else -1
    if end == -1:
        return []
    names, wide, bus = [], set(), False
    for part in _split_commas(text[i + 1:end]):
        words = re.sub(r'\[[^\]]*\]', ' ', part).split()
        if not words:
            return []
        if len(words) > 1:                                # a new type starts; `output wire QP,QN` shares one
            bus = '[' in part
        names.append(words[-1])
        if bus:
            wide.add(words[-1])
    for decl in re.findall(r'\b(?:input|output|inout)\b([^;]*);', text[end:]):
        if '[' in decl:
            wide.update(re.sub(r'\[[^\]]*\]|\b(?:wire|reg|signed|logic)\b', ' ', decl).replace(',', ' ').split())
    return [(n, n not in wide) for n in names]


def split_bit_pairs(module_body: str, module_text) -> str:
    """Split a pair that names bus bits, { SP[0],SN[0]}, into two connections, where the instantiated
    cell has two separate 1-bit ports (SP,SN) at that place. Two supplies, { VSS,VDD}, are split too where
    those ports are signals (inputs AP,AN tied to fixed levels), as Swift accepts such a pair only on supply
    ports; on supply ports they stay a pair. A pair on one 2-bit port stays whole, and so
    does every pair of an instance whose cell is unknown or whose connections do not fit its ports (a
    warning is printed). module_text(name) returns the text of module `name`, or None."""
    edits = []
    for m in _INSTANCE_RE.finditer(module_body):
        cell, i = m.group(1), m.end() - 1
        if cell == 'module':
            continue
        if '#' in m.group(0):                             # skip the parameters and the instance name
            end = _close_paren(module_body, i)
            nxt = re.compile(r'\s*[A-Za-z_]\w*\s*\(').match(module_body, end + 1) if end != -1 else None
            if not nxt:
                continue
            i = nxt.end() - 1
        end = _close_paren(module_body, i)
        conns = _split_commas(module_body[i + 1:end]) if end != -1 else []
        pairs = [_BIT_PAIR_RE.fullmatch(c.strip()) for c in conns]
        has_bits = any(p and '[' in p.group(0) for p in pairs)
        if not has_bits and not any(p and set(p.groups()) <= _SUPPLIES for p in pairs):
            continue
        ports, at, new = _ports(module_text(cell) or ''), 0, []
        for conn, pair in zip(conns, pairs):
            here = ports[at:at + 2]
            two = bool(pair) and [one_bit for _, one_bit in here] == [True, True]
            tied = two and set(pair.groups()) <= _SUPPLIES and not {name for name, _ in here} <= _SUPPLIES
            at += 2 if two else 1
            new.append(conn.replace(pair.group(0), f'{pair.group(1)}, {pair.group(2)}')
                       if two and ('[' in pair.group(0) or tied) else conn)
        if at == len(ports):
            edits.append((i + 1, end, ','.join(new)))
        elif has_bits:
            print(f'[write_modules] WARNING: {cell}: pairs of bus bits left as they are ('
                  + (f'{at} pins connected, {len(ports)} in its module' if ports else 'its ports are not known')
                  + f'): {" ".join(module_body[m.start():end + 1].split())[:160]}')
    for start, end, new in reversed(edits):
        module_body = module_body[:start] + new + module_body[end:]
    return module_body


def _module_reader(verilog_text: str, *folders):
    """A function name -> module text: from verilog_text first, then NAME.v in the folders."""
    own = {m.group(1): m.group(0) for m in _MODULE_BODY_RE.finditer(verilog_text)}

    def read(name):
        if name not in own:
            path = find_file(f'{name}.v', folders)
            m = path and next((x for x in _MODULE_BODY_RE.finditer(path.read_text(errors='replace'))
                               if x.group(1) == name), None)
            own[name] = m.group(0) if m else None
        return own[name]
    return read


def split_netlist_pairs(netlist: str) -> str:
    """split_bit_pairs() on a whole netlist; cells it does not contain are read from ver_lib.
    Used for the bench netlist (makeTB.py) and by CarrySave tools/cell_check.py."""
    return split_bit_pairs(netlist, _module_reader(netlist, glbls.ver_lib))


def write_modules(verilog_text: str, output_dir: str = '.') -> list[str]:
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    pattern = re.compile(
        r'''
        (?P<timescale>^[ \t]*`timescale[^\n]*\n\s*)?
        (?P<body>
            \bmodule\s+
            (?P<name>[A-Za-z_][A-Za-z0-9_$]*)\b
            .*?
            \bendmodule\b
        )
        ''',
        re.MULTILINE | re.DOTALL | re.VERBOSE
    )

    written_files = []
    include_line = '`include "TECH_DIG.inc"\n\n'

    # xschem's Verilog netlister writes "// sch_path: <file>" (and, for
    # expanded children, "// sym_path: <file>") just before each module it
    # emits. Carry those into the per-module file as a provenance header so
    # ver_lib_refresh.py can tell when ver_lib/<Module>.v is older than the
    # schematic it came from. Modules split from diglib28_vl.v have no such
    # comment and get no header (the aggregate has its own hash check).
    prev_end = 0
    analog = analog_modules(verilog_text)
    module_text = _module_reader(verilog_text, output_path, glbls.ver_lib)

    for match in pattern.finditer(verilog_text):
        module_name = match.group("name")
        provenance = _provenance_header(verilog_text[prev_end:match.start()])
        prev_end = match.end()
        if module_name in analog:
            print(f'[write_modules] {module_name}: analog ({analog[module_name]}) -- '
                  f'SPICE only, not written to ver_lib')
            continue
        timescale = match.group("timescale") or ""
        module_body = match.group("body")
        # Split two-signal data pairs ({CP,CN} -> CP, CN) as before, but keep a
        # power pair whole: xschem writes a combined 'VDD,VSS' pin as {VDD,VSS},
        # and the module must read the same from ver_lib as from its top's netlist
        # (designer, 2026-11-19: "{VDD,VSS} ... must always be the case"; CLA24's
        # CircuitLib differed by which of the two was built last).
        module_body = re.sub(
            r'\{ *([A-Za-z_][A-Za-z0-9_]*), *([A-Za-z_][A-Za-z0-9_]*)\}',
            lambda m: (m.group(0) if {m.group(1), m.group(2)} <= _CIRCLIB_PS_NAMES
                       else f'{m.group(1)}, {m.group(2)}'),
            module_body
        )
        module_body = split_bit_pairs(module_body, module_text)   # pairs of bus bits, 2026-12-17

        # Workaround: the source-library CAP model defaults `value` to `1f`,
        # which is not a legal Verilog numeric literal. Convert it to a string
        # in the generated per-module copy so the parser/simulator accept it.
        if module_name == 'CAP':
            module_body = re.sub(
                r'parameter\s+value\s*=\s*1f\b',
                'parameter value = "1f"', module_body)

        text_to_write = include_line + provenance + timescale + module_body + "\n"
        filename = output_path / f"{module_name}.v"

        if filename.exists():
            filename.chmod(0o644)   # temporarily writable by owner

        filename.write_text(text_to_write, encoding="utf-8")
        filename.chmod(0o444)       # lock again

        written_files.append(str(filename))

    return written_files

def find_files(drctry, suffix='.v'):
    allFiles = [f for f in os.listdir(drctry) if os.path.isfile(os.path.join(drctry, f))]
    files = [f for f in allFiles if f.endswith(suffix)]
    bs_nms = []
    for fl in files:
        bs_nms.append( fl.rsplit('.', 1)[0] )
    bs_nms.sort()
    return bs_nms

_ARITH_OPS = {
    'Plus:':   lambda a, b: a + b,
    'Minus:':  lambda a, b: a - b,
    'Times:':  lambda a, b: a * b,
    'Divide:': lambda a, b: a // b if isinstance(a, int) and isinstance(b, int) else a / b,
    'Mod:':    lambda a, b: a % b,
    'Power:':  lambda a, b: a ** b,
}

def eval_expr(expr, params):
    """Evaluate a parsed expression dict against a params name->value dict.

    Handles int/float literals, identifiers looked up in params, and
    binary arithmetic expressions (bexpr) recursively.
    Accepts either 'type' or 'kind' as the expression type key.
    """
    if isinstance(expr, (int, float)):
        return expr
    typ = expr.get('type') or expr.get('kind')
    if typ in ('int', 'float'):
        return expr['value']
    if typ == 'ident':
        name = expr['name']
        if name not in params:
            raise KeyError(f"eval_expr: parameter '{name}' not found in {list(params)}")
        return params[name]
    if typ == 'bexpr':
        a = eval_expr(expr['args'][0], params)
        b = eval_expr(expr['args'][1], params)
        op = expr['oper']
        if op not in _ARITH_OPS:
            raise ValueError(f"eval_expr: unsupported operator '{op}'")
        return _ARITH_OPS[op](a, b)
    raise TypeError(f"eval_expr: unknown expression type '{typ}': {expr}")

def add_tech_inc(drctry):
    """Prepend `include "TECH_DIG.inc" to every .v file in drctry that lacks it.

    Returns (added, skipped) lists of base names.
    """
    include_line = '`include "TECH_DIG.inc"\n\n'
    base_names = find_files(drctry, '.v')
    added, skipped = [], []
    for base in base_names:
        path = Path(drctry) / (base + '.v')
        text = rd_file(str(path))
        if '`include "TECH_DIG.inc"' in text:
            skipped.append(base)
        else:
            wrt_file(str(path), include_line + text + '\n')
            added.append(base)
    return added, skipped


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(
        description='Verilog utility — split modules or fix includes')
    parser.add_argument('infile', nargs='?',
                        help='Multi-module .v file to split into glbls.ver_lib')
    parser.add_argument('--add-tech-inc', metavar='DIR',
                        help='Prepend `include "TECH_DIG.inc" to .v files in DIR that lack it')
    args = parser.parse_args()

    if args.add_tech_inc:
        added, skipped = add_tech_inc(args.add_tech_inc)
        print(f'Added include: {len(added)}   Already present: {len(skipped)}')
        for f in added:
            print(f'  + {f}')
    elif args.infile:
        separate_modules(args.infile)
    else:
        parser.print_help()

_SHARED_SECTIONS = ['Constants', 'Clock', 'FinishTime', 'TimeSpcs', 'SaveNds']


def _signal_names_from_time_spcs(ts):
    """Return the set of signal names that appear in a TimeSpcs list."""
    names = set()
    for entry in ts or []:
        if isinstance(entry, dict):
            for item in entry.get('vls') or []:
                if isinstance(item, (list, tuple)) and len(item) >= 1:
                    names.add(str(item[0]))
        elif isinstance(entry, (list, tuple)) and len(entry) >= 1:
            names.add(str(entry[0]))
    return names


def _time_sort_key(entry):
    """Sort key for TimeSpcs entries (numeric times first)."""
    if isinstance(entry, dict):
        t = entry.get('tm', 0)
    else:
        t = 0
    try:
        return (0, float(t))
    except (TypeError, ValueError):
        return (1, str(t))


def _merge_time_spcs(incoming_ts, existing_ts):
    """Merge incoming TimeSpcs with existing, replacing whole signals that
    appear in incoming and preserving manual edits on all other signals.

    Supports dict entries {'tm': ..., 'vls': [[name, val], ...]} and flat
    [name, val] entries (treated as time 0).
    """
    incoming_names = _signal_names_from_time_spcs(incoming_ts)

    preserved = []
    for entry in existing_ts or []:
        if isinstance(entry, dict):
            kept_vls = [
                item for item in entry.get('vls', [])
                if isinstance(item, (list, tuple)) and len(item) >= 1
                and str(item[0]) not in incoming_names
            ]
            if kept_vls:
                preserved.append({'tm': entry.get('tm', 0), 'vls': kept_vls})
        elif isinstance(entry, (list, tuple)) and len(entry) >= 1:
            if str(entry[0]) not in incoming_names:
                preserved.append(entry)

    # Drop incoming entries that have no values (shouldn't happen, but be safe).
    incoming = []
    for entry in incoming_ts or []:
        if isinstance(entry, dict):
            if entry.get('vls'):
                incoming.append(entry)
        elif isinstance(entry, (list, tuple)) and len(entry) >= 1:
            incoming.append(entry)

    merged = preserved + incoming
    return sorted(merged, key=_time_sort_key)


def _sync_shared_sections(source_dict, target_path, create_if_absent=False):
    """Merge shared spec sections into target_path, preserving the rest.

    TimeSpcs is merged per-signal so manual edits on signals not touched by
    the source survive. All other shared sections are overwritten, unless the
    target file was created or edited by hand (no `generated: true` marker),
    in which case the sync is skipped with a warning.
    """
    p = Path(target_path)
    if not p.exists() and not create_if_absent:
        return
    existing = rd_yml(str(p)) if p.exists() else {}
    if existing is None:
        existing = {}

    if p.exists() and not existing.get('generated', False):
        print(f'[sync_specs] skipped {p} — file lacks generated:true marker '
              f'(manual edits preserved)')
        return

    for section in _SHARED_SECTIONS:
        if section not in source_dict:
            continue
        if section == 'TimeSpcs':
            existing[section] = _merge_time_spcs(
                source_dict[section], existing.get(section)
            )
        else:
            existing[section] = source_dict[section]
    p.parent.mkdir(parents=True, exist_ok=True)
    wrt_yml(str(p), existing)
    print(f'[sync_specs] synced → {p}')


def sync_all_specs(source_dict, module_name, skip_path=None):
    """Sync shared sections from source_dict to all specs files for this module.

    Targets:
      glbls.iverilog_specs_dir/<module>.yml  — iVerilog  (always create/update)
      ~/.xschem/Sandbox/modules/<module>.yml — Sandbox   (update only if exists)
      glbls.specs_dir/<module>.yml           — Swift     (always create/update)
      glbls.iverilog_specs_dir_shared/<module>.yml — shared IVerilogSpcs copy
                                             (update only if exists)

    skip_path: resolved path of the file just written, so we don't re-write it.
    """
    sandbox_path = Path(glbls.spcs_dir).parent / 'Sandbox' / 'modules' / f'{module_name}.yml'
    targets = [
        (glbls.iverilog_specs_dir + module_name + '.yml', True),  # iVerilog
        (str(sandbox_path),                                False), # Sandbox
        (glbls.specs_dir + module_name + '.yml',           True),  # Swift
    ]
    shared = glbls.iverilog_specs_dir_shared + module_name + '.yml'
    if Path(shared).resolve() != Path(targets[0][0]).resolve():
        targets.append((shared, False))
    skip = Path(skip_path).resolve() if skip_path else None
    for path, create_if_absent in targets:
        if skip and Path(path).resolve() == skip:
            continue
        _sync_shared_sections(source_dict, path, create_if_absent=create_if_absent)


_CIRCLIB_PS_NAMES = frozenset({'VDD', 'VSS', 'GND', 'GNDD', 'VCC', 'AVDD', 'AVSS'})


def _is_ps_concat(node):
    """True if node is a concat whose every segment is a power-supply signal."""
    if not isinstance(node, dict) or node.get('kind') != 'concat':
        return False
    sgmnts = node.get('sgmnts', [])
    return bool(sgmnts) and all(
        isinstance(sg, dict) and sg.get('name', '') in _CIRCLIB_PS_NAMES
        for sg in sgmnts
    )


def _pin_names_by_position(mdl_nm, num_prts, pinOrdrDct):
    """Return [port_name, ...] in xschem symbol pin order for mdl_nm.

    Tries the exact module name first; if the entry count doesn't match
    num_prts, retries after stripping a 'DG_' / 'DIG_' library prefix.
    Falls back to the exact entry regardless of count if nothing matches.
    """
    def try_key(key):
        pins = pinOrdrDct.get(key)
        if pins is not None and len(pins) == num_prts:
            return [p[0] for p in pins]
        return None

    result = try_key(mdl_nm)
    if result is not None:
        return result
    for prefix in ('DG_', 'DIG_'):
        if mdl_nm.startswith(prefix):
            result = try_key(mdl_nm[len(prefix):])
            if result is not None:
                return result
    pins = pinOrdrDct.get(mdl_nm)
    return [p[0] for p in pins] if pins else None


def _load_child_io_ports(module_name):
    """Return the io_ports list for a child module from its .mod file.

    Caches results in glbls so repeated lookups during one run are cheap.
    Returns None if the .mod file cannot be read or has no io_ports.
    """
    cache = getattr(glbls, '_child_io_cache', None)
    if cache is None:
        cache = glbls._child_io_cache = {}
    if module_name in cache:
        return cache[module_name]

    mod_path = glbls.mod_modules + module_name + '.mod'
    try:
        data = rd_yml(mod_path)
    except Exception:
        cache[module_name] = None
        return None
    if not isinstance(data, dict):
        cache[module_name] = None
        return None
    io_ports = data.get('io_ports')
    cache[module_name] = io_ports if io_ports else None
    return cache[module_name]


_CIRCLIB_PS_NAMES = frozenset({'VDD', 'VSS', 'GND', 'GNDD', 'VCC', 'AVDD', 'AVSS'})


def _is_ps_concat(node):
    """True if node is a concat whose every segment is a power-supply signal."""
    if not isinstance(node, dict) or node.get('kind') != 'concat':
        return False
    sgmnts = node.get('sgmnts', [])
    return bool(sgmnts) and all(
        isinstance(sg, dict) and sg.get('name', '') in _CIRCLIB_PS_NAMES
        for sg in sgmnts
    )


def _node_segments(node):
    """Return the list of segment descriptors inside a concat node, or [].

    Handles both the raw YAML form (dict with 'sgmnts') and the canonical
    form produced by mtch_port (list ['concat', [...]]).
    """
    if isinstance(node, dict):
        if node.get('kind') == 'concat':
            return node.get('sgmnts', [])
        if node.get('kind') == 'ident':
            return [node]
        return []
    if isinstance(node, list) and node and node[0] == 'concat':
        return node[1]
    if isinstance(node, str):
        return [{'kind': 'ident', 'name': node}]
    return []


def _expand_pin_groups(pin_names, io_ports):
    """One name per pin, from symbol pin groups ('CP,CN' -> 'CP', 'CN').

    A member label the child module doesn't have as a port (symbol labels can
    differ from Verilog port names, e.g. IP,IN vs INIT,INITN) is named after
    the child port at the same position among the non-supply pins.
    """
    supplies = ('VDD', 'VSS')
    child = [p.get('name') for p in (io_ports or [])]
    child_signal = [n for n in child if n and n.upper() not in supplies]
    flat, sig_idx = [], 0
    for label in pin_names:
        for part in str(label).split(','):
            part = part.strip()
            if part.upper() in supplies:
                flat.append(part)
                continue
            if child and part not in child and sig_idx < len(child_signal):
                part = child_signal[sig_idx]
            flat.append(part)
            sig_idx += 1
    return flat


def _join_pin_pair(pin_names, first, second):
    """Join a `first` pin directly followed by `second` into one group.

    CP followed by CN (or bundled as {CP,CN}) is a differential clock input;
    CP alone is a clock, the same as CLK. KM_CNTR4G's symbol lists CP, CN,
    VDD and VSS as four pins while CNTR8G's netlist passes `{ CP,CN }` and
    `{ VDD,VSS }` as one entry each, so naming entry i after pin i shifted
    every later name by one (CN got D, VDD got VSS; TST_CNTR8G, 2026-10-28).
    """
    out, i = [], 0
    while i < len(pin_names):
        if (str(pin_names[i]).strip() == first and i + 1 < len(pin_names)
                and str(pin_names[i + 1]).strip() == second):
            out.append(f'{first},{second}')
            i += 2
        else:
            out.append(pin_names[i])
            i += 1
    return out


def _pins_fit_entries(pin_names, ports):
    """True if each pin group lands on a netlist entry with that many names:
    'CP,CN' on a two-name concat, 'D' on a single connection."""
    if len(pin_names) != len(ports):
        return False
    for nm, prt in zip(pin_names, ports):
        node = prt.get('node') if isinstance(prt, dict) else None
        n = (len(node.get('sgmnts') or []) if isinstance(node, dict)
             and node.get('kind') == 'concat' else 1)
        if len(str(nm).split(',')) != n:
            return False
    return True


def _pin_names_by_entry(pin_names, io_ports, ports):
    """One pin name (or pair) per netlist entry, or None if they don't fit.

    Goes through the symbol pins and the entries together: a pair such as
    'CP,CN' stays whole on an entry of two names and is split where the netlist
    lists its members separately. KM_CNTR8D passes `CP, CN` as two entries but
    `{VDD,VSS}` as one, so neither whole pairs (9 names) nor all split (11) fit
    its 10 entries, and every name after CP was one pin off (2026-12-17).
    """
    groups = _join_pin_pair(_join_pin_pair(pin_names, 'CP', 'CN'), 'VDD', 'VSS')
    single = _expand_pin_groups(pin_names, io_ports)
    names, first = [], 0
    for group in groups:
        size = len(str(group).split(','))
        if len(names) >= len(ports):
            return None
        entry = ports[len(names)]
        node = entry.get('node') if isinstance(entry, dict) else None
        n = (len(node.get('sgmnts') or []) if isinstance(node, dict)
             and node.get('kind') == 'concat' else 1)
        if size == 1 or n == size:
            names.append(group)
        elif n == 1:
            names.extend(single[first:first + size])
        else:
            return None
        first += size
    return names if len(names) == len(ports) else None


# Clock pin labels that name the same input (CP is an acronym for a clock).
_CLOCK_ALIASES = ('CP', 'CLK')


def _declare_implicit_nets(data):
    """Declare, as 1-bit wires, the plain names instances connect to that the
    module never declares -- Verilog's implicit nets. iVerilog creates them
    itself; Swift looks every connected name up and crashed on a missing one
    (CLA18's X1 on xschem's `net3_1, net3_0` of bus net3; TST_ACCUM3,
    2026-10-28)."""
    decls = data.get('decls')
    if not isinstance(decls, list):
        return
    known = {p.get('name') for p in (data.get('io_ports') or []) if isinstance(p, dict)}
    for grp in decls:
        for d in (grp if isinstance(grp, list) else [grp]):
            if isinstance(d, dict):
                known.add(d.get('name'))
    missing = []
    for blk in (data.get('behav_blcks') or data.get('components') or []):
        if not (isinstance(blk, dict) and blk.get('kind') == 'instance'):
            continue
        for prt in blk.get('ports') or []:
            if not isinstance(prt, dict):
                continue
            for seg in _node_segments(prt.get('node')):
                nm = seg.get('name') if isinstance(seg, dict) and seg.get('kind') == 'ident' else None
                if nm and nm not in known and nm not in missing:
                    missing.append(nm)
    for nm in missing:
        decls.append([{'kind': 'Wire', 'name': nm, 'signed': 'False',
                       'width': [0, 0], 'length': []}])
        print(f'[copy_mod] {data.get("module")}: implicit net {nm} declared as a 1-bit wire')


def _split_positional_pin_groups(blk):
    """Split each unnamed concat of plain signal names (xschem's combined pin,
    `DP, DN`) into one unnamed connection per name, as iVerilog reads the
    positional list; Swift then matches each to the next io_port. Swift takes
    an unnamed concat only for supplies, so ENBL_BFRC in TST_KM_ENBL_BFR2A
    (pins DP,DN ENP,ENN QP,QN VDD,VSS) had DP..QN unconnected (2026-10-28).
    Supply concats ({VDD,VSS}) are left whole: Swift spreads those itself."""
    ports = blk.get('ports')
    if not isinstance(ports, list):
        return
    out = []
    for prt in ports:
        if not isinstance(prt, dict) or prt.get('port') not in (None, 'None'):
            out.append(prt)
            continue
        node = prt.get('node')
        sgmnts = node.get('sgmnts', []) if isinstance(node, dict) and node.get('kind') == 'concat' else []
        names = [sg.get('name', '') for sg in sgmnts if isinstance(sg, dict) and sg.get('kind') == 'ident']
        if (len(sgmnts) > 1 and len(names) == len(sgmnts)
                and not all(nm.lower().startswith(('vd', 'vs')) for nm in names)):
            out.extend({'port': prt.get('port'), 'node': sg} for sg in sgmnts)
        else:
            out.append(prt)
    ports[:] = out


def _resolve_instance_port_names(instance_dict, pinOrdrDct):
    """Replace port: None entries with named ports using xschem sym pin order.

    pyverilog emits positional port lists in xschem symbol order.  Swift's
    positional port matcher uses io_ports declaration order, which may differ.
    Naming the ports explicitly lets Swift use name-based matching instead,
    making the list order irrelevant.

    Compound symbol pin groups (e.g. "IP,IN" or "CP,CN") are expanded into
    individual ports named from the child module's io_ports, because the
    symbol labels (IP, IN) may differ from the Verilog module port names
    (INIT, INITN).
    """
    ports = instance_dict.get('ports')
    if not isinstance(ports, list) or not ports:
        return
    child_module = instance_dict.get('module')
    if not child_module:
        return
    if not any(isinstance(p, dict) and p.get('port') in (None, 'None')
               for p in ports):
        return  # all ports already named

    pin_names = _pin_names_by_position(child_module, len(ports), pinOrdrDct)
    if pin_names is None:
        return

    # Load child module io_ports so compound symbol groups can be named correctly.
    io_ports = _load_child_io_ports(child_module)

    # The netlist may list a compound symbol group's members as separate
    # entries (CNTRM8: `KM_CNTR4E CNTR0 ( VDD, COUT0, CP, CN, ... )`) rather
    # than one concat. Then there are more entries than symbol pin groups, and
    # naming entry i after group i shifts every name after the group by one
    # (CN got D, LD got QN). Expand the groups so there is one name per entry
    # -- only when that is exactly what makes the counts agree; any other
    # mismatch (e.g. a `{VDD,VSS}` concat entry) keeps the naming below.
    if len(ports) != len(pin_names):
        # Join CP,CN / VDD,VSS only where the netlist bundles that pair: each
        # group must land on a concat of as many names, each single pin on a
        # single connection (DLUSR_7X2's latches pass CP, CN separately but
        # {VDD,VSS} bundled).
        clock = _join_pin_pair(pin_names, 'CP', 'CN')
        joined = [c for c in (clock, _join_pin_pair(pin_names, 'VDD', 'VSS'),
                              _join_pin_pair(clock, 'VDD', 'VSS'))
                  if _pins_fit_entries(c, ports)]
        flat = _expand_pin_groups(pin_names, io_ports)
        if joined:
            pin_names = joined[0]
        elif len(flat) == len(ports):
            pin_names = flat
        else:
            pin_names = _pin_names_by_entry(pin_names, io_ports, ports) or pin_names

    new_ports = []
    io_idx = 0
    for idx, port_entry in enumerate(ports):
        if not isinstance(port_entry, dict):
            new_ports.append(port_entry)
            if io_ports and io_idx < len(io_ports):
                io_idx += 1
            continue
        if port_entry.get('port') not in (None, 'None'):
            new_ports.append(port_entry)
            if io_ports and io_idx < len(io_ports):
                io_idx += 1
            continue

        # Power bundle ({VDD,VSS}: xschem writes a combined 'VDD,VSS' pin as
        # `VDD, VSS`, which iVerilog reads as two positional ports): one named
        # port per supply, the next io_ports in order. Naming it after pin idx
        # instead gave one port, VDD connected to {VDD,VSS}, with VSS unconnected,
        # whenever the child's pinOrder lists VDD and VSS as separate pins
        # (DG_NOR1_4X1); Swift then drove that VDD from VSS (2026-10-27).
        node = port_entry.get('node')
        if isinstance(node, dict) and node.get('kind') == 'concat':
            supplies = [sg.get('name') for sg in node.get('sgmnts', [])
                        if isinstance(sg, dict) and sg.get('kind') == 'ident']
            if len(supplies) > 1 and len(supplies) == len(node.get('sgmnts', [])) and all(
                    nm.lower().startswith(('vd', 'vs')) for nm in supplies):
                for k, nm in enumerate(supplies):
                    io_name = (io_ports[io_idx + k].get('name')
                               if io_ports and io_idx + k < len(io_ports) else nm)
                    new_ports.append({'port': io_name, 'node': {'kind': 'ident', 'name': nm}})
                io_idx += len(supplies)
                continue

        port_name = pin_names[idx] if idx < len(pin_names) else None
        if port_name is None:
            new_ports.append(port_entry)
            if io_ports and io_idx < len(io_ports):
                io_idx += 1
            continue

        segments = _node_segments(port_entry.get('node'))
        group_names = str(port_name).split(',')
        group_size = len(group_names)

        if group_size > 1 and len(segments) == group_size:
            # Compound symbol pin group: name from child io_ports, not symbol
            # labels -- unless the child has every label as a port (CP,CN).
            child_names = [p.get('name') for p in (io_ports or [])]
            labels = [g.strip() for g in group_names]
            for seg_idx in range(group_size):
                if all(lb in child_names for lb in labels):
                    io_name = labels[seg_idx]
                elif io_ports and io_idx + seg_idx < len(io_ports):
                    io_name = io_ports[io_idx + seg_idx].get('name')
                else:
                    io_name = group_names[seg_idx]
                seg = segments[seg_idx]
                if isinstance(seg, dict) and seg.get('kind') == 'ident':
                    new_ports.append({'port': io_name,
                                      'node': {'kind': 'ident', 'name': seg['name']}})
                elif isinstance(seg, str):
                    new_ports.append({'port': io_name,
                                      'node': {'kind': 'ident', 'name': seg}})
                else:
                    new_ports.append({'port': io_name, 'node': seg})
            if io_ports:
                io_idx += group_size
        elif group_size == 1:
            # A symbol label the child doesn't have as a port is named after
            # the child port at the same position, as iVerilog connects it:
            # JKER_4X2.sym's pin 4 is CLK, DG_JKER_4X2's port is CP, and Swift
            # left CP unconnected (TST_JKER_4X2, 2026-10-28).
            names = [p.get('name') for p in (io_ports or [])]
            alias = [a for a in _CLOCK_ALIASES if a in names] if port_name in _CLOCK_ALIASES else []
            if names and port_name not in names and alias:
                port_name = alias[0]
            elif names and port_name not in names and io_idx < len(names) and names[io_idx]:
                port_name = names[io_idx]
            new_ports.append(dict(port_entry, port=port_name))
            if io_ports and io_idx < len(io_ports):
                io_idx += 1
        else:
            # Mismatch: leave the entry alone and hope for the best.
            new_ports.append(port_entry)
            if io_ports and io_idx < len(io_ports):
                io_idx += 1

    ports[:] = new_ports


def copy_mod_to_circlib(mod_file, module_name):
    """Apply operator-name substitutions and write CircuitLib/<module>.yml.

    Runs the same transforms as prepare_yml.py:
      - renames AST operator tokens via glbls.opr_map (e.g. Power: → BPower:)
      - maps 'value: subcirc' → 'value: sync'  (Swift CircDef compatibility)
    Also fixes power-supply concat positions so Swift's positional port matcher
    finds VDD/VSS at the correct index.
    Called before the .unl write so CircuitLib mtime < unl mtime.
    """
    text = rd_file(mod_file)
    if glbls.opr_map:
        pattern = re.compile(r'\b(?:' + '|'.join(map(re.escape, glbls.opr_map.keys())) + r')')
        text = pattern.sub(lambda m: glbls.opr_map[m.group(0)], text)
    text = text.replace('value: subcirc', 'value: sync')

    # Resolve positional (port: None) entries to named ports using sym pin order
    try:
        import yaml as _yaml
        data = _yaml.safe_load(text)
        pin_dct = getattr(glbls, 'pinOrdrDct', {}) or {}
        if isinstance(data, dict) and pin_dct:
            for blk in (data.get('behav_blcks') or data.get('components') or []):
                if isinstance(blk, dict) and blk.get('kind') == 'instance':
                    _resolve_instance_port_names(blk, pin_dct)
                elif isinstance(blk, dict) and blk.get('module'):
                    _split_positional_pin_groups(blk)
            _declare_implicit_nets(data)
        text = _yaml.dump(data, default_flow_style=False, allow_unicode=True,
                          sort_keys=False, indent=4)
    except Exception:
        pass  # Fall back to unmodified text on any error

    dest = glbls.twos_cmplt_dir + module_name + '.yml'
    wrt_file(dest, text + '\n')
    print(f'[copy_mod] {module_name}.mod → CircuitLib/{module_name}.yml')
    return dest


__all__ = ['get_bs', 'get_kys', 're_ld', 'find_file', 'find_files', 'eval_expr',
           'add_tech_inc', 'sync_all_specs', 'copy_mod_to_circlib']
