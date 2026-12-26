# Future work required

Work known to be needed but not yet done. Each item says when and how it was found, and what "done" means. When an
item is done, mark it DONE with the date and commit, or delete it.

## 1. Scripts named in no document (found 2026-12-10; a third on 2026-12-11)

`vy tools/docs_check.py` (part 3, "scripts not named in the documentation") lists scripts that no document names:

- `lib/julia_struct.py`: runs `Struct` (`lib/arch_netlist.py`) in its Julia port, ArchStruct
  (`/home/Dropbox/programming/julia/TwosCmpltLib`), and checks it against Python net by net (commits `c338e95`, `19acb47`);
- `tools/tc_vectors_gen.py`: writes `tests/twoscmplt_vectors.yaml`, unit-test vectors whose expected results come
  from `lib/TwosCmpltLib.py`, run by `tests/test_twoscmplt_vectors.py` and by the Swift and Julia libraries' own
  runners (commit `4626479`);
- `tools/tc_arch_parity.py` (found 2026-12-11): runs CarrySave's `Struct` and the Rust archsim port
  (`/home/Dropbox/programming/Rust/TwosCmplt_Lib`, commit `f609de3`) on random vectors and reports the differences;
  its home is `docs/procedures/swift_sim.md`, the port-verification discipline, like `lib/julia_struct.py`.

**Done when:** each is described (command, inputs, outputs) in the document of its procedure
(`lib/julia_struct.py` in `docs/procedures/swift_sim.md`, whose check protocol it follows) or in
`docs/procedures/flow.md`. Note: since this file names them, `vy tools/docs_check.py` no longer lists them, so it
cannot show when this item is done.

## 2. TST_COEFF_GEN bench: unconnected nets (found 2026-11-27; not rechecked since)

The designer is editing this bench (SimLib `Testbenches/TST_COEFF_GEN`, schematic in std28_lib) by hand; ask before
touching it. Found on 2026-11-27:

- the recorder BS24 reads `OUT[23:0]`, which nothing drives (the multiplier MULT drives `O[23:0]`);
- output `CC` of instance X3 (KM_COEFF_GEN6) is not used;
- input `K[3:0]` is not used.

(The designer has since added a clock buffer, CKBFR, for CLKB.) **Done when:** the designer has finished the bench
and each of the three is connected or intentionally removed.

## 3. UPD outputs that nothing reads (found 2026-11-29; checked 2026-12-10)

KM_COEFF_GEN6 has an output UPD (added 2026-11-29). In two SimLib netlists it goes to a net that nothing reads:

- `dsp/cmplx/cmplx_fltr3.yml`: instances GENR and GENQ drive `UPD_R` and `UPD_Q`, read by nothing (the file's header
  says so: "No UPD pin on this cell");
- `dsp/tb/tst_coeff_mltply2.yml`: instance GEN drives `UPD`.

`dsp/cmplx/cmplx_rsntr1.yml` already uses it (CMPLX_RSNTR1's registers LR, LQ, KM_LRG20, load on UPD). **Done when:**
the designer has decided, for each netlist, whether UPD should be used as in CMPLX_RSNTR1 or left unread; ask first.

## 4. Improving existing schematics in place (designer, 2026-11-29; done 2026-12-15)

A process that improves an existing schematic in place, with a list of allowed safe changes: it exists —
`tools/fix_in_place.py` (CarrySave), documented in `docs/procedures/xschem_drawing.md` section 8 "Fixing a
cell in place" (item 12v), used since 2026-11-29 on km_lib KM_COEFF_MULT5 and with `--labels-only` since
2026-12-10 on km_tb_lib TST_CMPLX_FLTR3E. The list of allowed changes and the review rules are
`tools/fix_in_place_rules.yaml`. **Done when:** the designer asks for it and the process and its list of
safe changes are written into `docs/procedures/xschem_drawing.md` — met. The tool reads the rules file
(`classify-first`, added 2026-12-15, tags every block before the placement — driver, peripheral,
instantiation, the instantiations grouped by fuzzy comparison; the five layout rules, `array-by-class` first
(each classification re-formed into one uniform array), then `grid-aligned`, `left-column-snug`,
`drivers-never-bottom`, `no-empty-band`, are post-placement fixes, applied when `status: enforced` or with
`--try`); the sandbox loop that iterates them on copies of a cell is `tools/fix_sandbox.py` (section 8 of
the document). Left open: tune the layout rules' `params:` in the sandbox and decide which to enforce (they
ship as `todo`, not applied by default).

## 5. Julia TpJulia: extensions left open (found 2026-12-10)

The Julia timing/power tool (`docs/procedures/timing_power.md` §3.3; plan `~/.claude/plans/julia-tp-sim.md`) is built
and verified (0 differences at relative 1e-9 against Python and against Swift, on CSA16_A3, FILTER_3E and LDI_RSNTR4).
Left open, outside the plan's scope:

- the constrained-random A/B - random bus values per period, resampled so every gate's input state is defined in the
  gate tables, change times from a few bounded patterns: the designer accepted the benches' own TST vectors for the
  verification gate (2026-12-10), because TimedSim's tables define only characterized input states and a truly random
  vector aborts both simulators on an undefined state;
- speed: the Julia period loop is unoptimized - 4.4x-191x slower than Swift ArchTime on it (0.61 / 1.44 / 2.70 ms per
  period vs 3.2 / 56.8 / 616 us, g22 2026-12-10) and ~24.9x faster than Python's `TimedSim` loop;
- a `--julia` flag of `tools/tp_run.py`, if full Julia-written reports (`timing.yaml`, `power.yaml`, `registers.yaml`,
  `power_tree.html`) are ever wanted - today Julia writes `archtime_out.json`-format results and the compact summary
  only; the full reports stay Python's.

**Done when:** the designer asks for one of them, and it is done and checked (the A/B of §3.3, or the plan's step-6
verification, re-run on the three circuits).

## 6. Rust tpsim: extensions left open (found 2026-12-11)

The Rust timing/power engine (`docs/procedures/timing_power.md` §3.4; plan `~/.claude/plans/rust-tp-engine.md`,
DONE) is built and verified (0 differences at relative 1e-9 against Python on CSA16_A3 and LDI_RSNTR4; its in-process
F3 check against the crate's own archsim: 0). Left open, outside the plan's scope:

- a `--rust` flag of `tools/tp_run.py`, the same as the `--julia` one of section 5 - today the engine writes
  `archtime_out.json`-format results and the compact summary only; the full reports stay Python's;
- a tutorial section parallel to the Julia one (`docs/tutorials/timing_power_tutorial.yaml`, generated by
  `vy tools/tutorial_doc.py`), if a reader-facing Rust run is ever wanted;
- speed headroom: the release engine is ~2x Swift's ArchTime (7 us / 1.10 ms per period on CSA16_A3 / LDI_RSNTR4 vs
  3.2 / 616 us), where unoptimized Julia was 4.4x-191x slower than Swift; optimization is not needed for the
  engine's verification role - only worth it if faster runs are ever wanted.

**Done when:** the designer asks for one of them, and it is done and checked (`vy tools/tp_rs_check.py` on the
circuits re-run).

## 7. Julia ArchStruct: wrong packing of a field across a 64-bit word (found and FIXED 2026-12-14)

Symptom: `vy lib/julia_struct.py check` gave differences on the ported LDI_RSNTR4 (SimLib
`dsp/ported/tst_ldi_rsntr4/`) in `cycles` mode only (`ldi_rsntr4.yml` 616 differences in 200 periods).
Cause: in TwosCmpltLib `archsim/src/FastTypes.jl`, `scatterbits_seg!` (a parent's
nets packed into a sub-cell's input words) and `copysg_seg!` (a sub-cell's outputs copied into the parent's nets),
when a field of `len` bits starting at bit `sh` of a word runs into the next word (sh + len > 64), wrote its low
64 - sh bits at bits 0.. of the word, unshifted, instead of at bits sh..63 - overwriting the field below. Here the
multiplier input D = {CC__15[23:0], ..., CC__0[23:0]} (16 separate 24-bit nets) puts CC__2 at bits 71:48: its low
16 bits landed on CC__0. It was not seen before because the hand-written netlists pass such buses as one wide net
(64-bit chunks, aligned), and `steps` mode starts every period from reset, where the coefficients are 0. The
`state: True` sub-cells first suspected were only correlated. Found by comparing the fast path's packed input
words with the expected concatenation; fixed in both functions; the full check then gives 0 differences.

## 8. Cordic in schematics: where it stands and what is next (2026-12-15)

**Done 2026-12-16: the two-stage generator is drawn and agrees with `models/cordic/radix16_model.py`** (TST_CORDIC3 with CORDIC_R16 inside
CORDIC5; `docs/records/add_circuit_tst_cordic3_2026-12-16.md`). Open: SPICE check (optional), schematic placement (section 9).

**Done 2026-12-17: the 24-bit generator, version C (designer), is drawn, agrees with `models/cordic/radix16b_model.py` and is in the flow** (TST_CORDIC4,
cell CORDIC_24; `docs/records/add_circuit_tst_cordic4_2026-12-17.md`; plan `~/.claude/plans/cordic24-schematics.md`). Open: SPICE check (optional),
schematic placement (section 9).

The rest of this section is history; steps 1 to 5 belong to the butterfly version, which was not chosen.

Cells (std28_lib): bench km_tb_lib `TST_CORDIC3` = phase accumulator `ACCUM5` + `CORDIC5` (the table stage: sector and slice
from ACM, tables `LOOK_UP_X0`/`LOOK_UP_Y0`, swap multiplexers). All buses are 20 bits until 22 are needed (designer).
Reference: `models/cordic/butterfly_model.py` and
TwosCmplt `Examples/Cordic3/Cordic3.swift`. Check record: `docs/sch_review/CORDIC5/check.md`.
The table stage is drawn and checks clean (2026-12-15: `tools/cell_check.py` 0 findings, net check 0). Left to correct:

1. `TST_CORDIC3.sym`: the output pins X0_ and Y0_ (and their texts) are still `[21:0]`: make them `[19:0]`, as in the schematic.
2. Tidying, no effect on the netlist: some wires keep an old `[21:0]` in their own lab= (TST_CORDIC3, LOOK_UP_X0/Y0); `X1`
   (TI_LO, net ZRO) in CORDIC5 drives nothing.

Then:

3. Run TST_CORDIC3 in iVerilog from the Sim UI. Stimulus: SimLib `Testbenches/TST_CORDIC3/VerilogSpecs/TST_CORDIC3.yml`
   (FRQ = 0x020010000, 524 periods, all 8 sectors x 16 slices).
4. `vy tools/port_bench.py TST_CORDIC3` makes the YAML netlist (SimLib and CarrySave `dsp/ported/tst_cordic3/`) and compares
   it with iVerilog. Tried in a scratch folder on the drawings as they are: values equal the tables in all 519 periods checked,
   0 differences between the YAML netlist and iVerilog.
   **Alternative to the 14 butterflies, widths chosen by the designer 2026-12-15:** `models/cordic/radix16_model.py` (a 4-bit
   stage plus one multiplication, 21-bit X and Y buses). Netlists of both made and checked 2026-12-15 (`dsp/cordic/cordic_r16.yml`,
   `dsp/cordic/cordic_bf14.yml`; `vy tools/cordic_struct_check.py --loads`, `docs/procedures/flow.md` 3.3); every gate has timing
   data (`tools/tp_inventory.py`). **(a) Done 2026-12-16**, `docs/cordic_evaluation.md` (`vy tools/cordic_timing.py`; 1000 ps
   clock, 1,000 random phases; F3 0): r16 7,277 uW, 126 flip-flops, slowest stage 398 ps, X and Y 2 clocks after the tables; bf14
   23,558 uW (3.2 times; its logic alone, without registers and clock, 9,412 uW), 772 flip-flops, slowest stage 331 ps, 14 clocks.
   With a tone (phase step 41943): 6,852 and 22,712 uW. Not modelled: glitches, which add power to both. **Decided (designer,
   2026-12-16): the two-stage rotation. Next: the designer studies the model with `docs/radix16_model.md`; implementation starts after
   that.** **(b)** Decided (designer, 2026-12-16): three register banks, as in `dsp/cordic/cordic_r16.yml`: after the angle
   path, after stage 1 and after stage 2 (shortest clock period 398 ps). **(c)** Decide whether the r16 nets at load ratio 4.3 to 4.7 get buffers. Decided (designer, 2026-12-16): no buffers.
   **Drawn, installed and checked 2026-12-16:** km_lib `CORDIC_R16` with CORDIC_ANGLE, CORDIC_ROT1, CORDIC_RECODE, CORDIC_ROT2,
   BSEL2, BSEL3, BSELN2; bench km_tb_lib `TST_CORDIC_R16`: 2,000 vectors, 0 mismatches (`vy tools/arch_bench.py
   dsp/cordic/cordic_r16.yml SCRATCH --bench-only`). **Next: connect it in CORDIC5:** ZP = ACM[12:0] delayed 2 clocks; REV =
   SECTOR[1] delayed 1 more clock; INVX = XINVERT and INVY = YINVERT through the same register as REV
   (not REG1, REG2: clock skew, `docs/sch_review/CORDIC5/check.md` round 5); CLK = CLK, not CLKB; INIT = INIT. X and Y are
   then final: signed, 21 bits, so CORDIC5's X and Y and everything after them become `[20:0]`. The negation is inside CORDIC_ROT2
   (designer, 2026-12-16; `docs/decisions.md`). It replaces step 5 below. Its tables (slice centres, amplitude 1 - 4*2^-20) are the new cells
   `LOOK_UP_X0C` and `LOOK_UP_Y0C` from `luts/cordic_r16_x0.yaml` and `_y0.yaml` (`docs/procedures/lut_gen.md` section 2):
   made, checked and installed in std28_lib 2026-12-16; the designer put them in CORDIC5 in place of LOOK_UP_X0/Y0. The
   butterflies' X and Y reach 2^20 (+1.0), which does not fit the present 20-bit buses, and dip to -1 on the way in 12 of the 2^20
   phases, so they need 22 bits with the sign.
5. Draw the rest: the fine angle Z from ACM[12:0] (delayed 3 clocks to line up with X and Y; minus 2^13 when SECTOR[0] = 1; 3
   extra fraction bits), the 14 butterflies, and the output inversions (XINVERT, YINVERT delayed to match).
   **One swap is used, SECTOR[0] xor SECTOR[1], before the butterflies: they must then rotate the opposite way when
   SECTOR[1] = 1** (equal to the model at all 2^20 phases; without it half of them are wrong).

Other loose ends: `rom16_lib/sch/WRDS16_0.sch` still places the deleted cell WRD_0X22; `rom16_lib/sch/WRD_0X22..sch` (two dots) and
verilogParse `lib/LOOK_UP.sym` look like strays.

**Done when:** TST_CORDIC3 with the butterflies agrees with `butterfly_model.py` in iVerilog.

## 9. Schematic placement: to be worked on by itself (designer, 2026-12-16)

The drawings of the two-stage Cordic (std28_lib km_lib CORDIC_R16 and its 7 sub-cells) are acceptable "for now"; placement is to
get its own round of work later. What the designer asks for: **move blocks up and to the left until their bounding boxes
(labels included) are 50g apart**; the first drawings were much too spread out. Found while drawing them:

- `tools/fix_in_place.py --dry-run` with every layout rule tried on CORDIC_ANGLE (52 blocks): `array-by-class` left 5 of 7
  arrays unformed and wires of different blocks touched, so the netlist changed
  (`docs/sch_review/CORDIC_ANGLE/fix_20261216-143040/report.txt`). On CORDIC_RECODE `no-empty-band` stops with a TypeError.
- What worked (a scratch script, not kept): one aligned array per kind of block, 50g at the tightest pair of each column
  and row; then each array slid up and left against the single boxes of the others, not against whole-array rectangles;
  several column counts and orders tried, the smallest drawing near 1.5 to 1.86 kept.
- A block with a very long label (register RC of CORDIC_R16) is placed by itself, or it stretches its whole array.
- SimLib generator: `sch_labels.py` writes `9*CKF[3],CKF[3],10*CKF[2]` instead of `10*CKF[3],10*CKF[2]`; `dsp_schematic.yml`
  `name_xy` still has the old place of @name (+40, 2.5), not (+15, 0) (`docs/procedures/xschem_drawing.md` item 9iv-b).

## 10. CMPLX_FLTR3E and 3F: negative inputs are wrong; corrected cells built (designer; DONE 2026-12-26)

CMPLX_FLTR3D (core of CMPLX_FLTR3E) and CMPLX_FLTR3_COREF (core of CMPLX_FLTR3F) fill the input XR/4 and XQ/4 with zeros
instead of the sign bit, so a negative input is read as input + 2^20. All simulators agree on it, because they follow the same
netlist, and the bench's impulse is positive, for which the result is right.

Netlists, 2026-12-26, in `dsp/cmplx/`: `cmplx_fltr3e2.yml` (core CMPLX_FLTR_CORE3, which exists) and `cmplx_fltr3f2.yml`
(new core `cmplx_fltr_core3f.yml`, clock-gated registers). Compared with the design equations, calculated separately from the netlist:

| Input | CMPLX_FLTR3E, 3F | CMPLX_FLTR3E2, 3F2 |
|---|---|---|
| 3999 periods, random, all negative | 3999 periods wrong | 0 wrong |
| 3999 periods, random, both signs | 3079 wrong | 0 wrong |
| 3999 periods, random, positive | 0 wrong | 0 wrong, equal to the old filters |

"Wrong": a register differs from the exact value by more than 2 units; the largest difference of the new filters is 1.67, from the
multiplier's cut-off and the rounding down. 3E2, 3F2 and CMPLX_FLTR3 are equal in every period. Python and Swift: 0 differences.

Drawn and simulated 2026-12-26. Symbols and schematics in std28_lib `km_lib`, benches in `km_tb_lib`, from the existing drawings with the
cells swapped (CMPLX_FLTR3E2, 3F2 from CMPLX_FLTR3F; CMPLX_FLTR_CORE3F from CMPLX_FLTR3_COREF, its tie-low cell replaced by the two sign
buffers BUF_XR, BUF_XQ). `vy lib/xsch_items.py --check`: 0 faults in all six. `tools/arch_vcheck.py`, pin bits different from the netlist:
0 of 4,380 (CORE3F), 0 of 1,786 (3E2), 0 of 1,786 (3F2). iVerilog at PER = 1000 ps against `Struct`:

| Bench | Stimulus | Result |
|---|---|---|
| TST_CMPLX_FLTR3E2 | impulse XR = -262144, 1024 periods | 1024 vectors x 8 recorders, 0 mismatches |
| TST_CMPLX_FLTR3F2 | the same | 1024 vectors x 8 recorders, 0 mismatches |
| TST_CMPLX_FLTR_CORE3F | random inputs and tables, both signs | 1625 vectors x 8 recorders, 0 mismatches |

Load ratio (`tools/load_ratio.py`, CMPLX_FLTR_CORE3F, gates only): XRB and XQB 10.71 fF / 9.15 fF = 1.17.

Timing and power (2026-12-26): `tools/tp_run.py --periods 0 --swift`, PER = 1000 ps, 0.8 V, 53 C, 1032 periods, power over the 1031 after
power-up, glitches not included; the same stimulus on all four. Power in uW = mean energy per period in fJ / 1000 ps x 1000; worst setup
slack in ps, over all flip-flops and periods of that run (so for those inputs, not a limit over all inputs):

| Stimulus | CMPLX_FLTR3E | CMPLX_FLTR3E2 | CMPLX_FLTR3F | CMPLX_FLTR3F2 |
|---|---|---|---|---|
| impulse XR = +262144, power | 26930.3 | 26935.3 | 25801.9 | 25806.8 |
| the same, worst setup slack | 474.7 | 474.7 | 451.0 | 451.0 |
| random XR, XQ, -131072 to 131071, power | 46998.0 | 44390.6 | 46064.1 | 43432.4 |
| the same, worst setup slack | 521.0 | 504.2 | 486.6 | 480.5 |

Worst hold slack 100.3 ps in all eight runs; values equal to `Struct`'s in every period. With random inputs the old filters compute wrong
values, so their registers and adders switch differently: only the positive impulse compares the same calculation. With the benches' own
negative impulse: CMPLX_FLTR3E2 31804.9 uW, 442.4 ps; CMPLX_FLTR3F2 30730.6 uW, 418.7 ps (reports in `out/tp/cmplx_fltr3e2/`,
`out/tp/cmplx_fltr3f2/`).

Frequency response (2026-12-26): FFT of 1024 periods of the impulse response divided by the impulse's value, largest gain in dB:

| Impulse XR | Filter | X0 | X1 | X2 | X3 |
|---|---|---|---|---|---|
| +262144 | CMPLX_FLTR3E, 3E2, 3F2 | 3.680 | 0.347 | 1.248 | 0.014 |
| -262144 | CMPLX_FLTR3E2, 3F2 | 3.683 | 0.344 | 1.248 | 0.013 |
| -262144 | CMPLX_FLTR3E (wrong) | 13.221 | 9.891 | 10.791 | 9.555 |

Plots and tables: `results/cmplx_fltr3e2/`, `results/cmplx_fltr3f2/` (`vy tools/analyze.py cmplx_fltr3e2`, `cmplx_fltr3f2`). The netlists
CMPLX_FLTR3D, 3E, 3F and 3_COREF, here and in SimLib, begin with "ONLY FOR INPUTS THAT ARE NOT NEGATIVE" and name their replacement.
