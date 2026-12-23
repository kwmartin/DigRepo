# Signed coefficient C in the lookup-table multiplier

Status and findings of the 2026-11-27 session on multiplying by a negative or signed coefficient.
The questions came in this order: a negative fixed coefficient, then a programmable one, then signed C
in KM_COEFF_MULT4, then a cheaper carry-save chain. Everything marked **verified** was checked by
a script in this repo (section 9); nothing here has been checked against a schematic or netlist
simulation.

## 1. Names used throughout

- **C**: the coefficient. **SIG** (written S in `docs/designs/lut_multiplier.md` sections 3–5): the
  signal. Both are 20-bit two's-complement numbers in the final design. SIG[19] is SIG's sign bit,
  weight −2^19.
- **Nibble**: a 4-bit field of SIG: SIG[3:0], SIG[7:4], SIG[11:8], SIG[15:12]. The top field used
  as a table index is the 3-bit SIG[18:16]. SIG[19] is handled separately (split mode, section 3.4 of
  `docs/designs/lut_multiplier.md`).
- **Table / LUT**: the 16 entries D0…D15, Dk = k·C, built by KM_COEFF_GEN.
- **M0…M4**: the five multiplexers (KM_COEFF_MUX2). Each selects one table entry, using a nibble
  (or SIG[18:16]) as its index.
- **Vj**: the selected entry of Mj after its right shift by 16 − 4j bits (V4 is not shifted).
- **Carry-save pair (S, CY)**: the sum and carry vectors of a carry-save adder (CSA), left unadded.
  CY[0] is always free, because the carry vector is shifted left one column.
- **Sign copies**: the top bit positions that a right shift or a widening leaves empty. For a signed
  value, each must be a wire from the value's sign bit.
- **Fan-out**: the number of adder, mux-data or select inputs that one net drives.
- **CPA**: carry-propagate adder (CLA24, the "generate-propagate" adder).

## Recommended architecture (read first)

The constraints: existing blocks (no Modified-Booth + Wallace tree), signed 20-bit C and SIG, and the
multiplier used four times in a complex multiplication. On that basis, the recommendation is:

**The narrow-to-wide multiplier of sections 7–8, four instances sharing two coefficient tables, with
the four products combined while still in carry-save form, and one CLA24 per output.**

Complex product, with signal a + jb and coefficient c + jd (all 20-bit two's complement):
(a + jb)(c + jd) = (ac − bd) + j(ad + bc).

| Part | Realization | Count |
|---|---|---|
| Coefficient tables | KM_COEFF_GEN with C sign-extended (section 8): table Tc from c, table Td from d. Static: rewritten only when the coefficient changes | 2 × (7 CLA24 + INV24) |
| Mux sets | M0…M4 per multiplier (8/12/16/20/24 bits, M4 8:1). Tc feeds the sets indexed by a (ac) and by b (bc); Td feeds the sets indexed by a (ad) and by b (bd) | 4 × 5 muxes |
| Product chains | CSA16_A3 → CSA20_A3 → CSA24_A3 → CSA24_A2S1E (section 7), stopped at the pair (S3, CY3[23:0]): no CLA24 per product | 4 × 84 FA |
| Real part | CSA24_A2S1(S_ac, CY_ac, S_bd) → CSA24_A2S1(·, ·, CY_bd) → CLA24, CI = 0. Each CSA24_A2S1 subtracts its third input; its +1 goes in its own CY[0] | 2 × 24 FA + CLA24 |
| Imaginary part | CSA24_A3(S_ad, CY_ad, S_bc) → CSA24_A3(·, ·, CY_bc) → CLA24 | 2 × 24 FA + CLA24 |

Path from SIG to the output: mux, 4 product CSA levels, 2 combining CSA levels, one CLA24.

**Verified** (`tools/signed_c/complex_mult.py`, which uses the YAML netlist of section 8 for each
product). The cases were all 625 combinations of a, b, c, d ∈ {±(2^19 − 1), 0, ±1}, plus 20,000 random
quadruples. Measured error against the exact (ac − bd)/2^16 and (ad + bc)/2^16, in O LSBs (1 O LSB =
1/16 Y LSB with Y = O[23:4]; 1/8 Y LSB since fix (a), Y = O[22:3], `docs/records/change_list_2026-11-27.md` 5.1 D1). Derived bounds, not rounded (corrected 2026-11-27; the earlier "−3…+3" and "−7…0" were the
rounded extremes of one test set, and other cases reach −3.93 and +3.93): each product's O − exact lies in
(−4, 0] (O − ⌊C·SIG/2^16⌋ = −3…0, section 8), so

- real (ac − bd, a difference of two products): −4 < error < +4;
- imaginary (ad + bc, a sum of two): −8 < error ≤ 0, or −5 < error ≤ +3 if +3 is added for free: 1 into
  CY[0] of each of the two CSA24_A3 (those slots are unused) and CI = 1 on its CLA24.

No quadrant rotation is needed: `tools/signed_c/quadrants.py` runs each of the 16 combinations of signal
quadrant and coefficient quadrant (as defined in the Swift `CmplxMlt.mult2`) and all stay within these
bounds.

**Input range (decided 2026-11-27):** the coefficient software keeps c and d within ±(2^19 − 1), i.e.
never writes −2^19; the signals a and b use the full 20-bit range. No hardware is needed. With all four
inputs allowed −2^19, the one case a = b = c = d = −2^19 gives ad + bc = 2^39, i.e. O = 2^23, which wraps
to −2^23. That case needs ad = bc = 2^38, so both c = −2^19 and d = −2^19; excluding −2^19 from c and d
alone removes it: then |ad + bc| ≤ 2·2^19·(2^19 − 1), i.e. |IM| ≤ 2^23 − 16 O LSB, and RE never
overflows (its extremes are ±(2^23 − 8)). The overflow cannot be detected from IM[23:22]: the wrapped
−2^23 and the most negative valid IM, −2^23 + 16, both have IM[23:22] = 10; a two-bit test needs a guard
bit, i.e. a 25-bit combining stage (not designed). **Verified** by `tools/signed_c/coef_range.py`.

**Why this over the alternatives:**

- Signed C in the table costs nothing beyond sign-extension wiring. The sign-and-magnitude / NEG
  option (section 3) would add XOR rows and two +1 slots per product.
- Narrow-to-wide chain vs sign extension to 24 bits (section 6): largest timing-path fan-out 9 vs 17,
  84 vs 96 full adders per product, the same 4 levels. CSA16_A3 and CSA20_A3 are new cells, but they
  are only shorter rows of the same full-adder leaf cell as CSA24_A3. If no new cells are wanted, the
  section 6 design uses only the existing CSA24_A3, at the cost of the fan-out and the 12 extra full
  adders per product.
- Combining in carry-save form vs resolving each product first: 2 CLA24 instead of 6 (4 product
  CPAs + 2 combining adders), and only one carry-propagate delay on the path. The 4 combining CSA rows
  are existing cells (CSA24_A2S1, CSA24_A3).
- Two shared tables instead of four: the table bus fan-out doubles, but the bus is static, so it is off
  the timing path.

## 2. Negative fixed coefficient (C known at design time, C > 0, product x·(−C))

- **Inverting C's bits and adding 1 at the CPA carry-in is wrong.** −C = ~C + 1, so
  x·(−C) = x·~C + **x**, not x·~C + 1. The error is x − 1. Example (4 bits): C = 3, x = 5 gives −19,
  not −15.
- **Correct: invert the multiplier x instead** ("approach 1"): x·(−C) = (~x)·C + C. Invert x where it
  enters, multiply by the positive C exactly as for a positive coefficient, and add the constant C.
  **Verified** exhaustively for x of 3, 4, 6 and 8 bits and C of 3, 4 and 6 bits (14,104 cases,
  0 failures), both as one word and as the shift-and-add rows a CSA tree uses
  (`tools/signed_c/neg_coef_invert_x.py`).
- **Ways to add a known constant, cheapest first:**
  1. No constant at all: subtract downstream, y + x·(−C) = y − x·C. A single-row product uses
     CSA24_A2S1 instead of CSA24_A3, with the +1 in the carry's free CY[0].
  2. Merge it into the sign-extension constant. Each signed row has its sign bit inverted and
     contributes −2^t (t = the row's top column). All of these constants plus C form one design-time
     constant K, whose 1 bits are tied (TI_HI) into empty positions of the rows. This costs wiring only.
  3. One-bit slots for leftover bits: each CSA's free CY[0], and the CPA's carry-in (column 0 only).
  4. A constant half-adder row: a half adder where the constant bit is 0 (S = a⊕b, Cy = a·b), and an
     "HA + 1" where it is 1 (S = XNOR, Cy = a + b). It is needed only from the constant's lowest 1 bit
     upward. Cost ≈ 24 HA ≈ 12 FA areas, one HA delay.
  5. A general 4-input CSA (the CSA24_A4 proposal) with C on one input: 2 FA rows ≈ 48 FAs and two FA
     delays. This is the most expensive. Widening S and C to 26 bits is not needed either, because
     two's-complement sums are mod 2^N and intermediate wrap-around is harmless.

## 3. Programmable coefficient (C changes occasionally)

Three options were discussed:

- **Sign and magnitude + NEG bit:** store |C| and a sign bit NEG, written by software. The multiplier
  computes x·|C| unchanged, and the downstream adder applies the sign:
  y + (s ⊕ NEG) + (c ⊕ NEG) + 2·NEG. This costs one XOR row per inverted vector, and the two +1s go in
  CY[0] and the CPA carry-in. It needs a free downstream adder; not pursued further.
- **K register:** keep approach 1 and load the merged constant K from a register rewritten with C;
  its bits go in the same empty slots. Not pursued.
- **Signed two's-complement C directly in the table** (chosen; sections 4–8): the table holds
  negative entries and the adders add signed rows. Nothing extra is needed except the sign extensions.

## 4. Widths with signed C

- C 20-bit two's complement: −2^19 ≤ C ≤ 2^19 − 1. Then 15·C lies in [−7,864,320, 7,864,305], which
  fits **24-bit** two's complement (±8,388,608). The table stays 24 bits. (25 bits would be needed
  only if C kept a full 20-bit magnitude plus a sign, i.e. 21 bits.) **Verified** (every entry exact).
- The table build must use C sign-extended to 24 bits: CX = {4{C[19]}, C}.
- Rows that were zero-extended (C unsigned) must now be sign-extended.

## 5. Serial carry-save accumulator (section 5.2 of docs/designs/lut_multiplier.md, `csacc_mult.py`)

This applies only to the serial design, where the pair (s, c) itself is shifted right by 4 each step.
With signed values, s and c must each be shifted arithmetically (sign copies), and the carry vector
must keep **one extra bit** (25 bits: the carry out of column 23). Otherwise s + c may have wrapped
past 24 bits, and the separate shifts give an error of 2^20. **Verified** on steps 1–4 only (S[15:0]),
200,025 cases: 24-bit carry 28,500 failures, 25-bit carry 0 (`tools/signed_c/serial_cs_carry_width.py`).
Step 5 (top nibble) was *not* run in carry-save form for this serial design.

## 6. KM_COEFF_MULT4 (parallel) with signed C: sign extension to 24 bits

KM_COEFF_MULT4 (std28_lib `km_lib/sch/KM_COEFF_MULT4.sch`, `docs/designs/lut_multiplier.md` section 8.1)
is the parallel radix-16 multiplier, split mode, cut 16. It never shifts a carry-save pair; it shifts
the four mux outputs V0…V3. Today their emptied top bits are tied to 0. With signed C, they must be
copies of the entry's sign bit D[i][23]:

| Addend | Shift | Data bits | Sign copies | Sign-net fan-out |
|---|---|---|---|---|
| V4 | 0 | 24 | 0 | 1 |
| V3 | 4 | 20 | 4 | 5 |
| V2 | 8 | 16 | 8 | 9 |
| V1 | 12 | 12 | 12 | 13 |
| V0 | 16 | 8 | 16 | 17 |

That is 40 extra wires and no gates. The muxes, the CSA chain (CSA24_A3 × 3: V4+V3+V2, +V1, +V0), CSA24_A2S1E
(subtracts SIG[19]·8C) and CLA24 are unchanged. **Verified** with all five steps including the top
nibble, 200,049 cases (all pairs of {−2^19, 2^19−1, −3, −1, 0, 1, 3} plus 200,000 random), against
⌊C·SIG/2^16⌋ with the documented error −3…0 LSB: zero fill 99,521 failures, sign copies 0
(`tools/signed_c/par_sign_fill.py`). Buffers: the V0 and V1 sign nets (17 and 13 loads) are the likely
candidates; this depends on the KM_COEFF_MUX2 output drive and has not been simulated.

## 7. Proposed: narrow-to-wide carry-save chain (the designer's idea)

The chain is reversed so that each stage is only as wide as its widest input, and partial sums are
sign-extended a few bits at a time:

| Stage | Width | Inputs (sign copies) | Outputs |
|---|---|---|---|
| CSA0, new CSA16_A3 | 16 | {8{M0[7]}, M0}, {4{M1[11]}, M1}, M2 | S0[15:0], CY0[16:0] |
| CSA1, new CSA20_A3 | 20 | {4{S0[15]}, S0}, {3{CY0[16]}, CY0}, M3 | S1[19:0], CY1[20:0] |
| CSA2, CSA24_A3 | 24 | {4{S1[19]}, S1}, {3{CY1[20]}, CY1}, M4 | S2, CY2[23:0] |
| CSA3, CSA24_A2S1E | 24 | S2, CY2[23:0], D8, ENBL = SIG[19] | S3, CY3[23:0] |
| CPA, CLA24 | 24 | S3, CY3[23:0], CI = 0 | O; Y = O[23:4] |

**Rule:** a stage of width w keeps its carry out, so its carry vector has w + 1 bits. The next stage
sign-extends the sum vector from bit w − 1 and the carry vector from bit w. Extending both is then
exact. **Verified**, 200,049 cases: carry out kept 0 failures, carry out dropped 3,464
(`tools/signed_c/grow_chain.py`, `grow_chain_nocout.py`).

| | Sign extension to 24 bits (section 6) | Narrow-to-wide chain |
|---|---|---|
| Largest timing-path fan-out | 17 | 9 (M0[7]) |
| Sign-copy wires | 40 | 26 |
| Full adders | 96 | 84 (16 + 20 + 24 + 24) |
| Adder levels in series | 4 | 4 |

Lowering M0[7] from 9 to 5 would need V0 + V1 added first in a 12-bit half-adder row. That costs 12
HAs and was judged not worth it.

## 8. The exact architecture: `arch/km_coeff_mult4_signed.yml`

The narrow-to-wide design written as a netlist. It has 30 blocks in evaluation order, each with a
cell, width, adder level, inputs as exact bit expressions (Verilog notation: `{a, b}` MSB first,
`N{x}` copies, `N'b0` constants; `${k}` is the mux input number), outputs and a note. It also has
the definitions of the 6 cells (WIRE, INV, CLA, MUX, CSA_A3, CSA_A2S1E), bit by bit.

- **Table (KM_COEFF_GEN):** CX = {4{C[19]}, C}; D0 = 0; D1, D2, D4, D8 and D16 are shifts of CX (D16
  only for 15C); N1 = INV(D1). Level 1: D3 = D2 + D1, D5 = D4 + D1, D7 = D8 + N1 + 1, D9 = D8 + D1,
  D15 = D16 + N1 + 1. Level 2: D11 = D8 + D3, D13 = D12 + D1. D6, D10, D12 and D14 are shifts. That
  is 7 CLA24 + 1 INV24, the scheme of `mkLUT` in `lut_mult.py`.
- **Muxes:** each reads only the entry bits it uses: M0 = D[SIG[3:0]][23:16] (8 b), M1 =
  D[SIG[7:4]][23:12] (12 b), M2 = D[SIG[11:8]][23:8] (16 b), M3 = D[SIG[15:12]][23:4] (20 b),
  M4 = D[SIG[18:16]] (24 b, 8:1 using D0…D7).
- **Chain:** as in section 7.

`tools/km_signed_arch.py` reads the YAML file, checks every pin width against its cell, simulates it
bit by bit on 200,042 cases (the 200,049 above less the 7 with C = −2^19, outside the coefficient range) (Dk = k·C exactly; O error −3…0; Y = ⌊C·SIG/2^20⌋ − (0…1)), computes
fan-outs, and generates the HTML block table:

    vy tools/km_signed_arch.py                                  # check
    vy tools/km_signed_arch.py --html docs/designs/km_coeff_mult4_signed.html   # also refill the table

Result: 0 failures. Largest fan-outs: M0[7] 9, M1[11] 5, S0[15] 5, CY0[16] 4, S1[19] 5, CY1[20] 4.
C[19] drives 109 inputs through the table, but the table bus is static (it changes only when C is
written), so it is off the sample-rate timing path.

The page `docs/designs/km_coeff_mult4_signed.html` (a repo copy of the artifact
https://claude.ai/artifact/NkQY1i4XZ6NHpfL5W8mkEr, which is private) holds Figure 1 (sign extension
to 24 bits), Figure 2 (bit-column map of V0…V4), Figure 3 (narrow-to-wide chain) and the generated
table. To republish after a change, publish the file again with the Artifact tool and that URL.

## 9. Scripts (all run with the venv python from the project root)

| Script | Checks | Result |
|---|---|---|
| `tools/signed_c/neg_coef_invert_x.py` | approach 1, x·(−C) = (~x)·C + C | 14,104 cases, 0 failures |
| `tools/signed_c/serial_cs_carry_width.py` | serial carry-save, 24- vs 25-bit carry | 28,500 vs 0 failures |
| `tools/signed_c/par_sign_fill.py` | KM_COEFF_MULT4, zero fill vs sign copies | 99,521 vs 0 failures |
| `tools/signed_c/grow_chain.py`, `grow_chain_nocout.py` | narrow-to-wide chain, carry out kept / dropped | 0 vs 3,464 failures |
| `tools/km_signed_arch.py` | the YAML netlist, bit by bit | 0 failures |
| `tools/km_complex_arch.py` | the complex YAML netlist, bit by bit | 20,625 cases, 0 failures |
| `tools/signed_c/coef_range.py` | complex product, a, b full range, c, d ±(2^19 − 1) | 2,900 cases, 0 wrapped; within −4 < RE err < +4, −8 < IM err ≤ 0 O LSB |
| `tools/signed_c/quadrants.py` | complex product per (signal quadrant, coefficient quadrant), 16 combinations | 0 of 16 outside the bounds: no rotation needed |
| `tools/signed_c/complex_mult.py` | complex product, four products combined in carry-save form | superseded by `tools/km_complex_arch.py`; reports rounded errors (real −3…+3, imag −7…0 on its cases); 1 overflow if −2^19 allowed |

## 10. Not done / open

The list of new cells and the decisions needed before drawing them are in `docs/records/change_list_2026-11-27.md`;
the items below are kept for their history.

1. No schematic exists for the signed design, and nothing has been simulated as a netlist.
2. The existing KM_COEFF_GEN* schematics (std28_lib) have not been read or compared with the table
   scheme of section 8; they assume unsigned C (24-bit unsigned entries).
3. KM_COEFF_MUX2 must change: narrow outputs (8/12/16/20/24 bits) instead of zero-filled 24-bit
   ones, and M4 becomes 8:1.
4. New cells CSA16_A3 and CSA20_A3 are needed, with carry out kept (CO[w]). CSA24_A3 as used must
   not drop the carry out where a later stage needs it (it doesn't here: CY2[24] is unused).
5. Buffer sizing for M0[7] (9 loads) and the other sign nets, and for SIG select fan-out (the mux
   decoders are not modelled: each select bit counts as 1 load per mux).
6. Optional saving: CSA1 B[0] and CSA2 B[0] are always 0 (CY0[0], CY1[0]), so column 0 of those stages
   can be a half adder.
7. Section 8.2 of `docs/designs/lut_multiplier.md` (deferred KM_COEFF_MULT4 improvements) has not been
   reconciled with this design.
8. Done 2026-11-27: the complex multiplier is the netlist `arch/km_complex_mult_signed.yml` (tables TC,
   TD and products AC, BD, AD, BC are INST blocks copied from `arch/km_coeff_mult4_signed.yml`, then
   R0, R1, RCPA and I0, I1, ICPA), checked by `tools/km_complex_arch.py` (block table:
   `docs/designs/km_complex_mult_signed.html`). 20,625 cases, 0 failures; within −4 < RE error < +4 and −8 < IM error ≤ 0 O LSB. c[19] and d[19] each drive 179 inputs (static table bus, off the timing path);
   a[19] and b[19] drive 2 (ENBL of CSA3 in two products). The +3 centring of IM is not in it.
9. Decided 2026-11-27: the coefficient software keeps c and d within ±(2^19 − 1); a and b are
   unrestricted (see "Input range" in the recommendation).

## 11. Coefficient dither (designer's idea and decisions, 2026-11-29)

**Problem.** The resonator CMPLX_RSNTR1 (X ← X·(c + jd)/2^19 each clock period) loses amplitude because c, d are
truncated to 20 bits: at P = 64 clock periods per rotation, c + jd = 521763 + j51389, |c + jd|/2^19 = 0.99999918,
so |X| falls from 262144 by 1417.9 LSB in 6,400 clock periods (`tools/signed_c/rsntr2_run.py`).

**Rejected.** An 8-bit accumulator whose carry out drives CI of the final CLA24 (the designer's first idea) adds a
constant ≤ 1 O LSB = 1/8 Y LSB: it moves the mean, not the gain (one product, C = 314572: mean error of Y
−0.686 → −0.569 Y LSB at best; resonator decay unchanged). A correction word added in an extra CSA24_A3 row per
output (W = CO_c·X[19:16] terms) works (−1.7 LSB in 12,800 clock periods) but costs 2 × 24 full adders and one
full-adder delay: rejected by the designer. A software amplitude loop (reading XR, XQ) is impractical at this
clock rate (designer); an amplitude estimate from zero crossings errs by 700–4300 LSB depending on frequency.
In the LDI resonator LDI_RSNTR3 (which cannot decay) the correction word was simulated on 2026-12-02 (`docs/procedures/flow.md`
3.9, "Correction word in LDI_RSNTR3"): close-in spurs, SFDR and SNR unchanged; only dither's far-out lines fall by
15–23 dB.
The scheme itself, per-period dither (ACC at the clock rate, W = DCI·X[19:16]), was simulated the same day
(`docs/designs/ldi_resonator.md`, "Per-period dither in LDI_RSNTR3"): the same result, close-in unchanged, far-out lines 15–24 dB lower.

**Chosen: dither at table refill (KM_COEFF_GEN7).** The coefficient is 28 bits, c28 = round(c·2^27):
COEFF = c28 >> 8 (20 bits, floor, as now), FRAC = c28 & 255 (8 bits, always ≥ 0, so +1 is right for either sign).
In KM_COEFF_GEN7 (`SIMLIB/dsp/cmplx/km_coeff_gen7.yml`): an 8-bit accumulator (CLA8 + 8 DR_3X2, ACC ← ACC + FRAC
mod 256 on UPD's falling edge, UPD = refill pulse, one clock period in 16); its carry out is held in X1 bit 20
(KM_RG21, net CF[20] = DCI) and drives CLA1.CI, so the rebuilt table is k·(COEFF + DCI). DCI = 1 in exactly FRAC
of every 256 refills. Nothing in the multiplier datapath changes. CMPLX_RSNTR2 (`SIMLIB/dsp/cmplx/cmplx_rsntr2.yml`)
uses two KM_COEFF_GEN7, with RFRAC, QFRAC wired straight in (no input register, designer).

**Checks.** `tools/signed_c/gen7_check.py`: FRAC = 0 equals KM_COEFF_GEN6 in 600 periods; six (COEFF, FRAC) cases,
256 refills each, every table = k·(COEFF + DCI), DCI = 1 in FRAC of 256; PASS. The table at UPD-high holds the
carry of two accumulator steps earlier (a fixed lag). `tools/signed_c/rsntr2_run.py 6400 64 50.3` (Struct,
bench start: INITK period 0, INIT period 17), |X| − 262144 after 800/1600/3200/6400 clock periods:

| P | CMPLX_RSNTR1 (no dither) | CMPLX_RSNTR2 (dither) |
|---|---|---|
| 64 | −170.5 / −327.6 / −689.0 / −1417.9 | −16.1 / −20.1 / −8.5 / +68.6 |
| 50.3 | −409.4 / −832.7 / −1672.6 / −3350.2 | −4.6 / −22.5 / −50.1 / −52.7 |

**What is left (cause found, 2026-11-29).** With the average gain 1, the rounding of Y = O[22:3] each clock period
is no longer forgotten: a random walk of about 0.34·√N LSB after N clock periods (standard deviation 17.8–20.1 LSB
over six start values at N = 3,200, P = 50.3) plus a small frequency-dependent bias (about −0.012 LSB per clock
period at P = 50.3). Neither the dither mechanism (mixed table during the rebuild, 8 vs 16 fraction bits,
refill vs every period: all the same) nor K removes it. Remedy if needed: periodic reload by INIT.

**Step 4 done (2026-11-30).** UPD (driven by KM_DVDR4's output inverter INV4_1X1, input gate width 108 in
`SIMLIB/TechCal/std28/gate_table.yml`) would have clocked the 8 ACC_ DR_3X2 directly, on top of X1's and the
parent's BUF20_1X1 (108 each) and RG0's INIT (24 RG_3X1 resets): load ratio clearly > 4. KM_COEFF_GEN7 therefore
has BUF_U (BUF20_1X1, UPD → UPDB) for the 8 ACC_ clocks; `gen7_check.py` still PASS. KM_RG21's Verilog module was
made from the designer's KM_RG21.sch (`module_index.py refresh`). `tools/arch_bench.py`: KM_COEFF_GEN7 (70
instances, 1,091 pin bits, 0 differences; bench TST_KM_COEFF_GEN7, 1,025 vectors × 17 recorder words, 0
mismatches) and CMPLX_RSNTR2 (6 instances, 1,848 pin bits, 0 differences; bench TST_CMPLX_RSNTR5, 300 periods,
0 mismatches). iVerilog |X| in TST_CMPLX_RSNTR5: 262144 at line 20 → 262129 at line 320 (−15 LSB in 300 clock
periods; without dither −76 LSB, `docs/procedures/flow.md` 3.7).

**Open.** KR = 3, KQ = 7 (rounding constants from carry slots tied high; mean DC offset +8.28/−2.95 →
+0.88/−0.95 LSB) are a separate change in the multiplier, not made. RG0's INIT (24 RG_3X1 resets) is still driven
directly by UPD, as in KM_COEFF_GEN6: likely load ratio > 4, not buffered (designer to decide). The generated
schematics have not been reviewed by the designer. The exploration scripts are session scratch files, not in
the repo; their numbers are quoted here.
