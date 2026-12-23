# Flip-flop development plan: gated twins, replacements, exemptions

**Purpose.** This is the recommended order for making the flip-flops in
current designs fit the pair rule of `docs/Flip_Flops.md`. Each flip-flop
without a gated twin gets one of three outcomes:

1. **Design** a gated twin, then add the pair.
2. **Replace** it in designs by an allowed flip-flop that does the same
   job.
3. **Exempt** the designs, or just the blocks, that keep it. Exempt designs
   can still be estimated, but are left out of power minimization.

**Policy (2026-10-18).** Phases 3 and 4 are all **outcome 1**: every
remaining special-case flip-flop gets a pin-compatible gated twin, added
with the automated gating recipe (see "Per-cell checklist"). Replacement
(outcome 2) only for a cell whose standard counterpart is size-neutral —
none of these are: the special cases are smaller, function-specialized
cells, and forcing the standard cell leaves unneeded transistors in every
design (a QN the design never uses, a load/toggle input strapped to a
constant, a differential clock the design didn't have). Exemption
(outcome 3) is for functions the library actually deprecates, not for low
current usage — the example circuits are not a reasonable sample of how
useful a cell is to digital design in general.

Usage counts are from the xschem schematics on 2026-10-17
(`vy flip_flops.py --usage`). Testbenches and the cells' own schematics are
left out.

## The rule, with the exemption

- **Default.** A design analyzed or optimized for power uses only allowed
  flip-flops (`docs/Flip_Flops.md` §1). Anything else is refused by the
  estimate.
- **Exemption.** A design or block listed under `exempt:` in
  `PowerConfig/flip_flops.yml` may contain any clocked cell in its
  subtree.
  - Its power is still estimated.
  - It is **not eligible for power minimization**, and neither is any
    design that contains it. `vy flip_flops.py --check <Top>` reports this,
    as does the Measure status bar; Measurements.yml records
    `minimization_eligible`.
  - Exempting only the block that needs the cell (a clock divider, say)
    keeps the rest of a design eligible.

## Recommended order

The order puts first what unlocks the most designs for the least work. It
also uses the first new pair to exercise the flip-flop characterization
flow, which is being formalized and automated in parallel (see "Working
with the automation" below).

### Phase 1: finish the pairs that are nearly there

| # | Flip-flop | Designs | Outcome | Work |
|---|---|---|---|---|
| 1 | DG_DS_3X2 / DG_DES_3X2 | 8 | **done 2026-10-17, to review** | Verilog models written from the DR/DER templates (DES gated, DS with `CLKB`/`STATE`); `TST_DS_3X2` generated; both calibrated by `characterize_ff.py --pair DG_DS_3X2`, the pilot of the automated flow. Review the models against the schematics. |
| 2 | DG_JKR_4X2 / DG_JKER_4X2 | 6 | **done 2026-10-17, to review** | Both models in template form (DG_JKER_4X2 new; JKR ≡ JKER over 300 random J/K/R changes). The pair is in `flip_flops.yml` and calibrated by `characterize_library.py`. JKR is calibrated on a generated `TST_JKR_4X2_CAL`, because the hand-built `TST_JKR_4X2` is a divide-by-2 (J/K on the outputs) with no quiet window. This also unlocks DG_JKS_4X2 by replacement (Phase 3). |

The DS/DES pair is the cheapest and goes first; it is the pilot for the
automated flip-flop flow. JKR/JKER also unlocks DG_JKS_4X2 (Phase 3).

### Phase 2: design the gated twins that pay most

| # | Flip-flop | Designs | Outcome | Why |
|---|---|---|---|---|
| 3 | DG_DX_4X2 → DG_DEX_4X2 | 7 | **done 2026-10-18, models to review** | Registers (KM_REGS1/5/12/16, KM_REG8B/9, M1M_REG_DLY3) hold their value most of the time, so they are the best gating targets. The `D0` reset value comes from a port (`SET_` in KM_REGS12), not a constant, so DR/DS can't stand in. Both Verilog models are in template form: DX gained `STATE`/`CLKB`/`chngs`; DEX is new, and its INIT → D0 load is asynchronous and not gated. They equal the old DX over 300 random D/D0/INIT changes; a duplicate copy of DG_DX_4X2 in `diglib28_vl.v` was removed. The `DEX_4X2` schematic and symbol are done (`KM_DX_4X2.sch` is byte-identical to `DX_4X2.sch`, so the diglib28 cell serves the km_lib designs). The pair is registered and calibrated 2026-10-18 (`characterize_ff.py --pair DG_DEX_4X2`; `D0` is a `static_low` input per `library.yml`; the gated quiet window is clock-only). |

### Phase 3: gated twins for the special-case flip-flops

Each of these is functionally related to an allowed pair, but the special
case is the *smaller* cell: replacing it edits many designs and leaves the
standard cell's extra silicon unconnected or strapped in every one of them
(a QN driver unused by the design, a load/toggle input at a constant, a
differential clock the design didn't have). The gated twin adds only the
EXOR and the enabled clock feeder, changes no pins, and the edit is in
place in the cell — the designs don't change at all.

| # | Flip-flop | Designs | Gated twin | Notes |
|---|---|---|---|---|
| 4 | DG_JKS_4X2 | 5 | DG_JKES_4X2 | **done 2026-10-20.** JK with set (JKR_4X2 is the same thing with set and reset swapped). EXOR of the JK mux's next-value node and L1; `SE2DIFFb` feeder (JKER_4X2 precedent). Both Verilog models in template form (`JKS_C2Q`), written from the gen_ff_verilog.py templates (which gained the guarded `chngs` and a set-high initial `STATE`); migration-checked against the archived model over 600 random J/K/S changes, then verified by `ff_equivalence.py` (chngs 106 = 106; CLKB 225 < 605). Registered and calibrated 2026-10-20 (`characterize_ff.py --pair DG_JKES_4X2`; the gated quiet window is clock-only). |
| 5 | DG_RG_3X1 | 4 | DG_REG_3X1 | The single output (no QN) is the point of the cell, not a defect to design away: DR_3X2 would carry the QN driver in every design that leaves it open. |
| 6 | DG_DLR_5X2 | 3 | DG_DLER_5X2 | **done 2026-10-20.** The LI/D/L mux *is* the EXOR's next-value input; the old replacement (a mux gate in front of DR) would have added a cell to each design. `DLER_5X2.sch` = `DLR_5X2.sch` + EXOR(D0, L1) + SE2DIFFb feeder. Models in template form (ports `L,D,LI,R,CP`, next `L ? LI : D`), migration-checked. SPICE TC_std PASS (15.2 / 9.2 ps), TC_late **DLER FAIL 1.8 ps**. Calibrated (leakage 3.09 µW). |
| 7 | DG_DUR_4X2 | 6 | DG_DEUR_4X2 | **done 2026-10-20.** First of the U-family (Phase 4 pattern: `ENBL = U & (D ≠ STATE)`, which the template gets from `next = U ? D : STATE`). No S2D clock buffer per clock domain, unlike the old TDR replacement. `DEUR_4X2.sch` = `DUR_4X2.sch` + EXOR(D0, L1) + SE2DIFFb feeder. Calibration needs U held high in the active window: `library.yml` `enable_pins: [U]` (also for Phase 4). SPICE TC_std PASS (15.2 / 9.2 ps), TC_late **DEUR FAIL 1.8 ps**. Calibrated (leakage 3.09 µW). |
| 8 | DG_TLDR_5X2 | 6 | DG_TLDER_5X2 | **done 2026-10-20.** TDR's load/toggle function with a single-ended clock — no per-domain differential buffer. Name follows the `TLDER_6X2` precedent. First pair through the revised verification (below): kept benches `TstSchems/tb_equiv/DG_TLDER_5X2/{TC_std,TC_late}`, at PER 100 ps with a 2 ps minimum-slack limit: iVerilog PASS both; SPICE TC_std PASS (TLDR 14.8 ps, TLDER 4.8 ps), TC_late TLDR PASS 2.8 ps, **TLDER FAIL 1.8 ps** — its enable E resolves after the clock rise when the inputs arrive late; speed is to be revisited. Migration-checked against the archived DG_TLDR_5X2. Registered and calibrated 2026-10-20 (leakage 3.18 µW, clock-only quiet window; recalibrated after the CLKB fix, without SPICE wiring). |
| 9 | DG_DR_4X2 | 4 | DG_DER_4X2 | **done 2026-10-20.** The one differential-clock cell: `DIFF_BFRE1` enabled feeder to CBP/CBN (TDER_6X2 precedent) instead of the `DIFF_BFR3A` keeper on CP/CN; EXOR(DN, L1). Models in template form (Ollama's DR/DER_4X2 replaced), migration-checked against the pre-Ollama original. Testbenches drive CP/CN from CLK through S2DIFF_1X2 (`gen_tst_schematic.py` does this for any CP/CN cell). SPICE TC_std PASS (5.2 / 3.8 ps), TC_late **DER FAIL 1.2 ps**. Calibrated (leakage 2.84 µW). With SPICE wiring on, DR_4X2 draws 20 % more in its quiet window than the digital estimate: its keeper supplies part of the CP/CN wiring charge. |
| 10 | DG_TR_FF | 2 | DG_TER_3X2 | The gated schematic (`TER_3X2.sch`) already existed; the work was the models (Part B cleanups), the `TER_3X2` symbol, and registration. |

**Phase 3 status (2026-10-20): all seven pairs done.** Every gated twin passes
the logic checks and TC_std, and every one fails TC_late by 0.2–0.8 ps (1.2–1.8 ps
slack against 2 ps at PER 100 ps): the EXOR + enabled feeder delays the master
latch when the inputs arrive after the clock rise. This is the speed question to
revisit for the gated cells as a class.

### Phase 4: gated twins for the U-input family

| Flip-flop | Designs | Used in | Status |
|---|---|---|---|
| DG_JKDUR_7X2 | 3 | KM_CNTR3, KM_CNTR_15X6, KM_TRNST_CNTR | **done 2026-10-21** (DG_JKDEUR_7X2) |
| DG_DLUX_7X2 | 2 | KM_UD_CNTR6A, KM_UD_CNTR6B | **done 2026-10-21** (DG_DLEUX_7X2), see below |
| DG_JKDR_6X2 | 2 | KM_CNTR4D, KM_CNTR6G | **done 2026-10-21** (DG_JKDER_6X2), see below |
| DG_DLUR_6X2 | 1 | KM_FREQ_CMP2 | **done 2026-10-21** (DG_DLEUR_6X2), see below |
| DG_DUX_5X2 | 1 | KM_UD_CNTR8C | **done 2026-10-21** (DG_DEUX_5X2), see below |
| DG_JKDUS_7X2 | 1 | KM_CNTR_15X6 | **done 2026-10-21** (DG_JKDEUS_7X2) |

**Phase 4 status (2026-10-26): all six pairs done.** Every flip-flop in use
now has a gated twin (`vy characterize_library.py --status`: 18 pairs
calibrated, 0 flip-flops in use without a pair). The verification and
calibration figures are in `docs/Flip_Flops.md`, sections 1 (the pairs) and
2 (Characteristics).

**DLUR/DLEUR (pair 1, 2026-10-21).**
- `DLEUR_6X2.sch` = `DLUR_6X2.sch`, plus:
  - the master input's wire label `N541` renamed `L0_IN` (it carries
    ~L0_IN);
  - EXOR(L0_IN, L1) → E;
  - the SE2DIFFb feeder.
- Models in template form; migration-checked, 600 changes, 0 mismatches.
- iVerilog TC_std/TC_late PASS. In TC_std the internal clock toggles 163
  times in DLEUR against 605 in DLUR.
- SPICE, 0 logic mismatches:
  - TC_std PASS (DLUR 15.2 ps, DLEUR 6.8 ps);
  - TC_late DLUR 4.2 ps, **DLEUR FAIL 1.8 ps**.
- Calibrated:
  - leakage 3.32 µW;
  - quiet window (clock only): DLUR 73.8 µW, DLEUR 3.3 µW;
  - active window: 180.5 / 174.7 µW.

**DUX/DEUX (pair 2, 2026-10-21).**
- `DEUX_5X2.sch` = `DUX_5X2.sch`, plus:
  - the master input's wire label `N439` renamed `L0_IN` (it carries
    ~L0_IN);
  - EXOR(L0_IN, L_1) → E;
  - the SE2DIFFb feeder on S1.
- The INIT splitter S2 stays ungated.
- Migration-checked, 600 changes, 0 mismatches. Q0 was held low, so this
  covers initialisation to 0 only.
- iVerilog PASS. In TC_std the internal clock toggles 119 times in DEUX
  against 605 in DUX.
- SPICE, 0 logic mismatches:
  - TC_std PASS (DUX 8.8 ps, DEUX 5.8 ps);
  - TC_late DUX 2.8 ps, **DEUX FAIL 1.2 ps**.
- Calibrated:
  - leakage 4.20 µW;
  - quiet window: DUX 74.7 µW, DEUX 4.2 µW;
  - active window: 185.3 / 182.7 µW.
- `ff_spice_bench.py` now maps a Verilog port to the subckt port at the
  same position when their names differ (model `D0`, cell `Q0`).

**DLUX/DLEUX (pair 3, 2026-10-21).**
- `DLEUX_7X2.sch` = `DLUX_7X2.sch`, plus:
  - the wire label `N439` renamed `L0_IN` (here it carries L0_IN itself:
    QP = L_1);
  - EXOR(L0_IN, L_1) → E;
  - the SE2DIFFb feeder on S1.
- Migration-checked, 600 changes, 0 mismatches.
- iVerilog PASS. In TC_std the internal clock toggles 163 times in DLEUX
  against 605 in DLUX.
- SPICE, 0 logic mismatches:
  - TC_std PASS (DLUX 6.8 ps, DLEUX 5.2 ps);
  - TC_late DLUX 2.8 ps, **DLEUX FAIL 1.8 ps**.
- Calibrated:
  - leakage 4.23 µW;
  - quiet window: DLUX 75.1 µW, DLEUX 4.2 µW;
  - active window: 178.3 / 174.0 µW.
- The hand-built `TST_DLUX_7X2` loads only one output, so it is kept for
  the record. The pair is calibrated on a generated `TST_DLUX_7X2_CAL`
  (`gen_tst_schematic.py --tb-name`, the JKR precedent), which the registry
  names.
- `ff_spice_bench.py` now takes each cell's testbench from the registry.
- The first calibration did not apply. DG_DLUX_7X2's entry in
  `pipeline_deps.yml` pointed at an old copy, `~/.xschem/ver_lib/`, so the
  module index kept it "clean", and its CircuitLib entry (Oct 15, no
  STATE) was never rebuilt.
  - Fixed with `lib/module_index.py run DG_DLUX_7X2`.
  - Four other modules pointed at the old folder: DG_NAND2_4X1,
    DLUSR_7X2, DVDR4 and coeffPre. They were rebuilt the same way, so no
    deps entry points there any more.

**JKDR/JKDER (pair 4, 2026-10-21).**
- `JKLER_6X2.sch` = `JKLR_6X2.sch`, plus:
  - EXOR(MXN, L1) → E. MXN carries ~L0_IN; QN = L1.
  - the SE2DIFFb feeder.
- Migration-checked, 600 changes, 0 mismatches.
- iVerilog PASS. In TC_std the internal clock toggles 287 times in JKDER
  against 605 in JKDR.
- SPICE, 0 logic mismatches:
  - TC_std PASS (JKDR 14.8 ps, JKDER 4.8 ps);
  - TC_late JKDR 5.2 ps, **JKDER FAIL 1.8 ps**.
- Calibrated:
  - leakage 3.18 µW;
  - quiet window: JKDR 73.7 µW, JKDER 3.2 µW;
  - active window: JKDR 191.5 µW, JKDER 203.1 µW. The state changes on
    every edge there, so the gating saves nothing and the EXOR costs extra.

**Order of the steps for a Phase 4 pair.** Register the pair (step 6)
**before** calibrating it (step 5), and calibrate it before running the
SPICE benches (step 3).
  - `characterize_ff.py --pair` needs the registry entry.
  - `ff_spice_bench.py` needs the `../TST_<cell>/` project folders, which
    the calibration creates.

Each is a pair cell (DR, DS, TDR or JKR) plus input logic for load (L/D),
up (U) or initial value (INIT/D0). All get a gated twin — the earlier
recommendation ("rebuild the counters, or exempt the cells") judged them by
their usage in the current example circuits, which are not a reasonable
sample of how often these functions occur in digital design in general.
Loadable/up-count/hold-enable flip-flops are exactly what a library
provides so that designs need not hand-compose mux + enable logic around a
plain D-FF, re-verified each time.

Two technical points make this family especially good gating candidates:

- **The hold input *is* the enable.** Every model computes
  `next = U ? <cellNext> : STATE`, so the twin's enable is
  `ENBL = U & (next != STATE)` — with U low the internal clock is fully
  quiet (`CLKB` takes no edges), better than a plain D-FF twin of the same
  width, whose `ENBL` still pulses whenever D ≠ Q. Control registers and
  counters idle in precisely the U=0 state.
- **One pattern, six cells.** The twins differ only in the next-value
  expression copied verbatim from the ungated model; after the first pair
  (DG_DEUR_4X2, Phase 3 #7) the rest are cheap.

The `INIT → D0` loads (DG_DLUX_7X2, DG_DUX_5X2) stay asynchronous and
ungated in the twin, as in DG_DEX_4X2.

**Twin names (approved 2026-10-21).** E goes before the U, or before the
trailing R when there is no U (the DUR → DEUR precedent). The symbol names
follow the same rule.

| Ungated | Twin | Twin symbol / schematic |
|---|---|---|
| DG_DLUR_6X2 | DG_DLEUR_6X2 | DLEUR_6X2 |
| DG_DUX_5X2 | DG_DEUX_5X2 | DEUX_5X2 |
| DG_DLUX_7X2 | DG_DLEUX_7X2 | DLEUX_7X2 |
| DG_JKDR_6X2 | DG_JKDER_6X2 | JKLER_6X2 |
| DG_JKDUR_7X2 | DG_JKDEUR_7X2 | JKLEUR_7X2 |
| DG_JKDUS_7X2 | DG_JKDEUS_7X2 | JKLEUS_7X2 |

The twins are registered even if they fail TC_late, as in Phase 3.

**EXOR inputs.** Each EXOR compares the master latch's input net with the
slave output. Where the master input net is unnamed (`N541` in DLUR_6X2,
`N439` in DUX_5X2 and DLUX_7X2), the twin labels it `L0_IN` (approved
2026-10-21). In DLEUR and DEUX that net carries `~L0_IN` (docs/FlipFlop_101.md §8).

| Twin | EXOR inputs |
|---|---|
| DLEUR_6X2 | `L0_IN` (carries ~L0_IN), L1 |
| DEUX_5X2 | `L0_IN` (carries ~L0_IN), L_1 |
| DLEUX_7X2 | `L0_IN`, L_1 |
| JKLER_6X2 | MXN, L1 |
| JKLEUR_7X2 | MX2, L1 |
| JKLEUS_7X2 | MX2, L1 |

**Step 0 done (2026-10-21):**
- `TstSchems/ff_generation_list.yml`:
  - every entry names its twin (`gated_name`);
  - the three JK entries are rewritten from the symbols (docs/FlipFlop_101.md §6);
  - each JK entry uses its model's own timing macro;
  - DUX uses `DLUR_C2Q`, the macro its model uses.
- `TstSchems/gen_ff_verilog.py`:
  - fills its templates with `string.Template`;
  - takes the twin name from the YAML. The rule it used before gave
    DLUR → DLUER, and left DUX/DLUX unchanged, so their gated file
    overwrote the ungated one.
  - Its output for every unchanged entry is byte-identical to before.
  - The JKDUS INIT_TIME value is now 1.
- `PowerConfig/library.yml`: `Q0` is a `static_low` pin, alongside `D0`.
- The viewer fix (see "Pitfall" below).
- The six current models were already archived in
  `TstSchems/archived_verilog/`; they match `diglib28_vl.v`.

### The queue

The pairs are built **one at a time** (Phase 3 first), each through the per-cell checklist below before the next starts. Twin naming inserts `E`
before the trailing control letter (`DER`, `DEX`, `JKER`, `TDER`, `TELDR`
precedents). Feeder: `SE2DIFFb_1X2` where the ungated cell makes its
differential latch clock from a single-ended CLK, `DIFF_BFRE1` where the
cell's pins are CP/CN (`TDER_6X2` precedent).

**Verilog Generation Automation Plan (New Workflow)**
To ensure absolute consistency between ungated and gated twins, all behavioral models are now generated from a single data-driven template. This replaces manual editing of `diglib28_vl.v`.

**1. Data Definition (`ff_generation_list.yml`)**
A YAML file maintains the a-priori definitions for each flip-flop:
- `inputs`: The complete port list (e.g., `[L, D, T, R, CP]`).
- `next_state`: The behavioral equation for the next state (e.g., `(L ? D : (T ? ~STATE : STATE))`).
- `delay_macro`: The timing macro for the `specify` block (e.g., `TLDR_C2Q`).
- `async_reset`: The input that forces a reset/set (e.g., `R` or `S`).
- `reset_val`: The value forced by the async reset (0 or 1).
- `verified`: Boolean flag indicating the L0_IN logic has been verified via equivalence and added to the canonical library.

**2. Generation Process**
The generator produces two versions of the module using a `string.Template`:
- **Ungated**: Simple `STATE` update on clock edge using `L0_IN`.
- **Gated**: Implements `ENBL = (L0_IN != STATE)`, `CLKB = CP & ENBL`, and the `chngs` counter.

**3. Verification and Migration Workflow**
For each cell in the queue:
a) **Baseline Archive**: Copy the current behavioral Verilog from the canonical library (`~/.xschem/std28_lib/diglib28_vl.v`) to a permanent archive directory (`TstSchems/archived_verilog/`) to preserve the original logic.
b) **Templating**: Generate the new templated Verilog (ungated and gated) using the YAML definition. These are written to separate temporary files (e.g., in `tmp_gen/`) to avoid corrupting the source library.
c) **Equivalence Check**: Run `vy ff_equivalence.py` comparing the *archived* original Verilog against the newly generated *templated* Verilog.
d) **Canonical Merge**: Only after 0 mismatches are confirmed, replace the original module in the canonical library (`~/.xschem/std28_lib/diglib28_vl.v`) with the verified templated version.
e) **Finalize**: Mark `verified: true` in the YAML file.

**Migration List (Canonical Cells needing L0_IN update)**
The following cells are already in the canonical library but must be migrated to the templated structure to enable gated twins:
- DG_RG_3X1
- DG_DR_4X2
- DG_JKS_4X2
(DG_TLDR_5X2 is already migrated and serves as the structural reference).

**Per-cell checklist: adding a gated twin**
(Existing steps 1, 4, 5, 6 remain; Step 2 is now handled by the automation above).

Cleanups the queue depends on:

- `TLDR_5X2` (diglib28) and `TLR_5X2` (cstmdig28) both map
  `MODEL=DG_TLDR_5X2` but are different copies: the diglib28 one has the
  `D` pin and matches the Verilog port list; the cstmdig28 one is an `LI`-
  named duplicate used only by the obsolete `TST_DIG_FLPS28A.sch` (which
  also names a nonexistent `DG_TLR_5X2` model). The automation's symbol
  lookup already resolves `DG_TLDR_5X2` to diglib28, so nothing needs to
  move; the cstmdig28 copy is left in place for the record.
- The stray foundry cell name in `MODEL=` on the `MXN1_3X1` in
  `TR_3X2.sch` and `TER_3X2.sch` is now `MODEL=DG_MXN2_3X1`
  (`DG_MXN1_3X1`/`DG_MXN2_3X1` are the same inverted mux at different
  drive; done with the pair).
- ~~`TRE_3X2.sym` lacks the `circuit=sync` template attribute that
  `TR_3X2.sym` has~~ — done with the pair: the symbol is `TER_3X2.sym`
  (renamed from `TRE_3X2` — the netlister resolves a cell's schematic by
  symbol-name→sch-name, so symbol and schematic file names must match),
  its `verilog_format` copied byte-exact from `TR_3X2.sym` (one missing
  `\\\\` escape had truncated the exported instance at `.circuit( "`),
  `DG_TR_FF` converted to the ungated template, `DG_TER_3X2` written from
  `DG_TDER_6X2`, and the duplicate `DG_TR_3X2` deleted (no design uses it
  directly).

### Phase 5: other clocked cells

Latches (DG_LTCHSN_4X1/5X1/6X1, DG_LTCHR_3X1/4X1, DG_LTCHS_4X1, DG_LTCH_3X1,
KM_SLTCH, DG_LR6X2_DIFF, DG_LTCHB_DIFF), differential CML cells
(DG_DR_DIFF in 9 designs, DG_DRC_DIFF, DVD2_QD) and clock selectors
(CLK_SLCT3, CLOCK_SLCT) are listed in `docs/Flip_Flops.md` §5.

- CML cells draw static current whether or not they are clocked, so gating
  them saves little.
- Recommended: **exempt the blocks** that use them (high-speed dividers,
  clock selectors, CML front ends), not whole designs, so the CMOS logic
  around them stays eligible.
- Latches used as storage in CMOS designs (KM_REG8, KM_REG18,
  KM_NDAC5_LGC) are better replaced by allowed flip-flops where timing
  allows.

## Per-cell checklist: adding a gated twin

1. **Schematic and symbol.** The gating recipe, applied to the ungated
   cell's schematic in `~/.xschem/std28_lib/{diglib28,cstmdig28}`:
   - copy the `.sym`; change only `MODEL=DG_<TWIN>` and the `schematic=`
     pointer — the pin list does not change;
   - insert an `EXOR1_2X1` from *the node the master latch feeds* and the
     slave latch's output (`L1`) to an enable net `E` (watch the polarity:
     the master may latch the inverted value, as in `DLUX_7X2`);
   - swap the clock feeder for the enabled variant: `SE2DIFFb_1X2` when the
     ungated cell makes its differential latch clock from a single-ended
     CLK, `DIFF_BFRE1` when its pins are CP/CN (precedents
     `DER/JKER/DEX/TER`, `TDER/TELDR`);
   - the asynchronous R/S/INIT→load paths stay latch-internal and are not
     gated (`DEX_4X2` precedent);
   - same pins, in the same order, as the ungated cell
     (`verilog_primitive = true`, `MODEL=DG_<NAME>`).
2. **Verilog model** in `diglib28_vl.v`, following "Model template" below.
   - `circuit="sync"`.
   - The `ENBL` register: the internal clock `CLKB` toggles only while
     D ≠ Q; for a U-input cell, `ENBL = U & (next != STATE)`.
   - `STATE`, and the `chngs` counter.
   - Templates: `DG_DR_3X2` / `DG_DER_3X2`. The ungated cell needs `STATE`,
     and `CLKB` if it has an internal clock.
3. **Verification** against the approved `PowerConfig/verification.yml`
   (failure definitions, settling-slack figure of merit, coverage), for
   each timing case (TC_std, TC_late):
   `vy ff_equivalence.py DG_<UNGATED> DG_<GATED> --tc TC_std --save`
   (iVerilog, kept in `TstSchems/tb_equiv/<GATED>/<CASE>/`), then
   `vy ff_spice_bench.py TstSchems/tb_equiv/<GATED>/<CASE>` (transistor
   level, same stimulus). Both must PASS; their result tables are the
   record. After a model change re-run with `--tb <dir>` (no
   regeneration). CLKB toggles are reported, not a criterion.
4. **Calibration testbenches** for both cells (`docs/Power_Estimation.md` §5.2):
   dummy loads on QP/QN, a quiet window (clock only) and an active window.
5. **Calibrate both.**
   - `characterize_leakage.py TST_<cell>` for the cross-check.
   - Record the windows, then `solve_spice_calibration.py --apply`. The
     pair leakage comes from the gated cell's quiet window.
   - List clock pins read off a quiet window under `leakage_adjust_known`.
6. **Register the pair** in `PowerConfig/flip_flops.yml`, then run
   `vy flip_flops.py --doc`. The cell leaves the "still to design" list and
   joins the allowed table.
   Name any input the stimulus must hold constant (DX/DEX: `D0`, the init
   value) in `static_low` / `static_high` in `PowerConfig/library.yml`
   before calibrating -- unnamed inputs get the data stimulus, and their
   transitions charge the calibration windows.
7. **The designs are now eligible.** No edits are needed — the instances
   keep the ungated cell, and the minimization can choose either cell of
   the pair.

Steps 4–5 are automated:

```bash
vy gen_tst_schematic.py --ff-cells DG_<UNGATED> DG_<GATED>   # testbenches (kept if they exist)
vy characterize_ff.py --pair DG_<UNGATED>                    # both cells, gated first
```

Step 6 (the registry entry) is still by hand. After it,
`vy characterize_library.py` finds the new pair as "to do", generates
missing testbenches, calibrates the pair and updates the tables. A pair
whose Verilog model is incomplete is reported as "needs model". See `docs/Library_Characterization.md`,
stage S6.

## Model template for a gated cell

Use `DG_DER_3X2` as written on 2026-10-17. Don't use the older edge-only
form, which DG_DER1_3X2, an unused duplicate, still has.

```verilog
module DG_DER_3X2 #( parameter circuit = "sync") (D, R, CLK, QP, QN, VDD, VSS);
  input D,R,CLK;
  output QP,QN;
  input VDD,VSS;

  reg STATE;      // the stored value; its changes carry the cell's state energy
  reg ENBL;       // D != STATE: the circuit's EXOR, continuous
  reg CLKB;       // the gated internal clock, CLK & ENBL
  integer chngs;

  specify
    (negedge CLK *> (QP +: D)) = (`DR_C2Q*`DLY_MLTPLY);
    (R *> QP) = (`DR_C2Q*`DLY_MLTPLY);
    (R *> QN) = (`DR_C2Q*`DLY_MLTPLY);
  endspecify

  initial begin STATE = 0; ENBL = 0; CLKB = 0; chngs = 0; end

  always @(D or STATE)
    ENBL = (D != STATE);                 // the next value against STATE

  always @(CLK or ENBL)
    CLKB <= CLK & ENBL;

  always @(negedge CLK or posedge R)
    if ($time < `INIT_TIME || R)
      STATE <= 0;
    else if (ENBL) begin
      chngs = chngs + 1;
      STATE <= D;                        // the next value
    end

  assign QP = STATE;
  assign QN = ~STATE;
endmodule
```

To adapt it to another cell:
- **The next value.** Replace `D` by the cell's next-value expression in
  both places. For a toggle cell, use a wire
  `L0_IN = L ? LI : (T ? ~STATE : STATE)` (`DG_TDER_6X2`).
- **Set or init.** Use `S` (`STATE <= 1`) or `INIT`, and match the
  `initial` value (set cells start high, e.g. `DG_JKDUS_7X2`).
- **Update input.** For a cell with a hold enable (`U`), the twin computes
  `ENBL = U & (next != STATE)` — with U low the internal clock is fully
  quiet, since hold already makes `next == STATE` (`DG_DEUR_4X2` is the
  first precedent).
- **Clock pin.** Use the cell's own clock: `CLK`, or `CP` (`negedge CP`,
  `CP & ENBL`).
- **Single-output cells (REG_3X1, and any pair whose cell has no QN):**
  drive the output procedurally — `output QP;` + `reg QP;` +
  `always @(*) QP = STATE;` — instead of `assign QP = STATE;`. A
  continuous assign lets iVerilog alias the reg `STATE` onto the output
  net once the testbench's dummy-load inverter consumes QP: both lose
  their own change records (they share one VCD id), the active-window
  search then finds no STATE changes, and the calibration loses its
  STATE unknown (`DG_REG_3X1`, first such pair, 2026-10-19). Cells with
  two outputs keep the `assign`; `STATE` stays separate there
  (`QN = ~STATE` prevents the aliasing).
- **The ungated twin:** the same with `ENBL` removed. Its `CLKB <= CLK` on
  every clock edge, and its `STATE` updates whenever D differs at the
  falling edge (`DG_DR_3X2`). Put `CLKB <= CLK;` first in the always block,
  outside the INIT and reset branches: the circuit's clock buffer runs
  throughout, and a CLKB held during INIT loses the first quiet-window
  edge, which made the fitted CLKB 8/7 too large (DG_TLDR_5X2,
  DG_JKS_4X2, DG_JKR_4X2, fixed and recalibrated 2026-10-20;
  `TstSchems/gen_ff_verilog.py` generates it this way).

**Why it matters.** The old form recomputed `ENBL` only on clock edges. Data
that changed while CLK was high was then taken one cycle late, or lost,
where the ungated twin and the transistor circuit (SPICE) take it at that
falling edge. A swap would then have changed what a design does. Check a
new pair with a randomized iVerilog comparison against its twin, with input
changes in both clock phases and none on a clock edge. DR/DER, DS/DES and
TDR/TDER give zero mismatches.

**Calibration note.** In the gated model, CLKB also pulses when D changes
and returns before the clock edge. The automated calibration merges CLKB
into STATE, because the standard stimulus can't tell them apart, so those
pulses carry no energy. A stimulus phase with such D pulses would separate
them; that's a possible later improvement.

## Working with the automation

While the gated cells are designed, the characterization of digital
libraries is being formalized and automated. The goal: characterize a new
library (another technology) for power estimation and minimization with as
little designer direction as possible (`docs/Power_Estimation.md`, "Library
characterization"). Each new pair is a test case for the flip-flop flow:
- **Phase 1** cells are done by hand, as the reference;
- **later cells** should need only steps 1–2 and 6 from the designer.

### Pitfall: the automated run opens an invisible waveform viewer
(2026-10-20, JKS/JKES, run hung 4¾ hours at reporting time)

`characterize_ff.py` has no simulation engine of its own; it borrows the
interactive one (`characterize_ff.py:466,478` call `win._on_run()` and
`win._on_run_verilog()` on a `run_sim_ui` window built offscreen). Those
interactive run functions end by **opening the waveform viewer** — the
Verilog path by `subprocess.Popen` of `wave_view.py` (`gen_verilog_tb.py`
`_launch_viewer`), the SPICE path by an in-process viewer. In the
automated flow `QT_QPA_PLATFORM=offscreen` is set (`characterize_ff.py`
`_run`), so **no window is ever shown on any screen**; the viewer process
simply idles, invisible, until killed. It is not waiting for input and
nothing waits on it — the main script moves on and exits normally.

The harm is only at *reporting* time, and only when the caller pipes the
automation's stdout: the viewer process inherits the pipe, so a reader
that waits for end-of-input (`… 2>&1 | tail -60` in that session) waits
for the viewer instead — forever, at 0% CPU, with zero output, while the
results sit complete on disk in `PowerConfig/`. It is easily mistaken for
a hung calibration.

Rules for driving the automated characterization:
- Never pipe `characterize_ff.py` output through a command that waits for
  end-of-input. Capture it to a file instead (a bare background task does
  this right — the task ends when the python process exits, viewers
  notwithstanding).
- If a run "stalls" shortly after a cell's results land in `PowerConfig/`,
  check `ps` for the python process before assuming it is still computing;
  a viewer holding an inherited pipe makes the launch look alive.
- **Fixed 2026-10-21:** `characterize_ff.py` and `characterize_cells.py`
  set `SIMLIB_NO_VIEWER=1`. `run_sim_ui.py` then opens no viewer: the
  SPICE viewer (`_open_tran_viewer`) only records the raw path, and the
  Verilog viewer (`_launch_verilog_viewer_proc`) isn't started. When the
  Verilog viewer is started, its stdout goes to `/dev/null`. Checked with
  `characterize_ff.py --dry TST_DR_3X2`: the run finished, and no viewer
  process was left.
- `--dry` only skips applying the solved capacitances: the testbench's
  `leakage.yml` and `spice_calibration.yml` are still rewritten.

### Equivalence testbenches are not kept, and the revised verification
plan (2026-10-20 — **implemented 2026-10-20**, see the end of this section)

**Where the `ff_equivalence.py` testbenches live today: nowhere.** The
bench is generated at run time into `tempfile.TemporaryDirectory()`
(`ff_equivalence.py:314–317`), compiled, run, and deleted when the run
ends — the printed `testbench: /tmp/.../tb_ff_equiv.v` path points to a
file that no longer exists after the run. Two consequences: there is no
bench to audit after the fact, and there is no way to re-run the *same*
bench after a model change — every invocation regenerates it (the
default `--seed 1` makes the regenerated copy deterministic, but it is
still a fresh generation). The SPICE-side calibration testbenches, by
contrast, are persistent (`PowerConfig/TST_*/` YAML, committed). This is
a defect in the equivalence flow, not a design choice.

**Fix: persistent, committed equivalence testbenches.**
- A committed directory `TstSchems/tb_equiv/` holds one bench per pair,
  `tb_<GATED>.v` (e.g. `tb_DG_JKES_4X2.v`), plus a sidecar YAML recording
  the stimulus (seed, change count, exact event times) so the bench is
  auditable without reading Verilog.
- `ff_equivalence.py` gains two modes, today's default unchanged:
  - `--save` — write the bench to `TstSchems/tb_equiv/tb_<GATED>.v`
    instead of the temp dir, then compile and run from there;
  - `--tb PATH` — compile and run a committed bench against the current
    models **without regenerating** (the re-assessment path after model
    edits). If `INIT_TIME` (TECH_DIG.inc) or `per_ps` (library.yml)
    changed since the bench was generated, the run refuses and requires
    regeneration instead of simulating a stale bench.
- Re-running after a model change is then
  `vy ff_equivalence.py --tb TstSchems/tb_equiv/tb_DG_JKES_4X2.v`.

**Revised success criteria for the equivalence check.** The existing
criterion ("data changes in both clock phases, never on an edge"; the
checklist step 3 wording) was authored by the agent in commit 9beab59,
never specified by the designer, and is invalid: it excludes the timing
conditions in which gated and ungated cells can actually differ, so it
cannot fail for the differences that matter, and it measures no margin.
The correct criteria, which apply to all digital circuits of flip-flops
and async gates:
1. **Proper functionality with zero errors under pre-defined timing
   cases** — inputs are settled to the correct value with enough margin
   before the active clock edge (they emulate the real drivers:
   same-library flip-flop outputs in the same clock domain), and outputs
   settle within a specified time after the clock edges.
2. **Margin** — the distance from failure: sweep the input-change time
   toward its limit and report the first failing case for each cell. For
   a gated twin, the margin difference against its ungated twin
   quantifies the real cost of the added gating delay.
- The pre-defined values (input settle margin before the edge, settling
  bound after it) do not yet exist for this library; they are to be
  derived from the real environment (upstream FF clock-to-Q plus
  routing) and **approved by the designer before any bench is built**.
- CLKB toggle counts remain a reported power property, not an
  equivalence criterion.
- Standing rule: verification criteria are derived from the circuit's
  environment and approved by the designer; agent-authored criteria are
  never treated as specifications.
- Regression: all six registered pairs re-run under the revised bench;
  margins recorded alongside the pair entries.

**Required properties of every verification** (designer rule,
2026-10-20). Each verification must have:
- a) a clearly defined definition of unacceptable failure;
- b) a figure-of-merit of how far from failure the simulations are;
- c) an approved (a) and (b) — approved before the verification runs;
- d) the results recorded in a table and reported at the end of the
  verification;
- e) repeatability: the same verification must be re-runnable in the
  future after changes to the flip-flops are made, without being
  regenerated each time (the persistent-bench design above is the
  mechanism for e).

The criteria in 1–2 above and this a–e rule are the standard every
verification in this flow — existing and to come — will be held against.
The current `ff_equivalence.py` check satisfies none of a–e as it stands
(no defined failure definition, no figure-of-merit, never approved, no
recorded table, no reusable bench).

**Implemented 2026-10-20.** The criteria are in `PowerConfig/verification.yml`
(approved by the designer; the verification clock period is 100 ps, as
`library.yml`'s calibration condition, and a node failing to settle 2 ps
before an edge fails -- set 2026-10-20 after 0.1 PER, 125 ps and 200 ps were
tried; speed is to be revisited). The figure of
merit is the designer's settling slack: for every change of any node,
slack = PER − (t mod PER), minimum over the run (`timing_slack.py`; from
the VCD in iVerilog, from ±10 % VDD band exits in SPICE).
`ff_equivalence.py --tc CASE --save` keeps `tb.v`, `stimulus.yml` and
`results.yml`; `--tb DIR` re-runs without regenerating and refuses if
PER, INIT_TIME or the criteria changed. `ff_spice_bench.py DIR` runs both
cells' calibration netlists (kept in `DIR/spice/`) under the same
stimulus and writes `spice/results_<CASE>.yml`. DG_TLDR_5X2/DG_TLDER_5X2
is the first pair; the regression of the other registered pairs is still
to do.
