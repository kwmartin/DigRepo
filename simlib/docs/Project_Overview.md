# SimLib — Project Overview

**Owner:** Granite Semi  
**Repo:** `/home/martin/IC_Design/Testbenches/NgSpice/SimLib`  
**Python:** `vy` (alias for `/home/Dropbox/programming/Python/lib/venv312/bin/python3`)

---

## Purpose

SimLib is the interactive simulation and characterization toolkit for the Granite Semi 28 nm standard cell library. It drives ngspice in batch mode through a PySide6 GUI, manages testbench generation from xschem schematics, displays circuit hierarchy, measures propagation delays and power, and renders simulation waveforms.

The end goal is a complete, reproducible characterization flow: open a cell schematic in xschem → run SimLib → get measured delay, power, and equivalent capacitance numbers saved to YAML for downstream use.

---

## Architecture

```
run_sim_ui.py          Primary GUI — simulation control, hierarchy, measurements
view_waveforms.py      Waveform viewer — opened from the GUI or run standalone
lib/
  analog_subplot.py    PySide6 waveform canvas (zoom, pan, markers, measure mode)
  analog_graph.py      AnalogWaveRow data adapter; BUFFER_MULTIPLIER constant
  tb_parser.py         Testbench and netlist parser
  glbls.py             Persistent configuration globals (YAML-backed)
  templates.py         string.Template netlists and measurement scripts
  py_config.py         YAML config loader with optional PySide6 edit dialog
  enc_dec.py           SPICE model encryption/decryption
  help_viewer.py       Markdown help window (opened by F1)
run_ngspice.py         Batch runner; model FIFO delivery; NgSpicePipe
std_dig_lib/           Distributable digital cell library (in progress — see below)
```

---

## Invocation

```bash
# New cell — generates testbench from xschem symbol
vy run_sim_ui.py INV12_1X1

# Existing testbench
vy run_sim_ui.py path/to/INV12_1X1_tb.sp

# No argument — opens a symbol-chooser dialog
vy run_sim_ui.py

# Shell wrapper (auto-detects the .sp file in cwd)
simui

# Waveform viewer standalone
vy view_waveforms.py [path/to/result.raw]
```

---

## What Is Complete and Working

### Simulation UI (`run_sim_ui.py`)

- **Symbol mode** — locates `.sym`/`.sch` in `XSCHEM_LIBRARY_PATH`, runs xschem to produce a SPICE netlist, parses hierarchy, and opens the simulation control window.
- **File mode** — opens an existing `_tb.sp` testbench directly; backs it up on open, restores on quit.
- **No-arg mode** — chooser dialog with autocomplete over all xschem library paths.
- **Circuit hierarchy tree** — shows the full subcircuit tree; nodes can be marked for Save and/or Display (waveform display).
- **Sources panel** — configures voltage sources (DC, PULSE, SINE, PWL, NODE) per port.
- **Simulation parameters** — transient (tstep, tstop), AC, DC, OP; expressions like `5*PER` round-trip correctly via `.csparam`.
- **Run** — writes `_tb.sp`, delivers encrypted model files via RAM FIFOs (never written to disk in plaintext), invokes `ngspice -b`, and opens the waveform viewer automatically for `.tran` runs.
- **Measurements:**
  - **Delay** (`Measure → Delay…`) — trigger/target signal selection, rise/fall/cross edge, optional "Check 2 Edges" flip-flop mode. "Measure after" defaults to "Per" units (clock periods). Results saved to `Measurements.yml`.
  - **Power** (`Measure → Power…`) — VCP (injected 0 V series probe) and behavioral (IDL_INV1) probes. Programmable integration window (Start after and Analysis Interval, each in PER, ps, ns or µs). Reports Iavg, power, and Ceq. Results saved to `Measurements.yml`.
- **Clock period** — read from `.param PER` or `1/FCLK`; stored as `glbls.Per`. Used in Delay "Measure after", Power integration window, and waveform viewer initial zoom. A warning dialog appears on startup if neither PER nor FCLK is found (defaults to 1 ns).
- **Digital library selection** — `run_sim_ui.cfg` sets `dig_lib_path`; written to `~/.xschem/dig_lib_sel.tcl` on each startup so xschem picks up the chosen library.

### Waveform Viewer (`view_waveforms.py`)

- Multi-subplot layout with synchronized x-axis across all subplots.
- Rolling buffer load — background thread reloads data as you pan near the buffer edge.
- **Initial view** — opens showing the first 20 clock periods (or the full waveform if shorter).
- **Navigation:** drag-pan, Ctrl+Scroll (x-zoom), Shift+Ctrl+Scroll (xy-zoom), Ctrl+Alt+Scroll (y-zoom), Z+drag (rect-zoom), Ctrl+B (back), Ctrl+0 (start), Ctrl+G (go to time).
- **Ctrl+F** — restore initial zoom (20 periods centred on current position).
- **Ctrl+N** — normalize: show exactly 2 clock periods centred on the current view; shifts to stay within data if needed.
- **Markers** (M+click) — yellow dashed lines with time and y-value readout; Ctrl+M deletes last.
- **Measure mode** (Shift+M) — drag to draw a measurement line; status bar shows ΔX, ΔY, frequency.
- **Expand/collapse** — double-click a subplot header to fill the window; again to restore.
- **Reorder** — drag signal names within a subplot; drag subplot headers to reorder subplots.
- **Cross-subplot copy** — Ctrl+drag a signal name to another subplot.
- **Delete** — right-click label or plot area for per-signal and per-subplot delete.
- **Print / PDF** — Ctrl+P prints all visible subplots in landscape with a white background.
- **F1** — opens `docs/view_waveforms.md` in a scrollable Markdown help window.

---

## Standard Cell Library Porting (`std_dig_lib/`)

The proprietary source library lives at `~/.xschem/std28_lib` (internal names use `diglib28/` and `km_lib/` prefixes, cell names prefixed `KM_`). The distributable version lives at `std_dig_lib/` (renamed to `gs_diglib/`, names prefixed `GS_`).

**Tool:** `std_dig_lib/port_lib.py` reads `port_manifest.yml` and applies content translations to copy and rename cells.

**Currently ported (`status: ready` in `port_manifest.yml`):**

| Category | Cells |
|---|---|
| Passives / transistors | RES, CAP, IND, NMOS, PMOS, GS_TRN_ARRY1/2/3/4_12 |
| Inverters | INV2–INV20 (1X1 variants) |
| Buffers | BUF2–BUF80 (1X1 variants), BUF_HYST |
| NAND | NAND1_2X1, NAND1_3X1, NAND2_2X1, NAND2_3X1, NAND4_4X1 |
| NOR | NOR1_2X1, NOR1_3X1, NOR2_2X1, NOR2_3X1 |
| AND | AND2_2/3/4X1, AND4_2/3/4X1 |
| OR | OR2_2/3X1, OR4_2/3X1 |
| MUX | MX1/2/4/B4/N1/N2_3X1 |
| FF support | DIFF_BFR3/A, LTCHSN_4X1, S2DIFF/B_1X2, JKMX/N_4X1, TDMXN_5X1, TNDMX_5X1, TLDMXN_5X1 |
| Adders / XOR | FADDR, HADDRA/B/C, EXOR1_2X1, EXNOR1_2X1 |
| Flip-flops | D_FF, DFFS, DR, DS, JKR, JKRB, JKS, TDR, TLDR, TL_FF, TR, TS (various _3/4/5/6X2 sizes) |
| Custom FFs | JK_MX/N_6X1, DLR_5X2, DLUR/S_6X2, DUR_4X2, JKLR/S_6X2, JKLUR/S_7X2, TLR_5X2, TLUR_6X2, TNLDR_5X2 |
| Counters | GS_CNTR4E, GS_CNTR8D |
| ACCUM3 hierarchy | GS_QDACCUM5, GS_CLA1/2/4/6/8/10/16/18, GS_REGS17/18, GS_DX_4X2, GS_NAB_C2, GS_NA_BCD |
| Testbenches | TST_ACCUM3, TST_CNTR8D, TST_ADDRS |

**What remains to be ported:** additional higher-level circuits and any cells currently marked `needs_fix`, `needs_manual`, or `skip` in `port_manifest.yml`.

---

## Key Files and Paths

| Path | Role |
|---|---|
| `run_sim_ui.py` | Main GUI entry point |
| `view_waveforms.py` | Waveform viewer |
| `docs/view_waveforms.md` | Viewer help (F1) |
| `lib/glbls.py` | Shared globals; `Per` (clock period), `tb_params`, node states |
| `lib/tb_parser.py` | Parses testbench; renders analysis commands and `.csparam` blocks |
| `run_sim_ui.cfg` | YAML config: `dig_lib_path`, `ngspice_timeout`, `interactive` |
| `std_dig_lib/port_manifest.yml` | Master list of cells to port; status per cell |
| `std_dig_lib/port_lib.py` | Porting tool — reads manifest, applies translations, copies files |
| `~/.xschem/std28_lib/` | Source (private) library — **read only; never edit** |
| `~/IC_Design/Testbenches/NgSpice/<sym>/` | Per-cell project directory: params, sources, testbench, raw output |
| `osdi_libs/bsimimg.osdi` | BSIM-IMG OSDI model loaded by every testbench |

---

## External Dependencies

| Dependency | Notes |
|---|---|
| ngspice | Must be on PATH |
| xschem | Must be on PATH (symbol mode only) |
| PySide6, ruyaml | From `venv312`; use `vy` to invoke Python |
| OSDI BSIM-IMG model | `/home/martin/IC_Design/Testbenches/NgSpice/osdi_libs/bsimimg.osdi` |
| Encrypted SPICE models | `.enc` files in SimLib root; never decrypted to disk |
