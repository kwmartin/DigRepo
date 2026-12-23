# Adding a circuit to the flow: TST_CORDIC3, the two-stage sine and cosine generator - 2026-12-16

Taken through `docs/procedures/add_circuit.md`. Commands run from the CarrySave root; `vy` is the venv python.

## Circuit and bench

`TST_CORDIC3` (std28_lib km_tb_lib) = phase accumulator `ACCUM5` + `CORDIC5` (tables `LOOK_UP_X0C`, `LOOK_UP_Y0C`, quadrant logic,
rotation `CORDIC_R16`). Drawn by the designer; checked in 8 rounds, `docs/sch_review/CORDIC5/check.md`. Stimulus: SimLib
`Testbenches/TST_CORDIC3/VerilogSpecs/TST_CORDIC3.yml` (FRQ 0x020010000, 524 periods of 1000 ps).
Reference: `models/cordic/radix16_model.py`, explained in `docs/radix16_model.md`.

## Function

| Check | Result |
|---|---|
| iVerilog, drawing as saved, against the model, without flip-flop delay | CORDIC5 0 wrong of 4,028 phases; TST_CORDIC3 0 of 4,029 |
| The same with the flip-flop delay (`-gspecify`) | 0 and 0 wrong |
| YAML netlist (`vy tools/port_bench.py TST_CORDIC3`) against iVerilog | 524 periods, 0 differences |
| YAML netlist (Struct, Swift port) against the model, random and tone stimuli | 0 wrong of 995 each |
| Julia, Rust, Swift timing simulators against Python (`vy tools/tp_ports_check.py`) | 1,001 periods, 0 differences at relative 1e-9 |

X and Y come 5 clocks after ACM. All 2^20 phases were checked on `CORDIC_R16` alone, not on the whole generator.

## Timing and power (1000 ps, 0.8 V, 53 degrees C)

Stimuli `out/cordic_timing/generator_random.yml` (a new random FRQ each clock) and `generator_tone.yml` (FRQ = 41943 x 2^16), logs beside
them; reports `out/tp/tst_cordic3/` (those of the random run). 4,607 leaf cells, 252 of them flip-flops.

| Part | Shortest period (ps) |
|---|---|
| Rotation, stage 2 (`RX2`, `RY2`) | 395.9 |
| Rotation, stage 1 (`RX1`, `RY1`) | 379.9 |
| Rotation, angle (`RR`) | 346.9 |
| Accumulator | 235.4 |
| Tables | 118.8 |

Shortest period = latest data arrival - clock arrival + setup; for stage 2, 407.7 - 28.5 + 16.7. Computed with `stages()` of
`tools/cordic_timing.py` on the YAML netlist. Worst slacks in simulation at 1000 ps: setup 684.4 ps, hold 40.8 ps (`RB_21`, `RB_22`).

| Part | Random FRQ (uW) |
|---|---|
| CORDIC_R16 | 7,470 |
| LOOK_UP_Y0C, LOOK_UP_X0C | 638, 622 |
| ACCUM5 | 782 |
| Rest of CORDIC5, bench inputs | 584 |
| Total | 10,097 (constant FRQ: 9,242) |

Not included: glitches, slow input edges, SPICE. No spectrum was made; the outputs were compared with the model instead.

## Found on the way

`tools/v2struct.py` did not know `DG_INV1` (module of INV1_1X1), and took the symbol KM_INV_LNA, which carries the same MODEL: both fixed.
Not rechecked on an older bench: TST_INCA's schematic is newer than its last iVerilog run.
