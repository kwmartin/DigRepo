# Plan: Power estimation after a digital simulation

> **Consolidated into [`Power_Estimation.md`](Power_Estimation.md) (§1, §10, §12)**
> on 2026-10-15. This section is kept for reference; where the two differ,
> `docs/Power_Estimation.md` is current.
>
> For async (combinational) cells, the approach is now `docs/Power_Estimation.md`
> §7 (2026-10-23): energy per input transition from the gate table, linear in
> each output's load. What this file says about async cells describes the
> earlier toggle and class models.

## Goal

Add a power-estimation path to the **Measure ▾ → Power…** dropdown that works after an **iVerilog** or **Swift** digital simulation. It must use the same selection interface (circuits, start time, N periods) as the existing SPICE power measurement, and it must compute power using the capacitance-based method from `docs/Power_Minimize.md`.

## Assumptions

- The digital simulation has been run with the top circuit dumped, so a value-change dump exists:
  - **iVerilog**: a `.vcd` file in `~/.xschem/simulations/<module>_tb.vcd`.
  - **Swift**: `<module>Map.yml` and `<module>Chngs.yml` in the Swift `DumpDir`.
- `PowerConfig/<Top>/input_capacitances.yml` and `PowerConfig/<Top>/capacitances.yml` already exist.
- Energy per transition is `E = total_capac(node) × VDD²`.
- The `Chngs.yml` event times (`updTm`) are in **PER units**.

## UI changes

### 1. Make the **Power…** action digital-aware

Currently `_on_measure_power()` checks `self._raw_file_guard()` and assumes a SPICE `.raw` file. Change it to branch:

- If **Simulator:** is `Spice` → existing SPICE power measurement.
- If **Simulator:** is `iVerilog` or `Swift` → new digital power measurement.

### 2. Reuse the circuit-selection dialog

Reuse `PowerMeasDialog` with one change for digital mode:

- In SPICE mode, circuits without active supply/behavioral probes are greyed out.
- In digital mode, **all direct children of the DUT are enabled**, because power comes from node transitions rather than from injected probes.
- Pre-check the DUT itself and all children, or remember the last selection via `_power_meas_prefs`.
- Keep the same **Start after** and **N periods** fields.

If the hierarchy tree is the Verilog tree (`self._top` = `SubcktInfo` built from `.mod` files), the dialog can list instances exactly as it does today using `inst_path` strings like `xdut.DE1`.

### 3. Map selected `inst_path`s to `circIndxs`

Add a helper that converts an `inst_path` (e.g. `xdut`, `xdut.DE1`, `xdut.DE1.XLAT`) into the CircuitLib-style `circIndxs` tuple used by `capacitances.yml` and `Chngs.yml`:

- `xdut` → `(0, 0)`
- `xdut.DE1` → `(0, 0, <child_index>)`

Implementation:

- Walk the parent module's `behav_blcks` from the `.mod`/CircuitLib YAML.
- Match the child instance by **name**; its list index is the `circIndxs` child index.
- Recurse to build the full tuple.
- Cache the result in a dictionary so the lookup is cheap.

Place this helper in `lib/power_utils.py` or in `run_sim_ui.py` next to the existing hierarchy builders.

## Computation

### 4. Obtain the change event list

#### iVerilog path

If the last simulation was iVerilog:

- Locate the VCD: `~/.xschem/simulations/<module>_tb.vcd`.
- Read the spec YAML to get `PER` in picoseconds.
- Call `vcd2swift.convert(vcd_path, module_name, f'TB_{module_name}', dump_dir, per_value_ps)`.
- This produces `TB_<module>Map.yml` and `TB_<module>Chngs.yml` in the Swift `DumpDir`.

#### Swift path

If the last simulation was Swift:

- The `Map.yml`/`Chngs.yml` files already exist in `DumpDir` as `<module>Map.yml` / `<module>Chngs.yml`.
- If they are missing, warn the user to re-run the simulation.

### 5. Determine the measurement window

- Read `PER` from the simulation spec (or fall back to `glbls.Per`).
- Convert **Start after** to PER units:
  - `PER` → value is already in periods.
  - `ps`/`ns`/`µs` → divide by `PER_seconds`.
- `t_start_PER = start_after`.
- `t_end_PER = t_start_PER + n_periods`.

### 6. Look up capacitances

- Load `PowerConfig/<Top>/capacitances.yml`.
- Build a lookup: `{(tuple(circIndxs), nodeIndx): total_capac}`.

### 7. Accumulate energy per circuit

For each event in `Chngs.yml` whose `updTm` falls inside `[t_start_PER, t_end_PER]`:

1. Look up `total_capac` using `(tuple(event['circIndxs']), event['nodeIndx'])`.
2. `E = total_capac × VDD²`.
3. Add `E` to the scope identified by `event['circIndxs']`.

Then, for each selected circuit, compute its subtree energy:

- `self_energy[circIndxs]` = sum of `E` for that exact scope.
- `total_energy[circIndxs]` = `self_energy[circIndxs]` + sum of `total_energy[child]` for every child scope whose index tuple starts with `circIndxs`.

This matches the hierarchical aggregation in `docs/Power_Minimize.md`.

### 8. Convert to display units

For each selected circuit:

- `energy_j = total_energy × 1e-15` (fF·V² → joules).
- `window_s = n_periods × PER_s`.
- `pwr_w = energy_j / window_s`.

Re-use `_show_supply_results()` for display. Since digital power has no supply current, map:

- `I-Avg (µA)` → `energy / window / VDD` converted to µA (or hide the column).
- `Pwr (µW)` → actual average power.
- `Ceq (fF)` → total switched capacitance (`energy / VDD²`) in fF.

Alternatively, create a minimal new table dialog that shows **Circuit | Energy (fJ) | Power (µW) | Ceq (fF)**.

### 9. Persist results

Store results in `Measurements.yml` under category `'power_digital'` using `_save_measurement()`:

```yaml
power_digital:
  DVDR4 (3.00–5.00 PER):
    circuit: DVDR4
    simulator: iVerilog
    energy_j: 1.23e-12
    pwr_w: 6.15e-07
    ceq_f: 1538.0
    vdd_v: 0.8
    t_start_per: 3.0
    t_end_per: 5.0
    n_periods: 2.0
    raw_file: TB_DVDR4Chngs.yml
```

Also store the transient result in `glbls.supply_meas_results` and `glbls.supply_meas_window` so **Disp Meas ▾ → Display Pwr** can re-show it.

## Files to touch

| File | Change |
|------|--------|
| `run_sim_ui.py` | Branch `_on_measure_power()`; add `_on_measure_power_digital()`; add `_compute_power_from_digital()`; store last digital result paths; optionally adjust `PowerMeasDialog` for digital mode. |
| `lib/power_utils.py` | Add `inst_path_to_circ_indxs()` helper; add a generic scope-energy aggregation helper if useful. |
| `docs/Power_Minimize.md` / `docs/Power_Minimize_Remaining.md` | Document the new UI-driven digital power measurement. |

## Test plan

1. Run `vy run_sim_ui.py TST_DER_3X2`, set **Simulator:** to **iVerilog**, and run the simulation.
2. Click **Measure ▾ → Power…**.
3. Select `TST_DER_3X2` and `DE1`, set **Start after:** `1.9 PER`, **N periods:** `2`.
4. Verify the power dialog shows non-zero energy and power.
5. Switch to **Swift** and repeat; verify the same approximate numbers.
6. Compare with SPICE-mode power measurement on the same circuit to ensure the interfaces look consistent.

## Open questions / decisions

1. **VDD value for digital mode**: SPICE gets `VDD` from `self._params`. For digital, derive it from the same `self._params` (the symbol parameters), or add a default of `0.8 V` if missing.
2. **Column visibility**: Should the digital power dialog hide the I-Avg column or fill it with `energy / (VDD × window)` to keep the layout identical?
3. **Selection depth**: Should the dialog show only direct children (like SPICE) or allow selecting any depth of the hierarchy?
4. **iVerilog conversion caching**: Should `vcd2swift.convert()` be run every time **Power…** is clicked, or only if the VCD is newer than the existing `Chngs.yml`?

## Implementation status

Implemented on 2026-08-10:
- Added `inst_path_to_circ_indxs()` to `lib/power_utils.py`.
- Extended `PowerMeasDialog` with `mode='digital'` and reused it for iVerilog/Swift.
- Added `_compute_power_from_digital()` in `run_sim_ui.py`, including iVerilog VCD conversion, Swift-native `Chngs.yml` time normalisation, and hierarchical energy aggregation.
- Persisted last Verilog run state (module, simulator, specs path) so the power measurement can locate the dump.
- Fixed the iVerilog/Swift run flow in `run_sim_ui.py`: switching the simulator no longer blocks with a "Verilog hierarchy not found" dialog when `.mod` files are missing. Run Simulation now proceeds to `_on_run_verilog`, which generates the netlist, runs the parse_verilog pipeline (creating the `.mod` files), and then builds the Verilog hierarchy tree.
- Fixed a first-run / missing-specs path in `_on_run_verilog`: the review dialog now opens (with `--auto`) when no `Resources/{SimSpcs,IVerilogSpcs}/<module>.yml` exists, generating both the specs YAML and the `TB_<module>.v` template that `makeTB.py` requires.
- Synchronised `parse_verilog.cfg` `simulator:` with the UI simulator choice: `_on_simulator_changed()` writes `iVerilog` or `Swift` to `/home/martin/.xschem/verilogParse/parse_verilog.cfg`, and `_on_run_verilog()` does the same when an explicit simulator is passed, so `gen_verilog_tb.py` uses the correct output paths and review defaults.
- Renamed hierarchy-tree context-menu item "Probe Supply Current" → "Probe Power" and made it work in iVerilog/Swift mode: it now adds/removes the instance from `_digital_power_selections`, pre-checks those circuits in the digital `PowerMeasDialog`, and clears the selection set when switching back to Spice or clicking Cancel Measurements.
- Created `PowerConfig/TST_DR_3X2/input_capacitances.yml`, `wiring_capacitances.yml`, and `capacitances.yml` using the static-capacitance methodology; set the DG_DR_3X2 internal-node totals to match the requested per-change power at the current SimLib parameters (`VDD = 0.8 V`, `PER = 100 ps`).
- Corrected the digital power formula to use the standard `0.5 × C × VDD²` per transition. Because the VCD/change-list records one event per observed edge, summing per-edge energy over the measurement window gives the total energy, which divided by the window gives average power. This makes clock-node power scale correctly even when gating (e.g. `ENBL=0` in flip-flops with enable) suppresses clock edges: only actual toggles are counted.
- Recomputed the DG_DR_3X2 node totals for `TST_DR_3X2` with the 0.5 factor:
  - `CLKB` total capacitance = **11.0 fF** → **35.2 µW per edge**, **70.4 µW per clock period** when toggling.
  - `STATE` total capacitance = **35.68 fF** → **114.16 µW per change**.
- Updated `lib/power_utils.py` `instance_blocks()` to recognise `kind: async` / `kind: sync` blocks as hierarchical instances, so behavioural standard-cell hierarchies (e.g. `TST_DR_3X2`) are traversed correctly by `walk_hierarchy()` and `inst_path_to_circ_indxs()`.

- Corrected the `TST_DER_3X2` calibration after comparing with Spice. The earlier values reused the `DG_DR_3X2` clock-driver target; `DG_DER_3X2` has a gated clock driver and a different energy split:
  - `CLKB` total capacitance = **8.1 fF** → **25.92 µW per edge** = **51.83 µW per clock period** when toggling.
  - `STATE` total capacitance = **44.09 fF** → **141.09 µW per change**. This effective capacitance represents the entire data-path energy of one state change (latch + output driver + output load), so the `QP1`/`QN1` output nodes are set to **0 fF** to avoid double-counting.
  - `ENBL` total capacitance = **0.0 fF**; its energy is represented by the gated `CLKB` edges.
  - `CLK` input capacitance = **0.48125 fF** (unchanged).
- Verified against the change list for `DE1`:
  - `3.0–5.0 PER` (transitioning): `CLK` 4 edges + `CLKB` 4 edges + `STATE` 2 edges = **196.01 µW** (matches Spice 196.00 µW).
  - `7.2–9.2 PER` (truly quiet): `CLK` 4 edges only = **3.08 µW** (matches Spice 3.08 µW).
  - `8.0–10.0 PER` is **not** a quiet window even though `D` appears idle for most of it. The testbench sets `D = 1` at `9.1*PER`; because `STATE` was `0`, `ENBL` becomes `1` at the next clock edge (`9.5*PER`), producing one extra `CLKB` pulse. The resulting power is **16.04 µW**, not 3.08 µW. Any "not transitioning" comparison window must avoid a `D` change and its resulting `CLKB`/`STATE` pulse.
- Updated `docs/Power_Minimize.md` and `docs/Power_Minimize_Remaining.md` to state the correct per-transition energy formula (`E = 0.5 × C × VDD²`) and to note that gated clocks only pay for actual toggles.

Next: verify the calibrated numbers by re-running **Measure → Power** on `TST_DER_3X2`, then extend the calibration flow to `DVDR4`.

---

# Plan: Refactor input-signal editing UI

## Goal

Replace the single **Edit Sigs…** button in the Main Simulation Interface with a dropdown (`Edit ▾`) that offers two actions:

- **Edit Sigs** — open the existing signal-settings dialog (the one currently titled *Run Generated Settings* for iVerilog/Swift, and the SPICE `SourcesDialog`).
- **Edit Waves** — open the waveform editor directly, bypassing the review dialog.

In **Spice** mode, the waveform editor must be usable to draw digital input waveforms; when **Save Inputs** is clicked, those waveforms are converted to per-port PWL sources, the SPICE testbench is updated, and the editor closes.

## Files to touch

| File | Change |
|------|--------|
| `run_sim_ui.py` | Replace the `Edit Sigs…` pushbutton with a `QToolButton` dropdown; add `_on_edit_signals()` and `_on_edit_waves()`; add helpers to build a temporary Spice waveform spec and convert the saved spec back to PWL sources. |
| `gen_verilog_tb.py` | Rename the review dialog title to **Edit Input Signals** and its `Close` button to **Save Inputs**; make Save Inputs explicitly save and close. |
| `wave_display.py` (TwosCmplt/tools) | Add a `--close-on-save` flag so the standalone waveform editor can save and exit in one click (used only by the Spice path). |

## Detailed design

### 1. Main Simulation Interface button

The bottom bar currently creates:

```python
sources_btn = QPushButton('Edit Sigs…')
sources_btn.clicked.connect(self._on_sources)
```

Replace it with the same `QToolButton` + `QMenu` pattern already used for **Measure ▾** and **Disp Meas ▾**:

```python
sources_btn = QToolButton()
sources_btn.setText('Edit ▾')
sources_btn.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
sources_menu = QMenu(sources_btn)
sources_menu.addAction('Edit Sigs', self._on_edit_signals)
sources_menu.addAction('Edit Waves', self._on_edit_waves)
sources_btn.setMenu(sources_menu)
self._sources_menu = sources_menu   # keep Python ref to prevent GC
```

### 2. Edit Sigs

- **iVerilog / Swift**: keep the existing `_on_edit_verilog()` flow. The external review dialog will be renamed (see `gen_verilog_tb.py` change).
- **Spice**: open `SourcesDialog`, but set its window title to **Edit Input Signals** and rename the OK button to **Save Inputs**. Behaviour stays the same: accept writes the source specs back to `sources.yml` / `parsed_tb`.

### 3. Edit Waves — iVerilog / Swift

Reuse the same prerequisites as `_on_edit_verilog()`:

1. Generate / locate the top-level Verilog netlist.
2. Run the parse pipeline once (`--ensure-pipeline`).
3. Ensure the specs file exists (`_ensure_specs_file`).

Then launch the standalone waveform editor directly:

```bash
vy /home/Dropbox/programming/Swift/TwosCmplt/tools/wave_display.py \
   --config /home/Dropbox/programming/Swift/TwosCmplt/Config.yaml \
   --edit <module_name> \
   --spec <path_to_specs.yml>
```

No `--close-on-save` is passed here, so the editor keeps its current behaviour: **Save Inputs** writes the spec and stays open.

### 4. Edit Waves — Spice

Spice has no TwosCmplt spec file, so SimLib must build a temporary one from the current `_source_vals`, launch the editor, and convert the saved result back to PWL sources.

#### 4a Build the temporary spec

Create `proj_dir/_spice_wave_inputs.yml` containing:

- `generated: true` — required by `wave_display.py` so the editor will save it.
- `Constants: [['PER', per_ps]]` where `per_ps = glbls.Per * 1e12`.
- `FinishTime`: based on the current transient `tstop`.
- `Clock`: one entry for each input port whose current spec is a clock `PULSE`. This lets the editor render it as a clock wave and toggle its start value.
- `TimeSpcs`: one initial entry at `t=0` for every other input port, plus any transitions reconstructed from existing PWL points.

Power rails (VDD/VSS) and output ports are excluded. Multi-bit input ports will be skipped for now because the waveform editor works on single-bit waves.

#### 4b Launch and close-on-save

Launch with a minimal temporary `Config.yaml` (so `wave_display.py` does not try to sync changes to the iVerilog specs directory) and pass `--close-on-save`:

```bash
vy .../wave_display.py --config <tmp_cfg> --edit <sym_name> --spec <tmp_spec> --close-on-save
```

SimLib keeps the `QProcess`. When the process exits, `_on_spice_wave_editor_finished()` reads the saved spec.

#### 4c Convert saved spec back to SPICE sources

1. For every port represented in the saved `Clock` section, build a `PULSE` source spec (`v1`/`v2` from the clock’s start value, `td`, `tr`/`tf`, `pw`, `per`).
2. For every port represented in `TimeSpcs`, build a `PWL` spec by extracting that port’s transitions and expanding each edge into a ramp (using `VDD`, `TR`).
3. Update `self._source_vals` with the new specs.
4. Persist:
   - Symbol mode: write `proj_dir/sources.yml`.
   - File mode: push into `parsed_tb` and render the testbench.
5. If symbol mode, also call `gen_testbench()` immediately so the `.sp` file contains the new PWL sources.

If the saved spec is unchanged (editor closed without Save Inputs), do not touch sources or the testbench.

### 5. External review-dialog rename

In `gen_verilog_tb.py` `show_review_dialog()`:

- Change `dlg.setWindowTitle(f'Run Generated Settings — {module_name}')` to `f'Edit Input Signals — {module_name}'`.
- Change `close_btn = QPushButton('Close')` to `QPushButton('Save Inputs')`.
- Keep `close_btn.clicked.connect(dlg.close)`; the existing `dlg.finished` handler already calls `on_save()` regardless of how the dialog closes.

### 6. External waveform editor close-on-save

In `wave_display.py`:

- `_run_standalone_editor()` connects `save_clicked` to a slot that calls `save_editor_yaml(spec_file, cfg)` and then always `win.close()` — **Save Inputs** now unconditionally saves and closes the standalone editor (resolves open decision 2 below in favor of "always close"; the earlier `--close-on-save` CLI flag was removed as redundant).
- Added an explicit **Close** button next to **Save Inputs** in `DisplayWindow`'s button row (both edit-only and interactive modes), wired to `self.close()` — the same action already bound to `Ctrl+W`. Closing this way does not save.

## Test plan

1. Open `TST_DER_3X2` in SimLib, set **Simulator:** to **iVerilog**.
2. Click the new **Edit ▾** button and choose **Edit Sigs**: verify the review dialog is titled **Edit Input Signals** and its bottom button reads **Save Inputs**.
3. Choose **Edit Waves**: verify `wave_display.py --edit` opens directly for the module without showing the review dialog first.
4. Switch **Simulator:** to **Spice**.
5. Choose **Edit Sigs**: verify the Sources dialog is titled **Edit Input Signals** and the OK button reads **Save Inputs**.
6. Choose **Edit Waves**: verify the Waveform Editor opens showing the Spice input ports.
7. Add or move an input edge, click **Save Inputs**: the editor should close, `sources.yml` should gain a `PWL` spec for the changed port, and the generated SPICE testbench should contain the corresponding `PWL(...)` source line.

## Open decisions

1. Should Spice clocks be rendered as editable `Clock` waves (and converted back to `PULSE` on save), or flattened into `TimeSpcs` transitions and converted to `PWL`? The plan proposes `Clock` waves for usability, with fallback to `PWL` if the user turns a clock into a generic digital wave.
2. ~~Should the digital **Edit Waves** path also close on **Save Inputs**, or keep the current stay-open behaviour?~~ Resolved 2026-08-11: **Save Inputs** always saves and closes the Waveform Editor window, for both Spice and digital (iVerilog/Swift) paths. A separate **Close** button (and the existing `Ctrl+W`) closes without saving.

## Implementation status

Implemented on 2026-08-11:
- Replaced the **Edit Sigs…** pushbutton with a `QToolButton` dropdown labelled **Edit ▾** with actions **Edit Sigs** and **Edit Waves**.
- Renamed `SourcesDialog` title to **Edit Input Signals** and its OK button to **Save Inputs**.
- Renamed the `gen_verilog_tb.py` review dialog title to **Edit Input Signals** and its `Close` button to **Save Inputs**.
- Added a `--close-on-save` flag to `TwosCmplt/tools/wave_display.py` so the standalone waveform editor closes after **Save Inputs**.
- Implemented direct launch of the waveform editor for iVerilog/Swift via `run_sim_ui.py` (bypassing the review dialog).
- Implemented Spice-mode **Edit Waves**: build a temporary waveform spec from current source specs, launch the editor with `--close-on-save`, and convert the saved result back to `PWL` sources for non-clock inputs and `PULSE` sources for clock inputs, then update `sources.yml` or the parsed testbench and regenerate the SPICE testbench.
- Added helper functions in `run_sim_ui.py` for period/tstop parsing, waveform-spec construction, and conversion back to SPICE source specs.

Updated 2026-08-11 (later same day):
- `wave_display.py`'s **Save Inputs** (button and `Ctrl+S` menu action) now always closes the Waveform Editor window after saving, for both the Spice and digital (iVerilog/Swift) launch paths — removed the now-redundant `--close-on-save` CLI flag and its plumbing through `run_sim_ui.py` (`_launch_wave_editor`, `_on_edit_waves_spice`).
- Added an explicit **Close** button to `DisplayWindow`'s button row, next to **Save Inputs**, wired to the same `self.close()` used by the existing `Ctrl+W` shortcut. It closes without saving.

---

# Fix: Verilog Display button didn't refresh the open viewer, and TB template could go stale after schematic edits

## Bug reports (2026-08-11)

1. In Verilog/iVerilog hierarchy mode, checking "Display All" on a child instance (e.g. `D1`) and clicking **Display** in the Main Simulation Interface saved the selection to `verilog_display_nodes.yml` but never refreshed the already-open Waveform Viewer — the user had to re-run the simulation to see new signals.
2. After fixing (1), the newly-selected `D1` signals still didn't appear. Root cause: `TB_TST_DR_3X2.v` (the TB wrapper actually simulated, at `~/.xschem/simulations/`) embeds a **frozen snapshot** of the DUT's Verilog netlist taken whenever it was last generated. The user later renamed the flip-flop instance from `X1` to `D1` in the schematic (`km_tb_lib/sch/TST_DR_3X2.sch`). SimLib's own hierarchy-tree netlist (`<proj>/verilog/TST_DR_3X2.v`) is regenerated from xschem on every run and correctly showed `D1`, but the frozen `TB_TST_DR_3X2.v` snapshot still said `X1` — so `_verilog_scope_for_path` built VCD scope strings like `TB_TST_DR_3X2.TST_DR_3X2.D1.D` that didn't exist in the VCD (only `...X1.D` did), and `vcd_to_dat_files.convert()` silently drops any `selected_signals` entry not found in the VCD (by design). The existing pipeline dependency tracker (`lib/deps.py`, `pipeline_deps.yml`) only covers the `parse_verilog → parse_ast → parse_mod → CircuitLib/.unl` stages; nothing tracked whether the separately-generated `TB_<module>.v` template had drifted from the current schematic.

## Fixes

### 1. `run_sim_ui.py` — `_on_display_btn` refreshes the open viewer without a re-run

For Verilog hierarchy, after `_save_verilog_display_selection()`, it now also calls `_open_verilog_viewer(module_name, specs_path, simulator=...)` using the cached `_last_verilog_module` / `_last_verilog_specs_path` / `_last_verilog_simulator` from the last run. This re-derives `dat_files` from the **existing VCD already on disk** (no re-simulation) and relaunches the Native/Swift viewer with the new selection. If no run has happened yet in this session, it shows a status message instead of erroring.

### 2. `gen_verilog_tb.py` (`~/.xschem/verilogParse/`) — TB template staleness tracking

- `write_tb_file()` now also writes a sidecar `TB_<module>.v.src.sha256` recording the SHA-256 of the netlist snapshot it just embedded.
- New `tb_template_stale(verilog_file, tb_path)`: true if the TB file doesn't exist, the sidecar hash is missing, or the current `verilog_file` content's hash no longer matches the sidecar — i.e. the schematic changed since the TB template was last built.
- New `regenerate_tb_only(module_name, verilog_file, tb_path)`: rebuilds just the TB template (via a `_prepare_tb_build()` helper factored out of `_postprocess_and_open_review`) — **never calls `write_specs_file`**, so a saved/manually-edited specs file (waveform edits made via **Save Inputs**, which require `generated: true` and are never merged back into a freshly-derived `specs_dict`) can't be silently clobbered.
- New `--ensure-tb` CLI mode: runs `run_pipeline_if_needed()` (the existing stage-1..4 check) and then, if `tb_template_stale()`, calls `regenerate_tb_only()`. Exits without opening the review dialog either way.
- `run_sim_ui.py`'s `_ensure_pipeline()` now invokes `gen_verilog_tb.py ... --ensure-tb` instead of `--ensure-pipeline`, so every call site (Run Simulation, Edit Verilog, Edit Waves) automatically keeps the TB template in sync with the schematic, closing the "renamed instance in schematic → stale simulated netlist" gap end to end.

Verified manually: after the schematic rename, a direct `--ensure-tb` run correctly detected the stale TB template, rewrote it (confirmed `D1` now appears in `TB_TST_DR_3X2.v` in place of the old `X1`), left the existing `IVerilogSpcs/TST_DR_3X2.yml` untouched (no new `_bu*` backup, mtime unchanged), and a second `--ensure-tb` run correctly reported "up to date" (no redundant rewrite).

**Follow-up needed**: the VCD on disk still reflects the last simulation run under the old `X1` name. A fresh **Run Simulation** is required once to produce a `D1`-based VCD; after that, further node-selection changes should refresh via **Display** alone (fix 1) without another re-run.

- Made the hierarchy tree consistent between Spice and digital modes: in iVerilog/Swift mode each instantiation now appears on its own line, eliminating the `(×N)` parallel grouping that was caused by empty net lists in `.mod` instances.

Implemented on 2026-08-11:
- Added **Simulation → Activity Rprt** menu item.
- Implemented a lightweight VCD parser that extracts the final value of every integer variable named `chngs` from the iVerilog VCD.
- Normalizes each flip-flop's change count by the simulation length in periods (`FinishTime / PER`) and writes an ordered YAML activity report to `{proj_dir}/{module}_activity.yml`.
- Shows the ordered activity list in a small table dialog.  The code is structured so a Swift equivalent can be added later without changing the report format or UI.

Next: run the UI on `TST_DER_3X2` (after updating the Verilog module to declare `integer chngs`) to verify the dropdown, dialog titles, Spice PWL conversion, hierarchy-tree display, and the new activity report end-to-end.

---

# Fix: `TST_DR_3X2` digital power estimates too high

## Bug report (2026-08-11)

iVerilog digital power measurements on `TST_DR_3X2` (`D1` = `DG_DR_3X2`, no clock gating — unlike `DG_DER_3X2`) were far above the Spice ground truth:

- Active window (`2*PER`, duration `2*PER`): expected **152.51 µW**, got **274.16 µW**.
- Quiet window (`7*PER`, duration `2*PER`): expected **40.42 µW**, got **115.20 µW**.

## False start — do not repeat

The first pass at this fix wrongly assumed `PowerConfig/TST_DR_3X2/capacitances.yml` had never been calibrated. In fact the values it held (`QP1`/`QN1`/`CLK`/`QN2`/`QP2` = 7 fF, `STATE` = 35.675 fF, `CLKB` = 11.0 fF) were exactly what's committed in `6b9e579 feat: digital power estimation, iVerilog flow fixes, and TST_DR_3X2 capacitance calibration` — i.e. the user's own prior calibration, overwritten by mistake. Lesson: check `git log`/`git diff HEAD` on a PowerConfig file *before* assuming its numbers are generic defaults, especially when the commit history says otherwise.

That first pass also zeroed `QP1`/`QN1` in addition to `QN2`/`QP2`, reasoning that `STATE` should represent the flip-flop's *entire* data-path energy (latch + output driver + output load), so counting `QP1`/`QN1` separately would double-count. This matched the two target numbers arithmetically, but was corrected by the user: the Spice ground truth for `TST_DR_3X2` (152.51 µW / 40.42 µW) **does** include `QP1`/`QN1`'s own charging — it's only the two `IDL` calibration-load inverters (`QN2`/`QP2`) that are excluded (they sit on a separate rail in the Spice testbench, not part of the DUT's own probed current). So `QP1`/`QN1` must stay nonzero and `STATE` must be sized smaller to compensate, not the other way around.

The user also pointed out a second, related design principle for the digital power tool itself (not yet exercised by this specific fix, since no Spice reference exists yet for the "whole `TST_DR_3X2` including the two inverters" case): **which capacitance entries contribute is supposed to depend on what circuit is selected for Power Probe** — if `TST_DR_3X2` (the whole hierarchy, `circIndxs=(0,0)`) is selected, `QN2`/`QP2` should be included; if just `D1` (`circIndxs=(0,0,4)`) is selected, they should not. `_compute_power_from_digital`'s existing subtree filter (`scope[:len(ci)] == ci`) already implements this automatically *for nodes whose capacitance is nonzero* — `QN2`/`QP2` live at the parent `(0,0)` scope, a sibling of `D1`'s `(0,0,4)`, so they're naturally excluded when `D1` alone is selected and naturally included when `TST_DR_3X2` is selected, with no code change needed. Setting a node's capacitance to 0 defeats this for *every* selection, not just the one being calibrated — so zeroing should only be used for a node whose energy is genuinely never wanted (in this case `QN2`/`QP2`, until/unless a Spice reference for the inverter-inclusive case is characterized), never as a shortcut to avoid double-counting across different selections.

## Root cause

`DG_DR_3X2` has no `ENBL` gating, so `CLK`/`CLKB` toggle every period regardless of activity — the only difference between the active and quiet windows is whether `STATE` changes. The committed capacitances for `CLK` (2 fF sink, generic default) and `STATE`/`CLKB` (35.675 fF / 11.0 fF, generic per-node wiring defaults) were never SPICE-characterized, unlike `TST_DER_3X2`.

## Fix

Because `CLK`+`CLKB` always co-occur (4 edges each, in both windows) and `STATE` (2 changes) plus `QP1`/`QN1`/`D` (2 changes each, capacitance already known at 7 fF from the prior calibration) only appear in the active window, the two Spice numbers give exactly enough constraints to solve for `STATE` and for `C_CLK + C_CLKB` (their individual split remains underdetermined by two aggregate measurements alone, since `CLK` and `CLKB` always co-occur; `C_CLK` was set to `TST_DER_3X2`'s already-characterized value, 0.48125 fF, on the assumption the physical `CLK` input pin is the same/similar buffer, leaving `C_CLKB` as the remainder):

- `PowerConfig/TST_DR_3X2/input_capacitances.yml`: `DG_DR_3X2.CLK` 2.0 → **0.48125 fF**.
- `PowerConfig/TST_DR_3X2/wiring_capacitances.yml`: top `(0,0)` `QP1`/`QN1` wiring **left at 5.0** (unchanged — real, part of the 152.51 µW target); `CLK` wiring → **0** (now carried entirely by the characterized sink value above); `QN2`/`QP2` wiring → **0**; `(0,0,4)` `STATE` 35.675 → **14.028125 fF**, `CLKB` 11.0 → **5.834375 fF**.
- Regenerated `capacitances.yml` via `vy init_static_capacitance.py --top TST_DR_3X2` (this correctly recomputes `QP1`/`QN1`'s 7 fF total from real fan-out into the `IDL` inverters' input pins), then hand-zeroed only `QN2`/`QP2`'s `sink_capac` — they pick up a nonzero fan-out value from the dummy `CLD1`/`CLD2` capacitor loads they drive, which the generator has no way to know should be excluded from this particular (inverter-exclusive) Spice reference.

**Caveat**: if `init_static_capacitance.py` is re-run for this module, it will restore `QN2`/`QP2`'s fan-out-derived `sink_capac`, silently reintroducing the inverters' contribution — those two nodes need to be re-zeroed by hand afterward (or the generator taught to respect a per-node exclusion list) until a Spice reference for the inverter-inclusive case exists to calibrate against instead.

## Verification

Wrote a standalone script reproducing `_compute_power_from_digital`'s exact algorithm (shallowest-scope dedup, walk-up capacitance lookup, half-open window) against the real `TB_TST_DR_3X2Chngs.yml` already on disk. With the corrected capacitances it reproduces **152.51 µW** (active) and **40.42 µW** (quiet) exactly, matching the Spice-measured targets, with `QP1`/`QN1`/`D`/`CLK` and `STATE`/`CLKB` all contributing and `QN2`/`QP2` correctly excluded.

---

# Feature: ALL vs REGS digital power-estimation modes

## Goal

Add two named power-estimation modes for iVerilog/Swift digital simulations, per the plan approved 2026-08-11 (full plan text was written to `/home/martin/.claude/plans/starry-swinging-pony.md`): **ALL** (existing full per-node model, unchanged) and **REGS** (a lighter model — `CLK`/`CLKB`/`STATE` only — intended to help rank flip-flop instances as clock-gating swap candidates).

## Implementation status

Implemented 2026-08-11:
- `docs/Power_Minimize.md`: new `## ALL vs REGS measurement modes` section (between "Comparing original and minimized circuits" and "Power estimation flow").
- `PowerMeasDialog` (`run_sim_ui.py`): new `Model: [ALL/REGS]` combo box in the timing row, shown only in digital mode. New `capac_mode()` accessor; persisted via `save_prefs()`.
- `_on_measure_power` threads `dlg.capac_mode()` into `_compute_power_from_digital`.
- `_compute_power_from_digital`: new `capac_mode='ALL'` param. In REGS mode, `cap_lookup` is filtered to zero every node not named `CLK`/`CLKB`/`STATE`.
- Results tagged with `capac_mode` in the `Measurements.yml` key/record and the `window` dict so `_show_supply_results` can show a "— REGS mode" title + caption without colliding with ALL-mode history.

## Correction (same day, after initial implementation): REGS needs its own `STATE` calibration, not a pure filter

**Bug report**: with `D1` selected, REGS mode gave 85.31 µW; expected 152.51 µW (REGS should report the *same accurate total* for a selected flip-flop instance that ALL mode gives for the whole enclosing block, using only 3 lumped terms — not an intentionally smaller/partial number).

**Also surfaced in the same report**: selecting `D1` alone (rather than `TST_DR_3X2`) in *ALL* mode gives 130.11 µW, not 152.51 — this is **not a bug**, and the user confirmed 130.11 is fine to keep: it's the pre-existing (predates this session) "zero a child-scope data input's energy" rule in `_cap_for_idcode_at_or_above` — a data input's (`D`'s) charge energy is attributed to whatever drives it, not to the receiving instance, when the receiving instance is selected in isolation. ALL mode's purpose is per-component accuracy, so this is consistent; whichever circuit actually drives `D` would show that energy if it were selected instead. No change made for this part.

**Root cause of the REGS shortfall**: REGS mode reused ALL mode's `STATE` value (14.028125 fF), which was deliberately calibrated *small* — it only represents the internal latch, since ALL mode tracks `QP1`/`QN1`/`D` as their own separate real components. REGS drops `QP1`/`QN1`/`D` (by design, since they don't change with gating) but nothing compensated for the missing energy, so REGS undercounted by exactly their sum (13.44 fJ over the 2×PER window → 67.2 µW, i.e. 152.51 − 85.31 ≈ 67.2... — the 152.51 vs 85.31 gap × window checks out via `E = P × window_s`).

**Fix**: solved for the `STATE` capacitance that makes `CLK`+`CLKB`+`STATE` alone reproduce the true 152.51 µW / 40.42 µW targets with `D1` selected: **35.028125 fF** (vs. 14.028125 fF for ALL mode — the 21 fF difference is exactly `D`+`QP1`+`QN1`'s combined charging energy per Spice). Stored as a new `regs_total_capac` field directly on `STATE`'s entry in `PowerConfig/TST_DR_3X2/capacitances.yml`, alongside the existing `total_capac`. In `_compute_power_from_digital`, the REGS-mode filter now also applies this override when present (`regs_cap_override` dict, parsed alongside `cap_lookup`/`node_name_lookup` from the same file) — `CLK`/`CLKB` are unaffected (same value, both modes); only `STATE` differs by mode. Documented in `docs/Power_Minimize.md`'s ALL vs REGS section.

**Verification**: re-ran the standalone script (updated to also load `regs_total_capac` and select `ci=(0,0,4)` for `D1`) against the real `TB_TST_DR_3X2Chngs.yml`. REGS mode with `D1` selected now reproduces **152.51 µW** (active) and **40.42 µW** (quiet) exactly. ALL mode unaffected (still 130.11 µW for `D1`-only, 152.51 µW for `TST_DR_3X2`-selected, as before).

**Note for future modules**: `regs_total_capac` is a manual calibration value like the `QN2`/`QP2` zeroing — it won't be produced by `init_static_capacitance.py` and needs to be derived/added by hand (via the same delta-solving approach used here) whenever a new top module's flip-flops are calibrated for REGS-mode use.

## Applied the same fix to `DG_DER_3X2` (`TST_DER_3X2`)

**Request**: `DE1` (`DG_DER_3X2`) should dissipate 196.00 µW with one transition per 100 ps (active window `[3,5)×PER`, matching the pre-existing verified Spice reference: `CLK` 4 edges + `CLKB` 4 edges + `STATE` 2 changes) and 3.08 µW with no transitions (quiet window `[7.2,9.2)×PER`, `CLK` 4 edges only — this window was specifically chosen historically to fall short of the `D`-wakeup-triggered `CLKB` pulse at `9.5×PER`; see the `DE1` change-list analysis earlier in this file).

**Finding**: unlike `TST_DR_3X2`, `TST_DER_3X2`'s existing (pre-session) calibration — `QP1`/`QN1` fully zeroed, `STATE` = 44.090625 fF absorbing everything — already reproduced 196.01/3.08 µW *exactly* when `DE1` (the child instance) is selected, because `QP1`/`QN1`/`D` are all zero or excluded for that selection scope regardless. So there was no numeric bug for `DE1`-selected ALL mode. The fix applied here is for **consistency with the `TST_DR_3X2` ALL/REGS split** — giving `QP1`/`QN1` their real characterized values (7 fF each, from the same `DG_INV2_1X1`/`CAP` dummy-load fan-out as `TST_DR_3X2` — identical testbench topology) so ALL mode's per-component breakdown is accurate here too, not just its `DE1`-selected total.

**Changes** (mirroring the `TST_DR_3X2` fix):
- `PowerConfig/TST_DER_3X2/wiring_capacitances.yml`: top `(0,0)` `QP1`/`QN1` wiring 0 → **5** (now real: sink 2 + wiring 5 = 7 fF, matching `TST_DR_3X2`); `(0,0,4)` `STATE` 44.090625 → **30.090625 fF** (ALL-mode value, reduced by exactly `QP1`+`QN1`'s combined active-window contribution, 14 fF-equivalent).
- Regenerated `capacitances.yml` via `vy init_static_capacitance.py --top TST_DER_3X2`, then hand-zeroed `QN2`/`QP2`'s fan-out-derived `sink_capac` (same `CLD1`/`CLD2` dummy-load exclusion as `TST_DR_3X2`).
- Added `regs_total_capac: 44.090625` to `STATE`'s entry — the *original* (pre-fix) value, since that's exactly what already reproduced 196.01/3.08 with `QP1`/`QN1`/`D` excluded (REGS mode's convention).

**Verification**: re-ran the standalone script (extended to support `TST_DER_3X2`, both `DE1`- and `TST_DER_3X2`-level selection) against the real `TB_TST_DER_3X2Chngs.yml`. `DE1` selected: ALL mode gives 196.01 µW / 3.08 µW (unchanged from before the fix, now via `STATE`+`CLKB`+`CLK`+`QP`+`QN` instead of `STATE`+`CLKB`+`CLK` alone); REGS mode gives the same 196.01 µW / 3.08 µW via `regs_total_capac`. `TST_DER_3X2` (parent) selected in ALL mode gives a higher total (218.41 µW / 14.28 µW) since `D` also contributes there (plus, in the quiet window, `D`'s single wakeup-edge transition at `9.1×PER` falls inside `[7.2,9.2)`) — expected, same pattern as `TST_DR_3X2`'s parent-vs-child difference, not compared against any Spice reference for that scope.

---

# Follow-up: `TST_DR_3X2` quiet-window retarget, `TST_DER_3X2` 8-10 PER clarification, Activity Report fix

## 1. `TST_DR_3X2` quiet window retargeted: 40.42 µW → 51.24 µW

**Report**: `D1` at `7*PER` for `2*PER` gave 40.42 µW; should be 51.24 µW (a revised Spice figure — supersedes the 40.42 µW value used to calibrate this window earlier the same day).

**Fix**: quiet window `[7,9)×PER` only ever involves `CLK` (4 edges) + `CLKB` (4 edges) — verified via the real `TB_TST_DR_3X2Chngs.yml` event list, no other node transitions there. Kept `CLK` fixed at 0.48125 fF (no new information to revise it) and solved for `CLKB`: **7.525 fF** (up from 5.834375 fF). Active window (`152.51 µW`, unaffected by this change since `CLK`/`CLKB` also appear there) required re-solving `STATE` to compensate for `CLKB`'s increase: **10.646875 fF** for ALL mode (down from 14.028125 fF), **31.646875 fF** for REGS mode's `regs_total_capac` (down from 35.028125 fF, since REGS's `STATE` absorbs `CLKB`'s change too).

Updated `PowerConfig/TST_DR_3X2/wiring_capacitances.yml` (`(0,0,4)` `'7'` STATE, `'8'` CLKB) and `capacitances.yml` (same nodes' `total_capac`/`regs_total_capac`).

**Verification**: standalone script against real data, `D1` selected — ALL mode: 130.11 µW (active, unchanged) / **51.24 µW** (quiet). REGS mode: **152.51 µW** / **51.24 µW**. Both exact.

## 2. `TST_DER_3X2` at `8*PER` for `2*PER` (16.04 µW) — not a bug, verified against real event data

**Report**: `DE1` at `8*PER` for `1*PER` correctly gives 3.08 µW; at `8*PER` for `2*PER` gives 16.04 µW, expected still 3.08 µW, reasoning that "changes at 10*PER should not be included."

**Investigation**: pulled the exact event timeline for `[8,10)×PER` from the real `TB_TST_DER_3X2Chngs.yml`. The extra energy comes from a real `CLKB` pulse at **t=9.500×PER** (plus the `D`/`ENBL` events that trigger it, at 9.1 and 9.5) — all comfortably *inside* the window, nowhere near the `t=10×PER` boundary. This matches the historical analysis already recorded earlier in this file (before this session): *"8.0–10.0 PER is not a quiet window even though D appears idle for most of it... The resulting power is 16.04 µW, not 3.08 µW."* `[8,10)` genuinely contains one real wake-up transition (`D` flips at 9.1, `ENBL`+`CLKB` pulse at 9.5 in response), so 16.04 µW is the physically correct answer for that specific window — not a bug, and no capacitance change was made. `[8.0,9.2)` or `[7.2,9.2)` remain the correct windows to use for a genuinely quiet 2×PER measurement of this flip-flop.

## 3. Fixed: Activity Report (`Simulation → Activity Rprt`) not appearing for `TST_DER_3X2`

**Root cause (two layers)**:
- **Source bug, `~/.xschem/verilogParse/ver_lib/DG_DER_3X2.v`** (a standard-cell Verilog model, out of scope for SimLib to edit): its `initial` block initializes `STATE`/`ENBL` but never `chngs` (declared `integer chngs;` but never assigned). Verilog's `x + 1 = x`, so once `chngs = chngs + 1` runs on an uninitialized register it stays `x` forever. `DG_DR_3X2.v`'s `initial` block does include `chngs = 0;` — that's the one-line fix needed in `DG_DER_3X2.v` to match, left for the user to apply.
- **SimLib-side robustness bug (fixed)**: `_parse_vcd_final_chngs` (`run_sim_ui.py`) silently `continue`d past any `chngs` VCD value it couldn't parse as binary (i.e. `x`/`z`), dropping the signal from its result entirely. With `TST_DER_3X2` having exactly one flip-flop and its `chngs` permanently `x`, the parsed dict ended up empty, tripping `_on_activity_report`'s "no counters found" early return — so the dialog never appeared, with no indication why.

**Fix**: `_parse_vcd_final_chngs` now records `'x'`/`'z'` as a string sentinel instead of dropping the entry (return type is `dict[str, int | str]`). `_on_activity_report` handles non-int entries by showing `undefined (x)` in the Changes column and `n/a` for Activity, sorting undefined rows to the bottom, instead of crashing or silently vanishing.

**Verification**: `_parse_vcd_final_chngs` against the real VCDs now returns `{'...D1.chngs': 0}` for `TST_DR_3X2` (unchanged) and `{'...DE1.chngs': 'x'}` for `TST_DER_3X2` (previously `{}`) — the dialog will now open and clearly show the undefined counter instead of not appearing at all.
