# wv: look at a waveform file, without simulating

`wv` shows the waveforms of an earlier simulation: a `.vcd` file (signal changes recorded by iVerilog) or a `.raw` file
(results of ngspice). It needs only that file: no test bench, specs file, netlist or schematic. The windows are those of the
Sim UI: `wave_view.py` (in `~/.xschem/verilogParse`) for a VCD, `view_waveforms.py` (in SimLib) for a raw file.

- [How to run it](#how-to-run-it)
- [On another computer](#on-another-computer)
- [1. What happens, step by step](#1-what-happens-step-by-step)
- [2. How the clock period is found](#2-how-the-clock-period-is-found)
- [3. What is different from the Sim UI](#3-what-is-different-from-the-sim-ui)
- [4. The files](#4-the-files)
- [5. Checks](#5-checks)

## How to run it

On g22 and g23, in any folder (`wv` is an alias in `~/.bash_aliases` for `vy wv.py`):

| Type | What happens |
|---|---|
| `wv tst_accum3_tb.vcd` | opens the file |
| `wv` | asks for a file first |
| `wv tst_accum3_tb.vcd --per 500` | takes 500 ps as the clock period instead of the one found in the file |

The guide for users, with a tutorial on two samples, is `docs/wv_README.md`; the package holds it as `README.md`, and F1 shows it.

In the window:

| Key | What it does |
|---|---|
| Ctrl+L (Waves → Add Signals…) | a list of every signal in the file. Type words in any order to search, Enter adds the first match; Ctrl+click or Shift+click chooses several |
| Ctrl+O (File → Open) | opens another file, of either kind, in a new window |
| Ctrl+S (File → Save As) | saves what is shown as PDF, PNG or JPG (`lib/wave_save.py`; also in the Sim UI's viewers) |
| F1, F2 | the guide; show or hide the key shortcuts |

**First signals shown.** A VCD opens with the signals of the highest level recorded, as a rule the test bench's own. A raw file opens with
all its signals if there are 32 or fewer (`raw_show_all` in `wv.yaml`), otherwise with the list. Voltages and currents are
drawn in separate graphs, because their scales differ by far.

## On another computer

1. Here: `vy tools/build_wv.py`. It takes about 15 seconds and writes `build/wv.tar.gz` (112 MB; 326 MB unpacked).
2. Copy that file to the other computer.
3. There: `tar xzf wv.tar.gz`, then `./wv/wv FILE.vcd` or `./wv/wv FILE.raw`. Nothing has to be installed.

The other computer needs 64-bit Intel or AMD Linux with a desktop, and glibc 2.34 or newer (glibc is the system's C library;
`ldd --version` shows it; Ubuntu 22.04 has 2.35). If no window appears and a message names `libxcb-cursor`, install the system package
`libxcb-cursor0` (Debian, Ubuntu) or `xcb-util-cursor` (Fedora, RHEL).

Build it again after a change of a viewer: the package holds copies.

## 1. What happens, step by step

| Step | Program | What it does |
|---|---|---|
| 1 | `wv.py` | decides between VCD and raw by the file name's ending, else by its first bytes |
| 2, VCD | `vcd_open.py` | reads the list of signals, the last time and the clock period from the file, and writes them as a small specs file into a temporary folder |
| 3, VCD | `vcd_to_dat_files.py` | converts the signals to be shown, as for the Sim UI. The Rust program `vcd_filter` first copies just these signals out of the VCD, so a large file opens quickly |
| 2, raw | `wv.py` | reads the list of signals and sorts them into voltages and currents |
| last | `wave_view.py` or `view_waveforms.py` | shows them |

The temporary folder (`/tmp/wv_...`) is removed when the window is closed. Nothing is written beside the waveform file. The window's size and
place are remembered in `~/.config`, as for the Sim UI's windows.

## 2. How the clock period is found

The period sets the grid, and the unit of the time axis. Changes are always drawn at their exact times, so a wrong period moves no signal.
`vcd_open.py` tries, in this order:

1. **A clock.** The 1-bit signal called CLK, CK or CLOCK at the highest level recorded, else the fastest one with `clk` or `clock` in its
   name. The period is the time between two rising edges that occurs most often.
   Example: rising edges at 280, 780, 1280 and 1780 ps are 500, 500 and 500 ps apart, so the period is 500 ps.
2. **No clock: the inputs.** The time between two changes of the test bench's own variables (its stimulus) that occurs most often. A gate's
   bench that applies a new input every 100 ps gets a period of 100 ps.
3. **Neither:** 1000 ps.

The status line says which of them was used. `vy ~/.xschem/verilogParse/vcd_open.py FILE.vcd` prints what was found, without a window.

Why the last time is read from the end of the file: a VCD states no finish time, and reading 4 GB to find it would take long. Only a complete last line
counts, so a file that is still being written can be opened as well.

## 3. What is different from the Sim UI

- **Falling clock edges:** a bus drawn as an analog curve is sampled just before each rising edge. The specs file can say "falling"
  (`activeEdge: fall`); a VCD cannot.
- **End of the time axis:** the last recorded change, not the specs' finish time. In `TST_JKDEUR_7X2` that is 60200 ps instead of 60250 ps.
- **Two-dimensional buses:** in the package for other computers, C[15:0][23:0] is one row of 384 bits. Its shape is not in
  the VCD but in verilogParse's `packed_2d.yml`. On g22 and g23 it has one row per element.
- **FFT** works, but its entries are not remembered. It needs matplotlib, which the package includes.
- **The out-of-date warning** appears only if the open file itself changes.
- **Add Signals** puts the rows of a VCD back in alphabetical order, and Undo starts anew.

## 4. The files

| File | What it is |
|---|---|
| `wv.py`, `wv.yaml` | the command; its settings and messages |
| `lib/signal_picker.py`, `.yaml` | the list "Add signals" |
| `lib/wave_save.py`, `.yaml` | saving as PDF, PNG or JPG |
| `docs/wv_README.md` | the users' guide, `README.md` in the package |
| `samples/` | a counter (`counter.v`, `.vcd`) and an inverter (`inverter.sp`, `.raw`) for the tutorial. They are own circuits with made-up transistor models, so they can be given to anybody |
| `tools/build_wv.py`, `.yaml` | makes the package; the YAML lists every file that goes in |
| `tests/test_wv.py` | the tests |
| `~/.xschem/verilogParse/vcd_open.py`, `.yaml` | finds clock, period and finish time in a VCD |

`wv.py` starts a process of its own for every file, because SimLib and verilogParse both have a Python package named `lib`.

Two parts that the documentation procedure asks for are left out: the line-by-line explanation and the debugger route. These programs drive
others and have one small calculation, explained in section 2.

## 5. Checks

`vy tests/test_wv.py` runs the small tests. With names of benches it also converts their VCD twice, with the real specs file and with the one `wv`
makes, and compares; with names of raw files it compares the window's values with the file's.

Results of 2027-01-01, on g23:

| Check | Result |
|---|---|
| 6 VCDs, 3 kB to 4.07 GB (the largest: `TST_LDI_ADAPT2`) | every signal shown, its values and times identical; same period |
| The period, for the 155 VCDs in `~/.xschem/simulations` whose bench has a specs file | 153 equal the specs. `TST_INC16`: its specs are newer than its VCD. `TST_EMX_4X1`: its recorded inputs never change |
| `TST_AND2_2X1.raw` (10 MB), `TST_CLA8.raw` (752 MB) | the first 40 signals of each, identical |
| Time until the window shows, `tst_ldi_adapt2_tb.vcd` (4.07 GB) | 15.2 s |
| The package, run with an empty environment and every file access recorded | reads nothing outside itself, the waveform file and the system; writes only to `/tmp` and `~/.config` |

Not checked: a computer with another Linux than Ubuntu 24.04.
