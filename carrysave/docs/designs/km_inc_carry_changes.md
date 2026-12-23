# Faster incrementer carry: recommended changes to KM_INC4 and KM_INC8 (2026-12-14)

To be made by hand in xschem by the designer. Background and measured results: `docs/records/km_inc4_carry_2026-12-14.md`.
Read `docs/procedures/xschem_drawing.md` before drawing. Note the convention (Claude's memory, "new cells swap in"):
a changed cell normally becomes a new numbered cell (e.g. KM_INC4B) and the old one is left alone; KM_INC4 itself was
edited in place on 2026-12-14, so choose per change.

All delays below are **estimates** from the gate table (SimLib `TechCal/std28/gate_table.yml`, `lib/tp_cells.py`
`Gate.delay_ps`), rising edge (the slow one), at C_L = 1.6 x the sinks' input pins (0.6 = wiring,
`docs/procedures/timing_power.md` rule 4); pin capacitances from SimLib `PowerConfig/_cell_capacitances.yml`.
Scripts: `vy tools/km_inc/inc4_sta.py` (the KM_INC4 stage estimates; the old circuit gave the simulated 43.5 ps
exactly) and `vy tools/km_inc/inc_paths.py 1` (traces each output's critical path in the last timed run of TST_INCA,
`out/arch/tst_inca/net_changes.json`). Load ratio = net load / input capacitance of the driving gate (design rule 3:
at most 4).

## Where the time goes now (simulated, 13:46 run, new KM_INC4)

SC and SD 52.4 ps = INC -> one block carry-out inside the lowest KM_INC8 (22.4) -> the last block's NAND3 -> MXN3
(NAND3 25.5 + MXN3 4.5). SB 97.3 = 3 carry-outs + NAND3 -> MXN3. S 70.1 = AND0 12.0 + carry-out + NAND3 -> MXN3.

## Change 1 (KM_INC4): upsize the three sum-select NANDs - largest single gain

NAND3 (NAND1_3X1, inputs CI, N291, N242) drives MXN3's S pin: C_L = 1.6 x 2.088 = 3.34 fF, load ratio
3.34 / 0.316 = 10.6. NAND1 and NAND2 (NAND1_2X1, input CI) drive MXN1's and MXN2's S pins: ratio 3.34 / 0.362 = 9.2.

| Gate | Now | Proposed | Delay to MXN S (3.34 fF) | Load ratio |
|---|---|---|---|---|
| NAND3 | NAND1_3X1 | NAND2_3X1 | 25.5 -> 14.7 ps | 10.6 -> 5.3 |
| NAND1, NAND2 | NAND1_2X1 | NAND2_2X1 | 17.9 -> 10.5 ps | 9.2 -> 4.6 |

Same pins, same function: swap the symbol only. Cost: CI's load rises from 4.59 to 6.26 fF
(1.6 x (1.831 INV4 + 2 x 0.724 + 0.631)), so the driver of CI slows a little: BUF8_1X1 9.5 -> 10.1 ps (a block
carry-out 22.4 -> 23.0 ps), a top-level AND2_2X1 12.0 -> 13.8 ps.

## Change 2 (KM_INC4): keep BUF0 (do NOT remove it) if change 1 is made

Without change 1, removing BUF0 (NOR0 driving CO) gave 20.4 ps against 22.4. With change 1's larger CI load,
NOR2_3X1 alone takes 18.7 ps: 5.7 + 18.7 = 24.4 ps against 5.7 + 7.2 + 10.1 = 23.0 ps with BUF0. Keep it.

## Change 3 (KM_INC8): give the upper KM_INC4 its carry directly - removes the 8-bit ripple

KM_INC8 (`km_lib/sch/KM_INC8.sch`): INC_0 (bits 3:0) gets INC; INC_1 (bits 7:4) gets INC_0's CO (CO0), so the carry
ripples through INC_0. Instead: add an AND2_2X1 with A = INC, B = P0 (the existing INV0 output, INC_0's propagate),
output to INC_1's CI; leave CO0 unconnected (or drop it). KM_INC8's CO (INC_1's CO = INC.P0.P1) and PN are unchanged.
This is what the top level of SC/SD already does for the blocks above bit 7 (AND1, AND2 with P[7:0], P[11:0]).

## Estimated effect (change 1 + 2, then + 3)

| Output | Now (simulated) | Changes 1+2 | Changes 1+2+3 | Path after 1+2+3 |
|---|---|---|---|---|
| SC, SD | 52.4 ps | 23.0 + 14.7 + 4.5 = 42.2 | 13.8 + 14.7 + 4.5 = 33.0 | AND (13.8) -> NAND2_3X1 -> MXN |
| S | 70.1 | 13.8 + 23.0 + 14.7 + 10.2 = 61.7 | 13.8 + 13.8 + 14.7 + 10.2 = 52.5 | AND0 -> KM_INC8's new AND -> NAND -> MXN (10.2: S is the bench output, 1.46 fF load) |
| SB | 97.3 | 3 x 23.0 + 14.7 + 4.5 = 88.2 | 88.2 (no KM_INC8) | 3 carry-outs |

Each term is a stage delay from the tables above; 4.5 and 10.2 ps are MXN3's simulated delays (SC unloaded, S loaded).
The estimates assume the critical path stays as named; confirm by simulation.

## After each change

1. Save the schematic; the Sim UI's Arch Sim + Timing on TST_INCA re-netlists, re-ports (the `inc` models of
   KM_INC4/KM_INC8 are re-certified against their gates) and times it.
2. `vy tools/km_inc/inc_paths.py 1` (CarrySave root) prints each output's new critical path; compare with the table.
3. Add the measured values to `docs/records/km_inc4_carry_2026-12-14.md`.

## CLA24 checked the same way (2026-12-14): no sizing change recommended

`vy tools/km_inc/cell_sta.py km_lib/sym/CLA24.sym` (static timing of one cell from its schematic, expanded by
`lib/tp_expand.py`; each gate's slowest gate-table delay at its load, all inputs at t = 0): 192 gates, worst output
S[23] at 192.7 ps through 17 stages: the generate tree up three levels (to G0, 67.0 ps), the carry down (to
XADDR1/XCLA8_1/C0, 129.3 ps), then the last 2-bit block: KM_NA_BCD 17.9, INV2 5.7, and a ripple through two
FADDR_3X2 (carry 15.5, sum 24.3). Most stages are at load ratio <= 5 (KM_NAB_C2_3X1 drives 1.46 fF from 1.27 fF
inputs); three INV2_1X1 are at 7-9 (C0 8.52 fF ratio 9.3; XADDR1/C0 6.48 fF, 7.1), but INV4_1X1 in their place
saves only 23.1 -> 20.7 and 20.8 -> 19.5 ps, 3.7 ps of 192.7 (2 %), under design rule 2's 10 %. The only larger
item is structural: the FADDR_3X2 ripple at the bottom (39.8 ps, 21 %); a lookahead carry into the last bit (one
KM_NAB gate from that block's G/P, as change 3 does for KM_INC8) would remove the 15.5 ps carry stage. Not
estimated further: the registers around CLA24 have large setup slack (FILTER_3E worst 1173.8 ps at 2500 ps,
`docs/procedures/timing_power.md` rule 1), so by design rule 1 (power first) speed is not needed there now.
