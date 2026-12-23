# cnvrt2Jsim.py: read unified netlist file and convert for simulation using Julia

'''
Read circMods.yml (currently stored in .xschem/ast_modules) and convert to  CircType.yml files, one
per module. Currently stored in /home/Dropbox/programming/julia/JuliaFiles/lib/modules/).
Temporarily stored in .xschem/unl_modules
This transforms to a yaml representation that is more suitable to be simulated using Julia (or some other simulator). Some parameters are parsed to values (i.e. bus size parameters), components are divided into cCrcs, sCcrcs, and aCrcs (depending on circuit a parameter),
and buses are separated into inPrts, outPrts, and ioPrts)
'''

import sys
import os
import argparse
import yaml
import json
import re
from os import listdir
from os.path import isfile, basename, join
from pathlib import Path
import pprint
ppx = pprint.PrettyPrinter(indent=2).pprint
from debug_helpers import pp
from my_pdb import set_trace

import lib.glbls as glbls
from lib.glbls import rd_file, wrt_file, rd_yml, wrt_yml
from lib.IOyaml import read_pin_order

from lib.utils import *

from parse_verilog import parse_vlg
from parse_ast import parse_ast
from parse_ast import get_direct

def pr(obj):
    pprint.PrettyPrinter(indent=2).pprint(obj)

class PrettySafeLoader(getattr(yaml, 'CSafeLoader', yaml.SafeLoader)):   # C reader (libyaml), 2026-11-19
    def construct_python_tuple(self, node):
        return tuple(self.construct_sequence(node))

PrettySafeLoader.add_constructor(
    u'tag:yaml.org,2002:python/tuple',
    PrettySafeLoader.construct_python_tuple)

class NoAliasDumper(getattr(yaml, 'CSafeDumper', yaml.SafeDumper)):   # C writer, same output, 2026-11-19
    def ignore_aliases(self, data):
        return True

#libDrctry = '/home/Dropbox/programming/julia/JuliaFiles/lib/modules/'
libDrctry = glbls.libDrctry
pinOrdrFl = glbls.pinFile
ast_modules = glbls.ast_modules

getCmp = lambda cmpNm, mod: [cmp for cmp in mod['components'] if cmp['name'] == cmpNm]
getMd = lambda mod, mods: mdls[0] if not (mdls:=[md for md in mods if md['module'] == mod])==[] else None
chkVal = lambda cmp, val: (prm[0]==val) if not (prm:=[param['value'] for param in cmp['params'] \
    if param['name'] == 'circuit']) == [] else False
has_val = lambda val, lst: any(val in dict.values() for dict in lst)
gt_dct = lambda typ, lst: lst2[0] if (lst2 := [dct for dct in lst if dct['type'] == typ]) != [] else None

def getPrts(name, prts):
    if not prts:
        return []
    if prts[0].get('name') is not None:
        return [p for p in prts if name == p['name']]
    elif prts[0].get('port'):
        return [p for p in prts if name == p['port']]
    else:
        return []

re1 = re.compile(r'(\w+)-1')
math_expr1 = re.compile(
    r'^[ \t]*[+-]?(?:[A-Za-z_][A-Za-z0-9_]*|\d+)'
    r'(?:[ \t]*[+\-*/][ \t]*[+-]?(?:[A-Za-z_][A-Za-z0-9_]*|\d+))?'
    r'[ \t]*$'
)

math_expr2 = re.compile(
    r'''^[ \t]*
        (?P<sign1>[+-])?
        (?P<arg1>[A-Za-z_][A-Za-z0-9_]*|\d+)
        (?:
            [ \t]*
            (?P<op>[+\-*/])
            [ \t]*
            (?P<sign2>[+-])?
            (?P<arg2>[A-Za-z_][A-Za-z0-9_]*|\d+)
        )?
        [ \t]*$
    ''',
    re.VERBOSE,
)

def getPinWdth(cmp, prt, pinDct):
    module = cmp['module']
    nm = prt['name']
    pins = pinDct[module]
    pinLst = [pn for pn in pins if pn[0] == nm]
    if not(pinLst == []):
        pin = pinLst[0]
        if isinstance(pin[3], list) and pin[3] == []:
            width = 1
        elif isinstance(pin[3], list) and isinstance(pin[3][0], int):
            if len(pin[3]) == 1:
                width = pin[3][0]
            elif len(pin[3]) == 2:
                width = pin[3][0] - pin[3][1] + 1
                width = -width if width < 0 else width
        elif isinstance(pin[3], list) and isinstance(pin[3][0], str):
            mtch = re1.match(pin[3][0])
            try:
                nm = mtch.group(1)
                val = [prm['value'] for prm in cmp['params'] if prm['name'] == nm][0]
                width = val
            except:
                width = pin[3]
        else:
            width = pin[3]
    elif nm in ['VDD', 'VDDA', 'VSS', 'VSSA']:
        width = 1
    else:
        width = 0
    return width

def get_pin_direct(pin_nm, mdl_nm):
    pins = glbls.pinOrdrDct.get(mdl_nm)
    assert not pins == None, f"Module {mdl_nm} not in glbls.pinOrdrDct"
    direct = None
    for pin in pins:
        if pin[0] == pin_nm:
            direct = pin[1]
            break
    assert not direct == None, f"Direction of pin {pin_nm} for module {mdl_nm} not found"
    return direct

def resolve_width(w, params):
    """Return w as an int, evaluating it as an expression if it is a dict."""
    if isinstance(w, (int, float)):
        return int(w)
    return int(eval_expr(w, params))

def _resolve_params(instance_params, decl_params):
    """Return a {name: value} list with positional overrides resolved to names.

    Params with name=None/'None' are positional — map them in order to the
    declared parameters of the referenced module.  Named overrides are kept
    as-is.  Params with no 'value' key (ident-type power-pin params) are
    dropped since they carry no numeric information needed for width calcs.
    """
    result = []
    pos = 0
    decl = [p for p in (decl_params or []) if p.get('name') not in (None, 'None')]
    for pr in (instance_params or []):
        if 'value' not in pr:
            continue
        name = pr.get('name')
        if name in (None, 'None'):
            if pos < len(decl):
                result.append({'name': decl[pos]['name'], 'value': pr['value']})
            pos += 1
        else:
            result.append({'name': name, 'value': pr['value']})
    return result

def mtch_nd(sg):
    """Parse one segment of a concat into a canonical node descriptor."""
    match sg['kind']:
        case 'ident':
            return sg['name']
        case 'bit':
            return ['bit', sg['name'], sg['sgmnts'][0]]
        case 'slice':
            return ['slice', sg['name'], sg['sgmnts'][0], sg['sgmnts'][1]]
        case 'concat':
            return [mtch_nd(s) for s in sg['sgmnts']]
        case _:
            return None


def mtch_port(prt):
    """Normalize a raw port connection into {'port': name, 'node': canonical_node}.

    canonical_node forms:
      str                          — wire name (ident)
      ['bit',   name, bit_pos]     — single-bit select, e.g. Q[3]
      ['slice', name, msb, lsb]   — bit-range,          e.g. Q[7:0]
      ['concat', [node, ...]]     — concatenation of any of the above
    """
    node = prt['node']
    port = prt['port']
    match node['kind']:
        case 'ident':
            return {'port': port, 'node': node['name']}
        case 'bit':
            return {'port': port, 'node': ['bit', node['name'], node['sgmnts'][0]]}
        case 'slice':
            return {'port': port, 'node': ['slice', node['name'], node['sgmnts'][0], node['sgmnts'][1]]}
        case 'concat':
            return {'port': port, 'node': ['concat', [mtch_nd(sg) for sg in node['sgmnts']]]}
        case _:
            return None


def _node_wire_name(nd):
    """Return the wire name from any canonical node form (for power-net detection)."""
    return nd if isinstance(nd, str) else nd[1]


def _pin_names_by_position(mdl_nm, num_prts, pinOrdrDct):
    """Return [port_name, ...] in xschem symbol pin order for mdl_nm.

    xschem netlists use the symbol (.sym) pin order, which may differ from the
    Verilog module declaration order. pinOrdrDct is keyed by sym name, which can
    differ from the module name (e.g. sym 'DLUSR_7X2' → module 'DG_DLUSR_7X2').

    Strategy: exact key first; if the entry count doesn't match num_prts, retry
    after stripping a 'DG_' / 'DIG_' prefix. Falls back to exact key regardless
    of count if nothing else matches.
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


def _segments_from_node(node):
    """Return concat segments from either canonical list form or raw dict form."""
    if isinstance(node, list) and node and node[0] == 'concat':
        return node[1]
    if isinstance(node, dict) and node.get('kind') == 'concat':
        return node.get('sgmnts', [])
    if isinstance(node, dict) and node.get('kind') == 'ident':
        return [node]
    if isinstance(node, str):
        return [{'kind': 'ident', 'name': node}]
    return []


def _expand_compound_positional_ports(prts, ioPrts, pinOrdrDct, child_module):
    """Expand positional port entries that correspond to compound symbol pin groups.

    xschem symbols sometimes group several physical pins under one label, e.g.
    "IP,IN" or "CP,CN".  The Verilog netlist connects them with a concat like
    `{IP,IN}`, which parse_ast.py now preserves.  This function walks the
    connection list and the child module's io_ports together and returns a flat
    list where each entry maps to exactly one child module port.  The returned
    port entries are named from the child io_ports (not the symbol labels), so
    `IP,IN` maps to `INIT`/`INITN` when the module declares those ports.

    Power bundles ({VDD,VSS}) are also expanded here.
    """
    positional_pin_names = _pin_names_by_position(
        child_module, len(prts), pinOrdrDct)

    expanded = []
    io_idx = 0
    for idx, prt in enumerate(prts):
        prt = mtch_port(prt)
        if prt is None:
            continue

        # Named connections: pass through and advance the io cursor by one.
        if prt['port'] not in (None, 'None'):
            expanded.append(prt)
            io_idx += 1
            continue

        pin_name = (positional_pin_names[idx]
                    if positional_pin_names and idx < len(positional_pin_names)
                    else None)
        if pin_name is None:
            if io_idx < len(ioPrts):
                expanded.append({'port': ioPrts[io_idx]['name'], 'node': prt['node']})
                io_idx += 1
            else:
                expanded.append(prt)
            continue

        group_names = str(pin_name).split(',')
        group_size = len(group_names)
        node = prt['node']

        # Power bundle: legacy path, keep using the segment names directly.
        if (isinstance(node, list) and node[0] == 'concat' and
                _node_wire_name(node[1][0]).lower().startswith(('vd', 'vs'))):
            for nd in node[1]:
                nm = _node_wire_name(nd)
                expanded.append({'port': nm, 'node': nm})
            io_idx += group_size
            continue

        segments = _segments_from_node(node)
        if group_size > 1 and len(segments) == group_size:
            for seg_idx in range(group_size):
                io_name = (ioPrts[io_idx + seg_idx]['name']
                           if io_idx + seg_idx < len(ioPrts)
                           else group_names[seg_idx])
                seg = segments[seg_idx]
                if isinstance(seg, dict) and seg.get('kind') == 'ident':
                    expanded.append({'port': io_name,
                                     'node': {'kind': 'ident', 'name': seg['name']}})
                elif isinstance(seg, str):
                    expanded.append({'port': io_name,
                                     'node': {'kind': 'ident', 'name': seg}})
                else:
                    expanded.append({'port': io_name, 'node': seg})
            io_idx += group_size
        else:
            # Simple port group (or unmatched compound): use the first io_port name.
            io_name = (ioPrts[io_idx]['name']
                       if io_idx < len(ioPrts)
                       else pin_name)
            expanded.append({'port': io_name, 'node': node})
            io_idx += 1

    return expanded


def parse_prts(unl_mdl, prts, ioPrts, behav_elem, pinOrdrDct):
    behav_elem['inPrts'] = []
    behav_elem['outPrts'] = []
    behav_elem['ioPrts'] = []
    params = {p['name']: p['value'] for p in behav_elem.get('params', [])}

    # Flatten positional compound-pin groups so every port entry maps to one
    # child module io_port, named from the module declaration order.
    prts = _expand_compound_positional_ports(
        prts, ioPrts, pinOrdrDct, behav_elem['module'])

    for indx, prt in enumerate(prts):
        port_name = prt['port']
        node      = prt['node']

        # Scalar power port
        if port_name in ('VDD', 'VSS', 'VCC'):
            behav_elem['inPrts'].append(
                {'port': port_name, 'node': node, 'direct': 'Input:', 'nbits': 1})
            continue

        iPrts = getPrts(port_name, ioPrts)
        if not iPrts:
            continue

        assert len(iPrts) == 1, 'Netlist Error, io_port incompatibility'
        ioPrt = iPrts[0]

        if 'direct' not in ioPrt:
            ioPrt['direct'] = get_direct(ioPrt['name'], get_mdl(behav_elem['module']))

        if 'width' in ioPrt:
            hi    = resolve_width(ioPrt['width'][0], params)
            lo    = resolve_width(ioPrt['width'][1], params)
            nbits = hi - lo + 1
        else:
            nbits = 1

        new_prt = {'port': port_name, 'node': node,
                   'nbits': nbits, 'direct': ioPrt['direct']}
        if 'signed' in ioPrt:
            new_prt['signed'] = ioPrt['signed']

        match ioPrt['direct']:
            case 'Input:'  | 'Input':  behav_elem['inPrts'].append(new_prt)
            case 'Output:' | 'Output': behav_elem['outPrts'].append(new_prt)
            case 'InOut:'  | 'InOut':  behav_elem['ioPrts'].append(new_prt)

    return behav_elem

def get_mdl(mdl_nm):
    """Get a dictionary as would be obtained by parsing an ast representation of a verilog file

       First check if mdl_nm in glbls.mods_list, in which case, the dictionary is in filestore
       Otherwise, find the verilog file for mdl_nm and parse it first to ast and secondly to dict

    :param mdl_nm: name of the module.
    :kind mdl_nm: str
    :param height: Height of the window in pixels.

    :return: Dictionary in universal form.
    :rtype: Dictionary
    """

    if mdl_nm in glbls.modsDct:
        return glbls.modsDct[mdl_nm]

    if mdl_nm in glbls.mods_list:
        fl_nm = glbls.mod_modules + mdl_nm + ".mod"
        if find_file(fl_nm, [glbls.mod_modules]):
            rtrn_dct = rd_yml(fl_nm)
            return rtrn_dct
    else:
        vlg_nam = mdl_nm + ".v"
        vlg_file = find_file(vlg_nam, glbls.vrlg_drcts)
        if vlg_file is not None:
            parse_vlg(str(vlg_file))
            ast_fl = glbls.ast_modules + mdl_nm + ".yml"
            assert isfile(ast_fl), f"Error, couldn't compile {vlg_nam} into ast file"
            parse_ast(ast_fl)
            mod_fl = glbls.mod_modules + mdl_nm + ".mod"
            assert isfile(mod_fl), f"Error, couldn't compile {mod_fl} into mod file"
            rtrn_dct = rd_yml(mod_fl)
            return rtrn_dct

    # Recovery: module not found via normal paths (not in mods_list, or .mod
    # missing, or .v not in vrlg_drcts).  Ask module_index to run the full
    # pipeline using the broader vrlg_drctrys search (which includes ver_lib).
    try:
        from lib.module_index import ensure_clean
        result = ensure_clean(mdl_nm)
        if result in ('success', 'already_clean'):
            mod_fl = glbls.mod_modules + mdl_nm + '.mod'
            if isfile(mod_fl):
                print(f'[get_mdl] Recovered {mdl_nm!r} via pipeline.')
                return rd_yml(mod_fl)
    except Exception as exc:
        print(f'[get_mdl] Pipeline recovery for {mdl_nm!r} failed: {exc}')
    return None

def convert_ioprt(prt, params=None):
    new_prt = {'port': prt['name']}
    if 'width' in prt:
        p = params or {}
        hi = resolve_width(prt['width'][0], p)
        lo = resolve_width(prt['width'][1], p)
        new_prt['nbits'] = hi - lo + 1
    if 'signed' in prt:
        if prt['signed'] == True:
            new_prt['signed'] = prt['signed']
    return new_prt

def add_nodes(mdl):
    nodes = []
    for prt in mdl['inPrts']:
        ndNm = prt['port']
        if ('signed' in prt) or ('nbits' in prt):
            nd = {'node': prt['port']}
            if ('signed' in prt):
                nd['signed'] = prt['signed']
            if ('nbits' in prt):
                nd['nbits'] = prt['nbits']
        else:
            nd = ndNm
        if nd not in nodes:
            nodes.append(nd)

    params = {p['name']: p['value'] for p in mdl.get('params', [])}

    def _node_to_nd(node):
        """Convert a canonical node value to an add_nodes entry."""
        if isinstance(node, str):
            return node
        if isinstance(node, dict):
            return node
        if isinstance(node, list):
            tag = node[0]
            if tag == 'bit':
                return node[1]                                         # single bit → wire name
            if tag == 'slice':
                hi = resolve_width(node[2], params)
                lo = resolve_width(node[3], params)
                return {'node': node[1], 'nbits': hi - lo + 1}
            if tag == 'concat':
                return None                                             # handled by caller
        assert False, f"Unhandled node format in add_nodes: {node}"

    for key in ('aCircs', 'sCircs', 'cCircs'):
        if key not in mdl:
            continue
        for crc in mdl[key]:
            for prt in crc['outPrts']:
                nd = _node_to_nd(prt['node'])
                if nd is None:                                         # concat — skip for now
                    continue
                if nd not in nodes:
                    nodes.append(nd)

    mdl['nodes'] = nodes

def cnvrt_mdl(mod):
    '''
    converts ast mod to unl_mdl where inputs and outputs are seperated
    '''
    unl_mdl = dict()
    unl_mdl['kind'] = mod['kind']
    unl_mdl['module'] = mod['module']
    unl_mdl['params'] = mod['params']
    unl_mdl['inPrts'] = []
    unl_mdl['outPrts'] = []
    unl_mdl['ioPrts'] = []

    # Simplify io_ports and add to appropriate unl_mdl ports kind
    for prt in mod['io_ports']:
        if not 'direct' in prt:
            direct = get_direct(prt['name'], mod)
            prt['direct'] = direct
        params = {p['name']: p['value'] for p in mod.get('params', [])}
        new_prt = convert_ioprt(prt, params)
        if prt['direct'] == 'Input' or prt['direct'] == 'Input:':
            unl_mdl['inPrts'].append(new_prt)
        elif prt['direct'] == 'Output' or prt['direct'] == 'Output:':
            unl_mdl['outPrts'].append(new_prt)
        elif prt['direct'] == 'InOut' or prt['direct'] == 'InOut:':
            unl_mdl['ioPrts'].append(new_prt)

    unl_mdl['aCircs'] = []
    unl_mdl['sCircs'] = []
    unl_mdl['cCircs'] = []
    glbls.add_mod = True

    # separate sub-circuits into aCrcs, sCrcs, and cCrcs, and do minor transformation on buses
    # bits like parameters are turned into absolute numbers
    if not (mod.get('components') or mod.get('behav_blcks')):
        return unl_mdl

    if mod.get('components') is not None:
        for behav_elem in mod['components']:
            if behav_elem.get('params') is None:
                continue

            if has_val('async', behav_elem['params']):
                prts = behav_elem['ports']
                md = getMd(behav_elem['module'], glbls.modules)
                if md is None:
                    md = get_mdl(behav_elem['module'])
                    assert md is not None, f"Error: module definition not found in {glbls.ast_modules}"
                ioPrts = md['io_ports']
                new_circ = {'name': behav_elem['name'], 'kind': behav_elem['kind'],
                            'module': behav_elem['module'],
                            'params': _resolve_params(behav_elem['params'], md.get('params'))}
                parse_prts(unl_mdl, prts, ioPrts, new_circ, glbls.pinOrdrDct)
                unl_mdl['aCircs'].append(new_circ)

            elif has_val('sync', behav_elem['params']):
                prts = behav_elem['ports']
                md = getMd(behav_elem['module'], glbls.modules)
                if md is None:
                    md = get_mdl(behav_elem['module'])
                    assert md is not None, f"Error: module definition not found in {glbls.ast_modules}"
                ioPrts = md['io_ports']
                new_circ = {'name': behav_elem['name'], 'kind': behav_elem['kind'],
                            'module': behav_elem['module'],
                            'params': _resolve_params(behav_elem['params'], md.get('params'))}
                parse_prts(unl_mdl, prts, ioPrts, new_circ, glbls.pinOrdrDct)
                unl_mdl['sCircs'].append(new_circ)

            elif has_val('subcirc', behav_elem['params']):
                prts = behav_elem['ports']
                md = getMd(behav_elem['module'], glbls.modules)
                if md is None:
                    md = get_mdl(behav_elem['module'])
                    assert md is not None, f"Error: module definition not found in {glbls.ast_modules}"
                ioPrts = md['io_ports']
                new_circ = {'name': behav_elem['name'], 'kind': behav_elem['kind'],
                            'module': behav_elem['module'],
                            'params': _resolve_params(behav_elem['params'], md.get('params'))}
                parse_prts(unl_mdl, prts, ioPrts, new_circ, glbls.pinOrdrDct)
                unl_mdl['cCircs'].append(new_circ)

        add_nodes(unl_mdl)
    elif mod.get('behav_blcks') is not None:
        behav_blcks = mod['behav_blcks']
        for behav_elem in behav_blcks:
            if 'ports' not in behav_elem or 'module' not in behav_elem:
                if 'behav_blcks' not in unl_mdl:
                    unl_mdl['behav_blcks'] = [behav_elem]
                else:
                    unl_mdl['behav_blcks'].append(behav_elem)
                continue
            prts = behav_elem['ports']

            md = getMd(behav_elem['module'], glbls.modules)
            if md is None:
                md = get_mdl(behav_elem['module'])
                assert md is not None, f"Error: module definition not found in {glbls.ast_modules}"

            ioPrts = md['io_ports']
            prms = _resolve_params(behav_elem.get('params'), md.get('params'))
            new_mdl = {'params': prms}
            new_mdl['name'] = behav_elem['name'] if behav_elem.get('name') else behav_elem.get('name', '') + '_TB'
            new_mdl['module'] = behav_elem['module']

            parse_prts(unl_mdl, prts, ioPrts, new_mdl, glbls.pinOrdrDct)

            new_mdl['kind'] = 'verilog'
            if 'ioPrts' in new_mdl and new_mdl['ioPrts'] == []:
                del new_mdl['ioPrts']
            if 'params' in new_mdl and new_mdl['params'] == []:
                del new_mdl['params']

            # Classify using instance params first; fall back to the referenced module's params.
            inst_params = behav_elem.get('params') or []
            ref_params = md.get('params') or []
            classify_from = inst_params if (has_val('async', inst_params) or has_val('sync', inst_params) or has_val('subcirc', inst_params)) else ref_params
            if has_val('async', classify_from):
                unl_mdl['aCircs'].append(new_mdl)
            elif has_val('sync', classify_from):
                unl_mdl['sCircs'].append(new_mdl)
            else:
                unl_mdl['cCircs'].append(new_mdl)

        add_nodes(unl_mdl)
    return unl_mdl

def compile_vrlgs():
    for vlg_dir in glbls.vrlg_drctrys:
        vlg_fls = find_files(vlg_dir, suffix='.v')
        for mdl_nm in vlg_fls:
            fl_nm = mdl_nm + ".mod"
            fl = find_file(fl_nm, [glbls.ast_modules])
            if fl:
                # print(f"Found {fl_nm}, skipping compile()")
                continue

            fl_nm = vlg_dir + mdl_nm + '.v'
            parse_vlg(fl_nm)
            ast_fl = glbls.ast_modules + mdl_nm + ".yml"
            assert isfile(ast_fl), f"Error, couldn't compile {mdl_nm} into ast file"
            mods = parse_ast(ast_fl)
            # mod_fl = glbls.ast_modules + mdl_nm + ".mod"
            # assert isfile(mod_fl), f"Error, couldn't compile {mod_fl} into mod file"
            if mods is None:
                if glbls.debug:
                    print(f"Warning: parse_ast returned None for {mdl_nm}, skipping")
                continue
            for mod in mods:
                if not mod in glbls.mods:
                    glbls.mods.append(mod)
                fl_nm = mdl_nm + ".mod"
                fl = find_file(fl_nm, [glbls.mod_modules])
                if not fl:
                    wrt_file(glbls.mod_modules + fl_nm, mod)

def main(args):

    if not __name__ == '__main__':
        sys.argv = [os.path.basename(__file__)]

    glbls.pinOrdrDct = read_pin_order(pinOrdrFl)

    if glbls.compile_files:
        compile_vrlgs() # Needs lots of work for this to succeed

    mdls_dir = glbls.mod_modules
    glbls.mods_list = find_files(mdls_dir, suffix='.mod')

    infl = args.input

    module = rd_yml(infl)
    glbls.modsDct.update(module)

    if isinstance(module, dict):
        modules = [module]
    glbls.modules = modules

    unlDct = {}
    for mod in modules:
        unl_mdl = cnvrt_mdl(mod)
        if unl_mdl is None:
            continue
        for key in ('ioPrts', 'params', 'aCircs', 'sCircs', 'cCircs'):
            if unl_mdl.get(key) == []:
                del unl_mdl[key]
        if glbls.add_mod:
            unlDct[unl_mdl['module']] = unl_mdl
    glbls.unlDct.update(unlDct)

    copy_mod_to_circlib(infl, modules[0]['module'])

    flNm = libDrctry + modules[0]['module'] + '.unl'
    wrt_yml(flNm, unlDct)

    for key, mod in unlDct.items():
        vals = [p['value'] for p in mod.get('params', [])]
        if ('subcirc' in vals) or (mod.get('kind') == 'verilog'):
            glbls.cMods.append(mod)

def run_all():
    import glob
    glbls.show_toks = False

    glbls.pinOrdrDct = read_pin_order(pinOrdrFl)
    glbls.mods_list = find_files(glbls.mod_modules, suffix='.mod')
    glbls.modules = []

    mod_files = sorted(glob.glob(glbls.mod_modules + '*.mod'))
    results = []
    for path in mod_files:
        try:
            module = rd_yml(path)
            if isinstance(module, dict):
                modules = [module]
            else:
                raise ValueError(f'expected dict, got {type(module).__name__}')
            glbls.modules = modules

            unlDct = {}
            for mod in modules:
                unl_mdl = cnvrt_mdl(mod)
                if unl_mdl is None:
                    continue
                for key in ('ioPrts', 'params', 'aCircs', 'sCircs', 'cCircs'):
                    if unl_mdl.get(key) == []:
                        del unl_mdl[key]
                if glbls.add_mod:
                    unlDct[unl_mdl['module']] = unl_mdl

            if not unlDct:
                raise ValueError('cnvrt_mdl returned None for all modules')

            flNm = libDrctry + modules[0]['module'] + '.unl'
            wrt_yml(flNm, unlDct)
            results.append(('PASS', path, ''))
        except Exception as e:
            results.append(('FAIL', path, str(e)))

    os.makedirs('tests', exist_ok=True)
    out_path = os.path.join('tests', 'parse_mod_results.txt')
    n_pass = sum(1 for r in results if r[0] == 'PASS')
    n_fail = len(results) - n_pass
    lines = []
    for status, path, msg in results:
        name = os.path.basename(path)
        lines.append(f'{status}  {name}' + (f'  -- {msg}' if msg else ''))
    lines.append('')
    lines.append(f'{n_pass} passed, {n_fail} failed out of {len(results)} files')
    wrt_file(out_path, '\n'.join(lines) + '\n')
    print(f'Results written to {out_path}  ({n_pass} passed, {n_fail} failed)')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "input",
        nargs="?",
        default=None,
        help=f"Specifies the module file, default: {glbls.default_mod_file}",
    )
    parser.add_argument(
        "-a", "--all",
        action="store_true",
        help="Run all .mod files in glbls.mod_modules and write pass/fail to tests/parse_mod_results.txt",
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
        if not args.input:
            args.input = glbls.default_mod_file
        main(args)
