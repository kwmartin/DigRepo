# Async cell characterization

> **Consolidated into [`Power_Estimation.md`](Power_Estimation.md) (§3, §6, §8)**
> on 2026-10-15. This file is kept for reference; where the two differ,
> `docs/Power_Estimation.md` is current.
>
> **The approach for async cells is now `docs/Power_Estimation.md` §7**
> (2026-10-23): each cell's energy per input transition comes from the gate
> table (`gate_line.py`, docs/StaticAnalysis_101.md §2), linear in each output's
> load. This file describes today's code, the toggle and class models
> (`characterize_cells.py`, `characterize_cell_power.py`), which stay in use
> until §7 is implemented and checked against SPICE (§7.5, item 6).

How the power of combinational (`circuit="async"`) cells of
`~/.xschem/verilogParse/lib/std28_lib/diglib28_vl.v` is measured in SPICE,
stored, and used by the digital (iVerilog / Swift) power estimate. For the
transition-class mechanism in detail, see `docs/Verilog_Power_Estimate.md`,
"Async cells: transition-class power models".

**Formalization and automation.** This flow and the flip-flop flow
(`docs/Flip_Flops.md`, `docs/Power_Estimation.md` §5) are being formalized into one
library-characterization procedure and automated further. The aim is that a
new digital library, in another technology, can be characterized with as
little designer direction as possible (`docs/Power_Estimation.md` §14). The
formal procedure is `docs/Library_Characterization.md`; this flow is its stages
S2–S5 for async cells. Verification mostly waits for a second library.

## 1. Status: what needs doing, what is done

```bash
vy characterize_cells.py --status
```

This prints one row per async module of `diglib28_vl.v`. Each row gives:

- the cell's testbench (`TST_<cell without DG_>`);
- its power model: `toggle`, or `classes (n)`;
- its state:

  | State | Meaning |
  |---|---|
  | `calibrated` | Values are in `PowerConfig/_cell_capacitances.yml`. |
  | `STALE` | The cell's schematic is newer than its calibration. |
  | `to do` | It has a testbench but no values yet. |
  | `blocked` | Listed in `characterize_cells.yml`, with the reason. |
  | `no testbench` | No symbol has `MODEL=<cell>`, or the cell has no inputs or no outputs. |

The last line counts each state. As of 2026-10-15 the count is: 76 cells,
62 calibrated, 0 blocked, 14 without a testbench.

## 2. Running it (again)

```bash
vy gen_tst_schematic.py --all-async     # testbench schematics for new cells
vy characterize_cells.py --all          # SPICE + calibrate every cell not yet calibrated
vy characterize_cells.py --status       # check
```

- **One or more changed cells:** name their testbenches, e.g.
  `vy characterize_cells.py TST_NAND2_2X1 TST_NA_BCD`. Do this for a cell
  shown as `STALE`.
- **Everything again:** `vy characterize_cells.py --all --redo`. This takes
  roughly half an hour for all cells (10–30 s of SPICE each, plus the fit).
- **A new or changed symbol:** move the old `TST_<cell>.sch`/`.sym` out of
  `km_tb_lib`, then run `vy gen_tst_schematic.py --cells DG_<CELL>`.
- **A cell that shares its model with another cell** (S2DIFF_1X2 and
  S2DIFF2_1X2 are both DG_SNGL2DIFF_1X2): give the cell's symbol name,
  `vy gen_tst_schematic.py --cells S2DIFF_1X2`. That builds
  `TST_S2DIFF_1X2` on that symbol, and its results are stored for that cell
  (docs/Library_Characterization.md, "Numbers per cell"). `vy cell_inventory.py`
  lists the cells still without a testbench of their own.
  `gen_tst_schematic.py` never overwrites a file without `--force`.
- **Re-fit only, without new SPICE runs:** a change to the fit code needs
  only the existing `.raw`.
  - `vy characterize_cell_power.py --top TST_<CELL> --toggle` for a toggle cell.
  - `vy characterize_cell_power.py --top TST_<CELL> --auto` for a class cell.
  - `--apply` instead of `--auto` re-fits a class cell and keeps its classes
    (and its Verilog power model) as they are.
- **Leakage:** `vy characterize_leakage.py --all --apply` (or named
  testbenches; `--status` lists them). `characterize_cells.py` runs it after
  the first fit and then fits again, because the fit takes the leakage out of
  the period energies. See "Leakage" below.

### What one cell's run does

`characterize_cells.py` does the following for each testbench:

1. It loads the testbench as the NgSpice Sim UI would, but offscreen. Every
   dialog is printed and answered automatically, so the batch never stops.
2. It probes the cell's supply (`xdut.cell`).
3. It writes Coverage stimulus:
   - **Up to 4 inputs:** every (old, new) input pair, three laps,
     max(130, 3·N·(N−1)) periods.
   - **More inputs:** 512 random periods, seed 1.
   - **Per-cell constraints** come from `characterize_cells.yml`
     (`stimulus:`). `one_hot: S` keeps a mux's selects one-hot at the cell
     (the stimulus is one-cold, as the IDL_INV2 drivers invert). Random
     selects would turn several on at once and short the data inputs
     together.
4. It runs SPICE for exactly that long, with a `tran` step of 1 ps.
   - At the UI's 0.1 ps, every run longer than about 30 ns failed with
     "Timestep too small … 1.25e-25", whatever the cell.
   - On TST_NAND2_2X1, 1 ps moves the energy by 0.03% compared with 0.1 ps.
   - A failed run is retried with other seeds or fewer laps.
5. It calibrates with `characterize_cell_power.py`, choosing the model as
   described in section 4.

Each testbench's previous `sources.yml` and `coverage.yml` are saved to
`~/leftovers-<date>/characterize-cells/<TB>/`.

### Testbenches

`gen_tst_schematic.py --cells/--all-async` builds each testbench from the
cell's symbol (named by `--cells` as a Verilog model, DG_NAND2_2X1, or as a
symbol, S2DIFF_1X2):

- one `IDL_INV2` driver per input (stimulus net `<IN>N`, or `SN[3:0]` for a
  bus pin, which gets an instance array);
- one `IDL_INV1` k=4 load plus 5 fF per output (`<OUT>_L`).

A hand-built testbench may put a capacitor straight on an output instead
(TST_SE2DIFFB_1X2: 1.8 fF on OP and ON). `characterize_cell_power.py`
counts it as that output's load, as it does an IDL load's input
capacitance, so its energy isn't charged to the cell.

Two cells use hand-built testbenches instead (`EXISTING_TESTBENCHES`):

- DG_NA_BCD uses `TST_NA_BCD`;
- KM_NAB_C2 uses `TST_NAB_C`.

## 3. Files

| File | What |
|---|---|
| `characterize_cells.py` | Batch driver (`--all`, `--redo`, `--status`, `--spice-only`). |
| `characterize_cells.yml` | Cells `--all` leaves out (with the reason), and per-cell stimulus constraints. |
| `gen_tst_schematic.py` | Testbench schematics/symbols in `std28_lib/km_tb_lib/`. |
| `characterize_cell_power.py` | Fit: `--toggle` or `--auto`. |
| `PowerConfig/TST_<CELL>/power_classes.yml` | Spec: traces, loads, and the classes for a class cell. |
| `PowerConfig/TST_<CELL>/transition_energy.yml` | Measured energies and fit statistics. |
| `PowerConfig/_cell_capacitances.yml` | The calibrated values, under the cell's Verilog module name. |
| `verilogParse/lib/pwr_lib/pwr_diglib28_vl.v` | iVerilog power models of class cells (generated). |

## 4. How the power is estimated

Every value is stored as an equivalent capacitance C. Each time something
happens, it is charged ½·C·VDD².

That event is a net toggle, or a class event for class cells.

The ½ applies to a fall as well as a rise. The supply really delivers
C·VDD² on a rise and nothing on a fall, but over a run the rises and falls of
a net are equal in number. For the same reason a single class can come out
negative; only the sum over the run has a meaning.

### Net capacitance (all cells)

`init_static_capacitance.py` gives each net of a design a capacitance. It is
the sum of four parts:

- **Wiring:** 2 fF + 1 fF per input pin on the net (`wiring_rule_ff`). An
  explicit value in `wiring_capacitances.yml` is kept, except the old flat
  5 fF placeholder.
- **Input pins:** the receiving cells' pin capacitances,
  `input_capacitances_f`. These are measured from the driver current in the
  same SPICE run.
- **Toggle model, input part:** the receiving cells'
  `input_internal_capacitances_f`.
- **Toggle model, output part:** the driving cell's
  `output_internal_capacitances_f`.

### Toggle model

This model is used for plain gates (`DG_INV/BUF/NAND/NOR…`) and for cells
with more than 4 inputs.

E_cell = Σ input changes · ½·Ci_int·VDD² + Σ output toggles · ½·Co_int·VDD²

- The energy is measured per period, with the output load subtracted.
- Ci_int and Co_int come from one non-negative least-squares fit over all
  periods.
- Where an input change always comes with an output toggle (inverter,
  buffer), all of the energy goes to Co_int.
- Both values are added to net capacitances as above. A design needs nothing
  else: no power model and no simulator change. iVerilog and Swift both get
  it from the net toggles.
- The fit error is reported per 16 periods:

  | Cells | Fit error |
  |---|---|
  | Inverters, buffers | about 0% |
  | NAND, NOR | 9–40% |
  | 8-input PRGT4, PRPA, PRPF | about 10% |

  Over a whole run the fitted total equals the measured total.

### Class model

This model is used for multi-stage cells with up to 4 inputs: AND, OR, XOR,
the 3-input muxes, the adders and the KM complex gates.

The energy of each (old→new) input-vector pair is measured over three laps.
Pairs whose mean energies are within ±10% of each other are merged into one
class, `E_01…`. Each class gets C_k = mean energy / (½·VDD²).

The input vector is sampled at 0.8·PER of every period. The class of the
change between two samples is charged ½·C_k·VDD².

- **iVerilog:** the cell is replaced by its generated power model, which
  toggles an `E_<class>` reg.
- **Swift:** `lib/pwr_events.py` synthesizes the same events from the dump.

Input pin capacitances and the wiring rule apply as for every cell.

**Which cells run as class models.** By default, every class-model cell
that occurs in the design's hierarchy (per CircuitLib). For CLA2 that is
DG_AND2_2X1, DG_NAB_C2, DG_NA_BCD, DG_OR2_2X1 and FADDR_3X2.

- `<NgSpice>/<design>/power_models.yml` overrides the default:
  `swap: [DG_NA_BCD]` lists the cells, and `swap: []` turns the models off.
- iVerilog only swaps cells that have a generated power model. A ver_lib cell
  (KM_NAB_C2) has none, so iVerilog charges only its pins and wiring. Swift
  synthesizes its events either way.
- A design with no flip-flops skips the flip-flop calibration checks. A mixed
  design, such as TST_CNTRM8 with its class-model buffers in S2D2, keeps them.

### Leakage

Each cell's static power is measured in SPICE, one `.op` per input vector
the transient run held. It is stored as `leakage_w` (mean, `by_state`) in
`_cell_capacitances.yml`, and is taken out of the period energies before
the toggle and class fits. The estimator charges it separately, once per
cell instance. States in contention (DG_DIFF_BFR with equal inputs) are left
out of the mean. Details: `docs/Power_Estimation.md` §6.7.

## 5. Known limits

- **Blocked** (`characterize_cells.yml`): none. DG_EMX_4X1 was blocked
  until patch 13 (`~/patches/circuit-param-2026-10-14/`) made the select
  inverter of `km_lib/sch/KM_EMX_4X1.sch` an array, `INV0[3:0]`; before
  that only SN[3] was driven. It is now calibrated (fit error 3.4%).
- **Bus nets in the estimate.** A bus such as `A[3:0]` is one node in the
  simulation output, with an integer value. Its loads can't be traced bit by
  bit: bit and slice connections (`A[0]`, `A[1:0]`) are not resolved, and bus
  cells are calibrated per bit (`S[3]`). So `init_static_capacitance.py` uses
  a simple rule for every node wider than one bit:
  - each bit drives **one** input, of the **typical small input
    capacitance**: the mean of the characterized `input_capacitances_f`
    below 1 fF (135 of 168 pins, 0.536 fF on 2026-10-15; pins of 1 fF or
    more are big drivers or fan out inside the cell);
  - per bit: C_bit = wiring rule for one input (3 fF) + 0.536 fF = 3.54 fF,
    or an explicit `wiring_capacitances.yml` value + 0.536 fF;
  - the node's entry in `capacitances.yml` gets `nbits: N`, and its
    `total_capac` is per bit;
  - the estimate charges each change ½·C_bit·VDD² × popcount(old ⊕ new), the
    number of bits that flipped.

  A bus that is a port of a sub-block is zeroed there, as scalar ports are,
  and charged at the scope that owns it.

  Not covered: a bit with fan-out above 1 or driving a big input is
  under-counted; the internal output capacitance of cells driving a bus is
  left out; concatenated connections of scalar nets are still unresolved.
- **No testbench:**
  - DG_INV, DG_INV1_1X1, DG_INV4/6/8/20, DG_NAND2_4X1, DG_S2DIFF_1X2,
    HADDR_2X2, DG_NA_BC_BD and KM_EMX_4X1 have no symbol with that `MODEL`.
  - DG_TILO, DG_TIHI and DG_DMMY have no inputs.
- **Same-named symbols that disagree:**
  - diglib28's `INV16_1X1` says `MODEL=DG_INV16_1X1`, which no module
    defines; km_lib's says `DG_INV16`.
  - The calibration takes the `MODEL` that `diglib28_vl.v` defines.
- **Driver convergence:** the IDL_INV2 drivers' `BLIM` ternary clamp needs
  the 1 ps step; see step 4 of section 2.
- **DG_DIFF_BFR(E):** the generated testbench drives DP and DN independently,
  so DP = DN states are included.
- **Pin naming:** a pin named differently in the symbol and the Verilog
  (SE2DIFF_1X2: `E` vs `ENBL`) is matched by position.
