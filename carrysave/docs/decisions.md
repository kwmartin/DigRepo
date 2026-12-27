# Design decisions


This section lists every design choice made in the flow so far, in one table. For each choice it gives the
options considered, the one chosen (or "open" if not yet decided), and the document section or designer decision
where it was made. Check it before reopening a choice.

| Choice | Options | Chosen / default | Where decided |
|---|---|---|---|
| Top nibble of SIG | `split` (SIG[18:16] from the table, −SIG[19]·8C separately) / `signed` (S[19:16] signed) | `split` | `docs/designs/lut_multiplier.md` 3.4–3.5 |
| Serial or parallel | serial LUT (1 CPA per step) / serial carry-save / parallel radix-16 | parallel (KM_COEFF_MULT4) | `docs/designs/lut_multiplier.md` 5 |
| Column cut (parallel) | `cut` = 0…, `comp` on/off | cut 16 | `docs/designs/lut_multiplier.md` 8.1 |
| Signed coefficient | sign-and-magnitude with NEG rows / signed table entries | signed tables | `docs/designs/signed_coefficient.md` 3, recommendation |
| Shifted table entries | zero fill / sign copies | sign copies (zero fill fails) | `docs/designs/signed_coefficient.md` 6 |
| Input XR/4, XQ/4 of the complex third-order filters | zero fill (CMPLX_FLTR3D, 3_COREF) / sign copies (CMPLX_FLTR_CORE3, CORE3F) | sign copies; zero fill is an error for negative inputs (designer, 2026-12-26) | `docs/future_work.md` 10 |
| Product chain | all 24-bit with sign extension / narrow-to-wide 16→20→24→24 | narrow-to-wide (fan-out 9 vs 17, 84 vs 96 FA) | `docs/designs/signed_coefficient.md` 7 |
| Carry out of each narrow stage | keep / drop | keep (dropping fails) | `docs/designs/signed_coefficient.md` 7 |
| Complex combining | resolve each product (6 CLA24) / combine in carry-save form (2 CLA24) | carry-save | `docs/designs/signed_coefficient.md`, recommendation |
| Coefficient tables | 4 (one per product) / 2 shared | 2 shared | `docs/designs/signed_coefficient.md`, recommendation |
| Quadrant rotation (KM_CMPLX_MULT3) | keep / drop | drop (signed inputs make it unnecessary; `quadrants.py`) | designer, 2026-11-27 |
| Coefficient scaling | (a) Q1.19, Y = O[22:3] / (b) 21-bit c, d, 25-bit datapath | (a) | designer, 2026-11-27 (5.1 D1) |
| Input range | all ±(2^19 − 1) / c, d only / 25-bit combining | c, d within ±(2^19 − 1) by the coefficient software | designer, 2026-11-27 |
| IM error centring | none (−8 < e ≤ 0) / +3 in the free slots (−5 < e ≤ +3) | none (not decided) | open |
| Column 0 of CSA1, CSA2 | full adder / half adder (B[0] always 0) | full adder (not decided) | open |
| Cordic rotation after the X0/Y0 tables: X, Y bus width and adder rows | 21-bit buses (sign + 20 fraction bits) with the shifted copies ("rows") kept to 21, 22, 23, 24 or all fraction bits / 23-bit X1, Y1 / 20-bit buses with rows kept to 22 | 21-bit buses, rows kept to 23 fraction bits, table amplitude 1 - 4*2^-20 so that no result reaches +1.0: largest error 2.56 units of 2^-20, largest spur -130.7 dB (20-bit buses: 4.84, -130.3 dB; the 14 butterflies: 7.70, -127.0 dB) | designer, 2026-12-15; numbers from `models/cordic/radix16_model.py` |
| Cordic rotation after the X0/Y0 tables: method | two stages (`dsp/cordic/cordic_r16.yml`) / 14 butterflies (`dsp/cordic/cordic_bf14.yml`) | two stages: at a 1000 ps clock with random phases 7,277 uW against 23,558 uW, 2 clocks of delay against 14; shortest clock period 398 ps against 331 ps (`docs/cordic_evaluation.md`) | designer, 2026-12-16 |
| Cordic outputs X, Y: negation in the other quadrants | `KM_2CMPL20` (invert, then increment) in the last stage / the same in a clock period of its own / the adders of CORDIC_ROT2 form v - 1, then XOR gates invert (-v = ~(v - 1)) / invert only, stage 2 not rounded (constant error of -0.5 x 2^-20) | v - 1, then XOR: exact, no incrementer, shortest clock period unchanged at 398 ps, +1 % power; X, Y signed, 21 bits (`docs/cordic_evaluation.md`, update) | designer, 2026-12-16 |
| Start state of registers without feedback (CORDIC_R16) | INIT tied low (cleared by itself after 3 clocks) / INIT on the control registers only / INIT on all 132 flip-flops | all: known start state in every circuit with memory (15 buffers BUF20_1X1, +37 uW, no effect on speed); rule for all projects in `~/.claude/CLAUDE.md` | designer, 2026-12-16 |
| Sine and cosine generator with 24-bit X, Y: what limits the spectrum, and how stage 2's amplitude growth r*r/2 is corrected | A: 24-bit buses and 24 phase bits, no correction / B: the same and a final butterfly of 2^-10 rad / C: the same and a gain row g*M/2^23 (g = 0, 4, 8, 16 by the size of r) in stage 2's adders / 21-bit buses with 22 phase bits | C: largest spur -138.7 dBc, SNR 127.4 dB (built: -120.4, 114.2; A -130.6, 123.3; B -138.0, 128.0; 22 phase bits only -130.7, 119.9); rotation power +10 % (A +5 %, B +26 % and one clock more); shortest period unchanged. 24-bit buses with the 20-bit phase leave the spur at -120.4 (`docs/cordic_evaluation.md`, "24 bits") | designer, 2026-12-17 |
| Adaptive update of k (LDI_ADAPT1): which correlation | A: x_s*x_e with the average of x_s^2 (the paper) / B: sign(x_s)*x_e with the average of \|x_s\| | B: no multiplication every period; at amplitude 0.05 settles in 863 periods against 4815; about twice the variation of k with noise at the same step size (`models/ldi_resonator/studies/adaptive_k/adaptive_k.txt`) | designer, 2026-12-27 |
| Adaptive update of k (LDI_ADAPT1): widths | see `widths:` in `models/ldi_resonator/ldi_adapt1_model.yaml` (`vy models/ldi_resonator/ldi_adapt1_model.py --widths`) | x_s, x_e top 20 of 24 bits; k 24 fraction bits, 20 to the table; P 12; mun 20, its top 16 in the product; 2 divider steps per update; P follows a growing signal at once. Limits met at amplitude 0.5: 487 periods, 0.0003 %; everything wider: 440 periods, 0.0003 % | designer, 2026-12-27 |
