"""circuit_defaults.py — ensure freshly-split modules declare `parameter circuit`.

Implements alternative D2 from Circuit_Param_Problem.md. Schematic-expanded
(non-primitive) modules can never have xschem auto-generate
`parameter circuit` in their own Verilog module header -- the same K-block
`extra=` exclusion that's required for correct SPICE netlisting also hides
the parameter from Verilog (see Circuit_Param_Problem.md for the full
mechanism and why this can't be fixed in the .sym alone). Whenever
write_modules() splits a fresh netlist into per-module files in ver_lib/,
this module derives and injects the missing parameter into whichever split
files need one.

Derivation order, for a module with no existing `parameter circuit`:
  1. circuit_values.yml (module_name -> async|sync|subcirc), if the module
     is listed there with a real value (not "TODO").
  2. Otherwise: classify each direct child instantiation line -- by its
     `.circuit( "value" )` token if it has one, else by the child module's
     own declaration (circuit_lookup.declared_value: ver_lib/<child>.v or the
     aggregate cell library). If every child is "async", derive "async";
     otherwise -- a sync/subcirc child, or one whose value can't be found --
     derive "subcirc" (the project's default for anything that isn't purely
     combinational).

Never touches a .sym or .sch file -- only the just-written .v text. Reuses
fix_circuit_params.py's own _fix_verilog() for the actual text surgery
(already handles "leave alone if a circuit param already exists", per-file
.v.bak backups, etc.) rather than reimplementing it.
"""

import re
import sys
from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

import circuit_lookup
import fix_circuit_params as _fcp

_CIRCUIT_VALUES_YML = _SCRIPT_DIR / 'circuit_values.yml'
_VALID_VALUES = ('async', 'sync', 'subcirc')
_CHILD_CIRCUIT_RE = re.compile(r'\.circuit\(\s*"(\w+)"\s*\)')
# One child instantiation, as xschem writes it:
#   CELL #( .circuit( "sync" ) )  INST (  a ,  b , ... );
#   CELL  INST (  a ,  b , ... );          <- symbol without circuit= (no #(...))
# Single line only ([ \t], not \s): `specify` / `begin` followed by a
# newline and `(` or `if (` must not read as a cell and an instance.
_INSTANCE_RE = re.compile(
    r'^[ \t]*(?P<module>[A-Za-z_]\w*)[ \t]*'
    r'(?P<params>#[ \t]*\((?:[^()\n]|\([^()\n]*\))*\))?'
    r'[ \t]+(?P<inst>[A-Za-z_]\w*)[ \t]*\(', re.M)
_NOT_INSTANCES = {'module', 'input', 'output', 'inout', 'wire', 'reg', 'integer',
                  'assign', 'parameter', 'localparam', 'always', 'initial',
                  'specify', 'function', 'task', 'genvar', 'generate', 'endmodule',
                  'buf', 'not', 'and', 'nand', 'or', 'nor', 'xor', 'xnor', 'if', 'else',
                  'begin', 'end', 'case', 'casez', 'casex', 'for', 'while', 'repeat'}


def _load_circuit_values() -> dict:
    if not _CIRCUIT_VALUES_YML.exists():
        return {}
    data = _fcp.glbls.rd_yml(str(_CIRCUIT_VALUES_YML)) or {}
    return {name: value for name, value in data.items() if value in _VALID_VALUES}


def _child_values(text: str) -> list:
    """circuit value of every direct child instantiation in text (None where
    it has no .circuit(...) token and no upstream declaration)."""
    values = []
    for m in _INSTANCE_RE.finditer(text):
        if m.group('module') in _NOT_INSTANCES:
            continue
        tok = _CHILD_CIRCUIT_RE.search(m.group('params') or '')
        values.append(tok.group(1) if tok else circuit_lookup.declared_value(m.group('module')))
    return values


def _derive_from_children(text: str) -> str:
    """D1 fallback: all direct children async -> async, else subcirc.

    A child instantiated without a .circuit(...) token (its symbol has no
    circuit= attribute, e.g. TLDER_6X2.sym before it was fixed) is looked up
    by module name instead of being ignored -- ignoring it is how CNTRE4,
    made of DG_TDER_6X2 flip-flops, was derived as "async".
    """
    return circuit_lookup.combine(_child_values(text))


_MODULE_HEADER_RE = re.compile(r'\bmodule\s+(\w+)\b')
_ENDMODULE_RE = re.compile(r'\bendmodule\b')


def apply_circuit_defaults_to_text(netlist_text: str, exclude: set | None = None) -> str:
    """Like apply_circuit_defaults(), but for an in-memory, possibly
    multi-module Verilog blob rather than a list of already-split
    per-module files.

    gen_verilog_tb.py embeds a full flattened netlist (every module in the
    hierarchy, not just the top one) directly into TB_<module>.v, reading
    it straight from the fresh xschem-generated .v rather than from
    ver_lib/ -- so it never went through write_modules()'s split step,
    and never got this pass applied at all. That's the actual gap behind
    the iverilog "parameter 'circuit' not found" elaboration failure: it's
    not a staleness-detection problem (the embedded copy genuinely never
    received the injection, regardless of when it was last regenerated).

    Same derivation rules and same "leave alone if already declared"
    behavior as apply_circuit_defaults(); only the module-boundary
    scanning and text-splicing differ, since there's no single file per
    module to run _fcp._fix_verilog() against here.

    `exclude`: module names to skip entirely (e.g. the top-level module,
    whose circuit value gen_verilog_tb.py's _ensure_top_level_circuit()
    already derives with its own, more careful sync-propagation-aware
    logic -- this function's cruder per-module derivation must not
    silently pre-empt that by injecting a value into the embedded copy
    first).
    """
    exclude = exclude or set()
    circuit_values = _load_circuit_values()
    text = netlist_text

    # Collect (module_name, span_start, span_end) for every module in the
    # blob, in source order.
    modules = []
    for hm in _MODULE_HEADER_RE.finditer(text):
        name = hm.group(1)
        if name in exclude:
            continue
        em = _ENDMODULE_RE.search(text, hm.end())
        if em is None:
            continue
        modules.append((name, hm.start(), em.end()))

    # Process from the end of the text backward so each splice doesn't
    # invalidate the offsets of not-yet-processed modules (all computed
    # up front against the original, unmodified text).
    for name, start, end in reversed(modules):
        body = text[start:end]
        if _fcp._verilog_circuit_value(body, name) is not None:
            continue
        value = circuit_values.get(name) or _derive_from_children(body)
        new_body = _fcp._inject_circuit_param_into_text(body, name, value)
        if new_body is None:
            print(f'[circuit_defaults] WARNING: {name}: could not inject '
                  f'parameter circuit into embedded TB netlist')
            continue
        text = text[:start] + new_body + text[end:]
        print(f'[circuit_defaults] {name}: injected parameter circuit = '
              f'"{value}" (embedded TB netlist)')

    return text


def apply_circuit_defaults(written_files, dry_run: bool = False) -> dict:
    """Ensure every file in written_files declares `parameter circuit`.

    written_files: paths as returned by lib.utils.write_modules().
    Returns {'updated': [(module_name, value), ...], 'already_correct':
    [module_name, ...], 'skipped': [(module_name, reason), ...]}.
    """
    circuit_values = _load_circuit_values()
    result = {'updated': [], 'already_correct': [], 'skipped': []}

    for f in written_files:
        vfile = Path(f)
        module_name = vfile.stem
        text = _fcp.glbls.rd_file(str(vfile))

        # Skip immediately (and quietly) if the module already declares a
        # `parameter circuit` of its own -- true for every hand-written
        # primitive in diglib28_vl.v. Checking this first, before deriving
        # anything, avoids ever computing a guess that could disagree with
        # an already-correct hand-authored value.
        if _fcp._verilog_circuit_value(text, module_name) is not None:
            result['already_correct'].append(module_name)
            continue

        if module_name in circuit_values:
            value = circuit_values[module_name]
        else:
            value = _derive_from_children(text)

        # write_modules() locks every file it writes read-only (chmod 444)
        # immediately after writing it; _fix_verilog() isn't aware of that
        # convention, so unlock around its own write and restore the lock
        # afterward.
        if not dry_run and vfile.exists():
            vfile.chmod(0o644)
        try:
            status = _fcp._fix_verilog(vfile, module_name, value, dry_run=dry_run)
        finally:
            if not dry_run and vfile.exists():
                vfile.chmod(0o444)

        if status in ('updated', 'would update (dry-run)'):
            result['updated'].append((module_name, value))
            tag = '[circuit_defaults]'
            action = 'would inject' if dry_run else 'injected'
            print(f'{tag} {module_name}: {action} parameter circuit = "{value}"')
        elif status == 'already correct':
            result['already_correct'].append(module_name)
        else:
            result['skipped'].append((module_name, status))
            print(f'[circuit_defaults] WARNING: {module_name}: {status}')

    return result
