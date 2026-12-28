# Two adaptive resonators with one error: `models/ldi_resonator/ldi_adapt2_model.py`

How two resonators split an input with two tones into the two tones, and how each finds the frequency of its own.

- [How to run it, and how to step through it in the debugger](#how-to-run-it-and-how-to-step-through-it-in-the-debugger)

1. [The calculation in short](#1-the-calculation-in-short)
2. [What every subroutine does](#2-what-every-subroutine-does)
3. [The shared error](#3-the-shared-error)
4. [The control: when the second resonator may adapt](#4-the-control-when-the-second-resonator-may-adapt)
5. [Stepping through the example in the debugger](#5-stepping-through-the-example-in-the-debugger)
6. [Words and symbols](#6-words-and-symbols)
7. [Line by line](#7-line-by-line)
8. [Clock speed and power](#8-clock-speed-and-power)
9. [The papers, and what differs from them](#9-the-papers-and-what-differs-from-them)

One resonator that finds one tone is explained in `docs/ldi_adapt1_model.md`; read its sections 1 to 4 first. This program uses that one's multiplier,
correlator and update unchanged. Only what is new is explained here: the shared error and the control.

One example is used everywhere: tones at **0.025 and 0.03 cycles per clock period**, amplitude 0.35 each; the resonators start at 0.0156 and 0.0375.
Shown is the decision of the control in **period 4600**.

The program is the exact integer model of the circuit LDI_ADAPT2 (`dsp/ldi/ldi_adapt2.yml`). `models/ldi_resonator/check_ldi_adapt2_cells.py` and
`models/ldi_resonator/check_ldi_adapt2.py` compare the two.

**In short:** the circuit runs at up to 881 MHz and uses 18.7 mW at 400 MHz (section 8, with the conditions). The method comes from two papers (section 9).

## How to run it, and how to step through it in the debugger

In a terminal, go to the CarrySave folder first; the program is always started from there. `docs/README.md` says where that folder is, and
how to get `vy`, the project's Python.

**To step through the example in the debugger:**

    vy models/ldi_resonator/ldi_adapt2_model.py --debug

The program first prints the decision with its numbers. Then it stops before the first line of `run` and shows `(Pdb)`: the debugger is waiting for a
command.

| Type | Effect |
|---|---|
| `n` | run the line marked `->` and go to the next one |
| `s` | step into the subroutine called on this line |
| `c` | continue to the next stop: the start of `Control.decide` or `Control.new_window` |
| `p k1, k2` | print variables, here k1 and k2 |
| `q` | quit |

**To print the steps without the debugger:**

    vy models/ldi_resonator/ldi_adapt2_model.py --example

**To measure how well it works**, from 100 pairs of start frequencies, for six kinds of input (about half a minute on 28 processors):

    vy models/ldi_resonator/ldi_adapt2_model.py

The settings and the example are in `models/ldi_resonator/ldi_adapt2_model.yaml`.

## 1. The calculation in short

| Step | What happens | Example, period 4600 |
|---|---|---|
| **Two resonators** (every period) | Each is an oscillator at the frequency that its own k stands for, k = 2 sin(πf). Its output x_fb is its guess of one tone. | k1 stands for 0.02903, k2 for 0.03147 |
| **One error** (every period) | x_e = x_in − x_fb1 − x_fb2: what the two together do not explain. It pulls both oscillators along. | |
| **Two updates** (once in 16 periods) | Each resonator corrects its own k from x_e, exactly as LDI_ADAPT1 does. | |
| **The control** (once in 16 periods) | May the second resonator change its k now? | no: the two are close, and k1 still moves |

When both k are right, the two outputs are the two tones and x_e is almost zero. Either resonator can end at either tone.

### 1.1 The idea of the shared error: each resonator removes its tone for the other

Suppose resonator 1 has found the tone at 0.025. Its output is then that tone, and the subtraction takes it out of x_e. What is left in x_e is the other
tone, and only that pulls at resonator 2. So each one sees the input without the tone that the other already has. If each resonator had its own error,
x_in − x_fb1 and x_in − x_fb2, both would run to the same tone.

### 1.2 The idea of rule 1: take turns

At the start neither has a tone, so nothing is removed for anyone. Two resonators started at the same frequency are even exactly equal: the same error,
the same k, for ever. So resonator 2 waits for 256 updates (4096 periods). Resonator 1 finds one of the tones alone; then resonator 2 finds mostly
the other one in x_e.

### 1.3 The idea of rule 2: keep apart

If k2 comes close to k1 while resonator 1 has not settled, the two compete for one tone. So while they are close **and** k1 still moves, resonator 2
is held back.

Not completely, though. Resonator 1 may be moving only because the second tone is still in x_e, and that tone goes away only when resonator 2 takes it.
If resonator 2 then never moved, each would wait for the other for ever. That happened in 3 of 400 runs when k1 was
compared every 16 updates. With a comparison every 8 updates, as now, it did not happen in 200 runs, but nothing rules it out. So resonator 2 may adapt
in 16 updates of every 128 even then.

### 1.4 Why the smaller G and the smaller step

LDI_ADAPT1 uses G = 2^-4 and mu = 2^-10. Here G = 2^-5 and mu = 2^-12. With mu = 2^-10 the tones 0.025 and 0.03 do not stay locked even when both k
start at the right values: the leftover of one tone shakes the other's k too much. At mu = 2^-12, the slowest of 200 runs with the close tones took 28944 periods
with G = 2^-4 and 9456 with G = 2^-5 (`--widths`).

## 2. What every subroutine does

| Subroutine | What goes in, what comes out, why |
|---|---|
| `sums` (line 27) | The states o0, o1 of one resonator and its k. Out: the new o1, the product k·o1, and −x_fb. This is the part of a resonator that does not need the error; the error can only be formed when both resonators have done it. |
| `new_o0` (line 36) | The other part: the new o0, which needs the error. |
| `Control` (line 42) | The circuit LDI_CTL2. `go` is its answer. |
| `Control.__init__` (line 44) | The registers after INIT. |
| `Control.step` (line 51) | One period: decides in period 7 of 16, otherwise does nothing. Period 7 because both k are loaded in period 5 and steady by then, and `go` is needed from period 11 on. |
| `Control.decide` (line 54) | The two rules, section 4. |
| `Control.new_window` (line 67) | Every 8 updates: did k1 move? |
| `one_less_if_negative` (line 75) | The size of a number as the circuit forms it: the bits inverted if it is negative. |
| `Loop` (line 80) | The whole circuit LDI_ADAPT2. |
| `Loop.__init__` (line 82) | All registers after INIT, with the two start values of k. |
| `Loop.step` (line 91) | One clock period, section 3. |
| `step_size` (line 109) | mu as the circuit's number; 0 keeps that k. |
| `simulate` (line 114) | Makes the input and runs the circuit, many cases side by side. Used by `group_job` and by the programs that compare the netlist. |
| `locks` (line 132) | Judges a run: does each tone have its own resonator, since when, and how exact is k? |
| `start_pairs` (line 145) | The 100 pairs of start frequencies. |
| `group_job` (line 150) | One kind of input with one pair of phases; runs in a process of its own. |
| `group_job.every` | Repeats a pair of numbers for all 100 cases. |
| `report` (line 159) | Runs many of these and prints one line for each kind of input. |
| `example` (line 175), `example_input` (line 184) | The example up to the decision, and its input. |
| `run` (line 189), `show` (line 198) | The period that is shown, and the printing. |
| `main` (line 206) | Reads the options. |

## 3. The shared error

One clock period of `Loop.step`:

1. Both resonators: `sums`, from their registers only.
2. x_e = x_in + (−x_fb1) + (−x_fb2), all with 27 fraction bits.
3. Both resonators: `new_o0`, with G·x_e.
4. The updates and correlators, as in LDI_ADAPT1, both with the same x_e.

Steps 1 to 3 are one chain of logic inside one period, because x_e must be used in the same period in which it is formed. That makes the longest path of
the circuit longer than in LDI_ADAPT1: x_e now adds five numbers (x_in and two for each −x_fb, which is still in carry-save form) where LDI_RSNTR6
adds three. The shortest clock period grows by 6 %, from 1072.9 to 1134.6 ps (`tools/shortest_period.py`).

## 4. The control: when the second resonator may adapt

Every number here has 20 fraction bits, so 1.0 is 2^20 = 1048576.

| Question | Rule | Example |
|---|---|---|
| Are they close? | \|k1 − k2\| < 2^16, which is 1/16 | 190893 − 206892 = −15999; the circuit takes 15998; that is below 65536: yes |
| Did k1 move? | in 8 updates by more than 1/256 of itself | `moving` was 1 from the window before: yes |
| Is it one of the 16 updates of every 128? | bits 6, 5, 4 of the update's number all 1 | update 287 = 256 + 31; those bits are 0, 0, 1: no |
| So: hold it back? | close, moving, and not one of the 16 | yes |
| Is rule 1 still waiting? | fewer than 256 updates so far | 287: no |
| **go** | not held back and not waiting | **0** |

Update 287 also ends a window of 8 (287 = 8·35 + 7). k1 changed by 3262 in it; the limit is 732, 1/256 of the old value, so `moving` stays 1.

**Why |v| is one less for a negative v:** the circuit inverts the bits of a negative number, which gives −v − 1. Adding the missing 1 would need another
adder and changes nothing that matters here.

**Why `go` still sees the old `moving` and `done`:** in the circuit all these registers load at the same clock edge. A new value is seen one update later.

**How it stops the adaptation:** `go` = 0 makes resonator 2's mu zero. Its step size mun then shrinks to almost 0 in a few updates; it is not cut off at
once. During rule 1 mun is exactly 0 from the start, so k2 does not move at all.

## 5. Stepping through the example in the debugger

Start with `vy models/ldi_resonator/ldi_adapt2_model.py --debug`.

| At | Type | You should see |
|---|---|---|
| `run` | `c` | the start of `decide` |
| `decide` | `n` twice, then `p k1, k2, distance` | 190893, 206892, 15998 |
| | `n` five times, then `p close, turn, hold, waiting, self.go` | True, False, True, False, False |
| | `c` | the start of `new_window` |
| `new_window` | `n` three times, then `p change, limit, self.moving` | 3262, 732, True |
| | `q` | the end |

What the program prints for the example:

<!-- output: --example -->
```
Tones [0.025, 0.03] cycles per period, k started at the frequencies [0.0156, 0.0375]. The control decides in period 4600.
The names are the program's variables; compare them in the debugger.

Control.decide (line 54): may the second resonator adapt?

        k1 =       190893   k of resonator 1, x 2^20
        k2 =       206892   k of resonator 2, x 2^20
  distance =        15998   their distance, x 2^20
     close =            1   is it below 1/16?
      turn =            0   is it one of the 16 updates in 128 without rule 2?
      hold =            1   rule 2: close, and k1 still moves
   waiting =            0   rule 1: still in the first 256 updates

Control.new_window (line 67): did resonator 1 move in the last 8 updates?

    change =         3262   change of k1, x 2^20
     limit =          732   1/256 of the old k1, x 2^20

run (line 189): the decision

  go_before =            0   may adapt, before
  go_after =            0   may adapt, after
```

## 6. Words and symbols

| Word | Meaning |
|---|---|
| period | one clock period; the unit of time |
| update | the 16 periods in which each k is corrected once |
| k, k1, k2 | 2 sin(πf): the number that sets a resonator's frequency f, in cycles per period |
| x_in, x_fb, x_e | the input, a resonator's output, the shared error |
| x_s | a second signal of the resonator, 90 degrees from x_fb; used to correct k |
| G | the gain with which x_e pulls at the resonators, 2^-5 |
| mu, mun | the step size chosen from outside; the same divided by the size of x_s |
| go | 1: the second resonator may adapt |
| lock | both k stay within 1 % of their tones to the end of the run |
| carry-save form | a number kept as two numbers whose sum it is, which saves the slow adder |
| wrap-around | a number too large for its bits comes back with the wrong sign |
| `~v` | v with every bit inverted, −v − 1 |
| `<<`, `>>`, `&` | shift left, shift right (cuts off the lowest bits), bitwise and |

## 7. Line by line

`docs/procedures/python_docs.md` explains how this part is kept in step with the program.

### 7.1 The top of the file

**1: `"""Integer model, period by period, of two adaptive LDI resonators that share one error (LDI_ADAPT2, dsp/ldi/ldi_adapt2.yml):`**

The description of the program. Its first line says what is modelled, and which circuit file it belongs to.

**2: `  x_e = x_in - x_fb1 - x_fb2        (Fig. 3 of docs/IIR_Adaptive.pdf with N = 2)`**

The shared error, the one formula that is new.

**3: `Each resonator has its own k = 2 sin(pi f), correlator and update, those of LDI_ADAPT1 (ldi_adapt1_model.py). New here: the shared error, and the`**

What is taken over from LDI_ADAPT1.

**4: `control (LDI_CTL2) that stops the second resonator's adaptation (mu2 = 0) by two rules of the designer (2026-12-28):`**

What is new, and that the control works by making mu of the second resonator 0.

**5: `  rule 1, take turns: during the first c['wait'] updates;   rule 2, keep apart: while k1 and k2 are close and k1 still moves, it`**

The two rules in short.

**6: `  adapts only a small share of the time (not never: each could then wait for the other for ever).`**

Why rule 2 does not stop it completely (section 1.3).

**7: `Settings: ldi_adapt2_model.yaml. Many cases are simulated side by side (numpy arrays). Run from the CarrySave root:`**

Where the settings are, and that many cases run side by side.

**8: `  vy models/ldi_resonator/ldi_adapt2_model.py            every group of the YAML: how many start pairs lock, how fast, how exactly`**

How to run the whole test.

**9: `  vy models/ldi_resonator/ldi_adapt2_model.py --widths   the first group for every alternative setting in the YAML`**

How to compare other settings.

**10: `  vy models/ldi_resonator/ldi_adapt2_model.py --example  one decision of the control with its numbers; --debug: then in the debugger`**

How to see the example.

**11: `Explained in docs/ldi_adapt2_model.md. Not modelled: delays inside a period, INIT."""`**

This document, and what the model leaves out.

**12: `import argparse, itertools, math, sys`**

Python's own modules: options, combinations, mathematics, the module path.

**13: `from concurrent.futures import ProcessPoolExecutor`**

For running several processes at once.

**14: `from pathlib import Path`**

For file names.

**15: `import numpy as np`**

numpy, for many cases side by side.

**16: `import yaml`**

For reading the settings.

**18: `HERE = Path(__file__).resolve().parent`**

The folder of this program.

**19: `sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'lib')]`**

Lets Python find the other programs in this folder, and those in `lib`.

**20: `import step_by_step as sbs`**

The subroutines that print the example and start the debugger (`docs/step_by_step.md`).

**21: `import ldi_adapt1_model as one`**

LDI_ADAPT1's model, called `one` here.

**23: `CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())`**

Reads the YAML file of the same name.

**24: `CIRCUIT = one.CFG['circuit'] | CFG['circuit']           # LDI_ADAPT1's widths, with the changes of this circuit`**

LDI_ADAPT1's settings; `|` puts this program's settings over them (G and the control).

### 7.2 The resonator in two parts

#### `sums` (line 27)

**27: `def sums(o0, o1, k20):`**

Starts the first part of a resonator. Inputs: its two states and its k.

**28: `    """The part of LDI_RSNTR7 before the error: the new o1, the product k*o1, and -x_fb, all with 4 more fraction bits."""`**

Its description: what comes out.

**29: `    pr1 = one.product(one.sx(~o0, 24), k20)`**

−k·o0, with the inverted bits of o0 in place of −o0.

**30: `    ws = one.sx(pr1 + (o1 << 4) + 10, 28)`**

The new o1, with 4 more fraction bits. The 10 rounds, as in LDI_ADAPT1.

**31: `    pr2 = one.product(ws >> 4, k20)`**

k times the new o1, whose 4 extra bits are cut off first.

**32: `    fbn = one.sx(pr2 + (o0 << 5) + 10, 28)`**

−x_fb = 2·o0 + k·o1. `<< 5` is 4 fraction bits and a factor 2.

**33: `    return ws, pr2, fbn`**

Hands back all three.

#### `new_o0` (line 36)

**36: `def new_o0(o0, pr2, xes, sg):`**

Starts the second part. Inputs: o0, the product, the error and the shift that stands for G.

**37: `    """The part after it: o0 + k*o1 - G*x_e."""`**

Its description: the formula.

**38: `    vs = one.sx(pr2 + (o0 << 4) + 10 - (xes >> sg), 28)`**

o0 + k·o1 − x_e/2^sg.

**39: `    return vs >> 4`**

Without the 4 extra bits: the new state.

### 7.3 The control

#### `Control` (line 42)

**42: `class Control:`**

Starts the control.

**43: `    """LDI_CTL2: go = 1 lets the second resonator adapt. It decides once per update, in period 7 of 16."""`**

Its description.

#### `Control.__init__` (line 44)

**44: `    def __init__(self, c, rules, zero):`**

The registers after INIT. `rules` is a pair: rule 1 on, rule 2 on. `zero` has one 0 for each case.

**45: `        self.c, self.rules = c, rules`**

Keeps the settings.

**46: `        self.count = 0                                  # updates since the start`**

The number of the update, a counter of 8 bits in the circuit.

**47: `        self.done = False                               # rule 1: the wait is over`**

Set when rule 1's wait is over; never cleared.

**48: `        self.k_ref, self.moving = zero, zero == 0       # rule 2: k1 at the start of this window; did k1 move in the last one?`**

k1 of the last window starts at 0, and `moving` at 1 (`zero == 0` is true for every case).

**49: `        self.go = (zero == 0) & (not rules[0])`**

`go` starts at 1, or at 0 if rule 1 is on.

#### `Control.step` (line 51)

**51: `    def step(self, slot, k1, k2):`**

Starts one period. Inputs: the period's number in the 16, and both k.

**52: `        if slot == 7: self.decide(k1, k2)`**

Decides in period 7 only.

#### `Control.decide` (line 54)

**54: `    def decide(self, k1, k2):`**

Starts the decision.

**55: `        """k1, k2: 20 fraction bits. All registers load at the end of the period, so go still sees the old done and moving."""`**

Its description: the unit of k, and why the order of the lines below matters.

**56: `        c = self.c`**

A shorter name.

**57: `        distance = one_less_if_negative(k1 - k2)`**

The distance between the two k.

**58: `        close = distance < 1 << c['near_bits']`**

Close: below 2^16, which is 1/16.

**59: `        turn = (self.count >> c['turn_from'] & c['turn_mask']) == c['turn_mask']       # a share of the updates in which it adapts even so`**

Takes bits 6 to 4 of the update's number. All 1: this is one of the 16 updates in 128 in which rule 2 does not hold.

**60: `        hold = close & self.moving & (self.rules[1] and not turn)`**

Rule 2: hold it back if close, moving, switched on, and not such an update.

**61: `        waiting = self.rules[0] and not self.done`**

Rule 1: switched on, and the wait is not over.

**62: `        self.go = ~hold & (not waiting)`**

The answer: 1 if neither rule stops it.

**63: `        if self.count % c['window'] == c['window'] - 1: self.new_window(k1)`**

The last update of a window of 8: compare k1 with its old value.

**64: `        self.done = self.done or self.count == c['wait'] - 1`**

The wait is over after update 255.

**65: `        self.count += 1`**

Counts the update.

#### `Control.new_window` (line 67)

**67: `    def new_window(self, k1):`**

Starts the comparison.

**68: `        """Every c['window'] updates: has k1 changed by more than 2^-move_shift of itself?"""`**

Its description.

**69: `        change = one_less_if_negative(k1 - self.k_ref)`**

How far k1 is from its value 8 updates ago.

**70: `        limit = self.k_ref >> self.c['move_shift']`**

The limit: that old value divided by 256.

**71: `        self.moving = change > limit`**

Remembers whether it moved more.

**72: `        self.k_ref = k1`**

k1 is the old value for the next window.

#### `one_less_if_negative` (line 75)

**75: `def one_less_if_negative(v):`**

Starts the size of a number.

**76: `    """|v|; of a negative v 1 less, because the circuit only inverts its bits."""`**

Its description.

**77: `    return np.where(v < 0, ~v, v)`**

`~v` for a negative v, otherwise v itself.

### 7.4 The whole circuit

#### `Loop` (line 80)

**80: `class Loop:`**

Starts the whole circuit.

**81: `    """LDI_ADAPT2: two resonators, two correlators, two updates, the shared error and the control. start: 2 x cases."""`**

Its description. `start` has two rows, one for each resonator, and a column for each case.

#### `Loop.__init__` (line 82)

**82: `    def __init__(self, c, start, mu, rules):`**

The registers after INIT.

**83: `        zero = np.zeros(np.shape(start)[1:], dtype=np.int64)`**

One 0 for each case.

**84: `        k_start = np.floor(2 * np.sin(math.pi * np.asarray(start)) * 2**c['k_frac']).astype(np.int64)`**

The two start values of k, 2 sin(πf), with 24 fraction bits.

**85: `        self.c, self.ctl = c, Control(c, rules, zero)`**

Keeps the settings and makes the control.

**86: `        self.corr = [one.Correlator(c, zero) for _ in (0, 1)]`**

Two correlators, LDI_ADAPT1's.

**87: `        self.upd = [one.Update(c, k_start[0], zero + mu[0]), one.Update(c, k_start[1], zero + mu[1] * self.ctl.go)]`**

Two updates, LDI_ADAPT1's. The second one's mu is 0 if `go` is 0: then its mun starts at 0 too.

**88: `        self.o0, self.o1, self.xs, self.xfb = [zero, zero], [zero, zero], [zero, zero], [zero, zero]`**

The states and output registers of both resonators start at 0.

**89: `        self.xe = zero`**

The register of the shared error too.

#### `Loop.step` (line 91)

**91: `    def step(self, t, xin, mu):`**

Starts one clock period.

**92: `        """Period t. The correlators see the output registers xe and xs, which are one period old."""`**

Its description.

**93: `        slot = (t + 15) & 15                            # the circuit's counter starts at 15`**

The number of the period in the 16.

**94: `        parts = [sums(self.o0[i], self.o1[i], self.upd[i].k20) for i in (0, 1)]`**

The first part of both resonators.

**95: `        xes = one.sx((xin << 4) + parts[0][2] + parts[1][2], 28)        # x_e = x_in - x_fb1 - x_fb2`**

The shared error: both outputs are already negative, so they are added. `sx` keeps 28 bits.

**96: `        mu_used = mu[0], mu[1] * self.ctl.go`**

The two mu; the second is 0 while `go` is 0.

**97: `        self.ctl.step(slot, *(u.k >> self.c['k_frac'] - 20 for u in self.upd))`**

The control sees the top 20 bits of both k registers. Its new `go` counts from the next period on, because `mu_used` was taken before.

**98: `        for i in (0, 1):`**

The same for both resonators:

**99: `            ws, pr2, fbn = parts[i]`**

its three results from line 94;

**100: `            self.upd[i].step(slot, self.corr[i].acc_hold, self.corr[i].mean(), mu_used[i])`**

its update, one period;

**101: `            self.corr[i].step(slot, self.xe, self.xs[i])`**

its correlator, with the shared error of the period before;

**102: `            self.o0[i] = new_o0(self.o0[i], pr2, xes, self.c['sg'])`**

the second part of the resonator, with the shared error;

**103: `            self.o1[i] = ws >> 4`**

the new o1, without the 4 extra bits;

**104: `            self.xs[i] = one.sx(ws >> 3, 24)`**

x_s, which is 2·o1;

**105: `            self.xfb[i] = ~(fbn >> 4)`**

x_fb: the inverted bits of −x_fb.

**106: `        self.xe = xes >> 4`**

The register of the shared error.

### 7.5 Running and judging

#### `step_size` (line 109)

**109: `def step_size(c, shift):`**

Starts mu.

**110: `    """mu = 2^-shift with mun_frac fraction bits; shift 0 means mu = 0: that resonator keeps its k."""`**

Its description.

**111: `    return 1 << c['mun_frac'] - shift if shift else 0`**

2^-shift with 20 fraction bits, or 0.

#### `simulate` (line 114)

**114: `def simulate(c, tones, amps, phases, start, shifts, rules, periods, noise=0.0, seed=1, trace=None):`**

Starts a simulation.

**115: `    """k of both tables after every update (updates x 2 x cases), 20 fraction bits. tones, amps, phases (cycles), start: 2 x cases; shifts: mu = 2^-shift`**

Its description: what comes out, and what the inputs are.

**116: `    of each resonator. trace, a list, gets (xin, k1, k2, x_fb1, x_fb2, x_e, x_s1, x_s2, go) of every period, as the circuit's outputs show them."""`**

What `trace` gets.

**117: `    tones, amps, phases = (np.asarray(v, float) for v in (tones, amps, phases))`**

Makes arrays of the inputs.

**118: `    rng, mu = np.random.default_rng(seed), [step_size(c, s) for s in shifts]`**

The noise generator, and the two mu.

**119: `    loop, out = Loop(c, start, mu, rules), []`**

The circuit, and an empty list for the results.

**120: `    for t in range(periods):`**

Every period:

**121: `        x = (amps * np.cos(2 * math.pi * (tones * t + phases))).sum(0)`**

both tones added,

**122: `        if noise: x = x + noise * rng.standard_normal(x.shape)`**

noise, if asked for,

**123: `        xin = one.to_int(x)`**

as 24-bit numbers.

**124: `        if trace is not None:`**

If the caller wants every period:

**125: `            k = [u.k >> c['k_frac'] - 20 for u in loop.upd]`**

both k with 20 fraction bits,

**126: `            trace.append((xin, *k, *loop.xfb, loop.xe, *loop.xs, loop.ctl.go + 0))`**

and all outputs. `+ 0` turns true and false into 1 and 0.

**127: `        loop.step(t, xin, mu)`**

One period of the circuit.

**128: `        if t % 16 == 15: out.append([u.k20 for u in loop.upd])`**

Once in 16 periods, both k are kept.

**129: `    return np.array(out)`**

Hands them back as an array.

#### `locks` (line 132)

**132: `def locks(k, tones, near=None):`**

Starts the judgement.

**133: ``    """One resonator on each tone, either way round? (locked, periods until k stays within `near`, swapped, mean error of k over the last quarter)."""``**

Its description. "Swapped": resonator 1 has the second tone.

**134: `    near = near or CFG['test']['settled']`**

The limit, 1 % if the caller gives none.

**135: `    right = 2 * np.sin(math.pi * np.asarray(tones, float))`**

The right k of both tones.

**136: `    straight, crossed = (np.abs(k / 2**20 / r - 1).max(1) for r in (right, right[::-1]))`**

The larger of the two errors at every update, once for each way round.

**137: `    swapped = crossed[-1] < straight[-1]`**

Takes the way round that fits better at the end.

**138: `    outside = np.where(swapped, crossed, straight) > near`**

The updates at which an error is above the limit.

**139: `    n, order = len(k), np.where(swapped, right[::-1], right)`**

The number of updates, and the right k in the order found.

**140: `    last = np.where(outside.any(0), n - np.argmax(outside[::-1], 0), 0)`**

The number of updates until the error stays inside the limit.

**141: `    error = np.abs((k[n * 3 // 4:] / 2**20).mean(0) / order - 1).max(0)`**

The error of the mean k over the last quarter of the run, the larger of the two.

**142: `    return last < n - 10, 16 * last, swapped, error`**

Locked: inside for at least the last 10 updates. The time is given in periods.

#### `start_pairs` (line 145)

**145: `def start_pairs(test):`**

Starts the list of start frequencies.

**146: `    """Every pair of start frequencies, the equal ones too: 2 x 100."""`**

Its description.

**147: `    return np.array(list(itertools.product(test['starts'], repeat=2))).T`**

Every frequency with every other and with itself.

#### `group_job` (line 150)

**150: `def group_job(args):`**

Starts one job. A process gets all inputs as one tuple.

**151: ``    """One group with one pair of phases: (start pairs, equal ones among them) and what `locks` says."""``**

Its description.

**152: `    group, rules, change, phase = args`**

Takes them apart.

**153: `    test, start = CFG['test'], start_pairs(CFG['test'])`**

The test settings and the start pairs.

**154: `    every = lambda pair: np.repeat(np.array(pair, float)[:, None], start.shape[1], 1)`**

A small helper: the same pair of numbers for every case.

**155: `    k = simulate(CIRCUIT | change, every(group['tones']), every(group['amps']), every(phase), start, test['mus'], rules, test['periods'], group.get('noise', 0.0))`**

Simulates all start pairs.

**156: `    return locks(k, every(group['tones']), test['settled_noise'] if group.get('noise') else None)`**

Judges them; with noise the limit is wider.

#### `report` (line 159)

**159: `def report(tasks, names):`**

Starts the table.

**160: `    """tasks: one list of group_job arguments per line of the table. Returns the first line's figures."""`**

Its description.

**161: `    flat = [a for t in tasks for a in t]`**

All jobs in one list, so that the processes are always busy.

**162: `    with ProcessPoolExecutor(CFG['test']['processes']) as ex: results = list(ex.map(group_job, flat))`**

Runs them.

**163: `    start, lines = start_pairs(CFG['test']), []`**

The start pairs, and an empty list of results.

**164: `    equal = start[0] == start[1]`**

Which pairs have two equal frequencies.

**165: `    for t, name in zip(tasks, names):`**

For every line of the table:

**166: `        r, results = results[:len(t)], results[len(t):]`**

takes its results from the front of the list,

**167: `        ok, last, _, err = (np.array([x[i] for x in r]) for i in range(4))`**

and sorts them: locked, time, error.

**168: `        if not ok.any(): print(f'{name}: 0 of {ok.size}'); lines.append((0, ok.size, 0, 1)); continue`**

If none locked, there is no time or error to print.

**169: `        print(f'{name}: {ok.sum()} of {ok.size} (equal starts {ok[:, equal].sum()} of {ok[:, equal].size}), '`**

Prints how many locked,

**170: `              f'median {int(np.median(last[ok]))}, slowest {last[ok].max()} periods, largest error of k {100 * err[ok].max():.4f} %')`**

the middle and the slowest time, and the largest error.

**171: `        lines.append((int(ok.sum()), ok.size, int(last[ok].max()), float(err[ok].max())))`**

Keeps the figures.

**172: `    return lines`**

Hands them back.

### 7.6 The example and the main program

#### `example` (line 175)

**175: `def example():`**

Starts the example.

**176: `    """The example, simulated up to the period of the decision that is shown."""`**

Its description.

**177: `    ex = CFG['example']`**

A shorter name.

**178: `    mu = [step_size(CIRCUIT, s) for s in CFG['test']['mus']]`**

The two mu.

**179: `    loop = Loop(CIRCUIT, ex['start'], mu, (True, True))`**

The circuit with both rules on.

**180: `    for t in range(ex['period']): loop.step(t, example_input(t), mu)`**

Runs it up to the period that is shown.

**181: `    return loop`**

Hands back the circuit as it is then.

#### `example_input` (line 184)

**184: `def example_input(t):`**

Starts the example's input.

**185: `    ex = CFG['example']`**

A shorter name.

**186: `    return one.to_int(sum(a * math.cos(2 * math.pi * f * t) for f, a in zip(ex['tones'], ex['amps'])))`**

Both tones added, as a 24-bit number.

#### `run` (line 189)

**189: `def run(loop):`**

Starts the period that is shown.

**190: `    """The period in which the control decides."""`**

Its description.

**191: `    t, mu = CFG['example']['period'], [step_size(CIRCUIT, s) for s in CFG['test']['mus']]`**

Its number, and the two mu.

**192: `    go_before = loop.ctl.go`**

`go` before,

**193: `    loop.step(t, example_input(t), mu)`**

the period itself,

**194: `    go_after = loop.ctl.go`**

and `go` after.

**195: `    return go_after`**

Hands it back.

#### `show` (line 198)

**198: `def show(args):`**

Starts the printing.

**199: `    """The example, printed; with --debug, also in Python's debugger."""`**

Its description.

**200: `    ex = CFG['example']`**

A shorter name.

**201: `    head = {n: ex[n] for n in ('tones', 'start', 'period')}`**

The numbers for the heading.

**202: `    sbs.show_example(__file__, run, example(), CFG, head, {})`**

Prints the example, with the texts of the YAML file.

**203: `    if args.debug: sbs.debug(__file__, run, example(), [s for s in args.stops.split(',') if s], CFG['texts']['debug_head'])`**

With `--debug`: starts the debugger at the given stops.

#### `main` (line 206)

**206: `def main():`**

Starts the main program.

**207: `    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)`**

The options; the help text is the description at the top.

**208: `    ap.add_argument('--widths', action='store_true', help='every alternative of the YAML')`**

`--widths`.

**209: `    ap.add_argument('--example', action='store_true', help='print one decision of the control')`**

`--example`.

**210: `    ap.add_argument('--debug', action='store_true', help='the same, then in the debugger')`**

`--debug`.

**211: `    ap.add_argument('--stops', default=','.join(CFG['example']['stops']), help='functions to stop in, separated by commas')`**

`--stops`.

**212: `    args = ap.parse_args()`**

Reads them.

**213: `    if args.example or args.debug: return show(args)`**

The example only.

**214: `    test, groups = CFG['test'], CFG['groups']`**

Shorter names.

**215: `    print(f"Start pairs that lock (k within {100 * test['settled']:.0f} % to the end), {test['periods']} periods, start frequencies {test['starts']}")`**

The heading of the table.

**216: `    if args.widths:`**

With `--widths`:

**217: `        chosen = [(g, ch) for ch in CFG['widths'] for g in groups if g.get('widths')]`**

every alternative with every kind of input marked `widths` in the YAML file,

**218: `        tasks = [[(g, (True, True), ch, p) for p in test['phases'][:2]] for g, ch in chosen]`**

with two pairs of phases,

**219: `        report(tasks, [f"{', '.join(f'{a} {b}' for a, b in ch.items()) or 'as in circuit'} | {g['name']}" for g, ch in chosen])`**

one line for each.

**220: `        return`**

Nothing else is run then.

**221: `    rules = {'both at once': (False, False), 'rule 1': (True, False), 'rules 1 and 2': (True, True)}`**

The three settings of the rules that are compared.

**222: `    lines = [(g, n) for g in groups for n in rules]`**

One line for each kind of input and each setting.

**223: `    results = report([[(g, rules[n], {}, p) for p in test['phases']] for g, n in lines], [f"{g['name']} | {n}" for g, n in lines])`**

Runs all of them.

**224: `    ok, size, slow, err = results[2]`**

The third line: the first kind of input with both rules.

**225: `    lim = test['limits']`**

The limits.

**226: `    good = ok >= lim['locked'] * size and err <= lim['error']`**

Inside the limits?

**227: `    print(f"limits for {groups[0]['name']} with rules 1 and 2 (at least {100 * lim['locked']:.0f} % lock, error {100 * lim['error']:.2f} %): " + ('met' if good else 'NOT met'))`**

Says so.

**230: `if __name__ == '__main__': main()`**

Starts `main` when the file is run as a program.

## 8. Clock speed and power

**Conditions.** VDD = 0.8 V, 53 °C, the one set of transistor models with which the cells were characterized with SPICE; no slow or fast process, no other
voltage. There is no layout yet: the wiring of a net is taken as 0.6 times the input capacitance of the gates on it. The method and its rules are in
`docs/procedures/timing_power.md`; the numbers below are in `results/ldi_adapt2/speed_power.txt` unless another file is named.

### 8.1 The highest clock frequency

| How it was found | LDI_ADAPT1, one resonator | LDI_ADAPT2, two |
|---|---|---|
| **Static timing**: the slowest path of all, whether or not a signal ever uses it. **This is the one to design with.** | 1072.9 ps, 932 MHz | **1134.6 ps, 881 MHz** |
| With signals: the slowest arrival in 605 periods, every k adapting | 713.1 ps, 1402 MHz | 754.3 ps, 1326 MHz, for these signals only |

The frequency is 1 / period. The slowest path is the chain of section 3 inside either resonator, ending at the register of o0. It is 6 % longer than in LDI_ADAPT1 because x_e
adds two more numbers and drives two resonators. The control is not on it.

### 8.2 Power

LDI_ADAPT2 has 19,048 gates and 1,295 flip-flops, LDI_ADAPT1 9,250 and 646. The power is the mean over 604 periods, both resonators adapting (rule 1 off, rule 2 on), tones
at 0.025 and 0.05 with amplitude 0.35 each:

| Clock period | Clock frequency | Leakage | Switching and clock | Total |
|---|---|---|---|---|
| 2500 ps | 400 MHz | 10.99 mW | 7.68 mW | **18.68 mW** (LDI_ADAPT1: 9.27) |
| 1150 ps, near the shortest | 870 MHz | 10.99 mW | 16.69 mW | **27.69 mW** |

For any other clock period T: **P = 10.99 mW + 19.21 pJ / T**. The bench TST_LDI_ADAPT2 (5,406 periods of 2.5 ns, both rules on, so resonator 2 waits for 4,096 of them) gave
18.46 mW (`out/tp/tst_ldi_adapt2/power.yaml`).

| Part, at 400 MHz | Power | Share |
|---|---|---|
| RSN1, RSN2, the resonators (LDI_RSNTR7) | 6.18 + 6.16 mW | 66 % |
| UPDT1, UPDT2, the updates (LDI_UPDT) | 1.66 + 1.62 mW | 18 % |
| CORR1, CORR2, the correlators (LDI_CORR) | 0.93 + 0.92 mW | 10 % |
| ERR, the shared error (LDI_ERR2) | 0.48 mW | 3 % |
| CTL, the control (LDI_CTL2) | 0.45 mW | 2 % |
| the counter, buffers and the rest | 0.28 mW | 1 % |

So the second resonator costs a little more than the first one again: 18.68 / 9.27 = 2.01.

**Not included:** glitches, the extra switching of a gate whose inputs arrive at different times, so the real power is higher. On another circuit
(CMPLX_FLTR3E) glitches were 26 % of the switching power that iVerilog counted. A transistor-level simulation of the whole circuit has not been made.

### 8.3 How to repeat it

The commands are in section 8.3 of `docs/ldi_adapt1_model.md`; they run both circuits.

## 9. The papers, and what differs from them

**[1]** K. W. Martin and M. Padmanabhan, "The Spectral Analysis of Short Data-Segments Using an IIR Adaptive Filter," *Proc. IEEE International Conference on
Acoustics, Speech, and Signal Processing (ICASSP)*, 1991, pp. 3237–3240, doi 10.1109/ICASSP.1991.150145. In this repository: `docs/IIR_Adaptive.pdf`.

**[2]** K. W. Martin, "Power Normalized Update Algorithm for Adaptive Filters—Without Divisions," *IEEE Transactions on Acoustics, Speech, and Signal Processing*,
vol. 37, no. 11, pp. 1782–1786, Nov. 1989, doi 10.1109/29.46565. In this repository: `docs/Power_normalized_update_algorithm_for_adaptive_filters-without_divisions.pdf`.

What concerns one resonator and its update is compared with the papers in section 9 of `docs/ldi_adapt1_model.md`. New here:

| In this circuit | In the papers | What differs here, and why |
|---|---|---|
| two resonators with one error, section 3 | [1] Fig. 3 with N = 2; Fig. 1 is the general form | nothing |
| each output holds its own tone and not the other's | [1] eq. (3): the response to output i is 1 at its own frequency and 0 at the other resonators' | measured: the other tone is at least 103 dB lower (`results/ldi_adapt2/isolation.png`) |
| G = 2^-5 = 0.031 | [1] p. 3239: stable for G < 1/N, here 0.5; a small G lets less noise through, eq. (11) | far below the limit; chosen for close tones, section 1.4 |
| rules 1 and 2, section 1.2 and 1.3 | not in the papers, where all resonators adapt from the start | added so that both do not go for the same tone |

**A limit that [1] names (section 6):** with more resonators than tones, two resonators can settle on one frequency with large outputs of opposite sign that cancel in x_e,
where the input has no tone. So with a single tone at the input, one of the two outputs may mean nothing. This has not been tested on LDI_ADAPT2; every test had two tones.
