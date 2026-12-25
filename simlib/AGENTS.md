# AGENTS.md — SimLib

Quick-ramp context for AI agents. Every item here is something an agent would likely get wrong without it.

---

## Python interpreter

**Always use the `vy` interpreter, never the system `python3` or `python`.** `vy` is an alias for
`/home/Dropbox/programming/Python/lib/venv312/bin/python3`. Aliases are not defined in
non-interactive shells, so tools run the full path. In a clone of DigRepo, use the clone's `.venv/bin/python` instead.

```bash
vy run_sim_ui.py          # GUI (primary entry point)
vy view_waveforms.py [path/to/result.raw]
vy run_ngspice.py         # only if imported as a library; no useful __main__
ngspice sch/testbench.sp  # interactive ngspice (opens plot windows)
```

`run_sim_ui.py` and `view_waveforms.py` add this venv's site-packages (`venv312`; in a clone of DigRepo, those of its `.venv`)
themselves at load.

---

## Entrypoints and architecture

| File | Role |
|---|---|
| `run_sim_ui.py` | PySide6 GUI — the real application |
| `view_waveforms.py` | Standalone/in-process waveform viewer (`.raw` files) |
| `run_ngspice.py` | Simulation engine: `run_batch_fifo()`, `load_models()`, `NgSpicePipe` |
| `lib/glbls.py` | Persistent globals + YAML I/O helpers; **mutated on disk by `sv2glbls()`** |
| `lib/templates.py` | `string.Template` testbench and measurement-script strings |
| `lib/tb_parser.py` | SPICE testbench parser/renderer |

Per-symbol project data (`.spice`, `_tb.sp`, `params.yml`, etc.) lives **outside the repo** at `~/IC_Design/Testbenches/NgSpice/<sym>/`. Only `sch/INV12_1X1.spice` is inside the repo.

---

## Critical simulation quirks

### Template system
`.scrp` measurement scripts are `source`d from **inside** a `.control` block. They must **not** contain `.control`/`.endc` wrappers — ngspice raises a parse error on nested `.control`.

### Model delivery via FIFO
Plaintext model text is never written to the filesystem. `run_batch_fifo()` delivers it through named FIFOs in a tempdir. Do not suggest writing model text to `/tmp/` or any file path.

### `run_batch()` has a live `breakpoint()`
In `run_ngspice.py`, if ngspice exits non-zero inside `run_batch()`, execution drops into the Python debugger and hangs in non-interactive contexts. Use `run_batch_fifo()` for programmatic simulation.

### OSDI path is hardcoded
Every testbench template includes:
```
pre_osdi /home/martin/IC_Design/Testbenches/NgSpice/osdi_libs/std28_bsimimg.osdi
```
Without this file at that exact path, all BSIM-IMG simulations fail.

### `string.Template` slots in `testbench_tb`
`${analysis_csparams}`, `${analysis_cmd}`, `${raw_file}`, `${options_lines}`, `${param_lines}`, `${source_lines}`, `${set_lines}`, `${save_lines}`. **No `${dut_line}` or `${measure_lines}` slots** — `docs/README_FLOW.md`'s slot table is outdated on this.

---

## `lib/glbls.py` — not a static config

- `sv2glbls(var_name)` uses Python AST to **rewrite assignments directly in `glbls.py`** (and `lib/runtime_state.py` for a few variables). This is intentional persistence across sessions.
- `rfsh_glbls()` must be called after `sv2glbls()` to sync in-memory state.
- `tb_options`, `tb_set`, `pulse_defaults`, `clk_defaults`, `reset_defaults` each appear **twice** in the file — second definition shadows first. This is a harmless `sv2glbls` artifact.
- `__all__` references `sine_defaults` which is not defined in the file body — `from lib.glbls import *` would raise `AttributeError`.
- `wrt()` spin-lock (line ~52) references `ky` before assignment; the function is unused and will raise `UnboundLocalError` if called.
- `node_states_persist` and `runtime_state` are git-ignored; `glbls.py` falls back to `{}` on `ImportError`.

---

## YAML I/O — two writers, not interchangeable

| Function | Library | Use for |
|---|---|---|
| `wrt_yml()` in `glbls.py` | `ruyaml` (round-trip) | params, sources, options, set files |
| `yaml.dump()` in `run_ngspice.py` | PyYAML | `Measurements.yml` results |

Do not mix them on the same files.

---

## Fresh-clone gaps

These files are git-ignored and will be absent:
- `lib/*.so` (Cython extensions: `enc_dec`, `fifo_transfer`) — model decryption and FIFO transfer will not work without them
- `lib/*.mdl` — plaintext model files
- `lib/node_states_persist.json` (per-machine Save/Display choices, non-default states only; see `lib/node_states_store.py`)
- `lib/runtime_state.py`
- `run_sim_ui.cfg` (created on first run with defaults)
- `*.raw`, `*.log` simulation outputs

---

## Dependency notes

- `PySide6`, `ruyaml`, `numpy` — in the venv
- `.raw` files are read by our own `lib/raw_load.py` (docs/raw_load.md); spicelib is no longer used (2026-12-18).

---

## No tests, no CI, no linter

There is no pytest suite, no `.github/workflows/`, no pre-commit hooks, and no `ruff`/`mypy`/`black` configuration. Correctness is verified by running the GUI or simulations manually.

---

## CodeGraph

If `.codegraph/codegraph.db` exists, use it before searching files for code understanding:

```bash
codegraph explore "<symbol or question>"
```

---

## Environment variables

| Variable | Notes |
|---|---|
| `EDITOR` | Controls editor for Show Netlist in GUI (default: `geany`) |
| `FIFO_DIR` | Set programmatically by `FifoConsumer`; do not set manually |
| `SPICE_LIB_DIR` | Defaulted to `/usr/local/share/ngspice` by `NgSpicePipe` |

No `.env` files. No `dotenv` usage.
