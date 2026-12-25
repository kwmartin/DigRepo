# Signal-flow-graph figures from a block YAML (procedure sfg-figures)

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
per element (`adder`, `mult`, `delay`, `wire`, `dot`, `terminal`, `minus`, `rich` for text with sub/superscripts measured
by `text_extents`); `table()` draws a `figure.table`; `draw()` places them; `render()` replays `draw()` on a RecordingSurface (for the bounding box),
then on PDF, SVG and PNG surfaces. New element types (e.g. a multiplier "×", complex signals) are added as `Pen`
functions, with their sizes in `tools/sfg_style.yaml`, when the first figure needs them.
