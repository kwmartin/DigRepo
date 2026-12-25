# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Python Interpreter

The user runs Python via the alias:
```bash
alias vy='/home/Dropbox/programming/Python/lib/venv312/bin/python3'
```
**Always use `vy` (not `python3` or `python`) in all commands, run instructions, and examples.**
The alias isn't defined in non-interactive shells, so tools run the full path.
This venv (the same on g22 and g23) is also the source of `ruyaml`, `PySide6`
and other non-standard packages used throughout the project. Site-packages:
`/home/Dropbox/programming/Python/lib/venv312/lib/python3.12/site-packages`
(an older `venv/` sits beside it; it isn't the one `vy` uses).
In a clone of DigRepo, `vy` is the clone's `.venv/bin/python`.

## Running Simulations and the Viewer

```bash
# Batch simulation (from a caller that imports run_ngspice)
vy run_ngspice.py

# Waveform viewer (opens file dialog if no argument)
vy view_waveforms.py [path/to/result.raw]

# Interactive ngspice (dev/debug; opens plot windows)
ngspice sch/testbench.sp
```

`run_batch()` invokes `ngspice -b` as a subprocess. `NgSpicePipe` drives an interactive ngspice session over stdin/stdout for iterative work.

## Template System Critical Note

> **Critical**: `.scrp` files are sourced from *inside* a `.control` block. Do not include `.control`/`.endc` wrappers in the generated script — ngspice will parse error on a nested `.control`.

## Known Issues in `lib/glbls.py`

- The `wrt()` spin-lock references `ky` before assignment; that function is not used by SimLib code.

## Syncing g23 → g22

Run `devsync` at the start and end of every session, on either machine: it makes g22 and g23
identical (std28_lib, verilogParse, SimLib, cnvrtViewDrw, TwosCmplt, .claude, esp, CarrySave, cmddb,
DigRepo, TwosCmpltLib, TwosCmplt_Rust) and pushes to GitHub from g22. The list of repositories it
covers is `repos` in `/home/martin/.xschem/verilogParse/devsync.yaml`; check there before saying
that a repository is not covered.
How to use it, and exactly what it does: `/home/martin/.xschem/verilogParse/DEV_PROCESS.md`.

## Process to be followed

Every phase must start with a definition of success and failure, and a definition of figure of merite.
For example, for a process involving Gui development, the figure of merit will include keystrokes required. For a process involving digital circuits, failure will be incorrect waveforms within 0.1 periods of the falling edge of the clock input. The figure of merit will included hold time from the next falling edge and estimated power reduction in percentage. Estimating the figure of merit will considered adequate for errors less than 25%.

- Folder names in SimLib programs go through `local()` of `lib/folders.py`, so that a DigRepo copy uses its own folders: docs/folders.md.
