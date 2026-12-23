#!/usr/bin/env python3
"""fix_sym_circuit.py — DEPRECATED.

This script has been superseded by fix_circuit_params.py.
Use one of the following commands instead:

    # Retemplate all symbols that have a related schematic
    vy fix_circuit_params.py --retemplate-symbols [--dry-run]

    # Retemplate specific symbols listed in a file
    vy fix_circuit_params.py --symbol-list symbols.txt [--dry-run]

    # Apply circuit values from a YAML mapping
    vy fix_circuit_params.py circuit_values.yml [--dry-run]

    # Print detailed single-symbol / single-schematic help
    vy fix_circuit_params.py --help-detailed

For background on xschem attribute parsing, see XSCHEM_SYMBOL_ATTRIBUTES.md.
"""

import sys


def main():
    print(
        "fix_sym_circuit.py is deprecated and no longer modifies files.\n"
        "Use fix_circuit_params.py instead:\n\n"
        "  vy fix_circuit_params.py --retemplate-symbols [--dry-run]\n"
        "  vy fix_circuit_params.py --symbol-list symbols.txt [--dry-run]\n"
        "  vy fix_circuit_params.py circuit_values.yml [--dry-run]\n"
        "  vy fix_circuit_params.py --help-detailed\n\n"
        "See XSCHEM_SYMBOL_ATTRIBUTES.md for how xschem parses symbol attributes.",
        file=sys.stderr,
    )
    return 1


if __name__ == '__main__':
    sys.exit(main())
