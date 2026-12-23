# Swift power simulation

> **Consolidated into [`Power_Estimation.md`](Power_Estimation.md) (§11)**
> on 2026-10-15. This file is kept for reference; where the two differ,
> `docs/Power_Estimation.md` is current.
>
> For async (combinational) cells, the approach is now `docs/Power_Estimation.md`
> §7 (2026-10-23): energy per input transition from the gate table, linear in
> each output's load. What this file says about async cells describes the
> earlier toggle and class models.

The goal is to give the Swift simulator (TwosCmplt) a digital power estimate
that matches iVerilog's, and through it SPICE. Like iVerilog, it should use
transition-class `E_*` energy nodes for async cells. Implemented 2026-10-14.
The procedure and file reference are in docs/Verilog_Power_Estimate.md, under
"Async cells → Swift simulator".

## Why not hook `setNode` in Swift (the first draft, kept in the appendix)

The first draft classified every node update inside `Circuit.setNode` and
injected `E_<inst>_<class>` events into `Glbls.nodeChngs`. That wouldn't
match:

1. **Classes are whole-vector changes between two samples.**
   - The calibration (`classify()`) and the Verilog power models compare the
     input vector sampled at `(k+0.8)·PER` with the one a period earlier.
   - Per-update classification would split a two-input change into two
     one-input ones. For example, FADDR `E_G2FH` at 40.9 µW would become
     2 × `E_S1` at 9.9 µW.
   - It would also count glitches.
2. **The estimator finds E_ nodes by bare class name in the cell type's
   *Map* entry** (`_power_model_node_caps`). Swift's Map comes from
   `CircDef.nodes`, so virtual nodes never appear in it.
3. **Specs aren't stored under `PowerConfig/<Top>/`.** They live in the
   characterization testbench's folder and are keyed by `cell:`.
4. **Swift's dump didn't fit the estimator at all,** even for flip-flops:

   | | iVerilog (vcd2swift) | Swift |
   |---|---|---|
   | Files | `TB_<M>Map/Chngs.json` | `<M>Map/Chngs.json` |
   | Root | TB `(0,)`, DUT `(0,0)` | DUT `[0]` |
   | Time | PER units | ps |
   | `id_code` (net identity) | yes | no |
   | t=0 snapshot | yes | real changes only |

   Effects of these differences:
   - `capacitances.yml` keys were off by one level.
   - The DUT's own events were dropped as the "TB wrapper".
   - Without `id_code`, the shared-net dedupe was lost.
   - Each net's first real transition was skipped as the "initial dump".

## Design: Python post-processing, no Swift changes

- **`lib/swift_tb.py`** rewrites Swift's dump in vcd2swift's TB layout and
  writes it as `SW_TB_<M>Map/Chngs.json`.
  - **Map:** `vcd2swift.build_map()` builds it from the same CircuitLib, and
    the adapter checks it against Swift's own Map.
  - **circIndxs:** prefixed with `0`.
  - **Time:** converted to PER.
  - **`id_code`:** a union-find over the instance port connections in
    CircuitLib.
  - **Snapshot:** a t=0 value-0 record for every node, written before its
    first change.
- **`lib/pwr_events.py`** synthesizes the `E_*` events of the
  `power_models.yml` cells from each instance's input-port events. It works
  step for step like the generated Verilog model, and calls the same
  `classify()` (now in `lib/pwr_classes.py`) that the SPICE calibration uses.
- **`run_sim_ui.py`, `_load_digital_chngs`:** the Swift branch runs both, and
  the rest of the estimator is unchanged.

Doing the work in Python has several benefits:
- The class predicates are never translated into Swift, so the two
  implementations can't drift apart.
- It adds no cost to the simulator's hot path.
- It doesn't need a YAML loader in Swift.
- The synthesizer is simulator-agnostic, so it can later replace the
  iVerilog cell swap too.

## Verification (2026-10-14)

- **Synthesizer vs Verilog power models.** Run on the swapped iVerilog
  dumps, the synthesized events match the models' own `E_*` events event for
  event:

  | Testbench | `E_*` events |
  |---|---|
  | TST_HADDRA | 89 |
  | TST_HADDRB | 100 |
  | TST_HADDRC | 102 |
  | TST_FADDR_3X2 (manual `when` predicates) | 114 |

- **TST_HADDRC, Swift vs iVerilog.** Every node's transition count in a
  120-period window matches. The power over 128 periods is identical:

  | Instance | ALL | REGS |
  |---|---|---|
  | HADDR | 12.9147 µW | 9.7407 µW |
  | VDUT | 16.9693 µW | 9.7407 µW |

- **TST_FADDR_3X2, Swift vs iVerilog.** The `E_*` energy is identical (REGS
  12.2218 µW). ALL mode differs:

  | Instance | Swift ALL | iVerilog ALL | SPICE |
  |---|---|---|---|
  | FADDR | 17.67 µW | 18.80 µW | 17.72 µW |

  The only node that differs is `SUM`: 58 edges in Swift, 81 in iVerilog.
  iVerilog's specify delays produce SUM glitches that Swift doesn't.
- **Unit tests:** `vy -m unittest tests/test_swift_power.py`.

## Open issues

- **No flip-flop testbench runs in Swift today**, so the layout fix for
  sync cells (REGS mode, `capacitances.yml` keys) hasn't been compared
  against iVerilog yet.
  - TST_CNTRM8 and TST_CNTR8G stop with `Circuit.swift:618: Evaluation
    order not determined`.
  - TST_DR_3X2 stops with `Sim.swift:890: Unknown node name chngs`. The
    Verilog `integer chngs` counter isn't a Swift node.
- **The Swift spec for TST_FADDR_3X2 (`Resources/SimSpcs/`) is an August
  stub with no stimulus.** The FADDR check above ran against a Swift-format
  copy of the iVerilog spec.
- **A port tied to a bit-select, part-select or concatenation keeps its own
  `id_code`.** Its events aren't deduplicated with the parent net's.
- **Optional:** use `pwr_events` for iVerilog too, and retire
  `makeTB --power-models` and `pwr_diglib28_vl.v`.

## Appendix: original draft (superseded)

### Plan: Swift Power Simulation Integration (`docs/SwiftPowerSim.md`)

#### Context
Power estimation in the SimLib toolset relies on counting transitions of "energy nodes" ($E\_*$) in the simulation activity file (`Chngs.json`). In iVerilog, these nodes are generated by "swapping" standard cells with Verilog power models. The Swift simulator (`TwosCmplt`), however, simulates the original circuit logic and does not support this cell-swapping mechanism, resulting in zero energy nodes and failed power estimates.

To resolve this, we must implement the transition-class logic directly within the Swift simulator's execution engine.

#### Implementation Strategy

The goal is to intercept every node update in the Swift simulator and, if it matches a calibrated power class, inject a virtual transition event into the global change list.

##### 1. Power Spec Loading
We need a mechanism to load the `power_classes.yml` specifications into the Swift simulator.
- **New Utility**: Create `PowerEvaluator.swift`.
- **Functionality**:
    - Load `PowerConfig/<Top>/power_classes.yml`.
    - Map cell types to their respective power classes and the predicates (conditions) that trigger them.
    - Provide a function: `evaluateTransition(cellType: String, nodeName: String, prevVal: Int, newVal: Int) -> [String]`.

##### 2. Injecting Energy Events in the Hot Path
The "hot path" for all signal changes in the Swift simulator is the `setNode` family of functions in `Circuit.swift`.

**Modifications to `Circuit.setNode`, `setNodeBit`, and `setNodeBits`**:
For every node update that actually changes the value:
1. **Identify Instance**: Use the node's index to find the owning cell instance and its module type.
2. **Evaluate**: Call `PowerEvaluator.evaluateTransition` with the current transition.
3. **Inject Virtual Event**: For each matching power class:
    - Construct a virtual node name: `E_{instanceName}_{className}`.
    - Append a transition to `Glbls.nodeChngs` for this virtual node at the current simulation time.

Since `saveNodeChngs` in `WaveDisplay.swift` simply dumps `Glbls.nodeChngs` to `Chngs.json`, these virtual events will automatically be exported without further changes to the file-saving logic.

##### 3. Data Flow Alignment
The resulting `Chngs.json` will now contain:
- Real circuit node transitions (for waveform viewing).
- Virtual $E\_*$ node transitions (for power estimation).

The existing SimLib UI (`run_sim_ui.py`) already knows how to parse $E\_*$ nodes, so the power reports will be generated automatically.

#### Critical Files to Modify
- `/home/Dropbox/programming/Swift/TwosCmplt/Sources/TwosCmplt/Circuit.swift`: Implement the intercept logic in `setNode` and its variants.
- `/home/Dropbox/programming/Swift/TwosCmplt/Sources/TwosCmplt/WaveDisplay.swift`: (Verify) Ensure `saveNodeChngs` remains transparent to virtual nodes.
- **New File**: `/home/Dropbox/programming/Swift/TwosCmplt/Sources/TwosCmplt/PowerEvaluator.swift`: Handle YAML parsing and predicate evaluation.

#### Verification Plan
1. **Activity Dump Verification**: Run a Swift simulation and inspect `Chngs.json`. Confirm that it now contains entries for nodes starting with `E_`.
2. **End-to-End UI Test**: 
    - Run Swift simulation $\rightarrow$ Open SimLib UI $\rightarrow$ "Estimate Power".
    - Verify that the "no switching energy found" error is gone and non-zero power values are produced.
3. **Parity Check**: Compare the Swift power results with the iVerilog results for the same testbench. They should be nearly identical, as they both use the same `power_classes.yml` logic.
