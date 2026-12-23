# Status line — message inventory (proposal for review)

Source of this page: `docs/status_line.yml` (edit the decisions there).
Line numbers are those of `run_sim_ui.py` at commit 92ba8bc.

## Rules

- Idle: the line shows **Ready**. It is never empty.
- Busy: the line shows **<operation>…** for as long as the operation runs. If the operation is expected to take over 4 s, `~N s left` is added (estimate = this bench's last duration of the same operation, minus elapsed time; or done/total counts where the operation reports them).
- Result: a short result of something the designer started, shown 8 s, then **Ready**. No result message when a window visibly opens (the window is the result).
- Refusal: a click that cannot be done, with the reason and what to do, shown 15 s.
- Every message fits in **90 characters** (the bar's width at a window about 1150 px wide); a message that may be longer (exception text, lists of cells, paths) goes to a dialog instead.
- No echo of a choice the designer just made and can see (combo boxes, check marks, tree colours).
- No internal names (CircuitLib, E_* entries, persisted settings, power-model lists, file paths) unless the designer must act on them.
- Dialogs (designer 2026-11-24): never extend outside the visible screen; scroll bars when the text does not fit; a dialog with much text is made wide (up to about 2/3 of the screen width) rather than tall and narrow.
- The right-hand **Last run (…): 0.3 s CPU 0.1 s** label is removed; the times are still recorded and feed the estimate.

## Summary

- **K** keep as it is: 52
- **S** keep, shortened to the new text: 21
- **B** busy message (Busy rule), new text: 20
- **D** move to a dialog (full text, may be long): 34
- **X** drop: 45

## Messages

### 1 · **X** · `__init__` (line 3124)

- now: `f'Simulator: {saved_sim} (remembered for {self._sym_name})'`
- proposed: simulator is visible in the Simulator box

### 2 · **X** · `__init__` (line 3126)

- now: `f'Simulator: iVerilog (default for digital library)'`
- proposed: simulator is visible in the Simulator box

### 3 · **K** · `__init__` (line 3134)

- now: `f'File mode — {self._existing_tb_path.name}'`
- proposed: —

### 4 · **X** · `_spice_only` (line 3156)

- now: `why`
- proposed: the reason is already the tooltip of every disabled control

### 5 · **X** · `_on_simulator_changed` (line 3187)

- now: `f'Simulator: {text}'`
- proposed: echo of the Simulator box

### 6 · **K** · `_on_hierarchy_combo_changed` (line 3265)

- now: `f'No Verilog model for {self._sym_name} yet — ' f'click Run Simulation to build it'`
- proposed: —

### 7 · **X** · `_on_hierarchy_combo_changed` (line 3282)

- now: `f'Hierarchy: {text}'`
- proposed: echo of the Hierarchy box

### 8 · **X** · `_restore_probes` (line 3663)

- now: `f'Restored {restored} probed circuit(s) from previous session'`
- proposed: restored probes are visible in the tree

### 9 · **K** · `_prune_stale_probes` (line 3687)

- now: `f'Removed {total} probe(s) for instance(s) no longer in the netlist'`
- proposed: —

### 10 · **X** · `_add_digital_power_selection` (line 3698)

- now: `f'Power estimation enabled for {tag}'`
- proposed: visible in the tree

### 11 · **X** · `_remove_digital_power_selection` (line 3706)

- now: `f'Power estimation disabled for {tag}'`
- proposed: visible in the tree

### 12 · **X** · `_select_digital_children` (line 3720)

- now: `f'Selected {added} children of {tag} for power estimation'`
- proposed: visible in the tree

### 13 · **X** · `_clear_digital_children` (line 3736)

- now: `f'Cleared {len(to_clear)} children of {tag} from power estimation'`
- proposed: visible in the tree

### 14 · **X** · `_probe_children` (line 3763)

- now: `f'Probing {added} children of {tag} — Run to simulate'`
- proposed: visible in the tree

### 15 · **X** · `_clear_children` (line 3777)

- now: `f'Cleared probes from {len(to_clear)} children of {tag}'`
- proposed: visible in the tree

### 16 · **S** · `_add_supply_probe` (line 3793)

- now: `f'Cannot find subckt info for {inst_path}'`
- proposed: Cannot probe supply for {inst}

### 17 · **S** · `_add_supply_probe` (line 3804)

- now: `f'Instance {inst_suffix} not found in parent'`
- proposed: Cannot probe supply for {inst}

### 18 · **K** · `_add_supply_probe` (line 3812)

- now: `f'Cannot probe supply for {inst_path}'`
- proposed: —

### 19 · **X** · `_add_supply_probe` (line 3838)

- now: `f'Behavioural probing for {inst_tag} via I({names}) — Run to simulate'`
- proposed: visible in the tree

### 20 · **K** · `_add_supply_probe` (line 3848)

- now: `f'No supply ports (vdd/vdda/vcc) found for {inst_path}'`
- proposed: —

### 21 · **X** · `_add_supply_probe` (line 3868)

- now: `f'Supply probing active for {inst_name} ({names}) — Run to simulate'`
- proposed: visible in the tree

### 22 · **X** · `_remove_supply_probe` (line 3880)

- now: `f'Supply probing removed for {inst_path}'`
- proposed: visible in the tree

### 23 · **X** · `_on_revert_probes` (line 3896)

- now: `'Supply probing reverted — next run uses original netlist'`
- proposed: visible in the tree

### 24 · **K** · `_on_verilog_stop_time` (line 3958)

- now: `f'No input settings yet for {module_name} — open Edit Inputs first'`
- proposed: —

### 25 · **X** · `save` (line 4024)

- now: `f'Stop time for {module_name}: {new} (FinishTime and tstop)'`
- proposed: the designer just set it in the dialog

### 26 · **X** · `_on_ckt_params` (line 4040)

- now: `'Parameters updated — will be written on Run'`
- proposed: the designer just set it in the dialog

### 27 · **X** · `_on_ckt_params` (line 4043)

- now: `'Parameters saved'`
- proposed: the designer just set it in the dialog

### 28 · **K** · `_on_init_nodes` (line 4049)

- now: `'File mode: put .nodeset / .ic lines in your testbench by hand'`
- proposed: —

### 29 · **X** · `_on_init_nodes` (line 4058)

- now: `f'Initial node voltages saved ({n} entr{"y" if n == 1 else "ies"}, ' f'{result["mode"]}) — written into the testbench on Run'`
- proposed: the designer just set it in the dialog

### 30 · **K** · `_on_view_specs_file` (line 4093)

- now: `f'No specs file yet for {module_name} — use Edit Inputs ▾ → Edit Sigs first'`
- proposed: —

### 31 · **X** · `_on_view_specs_file` (line 4097)

- now: `f'Opened {specs_path}'`
- proposed: a window opens

### 32 · **D** · `_on_coverage` (line 4110)

- now: `f'Coverage: {exc}'`
- proposed: exception text

### 33 · **K** · `_on_coverage` (line 4115)

- now: `'Coverage: no driven inputs found for this circuit'`
- proposed: —

### 34 · **X** · `_on_coverage` (line 4141)

- now: `'Coverage: cancelled (sync circuit)'`
- proposed: the designer cancelled

### 35 · **S** · `_on_coverage` (line 4146)

- now: `'Coverage: could not determine PER (clock period) from ' 'circuit params — set FCLK or PER first'`
- proposed: Coverage: set FCLK or PER first (clock period unknown)

### 36 · **S** · `_apply_coverage` (line 4231)

- now: `f'Coverage: wrote {result["mode"]} stimulus for {n} input(s), ' f'{num_periods} periods, to {" + ".join(written)}'`
- proposed: Coverage stimulus written: {n} inputs, {periods} periods

### 37 · **K** · `_raw_file_guard` (line 4240)

- now: `'No simulation results — run a simulation first'`
- proposed: —

### 38 · **X** · `_on_cancel_meas` (line 4258)

- now: `'All measurements cancelled'`
- proposed: the designer cancelled

### 39 · **K** · `_on_measure_power` (line 4269)

- now: `'No digital simulation results — run iVerilog or Swift first'`
- proposed: —

### 40 · **K** · `_on_measure_power` (line 4284)

- now: `'No circuits selected for power measurement'`
- proposed: —

### 41 · **K** · `_on_measure_delay` (line 4317)

- now: `'No displayed signals — enable Display on at least two nodes'`
- proposed: —

### 42 · **K** · `_on_measure_delay` (line 4330)

- now: `'Select at least one Trigger and one Target node'`
- proposed: —

### 43 · **D** · `_compute_power_from_raw` (line 4364)

- now: `f'Power compute error: {exc}'`
- proposed: exception text

### 44 · **B** · `_compute_power_from_raw` (line 4367)

- now: `f'Computing power for {len(inst_paths)} circuit(s)…'`
- proposed: Computing power…

### 45 · **D** · `_compute_power_from_raw` (line 4375)

- now: `f'Raw file read error: {exc}'`
- proposed: exception text

### 46 · **K** · `_compute_power_from_raw` (line 4408)

- now: `f'Power: simulation too short — need > {t_end*1e12:.0f} ps'`
- proposed: —

### 47 · **X** · `_compute_power_from_raw` (line 4643)

- now: `'Power: no results — see warning dialog'`
- proposed: the warning dialog is already shown

### 48 · **B** · `_run` (line 4683)

- now: `f'Regenerating CircuitLib and capacitances for {module_name}…'`
- proposed: Regenerating circuit data for {module}…

### 49 · **X** · `_run_regen_power_testbench` (line 4710)

- now: `f'{module_name}: regeneration not applied'`
- proposed: the regeneration dialog is already shown

### 50 · **X** · `_run_regen_power_testbench` (line 4718)

- now: `f'{module_name}: regeneration not applied'`
- proposed: the regeneration dialog is already shown

### 51 · **X** · `_run_regen_power_testbench` (line 4723)

- now: `f'{module_name}: {out.splitlines()[-1]}'`
- proposed: the regeneration dialog is already shown

### 52 · **X** · `_on_toggle_spice_wiring` (line 4771)

- now: `'SPICE wiring capacitance ' + ('on: 2 fF + 1 fF per input pin on every net' if checked else 'off')`
- proposed: the menu check mark shows it

### 53 · **D** · `_report_spice_wiring` (line 4786)

- now: `msg`
- proposed: list of every subcircuit; unbounded

### 54 · **K** · `_on_regen_power_testbench` (line 4802)

- now: `'No module loaded'`
- proposed: —

### 55 · **B** · `_ensure_capacitance_table` (line 4876)

- now: `f'Generating default input capacitances for {module_name}…'`
- proposed: Preparing input capacitances…

### 56 · **D** · `_ensure_capacitance_table` (line 4886)

- now: `f'Could not generate default input capacitances for {module_name}'`
- proposed: the designer needs the reason

### 57 · **B** · `_ensure_capacitance_table` (line 4893)

- now: `f'Building capacitance table for {module_name}…'`
- proposed: Preparing capacitance table…

### 58 · **D** · `_ensure_capacitance_table` (line 4902)

- now: `f'Could not build capacitance table for {module_name}'`
- proposed: the designer needs the reason

### 59 · **X** · `_check_spice_calibration` (line 5176)

- now: `f'{capac_mode.upper()} power for {module_name} uses characterized ' f'flip-flops: {", ".join(sorted(candidate_types))}'`
- proposed: list of flip-flop types; internal

### 60 · **B** · `_check_spice_calibration` (line 5192)

- now: `f'Generating calibration template for {module_name}…'`
- proposed: Preparing power calibration…

### 61 · **S** · `_check_spice_calibration` (line 5268)

- now: `dlg.status_message`
- proposed: kept only if 90 characters or fewer; otherwise in the calibration dialog

### 62 · **B** · `_check_spice_calibration` (line 5296)

- now: `f'Running calibration solver for {module_name}…'`
- proposed: Calibrating power…

### 63 · **K** · `_load_digital_chngs` (line 5368)

- now: `f'{vcd_path.name} not found — re-run the iVerilog simulation'`
- proposed: —

### 64 · **D** · `_load_digital_chngs` (line 5393)

- now: `f'iVerilog VCD conversion failed: {exc}'`
- proposed: exception text

### 65 · **K** · `_load_digital_chngs` (line 5408)

- now: `f'{sw_chngs_path.name} not found — re-run the Swift simulation'`
- proposed: —

### 66 · **X** · `_load_digital_chngs` (line 5439)

- now: `f'Power model {cell}: {rep["status"]}'`
- proposed: internal power-model status

### 67 · **D** · `_load_digital_chngs` (line 5443)

- now: `f'Swift change-list conversion failed: {exc}'`
- proposed: exception text

### 68 · **K** · `_load_digital_chngs` (line 5448)

- now: `f'{chngs_name} not found — re-run the Swift simulation'`
- proposed: —

### 69 · **D** · `_load_digital_chngs` (line 5462)

- now: `f'Could not read {chngs_name}: {exc}'`
- proposed: exception text

### 70 · **K** · `_load_digital_chngs` (line 5465)

- now: `f'{chngs_name} has an unexpected format'`
- proposed: —

### 71 · **B** · `_compute_digital_power_core` (line 5514)

- now: `f'Computing {capac_mode.upper()} power for {module_name}…'`
- proposed: Computing power…

### 72 · **D** · `_compute_digital_power_core` (line 5566)

- now: `f'Power models not characterized yet (no E_* entries in ' f'_cell_capacitances.yml): {", ".join(pm_missing)} -- run ' f'characterize_cell_power.py --apply'`
- proposed: list of cells and the command to run

### 73 · **X** · `_compute_digital_power_core` (line 5579)

- now: `f'Power models in use: {", ".join(pm_cells)} -- ' 'calibrated per transition class, no spice_calibration.yml needed'`
- proposed: internal power-model list

### 74 · **D** · `_compute_digital_power_core` (line 5667)

- now: `'Power estimate refused: flip-flops outside the allowed pairs ' f'({", ".join(sorted(ff_bad))})'`
- proposed: list of flip-flops

### 75 · **D** · `_compute_digital_power_core` (line 5674)

- now: `f'{module_name} contains exempt blocks ({", ".join(sorted(ff_exempt))}): ' 'estimated, but not eligible for power minimization (docs/Flip_Flops.md)'`
- proposed: list of blocks

### 76 · **K** · `_compute_digital_power_core` (line 5825)

- now: `'No selected circuits could be mapped'`
- proposed: —

### 77 · **K** · `_compute_digital_power_core` (line 5868)

- now: `'REGS mode aborted — incomplete register model'`
- proposed: —

### 78 · **D** · `_compute_digital_power_core` (line 6175)

- now: `'No leakage characterized for: ' + ', '.join(sorted(no_leak_types)) + ' -- run characterize_leakage.py --apply'`
- proposed: list of cells and the command to run

### 79 · **K** · `_compute_power_from_digital` (line 6261)

- now: `'Power: no digital power results'`
- proposed: —

### 80 · **D** · `_compute_delay_from_raw` (line 6337)

- now: `f'Delay compute error: {exc}'`
- proposed: exception text

### 81 · **D** · `_compute_delay_from_raw` (line 6345)

- now: `f'Raw file read error: {exc}'`
- proposed: exception text

### 82 · **K** · `_show_delay_debug_subplot` (line 6598)

- now: `'Delay: no waveform viewer open — cannot show debug subplot'`
- proposed: —

### 83 · **K** · `_show_delay_debug_subplot` (line 6631)

- now: `'Delay debug: no signals found in raw file'`
- proposed: —

### 84 · **K** · `_on_display_pwr_btn` (line 6749)

- now: `'No saved supply current results'`
- proposed: —

### 85 · **K** · `_on_display_delay_btn` (line 6764)

- now: `'No Measurements.yml — run a delay measurement first'`
- proposed: —

### 86 · **D** · `_on_display_delay_btn` (line 6769)

- now: `f'Could not read Measurements.yml: {exc}'`
- proposed: exception text

### 87 · **K** · `_on_display_delay_btn` (line 6774)

- now: `'No delay measurements in Measurements.yml'`
- proposed: —

### 88 · **K** · `_on_save_as` (line 6837)

- now: `f'Saved to {dest.name}'`
- proposed: —

### 89 · **D** · `_on_save_as` (line 6839)

- now: `f'Save failed: {exc}'`
- proposed: exception text

### 90 · **X** · `_on_show_netlist` (line 6868)

- now: `f'Opened {self._existing_tb_path.name}'`
- proposed: a window opens

### 91 · **D** · `_on_show_netlist` (line 6880)

- now: `f'Testbench generation failed: {exc}'`
- proposed: exception text

### 92 · **X** · `_on_show_netlist` (line 6885)

- now: `f'Opened {tb_path.name}'`
- proposed: a window opens

### 93 · **X** · `_on_show_verilog_netlist` (line 6897)

- now: `f'Opened {tb_file.name}'`
- proposed: a window opens

### 94 · **X** · `_on_show_verilog_netlist` (line 6924)

- now: `status_msg`
- proposed: a window opens

### 95 · **B** · `_on_redo_netlist` (line 6951)

- now: `f'Regenerating netlist from {sch_file.name}…'`
- proposed: Regenerating netlist…

### 96 · **D** · `_on_redo_netlist` (line 6958)

- now: `'Netlist generation failed'`
- proposed: the designer needs the xschem errors

### 97 · **S** · `_on_redo_netlist` (line 7024)

- now: `f'Netlist regenerated — {netlist_file.name}'`
- proposed: Netlist regenerated

### 98 · **B** · `_gen_verilog_netlist_for_dut` (line 7048)

- now: `f'Generating Verilog netlist from {sch_file.name}…'`
- proposed: Generating Verilog netlist…

### 99 · **D** · `_gen_verilog_netlist_for_dut` (line 7056)

- now: `'Verilog netlist generation failed'`
- proposed: the designer needs the xschem errors

### 100 · **X** · `_abort_dialog` (line 7075)

- now: `f'Simulation aborted: {title}; see SimError.md'`
- proposed: the abort dialog is already shown

### 101 · **D** · `_ensure_pipeline` (line 7104)

- now: `f'Circuit model update failed for {module_name}'`
- proposed: the designer needs the reason

### 102 · **X** · `_launch_review_dialog` (line 7129)

- now: `f'Opened Verilog testbench settings for {module_name} — see review window'`
- proposed: a window opens

### 103 · **S** · `_reap_review_dialogs` (line 7159)

- now: `f'Inputs saved for {saved.module_name} — press Run Simulation (Enter)'`
- proposed: Inputs saved — press Run Simulation (Enter)

### 104 · **X** · `_run_verilog_impl` (line 7197)

- now: `f'Simulation aborted: see {path}'`
- proposed: the abort dialog is already shown

### 105 · **X** · `_run_verilog_impl` (line 7296)

- now: `domain_note + 'opening port review…'`
- proposed: a window opens; the reset note (display selections reset to defaults) goes in that window

### 106 · **K** · `_run_verilog_impl` (line 7306)

- now: `domain_note + 'A Verilog simulation is already running…'`
- proposed: A Verilog simulation is already running

### 107 · **B** · `_run_verilog_impl` (line 7343)

- now: `domain_note + f'Running {sim_label} testbench for {module_name} ' f'(persisted settings)…'`
- proposed: Running iVerilog…  (or Swift; the power-model list is dropped)

### 108 · **D** · `_open_verilog_viewer` (line 7477)

- now: `"GtkWave needs simulator iVerilog (Swift doesn't produce a .fst) — " "set viewer: Native or Swift in parse_verilog.cfg"`
- proposed: setup instructions

### 109 · **K** · `_open_verilog_viewer` (line 7488)

- now: `'gtkwave is not installed'`
- proposed: —

### 110 · **D** · `_open_swift_viewer` (line 7610)

- now: `f'Swift waveform conversion failed: {exc}'`
- proposed: exception text

### 111 · **S** · `_launch_verilog_viewer_proc` (line 7625)

- now: `'Done (viewer disabled)'`
- proposed: Done (viewer disabled)

### 112 · **S** · `_launch_verilog_viewer_proc` (line 7633)

- now: `done_message`
- proposed: Done

### 113 · **B** · `_run_streaming` (line 7776)

- now: `text`
- proposed: Updating circuit model: {done} of {total}…  (cell name and step dropped)

### 114 · **B** · `_ensure_verilog_hierarchy_fresh` (line 7814)

- now: `f'Updating circuit model for {module_name}…'`
- proposed: Updating circuit model…

### 115 · **S** · `_on_redo_verilog_netlist` (line 7862)

- now: `f'Verilog netlist regenerated — {self._sym_name}'`
- proposed: Verilog netlist regenerated

### 116 · **K** · `_on_reload_netlist` (line 7877)

- now: `'Netlist path unknown — cannot reload'`
- proposed: —

### 117 · **B** · `_on_reload_netlist` (line 7882)

- now: `f'Reloading {nl_path.name}…'`
- proposed: Reloading netlist…

### 118 · **X** · `_on_reload_netlist` (line 7898)

- now: `f'Regenerated from {sch_file.name}…'`
- proposed: intermediate step of 117

### 119 · **K** · `_on_reload_netlist` (line 7908)

- now: `f'Parse error — no .subckt found in {nl_path.name}'`
- proposed: —

### 120 · **S** · `_on_reload_netlist` (line 7952)

- now: `f'Netlist reloaded — {nl_path.name}'`
- proposed: Netlist reloaded

### 121 · **B** · `_spice_estimate_check` (line 8091)

- now: `f"{base} [est. {se.fmt_seconds(est['wall_s'])}]"`
- proposed: Running ngspice…

### 122 · **B** · `_spice_estimate_check` (line 8119)

- now: `f"{base} [est. {se.fmt_seconds(est['wall_s'])}]"`
- proposed: Running ngspice…

### 123 · **X** · `_spice_estimate_check` (line 8121)

- now: `'Simulation not started'`
- proposed: the designer cancelled

### 124 · **B** · `_stop_spice` (line 8154)

- now: `'Stopping ngspice …'`
- proposed: Stopping ngspice…

### 125 · **B** · `_run_spice_responsive` (line 8203)

- now: `f'{base} {el // 60}:{el % 60:02d} elapsed ' f'(timeout {int(timeout)} s; Stop Simulation to abort)'`
- proposed: Running ngspice…  (timeout and Stop hint go in the Stop button tooltip)

### 126 · **D** · `_warn_if_ignored` (line 8230)

- now: `msg`
- proposed: warning that must not be missed

### 127 · **K** · `_on_run` (line 8241)

- now: `'Testbench file not found'`
- proposed: —

### 128 · **D** · `_on_run` (line 8334)

- now: `f'Testbench generation failed: {exc}'`
- proposed: exception text

### 129 · **B** · `_on_run` (line 8340)

- now: `f'Running {tb_path.name} …'`
- proposed: Running ngspice…

### 130 · **K** · `_on_run` (line 8376)

- now: `'Nested probes / wiring capacitance skipped — netlist path unknown'`
- proposed: —

### 131 · **K** · `_on_run` (line 8433)

- now: `f'Simulation stopped after {el:.0f} s'`
- proposed: —

### 132 · **K** · `_on_run` (line 8437)

- now: `f'ngspice timed out after {_timeout} s'`
- proposed: —

### 133 · **K** · `_on_run` (line 8444)

- now: `'ngspice not found on PATH'`
- proposed: —

### 134 · **X** · `_on_run` (line 8454)

- now: `'ngspice failed — see dialog'`
- proposed: the error dialog is already shown

### 135 · **S** · `_on_run` (line 8495)

- now: `f'Done — {op_path.name}'`
- proposed: Done

### 136 · **K** · `_on_run` (line 8498)

- now: `'Done — no display nodes (check Display in node table)'`
- proposed: —

### 137 · **D** · `_on_run` (line 8506)

- now: `f'Done (result read error: {exc})'`
- proposed: exception text

### 138 · **S** · `_on_run` (line 8511)

- now: `f'Done — {raw_path.name}'`
- proposed: Done

### 139 · **K** · `_tag_viewer_stale` (line 8532)

- now: `f'{reason} — re-run the simulation to refresh these results'`
- proposed: waveform viewer's own status bar; not in this review

### 140 · **K** · `_flag_results_stale` (line 8545)

- now: `f'{reason} — re-run to update the displayed waveforms'`
- proposed: —

### 141 · **S** · `_open_tran_viewer` (line 8562)

- now: `f'Done ({raw_path.name}; viewer disabled)'`
- proposed: Done (viewer disabled)

### 142 · **D** · `_open_tran_viewer` (line 8567)

- now: `f'Done — viewer import error: {exc}'`
- proposed: exception text

### 143 · **S** · `_open_tran_viewer` (line 8592)

- now: `f'Done — viewer reloaded ({raw_path.name})'`
- proposed: Done

### 144 · **X** · `_open_tran_viewer` (line 8650)

- now: `f'Done — waveform viewer opened ({raw_path.name})'`
- proposed: a window opens

### 145 · **D** · `_open_tran_viewer` (line 8655)

- now: `f'Done (viewer error: {exc})'`
- proposed: exception text

### 146 · **S** · `diag_fix_add_to_save` (line 8749)

- now: `f"Added '{token}' to save list in {self._last_tb_path.name} — re-run to apply"`
- proposed: Added {signal} to the save list — run again to apply

### 147 · **S** · `diag_fix_add_to_save_many` (line 8784)

- now: `msg`
- proposed: Added {n} signal(s) to the save list — run again to apply

### 148 · **S** · `_on_activity_report` (line 8867)

- now: `'Activity report is currently supported for iVerilog simulations ' '— for async cells use Simulation → Power Hierarchy Rprt'`
- proposed: Activity report needs iVerilog — use Simulation → Power Hierarchy Rprt

### 149 · **K** · `_on_activity_report` (line 8873)

- now: `f'No VCD found at {vcd_path.name} — run an iVerilog simulation first'`
- proposed: —

### 150 · **K** · `_on_activity_report` (line 8882)

- now: `f'No specs file found for {module_name} — cannot determine PER/FinishTime'`
- proposed: —

### 151 · **D** · `_on_activity_report` (line 8905)

- now: `f'Could not parse PER/FinishTime: {exc}'`
- proposed: exception text

### 152 · **B** · `_on_activity_report` (line 8922)

- now: `f'Generating activity report for {module_name}…'`
- proposed: Generating activity report…

### 153 · **S** · `_on_activity_report` (line 8927)

- now: `'No flip-flop activity counters found in VCD ' '(ensure modules declare integer chngs)'`
- proposed: No flip-flop activity counters in the VCD

### 154 · **D** · `_on_activity_report` (line 9064)

- now: `f'Failed to write activity report: {exc}'`
- proposed: exception text

### 155 · **S** · `_on_activity_report` (line 9068)

- now: `'No flip-flops with a STATE node — for async cells use ' 'Simulation → Power Hierarchy Rprt'`
- proposed: No flip-flops with a STATE node — use Simulation → Power Hierarchy Rprt

### 156 · **K** · `_on_activity_report` (line 9072)

- now: `f'Activity report done — total flip-flop power {total_power_w * 1e6:.4f} µW'`
- proposed: —

### 157 · **K** · `_power_hierarchy_nodes` (line 9198)

- now: `f'{module_name} not found in CircuitLib'`
- proposed: —

### 158 · **K** · `_on_power_hierarchy_report` (line 9221)

- now: `'No digital simulation results — run iVerilog or Swift first'`
- proposed: —

### 159 · **D** · `_on_power_hierarchy_report` (line 9311)

- now: `f'Failed to write power report: {exc}'`
- proposed: exception text

### 160 · **K** · `_on_power_hierarchy_report` (line 9313)

- now: `f'Power hierarchy report done — {module_name} {total_w * 1e6:.4f} µW'`
- proposed: —

### 161 · **D** · `_on_write_chngs_yaml` (line 9437)

- now: `f'Could not read {map_path.name}: {exc}'`
- proposed: exception text

### 162 · **D** · `_on_write_chngs_yaml` (line 9446)

- now: `f'Failed to write YAML: {exc}'`
- proposed: exception text

### 163 · **S** · `_on_write_chngs_yaml` (line 9449)

- now: `f'Wrote {chngs_yaml_path.name} and {map_yaml_path.name} to {chngs_path.parent}'`
- proposed: Wrote {chngs} and {map}

### 164 · **X** · `_save_verilog_display_selection` (line 9479)

- now: `f'Saved {len(signals)} Verilog display node(s) → {sel_path.name}'`
- proposed: the designer just chose them

### 165 · **K** · `_on_display_btn` (line 9488)

- now: `'No prior simulation results — run a simulation first'`
- proposed: —

### 166 · **K** · `_on_display_btn` (line 9505)

- now: `'No waveform viewer open and no .raw results — run a simulation first'`
- proposed: —

### 167 · **D** · `_on_display_btn` (line 9512)

- now: `f'Cannot read {raw_path.name}: {exc}'`
- proposed: exception text

### 168 · **K** · `_on_display_btn` (line 9515)

- now: `f'{raw_path.name} is not a transient run — run a simulation first'`
- proposed: —

### 169 · **B** · `_on_display_btn` (line 9522)

- now: `f'Opening existing results {raw_path.name} ({size_mb:,.0f} MB, {stamp}) …'`
- proposed: Opening results ({size} MB)…

### 170 · **K** · `_on_display_btn` (line 9529)

- now: `'No .raw file available'`
- proposed: —

### 171 · **X** · `_on_display_btn` (line 9546)

- now: `'Display updated'`
- proposed: the viewer shows it

### 172 · **K** · `_on_display_btn` (line 9548)

- now: `'No Display nodes selected — viewer cleared'`
- proposed: —


