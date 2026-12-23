# The new CORDIC butterfly (`butterFlyR`), step by step

This document explains, slowly and with worked numbers, why the CORDIC butterfly of the direct digital frequency
synthesizer (DDFS) was changed from `butterFly` to `butterFlyR`, what each of its three changes does, and how much
each one helps. It is written for a reader who knows two's-complement arithmetic but has not seen this design.

**Where the code is** (all in the Swift package `/home/Dropbox/programming/Swift/TwosCmplt`):

| What | File |
|---|---|
| the old butterfly | `Examples/ExamplesShared/butterFly.swift` |
| the old DDFS that uses it | `Examples/Cordic2/Cordic2b.swift` (function `SimDDFS2b`) |
| the new butterfly | `Examples/ExamplesShared/butterFlyR.swift` |
| the new DDFS that uses it | `Examples/Cordic3/Cordic3.swift` (function `SimDDFS3`) |
| the coarse-angle tables (ROM) | `Examples/Resources/Xtable.dat`, `Examples/Resources/Ytable.dat` (16 hex values each) |
| the sector logic | `Examples/ExamplesShared/MSB_anal.swift` |

The change is TwosCmplt commit 5ac6858 (2026-12-13, "Cordic3: Cordic2b with 3 extra Z fraction bits, per-stage atan
constants, rounded butterfly shifts"). Cordic2b and `butterFly` were left unchanged so the two can be compared.

**Where every number here comes from:** `models/cordic/butterfly_model.py` (CarrySave), a Python copy of both datapaths
with each of the three changes switchable on its own. Its new-butterfly datapath reproduces the Swift program's own
output file `/home/Dropbox/programming/Swift/TwosCmplt/tools/Cordic3.dat` bit for bit (71,715 output samples, X and
Y, 0 differences). The old datapath could not be checked the same way: the file `tools/Cordic2b.dat` was written
before two later changes to Cordic2b (commit 225bbe8, the odd-sector rule; commit d64312c, the 20-bit phase), so the
old model is checked only by its constants, which equal the Swift formulas exactly (section 6.2).

---

## Contents

1. What the circuit does
2. Units: how angles and amplitudes are written as integers
3. The coarse step: sectors and the ROM
4. The fine step: what one butterfly does, and why it needs no multiplier
5. Z: the angle that is still to be rotated
6. The old butterfly and its three weaknesses
7. The new butterfly: the three changes
8. Worked example 1: phase 12345, stage by stage, new and old
9. Worked example 2: an odd sector (a negative fine angle)
10. Which change does what: the statistics
11. What still limits the accuracy
12. Reproducing the numbers

---

## 1. What the circuit does

A DDFS makes a sine and a cosine at a programmable frequency. Every clock it adds a frequency word to a phase
accumulator; the accumulator's top bits are the phase **P**, a fraction of one full turn (one turn = 360° = 2π
radians). The circuit then has to produce

```
X = cos(2π · P / 2^20) · 2^20
Y = sin(2π · P / 2^20) · 2^20
```

rounded to integers. Computing cos and sin directly needs a large table or multipliers. This design does it in two
steps:

1. **Coarse step** (section 3): symmetry folds every angle into the first eighth of a turn (0° to 45°), and a small
   table (ROM) of 16 entries gives the vector at the nearest table angle below.
2. **Fine step** (section 4): 14 **butterflies** (CORDIC stages) rotate that vector by the small remaining angle,
   using only shifts and additions.

The butterfly is the repeated unit of step 2, and it is what changed.

## 2. Units: how angles and amplitudes are written as integers

**Phase (angle).** The phase P is a 20-bit unsigned integer: P = 2^20 = 1,048,576 would be one full turn. So

```
1 unit of P = 1/2^20 turn = 360°/1,048,576 = 0.000343° = 2π/2^20 rad = 5.99e-6 rad
```

**Amplitude.** X and Y are integers in which 2^20 = 1,048,576 stands for 1.0. One integer step is called **one
LSB** (least significant bit) in this document: 1 LSB = 1/2^20 of full scale.

**Why these two units matter together.** If the vector is rotated by a wrong angle Δθ (radians), the tip of a
vector of length 2^20 moves by about 2^20 · Δθ. An angle error of one unit of P (2π/2^20 rad) therefore moves the
output by

```
2^20 · 2π/2^20 = 2π = 6.28 LSB
```

This one number, **6.28 LSB per unit of angle**, is the key to the whole update (section 6.1).

**Example.** P = 12345 is 12345/1,048,576 = 0.011773 turn = 4.23830°. The exact outputs are
X = round(2^20 · cos 4.23830°) = **1,045,708** and Y = round(2^20 · sin 4.23830°) = **77,495**. These are the
targets of example 1 (section 8).

## 3. The coarse step: sectors and the ROM

### 3.1 Sectors (eighths of a turn)

The top 3 bits of P, bits 19..17, give the **sector**: which eighth of the turn (45° each) the angle is in.
`MSB_anal.update` sets

```
sector = (P >> 17) & 7         bit0, bit1, bit2 = its three bits
```

Every sector can be mapped onto sector 0 (0°–45°) by symmetries of cos and sin:

- an **odd** sector (bit0 = 1) is mirrored about 45°: X and Y are taken from the opposite tables, and the angle
  is measured backwards (section 3.3);
- **bit1 = 1**: X and Y are swapped at the end (the 90° symmetry, cos(90° + a) and sin(90° + a) are −sin a, cos a);
- the signs are fixed at the end: X is negated when bit2 xor bit1 = 1, Y when bit2 = 1.

So the butterflies only ever work on angles between 0° and 45°.

### 3.2 Slices and the ROM

Within the sector, bits 16..13 of P choose one of 16 **slices**; each slice is 2^13 units of P:

```
1 slice = 2^13/2^20 turn = 1/128 turn = 2.8125° = 0.049087 rad
```

The ROM holds, for slice j = 0..15, the vector at the slice's start angle j · 2.8125°:

```
Xtable[j] = round(K · 2^20 · cos(2π j/128))
Ytable[j] = round(K · 2^20 · sin(2π j/128))
```

K = 0.9993494242 is explained in section 4.3 (it cancels the butterflies' growth). Checked values:

| j | angle | Xtable[j] | Ytable[j] |
|---|---|---|---|
| 0 | 0° | 1,047,894 (0xffd56) | 0 |
| 1 | 2.8125° | 1,046,632 (0xff868) | 51,418 (0xc8da) |
| 15 | 42.1875° | 776,438 | 703,722 |

### 3.3 The fine angle

The bottom 13 bits of P, bits 12..0, are the **fine angle**: how far past the slice's start the phase is, between
0 and 8191 units of P (0° to just under 2.8125°).

For an **odd** sector the slice is mirrored (`rom_slct ^= 0xF`, i.e. slice 15 − j) and the X and Y tables are
exchanged; the fine angle is then measured from the *far* end of the slice, which makes it negative:
fine − 2^13 (between −8192 and −1 units). The butterflies rotate backwards by that amount.

**Example (P = 12345).** 12345 = 0b0_0000_1_1000000111001: sector 0, slice 1, fine 12345 − 8192 = **4153** units of
P = 1.42580°. The ROM gives the vector at 2.8125°: X0 = 1,046,632, Y0 = 51,418. The butterflies must rotate it by
+1.42580° to reach 4.23830°.

## 4. The fine step: what one butterfly does, and why it needs no multiplier

### 4.1 A rotation

Rotating a vector (X, Y) by an angle a gives

```
X' = X cos a − Y sin a
Y' = X sin a + Y cos a
```

which needs four multiplications. CORDIC (COordinate Rotation DIgital Computer) avoids them.

### 4.2 The CORDIC trick

Take cos a out as a common factor:

```
X' = cos a · (X − Y tan a)
Y' = cos a · (Y + X tan a)
```

and choose only angles whose tangent is a power of two: **a_k = atan(2^−k)**, so tan a_k = 2^−k. Then the
multiplication by tan a_k is a right shift by k bits:

```
X' = X − (Y >> k)          (rotate by +a_k, ignoring the factor cos a_k)
Y' = Y + (X >> k)
```

and rotating the other way (−a_k) just swaps the signs:

```
X' = X + (Y >> k)          (rotate by −a_k)
Y' = Y − (X >> k)
```

This pair of equations, a shift and an add or subtract on each of X and Y, is one **butterfly**. Stage k rotates by
exactly ±atan(2^−k), never by any other angle; the only choice at each stage is the direction, + or −.

### 4.3 The gain K

Dropping the factor cos a_k makes every stage lengthen the vector by 1/cos a_k = √(1 + 2^−2k). Because the stage
always rotates by ±a_k, this growth is the same whatever the direction, so it can be cancelled once, in advance.
For the 14 stages k = 5..18:

```
growth = ∏(k=5..18) √(1 + 2^−2k) = 1.000651
K      = 1 / growth = 0.9993494242
```

The ROM values are multiplied by K (section 3.2), so after the 14 stages the vector has length 2^20 again. This is
unchanged between the old and new design.

### 4.4 Why the stages start at k = 5

The fine angle is less than one slice, 0.049087 rad. The angles of stages k = 5..18 add up to

```
atan(2^−5) + atan(2^−6) + ... + atan(2^−18) = 0.062485 rad
```

which is more than the largest fine angle, so a sequence of ± choices can always reach it. Stage 4 (atan 1/16 =
0.0624 rad) is not needed: the ROM has already done the coarse part. And each stage's angle is just under half the
previous one, so whatever angle is left after stage k is always within reach of the stages after it.

## 5. Z: the angle that is still to be rotated

A third register, **Z**, holds the angle that remains to be rotated. It starts at the fine angle and, at each
stage, the rotation just made is subtracted from it:

```
if Z >= 0:   rotate by +a_k,   Z' = Z − a_k
else:        rotate by −a_k,   Z' = Z + a_k
```

so Z is driven towards 0, and after the last stage what is left in Z is the angle that was *not* rotated (the
**residual**). In hardware Z is an integer, so a_k must be stored as an integer constant, the **rotate constant**
of the stage (`self.rotate`). How finely Z can express an angle, and how well the constants match the true a_k,
decide how accurately the total rotation equals the wanted angle. These are two of the three changes.

The sign test reads bit 19 of Z (`Z.selBits(n1: 19, n2: 19)`). Z is a 22-bit two's-complement number whose size
stays below 2^19 (the largest is 8191 · 8 = 65,528 in the new design), so bit 19 equals the sign bit: 0 for Z ≥ 0,
1 for Z < 0. Note that Z = 0 counts as positive and the stage still rotates (+a_k): a CORDIC stage cannot skip its
rotation.

## 6. The old butterfly and its three weaknesses

The old butterfly (`butterFly.swift`), with Z in units of P and these constants (`Cordic2b.swift` lines 89-92):

```
startValue  = 5213.4925                 (= atan(2^−5) · 2^20 / (2π): the stage-5 angle in units of P)
rotate[j]   = round(startValue / 2^j)    for j = 0..13, stage k = j + 5
Z0          = fine angle                 (units of P)

update:  Xout = X ∓ (Y >> k);  Yout = Y ± (X >> k);  Zout = Z ∓ rotate
```

(The comment beside `startValue` in Cordic2b.swift says `(1<<20)*tan(1/(1<<5)*1/(2*pi))`; the value 5213.4925 is in
fact atan(2^−5) · 2^20/(2π) = 5213.4925165.)

### 6.1 Weakness 1: Z is too coarse

Z counts in units of P. One unit of P is 6.28 LSB of output (section 2). Every rotate constant is rounded to a whole
unit, so each can be wrong by up to ±0.5 unit = ±3.1 LSB, and the residual left in Z after the last stage is also
only known to a whole unit. The angle bookkeeping is the coarsest part of the whole datapath: the X and Y paths
resolve 1 LSB, but Z only 6.28 LSB.

### 6.2 Weakness 2: the constants are halved, not computed

The old code makes each stage's constant by halving the first one: rotate[j] = 5213.4925/2^j. That assumes
atan(2^−(k+1)) = atan(2^−k)/2, which is only approximately true (atan x = x − x^3/3 + ..., so the ratio is not
exactly 1/2). Before any rounding, the halved values are already wrong:

| stage k | halved value startValue/2^(k−5) | true atan(2^−k) · 2^20/(2π) | error (units of P) |
|---|---|---|---|
| 5 | 5213.4925 | 5213.4925 | +0.0000 |
| 6 | 2606.7463 | 2607.3824 | −0.6362 |
| 7 | 1303.3731 | 1303.7708 | −0.3976 |
| 8 | 651.6866 | 651.8953 | −0.2088 |
| 9 | 325.8433 | 325.9489 | −0.1056 |
| 10 | 162.9216 | 162.9746 | −0.0530 |
| 11-18 | | | −0.027 ... −0.0002 |

So stage 6 alone is wrong by 0.64 units (4.0 LSB of output) before it is rounded.

### 6.3 Weakness 3: the shifts truncate

`Y >> k` on a two's-complement number is **floor**(Y / 2^k): it always rounds down (towards −∞). On average it is
low by almost half an LSB of the result:

```
mean of floor(v/2^k) − v/2^k  = −(2^k − 1)/2^(k+1)  ≈ −0.5
```

This error is not random around zero; it has a fixed sign (a **bias**). Fourteen stages each add one such bias to
X and one to Y, entering with the sign of the stage's direction, so the biases do not average out over a computation.

**Example.** k = 5, Y = −37: exact −37/32 = −1.15625; floor gives **−2** (error −0.84); rounding gives −1
(error +0.16). For Y = 37: exact 1.15625, floor 1, round 1.

## 7. The new butterfly: the three changes

The new butterfly (`butterFlyR.swift`) and its set-up (`Cordic3.swift`), the code of this document's request:

```swift
let zBits = 3
let rotate_vals = (0..<nmbFLys).map { j -> Int in
    let k = Double(j + 5)
    return Int(round(atan(pow(2.0, -k)) * pow(2.0, Double(20 + zBits)) / (2 * PI)))
}
bttrFlys = (0..<nmbFLys).map { butterFlyR(rotate: (rotate_vals[$0]), index: ($0 + 5)) }
```

```swift
let Ysh = (Y + self.half) >> k        // self.half = 1 << (k − 1)
let Xsh = (X + self.half) >> k
if sign == 0 { Xout = X − Ysh;  Yout = Y + Xsh;  Zout = Z − self.rotate }
else         { Xout = X + Ysh;  Yout = Y − Xsh;  Zout = Z + self.rotate }
```

and in `SimDDFS3` the start value of Z: `Z0 = (fine) << zBits` (odd sectors: minus 1 << (13 + zBits)).

### 7.1 Change 1: three more fraction bits in Z (`zBits = 3`)

Z now counts in units of **1/2^23 turn**, eight times finer than P:

```
1 unit of Z = 1/2^(20+3) turn = 2π/2^23 rad;   output effect 2π/8 = 0.785 LSB per unit (was 6.28)
Z0 = fine << 3       (P = 12345: Z0 = 4153 · 8 = 33,224)
```

Shifting the fine angle left by 3 bits loses nothing (the three new bits start at 0); what changes is that the
constants and the residual can now be expressed to 1/8 of a unit of P. The Z register still has 22 bits; its
largest value, 65,528, is far below 2^19, so nothing overflows and the sign test on bit 19 still works.

### 7.2 Change 2: each stage's constant computed from its own arctangent

```
rotate[k] = round( atan(2^−k) · 2^(20+zBits) / (2π) )        k = 5..18
```

i.e. the true angle of stage k, in units of Z, rounded once. Old and new side by side ("error" = stored constant
minus the true angle):

| k | true angle (units of P) | old constant | old error (units of P) | true angle (units of Z = P/8) | new constant | new error (units of P) |
|---|---|---|---|---|---|---|
| 5 | 5213.4925 | 5213 | −0.4925 | 41707.9401 | 41708 | +0.0075 |
| 6 | 2607.3824 | 2607 | −0.3824 | 20859.0593 | 20859 | −0.0074 |
| 7 | 1303.7708 | 1303 | −0.7708 | 10430.1662 | 10430 | −0.0208 |
| 8 | 651.8953 | 652 | +0.1047 | 5215.1626 | 5215 | −0.0203 |
| 9 | 325.9489 | 326 | +0.0511 | 2607.5913 | 2608 | +0.0511 |
| 10 | 162.9746 | 163 | +0.0254 | 1303.7969 | 1304 | +0.0254 |
| 11 | 81.4873 | 81 | −0.4873 | 651.8986 | 652 | +0.0127 |
| 12 | 40.7437 | 41 | +0.2563 | 325.9493 | 326 | +0.0063 |
| 13 | 20.3718 | 20 | −0.3718 | 162.9747 | 163 | +0.0032 |
| 14 | 10.1859 | 10 | −0.1859 | 81.4873 | 81 | −0.0609 |
| 15 | 5.0930 | 5 | −0.0930 | 40.7437 | 41 | +0.0320 |
| 16 | 2.5465 | 3 | +0.4535 | 20.3718 | 20 | −0.0465 |
| 17 | 1.2732 | 1 | −0.2732 | 10.1859 | 10 | −0.0232 |
| 18 | 0.6366 | 1 | +0.3634 | 5.0930 | 5 | −0.0116 |

The largest old error is 0.77 units of P (stage 7: 4.8 LSB of output); the largest new one is 0.061 units of P
(stage 14: 0.38 LSB). If every stage rotated the same way, the errors would add up to −1.80 units of P (old,
11.3 LSB) against −0.053 (new, 0.33 LSB).

The two changes need each other. With Z in units of P, computing each constant from its own arctangent does not
help: every constant still has to be rounded to a whole unit, and that rounding (up to ±0.5 unit) is about as large
as the halving error it removes (section 10 shows this: "per-stage constants only" is no better than the old design).
Only with the finer Z do accurate constants become possible.

### 7.3 Change 3: rounded shifts

```
Ysh = (Y + 2^(k−1)) >> k  = floor(Y/2^k + 1/2) = Y/2^k rounded to the nearest integer (halves up)
```

Adding half of the shift's weight before shifting turns floor into rounding. The error of each shift is now
between −0.5 and +0.5 with a mean of only +1/2^(k+1) (+0.016 at k = 5), instead of a mean of −0.5: the bias of
section 6.3 is gone. In hardware this is a constant 2^(k−1) added in the same adder (or a carry-in), so it costs
almost nothing.

**Examples** at k = 5 (2^(k−1) = 16):

| value v | exact v/32 | old: v >> 5 | new: (v + 16) >> 5 |
|---|---|---|---|
| −37 | −1.15625 | −2 | −1 |
| −48 | −1.5 | −2 | −1 (a half rounds up) |
| 51,418 | 1606.81 | 1606 | 1607 |
| 1,046,632 | 32707.25 | 32707 | 32707 |

(The last two are the shifts of stage 5 in example 1.)

## 8. Worked example 1: phase 12345, stage by stage, new and old

From sections 2 and 3: P = 12345 (4.23830°), sector 0, slice 1, fine angle 4153 units of P (1.42580°). ROM start
vector X0 = 1,046,632, Y0 = 51,418 (at 2.8125°, times K). Target: X = 1,045,708, Y = 77,495.

### 8.1 The new butterfly

Z0 = 4153 · 8 = 33,224. Each row is one stage: the values *entering* the stage, the direction (+ when Z ≥ 0), the
two rounded shifts, and the constant.

| k | X in | Y in | Z in | dir | Ysh = (Y+2^(k−1))>>k | Xsh = (X+2^(k−1))>>k | constant |
|---|---|---|---|---|---|---|---|
| 5 | 1,046,632 | 51,418 | 33,224 | + | 1,607 | 32,707 | 41,708 |
| 6 | 1,045,025 | 84,125 | −8,484 | − | 1,314 | 16,329 | 20,859 |
| 7 | 1,046,339 | 67,796 | 12,375 | + | 530 | 8,175 | 10,430 |
| 8 | 1,045,809 | 75,971 | 1,945 | + | 297 | 4,085 | 5,215 |
| 9 | 1,045,512 | 80,056 | −3,270 | − | 156 | 2,042 | 2,608 |
| 10 | 1,045,668 | 78,014 | −662 | − | 76 | 1,021 | 1,304 |
| 11 | 1,045,744 | 76,993 | 642 | + | 38 | 511 | 652 |
| 12 | 1,045,706 | 77,504 | −10 | − | 19 | 255 | 326 |
| 13 | 1,045,725 | 77,249 | 316 | + | 9 | 128 | 163 |
| 14 | 1,045,716 | 77,377 | 153 | + | 5 | 64 | 81 |
| 15 | 1,045,711 | 77,441 | 72 | + | 2 | 32 | 41 |
| 16 | 1,045,709 | 77,473 | 31 | + | 1 | 16 | 20 |
| 17 | 1,045,708 | 77,489 | 11 | + | 1 | 8 | 10 |
| 18 | 1,045,707 | 77,497 | 1 | + | 0 | 4 | 5 |
| out | **1,045,707** | **77,501** | −4 | | | | |

Stage 5 in full: Z = 33,224 ≥ 0, so rotate +a_5:

```
Ysh = (51,418 + 16) >> 5 = 51,434 >> 5 = 1,607        (51,418/32 = 1606.81)
Xsh = (1,046,632 + 16) >> 5 = 32,707                    (1,046,632/32 = 32707.25)
X   = 1,046,632 − 1,607  = 1,045,025
Y   = 51,418 + 32,707    = 84,125
Z   = 33,224 − 41,708    = −8,484                       (overshot: stage 5's 1.7899° > 1.42580°)
```

Stage 6 sees Z < 0 and rotates back by a_6 = 0.8952°, and so on. Z hops around 0 with ever smaller steps:
33,224 → −8,484 → 12,375 → 1,945 → −3,270 → ... → 1 → −4.

Result: X = 1,045,707 (error −1 LSB), Y = 77,501 (error **+6 LSB**).

### 8.2 The old butterfly on the same phase

Z0 = 4153 (units of P), constants 5213, 2607, 1303, ...; shifts truncate:

| k | X in | Y in | Z in | dir | Ysh = Y>>k | Xsh = X>>k | constant |
|---|---|---|---|---|---|---|---|
| 5 | 1,046,632 | 51,418 | 4,153 | + | 1,606 | 32,707 | 5,213 |
| 6 | 1,045,026 | 84,125 | −1,060 | − | 1,314 | 16,328 | 2,607 |
| 7 | 1,046,340 | 67,797 | 1,547 | + | 529 | 8,174 | 1,303 |
| 8 | 1,045,811 | 75,971 | 244 | + | 296 | 4,085 | 652 |
| 9 | 1,045,515 | 80,056 | −408 | − | 156 | 2,042 | 326 |
| 10 | 1,045,671 | 78,014 | −82 | − | 76 | 1,021 | 163 |
| 11 | 1,045,747 | 76,993 | 81 | + | 37 | 510 | 81 |
| 12 | 1,045,710 | 77,503 | 0 | + | 18 | 255 | 41 |
| 13 | 1,045,692 | 77,758 | −41 | − | 9 | 127 | 20 |
| 14 | 1,045,701 | 77,631 | −21 | − | 4 | 63 | 10 |
| 15 | 1,045,705 | 77,568 | −11 | − | 2 | 31 | 5 |
| 16 | 1,045,707 | 77,537 | −6 | − | 1 | 15 | 3 |
| 17 | 1,045,708 | 77,522 | −3 | − | 0 | 7 | 1 |
| 18 | 1,045,708 | 77,515 | −2 | − | 0 | 3 | 1 |
| out | **1,045,708** | **77,512** | −1 | | | | |

Result: X = 1,045,708 (error 0), Y = 77,512 (error **+17 LSB**).

At stage 12 Z is exactly 0, yet the stage must still rotate (+41 units), and the remaining stages bring Z back
towards 0 using constants such as "1" for stage 17 (true 1.27) and "1" for stage 18 (true 0.64): each of them is
wrong by about a third of a unit, 2 LSB of output.

### 8.3 Where each error comes from

The result can be split into (a) the error of the **total angle** actually rotated, Σ ±atan(2^−k), against the
fine angle, and (b) the error of the **arithmetic** (the shifts), by also rotating the same start vector by that
same total angle in exact (floating-point) arithmetic:

| | angle error | its effect on Y | arithmetic error in X / Y | Y result vs target |
|---|---|---|---|---|
| old | +1.98 units of P (1.18e-5 rad) | about +12.4 LSB | +0.08 / +4.11 LSB | +17 |
| new | +0.70 units of P (4.2e-6 rad) | about +4.4 LSB | −1.51 / +1.09 LSB | +6 |

(The ROM's own rounding of the start vector and the final rounding to an integer make up the rest.) Both parts
shrink: the angle error by a factor 2.8 (finer Z, better constants), the arithmetic error in Y by a factor 3.8
(rounded shifts).

## 9. Worked example 2: an odd sector (a negative fine angle)

P = 136,072 = 2^17 + 5000 = 46.7166°. Sector 1 (45°–90°, bit0 = 1), slice bits 0, fine 5000.

1. Odd sector: the slice is mirrored, 0 ^ 0xF = 15, and the tables exchanged: X0 = Ytable[15] = 703,722,
   Y0 = Xtable[15] = 776,438. That is the vector at 90° − 42.1875° = **47.8125°** (times K).
2. The fine angle is measured from there backwards: 5000 − 8192 = **−3192 units of P** = −1.0959°;
   47.8125° − 1.0959° = 46.7166°, the wanted angle.
3. New: Z0 = 5000 · 8 − 2^16 = 40,000 − 65,536 = **−25,536** (old: 5000 − 8192 = −3192). The first stage sees
   Z < 0 and rotates by −a_5.
4. bit1 = 0 and bit2 = 0: no swap, no sign change at the end.

| k | X in | Y in | Z in | dir |
|---|---|---|---|---|
| 5 | 703,722 | 776,438 | −25,536 | − |
| 6 | 727,986 | 754,447 | 16,172 | + |
| 7 | 716,198 | 765,822 | −4,687 | − |
| ... | | | | |
| 18 | 718,916 | 763,330 | 9 | + |
| out | **718,913** | **763,333** | 4 | |

Target: round(2^20 cos 46.7166°) = 718,911, round(2^20 sin 46.7166°) = 763,334. New error +2 / −1 LSB; the old
butterfly gives 718,912 / 763,332, error +1 / −2 LSB. On this phase both are good: one phase proves little, which
is why section 10 looks at all of them.

## 10. Which change does what: the statistics

Error = output − round(2^20 · cos) (X) or − round(2^20 · sin) (Y), in LSB. "max" = the largest |error| of X / Y;
"sd" = standard deviation of the error of X / Y; the mean is 0 in every case (over all phases the eight sectors'
errors cancel). Two sets of phases:

- **all**: every one of the 2^20 = 1,048,576 phases;
- **run**: the 71,715 phases of Cordic3's default run (frequency word 0x75075075, the phase = bits 35..16 of a
  36-bit accumulator, `Accum20.swift`).

Each row switches on only the changes named (`models/cordic/butterfly_model.py`):

| changes on | all: max X / Y | all: sd X / Y | run: max X / Y | run: sd X / Y |
|---|---|---|---|---|
| none (old, Cordic2b) | 28 / 28 | 5.48 / 5.48 | 9 / 11 | 3.98 / 4.14 |
| change 1 only (Z bits) | 18 / 18 | 3.64 / 3.64 | 9 / 10 | 3.72 / 3.34 |
| change 2 only (constants) | 25 / 25 | 5.51 / 5.51 | 15 / 12 | 5.84 / 4.75 |
| change 3 only (rounding) | 30 / 30 | 5.61 / 5.61 | 12 / 13 | 4.30 / 4.88 |
| changes 1 + 2 | 13 / 13 | 2.72 / 2.72 | 6 / 6 | 2.62 / 2.98 |
| **all three (new, Cordic3)** | **8 / 8** | **2.02 / 2.02** | **4 / 5** | **1.58 / 2.28** |

Over all phases, |X error| ≤ 2 LSB for 78.4 % of the phases with the new butterfly, 42.5 % with the old.

What the table says:

1. **The angle resolution comes first.** Change 1 alone gives the largest single improvement (sd 5.48 → 3.64).
2. **Better constants are useless without it.** Change 2 alone gives sd 5.51: rounded to whole units of P, exact
   arctangents are no better than halved ones (section 7.2). With change 1 they bring sd from 3.64 to 2.72.
3. **Rounding the shifts only shows once the angle errors are small.** Change 3 alone gives 5.61: its ±0.5 LSB per
   shift is hidden under the 6.28-LSB angle steps. Added last, it takes sd from 2.72 to 2.02 and the largest error
   from 13 to 8.

That is the philosophy of the update: **find the largest error source, and remember that a fix to a smaller one
cannot be seen (or even helps nothing) until the larger ones are gone.** The Z register, not the X/Y datapath,
was the coarsest part of the design; making it finer let the other two improvements work.

The commit message of 5ac6858 quotes, for the same default run, new max 5/5, sd 1.84/1.82 and old 8/9, sd 3.77/4.06;
the model above gives 4/5, 1.58/2.28 and 9/11, 3.98/4.14 on the whole output file. The difference was not traced
(it may come from which output lines were compared: the run's comment says to "delete first T lines").

## 11. What still limits the accuracy

With the three changes, the remaining errors are:

1. **The residual angle.** After stage 18, up to about one last constant (5 units of Z, 5/8 unit of P) can be left
   in Z: 0.785 LSB per unit of Z, up to about 4 LSB of output. In example 1 the residual is −4 units of Z (about
   3 LSB).
2. **The ROM's rounding** of the start vector: ±0.5 LSB.
3. **The rounding of the 28 shifts** (14 stages, X and Y): each within ±0.5 LSB, now without bias.

The residual angle is now the largest. Ways to reduce it (not tried; each needs its own evaluation): more stages
(each halves the residual), or a final correction of X and Y by the residual Z (a small multiplication).

## 12. Reproducing the numbers

From the CarrySave root (`vy` = `/home/Dropbox/programming/Python/lib/venv312/bin/python3`):

```
vy models/cordic/butterfly_model.py
```

prints the "all phases" rows of section 10 (about 2 s). The functions `run(P, zbits, per_stage, rnd, trace)`,
`consts(zbits, per_stage)` and `ideal(P)` give the traces of sections 8 and 9 and the constant table of section 7.2;
`run(P, trace=[])` fills the list with one dict per stage (X, Y, Z, Xsh, Ysh, direction, constant). The Swift
program itself: `swift run Cordic3 [FREQ N [PATH]]` in `/home/Dropbox/programming/Swift/TwosCmplt` writes X and Y
per sample to PATH (default `tools/Cordic3.dat`).
