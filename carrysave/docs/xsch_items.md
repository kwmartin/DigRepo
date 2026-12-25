# The derived items of a schematic: `lib/xsch_items.py`

The program finds, in an xschem schematic, what each instance is (a port, a label, the title, or a real circuit instance) and where its
pins are, and checks that every wire end meets a pin or another wire, and that every pin meets a wire or another pin. It works on the records read by `lib/xsch_parser.py`
(`docs/xsch_parser.md`) and builds the first derived items of `docs/schem_transforms.md` section 4, the items the rules will select.
Settings and texts: `lib/xsch_items.yaml`. All paths are from the CarrySave folder.

Contents: [How to run it](#how-to-run-it-and-how-to-step-through-it-in-the-debugger) · [1. In short](#1-in-short) ·
[2. What every subroutine does](#2-what-every-subroutine-does) · [3. Symbols and pins](#3-symbols-and-pins) ·
[4. Loose wire ends](#4-loose-wire-ends) · [5. km_lib](#5-km_lib-2026-12-19) ·
[6. Stepping through the example](#6-stepping-through-the-example-in-the-debugger) · [7. Words](#7-words-and-symbols) ·
[8. Line by line](#8-line-by-line)

**The example used throughout** is km_lib `sch/KM_S2DB_1X2.sch` (std28_lib `km_lib/sch/KM_S2DB_1X2.sch`,
`example: file:` in the YAML), a single-ended to differential buffer of four inverters. It is small (21 instances, 21 wires) and
has one inverter that is turned and mirrored, INV_3:

    C {diglib28/sym/INV1_1X1.sym} 1170 680 3 1 {name=INV_3 spiceprefix=X}

(at x = 1170, y = 680; 3 quarter turns; mirrored). Following its pin OUT to the schematic is the main worked example.

## How to run it, and how to step through it in the debugger

From the CarrySave folder (`vy` is the project's Python; `docs/README.md` says how to get it):

| Command | What it does |
|---|---|
| `vy lib/xsch_items.py` | checks every schematic of km_lib (`library:` in the YAML), prints the totals, writes `out/xsch_items/report.yaml` |
| `vy lib/xsch_items.py FOLDER` | the same for another folder |
| | both skip the pairs on the do_not_check list (`lib/do_not_check.yaml`, `docs/xsch_skip.md`); `--check FILE` and `--fix FILE` take the file's pair off it |
| `vy lib/xsch_items.py --check FILE.sch [FILE.sch ...]` | **the design rule check** (section 4.4; a relative path such as `km_tb_lib/sch/CELL.sch` is also looked for under std28_lib): every fault of each schematic, with its place, file line and nearest instance pin; exit status 1 if any |
| `vy lib/xsch_items.py --fix FILE.sch [FILE.sch ...]` | the same check, after **putting back stubs moved off their pins** by accident (section 4.5); each move is listed, the old file kept in `out/xsch_items/fix/` |
| `vy lib/xsch_items.py FILE.sch` | every step for one schematic |
| `vy lib/xsch_items.py --example` | every step for the example (section 6.3) |
| `vy lib/xsch_items.py --debug` | the example's steps, then the debugger, stopped at the start of `run`, then in `derive`, `dangling` and `floating` |

The debugger commands needed first: `c` (continue to the next stop), `n` (next line), `unt N` (continue to line N), `p NAME` (print), `q`
(quit). More in section 6.1.

## 1. In short

In: a schematic's text. Out: its instances (kind, name, net name, symbol, pins in the schematic), its wires, the symbols not found,
the wire ends that touch nothing, and the pins that touch nothing.

| Step | What happens | The example |
|---|---|---|
| 1. Records (`xp.parse`) | the parser of `docs/xsch_parser.md` | 21 instance records, 21 wires |
| 2. Symbol files (`find_symbol`) | each symbol name looked up on xschem's search path | 9 different symbols, all found |
| 3. Symbols (`load_symbol`) | each symbol's kind (from its `type=`) and its pins (the centres of its pin boxes) | INV1_1X1: an instance; pins IN (0, 30), OUT (60, 30), VDD,VSS (0, 50) |
| 4. Pins placed (`place`) | each pin moved to the schematic: mirror, turn, shift | INV_3's OUT: (60, 30) -> (1200, 740) |
| 5. Items (`derive`) | the instances with kind, name and placed pins; the wires | 4 ports, 12 labels, 1 title, 4 instances |
| 6. Loose ends (`dangling`) | every wire end must meet a pin or another wire | 0 of 42 |
| 7. Floating pins (`floating`) | every pin must meet a wire or another pin; a label or port that does not is a fault | none |

### 1.1 The idea: an instance is what its symbol says it is

A schematic does not say which instances are ports or labels; it only names their symbols (`devices/ipin.sym`,
`custom_devs/lab1_pin.sym`). The symbol file says it, in its `K` block: `type=ipin`, `type=label`, `type=logo`. So every symbol is read,
once, and its type decides the kind. This is also how xschem itself decides (a label is anything whose symbol has `type=label`), so
the program agrees with xschem even for the designer's own label symbols in `custom_devs/`.

Likewise a schematic does not say where an instance's pins are. The symbol gives them in its own coordinates; the instance's position,
rotation and mirror move them onto the schematic. Only then can a rule ask "is this wire connected to that pin?".

### 1.2 The idea: a check that the placing is right

Nothing in a schematic file states where the pins ended up, so the placing cannot be compared with an answer. But in a schematic drawn
on the grid, every wire end meets a pin or another wire: that is how a wire is connected. So if the pins are placed right, almost no
wire end is left touching nothing; if the turn or mirror were wrong, wire ends at turned instances would be left loose. Section 4.2
shows that the check tells the two apart.

## 2. What every subroutine does

| Function (line) | In | Out | What it does, and why |
|---|---|---|---|
| `find_symbol` (line 24) | a symbol name | its file, or `None` | tries each folder of the search path in order, as xschem does |
| `load_symbol` (line 33) | a symbol file | kind, pins | reads the symbol with the parser; kind from `type=`; pins = centres of the `B` boxes on layer 5. Cached: each file is read once |
| `place` (line 53) | a point of a symbol, an instance | the point in the schematic | mirror, turn, shift (section 3.2) |
| `derive` (line 62) | a schematic's text | instances, wires, missing symbols | the derived items |
| `on_wire` (line 81) | a point, a wire | 1 or 0 | is the point on the wire, ends included |
| `dangling` (line 89) | the derived items | the loose wire ends | the check of section 1.2 |
| `floating` (line 103) | the derived items | the pins that touch nothing | the check of section 4.3 |
| `bits` (line 118) | a label's net name | the set of single nets it stands for | comparing net names bit by bit (section 4.3) |
| `ranges` (line 138) | a set of single nets | the same written as ranges | short report lines |
| `sort_floating` (line 156) | the derived items, the pins that touch nothing | faults, joined by name, open | section 4.3 |
| `groups` (line 170) | the derived items | the wires joined into groups | finding stubs |
| `groups.top` (line 174) | a wire number | the head of its group | `groups` |
| `touches` (line 185) | wires, a point | 1 if the point lies on one of them | the stub checks |
| `detached` (line 190) | the derived items, the loose ends | the detached stubs | `stub_moves` |
| `stub_moves` (line 211) | the derived items, loose ends, floating pins | the stub moves, the undecided pins | section 4.5 |
| `whole_moves` (line 255) | the derived items, the stub moves | stub moves left, instances to move back | section 4.5 |
| `clear` (line 269) | a stub and a shift | 0 if the move would touch something connected, else its score | `stub_moves` |
| `shifted` (line 289) | one record's text and a shift | the text with its place shifted | `apply_moves` |
| `apply_moves` (line 299) | the derived items, the moves | the new text of the file | `write_fix` |
| `width` (line 311) | a net name | how many nets it stands for, copies counted | section 4.6 |
| `copies` (line 325) | an instance name | how many copies an array instance stands for | section 4.6 |
| `pin_nets` (line 330) | the derived items | for each instance pin, the labels joined to it | section 4.6 |
| `width_faults` (line 347) | the derived items | the labels of the wrong net count | section 4.6; also stops `stub_moves` on a changed symbol |
| `stale_labs` (line 357) | the derived items | the wires whose `lab=` names none of the labels on them | section 4.7 (a warning) |
| `reaching` (line 375) | the derived items | the single nets that reach an instance pin | `dead_ports` |
| `dead_ports` (line 391) | the derived items | the ports whose nets reach no instance pin | section 4.8 (a fault; some bits only, a warning) |
| `shorts` (line 405) | the derived items | the groups of wires with two net names | section 4.8 (a warning) |
| `duplicates` (line 420) | the derived items | the names used more than once | section 4.8 (instances and ports a fault, labels a warning) |
| `zero_wires` (line 430) | the derived items | the wires of zero length | section 4.8 (a warning) |
| `nearest` (line 435) | a point, the derived items | a text | the instance pin nearest to the point: where a stub probably belongs |
| `check_file` (line 444) | a schematic file | 1 if it has a fault, else 0 | the design rule check of section 4.4; prints every fault |
| `stub_lines` (line 511) | a stub | its file lines, as text | report lines |
| `write_fix` (line 517) | the file, its text, the moves | 1 if a fault is left, else 0 | `--fix`: makes the moves, keeps the old file, writes the new one, checks it again |
| `check_tree` (line 542) | a folder | totals | checks every schematic; writes the report |
| `run` (line 611) | a schematic's text | items, loose ends, floating pins | the example's chain |
| `main` (line 620) | the command line | — | the ways to run it |

## 3. Symbols and pins

### 3.1 Finding a symbol, and its kind

The search path is the `XSCHEM_LIBRARY_PATH` of `/home/martin/.xschem/xschemrc`, in its order (`search_path:` in the YAML):

1. `/home/martin/.xschem/xschem_library` (it has `devices/`: `ipin.sym`, `opin.sym`, `title.sym`, ...)
2. `/usr/local/share/xschem/xschem_library/devices`
3. std28_lib (`custom_devs/`, `diglib28/`, `km_lib/`, ...)
4. SimLib `std_dig_lib`
5. `/home/martin/.xschem/std_dig_lib`

The kinds (`kinds:` in the YAML):

| `type=` in the symbol | Kind | The example |
|---|---|---|
| `ipin`, `opin`, `iopin` | port | 4: IN, OUTP, OUTN, VDD,VSS |
| `label` | label | 12 (`lab1_pin.sym`, `lab_pin2.sym`, `lab1_wire.sym`) |
| `logo` | title | 1 (`title.sym`) |
| anything else (`primitive`, `subcircuit`, ...) | instance | 4: INV_1 to INV_4 |

A pin is a box (`B` record) on layer 5 with a `name=`; its place is the box's centre. INV1_1X1's pin OUT is
`B 5 57.5 27.5 62.5 32.5 {name=OUT dir=out sim_pinnumber=2}`, centre ((57.5 + 62.5)/2, (27.5 + 32.5)/2) = (60, 30).

### 3.2 Placing a pin: mirror, turn, shift

An instance record gives x, y, `rot` (0 to 3 quarter turns) and `flip` (1 = mirrored). A point (x, y) of the symbol goes to the
schematic in three steps:

1. mirror, if `flip` = 1: x becomes -x;
2. turn by `rot` quarter turns: rot 0 keeps (x, y); rot 1 gives (-y, x); rot 2 gives (-x, -y); rot 3 gives (y, -x);
3. shift by the instance's x and y.

This is the order and the formulas of xschem's own `ROTATION` macro in its C source, with the symbol's origin as the turning point.
(xschem's y axis points down the page, so rot 1 looks like a quarter turn clockwise on the screen.)

**The example by hand.** INV_3 at (1170, 680), rot 3, flip 1; pin OUT at (60, 30):

| Step | Formula | Values | Result |
|---|---|---|---|
| mirror | sx = -x | -60 | (-60, 30) |
| turn, rot 3 | (y, -sx) | (30, -(-60)) | (30, 60) |
| shift | + (1170, 680) | (30 + 1170, 60 + 680) | (1200, 740) |

In the program, `place` has these as `sx` = -60, `rx` = 30, `ry` = 60 and returns (1200.0, 740.0). The schematic has a wire
`N 1200 770 1200 740 {lab=OUTN}` ending exactly there; pin IN, (0, 30), goes to (1200, 680), where `N 1200 680 1200 630 {lab=OUTP}` ends.

## 4. Loose wire ends

### 4.1 The check

A wire end touches something if it is at a pin's place (to 0.001) or lies on another wire (at its end or anywhere along it: xschem joins
a wire end that lands in the middle of another wire). Otherwise it is loose. Loose ends are what rule `no-detached-stubs` of
`docs/schem_rules_inventory.yaml` forbids (item 8 step 1b of `docs/procedures/xschem_drawing.md`): a stub left behind when a symbol's pins
moved.

### 4.2 Does the check tell a right placing from a wrong one?

A one-off test (2026-12-19, a script in the session's scratch folder, not kept) ran the check on the first 300 schematics of km_lib, sorted by name, twice:
with `place` as above, and with the turn's sense reversed (rot 1 and rot 3 exchanged). Loose ends: 557 with the right placing, 789 with
the wrong one. So the check sees a wrong turn. (The difference is not larger because most instances are not turned at all, rot = 0.)

### 4.3 Pins that touch nothing (added 2026-12-19)

The other side of the same question: every pin should meet a wire (at its end or along it) or another pin (a label put directly on an
instance's pin). A pin that meets neither is **floating**.

- A floating **label or port** is **joined by name** if every one of its nets is also named by a label or port that does touch a wire
  or a pin: xschem joins every item carrying the same net name, wherever it is drawn. Not a fault (designer, 2026-12-19); listed.
  Names are compared bit by bit (`bits`, line 118): `A[15:8]` is joined if `A[15]` to `A[8]` are each named somewhere, in any form
  (`A[15:0]`, a list such as `A[15:8],CLK`, or `4*VSS`-style copies).
- A floating label or port with a net named nowhere else is a **fault**: that net reaches nothing. The report lists those nets, as
  ranges (`ranges`, line 138).
- A floating **instance pin** may be left open on purpose (an unused output; item 10v of `docs/procedures/xschem_drawing.md` allows pins
  that look unconnected), so it is counted separately as an *open* pin, not as a fault.

The two checks see different faults. In km_lib `sch/KM_ROMPPLN_8X12B.sch` (2026-12-19): the stubs of ROM16_10's outputs OUT7 to OUT9 were
drawn at x = 900 to 920 instead of 960 to 980, so `dangling` sees their 6 loose wire ends, and `floating` sees the 3 pins and their 3
labels (at x = 980) touching nothing; REG1 was placed 70 to the left of its stubs, so its 6 pins float, and `floating` lists them by name.
That file: 13 loose wire ends, 3 floating labels, 10 open instance pins.

Joined by name: `km_lib/sch/TST_2CMPL_INVRT.sch` draws its 23 ports as one column at x = 160 with no wire, and names their nets on
labels at the instances (e.g. `CLK` on label g9; `C_[11:0]` through `C_[7:0]` on g24 and `VSS,VSS,VSS,VSS,C_[11:8]` on g27, file
line 86): 0 faults, 23 joined by name.

### 4.4 The design rule check, `--check` (added 2026-12-19)

`vy lib/xsch_items.py --check FILE.sch [FILE.sch ...]` is the required design rule check of item 13v of
`docs/procedures/xschem_drawing.md` and step A0 of `docs/procedures/cell_check.md`. For each schematic it prints a head line (its faults,
its labels joined by name and its open instance pins), then one line per finding (templates `check_...` in the YAML):

| Finding | Fault? | What is printed |
|---|---|---|
| the parser cannot read the file | yes | its verdict and message |
| a symbol not found on the search path, or not readable | yes | the symbol name |
| a loose wire end (section 4.1) | yes | its place, the file line and text of its wire, the nearest instance pin |
| a floating label or port with a net named nowhere else (section 4.3) | yes | the label's name and net, its place, the nets named nowhere else, the nearest instance pin |
| a floating label or port joined by name (section 4.3) | no | the label's name and net, its place |
| a label whose net count fits neither the pin's width nor that times the instance's copies (section 4.6) | yes | the label, its net count, the pin, its instance, place and width |
| a wire whose `lab=` names none of the labels on its wires (section 4.7) | no: a warning (`warn`) | the file line and text of the wire, the labels' names |
| an open instance pin (section 4.3) | no: may be meant | the pin, its instance, its place |

The exit status is 1 if any file has a fault, else 0, so a script or hook can stop on it. The nearest instance pin is measured along x
plus along y (as a wire would run); it is a hint where the stub or label probably belongs, not a certainty.

Two results of 2026-12-19 (files in std28_lib `km_lib/sch/`):

    KM_OSC_STG_GF2.sch: 1 faults, 0 labels or ports joined by name only, 0 open instance pins
      FAULT  floating label g101 (OUT) at (1230, 430): OUT named nowhere else; nearest instance pin: O of TARY2[18:21] at (1270, 480), 90 away
    TST_DIG_FLPS28A.sch: 1 faults, 0 labels or ports joined by name only, 0 open instance pins
      FAULT  floating label l9 (L1C) at (730, 480): L1C named nowhere else; nearest instance pin: QP of LTCH1 at (690, 480), 40 away

`KM_ROMPPLN_8X12B.sch`, after the designer's fixes: 0 faults, exit status 0. `TST_2CMPL_INVRT.sch`: 0 faults, 23 labels or ports joined
by name only.

Not seen by the check: a net used only inside a behavioural expression. `km_lib/sym/AMP_BEH2.sch` uses its ports INP and INM in the
`FUNC=` of a B source (`V(INP,INM)`), not through labels, so both are reported as faults; its two ports named INM (g1, g3) are a fault
of their own.

### 4.5 Stubs moved off their pins, and `--fix` (added 2026-12-19)

The idea (designer, 2026-12-19): the xschem editor sometimes moves a stub wire by accident, or moves an instance and leaves its stubs
behind. That leaves a pattern which is easy to see: a short group of wires touching no instance pin, with a loose end, near an
instance pin that touches nothing; and shifting the stub by one amount puts its loose end exactly on that pin. Putting it back is then
only that shift.

How a move is chosen (`stub_moves`, line 211):

1. **Detached stubs** (`detached`, line 190): groups of connected wires that touch no instance pin, have a loose end, and are no longer
   than 100 in all (`stub: max_length` in the YAML: a long net drawn with wires is never moved). Labels on the stub move with it.
2. **Fits**: for each open instance pin, each detached stub within 100 of it (`stub: max_move`, along x plus along y), and each of the
   stub's loose ends: the shift that puts that end on the pin. A fit is kept only if the shifted stub touches that pin and nothing
   else that is connected: no other instance pin, no other wire, no connected label (`clear`, line 262). Each fit scores 1, plus 1
   for each floating label the shifted stub would join (a stub moved away from its label as well as from its pin).
3. **One shift per instance**: a stub moved by the editor usually moves with its neighbours, so for each instance the shift with the
   highest total score over its pins is taken. A tie leaves the instance's pins undecided.
4. **Net counts agree** (added after the first real run, see below): a stub's label must have the pin's net count (or that times the
   instance's copies), and an instance that already has a label of the wrong net count on one of its pins gets no moves at all: its
   symbol has probably changed since the schematic was drawn, and a stub that merely fits is then no evidence.
5. **Unique**: a move is made only if it is the only one for its pin and its stub is wanted by no other pin. Anything else is listed
   as undecided (`?`), never guessed.
6. **An instance moved off all its stubs** (`whole_moves`, line 248): if every pin of an instance has a move, all with one shift, it is
   the instance that moved: the instance is moved back instead, and its stubs stay.

`--check` lists each move it would make as `FIX?`; `--fix FILE.sch` makes them (`write_fix`, line 415): it changes only the coordinates
in the lines of the moved wires, labels and instances (every other line stays byte for byte), checks that each pin it fixed now touches
its stub, keeps the old file as `out/xsch_items/fix/NAME.YYYYMMDD-HHMMSS.sch`, writes the new one, lists every move (`FIXED`, with the
file lines), and checks the file again.

Tested on a copy of `km_lib/sch/KM_ROMPPLN_8X12B.sch` broken the ways the designer's earlier version was (the stubs of ROM16_10's OUT7
to OUT9 shifted 60 to the left, ROM16_1's VDD,VSS stub with its label 50 to the right, and REG1 moved 70 to the left): `--fix` moved
the three stubs by (60, 0), the VDD,VSS stub and label g1 by (-50, 0), and REG1 back by (70, 0), and the result was identical, byte for
byte, to the designer's file.

On km_lib (2026-12-19) the first version proposed 14 stub moves in 8 schematics; `--fix` made them. The net-count check (section 4.6),
added afterwards, showed 3 of them wrong, and they were undone from the kept copies:

- `KM_OUTDVDR2.sch`, `KM_OUTDVDR3.sch`: the stub labelled OSCAN (1 net) lay at y = 600, where CLK_DVDR has no pin; it was moved onto
  CP,CN (2 nets).
- `DIG_PLL_CVR_BEH.sch`: a VSS stub was moved onto PD_EXT of DIG_PLL, whose other left-side labels sit one pin off (PBUS_A[4:0] on
  EXT_WRT): a changed symbol.

The 11 kept connect what was clearly meant: MP2's bulk to VCC (`KM_SW1_LNA`, `KM_SW2_LNA`, `KM_SW4_LNA`), ADDR2R[15:0] to IN[15:0], RG2R0
to INVRT and VDD,VSS of CMPL1R and CMPL1Q (`M1M_QD_GNRT5`), TUNE and PHA[0:7] to TUNE and PH[0:7] of DCO_BEN (`RD_DCO5_AMS`). With the
safeguards of step 4 it now proposes no moves in km_lib, and lists 8 pins as undecided.

The designer's own fix of `RD_DCO5_AMS.sch` (2026-12-19) moved a larger group: the V_IOSC wire (150 long), its label, the resistor ROSC
and its VDDH stub, by the same (-80, -20). That is beyond a stub (an instance in the group, longer than `max_length`), and DCO_BEN has
labels of the wrong net count on its left side, so step 4 would now refuse any move on it.

### 4.6 Net counts (added 2026-12-19)

A label on a pin must name as many nets as the pin takes: the pin's width (`width`, line 311: `DCAL[7:0]` is 8, `UP,UN` 2, `4*VSS` 4), or,
on an array instance of k copies (`copies`, line 325: `BFR[0:3]` is 4), k times that. `width_faults` (line 347) lists every label joined
to an instance pin (`pin_nets`, line 330: on the pin itself, or on the wires that touch it) whose net count is neither. Ranges anywhere
in a name count, and two ranges multiply: `IN_[7:0]_0` is 8 nets, `D[15:0][7]` 16.

It catches what touching cannot: labels drawn one pin off, after a symbol's pins changed. In `RD_DCO5_AMS.sch` every label on DCO_BEN's
left side sits one pin (20) below its own pin, so each stub touches a pin, but the wrong one: DP,DN (2 nets) on DCAL[7:0] (8),
DB[6:0] (7) on DPR[4:0] (5), and 5 more.

km_lib (2026-12-19): 306 such labels in 23 schematics; 256 of them in `sch/KM_ROMPPLN_8X20.sch` (12-net labels such as O0_[11:0] on X1's
20-net pins OUT0_[19:0]), the rest 1 to 8 per file (e.g. `sch/MTCH4_custom.sch`: VDD,VSS on X1's VSSA; `sch/MLT16X16.sch`: VSS on
CLABC_1's CI[1:0]). A single net on a multi-net pin (VSS on CI[1:0]) is counted as a fault too; whether xschem accepts it is for the
designer to judge.

### 4.7 Out-of-date wire names (added 2026-12-19)

Each wire in a schematic file carries a `lab=`: the net name xschem worked out for it when it last wrote the file. xschem does not draw
it and does not use it when it netlists (it works the names out again from the labels), but it is written in the file. After a label is
renamed or replaced it keeps the old name until xschem next really writes the file. In `km_lib/sch/RD_DCO5_AMS.sch` (2026-12-19) the
stub at y = 500 kept `lab=TDOSC[7:1]` (file line 72) after the designer put label g86 DA[7:0] on it.

`stale_labs` (line 357) lists every wire whose `lab=` is none of the net names of the labels and ports on its group of connected wires;
a group without labels (a net xschem names itself, such as `#net12`) is not checked. It is printed as a warning (`warn`), not counted as
a fault.

Checked against xschem 3.4.8RC (2026-12-19): copies of four schematics with warnings (`km_lib/sch/KM_DEC_3X8.sch` 64, `KM_MTCH16.sch` 88,
`KM_TERM1.sch` 37, `EXOR_DIFF_GF2.sch` 27) were rewritten by xschem; afterwards each gave 0 warnings, so the check finds what xschem
itself would change, no more and no less. The kinds seen: single bits written another way (label `DN[2]`, wire `lab=DN2`), and old names
(in `EXOR_DIFF_GF2.sch`, wires noted OP on the net labelled ON).

How to bring them up to date: xschem rewrites every wire's `lab=` whenever it really writes the file. A plain save of an unchanged
schematic does not write it; Save As onto the same name, or any edit and then a save, does. Headless, run from std28_lib with the file
not open in xschem:

    xschem -q -x --command "xschem rebuild_connectivity; xschem saveas LIB/sch/CELL.sch schematic; exit" LIB/sch/CELL.sch

On a copy of `RD_DCO5_AMS.sch` this changed only file line 72. On other files xschem also puts the records into its own order (on
`KM_DEC_3X8.sch` 87 lines changed), so the change is larger than the names alone.

Done for km_lib on 2026-12-19 (std28_lib commit 5b6c88c7): all 251 schematics with warnings were re-saved by that command, each kept
only if its SPICE netlist (`xschem -n -s`, comment lines dropped) was identical before and after, no `lab=` was left out of date, and the
counts of this check were unchanged; all 251 passed, in 115 s. xschem also dropped 2 wires of zero length (in `KM_PRP_DAC1.sch` and
`KM_PRP_DAC1_NR.sch`), so km_lib now has 106308 wire ends and 0 out-of-date `lab=`.

### 4.8 Ports reaching nothing, two-name groups, duplicate names, zero-length wires (added 2026-12-19)

Four further checks (designer 2026-12-19), each from the derived items alone:

| Check | Function | Fault or warning | Why |
|---|---|---|---|
| A port whose nets reach no instance pin: an input that drives nothing, an output nothing drives | `dead_ports` (line 391) | fault if none of its nets reaches an instance; warning if only some of its bits do not (a bus whose low bits are left unused on purpose) | `docs/procedures/cell_check.md` A2 names an input port reaching nothing as the symptom to look for; `RD_DCO5_AMS.sch` had DOSC[4:0] and TDOSC[7:1] |
| One group of connected wires carrying labels or ports of two different nets | `shorts` (line 405) | warning | xschem joins them into one net under one of the names. Mostly an alias (`KM_DVDR4.sch`: label T_1 on port QN[0]'s wires); a short if the two names were meant apart. Only the designer can tell |
| A name used twice | `duplicates` (line 420) | fault for instances (two subcircuits of one name in the netlist) and ports (the cell's pin twice); warning for labels' `name=` (xschem warns, the netlist is unaffected) | `docs/procedures/cell_check.md` A5 |
| A wire of zero length (both ends at one point) | `zero_wires` (line 430) | warning | meaningless; xschem drops it on its next real write |

**A net reaches an instance pin** (`reaching`, line 375) if one of its labels or ports sits on an instance pin, or on a group of
connected wires that touches one; since xschem joins every label of one name, every other label of that name then reaches it too. Names are
compared bit by bit (`bits`, line 118), and every range in a name is expanded as xschem does, the first one outermost:
`D[15][15:0]` is D[15][15] ... D[15][0], and `RG[31:0]_0` is RG[31]_0 ... RG[0]_0. (Before this, `bits` expanded only a range at the end of a
name, so `KM_MX_16X16C.sch` showed 16 false faults.)

**Checked against xschem.** For 25 schematics chosen at random among those with a port reaching nothing, the first three nets of each such
port (158 nets) were looked up in xschem's SPICE netlist of the cell's own top level (`xschem -n -s`, the lines between `**.subckt CELL` and
`**.ends`): none appears on an instance line, so all 158 agree. (A first try that searched the whole netlist file found 11 such nets in
`GRANITE_PLL_DIG_28HPM_4GHZ_BEH.sch`; they were in the expanded subcircuit `DIG_PLL28_BEH` further down, not in the cell.)

## 5. km_lib, 2026-12-19

`vy lib/xsch_items.py` (numbers from its printout and `out/xsch_items/report.yaml`), after KM_MULT_SWTCH was deleted and four ROM
schematics fixed by the designer (all four now 0 loose ends; KM_ROMPPLN_8X12B fixed in two rounds) and the stub fixes of section 4.5 (run
of 2026-12-19, after the commits of std28_lib 5a917151 and 30913142), with names compared bit by bit:

| Quantity | Value |
|---|---|
| schematics | 922, of which 9 cannot be read by the parser (`docs/xsch_parser.md` 5.1) |
| instances | 62148 |
| instances whose symbol is not on the search path, or cannot be read | 5: `tsmc_lib/sym/TM_INPUT_MX5.sym` (2), `tsmc_lib/sym/TM_I_O_REGS28BS.sym` (2), `tsmc_lib/sym/TM_LS_LGC5.sym` (1) |
| wire ends | 106308 (106312 before the re-save of section 4.7 dropped 2 zero-length wires) |
| loose wire ends | 968, in 60 schematics |
| floating label and port pins with a net named nowhere else (faults) | 24, in 5 schematics: `sch/ADAPT2D.sch` 17 (only ports, no instances), `sym/AMP_BEH2.sch` 3, `sch/TST_DIG_FLPS28C.sch` 2, `sch/TST_DIG_FLPS28A.sch` 1, `sch/KM_OSC_STG_GF2.sch` 1 |
| floating label and port pins joined by name (not faults) | 25 (23 of them in `sch/TST_2CMPL_INVRT.sch`) |
| open instance pins | 92 |
| wires with an out-of-date `lab=` (warnings) | 0 (2617 in 251 schematics before the re-save of section 4.7; most were `sch/KM_DEC2_7X128.sch` 104, `sch/KM_MTCH16.sch` 88, `sch/KM_DEC_3X8.sch` 64) |
| ports whose nets reach no instance pin (faults, section 4.8) | 518, in 94 schematics (most: the three `sch/GRANITE_PLL_DIG_28HPM_4GHZ*.sch` 42 each, `sch/KM_REG_SLCT28C.sch` 32, the three `sch/KM_CMU28*.sch` 25 each) |
| ports with only some bits reaching nothing (warnings) | 92 |
| groups of wires with two net names (warnings) | 19, in 12 schematics (most: `sch/KM_VCO_OCTBUF.sch` and `sch/KM_VCO_OCTBUF_GF.sch` 4 each) |
| duplicate instance or port names (faults) | 7, in 4 schematics: `sch/GYR_BH.sch` 4, `sym/AMP_BEH2.sch`, `sch/KM_PHASE_DTCTR.sch`, `sch/KM_CMPLX_MULT.sch` 1 each |
| duplicate label names (warnings) | 164 |
| zero-length wires (warnings) | 10 |
| time | 16.0 s before section 4.8's checks; 26.9 s with them |

The most loose ends: `sch/TM_PDI_DIG10_BU.sch` (121), `sch/TM_PDI_DIG11.sch` (108), the three `sch/GRANITE_PLL_DIG_28HPM_4GHZ*.sch` (66
each), the three `sch/DIG_PLL28*.sch` (64 each). Before the four ROM schematics were fixed, five schematics had 272 loose ends each; in
`KM_MULT_SWTCH.sch` (then an unfinished start, since deleted) the wires at x = 450 had a label at one end and no pin anywhere near the
other.

## 6. Stepping through the example in the debugger

### 6.1 Debugger commands

| Type | What it does |
|---|---|
| `c` | continue to the next stop |
| `n` | the next line |
| `s` | step into the function called on this line |
| `unt N` | continue until line N (past a loop) |
| `p NAME` | print a variable |
| `w` | the chain of calls |
| `q` | quit |

### 6.2 A route through the example

Start with `vy lib/xsch_items.py --debug`.

| Where you are | Type | You should see |
|---|---|---|
| `run`, line 613 | `c` | stops in `derive`, line 64 |
| `derive`, line 64 | `unt 76` | line 77: every instance has been derived |
| `derive`, line 77 | `p len(insts)` | `21` |
| | `p insts[18]` | INV_3: `'kind': 'instance'`, `'pins': [('IN', 1200.0, 680.0), ('OUT', 1200.0, 740.0), ('VDD,VSS', 1220.0, 680.0)]` |
| | `c` | stops in `dangling`, line 91 |
| `dangling`, line 91 | `unt 98` | line 100: every end checked |
| `dangling`, line 100 | `p n_ends, loose` | `(42, [])` |
| | `c` | stops in `floating`, line 106 |
| `floating`, line 106 | `unt 113` | line 115: every pin checked |
| `floating`, line 115 | `p alone, faults` | `([], 0)` |
| | `c` | the end |

### 6.3 What the program prints for the example

<!-- output: --example -->
```
The derived items of /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_S2DB_1X2.sch, step by step. The names are the program's variables; compare them in the debugger.

load_symbol (line 33): a symbol: its type and its pins (the eighth symbol read, diglib28/sym/INV1_1X1.sym, of INV_3)
      kind =     instance   what its instances are
     names = ['IN', 'OUT', 'VDD,VSS']   its pins
     first = ['IN', 0, 30]   the first pin: name, x, y in the symbol
place (line 53): pin OUT of INV_3 (at 1170 680, 3 quarter turns, mirrored) moved to the schematic: flip, rotate, then shift
         x =           60   x in the symbol
         y =           30   y in the symbol
       rot =            3   quarter turns
      flip =            1   1 = mirrored
        sx =          -60   x after the flip
        rx =           30   x after the rotation
        ry =           60   y after the rotation
derive (line 62): the derived items of the schematic
    counts = {'port': 4, 'label': 12, 'title': 1, 'instance': 4}   how many instances of each kind
   missing =           []   symbols not found on the search path
dangling (line 89): wire ends that touch no pin and no other wire (a sign of a wrong placement)
    n_ends =           42   wire ends checked
     loose =           []   wire ends touching nothing
floating (line 103): pins that touch no wire and no other pin (a label or port: a fault; an instance pin: perhaps left open on purpose)
     alone =           []   (kind, instance, pin, x, y) of each
    faults =            0   of them labels or ports

4 ports, 12 labels, 4 instances; 0 of 42 wire ends touch nothing; 0 label or port pins touch nothing (and 0 more are joined to a label by name), 0 instance pins touch nothing.
```

## 7. Words and symbols

| Word | Meaning |
|---|---|
| derived item | an item computed from the records rather than written in the file: an instance's kind, its pins' places (`docs/schem_transforms.md` section 4) |
| instance | a `C` record: one use of a symbol in a schematic; also the kind of an instance that is neither port, label nor title |
| port | an instance of `ipin`, `opin` or `iopin`: a connection of the schematic to its symbol |
| label | an instance whose symbol has `type=label`: it names the net it touches (`lab=`) |
| title | the title block, `devices/title.sym` (`type=logo`) |
| symbol | a `.sym` file: a drawing with pins, used by instances |
| pin | a box on layer 5 of a symbol with a `name=` |
| search path | the folders where xschem looks for a symbol name, in order |
| rot, flip | an instance's quarter turns (0 to 3) and mirror (0 or 1) |
| loose wire end | a wire end that touches no pin and no other wire |
| floating pin | a pin that touches no wire and no other pin; a fault for a label or port with a net named nowhere else |
| joined by name | a floating label or port each of whose nets is also named by a connected label or port; xschem joins them |
| stub | a short wire from an instance pin, with a label at its other end, that names the pin's net |
| detached stub | a stub that touches no instance pin (section 4.5) |
| shift (dx, dy) | how far a stub or instance is moved, in xschem grid units, along x and along y |
| net count, width | how many nets a name stands for, copies counted: `A[7:0]` 8, `VDD,VSS` 2, `4*Z` 4 |
| copies | the number of instances an array instance name stands for: `BFR[0:3]` is 4 |
| wire `lab=` | the net name xschem notes on each wire when it writes the file; not drawn, not used for the netlist |
| open pin | a floating instance pin: perhaps left unconnected on purpose |
| cache | remembering a function's result for each argument, so that it is computed once |

## 8. Line by line

Every line that is not blank, with what it does.

### 8.1 Description at the top of the file

**1: `"""The derived items of an xschem schematic, from the records lib/xsch_parser.py reads: each instance's kind (port, label, title`**

Starts the file's description (a docstring). The program takes the records that `lib/xsch_parser.py` reads and builds from them the items a rule talks about: what kind each instance is (port, label, title or a real circuit instance) and where its pins are.

**2: `or instance, from its symbol's type), its symbol's pins moved to their places in the schematic, and the wires.`**

The kind comes from the symbol's `type=`; the pins come from the symbol and are moved to the schematic. The wires are kept too.

**3: `Settings and texts: xsch_items.yaml. Explained: docs/xsch_items.md. The vocabulary it builds: docs/schem_transforms.md section 4.`**

Where the settings are, where it is explained, and the plan it belongs to.

**4: `Run from the project root: no path = check km_lib; a folder = check it; a .sch file = every step of deriving its items."""`**

The three ways to run it.

### 8.2 Imports and settings

**6: `import argparse, collections, re, sys, time`**

Standard modules: `argparse` (command line), `collections` (`Counter` counts how many pins share one place; `defaultdict` collects a bus's bit numbers), `re` (patterns in net names), `sys` (import path), `time` (how long the check takes).

**7: `from functools import cache`**

`cache` remembers a function's result for each argument: each symbol file is read once, however many instances use it.

**8: `from pathlib import Path`**

`Path` handles file names.

**9: `from string import Template`**

`Template` fills `$name` places in a text.

**11: `import yaml`**

`yaml` reads the settings file.

**13: `lib_dir = Path.cwd() / 'lib'`**

The project's `lib/` folder, from the folder the program is started in.

**14: `sys.path.insert(0, str(lib_dir))`**

Puts `lib/` first on Python's import path.

**15: `from copy_folders import load_cfg`**

`load_cfg` reads a settings file; in a clone of DigRepo it also replaces the designer's folders by the clone's (`docs/copy_folders.md`).

**16: `import step_by_step as sbs`**

The helpers that print the example and start the debugger (`lib/step_by_step.py`).

**17: `import xsch_parser as xp`**

The parser of `docs/xsch_parser.md`: `xp.parse` gives a file's records, `xp.attrs` splits a property string.

**18: `import xsch_skip as xs`**

The do_not_check list: pairs not to be checked yet (`lib/xsch_skip.py`, `docs/xsch_skip.md`).

**20: `CFG = load_cfg(Path(__file__).with_suffix('.yaml'))`**

Reads `lib/xsch_items.yaml` into `CFG`.

**21: `setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)`**

The project's helper that fills a template.

### 8.3 Symbols

#### `find_symbol` (line 24)

**24: `def find_symbol(name):`**

Finds the file of a symbol name.

**25: `    """The file of a symbol name such as devices/ipin.sym: the first folder of the search path that has it; None if none has."""`**

Its description.

**26: `    for folder in CFG['search_path']:`**

For each folder of the search path, in order (the folders of `XSCHEM_LIBRARY_PATH` in `/home/martin/.xschem/xschemrc`, so this program finds the same file xschem does):

**27: `        path = Path(folder) / name`**

the name joined to the folder: `custom_devs/lab1_pin.sym` gives the file `custom_devs/lab1_pin.sym` of std28_lib.

**28: `        if path.is_file(): return path`**

The first that exists is the one.

**29: `    return None`**

None of them: the symbol is missing. The caller lists it.

**32: `@cache`**

Remember the result for each file (line 7).

#### `load_symbol` (line 33)

**33: `def load_symbol(path):`**

Reads a symbol: its kind and its pins.

**34: `    """A symbol file's kind (from type= in its K block) and its pins: [(name, x, y)], each the centre of a pin box."""`**

Its description. A pin's place is the centre of its little box.

**35: `    text = Path(path).read_text(errors='surrogateescape')`**

The symbol file's text.

**36: `    if xp.verdict(text)[0] in ('foreign', 'unsupported', 'error'): return 'unreadable', ()`**

A symbol the parser cannot read (an older editor's file, such as spice `sym/cap.sym`, or a faulty one) gets the kind `unreadable` and no pins, instead of stopping the whole check.

**37: `    items = xp.parse(text)`**

The symbol's records, read by the parser.

**38: `    k_blocks = [xp.attrs(i['prop']) for i in items if i['rec'] == 'K']`**

The property strings of its `K` records (the symbol's own properties), as dictionaries. There is one `K` record in a symbol.

**39: `    sym_type = k_blocks[0].get('type', '') if k_blocks else ''`**

Its `type=`, e.g. `label`; empty if the symbol has none.

**40: `    kind = CFG['kinds'].get(sym_type, 'instance')`**

The kind, from `kinds:` in the YAML (`ipin`, `opin`, `iopin` -> port, `label` -> label, `logo` -> title); any other type, such as `primitive` or `subcircuit`, -> `instance`.

**41: `    boxes = [i for i in items if i['rec'] == 'B' and i['layer'] == str(CFG['pin_layer'])]`**

The pin boxes: `B` records on layer 5 (`pin_layer:` in the YAML).

**42: `    pins = []`**

The list of pins, empty to begin with.

**43: `    for box in boxes:`**

For each pin box:

**44: `        name = xp.attrs(box['prop']).get('name', '')`**

its `name=`, e.g. `OUT`;

**45: `        x = (float(box['x1']) + float(box['x2'])) / 2`**

the middle of its two x values;

**46: `        y = (float(box['y1']) + float(box['y2'])) / 2`**

the middle of its two y values. INV1_1X1's OUT box runs from 57.5 to 62.5 and 27.5 to 32.5: its centre is (60, 30).

**47: `        pins.append((name, x, y))`**

Add the pin.

**48: `    names = [p[0] for p in pins]`**

The pin names alone, for the printed example: `['IN', 'OUT', 'VDD,VSS']` for INV1_1X1.

**49: `    first = pins[0] if pins else None`**

The first pin, for the printed example: `('IN', 0, 30)`.

**50: `    return kind, tuple(pins)`**

The kind and the pins. The pins are a tuple (a list that cannot be changed), because the cached result is shared by every caller.

### 8.4 Placing a pin

#### `place` (line 53)

**53: `def place(x, y, inst):`**

Moves a point of a symbol to its place in the schematic.

**54: `    """A point (x, y) of a symbol, moved to the schematic by the instance's flip, rotation (quarter turns) and position."""`**

Its description.

**55: `    rot = int(inst['rot'])`**

The instance's rotation: 0 to 3 quarter turns.

**56: `    flip = int(inst['flip'])`**

Its flip: 1 = mirrored left to right.

**57: `    sx = -x if flip else x`**

First the mirror: x changes sign. For INV_3's OUT pin, 60 becomes -60.

**58: `    rx, ry = [(sx, y), (-y, sx), (-sx, -y), (y, -sx)][rot]`**

Then the rotation, one of four cases picked by `rot` (section 3.2). For rot = 3, (x, y) becomes (y, -x): (-60, 30) becomes (30, 60).

**59: `    return rx + float(inst['x']), ry + float(inst['y'])`**

Then the shift by the instance's position: (30 + 1170, 60 + 680) = (1200, 740).

### 8.5 The derived items

#### `derive` (line 62)

**62: `def derive(text):`**

Builds the derived items of one schematic.

**63: `    """The derived items of a schematic's text: instances (kind, name, symbol, pins in the schematic) and wires; symbols not found."""`**

Its description.

**64: `    items = xp.parse(text)`**

The symbol's records, read by the parser.

**65: `    insts, missing = [], []`**

The instances found, and the symbols that could not be found.

**66: `    for at, rec in [(n, i) for n, i in enumerate(items) if i['rec'] == 'C']:`**

For each instance record (`C`), with its place `at` in the list of records (needed to change its line in the file, `--fix`):

**67: `        path = find_symbol(rec['symbol'])`**

find its symbol's file;

**68: `        if path is None: missing.append(rec['symbol'])`**

if there is none, note the name;

**69: `        kind, pins = load_symbol(path) if path else ('instance', ())`**

read the symbol's kind and pins (from the cache after the first time); a missing symbol counts as an instance without pins.

**70: `        if kind == 'unreadable': missing.append(f"{rec['symbol']} (cannot be read)")`**

An unreadable symbol is listed with the missing ones, marked `(cannot be read)`.

**71: `        props = xp.attrs(rec['prop'])`**

The instance's properties, e.g. `name=INV_3`.

**72: `        moved = [(name, *place(x, y, rec)) for name, x, y in pins]`**

Each pin moved to the schematic (line 53), as (name, x, y).

**73: `        insts.append(dict(kind=kind, name=props.get('name', ''), lab=props.get('lab', ''), symbol=rec['symbol'], pins=moved, at=at))`**

Note its kind, name, net name (`lab=`, for labels and ports), symbol, pins in the schematic, and its place in the list of records.

**74: `    wires = [tuple(float(w[k]) for k in ('x1', 'y1', 'x2', 'y2')) for w in items if w['rec'] == 'N']`**

Every wire as four numbers (x1, y1, x2, y2).

**75: `    wire_recs = [(w['line'], w['raw'].strip()) for w in items if w['rec'] == 'N']`**

Each wire's line in the file and its text, for the design rule report (line 172).

**76: `    wire_at = [n for n, w in enumerate(items) if w['rec'] == 'N']`**

Each wire's place in the list of records (for `--fix`).

**77: `    counts = {kind: sum(1 for i in insts if i['kind'] == kind) for kind in ('port', 'label', 'title', 'instance')}`**

How many instances of each kind, for the printed example: 4 ports, 12 labels, 1 title, 4 instances in the example.

**78: `    return dict(insts=insts, wires=wires, wire_recs=wire_recs, wire_at=wire_at, missing=missing, items=items)`**

The derived items, and the records themselves (for `--fix`).

### 8.6 Loose wire ends and floating pins

#### `on_wire` (line 81)

**81: `def on_wire(px, py, wire):`**

Does a point lie on a wire?

**82: `    """1 if the point lies on the wire (its ends included); wires are straight segments, usually horizontal or vertical."""`**

Its description.

**83: `    x1, y1, x2, y2 = wire`**

The wire's two ends.

**84: `    cross = (x2 - x1) * (py - y1) - (y2 - y1) * (px - x1)`**

The cross product of the wire's direction and the direction to the point: 0 when the point is on the wire's line.

**85: `    inside = min(x1, x2) <= px <= max(x1, x2) and min(y1, y2) <= py <= max(y1, y2)`**

The point is within the wire's box (between its ends).

**86: `    return int(abs(cross) < 1e-6 and inside)`**

Both: the point is on the wire (1), else 0. The 1e-6 allows for rounding.

#### `dangling` (line 89)

**89: `def dangling(found):`**

Finds the wire ends that touch nothing.

**90: `    """The wire ends that touch no pin and no other wire. In a schematic drawn on the grid there should be none (or a few detached stubs)."""`**

Its description. A wire end must meet a pin or another wire; a loose end shows a stub left behind when a symbol changed, or a pin placed in the wrong spot.

**91: `    wires = found['wires']`**

The wires.

**92: `    pins = {(round(x, 3), round(y, 3)) for inst in found['insts'] for _, x, y in inst['pins']}`**

Every pin's place, rounded to 0.001 so that 1200.0000001 and 1200 count as the same place.

**93: `    ends = [(w[0], w[1], k) for k, w in enumerate(wires)] + [(w[2], w[3], k) for k, w in enumerate(wires)]`**

Both ends of every wire, each with the number of its wire (so that a wire does not count as touching itself).

**94: `    n_ends = len(ends)`**

How many ends: 42 in the example (21 wires).

**95: `    loose = []`**

The loose ends found, none to begin with.

**96: `    for x, y, k in ends:`**

For each end:

**97: `        at_pin = (round(x, 3), round(y, 3)) in pins`**

does it sit on a pin?

**98: `        at_wire = any(on_wire(x, y, w) for j, w in enumerate(wires) if j != k)`**

does it lie on any other wire (at its end or in its middle, line 81)?

**99: `        if not (at_pin or at_wire): loose.append((x, y, k))`**

neither: it is loose; keep its place and the number of its wire (for the report's file line).

**100: `    return loose`**

The loose ends.

#### `floating` (line 103)

**103: `def floating(found):`**

Finds the pins that touch nothing.

**104: `    """The pins that touch no wire and no other pin: (kind, instance, pin, x, y, lab). A label or port must never float; an instance`**

Its description. A label or port that touches nothing names no net: always a fault. An instance pin may be left open on purpose

**105: `    pin may be left open on purpose (an unused output, xschem_drawing.md item 10v), so it is reported but not counted as a fault."""`**

(an unused output; item 10v of `docs/procedures/xschem_drawing.md` allows pins that look unconnected), so it is listed but not counted as a fault.

**106: `    wires = found['wires']`**

The wires.

**107: `    places = collections.Counter((round(x, 3), round(y, 3)) for inst in found['insts'] for _, x, y in inst['pins'])`**

How many pins sit at each place (rounded to 0.001). A pin shares its place with another pin if the count there is 2 or more.

**108: `    alone = []`**

The pins found alone, none to begin with.

**109: `    for inst in found['insts']:`**

For each instance (port, label, title, instance):

**110: `        for name, x, y in inst['pins']:`**

for each of its pins:

**111: `            shared = places[(round(x, 3), round(y, 3))] > 1`**

does another pin sit at the same place (e.g. a label placed directly on an instance's pin)?

**112: `            on_any = any(on_wire(x, y, w) for w in wires)`**

does it lie on any wire, at its end or along it (line 81)?

**113: `            if not (shared or on_any): alone.append((inst['kind'], inst['name'], name, x, y, inst['lab']))`**

neither: the pin touches nothing; note its kind, instance, pin name, place and net name (`lab=`, for labels and ports).

**114: `    faults = sum(1 for a in alone if a[0] in ('label', 'port'))`**

How many of them are labels or ports, for the printed example.

**115: `    return alone`**

The pins alone.

### 8.7 Net names: joined by name

#### `bits` (line 118)

**118: `def bits(lab):`**

Finds the single nets a label's name stands for.

**119: `    """The single nets a label's name stands for, as xschem expands them: 'A[2:0],2*CLK' -> {'A[2]', 'A[1]', 'A[0]', 'CLK'}; every range`**

Its description: every range in a name is expanded, as xschem does when it netlists,

**120: `    in a name is expanded, the first one outermost: 'D[1:0][7]' -> {'D[1][7]', 'D[0][7]'}, 'RG[1:0]_0' -> {'RG[1]_0', 'RG[0]_0'}."""`**

the first range outermost (`D[1:0][7]` gives `D[1][7]`, `D[0][7]`; checked against xschem's netlist of `KM_MX_16X16C.sch`, whose ports are `D[15][15:0]`).

**121: `    out = set()`**

The nets found so far: a set, so a net named twice counts once.

**122: `    for part in lab.split(','):`**

Each part of the list, between commas:

**123: `        part = re.sub(r'^\d+\*', '', part.strip())`**

without spaces and without a leading `k*` (copies of one net are still that one net);

**124: `        pieces = re.split(r'(\[\d+:\d+(?::\d+)?\])', part)`**

The part cut at its ranges, keeping them (the brackets in the pattern keep what `re.split` cuts at): `RG[1:0]_0` gives `['RG', '[1:0]', '_0']`.

**125: `        names = ['']`**

The names built so far: one, empty.

**126: `        for piece in pieces:`**

For each piece:

**127: `            m = re.fullmatch(r'\[(\d+):(\d+)(?::(\d+))?\]', piece)`**

is it a range `[hi:lo]` or `[hi:lo:step]`?

**128: `            if not m:`**

If not, plain text:

**129: `                names = [n + piece for n in names]`**

added to every name so far.

**130: `                continue`**

nothing is moved for it.

**131: `            hi, lo, step = int(m[1]), int(m[2]), int(m[3] or 1)`**

A range: its ends and step (1 if none).

**132: `            way = -1 if hi >= lo else 1`**

counting down (hi above lo) or up;

**133: `            names = [n + f'[{b}]' for n in names for b in range(hi, lo + way, way * step)]`**

Every name so far, once for each bit of the range, first bit first.

**134: `        out |= {n for n in names if n}`**

The names, without the empty one of an empty part.

**135: `    return out`**

The set of nets.

#### `ranges` (line 138)

**138: `def ranges(nets):`**

Writes single nets short again, as ranges: the opposite of `bits`, for a report line.

**139: `    """Single nets written short again: {'A[3]', 'A[2]', 'A[0]', 'CLK'} -> 'A[3:2],A[0],CLK' (for a report line)."""`**

Its description.

**140: `    buses = collections.defaultdict(list)`**

For each bus name, the list of its bit numbers.

**141: `    for net in nets:`**

For each net:

**142: `        m = re.fullmatch(r'(.*)\[(\d+)\]', net)`**

is it one bit of a bus, `NAME[n]`?

**143: `        buses[m[1] if m else net].append(int(m[2]) if m else None)`**

file its bit number under the bus name; a net without a bit number is filed under its own name, with the mark `None`.

**144: `    out = []`**

The parts of the text.

**145: `    for name in sorted(buses):`**

For each name, in alphabetical order:

**146: `        idx = sorted((i for i in buses[name] if i is not None), reverse=True)`**

its bit numbers, highest first;

**147: `        if None in buses[name]: out.append(name)`**

a net without a bit number is written as it is.

**148: `        runs = []`**

The runs of consecutive bits, each as [highest, lowest].

**149: `        for i in idx:`**

For each bit number, highest first:

**150: `            if runs and runs[-1][1] == i + 1: runs[-1][1] = i`**

one below the end of the last run: that run grows down to it;

**151: `            else: runs.append([i, i])`**

otherwise it starts a new run.

**152: `        out += [name + (f'[{hi}]' if hi == lo else f'[{hi}:{lo}]') for hi, lo in runs]`**

Each run as `NAME[hi:lo]`, or `NAME[n]` for a run of one bit.

**153: `    return ','.join(out)`**

The parts, joined by commas: e.g. `A[3]`, `A[2]`, `A[0]`, `CLK` gives `A[3:2],A[0],CLK`.

#### `sort_floating` (line 156)

**156: `def sort_floating(found, alone):`**

Sorts the pins that touch nothing into three lists: faults, labels and ports joined by name, open instance pins.

**157: `    """Sort the pins that touch nothing into (faults, joined, open). A floating label or port every one of whose nets is also named`**

Its description. xschem joins every item that carries the same net name, wherever it is drawn; so a port drawn alone in a column

**158: `    by a label or port that does touch something is joined to it by name (xschem joins equal names): not a fault. A fault carries`**

(as in `km_lib/sch/TST_2CMPL_INVRT.sch`) is connected if each of its nets is also named by a label that touches a wire or a pin.

**159: `    the nets named nowhere else."""`**

(continued)

**160: `    floats = {a[1] for a in alone if a[0] in ('label', 'port')}`**

The names of the floating labels and ports.

**161: `    named = set().union(*[bits(i['lab']) for i in found['insts'] if i['kind'] in ('label', 'port') and i['name'] not in floats])`**

Every single net named by a label or port that does touch something (`set().union` of the sets of `bits`).

**162: `    faults, joined, open_pins = [], [], []`**

The three lists.

**163: `    for a in alone:`**

For each pin that touches nothing:

**164: `        if a[0] not in ('label', 'port'): open_pins.append(a)`**

an instance pin: open (perhaps on purpose);

**165: `        elif bits(a[5]) <= named: joined.append(a)`**

a label or port all of whose nets (`bits`) are among the named ones (`<=` between sets: is a subset of): joined by name;

**166: `        else: faults.append(a + (ranges(bits(a[5]) - named),))`**

otherwise a fault, with the nets named nowhere else written as ranges.

**167: `    return faults, joined, open_pins`**

The three lists.

### 8.8 Stubs moved off their pins

#### `groups` (line 170)

**170: `def groups(found):`**

Joins the wires into groups: the wires of one group are connected to each other, as one stub or one net drawn with wires.

**171: `    """The wires joined into groups: two wires are in one group if an end of one lies on the other. A list of sets of wire numbers."""`**

Its description.

**172: `    wires = found['wires']`**

The wires.

**173: `    group = list(range(len(wires)))`**

Each wire starts as its own group: `group[k]` points to a wire of the same group; a wire pointing to itself heads its group.

#### `groups.top` (line 174)

**174: `    def top(k):`**

Finds the head of wire k's group:

**175: `        while group[k] != k: k = group[k]`**

follow the pointers until a wire points to itself;

**176: `        return k`**

that wire is the head.

**177: `    for k, w in enumerate(wires):`**

For each pair of wires:

**178: `        for j, v in enumerate(wires):`**

(the inner loop)

**179: `            if j != k and (on_wire(w[0], w[1], v) or on_wire(w[2], w[3], v)): group[top(k)] = top(j)`**

if an end of one lies on the other, join their groups: the head of one now points to the head of the other.

**180: `    sets = collections.defaultdict(set)`**

For each head, the set of its wires.

**181: `    for k in range(len(wires)): sets[top(k)].add(k)`**

Collect each wire under its head.

**182: `    return list(sets.values())`**

The groups.

#### `touches` (line 185)

**185: `def touches(wires, x, y):`**

1 if a point lies on any of a list of wires.

**186: `    """1 if the point lies on any of the wires."""`**

Its description.

**187: `    return int(any(on_wire(x, y, w) for w in wires))`**

Asks `on_wire` (line 81) of each wire.

#### `detached` (line 190)

**190: `def detached(found, loose):`**

Finds the detached stubs: groups of wires that look like a stub that came off its pin.

**191: `    """The detached stubs: groups of wires that touch no instance pin, have a loose end and are short (stub max_length in the YAML).`**

Its description. Three conditions: no instance pin touches the group, it has a loose wire end (line 89), and its wires together

**192: `    Each is (wire numbers, loose ends, numbers of the labels and ports on it)."""`**

are no longer than `stub: max_length` in the YAML (100), so a long net drawn with wires is never taken for a stub.

**193: `    wires = found['wires']`**

The wires.

**194: `    insts = found['insts']`**

The instances.

**195: `    inst_pins = [(x, y) for inst in insts if inst['kind'] == 'instance' for _, x, y in inst['pins']]`**

Every pin of every real instance (not labels, ports or the title).

**196: `    loose_at = collections.defaultdict(list)`**

For each wire, its loose ends:

**197: `    for x, y, k in loose: loose_at[k].append((x, y))`**

from the list of loose ends (x, y, wire number).

**198: `    stubs = []`**

The stubs found.

**199: `    for g in groups(found):`**

For each group of wires (line 170):

**200: `        mine = [wires[k] for k in g]`**

its wires;

**201: `        length = sum(abs(w[2] - w[0]) + abs(w[3] - w[1]) for w in mine)`**

their total length, along x plus along y;

**202: `        attached = any(touches(mine, x, y) for x, y in inst_pins)`**

does any instance pin touch them?

**203: `        ends = [e for k in sorted(g) for e in loose_at[k]]`**

its loose ends;

**204: `        if attached or not ends or length > CFG['stub']['max_length']: continue`**

attached, no loose end, or too long: not a detached stub.

**205: `        names = [n for n, inst in enumerate(insts) if inst['kind'] in ('label', 'port')`**

The labels and ports on it (they move with it): numbers in the list of instances,

**206: `                 for _, x, y in inst['pins'] if touches(mine, x, y)]`**

for every label or port pin that lies on one of its wires.

**207: `        stubs.append((g, ends, names))`**

Keep it.

**208: `    return stubs`**

The detached stubs.

#### `stub_moves` (line 211)

**211: `def stub_moves(found, loose, alone):`**

Finds the stubs moved off their pins by accident, and where each belongs: the idea of section 4.5.

**212: `    """Stubs moved off their pins by accident (designer 2026-12-19): a detached stub that, shifted, puts a loose end exactly on an open`**

Its description.

**213: `    instance pin and touches nothing else that is connected (clear). For each instance the shift with the highest score summed over`**

(continued)

**214: `    its open pins is taken (score: 1 for a fit, plus 1 for each floating label the moved stub joins); a move is kept only if it is the`**

(continued)

**215: `    one choice for its pin and for its stub. A stub's labels must have the pin's net count (width), and an instance that already has a`**

(continued)

**216: `    label of the wrong net count on a pin (its symbol has probably changed) gets no moves.`**

(continued)

**217: `    Returns (moves, unsure): a move is (instance, pin, dx, dy, wire numbers, label numbers)."""`**

(continued)

**218: `    floats = {a[1] for a in alone if a[0] in ('label', 'port')}`**

The names of the floating labels and ports.

**219: `    changed = {bad[0] for bad in width_faults(found)}`**

The instances that already have a label of the wrong net count on a pin (line 340): their symbol has probably changed since the drawing, so a stub that merely fits is no evidence; they get no moves.

**220: `    open_pins = [a[1:5] for a in alone if a[0] not in ('label', 'port')]`**

The open instance pins: (instance, pin, x, y).

**221: `    stubs = detached(found, loose)`**

The detached stubs (line 190).

**222: `    cands = collections.defaultdict(list)`**

For each instance, the moves that fit: (pin, stub, dx, dy, score).

**223: `    for inst, pin, px, py in open_pins:`**

For each open pin:

**224: `        if inst in changed: continue`**

such an instance: no moves for it;

**225: `        fit = (width(pin), width(pin) * copies(inst))`**

the net counts a label on this pin may have: the pin's width, or that times the instance's copies (line 304, 318);

**226: `        for s, (g, ends, names) in enumerate(stubs):`**

for each detached stub,

**227: `            if any(width(found['insts'][n]['lab']) not in fit for n in names): continue`**

a stub whose label has another net count cannot belong to this pin (it would join, say, 7 nets to a 2-net pin).

**228: `            for ex, ey in ends:`**

for each of its loose ends:

**229: `                dx, dy = px - ex, py - ey`**

the shift that puts that end exactly on the pin;

**230: `                if abs(dx) + abs(dy) > CFG['stub']['max_move']: continue`**

too far (more than `stub: max_move` in the YAML, 100, along x plus along y): not this one;

**231: `                score = clear(found, g, names, dx, dy, (px, py), floats)`**

would the shifted stub touch only this pin and nothing else that is connected? (line 262; 0 if not, else its score)

**232: `                if score: cands[inst].append((pin, s, dx, dy, score))`**

if so, it is a fit.

**233: `    moves, unsure = [], set()`**

The moves kept, and the pins left undecided.

**234: `    for inst, fits in cands.items():`**

For each instance with fits:

**235: `        shifts = collections.Counter()`**

the score of each shift,

**236: `        for _, _, dx, dy, score in fits: shifts[(dx, dy)] += score`**

summed over the instance's pins: the shift that fits most pins (and joins most floating labels) wins;

**237: `        ranked = shifts.most_common()`**

the shifts, best first.

**238: `        if len(ranked) > 1 and ranked[0][1] == ranked[1][1]:`**

Two shifts with the same best score:

**239: `            unsure |= {(inst, pin) for pin, *_ in fits}`**

the instance's pins are undecided;

**240: `            continue`**

nothing is moved for it.

**241: `        dx, dy = ranked[0][0]`**

Otherwise the best shift.

**242: `        chosen = [(pin, s) for pin, s, x, y, _ in fits if (x, y) == (dx, dy)]`**

The pin and stub of each fit with that shift.

**243: `        per_pin = collections.Counter(pin for pin, _ in chosen)`**

How many stubs fit each pin,

**244: `        per_stub = collections.Counter(s for _, s in chosen)`**

and how many pins each stub fits.

**245: `        for pin, s in chosen:`**

For each fit:

**246: `            if per_pin[pin] > 1 or per_stub[s] > 1: unsure.add((inst, pin))`**

more than one stub for the pin, or more than one pin for the stub: undecided;

**247: `            else: moves.append((inst, pin, dx, dy, s))`**

otherwise a move.

**248: `    used = collections.Counter(m[4] for m in moves)`**

How many moves use each stub (over all instances).

**249: `    kept = [(inst, pin, dx, dy, sorted(stubs[s][0]), stubs[s][2]) for inst, pin, dx, dy, s in moves if used[s] == 1]`**

The moves whose stub no other move uses, with the stub's wire numbers and label numbers.

**250: `    unsure |= {(inst, pin) for inst, pin, dx, dy, s in moves if used[s] > 1}`**

A stub wanted by two instances: both pins undecided.

**251: `    unsure |= {(inst, pin) for inst, pin, *_ in open_pins if inst in changed}`**

The open pins of such instances are listed as undecided.

**252: `    return kept, sorted(unsure)`**

The moves, and the undecided pins.

#### `whole_moves` (line 255)

**255: `def whole_moves(found, moves):`**

Finds the instances that moved off all their stubs: then the instance goes back, not the stubs.

**256: `    """Moves that are really one instance moved off its stubs: every pin of the instance open and every stub shifted the same way.`**

Its description.

**257: `    Then the instance is moved back (by minus the shift) and its stubs stay. Returns (stub moves left, instance moves)."""`**

(continued)

**258: `    by_inst = collections.defaultdict(list)`**

The moves, collected by instance.

**259: `    for m in moves: by_inst[m[0]].append(m)`**

(collecting)

**260: `    left, whole = [], []`**

The stub moves left, and the instance moves.

**261: `    for name, ms in by_inst.items():`**

For each instance with moves:

**262: `        inst = next(i for i in found['insts'] if i['name'] == name and i['kind'] == 'instance')`**

the instance itself;

**263: `        shifts = {(m[2], m[3]) for m in ms}`**

the shifts of its moves;

**264: `        if len(ms) == len(inst['pins']) > 1 and len(shifts) == 1: whole.append((name, 0.0 - ms[0][2], 0.0 - ms[0][3], inst['at']))`**

a move for every one of its pins (more than one pin), all with one shift: move the instance back by minus that shift.

**265: `        else: left += ms`**

Otherwise keep its stub moves.

**266: `    return left, whole`**

Both lists.

#### `clear` (line 269)

**269: `def clear(found, g, names, dx, dy, pin, floats):`**

Checks one possible move: would the shifted stub touch the pin it is meant for and nothing else that is connected?

**270: `    """0 unless the stub g with its labels, shifted by (dx, dy), touches no instance pin but the one it is meant for, no other wire,`**

Its description.

**271: `    and no label or port other than its own and the floating ones; else 1 + the number of floating labels it then joins."""`**

(continued)

**272: `    moved = [(w[0] + dx, w[1] + dy, w[2] + dx, w[3] + dy) for k, w in enumerate(found['wires']) if k in g]`**

The stub's wires, shifted.

**273: `    others = [w for k, w in enumerate(found['wires']) if k not in g]`**

All other wires.

**274: `    joins = 0`**

How many floating labels the shifted stub would join.

**275: `    for n, inst in enumerate(found['insts']):`**

For every instance, label and port,

**276: `        for _, x, y in inst['pins']:`**

and each of its pins:

**277: `            if not touches(moved, x, y): continue`**

a pin the shifted stub does not touch does not matter;

**278: `            mine = n in names`**

is it one of the stub's own labels (they move with it)?

**279: `            if inst['kind'] == 'instance' and (x, y) != pin: return 0`**

another instance pin than the one meant: it would join two nets, so not this move;

**280: `            if inst['kind'] in ('label', 'port') and not mine and inst['name'] not in floats: return 0`**

a label or port that is not the stub's own and is connected already: it would join two nets, so not this move;

**281: `            if inst['kind'] in ('label', 'port') and not mine: joins += 1`**

a floating label or port: the shifted stub joins it, which counts for this move.

**282: `    for w in moved:`**

For each shifted wire:

**283: `        if touches(others, w[0], w[1]) or touches(others, w[2], w[3]): return 0`**

an end on another wire: it would join two nets, so not this move;

**284: `    for w in others:`**

for each other wire:

**285: `        if touches(moved, w[0], w[1]) or touches(moved, w[2], w[3]): return 0`**

an end on a shifted wire: likewise.

**286: `    return 1 + joins`**

Otherwise a fit: 1, plus the floating labels joined.

#### `shifted` (line 289)

**289: `def shifted(raw, rec, dx, dy, item):`**

Gives one record's text with its place shifted, leaving the rest of its text as it was.

**290: `    """One record's text with its place shifted: a wire's four numbers, or an instance's x and y; the rest of the text unchanged."""`**

Its description.

**291: `    if rec == 'N':`**

A wire (`N x1 y1 x2 y2 {...}`):

**292: `        ends = [float(item[k]) + d for k, d in (('x1', dx), ('y1', dy), ('x2', dx), ('y2', dy))]`**

its four numbers shifted;

**293: `        new = ' '.join(f'{v:g}' for v in ends)`**

written as text (`:g` drops a needless `.0`);

**294: `        return re.sub(r'^N\s+\S+\s+\S+\s+\S+\s+\S+', 'N ' + new, raw)`**

put in place of the first four numbers after `N` (a regular expression: `\s+` is spaces, `\S+` a number).

**295: `    new = f"{float(item['x']) + dx:g} {float(item['y']) + dy:g}"`**

An instance (`C {symbol} x y rot flip {...}`): its x and y shifted,

**296: `    return re.sub(r'^(C\s+\{[^}]*\}\s+)\S+\s+\S+', lambda m: m[1] + new, raw)`**

put in place of the two numbers after the symbol's name.

#### `apply_moves` (line 299)

**299: `def apply_moves(found, moves, whole):`**

Gives the schematic's text with the moves made.

**300: `    """The schematic's text with each move made: the stubs' wires and labels shifted, each instance moved back; nothing else changed."""`**

Its description.

**301: `    items = found['items']`**

The records.

**302: `    raws = [i['raw'] for i in items]`**

The text of each record, as read (the texts joined give the file back exactly, `docs/xsch_parser.md`).

**303: `    for name, dx, dy, n in whole:`**

For each instance that moved off its stubs:

**304: `        raws[n] = shifted(raws[n], 'C', dx, dy, items[n])`**

its line, shifted back.

**305: `    for inst, pin, dx, dy, wires, names in moves:`**

For each stub move:

**306: `        at = [found['wire_at'][k] for k in wires] + [found['insts'][k]['at'] for k in names]`**

the records of its wires and its labels,

**307: `        for n in at: raws[n] = shifted(raws[n], items[n]['rec'], dx, dy, items[n])`**

each shifted.

**308: `    return ''.join(raws)`**

The texts joined: the new file. Every other line is unchanged, byte for byte.

### 8.9 Net counts

#### `width` (line 311)

**311: `def width(lab):`**

Counts the nets a name stands for, copies included.

**312: `    """How many nets a name stands for, copies counted: 'A[2:0],2*CLK' -> 5; a range anywhere in a name counts, and two multiply:`**

Its description. Unlike `bits` (line 118), copies count: a pin joins the nets of a label in order, one per bit, so `4*VSS` is 4 nets.

**313: `    'IN_[7:0]_0' -> 8, 'D[15:0][7]' -> 16 (bits counts 'CLK' once; a pin joins nets in order, so copies count here)."""`**

(continued)

**314: `    n = 0`**

The count so far.

**315: `    for part in lab.split(','):`**

Each part of the list, between commas:

**316: `        m = re.fullmatch(r'(\d+)\*(.*)', part.strip())`**

does it start with `k*` (k copies)?

**317: `        times, rest = (int(m[1]), m[2]) if m else (1, part.strip())`**

the number of copies (1 if none), and the name;

**318: `        each = 1`**

nets in one copy, starting at 1;

**319: `        for hi, lo, step in re.findall(r'\[(\d+):(\d+)(?::(\d+))?\]', rest):`**

for each range anywhere in the name (`[hi:lo]` or `[hi:lo:step]`):

**320: `            each *= abs(int(hi) - int(lo)) // int(step or 1) + 1`**

multiply by its number of bits (two ranges, as in `D[15:0][7:0]`, multiply);

**321: `        n += times * each`**

add copies times nets.

**322: `    return n`**

The count.

#### `copies` (line 325)

**325: `def copies(name):`**

Counts the copies an instance name stands for: an array instance such as `BFR[0:3]` is 4 copies of its symbol.

**326: `    """How many copies an instance name stands for: 'BFR[0:3]' -> 4, 'MX[0:6]5' -> 7, 'X1' -> 1 (an array instance)."""`**

Its description.

**327: `    return width(name)`**

The same count as for a net name.

#### `pin_nets` (line 330)

**330: `def pin_nets(found):`**

Finds, for each instance pin, the labels and ports joined to it.

**331: `    """For each instance pin, the labels and ports joined to it through wires (or put on it): (instance, pin, x, y, pin width, copies,`**

Its description.

**332: `    [(label number, its net name)])."""`**

(continued)

**333: `    insts = found['insts']`**

The instances.

**334: `    wires = found['wires']`**

The wires.

**335: `    groups_at = groups(found)`**

The wires joined into groups (line 170).

**336: `    out = []`**

The parts of the text.

**337: `    for inst in insts:`**

For each instance,

**338: `        if inst['kind'] != 'instance': continue`**

real instances only (not labels, ports, the title);

**339: `        for name, x, y in inst['pins']:`**

for each of its pins:

**340: `            mine = [wires[k] for g in groups_at for k in g if touches([wires[j] for j in g], x, y)]`**

the wires of every group the pin touches;

**341: `            labs = [(n, i['lab']) for n, i in enumerate(insts) if i['kind'] in ('label', 'port')`**

the labels and ports on the pin itself or on those wires,

**342: `                    for _, lx, ly in i['pins'] if (lx, ly) == (x, y) or touches(mine, lx, ly)]`**

(their pins checked one by one);

**343: `            out.append((inst['name'], name, x, y, width(name), copies(inst['name']), labs))`**

note the instance, pin, place, the pin's width, the instance's copies, and the labels.

**344: `    return out`**

The set of nets.

#### `width_faults` (line 347)

**347: `def width_faults(found):`**

Finds the labels whose net count does not fit the pin they are on: the check of section 4.6.

**348: `    """The labels whose net count fits neither the pin's width nor the pin's width times the instance's copies (designer 2026-12-19,`**

Its description.

**349: `    RD_DCO5_AMS: labels one pin off). Each is (instance, pin, x, y, pin width, copies, label's net name, label's net count)."""`**

(continued)

**350: `    bad = []`**

The faults.

**351: `    for inst, pin, x, y, w, n, labs in pin_nets(found):`**

For each instance pin (line 322)

**352: `        for _, lab in labs:`**

and each label on it:

**353: `            if width(lab) not in (w, w * n): bad.append((inst, pin, x, y, w, n, lab, width(lab)))`**

its net count is neither the pin's width nor that times the copies: a fault.

**354: `    return bad`**

The faults.

### 8.10 Out-of-date wire names

#### `stale_labs` (line 357)

**357: `def stale_labs(found):`**

Finds the wires whose `lab=` is out of date: the check of section 4.7.

**358: `    """Wires whose lab= (xschem's note of the net name, written when it saves) names none of the labels and ports on their group of`**

Its description. xschem writes on every wire, as `lab=`, the net name it has worked out for it, each time it really writes the file;

**359: `    wires: left over from an earlier label (designer 2026-12-19, RD_DCO5_AMS line 70). A warning, not a fault: xschem ignores the note`**

after a label is renamed or replaced the old name stays until the next real save. The netlist does not use it, so only a warning.

**360: `    when it netlists. Each is (file line, the wire's text, the names of the labels on its group)."""`**

(continued)

**361: `    insts = found['insts']`**

The instances.

**362: `    wires = found['wires']`**

The wires.

**363: `    out = []`**

The parts of the text.

**364: `    for g in groups(found):`**

For each group of wires (line 170):

**365: `        mine = [wires[k] for k in g]`**

its wires;

**366: `        names = {i['lab'] for i in insts if i['kind'] in ('label', 'port') for _, x, y in i['pins'] if touches(mine, x, y)}`**

the net names of the labels and ports on them;

**367: `        if not names: continue`**

a group without labels (a net named by xschem itself, `#net12`) is not checked;

**368: `        for k in sorted(g):`**

for each of its wires, in file order:

**369: `            item = found['items'][found['wire_at'][k]]`**

its record;

**370: `            lab = xp.attrs(item['prop']).get('lab')`**

the `lab=` written on it;

**371: `            if lab and lab not in names: out.append((item['line'], item['raw'].strip(), ', '.join(sorted(names))))`**

a name that none of the group's labels has: out of date; note the file line, the wire's text and the labels' names.

**372: `    return out`**

The set of nets.

### 8.11 Ports reaching nothing, two-name groups, duplicate names, zero-length wires

#### `reaching` (line 375)

**375: `def reaching(found):`**

The single nets that reach an instance pin, used by `dead_ports` (line 391).

**376: `    """The single nets that reach an instance pin: named by a label or port that sits on an instance pin, or on a group of wires that`**

Its description: a net reaches an instance pin if one of its labels or ports sits on an instance pin, or on a group of wires that touches one;

**377: `    touches one (xschem then joins every label of that name)."""`**

xschem joins every label of one name into one net, so then every label of that name reaches it.

**378: `    insts = found['insts']`**

The instances.

**379: `    wires = found['wires']`**

The wires.

**380: `    inst_pins = {(x, y) for i in insts if i['kind'] == 'instance' for _, x, y in i['pins']}`**

Every instance pin's place (labels, ports and titles left out).

**381: `    live = [[wires[k] for k in g] for g in groups(found)]`**

Every group of connected wires (line 170), as its wires;

**382: `    live = [g for g in live if any(touches(g, x, y) for x, y in inst_pins)]`**

kept if it touches an instance pin.

**383: `    nets = set()`**

The nets found.

**384: `    for i in insts:`**

For each instance:

**385: `        if i['kind'] not in ('label', 'port'): continue`**

only labels and ports;

**386: `        x, y = i['pins'][0][1:]`**

the place of its one pin;

**387: `        if (x, y) in inst_pins or any(touches(g, x, y) for g in live): nets |= bits(i['lab'])`**

on an instance pin, or on a group that touches one: all the single nets its name stands for (line 118) reach an instance.

**388: `    return nets`**

The nets.

#### `dead_ports` (line 391)

**391: `def dead_ports(found):`**

Finds the ports whose nets reach no instance pin: an input that drives nothing, an output nothing drives.

**392: `    """Ports whose nets reach no instance pin (designer 2026-12-19, RD_DCO5_AMS inputs DOSC, TDOSC): (port, net name, x, y, the nets`**

Its description: each is (port name, its net name, x, y, the nets that reach nothing as ranges, 1 if that is all of the port's nets).

**393: `    that reach nothing, as ranges, 1 if that is all of them). A whole port reaching nothing is a fault; some of its bits only (bits of`**

(continued) A port none of whose nets reaches an instance is a fault;

**394: `    a bus left unused on purpose, such as dropped LSBs) a warning."""`**

a port only some of whose bits reach nothing (bits of a bus left unused on purpose, such as dropped low bits) only a warning.

**395: `    nets = reaching(found)`**

The nets that reach an instance pin (line 375).

**396: `    out = []`**

The parts of the text.

**397: `    for i in found['insts']:`**

For each instance:

**398: `        if i['kind'] != 'port': continue`**

only ports;

**399: `        lost = bits(i['lab']) - nets`**

its single nets that reach nothing;

**400: `        whole = int(lost == bits(i['lab']))`**

1 if that is all of them, otherwise 0;

**401: `        if lost: out.append((i['name'], i['lab'], *i['pins'][0][1:], ranges(lost), whole))`**

if any: noted, with the nets as ranges (line 138).

**402: `    return out`**

The set of nets.

#### `shorts` (line 405)

**405: `def shorts(found):`**

Finds the groups of connected wires that carry two different net names.

**406: `    """Groups of connected wires that carry labels or ports of different nets: xschem joins them into one net under one of the names`**

Its description: xschem joins them into one net under one of the names: an alias (`KM_DVDR4.sch`: label T_1 on the net of port QN[0]),

**407: `    (an alias, KM_DVDR4: T_1 on QN[0]); a short if both names were meant as different signals. A warning. Each is (the names, the`**

or a short between two signals if they were meant apart. So a warning, for the designer to judge.

**408: `    place of the first label). Two names are different if their single nets differ (bits)."""`**

(continued) Each is (the names, the place of the first label); two names differ if their single nets differ (`A[0]` and `A[0:0]` do not).

**409: `    out = []`**

The parts of the text.

**410: `    insts = found['insts']`**

The instances.

**411: `    wires = found['wires']`**

The wires.

**412: `    for g in groups(found):`**

For each group of wires (line 170):

**413: `        mine = [wires[k] for k in g]`**

its wires;

**414: `        on = [i for i in insts if i['kind'] in ('label', 'port') for _, x, y in i['pins'] if touches(mine, x, y)]`**

The labels and ports on this group's wires;

**415: `        kinds = {frozenset(bits(i['lab'])) for i in on}`**

the different sets of single nets they stand for;

**416: `        if len(kinds) > 1: out.append((', '.join(sorted({i['lab'] for i in on})), *on[0]['pins'][0][1:]))`**

more than one: noted, with the names in order and the first label's place.

**417: `    return out`**

The set of nets.

#### `duplicates` (line 420)

**420: `def duplicates(found):`**

Finds names used more than once.

**421: `    """Names used twice: instances (a fault: two subcircuits of one name in the netlist), ports of one net name (a fault: the cell's`**

Its description: two instances of one name are a fault (two subcircuits of one name in the netlist); two ports of one net name a fault (the cell's pin listed twice);

**422: `    pin listed twice), labels (a warning: xschem warns, the netlist is unaffected). Each is (kind, name, how many)."""`**

two labels of one instance name (`name=g21`) a warning: xschem warns and the netlist is unaffected. Each is (kind, name, how many).

**423: `    out = []`**

The parts of the text.

**424: `    for kind, key in (('instance', 'name'), ('port', 'lab'), ('label', 'name')):`**

For instances by their `name=`, ports by their net name, labels by their `name=`:

**425: `        seen = collections.Counter(i[key] for i in found['insts'] if i['kind'] == kind and i[key])`**

how many times each name is used, among items of that kind that have one;

**426: `        out += [(kind, name, n) for name, n in sorted(seen.items()) if n > 1]`**

every name used more than once, in name order.

**427: `    return out`**

The set of nets.

#### `zero_wires` (line 430)

**430: `def zero_wires(found):`**

Finds the wires of zero length.

**431: `    """Wires of zero length (both ends at one point): meaningless; xschem drops them when it writes the file. (file line, text)."""`**

Its description: both ends at one point; meaningless, and xschem drops them when it really writes the file. Each is (file line, the wire's text).

**432: `    return [found['wire_recs'][k] for k, w in enumerate(found['wires']) if (w[0], w[1]) == (w[2], w[3])]`**

The record of every wire whose two ends are the same point.

### 8.12 The design rule check

#### `nearest` (line 435)

**435: `def nearest(x, y, found):`**

Finds the instance pin nearest to a point: in a report, where a loose stub or floating label probably belongs.

**436: `    """The instance pin nearest to (x, y), other than one at (x, y) itself, as a text for a report: where the stub probably belongs."""`**

Its description.

**437: `    pins = [(abs(px - x) + abs(py - y), inst['name'], name, px, py) for inst in found['insts'] if inst['kind'] == 'instance'`**

For every pin of every real instance (not ports, labels or the title), its distance from the point (along x plus along y, as a

**438: `            for name, px, py in inst['pins'] if (px, py) != (x, y)]`**

wire would run), its instance, name and place; a pin at the point itself is left out.

**439: `    if not pins: return 'none'`**

No instance pins at all: say so.

**440: `    dist, inst, name, px, py = min(pins)`**

The nearest one: `min` compares the distance first.

**441: `    return setTmplt(CFG['texts']['near'], dict(inst=inst, pin=name, x=f'{px:g}', y=f'{py:g}', dist=f'{dist:g}'))`**

As a text, e.g. `QP of LTCH1 at (690, 480), 40 away` (template `near` in the YAML).

#### `check_file` (line 444)

**444: `def check_file(path, fix=False):`**

The design rule check of one schematic (`--check`), required by item 13v of `docs/procedures/xschem_drawing.md`; with `fix` (`--fix`) it also puts back stubs moved off their pins.

**445: `    """Design rule check of one schematic (a relative path not found is looked for under the library root, CFG lib_root):`**

Its description: a relative path not found from the current folder is looked for under `lib_root` of the YAML
(std28_lib), so `--check km_tb_lib/sch/CELL.sch` works from the CarrySave root.

**446: `    print every fault, one per line; return 1 if it has any (open instance pins and labels joined by name are listed,`**

print every fault, one per line; return 1 if it has any (open instance pins and labels joined by name are only listed).

**447: `    not counted). Faults: loose wire ends, floating labels and ports with a net named nowhere else, symbols not found, a file the`**

(continued)

**448: `    parser cannot read. Stubs moved off their pins by accident (stub_moves) are listed as FIX?; with fix they are put back and the`**

(continued)

**449: `    file is written (write_fix)."""`**

(continued)

**450: `    T = CFG['texts']`**

The report's templates, from the YAML.

**451: `    if not path.is_file(): path = Path(CFG['lib_root']) / path`**

A path not found as given: look for it under the library root (`lib_root` in the YAML).

**452: `    if not path.is_file():`**

Still not found:

**453: `        print(setTmplt(T['check_nofile'], dict(file=path)))`**

say so (template `check_nofile`),

**454: `        return 1`**

and count it as one fault.

**455: `    text = path.read_text(errors='surrogateescape')`**

The schematic's text.

**456: `    verdict, detail = xp.verdict(text)`**

The parser's verdict on it (`docs/xsch_parser.md` 5.1).

**457: `    if verdict in ('foreign', 'unsupported', 'error'):`**

A file the parser cannot read

**458: `        print(setTmplt(T['check_unread'], dict(file=path, verdict=verdict, detail=detail)))`**

is reported

**459: `        return 1`**

and count it as one fault.

**460: `    found = derive(text)`**

The derived items (line 62).

**461: `    loose = dangling(found)`**

The loose wire ends (line 89).

**462: `    alone = floating(found)`**

The pins that touch nothing (line 103).

**463: `    moves, unsure = stub_moves(found, loose, alone)`**

The stubs moved off their pins (line 211),

**464: `    moves, whole = whole_moves(found, moves)`**

less those that are really an instance moved off all its stubs (line 248).

**465: `    if fix and (moves or whole): return write_fix(path, text, found, moves, whole)`**

With `--fix` and something to fix: make the moves and write the file (line 415), which checks it again.

**466: `    faults, joined, open_pins = sort_floating(found, alone)`**

Sort them: faults, joined by name, open (line 156).

**467: `    widths = width_faults(found)`**

The labels of the wrong net count (line 340).

**468: `    stale = stale_labs(found)`**

The wires with an out-of-date `lab=` (line 357).

**469: `    dead = dead_ports(found)`**

Ports reaching no instance pin (line 391);

**470: `    short = shorts(found)`**

groups of wires with two net names (line 405);

**471: `    dups = duplicates(found)`**

names used more than once (line 420);

**472: `    zeros = zero_wires(found)`**

wires of zero length (line 430).

**473: `    lines = [setTmplt(T['check_missing'], dict(symbol=name)) for name in found['missing']]`**

The report lines: first one for each symbol not found or not readable.

**474: `    for x, y, k in loose:`**

Then for each loose wire end:

**475: `        line, wire = found['wire_recs'][k]`**

the file line and text of its wire;

**476: `        lines.append(setTmplt(T['check_loose'], dict(x=f'{x:g}', y=f'{y:g}', line=line, wire=wire, near=nearest(x, y, found))))`**

a line with its place, that wire and the nearest instance pin.

**477: `    for kind, inst, pin, x, y, lab, nowhere in faults:`**

For each floating label or port that is a fault:

**478: `        lines.append(setTmplt(T['check_floating'], dict(kind=kind, inst=inst, lab=lab, nowhere=nowhere, x=f'{x:g}', y=f'{y:g}',`**

a line with its name, net, place, the nets named nowhere else

**479: `                                                       near=nearest(x, y, found))))`**

and the nearest instance pin.

**480: `    for kind, inst, pin, x, y, lab in joined:`**

For each label or port joined by name:

**481: `        lines.append(setTmplt(T['check_joined'], dict(kind=kind, inst=inst, lab=lab, x=f'{x:g}', y=f'{y:g}')))`**

a line saying so (not a fault).

**482: `    for kind, inst, pin, x, y, lab in open_pins:`**

For each open instance pin:

**483: `        lines.append(setTmplt(T['check_open'], dict(inst=inst, pin=pin, x=f'{x:g}', y=f'{y:g}')))`**

a line with its pin, instance and place.

**484: `    for name, lab, x, y, lost, all_bits in dead:`**

For each port reaching nothing:

**485: `        lines.append(setTmplt(T['check_dead' if all_bits else 'check_dead_bits'], dict(name=name, lab=lab, x=f'{x:g}', y=f'{y:g}', lost=lost)))`**

a fault line if none of its nets reaches an instance (template `check_dead`), else a warning line (`check_dead_bits`).

**486: `    for names, x, y in short:`**

For each group with two net names:

**487: `        lines.append(setTmplt(T['check_short'], dict(names=names, x=f'{x:g}', y=f'{y:g}')))`**

a warning line (template `check_short`).

**488: `    for kind, name, n in dups:`**

For each name used more than once:

**489: `        lines.append(setTmplt(T['check_dup_label' if kind == 'label' else 'check_dup'], dict(kind=kind, name=name, n=n)))`**

a warning line for labels (`check_dup_label`), else a fault line (`check_dup`).

**490: `    for line, wire in zeros:`**

For each wire of zero length:

**491: `        lines.append(setTmplt(T['check_zero'], dict(line=line, wire=wire)))`**

a warning line (template `check_zero`).

**492: `    for line, wire, names in stale:`**

For each:

**493: `        lines.append(setTmplt(T['check_stale'], dict(line=line, wire=wire, names=names)))`**

a warning line (template `check_stale`); warnings are not counted as faults.

**494: `    for inst, pin, x, y, w, n, lab, lw in widths:`**

For each:

**495: `        lines.append(setTmplt(T['check_width'], dict(inst=inst, pin=pin, x=f'{x:g}', y=f'{y:g}', w=w, n=n, lab=lab, lw=lw)))`**

a line with the label, its net count, the pin, its instance, place and width (template `check_width`).

**496: `    n_dups = sum(1 for d in dups if d[0] != 'label')`**

The duplicate names that are faults: instances and ports, not labels;

**497: `    n_dead = sum(d[5] for d in dead)`**

the ports none of whose nets reaches an instance;

**498: `    n_faults = len(found['missing']) + len(loose) + len(faults) + len(widths) + n_dead + n_dups`**

the faults: symbols not found, loose wire ends, floating labels and ports, wrong net counts, ports reaching nothing, duplicate instance and port names.

**499: `    print(setTmplt(T['check_head'], dict(file=path, faults=n_faults, joined=len(joined), open=len(open_pins))))`**

The head line: the file, its faults, its labels joined by name and its open instance pins.

**500: `    for line in lines: print(line)`**

Then the report lines.

**501: `    for name, dx, dy, n in whole:`**

For each instance that moved off its stubs:

**502: `        line = found['items'][n]['line']`**

its line in the file;

**503: `        print(setTmplt(T['check_fixable_inst'], dict(inst=name, dx=f'{dx:g}', dy=f'{dy:g}', line=line)))`**

a line saying `--fix` would move it back (`FIX?`).

**504: `    for inst, pin, dx, dy, wires, names in moves:`**

For each stub move:

**505: `        lines = stub_lines(found, wires, names)`**

the file lines of its wires and labels;

**506: `        print(setTmplt(T['check_fixable'], dict(inst=inst, pin=pin, dx=f'{dx:g}', dy=f'{dy:g}', lines=lines)))`**

a line saying `--fix` would move it (`FIX?`).

**507: `    for inst, pin in unsure: print(setTmplt(T['check_unsure'], dict(inst=inst, pin=pin)))`**

For each undecided pin: a line saying so (`?`); nothing is moved for it.

**508: `    return int(n_faults > 0)`**

1 if there is any fault, else 0: `main` uses it as the exit status.

#### `stub_lines` (line 511)

**511: `def stub_lines(found, wires, names):`**

Gives the file lines of a stub's wires and labels, for a report line.

**512: `    """The file lines of a stub's wires and labels, as a text for a report."""`**

Its description.

**513: `    nums = [found['wire_recs'][k][0] for k in wires] + [found['items'][found['insts'][k]['at']]['line'] for k in names]`**

Each wire's file line, and each label's.

**514: `    return ', '.join(str(n) for n in sorted(nums))`**

In order, as text.

#### `write_fix` (line 517)

**517: `def write_fix(path, text, found, moves, whole):`**

Makes the moves and writes the file (`--fix`).

**518: `    """Make the moves; check that the new text reads and that each pin is now connected; keep a copy of the old file (stub fix_folder`**

Its description.

**519: `    in the YAML); write the new one; list the moves; check the file again."""`**

(continued)

**520: `    T = CFG['texts']`**

The report's templates, from the YAML.

**521: `    new = apply_moves(found, moves, whole)`**

The new text (line 292).

**522: `    still = {(a[1], a[2]) for a in floating(derive(new))}`**

The pins that would still touch nothing in the new text: (instance, pin).

**523: `    bad = [(inst, pin) for inst, pin, *_ in moves if (inst, pin) in still]`**

A stub moved for a pin that still touches nothing: something went wrong;

**524: `    bad += [(name, 'all') for name, *_ in whole if name in {inst for inst, _ in still}]`**

likewise for an instance moved back.

**525: `    if bad or xp.verdict(new)[0] in ('foreign', 'unsupported', 'error'):`**

Anything wrong, or a new text the parser cannot read:

**526: `        print(setTmplt(T['fix_failed'], dict(file=path, pins=bad)))`**

say so

**527: `        return 1`**

and count it as one fault.

**528: `    keep = Path(CFG['stub']['fix_folder']) / f"{path.stem}.{time.strftime('%Y%m%d-%H%M%S')}.sch"`**

Where the old file is kept: `out/xsch_items/fix/NAME.YYYYMMDD-HHMMSS.sch` (`stub: fix_folder` in the YAML).

**529: `    keep.parent.mkdir(parents=True, exist_ok=True)`**

Make that folder if needed.

**530: `    keep.write_text(text, errors='surrogateescape')`**

Keep the old file there.

**531: `    path.write_text(new, errors='surrogateescape')`**

Write the new file in place of the old.

**532: `    for name, dx, dy, n in whole:`**

For each instance that moved off its stubs:

**533: `        line = found['items'][n]['line']`**

its line in the file;

**534: `        print(setTmplt(T['fixed_inst'], dict(file=path.name, inst=name, dx=f'{dx:g}', dy=f'{dy:g}', line=line)))`**

a line saying so (`FIXED`).

**535: `    for inst, pin, dx, dy, wires, names in moves:`**

For each stub move:

**536: `        lines = stub_lines(found, wires, names)`**

the file lines of its wires and labels;

**537: `        print(setTmplt(T['fixed'], dict(file=path.name, inst=inst, pin=pin, dx=f'{dx:g}', dy=f'{dy:g}', lines=lines)))`**

a line saying so (`FIXED`).

**538: `    print(setTmplt(T['fix_kept'], dict(keep=keep)))`**

Where the old file is kept.

**539: `    return check_file(path)`**

Check the new file (line 359), and give its result.

### 8.13 Checking a folder

#### `check_tree` (line 542)

**542: `def check_tree(root):`**

Checks every schematic of a folder.

**543: `    """Derive the items of every .sch under root; print the totals; write the report: missing symbols, files with loose wire ends."""`**

Its description.

**544: `    t0 = time.time()`**

The start time.

**545: `    every = sorted(p for p in root.rglob('*.sch') if p.is_file())`**

Every schematic under the folder, sorted;

**546: `    skip = xs.refresh()`**

the do_not_check list, first brought up to date: pairs being developed (uncommitted in std28_lib) are added (`docs/xsch_skip.md` section 3);

**547: `    files = [p for p in every if not xs.skipped(p, skip)]`**

those whose pair is not on the list are checked;

**548: `    held = {xs.key_of(p) for p in every if xs.skipped(p, skip)}`**

the pairs skipped,

**549: `    print(setTmplt(xs.CFG['texts']['skipped'], dict(n=len(held))))`**

and how many, on the screen.

**550: `    insts = ends = open_pins = n_joined = n_stale = 0`**

Counters for the whole folder: instances, wire ends, open instance pins, labels and ports joined by name, out-of-date wire `lab=`;

**551: `    stale_files = []`**

and the files with out-of-date wire `lab=`.

**552: `    more = dict(dead=[], dead_bits=0, short=[], dup=[], dup_labels=0, zero=0)`**

Counters for the four further checks: files with ports reaching nothing, ports with some bits only reaching nothing, files with two-name groups, files with duplicate names, duplicate label names, zero-length wires.

**553: `    missing, loose_files, float_files, unread = {}, [], [], []`**

Missing symbols (name -> how often), files with loose ends, files with floating label or port pins, files the parser cannot read.

**554: `    for path in files:`**

For each schematic:

**555: `        text = path.read_text(errors='surrogateescape')`**

The schematic's text.

**556: `        if xp.verdict(text)[0] in ('foreign', 'unsupported', 'error'):`**

if the parser gives it no records (not xschem, a record not read yet, or an error, `docs/xsch_parser.md` 5.1),

**557: `            unread.append(str(path.relative_to(root)))`**

note it

**558: `            continue`**

nothing is moved for it.

**559: `        found = derive(text)`**

The derived items (line 62).

**560: `        loose = dangling(found)`**

The loose wire ends (line 89).

**561: `        alone = floating(found)`**

The pins that touch nothing (line 103).

**562: `        faults, joined, opens = sort_floating(found, alone)`**

Sort the floating pins (line 156).

**563: `        open_pins += len(opens)`**

Count the open instance pins

**564: `        n_joined += len(joined)`**

and the labels and ports joined by name.

**565: `        stale = stale_labs(found)`**

The wires with an out-of-date `lab=` (line 357).

**566: `        n_stale += len(stale)`**

counted,

**567: `        if stale: stale_files.append((len(stale), str(path.relative_to(root))))`**

and the file noted if it has any.

**568: `        name = str(path.relative_to(root))`**

The file's name under the folder.

**569: `        dead = dead_ports(found)`**

Ports reaching no instance pin:

**570: `        whole = sum(d[5] for d in dead)`**

those none of whose nets reaches one,

**571: `        more['dead_bits'] += len(dead) - whole`**

the others counted apart,

**572: `        if whole: more['dead'].append((whole, name))`**

and the file noted with its count.

**573: `        short = shorts(found)`**

Groups with two net names:

**574: `        if short: more['short'].append((len(short), name))`**

the file noted if it has any.

**575: `        dups = duplicates(found)`**

Names used more than once:

**576: `        n_dup = sum(1 for d in dups if d[0] != 'label')`**

the faults (instances, ports);

**577: `        more['dup_labels'] += len(dups) - n_dup`**

the labels counted apart;

**578: `        if n_dup: more['dup'].append((n_dup, name))`**

the file noted if it has faults.

**579: `        more['zero'] += len(zero_wires(found))`**

Wires of zero length, counted.

**580: `        insts += len(found['insts'])`**

add its instances

**581: `        ends += 2 * len(found['wires'])`**

and its wire ends (two per wire) to the totals;

**582: `        for name in found['missing']: missing[name] = missing.get(name, 0) + 1`**

count its missing symbols;

**583: `        if loose: loose_files.append((len(loose), str(path.relative_to(root))))`**

and note it if it has loose ends.

**584: `        if faults: float_files.append((len(faults), str(path.relative_to(root))))`**

and note it if it has floating labels or ports.

**585: `    n_loose = sum(n for n, _ in loose_files)`**

All loose ends together.

**586: `    n_float = sum(n for n, _ in float_files)`**

All floating label and port pins together.

**587: `    secs = f'{time.time() - t0:.1f}'`**

The time taken.

**588: `    print(setTmplt(CFG['texts']['summary'], dict(files=len(files), root=root, secs=secs, insts=insts, missing=sum(missing.values()),`**

Print the totals (template `summary`).

**589: `                                                 ends=ends, loose=n_loose, floating=n_float, joined=n_joined, open_pins=open_pins, stale=n_stale, stale_files=len(stale_files),`**

(continued) the wire ends and the counts of the earlier checks;

**590: `                                                 dead=sum(n for n, _ in more['dead']), dead_files=len(more['dead']), dead_bits=more['dead_bits'],`**

(continued) the ports reaching nothing, their files, and the ports with some bits only;

**591: `                                                 shorts=sum(n for n, _ in more['short']), dups=sum(n for n, _ in more['dup']),`**

(continued) the two-name groups and the duplicate instance or port names;

**592: `                                                 dup_labels=more['dup_labels'], zero=more['zero'])))`**

(continued) the duplicate label names and the zero-length wires.

**593: `    report = Path(CFG['report'])`**

The report file, `out/xsch_items/report.yaml`.

**594: `    report.parent.mkdir(parents=True, exist_ok=True)`**

Make its folder.

**595: `    worst = [f'{n:5d}  {name}' for n, name in sorted(loose_files, reverse=True)[:CFG['report_files']]]`**

The 20 files with the most loose ends (`report_files:`), most first.

**596: `    worst_float = [f'{n:5d}  {name}' for n, name in sorted(float_files, reverse=True)[:CFG['report_files']]]`**

The 20 files with the most floating label and port pins, most first.

**597: `    out = dict(root=str(root), schematics=len(files), not_read=unread, seconds=float(secs), instances=insts, missing_symbols=missing,`**

Everything the report holds:

**598: `               wire_ends=ends, loose_ends=n_loose, files_with_loose_ends=len(loose_files), most_loose_ends=worst,`**

(continued)

**599: `               floating_labels_ports=n_float, files_with_floating=len(float_files), most_floating=worst_float,`**

the floating labels and ports that are faults, in how many files, the worst files,

**600: `               joined_by_name=n_joined, open_instance_pins=open_pins, stale_wire_labs=n_stale,`**

the labels and ports joined by name, the open instance pins, the wires with an out-of-date `lab=`,

**601: `               most_stale=[f'{n:5d}  {name}' for n, name in sorted(stale_files, reverse=True)[:CFG['report_files']]],`**

the files with the most out-of-date wire `lab=`,

**602: `               dead_ports=sum(n for n, _ in more['dead']), most_dead_ports=[f'{n:5d}  {name}' for n, name in sorted(more['dead'], reverse=True)[:CFG['report_files']]],`**

the ports reaching nothing and the files with the most of them,

**603: `               ports_with_dead_bits=more['dead_bits'], shorts=[f'{n:5d}  {name}' for n, name in sorted(more['short'], reverse=True)],`**

the ports with some bits only reaching nothing, and every file with two-name groups,

**604: `               duplicate_names=[f'{n:5d}  {name}' for n, name in sorted(more['dup'], reverse=True)], duplicate_labels=more['dup_labels'],`**

every file with duplicate instance or port names, the duplicate label names,

**605: `               zero_length_wires=more['zero'])`**

and the zero-length wires.

**606: `    report.write_text(yaml.safe_dump(out, sort_keys=False))`**

write it as YAML.

**607: `    print(setTmplt(CFG['texts']['summary_end'], dict(report=report)))`**

Print where it is.

**608: `    return out`**

The set of nets.

### 8.14 The example chain

#### `run` (line 611)

**611: `def run(text):`**

The example's chain.

**612: `    """The example chain for one schematic's text: its derived items, its loose wire ends, its pins that touch nothing."""`**

Its description.

**613: `    found = derive(text)`**

The derived items (line 62).

**614: `    loose = dangling(found)`**

The loose wire ends (line 89).

**615: `    alone = floating(found)`**

The pins that touch nothing (line 103).

**616: `    return found, loose, alone`**

All three.

### 8.15 The program

**619: `# ---- the program ----`**

A comment that starts the program part.

#### `main` (line 620)

**620: `def main():`**

What runs when the file is started as a program.

**621: `    """No path or a folder: check every schematic. A file (or --example, or --debug alone: the example): every step."""`**

Its description.

**622: `    ap = argparse.ArgumentParser(description='The derived items of xschem schematics: docs/xsch_items.md')`**

The command-line reader.

**623: `    ap.add_argument('path', nargs='?', help='a .sch file: print every step of deriving its items; a folder: check every schematic in it '`**

`path`: a schematic or a folder.

**624: `                                            '(default: the library of xsch_items.yaml)')`**

The rest of its help text.

**625: `    ap.add_argument('--check', nargs='+', metavar='SCH', help='design rule check of these schematics: every fault listed; exit status 1 if any')`**

`--check SCH ...`: the design rule check of these schematics.

**626: `    ap.add_argument('--fix', nargs='+', metavar='SCH', help='--check, and first put back stubs moved off their pins (each move listed)')`**

`--fix SCH ...`: the same check, after putting back the stubs moved off their pins.

**627: `    ap.add_argument('--example', action='store_true', help="print every step for the YAML's example schematic")`**

`--example`: the steps of the YAML's example schematic.

**628: `    ap.add_argument('--debug', action='store_true', help='then step through it in the debugger (without a file: the example)')`**

`--debug`: then the debugger.

**629: `    ap.add_argument('--stops', default=','.join(CFG['example']['stops']), help='functions to stop in, separated by commas')`**

`--stops`: the functions to stop in (by default `derive`, `dangling`).

**630: `    a = ap.parse_args()`**

Read the command line.

**631: `    files = [(f, False) for f in a.check or []] + [(f, True) for f in a.fix or []]`**

The files to check, each with whether to fix it:

**632: `    for f, _ in files: xs.requested(Path(f))`**

A check of these files was asked for: their pairs come off the do_not_check list (`xs.requested`, `docs/xsch_skip.md` section 3).

**633: `    if files: sys.exit(max(check_file(Path(f), fix) for f, fix in files))`**

check each; end with exit status 1 if any has a fault left, else 0.

**634: `    path = Path(a.path) if a.path else None`**

The path, or `None`.

**635: `    if not (a.debug or a.example) and (path is None or path.is_dir()): return check_tree(path or Path(CFG['library']))`**

No path or a folder, and neither `--example` nor `--debug`: check the folder (km_lib by default) and end.

**636: `    path = path or Path(CFG['example']['file'])`**

Otherwise the file given, or the example's.

**637: `    text = path.read_text(errors='surrogateescape')`**

The schematic's text.

**638: `    stops = [s for s in a.stops.split(',') if s]`**

The names given to `--stops`.

**639: `    unknown = [s for s in stops if s not in sbs.def_lines(__file__)]`**

Those that are not functions here.

**640: `    if unknown: ap.error(f'no function {", ".join(unknown)}; there are: {", ".join(sbs.def_lines(__file__))}')`**

If any, stop with a list of the functions there are.

**641: `    load_symbol.cache_clear()`**

Empty the symbol cache, so that the steps below read the symbols again and `load_symbol` is seen at work.

**642: `    found, loose, alone = run(text)`**

Derive the items once, for the summary line.

**643: `    kinds = [i['kind'] for i in found['insts']]`**

The kinds of all instances.

**644: `    faults, joined, opens = sort_floating(found, alone)`**

Sort the floating pins (line 156).

**645: `    end = dict(ports=kinds.count('port'), labels=kinds.count('label'), instances=kinds.count('instance'), loose=len(loose),`**

The numbers of the summary line (template `example_end`).

**646: `               ends=2 * len(found['wires']), floating=len(faults), joined=len(joined), open_pins=len(opens))`**

the wire ends, floating labels and ports that are faults, those joined by name, open instance pins.

**647: `    load_symbol.cache_clear()`**

Empty the symbol cache, so that the steps below read the symbols again and `load_symbol` is seen at work.

**648: `    sbs.show_example(__file__, run, text, CFG, dict(file=path), end)`**

Print the steps (section 6.3).

**649: `    if a.debug:`**

With `--debug`:

**650: `        load_symbol.cache_clear()`**

Empty the symbol cache, so that the steps below read the symbols again and `load_symbol` is seen at work.

**651: `        sbs.debug(__file__, run, text, stops, CFG['texts']['debug_head'])`**

run the chain in the debugger.

**654: `if __name__ == '__main__':`**

Run `main` when the file is started as a program.

**655: `    main()`**

(continued)

