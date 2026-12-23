#!/usr/bin/env python3
"""
gen_tst.py — generate TST_<CELL> xschem wrapper from XSCHEM_LIBRARY_PATH.

Finds <CELL>.sym via XSCHEM_LIBRARY_PATH in ~/.xschem/xschemrc, then
generates TstSchems/sym/TST_<CELL>.sym, TstSchems/sch/TST_<CELL>.sch,
and TstSchems/yaml/TST_<CELL>.yml.  Opens xschem to review the result.

Usage:
    python gen_tst.py <CELL>  [--supply digital|analog|analog_io]

Example:
    python gen_tst.py JKR_4X2
"""
import run_watch
run_watch.install()      # reports repeated reads and slow steps: docs/run_watch.md
import argparse
import subprocess
import sys
from pathlib import Path

_SIMLIB  = Path(__file__).resolve().parent
_TST_DIR = _SIMLIB / 'TstSchems'

# Only SimLib goes on sys.path here — TstSchems/lib/ must NOT shadow SimLib/lib/
if str(_SIMLIB) not in sys.path:
    sys.path.insert(0, str(_SIMLIB))

from run_sim_ui import parse_xschem_lib_paths, find_symbol_file, _XSCHEMRC


def _find_sym(cell_name: str, lib_paths: list) -> Path | None:
    """Search lib_paths for cell_name.sym; try original case, lower, upper."""
    for variant in (cell_name, cell_name.lower(), cell_name.upper()):
        hit = find_symbol_file(variant, lib_paths)
        if hit:
            return hit
    return None


def main():
    parser = argparse.ArgumentParser(
        description='Generate TST_ xschem wrapper for a cell in XSCHEM_LIBRARY_PATH.',
        usage='%(prog)s CELL [--supply digital|analog|analog_io]',
    )
    parser.add_argument('cell', metavar='CELL',
                        help='Cell name, e.g. JKR_4X2')
    parser.add_argument('--supply', default=None,
                        choices=['digital', 'analog', 'analog_io'],
                        help='Override auto-detected supply type')
    args = parser.parse_args()

    lib_paths = parse_xschem_lib_paths()
    if not lib_paths:
        sys.exit(f'Error: could not parse XSCHEM_LIBRARY_PATH from {_XSCHEMRC}')

    sym_file = _find_sym(args.cell, lib_paths)
    if not sym_file:
        sys.exit(
            f'Error: {args.cell}.sym not found in XSCHEM_LIBRARY_PATH.\n'
            f'Searched: {", ".join(lib_paths)}'
        )

    print(f'Source symbol : {sym_file}')

    cmd = [sys.executable, str(_TST_DIR / 'get_tst.py'),
           '--from-sym', str(sym_file)]
    if args.supply:
        cmd += ['--supply', args.supply]

    result = subprocess.run(cmd)
    sys.exit(result.returncode)


if __name__ == '__main__':
    main()
