'''
test_parse_unl.py: Test driver for parse_unl.py

Converts every *.unl file in glbls.libDrctry (unl_modules) to .mod format
independently (each module in isolation, no sub-hierarchy loading) and writes
the results to glbls.mod_test_drctry (mod_test_modules).

After processing all files, writes a summary YAML and text file listing each
module base name with "pass" or "fail".

Usage:
  vy test_parse_unl.py
'''

import sys
import os
import traceback
from pathlib import Path

import lib.glbls as glbls
from lib.glbls import rd_yml, wrtyml, wrt_file
from parse_unl import unl_to_mod


def main():
    if not __name__ == '__main__':
        sys.argv = [os.path.basename(__file__)]

    # Create output directory
    test_dir = Path(glbls.mod_test_drctry)
    test_dir.mkdir(parents=True, exist_ok=True)

    # Load pin order dict for correct io_ports ordering
    pin_order_dct = {}
    try:
        pin_order_dct = rd_yml(glbls.pinFile) or {}
        print(f'Pin order loaded: {len(pin_order_dct)} modules')
    except Exception:
        print(f'NOTE: {glbls.pinFile} not found — using default port order (inputs then outputs)')

    # Collect all .unl files
    unl_dir = Path(glbls.libDrctry)
    unl_files = sorted(unl_dir.glob('*.unl'))

    if not unl_files:
        print(f'No .unl files found in {glbls.libDrctry}')
        return

    print(f'Converting {len(unl_files)} .unl files from {glbls.libDrctry}')
    print(f'Output directory: {glbls.mod_test_drctry}')
    print()

    # {base_name: ('pass'|'fail', error_string|None, n_unresolved)}
    results = {}

    for unl_path in unl_files:
        base = unl_path.stem
        try:
            unl_data = rd_yml(str(unl_path))
            if not unl_data:
                raise ValueError('empty or null YAML')

            module_name = list(unl_data.keys())[0]
            unl_mod = unl_data[module_name]

            # Convert in isolation — sub-module .unl files are not loaded,
            # so cCirc Wire/Reg inference falls back to Rule 5 (Reg).
            unl_cache = {module_name: unl_data}
            unresolved = []
            mod = unl_to_mod(unl_mod, module_name, unl_cache, {}, unresolved,
                             pin_order_dct)

            out_path = test_dir / (base + '.mod')
            wrtyml(str(out_path), mod)

            results[base] = ('pass', None, len(unresolved))

        except Exception as exc:
            err = str(exc)
            results[base] = ('fail', err, 0)
            print(f'  FAIL  {base}: {err}')

    # ── Summary ──────────────────────────────────────────────────────────

    n_pass = sum(1 for s, _, _ in results.values() if s == 'pass')
    n_warn = sum(1 for s, _, u in results.values() if s == 'pass' and u > 0)
    n_fail = sum(1 for s, _, _ in results.values() if s == 'fail')

    print()
    print(f'Results: {n_pass} passed ({n_warn} with unresolved kinds), '
          f'{n_fail} failed, {len(results)} total')

    # YAML summary: {base: 'pass' | 'pass (N unresolved)' | 'fail: message'}
    summary_yml = {}
    for base in sorted(results):
        status, err, n_unresolved = results[base]
        if status == 'pass':
            if n_unresolved:
                summary_yml[base] = f'pass ({n_unresolved} unresolved)'
            else:
                summary_yml[base] = 'pass'
        else:
            summary_yml[base] = f'fail: {err}'

    summary_yml_path = test_dir / 'summary.yml'
    wrtyml(str(summary_yml_path), summary_yml)

    # Text summary: failures first (for easy scanning), then passes
    lines = [
        'parse_unl conversion test summary',
        f'Total: {len(results)}   Pass: {n_pass}   Fail: {n_fail}',
        '',
        '── Failures ──────────────────────────────────────────────────────',
    ]
    fail_entries = [(b, e) for b, (s, e, _) in sorted(results.items()) if s == 'fail']
    if fail_entries:
        for base, err in fail_entries:
            lines.append(f'  FAIL  {base}')
            lines.append(f'        {err}')
    else:
        lines.append('  (none)')

    lines += [
        '',
        '── Passes ────────────────────────────────────────────────────────',
    ]
    for base, (status, _, n_unresolved) in sorted(results.items()):
        if status == 'pass':
            tag = f'  ({n_unresolved} unresolved)' if n_unresolved else ''
            lines.append(f'  PASS  {base}{tag}')

    summary_txt_path = test_dir / 'summary.txt'
    wrt_file(str(summary_txt_path), '\n'.join(lines))

    print()
    print(f'Summary written to:')
    print(f'  {summary_yml_path}')
    print(f'  {summary_txt_path}')


if __name__ == '__main__':
    main()
