# Rating schematics and symbols against the drawing rules: `lib/xsch_rate.py`

`lib/xsch_rate.py` measures how well each xschem schematic and symbol follows the rules of `docs/procedures/xschem_drawing.md`. For each
rule it gives a **score** from 0 to 1 (1 = the file follows the rule everywhere). For each file it gives a **rating** from 0 to 10, the
weighted mean of its scores, less 1 point for each fault. This is the first use of the rule language, "rating", in `docs/schem_transforms.md` section 1, the
designer's highest priority. The rules have the ids of `docs/schem_rules_inventory.yaml`. Settings, rules, weights and texts are in
`lib/xsch_rate.yaml`. The example throughout is `km_lib/sch/CMPLX_REG2.sch`, a reference layout of item 10 of the drawing rules.

Contents: [How to run it](#how-to-run-it-and-how-to-step-through-it-in-the-debugger) · [1. In short](#1-in-short) ·
[2. What every subroutine does](#2-what-every-subroutine-does) · [3. The rules and their scores](#3-the-rules-and-their-scores) ·
[4. km_lib, 2026-12-19](#4-km_lib-2026-12-19) · [5. Open decisions and how the rating is checked](#5-open-decisions-and-how-the-rating-is-checked) ·
[6. Stepping through the example](#6-stepping-through-the-example-in-the-debugger) · [7. Words](#7-words) · [8. Line by line](#8-line-by-line)

## How to run it, and how to step through it in the debugger

From `/home/Dropbox/programming/Python/CarrySave` (`vy` = the project's Python, `/home/Dropbox/programming/Python/lib/venv312/bin/python3`):

| Command | What it does |
|---|---|
| `vy lib/xsch_rate.py` | rates every `.sch` and `.sym` of km_lib: each rule's mean score, each type's mean rating; report `out/xsch_rate/report.yaml` |
| `vy lib/xsch_rate.py FOLDER` | the same for another folder |
| `vy lib/xsch_rate.py km_lib/sch/CELL.sch km_lib/sym/CELL.sym` | every rule's score for these files and their ratings (a relative path is looked for under std28_lib) |
| `vy lib/xsch_rate.py --improve km_lib/sch/CELL.sch` | the simple changes that raise the file's rating significantly (section 5a); nothing written |
| `vy lib/xsch_rate.py --improve --apply km_lib/sch/CELL.sch` | makes them, after checking xschem's netlist; the old file kept in `out/xsch_rate/improve/` |
| `vy lib/xsch_rate.py --improve` | counts them over km_lib; report `out/xsch_rate/improve.yaml` |
| `vy lib/xsch_rate.py --worklist` | writes the work list `docs/schematic_worklist.md`: files with faults, and files rated low (section 5b) |
| | every check of a folder, `--improve` and `--worklist` skip the pairs on the do_not_check list (`lib/do_not_check.yaml`, `docs/xsch_skip.md`; change it with `vy tools/do_not_check_ui.py`); rating one file takes its pair off; `--improve FILE` refuses a listed file |
| `vy lib/xsch_rate.py --example` | the example, step by step, with the program's own values |
| `vy lib/xsch_rate.py --debug` | the same, then Python's debugger, stopped in `run` and at `sch_counts`, `layout_counts`, `scores`, `rating` |

In the debugger: `c` goes on to the next stop, `n` runs one line, `unt N` runs on to line N, `p NAME` prints a variable, `q` quits.

## 1. In short

The design rule check of `lib/xsch_items.py --check` says pass or fail: a schematic has faults or it has none. The rating instead asks
**how much** of a file follows each rule, so files can be compared, ranked and followed over time, and the transforms of
`docs/schem_transforms.md` can show that they make a file better. pylint does the same for Python code (`docs/schem_transforms.md`
section 2): it counts messages and gives a mark out of 10.

| Step | What happens | The example, `CMPLX_REG2.sch` |
|---|---|---|
| 1 | The file's type: `sym` for a `.sym`, `bench` for a `TST_*.sch`, `cell` for any other `.sch` (`kind_of`) | cell |
| 2 | Each rule's measurement: how many items it looks at, and how many of them break it (`sch_counts`, `layout_counts`, `sym_counts`) | e.g. loose wire ends: 0 of 74 |
| 3 | Each rule's score: 1 - violations / items, or the aspect curve (`scores`, `aspect_score`) | all 12 rules 1.0; aspect ratio 1.87 |
| 4 | The rating: 10 x the weighted mean of the scores, less 1 point for each fault (`rating`) | 10 x 25.5 / 25.5 - 0 = 10.0 |

**Why a score of 1 - violations / items.** A rule looks at items of one kind (wire ends, ports, signal pins). Dividing by their number
makes a large schematic with 3 loose ends of 1000 score better than a small one with 3 of 10, which matches how much of each drawing is
wrong. It is the formula proposed in `docs/schem_transforms.md` section 7. The other common choice, pylint's, subtracts a fixed amount per
message, which would judge every large drawing harshly.

## 2. What every subroutine does

| Function (line) | In | Out | What it does, and why |
|---|---|---|---|
| `kind_of` (line 23) | a path | `sym`, `bench` or `cell` | the schematic type, which decides the rules that apply |
| `sch_counts` (line 29) | the derived items of a schematic | rule -> (violations, items) | the 9 connectivity rules, from the functions of `lib/xsch_items.py` |
| `points` (line 50) | the derived items | every wire end and instance pin | the drawing's extent (symbol bodies are not read; pins stand for them) |
| `layout_counts` (line 56) | the derived items | rule -> (violations, items), or a ratio | title at the top left, ports in one column, aspect ratio |
| `aspect_score` (line 80) | a ratio | a score 0..1 | 1 in 1.38-1.98, falling linearly to 0 at 0.9 and 3.0 |
| `sym_parts` (line 90) | a symbol's text | box, pins, texts, or None | the parts of a box symbol |
| `sym_counts` (line 105) | a symbol's text | rule -> (violations, items) | the 6 symbol rules of items 7 and 9 |
| `scores` (line 132) | a path and its text | rule -> (score, violations, items) | every rule that applies, scored |
| `rating` (line 151) | the scores | 0..10 or None | the weighted mean, times 10, less 1 point per fault |
| `move_title` (line 163) | a path and its text | the new text, or None | moves the title so the port column is where item 10ii puts it (section 5a) |
| `fix_stubs` (line 194) | a path and its text | the new text, or None | puts back stubs moved off their pins (`lib/xsch_items.py --fix`) |
| `improvements` (line 208) | a path and its text | rating before, steps kept, final text | tries each improvement; keeps it if the rating rises |
| `significant` (line 225) | ratings before and after | True or False | a rise of more than 10 % (designer's rule 2) |
| `netlist` (line 231) | a path, a text, a folder | xschem's SPICE netlist, or None | the check that a change leaves the circuit alone |
| `improve_file` (line 243) | a path, apply | 0 or 1 | lists the improvements; with `--apply` makes them, after the checks |
| `improve_tree` (line 276) | a folder | the files | counts the improvements of a folder; writes nothing in it |
| `rate_file` (line 300) | a path | the rating | prints every rule's score |
| `rate_tree` (line 316) | a folder | the report | rates every file; mean score per rule, mean rating per type, the lowest files |
| `worklist` (line 356) | | the totals | writes the work list `docs/schematic_worklist.md` (section 5b) |
| `auto_change` (line 411) | a path, its text, its scores | text, or '' | the automatic changes that raise a file's rating, for the work list |
| `run` (line 419) | a path | scores, rating | the example chain |
| `main` (line 428) | the command line | | the ways to run it |

## 3. The rules and their scores

18 rules, all those of `docs/schem_rules_inventory.yaml` that can be measured from one file without running xschem or measuring text widths.
Class and weight (section 5): fault 3, symbol 2, layout 1.5, warning 1.

| Rule | Class | Types | Items | A violation |
|---|---|---|---|---|
| `subcircuits-exist` | fault | cell, bench | instances | its symbol is not found |
| `no-detached-stubs` | fault | cell, bench | wire ends | a loose end (`docs/xsch_items.md` 1.2) |
| `no-floating-labels` | fault | cell, bench | labels and ports | floating, with a net named nowhere else (4.3) |
| `label-width-matches-pin` | fault | cell, bench | labels and ports | the wrong net count on a pin (4.6) |
| `ports-reach-instances` | fault | cell | ports | none of its nets reaches an instance pin (4.8) |
| `unique-names` | fault | cell, bench | instances and ports | a name used twice (4.8) |
| `one-name-per-net` | warning | cell, bench | groups of wires | two net names on one group (4.8) |
| `no-zero-wires` | warning | cell, bench | wires | zero length (4.8) |
| `wire-lab-current` | warning | cell, bench | wires | an out-of-date `lab=` (4.7) |
| `title-top-left` | layout | cell, bench | the title | something above the title's line or left of its left end (item 10i) |
| `positive-coordinates` | layout | cell, bench | the drawing | a wire end, pin or the title (its left end, its top 30 above its line) at x < 0 or y < 0 (designer 2026-12-20) |
| `port-column` | layout | cell | ports | not in the column most ports share (item 10ii) |
| `aspect-ratio` | layout | cell, bench | the drawing | scored by its width:height (item 15.1; below) |
| `symbol-has-name-symname` | symbol | sym | @name, @symname | missing (item 6vii) |
| `pin-pitch` | symbol | sym | signal pins | not at the box top + 20g x (k + 1), k = its place in its column from 0 (item 7) |
| `pins-off-edges` | symbol | sym | signal pins | within 10g of the box's top or bottom (item 7) |
| `box-height` | symbol | sym | the box | height other than 20g x (n + 1), n = the longer pin column (item 9i) |
| `supply-pin-corner` | symbol | sym | the VDD,VSS pin | not on the bottom-left corner (item 9iii) |
| `text-size-hierarchy` | symbol | sym | pin labels, @symname | a size other than 0.2 for a pin label, 0.15 for @symname, 0.10 for the VDD,VSS label (item 9vii) |

**Where a rule applies.** The symbol rules apply only to a **digital box symbol**: exactly one box on layer 4, no arcs or polygons
(item 0ii), and a VDD,VSS pin. Items 7 and 9 describe that symbol; an analog symbol such as a resistor (`km_lib/sym/KM_BG_R1.sym`: pins
on the top and bottom, a VSSA pin, no VDD,VSS) is drawn otherwise and is not rated by them. A rule with no items in a file (a cell with no
ports for `port-column`) is left out of that file's rating: there is nothing to judge.

**The aspect ratio.** Width and height are those of the box around every wire end and instance pin, with the title's line (x - 160 to
x + 1020 of `custom_devs/title.sym`). Score 1 from 1.38 to 1.98, the range the layout tools accept (item 15.1; target 1.5-1.86); below 1.38
it falls linearly to 0 at 0.9, above 1.98 to 0 at 3.0. A drawing no wider than the title's line is as narrow as it can be (item 15.1,
small cells), so a ratio above the range does not count against it: `CMPLX_REG2A.sch` has 2.19 and scores 1. The ends 0.9 and 3.0 are
proposed, not the designer's.

**Not measured yet.** Rules that need text widths (`box-width`, `symname-place`, `no-label-collisions`), the netlist (`netlists-at-all`),
cell classes (driver, peripheral: `drivers-never-right-bottom`, `peripherals-under-ports`) or groups (`groups-landscape`,
`largest-group-middle`, the item 15.8 score of SimLib `tools/place.py` `score15()`).

## 4. km_lib, 2026-12-19

`vy lib/xsch_rate.py` (40.4 s; numbers from `out/xsch_rate/report.yaml`): 1600 files rated, 908 cells, 5 benches, 687 digital box symbols.
Mean rating: cells 9.69, benches 9.79, symbols 8.87 (first version). With the fault penalty and layout weight 1.5 of section 5:
cells 9.19, benches 7.05, symbols 8.87. The rule scores below do not depend on either.

| Rule | Mean score | Files conforming fully | Lowest |
|---|---|---|---|
| `subcircuits-exist` | 0.999 | 907 of 910 | `sch/DIG_PLL28.sch` 0.82 |
| `no-detached-stubs` | 0.996 | 852 of 912 | `sch/TM_PDI_DIG10_BU.sch` 0.56 |
| `no-floating-labels` | 0.998 | 908 of 913 | `sch/ADAPT2D.sch` 0.00 |
| `label-width-matches-pin` | 0.998 | 893 of 913 | `sch/KM_ROMPPLN_8X20.sch` 0.13 |
| `ports-reach-instances` | 0.967 | 813 of 907 | `sch/ADAPT2D.sch`, `sch/KM_ROM_MEM.sch` 0.00 |
| `unique-names` | 0.999 | 909 of 913 | `sch/GYR_BH.sch` 0.60 |
| `one-name-per-net` | 1.000 | 900 of 912 | `sch/KM_VCO_OCTBUF.sch` 0.92 |
| `no-zero-wires` | 1.000 | 906 of 912 | `sch/KM_DLY2.sch` 0.98 |
| `wire-lab-current` | 1.000 | 912 of 912 | |
| `title-top-left` | 0.870 | 790 of 908 | `sch/CLA18.sch` 0.00 |
| `port-column` | 0.961 | 790 of 906 | `sch/CLA1.sch` 0.50 |
| `aspect-ratio` | 0.812 | 597 of 908 | `sch/CMPLX_FLTR_CORE3.sch` 0.00 |
| `symbol-has-name-symname` | 1.000 | 687 of 687 | |
| `pin-pitch` | 0.763 | 299 of 687 | `sym/KM_COEFF_MULT4.sym` 0.00 |
| `pins-off-edges` | 0.996 | 679 of 687 | `sym/KM_OSC_CAP1.sym` 0.50 |
| `box-height` | 0.767 | 527 of 687 | `sym/CMPL.sym` 0.00 |
| `supply-pin-corner` | 0.971 | 667 of 687 | `sym/CMPLX_FLTR3D.sym` 0.00 |
| `text-size-hierarchy` | 0.823 | 38 of 687 | `sym/MULT_DIFF2.sym` 0.00 |

Most symbols predate items 7 and 9 (2026-11-27): only 38 of 687 use @symname at 0.15, and 299 the 20g pitch. The lowest-rated cells:
`sch/ADAPT2D.sch` 6.6 (ports only, no instances), `sym/AMP_BEH2.sch` 8.0, `sch/DIG_PLL28.sch` and `sch/DIG_PLL28_VLG.sch` 8.1.

## 5. Open decisions and how the rating is checked

The decisions `docs/schem_transforms.md` section 2 leaves to the designer, with what the program does until they are made:

| Decision | Used now (proposed) |
|---|---|
| The weights | by class: fault 3, symbol 2, layout 1.5, warning 1 (`weights:` in `lib/xsch_rate.yaml`) |
| The aspect curve's ends | 0 at 0.9 and at 3.0 |
| How much a fault costs | 1 point of the rating for each fault (`fault_penalty`; designer 2026-12-19: much more than its fraction of items) |
| Which symbols the symbol rules apply to | digital box symbols with a VDD,VSS pin |
| Whether a low rating only reports, or also blocks a commit | only reports |

**Checks so far.** The reference layouts of item 10, `km_lib/sch/CMPLX_REG2.sch` and `km_lib/sch/CMPLX_REG2A.sch`, both rate 10.0; their
symbol `km_lib/sym/CMPLX_REG2.sym` rates 9.8 (its @symname is 0.2, not 0.15). **Still to do:** the designer ranks about 10 schematics by
quality, and the program's ranking is compared with it by rank correlation (`docs/schem_transforms.md` section 2); the weights are then
chosen so the two agree.

**The fault penalty** (designer 2026-12-19, after the first validation schematic). `km_lib/sch/MTCH4.sch` does not work as drawn: its
input ports are A[3:0] and B[3:0], but its four XNOR gates are labelled A0...A3 and B0...B3 (another net for xschem), and gate X5 has A2
on both inputs where B2 belongs. Scored only by the fraction of its ports (2 of 6 reach nothing: 0.67), the rating was 8.1: two broken
inputs cost 0.9 points. The designer: a fault weighs much more than its fraction of items. So the rating now loses `fault_penalty` = 1
point for each fault, never going below 0: MTCH4 8.1 - 2 = 6.1 (6.4 with the layout weight 1.5 below). km_lib after the change: cells 9.14 (were 9.69), benches 7.01 (9.79;
`sch/TST_ACCUM.sch` has 10 loose wire ends and rates 0), symbols 8.87 (they have no fault rules); 26 of 913 schematics rate 0, among them
the chip-level PLLs with dozens of unconnected ports.

**The layout weight** (designer 2026-12-19, second validation schematic). `km_lib/sch/CNTR8G.sch` has no faults; its port column is
left of the title (ports at x = 120, the title's line from 390 - 160 = 230), which fails `title-top-left` and, because the drawing is
then wider than the title (1310 against 1180; ratio 1310 / 360 = 3.64), `aspect-ratio` too. With layout weight 2 that one cause cost
10 x 2 x 2 / (21 + 3 x 2) = 1.5 points; the designer: it should cost 1.2. Layout weight 1.5 gives 10 x 2 x 1.5 / (21 + 3 x 1.5) = 1.18
(21 = the weights of the six fault rules and three warning rules, 6 x 3 + 3 x 1). CNTR8G rates 8.8, MTCH4 6.4.

## 5a. Simple changes that raise the rating (`--improve`, added 2026-12-19)

The designer (2026-12-19): when rating, find simple changes that improve the rating significantly, and make them. `--improve` tries each
change of `improve: order` in `lib/xsch_rate.yaml` on a copy of the text, each on what the earlier ones left, and keeps it if the rating
rises. The whole is listed if the rating rises by more than 10 % (`min_gain`; the designer's rule 2 of 2026-11-27 in `~/.claude/CLAUDE.md`:
a change only if it improves things by more than 10 %). `--apply` makes it, only after a check: for the title move, xschem's SPICE
netlist (comment lines left out) must be the same before and after; for the stub fix (which joins pins on purpose), the loose wire ends
must become fewer. The old file and both netlists are kept in `out/xsch_rate/improve/NAME.YYYYMMDD-HHMMSS/`; the file is rated again.

| Change | What it does | Why it is safe |
|---|---|---|
| `fix-stubs` | puts back stubs moved off their pins (`lib/xsch_items.py --fix`, `docs/xsch_items.md` 4.5) | the safeguards of 4.5; the loose ends must become fewer |
| `move-title` | moves the title so the top port is at (title x + 20, title y + 120), item 10ii | only the title's record changes; skipped if any wire end or pin lies within 60 below its new line (its texts reach about 30 below it) |

Example, `km_lib/sch/CNTR8G.sch` (the second validation schematic): the top port is VDD,VSS at (120, 60), so the title goes from (390, 70)
to (120 - 20, 60 - 120) = (100, -60); both failed layout rules then pass and the rating goes from 8.8 to 10.0 (a rise of 13.6 %).
Tried on a scratch copy with `--apply`: the netlists before and after were identical.

km_lib (`vy lib/xsch_rate.py --improve`, 94.8 s, 2026-12-19): 12 schematics can be improved significantly, all by the title move;
the stub fix finds nothing to do (its safeguards leave the remaining cases undecided). Largest rises: `sch/KM_DIFF2S.sch`,
`sch/CNTRM8.sch`, `sch/CNTRE8.sch`, `sch/CNTR8G.sch` 8.8 -> 10.0; `sch/MTCH4.sch` 6.4 -> 7.6. A title move that raises a rating by 10 %
or less (most of the 118 cells that fail `title-top-left`) is not listed.

Applied to all 12 on 2026-12-19 (designer: yes; std28_lib commit 8e0e2d63): only the title line of each changed, all 12 SPICE netlists
identical; ratings after: 10.0 for KM_DIFF2S, CNTRM8, CNTRE8, CNTR8G, KM_EMX_4X1; KM_MXB4_3X1 9.9; the others keep their faults.

## 5b. The work list (`--worklist`, added 2026-12-19)

The designer (2026-12-19): a list of the schematics that (a) have a fault, or (b) can most likely be improved, to look at every so often
and know what to work on. `vy lib/xsch_rate.py --worklist` writes it to `docs/schematic_worklist.md` (generated: run it again rather than
editing it), for each library of `worklist: libraries` in `lib/xsch_rate.yaml` (km_lib and km_tb_lib of std28_lib):

- **(a) Faults:** every file with a fault of the design rule check, most faults first, with its faults by rule and its other rules below 1.
- **(b) Rated low, no fault:** files without a fault rated below `worklist: below` (cells and benches 9.0; symbols 6.0, since most
  symbols predate items 7 and 9), lowest first, with the rules that pull them down and any automatic change of section 5a with the rating
  after it (tried only where one can help: the title not at the top left, or loose wire ends).

A lowercase file beside its uppercase twin (km_tb_lib `sch/tst_lgc_gts.sch` beside `sch/TST_LGC_GTS.sch`) is only counted: 174 of the
179 lowercase `tst_*.sch` of km_tb_lib have such a twin; they are old copies whose lowercase symbol names (`diglib28/sym/inv8_1x1.sym`)
mostly no longer exist, so they would fill part (a) with missing symbols. `tst_*.sch` counts as a bench (`kind_of`, any case).

The pairs on the do_not_check list (`docs/xsch_skip.md`; designer 2026-12-20) are not rated; each library's part names them
("Not checked: ...").

First run, 2026-12-19 (66 s): 195 files with faults (km_lib 144, km_tb_lib 51), 200 rated low (km_lib 22, km_tb_lib 178); of the
km_tb_lib benches rated low, 163 can be raised by the title move, from 8.5 to about 9.9.
Applied 2026-12-19 (designer: yes; std28_lib 993174f7): 160 moved (157 now rate 10.0, 3 rate 9.9), all 160 SPICE netlists identical;
the other 3 (TST_CLA16, TST_CLA8, TST_OUT_SLCT) would rise by 10 % or less, so `--improve` left them.

### Every coordinate positive (designer 2026-12-20)

The designer, looking at `km_lib/sch/CNTR8G.sch`: its title was too high and too far left; every title is to be near the top left with
all coordinates positive. CNTR8G was not on the work list because it rated 10.0: `title-top-left` checks only that nothing lies above the
title's line or left of its left end, and the first title move (section 5a) placed the title from the port column alone, at (100, -60),
without looking at the sign. The same move had put many of the 172 titles moved on 2026-12-19 (std28_lib 8e0e2d63, 993174f7, 4a786908)
at negative places.

Fixed in two parts. The rule `positive-coordinates` (layout) fails a cell or bench with a wire end, pin or the title (its left end, its
top 30 above its line) at x < 0 or y < 0; CNTR8G now rates 9.4. The title move now places the title by item 10ii and then shifts the
whole drawing (every wire and instance) so the title sits at (190, 70), as in the reference `km_lib/sch/CMPLX_REG2.sch`; it leaves alone
a file with texts, lines, boxes, polygons or arcs, which it does not shift. Part (b) of the work list now also lists every file failing
`title-top-left` or `positive-coordinates`, whatever its rating (`worklist: always`). Work list of 2026-12-20: 317 files fail
`positive-coordinates`; 268 of them have the automatic move (km_lib 91, km_tb_lib 177), 49 also have a fault and are in part (a).
Applied 2026-12-20 (designer: apply to the 268; std28_lib 1f3e6590). Most rise by less than 10 % (a file rated 9.4 reaches 10.0:
+6.4 %), so the first run, at the usual `min_gain` 0.10, changed only 1 file (`km_tb_lib/sch/TST_SER_LD.sch`); the rest were made with
`--min-gain 0`. All 268 SPICE netlists identical before and after; only wire (N) and instance (C) places changed; afterwards none fails
`title-top-left` or `positive-coordinates`, none has a fault, 199 of the second run's 267 rate 10.0. Work list after it: 194 files with
faults, 150 without; 48 files still have a negative coordinate, all with a fault (part (a)).

## 6. Stepping through the example in the debugger

Start with `vy lib/xsch_rate.py --debug`.

| Where you are | Type | You should see |
|---|---|---|
| `run`, line 421 | `c` | stops in `scores`, line 134 |
| `scores`, line 134 | `c` | stops in `sch_counts`, line 31 |
| `sch_counts`, line 31 | `unt 39` | line 39: everything counted |
| `sch_counts`, line 39 | `p kinds, ends, dead` | `(Counter({'label': 37, 'port': 9, 'instance': 5, 'title': 1}), 74, [])` |
| | `c` | stops in `layout_counts`, line 59 |
| `layout_counts`, line 59 | `unt 76` | line 76: everything measured |
| `layout_counts`, line 76 | `p tx, ty, above, negative, off_column, width, height` | `(190.0, 70.0, 0, 0, 0, 1180.0, 630.0)`: no coordinate negative; ratio 1180 / 630 = 1.87 |
| | `c` | stops in `rating`, line 154 |
| `rating`, line 154 | `unt 159` | line 159 |
| `rating`, line 159 | `p weights` | `[3, 3, 3, 3, 3, 3, 1, 1, 1, 1.5, 1.5, 1.5, 1.5]`: six faults, three warnings, four layout rules |
| | `p round(total, 2), faults` | `(27.0, 0)`: every score 1, so the total is the sum of the weights; no fault; the rating 10 x 27.0 / 27.0 - 0 = 10.0 |
| | `c` | the end |

<!-- output: --example -->
```
The rating of /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CMPLX_REG2.sch, step by step. The names are the program's variables; compare them in the debugger.

sch_counts (line 29): the connectivity rules, from the design rule check
     kinds = Counter({'label': 37, 'port': 9, 'instance': 5, 'title': 1})   how many items of each kind
      ends =           74   wire ends
      dead =           []   ports reaching no instance pin
layout_counts (line 56): the layout rules: where the title is, the port column, the drawing's size
        tx =          190   title x
        ty =           70   title y
     above =            0   1 if the drawing reaches past the title's left end or above it
  off_column =            0   ports not in the column
     width =         1180   drawing width, title included
    height =          630   drawing height
scores (line 132): every rule that applies: (score, violations, items)
      kind =         cell   the schematic type
       out = {'subcircuits-exist': (1.0, 0, 5), 'no-detached-stubs': (1.0, 0, 74), 'no-floating-labels': (1.0, 0, 46), 'label-width-matches-pin': (1.0, 0, 46), 'ports-reach-instances': (1.0, 0, 9), 'unique-names': (1.0, 0, 14), 'one-name-per-net': (1.0, 0, 37), 'no-zero-wires': (1.0, 0, 37), 'wire-lab-current': (1.0, 0, 37), 'title-top-left': (1.0, 0, 1), 'positive-coordinates': (1.0, 0, 1), 'port-column': (1.0, 0, 9), 'aspect-ratio': (1.0, 1.87, 'ratio')}   rule -> (score, violations, items)
rating (line 151): the rating: the weighted mean of the scores, times 10
   weights = [3, 3, 3, 3, 3, 3, 1, 1, 1, 1, 1, 1, 1]   each rule's weight, in the order of the rules

13 rules apply; rating 10.0 of 10.
```

## 7. Words

| Word | Meaning here |
|---|---|
| rule | one entry of `rules:` in `lib/xsch_rate.yaml`, with the id of `docs/schem_rules_inventory.yaml` |
| item | what a rule looks at in one file: wire ends, ports, signal pins, ... |
| violation | an item that breaks the rule |
| score | 1 - violations / items, 0 to 1, for one rule and one file |
| rating | 10 x the weighted mean of a file's scores, less 1 point for each fault, 0 to 10 |
| class | fault, warning, layout or symbol: sets a rule's weight |
| type | cell, bench (`TST_*.sch`) or sym: sets which rules apply |
| box symbol | a symbol with exactly one box on layer 4 and no arcs or polygons (item 0ii) |
| g | one xschem grid unit |
| fault, warning | as in the design rule check, `lib/xsch_items.py --check` (`docs/procedures/xschem_drawing.md` item 13v) |

## 8. Line by line

Every line that is not blank, with what it does.

### 8.1 Description at the top of the file

**1: `"""Rating of xschem schematics and symbols: for each rule of docs/schem_rules_inventory.yaml that a program can measure, a score from`**

The description of the program: what it rates,

**2: `0 to 1 for each file (1 = conforms fully), and a weighted file rating from 0 to 10. Rules, weights and texts: xsch_rate.yaml.`**

the two results (a score per rule, a rating per file) and where its settings are,

**3: `Explained: docs/xsch_rate.md. Run from the project root: no path = rate km_lib; a folder = rate it; files = every rule's score."""`**

this document, and the ways to run it.

### 8.2 Imports and settings

**5: `import argparse, collections, subprocess, sys, time`**

Standard modules: the command line, counting, running xschem, the module search path, the clock.

**6: `from pathlib import Path`**

File paths.

**7: `from string import Template`**

Text templates, for `setTmplt`.

**9: `import yaml`**

Reads `lib/xsch_rate.yaml`.

**11: `lib_dir = Path.cwd() / 'lib'`**

The project's `lib/` folder, from the folder the program is started in (the project root).

**12: `sys.path.insert(0, str(lib_dir))`**

Python looks there first for the modules below.

**13: `import step_by_step as sbs`**

The example and debugger helpers (`docs/step_by_step.md`).

**14: `import xsch_items as xi`**

The derived items and the design rule check (`docs/xsch_items.md`): every connectivity rule is measured with its functions.

**15: `import xsch_parser as xp`**

The schematic parser (`docs/xsch_parser.md`): the records of a symbol, and whether a file can be read.

**16: `import xsch_skip as xs`**

The do_not_check list: pairs not to be checked yet (`lib/xsch_skip.py`, `docs/xsch_skip.md`).

**18: `CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())`**

The settings: `lib/xsch_rate.yaml`, beside the program.

**19: `setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)`**

Fills a text template of the YAML with values.

### 8.3 Schematics

**22: `# ---- schematics ----`**

The functions that measure schematics.

#### `kind_of` (line 23)

**23: `def kind_of(path):`**

The schematic type of a file.

**24: `    """The schematic type of a file (docs/schem_rules_inventory.yaml applies_to): sym, bench (TST_*.sch, any case) or cell."""`**

Its description: the types are those of the inventory's `applies_to`; `tst_*.sch` counts as a bench too.

**25: `    if path.suffix == '.sym': return 'sym'`**

A `.sym` file is a symbol.

**26: `    return 'bench' if path.stem.upper().startswith(CFG['bench_prefix']) else 'cell'`**

A schematic whose name starts with `TST_` (in any case) is a test bench; any other a cell.

#### `sch_counts` (line 29)

**29: `def sch_counts(found):`**

The connectivity rules of one schematic.

**30: `    """Every connectivity rule's (violations, items) for one schematic, from the design rule check of lib/xsch_items.py."""`**

Its description: for each rule, how many items break it and how many items it looks at.

**31: `    insts = found['insts']`**

The instances (ports, labels, the title and the circuit instances).

**32: `    wires = found['wires']`**

The wires.

**33: `    kinds = collections.Counter(i['kind'] for i in insts)`**

How many instances of each kind.

**34: `    alone = xi.floating(found)`**

The pins that touch nothing (`docs/xsch_items.md` 4.3);

**35: `    faults, joined, opens = xi.sort_floating(found, alone)`**

sorted: floating labels and ports with a net named nowhere else (faults), those joined by name, open instance pins.

**36: `    dups = [d for d in xi.duplicates(found) if d[0] != 'label']`**

Names used twice by instances or ports (faults; labels are only a warning and not counted here).

**37: `    dead = [d for d in xi.dead_ports(found) if d[5]]`**

Ports none of whose nets reaches an instance pin (`docs/xsch_items.md` 4.8).

**38: `    ends = 2 * len(wires)`**

Wire ends: two per wire.

**39: `    return {'subcircuits-exist': (len(found['missing']), kinds['instance']),`**

For each rule (violations, items): symbols not found, of the instances;

**40: `            'no-detached-stubs': (len(xi.dangling(found)), ends),`**

loose wire ends, of the wire ends;

**41: `            'no-floating-labels': (len(faults), kinds['label'] + kinds['port']),`**

floating labels and ports, of the labels and ports;

**42: `            'label-width-matches-pin': (len(xi.width_faults(found)), kinds['label'] + kinds['port']),`**

labels of the wrong net count, of the labels and ports;

**43: `            'ports-reach-instances': (len(dead), kinds['port']),`**

ports reaching nothing, of the ports;

**44: `            'one-name-per-net': (len(xi.shorts(found)), len(xi.groups(found))),`**

groups of wires with two net names, of the groups;

**45: `            'unique-names': (len(dups), kinds['instance'] + kinds['port']),`**

duplicate names, of the instances and ports;

**46: `            'no-zero-wires': (len(xi.zero_wires(found)), len(wires)),`**

zero-length wires, of the wires;

**47: `            'wire-lab-current': (len(xi.stale_labs(found)), len(wires))}`**

wires with an out-of-date `lab=`, of the wires.

#### `points` (line 50)

**50: `def points(found):`**

Every point of the drawing that has a place.

**51: `    """Every point of the drawing that has a place: wire ends and instance pins (a symbol's body is not read, so pins stand for it)."""`**

Its description: wire ends and instance pins. A symbol's drawn body is not read, so its pins stand for its extent; a box symbol's pins lie on its box's left and right sides and its VDD,VSS pin on its bottom-left corner, so this is close.

**52: `    pts = [(w[0], w[1]) for w in found['wires']] + [(w[2], w[3]) for w in found['wires']]`**

Both ends of every wire;

**53: `    return pts + [(x, y) for i in found['insts'] if i['kind'] != 'title' for _, x, y in i['pins']]`**

and every pin of every instance but the title (the title's extent is added from the YAML).

#### `layout_counts` (line 56)

**56: `def layout_counts(found):`**

The layout rules of one cell or bench.

**57: `    """The layout rules' (violations, items), or a ratio, for one cell or bench: title at the top left, every coordinate positive (title`**

Its description: the layout rules, now with every coordinate positive

**58: `    included), ports in one column, aspect."""`**

(the title's included).

**59: `    insts = found['insts']`**

The instances (ports, labels, the title and the circuit instances).

**60: `    title = [i for i in insts if i['kind'] == 'title']`**

The title instances;

**61: `    pts = points(found)`**

the points of the drawing (line 50).

**62: `    if len(title) != 1 or not pts: return {}`**

No title, two titles, or an empty drawing: the layout rules do not apply.

**63: `    item = found['items'][title[0]['at']]`**

The title's record in the file;

**64: `    tx, ty = float(item['x']), float(item['y'])`**

its place.

**65: `    left, right = CFG['title']['left'], CFG['title']['right']`**

The title's line runs from x - 160 to x + 1020 (`custom_devs/title.sym`).

**66: `    tol = CFG['title']['tolerance']`**

How far, in grid units, the drawing may reach past it (10).

**67: `    xs = [x for x, _ in pts]`**

Every x,

**68: `    ys = [y for _, y in pts]`**

every y.

**69: `    above = int(min(ys) < ty - tol or min(xs) < tx + left - tol)`**

1 if something lies above the title's line or left of its left end: the title is not at the top left (item 10i).

**70: `    ports = [i['pins'][0][1] for i in insts if i['kind'] == 'port']`**

The x of every port's pin;

**71: `    column = collections.Counter(ports).most_common(1)[0][0] if ports else 0`**

the column: the x most ports share;

**72: `    off_column = sum(1 for x in ports if x != column)`**

the ports not in it (item 10ii).

**73: `    width = max(max(xs), tx + right) - min(min(xs), tx + left)`**

The drawing's width, the title's line included;

**74: `    height = max(ys) - min(min(ys), ty)`**

its height, from the title down.

**75: `    negative = int(min(min(xs), tx + left) < 0 or min(min(ys), ty - CFG['title']['top']) < 0)`**

positive-coordinates is violated if a wire end or pin, or the title's left end, has x < 0, or one of them, or the title's top (30 above its line, `title: top`), has y < 0.

**76: `    return {'title-top-left': (above, 1), 'positive-coordinates': (negative, 1), 'port-column': (off_column, len(ports)),`**

Three counts, one per rule: (violations, items);

**77: `            'aspect-ratio': ('ratio', width / height if height else 0.0, width <= right - left + tol)}`**

the aspect ratio, marked as a ratio, with 1 if the drawing is no wider than the title's line.

#### `aspect_score` (line 80)

**80: `def aspect_score(ratio, title_wide):`**

The score of an aspect ratio.

**81: `    """Score of a width:height ratio: 1 inside the accepted range; falling linearly to 0 at the far limits. A drawing no wider than the`**

Its description: 1 inside the range the layout tools accept, 1.38 to 1.98 (item 15.1);

**82: `    title block is as narrow as it can be, so only a ratio below the range counts against it (xschem_drawing.md item 15.1, small cells)."""`**

a drawing no wider than the title is as narrow as it can be (item 15.1, small cells), so a large ratio does not count against it.

**83: `    a = CFG['aspect']`**

The limits.

**84: `    if a['low'] <= ratio <= a['high']: return 1.0`**

Inside the range: 1.

**85: `    if ratio > a['high']: return 1.0 if title_wide else max(0.0, (a['zero_high'] - ratio) / (a['zero_high'] - a['high']))`**

Too wide: 1 for a drawing only as wide as the title, else falling linearly from 1 at 1.98 to 0 at 3.0.

**86: `    return max(0.0, (ratio - a['zero_low']) / (a['low'] - a['zero_low']))`**

Too tall: falling linearly from 1 at 1.38 to 0 at 0.9.

### 8.4 Symbols

**89: `# ---- symbols ----`**

The functions that measure symbols.

#### `sym_parts` (line 90)

**90: `def sym_parts(text):`**

A box symbol's parts.

**91: `    """A box symbol's parts: its box (x1, y1, x2, y2), its pins (name, x, y), its texts (text, x, y, size). None if it is not a box`**

Its description: the box, the pins, the texts;

**92: `    symbol (exactly one box on layer 4, no arcs or polygons: xschem_drawing.md item 0ii)."""`**

a symbol with more than one box, or with arcs or polygons (a gate shape), is not a box symbol (item 0ii).

**93: `    items = xp.parse(text)`**

The symbol's records.

**94: `    boxes = [i for i in items if i['rec'] == 'B' and i['layer'] == CFG['sym']['box_layer']]`**

Its boxes on layer 4 (the drawn box; pins are boxes on layer 5);

**95: `    shaped = [i for i in items if i['rec'] in ('A', 'P')]`**

its arcs and polygons.

**96: `    if len(boxes) != 1 or shaped: return None`**

Not a box symbol: nothing.

**97: `    b = boxes[0]`**

The box;

**98: `    box = tuple(float(b[k]) for k in ('x1', 'y1', 'x2', 'y2'))`**

its corners.

**99: `    pins = [(xp.attrs(i['prop']).get('name', ''), (float(i['x1']) + float(i['x2'])) / 2, (float(i['y1']) + float(i['y2'])) / 2)`**

Each pin: its name and the centre of its small box,

**100: `            for i in items if i['rec'] == 'B' and i['layer'] == str(CFG['pin_layer'])]`**

for every box on layer 5.

**101: `    texts = [(i['text'], float(i['x']), float(i['y']), float(i['yscale'])) for i in items if i['rec'] == 'T']`**

Each text: what it says, its place and its size.

**102: `    return box, pins, texts`**

The parts.

#### `sym_counts` (line 105)

**105: `def sym_counts(text):`**

The symbol rules of one symbol.

**106: `    """Every symbol rule's (violations, items) for one box symbol (xschem_drawing.md items 7, 9); {} if it is not a box symbol or has`**

Its description: items 7 and 9 describe the digital box symbol,

**107: `    no VDD,VSS pin (items 7 and 9 describe the digital box symbol; analog symbols such as resistors are drawn otherwise)."""`**

so a symbol without a VDD,VSS pin (an analog one, such as a resistor) is not rated by them.

**108: `    parts = sym_parts(text)`**

The parts (line 87).

**109: `    if parts is None: return {}`**

Not a box symbol: no rules apply.

**110: `    (x1, y1, x2, y2), pins, texts = parts`**

The box corners, pins and texts.

**111: `    S = CFG['sym']`**

The numbers of items 7 and 9.

**112: `    supply = [p for p in pins if p[0] == S['supply']]`**

The VDD,VSS pin;

**113: `    if not supply: return {}`**

none: an analog symbol, not rated.

**114: `    signal = [p for p in pins if p[0] != S['supply']]`**

The other pins.

**115: `    sides = [sorted(y for _, x, y in signal if x < x1), sorted(y for _, x, y in signal if x > x2)]`**

The y of the pins left of the box and of those right of it, each column top down.

**116: `    pitch_bad = sum(1 for col in sides for k, y in enumerate(col) if y != y1 + S['pitch'] * (k + 1))`**

Pins not where item 7 puts them: the k-th pin of a column (from 0) at the box top + 20g x (k + 1).

**117: `    edge_bad = sum(1 for _, x, y in signal if y < y1 + S['edge'] or y > y2 - S['edge'])`**

Pins within 10g of the box's top or bottom edge (item 7).

**118: `    n = max(len(c) for c in sides)`**

The longer column.

**119: `    corner_bad = sum(1 for _, x, y in supply if y != y2 or not 0 <= x1 - x <= S['stub'])`**

A VDD,VSS pin not on the box's bottom edge, or not at the end of a stub of at most 10g left of its left edge (item 9iii).

**120: `    names = [t[0] for t in texts]`**

The texts;

**121: `    missing = sum(1 for want in ('@name', '@symname') if want not in names)`**

@name and @symname: how many are missing (item 6vii).

**122: `    pin_names = {p[0] for p in pins}`**

The pin names.

**123: `    want = {t: S['sizes']['symname'] if t[0] == '@symname' else S['sizes']['supply'] if t[0] == S['supply'] else S['sizes']['pin']`**

The size each text should have: @symname 0.15, the VDD,VSS label 0.10, a pin label 0.2 (item 9vii),

**124: `            for t in texts if t[0] in pin_names or t[0] == '@symname'}`**

for the pin labels and @symname.

**125: `    size_bad = sum(1 for t, size in want.items() if abs(t[3] - size) > 1e-6)`**

The texts of another size.

**126: `    return {'symbol-has-name-symname': (missing, 2), 'pin-pitch': (pitch_bad, len(signal)), 'pins-off-edges': (edge_bad, len(signal)),`**

For each rule (violations, items): missing texts, of two; pins off the pitch and pins near an edge, of the signal pins;

**127: `            'box-height': (int(y2 - y1 != S['pitch'] * (n + 1)), 1), 'supply-pin-corner': (corner_bad, len(supply)),`**

a box height other than 20g x (n + 1), of one (item 9i); the VDD,VSS pin off the corner, of one;

**128: `            'text-size-hierarchy': (size_bad, len(want))}`**

texts of the wrong size, of those texts.

### 8.5 The rating

**131: `# ---- rating ----`**

The rating.

#### `scores` (line 132)

**132: `def scores(path, text):`**

Every rule's score for one file.

**133: `    """The score of every rule that applies to the file: rule id -> (score 0..1, violations, items); rules with no items are left out."""`**

Its description.

**134: `    kind = kind_of(path)`**

The schematic type (line 23).

**135: `    if kind == 'sym':`**

A symbol:

**136: `        raw = sym_counts(text)`**

the symbol rules (line 102).

**137: `    else:`**

A schematic:

**138: `        found = xi.derive(text)`**

The derived items (`docs/xsch_items.md`);

**139: `        raw = {**sch_counts(found), **layout_counts(found)}`**

the connectivity rules and the layout rules.

**140: `    out = {}`**

The scores.

**141: `    for rid, rule in CFG['rules'].items():`**

For each rule of the YAML, in its order:

**142: `        if kind not in rule['applies_to'] or rid not in raw: continue`**

skipped if it does not apply to this type, or was not measured;

**143: `        got = raw[rid]`**

its measurement;

**144: `        if got[0] == 'ratio':`**

a ratio:

**145: `            out[rid] = (aspect_score(got[1], got[2]), round(got[1], 2), 'ratio')`**

scored by the aspect curve (line 77);

**146: `        elif got[1]:`**

a count, with at least one item:

**147: `            out[rid] = (max(0.0, 1 - got[0] / got[1]), got[0], got[1])`**

score = 1 - violations / items (`docs/schem_transforms.md` section 7). A rule with no items is left out: there is nothing to judge.

**148: `    return out`**

The scores.

#### `rating` (line 151)

**151: `def rating(rule_scores):`**

A file's rating.

**152: `    """The file rating, 0..10: the weighted mean of its rules' scores (weights in xsch_rate.yaml), times 10, less a fixed penalty for`**

Its description: the weighted mean of the scores, times 10,

**153: `    each fault (designer 2026-12-19: a fault weighs much more than its fraction of items; MTCH4's two unconnected inputs cost 0.9 without it)."""`**

less a fixed penalty for each fault (designer 2026-12-19: a fault weighs much more than its fraction of items).

**154: `    rules = CFG['rules']`**

The rules;

**155: `    weights = [CFG['weights'][rules[rid]['class']] for rid in rule_scores]`**

each scored rule's weight, from its class: fault 3, symbol 2, layout 1.5, warning 1 (proposed, section 5).

**156: `    total = sum(w * s[0] for w, s in zip(weights, rule_scores.values()))`**

The weighted sum of the scores;

**157: `    faults = sum(s[1] for rid, s in rule_scores.items() if rules[rid]['class'] == 'fault')`**

the faults: the violations of the rules of class fault;

**158: `    mean = 10 * total / sum(weights) if weights else None`**

the weighted mean, times 10 (no rule: no rating);

**159: `    return None if mean is None else max(0.0, mean - CFG['fault_penalty'] * faults)`**

less 1 point (`fault_penalty`) for each fault, but not below 0.

### 8.6 Improvements

**162: `# ---- improvements ----`**

The simple changes that raise a file's rating (section 5a).

#### `move_title` (line 163)

**163: `def move_title(path, text):`**

Moves the title to where item 10ii puts it.

**164: `    """The text with the title where item 10ii puts it from the port column (the first, top, port at (title x + 20, title y + 120)), and`**

Its description: the title placed from the port column as item 10ii puts it,

**165: `    then the whole drawing shifted so the title is at title_at, (190, 70) as in the reference CMPLX_REG2: near the top left with every`**

then the whole drawing shifted so the title sits at (190, 70), as in the reference CMPLX_REG2,

**166: `    coordinate positive (designer 2026-12-20; the first version left CNTR8G's title at (100, -60)). None if there is no title or port,`**

so every coordinate is positive (the first version left CNTR8G's title at (100, -60));

**167: `    nothing would change, a wire end or pin would lie in the band the title's texts take (title_clear below its line), or the file has a`**

None when it cannot help or the title's band is not clear,

**168: `    record other than wires and instances (texts, lines, boxes, polygons, arcs: not shifted here). Only places change: the netlist cannot."""`**

or the file holds texts, lines, boxes, polygons or arcs (not shifted here); only places change, so the netlist cannot.

**169: `    found = xi.derive(text)`**

The derived items (`docs/xsch_items.md`);

**170: `    items = found['items']`**

The file's records;

**171: `    titles = [i for i in found['insts'] if i['kind'] == 'title']`**

the title instances;

**172: `    ports = [items[i['at']] for i in found['insts'] if i['kind'] == 'port']`**

the ports' records (their place is the instance's place in the file).

**173: `    if len(titles) != 1 or not ports: return None`**

Not exactly one title, or no port: nothing to do.

**174: `    column = collections.Counter(float(r['x']) for r in ports).most_common(1)[0][0]`**

The port column: the x most ports share;

**175: `    top = min(float(r['y']) for r in ports if float(r['x']) == column)`**

its top port's y.

**176: `    n = titles[0]['at']`**

The title's record.

**177: `    dx = column - CFG['improve']['title_dx'] - float(items[n]['x'])`**

How far to move it: to x = column - 20,

**178: `    dy = top - CFG['improve']['title_dy'] - float(items[n]['y'])`**

and y = top - 120.

**179: `    tx, ty = float(items[n]['x']) + dx, float(items[n]['y']) + dy`**

Its new place.

**180: `    band = [(x, y) for x, y in points(found) if ty - CFG['title']['tolerance'] <= y < ty + CFG['improve']['title_clear']`**

The wire ends and pins (`points`, line 50) in the band its line and texts would take: from 10 above its line to 60 below it,

**181: `            and tx + CFG['title']['left'] <= x <= tx + CFG['title']['right']]`**

between its line's ends (x - 160 to x + 1020).

**182: `    if band: return None`**

Anything there: the move is not made.

**183: `    if any(i['rec'] in ('T', 'L', 'B', 'P', 'A') for i in items): return None`**

A text, line, box, polygon or arc: left alone (`xi.shifted` moves only wires and instances).

**184: `    ax, ay = CFG['improve']['title_at']`**

Where the title goes: (190, 70) (`improve: title_at`).

**185: `    ex, ey = ax - tx, ay - ty`**

The shift of the whole drawing that takes the title from its item-10ii place there.

**186: `    if (dx, dy, ex, ey) == (0, 0, 0, 0): return None`**

Nothing to move: None.

**187: `    raws = [i['raw'] for i in items]`**

The records' texts;

**188: `    for k, item in enumerate(items):`**

Every wire and instance

**189: `        if item['rec'] in ('N', 'C'): raws[k] = xi.shifted(raws[k], item['rec'], ex, ey, item)`**

is shifted by (ex, ey): connections are kept since everything moves together;

**190: `    raws[n] = xi.shifted(items[n]['raw'], 'C', ax - float(items[n]['x']), ay - float(items[n]['y']), items[n])`**

the title goes to (190, 70) from its old place.

**191: `    return ''.join(raws)`**

the new text of the file.

#### `fix_stubs` (line 194)

**194: `def fix_stubs(path, text):`**

Puts back the stubs moved off their pins.

**195: `    """The text with the stubs moved off their pins put back (lib/xsch_items.py --fix, docs/xsch_items.md 4.5, with its safeguards).`**

Its description: the same moves as `lib/xsch_items.py --fix` (`docs/xsch_items.md` 4.5), with its safeguards;

**196: `    None if there is none. It changes connectivity on purpose: the pins are joined again."""`**

unlike the title move it changes the netlist on purpose: the pins are joined again.

**197: `    found = xi.derive(text)`**

The derived items (`docs/xsch_items.md`);

**198: `    moves, unsure = xi.stub_moves(found, xi.dangling(found), xi.floating(found))`**

the stub moves, from the loose wire ends and the floating pins (the undecided ones are left alone);

**199: `    moves, whole = xi.whole_moves(found, moves)`**

those that are really one instance moved off its stubs.

**200: `    if not moves and not whole: return None`**

None: nothing to do.

**201: `    return xi.apply_moves(found, moves, whole)`**

The new text of the file, with the moves made.

**204: `IMPROVE = {'move-title': move_title, 'fix-stubs': fix_stubs}`**

The improvements by name, as `order:` in the YAML names them.

**205: `MIN_GAIN = [CFG['improve']['min_gain']]    # --min-gain changes it for one run`**

The share the rating must rise by (0.10, the designer's rule 2); `--min-gain` changes it for one run.

#### `improvements` (line 208)

**208: `def improvements(path, text):`**

Tries every improvement on one file.

**209: `    """Each improvement of xsch_rate.yaml tried in turn, each on the text the earlier ones left; kept if it raises the rating. Returns the`**

Its description: the improvements are tried in the YAML's order, each on the text the earlier ones left, and kept only if the rating rises;

**210: `    rating before, the steps kept (name, rating after it), and the final text."""`**

it returns the rating before, the steps kept and the final text.

**211: `    before = rating(scores(path, text)) if kind_of(path) != 'sym' else None`**

The rating now (symbols have no improvements yet).

**212: `    if before is None: return None, [], text`**

No rating: nothing to improve.

**213: `    steps = []`**

The steps kept.

**214: `    now, mark = text, before`**

The text and rating so far.

**215: `    for name in CFG['improve']['order']:`**

For each improvement (stub fix first, then the title move):

**216: `        new = IMPROVE[name](path, now)`**

the text it would give;

**217: `        if new is None or xp.verdict(new)[0] in ('foreign', 'unsupported', 'error'): continue`**

nothing to do, or a text the parser cannot read: skipped;

**218: `        after = rating(scores(path, new))`**

the rating it would give;

**219: `        if after is None or after <= mark: continue`**

not higher: skipped;

**220: `        steps.append((name, after))`**

higher: kept,

**221: `        now, mark = new, after`**

and the next one starts from it.

**222: `    return before, steps, now`**

The rating before, the steps, the final text.

#### `significant` (line 225)

**225: `def significant(before, after):`**

Whether a rise is worth making.

**226: `    """Worth making: the rating rises by more than the share of xsch_rate.yaml (designer's rule 2 of 2026-11-27: a change only if it`**

Its description: the designer's rule 2 of 2026-11-27 (`~/.claude/CLAUDE.md`): a change only if it improves things by more than 10 %;

**227: `    improves things by more than 10 %). From a rating of 0 any rise counts."""`**

from a rating of 0 any rise counts.

**228: `    return after > before * (1 + MIN_GAIN[0]) if before > 0 else after > 0`**

Significant: after > before × (1 + 0.10); from 0, any rise.

#### `netlist` (line 231)

**231: `def netlist(path, text, folder):`**

xschem's netlist of a text.

**232: `    """xschem's SPICE netlist of the text, comment lines left out (the text is first written as folder/NAME.sch, NAME = the cell's;`**

Its description: the text is written as a file of the cell's name, so the netlist's subcircuit has the cell's name;

**233: `    absolute paths, since xschem runs from lib_root). None if xschem wrote none: then nothing is changed."""`**

absolute paths, because xschem runs from std28_lib (a relative path once made it write nothing, and two missing netlists compared equal).

**234: `    folder = folder.resolve()`**

The folder as an absolute path;

**235: `    folder.mkdir(parents=True, exist_ok=True)`**

made if missing.

**236: `    sch = folder / path.name`**

The file to netlist;

**237: `    sch.write_text(text, errors='surrogateescape')`**

written.

**238: `    subprocess.run(['xschem', '-q', '-x', '-n', '-s', '-o', str(folder), str(sch)], cwd=CFG['lib_root'], capture_output=True, timeout=120)`**

xschem netlists it (`-n -s`: SPICE netlist; `-x`: no window; `-o`: into the folder), from std28_lib so the symbols are found.

**239: `    out = folder / (path.stem + '.spice')`**

The netlist file;

**240: `    return [l for l in out.read_text(errors='replace').splitlines() if not l.startswith('**')] if out.exists() else None`**

its lines without the `**` comments (they name the file and the date); None if there is none.

#### `improve_file` (line 243)

**243: `def improve_file(path, apply):`**

One schematic's improvements, listed or made.

**244: `    """List the improvements of one schematic that raise its rating significantly; with apply, make them: the netlist must stay the same`**

Its description: with `--apply`, the change is made only if the netlist stays the same (title move),

**245: `    (move-title) or every moved stub's pin must be joined again (fix-stubs); the old file is kept; the file is rated again."""`**

or the loose ends become fewer (stub fix); the old file is kept and the file rated again.

**246: `    T = CFG['texts']`**

The texts.

**247: `    text = path.read_text(errors='surrogateescape')`**

The file (bytes that are not UTF-8 kept as they are).

**248: `    before, steps, new = improvements(path, text)`**

The improvements (line 208).

**249: `    if not steps or not significant(before, steps[-1][1]):`**

None, or not significant:

**250: `        print(setTmplt(T['improve_none'], dict(file=path, rating='-' if before is None else f'{before:.1f}')))`**

said so;

**251: `        return 0`**

done.

**252: `    print(setTmplt(T['improve_head'], dict(file=path, before=f'{before:.1f}', after=f'{steps[-1][1]:.1f}')))`**

The rating before and after,

**253: `    for name, after in steps: print(setTmplt(T['improve_step'], dict(name=name, after=f'{after:.1f}', what=CFG['improve']['what'][name])))`**

and each step with the rating after it.

**254: `    if not apply: return 1`**

Without `--apply`: only listed.

**255: `    stamp = time.strftime('%Y%m%d-%H%M%S')`**

The date and time,

**256: `    work = Path(CFG['improve']['folder']) / f'{path.stem}.{stamp}'`**

for the work folder `out/xsch_rate/improve/NAME.YYYYMMDD-HHMMSS/`.

**257: `    names = [name for name, _ in steps]`**

The steps' names.

**258: `    old_net = netlist(path, text, work / 'before')`**

The netlist before

**259: `    new_net = netlist(path, new, work / 'after')`**

and after.

**260: `    if old_net is None or new_net is None or ('fix-stubs' not in names and old_net != new_net):`**

Either missing, or (with no stub fix) different:

**261: `        print(setTmplt(T['improve_netlist'], dict(file=path, work=work)))`**

nothing is changed; the files stay in the work folder to look at;

**262: `        return 1`**

1: not done.

**263: `    if 'fix-stubs' in names:`**

With a stub fix (the netlist changes on purpose):

**264: `        if len(xi.dangling(xi.derive(new))) >= len(xi.dangling(xi.derive(text))):`**

the loose wire ends must become fewer;

**265: `            print(setTmplt(T['improve_netlist'], dict(file=path, work=work)))`**

nothing is changed; the files stay in the work folder to look at;

**266: `            return 1`**

1: not done.

**267: `    keep = work / 'old' / path.name`**

The old file is kept in the work folder,

**268: `    keep.parent.mkdir(parents=True, exist_ok=True)`**

(its folder made)

**269: `    keep.write_text(text, errors='surrogateescape')`**

written there;

**270: `    path.write_text(new, errors='surrogateescape')`**

the new text written to the file.

**271: `    print(setTmplt(T['improve_done'], dict(file=path, keep=keep)))`**

Said so, with where the old file is.

**272: `    rate_file(path)`**

The file rated again (line 300).

**273: `    return 0`**

done.

#### `improve_tree` (line 276)

**276: `def improve_tree(root):`**

Counts the improvements of a whole folder.

**277: `    """Count the schematics under root with significant improvements, by improvement; nothing is written. Report: out/xsch_rate/improve.yaml."""`**

Its description: nothing in the folder is written; the report is `out/xsch_rate/improve.yaml`.

**278: `    T = CFG['texts']`**

The texts.

**279: `    t0 = time.time()`**

The start time.

**280: `    found = []`**

The files with a significant improvement.

**281: `    skip = xs.refresh()`**

The do_not_check list, first brought up to date: pairs being developed (uncommitted in std28_lib) are added (`docs/xsch_skip.md` section 3).

**282: `    for path in sorted(root.rglob('*.sch')):`**

For each schematic:

**283: `        if xs.skipped(path, skip): continue`**

A file whose pair is on the do_not_check list: skipped.

**284: `        text = path.read_text(errors='surrogateescape')`**

The file (bytes that are not UTF-8 kept as they are).

**285: `        if xp.verdict(text)[0] in ('foreign', 'unsupported', 'error'): continue`**

skipped if the parser cannot read it;

**286: `        before, steps, _ = improvements(path, text)`**

its improvements;

**287: `        if steps and significant(before, steps[-1][1]):`**

significant:

**288: `            found.append((round(steps[-1][1] - before, 2), round(before, 2), [n for n, _ in steps], str(path.relative_to(root))))`**

noted: the rise, the rating before, the steps, the file.

**289: `    by = collections.Counter(n for *_, names, _ in found for n in names)`**

How many files each improvement helps.

**290: `    print(setTmplt(T['improve_tree'], dict(files=len(found), root=root, secs=f'{time.time() - t0:.1f}', by=dict(by))))`**

The totals.

**291: `    report = Path(CFG['improve']['report'])`**

The report file;

**292: `    report.parent.mkdir(parents=True, exist_ok=True)`**

its folder made if missing;

**293: `    report.write_text(yaml.safe_dump(dict(root=str(root), files=len(found), by_improvement=dict(by),`**

written: the folder, the files, the count by improvement,

**294: `                                          largest=[f'+{g:4.1f} from {b:4.1f}  {"+".join(n)}  {name}' for g, b, n, name in sorted(found, reverse=True)]),`**

and every file, the largest rise first;

**295: `                                     sort_keys=False))`**

(keys in this order).

**296: `    print(setTmplt(T['tree_end'], dict(report=report)))`**

Where it is.

**297: `    return found`**

The files.

### 8.7 One file, one folder

#### `rate_file` (line 300)

**300: `def rate_file(path):`**

One file, every rule shown.

**301: `    """Print every rule's score for one file and its rating; return the rating."""`**

Its description.

**302: `    T = CFG['texts']`**

The texts.

**303: `    text = path.read_text(errors='surrogateescape')`**

The file (bytes that are not UTF-8 kept as they are).

**304: `    if xp.verdict(text)[0] in ('foreign', 'unsupported', 'error'):`**

One the parser cannot read:

**305: `        print(setTmplt(T['unread'], dict(file=path)))`**

said so,

**306: `        return None`**

and not rated.

**307: `    got = scores(path, text)`**

The scores (line 129);

**308: `    mark = rating(got)`**

the rating (line 148).

**309: `    print(setTmplt(T['file_head'], dict(file=path, kind=kind_of(path), rating='-' if mark is None else f'{mark:.1f}', rules=len(got))))`**

The heading: file, type, rating, how many rules.

**310: `    for rid, (score, bad, items) in got.items():`**

For each rule:

**311: `        what = setTmplt(T['ratio'], dict(ratio=bad)) if items == 'ratio' else setTmplt(T['count'], dict(bad=bad, items=items))`**

what was measured: the ratio, or 'violations of items';

**312: `        print(setTmplt(T['file_rule'], dict(rule=rid, score=f'{score:.2f}', what=what, text=CFG['rules'][rid]['text'])))`**

a line: score, rule, measurement, the rule's text.

**313: `    return mark`**

The rating.

#### `rate_tree` (line 316)

**316: `def rate_tree(root):`**

A whole folder.

**317: `    """Rate every .sch and .sym under root; print each rule's mean score and the worst files; write the report."""`**

Its description.

**318: `    T = CFG['texts']`**

The texts.

**319: `    t0 = time.time()`**

The start time.

**320: `    every = sorted(p for p in list(root.rglob('*.sch')) + list(root.rglob('*.sym')) if p.is_file())`**

Every schematic and symbol under the folder, sorted;

**321: `    skip = xs.refresh()`**

The do_not_check list, first brought up to date: pairs being developed (uncommitted in std28_lib) are added (`docs/xsch_skip.md` section 3).

**322: `    files = [p for p in every if not xs.skipped(p, skip)]`**

those whose pair is not on the do_not_check list are checked;

**323: `    held = {xs.key_of(p) for p in every if xs.skipped(p, skip)}`**

the pairs skipped (a schematic and its symbol count once),

**324: `    print(setTmplt(xs.CFG['texts']['skipped'], dict(n=len(held))))`**

and how many, on the screen.

**325: `    per_rule = collections.defaultdict(list)`**

Each rule's (score, file) list.

**326: `    marks = []`**

Each file's (rating, type, file).

**327: `    for path in files:`**

For each file:

**328: `        text = path.read_text(errors='surrogateescape')`**

The file (bytes that are not UTF-8 kept as they are).

**329: `        if xp.verdict(text)[0] in ('foreign', 'unsupported', 'error'): continue`**

skipped if the parser cannot read it;

**330: `        got = scores(path, text)`**

The scores (line 129);

**331: `        for rid, (score, _, _) in got.items(): per_rule[rid].append((score, str(path.relative_to(root))))`**

each score noted under its rule;

**332: `        mark = rating(got)`**

the rating (line 148).

**333: `        if mark is not None: marks.append((mark, kind_of(path), str(path.relative_to(root))))`**

the rating noted, if any rule applied.

**334: `    print(setTmplt(T['tree_head'], dict(files=len(marks), root=root, secs=f'{time.time() - t0:.1f}')))`**

The heading: files rated, folder, time.

**335: `    rules = {}`**

The report's part for the rules.

**336: `    for rid in CFG['rules']:`**

For each rule:

**337: `        got = per_rule.get(rid, [])`**

its scores;

**338: `        if not got: continue`**

none: left out;

**339: `        mean = sum(s for s, _ in got) / len(got)`**

the mean score;

**340: `        full = sum(1 for s, _ in got if s == 1.0)`**

the files that conform fully;

**341: `        print(setTmplt(T['tree_rule'], dict(rule=rid, mean=f'{mean:.3f}', full=full, files=len(got))))`**

a line;

**342: `        rules[rid] = dict(mean=round(mean, 4), files=len(got), conforming=full,`**

in the report: the mean, files, conforming files,

**343: `                          worst=[f'{s:.2f}  {name}' for s, name in sorted(got)[:CFG['report_files']]])`**

and the 20 lowest scores with their files.

**344: `    by_kind = {k: sorted(m for m in marks if m[1] == k) for k in ('cell', 'bench', 'sym')}`**

The ratings by type, lowest first.

**345: `    out = dict(root=str(root), rated=len(marks), seconds=round(time.time() - t0, 1), rules=rules,`**

The report: folder, files rated, time, the rules,

**346: `               mean_rating={k: round(sum(m[0] for m in v) / len(v), 2) for k, v in by_kind.items() if v},`**

the mean rating of each type,

**347: `               lowest={k: [f'{m[0]:4.1f}  {m[2]}' for m in v[:CFG['report_files']]] for k, v in by_kind.items() if v})`**

and the 20 lowest-rated files of each type.

**348: `    for k, v in out['mean_rating'].items(): print(setTmplt(T['tree_kind'], dict(kind=CFG['kind_names'][k], mean=v, files=len(by_kind[k]))))`**

A line per type: its mean rating.

**349: `    report = Path(CFG['report'])`**

The report file, `out/xsch_rate/report.yaml`;

**350: `    report.parent.mkdir(parents=True, exist_ok=True)`**

its folder made if missing;

**351: `    report.write_text(yaml.safe_dump(out, sort_keys=False))`**

written.

**352: `    print(setTmplt(T['tree_end'], dict(report=report)))`**

Where it is.

**353: `    return out`**

The scores.

#### `worklist` (line 356)

**356: `def worklist():`**

Writes the work list, `docs/schematic_worklist.md` (section 5b).

**357: `    """The work list (designer 2026-12-19): for each library of worklist: in xsch_rate.yaml, (a) every schematic with a fault, most faults`**

Its description: for each library, (a) every file with a fault, most faults first,

**358: `    first, (b) the files without a fault rated below the thresholds, or with an automatic change (--improve) that raises them, or failing a`**

(b) the files without a fault rated below the thresholds, or with an automatic change that raises them, or failing

**359: `    rule of worklist: always (title at the top left, every coordinate positive), lowest first.`**

title-top-left or positive-coordinates, lowest first;

**360: `    A lowercase file with an uppercase twin (km_tb_lib tst_lgc_gts.sch beside TST_LGC_GTS.sch: old copies) is only counted.`**

old lowercase copies beside an uppercase twin are only counted;

**361: `    Written as Markdown to worklist: file, from the templates of the YAML; meant to be looked at every so often."""`**

written as Markdown from the YAML's templates, to be looked at every so often.

**362: `    W = CFG['worklist']`**

The work list's settings;

**363: `    T = W['texts']`**

its templates.

**364: `    t0 = time.time()`**

The start time.

**365: `    parts = []`**

One part of the list per library.

**366: `    totals = collections.Counter()`**

The totals over the libraries.

**367: `    skip = xs.refresh()`**

The do_not_check list, first brought up to date: pairs being developed (uncommitted in std28_lib) are added (`docs/xsch_skip.md` section 3).

**368: `    for lib in W['libraries']:`**

For each library (km_lib, km_tb_lib):

**369: `        root = Path(CFG['lib_root']) / lib`**

its folder under std28_lib;

**370: `        faults, low, twins, held = [], [], 0, set()`**

the files with faults, those to improve, the old lowercase copies counted, and the pairs on the do_not_check list.

**371: `        for path in sorted(list(root.rglob('*.sch')) + list(root.rglob('*.sym'))):`**

For each schematic and symbol:

**372: `            if path.stem.islower() and path.with_name(path.stem.upper() + path.suffix).exists():`**

a lowercase file beside its uppercase twin (`tst_lgc_gts.sch`, `TST_LGC_GTS.sch`):

**373: `                twins += 1`**

counted,

**374: `                continue`**

and not rated.

**375: `            if xs.skipped(path, skip):`**

A file whose pair is on the do_not_check list:

**376: `                held.add(xs.key_of(path))`**

its pair is named under the library's heading,

**377: `                continue`**

and not rated.

**378: `            text = path.read_text(errors='surrogateescape')`**

The file (bytes that are not UTF-8 kept as they are).

**379: `            if xp.verdict(text)[0] in ('foreign', 'unsupported', 'error'): continue`**

skipped if the parser cannot read it;

**380: `            got = scores(path, text)`**

The scores (line 129);

**381: `            mark = rating(got)`**

the rating (line 148).

**382: `            if mark is None: continue`**

No rule applies (an analog symbol): left out.

**383: `            kind = kind_of(path)`**

The schematic type (line 23).

**384: `            name = str(path.relative_to(root))`**

Its name under the library.

**385: `            by_rule = {rid: s[1] for rid, s in got.items() if CFG['rules'][rid]['class'] == 'fault' and s[1]}`**

Its faults by rule: the violations of each fault rule that has any;

**386: `            weak = ', '.join(f'{rid} {int(s[0] * 100) / 100:.2f}' for rid, s in got.items() if s[0] < 1 and rid not in by_rule)`**

the other rules below 1, with their scores rounded down (so 0.996 shows as 0.99, not 1.00).

**387: `            if by_rule:`**

With a fault:

**388: `                faults.append((sum(by_rule.values()), mark, name, kind, ', '.join(f'{rid} {n}' for rid, n in by_rule.items()), weak))`**

listed in (a): the number of faults, rating, file, type, faults by rule, other rules;

**389: `            elif mark < 10:`**

Without a fault and below 10:

**390: `                auto = auto_change(path, text, got)`**

its automatic changes (`auto_change`);

**391: `                placed = all(got.get(rid, (1,))[0] == 1 for rid in W['always'])`**

whether it passes title-top-left and positive-coordinates (`worklist: always`);

**392: `                if mark < W['below'][kind] or auto or not placed: low.append((mark, name, kind, weak, auto))`**

listed in (b) if rated below the threshold of its type (cell and bench 9.0, symbol 6.0), or a change helps, or the title is misplaced.

**393: `        faults.sort(key=lambda f: (-f[0], f[1], f[2]))`**

(a): most faults first, then lowest rating, then name;

**394: `        low.sort()`**

(b): lowest rating first.

**395: `        totals['faults'] += len(faults)`**

Added to the totals.

**396: `        totals['low'] += len(low)`**

(continued)

**397: `        rows_a = [setTmplt(T['fault_row'], dict(n=n, rating=f'{m:.1f}', file=f, kind=k, rules=r, other=o or '-')) for n, m, f, k, r, o in faults]`**

The rows of table (a);

**398: `        rows_b = [setTmplt(T['low_row'], dict(rating=f'{m:.1f}', file=f, kind=k, rules=w or '-', auto=a or '-')) for m, f, k, w, a in low]`**

of table (b).

**399: `        not_checked = ', '.join(setTmplt(T['held_name'], dict(name=k.split('/')[1])) for k in sorted(held)) or T['nobody']`**

The names of the pairs not checked, for the line "Not checked: ..." (or "none").

**400: `        parts.append(setTmplt(T['library'], dict(lib=lib, n_faults=len(faults), n_low=len(low), twins=twins, held=len(held), not_checked=not_checked,`**

The library's part: its heading, counts, the pairs not checked,

**401: `                                                 below_cell=W['below']['cell'],`**

thresholds,

**402: `                                                 below_sym=W['below']['sym'],`**

(continued)

**403: `                                                 faults='\n'.join(rows_a) or T['none'], low='\n'.join(rows_b) or T['none'])))`**

and the two tables (a row 'none' if empty).

**404: `    out = setTmplt(T['head'], dict(date=time.strftime('%Y-%m-%d'), secs=f'{time.time() - t0:.0f}', libs=', '.join(W['libraries']),`**

The list: its head (date, time taken, libraries, totals),

**405: `                                   n_faults=totals['faults'], n_low=totals['low'])) + ''.join(parts)`**

then each library's part.

**406: `    Path(W['file']).write_text(out)`**

Written to `docs/schematic_worklist.md`.

**407: `    print(setTmplt(CFG['texts']['worklist_done'], dict(file=W['file'], n_faults=totals['faults'], n_low=totals['low'], secs=f'{time.time() - t0:.0f}')))`**

Said so, with the totals.

**408: `    return totals`**

The totals.

#### `auto_change` (line 411)

**411: `def auto_change(path, text, got):`**

The automatic changes for one file, as text.

**412: `    """The automatic changes (--improve) that raise a file's rating, as text ('move-title -> 9.9'), or ''. Tried only where one can help:`**

Its description: the changes of `--improve` that raise the rating, with the rating after each;

**413: `    the title not at the top left, a negative coordinate, or loose wire ends."""`**

tried only where one can help, to save time.

**414: `    if not any(got.get(rid, (1,))[0] < 1 for rid in ('title-top-left', 'positive-coordinates', 'no-detached-stubs')): return ''`**

Title at the top left, every coordinate positive and no loose wire end: no change can help.

**415: `    before, steps, _ = improvements(path, text)`**

its improvements;

**416: `    return ', '.join(f'{name} -> {after:.1f}' for name, after in steps)`**

Each step kept, with the rating after it.

### 8.8 The example chain

#### `run` (line 419)

**419: `def run(path):`**

The example chain.

**420: `    """The example chain for one file: its rules' scores and its rating."""`**

Its description.

**421: `    text = path.read_text(errors='surrogateescape')`**

The file (bytes that are not UTF-8 kept as they are).

**422: `    got = scores(path, text)`**

The scores (line 129);

**423: `    mark = rating(got)`**

the rating (line 148).

**424: `    return got, mark`**

The scores and the rating.

### 8.9 The program

**427: `# ---- the program ----`**

The command line.

#### `main` (line 428)

**428: `def main():`**

The ways to run the program.

**429: `    """No path or a folder: rate every file. Files: every rule's score. --example / --debug: the example, step by step."""`**

Its description.

**430: `    ap = argparse.ArgumentParser(description='Rating of xschem schematics and symbols: docs/xsch_rate.md')`**

The command line;

**431: `    ap.add_argument('paths', nargs='*', help='.sch or .sym files: every rule score and the rating; a folder: rate everything in it '`**

files or folders to rate,

**432: `                                             '(default: the library of xsch_rate.yaml); a relative file not found is looked for under lib_root')`**

(continued)

**433: `    ap.add_argument('--improve', action='store_true', help='list the simple changes that raise the rating significantly (a folder: count them)')`**

`--improve`: list the simple changes that raise the rating significantly (a folder: count them),

**434: `    ap.add_argument('--apply', action='store_true', help='with --improve and files: make those changes (netlist checked, old file kept)')`**

`--apply`: make them.

**435: `    ap.add_argument('--min-gain', type=float, help='with --improve: the share the rating must rise by, for this run (default: the YAML\'s 0.10)')`**

`--min-gain`: the share the rating must rise by, for this run only.

**436: `    ap.add_argument('--worklist', action='store_true', help='write the work list: schematics with faults, and those rated low (docs/schematic_worklist.md)')`**

`--worklist`: write the work list.

**437: `    ap.add_argument('--example', action='store_true', help="print every step for the YAML's example file")`**

`--example`: the example's steps,

**438: `    ap.add_argument('--debug', action='store_true', help='then step through it in the debugger')`**

`--debug`: then the debugger,

**439: `    ap.add_argument('--stops', default=','.join(CFG['example']['stops']), help='functions to stop in, separated by commas')`**

`--stops`: the functions it stops in (default: the YAML's).

**440: `    a = ap.parse_args()`**

Read it.

**441: `    if a.worklist: return worklist()`**

`--worklist`: the work list, and done.

**442: `    if a.example or a.debug:`**

The example:

**443: `        path = Path(CFG['example']['file'])`**

its file, `km_lib/sch/CMPLX_REG2.sch` (a reference layout of item 10);

**444: `        stops = [s for s in a.stops.split(',') if s]`**

the stops;

**445: `        got, mark = run(path)`**

rated once,

**446: `        end = dict(rules=len(got), rating=f'{mark:.1f}')`**

for the closing line;

**447: `        sbs.show_example(__file__, run, path, CFG, dict(file=path), end)`**

every step printed with the program's own values;

**448: `        if a.debug: sbs.debug(__file__, run, path, stops, CFG['texts']['debug_head'])`**

then, with `--debug`, the debugger.

**449: `        return`**

Done.

**450: `    paths = [Path(p) for p in a.paths] or [Path(CFG['library'])]`**

The paths given, or km_lib;

**451: `    paths = [p if p.exists() or p.is_absolute() else Path(CFG['lib_root']) / p for p in paths]`**

a relative path not found here is looked for under std28_lib.

**452: `    if a.min_gain is not None: MIN_GAIN[0] = a.min_gain`**

`--min-gain` given: used for this run.

**453: `    if a.improve:`**

`--improve`:

**454: `        for p in paths:`**

For each:

**455: `            if p.is_dir(): improve_tree(p)`**

a folder: counted (line 276);

**456: `            elif not p.exists(): print(setTmplt(CFG['texts']['nofile'], dict(file=p)))`**

A file that does not exist: said so.

**457: `            elif xs.skipped(p, xs.load()): print(setTmplt(CFG['texts']['improve_held'], dict(file=p, key=xs.key_of(p))))`**

A file whose pair is on the do_not_check list: left alone, since its drawing is not finished; it must be taken off first.

**458: `            else:`**

A schematic:

**459: `                improve_file(p, a.apply)`**

Otherwise its improvements, made with `--apply`;

**460: `                if a.apply: xs.requested(p)`**

a change applied counts as a check asked for (`xs.requested`): the hash of its files is kept if it is uncommitted, so the next check of the library does not list it as being developed.

**461: `        return`**

Done.

**462: `    for p in paths:`**

For each:

**463: `        if p.is_dir(): rate_tree(p)`**

a folder: rated whole (line 176);

**464: `        elif not p.exists(): print(setTmplt(CFG['texts']['nofile'], dict(file=p)))`**

A file that does not exist: said so.

**465: `        else:`**

A schematic:

**466: `            xs.requested(p)`**

A check of this file asked for: its pair comes off the do_not_check list (`xs.requested`, `docs/xsch_skip.md` section 3);

**467: `            rate_file(p)`**

then its rating.

**470: `if __name__ == '__main__':`**

Run as a program (not imported):

**471: `    main()`**

the command line.

