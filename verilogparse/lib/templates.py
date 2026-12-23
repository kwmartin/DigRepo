"""K-block template for xschem subcircuit symbols, with parameter support.

All parameter-affected lines (format, verilog_format, template, generic_type)
are pre-generated as whole strings from per-symbol parameter dictionaries
(symbol_params.yml entries) by render_k_tmpl().  Fragment generation is done
by composing string.Template substitutions via lambda_fncts.setTmplt:
level 1 turns each parameter dict into fragments; level 2 injects the
fragments into K_tmpl.  When a symbol has no parameters every fragment is an
empty string and the output is byte-identical to the parameter-less template.

References: SPICE_SUBCKT_PARAMS_PLAN.md (design), XSCHEM_SYMBOL_ATTRIBUTES.md.
"""

from string import Template

from lambda_fncts import setTmplt

# ${spice_fmt}, ${spice_defaults}, ${spice_types}, ${verilog_params},
# ${verilog_defaults} and ${verilog_types} are rendered from a symbol's
# spice:/verilog: parameter dicts; ${name} is the template name= default.
# Fragment placement is chosen so that empty fragments reproduce the
# parameter-less output byte-for-byte (spacing included).
K_tmpl=r'''K {type=subcircuit
format="@spiceprefix@name @pinlist  @symname ${spice_fmt}"
verilog_format="@MODEL #( .circuit( \\"@circuit\\\\\\" )${verilog_params} ) @name ( @pinlist );"
template="name=${name} spiceprefix=X circuit=${circuit}${spice_defaults}${verilog_defaults} MODEL=${model}"
generic_type="VDD=string VSS=string MODEL=string circuit=string${spice_types}${verilog_types}"
extra="MODEL circuit spiceprefix"
verilog_netlist=true
schematic=../std28_lib/km_lib/sch/${model}.sch
}
'''

# Level-1 fragment templates (substituted via setTmplt with {'pname': ...}).
# Backslash counts matter: the file format needs exactly 2 backslashes before
# the opening quote and 6 before the closing quote of a string parameter
# (same shape as the circuit fragment above; _verilog_format_looks_ok checks).
VPRM_NUM = r'.${pname}( @${pname} )'
VPRM_STR = r'.${pname}( \\"@${pname}\\\\\\" )'
SPT_FMT  = r'${pname}=@${pname}'


def _spice_fragments(params):
    """Spice param dict -> (format tokens, template defaults, generic types).

    params: ordered dict name -> {'value': ..., 'type': ...|None, 'fmt'?}.
    Only params whose 'fmt' flag is true (the default) appear in the format
    line; static tokens (e.g. VDD=VDD) render as template defaults only.
    """
    fmt = ' '.join(setTmplt(SPT_FMT, {'pname': name})
                   for name, p in params.items() if p.get('fmt', True))
    defaults = ''.join(f' {name}={p["value"]}' for name, p in params.items())
    types = ''.join(f' {name}={p["type"]}' for name, p in params.items()
                    if p.get('type'))
    return fmt, defaults, types


def _verilog_fragments(params):
    """Verilog param dict -> (format params, template defaults, generic types).

    params: ordered dict name -> {'value': ..., 'type': ...|None}.
    type == 'string' renders with escaped quotes; anything else renders bare.
    """
    frags = []
    for name, p in params.items():
        tmpl = VPRM_STR if p.get('type') == 'string' else VPRM_NUM
        frags.append(setTmplt(tmpl, {'pname': name}))
    vparams = ''.join(f', {frag}' for frag in frags)
    defaults = ''.join(f' {name}={p["value"]}' for name, p in params.items())
    types = ''.join(f' {name}={p["type"]}' for name, p in params.items()
                    if p.get('type'))
    return vparams, defaults, types


def render_k_tmpl(model, circuit, entry=None):
    """Render K_tmpl for a subcircuit symbol.

    model / circuit: values for the MODEL= and circuit= fields.
    entry: None or a normalized symbol_params.yml 'symbols' item
           ({'symbol':..., 'name':..., 'model':..., 'spice': {...},
             'verilog': {...}}) whose 'spice'/'verilog' dicts are ordered
           name -> {'value', 'type', 'fmt'?} mappings.
    """
    entry = entry or {}
    spice_fmt, spice_defaults, spice_types = _spice_fragments(
        entry.get('spice', {}))
    verilog_params, verilog_defaults, verilog_types = _verilog_fragments(
        entry.get('verilog', {}))
    return Template(K_tmpl).substitute(
        model=model, circuit=circuit,
        name=entry.get('name') or 'X1',
        spice_fmt=spice_fmt, spice_defaults=spice_defaults,
        spice_types=spice_types,
        verilog_params=verilog_params,
        verilog_defaults=verilog_defaults,
        verilog_types=verilog_types)
