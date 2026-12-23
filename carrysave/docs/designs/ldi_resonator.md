# LDI resonator: studies of rounding, dither, DC, word widths and the LDI_RSNTR4 datapath

Design notes and results for the LDI (lossless discrete integrator) resonator cells LDI_RSNTR1–LDI_RSNTR4, moved
unchanged from the former docs/designs/ldi_resonator.md (2026-12-04). The cells, their benches and timing are in
`docs/procedures/flow.md` 3.7; every result file and plot is listed in `docs/results.md`; how the spectra are made is
`docs/procedures/analysis.md`. Section numbers such as "3.7" or "section 4" below refer to `docs/procedures/flow.md`
and `docs/decisions.md`.

**Rounding instead of truncating in LDI_RSNTR3's loop** (designer's question, 2026-12-02; `Struct` only, no cell changed).
ADD1 and ADD2 (CSA24_A3) take the state at the product's scale, `{O1_[19], O1_[19:0], 3{Z}}` and `{O0_[19],
O0_[19:0], 3{Z}}`. Tying some of those three low bits high (TI_HI) adds a constant before CPA1 and CPA2 drop bits
[2:0] (8 O LSB = 1 Y LSB), with no other logic. Four variants were run in `Struct`: KCOEF = 51652, 16,390 periods,
16384 samples from data vector 2, tone fit at the formula frequency (no `--freq-search`). r0's XR, XQ equal the
iVerilog record in every sample. The columns:
- e_w, e_v: the mean rounding errors per period of the w and v1 updates.
- Centre: the means of v1 = O0_ and w = O1_.
- DC: 20·log10 of \|mean of XR + jXQ\|.
- Near-tone: the largest bin within ±4 bins of the tone. The tone is 108.37 dB in every variant.

| Variant: ADD1 / ADD2 bits [2:0] | e_w | e_v | Centre (v1, w) | Mean (XR, XQ) | DC (dB) | Near-tone (dB) | SFDR (dB) | SNR (dB) |
|---|---|---|---|---|---|---|---|---|
| r0: 000 / 000 (the cell) | −0.759 | −0.663 | (−7.76, +6.70) | (+6.44, −8.45) | 20.5 | 25.1 | 83.3 | 78.7 |
| r4: 100 / 100 (+0.5 Y LSB, round to nearest) | −0.261 | −0.164 | (−2.75, +1.68) | (+1.43, −3.45) | 11.4 | 28.7 | 79.7 | 76.3 |
| r5: 101 / 101 (+0.625) | −0.138 | −0.034 | (−1.45, +0.35) | (+0.10, −2.16) | 6.6 | 23.3 | 85.0 | 81.1 |
| r65: 110 / 101 (+0.75 / +0.625; the extra 1/8 on ADD1 offsets −k from ~v1) | −0.007 | −0.037 | (−0.11, +0.39) | (+0.14, −0.82) | −1.8 | 26.2 | 82.2 | 80.5 |

- **The biases move as predicted.** Each constant raises e_w and e_v by its own value, to within 0.004.
- **r65 removes the loop's DC** (22 dB less). Its XQ keeps −0.82 LSB from its own rounding in CPA3: only CPA3's
  carry-in (1/8 Y LSB) is free to correct it.
- **The near-tone bins, SFDR and SNR do not improve:** they are the rounding's amplitude and phase wander, not its
  mean. Each variant follows a different orbit, and 16384 samples is a short window of it, so differences of ±3 dB
  mean nothing.
- **Not applied:** a cell with it would be a new cell, LDI_RSNTR4 (section 1).
- The scripts are `models/ldi_resonator/studies/ldi_rounding/run_variant.py` (one variant: a copy of the YAML with the constants, in
  `Struct`) and `models/ldi_resonator/studies/ldi_rounding/summary.py` (this table).

**Coefficient dither in LDI_RSNTR3** (designer's question, 2026-12-02; Python only, no cell changed). This is KM_COEFF_GEN7's
dither (`docs/designs/signed_coefficient.md` 11). The coefficient gets 8 more fraction bits, K28 = KCOEF·256 + KFRAC. An 8-bit
accumulator adds KFRAC at each table refill (one period in 16). Its carry DCI (1 in KFRAC of 256 refills) makes the
rebuilt table j·(KCOEF + DCI).

**One accumulator serves both loop multipliers.** MLT1 and MLT2 read the same table `KC` from the one instance GEN.
With GEN made a KM_COEFF_GEN7, both see the identical (dithered) table in every period, also during a rebuild.
Dithering cannot make the loop grow or decay, because the LDI update [1, −k1; k2, 1 − k1·k2] has determinant 1 for
any k1, k2. MLT3 (gain c) has its own table, GENC; dithering it needs a second KM_COEFF_GEN7 with CFRAC.

`vy models/ldi_resonator/ldi_rsntr3_model.py [CASE …] [--long N] [--check N] [--no-show]` (CarrySave root; cases, settings and texts in
`models/ldi_resonator/ldi_rsntr3_model.yaml`; all six cases about 4 min) does, for each case:
1. Records the table of every period from `Struct` of KM_COEFF_GEN7 (FRAC = 0 behaves as KM_COEFF_GEN6). The
   sequence repeats every 4096 periods (256 refills). After each refill pulse, entry j takes its new value j periods
   later.
2. Runs a fast bit-exact model of the loop, ADDZ (XR) and MLT3 + CPA3 (XQ). KM_CS_MULT3's product is integer
   arithmetic: S + C = (Σ ⌊D[nibble k]/2^(16, 12, 8, 4, 0)⌋ − SIG[19]·D[8]) mod 2^24, the five rows of KM_COEFF_MUX3
   added exactly by the carry-save chain. It ran 200,000 periods in 0.27 s; `Struct` took about 70 s per 16,000.
   The formula matched `Struct` in 7,200 products, on every table (mixed ones too) of COEFF/FRAC 51652/128,
   523651/136, −300001/77 and 524286/255.
3. Checks every case:
   - 2,000 random products on its tables against `Struct` of KM_CS_MULT3;
   - 3,000 periods against `Struct` of the variant cell: LDI_RSNTR3 with GEN (and GENC) made KM_COEFF_GEN7, YAML
     written to `out/ldi_dither/`.

   All six cases: 0 differences.
4. Runs 1,048,576 periods from (v1, w) = (262144, 0) and reports:
   - F_meas: the frequency of the largest fitted tone;
   - the amplitude range and DC;
   - a 262,144-sample spectrum by the tone-fit method (`lib/anal_functs.py`).

   The report is `out/ldi_dither/report.md` (not in git; the tool's output).

Case names (defined in `models/ldi_resonator/ldi_rsntr3_model.yaml` `cases`): **none** = no dither (the cell as analysed, KFRAC = CFRAC =
0); **loop** = the loop coefficient KCOEF (MLT1, MLT2) dithered by KM_COEFF_GEN7, with KFRAC computed from the target
F = 257/16384 (it comes out as 1); **half** = KFRAC = 128, so the loop coefficient averages KCOEF + 128/256, half of
one KCOEF step above 51652; **gain** = the gain coefficient CCOEF (MLT3) dithered too, CFRAC computed from
c = √(1 − k²/4); **none_257** = no dither, with the report's reference frequency set to F = 257/16384.

| Case | KCOEF + KFRAC/256, CCOEF + CFRAC/256 | F wanted (cycles/sample) | F_meas − F wanted | Image (dBc) | SFDR (dB) | SNR (dB) |
|---|---|---|---|---|---|---|
| none (the cell) | 51652 + 0, 523652 + 0 | 0.0156860338 | −5.15·10⁻⁹ | −127.2 | 71.9 | 69.0 |
| loop (F = 257/16384) | 51652 + 1/256, 523652 + 0 | 0.01568603516 | −3.05·10⁻⁹ | −127.3 | 82.4 | 75.2 |
| loop_gain | 51652 + 1/256, 523651 + 136/256 | 0.01568603516 | −3.05·10⁻⁹ | −157.2 | 82.4 | 75.2 |
| loop_half | 51652 + 128/256, 523652 + 0 | 0.01568618576 | −1.41·10⁻⁹ | −127.0 | 82.0 | 75.4 |
| loop_half_gain | 51652 + 128/256, 523651 + 132/256 | 0.01568618576 | −1.41·10⁻⁹ | −157.8 | 82.0 | 75.4 |

- **Frequency resolution: about 100× finer.** One KCOEF LSB moves F by 1/(π·2^20·√(1 − k²/4)) = 3.04·10⁻⁷
  cycles/sample; one KFRAC LSB by 1.19·10⁻⁹. loop_half lies 1.557·10⁻⁷ above none, against 128 × 1.187·10⁻⁹ =
  1.519·10⁻⁷. The rounding shifts each orbit's frequency by −1.4…−6.5·10⁻⁹ (column 4), so F is set to within
  about ±4·10⁻⁹, not 1.2·10⁻⁹.
- **Close-in spurs: no measurable change.** Five start states (v1, w) = (262144, 0), (262000, 120), (261000, 5000),
  (250000, −7000), (200000, 0) were run; the script is `models/ldi_resonator/studies/ldi_dither/starts.py`. SFDR without
  DC and image: none 71.9–81.0 dB, loop 71.6–82.4, loop_half 74.4–82.0. SNR: 69.0–74.4, 68.8–75.2, 71.3–75.4. The
  spread between start states (about 10 dB) exceeds any difference between cases. The first start state's apparent
  +10 dB was chance. The close-in wander comes from the rounding of each update, which dither does not change.
- **Gain dither (MLT3): the image improves by 30 dB,** −127 → −157 dBc. With c to 28 bits, XQ = c·v1 matches XR's
  amplitude 256 times more closely. Nothing else changes: MLT3 is outside the loop.
- **DC is unchanged** (+6.5, −8.5 LSB): it is the truncation bias. The rounding constants above (r65) remove it.
- **Cost per KM_COEFF_GEN7:** CLA8 + 8 DR_3X2 + KM_RG21's extra bit + a BUF20_1X1, and an 8-bit FRAC input.

**The image and DC lines of XR + jXQ, predicted** (designer's question, 2026-12-02). The record is
`results/ldi_dither/none_X.txt`: the cell as it is (KCOEF 51652, CCOEF 523652), 262,144 samples. The measured values come
from a joint least-squares fit of tone, image and DC at F_meas. The script is `models/ldi_resonator/studies/ldi_dither/spur_predict.py`.

- **Image (at −F).** XR is the exact quadrature output, of amplitude c·A, where c = √(1 − (K/2^20)²) = 0.998786029
  and A is v1's amplitude. XQ = (CCOEF/2^19)·v1 = 0.998786926·v1, so XQ's amplitude is larger by
  ε = 0.998786926/0.998786029 − 1 = 8.98·10⁻⁷. With XR = R·cos θ and XQ = (1 + ε)·R·sin θ,
  XR + jXQ = (1 + ε/2)·R·e^{jθ} − (ε/2)·R·e^{−jθ}. So the image is B = −(ε/2)·conj(a), where a is the fitted tone:
  frequency exactly −F_meas, amplitude ε/2 of the tone (−127.0 dBc), phase 180° − the tone's phase.
  - Predicted: 0.1176 LSB at +81.50° (+0.0174 + 0.1163j), −126.96 dBc.
  - Fitted: 0.1140 LSB at +85.77° (+0.0084 + 0.1137j), −127.22 dBc. The tone is 261963.06 at +98.50°.
  - The remaining 8 % is the outputs' own rounding. With CCOEF dithered to 28 bits, ε is 256 times smaller
    (image −157 dBc, above).
- **DC (at 0).** The mean rounding errors move the orbit's centre to (e_w/k, −e_v/k). Both means can be predicted
  without simulating:
  - Taking Y = O[22:3] drops O[2:0], on average 3.5/8 Y LSB.
  - KM_CS_MULT3's rows shifted by 16, 12, 8 and 4 bits each lose (1 − 2^−s)/2 O LSB on average. The exception is a
    nibble selecting D[0] = 0, 1 time in 16. Total 1.844 O LSB.
  - So e_v = −(3.5 + 1.844)/8 = −0.668 (measured −0.663), and e_w = e_v − k = −0.766 (measured −0.759).

  Predicted centre (−7.78, +6.78), measured (−7.76, +6.70). XQ's mean ≈ c·v1* + e_v = −8.44, measured −8.41. XR's
  mean ≈ w* minus ADDZ's rounding (not yet predicted), measured +6.43. The fitted DC is 10.59 LSB at −52.60°.
- **Not predicted:** the skirt next to the tone (the deterministic amplitude and phase wander of the rounded
  recurrence, which depends on the start state), and the frequency shift from rounding. F_meas = 0.015686029547 is
  4.25·10⁻⁹ cycles/sample below 2·asin(K/2^20)/(2π).

**r65 in the bit-exact model, and the DC over the coefficient range** (designer, 2026-12-02; Python only, no cell changed).
Two cases were added to `models/ldi_resonator/ldi_rsntr3_model.yaml`: `none_r65` (the cell with r65) and `half_gain_r65` (r65 with loop
and gain dither). Both match `Struct` of their variant cells with 0 differences in 3000 periods.

On the cell (KCOEF 51652, 1,048,576 periods):

| | DC (XR, XQ) | \|DC\| | Image | SFDR | SNR |
|---|---|---|---|---|---|
| no constant | +6.46, −8.51 | 10.69 LSB (20.6 dB) | −127.2 dBc | 71.9 dB | 69.0 dB |
| r65 | +0.13, −0.87 | 0.88 LSB (−1.1 dB) | −126.9 dBc | 74.5 dB | 69.5 dB |

- Over the five start states, \|DC\| is 0.76–0.94 LSB with r65 (10.57–10.69 without). SFDR and SNR stay within
  the start-state spread.
- The remainder is mostly XQ's own rounding in CPA3.
- Plot: `results/ldi_rounding/none_r65.png`.

The DC as a function of KCOEF, from a joint least-squares fit of tone, image and DC over 262,144 periods (a plain mean
picks up up to A/(N·sin πF) of the tone when N·F is not a whole number). Values are \|DC\| in LSB:

| KCOEF (periods per cycle) | 8235 (400) | 20589 (160) | 32939 (100) | 51652 (63.8) | 82241 (40) | 164000 (20) | 300001 (10.8) |
|---|---|---|---|---|---|---|---|
| no constant | 55.6 | 24.1 | 14.8 | 10.6 | 7.0 | 3.8 | 2.9 |
| r65 (+0.75 / +0.625) | 7.4 | 1.1 | 0.8 | 0.8 | 1.1 | 1.2 | 1.5 |
| r54 (+0.625 / +0.5) | 6.6 | 3.9 | 2.0 | 2.5 | 2.0 | 1.5 | 1.7 |
| r55 (+0.625 / +0.625) | 1.5 | 2.2 | 1.6 | 2.1 | 1.9 | 1.5 | 1.7 |

- Without a constant the DC grows as 1/k (the orbit centre is the rounding bias divided by k).
- r65 is the best single choice from 10.8 to 160 periods per cycle. At 400 periods per cycle the leftover bias,
  multiplied by 1/k = 64, leaves 7.4 LSB.
- With loop dither KFRAC = 128/256, the loop's mean rounding error is smaller: the centre is (−5.9, +5.3) instead of
  (−7.8, +6.7). r65 then overcorrects to 1.6 LSB (opposite sign), and r54 gives 0.13. Why the dither changes the
  bias is not yet known.
- The scripts are `models/ldi_resonator/studies/ldi_rounding/dc_starts.py` and two one-off runs (not saved).

**A DC accumulator on the outputs, after r65** (designer, 2026-12-02; Python only, no cell changed). Each output is
summed over N = 2^m periods from data period 64. The estimate (sum + 2^(m−1)) >> m, a 20-bit integer, is then
subtracted from that output from then on. The tone cancels when N·F is a whole number, so the cases put F on the grid
M/2^16 with the 28-bit dithered coefficients (loop and gain dither). KCOEF 51652 is the undithered cell.

These are new options of `models/ldi_resonator/ldi_rsntr3_model.py`, set in its YAML: `grid: [M, m]` (F = M/2^m) and `dc_acc: {m, start}`.
The DC column now always comes from a joint least-squares fit of tone, image and DC at F_meas. All eight cases match
`Struct` (0 mismatches in 2000 products, 0 differences in 3000 periods). DC is in LSB, over about 1,048,576 periods:

| F (periods per cycle) | Accumulator | Estimate (XR, XQ) | DC r65 only | \|DC\| | DC with accumulator | \|DC\| |
|---|---|---|---|---|---|---|
| KCOEF 51652 (63.8) | 2^14 (257.0 cycles) | 0, −1 | +0.12, −0.81 | 0.82 | +0.12, +0.19 | 0.23 |
| 164/65536 (399.6) | 2^16 | 0, +6 | −0.75, +6.65 | 6.69 | −0.73, +0.60 | 0.94 |
| 410/65536 (159.8) | 2^16 | −1, +2 | −0.68, +1.84 | 1.96 | +0.35, −0.16 | 0.39 |
| 3277/65536 (20.0) | 2^16 | 0, −1 | −0.22, −1.28 | 1.30 | −0.22, −0.28 | 0.31 |

- **What remains:**
  - The estimate is an integer, so each output keeps its DC's fraction, up to ±0.5 LSB.
  - At low frequencies the tone also leaks into the estimate: about A·π·dF/sin(πF), where dF is the rounding's
    frequency shift. At 1/400 that is 262144 × π × 7.6·10⁻⁹/0.00786 ≈ 0.8 LSB, whatever N is, because dF is not
    known in advance.
- **The spectrum is otherwise unchanged:** image, SFDR and SNR stay within the start-state spread.
- **Not yet explained:** at 1/400 the amplitude falls by about 1055 LSB (0.4 %) over the run, against +185…−540
  at the other frequencies.
- **Cost per output:** a (20 + m)-bit accumulator, a 20-bit estimate register and a 20-bit subtractor, plus a shared
  m-bit counter. For both outputs with m = 16, roughly 2 × 76 adder and flip-flop bits.
- **Assessment:** r65 alone leaves 0.8–2 LSB at most settings, and the accumulator gains about 1 LSB there. At low
  frequencies, where the DC grows as 1/k, it gains more: 6.7 → 0.9 LSB at 400 periods per cycle.

**Correction word in LDI_RSNTR3, instead of loop dither** (designer, 2026-12-02; Python only, no cell changed). A
fixed-fraction form; the per-period dither the designer asked for is the next paragraph. The
correction word of `docs/designs/signed_coefficient.md` 11 (rejected there for CMPLX_RSNTR1) gives the loop a 28-bit coefficient
K28 = KCOEF·256 + KFRAC in every period, without dither: an extra CSA24_A3 row before CPA1 and before CPA2 adds W(X) to
MLT1's product (X = ~v1) and to MLT2's (X = WS), in O LSB (1/8 Y LSB). The exact extra product is X·KFRAC/2^24 O LSB.
Two forms (option `corr` of `models/ldi_resonator/ldi_rsntr3_model.py`):
- **exact**: W = ⌊X·KFRAC/2^24⌋, the whole extra product (the best any correction word can do);
- **nibble**: W = ⌊X[19:16]·KFRAC/2^8⌋, X[19:16] the signed top nibble (−8…7): KFRAC gated by four X bits, a short
  word; it differs from exact by at most 1 O LSB (0 at KFRAC = 128, where both are ⌊X/2^17⌋).

Cost: 2 × 24 full adders (two CSA24_A3) and one full-adder delay in the loop's critical path (section 3.7: R1 → MLT1
→ ADD1 → CPA1 → MLT2 → ADD2 → CPA2, 670.1 ps), plus the W gating. Every case has r65, gain dither (MLT3) and the loop
table undithered (KCOEF only). No cell holds W, so the loop has no `Struct` check; KM_CS_MULT3's product formula
matched `Struct` in 2,000 products per case (0 mismatches), and with KFRAC = 0 the `corr` model is bit-identical to
`none_r65` over 20,000 periods. Reference cases (loop dither by KM_COEFF_GEN7, same K28): `half_gain_r65`, `f160_r65`,
`f20_r65`.

Five start states (those of `models/ldi_resonator/studies/ldi_dither/starts.py`), 262,144 samples each, `models/ldi_resonator/studies/ldi_correction/starts.py`
(output `results/ldi_correction/starts.txt`). SFDR: tone over the largest remaining bin, DC and image removed. SNR:
tone power over remainder power. Near-tone: the largest bin within ±64 bins of the tone (dB re 1 LSB; tone 108.4 dB).
Ranges over the five states:

| F (periods per cycle), K28 | Case | SFDR (dB) | SNR (dB) | Near-tone (dB) |
|---|---|---|---|---|
| 51652 + 128/256 (63.8) | half_gain_r65 (dither) | 68.7–83.9 | 67.0–75.0 | 24.1–38.7 |
| | corr_exact_half = corr_nib_half | 71.7–76.4 | 69.1–73.4 | 31.5–34.3 |
| 410/65536 (159.8) | f160_r65 (dither) | 70.2–77.7 | 66.2–72.1 | 30.6–37.7 |
| | corr_exact_f160 | 70.6–83.4 | 67.9–75.7 | 25.0–35.4 |
| | corr_nib_f160 | 71.6–80.2 | 67.2–75.4 | 28.2–36.8 |
| 3277/65536 (20.0) | f20_r65 (dither) | 69.3–82.7 | 67.6–75.8 | 25.7–39.0 |
| | corr_nib_f20 | 73.2–81.3 | 70.6–74.9 | 27.1–35.1 |

- **Close-in spurs, SFDR and SNR: no change** beyond the start-state spread (about 10 dB), as predicted: they are the
  rounding of each update to the Y LSB (the amplitude and phase wander above), which a more exact coefficient does
  not touch. The correction word narrows the spread a little (fewer very good and very bad start states).
- **Far-out spurs: 15–23 dB lower.** The largest bin at least 1,000 bins from the tone (from start (262144, 0)):
  dither +2.2, −5.4, +0.9 dB; correction word −20.5 (exact, 63.8), −13.5 / −16.0 (exact / nibble, 159.8), −21.0
  (nibble, 20.0) dB, i.e. about −106 dBc against −121…−129 dBc. They are dither's discrete lines (the table changes
  in a 4096-period pattern, e.g. a line at F = 1/32 at 63.8 periods per cycle). They lie about 25–35 dB below the
  near-tone skirt, so they do not set SFDR.
- **Frequency:** F_meas − F wanted −1.7·10⁻⁸ (63.8), +0.6·10⁻⁸ / +1.9·10⁻⁸ (159.8, exact / nibble), +1.3·10⁻⁸ (20.0)
  cycles/sample, against dither's −2.0·10⁻⁹, +2.1·10⁻⁹, +0.6·10⁻⁹: W's floor (−0.5 O LSB per product on average)
  shifts F by about 10 KFRAC steps (1 KFRAC step = 1.19·10⁻⁹). A rounding constant in W's row would remove it.
- **DC** +0.75, −1.45 LSB at 63.8 (dither +0.15, −0.85): the same floor bias; r65 was tuned without W.
- **Assessment:** for the LDI resonator the correction word buys only lower far-out spurs (about 20 dB, at −106 dBc
  with dither already); it does not improve the close-in spurs that limit SFDR and SNR, and the loop never decays
  (determinant 1). Dither does the same job at no cost in the loop. Spectra: `results/ldi_correction/*.png`
  (reference `results/ldi_rounding/half_gain_r65.png`), numbers `results/ldi_correction/report.md`.

**Per-period dither in LDI_RSNTR3** (designer, 2026-12-02; Python only, no cell changed). This is the scheme the
correction word of `docs/designs/signed_coefficient.md` 11 implements (the paragraph above simulated a fixed W instead). An 8-bit
accumulator steps at the clock rate, ACC ← ACC + KFRAC mod 256; its carry DCI (1 in KFRAC of every 256 periods) makes
both loop products of that period use KCOEF + DCI. Since (KCOEF + 1)·X/2^16 − KCOEF·X/2^16 = X/2^16 O LSB, the extra
product is ⌊X/2^16⌋ = X[19:16] (signed), so the hardware adds W = DCI·X[19:16] in an extra CSA24_A3 row: the rejected
"W = CO_c·X[19:16]". Option `pdither` of `models/ldi_resonator/ldi_rsntr3_model.py`, two forms:
- **table**: the product from a KCOEF + 1 table (KM_COEFF_GEN6 of KCOEF + 1) when DCI = 1, the ideal form;
- **word**: the KCOEF product plus DCI·X[19:16] (the hardware form). It differs from table by 0…+2 O LSB (mean +0.45;
  20,000 random X): the table's own per-nibble truncation.

Every case: r65, MLT3 gain dither as before (16-period refill), loop table KCOEF only. With KFRAC = 0 both forms are
bit-identical to `none_r65` (5,000 periods); DCI = 1 in exactly 128 of 256 periods for KFRAC = 128. No cell, so no
`Struct` check of the loop; KM_CS_MULT3's product formula matched `Struct` (2,000 products per case, 0 mismatches).
Five start states as above (`results/ldi_correction/pd_starts.txt`), ranges; far-out = largest bin at least 1,000 bins
from the tone, from start (262144, 0) (tone 108.4 dB); reference = 16-period refill dither (KM_COEFF_GEN7):

| Periods per cycle, K28 | Case | SFDR (dB) | SNR (dB) | Near-tone (dB) | Far-out max (dB) |
|---|---|---|---|---|---|
| 63.8, 51652 + 128/256 | half_gain_r65 (refill dither) | 68.7–83.9 | 67.0–75.0 | 24.1–38.7 | +2.2 |
| | pd_table_half | 71.1–82.0 | 69.4–74.6 | 24.0–37.2 | −21.5 |
| | pd_word_half | 63.1–81.3 | 62.7–75.1 | 26.6–45.3 | −19.4 |
| 159.8, F = 410/65536 | f160_r65 (refill dither) | 70.2–77.7 | 66.2–72.1 | 30.6–37.7 | −5.4 |
| | pd_table_f160 | 70.2–83.6 | 66.9–76.5 | 24.8–35.9 | −22.6 |
| | pd_word_f160 | 73.3–81.7 | 70.5–75.0 | 24.3–35.0 | −13.5 |
| 20.0, F = 3277/65536 | f20_r65 (refill dither) | 69.3–82.7 | 67.6–75.8 | 25.7–39.0 | +0.9 |
| | pd_table_f20 | 74.1–83.2 | 69.6–75.2 | 25.2–34.2 | −19.8 |
| | pd_word_f20 | 70.1–78.7 | 66.3–73.3 | 29.7–37.9 | −21.1 |

- **Close-in spurs, SFDR and SNR: no change beyond the start-state spread** (about 10 dB), for either form at all
  three frequencies, as with refill dither. The skirt is the rounding of each update to the Y LSB, which no form of
  coefficient dither touches (the same finding as for CMPLX_RSNTR2 in `docs/designs/signed_coefficient.md` 11).
- **Far-out discrete lines: 15–24 dB lower** than refill dither (whose 16-period table pattern gives lines up to
  +2 dB, about −106 dBc); per-period dither leaves about −20 dB (−128 dBc). At KFRAC = 128, DCI alternates every
  period, which puts a line pair near F = 0.5 (visible in `pd_word_half.png`, about −24 dB).
- **Frequency** (F_meas − F wanted): table −1.6·10⁻⁹, +1.7·10⁻⁹, +0.4·10⁻⁹; word −5.0·10⁻⁹, −0.6·10⁻⁹, −0.9·10⁻⁹
  cycles/sample: the same accuracy as refill dither (±4·10⁻⁹).
- **DC**: as refill dither, but word +0.44, −1.13 at 63.8 (refill +0.15, −0.85), from W's floor.
- **Assessment** (revised after the designer's review and the float reference below): per-period dither works on the
  discrete far-out lines, about 20 dB lower (the largest line +2 dB → about −20 dB), which is what the full-band plots
  show (`pd_word_half.png` against `results/ldi_rounding/half_gain_r65.png`). By power it changes little: 97–99.5 % of
  the remainder lies within ±64 bins of the tone, and beyond ±1,000 bins it is only 0.5–4.6 dB lower. Its cost: the
  correction row (2 × 24 full adders, one full-adder delay in the 670.1 ps loop path) and an 8-bit accumulator at the
  clock rate.

**Float reference: what an ideal LDI loop would leave** (designer, 2026-12-02; Python only). The designer asked
for a floating-point comparison. `models/ldi_resonator/ldi_reference_float.py` runs the LDI loop in IEEE double precision
(float64) with the case's 28-bit coefficient k = K28/2^27, c = √(1 − k²/4): w′ = w − k·v1, v1′ = v1 + k·w′, XR = (w +
w′)/2, XQ = c·v1 (one period behind, as in the cell), from (262144, 0), 262,144 samples. Two records per case:
**float** (nothing rounded) and **floatq** (the loop in float, only XR and XQ rounded to the nearest integer: the best a
20-bit-output resonator can do). `models/ldi_resonator/studies/ldi_correction/power_breakdown.py` then removes the fitted tone and sums the
remainder's FFT power (LSB², DC and image bins removed); output `results/ldi_correction/power_breakdown.md`:

| Case (start (262144, 0)) | Remainder total (dB) | Within ±4 bins | Within ±64 bins | Beyond ±1,000 bins (dB) | SFDR (dB) | SNR (dB) |
|---|---|---|---|---|---|---|
| 63.8 periods per cycle: float | −45.1 | 86.7 % | 99.1 % | −77.3 | 158.0 | 153.4 |
| floatq | −7.8 | 0.0 % | 0.1 % | −7.8 | 155.7 | 116.2 |
| integer, refill dither (half_gain_r65) | 35.3 | 74.8 % | 98.7 % | 8.0 | 78.8 | 73.1 |
| integer, per-period table (pd_table_half) | 33.8 | 72.7 % | 98.4 % | 4.2 | 79.7 | 74.6 |
| integer, per-period word (pd_word_half) | 42.3 | 91.1 % | 99.5 % | 7.5 | 68.2 | 66.1 |
| 159.8: floatq | −7.8 | 0.0 % | 0.1 % | −7.8 | 154.8 | 116.2 |
| integer, refill / table / word | 36.3 / 31.9 / 33.9 | 76 / 60 / 72 % | 98.4 / 97.7 / 98.0 % | 8.7 / 4.5 / 5.4 | | |
| 20.0: floatq | −7.8 | 0.0 % | 0.1 % | −7.8 | 155.2 | 116.2 |
| integer, refill / table / word | 32.6 / 38.8 / 35.1 | 63 / 86 / 77 % | 97.4 / 99.2 / 98.7 % | 9.2 / 6.3 / 4.4 | | |

- **floatq is output quantization alone:** total 10·log10(2 × 1/12) = −7.78 dB (two outputs, each rounded with error
  variance 1/12 LSB²), white (0.1 % within ±64 bins), largest bin −47 dB, no lines
  (`results/ldi_correction/half_gain_r65_floatq.png`). float's remainder (−45 dB) is the tone fit's own numerical limit.
- **Every integer loop is 40–50 dB above floatq in total power, and 12–17 dB above it beyond ±1,000 bins.** The cause
  is the rounding of the loop state (v1, w) to the 20-bit LSB every period: unlike the output rounding, each error is
  fed back and accumulates as slow amplitude and phase wander. Neither dither changes it; per-period dither removes
  the tall far-out lines but not the raised floor.
- **Next (proposed, not run):** keep fraction bits below the output LSB in the loop registers (w, v1 with 4 or 8
  extra bits, outputs still 20 bits); expected roughly 6 dB less loop noise per extra bit (an estimate). Run for
  a 24-bit loop in the next paragraph.

**24-bit loop: every add, subtract and multiply in 24-bit two's complement** (designer, 2026-12-02; Python only, no
cell changed). Command: `vy models/ldi_resonator/ldi_reference_float.py --fx 4 half_gain_r65 f160_r65 f20_r65 p64 p160`.
What is simulated, per period, from (v1, w) = (262144·16, 0):
1. v1, w are 24-bit two's-complement integers: the 20-bit output word followed by 4 bits below the output LSB
   (1 unit = 1/16 output LSB).
2. The coefficient is 24 bits: k = K24/2^23.
3. w′ = w − round(k·v1), then v1′ = v1 + round(k·w′): each product exact, then rounded to the nearest unit
   (floor(p + 0.5)); each sum wrapped to 24 bits (no wrap occurred).
4. Outside the loop, float64: XR = (w + w′)/2/16, XQ = c·v1/16, c = √(1 − k²/4); then XR, XQ rounded to integers.

Labels: **fx24f4** = this loop (24 bits, 4 bits below the output LSB); a trailing **q** = XR, XQ rounded to integers.
Cases and K24: half_gain_r65, f160_r65, f20_r65 are the cases of `models/ldi_resonator/ldi_rsntr3_model.yaml`, with K24 = round(K28/16),
K28 = KCOEF·256 + KFRAC; **pP** (p64, p160) = K24 = round(2·sin(π/P)·2^23), the 24-bit coefficient nearest to exactly
P periods per cycle, recorded over a whole number of P-sample periods (designer: easier FFTs).

| Case | K24 | Periods per cycle, 1/F (F = asin(k/2)/π) | Samples | Remainder total (dB) | Within ±4 bins | Beyond ±1,000 bins (dB) | SFDR (dB) | SNR (dB) |
|---|---|---|---|---|---|---|---|---|
| half_gain_r65 | 826,440 | 63.750361 | 262,144 | 9.5 | 74.8 % | −7.6 | 104.7 | 98.9 |
| f160_r65 | 329,720 | 159.844065 | 262,144 | 15.7 | 90.0 % | −7.5 | 95.2 | 92.6 |
| f20_r65 | 2,624,694 | 19.998777 | 262,144 | 15.1 | 82.7 % | −7.3 | 96.6 | 93.3 |
| p64 | 823,219 | 63.999998 | 262,080 (4,095 periods) | −8.4 | 0.0 % | −8.9 | 126.6 | 116.7 |
| p160 | 329,399 | 159.999854 | 262,080 (1,638 periods) | 12.2 | 84.8 % | −7.5 | 98.8 | 96.2 |

Records fx24f4q (outputs rounded), one start state each; remainder = power left after the fitted tone (108.37 dB) is
removed, dB re 1 LSB², DC and image bins removed (columns as in the float table above).
- Beyond ±1,000 bins every case is at the floatq floor (−7.8 dB, the outputs' own rounding): far from the tone only
  the output quantization is left.
- Near the tone the loop's rounding still dominates (75–90 % of the remainder within ±4 bins), 17–24 dB above floatq,
  except p64, whose remainder (−8.4 dB) is a set of discrete lines.
- **p64 has discrete spurs because its loop state repeats** (checked 2026-12-02 with an independent integer-only
  simulation, rounding as (K24·x + 2^22) >> 23, which matches both records to within 5·10⁻¹⁰, the file's 9 decimals):
  the 24-bit state (v1, w) returns exactly to its start value (262144·16, 0) after 448 periods (7 cycles of 64), so the
  output, rounding errors included, repeats every 448 samples and all the noise lies in lines at multiples of 1/448
  cycles per sample. p160's state does not repeat within 20,000,000 periods, so its noise is spread over all bins.
  Whether the state repeats depends on the start state as well as K24: with K24 = 823,219 the starts (in output LSB)
  (262000, 120) repeat after 128 periods and (200000, 0) after 704; (261000, 5000) and (250000, −7000) do not repeat
  within 3,000,000 periods.
- **The figure of merit is the largest spur near the frequency of interest, not the total noise power** (designer,
  2026-12-02). A measurement that observes for a finite time T resolves about 1/T (Δf·Δt ≳ 1), so every spur within that
  band of a tone is inseparable from it, and the tone's amplitude and phase errors are set by the spurs in its region.
  Both records with N = 262,080 samples, fitted tone removed, power per bin |FFT/N|² in dB re 1 LSB²:
  - Far from the tone (beyond ±2,561 bins) the total power is nearly equal, p64 0.129 LSB², p160 0.167 LSB², but in p64
    the largest 100 bins hold 92 % of it (largest −19.8 dB), while p160's largest bin is −49.6 dB (median −63.6 dB).
  - Within ±0.005 cycles per sample of 0.2, the largest bin is −19.8 dB in p64 (at 91/448 = 0.203125, 0.10 LSB
    amplitude) and −52.5 dB in p160 (0.0024 LSB): p64 is 32.7 dB worse for a tone in that region. Its spurs are 1/448 =
    0.0022 cycles per sample apart, so any observation shorter than about 448 samples has one within its band wherever
    the tone lies.
  - So a loop whose state repeats (p64) is the bad case, although its total noise is no higher; a non-repeating loop
    (p160) spreads the same power evenly.
- Against the 20-bit cell (refill dither, 32.6–36.3 dB, table above) the 24-bit loop is 17–27 dB lower.
- Plots (outputs rounded): `results/ldi_correction/half_gain_r65_fx24f4q.png`, `f160_r65_fx24f4q.png`,
  `f20_r65_fx24f4q.png`, `p64_fx24f4q.png`, `p160_fx24f4q.png`; p64 and p160 rerun with `--n 262080`, the same FFT
  length N for both.

**24-bit arithmetic everywhere, truncation only** (designer, 2026-12-03; Python only, no cell changed). Why: LDI_RSNTR1,
2 and 3 load R1 and R2 (KM_REGS20) from `VS[22:3]` and `WS[22:3]`, dropping the 3 bits below the output unit every
period; no reason for that choice is recorded (it was not checked when the cells were generated). The paragraph above
changed three things at once (24-bit state, 24-bit coefficient, rounding to nearest); rounding has no hardware here
once the registers load the whole sum (the only bits dropped are inside the multiplier, which cannot add a half), so
this run uses truncation everywhere, as the cell does. Command: `vy models/ldi_resonator/ldi_reference_bbit.py p64 p160
half_gain_r65 f160_r65 f20_r65` (about 25 s; records `out/ldi_allwidth/<case>_B<B>_X.txt`, not in git; no plots).
What is simulated, per period, every value an integer in B-bit two's complement, in units of 2^−F output unit,
F = B − 20 (an output unit = one step of the 20-bit outputs XR[19:0], XQ[19:0]):
1. w′ = w − ⌊K·v1/2^(B−1)⌋, v1′ = v1 + ⌊K·w′/2^(B−1)⌋ (k = K/2^(B−1), K a B-bit coefficient); R1, R2 load the whole
   B-bit sum; every sum wrapped to B bits (no wrap occurred).
2. XR = ⌊⌊(w + w′)/2⌋/2^F⌋, XQ = ⌊⌊C·v1/2^(B−1)⌋/2^F⌋, C = round(√(1 − k²/4)·2^(B−1)), one period behind as in the cell.
3. ⌊ ⌋ = floor: truncation, the bits below dropped. Start (v1, w) = (262144, 0) output units; 262,080 samples after
   2 skipped.

Labels: **B = 20** = every value 20 bits, F = 0: the current cell's arithmetic without KM_CS_MULT3's extra truncation
e = 0…3 (3.7, TST_LDI_RSNTR1 row), so close to the cell but not bit-identical; **B = 24** = every value 24 bits,
F = 4 (the registers hold 4 bits below the output unit). Cases as in the paragraph above: pP has K = round(2·sin(π/P)·
2^(B−1)); half_gain_r65, f160_r65, f20_r65 have K = round(K28/2^(28−B)), K28 from `models/ldi_resonator/ldi_rsntr3_model.yaml`. Measures,
from the FFT of XR + jXQ after the fitted tone (108.37 dB = 20·log10(262144)) is removed, DC and image bins removed,
power per bin |FFT/N|² in dB re 1 output unit², N = 262,080: **largest spur** = the largest bin (the figure of merit;
in every row it lies within ±0.005 cycles per sample, ±1,310 bins, of the tone); **SFDR** = tone − largest spur;
**remainder** = the sum of all bins.

| Case (periods per cycle) | K, B = 20 / B = 24 | Largest spur (dB), B = 20 / 24 | Lower by (dB) | SFDR (dB), B = 20 / 24 | Remainder (dB), B = 20 / 24 |
|---|---|---|---|---|---|
| p64 (64.0) | 51,451 / 823,219 | 35.2 / 10.8 | 24.4 | 73.2 / 97.5 | 38.3 / 14.6 |
| p160 (160.0) | 20,587 / 329,399 | 31.4 / 4.3 | 27.1 | 77.0 / 104.1 | 36.4 / 10.9 |
| half_gain_r65 (63.75) | 51,652 / 826,440 | 28.6 / 3.3 | 25.3 | 79.8 / 105.0 | 34.4 / 9.9 |
| f160_r65 (159.84) | 20,608 / 329,720 | 29.3 / 7.2 | 22.1 | 79.1 / 101.1 | 36.4 / 11.8 |
| f20_r65 (20.0) | 164,043 / 2,624,694 | 32.7 / 10.6 | 22.1 | 75.7 / 97.7 | 36.1 / 14.0 |

- **The truncation to 20 bits costs 22–27 dB in the largest spur** (SFDR 73–80 dB → 97–105 dB). The 24-bit
  arithmetic with truncation keeps the 24-bit loop's gain found above with rounding.
- p64's very low remainder in the paragraph above (−8.4 dB, its state repeating every 448 periods) is not seen with
  truncation (14.6 dB); whether its truncated state repeats was not checked.
- A cell with it would be a new cell (section 1): R1, R2 as KM_REGS24, a multiplier with a 24-bit SIG input (one more
  nibble row than KM_CS_MULT3) and a 24-bit coefficient table; not designed.

**LDI_RSNTR4's datapath: 24-bit loop with the existing coefficient table** (designer, 2026-12-03; Python only, no cell
yet; plan `~/.claude/plans/when-just-working-on-merry-cerf-of-d256ab73-cba7-4719-ac88-64bfbe495d6e.md`). Script
`models/ldi_resonator/ldi_rsntr4_model.py` (settings and texts `ldi_rsntr4_model.yaml`; outputs `out/ldi_v1/`). Bit-exact integer models,
KM_CS_MULT3's product as `models/ldi_resonator/ldi_rsntr3_model.py` `Model.prod`; its 20-bit model of LDI_RSNTR3 equals `Struct` of
`SIMLIB/dsp/cmplx/ldi_rsntr3.yml` (KCOEF 51451) in 3,000 periods, 0 differences. Figure of merit: the largest spur as in
the paragraph above (outputs truncated to 20 bits; the 24-bit outputs gave the same within 0.01 dB in every run).
Success criterion (designer): largest spur at most 6 dB above B = 24. Variants, in the order run:
1. **V1** (`vy models/ldi_resonator/ldi_rsntr4_model.py`): R1, R2 KM_REGS24 load VS[23:0], WS[23:0] (3 bits below the output
   unit), KM_CS_MULT3 and KM_COEFF_GEN6 unchanged, SIG = state[22:3], KCOEF = round(k·2^19): largest spur 18.0–32.0 dB,
   11.7–21.2 dB above B = 24 in the five cases: fails.
2. **Cause** (`--diag`, one change at a time from V1, floor products where no cell exists): floor products −6.5 dB,
   24-bit SIG −7.4 dB, 24-bit coefficient −1.8 dB (means over the five cases); all three together still 10.9–14.4 dB
   above B = 24 in two cases: the state's 3 fraction bits against B = 24's 4.
3. **V1F4** (`--f4`): 4 fraction bits, KCOEF = round(k·2^20): k > 0 needs no sign bit, and k < 0.5 keeps COEFF[19] = 0
   for KM_COEFF_GEN6 (which sign-extends COEFF) and 15·K < 2^23 for its 24-bit entries; SIG = state[23:4]; C at 2^19,
   XQ doubled. Largest spur 11.4–25.1 dB: passes only f160_r65 (+4.2 dB); the rest +9.7…+14.3 dB: fails.
4. **V2F4** (`--f4 --wide`): V1F4 with an ideal 24-bit-SIG multiplier, one floor at the end, P = ⌊K4·V/2^20⌋,
   XQ = ⌊C·V/2^19⌋: 4.4–8.5 dB, −5.1…+4.2 dB against B = 24: passes all five; SFDR 99.9–104.0 dB.
5. **The multiplier** (`--mult`, function `mult24`): KM_CS_MULT3 with a sixth nibble row; row i (nibble i of the 24-bit
   SIG) = ⌊D[nibble]·2^(g + 4i − 20)⌋, D[j] = j·K4 from KM_COEFF_GEN6, top row SIG[22:20] minus D[8] when SIG[23] = 1;
   **every carry-save adder inside it W = 24 + g bits** (designer); the parent's CSA and CPA also W bits, adding the
   state at scale 2^g; register = CPA[23+g:g]; XQ = CPA3[22+g:g−1]. g = 1…6 on the five cases: mean largest spur 14.5,
   11.1, 7.9, 7.5, 4.6, 7.0 dB (V2F4 6.4, B = 24 7.2); single cases move ±4 dB non-monotonically with g (each g is a
   different orbit), so five cases cannot rank g = 3…6.
6. **g = 4 at 20 frequencies** (`--sweep`; P = 16·25^(i/19), i = 0…19, K4 = round(2 sin(π/P)·2^20) against
   K24 = round(2 sin(π/P)·2^23)): largest spur minus B = 24 mean +1.3 dB, worst +8.5 dB (P = 400), 15 of 20 within
   6 dB; remainder mean +1.2 dB. B = 24's own largest spur ranges 1.75–15.96 dB over these frequencies, and g = 4 is
   better at 9 of 20: per-frequency differences are mostly orbit luck; the mean is the comparison.

**Chosen** (designer, 2026-12-03): **g = 4, 28-bit carry-save adders**, accepted on the mean (+1.3 dB against B = 24).
LDI_RSNTR4 = R1, R2 24-bit (4 bits below the output unit), KCOEF = round(k·2^20) (needs 0 < k < 0.5, i.e. more than
6 periods per cycle), KM_COEFF_GEN6 tables unchanged, a new 24-bit-SIG multiplier with 28-bit carry-save adders, the
parent's adders 28 bits, outputs O0_, O1_, XR, XQ 24-bit (designer). No CSA wider than 24 bits exists in std28_lib (only
CLA32): the 28-bit cells are new.

**Built** (2026-12-03): the cell LDI_RSNTR4 and its bench TST_LDI_RSNTR4, 0 mismatches; 3.7, row TST_LDI_RSNTR4.
