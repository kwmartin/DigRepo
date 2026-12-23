# Generate-Propagate Adders (CLA1 … CLA24): Python characterization

Plan: `~/.claude/plans/i-would-like-to-rippling-beaver-of-d086818a-e0e1-4410-aa3d-bd4cbc75fdc8.md`
(steps 0–11, suggestions S1–S6). After each step, its result is recorded here.

## 1. Structure (from `~/.xschem/simulations/CLA16.spice`, derived from the devices)

- `CLA1`: `G = A·B` (AND2_2X1), `P = A+B` (OR2_2X1), and `S, CO` from a FADDR_3X2.
- `CLA2`: two CLA1. The carry ripples from bit 0 to bit 1 through the FADDR's carry output.
  - `G = G1 + P1·G0` (KM_NAB_C2_3X1 + INV2_1X1)
  - `P = P0·P1` (AND2_2X1)
  - `CO = G + CI·P0·P1` (KM_NA_BCD + INV2_1X1; the function is checked in step 2)
- `CLA4/8/16`: two halves. The upper half's `CI` is the lower half's `CO`.
  - `G = G1 + P1·G0`, `CO = G + P·CI` (KM_NAB_C2_3X1 + INV2_1X1 each)
  - `P = P0·P1` (one AND2_2X1, or two in CLA8/16)
- `KM_NAB_C2_3X1`: `OUT = ~(A·B + C)`, from its transistors.
- `CLA24` = CLA8 (bits 7:0) + CLA16 (bits 23:8), with INV6_1X1 inverters in its glue.
- The carry path from `CI` to `CO` is 2 gates at each level. The ripple is only inside a
  CLA2. The G/P tree is log-depth.

## 2. Gate data

`SimLib/TechCal/std28/gate_table.yml` holds every leaf cell. For each one it gives:

- the input widths;
- the leakage for each input state;
- for each transition, `dly_ps` and `e_diss_fJ` at load widths 0, 54 and 432.

`PowerConfig/block_timing.yml` does not have the CLA gates.

## 3. Decisions (designer, 2026-11-26)

- Delay: interpolate on the real load, and keep rise and fall apart. DLY1 is reported
  next to it.
- Inputs: each bit has its own arrival time.
- Power: leakage and energy per addition.
- Validation: SPICE on CLA8, then CLA24, within ±10%. The hierarchical result must equal
  the flat one exactly.

## 4. Step results

- Step 0 (this plan): done 2026-11-26.
- Step 1 (this plan): done 2026-11-26.
  - Command: `vy cla_char.py --step 1`. Code: `lib/cla_model.py` (`parse_spice`,
    `load_netlists`, `sch_children`). Settings: `cla_char.yaml`.
  - Netlist: `~/.xschem/simulations/CLA24.spice` (2026-11-26), with 19 cells: 9 leaves
    in gate_table, 6 hierarchical CLAs, and 4 transistor arrays inside the leaves.
  - Check: PASS. The instance counts of CLA1…CLA24 equal those of their `.sch` files.
  - `CLA16.spice` (2026-07-20) is stale. Its CLA cells differ only in instance names, but
    its leaf cells are older transistor-level versions (FADDR_3X2 was rebuilt from
    transistor arrays on 2026-08-25).
  - gate_table (characterized 2026-10-23 and 2026-11-21) is newer than those leaf cells.
    The 2026-11-25 schematic commit only removed `MODEL=` attributes.
  - From the devices: KM_NA_BCD is `OUT = ~(A + B·C·D)`. In CLA2 that is
    `CON = ~(G + CI·P0·P1)`. Its pin order against gate_table is checked in step 2.
- Step 2 (this plan): done 2026-11-26.
  - Command: `vy cla_char.py --step 2` (10 s). Code: `lib/cell_logic.py` and
    `lib/cla_model.py` (`flatten`, `simulate`).
  - Each leaf's truth table comes from three independent sources:
    - its transistors: `from_devices`, a switch-level evaluation of the flattened
      transistors;
    - its Verilog model: the symbol's `MODEL=` in `diglib28_vl.v`, run with iverilog in
      the session scratchpad;
    - gate_table: `out_levels` of every transition, matched by pin name.
  - All 7 leaves agree in all three sources, on every row:
    - AND2_2X1, OR2_2X1, INV2_1X1, INV6_1X1;
    - FADDR_3X2: `SUM = CIN^A^B`, `COUT = maj(CIN,A,B)`;
    - KM_NAB_C2_3X1: `~(A·B + C)`;
    - KM_NA_BCD: `~(A + B·C·D)`.

    So gate_table's pin names (for example KM_NAB_C2_3X1 listed as `[B, C, A]`) are the
    netlist's.
  - The Verilog ports pair with the `.subckt` pins by position, and their names are equal.
  - The CLA bit model is the flattened leaf gates, simulated bit-parallel with the
    truth tables from the transistors. It is compared with `TwoCmplt` arithmetic:
    `S + 2^n·CO = A + B + CI`, `G` = the carry out when `CI = 0`, and
    `P = AND_i (A_i | B_i)`.
    - All vectors for CLA1/2/4/8 (CLA8: 131072).
    - 100003 vectors for CLA16/24: 10⁵ random (seed 20261126) plus the full carry
      chains.
  - Result: PASS for all, with no errors.
  - Mutation checks:
    - Swapping KM_NAB_C2_3X1's A and C makes CLA4 fail on 191 of 512 vectors.
    - Flipping one gate_table `out_levels` value is caught.
- Step 3 (this plan): done 2026-11-26.
  - Command: `vy cla_char.py --step 3`, which writes `out/cla_models.yaml: step3`. Code:
    `cla_model.py` (`leaf_stats`, `complexity`, `logic_depth`).
  - Widths are `W·m` in F1 units. Each leaf's input widths computed this way equal
    gate_table's `widths` exactly. That confirms the convention (NF = 1 everywhere).
  - The recursive, memoized count equals a flat count of the flattened leaves.
  - Hand checks: CLA1 = 12 + 12 + 34 = 58 devices. CLA2 = 2·58 + 12 + 8 + 6 + 8 = 150
    devices, with width 2·783 + 162 + 108 + 288 + 192 = 2316.
  - Depth counts *leaf cells* on the longest path (unit delay). AND2 and OR2 are two
    stages inside.

    | cell | leaf cells | devices | width (F1) | depth S (bit) | CO | G | P | CI→S | CI→CO |
    |---|---|---|---|---|---|---|---|---|---|
    | CLA1 | 3 | 58 | 783 | 1 | 1 | 1 | 1 | 1 | 1 |
    | CLA2 | 11 | 150 | 2316 | 2 (S[1]) | 5 | 3 | 2 | 2 | 2 |
    | CLA4 | 27 | 332 | 5478 | 7 (S[3]) | 7 | 5 | 3 | 4 | 2 |
    | CLA8 | 60 | 708 | 11964 | 11 (S[7]) | 9 | 7 | 4 | 6 | 2 |
    | CLA16 | 126 | 1460 | 24936 | 15 (S[15]) | 11 | 9 | 5 | 8 | 2 |
    | CLA24 | 192 | 2228 | 38124 | 17 (S[23]) | 13 | 11 | 6 | 10 | 2 |

  - Each doubling adds 4 to the depth to the MSB of S and 2 to CO's depth, while CI→CO
    stays 2. The area is about 1590 F1 of width per bit.
- Step 4 (this plan): done 2026-11-26.
  - Command: `vy cla_char.py --step 4`, which writes `out/cla_models.yaml: step4`. Code:
    `lib/cell_models.py` (`Gate.delay`, `arcs`, `unate`, `dly1`).
  - An arc is `(input, edge) → (output, edge)` from the single-input transitions. Its
    delay at a load (the input width driven) is the slowest side-input state's `dly_ps`,
    interpolated piecewise-linearly over widths 0, 54 and 432 (linear past 432).
  - Check: `Gate.dly1` equals `sta_margin.gate_arcs` (run in SimLib, read-only, in its own
    process) for every arc of the 7 leaves. PASS. Every curve rises with load.
  - Rise and fall differ a lot, so DLY1 (the worst of the two) over-estimates chains.
    At load 54, KM_NAB_C2_3X1 A→OUT is 3.93 ps with the output rising and 8.00 ps with
    it falling. KM_NA_BCD D→OUT is 5.35 against 12.83 ps.
  - FADDR_3X2's SUM is non-unate. Its inverting arcs (A→SUM, A rising, SUM falling:
    23.63 ps) are as slow as COUT, and its non-inverting ones are about 16 ps. So SUM
    probably follows the internal ~COUT node (the mirror-adder form). CIN→COUT is about
    22 ps, the largest delay in the cell.
- Step 5 (this plan): done 2026-11-26.
  - Command: `vy cla_char.py --step 5` (0.6 s), which writes `out/cla_models.yaml: step5`.
    Code: `lib/cla_sta.py`.
    - `flat_sta` / `trace`: on the flattened leaves.
    - `Hier.model`: an abstract model per cell and output-load context,
      `{(in, edge): {(out, edge): delay}}`, built from the children's models only.
      `apply_model` turns arrival times at the inputs into arrival times at the outputs.
  - Loads: the sum of the gate_table input widths on each net, plus width 54 (one
    INV2_1X1) on every CLA output. No wiring yet.
  - Check: hierarchical = flat within 0.01 ps for CLA1…CLA24, in both modes, with all
    inputs at 0 and in 5 cases with random arrivals per pin and edge (0–60 ps). PASS.

    Values are in ps, with every input at 0, after the step 6 `dly_out_ps` fix.
    "Calibrated" uses the step 6 factors. "CI slack" is how late CI may arrive before
    the worst output gets later.

    | cell | worst (rise/fall) | calibrated | DLY1 | CO | CO calibrated | G | P | CI→S | CI→CO | CI slack |
    |---|---|---|---|---|---|---|---|---|---|---|
    | CLA1 | S f 23.63 | 22.74 | 23.63 | 14.46 | 13.25 | 8.38 | 7.89 | 21.96 | 12.89 | 1.67 |
    | CLA2 | S[1] f 36.95 | 34.87 | 45.59 | 33.08 | 30.52 | 21.75 | 17.85 | 34.94 | 14.45 | 2.00 |
    | CLA4 | S[3] f 70.70 | 66.04 | 76.43 | 42.68 | 39.33 | 35.36 | 29.81 | 45.07 | 10.97 | 25.62 |
    | CLA8 | S[7] f 98.02 | 91.37 | 99.67 | 56.29 | 51.92 | 48.98 | 40.99 | 56.31 | 10.97 | 41.71 |
    | CLA16 | S[15] f 127.72 | 118.87 | 123.44 | 69.91 | 64.51 | 62.59 | 52.17 | 69.47 | 10.97 | 58.25 |
    | CLA24 | S[23] f 145.65 | 135.49 | 135.32 | 80.04 | 74.14 | 72.12 | 63.34 | 84.56 | 12.83 | 61.09 |

  - Uncalibrated STA (rise/fall) against DLY1:
    - DLY1 is pessimistic for small CLAs, because it uses the latest-output `dly_ps` (for
      FADDR, SUM's delay is also given for COUT).
    - From CLA16 up DLY1 is *optimistic* (CLA24 −7%). The carry nets drive far more than
      width 54. For example, `XADDR0/XINV3` (C0 into the CLA16) takes 9.92 ps where
      INV2_1X1 at load 54 takes 2.96 ps.
    - The two errors happen to cancel in CLA24: DLY1 135.3 against calibrated 135.5.
  - Critical path of CLA24 (145.65 ps uncalibrated):
    - the P/G of bit 1;
    - the G tree up through CLA2, CLA4 and CLA8;
    - the carry across the levels (C0 → CLA16 → CLA8 → CLA4: NAB_C2+INV per level);
    - the lookahead into the last CLA2 (KM_NA_BCD+INV);
    - the ripple through that CLA2's two FADDRs (CIN→COUT 13.5 + CIN→SUM 21.9 ps, 24%).
  - Seen on the way: CLA16.sch names an instance `CAL8_0` (a typo for CLA8_0; cosmetic).
- Step 6 (this plan): done 2026-11-26, with calibration (designer's choice).
  - Command: `vy cla_char.py --step 6`, run in the background. It writes the decks to the
    scratchpad (`step6_CLA8_<time>/`).
  - Each deck takes the header (models, params, IDL_INV1) of gate_table's own deck and
    the subcircuits from `CLA24.spice`. Each input has an IDL_INV1 driver with
    `k = 2·width/108`, and each output a capacitor `c_w·54`.
  - Each test changes one input bit and measures the 50%–50% delay to S[7] and CO. The STA
    number compared is the hierarchical model's arc delay.
  - First run: 3 of 12 within 10%. The diagnosis measured the SPICE crossing of every
    net on the traced path (`scratchpad/diag6.py`).
    - The gap was **FADDR_3X2 CIN→COUT: 22.4 ps in gate_table, 12.0 ps in SPICE**.
    - Cause: gate_table's `dly_ps` is the *latest of the switching outputs*
      (`SimLib/gate_line.py:390`). For FADDR that is SUM's delay, also given for COUT.
      Each output's own delay is in `dly_out_ps`.
    - Fixed in `cell_models.py`. The arc curves now use `dly_out_ps`. DLY1 keeps
      `dly_ps`, to stay identical to sta_margin.
    - Effect: CLA8 106.9 → 98.0 ps, CLA24 154.6 → 145.7 ps.
    - **`sta_margin.gate_arcs` has the same pessimism** for multi-output cells. That is a
      SimLib change, for the designer.
  - Second run: 6 of 12 within 10%.

    | test | arc | SPICE | STA | error |
    |---|---|---|---|---|
    | crit_rise | B[1] r → S[7] f | 91.08 | 98.02 | +7.6% |
    | crit_rise | B[1] r → CO r | 52.98 | 56.29 | +6.3% |
    | crit_fall | B[1] f → S[7] r | 76.02 | 87.20 | +14.7% |
    | crit_fall | B[1] f → CO f | 40.71 | 48.43 | +19.0% |
    | ci_rise | CI r → S[7] f | 62.06 | 65.50 | +5.5% |
    | ci_rise | CI r → CO r | 10.63 | 10.97 | +3.1% |
    | ci_fall | CI f → S[7] r | 50.54 | 56.31 | +11.4% |
    | ci_fall | CI f → CO f | 6.83 | 7.81 | +14.3% |
    | gen0_rise | B[0] r → S[7] f | 89.73 | 97.32 | +8.5% |
    | gen0_rise | B[0] r → CO r | 51.58 | 55.59 | +7.8% |
    | gen0_fall | B[0] f → S[7] r | 72.70 | 83.33 | +14.6% |
    | gen0_fall | B[0] f → CO f | 37.29 | 44.56 | +19.5% |

  - STA is never optimistic (+3% to +20%).
  - Second diagnosis (`scratchpad/diag6b.py`): stage by stage, with the delay at the
    vector's actual side-input state.
    - The side-input state explains only 1–2 ps per path.
    - The rest is **INV2_1X1 with its output falling, about 25% slower in STA**, even at
      equal load. At CO (capacitor `c_w·54`, as in gate_table) it is 3.88 against 2.91 ps.
      At C0 (width 225) it is 7.31 against 5.26 ps.
    - Cause: the **input slope**. In the CLA these inverters are driven by KM_NAB_C2_3X1
      (m = 4), which is much sharper than gate_table's IDL_INV1 driver (k = 1).
      gate_table has no input-slope dimension and no output slope, so the model can't
      follow it.
  - Decision (designer, 2026-11-26): calibrate on CLA8, then validate on CLA24 without
    retuning.
  - How the calibration works:
    - Step 6 measures, in SPICE, every net on each traced STA path. Each stage is measured
      on its own, so global rule 3 (the data can separate the unknowns) holds.
    - One factor per (gate, output edge) is the median of SPICE stage / STA stage. It is
      written to `out/cla_calibration.yaml`.
    - `cla_sta.Mode(scale=...)` applies it in rise/fall mode only. DLY1 is unchanged.
  - The factors:
    - INV2_1X1 f 0.763 (15 stages, 0.69–0.83). This is the input-slope effect.
    - INV2_1X1 r 0.935.
    - KM_NAB_C2_3X1 f/r 0.918 / 0.938 (12 stages each).
    - FADDR_3X2 f/r 0.963 / 0.917 (6 stages).
    - KM_NA_BCD 0.93 (3 stages).
    - AND2_2X1 and OR2_2X1 0.91–0.95, from **1 stage each**.
    - INV6_1X1: none, so factor 1.
  - Step 6 result, in sample: 12 of 12 within 10% (−4.8% to +1.6%). Uncalibrated it was
    +3.1% to +19.5%.
- Step 7 (this plan): done 2026-11-26. PASS.
  - Command: `vy cla_char.py --step 7`, run in the background, with decks in
    `scratchpad/step7_CLA24_<time>/`.
  - CLA24 is the top level of `CLA24.spice`. The deck writes a `.subckt` for it from the
    parsed body (`cla_model.cell_subckt`).
  - 8 tests, 16 delays: the step 6 kinds of vector, plus a generate at bit 8 that enters
    through CLA24's own glue (INV6_1X1, uncalibrated).
  - Result: **16 of 16 within 10%: −3.2% to +4.6%** with the CLA8 calibration.
    Uncalibrated: +4.1% to +19.7%.

    | test | arc | SPICE | STA | calibrated |
    |---|---|---|---|---|
    | crit_rise | B[1] r → S[23] f | 137.30 | 145.65 (+6.1%) | 135.49 (−1.3%) |
    | crit_fall | B[1] f → S[23] r | 108.62 | 126.02 (+16.0%) | 108.61 (−0.0%) |
    | ci_rise | CI r → S[23] f | 95.32 | 99.52 (+4.4%) | 92.94 (−2.5%) |
    | ci_fall | CI f → CO f | 7.70 | 8.35 (+8.4%) | 8.01 (+4.0%) |
    | gen8_fall | B[8] f → CO f | 54.43 | 65.16 (+19.7%) | 56.96 (+4.6%) |

    (Full list: `out/cla_models.yaml: step7`.)
  - The calibrated STA can be a few % optimistic (down to −3.2%). Timing sign-off should
    keep a margin, such as `sta_settings.yml`'s `kmargin`.
  - Limits:
    - The factors fit these drivers and loads: gate-driven inverters, and outputs loaded
      with width 54.
    - CLAs driven by much weaker or stronger cells, or with wiring, are not yet covered.
    - The proper fix is input slope in gate_table, a SimLib change (option 3 of the step
      6 question).
- Step 8 (this plan): done 2026-11-26. PASS.
  - Command: `vy cla_char.py --step 8` (3.5 s), which writes `out/cla_models.yaml: step8`.
  - Method: each gate's input state comes from the bit model, and its `leakage_nW` is
    looked up in gate_table (key in gate_table's input order). This was run on 10⁴
    random operands (seed 20261126), plus the all-zero vector, the all-one vector and
    the full carry chains.
  - Conditions: gate_table's, that is VDD 0.8 V, 53 °C, and gates simulated alone with
    driven inputs.
  - Check: for all 8 CLA1 states, a hand sum from `G=A&B`, `P=A|B` and the FADDR state
    matches the model. That sum is written out without the netlist or the simulator.
    For example, state 000 is 241.3 + 346.4 + 537.5 = 1125.3 nW.

    | cell | mean µW | µW/bit | min | max (sampled) | bound (every gate at worst) |
    |---|---|---|---|---|---|
    | CLA1 | 1.137 | 1.137 | 1.078 | 1.262 | 1.515 |
    | CLA2 | 3.152 | 1.576 | 2.851 | 3.494 | 4.609 |
    | CLA4 | 7.087 | 1.772 | 6.409 | 8.037 | 10.624 |
    | CLA8 | 15.173 | 1.897 | 13.855 | 17.649 | 23.180 |
    | CLA16 | 31.277 | 1.955 | 29.028 | 36.873 | 48.291 |
    | CLA24 | 47.959 | 1.998 | 44.829 | 56.677 | 74.342 |

  - CLA24 by cell, in µW:

    | cell | AND2_2X1 | FADDR_3X2 | INV2_1X1 | OR2_2X1 | KM_NAB_C2_3X1 | KM_NA_BCD | INV6_1X1 |
    |---|---|---|---|---|---|---|---|
    | µW | 17.83 | 13.40 | 6.67 | 5.88 | 2.30 | 1.02 | 0.86 |

    **The 52 AND2_2X1s leak the most (37%), more than the 24 FADDRs.** They are the
    bit-level G, the P chain, and the P duplicated in CLA8/16/24. A NAND-based G/P (the
    AOIs take inverted inputs) would remove the inverters. That is a design idea for
    step 10.
  - "max" is over the samples only. The true worst state is between it and the bound.
- Step 9 (this plan): done 2026-11-26. PASS.
  - Command: `vy cla_char.py --step 9`, run in the background. It writes
    `out/cla_models.yaml: step9`. Code: `lib/cla_energy.py` (`EventSim`).
  - Method: an event-driven simulation with the calibrated step 6 delays.
    - Each output has the delay of the transition itself (`dly_out_ps` at the real load).
      The delay is inertial, so a glitch shorter than the gate delay is dropped.
    - Each gate input change (simultaneous ones together) is one gate_table transition,
      with dynamic energy ½·`c_fF`·VDD².
    - `c_fF` is leakage-free: `e_diss_fJ` = ½·c·V² plus the gate's leakage over the
      100 ps deck period (INV2_1X1: 0.2857 = 0.2640 + 0.0217 fJ).
    - Leakage is added separately: step 8's per-state leakage × the time in that state.
  - Checks:
    - Every settled sum equals the bit model.
    - Every CLA settles within the 300 ps period.
    - No transition was missing from gate_table.

    | cell | dynamic fJ/add | fJ/bit | leakage fJ/add at 300 ps | toggles timed/zero-delay |
    |---|---|---|---|---|
    | CLA1 | 2.39 | 2.39 | 0.34 | 1.000 |
    | CLA2 | 7.82 | 3.91 | 0.95 | 1.027 |
    | CLA4 | 19.52 | 4.88 | 2.13 | 1.084 |
    | CLA8 | 43.40 | 5.42 | 4.56 | 1.128 |
    | CLA16 | 91.45 | 5.72 | 9.39 | 1.150 |
    | CLA24 | 139.28 | 5.80 | 14.39 | 1.156 |

    The averages are over 2000 random additions (seed 20261126). Leakage scales with the
    period. "Toggles timed/zero-delay" is the extra toggling from glitches: 16% in CLA24.
  - CLA24 by cell, in fJ/add:

    | cell | FADDR_3X2 | AND2_2X1 | INV2_1X1 | OR2_2X1 | KM_NAB_C2_3X1 | KM_NA_BCD | INV6_1X1 |
    |---|---|---|---|---|---|---|---|
    | fJ/add | 55.9 | 32.2 | 24.1 | 16.1 | 5.5 | 3.8 | 1.6 |

    The AND2s are second here too.
  - SPICE check, CLA8:
    - 4 closed cycles `v0 → v1 … v5 → v0`, so stored energy cancels (global rule 1).
    - Period 300 ps, the same drivers and loads as step 6.
    - Compared: energy from the DUT's own VDD (the drivers have their own VDDI) against
      Python dynamic + leakage.

    | deck | SPICE fJ | Python fJ | of which dynamic + leakage | error |
    |---|---|---|---|---|
    | 0 | 338.6 | 353.0 | 320.5 + 32.5 | +4.2% |
    | 1 | 251.7 | 254.6 | 222.5 + 32.1 | +1.1% |
    | 2 | 293.2 | 295.2 | 262.9 + 32.4 | +0.7% |
    | 3 | 259.2 | 278.4 | 246.7 + 31.7 | +7.4% |
    | all | 1142.7 | 1181.2 | | +3.4% |

  - Limits:
    - Only 24 additions were checked in SPICE, on CLA8 only.
    - The input pins' energy comes from the drivers and is not counted.
    - FADDR's energy is interpolated at the mean of its two output loads.

### Step 10: a generator for any width (2026-11-26) — PASS

- `lib/cla_gen.py`: `cla_build(cells, n, split, inv_cell, pdup)` builds `GCLAn` from the
  section 1 rules.
  - Default split: half for a power of 2, else `n − 2^⌊log2 n⌋` low (CLA24: 8 + 16).
  - Default inverter: INV6_1X1 above 16 bits, else INV2_1X1.
  - A second P AND2 above 4 bits.
  - Sub-blocks always use the defaults.
- Rebuild check: GCLA1…GCLA24 have the same leaves, devices and width as the drawn
  CLA1…CLA24. Their STA differs by 0 ps (rise/fall and DLY1, 12 cases each).
- Function: every generated cell gives `A+B+CI`, G and P correctly. That is 13 widths and
  99 sweep cells, each on 20000 random additions plus carry chains (exhaustive up to 8 bits).
- Widths (calibrated delay = latest S or CO, all inputs at 0 ps, loads 54):

  | n | delay ps | CO ps | devices | width | leakage µW | dynamic fJ/add |
  |---|---|---|---|---|---|---|
  | 4 | 66.1 | 39.3 | 332 | 5478 | 7.09 | 19.6 |
  | 8 | 91.4 | 51.9 | 708 | 11964 | 15.18 | 43.3 |
  | 12 | 106.3 | 61.2 | 1084 | 18450 | 23.22 | 67.4 |
  | 16 | 118.9 | 64.5 | 1460 | 24936 | 31.29 | 92.1 |
  | 20 | 122.9 | 74.1 | 1852 | 31638 | 39.89 | 116.8 |
  | 24 | 135.5 | 74.1 | 2228 | 38124 | 47.97 | 141.0 |
  | 32 | 148.1 | 78.7 | 2980 | 51096 | 64.08 | 188.2 |

  All 13 widths are in `out/cla_models.yaml` (`step10`).
- Fit in the `cost_metrics.yaml` form, for widths 4…32:
  - delay = 4.63 + 26.25·⌈log2 w⌉ ps. The residuals are −17…+12 ps, because a width just
    above a power of 2 (5, 10, 20) costs nothing extra: its small block is fast.
  - width = −748 + 1540.9·w + 15.8·w·⌈log2 w⌉. The residuals are within ±1.2 %.
- Split sweep (top-level split only, calibrated):
  - With all inputs at 0 ps, the large block should be the low one: 20 + 4 for 24 bits gives
    124.2 ps, against 135.5 ps for the drawn 8 + 16 (−8 %). For 32 bits, 24 + 8 gives 138.2
    against 148.1 ps for 16 + 16.
  - With LSBs arriving first (4 ps/bit), the split hardly matters.
  - With MSBs first, or a hump in the middle bits (a multiplier's last CSA row), the best
    split is 6…15 % faster than the default. `out/cla_models.yaml` (`step10: sweep`) lists the
    three fastest splits for each profile.
