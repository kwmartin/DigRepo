# The number generator of the CORDIC4 documents: `tools/ddfs_doc.py`

The program that writes every number of `docs/Lookup_2Stage_DDFS.md` (the algorithm of CORDIC4, the 24-bit sine and cosine generator)
and of its one-page specification `docs/specs/sine_cosine_generator_24bit_spec.md` (and `.pdf`). It runs the bit-exact model and the
gate-level simulations, and fills the numbers into the two documents' templates.

- [How to run it](#how-to-run-it)

1. [What it does, in short](#1-what-it-does-in-short)
2. [What every subroutine does](#2-what-every-subroutine-does)
3. [How a number gets into a document](#3-how-a-number-gets-into-a-document)
4. [Changing a document or adding a number](#4-changing-a-document-or-adding-a-number)
5. [Stepping through it in the debugger](#5-stepping-through-it-in-the-debugger)
6. [Words and symbols](#6-words-and-symbols)
7. [Line by line](#7-line-by-line)

One example is used throughout: the running example of the algorithm document, **phase P = 1693607** (36.34086°), whose values have
names starting with `e1_`.

## How to run it

In a terminal, from the project folder:

    cd /home/Dropbox/programming/Python/CarrySave
    vy tools/ddfs_doc.py              # everything: the model and the gate-level runs, about 30 s
    vy tools/ddfs_doc.py --fast       # the model only, about 3 s; the gate-level numbers of the last full run

`vy` is the designer's alias for the project's Python, `/home/Dropbox/programming/Python/lib/venv312/bin/python3`. A full run prints:

```
ddfs_doc: model numbers, then the gate-level runs
  model numbers: 2.4 s
TST_CORDIC4, random: 11152 uW at 1000 ps (leakage 2707 uW)
TST_CORDIC4, spec_a: 10707 uW at 1000 ps (leakage 2706 uW)
TST_CORDIC4, spec_b: 11509 uW at 1000 ps (leakage 2707 uW)
TST_CORDIC4, spec_c: 11221 uW at 1000 ps (leakage 2708 uW)
  gate-level runs: 27 s (spectrum, timing, 4 power runs); saved in results/tst_cordic4/ddfs_numbers.yaml
  gate-level spectrum at 0.01235 of the clock equals the model's: −138.8 dBc
  gate-level spectrum at 0.12346 of the clock equals the model's: −138.8 dBc
  gate-level spectrum at 0.31416 of the clock equals the model's: −138.7 dBc
  wrote docs/Lookup_2Stage_DDFS.md (unchanged)
  wrote docs/specs/sine_cosine_generator_24bit_spec.md (unchanged)
  wrote docs/specs/sine_cosine_generator_24bit_spec.pdf
```

The four `TST_CORDIC4, ...` lines come from `power()` of `tools/cordic24_check.py`, which this program calls: the power of the
gate-level netlist at a 1000 ps clock (1 GHz) with a new random frequency word each clock, and with the three constant words of the
specification. "unchanged" means the document was already up to date.

Run it after a change to the model (`models/cordic/radix16b_model.py` or its YAML), the netlist, the cell data, or a template; then
`git diff` shows which numbers moved. Run the full version after anything that changes the circuit; `--fast` after a change to the model
or the text only.

## 1. What it does, in short

| Step | What happens | Function | Example |
|---|---|---|---|
| 1 | the model's numbers: tables, the ranges of d and r, accuracy over 4,194,304 random phases, spectrum at 12 frequencies, the three example phases step by step | `model_numbers` (with `example`, `stage1_rows`, `stage2_rows`) | `e1_r` = 2397, `sfdr` = 138.7 |
| 2 | the gate-level numbers: cell counts, static timing, spectrum at 3 frequencies, power at 4 stimuli; saved (skipped with `--fast`, which reads them back) | `gate_numbers` (with `find`) | `timing: CORDIC6: need: 395.6` |
| 3 | check: the netlist's spectrum equals the model's | `main` | −138.8 dBc both |
| 4 | the gate-level numbers as text | `gate_text` | `fmax` = 2.5, `p_all` = 11.5 |
| 5 | each template filled and written; the specification's PDF made with pandoc | `main` | `${e1_r}` → 2397 |

The program computes nothing new about the circuit: every number comes from the model or from the existing simulators. What it adds is
that no number is typed by hand, and that every number of the two documents comes from one run.

## 2. What every subroutine does

| Subroutine | Line | In | Out | What it does and why |
|---|---|---|---|---|
| `num` | 31 | a number, a format, `plus` | text | writes a number the way the documents do: − (the minus sign, not a hyphen) for negative numbers, + where asked for |
| `deg` | 37 | radians | degrees | a short name for `math.degrees` |
| `stage1_rows` | 41 | main, other (X0 and Y0, or the other way round), \|d\|, sub | list of (label, value) | stage 1 of the model (`model.stage1`), but keeping each shifted copy apart, with its sign and a label such as `⌊4·other/2^8⌋`, for the table of the algorithm document's section 9.4. Their sum is the stage's result, which `example` checks against the model |
| `stage2_rows` | 55 | main, other, r, sub | digits, rows, a, g, g row | stage 2 (`model.stage2`) the same way: the 7 Booth digits of r, one row per digit, the step a = \|r\| >> 8, the correction g and its row, for section 10.5 |
| `example` | 67 | a phase P, a column number n | dictionary of texts | every value the documents quote for one phase, from the split of P to X and Y and the exact cos and sin; the keys start with `e1_`, `e2_` or `e3_`. Asserts that its rows give the model's X1, Y1, X2, Y2, X, Y |
| `model_numbers` | 131 | none | dictionary of texts | every number that depends on the model only (step 1 of the table above) |
| `find` | 194 | a power tree, a cell name | its node | the first instance of a cell (e.g. CORDIC_R16B) in the power tree that `tools/tp_run.py` writes |
| `gate_numbers` | 202 | the three frequency words | dictionary of numbers | the gate-level runs (step 2); the result is what `results/tst_cordic4/ddfs_numbers.yaml` holds |
| `gate_text` | 238 | those numbers | dictionary of texts | turns them into the texts of the templates: GHz, mW, the 2.5 GHz scaling |
| `main` | 262 | `--fast` or nothing | the documents | runs steps 1 to 5 |

## 3. How a number gets into a document

**The documents are not edited directly.** Each is made from a template in `docs/templates/`: the same Markdown with `${name}` wherever a
number goes. For example, the line of section 3 of the algorithm document

    | 5 | z = ${e1_z} phase steps (${e1_zdeg}°) from the slice's centre; d = ${e1_d} (${e1_dang}°); r = ${e1_r} (${e1_rang}°) |

becomes

    | 5 | z = 55207 phase steps (1.18461°) from the slice's centre; d = 5 (1.11913°); r = 2397 (0.06549°) |

The names and their values are one dictionary, `N` in `main`. Python's `string.Template.substitute` fills them in, and stops with an
error if a name in the template is missing from `N` (a misspelt name cannot go unnoticed). Whole tables whose number of rows depends on the
numbers (the stage rows of the example, the table of d) are made as text by the program and filled in as one name (`e1_s1_rows`,
`d_rows`); their row layout is in `tools/ddfs_doc.yaml`, `texts`.

| Template | Document it makes |
|---|---|
| `docs/templates/Lookup_2Stage_DDFS.md.tmpl` | `docs/Lookup_2Stage_DDFS.md` |
| `docs/templates/sine_cosine_generator_24bit_spec.md.tmpl` | `docs/specs/sine_cosine_generator_24bit_spec.md`, then its PDF |

**Why templates and not numbers typed in?** When the document was first written, its numbers were computed with the model and typed in.
The first run of this program found five that were not what the model gives (they had been rounded by hand), and one, the accumulator's
shortest clock period, that depends on whether the frequency word has an arrival time: the program states the convention instead of
leaving it implicit.

**Why a saved file for the gate-level numbers?** They take 27 s and change only when the circuit or the cell data change; `--fast` lets
the text and the model be worked on in 3 s. The file records the date of the runs, which the specification page shows.

**Why is the PDF given a fixed date?** pandoc and LaTeX write the date and a temporary file name into the PDF, so it would differ at every
run although the text did not. With `SOURCE_DATE_EPOCH` (the date 2026-01-01) and two lines in the template's header (`\pdftrailerid{}`,
`\pdfsuppressptexinfo=-1`), the same text gives the same PDF, and git shows a change only when there is one.

## 4. Changing a document or adding a number

1. Edit the template in `docs/templates/`, never the document: the next run would overwrite the document.
2. A new number: compute it in `model_numbers` (model) or `gate_numbers` and `gate_text` (gate level), add it to the dictionary under a
   new name, and write `${name}` in the template.
3. Run `vy tools/ddfs_doc.py --fast` (or without `--fast` for a gate-level number) and look at `git diff`.
4. A literal `$` in a template is written `$$`.

## 5. Stepping through it in the debugger

The program has no example input of its own: it always computes everything. To see the values of one phase, stop in `example`:

    vdb tools/ddfs_doc.py --fast

`vdb` is the designer's alias for the project's Python with `-m pdb`. At `(Pdb)` type:

| Type | What happens |
|---|---|
| `b 82` | a breakpoint at line 82 of `example`, just after X1 and Y1 are computed |
| `c` | run to it; the first stop is the first phase, 1693607 (n = 1) |
| `p X1, Y1` | `(6762722, 4963242)` |
| `b 109` | a breakpoint after the dictionary `e` of texts is made (lines 95 to 108) |
| `c` | run to it |
| `p e['r'], e['g']` | `('2397', 4)`: r as the text that goes into the document, g as a number (made text at line 127) |
| `n` | the next line; `s` goes into a call; `l` lists the code around the line |
| `q` | quit |

Line 109 contains a loop over the stage 1 rows, so a `c` from there stops at it again once per row. To go on to the second phase,
4660338 (100°), type `cl 2` (clears the breakpoint at line 109), then `c`: it stops at line 82 again, with `p P` giving 4660338.

## 6. Words and symbols

| Word or symbol | Meaning |
|---|---|
| template | a document with `${name}` in place of each number |
| `${name}` | a place in a template that is filled with the value of `name` |
| gate level | the netlist of standard cells, `dsp/ported/tst_cordic4/tst_cordic4.yml`, made from the drawings |
| model | `models/cordic/radix16b_model.py`, which computes the same outputs as the netlist, bit for bit, without its clocks and gates |
| static timing | the latest arrival of every register's data over all paths, from each cell's slowest delay; it gives the shortest clock period |
| register to register | timing that starts at a register's clock and ends at a register's input; an input of the circuit is taken to come from a register on the same clock |
| power tree | `power_tree.yaml` of `tools/tp_run.py`: the energy per period of every instance, summed up the hierarchy |
| spur, SFDR | an unwanted tone in the output; the spurious-free dynamic range is how far (dB) the largest one lies below the wanted tone |
| SNR | signal-to-noise ratio: the power of the wanted tone over all the rest |
| pandoc | the program that turns Markdown into PDF (through LaTeX) |
| ⌊x⌋, >> | rounded down; a shift right, i.e. a division by a power of two rounded down |


## 7. Line by line

Every line that is not blank, in the order of the file. Lines that continue a statement are explained together with it.

### 7.1 Description, imports and settings

**1: `#!/usr/bin/env python3`**

Lets the file run as a command on Linux; in this project it is always started with `vy`.

**2: `"""Fills in every number of docs/Lookup_2Stage_DDFS.md (the algorithm of CORDIC4, the 24-bit sine and cosine generator) and of`**

The description at the top of the file starts: what the program does. `docs/Lookup_2Stage_DDFS.md` is the algorithm document; the specification page is the one-page sheet.

**3: `its specification page docs/specs/sine_cosine_generator_24bit_spec.md, from their templates in docs/templates/.`**

The templates are the two documents with `${name}` in place of every number (section 3).

**5: `    vy tools/ddfs_doc.py            (CarrySave root) model numbers and the gate-level runs, about 30 s`**

The first way to run it: everything, about 30 s.

**6: `    vy tools/ddfs_doc.py --fast     model numbers only, about 3 s; the gate-level numbers from the last full run`**

The second way: only the model, about 6 s; the gate-level numbers come from the file the last full run saved.

**8: `Model numbers: models/cordic/radix16b_model.py (tables, angle split, examples, accuracy, spectrum). Gate-level numbers: the netlist`**

Where each kind of number comes from.

**9: `of tools/cordic24_check.yaml (static timing, power at four stimuli, cell counts, spectrum checked against the model's), saved in`**

The gate-level part uses the netlist and the helper functions of `tools/cordic24_check.py`.

**10: `results/tst_cordic4/ddfs_numbers.yaml. Settings and texts: tools/ddfs_doc.yaml. Explained: docs/ddfs_doc.md."""`**

Where the gate-level numbers are kept, and where the settings and the explanation are.

**11: `import datetime, math, os, random, subprocess, sys, time`**

Standard modules: dates, maths, environment variables, random numbers, running pandoc, the search path, clocks.

**12: `from pathlib import Path`**

`Path` handles file names.

**13: `from string import Template`**

`Template` fills `${name}` in a text from a dictionary.

**14: `import numpy as np`**

numpy: arrays, so that the model runs on many phases at once.

**15: `import yaml`**

Reads the settings file and writes the saved numbers.

**17: `ROOT = Path(__file__).resolve().parent.parent`**

The project folder: two levels up from this file (`tools/ddfs_doc.py`).

**18: `sys.path[:0] = [str(ROOT / p) for p in ('lib', 'tools', 'models/cordic')]`**

Lets Python find the project's modules in `lib/`, `tools/` and `models/cordic/`.

**19: `import cordic24_check as chk                 # noqa: E402  (sets CARRYSAVE_SWIFT=1: Struct runs in Swift)`**

The check program of the gate-level generator; importing it also sets `CARRYSAVE_SWIFT=1`, so its `Struct` simulations run in the Swift port.

**20: `import radix16b_model as model               # noqa: E402`**

The bit-exact model of CORDIC4 (`models/cordic/radix16b_model.py`).

**22: `setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)`**

The project's one way of filling a text template (global rule: `string.Template`).

**23: `CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())`**

The settings, `tools/ddfs_doc.yaml`: the same name as the program with `.yaml`.

**24: `TXT = CFG['texts']`**

The texts: messages and table rows.

**25: `say = lambda key, **dct: print(setTmplt(TXT[key], dct), flush=True)`**

Prints the text `key` of the settings, filled with the values given.

**26: `FR, PB = model.FR, model.PB`**

From the model: FR = 23 fraction bits, PB = 24 phase bits.

**27: `ONE, STEP, RAD = 2**FR, 360 / 2**PB, 2.0**-21          # 1.0 in X, Y; one phase step in degrees; r's unit in radians`**

Three units: 2^23 = 8388608 is 1.0 in X and Y; one phase step is 360/2^24 degrees; one unit of r is 2^-21 rad.

### 7.2 Formatting

**30: `# ---- formatting ----`**

Section heading in the file.

#### `num` (line 31)

**31: `def num(v, fmt='', plus=False):`**

Writes a number as text.

**32: `    """v as text, a negative number with the minus sign −; plus: + before a positive one."""`**

The documents use the minus sign − (not the hyphen -), and + where a row is added.

**33: `    text = format(abs(v), fmt)`**

The size, formatted (`fmt` as in Python: `.2f` two decimals, `,` thousands).

**34: `    sign = '−' if v < 0 and float(text.replace(',', '')) != 0 else ('+' if plus and v > 0 else '')`**

The sign: − if negative (unless the size rounds to 0), + if asked for and positive, else nothing.

**35: `    return sign + text`**

The text.

**37: `deg = math.degrees                                      # radians to degrees`**

A short name for converting radians to degrees.

### 7.3 One phase, step by step

**40: `# ---- one phase, step by step ----`**

Section heading in the file.

#### `stage1_rows` (line 41)

**41: `def stage1_rows(main, other, mag, sub):`**

The rows that stage 1 adds, for the tables of section 9.4 of the document.

**42: `    """The rows of stage 1 (model.stage1) with their signs, as (label, value); their sum is the result."""`**

Same arithmetic as `model.stage1`, but the rows are kept one by one, with a label.

**43: `    D = {k: int(v[mag]) for k, v in model.DIG.items()}`**

The decoder's outputs for |d| = mag: a, b, b_neg, sq1, sq2, sq3 (`radix16_model.yaml`, digits).

**44: `    rows = [('the coordinate itself', main)]`**

The first row: the coordinate itself (X0 for X1).

**45: `    sub_b = sub ^ D['b_neg']`**

b is subtracted the other way when b_neg = 1 (|d| = 3 = 4 − 1).

**46: `    for key, s in (('a', sub), ('b', sub_b)):`**

The two shifted copies of the other coordinate.

**47: `        if D[key]:`**

Only copies that are used (a factor 0 gives no row).

**48: `            size = (D[key] * other) >> 8`**

factor × other / 2^8, rounded down: one shifted copy.

**49: `            rows.append((f'⌊{D[key]}·other/2^8⌋', -size if s else size))`**

Kept with its label and its sign: negative when it is subtracted.

**50: `    for key in ('sq1', 'sq2', 'sq3'):`**

The three copies of the coordinate itself that make d²/2^17.

**51: `        if D[key]:`**

Continues the line above.

**52: `            rows.append((f'⌊{D[key]}·itself/2^17⌋', -((D[key] * main) >> 17)))`**

Always subtracted.

**53: `    return rows`**

The rows; their sum is X1 (or Y1).

#### `stage2_rows` (line 55)

**55: `def stage2_rows(main, other, r, sub):`**

The rows of stage 2, for the table of section 10.5.

**56: `    """Booth digits of r and the rows of stage 2 (model.stage2); the result = sum of rows - g row - 1."""`**

Same arithmetic as `model.stage2`.

**57: `    bit = lambda k: (r >> k) & 1 if k >= 0 else 0`**

Bit k of r (r is a whole number, two's complement); bit −1 is 0.

**58: `    digs = [bit(2 * i - 1) + bit(2 * i) - 2 * bit(2 * i + 1) for i in range(7)]`**

The 7 radix-4 Booth digits, e_i = r[2i−1] + r[2i] − 2·r[2i+1], each −2 to 2.

**59: `    rows = []`**

The digit rows, filled below.

**60: `    for i, e in enumerate(digs):`**

One row per digit.

**61: `        size = (abs(e) * other) >> (21 - 2 * i)`**

|e_i| × other / 2^(21−2i), rounded down.

**62: `        rows.append(-size if (e < 0) ^ (sub == 1) else size)`**

Subtracted when the digit is negative or sub = 1, but not both.

**63: `    a = (~r if r < 0 else r) >> 8`**

The size of r in steps of 256 (for r < 0, ~r = −r − 1), 0 to 17.

**64: `    g = int(model.GAIN[a])`**

The length correction g for that step (`radix16b_model.yaml`, gain).

**65: `    return digs, rows, a, g, -((g * main) >> 23)`**

The digits, the rows, a, g and the g row (subtracted).

#### `example` (line 67)

**67: `def example(P, n):`**

Every value of one phase that the documents quote.

**68: `    """Every intermediate value of phase P, as text, keys prefixed e<n>_."""`**

n = 1, 2, 3: the column of section 12; every key starts with e1_, e2_ or e3_.

**69: `    TX, TY = model.tables()`**

The two 16-word tables.

**70: `    s0, s1, s2 = (P >> 21) & 1, (P >> 22) & 1, (P >> 23) & 1`**

The eighth: bits 21, 22, 23 of P.

**71: `    k = (P >> 17) & 15`**

The slice: bits 20 to 17.

**72: `    sl = k ^ (15 * s0)`**

The slice read: backwards (15 − k) in an odd eighth.

**73: `    fine = P & (2**17 - 1)`**

The fine angle: the lowest 17 bits.

**74: `    swap = s0 ^ s1`**

The swap signal.

**75: `    X0, Y0 = (int(TY[sl]), int(TX[sl])) if swap else (int(TX[sl]), int(TY[sl]))`**

The table values, exchanged when swap = 1.

**76: `    mag, neg, r = (int(v[0]) for v in model.angle(np.array([fine])))`**

The model's angle block, on an array of one value: |d|, its sign (1 = negative) and r.

**77: `    d = -mag if neg else mag`**

d with its sign.

**78: `    a_units = 8192 * mag + int(model.r16.EXTRA[mag])`**

The angle of d in units of 2^-21 rad: 8192·|d| + EXTRA[|d|].

**79: `    dn = neg ^ s1`**

The direction of stage 1: the sign of d, reversed when REV = s1 = 1 (as in `model.run`).

**80: `    rows1x, rows1y = stage1_rows(X0, Y0, mag, dn ^ 1), stage1_rows(Y0, X0, mag, dn)`**

The stage 1 rows of X1 (main X0, other Y0) and of Y1.

**81: `    X1, Y1 = sum(v for _, v in rows1x), sum(v for _, v in rows1y)`**

Their sums: X1 and Y1.

**82: `    digs, rows2x, ga, g, grx = stage2_rows(X1, Y1, r, s1 ^ 1)`**

The stage 2 rows of X2.

**83: `    _, rows2y, _, _, gry = stage2_rows(Y1, X1, r, s1)`**

And of Y2 (the digits, a and g are the same).

**84: `    X2, Y2 = X1 + sum(rows2x) + grx - 1, Y1 + sum(rows2y) + gry - 1`**

X2 and Y2: the rows, the g row and the −1 of section 10.5.

**85: `    X, Y = (int(v[0]) for v in model.run(np.array([P << 12])))`**

The model's whole calculation for this phase (the accumulator value is P·2^12).

**86: `    assert (X1, Y1, X2, Y2) == (int(model.stage1(*map(np.array, ([X0], [Y0], [mag], [dn ^ 1])))[0]),`**

Check: the rows add up to what the model's own `stage1` and `stage2` give.

**87: `                                int(model.stage1(*map(np.array, ([Y0], [X0], [mag], [dn])))[0]),`**

Continues the line above.

**88: `                                int(model.stage2(*map(np.array, ([X1], [Y1], [r], [s1 ^ 1])))[0]),`**

Continues the line above.

**89: `                                int(model.stage2(*map(np.array, ([Y1], [X1], [r], [s1])))[0]))`**

Continues the line above.

**90: `    assert X == (~X2 if s1 ^ s2 else X2) and Y == (~Y2 if s2 else Y2)`**

Check: the model's output is X2, Y2 with the signs of section 11.

**91: `    A = P * 2 * math.pi / 2**PB`**

The phase in radians.

**92: `    theta = (P & (2**21 - 1)) * STEP`**

θ, the angle within the eighth, in degrees (the lowest 21 bits of P).

**93: `    z = fine - 65536`**

z, the distance from the slice's centre, in phase steps.

**94: `    turn = (math.copysign(a_units, d) + r) * RAD * (-1 if s1 else 1)`**

The angle the point is turned by: d's angle with its sign, plus r, backwards when REV = 1 (radians).

**95: `    e = dict(P=P, deg=f'{deg(A):.5f}', bits=f'{s2}{s1}{s0}', eighth=4 * s2 + 2 * s1 + s0, theta=f'{theta:.2f}',`**

The values as text, under the names the templates use (without the prefix). Short names: deg = A in degrees, bits = s2 s1 s0, eighth = 4·s2 + 2·s1 + s0, phi = φ, centre = the slice's centre;

**96: `             phi=f'{(45 - theta if s0 else theta):.2f}', k=k, sl=sl, centre=f'{(sl + 0.5) * 2.8125:.5f}', fine=fine,`**

φ = 45° − θ in an odd eighth; the centre is (sl + ½)·2.8125°;

**97: `             swap=swap, rev=s1, invx=s1 ^ s2, invy=s2, TX=int(TX[sl]), TY=int(TY[sl]), X0=X0, Y0=Y0,`**

the four control bits (REV = s1, INVX = s1 xor s2, INVY = s2) and the table values;

**98: `             at0=f'{deg(math.atan2(Y0, X0)):.2f}', z=num(z), zdeg=num(z * STEP, '.5f'), zdegp=num(z * STEP, '.5f', True),`**

at0 = the angle of the point (X0, Y0); zdeg = z in degrees (zdegp with a + when positive);

**99: `             zt=num(z >> 10), m=(~(z >> 10) if z < 0 else z >> 10), d=num(d), dang=num(deg(math.asin(d / 256)), '.5f'),`**

zt = z >> 10, m = its size, dang = arcsin(d/256) in degrees;

**100: `             a=a_units, z3217=f'{z * 3217 / 4096:.2f}', r=num(r), rang=num(deg(r * RAD), '.5f'),`**

z·3217/4096 = z in units of 2^-21 rad; rang = r in degrees;

**101: `             turn=num(deg(turn), '.5f', True) + ('° (backwards: REV = 1)' if s1 else '°'),`**

the turn, with a note when it is backwards;

**102: `             X1=X1, Y1=Y1, ga=ga, g=g, growth=f'{r * r / 2**20:.2f}', X2=X2, Y2=Y2, at2=f'{deg(math.atan2(Y2, X2)):.2f}',`**

ga = a = |r| >> 8, growth = r²/2^20 (units of 2^-23), at2 = the angle of (X2, Y2);

**103: `             X=num(X), Y=num(Y), Xinv=(f' (= ~{X2})' if s1 ^ s2 else ''), Yinv=(f' (= ~{Y2})' if s2 else ''),`**

the outputs, and "(= ~X2)" where a sign was changed;

**104: `             ex=num(math.cos(A) * ONE, '.2f'), ey=num(math.sin(A) * ONE, '.2f'),`**

the exact cos A, sin A × 2^23;

**105: `             lowx=f'{math.cos(A) * ONE - X:.0f}', lowy=f'{math.sin(A) * ONE - Y:.0f}',`**

how far X and Y are below them;

**106: `             digs=', '.join(num(v) for v in digs),`**

the digits, e0 first;

**107: `             digsum=' '.join((num(v * 4**i) if i == 0 else ('− ' if v < 0 else '+ ') + str(abs(v * 4**i)))`**

and their values as a sum, e0 + e1·4 + …, leaving out zero digits.

**108: `                             for i, v in enumerate(digs) if v))`**

Continues the line above.

**109: `    e['s1_rows'] = '\n'.join(setTmplt(TXT['s1_row'], dict(label=lx, x=num(vx, plus=i > 0), y=num(vy, plus=i > 0)))`**

The table of section 9.4: one row (text `s1_row`) per stage 1 row, X1's and Y1's side by side; + on every row but the first.

**110: `                             for i, ((lx, vx), (_, vy)) in enumerate(zip(rows1x, rows1y)))`**

Continues the line above.

**111: `    rows = [setTmplt(TXT['s2_row'], dict(i='', e='', w='the coordinate itself', x=X1, y=Y1))]`**

The table of section 10.5: first the coordinate itself,

**112: `    rows += [setTmplt(TXT['s2_row'], dict(i=i, e=num(v), w=num(v * 4**i), x=num(x, plus=True), y=num(y, plus=True)))`**

then one row per digit: i, e_i, e_i·4^i, the X row, the Y row;

**113: `             for i, (v, x, y) in enumerate(zip(digs, rows2x, rows2y))]`**

Continues the line above.

**114: `    rows.append(setTmplt(TXT['s2_row'], dict(i='', e='', w=f'g row, ⌊{g}·itself/2^23⌋', x=num(grx), y=num(gry))))`**

then the g row

**115: `    rows.append(setTmplt(TXT['s2_row'], dict(i='', e='', w='the missing +1', x='−1', y='−1')))`**

and the −1.

**116: `    e['s2_rows'] = '\n'.join(rows).replace('|  |', '| |')`**

Joined; empty cells written `| |` as in the rest of the document.

**117: `    th, D = model.ANG['thresholds'], {k: int(v[mag]) for k, v in model.DIG.items()}`**

The thresholds of d and the decoder's outputs, for the sentences of sections 8.3 and 9.4.

**118: `    e['mcmp'] = (f'≥ {th[mag - 1]}' if mag else '') + (' but ' if 0 < mag < len(th) else '') + (f'< {th[mag]}' if mag < len(th) else '')`**

Where m lies between the thresholds, e.g. "≥ 46 but < 56".

**119: `    e['dp'] = num(d, plus=True)`**

d with its sign, e.g. "+5".

**120: `    e['ddec'] = (f"{mag} = {D['a']} {'−' if D['b_neg'] else '+'} {D['b']}" if D['b'] else f"{mag} = {D['a']}") + \`**

|d| as a ± b and d² as sq1 + sq2 + sq3, e.g. "5 = 4 + 1, d² = 25 = 1 + 8 + 16",

**121: `                f", d² = {mag * mag} = " + ' + '.join(str(D[q]) for q in ('sq1', 'sq2', 'sq3') if D[q])`**

leaving out zero copies.

**122: `    e['odd'] = ' (odd: mirrored)' if s0 else ''`**

A note for an odd eighth,

**123: `    e['slx'] = f' (= {k} xor 15)' if s0 else ''`**

and how its slice is read.

**124: `    e['deg2'] = f'{deg(A):.2f}'`**

A in degrees with 2 decimals, for the sentence below the table of section 12.

**125: `    e['c90'] = f'{90 - (sl + 0.5) * 2.8125:.5f}'`**

90° − the slice's centre: where a swapped point lies.

**126: `    e['sum_deg'] = f'{float(e["centre"]) + deg(math.asin(d / 256)) + deg(r * RAD):.5f}'`**

The centre + d's angle + r's angle, for section 3.

**127: `    return {f'e{n}_{key}': str(v) for key, v in e.items()}`**

All as text, the key prefixed with e1_, e2_ or e3_.

### 7.4 The numbers of the model

**130: `# ---- numbers of the model ----`**

Section heading in the file.

#### `model_numbers` (line 131)

**131: `def model_numbers():`**

Every number that comes from the model alone.

**132: `    N = {}`**

The dictionary of names and texts that fills the templates.

**133: `    TX, TY = model.tables()`**

Continues the line above.

**134: `    for half, ks in (('a', range(8)), ('b', range(8, 16))):`**

The table of section 6, in two halves of 8 slices (tab_a, tab_b).

**135: `        rows = [setTmplt(TXT['table_row'], dict(head=h, cells=' | '.join(f(i) for i in ks))) for h, f in`**

Four rows: sl, the centre, TX, TY (text `table_row`);

**136: `                (('sl', str), ('centre', lambda i: f'{(i + 0.5) * 2.8125:.5f}°'), ('TX', lambda i: str(TX[i])), ('TY', lambda i: str(TY[i])))]`**

the function after each heading writes one cell.

**137: `        rows.insert(1, '|---' * 9 + '|')`**

The line under the heading row of a Markdown table.

**138: `        N[f'tab_{half}'] = '\n'.join(rows)`**

The half, as text.

**139: `    growth = (np.arange(len(model.GAIN)) + 0.5)**2 / 16`**

The length growth of stage 2 at the middle of each step a = 0..17: (a + ½)²/16 units of 2^-23 (as `model.tables`).

**140: `    left = growth - model.GAIN`**

What g leaves of it.

**141: `    N.update(centre=f'{(left.max() + left.min()) / 2}', left_lo=f'{left.min():.2f}', left_hi=f'{left.max():.2f}',`**

centre = the middle of what is left (3.515625), taken off the tables; left_lo, left_hi = its range;

**142: `             left_half=f'{(left.max() - left.min()) / 2:.1f}', headroom_units=model.CFG['headroom'] * 8)`**

left_half = half the range; headroom_units = 4·2^-20 in units of 2^-23 = 32.

**143: `    fine = np.arange(1 << 17)`**

Every fine angle, 0 to 131071.

**144: `    mag, neg, r = model.angle(fine)`**

The model's angle block on all of them at once.

**145: `    z, d = fine - 65536, np.where(neg == 1, -mag, mag)`**

z and d with its sign.

**146: `    rows = []`**

Continues the line above.

**147: `    for k in range(7):`**

One row of the table of section 8.2 per d = 0 to 6:

**148: `        s = d == k`**

the fine angles that give this d;

**149: `        ang = deg(math.asin(k / 256))`**

arcsin(d/256) in degrees;

**150: `        rows.append(setTmplt(TXT['d_row'], dict(d=k, z0=num(z[s].min()), z1=z[s].max(), g0=num(z[s].min() * STEP, '.4f'),`**

the range of z, in phase steps and degrees,

**151: `                                                g1=f'{z[s].max() * STEP:.4f}', ang=f'{ang:.5f}°' if k else '0°',`**

the angle (0° for d = 0),

**152: `                                                a=8192 * k + int(model.r16.EXTRA[k]))))`**

and its value a in units of 2^-21 rad.

**153: `    N['d_rows'] = '\n'.join(rows)`**

The table, as text.

**154: `    exact = z * 2 * math.pi / 2**PB - np.arcsin(d / 256)`**

The exact rest for stage 2, in radians: z converted, minus arcsin(d/256).

**155: `    N.update(extra=', '.join(str(int(v)) for v in model.r16.EXTRA), thresholds=', '.join(map(str, model.ANG['thresholds'])),`**

extra = EXTRA, thresholds = the thresholds of d;

**156: `             per_d=f'{2**PB / (2 * math.pi * 256):.1f}', per_d10=f'{2**PB / (2 * math.pi * 256) / 1024:.2f}',`**

per_d = phase steps per step of d, 2^24/(2π·256) = 10430.4, and per_d10 = that / 1024;

**157: `             r_lo=num(int(r.min())), r_hi=int(r.max()), r_lo_deg=num(deg(r.min() * RAD), '.4f'),`**

the range of r, in units and in degrees,

**158: `             r_hi_deg=num(deg(r.max() * RAD), '.4f', True), r_margin=f'{8192 / max(-r.min(), r.max()):.1f}',`**

the margin of a 14-bit r (8192 / the largest |r|),

**159: `             r_err=f'{np.abs(r * RAD - exact).max() / 1e-7:.2f}', unit_rad=f'{RAD / 1e-7:.2f}',`**

the largest error of r against the exact rest (in 10^-7 rad), one unit in 10^-7 rad,

**160: `             unit_deg=f'{deg(RAD):.7f}', step_deg=f'{STEP:.7f}')`**

one unit of r and one phase step in degrees.

**161: `    rmax = max(-int(r.min()), int(r.max())) * RAD`**

The largest |r|, in radians.

**162: `    N.update(rho=f'{rmax:.5f}', sin_err=f'{(rmax - math.sin(rmax)) / 1e-9:.1f}', cos_err=f'{(1 - math.cos(rmax)) / 1e-6:.1f}',`**

Section 10.1: ρ, the error of sin ρ ≈ ρ (in 10^-9) and of cos ρ ≈ 1 (in 10^-6),

**163: `             growth_max=f'{rmax**2 / 2 * ONE:.0f}', a_max=int(((~r.min()) >> 8)))`**

the largest growth ρ²/2 in units of 2^-23, and the largest a.

**164: `    cos_err = max((1 - k * k / 2**17 - math.sqrt(1 - k * k / 2**16)) * ONE for k in range(7))`**

Section 9.1: the largest error of cos α ≈ 1 − d²/2^17 against √(1 − d²/2^16), in units of 2^-23.

**165: `    N['cos1_err'] = f'{cos_err:.2f}'`**

As text.

**166: `    info, n = {}, CFG['random_phases']`**

Section 13: the accuracy over 4,194,304 random phases.

**167: `    acc = np.random.default_rng(1).integers(0, 1 << 36, n)`**

Random 36-bit accumulator values, always the same ones (seed 1).

**168: `    X, Y = model.run(acc, info)`**

The model's X and Y; `info` gets the largest result before the signs (hi).

**169: `    t = (acc >> (36 - PB)) * 2 * math.pi / 2**PB`**

The phase of each, in radians.

**170: `    ex, ey = X - np.cos(t) * ONE, Y - np.sin(t) * ONE`**

The errors, in units of 2^-23.

**171: `    N.update(n_random=f'{n:,}', ex_lo=num(ex.min(), '.1f'), ex_hi=num(ex.max(), '.1f', True), ey_lo=num(ey.min(), '.1f'),`**

Their ranges,

**172: `             ey_hi=num(ey.max(), '.1f', True), hi=info['hi'])`**

and the largest result (section 6).

**173: `    words = list(model.CFG['report']['words'])`**

The three frequency words of Figure 10 (`radix16b_model.yaml`, report).

**174: `    rng = np.random.default_rng(CFG['spurs']['seed'])`**

And 9 more, random, made exactly as `variants_report.py` makes them (seed 3),

**175: `    more = [int(v) | 1 for v in rng.integers(1 << 26, 1 << 35, CFG['spurs']['more'])]`**

odd words between 2^26 and 2^35.

**176: `    spec, ns = [], model.CFG['report']['samples']`**

The results, and the number of samples, 65,536.

**177: `    for w in words + more:`**

For each of the 12 words:

**178: `        a = (np.arange(ns, dtype=object) * w % (1 << 36)).astype(np.int64)`**

the accumulator values of 65,536 clocks (exact whole numbers, then int64),

**179: `        spec.append(model.spectrum(*model.run(a), w))`**

the model's output, and its largest spur and SNR (`model.spectrum`).

**180: `    spurs, snrs = zip(*spec)`**

The spurs and the SNRs, apart.

**181: `    N.update(n_spur=len(spec), sfdr=f'{-max(spurs):.1f}', snr=f'{min(snrs):.1f}', samples=f'{ns:,}',`**

sfdr = minus the worst spur; snr = the lowest SNR;

**182: `             density=num(-min(snrs) - 90, '.1f'), density0=num(-min(snrs) - 90, '.0f'),`**

the noise density at 1 GHz = −SNR − 10·log10(10^9) = −SNR − 90 dB;

**183: `             truncation=f'{6.02 * PB:.1f}', f3=', '.join(f'{w / 2**36:.5f}' for w in words),`**

the phase-truncation rule, 6.02 dB per phase bit; the three frequencies as fractions of the clock;

**184: `             words3=f'{words[0]}, {words[1]} and {words[2]}',`**

the three words,

**185: `             f3b=f'{words[1] / 2**36:.5f}', n_more=CFG['spurs']['more'],`**

the second frequency, and the number of random words,

**186: `             spurs3=', '.join(num(s, '.1f') for s in spurs[:3]), snrs3=', '.join(f'{v:.1f}' for v in snrs[:3]))`**

and the spurs and SNRs at the three.

**187: `    for n_, P in enumerate(CFG['examples'], 1):`**

The three phases of section 12 (`ddfs_doc.yaml`, examples),

**188: `        N.update(example(P, n_))`**

each with all its values.

**189: `    N['_words'], N['_spurs'] = words, spurs[:3]`**

Kept as numbers for `main`: the three words and their spurs (the template uses no name starting with _).

**190: `    return N`**

The model's numbers.

### 7.5 The numbers of the gate-level circuit

**193: `# ---- numbers of the gate-level circuit ----`**

Section heading in the file.

#### `find` (line 194)

**194: `def find(tree, cell):`**

Finds a block in the power tree.

**195: `    """The node of the first instance of cell in the power tree (depth first)."""`**

Depth first: the block itself, then each child in turn.

**196: `    if tree.get('cell') == cell: return tree`**

This node is an instance of the cell.

**197: `    for c in tree.get('children', []):`**

Otherwise look in each child

**198: `        hit = find(c, cell)`**

(the same search, one level down);

**199: `        if hit: return hit`**

the first one found is returned.

**200: `    return None`**

Not in this branch.

#### `gate_numbers` (line 202)

**202: `def gate_numbers(words):`**

The gate-level runs: timing, cell counts, spectrum, power. About 27 s.

**203: `    G = CFG['gate']`**

Its settings (`ddfs_doc.yaml`, gate).

**204: `    net = ROOT / chk.CFG['netlist']`**

The netlist, `dsp/ported/tst_cordic4/tst_cordic4.yml` (`tools/cordic24_check.yaml`).

**205: `    f = chk.Flat(net)`**

The flattened netlist (`lib/tp_netlist.py`): every standard cell, with its instance path.

**206: `    cells = {b: [lf for lf in f.leaves if lf.name.startswith(p + '/')] for b, p in G['blocks'].items()}`**

The cells of each block, by instance path (ACCUM6 = X1/ACCM0, CORDIC6 = X1/QD_DDFS).

**207: `    out = dict(cells={b: len(v) for b, v in cells.items()}, flops={b: sum(lf.model == 'flop' for lf in v) for b, v in cells.items()})`**

Their numbers, and how many are flip-flops;

**208: `    out['cells']['all'], out['flops']['all'] = len(f.leaves), sum(lf.model == 'flop' for lf in f.leaves)`**

and the same for the whole netlist.

**209: `    banks = chk.ct.stages(f.name, f, [])[0]                  # register to register: FRQ from a register on the same clock`**

Static timing (`stages` of `tools/cordic_timing.py`): for each register bank the shortest period. No input has an arrival time: the frequency word is taken to come from a register on the same clock (register to register).

**210: `    out['timing'] = {}`**

The slowest bank of each block:

**211: `    for b, p in G['blocks'].items():`**

for each block,

**212: `        k = max((k for k in banks if k.startswith(p + '/')), key=lambda k: banks[k]['need'])`**

the bank inside it that needs the longest period,

**213: `        out['timing'][b] = {q: round(float(banks[k][q]), 1) for q in ('late', 'clock', 'setup', 'need')}`**

with its latest data arrival, clock arrival, setup time and period (ps).

**214: `    s = chk.Struct(net)`**

The netlist for the functional simulation (in Swift).

**215: `    out['spectrum'] = []`**

The spectrum at the three words:

**216: `    for w in words:`**

for each,

**217: `        x, y = chk.simulate(s, [w] * (model.CFG['report']['samples'] + 10))`**

65,546 clocks with the word constant (`simulate` of `tools/cordic24_check.py`),

**218: `        out['spectrum'].append(round(float(model.spectrum(x[10:], y[10:], w)[0]), 1))`**

and the largest spur of the last 65,536 (the first 10 fill the registers).

**219: `    rnd = random.Random(G['random']['seed'])`**

The random words of the power run "random": the same as `tools/cordic24_check.py` uses,

**220: `    for _ in range(G['random']['skip']): rnd.randrange(1 << 36)`**

after the 20,000 its first check draws.

**221: `    n = chk.CFG['periods']`**

1,001 periods.

**222: `    runs = dict(random=[rnd.randrange(1 << 36) for _ in range(n)], **{f'spec_{c}': [w] * n for c, w in zip('abc', words)})`**

Four power runs: random words, and the three constant words (spec_a, spec_b, spec_c).

**223: `    out['power'] = {}`**

Their results:

**224: `    for label, ws in runs.items():`**

for each run,

**225: `        assert not chk.power(f.name, net, label, ws), f'tp_run failed: {label}'`**

`power` of `tools/cordic24_check.py` writes the stimulus and runs `tools/tp_run.py --swift --no-reg-activity` into `out/cordic24/`; it stops here if the run fails a check.

**226: `        d = ROOT / chk.CFG['out'] / f.name.lower()`**

The run's folder, `out/cordic24/tst_cordic4/`.

**227: `        tree = yaml.safe_load((d / 'power_tree.yaml').read_text())`**

Its power tree: energy per period of every block.

**228: `        per = tree['per_ps']`**

The clock period, 1000 ps.

**229: `        uw = lambda node, part='total': node[part] / per * 1e3`**

Energy per period (fJ) to power (µW): fJ / ps × 1000.

**230: `        row = dict(total=uw(tree['tree']), leak=uw(tree['tree'], 'leakage'))`**

The total and its leakage,

**231: `        for key, cell in G['parts'].items():`**

and for each part of section 16.3 (`ddfs_doc.yaml`, parts):

**232: `            node = find(tree['tree'], cell)`**

its block in the tree,

**233: `            row[key], row[key + '_leak'] = uw(node), uw(node, 'leakage')`**

its power and its leakage.

**234: `        out['power'][label] = {k: round(float(v), 3) for k, v in row.items()}`**

Kept to 0.001 µW.

**235: `    out['date'] = datetime.date.today().isoformat()`**

The date of the runs.

**236: `    return out`**

These are the numbers saved in `results/tst_cordic4/ddfs_numbers.yaml`.

#### `gate_text` (line 238)

**238: `def gate_text(g, N):`**

Turns the gate-level numbers into the texts the templates use.

**239: `    """The gate-level numbers as text for the templates."""`**

Continues the line above.

**240: `    t, p, G = g['timing'], g['power'], CFG['gate']`**

Short names.

**241: `    pb, pr, ghz = p['spec_b'], p['random'], G['clock_ghz']`**

The specification uses the run at 0.12346 of the clock (spec_b), the highest; section 16.3 uses the random run; the second clock is 2.5 GHz.

**242: `    scale = lambda P, L: ((P - L) * ghz + L) / 1000`**

Power at 2.5 GHz from power P at 1 GHz with leakage L: leakage stays, the rest grows with the clock; in mW.

**243: `    T = dict(cells=f"{g['cells']['all']:,}", flops=g['flops']['all'], cells_acc=g['cells']['ACCUM6'], cells_c6=f"{g['cells']['CORDIC6']:,}",`**

Cells and flip-flops, by block and in all;

**244: `             flops_acc=g['flops']['ACCUM6'], flops_c6=g['flops']['CORDIC6'],`**

Continues the line above.

**245: `             lat_acc=G['latency']['ACCUM6'], lat_c6=G['latency']['CORDIC6'], lat=sum(G['latency'].values()),`**

the latencies (`ddfs_doc.yaml`, gate: latency);

**246: `             late=t['CORDIC6']['late'], clk=t['CORDIC6']['clock'], setup=t['CORDIC6']['setup'], need=t['CORDIC6']['need'],`**

the slowest bank's arrival, clock, setup and period;

**247: `             need_acc=t['ACCUM6']['need'], fmax=f"{1e3 / t['CORDIC6']['need']:.1f}", fmax2=f"{1e3 / t['CORDIC6']['need']:.2f}",`**

the maximum clock = 1/period (1000/ps gives GHz), with 1 and 2 decimals;

**248: `             fmax_acc=f"{1e3 / t['ACCUM6']['need']:.1f}", fmax_c6=f"{1e3 / t['CORDIC6']['need']:.1f}",`**

the same for each block;

**249: `             p_acc=f"{pb['acc'] / 1000:.2f}", p_c6=f"{pb['c6'] / 1000:.1f}", p_all=f"{pb['total'] / 1000:.1f}",`**

power at 1 GHz in mW, by block and in all;

**250: `             p_a=f"{p['spec_a']['total'] / 1000:.1f}", p_c=f"{p['spec_c']['total'] / 1000:.1f}", leak=f"{pb['leak'] / 1000:.1f}",`**

the totals at the other two frequencies, and the leakage;

**251: `             q_acc=f"{scale(pb['acc'], pb['acc_leak']):.1f}", q_c6=f"{scale(pb['c6'], pb['c6_leak']):.1f}",`**

power at 2.5 GHz, each block with its own leakage;

**252: `             q_all=f"{scale(pb['total'], pb['leak']):.1f}", ghz=ghz,`**

Continues the line above.

**253: `             r_rot=f"{pr['rot'] / 1000:.2f}", r_tx=f"{pr['tx'] / 1000:.2f}", r_ty=f"{pr['ty'] / 1000:.2f}",`**

section 16.3: the rotation, the two tables,

**254: `             r_acc=f"{pr['acc'] / 1000:.2f}", r_rest=f"{(pr['total'] - pr['rot'] - pr['tx'] - pr['ty'] - pr['acc']) / 1000:.2f}",`**

the accumulator, and the rest (the total minus those four),

**255: `             r_all=f"{pr['total'] / 1000:.2f}", gate_date=g['date'])`**

the total; and the date of the runs.

**256: `    T['spec_date'] = datetime.date.fromisoformat(g['date']).strftime('%-d %B %Y')`**

The date on the specification page, e.g. "18 December 2026".

**257: `    T['scale_eq'] = f"({T['p_all']} − {T['leak']}) × {ghz} + {T['leak']} = {T['q_all']}"`**

The scaling written out, e.g. "(11.5 − 2.7) × 2.5 + 2.7 = 24.7".

**258: `    return T`**

The texts.

### 7.6 The program

**261: `# ---- the program ----`**

Section heading in the file.

#### `main` (line 262)

**262: `def main():`**

The program.

**263: `    fast = '--fast' in sys.argv`**

With --fast, the gate-level runs are skipped.

**264: `    say('start', what='model numbers' + ('' if fast else ', then the gate-level runs'))`**

Says what it will do.

**265: `    t0 = time.time()`**

Starts a clock.

**266: `    N = model_numbers()`**

The model's numbers (about 2.5 s).

**267: `    say('model', s=f'{time.time() - t0:.1f}')`**

And how long they took.

**268: `    saved = ROOT / CFG['saved']`**

The file of the gate-level numbers.

**269: `    if fast:`**

With --fast:

**270: `        g = yaml.safe_load(saved.read_text())`**

read them,

**271: `        say('fast', path=CFG['saved'], date=g['date'])`**

and say from which day.

**272: `    else:`**

Otherwise:

**273: `        t0 = time.time()`**

Continues the line above.

**274: `        g = gate_numbers(N['_words'])`**

run the gate-level part,

**275: `        saved.write_text(yaml.safe_dump(g, sort_keys=False))`**

save its numbers,

**276: `        say('gate', s=f'{time.time() - t0:.0f}', path=CFG['saved'])`**

and say how long it took.

**277: `        for w, s, m in zip(N['_words'], g['spectrum'], N['_spurs']):`**

Then, for each of the three words:

**278: `            assert abs(s - m) < 0.05, f'gate-level spectrum {s} differs from the model {m:.1f}'`**

the netlist's largest spur must equal the model's (they compute the same outputs, so this is a check of the run, not an approximation);

**279: `            say('spec_same', f=f'{w / 2**36:.5f}', spur=num(s, '.1f'))`**

say so.

**280: `    N.update(gate_text(g, N))`**

All the names together.

**281: `    for tmpl, out in CFG['documents']:`**

For each template and its document (`ddfs_doc.yaml`, documents):

**282: `        text = setTmplt((ROOT / tmpl).read_text(), N)`**

fill the template; a name missing from N stops the program (`substitute`),

**283: `        old = (ROOT / out).read_text() if (ROOT / out).exists() else ''`**

read the document as it was,

**284: `        (ROOT / out).write_text(text)`**

write the new one,

**285: `        say('wrote', path=out, same='unchanged' if text == old else 'changed')`**

and say whether it changed.

**286: `    folder, src, pdf = CFG['pdf']`**

The specification page's folder, source and PDF.

**287: `    env = dict(os.environ, SOURCE_DATE_EPOCH=CFG['pdf_epoch'], FORCE_SOURCE_DATE='1')      # the same PDF for the same text`**

A fixed creation date (2026-01-01) for the PDF, so that it changes only when its text does.

**288: `    subprocess.run(['pandoc', src, '-o', pdf, '--pdf-engine=pdflatex'], cwd=ROOT / folder, env=env, check=True)`**

pandoc turns the Markdown page into a PDF through LaTeX (pdflatex); stops if it fails.

**289: `    say('pdf', path=f'{folder}/{pdf}')`**

Says it is written.

**292: `if __name__ == '__main__':`**

When the file is run (not imported):

**293: `    main()`**

run the program.
