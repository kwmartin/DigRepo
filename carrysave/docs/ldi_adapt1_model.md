# The adaptive resonator: `models/ldi_resonator/ldi_adapt1_model.py`

How the program finds the frequency of a tone and follows it, from the idea down to every line.

- [How to run it, and how to step through it in the debugger](#how-to-run-it-and-how-to-step-through-it-in-the-debugger)

1. [The calculation in short](#1-the-calculation-in-short)
2. [What every subroutine does](#2-what-every-subroutine-does)
3. [The resonator](#3-the-resonator)
4. [The update of k](#4-the-update-of-k)
5. [Stepping through the example in the debugger](#5-stepping-through-the-example-in-the-debugger)
6. [Words and symbols](#6-words-and-symbols)
7. [Line by line](#7-line-by-line)
8. [Clock speed and power](#8-clock-speed-and-power)
9. [The papers, and what differs from them](#9-the-papers-and-what-differs-from-them)

One example is used everywhere: a tone of **0.0156 cycles per clock period** with amplitude 0.5; the program starts at the wrong frequency, 0.03.
Shown is its **third update**, in periods 33 to 48. Every number given for it is the value of the variable of that name, unless it is marked "by hand".

The program is the exact integer model of the circuit LDI_ADAPT1 (`dsp/ldi/ldi_adapt1.yml`). `models/ldi_resonator/check_ldi_adapt1.py` compares the two.

**In short:** the circuit runs at up to 932 MHz and uses 9.3 mW at 400 MHz (section 8, with the conditions). The method comes from two papers (section 9).

## How to run it, and how to step through it in the debugger

In a terminal, go to the CarrySave folder first; the program is always started from there. `docs/README.md` says where that folder is, and
how to get `vy`, the project's Python.

**To step through the example in the debugger:**

    vy models/ldi_resonator/ldi_adapt1_model.py --debug

The program first prints every step of the update with its numbers. Then it stops before the first line of `run` and shows `(Pdb)`, which means that
the debugger is waiting for you to type a command:

| Type | Effect |
|---|---|
| `n` | run the line marked `->` and go to the next one |
| `s` | step into the subroutine called on this line |
| `c` | continue to the next stop: the start of `Update.load_p`, `Update.load_k` or `Update.load_mun` |
| `p old, new` | print variables, here old and new |
| `q` | quit |

**To print the steps without the debugger:**

    vy models/ldi_resonator/ldi_adapt1_model.py --example

**To measure how well it works**, over 30 pairs of start and tone frequency, with three amplitudes and three step sizes (about 4 seconds):

    vy models/ldi_resonator/ldi_adapt1_model.py

The example's tone, start, amplitude and step size are in `models/ldi_resonator/ldi_adapt1_model.yaml`, under `example`. Section 5 has a route through
the example: what to type at each stop, and the numbers you should then see.

## 1. The calculation in short

The input x_in holds a tone. The circuit splits it into two outputs: **x_fb**, the tone alone, and **x_e**, everything else. For that it needs one
number that fits the tone's frequency f: k = 2 sin(πf). The program starts with a wrong k and corrects it every 16 clock periods until it fits.

| Step | What happens | Example, third update |
|---|---|---|
| **Resonator** (every period) | An oscillator at the frequency that k stands for is pulled along by the input. x_e = x_in − x_fb is what it does not explain. | k stands for 0.02916; the tone is at 0.0156 |
| **Correlate** (every period) | Add up x_e, with its sign changed wherever x_s is negative: `acc`. x_s is a second signal of the oscillator. | acc = 1191712, which is 2.273 |
| **Size** (once in 16 periods) | Average the size of x_s: `P`. | P: 2508 to 2080, which is 0.508 |
| **Correct k** (once) | k ← k − mun · acc | k: 3069817 to 3011047, so 0.02916 becomes 0.02860 |
| **Step size** (once) | Bring `mun` nearer to mu / P, without dividing. | mun: 1630 to 1921; the target is 2012 |

One update moves k only a little. After 25 of them, 400 periods, k stands for 0.01559, and it stays at 0.0156 from then on.

### 1.1 The idea of the correlation: the error itself says which way k is wrong

If k fits, the oscillator reproduces the tone and x_e becomes zero. If not, something is left in x_e. Its size alone does not say whether k is too
large or too small. The **sign** of x_e compared with x_s does. Measured with k held fixed (tone 0.0156, amplitude 0.5, average over 6000 periods):

| k stands for | average of sign(x_s) · x_e |
|---|---|
| 0.012 | −0.098 |
| 0.014 | −0.048 |
| **0.0156** (the tone) | 0.000 |
| 0.018 | +0.080 |
| 0.022 | +0.200 |
| 0.030 | +0.303 |

Negative means k is too small, positive means k is too large. So subtracting a small multiple of this average from k always moves it the right way,
and the movement stops by itself at the tone.

**Why only the sign of x_s?** The usual form multiplies x_s by x_e. Taking the sign needs no multiplier: x_e is added or subtracted. The designer chose
this "sign form" on 2026-12-27 (`docs/decisions.md`).

### 1.2 The idea of the step size: the same speed for loud and quiet tones

A tone ten times quieter gives a sum ten times smaller, and k would move ten times more slowly. So the step is divided by the size of the signal:
the step size is mun = mu / P, where P is the average of |x_s| and mu is a fixed number, 2^−10, 2^−11 or 2^−12.

### 1.3 The idea of the divider: improve the old quotient instead of dividing

A divider circuit is large. But P changes slowly, so the last quotient is nearly right already. If mun were exactly mu / P, then P · mun would be mu.
Whatever is missing is added:

    mun ← mun − P · mun + mu

Each such step multiplies the distance from the right value by (1 − P). In the example P with its small addition is 0.509, and the target is
2012: the distance goes from 382 to 187 to 91 (by hand: 2012 − 1630, 2012 − 1825, 2012 − 1921), about half each time.

**Why does a quiet tone take longer?** With P = 0.05 only a twentieth of the distance goes at each step. With an exact
division the tests of `models/ldi_resonator/test_ldi_adapt1.py` settle 23 to 48 periods sooner after a step of frequency or amplitude, 160 sooner with
mu = 2^−12, and 337 sooner when a lost tone returns.

## 2. What every subroutine does

In the order of the file. "Hardware" marks the ones that describe the circuit; the others measure or display.

- `sx` (line 24), hardware (only wires). Keeps the low n bits of a number and reads them as a signed number, as a bus of n bits does. Everything that does not fit is lost, as in the circuit.
- `product` (line 30), hardware: the multiplier KM_CS_MULT4. Multiplies a 24-bit signal by k, 4 bits of the signal at a time, and drops the same bits as the circuit. Used twice by `resonator`.
- `resonator` (line 41), hardware: LDI_RSNTR6. One clock period of the oscillator. In: the input, the two state registers and k. Out: the new states, x_e, x_s and x_fb. Section 3.
- `schedule` (line 53). Lists which job the single shared multiplier has in each of the 16 periods. In the circuit these are gates that decode the period counter. `--widths` uses it to say whether a choice of widths fits into 16 periods at all.
- `Correlator` (line 66), hardware: LDI_CORR. Holds the two running sums. One object serves many cases side by side.
- `Correlator.__init__` (line 69). Sets the sums to 0.
- `Correlator.mean` (line 73). The sum of |x_s| divided by 16, with as many fraction bits as P has. Only wires in the circuit.
- `Correlator.step` (line 77). One period: adds x_e or −x_e to one sum and |x_s| to the other. In period 0 it saves the finished sum and starts again.
- `Update` (line 85), hardware: LDI_UPDT. Holds P, mun, k and the multiplier's register. Section 4.
- `Update.__init__` (line 87). The start values: k as given, P almost 1, mun = mu.
- `Update.step` (line 95). One period: looks up the job and calls one of the next five.
- `Update.k_digit` (line 107). A quarter of the product mun · acc: one 4-bit digit of mun. Called in periods 1 to 4.
- `Update.d_digit` (line 116). A third of the product (P + Pmin) · mun: one digit of P + Pmin. Called in periods 8 to 10 and 12 to 14.
- `Update.load_k` (line 128). Subtracts the finished product from k, and keeps k between 2^−5 and 0.5. Period 5.
- `Update.load_mun` (line 136). One divider step (section 1.3). Periods 11 and 15. With the setting `exact_division` it divides instead: not hardware, but the reference that the tests compare with.
- `Update.load_p` (line 146). The new average size P. Period 0.
- `Loop` (line 153), hardware: LDI_ADAPT1. Resonator, correlator and update connected.
- `Loop.__init__` (line 155). Turns the start frequency into k and clears the registers.
- `Loop.step` (line 161). One period of the whole circuit. All three parts see the registers as they were before the clock edge.
- `to_int` (line 170). Turns a signal between −1 and 1 into the circuit's 24-bit integers.
- `simulate` (line 175). Runs the whole circuit over many periods for many cases at once, and returns the k of every period. The checks and plots use its `trace` to get the other signals too.
- `example_step` (line 196). One period of the worked example.
- `prepare` (line 203). Runs the example up to the update that is shown, so that the debugger does not stop in the earlier ones.
- `run` (line 211). The 16 periods that are shown. The debugger starts here.
- `show` (line 220). Prints the example and starts the debugger. Uses `lib/step_by_step.py` (`docs/step_by_step.md`).
- `pairs` (line 230). The 30 pairs of different start and tone frequencies from 6 frequencies: 6 · 5 = 30.
- `measure` (line 236). Simulates the 30 pairs for every amplitude and step size. Returns how many settle, how fast, and how exact k is at the end.
- `jump` (line 256). One test in which the amplitude jumps, or the tone disappears and returns.
- `report_jumps` (line 268). Runs `jump` for all cases and prints the result (`--jumps`).
- `run_case` (line 277). Calls `measure` with some settings changed. A choice that does not fit into 16 periods gives a message instead of numbers.
- `main` (line 283). Reads the options and prints the main report.

## 3. The resonator

### 3.1 What it calculates

An oscillator with two memories, o0 and o1. In every period, with G = 2^−4 = 1/16:

    o1 ← o1 − k · o0
    x_fb = −(2 · o0 + k · o1)
    x_e  = x_in − x_fb
    o0 ← o0 + k · o1 − G · x_e
    x_s  = 2 · o1

(o1 on the right side of the second and fourth lines is the new one.) Without the last term of o0, the two memories would exchange their content for ever, at the
frequency f with k = 2 sin(πf): a free oscillator. The term G · x_e pulls it towards the input. When it matches the tone in frequency, size and phase, x_e
is zero and nothing pulls any more. This is Fig. 3 of [1] (section 9) with one resonator.

### 3.2 What the program does differently, and why

- **Four extra bits.** Sums inside a period have 28 bits, 4 more than the registers, so that dropping bits hurts less.
- **`~o0` in place of −o0.** Inverting the bits gives −o0 − 1. This saves an adder. The extra 1 is multiplied by k, less than 0.5, so it is less than half of the last bit.
- **`+ 10`.** Dropping the 4 extra bits rounds down. Adding 8, half of 16, first makes it rounding to nearest. The other 2 make up for what `product` loses: four of its six rows are cut, each by half a unit on average.

## 4. The update of k

### 4.1 The numbers and their units

| Variable | Stands for | Its 1.0 is |
|---|---|---|
| `o0, o1, xe, xs, xfb` | the signals | 2^23 |
| `k` | 2 sin(πf), in the register | 2^24 |
| `k20` | the same in the resonator's table: the top 20 bits | 2^20 |
| `acc` | sum of sign(x_s) · x_e over 16 periods, from the top 20 bits of the signals | 2^19 |
| `mean, p` | average of \|x_s\| | 2^12 |
| `mun, mu` | the step size and its target's numerator | 2^20 |

These widths were chosen by the designer on 2026-12-27 from the alternatives that `--widths` simulates (`docs/decisions.md`).

### 4.2 The 16 periods

There is one multiplier. It takes 4 bits (a digit) of one factor per period, adds that digit times the other factor to its register `pr`, and shifts
the register down by 4 bits. After the last digit the register holds the product. The three products of an update take turns:

| Period | Job |
|---|---|
| 0 | the sums of the last 16 periods are ready: new P |
| 1 to 4 | mun · acc, one digit of mun per period |
| 5 | k ← k − product |
| 6 | the resonator's table takes the new k |
| 6, 7 | the multiplier is free |
| 8 to 10 | (P + Pmin) · mun, one digit of P + Pmin per period |
| 11 | mun ← mun − product + mu |
| 12 to 14, 15 | the same once more |

**Why the shifting?** The lowest digit comes first. It counts least, and so it has been shifted down the most when the product is finished. The adder stays short.

**Why Pmin?** Without a signal P is 0, and mu / P would grow without limit. With Pmin = 5/4096 added, mun can never exceed 2^−10 / (5/4096) = 0.8.

**Why does P jump up at once?** P is an average over a longer time, so it lags behind. When a signal suddenly gets louder, a P that is too small makes the step
too large, and k is thrown far off. So a larger `mean` is taken at once; a smaller one changes P by a quarter of the difference. In the `--jumps` tests
480 of 480 cases end right with this rule in each of the four kinds of jump; without it as few as 430.

### 4.3 The example, by hand

1. P: mean = 796, old = 2508. A quarter of the way: 2508 + (796 − 2508)/4 = 2080. The mean is not larger, so P = 2080, which is 2080/4096 = 0.508.
2. acc = 1191712 / 2^19 = 2.273. mun = 1630 / 2^20 = 0.001554.
3. mun · acc = 0.0035334, or 59280 in units of 2^−24. The circuit uses only the top 16 of mun's 20 bits, 1616 in place of 1630: 58770.95.
4. k: 3069817 − 58770 = 3011047. In frequency: arcsin(3011047 / 2^25) / π = 0.02860.
5. mun, first step: P + Pmin = 2080 + 5 = 2085. 1630 − 1630 · 2085/4096 + 1024 = 1824.3.
6. mun, second step: 1825 − 1825 · 2085/4096 + 1024 = 1920.0.

### 4.4 The same, as the hardware does it

| By hand | In the program | Why it differs |
|---|---|---|
| 58770.95 | change = 58770 | fractions are cut off at every digit |
| 1824.3 | new = 1825 | the product is 829 in place of 829.7: less is subtracted |
| 1920.0 | new = 1921 | the same: 928 in place of 929.0 |

The digits of mun = 1630 (binary 0000 0000 0110 0101 1110) are, from bit 4 upwards, 5, 6, 0, 0. The lowest four bits, 1110, are the ones left out. Starting from 0:

| Period | digit | (before + digit · 38134784) / 16 |
|---|---|---|
| 1 | 5 | 11917120 |
| 2 | 6 | 15045364 |
| 3 | 0 | 940335 |
| 4 | 0 | 58770 |

38134784 is acc in units of 2^−24: 1191712 · 32.

## 5. Stepping through the example in the debugger

Run these from the CarrySave folder. Put the printed steps (section 5.3) in one window and the debugger in another.

### 5.1 Debugger commands

| Type | Effect |
|---|---|
| `n` | run this line, go to the next |
| `s` | step into the subroutine called on this line |
| `c` | continue to the next stop |
| `r` | run to the end of this subroutine |
| `p old, new` | print variables |
| `a` | print the inputs of this subroutine |
| `l` | show the program around this line |
| `q` | quit |

The arrow `->` marks the line that runs **next**, so a variable can be printed only after its line has been passed. Numbers are shown with their
type: `np.int64(796)` means 796.

### 5.2 A route through the example

Start with `vy models/ldi_resonator/ldi_adapt1_model.py --debug`.

| At | Type | You should see |
|---|---|---|
| `run` | `n`, `n`, then `p k_before, acc, upd.p, upd.mun` | 3069817, 1191712, 2508, 1630 |
| | `c` | the start of `load_p`, period 0 |
| `load_p` | `n` three times, then `p mean, old, slow, self.p` | 796, 2508, 2080, 2080 |
| | `c` | the start of `load_k`, period 5 |
| `load_k` | `n` five times, then `p old, change, low, high, new` | 3069817, 58770, 524288, 8388607, 3011047 |
| | `c` | the start of `load_mun`, period 11 |
| `load_mun` | `n` three times, then `p old, change, mu, new` | 1630, 829, 1024, 1825 |
| | `c` | `load_mun` again, period 15 |
| `load_mun` | `n` three times, then `p old, change, new` | 1825, 928, 1921 |

To watch the multiplier digit by digit, stop there instead: `vy models/ldi_resonator/ldi_adapt1_model.py --debug --stops Update.k_digit`. Then `c`, `n` six
times, and `p digit, other, before, after` show 5, 38134784, 0, 11917120.

### 5.3 What the program prints for the example

<!-- output: --example -->
```
Tone 0.0156 cycles per period, amplitude 0.5, k started at the frequency 0.03, mu = 2^-10. The update in periods 33 to 48.
The names are the program's variables; compare them in the debugger.

Update.load_p (line 146): slot 0: the average size P of x_s

      mean =          796   mean of |x_s| over the last 16 periods, x 2^12
       old =         2508   P before, x 2^12
      slow =         2080   a quarter of the way to mean
       new =         2080   the new P, x 2^12

Update.k_digit (line 107): slot 1: digit 0 of mun, times acc

     digit =            5   bits 7..4 of mun
     other =     38134784   acc, x 2^24
    before =            0   the register, from the slot before
     after =     11917120   (before + digit*other) / 16

Update.k_digit (line 107): slot 2: digit 1 of mun, times acc

     digit =            6   bits 11..8 of mun
    before =     11917120   the register, from the slot before
     after =     15045364   (before + digit*other) / 16

Update.k_digit (line 107): slot 3: digit 2 of mun, times acc

     digit =            0   bits 15..12 of mun
    before =     15045364   the register, from the slot before
     after =       940335   (before + digit*other) / 16

Update.k_digit (line 107): slot 4: digit 3 of mun, times acc

     digit =            0   bits 19..16 of mun
    before =       940335   the register, from the slot before
     after =        58770   the last one is mun*acc, x 2^24

Update.load_k (line 128): slot 5: the new k

       old =      3069817   k before, x 2^24
    change =        58770   mun*acc, x 2^24
       low =       524288   lower limit
      high =      8388607   upper limit
       new =      3011047   the new k, x 2^24

Update.d_digit (line 116): slot 8: divider step 1, digit 0 of P + Pmin, times mun

   divisor =         2085   P + Pmin, x 2^12
     digit =            5   bits 3..0 of it
     other =         1630   mun, x 2^20
    before =            0   the register, from the slot before
     after =          509   (before + digit*other) / 16

Update.d_digit (line 116): slot 9: divider step 1, digit 1 of P + Pmin, times mun

     digit =            2   bits 7..4 of divisor
    before =          509   the register, from the slot before
     after =          235   (before + digit*other) / 16

Update.d_digit (line 116): slot 10: divider step 1, digit 2 of P + Pmin, times mun

     digit =            8   bits 11..8 of divisor
    before =          235   the register, from the slot before
     after =          829   the last one is (P + Pmin)*mun, x 2^20

Update.load_mun (line 136): slot 11: mun after divider step 1

       old =         1630   mun before, x 2^20
    change =          829   (P + Pmin)*mun, x 2^20
        mu =         1024   x 2^20
       new =         1825   the new mun, x 2^20

Update.d_digit (line 116): slot 12: divider step 2, digit 0 of P + Pmin, times mun

   divisor =         2085   P + Pmin, x 2^12
     digit =            5   bits 3..0 of it
     other =         1825   mun, x 2^20
    before =            0   the register, from the slot before
     after =          570   (before + digit*other) / 16

Update.d_digit (line 116): slot 13: divider step 2, digit 1 of P + Pmin, times mun

     digit =            2   bits 7..4 of divisor
    before =          570   the register, from the slot before
     after =          263   (before + digit*other) / 16

Update.d_digit (line 116): slot 14: divider step 2, digit 2 of P + Pmin, times mun

     digit =            8   bits 11..8 of divisor
    before =          263   the register, from the slot before
     after =          928   the last one is (P + Pmin)*mun, x 2^20

Update.load_mun (line 136): slot 15: mun after divider step 2

       old =         1825   mun before, x 2^20
    change =          928   (P + Pmin)*mun, x 2^20
        mu =         1024   x 2^20
       new =         1921   the new mun, x 2^20

run (line 211): the update as a whole

       acc =      1191712   sum of sign(x_s)*x_e over the 16 periods before, x 2^19
  k_before =      3069817   k before, x 2^24
   k_after =      3011047   k after, x 2^24
  k20_after =       188190   k of the table, x 2^20
  mun_after =         1921   mun for the next update, x 2^20

k that belongs to the tone, 2 sin(pi f) x 2^24: 1643806
```

## 6. Words and symbols

| Word | Meaning |
|---|---|
| **tone** | A sine or cosine wave of one frequency. |
| **frequency** | Here in cycles per clock period: 0.0156 is one cycle in about 64 periods. |
| **k** | 2 sin(πf), the number that sets the resonator's frequency f. |
| **resonator** | A circuit that responds strongly at one frequency. This one is an oscillator that the input keeps in step. |
| **LDI** | Lossless discrete integrator: the arrangement of the two memories o0 and o1, in which one uses the new value of the other. |
| **G** | How strongly the error pulls the oscillator, 1/16. The setting is `sg: 4`, a shift by 4 places. |
| **x_in, x_fb, x_e, x_s** | Input; the tone found; the rest, x_in − x_fb; twice o1, used to find the direction. |
| **correlate** | Multiply two signals (here: one by the other's sign) and add up. The sum is large when they go up and down together, and near 0 when they are unrelated. |
| **acc, P, mun, mu, Pmin** | The correlation sum; the average size of x_s; the step size used; the fixed number it is made from; a small number that keeps the divisor above 0. |
| **digit** | 4 bits of a number, worth 0 to 15. |
| **settled** | k stays within 1 % of the right value from this period to the end. |
| **rms** | The square root of the average of the squares: the typical size of something that varies around 0. |
| **register** | A memory in the circuit that takes a new value at each clock edge. |
| `>> n`, `<< n` | Shift right: divide by 2^n and round down. Shift left: multiply by 2^n. |
| `&`, `~` | Bit by bit "and" (`x & 15` keeps the lowest 4 bits); all bits inverted (`~x` is −x − 1). |
| `np.where(a, b, c)` | For each case: b where a is true, c where not. |
| **array** | A numpy array: one number per case. Each line below works on all cases at once. In the example there is only one. |

## 7. Line by line

Every line of the program that is not blank. "Example" means the third update described at the top.
After an edit of the program, `vy tools/line_doc.py docs/ldi_adapt1_model.md models/ldi_resonator/ldi_adapt1_model.py --update` corrects the line
numbers and the printed example here, and lists the lines whose explanation has to be rewritten.

### 7.1 Description at the top of the file

**1: `"""Integer model, period by period, of one LDI resonator (LDI_RSNTR6, dsp/ldi/ldi_rsntr6.yml) whose k = 2 sin(pi f) follows the input tone.`**

Starts the file's description (a docstring: text between triple quotes, which Python does not run as code). It names the circuit, and says that k follows the input tone.

**2: `Every 16 periods, with acc = sum of sign(x_s)*x_e and P = running average of |x_s|:`**

Introduces the two sums that are made in 16 periods.

**3: `  k <- k - mun*acc      mun <- mun - (P + Pmin)*mun + mu   (goes to mu/(P + Pmin) without a division)`**

The two formulas of the update: k (section 1.1) and mun (section 1.3).

**4: `the "sign form" (designer, 2026-12-27) of the update in docs/Power_normalized_update_algorithm_for_adaptive_filters-without_divisions.pdf.`**

Says which form of the method it is, and which paper it comes from.

**5: `Settings: ldi_adapt1_model.yaml. Many cases are simulated side by side (numpy arrays). Run from the CarrySave root:`**

Where the settings are. "Side by side" means that one run calculates many pairs of start and tone frequency at once.

**6: `  vy models/ldi_resonator/ldi_adapt1_model.py            the 30 pairs of start and tone frequency, against the designer's limits`**

The command for the main report.

**7: `  vy models/ldi_resonator/ldi_adapt1_model.py --widths   the same for every alternative width and order in the YAML`**

The command that repeats it for other widths. It is how the widths were chosen.

**8: `  vy models/ldi_resonator/ldi_adapt1_model.py --jumps    the tone's amplitude jumps up, at 16 moments; the tone disappears and returns`**

The command for the tests with a changing amplitude.

**9: `  vy models/ldi_resonator/ldi_adapt1_model.py --example  one update with all its numbers; --debug: then in the debugger`**

The commands for the worked example.

**10: `Explained line by line: docs/ldi_adapt1_model.md. Not modelled: delays inside a period, INIT."""`**

Names this document, and says what the model leaves out: how long the signals take within a period, and the reset signal INIT.

### 7.2 Imports, settings and constants

**11: `import argparse, itertools, math, sys`**

Standard modules: `argparse` reads the options, `itertools` makes combinations, `math` has sine and π, `sys` the search path.

**12: `from concurrent.futures import ProcessPoolExecutor`**

`ProcessPoolExecutor` runs several simulations at the same time, one per processor core.

**13: `from pathlib import Path`**

`Path` handles file names.

**14: `import numpy as np`**

numpy calculates with whole arrays of numbers at once.

**15: `import yaml`**

Reads YAML files.

**17: `sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'lib'))`**

Adds the project's `lib` folder to the places where Python looks for modules. `parents[2]` is the folder three levels above this file: CarrySave.

**18: `import step_by_step as sbs`**

The subroutines that print the example and start the debugger.

**20: `CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())`**

Reads all settings from the file of the same name that ends in `.yaml`.

**21: `FULL = 1 << 23                                          # 1.0 in the 24-bit signals`**

The integer that stands for 1.0 in the 24-bit signals: 2^23 = 8388608.

### 7.3 Reading bits, the multiplier and the resonator

#### `sx` (line 24)

**24: `def sx(v, n):`**

Starts `sx`. Inputs: a number and how many of its low bits to keep.

**25: `    """The low n bits of v as a signed number."""`**

Its description.

**26: `    half = 1 << (n - 1)`**

Half of the range: for n = 24 it is 2^23.

**27: `    return ((v + half) & ((1 << n) - 1)) - half`**

Adding `half`, keeping n bits and subtracting `half` again brings every number into −half to half − 1, as an n-bit signed bus would show it.

#### `product` (line 30)

**30: `def product(sig, k20):`**

Starts the multiplier. Inputs: the 24-bit signal and k with 20 fraction bits.

**31: `    """KM_CS_MULT4's sum: sig*k with 4 fraction bits; each digit's row is cut on its own. The top digit is signed."""`**

Its description: the result has 4 fraction bits more than the signal, and each row is cut separately.

**32: `    total = 0`**

The sum of the rows starts at 0.

**33: `    for i in range(6):`**

The signal has six digits of 4 bits.

**34: `        digit = sig >> 20 if i == 5 else (sig >> 4 * i) & 15`**

Digit i of the signal. The top one keeps its sign, because `>>` keeps it; the others are 0 to 15.

**35: `        shift = 16 - 4 * i`**

How far this digit's row must be shifted right: 16, 12, 8, 4, 0, −4. (Digit i is worth 16^i, k has 20 fraction bits, and the result keeps 4: 20 − 4 = 16.)

**36: `        row = digit * k20`**

Digit times k. The circuit reads this from a table of the multiples of k.

**37: `        total = total + (row >> shift if shift >= 0 else row << -shift)`**

Shifts the row, which cuts off its lowest bits, and adds it. A negative shift means to the left.

**38: `    return total`**

Hands back the product.

#### `resonator` (line 41)

**41: `def resonator(xin, o0, o1, k20, sg):`**

Starts one period of the resonator. Inputs: x_in, the two states, k and the shift that stands for G.

**42: `    """One period of LDI_RSNTR6: the new state registers, and x_e, x_s, x_fb."""`**

Its description: what is handed back.

**43: `    pr1 = product(sx(~o0, 24), k20)`**

−k · o0, with `~o0` in place of −o0 (section 3.2). `sx` reads the inverted bits as a 24-bit signed number.

**44: `    ws = sx(pr1 + (o1 << 4) + 10, 28)                   # the new o1, with 4 more fraction bits`**

The new o1 = o1 − k · o0, with 4 more fraction bits, and 10 added for rounding.

**45: `    pr2 = product(ws >> 4, k20)`**

k times the new o1. `>> 4` drops the extra bits.

**46: `    fbn = sx(pr2 + (o0 << 5) + 10, 28)                  # -x_fb`**

−x_fb = 2 · o0 + k · o1. The shift by 5 is 4 extra bits and the factor 2.

**47: `    xes = sx((xin << 4) + fbn, 28)                      # x_e = x_in - x_fb`**

x_e = x_in − x_fb, as an addition because `fbn` is already negative x_fb.

**48: `    vs = sx(pr2 + (o0 << 4) + 10 - (xes >> sg), 28)     # the new o0`**

The new o0 = o0 + k · o1 − x_e / 16.

**49: `    xs = sx(ws >> 3, 24)`**

x_s = 2 · o1: shifting by 3 places in place of 4 leaves the factor 2.

**50: `    return vs >> 4, ws >> 4, xes >> 4, xs, ~(fbn >> 4)`**

Hands back the five values without the extra bits. `~` turns −x_fb into x_fb (less 1, one unit of the last bit).

### 7.4 Which period does what

#### `schedule` (line 53)

**53: `def schedule(c):`**

Starts `schedule`. Input: the circuit's settings.

**54: `    """What the shared multiplier does in each of the 16 periods: {period: (job, digit)}; job k = mun*acc, d = divider step.`**

Its description, first line: the result is a dictionary from the period to the job.

**55: `    Each job's result is loaded in the period after its last digit. A new P is there from period 1 on. After the product (order product_first) up`**

Continued: a result is loaded one period after its last digit.

**56: `    to c['pause'] periods are left free, so that the circuit can choose the digit directly by bits 3, 1 and 0 of its period counter."""`**

Continued: why there is a pause after the first product.

**57: `    k_job = [('k', i) for i in range(c['digits_k'])] + [('load_k', 0)]`**

The jobs for k: one per digit of mun, then loading k. Example: k 0, k 1, k 2, k 3, load_k.

**58: `    p_digits = (c['p_frac'] + 3) // 4`**

How many 4-bit digits P has: 12 bits give 3.

**59: `    d_job = ([('d', i) for i in range(p_digits)] + [('load_d', 0)]) * c['steps']`**

The jobs of a divider step, repeated `steps` times: 2 · 4 = 8 jobs.

**60: `    if len(k_job + d_job) > 16: raise ValueError(f'{len(k_job + d_job)} periods needed, 16 available')`**

Stops with a message if there are more jobs than periods.

**61: `    free = [('idle', 0)] * min(c['pause'], 15 - len(k_job + d_job))`**

The free periods: 2 as wanted, or fewer if there is no room. Example: 5 + 8 = 13 jobs, so at most 2 are free.

**62: `    jobs = k_job + free + d_job if c['order'] == 'product_first' else d_job + k_job`**

Puts the jobs in order. The circuit uses `product_first`: k first, then the divider.

**63: `    return {(p + 1) % 16: job for p, job in enumerate(jobs)}`**

Numbers the jobs from period 1 on. A job at place 15 would be in period 0.

### 7.5 The two sums

#### `Correlator` (line 66)

**66: `class Correlator:`**

Starts the class for the two sums. An object of it is the circuit LDI_CORR.

**67: `    """LDI_CORR: acc = sum of sign(x_s)*x_e and size = sum of |x_s| over 16 periods. In period 0 of the next 16 the sums are complete:`**

Its description, first line: the two sums.

**68: `    acc goes to acc_hold, and mean = size/16 is read by the update."""`**

Continued: in period 0 the finished sums are used.

#### `Correlator.__init__` (line 69)

**69: `    def __init__(self, c, zero):`**

Starts the preparation of a new object. `zero` is an array of zeros, one per case.

**70: `        self.c, self.zero = c, zero`**

Keeps the settings and the zeros.

**71: `        self.acc = self.size = self.acc_hold = zero`**

Both sums, and the saved sum, start at 0.

#### `Correlator.mean` (line 73)

**73: `    def mean(self):`**

Starts `mean`.

**74: `        shift = 27 - self.c['p_frac'] - (24 - self.c['corr_bits'])      # size/16 has 27 fraction bits, less the bits cut from x_s`**

How many places to shift. |x_s| has 23 fraction bits; dividing by 16 without shifting makes it 27; the 4 bits cut from x_s are missing already. 27 − 12 − 4 = 11.

**75: `        return self.size >> shift if shift >= 0 else self.size << -shift`**

Shifts the sum, which divides it by 16 and brings it to P's 12 fraction bits. Example: 796.

#### `Correlator.step` (line 77)

**77: `    def step(self, slot, xe, xs):`**

Starts one period of the sums. `slot` is the period's number, 0 to 15.

**78: `        cut = 24 - self.c['corr_bits']`**

How many low bits of the signals are left out: 24 − 20 = 4.

**79: `        neg, e = xs < 0, xe >> cut`**

`neg` says for each case whether x_s is negative. `e` is x_e without its lowest 4 bits.

**80: `        if slot == 0: self.acc_hold = self.acc`**

In period 0 the finished sum is saved for the update. Example: 1191712.

**81: `        self.acc = (self.zero if slot == 0 else self.acc) + np.where(neg, -e, e)`**

Adds −e where x_s is negative, and e where not. In period 0 the sum begins again from zero.

**82: `        self.size = (self.zero if slot == 0 else self.size) + (np.where(neg, ~xs, xs) >> cut)`**

Adds the size of x_s in the same way. For a negative number `~xs` is its size less 1, which saves an adder.

### 7.6 The update: start values and the choice of the job

#### `Update` (line 85)

**85: `class Update:`**

Starts the class for P, mun and k. An object of it is the circuit LDI_UPDT.

**86: `    """LDI_UPDT: P, mun and k, with one multiplier that takes 4 bits of one factor per period."""`**

Its description.

#### `Update.__init__` (line 87)

**87: `    def __init__(self, c, k_start, mu):`**

Starts the preparation. Inputs: the settings, the start value of k, and mu.

**88: `        self.c, self.plan = c, schedule(c)`**

Keeps the settings, and the list of jobs per period.

**89: `        self.k = k_start`**

The k register, with 24 fraction bits.

**90: `        self.k20 = k_start >> (c['k_frac'] - 20)        # the k of the resonator's table`**

The resonator's k: the top 20 of these bits.

**91: `        self.p = 0 * k_start + (1 << c['p_frac']) - 1   # the paper's advice: start with P = 1`**

P starts almost at 1 (4095/4096), as the paper advises: the first steps are then small. `0 * k_start` makes an array with one entry per case.

**92: `        self.mun = 0 * k_start + mu`**

mun starts at mu, which fits P = 1.

**93: `        self.pr = 0 * k_start`**

The multiplier's register starts at 0.

#### `Update.step` (line 95)

**95: `    def step(self, slot, acc_hold, mean, mu):`**

Starts one period of the update.

**96: `        """One period: the multiplier's job, the table one period after the k register, P in period 0."""`**

Its description.

**97: `        k_before = self.k`**

Notes k before anything changes, because the table takes it one period later.

**98: `        job, i = self.plan.get(slot, ('idle', 0))`**

Looks up the job of this period, and the digit's number i. Without a job it is "idle".

**99: `        if job == 'k': self.k_digit(i, acc_hold)`**

Periods 1 to 4: a digit of mun · acc.

**100: `        elif job == 'd': self.d_digit(i)`**

Periods 8 to 10 and 12 to 14: a digit of (P + Pmin) · mun.

**101: `        elif job == 'load_k': self.load_k()`**

Period 5: k gets its new value.

**102: `        elif job == 'load_d': self.load_mun(mu)`**

Periods 11 and 15: mun gets its new value.

**103: `        if self.plan.get((slot - 1) % 16, ('', 0))[0] == 'load_k':`**

Was the job of the period before to load k? (`% 16` because before 0 comes 15.)

**104: `            self.k20 = k_before >> (self.c['k_frac'] - 20)`**

Then, in period 6, the table takes over the top 20 bits of k. Example: 3011047 >> 4 = 188190.

**105: `        if slot == 0: self.load_p(mean)`**

In period 0, P gets its new value.

### 7.7 The update: the multiplier

#### `Update.k_digit` (line 107)

**107: `    def k_digit(self, i, acc_hold):`**

Starts one digit of the product for k. Inputs: the digit's number, and the saved sum.

**108: `        """Adds digit i of mun, times acc, to the multiplier's register, and shifts it down by one digit."""`**

Its description.

**109: `        c = self.c`**

A shorter name for the settings.

**110: `        place = c['mun_frac'] - 4 * c['digits_k'] + 4 * i                    # the lowest bits of mun are not used here`**

Where the digit is in mun: 20 − 16 + 4i, so bit 4 for the first digit. The lowest 4 bits of mun are never used.

**111: `        digit = (self.mun >> place) & 15`**

Those 4 bits of mun, 0 to 15. Example: 5, 6, 0, 0 in the four periods.

**112: `        other = acc_hold << (c['guard'] + 24 - c['corr_bits'] + 1)           # acc with 24 + guard fraction bits`**

acc brought to 24 fraction bits: from 19 it takes 5 places, a factor of 32. Example: 38134784.

**113: `        before = 0 if i == 0 else self.pr`**

The register's content, or 0 for the first digit.

**114: `        self.pr = after = (before + digit * other) >> 4                      # 24 + guard fraction bits`**

Adds digit times acc and shifts by one digit. `after` is only a name for the debugger. Example: 11917120 after the first digit.

#### `Update.d_digit` (line 116)

**116: `    def d_digit(self, i):`**

Starts one digit of the product for the divider.

**117: `        """The same with digit i of the divisor P + Pmin, times mun."""`**

Its description.

**118: `        c = self.c`**

A shorter name for the settings.

**119: `        pf = c['p_frac']`**

How many fraction bits P has: 12.

**120: `        pmin = max(c['pmin'] * 2**pf // 2**16, 1)`**

Pmin in units of P: 80 · 4096 / 65536 = 5; at least 1.

**121: `        divisor = np.minimum(self.p + pmin, (1 << pf) - 1)`**

P + Pmin, but not more than 12 bits can hold, 4095. Example: 2085.

**122: `        fill = 4 * ((pf + 3) // 4) - pf                                      # zeros below it, if p_frac is not a multiple of 4`**

If P's bits do not fill whole digits, this many zeros go below them. With 12 bits: 0.

**123: `        digit = (divisor << fill >> 4 * i) & 15`**

The digit's 4 bits. Example: 2085 = 8 · 256 + 2 · 16 + 5, so 5, 2, 8.

**124: `        other = self.mun << c['guard']`**

The other factor, mun, with the extra fraction bits of the setting `guard` (0).

**125: `        before = 0 if i == 0 else self.pr`**

The register's content, or 0 for the first digit.

**126: `        self.pr = after = (before + digit * other) >> 4                      # mun_frac + guard fraction bits`**

Adds and shifts, as for k. Example, first divider step: 509, 235, 829.

### 7.8 The update: the new values

#### `Update.load_k` (line 128)

**128: `    def load_k(self):`**

Starts the change of k.

**129: `        """k <- k - mun*acc, kept inside its limits."""`**

Its description.

**130: `        c, old = self.c, self.k`**

The settings, and k before the change.

**131: `        drop = c['guard'] + 24 - c['k_frac']`**

How many bits the product has more than k. Here 0.

**132: `        change = self.pr >> drop if drop >= 0 else self.pr << -drop`**

The product in k's units. Example: 58770.

**133: `        low, high = int(c['k_min'] * 2**c['k_frac']), (1 << (c['k_frac'] - 1)) - 1`**

The limits: 2^−5 (524288) and the last value below 0.5 (8388607). They stand for the frequencies 0.005 and 0.0804.

**134: `        self.k = new = np.clip(old - change, low, high)`**

Subtracts, and keeps the result within the limits. Example: 3011047.

#### `Update.load_mun` (line 136)

**136: `    def load_mun(self, mu):`**

Starts one divider step.

**137: `        """mun <- mun - (P + Pmin)*mun + mu: one divider step."""`**

Its description.

**138: `        c, old = self.c, self.mun`**

The settings, and mun before the step.

**139: `        change = self.pr >> c['guard']`**

The product (P + Pmin) · mun in mun's units. Example: 829.

**140: `        new = old - change + mu`**

Subtracts the product and adds mu (section 1.3). Example: 1630 − 829 + 1024 = 1825.

**141: `        if c['exact_division']:`**

Only if the settings ask for an exact division, which the circuit cannot do:

**142: `            pf = c['p_frac']`**

P's number of fraction bits,

**143: `            new = (mu << pf) // (self.p + max(c['pmin'] * 2**pf // 2**16, 1))`**

and mu / (P + Pmin), rounded down. The step above is then not used.

**144: `        self.mun = new`**

Stores the new value.

#### `Update.load_p` (line 146)

**146: `    def load_p(self, mean):`**

Starts the change of P. Input: the mean of the last 16 periods.

**147: `        """P moves a quarter of the way to the mean of the last 16 periods, or takes it at once if it is larger."""`**

Its description.

**148: `        old = self.p`**

P before the change. Example: 2508.

**149: `        slow = old + ((mean - old) >> self.c['avg_shift'])`**

A quarter (`avg_shift` is 2: a shift by 2) of the way to the mean. Example: 2080.

**150: `        self.p = new = np.maximum(slow, mean) if self.c['fast_rise'] else slow`**

The larger of this and the mean (section 4.2). With `fast_rise: false` always the slow value.

### 7.9 The whole circuit

#### `Loop` (line 153)

**153: `class Loop:`**

Starts the class that connects the three parts. An object of it is the circuit LDI_ADAPT1.

**154: `    """LDI_ADAPT1: resonator, correlator and update connected."""`**

Its description.

#### `Loop.__init__` (line 155)

**155: `    def __init__(self, c, start, mu):`**

Starts the preparation. Inputs: the settings, the start frequency of each case, and mu.

**156: `        zero = np.zeros(np.shape(start), dtype=np.int64)`**

Zeros, as many as there are cases.

**157: `        k_start = np.floor(2 * np.sin(math.pi * start) * 2**c['k_frac']).astype(np.int64)`**

The start value of k: 2 sin(πf) with 24 fraction bits, rounded down. Example: f = 0.03 gives 3157750.

**158: `        self.c, self.corr, self.upd = c, Correlator(c, zero), Update(c, k_start, mu)`**

Keeps the settings, and makes a correlator and an update.

**159: `        self.o0 = self.o1 = self.xe = self.xs = self.xfb = zero`**

All signal registers start at 0.

#### `Loop.step` (line 161)

**161: `    def step(self, t, xin, mu):`**

Starts one period. Inputs: the period, x_in and mu.

**162: `        """Period t. The correlator sees the output registers xe and xs, which are one period old."""`**

Its description.

**163: `        slot = (t + 15) & 15                            # the circuit's counter starts at 15`**

The number within the 16 periods. The first period has the number 15, then 0, 1, 2 and so on, because the circuit's counter stands at 15 after the reset.

**164: `        new = resonator(xin, self.o0, self.o1, self.upd.k20, self.c['sg'])`**

Calculates the resonator's new values. They are kept aside, because the others must still see the old ones.

**165: `        self.upd.step(slot, self.corr.acc_hold, self.corr.mean(), mu)`**

The update's period, with the correlator's saved sum and mean from before this clock edge.

**166: `        self.corr.step(slot, self.xe, self.xs)`**

The correlator's period, with the old x_e and x_s.

**167: `        self.o0, self.o1, self.xe, self.xs, self.xfb = new`**

Now the new values go into the registers.

#### `to_int` (line 170)

**170: `def to_int(x):`**

Starts `to_int`.

**171: `    """A signal (1.0 = full scale) as 24-bit integers, limited to their range."""`**

Its description.

**172: `    return np.clip(np.rint(x * FULL), -FULL, FULL - 1).astype(np.int64)`**

Multiplies by 2^23, rounds to the nearest integer, limits it to the 24-bit range, and makes whole numbers of it.

### 7.10 The simulation

#### `simulate` (line 175)

**175: `def simulate(c, tone, start, amp, mu_shift, periods, noise=0.0, seed=1, trace=None):`**

Starts the simulation. Inputs: the settings; the tone, the start frequency, the amplitude and the step size of each case; the number of periods; and options.

**176: `    """k used by the table in every period (periods x cases), as integers with 20 fraction bits. tone, start, amp, mu_shift: one value per case;`**

Its description, first line: what it returns.

**177: `    amp and mu_shift may also be functions of the period, and tone a function that gives the phase in cycles. trace, a list, gets (xin, the k register's`**

Continued: which inputs may change during the run.

**178: `    top 20 fraction bits, x_fb, x_e, x_s) of every period, the last three as the circuit's output registers show them: one period late."""`**

Continued: what `trace` collects.

**179: `    n = len(start)`**

The number of cases.

**180: `    rng = np.random.default_rng(seed)`**

A generator of random numbers. The same `seed` gives the same noise again.

**181: `    at = lambda v, t: v(t) if callable(v) else v`**

A small helper: if v is a function, its value at period t; otherwise v itself.

**182: `    phase = tone if callable(tone) else (lambda t: tone * t)`**

The phase in cycles at period t: the given function, or frequency times time.

**183: `    mu = lambda t: np.left_shift(1, c['mun_frac'] - at(mu_shift, t))`**

mu as an integer: mu_shift = 10 gives 2^(20 − 10) = 1024.

**184: `    loop = Loop(c, start, mu(0))`**

Makes the circuit, with its start values.

**185: `    out = np.empty((periods, n), dtype=np.int32)`**

Room for the result: one row per period, one column per case.

**186: `    for t in range(periods):`**

Goes through the periods.

**187: `        out[t] = loop.upd.k20`**

Notes the k that the resonator uses in this period.

**188: `        x = at(amp, t) * np.cos(2 * math.pi * phase(t))`**

The input tone: amplitude times cosine.

**189: `        if noise: x = x + noise * rng.standard_normal(n)`**

Adds noise, if asked for.

**190: `        xin = to_int(x)`**

Turns the input into integers.

**191: `        if trace is not None: trace.append((xin, loop.upd.k >> (c['k_frac'] - 20), loop.xfb, loop.xe, loop.xs))`**

If a trace is wanted, notes the input and the registers before the clock edge.

**192: `        loop.step(t, xin, mu(t))`**

One period of the circuit.

**193: `    return out`**

Hands back all values of k.

### 7.11 The worked example

#### `example_step` (line 196)

**196: `def example_step(loop, t):`**

Starts one period of the example.

**197: `    """Period t of the example."""`**

Its description.

**198: `    ex = CFG['example']`**

A shorter name for the example's settings.

**199: `    xin = to_int(ex['amp'] * np.cos(2 * math.pi * ex['tone'] * t))`**

The input: the example's tone as integers.

**200: `    loop.step(t, xin, 1 << CFG['circuit']['mun_frac'] - ex['mu'])`**

One period of the circuit, with mu = 2^(20 − 10) = 1024.

#### `prepare` (line 203)

**203: `def prepare():`**

Starts the preparation of the example.

**204: `    """The example, simulated up to the start of the update that is shown."""`**

Its description.

**205: `    ex = CFG['example']`**

The example's settings.

**206: `    loop = Loop(CFG['circuit'], np.array(ex['start']), 1 << CFG['circuit']['mun_frac'] - ex['mu'])`**

A circuit with one case, started at the frequency 0.03.

**207: `    for t in range(ex['first']): example_step(loop, t)`**

Simulates the periods 0 to 32. The debugger is not running yet.

**208: `    return loop`**

Hands the circuit over in this state.

#### `run` (line 211)

**211: `def run(loop):`**

Starts the part that is shown. Input: the circuit from `prepare`.

**212: `    """The 16 periods of one update."""`**

Its description.

**213: `    first, upd = CFG['example']['first'], loop.upd`**

The first period, 33, and a shorter name for the update part.

**214: `    k_before, acc = upd.k, loop.corr.acc`**

Notes k, and the finished sum. Example: 3069817 and 1191712.

**215: `    for t in range(first, first + 16): example_step(loop, t)`**

Simulates 16 periods. The debugger stops in the subroutines that this line calls.

**216: `    k_after, k20_after, mun_after = upd.k, upd.k20, upd.mun`**

The values after the update. Example: 3011047, 188190, 1921.

**217: `    return k_after`**

Hands back the new k.

#### `show` (line 220)

**220: `def show(args):`**

Starts the display of the example. `args` are the options that were typed.

**221: `    """The example, printed; with --debug, also in Python's debugger."""`**

Its description.

**222: `    ex = CFG['example']`**

The example's settings.

**223: `    stops = [s for s in args.stops.split(',') if s]`**

The names of the subroutines to stop in, separated at the commas.

**224: `    head = {n: ex[n] for n in ('tone', 'start', 'amp', 'mu', 'first')} | {'last': ex['first'] + 15}`**

The numbers for the first printed lines.

**225: `    end = {'exact': round(2 * math.sin(math.pi * ex['tone']) * 2**24)}`**

The k that belongs to the tone, for the last printed line: 1643806.

**226: `    sbs.show_example(__file__, run, prepare(), CFG, head, end)`**

Prints all steps. `prepare()` makes a new circuit for it.

**227: `    if args.debug: sbs.debug(__file__, run, prepare(), stops, CFG['texts']['debug_head'])`**

With `--debug`: a new circuit again, because the printed one has moved on, and the debugger.

### 7.12 Measurements

#### `pairs` (line 230)

**230: `def pairs(test):`**

Starts `pairs`. Input: the test settings.

**231: `    """Tone and start frequency of the 30 pairs."""`**

Its description.

**232: `    p = [(tone, start) for start, tone in itertools.product(test['freqs'], repeat=2) if start != tone]`**

All combinations of two of the 6 frequencies, without those that are equal: 30.

**233: `    return np.array(p).T`**

Two rows, the tones and the starts. `.T` exchanges rows and columns.

#### `measure` (line 236)

**236: `def measure(c, test, noise=0.0):`**

Starts the measurement. Inputs: the circuit's settings, the test settings, and the noise.

**237: `    """{(amplitude, mu): (settled pairs, slowest settling, largest mean error, largest rms)}, k relative to 2 sin(pi f)."""`**

Its description: for each amplitude and step size, four results.

**238: `    tone, start = pairs(test)`**

The 30 pairs.

**239: `    groups = list(itertools.product(test['amplitudes'][:1] if noise else test['amplitudes'], test['mus']))`**

The combinations of amplitude and step size: 9, or 3 with noise (only the first amplitude).

**240: `    m, n = len(tone), len(groups)`**

The number of pairs, 30, and of combinations.

**241: `    amp, mus = (np.repeat([g[i] for g in groups], m) for i in (0, 1))`**

The amplitude and the step size of each case: every combination repeated 30 times.

**242: `    periods = test['noise_periods' if noise else 'periods']`**

How long to simulate: 16000 periods, or 60000 with noise.

**243: `    k = simulate(c, np.tile(tone, n), np.tile(start, n), amp, mus, periods, noise)`**

Simulates everything at once: 270 cases, or 90 with noise.

**244: `    err = k / 2**20 / (2 * np.sin(math.pi * np.tile(tone, n))) - 1`**

The relative error of k: 0 is exact, 0.01 is 1 %.

**245: `    outside = np.abs(err) > test['settled']`**

Where the error is larger than 1 %.

**246: `    last = np.where(outside.any(0), periods - np.argmax(outside[::-1], 0), 0)`**

The period after which it stays below 1 %. `argmax` finds the first `True` counted from the end.

**247: `    end = err[periods * 3 // 4:]`**

The last quarter of the run, for the accuracy.

**248: `    res = {}`**

A dictionary for the results.

**249: `    for g, key in enumerate(groups):`**

Goes through the combinations.

**250: `        s = slice(g * m, g * m + m)`**

The 30 cases of this combination.

**251: `        ok = last[s] < periods - 100`**

Settled means: inside the 1 % at least for the last 100 periods.

**252: `        res[key] = int(ok.sum()), int(last[s].max()), float(np.abs(end[:, s].mean(0)).max()), float(np.sqrt((end[:, s]**2).mean(0)).max())`**

Stores the number of settled pairs, the slowest settling, the largest average error and the largest rms error.

**253: `    return res`**

Hands back the results.

#### `jump` (line 256)

**256: `def jump(args):`**

Starts one test with a jump. One input, so that `ex.map` can hand it over.

**257: ``    """Amplitudes before, during and after two jumps, the first `late` periods after test.jump_at: (pairs right at the end, slowest settling)."""``**

Its description.

**258: `    change, (a0, a1, a2), late = args`**

Takes the input apart: changed settings; three amplitudes; how many periods later the jump comes.

**259: `    test, (tone, start) = CFG['test'], pairs(CFG['test'])`**

The test settings and the 30 pairs.

**260: `    t1 = test['jump_at'] + late`**

The period of the first jump.

**261: `    t2 = t1 + (test['gap'] if a1 == 0 else 0)`**

The period of the second jump: 4000 later if the tone is gone in between; otherwise there is only one.

**262: `    end = t2 + 3000`**

Simulates 3000 periods after the last jump.

**263: `    k = simulate(CFG['circuit'] | change, tone, start, lambda t: a0 if t < t1 else a1 if t < t2 else a2, test['mus'][0], end)`**

The simulation, with an amplitude that depends on the period.

**264: `    outside = np.abs(k[t2:] / 2**20 / (2 * np.sin(math.pi * tone)) - 1) > test['settled']`**

Where k is more than 1 % wrong after the last jump.

**265: `    return int((~outside[-1]).sum()), int(np.where(outside.any(0), end - t2 - np.argmax(outside[::-1], 0), 0).max())`**

The number of pairs that are right at the end, and the slowest settling.

#### `report_jumps` (line 268)

**268: `def report_jumps():`**

Starts the report on jumps.

**269: `    test = CFG['test']`**

The test settings.

**270: `    tasks = [(ch, tuple(a), 37 * i) for ch in ({}, {'fast_rise': False}) for a in test['jumps'] for i in range(16)]`**

All tests: with and without the fast rise of P, 4 kinds of jump, 16 moments. The moments are 37 periods apart, so that each falls into a different one of the 16 periods.

**271: `    with ProcessPoolExecutor(16) as ex: results = list(ex.map(jump, tasks))`**

Runs them, 16 at a time.

**272: `    for j in range(0, len(tasks), 16):`**

Goes through them in groups of 16, one per kind of jump.

**273: `        ch, a, _ = tasks[j]`**

The settings and amplitudes of the group.

**274: `        print(f"{ch or 'as in circuit:'} amplitude {a}: {sum(r[0] for r in results[j:j + 16])} of 480 right, slowest {max(r[1] for r in results[j:j + 16])} periods")`**

Prints how many of 16 · 30 = 480 cases are right, and the slowest.

#### `run_case` (line 277)

**277: `def run_case(args):`**

Starts one measurement for `--widths`.

**278: `    change, noise = args`**

Takes the input apart.

**279: `    try: return measure(CFG['circuit'] | change, CFG['test'], noise)`**

Measures with the changed settings.

**280: `    except ValueError as e: return str(e)`**

If the jobs do not fit into 16 periods, hands back the message.

### 7.13 The program

#### `main` (line 283)

**283: `def main():`**

Starts the main program.

**284: `    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)`**

Prepares the reading of the options. The help text is the file's description.

**285: `    ap.add_argument('--widths', action='store_true', help='every alternative of the YAML')`**

The option for the alternative widths.

**286: `    ap.add_argument('--jumps', action='store_true', help='jumps of the amplitude')`**

The option for the jumps.

**287: `    ap.add_argument('--example', action='store_true', help='print one update step by step')`**

The option for the printed example.

**288: `    ap.add_argument('--debug', action='store_true', help='the same, then in the debugger')`**

The option for the debugger.

**289: `    ap.add_argument('--stops', default=','.join(CFG['example']['stops']), help='functions to stop in, separated by commas')`**

The option that says where the debugger stops.

**290: `    args = ap.parse_args()`**

Reads what was typed.

**291: `    if args.example or args.debug: return show(args)`**

The example, if asked for.

**292: `    if args.jumps: return report_jumps()`**

The jumps, if asked for.

**293: `    changes = CFG['widths'] if args.widths else [{}]`**

Which changes of the settings to measure: all alternatives, or none.

**294: `    test, lim = CFG['test'], CFG['test']['limits']`**

Shorter names for the test settings and the designer's limits.

**295: `    tasks = [(ch, nz) for ch in changes for nz in (0.0, test['noise'])]`**

Every change, without and with noise.

**296: `    with ProcessPoolExecutor(min(16, len(tasks))) as ex: results = dict(zip(map(str, tasks), ex.map(run_case, tasks)))`**

Runs them at the same time. The results are found again by the text of the task.

**297: `    print(f"Each amplitude {test['amplitudes']}: pairs settled of 30, slowest settling (periods), largest mean error of k (%).")`**

Prints what the columns mean.

**298: `    print(f"noise: amplitude {test['amplitudes'][0]} with noise {test['noise']} rms: pairs settled, largest rms error of k (%).")`**

Continued, for the runs with noise.

**299: `    for ch in changes:`**

Goes through the changes.

**300: `        clean, noisy = (results[str((ch, nz))] for nz in (0.0, test['noise']))`**

The results without and with noise.

**301: `        print('\n' + (', '.join(f'{a} {b}' for a, b in ch.items()) or 'as in circuit:'))`**

Prints the change, or "as in circuit".

**302: `        if isinstance(clean, str): print('  not possible:', clean); continue`**

If it does not fit into 16 periods: says so and goes on.

**303: `        for mu in test['mus']:`**

One line per step size.

**304: `            cells = ['%2d %5d %.4f' % (clean[a, mu][0], clean[a, mu][1], 100 * clean[a, mu][2]) for a in test['amplitudes']]`**

For each amplitude: settled pairs, slowest settling, largest error.

**305: `            r = noisy[test['amplitudes'][0], mu]`**

The result with noise, at the largest amplitude.

**306: `            print(f'  mu 2^-{mu}: ' + ' | '.join(cells) + f' | noise {r[0]} {100 * r[3]:.2f}')`**

Prints the line.

**307: `        best = clean[test['amplitudes'][0], test['mus'][0]]`**

The case the limits are for: amplitude 0.5, mu = 2^−10.

**308: `        good = best[0] == 30 and best[1] <= lim['periods'] and best[2] <= lim['error']`**

All 30 settled, in at most 1000 periods, with at most 0.01 % error?

**309: `        print(f"  limits at amplitude {test['amplitudes'][0]}, mu 2^-{test['mus'][0]}: " + ('met' if good else 'NOT met'))`**

Prints the verdict.

**312: `if __name__ == '__main__': main()`**

Runs `main` when the file is started as a program, not when another program imports it.

## 8. Clock speed and power

**Conditions.** VDD = 0.8 V, 53 °C, the one set of transistor models with which the cells were characterized with SPICE; no slow or fast process, no other
voltage. There is no layout yet: the wiring of a net is taken as 0.6 times the input capacitance of the gates on it. The method and its rules are in
`docs/procedures/timing_power.md`; the numbers below are in `results/ldi_adapt2/speed_power.txt` unless another file is named.

### 8.1 The highest clock frequency

| How it was found | Shortest clock period | Highest clock frequency |
|---|---|---|
| **Static timing**: the slowest path of all, whether or not a signal ever uses it. **This is the one to design with.** | **1072.9 ps** | **932 MHz** (1 / 1072.9 ps) |
| With signals: the slowest arrival in 605 periods, k adapting to a tone of 0.025 from 0.0156 | 713.1 ps | 1402 MHz, for these signals only |

The slowest path is inside the resonator, from the clock through both multiplications to the register of o0 (`RSN/R1`): coefficient table 93 ps, first
multiplier 161, adders 189, buffer 9, second multiplier 176, adders 440 (section 3.1 is one chain: the new o0 needs x_e, and x_e needs the new o1). The path also has
the clock's 22 ps at its start; at its end 18 ps of setup time are added and the 35 ps by which the capturing clock itself is late are taken off:
1090.1 + 18.0 − 35.3 = 1072.8 (1072.9 when the parts are not rounded first). The correlator and the update are not the limit: the slowest register in LDI_UPDT needs 553 ps.

`docs/sch_review/LDI_ADAPT1/check.md` gives 946.3 ps. That is a third method, the delays written in the Verilog modules, without setup time and only for the paths
which that test used. It is kept as a record; it is not the limit.

### 8.2 Power

LDI_ADAPT1 has 9,250 gates and 646 flip-flops. The power is the mean over 604 periods of the same test:

| Clock period | Clock frequency | Leakage | Switching and clock | Total |
|---|---|---|---|---|
| 2500 ps | 400 MHz | 5.38 mW | 3.89 mW | **9.27 mW** |
| 1080 ps, near the shortest | 926 MHz | 5.38 mW | 9.00 mW | **14.38 mW** |

For any other clock period T: **P = 5.38 mW + 9.73 pJ / T**. For example T = 2 ns: 5.38 + 4.87 = 10.25 mW. The bench TST_LDI_ADAPT1, with other signals
(2,406 periods of 2 ns, partly at a tenth of the amplitude), gave 10.00 mW (`out/tp/tst_ldi_adapt1/power.yaml`).

| Part, at 400 MHz | Power | Share |
|---|---|---|
| RSN, the resonator (LDI_RSNTR6) | 6.64 mW | 72 % |
| UPDT, the update of k (LDI_UPDT) | 1.67 mW | 18 % |
| CORR, the two sums (LDI_CORR) | 0.92 mW | 10 % |
| the counter and the buffers | 0.06 mW | 1 % |

Leakage, the current that flows even when nothing switches, is 58 % at 400 MHz. It does not fall with the clock.

**Not included:** glitches, the extra switching of a gate whose inputs arrive at different times, so the real power is higher. On another circuit
(CMPLX_FLTR3E) glitches were 26 % of the switching power that iVerilog counted. A transistor-level simulation of the whole circuit has not been made.

### 8.3 How to repeat it

    vy tools/shortest_period.py dsp/ldi/ldi_adapt1.yml dsp/ldi/ldi_adapt2.yml
    vy models/ldi_resonator/bench_ldi_adapt2.py 600 2500

The first prints the static timing. The second writes the test for both circuits and prints the two `tools/tp_run.py` commands that simulate timing and power; 2500 is the
clock period in ps.

## 9. The papers, and what differs from them

**[1]** K. W. Martin and M. Padmanabhan, "The Spectral Analysis of Short Data-Segments Using an IIR Adaptive Filter," *Proc. IEEE International Conference on
Acoustics, Speech, and Signal Processing (ICASSP)*, 1991, pp. 3237–3240, doi 10.1109/ICASSP.1991.150145. In this repository: `docs/IIR_Adaptive.pdf`.

**[2]** K. W. Martin, "Power Normalized Update Algorithm for Adaptive Filters—Without Divisions," *IEEE Transactions on Acoustics, Speech, and Signal Processing*,
vol. 37, no. 11, pp. 1782–1786, Nov. 1989, doi 10.1109/29.46565. In this repository: `docs/Power_normalized_update_algorithm_for_adaptive_filters-without_divisions.pdf`.

| In this circuit | In the papers | What differs here, and why |
|---|---|---|
| k = 2 sin(πf) | [1] eq. (4), k = 2 sin(ωT/2), with ωT = 2πf | nothing |
| the resonator, section 3.1 | [1] Fig. 3 | one resonator; the arithmetic of section 3.2 |
| k is corrected with x_s · x_e, section 1.1 | [1] eq. (10): x_s is the "pseudo-sensitivity" signal, eqs. (5) and (6). With it the correlation has the right sign on both sides of the tone and is zero only at the tone, the two necessary conditions for convergence from any start | sign(x_s) · x_e: no multiplier. The table in section 1.1 shows the right sign on both sides for one tone |
| the step is divided by the signal's size, section 1.2 | [1] eq. (10), [2] eq. (9): the average of x_s² | the average of \|x_s\|, which belongs to the sign form |
| mun ← mun − P · mun + mu, section 1.3 | [2] eq. (16), the "analog-divider" form | nothing in the formula; P includes the small addition that the papers call P_min |
| P starts at 1 | [2] p. 1784: start the average at one, or the first steps are very large | nothing |
| k is corrected once in 16 periods, with the sum over them | [1], [2]: once per sample | one small multiplier does all the work, 4 bits per period |

The choices were the designer's, on 2026-12-27; the alternatives and their numbers are in `docs/decisions.md`.
