# A sine and cosine generator from one small table and two rotations: the algorithm of CORDIC4

This document explains, block by block, how CORDIC4 turns a frequency word into the cosine and sine of a growing angle. It covers the
**algorithm** exactly, every formula and every rounding, so that it can become the first of two chapters; the second chapter, on how
each block is built in gates and clocked, is not written yet.

**CORDIC4** is the test bench TST_CORDIC4 (`dsp/cordic/tst_cordic4.yml`) of the cell CORDIC_24 (`dsp/cordic/cordic_24.yml`): the phase
accumulator ACCUM6 followed by CORDIC6, whose rotation is CORDIC_R16B. It is a **DDFS**, a *direct digital frequency synthesizer*: a
circuit that makes a sine wave of a programmable frequency from a clock, with no analog oscillator. Its exact arithmetic is the Python
model `models/cordic/radix16b_model.py` (settings in `models/cordic/radix16b_model.yaml` and `models/cordic/radix16_model.yaml`); the
netlist was compared with this model at all 2^24 phases, 0 differences (`tools/cordic24_check.py --all`, 2026-12-17). Every number below
is filled in by `tools/ddfs_doc.py` from that model and from the gate-level runs of section 16. The model's program, line by line, is explained in `docs/radix16b_model.md`.

**In short (section 16):** a good implementation in 28 nm CMOS at 0.8 V runs at a clock of up to **2.5 GHz**, dissipates **11.5 mW** at a
1 GHz clock (24.7 mW at 2.5 GHz), and has a spurious-free dynamic range of **138.7 dBc**: no unwanted tone in its output comes within
138.7 dB of the wanted one.

Contents

- [1. What goes in, what comes out](#1-what-goes-in-what-comes-out)
- [2. The idea in four sentences](#2-the-idea-in-four-sentences)
- [3. The blocks, in order](#3-the-blocks-in-order)
- [4. Block 1: the phase accumulator](#4-block-1-the-phase-accumulator)
- [5. Block 2: splitting the phase, and why one eighth of the turn is enough](#5-block-2-splitting-the-phase-and-why-one-eighth-of-the-turn-is-enough)
- [6. Block 3: the tables](#6-block-3-the-tables)
- [7. Block 4: the swap](#7-block-4-the-swap)
- [8. Block 5: the angle, from the fine phase to d and r](#8-block-5-the-angle-from-the-fine-phase-to-d-and-r)
- [9. Block 6: stage 1, the coarse rotation](#9-block-6-stage-1-the-coarse-rotation)
- [10. Block 7: stage 2, the fine rotation and its length correction](#10-block-7-stage-2-the-fine-rotation-and-its-length-correction)
- [11. Block 8: the signs](#11-block-8-the-signs)
- [12. Three phases worked through](#12-three-phases-worked-through)
- [13. How accurate it is](#13-how-accurate-it-is)
- [14. Words and symbols](#14-words-and-symbols)
- [15. Where everything is](#15-where-everything-is)
- [16. Specifications, and how they were obtained](#16-specifications-and-how-they-were-obtained)

## 1. What goes in, what comes out

| | Name | Width | Meaning |
|---|---|---|---|
| in | FRQ | 36 bits, unsigned | the frequency word: the output frequency is FRQ/2^36 of the clock frequency |
| in | CLK, INIT | 1 bit each | the clock; INIT = 1 clears every register (the start) |
| out | X | 24 bits, signed | cos of the phase, with 23 bits after the point: the number 2^23 = 8388608 would be 1.0 |
| out | Y | 24 bits, signed | sin of the phase, in the same units |

At every clock the phase moves on by FRQ/2^36 of a turn, so X + jY goes round the unit circle at FRQ/2^36 turns per clock.

All numbers in this document are whole numbers. A coordinate such as X stands for X/2^23; an angle in "units of 2^-21 rad" stands for
that many times 2^-21 radians. Section 14 lists every symbol.

## 2. The idea in four sentences

1. **Symmetry:** the cosine and sine of any angle are, up to an exchange and a sign, the cosine and sine of an angle φ between 0° and
   45°; so only that eighth of the turn has to be computed.
2. **A small table:** that eighth is cut into 16 slices, and a table holds the cosine and sine of the centre of each slice.
3. **Two rotations:** the table's point is rotated by the small angle (at most ±1.406°) between the slice's centre and φ: first by one of 13
   fixed angles chosen so that their sines are multiples of 1/256 (**stage 1**, only shifts and adds), then by the small rest (**stage 2**,
   one multiplication by a 14-bit number).
4. **Back to the whole turn:** the exchange and the signs of sentence 1 are put back, one before the rotations and one after.

## 3. The blocks, in order

![The path from one eighth to the whole turn](figures/cordic_eighths_sfg.png)

*Figure 1. The whole calculation after the table, as a signal-flow graph (`out/figures/cordic_eighths_sfg.pdf`; source
`dsp/cordic/cordic_eighths_sfg.yml`). Circles with "×" multiply a signal by a control input. "stages 1, 2" turns the point by the
fine angle dz; the block "eighth" makes the four control bits from the top three bits of the phase.*

| # | Block | Inputs | Outputs | What it does | Section |
|---|---|---|---|---|---|
| 1 | phase accumulator | FRQ | phase P, 24 bits | adds FRQ at every clock, modulo 2^36; P is its top 24 bits | 4 |
| 2 | phase split | P | s2, s1, s0; slice sl; fine angle; swap, REV, INVX, INVY | cuts P into eighth, slice and fine angle; makes the four control bits | 5 |
| 3 | tables | sl | TX, TY | cosine and sine of the slice's centre | 6 |
| 4 | swap | TX, TY, swap | X0, Y0 | exchanges the two when swap = 1 | 7 |
| 5 | angle | fine angle | d (−6 to 6), r (14 bits) | splits the distance from the slice's centre into a coarse part d and a fine rest r | 8 |
| 6 | stage 1 | X0, Y0, d, REV | X1, Y1 | rotates by the angle whose sine is d/256 | 9 |
| 7 | stage 2 | X1, Y1, r, REV | X2, Y2 | rotates by r·2^-21 rad and takes off the length that this adds | 10 |
| 8 | signs | X2, Y2, INVX, INVY | X, Y | changes the sign of X and of Y where the eighth needs it | 11 |

The running example is **P = 1693607**, which is 1693607/2^24 of a turn = 36.34086°:

| Block | Result for P = 1693607 |
|---|---|
| 2 | eighth 0 (s2 s1 s0 = 000), slice 12, fine angle 120743; swap, REV, INVX, INVY = 0, 0, 0, 0 |
| 3, 4 | X0 = 6858369, Y0 = 4830209 (TX[12], TY[12]: cos, sin of 35.15625°, slightly reduced) |
| 5 | z = 55207 phase steps (1.18461°) from the slice's centre; d = 5 (1.11913°); r = 2397 (0.06549°) |
| 6 | X1 = 6762722, Y1 = 4963242 |
| 7 | X2 = 6757047, Y2 = 4970968 |
| 8 | X = 6757047, Y = 4970968; exact cos, sin × 2^23: 6757072.82, 4970986.94 |

The three angles add up: 35.15625° + 1.11913° + 0.06549° = 36.34087°. Why the results are 26 and 19 units low is in section 6
(the tables are made 32 units small on purpose).

## 4. Block 1: the phase accumulator

| | |
|---|---|
| Input | FRQ, 36 bits |
| Output | P, 24 bits: the phase, where 2^24 = 16777216 is a full turn |
| Transformation | ACC ← (ACC + FRQ) mod 2^36 at every clock; P = ACC >> 12, its top 24 bits |

ACC is a 36-bit register that counts in steps of FRQ and wraps round at 2^36: it is the angle, in units of 1/2^36 of a turn. 36 bits make
the frequency resolution 1/2^36 of the clock (1.46 mHz at 100 MHz). Only the top 24 bits are used for the angle: one phase step is then
360°/2^24 = 0.0000215°, or 2π/2^24 rad.

**Why 24 bits of phase?** Dropping the low 12 bits makes the angle slightly wrong in a pattern that repeats, which shows as unwanted
tones; their size is about −6.02 dB per phase bit kept (`docs/cordic_evaluation.md`, section "24 bits"): −144.5 dBc for 24 bits. With
20 bits it was −120.4 dBc, the limit of the earlier 20-bit generator; with 24 bits it lies below the rest of the errors (section 13).

## 5. Block 2: splitting the phase, and why one eighth of the turn is enough

### 5.1 The three fields of P

| Bits of P | Name | Values | Selects | One unit is |
|---|---|---|---|---|
| 23, 22, 21 | s2, s1, s0: the **eighth** 4·s2 + 2·s1 + s0 | 0 to 7 | which 45° of the turn | 45° (2^21 steps) |
| 20 to 17 | k, the **slice** | 0 to 15 | which of 16 slices of the eighth | 45°/16 = 2.8125° (2^17 = 131072 steps) |
| 16 to 0 | the **fine angle** | 0 to 131071 | where inside the slice | 1 phase step = 0.0000215° |

### 5.2 The symmetry

Write the angle as A = 45°·(eighth) + θ, where θ, from 0° to 45°, is the angle within the eighth. Then cos A and sin A are always
±cos φ or ±sin φ of one angle φ between 0° and 45°:

- φ = θ in the even eighths 0, 2, 4, 6;
- φ = 45° − θ in the odd eighths 1, 3, 5, 7: an odd eighth is the mirror image of the even one before it.

![The 8 eighths](figures/cordic_eighths.png)

*Figure 2. Which eighth needs which exchange and signs (`out/figures/cordic_eighths.pdf`; source `dsp/cordic/cordic_eighths.yml`).
Its check runs the path of section 3 in real numbers at 16 angles in each eighth and gets cos A and sin A to within 10^-9.*

For example, in eighth 2 (90° to 135°): A = 90° + θ, so cos A = −sin θ and sin A = cos θ. The table gives cos φ and sin φ with φ = θ;
exchanging them gives sin θ, cos θ; changing the sign of the first gives −sin θ, cos θ. That is the row "2" of Figure 2.

### 5.3 The five control signals

| Signal | Formula | What it does | Why |
|---|---|---|---|
| sl, the slice read | k xor 15 when s0 = 1, else k | in odd eighths the slices are read backwards: slice k becomes 15 − k | φ = 45° − θ runs backwards when θ runs forwards |
| swap | s0 xor s1 | X0, Y0 = TY, TX instead of TX, TY | cos(90° − φ) = sin φ: the rows of Figure 2 with sin φ in the X column |
| REV | s1 | stages 1 and 2 rotate the other way | see below |
| INVX | s1 xor s2 | X changes sign at the end | the rows with −cos or −sin in the X column |
| INVY | s2 | Y changes sign at the end | the second half of the turn, 180° to 360° |

**Why REV = s1.** The rotations always turn by the fine angle measured *forwards* from the slice's centre (section 8). A point that has
been mirrored once must be turned backwards. There are two mirrors: reading the slice backwards (s0 = 1) and exchanging X and Y
(swap = s0 xor s1); exchanging X and Y is a mirror in the 45° line. Two mirrors cancel. So the point must be turned backwards when
exactly one of the two mirrors happened: s0 xor (s0 xor s1) = s1.

**Why the swap is before the rotation and the signs after it.** The swap must happen before stage 1, because stage 1 treats its two inputs
differently (X1 subtracts, Y1 adds). A change of sign commutes with a rotation (rotating −v gives the negative of rotating v), so it can
go anywhere; at the end it is merged into stage 2's last adder (section 11), where it costs no extra adder.

## 6. Block 3: the tables

| | |
|---|---|
| Input | sl, 0 to 15 |
| Outputs | TX[sl], TY[sl], each 23 bits after the point, never negative |
| Transformation | TX[i] = ⌊cos(c_i)·K·2^23 + ½⌋, TY[i] = ⌊sin(c_i)·K·2^23 + ½⌋, with c_i = (i + ½)·2.8125° the centre of slice i |

K = (1 − 3.515625·2^-23)·(1 − 4·2^-20) makes every entry slightly smaller, for two reasons:

- **3.515625 units of 2^-23:** stage 2 leaves its point between 0.02 and 7.02 units too long (section 10.3); taking the middle, 3.515625,
  off beforehand puts that error equally on both sides of zero.
- **4·2^-20 = 32 units of 2^-23, the "headroom":** with a sign bit and 23 bits after the point the largest number is 8388607, one unit less
  than 1.0. Near 0° the cosine is almost 1.0, and a result a few units too high would not fit and would become −1.0. With the headroom
  the largest result over all phases is 8388576. It makes the output tone weaker by 4 parts in a million and adds no other tone.

| sl | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| centre | 1.40625° | 4.21875° | 7.03125° | 9.84375° | 12.65625° | 15.46875° | 18.28125° | 21.09375° |
| TX | 8386046 | 8365843 | 8325487 | 8265073 | 8184748 | 8084705 | 7965186 | 7826478 |
| TY | 205866 | 617102 | 1026851 | 1434126 | 1837947 | 2237339 | 2631342 | 3019006 |

| sl | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|
| centre | 23.90625° | 26.71875° | 29.53125° | 32.34375° | 35.15625° | 37.96875° | 40.78125° | 43.59375° |
| TX | 7668915 | 7492877 | 7298788 | 7087115 | 6858369 | 6613101 | 6351901 | 6075399 |
| TY | 3399396 | 3771597 | 4134712 | 4487866 | 4830209 | 5160915 | 5479188 | 5784261 |

**Why 16 slices?** The rotations must cover half a slice either way. With 16 slices that is ±1.40625°, which stage 1 covers with
13 fixed angles and stage 2 with a 14-bit r. Fewer slices would need more stage 1 angles or a longer r; more slices, larger tables.

## 7. Block 4: the swap

| | |
|---|---|
| Inputs | TX[sl], TY[sl]; swap |
| Outputs | X0, Y0 |
| Transformation | swap = 0: X0 = TX[sl], Y0 = TY[sl]. swap = 1: X0 = TY[sl], Y0 = TX[sl] |

After the swap the point (X0, Y0) lies at the angle c (the slice's centre) or, when swapped, at 90° − c. Both coordinates are never
negative, so stages 1 and 2 only ever see a point between 0° and 90°.

## 8. Block 5: the angle, from the fine phase to d and r

| | |
|---|---|
| Input | the fine angle, P[16:0], 0 to 131071 |
| Outputs | \|d\| (0 to 6) and its sign; r, 14 bits, two's complement, in units of 2^-21 rad |
| Transformation | z = fine − 65536; d from the top bits of z; r = z converted to radians, minus the angle of d |

### 8.1 The distance from the slice's centre

The slice's centre is at fine = 65536 (half of 131072). So

    z = fine − 65536,      −65536 ≤ z ≤ 65535 phase steps,  i.e. −1.40625° to +1.40623°.

This is the angle by which the point (X0, Y0) has to be turned. Stages 1 and 2 turn it in two parts: a coarse part chosen from a short
list (d) and a fine rest (r).

### 8.2 Choosing d: the sine first

To rotate a point by an angle α one needs sin α and cos α:

    X' = X cos α − Y sin α,      Y' = Y cos α + X sin α.

Normally one starts from α and calculates its sine. **Stage 1 does it the other way round: it chooses the sine, sin α = d/256 with d a whole
number from −6 to 6, and the angle follows, α = arcsin(d/256).** Multiplying by d/256 needs only one or two shifted copies (5Y/256 =
(4Y + Y)/256); a freely chosen angle would have an awkward sine and need a full multiplier.

One step of d is about 1/256 rad = 0.2238°, which is 2^24/(2π·256) = 10430.4 phase steps. d is z/10430.4 rounded to the nearest whole
number, found from the top 7 bits of z only:

    zt = z >> 10                       (−64 to 63; ">>" rounds down)
    m  = zt if zt ≥ 0, else ~zt = −zt − 1   (0 to 63, the size of zt)
    |d| = how many of the thresholds 5, 15, 25, 36, 46, 56 are ≤ m;   d is negative when zt < 0

The thresholds are 0.5, 1.5, …, 5.5 times 10430.4/1024 = 10.19, rounded: d changes halfway between whole multiples. d need not be the
perfect choice; whatever it misses goes to stage 2. That is why 7 bits of z are enough.

| d | z covered, phase steps | z covered, degrees | angle of d, arcsin(d/256) | a = that angle in units of 2^-21 rad |
|---|---|---|---|---|
| 0 | −5120 to 5119 | −0.1099° to 0.1098° | 0° | 0 |
| 1 | 5120 to 15359 | 0.1099° to 0.3296° | 0.22381° | 8192 |
| 2 | 15360 to 25599 | 0.3296° to 0.5493° | 0.44763° | 16384 |
| 3 | 25600 to 36863 | 0.5493° to 0.7910° | 0.67145° | 24577 |
| 4 | 36864 to 47103 | 0.7910° to 1.0107° | 0.89528° | 32769 |
| 5 | 47104 to 57343 | 1.0107° to 1.2304° | 1.11913° | 40963 |
| 6 | 57344 to 65535 | 1.2305° to 1.4062° | 1.34299° | 49157 |

Negative z mirrors the table (d = −1 to −6). a = round(arcsin(|d|/256)·2^21) = 8192·|d| + e, e = 0, 0, 0, 1, 1, 3, 5 for |d| = 0 to 6.

### 8.3 The rest r, for stage 2

r is the angle that stage 1 leaves, in units of 2^-21 rad:

    r = round( z · 3217/4096  −  sign(d) · a )

- **z · 3217/4096** converts phase steps to units of 2^-21 rad: one step is 2π/2^24 rad = 0.785398 units, and 3217/4096 = 0.785400.
  3217 = 2048 + 1024 + 128 + 16 + 1, so the product is five shifted copies of z. The copies are kept with 10 more bits below r's last bit
  (1024 times larger): z·3217/4 = (z<<9) + (z<<8) + (z<<5) + (z<<2) + (z>>2).
- **sign(d)·a** is the angle of stage 1, from the table above; it is subtracted as one constant word, −sign(d)·a·1024 + 512, where 512
  is half a unit: adding it before rounding down rounds to the nearest.
- r = (sum of the five copies and the constant) >> 10.

| Quantity | Value |
|---|---|
| range of r | −4471 to 4470 units, i.e. −0.1222° to +0.1221°: about half a step of d |
| range a 14-bit r can hold | −8192 to 8191 (±0.2238°): a margin of 1.8 times |
| largest difference of r·2^-21 from the exact rest z·2π/2^24 − arcsin(d/256) | 4.46·10^-7 rad, under one unit (4.77·10^-7 rad) |

**REV** is not applied here: d and r are always the angles measured forwards. REV changes only which rows are added and which subtracted
in stages 1 and 2.

**For the example:** z = 120743 − 65536 = 55207; zt = 53, so m = 53 ≥ 46 but < 56: |d| = 5, d = +5. z·3217/4096 = 43359.60; a = 40963;
r = round(43359.60 − 40963) = **2397**.

## 9. Block 6: stage 1, the coarse rotation

| | |
|---|---|
| Inputs | X0, Y0 (23 bits after the point, never negative); \|d\|, the sign of d; REV |
| Outputs | X1, Y1, the same widths |
| Transformation | X1 = X0 − D·Y0/2^8 − d²·X0/2^17, Y1 = Y0 + D·X0/2^8 − d²·Y0/2^17, with D = d, or −d when REV = 1 |

### 9.1 The formulas

With sin α = d/2^8 the cosine is cos α = √(1 − d²/2^16) ≈ 1 − d²/2^17. The rotation of section 8.2 becomes the formulas above. The
square root is replaced by 1 − u/2 because that needs only a shifted copy and a subtraction; the error is at most 0.32 units of 2^-23,
at |d| = 6.

### 9.2 No multiplier: the decoder

Both d and d² are sums of powers of two, so each product is a sum of shifted copies:

![The decoder of stage 1](figures/cordic_stage1_decoder.png)

*Figure 3. What the decoder gives for each |d| (`out/figures/cordic_stage1_decoder.pdf`; source `dsp/cordic/cordic_stage1_decoder.yml`):
|d| = a + b (two shifted copies of the other coordinate) and d² = sq1 + sq2 + sq3 (three shifted copies of the coordinate itself).
1<<k is 2^k.*

a and b take the sign of D; b is subtracted at |d| = 3, since 3 = 4 − 1. In CORDIC4 the decoder is part of CORDIC_ANGLEB, which also
computes r.

### 9.3 The two halves

Stage 1 is two copies of the same "half": one computes X1 (its own input M = X0, the other OT = Y0, with −a, −b), the other Y1 (M = Y0,
OT = X0, with a, b).

![Stage 1](figures/cordic_stage1_sfg.png)

*Figure 4. Stage 1 as a decoder and two halves (`out/figures/cordic_stage1_sfg.pdf`; source `dsp/cordic/cordic_stage1_sfg.yml`;
checked against the formulas of 9.1 for d = −6 to 6 and REV = 0, 1).*

![One half of stage 1](figures/cordic_half_sfg.png)

*Figure 5. One half of stage 1: S = M + (a + b)·OT·2^-8 − (sq1 + sq2 + sq3)·M·2^-17 (`out/figures/cordic_half_sfg.pdf`; source
`dsp/cordic/cordic_half_sfg.yml`). Each "×" chooses a shifted copy; it is not a multiplier.*

### 9.4 Exactly, with rounding

Each shifted copy is rounded down (the bits shifted out are dropped) before it is added or subtracted; the result keeps the same 23 bits
after the point, so nothing is rounded at the end:

    X1 = X0 ∓ ⌊a·Y0/2^8⌋ ∓ ⌊b·Y0/2^8⌋ − ⌊sq1·X0/2^17⌋ − ⌊sq2·X0/2^17⌋ − ⌊sq3·X0/2^17⌋

(∓: subtracted when D > 0, added when D < 0; for b the other way round at |d| = 3). Y1 is the same with X and Y exchanged and ± in place
of ∓. For the example (d = 5 = 4 + 1, d² = 25 = 1 + 8 + 16):

| Row | For X1 | For Y1 |
|---|---|---|
| the coordinate itself | 6858369 | 4830209 |
| ⌊4·other/2^8⌋ | −75472 | +107162 |
| ⌊1·other/2^8⌋ | −18868 | +26790 |
| ⌊1·itself/2^17⌋ | −52 | −36 |
| ⌊8·itself/2^17⌋ | −418 | −294 |
| ⌊16·itself/2^17⌋ | −837 | −589 |
| **sum** | **X1 = 6762722** | **Y1 = 4963242** |

## 10. Block 7: stage 2, the fine rotation and its length correction

| | |
|---|---|
| Inputs | X1, Y1; r (14 bits); REV; INVX, INVY (used in block 8, inside the same adders) |
| Outputs | X2, Y2 |
| Transformation | X2 = X1 − R·Y1/2^21 − g·X1/2^23, Y2 = Y1 + R·X1/2^21 − g·Y1/2^23, with R = r, or −r when REV = 1, and g = 0, 4, 8 or 16 from the size of r |

### 10.1 The idea: leave out the cosine, then correct the length

r is so small (at most 0.00213 rad) that sin(r·2^-21) is r·2^-21 to within 1.6·10^-9, and cos is 1 to within 2.3·10^-6. Stage 2
therefore uses sin = r·2^-21 and cos = 1. Leaving the cosine out makes the point too long by √(1 + ρ²) ≈ 1 + ρ²/2, ρ = r·2^-21 rad:
at most 19 units of 2^-23. A 20-bit output would hardly show this; a 23-bit one does. So stage 2 also subtracts a small part of the
coordinate itself, g·X1/2^23, with g a power of two or 0 (one more shifted copy, no multiplier).

### 10.2 The multiplication by r: Booth digits

r can take thousands of values, so here a real multiplication is needed. One shifted copy per bit of r would be 14 rows. **Radix-4 Booth
recoding** halves that: r is written as 7 digits e0 … e6, each −2, −1, 0, 1 or 2, with digit i worth 4^i:

    e_i = r[2i−1] + r[2i] − 2·r[2i+1]      (r[−1] = 0),       r = e0 + e1<<2 + e2<<4 + … + e6<<12

Each digit needs one copy of the other coordinate, shifted by one more place when |e_i| = 2, and perhaps subtracted.
For r = 2397 the digits, e0 first, are 1, −1, 2, 1, 1, −2, 1: 1 − 4 + 32 + 64 + 256 − 2048 + 4096 = 2397.

![The recoder of stage 2](figures/cordic_stage2_recoder.png)

*Figure 6. The recoder, for one digit (`out/figures/cordic_stage2_recoder.pdf`; source `dsp/cordic/cordic_stage2_recoder.yml`). ONE: take
one copy of OT; TWO: take OT<<1; NEGX: subtract it in the X half. Checked: −e_i = (ONE + 2·TWO)·(1 − 2·NEGX) for all 8 bit patterns and
REV = 0, 1.*

### 10.3 The length correction g

The growth, ρ²/2 in units of 2^-23 for a point of length 1, is r²/2^20. The circuit does not compute r². It uses a = |r| >> 8
(for r < 0, ~r >> 8), 0 to 17, and one fixed g for each range of a:

![The gain select of stage 2](figures/cordic_stage2_gain.png)

*Figure 7. g for each range of a (`out/figures/cordic_stage2_gain.pdf`; source `dsp/cordic/cordic_stage2_gain.yml`). The growth is taken at
the middle of each step of a, (a + ½)²/16. What is left, 0.02 to 7.02 units, is centred by the tables (section 6), so the length is
wrong by at most about ±3.5 units.*

**Why not r²/2 exactly?** It would need a second multiplier for a number that is never more than 19. A finer choice of g was tried: the
largest unwanted tone went from −138.7 to −141.3 dBc; it was not taken, since −138.7 dBc is already 18 dB better than the 20-bit
generator (`docs/decisions.md`, 2026-12-17).

### 10.4 The two halves

![Stage 2](figures/cordic_stage2_sfg.png)

*Figure 8. Stage 2 as a recoder and two halves (`out/figures/cordic_stage2_sfg.pdf`; source `dsp/cordic/cordic_stage2_sfg.yml`; checked
against the formulas above for all 16384 values of r and REV = 0, 1). The X half gets −e_i.*

![One half of stage 2](figures/cordic_half2_sfg.png)

*Figure 9. One half of stage 2: S = (−1)^inv·(M + (e0 + e1·2^2 + … + e6·2^12)·OT·2^-21 − g·M·2^-23)
(`out/figures/cordic_half2_sfg.pdf`; source `dsp/cordic/cordic_half2_sfg.yml`).*

### 10.5 Exactly, with rounding

    X2 = X1 + Σ_i ±⌊|e_i|·Y1 / 2^(21−2i)⌋ − ⌊g·X1/2^23⌋ − 1

The row of digit i is subtracted when e_i > 0 and REV = 0 (added when e_i < 0, and the other way round when REV = 1). For Y2 exchange X
and Y and the signs of the digit rows. The "−1": subtracting a row means inverting its bits and adding 1 (two's complement); for the g row
the 1 is left out on purpose, so every result is 1 unit lower. Section 11 says why.

For the example: a = 2397 >> 8 = 9, so g = 4 (the growth there is 2397²/2^20 = 5.48 units).

| i | e_i | e_i·4^i | Row for X2 (from Y1 = 4963242) | Row for Y2 (from X1 = 6762722) |
|---|---|---|---|---|
| |  | the coordinate itself | 6762722 | 4963242 |
| 0 | 1 | 1 | −2 | +3 |
| 1 | −1 | −4 | +9 | −12 |
| 2 | 2 | 32 | −75 | +103 |
| 3 | 1 | 64 | −151 | +206 |
| 4 | 1 | 256 | −605 | +825 |
| 5 | −2 | −2048 | +4846 | −6604 |
| 6 | 1 | 4096 | −9693 | +13208 |
| |  | g row, ⌊4·itself/2^23⌋ | −3 | −2 |
| |  | the missing +1 | −1 | −1 |
| | | **sum** | **X2 = 6757047** | **Y2 = 4970968** |

## 11. Block 8: the signs

| | |
|---|---|
| Inputs | X2, Y2; INVX, INVY |
| Outputs | X, Y: 24 bits, signed |
| Transformation | X = ~X2 when INVX = 1, else X2; Y = ~Y2 when INVY = 1, else Y2 |

~v is v with every bit inverted, which equals −v − 1. **Why not −v?** −v needs an adder; ~v needs only inverters, and here it is also the
more accurate choice. Because of the left-out +1 of section 10.5, every X2 is on average half a unit below the true value: if the true
value is v + ½, its negative is −v − ½, and ~v = −v − 1 is again half a unit below it, as on the positive side. An exact −v would be half a
unit above, and the two halves of the turn would differ.

In the circuit the inversion is the last step of each stage 2 half (input inv, Figure 9), not a block of its own.

## 12. Three phases worked through

All values from `models/cordic/radix16b_model.py`. "exact" is cos A·2^23, sin A·2^23.

|  | P = 1693607 (36.34086°) | P = 4660338 (100.00000°) | P = 2796203 (60.00001°) |
|---|---|---|---|
| eighth, s2 s1 s0 | 0, 000 | 2, 010 | 1, 001 (odd: mirrored) |
| θ, φ | 36.34°, 36.34° | 10.00°, 10.00° | 15.00°, 30.00° |
| k, sl, centre | 12, 12, 35.15625° | 3, 3, 9.84375° | 5, 10 (= 5 xor 15), 29.53125° |
| swap, REV, INVX, INVY | 0, 0, 0, 0 | 1, 1, 1, 0 | 1, 0, 0, 0 |
| TX[sl], TY[sl] | 6858369, 4830209 | 8265073, 1434126 | 7298788, 4134712 |
| X0, Y0 (point at) | 6858369, 4830209 (35.16°) | 1434126, 8265073 (80.16°) | 4134712, 7298788 (60.47°) |
| z | 55207 (+1.18461°) | 7282 (+0.15625°) | −21845 (−0.46874°) |
| d, its angle | 5, 1.11913° | 1, 0.22381° | −2, −0.44763° |
| r, its angle | 2397, 0.06549° | −2473, −0.06756° | −773, −0.02112° |
| turned by | +1.18463° | −0.15625° (backwards: REV = 1) | −0.46874° |
| X1, Y1 | 6762722, 4963242 | 1466401, 8259408 | 4191607, 7266264 |
| a, g | 9, 4 | 9, 4 | 3, 0 |
| X2, Y2 (point at) | 6757047, 4970968 (36.34°) | 1456661, 8261134 (80.00°) | 4194283, 7264720 (60.00°) |
| X, Y | 6757047, 4970968 | −1456662 (= ~1456661), 8261134 | 4194283, 7264720 |
| exact | 6757072.82, 4970986.94 | −1456667.18, 8261166.07 | 4194303.09, 7264748.15 |

In the second column the swapped point lies at 90° − 9.84375° = 80.15625°; since REV = 1 it is turned backwards by z, to 80.00°;
inverting X moves it to 180° − 80.00° = 100.00°. In the third column the slice is read backwards and swapped, so the point lies at
60.47°; the two mirrors cancel (REV = 0) and it is turned by z = −0.46874° to 60.00°.

## 13. How accurate it is

| Measure | Value | Source |
|---|---|---|
| error of X and Y, 4,194,304 random phases | X: −39.6 to +38.5, Y: −39.7 to +38.7 units of 2^-23, of which up to 32 units are the deliberate headroom (section 6), 32·cos A and 32·sin A | `models/cordic/radix16b_model.py`, run for this document |
| largest unwanted tone (spur), relative to the wanted tone | −138.7 dBc | `docs/decisions.md` (version C), `docs/cordic_evaluation.md` |
| signal-to-noise ratio | 127.4 dB | the same |
| netlist against the model | 0 differences at all 2^24 phases | `tools/cordic24_check.py --all`, 2026-12-17 |

The headroom only makes the tone 4 parts in a million weaker; it adds no unwanted tone. The gate-level circuit's spectrum, its speed
and its power are in section 16. The remaining errors come from the rows rounded
down in stages 1 and 2, the rounding of r, the length left after g (±3.5 units) and the cosine approximation of stage 1 (≤ 0.32 units).

## 14. Words and symbols

| Word or symbol | Meaning |
|---|---|
| DDFS | direct digital frequency synthesizer: makes a sine wave of a programmed frequency from a clock |
| phase step | 1/2^24 of a turn: 360°/2^24 = 0.0000215°, 2π/2^24 rad |
| unit of 2^-23 | the last bit of X, Y and every coordinate: 2^23 = 8388608 would be 1.0 |
| unit of 2^-21 rad | the last bit of r: 4.77·10^-7 rad = 0.0000273° |
| eighth | 45° of the turn, chosen by s2 s1 s0 = P[23:21] |
| slice | 2.8125° = 45°/16, chosen by k = P[20:17] |
| θ, φ | θ: the angle within the eighth; φ: the angle in 0° to 45° that the tables and stages compute (θ, or 45° − θ in odd eighths) |
| z | the fine angle measured from the slice's centre, in phase steps |
| d, r | the coarse (stage 1) and fine (stage 2) parts of z |
| D, R | d and r with the direction of rotation: −d, −r when REV = 1 |
| a, b; sq1, sq2, sq3 | the two shifted copies that make \|d\|, and the three that make d² (Figure 3) |
| e0 … e6 | the radix-4 Booth digits of r, each −2 to 2 |
| g | the length correction of stage 2: 0, 4, 8 or 16 |
| M, OT | in a "half": the coordinate being computed (M, "main") and the other one (OT) |
| 1<<k | 2^k (a 1 shifted k places left) |
| v >> k | v divided by 2^k and rounded down (towards −∞) |
| ⌊x⌋ | x rounded down |
| ~v | v with every bit inverted: −v − 1 in two's complement |
| xor | 1 when exactly one of the two bits is 1 |
| P[23:21] | bits 23 down to 21 of P |
| dBc | decibels relative to the wanted tone |
| signal-flow graph | a drawing of a calculation: circles add (+) or multiply (×), arrows carry numbers, labels on arrows are fixed gains |

## 15. Where everything is

| What | File |
|---|---|
| the exact model, all blocks | `models/cordic/radix16b_model.py`; its settings `models/cordic/radix16b_model.yaml` and `models/cordic/radix16_model.yaml` |
| the model, every line explained | `docs/radix16b_model.md` |
| the netlists | `dsp/cordic/tst_cordic4.yml` → `cordic_24.yml` → `accum6.yml`, `cordic6.yml` → `cordic_r16b.yml` (`cordic_angleb.yml`, `cordic_rot1b.yml`, `cordic_recodeb.yml`, `cordic_rot2b.yml`) |
| the figures (PDF, for a paper) | `out/figures/cordic_*.pdf`; their sources `dsp/cordic/cordic_*_sfg.yml`, `cordic_stage1_decoder.yml`, `cordic_stage2_recoder.yml`, `cordic_stage2_gain.yml`, `cordic_eighths.yml` |
| how the figures are drawn and checked | `docs/procedures/sfg_figures.md`; `vy tools/sfg_draw.py <source> --check` |
| why version C (24 bits, gain row) | `docs/decisions.md`, `docs/cordic_evaluation.md` |
| the earlier 20-bit generator (CORDIC_R16, no gain row, exact negation) | `models/cordic/radix16_model.py`, `docs/radix16_model.md` |

## 16. Specifications, and how they were obtained

### 16.1 What a good implementation achieves

A good implementation of this algorithm in 28 nm CMOS at 0.8 V (53 °C) **runs at a clock of up to 2.5 GHz, dissipates 11.5 mW at a 1 GHz
clock (24.7 mW at 2.5 GHz), and has a spurious-free dynamic range of 138.7 dBc**, with a signal-to-noise ratio of 127.4 dB. These are the
results for the gate-level netlist of CORDIC4 (4,950 standard cells) before layout; section 16.4 says what they leave out.

| Specification | ACCUM6 (accumulator) | CORDIC6 (tables and rotation) | Generator |
|---|---:|---:|---:|
| Maximum clock frequency | 4.2 GHz | 2.5 GHz | **2.5 GHz** |
| Power at a 1 GHz clock (1) | 0.68 mW | 10.8 mW | **11.5 mW** |
| Power at a 2.5 GHz clock (1) | 1.4 mW | 23.3 mW | **24.7 mW** |
| Latency, clock periods (2) | 1 | 5 | **6** |
| Number of standard cells (3) | 329 | 4,621 | **4,950** |
| of which flip-flops | 41 | 245 | 286 |
| Spurious-free dynamic range (largest unwanted tone) | | | **138.7 dBc** |
| Signal-to-noise ratio, 0 to the clock frequency | | | **127.4 dB** |
| Average noise density at a 1 GHz clock (4) | | | **−217 dBc/Hz** |
| Frequency resolution | | | the clock / 2^36: 0.015 Hz at 1 GHz |

![Spectrum of the output](figures/net_cordic24_spectra_short.png)

*Figure 10. Spectrum of the gate-level circuit's output X + jY at three output frequencies, 0.01235, 0.12346, 0.31416 of the clock;
65,536 samples, one bin = the clock/65,536, levels relative to the output tone (dBc). The spurious-free dynamic range quoted is the worst of
12 output frequencies tried with the bit-exact model (the three of the figure: −138.8, −138.8, −138.7 dBc).*

(1) At output frequency 0.12346 of the clock, the highest of the three; the totals at 1 GHz are 10.7, 11.5 and 11.2 mW for the three
frequencies of Figure 10. The 2.5 GHz figure is scaled from the 1 GHz one: leakage (2.7 mW) stays, the rest grows with the clock:
(11.5 − 2.7) × 2.5 + 2.7 = 24.7 mW (each block the same way, with its own leakage).
(2) From the frequency word to X, Y. A carry from the accumulator's lower 16 bits takes one clock more.
(3) Standard cells of all kinds, buffers and flip-flops included.
(4) All unwanted power, spurs included, spread evenly from 0 to the clock frequency: −127.4 dB − 10·log10(10^9 Hz) = −217.4 dBc/Hz.

The same page, formatted for printing, is `docs/specs/sine_cosine_generator_24bit_spec.md` (PDF:
`docs/specs/sine_cosine_generator_24bit_spec.pdf`). Both are made by the same program as this document's numbers (16.2).

### 16.2 How each number was obtained

All commands are run from `/home/Dropbox/programming/Python/CarrySave`; `vy` is the project's Python,
`/home/Dropbox/programming/Python/lib/venv312/bin/python3`.

**Every number of this document and of the specification page is filled in by one program**, which runs the model and the gate-level
simulations and writes both documents from their templates (`docs/templates/`), then the page's PDF:

| Command | What it does | Time |
|---|---|---|
| `vy tools/ddfs_doc.py` | the model's numbers, then the gate-level runs below; saves the gate-level numbers in `results/tst_cordic4/ddfs_numbers.yaml` | about 35 s |
| `vy tools/ddfs_doc.py --fast` | the model's numbers only; the gate-level numbers from that file (last full run: 2026-12-18) | about 10 s |

The program is explained in `docs/ddfs_doc.md`. What it runs for each number:

| Number | How | Program inside `tools/ddfs_doc.py`, and the same thing by hand |
|---|---|---|
| maximum clock frequency | static timing analysis: for each register bank, the shortest clock period its slowest path allows = latest data arrival − clock arrival + setup time. The slowest bank is in stage 2: 408.8 − 29.9 + 16.7 = 395.6 ps, so 1/395.6 ps = 2.53 GHz; the accumulator's is 235.5 ps (4.2 GHz). Register to register: the frequency word is taken to come from a register on the same clock, so it has no arrival time of its own | `stages()` of `tools/cordic_timing.py` (with `lib/tp_sta.py`); by hand: `vy tools/cordic24_check.py`, part 3 |
| power | the gate-level netlist simulated period by period with each cell's characterized energy per transition and leakage, at a 1000 ps clock, 1,001 periods (the first, with INIT = 1, not counted), with a constant frequency word for each of the three output frequencies, and with a new random word each clock (16.3) | `power()` of `tools/cordic24_check.py`, which writes the stimulus `out/cordic24/tst_cordic4_<label>.yml` and runs `tools/tp_run.py ... --periods 0 --swift --no-reg-activity` (the simulation in the Swift port, about 1 s); results in `out/cordic24/tst_cordic4/power_tree.yaml` (power of every block) |
| number of cells, flip-flops | counted in the flattened netlist `dsp/ported/tst_cordic4/tst_cordic4.yml`, by instance path (ACCUM6 = `X1/ACCM0`, CORDIC6 = `X1/QD_DDFS`) | `Flat` of `lib/tp_netlist.py`; by hand: `vy tools/tp_inventory.py dsp/ported/tst_cordic4/tst_cordic4.yml` |
| spurious-free dynamic range, signal-to-noise ratio | 65,536 output samples at each frequency; the wanted tone is fitted and removed; the largest remaining tone and the remaining power. The model at 12 frequencies (the three of Figure 10 and 9 random ones); the gate-level netlist at the three, which must give the model's numbers | `spectrum()` of `models/cordic/radix16b_model.py`; by hand: `vy models/cordic/radix16b_model.py` (the three), `vy models/cordic/studies/cordic_24bit/variants_report.py` (all 12, row "VERSION C") |
| Figure 10 | the same spectra, drawn | `vy tools/doc_figures.py net_cordic24_spectra_short` (not run by `ddfs_doc.py`) |
| correctness | the netlist against the model: a new random frequency word every clock (19,993 clocks), and the rotation at all 2^24 phases | `vy tools/cordic24_check.py` (about 1 minute); `--all` adds every phase (some minutes); not run by `ddfs_doc.py` |

The three constant words are 848387982, 8483885321 and 21588860646 (0.01235, 0.12346, 0.31416 of the clock: `models/cordic/radix16b_model.yaml`, `report: words`). How timing and power
are simulated, and the rules for it, is in `docs/procedures/timing_power.md`; the cell energies and delays come from transistor-level
characterization of the standard cells (the same document, section 2, rule 4). The record of the first runs, 2026-12-17, is
`docs/records/add_circuit_tst_cordic4_2026-12-17.md`.

### 16.3 Where the power goes

| Part, random frequency word each clock, 1 GHz | Power |
|---|---:|
| the rotation CORDIC_R16B (angle, stages 1 and 2) | 8.21 mW |
| the two tables, LOOK_UP_X0C24 and LOOK_UP_Y0C24 | 0.73 + 0.74 mW |
| the accumulator ACCUM6 | 0.81 mW |
| the rest of CORDIC6 (slice logic, swap, registers) and the bench's inputs | 0.66 mW |
| **total** | **11.15 mW** |

The rotation takes three quarters of the power, so it is where a lower-power implementation would gain most.

### 16.4 What these numbers leave out

- **Glitches**, the extra transitions a node makes before it settles in a period, are not counted: the power simulation takes one transition
  per node and period. For another circuit of this project (TST_CMPLX_FLTR3E) a simulation that counts them found glitches to be 26 % of the
  dynamic power (`docs/procedures/timing_power.md`, note (d)); the same may hold here.
- **Layout:** the wiring capacitance is estimated, as 0.6 times the input capacitance a net drives; no extracted layout was simulated.
- **Transistor level:** the whole circuit has not been simulated with SPICE; slow input edges are not modelled.
- **Clock tree:** each register's clock is driven by the buffers in the netlist; no clock tree from layout.
