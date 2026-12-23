# Power estimation from digital simulation

This file brings together everything about estimating the power of
std28 digital circuits from an iVerilog or Swift simulation, calibrated
against SPICE. It replaces, as the current reference, seven older files.
They are still in place; Appendix C maps each of their sections to the
section here that now covers it.

- **Current as of:** 2026-10-15 (SimLib 37d0d4b); §7 and the notes that
  refer to it added 2026-10-23.
- **Async cells: the approach is §7.** §7 states, step by step, how the
  power of async (combinational) cells is to be estimated, as agreed on
  2026-10-23: each cell's energy per input transition from the gate table,
  linear in each output's load. The code doesn't follow it yet: it still
  uses the toggle and class models of §6, which §7 replaces. Passages that
  describe today's code say so and point to §7.
- **Units used throughout:** capacitance in fF, energy in fJ or fF·V²,
  power in µW. VDD = 0.8 V and PER = 100 ps unless stated.

## Overview

**What it does.** A SPICE simulation of a large digital block is slow. A
digital (event-driven) simulation is fast but has no notion of energy. The
estimator bridges the two:

1. Each standard cell is measured once in SPICE.
   - **Async cells (§7):** the energy of every input transition, as a line
     of the gate table, linear in each output's load.
   - **Flip-flops (§5):** equivalent capacitances, solved from SPICE
     windows.
2. A design is simulated in iVerilog or Swift. Every node change is
   recorded.
3. The changes are charged:
   - **an async instance's input transition:** its line, which includes
     the energy of driving its output loads (§7, step D3);
   - **every other net change:** ½·C·VDD², where C comes from a per-net
     capacitance table built from the cell values, plus wiring (§3).
4. The energy over a window, divided by the window length, is the power.
   Each characterized cell instance adds its static (leakage) power: for
   an async cell, its leakage in each input state × the time spent in it
   (§1.5, §7 step E1).

**Status:** today's code charges async cells by the toggle and class models
of §6, and charges every net ½·C·VDD², including the nets async cells drive.
§7 marks which of its steps exist.

**Library characterization** is being formalized and automated, so that a
new library in another technology can be characterized with as little
designer direction as possible (§14).

**Why.** The goal is RTL-level power minimization: finding flip-flops whose
clock rarely matters and swapping them for self-clock-gated versions, and
estimating the power of datapath blocks such as the CLA2/CLA4 adders. The
estimate has to be good enough to rank alternatives and to give a block
total within a few percent of SPICE.

**How the pieces fit:**

```text
 xschem schematic ──netlist──► SPICE (.spice) ──ngspice──► .raw
        │                                                   │
        │                              Measure ▾ → Power (SPICE)   ── ground truth
        │                                                   │
        │                    characterize_cell_power.py ◄───┘  (async cells)
        │                    solve_spice_calibration.py ◄───┘  (flip-flops)
        │                                   │
        │                                   ▼
        │                    PowerConfig/_cell_capacitances.yml   (per cell type)
        │                                   │
        └──netlist──► Verilog ──► CircuitLib/*.yml ──► init_static_capacitance.py
                         │                                    │
               iVerilog / Swift run                           ▼
                         │                   PowerConfig/<Top>/capacitances.yml (per net)
                         ▼                                    │
          VCD ──vcd2swift──► TB_<Top>Map/Chngs.json ──────────┤
          (Swift: swift_tb.py + pwr_events.py)                ▼
                                          Measure ▾ → Power (digital):
                                          Σ ½·C·VDD² per change, ÷ window
```

**Quick start** (for a design whose cells are already characterized):

1. `vy run_sim_ui.py <Top>`
2. Simulator: **iVerilog**, then **Run Simulation**.
3. **Measure ▾ → Power…**: tick the instances, set **Start after** and
   **N periods**, and choose **ALL**.
4. The first time, the capacitance table is built automatically. If the
   table is out of date, click **Regenerate Now**.
5. For comparison, run the same stimulus in SPICE with **Probe Power** on
   the same instances, and use **Measure ▾ → Power…**.

### Topics

1. [Energy model](#1-energy-model): ½·C·VDD² per change, power, ALL vs
   REGS.
2. [Pipeline and data files](#2-pipeline-and-data-files): netlists,
   CircuitLib, change lists, `PowerConfig/`; **how long a run takes**
   ([§2.4](#24-how-long-a-run-takes-tst_cmplx_fltr3e-g23-2026-12-11)); **running iVerilog from a script**
   ([§2.5](#25-running-iverilog-from-a-script-toolsiv_runpy)); **counting power during the run**, the default
   for iVerilog since 2026-12-18 ([§2.6](#26-counting-power-during-the-run-count-power-since-2026-12-18)).
3. [The net capacitance table](#3-the-net-capacitance-table): pins,
   wiring, internal capacitances, buses.
4. [SPICE ground truth](#4-spice-ground-truth): supply and behavioural
   probes, Ceq, event counting.
5. [Flip-flop (sync cell) calibration](#5-flip-flop-sync-cell-calibration):
   `spice_calibration.yml`, the solver, REGS values, reuse.
6. [Async cells, current implementation: toggle and class models](#6-async-cells-current-implementation-toggle-and-class-models):
   what the code does today for combinational cells; replaced by §7.
7. [Algorithm: power of async circuits from an iVerilog run](#7-algorithm-power-of-async-circuits-from-an-iverilog-run):
   **the agreed approach for async cells**, step by step.
8. [Power models per design](#8-power-models-per-design): which cells run
   as class models (today's code).
9. [Stimulus](#9-stimulus): Coverage testbenches.
10. [Running an estimate](#10-running-an-estimate): the Measure dialog,
    Activity Report, results.
11. [Swift simulator](#11-swift-simulator): the adapter and synthesized
    class events.
12. [Roadmap: done and to do](#12-roadmap-done-and-to-do).
13. [How good is it: accuracy and limitations](#13-how-good-is-it-accuracy-and-limitations).
14. [Library characterization: formalize and automate](#14-library-characterization-formalize-and-automate).

Appendices: [A. Files and tools](#appendix-a-files-and-tools) ·
[B. Glossary](#appendix-b-glossary) ·
[C. Where the old documents' content went](#appendix-c-where-the-old-documents-content-went)

---

## 1. Energy model

### 1.1 Energy per change

The dynamic power of a CMOS circuit is dominated by charging and
discharging node capacitances. The estimator charges every recorded change
of a node:

```text
E_change(node) = ½ · C(node) · VDD²
```

- **Why ½ also on a fall.** The supply delivers C·VDD² on a rise: half is
  stored on the node, and half is dissipated on the way. On a fall it
  delivers nothing; the stored half is dissipated. Over a run, a node rises
  and falls the same number of times. So charging ½·C·VDD² per change, in
  either direction, gives the right total. The textbook form
  P = α·C·VDD²·f counts full cycles; counting single edges needs the ½.
- **Clock gating falls out naturally.** Only changes that actually happen
  are charged. A gated flip-flop whose internal clock stops toggling costs
  nothing for the missing edges.
- **Equivalent capacitance.** Every energy is stored as a capacitance C with
  E = ½·C·VDD². That includes the internal energy of a cell and the
  energy of a whole class of input changes (§6). This keeps one formula and
  one table format for everything. A single fitted value can come out
  negative; only sums over a run have meaning (§6.3).

History: until 2026-08-10 the digital path used E = C·VDD² per change,
which doubled every estimate. The ½ was added in 6b9e579. The verilogParse
copy of `docs/Power_Minimize.md` still had the old formula in one place until
2026-10-15.

### 1.2 Power over a window

(Plus leakage, §1.5.)

```text
E_window = Σ over changes with t_start ≤ t < t_end of ½·C·VDD²
P        = E_window / (t_end − t_start)
Iavg     = P / VDD
Ceq      = E_window / VDD²
```

- The window is **half-open**, so consecutive one-period windows never count
  an edge twice.
- Times in the change list are in **PER units**. The window is entered as
  *Start after* (in PER, ps, ns or µs) plus *N periods*.

### 1.3 Which changes are charged, and where

A net crosses hierarchy levels: the same physical wire is `A` in the parent
and a port of every child it enters. The digital dump records it at each
level. The estimator has to charge it **once**, at the right capacitance:

- **id_code dedupe.** Every record of one physical net carries the same
  `id_code` (the VCD identifier). Records with the same id_code and time
  are one physical transition.
- **Shallowest scope.** Of the occurrences inside the selected subtree, the
  shallowest one is charged. Its capacitance is looked up there. If the
  capacitance there is zero, the lookup walks up through ancestors with the
  same id_code (`_cap_for_idcode_at_or_above`).
- **Child ports are zero.** In every scope below the top DUT, a port node's
  capacitance is zero (§3.5). Its load is counted once, in the scope that
  owns the net.
- **Data inputs of a child aren't the child's energy.** A child's data input
  is charged by the driver in the parent, not by the child's supply. When a
  child is selected on its own, its data inputs are skipped. Clock inputs
  (`CLK`, `CP`, `CN`) count, because the child's clock buffer draws that
  energy.
- **The initial snapshot is not a transition.** A VCD starts with a
  `$dumpvars` snapshot of every signal. Each id_code's earliest record is
  dropped (verified on real dumps: every id_code's first record is at the
  same instant).
- **Bus nodes** are charged once per flipped bit (§3.6).

The result for a selected instance is the sum over its whole subtree. A
parent's figure equals the sum of its children's figures plus its own nets.
That is the hierarchical self/total power tree described in the original
concept, computed on demand instead of being written to a file.

**Under §7:** a net driven by an async instance is not charged here. Its
energy is in the driving instance's line (§7, step D4), and the changes of
nodes inside an async instance aren't charged either. The rules above then
apply to the other nets: those driven by testbench inputs, ideal drivers
and flip-flops (§7, step D5). Today's code still charges every net here.

### 1.4 ALL vs REGS

The Measure dialog has a **Model** choice:

- **ALL** — every node is charged. This gives the absolute power of a block,
  the number to compare with SPICE.
- **REGS** — a flip-flop-centred view, used to rank flip-flops as
  clock-gating candidates:
  - Only nodes named `CLK`, `CLKB`, `CP`, `CN` or `STATE` are charged, and
    only when their own scope is a real `circuit=sync` standard cell.
    Wrapper nodes that merely share those names don't count.
  - `STATE` uses a larger, separately calibrated value,
    `regs_total_capac`. It absorbs the energy that ALL charges separately
    on the flip-flop's `D`, `QP1` and `QN1`, which doesn't change with
    gating. So clock + state alone still give the instance's true power.
    For example, in TST_DR_3X2 `STATE` has `total_capac` 14.03 fF and
    `regs_total_capac` 35.03 fF; the 21 fF difference is D + QP1 + QN1.
  - Class-model `E_*` nodes of async cells are charged in both modes.
  - REGS doesn't model combinational logic. Use it to compare flip-flops
    with each other or with their gated variant, not to sum a whole design.

A flip-flop clock net shared by several flip-flops is charged at every
`circuit=sync` scope that sees it. So selecting a parent gives the same REGS
power as summing its flip-flops one at a time. This was fixed on 2026-09-02
(6d7005b). For TST_CNTRM8 both give 456.99 µW, where the parent selection
had read 365.58 µW. The older notes' warning to "measure shared-clock
flip-flops one at a time" is obsolete.

### 1.5 Leakage

Each characterized cell has a static power, `leakage_w.mean` in
`_cell_capacitances.yml`, measured by `characterize_leakage.py` (§6.7).
For a selected instance:

```text
P = E_window / (t_end − t_start)  +  Σ over cell instances in its subtree of leakage_w.mean
```

- The class and toggle energies have the leakage taken out (§6.7), so it
  is counted once, and they no longer depend on the PER they were measured
  at.
- The mean is over the cell's input states, not weighted by the time the
  design spends in each; `by_state` is stored for that refinement.
- Measurements.yml gives `dyn_w` and `leak_w`; `pwr_w` is their sum and
  `ceq_f` is switching only. The Power Hierarchy report gives `leak_w` per
  instance.
- Flip-flops have `leakage_w` too (§5.7), and their calibrations are solved
  with it taken out.
- **Under §7 (step E1):** an async instance's leakage is the gate table's
  `leakage_nW` in each input state, multiplied by the time the instance
  spends in that state within the window. That replaces the mean above,
  which is today's code.

TST_CLA16: the cells' leakage sums to 36.9 µW; a whole-design `.op` at 18
random input vectors gives 35.9 µW (33.6–38.6).

---

## 2. Pipeline and data files

### 2.1 From schematic to change list

1. **Netlists.** `vy run_sim_ui.py <Top>` netlists the xschem schematic to
   SPICE (`<proj>/<Top>.spice`) and to structural Verilog
   (`<proj>/<Top>.v`), from the same schematic.
2. **Circuit model.** The verilogParse pipeline (`parse_ast.py`,
   `module_index.py`) turns each Verilog module into
   `TwosCmplt/Resources/CircuitLib/<Module>.yml`. This holds the ports with
   their widths, the declarations, and the instances (`behav_blcks`) with
   positional port connections. The Swift simulator and every power tool
   read the hierarchy from here.
3. **Simulation.**
   - **iVerilog:** `makeTB.py` builds `TB_<Top>.v` from the specs in
     `Resources/IVerilogSpcs/<Top>.yml`, runs `iverilog`/`vvp`, and writes
     `~/.xschem/simulations/<top>_tb.vcd`. With *Count Power* (the default, §2.6) the VCD goes through a pipe
     into `vcd_count`, which writes the change counts to `DumpDir/TB_<Top>Counts/`, and the VCD on disk holds only
     the displayed nodes.
   - **Swift:** writes `<Top>Map.json` and `<Top>Chngs.json` to
     `Resources/DumpDir/`.
4. **Change list.**
   - **iVerilog:** `vcd2swift.convert()` turns the VCD into
     `TB_<Top>Map.json` and `TB_<Top>Chngs.json` in `DumpDir`. The
     conversion is skipped when they are newer than the VCD. After a counted run there is no change list: the
     power is computed from the counts (§2.6), and only `TB_<Top>Map.json` and the counts' `occ.json` are written.
   - **Swift:** `lib/swift_tb.py` converts the Swift dump into the same
     layout, as `SW_TB_<Top>…` (§11).

### 2.2 The change-list layout

**`Map`** lists, per module type, its node names in index order: io_ports
first, then declarations, then VDD/VSS. A multi-bit node is listed as
`{name, nbits}`.

**`Chngs`** holds one record per value change:

```yaml
- circIndxs: [0, 0, 3]   # which instance (scope)
  nodeIndx: 7            # which node of that scope's module
  value: 1               # integer; a bus is one record with the whole value
  updTm: 12.5            # time in PER units
  nbits: 1
  capac: 0               # unused
  id_code: '%'           # VCD identifier = physical net identity
```

**`circIndxs`** is the instance path as indices:
- `(0,)` is the implicit testbench;
- `(0, 0)` is the DUT;
- `(0, 0, i)` is the DUT's i-th instance, in `behav_blcks` order, and so
  on down.

`capacitances.yml` uses the same keys. `power_utils.walk_hierarchy`,
`build_inst_paths` and `inst_path_to_circ_indxs` convert between instance
paths (`vdut.CLA1_0`) and circIndxs.

**Buses.** A vector signal is **one** record per change, with the whole
value. It is not one record per bit; an older description said otherwise.
vcd2swift maps x/z to 0. Some nodes have `nbits: 40`; they are string
parameters such as `circuit="async"`, not buses.

### 2.3 The `PowerConfig/` folder

| Path | Written by | Content |
|---|---|---|
| `PowerConfig/_cell_capacitances.yml` | `characterize_cell_power.py --apply`, `solve_spice_calibration.py --apply` | Per standard-cell type: `input_capacitances_f`, `input_internal_capacitances_f`, `output_internal_capacitances_f`, class `E_*` values (`capacitances_f`), `regs_total_capac_f`. Farads. Shared by every design. |
| `PowerConfig/<Top>/input_capacitances.yml` | `generate_default_input_capacitances.py` | Per module and pin, a 2 fF placeholder. Calibrated cells override it from `_cell_capacitances.yml`. |
| `PowerConfig/<Top>/wiring_capacitances.yml` | `init_static_capacitance.py` (first run), `solve_spice_calibration.py --apply` | Per (circIndxs, node), explicit wiring or solved internal values (fF). The old flat 5 fF placeholder is treated as "no value". |
| `PowerConfig/<Top>/capacitances.yml` | `init_static_capacitance.py` | Per (circIndxs, node): `sink_capac`, `wiring_capac`, `driver_capac`, `total_capac`, `nbits`, `regs_total_capac`. This is the estimator's table (§3). |
| `PowerConfig/<Top>/spice_calibration.yml` | scaffold auto-generated, then you plus the Calibration Window | Flip-flop calibration windows and unknowns (§5). |
| `PowerConfig/TST_<CELL>/power_classes.yml` | `characterize_cell_power.py` (`init_spec`) | Async-cell spec: traces, loads, classes (§6). |
| `PowerConfig/TST_<CELL>/transition_energy.yml` | `characterize_cell_power.py` | Measured per-class and per-pair energies, fit statistics. |
| `<NgSpice>/<Top>/power_models.yml` | `characterize_cell_power.py`, or you | Which cells run as class models (§8). |
| `<NgSpice>/<Top>/Measurements.yml` | Measure dialog | Saved SPICE (`power`) and digital (`power_digital`) results. |
| `<NgSpice>/<Top>/power_meas_debug.log` | Measure dialog | Per-measurement trace: windows, event counts, n_events. |

---

### 2.4 How long a run takes (TST_CMPLX_FLTR3E, g23, 2026-12-11)

A large bench, measured from the main window (*Run*, then *Measure → Power*). Each phase's time is the one
run_sim_ui stores in `<proj>/status_times.yml` (it uses them for the status line's "~N s left"); the files'
times agree. The bench: TST_CMPLX_FLTR3E, 1,032 periods of 1000 ps, a netlist of 44,937 scopes and 220,815 nodes
(275,163 bit names when flattened, §3.6).

| Phase (status_times.yml key) | Time | What it does |
|---|---|---|
| `updating_models` | 121.6 s | the verilogParse pipeline brings the Verilog models / CircuitLib up to date |
| `generating_verilog_netlist` | 0.4 s | the structural Verilog netlist |
| `run_iverilog` | 94.8 s | iverilog + vvp: the 393 MB VCD `~/.xschem/simulations/tst_cmplx_fltr3e_tb.vcd` |
| `converting_vcd` | 212.4 s | `vcd2swift.convert()`: `TB_<Top>Chngs.json` (6.99 GB) and `.npz` (888 MB) in `DumpDir` |
| `computing_digital_power` | 204.2 s | *Measure → Power*, ALL, a window of 16 periods (8–24) |
| total | about 633 s (10.6 min) | |

**Counted, since 2026-12-18 (g22, §2.6):** `run_iverilog` 70.4 s with the counter running beside vvp, no
`converting_vcd`, and power from the counts 15.3 s for the whole Power Hierarchy report (all 44,937 instances) plus
about 36 s once per session for the capacitance tables; the counts on disk 178 MB.

Rebuilding the capacitance table (`vy init_static_capacitance.py --top TST_CMPLX_FLTR3E`, §3.7) took another
3.5 min (73 s computing, about 136 s writing the 44.8 MB YAML) until 2026-12-22; nearly all of it was waste, see
"The capacitance table" below. The VCD conversion and the power computation are
the slow parts; the change list on disk is 18 times the VCD's size.

**What sets the time of an iVerilog run (TST_CMPLX_FLTR5, g22, 2026-12-22).** Not the number of saved nodes: iVerilog
calculates every node whether it is saved or not. Runs of 300 periods, vvp (the program that does the simulation) only,
plus about 13 s of compiling:

| Run | PER 500 ps | PER 2500 ps |
|---|---|---|
| nothing saved | 53.9 s | 37.2 s |
| only the top level's nodes saved | 54.0 s | not run |
| *Count Power* (every change is written to the counter) | 76.6 s | 52.5 s |

So *Count Power* adds about 41 %, and saving a few nodes nothing measurable. The 500 ps runs take longer because this
filter does not settle within 500 ps: its outputs are then wrong and keep changing (49.1 against 28.1 million recorded
changes in 300 periods). While a run is going, the status line shows the period it has reached and the time left, read
from the waveform file it is writing (`lib/vcd_progress.py`).

**The capacitance table (2026-12-22).** The first Measure → Power of a design builds `PowerConfig/<TB>/capacitances.yml`.
For TST_CMPLX_FLTR5 (62,540 instances, a 61 MB file) that took 384 s, nearly all of it reading each cell's file once per
instance and writing the YAML. It now takes about 10 s with the same file, byte for byte (`lib/cap_yaml.py`), and reading
the table about 1 s instead of 17 s. The power calculation after it (two circuits, 16 periods, from the counts): 35 s before,
now 12 s the first time in a session and 6 s after that, with the same power.

### 2.5 Running iVerilog from a script (`tools/iv_run.py`)

**What it is for.** Measuring iVerilog run times for the architectural timing/power tables (CarrySave
`docs/procedures/timing_power.md` §3.5), and running a simulation when the designer asks for one, without the main
window (designer, 2026-12-12; otherwise simulations are run from the main window's *Run Simulation*).

**What it does.** For each test bench named, the steps of *Run Simulation* in the same order, with the same code:
1. the structural Verilog netlist from the bench's schematic, `<NgSpice>/<TB>/verilog/<TB>.v`;
2. the cell models the netlist uses brought up to date (`updating_models`, §2.4: 0.7 s when nothing changed,
   about 2 min after a library change);
3. a stop if a cell has no Verilog module, or an instance is analog;
4. the verilogParse pipeline (`gen_verilog_tb.py --ensure-tb`);
5. the stimulus `<NgSpice>/<TB>/VerilogSpecs/<TB>.yml`, restored from the checked-in
   `SimLib/Testbenches/<TB>/VerilogSpecs/<TB>.yml` if missing; if the two differ it prints run_sim_ui's warning and
   uses the folder's file (copy the checked-in one over it to run the verified stimulus);
6. the main window's own choices, made by its own methods: which cells run as power models (`<TB>/power_models.yml`,
   or every cell with class capacitances), and what is saved in the VCD (Save All Nodes in `<TB>/save_prefs.yml`;
   otherwise the displayed nodes, `<TB>/verilog_display_nodes.yml`, and, with *Count Power* off, the digitally probed instances,
   `<TB>/probes.yml`);
7. `makeTB.py` (iverilog compile + vvp simulation, writing `~/.xschem/simulations/<tb>_tb.vcd`), timed as the window
   times it for `<TB>/last_sim_time.yml` (wall and CPU time of that one process).

It writes a START and an END line to `<TB>/verilog/sim.log`, one RESULT line per bench, and a summary table. It opens
no viewer, converts no VCD and computes no power (that is *Measure → Power* in the window, §10). It doesn't write
`last_sim_time.yml` or `status_times.yml`. A viewer left open on the same bench warns that its waveforms are out of
date, because the VCD was rewritten. Exit status 0 when every bench ran, 1 otherwise; one bench failing doesn't stop
the others.

**How to call it** (from SimLib; `<TB>` is the bench folder's name under `/home/martin/IC_Design/Testbenches/NgSpice`):

```
vy tools/iv_run.py TB [TB ...]
```

**Example** (g23, 2026-12-12):

```
$ vy tools/iv_run.py TST_CSA16_A3
[    0.1 s] TST_CSA16_A3: netlist /home/martin/IC_Design/Testbenches/NgSpice/TST_CSA16_A3/verilog/TST_CSA16_A3.v (0.1 s)
[    0.7 s] TST_CSA16_A3: cell models (0.7 s)
[    1.0 s] TST_CSA16_A3: pipeline (0.2 s)
[    1.2 s] TST_CSA16_A3: makeTB, 1128 periods, power models 2, dump whole testbench (522 bits)
[    1.7 s] TST_CSA16_A3: RESULT exit 0, wall 0.49 s, cpu 0.50 s, 1128 periods, 0.44 ms per period; error lines 0 []
bench | wall s | cpu s | periods | ms per period
TST_CSA16_A3 | 0.49 | 0.50 | 1128 | 0.44
[    1.7 s] done, 1 ok, 0 failed
```

(The pipeline's own lines, `[gen_verilog_tb] ...`, are printed between these.) "ms per period" = wall time / the
stimulus's periods: 0.49 s / 1,128 = 0.44 ms. Checked against the main window on TST_CMPLX_FLTR3E (g23): 94.44 s from
the script, 94.74 s from *Run Simulation* on 2026-12-11.

**The viewer's own conversion** is a separate step (`vcd_to_dat_files.ensure`, verilogParse). Since 2026-12-22 it converts
only the signals ticked in *Display* (the test bench's own when none is): the Rust program `vcd_filter`
(`TwosCmplt_Lib/src/bin/vcd_filter.rs`, built by `cargo build --release --bin vcd_filter`) copies them out of the VCD
into a small one, which is then converted. A signal ticked later is copied out then, and added to `catalog.json` in the
viewer's data folder. TST_CMPLX_FLTR5, VCD of 1,782 MB with every node, 16 displayed signals: 5.9 s and 0.09 GB of
memory. Where `vcd_filter` is not built, every signal is converted as before, and the terminal says so. Test:
verilogParse `tests/test_vcd_ensure.py` (the same result as converting everything).

### 2.6 Counting power during the run (Count Power, since 2026-12-18)

**Count Power is used by iVerilog only.** For any other simulator the main window greys the check box out and its
tooltip says why; the setting is kept for the next iVerilog run.

| Simulator | Count Power | Where the power comes from |
|---|---|---|
| iVerilog | used | On: the changes of every net bit are counted during the run, and the waveform file (VCD) holds only the displayed nodes (all with *Save All Nodes*). Off: every change goes into the VCD, which can be very large and is converted after the run. Then *Measure → Power* |
| Arch Sim + Timing | ignored | Always calculated as part of the run, over the periods entered when it starts (below): *Disp Meas → Arch Power Tree* |
| Arch Sim | ignored | None: use Arch Sim + Timing |
| Swift | ignored | The changes Swift records itself, then *Measure → Power* |
| Spice | ignored | The simulated currents, then *Measure → Power* |

**The periods of an Arch Sim + Timing run** (since 2026-12-22). *Run Simulation* and *Run Again* first ask for the start
period and the number of periods the power is counted over, or *Whole run*. They are the *Start after* and *Analysis
Interval* of *Measure → Power*, and a change in either place is proposed in the other, so the two powers cover the same
periods; an entry that is not a whole number of periods (1.9 PER) is rounded for Arch Sim. The whole run is still
simulated and its timing checked. Compare powers only over the same periods: TST_CMPLX_FLTR5 (impulse at period 41)
takes 56.3 mW over periods 45 to 76 and 39.8 mW over the whole run of 1,066 periods; iVerilog gives 75.7 and 47.0 mW.

**What it is for.** The power of a large circuit without writing, converting and reading back every node change
(§2.4: TST_CMPLX_FLTR3E spends 119.9 s converting and 197.2 s computing 16 periods of power after a 91.1 s run).
Plan `~/.claude/plans/i-would-like-to-sorted-cupcake-of-c4c27f9c-0de3-46c5-9434-990d7cc309c7.md`.

**Why the result is the same.** Every change is charged ½·C·VDD² (§1.1), and C depends only on the net and bit,
never on the time. So the energy over a window is ½·VDD² · Σ over nets and bits of C × (number of changes in the
window): only the counts are needed. They are counted by the rules of §1.3 and `_compute_digital_power_core`:
all records of a signal at one instant are one change (value before the instant xor last value at it); x and z
are skipped; a signal's first value is not a change; a bus is counted per bit, and per instant for a node that the
capacitance table does not hold as a bus. The power of every instance is then computed exactly as before (shallowest
scope, walk-up, ports, REGS), once per signal instead of once per change. **Which subcircuit dissipates the power**
comes out as before: Measure → Power per instance, and the Power Hierarchy report (every instance, largest first).

**How.**
1. *Count Power* (check box beside *Save All Nodes*, saved as `count_power` in `<TB>/save_prefs.yml`; **on by default**
   since 2026-12-18 except for a bench with its own `PowerConfig/<TB>/spice_calibration.yml`; iVerilog only;
   `tools/iv_run.py TB --count` for one run) makes `run_sim_ui` call verilogParse `makeTB.py ... --count-power DIR
   --count-frame F --count-start S`.
2. `makeTB.py` (template `runCountTmplt`, verilogParse `lib/testBenchTmplts.py`) dumps the whole testbench into a
   FIFO, `~/.xschem/simulations/<tb>_tb.vcd`, read while vvp runs by the Rust program **vcd_count**
   (`/home/Dropbox/programming/Rust/TwosCmplt_Lib/src/bin/vcd_count.rs`, built by `cargo build --release`; test
   `tests/vcd_count.rs`). It writes the counts to `DIR` = `DumpDir/TB_<TB>Counts/` and a VCD of only the displayed
   nodes (the `--dump` list; the top schematic's own nodes when none is displayed; all with *Save All Nodes*), which takes
   the VCD's place for the viewer. Probed instances are not in it since 2026-12-22: their power comes from the counts.
   It holds an instant only when a kept node changes, one more per period (the status line's progress), and the last one.
3. Counts are kept per **frame** of F periods (`count_frame` in `save_prefs.yml`, default 1 since 2026-12-22, 16 before) whose edges start at
   S = the fraction of a period of the Measure Power dialog's *Start after* (1.9 gives 0.9, 1.9, 2.9, ...; else 0). Files: `header.json` (timescale, the `$var` list,
   each signal's width and first bit number, the frames), `frame_ptr.u64`, `bit.u32`, `count.u32` (per frame, the
   bits that changed and how often), `sig_ptr.u64`, `sig.u32`, `sigcount.u32` (per frame, the instants at which
   each signal changed). Changes before S go to one frame, -1.
4. At the first Measure → Power, `_load_digital_chngs` uses the counts when `header.json` is not older than the VCD:
   verilogParse `vcd2swift.index_counts` writes `occ.json` (each signal's scopes, the same as in `TB_<TB>Chngs.npz`)
   and `TB_<TB>Map.json`, and `lib/count_chngs.py` (`CountChngs`) gives the counts of a window.
5. **The window is whole frames**: the nearest frame edges to the dialog's window are used. With frames of one period
   that is the window asked for, unless its start has another fraction of a period than *Start after* had when the
   simulation ran (42 after a run with 1.9 gives 41.9); the result window then has a note with both. A frame of one
   period costs no simulation time against 16, only disk: 216 against 44 MB of counts for 200 periods of
   TST_CMPLX_FLTR5 (2026-12-22); only the window's part is read.

**Not available from counts:** waveforms of nodes that were not displayed (inside a probed instance too); windows finer than a frame
(set `count_frame` smaller and run again); the flip-flop calibration of a testbench with its own
`spice_calibration.yml` and the Activity Report, which read the change list (run with Count Power off).

**Checks (2026-12-18, g22).** Counts against the change list of the same run, every net bit, whole run: 0
differences on TST_CSA16_A3 (267,810 changes), TST_LDI_RSNTR4 (9,627,208) and TST_CMPLX_FLTR3E (49,176,719). Power of
every instance (Power Hierarchy report, ALL mode) from the counts against the change list, over the same whole frames:

| Bench | Window (PER) | Instances | Differing > relative 1e-9 | Top instance | VCD conversion + power, change list | Power, counts |
|---|---|---|---|---|---|---|
| TST_CSA16_A3 | 1.9-1121.9 | 39 | 0 | 57.5034 µW | 0.7 + 1.3 s | 0.2 s |
| TST_LDI_RSNTR4 | 1.9-305.9 | 12,231 | 0 | 10,204.3201 µW | 55.6 + 114.1 s | 6.9 s |
| TST_CORDIC4 | 1.9-513.9 | 6,913 | 0 | 8,748.1031 µW | 35.4 + 66.7 s | 2.4 s |
| TST_CMPLX_FLTR3E | 16-32 | 44,937 | 0 | 53,094.1878 µW | 119.9 + 42.7 s | 15.3 s |

TST_CMPLX_FLTR3E's power times are after the leakage-sum fix of the same day (before it: 100.9 s and 81.0 s; each
instance's leakage summed over all leaf cells, 149 s of 205.6 s profiled); its counts time excludes loading the
capacitance tables (about 36 s of YAML once per session, already loaded by the change-list run before it). Running the
counter: vvp alone 52.41 s, writing the VCD file 72.74 s, through the FIFO into vcd_count 70.39 s (1,032 periods);
vcd_count on the saved 393 MB VCD 8.75 s. Counts on disk 178 MB against 7.88 GB of change list.

**Against Arch Sim + Timing (2026-12-18, g22).** TST_CMPLX_FLTR3E, periods 1-1032 (period k from the falling CLK edge
at k·PER, Arch Sim's 1,031 charged periods), dynamic power (leakage left out; it agrees: 14.9 against 14.5 mW). iVerilog
from the counts of its last full VCD (2026-12-11), twice: every change, and only settled changes (`vcd_count --settled`:
a bit counted once per half period whose end value differs from its start, as Arch Sim charges at most one transition
per net per half; the power models' E_* class toggles keep every change). Arch Sim from CarrySave
`out/tp/cmplx_fltr3e/power_tree.yaml` (2026-12-12). Changes per bit in the window: 49,176,480, of which 35,047,168 settled
(28.7 % glitches).

| Block (cell) | Arch Sim µW | iVerilog settled µW | iVerilog all µW | glitches, share of all | settled / Arch Sim |
|---|---|---|---|---|---|
| CXRG0, CXRG1, CXRG3, RG2 (CMPLX_REG2, each) | 2,791-2,879 | 2,550-2,650 | 3,416-3,596 | 24-28 % | 0.91-0.92 |
| CXCS0-3 (CX_CSA2M2, CX_CSA2MC2, CX_CSADD2) | 111-181 | 63-78 | 70-87 | 10-11 % | 0.41-0.57 |
| BUF_0 (BUF20_1X1, two) | 17-19 | 17-18 | 17-18 | 0 % | 0.96-0.97 |
| **DUT** | **12,011.9** | **10,875.4** | **14,660.5** | **26 %** | **0.91** |

Without glitches the two agree to 9 % on the DUT and on each CMPLX_REG2 (within the 10 % of CarrySave
`docs/procedures/timing_power.md` rule 7); glitches add 3.79 mW (26 % of iVerilog's dynamic power), most in the
KM_COEFF_MUX3 multipliers (1.77 mW) and the CLA24 adders (0.67 mW) inside CMPLX_REG2, which Arch Sim does not model
(rule 2). The carry-save blocks CXCS0-3 differ by about 2× (inferred, not measured: iVerilog sees their cells' outputs
only, Arch Sim expands them into EXOR_3X1 and AB_AC_BC gates with their own internal energy). The 2026-12-11 gap (30.3
against 12.0 mW) compared iVerilog's total with Arch Sim's dynamic power over different windows: 14.7 + 14.5 mW leakage.

## 3. The net capacitance table

**Under §7,** an async instance's output net needs only its load C_L
(§7, step B2): wiring + the input pins on the net + capacitors on the net.
The internal terms below (C_in_int, C_out_int) belong to today's toggle
model (§6.2), which §7 replaces. The table is still what charges the nets
that async cells don't drive (§7, step D5).

`vy init_static_capacitance.py --top <Top>` builds
`PowerConfig/<Top>/capacitances.yml`. It needs `input_capacitances.yml`
first (`vy generate_default_input_capacitances.py --top <Top>`). The UI runs
both automatically the first time a digital power is measured for a new
design.

### 3.1 What a net's capacitance is made of

For every node of every scope:

```text
total_capac = wiring + sink + driver
sink        = Σ over input pins on the net  (C_pin + C_in_int)
driver      = Σ over output pins driving it  C_out_int
```

- **Fan-out.** Loads and drivers are found by walking CircuitLib. Each
  instance's positional port list is matched to the child module's
  io_ports (`power_utils.build_load_table`, `build_driver_table`). Both the
  full (`direct: Input:`) and the minimal (`decls kind: Input`) CircuitLib
  shapes are handled. Supplies are skipped.
- **Input pins (`C_pin`).** The input capacitance of each receiving pin.
  For calibrated cells it is measured in SPICE (§6.5) and taken from
  `_cell_capacitances.yml`. Otherwise it is the 2 fF placeholder from
  `input_capacitances.yml`.
- **Internal input energy (`C_in_int`).** For toggle-model cells (§6.2):
  the cell's own supply energy per change of that input.
- **Internal output energy (`C_out_int`).** For toggle-model cells: the
  cell's own supply energy per output toggle, charged on the net the output
  drives.

### 3.2 Wiring

Wiring is not extracted yet. The rule, set 2026-12-11 (designer; until then
2 fF + 1 fF × the number of input pins on the net):

```text
wiring = fraction × (input-pin capacitance the net drives)
fraction = 0.6
```

The input-pin capacitance a net drives is the sum over every leaf-cell input
it reaches through the hierarchy (`lib/net_flatten.py`), each the
SPICE-measured `input_capacitances_f` of `PowerConfig/_cell_capacitances.yml`
where one exists.

**`fraction` is set in one place: `PowerConfig/wiring_rule.yml`.** To change
it, edit that number and then rebuild what uses it:

1. iVerilog power: `vy init_static_capacitance.py --top <bench>` for each
   bench (rewrites `PowerConfig/<bench>/capacitances.yml`);
2. SPICE: nothing; the next run with *Simulation → Add Wiring Capacitance*
   on uses the new value (the menu shows it after a restart of run_sim_ui);
3. tp (CarrySave): nothing; the next `tools/tp_run.py` uses it.

An explicit value in `wiring_capacitances.yml` (set by hand or by the
flip-flop solver) is kept. The old flat 5 fF placeholder is replaced by the
rule (`power_utils.WIRING_FRACTION`, read from the file).

**The same rule in SPICE.** The schematic netlist has no wiring, so SPICE
and the digital estimate weren't comparable. **Simulation → Add Wiring
Capacitance** (per project, `spice_wiring.yml`) makes every SPICE run add
the rule as capacitors (`lib/wiring_caps.py`), once per subckt type:

- one capacitor to ground on every net a hierarchical subckt owns, and on
  every net of the flat testbench body;
- none on a subckt's ports (the parent that owns the net has it, as in
  §3.5), and none inside leaf cells (`verilog_primitive = true` in the
  `.sym`, or no `X` instances);
- the capacitor is `fraction` × the input pins of every leaf cell the net
  reaches through the child subckts' ports (a pin without a measured value:
  the 2 fF placeholder, listed in the run's report); a net driving no input
  gets none; bus bits are separate nets with their own fan-out.

The run writes `<Top>_wired.spice` (or `_probed.spice`) and includes it;
`<Top>.spice` stays raw xschem output. SPICE power records carry
`wiring_caps: true/false`. Per-instance values in `wiring_capacitances.yml`
can't be followed by a per-type capacitor; the run warns when there are
any.

TST_CLA16: 391 fF of wiring inside CELL in both. XCELL goes from 415.66 to
711.72 µW (1–129 PER), and the run takes as long (4 m 31 s → 4 m 40 s):
the capacitors add no nodes. One difference remains: the wiring and load
of CELL's own outputs (S, CO, G, P) are in the testbench body. SPICE
charges them to XCELL, the driver; the digital estimate files them under
the testbench scope. Under §7 the energy of driving a load is in the driver's
line, so it sits with XCELL as in SPICE (§7, step F1); today's code still
files it under the testbench.

### 3.3 Placeholders and how to tell

An uncalibrated pin shows `sink 2.0`. An uncalibrated net under the old
scheme showed `total 7.0` (2 + 5). The same number can be real or a
placeholder, and the file doesn't say which. Never copy a value from
`capacitances.yml` into a calibration as "known" without checking where it
came from (§5.3). The estimator warns when a design uses placeholder values
throughout ("Using placeholder capacitances").

### 3.4 Shared cell values

Every value measured for a cell type is stored once, in
`_cell_capacitances.yml`, and used by every design that instantiates the
cell, on its next table build.
- Async cells: pins and internal capacitances (§6).
- Flip-flops: solved values (§5.6).

### 3.5 Port nodes below the top

In any scope below the DUT (`len(circIndxs) > 2`), a node that is one of the
module's ports gets `total_capac = 0`. Its wiring and loads are counted in
the parent, where the net lives. Without this, every hierarchy level would
charge the same wire again.

This is also why zeroing a node by hand is dangerous. It removes the node
for every selection, not just one.

- The estimator's subtree filter already includes or excludes a node by
  which instance is selected. For example, the dummy-load nets `QN2`/`QP2`
  of a flip-flop testbench are in the top scope, so they are counted when
  the testbench is selected and not when only the DUT is.
- Zero a node only when its energy is never wanted. `overrides.zero_nodes`
  (§5) does this for calibration rails.

### 3.6 Nets flattened to bits (since 2026-12-11)

Until 2026-12-11 the table couldn't follow a bus bit by bit (bit, slice and `{…}` connections were not
resolved), so every bit of a bus got one typical input (0.55 fF) plus 3 fF of wiring, 3.55 fF, whatever it drove:
TST_CMPLX_FLTR3E's coefficient-mux select SL[0] (a BUF20_1X1 output, 24 gate inputs) got 3.55 fF instead of
47.3 fF. Now (`lib/net_flatten.py`, plan `~/.claude/plans/flattened-net-capacitance.md`):

- every net is split into single bits, and each bit is followed through the instance ports (whole names, bits,
  slices, concatenations) and plain wiring assigns down to the leaf-cell inputs it reaches;
- its capacitance = those pins (`input_capacitances_f`, plus the plain-gate internal input term) + wiring
  (`fraction` × the pins, §3.2) + the internal output capacitance of the leaf driving it;
- it is charged once, at the bit's **owner**, the shallowest scope it appears in; every other name of the same
  bit (a sub-block's port, a concatenation wire) gets 0;
- a bus entry has `nbits: N` and `bit_capac: [...]` (per bit, lsb first; `total_capac` is their mean), and a
  change is charged the sum of the flipped bits' `bit_capac` (`_nflip` in `run_sim_ui.py`); one-hot selects
  flip 2 bits per change, as expected.

### 3.7 Keeping the table current

The table identifies nodes by index. A schematic edit that adds, removes or
reorders nodes makes an old table charge the wrong nodes.

- At measure time, `_check_capacitance_table_current` compares the table's
  node names with CircuitLib. If they differ, it offers **Regenerate Now**.
  Its dialogs have a **Help** button that opens this section.
- One command does the whole job:

  ```bash
  vy regen_power_testbench.py <Top>                    # regenerate, re-simulate, compare
  vy regen_power_testbench.py --accept-changes <Top>   # the same, keeping changed values
  ```

  In order, it:
  1. rebuilds the CircuitLib entry of every cell the testbench uses whose
     entry is out of date (`module_index.py update-aggregate --roots <Top>`
     in verilogParse, as a Run does). A calibration solves for a cell's
     internal nodes (STATE, CLKB, …); an old entry without them fails with
     "Node name(s) not found".
  2. regenerates the testbench's CircuitLib entry and rebuilds the table:
     `solve_spice_calibration.py --apply` for a SPICE-calibrated testbench,
     otherwise `init_static_capacitance.py`.
  3. compares every (scope, node name)'s `total_capac` and
     `regs_total_capac` with the values before. If anything moved, it lists
     the differences and restores its backups (in
     `~/leftovers-<date>/regen-power-testbench/`), unless `--accept-changes`
     is given. Check the differences first: for a calibrated table, against
     the calibration.
  4. re-runs iVerilog and Swift and compares them
     (`sim_compare.py --update <Top>`, which updates docs/SWIFT_COMPATIBILITY.md):
     the old dumps use the old node indices. `--no-sim` skips this.

  It ends with one line per testbench: regenerated, or not regenerated with
  the reason and the command to run next. Exit code 0 = done, 2 = values
  would change (re-run with `--accept-changes`), 1 = an error.
  - `--dry-run` shows what would move. `--check` only reports whether the
    table is out of step.
  - The UI runs it from **Simulation → Regenerate CircuitLib &&
    Capacitances**, and asks (**Apply These Changes**) instead of needing
    `--accept-changes`.
- Example (2026-10-28): TST_DLUX_7X2_CAL's Swift power was 56 µW against
  iVerilog's 125 µW. Swift's CircuitLib entry for DG_DLUX_7X2 was built on
  2026-10-15 from the old model without STATE, CLKB and L0_IN, so those nets
  were never charged. `pipeline_deps.yml` recorded its source at the retired
  `~/.xschem/ver_lib/`, whose copy never changes, so it was never rebuilt
  (see docs/PIPELINE.md, "Retired source paths").
- `solve_spice_calibration.py --apply` regenerates the table and re-applies
  the calibration overrides. Use it for flip-flop testbenches, because a
  plain `init_static_capacitance.py` run drops `zero_nodes` and
  `regs_total_capac`.

---

## 4. SPICE ground truth

Every calibration and every accuracy claim rests on SPICE measurements made
in the Sim UI.

### 4.1 Probing

- **Supply probe (VCP).** Right-click an instance → **Probe Power**. This
  inserts a 0 V source `VCP_<inst>_VDD` in series with the instance's VDD,
  so `i(vcp_<inst>_vdd)` is exactly that instance's supply current. This is
  the normal probe for real cells.
- **Behavioural probe.** Behavioural models such as `IDL_INV1` carry their
  own internal current-probe source (`i(VPRB1)`), and no series source is
  needed. The sign convention is model-specific.
- **Driver probe for input pins.** In async-cell testbenches each input is
  driven by an `IDL_INV2`. Its output stage is an ideal clamped B-source
  (`BLIM`), so `i(b.<driver>.blim)` is exactly the charge into the cell's
  input pin (§6.5).

### 4.2 Measure ▾ → Power (SPICE)

The window starts at **Start after** (default 1.9·PER, just before the
second clock edge) and lasts **N periods**.

**Supply probe:**

```text
Q    = ∫ i(VCP) dt                 (signed; negative = supply delivers)
E    = ∫ −i(VCP)·v(VDD) dt
Iavg = Q / T_window,   Pwr = E / T_window
Ceq  = |Q| / (n_events · VDD)
```

`v(VDD)` is taken from the raw file, so noisy or adaptive supplies are
handled.

**Behavioural probe:**

```text
Q_abs = ∫ |i(VPRB1)| dt
Pwr   = ½ · VDD · Q_abs / T_window
Iavg  = −Q_abs / (2·T_window)
Ceq   = Q_abs / (n_events · VDD)
```

The single pointwise |i| integral stops a charge pulse from cancelling a
discharge pulse.

**Results.** Pwr and Iavg are averages over the window and don't depend on
how many events it contains. Only Ceq, a per-event figure, needs
`n_events`. Results are saved to `Measurements.yml` (`power:`) and can be
shown again with **Disp Meas ▾ → Display Pwr**.

### 4.3 Counting events (`_count_events`)

No fixed edge count is safe. Some testbenches clock at 2·PER, and a cell's
aggregate current can show one pulse per output cycle or one per edge. The
trace is segmented instead:

1. Take same-sign regions where |i| exceeds 5% of the window's peak
   (`amp_frac`).
2. Split a region where the sign changes, even with no gap between pulses.
3. Integrate |i| over each segment.
4. Keep the segments with at least 20% of the largest segment's charge
   (`charge_frac`). This drops short-circuit blips and leakage. For example,
   XINV_1's 0.16 fC blip next to a 1.99 fC charging pulse.
5. `n_events` is the number kept, with a minimum of 1.

The heuristic can mis-count ringing pulses. TDER_6X2/XT1 gave 3 segments
for 2 real transitions, so Ceq read 20.8 fF instead of 31.2 fF. The
**Events/period** field in the dialog overrides it:
`n_events = round(events_per_period × N)`.

- Chngs counts each edge, so a full 0→1→0 cycle is 2 changes.
- For a behavioural probe, n_events usually equals the node's edge count.
- For a supply probe on a simple gate it is the number of rising (charging)
  edges. For a multi-gate cell's aggregate current it can be either.
  Check the waveform.

History (2026-08-24): two bugs were fixed here.
1. Signed half-period buckets let opposite pulses cancel (XINV_IDL7 read
   about 0).
2. A hardcoded `2·N` edge divisor was wrong for 2·PER clocks and for supply
   probes.

Behavioural-probe Ceq values saved before then are suspect. Pwr and Iavg
values were not affected.

### 4.4 Simulation settings that matter

- **Time step.** Characterization runs use a 1 ps `tran` step. At 0.1 ps,
  every run longer than about 30 ns failed with "Timestep too small …
  1.25e-25". The cause is the `BLIM` ternary clamp of the IDL drivers. On
  TST_NAND2_2X1, 1 ps changes the energy by 0.03%.
- **The same stimulus in both simulators.** Coverage (§9) writes one
  sequence to both the SPICE sources and the iVerilog/Swift specs, so the
  two runs are directly comparable period by period.
- **Choose windows from the event list, not the waveform.** A window that
  looks quiet can hold a real transition. TST_DER_3X2's `[8,10)·PER`
  contains a D-triggered wake-up `CLKB` pulse at 9.5·PER (16.04 µW instead
  of 3.08 µW). Check candidate windows against `TB_<Top>Chngs.json` or
  `power_meas_debug.log`.

---

## 5. Flip-flop (sync cell) calibration

**Only paired flip-flops.** A design analyzed or optimized for power may
use only the flip-flops listed in `docs/Flip_Flops.md`: ungated cells with a
pin-compatible gated twin. The digital estimate refuses any other
`circuit=sync` cell (`vy flip_flops.py --check <Top>`).
- Designs or blocks listed as **exempt** in `PowerConfig/flip_flops.yml`
  may use any clocked cell. They are estimated, but not eligible for power
  minimization.
- `docs/FlipFlopDev.md` gives the order for designing the missing gated twins.

A flip-flop's energy follows its clock and its state changes. These happen
on internal nodes (`CLKB`, `STATE`) that a pin measurement can't reach. So
their capacitances are **solved** from SPICE power measured over windows
with known transition counts.

### 5.1 Scope: one primitive cell per testbench

Calibration is done only for primitive standard cells defined in
`diglib28_vl.v` (e.g. `DG_TDR_6X2`, `DG_TDER_6X2`). It is never done for a
composite circuit that contains them, such as TST_CNTRM8.

- One testbench (by convention `TST_<CELL>_IN` or `TST_<CELL>`)
  characterizes one cell.
- That keeps node names such as `STATE` unique within the testbench.
- A composite design gets REGS power from the stored per-cell values
  (§5.6). It needs no calibration of its own.

### 5.2 The testbench convention: dummy loads

Any new flip-flop testbench follows the pattern of `TST_DR_3X2.sch` and
`TST_DER_3X2.sch` (`std28_lib/km_tb_lib/`):

- A testbench **symbol** (`type=subcircuit`) exposing the stimulus pins
  (`D`, `INIT`, `CLK`, …, `VDD`, `VSS`) and the DUT outputs `QP1`/`QN1`.
  An input the automated flow must hold constant (DX/DEX: `D0`, the init
  value) is named in `static_low` / `static_high` in
  `PowerConfig/library.yml`; everything unnamed is driven as data.
- A **DUT instance** (`MODEL=DG_<Name>`) of the real cell.
- **Two dummy loads.** An `IDL_INV1` (`IR=75u IF=75u k=4`) on each of
  `QP1`/`QN1`, each driving a 5 fF `CAP.sym` on its own net (`QN2`/`QP2`).
  This gives the outputs a fixed, known load. The load nets are excluded from
  the DUT's energy with `overrides.zero_nodes`.
- A matching behavioural Verilog module in `diglib28_vl.v`, with its
  `integer chngs;` activity counter. For a gated variant, it also has the
  internal `ENBL` register that suppresses `CLKB` while `D` is stable (see
  `DG_DR_3X2`/`DG_DER_3X2` as templates).

### 5.3 The procedure

| # | What | Who | How often |
|---|---|---|---|
| 0 | Build the testbench (5.2) | you, in xschem | once, for a new cell |
| 1 | Netlists | automatic (`vy run_sim_ui.py <Top>`) | each time it is opened |
| 2 | Measure SPICE power over an **active** and a **quiet** window | you, in SPICE | once per cell |
| 3 | Table skeleton with placeholders | automatic, first digital Measure | once |
| 4 | Fill in `known_capacitances_f` / `solve_for` in the `spice_calibration.yml` scaffold | you, in a text editor | once |
| 5 | Record each window with the **Calibration Window** dialog | you | once per window |
| 6 | Solve and write the table (**Run Solver Now**, or `--apply`) | one click | after any window changes |
| 7 | REGS only: enter `overrides.regs_total_capac`, then solve again | you | once, after 6 |
| 8–9 | Run iVerilog; Measure | you | any time |

Steps 0–7 are done once per **cell type**. They are never repeated per
design or per instance. A design built from ten `DG_DR_3X2` flip-flops uses
the one calibration.

**The scaffold.** The first digital Measure on a testbench without
`spice_calibration.yml` writes a scaffold, the same as
`vy solve_spice_calibration.py --top <Top> --write-template`. It never
overwrites an existing file. Its comments list the candidate node names: top
level nodes for `known_capacitances_f`, and each instance's internal nodes
for `solve_for`.

**The Calibration Window dialog** opens on the next Measure once `solve_for`
is filled in and a window is still missing. It has four fields: **Start**,
**# of Periods**, **Active/Quiet**, and **Power (µW)** (the SPICE number for
that exact window).
- **Calc** counts each needed node's transitions in that window from the
  change list. `CLK` is 2 × periods.
- It warns when something looks wrong: a CLK count that disagrees, an
  active window with no output change, or a quiet window that isn't well
  below the active one.
- **Save** merges that window into the file.

Afterwards, whenever the file is newer than the table, the Measure offers
**Run Solver Now / Continue Without Calibrating / Cancel**.

Example: `PowerConfig/TST_DR_3X2/spice_calibration.yml`, calibrated
2026-08-17.

```yaml
top: TST_DR_3X2
vdd_v: 0.8
per_ps: 100.0
windows:
    - name: quiet
      start_after: {value: 2.0, unit: PER}
      n_periods: 2.0
      measured_power_w: 72.55e-6
      transitions: {CLK: 4, CLKB: 4}
    - name: active
      start_after: {value: 8.0, unit: PER}
      n_periods: 2.0
      measured_power_w: 184.56e-6
      transitions: {CLK: 4, CLKB: 4, STATE: 2, QP1: 2, QN1: 2, D: 2}
known_capacitances_f: {CLK: 0.48125e-15, QP1: 7.0e-15, QN1: 7.0e-15, D: 7.0e-15}
solve_for: [CLKB, STATE]
overrides:
    zero_nodes: [QN2, QP2]
    regs_total_capac: {STATE: 35.003126e-15}
```

### 5.4 Choosing `known_capacitances_f`

Everything in `known_capacitances_f` is taken as exact. A wrong value there
silently corrupts every solved unknown. Work through the candidates in this
order:

1. **`QP1` / `QN1`.**
   - These are safe to read from the testbench's own `capacitances.yml`,
     scope `(0, 0)`, `total_capac` × 1e-15.
   - Their load is the engineered dummy load, so the computed value is
     right by construction.
   - No other node of the testbench's own table is safe.
2. **A pin driven through the same physical instance as in an
   already-solved sibling testbench.**
   - Example: `TST_TDER_6X2`'s `CLK` goes through the same clock buffer as
     `TST_DR_3X2`'s.
   - Confirm in xschem that both use the same instance type with the same
     loading.
   - Confirm that the sibling's calibration is finished.
   - Take the value from the sibling's `capacitances.yml`. For `CLK` that is
     0.48125 fF.
3. **Anything else** goes in `solve_for`. Each unknown needs one more
   independent window: `len(windows) ≥ len(solve_for)`.
   - The mistake to avoid: `TST_TDER_6X2` once had `T: 7.0e-15` as
     "known". That 7.0 was the untouched 2 + 5 fF placeholder.

### 5.5 `solve_spice_calibration.py` and `regs_total_capac`

```bash
vy solve_spice_calibration.py --top TST_DR_3X2           # dry run: solve, print, verify
vy solve_spice_calibration.py --top TST_DR_3X2 --apply   # write
```

**The solve.** It solves `E_window = Σ N_i·½·C_i·VDD²` for the unknowns.
With more windows than unknowns it is a least-squares fit, and the
per-window residuals are printed as a consistency check.

**`--apply`** does four things:
1. writes the solved values into `wiring_capacitances.yml`;
2. regenerates `capacitances.yml`;
3. re-applies `zero_nodes` and `regs_total_capac`;
4. upserts the cell's values into `_cell_capacitances.yml` (§5.6).

**`regs_total_capac`** isn't solved. Compute it by hand from the active
window (the one where `STATE` changes), once `CLKB` is solved:

```text
regs_total_capac = [E_active − N_CLK·½·C_CLK·VDD² − N_CLKB·½·C_CLKB·VDD²] / (N_STATE·½·VDD²)
E_active = measured_power_w × n_periods × per_ps × 1e-12
```

TST_DR_3X2 example:

```text
E_active = 184.56 µW × 200 ps = 36.912 fJ
E_known  = 4·½·0.48125·0.64 + 4·½·10.854687·0.64 = 0.616 + 13.894 = 14.510 fJ
regs_total_capac = (36.912 − 14.510) / (2·½·0.64) = 35.003 fF
```

Redo it whenever `CLKB` is re-solved.

An earlier TST_DR_3X2 calibration (152.51 / 51.24 µW, CLKB 7.525 fF, REGS
31.65 fF) used a different probe reading. It is superseded by these values.

### 5.6 Reusing calibrated cells in other designs

`--apply` stores the cell's values in `_cell_capacitances.yml` under its
diglib cell type, as `capacitances_f` and `regs_total_capac_f`.
- The cell type is the testbench's one `circuit=sync` primitive.
- It is found with `lib/coverage.py` `diglib28_circuit_param()` against
  `diglib28_vl.v` / `cstm_diglib28_vl.v`, not against the `.mod` caches,
  which give every module a circuit parameter.

At measure time, a design that has no calibration of its own
(`_module_has_own_calibration`, which checks `solve_for`, not merely whether
a table exists) takes these values for every instance of a calibrated type.
The calibration prompt is then skipped. For example, TST_CNTRM8, built from
`DG_TDR_6X2`/`DG_TDER_6X2`, gets REGS power without any CNTRM8 calibration.

ALL mode still needs the design's own nets, from the table (§3).

### 5.7 Leakage

A flip-flop leaks about 3–3.6 µW (DG_DR_3X2 3.05, DG_DER_3X2 3.59,
DG_TDR_6X2 3.10, DG_TDER_6X2 3.61 µW; 53 °C, 0.8 V), ten times an async
gate. Its calibration windows are only 200–400 ps long, so leakage is a
large share of a quiet window: TST_DER_3X2's quiet window (3.08 µW) is
almost all leakage, and the `CLK` value read off it (0.48125 fF) was really
leakage per clock edge.

**Measuring it.** A DC solve can't be told which value a flip-flop holds, so
`characterize_leakage.py` uses a **frozen transient** for a calibration
testbench (no `power_classes.yml`, one `circuit=sync` cell under the top):
the testbench's own stimulus is run once; then, for every (k + ¼)·PER and
(k + ¾)·PER, each stimulus source is replaced by a PWL that follows it up to
that time and then holds, the circuit settles 1 ns, and the DUT's supply
probe is averaged over the last 300 ps. States are keyed by the frozen
inputs and the DUT's output levels (`CLK=0 D=1 INIT=0 | QN1=0 QP1=1`). The
cell type comes from the netlist instance's `MODEL=` (TST_TDER_6X2's
CircuitLib entry names DG_TDR_6X2, but the netlist has TDER_6X2). When two
testbenches measure one cell, the one with more states is kept.

**Taking it out of the calibration.** `solve_spice_calibration.py` subtracts
`leakage_w.mean × duration` from every window before solving (not changing
the yml; `--keep-leakage` skips it). Two more corrections:

- `leakage_adjust_known: [CP, CN]` lists known values that were read off a
  clock-only quiet window. Each is re-fitted from the windows whose
  transitions are only those nodes, `C = max(0, (E − leak·T) / (N·½VDD²))`.
- `overrides.regs_total_capac` (entered by hand) shifts so that the REGS
  energy of the window with most `STATE` changes still adds up:
  `+ (−leak·T + Σ N_clk·½·(C_old − C_new)·VDD²) / (N_STATE·½VDD²)`.

**Pairs (2026-10-17).** Only flip-flops of a gated/ungated pair may be used
in designs analyzed for power (`docs/Flip_Flops.md`, `PowerConfig/flip_flops.yml`).
For both cells of a pair, the leakage is the **gated cell's quiet-window
power**, essentially all leakage (`lib/flip_flops.py` `pair_leakage_w`).
The ungated cell's quiet power minus it is its clock driver.
`solve_spice_calibration.py` takes the pair figure; without a pair it falls
back to the frozen transient. `--apply` stores the figure as
`leakage_w.mean`, so the estimator charges what the solve took out, and
keeps the frozen-transient value as `frozen_mean`.

| Testbench | Leakage taken out | Known clock | `regs_total_capac` STATE | Solved |
|---|---|---|---|---|
| TST_DER_3X2 | 3.08 µW (own quiet window) | CLK 0.481 → 0 fF | 44.09 fF (unchanged) | STATE 30.09 fF |
| TST_DR_3X2 | 3.08 µW (TST_DER_3X2's) | CLK 0.481 → 0 (borrowed from DER, set by hand) | 35.00 → 34.04 fF | CLKB 10.85, STATE 14.00 fF |
| TST_TDR_IN_6X2 | 2.94 µW (TST_TDER_IN_6X2's) | CP/CN 3.896 → 3.666 fF | — | STATE 39.09 fF |
| TST_TDER_IN_6X2 | 2.94 µW (own quiet window) | CP/CN 0.230 → 0 fF | 45.98 fF (unchanged) | STATE 40.38 fF |

The pair figure is within 0.03 µW of the ungated cell's frozen-transient
leakage (DR 3.05, TDR 3.10 µW). It is about 0.5 µW below the gated cell's
own figure (DER 3.59, TDER 3.61 µW), because of the gating logic, and
14–19% below the mean over states, because the quiet windows hold
D = 0, Q = 0.

**Superseded 2026-10-17.** The automated flip-flop flow
(`characterize_ff.py`, `docs/Library_Characterization.md` S6) recalibrated
DR/DER and TDR/TDER and replaced these hand values. The current values are
in `docs/Flip_Flops.md` §2. TST_CNTRM8 (REGS) is now 440.4 µW.

TST_CNTRM8, REGS, iVerilog, 1–257 PER:
- before leakage: 468.4 µW (462.5 + 5.9 µW async-cell leakage);
- frozen-transient leakage: 481.8 µW (449.1 + 32.7);
- pair leakage: 479.2 µW (449.8 + 29.4).

---

## 6. Async cells, current implementation: toggle and class models

**This section describes today's code, which §7 replaces.** §7 is the
agreed approach for async cells: one gate-table line per input transition,
linear in each output's load. The toggle and class models below are what
the code does until §7 is implemented. They are retired only after the
§13.1 designs have been run both ways against SPICE and §7 is at least as
accurate (§7.5, item 6). Their main limits, which §7 addresses:
- each cell's energy is fitted at one testbench load (`load_f`) and used
  unchanged at every load in a design;
- the class fit uses the energy drawn from the cell's VDD pin, so a single
  class can come out negative (§6.3);
- classes merge input transitions whose energies agree within ±10 %.

A combinational (`circuit="async"`) cell's energy depends on which inputs
change, not on a clock.
- **Plain gates** are modelled with per-pin and per-output energies, the
  **toggle model**.
- **Multi-stage cells** are modelled with energies per kind of input change,
  the **class model**.

As of 2026-10-15, 62 of the 76 async cells of `diglib28_vl.v` are
calibrated.

### 6.1 Which model a cell gets

`characterize_cells.py` decides:
- **toggle** for `DG_INV`, `DG_BUF`, `DG_NAND` and `DG_NOR` cells
  (`PLAIN_GATE_RE`), and for any cell with more than 4 inputs;
- **class** for everything else: AND, OR, XOR, the 3-input muxes, the
  adders, and the KM complex gates.

The reason for the toggle model on plain gates: their energy is almost
exactly "per output toggle" plus small per-input terms, and they need no
power model in the simulator.

With more than 4 inputs there are too many (old, new) input pairs to cover:
a 5-input cell would need 2⁵·(2⁵−1) = 992 periods per lap.

### 6.2 Toggle model

```text
E_cell(period) = Σ input changes · ½·Ci_int·VDD² + Σ output toggles · ½·Co_int·VDD²
```

- The energy is measured per period from the cell's supply probe. The
  output load (`½·load_f·VDD²` per output toggle) is subtracted, because
  the estimator charges the load on the output net.
- Ci_int (per input) and Co_int (per output) come from one
  **non-negative least-squares** fit over all periods (scipy `nnls`).
- A small penalty, `λ = 1e-3·√n·½VDD²`, on the input terms keeps the fit
  determinate. Where an input change always comes with an output toggle
  (inverters, buffers), all the energy goes to Co_int.
- The values go into `_cell_capacitances.yml` as
  `input_internal_capacitances_f` and `output_internal_capacitances_f`.
  The table adds them to net capacitances (§3.1). Nothing else is needed: no
  power model and no simulator change.
- The fit error is reported per 16 periods (`FIT_BLOCK`). See §13.2.

Example, DG_NAND2_2X1: OUT 1.304 fF, A internal 0.207 fF, B internal
0.239 fF.

### 6.3 Class model

The energy of every (old → new) input-vector pair is measured over three
laps of the "all pairs" stimulus (§9).

- **Merging into classes.** Pairs are sorted by mean energy. A pair joins
  the current class if it is within ±10% (`merge_tol`) of that class's
  energy. The classes are named `E_01`, `E_02`, …, and each lists its pairs.
- **Class value.** `C_k = mean class energy / (½·VDD²)`.
- **Negative classes.** A class can come out negative. Some changes return
  charge that was stored in earlier periods. Only the sum over a run has
  meaning.

**Sampling rule.** Once per period, at `0.8·PER` (inputs settle 20% before
the end of the period), the input vector is compared with the previous
sample. The first class whose predicate matches is charged ½·C_k·VDD².
The first sample only seeds the previous value. A sample with an unknown
input (x) is skipped.

**Why classes and not per-input energies.** FADDR_3X2, a 28-transistor
mirror adder, shows the reason. Its SUM stage takes the carry stage's
`N1 = ~COUT`. When two inputs change together, SUM keeps its value while COUT
toggles, and `N2` glitches toward the wrong value until N1 settles. That
costs up to about 40 µW per period, against about 10 µW for a single-input
change. The plain behavioural model shows none of this.

FADDR_3X2 classes, from a 128-period random run on 2026-10-13
(`d` = number of inputs that changed). This is a manual class table
(`class_mode: manual`, with `when` predicates):

| Class | Condition | µW/period |
|---|---|---|
| `E_S1` | d=1, COUT unchanged | 9.9 |
| `E_S1CR` | d=1, COUT rises | 15.6 |
| `E_S1CF` | d=1, COUT falls | 24.6 |
| `E_G2RL` | d=2, both rise, SUM=0 | 29.8 |
| `E_G2RH` | d=2, both rise, SUM=1 | 7.1 |
| `E_G2FL` | d=2, both fall, SUM=0 | 15.3 |
| `E_G2FH` | d=2, both fall, SUM=1 (large N2 glitch) | 40.9 |
| `E_D2Q` | d=2, one rises and one falls | 4.7 (2.0–7.6) |
| `E_D3R` | d=3, COUT rises | 16.4 |
| `E_D3F` | d=3, COUT falls | 25.9 |
| idle | no change (leakage, not modelled) | 0.7 |

**How the simulator sees classes.**
- **iVerilog.** The cell is replaced by a generated **power model**
  (`gen_pwr_model.py` → `verilogParse/lib/pwr_lib/pwr_diglib28_vl.v`, inside
  `` `ifdef PWR_<CELL> ``). It keeps the cell's ports, `specify` block and
  logic, and adds 1-bit `E_*` regs that toggle on each class event.
  - `makeTB.py --power-models A,B` writes `simulations/diglib28_vl_pwr.v`,
    a copy of `diglib28_vl.v` without those modules, and compiles it
    together with `pwr_diglib28_vl.v`. `diglib28_vl.v` itself is never
    changed.
  - A same-named module can't shadow the library one: iverilog parses a
    `-l` file whole, and a duplicate module is an error.
- **Swift.** The same events are synthesized after the run (§11).
- **The estimator.** It finds `E_*` nodes by name in the cell type's `Map`
  entry. They aren't in CircuitLib or `capacitances.yml`. They are charged
  from `_cell_capacitances.yml` in both ALL and REGS mode
  (`_power_model_node_caps`).

### 6.4 The spec: `power_classes.yml`

`PowerConfig/TST_<CELL>/power_classes.yml` is the single source for the
fit and for the generated model. It holds:
- the cell and its raw file;
- the input traces and the supply probe (`i(vcp_<inst>_vdd)`);
- the outputs with their logic and load (`load_f`);
- `zero_nodes`;
- `input_drive_traces`;
- the classes.

`characterize_cell_power.py --auto` writes it on first use (`init_spec`):
- the cell is the testbench's one non-`IDL_*` instance;
- the inputs, outputs and logic come from `diglib28_vl.v`;
- the traces and loads come from the xschem netlist;
- VDD and PER come from `params.yml`.

### 6.5 Input pin capacitance

Each input is driven by an `IDL_INV2` whose output is an ideal clamped
source. So the integral of `i(b.<driver>.blim)` over a period in which that
input changes is exactly the charge into the pin:

```text
C_pin = mean |Q| / VDD
```

`--apply` stores it as `input_capacitances_f`. It replaces the 2 fF
placeholder in every design's table on its next rebuild.

FADDR_3X2 example: A 1.33 fF, B 1.46 fF, CIN 0.95 fF; rising and falling
edges agree within 3%.

This replaces the planned per-pin current-ramp extraction (`cin = k·tslew`,
`lib/templates.py`), which was never built as a batch tool (§12).

### 6.6 Testbenches and batch characterization

```bash
vy characterize_cells.py --status          # one row per async cell: testbench, model, state
vy gen_tst_schematic.py --all-async        # testbench schematics for cells that lack one
vy characterize_cells.py --all             # SPICE + fit for every cell not yet calibrated
vy characterize_cells.py TST_NAND2_2X1     # one or more named testbenches
vy characterize_cells.py --all --redo      # everything again (about half an hour)
```

**Testbenches.** `gen_tst_schematic.py` builds `TST_<cell without DG_>` in
`std28_lib/km_tb_lib/` from the cell's symbol:
- one `IDL_INV2` driver per input. A bus pin gets an instance array and a
  stimulus bus, e.g. `SN[3:0]`;
- one `IDL_INV1` k=4 load plus 5 fF on each output.

It never overwrites without `--force`. DG_NA_BCD and KM_NAB_C2 use the
hand-built TST_NA_BCD and TST_NAB_C.

**One cell's run:**
1. It loads the testbench offscreen, as the Sim UI does. Dialogs are
   answered automatically.
2. It probes the cell's supply.
3. It writes Coverage stimulus:
   - **up to 4 inputs:** all (old, new) pairs, 3 laps, max(130, 3·N·(N−1))
     periods;
   - **more inputs:** 512 random periods, seed 1.
4. It runs SPICE at a 1 ps step. A failed run is retried with other seeds or
   fewer laps.
5. It fits with `--toggle` or `--auto`.

The previous `sources.yml` and `coverage.yml` are saved to
`~/leftovers-<date>/characterize-cells/<TB>/`.

**States** in `--status`:
- `calibrated`;
- `STALE` — the schematic is newer than the values;
- `to do`;
- `blocked` — listed in `characterize_cells.yml` with the reason;
- `no testbench` — no symbol with that `MODEL`, or no inputs or outputs.

**Per-cell settings** live in `characterize_cells.yml`:
- `blocked:` — cells `--all` leaves out, with the reason. Empty since
  2026-10-15.
- `stimulus: {DG_MX_4X1: {one_hot: S}, DG_EMX_4X1: {one_hot: S}}` — keeps
  the mux selects one-hot at the cell. Random selects would turn several on
  at once and short the data inputs together: contention power the cell
  never draws in use. The drivers invert, so the stimulus itself is
  one-cold.

**Re-fit without SPICE** (after a change to the fit code):

```bash
vy characterize_cell_power.py --top TST_<CELL> --toggle
vy characterize_cell_power.py --top TST_<CELL> --auto
```

**Pitfalls found during the batch:**
- **Cell names.** The values are stored under the symbol's `MODEL` if
  `diglib28_vl.v` defines it, else under the subcircuit name. EMX was
  stored as KM_EMX_4X1 until that was fixed. km_lib's `INV16` symbol says
  `DG_INV16`; diglib28's `INV16_1X1` says `DG_INV16_1X1`, which no module
  defines.
- **Pin names.** Pins whose names differ between the symbol and the Verilog
  (SE2DIFF: `E` vs `ENBL`) are matched by position.
- **Buses.** Bus pins are stored per bit (`S[3]` … `S[0]`).
- **Schematic bugs show up as missing pin capacitance.** KM_EMX_4X1's
  select inverter was a single instance on a 4-bit bus, so S[2:0] read
  about 0 fF. It was fixed with patch 13 (`INV0[3:0]`); after the fix all
  four selects read 0.54 fF.

---

### 6.7 Leakage

`vy characterize_leakage.py --all --apply` (or named testbenches) measures
each cell's static power in SPICE:

- one `.op` per input vector, in one ngspice run (`alter` + `op`), with the
  PWL stimulus sources replaced by DC sources; same models, `.temp` (53)
  and VDD (0.8 V) as the transient run, and the cell's supply probe from
  `TST_<cell>_probed.spice`;
- the vectors are those the transient characterization held, read from its
  `.raw` (`--raw-dir` to read them elsewhere). A one-hot select or a
  differential pair driven to any other vector is in contention, not
  leaking;
- every state checks that the input pins sit at the vector's levels;
- an implausible `.op` (≤ 0 or > 1 mW; DG_NOR1_3X1 at 111 solved to
  +3.9 mA) is re-measured by a 1 ns transient from zero;
- a state leaking > 20× the cell's lowest and > 10 µW is **contention**
  (DG_DIFF_BFR/BFRE with equal inputs, 80–165 µW): kept in `by_state`, left
  out of the mean.

Result: `leakage_w: {mean, by_state, inputs, temp_c, vdd_v}` per cell in
`_cell_capacitances.yml`, and `TST_<cell>/leakage.yml`. Typical values:
INV2_1X1 145 nW, NAND2_2X1 143 nW, AND2_2X1 334 nW, FADDR_3X2 561 nW,
BUF20 1.7 µW. A stacked gate spans 3–500 nW across its states.

**Taken out of the dynamic energies.** `characterize_cell_power.py`
subtracts each period's leakage, `½(P(old) + P(new))·PER`, from its energy
before classing and before the toggle fit (`leakage_energy_fn`). This
lowered the class and toggle values by 0.02–0.5 fF (2026-10-16). A cell
without `leakage_w` keeps its leakage in the energies, with a warning.

The `.op` is pure static current. Held-input periods of the transient read
about 20% higher (FADDR_3X2 670 against 564 nW), because they still carry
the tail of the previous change.

## 7. Algorithm: power of async circuits from an iVerilog run

Status: draft, 2026-10-23 (designer and Claude). This section states the
approach for async cells, step by step, in one place. It is meant to be
iterated, and the code is checked against it step by step. Each step is
marked *exists* (with the code that does it) or *new* (not yet coded). Where
this section and other sections or documents differ, this section states the
intended approach; they are brought in line with it afterwards.

### 7.1 Terms

- **Async cell:** a combinational library cell, whose outputs depend only on
  its present inputs (NAND2_2X1, FADDR_3X2, SE2DIFF_1X2). **Sync cells**
  (flip-flops, latches) are calibrated as in §5. They enter this algorithm
  only at step D5.
- **Cell:** the xschem symbol placed in the design, not its Verilog model
  (docs/Library_Characterization.md, "Cell and model"). Every number below is per
  cell.
- **Gate table:** `TechCal/<tech>/gate_table.yml`, written by
  `gate_line.py` from SPICE runs of each cell's own schematic
  (docs/StaticAnalysis_101.md §2).
- **Input transition:** a change of an instance's input vector from *old* to
  *new*, in the cell's pin order. For example, FADDR_3X2 (pins CIN A B):
  1 0 1 → 1 1 1, A rising with CIN and B at 1. One transition can cover
  several input changes (step D2).
- **Switching output:** an output whose settled value differs between *old*
  and *new*.
- **Load of an output, C_L:** the capacitance of the net the output drives
  (step B2).
- **Line:** the gate table's entry for one input transition of one cell. It
  holds the energy, delays and switching outputs.
- **Reference load:** the input of INV2_1X1, c_w × 54 = 0.921 fF. While one
  output's load is swept, the other outputs are held at it.

### 7.2 What a line holds

For an input transition t of a cell:

```text
C(t) = C0(t) + Σ over switching outputs o of  K_o,n(t) · C_L,o
E(t) = ½ · VDD² · C(t)

K_o,n(t) = (C_o,n(t) − C_o,0(t)) / L_n
n = 2 if |C_L,o − L2| ≤ |C_L,o − L1|, else n = 1
```

L1 = 0.921 fF (INV2_1X1's input) and L2 = 7.369 fF (INV16_1X1's input) are
the measured loads (step A1). C_o,n(t) is C(t) with output o at load L_n and
any other outputs at the reference load. Each output's added C is a straight
line from no load through whichever measured load is nearer to C_L,o
(designer, 2026-10-23). L2 is checked first, since design loads are
normally nearer to it. The switch-over is at (L1 + L2)/2 = 4.145 fF; above
L2 the line through L2 is extrapolated.

- **C0(t):** the whole cell's energy for t with no load on any output, as a
  capacitance. It comes from the energy dissipated in all of the cell's
  transistors (`INTEG` of |ids·vds|, leakage removed; docs/StaticAnalysis_101.md
  §2.4), so it is never negative.
- **K_o,n(t):** the slope of C(t) against output o's own load, from no load
  to L_n, with the other outputs at the reference load. There are two per
  output, one for each measured load. The outputs are assumed to add, with
  no cross terms (agreed 2026-10-23; checked by step A2).
  - Over the present table, C2 predicted from C0 and C1 is within 2.6 %
    (median) and 15.5 % (worst, AND2_4X1) of the measured C2.
  - K is about 1 for a switching output: median 1.01, range 0.45–1.17.
  - Until the per-output sweep exists (A1), a single-output cell's K_o,n
    comes from its C0, C1, C2; a multi-output cell's from the same runs with
    every output loaded together, which give only the sum of the outputs'
    slopes.
- **No output switching:** C(t) is the non-switching entry's C. It doesn't
  depend on the load.

There is one table per output (for FADDR_3X2, one for SUM and one for
COUT). A transition that switches several outputs appears in each of their
tables with the same C0(t), and only one line is used.

### 7.3 Steps

**A. Characterize each async cell (SPICE, once per cell).**

- **A1.** *exists, to extend:* `vy gate_line.py <tech> <cell> --all`
  (docs/StaticAnalysis_101.md §2.4). It writes C0(t) and C at L1 and L2 for every input
  transition, the non-switching entries, and the leakage per input state.
  Three extensions are needed:
  - **Every held setting.** *Done 2026-10-23.* Every simulated transition
    is stored, keyed by *old → new* (docs/StaticAnalysis_101.md §2.1, "Format";
    `lib/gate_table.py`). Until then a line kept only the slowest setting of
    the held inputs. A lookup by change code alone was off by up to 124 %
    (FADDR_3X2), 24 % (EXOR1_2X1, EXNOR1_2X1) and 6 % (EXNOR1_4X1); for
    AND, NAND, OR and NOR gates only one setting switches, so nothing was
    lost.
    - Energy differs strongly between settings. FADDR_3X2, CIN rising:
      - with A B = 0 0 only SUM switches, C0 = 3.0 fF;
      - with A B = 1 0 both outputs switch, C0 = 6.2 fF, and only this one is
        kept.
  - **One load sweep per output.** Each output's load is swept with the
    others at the reference load. This replaces the equal load on every
    output (docs/StaticAnalysis_101.md §2.3: "A gate with two outputs has the same
    load on each output").
  - **A load range that covers design loads.** *Done 2026-10-23:* the
    loads are 0, 0.921 fF (INV2_1X1's input) and 7.369 fF (INV16_1X1's
    input), up from 3.685 fF (designer). Loads above INV16_1X1's occur mainly
    in clock trees and are handled separately. Interpolated at the old third
    load against what was measured there: C within 0.5 % (median) and 9 %
    (worst) piecewise-linear, delay within 1 % and 10 %
    (docs/StaticAnalysis_101.md §2.3).
- **A2.** *new:* the cross-term check. For each multi-output line, run once
  with unequal loads (one output at the largest load, the others at none),
  and compare with C0 + Σ K_o,n·C_L,o. It passes within 25 %.
- **A3.** *exists:* sync cells are calibrated as in §5, and their pin
  capacitances are measured.

**B. Prepare a design (once per netlist).**

- **B1.** *exists:* find each instance's cell from its parent's schematic
  (`lib/cell_identity.cell_by_scope`). Classify each instance as one of:
  - an async cell with a gate-table entry;
  - a sync cell;
  - an ideal driver (IDL_*), which is not counted;
  - a capacitor;
  - uncharacterized, which is reported (step G1).
- **B2.** *new, from parts that exist:* the load of every output of every
  async instance:

  ```text
  C_L = wiring(net) + Σ C_pin of the input pins on the net + Σ capacitors on the net
  ```

  - **wiring:** the §3.2 rule (0.6 × the input pins on the net since 2026-12-11), or an
    explicit value in `wiring_capacitances.yml`;
  - **C_pin of an async cell:** c_w × its input's width (the gate table's
    `widths`), the same definition the table's loads use;
  - **C_pin of a sync cell:** its measured pin capacitance (A3);
  - **C_pin of an ideal driver:** its input capacitance (`CIN`). Its pins
    stay on the nets it connects to; only its own energy is not counted.
  - The input pins on a net are found by the existing fanout walk
    (`power_utils.build_load_table`).

**C. Simulate.**

- **C1.** *exists:* run iVerilog. The cell delays are the SPICE rise and
  fall delays in `diglib28_vl.v` (`TECH_DIG.inc`). The VCD is converted to
  the change list (`TB_<Top>Chngs.json`, §2.1).

**D. Charge the dynamic energy (Python, on the change list).**

- **D1.** *new:* for each async instance, collect the changes of its input
  nets within the window [t_start, t_end) (§1.2), in time order.
- **D2.** *new:* group the changes into input transitions. Changes that all
  fall within τ of the first count as one transition. *old* is the input
  vector before the first change, *new* the vector after the last.
  **(open)** The value of τ; one gate delay of the cell (its C0 delay,
  `dly_ps`) is proposed.
- **D3.** *new:* look up the line for (cell, *old → new*):
  - **outputs switch:** charge E(t) = ½·VDD²·(C0 + Σ K_o,n·C_L,o) to the
    instance, n chosen per output as in §7.2;
  - **no output switches:** charge the non-switching entry's energy;
  - **not in the table** (for example all four inputs changing on a
    4-input gate; the table has up to three, `max_changing`): **(open)**
    the fallback. Splitting the transition into its single changes, in time
    order, is proposed; it is reported.
- **D4.** *new:* **no double counting.**
  - A net driven by an async instance gets no ½·C·VDD² of its own; its
    energy is in the driver's lines.
  - Changes of nodes inside an async instance's scope (internal wires of its
    Verilog model) are not charged either; they are in its lines.
  - **Accounting check:** every net that changes is charged exactly once,
    either by its driver's line or under D5.
- **D5.** *exists:* every other net is charged ½·C_net·VDD² per change, as
  today (§1.3, §3). These are the nets driven by testbench inputs, by ideal
  drivers and by sync cells. A sync cell's own internal energy (STATE, CLKB)
  comes from its calibration (§5).

**E. Leakage.**

- **E1.** *new:* for each async instance, add
  Σ over input states s of P_leak(s) × the time in s within the window.
  P_leak(s) is the gate table's `leakage_nW`; the times come from the change
  list. This replaces the mean per instance (§1.5).
- **E2.** *exists:* sync cells take their pair leakage (§5.7). Ideal drivers
  add nothing.

**F. Total.**

- **F1.** *exists:* P = (dynamic energy in the window + leakage energy) ÷
  the window length, per instance and summed over the hierarchy as in §1.3.
  - Because a line holds the energy of driving the load, that energy sits
    with the driving instance, as in SPICE. This removes the difference
    described at the end of §3.2, where the load of CELL's outputs is filed
    under the testbench.

**G. Report.**

- **G1.** *new:* with the power, the report lists:
  - the instances without a gate-table entry;
  - the transitions charged by the fallback (D3);
  - the number of transitions formed from several input changes (D2);
  - the instances using another cell's numbers (`lib/cell_identity`).

### 7.4 Worked example: FADDR_3X2 in TST_FADDR_3X2

FADDR_3X2 has pins CIN A B (in that order) and outputs COUT SUM. In
TST_FADDR_3X2:
- CIN, A and B are each driven by an IDL_INV2;
- SUM drives an IDL_INV1, and COUT an IDL_INV2, each into 5 fF.

Numbers are from `gate_table.yml` (2026-10-23) and the decks under
`TechCal/std28/gates/`.

**One transition, A rising with CIN = B = 1** (1 0 1 → 1 1 1):

1. **B1:** XFADDR is FADDR_3X2, an async cell with a gate-table entry.
2. **B2:** SUM's net has one input pin, the IDL_INV1, with CIN 1.84 fF.
   - wiring = 2 + 1 = 3 fF
   - C_L,SUM = 3 + 1.84 = 4.84 fF
3. **D3:**
   - SUM goes 0 → 1; COUT stays 1. Only SUM switches.
   - The table's entry `'1 0 1 -> 1 1 1'` (run `FADDR_3X2_CINh1_A1_Bh1.sp`)
     gives C = 3.904, 4.452 and 10.577 fF at loads 0, 0.921 and 7.369 fF,
     and `k_all` = 0.922, the least-squares slope.
   - Both loads were swept together, so the slope is SUM's only
     approximately until the per-output sweep exists (A1). Since COUT
     doesn't switch, its K ≈ 0.
   - 4.84 fF is nearer L2 = 7.369 fF than L1 (it is above 4.145 fF), so the
     line from no load through L2 is used: K = (10.577 − 3.904)/7.369 =
     0.906, and C = 3.904 + 0.906 × 4.84 = 8.29 fF (§7.2). Interpolating
     between L1 and L2 instead would give 8.18 fF, 1.3 % less.
   - E = ½ × 0.8² × 8.29 fF = 2.65 fJ
4. **Before 2026-10-23 the table couldn't give this.** Its line "0 1 0"
   (A rising) was the setting CIN = 0, B = 1, which switches both outputs
   (C0 = 6.84 fF); this setting wasn't stored. Every setting is now (step
   A1).
5. **The load is within range.** C_L,SUM = 4.84 fF lies between the
   table's second and third loads, so the value is interpolated (before
   2026-10-23 the largest load was 3.685 fF, and it was extrapolated).

**Two changes close together, CIN and B rising 5 ps apart with A = 1**
(0 1 0 → 1 1 1):

- **D2:** both changes are within τ (the line's delay is about 8 ps at no
  load), so they form one transition.
- **D3:**
  - SUM is 1 before and after; COUT goes 0 → 1. Only COUT switches.
  - The entry `'0 1 0 -> 1 1 1'` (run `FADDR_3X2_CIN1_Ah1_B1.sp`) gives
    C = 3.388, 4.293 and 10.820 fF, `k_all` = 1.010.
  - With C_L,COUT = 4.84 fF (an IDL_INV2, CIN 1.84 fF, plus 3 fF of wiring),
    the line through L2 gives C = 3.388 + 1.009 × 4.84 = 8.27 fF and
    E = 2.65 fJ.
- **What iVerilog sees:** in the 5 ps between the changes, the inputs are
  1 1 0, so SUM is momentarily 0. Whether iVerilog shows that pulse depends
  on its path delays; a pulse shorter than the delay is normally swallowed.
  Either way it is charged nothing extra:
  - SUM's net is in FADDR_3X2's lines (D4);
  - the SPICE run behind the line had both inputs change together.

  If the pulse did reach a following async cell, that cell would be charged
  for it. This is the between-gate glitch error.

**Accounting check (D4) for TST_FADDR_3X2:**

| Net | Driven by | Charged |
|---|---|---|
| CINN, AN, BN | testbench inputs | D5 |
| CIN, A, B | IDL_INV2 (ideal drivers) | D5: wiring + FADDR_3X2's pins (1.38, 1.84, 1.84 fF) |
| SUM, COUT | FADDR_3X2 | its lines (D3) |
| SN, CON | IDL_INV1/IDL_INV2 loads | D5 |
| inside XFADDR | (the Verilog model has no internal nodes) | none |

Every net is charged once.

**Leakage (E1):** the time in each input state × `leakage_nW`, which ranges
from 460 nW (1 1 1) to 643 nW (0 1 1).

### 7.5 Open items

1. τ, which decides which input changes form one transition (D2). The
   existing class-model code samples each instance's inputs once per period,
   at (k + 0.8)·PER (`lib/pwr_events.py`, §11), so it merges every change
   within a period. That suits synchronous data paths; for async logic one
   gate delay is proposed.
2. The fallback for transitions that aren't in the table (D3).
3. Async cells with state (latches, C-elements). Their energy depends on the
   stored state, so a combinational table doesn't fit them. Until this is
   decided they are reported as uncharacterized.
4. The table format, and the runs behind it (A1, A2):
   - every held setting: done 2026-10-23;
   - a load range covering design loads: done 2026-10-23 (up to INV16_1X1's
     input; larger loads, mainly clock trees, handled separately);
   - per-output K (`k_all`, every output loaded together, is stored until
     then). The designer expects little difference, since most multi-output
     cells have matched output drivers; the runs are few, so it is
     confirmed (2026-10-23). After coverage (item 5);
   - the cross-term check.
5. Coverage. *Done as far as needed, 2026-10-23:* the table holds 63
   cells; the full and half adders (FADDRB_3X2, FADDR, HADDRA, HADDRA_2X2,
   HADDRB, HADDRB_2X2, HADDRC, HADDRC_3X2, KM_HADDRC) were added on
   2026-10-23. Other async cells are added when a design needs them
   (designer), one at a time, by the procedure of docs/StaticAnalysis_101.md
   §2.5, "Adding a cell".
6. The class and toggle models (§6.2, §6.3) are retired only after the
   §13.1 designs have been run both ways against SPICE and this algorithm is
   at least as accurate.
7. **One straight line, or piecewise-linear?** *Decided 2026-10-23
   (designer):* each output's added C is a straight line from no load
   through whichever measured load, L1 or L2, is nearer to C_L; L2 is checked
   first, since it is normally nearer (§7.2). The alternatives were one
   least-squares line over the three loads and piecewise-linear
   interpolation between them. Over the three loads, piecewise-linear was
   about twice as accurate as one least-squares line (C at 3.685 fF: median
   0.52 % against 1.33 %, worst 9.1 % against 11.7 %; docs/StaticAnalysis_101.md
   §2.3). The chosen rule needs C at L1 and L2 for each output, which the
   per-output sweep (item 4) provides.

8. **Pin order (to fix, designer 2026-10-23).** Every pin order is the
   symbol's `sim_pinnumber` order, which is also the Verilog module's. The
   gate table's keys use the schematic's ipin order instead
   (docs/StaticAnalysis_101.md §2.5), which differs for HADDRA*, HADDRB*,
   HADDRC* and possibly other cells; `gate_line.py` is to be changed and
   the keys rebuilt before step D3 uses them. The load check's ratio
   r = (C1 − C0)/(n·CL1) and its notation (loads CL0–CL2 against measured
   C0–C2) are also being reviewed with the designer (plan
   ~/.claude/plans/wow-you-stated-each-linear-cosmos.md).

9. **Glitches (open, 2026-10-23).** In cells whose internal paths have
   unmatched delays (the FADDR and HADDR series), an output can pulse during
   a transition, and the energy can be much larger than the line model
   (§7.2) expects. How to deal with this is not yet known. Background:
   - *The 1.3 × CL load check* (docs/StaticAnalysis_101.md §2.4) is a flag, not a
     physical bound. Claude set it when `check_gate_table.py` was written;
     the designer has not approved it. One switching output charged once
     adds 1.0 × CL to C; short-circuit current moves the measured ratio
     to 1.02–1.13 (NAND2_2X1) and down to 0.25 (buffers). A limit of 2 would
     have hidden HADDRC's SUM glitch (1.90 × CL; docs/StaticAnalysis_101.md
     §2.5), which 1.3 found.
   - *What a pulse costs:* each full pulse on an output charges and
     discharges its load once, CL·VDD², or +2 × CL in C. With p full pulses,
     an output that switches is expected near (1 + 2p) × CL, and one that
     doesn't switch near 2p × CL. HADDRC: COUT switching (about 1.0) plus
     SUM's partial pulse (about 0.9) gives the 1.90.
   - *Why the table can't hold it alone:* glitch energy depends on the
     input arrival skew (HADDRC's pulse occurs only when ZERO falls within
     about 7 ps of CIN or A rising; the table drives all changing inputs at
     the same instant, one skew, near the worst case), on the load (SUM
     peaks at 0.79 V with no load, 0.56 V at L1, 0.14 V at L2, so the
     energy isn't linear in C_L and §7.2's line doesn't hold), and on
     internal nodes (internal glitches land in C0, where the load check
     can't see them).

   Suggestions, to be decided by the designer, each starting with a
   definition of success (for example: glitch energy estimated within 25 %
   for the skews that static timing analysis gives):
   1. Keep 1.3 × CL as a flag, with two outcomes for a flagged transition:
      *explained by output glitches* (the excess matches the pulses measured
      on each output; pulse count and peak recorded per output and load), or
      *unexplained* (a failure to investigate).
   2. Mark glitch-prone transitions in the gate table as skew-dependent, and
      measure them once at a few input skews (for example 0, ±5, ±10 ps) to
      see how sharp the window is. The power estimate (step D3) then treats
      them as a range, from no-glitch to worst-case glitch energy.
   3. Leave the full answer, glitch energy from the actual arrival times, to
      the static-timing stage, which knows the skews; the table alone can't.

10. **Pass-gate inputs (deferred, designer 2026-10-23).** Where an input
    drives a pass gate (SE2DIFFb_1X2's IN: XTARY2 … TR0 IN), the driver
    delivers energy into the cell through the pin: in TST_SE2DIFFB_1X2 about
    35 % as much as VDD (`vy cell_inventory.py --vs-gate-table`,
    docs/Library_Characterization.md). The gate table's C counts it in the cell
    (energy dissipated), while step B2 gives the upstream driver a pin load
    of c_w × width only, the gate capacitance. So nothing is counted twice,
    but the split differs from the class model's, which counts VDD only and
    leaves that energy to the driver through the measured pin capacitance.
    To be confirmed against SPICE on a design using SE2DIFFb_1X2; deferred.

## 8. Power models per design

This section belongs to today's class model (§6.3). Under §7 a line is
charged by Python from the change list (§7, step D3), so the generated
Verilog power models and the `E_*` regs aren't needed; they are retired
with the class model (§7.5, item 6).

Which class-model cells run as class models (§6.3) in a given design:

- **Default:** every class-model cell that occurs in the design's hierarchy,
  per CircuitLib (`_swapped_power_model_cells`, `_class_cells_in_design`).
  For CLA2/CLA4 these are DG_AND2_2X1, DG_NAB_C2, DG_NA_BCD, DG_OR2_2X1 and
  FADDR_3X2.
- **Override:** `<NgSpice>/<Top>/power_models.yml` with `swap: [A, B]`
  lists exactly which cells; `swap: []` turns class models off.
  `characterize_cell_power.py` adds the cell to its own testbench's file.
- **iVerilog** only swaps cells that have a generated power model (an
  `` `ifdef PWR_<cell> `` block). A ver_lib cell such as KM_NAB_C2 has none,
  so in iVerilog it is charged only its pins and wiring. Swift synthesizes
  its events either way.
- **The flip-flop calibration check** (§5.3) is skipped only for designs
  with no sync cells at all. A mixed design (TST_CNTRM8, with class-model
  buffers in S2D2) keeps it.

The Run Simulation label shows "(power models: …)" when cells are swapped.

---

## 9. Stimulus

The estimate is only as representative as its input activity. The
**Edit Inputs ▾ → Coverage…** generator (`lib/coverage.py`; details in
`docs/Coverage_Testbenches.md`) writes one sequence to both the SPICE sources
and the iVerilog/Swift specs.

**Which inputs are driven:**
- in an `async` circuit, every input except VDD/VSS;
- in a `sync` circuit, every input except VDD, VSS, INIT, CP, CN and CLK.
  It warns before driving a sync circuit's inputs.

**Modes.** Changes start at 1·PER and happen every period.
- **Binary Count** and **Gray Code Count**.
- **Random Inputs**, with a seed.
- **All (old, new) Input Pairs**: a walk that takes every ordered pair
  exactly once per lap, 2ⁿ·(2ⁿ−1) periods (56 for 3 inputs). This is the
  stimulus for the class model.

**Options:**
- **Invert Values** — the IDL drivers invert.
- **one_hot** — keeps a bus one-hot at the cell (§6.6).

`coverage.yml` stores the last settings per design.

For a design-level estimate, use a stimulus that resembles real operation.
Pair coverage and random inputs are characterization stimuli, and they
over-represent multi-input changes compared with most real traffic.

---

## 10. Running an estimate

How long each step takes on a large bench (simulation, VCD conversion, power): §2.4. With *Count Power* (the
default for iVerilog, §2.6) the window is whole periods.

1. Set **Simulator** to iVerilog or Swift, then **Run Simulation**. After
   renaming an instance, one fresh run is needed: the old VCD is keyed by the
   old name, and **Display** alone won't regenerate it.
2. **Measure ▾ → Power…** opens the digital dialog. Make these choices:
   - **Circuits:** every instance of the hierarchy can be ticked. **Probe
     Power** on the tree pre-ticks them.
   - **Start after:** in PER or time units. The default is 1.9·PER. Start
     after the reset and initialisation activity.
   - **N periods.**
   - **Model:** ALL or REGS (§1.4).
3. Before computing, the UI does the following:
   - converts the dump if it is stale (§2.1);
   - builds the table if it is missing, or offers to regenerate it if it is
     out of date (§3.7);
   - runs the flip-flop calibration checks (§5.3) unless they don't apply
     (§8);
   - warns if the design uses only placeholder values.
4. **Results:**
   - one row per circuit, with I-Avg, Power and Ceq;
   - saved in `Measurements.yml` under `power_digital`, keyed
     `<CIRCUIT> [REGS] (start–end PER)`;
   - details in `power_meas_debug.log`.

**Simulation → Activity Rprt** (iVerilog; reads the change list, so after a counted run it sees only the displayed
nodes and says so: run with *Count Power* off, §2.6) lists every flip-flop (each VCD
scope with an `integer chngs` counter) with its `STATE` transitions in a
window, its activity per period, and its REGS power, plus their sum. This
is the transition-density ranking that the minimization flow (§12) starts
from.

**Simulation → Power Hierarchy Rprt** (iVerilog or Swift) gives the ALL-mode
power of every instance, async cells included, so it also works for a
design with no registers (TST_CLA16). Each instance's number is what
Measure → Power gives for it alone. It has three tabs:
- **Hierarchy:** a tree, with each level sorted from most to least power.
  The "(nets at this level)" row is the part of an instance's power that
  isn't in any child: nets that no child drives, such as the testbench
  inputs.
- **Leaf cells:** every leaf instance, sorted.
- **By cell type:** leaf power summed per cell type.

The report is written to `<project>/<module>_power_hier.yml`. It computes
every instance in one pass (`_compute_digital_power_core(...,
all_scopes=True)`), and that gives the same numbers as measuring each
instance on its own.

**Comparing with SPICE.** Use the same Coverage stimulus and the same
window. Then compare like with like:
- a cell instance against that instance's supply probe;
- a whole testbench (VDUT) against the cell **plus** the energy its input
  drivers deliver. The digital estimate charges the input nets; in SPICE
  that energy comes from the drivers' supply.

---

## 11. Swift simulator

Counting changes during the run (§2.6) is not done for Swift (designer, 2026-12-18: dropped until needed). Its change
files are small (all 264 in `DumpDir` total 130 MB, the largest 17 MB), and counting would have to wait past
`Circuit.mergeBits`, which rewrites changes up to 4,096 entries back, and sample the power-model cells' inputs for
`lib/pwr_events.py`.

Swift already charges class events in Python after the run (step 2 below,
`lib/pwr_events.py`). That is the route §7 takes for both simulators: a
line is charged from the change list (§7, step D3).

Swift can't swap cells for power models, and its dump didn't fit the
estimator:

| | iVerilog (vcd2swift) | Swift |
|---|---|---|
| Files | `TB_<M>Map/Chngs.json` | `<M>Map/Chngs.json` |
| Root | TB `(0,)`, DUT `(0,0)` | DUT `[0]` |
| Time | PER units | ps |
| `id_code` | yes | no |
| t=0 snapshot | yes | real changes only |

Rather than change Swift, the Swift dump is post-processed in Python
(2026-10-14, 671439e). With **Simulator: Swift**, the first digital Measure
after a run does the following (`_load_digital_chngs`):

0. **What is saved** (2026-12-17). With *Save All Nodes* off, the window gives SimRun a list (`--save-list
   <TB>/verilog/swift_save_list.yml`: displayed nodes, probed instances with everything inside them, the specs'
   SaveNds); the top level's nodes are always saved. `<M>ChngsInfo.json` records the list (`save_only`), and power
   of an instance that isn't in it is refused. The Power Hierarchy report needs every node: tick *Save All Nodes*.
   Headless runs (`sim_compare.py`) save every node. Only saved changes count for SimRun's limit (`maxSavedChngs`);
   when it is reached, the insides of probed instances stop being saved (power then covers the periods before), and
   the displayed and top-level nodes go on to the end of the run.
1. **`lib/swift_tb.py`** rewrites the dump in the TB layout.
   - The Map is built by `vcd2swift.build_map()` from the same CircuitLib,
     and checked against Swift's own Map.
   - circIndxs get a leading 0, and times are converted to PER.
   - An `id_code` is assigned per physical net, by a union-find over the
     instance port connections.
   - A t=0 snapshot record is added for every node.
2. **`lib/pwr_events.py`** synthesizes the `E_*` events of the class-model
   cells (§8).
   - It samples each instance's inputs at `(k + 0.8)·PER`, up to the end
     of the run.
   - It calls the same `classify()` (`lib/pwr_classes.py`) as the SPICE
     fit, so the predicates are never translated into another language and
     can't drift.
3. The result is written as `SW_TB_<M>Map/Chngs.json`. It is rebuilt when
   the Swift dump, `power_models.yml` or any `power_classes.yml` is newer.

The rest of the estimator is the same for both simulators. Unit tests:
`vy -m unittest tests/test_swift_power.py`.

Why not classify inside Swift's `setNode`, as a first draft planned?
- A class is a whole-vector change between two samples. Classifying per
  node update would split a two-input change into two one-input ones
  (FADDR `E_G2FH`, 40.9 µW, would become 2 × `E_S1`, 9.9 µW), and would
  count glitches.
- Virtual nodes would never appear in Swift's Map.
- The specs are keyed by cell in the testbench folders, not per top level.

**Verification (2026-10-14):**
- **Synthesizer vs the iVerilog power models.** Identical events on all
  four testbenches checked:

  | Testbench | `E_*` events |
  |---|---|
  | TST_HADDRA | 89 |
  | TST_HADDRB | 100 |
  | TST_HADDRC | 102 |
  | TST_FADDR_3X2 | 114 |

- **TST_HADDRC, Swift vs iVerilog.** The transition count of every node
  matches. Over 128 periods both give HADDR 12.9147 µW (ALL) and 9.7407 µW
  (REGS), and VDUT 16.9693 µW (ALL).
- **TST_FADDR_3X2.** The `E_*` energy is identical. ALL mode gives Swift
  17.67 µW, iVerilog 18.80 µW and SPICE 17.72 µW. The difference is SUM:
  iVerilog's `specify` delays create glitches (81 edges against Swift's 58).

**Open (Swift):**
- No flip-flop testbench runs in Swift yet, so REGS and flip-flop tables
  are unchecked there:
  - TST_CNTRM8 and TST_CNTR8G stop with `Circuit.swift:618: Evaluation
    order not determined`;
  - TST_DR_3X2 stops with `Sim.swift:890: Unknown node name chngs`.
- A port tied to a bit or part select or a concatenation keeps its own
  id_code, so it isn't deduplicated with the parent net.
- The Swift spec of TST_FADDR_3X2 is a stub; the check above used a
  converted copy of the iVerilog spec.

---

## 12. Roadmap: done and to do

### 12.1 The goal: gated flip-flop minimization

This is the flow the estimator was built for. It was drafted in early August
2026 (`docs/Power_Minimize.md`, and the first notes in TwosCmplt).

1. **Static analysis.**
   - List every flip-flop instance: an instance whose module is a key of
     `PowerConfig/<Top>/replacements.yml`, which maps each flip-flop to its
     self-clock-gated equivalent (e.g. `DG_DR_3X2 → DG_DER_3X2`,
     `pin_compatible: true`).
   - Write `flip_flops.yml`, keyed by circIndxs, with `module`, `name`,
     `swappable`, `replacement`, `transition_count` and
     `transition_density`.
   - Build the capacitance table.
2. **Scenarios.** Hand-made stimulus specs in
   `PowerConfig/<Top>/scenarios/*.yml` (`wave_edit.py` / `makeTB.py`
   format), named by file stem.
3. **Original run.**
   - Simulate each scenario.
   - Fill in each flip-flop's transition count and density (changes per
     clock).
   - Sort two lists: `ff_low_to_high` (swap candidates) and
     `ff_high_to_low` (most active).
   - Compute the per-circuit power tree (self and total power), and write
     it to `power_original.yml`.
4. **Swap.**
   - Copy the schematic.
   - Replace every flip-flop whose density is below `swap_threshold`
     (`config.yml`, e.g. 0.25) by its replacement.
   - Netlist the copy. The hierarchy stays identical, because only leaf
     primitives change.
5. **Minimized run.** Run the same scenarios and write
   `power_minimized.yml`.
6. **Compare.** `delta_power` per circuit, shown as a tree, with a check
   against `min_power_reduction_percent` (e.g. 30).
7. **Per-flip-flop refinement** (from the TwosCmplt draft):
   - after the swap, re-simulate, and swap back any flip-flop whose own
     power fell by less than 30%;
   - mark it `NOT_SWAPPABLE` in the flip-flop dictionary;
   - repeat for the input sets that gave the highest power, over a set
     number of simulations.
8. **Later ideas**, from the TwosCmplt draft and README:
   - capacitances that change during simulation;
   - wiring estimates that grow with hierarchy level (closer to the top
     means longer wires);
   - switching blocks that don't need speed to a lower supply.

### 12.2 Done

| What | When / commit |
|---|---|
| Static capacitance table from CircuitLib fan-out (`init_static_capacitance.py`, `lib/power_utils.py`); validated on DVDR4 (CLK = 4 × TFF.CLK) | 2026-08-09, 3bb1085 |
| Digital Measure ▾ → Power for iVerilog/Swift; circIndxs mapping; ½·C·VDD² | 2026-08-10, 6b9e579 |
| Hierarchy: no double counting, child ports zeroed, half-open window, port-direction rule | 2026-08-10/11, 17cca0c, bf9f068, 57cd0a6 |
| ALL / REGS modes, `regs_total_capac`; TST_DR_3X2 / TST_DER_3X2 calibration | 2026-08-11, aef48b0 |
| `solve_spice_calibration.py`, scaffold, Calibration Window dialog, overrides re-applied | 2026-08-17, 525184f, ccb5e7d |
| Activity Report with per-flip-flop power (this is step 3's density ranking for one run) | 2026-08-17, 0c2360f |
| SPICE probe fixes: |i| integral, `count_events`, Events/period override | 2026-08-24/31, 7ec4680, 3b6fd92 |
| Coverage stimulus generator | 2026-08-25, 2ae9d1d |
| CP/CN clock pairs in REGS; per-cell reuse of flip-flop values; shared-clock attribution | 2026-08-31 – 09-02, a876981, f132d39, 6d7005b |
| Speed: skip stale reconversion, JSON change lists, caching | 2026-09-02, 01a809b |
| Transition-class power models for async cells (FADDR_3X2), generated Verilog models | 2026-10-13, 2399a83, b5d67ff |
| Input pin capacitance from the drivers' current (replaces the planned ramp script, item 1 of `docs/Power_Minimize_Remaining.md`) | 2026-10-13, c1beec2 |
| Async testbench generator | 2026-10-13, 7a14ded |
| Swift power estimate (adapter + synthesized events) | 2026-10-14, 671439e |
| Table-out-of-date check, Regenerate from the UI, wiring rule 2 fF + 1 fF/input | 2026-10-14, 6ea89e3, 7a576af |
| Batch characterization of all async cells, joint toggle fit, one-hot muxes, automatic class-model selection | 2026-10-15, 53e8c4a |
| Bus nets per flipped bit; DG_EMX_4X1 calibrated | 2026-10-15, 37d0d4b |
| Negative E_* class energies charged; leaf drivers' output capacitance through block ports | 2026-10-16, 6497cbc |
| Wiring rule as capacitors in SPICE (Simulation → Add Wiring Capacitance) | 2026-10-16, 44bdaba |
| Per-cell leakage (`characterize_leakage.py`), removed from class/toggle energies, added by the estimator | 2026-10-16, 7e9fb4b, 0b52352 |
| Flip-flop leakage (frozen transient), taken out of the flip-flop calibrations | 2026-10-16 |
| Only gated/ungated flip-flop pairs allowed (`docs/Flip_Flops.md`, enforced in the estimate); pair leakage from the gated quiet window | 2026-10-17 |
| Count Power: change counts per net bit during the iVerilog run (Rust `vcd_count` through a FIFO, `lib/count_chngs.py`), default on; same power to relative 1e-9 on 4 benches; iVerilog against Arch Sim + Timing with glitches split (`vcd_count --settled`) (§2.6) | 2026-12-18, SimLib 540afda8, f28d4f7d, 44f743f7; verilogParse 06f4930; TwosCmplt_Lib 589d92e, 4ad06f0 |
| VCD covers every node the table needs (item 8 of `docs/Power_Minimize_Remaining.md`): vcd2swift dumps all scopes, and the table check compares names | 2026-08 – 10 |

### 12.3 To do

**The minimization flow** (none of it is built yet; the estimator is the
part that exists):
- [ ] `replacements.yml` and the `flip_flops.yml` scan (step 1).
- [ ] Scenario specs per design (step 2).
- [ ] A batch power report written to a file (`power_original.yml`, a
      self/total tree), instead of the interactive Measure (step 3).
- [ ] The schematic-swap script (step 4).
- [ ] The comparison report (step 6), then per-flip-flop swap-back (step 7).
- [ ] A first end-to-end validation on a small design (DVDR4, DDFS, or a
      register file): identical hierarchy, functionally equivalent swaps,
      plausible savings dominated by clock gating.

**The §7 algorithm** (steps marked *new* in §7.3):
- [ ] The gate table extended (§7, step A1): every held setting, a load
      sweep per output, a load range that covers design loads; the
      cross-term check (step A2).
- [ ] Every async cell a design uses in the gate table, added as needed
  (63 cells on 2026-10-23, all the adders among them; docs/StaticAnalysis_101.md
  §2.5, "Adding a cell").
- [ ] Output loads per instance (step B2), the transition grouping and
      lookup (steps D1–D3), no double counting (step D4), leakage per state
      (step E1), and the report (step G1).
- [ ] The decisions open in §7.5: τ, the fallback, cells with state.
- [ ] The §13.1 designs run both ways against SPICE; then retire the
      toggle and class models (§6) and the power models (§8).

**Estimator accuracy:**
- [ ] Bus bits with fan-out above 1, or driving large inputs; the internal
      output capacitance of cells driving a bus; concatenated connections
      (§3.6).
- [ ] Real wiring, from layout extraction, to replace the 2 + 1 fF/input
      rule.
- [ ] Calibration for the remaining sync cells, so that ALL mode on
      designs with flip-flops isn't built on placeholders. Done as of
      2026-10-26: all 18 flip-flop pairs, the latches
      (`characterize_latch.py`), the dividers and clock selectors
      (`characterize_divider.py`). Left: 15 sync cells in
      `docs/CELL_COVERAGE.md` with no testbench, none used in a design, each
      waiting for a gated twin from the designer; and the differential
      (CML) cells, deferred.
- [ ] A SPICE run of CLA2/CLA4 with the same stimulus, to check a
      datapath design end to end (no NgSpice project for CLA2 yet).
- [ ] Compare SPICE and iVerilog for TST_CNTRM8 on the same stimulus and
      window. The SPICE figure in its `Measurements.yml` (485.9 µW, July
      2026) comes from a different run.
- [ ] The 14 async cells without a testbench:
      - 11 have no symbol with that MODEL: DG_INV, DG_INV1_1X1,
        DG_INV4/6/8/20, DG_NAND2_4X1, DG_S2DIFF_1X2, HADDR_2X2,
        DG_NA_BC_BD and KM_EMX_4X1;
      - TILO, TIHI and DMMY have no inputs.

**Swift:**
- [ ] Flip-flop designs in Swift (§11).
- [ ] Optionally, use `pwr_events` for iVerilog too, and retire
      `makeTB --power-models` and `pwr_diglib28_vl.v`.

**Tooling** (verilogParse; patches offered, not drafted):
- [ ] `parse_ast.py` silently writes no `.mod` for non-ANSI bus
      declarations (`input [3:0] S;`).
- [ ] `module_index.py` matches `module <name>` inside comments.

---

## 13. How good is it: accuracy and limitations

### 13.1 Digital estimate vs SPICE

All results below are for today's code: async cells by the toggle and class
models of §6. The §7 algorithm hasn't been measured yet (§7.5, item 6).

Each comparison below uses the same stimulus in both simulators and the same
window. **In-sample** means the SPICE run was also the one used to calibrate.

| Design / instance | Digital | SPICE | Error | Notes | Source |
|---|---|---|---|---|---|
| TST_HADDRA, HADDR (class model) | 14.96 µW | 15.17 µW | −1.4% | 128-period random, in-sample | `docs/Verilog_Power_Estimate.md` |
| TST_HADDRA, whole testbench | 18.23 µW | 18.75 µW | −2.8% | SPICE = cell + input drivers | same |
| TST_FADDR_3X2, FADDR (iVerilog) | 18.75 µW | 17.72 µW | +5.8% | 128-period random, not used in the fit; SUM glitches from `specify` delays | same |
| TST_FADDR_3X2, FADDR (Swift) | 17.67 µW | 17.72 µW | −0.3% | no SUM glitches in Swift | `docs/SwiftPowerSim.md` |
| TST_FADDR_3X2, whole testbench | 25.0 µW | 24.6 µW | +1.6% | SPICE = 17.72 + 6.88 µW of drivers | `docs/Verilog_Power_Estimate.md` |
| TST_CLA16, CELL (Swift) | 644.5 µW | 711.7 µW | −9.4% | 128 periods at PER 250 ps; SPICE with wiring caps (§3.2); digital = 551.2 dyn + 36.9 leak + 56.4 µW on CELL's outputs that SPICE charges to XCELL | 2026-10-16 |
| TST_CLA16, CELL (iVerilog) | 729.2 µW | 711.7 µW | +2.5% | same; +97.3 µW on the outputs; more glitches than Swift | 2026-10-16 |
| TST_DER_3X2, DE1, 3–5 PER | 196.01 µW | 196.00 µW | 0.0% | in-sample (calibration windows) | `docs/plan.md` |
| TST_DER_3X2, DE1, 7.2–9.2 PER (quiet) | 3.08 µW | 3.08 µW | 0.0% | in-sample | `docs/plan.md` |
| TST_DR_3X2, D1, active / quiet | 152.51 / 40.42 µW | same | 0.0% | in-sample, earlier probe reading | `docs/plan.md` |
| TST_CNTRM8 parent vs sum of flip-flops (REGS) | 456.99 µW | — | identical | consistency, not SPICE | `docs/Verilog_Power_Estimate.md` |

Re-run 2026-10-23, after the testbenches' input drivers became IDL_INV1 at
the technology's IR, IF (8-9 ps edges instead of 32 ps) and the async
cells were re-characterized with them. Same stimulus, 1–129 PER, PER
250 ps, SPICE with wiring caps; CELL alone (supply probe vs `vdut.cell`):

| Design | SPICE | iVerilog | Swift |
|---|---|---|---|
| TST_CLA2 | 58.46 µW | 53.04 µW (−9.3 %) | 50.67 µW (−13.3 %) |
| TST_CLA4 | 149.75 µW | 128.69 µW (−14.1 %) | 122.42 µW (−18.3 %) |
| TST_CLA8 | 321.12 µW | 268.23 µW (−16.5 %) | 255.33 µW (−20.5 %) |
| TST_CLA16 | 678.87 µW | 526.01 µW (−22.5 %) | 544.52 µW (−19.8 %) |

**(open)** The estimates fell 15–28 % against 2026-10-16 (CLA16: iVerilog
729.2, Swift 644.5 µW) while SPICE fell 4.6 %, and the error grows with the
design. Probable cause, not yet checked: the cells' energies are now measured
with 8–9 ps input edges, while inside the design their inputs are driven
through wiring and fanout, with slower edges and more short-circuit current.

Rows before TST_CLA16 predate the leakage separation of 2026-10-16.

Before that date TST_CLA16 read SPICE 415.6, Swift 561.4 and iVerilog
600.0 µW. The gap was wiring that only the digital side had (+221 µW),
negative E_* values dropped (+28 µW), inverter output capacitance lost
behind block ports (−29 µW) and leakage (−31 µW).

The flip-flop rows match exactly because the unknowns were solved from
those same windows. They show that the model can represent the cell, not
that it predicts other traffic.

The async-cell rows are the real test: random traffic, with the class model
fitted on pair coverage, lands within about ±6% for a single cell, and
within about 3% for a whole testbench.

### 13.2 Cell-model fit

The fit error is the r.m.s. error of the model against the measured SPICE
energy, as a percentage of the energy in a block of 16 periods.

**Toggle-model cells** (`fit_rms_pct` in `transition_energy.yml`, measured
directly per 16-period block):

| Cells | Fit error |
|---|---|
| INV, BUF (14 cells) | 0.0% |
| DG_MX_4X1, DG_EMX_4X1 (one-hot selects) | 3.3%, 3.4% |
| 8-input PRPF, PRPA, PRGT4 | 8.5–10.2% |
| NOR2_2X1, NOR1_2X1 | 8.9%, 10.0% |
| NAND2_2X1, NAND2_3X1, NAND1_2X1, NOR1_3X1, NAND1_3X1 | 14–24% |
| NAND1_4X1 | 39.4% |

Over a whole run the fitted total equals the measured total. The per-block
error comes from what a per-pin/per-toggle model can't express: in a NAND,
the energy of an input change depends on the other inputs' values.

**Class-model cells** (35 cells). The error was computed from each class's
spread over its periods, weighted by the class's share of the energy.
- Per period, the error relative to the mean energy per period is 0.2–40%,
  with a median of 15%.
- Over 16 periods it is about a quarter of that, assuming independent
  periods: **0–10%, median 4%**.
- Best: SNGL2DIFF 0.0%, DIFF_BFR 1.5%, HADDRB 1.7%, EXOR 1.9%.
- Worst: PRPB 10.1%, NABC_ABD 9.0%, DIFF_BFRE 8.4%, NA_BCD 7.8%. These are
  cells with many inputs and many classes, where merging pairs within ±10%
  loses detail, or cells whose energy depends on internal state that the
  input vector doesn't show.

### 13.3 What limits the accuracy

Ordered roughly by how much each matters for a design-level number:

1. **Wiring is a rule, not extraction.** 2 fF + 1 fF per input. On a small
   cell's nets, wiring is the largest term (for example 3 fF against a
   0.5 fF pin). The real value could easily be half or double. This is the
   biggest single uncertainty for any design that isn't a characterization
   testbench.
2. **Placeholder pins.** Cells that aren't characterized are charged 2 fF
   per pin; characterized pins are 0.2–4.7 fF. Flip-flop pins and ALL-mode
   flip-flop internals are only as good as the calibrated cells (§5).
3. **Bus rule.** Each bus bit is assumed to drive one typical input (§3.6).
   Fan-out above 1, large loads, and drivers' internal capacitance on buses
   are missed. A bus bit often feeds a single sub-block pin, so for a
   datapath such as CLA4 the error is mainly the 3 fF wiring guess per bit.
4. **Glitches depend on the simulator.** iVerilog's `specify` delays make
   output glitches that SPICE and Swift don't. Each glitch edge is charged
   the full output load. This gave +5.8% on FADDR_3X2 in iVerilog, against
   −0.3% in Swift. Real circuits glitch too, so neither is exact.
5. **Class sampling at 0.8·PER.** This assumes one input change per period,
   settled by 0.8·PER. Inputs that change twice in a period, or settle
   late, are classified by their net change only.
6. **Per-period scatter.** About 10–25% per period for many cells. It
   averages out over long windows (16 periods: about 4%). Short windows
   carry this noise.
7. **Stimulus.** Class energies are fitted on pair coverage, and the
   estimate is only as representative as the simulated traffic (§9).
8. **Load dependence of a cell's own energy (today's code).** A toggle or
   class energy is fitted at one testbench load and used at every load. The
   gate table shows a cell's energy rises with load faster than the load
   alone (K up to 1.17), and by up to 2× between settings of the held
   inputs. §7 takes both from the gate table.
9. **Not modelled:**
   - leakage weighted by the time spent in each input state (the mean
     over states is charged, §1.5; §7 step E1 changes this);
   - short-circuit power, beyond what the calibration absorbs into the
     capacitances;
   - supply variation;
   - process, voltage and temperature corners: all values are from one
     typical SPICE corner at VDD = 0.8 V and PER = 100 ps, and the
     energies scale with VDD² only approximately.

### 13.4 Expected accuracy by use

| Use | Expected accuracy | Why |
|---|---|---|
| Ranking flip-flops for gating (REGS, Activity Report) | Good. Ranking depends on relative activity, which the simulation gets exactly. | Same calibrated cell for each candidate; errors cancel. |
| A characterized cell or small block vs SPICE, same stimulus (ALL) | ±2–6% | §13.1 |
| A whole design built from characterized cells (ALL) | About ±10% against SPICE with the same wiring (TST_CLA16: Swift −9%, iVerilog +3%) | glitches split Swift and iVerilog; the absolute figure still hangs on the wiring rule (§13.3, item 1) |
| Designs with uncharacterized cells | ±50% or worse on those cells' nets | placeholders |
| Relative change between two variants of one design (e.g. gated vs not) | Better than the absolute figure | most systematic errors are common to both |

**In short:** the method is sound and checked where SPICE references exist.
It is within a few percent for characterized cells under the same stimulus,
and its weak points are known: wiring, buses and uncharacterized cells. Use
absolute design-level numbers with care until the CLA2/CLA4 comparison is
done. Use relative numbers, and flip-flop rankings, with confidence.

---

## 14. Library characterization: formalize and automate

**Goal.** Take a new digital standard-cell library, in another technology,
and characterize it for power estimation and minimization with as little
designer intervention and direction as possible. That is, take it from
SPICE models, schematics and Verilog models to a filled
`_cell_capacitances.yml`, allowed flip-flop pairs and a validated
estimate.

**Two flows today.**

| Flow | Cells | Automation now | Manual steps now |
|---|---|---|---|
| Async cells (§7; today's code §6) | `circuit="async"` combinational cells | Under §7: `gate_line.py` runs each cell's own schematic and writes its gate-table lines and leakage (§7, step A1). Today: `gen_tst_schematic.py` makes the testbenches; `characterize_cells.py` runs SPICE, picks toggle or class model, fits, measures leakage, applies | blocked cells; checking the fit reports |
| Flip-flops (§5, §5.7, `docs/Flip_Flops.md`) | `circuit="sync"` cells, in gated/ungated pairs | `gen_tst_schematic.py --ff-cells` (testbenches), `characterize_ff.py --pair` (stimulus, SPICE + iVerilog, automatic windows, known values, auto `regs_total_capac`, leakage, solve) | registering the pair; reviewing the result |

The formal procedure is `docs/Library_Characterization.md` (stages S0–S8).
`vy characterize_library.py` runs it: status, plan, and whatever is
missing.
The flip-flop flow was automated on 2026-10-17 (`characterize_ff.py`),
piloted on DS_3X2/DES_3X2 and regression-checked on DR_3X2/DER_3X2. What
follows is the plan that led there; the remaining items are listed in
`docs/Library_Characterization.md` ("Migration" and "deferred").

**Next: formalize, then automate.**

1. **Formalize** both flows as one written procedure. For each stage it
   names the inputs, outputs, technology parameters (VDD, temperature, PER,
   models, load), acceptance checks, and what the designer must supply.
   The designer's part should shrink to: the cell schematics, symbols and
   Verilog models, the pair list, and which designs or blocks are exempt.
2. **Automate** the manual flip-flop steps:
   - a flip-flop testbench generator, like `gen_tst_schematic.py` for async
     cells;
   - windows chosen and measured automatically: transition counts from the
     digital change list, power from the SPICE `.raw`;
   - `regs_total_capac` computed, not entered by hand;
   - pair registration checked against the Verilog models.
   Then one batch command characterizes a whole library, async and sync,
   with a status report like `characterize_cells.py --status`.
3. **Technology independence.** Today's paths and assumptions are fixed for
   one library: `diglib28_vl.v`, `std28_lib`, the IDL driver cells, VDD
   0.8 V, PER 100 ps. They should move into one per-library configuration
   file.

**Verification is mostly deferred.** There is no second library yet. Until
there is, the automated flow is checked by reproducing this library's
existing calibration: the re-run must reproduce `_cell_capacitances.yml`,
within the fit tolerances, and the §13.1 comparisons against SPICE. A real
check needs a second technology.

Development of the missing gated flip-flops runs in parallel
(`docs/FlipFlopDev.md`). Each new pair is a test case for the automated
flip-flop flow.

---

## Appendix A. Files and tools

| File | Purpose |
|---|---|
| `run_sim_ui.py` | Sim UI. SPICE probes and measurement (`_compute_power_from_raw`, `_count_events`); digital measurement (`_compute_power_from_digital`, `_compute_digital_power_core`); dump loading (`_load_digital_chngs`); table checks; Calibration Window; Activity Report; class-model selection (`_swapped_power_model_cells`). |
| `init_static_capacitance.py` | Builds `capacitances.yml` (§3). |
| `tools/iv_run.py` | iVerilog run of one or more benches from the command line, as *Run Simulation* does, with its run time (§2.5). |
| `generate_default_input_capacitances.py` | 2 fF placeholder `input_capacitances.yml`. |
| `solve_spice_calibration.py` | Flip-flop solve, scaffold, `--apply` (§5). |
| `regen_power_testbench.py` | Regenerate CircuitLib and the table, with a check of every value (§3.7). |
| `characterize_cells.py` | Batch async characterization, `--status` (§6.6). |
| `run_record.py` | The characterization results list (`--list`), and re-running any run in run_sim_ui.py from its run record: [Characterization_Runs.md](Characterization_Runs.md). |
| `characterize_cell_power.py` | Toggle and class fits, `--apply`, spec init (§6). |
| `gen_tst_schematic.py` | Async-cell testbench schematics. |
| `gen_pwr_model.py` | iVerilog power models → `pwr_diglib28_vl.v`. |
| `characterize_cells.yml` | Blocked cells; per-cell stimulus constraints. |
| `lib/power_utils.py` | Hierarchy walk, node indices, load and driver tables, wiring rule, bus helpers. |
| `lib/coverage.py` | Stimulus sequences; `diglib28_circuit_param`. |
| `lib/pwr_classes.py` | `classify()`, shared by the fit and by Swift. |
| `lib/swift_tb.py`, `lib/pwr_events.py` | Swift adapter and event synthesizer (§11). |
| `~/.xschem/verilogParse/vcd2swift.py` | VCD → Map/Chngs. |
| `~/.xschem/verilogParse/makeTB.py` | iVerilog testbench and run; `--power-models`. |
| `TwosCmplt/Resources/CircuitLib/*.yml` | The hierarchy every tool reads. |
| `docs/Coverage_Testbenches.md` | Design of the Coverage generator. |

## Appendix B. Glossary

| Term | Meaning |
|---|---|
| **circIndxs** | Instance path as indices: `(0,)` the testbench, `(0,0)` the DUT, then child positions in `behav_blcks`. |
| **nodeIndx** | A node's index within its module: io_ports, then declarations, then VDD/VSS. |
| **id_code** | VCD identifier of a physical net; one id_code across all hierarchy levels. |
| **Map / Chngs** | Per-module node lists / the list of value changes (`TB_<Top>…json`). |
| **Ceq** | Equivalent capacitance: energy / VDD² (window), or charge per event / VDD (SPICE per-event). |
| **total_capac** | A net's capacitance in the table (fF); per bit for `nbits > 1`. |
| **ALL / REGS** | Charge every node / only flip-flop clock and state nodes (§1.4). |
| **regs_total_capac** | The larger `STATE` value used in REGS mode. |
| **Gate table** | `TechCal/<tech>/gate_table.yml`: per cell, the energy and delays of every input transition at three loads (docs/StaticAnalysis_101.md §2; §7). |
| **Input transition, line** | A change of an instance's input vector, *old → new*; the gate table's entry for it (§7.1). |
| **Toggle model** | Per-input and per-output internal capacitances of a plain gate (§6.2). Today's code; replaced by §7. |
| **Class model, `E_*`** | Energy per kind of input-vector change of an async cell (§6.3). Today's code; replaced by §7. |
| **Power model** | Generated Verilog version of a class-model cell that toggles `E_*` regs. |
| **VCP probe** | 0 V source in series with an instance's VDD (`VCP_<inst>_VDD`). |
| **IDL_INV1 / IDL_INV2** | Behavioural inverters used as loads and drivers in testbenches. |
| **Placeholder** | 2 fF pin, or the old 5 fF wiring; not a measured value. |

## Appendix C. Where the old documents' content went

Each of these files is kept, with a pointer to this one at the top. Where
they and this file differ, this file is current.

| Old file, section | Here |
|---|---|
| `docs/Power_Minimize.md`, intro, "Static analysis" | §12.1 (steps 1–2) |
| "Static capacitance initialization", "Generating the capacitance files" | §3, §2.3 |
| "SPICE calibration scope, for now" | §5.1, §5.6 |
| "Power calculation from VCD transitions", "From VCD to change list" | §1.1, §2.1, §2.2 (bus records corrected) |
| "Computing energy per circuit", "Hierarchical aggregation" | §1.2, §1.3 |
| "Comparing original and minimized circuits" | §12.1 (step 6) |
| "ALL vs REGS measurement modes" (incl. the shared-clock limitation, since fixed) | §1.4 |
| "Power estimation flow", "Test simulations and power estimation" | §2.1, §12.1 |
| "Where the rest of this is documented" | this file |
| `docs/Power_Minimize_Remaining.md`, items 1–8 | §12.2 (done), §12.3 (to do); item 1 → §6.5 |
| `docs/plan.md`, "Plan: Power estimation after a digital simulation" | §10, §1.2, §12.2 |
| `docs/plan.md`, "Fix: TST_DR_3X2 digital power estimates too high" | §3.5, §5.5, §13.1 |
| `docs/plan.md`, "Feature: ALL vs REGS …", follow-ups | §1.4, §4.4 |
| `docs/ceq_formulas.md`, Clock Timing, Case 1, Case 2 | §4.2 |
| `docs/ceq_formulas.md`, `count_events`, Events/period override, History | §4.3 |
| `docs/ceq_formulas.md`, "How to distinguish the cases in code" | §4.1 (`_supply_probing` / `_behavioral_probing` in `run_sim_ui.py`) |
| `docs/Verilog_Power_Estimate.md`, Overview, Quick checklist | Overview, §5.3 |
| Prerequisite: schematic conventions | §5.2 |
| Steps 1–3 | §2.1, §3 |
| Step 4, 4a, 4b, `known_capacitances_f`, `regs_total_capac` | §5.3–§5.5 |
| Step 5, shared per-cell reuse | §5.5, §5.6, §1.4 |
| Steps 6–7 | §2.1, §10 |
| Async cells: transition-class power models, Files, Procedure, FADDR classes | §6.3–§6.5, Appendix A |
| Swift simulator | §11 |
| Checklist / pitfalls | §5.3–§5.5, §10 |
| `docs/Async_Cell_Characterization.md`, §1–§3 | §6.6 |
| §4 How the power is estimated | §3.1, §6.2, §6.3, §8 |
| §5 Known limits | §3.6, §6.6, §12.3 |
| `docs/SwiftPowerSim.md`, all sections | §11 |
| `docs/Coverage_Testbenches.md` | §9 (summary; the file remains the design reference) |
| TwosCmplt `docs/Power_Minimize.md` (early draft) | §12.1 (steps 1, 7, 8) |
