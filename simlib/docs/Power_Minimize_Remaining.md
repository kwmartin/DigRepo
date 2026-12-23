# Power Minimization — Remaining Implementation Work

> **Consolidated into [`Power_Estimation.md`](Power_Estimation.md) (§12)**
> on 2026-10-15. This file is kept for reference; where the two differ,
> `docs/Power_Estimation.md` is current.

This file tracks the work that still has to be implemented for the RTL-level power-minimization flow. The design concepts are documented in `docs/Power_Minimize.md`; this file is the actionable checklist.

The flow spans three projects:

- `/home/martin/.xschem/verilogParse/` — Verilog parsing, unified-netlist generation, xschem symbol/schematic handling, and `vcd2swift.py`.
- `/home/martin/IC_Design/Testbenches/NgSpice/SimLib/` — SPICE characterization testbenches, ngspice batch execution, and the input-capacitance extraction method.
- `/home/Dropbox/programming/Swift/TwosCmplt/` — the Swift simulator and `Resources/CircuitLib/*.yml`, which supply the hierarchical `nodeSinks` data used for capacitance and power accounting.

Both this file and `docs/Power_Minimize.md` are kept in the `verilogParse` repository and are copied into `SimLib` so the SPICE-side scripts can refer to the same plan.

## 1. Finish automated input-capacitance extraction (mostly done)

The manual `input_capacitances.yml` examples in `docs/Power_Minimize.md` are placeholders. The real values come from SPICE characterization of the xschem standard-cell schematics. The method already exists in `SimLib`:

- `SimLib/lib/templates.py` contains the current-source ramp templates (`slew_tmpl`, `slew_inrise`, `rise_input`, `fall_input`).
- The input capacitance is derived from the input slew time:
  ```spice
  let cin = 1.5625e-6 * tslew
  ```
- `SimLib/run_ngspice.py` provides `run_batch_fifo()` and `_parse_meas()` to run ngspice and extract the printed `cin` value.

What is missing is a script that applies this method to **every module declared in `lib/std28_lib/diglib28_vl.v`** and writes a single `input_capacitances.yml`.

### Proposed script responsibilities

1. Parse `diglib28_vl.v` to obtain the list of module names and their port declarations.
2. For each module, locate the corresponding xschem symbol and schematic using functions already available in `SimLib/run_sim_ui.py`:
   - `parse_xschem_lib_paths()` to build the xschem library search path.
   - `find_symbol_file()` to find `<module>.sym`.
   - `find_sch_for_sym()` to find the matching `.sch`.
   - `gen_spice_netlist()` to generate a SPICE netlist from the schematic.
   - `parse_spice_subckts()` and `build_hierarchy()` if hierarchy/port-order inspection is needed.
3. Build a per-pin characterization testbench for each input port:
   - Use a current-source ramp driver and the `slew_tmpl` style measurement.
   - Run with `run_ngspice.run_batch_fifo()`.
   - Parse `cin` from the measurement output.
4. Store the result in `PowerConfig/<TopModuleName>/input_capacitances.yml` using the same schema shown in `docs/Power_Minimize.md`:
   ```yaml
   input_capacitances:
     DG_INV2_1X1:
       A: 2
     DG_DES_3X2:
       D: 4
       S: 4
       CLK: 6
   ```
5. Skip or flag modules that are not leaf cells (e.g., testbenches, analog macros) and modules whose schematic cannot be resolved.

This is the only remaining task under item 1 in `docs/Power_Minimize.md`. Once it is complete, `input_capacitances.yml` can be regenerated automatically whenever the standard-cell library changes.

## 2. Build the static-analysis script

After `input_capacitances.yml` is available, implement a script that:

- Loads the top-level `.unl` / CircuitLib YAML hierarchy from the Swift project.
- Identifies every flip-flop instance by matching its module name against `replacements.yml`.
- Writes `PowerConfig/<TopModuleName>/flip_flops.yml` with `circIndxs` keys and fields:
  - `module`, `name`, `swappable`, `replacement`, `transition_count`, `transition_density`.
- Builds `PowerConfig/<TopModuleName>/capacitances.yml` by walking `nodeSinks` from Swift `CircDef`/`Circuit`, looking up each sink's `(child_module, pin)` in `input_capacitances.yml`, and adding the default 5 fF wiring capacitance per node.

**Status:** the capacitance-table portion is implemented.

- `SimLib/lib/power_utils.py` parses the CircuitLib YAML hierarchy, handles both the full (`direct: 'Input:'` / `'Output:'`) and minimal (`decls` `kind: Input` / `Output`) YAML shapes, and reconstructs the per-node fan-out using instance-port position when pin names are omitted (`port: None`).
- `SimLib/init_static_capacitance.py` reads `input_capacitances.yml`, creates a default `wiring_capacitances.yml` (5 fF per node if absent), walks the CircuitLib tree, sums the input capacitances of every child input pin connected to each node, and writes `capacitances.yml`.
- Validated on `DVDR4`: top-level `CLK` correctly accumulates the four child `TFF.CLK` loads (24 fF sink + 5 fF wiring = 29 fF total), `VDD` / `VSS` and leaf-cell nodes have zero sink capacitance, and the table uses the `(0, 0, ...)` circuit-index convention from `vcd2swift.py`.

What remains under this item is the `flip_flops.yml` scan (item 3 in `docs/Power_Minimize.md`).

## 3. Build the power-from-VCD script

Implement a script that:

- Runs the iVerilog simulation for a scenario.
- Calls `vcd2swift.py` to produce `<circuit>Map.yml` and `<circuit>Chngs.yml`.
- Overwrites the placeholder `capac: 0` field in each change event using `capacitances.yml`.
- Computes `E_transition = 0.5 × total_capac(node) × VDD²` per event.
- Aggregates energy hierarchically into `self_power` and `total_power`.
- Writes `PowerConfig/<TopModuleName>/power_original.yml`.

## 4. Build the xschem schematic-swap script

Implement a script that:

- Reads `flip_flops.yml` and `config.yml`.
- Selects every flip-flop whose `transition_density` is below `swap_threshold`.
- Creates a copy of the original xschem schematic.
- Replaces each candidate flip-flop symbol with its `replacement` symbol from `replacements.yml`.
- Netlists the modified schematic to a new Verilog file.

Because the replacement is only at the leaf flip-flop level, the modified hierarchy is structurally identical to the original; only the primitive module names change.

## 5. Build the comparison/report generator

Implement a script that:

- Loads `power_original.yml` and `power_minimized.yml`.
- Pairs entries by `circIndxs` and computes `delta_power = total_power_minimized - total_power_original`.
- Presents the result in a tree view, showing `self_power`, `total_power`, and `delta_power` per circuit.
- Flags whether the all-at-once swap meets the `min_power_reduction_percent` target from `config.yml`.

## 6. Create scenario specs

Hand-craft at least an initial set of waveform specs under `PowerConfig/<TopModuleName>/scenarios/`. Each spec is a normal `wave_edit.py` / `makeTB.py` YAML (`Constants`, `Clock`, `TimeSpcs`). These drive both the original and the modified simulations.

## 7. Validate on a small module

Pick a small circuit (e.g., `DVDR4`, `DDFS`, or a simple register file) and run the full flow:

1. Static analysis → `flip_flops.yml`, `capacitances.yml`.
2. Original simulation → `power_original.yml`.
3. Schematic swap → modified netlist.
4. Modified simulation → `power_minimized.yml`.
5. Comparison report.

Verify that:
- The hierarchy tree is identical in both runs.
- The swapped flip-flops are functionally equivalent.
- Power deltas are plausible and dominated by clock-gating savings on low-activity flip-flops.

## 8. Verify VCD internal-node coverage

Confirm that `vcd2swift.py` captures all nodes needed for power accounting, not just the nodes used for waveform display. In particular, verify that internal nodes and hierarchical paths required by the `capacitances.yml` table are present in `*Map.yml` / `*Chngs.yml` after the iVerilog run.

---

The first actionable item is **1**: write the standard-cell input-capacitance extraction script using the existing `SimLib` ramp-measurement templates and the xschem-library helpers in `run_sim_ui.py`.
