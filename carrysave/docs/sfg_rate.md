# Rating a figure from 0 to 10: `lib/sfg_rate.py`

It measures how well a drawing of a circuit is laid out: even spacing, room between things, short wires, labels that stand clear. It does the
same for figures as `lib/xsch_rate.py` does for schematics (`docs/xsch_rate.md`). It says nothing about whether the drawing is correct; that is
the job of the check (`docs/struct_sfg.md`).

**The rating is not finished, on purpose.** Its rules are measures of what the designer has called good or bad so far. Section 3 says how a new
"this looks wrong" becomes a rule.

Contents: [How to run it](#how-to-run-it) · [1. The calculation in short](#1-the-calculation-in-short) · [2. The rules](#2-the-rules) ·
[3. When a figure looks wrong and the rating does not say so](#3-when-a-figure-looks-wrong-and-the-rating-does-not-say-so) ·
[4. What it cannot see yet](#4-what-it-cannot-see-yet) · [5. Subroutines](#5-subroutines) · [6. Words](#6-words)

## How to run it

From the CarrySave folder; `vy` is the project's Python (`docs/README.md` says how to get it).

| Command | What it does |
|---|---|
| `vy lib/sfg_rate.py dsp/cmplx/km_coeff_gen6_sfg_block.yaml` | rates one figure or several; the input is the figure file, not the netlist |
| `vy lib/sfg_rate.py --cases` | rates the pairs of figures that the designer judged; the worse one of each pair must get the lower rating |

You also get the rating without asking for it: `tools/struct_sfg.py` prints it for every figure it makes, `tools/struct_sfg.py --all` for all
circuits, lowest first, and the editor (`tools/sfg_edit.py`) shows it in the line at the top; hold the mouse there to read the details.

## 1. The calculation in short

The example is the drawing of KM_COEFF_GEN6 (the table of multiples of a coefficient), 2026-12-26. Part of what is printed:

    rating 8.5 of 10, faults 0
      0.68 wire-length: no straight wire longer than needed to follow it
             16.5 cm, wire of RG0.QP_0, column 44, row 34

1. **Each rule gives a score** from 0 (bad) to 1 (good). Rules that are fully met are not printed. Under a rule stand its three worst places:
   here a straight piece of wire of 16.5 cm. It carries the signal from pin QP of cell RG0 and begins at column 44, row 34 of the figure's grid
   (one step is 0.25 cm).
2. **Each rule has a weight**: 3, 2 or 1. The rating is 10 times the weighted mean: add up weight times score over all rules, divide by the sum of
   the weights, which is 6 × 3 + 4 × 2 + 4 × 1 = 30, and multiply by 10.
3. **Each fault takes off one point**, at most 5. A fault is something that is always wrong: elements that overlap, a label on a wire, wires of two
   signals that touch.

For KM_COEFF_GEN6 the rules below 1 are row-spacing 0.22, wire-length 0.68 and column-spacing 0.72 (weight 3), crossings 0.61 and bends 0.94
(weight 1). What they lose is 3 × (0.78 + 0.32 + 0.28) + 0.39 + 0.06 = 4.59 out of 30, so the rating is 10 × (30 − 4.59) / 30 = 8.5.

## 2. The rules

The limits and weights are in `lib/sfg_rate.yaml`. "Falls from a to b" means: score 1 up to a, 0 from b on, and a straight line between them.

| Rule | Weight | Score |
|---|---|---|
| column-spacing | 3 | the gaps between the columns: their spread (standard deviation) divided by their mean, falls from 0.15 to 1 |
| row-spacing | 3 | the same for the gaps between the elements that stand above each other; every wire that passes through a gap takes 0.5 cm of it, which is not counted |
| crowding | 3 | the share of elements that have no other element and no foreign wire nearer than 0.24 cm |
| wire-length | 3 | every straight piece of wire: falls from 4 cm to 16 cm; the mean, in which a long piece counts more |
| input-wires | 3 | every input: how far it stands to the left of the first element it feeds, falls from 3 cm to 8 cm |
| output-wires | 3 | every output: how far it stands to the right of the element it comes from, falls from 4 cm to 10 cm |
| label-arrow, label-box, label-label | 2 each | the share of labels that keep 0.05 cm from arrowheads, from outlines of boxes, from other labels |
| label-wire | 2 | the same for wires, 0.03 cm |
| crossings | 1 | crossings of two signals' wires for each signal, falls from 0 to 2 |
| bends | 1 | the share of wires without a needless step: at most 2 bends to the right, 4 for one that goes back |
| emptiness | 1 | the share of 1 cm squares with something in them, falls from 35 % to 10 % |
| readable | 1 | the size of the 8 pt letters when the figure is made to fit an A4 page across, falls from 6 pt to 3 pt |

The designer named uniform spacing, crowding and wire length first (2026-12-26), so these weigh most.

## 3. When a figure looks wrong and the rating does not say so

1. **Say which figure and what looks wrong**, as with "the wire COEFF[19:0] is much longer than necessary".
2. **Look for the rule that should have found it.** If there is one, change its limit in `lib/sfg_rate.yaml`. If not, write a new one: a function in
   `lib/sfg_rate.py`, called like the rule with `_` for `-`, that returns the score and the places, and an entry under `rules:`.
3. **Keep the bad figure** as a file in `docs/figures/rating/`, and add it to `cases:` in `lib/sfg_rate.yaml` with the improved figure, the rule, and the
   designer's words.
4. **Run `--cases`.** Every worse figure must get the lower rating, and the lower score in its rule. So a new rule cannot undo an older judgement
   without being noticed.
5. **Improve the program that places the elements** (`lib/sfg_blocks.py`, `lib/sfg_place.py`), so that all figures gain, and run
   `vy tools/struct_sfg.py --all`: are the lowest figures better, and did none get worse?

The first case went this way. The rule wire-length alone gave the long COEFF wire 0.62 and the improved figure 0.63 (2026-12-26), no real difference, because
other wires of that figure are longer. So the rule input-wires was added: 0.40 before, 1.00 after.

| Case | Rating, worse → better | Its rule |
|---|---|---|
| KM_COEFF_GEN6, long wire at input COEFF | 7.1 → 8.5 | input-wires 0.40 → 1.00 |
| CORDIC_ANGLE, wires past three and more columns of boxes | 6.6 → 8.0 | wire-length 0.39 → 0.70 |
| LDI_RSNTR4, long wires to the outputs | 6.2 → 6.8 | output-wires 0.33 → 0.88 |

## 4. What it cannot see yet

- **The limits are first guesses**, set by Claude and tried on three cases. Only the order of better and worse is tested, not the number.
- **A large circuit gets a low rating** even when nothing could be drawn better: long wires and small letters cannot be avoided there. Compare
  two drawings of one circuit, not two circuits.
- row-spacing does not know that empty room beside a tall box may be right. It is the lowest rule in most of the low-rated figures.
- Whether elements that belong together stand together.

## 5. Subroutines

| In `lib/sfg_rate.py` | What it does |
|---|---|
| `Seen` | collects from the drawn figure what the rules look at, in cm: boxes round elements and letters, arrowheads, wires by signal, columns |
| `column_spacing` ... `readable` | the rules, one function each; they return the score and a list of places, the worst first |
| `even`, `near`, `fall`, `apart` | shared by the rules: evenness of gaps, share of items that keep their distance, the falling line, distance of two boxes |
| `rate`, `rate_file` | all rules and the rating, of a figure just drawn or of a figure file |
| `lines`, `cases`, `main` | what is printed, `--cases`, the command line |

Left out: an explanation of every line and a route through the debugger. The program is a list of independent small measurements, and the printed
places say where each one looked.

## 6. Words

| Word | Meaning |
|---|---|
| element | a box, circle, input or output of the figure |
| signal | what one output pin or input puts on its wires; all wires from there belong to it |
| score | 0 to 1, for one rule |
| rating | 0 to 10, for the whole figure |
| fault | something always wrong in a drawing; costs one point |
