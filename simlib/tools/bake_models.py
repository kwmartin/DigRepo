"""Compile the confidential std28 transistor model cards into one OSDI file.

DigRepo plan Part 0b (designer 2026-12-02). Each card (~/IC_Design/Models/OpenVAF/bsim-img/*.mdl) becomes
one Verilog-A module, a copy of BSIM-IMG 102.8.0 whose model parameters are written into the equations as
literal values (the card's value, else BSIM-IMG's default) and whose declarations are deleted: a netlist
can neither list nor set them; instance parameters (L, NF, ...) stay settable. Netlists then need only `.model nmos std28_nmos` and `pre_osdi <install_osdi>`.

    vy tools/bake_models.py --check     parse and compare only; writes nothing
    vy tools/bake_models.py             write the private sources, compile, install the .osdi

Settings: tools/bake_models.yaml. Prints names and counts only, never a model value. Everything
generated from the cards stays in private_dir (outside every git repository, mode 0700).
"""
import argparse, os, re, shutil, subprocess, sys
from pathlib import Path
from string import Template
import yaml

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
HERE = Path(__file__).resolve().parent
MACRO = re.compile(r'^(\s*)`([MI])P([RI])(\w\w)\(\s*(\w+)\s*,\s*([^,]+?)\s*,')
GIVEN = re.compile(r'\$param_given\(\s*(\w+)\s*\)')
INC_BIN = re.compile(r'^\s*`include\s+"([^"]+)"')


def spice_number(text, scale):
    """SPICE number with optional scale suffix -> float; None if not a plain number."""
    m = re.fullmatch(r'([+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)([A-Za-z]*)', text)
    if not m:
        return None
    num, suf = float(m.group(1)), m.group(2).lower()
    for key in sorted(scale, key=len, reverse=True):          # "meg"/"mil" before "m"
        if suf.startswith(key):
            return num * scale[key]
    return num if suf == '' else None


def parse_card(path, scale):
    """-> (model name, {UPPER name: (text name, float)}); later assignment wins, as in ngspice."""
    text, vals, bad = [], {}, []
    for line in Path(path).read_text().splitlines():
        line = re.split(r'\$|;|//', line, maxsplit=1)[0].strip()
        if not line or line.startswith('*'):
            continue
        text.append(line[1:] if line.startswith('+') else line)
    words = ' '.join(text).split()
    if len(words) < 3 or words[0].lower() != '.model':
        sys.exit(f'{path}: no .model line')
    model = words[1]
    for tok in re.findall(r'(\w+)\s*=\s*(\S+)', ' '.join(words[3:])):
        v = spice_number(tok[1], scale)
        if v is None:
            bad.append(tok[0])
        vals[tok[0].upper()] = (tok[0], v)
    if bad:
        sys.exit(f'{path}: not plain numbers: {sorted(set(bad))}')
    return model, vals


def parse_decls(lines):
    """-> {UPPER name: (M|I, real|integer)} from the parameter macros."""
    decls = {}
    for ln in lines:
        m = MACRO.match(ln)
        if m:
            decls[m.group(5).upper()] = (m.group(2), 'real' if m.group(3) == 'R' else 'integer')
    return decls


def fmt(value, kind, name):
    if kind == 'integer':
        if value != int(value):
            sys.exit(f'{name}: integer parameter given a non-integer value')
        return str(int(value))
    return repr(float(value))


IDENT = re.compile(r'(?<![`$\w.])([A-Za-z_]\w*)')


def split_code(line, in_str):
    """-> [(text, is_code)] for one line: code outside "strings" and // comments is substitutable."""
    parts, buf, i = [], '', 0
    while i < len(line):
        c = line[i]
        if c == '"':
            if in_str:                                   # closing quote ends a string part
                parts.append((buf + c, False))
                buf = ''
            else:                                        # opening quote ends a code part
                parts.append((buf, True))
                buf = c
            in_str = not in_str
        elif not in_str and line.startswith('//', i):
            parts += [(buf, True), (line[i:], False)]
            return parts, False
        else:
            buf += c
        i += 1
    parts.append((buf, not in_str))
    return parts, in_str


def bake(lines, vals_list, selector='', anchor=''):
    """Model parameters -> literal values in the equations; their declarations are deleted.

    openvaf 23.5.0 exports `localparam` like `parameter` (listed by devhelp, settable from a netlist),
    so no declaration may remain. Card value, else BSIM-IMG's default (resolved recursively when it is an
    expression of other model parameters). Reals stay reals: 1 -> 1.0, expressions -> (1.0*(...)).
    $param_given(X) -> 1 if the card sets X, else 0.
    vals_list: one card (layout separate) or all cards (layout shared): then a value that differs between
    cards becomes (selector == 0 ? v0 : (selector == 1 ? v1 : ...)), the selector being the module's one
    integer model parameter, so all devices share one copy of the code.
    """
    n = len(vals_list)
    raw, kinds, kept = [{} for _ in range(n)], {}, []
    for ln in lines:
        m = MACRO.match(ln)
        if m and m.group(2) == 'M':
            name = m.group(5)
            kinds[name] = 'real' if m.group(3) == 'R' else 'integer'
            for r, vals in zip(raw, vals_list):
                r[name] = fmt(vals[name.upper()][1], kinds[name], name) if name.upper() in vals else m.group(6)
            continue
        kept.append(ln)

    def pick(texts):
        if len(set(texts)) == 1:
            return texts[0]
        expr = texts[-1]
        for i in range(n - 2, -1, -1):
            expr = f'({selector} == {i} ? {texts[i]} : {expr})'
        return expr

    done = [{} for _ in range(n)]
    def resolve(d, name, stack=()):
        if name in done[d]:
            return done[d][name]
        if name in stack:
            sys.exit(f'default of {name} refers to itself through {stack}')
        text = IDENT.sub(lambda g: resolve(d, g.group(1), stack + (name,)) if g.group(1) in raw[d] else g.group(1),
                         raw[d][name])
        if kinds[name] == 'real':
            v = spice_number(text, {})
            text = (repr(v) if v is not None else f'(1.0*({text}))') + anchor
        done[d][name] = f'({text})'
        return done[d][name]

    value = lambda name: pick([resolve(d, name) for d in range(n)])
    given = lambda g: pick(['1' if g.group(1).upper() in v else '0' for v in vals_list])
    out, in_str = [], False
    for ln in kept:
        parts, in_str = split_code(GIVEN.sub(given, ln), in_str)
        out.append(''.join(IDENT.sub(lambda g: value(g.group(1)) if g.group(1) in kinds else g.group(1), t)
                           if code else t for t, code in parts))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--check', action='store_true', help='parse and compare only; write nothing')
    args = ap.parse_args()
    cfg = yaml.safe_load((HERE / 'bake_models.yaml').read_text())
    src, priv, T = Path(cfg['source_dir']), Path(cfg['private_dir']), cfg['templates']

    body = (src / cfg['source_body']).read_text().splitlines()
    binning = (src / cfg['source_binning']).read_text().splitlines()
    i_bin = [i for i, ln in enumerate(body) if (m := INC_BIN.match(ln)) and m.group(1) == cfg['source_binning']]
    if len(i_bin) != 1:
        sys.exit(f'{cfg["source_body"]}: expected one include of {cfg["source_binning"]}, found {len(i_bin)}')
    full = body[:i_bin[0]] + binning + body[i_bin[0] + 1:]
    decls = parse_decls(full)
    n_model = sum(1 for k in decls.values() if k[0] == 'M')
    print(f'BSIM-IMG declarations: {n_model} model, {len(decls) - n_model} instance parameters')

    top = (src / cfg['source_top']).read_text().splitlines()
    i_mod = next(i for i, ln in enumerate(top) if re.match(r'\s*module\s+bsimimg\b', ln))
    i_body = next(i for i, ln in enumerate(top) if cfg['source_body'] in ln and '`include' in ln)
    header = '\n'.join(top[i_mod + 1:i_body])
    defines = '\n'.join(ln for ln in top[:i_mod] if ln.startswith('`define'))

    cards, names, failed = [], [], False
    for entry in cfg['models']:
        model, vals = parse_card(entry['card'], cfg['spice_scale'])
        names.append(model)
        unknown = sorted(v[0] for k, v in vals.items() if k not in decls)
        inst = sorted(v[0] for k, v in vals.items() if decls.get(k, ('M',))[0] == 'I')
        print(f'{entry["module"]:15s} card model {model:8s}: {len(vals)} values set, '
              f'{n_model - len(vals) + len(unknown) + len(inst)} model parameters at default'
              + (f'; UNKNOWN: {unknown}' if unknown else '') + (f'; INSTANCE: {inst}' if inst else ''))
        failed |= bool(unknown or inst)
        cards.append(vals)
    if failed:
        sys.exit('STOP: card names with no BSIM-IMG model-parameter declaration (nothing written)')
    if cfg['layout'] == 'shared':
        if cfg['selector'].upper() in decls:
            sys.exit(f'selector {cfg["selector"]} clashes with a BSIM-IMG parameter')
        header += '\n' + setTmplt(T['selector_decl'], dict(selector=cfg['selector'], top=len(cards) - 1))
        baked = {cfg['shared_module']: bake(full, cards, cfg['selector'], cfg.get('anchor', ''))}
    else:
        baked = {e['module']: bake(full, [v], '', cfg.get('anchor', '')) for e, v in zip(cfg['models'], cards)}
    if args.check:
        print('check only: nothing written')
        return

    priv.mkdir(mode=0o700, exist_ok=True)
    os.chmod(priv, 0o700)
    def write(name, text):
        p = priv / name
        p.write_text(text)
        os.chmod(p, 0o600)
    for name in cfg['source_copy']:
        write(name, (src / name).read_text())
    modules = []
    for module, lines in baked.items():
        write(f'{module}_body.include', '\n'.join(lines) + '\n')
        modules.append(setTmplt(T['module'], dict(module=module, header=header, body=f'{module}_body.include')))
    write(cfg['out_va'], setTmplt(T['top'], dict(out_va=cfg['out_va'], defines=defines, modules='\n'.join(modules))))

    r = subprocess.run([cfg['openvaf'], cfg['out_va'], '-o', cfg['out_osdi']], cwd=priv,
                       capture_output=True, text=True)
    write('openvaf.log', r.stdout + r.stderr)          # quotes source lines: card values, stays private
    if r.returncode != 0:
        log = (r.stdout + r.stderr).splitlines()
        where = [ln.strip() for ln in log if ln.strip().startswith('-->')]
        sys.exit(f'openvaf failed (exit {r.returncode}): {sum("error" in ln for ln in log)} error lines at '
                 f'{where[:10]}; full log (private): {priv / "openvaf.log"}')
    os.chmod(priv / cfg['out_osdi'], 0o600)
    shutil.copyfile(priv / cfg['out_osdi'], cfg['install_osdi'])
    os.chmod(cfg['install_osdi'], 0o640)
    print(f'compiled {priv / cfg["out_osdi"]}; installed {cfg["install_osdi"]}')
    sys.path.insert(0, str(HERE))
    import check_models                          # the checksum devsync's postcheck compares (commit the record)
    check_models.record(cfg)
    if cfg['layout'] == 'shared':
        lines = [setTmplt(T['public_model'], dict(model=m, module=cfg['shared_module'], selector=cfg['selector'],
                                                   index=i)) for i, m in enumerate(names)]
    else:
        lines = [f'.model {m} {e["module"]}' for m, e in zip(names, cfg['models'])]
    Path(cfg['public_inc']).write_text(setTmplt(T['public_inc'], dict(install_osdi=cfg['install_osdi'],
                                                                         model_lines='\n'.join(lines))))
    print(f'wrote {cfg["public_inc"]}')


if __name__ == '__main__':
    main()
