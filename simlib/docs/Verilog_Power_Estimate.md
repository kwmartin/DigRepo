# From xschem schematic to iVerilog power estimate

> **Consolidated into [`Power_Estimation.md`](Power_Estimation.md) (§2–§6, §8, §10)**
> on 2026-10-15. This file is kept for reference; where the two differ,
> `docs/Power_Estimation.md` is current.
>
> For async (combinational) cells, the approach is now `docs/Power_Estimation.md`
> §7 (2026-10-23): energy per input transition from the gate table, linear in
> each output's load. What this file says about async cells describes the
> earlier toggle and class models.

This is the step-by-step procedure for taking a new flip-flop testbench (an
xschem schematic) all the way through SPICE-based calibration to a usable
iVerilog/VCD digital power estimate. It exists because this process was
originally worked out ad hoc for `TST_DR_3X2`/`TST_DER_3X2` and the history is
scattered across `docs/plan.md`'s engineering log — this doc collects it into one
place so the next flip-flop family (e.g. `TST_TDR_6X2`/`TST_TDER_6X2`) doesn't
require re-deriving it.

For the underlying theory (capacitance model, energy formula, hierarchical
aggregation, ALL vs REGS modes) see `docs/Power_Minimize.md`. For the worked
`TST_DR_3X2`/`TST_DER_3X2` calibration history this doc is based on, see
`docs/plan.md`. `docs/Power_Minimize_Remaining.md` tracks what of the broader
"automated swap-and-compare" vision is and isn't implemented — everything in
this doc (through "measure digital power for one circuit") is implemented and
working today; the batch "swap flip-flops, diff two full power trees" flow
described in `docs/Power_Minimize.md` is still only a spec.

## Overview

Ground-truth SPICE power numbers are measured once per flip-flop and used to
calibrate a per-node capacitance table (`capacitances.yml`). That table is
then reused by a fast VCD-based digital power estimator, so a circuit built
out of these characterized flip-flops can get a power estimate from an
iVerilog simulation without re-running SPICE for every configuration.

## Quick checklist — calibrating one flip-flop module, start to finish

Read this section first. It's the complete ordered list of what to do for
**one** flip-flop module (e.g. `TST_DR_3X2`). Each item says whether it
happens automatically or you have to do it, and whether it's a one-time
setup step for this module or something you repeat. The detailed "Step N"
sections below give the how; this is the roadmap of *when* and *how often*.

| # | What | Who does it | How often |
|---|---|---|---|
| 0 | Build the testbench schematic following the dummy-load wrapper convention | You (xschem) | Once, only when creating a **new** module — see "Prerequisite" below |
| 1 | Generate SPICE + Verilog netlists | Automatic (`vy run_sim_ui.py <Top>`) | Every time you open the module |
| 2 | Measure real SPICE power for 2 windows (Active, Quiet) | **You, in SPICE** — this is the only real data-gathering step in the whole process | Once per module (2 measurements: one Active, one Quiet) |
| 3 | `capacitances.yml`/`wiring_capacitances.yml` skeleton created with placeholder values | Automatic, first digital Power measurement | Once per module |
| 4 | Fill in `known_capacitances_f`/`solve_for` in `spice_calibration.yml` | **You, hand-editing the file** (see "Determining `known_capacitances_f`" below) | Once per module — required before item 5 will work |
| 5 | Record each window (Start, # of Periods, Active/Quiet, measured power) into `spice_calibration.yml` | **You, via the Calibration Window dialog** (Measurements→Power, digital mode) — transition counts are auto-derived, you only type in 4 values | Twice per module (once per window) |
| 6 | Solve: compute real `CLKB`/`STATE` capacitances and write them into `capacitances.yml` | **You click a button** — either "Run Solver Now" on your next measurement, or run `--apply` directly | Once per module (re-run only if you re-measure a window later) |
| 7 | *(Only if you use REGS mode)* Compute and enter `overrides.regs_total_capac`, then re-run the solver | **You** (see "Determining `overrides.regs_total_capac`" below) | Once per module, after item 6 |
| 8 | Run the iVerilog simulation | Automatic (**Run Simulation** in the UI) | Every time you want fresh digital results |
| 9 | Measure digital power | You select instance(s) and a window, click Measure | As often as you like — reuses the calibration from items 4-7 automatically, forever, for this module |

**Once items 0-7 are done for a module, they never need to be repeated for
that module again** — not per circuit, not per instance, not per person
who later reuses it. A circuit built out of ten `TST_DR_3X2` flip-flops
still only needed `TST_DR_3X2` calibrated once. You only redo 0-7 for a
**different** module (e.g. `TST_DER_3X2`, `TST_TDR_6X2`), or if you
re-measure a window's SPICE power and want the calibration updated.

**Item 2 is the only step where you're reading a number off SPICE
yourself.** Everything else is either fully automatic or filled in through
a dialog with most fields auto-computed.

## Prerequisite: xschem schematic conventions

Any new testbench must follow the "dummy-load wrapper" pattern already used
by `TST_DR_3X2.sch`/`TST_DER_3X2.sch`
(`~/.xschem/verilogParse/lib/std28_lib/km_tb_lib/{sym,sch}/TST_DR_3X2.*`):

- A top-level testbench **symbol** (`type=subcircuit`, `template="name=x1"`)
  exposing every stimulus pin (`D`/`INIT`/`CLK`/... plus `VDD,VSS`) and the
  DUT's outputs (`QP1`/`QN1`).
- A **DUT instance** (e.g. `D1`, `MODEL=DG_<Name>`) wired from those pins to
  the real cell subcircuit (own pins `QP`/`QN`/`R`/etc.,
  `verilog_primitive=true`, `schematic=` pointing at the true cell
  schematic).
- **Two dummy-load `IDL_INV1` inverters** (`INV_IDL1`/`INV_IDL2`, params
  `IR=75u IF=75u k=4`) tied to `QP1`/`QN1`, each driving a **5 fF `CAP.sym`**
  (`CLD1`/`CLD2`, `VALUE=5F`) to `VSS` on separate nets (`QN2`/`QP2`). This
  gives the DUT's outputs a fixed, known, SPICE-visible fan-out for
  calibration. It must later be *excluded* from the digital capacitance
  model (see the `overrides.zero_nodes` field in Step 4).
- A **matching behavioral Verilog module** for the DUT (and every leaf
  sub-cell) must already exist in
  `~/.xschem/verilogParse/lib/std28_lib/diglib28_vl.v` (or `ver_lib/`) under
  the exact module name used in the structural netlist (e.g. `DG_DR_3X2`).
  See `DG_DR_3X2`/`DG_DER_3X2` (`diglib28_vl.v:1381`/`:1436`) as templates —
  note the `integer chngs;` activity counter, and, for a gated variant, the
  internal `ENBL` register that suppresses `CLKB` toggling when `D` is
  stable.

## Step 1 — Generate netlists from xschem

```bash
vy run_sim_ui.py <TopSymbol>
```

This auto-generates both `<proj>/<Top>.spice` (SPICE) and `<proj>/<Top>.v`
(structural Verilog) from the same schematic (`gen_spice_netlist`/
`gen_verilog_netlist`, `run_sim_ui.py:423-468`). Equivalent raw xschem
command:

```bash
xschem --rcfile ~/.xschem/xschemrc \
  --tcl "set netlist_type verilog; set netlist_dir <out>" \
  -b -x -q -n <sch>.sch
```

## Step 2 — SPICE ground truth

In the UI: right-click the DUT instance → **Probe Power** (behavioral
B-source models reuse their own internal current-probe V-sources — no
VDD-series ammeter needed, `run_sim_ui.py:5511-5525`), run the SPICE
simulation, then **Measure ▾ → Power…** (mode = spice) with a chosen
**Start after / N periods** window.

You need **at least two** non-overlapping windows whose real transition-event
lists differ in a known way, so the resulting power numbers give independent
equations for Step 5's solve. Pick one window with the transitions you care
about ("active") and one with fewer ("quiet").

**Verify against the real event timeline, not by eyeballing the waveform.**
A window that looks quiet can still contain a real transition — e.g.
`TST_DER_3X2`'s naive `[8,10)×PER` window looked quiet but actually included
a `D`-triggered wake-up pulse at `9.5×PER` (`docs/plan.md:186-188`). Cross-check
candidate windows against `TB_<Top>Chngs.yml` (see Step 6) or the Power
Measurement debug log (`power_meas_debug.log` in the project dir) before
trusting a window's transition count.

## Step 3 — Build the capacitance-table skeleton

```bash
cd /home/martin/IC_Design/Testbenches/NgSpice/SimLib
vy generate_default_input_capacitances.py --top <TopModule>   # input_capacitances.yml, 2 fF/pin default
vy init_static_capacitance.py --top <TopModule>                # writes PowerConfig/<TopModule>/capacitances.yml
```

`init_static_capacitance.py` requires `input_capacitances.yml` to already
exist (raises `FileNotFoundError` otherwise), and creates
`wiring_capacitances.yml` (5 fF/node default) if it's missing. The UI also
auto-runs both of these the first time digital Power is measured for a new
top module (`_ensure_capacitance_table()`, `run_sim_ui.py:6168-6220`), with a
warning dialog that the result uses placeholder values until calibrated.

Bus nets (more than one bit) get a simple per-bit value instead, and the
estimate charges it once per flipped bit. See "Bus nets" in
`docs/Async_Cell_Characterization.md`, section 5.

## Step 4 — Record SPICE calibration measurements

`PowerConfig/<Top>/spice_calibration.yml` is edited by hand only **once**,
for the one-time `known_capacitances_f`/`solve_for` setup (item 4 in the
checklist above). Every `windows` entry after that is recorded through a
dialog, not a text editor — see "Step 4b" below. Nothing in this file needs
hand-editing for `windows` under normal use anymore.

### Step 4a — One-time setup: create the file, fill in `known_capacitances_f`/`solve_for`

The first time you measure digital power for a module with no calibration
file yet, `_check_spice_calibration()` (`run_sim_ui.py`, called from
`_compute_power_from_digital()` right after `_ensure_capacitance_table()`)
auto-generates a scaffold for you — same effect as running:

```bash
vy solve_spice_calibration.py --top <TopModule> --write-template [--vdd 0.8] [--per-ps 100.0]
```

— and pops an info dialog telling you where it went. This is safe to trigger
automatically because it's idempotent: it never overwrites an existing
`spice_calibration.yml`, so it can't clobber real calibration data. The
scaffold's comments list the real candidate node names discovered by walking
the circuit's hierarchy — top-level nodes as `known_capacitances_f`
candidates, each instance's internal (non-port) nodes as `solve_for`
candidates — so you don't have to guess names when filling it in.

**This is the one part of the whole process you edit with a text editor**:
open the scaffold and fill in `known_capacitances_f` and `solve_for` (see
"Determining `known_capacitances_f`" below for exactly how to find each
value — do not guess). Leave `windows: []` alone; the dialog in Step 4b
fills that in.

Until `solve_for` is filled in, `_check_spice_calibration()` shows a
reminder every time you measure digital power for this module, and nothing
else happens automatically.

### Step 4b — Record each window through the Calibration Window dialog

Once `solve_for` is non-empty, the next digital Power measurement for this
module opens a dialog (instead of the old reminder) if `active` or `quiet`
is still missing from `windows`. You'll see it as many times as there are
windows still missing — normally twice: once for `quiet`, once for
`active`.

The dialog has 4 fields and two buttons:

- **Start** — window start, as an expression like `2*PER`.
- **# of Periods** — window duration, in clock periods.
- **Active / Quiet** — which window this is.
- **Power (µW)** — the number you measured yourself in SPICE for this exact
  window (Step 2) — the only value in the whole calibration process that
  comes from you reading a SPICE result, not from a file or a formula.

Click **Calc**: it looks up real transition counts from the digital
simulation's `Chngs.yml` for every node the solve needs (`CLK`'s count is
computed directly as `2 × #-of-Periods` — a clock input can't be internally
gated, so this is never looked up), shows you the full window entry it's
about to write, and flags a few sanity-check warnings if something looks
off (e.g. `CLK`'s real count disagreeing with the `2×periods` expectation,
an Active window where the output never actually transitions, or a Quiet
window whose power isn't well below the Active window's). These are
warnings, not hard blocks — read them, but you can still Save if you're
confident the numbers are right anyway.

Click **Save**: writes just this one window into `spice_calibration.yml`
(merging with — not replacing — any other window and the
`known_capacitances_f`/`solve_for`/`overrides` sections already there), and
tells you in the status bar whether any window is still missing.

`_check_spice_calibration()` also watches the file on every subsequent
digital Power measurement for that module, once both windows are recorded:

- **Filled in, and newer than `capacitances.yml`** (you recorded a window —
  or re-measured SPICE and re-recorded one — since the last solve) — shows
  a 3-button dialog ("Run Solver Now" / "Continue Without Calibrating" /
  "Cancel"), mirroring the existing "Netlist May Be Stale" dialog. "Run
  Solver Now" shells out to `solve_spice_calibration.py --top <Top> --apply`
  for you — this is item 6 in the checklist above, and normally the only
  place you need to click a button rather than type anything.
- **Up to date** — silent, no dialog.

`spice_calibration.yml` is a plain YAML file — every value is a normal
Python dict/list/scalar when loaded (no `repr(tuple)`-string keys like
`capacitances.yml` uses), so it's easy to parse or diff by hand or by
script if you ever want to inspect it directly. A filled-in example (real
data, `TST_DR_3X2` as calibrated on 2026-08-17) looks like this:

```yaml
top: TST_DR_3X2
vdd_v: 0.8
per_ps: 100.0

windows:
    - name: quiet
      start_after: {value: 2.0, unit: PER}
      n_periods: 2.0
      measured_power_w: 72.55e-6
      transitions:            # node_name -> transition count inside this window
          CLK: 4
          CLKB: 4
    - name: active
      start_after: {value: 8.0, unit: PER}
      n_periods: 2.0
      measured_power_w: 184.56e-6
      transitions:
          CLK: 4
          CLKB: 4
          STATE: 2
          QP1: 2
          QN1: 2
          D: 2

known_capacitances_f:       # already-calibrated/pinned values (Farads)
    CLK: 0.48125e-15
    QP1: 7.0e-15
    QN1: 7.0e-15
    D: 7.0e-15

solve_for: [CLKB, STATE]    # unknowns solved from the windows above

overrides:                  # post-solve fixups, re-applied to capacitances.yml every regen
    zero_nodes: [QN2, QP2]
    regs_total_capac:
        STATE: 35.003126e-15
```

Field reference:

- **`windows`** — one entry per SPICE measurement from Step 2, normally
  written by the Step 4b dialog rather than by hand. `start_after`/
  `n_periods` document which real window was measured; `n_periods` (via
  `n_periods × per_ps`) also feeds the solver's math as the window duration.
  `transitions` is the count of real transitions for each named node inside
  that window — the dialog derives these from `TB_<Top>Chngs.yml`
  automatically; if you're ever filling this in by hand instead, use the
  same source (Step 6) or the debug log, never by assumption.
- **`known_capacitances_f`** — node capacitances that are already
  characterized elsewhere and should be treated as fixed constants, not
  solved for. Typically pin capacitances reused across sibling testbenches
  (e.g. `CLK`, since the same physical input buffer is likely shared) and any
  node whose real fan-out is already correctly computed by
  `init_static_capacitance.py` (e.g. `QP1`/`QN1`, the DUT's own outputs into
  the dummy-load inverters). **See "Determining `known_capacitances_f`"
  below for the exact procedure** — this is not a value you can read off any
  file by inspection alone, and the wrong kind of mistake here (see the `T`
  example below) will silently corrupt the whole solve without erroring.
- **`solve_for`** — the node(s) whose capacitance Step 5 solves for. These
  are internal, per-instance nodes that live in `wiring_capacitances.yml`
  under the DUT's own child scope (e.g. `CLKB`/`STATE` inside instance `D1`).
  Cross-instance-reused pin capacitances are never solved for here — put them
  in `known_capacitances_f` instead.
- **`overrides.zero_nodes`** — nodes whose `sink_capac` must be forced to
  zero after every regeneration. Covers the dummy-load rail nodes (`QN2`/
  `QP2`) — `init_static_capacitance.py` correctly computes their real fan-out
  into `CLD1`/`CLD2`, but that fan-out is a separate calibration rail, not
  part of the DUT's own probed current, and must be excluded.
- **`overrides.regs_total_capac`** — the REGS-mode value for `STATE`-type
  nodes (`docs/Power_Minimize.md`'s ALL vs REGS section). REGS mode keeps only
  `CLK`/`CLKB`/`STATE`, dropping `QP1`/`QN1`/`D`; `STATE`'s REGS value must be
  correspondingly larger to absorb what ALL mode tracks separately through
  those nodes. **This value is not derived by the solver** — it comes from a
  second, reduced-term calibration pass. **See "Determining
  `overrides.regs_total_capac`" below for the exact formula and where every
  input comes from.**

**Known REGS limitation:** measuring multiple clock-sharing sibling
flip-flops together over-counts their shared clock-tree ancestor N-fold —
calibrate/measure one instance at a time.

### Determining `known_capacitances_f`

`init_static_capacitance.py` writes the exact same generic placeholder to
**every** node it hasn't characterized — `sink_capac: 2.0, wiring_capac: 5.0,
total_capac: 7.0` (its 2 fF/5 fF defaults) — regardless of what that node
physically is. Opening `capacitances.yml` and copying whatever `total_capac`
a node currently shows is therefore not a valid method; a node can show
`7.0` for two completely different reasons (a real, trustworthy fan-out
calculation, or "nobody has measured this yet"), and the file gives you no
way to tell which just by looking at the number. Work through these three
cases in order for every candidate node listed in `spice_calibration.yml`'s
auto-generated header comment:

**Case 1 — the node is `QP1` or `QN1`.** These are the only two top-level
nodes ever safe to trust from a module's own, still-unsolved
`capacitances.yml`. This is guaranteed by the mandatory "dummy-load wrapper"
schematic convention (see "Prerequisite: xschem schematic conventions"
above): every conforming testbench wires exactly its `QP1`/`QN1` outputs to
`INV_IDL1`/`INV_IDL2` driving a fixed 5 fF `CAP.sym` each. That fan-out is an
engineered constant, not a real property of the DUT being characterized, so
`init_static_capacitance.py`'s number for it is correct by construction. This
is a naming-convention fact, not something you verify numerically — no other
top-level node is ever in this case, no matter what its `total_capac` shows.

  Where to find the value:
  1. Open `PowerConfig/<Top>/capacitances.yml`.
  2. Find the `(0, 0):` block near the top (its trailing comment names the
     testbench scope, e.g. `# TB_TST_TDER_6X2.TST_TDER_6X2`).
  3. Find the entry with `node_name: QP1` (or `QN1`) and read its
     `total_capac` field (units: fF).
  4. Multiply by `1e-15` to convert to farads for `known_capacitances_f`.

  Worked example, from `PowerConfig/TST_TDER_6X2/capacitances.yml`:
  ```yaml
  capacitances:
      (0, 0):  # TB_TST_TDER_6X2.TST_TDER_6X2
          '0':
              node_name: QP1
              total_capac: 7.0
  ```
  → `known_capacitances_f: {QP1: 7.0e-15}`

**Case 2 — any other top-level node (`CLK`, `INIT`, `T`, `LI`, `L`, ...)
whose physical driving circuit is shared with an already-solved sibling
testbench.** Its own module's `capacitances.yml` is never a valid source for
this case (see the placeholder warning above) — you must find the value in a
*different*, already-calibrated module's file.

  Where to find the value:
  1. Identify a sibling testbench directory under `PowerConfig/` whose
     schematic drives the *same* pin through the *identical* physical
     instance — open both schematics in xschem and confirm: same instance
     type (e.g. both use the same clock-buffer symbol for `CLK`), and no
     other net loads it differently between the two testbenches. This is a
     manual schematic comparison; nothing in the file system does it for
     you.
  2. Confirm that sibling's own calibration is actually finished: its
     `PowerConfig/<Sibling>/spice_calibration.yml` has real `windows` entries
     (not `# TODO: fill in from SPICE`), and `vy solve_spice_calibration.py
     --top <Sibling> --apply` has already been run on it.
  3. Open the sibling's `PowerConfig/<Sibling>/capacitances.yml`, its
     `(0, 0):` block, find the matching `node_name`, and read `total_capac`.
     Multiply by `1e-15` (fF → F).

  Worked example: `TST_TDER_6X2`'s `CLK` pin is driven through the same
  clock-buffer instance as `TST_DR_3X2`'s `CLK` pin.
  `PowerConfig/TST_DR_3X2/capacitances.yml`'s `(0, 0):` block shows
  `node_name: CLK, total_capac: 0.48125` → `known_capacitances_f: {CLK:
  0.48125e-15}`.

**Case 3 — neither Case 1 nor Case 2 applies.** You do not know this node's
capacitance yet. Do **not** put a guessed or placeholder value into
`known_capacitances_f` — doing so silently corrupts the solve for every
other unknown, since `_solve_unknowns()` (`solve_spice_calibration.py:174`)
treats everything in `known_capacitances_f` as ground truth with no
validation. Put the node in `solve_for` instead; each additional unknown
requires one additional independent measurement window (the solve requires
`len(windows) >= len(solve_for)`, `solve_spice_calibration.py:182-185`).

  Real example of the Case-3 mistake (since fixed): `TST_TDER_6X2`'s
  `spice_calibration.yml` briefly had `known_capacitances_f: {T: 7.0e-15}`.
  `T` is a data input, not `QP1`/`QN1` (Case 1 doesn't apply), and no
  already-solved sibling's `T` value was found (Case 2 doesn't apply). Its
  `7.0e-15` was `capacitances.yml`'s untouched 2 fF+5 fF placeholder default
  — the same number an unsolved `CLKB` shows before solving, coincidentally
  equal for an unrelated reason. `T` was moved into `solve_for` instead,
  which then needs a third independent measurement window (one that
  isolates `T`'s contribution) alongside the two already used for
  `CLKB`/`STATE`.

### Determining `overrides.regs_total_capac`

Exact expression:

```
regs_total_capac  =  [ E_active − (N_CLK × 0.5 × C_CLK × VDD²) − (N_CLKB × 0.5 × C_CLKB × VDD²) ]  ÷  (N_STATE × 0.5 × VDD²)

where:  E_active  =  measured_power_w × window_s
        window_s  =  n_periods × per_ps × 1e-12
```

This is `_solve_unknowns()`'s own energy equation (`solve_spice_calibration.py:191-199`,
`E = Σ N_i × 0.5 × C_i × VDD²`) run a second time by hand, restricted to just
three terms (`CLK`, `CLKB`, `STATE`) instead of the full set, against the one
window where `STATE` actually transitions.

Every symbol, and exactly where to get it — all seven inputs come from
files you already have; no new SPICE measurement is required:

| Symbol | Where to find it |
|---|---|
| `measured_power_w` | The **active** window's already-recorded value in this module's own `spice_calibration.yml`, under `windows: [{name: active, measured_power_w: ...}]` — the same window and the same number already used for the main `solve_for` solve. "Active" here specifically means the window whose `transitions` dict has a **nonzero `STATE` count** — if none of your recorded windows has one, you cannot compute this yet; you first need to record/measure one where `STATE` transitions (per Step 2 above, cross-checked against `TB_<Top>Chngs.yml`). |
| `n_periods` | Same active window entry, field `n_periods`. |
| `per_ps` | Top of the same `spice_calibration.yml`, field `per_ps`. |
| `VDD` | Top of the same `spice_calibration.yml`, field `vdd_v`. |
| `N_CLK`, `N_CLKB`, `N_STATE` | Same active window entry, its `transitions:` dict, keys `CLK`, `CLKB`, `STATE`. (Per Step 2, these ultimately came from `TB_<Top>Chngs.yml` or the debug log — never from eyeballing a waveform.) |
| `C_CLK` | This module's own `known_capacitances_f.CLK` (already determined via the `known_capacitances_f` procedure above — in farads, use as-is). |
| `C_CLKB` | **Not** from `known_capacitances_f` — `CLKB` is a `solve_for` unknown. Run the normal full solve first: `vy solve_spice_calibration.py --top <Top> --apply`. Read the `CLKB` line from the printed `[solve_spice_calibration] Solved capacitances:` table, or `PowerConfig/<Top>/wiring_capacitances.yml`'s freshly-written `CLKB` value. **Both report femtofarads** — multiply by `1e-15` before using it in the formula above. |

Procedure, in order:

1. Finish `known_capacitances_f`/`solve_for`/`windows`, then run
   `vy solve_spice_calibration.py --top <Top> --apply`. Note the printed
   `CLKB` value (fF) and convert to farads (`× 1e-15`).
2. From the same `spice_calibration.yml`, find the window with a nonzero
   `STATE` transition count.
3. Compute `window_s = n_periods × per_ps × 1e-12`, then
   `E_active = measured_power_w × window_s`.
4. Plug `E_active`, that window's `N_CLK`/`N_CLKB`/`N_STATE`, `known_capacitances_f.CLK`,
   the just-converted `C_CLKB`, and `vdd_v` into the expression above.
5. Write the result (farads) into `overrides.regs_total_capac.STATE`.
6. Re-run `vy solve_spice_calibration.py --top <Top> --apply` — `_apply_overrides()`
   (`solve_spice_calibration.py:243-274`) re-applies it into
   `capacitances.yml`'s `STATE` entry as `regs_total_capac`, automatically
   converting your farads value to femtofarads (`× 1e15`) to match that
   file's units.

Worked, cross-checked example (`TST_DR_3X2`'s real active window, as
calibrated on 2026-08-17): `measured_power_w = 184.56e-6`, `n_periods = 2.0`,
`per_ps = 100.0`, `vdd_v = 0.8`, `transitions: {CLK: 4, CLKB: 4, STATE: 2}`,
`known_capacitances_f.CLK = 0.48125e-15`, solved `C_CLKB = 10.854687e-15`:

```
window_s  = 2.0 × 100.0 × 1e-12               = 2.0e-10 s
E_active  = 184.56e-6 × 2.0e-10               = 3.69120e-14 J
E_known   = 4×0.5×0.48125e-15×0.8²  +  4×0.5×10.854687e-15×0.8²
          = 0.6160e-15  +  13.8940e-15        = 1.4510e-14 J
regs_total_capac = (3.69120e-14 − 1.4510e-14) / (2×0.5×0.8²)
                  = 2.24020e-14 / 0.64
                  = 3.5003126e-14 F  =  35.003126 fF
```

This is the same value now written into `PowerConfig/TST_DR_3X2/spice_calibration.yml`
and, after `--apply`, `capacitances.yml`'s `STATE` entry.

**Historical note**: an earlier calibration of `TST_DR_3X2` used
`measured_power_w = 152.51e-6` (active) / `51.24e-6` (quiet) and solved
`CLKB = 7.525 fF` / `regs_total_capac = 31.646875 fF` (see `docs/plan.md`). Those
numbers came from a different SPICE probe reading than the one documented
here and are superseded — if you find them referenced elsewhere (old
comments, other docs), prefer the values in this section and in the current
`spice_calibration.yml`.

## Step 5 — Solve automatically with `solve_spice_calibration.py`

```bash
vy solve_spice_calibration.py --top TST_DR_3X2                 # dry run: solve + print + verify
vy solve_spice_calibration.py --top TST_DR_3X2 --apply         # write results
```

Dry run solves the linear system and prints the solved capacitances plus a
predicted-vs-measured power table per window, without writing anything.
`--apply` additionally:

1. Writes the solved values (fF) into `PowerConfig/<Top>/wiring_capacitances.yml`.
2. Regenerates `capacitances.yml` by calling `init_static_capacitance.py`'s
   existing logic directly (no reimplementation).
3. Re-applies `overrides.zero_nodes` and `overrides.regs_total_capac` to the
   freshly regenerated `capacitances.yml`.

This **replaces the old manual re-fix-after-every-regen step**. Previously,
re-running `init_static_capacitance.py` alone would silently revert the
`QN2`/`QP2` zeroing (restoring their real fan-out into `CLD1`/`CLD2`) and drop
the `regs_total_capac` field entirely, requiring the calibrating engineer to
remember to hand-patch both every single time — a live example of exactly
this drift sat uncommitted in this repo's own `TST_DR_3X2`/`TST_DER_3X2`
files during the development of this tool. `solve_spice_calibration.py
--apply` does the patch automatically as its last step, every time.

The solve requires at least as many windows as unknowns
(`len(windows) >= len(solve_for)`); with more windows than unknowns it uses a
least-squares fit and the verification table will show the residual per
window — a useful sanity check that the recorded transition counts and
known/solved capacitances are actually consistent with every measurement, not
just enough of them to satisfy a square system.

### Shared per-cell-type capacitance reuse

Every `--apply` also upserts the calibration's node values into a single
repo-root file, `PowerConfig/_cell_capacitances.yml`, keyed by the
diglib28_vl.v standard-cell type it characterized (e.g. `DG_TDR_6X2`) rather
than by the calibrating testbench's own name:

```yaml
DG_TDR_6X2:
    capacitances_f:
        CP: 3.8961e-15
        CN: 3.8961e-15
        STATE: 3.9093725e-14
DG_TDER_6X2:
    capacitances_f:
        CP: 2.297e-16
        CN: 2.297e-16
        QP1: 2.8e-15
        QN1: 2.8e-15
        T: 2.1e-15
        CLKB: 6.63e-15
        STATE: 4.03837e-14
    regs_total_capac_f:
        STATE: 4.59837e-14
```

The cell type is found by walking the calibrating testbench's hierarchy for
its one instantiated `circuit=sync` standard cell (via
`lib/coverage.py`'s `diglib28_circuit_param()`, checked only against the
aggregate `diglib28_vl.v`/`cstm_diglib28_vl.v` files — not the `.mod`/
`ver_lib` caches, which report a `circuit=async/sync` parameter for every
module, composite ones included, and so can't distinguish a real
pre-characterized primitive from e.g. `CNTRM8`). See docs/Power_Minimize.md's
"SPICE calibration scope, for now" note — this is exactly the boundary that
makes the cell type unambiguous to identify this way.

At REGS-mode measurement time, `_compute_digital_power_core()` in
`run_sim_ui.py` consults this file as a fallback for any module that has no
calibration of its own (`_module_has_own_calibration()` — checks
`PowerConfig/<module>/spice_calibration.yml`'s `solve_for` directly, not
whether `capacitances.yml` merely happens to already exist on disk, since a
placeholder file generated in some earlier session persists and must still
be treated as uncalibrated): if every standard-cell type it instantiates is
already in `_cell_capacitances.yml`, the "Calibration not yet set up"
gate (`_check_spice_calibration()`) is skipped entirely and the real,
already-known per-cell values are substituted for the flat placeholder
table wherever they apply — e.g. `TST_CNTRM8` (eight flip-flop instances,
built entirely from `DG_TDR_6X2`/`DG_TDER_6X2`) gets accurate REGS-mode
power immediately, with no `TST_CNTRM8`-specific SPICE calibration cycle,
because both cell types were already calibrated through
`TST_TDR_IN_6X2`/`TST_TDER_IN_6X2`. ALL mode is unaffected — it always
needs the *measured* module's own top-level pins characterized, which this
reuse mechanism doesn't attempt.

**REGS-mode energy is scoped to actual flip-flop instances, not bare node
names.** A composite module can have `CLK`/`CP`/`CN`-named nodes that
belong to a *wrapper*, not a flip-flop — e.g. `TST_CNTRM8`'s own external
`CLK` pin, or `CNTRM8`'s own internal `CP`/`CN` pass-through wire feeding
both counters. `_compute_digital_power_core()` only lets a node contribute
REGS energy when its own scope is an actual `circuit=sync` standard cell
(`diglib28_circuit_param(...) == 'sync'`); a bare name match elsewhere is
zeroed. This also fixes a related attribution gap: when a shared clock
buffer feeds several sibling flip-flops (e.g. `KM_CNTR4E`'s buffer driving
all four `TLD0-3`), the buffer's own intermediate scope isn't
`circuit=sync`, so selecting the *parent* circuit as one measurement used
to drop those flip-flops' `CP`/`CN` energy entirely (the walk-up-only
ancestor search in `_cap_for_idcode_at_or_above()` never looks back down to
a more specific descendant). Every `circuit=sync`-owned occurrence of a
shared id_code is now charged independently, so a parent-circuit REGS
measurement and the sum of its children's individual REGS measurements
agree exactly (verified for `TST_CNTRM8`: both now report 456.9941 µW
where the parent selection previously under-reported 365.5787 µW).

## Step 6 — Run the iVerilog simulation

In the UI: **Simulator: iVerilog**, **Run Simulation**. Internally:
`gen_verilog_tb.py <verilog>.v --ensure-tb` keeps the frozen `TB_<Module>.v`
testbench template in sync via a SHA-256 staleness check, then
`makeTB.py <Module>` runs
`iverilog -g2012 -c <in_files> -o..vvp && vvp ..vvp && vcd2fst`, producing
`~/.xschem/simulations/<module>_tb.vcd`.

`vcd2swift.py`'s `convert()` turns that VCD into `TB_<Top>Map.yml` /
`TB_<Top>Chngs.yml` (per-transition event lists, keyed by the same
`circIndxs`/`nodeIndx` convention as `capacitances.yml`) — this is where you
can look up real transition counts/timings for Step 4, if you'd rather read
them from the event list than the debug log.

**Gotcha:** if an instance inside the schematic is renamed, a fresh **Run
Simulation** is required once — the VCD is keyed by the old instance name
until then, and **Display** alone won't regenerate it (`docs/plan.md:352-368`).

## Step 7 — Measure digital power

**Measure ▾ → Power…** (mode = digital): select instance(s), a
Start-after/N-periods window, and **ALL** or **REGS** mode.
`_compute_power_from_digital()` (`run_sim_ui.py:6322-6713`) re-runs
`vcd2swift.convert()` on the VCD every time (not cached), loads
`capacitances.yml`, sums `0.5 × total_capac × VDD²` per transition with
shallowest-scope dedup and ancestor walk-up, and writes results into the
project's `Measurements.yml` under `power_digital`.

(A related, lighter-weight feature — **Simulation → Activity Rprt** — reports
per-flip-flop transition counts from the VCD's final `chngs` register values.
It's a quick activity summary, not a power measurement.)

## Async cells: transition-class power models

For the batch flow over every async cell (testbenches, SPICE, fit, status) and
the plain-gate toggle model, see `docs/Async_Cell_Characterization.md`.

Everything above is for flip-flops, where energy follows clock and state
toggles. A combinational (`circuit="async"`) cell's energy depends on *which*
inputs changed. In `FADDR_3X2` (a 28-transistor mirror adder) the sum stage
(`N2 = ~SUM`) takes the carry stage's `N1 = ~COUT` as an input. When two
inputs flip together, SUM keeps its value but COUT toggles, and N2 briefly
moves toward the wrong value until N1 settles. That glitch costs up to about
40 µW per period, versus about 10 µW for a single-input change. The plain
behavioural model (two `assign`s) shows none of this in the VCD.

A **power model** keeps the cell's ports, `specify` block and logic, and adds
fictitious 1-bit `E_*` regs. Once per period, at `0.8·PER` (inputs are settled
20% before the end of the period), it compares `{inputs}` with the previous
sample and toggles the `E_*` reg of the first matching transition class. The
digital estimator charges each toggle `½·C_k·VDD²`, where
`C_k = mean class energy / (½·VDD²)` comes from SPICE.

### Files

| File | What |
|---|---|
| `PowerConfig/<Top>/power_classes.yml` | Spec: cell, raw file, input/supply traces, output logic and load, ordered class predicates (Python expressions). The single source for the characterization and the Verilog model. |
| `characterize_cell_power.py` | Per-period SPICE energy → `PowerConfig/<Top>/transition_energy.yml` (per class and per (old→new) pair: n, mean, min, max, spread). `--apply` writes the `C_k` values into `_cell_capacitances.yml` under the cell name. |
| `gen_pwr_model.py` | Generates the `` `ifdef PWR_<CELL> `` model into `~/.xschem/verilogParse/lib/pwr_lib/pwr_diglib28_vl.v`, with the predicates translated to Verilog. Regenerate, don't edit. |
| `<proj>/power_models.yml` | `swap: [FADDR_3X2, ...]`. These cells run as power models on **Run Simulation** (iVerilog). Delete the file or empty the list to go back. |
| `verilogParse/makeTB.py --power-models A,B` | Writes `simulations/diglib28_vl_pwr.v`, a copy of `diglib28_vl.v` without the listed modules, and uses it plus `pwr_diglib28_vl.v` in `in_files`. It also adds `` `define PWR_<CELL> `` to the TB header. `diglib28_vl.v` itself is never changed. (A same-named module can't simply shadow the library one: iverilog parses a `-l` file whole, and a duplicate module is an error.) |

`_compute_digital_power_core()` (`run_sim_ui.py`) finds the `E_*` nodes in
`TB_<Top>Map.json`. They are VCD-only nodes, not in CircuitLib, so they're
not in `capacitances.yml`. It charges them from `_cell_capacitances.yml` in
both ALL and REGS mode, with or without the module's own calibration
(`_power_model_node_caps()`).

### Procedure for one cell

1. Generate the testbench schematic: add the cell to `tst_schematics.yml` and
   run `vy gen_tst_schematic.py TST_<CELL>` (IDL_INV2 driver per input,
   IDL_INV loads + 5 fF on the outputs, like `TST_FADDR_3X2`).
2. `vy run_sim_ui.py TST_<CELL>`: **Probe Power** on the cell instance,
   **Edit Inputs ▾ → Coverage…** (**All (old, new) Input Pairs** with ≥ 3 laps,
   or Random with ≥ 128 periods), run SPICE. Coverage writes the same
   sequence to the SPICE sources and the iVerilog specs.
3. `vy characterize_cell_power.py --top TST_<CELL> --auto`. This one command:
   - writes `power_classes.yml` if it doesn't exist (`init_spec()`): the cell
     is the testbench's one non-`IDL_*` instance; inputs, outputs and their
     logic come from its `diglib28_vl.v` module; `input_drive_traces`, output
     `load_f` (the load IDL's `CIN`) and `zero_nodes` (stimulus and dummy-load
     rails) from the xschem netlist `<proj>/<Top>.spice`; the supply probe is
     `i(vcp_<inst>_vdd)`; VDD and PER from `<proj>/params.yml`;
   - with `class_mode: auto` (the default it writes), rebuilds the class
     table from the run (`auto_classes()`): every (old→new) input pair's mean
     energy is measured, and pairs within ±`merge_tol` (10%) of each other are
     merged greedily in ascending energy into classes `E_01`, `E_02`, …,
     each listing its `pairs`. Pairs the run never visited are reported;
   - calibrates (`--apply`: class energies, input pin capacitances,
     testbench `capacitances.yml` rebuild), generates the Verilog power
     model (`gen_pwr_model.write_module`), and adds the cell to the
     testbench's `<proj>/power_models.yml` (`swap:`), keeping cells already
     listed.
   Set `class_mode: manual` to keep a hand-written class table (`when`
   predicates, as for FADDR_3X2); `--auto` then still calibrates and
   regenerates the model.
4. Switch to iVerilog, **Run Simulation**, then **Measure ▾ → Power…** (digital) on the
   cell instance and compare with the SPICE number for the same window. No
   `spice_calibration.yml` is needed: the flip-flop calibration check is
   skipped for cells with `E_*` entries (`_swapped_power_model_cells()`).

First result of the automatic flow, `TST_HADDRA` (2026-10-13, 128-period
random run, same stimulus in both simulators): 5 auto classes, every class
spread ≤ 10%; pins CIN 1.02 fF, A 1.19 fF. Digital estimate on HADDR
14.96 µW vs SPICE `XHADDR` 15.17 µW (−1.4%); VDUT 18.23 µW vs SPICE
`XHADDR` + input drivers 18.75 µW (−2.8%).

Output-load energy is *not* in `C_k`. `characterize_cell_power.py` subtracts
`½·load_f·VDD²` per output toggle, because the digital estimator already
charges it on the output net in the parent scope. For the characterization
testbench itself, `_apply_power_class_tb_nodes()` sets those nets from the
spec at measurement time: each output net gets its `load_f`, and the
`zero_nodes` (the dummy loads' own output rails, here `SN`/`CON`) get 0.
Nothing is written to `capacitances.yml`, so a regeneration can't undo it. In
a larger design the output nets carry whatever that design's own
`capacitances.yml` says.

**Input pin capacitance.** The characterization testbench drives each input
from a behavioural `IDL_INV2`, whose output is an ideal clamped source
(`BLIM`), so `i(b.<driver>.blim)` is exactly the charge flowing into the
cell's input pin. `characterize_cell_power.py` integrates it over every period
where that input toggles: `C_pin = mean |Q| / VDD` (spec key
`input_drive_traces`). `--apply` stores the result as
`_cell_capacitances.yml` → `<cell>.input_capacitances_f` and rebuilds the
testbench's `capacitances.yml`. `init_static_capacitance.py` uses these values
in place of the 2 fF placeholder for every design that instantiates the cell,
so other designs get them on their next rebuild. For FADDR_3X2, measured on
2026-10-13: A 1.33 fF, B 1.46 fF, CIN 0.95 fF; rising and falling edges agree
to within 3%. In the testbench, the input nets get exactly the pin capacitance
(no placeholder wiring), and the PWL stimulus nets `AN/BN/CINN` are zeroed.

Check of 2026-10-13: the 128-period random SPICE run (not used for fitting)
measured 17.72 µW on `XFADDR: SUPPLY`. Replayed in iVerilog with the power
model, the digital estimate is 18.75 µW (+5.8%). Most of the difference is
the behavioural `SUM` output: its per-input `specify` delays turn some
two-input changes into short SUM glitches (85 SUM edges vs 61 real changes),
and each edge is charged the output load. Selecting the whole testbench
(VDUT) instead adds the input-drive energy: 25.0 µW digital. The SPICE
equivalent is XFADDR plus the three input drivers' delivered energy,
17.72 + 6.88 = 24.6 µW.

### Swift simulator

The Swift simulator (TwosCmplt) can't swap cells, so the `E_*` events are
synthesized after the run instead. With **Simulator: Swift**, the first
digital measurement after a run does the following
(`_load_digital_chngs`):

1. `lib/swift_tb.py` rewrites Swift's `<M>Map/Chngs.json` in vcd2swift's TB
   layout:
   - circIndxs are shifted under a `(0,)` TB scope;
   - times are converted to PER units;
   - each record gets an `id_code` per physical net, from CircuitLib's
     port connections;
   - every node gets a t=0 snapshot record.
2. `lib/pwr_events.py` adds the `E_*` nodes and their toggles for every cell
   in `<proj>/power_models.yml` `swap:`. It samples each instance's inputs at
   `(k + sample_frac)·PER` up to `FinishTime`, and calls the same
   `classify()` (`lib/pwr_classes.py`) as the calibration. This is the same
   rule as the Verilog model, and on the iVerilog dumps the two produce
   identical events.
3. Steps 1 and 2 are written to `SW_TB_<M>Map/Chngs.json` in the dump
   directory. The files are rebuilt when the Swift dump, `power_models.yml`
   or any `power_classes.yml` is newer.

So `power_models.yml` applies to both simulators. iVerilog runs the cell's
power model, and Swift gets the synthesized events. Nothing else in the
estimator differs between the two. One limitation: a port tied to a
bit-select, part-select or concatenation keeps its own `id_code`, so its
events aren't deduplicated with the parent net's. See `docs/SwiftPowerSim.md` for
the design and its verification.

### FADDR_3X2 classes (`d` = number of inputs that changed)

Measured on the 128-period random run of 2026-10-13 (in-sample: ±11% over
4-period windows and ±3% over 8-period windows of total power). Within one
(old→new) pair the energy repeats to within about 8%.

| Class | Condition | µW/period |
|---|---|---|
| `E_S1`   | d=1, COUT unchanged | 9.9 |
| `E_S1CR` | d=1, COUT rises | 15.6 |
| `E_S1CF` | d=1, COUT falls | 24.6 |
| `E_G2RL` | d=2, both rise, SUM=0 | 29.8 |
| `E_G2RH` | d=2, both rise, SUM=1 | 7.1 |
| `E_G2FL` | d=2, both fall, SUM=0 | 15.3 |
| `E_G2FH` | d=2, both fall, SUM=1 (large N2 glitch) | 40.9 |
| `E_D2Q`  | d=2, one rises and one falls | 4.7 (2.0–7.6) |
| `E_D3R`  | d=3, COUT rises | 16.4 |
| `E_D3F`  | d=3, COUT falls | 25.9 |
| idle     | no change (leakage, not modelled) | 0.7 |

## Checklist / pitfalls

See the "Quick checklist" near the top for the full ordered list of what to
do and how often. Pitfalls specifically worth knowing about:

- Follow the dummy-load wrapper convention (two `IDL_INV1` + 5 fF `CAP.sym`
  pairs on `QP1`/`QN1`) so the new testbench is calibratable the same way.
- `input_capacitances.yml` must exist before `init_static_capacitance.py`
  will run (`generate_default_input_capacitances.py` creates it).
- `known_capacitances_f`/`solve_for` are still hand-edited, once per module
  (Step 4a) — do not put a guessed or placeholder value in
  `known_capacitances_f`; see "Determining `known_capacitances_f`" for the
  3-case procedure and a real example of the mistake it catches.
- `windows` entries are recorded through the Calibration Window dialog
  (Step 4b), not by hand — it derives transition counts from `Chngs.yml`
  automatically and warns (without blocking) if `CLK`'s real count disagrees
  with the `2×periods` expectation, an Active window shows zero output
  transitions, or a Quiet window's power isn't well below the Active
  window's.
- `solve_spice_calibration.py --apply` re-applies `zero_nodes` and
  `regs_total_capac` automatically after every regeneration — no more manual
  re-fix-after-regen. But you still have to *trigger* it (click "Run Solver
  Now", or run `--apply` yourself) — it doesn't run silently in the
  background.
- `regs_total_capac` is not derived by the main solve; it comes from a
  separate, reduced-term calibration pass (see "Determining
  `overrides.regs_total_capac`") that must be redone any time `CLKB` is
  re-solved with new measurements — it's easy to leave stale otherwise.
- ALL and REGS mode numbers are not directly comparable to each other, and
  REGS mode over-counts when multiple clock-sharing siblings are measured
  together — calibrate/measure one instance at a time.
- One fresh **Run Simulation** is required after any DUT instance rename;
  **Display** alone won't pick it up.
- Once a module is calibrated, it stays calibrated — steps 0-7 are per
  **module** (e.g. `TST_DR_3X2`), never per circuit or per instance that
  reuses it.
