# Lookup-table multiplication of a coefficient by a signal

## Overview

This document describes a bit-accurate model of a 20-bit × 20-bit fixed-point multiply,

    Y = floor(C · S / 2^20)

where

- **C** is an unsigned 20-bit coefficient with full scale 2^20 (`0x80000` = 0.5),
- **S** is a signed 20-bit two's-complement signal, bits `s[19] … s[0]`,
- **Y** is the product truncated to a 20-bit two's-complement number (same format as S).

Instead of forming twenty 1-bit partial products, S is consumed 4 bits (one nibble) at a
time. The product of C with each nibble is read from a 16-entry lookup table (LUT) holding
`C·k, k = 0…15`, so no multiplier is needed. The partial results are accumulated from the
least significant nibble upwards, and the accumulator is truncated to 24 bits (by a 4-bit
right shift) before each addition. Because truncating integers step by step gives the same
floor as truncating once at the end, **the result is exact**: it equals the full 40-bit
product truncated to its top 20 bits.

The top nibble holds the sign bit, and there are two ways to treat it, both implemented:

- **split**: add `C·S[18:16]` and subtract `C·8·s[19]` (three operands in the last step);
- **signed**: read `S[19:16]` as a signed 4-bit index (−8…7) and add or subtract one
  table entry (two operands in the last step).

Files (all in the project root, run from there):

| File | What it holds |
|---|---|
| `lut_mult.py` | class `LUTMult`: the LUT multiplier, both top-nibble modes, self-test in `main()` |
| `radix16_mult.py` | class `LUTMultPar(LUTMult)`: parallel radix-16 variant with column truncation; `errStudy()` measures its error (section 5.1) |
| `km_coeff_mult4.py` | bit-accurate model of the schematic `KM_COEFF_MULT4` (std28_lib `km_lib`), one function per schematic, as drawn and fixed; `chkSim()` checks it against a netlist simulation (section 8) |
| `csacc_mult.py` | class `LUTMultCSAcc(LUTMult)`: serial algorithm with a carry-save accumulator; `errStudy()` measures its error (section 5.2) |
| `booth_mult.py` | class `BoothMult`: truncated radix-4 Modified Booth multiplier with a Wallace tree; `errStudy()` measures its error (section 5.3) |
| `cost_eval.py` | cost evaluation (section 6): reads the three YAML files below, writes `out/cost_report.md` |
| `cost_metrics.yaml` | delay and area of each high-level block (placeholders until technology data) |
| `cost_designs.yaml` | every design as phases, stages and blocks, written by hand (6.4) |
| `cost_gen.py` | generates the design descriptions from the models (6.9): writes `out/cost_designs_auto.yaml` and `out/cost_report_auto.md` |
| `cost_gen.yaml` | which designs to generate: model, parameters, clocked or not, error rate |
| `lib/hwrec.py` | hardware recorder used by the models: `Hw` (values only, the default) and `HwRecord` (also records the block graph) |
| `cost_report.yaml` | text and table templates of the cost report |
| `csa_mult.py` | reference bit-level multiplier: 20 partial products reduced by a Wallace tree or a linear array of carry-save adders (CSAs) |
| `lib/TwosCmpltLib.py` | class `TwoCmplt` (fixed-width two's-complement integer) and the CSA primitives `csA3`, `csA2S1`, … |

## Sections

1. Overview
2. Sections
3. Algorithm
   - 3.1 Decomposition of C·S
   - 3.2 Building the table
   - 3.3 Steps 1–4: the unsigned nibbles S[15:0]
   - 3.4 Step 5, top nibble, mode `split`
   - 3.5 Step 5, top nibble, mode `signed`
   - 3.6 Step 6: output truncation
   - 3.7 Why 24 bits suffice, and why the truncation is exact
   - 3.8 Worked example
4. Key Python code
5. Comparison with a truncated Modified-Booth Wallace-tree multiplier
   - 5.1 Parallel radix-16 variant: measured error
   - 5.2 Carry-save-accumulator variant: measured error
   - 5.3 Truncated Modified Booth + Wallace tree: measured error
6. Cost evaluation from high-level blocks
   - 6.1 Purpose
   - 6.2 The process
   - 6.3 Block metrics
     - 6.3.1 Booth encoder and selector: function and an initial gate estimate
   - 6.4 Describing a design
   - 6.5 How delay and area are computed
   - 6.6 Results with the placeholder metrics
   - 6.7 Changing metrics and designs
   - 6.8 Decisions to approve, limitations, next steps
   - 6.9 Design descriptions generated from the models
7. Open points
8. Hardware realization `KM_COEFF_MULT4` and deferred improvements
   - 8.1 What the schematic computes (fixed 2026-11-26)
   - 8.2 Deferred improvement plan (not started)

## 3. Algorithm

### 3.1 Decomposition of C·S

S is two's complement, so its sign bit has weight −2^19:

    S = −s[19]·2^19 + S[18:0]

    C·S = −C·s[19]·2^19 + C·S[18:0]

`C·S[18:0]` is an unsigned × unsigned product. Splitting `S[18:0]` into nibbles:

    C·S[18:0] = C·S[18:16]·2^16 + C·S[15:12]·2^12 + C·S[11:8]·2^8 + C·S[7:4]·2^4 + C·S[3:0]

and the sign term sits at the same weight as the top field: `−C·s[19]·2^19 = −C·(8·s[19])·2^16`.
So

    C·S = 2^16·( C·S[18:16] − C·8·s[19] ) + 2^12·C·S[15:12] + 2^8·C·S[11:8] + 2^4·C·S[7:4] + C·S[3:0]

Every term is `C·k` for some `k` in 0…15, i.e. one table entry.

### 3.2 Building the table

    LUT[0] = 0
    for k = 1 … 15:
        LUT[k] = LUT[k−1] + C          # 24-bit unsigned; 15·C ≤ 15·(2^20 − 1) < 2^24

The table depends only on C. It is built once per coefficient (or held in ROM/registers when
C is a fixed or rarely changing coefficient). In hardware only the odd multiples need adders:
`LUT[2k] = LUT[k] << 1`, so `C, 2C, 4C, 8C` are shifts, and `3C, 5C, 7C, 9C, 11C, 13C, 15C`
are seven additions.

### 3.3 Steps 1–4: the unsigned nibbles S[15:0]

The accumulator `acc` is unsigned 24-bit in these steps. Horner's rule from the bottom: each
step shifts the previous result right by 4 (dropping its 4 LSBs, which is the truncation to
24 bits), then adds the next table entry, whose weight is 16× the previous one.

    acc = LUT[ S[3:0] ]                          # step 1
    acc = (acc >> 4) + LUT[ S[7:4]   ]           # step 2
    acc = (acc >> 4) + LUT[ S[11:8]  ]           # step 3
    acc = (acc >> 4) + LUT[ S[15:12] ]           # step 4

After step j, `acc = floor( C·S[4j−1:0] / 2^(4(j−1)) )`, an unsigned number below 16·C.

### 3.4 Step 5, top nibble, mode `split`

The top field `S[18:16]` (3 bits, 0…7) is added and the sign bit is subtracted at weight 8,
both from the same table. The index of the subtracted entry is the 4-bit pattern
`s[19] 0 0 0`, i.e. 0 or 8.

    a   = acc >> 4                               # signed 24-bit from here on
    b   = LUT[ S[18:16] ]                        # 0 … 7C
    c   = LUT[ {s[19], 0, 0, 0} ]                # 0 or 8C
    (s, cy) = CSA_a+b−c(a, b, c)                 # csA2S1: c inverted, +1 in the carry LSB
    acc = s + cy                                 # one carry-propagate add (CPA)

Cost: two table reads (or one read port plus a hard-wired 8C, since `8C = C << 3`), one row
of 24 full adders, one 24-bit CPA.

### 3.5 Step 5, top nibble, mode `signed`

Here the whole top nibble `S[19:16]` is read as a signed 4-bit number

    n = −8·s[19] + S[18:16]        ∈ {−8, …, 7}

which is exactly the value of the top field including the sign bit, so step 5 is

    acc = (acc >> 4) + C·n

The table only holds the non-negative multiples `C·0 … C·15`, so a negative `n` is
handled by reading `C·|n|` and subtracting it:

    n   = S[19:16] as signed 4-bit           # −8 … 7
    m   = |n| as a 4-bit pattern             # 0 … 8
    a   = acc >> 4                           # signed 24-bit
    b   = LUT[m]
    if s[19] = 0:  acc = a + b               # n ≥ 0, m = n
    if s[19] = 1:  acc = a − b               # n < 0, m = −n ∈ 1 … 8

Details of each piece:

1. **Sign = control.** `s[19] = 1` exactly when `n < 0`, so the sign bit alone chooses add or
   subtract. No comparison is needed.
2. **Magnitude of the index.** `m = |n|` is a 4-bit conditional negation of the index:
   `m = (S[19:16] XOR {4{s[19]}}) + s[19]` (mod 16). It only ever handles 4 bits, so it is
   a few gates, not a datapath operation. The case `n = −8` (pattern `1000`) is the one
   that would overflow a signed 4-bit negation: −(−8) = 8 does not fit in signed 4 bits,
   and the 4-bit negation gives back `1000`. Read as an **unsigned** index that pattern
   is 8, which is the right magnitude, and `LUT[8] = 8C` exists. So the wrap-around is
   harmless as long as `m` is used as an unsigned index. In the Python this is
   `abs(n).getBts()`: `abs` of a 4-bit `TwoCmplt` −8 wraps to itself, and `getBts()`
   reinterprets the pattern as unsigned 8.
3. **Subtraction as invert-and-carry-in.** `a − b = a + (NOT b) + 1`. The table output is
   XOR-ed with 24 copies of `s[19]` (a conditional inverter) and `s[19]` goes in as the
   adder's carry-in:

        acc = a + (b XOR {24{s[19]}}) + s[19]

   This is one 24-bit adder with a carry-in, no extra CSA row.
4. **Range of entries used.** Positive n uses `LUT[0…7]`, negative n uses `LUT[1…8]`.
   So the top step needs only entries 0…8; the full 16-entry table is still needed for
   steps 1–4.

Equivalent forms (not implemented, for later choice): a second, signed table
`LUTs[u] = C·(u − 16·u[3])` indexed directly by the pattern `u = S[19:16]` removes the
magnitude logic and the conditional inverter at the cost of 16 more stored words (only 8
of them new, since `LUTs[u] = −LUT[16 − u]` for u ≥ 8).

**split vs signed, side by side**

| | split | signed |
|---|---|---|
| operands in step 5 | 3 (`a`, `LUT[S[18:16]]`, `−LUT[8·s19]`) | 2 (`a`, `±LUT[|n|]`) |
| adders in step 5 | 24-bit CSA row + 24-bit CPA | 24-bit CPA with carry-in |
| extra logic | second table read (or `C<<3`) | 4-bit index negation, 24 XOR gates |
| table entries used in step 5 | 0…7 and 0 or 8 | 0…8 |
| same structure as steps 1–4 | no (one extra operand) | yes (one table read, one add) |

The signed mode makes the top step look like the other four, which suits a sequential
implementation (one LUT read and one adder reused five times, plus an add/subtract control
in the last cycle). The split mode keeps the table index purely unsigned in every step.

### 3.6 Step 6: output truncation

    Y = acc[23:4]          # 20-bit two's complement

The total weight of `acc` after step 5 is 2^16; dropping 4 more bits gives weight 2^20.

### 3.7 Why 24 bits suffice, and why the truncation is exact

- **No overflow in steps 1–4.** By induction, `acc < 16·C`: step 1 gives at most `15·C`;
  then `(acc >> 4) < C` and the new entry is at most `15·C`, so the sum is below `16·C ≤ 2^24`.
- **No overflow in step 5.** `(acc >> 4) < C` and the added value lies in `[−8C, 7C]`, so
  `acc ∈ [−8C, 8C)`, and `8C < 2^23`: it fits signed 24-bit.
- **Exact result.** For an integer x and positive integer d, `floor(floor(x)/d) = floor(x/d)`,
  and adding an integer commutes with floor (`floor(x) + k = floor(x + k)`). So each
  "shift right by 4, then add an integer entry" is identical to doing the exact arithmetic
  and truncating once at the end: `Y = floor(C·S / 2^20)` with no rounding error.
  The tests in `lut_mult.py` check this against `(C*S) >> 20` for both modes.

### 3.8 Worked example

C = `0x80000` (0.5), S = −123457 = `0xE1DBF`, so the nibbles are
`S[19:16] = 0xE`, `S[15:12] = 1`, `S[11:8] = 0xD`, `S[7:4] = 0xB`, `S[3:0] = 0xF`.

| step | split | signed |
|---|---|---|
| 1, `S[3:0]` = 15 | `0x780000` | `0x780000` |
| 2, `S[7:4]` = 11 | `0x5F8000` | `0x5F8000` |
| 3, `S[11:8]` = 13 | `0x6DF800` | `0x6DF800` |
| 4, `S[15:12]` = 1 | `0x0EDF80` | `0x0EDF80` |
| 5 | `S[18:16]` = 6, `8·s19` = 8: `0xF0EDF8` | `n` = −2, `|n|` = 2, subtract: `0xF0EDF8` |
| 6, Y | `0xF0EDF` = −61729 | `0xF0EDF` = −61729 |

Check: `floor(−123457 / 2) = −61729`.

## 4. Key Python code

All values are `TwoCmplt` objects and all operations are `TwoCmplt` methods (`+`, `>>`, `^`,
`abs`, `slctBts`, `joinBts`, `xtnd`, `getBts`) or CSA primitives from `TwosCmpltLib.py`.
The constructor is used to set widths and signedness.

Using the class:

```python
m = LUTMult(0x80000)                 # builds the table for C = 0.5
Y = m.mult(-123457)                  # mode 'split' (the default)
Y = m.mult(-123457, mode='signed', trace=True)   # prints every step
m.setC(0x40000)                      # new coefficient: rebuilds the table
```

Table (3.2):

```python
def mkLUT(self, C, hw=NOHW):          # odd multiples by 7 adds in 2 levels; evens are shifts
  L = [None]*16
  L[0] = TwoCmplt(0, self.NA, signed=False)
  L[1] = hw.inp(C.xtnd(self.NA), w=self.NB)
  sh = lambda x, n: hw.wire(x << n, x, shift=n)
  L[2], L[4], L[8] = sh(L[1], 1), sh(L[1], 2), sh(L[1], 3)
  C16 = sh(L[1], 4)
  L[3] = hw.cpa(L[2], L[1])
  L[5] = hw.cpa(L[4], L[1])
  L[7] = hw.cpa(L[8], L[1], sub=True)
  L[9] = hw.cpa(L[8], L[1])
  L[15] = hw.cpa(C16, L[1], sub=True)    # 16C - C mod 2**24: exact, since 15C fits
  L[6], L[12], L[10], L[14] = sh(L[3], 1), sh(L[3], 2), sh(L[5], 1), sh(L[7], 1)
  L[11] = hw.cpa(L[8], L[3])
  L[13] = hw.cpa(L[12], L[1])
  hw.table(15, self.NA)
  return L
```

Steps 1–4 (3.3):

```python
acc = self.lut[int(S.slctBts(3, 0))]
for hi, lo in self.NIBS[1:]:                 # (7,4), (11,8), (15,12)
  nib = S.slctBts(hi, lo)
  acc = (acc >> 4) + self.lut[int(nib)]
```

Step 5, split (3.4):

```python
nib = S.slctBts(18, 16)                                         # 0..7
sgn = S.slctBts(19, 19).joinBts(TwoCmplt(0, 3, signed=False))   # s[19]000 = 0 or 8
a = TwoCmplt(int(acc >> 4), self.NA, signed=True)
b = TwoCmplt(int(self.lut[int(nib)]), self.NA, signed=True)
c = TwoCmplt(int(self.lut[int(sgn)]), self.NA, signed=True)
s, cy = csA2S1(a, b, c)                    # a + b - c, carry-save
acc = s + cy
```

Step 5, signed (3.5):

```python
n = S.slctBts(19, 16, signed=True)         # -8..7
m = abs(n).getBts()                        # 4-bit magnitude; -8 wraps to 1000 = 8
s19 = S.slctBts(19, 19, signed=True)       # 0 or -1
inv = s19.xtnd(self.NA)                    # 24 zeros, or 24 ones
a = TwoCmplt(int(acc >> 4), self.NA, signed=True)
b = TwoCmplt(int(self.lut[int(m)]), self.NA, signed=True)
bx = b ^ inv                               # conditional invert
cin = S.slctBts(19, 19).xtnd(self.NA)      # carry-in = s[19]
acc = a + bx + cin
```

Step 6 (3.6):

```python
Y = acc.slctBts(self.NA-1, 4, signed=True)   # bits [23:4]
```

## 5. Comparison with a truncated Modified-Booth Wallace-tree multiplier

The usual alternative is a radix-4 Modified Booth multiplier: S is recoded into 10 digits in
{−2, −1, 0, 1, 2}, giving 10 partial products from {0, ±C, ±2C} (21 bits each, plus a +1
correction for each negative one and sign-extension handling). These are reduced by a
Wallace tree of CSAs (about 11 rows → 2 in 5 levels of 3:2 compressors) and added by one
carry-propagate adder. "Truncated" means the low columns of the partial-product array are
not built at all and a constant (or a data-dependent correction) replaces their expected
carry.

The figures below are approximate, for orientation only.

| | LUT, nibble-serial (this document) | Truncated Booth + Wallace |
|---|---|---|
| partial products | 5 (one per nibble) | 10 (+ correction bits) |
| precomputation | table of C·0…C·15 per coefficient (7 adds; free if C is constant) | none (±C, ±2C are wiring and inverters) |
| storage | 16 × 24 bits (or 7 odd multiples) | none |
| adders, combinational form | 4 serial 24-bit CPAs (+ one CSA row in `split`) | ≈ 5 CSA levels + one ≈ 24-bit CPA |
| latency, combinational | long: 4 CPAs in series | short: 5 full-adder delays + one CPA |
| sequential form | natural: one 16:1 mux, one 24-bit adder, 5 cycles | not natural (the tree is inherently parallel) |
| accuracy | **exact** floor(C·S/2^20) | error of up to about ±1 LSB of Y, depending on how many guard columns are kept and on the compensation |
| changing C every sample | expensive (table rebuild) | free |
| regularity | very regular, every step the same | irregular tree wiring; Booth encoders and sign-extension |
| sign handling | only in step 5 (`split` or `signed`) | in every Booth digit |

**Where the LUT approach is better**

- The result is exact while every intermediate stays 24 bits wide; the truncated Booth array
  trades accuracy for area.
- When C is a coefficient that changes rarely (filter taps, gains, the CORDIC constants of
  this project), the table cost is paid once, and the datapath is small.
- A sequential implementation is very small (one adder, one mux, a 24-bit register), and the
  `signed` top-nibble mode makes all five cycles identical except for the add/subtract control.

**Where Booth + Wallace is better**

- Latency: a tree of CSAs plus one CPA is much faster than four CPAs in series.
- Throughput in one cycle with a new C every cycle: no table to rebuild.
- No storage.

**Middle ground**

- Read all five table entries in parallel (five 16:1 muxes) and reduce the rows with a
  small Wallace tree and one CPA: a radix-16 multiplier with precomputed multiples. Its
  latency is close to Booth/Wallace, but the per-step truncation becomes column truncation,
  which is no longer exact unless the low columns are kept. Modelled and measured in 5.1.
- Keep the accumulator in carry-save form between steps (one CSA row per step, one CPA at the
  end). This shortens each step to one full-adder delay. Modelled and measured in 5.2.

### 5.1 Parallel radix-16 variant: measured error

**Structure** (`radix16_mult.py`, class `LUTMultPar`, method `multPar(S, mode, cut, comp)`):
all five table entries are read at once and placed as rows of the 40-bit product array.

    rows:   LUT[S[3:0]]   << 0
            LUT[S[7:4]]   << 4
            LUT[S[11:8]]  << 8
            LUT[S[15:12]] << 12
    split:  + LUT[S[18:16]] << 16,   − LUT[8·s[19]] << 16        (6 rows)
    signed: ± LUT[|n|] << 16,  n = S[19:16] signed, − when s[19]=1  (5 rows + carry-in)

    every row:  row = row AND (all ones above column cut)      # column truncation
    comp:       add constant K (expected value of the dropped bits, a multiple of 2^cut)
    (s, c) = Wallace tree of 3:2 CSAs; the subtracted row enters csA2S1
    P = s + c;   Y = P[39:20]

The subtracted row is truncated first and then negated exactly (inverted, +1 in the carry
LSB), so its truncation makes the result larger, while the added rows' truncation makes it
smaller.

`K` assumes every dropped bit is 1 with probability ½: a row starting at column `lo`
contributes `(2^min(cut, lo+24) − 2^lo)/2` when `cut > lo`; in `split` the subtracted row
counts with weight −½ (present when s[19] = 1); in `signed` the top row is added or
subtracted about equally often and is taken as 0. `K` is rounded to a multiple of 2^cut,
since the columns below `cut` no longer exist.

**What is measured** (`errStudy()`): 4000 random pairs, C uniform over 0…2^20−1 and S
uniform over −2^19…2^19−1, seed 2 (the exactness check in `main()` uses seed 1).
The error is `e = Y − floor(C·S/2^20)` in LSBs of Y, i.e. against the exact result that the
serial algorithm of section 3 always gives. `PPbits` is an approximate count of the
partial-product bits kept (rows of 24 bits, the `split` subtracted row counted as 24), a
rough proxy for the size of the CSA tree.

| mode | comp | cut | PPbits | mean e | min | max | P(e≠0) |
|---|---|---|---|---|---|---|---|
| split | no | 0 | 144 | 0 | 0 | 0 | 0 |
| split | no | 12 | 120 | −0.004 | −1 | 0 | 0.004 |
| split | no | 16 | 104 | −0.080 | −1 | 0 | 0.080 |
| split | no | 18 | 92 | −0.403 | −1 | 0 | 0.403 |
| split | no | 20 | 80 | −1.643 | −4 | 1 | 0.939 |
| split | yes | 12 | 120 | 0.000 | −1 | 1 | 0.001 |
| split | yes | 16 | 104 | 0.043 | −1 | 1 | 0.045 |
| split | yes | 18 | 92 | 0.098 | −1 | 1 | 0.147 |
| split | yes | 20 | 80 | 0.357 | −2 | 3 | 0.549 |
| signed | no | 0 | 120 | 0 | 0 | 0 | 0 |
| signed | no | 12 | 96 | −0.004 | −1 | 0 | 0.004 |
| signed | no | 16 | 80 | −0.080 | −1 | 0 | 0.080 |
| signed | no | 18 | 70 | −0.338 | −1 | 1 | 0.339 |
| signed | no | 20 | 60 | −1.373 | −4 | 1 | 0.862 |
| signed | yes | 12 | 96 | 0.000 | −1 | 1 | 0.001 |
| signed | yes | 16 | 80 | 0.043 | −1 | 1 | 0.045 |
| signed | yes | 18 | 70 | 0.157 | −1 | 1 | 0.192 |
| signed | yes | 20 | 60 | 0.627 | −2 | 3 | 0.653 |

(The full table, with cut = 8, 14, 17 and 19 as well, is printed by `vy radix16_mult.py`.)

**Observations**

- Exact only when nothing is dropped (`cut` = 0): 120 (`signed`) or 144 (`split`)
  partial-product bits over 40 columns. The serial algorithm of section 3 is exact with
  every intermediate 24 bits wide; that exactness is the main thing the parallel form gives up.
- Without compensation the error is one-sided (Y too small, as expected from dropping
  positive bits) and stays within −1 LSB up to `cut` = 18. Down to `cut` = 12 it is almost
  always zero (0.4 % of samples).
- At `cut` = 16, which keeps the same window as the serial algorithm's 24-bit top row,
  8 % of results are 1 LSB low; the constant reduces that to 4.5 %, with errors of ±1.
- Compensation removes most of the bias but over-corrects at large `cut` (mean +0.36 at
  `cut` = 20 for `split`, +0.63 for `signed`): the ½-probability assumption overestimates
  the dropped value (table entries of 0 occur, and in `signed` the top row's truncation is
  not symmetric), and `K` can only move in steps of 2^cut. A better constant is an open point.
- `signed` has the same error as `split` up to `cut` = 16 with about 20 % fewer
  partial-product bits (one row fewer), and slightly smaller uncompensated error above that.
- Relative to truncated Booth + Wallace (10 rows + corrections): the radix-16 tree has 5–6
  rows, 3–4 CSA levels (4 with the constant row) instead of about 5, and the same kind of truncation error; it needs the
  coefficient table, which Booth does not.

### 5.2 Carry-save-accumulator variant: measured error

**Structure** (`csacc_mult.py`, class `LUTMultCSAcc`, method
`multCSA(S, mode, guard, exact, trace)`): the serial algorithm of section 3, with the
accumulator held as a (sum, carry) pair `(s, c)` of width `W = 24 + g` (`g` guard bits, default 0).
Each step is one CSA row; only the end has a CPA.

    s = LUT[S[3:0]] << g;  c = 0                                  # step 1
    for each nibble S[7:4], S[11:8], S[15:12]:                    # steps 2–4
        k = carry out of s[3:0] + c[3:0]          (exact only, else 0)
        (s, c) = CSA(s >> 4, c >> 4, LUT[nibble] << g)
        c[0] = k                                  # the carry's LSB is always free after a CSA
    k = carry out of s[3:0] + c[3:0]              (exact only, else 0)
    a = s >> 4,  b = c >> 4                       # signed W-bit from here
    split:   (s, c) = CSA(a, b, LUT[S[18:16]] << g);  c[0] = k
             (s, c) = CSA_a+b−c(s, c, LUT[8·s[19]] << g)
             cin = 0
    signed:  s[19] = 0:  (s, c) = CSA(a, b, LUT[|n|] << g);  c[0] = k;  cin = 0
             s[19] = 1:  (s, c) = CSA_a+b−c(a, b, LUT[|n|] << g);  cin = k
                         # here c[0] already holds the +1 of the negation, so k goes
                         # to the final adder's carry-in
    P = s + c + cin                               # the only carry-propagate add, W bits
    Y = P[W−1 : 4+g]

**Where the error comes from.** Shifting `s` and `c` separately gives
`floor(s/16) + floor(c/16)`, which is `floor((s+c)/16)` minus the carry out of
`s[3:0] + c[3:0]` (0 or 1). So each of steps 2–5 can make the accumulator 1 low, at that step's
weight. Later steps divide that loss by 16 per step, so the loss in step 5 matters most.

**Three ways of handling it:**

- **plain** (`guard=0, exact=False`): ignore it. Y is never too high, and at most 1 LSB low.
- **guard bits** (`guard=g`): the accumulator carries `g` extra LSBs (width 24 + g), so each
  lost carry is worth 2^−g of what it was.
- **exact** (`exact=True`): compute the lost carry `k` with a 4-bit carry chain on
  `s[3:0], c[3:0]` and put it back into the free LSB of the next CSA's carry row (or into the
  final CPA's carry-in). Then `(s>>4) + (c>>4) + k = (s+c)>>4` at every step, and the
  result is exact, the same as the serial CPA algorithm. Cost: a 4-bit carry (a few gates),
  computed in parallel with the step's CSA row.

There is no wrap-around problem in steps 1–4: all inputs are non-negative and their sum is
below `16·C·2^g < 2^W`, so the CSA never drops a carry out of the top bit and `s + c` is the
exact value. Step 5 is not followed by a shift, so modular (two's-complement) arithmetic
is enough there.

**What is measured** (`errStudy()`): the same 4000 random pairs (seed 2) as in 5.1; the
exactness check in `main()` uses 2000 other pairs (seed 1) plus the extreme values.
`e = Y − floor(C·S/2^20)` in LSBs of Y.

| mode | guard | exact | width | mean e | min | max | P(e≠0) |
|---|---|---|---|---|---|---|---|
| split | 0 | no | 24 | −0.019 | −1 | 0 | 0.019 |
| split | 1 | no | 25 | −0.009 | −1 | 0 | 0.009 |
| split | 2 | no | 26 | −0.004 | −1 | 0 | 0.004 |
| split | 3 | no | 27 | −0.001 | −1 | 0 | 0.001 |
| split | 4 | no | 28 | −0.001 | −1 | 0 | 0.001 |
| split | 0 | yes | 24 | 0 | 0 | 0 | 0 |
| signed | 0–4 | no | 24–28 | same as split | | | |
| signed | 0 | yes | 24 | 0 | 0 | 0 | 0 |

**Observations**

- Even the plain version is much more accurate than the parallel radix-16 variant at a
  similar width: 1.9 % of results 1 LSB low, against 8 % for radix-16 at `cut` = 16
  (5.1). The lost carries happen at most once per step, and the early ones are divided by
  16 per later step, whereas column truncation drops whole low parts of every row at once.
- Each guard bit roughly halves the error rate. One more bit of accumulator (25 bits)
  gives 0.9 %.
- The exact version costs only a 4-bit carry per step, keeps all widths at 24 bits, and gives
  the same result as the serial CPA algorithm: in this comparison it is the best of the
  three variants when an exact result is wanted.
- `split` and `signed` have identical error here. The difference is structure: `split` needs
  two CSA rows in step 5 (four operands), `signed` one.
- **Delay**, approximately: one full-adder delay per step (the 4-bit carry for `exact` runs
  in parallel) plus one 24-bit CPA at the end, against four 24-bit CPAs in series for the
  serial CPA algorithm and about 5 CSA levels plus a CPA for truncated Booth + Wallace.
  As a sequential circuit (one step per clock), the clock period is set by one CSA row
  instead of a 24-bit CPA, and the CPA is needed only once per product.

**Summary of all variants measured (5.1–5.3)** (random C and S, LSBs of Y)

| variant | exact? | P(e≠0) | adders on the critical path |
|---|---|---|---|
| serial, CPA accumulator (section 3) | yes | 0 | 4 × 24-bit CPA |
| serial, carry-save accumulator, exact (5.2) | yes | 0 | 5 CSA rows (6 for `split`) + 1 CPA |
| serial, carry-save accumulator, plain (5.2) | no | 1.9 % | 5 CSA rows (6 for `split`) + 1 CPA |
| parallel radix-16, `cut` = 16, no correction (5.1) | no | 8 % | 3–4 CSA levels + 1 CPA |
| parallel radix-16, `cut` = 0 (5.1) | yes | 0 | 3–4 CSA levels + 1 CPA (40-bit) |
| truncated Booth + Wallace, `cut` = 16, no correction (5.3) | no | 15 % | 5 CSA levels + 1 CPA |
| truncated Booth + Wallace, `cut` = 16, constant correction (5.3) | no | 5 % | 5 CSA levels + 1 CPA |
| Booth + Wallace, `cut` = 0 (5.3) | yes | 0 | 5 CSA levels + 1 CPA (40-bit) |

### 5.3 Truncated Modified Booth + Wallace tree: measured error

**Structure** (`booth_mult.py`, class `BoothMult`, method `mult(S, cut, comp, trace)`):
radix-4 Booth recoding of the signed multiplier S, C as the multiplicand.

    s[−1] = 0
    for i = 0 … 9:                                     # 10 Booth digits
        d_i   = −2·s[2i+1] + s[2i] + s[2i−1]           # ∈ {−2, −1, 0, 1, 2}
        neg_i = s[2i+1] AND NOT (s[2i] AND s[2i−1])    # d_i < 0 (pattern 111 gives +0, not −0)
        M_i   = 0, C or 2C  (2C = C << 1)
        row_i = (M_i XOR {40{neg_i}}) << 2i            # one's complement when negative
    negrow = Σ neg_i · 2^(2i)                          # the +1s of the two's complements
    rows   = row_0 … row_9, negrow  (each AND-ed with "columns ≥ cut")
    comp:  + K                                         # constant correction, multiple of 2^cut
    (s, c) = Wallace tree of 3:2 CSAs                  # 11 rows → 2 in 5 levels (12 rows with K)
    P = s + c;   Y = P[39:20]

The 10 digits cover the 20-bit signed S exactly (the last digit reads s[19], s[18], s[17],
with s[19] at weight −2). In the model the rows are sign-extended to 40 bits; hardware would
use the usual sign-extension constants instead, which changes only the high columns and so
not the truncation error. The +1 bits are collected in one extra row (they never share a
column), as is usual.

The truncation drops the low bits of the rows *as they enter the tree*, i.e. of the one's
complement for negative digits, plus any +1 bits below `cut`: this is the standard truncated
Booth multiplier. `K` assumes each dropped row bit and each dropped +1 bit is 1 with
probability 3/8 (a digit is non-zero with probability 3/4, and then a bit is 1 about half the
time; a digit is negative with probability 3/8), and is rounded to a multiple of 2^cut.

**What is measured** (`errStudy()`): the same 4000 random pairs (seed 2) as in 5.1 and 5.2;
the exactness check at `cut` = 0 uses 2000 other pairs (seed 1) and the extreme values.
`PPbits`: approximate number of partial-product bits kept (10 rows of 22 bits from column 2i,
plus the +1 bits), the same kind of count as in 5.1.

| comp | cut | PPbits | mean e | min | max | P(e≠0) |
|---|---|---|---|---|---|---|
| no | 0 | 230 | 0 | 0 | 0 | 0 |
| no | 12 | 182 | −0.007 | −1 | 0 | 0.007 |
| no | 14 | 167 | −0.032 | −1 | 0 | 0.032 |
| no | 16 | 150 | −0.147 | −1 | 0 | 0.147 |
| no | 18 | 131 | −0.716 | −2 | 0 | 0.706 |
| no | 20 | 110 | −3.236 | −7 | 0 | 0.999 |
| yes | 12 | 182 | −0.001 | −1 | 1 | 0.004 |
| yes | 14 | 167 | 0.011 | −1 | 1 | 0.014 |
| yes | 16 | 150 | 0.033 | −1 | 1 | 0.051 |
| yes | 18 | 131 | 0.035 | −1 | 1 | 0.181 |
| yes | 20 | 110 | 0.764 | −3 | 4 | 0.720 |

(`vy booth_mult.py` prints the full table, with cut = 8, 17 and 19 as well.)

**Comparison with the LUT variants** (same pairs, P(e≠0), LSBs of Y)

| cut | Booth, no comp | Booth, comp | radix-16 `signed`, no comp | radix-16 `signed`, comp |
|---|---|---|---|---|
| 12 | 0.7 % | 0.4 % | 0.4 % | 0.1 % |
| 14 | 3.2 % | 1.4 % | 1.7 % | 1.3 % |
| 16 | 14.7 % | 5.1 % | 8.0 % | 4.5 % |
| 18 | 70.6 % | 18.1 % | 33.9 % | 19.2 % |
| 20 | 99.9 % | 72.0 % | 86.2 % | 65.3 % |
| PPbits at cut 16 | 150 | 150 | 80 | 80 |

and the serial LUT variants of 5.2 at 24 bits: 1.9 % (plain carry-save), 0 (exact carry-save,
and the CPA version of section 3).

**Observations**

- At the same `cut`, truncated Booth has about twice the uncompensated error of the
  radix-16 LUT variant: it has 10 rows instead of 5, so twice as many rows lose their low
  bits, plus the dropped +1 bits. Its maximum error grows to −7 LSB at `cut` = 20.
- The constant correction works better for Booth than for radix-16 at `cut` = 16–18 (mean
  error 0.03 against 0.04–0.16), because the 3/8 bit probability is closer to the truth for
  Booth rows than the ½ used for the LUT rows. With correction the two are close
  (5.1 % against 4.5 % at `cut` = 16).
- For the same error, Booth needs about twice the partial-product bits of radix-16 (150
  against 80 at `cut` = 16), but has no coefficient table; the radix-16 rows need five 16:1
  muxes of 24 bits and a table that must be rebuilt whenever C changes.
- None of the truncated parallel multipliers reaches the serial LUT variants: the plain
  carry-save accumulator (1.9 % with 24-bit rows) beats Booth with correction at `cut` = 16,
  and the exact carry-save and CPA variants have no error at all. What the parallel forms
  give in return is latency: one tree (5 CSA levels for Booth, 3–4 for radix-16) and one CPA,
  against 5–6 CSA rows in series (carry-save) or four 24-bit CPAs (section 3).
- Error metric caveat: errors are measured against the truncated exact product
  floor(C·S/2^20), not against the real value C·S/2^20; a rounding comparison could rank
  the corrected variants differently.

## 6. Cost evaluation from high-level blocks

### 6.1 Purpose

Sections 3–5 measure each design's **error** bit-accurately. This section adds an approximate
**delay** and **area** for every design, computed from a small set of high-level blocks
(full adder, carry-propagate adder, 16:1 mux, register, ...). Each block has a delay and an
area that are meant to come from real hardware in a given technology. A design is described
once as a structure of blocks, and its cost is recomputed in a fraction of a second whenever
a block metric or the structure changes.

The aim, to be reached later, is to evaluate many alternatives (designs, widths, truncation
points, technologies) quickly enough that an optimization algorithm can search among them,
with error from the bit-accurate models and cost from this evaluation.

### 6.2 The process

1. **List the high-level blocks** the designs use (6.3), with a delay and an area model for
   each, in `cost_metrics.yaml`.
2. **Describe each design** as phases, stages and blocks (6.4), in `cost_designs.yaml`,
   together with its error rate from the error studies of section 5.
3. **Compute** latency, clock period (clocked designs), area, area × latency, the table-build
   cost, and the same figures relative to a baseline design (6.5): `vy cost_eval.py`.
4. **Read the report** (`out/cost_report.md`, also printed), together with the error rates.
5. **Change** metrics or designs and repeat from step 3 (6.7).

### 6.3 Block metrics

Every block has a delay and an area that may depend on its width `w` in bits:

    delay(w) = d0 + d_bit·w + d_log·ceil(log2 w)
    area(w)  = a0 + a_bit·w + a_nlog·w·ceil(log2 w)

which covers fixed-size blocks (`a0`, `d0`), per-bit blocks (`a_bit`), ripple adders (`d_bit`)
and parallel-prefix adders (`d_log`, `a_nlog`). The current values (`cost_metrics.yaml`) are
**placeholders**, normalized to one full adder (FA delay = 1, FA area = 1):

| block | what it is | delay | area |
|---|---|---|---|
| `fa` | one carry-save adder bit (3:2 compressor) | 1 | 1 per bit |
| `cpa` | carry-propagate adder, parallel prefix | 1 + 0.7·log2 w | 1.5 per bit + 0.15·w·log2 w |
| `mux16` | 16:1 mux, one table read | 1.5 | 3.75 per bit |
| `tbl` | coefficient-table storage | – | 0.8 per bit (registers) |
| `reg` | register | 0.8 (clock-to-q + setup) | 0.8 per bit |
| `xor` | conditional inverter | 0.3 | 0.25 per bit |
| `and` | AND gate | 0.2 | 0.15 per bit |
| `booth_enc` | radix-4 Booth digit encoder | 0.5 | 0.8 each |
| `booth_sel` | Booth selector 0 / ±C / ±2C | 0.6 | 0.6 per bit |
| `carry4` | carry out of a 4-bit add (5.2, exact) | 0.8 | 1.2 each |
| `neg4` | 4-bit index negation (3.5, signed) | 1.0 | 1.0 each |
| `ctrl` | sequencer of a clocked design | – | 4 |

### 6.3.1 Booth encoder and selector: function and an initial gate estimate

The blocks `booth_enc` and `booth_sel` of 5.3 (`booth_mult.py`, `BoothMult.digits()` and
`rows()`). The gate counts are a first estimate from the logic equations, in 2-input static
CMOS gates, not from a schematic or synthesis; the transistor counts are typical values used
only to compare with the FA (a mirror full adder, about 28 transistors).

**Encoder (`booth_enc`), one per digit, 10 for a 20-bit S.** Inputs: the three overlapping bits
`b2 b1 b0 = s[2i+1] s[2i] s[2i−1]` (`s[−1] = 0`). Outputs: three select signals for the row,
`d_i = −2·b2 + b1 + b0`.

| b2 b1 b0 | d_i | one | two | neg |
|---|---|---|---|---|
| 000 | 0 | 0 | 0 | 0 |
| 001 | +1 | 1 | 0 | 0 |
| 010 | +1 | 1 | 0 | 0 |
| 011 | +2 | 0 | 1 | 0 |
| 100 | −2 | 0 | 1 | 1 |
| 101 | −1 | 1 | 0 | 1 |
| 110 | −1 | 1 | 0 | 1 |
| 111 | 0 | 0 | 0 | 0 |

    one = b1 XOR b0                      # |d| = 1: select C
    two = (b2 XOR b1) AND NOT one        # |d| = 2: select 2C
    neg = b2 AND NOT (b1 AND b0)         # d < 0 (111 gives +0, not −0, as in the model)

Gates per digit: 2 XOR2, 1 NOR2 (or AND2 with an inverted input), 1 NAND2, 1 AND2: about
5 gates, about 36 transistors. Each output drives the 22 selector bits of its row, so each
needs a buffer (3 buffers, about 12–18 transistors more). Digit 0 has `b0 = 0`, so it reduces
to `one = b1`, `two = b2 AND NOT b1`, `neg = b2`: one gate plus the buffers.
**Estimate:** about 1.7–2 FA areas per digit (placeholder 0.8). Delay XOR2 → AND2 → buffer
(fan-out 22): about 3 gate delays, about 1 FA delay (placeholder 0.5).

**Selector (`booth_sel`), one per partial-product bit.** Bit j of row i is

    pp_j = ((one AND C[j]) OR (two AND C[j−1])) XOR neg      # 0, C or 2C, inverted when negative

i.e. one AOI22 (or AO22) and one XNOR2 (or XOR2): 2 gates, about 18 transistors. The +1 of a
negative row is `neg_i` itself, a wire into the `negrow` row (no gate). Rows are 22 bits (2C
has 21 bits, plus a sign bit). The usual sign-extension method adds per row one inverter on the
sign bit and a constant row of 1s (wiring, TI_HI): about 1 gate per row.
**Estimate:** about 0.65 FA area per bit (placeholder 0.6). Delay AOI22 → XNOR2: 2 gate delays,
about 0.6–0.7 FA delay (placeholder 0.6).

**Totals for the 20-bit multiplier of 5.3:**

| | encoders | selector bits | gates (2-input equivalent) |
|---|---|---|---|
| `cut` = 0 | 10 (≈ 46 gates + 30 buffers) | 220 (10 rows × 22) | ≈ 516 |
| `cut` = 16 | 10 (same) | ≈ 140 (150 PPbits less the 10 `neg` bits) | ≈ 356 |

Plus about 10 gates for sign extension (one per row) in both cases.

Partial-product generation (encoder + selector) is then about 1.6–1.7 FA delays on the
critical path, against 1.5 for one `mux16` table read. The encoder estimate is about twice the
placeholder, mainly because of the buffers for its fan-out; it would raise the Booth area of
6.6 by about 10 FA areas (10 encoders × about 1 FA), which does not change the ranking there.
These values replace nothing in `cost_metrics.yaml` yet; they are a check on its placeholders
until the blocks are synthesized (6.8, next step 1).

### 6.4 Describing a design

A design (an entry of `designs:` in `cost_designs.yaml`) is a list of **phases**. A phase is
hardware that runs `cycles` times:

- `stages`: the critical path, in order. A stage is a list of blocks that work in parallel.
- `extra`: blocks off the critical path (they count for area only), e.g. the table storage,
  the lost-carry logic running beside a CSA row, the index negation computed while earlier
  steps run.

A block entry is `{blk: <block>, w: <bits>, n: <instances>, d: <times on the critical path>}`
(`n` and `d` default to 1). Example, the exact carry-save accumulator with signed top nibble:

```yaml
  - name: csacc_exact_signed
    source: csacc_mult.py, mode signed, exact True
    err: 0
    clocked: false
    setup: *lut_setup                                # table build, once per C
    phases:
      - cycles: 1
        stages:
          - [{blk: mux16, w: 24, n: 5}]              # 5 table reads in parallel
          - [{blk: fa, w: 24, n: 4, d: 4}]           # steps 2-5: one CSA row each
          - [{blk: cpa, w: 24}]                      # the one carry-propagate add
        extra:
          - {blk: carry4, n: 4}                      # lost carries, beside each CSA row
          - {blk: neg4}
          - {blk: xor, w: 24}
          - {blk: tbl, w: 24, n: 15}
```

Conventions used for the current designs:

- LUT entries and accumulators are 24 bits; the table holds 15 entries (entry 0 is 0).
- The table build (`setup`) is 7 adders of 24 bits in 2 levels (the odd multiples
  `3C, 5C, …, 15C`, each one add or subtract from shifted multiples). It is reported
  separately, since it runs only when C changes, and its area is left out of the total unless
  `include_setup_area: true`.
- **CSA trees:** each full adder turns 3 bits into 2, so a tree reducing `PPbits` bits to two
  rows of `W` output columns needs about `PPbits − 2·W` full adders; its levels are counted
  from the row numbers (e.g. 12 → 8 → 6 → 4 → 3 → 2: 5 levels). The entry is
  `{blk: fa, w: <FAs>, d: <levels>}`. The `PPbits` of the truncated designs are those of
  sections 5.1 and 5.3.
- Truncated parallel designs use a CPA as wide as the kept columns (`40 − cut`).
- Clocked designs (`_seq`) reuse one step's hardware for all five steps; the final CPA of
  `csacc_exact_signed_seq` is given two clock cycles (`multicycle: true`), so that it does not
  set the clock period.

Designs currently described: `csa_wallace`, `csa_linear` (bit-level arrays, `csa_mult.py`);
`lut_cpa_split`, `lut_cpa_signed`, `lut_cpa_signed_seq` (section 3); `csacc_plain_signed`,
`csacc_exact_signed`, `csacc_exact_split`, `csacc_exact_signed_seq` (5.2);
`radix16_signed_cut16_comp`, `radix16_signed_cut0`, `radix16_split_cut16_comp` (5.1);
`booth_cut16_comp`, `booth_cut16`, `booth_cut0` (5.3).

### 6.5 How delay and area are computed

    for each phase p:
        delay_p = Σ over stages ( max over the stage's blocks of d·delay(w) )
        area_p  = Σ over stages and extra of n·area(w)
    area = Σ_p area_p                     (+ setup area if include_setup_area)
    combinational:  latency = Σ_p delay_p
    clocked:        period  = max_p ( delay_p / cycles_p if multicycle else delay_p ) + delay(reg)
                    latency = (Σ_p cycles_p) · period
    figure of merit: area × latency  (lower is better); also each figure / the baseline's

For a non-pipelined design the throughput is 1 / latency; pipelining is not modelled yet.

### 6.6 Results with the placeholder metrics

From `vy cost_eval.py` (`out/cost_report.md`); baseline `booth_cut16_comp`; delays in FA
delays, areas in FA areas; err from section 5.

| design | err | latency | period | area | area × latency | rel. A×L |
|---|---|---|---|---|---|---|
| csa_wallace | 0 | 12.4 | – | 476 | 5902 | 2.18 |
| csa_linear | 0 | 23.4 | – | 476 | 11138 | 4.10 |
| lut_cpa_split | 0 | 20.5 | – | 982 | 20123 | 7.42 |
| lut_cpa_signed | 0 | 19.5 | – | 961 | 18740 | 6.91 |
| lut_cpa_signed_seq | 0 | 35.5 | 7.1 | 462 | 16408 | 6.05 |
| csacc_plain_signed | 1.9 % | 10.0 | – | 895 | 8950 | 3.30 |
| csacc_exact_signed | 0 | 10.0 | – | 900 | 8998 | 3.32 |
| csacc_exact_split | 0 | 11.0 | – | 920 | 10124 | 3.73 |
| csacc_exact_signed_seq | 0 | 25.2 | 3.6 | 523 | 13170 | 4.85 |
| radix16_signed_cut16_comp | 4.5 % | 9.3 | – | 683 | 6352 | 2.34 |
| radix16_signed_cut0 | 0 | 10.0 | – | 881 | 8810 | 3.25 |
| radix16_split_cut16_comp | 4.5 % | 10.0 | – | 704 | 7036 | 2.59 |
| booth_cut16_comp | 5.1 % | 10.6 | – | 256 | 2714 | 1.00 |
| booth_cut16 | 14.7 % | 10.6 | – | 254 | 2692 | 0.99 |
| booth_cut0 | 0 | 11.3 | – | 392 | 4430 | 1.63 |

The table-build cost of every LUT design is 9.0 (delay) and 378 (area), not included above.

**Reading the placeholder results** (they change with the metrics):

- With registers as table storage, the LUT designs are dominated by the table and its reads:
  15 × 24 storage bits (288) and five 24-bit 16:1 muxes (450) outweigh the whole Booth
  multiplier (256). Booth is the cheapest design by area and by area × latency.
- Among the exact designs, Booth without truncation (`booth_cut0`) has the lowest
  area × latency (4430), then the bit-level Wallace array (5902). The exact carry-save
  accumulator (8998) and the untruncated radix-16 design (8810) are the fastest exact designs
  (10.0 each, against 11.3 for `booth_cut0`), but pay for the table.
- The carry-save accumulator halves the latency of the CPA version (10.0 against 19.5) for
  less area, so the section 3 CPA chain is not competitive in a combinational design.
- The `exact` carry recovery costs 4.8 area units (0.5 %) over `plain` and removes the 1.9 %
  error.
- The clocked designs cut the area of their combinational versions by 40–50 % but raise the
  latency 1.8–2.5 times, so their area × latency is worse. They pay off only where one product per
  several clocks is enough.

**Sensitivity example: a ROM instead of registers.** When C is a fixed coefficient the table
can be a ROM or hard-wired constants. Changing only `tbl: a_bit` from 0.8 to 0.1 (one line)
and rerunning gives relative area × latency 1.48 for `radix16_signed_cut16_comp`, 2.39 for
`csacc_exact_signed`, 2.51 for `csacc_exact_signed_seq` and 2.75 for `lut_cpa_signed_seq`
(against 2.34, 3.32, 4.85, 6.05). Booth is still cheapest with these numbers. With a fixed
C, the table muxes themselves would also shrink (each becomes logic of constants), which is
the next metric to look at.

### 6.7 Changing metrics and designs

- **A metric:** edit its coefficients in `cost_metrics.yaml` (or a copy) and rerun:
  `vy cost_eval.py -m my_metrics.yaml -o out/my_report.md`.
- **The baseline or the setup-area option:** `options:` in `cost_metrics.yaml`.
- **A design:** add or edit an entry in `cost_designs.yaml`; the YAML anchor `*lut_setup`
  shares the table build between the LUT designs.
- **The report's wording:** `cost_report.yaml` (`string.Template` fields such as `$name`).
- **From a script or an optimizer:** `evaluate(metrics, designs)` in `cost_eval.py` takes the
  two loaded YAML dictionaries and returns one dictionary per design (latency, period, area,
  area × latency, setup cost, relative figures), so many variants can be generated in memory
  and evaluated without writing files.

### 6.8 Decisions to approve, limitations, next steps

**Decisions for the designer** (current choices in brackets):

- the block list and the delay/area model of each block [6.3, placeholder values];
- the figure of merit [area × latency; error reported beside it, not combined];
- whether the table storage and its build count towards the area [storage yes, build no];
- the conventions for widths and tree sizes [6.4];
- the baseline for relative figures [`booth_cut16_comp`].

**Limitations of the current model**

- Block counts in `cost_designs.yaml` are written by hand; section 6.9 generates them from
  the models instead, and the hand-written file is kept as a cross-check.
- CSA tree sizes use `PPbits − 2·W` and tree levels from row counts; sign-extension constants,
  half adders and wiring are not counted.
- Delay is a sum of block delays along one path; it ignores wire load and the overlap of a
  CPA's carry chain with late-arriving tree outputs (which favours the trees in practice).
- No pipelining, power or leakage; the error rates are copied from the error studies, not
  recomputed.

**Next steps towards fast exploration**

1. Replace the placeholder metrics with technology data (synthesis of each block at a few
   widths, fitted to the delay/area formulas).
2. Validate the model on one or two designs by synthesizing them whole and comparing with
   the predicted delay and area, before trusting it on the rest.
3. ~~Generate design descriptions from the bit-accurate models~~: done in 6.9. Next:
   compute the error rate in the same run instead of copying it into `cost_gen.yaml`.
4. Combine error and cost in a figure of merit chosen by the designer, and run a search
   (exhaustive over the small parameter space first, then an optimizer).

### 6.9 Design descriptions generated from the models

**What it does.** `vy cost_gen.py` runs every design listed in `cost_gen.yaml` once through
its bit-accurate model with a hardware recorder, writes the recorded block graphs to
`out/cost_designs_auto.yaml`, and evaluates them with the metrics of `cost_metrics.yaml` into
`out/cost_report_auto.md` (also printed). A structural change in a model, or a new parameter
value in `cost_gen.yaml`, is then reflected in the cost without writing any block counts by
hand. The models' arithmetic is unchanged: all self-tests and error studies give the same
results as before.

**How the models record their hardware** (`lib/hwrec.py`). Every hardware operation in a
model goes through an `hw` object passed as an optional argument (`mult(..., hw=)`,
`multCSA(..., hw=)`, `multPar(..., hw=)`, `csaMult(..., hw=)`, `setC(C, hw)`):

| call | hardware | recorded as |
|---|---|---|
| `hw.mux16(entry, idx, span)` | table read | `mux16`, width = bits read |
| `hw.csa(csA3 / csA2S1, a, b, c)` | one CSA row | `fa` (columns with 3 inputs) and `ha` (2 inputs) |
| `hw.cpa(a, b, cin, sub)` | carry-propagate add / subtract | `cpa` over the input columns (+ `xor` when subtracting) |
| `hw.and_(x, gate)`, `hw.xor(x, mask)` | gated row, conditional inverter | `and`, `xor`, width = row bits |
| `hw.carry4(s, c)` | lost-carry recovery (5.2) | `carry4` |
| `hw.neg4(m, n)` | index magnitude (3.5) | `neg4` |
| `hw.booth_enc(d)`, `hw.booth_sel(row, enc, lo, w)` | Booth encoder / selector | `booth_enc`, `booth_sel` |
| `hw.table(n, w)` | table storage | `tbl` (area only) |
| `hw.wire(y, src, shift, keep)`, `hw.orbit(c, k)`, `hw.join(...)` | shifts, truncation, re-typing, a bit into a free LSB | no cost |
| `hw.inp(x, w, lo)`, `hw.const(x)` | inputs, constants | no cost |
| `hw.step(name)`, `hw.setup(on)` | start of a step (clock cycle); table build on/off | step label of the following blocks |

The default `hw` (`Hw`) only computes the value, so the models run as fast as before.
`HwRecord` computes the same value and also records a node per block: `{id, blk, w, ins,
ow, step}` (`ins`: the nodes producing its inputs; `ow`: its output bits).

**Widths without looking at the data.** Each recorded value carries a *column span*: a bit
mask of the columns that can be non-zero. Spans are set where a value enters (table read:
24 bits; Booth row: 22 bits at column 2i; input C: 20 bits; constant: its set bits) and moved
by shifts and truncations (`wire`). A CSA row counts full adders in the columns where all
three input spans overlap and half adders where two do; its sum and carry spans follow. A CPA
is as wide as its inputs' spans. So the counts are structural: they do not depend on C or S,
which are only needed to run the model (an exact design's result is checked while recording).

**Hardware conventions built into the recording**

- An inverted row (subtraction, negative Booth digit, signed top nibble) is recorded with its
  own span only; the ones that the model's full-width inversion puts outside the span, and
  the sign-extension constants, are assumed merged into one constant row and not counted. The
  +1 that completes a negation is placed at the lowest column of the inverted row (as in
  hardware), not at column 0 where the model's arithmetic puts it.
- Table entries are read only as far as they are used: the truncated radix-16 rows read the
  entry bits above `cut` (`mux16(..., span)`).
- The table build is recorded separately (`setup_graph`); the table storage is part of the
  design. The table build in `mkLUT` was changed to the 7-adder, 2-level scheme of 3.2 (the
  values are the same, checked by an assert), so that the recording matches the hardware.
- To make the structure independent of the data, the signed-top-nibble paths always use
  the conditional inverter and put s[19] into a free carry LSB (`radix16_mult.py`,
  `csacc_mult.py`), instead of choosing between an add and a subtract by the value of s[19].

**How a recorded graph is evaluated** (`cost_eval.py`, `graphCost()`): the arrival time of each
node is the latest arrival of its inputs plus its block delay; the latency is the latest
arrival; the area is the sum of node areas. For a clocked design (`clocked: true` in
`cost_gen.yaml`), inputs from another step arrive at 0 (from a register); each step takes one
clock (or the cycles given in `multicycle`); the period is the slowest step plus the register
delay; the hardware is shared between steps (per block type, the area of the step that needs
most); and registers are counted from the values that cross a step boundary (the widest
boundary). The critical path is listed for each design. Because the timing is computed at
evaluation time, a change of metrics needs only `vy cost_eval.py -d out/cost_designs_auto.yaml`
or `vy cost_gen.py -m other_metrics.yaml`, without rerunning the models.

**Hand-written (6.4) against generated, same metrics**

| design | latency hand | latency auto | area hand | area auto | A×L hand | A×L auto |
|---|---|---|---|---|---|---|
| csa_wallace | 12.4 | 12.4 | 476 | 527 | 5902 | 6529 |
| csa_linear | 23.4 | 23.4 | 476 | 504 | 11138 | 11796 |
| lut_cpa_split | 20.5 | 20.5 | 982 | 980 | 20122 | 20082 |
| lut_cpa_signed | 19.5 | 19.5 | 961 | 961 | 18739 | 18740 |
| lut_cpa_signed_seq | 35.5 | 35.5 | 462 | 465 | 16408 | 16522 |
| lut_cpa_split_seq | – | 39.0 | – | 481 | – | 18751 |
| csacc_plain_signed | 10.0 | 9.6 | 895 | 865 | 8950 | 8299 |
| csacc_guard2_signed | – | 9.6 | – | 872 | – | 8371 |
| csacc_exact_signed | 10.0 | 9.8 | 900 | 869 | 8998 | 8519 |
| csacc_exact_split | 11.0 | 10.8 | 920 | 888 | 10124 | 9595 |
| csacc_exact_signed_seq | 25.2 | 25.2 | 523 | 510 | 13169 | 12862 |
| radix16_signed_cut16_comp | 9.3 | 10.0 | 683 | 702 | 6351 | 7020 |
| radix16_signed_cut0 | 10.0 | 9.7 | 881 | 907 | 8810 | 8793 |
| radix16_split_cut16_comp | 10.0 | 10.0 | 704 | 722 | 7036 | 7221 |
| booth_cut16_comp | 10.6 | 10.6 | 256 | 325 | 2713 | 3440 |
| booth_cut16 | 10.6 | 10.6 | 254 | 322 | 2692 | 3413 |
| booth_cut0 | 11.3 | 11.3 | 392 | 431 | 4429 | 4870 |

(`lut_cpa_split_seq` and `csacc_guard2_signed` exist only as generated designs: adding a
design is one line in `cost_gen.yaml`.)

**What the comparison shows**

- Latencies agree except where the hand count was wrong or simplified:
  `radix16_signed_cut16_comp` has 4 tree levels, not 3 (the correction row makes 6 rows),
  and the carry-save accumulators start with a half-adder row (step 2 adds only two
  operands, the carry being 0), which is faster than a full-adder row.
- Areas agree within about 10 %, except Booth (+27 %): the hand count `PPbits − 2·W` left out
  the half adders, which a Booth tree has many of. The generated figures are the better
  estimate; the ranking does not change (Booth is still the cheapest).
- The generated paths are listed in the report, e.g. `csacc_exact_signed`:
  `mux16(24) -> carry4(1) -> fa(17) -> fa(17) -> fa(17) -> cpa(24)`, showing that the
  lost-carry logic is on the critical path in step 2 with these metrics.

**Limitations**

- The recording covers what the models compute. Control (step sequencing, operand
  multiplexing between steps of a clocked design) is approximated by the `ctrl` block, and
  wiring, fan-out and the merged constant row are not counted.
- The error rates in `cost_gen.yaml` are still copied from the error studies.
- A model operation that bypasses `hw` is invisible to the recording; every hardware
  operation in the five models goes through it, but new code must do the same.

## 7. Open points

- Quantify the comparison in section 5 beyond error: gate counts and delays (Booth encoders
  and selectors, table muxes, CSA rows, CPAs), e.g. from synthesis.
- Try a data-dependent (variable) correction for the truncated Booth multiplier (5.3), the
  usual next step after a constant correction, and compare it with the exact LUT variants.
- Improve the compensation constant of the radix-16 variant (5.1): exact expected value
  instead of the 1/2-probability approximation, or a data-dependent correction.
- Decide whether the signed second table (section 3.5, equivalent forms) is worth its storage.
- Improve the hardware multiplier `KM_COEFF_MULT4`: deferred plan in section 8.2 (not started).

## 8. Hardware realization `KM_COEFF_MULT4` and deferred improvements

### 8.1 What the schematic computes (fixed 2026-11-26)

`km_lib/sch/KM_COEFF_MULT4.sch` (std28_lib) is the parallel radix-16 multiplier of section 5.1,
mode `split`, column cut 16, no compensation. With `D[k] = k·C` (24-bit, from `KM_COEFF_GEN*`)
and SIG signed 20-bit:

    V[j] = D[ SIG[4j+3:4j] ] >> (16 − 4j),  j = 0…3     (KM_COEFF_MUX2, zero-filled)
    V[4] = D[ SIG[18:16] ]
    (S2, C2) = CSADDR2(CSADDR1(CSADDR0(V4, V3, V2), V1), V0)   # linear chain, 3 levels
    (S, C)   = CSA24_A2S1E(S2, C2, D[8]) = S2 + C2 − SIG[19]·8C  # CSA8S_A2S1EM1: NAND(C, ENBL), CRY[0] = 1
    O = CLA24(S, C),  O ≈ floor(C·SIG / 2^16);   Y = O[23:4]

The fix of 2026-11-26: the old design one's-complemented SIG (`KM_CMPL20`) without ever negating
the product, fed `D[1]` shifted one bit (`C[i+1]` into slice bit i) as the third input of
`CSA24_A2S1E`, and tied `CRY[0]` low although each `CSA8S_A2S1EM1` input is `~(ENBL·C) = −ENBL·C − 1`.
Now `CMPL0` is gone, the third input is `D[8][23:0]` on `C[7:0]`, `C[15:8]`, `C[23:16]`, and
`CRY[0]` is TI_HI. `km_coeff_mult4.py` (`fixed=True`) matches a fresh xschem netlist simulated
in iverilog with `verilogParse/ver_lib` on 507 vectors, and equals `LUTMultPar.multPar(S,
'split', 16)` on 20 000 random cases. Error: O −3…0 LSB; Y −1…0 LSB, P(e≠0) = 0.081
(section 5.1, `split`, no comp, cut 16).

### 8.2 Deferred improvement plan (not started)

Recorded 2026-11-26, to be taken up later; this is phase 1 (how the improvement plan is made);
phase 2, the plan itself, is written when it is picked up. Also in
`~/.claude/plans/this-plan-is-way-snuggly-treehouse-of-5d511519-ae9a-49e6-b4ea-884f74ecb77f.md`.

- **Field practice:** partial-product rows → Wallace/Dadda 3:2 tree (6 rows need 3 levels; the
  schematic's linear chain takes 4) → one CPA; CSAs only over columns that can be non-zero;
  constant correction of the truncation (Schulte & Swartzlander), data-dependent correction
  (King & Swartzlander) next; speed by static critical path from `TECH_DIG.inc` cell delays,
  area by cell count, error against floor(C·SIG/2^20) as in section 5.
- **Measure first:** the critical path (decode → 16:1 mux → 4 CSA levels → CLA24) and each
  stage's share, checked against a timed iverilog run; which `TECH_DIG.inc` delays are real
  (`AB_AC_BC` is "not based on simulation"); cell counts; D-bus fan-out (each D[k] bit drives
  5 muxes).
- **Candidates:**
  (a) Wallace rewiring: 4 → 3 CSA levels, error unchanged;
  (b) CSAs trimmed to non-zero columns (V0 8 bits, V1 12, V2 16, V3 20; 8C has 3 zero LSBs);
  (c) compensation constant wired into V0's always-zero high bits (TI_LO → TI_HI), no extra row;
  (d) a better constant (section 7);
  (e) cut 12 (28-bit rows, P(e≠0) ≈ 0.004);
  (f) mode `signed` (area only; 5 rows also need 3 levels);
  (g) faster decoder, mux or CPA, if they dominate the path.
- **Decisions for the designer:** figure of merit (delay, area, accuracy; CORDIC throughput?);
  accuracy target (one-sided −1 at 8 %, bias-free ±1, or exact); whether `KM_COEFF_GEN*` / the
  D interface may change; test procedure (model = fresh netlist simulation bit for bit, 507
  vectors + corners; 20 000-case error study; delay by one fixed method); success criterion.
- **Checking the plan:** candidate models reproduce section 5.1 via `LUTMultPar`; the static
  delay estimate agrees with a timed simulation of the current netlist before candidates are
  ranked; each candidate is compared with "(a) only" and "no change", with its count of
  schematic edits.
