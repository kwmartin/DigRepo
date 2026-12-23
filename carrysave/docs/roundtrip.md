# Round trip of a cell: schematic -> Verilog -> Struct YAML -> schematic (`tools/roundtrip.py`)

One sentence: take one drawn cell's schematic, convert it back to a structural (Struct) netlist and re-draw a
schematic from that netlist, and check that the re-drawn schematic's Verilog netlist equals the original's — so a
schematic is proved to implement the netlist it claims, and the drawing pipeline is proved self-consistent.

Contents: [How to run it](#how-to-run-it) · [1. The round trip in short](#1-the-round-trip-in-short) ·
[2. What every subroutine does](#2-what-every-subroutine-does) · [3. The checks and the verdict](#3-the-checks-and-the-verdict) ·
[4. Words and symbols](#4-words-and-symbols) · [5. Template parts omitted, and why](#5-template-parts-omitted-and-why) ·
[A real run](#a-real-run)

## How to run it

Start from the CarrySave root (`/home/Dropbox/programming/Python/CarrySave`); the tool inserts `lib/` and `tools/`
from the current directory, so it must be run from there.

    vy tools/roundtrip.py CELL            # CELL in km_lib, e.g. vy tools/roundtrip.py CMPLX_FLTR5
    vy tools/roundtrip.py LIB/sch/CELL.sch [more .sch ...]

`CELL` is looked for as `<std28>/km_lib/sch/CELL.sch`; a path is used as given (relative to std28_lib if not found
from here). One run folder per cell per run, `docs/sch_review/<CELL>/roundtrip_<stamp>/` (stamp = the run's date and
time), holding `orig/` (the original .sch and .sym), `orig_net/`, `<CELL>.yml` (the Struct netlist), `new/` (the
re-drawn .sch and .sym), `new_net/`, `verilog.diff` when the netlists differ, `draw.log`, `check.txt`,
`report.txt`, and `before.png` / `after.png` when rendering works. Nothing in std28_lib is written.

Exit status: 0 IDENTICAL, 1 DIFFERENT, 2 stopped at a step (the worst over the arguments).

Debugger: the tool is an orchestrator (it runs xschem, `tools/v2struct.py`, SimLib `tools/dsp_schematic.py`,
`lib/xsch_items.py` as subprocesses); it has no calculation of its own to step through (see section 5). To watch a
step, run it and read `report.txt` and the run folder.

## 1. The round trip in short

The schematic is the source of truth for a drawn cell. To check a schematic, the tool walks it both ways:

1. netlist the schematic to Verilog with xschem (the connections as drawn);
2. convert that Verilog to a structural YAML netlist with `tools/v2struct.py --draw` (sub-cells without a model
   become black boxes holding their symbol's pins, so the top-level connectivity is what is checked);
3. re-draw a schematic and symbol from that YAML with SimLib `tools/dsp_schematic.py`;
4. netlist the re-drawn schematic and compare its instance lines with the original's;
5. also check the re-drawn schematic's design rules (`lib/xsch_items.py --check`), the symbol pin order, and render
   both.

If the re-drawn netlist equals the original's, the draw/convert pipeline reproduces the schematic exactly: the
schematic implements the netlist it is drawn from, and nothing was lost or invented in the round trip.

| step | what happens | output |
|---|---|---|
| 1 copy | the original .sch and .sym copied to `orig/` | `orig/` |
| 2 netlist the original | `xschem -q -x -n -w -o` of the original .sch | `orig_net/<CELL>.v` |
| 3 convert | `v2struct.convert(..., draw=True)` of that Verilog | `<CELL>.yml` |
| 4 draw | SimLib `dsp_schematic.py` on the YAML (run in SimLib) | `new/sch`, `new/sym`, `draw.log` |
| 5 netlist the re-drawn | `xschem -n -w` of `new/sch/<CELL>.sch` | `new_net/<CELL>.v` |
| 6 compare | the two netlists' instance lines, sorted, wire declarations left out | `verilog.diff` if any |
| 7 check | `lib/xsch_items.py --check` of the re-drawn schematic | `check.txt` |
| 8 pins | the symbol's pin names in order, original against re-drawn | `report.txt` |
| 9 render | `before.png`, `after.png` on the landscape canvas (xschem on `xvfb-run`) | the two pngs |

Why this way: an eyeballed schematic can hide a wrong pin; the netlist comparison is objective (sorted instance
lines, wire declarations removed so only connections count). Why `--draw`: a cell whose sub-cells have no Verilog
model still round-trips at the top level (the sub-cells become black boxes), which is what a newly generated cell
needs checked.

## 2. What every subroutine does

- `locate` (line 23): the argument to a .sch path. A bare CELL becomes `<std28>/<library>/sch/CELL.sch`
  (`library` = `km_lib` in `tools/roundtrip.yaml`); a path is used as given, or relative to std28_lib if it is not
  found from the current directory. Returns the resolved path. Used by `run`.
- `netlist` (line 31): xschem's Verilog netlist of a schematic into folder `out`
  (`xschem -q -x -n -w -o out sch`, run in std28_lib so its `xschemrc` symbol search path applies); returns
  `out/<stem>.v`. Used for both the original (step 2) and the re-drawn schematic (step 5).
- `instance_lines` (line 39): a netlist's connection statements — comments and `wire` declarations removed, runs of
  spaces normalised, then sorted — so two netlists compare by what they connect, not by order or layout. Used by the
  compare (step 6).
- `pin_names` (line 45): a symbol's pin names in its own order, via `arch_netlist.parse_sym`. Used by the pin-order
  check (step 8).
- `render` (line 50): a picture of a schematic on the landscape canvas (`render` = [1600, 1000] in the YAML), drawn
  by xschem on a virtual display (`xvfb-run`). Returns whether the png exists. Used for `before.png` / `after.png`.
- `run` (line 59): the whole round trip of one cell; returns `(verdict, report lines, run folder)`. It makes the run
  folder, copies the original, then the nine steps above, filling `report.txt` lines from the YAML `texts`. A step
  that cannot complete (no netlist, convert error, no re-drawn schematic) stops with verdict STOPPED.
- `main` (line 114): one cell per argument; writes and prints each run's `report.txt`; exits with the worst verdict
  (IDENTICAL 0, DIFFERENT 1, else 2).

## 3. The checks and the verdict

Three checks decide the verdict; rendering does not:

- **compare**: the number of differing instance lines (`ndiff`), written to `verilog.diff` when non-zero.
- **check**: the design-rule fault count of the re-drawn schematic, read from `xsch_items.py --check` output.
- **pins**: the original and re-drawn symbols' pin names equal in order.

`verdict = IDENTICAL` iff `ndiff == 0 and faults == 0 and pins equal`, else `DIFFERENT`. A step that cannot run gives
`STOPPED`. Note the render step (9) can fail (e.g. `xvfb-run` not installed) without changing the verdict: it only
writes the two pngs.

## 4. Words and symbols

- **Struct YAML / structural netlist**: the YAML format of `docs/procedures/flow.md` 3.3 (instances of library cells,
  every pin a bit expression), read and simulated by `Struct` in `lib/arch_netlist.py`.
- **`v2struct.py --draw`**: converts an xschem Verilog module to a Structural YAML; with `--draw`, sub-cells without
  a model become black boxes (their symbol's pins, `state: true`) and the file is marked `draw_only: true`.
- **instance lines**: a netlist's connection statements with comments and wire declarations removed, sorted.
- **run folder / stamp**: `docs/sch_review/<CELL>/roundtrip_<date>-<time>/`, one per run.
- **IDENTICAL / DIFFERENT / STOPPED**: the verdict; STOPPED means a step could not complete.
- **`xvfb-run`**: a virtual X display, used so xschem can render without a screen.

## 5. Template parts omitted, and why

The python-docs template (`docs/radix16_model.md`, procedure `docs/procedures/python_docs.md`) is written for a
program with a calculation to work through. `tools/roundtrip.py` has none: it orchestrates other programs (xschem,
`tools/v2struct.py`, SimLib `tools/dsp_schematic.py`, `lib/xsch_items.py`), each documented in its own place
(`docs/xsch_items.md`, `docs/procedures/flow.md` 3.6, SimLib `docs/DSP_Schematic.md`). So this document omits, and
says so: the numeric worked example and the debugger route (there are no numbers of its own to reproduce), and the
full every-line line-by-line (its logic is the sequence of subprocess calls summarised in section 2 and the step
table). The "example" is a real cell run, given below. The complete template can be produced with `/docpy roundtrip`
if the designer wants it.

## A real run

CMPLX_FLTR5 and CMPLX_FLTR_CORE5 (2026-12-21, the fifth-order filter and its core, generated that session):
`vy tools/roundtrip.py CMPLX_FLTR_CORE5 CMPLX_FLTR5` — both **IDENTICAL** (0 differing instance lines, 0 design-rule
faults, same pin order); the render step failed (`xvfb-run` not installed) but the verdict was unaffected. Run
folders `docs/sch_review/CMPLX_FLTR_CORE5/roundtrip_20261221-141623/` and
`docs/sch_review/CMPLX_FLTR5/roundtrip_20261221-141649/`; the converted Struct netlists there equal
`dsp/cmplx/cmplx_fltr_core5.yml` and `dsp/cmplx/cmplx_fltr5.yml` instance for instance.
