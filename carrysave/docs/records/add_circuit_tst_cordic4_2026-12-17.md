# Adding a circuit to the flow: TST_CORDIC4, the 24-bit sine and cosine generator - 2026-12-17

Step 6 of `~/.claude/plans/cordic24-schematics.md`, through `docs/procedures/add_circuit.md`. Commands run from the CarrySave root; `vy` is
the venv python. One-page specification: `docs/specs/sine_cosine_generator_24bit_spec.md` (and `.pdf`).

## Circuit and bench

`TST_CORDIC4` (std28_lib km_tb_lib) holds one cell, `CORDIC_24` = phase accumulator `ACCUM6` + `CORDIC6` (tables `LOOK_UP_X0C24`,
`LOOK_UP_Y0C24`, quadrant logic, rotation `CORDIC_R16B`). 24 phase bits, X and Y 24 bits. Drawn by Claude from the designer's 20-bit drawings;
check records `docs/sch_review/CORDIC6/check.md` and `docs/sch_review/CORDIC_R16B/check.md`. Stimulus: SimLib
`Testbenches/TST_CORDIC4/VerilogSpecs/TST_CORDIC4.yml` (FRQ 0x020010000, 524 periods of 1000 ps).
Reference: `models/cordic/radix16b_model.py`, explained in `docs/radix16b_model.md`.
Netlist made from the drawings: `dsp/ported/tst_cordic4/` (by `vy tools/port_bench.py TST_CORDIC4`), master in SimLib `dsp/ported/tst_cordic4/`.

## Function

| Check | Result |
|---|---|
| iVerilog, drawings at every level, against the model, random and constant FRQ, without and with the flip-flop delay | 0 wrong of 4,993 clocks in each of 4 runs |
| Netlist (`tools/port_bench.py`) against iVerilog, the bench's own stimulus | 524 periods, 0 differences |
| Netlist against the model, a new random FRQ each clock (`vy tools/cordic24_check.py`) | 0 of 19,993 clocks |
| The drawn rotation CORDIC_R16B against the model, registers as wires (`--all`) | 0 of 16,777,216 phases |
| Swift, Julia, Rust functional simulators against Python, every top net, constant and random FRQ | 524 and 500 periods, 0 differences |
| Julia, Rust, Swift timing and power simulators against Python (`vy tools/tp_ports_check.py`) | 1,001 periods, 0 differences at relative 1e-9, also in 2,168,772 net changes |

## Timing and power (1000 ps, 0.8 V, 53 degrees C), beside the trial netlist and the 20-bit generator

The trial netlist is `dsp/cordic/tst_cordic4.yml`, written by hand before the drawings. Shortest period = latest data arrival - clock arrival +
setup; for stage 2, 408.8 - 29.9 + 16.7. Registers to registers, no input arrival time. `stages()` of `tools/cordic_timing.py`.

| Shortest period (ps) | TST_CORDIC3 (20 bits) | TST_CORDIC4, trial | TST_CORDIC4, drawn |
|---|---|---|---|
| Rotation, stage 2 (`RX2`, `RY2`): sets the clock | 395.9 | 395.6 | 395.6 |
| Rotation, stage 1 (`RX1`, `RY1`) | 379.9 | - | 379.0 |
| Rotation, angle (`RR`) | 346.9 | - | 360.5 |
| Accumulator | 235.4 | - | 235.5 |
| Tables | 118.8 | - | 119.7 |

| Power (uW) | TST_CORDIC3 (20 bits) | TST_CORDIC4, trial | TST_CORDIC4, drawn |
|---|---|---|---|
| A new random FRQ each clock (`generator24_random`) | 10,061 | 11,152 | 11,152 |
| Output at 0.12346 of the clock (`generator24_tone`) | 10,281 | 11,509 | 11,509 |

Stimuli and logs: `out/cordic_timing/generator24_*`; reports of the random run: `out/tp/tst_cordic4/`. 4,950 leaf cells (20 bits: 4,607),
286 of them flip-flops (252). Worst slacks in simulation at 1000 ps, random FRQ: setup 681.1 ps, hold 35.5 ps (`ACCUM6` XREG[0]).

| Part, random FRQ | uW |
|---|---|
| CORDIC_R16B | 8,206 |
| LOOK_UP_Y0C24, LOOK_UP_X0C24 | 743, 729 |
| ACCUM6 | 813 |
| Rest of CORDIC6 (627), bench inputs (34) | 661 |
| Total | 11,152 |

## Spectrum

`docs/figures/net_cordic24_spectra.png` (`vy tools/doc_figures.py net_cordic24_spectra`), 65,536 samples of the drawn netlist's output: largest
spur -138.8, -138.8, -138.7 dBc and SNR 127.4, 127.5, 127.5 dB at 0.01235, 0.12346 and 0.31416 of the clock (20 bits: -120.4 dBc, 114.2 dB).

## Found on the way

The Rust functional simulator could not read a netlist with an empty input list on a line of its own (the table words; the 20-bit
ones too, not noticed then). `tools/v2struct.py` now writes `inputs: []`. The files of `dsp/ported/tst_cordic3/` have the old form until regenerated.

Not included: glitches, slow input edges, SPICE (transistor level), extracted wiring (estimated as 0.6 x the input capacitance a net drives).
