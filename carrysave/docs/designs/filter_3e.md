# Filter_3E: results of the Python simulation

The third-order filter of `docs/designs/Filter_3E.pdf`, simulated as in `docs/procedures/python_sim.md`.

## Results for Filter_3E (512 cycles, impulse 2**20, width 24)

| | k = 1/4 (shift 2) | k = 1/8 (shift 3) |
|---|---|---|
| DC gain, bit-accurate | +0.011 dB | +0.018 dB |
| DC gain, float | 0.000 dB | 0.000 dB |
| -3 dB frequency (× sample rate) | 0.043 | 0.0215 |
| gain at half the sample rate | -28.5 dB | -41.3 dB |
| bit-accurate tail (settles at) | +3 LSB | +5 LSB |
| largest bit-accurate − float difference | 3.45 LSB | 5.87 LSB |

Halving every coefficient halves the bandwidth. The bit-accurate response settles a few LSBs
above zero because each `>>` rounds toward minus infinity, and that offset is the small DC gain
error.

## FILTER_3F: the coefficients made by multipliers (2026-12-06)

FILTER_3F is FILTER_3E with each k = c/2 made by a multiplier instead of a shift right by 2 (designer, 2026-12-06;
plan `~/.claude/plans/look-at-km-lib-sch-filter-3e-s-golden-platypus-of-ec647548-df5d-4fab-a15f-bcfb385fb6ec.md`).
Cell: SimLib `dsp/filters/filter_3f.yml`, `STD/km_lib/sch/FILTER_3F.sch` (layout alt33 of `docs/sch_review/FILTER_3F/run2/`).

- **One coefficient, four multipliers.** All four k equal c, so each signal is multiplied once: PX = k·X, P1 = k·R1,
  P3 = k·R3, P4 = k·R4 (4 KM_CS_MULT4 sharing one KM_COEFF_GEN6 table, not 7 multipliers). Then
  R1 ← R1 + PX − P3; CF = R2 + P1 − P3, R2 ← CF; R3 ← CF + PX (from CF's carry-save pair); R4 ← R4 + P3 − P4.
- **The shift by 1 is in the multiplier's alignment.** KM_CS_MULT4 gives K·SIG/2^20 at scale 2^4; with COEFF = K = c·2^19
  and SIG = R that is 16·(c/2)·R.
- **D1, generator:** KM_COEFF_GEN6 unchanged, 0 ≤ c < 1. An unsigned copy (zero fill) would save one BUF4_1X1; c ≥ 1
  would make table entries 15·C ≥ 2^23, which KM_CS_MULT4 reads as negative. The 16:1 top-nibble multiplexer would
  need an unsigned SIG (the signal), not an unsigned coefficient, and the filter's signals are signed.
- **D2, multiplier** (`models/filter_3/filter_3f_model.py`, c = 1/2, impulse 2^20, 512 cycles; LSB = 2^-20 of the
  normalized output; plot `results/filter_3f/filter_3f_error.png`):

| | DC gain | largest \|bit-accurate − float\| | at cycle 511 |
|---|---|---|---|
| M3: KM_CS_MULT3, SIG = R[23:4], 24-bit sums | +0.005 dB | 14.39 LSB | 0 LSB |
| **M4: KM_CS_MULT4, SIG = R[23:0], 28-bit sums (chosen)** | −0.006 dB | 4.35 LSB | −1 LSB |
| FILTER_3E (shifts) | +0.011 dB | 3.45 LSB | +3 LSB |

- **Load ratio** (`tools/load_ratio.py`): ADD2C's outputs drove CPA2 and ADD3A (C2C 4.80, S2C[27] 4.06); the CPA2 branch
  is buffered (BUFC[26:0], BUFS2: BUF4_1X1): 2.77, 2.56. The shared table KC peaks at 4.00 (4 multipliers).
- **Checks:** model = Struct, 1,512 periods, 0 differences (`models/filter_3/check_filter_3f.py`); TST_FILTER_3F
  iVerilog 1,005 vectors, 0 mismatches; frequency response `results/filter_3f/impulse.png` (gain at F = 0 −0.0059 dB,
  −3 dB band 0 … 0.0410 cycles per sample).
- **Clock period** (`results/filter_3f/TST_FILTER_3F.md`): passes at 800 ps, fails at 790 ps. The limit is a half-period
  path from the bench input X, which the bench applies at mid-period, through MLTX, ADD1A–C and CPA1 to R1 (416 ps). A
  register-to-register path (e.g. R3 → MLT3 → ADD1B, ADD1C → CPA1 → R1) is not limited this way; not measured separately.
