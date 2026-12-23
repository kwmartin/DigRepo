#!/usr/bin/env python3
"""generate_default_input_capacitances.py — create default input_capacitances.yml.

Usage:
    vy generate_default_input_capacitances.py --top DVDR4
    vy generate_default_input_capacitances.py --all-modules --out-dir PowerConfig/shared

Scans the per-module Verilog files in ~/.xschem/verilogParse/ver_lib/ and writes
an input_capacitances.yml file with a default capacitance (2 fF) for every input
pin of every module.  This is a placeholder until SPICE characterization produces
real values.
"""

from __future__ import annotations

import run_watch
run_watch.install()      # reports repeated reads and slow steps: docs/run_watch.md
import argparse
import re
import sys
from pathlib import Path
from lib.folders import local

_SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(_SCRIPT_DIR / "lib"))
sys.path.insert(0, str(local("/home/martin/.xschem/verilogParse/lib")))

from glbls import wrt_yml

DEFAULT_INPUT_CAPAC = 2.0  # fF

_VER_LIB_DIR = local("/home/martin/.xschem/verilogParse/ver_lib")
_POWER_CONFIG_ROOT = _SCRIPT_DIR / "PowerConfig"


def _extract_inputs(verilog_text: str) -> list[str]:
    """Return the input port names declared in a single-module Verilog file.

    Handles both non-ANSI declarations terminated by their own semicolon:
        input P, N;
        input wire P;
        input [3:0] bus;
        input signed [7:0] signed_bus;
    and ANSI-style declarations inside a module's port-list parentheses,
    where each port is comma-separated from the next (not semicolon-
    terminated) and the very last port in the list has no trailing comma
    at all before the closing paren -- the netlister's own output style
    for every composite/flattened module (e.g. gen_verilog_tb.py's
    embedded modules), as opposed to hand-written primitives:
        module M (
          input wire A,
          input wire [17:0] BUS,
          output wire C,
          input wire VDD,VSS
        );
    Does not expand bus ranges — the bus name itself is returned, matching the
    convention used by the Swift CircuitLib nodeSinks data.
    """
    inputs: list[str] = []
    # Remove comments to avoid false matches.
    text = re.sub(r"//.*", "", verilog_text)
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)

    # Match Verilog input declarations. The terminator is either:
    #   ';'                                        -- non-ANSI statement end
    #   ',' followed by the next port-list keyword  -- ANSI style, more ports follow
    #   ')'                                         -- ANSI style, last port in the list
    pattern = re.compile(
        r"\binput\b\s*(?:wire\s+)?(?:signed\s+)?(?:\[\s*\d+\s*:\s*\d+\s*\]\s*)?"
        r"((?:[A-Za-z_][A-Za-z0-9_$]*\s*,\s*)*[A-Za-z_][A-Za-z0-9_$]*)"
        r"\s*(?:;|,(?=\s*(?:input\b|output\b|inout\b|\)))|\))"
    )
    for match in pattern.finditer(text):
        names = [n.strip() for n in match.group(1).split(",") if n.strip()]
        inputs.extend(names)
    return inputs


def _read_module_inputs(ver_lib_dir: Path) -> dict[str, list[str]]:
    """Scan ver_lib_dir/*.v and return {module_name: [input_pin, ...]}."""
    modules: dict[str, list[str]] = {}
    for path in sorted(ver_lib_dir.glob("*.v")):
        text = path.read_text(encoding="utf-8")
        # The module name is the file stem by convention.
        module_name = path.stem
        inputs = _extract_inputs(text)
        if inputs:
            modules[module_name] = inputs
    return modules


def _write_input_capacitances(
    modules: dict[str, list[str]], out_path: Path, default_capac: float
) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "input_capacitances": {
            module_name: {pin: default_capac for pin in pins}
            for module_name, pins in sorted(modules.items())
        }
    }
    wrt_yml(str(out_path), data)
    print(f"[generate_default_input_capacitances] Wrote {out_path}")
    total_pins = sum(len(pins) for pins in modules.values())
    print(
        f"[generate_default_input_capacitances] {len(modules)} modules, "
        f"{total_pins} input pins at {default_capac} fF each"
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate a default input_capacitances.yml from ver_lib modules."
    )
    parser.add_argument(
        "--top",
        help="Top-level module name; writes PowerConfig/<Top>/input_capacitances.yml",
    )
    parser.add_argument(
        "--all-modules",
        action="store_true",
        help="Generate one shared file covering every module in ver_lib",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        help="Output directory (used with --all-modules; default: PowerConfig/shared)",
    )
    parser.add_argument(
        "--ver-lib-dir",
        type=Path,
        default=_VER_LIB_DIR,
        help=f"Directory containing per-module .v files (default: {_VER_LIB_DIR})",
    )
    parser.add_argument(
        "--capacitance",
        type=float,
        default=DEFAULT_INPUT_CAPAC,
        help=f"Default capacitance per input pin in fF (default: {DEFAULT_INPUT_CAPAC})",
    )
    args = parser.parse_args()

    if not args.top and not args.all_modules:
        parser.error("Specify either --top <module> or --all-modules")

    modules = _read_module_inputs(args.ver_lib_dir)
    if not modules:
        print(
            f"[generate_default_input_capacitances] No modules found in {args.ver_lib_dir}",
            file=sys.stderr,
        )
        sys.exit(1)

    if args.top:
        out_path = _POWER_CONFIG_ROOT / args.top / "input_capacitances.yml"
    else:
        out_dir = args.out_dir or _POWER_CONFIG_ROOT / "shared"
        out_path = out_dir / "input_capacitances.yml"

    _write_input_capacitances(modules, out_path, args.capacitance)


if __name__ == "__main__":
    main()
