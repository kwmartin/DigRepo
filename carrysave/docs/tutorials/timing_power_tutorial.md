---
title: "Timing and power simulation of a netlist, step by step"
subtitle: "A tutorial for the Swift-accelerated run of tools/tp_run.py (CarrySave), with the Julia alternative"
date: "2026-12-10"
geometry: "margin=1.7cm"
fontsize: 10pt
colorlinks: true
header-includes: |
  \usepackage{pmboxdraw}
  \pmboxdrawsetup{Block/box={\texttt{0}}, Shade/box={\texttt{0}}}
  \usepackage{newunicodechar}
  \newunicodechar{−}{\ensuremath{-}}
  \newunicodechar{≤}{\ensuremath{\leq}}
  \newunicodechar{→}{\ensuremath{\rightarrow}}
  \usepackage{fvextra}
  \RecustomVerbatimEnvironment{verbatim}{Verbatim}{breaklines, breakanywhere, fontsize=\scriptsize, frame=single, framesep=1.5mm}
---

> **How this document is made.** Its text is in `docs/tutorials/timing_power_tutorial.yaml`. Every command in it was run by `tools/tutorial_doc.py` on g22,
> 2026-12-10, and the outputs shown are copied from that run, not typed by hand. The run checked that every command
> ended without error and printed what the text says it prints. Run `vy tools/tutorial_doc.py docs/tutorials/timing_power_tutorial.yaml` to run it all again and rebuild this file and
> its PDF (`docs/tutorials/timing_power_tutorial.pdf`).

## 1. What this tutorial does

This tutorial takes you, one command at a time, through a **timing and power simulation** of a digital circuit.
You need no earlier knowledge of the tools. Every command is given in full, every word is explained the first
time it is used (and again in section 2), and the output you should see is printed under each command.

**What the simulation does.** A digital circuit is described by a *netlist*: a text file that lists the logic
gates and registers it is made of and the wires (*nets*) that connect them. A *bench* gives the values of the
circuit's inputs for each clock period, one after the other. The simulation goes through the periods in order.
For every gate it works out *when* its output changes (from measured gate delays) and *how much energy* each
change costs (from measured gate energies). At the end it reports:

- **timing**: when the last output of the circuit settles in each period, and, for every register, how much time
  is left before the clock edge (*setup slack*) and after it (*hold slack*). A positive slack means the circuit
  works at this clock period; a negative slack means it fails;
- **power**: the mean energy used per clock period, the mean power, and where in the circuit that power is used.

**Why Swift.** The program that does this, `tools/tp_run.py`, is written in Python. The part that steps through
the periods also exists as a compiled Swift program, called **ArchTime**, that gives the same results about 120
times faster (measured on the 318-period LDI_RSNTR4 bench: 21.26 s in Python, 0.176 s in Swift;
`docs/procedures/timing_power.md` section 3.1). You ask for it with the option `--swift`. This tutorial always
uses it; section 7 shows the same periods run in Julia instead, without Swift.

**The two examples.** Example 1 (section 4) is **CSA16_A3**, a small circuit of 33 gates with no registers:
quick to run and easy to read. Example 2 (section 5) is **LDI_RSNTR4**, a real resonator of 8,666 leaf cells,
968 of them flip-flops, so it shows the register timing as well.

**Time needed:** about 10 minutes to read and type; the commands themselves take about 20 seconds in all (21.8 s for the whole verification run on g22, 2026-12-10).
**Where you work:** a terminal (a text window where you type commands) on g22 or g23.

## 2. Words used in this tutorial

Every term below is also explained where it first appears. Units: 1 ps (picosecond) = 10^-12^ s;
1 fF (femtofarad) = 10^-15^ F; 1 fJ (femtojoule) = 10^-15^ J; 1 µW (microwatt) = 10^-6^ W.

| Term | Meaning in this tutorial |
| ------------------ | --------------------------------------------------------- |
| terminal | A text window in which you type commands (on Linux: the program Terminal). Press Enter after each command. |
| shell variable | A short name for a long text, set by `NAME=value` in the terminal and used as `$NAME`. Step 1 sets two: `PY` and `SIMLIB`. They last until the terminal is closed. |
| YAML | A plain-text file format of `name: value` lines and indented lists. Netlists, benches and reports here are YAML files (`.yml` or `.yaml`). |
| netlist | A file listing a circuit's cells and the nets that connect them. Here: a *structural* YAML file in SimLib's `dsp/` folder. |
| cell | A circuit block with a name, for example EXOR_3X1 (a 3-input exclusive OR gate). A cell can contain other cells. |
| instance | One use of a cell inside another cell, with its own name (for example `XOR[13]`). |
| leaf cell | A cell that is not divided further: a gate or a flip-flop whose delay and energy were measured. |
| net | A wire: the connection from one cell's output to the inputs that it drives. |
| gate | A leaf cell without memory (AND, OR, exclusive OR, buffer, ...). Its output depends only on its inputs. |
| flip-flop | A leaf cell that stores one bit; it takes the value at its input D when its clock input changes. |
| register | A group of flip-flops storing one number. |
| combinational circuit | A circuit made of gates only, without flip-flops (CSA16_A3 is one). |
| clock | The input CLK, which switches between 0 and 1 regularly; the flip-flops load on its edges. |
| clock period, T_PER (PER) | The time of one full clock cycle: 2500 ps in both examples (a 400 MHz clock). |
| falling edge | The moment the clock goes from 1 to 0. All times in the reports are measured from the falling CLK edge at the start of each period. |
| bench | The test of one circuit: its input values period by period. Its file is `Testbenches/TST_<cell>/VerilogSpecs/TST_<cell>.yml` in SimLib (the bench spec). |
| vector | The input values of one period. |
| arrival time | When a net takes its final value in a period, in ps from the falling CLK edge. |
| STA (static timing analysis) | The latest (and earliest) possible arrival time at every net, found from the slowest (and fastest) gate delays over all paths, whatever the input values. |
| critical path | The chain of gates that gives the latest STA arrival. |
| setup slack | How long before a flip-flop's clock edge its D input stopped changing, minus the time the flip-flop needs (its setup time). Must be positive. |
| hold slack | How long after the clock edge D first changes, minus the time D must stay steady (its hold time). Must be positive. |
| F3 | A check made on every run: in every period, every net's final value must equal the value from `Struct`, the cycle-by-cycle simulation of the same netlist (`lib/arch_netlist.py`). 0 differences means the timed simulation computed the right values. |
| leakage | Power a gate uses while nothing switches. |
| internal / switching energy | The energy of one output change: internal = inside the gate; switching = charging the wires and inputs the output drives (½·VDD²·C, with VDD = 0.8 V the supply voltage and C the capacitance). |
| power tree | The power of every instance, summed up the hierarchy: the circuit, its sub-cells, theirs, and so on. |
| Swift | A compiled programming language. ArchTime is the Swift program that steps through the periods quickly. |
| ArchTime | The Swift program that runs the periods; built from `/home/Dropbox/programming/Swift/TwosCmplt/Examples/ArchTime/main.swift`. |
| Julia | Another compiled programming language, like Swift. The period loop also runs as a Julia program. |
| TpJulia | The Julia program that runs the periods from the same input file ArchTime reads; no Swift needed, slower than ArchTime (section 7). |
| ArchStruct | Julia's port of `Struct`, the cycle-by-cycle simulation; TpJulia checks F3 against it (section 7). |
| SimLib | The folder `/home/martin/IC_Design/Testbenches/NgSpice/SimLib`: netlists, benches and the measured cell data. |
| gate_table.yml | SimLib `TechCal/std28/gate_table.yml`: the measured delay, energy and leakage of every gate, at several loads. |
| ff_sta.yml | SimLib `PowerConfig/ff_sta.yml`: the measured timing of every flip-flop. |
| carry-save adder | An adder that adds three numbers A + B + C into two, SUM + CRY, without carrying along the word, so it is fast. |

## 3. Before you start: check that everything is in place

Steps 1 to 5 check the computer. Do them once each time you open a new terminal (step 1) or once ever
(steps 2 to 5). Each command is typed on one line and ended with Enter. You can copy and paste them.

### Step 1. Go to the CarrySave folder and set two shortcuts

**Why:** Every command must be run from the CarrySave folder (the programs find their libraries from the current
folder, and fail elsewhere). `PY` names the Python program that has all the libraries the tools need;
`SIMLIB` names the SimLib folder. After this step, `$PY` and `$SIMLIB` in a command stand for these paths.
In a clone of DigRepo, type instead, in its top folder: `cd carrysave`, `PY=$PWD/../.venv/bin/python`, `SIMLIB=$PWD/../simlib`.

**Type** (in the terminal; in a new terminal; these four lines can be pasted together):

```
cd /home/Dropbox/programming/Python/CarrySave
PY=/home/Dropbox/programming/Python/lib/venv312/bin/python3
SIMLIB=/home/martin/IC_Design/Testbenches/NgSpice/SimLib
pwd
```
**You should see** (all 1 lines of the output; it took 0.0 s):

```
/home/Dropbox/programming/Python/CarrySave
```
**What it means:** `pwd` ("print working directory") prints the current folder: it must be
`/home/Dropbox/programming/Python/CarrySave` (in DigRepo, its `carrysave` folder). If you open a new terminal later, type these lines again: the
shortcuts are forgotten when a terminal closes.

### Step 2. Check Python and its libraries

**Why:** The tools are Python programs that need the libraries numpy (arrays) and yaml (reading YAML files).

**Type** (in the terminal; from any folder, after step 1):

```
$PY -c 'import sys, numpy, yaml; print("Python", sys.version.split()[0], "with numpy and yaml: ok")'

```
**You should see** (all 1 lines of the output; it took 0.1 s):

```
Python 3.12.10 with numpy and yaml: ok
```
**What it means:** Python 3.12.10 is found and both libraries load. An error such as `No such file or directory` means the
path in `PY` is wrong; `ModuleNotFoundError` means a library is missing.

### Step 3. Check the Swift compiler

**Why:** ArchTime is compiled by the Swift compiler, version 6.2.1, installed through the program `swiftly`. The
compiler is used only when ArchTime has to be built (step 5), but it must be present.

**Type** (in the terminal; from any folder, after step 1):

```
/home/martin/.local/share/swiftly/bin/swiftly run swift --version +6.2.1
```
**You should see** (all 2 lines of the output; it took 0.3 s):

```
Swift version 6.2.1 (swift-6.2.1-RELEASE)
Target: x86_64-unknown-linux-gnu
```
**What it means:** The first line must say `Swift version 6.2.1`. (The `+6.2.1` asks swiftly for that version; the
settings that name it are in `lib/swift_struct.yaml`, line `build:`.)

### Step 4. Check that the measured cell data and the example files exist

**Why:** The simulation looks up every gate in gate_table.yml and every flip-flop in ff_sta.yml; the two examples
need their netlists and bench specs.

**Type** (in the terminal; from any folder, after step 1):

```
ls $SIMLIB/TechCal/std28/gate_table.yml $SIMLIB/PowerConfig/ff_sta.yml
ls $SIMLIB/dsp/km_signed/csa16_a3.yml $SIMLIB/Testbenches/TST_CSA16_A3/VerilogSpecs/TST_CSA16_A3.yml
ls $SIMLIB/dsp/cmplx/ldi_rsntr4.yml $SIMLIB/Testbenches/TST_LDI_RSNTR4/VerilogSpecs/TST_LDI_RSNTR4.yml

```
**You should see** (all 6 lines of the output; it took 0.0 s):

```
/home/martin/IC_Design/Testbenches/NgSpice/SimLib/PowerConfig/ff_sta.yml
/home/martin/IC_Design/Testbenches/NgSpice/SimLib/TechCal/std28/gate_table.yml
/home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/km_signed/csa16_a3.yml
/home/martin/IC_Design/Testbenches/NgSpice/SimLib/Testbenches/TST_CSA16_A3/VerilogSpecs/TST_CSA16_A3.yml
/home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/ldi_rsntr4.yml
/home/martin/IC_Design/Testbenches/NgSpice/SimLib/Testbenches/TST_LDI_RSNTR4/VerilogSpecs/TST_LDI_RSNTR4.yml
```
**What it means:** `ls` lists files; each of the six paths is printed back, so each exists. A missing file is reported as
`ls: cannot access ...: No such file or directory`.

### Step 5. Check that ArchTime is built

**Why:** ArchTime is built automatically the first time `--swift` is used, and again whenever its source
`main.swift` is newer than the built program (about 15 s to 1 min; the message
`tp_swift: building ArchTime` is printed meanwhile). This step only shows whether it is built already.

**Type** (in the terminal; from any folder, after step 1):

```
test -x /home/Dropbox/programming/Swift/TwosCmplt/.build/release/ArchTime && echo "ArchTime is built"
```
**You should see** (all 1 lines of the output; it took 0.0 s):

```
ArchTime is built
```
**What it means:** `test -x` checks that the file exists and can be run. If nothing is printed, ArchTime is not built yet: that
is fine, the first run in step 9 builds it (it then takes up to a minute longer).

## 4. Example 1: CSA16_A3, a 16-bit carry-save adder

CSA16_A3 adds three 16-bit numbers A, B and C into two 17-bit numbers SUM and CRY (A + B + C = SUM + CRY).
It has 16 three-input exclusive OR gates (one sum bit each), 16 majority gates (one carry bit each), one
buffer and one constant. It has no flip-flops, so the report has no register timing.

### Step 6. Look at the netlist

**Why:** To see what a netlist looks like before simulating it. Nothing is changed.

**Type** (in the terminal; from any folder, after step 1):

```
head -24 $SIMLIB/dsp/km_signed/csa16_a3.yml
```
**You should see** (all 24 lines of the output; it took 0.0 s):

```
# CSA16_A3: 16-bit carry-save row, A + B + C = SUM + CRY. Drawn as CSA20_A3 is: one bus-array
# instance each of EXOR_3X1 and AB_AC_BC, a TI_LO for CRY[0] and a BUF4_1X1 for SUM[16].
# SUM[16] is a buffered copy of SUM[15] (the sign, for sign extension in the next row);
# CRY[16] is the carry out of column 15. Format: CarrySave doc/Flow.md 3.3 (lib/arch_netlist.py).
block: {name: CSA16_A3, desc: "16-bit carry-save adder row, A + B + C = SUM + CRY"}
inputs:
  - {name: A, width: 16}
  - {name: B, width: 16}
  - {name: C, width: 16}
outputs:
  - {name: SUM, width: 17}
  - {name: CRY, width: 17}
cells:
  EXOR_3X1: {sym: cstmdig28/sym/EXOR_3X1.sym, model: xor3}
  AB_AC_BC: {sym: cstmdig28/sym/AB_AC_BC.sym, model: maj3}
  TI_LO:    {sym: diglib28/sym/TI_LO.sym, model: tilo}
  BUF4_1X1: {sym: diglib28/sym/BUF4_1X1.sym, model: buf}
instances:
  - {name: "XOR[15:0]", cell: EXOR_3X1, level: 1, pins: {A: "A[15:0]", B: "B[15:0]", C: "C[15:0]", OUT: "SUM[15:0]"},
     note: "sum bits"}
  - {name: "MAJ[15:0]", cell: AB_AC_BC, level: 1, pins: {A: "A[15:0]", B: "B[15:0]", C: "C[15:0]", OUT: "CRY[16:1]"},
     note: "carry bits, shifted one column left"}
  - {name: TILO_0, cell: TI_LO, level: 0, pins: {OUT: "CRY[0]"}, note: "CRY[0] = 0"}
  - {name: BUF_1, cell: BUF4_1X1, level: 2, pins: {IN: "SUM[15]", OUT: "SUM[16]"}, note: "sign copy"}
```
**What it means:** `head -24` prints the first 24 lines of the file. Lines starting with `#` are comments. `inputs` and
`outputs` give each port and its width in bits. `cells` names the leaf cells used and their *model* (the
logic function: `xor3` = 3-input exclusive OR, `maj3` = majority, 1 when at least two of three inputs are 1;
`tilo` = constant 0; `buf` = buffer, a copy). `instances` lists every use of a cell and what its pins
connect to: `XOR[15:0]` is 16 instances of EXOR_3X1, bit k of A, B and C going to `XOR[k]`.

### Step 7. Look at the bench spec

**Why:** To see where the input values of each period come from.

**Type** (in the terminal; from any folder, after step 1):

```
head -30 $SIMLIB/Testbenches/TST_CSA16_A3/VerilogSpecs/TST_CSA16_A3.yml
grep -c 'tm:' $SIMLIB/Testbenches/TST_CSA16_A3/VerilogSpecs/TST_CSA16_A3.yml

```
**You should see** (all 31 lines of the output; it took 0.0 s):

```
module: TST_CSA16_A3
Constants:
  PER: 2500
Clock:
- clkNm: CLK
  per: PER
FinishTime: 1128*PER
ResetRelease: 1.1*PER
TimeSpcs:
- tm: 0
  vls:
  - - CLK
    - 0
  - - VDD
    - 1
  - - VSS
    - 0
  - - A
    - '0x0'
  - - B
    - '0x0'
  - - C
    - '0x0'
- tm: 1.5*PER
  vls:
  - - A
    - '0x0'
  - - B
    - '0x0'
  - - C
1126
```
**What it means:** `PER: 2500` sets the clock period to 2500 ps. `FinishTime: 1128*PER` makes the bench 1128 periods long.
`TimeSpcs` is a list of times (`tm`) and the values (`vls`) the inputs take then: at `tm: 1.5*PER` = 3750
ps, which is 1250 ps into period 1 (periods are counted from 0), A, B and C take the values given
(`'0x0'` is hexadecimal 0). `grep -c 'tm:'` counts the time points: 1126. In this bench the
inputs change half way through a period, at 0.5 × 2500 = 1250 ps after the falling edge (newer benches,
written since 2026-12-07 by `tools/arch_vectors.py`, change them at 0.1 × T_PER = 250 ps).

### Step 8. List the leaf cells and check that each has measured data

**Why:** A leaf cell without measured delay and energy stops the simulation. `tools/tp_inventory.py` lists the
leaf cells of a netlist and where each one's data comes from, before you run anything long.

**Type** (in the terminal; from any folder, after step 1):

```
$PY tools/tp_inventory.py $SIMLIB/dsp/km_signed/csa16_a3.yml
```
**You should see** (all 4 lines of the output; it took 0.9 s):

```
CSA16_A3: 33 leaf instance-bits, /home/Dropbox/programming/Python/CarrySave/out/tp/csa16_a3/inventory.yaml
  AB_AC_BC  model maj3  x16  gate_table
  BUF4_1X1  model buf  x1  gate_table
  EXOR_3X1  model xor3  x16  gate_table
```
**What it means:** The first line gives the number of leaf cells (here 33, counting every bit of an array: 16 + 1 + 16)
and the file the list is written to. Then one line per cell type: its name, its model, how many there are,
and the source of its data: `gate_table` (gate_table.yml), `ff_sta` (a flip-flop: its entry in ff_sta.yml
and its energy entry), or `none needed`. The constant `TI_LO` of the netlist is not listed: it is not
simulated as a gate, its net is simply always 0. The command ends with exit status 0; a cell without data
would be marked `MISSING` and the command would end with exit status 1 (section 8).

### Step 9. Run the timing and power simulation in Swift

**Why:** This is the simulation itself.

**Type** (in the terminal; from any folder, after step 1):

```
CARRYSAVE_SWIFT=1 $PY tools/tp_run.py $SIMLIB/dsp/km_signed/csa16_a3.yml $SIMLIB/Testbenches/TST_CSA16_A3/VerilogSpecs/TST_CSA16_A3.yml --swift
```
**You should see** (all 25 lines of the output; it took 1.4 s):

```
CSA16_A3: 1128 periods of 2500.0 ps from /home/martin/IC_Design/Testbenches/NgSpice/SimLib/Testbenches/TST_CSA16_A3/VerilogSpecs/TST_CSA16_A3.yml; 33 gates
  periods simulated in Swift ArchTime: 0.08 s for 1128 periods (export 0.01 s, ArchTime 0.03 s of which simulation 0.004 s = 0.0037 ms per period, results read 0.00 s; F3 by Struct.run_cycles)
  latest output arrival over the vectors: 1289.11 ps (SUM[16], period 6); STA latest 1289.285 ps (SUM[16])
  energy per period (mean): inputs 44.879 fJ, gates 62.764 fJ, flip-flops 0.0 fJ (+ the nets they drive 0.0 fJ), leakage 56.575 fJ; total 164.218 fJ = 65.687 uW
  transitions 31723 (grouped 16794, split by fallback 0); glitches not propagated 0
  F3 (values = Struct): 0 differences; vector arrivals outside [STA early, late]: 0
  power tree: 0 nodes differ from the sum of their children; top - total -5.95e-08 fJ, groups - total -5.95e-08 fJ; /home/Dropbox/programming/Python/CarrySave/out/tp/csa16_a3/power_tree.yaml
CSA16_A3: 65.7 uW (164.2 fJ per period at 2500.0 ps, mean of 1127 periods); columns in uW, % of the total
instance  cell                                 internal  switching    leakage      clock      total      %
CSA16_A3                                           17.4       25.6       22.6        0.0       65.7  100.0  ████████████████████
├─ (bench inputs)                                   0.0       18.0        0.0        0.0       18.0   27.3  █████
├─ XOR[13]  EXOR_3X1                                0.9        0.2        1.1        0.0        2.2    3.3  █
├─ XOR[15]  EXOR_3X1                                0.8        0.3        1.0        0.0        2.2    3.3  █
├─ XOR[9]  EXOR_3X1                                 0.9        0.2        1.1        0.0        2.2    3.3  █
├─ XOR[12]  EXOR_3X1                                0.8        0.2        1.1        0.0        2.1    3.3  █
├─ XOR[0]  EXOR_3X1                                 0.8        0.2        1.1        0.0        2.1    3.3  █
├─ XOR[8]  EXOR_3X1                                 0.8        0.2        1.1        0.0        2.1    3.3  █
├─ XOR[1]  EXOR_3X1                                 0.8        0.2        1.1        0.0        2.1    3.2  █
└─ (others, 26)                                    11.6        5.9       15.2        0.0       32.7   49.8  ██████████
by group:
  clock network                                     0.0        0.0        0.0        0.0        0.0    0.0  
  registers                                         0.0        0.0        0.0        0.0        0.0    0.0  
  combinational                                    17.4        7.7       22.6        0.0       47.7   72.7  ███████████████
  bench inputs                                      0.0       18.0        0.0        0.0       18.0   27.3  █████
  reports: /home/Dropbox/programming/Python/CarrySave/out/tp/csa16_a3
```
**What it means:** The command has four parts: `CARRYSAVE_SWIFT=1` tells the cycle-by-cycle check (F3) to run in Swift too;
`$PY tools/tp_run.py` starts the program; then the netlist and the bench spec; and `--swift` makes ArchTime
run the periods. The lines printed, in order:

1. the circuit, 1128 periods of 2500.0 ps, and its 33 gates;
2. the Swift run took 0.08 s in all (the parts in brackets: export = preparing ArchTime's input,
   ArchTime = the Swift program itself, of which simulation = the periods alone);
3. **timing**: the latest output arrival over all the bench's periods was 1289.11 ps after the falling
   edge, on output SUM[16]; STA says no input values could make it later than 1289.285 ps.
   The inputs change at 1250 ps (step 7), so the adder's own delay is 1289.11 − 1250 ps;
4. **energy per period** (mean): 44.879 fJ to drive the inputs, 62.764 fJ in the gates, 0 in
   flip-flops (there are none), 56.575 fJ leakage; total 164.218 fJ. Power = energy ÷ period:
   164.218 fJ ÷ 2500.0 ps × 1000 = 65.687 µW;
5. transitions: how many output changes were simulated; *grouped* = input changes close enough in time
   to count as one; *glitches* = short extra pulses, which are not simulated (their power is left out);
6. **checks**: F3 found 0 differences, and no arrival was outside the STA window. **Both must be 0**; if
   not, the command ends with exit status 1;
7. the power tree check, then the **power tree** itself: power in µW by instance, split into internal,
   switching, leakage and clock, with the share of the total (%) and a bar. `(bench inputs)` is the power
   of driving the circuit's inputs. Only the 8 largest instances are listed, the rest summed in
   `(others, N)`. The mean is over 1127 periods: the first period (power-up) is not counted;
8. `by group`: the same total split into clock network, registers, combinational gates and bench inputs.

The last line names the folder of the reports (step 10).

### Step 10. Find the report files

**Why:** To see what the run wrote.

**Type** (in the terminal; from any folder, after step 1):

```
ls out/tp/csa16_a3
```
**You should see** (all 11 lines of the output; it took 0.0 s):

```
archtime_in.json
archtime_out.json
inventory.yaml
julia_out.json
julia_summary.yaml
periods.npz
power_tree.html
power_tree.yaml
power.yaml
registers.yaml
timing.yaml
```
**What it means:** The reports are in `out/tp/csa16_a3/` inside the CarrySave folder (`out/` is never committed to git; any
run writes it again):

- `timing.yaml`: for every output bit, its latest arrival over the bench (`vector_latest_ps`), the period it
  happened in, its STA arrival (`sta_late_ps`); then the STA critical path;
- `power.yaml`: the mean energy per period by kind and by cell type, the mean power, the counts;
- `registers.yaml`: the worst setup and hold slack of every flip-flop (empty here);
- `power_tree.yaml` and `power_tree.html`: the whole power tree. Open the `.html` file in a web browser
  (for example `xdg-open out/tp/csa16_a3/power_tree.html`): each box's width is its power; click a box to
  zoom into it;
- `inventory.yaml`: from step 8; `periods.npz`: the latest output arrival of each period (a numpy file);
  `archtime_in.json`, `archtime_out.json`: what was passed to and from ArchTime.

### Step 11. Read the timing report

**Why:** To see the arrival of each output and the critical path.

**Type** (in the terminal; from any folder, after step 1):

```
head -14 out/tp/csa16_a3/timing.yaml
sed -n '/^sta_critical_path/,$p' out/tp/csa16_a3/timing.yaml

```
**You should see** (all 24 lines of the output; it took 0.0 s):

```
netlist: /home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/km_signed/csa16_a3.yml
bench: /home/martin/IC_Design/Testbenches/NgSpice/SimLib/Testbenches/TST_CSA16_A3/VerilogSpecs/TST_CSA16_A3.yml
per_ps: 2500.0
periods: 1128
note: times in ps from the falling CLK edge; STA per half period (A from 0, B from PER/2)
outputs:
  SUM[0]:
    vector_latest_ps: 1279.721
    period: 4
    sta_late_ps: 1279.721
  SUM[1]:
    vector_latest_ps: 1279.721
    period: 4
    sta_late_ps: 1279.721
sta_critical_path:
- net: C[15]
  late_ps: 1250.0
  via: bench input
- net: SUM[15]
  late_ps: 1280.945
  via: XOR[15] (EXOR_3X1).C
- net: SUM[16]
  late_ps: 1289.285
  via: BUF_1 (BUF4_1X1).IN
```
**What it means:** `head -14` prints the start of the file: which netlist and bench, the period, then the first output bits.
`sed -n '/^sta_critical_path/,$p'` prints from the line `sta_critical_path` to the end: the critical path,
one net per entry, from the input where it starts (`via: bench input`, changing at 1250 ps) through each
gate (`via: XOR[15] (EXOR_3X1).C`: instance XOR[15], a cell EXOR_3X1, entered at its pin C) to the output.
`late_ps` is the STA arrival at each net.

### Step 12. Read the power report

**Why:** To see the energy and power numbers printed in step 9, as a file.

**Type** (in the terminal; from any folder, after step 1):

```
head -20 out/tp/csa16_a3/power.yaml
```
**You should see** (all 19 lines of the output; it took 0.0 s):

```
periods_charged: 1127
per_ps: 2500.0
mean_energy_fJ:
  inputs: 44.879
  gates: 62.764
  flops: 0.0
  flop_nets: 0.0
  leakage: 56.575
mean_power_uW: 65.687
by_cell_fJ_per_period:
  EXOR_3X1: 42.382
  AB_AC_BC: 19.165
  BUF4_1X1: 1.217
counts:
  transitions: 31723
  grouped: 16794
  fallback: 0
  glitches: 0
not_modelled: glitch propagation (rule 2); input slew (one input edge, rule 4)
```
**What it means:** `periods_charged` is the number of periods averaged (1127); `mean_energy_fJ` is the energy per period by
kind (`inputs`, `gates`, `flops`, `flop_nets` = the nets the flip-flops drive, `leakage`); `mean_power_uW`
the mean power; `by_cell_fJ_per_period` the energy per period of each cell type; `counts` as in step 9;
`not_modelled` says what the simulation leaves out.

### Step 13. Optional: check Swift against Python

**Why:** `--swift check` runs the periods in both Python and Swift and compares every number. Do it after anyone
changes the simulation code (`lib/tp_sim.py` or ArchTime's `main.swift`); otherwise it is not needed.

**Type** (in the terminal; from any folder, after step 1):

```
CARRYSAVE_SWIFT=1 $PY tools/tp_run.py $SIMLIB/dsp/km_signed/csa16_a3.yml $SIMLIB/Testbenches/TST_CSA16_A3/VerilogSpecs/TST_CSA16_A3.yml --swift check
```
**You should see** (the first 3 of the 26 lines of the output; it took 1.9 s):

```
CSA16_A3: 1128 periods of 2500.0 ps from /home/martin/IC_Design/Testbenches/NgSpice/SimLib/Testbenches/TST_CSA16_A3/VerilogSpecs/TST_CSA16_A3.yml; 33 gates
  periods simulated in Swift ArchTime: 0.08 s for 1128 periods (export 0.01 s, ArchTime 0.02 s of which simulation 0.004 s = 0.0033 ms per period, results read 0.00 s; F3 by Struct.run_cycles)
  Swift check: 0 differences from Python (relative 1e-9); Python 0.49 s, Swift 0.08 s
   ... (23 lines left out here) ...
```
**What it means:** The third line must say `0 differences`: every energy, count, slack and arrival agrees to a relative
difference of 10^-9^. Python took 0.49 s here, Swift 0.08 s. If there are differences the
command lists the first five and ends with exit status 1; then use the Python results (run without
`--swift`) until the two programs agree again.

## 5. Example 2: LDI_RSNTR4, a resonator with registers

LDI_RSNTR4 is a digital resonator (an oscillator made of two integrators in a loop, with multipliers and
registers). It has 8,666 leaf cells, 968 of them flip-flops, so this run also reports register timing. The steps are the
same as in section 4; only the new parts are explained.

### Step 14. Check that every leaf cell has data

**Why:** As in step 8.

**Type** (in the terminal; from any folder, after step 1):

```
$PY tools/tp_inventory.py $SIMLIB/dsp/cmplx/ldi_rsntr4.yml
```
**You should see** (all 31 lines of the output; it took 1.1 s):

```
LDI_RSNTR4: 8666 leaf instance-bits, /home/Dropbox/programming/Python/CarrySave/out/tp/ldi_rsntr4/inventory.yaml
  AB_AC_BC  model maj3  x476  gate_table
  AND2_2X1  model table  x2592  gate_table
  BUF16_1X1  model buf  x9  gate_table
  BUF16_1X1  model table  x4  gate_table
  BUF20_1X1  model buf  x148  gate_table
  BUF20_1X1  model table  x68  gate_table
  BUF2_1X1  model table  x72  gate_table
  BUF4_1X1  model buf  x128  gate_table
  BUF6_1X1  model buf  x1  gate_table
  DER_4X2  model flop  x16  ff_sta (DG_DER_4X2; energy DG_DER_4X2)
  DR_3X2  model flop  x2  ff_sta (DG_DR_3X2; energy DG_DR_3X2)
  EXOR_3X1  model xor3  x476  gate_table
  FADDR_3X2  model table  x176  gate_table
  INV2_1X1  model table  x1512  gate_table
  INV4_1X1  model inv  x2  gate_table
  INV6_1X1  model table  x4  gate_table
  KM_DX_4X2  model flop  x96  ff_sta (KM_DX_4X2; energy DG_DX_4X2)
  KM_MX_2X1  model table  x72  gate_table
  KM_MX_4X1  model table  x1344  gate_table
  KM_NAB_C2_3X1  model table  x252  gate_table
  KM_NA_BCD  model table  x88  gate_table
  LER_4X2  model flop  x40  ff_sta (DG_LER_4X2; energy DG_LER_4X2)
  NAND1_2X1  model nand2  x84  gate_table
  NAND2_2X1  model nand2  x6  gate_table
  NOR2_2X1  model nor2  x6  gate_table
  OR2_2X1  model table  x176  gate_table
  RG_3X1  model flop  x808  ff_sta (DG_RG_3X1; energy DG_RG_3X1)
  SE2DIFF_1X2  model se2diff  x2  gate_table
  TER_3X2  model flop  x6  ff_sta (DG_TER_3X2; energy DG_TER_3X2)
  expanded from their schematics (no data of their own): CLA24, CLA32, KM_MX_16X1B, KM_MX_8X1B, KM_REGS24, KM_RG20, KM_RG24
```
**What it means:** 8666 leaf cells (the full list is written to `out/tp/ldi_rsntr4/inventory.yaml`). New here:

- flip-flops have model `flop` and data source `ff_sta`, with the two entries used in brackets
  (timing in ff_sta.yml; energy in SimLib `PowerConfig/_cell_capacitances.yml`);
- the last line lists cells that have **no measured data of their own** (for example CLA24, a 24-bit
  adder). The simulation replaces each by the gates and flip-flops of its schematic, and those are the
  lines with model `table` (the gate's logic is taken from its truth table in gate_table.yml). So one cell,
  such as BUF20_1X1, can appear twice: once used directly in the netlist (model `buf`), once inside an
  expanded cell (model `table`).

The command ends with exit status 0: every leaf cell has data.

### Step 15. Run the simulation in Swift, with a shorter power tree

**Why:** The same command as step 9 with the other files, plus `--depth 1`: the power tree is printed one level deep
only (the default, 2, prints each sub-cell's sub-cells too, which is long for a big circuit).

**Type** (in the terminal; from any folder, after step 1):

```
CARRYSAVE_SWIFT=1 $PY tools/tp_run.py $SIMLIB/dsp/cmplx/ldi_rsntr4.yml $SIMLIB/Testbenches/TST_LDI_RSNTR4/VerilogSpecs/TST_LDI_RSNTR4.yml --swift --depth 1
```
**You should see** (all 27 lines of the output; it took 2.6 s):

```
LDI_RSNTR4: 320 periods of 2500.0 ps from /home/martin/IC_Design/Testbenches/NgSpice/SimLib/Testbenches/TST_LDI_RSNTR4/VerilogSpecs/TST_LDI_RSNTR4.yml; 8666 gates
  periods simulated in Swift ArchTime: 0.75 s for 320 periods (export 0.31 s, ArchTime 0.36 s of which simulation 0.194 s = 0.6059 ms per period, results read 0.01 s; F3 by Struct.run_cycles)
  latest output arrival over the vectors: 1280.41 ps (O0_[22], period 17); STA latest 1311.133 ps (O0_[0])
  energy per period (mean): inputs 3.629 fJ, gates 10526.528 fJ, flip-flops 1370.876 fJ (+ the nets they drive 225.601 fJ), leakage 14185.147 fJ; total 26311.781 fJ = 10524.713 uW
  registers: 968 flip-flops; worst setup slack 668.829 ps (R1/XDX_[18] pin D, period 13); worst hold slack 45.104 ps (GENC/D_0 pin D, period 16)
  transitions 1645162 (grouped 398954, split by fallback 9722); glitches not propagated 78492
  F3 (values = Struct): 0 differences; vector arrivals outside [STA early, late]: 0
  power-up period (not counted in F3): Struct differs on KCFF, KCN, CCFF, CCN
  power tree: 0 nodes differ from the sum of their children; top - total 3.69e-07 fJ, groups - total 3.69e-07 fJ; /home/Dropbox/programming/Python/CarrySave/out/tp/ldi_rsntr4/power_tree.yaml
LDI_RSNTR4: 10524.7 uW (26311.8 fJ per period at 2500.0 ps, mean of 319 periods); columns in uW, % of the total
instance  cell                                 internal  switching    leakage      clock      total      %
LDI_RSNTR4                                       1818.1     2687.0     5674.1      345.5    10524.7  100.0  ████████████████████
├─ MLT2  KM_CS_MULT4                              435.6      687.1      930.2        0.0     2052.9   19.5  ████
├─ MLT1  KM_CS_MULT4                              389.7      612.7      929.3        0.0     1931.7   18.4  ████
├─ MLT3  KM_CS_MULT4                              385.3      610.9      922.7        0.0     1918.9   18.2  ████
├─ GEN  KM_COEFF_GEN6                             101.8      139.0     1032.1       43.0     1316.0   12.5  ███
├─ GENC  KM_COEFF_GEN6                             95.4      125.1     1031.5       43.0     1294.9   12.3  ██
├─ R1  KM_REGS24                                   38.9       37.6       69.4       64.9      210.8    2.0  
├─ R2  KM_REGS24                                   40.1       34.2       69.4       64.9      208.7    2.0  
├─ CPA1  CLA32                                     41.4       78.1       72.1        0.0      191.6    1.8  
└─ (others, 35)                                   289.9      362.2      617.2      129.7     1399.1   13.3  ███
by group:
  clock network                                   109.9      138.3       90.8        0.0      339.0    3.2  █
  registers                                       202.8       90.2     2215.3      345.5     2853.9   27.1  █████
  combinational                                  1505.4     2457.0     3368.0        0.0     7330.4   69.6  ██████████████
  bench inputs                                      0.0        1.5        0.0        0.0        1.5    0.0  
  reports: /home/Dropbox/programming/Python/CarrySave/out/tp/ldi_rsntr4
```
**What it means:** 320 periods of 8666 gates took 0.75 s in Swift (0.6059 ms per period for the
simulation alone). New lines compared with step 9:

- `registers`: 968 flip-flops; the worst (smallest) setup slack is 668.829 ps, at flip-flop
  `R1/XDX_[18]` (instance R1, its sub-instance XDX_[18], read as *path*/*instance*), and the worst hold
  slack 45.104 ps, at `GENC/D_0`. Both are positive, so every register works at this period;
- `power-up period`: in the very first period a few registers start at a different value in `Struct`;
  those differences are printed apart and not counted in F3 (`docs/procedures/timing_power.md` rule 6);
- `glitches not propagated`: short extra pulses that were not simulated; their power is not included;
- the power tree now has a `clock` column (the energy of the flip-flops' clock inputs), and the groups
  `clock network` (the buffers that carry the clock) and `registers` are no longer 0.

Total: 26311.781 fJ per period, 10524.713 µW. F3 found 0 differences and no arrival was outside the STA
window, so the run is valid.

### Step 16. Read the register report

**Why:** To find the flip-flops with the least setup and hold margin.

**Type** (in the terminal; from any folder, after step 1):

```
head -9 out/tp/ldi_rsntr4/registers.yaml
grep -A 8 '^hold:' out/tp/ldi_rsntr4/registers.yaml

```
**You should see** (all 18 lines of the output; it took 0.0 s):

```
setup:
  R1/XDX_[18]:
    slack_ps: 668.829
    period: 13
    pin: D
  R1/XDX_[17]:
    slack_ps: 675.673
    period: 13
    pin: D
hold:
  GENC/D_0:
    slack_ps: 45.104
    period: 16
    pin: D
  GEN/D_0:
    slack_ps: 45.104
    period: 16
    pin: D
```
**What it means:** `registers.yaml` has two lists, `setup` and `hold`, each sorted from the worst slack (first) to the best.
Each entry is one flip-flop (its instance path), its `slack_ps`, the `period` it happened in, and the
input `pin` it was measured at. `grep -A 8 '^hold:'` prints the line `hold:` and the 8 lines after it.

## 6. Running it on your own circuit

For any other circuit, the command is the one of step 9 with its own two files. Do step 1 first:

```
$PY tools/tp_inventory.py NETLIST.yml
CARRYSAVE_SWIFT=1 $PY tools/tp_run.py NETLIST.yml BENCH_SPEC.yml --swift
```

- `NETLIST.yml`: the circuit's structural netlist, in SimLib's `dsp/` folder (for example
  `$SIMLIB/dsp/filters/filter_3e.yml`);
- `BENCH_SPEC.yml`: its bench spec, `$SIMLIB/Testbenches/TST_<CELL>/VerilogSpecs/TST_<CELL>.yml`. If the circuit
  has no bench yet, one is made with `tools/arch_vectors.py` and `tools/arch_bench.py`
  (`docs/procedures/flow.md` section 3.7);
- the reports go to `out/tp/<cell>/`, with the cell name in lower case.

Options of `tools/tp_run.py` (put them after the two file names):

| Option | What it does |
| --------------------- | ------------------------------------------------------ |
| `--swift` | Run the periods in Swift (ArchTime). Without it, everything runs in Python (about 100 times slower). |
| `--swift check` | Run both Python and Swift and compare every number; exit status 1 if any differ. |
| `--periods N` | Simulate only the first N periods of the bench (quicker trials). |
| `--depth N` | Levels of the power tree printed (default 2). The files always hold the whole tree. |
| `--top K` | Instances listed per level of the printed tree (default 8); the rest are summed as `(others, N)`. |
| `CARRYSAVE_SWIFT=1` (before the command) | Run the F3 check (`Struct`) in Swift too. This is the default since 2026-12-22; `CARRYSAVE_SWIFT=0` runs F3 in Python, slower for large circuits. |

To print a run's power tree again at another depth without running again:
`$PY lib/tp_power_tree.py out/tp/<cell>/power_tree.yaml --depth 3`.

## 7. The same simulation in Julia, without Swift

Julia is a second compiled language, like Swift. **TpJulia** is its port of the period loop - the same
arithmetic as ArchTime, written from `lib/tp_sim.py` - and it reads the very same input file: the request
`out/tp/csa16_a3/archtime_in.json` that step 9's export wrote. The differences from the Swift run:

- **No Swift needed**: no Swift compiler, no ArchTime build (steps 3 and 5 are the Swift-only parts).
- The request is still produced by Python - Python builds the flat graph, reads the measured cell data and
  computes the STA windows; Julia only runs the periods. So run step 9 first, once, to write the request;
  after that Julia needs nothing but the request.
- Julia writes `out/tp/csa16_a3/julia_out.json` (the same format as ArchTime's `archtime_out.json`) and, with
  `--summary`, `julia_summary.yaml` (mean energies by kind, mean power, counts, worst setup/hold slack, latest
  output arrival). The full reports (`timing.yaml`, `power.yaml`, `registers.yaml`, `power_tree.html`) still
  come from `tp_run.py`.
- F3 runs in Julia against Julia's own ArchStruct (the option `--netlist`); no `CARRYSAVE_SWIFT` needed.
- **Speed today**: unoptimized - 0.61 ms per period on CSA16_A3, against Swift's 3.2 us. Julia is the
  independent, no-Swift path to the same estimates, not the fast one; the numbers, the checks and the rule that
  a change to `lib/tp_sim.py` must be followed in `TpJulia.jl` are in `docs/procedures/timing_power.md`
  section 3.3.
- When to use it: when Swift is not available or not wanted. After anyone changes `lib/tp_sim.py` or
  `TpJulia.jl`, run step 18, which must give 0 differences.

### Step 17. Run the CSA16_A3 periods in Julia

**Why:** The same periods as step 9, in Julia, without Swift. It needs step 9's request file.
In a clone of DigRepo, type `CS=$PWD; cd ../twoscmplt_julia` first, start the command at `julia`, and write `$CS` in place of
`/home/Dropbox/programming/Python/CarrySave`.

**Type** (in the terminal; from any folder, after step 1):

```
cd /home/Dropbox/programming/julia/TwosCmpltLib && env -u JULIA_BINDIR JULIA_DEPOT_PATH=/home/martin/.julia \
  julia --startup-file=no --project=archsim archsim/tp_run.jl \
  /home/Dropbox/programming/Python/CarrySave/out/tp/csa16_a3/archtime_in.json \
  /home/Dropbox/programming/Python/CarrySave/out/tp/csa16_a3/julia_out.json \
  --summary /home/Dropbox/programming/Python/CarrySave/out/tp/csa16_a3/julia_summary.yaml \
  --netlist $SIMLIB/dsp/km_signed/csa16_a3.yml

```
**You should see** (all 2 lines of the output; it took 8.1 s):

```
TpJulia: 1128 periods, outside 0, run 0.721 s, load+compile 1.175 s
F3 (ArchStruct in-process): 0 differences
```
**What it means:** The Julia program (from the TwosCmpltLib folder, in its `archsim` project) reads the request step 9 wrote,
runs the 1128 periods (0.721 s of simulation; the request load and the compile print separately) and
checks itself: `outside 0` - no arrival outside the STA window - and the F3 line: Julia's own ArchStruct
re-simulates the netlist and every period's settled values match the timed simulation's, 0 differences. It
wrote `julia_out.json` (ArchTime's format) and `julia_summary.yaml` into `out/tp/csa16_a3/`. A
flip-flop circuit prints its power-up period's differing names apart here too (as step 15 does); CSA16_A3
has no flip-flops, so nothing prints.

### Step 18. Check Julia against Python

**Why:** The A/B harness `tools/tp_jl_check.py` runs Python's TimedSim and the Julia driver on the same request and
compares every energy, count, slack, arrival and F3 value. Do it after anyone changes `lib/tp_sim.py` or
`TpJulia.jl`; otherwise it is not needed.

**Type** (in the terminal; from any folder, after step 1):

```
$PY tools/tp_jl_check.py $SIMLIB/dsp/km_signed/csa16_a3.yml $SIMLIB/Testbenches/TST_CSA16_A3/VerilogSpecs/TST_CSA16_A3.yml
```
**You should see** (all 2 lines of the output; it took 4.2 s):

```
tp_jl_check: CSA16_A3 1128 periods - python 0.45 s, julia wall 2.52 s (sim 0.682 s)
TP_JL CHECK PASS: 0 differences at relative 1e-9
```
**What it means:** The last line must say `0 differences`: every number agrees with Python's to a relative difference of
10^-9^ - the same bar as `--swift check` (step 13). If the request file is stale for this netlist+bench,
the harness says so and names the command that regenerates it (step 9).

## 8. When something goes wrong



| What you see | What it means | What to do |
| ------------------------ | ------------------------ | --------------------------- |
| `ModuleNotFoundError` or `No module named ...` | Python was started from the wrong place, or not the `PY` one. | Do step 1 again, then type the command exactly as shown, starting with `$PY`. |
| `No such file or directory` for a `.yml` file | A path is mistyped, or `SIMLIB` is not set. | Do step 1 again; check the path with `ls`. |
| The inventory or the run stops naming a cell without data | A leaf cell has no measured delay and energy. | The cell must be characterized first: `docs/procedures/timing_power.md` rule 1. |
| `tp_swift: building ArchTime` | ArchTime is being compiled (first use, or after its source changed). | Wait up to a minute; nothing to do. |
| `ArchTime build failed` | The Swift compiler is missing or the source has an error. | Do step 3; if it passes, report the error printed. |
| `F3 ... N differences` with N > 0, exit status 1 | The timed simulation gave a different value from `Struct`: a tool error or a timing fault. | Do not use the results; report it (`docs/procedures/timing_power.md` rule 3). |
| `Swift check: N differences` with N > 0 | Python and Swift disagree (one was changed without the other). | Use the Python results (no `--swift`) until they agree again (section 3.1 of the procedure). |
| `tp_jl_check: ... is stale ...` | The request file `out/tp/<cell>/archtime_in.json` does not match this netlist+bench (written for another one, or the files changed). | Regenerate it: run step 9's command; the Python export writes the request (section 7). |
| A negative setup or hold slack | That register fails at this clock period. | A design problem, not a tool problem: look at that flip-flop's path. |

## 9. Where to read more

- `docs/procedures/timing_power.md`: the one document for this procedure: the rules of the simulation (how
  delays, energies, clock halves and checks are computed), all commands, the Swift port (section 3.1) and the
  Julia port (section 3.3);
- `docs/README.md`: the CarrySave documentation's entry point;
- `/home/martin/IC_Design/Testbenches/NgSpice/SimLib/docs/StaticAnalysis_101.md` and
  `/home/martin/IC_Design/Testbenches/NgSpice/SimLib/docs/Power_Estimation.md`: how gate delay and energy are
  measured and used.

