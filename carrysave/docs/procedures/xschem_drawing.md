# xschem-drawing — xschem schematics and symbols: generating, drawing, checking, fixing

**Read this file before changing any xschem schematic or symbol**, by hand or with SimLib
`tools/dsp_schematic.py` / `tools/struct_schematic.py` or CarrySave `tools/fix_in_place.py`. Items 9–14
(designer, 2026-11-27/28) were kept in Claude's memory until 2026-11-28; this file is now the one place
for them. Units: 1g = one xschem grid unit; the drawing grid is 10g. Text sizes are xschem text scale
factors.

## Overview

- **1. Generating a DSP block: the original spec (items 1–8)** — what a generated DSP block is: the YAML
  sketch, where its inputs, constants, registers and carry-save additions come from, and the rules for
  the generated schematic and symbol (items 6, 7). The generators are SimLib `tools/dsp_schematic.py`
  and `tools/struct_schematic.py`.
- **2. The pin phase (item 0)** — the first step on any schematic or symbol: pin groups, order and
  numbers, the tool `tools/sym_pinnumber.py` and its dialog, and fixing an xschem `a`-key symbol
  (`tools/fix_xsym.py`).
- **3. Symbols, layout and benches of a generated cell (items 9, 10, 11)** — the symbol box (height,
  width, VDD,VSS, @name/@symname), the schematic layout of a generated cell (title frame, port column,
  main and peripheral blocks, `tools/place.py`), and the one-circuit rule of test benches.
- **4. Checking a drawing (items 13, 18)** — rendering and looking at a drawing before showing it; the design rule
  check `lib/xsch_items.py --check` (item 13v, required); and
  the round-by-round check of a cell the designer drew by hand (`docs/procedures/cell_check.md`).
- **5. Placement guidelines (item 15)** — the designer's placement rules in order of importance
  (landscape ratio, grouping, the largest group in the middle, drivers never at the right or bottom),
  the score of item 15.8 and the review of alternatives.
- **6. Label compaction (item 16)** — bit-blasted buses rejoined into ranges and runs of one net into
  k*NET, before placement; the check that the netlists stay identical.
- **7. Changing a cell (items 12i–iv)** — existing cells are not edited for an improvement (a new
  numbered cell is made); parents of a symbol must be found before replacing it; generated .sch files
  are diffed before being overwritten; `--testbench` writes SimLib.
- **8. Fixing a cell in place (item 12v; item 17)** — when the designer says a cell is to be fixed:
  what `tools/fix_in_place.py` fixes (pin phase, label compaction, placement), how to use it, how a
  `--dry-run` proposal is reviewed before it is installed, and the rules of the process, iterated in
  `tools/fix_in_place_rules.yaml`; with the sandbox mode (`tools/fix_sandbox.py`), its iteration
  procedure and the suggestions for the first iteration (subsections of section 8).
- **9. Where the rest is documented (item 14)** — SimLib `docs/DSP_Schematic.md`, SimLib
  `tools/dsp_schematic.yml`, CarrySave `docs/procedures/flow.md` 3.5–3.7.
- **Appendix: Filter_3E design note** — the equations of the first block of Filter_3E; design material
  that ended up in this file, not part of the drawing procedure.

## 1. Generating a DSP block: the original spec (items 1–8)

**Generate DSP blocks**
1) Generate yml file.
constants:
 - coeffs:
   - coeff0: 0.375
   - coeff1: 0.137
 - shifts:
   - shft0: 2
   - shift1: 3
block_name:
 - reg0:
   inputs:
   coeffs:
   adders:
   shifts:
   multipliers:
 - reg1:
   inputs:
   coeffs:
   adders:
   shifts:
   multipliers:

1) The inputs are from xin or other register outputs
2) The constants are values used in the dsp block
3) At each simulation time, the registers are updated using stored values from the last time cycle.
4) The additions are implemented using carry-save arithmetic, such as CSA24_A2S1 for A + B - C, and generate-propogate adders.
5) We will first generate the python simulation. We will then make schematics that can implement the filter.
6) When generating schematics.
i) all of the sub circuits, such as CSA24_A2S1.sym and CLA24.sym and KM_REGS24.sym and their corresponding *.sch files must exist.
ii) The schematic generation program will place the sub-circuits in the schematic and will make a symbol for the generated dsp block. Inititially, we will only support a few sub-circuits until we get the process right.
iii) when placing subcircuits wiring will start at the middle block. The blocks will be placed in one row for now. Wires from the left will come under the blocks starting with the closest block, and being lower the further the block is. If a wire can be connected cleanly without crossing other wires, it will come from the left.
iv) It will be similar for wires from following blocks; these will favor being on top, but can be on the bottom if it helps prevent crossovers.
v) all wires will have labels: such as custom_devs/lab1_pin.sym and lab1_wire.sym (std28_lib's own copies; nothing is placed from xschem's `devices` library, designer 2026-12-23).
vi) The schematic will have input pins that match the pins in the generated symbol file. the last input pin will be VDD,VSS and then output pins will follow.
vii) The symbol will include @name and @symname.
viii) The symbol pins will be numbered top to bottom on the left, excluding the VDD,VSS pin, and then top to bottom on the right for the outputs, and then the VDD,VSS pin using sim_pinnumber=i.
7) symbols will not be larger than necessary; pin spacing will be 20g and starting 20g below the poly used to make the symbol rectangle.
   (designer 2026-11-27) Every pin except VDD,VSS is at least 10g from the rectangle's edges (never on an edge or corner); the rectangle's bottom edge is 20g below the lowest signal pin, so its height is 20g·(n + 1), n = the longer pin column (VDD,VSS not counted). VDD,VSS sits on the rectangle's bottom-left corner. Its label is optional, with a text size of at most 0.15 (pin labels are 0.2).
8) Try to emulate the spacing and layout of the current schematics and symbols.

## 2. The pin phase (item 0)

0) The pin phase: the first step on any schematic or symbol (designer, 2026-11-28).
   i) Run `vy tools/sym_pinnumber.py FILE` from the CarrySave root (FILE = the .sch or the .sym; the pair is
      <lib>/sch/X.sch <-> <lib>/sym/X.sym). The PreToolUse hook `~/.claude/hooks/pin-phase.sh` runs it
      automatically, once per cell per session, before Claude first reads or edits a std28_lib .sch or .sym.
      `--check` reports without writing.
   ii) Scope: digital cells (verilog_netlist=true) whose symbol is a box (one B 4 rectangle, no arcs or polygons).
       Shape symbols (gates) and cells on the leave list `std28_lib/pin/pin_phase_leave.yml` are never changed.
   iii) Groups, in this order everywhere: inputs (INIT, CLK always the last two), inouts, outputs, VDD,VSS.
        Symbol: inputs in the left column; inouts then outputs in the right column; the group comes from
        dir=inout, else the side (left = input, right = output), else (top, bottom) dir; dir is set from the group.
        Positions, box size, labels and @symname as items 6viii, 7 and 9. sim_pinnumber from 0 in group order.
   iv) Schematic: the port column of item 10ii.
   v) Parents: a moved symbol pin is reconnected in every std28_lib parent: what was joined to it only through
       wires and labels moves with it, anything else gets an added wire. Every parent is also checked for labels
       whose net count differs from the pin's (a warning: check the wiring).
   vi) Before anything is written, a dialog lists every change, one per row: Accept (write; each changed
       schematic is netlisted by xschem before and after, and everything is written back if any pin's nets
       differ), Defer (nothing now; proposed again next time), Leave (nothing; the cell goes on the leave list).
       No answer in 10 minutes = Defer. Everything is logged to CarrySave `logs/sym_pinnumber.log`.
       If the fix changes the cell's pin order, a dialog first explains why that matters (SPICE and Verilog
       netlists match pins by position, so the hand-written module `verilogParse/ver_lib/<CELL>.v` must change
       too); cells are handled one by one as they are edited (designer, 2026-11-28).
   vii) Only cells being edited or updated are changed. The one exception was the one-off renumbering of
        1988 box symbols from 1..n to 0..n-1 (`--offset-batch`, std28_lib commit 8b0c0973, order unchanged).
   viii) A symbol made by xschem's `a` key (make symbol from schematic; it lands in <lib>/sch beside the
        schematic) is fixed and moved to <lib>/sym by `vy tools/fix_xsym.py <lib>/sch/CELL.sch [--dry-run]`
        (designer 2026-12-13, first used on km_tb_lib TST_INC16). xschem's symbol has a polygon box (P 4) centred
        on the origin, `pinnumber=` (several 0), VDD,VSS wherever its port was, and a K block with only `format`
        and `template="name=x1"`. The tool writes the library's K block (verilog_format, MODEL, circuit=sync if
        a CLK port else async, schematic=, verilog_netlist=true only if ver_lib/CELL.v exists or every circuit
        instance is a subcircuit with verilog_netlist=true), takes each pin's dir from its schematic port and the
        order within a group from the port column, and lays the box out with sym_pinnumber.py `fix_symbol()`
        (items 6viii, 7, 9). It stops if the symbol's pins and the schematic's ports differ (an out-of-date
        symbol: km_tb_lib/sch/TST_JKR_4X2.sym lacks J, K) or if <lib>/sym/CELL.sym is already used by other
        schematics (item 12ii; `--force`). The xschem original is moved to the run folder
        `docs/sch_review/<CELL>/xsym_<stamp>/orig/` (nothing deleted), with report.txt and the render new.png
        (item 13). It then checks that `sym_pinnumber.py --check` proposes no further change to the symbol, and
        reports, without doing it, the schematic port-column moves the pin phase would make.

## 3. Symbols, layout and benches of a generated cell (items 9, 10, 11)

9) Symbol drawing (first applied to km_lib/sym/CMPLX_FLTR_CORE3.sym and CMPLX_RSNTR1.sym).
   i) Box height = 20g·(n + 1), n = the longer signal-pin column (VDD,VSS not counted): 7 inputs -> 160g, no larger.
   ii) Box width: the smallest multiple of 20g that fits, on every row, the left label + the right label with at
       least 5g between them (about one character), and the cell name. Widths are measured with the real font
       (Sans via fc-match; `text_w()` in dsp_schematic.py).
   iii) VDD,VSS: the pin sits ON the box's bottom-left corner. Its label is optional; if present, text size 0.10,
       tucked into the corner.
   iv) @symname: text size 0.15, on the VDD,VSS label's line, centred in the space between the end of that label
       and the box's right edge (rejected: right-aligned at the edge; 20g left of it, overlapping VDD,VSS).
       Without a VDD,VSS label (designer 2026-12-13, on km_tb_lib TST_INC16; accepted "for now", not liked
       exactly): @symname is centred under @name, x = box left + 15 + width(@name)/2 (TST_INC16: 10 + 15 + 14.85
       = 40), on the same bottom line. A @symname within 2.5g of its place is the designer's and is kept
       (`symname_tol` in tools/sym_pinnumber.yaml). Earlier the label's width was reserved even with no label
       drawn (TST_INC16: x = 59; existing symbols such as km_lib CMPLX_FLTR3F, x = 69, are moved when next edited).
   iv-b) @name (text size 0.2, anchored at its top left) at the box's top-left corner + (15, 0), when added
       (designer 2026-12-13; was + (40, 2.5)). An existing @name is not moved.
   v) Left pin order: the other inputs as listed, then INIT, then CLK just above the VDD,VSS pin.
   vi) sim_pinnumber starts at 0: inputs top-down, outputs top-down, VDD,VSS last (item 6viii).
   vii) Pin labels are size 0.2. Hierarchy: pin labels 0.2 > cell name 0.15 > supply label 0.10.
   The numbers are in SimLib `tools/dsp_schematic.yml`, section `sym:`.

10) Schematic layout of a generated cell. The reference layouts are the designer's hand edits of
    km_lib/sch/CMPLX_REG2.sch and CMPLX_REG2A.sch (std28_lib).
   i) Title frame: title block at the top left (title.sym spans x−160 .. x+1020). Small cells fit within the title's
      width; larger cells extend to the right as needed to keep the drawing landscape (item 15), rather than growing
      downward into a tall strip (designer 2026-11-28: the earlier "nothing extends past its right end" was never
      meant as a hard limit).
   ii) Ports (designer 2026-11-28, replaces 30g pitch with VDD,VSS before the outputs): one column, the first
       port at (title_x + 20, title_y + 120), (title_x, title_y) = the position of custom_devs/title.sym. In the
       symbol's pin order: inputs (ipin) 15g apart, 20g gap, inouts (iopin) 15g apart, 20g gap, outputs (opin)
       15g apart, 20g gap, VDD,VSS. Port names must equal the symbol's pin names, else nothing is changed.
       Applied by the pin phase (item 0) as each schematic is edited.
   iii) Main sub-circuits: roughly rectangular, left to right and working down the page, one column per signal
        stage, top-aligned with the first port. Use column spacing only as wide as the labels need, and leave
        about one label row (30–40g) between stacked blocks. Wrap to a new row when the next column would pass
        the title's right edge.
   iv) Peripheral blocks (tie cells TI_LO/TI_HI, clock and sign buffers) are of secondary interest: wherever space
       allows, first under the port column.
   v) Connections are made by labels on pin stubs; no wires between blocks are needed, and pins that look
      unconnected are fine.
   Placement is done by SimLib `tools/place.py` (since 2026-11-30, plan ~/.claude/plans/simlib-generator-item15-layout.md:
   strategies scored by the item 15.8 score, `score15()`, on the real geometry of SimLib `tools/sch_geom.py`; the
   group strategy lays the largest group out as a full landscape grid under a band of the other blocks; grids keep
   their last row at least 75 % full, guideline 3). Its output is a draft: the review of item 15 still applies,
   and the generator prints "layout review required" with the score and any guideline it breaks. To score an
   existing layout with the same function: SimLib `tools/dsp_schematic.py YAML --dry-run --positions FILE.sch`.
   after the labels have been compacted (item 16).

11) Test benches: a bench TST_<CELL> holds exactly one circuit under test (one cell) plus only what is needed to
    exercise it (stimulus, recorders, clock buffer). Never the DUT's parts flat at bench level: if a bench master
    (SimLib dsp/tb/*.yml) lists the DUT's parts, make the cell first.

## 4. Checking a drawing (items 13, 18)

13) Checking a drawing before showing it.
   i) Render: `xschem -q --command "xschem zoom_full; xschem print png OUT.png 800 1000; exit" SYM` (run from
      std28_lib). Symbols can't be netlisted, so rendering is the check.
   ii) Render with real content (the actual cell name for @symname, the longest labels), not placeholders.
   iii) Look at the whole: even empty space, nothing jammed against an edge or floating, corner items snug
        (1–2g matters), the text-size hierarchy of 9vii; after moving one element, re-check what it now touches.
   iv) For a schematic, compare with the reference layouts of item 10.
   v) Design rule check (designer 2026-12-19; required): before a schematic is shown, committed or used by a bench,
      run from the CarrySave root `vy lib/xsch_items.py --check LIB/sch/CELL.sch [more .sch ...]`. It must report
      0 faults. Faults: a loose wire end (touching no pin and no other wire: a stub left behind when an instance or
      its symbol's pins moved), a floating label or port (touching no wire and no other pin) with a net named nowhere
      else, a label whose net count differs from its pin's width (labels one pin off after a symbol changed), a port none of whose
      nets reaches an instance pin (an input driving nothing, an output nothing drives), two instances or two ports of one name, a symbol not found
      on xschem's search path or not readable, a file the parser cannot read. Each fault is printed with its place,
      the file line of the wire and the nearest instance pin (where the stub probably belongs); the exit status is
      1 if there is any. Not faults, but listed: open instance pins (touching nothing; item 10v: check that each
      is meant to be open), and a floating label or port joined by name (each of its nets, bit by bit, also named
      by a connected label or port: xschem joins equal names; a column of ports drawn without wires is allowed,
      designer 2026-12-19).
      Stubs moved off their pins by accident (designer 2026-12-19: the xschem editor sometimes moves a stub, or moves
      an instance and leaves its stubs): `--check` lists each as `FIX?`; run `vy lib/xsch_items.py --fix
      LIB/sch/CELL.sch` to put them back. It moves a stub only when the move is unique and touches nothing else that
      is connected and the stub's label has the pin's net count, makes no move on an instance that already has a label
      of the wrong net count (a changed symbol), moves an instance back when all its stubs share one shift, lists every move (`FIXED`, with the
      file lines), keeps the old file in CarrySave `out/xsch_items/fix/`, and checks the file again. Mention each fix
      to the designer (docs/xsch_items.md section 4.5).
      Warnings (`warn`, not faults): a wire whose `lab=` (xschem's note of its net name, not drawn) names none of the
      labels on it, left over from a renamed label. Also warnings: a port only some of whose bits reach an instance; one group of wires carrying
      two net names (an alias, or a short: judge it); two labels of one `name=`; a wire of zero length (docs/xsch_items.md 4.8). xschem rewrites it on its next real write of the file (Save As
      onto the same name; headless: `xschem rebuild_connectivity; xschem saveas FILE schematic`); docs/xsch_items.md 4.7. How it works: CarrySave `docs/xsch_items.md`; rules `no-detached-stubs`,
      `no-floating-labels` in `docs/schem_rules_inventory.yaml`. `vy lib/xsch_items.py FOLDER` gives the totals
      of a whole folder (report `out/xsch_items/report.yaml`).

18) Checking a cell the designer has drawn by hand (designer 2026-11-29; first used on km_lib CMPLX_RSNTR1 with
    its new KM_LRG20 input registers and the latch cstmdig28 LER_4X2, four rounds). Part of the recommended
    process: after the designer draws or changes a symbol and schematic, and before the architecture YAML is
    updated and a bench is generated or simulated, Claude checks them in rounds: netlist to a new scratch
    folder, check connectivity, function (polarity through the sub-cells' Verilog models), Verilog models
    (port count, existence, compiling), loading, and consistency with the YAML; fix directly only what is
    known with high confidence (Verilog syntax, duplicate label names), report the rest, and repeat after
    each designer fix until no definite error is left. The procedure: CarrySave `docs/procedures/cell_check.md`
    (procedure cell-check).

## 5. Placement guidelines (item 15)

15) Placement guidelines (designer 2026-11-28; all approximate; they take precedence over items 10i and 10iii where
    those conflict). First applied to km_lib/sch/KM_COEFF_GEN6.sch; review copies in CarrySave docs/sch_review/.
    Placement starts from the compacted labels of item 16.
    **The guidelines are in order of importance: 1-4 outweigh the rest, and 6 (largest group in the middle) ranks
    with them.** Never meet a later guideline by breaking an earlier one (e.g. making the largest group vertical
    to get a landscape total: rejected, alt3/alt4 of KM_COEFF_GEN6).
   i) Before starting, write down the framing in a few lines: the goal; what may change (positions, group shapes,
      merging parallel instances into arrays); what stays fixed (connectivity, port column, title position); how
      the result is checked (netlist: same connectivity; instance names may differ where instances were merged).
      An unstated assumption (e.g. "only positions change") is how a better layout gets ruled out unnoticed.
   ii) Read the circuit before placing: instances with identical connections (e.g. 4 BUF20_1X1 all CLK -> CLKB) are
       one large driver split for drive strength; draw them as one array instance (BUFFR_[0:3] = 4 instances).
       The generator merges **only buffers and inverters** (cell model buf or inv), and only single instances of
       the same cell with identical pins (designer 2026-11-28): CarrySave lib/arch_netlist.py parallel_arrays(),
       used by SimLib tools/struct_schematic.py (draws BUF_24..BUF_27 as BUF[3:0]) and tools/arch_vcheck.py
       (expects xschem's Verilog names BUF_0..BUF_3). The YAML and the simulation keep the separate instances.
   1) Landscape layouts of about 6:4 (width:height = 1.5) are preferred; 60:40 to 65:35 (1.5 to 1.86) is the target.
      Small cells (designer 2026-11-30, TST_CMPLX_RSNTR5): the width includes the title block (1,180g), so when
      the content is too small to reach the target (TST_CMPLX_RSNTR5: about 570g tall, ratio >= 1180/570 = 2.07
      whatever the arrangement), the layout closest to the target meets this guideline. Approximate, as all of
      item 15: the layout tools accept 1.38-1.98 and let the A score take the shortfall.
   2) Before starting layout, group the blocks: put blocks that have something in common (same cell, an indexed set
      such as C[0..15], a ring, a datapath) in one group.
   3) Lay out each group roughly in a landscape ratio if possible; when that is not convenient, keep it roughly
      rectangular.
   4) Most schematics have only 1 to 3 groups of the larger blocks (those with rectangular symbols).
   5) Group input buffers, output buffers, clock drivers (and tie cells) separately; they are laid out last.
   6) Place the largest group roughly in the middle, then the other groups around it, so the whole looks reasonable
      and is close to 60:40 or 65:35 landscape.
   6a) Blocks that have more to do with the inputs (the ring and datapath driven from CLK and COEFF, before the
       C registers they feed) go closer to the top; the groups they feed go below (designer 2026-11-28, on
       KM_COEFF_GEN6 alt2, which put them at the bottom).
   6b) Buffers and drivers go near the top or near the left, never at the right or bottom (designer 2026-11-28, on
       alt3, which put them under the datapath at the right).
   6c) A group should be horizontal (landscape), not vertical: alt3's C registers as 2 columns x 8 rows were
       rejected (guideline 3 is a strong preference, not optional).
   7) After the first layout, make at least 3 more that are significantly different, still following these
      guidelines. Vary the smaller groups (their shape and where they sit) and the drivers; the largest group stays
      in the middle and horizontal in every alternative. Variety never comes from breaking guidelines 1-4 or 6.
   8) Rate every layout on the criteria below (score 0-10 each), weighted in the guidelines' order of importance;
      the designer's ranking, not Claude's, sets the weights. Total = 5G + 3A + 2I + O + D (out of 120).
      G) (x5) Largest group in the middle and horizontal (a landscape rectangle): guidelines 3, 6. Score =
         10 x (1 - 2 x horizontal offset / drawing width) if its width:height >= 1.2, else 30 % of that. Only
         the horizontal offset counts: 6a puts the input-side blocks above it, so it sits below the centre.
      A) (x3) Whole drawing landscape, width:height 1.5 to 1.86, bounding box with the title block: guideline 1.
      I) (x2) Input-side blocks near the top (6a); buffers and drivers near the top or left (6b).
      O) (x1) Other groups rectangular and horizontal (6c): guidelines 2, 3.
      D) (x1) Compactness: total block footprint area / bounding-box area.
      Not scored: label collisions (trivial; fix them after placement).
      Acceptance (designer 2026-11-30): a layout whose total is within 15 % of the best or reference layout's total
      (e.g. a chosen or hand-drawn one, scored by the same function, SimLib tools/place.py score15()) is acceptable.
   9) Before showing any layout, critique it against guidelines 1-6 in order, as the designer would; redo (don't
      show) any layout that breaks 1-4 or 6. Then report how different the ratings are and show the alternatives
      one at a time; the designer chooses.
      Review by default (designer 2026-11-30): describe every kept alternative (arrangement, ratio, score) and
      name the proposed one (normally the highest total). The designer may ask to view one or two of them in
      xschem (item 10iv) and choose one instead; otherwise the proposed one is installed.
   10) Working method (KM_COEFF_GEN6 review, 2026-11-28):
       i) Before iterating on a cell, save its original (.sch, .sym, netlist, renders) in CarrySave
          docs/sch_review/<CELL>/ and say where; the committed std28_lib version is the second copy. Never read the
          designer's version of the cell while making an independent one for comparison.
       ii) Rules are read literally: absolute words ("nothing", "never") are taken as hard limits. A rule that is
           a preference, or applies only to some cells, says so, with its purpose, so a case outside it is seen.
       iii) Alternatives go in docs/sch_review/<CELL>/altN.sch (only the ones under review stay there); the chosen
            layout replaces the cell; a runner-up the designer wants kept goes in the library as <CELL>_altN.sch.
       iv) Show one alternative at a time: `cd std28_lib && DISPLAY=:1 xschem FILE` in the background; close a
           window the designer can't close with `kill PID` (then `kill -KILL PID`; `ps -eo pid,args | grep xschem`).
       v) Render on a landscape canvas (`xschem print png OUT.png 1600 1000`): a portrait canvas leaves empty
          space above a landscape drawing, which was once misread as a stray object.
       vi) Check every alternative by netlisting (`xschem -q -x -n -s -o DIR FILE`) and comparing with the
           original's netlist, sorted; only instance names of merged arrays may differ.
       vii) Spacing that avoids collisions: DER_4X2 with two-digit PH[nn] labels needs >= 210g pitch; KM_RG24
            with SUM[23:0]/C[nn][23:0] labels needs >= 330g. Fix collisions after placement (item 8).
       viii) The tool used: CarrySave `tools/sch_review/km_coeff_gen6_layouts.py ORIGINAL.sch OUTDIR` (moves each
             block with its stub wires and labels, merges the CLKB buffers, makes the alternatives and computes
             A, D, G; I and O are judged from renders). Specific to KM_COEFF_GEN6's groups; SimLib
             tools/place.py now implements item 15 (2026-11-30, item 10); the review tools of CarrySave
             tools/sch_review/ remain for making and comparing alternatives.
       x) KM_CS_MULT3 (2026-12-01, `tools/fix_in_place.py`): place.py put the 5 blocks in one column (score 107.9,
          ratio 1.61) and Claude accepted it, treating all 5 as one group so the aspect score decided. Wrong: the four
          carry-save rows CSA0..CSA3 are the group (same kind, one chain) and go as a landscape grid (2 x 2, signal
          order left to right, then down), with the input-side block (COEFFMUX) centred above them (guidelines 2, 3,
          6, 6a). The designer's hand fix is the reference. Group by kind and chain first; a single column of a
          chain is a vertical group (6c), whatever its aspect score.
       ix) Outcome: KM_COEFF_GEN6 keeps the designer's layout (ring 4x2 top left, datapath top right, C grid 4x4
           below, drivers under the ports), collisions fixed; alt3 (score 112.0 of 120 against the designer's
           103.5; no significant difference) kept as km_lib/sch/KM_COEFF_GEN6_alt3.sch. The generator now merges
           parallel buffers and inverters (item 15ii); SimLib tools/place.py follows item 15 since 2026-11-30.

## 6. Label compaction (item 16)

16) Label compaction, before placement (designer 2026-11-29, after the generated TST_CMPLX_RSNTR1.sch listed every
    recorder bit; the designer's hand-made km_tb_lib/sch/TST_CMPLX_RSNTR2.sch is the reference).
   i) Every label the generators write (SimLib tools/dsp_schematic.py and tools/struct_schematic.py) goes through
      `compact_label()` in SimLib tools/sch_labels.py before placement, so blocks are sized on the short labels:
      a) bit-blasted buses are rejoined: consecutive bits of one bus become a range, XR[19],XR[18],...,XR[0] ->
         XR[19:0] (ascending runs -> X[0:3]);
      b) a run of k >= 2 copies of one single net becomes k*NET: Z,Z,Z,Z -> 4*Z. Any net, not only the outputs
         of TI_LO/TI_HI. Single nets only, never groups such as 2*(A,B) (designer 2026-11-29). In sign
         extension the last copy starts the range: 3*XR[19],XR[19:0].
      c) (2026-11-30) runs of one two-dimensional name with a fixed first index are rejoined too:
         C[0][23],...,C[0][0] -> C[0][23:0]; names with a range in an earlier index (C[15:0][23:0]) are left as
         written. The function checks that its result expands
      to exactly the nets of its input and stops the run otherwise.
   ii) xschem expands k*NET in both its SPICE and its Verilog netlists (checked 2026-11-29 on TST_CMPLX_RSNTR1:
       `{ Z,Z,Z,Z,XQ[19],...,XQ[0]}`). Tools that count a label's nets themselves must read k*NET as k nets
       (CarrySave tools/sym_pinnumber.py `width()`).
   iii) Then placement: cells by tools/place.py (item 10); structural test benches by
        struct_schematic.testbench(): the DUT right of the port column, the recorders right of the DUT and
        top-aligned with it, `testbench: gap` (80g) between labels, TI_LO under the port column (`tie_dx`,
        item 10iv); numbers in SimLib tools/dsp_schematic.yml.
        For benches this rule governs over item 15 guideline 6 (designer 2026-11-30, TST_KM_COEFF_GEN7): the
        recorders are not centred; guideline 1 (aspect) still applies, and the recorder grid's columns are
        chosen for it (17 recorders: 2 columns, ratio 1.63, even though the 2 x 9 grid is taller than wide).
        Tool for the alternatives: CarrySave tools/sch_review/bench_layouts.py.
   iv) Check: generate every structural YAML of SimLib dsp/ before and after a change into a scratch folder,
       netlist both (`xschem -q -x -n -s -o DIR FILE`) and compare sorted netlists; all must be identical
       (2026-11-29: 43 schematics, identical; 28 with shorter labels).
   v) Existing schematics are changed by this only through the in-place tool's `--labels-only` (item 12v,
      section 8); otherwise generate a new cell or bench (item 12i).

## 7. Changing a cell (items 12i–iv; 12v is section 8)

12) Changing a cell.
   i) Existing cells are not edited for an improvement: the changed cell becomes a new cell with the next number
      (KM_COEFF_MUX2 stays; KM_COEFF_MUX3 is made and swapped into the parent), so old and new can be compared.
      This holds for every improvement, generated or by hand; the one exception is item 12v (fixing a cell
      in place, section 8), when the designer says so.
   ii) Before replacing a symbol, find its parents (`rg -l "sym/<CELL>.sym" --glob '*.sch'` over std28_lib) and
       compare pin positions old vs new. Parents connect at pin positions: if a pin moves, every parent must be
       redrawn. Generated parents can be regenerated; hand-edited ones must be shown to the designer first.
   iii) Regenerating a generated .sch can differ a lot from the committed one (the generator has changed, or
        the designer edited it by hand). Diff into a scratch folder first; never overwrite blindly.
   iv) `--testbench` also writes SimLib Testbenches/<TB>/VerilogSpecs; trial runs give `--spec-out <scratch>`.
   v) Exception, fixing a cell in place (designer 2026-11-29): when the designer says an existing cell is
      to be fixed (not replaced), its .sch and .sym are redrawn in place. The process, the tool
      (`tools/fix_in_place.py`) and the rules (`tools/fix_in_place_rules.yaml`) are in section 8,
      "Fixing a cell in place".

## 8. Fixing a cell in place — item 12v, `tools/fix_in_place.py`

**When.** When the designer says an existing cell is to be fixed (not replaced), its .sch and .sym are
redrawn in place, so a cell can be mostly fixed automatically and the designer continues by hand from
there (designer 2026-11-29, first used on km_lib KM_COEFF_MULT5). Otherwise an improvement makes a new
numbered cell (item 12i, section 7).

**What is fixed.** Three changes, each one known to keep the netlist identical. The full list of rules
is `tools/fix_in_place_rules.yaml` (iterate on the rules there); this section is the process.

1. The pin phase (item 0, section 2), by `tools/sym_pinnumber.py`: the pin groups, order and numbers,
   and the parents of a moved symbol pin. Its own dialog unless `--yes`.
1b. Connectivity (designer 2026-12-15, rule `reconnect-stubs`, step 2b): every pin whose component is empty
   takes the nearest detached stub within `stub_tol`, translated onto the pin; then the schematic is netlisted
   as a gate — a schematic that does not netlist is a fatal error (exit 2) and the designer fixes it before
   any automatic placement tool runs. The gate keys on both netlists being produced, non-empty, with a
   module line: xschem 3.4.8RC exits 10 even on success and was seen to still emit a netlist for a missing
   symbol or a garbage record (2026-12-15), so those corruptions are caught by the post-placement netlist
   diff and the step 4v check instead. It follows the pin phase because the pin phase moves pins and can
   detach stubs itself; unconnected stubs occur often when a symbol size changes.
2. Label compaction (item 16, section 6): every label's lab= through SimLib `tools/sch_labels.py`
   `compact_label()` (O[23],...,O[0] -> O[23:0]); the wires' lab= follow.
3. Placement (item 10, section 3, under the guidelines of item 15, section 5): every instance other than
   the title, the ports and the labels is a block that moves with its stub wires and labels (only what
   is joined to it through wires and labels; a block joined directly to another instance stops the
   placement). A stub wire the drawing left detached from its pin (KM_COEFF_GEN5's registers: the D[n] stub
   40g off the QP pin) joins the block of the nearest pin offering it, within `stub_tol`
   (`tools/fix_in_place.yaml`, 50g), so it moves with the block like every other stub. Blocks are placed by
   SimLib `tools/place.py` `place()`; with `array-by-class` enabled, the classified blocks are then
   re-formed into uniform arrays (step 4b).

**What is never changed.** Connectivity. After the fix the cell is netlisted again and compared with the
baseline — the repaired schematic taken at the gate, step 1b (report line 2b), before label compaction
(designer 2026-12-15): if the Verilog netlist differs in any way, the .sch is reverted (REVERTED) to its
pre-placement repaired state, and the diff is kept in `verilog.diff`. An identical netlist across placement
changes is what makes a placement change valid. The SPICE netlist is compared and reported too. Pin moves made by the pin phase and
their parent updates follow item 0. One layout is made (not the alternatives of item 15.7) unless the
designer asks for more.

**The tool.** Run from the CarrySave root:

    vy tools/fix_in_place.py LIB/sch/CELL.sch [--yes] [--dry-run] [--labels-only]

- `--dry-run`: nothing in std28_lib is written; the pin phase only reports (`--check`); the proposed
  .sch goes to the run folder (`new/`), not to the library. The identity check compares against the repaired
  baseline in every mode; the last report line compares against the committed original.
- `--yes`: the pin phase's dialog is accepted without interaction. The comparison is then against the
  state after the pin phase.
- `--labels-only`: steps 1, 1b, 3 and 5 only (no pin phase, no placement; the netlist gate of step 1b
  still runs): the labels are compacted, detached stubs are repaired (translated onto their pins, at most
  `stub_tol` away), and no block moves. Use it for benches and hand-drawn layouts (designer 2026-12-10,
  first used on km_tb_lib TST_CMPLX_FLTR3E; the first allowed change of item 17).
- Exit status 0 when the Verilog netlist is identical to the baseline, 1 when it changed (REVERTED),
  2 when the schematic does not netlist at all (fatal, nothing placed).

Every run makes a run folder `docs/sch_review/<CELL>/fix_<stamp>/` (CELL = the cell name, stamp = the
run's date and time) containing: the original .sch and .sym, `before.png`, `orig_net/` (the Verilog and
SPICE netlists of the original), `pin_phase.log`, `report.txt` (one line per step), `new_net/` (the
netlists of the proposal), `after.png`, and `verilog.diff` when the Verilog netlist changed. In a real
run also `base_net/` (the baseline netlists, taken after the pin phase).

**Reviewing a dry run before deciding it is adequate.**

1. Run with `--dry-run`.
2. Read `report.txt`: the pin phase's verdict, how many labels were compacted (with examples), which
   blocks moved where (strategy and moves), and the netlist verdicts.
3. Compare `before.png` with `after.png` (both on the landscape 1600x1000 canvas, item 15.10v):
   - against item 13 (section 4): even empty space, nothing jammed against an edge or floating, the
     text-size hierarchy;
   - against item 15's guidelines (section 5), in particular 6b — buffers and drivers never at the
     right or bottom; place.py does not yet keep drivers out of the bottom row, so always check it;
   - against the three rules of the designer's hand fix of KM_COEFF_GEN5 (example below: a grid aligned
     on the blocks themselves, no empty band between groups, the left column snug under the ports),
     which place.py does not do yet (= rules `grid-aligned`, `no-empty-band`, `left-column-snug` in
     `tools/fix_in_place_rules.yaml`).
4. Adequate: run again without `--dry-run` (add `--yes` if the pin phase's dialog should be accepted
   automatically); the tool writes the .sch, netlists it, and reverts on any Verilog difference. Check
   the last lines of `report.txt`.
5. Not adequate: do not install it. Either move the blocks by hand in the proposal (`new/CELL.sch`),
   each block with its stub wires and labels (the KM_COEFF_GEN5 way, example below), or keep the
   original layout and change only the labels (`--labels-only`). Then repeat the dry run, or run for
   real.
6. After a real run the designer continues by hand from the fixed cell.

**The rules, for iteration.** `tools/fix_in_place_rules.yaml` lists every rule of the process — what may
change, what must never change, what the reviewer checks in a proposal, and the layout rules. The script
reads it: a rule with `status: enforced` is applied — `classify-first` (designer 2026-12-15) classifies every
block before the placement (start of step 4: driver, peripheral or instantiation; the instantiations grouped
by fuzzy comparison — the same cell, or the same name stem with the same pin-direction signature);
`keep-frame-clear` (enforced, designer 2026-12-15) runs as the first pass of step 4b — the title bar never
moves, the pin phase places the pins, and any unit touching the title band or the pin column is moved clear
before anything is grouped, so the grouping starts from an overlap-free sheet — and the six layout rules (`array-by-class` — each classification re-formed into one uniform array, signal order,
landscape preferred — then `grid-aligned`, `left-column-snug`, `drivers-never-bottom`, `no-empty-band` and
`close-gaps`, which slides each unit up-and-left (then left-and-up if that cannot move it) into the open
space keeping a margin, designer 2026-12-15, and `check-spacing`, which re-measures every block pair after
the moves and reports any whose edges fall under `min_gap` 30g, designer 2026-12-15) run after
`tools/place.py` has placed the blocks (step 4b, logged in `report.txt`; `array-by-class` runs first, so its
arrays are the beginning point the finishing fixes and the designer continue from), each with its tunable
numbers in `params:` (grid units, 1g = one xschem grid unit); `--try ID` applies a rule for one run
whatever its status. `status: review` rules are checked by the reviewer (Claude, per this section); `status: todo`
rules with a hook are implemented but not applied until set to `enforced`. Improve the rules there.

### The sandbox mode (iterating the rules on copies)

`vy tools/fix_sandbox.py CELL` works in `out/sandbox/<CELL>/`: `orig/` (pristine copies of the cell's
.sch/.sym — the baseline; hand edits to
the cell itself belong here), `work/` (regenerated from `orig/` at every run — the modified .sch/.sym
that xschem shows), `rules.yaml` (a copy of the rules file this loop iterates on) and `state.yaml` (the
xschem PIDs it opened). None of the sandbox .sch/.sym ever replaces a library cell: the real change
happens by then running `tools/fix_in_place.py` on the real cells, with the dry-run review above.

### The iteration procedure (first used on km_lib KM_COEFF_GEN5, 2026-12-15)

1. Run: `vy tools/fix_sandbox.py CELL --try ID1,ID2` (or set the rules to `status: enforced` in the
   sandbox's `rules.yaml` to apply them on every run). The run executes `tools/fix_in_place.py` on the
   work copy (pin phase scoped to the sandbox with `--sandbox`, no dialog) and renders.
2. View: the xschem window the run opens on DISPLAY=:1 (one window at a time, item 15.10iv), or the run
   folder's renders `before.png` / `after.png` (`docs/sch_review/<CELL>/fix_<stamp>/`) and `report.txt`
   (the rule passes log what they moved).
3. Change the rules: edit `out/sandbox/<CELL>/rules.yaml` — a rule's wording, its `status`, or its
   `params:` (the numbers the pass reads, in grid units); or try a variant with `--try ID` without
   editing the file. Hand edits to the cell itself go into `orig/`: they become the baseline the rules
   are judged against, and `work/` is regenerated from it.
4. Re-run and view again (steps 1-2). The Verilog netlist check guards every run: any connectivity
   change is reverted (REVERTED), so a bad rule cannot corrupt the cell.
5. When the rules are satisfactory: `--close` (close the xschem windows the mode opened), then
   `--install` (copy the sandbox's `rules.yaml` over `tools/fix_in_place_rules.yaml` — only the rules),
   and commit the rules file.
6. The real change: `tools/fix_in_place.py` on the real cells, with the dry-run review above.

### Suggestions for the first iteration (from that first run; the counts are its `report.txt`)

- `drivers-never-bottom`: the first version exempts anything already in the port column's left band, so
  `INV[23:0]` stayed in the bottom band at x = 240g (the pass moved only `BUFC[3:0]`). Decide whether
  "bottom but near the left" violates guideline 6b, and drop or narrow the exemption.
- `no-empty-band`: with `y_tol: 60` the lone `X2` (JKER_4X2) shares a band with the tie cell
  `TILO[23:0]` (10g below it) and is not seen as lone, so the pass stayed silent. Decide whether
  peripherals count in lone-detection, and/or lower `y_tol`.
- `grid-aligned` (17 blocks snapped to their columns/rows) and `left-column-snug` (4 peripheral blocks
  moved up 40g) fired cleanly on that run; their `params:` (`x_tol`, `y_tol`, `max_snap`, `min_count`;
  `margin`, `gap`) are the next candidates once the two above are settled.

**Examples.**

- KM_COEFF_MULT5 (2026-11-29): the first in-place fix.
- TST_CMPLX_FLTR3E (2026-12-10, `--labels-only`): the eight recorder inputs of
  km_tb_lib/sch/TST_CMPLX_FLTR3E.sch were bit-blasted (`Z,Z,Z,Z,X0R[19],X0R[18],...,X0R[0]`, likewise
  X0Q..X3Q) and ran over the DUT and the port column.
    vy tools/fix_in_place.py ~/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_CMPLX_FLTR3E.sch --labels-only --dry-run
    vy tools/fix_in_place.py ~/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_CMPLX_FLTR3E.sch --labels-only
  The first writes only the proposal (run folder new/); after looking at after.png, the second writes the
  .sch. Result: 8 labels compacted (`4*Z,X0R[19:0]` ... `4*Z,X3Q[19:0]`; 16 lines of the .sch, the 8 labels
  and the lab= of their 8 wires), nothing moved, Verilog and SPICE netlists identical to the original's.
  Run folders: CarrySave docs/sch_review/TST_CMPLX_FLTR3E/fix_20261210-172124 (dry run), fix_20261210-172211.
- KM_COEFF_GEN5 (2026-12-11, drawn before the generators worked): `--dry-run`, then after.png
  reviewed against item 15: place.py put the inverter row INV[23:0] and the clock buffers BUFC[3:0] at the
  bottom (breaks guideline 6b). They were moved, each with its stub wires and labels, to the left column under
  X2 (moved/ in the dry-run folder), the run was repeated with `--yes`, the moved .sch installed over the written
  one, and both netlists compared again with orig_net/: identical. Always check 6b in after.png: place.py does
  not yet keep drivers out of the bottom row. Folders: docs/sch_review/KM_COEFF_GEN5/fix_20261211-112102 (dry
  run, moved/), fix_20261211-112229; std28_lib commit fa831e9b.
  The designer then redrew it by hand (2026-12-11 11:44), and the differences are rules for every layout:
  a) A grid of like blocks is aligned on the blocks themselves: every column at one x, every row at one y,
     equal pitch (R1-R15: columns x = 560, 1000, 1440, pitch 440g; rows y = 430 ... 910, pitch 120g).
     place.py had placed each block by its label widths (columns ragged by up to 120g: x 610-730, 1050-1160,
     1490-1520), which looks unplanned.
  b) No empty band between groups: a small block fills the gap in a partial row of a band rather than
     sitting alone between the bands. X2 (JKER_4X2, the update-pulse flip-flop) went from the left at
     (420,430), which pushed the register grid down to y = 610 and left a 280g empty band under the
     adders, to the end of the second adder row (1660,250), making the top band 4 + 4 blocks; the grid
     moved up 180g.
  c) The left column of small blocks (tie cells, INV[23:0], BUFC[3:0]) is kept snug under the ports
     (INV, BUFC moved up 80-110g).
  Check a) and b) in after.png before showing a layout; place.py does neither yet.
  (= rules `grid-aligned`, `no-empty-band`, `left-column-snug` in `tools/fix_in_place_rules.yaml`.)

17) The in-place process (designer 2026-11-29, "YET TO DO" then): a process that improves existing
    schematics in place, but makes only changes that are certain not to break them. It exists:
    `tools/fix_in_place.py` (this section), used since 2026-11-29; its first allowed change is label
    compaction, `--labels-only` (designer 2026-12-10). The list of allowed changes and the review rules
    are `tools/fix_in_place_rules.yaml`; an improvement that is not in that list is still made by
    generating a new schematic (item 12i).

## 9. Where the rest is documented (item 14)

14) Where the rest is documented: SimLib `docs/DSP_Schematic.md` (generated from `docs/DSP_Schematic.yaml`;
    command-line options, how the schematic is drawn, test bench timing); SimLib `tools/dsp_schematic.yml`
    (all layout numbers and text templates); the commands in context in CarrySave `docs/procedures/flow.md` 3.5–3.7.

## Appendix: Filter_3E design note (not part of this procedure)

**Filter_3E (docs/designs/Filter_3E.pdf): first block (confirmed 2026-11-26)**
x = In; k1..k4 = 1/4, implemented as arithmetic shift right by 2 (>>2).
Shifts are applied to each operand before the add/subtract (may change with multipliers).
Registers R1..R4 left to right (R2 is the z^-1 in the second integrator's feedback). Out = R4.
  R1_in = R1 + (x>>2) - (R3>>2)
  C     = R2 + (R1>>2) - (R3>>2)
  R2_in = C
  R3_in = C + (x>>2)
  R4_in = R4 + (R3>>2) - (R4>>2)
Each simulation cycle: compute all register inputs from the current register outputs and x,
then, after all inputs are computed, set every register output to its input.

How to write the YAML, run the simulation and plot: docs/procedures/python_sim.md.