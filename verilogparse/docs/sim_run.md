# sim_run.py: one yml file for every simulation run

Every simulation writes a yml file with everything that decides its results and its time. Two simulations can then be checked for being
the same before their results or times are compared (designer, 2026-12-23: the same test bench took 435 s in one place and 141 s in another,
because the spec yml, the saved signals and Count Power were different and nothing showed it).

The program is `lib/sim_run.py` in verilogParse.

## 1. Where the file is

`<project>/sim_runs/<date>_<time>_<simulator>.yml`, one new file for each run, never overwritten. `<project>` is the bench's folder, for example
`/home/martin/IC_Design/Testbenches/NgSpice/TST_CMPLX_FLTR5`; in a DigRepo clone it is `work/testbenches/TST_CMPLX_FLTR5`. The path, and for
iVerilog and Swift the full path of the spec yml, are printed when the run starts. If `makeTB.py` is started by hand without `VERILOG_SPECS_DIR`, the
files go to the simulation folder's `sim_runs`.

The file is written before the simulator starts, with `status: running`, and completed at the end (`done` or `failed`). If it cannot be written, the
simulation does not start.

## 2. What it holds

| Entry | iVerilog | NgSpice (SPICE) | Swift |
|---|---|---|---|
| `inputs` | the spec yml: full path, date, checksum, constants (PER), finish time, clock, and **every input change** | every source and parameter of the deck | as iVerilog |
| `circuit` | the bench's netlist | the netlist, and the rest of the deck | the CircuitLib file of every cell |
| `models` | every model file that iverilog read | the model files; of encrypted models only the checksum | - |
| `settings` | cells with power models, saved signals, Count Power, printed signals | analysis, options, saved signals | cells with power models, saved signals, checksum of Config.yaml |
| `tools` | versions of iverilog and vvp | version of ngspice | checksum of SimRun |
| `computer` | name, processor, load at the start | the same | the same |
| `result` | elapsed and processor time, checksum of every recorder file | times | times |

A checksum is a number that changes when the contents change. Those of Verilog and NgSpice files leave out comments and spacing; that of the
inputs leaves out the layout of the spec yml, so the same inputs written in another way agree.

## 3. Comparing two runs

    python3 lib/sim_run.py A.yml B.yml

| It says | Meaning |
|---|---|
| The same simulation with the same settings | results and times can be compared (exit status 0) |
| The same simulation: the results can be compared, the times cannot | the settings or the computer differ; each difference is listed (exit status 1) |
| NOT the same simulation | the inputs, circuit, models, power models, analysis or tools differ; each difference is listed (exit status 1) |

Output files that differ are listed as well.

## 4. Which runs write it

| Run | Written by |
|---|---|
| iVerilog, from the window, `iv_run.py`, or DigRepo's `test_clone.py` | `makeTB.py` (`start_record`, `finish_record`) |
| Swift and NgSpice from the window, and programs that run through the window | SimLib `lib/run_yml.py` |

**Not covered:** programs that start ngspice themselves (`characterize_timing.py`, `characterize_leakage.py`, `characterize_divider.py`, `ff_spice_bench.py`,
`ff_sta_validate.py`, `tech_calibrate.py`), Arch Sim, and a simulator started by hand.

## 5. What every subroutine does

| Subroutine | What it does |
|---|---|
| `sha`, `verilog_sha`, `spice_sha` | the checksum of data, of Verilog and of NgSpice text |
| `_number`, `_periods` | give the same value for the same number or time written in different ways |
| `inputs` | reads a spec yml: every change of every pin |
| `file_entry` | name, path and checksum of a file |
| `spice_parts` | divides an NgSpice deck into inputs, circuit, models and settings |
| `program`, `computer` | version of a program; name and processor of the computer |
| `_write`, `_cpu` | writes the file in one step; processor time used by the started programs |
| `start`, `finish` | write the file before the run, and complete it |
| `_part`, `_differences`, `compare`, `main` | compare two files (section 3) |

`tests/test_sim_run.py` changes one thing at a time and checks that the comparison finds it. There is no line-by-line part: the program only
collects and compares.
