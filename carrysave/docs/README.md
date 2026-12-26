# CarrySave documentation: start here

CarrySave holds bit-accurate Python models of fixed-point DSP circuits (multipliers, carry-save adders, filters, resonators), their
exact architecture netlists and the checks that take each one to a verified cell of the xschem library std28_lib. The schematics, benches
and iVerilog runs are in SimLib (written `SIMLIB`); the cells are in std28_lib (written `STD`).

## Folders, and the Python `vy`

Every command runs from the CarrySave folder, and `vy` is the project's Python. In DigRepo, the public repository that holds all of these
folders, first run `sh setup.sh` once in its top folder. Then, once in each new terminal:

```sh
. .venv/bin/activate      # in DigRepo's top folder; vy then works in every folder
cd carrysave
```

The documents call each folder by its name:

| Name | In DigRepo | On the designer's computers |
|---|---|---|
| CarrySave | `carrysave/` | `/home/Dropbox/programming/Python/CarrySave` |
| SimLib, `SIMLIB` | `simlib/` | `/home/martin/IC_Design/Testbenches/NgSpice/SimLib` |
| std28_lib, `STD` | `std28_lib/` | `/home/martin/.xschem/verilogParse/lib/std28_lib` |
| verilogParse | `verilogparse/` | `/home/martin/.xschem/verilogParse` |
| TwosCmplt (Swift) | `twoscmplt_swift/` | `/home/Dropbox/programming/Swift/TwosCmplt` |
| TwosCmpltLib (Julia) | `twoscmplt_julia/` | `/home/Dropbox/programming/julia/TwosCmpltLib` |
| TwosCmplt_Lib (Rust) | `twoscmplt_rust/` | `/home/Dropbox/programming/Rust/TwosCmplt_Lib` |
| simulation results | `work/simulations/` | `~/.xschem/simulations` |
| a bench's run folder | `work/testbenches/<bench>/` | `~/IC_Design/Testbenches/NgSpice/<bench>` |
| `vy` | `.venv/bin/python` | `/home/Dropbox/programming/Python/lib/venv312/bin/python3` |

A settings file that names one of the designer's folders is read as the DigRepo folder in DigRepo (`docs/copy_folders.md`).

## From a netlist to its document

A circuit written as a **Struct netlist** (a YAML file that lists its cells and the wires between them) can be simulated, plotted, drawn as a
signal-flow graph (SFG: circles add, boxes delay, wires carry numbers), and described in a document with these figures, all from that one file.
The example is FLTR5B, a fifth-order filter; its finished document is `docs/figures/fltr5b_sfg.md`.

| Step | What to type | What you get | Explained in |
|---|---|---|---|
| 1. Write the netlist | an editor | `dsp/fltr/fltr5b.yml` | `docs/Struct.md` |
| 2. Check it | `vy lib/swift_struct.py check dsp/fltr/fltr5b.yml` | on the screen: mistakes in the file, or `0 differences` between the two simulators | `docs/Struct.md` section 1 |
| 3. Simulate it with your own inputs | `vy tools/sim_struct.py dsp/fltr/fltr5b.yml --stim dsp/fltr/fltr5b_sim.yaml` | the signals in every clock period, on the screen or in a file | `docs/sim_struct.md` sections 1 to 5 |
| 4. Plot its frequency response (a filter) or its spectrum (an oscillator) | `vy tools/plot_fft.py dsp/fltr/fltr5b_fft.yaml` | `docs/figures/net_fltr5b_fft.png` | `docs/sim_struct.md` section 6 |
| 5. Draw its signal-flow graph | `vy tools/struct_sfg.py dsp/fltr/fltr5b.yml` (`--view hardware`: every adder; `--view block`: any circuit, its cells as boxes) | `out/figures/fltr5b_sfg_math.pdf`; checked against the simulation of the netlist | `docs/struct_sfg.md` |
| 6. Improve the drawing with the mouse | `vy tools/sfg_edit.py dsp/fltr/fltr5b_sfg_math.yaml` | the same drawing, changed | `docs/struct_sfg.md`, "How to change a figure" |
| Look at it in the browser: click a wire to see its whole signal, double-click a cell to look into it | `vy tools/sfg_view.py dsp/fltr/fltr5b.yml` | `out/view/fltr5b.html`, one file, not in git | `docs/sfg_view.md` |
| 7. Make the document | `vy tools/struct_sfg.py dsp/fltr/fltr5b.yml --doc` | `docs/figures/fltr5b_sfg.md`: both drawings, the plot, equations, tables, the check | `docs/struct_sfg.md` |

Steps 2, 5 and 7 need only the netlist. Step 3 also needs a file with the inputs, and step 4 a plot file as well. Step 7 draws both views and the plot again by itself (the block view if the circuit has no hardware view), and keeps your changes from step 6. Without a plot
file the document has no plot. Example of a circuit drawn as blocks: `docs/figures/cmplx_rsntr2_sfg.md`. After a change of the netlist, do steps 2 and 7 again.

The files of one circuit stand side by side and are told apart by the end of their names:

| File | Holds | Written by |
|---|---|---|
| `dsp/fltr/fltr5b.yml` | the circuit | you |
| `dsp/fltr/fltr5b_sim.yaml` | the inputs for a simulation | you |
| `dsp/fltr/fltr5b_fft.yaml`; for an oscillator `_spectrum.yaml` | what to plot, and how | you |
| `dsp/fltr/fltr5b_sfg_math.yaml`, `dsp/fltr/fltr5b_sfg_hw.yaml` | where everything stands in the two drawings | step 5; step 6 adds your changes |
| `docs/figures/fltr5b_sfg.md` | the document | step 7; never edit it |

Gates, multiplexers and most multipliers cannot be drawn as a signal-flow graph yet (`docs/procedures/sfg_figures.md` section 2a). Such a circuit gets the
block view. Simulating works for every netlist.

## The flow, step by step

From an idea to a verified cell of the library std28_lib.

Each step names the document to follow. The stage numbers (1–11) are those of `docs/procedures/flow.md` section 2,
which gives each stage's inputs, outputs and pass criterion.

| Step | What | Stages | Follow |
|---|---|---|---|
| 1 | Model the circuit in Python and choose every width and truncation (the designer decides) | 1 | `docs/procedures/python_sim.md` (route A: filters, `dsp_sim.py`; route B: resonators and multipliers, a model checked against `Struct`; `Struct` runs in its fast Swift version unless `CARRYSAVE_SWIFT=0`: `docs/procedures/swift_sim.md`) |
| 2 | Estimate the cost of the candidates | 2 | `docs/procedures/flow.md` 3.2 |
| 3 | Write the exact architecture or structural YAML and check it bit by bit | 3–5 | `docs/procedures/flow.md` 3.3–3.4 |
| 4 | Generate (or draw) the schematic and symbol | 6 | `docs/procedures/xschem_drawing.md`; a cell drawn by hand is checked with `docs/procedures/cell_check.md` |
| 5 | Verilog module, bench, iVerilog against the Python model | 7–8 | `docs/procedures/flow.md` 3.7 (`tools/arch_bench.py`); viewing a bench: 3.8 |
| 6 | Swap the cell into its parent | 10 | `docs/procedures/flow.md` 2 |
| 7 | Characterize the outputs: spectrum or frequency response | 11 | `docs/procedures/analysis.md` |
| 8 | Record every result file and plot | — | `developments.yml` and `results/circuits.yaml`, then `vy tools/results_doc.py` writes `docs/results.md` |

Naming carry-save adder cells: `docs/procedures/csa_naming.md`. Drawing a circuit's signal-flow graph, from its Struct
netlist or by hand, and editing it with the mouse (skill `/sfg`): `docs/procedures/sfg_figures.md`. Making a fixed look-up table (16 words of 20 bits) from a YAML file: `docs/procedures/lut_gen.md`.

## Where things are

| Looking for | Document |
|---|---|
| The map of every documentation file, what it holds, and where new knowledge goes | `docs/documents.md` |
| How to write a circuit as a Struct netlist (the YAML format, defined exactly) | `docs/Struct.md` |
| How to simulate a Struct netlist, and plot its frequency response | `docs/sim_struct.md` |
| How to look at a circuit in the browser and follow a signal | `docs/sfg_view.md` |
| How to draw a Struct netlist, change the drawing, and make the circuit's document | `docs/struct_sfg.md` |
| Every circuit simulated, its result, and the full path of every plot | `docs/results.md` |
| The Python simulation programs (models) of the circuits | `models/<circuit family>/` (e.g. `models/ldi_resonator/ldi_rsntr4_model.py`); `results/` holds only their results |
| Every design choice, its options and what was chosen | `docs/decisions.md` |
| The benches, their results and shortest clock periods | `docs/procedures/flow.md` 3.7 |
| A step-by-step tutorial of the timing and power simulation (Swift), for newcomers, with its PDF | `docs/tutorials/timing_power_tutorial.md`, `docs/tutorials/timing_power_tutorial.pdf` (from `docs/tutorials/timing_power_tutorial.yaml` by `vy tools/tutorial_doc.py`; `docs/procedures/timing_power.md` 3.2) |
| How the timing-and-power tutorial is built and verified, what was changed while writing it, what is not yet checked | `docs/about_tutorial.md` |
| Work known to be needed but not yet done | `docs/future_work.md` |
| A formal YAML language of rules and transforms for xschem schematics (being developed), and the inventory of the drawing rules | `docs/schem_transforms.md`, `docs/schem_rules_inventory.yaml` |
| The reasoning and full results of a design | `docs/designs/` (below) |
| Finished work logs | `docs/records/` (below) |

**Procedures** (`docs/procedures/`; each is listed in `~/.claude/PROCEDURES.yaml` with when to read it):

| File | Procedure | Covers |
|---|---|---|
| `flow.md` | carrysave-flow | conventions, the eleven stages, every flow script, the benches |
| `python_sim.md` | dsp-sim | simulating a circuit in Python, routes A and B |
| `timing_power.md` | timing-power | timing and power of a netlist period by period (`tools/tp_run.py`, Swift ArchTime with `--swift`, Julia TpJulia in 3.3); tutorial: `docs/tutorials/timing_power_tutorial.md` |
| `swift_sim.md` | swift-sim | `Struct` simulations 60-680 times faster through the Swift port (the default; Python: `CARRYSAVE_SWIFT=0`); checking it; extending it when `lib/arch_netlist.py` changes |
| `analysis.md` | (part of dsp-sim) | spectra, impulse responses, documentation figures |
| `xschem_drawing.md` | xschem-drawing | generating and drawing schematics and symbols |
| `cell_check.md` | cell-check | checking a cell the designer drew, in rounds |
| `csa_naming.md` | csa-naming | names of the carry-save adder cells |
| `sfg_figures.md` | sfg-figures | signal-flow-graph (SFG) figures for papers and documents: made from a Struct netlist by `tools/struct_sfg.py` (math and hardware views) and edited with the mouse in `tools/sfg_edit.py`, or drawn from a hand-written `figure:` section by `tools/sfg_draw.py` |
| `lut_gen.md` | lut-gen | fixed look-up tables of 16 words x 20 bits (word, table and look-up cells) from a YAML file, `tools/lut_gen.py` |
| `add_circuit.md` | add-circuit | adding a circuit to the flow (a new bench or a bench variant of an existing cell): the iVerilog/Python/Swift/Julia verification chain, the spectral analysis, the power/timing/simulation-time tables, finalising into git; first example TST_CMPLX_RSNTR3 (`docs/records/add_circuit_cmplx_rsntr3_2026-12-10.md`) |
| `python_docs.md` | python-docs | explaining a Python program in a document, after the model of `docs/radix16_model.md`: the parts, the rules, the checks (`tools/line_doc.py`) |

**Designs** (`docs/designs/`; reasoning and measured results, not needed to run the flow):

| File | Contents |
|---|---|
| `lut_multiplier.md` | the lookup-table multiplier: algorithm, variants, measured errors, cost model, KM_COEFF_MULT4 |
| `signed_coefficient.md` | signed coefficient C (procedure signed-coefficient): findings, architecture, dither, open items |
| `ldi_resonator.md` | the LDI resonator studies: rounding, dither, DC, word widths, LDI_RSNTR4's datapath |
| `filter_3e.md` | Filter_3E results (figure: `Filter_3E.pdf`) |
| `adders.md` | the generate-propagate adders CLA1–CLA24: characterization |
| `km_coeff_mult4_signed.html`, `km_complex_mult_signed.html` | block tables of the two signed architecture netlists |

**Records** (`docs/records/`; completed work, kept whole): `change_list_2026-11-27.md` (signed complex multiplier),
`csa_rename_2026-11-26.md` (the carry-save adder rename), `km_inc4_carry_2026-12-14.md` (why TST_INCA's four
incrementers differ in delay, and KM_INC4's faster carry-out).

Other folders: `docs/figures/` (documentation figures, made from `docs/figures.yaml` by `tools/doc_figures.py`; and the circuits' documents
with their figures, made by `tools/struct_sfg.py --doc`),
`docs/sch_review/` (schematic review copies and layout alternatives). SimLib's own reference for the schematic
generator is `SIMLIB/docs/DSP_Schematic.md`.

Checking this documentation: `vy tools/docs_check.py` (every path named exists, every procedure document exists,
every script is described somewhere).
