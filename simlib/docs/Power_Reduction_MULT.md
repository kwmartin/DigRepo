# Power of the coefficient multiplier (KM_COEFF_MULT3) in TST_COEFF_MLTPLY

How to drive the multiplier with a realistic signal, see the signal, and find which of the
multiplier's parts dissipate the power. Written 2026-11-20. The procedure behind it is the
designer's: decide the block, choose inputs as the application uses it, run short, check the
inputs and the estimate, then work on the largest parts first, and repeat.

All commands are run in the SimLib folder; `vy` is the project's Python; `README.md` says how to get it.

## Quick start

1. Make the signal: `vy sine_stimulus.py`
2. Either, in the terminal: `vy block_power.py`. That runs the test bench in iVerilog and prints the
   multiplier's power and its parts.
3. Or, in run_sim_ui, to see the sine as well: `vy run_sim_ui.py TST_COEFF_MLTPLY`. Then:
   1. set Simulator to **iVerilog**;
   2. click **MULT** in the tree and tick **Display** for `SIG[19:0]`;
   3. **Run Simulation**;
   4. **Simulation ▸ Power Hierarchy Rprt**.

## 1. The block and its inputs

- The block to optimize is the multiplier, instance **MULT** (cell KM_COEFF_MULT3). The other blocks
  of TST_COEFF_MLTPLY only drive and observe it.
- Its inputs are of two kinds:
  - **Coefficient:** D[15:0][23:0], the 16 multiples of COEF, made by KM_COEFF_GEN2. In the
    application (the complex filter CMPLX_FLTR3C) the coefficient is loaded once and then held.
  - **Signal:** SIG[19:0] (20-bit two's complement) and its sign INV. In the application it changes
    every clock. In this test bench SIG = RG_[23:4] and INV = RG_[23], where RG_ is an accumulator:
    INIT loads RG_ = D0_, then at every clock RG_ = RG_ + IN.
- So the test holds COEF and drives SIG with a sampled sine, one sample per clock.

## 2. Make the signal: `sine_stimulus.py`

1. Edit `SimLib/sine_stimulus.yaml`:

   | Setting | Meaning | Example |
   |---|---|---|
   | `n_clocks` | number of samples (one per clock period) | 128 |
   | `amplitude` | peak, as a fraction of SIG's full scale | 0.8 |
   | `period_clocks` | sine period, in clock periods (a non-integer value avoids short repeats) | 37.0 |
   | `phase_deg` | phase of the first sample, in degrees | 0 |
   | `noise_lsb` | peak of the random noise added to each sample, in SIG LSBs; usually 0 | 0 |
   | `seed` | seed of the noise (the same seed gives the same samples) | 1 |
   | `coef` | COEF to hold (hex); empty keeps the specs file's | `''` |
   | `analog_buses` | buses the viewer also draws as a curve of their signed value | `[SIG, RG_]` |

2. To look at the samples without writing anything: `vy sine_stimulus.py --print`
3. To write them into the test bench's specs file: `vy sine_stimulus.py`

   It writes `NgSpice/TST_COEFF_MLTPLY/VerilogSpecs/TST_COEFF_MLTPLY.yml`, the file Edit Inputs
   edits and Run Simulation reads:
   - D0_ = the first sample;
   - IN at each clock = the difference of successive samples, so that RG_, and so SIG, follow the sine;
   - FinishTime = (n_clocks + 1)·PER;
   - AnalogBuses = `analog_buses` in `SimLib/sine_stimulus.yaml` (default `[SIG, RG_, O]`): the
     buses the waveform viewer draws as curves when the run opens it (see "Buses drawn as curves"
     below). To change the list, edit `analog_buses` and run `sine_stimulus.py` again.

   All other inputs are kept. Run Simulation copies the file to `SimLib/Testbenches/` (commit it there).

   **Timing:** CLK starts low, rises at (n − 0.5)·PER and falls at n·PER, where the flip-flops
   sample. IN changes on the rising edge, half a period before the sampling edge, so the
   accumulator's adder has settled. Checked: SIG equals the intended sample at every clock (117 of 117).

## 3. Run it and see the power of the multiplier's parts

### In the terminal: `block_power.py`

`vy block_power.py` runs the test bench in iVerilog and prints:
- the total power of the design, and the multiplier's power and share of it;
- the multiplier's parts, largest first, down to `depth` levels, in µW and as % of the multiplier.
  Parts under `min_pct` % are summed into one line; "(nets of X not inside a part)" is the power of
  X's own wires;
- the multiplier's leaf cells, summed per cell type.

The settings are in `SimLib/block_power.yaml`:

| Setting | Meaning |
|---|---|
| `design`, `block` | the test bench and the block to report |
| `skip_periods` | start-up periods left out |
| `n_periods` | periods measured (0 = to the end) |
| `depth` | levels of parts shown |
| `min_pct` | the share below which parts are summed into one line |

The same text is written to `NgSpice/TST_COEFF_MLTPLY/TST_COEFF_MLTPLY_MULT_power.txt`. Options:
- `--no-run` reports on the last run;
- `--block MULT.MULT.COEFFMUX` looks deeper.

It uses the same calculation as **Simulation ▸ Power Hierarchy Rprt** in run_sim_ui, so the two agree.

### In run_sim_ui, with the sine on screen

1. `vy run_sim_ui.py TST_COEFF_MLTPLY`, Simulator **iVerilog**.
2. In the hierarchy tree click **MULT**; in the Nodes table tick **Display** for `SIG[19:0]` and
   `O[23:0]`.
3. **Run Simulation**. The waveform viewer opens.
4. The sine is drawn as a curve in the viewer's analog pane, in the row "…MULT.SIG (signed)", and
   the product in "…MULT.O (signed)" (see "Buses drawn as curves" below). In the digital rows,
   right-click SIG's values → **Signed Decimal** to see the same numbers.
5. **Simulation ▸ Power Hierarchy Rprt**, start after 2 periods. The row MULT and its parts give the
   same numbers as `block_power.py`.

## 4. Check the result before using it

- **Was the multiplier exercised?** SIG should be the sine, and O should change every clock.
- **Is the estimate settled?** Run again with `n_clocks` doubled. The multiplier's parts should keep
  their order, and their shares should change little.
- **Is the coefficient typical?** Repeat with two or three typical COEF values (the `coef` setting).
  Today's 0x10000 is a power of two, which makes the multiplier switch less than usual.

## 5. First result (2026-11-20)

Sine at amplitude 0.8, period 37 clocks, COEF 0x10000; 127 clocks measured after start-up.

| | µW | % |
|---|---|---|
| Whole design | 42764 | 100 |
| MULT | 14724 | 34.4 of the design |
| MULT.MULT.COEFFMUX (KM_COEFF_MUX1) | 11771 | 79.9 of MULT |
| its five 16-to-1 muxes MX0-MX4 (KM_MX_16X24) | 1450-2698 each | 9.8-18.3 of MULT each |
| MULT.MULT.CSA4 (CSADDR24P4) | 548 | 3.7 of MULT |

So the coefficient selector COEFFMUX, and in it the five muxes, take most of the multiplier's
power. The adder tree and the final CLA24 are small by comparison.

## 6. Next

1. Repeat with typical coefficients, and with `n_clocks` = 256, to confirm the ranking (section 4).
2. Work on the largest part first, COEFFMUX's muxes, choosing the changes that save the most for the
   least effort.
3. Re-run with the same stimulus after each change, and compare the reports.

## Buses drawn as curves

The waveform viewer draws a bus as a curve of its value, sampled just before each active edge of
the main clock (edge − 0.05·PER), when the logic has settled: one step per period. For this test
bench the main clock is CLK, active on its falling edge: `activeEdge: fall` in the specs file's
`Clock` entry (`NgSpice/TST_COEFF_MLTPLY/VerilogSpecs/TST_COEFF_MLTPLY.yml`; the default is
`rise`). The label says so: "…MULT.O (signed, before CLK fall)".

- **Any bus, at any time:** right-click the bus row (its values or its name) → **Show as analog
  curve (signed)** or **(unsigned)**. The curve goes in a new subplot under the digital rows; the
  analog pane appears if there was none. Signed reads the bus as two's complement (SIG, O).
  **Show as analog curve, every change (signed)** draws every change instead: O's glitches (it
  changes 15–27 times a period while the adder settles, up to ±3.6M where the sum changes
  sign) show as spikes. Those extra changes cost power.
- **Automatically when the run opens the viewer:** a bus ticked for Display whose name, without
  its hierarchy and bit range, is listed under `AnalogBuses` in the specs file. So `SIG` matches
  `…MULT.SIG[19:0]`. `sine_stimulus.py` writes the list from `analog_buses` in
  `SimLib/sine_stimulus.yaml`; nothing else sets it. The curves are made by
  `verilogParse/vcd_to_dat_files.py` (`_wants_analog`, `clock_sample_times`).
