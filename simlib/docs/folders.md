# Which folders SimLib's programs use (`lib/folders.py`)

SimLib's programs name their folders as they are on the designer's computer, for example `~/.xschem/simulations`. A copy
of SimLib inside DigRepo (the repository that others clone) must use its own folders instead. `lib/folders.py` translates
the names.

| Where SimLib runs | What `local('~/.xschem/simulations')` gives |
|---|---|
| the designer's SimLib | `/home/martin/.xschem/simulations`: the name unchanged |
| a DigRepo copy in `/home/you/DigRepo` | `/home/you/DigRepo/work/simulations` |

A copy is recognised by the file `verilogparse/lib/glbls.py` beside the `simlib` folder. It uses only its own folders, also on
a computer that has the designer's folders, so a clone can be tested there.

## How to use it in a program

    from lib.folders import local
    SIM = local('~/.xschem/simulations')

| Name in `lib/folders.py` | What it gives |
|---|---|
| `local(name)` | the folder or file as a `Path`, `~` expanded |
| `local_text(text)` | the text with every folder name in it translated, e.g. a test bench template with its `.include` lines |
| `NGSPICE_DIR` | the folder that holds one folder per test bench: `work/testbenches` in a copy |
| `home_dir()` | where the dated `leftovers-YYYY-MM-DD` folders of replaced files go: `work` in a copy |
| `in_digrepo` | True in a DigRepo copy |

**A new program must not write a folder name in any other way**, or it stops working in a clone.

## The table

`lib/folders.yaml` lists each folder name and its place in a copy. The longest name that fits is used:
`~/.xschem/verilogParse/ver_lib/CLA1.v` fits `~/.xschem` and `~/.xschem/verilogParse`; the second is longer, so the result is
`verilogparse/ver_lib/CLA1.v` in the copy. To add a folder, add a line there.

In a copy the module also sets the environment variable `VERILOGPARSE_WORK` (read by verilogParse's `lib/glbls.py`), so that
verilogParse's programs started from SimLib use the same `work` folder.

## What a DigRepo copy does not have

| Missing | What happens |
|---|---|
| the encrypted transistor model cards (`lib/*.enc`) | not needed: benches use the compiled models in DigRepo's `models` folder |
| `vcd_count` (counts net changes for power) | the check box Count Power is off and grey; Measure Power reads the full waveform file |
| `vcd_filter` (reads only the displayed signals) | all signals are converted, which is slow for a large waveform file |
| the Swift simulator | choosing Swift fails |

Left out of this document, because the module has no calculation: the worked example and the line-by-line part.
