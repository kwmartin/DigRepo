#!/usr/bin/env python3
"""fix_circuit_params.py — apply explicit circuit values to Verilog and symbols.

This script does NOT infer circuit values.  It takes a user-supplied mapping
of module names to circuit values (async / sync / subcirc) and updates both
the Verilog source files and the xschem symbol files so the pipeline no
longer errors out.

It can also clean up leftover Viewdraw attributes on subcircuit
instantiations in schematic files, leaving only `name`, `MODEL`, and any
intentional per-instance parameters listed in `glbls.module_intentional_instance_params`.

Input YAML format:
    DG_INV_1X1: async
    DG_DFFR_3X2: sync
    QD_ACCUM5: subcirc

Usage:
    vy fix_circuit_params.py circuit_values.yml [--dry-run] [--force]
    vy fix_circuit_params.py --retemplate-symbols [--dry-run]
    vy fix_circuit_params.py --symbol-list symbols_to_fix.txt [--dry-run]
    vy fix_circuit_params.py --help-detailed

Safety:
    - Backs up modified Verilog files as <file>.bak, symbol files as
      <file>.sym_bak, and schematic files as <file>.sch_bak.
    - Refuses to change a file if the module already declares a different
      circuit value, unless --force is given.
"""

import sys
import re
import argparse
from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent
_LIB_DIR = str(_SCRIPT_DIR / 'lib') + '/'
if _LIB_DIR not in sys.path:
    sys.path.insert(0, _LIB_DIR)

import glbls
from glbls import rd_yml
from templates import render_k_tmpl


# ══════════════════════════════════════════════════════════════════════════════
# Detailed help text
# ══════════════════════════════════════════════════════════════════════════════

_DETAILED_HELP = r"""
# fix_circuit_params.py — detailed help

## What this tool does

fix_circuit_params.py keeps the Verilog → unified-netlist pipeline happy by
ensuring every digital module declares:

    parameter circuit = "async" | "sync" | "subcirc"

and that the xschem symbol for the module has a matching `K {…}` block with
the correct `verilog_format=`, `template=`, `generic_type=`, and `extra=`
fields.

## Three common workflows

### 1. Set circuit values for many modules from a YAML file

Create `circuit_values.yml`:

    DG_INV_1X1:  async
    DG_DFFR_3X2: sync
    QD_ACCUM5:   subcirc

Preview:

    vy fix_circuit_params.py circuit_values.yml --dry-run

Apply (backs up .v and .sym files):

    vy fix_circuit_params.py circuit_values.yml

Rules of thumb:
- Pure combinational gates → `async`
- Flip-flops / registers → `sync`
- Hierarchical sub-circuits → `subcirc`

If a module already has a different `circuit=` value, the script refuses to
overwrite unless you add `--force`.

### 2. Retemplate one or a few symbols

Put the symbol paths in a file, one per line:

    /home/martin/.xschem/std28_lib/diglib28/sym/INV1_1X1.sym
    /home/martin/.xschem/std28_lib/diglib28/sym/DFFR_4X2.sym

Preview / apply:

    vy fix_circuit_params.py --symbol-list symbols.txt --dry-run
    vy fix_circuit_params.py --symbol-list symbols.txt

This rewrites the `K {…}` block using the current `lib/templates.py:K_tmpl`,
preserving the existing `circuit=` value and any extra lines such as
`verilog_primitive = true` or a custom `schematic=` path.

### 3. Retemplate every symbol that has a related schematic

After editing `lib/templates.py`, apply the new template to every symbol
whose `schematic=` line points to an existing `.sch` file:

    vy fix_circuit_params.py --retemplate-symbols --dry-run
    vy fix_circuit_params.py --retemplate-symbols

This is the bulk operation. It scans all configured symbol directories,
deduplicates by real path (so the `std28_lib` symlink is not processed
twice), and touches only symbols that have a related schematic.

### 3b. Restore lost SPICE/Verilog parameter tokens

If a retemplate run has dropped parameter tokens (IR=205u, k=@k, …) from a
symbol's K block, compare against the `.sym_bak` and re-render:

    vy fix_circuit_params.py --restore-spice-params --dry-run
    vy fix_circuit_params.py --restore-spice-params

Restored tokens come from `symbol_params.yml` first, then from the backup
(with a warning and a suggested YAML snippet). See `SPICE_SUBCKT_PARAMS_PLAN.md`.

## Symbol parameter files (`symbol_params.yml`)

Each sym/ directory may contain a `symbol_params.yml` describing the SPICE
and Verilog parameters of its subcircuit symbols:

    symbols:
      - symbol: IDL_INV
        name: inv1                 # template name= default (else X1)
        spice:
          IR: {value: 205u, type: real}
          IF: {value: 215u, type: real}
    manual:
      - idiode                   # hand-maintained; never rewritten

These entries are injected into `format=`, `verilog_format=`, `template=`,
and `generic_type=` every time the K block is regenerated — in every mode.
Symbols listed under `manual:` are skipped in every mode (reported as
`skipped (manual)`), so hand-edited files (e.g. with `spice_sym_def`) are
never clobbered.

### 4. Clean leftover attributes on schematic instances

When run with a YAML mapping file, the script also cleans up subcircuit
instantiation lines in `.sch` files by default. It removes attributes other
than `name`, `MODEL`, and any per-model allowed attributes listed in
`glbls.module_intentional_instance_params`.

To skip this cleanup:

    vy fix_circuit_params.py circuit_values.yml --no-clean-instances

To run cleanup by itself:

    vy fix_circuit_params.py --clean-instances --dry-run

## Backups

- Verilog:  `<file>.v.bak`
- Symbol:   `<file>.sym_bak`
- Schematic: `<file>.sch_bak`

To restore one symbol:

    cp symbol.sym_bak symbol.sym

## Verifying a single symbol in xschem

Load the symbol and inspect the parsed `verilog_format`:

    xschem load_symbol /path/to/symbol.sym
    puts [xschem getprop symbol symbol.sym verilog_format 2]

With the current template the value should be:

    @MODEL #( .circuit( "@circuit\" ) ) @name ( @pinlist );

This produces `.circuit("async")` in the final Verilog netlist.

For more background on how xschem parses these strings, see
`XSCHEM_SYMBOL_ATTRIBUTES.md`.
"""


# ══════════════════════════════════════════════════════════════════════════════
# Helpers — locating files
# ══════════════════════════════════════════════════════════════════════════════

def _symbol_libraries():
    """Return deduplicated symbol directories (resolve symlinks first)."""
    dirs = []
    seen = set()
    candidates = []
    for lib in glbls.libs:
        p = Path(lib) / 'sym'
        if p.exists():
            candidates.append(p)
    # The ~/.xschem/std28_lib path is a symlink into the repo; resolve it
    # so we do not scan the same tree twice.
    extra_root = Path('/home/martin/.xschem/std28_lib').resolve()
    if extra_root.exists():
        for p in extra_root.rglob('sym'):
            candidates.append(p)
    for p in candidates:
        key = p.resolve()
        if key in seen:
            continue
        seen.add(key)
        dirs.append(p)
    return dirs


def _find_verilog_file(module_name):
    vlg_dirs = [Path(d) for d in (glbls.vrlg_drctrys + [glbls.sim_dir])
                if Path(d).exists()]
    for vdir in vlg_dirs:
        for vfile in vdir.glob('*.v'):
            text = glbls.rd_file(str(vfile))
            if re.search(rf'\bmodule\s+{re.escape(module_name)}\b', text):
                return vfile
    return None


def _find_sym_files(module_name):
    """Return every symbol file whose K-block MODEL= matches module_name."""
    matches = []
    seen = set()
    for sym_dir in _symbol_libraries():
        for sym_file in sym_dir.glob('*.sym'):
            key = sym_file.resolve()
            if key in seen:
                continue
            seen.add(key)
            text = glbls.rd_file(str(sym_file))
            in_k = False
            for line in text.splitlines():
                if line.strip().startswith('K {'):
                    in_k = True
                elif in_k and line.strip() == '}':
                    in_k = False
                elif in_k and line.strip().startswith('template='):
                    m = re.search(r'MODEL=(\S+)', line)
                    if m and m.group(1).strip('"') == module_name:
                        matches.append(sym_file)
                    break
    return matches


def _all_symbol_files():
    """Yield every .sym file in configured libraries, deduplicated by real path."""
    seen = set()
    for sym_dir in _symbol_libraries():
        for sym_file in sym_dir.glob('*.sym'):
            key = sym_file.resolve()
            if key in seen:
                continue
            seen.add(key)
            yield sym_file


def _extract_k_block(text):
    """Return (k_text, start, end) for the K {…} block, or (None, 0, 0)."""
    m = re.search(r'^K \{.*?^\}', text, re.MULTILINE | re.DOTALL)
    if not m:
        return None, 0, 0
    return m.group(0), m.start(), m.end()


def _k_value(k_text, key):
    """Return the raw value of `key=` inside a K block string, or None."""
    for line in k_text.splitlines():
        stripped = line.strip()
        if stripped.startswith(f'{key}='):
            val = stripped[len(key)+1:]
            if val.startswith('"') and val.endswith('"'):
                val = val[1:-1]
            return val
    return None


def _has_related_schematic(sym_file, k_text):
    """Return True if the symbol appears to have a related schematic."""
    schematic = _k_value(k_text, 'schematic')
    if schematic:
        # If schematic= is relative, resolve from the symbol's directory.
        sch_path = (sym_file.parent / schematic).resolve()
        if sch_path.exists():
            return True
        # Also try the sibling sch/ directory with the same basename.
        sibling = sym_file.parent.parent / 'sch' / f'{sym_file.stem}.sch'
        if sibling.exists():
            return True
    else:
        # No schematic= line — fall back to same-basename .sch in sibling sch/.
        sibling = sym_file.parent.parent / 'sch' / f'{sym_file.stem}.sch'
        if sibling.exists():
            return True
    return False


# ══════════════════════════════════════════════════════════════════════════════
# Symbol parameter files (symbol_params.yml)
# ══════════════════════════════════════════════════════════════════════════════

_PARAM_FILE_CACHE = {}   # resolved sym_dir path -> (entries_by_symbol, manual_set)

# Tokens regenerated by the K template — never "preserved" from an existing
# K block.
_TEMPLATE_STD_KEYS = {'name', 'spiceprefix', 'circuit', 'MODEL'}
_GENERIC_STD_KEYS = {'VDD', 'VSS', 'MODEL', 'circuit', 'spiceprefix'}

# Run summary collectors: symbols that received YAML-driven params, and
# symbols where token-level preservation fired.
_SPICE_INFO = {'yaml': [], 'preserved': []}


def _normalize_param_dict(dct, pfile, sym_name, section):
    """Normalize a spice:/verilog: dict to name -> {'value', 'type'}.

    Shorthand: a bare scalar means {value: scalar} with no generic_type
    contribution. Dict order is preserved — it defines token order.
    """
    out = {}
    for pname, spec in (dct or {}).items():
        if isinstance(spec, dict):
            value, ptype = spec.get('value'), spec.get('type')
        else:
            value, ptype = spec, None
        if value is None:
            print(f'WARNING: {pfile}: {sym_name}.{section}.{pname} has no '
                  f'value; skipped', file=sys.stderr)
            continue
        out[str(pname)] = {'value': str(value),
                           'type': str(ptype) if ptype is not None else None}
    return out


def _normalize_param_entry(item, pfile):
    """Normalize one 'symbols' item; return None (with a warning) if malformed."""
    if not isinstance(item, dict) or 'symbol' not in item:
        print(f'WARNING: {pfile}: ignoring malformed symbols entry: {item!r}',
              file=sys.stderr)
        return None
    sym = str(item['symbol'])
    return {
        'symbol': sym,
        'name': str(item['name']) if item.get('name') is not None else None,
        'model': str(item['model']) if item.get('model') is not None else None,
        'spice': _normalize_param_dict(item.get('spice'), pfile, sym, 'spice'),
        'verilog': _normalize_param_dict(item.get('verilog'), pfile, sym,
                                         'verilog'),
    }


def _load_symbol_params(sym_dir):
    """Load <sym_dir>/symbol_params.yml (cached); return (entries, manual_set)."""
    key = str(Path(sym_dir).resolve())
    if key in _PARAM_FILE_CACHE:
        return _PARAM_FILE_CACHE[key]
    entries, manual = {}, set()
    pfile = Path(sym_dir) / 'symbol_params.yml'
    if pfile.exists():
        raw = rd_yml(str(pfile)) or {}
        if not isinstance(raw, dict):
            print(f'WARNING: {pfile}: expected a dict, got '
                  f'{type(raw).__name__}; ignored', file=sys.stderr)
            raw = {}
        for item in raw.get('symbols') or []:
            entry = _normalize_param_entry(item, pfile)
            if entry:
                entries[entry['symbol']] = entry
        manual = {str(n) for n in (raw.get('manual') or [])}
    _PARAM_FILE_CACHE[key] = (entries, manual)
    return entries, manual


# ══════════════════════════════════════════════════════════════════════════════
# K-block token extraction and parameter merging
# ══════════════════════════════════════════════════════════════════════════════

def _extract_spice_tokens(k_text):
    """Extract non-standard SPICE param tokens from a K block.

    Returns {'defaults': name -> template default, 'fmt': [names used as
    P=@P in format=], 'types': name -> generic_type type, 'name': name=
    value or None}.  Standard template/generic tokens are excluded.
    """
    tmpl = _k_value(k_text, 'template') or ''
    fmt = _k_value(k_text, 'format') or ''
    gtype = _k_value(k_text, 'generic_type') or ''

    defaults, types, fmt_names = {}, {}, []
    name_default = None
    for tok in tmpl.split():
        if '=' not in tok:
            continue
        key, val = tok.split('=', 1)
        if key == 'name':
            name_default = val
        elif key not in _TEMPLATE_STD_KEYS:
            defaults[key] = val
    for tok in fmt.split():
        m = re.fullmatch(r'(\w+)=@\1', tok)
        if m:
            fmt_names.append(m.group(1))
    for tok in gtype.split():
        if '=' not in tok:
            continue
        key, val = tok.split('=', 1)
        if key not in _GENERIC_STD_KEYS:
            types[key] = val
    return {'defaults': defaults, 'fmt': fmt_names, 'types': types,
            'name': name_default}


def _extract_verilog_tokens(k_text):
    """Extract non-standard .name( inner ) params from verilog_format.

    Returns ordered name -> literal value, or None when the inner is an
    @token reference (overridable), or the bare literal (hard-wired).
    'circuit' is standard and excluded.
    """
    vfmt = _k_value(k_text, 'verilog_format') or ''
    params = {}
    for pname, inner in re.findall(r'\.(\w+)\(\s*(.*?)\s*\)', vfmt):
        if pname == 'circuit':
            continue
        params[pname] = None if f'@{pname}' in inner else inner.strip('\\" ')
    return params


def _yaml_suggestion(sym_name, entry):
    """Render a suggested symbol_params.yml snippet for a built entry."""
    lines = [f'  - symbol: {sym_name}']
    if entry.get('name') and entry['name'] != 'X1':
        lines.append(f"    name: {entry['name']}")
    for section in ('spice', 'verilog'):
        params = entry.get(section) or {}
        if not params:
            continue
        lines.append(f'    {section}:')
        for pname, p in params.items():
            ptype = f", type: {p['type']}" if p.get('type') else ''
            lines.append(f"      {pname}: {{value: '{p['value']}'{ptype}}}")
    return '\n'.join(lines)


def _merge_token_maps(cur, pf):
    """Merge token dicts from the current K block and a preserve-from source.

    preserve_from (backup) wins on key conflicts; current-only keys are kept.
    """
    merged = dict(cur)
    merged.update(pf)
    return merged


def _build_entry(sym_name, entry, k_text, preserve_from=None):
    """Build the render entry for a symbol: YAML params + preserved tokens.

    Precedence: YAML > preserve_from (backup) > current k_text.  Preserved
    tokens not covered by YAML produce warning notes.  Returns
    (render_entry_or_None, notes, missing_defaults).
    """
    cur = _extract_spice_tokens(k_text)
    cur_v = _extract_verilog_tokens(k_text)
    if preserve_from is not None:
        pf = _extract_spice_tokens(preserve_from)
        pf_v = _extract_verilog_tokens(preserve_from)
    else:
        pf = {'defaults': {}, 'fmt': [], 'types': {}, 'name': None}
        pf_v = {}

    defaults = _merge_token_maps(cur['defaults'], pf['defaults'])
    types = _merge_token_maps(cur['types'], pf['types'])
    fmt_names = list(dict.fromkeys(list(pf['fmt']) + list(cur['fmt'])))
    verilog_names = list(dict.fromkeys(list(pf_v) + list(cur_v)))

    render_entry = {'symbol': sym_name, 'name': None, 'spice': {},
                    'verilog': {}}
    if entry:
        render_entry['name'] = entry.get('name')
        render_entry['spice'] = {n: dict(p, fmt=True)
                                 for n, p in entry['spice'].items()}
        render_entry['verilog'] = dict(entry['verilog'])

    notes = []
    preserved_spice = []

    # Preserved format tokens: P=@P in format=, not covered by YAML.
    for name in fmt_names:
        if name in render_entry['spice']:
            continue
        render_entry['spice'][name] = {'value': defaults.get(name),
                                       'type': types.get(name), 'fmt': True}
        preserved_spice.append(name)

    # Preserved static template tokens (defaults never @-referenced, e.g.
    # VDD=VDD): template-only, not in format=.
    for name, value in defaults.items():
        if name in render_entry['spice']:
            continue
        render_entry['spice'][name] = {'value': value,
                                       'type': types.get(name), 'fmt': False}
        preserved_spice.append(name)

    # Preserved verilog params (not covered by YAML).
    preserved_verilog = []
    for name in verilog_names:
        if name in render_entry['verilog']:
            continue
        literal = cur_v.get(name, pf_v.get(name))
        render_entry['verilog'][name] = {
            'value': literal if literal is not None else defaults.get(name),
            'type': types.get(name)}
        preserved_verilog.append(name)

    if preserved_spice or preserved_verilog:
        toks = ', '.join(preserved_spice + preserved_verilog)
        notes.append(f'preserving unrecognized tokens from existing K block: '
                     f'{toks}')

    # name= default: YAML wins; else a non-X1 value from backup/current.
    # ('None' can appear literally from an earlier rendering bug — drop it.)
    if render_entry['name'] is None:
        source_name = pf['name'] or cur['name']
        if source_name and source_name not in ('X1', 'None'):
            render_entry['name'] = source_name
            notes.append(f"preserving non-X1 name= default: {source_name}")

    # Hard validation: every @-referenced format token needs a default.
    missing = sorted({n for n, p in render_entry['spice'].items()
                      if p.get('fmt') and p['value'] is None}
                     | {n for n, p in render_entry['verilog'].items()
                        if p['value'] is None})

    if not render_entry['spice'] and not render_entry['verilog'] \
            and render_entry['name'] is None:
        render_entry = None
    return render_entry, notes, missing


def _spice_info_print():
    yaml_syms = sorted(set(_SPICE_INFO['yaml']))
    preserved = sorted(set(_SPICE_INFO['preserved']))
    if yaml_syms:
        print(f'  YAML-driven params: {len(yaml_syms)}/symbols '
              f'({", ".join(yaml_syms)})')
    if preserved:
        print(f'  Tokens preserved without YAML entry: {len(preserved)} '
              f'({", ".join(preserved)})')


# ══════════════════════════════════════════════════════════════════════════════
# Verilog / symbol circuit-value fixes
# ══════════════════════════════════════════════════════════════════════════════

def _verilog_circuit_value(text, module_name):
    for m in re.finditer(rf'\bmodule\s+{re.escape(module_name)}\b', text):
        snippet = text[m.start():m.start() + 500]
        cmatch = re.search(r'parameter\s+circuit\s*=\s*"(\w+)"', snippet)
        if cmatch:
            return cmatch.group(1)
    return None


def _inject_circuit_param_into_text(text, module_name, value):
    """Splice `parameter circuit = "value"` into module_name's header within
    text (a standalone module file's content, or one module's span carved
    out of a larger multi-module blob). Returns the modified text, or None
    if module_name's declaration -- or, when it already has a `#(...)`
    parameter list, that list's closing paren -- can't be located.

    Pure text transform, no file I/O and no "already declared" check of its
    own (callers decide whether to call this at all, e.g. via
    _verilog_circuit_value()) -- kept that way so it's reusable both for a
    single-module file (_fix_verilog(), below) and for one module's span
    within a concatenated multi-module blob (circuit_defaults.py's
    apply_circuit_defaults_to_text(), for netlists gen_verilog_tb.py embeds
    into a TB_<module>.v rather than reading from separate ver_lib/ files).
    """
    match = re.search(rf'\bmodule\s+{re.escape(module_name)}\b', text)
    if not match:
        return None

    insert_pos = match.end()
    # An existing parameter list may start on the module line or on a later
    # one (xschem writes `module CNTRM8\n#(\n  parameter spiceprefix = ...`);
    # either way extend it rather than adding a second `#(...)` list, which
    # is a syntax error (TST_CNTRM8_tb.v, 2026-10-14).
    params_open = re.match(r'\s*#\s*\(', text[insert_pos:])

    if params_open:
        paren_open = insert_pos + params_open.end() - 1
        if paren_open == -1:
            return None
        depth = 1
        i = paren_open + 1
        while i < len(text) and depth > 0:
            if text[i] == '(':
                depth += 1
            elif text[i] == ')':
                depth -= 1
            i += 1
        close_pos = i - 1
        j = close_pos - 1
        while j >= 0 and text[j].isspace():
            j -= 1
        return text[:j + 1] + f',\n  parameter circuit = "{value}"\n' + text[close_pos:]
    else:
        return text[:insert_pos] + f' #(\n  parameter circuit = "{value}"\n)' + text[insert_pos:]


def _fix_verilog(vfile, module_name, value, dry_run=False, force=False):
    text = glbls.rd_file(str(vfile))
    existing = _verilog_circuit_value(text, module_name)
    if existing is not None:
        if existing == value:
            return 'already correct'
        if not force:
            return f'refusing to overwrite existing circuit={existing!r} (use --force)'

    new_text = _inject_circuit_param_into_text(text, module_name, value)
    if new_text is None:
        match = re.search(rf'\bmodule\s+{re.escape(module_name)}\b', text)
        if not match:
            return 'module declaration not found'
        return 'parameter list opener not found'

    if dry_run:
        return 'would update (dry-run)'

    backup = vfile.with_suffix('.v.bak')
    if not backup.exists():
        glbls.wrt_file(str(backup), text)
    glbls.wrt_file(str(vfile), new_text)
    return 'updated'


def _fix_sym(sym_file, module_name, value, dry_run=False, force=False,
             preserve_circuit=False, preserve_from=None):
    text = glbls.rd_file(str(sym_file))

    k_match = re.search(r'^K \{.*?^\}', text, re.MULTILINE | re.DOTALL)
    if not k_match:
        return 'no K block found'

    sym_name = sym_file.stem
    entries, manual = _load_symbol_params(sym_file.parent)
    if sym_name in manual:
        return 'skipped (manual)'

    k_text = k_match.group(0)

    # If the caller only wants to repair the verilog_format shape, use the
    # circuit= value already present in the symbol.
    m = re.search(r'circuit=(\w+)', k_text)
    existing = m.group(1) if m else None
    if preserve_circuit:
        if existing is None:
            return 'no existing circuit= value to preserve'
        value = existing

    entry = entries.get(sym_name)
    if entry:
        _SPICE_INFO['yaml'].append(sym_name)
    render_entry, notes, missing = _build_entry(sym_name, entry, k_text,
                                                preserve_from)
    if notes:
        _SPICE_INFO['preserved'].append(sym_name)
        print(f'  WARNING {sym_name}.sym: {notes[0]}')
        for note in notes[1:]:
            print(f'  WARNING {sym_name}.sym: {note}')
        if render_entry is not None:
            print(f'    (add to {sym_file.parent}/symbol_params.yml to make '
                  f'these authoritative):\n'
                  + _yaml_suggestion(sym_name, render_entry))
    if missing:
        return ('refusing: format references parameter(s) '
                f'{", ".join(missing)} with no default in template= or '
                'symbol_params.yml')

    model = (entry or {}).get('model') or module_name
    new_k = render_k_tmpl(model, value, render_entry)

    # Preserve the original schematic= path and any other K-block lines that
    # the template does not know about (e.g. verilog_primitive).  For all
    # template-generated fields we prefer the template output, except for
    # schematic= whose correct sub-directory is symbol-specific.
    PRESERVED_TEMPLATE_KEYS = {'schematic'}
    template_keys = set()
    for line in new_k.splitlines():
        stripped = line.strip()
        if stripped == '}':
            continue
        if '=' in stripped:
            # The first line may be "K {type=subcircuit"; extract its key too.
            key = stripped.split('=', 1)[0].strip()
            if key.startswith('K {'):
                key = key[3:].strip()
            if key:
                template_keys.add(key)
    original_lines = {}
    preserved_lines = []
    for line in k_text.splitlines():
        stripped = line.strip()
        if stripped.startswith('K ') or stripped == '}':
            continue
        if '=' in stripped:
            key = stripped.split('=', 1)[0].strip()
            if key in template_keys:
                if key in PRESERVED_TEMPLATE_KEYS:
                    original_lines[key] = line
                # Otherwise the template output for this key is used.
                continue
        preserved_lines.append(line)

    # Merge: for each template line, use the original line only for the small
    # set of keys we deliberately preserve; otherwise keep the template output.
    merged_lines = []
    for line in new_k.splitlines():
        stripped = line.strip()
        if stripped.startswith('K ') or stripped == '}':
            merged_lines.append(line)
            continue
        if '=' in stripped:
            key = stripped.split('=', 1)[0].strip()
            if key in original_lines:
                merged_lines.append(original_lines[key])
                continue
        merged_lines.append(line)

    # Append any original extra lines (e.g. verilog_primitive) just before
    # the closing brace, preserving original indentation.
    if preserved_lines:
        merged_lines = merged_lines[:-1] + preserved_lines + ['}']

    new_k = '\n'.join(merged_lines) + '\n'

    # Blank lines left after the K block (earlier runs appended one newline
    # per rewrite) are also grounds for a rewrite.
    has_blank_suffix = text[k_match.end():].startswith('\n\n')

    # If the existing K block already matches the template exactly,
    # there is nothing to do.  Normalize trailing newline because the
    # regex match excludes the newline after the closing brace.
    if k_text.rstrip('\n') == new_k.rstrip('\n') and not has_blank_suffix:
        return 'already correct'

    # If the circuit value differs, require --force to overwrite unless the
    # K-block shape is wrong (in which case we always rewrite to fix it).
    shape_ok = _verilog_format_looks_ok(k_text)
    if existing is not None and existing != value and shape_ok and not force and not preserve_circuit:
        return f'refusing to overwrite existing circuit={existing!r} (use --force)'

    # Splice, consuming newlines after the K block: each rewrite would
    # otherwise add one blank line (the regex match does not include the
    # newline after '}'), and pre-corruption files have no blank line there.
    suffix = text[k_match.end():].lstrip('\n')
    new_text = text[:k_match.start()] + new_k + suffix

    if dry_run:
        return 'would update (dry-run)'

    backup = sym_file.with_suffix('.sym_bak')
    if not backup.exists():
        glbls.wrt_file(str(backup), text)
    glbls.wrt_file(str(sym_file), new_text)
    return 'updated'


def _verilog_format_looks_ok(k_text):
    """Return True if the verilog_format line has the expected backslash escapes."""
    for line in k_text.splitlines():
        stripped = line.strip()
        if stripped.startswith('verilog_format=') and '@circuit' in stripped:
            pos = stripped.find('@circuit')
            q_open = stripped.rfind('"', 0, pos)
            q_close = stripped.find('"', pos)
            if q_open == -1 or q_close == -1:
                return False
            bs_open = 0
            i = q_open - 1
            while i >= 0 and stripped[i] == '\\':
                bs_open += 1
                i -= 1
            bs_close = 0
            i = q_close - 1
            while i >= 0 and stripped[i] == '\\':
                bs_close += 1
                i -= 1
            # Accept either the current template style (2/6) or the symmetric
            # style (3/3). Reject the old 1/3 style which xschem truncates.
            return (bs_open >= 2 and bs_close >= 3)
    # No verilog_format line means nothing to check; treat as OK.
    return True


def _fix_single_symbol(sym_file, dry_run=False, force=False, default_circuit=None):
    """Retemplate one symbol file, preserving its circuit= value."""
    sym_file = Path(sym_file).resolve()
    if not sym_file.exists():
        return 'symbol file not found'
    text = glbls.rd_file(str(sym_file))
    k_text, _, _ = _extract_k_block(text)
    if k_text is None:
        return 'no K block found'

    m = re.search(r'template="[^"]*MODEL=(\S+)', k_text)
    if not m:
        return 'no MODEL= found in K block'
    module_name = m.group(1).strip('"')

    m = re.search(r'circuit=(\w+)', k_text)
    if m:
        value = m.group(1)
        preserve = True
    elif default_circuit:
        value = default_circuit
        preserve = False
    else:
        return 'no circuit= value in symbol (use --circuit VALUE)'

    return _fix_sym(sym_file, module_name, value, dry_run=dry_run, force=force,
                    preserve_circuit=preserve)


# ══════════════════════════════════════════════════════════════════════════════
# Schematic instance-attribute cleanup
# ══════════════════════════════════════════════════════════════════════════════

# xschem component instantiation line:
#   C {path/to/sym.sym} x y rot flip {name=U1 MODEL=FOO spiceprefix=X ...}
_SCH_INST_RE = re.compile(
    r'^C \{([^}]+)\}\s+([-\d.]+)\s+([-\d.]+)\s+([-\d]+)\s+([-\d]+)\s+\{(.*)\}\s*$'
)

# Attribute parser: name=value, supporting quoted values.
_SCH_ATTR_RE = re.compile(
    r'(\w+)=("(?:\\.|[^"])*"|\'(?:\\.|[^\'])*\'|\S+)'
)


def _resolve_symbol(sch_path: Path, sym_path_str: str) -> Path | None:
    """Resolve a symbol path from a schematic line to an absolute file."""
    if sym_path_str.startswith('/'):
        p = Path(sym_path_str)
        if p.is_file():
            return p
        return None

    # Search each library root (parent of the library directories in glbls.libs).
    seen = set()
    for lib in glbls.libs:
        lib_p = Path(lib).resolve()
        if not lib_p.exists():
            continue
        root = lib_p.parent
        if root in seen:
            continue
        seen.add(root)
        candidate = (root / sym_path_str).resolve()
        if candidate.is_file():
            return candidate

    # Fall back to the schematic's own directory.
    candidate = (sch_path.parent / sym_path_str).resolve()
    if candidate.is_file():
        return candidate
    return None


def _is_subcircuit_symbol(sym_path: Path) -> bool:
    try:
        text = glbls.rd_file(str(sym_path))
    except Exception:
        return False
    return bool(re.search(r'(?m)^\s*type\s*=\s*subcircuit\b', text))


def _clean_instance_line(line: str):
    """Return (new_line, removed_attrs) for a subcircuit instantiation line.

    Keeps only 'name', 'MODEL', and any properties listed in
    glbls.module_intentional_instance_params for the model in use.
    Returns (original_line, []) if no cleanup is needed.
    """
    m = _SCH_INST_RE.match(line)
    if not m:
        return line, []

    sym_path_str, x, y, rot, flip, attrs = m.groups()
    pairs = [(k, v) for k, v in _SCH_ATTR_RE.findall(attrs)]
    if not pairs:
        return line, []

    model = next((v.strip('"\'') for k, v in pairs if k == 'MODEL'), None)
    if not model:
        return line, []

    allowed = {'name', 'MODEL'}
    allowed.update(glbls.module_intentional_instance_params.get(model, []))

    kept = [(k, v) for k, v in pairs if k in allowed]
    removed = [(k, v) for k, v in pairs if k not in allowed]
    if not removed:
        return line, []

    # Rebuild in a stable order: name, MODEL, then the rest.
    ordered = []
    for key in ('name', 'MODEL'):
        for k, v in kept:
            if k == key:
                ordered.append((k, v))
                break
    for k, v in kept:
        if k not in ('name', 'MODEL'):
            ordered.append((k, v))

    new_attrs = ' '.join(f'{k}={v}' for k, v in ordered)
    new_line = f'C {{{sym_path_str}}} {x} {y} {rot} {flip} {{{new_attrs}}}\n'
    return new_line, removed


def _find_schematics():
    """Yield every relevant .sch under the configured xschem library roots.

    We scan each directory in `glbls.libs` plus any extra sibling names
    listed in `glbls.extra_sch_scan_dirs`.  We deliberately avoid arbitrary
    recursion so we do not touch stale copies in sandbox/simulation dirs.
    """
    seen = set()
    dirs_to_scan = set()

    for lib in glbls.libs:
        lib_p = Path(lib).resolve()
        if lib_p.exists():
            dirs_to_scan.add(lib_p)
            # Also register requested sibling directories (e.g. km_tb_lib).
            parent = lib_p.parent
            for extra in getattr(glbls, 'extra_sch_scan_dirs', []):
                sibling = parent / extra
                if sibling.is_dir():
                    dirs_to_scan.add(sibling)

    for d in sorted(dirs_to_scan):
        sch_dir = d / 'sch'
        if not sch_dir.is_dir():
            continue
        for sch in sch_dir.glob('*.sch'):
            if sch not in seen:
                seen.add(sch)
                yield sch


def _clean_schematics(dry_run=False):
    """Clean instance attributes across all schematics.  Returns stats dict."""
    stats = {
        'schematics_scanned': 0,
        'schematics_modified': 0,
        'instances_cleaned': 0,
        'properties_removed': [],
    }

    for sch_path in _find_schematics():
        stats['schematics_scanned'] += 1
        original = glbls.rd_file(str(sch_path))
        lines = original.splitlines(keepends=True)
        new_lines = []
        changed = False

        for line in lines:
            if not line.lstrip().startswith('C {'):
                new_lines.append(line)
                continue

            inst_match = _SCH_INST_RE.match(line)
            if not inst_match:
                new_lines.append(line)
                continue

            sym_path = _resolve_symbol(sch_path, inst_match.group(1))
            if sym_path is None or not _is_subcircuit_symbol(sym_path):
                new_lines.append(line)
                continue

            new_line, removed = _clean_instance_line(line)
            if removed:
                new_lines.append(new_line)
                changed = True
                stats['instances_cleaned'] += 1
                for k, v in removed:
                    stats['properties_removed'].append(
                        f'{sch_path}:{k}={v} ({inst_match.group(1)})'
                    )
            else:
                new_lines.append(line)

        if changed:
            stats['schematics_modified'] += 1
            if not dry_run:
                backup = sch_path.with_suffix('.sch_bak')
                if not backup.exists():
                    glbls.wrt_file(str(backup), original)
                glbls.wrt_file(str(sch_path), ''.join(new_lines))

    return stats


# ══════════════════════════════════════════════════════════════════════════════
# Symbol-list and retemplate modes
# ══════════════════════════════════════════════════════════════════════════════

def _fix_symbols_from_list(list_file, dry_run=False, force=False, default_circuit=None):
    """Retemplate every symbol listed in list_file."""
    list_path = Path(list_file)
    if not list_path.exists():
        print(f'ERROR: symbol list file not found: {list_path}', file=sys.stderr)
        return 1

    entries = [line.strip() for line in list_path.read_text().splitlines()
               if line.strip() and not line.strip().startswith('#')]

    stats = {'scanned': 0, 'updated': 0, 'already': 0, 'failed': 0,
             'manual': 0}
    failures = []
    for entry in entries:
        stats['scanned'] += 1
        sym_file = Path(entry)
        if not sym_file.is_absolute():
            sym_file = (Path.cwd() / sym_file).resolve()
        result = _fix_single_symbol(sym_file, dry_run=dry_run, force=force,
                                    default_circuit=default_circuit)
        print(f'  {sym_file} — {result}')
        if result == 'already correct':
            stats['already'] += 1
        elif result == 'skipped (manual)':
            stats['manual'] += 1
        elif result.startswith('would update') or result == 'updated':
            stats['updated'] += 1
        else:
            stats['failed'] += 1
            failures.append((str(sym_file), result))

    print(f'\nSymbol-list summary: {stats["scanned"]} scanned, '
          f'{stats["updated"]} updated, {stats["already"]} already correct, '
          f'{stats["manual"]} skipped (manual), {stats["failed"]} failed')
    _spice_info_print()
    if failures:
        print('\nFailures:')
        for path, reason in failures:
            print(f'  {path} — {reason}')
    return 0 if stats['failed'] == 0 else 1


def _retemplate_all_symbols(dry_run=False, force=False):
    """Retemplate every symbol that has a related schematic."""
    stats = {'scanned': 0, 'already_correct': 0, 'updated': 0, 'skipped': 0,
             'no_kblock': 0, 'no_model': 0, 'no_schematic': 0, 'manual': 0}
    failures = []

    for sym_file in _all_symbol_files():
        if sym_file.name.endswith('.sym_bak'):
            continue
        stats['scanned'] += 1
        text = glbls.rd_file(str(sym_file))
        k_text, _, _ = _extract_k_block(text)
        if k_text is None:
            stats['no_kblock'] += 1
            continue

        m = re.search(r'template="[^"]*MODEL=(\S+)', k_text)
        if not m:
            stats['no_model'] += 1
            continue
        module_name = m.group(1).strip('"')

        if not _has_related_schematic(sym_file, k_text):
            stats['no_schematic'] += 1
            continue

        m = re.search(r'circuit=(\w+)', k_text)
        if not m:
            stats['skipped'] += 1
            failures.append((str(sym_file), 'no circuit= value to preserve'))
            continue

        value = m.group(1)
        result = _fix_sym(sym_file, module_name, value, dry_run=dry_run,
                          force=force, preserve_circuit=True)
        if result == 'already correct':
            stats['already_correct'] += 1
        elif result == 'skipped (manual)':
            stats['manual'] += 1
        elif result.startswith('would update') or result == 'updated':
            stats['updated'] += 1
            print(f'  {sym_file} — {result}')
        else:
            stats['skipped'] += 1
            failures.append((str(sym_file), result))
            print(f'  {sym_file} — {result}')

    print(f'\nRetemplate summary: {stats["scanned"]} scanned, '
          f'{stats["updated"]} updated, {stats["already_correct"]} already correct, '
          f'{stats["no_schematic"]} no related schematic, '
          f'{stats["no_kblock"]} no K block, '
          f'{stats["no_model"]} no MODEL, '
          f'{stats["manual"]} skipped (manual), '
          f'{stats["skipped"]} skipped/failed')
    _spice_info_print()
    if failures:
        print('\nFailures / skipped:')
        for path, reason in failures:
            print(f'  {path} — {reason}')
    return 0 if not failures else 1


# ══════════════════════════════════════════════════════════════════════════════
# Restore mode: re-emit parameter tokens lost vs .sym_bak backups
# ══════════════════════════════════════════════════════════════════════════════

def _k_param_names(k_text):
    """All non-standard parameter names carried by a K block."""
    spice = _extract_spice_tokens(k_text)
    return (set(spice['defaults']) | set(spice['fmt']) | set(spice['types'])
            | set(_extract_verilog_tokens(k_text)))


def _restore_spice_params(dry_run=False):
    """Restore SPICE/Verilog param tokens lost from .sym files vs backups.

    For each symbol whose current K block carries fewer param tokens than its
    .sym_bak, re-render via _fix_sym with the backup as preservation source
    (symbol_params.yml entries still win).  Suggested YAML snippets are
    printed by _fix_sym for tokens restored only from the backup.
    """
    stats = {'scanned': 0, 'restored': 0, 'already_ok': 0, 'no_backup': 0,
             'manual': 0, 'failed': 0}

    for sym_file in _all_symbol_files():
        sym_name = sym_file.stem
        entries, manual = _load_symbol_params(sym_file.parent)
        if sym_name in manual:
            stats['manual'] += 1
            continue
        bak = sym_file.with_suffix('.sym_bak')
        if not bak.exists():
            stats['no_backup'] += 1
            continue
        cur_k, _, _ = _extract_k_block(glbls.rd_file(str(sym_file)))
        bak_k, _, _ = _extract_k_block(glbls.rd_file(str(bak)))
        if cur_k is None or bak_k is None:
            stats['no_backup'] += 1
            continue
        stats['scanned'] += 1
        cur_names = _k_param_names(cur_k)
        lost = _k_param_names(bak_k) - cur_names
        # A YAML entry also triggers: its declared params must all be present
        # in the current K block (the backup may predate the entry or itself
        # be param-less).
        entry = entries.get(sym_name)
        yaml_missing = set()
        if entry:
            yaml_missing = (set(entry['spice']) | set(entry['verilog'])) \
                - cur_names
        if not lost and not yaml_missing:
            stats['already_ok'] += 1
            continue
        m = (re.search(r'template="[^"]*MODEL=(\S+)', cur_k)
             or re.search(r'template="[^"]*MODEL=(\S+)', bak_k))
        mcirc = (re.search(r'circuit=(\w+)', cur_k)
                 or re.search(r'circuit=(\w+)', bak_k))
        if not m or not mcirc:
            stats['failed'] += 1
            print(f'  {sym_file} — cannot restore: no MODEL=/circuit= found')
            continue
        result = _fix_sym(sym_file, m.group(1).strip('"'), mcirc.group(1),
                          dry_run=dry_run, preserve_circuit=True,
                          preserve_from=bak_k)
        why = []
        if lost:
            why.append(f'vs backup: {", ".join(sorted(lost))}')
        if yaml_missing:
            why.append(f'vs symbol_params.yml: {", ".join(sorted(yaml_missing))}')
        print(f'  {sym_file} — {result} (tokens missing: {"; ".join(why)})')
        if (result.startswith('would update') or result == 'updated'
                or result == 'already correct'):
            stats['restored'] += 1
        else:
            stats['failed'] += 1

    print(f'\nRestore summary: {stats["scanned"]} compared with backup, '
          f'{stats["restored"]} restored, {stats["already_ok"]} already ok, '
          f'{stats["manual"]} skipped (manual), '
          f'{stats["no_backup"]} no backup/K block, {stats["failed"]} failed')
    _spice_info_print()
    if dry_run:
        print('  (dry-run: no files changed)')
    return 0 if stats['failed'] == 0 else 1


# ══════════════════════════════════════════════════════════════════════════════
# Dedupe mode: remove duplicate KEY= tokens from template=/generic_type= lines
# ══════════════════════════════════════════════════════════════════════════════

_KLINE_RE = re.compile(r'^(\s*)(template|generic_type)=(")(.*)(")\s*$')


_CLEAN_TOKEN_RE = re.compile(r'^[\w@.+-]+=\S*$')


def _dedupe_k_line(line):
    """Dedupe one template=/generic_type= line, keeping first occurrences.

    Only pure KEY=VALUE token lines are processed; lines whose value is a
    whitespace-containing expression (e.g. LIM's FUNC ternary) are skipped.
    Returns (new_line, removed, conflicts, skipped) where removed lists
    dropped identical-value tokens and conflicts lists keys whose duplicates
    carry different values (never auto-merged).
    """
    m = _KLINE_RE.match(line)
    if not m:
        return line, [], [], False
    indent, key, qopen, content, qclose = m.groups()
    tokens = content.split()
    if not all(_CLEAN_TOKEN_RE.match(tok) for tok in tokens):
        return line, [], [], True   # expression value — leave alone
    seen = {}
    removed, conflicts = [], []
    kept = []
    for tok in tokens:
        tkey, _, tval = tok.partition('=')
        if tkey not in seen:
            seen[tkey] = tval
            kept.append(tok)
        elif seen[tkey] == tval:
            removed.append(tok)
        else:
            conflicts.append((tkey, seen[tkey], tval))
            kept.append(tok)
    if not removed and not conflicts:
        return line, [], [], False
    new_line = f'{indent}{key}={qopen}{" ".join(kept)}{qclose}'
    return new_line, removed, conflicts, False


def _dedupe_templates(dry_run=False):
    """Remove identical-value duplicate KEY= tokens from symbol K blocks."""
    stats = {'scanned': 0, 'updated': 0, 'clean': 0, 'manual': 0,
             'conflicts': 0}
    conflict_list = []

    for sym_file in _all_symbol_files():
        if sym_file.name.endswith('.sym_bak'):
            continue
        _, manual = _load_symbol_params(sym_file.parent)
        if sym_file.stem in manual:
            stats['manual'] += 1
            continue
        text = glbls.rd_file(str(sym_file))
        k_text, k_start, k_end = _extract_k_block(text)
        if k_text is None:
            continue
        stats['scanned'] += 1

        new_lines = []
        all_removed, all_conflicts = [], []
        for line in k_text.splitlines():
            new_line, removed, conflicts, _skipped = _dedupe_k_line(line)
            all_removed.extend(removed)
            all_conflicts.extend(conflicts)
            new_lines.append(new_line)

        for tkey, v1, v2 in all_conflicts:
            conflict_list.append((str(sym_file), tkey, v1, v2))
        if all_conflicts or not all_removed:
            stats['clean'] += 1
            continue

        new_k = '\n'.join(new_lines) + '\n'
        new_text = text[:k_start] + new_k + \
            text[k_end:].lstrip('\n')
        label = 'would dedupe (dry-run)' if dry_run else 'deduped'
        print(f'  {sym_file} — {label}: removed {", ".join(all_removed)}')
        stats['updated'] += 1
        if not dry_run:
            backup = sym_file.with_suffix('.sym_bak')
            if not backup.exists():
                glbls.wrt_file(str(backup), text)
            glbls.wrt_file(str(sym_file), new_text)

    stats['conflicts'] = len(conflict_list)
    print(f'\nDedupe summary: {stats["scanned"]} scanned, '
          f'{stats["updated"]} updated, {stats["clean"]} clean, '
          f'{stats["manual"]} skipped (manual), '
          f'{stats["conflicts"]} conflicting duplicates refused')
    for path, tkey, v1, v2 in conflict_list:
        print(f'  CONFLICT {path}: {tkey} appears as {tkey}={v1} and '
              f'{tkey}={v2} — decide manually (symbol_params.yml)')
    if dry_run:
        print('  (dry-run: no files changed)')
    return 0 if stats['conflicts'] == 0 else 1


# ══════════════════════════════════════════════════════════════════════════════
# CLI entry point
# ══════════════════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(
        description='Apply explicit circuit values to Verilog and symbol files, '
                    'and optionally clean leftover instance attributes in schematics.',
        add_help=True)
    parser.add_argument('mapping_file', nargs='?',
                        help='YAML file mapping module names to circuit values')
    parser.add_argument('--dry-run', action='store_true',
                        help='Show what would be changed without writing files')
    parser.add_argument('--force', action='store_true',
                        help='Overwrite existing circuit values')
    clean_group = parser.add_mutually_exclusive_group()
    clean_group.add_argument('--clean-instances', dest='clean_instances',
                             action='store_true', default=None,
                             help='Clean schematic instance attributes '
                                  '(default when a mapping or retemplate operation runs)')
    clean_group.add_argument('--no-clean-instances', dest='clean_instances',
                             action='store_false',
                             help='Skip schematic instance attribute cleanup')
    parser.add_argument('--fix-symbol-shape', dest='fix_symbol_shape',
                        action='store_true',
                        help='Deprecated alias for --retemplate-symbols')
    parser.add_argument('--retemplate-symbols', dest='retemplate_symbols',
                        action='store_true',
                        help='Rewrite K blocks for every symbol with a related schematic, '
                             'preserving the existing circuit= value')
    parser.add_argument('--symbol-list', dest='symbol_list', metavar='FILE',
                        help='File listing .sym files to retemplate')
    parser.add_argument('--restore-spice-params', dest='restore_spice_params',
                        action='store_true',
                        help='Restore spice/verilog parameter tokens lost vs '
                             '.sym_bak backups (using symbol_params.yml)')
    parser.add_argument('--dedupe-template', dest='dedupe_template',
                        action='store_true',
                        help='Remove identical-value duplicate KEY= tokens '
                             'from template=/generic_type= lines')
    parser.add_argument('--circuit', dest='default_circuit',
                        help='Default circuit value for symbols missing one '
                             '(used with --symbol-list)')
    parser.add_argument('--help-detailed', '-H', dest='help_detailed',
                        action='store_true',
                        help='Print detailed help and exit')
    args = parser.parse_args()

    if args.help_detailed:
        print(_DETAILED_HELP)
        return 0

    if args.fix_symbol_shape:
        print('Warning: --fix-symbol-shape is deprecated; use --retemplate-symbols',
              file=sys.stderr)
        args.retemplate_symbols = True

    if args.symbol_list:
        ret = _fix_symbols_from_list(args.symbol_list, dry_run=args.dry_run,
                                     force=args.force,
                                     default_circuit=args.default_circuit)
        if ret != 0:
            return ret

    if args.retemplate_symbols:
        ret = _retemplate_all_symbols(dry_run=args.dry_run, force=args.force)
        if ret != 0:
            return ret

    if args.restore_spice_params:
        ret = _restore_spice_params(dry_run=args.dry_run)
        if ret != 0:
            return ret

    if args.dedupe_template:
        ret = _dedupe_templates(dry_run=args.dry_run)
        if ret != 0:
            return ret

    if args.mapping_file is not None:
        mapping = rd_yml(args.mapping_file)
        if not isinstance(mapping, dict):
            print(f'ERROR: mapping file must be a dict, got {type(mapping).__name__}',
                  file=sys.stderr)
            sys.exit(1)

        n_todo = n_skip = n_ok = n_fail = 0
        failures = []  # [(module, file_kind, path_or_reason), ...]

        for module_name, value in sorted(mapping.items()):
            if isinstance(value, str):
                value = value.strip()

            if value is None or value == '' or value.upper() in ('TODO', 'TBD'):
                n_todo += 1
                print(f'SKIP {module_name}: value not set (currently {value!r})')
                continue

            if value not in ('async', 'sync', 'subcirc'):
                n_skip += 1
                print(f'SKIP {module_name}: invalid circuit value {value!r}')
                continue

            print(f'\n{module_name} -> {value}')

            vfile = _find_verilog_file(module_name)
            if vfile:
                result = _fix_verilog(vfile, module_name, value, args.dry_run, args.force)
                print(f'  Verilog: {vfile} — {result}')
                if result.startswith('refusing') or result.startswith('module declaration'):
                    n_fail += 1
                    failures.append((module_name, 'Verilog', str(vfile), result))
                else:
                    n_ok += 1
            else:
                print(f'  Verilog: not found')
                n_fail += 1
                failures.append((module_name, 'Verilog', '<not found>',
                                 'no Verilog module found'))

            sym_files = _find_sym_files(module_name)
            if sym_files:
                for sym_file in sym_files:
                    result = _fix_sym(sym_file, module_name, value, args.dry_run, args.force)
                    print(f'  Symbol:  {sym_file} — {result}')
                    if result.startswith('refusing'):
                        n_fail += 1
                        failures.append((module_name, 'Symbol', str(sym_file), result))
                    else:
                        n_ok += 1
            else:
                print(f'  Symbol:  not found')
                n_fail += 1
                failures.append((module_name, 'Symbol', '<not found>',
                                 'no symbol file found'))

        print(f'\nCircuit-value summary: {n_todo} not-yet-set, {n_skip} invalid, '
              f'{n_ok} applied/verified, {n_fail} failed or not found')
        _spice_info_print()

        if failures:
            print('\nFailed / not found:')
            for module_name, kind, path, reason in failures:
                print(f'  {module_name:<30} {kind:<8} {path}')
                print(f'    -> {reason}')

    run_cleanup = False
    if args.clean_instances is True:
        run_cleanup = True
    elif args.clean_instances is None and (args.mapping_file is not None
                                            or args.retemplate_symbols
                                            or args.symbol_list):
        run_cleanup = True

    if run_cleanup:
        print('\nCleaning schematic instance attributes...')
        stats = _clean_schematics(dry_run=args.dry_run)
        print(f'  Schematics scanned:  {stats["schematics_scanned"]}')
        print(f'  Schematics modified: {stats["schematics_modified"]}')
        print(f'  Instances cleaned:   {stats["instances_cleaned"]}')
        if stats['properties_removed']:
            print('  Removed attributes:')
            for prop in sorted(set(stats['properties_removed'])):
                print(f'    {prop}')
        if args.dry_run:
            print('  (dry-run: no files changed)')

    if (args.mapping_file is None and not args.retemplate_symbols
            and not args.symbol_list and not args.restore_spice_params
            and not args.dedupe_template and not run_cleanup):
        parser.error('Nothing to do: provide a mapping file, use --retemplate-symbols, '
                     'use --symbol-list, use --restore-spice-params, '
                     'use --dedupe-template, '
                     'use --clean-instances, or use --help-detailed')

    return 0


if __name__ == '__main__':
    sys.exit(main())
