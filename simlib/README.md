# SimLib — NgSpice Simulation + Viewer Library

General-purpose ngspice simulation runner, waveform viewer, and analysis toolkit
for the Granite Semi standard cell library characterization flow.

> **Which cells are characterized, and which are not:** [CELL_COVERAGE.md](docs/CELL_COVERAGE.md)
> (regenerate with `vy cell_inventory.py --md`).

---

## Folders, and the Python `vy`

Commands run from the SimLib folder unless a document says otherwise, and `vy` is the project's Python. In DigRepo, the public repository
that holds all of these folders, first run `sh setup.sh` once in its top folder. Then, once in each new terminal:

```sh
. .venv/bin/activate      # in DigRepo's top folder; vy then works in every folder
cd simlib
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

## Recalling Project Instructions

Claude Code auto-memory for this project lives at:
```
~/.claude/projects/-home-martin-IC-Design-Testbenches-NgSpice-SimLib/memory/
```

Key memory files (check MEMORY.md for the index):
- `project_ngspice_viewer.md` — 5-phase project overview
- `architecture.md` — batch mode, template, and YAML cascade decisions

To recall in a new session: Claude reads MEMORY.md automatically at session start.
If context is missing, say "check your memory" or ask about a specific phase.

---

## Flip-flops

Designs analyzed or optimized for power may use only the gated/ungated
flip-flop pairs in `docs/Flip_Flops.md` (`vy flip_flops.py --check <Top>`).

## Power from an iVerilog run

`docs/Power_Estimation.md` is the reference. Its §7 states, step by step, the
agreed algorithm for async (combinational) cells (2026-10-23): each cell's
energy per input transition from the gate table, linear in each output's
load. Its §6 describes the toggle and class models the code still uses.

## Project Phases

| Phase | Description | Status |
|---|---|---|
| 1 | **Sim Setup UI** — choose type (tran/AC), set parameters | planned |
| 2 | **Circuit Hierarchy** — xschem → Verilog → AST → UNL; SPICE node extractor | planned |
| 3 | **Stimulus Definition** — digital → PWL/PULSE; inject via templates | planned |
| 4 | **Run + Save** — `ngspice -b`, `.raw` output, YAML scalar results | foundation done (see tst_inv) |
| 5 | **Viewer + Analysis** — analog viewer, `.meas` generator, markers, period tool | planned |

---

## Key Reuse Sources

| Code | Location | What it provides |
|---|---|---|
| `analog_subplot.py` | `~/.xschem/verilogParse/` | PySide6 analog waveform canvas (zoom/pan ready) |
| `wave_view.py` | `~/Dropbox/.../TwosCmplt/tools/` | PySide6 digital waveform canvas |
| `waveform_edit.py` | same | Editable digital stimulus canvas |
| `wave_display.py` | same | Split-pane coordinator (editor + viewer) |
| `lib/raw_load.py` | SimLib | ngspice .raw reader → numpy arrays (our own; replaced spicelib, 2026-12-18) |
| verilogParse pipeline | `~/.xschem/verilogParse/` | xschem → AST → UNL circuit hierarchy |

---

## Files in This Repo

| File | Purpose |
|---|---|
| `run_ngspice.py` | `run_batch()`, `save_results()`, `load_results()`, `NgSpicePipe` |
| `lib/glbls.py` | `rd_file`, `wrt_file`, `rd_yml`, `wrt_yml` |
| `lib/lambda_fncts.py` | `setTmplt`, misc helpers |
| `lib/templates.py` | Netlist and source string templates |
| `docs/README_FLOW.md` | Detailed flow documentation (from tst_inv) |

---

## Quick Start (Phase 4 — already working in tst_inv)

```python
from run_ngspice import run_batch, save_results, load_results

stdout, meas = run_batch('sch/testbench.sp')
save_results('results/my_gate.yml', 'my_gate', 'typical_slews', meas)
prior = load_results('results/my_gate.yml', 'my_gate', 'typical_slews')
```

Reading waveforms (lib/raw_load.py, explained in docs/raw_load.md):
```python
from lib.raw_load import open_raw

raw   = open_raw('sch/result.raw')
time  = raw.get_trace('time').get_wave(step=0)
vout  = raw.get_trace('V(out)').get_wave(step=0)
names = raw.get_trace_names()
```
