# How the figure programs work (`tools/struct_sfg.py` and its helpers)

They read a circuit's netlist, draw it as a signal-flow graph, and prove that the drawing calculates the same as the circuit.

These are steps 5 to 7 of "From a netlist to its document" (`docs/README.md`). Before them come writing the netlist (`docs/Struct.md`), and
simulating it and plotting its frequency response (`docs/sim_struct.md`).

First how to use the programs: what to type, which file goes in, which files come out. Then how they work, with one sum of the filter FLTR5B as
the example. The rules of the drawing are in `docs/procedures/sfg_figures.md`.

Contents: [How to use the programs](#how-to-use-the-programs) · [How to change a figure](#how-to-change-a-figure) · [1. The idea](#1-the-idea) ·
[2. One sum, followed all the way](#2-one-sum-followed-all-the-way) · [3. See it in the debugger](#3-see-it-in-the-debugger) ·
[4. Complex signals](#4-complex-signals) · [4a. The block view](#4a-the-block-view-any-circuit) · [5. How your changes are kept](#5-how-your-changes-are-kept) ·
[6. Which file does what](#6-which-file-does-what) · [7. What to change where](#7-what-to-change-where) · [8. Words](#8-words)

## How to use the programs

Type the commands in a terminal, in the CarrySave folder. `vy` is your alias for the project's Python.

    cd /home/Dropbox/programming/Python/CarrySave

The circuit's netlist is all you need to begin. There are two input files, and they are easy to confuse:

| File | Example | Who writes it | Which program reads it |
|---|---|---|---|
| **netlist**: the circuit | `dsp/fltr/fltr5b.yml` | you or Claude; the figure programs never change it | `tools/struct_sfg.py` |
| **figure file**: where everything stands in the drawing | `dsp/fltr/fltr5b_sfg_math.yaml` | `tools/struct_sfg.py` | `tools/sfg_edit.py`, `tools/sfg_draw.py` |

For a netlist outside CarrySave, which is only read, it goes to `dsp/outside/`.
The figure file is written beside the netlist, with `_sfg_math.yaml` or `_sfg_hw.yaml` in place of `.yml` (`_sfg_block.yaml` for the block view). **So make the figure first, then edit
it.** To see which figures can be edited:

    ls dsp/*/*_sfg_math.yaml dsp/*/*_sfg_hw.yaml dsp/*/*_sfg_block.yaml

### From a netlist to a finished figure

**1. Make the figure.** Input: the netlist.

    vy tools/struct_sfg.py dsp/fltr/fltr5b.yml                    # math view: one circle for each sum
    vy tools/struct_sfg.py dsp/fltr/fltr5b.yml --view hardware    # hardware view: every adder of the circuit

| Output | Math view | Hardware view |
|---|---|---|
| figure file | `dsp/fltr/fltr5b_sfg_math.yaml` | `dsp/fltr/fltr5b_sfg_hw.yaml` |
| the drawing, as PDF, SVG and PNG | `out/figures/fltr5b_sfg_math.pdf`, `.svg`, `.png` | `out/figures/fltr5b_sfg_hw.pdf`, `.svg`, `.png` |
| a PNG for documents | `docs/figures/fltr5b_sfg_math.png` | `docs/figures/fltr5b_sfg_hw.png` |

**The block view, for any circuit.** The two views above need a circuit of adders and registers. Everything else, such as decoders, multiplexers and
tables, is drawn as boxes and wires: each cell a box, each bus a wire with its name and bits (section 4a).

    vy tools/struct_sfg.py dsp/cmplx/km_coeff_gen6.yml --view block

It writes the figure file `dsp/cmplx/km_coeff_gen6_sfg_block.yaml`, and `out/figures/km_coeff_gen6_sfg_block.pdf`, `.svg`, `.png`. A netlist outside the
CarrySave folder is only read; its figure file goes to `out/figures/` too. All circuits at once, into `out/blocks/`:

    vy tools/struct_sfg.py --all

**The rating.** Every figure gets a number from 0 to 10 for its layout, with the places that cost most: `docs/sfg_rate.md`.

On the screen you see the equations, the measures (crossings, distances, broken rules) and, as the last line, the check. It must say
`0 differences`:

    check: 0 differences (14 elements x 2000 periods, random inputs)

**2. Change its appearance with the mouse.** Input: the figure file, not the netlist.

    vy tools/sfg_edit.py dsp/fltr/fltr5b_sfg_math.yaml

A window opens with the figure. What you can do there: [How to change a figure](#how-to-change-a-figure). Save (Ctrl-S) writes your changes into the
same figure file, and writes the PDF, SVG and PNGs again. There is no separate output file.

If you give it the netlist by mistake, it stops with `... was not made by tools/struct_sfg.py (no netlist: entry)`.
The editor needs PyQt6 (the windows) and pycairo (the drawing). `vy` has both on g23. On g22 it had no pycairo on 2026-12-18.

**3. Check the changed figure.** Saving does not run the check. Input: the figure file.

    vy tools/sfg_draw.py dsp/fltr/fltr5b_sfg_math.yaml --check

This draws the figure file as it is, with your changes, writes the PDF, SVG and PNGs, and prints the check.

**4. Write the circuit's document**, if you want one. Input: the netlist.

    vy tools/struct_sfg.py dsp/fltr/fltr5b.yml --doc

This makes both views again, with your changes, and writes `docs/figures/fltr5b_sfg.md`: both figures, the equations and the tables.

**The filter's frequency response** goes in too, if there is a plot file beside the netlist, `dsp/fltr/fltr5b_fft.yaml`: the plot, and a table of the
largest gain and the gain at frequency 0. **For an oscillator** the file is called `_spectrum.yaml`, and its spectrum goes in. How to write these files:
`docs/sim_struct.md` section 6. Without one the program says so, and writes the document without a plot. Other kinds of plots cannot be put into the
document yet.

**A circuit without a hardware view** gets the block view in its document. Example: `docs/figures/cmplx_rsntr2_sfg.md`. A cell that has a document of its own is
linked from the table of cells, and a logic cell with at most 6 input bits gets its truth table.

### Three more commands

| Command | What it is for |
|---|---|
| `vy tools/struct_sfg.py dsp/fltr/fltr5b.yml --debug CS0` | step 1, stopping where the sum CS0 is handled (section 3) |
| `vy lib/sfg_rate.py dsp/fltr/fltr5b_sfg_math.yaml` | rates a figure file as it is (`docs/sfg_rate.md`) |
| `vy tools/sfg_edit_check.py dsp/fltr/fltr5b_sfg_math.yaml` | tests the editor's operations after its program was changed; writes no file |

Every program except `tools/sfg_edit_check.py` prints a short reminder with `--help`, for example `vy tools/sfg_edit.py --help`.

## How to change a figure

| You want to change | Do this |
|---|---|
| where something stands, how a wire runs | the mouse editor (below) |
| the name of a gain | `names:` in the figure file, by hand (below) |
| spacing or line widths, in all figures | a settings file (section 7) |
| what is connected, a sign, the size of a gain | the netlist; then step 1 again. The figure only shows the circuit |
| a cell's figure, `dsp/cmplx/*_sfg_cell.yaml` | the mouse editor too, with that file. A person placed this figure, not the program, so "Back to the automatic route" goes back to the hand-placed route. The circuit's `--doc` uses the changes you save |

### With the mouse

Positions move in grid steps; one step is 0.25 cm in the PDF. Labels move in half steps.

**Select**

| To select | Do this |
|---|---|
| one element, dot or wire | click it |
| several | Shift-click each one |
| all elements in an area | drag a rectangle around them, starting on empty paper |
| nothing | Esc, or click on empty paper |

**Move**

| To move | Do this | What happens |
|---|---|---|
| a wire | drag it | the straight piece you took moves sideways; its ends stay connected |
| an element | drag it | its wires follow. Inputs and outputs can also be taken by their label |
| several elements | select them, then drag one of them | they move together |
| a dot, where a wire splits | drag it | it slides along its wire; the wire that leaves it there goes with it |
| a label | drag it | only the label moves |
| by exactly one step | select elements or one wire, then an arrow key | a wire moves only sideways |

In the block view a box takes its pins, its name and its short named wires with it.

**Change the route of a wire:** right-click on it.

| Menu | What happens |
|---|---|
| Add a bend here | the wire gets a step of 2 grid steps at this place; drag the new piece to where you want it |
| Remove the bend here | the wire is straightened at this place |
| Back to the automatic route | the wire and its label go back to where the program had put them |

**Line things up:** select first, then press the key or the button.

| Key | Button | What happens |
|---|---|---|
| H | Same row | the selected elements get the same row (2 or more) |
| V | Same column | the selected elements get the same column (2 or more) |
| E | Equal gaps | equal gaps between the selected elements, or between parallel wires (3 or more). The first and the last stay |

**Everything else**

| Key or mouse | What happens |
|---|---|
| Ctrl-Z, Ctrl-Y | undo, redo; any number of changes, until you close the window |
| Ctrl-S | save |
| mouse wheel; drag with the middle button | zoom; move the paper |
| F | show the whole figure |

**Red circles** mark places that break a rule, such as a label on a wire or two parallel wires less than 2 steps apart. They are not in the PDF. The line at the
top counts them and gives the figure's rating; hold the mouse over it to read what is wrong and where.

**To try it without risk:** change what you like, close the window and answer Discard. Nothing is written.

An example: in FLTR5B's math view, take the long lower wire from X2 back to the first sum, and drag it down by 2 steps. Its label
k₁ = 2⁻³ goes with it. After Save, the figure file has these two entries more under `edits:`

    wires:  T_XRG2_bottom0 -> CS0: [[72, 36], [18, 36]]      # its two bends, [column, row]; they were in row 34
    labels: T_XRG2_bottom0 -> CS0: [45, 34]                  # it was in row 32

### In the figure file, by hand

Close the editor first: its next Save would write over what you typed. Then change only these two parts of the figure file:

- **`names:`**, the names of the gains. `XI5: k7` means that the gains into the sum XI5 are called k7. Write `XI5: k6` to rename them. Two gains
  of different size cannot have the same name. The other view has its own `names:`; change it there too.
- **`edits:`**, your mouse changes. Take out an entry to give that element, wire or label back to the program. Take out all of `edits:` to start
  again from the automatic figure.

Then run step 1 again, with the netlist. The other parts, `coeffs:` and `figure:`, are written new in every run, so changes there are lost.

## 1. The idea

A netlist only says which bit is connected to which pin. A figure says "this is X2 divided by 8, and it is subtracted".
So the program must find the meaning behind the connections. It does this in five steps:

| Step | What happens | Function | File |
|---|---|---|---|
| 1. Read | follow each input bit back to where it comes from; see which signal it is, and how far it is shifted | `graph` | `lib/sfg_graph.py` |
| 2. Simplify | math view only: a carry-save adder and the adder that finishes its sum become one circle | `math` | `lib/sfg_graph.py` |
| 3. Place | give every element a column and a row, and every wire its bends | `place`, `place_stepped` | `lib/sfg_place.py` |
| 4. Draw | write the PDF, SVG and PNG | `render` | `tools/sfg_draw.py` |
| 5. Check | calculate with the drawing, and compare with the circuit simulated by `Struct`, the simulator of `docs/sim_struct.md` | `check` | `lib/sfg_graph.py` |

**Why the check can be trusted:** step 5 does not use steps 1 to 3. It looks only at what is drawn: elements, wires, minus signs and
gains. If the reading or the placing made a mistake, the drawing calculates something else than the circuit, and the numbers differ.

## 2. One sum, followed all the way

The first sum of FLTR5B is XI0 = IN/8 + X0 − X2/8. IN is the input; X0 and X2 are registers.

**In the netlist** (`dsp/fltr/fltr5b.yml`) it is this carry-save adder, whose pins A and B are added and C subtracted:

    CS0:  A = {3{IN[23]}, IN[23:3]}     B = X0[23:0]     C = {3{X2[23]}, X2[23:3]}

**Step 1, read.** Take pin A. From its lowest bit to its highest, it gets these bits of IN:

    3, 4, 5, ... 21, 22, 23, 23, 23, 23

- They all come from one signal: IN.
- They start at bit 3, so the number is shifted right by 3 places. That is a division by 2³ = 8.
- At the top, bit 23 is repeated. Bit 23 is the sign, and repeating it keeps negative numbers negative.

So pin A is IN/8. In the same way pin B is X0, not shifted, and pin C is X2/8. If the bits followed no such pattern, the program would stop
with a message. It never guesses.

**Step 2, simplify.** CS0 gives its result as two numbers, a sum and a carry. The adder CPA0 adds these two and gives XI0. In the math view that
is one addition, so CPA0 disappears and the circle CS0 is XI0. FLTR5B has 19 elements before this step and 13 after it: its 6 adders of this
kind are gone.

**Step 3, place.** The figure file `dsp/fltr/fltr5b_sfg_math.yaml` now says where CS0 stands, and what enters it:

| Line in the figure file (shortened) | Meaning |
|---|---|
| `CS0: {type: adder, at: [18, 20]}` | a circle in column 18, row 20 |
| `{from: P_IN, to: CS0, gain: k1}` | IN comes in through the gain k1 = 2⁻³ = 1/8 |
| `{from: P_XRG0, to: CS0, via: [[30, 14], [18, 14]]}` | X0 comes back over the top, with bends at (30, 14) and (18, 14) |
| `{from: T_XRG2_bottom0, to: CS0, via: [[72, 34], [18, 34]], sign: '-', gain: k1}` | X2 comes back underneath, through k1, subtracted |

Names that begin with `P_` or `T_` are the dots where a wire splits. `XRG0` is the register that holds X0.

**Step 4, draw.** `render` draws exactly these lines and nothing else.

**Step 5, check.** The circuit is simulated for 2000 clock periods with random inputs, and the drawing is calculated for the same inputs. In
period 4:

| Signal | Value | What enters the sum |
|---|---|---|
| IN | 30 | 30/8 = 3.75, rounded down: 3 |
| X0 | 759042 | 759042 |
| X2 | 1004007 | 1004007/8 = 125500.875, rounded down: 125500 |

The drawing gives 3 + 759042 − 125500 = **633545**. The simulated circuit gives XI0 = **633545**. They agree. This is done for every element that
has a name, in all 2000 periods, and one difference is enough to reject the figure.

"Rounded down" is what a shift does: the bits that fall off at the right are lost.

## 3. See it in the debugger

    vy tools/struct_sfg.py dsp/fltr/fltr5b.yml --debug CS0

The program stops by itself at the interesting places. Type what is in the first column:

| Type | What you see |
|---|---|
| `c` | goes on to the first stop: pin A of CS0 has been read |
| `p where, src, ks[0] - z` | `('CS0.A', ('IN', None), 3)`: pin A is IN, shifted by 3 |
| `p ks` | the list of bits of section 2: `[3, 4, 5, ... 23, 23, 23, 23]` |
| `c`, then `p where, src, ks[0] - z` | `('CS0.B', ('XRG0', 'QP'), 0)`: pin B is X0, not shifted |
| `c`, then `p where, src, ks[0] - z` | `('CS0.C', ('XRG2', 'QP'), 3)`: pin C is X2, shifted by 3 |
| `c` | the figure is drawn; stops in the check, period 0, where everything is still 0 |
| `c` four times | goes on to period 4 |
| `p v['IN'], v['XRG0'], v['XRG2'], out` | `([30], [759042], [1004007], [633545])`: the numbers of section 2 |
| `u`, then `p t, res[t]['XI0']` | `(4, 633545)`: the period, and the simulated circuit's value |
| `q` | leaves the debugger |

`c` means continue, `p` print, `u` go up to the function that called this one, `q` quit. The values stand in brackets because a complex signal
has two of them.

## 4. Complex signals

Example: CMPLX_FLTR_CORE5, `dsp/cmplx/cmplx_fltr_core5.yml`. Its netlist has two of everything, one for the real part (R) and one for the
imaginary part (Q). The figure shows one bold line for both. The function `fold` joins them:

1. A complex multiplier has one pin for the real part and one for the imaginary part. That tells which two signals belong together.
2. From there it goes back pin by pin: what feeds pin A of the real adder belongs with what feeds pin A of the imaginary adder.
3. Both must have the same signs and the same shifts. If not, the program stops.

It does not go by the letters R and Q in the names; they are used only to shorten XI0R and XI0Q to XI0.

**The check of a product** allows a difference of 1. The multiplier drops low bits inside, so its last bit can be off by 1 from the exact product
rounded down. Sums must be exactly equal.

## 4a. The block view: any circuit

`lib/sfg_blocks.py` makes it, from the same netlist:

1. **Read.** Every cell of the netlist is a box with its pins. Buffers are followed through. A row of equal cells, such as 20 flip-flops for a word
   of 20 bits, is one box marked ×20. The pin texts say how the bits are spread:

   | Text at a pin | Meaning |
   |---|---|
   | `D` | the cells take the bits of the word in order, cell 0 the lowest |
   | `CLK (all 20)` | all 20 cells take the same signal |
   | `D[3] (of 20)` | the pin D has several bits; this is bit 3 of each of the 20 cells |
   | `A[23:20]` | only these bits of the pin; the others come from somewhere else |

2. **Leave out** what would only fill the paper: clock, INIT, buffers, unused outputs. The note under the drawing lists them.
3. **Place** the boxes in columns in the order of the signals, inputs beside the first box they feed, outputs beside the box they come from. In a drawing of more than 20 boxes, a wire that would
   pass three or more columns is not drawn: `NEG »` at its beginning and `» NEG` at its ends stand for it.
4. **Check.** The connections are read back from the drawing alone, from its texts and wires, and compared bit by bit with the netlist, in both
   directions. For KM_COEFF_GEN6 these are 1307 bits. Nothing is simulated here: the drawing shows connections, not a calculation.

## 4b. Circuits with real multipliers, such as a resonator

Example: LDI_RSNTR4, `dsp/ported/tst_ldi_rsntr4/ldi_rsntr4.yml`; its document is `docs/figures/ldi_rsntr4_sfg.md`. It has three multipliers KM_CS_MULT4, each with a
coefficient that stands still while the circuit runs.

**What is drawn as one thing.** The multiplier needs a table of 0 to 15 times the coefficient. A register (KM_LRG20) and a table maker (KM_COEFF_GEN6) prepare it. In
the figure all this is a × with one small circle, `k` or `c`. Which cells are treated so: `REAL_PRODUCTS`, `PRODUCTS` (complex), `TABLES` and `HOLDS` at the top of `lib/sfg_graph.py`.
`vy tools/sfg_cells_check.py` checks on the netlists of these cells what is needed for that:

- KM_CS_MULT3 (signal of 20 bits) and KM_CS_MULT4 (24 bits): the result is the exact product divided by 2^16, less an error from 0 to 3.93 units of its last bit. The error
  comes from four rows, which are cut off at the bottom; the limit is 15/16 + 255/256 + 4095/4096 + 65535/65536. In 20000 products the largest error was 3.79 and 3.81.
- The complex multipliers KM_CMPLX_MULT4 and KM_CMPLX_MULT5: the result differs from the exact product by less than 1 unit of the register's last bit (20000 products each: −0.83 to
  0.47, and −0.86 to 0.81). KM_CMPLX_MULT5 takes two numbers without a sign and a number of quarter turns QD: its coefficient is (RCOEF + j·QCOEF) / 2^20 · j^QD.
- The table makers KM_COEFF_GEN3, 5 and 6 hold 0 to 15 times the coefficient after 32, 4 and 32 clock periods; KM_COEFF_GEN6 after 16 if a register KM_LRG20 holds the coefficient.

KM_COEFF_GEN7 adds a dither to its coefficient, which so changes while the circuit runs. The figure and its check need a coefficient that stands still, so a circuit
with this cell (CMPLX_RSNTR2) keeps its block view.

**The numbers.** The registers hold 24 bits, but the sums have 4 more bits at the bottom, so that small errors do not add up. The state enters the sum with 4 zeros below
it, and the register takes the sum without its lowest 4 bits. Drawn literally, that would be a gain 2⁴ and a gain 2⁻⁴ that cancel. The figure counts everything in units of
the register's last bit instead (`scaled`), so neither is drawn. An inverted register output is −x − 1; it is drawn as a "−", and the check calculates with −x − 1.

**Other things in these circuits.**

- FILTER_3F subtracts a product in two steps, first its sum and then its carry. In the hardware view the double line splits into two single ones, marked S and C. The
  math view puts the adders together into one sum (`whole_pairs`).
- CMPLX_FLTR5R adds half a unit to each product, so that the register rounds to the nearest number. This is a small input ½ + j½ (`rounded`).
- CMPLX_FLTR3D and CMPLX_FLTR3_COREF fill XR and XQ with zeros where they shift them right, as numbers without a sign: an error for negative inputs, corrected in CMPLX_FLTR3E2 and 3F2 (`docs/future_work.md` item 10). The figure file says `unsigned: true` at such an input, and
  the document says it in words.

**The check.** The coefficients and start values are random, new ones every 250 clock periods, the largest and the smallest coefficient among them. After each change
the circuit first fills its tables and loads its registers; the comparison starts after that. A sum with a product in it may differ by 1 from the exact value
rounded down, and the figure then goes on with the netlist's value. The other sums must be equal.

**The placing** (`lib/sfg_layers.py`). Such a circuit, and a filter that does not fit into one row, has loops that the row-by-row placing of the filters cannot draw. The elements stand in columns in the
order of the signals, as in the block view. Each element can be entered from the left, from above and from below; the program tries which wire goes
where and keeps the drawing with the fewest crossings and bends and the shortest wires (`layers: weights:` in `tools/struct_sfg.yaml`).

## 5. How your changes are kept

How to use the mouse editor: [How to change a figure](#how-to-change-a-figure).

`tools/sfg_edit.py` changes positions only, never connections, so it cannot change what the figure calculates. What you move is saved in a part of
the figure file of its own, `edits:`. When the figure is made again, the program first places everything itself and then puts your changes on top.
That is why they are not lost. If a changed element or wire is no longer in the circuit, the program says so; it keeps the entry but does not use it.

## 6. Which file does what

| File | Its job | Main functions |
|---|---|---|
| `tools/struct_sfg.py` | runs the five steps, in order | `make`: one view; `cell_figures`: figures of the cells; `plots`: the plots, for `--doc`; `debug`: section 3 |
| `lib/sfg_graph.py` | steps 1, 2 and 5 | `Scopes.trace`: follows one bit back; `recognise`: finds the shift in a row of bits; `graph`: all elements and wires; `fold`: section 4; `math`: step 2; `equations`: the equations as text; `check`: step 5 |
| `lib/sfg_blocks.py` | the block view (section 4a) | `read`: cells to boxes; `rows`: equal cells as one box; `place`; `check`; `touching`: wires of two signals that touch |
| `lib/sfg_layers.py` | step 3 for circuits with real multipliers (section 4b) | `boxes`: elements as boxes with pins; `draw`: one drawing; `cost`: how good it is; `place`: tries the sides |
| `tools/sfg_cells_check.py` | checks what is assumed about the multiplier and the coefficient tables (section 4b) | `multiplier`; `tables` |
| `lib/sfg_rate.py` | the rating | `docs/sfg_rate.md` |
| `lib/sfg_place.py` | step 3 | `order`: which element stands next to which; `place`: math view; `place_stepped`: hardware view; `gain_names`: k1, k2, ...; `labels`: where the gains are written; `measures`: what is too close or overlaps |
| `tools/sfg_draw.py` | step 4 | `Pen`: one function for each shape; `render`: writes the files |
| `lib/sfg_edits.py` | your mouse changes | `applied`: puts them on top of the placed figure; `Drawing`: moves elements and wires, undo, save |
| `tools/sfg_edit.py` | the editor's window | `Canvas`: picture and mouse; `Window`: buttons and saving |
| `tools/sfg_edit_check.py` | tests the editor | makes 1500 random changes and checks that no connection changed and that undo leads back to the start |
| `tools/plot_fft.py` | the plots, for `--doc` or by themselves | `plot`: frequency response; `spectrum`: an oscillator's spectrum |
| `lib/sfg_doc.py` | writes a circuit's document (`--doc`) | `text`: puts together the sections that the circuit has; `drawn`: the tables that need the drawing |

## 7. What to change where

| To change | Look in |
|---|---|
| distances between columns, rows and wires | `tools/struct_sfg.yaml`, `place:`, `hardware:`, `complex:`, `layers:` |
| line widths, arrows, box sizes, letters; how bold a complex line is | `tools/sfg_style.yaml` |
| the block view: distances, words, from how many boxes on names replace wires | `tools/struct_sfg.yaml`, `blocks:` |
| what the rating measures | `lib/sfg_rate.yaml` (`docs/sfg_rate.md` section 3) |
| the words of a circuit's document | `tools/struct_sfg.yaml`, `doc:` |
| the editor's words and keys | `tools/sfg_edit.yaml` |
| the name of a gain | `names:` in the figure file |
| a new kind of adder or register | `MODELS` at the top of `lib/sfg_graph.py` |
| a new kind of multiplier or coefficient table | `REAL_PRODUCTS`, `TABLES`, `HOLDS` there, and a test in `tools/sfg_cells_check.py` |

## 8. Words

| Word | Meaning |
|---|---|
| netlist | the list of a circuit's cells and of what is connected to what |
| signal-flow graph | a drawing of a calculation: circles add, boxes delay, wires carry numbers |
| element | one circle or box of the figure |
| register | holds a number for one clock period; drawn as a box with z⁻¹ |
| shift right by 3 | move all bits 3 places down: divide by 8 and round down |
| gain | a number that a signal is multiplied by; here always a shift, such as k1 = 2⁻³ = 1/8 |
| carry-save adder | adds three numbers but leaves the result as two, a sum and a carry; fast |
| carry-propagate adder | adds those two into one number |
| pin | a connection point of a cell |

Left out, to keep this short: small helper functions (each has a line of explanation in the program itself) and an explanation of every line.
