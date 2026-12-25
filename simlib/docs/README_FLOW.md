# NgSpice SimLib — Architecture and Flow

## Overview

SimLib is the interactive simulation and waveform-viewing toolkit for Granite Semi
standard cell characterization.  The primary interface is `run_sim_ui.py`, a PySide6
GUI that drives ngspice in batch mode, manages testbench generation, displays circuit
hierarchy, and opens the waveform viewer after each run.

`run_ngspice.py` supplies the simulation engine used by the UI and by any batch
automation scripts.

---

## Architecture

```
run_sim_ui.py
  │
  ├── Symbol mode (arg = symbol name or no arg)
  │     │
  │     ├── parse_xschem_lib_paths()   parse XSCHEM_LIBRARY_PATH from xschemrc
  │     ├── find_symbol_file()         locate <sym>.sym in lib dirs
  │     ├── gen_spice_netlist()        run xschem -b -s to emit SPICE netlist
  │     ├── fix_xschem_netlist()       promote **.subckt markers to real directives
  │     ├── parse_spice_subckts()      parse .subckt hierarchy
  │     ├── build_pin_order_cache()    validate / persist canonical port order
  │     └── SimMainWindow              interactive control UI
  │
  └── File mode (arg = existing .sp/.spice/.cir/.circ)
        │
        ├── backup_testbench()         save <file>.bak; record original text
        ├── parse_tb_for_sym_and_netlist()  extract sym_name, netlist path, raw path
        ├── parse_spice_subckts()      parse hierarchy from netlist (no xschem call)
        └── SimMainWindow              same UI, run uses testbench as-is

SimMainWindow
  │
  ├── Circuit Hierarchy tree (left panel)
  ├── Node table: Save / Display checkboxes (right panel)
  ├── Bottom bar: sim type, Sim Params, Params, Sources, Run, Show Netlist
  │
  ├── gen_testbench()      write <sym>_tb.sp from UI state  [symbol mode]
  ├── run_batch_fifo()     ngspice -b with encrypted model delivery
  └── WaveformViewer       view_waveforms.py, in-process, shared Qt event loop

view_waveforms.py
  └── WaveformViewer       QMainWindow, File/View menus
        └── AnalogSubplotWidget   drag-pan, Ctrl+scroll zoom, Z+drag rect-zoom
```

---

## Invocation

### Symbol mode — create a new testbench from an xschem symbol

```bash
# Named symbol
vy run_sim_ui.py INV12_1X1

# No argument — opens a symbol-chooser dialog with autocomplete
vy run_sim_ui.py
```

The UI finds the `.sym` / `.sch` pair via `XSCHEM_LIBRARY_PATH`, runs xschem to
produce a SPICE netlist, parses the circuit hierarchy, and opens the simulation
control window.  Project files (`params.yml`, `options.yml`, `set.yml`,
`sources.yml`) are created in `../NgSpice/<sym_name>/` on first run and reloaded
on subsequent runs.

### File mode — open an existing testbench

```bash
# Explicit path
vy run_sim_ui.py /path/to/INV12_1X1/INV12_1X1_tb.sp

# From the testbench directory (shell wrapper)
cd ~/IC_Design/Testbenches/NgSpice/INV12_1X1
simui                   # auto-detects the single .sp file in cwd
simui INV12_1X1_tb.sp   # explicit
```

On startup in file mode:

1. A backup is saved as `<file>.bak` (always overwritten; records the session start state).
2. The circuit hierarchy is parsed from the referenced netlist (no xschem invocation).
3. **Run** executes the testbench file as-is — no regeneration from UI params.
4. **Show Netlist** opens the existing `.sp` in the configured editor (`$EDITOR`, default geany).
5. **File → Save As…** (`Ctrl+Shift+S`) writes the current file to a chosen path.  If saved over the original, the restore-on-quit is suppressed.
6. On quit the original file is restored from the in-memory backup (unless Save As was used to overwrite it).

The `simui` wrapper (`~/bin/simui`) auto-detects a single SPICE file in the current
directory; it errors if zero or more than one is found.

### Waveform viewer — standalone

```bash
vy view_waveforms.py [path/to/result.raw]
```

Opens a file dialog if no argument is given.

---

## File Roles

| File / Dir | Purpose |
|---|---|
| `run_sim_ui.py` | Primary GUI: testbench generation, simulation control, hierarchy browser |
| `run_ngspice.py` | `run_batch_fifo()`, `load_models()`, `run_batch()`, `NgSpicePipe` |
| `view_waveforms.py` | Standalone waveform viewer; also opened in-process from the UI |
| `lib/glbls.py` | Persistent configuration globals; `rd_file`, `wrt_file`, `rd_yml`, `wrt_yml`, `sv2glbls` |
| `lib/templates.py` | `testbench_tb` and other `string.Template` strings for netlists and measurement scripts |
| `lib/analog_subplot.py` | `AnalogSubplotWidget` — PySide6 canvas with zoom / pan |
| `lib/analog_graph.py` | `AnalogWaveRow`, `BUFFER_MULTIPLIER` — used by `analog_subplot.py` |
| `lib/pin_order.py` | Parse `.sym` files for canonical port order; read/write `pinOrder.yml` |
| `lib/py_config.py` | `py_config()` — load `<caller>.cfg` YAML, optionally show edit dialog |
| `lib/enc_dec.py` | Encryption / decryption primitives for model files |
| `lib/encrypt_models.py` | Utility to encrypt model files into `.enc` packages |
| `obfuscation/` | FIFO-based model delivery server (`obfsc_decrypt_server.py`; not in DigRepo, which has no encrypted models) |
| `~/bin/simui` | Shell wrapper — invoke `run_sim_ui.py` from any testbench directory |
| `../NgSpice/<sym>/` | Per-symbol project directory: `params.yml`, `options.yml`, `set.yml`, `sources.yml`, `<sym>.spice`, `<sym>_tb.sp`, `<sym>.raw` |

---

## run_sim_ui.py — Detailed Flow

### xschem check, before either mode (designer, 2026-11-18)

`lib/xschem_update_check.offer_xsup()` runs first. If xschem needs `xsup`, a dialog lists why and offers
**Run xsup now** (run inside run_sim_ui, its output shown live in a window and printed in the terminal;
the run continues afterwards. sudo needs no password on g22/g23; where it would ask, xsup runs in a
terminal window instead),
**Continue without updating** or **Quit**. xsup is needed when a patch in
`~/.xschem/verilogParse/xschem_patches/` is not applied in the xschem clone, when a patched file is
installed unpatched, or when GitHub has commits the clone hasn't pulled (counted from the last fetch by the
daily timer or devsync; no network access at start-up). A patch that no longer applies is reported as a
warning: it has to be redone first (`xschem_patches/README.md`). `SIMLIB_NO_XSUP_CHECK=1` skips the check.

2-D buses and the pin-order check (`lib/verilog_flow.spice_ports_as_verilog`): SPICE keeps bits as
`D[15][23]`. A bus drawn index first (pins `D[15][23:0]` … `D[0][23:0]`) is `D15_[23:0]` … in Verilog
(the local xschem patch); a bus drawn range first (one pin `C[15:0][23:0]`) is a packed port that
parse_verilog flattens to `C[383:0]`, `C[i][j]` = `C[i*24 + j]`. The check translates the SPICE names the
same way before comparing (`tests/test_pin_names_2d.py`). The "Pin Order Mismatch" dialog lists at most 10
cells, one short line each; the terminal lists all.

### Symbol mode startup

```
parse_args()
  └── symbol arg present and not a SPICE file → symbol mode

parse_xschem_lib_paths(~/.xschem/xschemrc)
  └── parses 'append XSCHEM_LIBRARY_PATH' lines; expands ${XSCHEM_SHAREDIR} and ~

find_symbol_file(sym_name, lib_paths)
  └── recursive search for <sym>.sym; prefers hit that also has a .sch counterpart

sim_kind(sch_file, lib_paths, find_sch_for_sym)          (lib/sim_kind.py)
  └── digital (every leaf a Verilog primitive) or analog (SPICE only)

model_mismatches(sch_file, ...) → report                  (lib/model_check.py, digital only)
  └── WARNING for every instance of a cell with a schematic whose MODEL (the instance's
      own, else its symbol's template) is not the cell's name: the Verilog netlist calls
      MODEL, so a MODEL left from a copied or swapped symbol calls a missing module (the
      pipeline then fails naming no instance) or an old one. Prints file:line and the fix.
      Primitives are not checked (a leaf placed with another size's model is normal).

gen_spice_netlist(sch_file, out_dir)
  └── xschem --rcfile ~/.xschem/xschemrc --tcl 'set netlist_dir ...' -b -s -x -q -n

fix_xschem_netlist(text)
  └── promotes **.subckt / **.ends comment-markers to real .subckt / .ends directives
      expands comma-joined port groups (VDD,VSS → VDD VSS)

fix_model_subckt_names(text, lib_paths)
  └── renames orphan .subckt definitions where xschem emitted the Verilog model= name
      instead of the symname referenced by instances (xschem 3.4.8RC bug)

build_pin_order_cache(names, sym_name, lib_paths)
  └── reads sim_pinnumber attributes from .sym files; writes/updates pinOrder.yml
      fatal if top-level DUT port order cannot be resolved

reorder_subckt_header(text, sym_name, canonical_ports)
  └── patches first .subckt <sym_name> line to canonical port order if needed
      skips if port sets differ (bus expansion vs. flat names)

parse_spice_subckts(text) → {name: SubcktInfo}
  └── parses .subckt / .ends blocks; populates ports, port_dirs (from *.ipin/*.opin),
      instances (X lines), devices, internal_nets

build_hierarchy(subckts, top_name) → SubcktInfo
  └── recursively attaches child SubcktInfo objects into .children dict

init_node_states(top)
  └── walks hierarchy; initialises save=True / display=True-for-output-ports
      persists / restores per-gate state via glbls.node_states_persist (tuple-keyed)

load_models()
  └── decrypts .enc model files via FIFO delivery (see Model Delivery section)
```

### File mode startup

```
parse_args()
  └── symbol arg ends in .sp/.spice/.cir/.circ → file mode

backup_testbench(tb_path) → (bak_path, original_text)
  └── shutil.copy2 → <file>.bak; reads original text for restore-on-quit

parse_tb_for_sym_and_netlist(tb_path) → (sym_name, netlist_path, raw_file_path)
  └── scans for:
        XDUT … <sym_name>    — last non-param token
        .inc/.include <path> — netlist for hierarchy parsing
        write <path>         — expected raw output location
      fallbacks: stem.removesuffix('_tb'), <dir>/<sym>.spice, None

parse_spice_subckts(netlist_text)
  └── same parser as symbol mode; no write-back to user files

load_or_init_yml(pdir/params.yml, glbls.tb_params)
  └── loads existing YAML if present; merges in any new default keys; writes back
      creates file with defaults if absent
```

### Testbench generation (symbol mode only)

`gen_testbench()` writes `<proj_dir>/<sym>_tb.sp` from the current UI state:

```
gen_options_lines(options)  → .option / .temp lines
gen_param_lines(params)     → .param block
gen_dut_line(sym, ports, source_vals)  → XDUT instance (NODE-type ports use target net)
gen_source_lines(ports, dirs, source_vals)  → V source lines (DC/PULSE/SINE/PWL)
gen_nodeset_lines(load_nodeset(proj_dir), top)  → .nodeset / .ic lines (nodeset.yml; none if absent)
gen_save_lines(top, source_vals)  → 'save all' or explicit save list
gen_measure_script(params)  → .scrp content from flp_c2q_tmpl (if add_measure=True)
```

The generated testbench uses `lib/templates.py:testbench_tb` and `.inc`s the
xschem-generated `<sym>.spice` for the subcircuit definitions.

### Simulation execution

`_on_run()` in `SimMainWindow` calls `run_batch_fifo(tb_text, models, cwd=proj_dir)`:

- Model text flows: Python RAM → named FIFO → ngspice (never written to any VFS path)
- `.include *.mdl` lines in the netlist are rewritten to point to the FIFO paths
- Relative `.inc` paths are rewritten to absolute so ngspice can find them from the temp dir
- Returns `(stdout, {meas_name: float})` or raises `RuntimeError`

After a `.tran` run the waveform viewer opens automatically.  After a `.op` run
display-node voltages are parsed from the binary `.raw` file and written to
`<sym>.op` (YAML-format).

---

## Waveform Viewer

`view_waveforms.py` can be opened standalone or in-process from `SimMainWindow`:

| Key / Action | Effect |
|---|---|
| Drag | Pan waveform |
| `Ctrl+Scroll` | Zoom X axis |
| `Shift+Ctrl+Scroll` | Zoom Y axis |
| `Z` + drag rect | Rect-zoom to selection |
| `Ctrl+B` | Back (undo zoom/pan step) |
| `Ctrl+0` | Home (reset to full view) |

Signal groups shown in the viewer are built by `_collect_display_wave_groups()` from
nodes marked Display=True in the node table.  The viewer emits `display_changed` and
`subplot_hidden` signals that sync back to the UI checkboxes.

`SpiceRawPipeline` adapts ngspice's non-uniform adaptive timestep data to
`AnalogSubplotWidget`'s buffer-reload interface.  Data is read via
`lib/raw_load.open_raw`, and the `.raw` file holds no device-internal vectors: see
**Raw Files: Memory, Disk and Time** below.  How the viewer decides what to draw (at most
2000 points per visible window, drawn 1 px first and thickened in idle time) is in
`docs/view_waveforms.md` ("Points drawn").

### Verilog results: X, Z and compile warnings (designer, 2026-11-14)

An iVerilog run is shown in verilogParse's Native viewer (`wave_view.py`, `viewer: Native`
in `parse_verilog.cfg`) after `vcd_to_dat_files.py` converts the dump:

- **X and Z are drawn**, not skipped:
  - one wire: X is a red band between the 0 and 1 levels, Z a yellow line at mid level;
  - a bus: red if any bit is X, a yellow mid line if every bit is Z, yellow lines if some bits are Z;
  - the value text and cursor readout show X/Z digits (`0xX`, `0x1Z`).
  A signal that is never 0/1 (an undriven net) is drawn too. Before 2026-11-14 it was left
  out, and a signal going X/Z kept showing its last 0/1 value. The format: a wire with X/Z is
  stored as "time value" pairs (`values: true` in `dat_files.yml`), and a bus value as a bit
  string (`000z`). Files of 0/1-only signals are unchanged. Model: `lib/wave_data_model.py`
  (`Segment.value` int or str, `fmt_4state`).
- **iverilog's compile warnings** are written to `~/.xschem/simulations/<bench>_tb.iverilog.log`
  (verilogParse `lib/testBenchTmplts.py` `runTmplt`) and listed first in the run's warning
  dialog, with the module and instance (`lib/iverilog_log.py`). A port given a wider bus than
  it has bits connects only bit 0, and its output pads the other bits with 0. That bus is wrong
  but not X/Z, so only this warning names it. Example: TST_MX_16X16B, a single DG_BUF16_1X1 X1 on
  `SA[3:0]` in KM_MX_16X16B.
- Tests: `tests/test_wave_xz.py` (runs `tests/xz_check.py`: VCD → dat files → viewer pixels).

---

## Raw Files: Memory, Disk and Time

Added 2026-11-08 (plan `~/.claude/plans/vectorized-marinating-snail.md`, parts 3 and 4).  Three
steps keep ngspice's memory, the `.raw` file, and the cost of reading it small.  None changes a
simulated value: every circuit node and current is kept bit for bit.

> **Validated on TST_OSC_GF only** (designer, 2026-11-08).  If any problem is found with this
> approach (a signal missing from a run, a wrong value, an ngspice error about a `save` name),
> **stop and re-examine it** before going on: run `tests/check_save_list.py` on that bench, which
> compares with ngspice's own `save all`.

### What a raw file holds

An ngspice binary `.raw` file is a header (names and types of the vectors), then one row of
8-byte numbers per time point, one number per vector:

    size = vectors x points x 8 bytes

ngspice also keeps every saved vector in RAM for the whole run.  `save all` (written by
`lib/spice_tb.gen_save_lines` when no node is unchecked) saves every node voltage and branch
current, **and every OSDI transistor's internal nodes**, which have `#` in their names
(`v(xosc.xph_bf[0].nmn1#di)`, `#si`, `#ge`).  These aren't circuit nodes and are never displayed.
In TST_OSC_GF (3.2 ns, 0.5 ps step, 6414 points) they were 1038 of 1166 vectors: 89 % of the
60 MB file.  ngspice has no switch that leaves them out: `nointernals` (as `set` or `.option`),
with `save all` or `save allv`, was tested and has no effect on OSDI nodes.

### Step 1: an explicit save list instead of `save all` (`lib/save_list.replace_save_all`)

Just before a SPICE `tran` run, `run_sim_ui.py` replaces `save all` in the testbench text it hands
to ngspice (the `_tb.sp` file on disk keeps `save all`) with an explicit list.  It prints
`save all -> explicit list of N vectors`.  The list is built from the deck as ngspice sees it:
- the netlist files the testbench includes (`.inc` of a file with a `.subckt`, or an xschem
  `**.subckt` header, whose body is top level); model files (`.mdl`, `.lib`) are skipped;
- the testbench's own top-level elements.  A source's nodes are its first two tokens, because a
  value such as `PULSE('VDD' 0 ...)` holds spaces.

It contains:
- every node voltage at every level and every array copy (`spice_tb.netlist_node_names`, the
  same walk Init Nodes uses);
- the branch current of every V, E, H and L element (`i(vvdda)` at top level, `i(v.xosc.vprb)`
  inside a subcircuit).

Other `save` lines (supply probes, nodes marked Display or Save) stay, and add to the list.
Device currents from `.options savecurrents` (`i(@c.xosc.cby[i])`) are still written: ngspice
adds them with either save statement.  If the list can't be built (no top-level elements, no
hierarchy), `save all` is kept and the reason printed; step 2 then still removes the `#` vectors.

### Step 2: drop any remaining internal vectors after the run (`lib/raw_strip.strip_internal`)

This is a backstop for runs that still use `save all`: when the list could not be built, for a
testbench opened in file mode, or for other tools.  Right after every SPICE `tran` run,
`run_sim_ui.py` rewrites the `.raw` without `#` vectors and prints
`dropped N device-internal vectors (A -> B MB)`.  With step 1 there is nothing to drop, and the
file is left as it is.
- The header keeps its fields, with `No. Variables` and the variable list renumbered.
- The file is replaced atomically (a temporary file, then `os.replace`).
- It is left untouched unless it is a single-plot, real, binary file whose data size matches its
  header exactly.

Nothing in SimLib reads the `#` vectors.

### Step 3: read the file once (`lib/raw_load.open_raw`)

(Before 2026-12-18 the raw files were read with spicelib; since then `lib/raw_load.py` is our own reader, which always reads every trace at once: docs/raw_load.md.)

spicelib's `RawRead` reads traces lazily.  Each `get_trace()` of a trace not read yet reads the
whole data block again, and the returned array is a view that keeps that whole copy alive.
Reading k traces cost k x the file size in RAM.  Opening all 1169 traces of TST_OSC_GF's 60 MB
file (File > Open in the viewer) used 55 GB before the OOM killer stopped it.

`open_raw(path)` is `RawRead(path, traces_to_read='*')`: one pass over the data block, every
trace a view into one shared buffer, so RAM is about the file size.  It is used wherever waves
are read: `view_waveforms.py` (load, File > Open, reload after a re-run, adding waves, display
sync) and `run_sim_ui.py` (power and delay computation).

### Measured cost and saving (TST_OSC_GF, full 3.2 ns run, g23, 2026-11-08)

During the run:

| | `save all` | explicit list (step 1) |
|---|---|---|
| vectors written | 1166 (1038 `#`) | 128 (the same names minus `#`; values identical) |
| ngspice peak RAM | 192 MB | **35 MB** |
| ngspice wall time | 11.35 s | 11.29 s |
| `.raw` written | 60 MB | **6.6 MB** |
| building the list | — | 0.5 ms (parsing the netlist) |

Reading afterwards:

| | before (spicelib trace by trace, 60 MB file) | after (`open_raw`, small file) |
|---|---|---|
| RAM to read 50 signals | ~2.9 GB (57 MB per signal) | +9 MB |
| RAM to read all signals (File > Open) | ~67 GB (OOM-killed at 55 GB) | +13 MB (130 signals) |
| time to read 8 signals | 180 ms | 1 ms |
| time to read 50 signals | 1094 ms | 1 ms |

(RAM is the process's peak growth above its 33 MB baseline.  `open_raw` on an old 60 MB file
peaks at 292 MB.)

**Time added:** building the list takes 0.5 ms, and ngspice runs no slower.  The
step 2 backstop costs 71 ms when it has a 60 MB file to rewrite (about 1 ms per MB, +0.6 % of
that run) and almost nothing otherwise.

**Time saved:** the file is read several times per run: the viewer's load or reload, the
display-coverage check, power and delay computation, and every later File > Open or re-display.
Each read saves ~180 ms for 8 signals and ~1.1 s for 50.

**Peak disk and RAM during the run now fall too:** ngspice's RAM drops by the share of `#` vectors
(here 5.5x), and the full-size file is never written.  `lib/sim_estimate.py` calibrates its
vectors-per-transistor figure from the median of recorded runs.  Until enough new runs are
recorded, it overestimates the file size, which is harmless.

### What was considered and not done

Interpolating the waves onto a coarser time grid before writing (ngspice `.options interp` with
`tran TSTEP_OUT TSTOP 0 TMAX`, or `linearize` in the `.control` block) would also cut the
number of points.  It wasn't done (designer, 2026-11-08), for these reasons:
- linear interpolation loses peaks and glitches narrower than the grid, and shifts edges;
- the lost detail can't be zoomed into later without a re-run;
- measurements computed from the raw file in Python (power integrates supply currents) lose
  accuracy;
- for TST_OSC_GF it would save nothing at the current step, because the points already sit on
  the 0.5 ps grid and the size came from the vector count.

It could be added later as an opt-in output-point budget for long runs, with measurements made on
the full data before `linearize`.

### Tests

- `tests/test_save_list.py` (synthetic deck) checks:
  - node voltages at every level and array copy, and V/E branch currents inside subcircuits;
  - that no source-value fragments get into the list;
  - that other `save` lines are kept;
  - that `save all` is kept when no list can be built.
- `tests/check_save_list.py BENCH [--tstop T] [--netlist N] [--savecurrents]` runs ngspice twice
  on a real bench, once with `save all` and once with the list, and compares the vector sets and
  values.  TST_OSC_GF, 3.2 ns: PASS plain, PASS with the supply-probed netlist, and PASS with
  probes plus `savecurrents`.
- `tests/test_raw_strip.py` (synthetic raw file) checks:
  - that the `#` vectors are dropped and the kept values and time are unchanged;
  - that a second call, or a file whose size doesn't match its header, is left alone.

---

## YAML Configuration Files

All files live in the per-symbol project directory `../NgSpice/<sym>/`:

| File | Contents | Glbls default |
|---|---|---|
| `params.yml` | `.param` values injected into the testbench | `glbls.tb_params` |
| `options.yml` | `.option` / `.temp` settings | `glbls.tb_options` |
| `set.yml` | ngspice `set` commands (numdgt, etc.) | `glbls.tb_set` |
| `sources.yml` | Per-port source specs: `{port: {type, v1, v2, …}}` | suggested from port names |
| `nodeset.yml` | Initial node voltages, edited with **Init Nodes…** (SPICE only): `mode: nodeset` (a starting guess for the operating point) or `mode: ic` (the voltages at t = 0, with `uic` added to `tran`), and `nodes: {xosc.php[0:3]: '0', ...}`. Node names are the netlist's hierarchical names; a bus range stands for every bit; values may be `.param` expressions. Names not in the netlist are refused by the dialog and left out (with a message) by the generator. Line formats: `lib/nodeset.yaml` | none: no file, no lines |

`load_or_init_yml(path, defaults)` merges in any new keys added to the defaults
dict (e.g. after a code update) without overwriting user-edited values.

---

## Circuit Hierarchy and Node State

### `SubcktInfo` dataclass

```python
@dataclass
class SubcktInfo:
    name:          str
    ports:         list[str]
    port_dirs:     dict[str, str]    # port → 'in' | 'out' | 'inout'
    instances:     list[dict]        # [{name, subckt, nets}]
    devices:       list[dict]        # [{name, type, nets}]
    internal_nets: list[str]
    children:      dict[str, SubcktInfo]
```

### Node state persistence

`_node_states[inst_path][node] = {'save': bool, 'display': bool}`

States are persisted to `glbls.node_states_persist` keyed by stable integer
tuples `(ci_0, …, ci_n, ni)` derived from hierarchy position and node index.
On a new run, if the key set matches the current hierarchy, stored states are
restored; otherwise defaults are regenerated.  This survives renames as long
as the structural position is unchanged.

### Wave groups

`_collect_display_wave_groups(top)` walks the hierarchy and returns
`[{'label': str, 'waves': [(display_label, raw_signal_name), …]}, …]`
for every instance that has at least one Display node.  Parallel instances
(identical net connections) share one group; distinct instances each get their own.

---

## Model Delivery (Encrypted Models)

SPICE model files (nmos, pmos, nmos_io, pmos_io) are stored encrypted as `.enc`
files.  They are never written to disk in plaintext.

```
load_models()              decrypt → Python RAM dict {name: plaintext}
     │
     └── run_batch_fifo(tb_text, models)
               │
               ├── mkfifo  nmos.mdl, pmos.mdl, …   (named pipes in temp dir)
               ├── rewrite .include *.mdl → .include <fifo_path> in netlist
               ├── one daemon thread per model: open fifo for write → write text
               └── ngspice -b netlist.sp  reads model text from FIFOs
                   (model text flows kernel buffer → ngspice RAM only)
```

The decryption server is `obfuscation/src/obfsc_decrypt_server.py`, invoked as a
subprocess by `load_models()` via `FifoConsumer`. DigRepo has neither the server nor encrypted models.

---

## Template System

`lib/templates.py` contains `string.Template` strings.

### `testbench_tb` — batch testbench template

Slots:

| Slot | Source |
|---|---|
| `${symbol_name}` | sym_name |
| `${options_lines}` | `gen_options_lines(options)` |
| `${param_lines}` | `gen_param_lines(params)` |
| `${dut_line}` | `gen_dut_line(sym_name, ports, source_vals)` |
| `${source_lines}` | `gen_source_lines(ports, dirs, source_vals)` |
| `${set_lines}` | `gen_set_lines(set_vals)` |
| `${save_lines}` | `gen_save_lines(top, source_vals)` |
| `${analysis_cmd}` | `build_analysis_line(sim_type, params)` |
| `${raw_file}` | `<proj_dir>/<sym>.raw` |
| `${measure_lines}` | `source <sym>_meas.scrp` (if add_measure=True) |

### `flp_c2q_tmpl` — flip-flop C2Q measurement script

Rendered into `<sym>_meas.scrp` and sourced from within the testbench `.control`
block.  Do **not** include `.control`/`.endc` wrappers — the script is already
inside a `.control` block.

### Source types

Each port in `sources.yml` has a type with corresponding ngspice source syntax:

| Type | ngspice output |
|---|---|
| `DC` | `V<port> <port> 0 <v>` |
| `PULSE` | `V<port> <port> 0 PULSE(v1 v2 td tr tf pw per [np])` |
| `SINE` | `V<port> <port> 0 SIN(vo va freq td theta phase)` |
| `PWL` | `V<port> <port> 0 PWL(t0 v0 t1 v1 …)` |
| `NODE` | No V source — port connected directly to named net in XDUT line |
| `Placeholder` | Comment line — edit the testbench manually |

---

## `lib/glbls.py` — Persistent Globals

Key variables (all persisted by `sv2glbls` / `rfsh_glbls`):

| Variable | Purpose |
|---|---|
| `tb_params` | Default `.param` values for new projects |
| `tb_options` | Default `.option` / `.temp` settings |
| `tb_set` | Default ngspice `set` commands |
| `sim_types` | List of sim types shown in the combo box |
| `sim_params` | Per-sim-type analysis parameters (tstep, tstop, etc.) |
| `clk_defaults` / `reset_defaults` / `pulse_defaults` / `sine_defaults` | Default source specs per port type |
| `node_states_persist` | `{gate: {tuple_key: {save, display}}}` |
| `subckt_pin_orders` | `{sym_name: [port, …]}` — canonical order cache |
| `add_measure` | Bool — include measurement script in testbench |
| `measure_params` | Parameters for `flp_c2q_tmpl` |

`sv2glbls(var_name)` uses Python AST to find and overwrite the assignment of
`var_name` in `glbls.py` itself, making in-memory state persistent across sessions.
`rfsh_glbls()` reloads the module to sync after a write.

---

## `run_ngspice.py` — Simulation Engine API

```python
from run_ngspice import load_models, run_batch_fifo, run_batch, NgSpicePipe
```

### `load_models(model_names=None, timeout=10.0) → dict[str, str]`

Decrypts model files and returns `{name: plaintext}`.  Call once at startup.

### `run_batch_fifo(netlist_text, models, timeout=120, cwd=None) → (stdout, meas)`

Runs ngspice with encrypted model delivery via FIFOs.  Used by `SimMainWindow`.
Returns `(stdout_str, {meas_name: float})`.  Raises `RuntimeError` on ngspice failure.

### `run_batch(netlist_path, timeout=120) → (stdout, meas)`

Simple batch runner — reads plaintext model files from disk.  Use for scripts
that do not need encrypted delivery.

### `NgSpicePipe`

Wraps ngspice in `-p` (pipe) mode for interactive use from Python:

```python
ng = NgSpicePipe()
ng.cmd('source my_tb.sp')
print(ng.cmd('echo $&rdrv'))
ng.quit()
```

---

## Adding a New Gate (Symbol Mode)

1. Create the xschem symbol and schematic in a library directory on `XSCHEM_LIBRARY_PATH`.
2. Run `vy run_sim_ui.py <GateName>` — the UI generates the project directory and
   testbench on first launch.
3. Configure sources, simulation parameters, and node display via the UI dialogs.
4. Click **Run Simulation** — the testbench is written and ngspice runs.
5. The waveform viewer opens automatically after a `.tran` run.

---

## Opening an Existing Testbench (File Mode)

```bash
# From the testbench directory
cd ~/IC_Design/Testbenches/NgSpice/INV12_1X1
simui

# Or from anywhere
vy /path/to/SimLib/run_sim_ui.py INV12_1X1/INV12_1X1_tb.sp
```

- The original `.sp` file is backed up as `.bak` at startup.
- **Show Netlist** opens the `.sp` in `$EDITOR` (default: geany) for direct editing.
- **Run Simulation** runs the `.sp` file as-is after any edits.
- **File → Save As…** saves the current file to a chosen path.  Saving over the
  original disables the restore-on-quit so user edits are kept.
- On quit the original file is restored from the backup (unless Save As to the
  original path was used).

---

## External Dependencies

| Dependency | Location / version |
|---|---|
| ngspice | Must be on `PATH` |
| OSDI BSIM-IMG model | `/home/martin/IC_Design/Testbenches/NgSpice/osdi_libs/bsimimg.osdi` |
| SPICE model files (encrypted) | `.enc` files in SimLib root |
| xschem | Must be on `PATH` (symbol mode only) |
| PySide6 | a package of `vy` |
| ruyaml | a package of `vy` |
| Python | `vy`; `README.md` says how to get it |
