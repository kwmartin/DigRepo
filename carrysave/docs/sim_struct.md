# Simulating a Struct netlist

How to simulate any **Struct** structural netlist in this repository — a circuit described as YAML and run
period by period, bit exactly — with `tools/sim_struct.py`. Written 2026-12-20.

These are steps 3 and 4 of "From a netlist to its document" (`docs/README.md`). Step 1 is writing the netlist (`docs/Struct.md`). Steps 5 to 7
draw it as a signal-flow graph and make the circuit's document (`docs/struct_sfg.md`); the plots of section 6 go into that document.

Contents: how to run it · 1. what a Struct netlist is, and what simulates it · 2. the stimulus file · 3. a worked example (CMPLX_FLTR5B) ·
4. other kinds of netlist · 5. notes · 6. the frequency response or the spectrum, and putting it into the circuit's document.

## How to run it

From the CarrySave root (`vy` is the project's Python):

```
vy tools/sim_struct.py dsp/cmplx/cmplx_fltr5b.yml --stim dsp/cmplx/cmplx_fltr5b_sim.yaml
```

That prints one row per clock period — the period number, then each saved net as a signed value. Add
`--out FILE` to write the rows to a file, and `--engine python` (or `CARRYSAVE_SWIFT=0` in front) for
Python instead of the fast Swift engine; both give identical results. `--help` prints the usage. To plot a filter's frequency
response from its impulse response, see section 6.

## 1. What a Struct netlist is, and what simulates it

A **Struct netlist** is a YAML file describing a circuit as a list of library-cell *instances* and how their
pins are connected by bit expressions. Its sections are `block` (the cell's name), `inputs`, `outputs`,
`cells` (each library cell used, with its symbol and either a built-in `model` or its own `file`), and
`instances` (each one, with `pins`). An example is `dsp/cmplx/cmplx_fltr5b.yml`. The format is defined in `docs/Struct.md`.

A netlist can also have **parameters**, for example its width (section `params`). `--param W=24` sets one for a run; without it the default in
the netlist holds: `vy tools/sim_struct.py dsp/params/km_regs.yml --param W=24 --stim STIMULUS.yml`. How to write them: `docs/struct_params.md`.

The simulator is the class **`Struct`** in `lib/arch_netlist.py`. `Struct('file.yml')` reads and checks the
netlist (every pin connected, every net driven once, widths consistent). Its method `run_cycles(seq, save)`
simulates the circuit: `seq` is a list with **one dictionary per clock period**, each dictionary mapping an
input pin name to its value for that period; `save` names the nets to record (default: every output). It
returns one result per period. `struct.signed(result, net)` reads a recorded net as a signed integer.

Each period is one clock cycle: the combinational logic is evaluated from the inputs and the register
outputs, then the registers load (on the falling edge of CLK). The clock itself is abstracted — give `CLK`
the value `0` every period; registers on the main clock load at every period boundary.

There are two engines for the same simulation. The **Swift** port (`ArchSim`, in the TwosCmplt folder) is the
default. It is 60–680 times faster than **Python** (`lib/arch_netlist.py`) and gives the same
value on every net; `docs/procedures/swift_sim.md` documents it and how it is kept in step. `tools/sim_struct.py`
picks the engine with `--engine`, or the environment variable `CARRYSAVE_SWIFT`.

**The same simulator checks the drawings.** `tools/struct_sfg.py`, which draws a netlist as a signal-flow graph, runs `Struct` for 2000 periods
with random inputs of its own, calculates the drawing with the same inputs, and compares the two. It does not use your stimulus file. So a drawing
with `0 differences` calculates what this simulator calculates (`docs/struct_sfg.md` section 1).

## 2. The stimulus file

`--stim` names a small YAML with two jobs: which nets to record (`save`), and the per-period inputs. The
inputs are either written out in full, or built compactly.

```
save: [X5R, X5Q]                 # the nets to record (default: every output of the netlist)

# either an explicit sequence - one dict per clock period:
seq:
  - {XR: 0, XQ: 0, INIT: 1, INITK: 1, CLK: 0}
  - {XR: 0, XQ: 0, INIT: 0, INITK: 0, CLK: 0}
  - {XR: 262144, XQ: 0, INIT: 0, INITK: 0, CLK: 0}

# or built compactly (equivalent to the three periods above):
periods: 3                       # how many periods
fixed:   {XR: 0, XQ: 0, INIT: 0, INITK: 0, CLK: 0}   # the inputs held every period
init:    {INIT: 1, INITK: 1}     # overrides applied in period 0 only
events:  [{at: 2, set: {XR: 262144}}]                 # overrides applied in one period (here, an impulse)
```

Only the pins a netlist actually has need to be given; a pin left out is `0` for that period, and extra keys
are ignored. So the same tool drives a filter, a multiplier or a resonator — you change the stimulus, not
the program.

**The run's yml file.** Every run writes `out/sim_struct/sim_runs/<date>_<time>_ArchSim.yml`: the netlist and every netlist file below it
with full paths and checksums, the parameter values, the stimulus file, the engine asked for and the result. Two runs are compared with
`vy lib/sim_run.py A.yml B.yml` in the verilogParse folder.

## 3. A worked example: CMPLX_FLTR5B

`CMPLX_FLTR5B` (`dsp/cmplx/cmplx_fltr5b.yml`) is the bit-exact fifth-order complex filter; its output is the
register `X5` (`X5R`, `X5Q`). It takes the signal `XR`/`XQ`, the coefficient tables built from `RCOEF`/`QCOEF`
(the stored, pre-rotated, positive coefficient and its quadrant `QD`), and `INIT`/`INITK` to clear.

`dsp/cmplx/cmplx_fltr5b_sim.yaml` is the stimulus for the impulse response of Swift coefficient set (a):

```
save: [X5R, X5Q]
periods: 1065
fixed: {XR: 0, XQ: 0, RCOEF: 968757, QCOEF: 401272, QD: 0, INIT: 0, INITK: 0, CLK: 0}
init: {INIT: 1, INITK: 1}
events:
  - {at: 41, set: {XR: 262144}}
```

- Period 0: `INIT` and `INITK` high clear the filter registers and the coefficient tables.
- Periods 1–40: quiet (`XR = XQ = 0`) while `KM_COEFF_GEN3` fills its 16-entry tables (it refills every 16
  periods, so two refills need about 32 periods; 40 is the margin the bench protocol uses). The state stays 0.
- Period 41: the impulse, `XR = 2^18 = 262144` for one period.
- Periods 42–1064: quiet; the filter rings down.

Run it:

```
vy tools/sim_struct.py dsp/cmplx/cmplx_fltr5b.yml --stim dsp/cmplx/cmplx_fltr5b_sim.yaml
```

The rows from period 41 on are the impulse response. Because the impulse is at period 41, Swift period *i*
corresponds to sequence position 41+*i*, so `X5R`/`X5Q` from position 41 match the Swift program's
`Outr`/`Outq` in `CmplxFltr5a.dat` line for line (0 differences). With the Python engine the same run takes
about a minute; the Swift engine about a tenth of a second.

## 4. Other kinds of netlist

- **A combinational cell** (no clock, e.g. the multiplier `KM_CMPLX_MULT5`, `dsp/cmplx/km_cmplx_mult5.yml`):
  give one stimulus dict per test vector in `seq` (its inputs are `SIGR`, `SIGQ`, `RC`, `QC`, `QD`); there is
  no state to carry, so each period is independent. To check it over many random vectors, the check scripts
  use `Struct.step_many` rather than `run_cycles` (see `models/ldi_resonator/check_ldi_rsntr4.py`).
- **A filter core on its own** (`CMPLX_FLTR_CORE5B`, `dsp/cmplx/cmplx_fltr_core5b.yml`): the coefficient
  tables `RC`/`QC` are inputs (384-bit buses, entry *k* at bits 24k…24k+23, i.e. `RC[k] = k·RCOEF`), so there
  is no table-filling preamble — apply the impulse at period 0 directly. This is how the four Swift
  coefficient sets were checked against the `.dat` files.

## 5. Notes

- **Widths and sign.** Nets are bit vectors; `struct.signed(result, net)` interprets one as a signed integer.
  Input values are masked to the pin's width, so give a 20-bit pin a value in its range.
- **The clock.** Pass `CLK: 0` every period; `Struct` handles the edges itself.
- **Coefficient-table generators.** `KM_COEFF_GEN3`/`KM_COEFF_GEN6` fill their tables sequentially, so allow
  a quiet preamble (about 40 periods) before data, as in the example.
- **Going deeper.** The netlist format and the built-in cells are in `docs/Struct.md`; the
  Swift engine and how it is checked are in `docs/procedures/swift_sim.md`; simulating a circuit's behaviour
  (spectra, impulse responses) is `docs/procedures/python_sim.md` and `docs/procedures/analysis.md`.

## 6. The frequency response or the spectrum, and putting it into the circuit's document

There are two commands:

| You want | Command | Settings |
|---|---|---|
| a quick look at one output | `tools/plot_impulse.py` | on the command line |
| a plot that is kept, with 1 to 8 curves, or for the circuit's document | `tools/plot_fft.py` | in a plot file, `<netlist>_fft.yaml` |

### The plot file, and the document

A plot file named after the netlist and standing beside it, `dsp/fltr/fltr5b_fft.yaml` for `dsp/fltr/fltr5b.yml`, is also used by
`tools/struct_sfg.py --doc`: the plot and a table of its gains then go into the circuit's document, `docs/figures/fltr5b_sfg.md`.
To plot it without the document:

```
vy tools/plot_fft.py dsp/fltr/fltr5b_fft.yaml
```

For another filter, copy this file and change what differs:

```
title: FLTR5B, frequency response
netlist: dsp/fltr/fltr5b.yml
stim: dsp/fltr/fltr5b_sim.yaml              # the stimulus file (section 2): one pulse, then zeros
nets: {real: X5}                            # the output; a complex one: {real: X5R, imag: X5Q}
normalize: 524288                           # the size of the pulse, so that 0 dB is a gain of 1
ylim: [-80, 5]                              # the vertical axis, dB
png: docs/figures/net_fltr5b_fft.png        # for the document it must be in docs/figures/
source: 'Source: simulation of the netlist' # a small grey line in the corner
cases:                                      # one entry for each curve, up to 8
  - {name: X5, label: X5}
```

### An oscillator's spectrum

An oscillator has no input pulse: it starts from its start values and runs. Its plot file is called `<netlist>_spectrum.yaml`. Example: the resonator
LDI_RSNTR4, `dsp/ported/tst_ldi_rsntr4/ldi_rsntr4_spectrum.yaml`, plotted by the same program:

```
vy tools/plot_fft.py dsp/ported/tst_ldi_rsntr4/ldi_rsntr4_spectrum.yaml
```

`title`, `netlist`, `stim`, `nets`, `ylim`, `png` and `source` are as above. There are no `cases` and no `normalize`. Instead:

| Setting | Example | Meaning |
|---|---|---|
| `freq` | `asin(KCOEF/2**21)/pi` | the tone's frequency in cycles per clock period: a formula. It can use the names under `fixed:` of the stimulus file |
| `start` | `21` | the first period analysed, after the start values have reached the outputs |
| `length` | `16384` | how many periods are analysed. Best is a nearly whole number of cycles, here 255.999 |
| `near` | `0.005` | the largest spur (unwanted line) within this distance of the tone is reported |
| `zoom` | `0.002` | a second panel shows the tone ± this distance |
| `about` | a sentence | describes the circuit in its document, if the netlist has no `desc` |

The program fits a perfect tone to the output, takes it away, and plots what is left; the tone is put back as one red line. The document gets the
plot and a table: the tone, the largest spur near it, SFDR (tone minus the largest other line, in dB), SNR (power of the tone over the power of everything else), and more.
How the tone is fitted: `docs/procedures/analysis.md` section 1.

LDI_RSNTR4 gives a tone of 132.45 dB, SFDR 109.0 dB and SNR 105.9 dB, the same as its iVerilog simulation (`tst_ldi_rsntr4` in `docs/procedures/analysis.md`).

### A quick look at one output

To see a filter's frequency response from its impulse response, one command (CarrySave root). This example
is FLTR5B (`dsp/fltr/fltr5b.yml`), the real fifth-order filter; its output register is `X5`:

```
vy tools/plot_impulse.py dsp/fltr/fltr5b.yml --stim dsp/fltr/fltr5b_sim.yaml --net X5 --normalize 524288 -- -l -80 5
```

`tools/plot_impulse.py` is a thin driver that chains the two tools: it runs `tools/sim_struct.py` to write
the `X5` impulse response as a single column — normalised by the impulse amplitude so the FFT reads as
**gain**, 0 dB = unity — then `lib/anal_functs.py` to plot it. Everything after a bare `--` is passed to
`lib/anal_functs.py` (here `-l -80 5` sets the y-axis to −80…+5 dB). The column is written to
`out/fltr5b_X5.txt`.

Under the hood — the two commands the driver runs, and what each part means:

```
vy tools/sim_struct.py dsp/fltr/fltr5b.yml --stim dsp/fltr/fltr5b_sim.yaml --net X5 --normalize 524288 --out out/fltr5b_impulse.txt
vy lib/anal_functs.py -l -80 5 out/fltr5b_impulse.txt
```

- **First command — simulate and write one column.** `--net X5` writes only the `X5` output, one signed
  value per line, no header and no period column — the single-column file `lib/anal_functs.py` reads.
  `--normalize 524288` divides every value by the impulse amplitude: the stimulus
  (`dsp/fltr/fltr5b_sim.yaml`) puts `IN = 524288` (= 2^19) in for one period, so the output is the response
  to that impulse; dividing by it makes the response that of a *unit* impulse, and the FFT below then reads
  as **gain**, 0 dB = the input passing through unchanged. Without `--normalize` the column is the raw
  output — the same plot shape, shifted up by 20·log10(524288) = 114.4 dB. `--net` can name any net
  (`X0`…`X5` here), giving that register's response from the input.
- **Second command — plot the FFT.** `lib/anal_functs.py` (the repository's FFT-analysis tool) plots
  |FFT(h)| in dB: the x-axis is frequency in cycles per sample, from 0 to 1; `-l -80 5` sets the y-axis to
  −80…+5 dB; press `q` in the plot window to close it. `--png FILE` saves the figure, `--no-show` runs
  without a window, and `--report FILE` writes the peak gain, its frequency, the DC gain and the −3 dB band.
  `docs/procedures/analysis.md` documents `lib/anal_functs.py` in full.

### Several curves on one plot

For a filter simulated with several
stimulus sets — e.g. the four coefficient sets of the Swift CmplxFilter5B — one plot file (a *job*) describes every
simulation and the plot they share; `tools/plot_fft.py` simulates each case with `Struct` and draws all the
|FFT(h)| curves on one figure, 1 to 8 of them, each in its own colour:

```
vy tools/plot_fft.py dsp/cmplx/cmplx_fltr5b_fft.yaml --engine swift
```

The job `dsp/cmplx/cmplx_fltr5b_fft.yaml` names the netlist (`dsp/cmplx/cmplx_fltr5b.yml`), the stimulus
(`dsp/cmplx/cmplx_fltr5b_sim.yaml`: the impulse XR = 2^18 = 262144 at period 41, 1065 periods), the nets
to record (`real: X5R, imag: X5Q` — the filter's complex output), `normalize: 262144` (the impulse, so
|FFT| reads as gain, 0 dB = unity), the `title` ("5'Th Order Complex Bandpass Filter"), `ylim`, the `png`
it writes and a `data_dir` (each response is also written there as a text file `lib/anal_functs.py` can
read: one column real, two columns real + imaginary). Each `cases:` entry overrides the input pins for one
run — here the stored coefficients `RCOEF`/`QCOEF` and the quadrant `QD` that `CmplxMlt`'s init computes
from each Swift `(rval, qval)` pair (the mapping is commented in the job file). A case may also override
the netlist, the stimulus and the nets, so the same program plots any filter's impulse responses, real or
complex. `--engine swift|python` picks the engine (`docs/procedures/swift_sim.md`); `--no-show` saves the
figure without opening a window.
