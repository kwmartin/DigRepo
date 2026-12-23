# Power Minimization at the RTL level

> **Consolidated into [`Power_Estimation.md`](Power_Estimation.md) (§1–§3, §12)**
> on 2026-10-15. This file is kept for reference; where the two differ,
> `docs/Power_Estimation.md` is current.
>
> For async (combinational) cells, the approach is now `docs/Power_Estimation.md`
> §7 (2026-10-23): energy per input transition from the gate table, linear in
> each output's load. What this file says about async cells describes the
> earlier toggle and class models.

This file summarizes the different steps to be used for minimizing power using gated latches.

This file is the conceptual spec — the capacitance model, the energy/power
formulas, and the overall flow. For the practical, step-by-step procedure
that implements the working part of this flow today — taking an xschem
schematic through SPICE-based capacitance calibration to a usable iVerilog
digital power estimate — see `docs/Verilog_Power_Estimate.md`. It's the actionable
checklist version of the "Generating the capacitance files" and "Power
estimation flow" sections below, including the `spice_calibration.yml`
schema and the `solve_spice_calibration.py` tool that automates the
calibration solve described there.

## Static analysis

Some of the functionality we will be using has already been implemented in /home/martin/.xschem/verilogParse/vcd2swift.py. For example, the build_map() can be used when doing static anlysis to build the hierarchical circuit tree. Also, all of the circuits should have have yaml files in /home/Dropbox/programming/Swift/TwosCmplt/Resources/CircuitLib/. Before starting this project, look in martin/.xschem/verilogParse/ for what current functionality has already been developed that might be used.

First the circuits of all circuits in the tree of the circuit to be power minimized are identified. Each leaf is identified by the circuit indexes leading to the leaf. The indexes are used as the key in the dictionary. The value of the dictionary will include: module for the module type, name for the name of the leaf, nodes, for a list of internal nodes or each circuit, and level for the total number of circuits in the branch.

Power analysis dictionaries are persisted as YAML files under `PowerConfig/<TopModuleName>/`. One of these files is `replacements.yml`; it lists every flip-flop module that has a functionally identical, self-clock-gated equivalent. The file is maintained by hand and grows over time as more replacement pairs are verified. Example:

```yaml
replacements:
  DG_DS_3X2:
    replacement: DG_DES_3X2
    pin_compatible: true
  DG_DR_3X2:
    replacement: DG_DER_3X2
    pin_compatible: true
```

During static analysis a `flip_flops.yml` file is created. Flip-flops are identified by scanning the hierarchical circuit tree for any instance whose `module` name is a key in `replacements.yml`. No additional heuristic (such as `circuit=sync` or a module name prefix) is used; the replacement list is the single source of truth.

The resulting `flip_flops.yml` contains one entry for every matching instance. The key for each entry is the `circIndxs` tuple that identifies the instance in the hierarchical circuit tree. Each entry stores at least:

```yaml
flip_flops:
  (0, 0, 3):          # circIndxs tuple
    module: DG_DS_3X2
    name: R0
    swappable: true
    replacement: DG_DES_3X2
    transition_count: 0
    transition_density: 0.0
  (0, 0, 7):
    module: DG_DR_3X2
    name: R1
    swappable: true
    replacement: DG_DER_3X2
    transition_count: 0
    transition_density: 0.0
```

### Static capacitance initialization

A capacitance table is built for every node in the hierarchical circuit tree, indexed by `circIndxs` and `nodeIndx`. The Swift simulator's `CircDef.toCircuit()` / `setNodeRefs()` already produces the fan-out information we need: for every `Nod`, the `nodeSinks` array contains a `CmpRef` for every component input pin that reads the node.

- A **nodeSink** is therefore a load reference: one entry per component input pin connected to the node.
- These references come from the Swift `Circuit` / `CircDef` structs built from `Resources/CircuitLib/*.yml`, not from the Python `.unl` files or VCD output.
- For power estimation, the `nodeSinks` count and the kind of each `CmpRef` are used to estimate the node's external load.

The capacitance model has two independent sources:

1. **Input capacitances per circuit/gate type** — stored in `PowerConfig/<TopModuleName>/input_capacitances.yml`. Each entry gives the input pin capacitance for every module type in the library.

   ```yaml
   input_capacitances:
     DG_INV2_1X1:
       A: 2
     DG_AND2_2X1:
       A: 2
       B: 2
     DG_DS_3X2:
       D: 4
       S: 4
       CLK: 6
     DG_DES_3X2:
       D: 4
       S: 4
       CLK: 6
   ```

   Units are normalized so that **1 unit = 1 fF**.

The per-pin values are obtained by SPICE characterization of the xschem standard-cell schematics. The measurement method (a current-source ramp and `cin = k * tslew`) is already implemented in the NgSpice/SimLib project (`lib/templates.py` and `run_ngspice.py`). What remains is a script that iterates over every module declared in `lib/std28_lib/diglib28_vl.v`, locates each module's xschem symbol and schematic using helpers from `run_sim_ui.py` (`parse_xschem_lib_paths`, `find_symbol_file`, `find_sch_for_sym`, `gen_spice_netlist`), runs the ramp measurement once per input pin, and writes the unified `input_capacitances.yml`. The detailed plan for that script, and for all other remaining implementation tasks, is recorded in `docs/Power_Minimize_Remaining.md`.

2. **Wiring capacitance per node** — stored in `PowerConfig/<TopModuleName>/wiring_capacitances.yml`. This maps `(circIndxs, nodeIndx)` to a wiring capacitance.

   ```yaml
   wiring_capacitances:
     (0, 0, 3):
       7: 5    # nodeIndex -> wiring capacitance in fF
   ```

   For now, every node gets a default wiring capacitance of **5 fF**. Once layout extraction is available, these values will be filled in automatically from the extracted parasitics.

The total capacitance of a node is:

```text
total_capac(node) = wiring_capac(node) + Σ input_capac(child_module, pin)
```

where the sum runs over every `CmpRef` in the node's `nodeSinks`, using the child module type and the specific input port name to look up the capacitance.

The capacitance table (`capacitances.yml`) stores the result per node:

```yaml
capacitances:
  (0, 0, 3):
    node_index: 7
    node_name: R0_
    sink_capac: 8         # sum of input capacitances of all nodeSinks
    wiring_capac: 5       # extracted or default wiring estimate
    total_capac: 13
```

The table is recomputed whenever `input_capacitances.yml` or `wiring_capacitances.yml` changes.

### Generating the capacitance files

Until the SPICE input-capacitance extraction flow is complete, a default `input_capacitances.yml` can be generated from the per-module Verilog files in `~/.xschem/verilogParse/ver_lib/`. The helper script assigns a default capacitance to every input pin of every module.

```bash
cd /home/martin/IC_Design/Testbenches/NgSpice/SimLib
vy generate_default_input_capacitances.py --top DVDR4
```

Replace `DVDR4` with your top-level module. The default capacitance is **2 fF** per input pin. To use a different value:

```bash
vy generate_default_input_capacitances.py --top DVDR4 --capacitance 5
```

To generate one shared file covering every module in `ver_lib/`:

```bash
vy generate_default_input_capacitances.py --all-modules --out-dir PowerConfig/shared
```

After `input_capacitances.yml` exists, build the static capacitance table for the top-level circuit:

```bash
vy init_static_capacitance.py --top DVDR4
```

`init_static_capacitance.py` reads:

- `PowerConfig/<Top>/input_capacitances.yml`
- `PowerConfig/<Top>/wiring_capacitances.yml` (creates a 5 fF default per node if missing)
- `/home/Dropbox/programming/Swift/TwosCmplt/Resources/CircuitLib/*.yml` for the `nodeSinks` fan-out data

and writes:

- `PowerConfig/<Top>/wiring_capacitances.yml` (if it did not exist)
- `PowerConfig/<Top>/capacitances.yml` with `sink_capac`, `wiring_capac`, and `total_capac` for every node in the hierarchy.

Re-run these scripts whenever:

- the circuit hierarchy tree changes,
- `input_capacitances.yml` is updated, or
- `wiring_capacitances.yml` is updated.

For a fixed hierarchy and fixed capacitance inputs, the generated `capacitances.yml` does not change.

The `capacitances.yml` produced this way still uses placeholder input
capacitances (2 fF/pin, 5 fF wiring) until it's calibrated against real SPICE
ground truth — solving for the still-uncharacterized node capacitances from
one or more SPICE Power Measurement windows. That calibration step is
automated by `solve_spice_calibration.py`, driven by a
`PowerConfig/<Top>/spice_calibration.yml` file recording the SPICE
measurements (and auto-generated as a scaffold the first time a module is
measured, if none exists yet). See `docs/Verilog_Power_Estimate.md` for the full
step-by-step procedure, that file's schema, and worked examples
(`PowerConfig/TST_DR_3X2/spice_calibration.yml`,
`PowerConfig/TST_DER_3X2/spice_calibration.yml`).

**SPICE calibration scope, for now.** `spice_calibration.yml` / `solve_spice_calibration.py` are restricted to the pre-characterized primitive standard cells declared in `lib/std28_lib/diglib28_vl.v` (e.g. `DG_TDR_6X2`, `DG_TDER_6X2`) — never to a higher-level composite circuit that merely *contains* those cells (e.g. `TST_CNTRM8`, which instantiates eight flip-flop primitives across two cell types). A calibration testbench (named `TST_<CELL>_IN` by convention) characterizes exactly one such primitive cell at a time. This is also why `known_capacitances_f`/`solve_for` node names in a calibration file are always resolved uniquely within *that one testbench's* hierarchy — a composite circuit with several instances of the same primitive (like `TST_CNTRM8`'s eight flip-flops) would make a bare node name like `STATE` ambiguous, which is a limitation of the calibration-authoring schema, not of the underlying per-instance data (each instance's node is still individually addressable by its own `circIndxs`). Other circuits may be added to the calibration scope later; until then, REGS-mode power for a composite module is only available once every primitive cell type it instantiates has been calibrated this way — see `docs/Verilog_Power_Estimate.md`'s "Shared per-cell-type capacitance reuse" section for how those already-calibrated primitive values are reused directly, without recalibrating, for REGS-mode estimates on new composite modules built from the same cell types.

## Power calculation from VCD transitions

The dynamic power of a digital CMOS circuit is dominated by the energy required to charge and discharge the capacitive loads on each node. For every node transition recorded in the VCD dump, the energy consumed is:

```text
E(node) = 0.5 × total_capac(node) × VDD²
```

Because a full cycle (one 0→1 transition followed later by one 1→0 transition) discharges and then recharges the same capacitance, the average dynamic power is usually written without the 0.5 factor when counting every logic transition:

```text
P(node) = α(node) × total_capac(node) × VDD² × f_clk
```

where `α(node)` is the switching activity factor. For this project we work directly with the observed transitions from the VCD rather than with `α` and `f_clk` separately. The change list records one event per observed edge, so the energy attributed to a single observed transition is:

```text
E_transition(node) = 0.5 × total_capac(node) × VDD²
```

Total energy over the measurement window is the sum of `E_transition` for every event in that window. This means clock-gated flip-flops — for example, flip-flops with an internal `ENBL` signal that suppresses `CLKB` when the data input is stable — only dissipate energy for the clock edges that actually occur.

Units: if `total_capac` is in femtofarads and VDD is in volts, the result is in femtojoules per transition. For relative comparisons between the original and modified circuits, keeping the result in "capacitance units × VDD²" is sufficient.

### From VCD to change list

The iVerilog simulation produces a `.vcd` file containing every value change on every dumped node. `vcd2swift.py` converts this into two YAML files:

- `*Map.yml`: maps each circuit in the hierarchy to its node list and instances.
- `*Chngs.yml`: a flat list of change events, one per VCD value change.

Each event in `*Chngs.yml` already contains the fields needed for power accounting:

```yaml
- circIndxs: [0, 0, 3]
  nodeIndx: 7
  value: 1
  updTm: 1250
  nbits: 1
  capac: 0
```

The `capac` field is initially `0`; it is overwritten by the power tool using the `capacitances.yml` table.

### Computing energy per circuit

For each change event:

1. Look up `total_capac` from `capacitances.yml` using `(circIndxs, nodeIndx)`.
2. Compute `E_transition = 0.5 × total_capac × VDD²`.
3. Add `E_transition` to the circuit identified by `circIndxs`.

Because the VCD records one event for every bit that changes, multi-bit nodes contribute once per bit transition. For example, a 16-bit bus that changes from `0x0000` to `0xFFFF` produces 16 separate change events (one per bit), each charged against the same node with the same `total_capac`.

### Hierarchical aggregation

The circuit identified by `circIndxs` is credited with every transition that occurs on one of its own internal nodes. To report power at higher levels of the hierarchy, the tool recursively adds each child's `total_power` to its parent's `total_power`:

```text
self_power(circ)   = Σ E_transition over all internal nodes of circ
total_power(circ) = self_power(circ) + Σ total_power(child)
```

This produces a tree where `self_power` shows the power dissipated locally and `total_power` shows the cumulative power of the subtree. The top-level entry gives the total power of the whole circuit under the scenario.

### Comparing original and minimized circuits

Because the modified circuit is produced by changing only leaf flip-flop primitives, the hierarchy tree is structurally identical. The comparison report pairs each `circIndxs` entry from `power_original.yml` with the same entry from `power_minimized.yml` and computes:

```text
delta_power(circ) = total_power_minimized(circ) - total_power_original(circ)
```

Positive values mean the modified circuit consumed more power; negative values mean it saved power. The report is presented in the same tree shape so the user can see where the savings come from.

## ALL vs REGS measurement modes

Digital power estimation (iVerilog/Swift) supports two measurement modes, selected per measurement rather than baked into `capacitances.yml` itself:

- **ALL mode** — the full per-node capacitance model described above: every transitioning node's `total_capac` contributes, giving the most accurate available estimate of a block's absolute power, both individually and aggregated up the hierarchy. This is the existing/default behavior and what `PowerConfig/<TopModule>/capacitances.yml` is calibrated against (e.g. `TST_DR_3X2`, where a flip-flop's `QP1`/`QN1` output charging is counted as real energy, and `STATE` is sized accordingly — see the calibration notes in `docs/plan.md`).

- **REGS mode** — used to decide which flip-flops are good candidates for replacement with a clock-gated equivalent (see `replacements.yml`/`swap_threshold` below), and to estimate the resulting power *difference*. In REGS mode, only node entries named `CLK`, `CLKB`, or `STATE` (case-insensitive) contribute to the energy sum; every other node — data inputs, resets, outputs, wiring to other blocks, supply rails — is ignored. The reasoning: a flip-flop's D/output/wiring energy is unaffected by whether its clock is internally gated, so modeling it precisely isn't needed to make the gating decision; only the clock-toggling overhead (`CLK`+`CLKB`, which occurs every period regardless of activity) versus the actual state-change activity (`STATE`) matters for that decision. But the *selected instance's own total* should still be accurate — so `STATE`'s capacitance in REGS mode is calibrated to a **different, larger value than in ALL mode**: it absorbs whatever ALL mode attributes separately to that instance's `QP1`/`QN1`/`D` (real components in ALL mode's fine-grained breakdown, but not worth tracking individually here since they don't change with gating), so that `CLK`+`CLKB`+`STATE` alone reproduces the same true per-instance power ALL mode would give for the whole enclosing block. This dual value is stored as `regs_total_capac` alongside the node's normal `total_capac` in `capacitances.yml` (see `TST_DR_3X2`'s `STATE` entry: `total_capac: 14.028125` for ALL, `regs_total_capac: 35.028125` for REGS — the 21 fF difference is exactly `D`+`QP1`+`QN1`'s combined charging energy, per Spice). **REGS mode is still not meant for comparing or summing power *across different blocks or the whole circuit*** — e.g. it doesn't model combinational logic at all — only for ranking/comparing individual flip-flop instances against each other or against their own gated variant.

Both modes read the *same* `capacitances.yml`. REGS is mostly a filter over ALL's already-calibrated table (`CLK`/`CLKB` use identical values in both modes), except `STATE`, which carries its own `regs_total_capac` override precisely because REGS intentionally drops other real contributors (`QP1`/`QN1`/`D`) that ALL mode tracks separately — `STATE` is the only node that needs a second calibrated number to keep the per-instance REGS total accurate. The filter/override is applied once, before per-transition energy accumulation, so the hierarchical dedup/aggregation logic described above is identical in both modes.

**Known limitation — shared-clock multi-flip-flop designs.** When several flip-flop instances share one clock-tree ancestor node (e.g. `DVDR4`, which has multiple sibling flip-flop scopes fed from a common `CLK` node higher in the hierarchy), measuring several of them *together* in one REGS-mode run currently causes each selected sibling to independently re-discover and charge the *same* shared ancestor capacitance, overstating the summed clock contribution roughly N-fold for N co-selected siblings. Individual per-instance REGS numbers, measured one at a time, remain valid for ranking. Until a joint-attribution fix is designed, measure REGS-mode candidates one flip-flop at a time (or in groups that don't share a clock-tree ancestor).

## Power estimation flow

The first implementation uses the **iVerilog simulator**. Verilog netlists are produced from xschem schematics, so the original and modified circuits are generated as two separate netlists.

The flow is:

1. **Netlist the original xschem schematic** → original Verilog netlist.
2. **Run iVerilog** on the original netlist with a generated testbench/spec → produces a `.vcd` file.
3. **Convert the VCD** to Swift-compatible change files using `vcd2swift.py`:
   - `<circuit_name>Map.yml`
   - `<circuit_name>Chngs.yml`
4. **Read `*Map.yml` and `*Chngs.yml`** into the Python power tool. `Map.yml` provides the hierarchical circuit tree; `Chngs.yml` provides every node transition with a `capac: 0` field.
5. **Fill in `capac`** for each change event from the `capacitances.yml` table computed during static analysis.
6. **Accumulate power** per circuit from the transitions and their capacitances.

The result is written to `PowerConfig/<TopModuleName>/power_original.yml`.

After candidate flip-flops are identified and swapped:

7. **Create a copy of the xschem schematic** in which every flip-flop symbol whose `transition_density` is below `swap_threshold` is replaced by its `replacement` symbol from `replacements.yml`.
8. **Netlist the modified schematic** → modified Verilog netlist. Because replacements are only at the leaf flip-flop level, the modified hierarchy is structurally identical to the original; only the primitive module names for the swapped flip-flops change.
9. **Re-run iVerilog** on the modified netlist with the same testbench/spec.
10. **Convert the new VCD** to `*Map.yml` / `*Chngs.yml`.
11. **Compute power again** and write `PowerConfig/<TopModuleName>/power_minimized.yml`.
12. **Compare** the two power reports in a tree view. Since the hierarchy is unchanged, the power tree structures line up directly and the comparison shows the power difference at each circuit node.

The comparison is between two complete top-level circuits — the original and the all-swapped version — so there is no per-swap revert step at this stage; the result is either "swap set reduces total power" or "it does not". Per-flip-flop revert tracking may be added later.

The Swift simulator will be supported later; the Python tool should be structured so the simulator backend is pluggable.

## Test simulations and power estimation

A set of test simulations is maintained as separate spec files in `PowerConfig/<TopModuleName>/scenarios/`. Each file is a complete waveform spec in the same format used by `wave_edit.py` / `makeTB.py` (`Constants`, `Clock`, `TimeSpcs`, etc.). New scenarios are added manually over time as the project develops.

Each scenario is identified by a name derived from its spec file stem, for example `scenarios/wakeup.yml` → scenario `wakeup`. There is no automatic bus sweep at this stage; stimulus patterns are hand-crafted.

For each scenario, the power tool runs the original circuit through the iVerilog flow (see Power estimation flow), fills in the `transition_count` and `transition_density` fields of `flip_flops.yml`, and sorts the flip-flop dictionary into two lists:

- `ff_high_to_low`: flip-flops ordered from the **highest** transition density to the **lowest**. This list is used to identify the most active flip-flops and to verify that high-activity cells are not degrading performance.
- `ff_low_to_high`: flip-flops ordered from the **lowest** transition density to the **highest**. This is the primary list used to select candidates for replacement, because low-activity flip-flops benefit most from internal clock gating.

After the original run, all flip-flops whose `transition_density` is below `swap_threshold` are replaced by their low-power equivalent in `replacements.yml`. The replacement is done **all at once** by producing a second xschem schematic in which every candidate symbol is changed to its replacement symbol. That schematic is then netlisted and re-simulated with the same scenario. Because the replacement only changes leaf flip-flop primitives, the modified hierarchy is structurally identical to the original.

During power computation, every node transition contributes power proportional to the node's total capacitance. The circuit that **contains** the transitioning node is credited with that power dissipation. Parent circuits then aggregate their own internal node-transition power plus the total power reported by every child circuit. This produces a tree-structured power report:

```yaml
power_tree:
  (0,):
    self_power: 120
    total_power: 2840
    children:
      (0, 0):
        self_power: 80
        total_power: 2720
        children:
          (0, 0, 0):
            self_power: 450
            total_power: 450
          (0, 0, 1):
            self_power: 380
            total_power: 380
```

`self_power` is the sum of transitions inside that circuit's own nodes. `total_power` is `self_power` plus the `total_power` of every child. The top-level clock (`CLK`) is treated like any other node for now.

The scenario results are written to `PowerConfig/<TopModuleName>/power_original.yml` and `PowerConfig/<TopModuleName>/power_minimized.yml`.

The same scenario set is run repeatedly while tuning the **flip-flop swap threshold**. The threshold is the transition-density value below which a flip-flop is considered a candidate for replacement. It is stored in `PowerConfig/<TopModuleName>/config.yml`:

```yaml
swap_threshold: 0.25   # transition-density below which a FF may be replaced
min_power_reduction_percent: 30
```

By running the full scenario set with different threshold values and comparing `power_original.yml` against `power_minimized.yml`, the best threshold for the design is determined experimentally. Per-flip-flop revert tracking may be added later, but the initial implementation compares only the two complete top-level circuits.

## Where the rest of this is documented

The conceptual flow is described in the sections above.

- **`docs/Verilog_Power_Estimate.md`** is the practical, step-by-step procedure for
  everything in this flow that's implemented and working today: xschem
  schematic conventions, netlisting, SPICE ground-truth measurement,
  building and calibrating `capacitances.yml` (via `spice_calibration.yml` /
  `solve_spice_calibration.py`), running the iVerilog simulation, and
  measuring digital power for a single circuit (ALL/REGS modes).
- **`docs/Power_Minimize_Remaining.md`** is the actionable checklist for what's
  *not* built yet — the input-capacitance extraction script, the
  static-analysis script that builds `flip_flops.yml`, the schematic-swap
  script, the comparison report generator, the scenario/threshold sweep, and
  validation steps for the full "swap and compare two complete circuits"
  flow described above.

This power-minimization flow deliberately uses components from three projects:

- `verilogParse` — Verilog parsing, xschem schematic/symbol handling, `vcd2swift.py`.
- `IC_Design/Testbenches/NgSpice/SimLib` — SPICE characterization templates, ngspice batch execution, and the input-capacitance ramp-measurement method.
- `Swift/TwosCmplt` — the Swift simulator and `Resources/CircuitLib/*.yml`, which provide the hierarchical `nodeSinks` data used to build the capacitance table and to guide power aggregation.

Both `docs/Power_Minimize.md` and `docs/Power_Minimize_Remaining.md` are maintained in the `verilogParse` repository and are copied into `SimLib` so both sides of the flow share the same specification.
