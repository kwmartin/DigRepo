# Characterizing a digital library for power estimation and minimization

**Goal.** Take a standard-cell library, in any technology, and characterize
it for the digital power estimate and the gated-flip-flop minimization with
as little designer intervention as possible. "Characterized" means:
- `PowerConfig/_cell_capacitances.yml` holds every cell's energies, pin
  capacitances and leakage;
- `PowerConfig/flip_flops.yml` lists the gated/ungated flip-flop pairs;
- the estimate agrees with SPICE on reference designs.

> **Which cells are characterized, and which are not:**
> [CELL_COVERAGE.md](CELL_COVERAGE.md), the cells not characterized first
> (`vy cell_inventory.py --md`; stage S1 below).

This is the formal procedure. `docs/Power_Estimation.md` explains the models,
and the stages below point to its sections.

**Status (2026-10-26).** One library, std28 (`diglib28_vl.v`), has been
characterized.
- `vy characterize_library.py --status`: 65 of 80 async cells calibrated
  (HADDRC stale, 14 with no testbench possible); all 18 flip-flop pairs
  calibrated; no flip-flop in use without a pair.
- `docs/CELL_COVERAGE.md`: 128 cells characterized, 54 not (120 uses in
  designs), 64 deferred (differential cells), 10 exempt.
- **Stale without being reported (found 2026-10-26; separate task):**
  SE2DIFFb_1X2, the clock feeder of the gated flip-flops, was redesigned
  on 2026-10-22 (std28_lib a23c9ab). Every gated cell that uses it was
  verified and calibrated before that: DER/DES_3X2, DEX_4X2, REG_3X1,
  DEUR_4X2, DLER_5X2, TLDER_5X2, DEUX_5X2, DLEUR_6X2, DLEUX_7X2,
  JKDER_6X2, JKDEUR_7X2, JKDEUS_7X2. `--status` doesn't list them because
  its stale check compares only the cell's own schematic, not its
  subcells'. Their verification and calibration figures in
  `docs/Flip_Flops.md` describe the old feeder.
- Latches (`characterize_latch.py`, 2026-10-23) and dividers and clock
  selectors (`characterize_divider.py`, 2026-10-24) have their own flows,
  outside `characterize_library.py`.
- The async flow is automated.
- The flip-flop flow is automated by `characterize_ff.py`. It was piloted on
  DG_DS_3X2/DG_DES_3X2 and regression-checked on DG_DR_3X2/DG_DER_3X2.
- One command, `characterize_library.py`, runs every stage that still has
  work (see the end of this document).
- **Async cells are changing method.** `docs/Power_Estimation.md` §7 (2026-10-23)
  takes each async cell's energy per input transition from the gate table
  (`gate_line.py`, docs/StaticAnalysis_101.md §2), linear in each output's load.
  Stages S3–S5 below describe today's async flow (the toggle and class
  models), which stays in use until §7 is implemented and checked against
  SPICE. Under §7, an async cell's S3–S5 become one stage: `gate_line.py
  <tech> <cell> --all` (§7, step A1). Flip-flops (S6) are unchanged.
- There is no second library yet. Steps marked **deferred** can only be
  verified once there is one.

## What the designer supplies

1. **The cells:** SPICE netlists (through xschem schematics), symbols with
   `MODEL=` and `verilog_primitive = true`, and Verilog behavioural models
   with `circuit="async"` or `circuit="sync"`.
2. **The flip-flops in pairs:** for each ungated flip-flop, a pin-compatible
   gated twin. The Verilog models carry `STATE`, `CLKB`, `chngs`, and `ENBL`
   on the gated cell (`docs/Flip_Flops.md`; plan in `docs/FlipFlopDev.md`).
3. **`PowerConfig/library.yml`:** library files, symbol root, test
   conditions (VDD, temperature, PER, transient step), dummy load,
   flip-flop pin-role names.
4. **Decisions** where the tools stop: cells with no testbench possible,
   exempt designs or blocks, and fit reports that fail their checks.

Everything else is the stages below.

## Stages

**Cell and model.** A *cell* is what a designer places: an xschem symbol
(SE2DIFFb_1X2.sym) with its schematic. Its *model* is the Verilog module its
`MODEL=` names (DG_SE2DIFF_1X2). Several cells can share a model: the logic
function is shared, but each cell is characterized on its own circuit
(standard-cell practice), and each instance in a design is charged its own
cell's numbers (S5 below).

| Stage | What | Tool | Automated | Output | Acceptance check |
|---|---|---|---|---|---|
| S0 | Library configuration | `PowerConfig/library.yml` | by hand, once | parameters | paths exist; conditions match the models' corner |
| S1 | Cell inventory | `cell_inventory.py` (`lib/cell_inventory.py`), `lib/flip_flops.py` (`library_modules`) | yes | every library cell: covered, exempt or to do; async and sync cell lists, pairs | every library cell covered by a testbench of its own circuit or exempt with a reason (`vy cell_inventory.py`); every sync cell in a pair, exempt, or listed as to-do (`flip_flops.py --doc`) |
| S2 | Testbenches | `gen_tst_schematic.py --cells` (async: a Verilog model or a cell's symbol name), `--ff-cells` (flip-flops) | yes; hand-built ones are kept | `km_tb_lib/sch/TST_<cell>.sch/.sym` | netlists; one cell under the top; a dummy load on every output |
| S3 | Stimulus and runs | `characterize_cells.py` (async: all pairs or random), `characterize_ff.py` (flip-flops: the standard sequence) | yes | `.raw`, iVerilog change list; the same stimulus in both | the SPICE run reaches the end; the cell supply is probed |
| S4 | Leakage | `characterize_leakage.py` (async: `.op` per held input state; flip-flops: frozen transient) | yes | `leakage_w` per cell | `.op` sane, else re-measured by transient; contention states left out of the mean |
| S5 | Async cell fits (today's code; replaced by the gate table, `docs/Power_Estimation.md` §7 step A1) | `characterize_cell_power.py` (toggle or class model, leakage taken out) | yes | `capacitances_f`, pin and internal capacitances, Verilog power models, stored per cell (see below) | fit error reported per 16 periods; classes cover every pair seen; cells sharing a model compared (`vy cell_inventory.py --variants`) |
| S6 | Flip-flop pair calibration | `characterize_ff.py --pair <cell>` → `solve_spice_calibration.py` | yes | `spice_calibration.yml`, cell values | the gated quiet window is clock-only; solve residuals ≈ 0; no negative value; models verified by the randomized equivalence check (`ff_equivalence.py`) before calibrating |
| S7 | Registration and documents | `flip_flops.yml` (pairs), `flip_flops.py --doc` | partly (the pair entry is written by hand) | `docs/Flip_Flops.md` tables | every pair calibrated; the to-do list reviewed |
| S8 | Validation | the digital estimate vs SPICE on reference designs, wiring on (`docs/Power_Estimation.md` §13.1) | partly | §13.1 rows | within the accuracy the docs claim; **cross-library: deferred** |

### Numbers per cell (2026-10-22)

`PowerConfig/_cell_capacitances.yml` is keyed by model. Each entry records
the cell it was measured on, `characterized_on: <cell>`. A cell of the same
model measured on its own testbench goes under `variants: {<cell>: ...}`, so
measuring one cell never overwrites another's numbers
(`lib/cell_inventory.shared_slot`).

- **Writing.** `characterize_cell_power.py`, `characterize_leakage.py` and
  `solve_spice_calibration.py` take the cell from their testbench: the cell
  it places, as `vy cell_inventory.py` finds it.
- **Reading.** The power estimate (`run_sim_ui.py`) and
  `init_static_capacitance.py` look up each instance's cell in its parent's
  schematic (`lib/cell_identity.py`). They take `variants[<cell>]` when it
  exists, otherwise the model's entry. An instance whose cell differs from
  `characterized_on` is reported: "SE2DIFFb_1X2 uses the numbers of
  SE2DIFF_1X2".
- **One set of classes per model, shared by its cells (2026-10-27).** A
  model has one Verilog power model, so one set of transition classes. When
  a model is measured on several cells (HADDRC and KM_HADDRC), the classes
  are the *common refinement* of each cell's own grouping: two input
  transitions share a class only if every cell put them in the same class,
  so in every cell a class is at least as tight as its own grouping
  (`characterize_cell_power.shared_classes`; designer's option 3a). Every
  cell's spec then has `class_mode: shared` and `shared_with` (the reference
  cell first); each cell is fitted on the shared classes and keeps its own
  numbers (`variants[<cell>]`); the reference cell writes the model's power
  model. `--auto` on any of the model's testbenches refits them all, so
  every cell's characterization run must still exist (a later short run in
  the UI replaces it: re-run `vy characterize_cells.py <TB>`).
  - HADDRC: 40 classes (own: 12 and 19); KM_HADDRC's class model against
    the gate table went from -16 % median / -32 % worst to -5.6 % / -9.8 %,
    HADDRC's from -4.9 % / -11.0 % (its own 12) to -4.0 % / -8.5 %.
  - DG_SE2DIFF_1X2: 11 classes (own 9 and 9); DG_SNGL2DIFF_1X2: 2.
  - Before: a variant was fitted on the reference cell's classes
    (`class_mode: reference`), which don't fit a different circuit.
- **Ideal drivers** (IDL_*) are stimulus, not circuit. Their own nodes,
  leakage and internal capacitances count nothing; the capacitance of their
  pins stays on the nets they connect to.
- **Existing entries.** `vy cell_inventory.py --backfill` recorded
  `characterized_on` for all 101 entries from the testbenches that produced
  them.

### The same circuit under another name (2026-10-23)

A cell that shares its model with a characterized cell may be the same
circuit. `vy cell_inventory.py --same-circuit [CELL ...]` (`lib/cell_equiv.py`)
netlists both with xschem, flattens them to transistors and capacitors, and
compares devices (model, W, L, NF) and wiring with net and instance names
ignored. The second cell's pins are renamed to the first's by position
(sim_pinnumber), and a transistor's drain and source are interchangeable.
Same devices and wiring is a strong test (Weisfeiler-Lehman labels), not a
proof; a difference is certain. Validated on TDR_5X2 / TLDR_5X2 (same, by
hand) and D_FF_3X2 / DR_3X2 (different: S2DIFFB_1X2's cross-coupled pair), and
by moving one gate connection (detected) and swapping a drain and source (not
a difference).

With `--apply` the same ones go into `PowerConfig/cell_equivalents.yml`; such
a cell counts as covered and takes its twin's numbers, with no SPICE run.

### A testbench against the gate table (2026-10-23)

`vy cell_inventory.py --vs-gate-table TST_<cell> ...` compares a testbench's
measured energies with the gate table's (docs/StaticAnalysis_101.md §2), per
closed cycle (input vectors A -> B -> A), at the testbench's output load,
leakage removed from both, as C = 2E/VDD^2. A cycle is used because the energy
drawn from VDD differs from the energy dissipated in one transition (a rising
output stores 1/2 CL VDD^2 in its load), but not over a closed cycle.

- **The figure judged** is the energy dissipated: VDD's energy plus the energy
  into the cell through its input pins (from the drivers' currents,
  `input_drive_traces`). Where an input feeds a pass gate, the pins carry a
  large part of it: in SE2DIFFb_1X2, IN delivers about a third as much as VDD.
  Within 25 % passes.
- **The class model is shown, not judged.** It counts VDD's energy only; a
  pass-gate input's energy is left to its driver, through the pin
  capacitance.
- **Input edges must match.** The gate table's inputs have TR0 / TF0
  (section 1 of docs/StaticAnalysis_101.md, 8.1 / 8.9 ps for std28). The check warns when
  a testbench's edges differ by more than 25 %: energy grows with slower
  edges (short-circuit current).
- Validated on NAND2_2X1: with the gate decks re-run at the 32 ps edges its
  testbench then had, the three switching cycles agree within +1.2 to
  +2.9 %.
- **Every testbench uses IDL_INV1** (designer, 2026-10-23): input drivers at
  the technology's IR, IF (`tst_schematics.yml` fills them in from
  `TechCal/<tech>/tech_constants.yml`), so input edges are TR0 / TF0;
  dummy loads IDL_INV1 k=4 at 75 uA (1.84 fF). IDL_INV2 (75 uA, 32 ps edges)
  and IDL_INV are no longer used. After the switch, 40 of the 41 re-run
  testbenches whose cell is in the gate table agree with it within 25 %,
  most within 3 % (worst NAND1_4X1, +15.5 %). The one failure, TST_INV16
  (−35 %), measures another cell: it places km_lib's INV16_1X1 (two
  transistors), while the gate table has diglib28's INV16_1X1 (width 432).
  Two cells with one name collide in SPICE, which names a subcircuit by its
  name alone.

### Latches: energy per pin toggle (2026-10-23)

A latch's stored value is its output: in the Verilog models STR is QP, one
VCD variable, so S6's internal STATE node has nothing to fit. A latch is
characterized like a plain gate instead, by `vy characterize_latch.py
TST_<cell>` on a testbench from `gen_tst_schematic.py --ff-cells`:

- **Model:** an internal energy per toggle of each clock, data and output
  pin, as C = 2E/VDD^2, stored as `input_internal_capacitances_f` and
  `output_internal_capacitances_f`; the estimate adds them to the nets
  (`init_static_capacitance.py`), so no STATE node is needed.
- **Stimulus:** the clock periodic; async pins (R, S, SN, INIT, ...) pulsed
  once at the start, then held inactive (used at initialization only);
  data random at 0.10 and 0.30 PER (latch opaque) and 0.75 PER
  (transparent). Two chances while opaque matter: with one change per phase
  every data change reaches QP, and the fit can't separate the data pin's
  energy from the output's (the run is refused when toggle counts are
  dependent).
- **Fit:** each period's SPICE energy, less leakage (frozen transient) and
  the outputs' dummy loads, by least squares on the toggle counts from the
  iVerilog change list.
- **Check, out of sample:** a second run on S6's standard stimulus; its
  active window and whole run must be predicted within 25 %. The quiet
  window (clock only) is leakage level, 0.4–1.1 µW, and over-predicted by
  up to about 1 µW per latch; it is reported but not judged.
- **Combined pins:** a `CP,CN` or `IP,IN` (INIT, INITN) symbol pin is
  driven from one testbench input (CLK, INIT) through an S2DIFF_1X2
  splitter (`gen_tst_schematic.py`).
- Validated on LTCHR_3X1: fit 8.2 % rms per period; out of sample active
  +0.6 %, whole run +1.7 %.

### Dividers and clock selectors: energy per clock cycle (2026-10-24)

Divide-by-2 cells and clock selectors have no reset and no data path to
fit, so `vy characterize_divider.py <tech> <cell> [--apply]` measures them
directly from SPICE, on the cells listed in `TechCal/divider.yml`:

- **Start:** the Verilog model's initial values, as `.ic` (designer: the
  dividers have no reset). A selector's selects are held so that one clock
  passes.
- **Delay:** clock edge to each output, rise and fall, at the gate
  table's three loads; the clock pins are driven by IDL_INV1 at TR0/TF0.
- **Maximum frequency:** the shortest period at which every output toggles
  exactly once after each triggering edge, with a full swing; bisection,
  at each load.
- **Power:** energy per clock cycle from VDD, less leakage (`.op` at each
  clock level), at PER 100 ps; checked out of sample at 50 and 200 ps
  (within 25 %). With `--apply`, the no-load value goes into
  `_cell_capacitances.yml` as the clock pin's internal capacitance per
  toggle (C = E/VDD², two toggles per cycle), so the estimate charges it
  on every clock edge.
- **Results** in `TechCal/std28/sync_table.yml`. All four cells pass; the
  out-of-sample checks agree within 2 %:

| Cell | C per cycle, no load | Leakage | fmax, loads 0 / L1 / L2 |
|---|---|---|---|
| DVD2_2X1 | 3.03 fF | 0.56 µW | 47.7 / 46.9 / 33.9 GHz |
| DVD2_QD | 15.0 fF | 2.51 µW | 54.5 / 51.4 / 36.7 GHz |
| KM_CLK_SLCT3 | 7.20 fF | 1.21 µW | 59.3 / 53.4 / 25.3 GHz |
| KM_CLK_OUTMX | 6.88 fF | 1.14 µW | 60.6 / 54.5 / 25.8 GHz |

### Results, and re-running a run in run_sim_ui.py (2026-10-26)

**[Characterization_Runs.md](Characterization_Runs.md)** has the complete
instructions:
- `vy run_record.py --list` lists every stored result, worst first, as
  FAIL / MARGINAL (within 50 % of the limit) / PASS, and flags results
  whose circuit changed since (STALE);
- each failing or marginal row prints the command that rebuilds the run as
  a run_sim_ui testbench, with the same inputs in SPICE and iVerilog;
- `--restore` puts the testbench's own files back;
- section 4 re-characterizes an async gate whose schematic changed, step
  by step.

The generated list is [CHARACTERIZATION_RESULTS.md](CHARACTERIZATION_RESULTS.md).

### S6 in detail: the automated flip-flop flow

**What it handles** (2026-10-17):
- **Testbench inputs through driver cells.** Each input is traced through a
  chain of driver cells to the flip-flop pin it reaches. The role comes from
  that pin's name (TST_TDER_IN_6X2: `INITIN` → `R`), and the level is
  inverted if the chain inverts.
- **A clock behind a buffer.** Counts and known values use the flip-flop's
  own clock pins (CP/CN behind S2D).
- **Real cells as output loads.** Their characterized pin capacitance is
  used.
- **No internal clock.** An ungated model whose CLKB never toggles
  (DG_TDR_6X2) gets its clock pins fitted from its own quiet window.
- **The standard stimulus** counts the data pins in binary in the active
  phase, then sets T/J/K to 1 in a toggle phase.
- **Static inputs.** A design input the stimulus must hold constant
  (DX/DEX: `D0`, the init value sampled while INIT is high) is named in
  `static_low` / `static_high` in `PowerConfig/library.yml` and held at
  that level throughout: it gets no data stimulus, so its toggles can't
  charge the windows or shift a solved value.
- **Enable pins per pair** (2026-11-30). `enable_pins` in `library.yml`
  (U of DUR/DEUR) is held at 1 through the binary count, by pin name, for
  every cell. A pair whose enable has a name other cells use differently
  lists it on its own entry in `flip_flops.yml`: LR_4X2/LER_4X2 have
  `enable_pins: [L]` (a load enable; L is a mux select on DLR and a load on
  TLDR). Without it L takes a count bit, STATE changes only every other
  period, and no active window is found (`characterize_ff.py` `pair_cfg()`).
- **Unusable hand testbenches.** A testbench must let the stimulus drive
  every data pin. A hand-built one that doesn't, such as TST_JKR_4X2 (a
  divide-by-2 with J/K on the outputs), is kept, and a standard one is
  generated beside it: `gen_tst_schematic.py --ff-cells <cell> --tb-name
  <TST_..._CAL>`, named in `flip_flops.yml`.
- **Dropped cell values.** The shared library keeps only the cell's own
  node names. When the testbench's clock name differs from the cell's
  Verilog pin (JKR: CLK on the symbol, CP in the model), the clock value is
  dropped; it is 0 for these cells, so nothing is lost.

For each pair, the gated cell runs first (`characterize_ff.py --pair`):

1. **Pin roles** from the testbench pins, using the `library.yml` names:
   - the clock (CLK, or CP with CN driven inverted);
   - asynchronous controls (R, S, INIT, …), pulsed at the start;
   - static pins (`static_low` / `static_high`, D0 for DX/DEX), held
     constant;
   - data (everything else).
2. **Standard stimulus**, written to the SPICE sources and the iVerilog
   spec alike.
   - The clock starts low, rises at ½·PER and samples on every falling
     edge, at each period boundary.
   - Data changes at `data_phase`·PER: held at 0 (quiet), alternating
     all-1/all-0 (active), then held at 1 (toggle and JK cells).
   - Static pins hold their level throughout.
3. **Runs:** SPICE with the cell supply probed, then iVerilog.
4. **Windows** from the change list, counting transitions per period:
   - **quiet** is the longest run of periods with no STATE, output or data
     change;
   - **active** is the longest run with a STATE change in every period;
   - each is 2–4 periods;
   - SPICE power over each comes from the probe.
5. **Calibration file:**
   - **known values:**
     - data and static pins 0, since the stimulus sources charge them;
     - outputs = the dummy load's input capacitance, read from the netlist;
     - the ungated cell's clock pins come from its gated twin;
     - the gated cell's clock pins are re-fitted from the quiet window with
       leakage out;
   - **unknowns:** the model's internal nodes. Unknowns with proportional
     counts are merged: a gated cell's CLKB always toggles twice per STATE
     change, so CLKB goes into STATE, which is exact for the estimate;
   - `regs_total_capac: auto`, computed by the solver from the active
     window;
   - `zero_nodes` = the dummy-load nets.
6. **Leakage, then the solve.**
   - Leakage comes from the frozen transient, as a cross-check, while the
     pair's leakage is the gated quiet window.
   - Then `solve_spice_calibration.py --apply`.
   - A hand-made `spice_calibration.yml` is never overwritten. The result
     goes to `spice_calibration.auto.yml`, solved dry, and the hand
     testbench's stimulus files are restored.

**Pilot, DS_3X2 / DES_3X2:**

| | Quiet window | Active window | Solved |
|---|---|---|---|
| DES_3X2 | 3.93 µW, CLK edges only (= the pair's leakage) | 168.1 µW | STATE 47.6 fF (CLKB merged), `regs_total_capac` 51.3 fF |
| DS_3X2 | 74.8 µW, CLK + CLKB | 181.8 µW | CLKB 11.07 fF, STATE 29.8 fF, `regs_total_capac` 33.4 fF |

The solve residuals are 0. DS's CLKB is within 2% of DR's (10.85 fF).

**Regression, DR_3X2 / DER_3X2,** against the hand calibrations. On
2026-10-17 the automated results replaced the hand calibrations of DR/DER
and TDR/TDER; the hand files are kept in
`~/leftovers-2026-10-17/hand-ff-calibrations/`. TST_CNTRM8 (REGS) went
from 479.2 to 440.4 µW (−8%).

The `_cell_capacitances.yml` entry of a flip-flop is now replaced, not
merged, at each `--apply`. It keeps only what a design charges on the cell:
its internal nodes and its clock pins. Testbench net names and stale hand
values are dropped.
- **DER's quiet window: 3.068 µW automated, 3.08 µW by hand.** Leakage
  agrees.
- **DER's energy per state change: 53.9 fF automated, 60.3 fF by hand
  (−11%).** The automated stimulus changes D while the clock is low; the
  hand one changed it while the clock was high, when the master latch is
  transparent. Data timing matters at this level, so `data_phase` is a
  recorded characterization condition.
- **TDER_6X2 (via TST_TDER_IN_6X2): quiet window 2.953 µW automated, 2.94 µW
  by hand.** The energy per state change is 55.2 fF against 59.2 fF by hand
  (STATE + 2 × CLKB), −7%.
- **TDR_6X2: quiet window 49.93 µW automated, 49.87 µW by hand.** CP/CN come
  out at 3.671 fF against the hand-derived 3.666 fF. The energy per state
  change is 32.8 fF against 39.1 fF by hand (−16%). The automated active
  window is a toggle (T = 1); the hand one was a load. A single STATE value
  can't hold both, so the cell's own toggle/load mix in a design sets the
  error.
- **DR's windows: 40.7 / 152.3 µW automated.** They match g22's August SPICE
  raw of this testbench (40.4 / 152.5 µW), not the hand
  `spice_calibration.yml` (72.6 / 184.6 µW, an earlier probe reading). The
  hand DR values should be replaced with the automated ones; that is the
  designer's decision.

### Technology parameters

Everything technology-dependent belongs in `library.yml`:
- VDD, temperature, PER, the transient step;
- the dummy load;
- the flip-flop pin-role names;
- the window search;
- the stimulus phases.

The energies themselves are measured, never assumed.

## Migration: what is still fixed in code

The older tools predate `library.yml` and still hold some of its values:

| Value | Where it is fixed today |
|---|---|
| Library paths | `lib/coverage.py`, `lib/flip_flops.py`, `gen_tst_schematic.py` (`LIB_ROOT`), `characterize_cell_power.py` |
| The IDL driver/load cells and their parameters | `gen_tst_schematic.py`, `tst_schematics.yml` |
| VDD and PER | the testbench `params.yml`, `glbls.sim_params` |
| Async stimulus settings | `characterize_cells.py` (`LAPS`, `RANDOM_PERIODS`, `TRAN_STEP`) |

Moving these into `library.yml` comes next. It can't be tested properly
without a second library, so it should be done together with the first
one.

## What waits for a second library (deferred)

- **Library-independent paths and names.** The `diglib28_vl.v` module
  conventions, the `DG_` prefix, and the IDL cells as ideal drivers and
  loads all need checking.
- **Pin-role recognition** with that library's naming.
- **Whether the standard stimulus finds quiet and active windows** for
  every flip-flop style (rising-edge cells, scan flip-flops, cells with an
  enable).
- **The accuracy claims of `docs/Power_Estimation.md` §13** in another
  technology.

Until then, the check is reproduction: re-running a stage on std28 must
reproduce `_cell_capacitances.yml` within the fit tolerances, and the
`docs/Power_Estimation.md` §13.1 comparisons.

## One command

```bash
vy characterize_library.py --status          # what is done, stale, to do; no runs
vy characterize_library.py --plan            # what a run would do
vy characterize_library.py                   # do it
vy characterize_library.py --stages S6,S7    # only some stages
vy characterize_library.py --redo            # also re-run stale cells and hand-calibrated pairs
```

It works out what each cell still needs and runs only that, with the stage
tools:

| Stage | What it runs |
|---|---|
| S2 | testbenches for async cells without one; flip-flop testbenches of the pairs |
| S3–S5 | `characterize_cells.py` for async cells to do (SPICE, fit, leakage, re-fit) |
| S4/S5 | for cells calibrated before leakage existed: leakage, then the same fit from the existing `.raw` |
| S6 | `characterize_ff.py --pair` for every pair to do |
| S7 | `flip_flops.py --doc` |

- **What isn't redone without `--redo`:** stale cells (the schematic or the
  Verilog model changed after the calibration) and hand-calibrated pairs.
- **What isn't run at all:** a pair whose Verilog model lacks `STATE`
  (both cells), or `ENBL`/`CLKB` (the gated cell), is reported as "needs
  model". The designer adds the model first.
- **Report:** printed, and written to `PowerConfig/library_status.yml`.

**First run, 2026-10-17.** The run found three async cells that had no
testbench (DG_NOR1_4X1, DG_NOR4_4X1, DG_OR4_4X1). It generated their
testbenches, ran SPICE and characterized them. Library status after the
run:

| Item | Status |
|---|---|
| Async cells | 65 of 79 calibrated; the other 14 have no symbol with their `MODEL=`, or no inputs |
| Flip-flop pairs | 3 calibrated: DS/DES automated, DR/DER and TDR/TDER by hand |
| Flip-flops in use without a pair | 15 (`docs/FlipFlopDev.md`) |

The run also exposed two problems:
- **Fixed:** a new `IDL_INV1` netlist line (`CIN IN VSS 1.84F m=1`) broke
  the spec builder for every new async testbench.
- **Not a defect after all:** those three cells' delay macros (`NOR1_4`,
  `NOR4_4`, `OR4_4`) are defined in `verilogParse/lib/std28_lib/TECH_DIG.inc` (named TECH_22.inc until 2026-11-18),
  which every Verilog file includes as `TECH_DIG.inc` (the link
  `verilogParse/TECH_DIG.inc`; designer, 2026-11-18). The older copies elsewhere
  under `~/.xschem` (for example `~/.xschem/TECH_22.inc`, January 2025) lack
  them, and some give other values, such as `NOR1_3` at 29.9 against 20.0. A
  stand-alone compile must use `-I ~/.xschem/verilogParse`.

The stage tools can still be run one at a time:

```bash
vy gen_tst_schematic.py --cells <cells> | --ff-cells <cells>   # S2
vy characterize_cells.py <testbenches>                           # S3–S5 async (leakage included)
vy characterize_ff.py --pair <cell>                              # S3, S4, S6, per pair
vy flip_flops.py --doc                                           # S7
```
