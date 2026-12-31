# Design flow: from a multiplier idea to a library cell (procedure carrysave-flow)

## Overview

This document describes the design flow that takes a fixed-point arithmetic design (a multiplier, a carry-save
adder (CSA) row, a resonator or a filter) from a bit-accurate Python model to a checked cell in the xschem
library std28_lib. It covers the eleven stages of the flow, from the algorithm and its cost through the exact
architecture netlist and its check to the schematic, Verilog module and iVerilog test bench. For each stage it
gives the scripts, their commands, inputs and outputs, and the pass criterion. It also records each bench's
results (including its shortest clock period). It is the one place that says which script to use when. The entry to
all the documentation is `docs/README.md`; results and plots of every simulated circuit are listed in `docs/results.md`;
the design choices are in `docs/decisions.md`; the design reasoning is in `docs/designs/`.

The flow spans two repositories:

- **CarrySave** (this repo): bit-accurate Python models,
  architecture netlists in YAML, their checks, cost estimates, DSP block simulation.
- **SimLib** (written below as `SIMLIB`): schematic and symbol generation, test benches,
  iVerilog and ngspice runs.

The cells themselves live in std28_lib, written below as `STD`
(`km_lib`: cells, `km_tb_lib`: test benches). Their
Verilog modules are in verilogParse `ver_lib/`.

## Contents

- **Overview**: what this document covers, and the repositories and libraries the flow uses.
- **1. Conventions**: the rules every step follows: where commands run, which Python, cell numbering, pin names, error units.
- **2. The stages**: one table of the eleven stages, each with its repository, input, tool, output and pass criterion.
- **3. The scripts**: every script of the flow, grouped by stage, with its command, files and recorded results.
  - **3.1 Algorithm models (stage 1)**: the Python models of the multiplier variants and the options inside each.
  - **3.2 Cost (stage 2)**: delay and area estimates of each design, and the characterization of the carry-lookahead adders (CLA).
  - **3.3 Architecture netlists and their checks (stages 3–4)**: the YAML netlist format, the structural cell files, and the scripts that check them bit by bit.
  - **3.4 One-off checks (stage 5)**: small scripts that each answer one design question, with their results.
  - **3.5 DSP blocks (filters)**: simulating, drawing and checking a digital filter from its own YAML format.
  - **3.6 Library maintenance**: renaming a carry-save cell family, and fixing an existing schematic's layout in place.
  - **3.7 One cell or bench end to end (stages 6–8)**: `tools/arch_bench.py`, the bench YAML format, every bench's result, and the amplitude, load-ratio and timing tools.
  - **3.8 Seeing a bench work in run_sim_ui**: viewing a checked bench's waveforms, changing the clock period safely, and comparing a run with the expected values.
  - **3.9 From iVerilog to Struct (`tools/port_bench.py`)**: the reverse direction: a circuit drawn and simulated in iVerilog first becomes Struct YAMLs, checked against the iVerilog run.
- Moved out (2026-12-04): the former 3.9 (analysing outputs) is `docs/procedures/analysis.md` and the LDI studies
  `docs/designs/ldi_resonator.md`; the former 4 (flow choices) is `docs/decisions.md`; the former 5 (change list of the
  signed complex multiplier) is `docs/records/change_list_2026-11-27.md`; the former 6 (where the reasoning is) is in
  `docs/README.md`.

## 1. Conventions

This section collects the rules that apply to every step of the flow, so that they are not repeated for each
script. They say where commands are run from and with which Python, that a changed cell becomes a new numbered
cell rather than an edited one, how pins are named, and that every digital cell needs a Verilog module. It also
defines the units in which arithmetic errors are quoted throughout the document.

- Run every CarrySave command **typed in a terminal** from the CarrySave root: modules find `lib/` from the current
  directory, not from their own location. **The Sim UI is the exception: start it from SimLib as usual** (`sim BENCH`)
  and switch the Simulator between iVerilog, Swift, Arch Sim and Arch Sim + Timing without restarting it; the UI runs
  each CarrySave tool as a separate process in the CarrySave root with `vy` (SimLib `run_sim_ui.py` `_on_arch_sim`:
  `setWorkingDirectory(_CARRYSAVE_DIR)`, `_VENV_PYTHON`), so its own folder stays SimLib (designer's question, 2026-12-14).
- `vy` is the project's Python; `docs/README.md` says how to get it (`vdb` = `vy -m pdb`). The system `python3` lacks `dill`,
  `ruyaml` and `pyqtgraph`.
- **Changed cells are new cells** (designer, 2026-11-27): an existing cell is never edited. A changed
  cell gets the next free number (KM_COEFF_MUX2 stays; KM_COEFF_MUX3 is made) and is swapped into its
  parent, which is itself a new numbered cell if its pins change.
- **Pin names of a cell, at least of a top-level cell** (designer, 2026-11-30): each name has a reason the
  reader can recognise. An input bus is named after the signal that drives it (KCOEF: the coefficient). An
  output bus is named after a recognisable quantity (a name in the source figure or paper, or a standard one
  such as XR, XQ for a complex value's real and imaginary parts); where none exists, the outputs are O0_,
  O1_, … A name from Claude's own derivation (LDI_RSNTR1's V1 and W = −v2, 2026-11-30) is not a reason.
- **Results are indexed in `developments.yml`** (CarrySave root; designer, 2026-12-02): one section per development
  (e.g. "LDI Resonator with Dithering"), entries in time order, each linking one file with its date, what it shows and
  exactly what was simulated. **Every file described in the documentation is in git:** tools write to `out/` (not in
  git), and a file that is described is copied into `results/<development>/` and linked from there. Each circuit also has an entry in
  `results/circuits.yaml`; `vy tools/results_doc.py` writes the summary page `docs/results.md` from both (2026-12-04).
- **Simulations Claude starts on its own are announced, and their labels defined** (designer, 2026-12-02, after the
  LDI dither runs were recorded under undefined case names such as loop_half). Before the runs, Claude tells the
  designer in the reply: what each run simulates (cell, coefficients, stimulus, length) and the label each run and
  result file gets, with what every part of the label means (e.g. loop_half: "loop" = KCOEF dithered, "half" =
  KFRAC = 128). Each label is defined in words where it is first written: the tool's case list (its `note`), the
  `developments.yml` entry, and the doc text before the label's first use. A label is never used undefined in a
  table, plot title or file name.
- Every digital cell needs a Verilog module in `ver_lib`; a test bench containing a cell without one is
  aborted (global rule, `~/.claude/CLAUDE.md`, "Digital cells").
- **Units of error:** "O LSB" = one least-significant bit of the 24-bit product O, i.e. 2^-16 of the
  exact product C·SIG; "Y LSB" = one LSB of the 20-bit output Y = O[22:3] = 8 O LSB (D1, fix (a);
  before 2026-11-27 Y was O[23:4] = 16 O LSB).

## 2. The stages

The flow has eleven stages, from exploring an algorithm in Python (stage 1) to swapping a finished cell into its
parent schematic (stage 10) and characterizing its outputs (stage 11). The table gives each stage's repository, input, tool, output, and the criterion it
must pass before the next stage starts. Section 3 describes the tools of each stage; the stage numbers are used
throughout the document.

| # | Stage | Repo | Input | Tool | Output | Pass criterion |
|---|---|---|---|---|---|---|
| 1 | Explore the algorithm | CarrySave | — | model scripts (3.1) | console: asserts, error statistics | asserts pass; error bounds as in 3.1 |
| 2 | Estimate cost | CarrySave | `cost_*.yaml` | `cost_eval.py`, `cost_gen.py`, `cla_char.py` (3.2) | `out/cost_report*.md`, `out/cla_*.yaml` | — (comparison only) |
| 3 | Write the exact architecture | CarrySave | — (written by hand) | a text editor | `arch/<name>.yml` netlist (3.3) | — |
| 4 | Check the architecture bit by bit | CarrySave | `arch/<name>.yml` | `tools/km_signed_arch.py`, `tools/km_complex_arch.py` (3.3) | console; HTML block table | 0 cases outside the error bounds; all pin widths agree |
| 5 | One-off checks of a single question | CarrySave | — | `tools/signed_c/*.py` (3.4) | console | as stated in each script |
| 6 | Draw schematic and symbol | SimLib / std28_lib | architecture YAML | `SIMLIB/tools/dsp_schematic.py` (DSP blocks only, 3.5) or by hand in xschem | `STD/km_lib/{sch,sym}/<CELL>.{sch,sym}` | `--dry-run`: 0 "endpoints on another net" |
| 7 | Make the cell's Verilog module | verilogParse | the schematic | in the verilogParse folder: `vy lib/module_index.py refresh <CELL>` | `ver_lib/<CELL>.v` | module written, ports in `sim_pinnumber` order |
| 8 | Simulate the test bench (iVerilog) | SimLib | `TST_<CELL>` bench and its VerilogSpecs YAML | `vy run_sim_ui.py` (Main UI), or `vy tools/arch_bench.py` for structural cells and benches (3.7) | `~/.xschem/simulations/OUT_BUS24.dat` (or the bench's own dump) | bit-exact against the Python model of stage 4 (or `dsp_sim.py`) |
| 9 | Optional transistor-level check | SimLib | the bench | ngspice from the Main UI | waveforms | agrees with iVerilog |
| 10 | Swap the cell in | std28_lib | new cell | xschem: replace the symbol in the (new) parent | new parent cell | parent's bench bit-exact again |
| 11 | Characterize the outputs (spectrum, impulse response) | CarrySave | `analysis/<name>.yaml` and the verified bench | `vy tools/analyze.py NAME --rerun --check` (`docs/procedures/analysis.md`) | `out/analysis/NAME/report.md`, plots | the analysis run 0 mismatches against `Struct` |

## 3. The scripts

This section is the reference for every script in the flow. Subsections 3.1–3.5 follow the stages they serve;
3.6 covers library maintenance, 3.7 the end-to-end bench tool and the analyses of a working bench, and 3.8 how to
view a bench. Each entry gives the command, what it reads and writes, and the result recorded when it was last
run, with its date. Commands are run from the CarrySave root with `vy` unless the entry names another repository.

### 3.1 Algorithm models (stage 1)

Stage 1 explores multiplier algorithms with bit-accurate Python models before any hardware is drawn. Each
script models one variant (serial look-up table (LUT), parallel radix-16, carry-save accumulator, truncated
Booth) and checks it against the exact product with asserts. The table lists each script, what it models, and
the options that select a variant inside the model.

Each prints a worked example and runs asserts against the exact product; run with `vy <script>`.
The designs and their measured errors are in `docs/designs/lut_multiplier.md` (section given).

| Script | Models | Options inside the model |
|---|---|---|
| `lut_mult.py` | serial LUT multiplier, 4 bits of S per step, 24-bit accumulator (sec. 3) | mode `split` / `signed` (top nibble) |
| `radix16_mult.py` | parallel radix-16: five table reads, CSA tree, one CPA (sec. 5.1) | mode; `cut` (columns dropped); `comp` (constant for the dropped bits) |
| `csacc_mult.py` | serial with a carry-save accumulator (sec. 5.2) | mode; `guard` (extra LSBs); `exact` (4-bit carry chain into the next free slot) |
| `booth_mult.py` | truncated radix-4 Modified Booth + Wallace tree, for comparison (sec. 5.3) | `cut` |
| `csa_mult.py` | plain carry-save array multiply from `lib/TwosCmpltLib.py` primitives | — |
| `km_coeff_mult4.py` | the existing schematic KM_COEFF_MULT4 (unsigned C) (sec. 8) | `vy km_coeff_mult4.py [out.txt]`: `out.txt` = lines `C SIG O` (hex) from an iVerilog run, checked bit for bit; `fixed=False/True` = schematic as is / after the fixes |
| `models/cordic/radix16_model.py` | Cordic rotation after the X0/Y0 tables in two stages: a 4-bit digit d, then one multiplication by the remaining angle r; compared with the 14 butterflies of `models/cordic/butterfly_model.py`. With a phase, e.g. `vy models/cordic/radix16_model.py 105850 [--debug]`: every step of that phase, then the debugger (`docs/radix16_model.md` section 5). Widths chosen 2026-12-15: 21-bit buses, rows kept to 23 fraction bits (`docs/decisions.md`) | `radix16_model.yaml`: `chosen:` (the defaults of `run()`), `variants:` (the alternatives measured) |
| `models/cordic/studies/cordic_24bit/variants_model.py` | the 24-bit study of 2026-12-17 (`docs/cordic_evaluation.md`, "24 bits"): the two-stage generator of `models/cordic/radix16_model.py` with every width a parameter (phase bits, LSB of r, fraction bits of each bus and adder row, final butterfly, gain-correction row), bit for bit; no command of its own, imported by `vy models/cordic/studies/cordic_24bit/variants_report.py`, which prints the spectrum of every variant (about 10 s) | `run(acc, pb, R, tab, mid, out, F1, F2, ...)` |
| `models/ldi_resonator/ldi_adapt1_model.py` | integer model, period by period, of the resonator LDI_RSNTR6 with its k following the input tone (settings and approved widths in the `.yaml` beside it): settling and error of the 30 pairs of start and tone frequency (about 5 s); `--widths` every alternative width, `--jumps` jumps of the amplitude (about 15 s each) | `resonator(xin, o0, o1, k20, sg)`, `simulate(c, tone, start, amp, mu_shift, periods, ...)` |
| `models/ldi_resonator/check_ldi_rsntr6.py` | `dsp/ldi/ldi_rsntr6.yml` against that model's `resonator` while k changes, against LDI_RSNTR5 at constant k, and Python against Swift (3 s); exit status 1 on any difference | `stimulus`, `expected`, `compare` |
| `models/ldi_resonator/check_ldi_updt.py` | `dsp/ldi/ldi_corr.yml` and `dsp/ldi/ldi_updt.yml` (correlator and update of the adaptive resonator) against the classes `Correlator` and `Update` of `ldi_adapt1_model.py`, `dsp/ldi/csa32_a3.yml` from its gates, Python against Swift (3 s); `--loads` lists the nets with a load ratio over 4; exit status 1 on any difference | `corr_model`, `corr_net`, `updt_model`, `updt_net` |
| `models/ldi_resonator/check_ldi_adapt1.py` | the complete adaptive resonator `dsp/ldi/ldi_adapt1.yml` against `ldi_adapt1_model.py`: the 30 pairs of start and tone frequency (480,000 periods) and the designer's limits, 30 runs with other amplitudes, step sizes, noise and jumps (120,000 periods), Python against Swift (8 s); exit status 1 on any difference | `stimulus`, `run` |
| `models/ldi_resonator/test_ldi_adapt1.py` | tests of `dsp/ldi/ldi_adapt1.yml` under changing conditions (cases: `tests` in `ldi_adapt1_model.yaml`): steps of frequency and amplitude, a lost tone, no input, noise, step size changed while running; every period against the model, and the model with an exact division as reference (45 s; one case: part of its name as argument); exit status 1 on any difference | `signals`, `figures`, `run` |
| `models/ldi_resonator/plot_ldi_adapt1.py` | plots of `dsp/ldi/ldi_adapt1.yml`: k and the power of the error against time (cases: `plots` in `ldi_adapt1_model.yaml`; PNGs in `results/ldi_adapt1/`); stops if the netlist differs from the model (5 s) | `simulated`, `curve`, `draw` |
| `carry_save.py` | `TwoCmplt` usage examples (project template; `-i/-o` unused) | — |
| `vy lib/TwosCmpltLib.py` | the library's own `test()` | — |

### 3.2 Cost (stage 2)

Stage 2 compares candidate designs by estimated delay and area before one is chosen. `cost_eval.py` and
`cost_gen.py` compute these from per-block metrics in YAML files and write a Markdown report; `cla_char.py`
characterizes the carry-lookahead adders (CLA1…CLA24, CLA = carry-lookahead adder) whose numbers the estimates
use. The results are for comparison only and have no pass criterion.

| Command | Reads | Writes | Purpose |
|---|---|---|---|
| `vy cost_eval.py [-m M.yaml] [-d D.yaml] [-r R.yaml] [-o out.md]` | `cost_metrics.yaml` (delay, area per block), `cost_designs.yaml`, `cost_report.yaml` (report text) | console, `out/cost_report.md` | delay and area of each design from block metrics (doc sec. 6) |
| `vy cost_gen.py [-m M.yaml]` | `cost_gen.yaml` | `out/cost_designs_auto.yaml`, `out/cost_report_auto.md` | the same, with the block graph recorded from the models (sec. 6.9) |
| `vy cla_char.py --step N` (N = 1…10) | `cla_char.yaml`, `gate_table.yml`, CLA netlists | console, `out/cla_models.yaml`, `out/cla_calibration.yaml` | characterize CLA1…CLA24: STA, leakage, energy, SPICE check (`docs/designs/adders.md`) |

### 3.3 Architecture netlists and their checks (stages 3–4)

Stages 3 and 4 write the chosen design as an exact architecture netlist in YAML and check it bit by bit against
exact arithmetic. This section defines the netlist format and lists the two netlists with their checker scripts
and results. It then describes the structural cell files (one YAML per library cell), which drive simulation,
schematic generation and test vectors, and `tools/km_struct_check.py`, which checks them against the netlists.

An **architecture netlist** is a YAML file listing every block in evaluation order: cell, width, adder
level, each input pin as an exact bit expression (Verilog style: `{a, b}` MSB first, `N{x}` copies,
`N'b0` constants, `${k}` = mux input number), outputs and a note; plus the cell definitions bit by bit.
It is written by hand; no script generates it. An `INST` block copies a range of blocks from another
netlist file, renaming every inner net `NAME_<net>` except the listed `ports` (used by the complex
multiplier to reuse the single multiplier).

| Netlist | Checked by | Cases | Result (2026-11-27) |
|---|---|---|---|
| `arch/km_coeff_mult4_signed.yml` (one multiplier, signed C and SIG) | `vy tools/km_signed_arch.py [--html docs/designs/km_coeff_mult4_signed.html]` | 200,042 (C, SIG): pairs from {−2^19, 2^19−1, −3, −1, 0, 1, 3} with C ≠ −2^19, plus 200,000 random | 0 failures; O − ⌊C·SIG/2^16⌋ = −3…0 |
| `arch/km_complex_mult_signed.yml` (complex multiplier) | `vy tools/km_complex_arch.py [--html docs/designs/km_complex_mult_signed.html]` | 20,625 (a, b, c, d) | 0 failures; −4 < RE error < +4, −8 < IM error ≤ 0 O LSB |

Both scripts also print the largest fan-out (number of cell inputs one net drives) of key nets. With
`--html` they write the block table; the single-multiplier table is filled between the
`ARCH-TABLE` markers of a page that also holds hand-drawn figures, and that page is a repo copy of the
private artifact https://claude.ai/artifact/NkQY1i4XZ6NHpfL5W8mkEr. They take minutes: run them in the background.

**Structural cell files**, or Struct netlists (since 2026-11-27, plan `~/.claude/plans/signed-cmplx-schematic-gen.md`; **the format is defined in
`docs/Struct.md`**, with an example, every entry, every built-in model, the grammar and the error messages):
one YAML per library cell, master in `SIMLIB/dsp/km_signed/`, copy in CarrySave `dsp/km_signed/`. A cell
is a list of `instances` of library cells (`cells:` gives each one's `.sym` and either a built-in `model`
or its own `file`), every pin connected by a bit expression (the syntax above, plus 2-D buses
`D[15:0][23:0]` / `D[8][23:0]`, instance arrays `MX0[7:0]` and the per-instance template `${i}`, e.g.
`D[15:0][${i}+16]`). Read and simulated by `Struct` in `lib/arch_netlist.py`; the same files drive the
schematic generator. Files: `csa16_a3.yml`, `km_coeff_mux3.yml`, `km_cs_mult3.yml`, `km_coeff_mult5.yml`,
`km_coeff_gen5.yml`, `km_cmplx_mult4.yml`.

**Parameters** (since 2026-12-25, `docs/struct_params.md`): a cell file can have `params: {W: 20}` and use `"${W}"`, `"${W-1}"` in its
widths, names and pins, and each instance can give its own value, `params: {W: 24}`. `lib/struct_params.py` writes such a netlist out
with fixed numbers (`out/struct_expanded/`) before any program reads it. An entry that no program knows (e.g. `parms:`) stops the
program, in every netlist. `vy tools/struct_params_check.py` checks it: 0 wrong.

| Command | Checks | Result (2026-11-27) |
|---|---|---|
| `vy tools/km_struct_check.py [--quick]` | each structural cell against the netlists above (CSA16_A3 gates vs model; KM_COEFF_MUX3 selection; KM_COEFF_GEN5 table; KM_COEFF_MULT5 on 200,042 cases; KM_CMPLX_MULT4 with two KM_COEFF_GEN5 on 20,625) | 0 mismatches; about 5 minutes (`--quick`: 3 s) |
| `vy tools/line_doc.py DOC.md PROGRAM.py [--update]` | a line-by-line explanation kept in step with its program (first: `docs/radix16_model.md`): quoted lines, line numbers, a heading per `def`, printed examples; `--update` renumbers |
| `vy tools/cordic_struct_check.py [r16\|bf14] [--loads]` (settings `tools/cordic_struct_check.yaml`) | trial netlists of the Cordic rotation (2026-12-15, in this repo only, not in SimLib): `dsp/cordic/cordic_r16.yml` (two stages; its cells `cordic_angle.yml`, `cordic_rot1.yml`, `cordic_recode.yml`, `cordic_rot2.yml`, `bsel2.yml`, `bsel3.yml`, `bseln2.yml`) against `models/cordic/radix16_model.py`, and `dsp/cordic/cordic_bf14.yml` (14 butterflies, written by `vy tools/cordic_bf_gen.py` from `tools/cordic_bf_gen.yaml`) against `models/cordic/butterfly_model.py`; `--loads`: size and load ratios | both: 0 of 2^20 phases differ (registers as wires), 0 of 3,000 clocked random phases; `--loads`: r16 197 of 3,706 nets between 4.3 and 4.7 (NAND or EXOR into an adder input), bf14 0 of 10,010 |
| `vy tools/cordic24_check.py [--all]` (settings `tools/cordic24_check.yaml`) | the 24-bit generator as drawn, `dsp/ported/tst_cordic4/tst_cordic4.yml` (cell CORDIC_24; before its drawing the trial netlist `dsp/cordic/tst_cordic4.yml`; 2026-12-17) against `models/cordic/radix16b_model.py`; then its spectrum, shortest periods and power beside the built TST_CORDIC3. `--all`: the rotation at all 2^24 phases (minutes, in the background) | 0 of 19,993 clocks differ; `--all`: 0 of 2^24 phases, X and Y before negation 3 to 8388576 of 8388607 (no overflow). Widths, chosen by the designer 2026-12-17 (version C): 24 phase bits, 23 fraction bits and a sign on every bus and adder row, gain row in stage 2 (alternatives: `docs/decisions.md`) |

### 3.4 One-off checks (stage 5), `tools/signed_c/`

Stage 5 settles single design questions that came up while writing the architecture, each with a small script
in `tools/signed_c/`. Each row gives the script, the question, and the cases tried with the result. These scripts
are not part of the regular flow; they are kept so that each decision can be checked again.

| Script | Question | Result |
|---|---|---|
| `neg_coef_invert_x.py` | does x·(−C) = (~x)·C + C hold? | 14,104 cases, 0 failures |
| `serial_cs_carry_width.py` | serial carry-save: 24- or 25-bit carry? | 24: 28,500 failures; 25: 0 |
| `par_sign_fill.py` | parallel: zero fill or sign copies in the shifted entries? | zero fill: 99,521 failures; sign copies: 0 |
| `grow_chain.py`, `grow_chain_nocout.py` | narrow-to-wide chain, carry out kept or dropped? | kept: 0 failures; dropped: 3,464 |
| `complex_mult.py` | first complex check (superseded by `tools/km_complex_arch.py`) | — |
| `coef_range.py` | input range: c, d within ±(2^19 − 1), a, b full range | 2,900 cases, 0 wrapped |
| `quadrants.py` | is the old quadrant rotation still needed? | all 16 (signal, coefficient) quadrant pairs within bounds: no |
| `gen7_check.py` | KM_COEFF_GEN7 (coefficient dither, `docs/designs/signed_coefficient.md` 11): table = k·(COEFF + DCI), DCI = 1 in FRAC of 256 refills, FRAC = 0 equals GEN6 | 6 cases × 256 refills, 0 mismatches; 35 s |
| `rsntr2_run.py N P …` | resonator CMPLX_RSNTR1 vs CMPLX_RSNTR2 (Struct), \|X\| − 262144 at checkpoints | P = 64, N = 6,400: −1417.9 vs +68.6; P = 50.3: −3350.2 vs −52.7; 4 min |
| `mult4_check.py [N]` | KM_CS_MULT4 (24-bit SIG, 28-bit carry-save rows, LDI_RSNTR4's multiplier) and its rows against Python, N random vectors per check (default 2,000) | recorded with the cell, `docs/designs/ldi_resonator.md` "LDI_RSNTR4's datapath" |

### 3.5 DSP blocks (filters)

Digital signal processing (DSP) blocks such as filters have their own YAML format and tools, separate from the
architecture netlists of 3.3. This section gives the commands that simulate a filter's impulse response, plot
its frequency response, generate its schematic, symbol and test bench, and check the iVerilog run against the
Python simulation.

| Command (repo) | Purpose | Output |
|---|---|---|
| `vy dsp_sim.py dsp/filter_3e.yml` (CarrySave) | bit-accurate impulse response of a DSP architecture YAML | `out/<name>_impulse.txt`, `out/<name>_impulse_float.txt` |
| `vy lib/anal_functs.py [-l LOW HIGH] FILE [FILE2]` (CarrySave) | frequency-response plot (blue = first file, green = second); every option, and the tone-fit spectrum of an oscillator, in `docs/procedures/analysis.md` | plot window |
| `vy tools/dsp_schematic.py dsp/filter_3e.yml --dry-run` (SimLib) | placement check, writes nothing | console |
| `vy tools/dsp_schematic.py dsp/filter_3e.yml --out STD/km_lib --testbench --tb-out STD/km_tb_lib` (SimLib, STD written out in full) | schematic, symbol, test bench, VerilogSpecs file | `km_lib/{sch,sym}/<NAME>.*`, `km_tb_lib/…/TST_<NAME>.*` |
| `SIMLIB/tools/plot_filter.sh filter_3e` | after the iVerilog run: bit-exact or DIFFERENT, and the plot | console, plot |
| `vy tools/sfg_draw.py dsp/filter_3e.yml [--check] [--compare ODG]` (CarrySave) | signal-flow-graph figure for a paper from the YAML's `figure:` section; `--check` (required) shows it is the same filter as `operations`; procedure sfg-figures, `docs/procedures/sfg_figures.md` | `out/figures/<name>_sfg.{pdf,svg,png}` |
| `vy tools/sfg_view.py dsp/fltr/fltr5b.yml [--no-open]` (CarrySave), `vy tools/sfg_view_check.py` (its test in Chrome and Firefox; `--all`: the boxes of every circuit), `vy lib/cell_function.py` (the formulas of the basic cells against their models), `vy tools/sfg_cells_check.py` (what the figures assume about multipliers and coefficient tables) | a circuit's drawings in the browser; a click on a wire marks its whole signal, a double-click on a cell opens it; `docs/sfg_view.md` | `out/view/<name>.html` |
| `vy tools/struct_sfg.py dsp/fltr/fltr5b.yml [--view hardware\|block] [--doc]`, `vy tools/struct_sfg.py --all` (block view of every circuit), `vy lib/sfg_rate.py FIGURE` (rating of a figure's layout, `docs/sfg_rate.md`), `vy tools/sfg_edit.py dsp/fltr/fltr5b_sfg_math.yaml` (CarrySave) | signal-flow-graph figure made from a Struct netlist and checked against its simulation; `--doc`: both views, the frequency response or spectrum (from `<netlist>_fft.yaml`, `<netlist>_spectrum.yaml`) and the circuit's document, `docs/figures/<name>_sfg.md`; the mouse editor for its appearance; procedure sfg-figures (`docs/procedures/sfg_figures.md` 2a) |

Options of `dsp_schematic.py`: `--name`, `--groups 1,2` (keep only those register groups), `--layout`.
The DSP YAML format (sections `block`, `coeffs`, `cells`, `registers`, `operations`, `sim`) is in
`docs/procedures/python_sim.md` section 1. **`dsp_schematic.py` reads only this DSP format, not the
architecture netlists of 3.3.**

### 3.6 Library maintenance

These tools change cells already in the library rather than make new ones. They rename a carry-save cell family
with a before/after netlist check, and fix an existing schematic's layout in place, reverting if its Verilog
netlist changes.

`tools/csa_rename.py FAMILY [--apply]` (rename a carry-save cell family, `docs/procedures/csa_naming.md`),
`tools/csa_netlists.py OUT_DIR [--list]` and `tools/csa_compare.py BEFORE AFTER FAMILY…` (before/after
netlist check of a rename).

`vy tools/fix_in_place.py LIB/sch/CELL.sch [--yes] [--dry-run]`: fix an existing cell's or bench's schematic in
place (`docs/procedures/xschem_drawing.md` item 12v): saves the originals, runs the pin phase, compacts the labels, re-places
the blocks with SimLib `tools/place.py`, and reverts if the Verilog netlist changes. Report, renders and
netlists in `docs/sch_review/<CELL>/fix_<stamp>/`; `--dry-run` writes the proposal there only. About 30 s.

Other tools for cells and schematics:
- `vy tools/roundtrip.py CELL [CELL ...]` (or `LIB/sch/CELL.sch`; settings and texts `tools/roundtrip.yaml`; 2026-12-20, plan
  `~/.claude/plans/roundtrip-struct-to-schematic.md`): the round trip schematic -> Verilog (xschem) -> Struct YAML
  (`tools/v2struct.py --draw`) -> new schematic (SimLib `tools/dsp_schematic.py`), checked: Verilog instance lines identical,
  0 design rule faults, same symbol pin order, renders. Writes only `docs/sch_review/<CELL>/roundtrip_<stamp>/` (`report.txt`,
  `orig/`, `new/`, `verilog.diff`, `before.png`, `after.png`). Exit 0 IDENTICAL, 1 DIFFERENT, 2 stopped. About 1.2 s per cell.
- `vy tools/v2struct.py`: converts an xschem Verilog module (`verilogParse/ver_lib/<CELL>.v`) into a structural cell
  file (3.3), so that a cell's model starts from its real connections. `--draw` (2026-12-20, for the round trip, plan
  `~/.claude/plans/roundtrip-struct-to-schematic.md`): sub-cells without a model become black boxes (their symbol's pins,
  `state: True`), 2-D nets keep their names (`KC[15:0][23:0]`), and the file is marked `draw_only: true`: for drawing a
  schematic (SimLib `tools/dsp_schematic.py`), not for simulation.
- `vy tools/make_cmplx_reg2a.py`: one-off (2026-11-27) that made CMPLX_REG2A from a copy of CMPLX_REG1, keeping the
  designer's placement; refuses if the cell exists.
- `tools/sch_review/<cell>_layouts.py` (one per reviewed cell, e.g. `cmplx_rsntr2_layouts.py`, `csa28_a2s1e_layouts.py`,
  `km_coeff_gen7_layouts.py`, `km_coeff_mux4_layouts.py`, `km_cs_mult4_layouts.py`; shared code `layout_common.py`):
  make and score the layout alternatives of `docs/procedures/xschem_drawing.md` item 15 into `docs/sch_review/<CELL>/`.

### 3.7 One cell or bench end to end (stages 6–8), `tools/arch_bench.py`

This is the main working section. `tools/arch_bench.py` takes one structural YAML through stages 6–8 in eight
steps: schematic, Verilog module, connectivity check, test bench, iVerilog simulation and comparison with the
expected values. The section also defines the bench section of a YAML (stimulus, and which recorder lines are
compared) and records every bench with its result. The tools that analyse a working bench follow: the amplitude
of the LDI (lossless discrete integrator) resonator, the load ratio of a cell's nets, and the shortest clock
period with its critical path (`tools/timing_path.py`).

`vy tools/arch_bench.py FILE.yml SCRATCH_DIR [--regen] [--bench-only] [--top] [--random N]` (run from the
CarrySave root) takes one structural YAML (3.3) through eight steps and stops at the first that fails:

1. `SIMLIB/tools/dsp_schematic.py` writes the schematic and symbol (`STD/km_lib`, or `STD/km_tb_lib` for a
   bench) and, for a cell, its bench `TST_<CELL>`. It stops if any of these files exists: existing cells
   are never overwritten.
   The layout it writes is a draft (2026-11-30): it prints "layout review required", the item 15.8 score and any
   guideline broken, and the xschem-drawing procedure (`docs/procedures/xschem_drawing.md` items 13, 15) applies to every
   generated schematic before it is used. The port column is already in the pin phase's form (item 10ii).
2. verilogParse `lib/module_index.py refresh` writes the Verilog modules in `ver_lib`.
3. `tools/arch_vcheck.py` compares every pin bit of the Verilog module with the YAML (connectivity;
   must report 0 differences; also lists nets that are read but not driven).
4. xschem netlists the bench into `~/.xschem/simulations`.
5. verilogParse `gen_verilog_tb.py --ensure-tb` writes the testbench template `TB_<BENCH>.v`.
6. `tools/arch_vectors.py write` writes the stimulus and the expected values (from `Struct` in
   `lib/arch_netlist.py`).
7. verilogParse `makeTB.py` runs iVerilog; `tools/arch_vectors.py compare` compares every recorder file,
   every period, with the expected values.
8. The stimulus and expected values are copied to `SIMLIB/Testbenches/<BENCH>/VerilogSpecs/`.

| Option | Meaning |
|---|---|
| `--regen` | allow step 1 to overwrite the files this script wrote before (only for cells not yet in use) |
| `--bench-only` | the cell exists: write only its bench `TST_<CELL>` |
| `--top` | the YAML is itself a bench (`block: {top: true}`), with its own recorders; nothing named `TST_` is added |
| `--random N` | number of random input vectors (default 1,000) |
| `--keep-sch` | skip step 1: the bench schematic exists and is kept (e.g. its labels were edited by hand); steps 2-8 only (2026-12-01) |

Each step prints its seconds; step 7 prints its start time. The longest so far is TST_CMPLX_FLTR3D,
204 s of iVerilog for 1,625 vectors. A run over a minute goes in the background, watched by
`tools/progress.sh OUTPUT_FILE 240`, one line every 4 minutes (240 s).

**Which bench name** (designer's question, 2026-11-30): a cell's bench is named by `bench: {name: ...}` in the cell's
YAML, else TST_<CELL> (`lib/arch_netlist.py` `bench_name()`). `tools/arch_bench.py` prints it in step 1 ("wrote
…/km_tb_lib/sch/<BENCH>.sch") and on its last line ("<BENCH>: N vectors, …, M mismatches"). Current pairs:
`cmplx_rsntr1.yml` → TST_CMPLX_RSNTR4, `cmplx_rsntr2.yml` → TST_CMPLX_RSNTR5, `km_coeff_gen7.yml` → TST_KM_COEFF_GEN7,
`ldi_rsntr1.yml` → TST_LDI_RSNTR1, `ldi_rsntr2.yml` → TST_LDI_RSNTR2, `ldi_rsntr3.yml` → TST_LDI_RSNTR3, `ldi_rsntr4.yml` → TST_LDI_RSNTR4.
**To list them all:** `vy tools/bench_list.py [TEXT]` (CarrySave root; designer 2026-11-30) lists every bench generated
from a SimLib `dsp/` YAML (cell, top and filter benches; 31 on 2026-11-30): its circuit, YAML, whether its schematic
and verified stimulus exist, the run command (`sim BENCH`) and the check command; a YAML that no longer loads is
marked OUT OF DATE. TEXT filters by bench, circuit or YAML file name (not its folder), e.g.
`vy tools/bench_list.py CMPLX`; `--fzf [TEXT]` chooses interactively with fzf (fuzzy search, preview of the full
entry, Enter prints it); `--help` lists the options. Texts: `tools/bench_list.yaml`.

**Bench section of a YAML** (read by `tools/arch_vectors.py`):
`bench: {name: BENCH, protocol: clocked, init: [PINS], analog: [BUSES], fixed: {PIN: value}, preamble: [{PIN: value}, …], data: [PINS] | run: N}`.
- `name` (optional, 2026-11-29): the bench's name, default `TST_<CELL>`. A changed cell's bench is a new numbered
  bench (`docs/procedures/xschem_drawing.md` item 12i): CMPLX_RSNTR1 after its coefficient registers has `name: TST_CMPLX_RSNTR4`.
  Read by `lib/arch_netlist.py` `bench_name()`, used by `tools/arch_vectors.py`, `tools/arch_bench.py` and
  `SIMLIB/tools/struct_schematic.py` (bench schematic, recorder files `<BENCH>_<k>.dat`).
- `analog` (optional): buses the waveform viewer also draws as a curve of their signed value
  (VerilogSpecs key `AnalogBuses`), e.g. `[XR, XQ]` for the resonator CMPLX_RSNTR1.
  These buses are signed: a recorder word holding one narrower than 24 bits is sign-extended (its unused bits
  copy the top bit, label `4*XR[19],XR[19:0]`), so `DATA_<k>` and the `.dat` files hold the signed value; every
  other bus is padded with the tie-low net Z (`4*Z,X3R[19:0]`) (`lib/arch_netlist.py` `recorder_words()`,
  designer 2026-12-01). The 5 existing benches with `analog` (TST_LDI_RSNTR1/2/3, TST_CMPLX_RSNTR4/5) had their
  recorder labels changed from `4*Z,` in place and were re-run with `--bench-only --keep-sch`: 0 mismatches.
  The viewer's right-click "Show as analog curve (signed)" on a Z-padded bus takes the sign from the bit below
  the padding (verilogParse `wave_view.py` `tie_padding_bits()`, from the bench netlist in `~/.xschem/simulations`).
- **Input timing and changes only** (designer, 2026-12-07): every input changes 0.1·PER after a falling CLK edge
  (vector n of a clocked or combinational bench at (n + 1.1)·PER, P preamble entries included; was (n + 1.5)·PER,
  on the rising edge), and the stimulus has an entry for a pin only when its value changes (was every data and init
  pin every period: 1,024 `INIT 0` entries in TST_FILTER_3F). `tools/arch_vectors.py` `spec()`, `_changes_only()`.
  Verified stimuli written before 2026-12-07 keep the old timing until their bench is regenerated
  (`--bench-only --keep-sch`); TST_FILTER_3F was regenerated on 2026-12-07: 0 mismatches.
- Period 0: the `init` pins are high over the first falling edge, released at 1.1·PER.
- `fixed` inputs are held for the whole run.
- `preamble`: one entry per period, after period 0 (pins not named are 0).
- Then either one `data` vector per period (25 corner pairs + N random), or `run: N` free-running periods, or `segments` (2026-12-27): parts with a sine,
  random values and/or a value that changes only with its update pulse (`docs/Struct.md`, table of `bench`).
- Recorder line L of each `.dat` file is written at the falling edge at (L − 1)·PER (line 1 at time 0).
  A `top` bench compares every line after line 1; a cell's bench `TST_<CELL>` compares only the lines of the
  `data` or `run` periods, lines P + n + 3 for vector n = 0, 1, … (P = number of `preamble` entries;
  `tools/arch_vectors.py` `spec()`), not period 0 or the preamble.

`init` is a short reset only (designer, 2026-11-27): it puts every register in a known state and is not
held. KM_REGS* registers (flip-flop DG_DX_4X2, `STD/diglib28_vl.v`) load their start value
asynchronously as soon as INIT rises; the Python model does the same.

**Benches** (results 2026-11-27 and 2026-11-29; TST_CMPLX_RSNTR4 is the bench of the cell
`SIMLIB/dsp/cmplx/cmplx_rsntr1.yml`, written by step 1, the others are `top` benches, masters `SIMLIB/dsp/tb/*.yml`,
run with `--top`):

| Bench (replaces, unchanged) | Contents | Stimulus | Result |
|---|---|---|---|
| TST_COEFF_MLTPLY2 (TST_COEFF_MLTPLY) | KM_COEFF_GEN6 table + KM_COEFF_MULT5; SIG = a 24-bit ramp, RG_[23:4] (KM_REGS24 + CLA24 adding IN = 65536 per period); recorder OUT_BUS24F → `TST_COEFF_MLTPLY2_O.dat` | INIT in period 0; COEF = 314572 (0.6 in Q1.19); run 300 | 1,159 pin bits (1,158 before GEN's UPD output went to net UPD, 2026-11-29), 0 differences; 301 periods, 0 mismatches |
| TST_LDI_RSNTR1 (new, 2026-11-30) | DUT LDI_RSNTR1 (`SIMLIB/dsp/cmplx/ldi_rsntr1.yml`): the LDI resonator of `Figs/LDI_Resonator1.pdf`, both coefficients k = K/2^19 > 0 from one KM_COEFF_GEN6 table; the loop's inversion by feeding MLT1 R1's QN (~v1 = −v1 − 1), so R2 holds w = −v2: w ← w + ⌊(K·(~v1)/2^16 − e)/8⌋, v1 ← v1 + ⌊(K·w/2^16 − e)/8⌋, where e = 0…3 is KM_CS_MULT3's truncation (its O = C·SIG/2^16 − (0…3); output Y = O[22:3]); the plain ⌊K·x/2^19⌋ differs by 1 LSB from the 4th period after INIT on; full rate, two KM_CS_MULT3 + CSA24_A3 + CLA24 in cascade; outputs O0_ = v1, O1_ = w and start values O0_ST, O1_ST (section 1 pin names; were V1, W, V10, W0 until 2026-11-30, regenerated with `--regen`); recorders `TST_LDI_RSNTR1_0.dat` (O0_), `_1.dat` (O1_); layout alt3 of `docs/sch_review/LDI_RSNTR1/` (item 15.8 score 102.2 after the rename (103.0 before), `tools/sch_review/ldi_rsntr1_layouts.py`) | as TST_CMPLX_RSNTR4: INITK in period 0, INIT in period 17; KCOEF = 51451 = round(2·sin(π/64)·2^19) (64 periods per cycle), O0_ST = 262144, O1_ST = 0; run 300 | 1,937 pin bits, 0 differences; 300 periods, 0 mismatches; v1 rises through 0 every 64 periods; max \|v1\| 262162, max \|w\| 262477 in these 300 periods. **The amplitude never changes for this example** (`tools/ldi_amplitude.py`, below): the state returns exactly to (262144, 0) after 4,746,834 periods, so the sequence repeats forever; over it √Q (amplitude, below) stays within 261,770.0…262,665.8, −0.14 %…+0.20 % of 262,144, from rounding only, with no growth or decay |
| TST_LDI_RSNTR2 (new, 2026-11-30) | DUT LDI_RSNTR2 (`SIMLIB/dsp/cmplx/ldi_rsntr2.yml`): LDI_RSNTR1's loop unchanged, plus outputs XR, XQ in exact quadrature and of equal amplitude (designer, 2026-11-30). O0_ and O1_ load on the same edge, so they hold v1[n+1] and w[n]: O1_ leads O0_ by 90° − θ/2 = 87.1875° (θ = 2·asin(k/2) = 5.625° per period, k = 51451/2^19 = 0.098135; DFT at θ over 2,560 periods of `Struct`). XR = z = (O1_ + WS[22:3])/2 = w − (k/2)·v1 (WS = w's next value, from CPA1; adder ADDZ, a CLA24, register R3) is exactly in quadrature with v1, amplitude c·A, c = cos(θ/2) = √(1 − k²/4) = 0.998795; XQ = c·v1 (coefficient register LC + KM_COEFF_GEN6 table GENC + KM_CS_MULT3 MLT3 + CLA24 CPA3, register R4) gives equal amplitude; XR² + XQ² = Q, the invariant of `tools/ldi_amplitude.py`. XR, XQ are one period behind O0_. The cheaper version (no LC, GENC, MLT3, CPA3; XQ = O0_ delayed) has XQ 1/c = 1.0012 times XR's amplitude (+0.12 %). Recorders `TST_LDI_RSNTR2_0.dat` … `_3.dat` (O0_, O1_, XR, XQ); layout alt2 of `docs/sch_review/LDI_RSNTR2/` (`tools/sch_review/ldi_rsntr2_layouts.py`: item 15.8 score 112.0 of 120, aspect 1.46; the generated layout 102.7 with aspect 1.37 broke guideline 1) | as TST_LDI_RSNTR1, plus CCOEF = 523656 = round(√(1 − (51451/2^20)²)·2^19) | 3,175 pin bits, 0 differences; 300 periods, 4 recorder words, 0 mismatches (21 s for all 8 steps). `Struct`, 2,560 periods: XQ lags XR by 90.00001°; \|XR\|/\|XQ\| = 1.0000088 (amplitudes from the DFT at θ) |
| TST_LDI_RSNTR3 (new, 2026-11-30) | DUT LDI_RSNTR3 (`SIMLIB/dsp/cmplx/ldi_rsntr3.yml`): LDI_RSNTR2 buffered to load ratio ≤ 4 (`tools/load_ratio.py`, below): ADDZ's unused bit 23 tied low (A[23], B[23] = Z); BUFW[20:0] (BUF2_1X1) between WS[23:3] and ADDZ's A inputs (WS ratio 7.00 → 4.00, WS[23] 8.00 → 1.00); BUFO (BUF4_1X1) between O1_[19] and ADDZ B[22:21] (5.83 → 2.16); every buffer stage ≤ 4.00. Recorders `TST_LDI_RSNTR3_0.dat` … `_3.dat` (O0_, O1_, XR, XQ); layout alt2 of `docs/sch_review/LDI_RSNTR3/` (`tools/sch_review/ldi_rsntr3_layouts.py`: item 15.8 score 110.5 of 120, aspect 1.44; the generated layout 96.6, aspect 1.25, broke guideline 1) | as TST_LDI_RSNTR2 | 3,219 pin bits, 0 differences; 300 periods, 4 recorder words, 0 mismatches. Outputs bit-identical to LDI_RSNTR2: `Struct`, 2,579 periods, O0_, O1_, XR, XQ identical; `TST_LDI_RSNTR3.expected.yml` equals TST_LDI_RSNTR2's but for the names |
| TST_LDI_RSNTR4 (new, 2026-12-03) | DUT LDI_RSNTR4 (`SIMLIB/dsp/cmplx/ldi_rsntr4.yml`): the 24-bit loop chosen in `docs/designs/ldi_resonator.md` ("LDI_RSNTR4's datapath", g = 4): R1, R2, R3, R4 KM_REGS24; MLT1-3 KM_CS_MULT4 (24-bit SIG, 28-bit carry-save pair at scale 2^4); ADD1, ADD2 CSA28_A3 adding the state as `{state, 4{Z}}`; the 28-bit carry-propagate adders CPA1-3 are CLA32 with A[31:28] = B[31:28] = 0 (no CLA28 exists; those bits neither generate nor propagate, so only S[28] can switch, unused); R1, R2 load VS[27:4], WS[27:4]; XQ = CVS[26:3]; XR = ZS[24:1] = ⌊(w_next + w)/2⌋ from ADDZ, a CLA32 adding the two 24-bit values sign-extended to 25 bits (a CLA24 on the halved values would need CI = W2[0]·W[0], and `Struct` has no AND2 model). Load ratio (`tools/load_ratio.py`, all 1,561 top-level nets of the unbuffered cell): CPA1's WS[27:4] (INV2_1X1, 0.92 fF) drove R2, ADDZ A and MLT2 SIG, ratio 7.0 / 9.0 / 11.0 (bits 4-11 / 12-26 / 27); buffered as WS → BUFW[22:0] (BUF4_1X1) / BUFS (BUF6_1X1, bit 27) → WB → MLT2, ADDZ, R2 on WS: WS 2.00, WB ≤ 4.00 (WB[27] 3.33); LDI_RSNTR3's buffer on ADDZ only would leave 6.0 (MLT2 SIG[22:8] alone is 3.66 fF). Left over 4: tie nets, UPD_K, UPD_C (39.3, the KM_COEFF_GEN6 issue below; fixed 2026-12-03: 3.0). Layout alt5 of `docs/sch_review/LDI_RSNTR4/v2/` (`tools/sch_review/ldi_rsntr4_layouts.py`: item 15.8 score 110.2 of 120, aspect 1.73; the generated layout 102.0, aspect 1.37, broke guideline 1; kept alternatives alt2 107.1, alt25 106.1, alt4 99.8; netlists identical) | as TST_LDI_RSNTR3 at the same k = 51451/2^19: KCOEF = round(k·2^20) = 102902, CCOEF = round(√(1 − k²/4)·2^19) = 523656, O0_ST = 262144·16 = 4194304, O1_ST = 0 | 3,459 pin bits (43 instances), 0 differences; 300 periods, 4 recorder words, 0 mismatches. `Struct` = `models/ldi_resonator/ldi_rsntr4_model.py` v2g(g = 4) in 3,000 periods, 0 differences (`models/ldi_resonator/check_ldi_rsntr4.py`) |
| TST_LDI_RSNTR6 (new, 2026-12-27) | DUT LDI_RSNTR6 (`SIMLIB/dsp/ldi/ldi_rsntr6.yml`): the resonator whose k can change while it runs (table KM_COEFF_GEN5, replaced all at once); recorders `TST_LDI_RSNTR6_0.dat` … `_2.dat` (XFB, XE, XS); layout alt10, checks, loads and timing in `docs/sch_review/LDI_RSNTR6/check.md` | INITK, INIT in period 0, UPD in period 1, INIT to period 3; 300 periods of a sine, then 1,000 random with a new k every 16 (`segments`) | 3,052 pin bits, 0 differences; 1,300 periods, 3 recorder words, 0 mismatches |
| TST_LDI_CORR (new, 2026-12-27) | DUT LDI_CORR (`SIMLIB/dsp/ldi/ldi_corr.yml`): the correlator of the adaptive resonator; recorders `TST_LDI_CORR_0.dat` (ACCH), `_1.dat` (MEAN); layout alt14, checks, loads and timing in `docs/sch_review/LDI_CORR/check.md` | INIT in periods 0 and 1, CNT 15 then counting 0 to 15 (`count`); 1,600 periods: sines, random from very small to full range, largest sums | 989 pin bits, 0 differences; 1,600 periods, 2 recorder words, 0 mismatches |
| TST_LDI_UPDT (new, 2026-12-27) | DUT LDI_UPDT (`SIMLIB/dsp/ldi/ldi_updt.yml`): the update of k of the adaptive resonator; recorders `TST_LDI_UPDT_0.dat` (KCOEF), `_1.dat` (UPD); layout alt12, checks, loads and timing in `docs/sch_review/LDI_UPDT/check.md` | INIT in periods 0 and 1; CNT counting, ACCH new in period 1 of each 16 (`hold`), all three values of MU; 13,440 periods that reach every limit | 2,747 pin bits, 0 differences; 13,440 periods, 2 recorder words, 0 mismatches |
| TST_LDI_ADAPT1 (new, 2026-12-27) | DUT LDI_ADAPT1 (`SIMLIB/dsp/ldi/ldi_adapt1.yml`): the complete adaptive resonator, k follows the input tone; recorders `TST_LDI_ADAPT1_0.dat` … `_3.dat` (XFB, XE, XS, KCOEF); layout alt5, checks, loads and timing in `docs/sch_review/LDI_ADAPT1/check.md` | INITK in period 0, INIT in periods 0 to 4; a tone at 0.0156, then 0.03 cycles per period, then a tenth of the amplitude with MU = 2^-12; 2,400 periods | 372 pin bits, 0 differences; 2,400 periods, 4 recorder words, 0 mismatches; 946.3 ps |
| TST_LDI_ADAPT2 (new, 2026-12-28) | DUT LDI_ADAPT2 (`SIMLIB/dsp/ldi/ldi_adapt2.yml`): two adaptive resonators with one shared error, each finds one of two tones; recorders `TST_LDI_ADAPT2_0.dat` … `_7.dat` (XFB1, XFB2, XE, XS1, XS2, K1, K2, GO); layout alt1, checks and loads in `docs/sch_review/LDI_ADAPT2/check.md` | INITK in period 0, INIT in periods 0 to 4; tones at 0.025 and 0.05 cycles per period, 0.35 each; resonator 2 adapts from period 4,110 on; 5,400 periods (399 s) | 1,126 pin bits, 0 differences; 5,400 periods, 8 recorder words, 0 mismatches |
| TST_CMPLX_RSNTR5 (new, 2026-11-30) | DUT CMPLX_RSNTR2 (`SIMLIB/dsp/cmplx/cmplx_rsntr2.yml`): CMPLX_RSNTR1 with two KM_COEFF_GEN7 (coefficient dither, `docs/designs/signed_coefficient.md` 11); recorders `TST_CMPLX_RSNTR5_0.dat` (XR), `_1.dat` (XQ) | as TST_CMPLX_RSNTR4, plus RFRAC = 105, QFRAC = 54 | 1,848 pin bits, 0 differences; 300 periods, 0 mismatches; \|X\| 262144 → 262129 (−15 LSB, line 20 → 320) |
| TST_FILTER_3F (new, 2026-12-06) | DUT FILTER_3F (`SIMLIB/dsp/filters/filter_3f.yml`): FILTER_3E with each k = c/2 by a KM_CS_MULT4 (4 multipliers, one KM_COEFF_GEN6 table), 28-bit sums; `docs/designs/filter_3e.md` section FILTER_3F; layout alt33 of `docs/sch_review/FILTER_3F/run2/` (`tools/sch_review/filter_3f_layouts.py`: item 15.8 score 103.9, aspect 1.78; alt41 112.4 splits each register's chain over two rows) | INITK in period 0, INIT in period 17; COEFF = 262144 (c = 1/2); 1,005 X vectors (corner and random) | 4,746 pin bits, 0 differences; 1,005 vectors, 0 mismatches |
| TST_KM_COEFF_GEN7 (new, 2026-11-30) | DUT KM_COEFF_GEN7 (`SIMLIB/dsp/cmplx/km_coeff_gen7.yml`) | INIT in period 0, then random COEFF, FRAC each period | 1,091 pin bits, 0 differences; 1,025 vectors, 17 recorder words (UPD, C[0..15]), 0 mismatches |
| TST_CMPLX_RSNTR4 (TST_CMPLX_RSNTR1) | DUT CMPLX_RSNTR1 as changed by the designer 2026-11-29: coefficient registers LR, LQ (KM_LRG20, 20 LER_4X2; load RCOEF, QCOEF while INITK is high and on each UPD of KM_COEFF_GEN6) feed GENR, GENQ; recorders OUT_BUS24F → `TST_CMPLX_RSNTR4_0.dat` (XR), `_1.dat` (XQ); layout as TST_CMPLX_RSNTR2 | as TST_CMPLX_RSNTR1 | `vy tools/arch_bench.py SIMLIB/dsp/cmplx/cmplx_rsntr1.yml SCRATCH --bench-only`: 1,832 pin bits, 0 differences; 300 periods, 0 mismatches (19 s); the expected values equal TST_CMPLX_RSNTR1's in all 300 periods |
| TST_CMPLX_RSNTR1 (TST_CMPLX_MLTPLY2), **retired 2026-12-03** (its schematic had become TST_CMPLX_RSNTR4's circuit; files removed, in git history) | DUT CMPLX_RSNTR1 (complex resonator X ← X·(c + jd)/2^19: two KM_COEFF_GEN6, CMPLX_REG3 fed back, start value XR0 + jXQ0 loaded by INIT) and two recorders OUT_BUS20F → `TST_CMPLX_RSNTR1_0.dat` (XR), `_1.dat` (XQ); no phase accumulator | INITK in period 0; INIT in period 17 only, once the tables are complete (from period 16; option (c), designer 2026-11-27); c = RCOEF = 521763, d = QCOEF = 51389 (e^(j2π/64) in Q1.19); XR0 = 262144, XQ0 = 0; run 300 | 0 mismatches in the 300 run periods, lines 20–319 of each 320-line `.dat` (P = 17 preamble entries: lines 17 + n + 3, n = 0…299); lines 1–19 (time 0, the table-building periods, the INIT load) are not compared. superseded by TST_CMPLX_RSNTR4 (the YAML now describes the changed cell) |
| TST_CMPLX_FLTR3C (TST_CMPLX_FLTR3A) | CMPLX_FLTR3; recorders OUT_BUS20F for X0R…X3Q and RL → `TST_CMPLX_FLTR3C_*.dat` (X3 recorded; TST_CMPLX_FLTR3A recorded X2 twice); phase accumulator and KM_SCRMBLR as in TST_CMPLX_FLTR3A | INIT and INITK in period 0; XR = XQ = 0 for 18 periods; c = 314572 (0.6), d = −262144 (−0.5); RG0 = 4096; 25 corner + 1,000 random (XR, XQ) | 734 pin bits, 0 differences; 1,044 periods, 0 mismatches |

**LDI_RSNTR1 amplitude over its whole orbit** (designer, 2026-11-30): `vy tools/ldi_amplitude.py [--cell CELL.yml]
[--check N] [--max M]` (CarrySave root; about 4 minutes). Reads the cell YAML (default `SIMLIB/dsp/cmplx/ldi_rsntr1.yml`:
KCOEF, O0_ST, O1_ST from its `bench: fixed`) and `SIMLIB/dsp/km_signed/km_cs_mult3.yml`; writes the console only;
texts and default paths in `tools/ldi_amplitude.yaml`.
- Step 1: a fast map, which takes each product P(x) = S + C of KM_CS_MULT3 from `Struct` once per input value, is
  compared with `Struct` of the whole cell for N periods after INIT (default 3,000); it must report 0 differences.
- Step 2: the map runs from the start state until the state (v1, w) returns to it. Each update adds a function of the
  other state only, so the map is one-to-one on the finite set of 20-bit states and the sequence is a closed cycle:
  the range found over one cycle holds forever.
- Amplitude: √Q, Q = v1² + w² − k·v1·w, k = K/2^19 (KCOEF = 51451: k = 0.098135), which the exact (unrounded) LDI map
  keeps constant (substitute w′ = w − k·v1, v1′ = v1 + k·w′).
- Result (2026-11-30, KCOEF = 51451, O0_ST = 262144, O1_ST = 0): step 1, 3,000 periods, 0 differences; step 2, back to
  the start after 4,746,834 periods (about 74,000 cycles of 64.00 periods); max \|v1\| 262,976, max \|w\| 262,975;
  √Q 261,770.0…262,665.8 = −0.14 %…+0.20 % of 262,144. The plain ⌊K·x/2^19⌋ recurrence closes after 3,834,958
  periods with √Q 261,859.9…262,254.7. Not covered: other start values and other KCOEF.

**Load ratio of a cell's nets** (2026-11-30): `vy tools/load_ratio.py [--netlist FILE.spice] [--nets 'O0_[19:0]' …]`
(CarrySave root; settings and texts in `tools/load_ratio.yaml`; a few seconds). Load ratio = load capacitance / input
capacitance of the stage driving the net (global rule: at most 4). From the cell's xschem SPICE netlist (`xschem -q -x -n
-s -o DIR CELL.sch`): the load is the gate area W·L·m of every MOS gate the net reaches through the hierarchy; the
driver is the gate area of the MOS whose drain or source is on the net, found through the `*.opin` pins; MOS drains or
sources on the net outside the driver (pass gates) are counted separately. Scale: 0.01695 fF per unit of W·L·m (F1 =
J1 = 1) from INV2_1X1 (0.9155 fF, 54 units, SimLib `PowerConfig/_cell_capacitances.yml`), reproducing INV4_1X1 and
INV8_1X1 to 0.0 %. Wiring is not extracted: the "+wiring" column adds the SimLib placeholder 3.0 fF per net. The SimLib
power table cannot give this: it gives every bus bit 0.547 + 3.0 fF whatever it drives.
Result for LDI_RSNTR2 (2026-11-30), gates only: O0_ 1.58 (bit 19: 2.49), O0N 1.50; over 4: WS[22:3] 7.00, WS[23] 8.00,
WS[2:1] 4.00 (CPA1's sum output, an INV2_1X1 of 0.92 fF, now also drives ADDZ's CLA24 A inputs, 3.66 fF each; 3.00 in
LDI_RSNTR1) and O1_[19] 5.83 (the sign bit into ADD1 C[23:22] and ADDZ B[23:21]); no pass gates on these nets.
Fixed in LDI_RSNTR3 (row above): all its nets ≤ 4.00 with gates only. The sweep of all 1,447 top-level nets of LDI_RSNTR2
also found UPD_K and UPD_C at 39.3: the UPD output of KM_COEFF_GEN6 (an INV4_1X1 in its KM_DVDR4, 1.83 fF) drives 70.19 fF
inside GEN6 (the table registers' load enables) plus the coefficient register's LD 1.83 fF; a KM_COEFF_GEN6 issue, shared
by every cell that uses it. **Fixed 2026-12-03** (designer, in place): KM_COEFF_GEN6's INIT buffered by BUFI_[0:1] (2 BUF20_1X1), KM_RG24 and KM_RG20 buffer INIT (BUF20_1X1), and every RG_3X1 buffers R (BUF4_1X1) to its two latches: UPD 5.49 fF / 1.83 fF = 3.0 (KM_RG24 RG0's INIT + KM_RG20 CLK + the parent's KM_LRG20 LD); GEN6 INITB 2.2, KM_RG24 INITB 2.4, KM_RG20 INITB 2.0, RG_3X1 RB 1.56 (review `docs/sch_review/KM_COEFF_GEN6/check.md`). The 13 benches containing these cells were re-run: 0 mismatches (TST_KM_COEFF_GEN6's bench schematic regenerated, it now records UPD too: 17 words; `km_coeff_gen3.yml`'s clock buffers renamed BUF[27:24] as drawn); TST_LDI_RSNTR4 timing unchanged. TST_CMPLX_RSNTR1 retired (a duplicate of TST_CMPLX_RSNTR4). Tie nets (TI_LO: Z, KC[0], CC[0], C1[0], C2[0]) never switch and are not counted.

**Shortest clock period and critical path of LDI_RSNTR3** (2026-12-01; Verilog cell delays of
`STD/TECH_DIG.inc`, fixed per cell, no load dependence, no setup/hold check; not characterized timing):
- PER sweep: the verified stimulus `SIMLIB/Testbenches/TST_LDI_RSNTR3/VerilogSpecs/TST_LDI_RSNTR3.yml` copied to a
  scratch folder with only `PER` changed, run with `VERILOG_SPECS_DIR=<folder>/ vy makeTB.py TST_LDI_RSNTR3`
  (verilogParse folder, about 5 s) and compared (3.8 step 4). Wrong recorder words of 1,200 (300 periods × 4):
  0 at PER 2500, 1000, 700, 690, 675, 660 ps; 433 at 650; 1,060 at 600; 1,189 at 500; 1,196 at 400, 300, 250. Shortest
  passing period 660 ps (1.52 GHz). Below it vector 0 is right and every later period wrong: the loop's result is
  not ready at the next edge.
- Path (`vy tools/timing_path.py TST_LDI_RSNTR3`, below; PER = 2500 run, ps after the bench's falling CLK edge,
  period 240): R1's QN (~v1; the registers' CLK arrives 35.5 after the bench edge, outputs at 35.5) → MLT1
  (KM_CS_MULT3, K·(~v1)) 210.3 → ADD1 (CSA24_A3) 236.3 → CPA1 (CLA24, new w = WS) 379.3 → MLT2 (KM_CS_MULT3, K·WS; WS
  drives its table-mux selects) 527.6 → ADD2 (CSA24_A3) 551.6 → CPA2 (CLA24, new v1) 705.6 → R1 D[17]. Estimate
  705.6 − 35.5 = 670.1 ps. Cause: the LDI update uses the new w for v1 in the same period (two multiply-adds in
  series, 3.7 TST_LDI_RSNTR1 row). (Corrected 2026-12-01: an earlier version of this note started the path at R2.)
- Why it passes at 660 ps, below 670.1: the `x` (unknown) values. The table multiplexer DG_MX_4X1 is four tri-state
  drivers on one node; while its selects switch, the node floats (`z`) and the XORs after it give `x`. The flip-flop
  model iVerilog uses, `verilogParse/ver_lib/DG_DX_4X2.v` (ver_lib is searched before lib/diglib28_vl.v), loads only
  `if (STATE != D)`: with D = `x` the register KEEPS its old value. At 660 ps some registers see `x` at their capture
  edge and keep an old value that happens to be right; 670.1 ps is the period at which every register input has its
  real value.

**Critical timing path of any bench: `tools/timing_path.py`** (2026-12-01; plan
`~/.claude/plans/timing-path-a-from-simulation.md`; plans (B) static and (C) characterized timing are for later):
`vy tools/timing_path.py BENCH [--sweep] [--periods N0:N1] [--top DUT] [--vcd FILE] [--out FILE]` (CarrySave root;
5–10 s; with `--sweep` about 1 minute). Reads the bench's last iVerilog dump `~/.xschem/simulations/<bench>_tb.vcd`
(run the bench first at its verified PER) and writes `out/timing/BENCH.md` (not in git). How it works:
- Cell types from the bench's compiled source `~/.xschem/simulations/<BENCH>_tb.v`; cell models (pin directions)
  in iVerilog's own order from `~/.xschem/simulations/in_files` (listed files, `-y` folders, `-l` files; e.g. the
  recorder `std28_lib/OUT_BUS24.v`, a link). Registers = models with an `always @(negedge|posedge …)` block or
  `circuit = "sync"`; endpoints = their D/T/J/K inputs and the recorders' BS inputs, anywhere in the bench, so a
  combinational cell's bench (inputs at mid-period, recorders at the falling edge) is timed too.
- Arrival at a flip-flop D: the last change of its real (0/1) value, ignoring `x`/`z`; needed period = arrival −
  that flip-flop's capture-clock arrival, for a path launched by the falling edge; 2 × (launch offset + path − capture
  offset) for one launched by the rising edge at mid-period (e.g. from a coefficient-table register).
- The worst path is walked back cell by cell by simulation events (a tri-state node's active driver included); the
  report gives it block by block and cell by cell, the next 5 endpoints, and the `x` hazard.
- `--sweep`: bisects PER on a scratch copy of the verified stimulus (`out/timing/scratch/<BENCH>_sweep/`), then reruns
  the original PER; never writes SimLib's stimulus or the run folder.

| Bench (DUT) | Estimate | Worst path | Sweep (passes / fails) |
|---|---|---|---|
| TST_LDI_RSNTR3 (LDI_RSNTR3) | 670.1 ps, full period | R1 ~v1 → MLT1 → ADD1 → CPA1 → MLT2 → ADD2 → CPA2 → R1 D[17] | 660 / 650 ps (433 of 1,200 words); below 670.1 only by `x` luck |
| TST_LDI_RSNTR4 (LDI_RSNTR4) | 716.6 ps, full period (+46.5 ps on LDI_RSNTR3) | R1 ~v1 → MLT1 (KM_CS_MULT4) 187.0 → ADD1 (CSA28_A3) 24.0 → CPA1 (CLA32) 154.0 → BUFW (BUF4_1X1) 11.4 → MLT2 143.7 → ADD2 24.0 → CPA2 172.4 → R1 D[18] | 720 / 710 ps (1,069 of 1,200 words); agrees with the estimate: the last `x` on a register input (DG_MX_4X1 tri-state nodes floating while selects switch) ends at 733.2 − 36.9 = 696.3 ps, before 716.6 |
| TST_CMPLX_RSNTR5 (CMPLX_RSNTR2) | 512.6 ps, half period: 2 × (56.4 + 253.6 − 53.7) | GENR table register (rising edge) → MULT_AC mux, CSAs → CPAR → REGR D[9] | 520 / 510 ps (142 of 600 words) |
| TST_FILTER_3F (FILTER_3F) | 758.3 ps, half period | bench input X (applied at mid-period) → MLTX (KM_CS_MULT4) 189 → ADD1A, ADD1B, ADD1C 3 × 26 → CPA1 (CLA32) 149 → R1_ D[14] | 800 / 790 ps (256 of 1,005 words); measured with inputs at mid-period, before the 2026-12-07 timing (inputs at (n + 1.1)·PER): not re-measured |
| TST_KM_CS_MULT3 (KM_CS_MULT3, combinational) | 389.1 ps, half period: 2 × 194.6 | bench input SIG (applied at (n + 1.5)·PER) → COEFFMUX select buffer, decoder, 2 mux levels → CSA0 → CSA1 → CSA2 → CSA3 → recorder BS24_1 (C[23]) | 390 / 380 ps (171 of 2,050 words) |

Every cell step on the LDI_RSNTR3 path equals its `STD/TECH_DIG.inc` define (EXOR3 24.0, AB_AC_BC 26.0, MX_4X1 18.5,
BUF4 11.4, BUF20 18.2, AND2_2 11.5, OR2_2 11.8, NAB_C2 18.7, INV2_R/F 4.13/5.05 ps; FADDR_3X2 has no delay).
`tools/vcd_pin.py VCD CLKPATH PERIOD WIRE…` prints chosen wires' changes in one period.

Resonator drift (iVerilog, `~/.xschem/simulations/TST_CMPLX_RSNTR1_0.dat` (XR) and `_1.dat` (XQ), run of 2026-11-27 21:37):
- The rotation is 5.62° per period (360°/64 = 5.625°).
- |X| = √(XR² + XQ²) falls from 262144 at line 20 (the first compared) to 262068.3 at line 319 (the last):
  −76 LSB in 299 periods (−0.029 %).
- Of that, 262144 × (1 − 0.99999918^299) ≈ 64 LSB comes from |c + jd| = 0.99999918 (just below 1).
- The other ≈ 12 LSB comes from truncating each product to Y = O[22:3].

Recorders: OUT_BUS24F and OUT_BUS20F (`STD/km_lib/sym/`) are OUT_BUS24 and OUT_BUS20 with the file name
as the instance property FILENAME (each recorder writes hex at every falling edge of CLK). QD_BUS20 cannot be
used with a bus: its Verilog model has one port per bit.

### 3.8 Seeing a bench work in run_sim_ui

Once `tools/arch_bench.py` has checked a bench, run_sim_ui (SimLib's main simulation window) shows its
waveforms. This section says how to start it, why the stimulus must not be edited, and how to change the clock
period PER safely. It lists what each bench's waveforms should look like and how to compare a run with the
expected values from the command line, and ends with a known weakness of the resonator benches' reset.

`tools/arch_bench.py` (3.7) has already simulated and checked the bench; this is only to look at it.

1. `vy run_sim_ui.py TST_CMPLX_RSNTR4` in the SimLib folder (on the designer's computers `sim TST_CMPLX_RSNTR4` does both). Give the bench
   name only; `X.sch` is also accepted since 2026-11-27 (before that it made a folder `X.sch` with an empty
   stimulus). run_sim_ui finds every file from its own location (`_SCRIPT_DIR`, `run_sim_ui.py` line 31), not
   from the current directory: `vy SIMLIB/run_sim_ui.py BENCH` (full path) works from anywhere; `vy run_sim_ui.py`
   needs the current directory to be SimLib only because the script name is relative.
2. **Do not edit the inputs.** The stimulus is `SIMLIB/Testbenches/<BENCH>/VerilogSpecs/<BENCH>.yml`, written
   by step 8 (3.7), and is copied to the run folder `~/IC_Design/Testbenches/NgSpice/<BENCH>/VerilogSpecs/`
   when that has none. If the run folder's copy is edited, run_sim_ui uses the edit, prints a WARNING with
   the `cp` command that restores the verified one, and leaves SimLib's copy alone (a bench with a
   `<BENCH>.expected.yml` beside it is verified).
   **Changing PER** (Edit Input Signals, field `PER: … ps (Verilog Time Units)`; the bench's `` `timescale `` is
   1 ps) changes only the time scale: the expected values are per period, so the compare of step 4 still
   applies. Until 2026-12-01 Save deleted every time entry that set only "reset" ports (INIT): on TST_LDI_RSNTR3
   at PER = 250 it deleted 317 of 319 entries, among them the period-17 INIT pulse that loads O0_ST, O1_ST, and
   all 1,200 recorder words came out wrong. Fixed in verilogParse `gen_verilog_tb.py` `on_save()`: only the entry
   at the old ResetRelease time is replaced, and Save is refused, with the entries listed, if any time entry not
   edited in the dialog would disappear (`_lost_time_entries()`). After any edit, check the run with step 4.
3. Run iVerilog and select the output buses in the Nodes table. What each bench should show:

| Bench | Expected waveforms |
|---|---|
| TST_CMPLX_RSNTR4 | XR 0 until the INIT edge at 18·PER, then XR, XQ a cosine and sine of amplitude 262144 (0x40000), 64 periods per cycle (5.625° per period), drawn as curves (`analog`) |
| TST_CMPLX_RSNTR5 (coefficient dither) | DUT CMPLX_RSNTR2 (`SIMLIB/dsp/cmplx/cmplx_rsntr2.yml`): as TST_CMPLX_RSNTR4, with RFRAC = 105, QFRAC = 54 (c + jd = e^(j2π/64) to 28 bits). \|X\| = √(XR² + XQ²) 262144 at line 20 → 262129 at line 320 of `TST_CMPLX_RSNTR5_0.dat`/`_1.dat` (−15 LSB; TST_CMPLX_RSNTR4 without dither −76 LSB). The long-run benefit (6,400 periods: −1417.9 → +68.6 LSB) is shown by `tools/signed_c/rsntr2_run.py`, not by this 300-period bench |
| TST_LDI_RSNTR1 | O0_, O1_ 0 until the INIT edge at 18·PER, then O0_ (= v1) a cosine starting at 262144 and O1_ (= w = −v2) a sine of about the same amplitude, 64 periods per cycle, drawn as curves (`analog`); the amplitude never grows or decays (3.7, `tools/ldi_amplitude.py`) |
| TST_LDI_RSNTR2 | O0_, O1_ as TST_LDI_RSNTR1; XR, XQ 0 until one period after the INIT edge, then XR (= z, a sine) and XQ (= c·v1, a cosine) of equal amplitude, exactly 90° apart (XQ lags XR), each about 0.12 % below O0_'s amplitude (c = 0.998795); all four drawn as curves (`analog`) |
| TST_LDI_RSNTR3 | as TST_LDI_RSNTR2 (the same values) |
| TST_LDI_RSNTR4 | as TST_LDI_RSNTR2, 16 times larger (24-bit outputs, 4 bits below LDI_RSNTR3's output unit): O0_ a cosine starting at 4194304 |
| TST_COEFF_MLTPLY2 | the 24-bit ramp SIG times 0.6 (COEF = 314572 in Q1.19) |
| TST_CMPLX_FLTR3C | X0…X3 of the filter for the corner and random (XR, XQ) inputs |

4. To check a run against the expected values rather than by eye:
   `vy tools/arch_vectors.py compare SIMLIB/dsp/tb/<bench>.yml SIMLIB/Testbenches/<BENCH>/VerilogSpecs` (run from the CarrySave root)
   (the recorders write `~/.xschem/simulations/<BENCH>_*.dat`); it reports mismatches per recorder and period.
   For a cell's bench (not a `top` bench) give the cell's YAML, e.g. TST_CMPLX_RSNTR5:
   `vy tools/arch_vectors.py compare SIMLIB/dsp/cmplx/cmplx_rsntr2.yml SIMLIB/Testbenches/TST_CMPLX_RSNTR5/VerilogSpecs`.

### 3.9 From iVerilog to Struct: `tools/port_bench.py`

The flow of 3.7 goes from a YAML to a schematic. This section is the other direction (designer, 2026-12-14: "one of
our most important processes"): a circuit drawn by hand and simulated in iVerilog first (SimLib run_sim_ui) is ported to
the architectural simulation `Struct`, with iVerilog as the reference. Plan `~/.claude/plans/port-bench-iverilog-to-struct.md`.

`vy tools/port_bench.py BENCH [--spec FILE] [--vcd FILE] [--no-compare] [--no-check] [--if-current]` (CarrySave root; seconds;
settings and texts in `tools/port_bench.yaml`). Run the bench in iVerilog first (the tool stops if the bench's
schematic is newer than the compiled source `~/.xschem/simulations/<BENCH>_tb.v`). In the Sim UI (SimLib `run_sim_ui.py`) the
menu item **Simulation → Compare Arch Sim with iVerilog** (was the Arch Sim button) runs exactly this command on the
open bench, its output in a log window and the verdict in the window title (designer, 2026-12-14).

**Arch Sim as a simulator** (designer, 2026-12-14; plan `~/.claude/plans/arch-sim-simulator-ui.md`, Part A): the Sim UI's
Simulator list has **Arch Sim** (functional, `Struct`) and **Arch Sim + Timing** (TimedSim: each net at its own time,
and power). They are chosen like iVerilog, in the open UI started from SimLib: no restart and no change of folder
(section 1). Run Simulation runs, in the CarrySave root, `vy tools/arch_run.py BENCH --mode functional|timing --engine E` (settings and texts in
`tools/arch_run.yaml`): (1) the iVerilog netlist and testbench, not simulated (SimLib `tools/iv_run.py --no-run`); (2) the
port (no iVerilog compare since 2026-12-22, designer: the menu item above does it on request; `check_iverilog: true` in
`tools/arch_run.yaml` brings it back for timing runs); (3) the functional
run, waveforms `~/.xschem/simulations/<bench>_arch.vcd`; (4) timing: `tools/tp_inventory.py`, then `tools/tp_run.py`
(`docs/procedures/timing_power.md` rule 9b); the waveforms are rewritten at each net's own time with every engine
(Python, Swift, Rust, Julia: `timed_events` in `tools/arch_run.yaml`, Part B item 1, 2026-12-14), and the power tree is
printed with every block, in name order, to the deepest level that fits in 100 lines (`power_tree` in `tools/arch_run.yaml`). Engine: **Simulation → Arch Sim Engine…** (saved; the timing step runs in the
chosen engine, and since 2026-12-24 the functional step too, in all four; when Julia or Rust cannot run, the simulation stops and says why). Since 2026-12-17 plain Arch Sim also
saves the nets inside instances (e.g. `X1.ACM`): each inner cell is simulated on the values its parent gave its pins
(`inner_nets`; TST_CORDIC4: 290 inner cells, outputs equal to the parent's, about 7 s), up to `inner_max_periods` (5000,
`tools/arch_run.yaml`). `--save NODE,...` saves only the named nodes or instances (and the bench's ports); the Sim UI gives
the displayed nodes (not the power probes) unless Save All Nodes is ticked or nothing is displayed. `--power-from K --power-periods N`
(timing mode) counts the power over those periods only; the Sim UI asks for them before each run (`timing_power.md` rule 14, 2026-12-22). The waveform file is replaced only when the run ends.
Speed (2026-12-17, TST_CORDIC4, 524 periods, Rust, timing mode: 175 s before, then 7.7 s the first time and 2.7 s when
repeated): the checks that use `Struct` (against iVerilog, and F3) run in Swift unless the engine is Python; steps 1 and 2
and the iVerilog check are reused while no file they read has changed (`inputs` in `tools/arch_run.yaml`, record
`out/arch/<bench>/ready.json`; `--fresh` runs them again); `tp_inventory.py` runs beside `tp_run.py`; in timing mode step 3 runs
only when step 4 cannot; YAML is read by `lib/fast_yaml.py` (libyaml, large files kept parsed in `out/yaml_cache/`). The run's window shows the elapsed time and asks before closing stops the run. The first run
after a library, converter or Swift change is slow (cell models 1 to 4 min, ArchSim rebuild about 1 min). The result window's **Save…**
writes its text to a file (default `out/tp/<bench>/<BENCH>_timing_<engine>.txt`).
The waveform file has iVerilog's scopes: every instance's pins (e.g. `TST_INCA.INC_6.A`, sliced from the net they
connect to, through every level; `pin_aliases` in `tools/arch_run.py`, 2026-12-14), and in timing mode every internal net. Reports: Disp Meas → Arch Timing Rprt,
Arch Power Tree (`out/tp/<bench>/registers.yaml`, `power_tree.html`). `arch_run.py` exits 0 done, 1 differences or F3,
2 stopped, 3 cells without timing data (listed with the `gate_line.py` command). Checked 2026-12-14 (g22): TST_INCA both
modes from the real window (offscreen), timed VCD 1,162 changes; TST_LDI_RSNTR4 timing 8.0 s, 9110.5 uW, F3 0.

`port_bench.py` exit codes:
 0 = no differences, 1 = differences (the
first ones listed), 2 = stopped before comparing (no iVerilog run, or one with another stimulus, schematic newer, a design-rule finding, a circuit
Struct cannot simulate). Then:
0. **Design rule checks** (designer, 2026-12-14), before anything is ported; any finding stops the tool:
   `tools/cell_check.py <lib>/<BENCH>` (`docs/procedures/cell_check.md` checks C1-C4: instances against their
   modules, missing modules, syntax, lint of changed models; report `out/port/<bench>/cell_check/cell_check.txt`),
   and the **net check** (cell_check.md A2, A4, which cell_check.py does not do yet) on every module iVerilog
   compiled: a net driven by two outputs, or read and driven by nothing - both accepted silently by iVerilog (x
   where the drivers disagree, z when undriven). Buffers or inverters in parallel on the same input count as one
   driver (KM_COEFF_GEN6's five BUFFR on CLKB). Validated by seeding TST_INCA's two errors of 2026-12-14 (INC_7 on
   SB[15:12] beside INC_4; CIC2 undriven) into a scratch copy: all 5 nets found.
1. The circuit iVerilog compiled, `~/.xschem/simulations/<BENCH>_tb.v` (modules not in it from `ver_lib`), is walked
   from the module BENCH down. Each sub-module becomes, first that applies: a **word model** (`word_models` in the
   YAML, e.g. KM_INC4/KM_INC8 -> `inc`), its gate expansion kept as the cell's `file` (`<cell>.gates.yml`); a
   **structural model** (`structural_models` in the YAML, 2026-12-30: a module Verilog describes by behaviour, written as a
   structure of cells every engine has; CONCAT20, a register with no output, is an OUT_BUS20; QD_BUS21, the two-bus recorder, is an OUT_BUS21 on QD, its RL going only to the file
   iVerilog writes; KM_INGAT2, three tri-state inverters per output, is NAND2 gates); a **ROM** (`rom_models` in the YAML,
   2026-12-30: QD_ROM20; its words are read from the `rom[i] = N'dV;` lines of its Verilog module, and it is written as
   KM_MX_16X1B multiplexers and KM_RG20 registers with the same latency); a **built-in model** (`tools/v2struct.py` MODEL_OF, which `tools/port_bench.py` calls through `convert()`); its own
   **structural YAML** (a module with instances), marked `state: true` when its outputs come only from its registers
   (KM_LRG20); or, for a logic gate, a **`lut` cell**: its truth table from the gate's own Verilog module by an
   exhaustive iVerilog run (`vy tools/gate_luts.py MODULE`, at most 5 inputs; cache `lib/gate_luts.yaml`).
2. Every word model is **certified** against its cell's gate expansion (every input combination up to 16 input bits,
   20,000 random ones beyond) and recorded in `lib/port_certified.yaml`; the certificate holds while the module, its
   gate expansion and `lib/arch_netlist.py` are unchanged. A model that fails is not used (the cell runs gate by gate).
   QD_ROM20 and QD_ROM20B (the same words, 2 clocks from address to output instead of 4) are marked `timing: drawn` (2026-12-30): Arch Sim uses the substitute for the values, Arch Sim + Timing expands
   its schematic's gates (KM_MX_4X1, the registers) for timing and power. Entries marked `not_as_drawn: true` (KM_INGAT2) have the drawn cell's function but not its circuit: values are
   exact, timing and power are not that cell's, and `tools/arch_run.py` says so in timing mode.
   Added 2026-12-30 for TST_QD_DDFS24 (`tools/v2struct.py`): buses that count up (CLK[1:4]) and ports not ending at 0
   (BTS[17:16]) are renumbered to [n-1:0] by position (`down_to_0`), so their bit numbers in Arch Sim's waveforms differ from
   the schematic's; symbols of `rom8x20_lib`; DG_RG_3X1 -> `dr`. `tools/gate_luts.py` refuses a clocked module (DG_RG_3X1 had
   become the constant 0).
   Added 2026-12-15 for TST_CORDIC3 (`tools/v2struct.py`): KM_RGE<n> -> `reg`, DG_REG_3X1 -> `dr`; symbols of
   `rom16_lib`; a cell without inputs (a table word, WRD_xxxxx); and a cell whose symbol has one pin per row of a 2-D
   bus (KM_MX_16X20, `D[15][19:0]`), whose module ports the flow renames (`D15_`): its pins are taken from its own
   file, without `sym:`. Before that, `Struct` read such pins as 0 without a message.
3. The YAMLs go to `SIMLIB/dsp/ported/<bench>/` (master) and are copied to CarrySave `dsp/ported/<bench>/`.
4. The iVerilog run must have used the bench's stimulus (2026-12-22): its clock period, run length and every saved input,
   period by period, are read from the dump and compared with the spec. File dates are not used, since a spec copied
   from the other machine keeps its old date. If they differ the tool says how and stops (`NOT COMPARED`, exit 2; with
   `--if-current`, used by `tools/arch_run.py`, exit 0); inputs that were not saved are named as not checked.
   Then `Struct`, in Swift since 2026-12-22 (`CARRYSAVE_SWIFT=0`: in Python; TST_CMPLX_FLTR5, 1067 periods: 0.8 s
   against 130 s),
   runs the bench's stimulus (`~/IC_Design/Testbenches/NgSpice/<BENCH>/VerilogSpecs/<BENCH>.yml`, read by
   `tools/tp_run.py` `read_bench`), one period per bench period; every net of the bench module that the dump
   `~/.xschem/simulations/<bench>_tb.vcd` holds (outputs, internal nets and recorder outputs; inputs left out) is
   compared with iVerilog's value 1 ps before the period ends. **Success: 0 differences** (designer, 2026-12-14). As
   in `tools/tp_run.py` (`docs/procedures/timing_power.md` rule 6), the power-up period and the periods in which an
   asynchronous load or clear input rises mid-period are listed apart, not counted: Struct shows such a load one
   period late. A recorder's output (`DATA_<k>`) is the recorded net one period late (model `rec`, `state: true`), so
   it stands in for a recorded net that was not saved; a recorded net saved neither way stops the comparison, and
   every other net not saved is listed (designer, 2026-12-22: 0 differences had covered 2 of 12 outputs). Report
   `out/port/<bench>/compare.yaml` (`compared`, `compared_through_recorders`, `not_saved`).
5. Then `docs/procedures/add_circuit.md` from its phase 2.

A wiring error that iVerilog accepts silently (a net driven by two instances, an input never driven) stops step 4 with
the instance and net named: fix the schematic, rerun iVerilog, run the tool again.

| Bench | Result (2026-12-14) |
|---|---|
| TST_LDI_RSNTR4 (clocked; the YAML of 3.7 exists) | 320 periods of 2500 ps, 5 nets, 0 differences (periods 0 and 17 apart: INIT, INITK rise mid-period, 5 differences there); the generated `ldi_rsntr4.yml` and the hand-written `SIMLIB/dsp/cmplx/ldi_rsntr4.yml` give the same O0_, O1_, XR, XQ in all 320 periods |
| TST_INCA (combinational; KM_INC8/KM_INC4 as `inc`, certified on 512 and 32 cases, 0 mismatches) | after the designer's fixes (INC_7 onto SC[15:12]; NOR1 (PCN0, PCN1), was (PCN0, PCN0)): step 0 0 findings; 8 periods of 200 ps, 27 nets, 0 differences. The stimulus applies only A = 0xffff, which could not show the NOR1 error; the ported Struct (through Swift) then checked S, SB, SC = (A + INC) mod 2^16 on all 131,072 inputs: 0 wrong, 1.0 s. 2026-12-14, g22, from the Sim UI Arch Sim button (first use in the real UI): fourth chain SD added (KM_INC2 as `inc`, certified on 8 cases, 0 mismatches); step 0 0 findings; 8 periods, 40 nets, 0 differences; S, SB, SC, SD = (A + INC) mod 2^16 on all 131,072 inputs (`Struct.step_many`, Swift): 0 wrong, 0.91 s |

The `inc` and `lut` models are in the Swift, Rust and Julia ports (`docs/procedures/swift_sim.md`); check netlist
`SIMLIB/dsp/ported/checks/inc_lut_check.yml`. A bench whose stimulus is thin (one A value) can agree with iVerilog on
a wrong circuit: once ported, check the function itself over all (or random) inputs with `Struct.step_many`.

**Known weakness (designer, 2026-11-27):** TST_CMPLX_RSNTR1 (retired 2026-12-03) worked only with INITK in period 0 and INIT in
period 17. With INIT at period 0 and INITK held to period 17, X is loaded while the coefficient tables are
not yet built, becomes 0, and stays 0. The cells should start correctly from one reset whatever the
timing; to be redesigned (CarrySave).
