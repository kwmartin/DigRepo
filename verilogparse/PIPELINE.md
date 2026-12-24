# Verilog → Unified-Netlist → CircuitLib Pipeline

This document describes how the Verilog netlists produced by xschem are converted into Swift-readable YAML files in `CircuitLib`, and how to keep that pipeline correct and up to date.

The pipeline is used by both the iVerilog-first digital simulation flow and the Swift `TwosCmplt` simulator. It spans three projects:

- `/home/martin/.xschem/verilogParse/` — parsers, xschem helpers, and `vcd2swift.py`.
- `/home/martin/IC_Design/Testbenches/NgSpice/SimLib/` — SPICE characterization and standard-cell testbenches.
- `/home/Dropbox/programming/Swift/TwosCmplt/` — `Resources/CircuitLib/*.yml` consumed by the Swift simulator.

## Pipeline stages

```
xschem schematic
      ↓  (netlist to Verilog)
  <module>.v   (in ver_lib/, dig_lib/, or proj_lib/)
      ↓  parse_verilog.py
  <stem>.ast   (in ast_modules/)
      ↓  parse_ast.py
  <module>.mod (in mod_modules/)
      ↓  parse_mod.py  ──→  CircuitLib/<module>.yml  (copy for Swift)
  <module>.unl (in unl_modules/)
```

The dependency tracker records mtimes and a SHA-256 of the Verilog source in `CircuitLib/pipeline_deps.yml`. It is updated automatically whenever the pipeline completes successfully.

## Quick reference

```bash
vy lib/module_index.py check          # show all not-clean modules
vy lib/module_index.py update-all     # try to fix everything
vy lib/module_index.py run MODULE     # fix one specific module
vy lib/module_index.py ensure MODULE  # fix only if needed
vy lib/module_index.py build          # rescan source dirs, rebuild index
vy lib/module_index.py update-aggregate  # refresh ver_lib from its sources, update all affected modules
vy lib/module_index.py stale          # schematic-derived cells whose .sch/.sym is newer than ver_lib
vy lib/module_index.py refresh        # re-netlist every stale cell into ver_lib (+ rebuild it)
vy lib/module_index.py refresh MTCH4  # force one or more cells, stale or not

# Older single-file driver, still valid:
vy update_unl.py /path/to/MODULE.v
vy update_unl.py --check
vy update_unl.py --update-all --dry-run
vy update_unl.py --update-all
```

`vy` expands to the project's Python virtual-environment interpreter.

---

## Checking pipeline status

```bash
vy lib/module_index.py check
```

Output example:
```
[module_index] 291/294 modules clean.
  TST_DLUSR_7X2   missing: unl        ver_lib/TST_DLUSR_7X2.v
  coeffPre_TB     missing: unl        proj_lib/TB_coeffPre.v
  BUF_BIAS_VAMS   missing: mod, unl   proj_lib/cstm_diglib28_vl.v
```

The `stale_reason` column tells you exactly which pipeline stage failed:

| Reason | Meaning |
|---|---|
| `missing: ast` | `parse_verilog` never ran for this source file |
| `missing: mod` | `parse_ast` failed or source file has no `.mod` output |
| `missing: circuit_lib` | `parse_mod` did not write the CircuitLib copy |
| `missing: unl` | `parse_mod` failed to produce the final `.unl` |
| `verilog content changed` | Source `.v` file has changed; pipeline needs re-run |
| `ast/mod/unl missing` | Multiple stages missing; likely pipeline never ran |

The persistent status file is:

```
~/Dropbox/programming/Swift/TwosCmplt/Resources/CircuitLib/module_index.yml
```

Open it in any text editor to see `clean: true/false` and `stale_reason` for every known module.

---

## Fixing pipeline failures

### Attempt automatic repair

```bash
vy lib/module_index.py update-all
```

Rescans all source directories, then runs `parse_verilog → parse_ast → parse_mod` for every not-clean module. Prints a summary at the end:

```
[module_index] Done — 3 ok, 2 failed, 0 skipped.
[module_index] Failed modules (check schematics / verilog source):
  TST_DLUSR_7X2   ver_lib/TST_DLUSR_7X2.v
  coeffPre_TB     proj_lib/TB_coeffPre.v
```

### Fix one module

```bash
vy lib/module_index.py run DVDR4
```

Forces the full pipeline for a single module regardless of current status. Useful after editing a schematic and re-exporting its Verilog.

### Ensure a module is clean (run only if needed)

```bash
vy lib/module_index.py ensure DVDR4
# returns: already_clean | success | fail
```

### Skipping known-broken modules

Some modules have real, understood bugs in their Verilog source that just
aren't fixed yet (tracked per-project, e.g. SimLib's `docs/ToDo.md`). Left alone,
`update-all` re-attempts them — and reprints a full traceback — on *every*
invocation, even when nothing you're currently working on needs them.

List such modules in `lib/module_index_skip.yml`:

```yaml
CMPL: {}
Sine: {}
```

`update_all()` skips any module listed there outright, logging one line
instead of attempting the pipeline:

```
[module_index] SKIP CMPL: known-broken (see lib/module_index_skip.yml)
```

This registry only affects `update-all`'s full-library sweep. `run MODULE` /
`ensure MODULE` for that exact module, and anything that transitively
*depends* on it, are unaffected — they'll still surface a real failure if
the bug actually matters for what you're doing. Remove a module's entry
once its underlying bug is fixed, so it re-enters the normal pipeline and
its `ok`/`fail` status is tracked again.

---

## Keeping `ver_lib/` in step with its sources

`ver_lib/` holds two kinds of per-module file. Each has its own source and its own staleness check:

| Kind | Source | Detected stale when | Refreshed by |
|---|---|---|---|
| Standard cells (`DG_*`) | `lib/std28_lib/diglib28_vl.v` | its content hash changes | re-split (next section) |
| Schematic cells (symbol has `verilog_netlist=true`: MTCH4, CNTRM8, CLA8, ...) | the cell's own `.sch` | its `.sch` or `.sym` is newer than `ver_lib/<Cell>.v` and its contents changed | batch xschem re-netlist (`lib/ver_lib_refresh.py`) |

**Both happen automatically.** `run_sim_ui.py` calls `module_index.update_aggregate_libraries()` whenever it prepares a Verilog run (startup, Run Simulation, Redo Ntlst). That function:

1. re-netlists every stale schematic cell **the current testbench contains**, several at a time, with `xschem -b -x -q -n` (netlist type verilog) and splits the result back into `ver_lib/` with `write_modules()`, logging `[ver_lib] MTCH4: MTCH4.sch newer than MTCH4.v -- re-netlisting MTCH4.sch`;
2. re-splits `diglib28_vl.v` if its hash changed;
3. re-runs the pipeline for every not-clean module **the current testbench reaches**. Not-clean modules nothing in this testbench uses are listed on one line as left alone instead of being rebuilt (and failing) on every startup.

So after editing a schematic cell, just restart `run_sim_ui.py` (or click Redo Ntlst). To force it without the GUI:

```bash
vy run_sim_ui.py --refresh-verilog MTCH4        # from SimLib; several names, or none = all stale
vy lib/module_index.py refresh MTCH4            # same, from verilogParse
vy lib/module_index.py stale                    # just report
```

### How staleness is known: the provenance header

xschem writes `// sch_path:` (and, for expanded children, `// sym_path:`) before every module in a Verilog netlist. `write_modules()` copies them into the per-module file:

```verilog
`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CNTRM8.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/CNTRM8.sym

module CNTRM8 #(
```

`ver_lib_refresh.scan()` compares those files' mtimes with the `.v` file's. A newer file with the contents recorded in `.cache/ver_lib_sources.json`
(as after a git merge) is not stale. Until 2026-12-23 the date alone decided, for every cell of the library: after a commit that touched every symbol,
the start of one test bench netlisted 457 cells one by one in 87 s, and no netlist changed. Files written before headers existed are matched to `<Cell>.sym` with `verilog_netlist=true` under `lib/std28_lib/` (symbol-only cells such as CAP and RES have no schematic and are ignored). After their first refresh they carry the header. Cells split from `diglib28_vl.v` get no header.

`stale` also reports `no_sch` when a recorded schematic no longer exists; such a `ver_lib` file is a leftover and can be moved out.

### Port order: netlisted through the symbol

xschem gives a module different port orders depending on how it reaches it: expanded inside a parent, the ports follow the **symbol's** pin order; netlisted as the top level, they follow the **schematic's** ipin/opin order. Parents instantiate the former, so a cell is re-netlisted through a throwaway wrapper schematic (`~/.xschem/simulations/ver_lib_refresh/VLRWRAP_<Cell>.sch`) holding one instance of its symbol; the wrapper's own module is dropped before splitting. A file whose header has no symbol (a testbench top such as `TST_CNTRM8`) is netlisted as the top level, as it originally was.

If a stale pin order lingers after a symbol edit, it is the cached entry in `~/.xschem/ast_modules/pinOrder.yml`: `parse_ast.py` prefers it over the Verilog. Remove that cell's block and run `vy lib/module_index.py run <Cell>`.

The data of each `pinOrder.yml` is also kept in `.cache/pin_order_*.pickle` (since 2026-12-22, `read_pin_order` in `lib/IOyaml.py`), because parsing
these files took 1.1 s of the 2.4 s per model. A kept copy is used only while the file's content is the same, so `pinOrder.yml` can be edited
as before and nothing has to be cleared. Without these copies the YAML files are read, only more slowly.

### Never refreshed: hand-written models

Two kinds of `ver_lib` file are never re-netlisted or overwritten:

- cells whose symbol sets `verilog_primitive = true` (KM_AND2_DIFF, KM_MX_DIFF, DVD2_QD, ...): xschem never expands them, and their `.v` is a hand-written behavioural model;
- header-less files whose body is not xschem netlister output (no `(` line followed by `input wire ...` ports), such as KM_SLTCH: hand-written, whatever the symbol says.

`refresh <Cell>` on one of these prints `hand-written model -- not overwritten` and exits non-zero.

---

## Updating aggregate library files (`diglib28_vl.v`)

Most of the standard-cell library is maintained as one consolidated Verilog file:

```
lib/std28_lib/diglib28_vl.v
```

That file is split into per-module files in `ver_lib/` by `lib/utils.py:separate_modules()`. The per-module files in `ver_lib/` are the canonical pipeline sources: `module_index.py` and `update_unl.py` prefer `ver_lib/DG_FOO.v` over the aggregate `diglib28_vl.v` whenever both define the same module.

Therefore, after editing any module inside `diglib28_vl.v`, you must re-split the aggregate file before the pipeline sees the change.

### Update all modules from the aggregate file

```bash
vy lib/module_index.py update-aggregate
```

This command:

1. Re-netlists every stale schematic cell into `ver_lib/` (see above).
2. Calls `separate_modules(lib/std28_lib/diglib28_vl.v)` to regenerate every `ver_lib/*.v` file derived from the aggregate, if the aggregate's content hash changed.
3. Calls `update-all` to re-run the pipeline for every module whose `ver_lib/*.v` file changed (or was newly created). With `--roots TOP [...]` only modules reachable from those tops are rebuilt.
4. Refreshes `module_index.yml`.

### Update a single module after editing it in the aggregate file

If you changed only one module (for example `DG_DR_3X2`) and want to avoid rebuilding every derived module:

```bash
vy lib/utils.py lib/std28_lib/diglib28_vl.v
vy lib/module_index.py run DG_DR_3X2
```

The first command re-splits the whole aggregate, but the second command only re-runs the pipeline for `DG_DR_3X2`. Other affected modules remain stale until you run `update-all`.

### Why not rely on the aggregate file directly?

`parse_verilog.py` writes its AST output using the source file stem. If the aggregate file were used as the canonical source, editing one module would force a full re-parse of every module in the aggregate on every change, and the dependency tracker would attribute all of those changes to a single file. Splitting into `ver_lib/` keeps the pipeline incremental and makes `module_index.py` reporting precise.

---

## Iterative workflow after editing schematics or Verilog

1. Edit the schematic in xschem, or edit a module in `diglib28_vl.v`.
2. Restart `run_sim_ui.py` (or click Redo Ntlst): stale schematic cells are re-netlisted and `diglib28_vl.v` is re-split automatically. Without the GUI:
   ```bash
   vy lib/module_index.py update-aggregate
   # or, for one schematic cell:
   vy lib/module_index.py refresh MODULE_NAME
   ```
3. Re-run the pipeline for the changed module:
   ```bash
   vy lib/module_index.py run MODULE_NAME
   ```
4. Check overall status:
   ```bash
   vy lib/module_index.py check
   ```
5. Repeat for each failing module until the check is clean.

---

## The `circuit` parameter is now mandatory

`parse_ast.py` no longer injects a default `circuit` value and no longer infers it from the module body. Every Verilog module that is parsed through the pipeline must explicitly declare:

```verilog
parameter circuit = "async";   // combinational / transparent latch
parameter circuit = "sync";    // clocked (edge-sensitive outputs only)
parameter circuit = "subcirc"; // hierarchical sub-circuit (mapped to sync for Swift)
```

If a module lacks this parameter, the pipeline will fail with a clear error such as:

```
ValueError: Module 'DG_INV_1X1' has no 'circuit' parameter. Add parameter circuit = ...
in the Verilog/schematic; it will not be inferred automatically.
```

This requirement exists because a wrong `circuit` value silently breaks Swift simulations. `sync` assumes outputs only change on a clock edge; applying it to a combinational gate suppresses output transitions between edges.

### How to find symbols that need `circuit`

Run the report generator:

```bash
vy list_missing_circuit_symbols.py [report_path]
```

Default output is `missing_circuit_symbols.txt` in the repo root. It lists every digital symbol whose `MODEL=` has a `.mod` file but whose Verilog source does not declare `parameter circuit`.

Current counts (as of the last run):

- 255 digital symbols missing `circuit`
- 2 already explicit in Verilog

### Preparing the fix list

Generate an editable YAML starter directly from the missing-circuit report:

```bash
vy list_missing_circuit_symbols.py --output-yaml circuit_values.yml
```

The file contains one line per affected module with a `TODO` placeholder and a comment showing the symbol path:

```yaml
# Generated from list_missing_circuit_symbols.py
DG_INV_1X1:  TODO   # std28_lib/diglib28/sym/INV1_1X1.sym
DG_DFFR_3X2: TODO   # std28_lib/diglib28/sym/DFFR_4X2.sym
CLA1:        TODO   # std28_lib/km_lib/sym/CLA1.sym
```

Edit each `TODO` to the correct value:

```yaml
DG_INV_1X1:  async
DG_DFFR_3X2: sync
CLA1:        async
```

Rules of thumb:

- Pure combinational gates (inverters, buffers, AND/OR/XOR gates, full adders, carry-lookahead logic) → `async`
- Flip-flops, registers, anything with `posedge`/`negedge` sensitivity → `sync`
- Hierarchical sub-circuits intended to be expanded by Swift → `subcirc`
- Transparent latches and mixed clocked/combinational blocks need careful thought; if unsure, leave `TODO` and fix the schematic or Verilog manually

You can delete any line you do not want the script to touch. The script skips `TODO`, `TBD`, blank, and otherwise invalid values automatically.

### How to add `circuit` to many modules

After editing `circuit_values.yml`, apply the values to both Verilog and symbol files:

```bash
# Preview changes first
vy fix_circuit_params.py circuit_values.yml --dry-run

# Apply changes (creates .v.bak and .sym_bak backups)
vy fix_circuit_params.py circuit_values.yml
```

What the script does for each line:

1. Verifies the requested value is one of `async`, `sync`, or `subcirc`; skips `TODO`/`TBD`/blank.
2. Locates the Verilog module and the xschem symbol file by `MODEL=` name.
3. Checks whether `parameter circuit` already exists and is correct.
4. If correct, reports "already correct" and makes no change.
5. If missing, inserts `parameter circuit = "value"` into the Verilog module and updates the symbol K-block (`template=`, `generic_type=`, `extra=`, and `verilog_format=`).
6. If the existing value differs, it refuses to overwrite unless `--force` is given.

You can pass `--force` to overwrite pre-existing wrong values, but use it with care.

---

## Retemplating symbols

When the symbol `K_tmpl` in `lib/templates.py` changes, update every symbol that has a related schematic:

```bash
vy fix_circuit_params.py --retemplate-symbols --dry-run
vy fix_circuit_params.py --retemplate-symbols
```

This preserves the existing `circuit=` value and any custom K-block lines such as `verilog_primitive = true` or `schematic=`. To retemplate only specific symbols, list them in a file:

```bash
vy fix_circuit_params.py --symbol-list symbols.txt --dry-run
vy fix_circuit_params.py --symbol-list symbols.txt
```

For the theory behind the escape sequences, see `XSCHEM_SYMBOL_ATTRIBUTES.md`. For a detailed single-symbol workflow, run:

```bash
vy fix_circuit_params.py --help-detailed
```

### Symbol parameters (`symbol_params.yml`)

Symbols whose subcircuits take SPICE or Verilog parameters (e.g. `IDL_INV`'s `IR=205u IF=215u`, `IDL_INV1`'s `k=1`) declare them in a `symbol_params.yml` in their sym directory (`lib/std28_lib/diglib28/sym/`, `lib/std28_lib/km_lib/sym/`). Every K-block regeneration — retemplate, `--symbol-list`, or a `circuit_values.yml` mapping run — re-injects these params into `format=`, `verilog_format=`, `template=`, and `generic_type=`, so parameters cannot be silently dropped again. Schema and worked examples: `XSCHEM_SYMBOL_ATTRIBUTES.md` → "Subcircuit parameters"; design: `SPICE_SUBCKT_PARAMS_PLAN.md`.

Two safety nets apply to symbols without a YAML entry:

- **Token preservation**: unknown `NAME=value` tokens in the existing K block are carried forward with a warning and a suggested YAML snippet.
- **Hard validation**: if the rendered `format=`/verilog_format= references a token with no default in `template=`, the rewrite is refused (this is the exact shape of ngspice's `Error: Undefined parameter`).

Hand-maintained symbols: list them under `manual:` in the directory's `symbol_params.yml` (e.g. `spice/sym/idiode.sym`, which has a hand-written `spice_sym_def`). They are reported as `skipped (manual)` and never modified.

If parameters are lost despite this (e.g. from an old `.sym_bak`), restore:

```bash
vy fix_circuit_params.py --restore-spice-params --dry-run
vy fix_circuit_params.py --restore-spice-params
```

This compares each symbol against its `.sym_bak` **and** its YAML entry, re-rendering anything missing. Note the `.sym_bak` contains the state at the *first* modification — for IDL_INV it was already param-less, so the YAML entry (not the backup) is the authoritative source there.

Duplicate `KEY=` tokens in `template=`/`generic_type=` (checker's `DUP_TEMPLATE_KEY` findings) can be cleaned with:

```bash
vy fix_circuit_params.py --dedupe-template --dry-run
vy fix_circuit_params.py --dedupe-template
```

Only identical-value duplicates are removed (first occurrence kept); conflicting duplicates are reported and refused for manual decision. Lines whose value is a whitespace-containing expression (e.g. LIM's `FUNC`) are skipped. The run also normalizes missing EOF newlines.

Related setting: per-instance parameter overrides on schematics (e.g. `IF=300u` on one IDL_INV instance) survive instance cleanup only if the model is listed in `glbls.module_intentional_instance_params` (`lib/glbls.py`); `DG_INV4_1X1` (`IR`, `IF`) and `DG_INV2_1X1` (`IR`, `IF`, `k`) are registered.

---

## Diagnosing failures that won't auto-fix

Some failures require manual intervention:

### Missing sub-module (`DG_DLUSR_7X2 not in any verilog source directory`)

The module being processed instantiates a sub-circuit whose `.v` file does not exist in any of `vrlg_drctrys` (`dig_lib/`, `proj_lib/`, `ver_lib/`). If its symbol has `verilog_netlist=true`, one command netlists it into `ver_lib/` and builds it:
```bash
vy lib/module_index.py refresh DG_DLUSR_7X2
```
Otherwise its Verilog has to be written by hand (or added to `diglib28_vl.v`).

### TB module needs its DUT first (`coeffPre_TB` needs `coeffPre`)

Testbench modules instantiate the design-under-test. If the DUT's pipeline has never run, the TB will fail too. Fix the DUT first:
```bash
vy lib/module_index.py run coeffPre     # fix DUT first
vy lib/module_index.py run coeffPre_TB  # then TB
```

### Analog / VAMS cell (`BUF_BIAS_VAMS`)

Modules defined in multi-module library files that contain analog or VAMS constructs may produce no `.mod` output because `parse_ast` does not handle them. These need schematic-level investigation to determine whether a digital behavioral model should replace the analog cell.

### `parse_mod` crash on a specific module

Run the pipeline manually with the debugger to inspect the failure:
```bash
vdb parse_mod.py ~/.xschem/mod_modules/MODULE_NAME.mod
```

Common causes and fixes found so far:

| Error | Cause | Fix |
|---|---|---|
| `KeyError: 'value'` on params | `parse_ast` lost param value for ident-type override (`.VCCPIN(VDD)`) | Fixed in `parse_ast.py p_param_arg` |
| `parameter 'nbits' not found in ['None']` | Positional param override (`#(16)`) stored with no name | Fixed in `parse_mod.py _resolve_params` |
| `We shouldn't be adding node X twice` | Shared net (VDD/VSS, bus) appears as output of multiple instances | Fixed in `parse_mod.py add_nodes` |

---

## Source directories scanned

Defined in `lib/glbls.py` as `vrlg_drctrys`:

| Directory | Contents |
|---|---|
| `~/.xschem/dig_lib/` | Standard-cell library (individual and aggregate `.v` files) |
| `~/.xschem/proj_lib/` | Project-specific cells and library files |
| `<repo>/ver_lib/` | Per-module `.v` files split from `diglib28_vl.v` and from xschem netlists of `verilog_netlist=true` cells (canonical for shared modules; see "Keeping `ver_lib/` in step with its sources") |

Note: many modules in `dig_lib/` appear in both individual files (`DG_AND2_2X1.v`) and aggregate library files (`diglib28.v`). `check` reports these as duplicates — this is expected and not an error.

---

## Dependency-aware pipeline skipping

`gen_verilog_tb.py` and `run_sim_ui.py` share a single dependency manifest:

```
~/Dropbox/.../TwosCmplt/Resources/CircuitLib/pipeline_deps.yml
```

Each module entry records:

- `verilog` source path
- `timestamps` for `.v`, `.ast`, `.mod`, CircuitLib `.yml`, and `.unl`
- `hashes` for the Verilog source content and for the parser scripts (`parse_verilog.py`, `parse_ast.py`, `parse_mod.py`, and `lib/utils.py`, which writes CircuitLib)

`run_pipeline_if_needed()` consults this file before running the pipeline:

- If the Verilog source mtime/hash and parser-script hash are unchanged, the pipeline is skipped.
- If the mtime changed but the content hash is the same (e.g. git checkout or rsync), the pipeline is still skipped.
- If the Verilog content changed or any parser script changed, the pipeline re-runs.

### Retired source paths

The recorded `verilog` path is the one checked, with one exception. A path in
a directory the pipeline no longer reads (not a source directory in
`glbls.vrlg_drctrys`, not `glbls.sim_dir`, and not a top level's own netlist
`<project>/verilog/<top>.v`) is *retired*: its copy never changes, so checking
it would keep an old CircuitLib entry for good. For such a module,
`module_index._is_clean` checks the index's file instead, and a content
difference makes the module not clean, so the next Run (or
`regen_power_testbench.py`) rebuilds it and records the new path.

Example (2026-10-28): DG_DLUX_7X2 was recorded at `~/.xschem/ver_lib/`, the
pre-`verilogParse/ver_lib` location. Its CircuitLib entry, built 2026-10-15
without STATE/CLKB, was never rebuilt, and Swift's power estimate for
TST_DLUX_7X2_CAL came out at half iVerilog's. A testbench's netlist in its
project directory and its split copy in `ver_lib/` differ by design, so for
those the recorded path still decides.

### Forcing a re-run

To force the pipeline regardless of dependency status:

```bash
# Option 1: delete the dependency entry for the module
rm ~/Dropbox/.../TwosCmplt/Resources/CircuitLib/pipeline_deps.yml

# Option 2: touch the source Verilog netlist
touch /path/to/MODULE.v
vy gen_verilog_tb.py /path/to/MODULE.v

# Option 3: use module_index.py run MODULE (forces full pipeline)
vy lib/module_index.py run MODULE
```

---

## Pipeline output directories

| Stage output | Directory |
|---|---|
| `.ast` | `~/.xschem/ast_modules/` |
| `.mod` | `~/.xschem/mod_modules/` |
| CircuitLib copy (`.yml`) | `~/Dropbox/.../TwosCmplt/Resources/CircuitLib/` |
| `.unl` | `~/.xschem/unl_modules/` |
| `module_index.yml` | same as CircuitLib |
| `pipeline_deps.yml` | same as CircuitLib |

---

## Checking CircuitLib consistency

CircuitLib copies can become stale even when mtimes look current (for example after a manual edit or a partial rebuild). Run:

```bash
vy update_unl.py --check-circlib
```

This reports any `.yml` in `CircuitLib` whose `circuit` parameter differs from the corresponding `.mod` file, or which has no corresponding `.mod` file at all.

If a mismatch is found, rebuild the module:

```bash
vy lib/module_index.py run MODULE_NAME
# or
vy update_unl.py /path/to/MODULE.v
```

---

## Cleaning up stale CircuitLib files

If `--check-circlib` reports `.yml` files with `no matching .mod file`, they are orphaned. You can delete them manually after confirming they are no longer needed:

```bash
rm /home/Dropbox/programming/Swift/TwosCmplt/Resources/CircuitLib/ORPHAN.yml
```

Orphaned files that remain will continue to be flagged on every consistency check.

---

## Cleaning the entire pipeline output

If you suspect widespread staleness or corruption, you can remove intermediate files and rebuild from scratch. Be careful — this destroys all generated outputs and the dependency tracker:

```bash
# Stop and think before running this.
rm -rf ~/.xschem/ast_modules/*
rm -rf ~/.xschem/mod_modules/*
rm -rf ~/.xschem/unl_modules/*
rm -f  /home/Dropbox/programming/Swift/TwosCmplt/Resources/CircuitLib/*.yml
rm -f  /home/Dropbox/programming/Swift/TwosCmplt/Resources/CircuitLib/pipeline_deps.yml
rm -f  /home/Dropbox/programming/Swift/TwosCmplt/Resources/CircuitLib/module_index.yml
```

After a full clean, you must re-run the pipeline for every module you want to restore. There is currently no "rebuild everything" command because the mapping from module names to primary Verilog files is not globally recorded; use `lib/module_index.py update-all` to rebuild whatever is indexed, then handle missing modules individually.

---

## Periodic maintenance checklist

- [ ] Run `vy list_missing_circuit_symbols.py` after adding new digital symbols.
- [ ] Run `vy check_symbol_k.py` after hand-editing any `.sym` K block or `symbol_params.yml` (exit 1 = ERROR; see the "Symbol parameters" section above).
- [ ] Run `vy lib/module_index.py --check` after changing any Verilog source.
- [ ] Run `vy update_unl.py --check-circlib` before running Swift simulations.
- [ ] Run `vy lib/module_index.py update-aggregate` after editing `lib/std28_lib/diglib28_vl.v`.
- [ ] Review and delete orphaned CircuitLib files flagged by `--check-circlib`.
- [ ] Check git status in `verilogParse/` before committing; do not commit `missing_circuit_symbols.txt` unless you intend to keep it as documentation.

## See also

- `CLAUDE.md` — pipeline overview and key conventions
- `Power_Minimize.md` and `Power_Minimize_Remaining.md` — power-minimization flow that consumes this pipeline
- `parse_ast.py` — parser now enforces explicit `circuit`
- `lib/deps.py` — dependency and consistency checking
- `lib/module_index.py` — top-level update driver
- `lib/module_index_skip.yml` — known-broken modules `update-all` skips outright
- `update_unl.py` — older single-file update driver
- `fix_circuit_params.py` — batch apply circuit values
- `list_missing_circuit_symbols.py` — report generator
