#!/usr/bin/env python3
"""A/B check: the Rust tpsim period loop (src/bin/tp_rust.rs in the TwosCmplt_Lib repo) against Python TimedSim,
every result compared at relative 1e-9. Plan: ~/.claude/plans/rust-tp-engine.md steps 2-6.

    vy tools/tp_rs_check.py NETLIST.yml BENCH_SPEC.yml [--in IN.json] [--periods N]

The binary: $TP_RS_BIN, else /home/Dropbox/programming/Rust/TwosCmplt_Lib/target/release/tp_rust (cargo build
--release). Since 2026-12-11 this is tools/tp_ports_check.py with the Rust port only; to check Julia and Rust against
one Python reference (half the time), run `vy tools/tp_ports_check.py NETLIST.yml BENCH_SPEC.yml`. Exit 1 on any
difference.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from tp_ports_check import main      # noqa: E402

if __name__ == '__main__':
    sys.exit(main(ports=['rust']))
