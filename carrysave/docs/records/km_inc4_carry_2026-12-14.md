# KM_INC4 carry-out and the four incrementers of TST_INCA (2026-12-14)

TST_INCA (`SIMLIB/dsp/ported/tst_inca/tst_inca.yml`) holds four 16-bit incrementers with outputs S, SB, SC and SD.
Its stimulus is 0xFFFF + 1 and back, so the carry runs through all 16 bits (the worst case). The question (designer):
why do the four have such different delays? Incrementer carries behave like adder carries, so the answer carries
over to adders.

## Method

- Critical paths: from the timed simulation's per-net change times (`out/arch/tst_inca/net_changes.json`,
  "Arch Sim + Timing", `docs/procedures/timing_power.md` rule 9b), each output's last-settling bit traced back to
  INC[0] through the input that changed last at each gate. Times in ps after INC[0] changes at t = 0, period 1.
- Stage delays: SimLib `TechCal/std28/gate_table.yml` at each net's load (`lib/tp_cells.py` `Gate.delay_ps`),
  C_L = 1.6 x the sinks' input pins (0.6 = wiring, timing_power.md rule 4); pin capacitances SPICE-measured
  (SimLib `PowerConfig/_cell_capacitances.yml`) except NOR2_3X1's (gate-table width x c_w, 0.921 fF).
- Scripts: `tools/km_inc/inc_paths.py` (the path trace) and `tools/km_inc/inc4_sta.py` (the hand STA of KM_INC4's CI -> CO); the hand STA gave the old
  circuit's simulated 43.5 ps exactly.

## Result 1: the architecture sets how many block carry-outs are in series

| Output | Architecture | Block carry-outs in series | Old KM_INC4 | New KM_INC4 |
|---|---|---|---|---|
| SB | ripple of four KM_INC4 (INC_2 -> INC_5) | 3 | 160.6 ps | 97.3 ps |
| S | two KM_INC8; AND0 gives the upper one its carry directly (skip) | 1 + AND2_2X1 | 91.8 ps | 70.1 ps |
| SC, SD | every block's carry-in from its own AND gate, in parallel | 1 | 73.6 ps | 52.4 ps |

Delay ~ (block carry-outs in series) x (one block's carry-out delay) + about 30 ps for the last block's
NAND3 -> MXN3. This is ripple against carry-skip against carry-lookahead/prefix.

## Result 2: one undersized gate set the block's carry-out delay

Old KM_INC4 carry-out: NAND4 (NAND1_3X1, the minimum 3-input NAND) -> INV0 (INV8_1X1) -> CO.
- NAND1_3X1 driving the INV8 input: 40.2 ps of the block's 43.5 ps (92 %); C_L = 1.6 x 3.663 fF = 5.86 fF; load
  ratio = 5.86 / 0.316 fF (its A pin) = 18.6, against 4 (`~/.claude/CLAUDE.md` design rule 3).

New KM_INC4 (designer, std28_lib 7b339885): NAND6, NAND7 (NAND2_2X1) give not(A0 A1), not(A2 A3); NOR0 (NOR2_3X1)
of those and CIN (the existing INV1, INV4_1X1, of CI) = CI A0 A1 A2 A3; BUF0 (BUF8_1X1) drives CO.

| CI rising (the slow edge) | Stages | CI -> CO |
|---|---|---|
| Old | NAND1_3X1 40.2 + INV8_1X1 3.4 | 43.5 ps |
| New | INV4_1X1 5.7 (C_L 4.81 fF) + NOR2_3X1 7.2 (1.46 fF) + BUF8_1X1 9.5 (4.59 fF) | 22.4 ps |

The hand estimate (43.5 - 22.4 = 21.1 ps saved per carry-out) predicted SB 97.3, S 70.7, SC/SD 52.5 ps; the timed
simulation of the new circuit gave 97.3, 70.1 and 52.4 ps.

## Open

- Recommended next changes (sum-select NAND upsizing, KM_INC8 direct carry-in), with estimates:
  `docs/designs/km_inc_carry_changes.md`. Scripts: `tools/km_inc/inc_paths.py`, `tools/km_inc/inc4_sta.py`.

- Without BUF0 (NOR0 driving CO, load ratio 4.59 / 0.921 = 5.0), the estimate is 20.4 ps (5.7 + 14.7) and the
  BUF8_1X1's 3.86 fJ per carry-out change is saved; NOR2_3X1 then spends 1.85 fJ at CO's load. 9 % faster, under
  design rule 2's 10 %, so the case rests on lower power. Not tried; superseded if the NANDs are upsized (keep BUF0 then:
  `docs/designs/km_inc_carry_changes.md` change 2).

## General principles

1. Carry delay = block carry-outs in series x one block's carry-out delay: take blocks off the path (skip,
   lookahead, parallel carry-in) before tuning gates.
2. A block's carry-out delay is set by its worst load ratio, not by its gate count: one minimum-size gate driving
   a large inverter was 92 % of it, and fixing it helps every architecture, the ripple most (once per block).
