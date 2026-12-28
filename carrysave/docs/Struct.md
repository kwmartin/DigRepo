# The Struct netlist format

A **netlist** describes a circuit as a list of cells and the wires between them. A **Struct netlist** is a netlist written as a YAML file, a text
file that both people and programs can read. This document says exactly what may stand in such a file and what it means. It is the same format
whether the file was made from Verilog by a program or typed in an editor.

1. [A complete example](#1-a-complete-example)
2. [The YAML you need](#2-the-yaml-you-need)
3. [The parts of the file](#3-the-parts-of-the-file)
4. [Connections: what a pin is wired to](#4-connections-what-a-pin-is-wired-to)
5. [Arrays of instances](#5-arrays-of-instances)
6. [Parameters](#6-parameters)
7. [The rules a circuit must meet](#7-the-rules-a-circuit-must-meet)
8. [The built-in models](#8-the-built-in-models)
9. [The formal definition (EBNF)](#9-the-formal-definition-ebnf)
10. [Netlists made from Verilog, and Verilog habits to avoid](#10-netlists-made-from-verilog-and-verilog-habits-to-avoid)
11. [Error messages](#11-error-messages)
12. [Words](#12-words)

What you can do with a netlist once it is written (simulate it, plot its response, draw it, make its document): `docs/README.md`,
"From a netlist to its document". This document is step 1 there.

New to the format: read sections 1 to 5, then write a netlist by changing the example. Sections 8, 9 and 11 are for looking things up.

All commands are typed in the CarrySave folder. `vy` is the project's Python (`docs/README.md` says how to get it).

## 1. A complete example

`dsp/examples/xor_reg.yml` is a small circuit: each bit of A is compared with the same bit of B by an exclusive-or gate (1 when the two differ), and
the 4 results are stored in a register. So Q is A xor B, one clock period later.

```yaml
block: {name: XOR_REG, desc: "register of A xor B, 4 bits"}
inputs:
  - {name: CLK, width: 1}
  - {name: INIT, width: 1}              # 1 clears the register
  - {name: A, width: 4}
  - {name: B, width: 4}
outputs:
  - {name: Q, width: 4}
cells:
  BUF8_1X1: {sym: diglib28/sym/BUF8_1X1.sym, model: buf}
  EXOR1_2X1: {sym: diglib28/sym/EXOR1_2X1.sym, model: xor2}
  DX_4X2: {sym: diglib28/sym/DX_4X2.sym, model: dx, state: true}
instances:
  - {name: CKBFR, cell: BUF8_1X1, pins: {IN: CLK, OUT: CLKBF}}
  - {name: "X[3:0]", cell: EXOR1_2X1, pins: {A: "A[3:0]", B: "B[3:0]", OUT: "N[3:0]"}}
  - {name: "R[3:0]", cell: DX_4X2,
     pins: {D: "N[3:0]", INIT: INIT, D0: "1'b0", CLK: CLKBF, QP: "Q[3:0]", QN: "QN[3:0]"}}
```

| Part | What it says here |
|---|---|
| `block` | the circuit is called XOR_REG |
| `inputs`, `outputs` | its pins, and how many bits each has |
| `cells` | the **kinds** of cell it uses: a clock buffer, an exclusive-or gate, a flip-flop (it stores one bit) |
| `instances` | the cells actually **placed**, and what each pin is wired to |

- `X[3:0]` is four gates in one line: X[3], X[2], X[1], X[0]. Gate X[3] gets A[3] and B[3], gate X[2] gets A[2] and B[2], and so on.
- `N[3:0]` are the four wires from the gates to the flip-flops. A wire needs no declaration: it exists because an output drives it.
- `"1'b0"` is a constant, one bit with the value 0. All four flip-flops get it, so INIT loads 0.
- Nobody uses `QN`, but the pin still gets a wire. Every pin of a cell must be listed.
- The supply pins VDD and VSS are never listed.

Check it:

    vy lib/swift_struct.py check dsp/examples/xor_reg.yml

This reads the file, applies the rules of section 7 and simulates 200 periods of random inputs in Python and in Swift. You should see `0 differences`
twice. A file with a mistake gives `Struct cannot read it (...)` with the reason in the brackets.

Simulate it with your own inputs (`dsp/examples/xor_reg_sim.yaml`; how to write that file: `docs/sim_struct.md` section 2):

    vy tools/sim_struct.py dsp/examples/xor_reg.yml --stim dsp/examples/xor_reg_sim.yaml

| Period | A | B | INIT | Q | Why |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 1 | 0 | INIT clears the register |
| 1 | 5 | 1 | 0 | 0 | still the stored 0 |
| 2 | 6 | 3 | 0 | 4 | 5 xor 1 = 0101 xor 0001 = 0100 = 4, from period 1 |
| 3 | 0 | 0 | 0 | 5 | 6 xor 3 = 0110 xor 0011 = 0101 = 5, from period 2 |

## 2. The YAML you need

YAML writes data in two ways, and both may be mixed in one file. These two are exactly the same:

```yaml
- {name: CKBFR, cell: BUF8_1X1, pins: {IN: CLK, OUT: CLKBF}}
```
```yaml
- name: CKBFR
  cell: BUF8_1X1
  pins:
    IN: CLK
    OUT: CLKBF
```

| Rule | Example |
|---|---|
| `{key: value, ...}` is a set of named entries. Their order does not matter. Each key stands once. | `{name: A, width: 4}` |
| `[a, b]`, or lines beginning with `- `, is a list. Its order counts. | `[16, 24]` |
| A space follows every `:` between a key and its value. | `name: A`, not `name:A` |
| Without braces, spaces at the start of a line show what belongs together. Use spaces, never tabs. | the second form above |
| `#` after a space begins a comment, up to the end of the line. | `width: 1   # clock` |
| **Quotation marks** stand around every text that contains `[ ] { } , : #` or `$`. | `"A[3:0]"`, `"{A, B}"`, `"${W}"` |
| Quotation marks also stand around the words yes, no, on, off, true, false and null when they are names, in capitals too: YAML gives them a meaning of its own. | `OUT: "ON"` |
| Upper and lower case differ. | `Clk` and `CLK` are two wires |

An empty list is written `[]`, for example `inputs: []`. Do not use YAML's anchors (`&x`, `*x`), its text blocks (`|`, `>`) or a quoted text over several lines: the Rust
simulator does not read them.

## 3. The parts of the file

"Yes" under *Needed* means that the entry must be there. **Any entry not listed here stops the program**, so a misspelt name is found at once.

**Top level**

| Entry | Needed | Value |
|---|---|---|
| `block` | yes | the circuit's name and description |
| `params` | no | names and default values of parameters (section 6) |
| `inputs`, `outputs` | yes | lists of pins; `[]` if there are none |
| `cells` | yes | the kinds of cell used |
| `instances` | yes | the cells placed |
| `bench` | no | how the circuit is tested; ignored by the simulators (below) |
| `draw_only` | no | `true`: written by `tools/v2struct.py` into a file made only to draw a schematic, not to be simulated |
| `coeffs`, `figure` | no | drawing data for `tools/sfg_draw.py` (`docs/procedures/sfg_figures.md`); not part of the circuit |

**`block`**

| Entry | Needed | Value |
|---|---|---|
| `name` | yes | the circuit's name. By custom in capitals, with the file named after it in small letters: XOR_REG in `xor_reg.yml` |
| `desc` | no | a description for the reader |
| `circuit` | no | `sync` (has a clock), `comb` (has none) or `async` (the default). Only copied into the symbol that is generated |
| `top` | no | `true`: this file is itself a test bench, with recorders in it |
| `width` | no | accepted, but no program uses it |

**Each input and output**

| Entry | Needed | Value |
|---|---|---|
| `name` | yes | the pin's name, used once in the file: a pin is an input or an output, never both |
| `width` | yes | the number of bits, 1 or more; or `[rows, bits]` for a table, e.g. `[16, 24]` is 16 words of 24 bits (section 4) |

**Each entry of `cells`**, written `NAME: {...}`

| Entry | Needed | Value |
|---|---|---|
| `sym` | `sym` or `file` | the cell's symbol, a path inside the std28_lib folder. The cell's pins are read from it |
| `file` | `sym` or `file` | the cell's own Struct netlist, a path starting from the folder of this file. Without a symbol, its inputs and outputs are the pins |
| `model` | `model` or `file` | what the cell does, one of the names of section 8 |
| `state` | see right | `true` when the cell's outputs come **only** from storage in it. Needed for every flip-flop and register |
| `inputs`, `table` | with `model: lut` | the gate's truth table (section 8) |

A cell with both `model` and `file` is simulated by its model, which is faster. The file then says how it is built.

Be careful with `state`:

- A flip-flop or register **without** `state: true` stops the program. Only a recorder (`rec`) may do without; its output is then its input.
- `state: true` on a cell with a `file` promises that no input reaches an output within the same period. If one does, the result is wrong without a message.
  Leave `state` out for such a cell; what it stores is still kept.

**Each entry of `instances`**

| Entry | Needed | Value |
|---|---|---|
| `name` | yes | the instance's name, used once in the file; with a range it is an array (section 5) |
| `cell` | yes | one of the names under `cells` |
| `pins` | yes | every pin of the cell except the supply, with its connection (section 4) |
| `params` | no | values for the parameters of the cell's `file` (section 6) |
| `level` | no | a whole number: the column in the generated schematic, counted from the left; registers are 0. No effect on simulation |
| `note` | no | a remark for the reader |
| `props` | no | attributes for the drawn instance, e.g. `{FILENAME: TST_X.dat}` for a recorder |

**`bench`** is read by the programs that make a test bench (`tools/arch_vectors.py`, `tools/impulse_bench.py`):

| Entry | Value |
|---|---|
| `protocol` | `clocked`: a new input every period; `load`: load a value, wait, look at the result |
| `init` | the input, or list of inputs, that is 1 in the first period |
| `name` | the bench's name, if it is not `TST_` and the circuit's name |
| `fixed` | inputs held at one value: `{RCOEF: 402769}` |
| `preamble` | input values for the periods before the test begins, one `{...}` for each period |
| `data` | the inputs that get test values; without it, all others |
| `run` | run this number of periods with the fixed inputs only |
| `segments` | the test as parts, one after the other, each `{periods: 400, sine: {XIN: [0.5, 0.0156]}}` (amplitude, 1 = full scale; cycles per period; a sum of tones: `[[0.35, 0.025], [0.35, 0.05]]`), `random: {XIN: 0.5}` (amplitude), and/or `update: {pin: UPD, value: KCOEF, every: 16, from: 32768, to: 524287}` (a new random value every 16 periods, with a 1 on `pin` in its first period), `count: [CNT]` (a counter that starts at 0), `hold: {ACCH: {every: 16, at: 1, from: -1000, to: 1000}}` (a new random value in periods 1, 17, ... of the test, held until the next), `set: {MU: 4}`; example SimLib `dsp/ldi/ldi_rsntr6.yml` |
| `analog` | outputs recorded as numbers with a sign |
| `load`, `periods` | for `load` only: the input that starts loading, and the periods each value takes |

## 4. Connections: what a pin is wired to

A **net** is a wire, or several numbered wires under one name. Bit 0 is the lowest. A connection says which bits go to a pin.

In the examples A has 8 bits, with the value 10110010, and B has 4 bits, with the value 0110.

| Written | Means | Bits |
|---|---|---|
| `B` | all bits of B | 0110 |
| `A[7]` | bit 7 | 1 |
| `A[7:4]` | bits 7 down to 4 | 1011 |
| `"4'b0101"` | a constant: the number of bits, `'b`, then every bit | 0101 |
| `"{A[7:4], B}"` | side by side, **highest first** | 1011 0110 |
| `"4{A[7]}"` | the same bits several times | 1111 |
| `"{2{A[7]}, B[3:2]}"` | both together: A[7] twice, then B[3:2] | 1101 |

- The higher number stands first: `A[7:4]`, never `A[4:7]`.
- A constant is binary, with **all** its digits: `4'b0101`, not `4'b101`, `4'd5` or `4'h5`. Old files contain `4'b0` for four zeros: the missing
  digits are zeros on the left, but write them all, so that nobody has to know that.
- There are no operators. `~A`, `A & B` or `A + 1` need a cell that does it.

**An output pin** can only be wired to nets: `Q`, `Q[3:0]`, `"{CO, S[3:0]}"`. No constants and no repetition.

**How wide a net is.** The widths of the circuit's pins are given. For an inner net, the highest bit that an output drives decides: `OUT: "N[3:0]"` makes N 4 bits wide.
A name without brackets gets the width of the cell's pin, and one bit inside `{...}`.

**Tables** (nets with rows). `width: [16, 24]` is a table of 16 rows with 24 bits each:

| Written | Means |
|---|---|
| `T` | the whole table, 16 x 24 = 384 bits; row 0 is the lowest |
| `T[5]` | row 5, all 24 bits |
| `T[5][23:20]` | bits 23 to 20 of row 5 |
| `T[15:0][7]` | bit 7 of every row, 16 bits |

An inner net becomes a table when one output drives all of it, written in full: `"T[15:0][23:0]"`.

## 5. Arrays of instances

`"X[3:0]"` places four equal cells, X[0] to X[3], as `X[3:0]` does in a schematic. For each pin there are three ways to wire them, here for a pin of 1 bit:

| The connection has | What happens | Example |
|---|---|---|
| the pin's width | every instance gets the same bits | `CLK: CLKBF` |
| the pin's width x number of instances | shared out, the lowest bits to the lowest instance | `D: "N[3:0]"`: N[0] to X[0], N[3] to X[3] |
| `${i}` in it | written out for each instance, with its number in place of `${i}` | `IN: "A[${i}+4]"`: A[4] to X[0], A[7] to X[3] |

- Any other number of bits stops the program.
- `${i}` is for **input** pins only. One number may be added, without spaces: `${i}+4`. Nothing else: not `${i}-1`, not `2*${i}`.
- `${i}` is the number in the name: 4 to 7 for `"X[7:4]"`.
- It is needed for tables: `"T[15:0][${i}]"` gives instance i bit i of all 16 rows.
- One name may not be an instance twice, not even with other numbers: write `RA[3:0]` and `RB[7:4]`, not `R[3:0]` and `R[7:4]`.

## 6. Parameters

A parameter is a name for a whole number, so that one file serves for several sizes. `dsp/examples/xor_reg_w.yml` is the example of section 1 for any width.
The lines that differ:

```yaml
params: {W: 4}                              # the name, and its value when none is given
inputs:
  - {name: A, width: "${W}"}
instances:
  - {name: "X[${W-1}:0]", cell: EXOR1_2X1, pins: {A: "A[${W-1}:0]", B: "B[${W-1}:0]", OUT: "N[${W-1}:0]"}}
```

With 8 bits: `vy tools/sim_struct.py dsp/examples/xor_reg_w.yml --param W=8 --stim dsp/examples/xor_reg_sim.yaml`.

As a cell in another circuit, each instance can have its own value:

```yaml
cells:
  XOR_REG_W: {file: xor_reg_w.yml, state: true}
instances:
  - {name: R1, cell: XOR_REG_W, params: {W: 8}, pins: {...}}
```

- Before anything else happens, every `${...}` is replaced by its number: with W = 8, `"A[${W-1}:0]"` becomes `"A[7:0]"`. All other sections apply to the result.
- Inside `${...}`: whole numbers, parameter names, `+ - * /`, brackets, and `bit(V, k)`, which is bit k of V. A division must leave no remainder.
- `${...}` may stand in any text: widths, names, connections, the cell of an instance.
- `${i}` is the only exception. It belongs to arrays (section 5) and stands alone: `"A[${i}+${W}]"`, not `"A[${i+W}]"`. So `i` cannot be a parameter's name, nor can `bit`.
- Write numbers without leading zeros: YAML reads `010` as 8. `0x1f` is a hexadecimal number.

More, with how it works inside: `docs/struct_params.md`.

## 7. The rules a circuit must meet

A file can be written correctly and still be a wrong circuit. The program checks these rules and stops at the first that is broken:

1. **Every pin of every cell is connected**, inputs and outputs, with exactly the cell's pin names. Only the supply pins are left out.
2. **The number of bits agrees** with the pin (section 5 for arrays).
3. **Every bit has one driver.** Two outputs on one wire are a mistake, and so is an output on an input of the circuit. The one exception: buffers (`model: buf`) with the same input may
   drive the same wire, to make it stronger.
4. **Every bit that is used is driven**, and so is every bit of every output of the circuit. An output that nobody uses is allowed.
5. **The order of `instances` follows the signal**: a cell stands after the cells that drive its inputs. Cells with `state: true` are the exception: they may stand
   anywhere after or before, because their outputs are stored values. So a loop in a circuit always goes through one of them.
6. **Every instance has its own name.**
7. **Every flip-flop and register has `state: true`** (section 3).

These are not checked. Take care of them yourself:

8. The names of inputs and outputs are used once.
9. Every register is brought to a known value at the start: bring INIT in as an input and wire it to every flip-flop.

**What a clock period does.** First the gates are worked out from the inputs and the stored values; those are the values the simulator reports. Then, at the falling edge of CLK (it goes from 1 to 0), every
register takes its input. So a register shows its input one period later, as in section 1. The main clock is the input called `CLK`, or `CP` when there is no `CLK`.

## 8. The built-in models

A model works only with the pin names given here. `~` means the opposite (0 for 1, 1 for 0).

**Gates and arithmetic**

| Model | Pins in | Pins out | What it does |
|---|---|---|---|
| `buf` | IN | OUT | OUT = IN |
| `inv` | IN | OUT | OUT = ~IN |
| `nand2`, `nor2` | A, B | OUT | 0 only when both are 1; 1 only when both are 0 |
| `xor2`, `xnor2` | A, B | OUT | 1 when they differ; 1 when they are equal |
| `xor3` | A, B, C | OUT | 1 when one or three of them are 1 (the sum of a full adder) |
| `maj3` | A, B, C | OUT | 1 when at least two are 1 (the carry of a full adder) |
| `tihi`, `tilo` | none | OUT | always 1; always 0 |
| `mux` | S or SL; D, or one pin `D[k]` for each entry | OUT or O | the entry of D with the number S |
| `dtct_zero` | D | ZERO | 1 when all bits of D are 0 |
| `cla` | A, B, CI | S, CO, G, P | S = A + B + CI, CO its carry; G = carry of A + B; P = 1 when A or B is 1 in every bit |
| `inc` | A; CI or INC | S, CO, PN | S = A + CI, CO its carry; PN = 0 only when all bits of A are 1 |
| `csa_a3` | A, B, C | SUM, CRY | adds three numbers into two: SUM the sum bits, CRY the carries, one place higher. SUM + CRY = A + B + C for signed numbers |
| `csa_a2s1` | A, B, C | SUM, CRY | the same for A + B - C |
| `csa_a2s1e` | A, B, C, ENBL | SUM, CRY | ENBL = 1: A + B - C; ENBL = 0: A + B |
| `se2diff` | IN; E or ENBL | OUTP, OUTN | OUTP = IN, OUTN = ~IN; when E is 0: 0 and 1 |
| `dbuf` | DP, DN | QP, QN or OP, ON | a buffer for a signal and its opposite |
| `lut` | as listed | as listed | any gate of up to 5 inputs, from its truth table (below) |

**Storage: these need `state: true`**

| Model | Pins in | Pins out | New value at the clock edge | Set at once |
|---|---|---|---|---|
| `dx` | D, INIT, D0, CLK | QP, QN | D | INIT = 1: D0 |
| `regs` | IN_, INIT, SET_ (may be missing: 0), CLK | QP, QN | IN_ (a register of any width) | INIT = 1: SET_ |
| `reg`, `rg` | D, INIT, CLK | QP | D | INIT = 1: 0 |
| `dr` | D, R, CLK | QP, QN | D | R = 1: 0 |
| `der` | D, R, CP | QP, QN | D | R = 1: 0 |
| `ler` | D, L, R, CLK | QP, QN | D when L = 1, else unchanged | R = 1: D |
| `ter` | T, R, CP | QP, QN | changes when T = 1 | R = 1: 0 |
| `tdr` | T, L, LI (or D), R, CP | QP, QN | LI when L = 1, else changes when T = 1 | R = 1: 0 |
| `jk` | J, K, R, CLK | QP, QN | was 0: J; was 1: ~K | R = 1: 0 |
| `rec` | BS, CLK | DAT_BS or DATA | BS (a recorder in a test bench) | none |

QP is the stored value and QN its opposite. "Set at once" means within the same period, without waiting for the clock.

**A gate from its truth table.** Example: an AND gate of A and B.

```yaml
AND2: {sym: ..., model: lut, inputs: [A, B], table: {OUT: 8}}
```

List all input values, the first input counting as the lowest bit, and write the outputs from the highest number to the lowest:

| Number | 3 | 2 | 1 | 0 |
|---|---|---|---|---|
| B, A | 1, 1 | 1, 0 | 0, 1 | 0, 0 |
| OUT | 1 | 0 | 0 | 0 |

OUT read as one binary number is 1000 = 8. `table` has one such number for each output pin.

## 9. The formal definition (EBNF)

**EBNF** (extended Backus-Naur form, standard ISO/IEC 14977) is a way to write the grammar of a language as rules. Each rule says what one thing is made of. For example:

    index = "[", number, [":", number], "]" ;

"An index is a `[`, a number, perhaps a `:` with another number, and a `]`": `[7]` or `[7:4]`.

| Sign | Meaning |
|---|---|
| `=` ... `;` | is made of ... end of the rule |
| `"text"` | exactly these characters |
| `,` | followed by |
| a vertical bar | or |
| `[ ... ]` | may be left out |
| `{ ... }` | any number of times, also not at all |
| `( ... )` | belongs together |
| `? ... ?` | described in words |
| `(* ... *)` | a remark |

How to read the rules below:

- They describe the file **after** the parameters are replaced (9.3 gives the inside of `${...}`), written with braces and without comments. YAML's other form (section 2) means the same.
- The quotation marks that YAML needs around some texts are not shown.
- Spaces and line ends may stand between any two parts, but not inside a name, a number, a constant, or a position with `${i}`. YAML needs one after each `:` between a key and its value.
- Each entry stands once at most. Section 3 says which are needed.

### 9.1 The file

```ebnf
netlist        = netlist entry, { netlist entry } ;
netlist entry  = "block:", block
               | "params:", values
               | "inputs:", ports
               | "outputs:", ports
               | "cells:", cells
               | "instances:", instances
               | "bench:", data
               | "coeffs:", data
               | "figure:", data
               | "draw_only:", truth ;

block          = "{", block entry, { ",", block entry }, "}" ;
block entry    = "name:", name
               | "desc:", text
               | "circuit:", ( "sync" | "comb" | "async" )
               | "top:", truth
               | "width:", number ;

ports          = "[", [ port, { ",", port } ], "]" ;
port           = "{", port entry, { ",", port entry }, "}" ;
port entry     = "name:", name
               | "width:", ( number | "[", number, ",", number, "]" ) ;

cells          = "{", [ cell, { ",", cell } ], "}" ;
cell           = name, ":", "{", cell entry, { ",", cell entry }, "}" ;
cell entry     = "sym:", path
               | "file:", path
               | "model:", model
               | "state:", truth
               | "inputs:", "[", name, { ",", name }, "]"
               | "table:", values ;
model          = "buf" | "inv" | "nand2" | "nor2" | "xor2" | "xnor2" | "xor3" | "maj3"
               | "tihi" | "tilo" | "mux" | "dtct_zero" | "cla" | "inc"
               | "csa_a3" | "csa_a2s1" | "csa_a2s1e" | "se2diff" | "dbuf" | "lut"
               | "dx" | "regs" | "reg" | "rg" | "dr" | "der" | "ler" | "ter" | "tdr" | "jk" | "rec" ;

instances      = "[", [ instance, { ",", instance } ], "]" ;
instance       = "{", instance entry, { ",", instance entry }, "}" ;
instance entry = "name:", instance name
               | "cell:", name
               | "pins:", pins
               | "params:", values
               | "level:", number
               | "note:", text
               | "props:", data ;
instance name  = name, [ "[", number, ":", number, "]" ] ;
pins           = "{", [ pin, { ",", pin } ], "}" ;
pin            = pin name, ":", ( input connection | output connection ) ;
pin name       = name, "[", number, "]"          (* one pin for each entry of a mux *)
               | name, { ",", name } ;           (* a symbol's pin with several names, such as CP,CN *)

values         = "{", [ name, ":", whole number, { ",", name, ":", whole number } ], "}" ;
whole number   = [ "-" ], number ;
truth          = "true" | "false" ;
data           = ? any YAML value; section 3 says what the entry holds ? ;
text           = ? any text ? ;
path           = ? the path of a file ? ;
```

### 9.2 Connections

```ebnf
input connection  = item ;
item              = constant | repetition | group | net bits ;
constant          = number, "'b", binary digit, { binary digit } ;     (* as many digits as the number says *)
repetition        = number, group ;
group             = "{", item, { ",", item }, "}" ;
net bits          = name, [ index, [ index ] ] ;                       (* two only for a table *)
index             = "[", position, [ ":", position ], "]" ;            (* the higher one first *)
position          = "${i}", "+", number
                  | number, "+", "${i}"
                  | "${i}"
                  | number ;                                           (* ${i} only in an array *)

output connection = driven bits
                  | "{", driven bits, { ",", driven bits }, "}" ;
driven bits       = name, [ fixed index, [ fixed index ] ] ;
fixed index       = "[", number, [ ":", number ], "]" ;

name              = ( letter | "_" ), { letter | digit | "_" } ;
number            = digit, { digit } ;
binary digit      = "0" | "1" ;
digit             = "0" | "1" | "2" | "3" | "4" | "5" | "6" | "7" | "8" | "9" ;
letter            = ? one of the letters A to Z or a to z ? ;
```

### 9.3 Inside `${...}`

```ebnf
replacement = "${", sum, "}" ;
sum         = product, { ( "+" | "-" ), product } ;
product     = factor, { ( "*" | "/" ), factor } ;
factor      = "bit", "(", sum, ",", sum, ")"
            | "(", sum, ")"
            | "-", factor
            | number
            | name ;                     (* a parameter; not i and not bit *)
```

The grammar says only how things are **written**. Whether `A[9]` exists, or whether the widths agree, is decided by the rules of section 7.

## 10. Netlists made from Verilog, and Verilog habits to avoid

`vy tools/v2struct.py NETLIST.v CELL OUT.yml` converts one Verilog module, and `tools/port_bench.py` a whole test bench (`docs/procedures/flow.md` section 3.3 and the sections after it).
The result is the same format. What you will notice:

- The first lines name the Verilog file it was made from. Do not edit such a file: change the source and convert again.
- The instances are already in the right order, and `level` is filled in.
- There are never parameters: every number is fixed.
- An inner table `T[k][j]` has become separate nets `T__k[j]`.

If you know Verilog, these are different when you write by hand:

| Verilog | Struct |
|---|---|
| `wire [3:0] N;` | nothing: an output that drives N is enough |
| `{4{A[7]}}` | `4{A[7]}` is enough; `{4{A[7]}}` is also allowed |
| `4'd5`, `4'h5` | `4'b0101` |
| `~A`, `A & B` in a connection | a cell |
| pins by position, `(A, B, OUT)` | always by name |
| a pin left open | not allowed: give an output a net name |
| instances in any order | in the order of the signal (rule 5 of section 7) |
| `VDD`, `VSS` as a logic value | `1'b1`, `1'b0` |
| too many bits are cut off | not allowed: the widths must agree |

## 11. Error messages

| Message | Meaning, and what to do |
|---|---|
| `unknown entry 'parms' (known: ...)` | a misspelt entry; the known ones follow |
| `pins ['IN'] != cell BF pins ['IN', 'OUT']` | a pin is missing: list all of them |
| `KeyError: 'X'` | a name that does not exist: a pin the cell does not have, a cell not under `cells`, or a model not in section 8 |
| `net N not driven` | no output drives N. Often a spelling mistake |
| `N[0] used before it is driven` | the instances are in the wrong order (rule 5 of section 7), or that bit has no driver |
| `N[2] never driven` | the same, for the input of a cell with `state: true` |
| `output Q bits [3] not driven` | a bit of the circuit's output has no driver |
| `Q[0] driven twice` | two outputs on one wire; or an array whose output has no range: write `OUT: "N[3:0]"`, not `OUT: N` |
| `drives the input B` | an output is wired to an input of the circuit |
| `A[8:5] out of range` | that bit does not exist, or the lower number stands first |
| `8 bits for a 1-bit pin x 4` | the connection has 8 bits, but 4 instances with a 1-bit pin need 1 or 4 |
| `template gives 2 bits for a 1-bit pin` | the connection with `${i}` does not give each instance the pin's width |
| `bad expression "4'd5" at 1` | something not in section 4; the number is the position in the text, from 0 |
| `output ... must be nets or slices` | an output pin wired to a constant, a repetition or something with `${i}` |
| `while parsing a flow mapping ...` | YAML itself cannot read the line. Usually quotation marks are missing around a text with `[ ]` |
| `two instances are named 'R'` | give each instance its own name |
| `model 'dx' stores a value, so it needs ...` | add `state: true` to that cell under `cells` |
| `no parameter 'N'`, `is not a whole number` | section 6 |

## 12. Words

| Word | Meaning |
|---|---|
| bench | a circuit around the circuit under test that supplies inputs and records outputs |
| cell | a kind of building block: a gate, a flip-flop, or a whole circuit used inside another |
| flip-flop | a cell that stores one bit; a register is several of them |
| instance | one placed cell. A cell can have many instances |
| net | a wire, or several numbered wires under one name |
| netlist | the list of cells and wires that make up a circuit |
| pin | a connection point of a cell or circuit |
| recorder | a cell in a bench that writes values to a file |
| symbol | the drawing of a cell in a schematic; it also lists the cell's pins |
| xor | exclusive or: 1 when the two bits differ |

The format is what `Struct` in `lib/arch_netlist.py` and `lib/struct_params.py` accept. When one of them changes, this document changes with it. Simulating a netlist: `docs/sim_struct.md`. Drawing it and making its document: `docs/struct_sfg.md`.
