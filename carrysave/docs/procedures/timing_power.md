# timing-power

**Read this file writing or running the timing and power simulation of a Struct netlist (lib/tp_*.py, tools/tp_*.py, Swift ArchTime, Rust tpsim), or characterizing a cell it lacks.** It is the one document for this procedure (index: ~/.claude/PROCEDURES.yaml,
entry `timing-power`, created 2026-12-08). Rules learned later go here, not into Claude's memory or code comments.
Plan: `~/.claude/plans/we-are-now-going-hazy-lovelace-of-447ca568-b7f9-45d3-bd0b-58657cdbef7c.md` (approved 2026-12-08).

## 1. Purpose

Timing and power of a structural SimLib netlist (SimLib `dsp/**.yml`), period by
period, at gate level, for the vectors of a bench:

- **Vector timing**: for every register bit and every active clock edge, the new value of its D input, the time of its last
  change (`t_last`) and of its first (`t_first`), and the setup and hold slack from them.
- **STA** (static timing analysis): the latest and earliest arrival at every register input over all paths, with each gate's
  slowest / fastest table delay, independent of the vectors; worst slack and critical path per endpoint.
- **Power**: energy per period (combinational transitions, registers, clock, leakage) and average power.

Separate programs (`lib/tp_*.py`, then the Swift executable ArchTime in TwosCmplt): `Struct` (`lib/arch_netlist.py`) and
ArchSim are only read, never changed or slowed (designer, 2026-12-08).

## 2. Rules

1) **Cell data** (designer, 2026-12-08). Combinational cells: `TechCal/std28/gate_table.yml` (SimLib), read with SimLib
   `lib/gate_table.py`. Flip-flops: `PowerConfig/ff_sta.yml` (SimLib: `clock_to_q_ps`, `t_latest_ps` per D edge, measured
   at its own period). A leaf cell without data **stops the run** (`tools/tp_inventory.py` lists them); it is characterized
   before going on, combinational cells by `vy gate_line.py std28 <cell> --all` (SimLib), flip-flops by a method agreed with
   the designer first.
   - **Registering a flip-flop is automatic** (designer, 2026-12-11: add flip-flops as needed, never work out how
     again): `vy tools/tp_inventory.py` registers a flip-flop that is characterized (ff_sta.yml and
     _cell_capacitances.yml) but not in `lib/tp_sim.yaml` `flops`, by `tools/tp_add_flop.py`, and reads the netlist
     again. The entry comes from the symbol (pins by sim_pinnumber, matched by position to the Verilog ports) and from
     the cell's `DG_` Verilog module simulated in iVerilog over every state x input combination (next-state table,
     async pins, power-up value, CLKB quiet = gated), never from pin names except the clock (CLK/CP, CN); its
     testbench `TST_<SYM>` becomes its `ff_benches` entry. A form `TimedSim` lacks (2026-12-11: async set S, the U
     and L+LI forms) stops with the next-state table and what to add to `lib/tp_sim.py` and the three ports.
     `vy tools/tp_add_flop.py --check` derives every registered flip-flop again (2026-12-11: all 10 equal their entries).
     The `jk` kind (Q ? ~K : J, export kind 3 with pins pJ, pK) is in all three ports (2026-12-11: Swift 31c70b5, Julia
     03f77f4, Rust f24e811; 0 differences at relative 1e-9 on CSA16_A3, LDI_RSNTR4 and 40 periods of CMPLX_FLTR3E).
     The `load_toggle` kind (L ? D : Q xor T, export kind 4; the load input may be called LI) is in all three ports
     (2026-12-24, TLDR_6X2 in TST_CNTR8D). A module without CLKB: gated or not is read from SimLib
     `PowerConfig/flip_flops.yml`. The ff_sta.yml entry must have the symbol's own pin names, else the run stops: cells
     that share a Verilog module can be other circuits (TLDR_6X2: TLDMXN_5X1, DIFF_BFR1; TDR_6X2: TDMXN_5X1,
     DIFF_BFR3A), and `vy ff_sta.py SYM` (SimLib) gives each symbol its own entry.
   - **The symbol is the one the schematic places** (2026-12-24): `tools/v2struct.py` `symbol_of` takes it from the
     module's schematic (the netlist's `// sch_path:` line), since a Verilog module can have several symbols
     (DG_SNGL2DIFF_1X2 has seven) with different transistors. Until then the first symbol found was used.
   - **Use the characterization that exists** (designer, 2026-12-08): don't stop to re-run simulations. A gap gets a stated
     approximation, marked in the reports and listed for simulations run independently at night.
   - Sources, all in SimLib:
     - flip-flop energy: `C_STATE` per output change, E = ½·VDD²·C_STATE, and leakage per state in
       `PowerConfig/_cell_capacitances.yml`, entry `DG_<cell>`, or the symbol's own `variants` entry in it (TLDR_6X2 in
       DG_TDR_6X2), as SimLib `sta_margin.py` `cell_energy`; C_CLKB there includes CP and CN, which change with the clock;
     - hold time: the master latch's `hold_ps` in `PowerConfig/block_timing.yml` (LTCHSN_6X1: −10.8 ps);
     - flip-flops whose output is a buffer, not an S2DIFF_1X2 (RG_3X1, BUF6_1X1): `clock_to_l1_ps` from `ff_sta.yml` plus the
       buffer's gate-table delay at its load.
   - Characterized 2026-12-08 for this simulation:
     - KM_MX_2X1 and KM_MX_4X1 by gate_line, with only one-hot selects (`one_hot` in `TechCal/gate_line.yml`);
     - LER_4X2 by `vy ff_sta.py DG_LER_4X2` (its blocks were already characterized);
     - KM_DX_4X2 by `vy ff_sta.py KM_DX_4X2`, after its clock inverters were measured with their loads in the cell
       (`characterize_timing.py 'INV2_1X1@KM_DX_4X2'` and `'INV4_1X1@KM_DX_4X2'`).
   - Leaf cells of a netlist YAML without data of their own (CLA24, CLA32, KM_MX_16X1B, KM_MX_8X1B, KM_REGS24, KM_RG20,
     KM_RG24) are expanded from their schematics into cells that have data.
   - A cell entry with `file` and `timing: drawn` (QD_ROM20, 2026-12-30) is expanded from its schematic too; its `file` only
     gives `Struct` the values. An expansion's netlist (out/tp/netlists) is made again when any schematic below it is newer.
   - **The expansion stops at a cell with a Verilog module and transistors** (designer, 2026-12-09): a symbol with
     `verilog_netlist=true` whose schematic has devices or KM_TRN arrays is a leaf; never go inside it (only ngspice
     can). Without gate-table data it stops the run ("has a Verilog module but no gate-table data"). A Verilog module
     made only of cells (CLA8) is still expanded. Tie cells (TI_HI, TI_LO) are constants; an instance whose VDD/VSS
     are not on the supplies is skipped with a warning (KM_REXS24's stray `XX1` KM_BFR_ENBL, unconnected).
   - **The circuit is the source of truth** (designer, 2026-12-09): when a `Struct` model and the circuit disagree,
     the model is corrected. `_cla`'s P was AND over (A xor B); CLA1 forms p = a OR b (OR2_2X1), so P = AND over
     (A or B). Random vectors missed it (all 24 bits needed); checks of a model against its expansion also use 0,
     all ones, complements and copies of the other bus. 2026-12-09: every combinational model against its circuit
     (15 gates exhaustively, 15 composite cells), 0 mismatches after the fix; register banks wired as their models.
   - Characterized 2026-12-09 for FILTER_3E: EXNOR_3X1 and AB_ANC_BNC by `vy gate_line.py std28 <cell> --all`
     (about 4 min each); KM_DEX_4X2 (in KM_REXS24) uses DG_DEX_4X2 (`ff_sta.yml`, energy; its clock, D and output
     paths are DEX_4X2's devices), CLK and D pins borrowed from DEX_4X2's TST_DEX_4X2 run (`ff_borrowed`,
     `lib/tp_sim.yaml`: 1.3632 and 0.9108 fF); INIT (two S2D2_1X2) and D0 keep c_w·width.
   - FILTER_3E (2026-12-09, `dsp/filters/filter_3e.yml`, bench TST_FILTER_3E, 515 periods of 2500 ps, 1,068
     gates): F3 0, arrivals outside STA 0, Swift check 0; 836.4 uW (2090.9 fJ per period, 80 % leakage); worst
     setup slack 1173.8 ps; hold not exercised (no data pin changes in a capture half).
2) **One transition per net per period** (designer, 2026-12-08): a net goes from its old settled value to its new one at
   most once; glitches are not propagated, and their power is reported as not modelled.
3) **Fatal errors** (designer, 2026-12-08), the run stops and the designer corrects the design: (F1) a combinational loop;
   (F2) a register's clock or async clear/load pin driven by datapath logic that changes within the period; (F3) a net whose
   settled value differs from `Struct`'s in that period.
4) **Delay and energy of a gate** (SimLib `docs/StaticAnalysis_101.md` §2-3, SimLib `docs/Power_Estimation.md` §7):
   - load of a net C_L = wiring + Σ input pin capacitances on it, wiring = 0.6 × Σ input pin capacitances
     (designer 2026-12-11; until then 2 fF + 1 fF × the number of input pins). The 0.6 is set in ONE place, SimLib
     `PowerConfig/wiring_rule.yml` (`fraction`; `wiring_rule` in `lib/tp_sim.yaml` points to it), shared with the
     iVerilog estimate and SPICE's *Add Wiring Capacitance* (SimLib Power_Estimation.md §3.2). Rule 7's ngspice
     comparisons were made with the old rule;
   - **an input pin's capacitance is its SPICE-measured value whenever one exists** (designer, 2026-12-08):
     `input_capacitances_f` in SimLib `PowerConfig/_cell_capacitances.yml`, keyed by the cell's Verilog module (its
     symbol's `MODEL=`, e.g. EXOR_3X1 → DG_EXOR1_3X1; flip-flops by their `energy` entry); otherwise c_w·width from
     gate_table.yml, c_w = `c_w_F_per_width` = 1.7058e-17 F (`tp_cells.Cells.measured`). On 2026-12-08 every
     combinational cell of CSA16_A3 and LDI_RSNTR4 had measured pins (0.70–0.99 of c_w·width, e.g. EXOR_3X1 A
     1.292 fF against 1.842 fF). The table's load axis stays c_w·width (`load_widths`);
   - **flip-flops** have no `input_capacitances_f` in SimLib; their pins come from `lib/tp_ff_pin_caps.yaml`
     (by symbol), written by `tools/tp_ff_pin_caps.py` from the SPICE runs that already exist (2026-12-08):
     - a cell with a calibration testbench (`ff_benches`, `lib/tp_sim.yaml`): C_pin = mean |Q| / VDD, Q the charge
       of the pin's voltage source over each of its edges (SimLib Power_Estimation.md §6.5, the source in place of the
       IDL_INV2 driver). Clock and data pins: 8–639 edges, rising and falling within 2–20 %; reset pins: one edge,
       their release at 10 ps (they include the latches' switching then; they are static in use);
     - a cell without one (`ff_composed`: KM_DX_4X2, which is not DX_4X2: one S2DIFF_1X2 and INV2/INV4 clock and init
       inverters instead of two S2DIFF_1X2): each port is the sum of the measured pins of the devices on its net, from
       its subcircuit (CLK, INIT and D each drive one INV2_1X1: 0.915 fF);
     - a pin still without a value (designer, 2026-12-11): its transistor gates (x m) through the subcircuit hierarchy
       x the median C per gate of the measured clock and data pins of the ff_benches cells (0.2293 fF over 14 pins,
       2026-12-11): KM_DX_4X2, DX_4X2, DEX_4X2 D0 (8 gates, 1.835 fF; static in use) and DER_4X2 CP, CN (2 gates,
       0.459 fF; driven by an S2DIFF_1X2 in its testbench, so no source current). Data pins fit it (11 of 14 pins at
       0.185-0.230 fF per gate); measured clock pins of DR_3X2, TER_3X2, LER_4X2, DEX_4X2 are 3-4x their gate count
       (0.66-0.91 fF per gate), so an estimated clock pin may be low. Measured values differ from c_w·width by up to 4×
       (DR_3X2 CLK 3.636 fF against 0.921 fF; RG_3X1 D 0.371 fF against 0.461 fF);
   - input changes of one gate that arrive within τ (the gate's `dly_ps[0]` for that transition, §7.3 D2's proposal) form
     one transition old → new; otherwise they are applied one by one in time order;
   - loads: each cell's own `load_widths` (× c_w): 0, 54, 432 widths (0, 0.921, 7.369 fF) for most cells; inverters and
     buffers (2026-12-08) also at 2, 4 and 8 × the input of their output inverter. Values are looked up by load with
     SimLib `gate_table.at_load` (straight lines between measured loads, the last segment's line above the largest),
     never by position in the list (`lib/tp_cells.py`);
   - delay: `dly_ps` interpolated in C_L; measured from the earliest changing input of the transition to the latest
     changing output. The table has one delay per transition, measured with equal loads on all outputs; with unequal
     loads the largest switching output's load is used (conservative), and every switching output gets that delay;
   - energy: E = ½·VDD²·C, C interpolated the same way from `c_fF` (leakage already removed from it). With n switching
     outputs at loads L_o: C = C(0) + Σ_o (C(L_o) − C(0))/n, which is the table's C(L) when every L_o = L. A transition
     with no switching output costs its non-switching entry's C at the mean output load; leakage = `leakage_nW` of the
     gate's input state × T_PER;
   - one input edge only (TR0 = 8.09 ps, TF0 = 8.89 ps, `TechCal/std28/tech_constants.yml`): no slew dependence.
   - Conditions of all data: VDD = 0.8 V, 53 °C.
5) **Times** are in ps from the falling CLK edge at the bench's CLK pin. Bench inputs change at 0.1·T_PER
   (as `tools/arch_vectors.py` writes them). setup slack = t_latest(D edge, scaled to T_PER) − t_last;
   hold slack = t_first − (t_clock at the register + t_hold).
6) **Checks on every run**: vector arrival ≤ STA arrival at every endpoint (else a bug in the tools); F3.
   - F3 skips the clock nets (`Struct`'s `mainclk`, `midclk`: it gives them the period's input value, 0, while the timed
     simulation ends a period with CLK high), and - differences printed apart, not counted - the power-up period and,
     since 2026-12-10 (designer), the periods whose async-load (`aload`/`clear`) pin rises mid-period
     (`tools/tp_run.py` `async_rise_periods`): `Struct` starts an async-loaded register inside a sub-cell at 0 although
     its load pin is active (KCFF in LDI_RSNTR4, KM_LRG20's LER_4X2 with R = INITK = 1; KM_LRG20 alone starts at D),
     and it shows a mid-period load one period late (TST_CMPLX_RSNTR3's period 17, XR: INIT rises at 17.1*PER; TimedSim
     and the hardware settle within the period). `Struct` is not changed for it (section 1).
8) **Two halves per period** (2026-12-08): half A from the falling CLK edge (t = 0), half B from the rising edge
   (T_PER/2). CLK (`clock_input`, `lib/tp_sim.yaml`) is a bench input; clock buffers are ordinary gates. A flip-flop
   loads when its clock pin falls, from the values of the half before; a clear or async load is applied as it is at
   that edge (its old value if it changes after the clock arrives in the same half), then as it settles in the half.
   Flip-flops are ordered after the drivers of their clock, clear and async-load pins (`Flat.ctl_pins`); setup and hold
   are checked on the other pins (`Flat.data_pins`: also not DER_4X2's complementary clock CN).
   - setup slack = t_edge + (t_latest(D edge) − `ff_reference_per_ps`) − t_last, with t_last the last change of the pin
     within one period before the edge; hold slack = t_first − (t_edge + `hold`), for a pin changing in the capture half.
   - Q changes at t_edge (or the clear / load pin's change) + clock-to-Q at the output's load.
   - A flip-flop with CP, CN pins (`clock_n`: DER_4X2, TLDR_6X2): `ff_sta.yml` counts from CLK of its bench, before the
     S2DIFF_1X2 that makes CP and CN; that delay (`block_timing.yml` S2DIFF_1X2 `in_fall_to_outp_fall_ps`, 5.72 ps) is
     taken off clock-to-Q and t_latest (`tp_cells.Flop`), since the circuit's own S2DIFF_1X2 or buffer is simulated as a
     gate. Until 2026-12-24 it counted twice: Q of DER_4X2 (KM_COEFF_GEN6 in LDI_RSNTR4) 5.72 ps late, its setup slack
     5.72 ps too large. Energies are not affected.
   - Energy per flip-flop: ½·VDD²·C_STATE per Q change, ½·VDD²·C_CLKB per clock edge (self-gated cells, `gated: true`:
     2·½·VDD²·C_CLKB per Q change instead), ½·VDD²·C_L of the Q nets; leakage × T_PER/2 per half.
9) **One-hot multiplexers** (KM_MX_4X1, KM_MX_2X1, `one_hot` in SimLib `TechCal/gate_line.yml`): only states with one
   select on were simulated. While no select (or two) is on, the output keeps its value (a floating pass-gate output) and
   the input changes wait; a transition is timed from the select change that makes the state valid again. Within one
   grouped change, data inputs that change before the selects are applied first, the selects together, then the rest.
9b) **Ported benches** (2026-12-14): a gate that `tools/port_bench.py` gave the model `lut` is evaluated from its
   netlist cell entry's truth table by `arch_netlist.model_out`, as `Struct` does (`Leaf.cell`, `tp_netlist.py`); the
   ports get it as a truth table through the export, so they need no change. First run: the ported TST_INCA
   (`SIMLIB/dsp/ported/tst_inca/tst_inca.yml`, 385 gates, 8 periods of 200 ps), after MXN1_3X1 was characterized
   (`vy gate_line.py std28 MXN1_3X1 --all`, 28.5 s on g22): F3 0, outside STA 0, Julia/Rust/Swift 0 differences.
   A bench recorder (model `rec`, e.g. OUT_BUS24: writes a file; its output DATA is the recorded bus one period late, `always @(negedge CLK) DATA <= BS`) is an instrument, not a gate: it
   is left out of the timed netlist (`Flat`), and an output reaching only recorders is not timed; with no timed
   output, `tp_run.py` says so and the registers' slack (`registers.yaml`) is the timing result. First run: the
   ported TST_LDI_RSNTR4 (8666 gates, 320 periods of 2500 ps) from `tools/arch_run.py`: 9110.5 uW, F3 0.
   The Sim UI runs this as Simulator "Arch Sim + Timing" (`tools/arch_run.py`, CarrySave `flow.md` 3.9). `arch_run.py`
   prints the tree with every child, by name (`--top 0 --order name`, designer 2026-12-14: top 8 hid 5 of TST_INCA's 13
   INC blocks in `(others, 5)`); the window's Save… button writes its text to a file, by default
   `out/tp/<bench>/<BENCH>_timing_<engine>.txt` (functional: `out/arch/<bench>/`; Compare: `out/port/<bench>/`).
   Every engine gives each net's change times (`tp_run.py [--port E] --net-changes`; designer 2026-12-14: changes
   must show at their times, not at the clock edges): the ports since 2026-12-14 (plan
   `~/.claude/plans/arch-sim-simulator-ui.md` Part B item 1), each added to `timed_events` (`tools/arch_run.yaml`) once
   its changes equalled Python's on CSA16_A3 (44,662 events), LDI_RSNTR4 (832,422) and the ported TST_INCA (1,162),
   0 differences at relative 1e-9 (`tools/tp_ports_check.py`); an engine not in `timed_events` runs the timing step in
   Python. The timed VCD is the same for every engine (`arch_run.timed_events` sorts by time, then net).
10) **Parallel drivers** (N identical buffers on one net, allowed by `Struct`): each drives C_L / N (`Flat.out_load`).
11) **Power breakdown** (designer, 2026-12-08, as `report_power -hierarchy` of PrimePower / Voltus): every leaf's energy
   in four parts, mean fJ per period, shown as uW = fJ / T_PER × 1e3:
   - internal: gates ½·VDD²·C(0) per transition (all of it when no output switches); flip-flops ½·VDD²·C_STATE per Q change;
   - switching: gates ½·VDD²·(C(L) − C(0)); flip-flops and bench inputs ½·VDD²·C_L of the nets they drive;
   - leakage; clock: flip-flops ½·VDD²·C_CLKB per clock edge (self-gated: 2 × per Q change).
   The clock network goes back through single-input gates and differential buffers (model `dbuf`).
   Summed up the instance path into a tree, and into four groups: clock network (single-input gates on the way back
   from a flip-flop clock pin to a bench input or flip-flop output), registers, combinational, bench inputs. Each run
   checks that every node equals the sum of its children and that the top and the groups equal `power.yaml`'s total.
12) **Never re-run a reference whose inputs have not changed** (designer, 2026-12-12, after a re-check of the Julia
   port re-ran unchanged Python references for about 8 minutes): a check of a port compares it with the saved Python
   results whenever none of the files they were computed from has changed (`tools/tp_ports_check.py`, section 3).
13) **Register activity** (designer, 2026-12-13; on by default, `--no-reg-activity` turns it off): each flip-flop's Q
   changes over the clocks charged (the periods after power-up), recovered from its internal energy (½·VDD²·C_STATE per
   Q change, rule 8, nothing else), so Python and every port give it without a counter of their own; checked on
   FILTER_3E against Q changes counted directly in `TimedSim` (96 flip-flops, 2,505 changes, 0 differences) and Python
   against Swift (identical reports). A register = the flip-flops whose first output net is one bus (KCFF[0..19] ->
   KCFF); its label = its bits' changes / (bits x clocks); a flip-flop's = its changes / clocks. `lib/tp_reg_activity.py`,
   text in `lib/tp_sim.yaml` `reg_activity`.
14) **Power window** (designer, 2026-12-22): `tp_run.py --power-from K --power-periods N` gives the mean power, power tree and
   register activity over periods K .. K+N-1 (period k starts at k·PER, as in SimLib's *Measure → Power*); period 0 is the
   power-up. Setup, hold, arrivals and F3 always cover every period run. The energies are running sums, so the window =
   the sums after K+N periods less those after K: Python keeps a copy at both ends; a port is run again up to each end
   (`out/tp/<cell>/window/`; no change in the ports). Reports carry `power_window` / `window` only when one was given;
   without the options they are unchanged. The Sim UI asks for the window before each Arch Sim + Timing run
   (`arch_run.py` has the same options). Checked: 4 engines equal on TST_INCA, 3 ports on TST_CORDIC4, whole-run
   reports of TST_CMPLX_FLTR5 identical to before.
7) **Success** (designer, 2026-12-08): against ngspice (wiring added as in §3.2, *Simulation → Add Wiring Capacitance*),
   the last-arrival time of every register within 10 % and the energy per period within 10 %. Validated on CSA16_A3, then on
   LDI_RSNTR4, before any other circuit is trusted.
   TST_CNTR8D (2026-12-24, 260 periods, against the ngspice run of 2026-11-21, 150 ps period, no wiring, so with wiring 0 here
   too): energy per period 68.31 fJ against 67.85 fJ from the supply (+0.7 %); last arrival LD 77.5 ps against 71.5 ps
   (+8 %). With wiring: 101.3 uW at 1000 ps, LD 92.6 ps.

## 3. Commands

Simulation times of every circuit and simulator: one table, section 3.5.

Run from the CarrySave folder; `vy` is the project's Python; `docs/README.md` says how to get it.

| Command | Inputs | Output |
|---|---|---|
| `vy tools/tp_inventory.py NETLIST.yml ...` | SimLib netlists | `out/tp/<cell>/inventory.yaml`: every leaf cell `tp_run.py` simulates (`Flat`'s leaves: a cell without data already expanded from its schematic, listed on a line of its own), its count and its data source, looked up as the run does (`Cells.gate`, `Cells.flop`); exit 1 if any lacks data. Before 2026-12-10 it listed cells before expansion and reported expandable cells (CLA24, KM_REGS24, ...) as missing |
| `vy tools/tp_add_flop.py SYM [--write]`, `--check` | the symbol, its `DG_` Verilog module (iVerilog), SimLib ff_sta.yml and _cell_capacitances.yml | the flip-flop's `lib/tp_sim.yaml` entry printed; `--write` adds it (and `ff_benches`) and reruns `tp_ff_pin_caps.py`; `--check` compares every registered entry; iVerilog files in `out/tp/add_flop/<SYM>/` (rule 1) |
| `vy tools/tp_ff_pin_caps.py [SYM ...]` (SYM: only these `ff_benches` cells, the others keep their saved values) | the flip-flop testbenches' `.raw` and `.spice` files (`ff_benches`, `ff_composed` in `lib/tp_sim.yaml`), SimLib `_cell_capacitances.yml` | `lib/tp_ff_pin_caps.yaml`: flip-flop input pin capacitances (rule 4); one line per pin printed; rerun after a flip-flop testbench is re-simulated |
| `vy lib/tp_cells.py` | gate_table.yml | check: delay and energy reproduce every measured table value (to 1e-12 relative); run after the table changes |
| `vy lib/tp_netlist.py NETLIST.yml [NET ...]` | a netlist | the flat graph's summary (gates per cell, nets, constants, clocks); driver, sinks and load C_L of each NET given |
| `vy tools/tp_run.py NETLIST.yml BENCH_SPEC.yml [--periods N] [--depth N] [--top K]` | netlist, the bench's `VerilogSpecs/TST_<cell>.yml`; `--periods`: the first N periods, default 274 (`lib/tp_sim.yaml` `default_periods`, designer 2026-12-11; the same default in `tp_ports_check.py`), 0 = the whole bench | `out/tp/<cell>/timing.yaml`, `power.yaml` (inputs, gates, flip-flops, their Q nets, leakage), `registers.yaml` (worst setup and hold slack per flip-flop), `periods.npz`; exit 1 if F3 or rule 6 fails. F2: not yet |
| `vy tools/tp_run.py ... --swift` (or `TP_SWIFT=1`) | as above | the same reports; the periods run in the Swift executable ArchTime (section 3.1), F3 against `Struct.run_cycles` (in ArchSim unless `CARRYSAVE_SWIFT=0`) |
| `vy tools/tp_run.py ... --swift check` (or `TP_SWIFT=check`) | as above | both run; every energy, count, slack, arrival and F3 value compared (relative 1e-9); exit 1 on any difference; Python's results are written |
| `vy tools/tp_run.py ... [--port swift\|julia\|rust] --net-changes FILE.json` | as above | `--port`: the periods run in that port (`--swift` = `--port swift`; Julia and Rust by their commands in `tools/tp_ports_check.yaml`, `lib/tp_swift.py` `port_cmd`); `--net-changes`: every net's power-up value and each net change, `{per, init: {net: value}, events: [[period, half, net, ps in the period], ...]}`, written by Python or by the port (its option `--changes FILE`); `tools/arch_run.py` draws the timed waveforms from it (2026-12-14, plan `~/.claude/plans/arch-sim-simulator-ui.md` Part B item 1) |
| `vy tools/tp_ports_check.py NETLIST.yml BENCH_SPEC.yml [--ports julia,rust] [--in IN.json] [--periods N]` | netlist, the bench spec, the request `out/tp/<cell>/archtime_in.json` (sections 3.3, 3.4; stale ones error with the command that regenerates them); ports and messages in `tools/tp_ports_check.yaml` | runs Python's `TimedSim` and `Struct` (F3) ONCE, then each port (Julia, Rust), and compares every energy, count, slack, arrival and F3 value with them (relative 1e-9, `lib/tp_swift.py` `compare`), and, for a port with `changes_args` (all three since 2026-12-14), its net changes (`out/tp/<cell>/<port>_changes.json`: power-up values exactly, events keyed by (period, half, net), times at relative 1e-9); exit 1 on any difference. Written 2026-12-11: the two checks below each ran the Python reference (CMPLX_FLTR3E: 221-233 s + Struct 30 s); one run saves about 250 s per circuit. **Python runs only when needed** (designer, 2026-12-12): the files the reference read (netlists, bench spec, cell data, symbols, the CarrySave and SimLib code; recorded by an audit hook, 94 for LDI_RSNTR4) are saved with their SHA-256 and the results in `out/tp/<cell>/py_reference_<N>.pkl` (machine-local, ignored by git); the next check reuses them if every hash matches, else runs Python and names the changed file; `--rerun-python` forces it; the checker's own two files are not counted (an edit to them changes no Python result). Ports: `julia`, `rust`, `swift` (ArchTime, since 2026-12-12). LDI_RSNTR4 (g23): 31.9 s, then 3.0 s |
| `vy tools/tp_jl_check.py NETLIST.yml BENCH_SPEC.yml [--in IN.json] [--periods N]` | as above | `tp_ports_check.py` with the Julia port only |
| `vy tools/tp_rs_check.py NETLIST.yml BENCH_SPEC.yml [--in IN.json] [--periods N]` | as above; the binary `$TP_RS_BIN` or `target/release/tp_rust` | `tp_ports_check.py` with the Rust port only |
| `vy tools/tp_run.py ... [--power-from K] [--power-periods N]` | as above | the same reports, power counted over N periods from period K (rule 14) |
| `vy tools/tp_run.py ... [--no-reg-activity]` | as above | also `results/<cell>/register_activity.yaml` and `.html` (results, not `out/`; `results_dir` in `lib/tp_sim.yaml` `reg_activity`): one line per register, most active first, a bar labelled with its changes per bit per clock, then one line per flip-flop (rule 13); `--no-reg-activity` leaves them out. `vy lib/tp_reg_activity.py results/<cell>/register_activity.yaml` redraws the HTML |
| `vy lib/tp_power_tree.py out/tp/<cell>/power_tree.yaml [--depth N] [--top K] [--order power\|name]` | a run's tree | the power tree (rule 11) printed again at another depth; `--top K`: the K largest children of each node, the rest summed in one `(others, N)` row, 0 = all; `--order name`: children in alphabetical order, digit runs as numbers (INC_2 before INC_10; 2026-12-14). `tp_run.py` takes the same options and prints it (default depth 2, top 8, by power) and writes `power_tree.yaml` and `power_tree.html` (icicle chart: width = power, colour = largest part, click to zoom) |
| `vy tools/cordic_timing.py [r16\|bf14]` (settings `tools/cordic_timing.yaml`) | `dsp/cordic/cordic_r16.yml`, `cordic_bf14.yml` (circuits listed in `tools/cordic_struct_check.yaml`) | the same phase sequences for both (random, and a tone), as bench files in `out/cordic_timing/`; per register bank the shortest clock period its slowest static path allows (latest data - earliest capturing clock + setup); power by `tp_run.py --swift`; `out/cordic_timing/report.yaml` (2026-12-16) |
| `vy tools/shortest_period.py NETLIST.yml ... [--top N] [--path] [--cells]` (settings `tools/shortest_period.yaml`) | netlists; no bench | printed: the shortest clock period by static timing (latest data - earliest capturing clock + setup, over all paths), the N slowest register banks, the slowest path gate by gate or per block. Paths that never switch in use count too (2026-12-28) |

A top-level output is assumed to drive one INV2_1X1 input outside the netlist (`top_output_sink` in `lib/tp_sim.yaml`:
its measured IN, 0.915 fF), plus its wiring, 0.6 x 0.915 = 0.549 fF. Input changes: at the time the bench spec gives within the period.

### 3.1 Swift: ArchTime (plan step 7, 2026-12-08)

`TimedSim` (`lib/tp_sim.py`) has a port in Swift, the executable ArchTime: TwosCmplt
`Examples/ArchTime/main.swift` (Foundation only; shares no code with ArchSim), built by `lib/tp_swift.py` when its
source is newer than `.build/release/ArchTime` (about 15 s). Python still builds the flat graph (`Flat`), the cell
data and the STA windows; `lib/tp_swift.py` `export` turns them into tables, so Swift parses no netlist and evaluates
no Python model: per gate type its truth table over every input state (from `arch_netlist.MODELS` for model leaves),
leakage per state and transitions; per flip-flop type its pins and data; per leaf its nets, loads (`Flat.out_load`)
and clock-to-Q per output and edge; per period the inputs of halves A and B. Request and result:
`out/tp/<cell>/archtime_in.json`, `archtime_out.json` (not committed).

- ArchTime repeats `TimedSim.step`'s arithmetic in the same order; `--swift check` must give 0 differences.
- **The port follows `lib/tp_sim.py` by hand**: after a change to `TimedSim` (or to `tp_cells` delay / energy, or to
  the flip-flop rules of section 2), change `main.swift` the same way and run `--swift check` on CSA16_A3 and
  LDI_RSNTR4 before using `--swift` again.
- Checked 2026-12-08 (g22): CSA16_A3 (1,126 periods) and LDI_RSNTR4 (318 periods), 0 differences.

Speed: section 3.5 (the one table of simulation times).

The rest of a Swift run is Python's setup (`Flat`, `Struct`, reading the cell data, writing the reports). The cell
data and reports are read and written with libyaml's C loader and dumper (`tp_cells.load_yaml`, `tp_run.dump_yaml`):
the same data and report text as `yaml.safe_load` / `safe_dump` (checked 2026-12-08), gate_table.yml in 0.78 s instead of 2.92 s.

### 3.2 Tutorial (2026-12-10)

A step-by-step tutorial of the Swift run (its section 7: the same CSA16_A3 periods in Julia, without Swift), for a
reader who knows none of the tools: every prerequisite checked, every command and its real output, on CSA16_A3 and
LDI_RSNTR4. `docs/tutorials/timing_power_tutorial.md` and its PDF
`docs/tutorials/timing_power_tutorial.pdf`, generated from `docs/tutorials/timing_power_tutorial.yaml` by
`vy tools/tutorial_doc.py docs/tutorials/timing_power_tutorial.yaml`, which runs every command again and checks its exit
status and output (9 s on g22, 2026-12-10); `--no-run` rebuilds the text from the last run. Rerun it after changing a command,
an option or a printed line of `tools/tp_run.py` or `tools/tp_inventory.py`, and commit the `.md` and `.pdf` with it.

### 3.3 Julia: TpJulia (plan `~/.claude/plans/julia-tp-sim.md`, 2026-12-10)

A hand-written Julia port of the `TimedSim.step` arithmetic that reads the same exported request as ArchTime
(`out/tp/<cell>/archtime_in.json`): in the TwosCmpltLib repo, `archsim/src/TpJulia.jl`
(loader, period loop, result writers) with the driver `archsim/tp_run.jl` - the ArchTime interface, `REQUEST.json RESULT.json`,
plus `--summary SUM.yaml` (a compact YAML summary: mean energies by kind and mean power, uW = mean fJ / T_PER * 1e3 as
`power.yaml`; counts; worst setup/hold; latest output arrival; no critical path - the export carries no via/path data,
which stays in `tp_sta.path` / `timing.yaml`) and `--netlist PATH` (F3 in-process against Julia's ArchStruct - its
per-period result dicts are keyed by the bus-level names, as `s.width`; the power-up period prints apart, rule 6).
Julia never calls Python: the request is produced by the existing Python export (`vy tools/tp_run.py NETLIST.yml
BENCH.yml --swift` writes it), and a stale one - periods, per or leaves differing from this netlist+bench - errors with
that command. The method (plan `~/.claude/plans/julia-tp-sim.md`, decisions D1-D6, designer 2026-12-10): Julia is the
simulation engine only - it consumes the Python-produced request and writes results; the Python pipeline (the flat
graph `Flat`, the cell data, the STA windows, the expansion, the inventory, the full reports) is used, not repeated.
Run from the TwosCmpltLib repo root:

```
env -u JULIA_BINDIR JULIA_DEPOT_PATH=/home/martin/.julia julia --startup-file=no \
  --project=archsim archsim/tp_run.jl <in.json> <out.json> [--summary S.yaml] [--netlist P.yml]
```

The A/B harness is here: `vy tools/tp_jl_check.py NETLIST.yml BENCH_SPEC.yml` (section 3's table) - it runs Python's
`python_loop` (the reference) and the Julia driver on the same request and compares.

- **The port follows `lib/tp_sim.py` by hand**, as ArchTime does: after a change to `TimedSim` (or to `tp_cells`
  delay/energy, or to the flip-flop rules of section 2), change `TpJulia.jl` the same way and run
  `vy tools/tp_jl_check.py` on CSA16_A3 and LDI_RSNTR4 before using the result again.
- Checked 2026-12-10 (g22): CSA16_A3 (1,128 periods), FILTER_3E (515) and LDI_RSNTR4 (320): Python-vs-Julia and
  Julia-vs-Swift (`archtime_out.json`), 0 differences at relative 1e-9 on every quantity; F3 0 (in-process ArchStruct;
  LDI_RSNTR4's power-up period prints KCFF, KCN, CCFF, CCN - rule 6's documented exception).
- Speed: section 3.5 (the one table of simulation times).

### 3.4 Rust: tpsim (2026-12-11)

The Rust member of the family: the `tpsim` module of the TwosCmplt_Lib crate
(`/home/Dropbox/programming/Rust/TwosCmplt_Lib`: `src/tpsim/mod.rs` the request types and the
jsonmini loader, `src/tpsim/sim.rs` the compiled gate tables and the period loop,
`src/tpsim/write.rs` the result writer) with the driver `src/bin/tp_rust.rs` - a hand
transliteration of `TimedSim.step`'s arithmetic (through TpJulia.jl, the same order), reading the
same exported request. Run from the crate root:

```
cargo build --release
./target/release/tp_rust <in.json> <out.json> [--summary S.yaml] [--netlist P.yml]
```

The A/B harness is `vy tools/tp_rs_check.py NETLIST.yml BENCH_SPEC.yml` (section 3's table). The
engine never calls Python; `--netlist PATH` checks F3 in-process against the crate's own
`archsim` - the functional reference in the same binary, the advantage neither peer has.

- **The port follows `lib/tp_sim.py` by hand**, as ArchTime and TpJulia do: after a change to
  `TimedSim` (or to `tp_cells` delay/energy, or to the flip-flop rules of section 2), change
  `src/tpsim/sim.rs` the same way and run `vy tools/tp_rs_check.py` on CSA16_A3 and LDI_RSNTR4
  before using the result again.
- Checked 2026-12-11 (g22): CSA16_A3 (1,128 periods) and LDI_RSNTR4 (320), 0 differences at
  relative 1e-9 on every energy, count, slack, arrival and F3 value; F3 0 (in-process archsim;
  LDI_RSNTR4's power-up period prints KCFF, KCN, CCFF, CCN - rule 6's documented exception).
- Speed: section 3.5 (the one table of simulation times).

### 3.5 Simulation time per period: every circuit and simulator (one table)

**The one place for simulation times** (designer, 2026-12-11): every new circuit adds its rows here
(`add_circuit.md` step 4 c), and a new or faster port adds its column or updates its cells; times are not kept
in prose elsewhere. Milliseconds per period of the simulation itself (the period loop; reading the request,
writing reports and Python's setup are apart, see the notes); "-" = not measured. All on g22 unless marked.

| Circuit (gates, periods) | Simulation | Python | Swift | Julia | Rust | iVerilog | Measured |
|---|---|---|---|---|---|---|---|
| CSA16_A3 (33, 1,128) | timing + power | 0.40 | 0.004 (g23, l) | 0.005 (g23, j) | 0.003 (g23, l) | 0.42 (g23, h) | 2026-12-08..12 |
| FILTER_3E (1,068, 515) | timing + power | 5.67 (g23) | 0.041 (g23, l) | 0.035 (g23, j) | 0.021 (g23, l) | 3.16 (g23, h) | 2026-12-09..12 |
| LDI_RSNTR4 (8,666, 318) | timing + power | 67.1 | 0.523 (g23, l) | 0.588 (g23, j) | 0.348 (g23, l) | 61.8 (g23, h) | 2026-12-08..12 |
| CMPLX_FLTR3E (30,969, 1,032) | timing + power | 214 | 0.722 (g23, l) | 1.037 (g23, j) | 0.590 (g23, l) | 91.5 (g23, d, h) | 2026-12-11..12 |
| CMPLX_FLTR3F (30,969, 1,032) | timing + power (m) | 248.5 (g23) | 0.788 (g23) | 1.029 (g23) | 0.605 (g23) | 91.1 (g23, h) | 2026-12-13 |
| CMPLX_RSNTR3 = CMPLX_RSNTR1 (7,828, 1,048) | timing + power (f) | 71.0 | 0.484 (l) | 0.516 (j) | 0.321 (l) | 36.3 (h) | 2026-12-11..12, g23 |
| CORDIC_R16 (3,454, 1,001) | timing + power (n) | 44.5 | 0.195 | 0.365 | 0.210 | - | 2026-12-16 |
| TST_CORDIC3 (4,607, 1,001) | timing + power (o) | 125.8 | 0.301 | 0.504 | 0.208 | 22.9 (o) | 2026-12-16 |
| TST_CORDIC4 (4,950, 1,001) | timing + power (p) | 188.8 | 0.345 | 0.402 | 0.205 | 25.4 (p) | 2026-12-17 |
| CMPLX_FLTR5 (42,518, 1,068) | timing + power | 466.4 | 2.052 | 3.382 | 1.659 | 272 | 2026-12-21 |
| LDI_ADAPT1 (9,896, 605) | timing + power (q) | - | 0.495 (g23) | - | - | - | 2026-12-28 |
| LDI_ADAPT2 (20,343, 605) | timing + power (q) | - | 1.025 (g23) | - | - | - | 2026-12-28 |
| LDI_RSNTR4 (8,666) | functional only (e) | 7.22 (Struct) | 0.0172 (ArchSim, g, k) | 0.0109 (ArchStruct, i) | 0.021 (archsim_run, g) | 61.8 (h) | 2026-12-11..12, g23 |
| CMPLX_FLTR3E (30,969) | functional only (e) | 36.4 (Struct) | 0.0184 (ArchSim, g, k) | 0.0096 (ArchStruct, i) | 0.017 (archsim_run, g) | 91.5 (d, h) | 2026-12-11..12, g23 |
| CMPLX_RSNTR1 (7,828) | functional only (e) | 7.81 (Struct) | 0.0148 (ArchSim, g, k) | 0.0097 (ArchStruct, i) | 0.021 (archsim_run, g) | 36.3 (h) | 2026-12-11..12, g23 |
| CMPLX_FLTR3F (30,969) | functional only (m) | 34.81 (Struct) | 0.108 (ArchSim) | 0.504 (ArchStruct, start-up incl.) | 0.056 (archsim_run, start-up incl.) | 91.1 (h) | 2026-12-13, g23 |
| TST_CORDIC4 (4,950, 524) | functional only (p) | 141.8 (Struct) | 0.338 (ArchSim, start-up incl.) | 1.097 (ArchStruct, start-up incl.) | 0.144 (archsim_run, start-up incl.) | 25.4 (p) | 2026-12-17 |

Notes:
- (q) LDI_ADAPT1, LDI_ADAPT2 (2026-12-28, g23): the two `tools/tp_run.py ... --periods 0 --swift` commands printed by `vy models/ldi_resonator/bench_ldi_adapt2.py`, run at the same time.
- (n) CORDIC_R16 (2026-12-16, g22): `tools/tp_ports_check.py dsp/cordic/cordic_r16.yml out/cordic_timing/r16_random.yml --periods 0
  --ports julia,rust,swift`, random phases at 1000 ps; Python 44.54 s / 1,001 periods; each port 0 differences at relative 1e-9.
- (o) TST_CORDIC3 (2026-12-16, g22): `tools/tp_ports_check.py dsp/ported/tst_cordic3/tst_cordic3.yml
  out/cordic_timing/generator_random.yml --periods 0 --ports julia,rust,swift`; Python 125.88 s / 1,001 periods; each port 0
  differences at relative 1e-9. iVerilog: SimLib `tools/iv_run.py`, 12.02 s / 524 periods of the bench's own stimulus.
- (p) TST_CORDIC4 (2026-12-17, g22): `tools/tp_ports_check.py dsp/ported/tst_cordic4/tst_cordic4.yml
  out/cordic_timing/generator24_random.yml --periods 0 --ports julia,rust,swift`; Python 188.97 s / 1,001 periods; each port 0 differences at
  relative 1e-9 (Swift by `tools/tp_run.py --swift`, the same stimulus without the net-change file: 0.245). iVerilog: SimLib `tools/iv_run.py`, 13.30 s / 524 periods of the
  bench's own stimulus. Functional: one run of those 524 periods each, every top net, 0 differences; interpreted (in no generated set).
- (a) Rust after TwosCmplt_Lib c751ca5 (2026-12-11: `state_of` reads only the gate's own inputs, was all 64 entries
  of its input array; CMPLX_FLTR3E 3.71 -> 0.96 ms per period). Before it, on g22: CSA16_A3 0.007, LDI_RSNTR4 1.10.
- (g23) measured on g23, 2026-12-11 21:05, whole bench (`tools/tp_run.py ... --periods 0 --swift`, then
  `tools/tp_rs_check.py ... --periods 0`: Python's TimedSim once, then Rust; 0 differences at relative 1e-9). g23 is
  slower than g22: the same runs gave Python 0.49 ms (CSA16_A3) and 78.75 ms (LDI_RSNTR4) per period, against g22's
  0.40 and 67.1, and Swift 0.0044 / 0.0610 / 0.675 ms (CSA16_A3 / FILTER_3E / LDI_RSNTR4) against g22's 0.0032 /
  0.0568 / 0.55-0.616. On the same machine Rust is now faster than Swift on all three (0.004 / 0.038 / 0.424 ms).
- (b) 0.616 ms on 2026-12-10 (the Julia comparison's run).
- (c) Before TwosCmpltLib d182283 (note j), Julia CMPLX_FLTR3E 1.84: 1.11 ms per period after the first call's 0.76 s
  of Julia compiling (1.898 s for 1,032 periods).
- (j) Julia's TpJulia after TwosCmpltLib d182283 (2026-12-12): a gate none of whose inputs changed in a half keeps its
  outputs and adds its stored leakage (about 88 % of gate evaluations on CMPLX_FLTR3E), and TpJulia is precompiled
  inside the ArchStruct package, so no compiling falls in the timed loop. g23, whole benches, `tools/tp_ports_check.py
  ... --periods 0`, every one 0 differences from Python at relative 1e-9; Rust on the same runs 0.005 / 0.044 / 0.432
  / 1.026 / 0.396 (CSA16_A3 / FILTER_3E / LDI_RSNTR4 / CMPLX_FLTR3E / CMPLX_RSNTR3). Before (g22): 0.61 / 1.44 / 2.70
  / 1.84 (c) / 1.333 (g23). How: SimLib docs/Fast_Simulation.md section 4.4.
- (l) Swift ArchTime and Rust tpsim after TwosCmplt and TwosCmplt_Lib (2026-12-12): Julia's change d182283 (note j) in
  both, chosen by stack sampling first (SimLib docs/Fast_Simulation.md section 2.10): a gate none of whose inputs
  changed in a half keeps its outputs and adds its stored leakage, and a net's first change in a half marks the leaves
  it drives (fan-out list). Stack samples, CMPLX_FLTR3E x 20 (20,640 periods): 65 % of Rust's samples and about half of
  Swift's in that per-gate work. On those 20,640 periods: Rust 21.10 -> 12.10 s (-43 %), Swift 23.98 -> 14.73 s (-39 %),
  results identical to before. g23, whole benches, `tools/tp_ports_check.py ... --periods 0 --ports rust,swift`
  (Swift ArchTime is a port of it since then), every one 0 differences from Python at relative 1e-9; CMPLX_FLTR3E
  compared instead with Julia's result of the same request, itself 0 differences from Python (CarrySave 9b7269f).
  Before (g23): Rust 0.004 / 0.038 / 0.424 / 1.026 / 0.394, Swift 0.0044 / 0.0610 / 0.6008 / - / 0.618 (CSA16_A3 /
  FILTER_3E / LDI_RSNTR4 / CMPLX_FLTR3E / CMPLX_RSNTR3).
- (d) iVerilog: one run gives the function and the power events; makeTB.py compile + run 91.1 s wall on g22 (88.3 ms
  per period). The power is computed afterwards in run_sim_ui (SimLib `docs/Power_Estimation.md` §2.4), with these
  step times from `<proj>/status_times.yml`: g22 2026-12-11 16:44: VCD conversion 119.9 s, capacitance table 212.4 s,
  power (16 periods) 197.2 s; g23 2026-12-11 20:41: models 121.6 s, iVerilog 94.8 s, VCD conversion 212.4 s,
  power (16 periods) 204.2 s. Since 2026-12-18 iVerilog counts the changes during the run by default
  (SimLib `docs/Power_Estimation.md` §2.6): no VCD conversion, and the whole power tree in 15.3 s on g22; against this
  table's Arch Sim + Timing: 0.91 of its dynamic power without glitches, glitches 26 % of iVerilog's (§2.6).
- (f) The bench TST_CMPLX_RSNTR3 of the cell CMPLX_RSNTR1 (dsp/cmplx/cmplx_rsntr1.yml), whole bench:
  `tools/tp_run.py ... --periods 0 --swift` (Swift ArchTime 0.648 s for 1,048 periods) and `tools/tp_ports_check.py
  ... --periods 0` (Python TimedSim 74.39 s; Julia 1.397 s, Rust 0.413 s; both 0 differences at relative 1e-9).
  The Rust phase (add_circuit.md step 2.5): the bench's 1,048 periods, 18 nets, 0 differences from Python.
- (m) CMPLX_FLTR3F (2026-12-13, g23; `docs/records/add_circuit_cmplx_fltr3f_2026-12-13.md`): timing + power from
  `tools/tp_ports_check.py ... --periods 0 --ports julia,rust,swift` (Python TimedSim 256.42 s, once; each port 0
  differences at relative 1e-9); iVerilog = the designer's UI run, 94.05 s wall / 1,032 periods. Functional: one run
  of the bench's 1,030 periods each (not note (e)'s method; CMPLX_FLTR3F is in no generated set, so Swift and Rust run
  interpreted).
- (h) iVerilog, g23, 2026-12-12: one makeTB.py run (iverilog compile + simulation, the cells listed in the bench's power
  models run as transition-class power models, so the one run gives both the function and the power events; the power
  computation afterwards, note (d), is not included), its wall time / the stimulus's periods: CSA16_A3 0.47 s / 1,128,
  FILTER_3E 1.63 s / 515, LDI_RSNTR4 19.77 s / 320 (its verified stimulus has 320 periods; Python's TimedSim ran 318),
  CMPLX_FLTR3E 94.44 s / 1,032, CMPLX_RSNTR3 38.02 s / 1,048. Run by SimLib `tools/iv_run.py` (`vy tools/iv_run.py TB ...`,
  what run_sim_ui's Run Simulation does: netlist, cell models, pipeline, spec, the window's power-model and dump choices,
  then makeTB.py; SimLib `docs/Power_Estimation.md` §2.5); checked on
  CMPLX_FLTR3E against the Main UI's run on g23, 2026-12-11 (94.74 s, `TST_CMPLX_FLTR3E/last_sim_time.yml`). g22
  measured 88.3 ms per period for CMPLX_FLTR3E (note d).
- (k) Swift ArchSim after Swift TwosCmplt 035dd5b and 18bbddc (2026-12-12, g23): Swift 6.4.3 with runtime
  exclusivity checks off, exponent alignment compiled out, the unused TwoCmplt.repr removed. Note (e)'s method and
  requests (best of 2), outputs identical to Julia's and Rust's. Before: 0.0202 / 0.0227 / 0.0186 (LDI_RSNTR4 /
  CMPLX_FLTR3E / CMPLX_RSNTR1). Built with 6.4.3 and the checks on, ArchSim was 26-58 % slower than with 6.2.1.
  ArchTime (timing and power) on LDI_RSNTR4 with these settings: 0.6008 ms per period on g23, 0 differences from
  Python. How: SimLib docs/Fast_Simulation.md section 3.6.
- (g) Swift with generated code for the cell (ArchStructGen.swift; generated set TwosCmplt
  Resources/archsim_gen.txt = ldi_rsntr4, cmplx_fltr3e, cmplx_rsntr1 since TwosCmplt 0fa88c1). Without it
  (`ARCH_NOGEN=1`): LDI_RSNTR4 0.0418, CMPLX_FLTR3E 0.0351, CMPLX_RSNTR1 0.0333 ms per period. Rust likewise,
  with its own generator (TwosCmplt_Lib 17696d5, src/archsim/codegen.rs -> generated.rs, the same three netlists in
  archsim_gen.txt; plan ~/.claude/plans/rust-archsim-codegen.md): generated / interpreted 0.0209 / 0.0506
  (LDI_RSNTR4), 0.0169 / 0.0351 (CMPLX_FLTR3E), 0.0206 / 0.0425 (CMPLX_RSNTR1) ms per period, against Swift's
  generated 0.0202 / 0.0227 / 0.0186 (g23, best of 3, identical outputs). Julia: note (i).
- (i) Julia's ArchStruct after TwosCmpltLib c6e4694 (sub-cell result cache, archsim/src/FastCache.jl; generated code
  for CMPLX_FLTR3E and CMPLX_RSNTR1) and 137c358 (FastCompile.build_scatter!: one write per run of consecutive bits, was
  one per bit), g23, 2026-12-12, note (e)'s method and requests (best of 2, start-up 13 s per run without a sysimage),
  outputs identical to Rust's. Before: 0.059 / 0.094 / 0.043 (LDI_RSNTR4 / CMPLX_FLTR3E / CMPLX_RSNTR1). Julia's cache
  is one table per sub-cell type that keeps results across periods (ARCHJL_CACHE=hash, the default), so it also reuses
  results from earlier repeats of note (e)'s stimulus (1,030 periods repeated 20 times), which Swift's and Rust's 4 slots
  per call site cannot. On 20,600 random periods that do not repeat (in-process, best of 3) the three are like with like:
  Julia 0.0298 / 0.0187 / 0.0278, Swift 0.0202 / 0.0230 / 0.0187, Rust 0.0212 / 0.0174 / 0.0208 ms per period. How:
  SimLib docs/Fast_Simulation.md section 4.5.
  Since 84f5cd6 (2026-12-12: the register bookkeeping generated per level too): 0.0118 / 0.0051 / 0.0091 (note (e)'s
  method, best of 3 / 2 / 2; was 0.0171 / 0.0122 / 0.0112); on 8,600 periods that do not repeat (in-process, best of
  3, g23) Julia 0.0195 / 0.0184 / 0.0184, Swift 0.0197 / 0.0232 / 0.0182, Rust 0.0213 / 0.0180 / 0.0209: the three
  ports now equal. Note (e)'s method subtracts two whole runs of 13-15 s start-up each, so it scatters by about
  0.004 ms per period here: LDI_RSNTR4 gave 0.0190 with best of 2 and 0.0118 with best of 3.
  Since 2026-12-12 g23 runs Julia 1.13.4 (juliaup, as g22) with a sysimage, so start-up is 0.3 s and the scatter goes:
  0.0109 / 0.0096 / 0.0097 (best of 3 / 3 / 1). The 0.0051 above was scatter (1.11.2 again: 0.0085, 0.0070); 1.11.2
  and 1.13.4 run equally fast in-process. How: SimLib docs/Fast_Simulation.md section 4.6.
- (e) Functional rows: g23, 2026-12-11, start-up excluded by two runs of different length on the same inputs
  (CMPLX_FLTR3E's and LDI_RSNTR4's YAML, 1,030 random input periods from random.Random(1), INIT/R high in the first
  3, repeated 20 times): ms per period = (T(20,600) - T(2)) / 20,598 (Python: (T(1,030) - T(2)) / 1,028). Start-up
  per run: Rust 0.004 s, Swift 0.04 s, Julia 13 s (g23 has no `archstruct_sysimage.so`). The sub-cell result cache
  (a sub-cell's period depends only on its inputs and its state, so the last 4 results of each call site are
  reused) is what puts Swift first: without it (`ARCH_NOCACHE=1`, TwosCmplt 1b4fdb3) Swift takes 0.276 / 0.028 ms
  (CMPLX_FLTR3E / LDI_RSNTR4). Rust: 0.870 / 0.186 before its cache (TwosCmplt_Lib 27ab36c), 0.104 / 0.077 with
  it, 0.036 / 0.052 after TwosCmplt_Lib 75f795a (inputs deposited once per period; sub-cell inputs fed through a fixed
  buffer; pin and sub-cell bits moved in runs of up to 64 bits, Swift's `Runs`). Both do the same work
  (`ARCHSIM_STATS=1` prints it): CMPLX_FLTR3E 20.7 evaluation passes per period, 645,496 sub-cell calls of which
  287,161 (44.5 %) from the cache, so on CMPLX_FLTR3E Rust now equals Swift (0.0357 / 0.0359, best of 3). On
  LDI_RSNTR4 Swift also runs generated code for its cells (ArchStructGen.swift; `ARCH_NOGEN=1`: 0.0404 ms), which
  Rust has no counterpart for; CMPLX_FLTR3E has none. The previous row
  (g22, start-up included, 1,030 periods): Python 29.40, Swift 0.152, Julia 0.326, Rust 0.658.
- Whole runs, LDI_RSNTR4 (2026-12-08): `tools/tp_run.py` 22.68 s in Python, 2.00 s with `--swift` (the periods with
  export, JSON and F3: 0.56 s); the rest of a Swift run is Python's setup (`Flat`, `Struct`, reading the cell data,
  writing the reports). CMPLX_FLTR3E: `tp_run.py --swift` 39.0 s wall, mostly Struct's F3 check. Julia's request
  load + compile 1.1-1.4 s per run, Rust's 2-56 ms.

## 4. Checks

Rules 6 and 7. Status of the work: the plan's steps 1-8 (plan file above).

Library files (all in `lib/`): `tp_cells.py` (gate and flip-flop data), `tp_netlist.py` (the flat graph), `tp_expand.py`
(a cell without data expanded from its schematic; `vy lib/tp_expand.py SYM MODEL N` checks it against its model on N random
vectors), `tp_sim.py` (`TimedSim`, rules 2, 4, 8, 9), `tp_sta.py` (STA per half), `tp_power_tree.py` and `tp_power_tree.html` (rule 11), `tp_swift.py` (ArchTime: export, run, compare; section 3.1), `tp_sim.yaml` (settings, flip-flop table,
messages), `tp_ff_pin_caps.yaml` (flip-flop pin capacitances, generated).
