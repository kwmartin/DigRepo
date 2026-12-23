'''
parse_unl.py: Convert .unl unified netlist YAML back to .mod architecture YAML.

Input:  ~/.xschem/unl_modules/<base>.unl  (top-level module)
Output: ~/.xschem/mod_modules/<base>.mod   (written bottom-up for the whole hierarchy)

Usage:
  vy parse_unl.py <module>.unl [--types overrides.yml] [--force]

--types  YAML file of the form {module: {node: Wire|Reg}} — overrides inference.
--force  Skip overwrite prompts; silently overwrite existing .mod files.

Wire/Reg inference for behavioral module internal variables:
  assigned in always/initial  →  Reg
  assigned in assign statement →  Wire
  cannot be determined        →  Reg  (conservative; emits warning)

Structural modules (those with aCircs/sCircs/cCircs):
  all internal decls are Wire regardless of driver type, matching Verilog
  structural netlist conventions where signals are always declared as wire.
'''

import sys
import os
import argparse
from pathlib import Path

import lib.glbls as glbls
from lib.glbls import rd_yml, wrtyml


# ── Module-type helpers ────────────────────────────────────────────────────

def _is_structural(unl_mod):
    return bool(unl_mod.get('aCircs') or unl_mod.get('sCircs') or unl_mod.get('cCircs'))


def _has_wide_ports(unl_mod):
    for lst_key in ('inPrts', 'outPrts', 'ioPrts'):
        for p in (unl_mod.get(lst_key) or []):
            if p.get('nbits', 1) > 1:
                return True
    return False


def _use_full_format(unl_mod):
    """Return True if io_ports should use full Wire/direction/width format."""
    return _is_structural(unl_mod) or _has_wide_ports(unl_mod)


def _port_names(unl_mod):
    names = set()
    for lst_key in ('inPrts', 'outPrts', 'ioPrts'):
        for p in (unl_mod.get(lst_key) or []):
            names.add(p.get('port') or p.get('name', ''))
    names.discard('')
    return names


# ── Dependency graph / topological sort ───────────────────────────────────

def _load_unl(module_name, unl_cache):
    if module_name in unl_cache:
        return unl_cache[module_name]
    unl_path = glbls.libDrctry + module_name + '.unl'
    try:
        data = rd_yml(unl_path)
        unl_cache[module_name] = data
        return data
    except Exception:
        print(f'WARNING: cannot load {unl_path} — sub-module skipped')
        unl_cache[module_name] = None
        return None


def _collect_deps(module_name, unl_cache, visited, topo):
    if module_name in visited:
        return
    visited.add(module_name)

    data = _load_unl(module_name, unl_cache)
    if data is None:
        return

    unl_mod = data.get(module_name, {})
    for key in ('aCircs', 'sCircs', 'cCircs'):
        for circ in (unl_mod.get(key) or []):
            sub = circ.get('module')
            if sub:
                _collect_deps(sub, unl_cache, visited, topo)

    topo.append(module_name)


# ── Node descriptor reconstruction ────────────────────────────────────────

def _reconstruct_node(node):
    """Convert .unl node descriptor (list or str) to .mod node dict."""
    if node is None:
        return None
    if isinstance(node, str):
        return {'kind': 'ident', 'name': node}
    if isinstance(node, list):
        if not node:
            return None
        tag = node[0]
        if tag == 'slice' and len(node) >= 4:
            return {'kind': 'slice', 'name': node[1], 'sgmnts': [node[2], node[3]]}
        if tag == 'bit' and len(node) >= 3:
            return {'kind': 'bit', 'name': node[1], 'index': node[2]}
        if tag == 'concat' and len(node) >= 2:
            return {'kind': 'concat', 'sgmnts': [_reconstruct_node(n) for n in node[1]]}
    if isinstance(node, dict):
        return node  # already in .mod node-dict form
    return node


# ── Behavioural variable extraction ──────────────────────────────────────

def _lvalue_name(lvalue):
    if isinstance(lvalue, dict):
        k = lvalue.get('kind')
        if k in ('ident', 'slice', 'bit'):
            return lvalue.get('name')
    return None


def _collect_always_lvalues(stmnts, out):
    if isinstance(stmnts, dict):
        stmnts = [stmnts]  # single statement stored as dict rather than list
    for stmt in (stmnts or []):
        if not isinstance(stmt, dict):  # skip AST marker strings like 'SingleStatement:'
            continue
        k = stmt.get('kind', '')
        if k in ('blckst', 'noblckst'):
            n = _lvalue_name(stmt.get('lvalue'))
            if n:
                out.add(n)
        elif k == 'ifst':
            _collect_always_lvalues(stmt.get('iftrue'), out)
            _collect_always_lvalues(stmt.get('ifelse'), out)
        elif k in ('block', 'forst', 'whilest', 'casest', 'casexst', 'casezst'):
            _collect_always_lvalues(stmt.get('stmnts'), out)


def _internal_vars_from_behav(unl_mod, port_names):
    """
    Return {name: kind} for internal variables found in behav_blcks.
    Variables assigned in always/initial → Reg.
    Variables assigned by assign → Wire.
    """
    assign_targets = set()
    always_targets = set()

    for blk in (unl_mod.get('behav_blcks') or []):
        k = blk.get('kind', '')
        if k == 'assign':
            n = _lvalue_name(blk.get('lvalue'))
            if n:
                assign_targets.add(n)
        elif k in ('always', 'initial'):
            _collect_always_lvalues(blk.get('stmnts'), always_targets)

    result = {}
    for n in always_targets:
        if n not in port_names:
            result[n] = 'Reg'
    for n in assign_targets:
        if n not in port_names and n not in result:
            result[n] = 'Wire'
    return result


# ── Wire/Reg inference for structural modules (future / --types use) ──────

def _build_driver_map(unl_mod):
    """Map node_name → ('aCirc'|'sCirc'|'cCirc'|'assign', module_name)."""
    dm = {}

    def _record(outPrts, circ_type, circ_module):
        for prt in (outPrts or []):
            node = prt.get('node')
            if isinstance(node, str):
                dm[node] = (circ_type, circ_module)
            elif isinstance(node, list) and node and node[0] == 'slice' and len(node) >= 2:
                dm[node[1]] = (circ_type, circ_module)

    for circ in (unl_mod.get('aCircs') or []):
        _record(circ.get('outPrts'), 'aCirc', circ.get('module'))
    for circ in (unl_mod.get('sCircs') or []):
        _record(circ.get('outPrts'), 'sCirc', circ.get('module'))
    for circ in (unl_mod.get('cCircs') or []):
        _record(circ.get('outPrts'), 'cCirc', circ.get('module'))

    for blk in (unl_mod.get('behav_blcks') or []):
        if blk.get('kind') == 'assign':
            lv = blk.get('lvalue')
            name = None
            if isinstance(lv, dict):
                name = _lvalue_name(lv)
            elif isinstance(lv, list):
                for item in lv:
                    if isinstance(item, dict):
                        name = _lvalue_name(item)
                        if name:
                            break
            if name:
                dm[name] = ('assign', None)

    return dm


def infer_kind(node_name, unl_mod, module_name, unl_cache,
               type_overrides, unresolved, seen=None):
    """
    Infer Wire/Reg for node_name using the 5-rule driver-tracing algorithm.
    Exposed as a public function for external use and testing.
    """
    if type_overrides:
        override = (type_overrides.get(module_name) or {}).get(node_name)
        if override:
            return override

    if seen is None:
        seen = frozenset()

    dm = _build_driver_map(unl_mod)
    driver = dm.get(node_name)

    if driver is None:
        unresolved.append((module_name, node_name))
        return 'Reg'

    circ_type, circ_module = driver

    if circ_type in ('aCirc', 'assign'):   # Rule 1
        return 'Wire'
    if circ_type == 'sCirc':               # Rule 2
        return 'Reg'

    if circ_type == 'cCirc':
        key = (module_name, circ_module, node_name)
        if key in seen:
            unresolved.append((module_name, node_name))
            return 'Reg'
        seen = seen | {key}

        sub_data = unl_cache.get(circ_module)
        if not sub_data:
            unresolved.append((module_name, node_name))
            return 'Reg'

        sub_mod = sub_data.get(circ_module, {})

        # Rule 3: check for any always block inside the cCirc
        for blk in (sub_mod.get('behav_blcks') or []):
            if blk.get('kind') == 'always':
                return 'Reg'

        # Rule 4: trace the specific output port that drives node_name
        for ccirc in (unl_mod.get('cCircs') or []):
            if ccirc.get('module') != circ_module:
                continue
            for prt in (ccirc.get('outPrts') or []):
                n = prt.get('node')
                hit = (isinstance(n, str) and n == node_name) or \
                      (isinstance(n, list) and n and n[0] == 'slice' and
                       len(n) >= 2 and n[1] == node_name)
                if hit:
                    return infer_kind(prt['port'], sub_mod, circ_module,
                                      unl_cache, type_overrides, unresolved, seen)

    # Rule 5: fallback
    unresolved.append((module_name, node_name))
    return 'Reg'


# ── Width helpers ──────────────────────────────────────────────────────────

def _width_dicts(nbits):
    """io_ports width: [{kind:int,value:msb},{kind:int,value:0}]"""
    return [{'kind': 'int', 'value': nbits - 1}, {'kind': 'int', 'value': 0}]


def _width_plain(nbits):
    """decls width: [msb, 0] plain integers"""
    return [nbits - 1, 0]


def _decl_item(kind, name, nbits=1, signed='False'):
    w = _width_plain(nbits) if nbits > 1 else [0, 0]
    return {'kind': kind, 'name': name, 'signed': signed, 'width': w, 'length': []}


# ── I/O port reconstruction ────────────────────────────────────────────────

def _reconstruct_io_ports(unl_mod, full_format, module_name=None, pin_order_dct=None):
    """
    Reconstruct io_ports list.
    If module_name is found in pin_order_dct, emit ports in that pin order.
    Ports not listed in pin_order_dct are appended at the end in default order.
    Falls back to inputs → outputs → inouts when no pin order is available.
    Module name is tried as-is first, then uppercased, to handle mixed-case names.
    """
    # Build a lookup of all port entries by name, preserving default order
    all_ports_ordered = []   # (name, entry) in default order
    all_ports_by_name = {}   # name → entry (last wins for duplicates)

    for lst_key, default_direct in (
        ('inPrts', 'Input:'),
        ('outPrts', 'Output:'),
        ('ioPrts', 'InOut:'),
    ):
        for prt in (unl_mod.get(lst_key) or []):
            name = prt.get('port') or prt.get('name', '')
            nbits = prt.get('nbits', 1)
            if full_format:
                entry = {
                    'kind': 'Wire',
                    'name': name,
                    'direct': prt.get('direct', default_direct),
                    'signed': prt.get('signed', 'False'),
                }
                if nbits > 1:
                    entry['width'] = _width_dicts(nbits)
            else:
                entry = {'name': name}
            all_ports_ordered.append((name, entry))
            all_ports_by_name[name] = entry

    # Resolve pin order entry (try exact name, then uppercase)
    pin_order = None
    if pin_order_dct and module_name:
        pin_order = (pin_order_dct.get(module_name) or
                     pin_order_dct.get(module_name.upper()))

    if pin_order:
        io_ports = []
        emitted = set()
        for pin_entry in pin_order:
            pin_name = pin_entry[0]
            if pin_name in all_ports_by_name and pin_name not in emitted:
                io_ports.append(all_ports_by_name[pin_name])
                emitted.add(pin_name)
        # Append any ports not covered by pin_order_dct
        for name, entry in all_ports_ordered:
            if name not in emitted:
                io_ports.append(entry)
                emitted.add(name)
        return io_ports

    # Default: inPrts → outPrts → ioPrts order
    return [entry for _, entry in all_ports_ordered]


# ── Decls reconstruction ───────────────────────────────────────────────────

def _decls_structural(unl_mod):
    """
    All internal nodes → Wire declarations, each in its own single-item inner list.
    Matches structural .mod convention where connection signals are always wire.
    """
    port_names_set = _port_names(unl_mod)
    decls = []
    seen = set()
    for node_entry in (unl_mod.get('nodes') or []):
        if isinstance(node_entry, str):
            name, nbits = node_entry, 1
        elif isinstance(node_entry, dict):
            name = node_entry.get('node') or node_entry.get('name', '')
            nbits = node_entry.get('nbits', 1)
        else:
            continue
        if not name or name in port_names_set or name in seen:
            continue
        seen.add(name)
        decls.append([_decl_item('Wire', name, nbits)])
    return decls


def _decls_behavioral(unl_mod, port_names_set):
    """
    Behavioral module decls: [[Input ports...], [Output ports...]] + internal vars.
    Input ports are grouped into one inner list; outputs into another.
    Internal variables inferred from behav_blcks lvalue analysis.
    """
    inputs = [
        _decl_item('Input', p.get('port') or p.get('name', ''), p.get('nbits', 1))
        for p in (unl_mod.get('inPrts') or [])
    ]
    outputs = [
        _decl_item('Output', p.get('port') or p.get('name', ''), p.get('nbits', 1))
        for p in (unl_mod.get('outPrts') or [])
    ]

    internal = _internal_vars_from_behav(unl_mod, port_names_set)

    decls = []
    if inputs:
        decls.append(inputs)
    if outputs:
        decls.append(outputs)
    for name in sorted(internal):
        decls.append([_decl_item(internal[name], name)])
    return decls


# ── Component reconstruction ───────────────────────────────────────────────

def _reconstruct_component(circ, circuit_type):
    params = list(circ.get('params') or [])
    if not any(p.get('name') == 'circuit' for p in params):
        params = [{'kind': 'str', 'name': 'circuit', 'value': circuit_type}] + params

    ports = []
    for lst_key in ('inPrts', 'outPrts', 'ioPrts'):
        for prt in (circ.get(lst_key) or []):
            ports.append({
                'port': prt.get('port'),
                'node': _reconstruct_node(prt.get('node')),
            })

    return {
        'kind': 'instance',
        'name': circ.get('name', ''),
        'module': circ.get('module', ''),
        'params': params,
        'ports': ports,
        'delay': None,
    }


# ── Main conversion ────────────────────────────────────────────────────────

def unl_to_mod(unl_mod, module_name, unl_cache, type_overrides, unresolved,
               pin_order_dct=None):
    full_fmt = _use_full_format(unl_mod)
    structural = _is_structural(unl_mod)
    port_names_set = _port_names(unl_mod)

    mod = {
        'kind':     unl_mod.get('kind', 'verilog'),
        'module':   unl_mod.get('module', module_name),
        'params':   list(unl_mod.get('params') or []),
        'io_ports': _reconstruct_io_ports(unl_mod, full_fmt, module_name, pin_order_dct),
        'decls':    (_decls_structural(unl_mod) if structural
                     else _decls_behavioral(unl_mod, port_names_set)),
    }

    components = []
    for circ in (unl_mod.get('aCircs') or []):
        components.append(_reconstruct_component(circ, 'async'))
    for circ in (unl_mod.get('sCircs') or []):
        components.append(_reconstruct_component(circ, 'sync'))
    for circ in (unl_mod.get('cCircs') or []):
        components.append(_reconstruct_component(circ, 'subcirc'))
    if components:
        mod['components'] = components

    mod['behav_blcks'] = unl_mod.get('behav_blcks')

    return mod


# ── Entry point ────────────────────────────────────────────────────────────

def main():
    if not __name__ == '__main__':
        sys.argv = [os.path.basename(__file__)]

    parser = argparse.ArgumentParser(
        description='Convert .unl unified netlist back to .mod architecture YAML')
    parser.add_argument('infile',
                        help='Input .unl file (top-level module; path or bare name)')
    parser.add_argument('--types', default=None, metavar='FILE',
                        help='YAML override: {module: {node: Wire|Reg}}')
    parser.add_argument('--outdir', default=None, metavar='DIR',
                        help='Write .mod files here instead of glbls.mod_modules')
    parser.add_argument('--force', action='store_true',
                        help='Overwrite existing .mod files without prompting')
    args = parser.parse_args()

    type_overrides = {}
    if args.types:
        type_overrides = rd_yml(args.types) or {}

    # Load pin order dictionary for io_ports ordering
    pin_order_dct = {}
    try:
        pin_order_dct = rd_yml(glbls.pinFile) or {}
    except Exception:
        print(f'NOTE: {glbls.pinFile} not found — using default port order (inputs then outputs)')

    # Resolve input path — allow bare name or full path
    unl_path = Path(args.infile)
    if not unl_path.exists():
        unl_path = Path(glbls.libDrctry) / (unl_path.stem + '.unl')

    top_data = rd_yml(str(unl_path))
    top_module = list(top_data.keys())[0]

    unl_cache = {top_module: top_data}
    topo = []
    _collect_deps(top_module, unl_cache, set(), topo)

    out_dir = Path(args.outdir) if args.outdir else Path(glbls.mod_modules)
    out_dir.mkdir(parents=True, exist_ok=True)

    unresolved = []

    for module_name in topo:
        data = unl_cache.get(module_name)
        if data is None:
            continue
        unl_mod = data.get(module_name, {})
        mod = unl_to_mod(unl_mod, module_name, unl_cache, type_overrides, unresolved,
                         pin_order_dct)

        out_path = out_dir / (module_name + '.mod')
        if out_path.exists() and not args.force:
            ans = input(f'Overwrite {out_path}? [y/N] ').strip().lower()
            if ans != 'y':
                print(f'  Skipped  {out_path}')
                continue

        wrtyml(str(out_path), mod)
        print(f'  Written  {out_path}')

    if unresolved:
        print()
        for module, node in unresolved:
            print(f'WARNING: could not infer kind for {module}.{node} — defaulting to Reg')
        warnings_data = {}
        for module, node in unresolved:
            warnings_data.setdefault(module, {})[node] = '?'
        warnings_path = str(Path(args.infile).parent / 'parse_unl_warnings.yml')
        wrtyml(warnings_path, warnings_data)
        print(f'Unresolved types written to: {warnings_path}')


if __name__ == '__main__':
    main()
