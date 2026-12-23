# The 24-bit sine and cosine generator: `models/cordic/radix16b_model.py`

How the program computes a cosine and a sine with 23 bits after the binary point, from the idea down to every line.

- [How to run it, and how to step through it in the debugger](#how-to-run-it-and-how-to-step-through-it-in-the-debugger)

1. [The calculation in short](#1-the-calculation-in-short)
2. [What every subroutine does](#2-what-every-subroutine-does)
3. [The angle, and stage 1](#3-the-angle-and-stage-1)
4. [Stage 2 and its length correction](#4-stage-2-and-its-length-correction)
5. [Stepping through the example in the debugger](#5-stepping-through-the-example-in-the-debugger)
6. [Words and symbols](#6-words-and-symbols)
7. [Line by line](#7-line-by-line)

One example is used everywhere: **phase P = 1693607**. Every number given for it is the value of the variable of that name in the
program, unless it is marked "by hand".

This generator is "version C", chosen on 2026-12-17. It is the 24-bit successor of the generator in
`models/cordic/radix16_model.py`, which is explained in `docs/radix16_model.md`. This document can be read without that one.

## How to run it, and how to step through it in the debugger

In a terminal, go to the project folder first; the program is always started from there:

    cd /home/Dropbox/programming/Python/CarrySave

**To step through the example in the debugger:**

    vy models/cordic/radix16b_model.py 1693607 --debug

`vy` is your alias for the project's Python, 1693607 is the phase (the input angle), and `--debug` starts the debugger. The program first
prints every step of the calculation with its numbers. Then it stops before the first line of `run` and shows `(Pdb)`, which
means that the debugger is waiting for you to type a command:

| Type | Effect |
|---|---|
| `n` | run the line marked `->` and go to the next one |
| `s` | step into the subroutine called on this line |
| `c` | continue to the next stop: the start of `angle`, `stage1` or `stage2` |
| `p X0, Y0` | print variables, here X0 and Y0 |
| `q` | quit |

**To go straight to stage 2**, name the subroutine to stop in, then type `c` once:

    vy models/cordic/radix16b_model.py 1693607 --debug --stops stage2

**To print the steps without the debugger**, leave out `--debug`:

    vy models/cordic/radix16b_model.py 1693607

**To measure the generator** (range of the results, and the purity of the output tone), give no phase:

    vy models/cordic/radix16b_model.py

Any phase from 0 to 16777215 can be used in place of 1693607. Section 5 has a route through the example: what to type at each stop, and
the numbers you should then see.

## 1. The calculation in short

The input is a phase P: a whole number from 0 to 16777215, where 2^24 = 16777216 is a full turn. (In the circuit P is the top 24 bits of
a 36-bit accumulator, a counter that moves on by a fixed amount at each clock.) The outputs are X = cos and Y = sin of that
angle, stored as whole numbers in which 2^23 = 8388608 stands for 1.0.

A table of all 16777216 answers would be far too large. So the program looks up a nearby point and rotates it twice:

| Step | What happens | Example, P = 1693607 = 36.34086° |
|---|---|---|
| **Table** | Each eighth of a turn is cut into 16 slices. Look up cos and sin of the middle of the slice. | slice 12, middle 35.15625°: X0 = 6858369, Y0 = 4830209 |
| **Angle** | How far is P from the slice's middle (z)? Choose the stage 1 rotation (d); what it does not cover is left for stage 2 (r). | z = 55207 (1.18461°), d = 5 (1.11913°), r = 2397 (0.06549°) |
| **Stage 1** | Rotate by one of 13 fixed angles, d = -6 ... 6. | X1 = 6762722, Y1 = 4963242 |
| **Stage 2** | Rotate by r, at most 0.122° either way, and take off the length that this rotation adds. | X2 = 6757047, Y2 = 4970968 |
| **Signs** | Negate X or Y for the other parts of the turn. | X3 = 6757047, Y3 = 4970968 |

The three angles add up: 35.15625° + 1.11913° + 0.06549° = 36.34087°, the phase's angle apart from the rounding of these numbers.

The exact values are 6757072.82 and 4970986.94, so the results are 25.82 and 18.94 too small. That is deliberate: the table is made 32
units too small (`headroom`, section 4.3), and 32 x cos = 25.78, 32 x sin = 18.96. It makes the output tone weaker by 4 parts in a million,
and adds no other frequency.

### 1.1 The idea of stage 1: choose the sine first

To rotate a point (X, Y) by an angle θ, you need two numbers, sin θ and cos θ:

    X' = X cos θ - Y sin θ
    Y' = Y cos θ + X sin θ

Normally you start with θ and calculate its sine and cosine. Stage 1 goes the other way: it **chooses the sine first**, and the angle
follows from it. The sine is d/256, with d a whole number from -6 to 6. For d = 5, as in the example:

| Step | Calculation | Used for |
|---|---|---|
| 1. Choose the sine | sin θ = 5/256 = 0.01953125 | rotating the point |
| 2. The cosine follows | cos θ = sqrt(1 - 0.01953125²) = 0.99980925 | rotating the point |
| 3. The angle follows | θ = arcsin(0.01953125) = 1.11913° | working out how much angle is left |

**Why choose the sine first?** Multiplying by 5/256 is easy in hardware: 5Y/256 = (4Y + Y)/256, which is two shifted copies of Y. A freely
chosen angle would give an awkward sine that needs a full multiplier.

**Why is the angle needed at all?** Only to know what stage 2 must still do: 1.18461° - 1.11913° = 0.06548°.

### 1.2 The idea of stage 2: correct the length afterwards

The angle r that is left is very small, so its sine is almost exactly r itself (in radians), and its cosine is almost exactly 1. Stage 2
therefore multiplies by r and leaves the cosine out:

    X' = X - r Y
    Y' = Y + r X

Leaving out the cosine makes the point slightly too long, by the factor sqrt(1 + r²) ≈ 1 + r²/2. At the largest r this is
19 units of 2^-23. A 20-bit result hardly shows it: 19 units of 2^-23 are 2.4 units of 2^-20. A 23-bit result does.

So stage 2 also **subtracts a small part of the coordinate itself**, g X / 2^23. g is one of four numbers, 0, 4, 8 or 16, chosen from the
size of r. Each is a power of two or zero, so this costs one more shifted copy and no multiplier. Section 4 shows how g is found.

**Why not calculate r²/2?** It would need a second multiplier, for a number that is never more than 19.

### 1.3 What is different from the 20-bit generator

| | 20-bit, `radix16_model.py` | 24-bit, this program | Why |
|---|---|---|---|
| phase bits | 20 | 24 | with 20 the phase steps alone cause the largest unwanted tone, at -120.4 dB below the wanted one, whatever the width of X and Y |
| bits after the point, X and Y | 20 | 23 | the adders already had 23 and rounded 3 of them away |
| stage 2 | rotation | rotation and length correction g | the growth is now visible in the result |
| negation | exact, -v | inverted bits, -v - 1 | saves an adder; the results are about half a unit low, so this is the symmetrical choice (section 4.4) |

The measured result is a largest unwanted tone of -138.7 dB relative to the wanted one, against -120.4 dB. Both are in
`docs/cordic_evaluation.md`, section "24 bits", with the cost.

## 2. What every subroutine does

In the order of the file. "Hardware" marks the ones that describe the circuit; the others measure or display.

**The tables and the angle**

- `tables` (line 30), hardware (two fixed tables). Computes the 16 X0 and 16 Y0 entries: cosine and sine of the middle of each slice, in units
  of 2^-23. Both are made slightly smaller: by `headroom`, so that no result reaches 1.0, and by 3.5 units, so that the length errors that
  stage 2 leaves lie equally on both sides of zero. In the circuit these are LOOK_UP_X0C24 and LOOK_UP_Y0C24.
- `angle` (line 41), hardware. Everything about the angle, from the lowest 17 bits of P (`fine`). It finds z, the signed distance from the
  slice's middle; picks |d| by comparing the top 7 bits of z with six thresholds; converts z to units of 2^-21 rad with five shifted
  copies; and subtracts the stage 1 angle. Returns |d|, the sign of d, and r, the angle left for stage 2. In the circuit: CORDIC_ANGLEB.

**The two rotations**

- `stage1` (line 58), hardware. One output of stage 1. `main` is the coordinate being calculated and `other` the other one. It adds to `main` two
  copies of `other` (together d/256 of it) and subtracts three copies of `main` (together d²/2^17 of it, the cosine). Called twice,
  for X1 and for Y1. In the circuit: CORDIC_ROT1B.
- `stage2` (line 71), hardware. One output of stage 2. It cuts r into 7 digits from -2 to 2, adds one shifted copy of `other` for each digit, and
  subtracts the length correction. Called twice, for X2 and for Y2. In the circuit: CORDIC_RECODEB makes the digits and
  CORDIC_ROT2B does the rest.

**The whole calculation**

- `run` (line 89), hardware. From accumulator value to X and Y: takes the top 24 bits, splits them into eighth of a turn, slice and fine angle,
  reads the tables, exchanges X and Y where needed, calls `angle`, `stage1` and `stage2`, and puts the final signs on. It works on one value or
  on a whole array of them. If it is given a dictionary `info`, it notes the smallest and largest result before the signs.
  In the circuit: CORDIC6.

**Measurements**

- `spectrum` (line 112). How pure the output tone is. It removes the wanted tone from X + jY and returns the largest unwanted tone (spur) that
  remains, and the ratio of the wanted power to all the rest (SNR).
- `report` (line 124). What runs when no phase is given: the range of the results over 4194304 random phases, with an error if one does not fit;
  then `spectrum` at the three frequencies in the YAML file.

**The program**

- `main` (line 138). Reads the command line and calls `report`, or prints the steps of one phase and starts the debugger. Both of those are in
  `lib/step_by_step.py`, which is explained in `docs/step_by_step.md`.

Everything is calculated with whole numbers that are wide enough never to overflow. The circuit has fixed widths: 24-bit buses and adder rows.
`tools/cordic24_check.py` compares the two, for all 16777216 phases with its option `--all`: on 2026-12-17, 0 differed.

## 3. The angle, and stage 1

### 3.1 Choosing d

z is the distance from the slice's middle in phase steps of 2π/2^24 rad. One step of d turns by about 1/256 rad, which is
2^24 / (2π x 256) = 10430.4 phase steps. d should be z / 10430.4, rounded. `zt` is z / 1024, so that is zt / 10.19, and d changes
halfway between whole numbers:

    0.5 x 10.19 = 5.1    15.3    25.5    35.7    45.8    56.0

Rounded these are the `thresholds`: 5, 15, 25, 36, 46, 56. |d| is the number of thresholds that the size of zt has reached. d need not be
the perfect choice: whatever it leaves over goes to stage 2. That is why 7 bits of z are enough here although z has 17.

### 3.2 From phase steps to radians

Stage 2 multiplies by r, so r must be in radians, in units of 2^-21 rad. One phase step is 2π/2^24 rad = 0.785398 of these units. The
program uses 3217/4096 = 0.785400, because 3217 is a sum of five powers of two:

    3217 = 2048 + 1024 + 128 + 16 + 1

Five shifted copies of z then do the multiplication. They are kept with 10 bits after the point (`RF`), i.e. 1024 times larger, so that
little is lost in the shifts: 3217/4096 x 1024 = 3217/4 = 512 + 256 + 32 + 4 + 1/4. These are the `shifts` 9, 8, 5, 2 and -2.

### 3.3 The angle of the example, by hand

1. The lowest 17 bits of P: 1693607 - 12 x 131072 = 120743. The slice's middle is at 65536, so z = 120743 - 65536 = **55207**.
2. zt = 55207 / 1024, rounded down = **53**. Not negative, so neg = 0 and m = 53.
3. 53 has reached 5, 15, 25, 36 and 46, but not 56: mag = **5**, so d = +5.
4. z in units of 2^-21 rad: 55207 x 3217/4096 = 43359.60.
5. The stage 1 angle for d = 5 is arcsin(5/256) = 0.01953249 rad; times 2^21 and rounded, a = **40963**. The program makes it as 8192 x 5 + 3,
   where the 3 comes from the short list `EXTRA`.
6. Left for stage 2: 43359.60 - 40963 = 2396.60, rounded r = **2397**.

In the program, the five rows add up to 44400229, and `const` = -(40963 x 1024) + 512 = -41945600. Their sum is `total` = 2454629;
divided by 1024 and rounded down it is 2397. The 512 is half a unit, which turns rounding down into rounding to the nearest.

### 3.4 Stage 1 of the example, by hand

With sin θ = d/2^8 and cos θ = sqrt(1 - d²/2^16) ≈ 1 - d²/2^17:

    X1 = X0 - d Y0 / 2^8 - d² X0 / 2^17
    Y1 = Y0 + d X0 / 2^8 - d² Y0 / 2^17

The step sqrt(1 - u) ≈ 1 - u/2 is very accurate for small u: the error is at most 0.32 units of 2^-23, at |d| = 6. It is made because
1 - d²/2^17 needs only shifts and subtractions, while a square root would be hard to build. For the example:

    X1 = 6858369 - 5 x 4830209 / 256 - 25 x 6858369 / 131072
       = 6858369 - 94340.02 - 1308.13                         = 6762720.85
    Y1 = 4830209 + 5 x 6858369 / 256 - 25 x 4830209 / 131072
       = 4830209 + 133952.52 - 921.29                         = 4963240.23

### 3.5 The same, as the hardware does it

There is no multiplier. d and d² are built from powers of two, each of which is only a shift:

| \|d\| | d = a + b (or a - b) | d² = sq1 + sq2 + sq3 |
|---|---|---|
| 0 | 0 | 0 |
| 1 | 1 | 1 |
| 2 | 2 | 4 |
| 3 | 4 - 1 | 1 + 8 |
| 4 | 4 | 16 |
| **5** | **4 + 1** | **1 + 8 + 16** |
| 6 | 4 + 2 | 4 + 32 |

| Row | Variable | Formula | For X1 | For Y1 |
|---|---|---|---|---|
| the coordinate | `main` | | 6858369 | 4830209 |
| 4 x other / 2^8 | `turn_a` | 4 x 4830209 / 256; 4 x 6858369 / 256 | -75472 | +107162 |
| 1 x other / 2^8 | `turn_b` | 4830209 / 256; 6858369 / 256 | -18868 | +26790 |
| 1 x main / 2^17 | `row_sq1` | main / 131072 | -52 | -36 |
| 8 x main / 2^17 | `row_sq2` | 8 x main / 131072 | -418 | -294 |
| 16 x main / 2^17 | `row_sq3` | 16 x main / 131072 | -837 | -589 |
| **Sum** | `result` | | **X1 = 6762722** | **Y1 = 4963242** |

Each row is rounded down before it is added or subtracted. This is why the results are 1 to 2 units away from those by hand. These errors
change irregularly from phase to phase, and are part of the noise in the measured SNR.

**Unlike the 20-bit generator, nothing is rounded at the end of a stage:** the rows and the result have the same 23 bits after the point.

## 4. Stage 2 and its length correction

### 4.1 The method

    X2 = X1 - r Y1 / 2^21 - g X1 / 2^23
    Y2 = Y1 + r X1 / 2^21 - g Y1 / 2^23

The middle term is the rotation (section 1.2) and the last one the length correction.

r can be any of thousands of values, so here a real multiplication is needed. One row per bit of r would take 14 rows. **Booth recoding**
halves that: r is cut into 7 digits, each -2, -1, 0, 1 or 2, where digit i is worth 4^i. Each digit needs only a shift and perhaps a
subtraction. Digit i is found from three neighbouring bits of r:

    digit i = r[2i-1] + r[2i] - 2 r[2i+1]          (r[-1] counts as 0)

For r = 2397 = 00 10 01 01 01 11 01 in binary, the digits (`digs`, lowest first) are 1, -1, 2, 1, 1, -2, 1:

    1 - 1 x 4 + 2 x 16 + 1 x 64 + 1 x 256 - 2 x 1024 + 1 x 4096 = 2397

### 4.2 How g is found

The point grows by the factor 1 + ρ²/2, where ρ is the angle in radians, ρ = r / 2^21. In units of 2^-23 (and for a point of length 1) the growth is

    (r / 2^21)² / 2 x 2^23 = r² / 2^20

The circuit does not need r exactly for this. It uses `step`, the size of r divided by 256 and rounded down, which is 0 to 17 because |r| is at
most 4471. In the middle of a step r = 256 (step + 1/2), so the growth there is (step + 1/2)² / 16:

| step | growth, 2^-23 | g | growth left |
|---|---|---|---|
| 0 to 7 | 0.02 to 3.52 | 0 | 0.02 to 3.52 |
| 8 to 11 | 4.52 to 8.27 | 4 | 0.52 to 4.27 |
| 12 to 15 | 9.77 to 15.02 | 8 | 1.77 to 7.02 |
| 16, 17 | 17.02, 19.14 | 16 | 1.02, 3.14 |

**What is left lies between 0.02 and 7.02 units.** Half of the sum of these two, 3.52, is taken off the table beforehand (`centre`, line 34). So the length
is wrong by at most about 3.5 units of 2^-23 either way, instead of 9.6 without g.

**Why these values of g, and not better ones?** A finer choice was tried: the largest unwanted tone went from -138.7 to -141.3 dB. It
was not chosen: -138.7 dB is already 18 dB better than the 20-bit generator.

### 4.3 Why the table is made smaller

With one sign bit and 23 bits after the point, the largest number that fits is 8388607, one unit less than 1.0. Near 0° the cosine is
almost 1.0, and an error of a few units upwards would not fit: it would become -1.0. So all table values are multiplied by 1 - 4/2^20
(`headroom: 4` in the YAML file), which is 32 units of 2^-23. The largest result over all phases is then 8388576.

### 4.4 The -1 in stage 2, and the inverted signs

Inverting all bits of a number t gives -t - 1. To subtract a row the circuit inverts it and adds 1. For the correction row this 1 is left
out on purpose, so the result is 1 unit lower. That is the `- 1` on line 84.

With it, each result is about half a unit too low on average. Then inversion is the right way to change the sign: if the stored number is v and the
true value is v + 1/2, then the true negative is -v - 1/2, and the stored -v - 1 is again half a unit below it. An exact -v would be half
a unit above it, so the two halves of the turn would differ.

### 4.5 The example, by hand

step = 2397 / 256, rounded down = **9**, so g = **4**. The growth is 2397² / 2^20 = 5.48 units, of which 1.48 are left.

    X2 = 6762722 - 2397 x 4963242 / 2097152 - 4 x 6762722 / 8388608
       = 6762722 - 5672.88 - 3.22                                    = 6757045.90
    Y2 = 4963242 + 2397 x 6762722 / 2097152 - 4 x 4963242 / 8388608
       = 4963242 + 7729.65 - 2.37                                    = 4970969.28

### 4.6 The same, as the hardware does it

A row's size is |digit| x 4^i x other / 2^21, rounded down. A positive digit's row is subtracted for X2 and added for Y2:

| i | Digit | Digit x 4^i | Row for X2 (from Y1 = 4963242) | Row for Y2 (from X1 = 6762722) |
|---|---|---|---|---|
| | | `main` | 6762722 | 4963242 |
| 0 | 1 | 1 | -2 | +3 |
| 1 | -1 | -4 | +9 | -12 |
| 2 | 2 | 32 | -75 | +103 |
| 3 | 1 | 64 | -151 | +206 |
| 4 | 1 | 256 | -605 | +825 |
| 5 | -2 | -2048 | +4846 | -6604 |
| 6 | 1 | 4096 | -9693 | +13208 |
| | | `gain_row`, subtracted | -3 | -2 |
| | | the missing +1 | -1 | -1 |
| | | **Sum** (`result`) | **X2 = 6757047** | **Y2 = 4970968** |

In the debugger `gain_row` is shown as a positive number, 3 and 2; line 84 subtracts it.

## 5. Stepping through the example in the debugger

Run these from `/home/Dropbox/programming/Python/CarrySave`. Put the printed steps (section 5.3) in one window and the debugger in another.

### 5.1 Debugger commands

| Type | Effect |
|---|---|
| `n` | run this line, go to the next |
| `s` | step into the subroutine called on this line |
| `c` | continue to the next stop |
| `un` | go on until a later line: leaves a loop (your alias in `.pdbrc` for `until`) |
| `r` | run to the end of this subroutine |
| `p sl, X0, Y0` | print variables |
| `a` | print the inputs of this subroutine |
| `l` | show the program around this line |
| `q` | quit |

The arrow `->` marks the line that runs **next**, so a variable can be printed only after its line has been passed. Numbers are
shown with their type: `np.int64(5)` and `array(5)` both mean 5. The variable `r`, and others with one letter, must be printed with
`p`, because the letter alone is a command.

### 5.2 A route through the example

Start with `vy models/cordic/radix16b_model.py 1693607 --debug`. The stops are the start of `run`, `angle`, `stage1` (twice: X1, Y1)
and `stage2` (twice: X2, Y2).

| At | Type | You should see |
|---|---|---|
| `run`, line 91 | `n` eight times | the arrow at line 99 |
| line 99 | `p sl, fine, swap, X0, Y0` | 12, 120743, 0, 6858369, 4830209 |
| | `c` | the arrow at line 43, the start of `angle` |
| `angle`, line 43 | `n` four times, then `p z, zt, neg, m` | 55207, 53, 0, 53 |
| line 47 | `un`, then `p mag` | 5 |
| line 48 | `un`, `un`, then `p shifts, rows` | 9, 8, 5, 2, -2 and 28265984, 14132992, 1766624, 220828, 13801 |
| line 50 | `n`, `n`, then `p a, const` | 40963, -41945600 |
| line 52 | `un`, `n`, then `p total, r` | 2454629, 2397 |
| | `c` | line 60, the start of `stage1` for X1 |
| `stage1`, line 60 | `n` five times, then `p row_a, row_b, sub_b, turn_a, turn_b` | 75472, 18868, 1, -75472, -18868 |
| line 65 | `r`, then `p row_sq1, row_sq2, row_sq3, result` | 52, 418, 837, 6762722 = X1 |
| | `c`, `r`, then `p result` | 4963242 = Y1 |
| | `c` | line 73, the start of `stage2` for X2 |
| `stage2`, line 73 | `n`, `n`, `un`, then `p digs` | the digits 1, -1, 2, 1, 1, -2, 1 |
| line 76 | `n` four times, then `p i, dig, size, minus` | 0, 1, 2, True: digit 0 is 1, its row is 2 and is subtracted |
| | `r`, then `p rows` | -2, 9, -75, -151, -605, 4846, -9693 |
| | `p step, g, gain_row, result` | 9, 4, 3, 6757047 = X2 |
| | `c`, `r`, then `p result` | 4970968 = Y2 |

### 5.3 What the program prints for the example

<!-- output: 1693607 -->
```
Phase P = 1693607 of 16777216 = 36.34086 degrees. The names are the program's variables; compare them in the debugger.

run (line 89): split the phase and read the tables

        s0 =            0   bit 21: odd eighth of the turn
        s1 =            0   bit 22: odd quarter
        s2 =            0   bit 23: second half
        sl =           12   table slice
      fine =       120743   lowest 17 bits: place inside the slice
      swap =            0   1 = X and Y exchanged
        X0 =      6858369   cosine of the slice's middle x 2^23
        Y0 =      4830209   sine of the slice's middle x 2^23

angle (line 41): choose d, and find the angle r left for stage 2

         z =        55207   distance from the slice's middle, phase steps
        zt =           53   its top 7 bits
       neg =            0   1 = z is negative
         m =           53   size of zt
       mag =            5   |d|
    shifts = [9, 8, 5, 2, -2]   places each copy of z is shifted left
      rows = [28265984, 14132992, 1766624, 220828, 13801]   the 5 shifted copies of z
         a =        40963   stage 1 angle, units of 2^-21 rad
     const =    -41945600   minus that angle, with 10 more fraction bits, + 512 for rounding
     total =      2454629   sum of the rows and const
         r =         2397   angle left for stage 2, units of 2^-21 rad

stage1 (line 58): X1: main = X0, other = Y0

      main =      6858369   X0
     other =      4830209   Y0
       sub =            1   1 = subtract the d part
     row_a =        75472   a x Y0 / 2^8
     row_b =        18868   b x Y0 / 2^8
     sub_b =            1   1 = subtract row_b
    turn_a =       -75472   row_a with its sign
    turn_b =       -18868   row_b with its sign
   row_sq1 =           52   sq1 x X0 / 2^17
   row_sq2 =          418   sq2 x X0 / 2^17
   row_sq3 =          837   sq3 x X0 / 2^17
    result =      6762722   X1

stage1 (line 58): Y1: main = Y0, other = X0

      main =      4830209   Y0
     other =      6858369   X0
       sub =            0   1 = subtract the d part
     row_a =       107162   a x X0 / 2^8
     row_b =        26790   b x X0 / 2^8
     sub_b =            0   1 = subtract row_b
    turn_a =       107162   row_a with its sign
    turn_b =        26790   row_b with its sign
   row_sq1 =           36   sq1 x Y0 / 2^17
   row_sq2 =          294   sq2 x Y0 / 2^17
   row_sq3 =          589   sq3 x Y0 / 2^17
    result =      4963242   Y1

stage2 (line 71): X2: main = X1, other = Y1

      main =      6762722   X1
     other =      4963242   Y1
       sub =            1   1 = subtract the r part
      digs = [1, -1, 2, 1, 1, -2, 1]   digits of r, lowest first; digit i is worth 4^i
      rows = [-2, 9, -75, -151, -605, 4846, -9693]   one row per digit, with its sign
      step =            9   |r| / 256, rounded down
         g =            4   correction for this step
  gain_row =            3   g x X1 / 2^23
    result =      6757047   X2

stage2 (line 71): Y2: main = Y1, other = X1

      main =      4963242   Y1
     other =      6762722   X1
       sub =            0   1 = subtract the r part
      digs = [1, -1, 2, 1, 1, -2, 1]   digits of r, lowest first; digit i is worth 4^i
      rows = [3, -12, 103, 206, 825, -6604, 13208]   one row per digit, with its sign
      step =            9   |r| / 256, rounded down
         g =            4   correction for this step
  gain_row =            2   g x Y1 / 2^23
    result =      4970968   Y2

run (line 89): put the signs on

        X3 =      6757047   the final X
        Y3 =      4970968   the final Y

Exact cosine and sine x 2^23: 6757072.82, 4970986.94 (the tables are made 32 units small on purpose: headroom)
```

## 6. Words and symbols

| Word | Meaning |
|---|---|
| **phase, P** | The input angle as a whole number from 0 to 16777215. A full turn is 2^24 = 16777216, so P = 4194304 is a quarter turn. |
| **accumulator** | A counter to which a fixed number (the frequency word) is added at each clock. It has 36 bits; the top 24 are the phase. |
| **bit k** | The binary digit worth 2^k. Bit 0 is the lowest. |
| **`v >> n`** | Shift right: divide by 2^n and round down (towards minus infinity, so `-5 >> 1` is -3). |
| **`v << n`** | Shift left: multiply by 2^n. |
| **`a & b`, `a ^ b`, `~a`** | Bit-by-bit AND, XOR (1 where the bits differ) and NOT. `~a` always equals `-a - 1`. |
| **bits after the point, fraction bits** | How a fraction is stored as a whole number. With 23 fraction bits the stored number is the real value times 2^23, so 1.0 is stored as 8388608. |
| **unit of 2^-23** | One step of a stored X or Y: 1/8388608 of 1.0. |
| **LSB** | Least significant bit: the lowest bit, and the size of one step of a number. |
| **row** | One of the numbers being added together in a hardware adder. |
| **table slice** | Each eighth of a turn is cut into 16 equal slices of 2.8125°. The table holds one X and one Y per slice. |
| **radian (rad)** | The unit of angle used by `math.sin` and others. A full turn is 2π rad. |
| **tone** | A single frequency. X + jY, with j the square root of -1, turns at one frequency in one direction, so it should be one tone. |
| **spur** | An unwanted tone in the output. |
| **dB** | A ratio on a logarithmic scale: 20 x log10 of a ratio of sizes, 10 x log10 of a ratio of powers. -120 dB is a millionth of the size. |
| **dBc** | dB relative to the wanted tone (the "carrier"). |
| **SNR** | Signal-to-noise ratio: the power of the wanted tone divided by the power of everything else, in dB. |
| **array** | A numpy array. The input is normally an array of many phases, and each line below works on all of them at once. |

## 7. Line by line

Every line of the program that is not blank. "Example" means P = 1693607.
After an edit of the program, `vy tools/line_doc.py docs/radix16b_model.md models/cordic/radix16b_model.py --update` corrects the line
numbers and the printed example here, and lists the lines whose explanation has to be rewritten.

### 7.1 Description at the top of the file

**1: `"""Bit-exact model of the 24-bit two-stage sine and cosine generator ("version C", designer 2026-12-17): accumulator value in,`**

Starts the file's description (a docstring: text between triple quotes, which Python does not run as code). It says that the program gives
exactly the same bits as the circuit would, for the 24-bit generator called "version C". The input is the accumulator's value.

**2: `signed 24-bit X (cosine) and Y (sine) out. The method is that of models/cordic/radix16_model.py (docs/radix16_model.md):`**

The outputs are X and Y, signed numbers of 24 bits. The method is the one of the 20-bit generator, which has its own document.

**3: `tables, stage 1 (rotate by a digit d), stage 2 (rotate by the small angle r that is left). What is different here:`**

The three steps: read a point from the tables, rotate it by one of a few fixed angles (chosen by the digit d), then by the small angle r that is left.

**4: `  - 24 phase bits instead of 20, and 23 fraction bits instead of 20 on every bus; the adder rows keep the same 23`**

The first difference: the widths. 24 bits of phase, and 23 bits after the point everywhere (section 1.3).

**5: `  - stage 2 subtracts g*main/2^23, which corrects its amplitude growth r*r/2`**

The second difference: the length correction of stage 2 (section 4.2). `main` is the coordinate that is being calculated.

**6: `  - the negative of v is ~v = -v - 1: the result is about half an LSB low, so this is symmetrical`**

The third difference: the sign is changed by inverting the bits (section 4.4).

**7: `Settings and texts: radix16b_model.yaml. Explained: docs/radix16b_model.md. Netlist: dsp/cordic/tst_cordic4.yml, checked by`**

Where the settings and printed texts are, where the program is explained (here), and which file describes the circuit.

**8: `tools/cordic24_check.py. Run from the CarrySave root:`**

The tool that compares this model with the circuit's netlist. The next three lines give the commands, to be typed in the CarrySave folder.

**9: `  vy models/cordic/radix16b_model.py                     range check and output spectrum`**

The first way to run it: no phase. It measures the range and the spectrum (`report`, line 124).

**10: `  vy models/cordic/radix16b_model.py 1693607             every step of one phase, with its numbers`**

The second way: with a phase. It prints every step of that phase.

**11: `  vy models/cordic/radix16b_model.py 1693607 --debug     the same, then the debugger, stopped at the start of each step`**

The third way: the same, and then the debugger.

**12: `Not modelled: clocks, registers and delays."""`**

Lists what is left out: clocks, registers and delays. The triple quotes end the description.

### 7.2 Imports, settings and constants

**13: `import argparse, math, sys`**

Loads three standard Python modules: `argparse` reads the command line, `math` has pi, cos, sin and log10, and `sys` is used on line 20.

**14: `from pathlib import Path`**

Loads `Path`, which represents file and folder names.

**15: `from string import Template`**

Loads `Template`, which fills in text containing `$name` placeholders.

**16: `import numpy as np`**

Loads numpy under the short name `np`. It does arithmetic on whole arrays at once, so millions of phases take only seconds.

**17: `import yaml`**

Loads the module that reads YAML files, the text format of the settings file.

**19: `HERE = Path(__file__).resolve().parent`**

The folder of this file: `/home/Dropbox/programming/Python/CarrySave/models/cordic`.

**20: `sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'lib')]`**

Puts two folders at the front of the list of places where Python looks for modules: this folder (for `radix16_model`) and the project's `lib` folder (for
`step_by_step`). `HERE.parents[1]` is two folders above `HERE`, i.e. CarrySave.

**21: `import radix16_model as r16`**

Loads the 20-bit model under the short name `r16`. Only its constants are used (line 26, line 50 and line 79).

**22: `import step_by_step as sbs`**

Loads the module that prints the steps of one phase and runs the debugger (`docs/step_by_step.md`).

**23: `setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)`**

Defines a small function that replaces each `$name` in a text by the value for `name` in a dictionary.

**24: `CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())`**

Reads `radix16b_model.yaml`, the file with this file's name and the ending `.yaml`, into nested dictionaries and lists.

**25: `PB, FR, RF = CFG['phase_bits'], CFG['frac'], CFG['r_frac']`**

Three shortcuts: `PB` = 24 phase bits, `FR` = 23 bits after the point of X and Y, and `RF` = 10 bits after the point kept while r is calculated.

**26: `ANG, DIG, GAIN = r16.ANG, r16.DIG, np.array(CFG['gain'], dtype=np.int64)`**

Three more. `ANG` holds the angle settings (thresholds, shifts, 14 bits for r) and `DIG` says how to build |d| and d² from powers of two
(section 3.5); both come from the 20-bit model. `GAIN` is this model's own list of g, one entry for each step 0 to 17.

### 7.3 The tables and the angle

**29: `# ---- the tables and the angle ----`**

A comment that marks the start of this part.

#### `tables` (line 30)

**30: `def tables():`**

Starts `tables`. It has no inputs.

**31: `    """X0, Y0: cosine and sine at the 16 slice centres; the amplitude centres the growth that the gain row leaves."""`**

The description: the output is cosine and sine at the middle of the 16 slices, with a length that centres the growth left by g.

**32: `    growth = (np.arange(len(GAIN)) + 0.5)**2 / 16       # r*r/2 in units of 2^-23, at the middle of each step of |r| >> 8`**

`np.arange(18)` is 0, 1, ... 17, the steps of |r|. The line calculates the growth in the middle of each, (step + 1/2)² / 16: 0.02 to 19.14.

**33: `    left = growth - GAIN`**

Subtracts g, one entry per step. `left` is the growth that remains: between 0.02 and 7.02.

**34: `    centre = (left.max() + left.min()) / 2`**

The middle between the largest and the smallest of these, 3.52.

**35: `    amplitude = (1 - centre * 2.0**-23) * (1 - CFG['headroom'] * 2.0**-20)`**

The length of the table's points: 1.0 less 3.52 units of 2^-23, and less `headroom`, 4 units of 2^-20 (section 4.3).

**36: `    c = (np.arange(16) + 0.5) * 2 * math.pi / 128`**

The angles of the 16 slice middles in radians. A slice is 1/128 of a turn; adding 0.5 gives its middle.

**37: `    cosine = np.floor(np.cos(c) * amplitude * 2**FR + 0.5).astype(np.int64)`**

The cosine times the length, times 2^23, rounded to the nearest whole number (adding 0.5 and rounding down). Entry 12 is 6858369.

**38: `    sine = np.floor(np.sin(c) * amplitude * 2**FR + 0.5).astype(np.int64)`**

The same with the sine. Entry 12 is 4830209.

**39: `    return cosine, sine`**

Returns both tables.

#### `angle` (line 41)

**41: `def angle(fine):`**

Starts `angle`. Input: `fine`, the place inside the slice, 0 to 131071.

**42: `    """|d|, sign of d (1 = negative) and r (14 bits, LSB 2^-21 rad) from the 17 fine phase bits."""`**

The description: what is returned, and in which units.

**43: `    z = fine - (1 << (PB - 8))                          # distance from the slice's middle`**

The distance from the slice's middle: subtracts 2^16 = 65536. Example: 120743 - 65536 = 55207.

**44: `    zt = z >> (PB - 14)                                 # its top 7 bits choose d`**

Divides by 2^10 = 1024 and rounds down, which keeps the top 7 bits. Example: 53.

**45: `    neg = (zt < 0).astype(np.int64)`**

1 if zt is negative, else 0. `.astype(np.int64)` turns True and False into 1 and 0.

**46: `    m = np.where(neg == 1, ~zt, zt)`**

The size of zt: zt itself, or its inverted bits if it is negative. `~zt` is -zt - 1, which needs no adder. -1 becomes 0, so both sides of the
middle are treated alike.

**47: `    mag = sum((m >= t).astype(np.int64) for t in ANG['thresholds'])`**

|d|: counts how many of the six thresholds m has reached. Example: 5.

**48: `    shifts = [s + RF - (PB - 20) for s in ANG['z_shifts']]`**

How far each of the five copies of z is shifted: 9, 8, 5, 2 and -2 (section 3.2). The list in the settings is for the 20-bit generator, without extra bits; `RF`
adds 10 places, and `PB - 20` takes off 4 because the phase steps are 16 times smaller.

**49: `    rows = [z << n if n >= 0 else z >> -n for n in shifts]                  # z * 3217/256, in units of r's LSB`**

Makes the five copies. A negative shift means to the right, where the lowest two bits are dropped.

**50: `    a = 8192 * mag + r16.EXTRA[mag]                     # arcsin(|d|/256)`**

The angle of stage 1 in units of 2^-21 rad. `r16.EXTRA` is the list 0, 0, 0, 1, 1, 3, 5 of small corrections from |d| x 8192 to the true arcsin. Example: 40963.

**51: `    const = (np.where(neg == 1, a, -a) << RF) + (1 << (RF - 1))`**

The number to be added for "minus the stage 1 angle": -a, or +a if d is negative, with 10 bits after the point. 2^9 = 512 is added for rounding.

**52: `    total = sum(rows) + const`**

Adds the five copies and this number. Example: 2454629.

**53: `    r = total >> RF`**

Drops the 10 bits after the point. Example: 2397.

**54: `    return mag, neg, r`**

Returns |d|, the sign of d, and r.

### 7.4 The two rotations

**57: `# ---- the two rotations ----`**

A comment that marks the start of this part.

#### `stage1` (line 58)

**58: `def stage1(main, other, mag, sub):`**

Starts `stage1`. Inputs: `main`, the coordinate to calculate; `other`, the other one; `mag` = |d|; and `sub`, 1 if the d part is to be subtracted.

**59: `    """main -/+ d*other/2^8 - d*d*main/2^17; sub = 1: the d part is subtracted."""`**

The description, with the formula of section 3.4.

**60: `    row_a = (DIG['a'][mag] * other) >> 8                # |d| = a + b, or a - b`**

The first copy: `other` times 0, 1, 2 or 4, divided by 256 and rounded down. Example for X1: 4 x 4830209 / 256 = 75472.

**61: `    row_b = (DIG['b'][mag] * other) >> 8`**

The second copy. Example: 4830209 / 256 = 18868.

**62: `    sub_b = sub ^ DIG['b_neg'][mag]`**

Is the second copy subtracted? The same as `sub`, except for |d| = 3 = 4 - 1, where it is the opposite.

**63: `    turn_a = np.where(sub == 1, -row_a, row_a)`**

The first copy with its sign. Example for X1: -75472.

**64: `    turn_b = np.where(sub_b == 1, -row_b, row_b)`**

The second copy with its sign. Example for X1: -18868.

**65: `    row_sq1 = (DIG['sq1'][mag] * main) >> 17            # d*d = sq1 + sq2 + sq3`**

The first of three copies of `main` that make the cosine: sq1 times `main` / 2^17. Example for X1: 52.

**66: `    row_sq2 = (DIG['sq2'][mag] * main) >> 17`**

The second. Example for X1: 418.

**67: `    row_sq3 = (DIG['sq3'][mag] * main) >> 17`**

The third. Example for X1: 837.

**68: `    result = main + turn_a + turn_b - row_sq1 - row_sq2 - row_sq3`**

Adds everything. The three copies for the cosine are always subtracted. Example: 6762722.

**69: `    return result`**

Returns the new coordinate.

#### `stage2` (line 71)

**71: `def stage2(main, other, r, sub):`**

Starts `stage2`. Inputs: `main` and `other` as in `stage1`; `r`, the angle left; and `sub`, 1 if the r part is to be subtracted.

**72: `    """main -/+ r*other/2^21 - g*main/2^23 - 1; sub = 1: the r part is subtracted."""`**

The description, with the formula of section 4.1 and the 1 of section 4.4.

**73: `    n_digs = ANG['r_bits'] // 2                         # 7 digits of 2 bits`**

14 bits in digits of 2 bits: 7 digits. (This is also where the debugger stops; it could not stop well on line 74, which runs again each
time `bit` is used.)

**74: `    bit = lambda k: (r >> k) & 1 if k >= 0 else 0 * r`**

Defines a small function that returns bit k of r. Below bit 0 it returns 0, in the shape of r, so that it also works for arrays.

**75: `    digs = [bit(2 * i - 1) + bit(2 * i) - 2 * bit(2 * i + 1) for i in range(n_digs)]`**

The 7 digits from -2 to 2, lowest first (section 4.1). Example: 1, -1, 2, 1, 1, -2, 1.

**76: `    rows = []`**

Starts with an empty list of rows.

**77: `    for i, dig in enumerate(digs):`**

Goes through the digits. `i` is the digit's number, 0 to 6, and `dig` its value.

**78: `        size = (abs(dig) * other) >> (r16.U - 2 * i)`**

The row's size: |digit| times `other`, shifted right by 21 - 2i, which is the same as times 4^i / 2^21. The result is rounded down. `r16.U` is 21.

**79: `        minus = (dig < 0) ^ (sub == 1)`**

Is this row subtracted? `^` is "one or the other, but not both": a negative digit turns the sign round.

**80: `        rows.append(np.where(minus, -size, size))`**

Adds the row, with its sign, to the list.

**81: `    step = np.where(r < 0, ~r, r) >> 8                  # |r| in steps of 2^-13 rad, 0 to 17`**

The size of r in steps of 256. The inverted bits are used for a negative r, as on line 46. Example: 9.

**82: `    g = GAIN[step]`**

Looks up g for this step. Example: 4.

**83: `    gain_row = (g * main) >> 23`**

The length correction, g times `main` / 2^23, rounded down. Example for X2: 3.

**84: `    result = main + sum(rows) - gain_row - 1            # -1: the gain row is inverted without its +1`**

Adds the seven rows to `main`, and subtracts the correction and the 1 that the circuit leaves out (section 4.4). Example for X2: 6757047.

**85: `    return result`**

Returns the new coordinate.

### 7.5 The whole calculation

**88: `# ---- the whole calculation ----`**

A comment that marks the start of this part.

#### `run` (line 89)

**89: `def run(acc, info=None):`**

Starts `run`. Inputs: `acc`, one or many accumulator values of 36 bits, and optionally `info`, a dictionary to write the range into.

**90: `    """acc: 36-bit accumulator values (numpy array). Returns X, Y, signed, 23 fraction bits."""`**

The description.

**91: `    P = np.asarray(acc, dtype=np.int64) >> (36 - PB)`**

Takes the top 24 of the 36 bits: the phase P.

**92: `    s0, s1, s2 = (P >> (PB - 3)) & 1, (P >> (PB - 2)) & 1, (P >> (PB - 1)) & 1`**

The top three bits say in which eighth of the turn P lies: `s0` (bit 21) is 1 in every second eighth, `s1` (bit 22) in every second quarter and
`s2` (bit 23) in the second half.

**93: `    sl = ((P >> (PB - 7)) & 15) ^ (15 * s0)`**

The next four bits are the slice, 0 to 15. In every second eighth the order is reversed (`^ 15` turns sl into 15 - sl), because the table
covers only 0° to 45°, and 45° to 90° is its mirror image.

**94: `    fine = P & ((1 << (PB - 7)) - 1)`**

The lowest 17 bits: the place inside the slice. Example: 120743.

**95: `    TX, TY = tables()`**

Gets the two tables.

**96: `    swap = s0 ^ s1`**

1 if X and Y have to be exchanged. At 90° minus an angle, cosine and sine change places.

**97: `    X0 = np.where(swap == 1, TY[sl], TX[sl])`**

The starting X: from the cosine table, or from the sine table if exchanged.

**98: `    Y0 = np.where(swap == 1, TX[sl], TY[sl])`**

The starting Y, the other way round.

**99: `    mag, neg, r = angle(fine)`**

Calculates |d|, the sign of d, and r (line 41).

**100: `    d_neg = neg ^ s1                                    # the rotation is reversed when s1 = 1`**

The sign of the rotation. In every second quarter (`s1` = 1) the program works on the mirror image, left to right, of the wanted point. There the angle runs
the other way, so both rotations are reversed. X gets its sign back on line 106.

**101: `    X1 = stage1(X0, Y0, mag, d_neg ^ 1)`**

X1. The formula has a minus sign for X, so a positive d (`d_neg` = 0) is subtracted: `0 ^ 1` is 1.

**102: `    Y1 = stage1(Y0, X0, mag, d_neg)`**

Y1. Here a positive d is added.

**103: `    X2 = stage2(X1, Y1, r, s1 ^ 1)`**

X2. r already has its own sign, so only the mirror image (`s1`) matters. `s1 ^ 1` is 1 in the normal case: subtract.

**104: `    Y2 = stage2(Y1, X1, r, s1)`**

Y2. Here r is added in the normal case.

**105: `    if info is not None: info.update(lo=int(min(X2.min(), Y2.min())), hi=int(max(X2.max(), Y2.max())))`**

If wanted, notes the smallest and the largest result. It is done before the signs, where no result may be negative or reach 2^23.

**106: `    X3 = np.where((s2 ^ s1) == 1, ~X2, X2)`**

The final X. It is negated in the second and third quarter, where exactly one of `s1` and `s2` is 1. `~X2` is -X2 - 1 (section 4.4).

**107: `    Y3 = np.where(s2 == 1, ~Y2, Y2)`**

The final Y. It is negated in the second half of the turn.

**108: `    return X3, Y3`**

Returns the cosine and the sine.

### 7.6 Measurements

**111: `# ---- measurements ----`**

A comment that marks the start of this part.

#### `spectrum` (line 112)

**112: `def spectrum(X, Y, word):`**

Starts `spectrum`. Inputs: the results X and Y of successive clocks, and `word`, the number added to the accumulator at each clock.

**113: `    """Largest spur (dB relative to the tone) and signal-to-noise ratio (dB) of X + jY at frequency word/2^36: the tone is`**

The description. The frequency is word / 2^36 of the clock frequency. The tone is fitted: its size and phase are measured.

**114: `    fitted and subtracted, no window; spurs on a 4 times finer frequency grid."""`**

No window: the samples are not faded in and out, because once the tone has been removed there is nothing left for a window to
keep in place. The 4 times finer grid makes sure that a spur between two frequencies of the normal grid is not underestimated.

**115: `    n = len(X)`**

The number of samples, 65536.

**116: `    phase = (np.arange(n, dtype=object) * word % (1 << 36)).astype(float) / 2**36`**

The exact phase at each clock as a fraction of a turn. `dtype=object` makes Python use whole numbers of unlimited size, because the product
does not fit in 64 bits.

**117: `    tone = np.exp(2j * np.pi * phase)`**

The ideal tone: a point that turns on a circle of radius 1. `2j` is 2 times the square root of -1.

**118: `    x = X + 1j * Y`**

Combines X and Y into one complex signal.

**119: `    a = (x * tone.conj()).mean()`**

Measures how much of the ideal tone is in the signal: its size and phase, as one complex number. `.conj()` turns the ideal tone backwards, so that the wanted
tone stands still and everything else averages out.

**120: `    rest = x - a * tone`**

What is left when the tone is removed: the errors.

**121: `    spur = np.abs(np.fft.fft(rest, 4 * n)).max() / n / abs(a)`**

The largest tone in what is left, relative to the wanted one. `np.fft.fft` splits a signal into its frequencies; `4 * n` asks for the finer grid.

**122: `    return 20 * np.log10(spur), 10 * np.log10(abs(a)**2 / (abs(rest)**2).mean())`**

Returns the largest spur and the SNR, both in dB.

#### `report` (line 124)

**124: `def report():`**

Starts `report`. It has no inputs.

**125: `    """Range of X, Y over random phases, then the output spectrum at the frequencies in the settings."""`**

The description.

**126: `    info, n = {}, 1 << 22`**

Prepares an empty dictionary for the range, and the number of random phases: 2^22 = 4194304.

**127: `    run(np.random.default_rng(1).integers(0, 1 << 36, n), info)`**

Runs the model on random accumulator values. The 1 in `default_rng(1)` makes them the same in every run.

**128: `    print(setTmplt(CFG['texts']['range'], dict(n=n, **info)))`**

Prints the range.

**129: `    assert 0 <= info['lo'] and info['hi'] < 1 << FR`**

Stops with an error if a result was negative or did not fit.

**130: `    n = CFG['report']['samples']`**

The number of samples for each spectrum, from the settings: 65536.

**131: `    for word in CFG['report']['words']:`**

Goes through the frequency words in the settings.

**132: `        acc = (np.arange(n, dtype=object) * word % (1 << 36)).astype(np.int64)`**

The accumulator at each clock: 0, word, 2 x word, ..., keeping the lowest 36 bits.

**133: `        spur, snr = spectrum(*run(acc), word)`**

Runs the model and measures the spectrum. `*run(acc)` passes X and Y as two separate inputs.

**134: `        print(setTmplt(CFG['texts']['line'], dict(f=f'{word / 2**36:.5f}', spur=f'{spur:.1f}', snr=f'{snr:.1f}', n=n)))`**

Prints the frequency as a fraction of the clock, the spur, the SNR and the number of samples.

### 7.7 The program

**137: `# ---- the program ----`**

A comment that marks the start of this part.

#### `main` (line 138)

**138: `def main():`**

Starts `main`, which reads the command line and decides what to do.

**139: `    """No phase given: the report. A phase: its steps; with --debug, the debugger too."""`**

The description, with the three ways to run the program.

**140: `    ap = argparse.ArgumentParser(description='24-bit two-stage sine and cosine generator: docs/radix16b_model.md')`**

Makes a reader for the command line. The description is shown by `--help`.

**141: `    ap.add_argument('phase', nargs='?', type=int, help='one phase, 0 to 16777215: print every step of it')`**

The first input: the phase. `nargs='?'` means that it may be left out; `type=int` that it must be a whole number.

**142: `    ap.add_argument('--debug', action='store_true', help='then step through it in the debugger (without a phase: the example)')`**

The option `--debug`: True when given, otherwise False.

**143: `    ap.add_argument('--stops', default=','.join(CFG['example']['stops']), help='functions to stop in, separated by commas')`**

The option `--stops`, followed by names separated by commas. Without it, the list in the YAML file is used: angle, stage1, stage2.

**144: `    a = ap.parse_args()`**

Reads the command line.

**145: `    if a.phase is None and not a.debug: return report()`**

No phase and no `--debug`: measure, and finish.

**146: `    P = CFG['example']['phase'] if a.phase is None else a.phase`**

Takes the phase given. With `--debug` alone, it takes the example of the YAML file, 1693607.

**147: `    if not 0 <= P < 1 << PB: ap.error('the phase must be 0 to 16777215')`**

Stops with a message if the phase is outside one turn.

**148: `    stops = [s for s in a.stops.split(',') if s]`**

Cuts the list of names at the commas, leaving out empty ones.

**149: `    unknown = [s for s in stops if s not in sbs.def_lines(__file__)]`**

Finds names that are not subroutines of this file.

**150: `    if unknown: ap.error(f'no function {", ".join(unknown)}; there are: {", ".join(sbs.def_lines(__file__))}')`**

If there are any, stops with a message that also lists the names that exist.

**151: `    acc = P << (36 - PB)                                # the accumulator value with this phase`**

Makes the accumulator value that has this phase: the phase is the top 24 bits, the lowest 12 are 0.

**152: `    t = P * 2 * math.pi / (1 << PB)`**

The phase as an angle in radians.

**153: `    head = dict(P=P, deg=f'{P * 360 / (1 << PB):.5f}')`**

The numbers for the first printed line: the phase, and the angle in degrees.

**154: `    end = dict(x=f'{math.cos(t) * 2**FR:.2f}', y=f'{math.sin(t) * 2**FR:.2f}')`**

The numbers for the last printed line: the exact cosine and sine times 2^23.

**155: `    sbs.show_example(__file__, run, acc, CFG, head, end)`**

Prints the steps of the phase.

**156: `    if a.debug: sbs.debug(__file__, run, acc, stops, CFG['texts']['debug_head'])`**

With `--debug`, then starts the debugger.

#### Starting the program

**159: `if __name__ == '__main__':`**

`__name__` is `'__main__'` only when this file is run directly. If another program imports the file, such as `tools/cordic24_check.py`,
the condition is False and nothing is run.

**160: `    main()`**

Runs the main program.
