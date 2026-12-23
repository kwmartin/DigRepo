# Power reduction of a digital design: the procedure

The designer's procedure (2026-11-20). It is an iterative optimization: estimate, find where the
power is, change the parts that dissipate the most with the easiest changes, re-estimate, and repeat.
Each step below says what to decide or do, and which tool does it. The worked example is the
coefficient multiplier: [Power_Reduction_MULT.md](Power_Reduction_MULT.md).

Before starting, the leaf cells must be calibrated against SPICE. That is done every night at 03:00
on g22; the report is `SimLib/results/nightly_calibration/latest.md`, and its library status must
show no stale cells and none to do for the cells the design uses.

## Step 1. Decide which block to optimize

The block whose power is to be reduced, usually the one the test bench is for. Example: in
TST_COEFF_MLTPLY it is the multiplier, MULT. The other blocks of the bench only drive and observe it,
and their power is not optimized.

## Step 2. How is the block used in a typical application?

Answer from the design and its parent designs, and confirm with the designer:
- **What the application does:** example, a complex filter (CMPLX_FLTR3C).
- **How each of the block's inputs is used:** which are set once and held (example, the multiplier's
  coefficient), and which change every clock (example, its signal).

Inputs that are held contribute little switching power. The power is mostly in the parts that the
changing inputs go to.

## Step 3. Choose inputs that exercise the block as in that use

- **Held inputs:** typical values, held. Repeat with two or three different typical values, since
  the values change what switches.
- **Changing inputs:** a signal like the application's. Example: a sampled sine with a given
  amplitude, period and phase, plus optional small noise, from `sine_stimulus.py`.
- The inputs are written into the test bench's specs file, so the run can be reproduced and seen
  in Edit Inputs.

## Step 4. A short first run

Run a relatively short test bench (example: 128 clocks) to:
- **a) see whether the block was activated:** the changing inputs and the block's outputs change
  as expected (waveform viewer; a bus can be drawn as a curve, `AnalogBuses`);
- **b) get a first estimate of where the power is:** `block_power.py`, or Simulation ▸ Power
  Hierarchy Rprt in run_sim_ui. Both give the same numbers: the block's power, its parts largest
  first, and its cells per type.

## Step 5. Identify the three most power-hungry parts  ← current step

Find the three parts of the block that dissipate the most, the first places to direct attention to:
1. Start at the block, with `vy block_power.py --block <block>`. Its parts are listed largest
   first, as % of the block.
2. If one part takes most of the block's power, look inside it, e.g. `--block MULT.MULT.COEFFMUX`,
   and rank its parts the same way.
3. Stop going deeper when the parts are units that can be changed as a whole: a cell or a small
   sub-block whose circuit or use can be altered.
4. The three largest parts at that level are the three to work on first. Record their power and
   share of the block.

Example (TST_COEFF_MLTPLY, 2026-11-20, sine at 0.8 of full scale, COEF 0x10000):

| Level | Parts, largest first (% of MULT) |
|---|---|
| MULT | KM_CS_MULT1 90.7; CLA24 6.8 |
| MULT.MULT (KM_CS_MULT1) | COEFFMUX 79.9; CSA4 3.7; its own nets 3.1 |
| per cell type, all of MULT | DG_INV2_1X1 x544 29.5; DG_AND2_2X1 x1036 21.6; DG_EXOR1_3X1 x73 3.2 |
| MULT.MULT.COEFFMUX (KM_COEFF_MUX1) | MX1 18.3; MX2 17.6; MX0 16.1; MX3 15.6; MX4 9.8 (all KM_MX_16X24) |

So the power is concentrated in the coefficient selector COEFFMUX, and inside it in its five 16-to-1
muxes. The three largest, MX1, MX2 and MX0, are near-identical copies of KM_MX_16X24. The part to
work on is therefore **KM_MX_16X24 itself, with five copies**, before CLA24 and the adder tree.

## Step 6. Check the inputs and the estimate

Before acting on the ranking:
- **Do the inputs exercise the parts to focus on, as in the application?** Example: the
  coefficient 0x10000 is a power of two, so its multiples have few 1 bits and the muxes switch less
  than usual. Repeat with typical coefficients.
- **Is the estimate settled?** Run twice as long. The ranking and the shares should change little.
- If either fails, go back to step 3.

## Step 7. Order the parts and reduce their power

- Work on the parts in order of power, largest first.
- For each one, make the changes that save the most power for the least difficulty, as far as is
  easily doable, then go to the next part.
- After each change, re-run with the same inputs and compare the reports (`block_power.py` writes
  `<design>_<block>_power.txt`).
- One such change is clock-gating flip-flops that change rarely: which ones may be gated without
  breaking timing, and how much each saves, is found by static timing analysis
  ([Clock_Gating_STA.md](Clock_Gating_STA.md)).

## Step 8. Iterate

As the work goes on the estimates get more accurate: longer runs, more typical inputs. The ranking
and the inputs are revisited, and steps 5-7 repeated.

## Tools

| Tool | What it does | Documentation |
|---|---|---|
| `sine_stimulus.py` (.yaml) | a sampled sine as a test-bench input | Power_Reduction_MULT.md §2 |
| `block_power.py` (.yaml) | runs the bench, reports one block's power and its parts | Power_Reduction_MULT.md §3 |
| `sta_margin.py` (`PowerConfig/sta_settings.yml`) | timing margins; which flip-flops to clock-gate and the power saved | Clock_Gating_STA.md |
| run_sim_ui: Simulation ▸ Power Hierarchy Rprt | the same report, for every block, in a window | docs/Power_Estimation.md §10 |
| nightly calibration (`nightly_calibration.py`) | keeps the cells' SPICE calibrations current | `results/nightly_calibration/latest.md` |
| docs/Power_Estimation.md | how the power is estimated and how accurate it is | — |
