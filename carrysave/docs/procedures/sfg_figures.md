# Signal-flow-graph figures from a block YAML or a Struct netlist (procedure sfg-figures)

Two ways to a figure: **from a Struct netlist, made by a program and improved with the mouse** (sections 2a and 2b, skill `/sfg`), or with every
position written by hand in a `figure:` section (section 2).

For the designer, with every command from the netlist to the finished document: `docs/README.md`, "From a netlist to its document".

How to draw a block's signal-flow graph (SFG) for a paper, in the style of the designer's hand drawings
(`/home/Dropbox/doc/Papers/IEEE/CMPLX_MLTPLY/Figs/Filter_3E.odg`, LibreOffice Draw), from the block's YAML. Written
2026-12-06 (plan `~/.claude/plans/binary-knitting-firefly-of-c487c3d4-15cc-4ed1-8ad7-ff652f466b9f.md`).

Run from the CarrySave folder; `vy` is the project's Python; `docs/README.md` says how to get it. The programs need pycairo, and some of them
sympy. DigRepo's `setup.sh` installs pycairo if it can be compiled, and not sympy (`vy -m pip install sympy`). On the designer's computers
(2026-12-18): g23 has both; g22 has no pycairo in `vy`, so use `/usr/bin/python3` (pycairo 1.25.1, sympy 1.12) there.

## 1. Notation

| Element | Drawn as | YAML node type |
|---|---|---|
| input | open circle, its label on the left | `input` |
| output | the last arrow, its label after it | `output` |
| adder | circle with "+"; a "−" beside each subtracted input | `adder` (branch `sign: '-'`) |
| delay (register) | box with z⁻¹ | `delay` |
| gain (coefficient; a shift right by s is the gain 2⁻ˢ) | the coefficient's name, with subscript, above the branch; or the coefficient's `label` | branch `gain` |
| variable gain (a signal times a control input such as a) | circle with "×"; the control input enters it as a second branch | `mult` |
| pick-off point | filled dot | `dot` |
| carry-save adder, carry-propagate adder (hardware view) | box CSA, box CPA; a "−" beside a subtracted input | `csa`, `cpa` |
| sum/carry pair | one double line with one arrow | branch `pair: true` |
| complex signal (real and imaginary part in one) | very bold line, its sum/carry pair two bold lines (designer, 2026-12-25); sizes: `complex` in `tools/sfg_style.yaml` | branch `complex: true` |
| block (a cell drawn whole) | rectangle, its label inside, a label beside each pin inside the edge | `block` |

Wires are orthogonal, on a grid; arrows show the signal's direction and end on the adder's circle or the box's edge.
The look (sizes, line widths, fonts, offsets), measured from Filter_3E.odg, is in `tools/sfg_style.yaml`: change it
there, never in a figure.

## 2. The `figure:` section of the block YAML

The figure is the filter as the designer draws it, which need not be the hardware of `operations` (Filter_3E's figure
has k1·(In − R3), the hardware k1·X − k1·R3 with carry-save adder pairs). Example: `dsp/filter_3e.yml`.

```yaml
figure:
  grid: 0.25                       # cm per grid step
  out: out/figures/filter_3e_sfg   # writes .pdf, .svg, .png (only the .pdf is in git)
  values: [50, 35.5]               # centre of the "k1 = 1/4" block (from coeffs[*].value); omit for none
  nodes:                           # name: {type, at: [column, row] in grid steps, label (input/output), net}
    In: {type: input, at: [11, 20], label: In, net: X}
    D1: {type: delay, at: [31.5, 20], net: R1}
  branches:                        # from -> to through the bends `via` ([column, row] each)
    - {from: A1, to: A2, gain: k1}                       # label above the longest horizontal segment
    - {from: P_In, to: A5, via: [[14, 14], [62, 14]], gain: k3, gain_at: [43.5, 12.5]}
    - {from: P_R3b, to: A1, via: [[18, 28]], sign: '-'}
```

- `net`: the net or register of the YAML this node equals (the input's input net, each delay's register, the
  output's output); `--check` proves each.
- Every dot, delay and output has exactly one incoming branch; an adder adds all of its incoming branches.
- Input and output labels: trailing digits become a subscript (`X0` is drawn X₀).
- A coefficient may have `label:` (drawn instead of its name; `^{...}` superscript, `_{...}` subscript, e.g.
  `"d^{2}·2^{−17}"`) and `expr:` (its value as `--check` sees it, a sympy expression, e.g. `d/256`; without it the
  coefficient is a symbol). Example: `dsp/cordic/cordic_stage1_sfg.yml`.
- A combinational block has `registers: {}`. A block with several inputs (one `input` node per YAML input) must be
  linear: `--check` compares each output as one expression in the inputs.
- A block: `size: [w, h]` (grid steps, centred on `at`), `label` (markup), `ports: {port: [side, column or row, label]}`
  (side left/right: the row; top/bottom: the column; label optional) and `expr: {output port: formula of its input
  ports}` (a port without `expr` is an input). Branches end at `BLOCK.port`. One output may have pins on two sides
  (two ports with the same `expr`). Examples: `dsp/cordic/cordic_stage1_sfg.yml` (decoder and two "half" blocks).
- A register may have a `label:`, its name, drawn above its box or at `label_at: [column, row]`. A gain label `name = value` with `stack: true` on the
  branch is drawn on two lines.
- An input's label is on its left; `label_side: above` puts it above the circle (a row of close control inputs).
- An input with `symbol: d` instead of `net` is a control input: `--check` takes it as the symbol d. A control input
  that sets a gain (a, b, sq1 of the Cordic half) is drawn as such an input into a `mult` node (exactly two incoming
  branches, their product), with the fixed part (2⁻⁸) as an ordinary `gain`; not hidden inside a gain label
  (designer, 2026-12-18). Notes write a power of two as a shift, `1<<4`, not 16 (designer, 2026-12-18).
- `decode: {symbols: [...], rows: [[...], ...]}` (top level): values of symbols that belong together (d and what the
  decoder gives for it); `--check` then requires each difference to vanish in every row, not as a formula.
  Or generated: `over: {r: [-8192, 8191], rev: [0, 1]}` (every combination) and `define: {e0: "bit(r, -1) + ..."}`
  (Python expressions; `bit(v, k)` = bit k in two's complement, 0 for k < 0; `cosd`, `sind` of degrees; `str`). Each row is checked in exact integers
  (32768 rows in about 3 s). Example: `dsp/cordic/cordic_half2_sfg.yml`.
  `function: {output net: formula of the inputs and decode symbols}`: also checked, in every row.
  A table figure may list `assert: [Python expressions]`, relations of its decode symbols that `--check` proves in
  every row (e.g. gate formulas against the digit, `dsp/cordic/cordic_stage2_recoder.yml`).
- `figure.doc_png: docs/figures/<name>.png`: also writes the PNG there, for a Markdown document (docs/figures/ is in git;
  e.g. `docs/Lookup_2Stage_DDFS.md`).
- `figure.notes: [{at: [column, row], lines: [markup, ...]}]`: lines of text, left-aligned (style `notes`). The font (Liberation Sans) has no ⊕: write xor, xnor in words.
- `figure.table: {at, where, columns: [{head: markup, expr, shift}]}`: a table of the `decode` rows that satisfy `where`
  (Python, e.g. `rev == 0 and d >= 0`), one column per `expr`; `shift: true` writes powers of two as `1<<k`. Every
  block whose function is logic, not arithmetic (a decoder, a recoder), gets such a table as its own figure, since a
  signal-flow graph cannot show it (designer, 2026-12-18). Its YAML has `decode_from: <figure YAML>` (the decode of the
  figure that uses the block, which that figure's `--check` proves), `nodes: {}`, `branches: []`. Example:
  `dsp/cordic/cordic_stage1_decoder.yml`.
- Copying a hand drawing: its positions in cm divided by `grid` (Filter_3E.odg: main row y = 5 cm = row 20).

## 2a. A figure made from a Struct netlist, and the mouse editor

(Designer, 2026-12-25; plan `~/.claude/plans/struct-to-sfg-figures-editor.md`. How to work on a figure: section 2b.)

What to type, input and output files, every way of changing a figure, and how the programs work: `docs/struct_sfg.md`.

The figure of a circuit is made from its netlist (`docs/Struct.md`), in two views, checked against the netlist's simulation, and then
improved with the mouse. Example: FLTR5B, the real fifth-order filter, `dsp/fltr/fltr5b.yml`.

Math view, one circle per sum (`out/figures/fltr5b_sfg_math.pdf`):

![FLTR5B, math view](../figures/fltr5b_sfg_math.png)

Hardware view, every carry-save adder (CSA) and carry-propagate adder (CPA) (`out/figures/fltr5b_sfg_hw.pdf`):

![FLTR5B, hardware view](../figures/fltr5b_sfg_hw.png)

A carry-save adder adds three numbers into two, a sum and a carry; a carry-propagate adder (cell CLA24 here) adds these two into one. The
two numbers together, a **pair**, are one double line.

### Commands

```
vy tools/struct_sfg.py dsp/fltr/fltr5b.yml                   # math view
vy tools/struct_sfg.py dsp/fltr/fltr5b.yml --view hardware   # hardware view
vy tools/struct_sfg.py dsp/cmplx/km_coeff_gen6.yml --view block   # block view: any circuit, its cells as boxes
vy tools/struct_sfg.py --all                                 # block view of every circuit, in out/blocks/, checked and rated
vy tools/sfg_cells_check.py                                  # what is assumed about multipliers and coefficient tables
vy lib/sfg_rate.py dsp/fltr/fltr5b_sfg_math.yaml             # rating of a figure, 0 to 10; --cases tests the rules
vy tools/struct_sfg.py dsp/fltr/fltr5b.yml --doc             # both views, and the document of the circuit
vy tools/sfg_edit.py dsp/fltr/fltr5b_sfg_math.yaml           # change its appearance with the mouse
vy tools/sfg_draw.py dsp/fltr/fltr5b_sfg_math.yaml --check   # draw the figure file as it is, and check it
vy tools/sfg_view.py dsp/fltr/fltr5b.yml                     # all views in the browser, a click marks a signal, a double-click opens a cell (docs/sfg_view.md)
vy tools/sfg_edit_check.py dsp/fltr/fltr5b_sfg_math.yaml     # test of the editing operations: 1500 random changes
```

`struct_sfg.py` writes the figure file beside the netlist (`fltr5b_sfg_math.yaml`, `fltr5b_sfg_hw.yaml`), the PDF, SVG and PNG in
`out/figures/`, and a PNG for documents in `docs/figures/`. It prints the equations, the measures and the check, and ends with an error if
the check finds a difference. The netlist itself is only read.

### The document of a circuit

`--doc` makes both views and writes `docs/figures/<name>_sfg.md`; example: `docs/figures/fltr5b_sfg.md`. It holds both figures, the
equations (with the gains' names, and as shifts), and tables of the registers, gains, adders, inputs, outputs, cells and the check's result.
A plot job `<netlist>_fft.yaml` beside the netlist (`tools/plot_fft.py`, format in `docs/sim_struct.md` section 6) adds the frequency response and a
table of its gains (designer, 2026-12-26); it must simulate this same netlist, or the program stops. Its `png:` is in `docs/figures/` and starts with `net_`, e.g. `docs/figures/net_fltr5b_fft.png`.
Saved edits and names are used and kept, as in every run. If a figure differs from the simulation, no document is written.
An oscillator's plot job is `<netlist>_spectrum.yaml` (`freq:` in place of a pulse). A view that cannot be drawn is left out and the document says why
(`NotDrawable` in `lib/sfg_graph.py`), so every netlist gets a document (designer, 2026-12-26). The sections and their order: `sections:` in `tools/struct_sfg.yaml`.
A cell that has a figure of its own, `<cell>_sfg_cell.yaml` beside its netlist (placed by hand, section 2, with `netlist:` and a text
`about:`), gets a section with that figure, checked too. Example: `dsp/cmplx/cmplx_regf_sfg_cell.yaml`; there `tables: [RC]` makes an
input the coefficient whose table is RC.
Never edit the document: its words and tables are in `tools/struct_sfg.yaml` (`doc:`), filled in by `lib/sfg_doc.py`. After a change with
the mouse only the pictures change, and the editor writes those; after a change of the netlist or of a gain's name, run `--doc` again.

FLTR5B, 2026-12-25: the equations were read back from the written document and compared with the netlist's simulation: 0 differences
(6 sums, 6 registers, 12 adders, 2000 periods, random inputs); one sign changed on purpose was found.

### The figure file

| Part | Holds | Written by |
|---|---|---|
| `netlist` | the netlist it was made from | the generator |
| `coeffs`, `figure` | gains; elements, wires and their positions (section 2) | the generator, new at each run |
| `names` | which gains have which name: `XI5: k7` names the gains into the sum XI5 | the designer; kept. A new figure numbers them in order, a new hardware figure takes the math figure's |
| `edits` | positions that replace the generated ones: `nodes`, `wires` (their bends), `labels`, in grid steps | the editor; kept |

A sum whose wires have different shifts has one name for each wire, `IN -> XI0`. An edit or name of something that is no longer in the
figure is reported and kept, not used.

### How the netlist becomes a figure

1. **Read** (`lib/sfg_graph.py`): each input bit is followed back through buffers. A word whose sign bit is repeated above a slice is a
   shift right, the gain 2⁻ˢ. Registers, carry-save and carry-propagate adders become elements.
2. **Math view**: a pair counts as one value, SUM + CRY, so a carry-propagate adder that only resolves a pair disappears into its sum.
3. **Place** (`lib/sfg_place.py`): elements in signal order with little feedback, columns equally spaced; wires in tracks, the shortest
   nearest to the elements.
4. **Draw** (`tools/sfg_draw.py`), **measure**, **check**.

Left out: clock, INIT, buffers, constant zeros. Outputs other than the last element's are shown by their register's name, without an
arrow (FLTR5B: X0 to X4).

**Complex circuits** (example: CMPLX_FLTR_CORE5, `dsp/cmplx/cmplx_fltr_core5.yml`, document `docs/figures/cmplx_fltr_core5_sfg.md`): each
complex signal is one very bold line. Cells with a netlist of their own are looked into. The complex multiplier KM_CMPLX_MULT4
(`PRODUCTS` in `lib/sfg_graph.py`) says which signals are real and which imaginary; from there both halves are followed back pin by pin and
must be alike, or the program stops. The multiplier is drawn as a "×" with its own input c + jd, before its register.

**Circuits with real multipliers** (example: LDI_RSNTR4, document `docs/figures/ldi_rsntr4_sfg.md`): KM_CS_MULT3 or KM_CS_MULT4 with its coefficient table is one "×" with the input
k or c. How the values are counted, checked and placed, and how rounding, inputs without a sign and split pairs are drawn: `docs/struct_sfg.md` section 4b. Before a new multiplier
or table cell is added there, its error limit is derived from its netlist and tested in `tools/sfg_cells_check.py`.

What it cannot draw yet stops with a message, never with a guess: gates and multiplexers, other multipliers, a coefficient that changes while the circuit runs (KM_COEFF_GEN7),
complex circuits without a multiplier, inverted register outputs that do not go into a multiplier, more than one element's bits in one word, more than three wires into a sum.
A figure that does not fit into one row (or, hardware view, into groups of one CSA, one CPA and one register) is placed in columns.

Figure files of netlists outside CarrySave (SimLib is only read) are in `dsp/outside/`.

### The block view

(Designer, 2026-12-26; plan `~/.claude/plans/draw-every-struct-cell.md` section 7. How it works: `docs/struct_sfg.md` section 4a.) One level deep; for logic it is the
drawing, for circuits without a hardware view it stands in their document.

- Look (designer, 2026-12-26): cell names 9 pt, all other text 8 pt, small input circles (`cells:` in `tools/sfg_style.yaml`). **No wire longer than necessary**: an input stands beside the first box it feeds,
  an output beside the box it comes from, not at the edge of the figure. No needless steps in wires; names in place of wires only where a wire passes three or more columns of boxes, and only in drawings of more than 20 boxes.
- The check reads every connection back from the figure's texts and wires; 0 differences, and no wires of two signals touching.
- The drawing must be the same at every run: no loop over a Python `set` of names may decide a position (2026-12-26: five circuits changed from run to run).
- 2026-12-26: 85 of 85 circuits with 0 differences (118126 bits). Wrong wires and wrong bit texts put in on purpose, one at a time, were all
  found: KM_LRG20 2, KM_QUADROT 9, KM_COEFF_GEN6 12, LDI_RSNTR4 52, CORDIC_ANGLE 101, KM_COEFF_MUX4 156.

### The viewer

`docs/sfg_view.md`. After a change to `tools/sfg_view.py`, `tools/sfg_view.html`, `lib/sfg_signals.py` or a text of the block view: `vy tools/sfg_view_check.py` (Chrome and
Firefox, about 30 seconds) and `vy tools/sfg_view_check.py --all` must report 0 wrong. A new or changed model in `lib/arch_netlist.py` needs its formula in `lib/cell_function.yaml`; `vy lib/cell_function.py`
compares them.

### The rating

(Designer, 2026-12-26.) `lib/sfg_rate.py` gives a figure 0 to 10 for spacing, crowding, wire length and labels; rules and limits in `lib/sfg_rate.yaml`, explained in
`docs/sfg_rate.md`. It grows with the designer's remarks: whenever something looks wrong and the rating does not say so, follow
`docs/sfg_rate.md` section 3 (a rule or limit, the bad figure kept as a case, `--cases` must pass, then the placing).

### Rules of the drawing

- **Nothing enters an element from the right** (designer, 2026-12-25): inputs come from the left, above or below, outputs leave to the
  right or down, and feedback loops round.
- Math view: added signals loop above, subtracted ones below.
- Hardware view: the register stands below its CPA; the previous register enters the CSA from the left, its register's own feedback from
  below, everything else from above. (`layout: row` in `tools/struct_sfg.yaml` puts all elements in one row instead: wider, more crossings.)
- Each gain shows name and value, k₇ = 2⁻³ (designer, 2026-12-25); where the wire is short, on two lines.
- Measured at every run and shown in the editor (approved 2026-12-25): no overlaps; no label on a wire; parallel wires at least 2 grid steps
  apart; equal gaps between columns and between rows. The branch point and the turn of a pair may stand between two columns.
- Spacing: `tools/struct_sfg.yaml`. Sizes, line widths, fonts: `tools/sfg_style.yaml`.

### The check

The figure is evaluated as it is drawn, in integers, with arithmetic shifts, and compared with the simulation of the netlist
(`Struct.run_cycles`): random inputs, every element that names a net, 2000 clock periods. It must report 0 differences. It uses nothing of
the program that made the figure, so an error there is found too, and an edit cannot hide one.

A product cannot be equal bit for bit, because the multiplier truncates inside. It is evaluated exactly, for random coefficients c and d, and
its register may differ from the value rounded down by 1; after that the figure goes on with the netlist's value, so that this 1 is not
counted again. The largest difference is printed. Everything else must be equal.

### The editor

It needs PyQt6 and pycairo in one Python: `vy` on g23. It changes positions only, never connections. Red circles mark places that break a
rule; they are not in the PDF. A changed program is seen only after the editor is started again.

Every mouse action and key, and what may be changed by hand in the figure file: `docs/struct_sfg.md`, "How to change a figure" (only there; when
an action changes, change it there).

Its operations are in `lib/sfg_edits.py`, without a window, so that they can be tested; words and keys in `tools/sfg_edit.yaml`.

## 2b. Working on a figure in rounds (skill `/sfg`)

(Designer, 2026-12-25: worked out on FLTR5B.) The skill `/home/martin/.claude/skills/sfg/SKILL.md` starts it: `/sfg fltr5b hardware`.

1. **Generate** the view from the netlist (section 2a). The check must report 0 differences before anything else is looked at.
2. **Look at the PNG**, not only at the measures and the rating: labels, minus signs, arrows, even spacing.
3. **The designer edits** with the mouse and saves, or says what is wrong (a screenshot: the newest file in `~/tmp`). What the rating missed becomes a rule or a
   limit there ("The rating" above).
4. **After a save, read `edits:`** and sort each change:
   - a change that belongs to this figure only stays in `edits:`;
   - one that should always be so, or that is made again and again, becomes a placement rule in `lib/sfg_place.py` or a setting in
     `tools/struct_sfg.yaml` or `tools/sfg_style.yaml`; the edits it replaces are taken out after asking.
5. **Generate again**: edits kept, 0 differences, no broken rule, or the designer accepts it.
6. Repeat from 2 until the designer accepts the figure. For a filter or an oscillator, write its plot job (`<netlist>_fft.yaml`, `<netlist>_spectrum.yaml`) if it has none. Then write the document (`--doc`), commit it with the figure file, the plot and the PDF, and add its row to section 4.

Where something proves difficult (a rule still broken after the second repair, or a crowded figure): stop adjusting, draw at least two
alternatives, compare them by the measures and by eye, keep the best, and record all of them with their numbers in the plan.

- The designer's saved edits are never overwritten or removed without asking. Look at `git status` before generating.
- Try things on a copy of the figure file in the scratchpad (with another `out:`), not on the designer's file.
- After a change to `tools/sfg_draw.py` or `tools/sfg_style.yaml`: draw every other figure again; their PDFs must not change unless
  that was the purpose. After a change to `lib/sfg_edits.py` or `tools/sfg_edit.py`: `tools/sfg_edit_check.py` with several seeds,
  and the changed mouse action played off screen (`QT_QPA_PLATFORM=offscreen`, PyQt6's `QTest`), starting on empty paper where it should.
- A running editor does not see changed programs: ask the designer to save, close and start it again.

## 3. Commands

```
vy tools/sfg_draw.py dsp/filter_3e.yml                       # out/figures/filter_3e_sfg.pdf, .svg, .png
vy tools/sfg_draw.py dsp/filter_3e.yml --check               # same filter as `operations` (required)
vy tools/sfg_draw.py dsp/filter_3e.yml --compare /home/Dropbox/doc/Papers/IEEE/CMPLX_MLTPLY/Figs/Filter_3E.odg
```

- `--check`: sympy solves the figure (adder = signed sum of its inputs, gain = k·x, delay = z⁻¹·x) and the YAML's
  `operations` (register = z⁻¹·d, coef = k·x, csa / cpa = sums) for every node with a `net`, as transfer functions
  from the input with the coefficients as symbols; must report 0 differences.
- `--compare ODG [--tol 0.125]`: matches every element of the hand drawing (adders, delays, dots, input, arrow tips,
  "−" signs, texts, values block, and every point of every wire) with ours; reports the largest distance per kind,
  which must be at most the tolerance (one grid step, 0.125 cm). With the drawing's PDF beside it, also writes
  `<out>_overlay.png` (the hand PDF in black, ours over it in red).
- `tools/overlay_boxes.py`: a diagnostic that re-renders a figure's components with light bounding-box outlines (a
  gain label's ink box from `Pen.rich`, a delay's box at the `sfg_style.yaml` delay size), to check a label's
  clearance against the boxes it must not touch (used for the FLTR5B figure, `out/fltr5b_boxes.png`).
- The paper's copy: the designer copies `out/figures/<name>.pdf`; the tool writes nothing outside the repo.
- Only the PDFs of `out/figures/` are in git (`.gitignore`: `out/figures/*`, `!out/figures/*.pdf`, designer
  2026-12-18): commit a figure's PDF with its YAML, and devsync carries it between g22 and g23. The .svg and .png
  are not carried (devsync leaves ignored files alone); draw them again from the YAML (a few seconds each), e.g.
  `for f in cordic_stage1_sfg cordic_half_sfg cordic_stage2_sfg cordic_half2_sfg; do vy tools/sfg_draw.py dsp/cordic/$f.yml; done`.

## 4. Results

| Figure | --check | --compare (largest distance) |
|---|---|---|
| Filter_3E, `dsp/filter_3e.yml`, 2026-12-06 | 0 differences (D1-D4 = R1-R4, Out = OUT) | all within 0.125 cm: shapes ≤ 0.045, wires 0.025, texts 0.111 (k2) |
| Cordic stage 1 as blocks (decoder, two halves), `dsp/cordic/cordic_stage1_sfg.yml`, 2026-12-18 | 0 differences (X1, Y1 against `operations`, in each of the 26 generated rows of `decode`, d = −6..6, REV = 0, 1) | no hand drawing |
| FLTR5B from its netlist, math view, `dsp/fltr/fltr5b_sfg_math.yaml`, 2026-12-25 | 0 differences (14 elements x 2000 periods against the simulation); each of its 28 single sign or gain errors is found | no .odg; 3 crossings, as the hand-placed `dsp/fltr/fltr5b.yml` (which also has 0 differences, 8 elements) |
| FLTR5B from its netlist, hardware view, `dsp/fltr/fltr5b_sfg_hw.yaml`, 2026-12-25 | 0 differences (20 elements x 2000 periods against the simulation, the pairs as SUM + CRY); each single sign or gain error is found | no hand drawing; 2 crossings, 37.05 x 8.51 cm (all in one row: 4 crossings, 51.05 x 7.10 cm) |
| CMPLX_FLTR_CORE5 from its netlist, math view, `dsp/cmplx/cmplx_fltr_core5_sfg_math.yaml`, 2026-12-25 | 0 differences (14 elements x 2000 periods), products within 1; each of 34 single errors (sign, gain, c and d exchanged) is found | no hand drawing; 3 crossings, 42.48 x 7.66 cm |
| CMPLX_FLTR_CORE5 from its netlist, hardware view, `dsp/cmplx/cmplx_fltr_core5_sfg_hw.yaml`, 2026-12-25 | 0 differences (20 elements x 2000 periods), products within 1; each of 34 single errors is found | no hand drawing; 2 crossings, 46.96 x 10.10 cm as generated, 45.97 x 10.10 cm with the designer's edits; accepted by the designer |
| LDI_RSNTR4 from its netlist, math and hardware view, `dsp/ported/tst_ldi_rsntr4/ldi_rsntr4_sfg_math.yaml`, `ldi_rsntr4_sfg_hw.yaml` beside it, 2026-12-26 | 0 differences (12 and 17 elements x 1856 periods), products within 1; each of 118 single errors (sign, gain, coefficient, its scale) is found | no hand drawing; 4 and 3 crossings, 20.22 x 7.91 and 25.72 x 7.41 cm; not yet seen by the designer |
| LDI_RSNTR1 from its netlist, both views, `dsp/outside/ldi_rsntr1_sfg_math.yaml`, `dsp/outside/ldi_rsntr1_sfg_hw.yaml`, 2026-12-26 | 0 differences (6 and 10 elements x 1856 periods), products within 1; every single error is found | no hand drawing; 1 and 1 crossings; not yet seen by the designer |
| LDI_RSNTR2 from its netlist, both views, `dsp/outside/ldi_rsntr2_sfg_math.yaml`, `dsp/outside/ldi_rsntr2_sfg_hw.yaml`, 2026-12-26 | 0 differences (12 and 17 elements x 1856 periods), products within 1; every single error is found | no hand drawing; 4 and 3 crossings; not yet seen by the designer |
| LDI_RSNTR3 from its netlist, both views, `dsp/outside/ldi_rsntr3_sfg_math.yaml`, `dsp/outside/ldi_rsntr3_sfg_hw.yaml`, 2026-12-26 | 0 differences (12 and 17 elements x 1856 periods), products within 1; every single error is found | no hand drawing; 4 and 3 crossings; not yet seen by the designer |
| FILTER_3F from its netlist, both views, `dsp/outside/filter_3f_sfg_math.yaml`, `dsp/outside/filter_3f_sfg_hw.yaml`, 2026-12-26 | 0 differences (10 and 25 elements x 1856 periods), products within 1; every single error is found | no hand drawing; 12 and 13 crossings; not yet seen by the designer |
| CMPLX_RSNTR1 from its netlist, both views, `dsp/cmplx/cmplx_rsntr1_sfg_math.yaml`, `dsp/cmplx/cmplx_rsntr1_sfg_hw.yaml`, 2026-12-26 | 0 differences (2 and 2 elements x 1856 periods), products within 1; every single error is found | no hand drawing; 0 and 0 crossings; not yet seen by the designer |
| CMPLX_FLTR3 from its netlist, both views, `dsp/cmplx/cmplx_fltr3_sfg_math.yaml`, `dsp/cmplx/cmplx_fltr3_sfg_hw.yaml`, 2026-12-26 | 0 differences (6 and 6 elements x 1728 periods), products within 1; every single error is found | no hand drawing; 3 and 2 crossings; not yet seen by the designer |
| CMPLX_FLTR3D from its netlist, both views, `dsp/cmplx/cmplx_fltr3d_sfg_math.yaml`, `dsp/cmplx/cmplx_fltr3d_sfg_hw.yaml`, 2026-12-26 | 0 differences (10 and 14 elements x 2000 periods), products within 1; every single error is found | no hand drawing; 3 and 2 crossings; not yet seen by the designer |
| CMPLX_FLTR3E from its netlist, both views, `dsp/cmplx/cmplx_fltr3e_sfg_math.yaml`, `dsp/cmplx/cmplx_fltr3e_sfg_hw.yaml`, 2026-12-26 | 0 differences (6 and 6 elements x 1952 periods), products within 1; every single error is found | no hand drawing; 3 and 2 crossings; not yet seen by the designer |
| CMPLX_FLTR3F from its netlist, both views, `dsp/cmplx/cmplx_fltr3f_sfg_math.yaml`, `dsp/cmplx/cmplx_fltr3f_sfg_hw.yaml`, 2026-12-26 | 0 differences (6 and 6 elements x 1952 periods), products within 1; every single error is found | no hand drawing; 3 and 2 crossings; not yet seen by the designer |
| CMPLX_FLTR3_COREF from its netlist, both views, `dsp/cmplx/cmplx_fltr3_coref_sfg_math.yaml`, `dsp/cmplx/cmplx_fltr3_coref_sfg_hw.yaml`, 2026-12-26 | 0 differences (10 and 14 elements x 2000 periods), products within 1; every single error is found | no hand drawing; 3 and 2 crossings; not yet seen by the designer |
| CMPLX_FLTR_CORE3 from its netlist, both views, `dsp/cmplx/cmplx_fltr_core3_sfg_math.yaml`, `dsp/cmplx/cmplx_fltr_core3_sfg_hw.yaml`, 2026-12-26 | 0 differences (10 and 14 elements x 2000 periods), products within 1; every single error is found | no hand drawing; 3 and 2 crossings; not yet seen by the designer |
| CMPLX_FLTR5 from its netlist, both views, `dsp/cmplx/cmplx_fltr5_sfg_math.yaml`, `dsp/cmplx/cmplx_fltr5_sfg_hw.yaml`, 2026-12-26 | 0 differences (8 and 8 elements x 1728 periods), products within 1; every single error is found | no hand drawing; 3 and 2 crossings; not yet seen by the designer |
| CMPLX_FLTR5B from its netlist, both views, `dsp/cmplx/cmplx_fltr5b_sfg_math.yaml`, `dsp/cmplx/cmplx_fltr5b_sfg_hw.yaml`, 2026-12-26 | 0 differences (8 and 8 elements x 1728 periods), products within 1; every single error is found | no hand drawing; 3 and 2 crossings; not yet seen by the designer |
| CMPLX_FLTR5R from its netlist, both views, `dsp/cmplx/cmplx_fltr5r_sfg_math.yaml`, `dsp/cmplx/cmplx_fltr5r_sfg_hw.yaml`, 2026-12-26 | 0 differences (8 and 8 elements x 1728 periods), products within 1; every single error is found | no hand drawing; 3 and 2 crossings; not yet seen by the designer |
| CMPLX_FLTR_CORE5B from its netlist, both views, `dsp/cmplx/cmplx_fltr_core5b_sfg_math.yaml`, `dsp/cmplx/cmplx_fltr_core5b_sfg_hw.yaml`, 2026-12-26 | 0 differences (14 and 20 elements x 2000 periods), products within 1; every single error is found | no hand drawing; 3 and 2 crossings; not yet seen by the designer |
| CMPLX_FLTR_CORE5R from its netlist, both views, `dsp/cmplx/cmplx_fltr_core5r_sfg_math.yaml`, `dsp/cmplx/cmplx_fltr_core5r_sfg_hw.yaml`, 2026-12-26 | 0 differences (14 and 20 elements x 2000 periods), products within 1; every single error is found | no hand drawing; 3 and 2 crossings; not yet seen by the designer |
| CMPLX_FLTR_CORE3F from its netlist, both views, `dsp/cmplx/cmplx_fltr_core3f_sfg_math.yaml`, `dsp/cmplx/cmplx_fltr_core3f_sfg_hw.yaml`, 2026-12-26 | 0 differences (10 and 14 elements x 2000 periods), products within 1 | no hand drawing; 3 and 2 crossings; not yet seen by the designer |
| CMPLX_FLTR3E2 from its netlist, both views, `dsp/cmplx/cmplx_fltr3e2_sfg_math.yaml`, `dsp/cmplx/cmplx_fltr3e2_sfg_hw.yaml`, 2026-12-26 | 0 differences (6 and 6 elements x 1952 periods), products within 1 | no hand drawing; 3 and 2 crossings; not yet seen by the designer |
| CMPLX_FLTR3F2 from its netlist, both views, `dsp/cmplx/cmplx_fltr3f2_sfg_math.yaml`, `dsp/cmplx/cmplx_fltr3f2_sfg_hw.yaml`, 2026-12-26 | 0 differences (6 and 6 elements x 1952 periods), products within 1 | no hand drawing; 3 and 2 crossings; not yet seen by the designer |
| CMPLX_RSNTR2, block view only (its coefficient is dithered, KM_COEFF_GEN7), `dsp/cmplx/cmplx_rsntr2_sfg_block.yaml`, 2026-12-26 | 0 differences | no hand drawing |
| Its cells CMPLX_REGF, CX_CSA2M2, CX_CSADD2, `dsp/cmplx/cmplx_regf_sfg_cell.yaml`, `dsp/cmplx/cx_csa2m2_sfg_cell.yaml`, `dsp/cmplx/cx_csadd2_sfg_cell.yaml`, 2026-12-25 | 0 differences (6, 14, 14 elements x 2000 periods), products within 1; each of 8, 6, 6 single errors is found | no hand drawing |
| One half of Cordic stage 1 (CORDIC_ROT1, math form; a, b, sq1-sq3 as control inputs into "×" since 2026-12-18 afternoon), `dsp/cordic/cordic_half_sfg.yml`, 2026-12-18 | 0 differences (S against `operations` and `function`, 26 rows: d = −6..6, REV = 0, 1); with sq1 = 0 at |d| = 5, 1 DIFFERENT | no hand drawing |
| Decoder of Cordic stage 1 (table: a, b, sq1-sq3 for each \|d\|), `dsp/cordic/cordic_stage1_decoder.yml`, 2026-12-18 | generated from the decode of `cordic_stage1_sfg.yml` (proved by its --check); rows also traced by hand against the select-line gates of `dsp/cordic/cordic_angle.yml` (SA1, SA2, SA4, SB1, SB2, S1, S4, S16, NBX) | no hand drawing |
| One eighth to the whole turn (swap, stages 1-2 as one rotation, negations; the eighth's logic as a block), `dsp/cordic/cordic_eighths_sfg.yml`, 2026-12-18 | 0 differences (X, Y against `operations`, the model's formulas from `models/cordic/radix16_model.py` lines 135-147, in all 8 eighths) | no hand drawing |
| The 8 eighths (table: swap, REV, INVX, INVY, X and Y in cos φ, sin φ), `dsp/cordic/cordic_eighths.yml`, 2026-12-18 | 0 differences: the hardware's path in real numbers (slice sl read backwards in odd eighths, table point at its centre, swap, rotation by the fine angle reversed when REV = 1, negations) gives cos A, sin A within 1e-9 at 16 angles in each eighth (128 rows); with REV = 0 or swap = s0, 128 DIFFERENT | no hand drawing |
| Cordic stage 2 as blocks (recoder, two halves; with g, CORDIC_R16B), `dsp/cordic/cordic_stage2_sfg.yml`, 2026-12-18 | 0 differences (X2, Y2 against `operations`, 32768 generated rows: r = −8192..8191, REV = 0, 1) | no hand drawing |
| One half of Cordic stage 2 (CORDIC_ROT2, math form, rounding left out; e0-e6, g and (−1)^inv as control inputs into "×" since 2026-12-18 afternoon; with CORDIC4's gain row g, CORDIC_ROT2B), `dsp/cordic/cordic_half2_sfg.yml`, 2026-12-18 | 0 differences (S against `operations` and `function`, 65536 rows: r = −8192..8191, REV = 0, 1, inv = 0, 1); with e3's −2·r7 written −r7, 1 DIFFERENT | no hand drawing |
| Gain select of Cordic stage 2 in CORDIC4 (table: g = 0, 4, 8, 16 by a = \|r\| >> 8), `dsp/cordic/cordic_stage2_gain.yml`, 2026-12-18 | 0 differences: the gate formula of g (GS[2:0] of `dsp/cordic/cordic_recodeb.yml`) equals the model's list (`models/cordic/radix16b_model.yaml` gain) and leaves 0.02-7.02 units, for a = 0..17 | no hand drawing |
| Recoder of Cordic stage 2 (table: e_i, ONE, TWO, NEGX for each bit pattern r_{2i+1}, r_{2i}, r_{2i−1}), `dsp/cordic/cordic_stage2_recoder.yml`, 2026-12-18 | 0 differences: the gate formulas of `dsp/cordic/cordic_recode.yml` (transcribed by hand into `define`) give −e_i = (ONE + 2·TWO)·(1 − 2·NEGX) and never ONE and TWO together, in all 16 rows (8 patterns × REV) | no hand drawing |

The hand drawing writes "K4 = 1/4"; the generated block writes "k4" like the others.

## 5. The tool

`tools/sfg_draw.py` (pycairo; also the designer's worked example of it, see its docstring): `Pen` holds one function
per element (`adder`, `mult`, `box` for CSA and CPA, `delay`, `wire`, `pair`, `dot`, `terminal`, `minus`, `rich` for text with sub/superscripts measured
by `text_extents`); `table()` draws a `figure.table`; `draw()` places them; `render()` replays `draw()` on a RecordingSurface (for the bounding box),
then on PDF, SVG and PNG surfaces. New element types (e.g. a multiplier "×", complex signals) are added as `Pen`
functions, with their sizes in `tools/sfg_style.yaml`, when the first figure needs them.
