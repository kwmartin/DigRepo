# Cordic rotation: the two-stage version compared with the 14 butterflies

Measured 2026-12-16 on gate-level netlists (no schematics exist yet). Paths are relative to
`/home/Dropbox/programming/Python/CarrySave`. Status and next steps: `docs/future_work.md` section 8.

**Recommendation (Claude): the two-stage rotation.** It uses less than a third of the power and is more accurate. Its
disadvantage is a lower maximum clock rate. **The designer's decision, 2026-12-16: the two-stage rotation.**

## The two circuits

Both take X0, Y0 (cosine and sine from the look-up tables, after the swap) and turn them by the rest of the angle, given by
the 13 low bits of the phase, `ACM[12:0]`. The result is X, Y before the output inversion. X and Y are in units of 2^-20.

| | Two-stage (`r16`) | 14 butterflies (`bf14`) |
|---|---|---|
| Method | rotate by a 4-bit digit of the angle, then one multiplication by the angle that is left | 14 steps, each adding or subtracting a shifted copy |
| Netlist | `dsp/cordic/cordic_r16.yml` | `dsp/cordic/cordic_bf14.yml` |
| Python model | `models/cordic/radix16_model.py` | `models/cordic/butterfly_model.py` (as `Cordic3.swift`) |
| Registers | after the angle path, stage 1 and stage 2 | after each butterfly |

## Results

| | Two-stage | 14 butterflies |
|---|---|---|
| Power, random phases, 1000 ps clock | 7,277 uW | 23,558 uW |
| Power, steady tone, 1000 ps clock | 6,852 uW | 22,712 uW |
| Shortest clock period (slowest stage) | 398 ps (2.5 GHz) | 331 ps (3.0 GHz) |
| Clocks from X0, Y0 to X, Y | 2 | 14 |
| Flip-flops | 126 | 772 |
| Other gates | 3,259 | 7,624 |
| Largest error, units of 2^-20 | 2.56 | 7.70 |
| Largest spur (unwanted tone) | -130.7 dB | -127.0 dB |

Where the numbers come from:
- **Power, periods, gates:** `out/cordic_timing/report.yaml`. Power in uW = energy per clock in fJ / 1000 ps x 1000, so at
  this clock 7,277 uW is also 7,277 fJ per output sample. Ratio with random phases: 23,558 / 7,277 = 3.2.
- **Random phases:** a new random 20-bit phase each clock, 1,000 clocks counted. **Steady tone:** the phase advances by 41,943
  of 2^20 each clock, a tone at 0.04 of the clock frequency. Both circuits get the same phases.
- **Shortest period** = latest data arrival - arrival of the capturing clock + setup time, for the slowest possible path:
  two-stage, register RX1: 409.0 - 28.1 + 16.7 = 398 ps; butterflies, register RY0: 345.1 - 30.4 + 16.7 = 331 ps. Both
  paths start at the inputs, assumed to change 100 ps after the clock edge.
- **Error and spur:** `docs/decisions.md` (the Cordic rotation row, 2026-12-15), from `models/cordic/radix16_model.py`.

Power by group, random phases, uW:

| | Two-stage | 14 butterflies |
|---|---|---|
| Logic | 4,927 | 9,412 |
| Registers | 1,764 | 10,762 |
| Clock buffers | 547 | 3,331 |
| Inputs | 40 | 53 |

**Fewer registers would not save the butterflies:** their logic alone (9,412 uW) uses more than the whole two-stage circuit.

Shortest period of each two-stage register bank: angle 393 ps (RR) and 199 ps (RC); stage 1: 398 ps (RX1, RY1) and
82 ps (RB); stage 2: 384 ps (RX2, RY2). The three stages are nearly equal, so a faster clock needs more than one of them split.

## Update 2026-12-16: output negation added to the two-stage circuit

The figures above are from before it. `CORDIC_R16` now negates X and Y itself (pins INVX, INVY; 21-bit signed outputs): 7,450 uW
with random phases and 6,964 uW with the tone (1000 ps clock), 132 flip-flops, 3,307 other gates, shortest period still 398 ps (stage 2:
396 ps). The butterflies are still measured without it. `out/cordic_timing/report.yaml` holds the new figures.

Other ways to negate, measured on the whole circuit with random phases (scratch netlists, not kept; without negation 398 ps, 7,344 uW
with 130 flip-flops): `KM_2CMPL20` before the last register 489 ps, 7,672 uW; `KM_2CMPL20` in a clock period of its own 396 ps,
8,376 uW, one clock more; the version used 398 ps, 7,419 uW before its two sign flip-flops.

INIT added the same day (designer: every circuit with memory starts in a known state): 15 buffers, all 132 flip-flops cleared to 0;
7,487 uW with random phases, 7,001 uW with the tone, 3,322 other gates, shortest periods unchanged. INIT is constant in operation, so
the static timing leaves it out (`constant:` in `tools/cordic_timing.yaml`).

## The whole generator (2026-12-16)

`TST_CORDIC3` = accumulator `ACCUM5` + `CORDIC5` (tables, quadrant logic, `CORDIC_R16`), as drawn: 10,097 uW with a new random frequency
word each clock, 9,242 uW with a constant one (1000 ps clock); shortest period 396 ps, set by stage 2 of the rotation. X and Y come
5 clocks after the phase. Details: `docs/records/add_circuit_tst_cordic3_2026-12-16.md`.

### Output spectrum

![Output spectrum at three frequencies](figures/net_cordic_spectra.png)

*Output spectrum of the two-stage sine and cosine generator at output frequencies of (a) 0.01235, (b) 0.12346 and (c) 0.31416 times
the clock frequency. Complex output X + jY, 65,536 samples, no window; one bin is 1/65,536 of the clock frequency. Levels are relative to the
output tone (dBc), which was fitted, subtracted before the Fourier transform and drawn back as one line. The largest spur is
-120.5, -120.6 and -120.4 dBc; the signal-to-noise ratio is 114.2 dB in all three cases.*

Simulated from the netlist of the drawn circuit (`dsp/ported/tst_cordic3/tst_cordic3.yml`). The largest spur is at the level expected from
cutting the 36-bit phase to 20 bits: -6.02 x 20 = -120.4 dBc. The rotation alone reaches -130.7 dBc (table above, all 2^20 phases once).
For a density per unit of clock frequency, add 10 log10(65,536) = 48.2 dB to the noise levels (not to the spurs).
Made by `vy tools/doc_figures.py net_cordic_spectra` (settings in `docs/figures.yaml`, `panels`); also as
`docs/figures/net_cordic_spectra.pdf`.

## 24 bits (2026-12-17)

The designer asked whether 24-bit registers and adders, and a further butterfly at the end, would improve the spectrum. The limit is the
20-bit phase (-6.02 x 20 = -120.4 dBc), so neither does anything until more phase bits are used. With 24 phase bits the next limit is the
amplitude growth r*r/2 of stage 2 (r: the small angle it turns by, at most 2^-8.87 rad), about -130.7 dBc.

| Version | Phase bits | Largest spur (dBc) | SNR (dB) | Rotation power (uW) | Flip-flops | Stage 2 period (ps) |
|---|---|---|---|---|---|---|
| built, X and Y 21 bits | 20 | -120.4 | 114.2 | 7,508 | 132 | 395.9 |
| 24-bit X, Y | 20 | -120.4 | 114.6 | - | - | - |
| 24-bit X, Y, final butterfly | 20 | -120.4 | 115.0 | - | - | - |
| 21-bit X, Y | 22 | -130.7 | 119.9 | - | - | - |
| A: 24-bit X, Y | 24 | -130.6 | 123.3 | 7,872 | 144 | 395.2 |
| B: A + final butterfly, 2^-10 rad, one clock more | 24 | -138.0 | 128.0 | 9,450 | 195 | 389.8 |
| **C: A + gain row in stage 2 (chosen)** | 24 | -138.7 | 127.4 | 8,267 | 147 | 395.6 |

Spur: the worst of 12 output frequencies, 65,536 samples each (`vy models/cordic/studies/cordic_24bit/variants_report.py`). Power: rotation
alone, 1000 ps clock, random phases, the same for all. The netlists of A and B were trials and are not kept.

Why 24 bits cost so little: the adders were already 24 bits wide and rounded their 3 lowest bits away. Gain row: stage 2 subtracts
g x M/2^23, with a = |r| >> 8 and g = 0 for a below 8, 4 for 8..11, 8 for 12..15, 16 for 16 and 17.

**The whole generator, version C**, from its drawings (`dsp/ported/tst_cordic4/tst_cordic4.yml`, cell CORDIC_24 = ACCUM6 + CORDIC6; model `models/cordic/radix16b_model.py`; all from
`vy tools/cordic24_check.py`), beside the built one with the same stimulus:

| | TST_CORDIC3 (built) | TST_CORDIC4 |
|---|---|---|
| Largest spur at 0.01235, 0.12346, 0.31416 of the clock (dBc) | -120.5, -120.6, -120.4 | -138.8, -138.8, -138.7 |
| SNR (dB) | 114.2 | 127.4 |
| Shortest period, set by stage 2 (ps) | 395.9 | 395.6 |
| Power, 1000 ps, random frequency word each clock (uW) | 10,061 | 11,152 |
| Power, 1000 ps, output at 0.12346 of the clock (uW) | 10,281 | 11,509 |
| Flip-flops; all cells | 252; 4,607 | 286; 4,950 |
| Clocks from the phase to X, Y | 5 | 5 |

Drawn, checked in iVerilog and taken through the flow 2026-12-17: `docs/records/add_circuit_tst_cordic4_2026-12-17.md`. Not covered: SPICE, glitch power.

## What was checked, and what is not included

- Every net equals the functional simulation in every counted clock period (4 runs, 0 differences), and no signal arrives
  outside its calculated time window. Both netlists equal their Python models at all 2^20 phases (2026-12-15).
- Not included: glitches (brief extra transitions), which add power to both; the look-up tables and the output inversion;
  the effect of slow input edges; a comparison with SPICE. Wiring is estimated as 0.6 x the input capacitance a net drives.
- Conditions: 0.8 V, 53 degrees C.

## If the two-stage version is chosen

1. The look-up tables need new contents: cosine and sine at the slice centres, amplitude 1 - 4 x 2^-20 (`tools/lut_gen.py`).
2. 195 of its 3,631 nets have a load ratio (load / input capacitance of the driving inverter) of 4.3 to 4.7, over the limit
   of 4. Buffers are worth trying where they do not slow the slowest path.
3. For a clock period under 398 ps, the stages have to be split, starting with the slowest.

## To repeat it

`vy tools/cordic_timing.py` (settings `tools/cordic_timing.yaml`); rules in `docs/procedures/timing_power.md`. Function and load
ratios: `vy tools/cordic_struct_check.py --loads`.
