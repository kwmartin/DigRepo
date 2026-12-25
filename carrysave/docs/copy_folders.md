# lib/copy_folders.py: your folders, or those of a DigRepo copy

DigRepo (`/home/Dropbox/IC_Design/DigRepo`) is the repository with copies of CarrySave, SimLib, verilogParse, std28_lib and the Swift, Julia
and Rust simulators, for other people to clone. CarrySave's settings files name your own folders, e.g.
`/home/martin/.xschem/verilogParse/lib/std28_lib`. In a clone those names must mean the clone's folders, also on a computer that has
yours. `lib/copy_folders.py` does that. Outside a copy it changes nothing.

It has no calculation to step through, so this document has no worked example, debugger route or line-by-line part.

## How it knows

CarrySave is inside a copy when the folder that holds it also has `simlib/lib/folders.py` and `verilogparse/lib/glbls.py`. The table that says which
folder replaces which is SimLib's `lib/folders.yaml`, the only one; a new folder is added there. Examples:

| Name in a settings file | In a copy (`${root}` = its top folder) |
|---|---|
| `/home/martin/.xschem/verilogParse/lib/std28_lib` | `${root}/std28_lib` |
| `/home/martin/.xschem/simulations` | `${root}/work/simulations` |
| `/home/Dropbox/programming/Rust/TwosCmplt_Lib` | `${root}/twoscmplt_rust` |
| `/home/Dropbox/programming/Python/lib/venv312/bin/python3` | the Python that runs the program: the clone's `.venv/bin/python` |

## The subroutines

| Subroutine | What it does |
|---|---|
| `load_cfg(file)` | reads a settings file (`.yaml`) with every folder name replaced. Use it for every settings file that names a folder |
| `local(name)` | the folder or file to use for one name, as a `Path`; `~` is replaced by the home folder |
| `local_text(text)` | the same for every folder name inside a text |
| `xschem_rc()` | `['--rcfile', <the copy's xschemrc>]` in a copy, `[]` outside one. Put it after `'xschem'` in a command: without it xschem reads your settings and so your libraries |

In a copy it also sets the environment variable `TWOSCMLTPLIB_STD28`, from which the Swift, Julia and Rust simulators take the cell library.

## Used by

`lib/arch_netlist.py`, `lib/tp_cells.py`, `lib/tp_swift.py`, `lib/tp_expand.py`, `lib/swift_struct.py`, `lib/julia_struct.py`, and in `tools/`: `arch_run.py`,
`port_bench.py`, `cell_check.py`, `gate_luts.py`, `tp_add_flop.py`, `tp_ports_check.py`: everything Arch Sim and Arch Sim + Timing need. Since
2026-12-25 also `analyze.py`, `arch_bench.py`, `arch_vectors.py`, `bench_list.py`, `fix_in_place.py`, `fix_sandbox.py`, `roundtrip.py`, `sym_pinnumber.py`
and `timing_path.py`, and `models/ldi_resonator/ldi_rsntr3_model.py` (every CarrySave program that starts Python by its full path), and the schematic checkers
`lib/xsch_items.py`, `lib/xsch_parser.py`, `lib/xsch_rate.py` and `lib/xsch_skip.py`. Other
CarrySave tools still use your folders.
