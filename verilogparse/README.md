# xschem Verilog Parse & Simulation Toolchain

This repository contains the EDA toolchain that takes Verilog netlists produced by xschem, converts them through a pipeline into hierarchical YAML circuit descriptions ("unified netlist" format), and generates + runs simulation testbenches.

The toolchain is shared across three projects:

- verilogParse — this repo: parsers, xschem helpers, waveform editors, VCD-to-Swift conversion.
- SimLib — SPICE characterization and standard-cell testbenches.
- TwosCmplt — the Swift simulator and `Resources/CircuitLib/*.yml` consumed by it.

## Folders, and the Python `vy`

Commands run from the verilogParse folder unless a document says otherwise, and `vy` is the project's Python. In DigRepo, the public repository
that holds all of these folders, first run `sh setup.sh` once in its top folder. Then, once in each new terminal:

```sh
. .venv/bin/activate      # in DigRepo's top folder; vy then works in every folder
cd verilogparse
```

The documents call each folder by its name:

| Name | In DigRepo | On the designer's computers |
|---|---|---|
| SimLib | `simlib/` | `/home/martin/IC_Design/Testbenches/NgSpice/SimLib` |
| CarrySave | `carrysave/` | `/home/Dropbox/programming/Python/CarrySave` |
| std28_lib | `std28_lib/` | `/home/martin/.xschem/verilogParse/lib/std28_lib` |
| verilogParse | `verilogparse/` | `/home/martin/.xschem/verilogParse` |
| TwosCmplt (Swift) | `twoscmplt_swift/` | `/home/Dropbox/programming/Swift/TwosCmplt` |
| TwosCmpltLib (Julia) | `twoscmplt_julia/` | `/home/Dropbox/programming/julia/TwosCmpltLib` |
| TwosCmplt_Lib (Rust) | `twoscmplt_rust/` | `/home/Dropbox/programming/Rust/TwosCmplt_Lib` |
| simulation results | `work/simulations/` | `~/.xschem/simulations` |
| a bench's project folder | `work/testbenches/<bench>/` | `~/IC_Design/Testbenches/NgSpice/<bench>` |
| `vy` | `.venv/bin/python` | `/home/Dropbox/programming/Python/lib/venv312/bin/python3` |

A document that names one of the designer's folders means the DigRepo folder in the same row.

## Repository layout

| Path | Purpose |
|---|---|
| `lib/glbls.py` | Central paths and configuration. All file I/O goes through its `rd_file` / `wrt_file` / `rd_yml` / `wrt_yml` helpers. |
| `lib/utils.py` | Verilog module splitting (`separate_modules`), expression evaluation, spec-file merging helpers. |
| `lib/deps.py` | Pipeline dependency tracking (`pipeline_deps.yml`). |
| `lib/module_index.py` | Pipeline status / batch update driver, including aggregate-library updates, `stale` and `refresh` of schematic cells. |
| `lib/ver_lib_refresh.py` | Detects schematic cells whose `.sch`/`.sym` is newer than `ver_lib/<Cell>.v` and re-netlists them with batch xschem. |
| `parse_verilog.py` | Step 1 of the pipeline: Verilog → AST text. |
| `parse_ast.py` | Step 2 of the pipeline: AST text → `.mod` YAML dict. |
| `parse_mod.py` | Step 3 of the pipeline: `.mod` → unified netlist `.unl` + CircuitLib YAML copy. |
| `ver2Unified.py` | Top-level orchestrator that runs steps 1–4 in sequence. |
| `gen_verilog_tb.py` | Generates a testbench and stimulus spec from an xschem-exported Verilog netlist, then runs the simulation. |
| `makeTB.py` | Compiles and runs an iVerilog testbench from an existing spec + generated `TB_<module>.v`. |
| `wave_edit.py` | Current PySide6 waveform editor for stimulus specs. |
| `waveform_edit.py` | Older waveform editor (kept for reference). |
| `vcd2swift.py` | Converts iVerilog `.vcd` output to Swift-compatible `*Map.yml` / `*Chngs.yml`. |
| `update_unl.py` | Re-runs the pipeline for one module or all stale modules. |
| `fix_circuit_params.py` | Batch tool for maintaining xschem symbol K-blocks and Verilog `circuit` parameters. |
| `lib/std28_lib/` | Standard-cell symbol/schematic/Verilog library (git submodule). |
| `ver_lib/` | Per-module Verilog files split from `lib/std28_lib/diglib28_vl.v` and from xschem netlists of `verilog_netlist=true` schematic cells. Kept current automatically (`lib/ver_lib_refresh.py`; see PIPELINE.md, "Keeping `ver_lib/` in step with its sources"). |
| `Power_Minimize.md` / `Power_Minimize_Remaining.md` | Power-minimization design and remaining-work checklist (copies; consolidated into SimLib's `docs/Power_Estimation.md`). |
| `PIPELINE.md` | How to keep the Verilog → unified netlist → CircuitLib pipeline up to date. |

## Important conventions

- **Run Python as `vy`**, the project's Python (see "Folders, and the Python `vy`" above).
- **All file I/O** goes through `lib/glbls.py` (`rd_file`, `wrt_file`, `rd_yml`, `wrt_yml`); never raw `open()`.
- Every Verilog module that passes through the pipeline must declare `parameter circuit = "async"|"sync"|"subcirc"`.
- The canonical Verilog source for most shared standard cells is the split files in `ver_lib/`, generated from `lib/std28_lib/diglib28_vl.v`.
- Schematic cells' `ver_lib/<Cell>.v` files carry a `// sch_path:` header; when the `.sch`/`.sym` is newer, the next `run_sim_ui.py` start (or `vy lib/module_index.py refresh`) re-netlists them. Never hand-edit those files — edit the schematic.

## Pipeline quick reference

```bash
# Check status of all modules
vy lib/module_index.py check

# Re-run pipeline for every stale module
vy lib/module_index.py update-all

# Re-run pipeline for a specific module (e.g. DVDR4)
vy lib/module_index.py run DVDR4

# Re-split the aggregate standard-cell library and update affected modules
vy lib/module_index.py update-aggregate

# Old-style single-file driver, still valid
vy update_unl.py /path/to/MODULE.v
```

See `PIPELINE.md` for the full maintenance guide.

## Running a simulation from xschem

### 1. Netlist from xschem to Verilog

In xschem, open the schematic you want to simulate and choose `Netlist` → `Verilog`. The `.v` file is written to `~/.xschem/simulations/<module>.v`.

### 2. Generate the stimulus spec and testbench

```bash
vy gen_verilog_tb.py ~/.xschem/simulations/<module>.v
```

This opens a review dialog where you can:

- Mark ports as inputs/outputs/clocks/constants/etc.
- Edit initial values.
- Click **Generate** (or `Ctrl+S`) to write:
  - `Resources/IVerilogSpcs/<module>.yml` — the stimulus spec.
  - `~/.xschem/simulations/TB_<module>.v` — the generated Verilog testbench.

### 3. Run the simulation

In the review dialog, click **Run TB** (or `Ctrl+M`). This compiles and runs the testbench with iverilog/vvp and produces a `.vcd`/`.fst` file.

Alternatively, from the command line:

```bash
vy makeTB.py <module>
```

### 4. View results

In the review dialog, click **View Sim** (or `Ctrl+V`). The actual viewer depends on `parse_verilog.cfg`:

```yaml
simulator: iVerilog   # or Swift
viewer:    GtkWave    # or Native / Swift
```

For the default iVerilog + GtkWave setup, this opens the `.fst` in GTKWave.

### 5. Edit the stimulus spec

```bash
vy wave_edit.py <module>
```

## Example: testbench for `DG_DR_3X2`

`TST_DR_3X2.sch` is in `lib/std28_lib/km_tb_lib/sch/`. After netlisting it from xschem to `~/.xschem/simulations/TST_DR_3X2.v`, the flow is:

```bash
# Generate spec + testbench
vy gen_verilog_tb.py ~/.xschem/simulations/TST_DR_3X2.v

# Or, if the spec/TB already exist and you just want to re-run the simulation:
vy makeTB.py TST_DR_3X2
```

## Related documentation

- `PIPELINE.md` — maintaining the Verilog → `.unl` → CircuitLib pipeline.
- `Power_Minimize.md` / `Power_Minimize_Remaining.md` — RTL power-minimization flow. The current reference is
  SimLib `docs/Power_Estimation.md`.
- `CLAUDE.md` — architecture, key directories, and coding conventions.
- `XSCHEM_SYMBOL_ATTRIBUTES.md` — symbol K-block mechanics.
- `SPICE_SUBCKT_PARAMS_PLAN.md` — how SPICE/Verilog parameters are injected into symbols.
