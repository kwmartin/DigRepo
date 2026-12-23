# About the timing-and-power tutorial

Written 2026-12-10, on g22, in commit `e04ede3`. The tutorial teaches the timing and power simulation of a netlist
(`tools/tp_run.py`, with its periods run in the Swift program ArchTime), step by step, to a reader who knows none of
the tools. The procedure it teaches is `docs/procedures/timing_power.md`; section 3.2 there points to the tutorial.

## 1. Files

| File | What it is |
|---|---|
| `docs/tutorials/timing_power_tutorial.md` | The tutorial (Markdown), generated |
| `docs/tutorials/timing_power_tutorial.pdf` | The same tutorial as a PDF (12 pages), generated and committed |
| `docs/tutorials/timing_power_tutorial.yaml` | The tutorial's text: every section, step, command and explanation. Edit this, never the `.md` |
| `tools/tutorial_doc.py` | The generator: runs every command, checks it, writes the `.md` and the `.pdf` |
| `tools/tutorial_doc.yaml` | The generator's page layouts (`string.Template` templates) and PDF settings |
| `out/tutorial/timing_power_tutorial/capture.yaml` | The outputs captured by the last run (committed with it, `0662d8a`; `--no-run` reuses them after a prose-only change) |

## 2. Contents of the tutorial

- **Sections 1–2:** what the simulation does and why it runs in Swift; a glossary of 32 terms (netlist, leaf cell,
  STA, setup slack, F3, ...) with the units used (ps, fF, fJ, µW).
- **Section 3, steps 1–5:** check that everything needed is in place: the Python environment, the Swift compiler
  (version 6.2.1), the measured cell data in SimLib, and the ArchTime program.
- **Section 4, steps 6–13:** CSA16_A3, a 16-bit carry-save adder (33 gates, no flip-flops): its netlist, its bench,
  the cell inventory, the Swift run, the report files, the timing and power reports, and the Swift-against-Python check.
- **Section 5, steps 14–16:** LDI_RSNTR4, the resonator (8,666 leaf cells, 968 of them flip-flops): the inventory,
  the Swift run, and the register (setup and hold slack) report.
- **Section 7, steps 17–18:** the same CSA16_A3 periods in Julia, without Swift: the TpJulia driver on the request
  step 9 wrote (F3 against Julia's own ArchStruct via `--netlist`), and the `tools/tp_jl_check.py` A/B against Python.
- **Section 6:** running it on another circuit, with a table of `tools/tp_run.py`'s options.
- **Sections 8–9:** a table of error messages, what each means and what to do; where to read more.

## 3. How it is verified

Rebuild the tutorial from the CarrySave folder with:

```
vy tools/tutorial_doc.py docs/tutorials/timing_power_tutorial.yaml
```

This runs all 18 commands again, in bash, from the CarrySave folder, and checks three things for each:

1. it ends with the expected exit status (0, no error);
2. its output contains the lines the text says it prints (the step's `expect` list in the YAML);
3. the numbers quoted in the text are found in that output (the step's `values` regular expressions).

If any check fails, the generator stops and writes nothing. The outputs and numbers shown in the tutorial are copied
from this run, never typed by hand. The whole run took 21.8 s on g22 (2026-12-10, 18 commands).

Options: `--no-run` rebuilds the text from the last captured outputs (after a change to the prose only); `--no-pdf`
skips the PDF.

**When to rerun it:** after changing a command, an option or a printed line of `tools/tp_run.py` or
`tools/tp_inventory.py`; commit the `.md` and `.pdf` with the change.

## 4. Links to the tutorial

- `docs/procedures/timing_power.md` section 3.2 (the procedure document).
- `docs/README.md`: a row in "Where things are", and a row for `timing_power.md` in the table of procedures (which had
  none before).
- `CLAUDE.md`: one line on how tutorials are generated.

## 5. Changes made while writing it

1. **`tools/tp_inventory.py` fixed.** This script lists a circuit's leaf cells and checks that each has measured
   data. On LDI_RSNTR4 it reported cells such as CLA24 and KM_REGS24 as missing data and ended with an error, although
   `tools/tp_run.py` simulates that circuit without trouble: the simulation replaces a cell that has no data of its own
   by the gates and flip-flops of its schematic, and the inventory did not. It now lists exactly the leaf cells the
   simulation uses (`Flat`'s leaves, `lib/tp_netlist.py`), names the expanded cells on a line of their own, and ends
   without error on both circuits. Its flip-flop count for LDI_RSNTR4, 968, equals the run's. The command table of
   `docs/procedures/timing_power.md` (section 3) describes the change.
2. **The PDF is made with pdflatex, not lualatex.** lualatex cannot load fonts on g22: its font loader, luaotfload, is
   not installed. The box-drawing characters of the power tree are drawn by the LaTeX package pmboxdraw, set so that
   each block is one typewriter character wide (`tools/tutorial_doc.yaml`, `page:`).

## 6. Not yet checked

- Pages 1, 2 and 6 of the PDF were looked at as images (text, glossary table, power tree: correct); the others were not.
- The generator has not been run on g23.
- The `out/tp/` report folders were not emptied before the run. The run overwrites every report file, but it was not
  a true fresh start.
- ArchTime was already built, so building it from scratch (which the first `--swift` run does automatically) was not
  exercised.

## 7. How the work followed the timing-power procedure

Procedure: timing-power (`docs/procedures/timing_power.md`). For building the tutorial, in order:

1. **Check that every cell has measured data before a run,** with `tools/tp_inventory.py`. This found the bug in
   section 5, item 1, which was fixed.
2. **Run `tools/tp_run.py` with `--swift` and `CARRYSAVE_SWIFT=1`.** Every run must show F3 = 0 (the timed values
   equal those of `Struct`, the cycle-by-cycle simulation) and no vector arrival outside the STA window. Both circuits
   gave 0 for both.
3. **Check that Swift agrees with Python,** with `--swift check`. This is required only after the Python simulator
   `lib/tp_sim.py` changes, and it did not change; step 13 of the tutorial still runs it on CSA16_A3, with 0
   differences.
4. **Write every new rule into the procedure's document and nowhere else.** The new section 3.2 (tutorial) and the
   changed `tools/tp_inventory.py` entry in its command table are both in `docs/procedures/timing_power.md`.
