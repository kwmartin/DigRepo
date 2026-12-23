# The two-stage Cordic rotation: `models/cordic/radix16_model.py`

How the program computes a cosine and a sine, from the idea down to every line.

- [How to run it, and how to step through it in the debugger](#how-to-run-it-and-how-to-step-through-it-in-the-debugger)

1. [The calculation in short](#1-the-calculation-in-short)
2. [What every subroutine does](#2-what-every-subroutine-does)
3. [Stage 1: rotating by an angle whose sine is simple](#3-stage-1-rotating-by-an-angle-whose-sine-is-simple)
4. [Stage 2: rotating by the small angle that is left](#4-stage-2-rotating-by-the-small-angle-that-is-left)
5. [Stepping through the example in the debugger](#5-stepping-through-the-example-in-the-debugger)
6. [Words and symbols](#6-words-and-symbols)
7. [Line by line](#7-line-by-line)

One example is used everywhere: **phase P = 105850**. Every number given for it is the value of the variable of that name
in the program.

## How to run it, and how to step through it in the debugger

In a terminal, go to the project folder first; the program is always started from there:

    cd /home/Dropbox/programming/Python/CarrySave

**To step through the example in the debugger:**

    vy models/cordic/radix16_model.py 105850 --debug

`vy` is your alias for the project's Python, 105850 is the phase (the input angle), and `--debug` starts the debugger. The program first
prints every step of the calculation with its numbers. Then it stops before the first line of `run` and shows `(Pdb)`, which
means that the debugger is waiting for you to type a command:

| Type | Effect |
|---|---|
| `n` | run the line marked `->` and go to the next one |
| `s` | step into the subroutine called on this line |
| `c` | continue to the next stop: the start of `angle`, `stage1`, `stage1.half`, `stage2` or `stage2.half` |
| `p X0, Y0` | print variables, here X0 and Y0 |
| `q` | quit |

**To go straight to stage 1**, name the subroutine to stop in, then type `c` once:

    vy models/cordic/radix16_model.py 105850 --debug --stops stage1

**To print the steps without the debugger**, leave out `--debug`:

    vy models/cordic/radix16_model.py 105850

Any phase from 0 to 1048575 can be used in place of 105850. Section 5 has the other debugger commands, and a route through the example:
what to type at each stop, and the numbers you should then see.

## 1. The calculation in short

The input is a phase P: a whole number from 0 to 1048575, where 2^20 = 1048576 is a full turn. The outputs are X = cos and
Y = sin of that angle, stored as whole numbers in which 1048576 stands for 1.0.

A table of all 1048576 answers would be far too large. So the program looks up a nearby point and rotates it twice:

| Step | What happens | Example, P = 105850 = 36.3407° |
|---|---|---|
| **Table** | Each eighth of a turn is cut into 16 slices. Look up cos and sin of the middle of the slice. | slice 12, middle 35.1563°: X0 = 857296, Y0 = 603776 |
| **Angle** | How far is P from the slice's middle (z)? Choose the stage 1 rotation (d); what it does not cover is left for stage 2 (r). | z = 3450 (1.1845°), d = 5 (1.1191°), r = 2391 (0.0653°) |
| **Stage 1** | Rotate by one of 13 fixed angles, d = -6 ... 6. | X1 = 845340, Y1 = 620405 |
| **Stage 2** | Rotate by r, at most 0.122° either way. | X2 = 844633, Y2 = 621369 |
| **Signs** | Negate X or Y for the other parts of the turn. | X3 = 844633, Y3 = 621369 |

The exact values are 844635.73 and 621371.15. Most of the difference is deliberate: the table is made 4 units of 2^-20
too small (`drop`, line 59), so that a result can never reach 1.0, which would not fit.

The three angles add up: 35.1563° + 1.1191° + 0.0653° = 36.3407°.

### 1.1 How stage 1 rotates: choose the sine first

To rotate a point (X, Y) by an angle θ, you need two numbers, sin θ and cos θ:

    X' = X cos θ - Y sin θ
    Y' = Y cos θ + X sin θ

You don't need θ itself. Normally you start with θ and calculate its sine and cosine. Stage 1 goes the other way: it **chooses the sine
first**, and the angle follows from it. For d = 5, the value in our example (phase 105850):

| Step | Calculation | Used for |
|---|---|---|
| 1. Choose the sine | sin θ = 5/256 = 0.01953125 | rotating the point |
| 2. The cosine follows | cos θ = sqrt(1 - 0.01953125²) = 0.99980925 | rotating the point |
| 3. The angle follows | θ = arcsin(0.01953125) = 0.01953249 rad = 1.11913° | working out how much angle is left |

**Why choose the sine first?** Multiplying by 5/256 is easy in hardware: 5Y/256 = (4Y + Y)/256, which is two shifted copies of Y. A
freely chosen angle would give an awkward sine that needs a full multiplier.

**Why is the angle needed at all?** Only to know what stage 2 must still do. In the example the point must turn by 1.18446°, the
distance from the middle of its table slice. Stage 1 turns it by 1.11913°, so stage 2 must turn it by the remaining 0.06533°.

**The arcsin is never calculated while the program runs.** d has only seven sizes, 0 to 6, so the seven angles were worked out
beforehand and are stored as constants. For d = 5 it is the variable `a` = 40963 on line 70 of `models/cordic/radix16_model.py`, in
units of 2^-21 rad: 0.01953249 × 2^21 = 40963, rounded.

**Cordic does the same with the tangent:** it chooses tan θ = 2^-k first, rotates with that, and uses the stored angle arctan(2^-k)
only to keep track of the angle still to go.

Section 3 continues from here: the formulas for any d, how d is chosen, and the example worked by hand.

## 2. What every subroutine does

In the order of the file. "Hardware" marks the ones that describe the circuit; the others check, measure or display.
Section 7 has a heading for each, with the line-by-line explanation.

**The adders**

- `signed` (line 32), hardware. Keeps the lowest w bits of a number and reads them as a signed (two's complement) number. This is
  how the model imitates a bus of limited width: a value too large for w bits wraps around, exactly as it would in the
  circuit. Used by `angle` to form z, and by `add_rows` for every final sum.
- `csa` (line 36), hardware. One carry-save adder: turns three numbers into two (a sum and a carry) with the same total, with no
  carry travelling along the word. The carry word is shifted left one place, so its lowest bit is empty; the input `inj`
  puts a 1 there when a +1 is owed. Used only by `add_rows`, and tested by `check_csa`.
- `add_rows` (line 42), hardware. Adds a whole list of numbers (rows). It applies `csa` to groups of three, layer after layer, until
  two rows are left, and adds those two in one ordinary adder. It also takes a list of single bits (the +1 of each
  subtracted row) and places each in an empty carry bit; it stops with an error if there are more bits than places. Used
  by `angle` and by `finish`.

**The table and the angle**

- `tables` (line 56), hardware (a fixed table). Computes the 16 X0 and 16 Y0 entries: cosine and sine of the middle of each slice, made
  slightly smaller for two reasons. `drop` leaves room so that 1.0 is never reached; a factor 1 - 1.2 x 2^-20 centres the
  small length error that stage 2 makes.
- `angle` (line 62), hardware. Everything about the angle, from the lowest 13 bits of P. It finds z (the signed distance from the slice's
  middle), picks |d| by comparing the top bits of z with six thresholds, converts z to units of 2^-21 rad with five
  shifted copies, and subtracts the stage 1 angle. Returns |d|, the sign of d, and r, the angle left for stage 2.

**The two rotations**

- `copy` (line 79), hardware (wiring only). Makes one row: a number times 0, 1, 2, 4, ... divided by a power of two, i.e. the number shifted.
  Bits below the row's last place are cut off. Used by both stages.
- `finish` (line 84), hardware. Completes one output of either stage: takes the main number and a list of (row, subtract?) pairs, inverts
  the subtracted rows, adds everything with `add_rows` and rounds to the output width. It also computes the same sum
  without any width limit, and reports for each phase whether the result fitted. Called four times per run: X1, Y1, X2, Y2.
- `stage1` (line 95), hardware. Rotates (X0, Y0) by the angle whose sine is d/256 (section 3). It only decides the signs, and calls its inner
  function once for X1 and once for Y1.
- `stage1.half` (line 98), hardware. One output of stage 1. Makes two rows for d x the other coordinate / 2^8, and three rows for d² x its
  own coordinate / 2^17, and passes these five to `finish`.
- `stage2` (line 111), hardware. Rotates (X1, Y1) by r (section 4). It cuts r into 7 digits from -2 to 2 (Booth recoding), then calls its
  inner function once for X2 and once for Y2.
- `stage2.half` (line 116), hardware. One output of stage 2. Makes one row per digit, the other coordinate shifted according to the digit's
  size and place, subtracted or added according to its sign, and passes these seven to `finish`.
- `run` (line 127), hardware. The whole calculation: splits P into eighth-turn, slice and fine angle, reads the table, exchanges X and Y where
  needed, calls `angle`, `stage1` and `stage2`, and puts the final signs on. The widths are your choice of 2026-12-15
  (`chosen:` in `radix16_model.yaml`) unless others are given. It can also report row counts, overflows and the range.

**Checks and measurements**

- `direct` (line 149). The same calculation written as plain formulas, without rows, inverted bits or limited widths. `report`
  compares it with `run` for all 1048576 phases: equal answers mean that the row-by-row version is right.
- `check_csa` (line 165). Compares `csa` with the library's carry-save adder `csA3` (`lib/TwosCmpltLib.py`) on 2000 random cases.
  Returns the number of differences and of cases.
- `measure` (line 174). Accuracy of a set of results against the exact cosine and sine: largest error, root-mean-square error, mean
  error, and the largest unwanted frequency (spur) of X + jY and of X alone.
- `measure.spur` (line 179). The spur figure: splits one full turn into its frequencies, removes the wanted one, and returns the
  largest that remains, in dB relative to the wanted one.

**One phase, step by step**

- `show_example` (line 189). Prints the steps of one phase, followed by the exact cosine and sine. Which steps and variables, and the words
  beside them, are the `example:` section of `radix16_model.yaml`. The printing is done by `lib/step_by_step.py`, which notes the
  variables of every subroutine while the calculation runs; so the printed numbers are the program's own.
- `debug` (line 196). Runs one phase in Python's debugger, stopped at the first line of `run` and at the start of each subroutine
  in a list (section 5). Also done by `lib/step_by_step.py`.

`lib/step_by_step.py` is shared with `models/cordic/radix16b_model.py`, and explained in `docs/step_by_step.md`.

**The program**

- `report` (line 202). What runs when no phase is given: checks the constants in the YAML file, runs `direct` and `check_csa`, then
  prints an accuracy table with the exact values, the older 14-butterfly method and every set of widths in the YAML.
- `report.show` (line 216). Its inner part: prints one line of that table.
- `main` (line 229). Reads the command line and calls `report`, or `show_example` and `debug`.

## 3. Stage 1: rotating by an angle whose sine is simple

### 3.1 The formulas of stage 1

Section 1.1 explains the idea: choose the sine, and let the cosine and the angle follow. The sine chosen is d/256, where d is a
whole number from -6 to 6. A negative d rotates the other way.

    sin θ = d / 256
    cos θ = sqrt(1 - sin² θ) = sqrt(1 - d²/2^16)  ≈  1 - d²/2^17

The last step uses sqrt(1 - u) ≈ 1 - u/2, which is very accurate when u is small. It is done because 1 - d²/2^17 needs only shifts and
subtractions, while a square root would be hard to build. Put both into the rotation X' = X cos θ - Y sin θ, Y' = Y cos θ + X sin θ:

    X1 = X0 - d Y0 / 2^8 - d² X0 / 2^17
    Y1 = Y0 + d X0 / 2^8 - d² Y0 / 2^17

In the line for X1, the first and third terms together are X0 cos θ, and the middle term is Y0 sin θ.

This table gives the angle and the cosine for each size of d. The fourth column shows how the program makes the angle: 8192 x |d| plus
a small correction, `EXTRA` (line 70).

| \|d\| | angle θ, arcsin(\|d\|/256) | θ in units of 2^-21 rad | = 8192 x \|d\| + `EXTRA` | cos θ exactly | 1 - d²/2^17 |
|---|---|---|---|---|---|
| 0 | 0° | 0 | 0 + 0 | 1 | 1 |
| 1 | 0.22381° | 8192 | 8192 + 0 | 0.999992371 | 0.999992371 |
| 2 | 0.44763° | 16384 | 16384 + 0 | 0.999969482 | 0.999969482 |
| 3 | 0.67145° | 24577 | 24576 + 1 | 0.999931333 | 0.999931335 |
| 4 | 0.89528° | 32769 | 32768 + 1 | 0.999877922 | 0.999877930 |
| 5 | 1.11913° | 40963 | 40960 + 3 | 0.999809247 | 0.999809265 |
| 6 | 1.34299° | 49157 | 49152 + 5 | 0.999725304 | 0.999725342 |

The last two columns differ by at most 0.04 units of 2^-20 (at |d| = 6), far below the rounding of the result.

**How this differs from Cordic.** Cordic divides the rotation by cos θ:

    X' / cos θ = X - Y tan θ
    Y' / cos θ = Y + X tan θ

With tan θ = 2^-k only a shift is left, and no cosine is needed. The price is that the point becomes longer, by the factor 1/cos θ.
In Cordic that factor is always the same, because every step is always taken, either by +θ or by -θ. So it can be corrected once, in
the table. Here d changes from phase to phase, and the factor would change with it: from 1 (d = 0) to 1 + 288 x 2^-20 (|d| = 6). The
table could not correct that. So stage 1 includes the cosine, which costs three small rows and keeps the length right.

### 3.2 Choosing d

The distance z from the slice's middle is known in phase steps of 2π/2^20 rad. One step of d turns by about 1/256 rad, which is
2^20 / (2π x 256) = 651.9 phase steps. d should be z / 651.9, rounded. Since `zt` is z / 64, that
is zt / 10.19, and d changes halfway between whole numbers:

    0.5 x 10.19 = 5.1    1.5 x 10.19 = 15.3    25.5    35.7    45.8    56.0

Rounded to whole numbers these are the `thresholds` in `radix16_model.yaml`: 5, 15, 25, 36, 46, 56. |d| is the number of
thresholds that the size of zt has reached (line 68). d need not be the perfect choice: whatever it leaves over goes to stage 2.

### 3.3 The example, by hand

P = 105850, as `angle`, `stage1` and `stage1.half` see it.

**The angle** (`angle`, line 62)

1. The lowest 13 bits of P: 105850 - 12 x 8192 = 7546. The slice's middle is at 4096, so z = 7546 - 4096 = **3450** phase steps.
2. zt = 3450 / 64, rounded down = **53**. Not negative, so neg = 0 and m = 53.
3. 53 has reached 5, 15, 25, 36 and 46, but not 56: mag = **5**, so d = +5.
4. z in units of 2^-21 rad: one phase step is 4π = 12.566 units, taken as 3217/256. 3450 x 3217 / 256 = 43354.1.
5. The stage 1 angle for d = 5 is a = 8192 x 5 + 3 = **40963**.
6. Left for stage 2: r = 43354.1 - 40963 = 2391.1, rounded **2391**.

**The rotation, with the formulas**

    X1 = 857296 - 5 x 603776 / 256 - 25 x 857296 / 131072
       = 857296 - 11792.50 - 163.52                      = 845339.98   ->  845340
    Y1 = 603776 + 5 x 857296 / 256 - 25 x 603776 / 131072
       = 603776 + 16744.06 - 115.16                      = 620404.90   ->  620405

**Check with a real cosine and sine.** θ = 1.119129°, cos θ = 0.99980925, sin θ = 0.01953125:

    857296 x 0.99980925 - 603776 x 0.01953125 = 845339.97
    603776 x 0.99980925 + 857296 x 0.01953125 = 620404.89

### 3.4 The same, as the hardware does it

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

The rows have 23 fraction bits where X0 has 20, so **every row is 8 times larger** than the value above, and the bits below that are cut
off. For X1:

| Row | Variable | Formula | Value of the row | Divided by 8 |
|---|---|---|---|---|
| X0, with 4 added for rounding | `rows[0]` | 857296 x 8 + 4 | 6858372 | 857296.5 |
| 4 x Y0 / 2^8 | `row_a` | 603776 x 4 x 8 / 256 | -75472 | -9434 |
| 1 x Y0 / 2^8 | `row_b` | 603776 x 1 x 8 / 256 | -18868 | -2358.5 |
| 1 x X0 / 2^17 | `row_sq1` | 857296 x 1 x 8 / 131072 | -52 | -6.5 |
| 8 x X0 / 2^17 | `row_sq2` | 857296 x 8 x 8 / 131072 | -418 | -52.25 |
| 16 x X0 / 2^17 | `row_sq3` | 857296 x 16 x 8 / 131072 | -837 | -104.625 |
| **Sum** | `s` | | **6762725** | 845340.625 |
| **X1** | `result` | 6762725 / 8, rounded down | | **845340** |

For Y1 the d rows use X0 and are added; the d² rows use Y0 and are subtracted:

    4830212 + 107162 + 26790 - 36 - 294 - 589 = 4963245;   4963245 / 8, rounded down = 620405

Two things look different in the debugger:

- **The rows hold positive numbers;** a flag beside each says whether to subtract it (`sgn`, `sub_b`).
- **In `finish`, a subtracted row appears inverted**: -75473, not -75472. Inverting all bits of a number t gives -t - 1. The missing
  +1 of each of the five rows is added inside `add_rows`, in an empty carry bit. So the sum is the one above.

## 4. Stage 2: rotating by the small angle that is left

### 4.1 The method

r is the angle left over, in units of 2^-21 rad. It is never larger than 4471 units = 0.00213 rad = 0.122°. For such a small angle
the plain rotation becomes very simple:

    sin θ ≈ θ      wrong by at most 0.002 units of 2^-20
    cos θ ≈ 1      wrong by at most 2.4 units of 2^-20

So:

    X2 = X1 - r Y1 / 2^21
    Y2 = Y1 + r X1 / 2^21

This is the Cordic form (1 and tan) once more, and like Cordic it makes the point slightly longer: by 0 to 2.4 units of 2^-20,
depending on r. Half of that, 1.2 units, is taken off the table values in advance (`tables`, line 59), which leaves at most
1.2 units either way.

Why could stage 1 not do the same? Its angles are up to 11 times larger, and this error grows with the square of the angle.

### 4.2 The example, by hand

    X2 = 845340 - 2391 x 620405 / 2097152 = 845340 - 707.33 = 844632.67   ->  844633
    Y2 = 620405 + 2391 x 845340 / 2097152 = 620405 + 963.79 = 621368.79   ->  621369

### 4.3 The same, as the hardware does it

Here r can be any of thousands of values, so it is a real multiplication. One row per bit of r would need 14 rows.
**Booth recoding** halves that: r is cut into 7 digits, each -2, -1, 0, 1 or 2, where digit i is worth 4^i. Each digit needs
only a shift and perhaps a subtraction. Digit i is found from three neighbouring bits of r:

    digit i = r[2i-1] + r[2i] - 2 r[2i+1]          (r[-1] counts as 0)

For r = 2391 = 00 10 01 01 01 01 11 in binary, the 7 digits (`digs`, lowest first) are -1, 2, 1, 1, 1, -2, 1:

    -1 + 2 x 4 + 1 x 16 + 1 x 64 + 1 x 256 - 2 x 1024 + 1 x 4096 = 2391

Each digit gives one row, again 8 times larger than the value because of the 3 extra fraction bits. A row's size is
|digit| x 4^i x (other coordinate) x 8 / 2^21, rounded down:

| i | Digit | Digit x 4^i | Row for X2 (from Y1 = 620405) | Row for Y2 (from X1 = 845340) |
|---|---|---|---|---|
| | | main x 8 + 4 | 6762724 | 4963244 |
| 0 | -1 | -1 | +2 | -3 |
| 1 | 2 | 8 | -18 | +25 |
| 2 | 1 | 16 | -37 | +51 |
| 3 | 1 | 64 | -151 | +206 |
| 4 | 1 | 256 | -605 | +825 |
| 5 | -2 | -2048 | +4846 | -6604 |
| 6 | 1 | 4096 | -9693 | +13208 |
| | | **Sum** (`s`) | **6757068** | **4970952** |
| | | **divided by 8, rounded down** | **X2 = 844633** | **Y2 = 621369** |

In the X column a positive digit is subtracted, because the formula has a minus sign (`flip` = 1).

## 5. Stepping through the example in the debugger

Run these from `/home/Dropbox/programming/Python/CarrySave`. `vy` is your alias for the project's Python.

| Command | What it does |
|---|---|
| `vy models/cordic/radix16_model.py 105850` | prints every step of the phase (section 5.3) |
| `vy models/cordic/radix16_model.py 105850 --debug` | prints the steps, then stops in the debugger at the start of the calculation |
| `vy models/cordic/radix16_model.py 105850 --debug --stops stage1.half,finish` | the same, stopping only in the subroutines you name |
| `vy models/cordic/radix16_model.py` | no phase: the checks and the accuracy table (16 seconds) |

Any phase from 0 to 1048575 can be given. Put the printed steps in one window and the debugger in another.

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
shown with their type: `np.int64(5)` and `array(5)` both mean 5. A variable called `n` or `r` must be printed with
`p`, because the letter alone is a command.

### 5.2 A route through the example

Without `--stops`, the debugger stops at the start of `run`, then of `angle`, `stage1`, `stage1.half` (twice: X1, Y1), `stage2` and
`stage2.half` (twice: X2, Y2). Starting with `vy models/cordic/radix16_model.py 105850 --debug`:

| At | Type | You should see |
|---|---|---|
| `run`, line 130 | `n` seven times | the arrow at line 137 |
| line 137 | `p sl, swap, X0, Y0` | 12, 0, 857296, 603776 |
| | `c` | the arrow at line 64, the start of `angle` |
| `angle`, line 64 | `n` four times, then `p z, zt, neg, m` | 3450, 53, 0, 53 |
| line 68 | `un`, then `p mag` | 5 (`un`, because line 68 is a loop) |
| line 69 | `n` three times, then `p a, const` | 40963, -10486400 |
| line 72 | `un`, `n`, `n`, then `p total, r` | 612250, 2391 |
| | `c` | the start of `stage1`; `a` shows X, Y, mag, neg |
| `stage1`, line 96 | `c` | line 99, the start of `stage1.half` for X1 |
| `stage1.half`, line 99 | `n` six times, then `p row_a, row_b, sub_b, row_sq1, row_sq2, row_sq3` | 75472, 18868, 1, 52, 418, 837 |
| line 105 | `n`, then `s` | you are inside `finish` (line 84) |
| `finish` | `r`, then `p s, result` | 6762725, 845340 = X1 |
| | `c` | `stage1.half` again, now for Y1 |
| `stage1.half`, line 99 | `c` | the start of `stage2` |
| `stage2`, line 113 | `n`, `n`, `un`, then `p r, digs` | 2391 and the digits -1, 2, 1, 1, 1, -2, 1 |
| | `c` | `stage2.half` for X2 |
| `stage2.half`, line 117 | `n`, `n`, `n`, `n`, then `p i, g, row, sub` | digit 0: 0, -1, 2, 0 |

### 5.3 What the program prints for the example

<!-- output: 105850 -->
```
Phase P = 105850 of 1048576 = 36.3407 degrees. The names are the program's variables; compare them in the debugger.

run (line 127): split the phase and read the tables

        s0 =            0   bit 17: odd eighth of the turn
        s1 =            0   bit 18: odd quarter
        s2 =            0   bit 19: second half
        sl =           12   table slice
      swap =            0   1 = X and Y exchanged
        X0 =       857296   cosine of the slice's middle x 2^20
        Y0 =       603776   sine of the slice's middle x 2^20

angle (line 62): choose d, and find the angle r left for stage 2

         z =         3450   fine angle: distance from the slice's middle, phase steps
        zt =           53   its top 7 bits
       neg =            0   1 = z is negative
         m =           53   size of zt
       mag =            5   |d|
         a =        40963   stage 1 angle, units of 2^-21 rad
     const =    -10486400   minus that angle, with 8 more fraction bits, + 128 for rounding
      rows = [7065600, 3532800, 441600, 55200, 3450, -10486400]   5 shifted copies of z, then const
     total =       612250   their sum
         r =         2391   angle left for stage 2, units of 2^-21 rad

stage1.half (line 98): stage 1, X1: main = X0, other = Y0

      main =       857296   X0
     other =       603776   Y0
       sgn =            1   1 = subtract the d part
     row_a =        75472   a x Y0 / 2^8, 23 fraction bits
     row_b =        18868   b x Y0 / 2^8
     sub_b =            1   1 = subtract row_b
   row_sq1 =           52   sq1 x X0 / 2^17
   row_sq2 =          418   sq2 x X0 / 2^17
   row_sq3 =          837   sq3 x X0 / 2^17

finish (line 84): stage 1, X1: add the rows and round

      rows = [6858372, -75473, -18869, -53, -419, -838]   X0 x 8 + 4, then the 5 rows (subtracted ones inverted)
         s =      6762725   the sum, 23 fraction bits
    result =       845340   X1, 20 fraction bits

stage1.half (line 98): stage 1, Y1: main = Y0, other = X0

      main =       603776   Y0
     other =       857296   X0
       sgn =            0   1 = subtract the d part
     row_a =       107162   a x X0 / 2^8, 23 fraction bits
     row_b =        26790   b x X0 / 2^8
     sub_b =            0   1 = subtract row_b
   row_sq1 =           36   sq1 x Y0 / 2^17
   row_sq2 =          294   sq2 x Y0 / 2^17
   row_sq3 =          589   sq3 x Y0 / 2^17

finish (line 84): stage 1, Y1: add the rows and round

      rows = [4830212, 107162, 26790, -37, -295, -590]   Y0 x 8 + 4, then the 5 rows (subtracted ones inverted)
         s =      4963245   the sum, 23 fraction bits
    result =       620405   Y1, 20 fraction bits

stage2 (line 111): cut r into 7 digits

         r =         2391   the angle left
      digs = [-1, 2, 1, 1, 1, -2, 1]   its digits, lowest first; digit i is worth 4^i

stage2.half (line 116): stage 2, X2: main = X1, other = Y1

      main =       845340   X1
     other =       620405   Y1
      flip =            1   1 = a positive digit's row is subtracted
         t = [[2, 0], [18, 1], [37, 1], [151, 1], [605, 1], [4846, 0], [9693, 1]]   one (row, 1 = subtract) per digit

finish (line 84): stage 2, X2: add the rows and round

      rows = [6762724, 2, -19, -38, -152, -606, 4846, -9694]   X1 x 8 + 4, then the 7 rows (subtracted ones inverted)
         s =      6757068   the sum, 23 fraction bits
    result =       844633   X2, 20 fraction bits

stage2.half (line 116): stage 2, Y2: main = Y1, other = X1

      main =       620405   Y1
     other =       845340   X1
      flip =            0   1 = a positive digit's row is subtracted
         t = [[3, 1], [25, 0], [51, 0], [206, 0], [825, 0], [6604, 1], [13208, 0]]   one (row, 1 = subtract) per digit

finish (line 84): stage 2, Y2: add the rows and round

      rows = [4963244, -4, 25, 51, 206, 825, -6605, 13208]   Y1 x 8 + 4, then the 7 rows (subtracted ones inverted)
         s =      4970952   the sum, 23 fraction bits
    result =       621369   Y2, 20 fraction bits

run (line 127): put the signs on

        X3 =       844633   the final X
        Y3 =       621369   the final Y

Exact cosine and sine x 2^20: 844635.73, 621371.15 (the tables are made 4 units small on purpose: drop)
```

## 6. Words and symbols

| Word | Meaning |
|---|---|
| **phase, P** | The input angle as a whole number from 0 to 1048575. A full turn is 2^20 = 1048576, so P = 262144 is a quarter turn. |
| **bit k** | The binary digit worth 2^k. Bit 0 is the lowest. |
| **`v >> n`** | Shift right: divide by 2^n and round down (towards minus infinity, so `-5 >> 1` is -3). |
| **`v << n`** | Shift left: multiply by 2^n. |
| **`a & b`, `a \| b`, `a ^ b`, `~a`** | Bit-by-bit AND, OR, XOR (1 where the bits differ) and NOT. `~a` always equals `-a - 1`. |
| **fraction bits** | How a fraction is stored as a whole number. With 20 fraction bits the stored number is the real value times 2^20, so 1.0 is stored as 1048576 and 0.5 as 524288. |
| **two's complement, w bits** | The usual way to store signed numbers: w bits hold -2^(w-1) to 2^(w-1) - 1. Anything outside "wraps around" to the other end. |
| **mod 2^w** | Keep only the lowest w bits. |
| **row** | One of the numbers being added together in a hardware adder. |
| **table slice** | Each eighth of a turn is cut into 16 equal slices. The table holds one X and one Y per slice. |
| **radian (rad)** | The unit of angle used by `math.sin` and others. A full turn is 2π rad. |
| **array** | A numpy array. P is normally an array of many phases, and each line below works on all of them at once. |

## 7. Line by line

Every line of the program that is not blank. "Example" means P = 105850, with the widths of `chosen:` in `radix16_model.yaml`.
After an edit of the program, `vy tools/line_doc.py docs/radix16_model.md models/cordic/radix16_model.py --update` corrects the line
numbers and the printed example here, and lists the lines whose explanation has to be rewritten.

### 7.1 Description at the top of the file

**1: `"""Bit-exact model of the Cordic rotation done in two stages after the X0/Y0 tables, in place of the 14 butterflies of`**

Starts the file's description (a docstring: text between triple quotes, which Python does not run as code). It says this program
gives exactly the same bits as the hardware would. It does the rotation in two stages after reading the X0 and Y0 tables, instead
of the older method's 14 small rotations ("butterflies").

**2: `models/cordic/butterfly_model.py:`**

Finishes the sentence: the older 14-butterfly method is modelled in `models/cordic/butterfly_model.py`. Line 181 runs that model
too, so the two methods can be compared.

**3: `  stage 1: rotate by the angle whose sine is d/256, d = -6..6 from the top 7 bits of the fine angle z`**

Describes stage 1. It rotates by the angle whose sine is d/256, where d is a whole number from -6 to 6 (section 3.1). d is chosen from
the top 7 bits of z, the fine angle, which is how far the wanted angle is from the middle of its table slice (line 64).

**4: `           X1 = X0 - d*Y0/2^8 - d*d*X0/2^17     Y1 = Y0 + d*X0/2^8 - d*d*Y0/2^17`**

The stage 1 formulas. Inputs are X0 and Y0 from the table, and d. A true rotation is `X·cos - Y·sin` and `Y·cos + X·sin`. Here sin
is exactly d/2^8, and cos is very nearly 1 - d²/2^17 (from cos ≈ 1 - sin²/2). Outputs are X1 and Y1.

**5: `  stage 2: rotate by what is left, r (14 bits, LSB 2^-21 rad)`**

Describes stage 2. It rotates by r, the angle still left after stage 1. r is a 14-bit signed number and one step of it (its LSB,
least significant bit) is worth 2^-21 rad. So r = 2391 means 2391 / 2^21 = 0.00114 rad.

**6: `           X2 = X1 - r*Y1/2^21                  Y2 = Y1 + r*X1/2^21`**

The stage 2 formulas. r is so small that sin is taken as the angle itself, r/2^21, and cos is taken as exactly 1. Inputs are X1,
Y1 and r; outputs are X2 and Y2. Using cos = 1 makes the result very slightly too long, which line 59 compensates for.

**7: `Every sum is formed as the hardware would: shifted copies (rows), negative ones inverted with their +1 put in a free`**

Says how the sums are formed: as in hardware, by adding shifted copies of a number (rows) rather than by multiplying. To subtract
a row, all its bits are inverted and 1 is added, because `-t = ~t + 1`. The sentence continues on line 8.

**8: `carry bit, carry-save adders, then one carry-propagate adder, all modulo 2^width. Settings, widths and texts:`**

That +1 goes into an unused bit of an adder. Carry-save adders (line 36) reduce many rows to two, then one ordinary adder (a
"carry-propagate adder") adds the last two. Everything keeps only a fixed number of bits (modulo 2^width).

**9: `radix16_model.yaml beside this file. Explained, with a worked example: docs/radix16_model.md. Run from the CarrySave root:`**

Says that the settings, bit widths and printed texts are in `radix16_model.yaml` in the same folder, and that this document explains
the program. The next three lines give the commands, to be typed in the CarrySave folder; `vy` is your alias for the project's
Python.

**10: `  vy models/cordic/radix16_model.py                    the checks and the accuracy table`**

The first way to run it: no phase given. It checks the model and prints the accuracy table (`report`, line 202).

**11: `  vy models/cordic/radix16_model.py 105850             every step of one phase, with its numbers`**

The second way: with a phase, here 105850. It prints every step of that one phase (`show_example`, line 189).

**12: `  vy models/cordic/radix16_model.py 105850 --debug     the same, then the debugger, stopped at the start of each step`**

The third way: the same, and then the debugger, stopped at the start of each step (`debug`, line 196).

**13: `Not modelled: clocks, registers, delays and the phase accumulator. P is the 20-bit phase ACM[19:0]."""`**

Lists what is left out: clocks, registers, delays, and the phase accumulator (the counter that produces the angle). P is the
lowest 20 bits (19 down to 0) of that counter, called ACM. The triple quotes end the description.

### 7.2 Imports, settings and constants

**14: `import argparse, math, sys`**

Loads three standard Python modules: `argparse` reads the command line, `math` has pi, asin, log10 and sqrt, and `sys` is used on
line 21 to tell Python where else to look for modules.

**15: `from pathlib import Path`**

Loads `Path`, which represents file and folder names and makes it easy to join them and to read files.

**16: `from string import Template`**

Loads `Template`, which fills in text containing `$name` placeholders. It is used by line 23.

**17: `import numpy as np`**

Loads numpy under the short name `np`. It does arithmetic on whole arrays at once, which is how the program handles all 1048576
phases quickly.

**18: `import yaml`**

Loads the module that reads YAML files, the text format of the settings file.

**20: `HERE = Path(__file__).resolve().parent`**

Input: `__file__`, the name of this Python file. `.resolve()` turns it into a full path and `.parent` takes its folder. Output:
`HERE`, which is `/home/Dropbox/programming/Python/CarrySave/models/cordic`.

**21: `sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'lib')]`**

Puts two folders at the very front of `sys.path`, the list of places Python looks for modules: this folder (for `butterfly_model`,
line 207) and the project's `lib` folder (for `TwosCmpltLib`, line 166). `HERE.parents[1]` is two folders above `HERE`, i.e.
CarrySave. Assigning to `[:0]` inserts at the start without removing anything.

**22: `import step_by_step as sbs`**

Loads the module that prints the steps of one phase and runs the debugger (`docs/step_by_step.md`).

**23: `setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)`**

Defines a small function. Inputs: a text with `$name` placeholders and a dictionary. It replaces each `$name` by the dictionary's
value for `name`. Output: the finished text. For example `setTmplt('n=$n', dict(n=5))` gives `n=5`.

**24: `CFG = yaml.safe_load((HERE / 'radix16_model.yaml').read_text())`**

Reads `radix16_model.yaml` as text and converts it to nested Python dictionaries and lists. Output: `CFG`, so for example
`CFG['angle']['r_bits']` is 14.

**25: `ANG, DIG = CFG['angle'], {k: np.array(v, dtype=np.int64) for k, v in CFG['digit'].items()}`**

Makes two shortcuts. `ANG` is the `angle` section of the settings. `DIG` is the `digit` section with each list turned into a numpy
array of 64-bit integers, so that it can be indexed by a whole array of d values. Its entries `a`, `b`, `b_neg`, `sq1`, `sq2` and
`sq3` say how to build |d| and d² from powers of two (used on lines 99 to 104).

**26: `EXTRA = np.array(ANG['arcsin_extra'], dtype=np.int64)`**

Turns the settings list `arcsin_extra` into an array: `[0, 0, 0, 1, 1, 3, 5]`. Entry k is the small amount by which arcsin(k/256)
exceeds k/256, in steps of 2^-21 rad. It is used on line 70 and checked on line 204.

**27: `U = ANG['units']`**

`U` = 21. It means that one step of r is worth 2^-21 rad.

**28: `ONE = 1 << 20                                   # one turn in phase units, and the unit of the reported errors`**

`1 << 20` is 2^20 = 1048576. `ONE` has two uses: it is the number of phases in a full turn, and it is the stored value of 1.0 with
20 fraction bits, so errors are reported in units of 1/1048576.

### 7.3 The adders

**31: `# ---- adders ----`**

A comment, ignored by Python. It marks the start of the adder functions.

#### `signed` (line 32)

**32: `def signed(v, w):`**

Starts the function `signed`. Inputs: `v`, a whole number (or array), and `w`, a number of bits. Output: the value that the lowest
w bits of v represent when read as a signed (two's complement) number.

**33: `    v = v & ((1 << w) - 1)`**

Keeps only the lowest w bits of v. `(1 << w) - 1` is a number with w ones, e.g. 11111111 for w = 8, and AND-ing with it clears
everything above. The result is always between 0 and 2^w - 1.

**34: `    return v - ((v >> (w - 1)) << w)`**

`v >> (w - 1)` is the top bit, 0 or 1. If it is 1 the number is meant to be negative, so 2^w is subtracted; if it is 0 nothing is
subtracted. Example with w = 8: 240 has its top bit set, so the output is 240 - 256 = -16. For 112 the output is 112.

#### `csa` (line 36)

**36: `def csa(a, b, c, w, inj=0):`**

Starts the function `csa`, a carry-save adder, which turns three numbers into two with the same total. Inputs: the numbers `a`,
`b`, `c`, the width `w` in bits, and `inj`, an optional extra 0 or 1 to add (0 if not given).

**37: `    """Carry-save adder: sum + carry = a + b + c + inj (mod 2^w); inj (0 or 1) uses the free carry bit 0."""`**

The function's description: the two outputs, called sum and carry, add up to a + b + c + inj, keeping w bits. The carry is shifted
left, which leaves its bit 0 empty, so `inj` can be put there for free.

**38: `    total = a ^ b ^ c`**

The sum word: in each bit column, 1 if an odd number of the three bits are 1. It is the digit that would be written down in that column,
ignoring carries. Example: a=5, b=3, c=6 gives 0.

**39: `    carry = (a & b) | (a & c) | (b & c)`**

The carry word before shifting: in each bit column, 1 if at least two of the three bits are 1. Example: 5, 3 and 6 are 101, 011 and 110 in
binary; every column has two ones, so carry = 111 = 7.

**40: `    return total, ((carry << 1) & ((1 << w) - 1)) | inj`**

Returns the two words. A carry is worth double, so `carry` is shifted left one place and cut to w bits. That leaves bit 0 empty, and
`inj` is put there. Example: carry 7 becomes 14, with inj = 1 it is 15; and 0 + 15 = 5 + 3 + 6 + 1.

#### `add_rows` (line 42)

**42: `def add_rows(rows, ones, w):`**

Starts the function `add_rows`, which adds many numbers as the hardware does. Inputs: `rows`, the list of numbers; `ones`, a list
of single bits (0 or 1) to add as well; `w`, the width in bits. Output: one signed total.

**43: ``    """Sum of rows and of the single bits `ones` (mod 2^w), signed."""``**

The function's description: the result is the total of all rows and all single bits, keeping w bits, read as a signed number.

**44: `    rows, ones = [r & ((1 << w) - 1) for r in rows], list(ones)`**

Cuts every row to its lowest w bits (the same mask as line 33) and makes a new list of them. `list(ones)` makes a copy of `ones`,
so that removing items from it below does not change the caller's list.

**45: `    while len(rows) > 2:`**

Repeats lines 46 to 49 until only two rows are left. Each pass is one layer of carry-save adders in the hardware. For example 6
rows become 4, then 3, then 2.

**46: `        nxt, k = [], len(rows) // 3`**

`nxt` starts as an empty list that will hold this layer's results. `k` is how many complete groups of three rows there are (`//`
divides and drops the remainder): with 8 rows, k = 2.

**47: `        for i in range(k):`**

Goes through the k groups of three. i is 0, 1, ... up to k - 1.

**48: `            nxt += csa(*rows[3 * i:3 * i + 3], w, ones.pop() if ones else 0)`**

Takes group i (rows 3i, 3i+1, 3i+2); the `*` passes them to `csa` as a, b and c. If any single bits are still waiting,
`ones.pop()` removes the last one and feeds it in as `inj`; otherwise 0 is used. `csa` returns two numbers, and `nxt +=` adds both
to the end of the list. So three rows go in and two come out.

**49: `        rows = nxt + rows[3 * k:]`**

Makes the list for the next layer: the new results, followed by the one or two rows left over that did not fill a group of three.
Then the loop goes back to line 45.

**50: `    cin = ones.pop() if ones else 0`**

Two rows are now left. The final ordinary adder also has a free place for one extra bit, its carry input. If a single bit is still
waiting it is taken as `cin`; otherwise `cin` is 0.

**51: `    assert not ones, 'more +1 bits than free carry positions: one more row is needed'`**

Safety check. If any single bits are still unused, the program stops with this message, because the real hardware would have
nowhere to put them. With n rows there are n - 2 carry-save adders plus the final adder, so n - 1 bits can be placed.

**52: `    return signed(rows[0] + rows[1] + cin, w)`**

Adds the last two rows and `cin` in the ordinary way, then uses `signed` (line 32) to keep w bits and read them as a signed
number. This is the function's output.

### 7.4 The table and the angle

**55: `# ---- tables and the angle path ----`**

A comment. It marks the start of the functions for the table and the angle.

#### `tables` (line 56)

**56: `def tables(frac, drop=0):`**

Starts the function `tables`, which computes the contents of the look-up tables. Inputs: `frac`, the number of fraction bits, and
`drop`, how much to shrink the values (0 if not given). Output: two arrays of 16 numbers, for X0 and Y0.

**57: `    """X0, Y0 entries; amplitude 1 - drop*2^-20."""`**

The function's description. "Amplitude" is the length of the (X, Y) point: exactly 1 would be a full-size cosine and sine. Here it
is made smaller by drop steps of 2^-20.

**58: `    c = (np.arange(16) + 0.5) * 2 * math.pi / 128`**

`np.arange(16)` is 0, 1, ... 15, the slice numbers. Adding 0.5 gives the middle of each slice. A turn has 8 × 16 = 128 slices, so
multiplying by 2π/128 gives the angle in radians. Output: `c`, 16 angles. Slice 12 gives 12.5 × 360°/128 = 35.16°.

**59: `    s = (1 - 2.0 ** CFG['table']['gain_log2'] / 4) * (1 - drop / ONE) * 2 ** frac`**

Computes `s`, the number to multiply by, from three factors. `2 ** frac` converts to whole-number form. `1 - drop / ONE` shrinks
the values slightly so a result never reaches 1.0, which would not fit. `1 - 2 ** -17.74 / 4` shrinks them by about 1.2 steps of
2^-20: stage 2 lengthens the point by between 0 and twice that amount, so this centres the error around zero.

**60: `    return np.floor(np.cos(c) * s + 0.5).astype(np.int64), np.floor(np.sin(c) * s + 0.5).astype(np.int64)`**

Takes the cosine and the sine of the 16 angles and multiplies by `s`. Adding 0.5 and rounding down (`floor`) rounds to the nearest
whole number, and `astype` stores it as an integer. Output: the X0 table (cosines) and the Y0 table (sines). With frac = 20 and
drop = 4, slice 12 holds 857296 and 603776.

#### `angle` (line 62)

**62: `def angle(P):`**

Starts the function `angle`. Input: the phase `P`. It works out which stage 1 rotation to use and what angle is left over for
stage 2.

**63: `    """|d|, sign of d (1 = negative), r."""`**

The function's description, listing its three outputs: the size of d (0 to 6), the sign of d (1 means negative), and the left-over
angle r.

**64: `    z = signed((P & 0x1FFF) ^ 0x1000, 13)       # ACM[12:0] - 4096: bit 12 inverted`**

`P & 0x1FFF` keeps the lowest 13 bits: the position inside the slice, 0 to 8191. The table is for the slice's middle, 4096, so
4096 must be subtracted. Inverting bit 12 (`^ 0x1000`) and reading the 13 bits as signed does exactly that without an adder.
Output: `z`, -4096 to 4095. Example: the position is 7546, so z = 7546 - 4096 = 3450.

**65: `    zt = z >> 6`**

Drops the lowest 6 bits of z, i.e. divides by 64 and rounds down, leaving its top 7 bits. Output: `zt`, from -64 to 63. This
coarse value is enough to choose d. Example: 3450 / 64 = 53.9, so zt = 53.

**66: `    neg = (zt < 0).astype(np.int64)`**

`zt < 0` gives True or False for each phase; `astype` turns that into 1 or 0. Output: `neg`, which is 1 when the fine angle is
negative. In the example neg = 0.

**67: `    m = np.where(neg == 1, ~zt, zt)`**

Makes a size `m` without a sign. Where neg is 1 it uses `~zt`, which equals -zt - 1; elsewhere it uses zt unchanged. Inverting
bits is cheaper in hardware than a true negation, and the off-by-one is harmless. m is 0 to 63. Example: m = 53. (For zt = -38 it would
be 37.)

**68: `    mag = sum((m >= t).astype(np.int64) for t in ANG['thresholds'])`**

Finds |d|. The thresholds are 5, 15, 25, 36, 46 and 56 (section 3.2). Each comparison `m >= t` gives 1 or 0, and adding the six answers
counts how many thresholds m has reached. Output: `mag`, 0 to 6. Example: 53 reaches 5, 15, 25, 36 and 46, so mag = 5. With neg = 0
this means d = +5.

**69: `    f = ANG['frac']`**

`f` = 8, the number of extra fraction bits kept while computing r, so that no accuracy is lost before the final rounding.

**70: `    a = 8192 * mag + EXTRA[mag]                 # arcsin(|d|/256)`**

Computes `a`, the angle that stage 1 rotates by, arcsin(|d|/256), in steps of 2^-21 rad. Since 2^21 / 256 = 8192, the main part is
8192 × |d|; `EXTRA[mag]` adds the small correction from line 26. Example: 8192 × 5 + 3 = 40963.

**71: `    const = (np.where(neg == 1, a, -a) << f) + (1 << (f - 1))       # one word per d, the rounding bit below it`**

Prepares one constant to add. The stage 1 angle must be subtracted, so it is -a for positive d and +a for negative d. It is
shifted left by f = 8 to line up with the extra fraction bits. `1 << (f - 1)` = 128 is half a step of r, added so that the final
shift rounds to nearest. Example: -40963 × 256 + 128 = -10486400.

**72: `    rows = [z << (f + s) for s in ANG['z_shifts']] + [const]`**

The six rows to add. One phase step is 2π/2^20 rad = 4π units of 2^-21 rad, and 4π ≈ 3217/256. With the 8 extra fraction bits, z
must be multiplied by 3217 = 2048 + 1024 + 128 + 16 + 1, which is five shifted copies of z: the shifts are f + s = 11, 10, 7, 4 and 0.
The sixth row is `const`. Example: 7065600, 3532800, 441600, 55200, 3450 and -10486400.

**73: `    total = add_rows(rows, [], ANG['r_bits'] + f)`**

Adds the six rows with `add_rows` (line 42), keeping 14 + 8 = 22 bits. The empty list `[]` says that no single bits are owed: negative
rows are already true negative numbers here. Example: 3217 × 3450 - 10486400 = 612250.

**74: `    r = total >> f`**

Removes the 8 extra fraction bits. Because 128 was added on line 71, this rounds to nearest. Output: `r`, the angle left for
stage 2. Example: 612250 / 256 = 2391.6, rounded down 2391 (without the added half: 2391.1).

**75: `    return mag, neg, r`**

Returns the size of d, its sign, and r. Example: 5, 0, 2391.

### 7.5 The two rotations

**78: `# ---- the two rotations ----`**

A comment. It marks the start of the functions that do the two rotations.

#### `copy` (line 79)

**79: `def copy(v, gain, shift, fi, F):`**

Starts the function `copy`, which makes one shifted row. Inputs: the number `v`; `gain`, a small multiplier that is 0 or a power
of two; `shift`, how many places to divide by; `fi`, v's fraction bits; `F`, the fraction bits wanted in the row.

**80: `    """gain*v*2^-shift, v with fi fraction bits, truncated to F fraction bits."""`**

The function's description: the output stands for gain × v / 2^shift, with v having fi fraction bits. Bits that do not fit in F
fraction bits are simply cut off (truncated), not rounded.

**81: `    n = F - fi - shift`**

Works out how far to move the bits. Going from fi to F fraction bits means moving left by F - fi; dividing by 2^shift means moving
right by `shift`. `n` is the two combined: positive means left, negative means right. Example: 23 - 20 - 8 = -5.

**82: `    return (gain * v) << n if n >= 0 else (gain * v) >> -n`**

Multiplies v by gain, then shifts left by n if n is 0 or more, or right by -n if n is negative (dropping the low bits). Returns
the row. Example: v = 603776, gain = 4, n = -5 gives 2415104 >> 5 = 75472. In hardware, multiplying by a power of two is only
wiring.

#### `finish` (line 84)

**84: `def finish(main, terms, fi, F, fo):`**

Starts the function `finish`, which adds everything for one output. Inputs: `main`, the number being rotated; `terms`, a list of
pairs (row, 1 if it is to be subtracted); and the fraction bits of the input (`fi`), of the rows (`F`) and of the output (`fo`).

**85: `    """main + sum of terms (row, 1 = subtract), rounded from F to fo fraction bits. Returns (value, rows, fits?)."""`**

The function's description. It returns three things: the rounded result, how many rows were added, and for each phase whether the
result fitted in the available bits.

**86: `    w, rnd = F + 1, 1 << (F - fo - 1)`**

`w` is the adder's width: F fraction bits plus one sign bit (24 when F = 23). `rnd` is half of one output step; adding it before
cutting bits off rounds to nearest. With F = 23 and fo = 20, three bits will be cut, so rnd = 1 << 2 = 4.

**87: `    rows = [(main << (F - fi)) + (rnd if fo >= fi else 0)]          # the rounding bit fits below main's LSB`**

Starts the list of rows with `main`, shifted left to have F fraction bits. That shift leaves zeros at the bottom. If fo >= fi, the
rounding bit falls on one of those zeros, so it can be included in this row for free; otherwise 0 is added. Example: 857296 × 8 +
4 = 6858372.

**88: `    rows += [np.where(n == 1, ~t, t) for t, n in terms]`**

Adds each term to the list. `n` is the subtract flag: where it is 1 the bits of t are inverted (`~t`), elsewhere t is used as it
is. Since `-t = ~t + 1`, a +1 is still owed for each inverted row; line 90 supplies it.

**89: `    if fo < fi: rows.append(np.full_like(main, rnd))                # it does not: a row of its own`**

If the output has fewer fraction bits than the input (fo < fi), the rounding bit would land on a used bit of `main`. So it gets a
row of its own: an array the same shape as `main` filled with `rnd`. This costs one more row in the hardware.

**90: `    s = add_rows(rows, [n for _, n in terms], w)`**

Adds all rows with `add_rows` (line 42). The second input is the list of all subtract flags: each is 1 exactly when a +1 is owed
(line 88) and 0 otherwise. Output: `s`, the total, still with F fraction bits and cut to w bits.

**91: `    true = (main << (F - fi)) + rnd + sum(np.where(n == 1, -t, t) for t, n in terms)`**

Computes the same total with ordinary arithmetic and no width limit: main + rounding + each term added or subtracted. Output:
`true`, the correct answer even if it would be too large for w bits. This line is only a check, not part of the hardware.

**92: `    result = s >> (F - fo)`**

Removes the extra low bits (F - fo = 3 of them), giving the result with fo fraction bits. The rounding bit was already added on line 87, so
this rounds to nearest. Example, X1: 6762725 / 8 = 845340.6, so result = 845340.

**93: `    return result, len(rows), s == true`**

Returns three things: the result; `len(rows)`, the number of rows added (6 in stage 1, 8 in stage 2); and `s == true`, which is True for each
phase where the sum fitted in the adder's width and False where it wrapped.

#### `stage1` (line 95)

**95: `def stage1(X, Y, mag, neg, fi, fo, F):`**

Starts stage 1. Inputs: the table values `X` and `Y`; `mag` and `neg`, the size and sign of d; and the fraction bits of the input
(`fi`), the output (`fo`) and the rows (`F`). It returns the rotated X and Y.

**96: `    F = fi + 17 if F == 'full' else F`**

If F was given as the word 'full', it is replaced by fi + 17. The largest division in stage 1 is by 2^17, so 17 extra fraction
bits means nothing is ever cut off. If F is already a number it is left alone.

**97: `    one = np.ones_like(X)`**

Makes an array of ones with the same shape as X. It is the subtract flag for the three d² rows, which are always subtracted
(line 105).

#### `stage1.half` (line 98)

**98: `    def half(main, other, sgn):`**

Starts an inner function that computes one output, X or Y, since both use the same pattern. Inputs: `main`, the number being
updated; `other`, the one multiplied by d; and `sgn`, which is 1 if the d × other part is to be subtracted.

**99: `        row_a = copy(other, DIG['a'][mag], 8, fi, F)            # |d| = a + b, or a - b`**

The first row for |d| × other / 2^8. |d| is built as a + b (or a - b), each 0 or a power of two; `DIG['a'][mag]` looks up a. Example, X1:
d = 5 has a = 4, so row_a = 603776 × 4 × 8 / 256 = 75472. The 8 is because the row has 3 more fraction bits than Y0.

**100: `        row_b = copy(other, DIG['b'][mag], 8, fi, F)`**

The second row, in the same way with b. Example, X1: b = 1, so row_b = 603776 × 8 / 256 = 18868.

**101: `        sub_b = sgn ^ DIG['b_neg'][mag]`**

Says whether row_b is subtracted. Normally that is the same as for row_a (`sgn`). For |d| = 3 = 4 - 1, `b_neg` is 1 and XOR reverses the
flag. Example, X1: sgn = 1 and b_neg = 0, so sub_b = 1: both are subtracted.

**102: `        row_sq1 = copy(main, DIG['sq1'][mag], 17, fi, F)        # d*d = sq1 + sq2 + sq3`**

The first row for d² × main / 2^17. d² is sq1 + sq2 + sq3, each 0 or a power of two. Example, X1: d² = 25 = 1 + 8 + 16, so sq1 = 1 and
row_sq1 = 857296 × 8 / 131072 = 52.3, cut to 52.

**103: `        row_sq2 = copy(main, DIG['sq2'][mag], 17, fi, F)`**

The second one. Example, X1: sq2 = 8, so row_sq2 = 857296 × 8 × 8 / 131072 = 418.6, cut to 418.

**104: `        row_sq3 = copy(main, DIG['sq3'][mag], 17, fi, F)`**

The third one. Example, X1: sq3 = 16, so row_sq3 = 857296 × 16 × 8 / 131072 = 837.2, cut to 837.

**105: `        t = [(row_a, sgn), (row_b, sub_b), (row_sq1, one), (row_sq2, one), (row_sq3, one)]`**

Collects the five rows, each paired with its subtract flag (1 = subtract). The d² rows always have `one`, because they belong to the
cosine, 1 - d²/2^17, and d² is never negative.

**106: `        return finish(main, t, fi, F, fo)`**

Passes `main` and the five rows to `finish` (line 84), which adds and rounds them. With `main` itself that makes 6 rows. Returns
(result, number of rows, fitted or not).

**107: `    out_x = half(X, Y, neg ^ 1)`**

Computes X1. Main is X, other is Y. The formula has `- d × Y0`, so the d rows are subtracted when d is positive: the flag is `neg ^ 1`,
the opposite of neg. `out_x` holds three things: the value, the row count and whether it fitted. Example: X1 = 845340.

**108: `    out_y = half(Y, X, neg)`**

Computes Y1. Main is Y, other is X. The formula has `+ d × X0`, so the d rows are subtracted only when d is negative: the flag is `neg`.
Example: Y1 = 620405.

**109: `    return out_x, out_y`**

Returns both results, X's first.

#### `stage2` (line 111)

**111: `def stage2(X, Y, r, rev, fi, fo, F):`**

Starts stage 2. Inputs: `X` and `Y` from stage 1; the left-over angle `r`; `rev`, which is 1 to rotate the opposite way; and the
fraction bits of input, output and rows, as on line 95.

**112: `    """Radix-4 Booth recoding of r: digit i = r[2i-1] + r[2i] - 2*r[2i+1], in -2..2, weight 4^i."""`**

The function's description. "Radix-4 Booth recoding" rewrites r as 7 digits, each -2, -1, 0, 1 or 2, where digit i is worth 4^i.
Multiplying by such a digit needs only a shift and perhaps a subtraction. It means 7 rows instead of the 14 that using one row per
bit of r would need.

**113: `    F = fi + U if F == 'full' else F`**

If F is the word 'full', it becomes fi + 21. The largest division in stage 2 is by 2^21, so no bits are ever cut off. Otherwise F
is unchanged.

**114: `    bit = lambda k: (r >> k) & 1 if k >= 0 else np.zeros_like(r)`**

Defines a small function that returns bit k of r, as 0 or 1: shift right by k and keep the lowest bit. For k = -1, which digit 0
asks for, there is no such bit, so it returns zeros of the same shape as r.

**115: `    digs = [bit(2 * i - 1) + bit(2 * i) - 2 * bit(2 * i + 1) for i in range(ANG['r_bits'] // 2)]`**

Makes the 7 digits (i = 0 to 6, since r_bits // 2 = 7). Digit i looks at three neighbouring bits of r: 2i-1 and 2i count +1 each,
and 2i+1 counts -2. Output: `digs`, a list with the lowest digit first. Example: r = 2391 gives -1, 2, 1, 1, 1, -2, 1 (section 4.3).
In the debugger `n` stops here once per digit; `un` goes on to the next line.

#### `stage2.half` (line 116)

**116: `    def half(main, other, flip):`**

Starts an inner function that computes one output, as on line 98. `flip` is 1 if a positive digit means the row is to be
subtracted.

**117: `        t = []`**

Starts an empty list for the (row, subtract flag) pairs.

**118: `        for i, g in enumerate(digs):`**

Goes through the 7 digits. `enumerate` gives the number i (0 to 6) together with the digit `g`.

**119: `            row = copy(other, np.abs(g), U - 2 * i, fi, F)`**

The row for this digit: |g| × other / 2^(21 - 2i). The division by 2^21 turns r into radians, and 2i accounts for the digit being worth
4^i. Example, X2, digit 6: g = 1, so row = 620405 × 8 / 2^9 = 9693.8, cut to 9693.

**120: `            sub = (g < 0).astype(np.int64) ^ flip`**

The subtract flag: 1 if the digit is negative, reversed (XOR) if `flip` is 1. Example, X2 (flip = 1): digit 6 is positive, so sub = 1 and the
row is subtracted; digit 5 is -2, so sub = 0 and its row is added.

**121: `            t.append((row, sub))`**

Adds the pair to the list, and the loop goes on with the next digit.

**122: `        return finish(main, t, fi, F, fo)`**

Passes `main` and the 7 rows to `finish` (line 84). That makes 8 rows, or 9 if the rounding bit needs its own (line 89). Returns
(result, number of rows, fitted or not).

**123: `    out_x = half(X, Y, rev ^ 1)`**

Computes X2. Normally (rev = 0) X subtracts r × Y, so a positive digit's row is subtracted and flip is 1. With rev = 1 the rotation goes the
other way. Example: X2 = 844633.

**124: `    out_y = half(Y, X, rev)`**

Computes Y2. Y adds r × X, so flip is 0 normally, and 1 when rev = 1. Example: Y2 = 621369.

**125: `    return out_x, out_y`**

Returns both results, X's first.

### 7.6 The whole calculation

#### `run` (line 127)

**127: `def run(P, info=None, name=None, **widths):`**

Starts `run`, which does the whole calculation. Inputs: `P`, the phases; `info`, an optional dictionary to be filled with extra
results; `name`, which is ignored (line 226 passes it along with the other settings); and `**widths`, which collects any other
named settings into a dictionary.

**128: `    """P: phases, 20 bits = one turn (numpy array). widths: tab, mid, out, row1, row2, drop, each by default the`**

The function's description, first part: P is an array of 20-bit phases, and the width settings that can be given are tab, mid,
out, row1, row2 and drop. Any that are not given take a default.

**129: ``    designer's choice (`chosen:` in the YAML). Returns X, Y with `out` fraction bits."""``**

Second part: the defaults are the designer's choice, stored under `chosen` in the YAML file. The outputs are X and Y, stored with
`out` fraction bits.

**130: `    tab, mid, out, row1, row2, drop = ({**CFG['chosen'], **widths}[k] for k in ('tab', 'mid', 'out', 'row1', 'row2', 'drop'))`**

`{**CFG['chosen'], **widths}` merges two dictionaries; where both have a setting, the one in `widths` wins. The six values are
then read into six variables. By default: tab, mid and out = 20 (fraction bits after the table, stage 1 and stage 2), row1 and
row2 = 23 (fraction bits of the rows in each stage), and drop = 4.

**131: `    P = np.asarray(P, dtype=np.int64)`**

Makes sure P is a numpy array of 64-bit integers, so that all the bit operations below work. If it already is one, nothing
changes.

**132: `    s0, s1, s2 = (P >> 17) & 1, (P >> 18) & 1, (P >> 19) & 1`**

Takes bits 17, 18 and 19 of P, each 0 or 1. Together they say which eighth of the turn the angle is in: s2 says which half-turn,
s1 which quarter of that half, and s0 which eighth of that quarter. For P = 105850 (36.34°) all three are 0.

**133: `    sl = np.where(s0 == 1, ((P >> 13) & 15) ^ 15, (P >> 13) & 15)`**

Finds the slice number, 0 to 15, from bits 13 to 16 of P. In odd eighths (s0 = 1) it is also XOR-ed with 15, which counts
backwards (0 becomes 15, 1 becomes 14). The table covers only 0° to 45°, and the next 45° is its mirror image. Example: slice 12.

**134: `    TX, TY = tables(tab, drop)`**

Computes the two 16-entry tables (line 56) with `tab` fraction bits and the chosen `drop`. `TX` holds the cosines and `TY` the
sines.

**135: `    swap = s0 ^ s1                              # the one swap, before the rotation (docs/future_work.md section 8)`**

`swap` is 1 when exactly one of s0 and s1 is 1. It means that X and Y must be exchanged, because cos(90° - A) = sin(A). One swap
here does the work of two: the mirror image within a quarter-turn (s0), and the step into the next quarter-turn (s1).

**136: `    X0, Y0 = np.where(swap == 1, TY[sl], TX[sl]), np.where(swap == 1, TX[sl], TY[sl])`**

Reads the tables at slice `sl`. Where swap is 1, X0 comes from the sine table and Y0 from the cosine table; elsewhere it is the
normal way round. Outputs: X0 and Y0, the starting point. Example: 857296 and 603776.

**137: `    mag, neg, r = angle(P)                      # rotation reversed when SECTOR[1] = 1: only the row signs change`**

Calls `angle` (line 62) to get the size and sign of d, and the left-over angle r. The comment explains the next two lines: when s1
= 1 (SECTOR[1]), the point is the mirror image of the real one, so it must be rotated the opposite way. That only changes which
rows are added or subtracted.

**138: `    (X1, n1, ok1), (Y1, _, ok2) = stage1(X0, Y0, mag, neg ^ s1, tab, mid, row1)`**

Runs stage 1 (line 95). `neg ^ s1` flips the sign of d where s1 is 1. The output is unpacked: `X1` and `Y1` are the rotated
values, `n1` the number of rows, and `ok1` and `ok2` say whether X and Y fitted. The second row count is the same as the first, so
it goes into `_`, the usual name for a value not needed.

**139: `    (X2, n2, ok3), (Y2, _, ok4) = stage2(X1, Y1, r, s1, mid, out, row2)`**

Runs stage 2 (line 111) on X1 and Y1 with the left-over angle r, passing s1 as `rev` to reverse the rotation where needed. Outputs:
`X2` and `Y2`, the row count `n2`, and the fit flags `ok3` and `ok4`.

**140: `    if info is not None:`**

Does the next three lines only if the caller passed a dictionary as `info`.

**141: `        k = 2.0 ** (20 - out)`**

`k` converts a value with `out` fraction bits to units of 2^-20. With out = 20, k is 1; with out = 19, k is 2.

**142: `        info.update(rows=(n1, n2), over=sum(int((~ok).sum()) for ok in (ok1, ok2, ok3, ok4)),`**

Writes results into the caller's dictionary. `rows` is the pair of row counts for stages 1 and 2, e.g. (6, 8). `over` counts
results that did not fit: `~ok` is True where it did not, `.sum()` counts those, and the outer `sum` adds the four counts (X and
Y, stages 1 and 2).

**143: `                    rng=(min(X2.min(), Y2.min()) * k, max(X2.max(), Y2.max()) * k))`**

Also writes `rng`, the smallest and the largest value found in X2 or Y2 over all phases, converted to units of 2^-20 by k. It
shows how close the results come to the limits.

**144: `    X3, Y3 = np.where((s2 ^ s1) == 1, -X2, X2), np.where(s2 == 1, -Y2, Y2)`**

Puts the signs right for the other parts of the circle. X is negated where exactly one of s2 and s1 is 1 (second and third
quarter-turns, where a cosine is negative). Y is negated where s2 is 1 (second half-turn, where a sine is negative). Example: 844633
and 621369, unchanged since s1 = s2 = 0.

**145: `    return X3, Y3`**

Returns the final X and Y.

### 7.7 Checks and measurements

**148: `# ---- checks and measurements ----`**

A comment. It marks the start of the functions that check and measure the model.

#### `direct` (line 149)

**149: `def direct(P):`**

Starts `direct`, which computes the same thing as `run` in plain arithmetic. Input: the phases `P`.

**150: `    """The same arithmetic written as formulas (no rows), 20 fraction bits, for checking run(). Returns X, Y, d, r."""`**

The function's description. There are no rows, inverted bits or limited widths here, only formulas, with 20 fraction bits. If
`direct` and `run` agree for every phase, the row-by-row version is right. It returns X, Y, d and r.

**151: `    s0, s1, s2 = (P >> 17) & 1, (P >> 18) & 1, (P >> 19) & 1`**

Takes bits 17, 18 and 19 of P, which give the eighth of the turn. Same as line 132.

**152: `    sl = np.where(s0 == 1, ((P >> 13) & 15) ^ 15, (P >> 13) & 15)`**

Finds the slice number, counted backwards in odd eighths. Same as line 133.

**153: `    TX, TY = tables(20)`**

Computes the two tables with 20 fraction bits. `drop` is not given, so it is 0: the values are not shrunk for headroom.

**154: `    X0, Y0 = np.where(s0 != s1, TY[sl], TX[sl]), np.where(s0 != s1, TX[sl], TY[sl])`**

Reads X0 and Y0 from the tables, exchanged where s0 and s1 differ. `s0 != s1` means the same as `swap == 1` on lines 135 and 136.

**155: `    z = (P & 8191) - 4096`**

Computes the fine angle z by ordinary subtraction: the lowest 13 bits of P (8191 is 0x1FFF) minus 4096. Same result as line 64.

**156: `    m = np.where(z < 0, -1 - (z >> 6), z >> 6)`**

Computes the size m, 0 to 63. `z >> 6` is zt from line 65; where z is negative, -1 - zt is used, which is the same as `~zt` on
line 67.

**157: `    d = np.searchsorted(ANG['thresholds'], m, side='right') * np.where(z < 0, -1, 1)`**

Finds d with its sign. `np.searchsorted(..., side='right')` returns how many thresholds are less than or equal to m, the same
count as line 68. It is multiplied by -1 where z is negative and by 1 elsewhere. Output: d, -6 to 6.

**158: `    r = ((3217 * z + 128) >> 8) - 8192 * d - np.sign(d) * EXTRA[abs(d)]`**

Computes r in one formula. `(3217 * z + 128) >> 8` is z × 3217/256 rounded to nearest, i.e. z in steps of 2^-21 rad. The stage 1
angle is then subtracted: 8192 × d, and the small correction with the same sign as d (`np.sign` gives -1, 0 or 1).

**159: `    q = 1 - 2 * s1                              # rotation direction`**

`q` is 1 when s1 = 0 and -1 when s1 = 1. Multiplying by it reverses the direction of rotation, as lines 138 and 139 do with flags.

**160: `    X1 = (X0 * 2**17 - 512 * q * d * Y0 - d * d * X0 + 2**16) >> 17`**

Stage 1 for X: the formula on line 4, with everything multiplied by 2^17 to avoid fractions (so d × Y0 / 2^8 becomes 512 × d ×
Y0). Adding 2^16, which is half of 2^17, and then shifting right by 17 divides and rounds to nearest. Output: X1.

**161: `    Y1 = (Y0 * 2**17 + 512 * q * d * X0 - d * d * Y0 + 2**16) >> 17`**

Stage 1 for Y, in the same way. The d part is now added and uses X0, and the d² part uses Y0. Output: Y1.

**162: `    X2, Y2 = (X1 * 2**21 - q * r * Y1 + 2**20) >> 21, (Y1 * 2**21 + q * r * X1 + 2**20) >> 21`**

Stage 2 for X and Y: the formulas on line 6, multiplied by 2^21. X subtracts r × Y1 and Y adds r × X1, both reversed if q is -1.
Adding 2^20 (half of 2^21) and shifting right by 21 rounds to nearest. Outputs: X2 and Y2.

**163: `    return X2 * (1 - 2 * (s1 ^ s2)), Y2 * (1 - 2 * s2), d, r`**

Puts the final signs on. `1 - 2 * bit` is 1 when the bit is 0 and -1 when it is 1, so X is negated where s1 and s2 differ and Y
where s2 = 1, as on line 144. Returns X, Y, d and r.

#### `check_csa` (line 165)

**165: `def check_csa(n=2000, w=24):`**

Starts `check_csa`, which tests `csa` (line 36) against the project's own library. Inputs: `n`, the number of random tests (2000),
and `w`, the width in bits (24).

**166: `    from TwosCmpltLib import TwoCmplt, csA3`**

Loads two things from `lib/TwosCmpltLib.py`: `TwoCmplt`, a class for fixed-width integers, and `csA3`, its three-input carry-save
adder. Loading here rather than at the top means it happens only when this check is run.

**167: `    v = np.random.default_rng(1).integers(0, 1 << w, (n, 3))`**

Makes a table of n rows and 3 columns of random whole numbers from 0 to 2^w - 1. The 1 in `default_rng(1)` is the seed, so the
same "random" numbers come out on every run.

**168: `    bad = 0`**

Starts the count of wrong answers at 0.

**169: `    for a, b, c in v.tolist():`**

Goes through the n tests. `.tolist()` turns the numpy table into plain Python lists, and each row of three is unpacked into a, b
and c.

**170: `        s, cy = csA3(*(TwoCmplt(k, nbits=w) for k in (a, b, c)))`**

Converts a, b and c to `TwoCmplt` numbers of w bits and passes all three to the library's `csA3` (the `*` spreads them out as
separate inputs). Outputs: `s`, the sum, and `cy`, the carry.

**171: `        bad += (s.val, cy.val) != csa(a, b, c, w)`**

Compares the library's pair of values (`.val` is the stored bits) with the pair from `csa`. The comparison is True (counted as 1)
if they differ and False (0) if they match, so `bad` goes up by one for each mismatch.

**172: `    return bad, n`**

Returns the number of wrong answers and the number of tests. The expected result is (0, 2000).

#### `measure` (line 174)

**174: `def measure(P, X, Y, frac, drop=0):`**

Starts `measure`, which works out how accurate a set of results is. Inputs: the phases `P`, the results `X` and `Y`, `frac`, their
number of fraction bits, and `drop`, the shrinkage used in the tables.

**175: `    k = 2.0 ** (20 - frac)`**

`k` converts values with `frac` fraction bits to units of 2^-20, as on line 141.

**176: `    a = P * 2 * math.pi / ONE`**

Converts every phase to an angle in radians: P / 2^20 is the part of a turn, and multiplying by 2π gives radians.

**177: `    A = ONE - drop`**

`A` is the ideal length of the (X, Y) point: 1.0, stored as 1048576, minus `drop`. The deliberate shrinkage is thus not counted as
an error.

**178: `    e = np.concatenate([X * k - np.cos(a) * A, Y * k - np.sin(a) * A])`**

Computes the errors: X (in units of 2^-20) minus the exact cosine × A, and Y minus the exact sine × A. `concatenate` joins the two
arrays end to end. Output: `e`, one long array of errors.

#### `measure.spur` (line 179)

**179: `    def spur(v, tone):`**

Starts an inner function that finds the largest unwanted frequency (a "spur"). Inputs: `v`, the signal over one full turn, and
`tone`, a list of the positions in the spectrum where the wanted signal lies.

**180: `        f = np.abs(np.fft.fft(v))`**

`np.fft.fft` (the Fourier transform) splits the signal into its frequencies, and `np.abs` takes the size of each. Output: `f`,
where `f[j]` is the strength of the part that repeats j times per turn.

**181: `        t = f[1]`**

Saves the strength of the wanted signal. A cosine or sine repeats once per turn, so it is at position 1.

**182: `        f[tone] = 0`**

Sets the wanted signal's positions to 0, so that the next line sees only the unwanted ones. `t` was saved first and is not
affected.

**183: `        return 20 * math.log10(f.max() / t)`**

Takes the largest remaining strength, divides it by the wanted signal's, and converts to decibels: 20 × log10(ratio). Example:
-130 dB means the largest spur is about 3 million times weaker than the wanted signal. More negative is better.

**184: `    return dict(mx=f'{abs(e).max():7.2f}', rms=f'{math.sqrt((e**2).mean()):6.3f}', mean=f'{e.mean():+7.3f}',`**

Returns a dictionary of results as text, ready to print. `mx` is the largest error ignoring sign. `rms` is the root-mean-square
error: square all the errors, average, take the square root. `mean` is the plain average. In a format such as `7.2f`, 7 is the
width in characters and 2 the number of decimals; `+` always shows the sign.

**185: `                spc=f'{spur(X + 1j * Y, [1]):9.1f}', spx=f'{spur(X.astype(float), [1, ONE - 1]):7.1f}')`**

The last two results. `spc` is the spur of X + jY as one complex signal (`1j` is Python's √-1), whose wanted signal is at position
1 only. `spx` is the spur of X alone. A real signal appears twice in the spectrum, at positions 1 and 2^20 - 1, so both are
removed.

### 7.8 One phase, step by step

**188: `# ---- one phase, step by step (lib/step_by_step.py) ----`**

A comment. It marks the start of the functions that show one phase step by step. They are not part of the model. The work is done by
`lib/step_by_step.py` (`docs/step_by_step.md`).

#### `show_example` (line 189)

**189: `def show_example(P):`**

Starts `show_example`, which prints the steps. Input: one phase `P`.

**190: `    """Print every step of one phase: the names are the program's own variables, the numbers those of this run."""`**

The function's description: the names printed are those of the program's variables, so they can be typed in the debugger.

**191: `    a = P * 2 * math.pi / ONE`**

The phase as an angle in radians, for the exact values.

**192: `    head = dict(P=P, deg=f'{P * 360 / ONE:.4f}')`**

The numbers for the first line printed: the phase, and the angle in degrees with 4 decimals.

**193: `    end = dict(x=f'{math.cos(a) * ONE:.2f}', y=f'{math.sin(a) * ONE:.2f}')`**

The numbers for the last line printed: the exact cosine and sine times 2^20.

**194: `    sbs.show_example(__file__, run, P, CFG, head, end)`**

Prints the steps. It passes this file's name (for the line numbers), the calculation `run` with its input, the settings, and the two sets of
numbers.

#### `debug` (line 196)

**196: `def debug(P, stops):`**

Starts `debug`. Inputs: one phase `P`, and `stops`, a list of subroutine names to stop in.

**197: `    """Run one phase in Python's debugger, stopped at the start of run and at each function named in stops."""`**

The function's description.

**198: `    sbs.debug(__file__, run, P, stops, CFG['texts']['debug_head'])`**

Runs `run(P)` in the debugger with these stops. `debug_head` is the text printed first, with the stops and the most useful commands.

### 7.9 The program

**201: `# ---- the program ----`**

A comment. It marks the start of the program itself.

#### `report` (line 202)

**202: `def report():`**

Starts `report`, which checks the model and prints the accuracy table. It has no inputs.

**203: `    """The checks, and the accuracy of every variant."""`**

The function's description.

**204: `    assert [round(math.asin(k / 256) * 2**U) - 8192 * k for k in range(7)] == EXTRA.tolist()`**

Checks the `arcsin_extra` list. For k = 0 to 6 it computes arcsin(k/256) exactly, converts it to steps of 2^-21 rad, rounds, and
subtracts 8192 × k. If the seven answers do not equal `EXTRA`, the program stops with an error.

**205: `    assert (DIG['a'] + DIG['b'] * (1 - 2 * DIG['b_neg'])).tolist() == list(range(7))`**

Checks the recipe for |d| used on lines 99 to 101. a + b, or a - b where b_neg is 1 (`1 - 2 * b_neg` is then -1), must give exactly 0, 1,
2, 3, 4, 5, 6. If not, the program stops.

**206: `    assert (DIG['sq1'] + DIG['sq2'] + DIG['sq3']).tolist() == [k * k for k in range(7)]`**

Checks the recipe for d² used on lines 102 to 104. The three parts added together must give exactly 0, 1, 4, 9, 16, 25, 36. If not, the
program stops.

**207: `    import butterfly_model as bm`**

Loads the older 14-butterfly model under the short name `bm`, for the comparison on line 221. It is loaded here because only
`report` needs it, and loading it reads its table files.

**208: `    P, txt, w = np.arange(ONE), CFG['texts'], 24`**

Sets three variables. `P` is every phase of a full turn, 0 to 1048575. `txt` is the `texts` section of the settings, the texts to
print. `w` = 24 is the width in characters of the name column.

**209: `    xd, yd, d, rd = direct(P)`**

Runs the plain-arithmetic version on all phases. Outputs: `xd` and `yd`, its X and Y (compared on line 213); `d`; and `rd`, its r.

**210: `    x, y = run(P, row1='full', row2='full', drop=0)`**

Runs the hardware-style version with nothing cut off ('full' rows) and drop = 0, to match what `direct` does. The other widths
keep their default of 20. Outputs: `x` and `y`.

**211: `    bad, n = check_csa()`**

Runs the carry-save adder test (line 165). Outputs: `bad`, the number of wrong answers, and `n`, the number of tests (2000).

**212: `    print(setTmplt(txt['checks'], dict(n=ONE, csa=bad, ncsa=n, rbad=int((angle(P)[2] != rd).sum()),`**

Starts printing the check results by filling in the `checks` text. Here it supplies the number of phases, the adder's wrong
answers and number of tests, and `rbad`: the number of phases where r from `angle` (its third output, `[2]`) differs from r from
`direct`.

**213: `                                       xybad=int(((x != xd) | (y != yd)).sum()),`**

`xybad` is the number of phases where X or Y from `run` differs from `direct` (`|` means "or" here). All three wrong-answer counts
were 0 when this was run on 2026-12-16.

**214: `                                       drng=f'{d.min()}..{d.max()}', rrng=f'{rd.min()}..{rd.max()}')))`**

`drng` and `rrng` are texts giving the smallest and largest d and r. The run on 2026-12-16 printed -6..6 and -4471..4458. r needs
14 bits, since 13 signed bits reach only -4096 to 4095. The closing brackets end the `print` from line 212.

**215: `    print(setTmplt(txt['header'], dict(n=ONE, name=f'{"variant":{w}s}')))`**

Prints the heading of the results table from the `header` text. `{"variant":{w}s}` is the word "variant" padded with spaces to w =
24 characters, so that the columns line up.

#### `report.show` (line 216)

**216: `    def show(name, X, Y, frac, rows='-', over='-', rng='-', drop=0):`**

Starts an inner function that prints one line of the table. Inputs: the name, the results X and Y, their fraction bits, and
optionally the row counts, overflow count, range and drop. Those not given are printed as "-" (drop is 0).

**217: `        print(setTmplt(txt['row'], dict(name=f'{name:{w}s}', rows=f'{rows:>5s}', over=f'{over:>6s}', rng=rng,`**

Prints the `row` text with its placeholders filled in. The name is padded to 24 characters; `>5s` and `>6s` put the row counts and
the overflow count at the right of columns 5 and 6 characters wide.

**218: `                                        **measure(P, X, Y, frac, drop))))`**

Calls `measure` (line 174) and uses `**` to add its five results (mx, rms, mean, spc, spx) to the same dictionary. The closing
brackets end the `print` from line 217.

**219: `    a = P * 2 * math.pi / ONE`**

Converts every phase to radians, as on line 176.

**220: `    show('exact, rounded to 20', *(np.floor(f(a) * ONE + 0.5) for f in (np.cos, np.sin)), 20)`**

Prints the best possible result, for comparison: the exact cosine and sine × 2^20, rounded to the nearest whole number. The
expression in brackets does this for `np.cos` and then `np.sin`, and the `*` passes the two arrays as X and Y. The last 20 is the
fraction bits.

**221: `    X, Y = bm.run(P)`**

Runs the older 14-butterfly model on all phases. Outputs: its X and Y, with 2^20 standing for 1.0.

**222: `    X1, Y1 = bm.run(P & 0x1FFFF)                # first eighth-turn: no swap or inversion after the butterflies`**

Runs the older model again using only the lowest 17 bits of each phase (`0x1FFFF`), i.e. angles in the first eighth of a turn. No
signs or swaps are applied there, so X1 and Y1 show the range that comes straight out of the butterflies.

**223: `    show('14 butterflies', X, Y, 20, rng='%d..%d' % (min(X1.min(), Y1.min()), max(X1.max(), Y1.max())))`**

Prints the table line for the older model. `'%d..%d'` is filled with the smallest and the largest value of X1 and Y1. The row and
overflow counts are not given, so they show as "-".

**224: `    for v in CFG['variants']:`**

Goes through the list `variants` in the settings file. Each `v` is a dictionary with a name and one choice of widths to try.

**225: `        info = {}`**

Makes an empty dictionary for `run` to fill on lines 142 and 143. A new one is made for each variant.

**226: `        X, Y = run(P, info=info, **v)`**

Runs the model on all phases with this variant's settings. `**v` passes every entry of the dictionary as a named input: the
widths, and also `name`, which `run` accepts but ignores. Outputs: X and Y, plus the extra results in `info`.

**227: `        show(v['name'], X, Y, v['out'], '%d+%d' % info['rows'], str(info['over']), '%.0f..%.0f' % info['rng'], v.get('drop', 0))`**

Prints the variant's table line: its name, results and fraction bits, then the row counts as e.g. "6+8", the overflow count, the
range rounded to whole numbers, and the drop. `v.get('drop', 0)` uses 0 if the variant has no drop setting.

#### `main` (line 229)

**229: `def main():`**

Starts `main`, which reads the command line and decides what to do.

**230: `    """No phase given: the checks and the table. A phase: its steps; with --debug, the debugger too."""`**

The function's description, with the three ways to run the program (lines 10 to 12).

**231: `    ap = argparse.ArgumentParser(description='Two-stage Cordic rotation: docs/radix16_model.md')`**

Makes a reader for the command line. The description is shown by `--help`.

**232: `    ap.add_argument('phase', nargs='?', type=int, help='one phase, 0 to 1048575: print every step of it')`**

The first input: the phase. `nargs='?'` means that it may be left out; `type=int` that it must be a whole number.

**233: `    ap.add_argument('--debug', action='store_true', help='then step through it in the debugger (without a phase: the example)')`**

The option `--debug`. It is True when given and False otherwise.

**234: `    ap.add_argument('--stops', default=','.join(CFG['example']['stops']), help='functions to stop in, separated by commas')`**

The option `--stops`, followed by names separated by commas. Without it, the list in the YAML file is used: angle, stage1,
stage1.half, stage2, stage2.half.

**235: `    a = ap.parse_args()`**

Reads the command line. The answers are `a.phase`, `a.debug` and `a.stops`.

**236: `    if a.phase is None and not a.debug: return report()`**

No phase and no `--debug`: run the checks and the table, and finish.

**237: `    P = CFG['example']['phase'] if a.phase is None else a.phase`**

Takes the phase given. With `--debug` alone, it takes the example of the YAML file, 105850.

**238: `    if not 0 <= P < ONE: ap.error('the phase must be 0 to 1048575')`**

Stops with a message if the phase is outside one turn.

**239: `    stops = [s for s in a.stops.split(',') if s]`**

Cuts the list of names at the commas, leaving out empty ones.

**240: `    unknown = [s for s in stops if s not in sbs.def_lines(__file__)]`**

Finds names that are not subroutines of this file.

**241: `    if unknown: ap.error(f'no function {", ".join(unknown)}; there are: {", ".join(sbs.def_lines(__file__))}')`**

If there are any, stops with a message that also lists the names that exist.

**242: `    show_example(P)`**

Prints the steps of the phase.

**243: `    if a.debug: debug(P, stops)`**

With `--debug`, then starts the debugger.

#### Starting the program

**246: `if __name__ == '__main__':`**

`__name__` is `'__main__'` only when this file is run directly. If another program imports the file to use its functions, the
condition is False and nothing is run.

**247: `    main()`**

Runs the main program (line 229).
