# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this project does

EDA toolchain that parses Verilog netlists produced by xschem, converts them through a pipeline into hierarchical YAML circuit descriptions ("unified netlist" format), and generates simulation testbenches. A PySide6 GUI (`waveform_edit.py` / `wave_edit.py`) edits digital and analog waveform specs for those testbenches.

## Symbol K-block maintenance (`fix_circuit_params.py`)

This is the tool that (re)generates the `K {…}` block of every xschem symbol —
`format=`, `verilog_format=`, `template=`, `generic_type=`, `extra=` — from
`lib/templates.py:K_tmpl`, injecting SPICE/Verilog parameters declared in each
sym directory's `symbol_params.yml` (design: `SPICE_SUBCKT_PARAMS_PLAN.md`,
mechanics: `XSCHEM_SYMBOL_ATTRIBUTES.md`). Run with `vy`:

```bash
# Blanket regeneration of every symbol with a related schematic
# (preview first; also cleans schematic instance attrs unless --no-clean-instances)
vy fix_circuit_params.py --retemplate-symbols --dry-run
vy fix_circuit_params.py --retemplate-symbols

# Restore parameters lost from a symbol vs its .sym_bak / symbol_params.yml
vy fix_circuit_params.py --restore-spice-params --dry-run

# Retemplate only the symbols listed in a file
vy fix_circuit_params.py --symbol-list symbols.txt --no-clean-instances
```

Status (2026-08-01): `--restore-spice-params` **has been run** (IDL_INV,
IDL_INV1, RES, KM_GM2, NMOSCAP_18 restored). `--retemplate-symbols` **has been
run** and the library is converged (dry-run shows 0 pending updates).
Symbols listed under `manual:` in `symbol_params.yml` (e.g. `idiode`) are
never touched by any mode. Note: IDL_INV uses `MODEL=DG_INV4_1X1`; IDL_INV1
was deliberately moved to `MODEL=DG_INV2_1X1`.

**`check_symbol_k.py`** — read-only validator for K-block values; run it
after any hand edit of a symbol or `symbol_params.yml`:

```bash
vy check_symbol_k.py                # all library symbols; exit 1 on ERROR
vy check_symbol_k.py FILE.sym ...   # specific symbols
vy check_symbol_k.py --yaml-only    # validate symbol_params.yml files only
```

Checks include: format/verilog_format @tokens without template defaults
(ngspice "Undefined parameter" shape), invalid/missing circuit=, broken
verilog_format escapes, duplicate template keys, name=name=None hygiene,
symbol_params.yml↔K-block drift, and YAML syntax/orphans. Manual symbols
get structural checks too. Full-library runs leave a `check_symbol_k.txt`
report in every scanned sym directory (timestamped state at last run;
git-ignored as regenerable; suppress with `--no-write-reports`).

## Pipeline (in order)

1. **`getPinOrder.py`** — reads pin ordering from xschem `.sym` files in `glbls.libs`; writes `pinOrder.yml` files to `glbls.pinOrdrFls`.
2. **`parse_verilog.py <file.v>`** — calls pyverilog to parse Verilog; writes `~/.xschem/ast_modules/<module>.yml` (AST string) and `<module>.ast` per module.
3. **`parse_ast.py <file.yml>`** — PLY LALR(1) parser that converts the pyverilog AST text representation into structured `.mod` YAML dicts in `~/.xschem/ast_modules/`.
4. **`cnvrt2Yalsim.py <module>.mod`** — converts `.mod` dicts to simulation-ready unified netlist YAML (`.unl`).
5. **`makeTB.py <module>`** / **`makeTB2.py`** — generates Verilog testbenches from YAML simulation specs in `~/.xschem/modules/`.
6. **`ver2Unified.py <file.v>`** — top-level orchestrator that runs steps 1–4 in sequence.

## Running scripts

```bash
# Debugger (vdb alias)
vdb parse_verilog.py ../simulations/Qd_DDFS_TB.v
vdb parse_ast.py ~/.xschem/ast_modules/Qd_DDFS_TB.yml
vdb cnvrt2Yalsim.py ~/.xschem/mod_modules/TFF.mod

# Top-level (runs full pipeline)
python ver2Unified.py /home/martin/.xschem/simulations/Qd_DDFS_TB.v

# Re-run pipeline for one module (also updates CircuitLib and pipeline_deps.yml)
vy update_unl.py ver_lib/DVDR4.v

# Re-netlist schematic cells whose .sch/.sym is newer than ver_lib/<Cell>.v
vy lib/module_index.py stale               # report only
vy lib/module_index.py refresh [CELL ...]  # all stale cells, or the named ones

vy is an alias for /home/Dropbox/programming/Python/lib/venv312/bin/python3

# Check / rebuild stale modules
vy update_unl.py --check                   # list stale modules
vy update_unl.py --update-all --dry-run    # preview what would run
vy update_unl.py --update-all              # re-run all stale modules

# Waveform editor
python waveform_edit.py <basename>        # loads <basename>.yml
python wave_edit.py <basename>
```

`vdb` = `/home/Dropbox/programming/Python/lib/venv/bin/python3 -m pdb` (defined in `~/.bash_aliases`). Python interpreter: `/home/Dropbox/programming/Python/lib/venv/bin/python3` (Python 3.12).

## Key directories (defined in `lib/glbls.py`)

| Variable | Path |
|---|---|
| `ast_modules` | `~/.xschem/ast_modules/` — intermediate .yml/.ast files |
| `mod_modules` | `~/.xschem/mod_modules/` — parsed .mod files |
| `libDrctry` | `~/.xschem/unl_modules/` — unified netlist `.unl` files |
| `twos_cmplt_dir` | `~/Dropbox/…/TwosCmplt/Resources/CircuitLib/` — processed `.yml` copies for Swift + `pipeline_deps.yml` |
| `sim_dir` | `~/.xschem/simulations/` — Verilog from xschem netlisting |
| `ver_lib` | `<repo>/ver_lib/` — per-module .v files split from `diglib28_vl.v` and from xschem netlists of `verilog_netlist=true` cells; the latter carry a `// sch_path:` header and are re-netlisted by `lib/ver_lib_refresh.py` when the schematic is newer |
| `libs` | list of xschem component library directories |
| `pinOrdrFls` | list of pinOrder.yml output files |

## Architecture

### `lib/glbls.py` — central globals module
All shared paths, configuration variables, and state live here. Key utilities:
- `rd_file(flnm)` / `wrt_file(flnm, data)` — **all file I/O must use these**, never raw `open()`
- `rd_yml(flnm)` / `wrt_yml(flnm, data)` — YAML I/O
- `sv2glbls('var_name')` — persists the current in-memory value of a variable back into `glbls.py`
- `rfsh_glbls()` — reloads `glbls.py` so in-memory values match the file

### `lib/utils.py`
- `eval_expr(expr, params)` — evaluates parsed expression dicts (handles `int`/`float` literals, `ident` lookups, `bexpr` binary ops); accepts both `'type'` and `'kind'` as the expression type key
- `find_file(filename, directories)`, `find_files(directory, suffix)`
- `write_modules(verilog_text, output_dir)` — splits a multi-module .v file into per-module files; copies xschem's `// sch_path:` / `// sym_path:` comments into each file as a provenance header
- `read_provenance(verilog_file)` — returns that header as `{'sch_path': Path, 'sym_path': Path}`

### `lib/ver_lib_refresh.py` — keeps schematic cells in `ver_lib` current
- `scan()` — every `verilog_netlist=true` cell in `ver_lib` with status `current` / `stale` (`.sch`/`.sym` newer than the `.v`) / `no_sch` (recorded schematic gone)
- `refresh(names=None)` — batch-xschem re-netlist of the stale (or named) cells through a one-instance wrapper of the symbol (so port order = symbol order), split back with `write_modules()`
- Never touches `verilog_primitive=true` cells or header-less non-xschem (hand-written) files
- Called by `module_index.update_aggregate_libraries()`, which `run_sim_ui.py` runs before every Verilog simulation
- `copy_mod_to_circlib(mod_file, module_name)` — applies `glbls.opr_map` operator renames and `subcirc→sync` substitution, writes `twos_cmplt_dir/<module>.yml`; supersedes the standalone `prepare_yml.py`

### `lib/deps.py` — pipeline dependency tracking
Reads/writes `twos_cmplt_dir/pipeline_deps.yml`. Called automatically by `run_pipeline` after every successful run; also used by `update_unl.py --check` / `--update-all`.

- `write_dep_entry(module_name, verilog_file)` — records verilog path, per-stage mtimes, and SHA-256 of the verilog source
- `is_stale(module_name, entry)` → `(bool, reason)` — fast mtime check; if mtime differs, confirms with SHA-256 to avoid false positives from `git checkout` / `rsync`
- `stale_modules(deps)` — returns `[(name, entry, reason)]` for all stale entries
- **Dep file format**: `directories:` block (stage_1_verilog_sources … stage_5_unl_modules) followed by `modules:` with per-module `verilog`, `timestamps`, and `hashes` keys

### `lib/py_config.py`
`py_config()` called at script startup: finds `<script_basename>.cfg` YAML next to the script, loads it into the caller's globals. If `interactive: true` in the cfg, opens a PySide6 dialog for editing.

### `parse_ast.py` — PLY grammar
Converts pyverilog AST text (e.g. `InstanceList: (at 12)\n  Instance: foo (at 13)`) into nested Python dicts. **PLY recursion errors almost always mean a misspelled non-terminal** — break at `parse_ast.py:1881`, step into yacc, break at `ply/yacc.py:2360` to diagnose. When adding a new rule, search all existing non-terminals to avoid typos.

### `pyverilog/` — vendored, modified
`pyverilog/vparser/ast.py` `show()` method filters empty strings (not `None`) when joining attribute values.

### `wave_edit.py` — PySide6 waveform GUI (primary)
`waveform_edit.py` is an older version; `wave_edit.py` is current. Both load/save `.yml` waveform spec files. `sys.argv[1]` is stripped to its stem (`Path(arg).stem`) at startup — handles `.yml`, `.py`, or no extension. QApplication must be a singleton — do not import `pyqtgraph.examples` in `.pdbrc` as it creates a second QApplication.

`wave_edit.py` has no analog subplot — digital only. `MainWindow.__init__` order: create `self.editor` (WaveformCanvas), call `self._build_menu()`.

**Features implemented (May 2026):**
- **Generate specs file** (Waves → Generate, Ctrl+N, `MainWindow.generate_specs()`): generates a first-cut `.yml` specs file for a module. Reads `glbls.mod_modules/<base>.mod` for port info; optionally tries to run `parse_mod.py` to produce `glbls.libDrctry/<base>.unl` (separated inPrts/outPrts) first. Outputs to `glbls.specs_dir/<base>.yml` (backs up existing file as `.yml_bu1`, `.yml_bu2`, etc.). Generates: `Constants: [[PER, 1000]]`, `FinishTime: 32*PER`, `Clock` block if CLK port found, `TimeSpcs` at t=0 (VDD=1, VSS=0, reset signals=1, others=0) plus t=1*PER release of reset signals (INIT/RST/RESET/NRST). Multi-bit ports (those with a `width` field in io_ports) are skipped from TimeSpcs. After writing, loads the result into the editor.
- **Undo/redo** (Ctrl+Z / Ctrl+Y, also Edit menu): snapshot-based via `_push_undo()` / `undo()` / `redo()`. Snapshot calls `sync_clock_specs_from_waves()` + `_preserve_nonclock_waves()` then deep-copies both. Push before: insert_edge, delete_edge, drag start (mousePressEvent), toggle (mouseReleaseEvent), add_wave, delete_selected_wave, duplicate, reorder.
- **Status bar time readout**: `cursor_moved = Signal(object)` on WaveformCanvas; `_on_cursor_moved` shows `t = {t:.3f} PER  ({abs_t:.1f})`. Cursor cleared on `leaveEvent`.
- **Signal reordering** (Ctrl+Up / Ctrl+Down in keyPressEvent, also Waves menu): only for DigitalWaveRow; swaps within `_preserved_nonclock_waves` then rebuilds.
- **Duplicate signal** (Waves → Duplicate, `duplicate_selected_wave()`): inserts `_copy` after selected, only for DigitalWaveRow.
- **Validation on save** (`_validate_waves()`): checks empty names, duplicates, empty segments; called from `save_yaml` and `save_yaml_as` with Yes/No dialog.
- **Cursor line**: dashed amber vertical line (`cursor_pen`) drawn in `paintEvent` via `draw_cursor()`.
- **Multi-bit signals** (`DigitalWaveRow.nbits > 1`): drawn as bus (dual lines + X crossings at transitions, hex value label per segment). V+click opens `ValueEditDialog` to set segment value and `nbits`. `bits_from_literal()` derives nbits from the Python literal entered (`0b000101`→6, `0xffff`→16, decimal→`.bit_length()`). New edge on a bus wave gets value `old+1` (not a toggle). `toggle_start_value` is a no-op for bus waves. `ValueEditDialog` filters bare `Key_V` presses via `eventFilter` to prevent key-repeat bleed-in. Selection cleared after value is accepted.
- **`Signals` section in YAML**: `build_yaml_dict` emits `Signals: {name: nbits}` for every wave in display order (clocks at nbits=1, then digital waves). Loaded back by `reconstruct_digital_waves_from_timespcs` to restore nbits on digital waves. Save/Save-As use `glbls.specs_dir`; Save-As default filename uses `output_base_name` stem (no double extension).
- All QShortcuts on editor widget use `Qt.WidgetShortcut` (not QAction shortcut) to avoid firing when a label field has focus.

**In progress / next steps (June 2026):**
- `generate_specs` is first iteration — needs testing on real modules. Known limitations: (1) multi-bit ports are omitted from TimeSpcs entirely (user must add manually); (2) if `parse_mod.py` fails for a module, port separation falls back to `io_ports` in the `.mod` file which is less clean.

### `gen_verilog_tb.py` — testbench generation GUI (June 2026)

Top-level script that orchestrates the full pipeline: runs `parse_verilog → parse_ast → parse_mod` (which also copies to CircuitLib), loads the resulting `.unl` file, and presents a PySide6 dialog for reviewing port classifications and generating testbench files.

**`run_pipeline(verilog_file, module_name)`** — runs the three parse steps as subprocesses, then calls `write_dep_entry` from `lib/deps.py` to update `pipeline_deps.yml`. This means the dep file is updated any time the pipeline runs, regardless of which caller invoked it.

**Configuration (`parse_verilog.cfg`):** YAML file next to the script, loaded by `py_config()` at startup. Key fields:
- `interactive: true/false` — if true, shows the config dialog on startup
- `simulator: iVerilog | Swift` — selects the simulator for the **Run TB** button
- `viewer: GtkWave | Swift` — selects the waveform viewer for the **View Sim** button

**Simulator modes (Run TB button):**
- `iVerilog`: runs `makeTB.py <module>` → iverilog/vvp → produces `.vcd`/`.fst` in `sim_dir`
- `Swift`: runs `SimRun <module> Config.yaml --spec <specs_path>` → writes `<module>Map.yml` and `<module>Chngs.yml` to DumpDir. Circuit name is bare `module_name` (not `TB_module_name`).

**Viewer modes (View Sim button):**
- `GtkWave`: opens `.fst` in gtkwave with an auto-generated `.gtkw` save file
- `Swift` + `iVerilog` simulator: calls `vcd2swift.convert()` then `wave_display.py TB_<module> --config swift_iverilog_config.yaml`
- `Swift` + `Swift` simulator: opens `wave_display.py <module> --config Config.yaml` directly (no VCD conversion needed)

**Swift constants** (module top-level, read from `Config.yaml` and `swift_iverilog_config.yaml`):
- `_SWIFT_CFG_PATH` — `/home/Dropbox/programming/Swift/TwosCmplt/Config.yaml`
- `_SWIFT_IVERILOG_CFG` — the iverilog-specific config
- `_SWIFT_DUMP_DIR` — DumpDir for Map/Chngs files
- `_SWIFT_IVERILOG_SPCS` — IVerilogSpcs directory
- `_SWIFT_SIM_RUNNER` — path to compiled SimRun binary (from `Config.yaml fileNames.simRunner`)

**Spec format compatibility:** The Python-generated spec YAML (`Constants` as dict, string `FinishTime` like `"64*PER"`, `TimeSpcs` with `tm`/`vls`) is directly parseable by Swift's `loadSpecs()` decoder in `Sim.swift`.

### `parse_mod.py` — current status and known issues (May 2026)

`parse_mod.py` reads a `.mod` file (output of `parse_ast.py`), separates ports into inPrts/outPrts via `cnvrt_mdl()`, calls `copy_mod_to_circlib()` to write `twos_cmplt_dir/<module>.yml`, then writes the `.unl` file to `glbls.libDrctry`. The CircuitLib write happens before the `.unl` write to keep timestamps in pipeline order. It is still being hardened.

**Recent fixes applied this session:**
- `parse_ast.py`: added `| decl` as an alternative to `p_exec` so that Verilog modules with `Decl:` nodes appearing after `Always:`/`Initial:` blocks in the pyverilog AST parse correctly (grammar previously required all decls before exec items). PLY may print a conflict warning — this is benign, default resolution is correct.
- `parse_mod.py` `compile_vrlgs()` line ~776: added `if mods is None: continue` guard before `for mod in mods:` so a parse failure doesn't cascade into a `TypeError`.

**Known remaining issues to address:**
- `parse_mod.py` is tested on `../mod_modules/DVDR4.mod` but may fail on other modules with unusual Verilog constructs.
- The `main()` function in `parse_mod.py` requires `glbls.pinOrdrDct` to be loaded from `pinOrdrFl` — this works when run standalone but may need attention if called from `generate_specs`.
- `compile_vrlgs()` logic (batch compilation of all .v files) is separate from `main()` and may have its own issues; `compile_files = True` in glbls triggers it.
- `cnvrt_mdl()` handles `components` vs `behav_blcks` branches — modules with only `behav_blcks` (no sub-instances) go through a different code path than structural netlists.
- `parse_prts3()` is the main port-parsing function; it is complex and has known edge cases around power ports (VDD/VSS) and concat nodes.

### `analog_graph.py` — data pipeline
`AnalogDataPipeline` loads a raw sample file (`np.loadtxt`) and provides `generate_buffer(start_sample, n_visible_samples)` which returns a decimated `(x, y)` view window. `AnalogWaveRow` pairs a label with a pipeline instance.

### `analog_subplot.py` — analog waveform widget
`AnalogSubplotWidget` displays one analog channel below the digital waveform editor. Key design points:
- **Background buffer reload**: when the view approaches within 20% of the buffer edge (`EDGE_TRIGGER = 0.20`), `_trigger_buffer_reload()` launches a `_BufferWorker` on a `QThread`. The old buffer stays visible until `_on_buffer_ready()` swaps it in.
- **View history**: every wheel-zoom and rubber-band zoom pushes `(view_x_lo, view_x_hi, view_y_lo, view_y_hi)` onto `_view_history` (capped at 50).
- **Keyboard shortcuts** use `QShortcut` with `Qt.WidgetShortcut` (not QAction) to avoid conflict with window-level shortcuts. `QShortcut` is in `PySide6.QtGui` in this install — **not** `PySide6.QtWidgets`.

| Shortcut | Scope | Effect |
|---|---|---|
| Ctrl+F | WaveformCanvas | zoom_full (0..10 periods) |
| Ctrl+F | AnalogSubplotWidget | reset to initial span, centered on last left-click x |
| Ctrl+B | AnalogSubplotWidget | step back through zoom history |
| Ctrl+wheel | both | horizontal zoom around cursor |
| Shift+Ctrl+wheel | AnalogSubplotWidget | vertical zoom |
| Hold Z + drag | AnalogSubplotWidget | rubber-band zoom |

The `Ctrl+F` shortcut on `WaveformCanvas` is a `QShortcut` (widget-scoped), **not** set on the `full_action` QAction — adding it to the QAction causes an "Ambiguous shortcut" warning at runtime.

## pdb aliases (`.pdbrc`)

| Alias | Expands to |
|---|---|
| `q` | `quit()` |
| `rt` | `return` |
| `un` | `unt` (until) |
| `it` | `interact` |
| `bs <n>` | append `break <file>:<n>` to `.pdbrc` |
| `pi <obj>` | print all `__dict__` attributes of object |
| `ppp <dict>` | `json.dumps` pretty-print |
| `source <fn>` | `inspect.getsource` |

## Important conventions

- **All file I/O** via `rd_file`/`wrt_file`/`rd_yml`/`wrt_yml` — never raw `open()`.
- `parse_prts3(unl_mdl, prts, ioPrts, circ_mdl, pinOrdrDct)` returns its 4th argument (`circ_mdl`), not the first. Assign the return value to `circ_mdl`/`new_mdl`, not `unl_mdl`.
- When diagnosing failures, list up to 3 possible root causes ordered by likelihood before suggesting any fix.
