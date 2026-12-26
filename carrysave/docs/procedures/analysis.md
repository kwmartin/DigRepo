# Analysing outputs: spectra, impulse responses and documentation figures (procedure dsp-sim, part 2)

How to characterize a simulated circuit: the spectrum of an oscillator by a fitted tone, the frequency response of a
filter from its impulse response, and the figures used in documents. It applies to Python records and to a verified
iVerilog bench alike. The circuits analysed so far, with their plots, are listed in `docs/results.md`.

## 1. Analysing a bench or a record: `tools/analyze.py`, `lib/anal_functs.py`


Figures for documents (short titles, zoom panel, regenerated from `docs/figures.yaml` by `tools/doc_figures.py`):
`docs/procedures/python_sim.md` §3.

Once a bench is verified, its outputs are characterized: the spectrum of an oscillator, or the frequency response of a
filter from its impulse response. Each circuit has an analysis file `analysis/<name>.yaml` (in git) that says how to
re-run its bench for the analysis and which outputs to analyse; one shared driver, `tools/analyze.py`, runs it and
calls the general command-line tool `lib/anal_functs.py`. The bench's verified stimulus is never changed: the
analysis writes its own stimulus. Plan `~/.claude/plans/output-analysis-fft-fit.md` (designer, 2026-12-01; first
iteration, to become a procedure once developed).

`vy tools/analyze.py NAME [--rerun] [--check] [--no-show] [--ylim LOW HIGH]` (CarrySave root; texts and paths in
`tools/analyze.yaml`). `--ylim LOW HIGH`: the plot's y-axis limits in dB for this run, in place of `-l LOW HIGH` in
NAME.yaml `anal_functs` (e.g. `vy tools/analyze.py filter_3e --ylim -80 5`). `source: struct` runs `Struct` in Swift
unless `CARRYSAVE_SWIFT` is set (0: Python, check: both compared; `docs/procedures/swift_sim.md`).
1. Writes the stimulus into `out/analysis/NAME/VerilogSpecs/` (not in git): the bench YAML's bench section with the
   changes of `set` (strings are expressions of the bench's `fixed` values, e.g. CCOEF from KCOEF), or `impulse`
   vectors (one period of the given input values, then zeros), by `tools/arch_vectors.py` `write_cell()`/`write_top()`.
   `dump: CLK` limits the VCD (waveform dump) to the clock: the full dump of TST_LDI_RSNTR3 is 86 MB per 320 periods.
2. `--rerun`: iVerilog with that stimulus (`VERILOG_SPECS_DIR`, verilogParse `makeTB.py`); the bench's recorder files
   are copied at once into `out/analysis/NAME/run/` (the next bench run overwrites `~/.xschem/simulations`).
   `--check`: also the expected values from `Struct` and `tools/arch_vectors.py compare` (0 mismatches required).
   Note: the run leaves the analysis run's recorder files in `~/.xschem/simulations`; re-run the bench before
   comparing it there (3.8 step 4).
3. Each signal (`files`: real and imaginary recorder files, `bits`, `start` = data vectors skipped, `length`) becomes
   signed decimal columns, `out/analysis/NAME/<signal>.txt`, which `lib/anal_functs.py` can also be given by hand.
4. With `freq` (an expression, cycles per sample): `lib/anal_functs.py --freq` per signal (`sign: -1` for a pair
   turning clockwise); without: one impulse-response plot of all signals. Report `out/analysis/NAME/report.md`,
   plots `<signal>.png` or `impulse.png`, figures `<signal>.fit.yml` or `impulse.yml`.

**A cell without an iVerilog bench** (2026-12-05): `source: struct` in `analysis/NAME.yaml` (`yaml` = the cell's SimLib
YAML, which has a `bench` section) replaces steps 1–2 by `Struct` of that YAML in its Swift port
(`docs/procedures/swift_sim.md`; Python if Swift cannot, with one stderr line), with the same stimulus: period 0 the
`init` pins high, the preamble, vector n in period P + n + 1 (P = number of preamble entries), one period more at the
end. Sample n of a signal is the period P + n + 2, the one a recorder writes on line P + n + 3 (`docs/procedures/flow.md`
3.7). Each signal names its nets, `nets: [real, imaginary]`, instead of `files` and `bits`. `--rerun` and `--check`
do not apply. Example: `vy tools/analyze.py cmplx_fltr3e` (CMPLX_FLTR3E, 1.5 s for simulation, plot and report).

**`lib/anal_functs.py`** (general; `vy lib/anal_functs.py --help`): files of 1 column (real) or 2 (X + jY).
- No option: impulse responses, |FFT(h)| without 1/N (0 dB = unity gain), every file overlaid (blue, green, magenta,
  cyan, …); since 2026-12-01 a 2-column (complex) response is plotted the same way (before, it was shifted by its last
  sample and divided by N). `--report FILE`: peak gain and its F, gain at F = 0, the −3 dB band, the last sample.
- `-p PER`: an oscillator record of whole periods (PER samples each), FFT divided by N. `-d`: the samples themselves.
- `--freq F` (exactly known, cycles per sample; < 0 for a clockwise tone), the designer's method: (a) least-squares
  fit of a perfect complex tone a·e^{j2πFn} (a real record: a·cos + b·sin); (b) subtract it; (c) FFT of the
  remainder, divided by N (amplitude per bin); (d) plot it with the tone added back as an impulse of amplitude |a|.
  No window. The quadrature error is the remainder's bin at −F: with a nearly whole number of cycles in the record
  (δ cycles short) the tone leaks into that bin only A·sin(πδ)/(N·sin(2πF)) (A = tone amplitude). `--fit-image`:
  fits tone and image together instead. `--freq-search`: refines F (±1 bin) to the largest fitted tone and reports
  the difference. Figures (printed; `--report FILE` as YAML): tone amplitude and phase, image (dBc = dB relative to the
  tone), DC, the largest remainder bins, SFDR (spurious-free dynamic range: tone − largest other bin, dB), SNR (tone
  power / remainder power). Texts in `lib/anal_functs.yaml`.
- `--start`, `--end`: the sample range; `--png FILE`: save the plot; `--no-show`: no window.
- Checked on float64 records (2026-12-01): a perfect tone of 63.37 cycles leaves a remainder at −212 dB (float
  rounding); `--freq-search` from F·1.0001 returns to F within 0.006 bins; an image of −60 dBc at 63.37 cycles reads
  −62.05 dBc from the FFT (0.37 bin off: needs a whole number of cycles) and −60.00 dBc with `--fit-image`.

| Analysis | Run | Result (2026-12-01) |
|---|---|---|
| `tst_ldi_rsntr3` | KCOEF = 51652 (16384 samples = 256.999978 cycles of F = 2·asin(KCOEF/2^20)/(2π) = 0.0156860 cycles per sample, the best of KCOEF 51000…51900 at N = 4096, 8192, 16384), CCOEF = round(√(1 − (KCOEF/2^20)²)·2^19) = 523652; run 16,390 periods: iVerilog 90 s, 0 mismatches against `Struct`; samples from data vector 2 | **XR + jXQ:** tone 262119 LSB (108.37 dB); image −126.5 dBc; remainder: largest bin 23.6 dB (bin 258, one above the tone at 257; bins 254–260 hold 13–25 dB). **Cause** (2026-12-01): the rounding of the two products in the LDI recurrence. It moves the state (v1, w) between neighbouring ellipses, so amplitude and phase drift slowly. Over the 16384 samples, \|XR + jXQ\| goes from +34…+40 LSB above its mean to −30…−32 LSB below it, and the phase drift × amplitude from about +30 to −20 LSB. That modulation puts its energy within a few bins of the tone. The amplitude is exactly the LDI invariant √Q, Q = v1² + w² − k·v1·w with k = KCOEF/2^19 (0.39 LSB rms difference). The same recurrence in float64 from the same state leaves −161 dB in those bins. With plain floor rounding ⌊K·x/2^19⌋ instead of KM_CS_MULT3's truncation it leaves 20–26 dB. So the bins come from the integer rounding itself, not from the multiplier's extra truncation, the circuit (0 mismatches) or leakage, DC 20.5 dB (mean XR 6.44, XQ −8.45 LSB, \|mean\| 10.6 LSB = −87.9 dBc). **Cause of the DC** (2026-12-01): both updates round down on average. From the recorded states, w′ = w − k·v1 + e_w and v1′ = v1 + k·w′ + e_v, with means e_w = −0.759 and e_v = −0.663 LSB per period. e_v is the truncation of K·w′/2^19 (KM_CS_MULT3's e and dropping O[2:0]). e_w is the same truncation plus −k = −0.0985 from feeding ~v1 = −v1 − 1. Constant biases move the orbit's centre to the fixed point v1* = e_w/k = −7.70, w* = −e_v/k = 6.73; the measured means are −7.76 and 6.70. The float recurrence with only these two biases gives −7.72 and 6.73, and without them −0.02 and 0.00. XR, XQ inherit the centre (XR = w − (k/2)·v1 → 7.08, XQ = c·v1 → −7.75); each output's own rounding adds about −0.65 LSB more (6.44, −8.45). Adding +0.5 Y LSB to each product (rounding to nearest instead of truncating) would leave e_w = −0.259, e_v = −0.163 and a centre of about (−2.6, 1.7) LSB; not tried (compare section 4, "IM error centring"); SFDR 84.8 dB, SNR 80.1 dB; frequency = formula within 3.4·10⁻⁵ bin. **O0_ + jO1_** turns clockwise (`sign: -1`): tone 262358 LSB (108.38 dB), image −32.17 dBc (O1_ leads O0_ by 90° − θ/2, θ = 2πF), largest other bin 23.5 dB |
| `tst_ldi_rsntr4` | KCOEF = 102902 (the P = 64 case: 16384 samples = 255.999 cycles of F = asin(KCOEF/2^21)/π = 0.0156249 cycles per sample), CCOEF = 523656, O0_ST = 4194304; run 16,390; iVerilog 144 s, 0 mismatches against `Struct` (2026-12-03) | XR + jXQ (24-bit outputs, 1/16 output LSB): tone 132.45 dB, SFDR 109.0 dB, SNR 105.9 dB, image −126.9 dBc; O0_ + jO1_: image −32.2 dBc (v1 and w are not a quadrature pair, as in `tst_ldi_rsntr3`). Python model of the same loop: `docs/figures/py_ldi_rsntr4_p64.png` (20-bit outputs, N = 262,080) |
| `tst_cmplx_fltr3c` | impulse XR = 2^18 = 262144 (the largest power of 2 within XR's 20-bit range; largest output 0.195·2^18 = 51,184, X0) in one period, 256 periods; iVerilog 7 s, 0 mismatches | X0…X3 all peak at F = 0.8906 (−0.1094 cycles per sample; the coefficient 0.6 − 0.5j has angle −39.81° = −0.1106 cycles, within one bin of 1/256): X0 −5.0 dB, X1 −15.2 dB, X2 −8.7 dB, X3 −15.2 dB; at F = 0: −11.1, −24.7, −17.0, −27.5 dB; the response falls below 2 LSB within 31 periods, X0 and X3 keep a 2 LSB residue (truncation) |
| `cmplx_fltr3e` | CMPLX_FLTR3E (signed tables KM_COEFF_GEN5), `source: struct`, the bench TST_CMPLX_FLTR3E's coefficients since 2026-12-11: RCOEF = 402769, QCOEF = 335641 (e^(+j·39.806°)); its preamble without the impulse (`set:`), the impulse XR = 2^18 as data vector 0 (period 5, as the bench), 1,024 periods; Struct in Swift, 1,031 periods 0.12 s (2026-12-11). `tools/analyze.py` put an impulse only on the bench's `data:` pins, so a `run:` bench got none: fixed 2026-12-11 (the pins `impulse: values` names) | Struct's samples = the iVerilog recorder samples of the verified run (13:51), bit for bit (SimLib `tools/bench_fft.py` starts one line earlier, a zero); peaks X0 3.680 dB, X1 0.347, X2 1.248, X3 0.0137 dB at F = 0.0928; at F = 0: −10.05, −17.87, −16.84, −25.90 dB (as `SIMLIB/docs/Bench_FFT.md`); X0 and X2 each have two peaks within 0.001 dB, so the peak F depends on N. Before 2026-12-11 (0.6 − 0.5j, 256 periods): `results/cmplx_fltr3e_impulse/` |
| `filter_3e` | FILTER_3E (k = 1/4), `source: struct` of `SIMLIB/dsp/filters/filter_3e.yml` (converted 2026-12-06 from `ver_lib/FILTER_3E.v` by `tools/v2struct.py`; KM_REXS24 → model `regs`): X = 2^20 in one period, 512 periods; Struct in Swift 514 periods 0.07 s, whole command 1.6 s (2026-12-06) | Struct OUT = iVerilog OUT of TST_FILTER_3E (`~/.xschem/simulations/TST_FILTER_3E.out`, run 2026-12-06 09:02, sample n = line n + 3), 0 mismatches in 512; peak +0.0123 dB at F = 0.0176, F = 0: +0.0109 dB, −3 dB band ±0.0410; transmission zero (zero-padded FFT of the iVerilog OUT, 2^18 points) −99.7 dB at F = 0.080429, exact zero acos(0.875)/(2π) = 0.080431 |


## Impulse-response bench setup (`tools/impulse_bench.py`, Option A)

To simulate a filter's impulse response the bench input is a single impulse: one period of the impulse value on
the input pin, then zeros. `tools/impulse_bench.py` derives everything from the cell YAML so nothing has to be
recalled (run from the CarrySave root):

    vy tools/impulse_bench.py dsp/cmplx/cmplx_fltr5.yml          # stimulus in out/impulse_bench/cmplx_fltr5/ (instant)
    vy tools/impulse_bench.py dsp/cmplx/cmplx_fltr5.yml --ui     # also copy to the Sim UI run folder
    vy tools/impulse_bench.py CELL.yml --pin XR --amplitude A --length L --out DIR

What it derives, and why:

- **Amplitude** = the largest power of two within the impulse pin's signed range, 2**(width-2); for a 20-bit
  pin (XR, XQ of these filters) that is 2^18 = **262144**. Why a power of two: the response is normalised as
  h = output/amplitude, and a power-of-two amplitude makes that division exact (no rounding), so |FFT(h)| reads
  0 dB = unity gain. Why 2^18 and not larger: XR is a 20-bit two's-complement input (range -2^19 ... 2^19-1 =
  -524287 ... 524287); 2^18 is the largest power of two that fits as a positive 20-bit signed value (2^19 =
  524288 would wrap to -524288). It also leaves headroom for the filter's gain: the outputs of an impulse stay
  inside the 20-bit registers while amplitude x peak-gain < 2^19 (CMPLX_FLTR5's peak gain is about 1.5, so
  262144 x 1.5 = 393216 < 524287).
- **Maximum without overflow**: the largest value the pin can hold without wrapping is 2**(width-1)-1 = 524287
  for a 20-bit signed pin. 262144 is not that maximum; it is the largest power of two below it. On the output
  side the bound is the filter's peak gain: amplitude x peak-gain must stay below 2**(width-1), so a filter
  with a larger gain needs a smaller amplitude. The tool prints the pin's maximum; an impulse run's recorder
  files show the largest output against it.
- **Preamble** (the periods the input is held at 0 while the coefficient tables fill): the cell's own bench
  preamble if it has one (CMPLX_FLTR5's is 40); else KM_COEFF_GEN5 -> one UPD pulse + 3 settle periods (GEN5
  loads its table on a driven UPD), KM_COEFF_GEN6 -> two 16-period self-refills = 32 (GEN6 refills itself every
  16 periods and has no UPD pin to drive). The impulse is data vector 0, the period right after the preamble
  (CMPLX_FLTR5: period 41).

Then run it: `vy tools/analyze.py NAME --rerun` for the iVerilog impulse run (bench route) or the Struct impulse
response (`source: struct`), or copy the stimulus to the Sim UI run folder with `--ui` and run the bench in
run_sim_ui (the UI warns that the copy differs from the verified stimulus and prints the restoring `cp`). By
default the tool writes only the stimulus (instant); `--expected` additionally simulates in Python `Struct` to
write the expected-values file (the reference `tools/arch_vectors.py compare` checks an iVerilog run against) —
that simulation is the slow part (~1 min for a large filter), so it is opt-in. The bench's own run writes the
actual values either way.

## 2. Plotting a filter's frequency response and the documentation figures


`lib/anal_functs.py` plots |FFT(h)| in dB. For an impulse response this is the gain a sinusoid
sees through the filter at each frequency, so a passband with unity gain plots at 0 dB. The
frequency axis is in units of the sample rate, from 0 to 1, and is symmetric about 0.5. `-l LOW
HIGH` sets the dB range. Several files are drawn on the same plot, in the order blue, green,
magenta, cyan. Press `q` in the plot window to close it.
A file of two columns is a complex impulse response (real, imaginary), plotted the same way (since 2026-12-01).
The other options (`--start/--end`, `--png`, `--no-show`, `--report`, and `--freq`, the tone-fit spectrum of an
oscillator) and the analysis of a circuit's own bench outputs (`tools/analyze.py`) are in section 1 of this document.

Both bit-accurate responses, shift 2 (blue) and shift 3 (green), on the same plot:

```
vy lib/anal_functs.py -l -60 5 out/filter_3e_impulse.txt out/filter_3e_k8_impulse.txt
```

With the float models as well (blue and green: bit-accurate; magenta and cyan: float):

```
vy lib/anal_functs.py -l -60 5 out/filter_3e_impulse.txt out/filter_3e_k8_impulse.txt out/filter_3e_impulse_float.txt out/filter_3e_k8_impulse_float.txt
```

To plot the impulse responses themselves, instead of their FFTs, add `-d` (colors blue, green,
magenta, cyan):

```
vy lib/anal_functs.py -d out/filter_3e_impulse.txt out/filter_3e_k8_impulse.txt
```

The figures of a circuit's generated document (`docs/figures/<name>_sfg.md`: signal-flow graphs and frequency response) are not in
`docs/figures.yaml`: `tools/struct_sfg.py --doc` makes them (`docs/README.md`, "From a netlist to its document").

**Figures for the documentation** (designer, 2026-12-03): every other figure used in a document is an entry of
`docs/figures.yaml` with a short `doc_title` (the plot's title, no file names or methods), its data file and how to make
it (`make:`, e.g. `{maker: ldi_v2g, P: 64, g: 4}`), the tone `freq`, dB `lims`, an optional `zoom` (a second panel of
F ± zoom, where the peaks beside the tone are readable) the `png` it writes, under `docs/figures/`, and `source`, a small grey line in the bottom right corner saying what
produced the data ("Source: Python model", "Source: iVerilog simulation"). File and figure names start with `py_` or `ivl_`. Regenerate:

```
vy tools/doc_figures.py                     # every figure
vy tools/doc_figures.py py_ldi_rsntr4_p64   # one; --remake re-simulates its data, --show opens the window
```

A `panels:` entry (2026-12-16) draws several spectra under each other in one figure, as PNG and PDF, for papers (e.g. `net_cordic_spectra`, the
two-stage generator at three frequencies; `net_` = data from a circuit's YAML netlist): levels in dBc, the largest spur marked.
A `pairs:` entry joins two figures side by side (`left`, `right`: figure names; `png`), e.g. `py_pair_p64`, LDI_RSNTR4
against the B = 24 reference; a pair's name can be given like a figure's. Data files go to `out/doc_figures/` (not in git; made again when missing). A new kind of data needs a maker
function in `tools/doc_figures.py` (`makers`). The same title and panel are available on the command line:
`--freq F --title TEXT --zoom Z` (`$file` in TEXT is the file name). Since 2026-12-03 `lib/anal_functs.py` turns off
matplotlib's path simplification, which drew a +11 dB bin beside the tone of a 262,080-point spectrum at about −30 dB.
