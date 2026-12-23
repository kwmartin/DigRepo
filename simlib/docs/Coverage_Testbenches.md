# Coverage Testbenches

## 1. Plan

We are adding a new entry, **"Coverage…"**, to the **"Edit Inputs ▾"**
dropdown menu in the Main Simulation interface (`run_sim_ui.py`). (This
menu is currently labeled `"Edit ▾"` and has a single action, `"Edit
Sigs"`; it will be renamed to `"Edit Inputs ▾"` and gain a second action,
`"Coverage…"`, alongside it.) Its purpose is to generate input signals that
give good coverage of the single circuit being characterized, across a
variety of input combinations.

The user is responsible for guaranteeing that, aside from the circuit under
test, the only other instances present at the top level are cells whose name
starts with `IDL_INV`, and capacitors instantiated from
`std28_lib/spice/CAP.sym` (`MODEL=CAP`) — no other capacitor variant is
permitted at the top level. Because exactly one non-`IDL_INV*`, non-`CAP`
top-level instance is guaranteed to remain, that instance can be uniquely
and mechanically identified as the circuit being characterized.

**Primary goal:** obtain an approximate relationship between individual
changes of each output and an estimate of the energy dissipated by the
circuit when that output changes. This will later be used to assign a
capacitance to each output node, to be used in digital simulation so that it
dissipates the same energy as the corresponding SPICE simulation.

> **2026-10-23:** async-cell energy is now to come from the gate table
> (`docs/Power_Estimation.md` §7), not from capacitances fitted on Coverage runs.
> Coverage stimulus is still what today's class model is fitted on
> (`docs/Power_Estimation.md` §6.3), and it remains the way to run SPICE and
> iVerilog on the same stimulus when comparing them (§13.1).

**Secondary goal:** estimate time delays from individual input changes to
the corresponding output changes.

*(Both goals describe future post-processing of the resulting waveforms and
are motivation only — this document designs stimulus generation, not the
energy/delay extraction step; that is a later phase.)*

### UI behavior

Selecting **"Coverage…"** from the **"Edit Inputs ▾"** menu pops up a dialog
offering three mutually-exclusive testbench-generation modes. Depending on
the mode selected, input-signal values are generated for the circuit's
inputs.

These values are first generated as **digital segments ordered in time**.
When the currently-selected Simulator (the separate `Spice` / `iVerilog` /
`Swift` combo) is `Spice`, these digital segments are converted into PWL
statements; for `iVerilog`/`Swift`, they are written directly as digital
stimulus, in the same specs format the existing "Edit Sigs" verilog review
dialog already uses.

### Which inputs are driven

The set of inputs affected depends on the circuit's `circuit` parameter,
which is `async` or `sync` for every module defined in
`~/.xschem/std28_lib/diglib28_vl.v` and `~/.xschem/proj_lib/cstm_diglib28_vl.v`:

- **`async`** — all inputs except `VDD` and `VSS` receive generated changes.
- **`sync`** — all inputs except `VDD`, `VSS`, `INIT`, `CP`, `CN`, and `CLK`
  receive generated changes.

### The three modes

In all three modes, input-signal changes start at `1*PER` and occur at every
period thereafter (`PER` = clock period).

1. **Binary Count** — inputs, taken in declared port order, are set to the
   bits of an unsigned integer that starts at 0 at `t = 1.0*PER` and
   increments by 1 every period.
2. **Gray Code Count** — same as Binary Count, but inputs are set to the
   bits of `i XOR (i >> 1)` (binary-to-Gray conversion) instead of `i`
   directly.
   - For both Binary Count and Gray Code Count, the counter value rolls over
     when the simulation is longer than `1 + 2^n` periods, where `n` is the
     number of inputs being driven.
3. **Random Inputs** — inputs are set to the bits of an n-bit integer chosen
   randomly, and re-randomized every period. The value starts at 0 at
   `t = 0`, then is updated (randomly) starting at `t = 1*PER` and every
   period thereafter.
4. **All (old, new) Input Pairs** — inputs follow a walk over the `2^n`
   input vectors that takes every ordered (old, new) pair with old ≠ new
   exactly once per lap (`2^n·(2^n − 1)` periods, 56 for 3 inputs), so
   every kind of input change is seen. Used to characterize per-transition
   energy for async-cell power models (`docs/Verilog_Power_Estimate.md`). Same
   timing as Random Inputs; the optional seed picks a different walk.

## 2. Implementation plan

### 2.1 UI entry point

- `run_sim_ui.py:5161-5168` — rename `sources_btn.setText('Edit ▾')` to
  `'Edit Inputs ▾'`; add
  `sources_menu.addAction('Coverage…', self._on_coverage)` next to the
  existing `'Edit Sigs'` action.
- New handler `_on_coverage()`, parallel to `_on_edit_signals()`
  (`run_sim_ui.py:5922-5940`): resolves the DUT (§2.2), opens a new
  `CoverageDialog` (§2.3), and on accept, writes the generated stimulus into
  `self._source_vals` (Spice) exactly like `SourcesDialog` does today (via
  `wrt_yml(self._sources_path, ...)` / `update_parsed_sources`), or into the
  Verilog specs file (iVerilog/Swift) exactly like `_on_edit_verilog()` does
  — so `gen_testbench()`/`gen_source_lines()` and the verilog pipeline need
  **no changes** to consume Coverage-generated stimulus.

### 2.2 Identifying the DUT and its `circuit=` value

New helper module (e.g. `lib/coverage.py`) with:

- `_circuit_param(module_name: str) -> str | None` — a cascading lookup:
  1. `_load_mod_dict()`/`_MOD_MODULES_DIR` (`run_sim_ui.py:903,971`) —
     `~/.xschem/mod_modules/<module>.mod`'s `params` list, if present.
  2. Regex on `~/.xschem/verilogParse/ver_lib/<module>.v`.
  3. Regex on the two aggregate `.v` files
     (`~/.xschem/std28_lib/diglib28_vl.v`, `~/.xschem/proj_lib/cstm_diglib28_vl.v`).

  The regex must handle both single-line (`parameter circuit = "async"`) and
  multi-line (`#(\n  parameter circuit = "async"\n)`) declarations — both
  forms are confirmed present in `cstm_diglib28_vl.v`. The cascade exists
  because the `.mod`/`ver_lib` caches can be stale or have the parameter
  stripped (confirmed: `ver_lib/CAP1.v` lacks the `parameter circuit=...`
  clause that the aggregate file still has for that same module), while the
  two aggregate files are authoritative ground truth — every characterizable
  module is declared in exactly one of them.

- `find_dut_circuit(top: SubcktInfo) -> str` returning just the `circuit`
  value. **Correction from the original design**: `gen_source_lines()`
  (`run_sim_ui.py:2101-2155`, called from `gen_testbench()` as
  `gen_source_lines(top.ports, top.port_dirs, source_vals, ...)`) only ever
  iterates `top.ports` — there is no existing mechanism in this codebase to
  drive a net one level down inside a wrapped instance. So `top.ports`
  already *is* the set of driveable DUT pins in every case SimLib supports
  today, whether `self._top` is the DUT symbol opened directly
  (**symbol-mode**) or a hand-built file-mode testbench whose own top-level
  ports pass straight through, same names, to a single wrapped DUT instance
  (the only way such a testbench's inputs could be driveable at all through
  the existing `SourcesDialog`/`gen_source_lines` path). Coverage therefore
  always drives `top.ports` directly; DUT-instance scanning is needed only
  to look up the `circuit=` value when `top.name` itself doesn't resolve:
  - If `_circuit_param(top.name)` resolves, use it directly.
  - Otherwise, scan `top.instances` (`{name, subckt, nets}`,
    `run_sim_ui.py:568`), excluding any instance whose `subckt` starts with
    `IDL_INV` (case-insensitive) or is exactly `CAP` (case-insensitive; the
    only capacitor symbol permitted at the top level is
    `std28_lib/spice/CAP.sym`, `template=... MODEL=CAP`). Given the user's
    guarantee, **exactly one** instance remains; look up `_circuit_param()`
    on *its* `subckt` name and use that value — `top.ports` is still what
    gets driven, unchanged.

### 2.3 `CoverageDialog`

New dialog, structurally modeled on `SourcesDialog`/`PwlEditorDialog`
(`run_sim_ui.py:4398-4613`, `lib/pwl_wave_editor.py:726-826`):

- Shows the resolved DUT name, its `circuit` value, and the computed list of
  driven input ports (all DUT inputs minus `{VDD, VSS}` for `async`, minus
  `{VDD, VSS, INIT, CP, CN, CLK}` for `sync`) for user confirmation.
- Four mutually-exclusive radio buttons: **Binary Count**, **Gray Code
  Count**, **Random Inputs**, **All (old, new) Input Pairs**.
- A separate, independent **"Invert Values"** checkbox (not part of the mode
  radio group): complements every generated bit before it's turned into
  stimulus. Many driven inputs feed behavioral inverters used to estimate
  input capacitance, so the value that actually reaches the DUT is the
  complement of what's generated — this lets the DUT-side value be made to
  start at 0 as needed. Implemented as `coverage.invert_values(values,
  nbits)` (XORs every value against the full `nbits` mask), applied to the
  `(time, value)` sequence right after generation, before
  `port_segments()` — so it applies uniformly regardless of which mode
  produced the sequence.
- A duration/period-count field (defaulting from the current `tstop`/tran
  params) and, for Random Inputs and All Input Pairs, an optional seed field
  for reproducibility.
- Persists the last-used mode/params/invert-flag per DUT to a new
  `<proj_dir>/coverage.yml`, following the existing `load_or_init_yml()`
  per-symbol persistence pattern used for `sources.yml`/`probes.yml`.

### 2.4 Sequence generation (`lib/coverage.py`)

All of this is pure/headless — no Qt needed. `n = len(driven_ports)`.

- **Binary Count** (`binary_count_values(num_periods, n)`) — `[(0.0, 0),
  (1.0, 0), (2.0, 1), ...]`: counter starts at 0 at `t=1*PER`, increments
  each period, masked to `n` bits (rollover falls out of the mask once
  `num_periods` exceeds `2**n`). **Deviation from the original design**:
  `lib/wave_data_model.py`'s existing `counting_sequence_values()` puts its
  first *incrementing* value at `t=1*PER` already (value 1, not 0) — one
  period earlier than this feature's spec ("starts at 0 at `1.0*PER`") — so
  `lib/coverage.py` has its own small generator instead of reusing it
  as-is.
- **Gray Code Count** (`gray_count_values`) — same timing, values follow
  `gray_code(i) = i ^ (i >> 1)`.
- **Random Inputs** (`random_values(num_periods, n, seed=None)`) — `0` at
  `t=0`, then a freshly-randomized `n`-bit value every period from `1*PER`
  onward (`random.Random(seed)`, so a saved seed reproduces a run).
- **All (old, new) Input Pairs** (`all_pairs_values(num_periods, n,
  seed=None)`) — same timing; values step through `all_pairs_circuit(n)`, an
  Eulerian circuit (Hierholzer) on the complete directed graph of the `2^n`
  vectors, starting and ending at 0, so laps join without an extra
  transition. With a seed, each lap shuffles the edge order (a different
  walk over the same pairs); without one, every lap is the same walk.
- **Per-port bit extraction** (`port_segments(values, driven_ports,
  finish_pu)`) — bit `k` = `driven_ports[k]`'s position in declared order;
  built into a gapless `Segment` list per port via
  `lib.wave_data_model.transitions_to_segments` (unmodified).

### 2.5 Segments → stimulus format (`lib/coverage.py`)

- **Spice** (`spice_source_vals`): `lib.pwl_wave_editor.segments_to_pwl_points(
  segments, vdd_token, period_ps)` (unmodified) converts each port's Segment
  list to PWL points; `vdd_token` via the new shared `_vdd_token()` helper
  (`run_sim_ui.py`, factored out of `PwlDialog.__init__`'s inline logic once
  Coverage needed the same resolution). Result is stored as
  `source_vals[port] = {'type': 'PWL', 'points': points}` — the same shape
  `SourcesDialog` already produces, so `gen_source_lines()` needed no
  changes.
- **iVerilog/Swift** (`merged_timespcs` + `write_verilog_specs`): merges all
  driven ports' segment transition times into one sorted timeline and
  writes `TimeSpcs: [{tm: <expr>, vls: [[port, val], ...]}]` into the
  existing specs YAML resolved via `_ensure_specs_file(module_name,
  simulator)`, preserving any other sections (`Clock`, `SaveNds`, other
  `Constants`) already in that file. Reuses `fmt_tm_expr()`
  (`lib/wave_data_model.py`) for the `tm` expression strings and sets
  `Constants: [['PER', period_ps], ...]` so those expressions evaluate
  correctly.
- Note: since §2.2's correction means Coverage always drives `top.ports`
  directly (no net-remapping case), the Spice and iVerilog/Swift paths are
  symmetric — both work the same way regardless of symbol-mode vs.
  file-mode.

## 3. Implementation status

Implemented (2026-08-25): `lib/coverage.py` (pure generation/lookup logic,
unit-verified standalone), `run_sim_ui.py` — `"Edit Inputs ▾"` menu rename +
`"Coverage…"` action, `CoverageDialog`, `SimMainWindow._on_coverage()`,
shared `_vdd_token()` helper, F1 help text. `coverage.yml` persists the
last-used mode/period-count/seed per DUT, following the `load_or_init_yml()`
pattern used for `sources.yml`. Not yet exercised against a live xschem/
ngspice run (no display available in this environment) — worth a smoke test
next time the UI is run interactively.

## 4. Out of scope for this design (future phases)

- Actually measuring energy-per-output-transition and delay from the
  resulting `.raw` waveforms, and deriving/assigning output-node
  capacitances from it — this is the "later" use of Coverage's output,
  mentioned only as motivation above.
- The separate standalone input-capacitance-estimation script mentioned
  elsewhere in project notes (static NMOS/PMOS-pair-count estimation from
  the schematic) — related (shares the same DUT-identification problem,
  §2.2) but a different, non-interactive tool, not part of this
  `run_sim_ui.py` Coverage feature.

---

*This plan will be updated as we iterate on implementing it.*
