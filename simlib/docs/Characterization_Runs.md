# Characterization runs: results, and re-running one in run_sim_ui.py

This is the complete how-to for:
- seeing how well every characterized or verified cell did;
- finding the results that failed or came close to failing;
- re-running one of those simulations in `run_sim_ui.py`, with the same
  inputs in SPICE and iVerilog, to investigate it;
- re-characterizing an async gate after you change its schematic
  (section 4);
- comparing iVerilog and Swift on the same testbench (section 5).

The procedure that produces the results is in `docs/Library_Characterization.md`.
The plan behind this document is
`~/.claude/plans/what-does-tc-std-and-synchronous-wilkinson.md`.

## 1. See the results

```bash
vy run_record.py --list                        # every stored result, worst first
vy run_record.py --list --status FAIL --status MARGINAL
vy run_record.py --list --flow ff_equivalence  # one flow
vy run_record.py --list --cell DG_JKDEUS_7X2   # one cell
vy run_record.py --list --md                   # also write docs/CHARACTERIZATION_RESULTS.md
```

[CHARACTERIZATION_RESULTS.md](CHARACTERIZATION_RESULTS.md) is the same list
as a document. It is generated, so regenerate it with `--md` after new
runs; don't edit it.

Each row is one judged figure of one run:

| Column | Meaning |
|---|---|
| Status | **FAIL**: beyond the limit. **MARGINAL**: within 50 % of the limit (designer, 2026-10-26). **PASS**. **NO CHECK**: the flow stores no figure judged against a limit. |
| Cell, flow, case | The cell (Verilog model), the flow that ran it, and the timing case, test or testbench. |
| Figure, value, limit | What is judged, its value, and the limit it is judged against. |
| Current / STALE | **STALE** means the result no longer describes today's circuit. Either a schematic anywhere in the testbench's hierarchy changed after the result, or a Verilog model the result recorded has changed. The schematics it names are the cause. |
| Re-run | The command that reproduces the run (section 2). |

The limits and the marginal band are in `PowerConfig/result_checks.yml`.
The timing limit is taken from `PowerConfig/verification.yml`.

| Flow | Figure | Limit | MARGINAL when | Stored in |
|---|---|---|---|---|
| `ff_equivalence`, `ff_directed` (verification benches) | SPICE min slack: the time between a node's last change and the next falling clock edge | at least 2 ps | below 3 ps | `TstSchems/tb_equiv\|tb_directed/<GATED>/<CASE>/spice/results_<CASE>.yml` |
| same | SPICE logic mismatches: QP against the iVerilog STATE at each edge | 0 | — | same |
| same | iVerilog mismatches, ungated against gated twin | 0 | — | `TstSchems/tb_equiv\|tb_directed/<GATED>/<CASE>/results.yml` |
| `characterize_latch` | power error out of sample (worst of the active window and the whole run; the quiet window is reported, not judged) | 25 % | above 12.5 % | `PowerConfig/<TB>/latch_fit.yml` |
| `characterize_divider` | energy per cycle at 50 and 200 ps against 100 ps | 25 % | above 12.5 % | `TechCal/std28/sync_table.yml` |
| same | outputs correct | 0 wrong | — | same |
| `characterize_ff` (pair calibration) | none: the windows are solved exactly | — | — | `PowerConfig/<TB>/spice_calibration.yml` |

**Stale, in detail.** For each schematic in the hierarchy saved after the
result, the content is compared with its version at the result's time in
std28_lib's git history. A re-save that only rewrites xschem's version
header, or its empty sections, doesn't count as a change. A schematic git
doesn't track counts as changed.

Not listed yet:
- the async cells' check against the gate table (`vy cell_inventory.py
  --vs-gate-table`, computed but not stored);
- the gate table itself;
- the STA validation (`PowerConfig/ff_sta_validation.yml`), which judges
  the STA tool, not the circuits.

## 2. Re-run a result in run_sim_ui.py

### 2.1 The run record

A run is reproduced from its **run record**, a YAML file of about 1.2 kB.
It holds:
- the stimulus generator and its arguments (seed, phase, periods);
- the pins and the testbench nets they drive;
- the conditions: `params`, `options`, the tran step;
- the netlist and model hashes;
- a hash of the events;
- the result to reproduce.

The stimulus itself isn't kept. It is regenerated from the record and
must match the record's hash.

A verification bench's records sit beside its SPICE results, at
`TstSchems/tb_equiv/<GATED>/<CASE>/spice/run_<CASE>_<TB>.yml` (e.g.
`TstSchems/tb_equiv/DG_JKDEUS_7X2/TC_std/spice/run_TC_std_TST_JKDEUS_7X2.yml`), one per cell. If a bench has none
yet, the re-run command in the list makes them.

### 2.2 Steps

1. **Pick a row** from `vy run_record.py --list --status FAIL --status
   MARGINAL`, and copy its `re-run:` command. For example:

   ```bash
   vy run_record.py TstSchems/tb_equiv/DG_JKDEUR_7X2/TC_std --cell DG_JKDEUR_7X2 --current-circuit
   ```

   - With a bench folder and `--cell`, it writes the bench's records, then
     that cell's run.
   - With a record file, it writes that run.
   - **`--current-circuit`** appears when the row is STALE. Without it the
     command refuses, because the run's circuit no longer exists (section
     6). With it, the same inputs run on today's circuit, so the result
     may differ from the stored one.

2. **What it writes**, into `NgSpice/<TB>/`:
   - `sources.yml`: each input as the bench's PWL (1 ps ramps centred on
     the event times), the clock PULSE (high before 0, falling at every
     PER), and the supplies;
   - `VerilogSpecs/<TB>.yml`: the same events, at their times in ps, with
     the port sections `gen_verilog_tb` expects;
   - `params.yml`, `options.yml`: the run's conditions;
   - `spice_wiring.yml`: wiring capacitance off, as in the benches;
   - `tran.yml`: the run's tran step and stop (e.g. `0.5p`, `60250p`).
     `run_sim_ui.py` uses it for this testbench only, instead of the
     global setting. Simulation → Sim Params then edits this file, and its
     title shows the file's name.

   The files it replaces are first copied to
   `~/leftovers-<date>/run-record/<TB>/<run>-<time>/`, and the command
   prints how to restore them (step 6).

3. **Open it:**

   ```bash
   vy run_sim_ui.py TST_JKDEUR_7X2
   ```

4. **Run SPICE:** choose `Spice` in the simulator box, then Run.
   - A full verification run (600 periods, `save all`) takes about a
     minute and writes a raw of about 600 MB.
   - In the waveform viewer, look at CLK, the inputs, the outputs, and the
     node the row names. For example, `xff.xltch0.xtary[3].nmn1#si` is a
     transistor's internal source node, inside latch `xltch0`, inside the
     DUT `xff`.
   - Look at the edge the row names (e.g. 55300.5 ps). The slack is the
     next falling clock edge minus the time the node last came back within
     ±10 % of VDD of its value before that edge.

5. **Run iVerilog:** choose `iVerilog`, then Run. The bench judges the
   ungated cell's STATE, and the DUT's QP and QN, just before each falling
   edge.

6. **Restore** the testbench's own files when you are done:

   ```bash
   vy run_record.py --restore ~/leftovers-<date>/run-record/<TB>/<run>-<time>
   ```

   This copies the saved files back. A file that didn't exist before
   (e.g. `tran.yml`) is moved into that folder's `added/`, not deleted.

### 2.3 Checking that a re-run reproduces the original

```bash
vy run_record.py <record.yml> --check [--current-circuit]
```

This writes the run, then runs it headless through `run_sim_ui.py`'s own
Run, SPICE first and then iVerilog. It judges the run against these
criteria (designer, 2026-10-26):
- **inputs**: every source in `<TB>_tb.sp` matches the original's, each
  edge within 0.1 ps; the deck also has `save all`, `.temp` and the tran
  step and stop;
- **SPICE**: min slack within 0.25 ps of the record's, at the same node and
  edge, with 0 logic mismatches;
- **iVerilog**: QP before every falling edge equals the bench's STATE (0
  differences).

On today's circuit (`--current-circuit`), the SPICE result may
legitimately differ from the stored one. The inputs and iVerilog checks
must still pass.

## 3. What each flow can re-run today

| Flow | Re-run in run_sim_ui | Otherwise |
|---|---|---|
| `ff_equivalence` timing-case benches | yes, section 2 | — |
| `ff_directed` benches | not yet | `vy ff_spice_bench.py TstSchems/tb_directed/<G>/<CASE>` (batch; raw not kept) |
| `characterize_ff` | not yet | `vy characterize_ff.py --pair <cell>`. It runs through run_sim_ui, so its stimulus stays in `NgSpice/<TB>/` afterwards |
| `characterize_latch` | not yet | `vy characterize_latch.py <TB>` (also through run_sim_ui; the last of its two runs stays) |
| `characterize_cells` | not yet | `vy characterize_cells.py <TB>` |
| `characterize_divider` | not yet (own deck, no testbench schematic) | `vy characterize_divider.py std28 <cell>`. The decks and raws are kept in `TechCal/std28/sync/` |

The plan adds run records to these flows one at a time
(`what-does-tc-std-and-synchronous-wilkinson.md`, section 2.5).

## 4. Re-characterizing a changed async gate

For a combinational (`circuit="async"`) cell whose schematic you changed.
`<CELL>` is the symbol name, e.g. `KM_MXB4_3X1`; `<MODEL>` is the Verilog
model its symbol's `MODEL=` names (here also `KM_MXB4_3X1`). Run everything
from the SimLib folder. Worked example: KM_MXB4_3X1, 2026-10-26.

**Success** (each step says what to look for): the circuit implements the
model's function; SPICE runs to the end; the fit and the gate table are
stored; the testbench's energies agree with the gate table within 25 % on
every switching cycle (`pass`).

1. **Save the schematic** in xschem, and commit it in std28_lib
   (`~/.xschem/verilogParse/lib/std28_lib`).

2. **Read the intended function**, the cell's Verilog module, in
   `diglib28_vl.v` or in `verilogParse/ver_lib/<MODEL>.v`:

   ```bash
   grep -n "module <MODEL>" -A10 ~/.xschem/std28_lib/diglib28_vl.v ~/.xschem/verilogParse/ver_lib/<MODEL>.v
   ```

   Then trace the schematic's pull-up and pull-down paths to the
   transistors and check that they give this function. Step 7's check
   confirms it in SPICE. (KM_MXB4_3X1: two tristate inverters, A enabled
   by SN = 0 and B by SN = 1, then an inverter: OUT = SN ? B : A, the
   model's `~SN & A | SN & B`.)

3. **Is it now the same circuit as another cell?**

   ```bash
   vy cell_inventory.py --same-circuit <CELL>
   ```

   `SAME` against a characterized cell means its numbers can be reused
   (step 9) instead of re-measured.

4. **Testbench, only if the cell has none yet** (no
   `km_tb_lib/sch/TST_<CELL>.sch`):

   ```bash
   vy gen_tst_schematic.py --cells <CELL>
   ```

   This writes `TST_<CELL>.sch` and `.sym` into std28_lib's `km_tb_lib`.
   Check that the testbench places your cell, not another symbol of the
   same model (`XCELL ... <CELL>` in its netlist). A cell that already has
   a testbench picks up your change by itself, because the testbench
   places the symbol, so skip this step.

5. **SPICE, fit and leakage:**

   ```bash
   vy characterize_cells.py TST_<CELL>
   ```

   - **Look for:** `OK` and the number of periods.
   - **Stored:** `PowerConfig/TST_<CELL>/` (transition energies, classes,
     leakage), and the cell's entry in `PowerConfig/_cell_capacitances.yml`
     (classes or toggle energies, input pin capacitances, leakage).

   **A cell whose model has other characterized cells** (KM_HADDRC of
   HADDRC): step 5 refits all of the model's cells on one shared set of
   classes (docs/Library_Characterization.md, "One set of classes per model").
   It needs each of those cells' characterization runs; if one was replaced
   by a later run, the fit stops and names the testbench to re-run with
   `vy characterize_cells.py <TB>`.

6. **Only if step 5 warns `capacitances.yml rebuild failed`**, which
   happens for a new testbench: run its iVerilog pipeline once, then fit
   again.

   ```bash
   vy run_sim_ui.py TST_<CELL>      # choose iVerilog, Run once, close
   vy characterize_cell_power.py --top TST_<CELL> --auto
   ```

   Read the class table it prints: the spread column should be small
   (KM_MXB4_3X1: mostly 0-4 %).

7. **Gate table.** If `<CELL>` isn't under `table_cells` in
   `TechCal/gate_line.yml`, add it to a group. If its name matches no
   pattern in `FUNCS` in `check_gate_table.py`, add its function there,
   with the inputs in the schematic's pin order. Then:

   ```bash
   vy gate_line.py std28 <CELL> --all          # 30 s to 2 min; replaces only this cell's entry
   vy check_gate_table.py std28 <CELL>         # Issues must be "none"
   ```

   "none" means every transition switches the outputs as the function
   says (the SPICE check of step 2).

8. **Validate the characterization against the gate table:**

   ```bash
   vy cell_inventory.py --vs-gate-table TST_<CELL>
   ```

   The last line judges the switching cycles and must end in `pass`
   (KM_MXB4_3X1: +1.5 % median, +2.4 % worst). Cycles where no output
   switches have tiny energies (around 0.1 fF against about 13 fF), so
   their large percentages aren't judged.

9. **Cells that share its model.** For each other symbol with the same
   `MODEL=` that step 3 or this command finds `SAME`:

   ```bash
   vy cell_inventory.py --same-circuit <OTHER_CELL> --apply
   ```

   This records it in `PowerConfig/cell_equivalents.yml`; it then takes
   `<CELL>`'s numbers (KM_MXB4_3X1: diglib28's MXB4_3X1). A shared model
   that is **not** the same circuit needs a testbench of its own (steps
   4-8 for that cell).

10. **Update the documents:**

    ```bash
    vy cell_inventory.py --md        # docs/CELL_COVERAGE.md
    ```

    Paste step 7's table row into the gate table in docs/StaticAnalysis_101.md
    §2.5, with a note if the circuit is new.

11. **Commit** SimLib (results, gate table, documents), and std28_lib (the
    schematic, and the testbench if step 4 made one).

**A differential cell** (combined pins such as `DP,DN`, `QP,QN`; worked
example KM_ENBL_BFR2A, 2026-10-26). The steps are the same, with these
additions (designer: no splitters; each pin of a pair has its own IDL_INV1
driver, the two drivers' inputs complementary):

- **Step 4:** `gen_tst_schematic.py --cells <CELL>` splits each combined
  pin. Each input part gets its own driver and stimulus pin (`DPN`, `DNN`,
  `ENPN`, `ENNN`), the cell's pin keeps its combined label, and each output
  part gets a dummy load. (`--all-async` still skips combined pins, so the
  deferred differential cells get no testbench by accident.)
- **Before step 5:** name the pairs in `characterize_cells.yml`, under
  `stimulus`, by the Verilog model:
  `ENBL_BFRC: {complements: [[DP, DN], [ENP, ENN]]}`. The stimulus is then
  generated over the true pins only, and each complement is its partner's
  inverse at every edge. Step 5 prints `complements DPN/DNN,ENPN/ENNN`, and
  warns that the illegal vectors (DP = DN) were never seen; that is
  expected.
- **Step 7:** also add the pairs to `complements` in
  `TechCal/gate_line.yml` (`KM_ENBL_BFR2A: {DN: DP, ENN: ENP}`). The table
  is keyed on the true pins (`DP ENP`), so the function in `FUNCS` takes
  those (`QP = DP & ENP`).
- **Step 8** compares like with like: the testbench's drivers and the gate
  table's both switch the two pins of a pair at the same instant
  (KM_ENBL_BFR2A: -0.6 % median, -0.9 % worst).

**Known gap:** the iVerilog power model (`PWR_<MODEL>`, made by
`gen_pwr_model.py` in step 5 or 6) is only generated for models in
`diglib28_vl.v`. A model in `verilogParse/ver_lib/` (KM_MXB4_3X1) gets the
warning `no iVerilog power model`; Swift still uses its class model.

## 5. Comparing the two simulators (iVerilog and Swift)

`run_sim_ui.py` runs digital simulations in iVerilog or Swift. To check
that both give the same results (plan `~/.claude/plans/swift-compatibility.md`):

```bash
vy sim_compare.py TST_NAND2_2X1 TST_HADDRC       # a verdict per testbench
vy sim_compare.py --all-characterization --md    # every characterization testbench,
                                                 # and write docs/SWIFT_COMPATIBILITY.md
vy sim_compare.py --update TST_CMPL12 TST_NAB_C   # rerun these, keep the other results,
                                                 # rewrite docs/SWIFT_COMPATIBILITY.md
```

Each testbench runs headless through `run_sim_ui.py`, first in iVerilog,
then in Swift, with the same spec. Both change lists are loaded the way the
power estimate loads them. The verdict uses the designer's criteria
(2026-10-27):

| Verdict | Meaning |
|---|---|
| **PASS** | Every node's value just before each period boundary is the same in both, and so is every node's number of real changes. |
| **GLITCH-ONLY** | The values agree, but change counts differ by pulses within a period. iVerilog keeps glitches that Swift drops (TST_HADDRC: 0.9 ps pulses on SUM). Not a failure. |
| **FAIL** | A value differs (the first one is shown: period, scope, node, both values), or the ALL power estimate differs by more than 25 %. |
| **CRASH** / **HANG** | A simulator exited with an error, produced no change list, or ran past the timeout. |

- **What isn't judged:** the first period, where iVerilog's start-up
  unknowns (x, which vcd2swift writes as 0) resolve.
- **Where the details are:** the printed lines name the nodes whose
  change counts differ and the periods where they do, with each
  simulator's changes. All results are in
  `PowerConfig/sim_compare_results.yml`. The settings (timeout, sample
  point, power tolerance) are in `PowerConfig/sim_compare.yml`.
- **The designer's setting is kept:** a headless run doesn't change
  `simulator:` in `verilogParse/parse_verilog.cfg`.
- **One stimulus, from the iVerilog spec** (designer, 2026-10-27). Each
  simulator has its own spec file: iVerilog
  `NgSpice/<TB>/VerilogSpecs/<TB>.yml`, Swift
  `TwosCmplt/Resources/SimSpcs/<TB>.yml`. Before every Swift run, if the
  Swift spec gives other stimulus, its `Constants`, `Clock`, `FinishTime`
  and `TimeSpcs` are replaced by the iVerilog spec's (a section the
  iVerilog spec lacks is removed), and the old Swift spec is kept in
  `~/leftovers-<date>/spec-sync/<TB>/`. Nothing is copied the other way, so
  edit the stimulus in the iVerilog spec. Any difference left after a run
  is reported as **SPEC-DRIFT**.
- **One run interactively:** open the testbench (`vy run_sim_ui.py <TB>`),
  choose iVerilog or Swift, and Run. Both write the same change-list
  layout, so Measure and the Power Hierarchy report work with either.

## 6. Troubleshooting

- **"changed since the run: TST_X netlist"**: the testbench's circuit, or
  a subcell's, changed after the run. `--list` names the schematics. The
  original run can't be rebuilt. Add `--current-circuit` to run the same
  inputs on today's circuit.
- **"the regenerated events differ from the record's"**: the stimulus
  generator (e.g. `ff_equivalence.tc_events`) changed after the record was
  written. Nothing is written.
- **iVerilog differs on many edges**: check the log for
  `[gen_verilog_tb] ... out of sync ... regenerating`. When a spec's port
  sections don't match the module's ports, `gen_verilog_tb` rebuilds the
  spec, and can drop the stimulus. `run_record.py` writes those sections;
  if the schematic's ports have changed, regenerate the run.
- **Sim Params doesn't change the global tran setting**: the testbench has
  its own `tran.yml` (step 2). Restore (step 6) to go back to the global
  setting.

## 7. Files

| File | What |
|---|---|
| `run_record.py` | run records, regeneration, `--check`, `--list`, `--restore` |
| `lib/run_results.py` | reads each flow's stored results into rows; staleness |
| `PowerConfig/result_checks.yml` | limits, the marginal band, docs/CHARACTERIZATION_RESULTS.md's text |
| `docs/CHARACTERIZATION_RESULTS.md` | the generated list |
| `ff_spice_bench.py` | the verification bench's SPICE half; `pwl_points`, `pin_waves`, `cell_nets` are shared with `run_record.py` |
| `run_sim_ui.py` | `analysis_params`: a testbench's `tran.yml` |
