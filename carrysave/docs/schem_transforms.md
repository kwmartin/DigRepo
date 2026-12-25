# schem_transforms — a formal language of rules and transforms for xschem schematics

Status (updated 2026-12-19, end of session): Phase 1 of the plan (section 2), the rule inventory (section 3, now 88
entries in `docs/schem_rules_inventory.yaml`), the parser (section 5, `lib/xsch_parser.py`), the derived items and design rule check
(`lib/xsch_items.py`, `docs/xsch_items.md`; required by `docs/procedures/xschem_drawing.md` item 13v) and a first rating
(`lib/xsch_rate.py`, `docs/xsch_rate.md`: 18 rules, a score 0-1 per rule and a rating 0-10 per file) are built and committed.
Sections 4, 6, 8 and 9 are still outlines. Units: 1g = one xschem grid unit, as in `docs/procedures/xschem_drawing.md`.

**Next steps, in order** (to continue in a later session):

1. Validate the rating (section 9), first on two schematics Claude chooses (designer 2026-12-19: move forward now, iterate and fine-tune
   the rating later, e.g. with a ranking of about 10 schematics and rank correlation). Schematic 1, `km_lib/sch/MTCH4.sch` (inputs not
   connected, gate X5 with A2 on both inputs): rated 8.1, too high; the designer: a fault weighs much more than its fraction of items, so
   each fault now costs 1 point (`fault_penalty` in `lib/xsch_rate.yaml`; MTCH4 6.1, 6.4 after the next change). Schematic 2,
   `km_lib/sch/CNTR8G.sch` (no faults; port column left of the title, failing `title-top-left` and `aspect-ratio`): the designer: that
   should cost 1.2 points, not 1.5, so the layout weight is now 1.5 (CNTR8G 8.8). Weights: fault 3, symbol 2 (proposed), layout 1.5,
   warning 1 (proposed); aspect curve ends 0.9, 3.0 (proposed).
2. The designer decides whether a low rating only reports or also blocks a commit (now: only reports).
3. Measure the rules not yet rated (`docs/xsch_rate.md` section 3, "Not measured yet"): text widths (`box-width`, `symname-place`,
   `no-label-collisions`), cell classes (`drivers-never-right-bottom`, `peripherals-under-ports`), groups and the item 15.8 score
   (SimLib `tools/place.py` `score15()`), the netlist (`netlists-at-all`).
4. Faults left in km_lib for the designer (`vy lib/xsch_items.py`, report `out/xsch_items/report.yaml`): 518 ports reaching no instance
   pin in 94 schematics; 256 wrong net counts in `km_lib/sch/KM_ROMPPLN_8X20.sch` (labels O*_[11:0] on pins OUT*_[19:0]); 968 loose wire
   ends in 60 schematics; 24 floating labels and ports; 7 duplicate instance or port names; 19 wire groups with two net names to judge.
5. Then the rule tree (purpose 2) and the transforms (purpose 3, section 8).
6. Started 2026-12-19 (designer: when rating, find simple changes that improve it significantly and make them): `vy lib/xsch_rate.py
   --improve [--apply]`, two changes so far (`move-title`, `fix-stubs`; `docs/xsch_rate.md` 5a), the first transforms of purpose 3.
   12 km_lib schematics can be improved by more than 10 %, all by the title move; applied 2026-12-19 (std28_lib 8e0e2d63).
7. The work list (designer 2026-12-19): `vy lib/xsch_rate.py --worklist` writes `docs/schematic_worklist.md`, (a) schematics with a
   fault, (b) those rated low with any automatic change; look at it every so often. First run: 195 with faults, 200 rated low; 163
   km_tb_lib benches could be raised by the title move; 160 applied 2026-12-19 (std28_lib 993174f7).
8. The do_not_check list (designer 2026-12-20): pairs being developed are not checked (`lib/do_not_check.yaml`, `lib/xsch_skip.py`,
   `docs/xsch_skip.md`): on by itself while uncommitted in std28_lib, off when a check is asked for; the window
   `vy tools/do_not_check_ui.py` (fuzzy search, tick boxes) moves pairs on and off. On it 2026-12-20: KM_ROMPPLN_8X20, KM_ROM_DCDR20
   (being developed), TST_STR (designer).
9. Every coordinate positive (designer 2026-12-20): rule `positive-coordinates`; the title move shifts the whole drawing so the
   title is at (190, 70); applied to 268 schematics (std28_lib 1f3e6590), netlists identical; 48 with faults remain.

## 1. Purpose and prior art

**Goal.** Every rule for xschem schematics (.sch) and symbols (.sym), now written as prose items in
`docs/procedures/xschem_drawing.md`, becomes an entry in a YAML file. The entry says which items of a file
it reads, which schematic types it applies to, how conformance is measured, and which operation repairs a
violation. Three uses, in order of priority (designer, 2026-12-19):

1. **Rating** (highest priority): analyse a .sch or .sym file and score how well it conforms to each rule,
   so the schematics that need improving can be found and ranked.
2. **A rule tree**: for one file, which rules select which items, and which items violate them.
3. **Transforms**: formal operations that modify schematics (move, align, compact labels, renumber
   pins, ...), each with preconditions and the rules it improves, replacing the ad-hoc passes of
   `tools/fix_in_place.py`.

**Parser decision** (designer, 2026-12-19): our own parser, written with PLY (Python Lex-Yacc, the
`ply` package: a lexer and an LALR parser generator in pure Python). It starts with the minimum items
needed to read simple xschem files and grows from there (section 5). `ply` 3.11 is installed in the shared
venv `/home/Dropbox/programming/Python/lib/venv312` (2026-12-19, `pip install ply`) and in the
`.venv` of a DigRepo clone (its `requirements.txt`). The third-party
`pyxschem` (PyPI, version 0.1.0) was considered and not chosen.

**Prior art** (searched 2026-12-19; no xschem rule checker was found):

| Work | What it gives this language |
|---|---|
| Schematron (rule-based validation of XML) and its Quick Fix extension | A rule = a *context* (selects the items) + an *assert* (must hold for each) + a message; a fix attached to the rule. The model for select / check / fix. |
| Semgrep (code checker with rules in YAML) | Rules in YAML with a match pattern, message, severity and `fix:` stay readable and maintainable. |
| ESLint, pylint (code linters) | Rule metadata (id, type, fixable, docs). pylint's rating: 10 − 10·(5·errors + warnings + refactors + conventions)/statements, a precedent for a score. |
| KiCad custom design rules (`.kicad_dru`) | A rule = a condition on design objects + a constraint; later rules take precedence. Its constraint grammar was never written down (KiCad developers' list): write ours down. |
| Graph-drawing readability metrics (Purchase; GD 2025; UBC "sprawlter") | Measurable layout quality: crossings, bends, aspect ratio, area, alignment; counts of bad events measure clutter more than readability. |
| AMSchem (2026 preprint, analog/mixed-signal schematics) | Scores generated schematics on routing and grouping, calibrated against 15 engineers' ratings: calibrate our scorer against the designer's ranking. |
| Graph rewriting / model transformation | A transform = match a pattern, check a precondition, rewrite, check an invariant (here: the netlist is unchanged). |

Sources: <https://xschem.sourceforge.io/stefan/xschem_man/developer_info.html> (file format, version 1.3),
<https://pypi.org/project/pyxschem/>, <https://docs.kicad.org/8.0/id/pcbnew/pcbnew_advanced.html>,
<https://archive.lists.launchpad.net/kicad-developers/msg45687.html>, <https://arxiv.org/pdf/2611.12333>,
<https://www.cs.ubc.ca/labs/imager/tr/2020/sprawlter/sprawlter-preprint.pdf>,
<https://drops.dagstuhl.de/storage/00lipics/lipics-vol357-gd2025/html/LIPIcs.GD.2025.30/LIPIcs.GD.2025.30.html>.

## 2. Phase 1: the plan for developing the plan

**Practice in the field.** Linter rule design (Schematron, Semgrep, ESLint: selector + assertion +
message + fix), design-rule decks (KiCad), graph-drawing readability metrics, and graph rewriting with
invariants. The YAML declares metadata, selectors and parameters; each check, metric and fix names a
Python function in a registry (as ESLint and KiCad do). No general expression language at first: one
grows later where the rules show repeated expressions.

**Already known.**
- The xschem file format (developer page above).
- An existing symbol reader, `parse_sym()` in `lib/arch_netlist.py` (line 179).
- The 19 rules of `tools/fix_in_place_rules.yaml` (19 = its number of `id:` entries), with fields `id`,
  `rule`, `status` (`enforced` / `review` / `todo`), `params`, `why`: the seed of the rule format.
- The items of `docs/procedures/xschem_drawing.md`, now sorted in `docs/schem_rules_inventory.yaml`
  (section 3).
- The placement score of item 15.8, `score15()` in SimLib `tools/place.py`: an existing metric.

**To find out first.**
- Every rule sorted as check, metric, judgment, ... (done for `xschem_drawing.md`, section 3).
- Rules that conflict (one found: the supply-label size, section 3).
- Rules the SimLib generators (`tools/dsp_schematic.py`, `tools/struct_schematic.py`) enforce only in
  code, and the layout numbers in SimLib `tools/dsp_schematic.yml`.
- The rules in `tools/fix_in_place_rules.yaml` that are not in `xschem_drawing.md`.

**Decisions for the designer.**
- The list of schematic types (section 6).
- The score formula and the weights (section 7).
- What counts as a violation of a subjective rule.
- Whether a low score only reports, or also blocks a commit.

**How the plan is checked.**
- The designer ranks a set of existing schematics by quality (about 10: a proposed number, not yet
  agreed); the scorer's ranking must agree, measured by rank correlation.
- Cells the designer considers good (the reference layouts of item 10, km_lib CMPLX_REG2 and
  CMPLX_REG2A) must score high.
- Every transform leaves the netlist identical (invariant `netlist-identical`).

## 3. The rule inventory

`docs/schem_rules_inventory.yaml` lists every rule and sub-rule of `docs/procedures/xschem_drawing.md`
(81 entries), each with its source item, a one-line paraphrase, its kind, the schematic types and file
items it reads, the extra data it needs, the existing tool and the matching `tools/fix_in_place_rules.yaml`
id. Its header defines the fields and kinds. Counts by kind (counted from that file):

| Kind | Count | Meaning |
|---|---|---|
| check | 28 | pass/fail per item, decidable by a program |
| metric | 12 | a number with a target: a graded score |
| invariant | 2 | holds before and after every transform |
| definition | 7 | defines a type, class or derived item |
| transform | 3 | an operation that changes a schematic |
| judgment | 3 | needs a person, or a metric not yet devised |
| process | 20 | how work is done; not a property of a file |
| superseded | 3 | replaced by a later item |
| out-of-scope | 3 | not about schematics |

**Findings.**
- 42 entries (28 checks + 12 metrics + 2 invariants) can be scored from files: these are the rating's
  first rules. By schematic type: cell 18, sym 11, bench 8, any 6, gen-cell 3, parents 2 (an entry can
  name more than one type).
- The 20 process entries cannot be scored on a file; they stay in the procedure document. Several become
  properties of transforms instead: dry run, diff before overwrite, new numbered cell as the default target.
- The 7 definitions are what the vocabulary (section 4) and the types (section 6) must provide: box
  symbol, block, class (driver / peripheral / instantiation), group, the semantics of k*NET.
- One conflict: the supply label's text size is "at most 0.15" in item 7 and "0.10" in item 9iii; 0.10
  meets both, so 9iii governs.
- Duplicates merged: box height (items 7, 9i), pin order (0iii, 9v, 9vi), port column (0iv, 10ii).
- Next to inventory: SimLib `tools/dsp_schematic.yml` (layout numbers) and the rules of
  `tools/fix_in_place_rules.yaml` not cited in the procedure.

## 4. Item vocabulary (outline)

Two layers:
- **Raw items**: the record types of an xschem file — `v` (version), `G`/`K`/`V`/`S`/`E` (global property
  blocks: general, symbol, Verilog, SPICE, tEDAx), `L` line, `B` box, `P` polygon, `A` arc, `T` text,
  `N` wire, `C` component instance; each with a layer, coordinates and a `{key=value ...}` property string.
  The full list is to be confirmed against the developer page when the lexer is written.
- **Derived items**: pin, port, label, net, bus, title, block, group, bbox (bounding box), computed from
  raw items and the instantiated symbols. Each gets a name and a type key.

**Started 2026-12-19: `lib/xsch_items.py`** (explained in `docs/xsch_items.md`). Built so far: each instance's kind (port, label,
title or instance, from its symbol's `type=`, symbols found on xschem's search path), its pins placed in the schematic (mirror, quarter
turns, shift), and the wires; plus two checks: every wire end meets a pin or another wire (`dangling`), and every pin meets a
wire or another pin (`floating`; a floating label or port is a fault, a floating instance pin is reported as open). km_lib (923 schematics): 62362 instances,
5 with a symbol not found, 2341 of 106860 wire ends loose, in 70 schematics (`docs/xsch_items.md` section 5). Next: nets (wires joined,
named by labels and ports), then blocks (an instance with its stub wires and labels).

## 5. The parser

**Started 2026-12-19: `lib/xsch_parser.py`** (settings `lib/xsch_parser.yaml`, explained line by line in
`docs/xsch_parser.md`). It reads every record the library uses: `v`, the global blocks `G K V S F E`, `N`, `C`, `T`, `B`, `L`,
`P` (a list of points) and `A`, with their property strings; each record's fields are named by its template in the YAML, which
also writes it back. On std28_lib (6010 files): 5446 read and written back byte for byte, 514 read with other spacing, 0 with text
lost or records changed, 49 not xschem files, 1 faulty file (`docs/xsch_parser.md` 5.2). Learned: a property string ends at the
first unescaped `}` (braces do not nest), and xschem skips junk after a record's last field (`docs/xsch_parser.md` 3.3).

Next: the derived items of section 4 (pins, labels, nets, blocks) from the records; embedded symbols `[ ]` only if one appears. The label grammar must expand bus ranges and k*NET
(inventory `k-net-semantics`). Check: parse every .sch and .sym in std28_lib and write it back
byte-identical.

## 6. Schematic types (outline)

Proposed: sym (box symbol), gen-cell, hand-cell, bench, parents. Decided by a classifying rule; each rule
names its types in `applies_to`.

## 7. Rule entry format and rating (outline)

First version built 2026-12-19: `lib/xsch_rate.py` (`docs/xsch_rate.md`), 18 rules scored as below; weights proposed until the
designer's ranking sets them (`docs/xsch_rate.md` section 5).

Entry fields: `id`, `source`, `applies_to`, `select`, `check` or `metric`, `weight`, `status`, `fix`,
`why`. Proposed rule score in [0, 1] = 1 − weighted violations / items selected; file score = weighted
mean, weights from the designer's order of importance. Item 15.8's score becomes one metric rule.

## 8. Transforms (outline)

Named operations with parameters, a precondition, the rules they improve, and the invariants checked after
them (netlist identical; no rule's score falls unless declared). Composable into sequences; dry run and
diff before installing.

## 9. Validation (outline)

The designer's ranking against the scorer's; reference layouts score high; round-trip parsing of the
whole library; netlist identity after every transform.
