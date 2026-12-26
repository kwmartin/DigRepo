# Looking at a circuit in the browser (`tools/sfg_view.py`)

The program puts the drawings of a circuit, and of every cell inside it, into one web page. Click a wire, and everything that belongs to the same signal is marked.
Double-click a cell, and its own drawing opens; a marked signal stays marked there.

Contents: [How to use it](#1-how-to-use-it) · [What a signal is](#2-what-a-signal-is) · [How it works](#3-how-it-works) · [How it is tested](#4-how-it-is-tested) ·
[Which file does what](#5-which-file-does-what)

The example is CORDIC_ANGLE, `dsp/cordic/cordic_angle.yml`.

## 1. How to use it

In a terminal (`vy` is the project's Python, `docs/README.md`):

```
cd /home/Dropbox/programming/Python/CarrySave
vy tools/sfg_view.py dsp/cordic/cordic_angle.yml             # writes the page and opens it in the browser
vy tools/sfg_view.py dsp/cordic/cordic_angle.yml --no-open   # only writes it
```

- **Input:** a circuit's netlist, the same file as for `tools/struct_sfg.py`. It is only read.
- **Output:** `out/view/cordic_angle.html`. The file holds everything it needs, so it can be opened again by double-clicking it, or sent to somebody. It is not in git;
  make it again whenever the circuit or a drawing has changed.

| To do this | Do that |
|---|---|
| mark a signal | click its wire, its name, or a pin it goes to |
| look into a cell | double-click its box; or click it, then the button "Open" at the bottom |
| go back up | the browser's Back button, or a name in the path at the top, e.g. LDI_RSNTR4 › GEN |
| clear the marks | Esc, or click on empty paper |
| larger, smaller | mouse wheel; the point under the mouse stays where it is |
| move the drawing | drag it |
| find a signal | type its name into the field at the top, then Enter |
| see the whole marked signal, or the whole drawing | the buttons "Whole signal" and "Whole drawing" |
| go to one end of the signal | its button at the bottom: the names of the marked signal stand there, and all pins it is connected to |
| another view | the buttons beside the circuit's name |

The view "cells and wires" is there for every circuit. The math and hardware views appear if they have been made with `tools/struct_sfg.py`; changes made with the mouse in the
editor are shown. If a drawing no longer agrees with the netlist, the page says so in red and names the command that makes it again.

**Inside a cell** everything works as before. The path at the top shows where you are: `LDI_RSNTR4 › GEN (KM_COEFF_GEN6)` is the cell called GEN in LDI_RSNTR4, of the kind KM_COEFF_GEN6.
Going back shows the same part of the drawing as when you left it, with the cell you opened marked.

**A signal through the levels.** Mark a signal, then double-click a cell it goes to: inside, the same signal is marked, under the name it has there. Example, LDI_RSNTR4: click the wire
`KC[15:0]` (the table of multiples of the coefficient k), then double-click the multiplier MLT1. Inside, its input `D[15:0]` is marked, and the line at the bottom has a button "↑ one level up, in LDI_RSNTR4: KC[15:0]".

- The button goes up and marks that signal there. So for any input or output inside a cell, click it to see what it is connected to outside.
- Back does the same. If the signal marked inside does not leave the cell, the mark from before is shown again.
- In a basic cell, the pins of the marked signal are coloured in the table; its column "One level up" shows what each pin is connected to. It is empty for pins that the drawing leaves out: the clock, INIT and unused outputs.
- If the signal goes to several pins of the cell, all of them are marked inside.
- The whole signal is marked, also if only some of its bits go into the cell. The button and the table show which bits.
- It works in the view "cells and wires" only.

Other things to know:

- A box marked ×20 stands for 20 equal cells; it opens the one drawing they share.
- A basic cell, such as a gate, a register or an adder, has no drawing. The page then shows what it does: formulas, its pins, and for a small gate its truth table.
- The math and hardware views show calculations, not single cells. There a double-click opens nothing; choose "cells and wires" first.
- The end of the page's address says where you are, `#LDI_RSNTR4/GEN`, so a place inside a circuit can be bookmarked.

Try it: type `T6` and press Enter. In this drawing T6 is not one connected wire. It leaves the cell AT6, goes to INT6 and to the output SB2, and is
taken again further right at XK2 and OS4, where only the name `» T6` stands. All of these are marked.

## 2. What a signal is

- **In "cells and wires"**: one net of the netlist, with all its bits. If one pin takes `ZP[12]` and another `ZP[11:0]`, both belong to the signal ZP. An output with a
  name of its own, such as SB2 above, belongs to the net it comes from. A constant (0) is not a signal.
- **In the math and hardware views**: what one circle or box gives. The two numbers of a carry-save adder, a sum and a carry, are one signal, `(S1, C1)`. A coefficient that
  is drawn at several places, such as k, is one signal.

A click on a circle or a box z⁻¹ marks what it gives.

## 3. How it works

1. `figures` makes the view "cells and wires" new from the netlist, reads the figure files of the other two, and compares each with the netlist.
2. `signals` (in `lib/sfg_signals.py`) follows every wire back to where it begins and takes the name that stands there. All wires with the same net get the same signal.
3. `view` draws the figure as a picture. The letters in it are only shapes, so the picture alone does not know any names. Therefore it also lists where each wire and
   each text is, and to which signal it belongs.
4. `below` lists the netlists of all cells inside the circuit, each once, and steps 1 to 3 are done for each of them at the same time. For every box the page gets the name of the cell
   it opens. A basic cell gets its text from `describe` in `lib/cell_function.py`; the formulas are in `lib/cell_function.yaml`.
5. `levels` (in `lib/sfg_signals.py`) lists for each box which signal is at which pin, and for each input and output of a circuit its signal inside. The pin D of the box MLT1 and the input D of its cell
   KM_CS_MULT4 have the same name: that is how the page finds the way down and up.
6. `write` puts pictures and lists into the page, `tools/sfg_view.html`. There an invisible, wider line lies over each wire and takes the click.

The page may not be larger than 10 MB (`most` in `tools/sfg_view.yaml`). If it would be, the deepest cells are left out, and the page gives the command that shows them. No circuit needs this now:
the largest page, TST_CORDIC4, has 3.2 MB.

Why one file and not several: a page opened from the disk may not load other files in Chrome. Why no program that keeps running, such as a small web server: it would have to be started
and stopped.

## 4. How it is tested

- **The signals.** For all 85 circuits the signal at every pin, input and output of the drawing was compared with the net that the netlist connects there: 5172 places,
  0 differences (2026-12-26). The program repeats this for its circuit at every run (`compare` in `lib/sfg_signals.py`).
- **The boxes.** `vy tools/sfg_view_check.py --all` compares, for all 85 circuits, the cell that each box opens, and the signal at each of its pins, with the netlist. 2026-12-26: 103 different drawings, 1038 boxes with 4215 pins, 0 wrong, in 6 seconds.
- **The page.** `vy tools/sfg_view_check.py` opens the pages of KM_COEFF_GEN6, CORDIC_ANGLE, LDI_RSNTR4, CMPLX_FLTR_CORE5 and CORDIC_24 in Chrome and in Firefox. In their drawings and those of all
  cells inside them it clicks every wire, every text and every element with a simulated mouse. After each click the right wires must be marked and no others. It double-clicks every box while one of its signals is marked: the right cell must open,
  with the right signal marked, and going up must show the same place and signal as before. For all other signals at the boxes it compares what the page calculates. It also tries Esc, empty paper, wheel, dragging, the search and a wrong address. 2026-12-26: 5042 clicks and 330 double-clicks in each browser, 0 wrong, in about 30 seconds.
  Nine faults put in on purpose were all found: a box that opens the wrong cell, a wire with the wrong signal, no double-click, a forgotten place, and five in following a signal.
- **The formulas of the basic cells.** `vy lib/cell_function.py` calculates each formula and compares it with the model that the simulation uses. 2026-12-26: 31 models, 34800 results, 0 different.

A click exactly where two wires cross can only mean one of them; click beside the crossing.

## 5. Which file does what

| File | Its job | Main functions |
|---|---|---|
| `tools/sfg_view.py` | makes the page and opens it | `figures`, `view`: one drawing; `boxes`: what a double-click opens; `below`: the cells inside; `joined`, `write`, `page` |
| `tools/sfg_view.html` | the page: what happens at a click, wheel, search | `show`: one drawing; `choose`: marks a signal; `look`: the part that is seen; `find`: search; `pick`: a click on a box; `go`: shows the place in the address; `followed`: the marked signal, one level down or up; `text`: a basic cell |
| `tools/sfg_view.yaml` | words, colour, line widths | |
| `lib/sfg_signals.py` | which wires and names belong together | `net`: `4{NEG}` → NEG; `signals`; `levels`: from a cell to the one inside it; `compare`: with the netlist |
| `lib/cell_function.py`, `lib/cell_function.yaml` | what a basic cell does, as text; and the formulas | `describe`; `compare`: with the models |
| `tools/sfg_view_check.py` | the test in both browsers | `Chrome`, `Firefox`: drive the browser; `clearest`: where to click a wire; `run`; `every`: the test `--all` |

Left out, to keep this short: an explanation of every line, and an example calculated by hand, because the program calculates nothing.
