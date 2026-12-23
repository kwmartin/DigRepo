# Operations on schematics, in the order to develop them

Designer, 2026-12-20: the operations on xschem schematics we will develop, most critical first. Each item says what the operation does,
why it is at this place, what we have already, and which xschem commands (`docs/xschem_commands.md`) it could use or be checked against.
Items were added one at a time, most important first, so the list is usable even if it stops early.

**How the order was chosen** (in this order of weight):
1. *Safety*: an operation that cannot break a circuit comes before the ones that rely on it; every operation must leave the netlist
   unchanged unless it is meant to change it.
2. *What the rating needs*: the rating (`lib/xsch_rate.py`, `docs/xsch_rate.md`) is the highest-priority use. The work list
   (`docs/schematic_worklist.md`, generated 2026-12-20) names 194 files with a fault and 150 more rated low. Counted over that work list's
   rows, the rules named most often are: title-top-left 173 times, aspect-ratio 168, port-column 105, no-detached-stubs 104,
   ports-reach-instances 96, positive-coordinates 48. (A fault rule is one whose violation costs 1 point each; the others reduce a
   score from 0 to 1.)
3. *Building blocks before what uses them*: selection and bounding box before moving, moving before arranging.

Words: **record** = one line-object of a `.sch` file (`N` wire, `C` instance, `T` text, `L` line, `B` box, `P` polygon, `A` arc);
**stub** = the short wire from an instance pin to its label; **block** = an instance with its stubs and labels; **netlist check** =
xschem's netlist of the file before and after, compared (what `lib/xsch_rate.py --improve` already does).

## The list

### 1. Safe apply: change, check the netlist, keep or undo

Every operation below goes through it. Takes a file and a list of record changes; writes the result to a scratch copy; netlists the
original and the copy with xschem and compares them (optionally also the rating and the design rule check, before and after); only if
they agree (or the change is declared to change the netlist) is the original replaced, its old version kept; otherwise nothing changes
and the difference is reported. Also a dry run that only prints the changes.

- Why first: every later operation relies on it; it is what made the 440 title moves of 2026-12-19/20 safe.
- What we have: the same idea twice, not shared: `lib/xsch_rate.py --improve --apply` and `tools/fix_in_place.py` (REVERTED on any
  Verilog difference; `docs/procedures/xschem_drawing.md` section 8). Make one function both use.
- xschem: `netlist` (use, batch run); `rebuild_connectivity` + `saveas` where xschem must rewrite `lab=`.

### 2. Select (our own)

Returns the exact records an operation acts on: (a) a **block**, an instance with its stubs and labels; (b) everything **connected**
to a net or label; (c) a **rectangle**, objects wholly inside or touching it; (d) by **attribute** (symbol, label name, record type);
(e) union and difference of selections.

- Why: every move, arrangement and fix starts with "which records"; xschem cannot report which wires it selected (only net names).
- What we have: block selection inside `tools/fix_in_place.py` (a block = instance + what is joined to it through wires and labels;
  a detached stub within `stub_tol` 50g joins the nearest pin's block) and inside the title move; the records of `lib/xsch_parser.py`.
- xschem: `select_inside`, `connected_nets`, `search` (check on samples); `select` + `zoom_selected` (live: show it to the designer).

### 3. Bounding box of a selection

The rectangle (x1 y1 x2 y2) around a selection: the **graphic box** from each symbol's drawn shapes, rotated and flipped with its
instance; optionally with **texts** (widths measured with the real font by SimLib `tools/dsp_schematic.py` `text_w()`).

- Why: placing, aligning, spacing, overlap and the aspect-ratio rule (168 work-list rows) all need it.
- What we have: symbol parsing in `lib/xsch_parser.py`; the connection box (wire ends and pins only) in `lib/xsch_rate.py`; block
  footprints in SimLib `tools/sch_geom.py` (used by `tools/place.py`). Compare the two before writing a third.
- xschem: `instance_bbox` ("Symbol:" part), `get bbox_selected` (check on a sample).

### 4. Rigid move of any selection

Moves the selected records by (dx, dy), every record type: `N`, `C`, and also `T`, `L`, `B`, `P`, `A` (texts and graphics drawn in the
schematic). Wires joining the selection to records outside it must not exist (a rigid move); if they do, the operation refuses and
names them (item 10 handles those).

- Why: the first operation the designer named. The title move (`lib/xsch_rate.py` `move_title`) skips every file with `T`/`L`/`B`/`P`/`A`
  records, which is part of why title-top-left (173 work-list rows) and positive-coordinates (48 files left, all with faults) remain.
- What we have: `lib/xsch_items.py` `shifted` (N and C records); block moves in `tools/fix_in_place.py` and
  `tools/sch_review/km_coeff_gen6_layouts.py`.
- xschem: `move_objects dx dy` (check: same result on a sample).

### 5. Reconnect detached stubs

Puts back stub wires and instances the editor moved off their pins, and lists what cannot be decided. The fault rules no-detached-stubs
(104 work-list rows; up to 121 violations in one file, `km_lib/sch/TM_PDI_DIG10_BU.sch`) and ports-reach-instances (96 rows, mostly the
same files) are the largest sources of faults, each costing 1 point of the rating.

- Why: faults weigh most in the rating, and these two are most of them.
- What we have: `vy lib/xsch_items.py --fix FILE` (unique moves only; `stub_moves`, `whole_moves`); `tools/fix_in_place.py` rule
  `reconnect-stubs` (nearest detached stub within `stub_tol`). Missing: a review of the unsure cases (several candidates) one by one,
  with the designer, and running it over the work list.
- xschem: `break_wires`, `trim_wires`, `select_dangling_nets` (check: does xschem agree which ends are loose).

### 6. Port column

Puts the ports (ipin, iopin, opin) in one column at the place and pitch of item 10ii of `docs/procedures/xschem_drawing.md`: the first at
(title_x + 20, title_y + 120); inputs 15g apart, 20g gap, inouts, 20g gap, outputs, 20g gap, VDD,VSS; each port moved with its wire
(a block, item 2).

- Why: port-column is named in 105 work-list rows; it is a layout rule with an exact definition, so it can be fully automatic.
- What we have: `tools/sym_pinnumber.py` does it for a cell being edited (the pin phase, item 0), with a dialog; not as a batch over the
  work list.
- xschem: none needed beyond `netlist` (item 1).

### 7. Overlap and spacing check

Reports every pair of blocks (item 3's graphic box, with or without texts) closer than a minimum gap or overlapping, and labels that
collide with other objects. A check, not a change; the operations after it use it to know whether a placement is legal.

- Why: no arrangement (items 8, 9) can be automatic without it; item 15 of `docs/procedures/xschem_drawing.md` defers label collisions
  "to after placement", which needs this to find them.
- What we have: `tools/fix_in_place.py` rule `check-spacing` (block edges under `min_gap` 30g); collision pitches found by hand (item
  15.10vii: DER_4X2 needs at least 210g, KM_RG24 330g).
- xschem: none (its bounding boxes in `get bbox_selected` can check ours).

### 8. Align and distribute a group

Puts a selected group of like blocks on a grid aligned on the blocks themselves: each column at one x, each row at one y, equal pitch;
also align left/top, and distribute evenly. Kept rigid (each block moves with its stubs and labels, item 4).

- Why: the designer's KM_COEFF_GEN5 hand fix (section 8 of `docs/procedures/xschem_drawing.md`, rule a: ragged columns "look unplanned")
  is the most common hand correction of generated layouts.
- What we have: `tools/fix_in_place.py` rules `grid-aligned`, `array-by-class`, `left-column-snug`, `close-gaps`, inside the in-place
  placement, not callable on a selection.
- xschem: `align` (snaps to the grid only: not enough).

### 9. Re-arrange for the aspect ratio

Re-places the groups of a drawing toward width:height 1.5 to 1.86 (item 15.1 of `docs/procedures/xschem_drawing.md`) without changing the
port column or the title, by the guidelines of item 15 (largest group in the middle and horizontal, drivers top or left, never right or
bottom), producing alternatives scored by `score15()` for the designer to choose from.

- Why: aspect-ratio is named in 168 work-list rows, but it is a preference with judgement (item 15), so it comes after the exact
  operations; it is where items 2-8 are used together.
- What we have: SimLib `tools/place.py` (`place()`, `score15()`) and `tools/fix_in_place.py` for whole cells; the review rules of item 15.
- xschem: none; `print png` for the renders the designer reviews.

### 10. Move that stretches wires

Moves a selection while wires joining it to the rest keep their far end and change shape (Manhattan: horizontal and vertical segments
only), so blocks joined by wires, not only by labels, can be moved.

- Why: items 4 and 8 refuse such blocks; hand-drawn schematics often wire blocks directly.
- What we have: nothing.
- xschem: `move_objects dx dy stretch` (**use**: doing it ourselves means routing wires; run it in a batch run, then item 1's check).

### 11. Label repairs

(a) A label whose net count differs from its pin's width (rule label-width-matches-pin, 26 work-list rows: usually a symbol whose bus
changed); (b) wires whose `lab=` names none of their labels (wire-lab-current, 24 rows); (c) label compaction (`XR[19],...,XR[0]` ->
`XR[19:0]`, item 16 of `docs/procedures/xschem_drawing.md`); (d) renaming a net everywhere in a schematic.

- Why: (b) is automatic and safe; (a) needs the designer's decision per case (which width is right), so it is listed, not fixed.
- What we have: (b) is xschem's own rewrite; (c) SimLib `tools/sch_labels.py` `compact_label()`, used by `tools/fix_in_place.py
  --labels-only`; (a) found by `lib/xsch_items.py --check`.
- xschem: `rebuild_connectivity` + `saveas` (use, for b); `expandlabel` (check our bus expansion).

### 12. Show a selection in the designer's window

Before an operation is applied, selects and zooms to what it will change in the designer's running xschem (TCP port 2021); nothing is
changed or saved there.

- Why: the designer reviews automatic changes; seeing them in place is quicker than a render. Only when the designer asks.
- What we have: nothing (the planned `show()` of `lib/xschem_tcl.py`, `docs/xschem_commands.md` section 3).
- xschem: `unselect_all`, `select`, `zoom_selected`, `hilight_netname` (live).

### 13. Replace a symbol, keeping its connections

Swaps an instance's symbol for another (an improved cell is a new numbered cell, item 12i of `docs/procedures/xschem_drawing.md`:
KM_COEFF_MUX2 -> KM_COEFF_MUX3), moving stubs and labels to the new pin positions by pin name, and reporting pins that exist on only one
side.

- Why: every cell improvement ends with swapping it into its parents; today by hand.
- What we have: the parent search of item 12ii; `tools/sym_pinnumber.py`'s parent reconnection when a pin moves (item 0v).
- xschem: `replace_symbol inst new_symbol` (keeps the position, not the stubs: check its result with item 1).

### 14. Rotate and flip a block

Rotates or mirrors a block about its centre with its stubs and labels, so that its inputs face its drivers.

- Why: occasional; generated layouts use one orientation.
- xschem: `rotate`, `flip`, `rotate_in_place`, `flip_in_place` (check).

### 15. Copy a block, make an array

Copies a block with new instance names, or merges identical parallel buffers and inverters into one array instance (item 15ii of
`docs/procedures/xschem_drawing.md`: four BUF20_1X1 on CLK -> CLKB become BUFFR_[0:3]).

- What we have: `lib/arch_netlist.py` `parallel_arrays()` (generator side only).
- xschem: `copy_objects` (maybe).

### 16. Wire clean-up

Joins collinear touching wires, removes zero-length wires (no-zero-wires, 2 work-list rows) and overlapping ones, splits wires at
junctions.

- xschem: `trim_wires` (use after checking it on samples: it is exactly this).

### 17. Symbol from a schematic

Makes or refreshes a cell's symbol from its port column.

- What we have: `tools/fix_xsym.py` and `tools/sym_pinnumber.py` (item 0 of `docs/procedures/xschem_drawing.md`); done.
- xschem: `make_symbol` (what `tools/fix_xsym.py` starts from).

## Not planned

Placing new symbols and drawing new wires by hand-like routing: the generators (SimLib `tools/dsp_schematic.py`,
`tools/struct_schematic.py`) make new schematics; these operations improve existing ones.
