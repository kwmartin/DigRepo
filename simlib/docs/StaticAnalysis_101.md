# Static analysis 101: the gate timing and power table

Purpose: an accurate, growing table of gate delays and switching energies for
static analysis of critical paths, and the basis for worst-case testbenches.
Gates are added when a critical path needs them.

Status (2026-10-22): sections 1 and 2.1-2.3 agreed with the designer; 2.4
and 2.5 (the testbenches, and the table of std28's gates) are new, for review; items marked **(open)** are
still to be decided.

## 1. Technology constants (once per technology), from TST_INVRTR

TST_INVRTR (km_tb_lib) drives INV0 into two paths, each output loaded with
INV4_1X1 and the nominal wiring capacitance (2 fF for std28):

- INV0 -> INV2_1X1 -> NV1 -> INV4_1X1
- INV0 -> IDL_INV1 -> NV3 -> INV4_1X1

Three simulations:

1. INV0 edges 1 ps, IDL_INV1 IR = IF = 75 uA.
   **TR0, TF0** := the 10-90 % rise and fall times of NV1 (INV2_1X1 driving
   INV4_1X1 + wiring).
2. INV0 edges TR0 (rising), TF0 (falling).
   **IR, IF** := the IDL_INV1 currents that give NV3 the same 10-90 % times as
   NV1. The IDL edge time is inversely proportional to its current and
   independent of its input slope, so IR = 75 uA x t_rise(NV3) / TR0 and
   IF = 75 uA x t_fall(NV3) / TF0.
   **c_w** := the equivalent input capacitance per unit transistor width: the
   charge the IDL output delivers on its rising edge, / VDD, minus the wiring,
   / 108 (INV4_1X1's input width).
3. Check: with the new IR, IF, NV3's edges equal TR0, TF0.

The input width of a pin is the sum of the widths of the transistor gates on
it (NMOS and PMOS), traced through the subckt hierarchy: INV2_1X1 = 54,
INV4_1X1 = 108, INV8_1X1 = 216, so C_in = c_w x W.

### Running it for a technology

Each technology has a folder `TechCal/<tech>/` holding `tech.yml` (schematic
path, models, osdi, temperature, options, .param set, VDD, wiring capacitance
and which caps carry it, node names, INV4_1X1 width, starting current).

```bash
vy tech_calibrate.py std28              # netlist, write the deck, run it, write the results
vy tech_calibrate.py std28 --no-run     # write the deck only
cd TechCal/std28 && ngspice -b TST_INVRTR_cal.sp   # the written deck runs directly
```

`tech_calibrate.py` netlists the technology's TST_INVRTR.sch with xschem, fills
`TechCal/TST_INVRTR_cal.sp.tmpl`, runs `ngspice -b` and writes
`TechCal/<tech>/tech_constants.yml`. A new technology: copy `TechCal/std28/`
to `TechCal/<tech>/`, edit `tech.yml`, run the script.

std28 (2 fF wiring, 53 C, VDD 0.8):

| TR0 | TF0 | IR | IF | c_w |
|---|---|---|---|---|
| 8.087 ps | 8.889 ps | 36.40 uA | 33.12 uA | 1.706e-17 F per unit width |

### Reproducing these numbers with ngspice alone

The three simulations are one testbench, `TechCal/std28/TST_INVRTR_cal.sp`.
It needs only ngspice: no Python, no xschem. It reads, besides itself,

- `TST_INVRTR_subckts.spice` beside it (INV2_1X1, INV4_1X1, IDL_INV1 and
  their transistor arrays, as xschem netlisted them),
- the four model files and the OSDI library, by the absolute paths in
  `tech.yml`.

```bash
cd ~/IC_Design/Testbenches/NgSpice/SimLib/TechCal/std28
ngspice -b TST_INVRTR_cal.sp                       # all the output
ngspice -b TST_INVRTR_cal.sp | grep -E "^sim|^   |RESULT"   # just the results
```

Its `.control` block runs simulations 1, 2 and 3 in turn (`alterparam` and
`reset` between them: TRIN/TFIN for the INV0 edges, IRP/IFP for the IDL
currents) and prints, for std28 (2026-10-22):

```
sim 1 (INV0 edges 1 ps): TR0 = 8.08743E-12  TF0 = 8.88924E-12
sim 2 (INV0 edges TR0/TF0): NV3 rise 3.92549E-12 fall 3.9253E-12 (at IR = IF = 75u)
   IR = 3.64036E-05   IF = 3.31184E-05
   charge on the rise -3.07377E-15 C -> C(NV3) = 3.84221E-15 F, INV4_1X1 input = 1.84221E-15 F
   c_w = 1.70575E-17 F per unit width
sim 3 (new IR, IF): NV3 rise 8.08759E-12 fall 8.88881E-12 ; target TR0 8.08743E-12 TF0 8.88924E-12
```

The table's values are these. The `RESULT` lines that follow repeat them for
`tech_calibrate.py`, which writes them to `tech_constants.yml`. Success: the
deck finishes, and sim 3's edges are within 1 % of TR0 and TF0 (here 0.005 %).
To change a condition, edit `tech.yml` and run `tech_calibrate.py` again,
which rewrites the deck. A hand edit to the deck is lost the next time it is
written.

## 2. The gate table

### 2.1 Lines

A line is one transition case of a gate's inputs. Each input is coded
0 (no change), 1 (rising) or 2 (falling). Every combination of codes with one,
two or three inputs changing, in any direction, is a candidate; **only the
cases where an output changes get a line.**

- At most 3^n - 1 lines for n <= 3 inputs (8 for 2 inputs, 26 for 3).
  Examples: NAND2 6, EXOR2 4, NAND3 14, MUX2 (A, B, S) 22, EXOR3 14.
- A gate with 4 inputs gets the transitions with at most three of them
  changing (64 of the 80), as above (`max_changing` in
  `TechCal/gate_line.yml`).
- Complementary inputs (EXNOR1_4X1's AN, BN; EXOR_DIFF_GF2's AN, BN) are
  not independent: each is driven as the inverse of its true input (A, B;
  AP, BP), switching at the same instant, as from a matched single-ended to
  differential converter (docs/FlipFlop_101.md section 2). The codes, the lines
  and the input states are those of the true inputs only. The pairs are
  listed under `complements` in `TechCal/gate_line.yml`.
- Inputs that don't change are *held*. Every setting of the held inputs is
  simulated and stored as its own **transition**, keyed by the independent
  inputs' levels before and after (designer, 2026-10-23; format below). The
  settings differ strongly in energy: FADDR_3X2 with CIN rising costs
  C0 = 3.0 fF when only SUM switches (A B = 0 0) and 6.2 fF when both outputs
  do (A B = 1 0). Until 2026-10-23 only the slowest setting of each code was
  kept, as a "line".
- **Lines** are now derived: a code's line is its slowest switching
  transition (largest Dly1), what static timing needs
  (`lib/gate_table.slowest_per_code`). (EXOR2, code 1,0: B = 0 and B = 1
  both switch the output; the line is the slower.)

Besides the lines, the table holds for each gate (designer, 2026-10-22; may
change later):

- **Leakage per input state.** An input state is one fixed set of input
  levels (NAND2: A B = 0 0, 0 1, 1 0, 1 1; 2^n states). Its leakage power is
  what the gate dissipates while its inputs stay at that state: an `op` at
  that state, summing |ids x vds| over the gate's transistors. In a circuit,
  a gate's leakage energy is its leakage power in each state x the time it
  spends in that state, which iVerilog gives.
- **Non-switching entries.** A transition, with a setting of the unchanged
  inputs, in which no output changes (NAND2: A rises with B = 0; A rises
  while B falls). They have no delay, but they dissipate energy at internal
  nodes and in short-circuit current, which a power estimate needs when
  iVerilog shows an input change that leaves the output unchanged. Each has
  C0, C1, C2 as a line does (section 2.2, leakage removed), with the same
  three loads. It is a transition with `switching: []`; the held level
  decides whether the output switches (NAND2: A rising is non-switching with
  B = 0, `0 0 -> 1 0`, and switching with B = 1, `0 1 -> 1 1`).

**Format (2026-10-23).** A cell's entry in `gate_table.yml` holds `inputs`,
`outputs`, `widths`, `leakage_nW` (per input state) and `transitions`, one
per simulated transition (`lib/gate_table.py` reads and writes them):

```yaml
'1 0 1 -> 1 1 1':          # FADDR_3X2, pins CIN A B: A rises, CIN = B = 1
  code: '0 1 0'            # 1 rising, 2 falling, 0 held
  held: {CIN: 1, B: 1}
  switching: [SUM]         # [] when no output changes
  out_levels: {COUT: [1, 1], SUM: [0, 1]}
  c_fF: [3.904, 4.452, 6.952]   # simulations 1, 2, 3 (section 2.3)
  k_all: 0.8452            # switching only: the slope of C against the load on every output
  dly_ps: [...]            # switching only (section 2.2)
  e_diss_fJ: [...]
  e_in_fJ: [...]
  deck: gates/FADDR_3X2_CINh1_A1_Bh1.sp
```

`k_all` is a least-squares fit over the three loads. With every output
loaded together it is the sum of the outputs' slopes; one load sweep per
output, still to come (`docs/Power_Estimation.md` §7, step A1), will give each
output's own.

### 2.2 Fields of a line

1. **Inputs:** the input names.
2. **Widths:** per input, its total transistor width (INV2_1X1 = 54,
   INV8_1X1 = 216).
3. **Transition:** per input, 0, 1 or 2.
4. **Dly0, Dly1, Dly2:** the delay in simulations 1, 2, 3 (section 2.3), from
   the 50 % point of the earliest changing input to the 50 % point of the
   latest changing output: the worst-case delay, since the table's purpose
   for now is to find the worst cases for the designer to examine.
5. **C0, C1, C2:** measures of the output drive, from the energy dissipated
   in simulations 1, 2, 3 (designer, 2026-10-22). Each is the fictitious
   capacitor that, charged from 0 to VDD, dissipates the same energy as the
   gate dissipates over the one period with its single output transition:
   E = 0.5 x VDD^2 x C, so C = 2 E / VDD^2. E is the energy dissipated in
   the gate's own transistors, not the energy drawn from VDD, so C is never
   negative.
   - The leakage is removed from E (designer, 2026-10-22; may change): the
     start state's leakage power x the time before the input edge, and the
     end state's x the time after it. Otherwise C would grow with the
     period, which is arbitrary (with a 200 ps period, line 1 0's C0 would
     be about 1.29 fF instead of 1.14 fF). Leakage is counted once, through
     the leakage per input state (section 2.1).
   - C0 (no load) is the capacitance inherently at the output, with the
     energy dissipated at the internal nodes.
   - C1, C2 show how the dissipation grows, through the output drivers,
     when the output is loaded. A gate's dissipation at load C is
     interpolated linearly between C0, C1 and C2 (section 3).
   - This is clearest for gates with a single output; for several outputs
     it holds only where their drives and delays match. The aim is to use
     the same method for multiple-output gates, but they may need a
     different approach.

### 2.3 Simulations for a line

Three simulations, each two periods, the same input transition in each:

| Sim | Load on each output |
|---|---|
| 1 | none |
| 2 | a capacitor equal to the input capacitance of INV2_1X1 (c_w x 54) |
| 3 | a capacitor equal to the input capacitance of INV16_1X1 (c_w x 432) |

**Inverters and buffers (designer, 2026-12-08)** are also simulated at loads
that grow with the size of the cell's output inverter: 2, 4 and 8 x its
input capacitance. They keep the three loads above as well, so that values
at those loads (`sta_margin.py`'s DLY1, at c_w x 54) stay measured: a
straight line from no load to the 2 x load gave INV2_1X1's delay at c_w x 54
as 3.62 ps against 3.88 ps measured. The loads are the two lists merged and
sorted, one simulation each (4 to 6; BUF80_1X1: 0, 54, 432, 4320, 8640,
17280 as input widths).

- The output inverter's input capacitance = c_w x its input width, where the
  width is the total gate width (W x NF x m) of the transistors whose drain
  or source is on the output, leaving out transistors whose gate is tied to
  VDD or VSS (always off: INV1_1X1's second array XTARY2).
  `gate_line.py` `drive_width()` computes it from the netlist; the cells are
  the `inverters` and `buffers` groups of `table_cells` (`scaled_loads` in
  `TechCal/gate_line.yml`). An inverter of size K has input width 27 x K.
- Example, BUF80_1X1: its output inverter is 4 x INV20_1X1, input width
  4 x 540 = 2160, so c_w x 2160 = 1.7058e-17 F x 2160 = 36.8 fF, and the
  added loads are 73.7, 147.4 and 294.8 fF. INV16_1X1 and BUF16_1X1: 14.7,
  29.5 and 59.0 fF.
- Why: at the common loads (at most 7.37 fF) a large buffer's short-circuit
  energy, which a load reduces, hid half of the load's energy (K 0.54 for
  BUF80_1X1, section 2.5); at loads of its own size K is 0.97.
- Each cell's loads are stored with it (`load_widths` in its entry, as input
  widths), so a value must be looked up by load, never by its position in
  the list: `lib/gate_table.py` `at_load()` (straight lines between the
  measured loads, the last segment's line beyond them). `sta_margin.py`'s
  DLY1 is looked up this way at load c_w x 54 (a measured load for every
  cell).

- Every input is driven by an ideal inverter, IDL_INV1, with IR, IF from
  section 1 and its k matched to the input capacitance of that input (its
  total width). A good design has matched rise and fall transitions; the
  ideal drivers give every input the same TR0 / TF0 edges whatever its
  capacitance.
- With the transition times mostly matched, the 50 % to 50 % delay is the
  best measure of a gate's delay.
- Internal nodes start at their DC values: an `.op` at the initial input
  levels, `wrnodev` to save the node voltages, `.ic` to load them.
- A single transition in one period.

Open:

- A gate with two outputs has the same load on each output.
  **To change for power (`docs/Power_Estimation.md` §7, step A1):** one load
  sweep per output, the other outputs at the INV2_1X1 load, so that each
  output's slope K_o is known (designer, 2026-10-23); and a cross-term check
  with unequal loads (§7, step A2).
- **The largest load is INV16_1X1's input, 7.37 fF (designer, 2026-10-23;**
  INV8_1X1's, 3.69 fF, until then). The table is interpolated between the
  three loads, which covers a net with the wiring rule's 2 fF + 1 fF per
  input and a fanout of up to about 3 INV2_1X1-sized inputs. Larger loads
  occur mainly in clock trees and are to be handled separately.
  - **Interpolation, checked** against what the previous table measured at
    3.685 fF, over the 498 switching transitions:

    | | Median | 90 % within | Worst |
    |---|---|---|---|
    | C, piecewise-linear | 0.52 % | 3.4 % | 9.1 % (BUF1_1X1) |
    | C, one straight line (C0 + `k_all`·CL) | 1.33 % | 6.1 % | 11.7 % |
    | Dly, piecewise-linear | 1.0 % | 2.6 % | 10.4 % (NAND2_3X1) |

    The non-switching transitions are within 0.6 %. C0, C1, Dly0, Dly1 and
    the energies at the first two loads are unchanged in every transition.
- **(open)** Period (100 ps?), and whether the first period is needed given
  the `.op` / `.ic` start.

### 2.4 Running the testbenches: NAND2_2X1

`gate_line.py` writes the testbenches, runs them and puts the results in the
table.

**The codes.** Each input of a transition has one code (section 2.1):

| Code | The input |
|---|---|
| `1` | rises, 0 -> 1 |
| `2` | falls, 1 -> 0 |
| `0` | doesn't change |

On the command line a transition is given as `<pin>=<code>` for each
changing input (`A=1`); inputs not named are 0.

**The deck names.** An input with code 0 is *held* at a fixed level, 0 or 1,
for the whole run, and the held level matters (it decides whether the output
switches), so each setting of the held inputs gets its own deck. In a deck's
name a held input is written `h0` or `h1`: **`h` stands for held**, not
high, and the digit after it is the level it is held at. A deck is named

    <cell>_<pin><code>_<pin><code>...sp

with one field per input, in the schematic's pin order, the code being `1`,
`2`, `h0` or `h1`. For example:

| Deck | Means |
|---|---|
| `NAND2_2X1_A1_Bh0.sp` | A rises, B held at 0 |
| `NAND2_2X1_A1_Bh1.sp` | A rises, B held at 1 |
| `SE2DIFFb_1X2_INh1_E1.sp` | IN held at 1, E rises |
| `SE2DIFFb_1X2_IN2_Eh1.sp` | IN falls, E held at 1 |

Each gate also has one leakage deck, `<cell>_leakage.sp`.

NAND2_2X1 (diglib28; inputs A, B, output OUT):

```bash
cd ~/IC_Design/Testbenches/NgSpice/SimLib
vy gate_line.py std28 NAND2_2X1 A=1             # transition 1 0 (A rising, B unchanged)
vy gate_line.py std28 NAND2_2X1 A=2 B=2         # transition 2 2, both falling
vy gate_line.py std28 NAND2_2X1 --all           # all 8 transitions (3^2 - 1), about 4 s
vy gate_line.py std28 NAND2_2X1 A=1 --no-run    # write the testbenches only
```

What it does (`A=1`):

1. Finds `<cell_library>/<dir>/sch/NAND2_2X1.sch`, from the first of
   `cell_dirs` in `tech.yml` that has it (diglib28 first), and netlists it
   with xschem to `TechCal/std28/gates/NAND2_2X1.spice`.
2. Traces each input's width through the hierarchy (A = B = 54).
3. Writes and runs the leakage testbench, `gates/NAND2_2X1_leakage.sp`:
   one `op` per input state (section 2.1), each giving the leakage power.
4. Writes one line testbench for each setting of the inputs that don't
   change (B = 0 and B = 1): `gates/NAND2_2X1_A1_Bh0.sp`,
   `gates/NAND2_2X1_A1_Bh1.sp` (names as above). Each is a complete deck
   holding simulations 1, 2 and 3 (section 2.3), from
   `TechCal/gate_line.sp.tmpl`, with settings from `TechCal/gate_line.yml`
   and the two leakage powers it subtracts written into it.
5. Runs them. B = 1 switches OUT: transition `0 1 -> 1 1`, the line "1 0"
   (of several settings that switch an output, the line is the slowest,
   largest Dly1). B = 0 leaves OUT at 1: transition `0 0 -> 1 0`, a
   non-switching one.
6. Writes everything into `TechCal/std28/gate_table.yml` under
   `gates: NAND2_2X1:` as `leakage_nW` and `transitions` (format in section
   2.1).

Every testbench runs with ngspice alone, just like the calibration deck:

```bash
cd ~/IC_Design/Testbenches/NgSpice/SimLib/TechCal/std28/gates
ngspice -b NAND2_2X1_leakage.sp | grep "^state"
ngspice -b NAND2_2X1_A1_Bh1.sp | grep "^sim"
```
```
state A B = 0 0: leakage 6.52613E-09 W
state A B = 0 1: leakage 5.53507E-08 W
state A B = 1 0: leakage 3.99329E-08 W
state A B = 1 1: leakage 4.69165E-07 W
sim 1 (none, CL = 0):  Dly(OUT) = 3.55475E-12  C = 1.00755E-15  (E dissipated 3.65195E-16 J, leakage 4.27784e-17 J, E in 4.09359E-16 J)
sim 2 (INV2_1X1 input, CL = 9.211e-16):  Dly(OUT) = 5.63535E-12  C = 1.95044E-15  (E dissipated 6.66919E-16 J, leakage 4.27784e-17 J, E in 4.13908E-16 J)
sim 3 (INV16_1X1 input, CL = 7.369e-15):  Dly(OUT) = 1.8667E-11  C = 8.46126E-15  (E dissipated 2.75038E-15 J, leakage 4.27784e-17 J, E in 4.31859E-16 J)
```

The leakage subtracted on line 1 0 is 55.35 nW (state 0 1) for 0-10 ps plus
469.2 nW (state 1 1) for 10-100 ps: 42.8 aJ, 0.13 fF of the 1.14 fF C0
would have had with it.

What is in a line testbench:

- `XDUT VDD VSS A B OUT NAND2_2X1`, with `CL_OUT OUT VSS 'CL'` on each
  output. CL is 0, then c_w x 54, then c_w x 432 (`alterparam cl`, `reset`).
- Each input driven by `IDL_INV1` (IR, IF from `tech_constants.yml`;
  k = 2 x width / 108, so k = 1 here). The drivers are fed from their own
  supply, VDDI, so no driver current is in VDD's. Each IDL's input is an
  ideal 1 ps step at 10 ps, to the complement of the level wanted (the IDL
  inverts).
- One period of 100 ps. The transient starts at the DC operating point at
  the initial input levels.
- Measured: each changing input's first 50 % crossing (the earliest of them
  is the start), each output's last 50 % crossing, Dly = the difference.
- E dissipated: `INTEG` over the period of the sum, over every transistor
  in the gate, of |ids x vds| (the OSDI model's channel current and
  drain-source voltage, saved as `@n.xdut.xtary_0.nmn2[ids]` and so on).
  Capacitor currents store energy and dissipate none, so they are left out.
  The absolute value is needed: for a transistor whose netlist drain is in
  use its source (NAND2's PMOS NMP1, drain on VDD), the model reports ids
  and vds in opposite senses, and ids x vds comes out negative. Gate and
  junction leakage currents are not included; the channel's leakage is.
  Each transistor's term is multiplied by its `m`, because ngspice's
  `@dev[ids]` is the current of one of the m parallel devices, not of all
  of them; fingers (`NF`) need no factor. Section 2.4.1 explains this in
  full; before 2026-12-08 the factor was missing.
- C = 2 (E dissipated - leakage) / VDD^2, the leakage being the start
  state's leakage power x 10 ps plus the end state's x 90 ps. This treats
  the few picoseconds of the transition itself as leakage too: an error
  under 1 aJ here.
- E in, for the check below: `INTEG` over the period of the power into the
  gate through all its pins: VDD x -i(VVDD), each input's voltage x its
  driver's current, each output's voltage x the load capacitor's current.
- The deck's instances are renamed `XTARY[0]` -> `XTARY_0`, because
  ngspice's `@device[param]` cannot parse the brackets (the library is
  unchanged).

The leakage testbench has the same gate, drivers and supplies, with the
drivers' inputs at constant levels set by `alterparam`; for each state it
runs `op` and sums |ids x vds|.

Checks (success; anything else is a failure to investigate):

- every testbench reports all its results (the script stops otherwise);
- a sane solution: no transistor's |Vds| exceeds 1.5 x VDD at any time,
  in any testbench (`vds_limit`; the script stops otherwise). A floating
  stack node is coupled up to 0.2 V past a rail, which is real; the false
  operating point this guards against had |Vds| ~ 2e7 V (section 2.5);
- on every line, Dly0 < Dly1 < Dly2 and C0 < C1 < C2;
- C1 - C0 and C2 - C0 are positive and at most 1.3 x CL (c_w x 54 =
  0.921 fF, c_w x 432 = 7.369 fF). Charging or discharging CL through the
  gate dissipates 0.5 CL VDD^2 in it, but a load also changes the
  short-circuit current, so the increase is not exactly CL: on NAND2_2X1
  it is 2-13 % larger (not explained), and in buffers whose output stage
  is driven by a small first stage it is smaller, down to 0.25 x CL
  (section 2.5);
- function: every line's and non-switching entry's output levels before
  and after (`out_levels`) are those of the function the cell's name
  promises (INV, BUF, NAND, NOR, AND, OR, EXOR, EXNOR; EXOR_DIFF: OP =
  AP xor BP). `check_gate_table.py` makes this check and those above;
- over a line and its reverse (1 0 and 2 0) the gate ends where it started
  and stores nothing, so the energy dissipated in the pair equals the
  energy into its pins in the pair (E dissipated with the leakage still in
  it). The script prints this when both lines are in the table.

NAND2_2X1, 2026-10-22 (`--all`):

Leakage:

| A B | OUT | Leakage power |
|---|---|---|
| 0 0 | 1 | 6.53 nW |
| 0 1 | 1 | 55.35 nW |
| 1 0 | 1 | 39.93 nW |
| 1 1 | 0 | 469.2 nW |

State 1 1 is the largest because there all four PMOS are off with 0.8 V
across them, and these models' PMOS leaks 3.4 x more per unit width than
their NMOS (146.6 nA at width 15 against 34.6 nA at width 12, Vgs = 0,
|Vds| = 0.8 V, 53 C; reported Vth -0.356 V and +0.560 V). In state 0 1 only
the two NMOS of A have 0.8 V across them; in 0 0 the series NMOS share it
(stack effect).

Lines (unchanged inputs held at 1):

| Line | Output | Dly0 | Dly1 | Dly2 | C0 | C1 | C2 | C1 - C0 | C2 - C0 |
|---|---|---|---|---|---|---|---|---|---|
| 1 0 | falls | 3.555 ps | 5.635 ps | 18.667 ps | 1.008 fF | 1.950 fF | 8.461 fF | 0.943 fF | 7.454 fF |
| 2 0 | rises | 1.587 ps | 3.307 ps | 10.465 ps | 1.040 fF | 2.013 fF | 8.567 fF | 0.974 fF | 7.527 fF |
| 0 1 | falls | 4.021 ps | 6.060 ps | 19.005 ps | 1.145 fF | 2.112 fF | 8.652 fF | 0.967 fF | 7.507 fF |
| 0 2 | rises | 2.263 ps | 3.779 ps | 10.810 ps | 1.429 fF | 2.381 fF | 8.876 fF | 0.952 fF | 7.447 fF |
| 1 1 | falls | 4.838 ps | 6.897 ps | 20.501 ps | 1.065 fF | 2.060 fF | 8.736 fF | 0.996 fF | 7.672 fF |
| 2 2 | rises | 0.558 ps | 1.853 ps | 6.235 ps | 1.380 fF | 2.422 fF | 9.138 fF | 1.043 fF | 7.758 fF |

Non-switching entries:

| Entry | C0 | C1 | C2 | Where the energy goes |
|---|---|---|---|---|
| 1 2 (A rises, B falls) | 0.485 fF | 0.486 fF | 0.486 fF | short-circuit current: the inputs cross mid-rail 0.5 ps apart, and the NMOS stack and PMOS conduct together; OUT dips only 15-28 mV |
| 2 1 (A falls, B rises) | 0.258 fF | 0.258 fF | 0.258 fF | the same; OUT dips 8-12 mV |
| 1 0, B = 0 | 0.084 fF | 0.084 fF | 0.084 fF | NN charges up through A's NMOS |
| 0 2, A = 0 | 0.084 fF | 0.084 fF | 0.084 fF | NN |
| 0 1, A = 0 | 0.033 fF | 0.033 fF | 0.033 fF | NN |
| 2 0, B = 0 | 0.007 fF | 0.007 fF | 0.006 fF | almost none: NN is left floating |

The non-switching energies hardly depend on the load, since OUT barely
moves. For scale, line 1 0 dissipates 0.5 x VDD^2 x C0 = 322 aJ; entry 1 2
dissipates 155 aJ, about half of that.

Energy balance over each pair of lines (sim 1, 2, 3): dissipated exceeds
the energy in by +2.1 / +1.7 / +0.5 % (2 0 + 1 0), +2.6 / +1.9 / +0.6 %
(0 2 + 0 1) and +2.9 / +2.1 / +0.8 % (2 2 + 1 1). The 1-3 % excess is not
yet explained; it is within the 25 % allowed for an estimate.

For the designer:

- **The `.ic` start is to be used now (designer, 2026-10-22).** The
  testbench above starts from the transient's own DC operating point; that
  is to change. Later, testbenches of larger circuits will start their
  transient with `.ic` right where iVerilog with static timing analysis
  expects the circuit to fail, so that perhaps only two periods need to be
  simulated. The flow (node voltages from iVerilog, used as `.ic` initial
  voltages) is to be set up and debugged on small gates now, while
  simulations are short. **(open)** The questions this raises are to be
  settled before the flow is planned.
- **(open)** Of several held settings that switch the output, "slowest" is
  taken as the largest Dly1.
- IDL_INV1 is used because it gives an input transition of a specified
  time, at a specified time, without adjusting anything per load
  (designer, 2026-10-22). Its k does not change its output edge: its
  current and its internal capacitance both scale with k, and its output is
  a voltage source. k is set from the width as section 2.3 states, though
  any k gives the same edges.

#### 2.4.1 ngspice's `m` and `NF`: what `@dev[ids]` reports

A transistor line in the library can make a wide transistor in two ways,
and ngspice reports the two differently. Anything that reads a device's own
quantities (`@dev[...]`) has to know which is which.

- **`NF` (number of fingers)** belongs to the model. `NF=4` is one
  transistor whose gate is drawn as 4 fingers; `W` is the width of one
  finger, so the transistor's channel width is `W x NF`. The OSDI model
  (BSIM-IMG, `osdi_libs/std28_bsimimg.osdi`) computes that one transistor,
  and every quantity it reports (`@dev[ids]`, `@dev[gm]`, its charges) is
  for all of its fingers.
- **`m` (multiplier)** belongs to the simulator. `m=4` means 4 identical
  transistors in parallel (each with its own `W` and `NF`), sharing all
  four terminals. ngspice computes one of them and multiplies its
  terminal currents by m when it assembles the circuit equations. So the
  circuit sees all 4: supply currents, node voltages, `i(Vsource)` and
  delays are those of 4 devices. **But `@dev[ids]` and the device's other
  operating-point quantities are those of ONE of the m devices.**
- Channel width on a net is therefore `W x NF x m`. `gate_line.py`'s
  `width()` multiplies by both (input capacitance, section 2.3).
- `@dev[vds]` is the voltage between the device's external drain and
  source terminals (the series resistances included). With 0.05 V applied,
  it reports 0.05 V.

Measured on 2026-12-08 with the std28 NMOS (L = F1 x 1.0, W = F1 x 8,
V_GS = V_DS = 0.8 V, `op`; decks in the session scratchpad, not kept):

| Netlist line | `@dev[ids]` | Current from the drain supply |
|---|---|---|
| `NF=1 m=1` | 1.2627e-4 A | 1.2627e-4 A |
| `NF=1 m=4` | 1.2627e-4 A (one device) | 5.0508e-4 A = 4 x 1.2627e-4 A |
| `W = F1 x 32, NF=4 m=1` | 2.2191e-3 A | 2.2191e-3 A |

(The `NF=4` line's 32-wide fingers make 128 units of width, against 32
units for `m=4` of width 8; 2.2191e-3 A is 4.4 x 5.0508e-4 A, not exactly
4 x, because a finger's edges and junctions differ from a separate
device's.)

**What this means for any power measurement:**

- A sum of `@dev[ids] x @dev[vds]` (`gate_line.py`'s E dissipated and its
  leakage, section 2.4) must multiply each term by that transistor's `m`.
  `gate_line.py` does so since 2026-12-08: `device_mults()` reads each
  transistor's `m` from the cell's netlist, and the `PDISS` line is
  `let pdiss = pdiss + m * abs(@dev[ids] * @dev[vds])`. `NF` needs no
  factor.
- An `m` on a subcircuit instance (`X... m=2`) would multiply everything
  inside it. `gate_line.py` stops with "has m != 1; its dissipation is not
  handled" if it meets one; no std28 cell has one.
- Supply-current measurements (`i(VVDD)`, the E in of section 2.4) are
  right either way, as are delays.

**The bug this caused (found 2026-12-08, fixed in SimLib commit 6222ae75).**
Without the factor, every `m>1` transistor's dissipation was counted 1/m
times. In a cell whose output stage is `m=2`, the energy of charging the
load was halved, so K (`k_all`, the slope of C against the output load,
section 2.2; about 1 for one switching output) came out about 0.5, and
about 0.25 for `m=4`. Leakage was too low by the same factors in those
devices. Delays were right. The 10 cells with an `m>1` transistor were
re-run; median K before -> after:

| Cell | K before | K after |
|---|---|---|
| BUF4_10 | 0.494 | 1.007 |
| NAND1_4X1 | 0.759 | 1.015 |
| FADDRB_3X2 | 0.543 | 1.107 |
| HADDRA_2X2 | 0.496 | 1.002 |
| HADDRB_2X2 | 0.494 | 1.004 |
| HADDRC_3X2 | 0.505 | 1.010 |
| KM_NA_BCD | 0.505 | 1.010 |
| KM_NAB_C2_3X1 | 0.258 | 1.034 |
| EXOR_DIFF_GF2 | 1.175 | 2.350 (two outputs switch) |
| EXOR_DIFF_GF3 | 0.976 | 1.952 (two outputs switch) |

How it showed, and how to catch it again: on AB_AC_BC (output stage
`m=4`), the line-and-reverse check of section 2.4 found E in exceeding E
dissipated by 44-70 %. A cell whose K is near 1/m of its output stage's
`m` should be suspected of the same thing.

### 2.5 The table for std28's gates (2026-10-22)

All the inverters, buffers, NAND, NOR, AND, OR and EXOR / EXNOR gates of
diglib28, the two differential EXORs of km_lib, and the single-ended to
differential converters (SNGL2DIFF_1X2 of cstmdig28; S2DIFF_1X2,
SE2DIFF_1X2, SE2DIFFb_1X2 of diglib28), and the full and half adders
(FADDR_3X2, FADDRB_3X2, FADDR, HADDRA, HADDRA_2X2, HADDRB, HADDRB_2X2,
HADDRC, HADDRC_3X2 of diglib28; KM_HADDRC of km_lib) are in
`TechCal/std28/gate_table.yml`. The cells are listed under `table_cells` in
`TechCal/gate_line.yml`. To rebuild and check the whole table (about 25 min):

```bash
cd ~/IC_Design/Testbenches/NgSpice/SimLib
vy gate_line.py std28 --table        # --all for every cell; prints "failed: none"
vy check_gate_table.py std28         # the checks of section 2.4, as a markdown table
```

**Adding a cell (as designs need them; designer, 2026-10-23).** Cells are
added one at a time, whenever a design uses one that isn't in the table; the
other entries are not rerun or changed.

1. Add the cell's symbol name to a group of `table_cells` in
   `TechCal/gate_line.yml`. If it has paired differential inputs, add them to
   `complements` too.
2. If its name doesn't match a pattern of `FUNCS` in `check_gate_table.py`,
   add one: the outputs as a function of the inputs, in the schematic's pin
   order (`vy gate_line.py std28 <CELL> --all --no-run` netlists it).
3. Characterize it: `vy gate_line.py std28 <CELL> --all` (a 3-input cell
   takes 1-2 min). Only that cell's entry is replaced.
4. Check it: `vy check_gate_table.py std28 <CELL>`, and add its row to the
   table below. Explain any exception below the table.

Left out: NOR1_2_10 (its PMOS are `1K` placeholders, not transistors);
BUF8_HV and BUF_HYST_HV (high-voltage devices); EXOR_DIFF_GF (NFET / PFET
subcircuits of another model set). Gate names are <function><drive>_<inputs>X1;
INV3, INV2_10 and BUF4_10 are older cells converted from Viewdraw.

Inputs are listed in the schematic's pin order, which is the order of the
codes in a line's key (AND2_3X1: C A B).

**To fix (designer, 2026-10-23):** all pin orders are defined by
`sim_pinnumber` in the symbols. The schematic's ipin order used here
(`gate_line.py`, `cell_netlist`) was Claude's choice, never approved. Where
the two orders differ the keys are in the wrong order: HADDRC's table order
is A CIN ZERO, its symbol's and Verilog module's CIN A ZERO (also HADDRA*,
HADDRB*; other cells not yet listed). Plan
~/.claude/plans/wow-you-stated-each-linear-cosmos.md, Part C. Widths are of each input.
Codes is the number of change codes that switch an output (the lines);
Switching and Non-sw. count the transitions of each kind. Dly1 range and C0
range are over the gate's lines (the slowest transition of each code); the
leakage range is over its input states.

| Gate | Inputs | Widths | Codes | Switching | Non-sw. | Dly1 range | C0 range | Leakage range | Checks (section 2.4) |
|---|---|---|---|---|---|---|---|---|---|
| INV1_1X1 | IN | 27 | 2 | 2 | 0 | 4.69-5.46 ps | 0.58-0.58 fF | 55.4-239 nW | pass |
| INV2_1X1 | IN | 54 | 2 | 2 | 0 | 2.96-3.88 ps | 0.83-0.84 fF | 55.4-235 nW | pass |
| INV3 | IN | 27 | 2 | 2 | 0 | 4.28-5.06 ps | 0.41-0.42 fF | 27.7-121 nW | pass |
| INV4_1X1 | IN | 108 | 2 | 2 | 0 | 2.15-3.14 ps | 1.65-1.68 fF | 111-470 nW | pass |
| INV6_1X1 | IN | 162 | 2 | 2 | 0 | 1.84-2.85 ps | 2.47-2.52 fF | 166-704 nW | pass |
| INV8_1X1 | IN | 216 | 2 | 2 | 0 | 1.67-2.70 ps | 3.30-3.35 fF | 222-939 nW | pass |
| INV12_1X1 | IN | 324 | 2 | 2 | 0 | 1.49-2.54 ps | 4.95-5.03 fF | 332-1.41e+03 nW | pass |
| INV16_1X1 | IN | 432 | 2 | 2 | 0 | 1.40-2.45 ps | 6.60-6.71 fF | 443-1.88e+03 nW | pass |
| INV20_1X1 | IN | 540 | 2 | 2 | 0 | 1.35-2.40 ps | 8.25-8.39 fF | 554-2.35e+03 nW | pass |
| INV2_10 | IN | 30 | 2 | 2 | 0 | 3.41-5.86 ps | 0.45-0.46 fF | 20.6-175 nW | pass |
| BUF1_1X1 | IN | 12 | 2 | 2 | 0 | 10.20-12.08 ps | 0.45-0.47 fF | 51.1-57.6 nW | pass |
| BUF2_1X1 | IN | 54 | 2 | 2 | 0 | 5.54-5.96 ps | 2.32-2.36 fF | 290-290 nW | pass |
| BUF4_1X1 | IN | 54 | 2 | 2 | 0 | 6.30-6.55 ps | 3.96-4.01 fF | 346-525 nW | pass |
| BUF6_1X1 | IN | 54 | 2 | 2 | 0 | 7.23-7.34 ps | 5.82-5.89 fF | 402-760 nW | pass |
| BUF8_1X1 | IN | 54 | 2 | 2 | 0 | 8.20-8.20 ps | 7.96-8.07 fF | 457-995 nW | pass |
| BUF16_1X1 | IN | 108 | 2 | 2 | 0 | 7.98-7.99 ps | 15.92-16.14 fF | 915-1.99e+03 nW | pass |
| BUF20_1X1 | IN | 108 | 2 | 2 | 0 | 8.92-9.03 ps | 20.85-21.15 fF | 1.03e+03-2.46e+03 nW | pass |
| BUF40_1X1 | IN | 216 | 2 | 2 | 0 | 6.30-6.46 ps | 19.42-19.66 fF | 1.5e+03-2.57e+03 nW | pass |
| BUF80_1X1 | IN | 432 | 2 | 2 | 0 | 4.76-5.18 ps | 21.70-22.03 fF | 2.43e+03-2.79e+03 nW | pass |
| BUF4_10 | IN | 30 | 2 | 2 | 0 | 6.72-7.67 ps | 2.10-2.28 fF | 216-363 nW | pass |
| BUF_HYST | IN | 54 | 2 | 2 | 0 | 14.18-14.62 ps | 7.46-7.67 fF | 538-792 nW | pass |
| NAND1_2X1 | A B | 27 | 6 | 6 | 6 | 3.05-9.63 ps | 0.67-0.89 fF | 31-359 nW | pass |
| NAND1_3X1 | C A B | 27 | 14 | 14 | 42 | 2.35-14.53 ps | 0.77-1.21 fF | 29.4-480 nW | pass |
| NAND1_4X1 | A B C D | 28 | 28 | 28 | 196 | 2.43-12.69 ps | 0.89-2.03 fF | 2.3-525 nW | pass |
| NAND2_2X1 | A B | 54 | 6 | 6 | 6 | 1.85-6.90 ps | 1.01-1.43 fF | 6.53-469 nW | pass |
| NAND2_3X1 | C A B | 54 | 14 | 14 | 42 | 1.41-10.46 ps | 1.20-2.05 fF | 3.41-703 nW | pass |
| NAND4_4X1 | A B C D | 27 | 28 | 28 | 196 | 7.35-25.36 ps | 5.48-6.71 fF | 347-1.01e+03 nW | pass |
| NOR1_2X1 | A B | 27 | 6 | 6 | 6 | 3.94-8.31 ps | 0.66-0.92 fF | 83.1-238 nW | pass |
| NOR1_3X1 | A B C | 27 | 14 | 14 | 42 | 3.30-12.17 ps | 0.74-1.26 fF | 111-238 nW | pass |
| NOR1_4X1 | A B C D | 27 | 28 | 28 | 196 | 3.16-15.63 ps | 0.64-1.44 fF | 7.01-120 nW | pass |
| NOR2_2X1 | A B | 54 | 6 | 6 | 6 | 2.84-5.98 ps | 0.96-1.50 fF | 37.4-234 nW | pass |
| NOR2_3X1 | A B C | 54 | 14 | 14 | 42 | 2.42-8.87 ps | 1.12-2.17 fF | 20.1-233 nW | pass |
| NOR4_4X1 | A B C D | 27 | 28 | 28 | 196 | 8.16-23.23 ps | 5.34-6.77 fF | 460-645 nW | pass |
| OR2_2X1 | A B | 54 | 6 | 6 | 6 | 4.90-8.88 ps | 2.55-3.06 fF | 92.8-346 nW | pass |
| OR2_3X1 | C A B | 54 | 14 | 14 | 42 | 4.48-12.30 ps | 2.74-3.76 fF | 75.5-403 nW | pass |
| OR4_2X1 | A B | 54 | 6 | 6 | 6 | 5.16-10.08 ps | 4.23-4.77 fF | 148-582 nW | pass |
| OR4_3X1 | C A B | 27 | 14 | 14 | 42 | 5.74-20.31 ps | 4.25-6.78 fF | 239-585 nW | pass |
| OR4_4X1 | A B C D | 27 | 28 | 28 | 196 | 5.59-25.39 ps | 4.13-7.91 fF | 118-587 nW | pass |
| AND2_2X1 | A B | 54 | 6 | 6 | 6 | 4.35-9.21 ps | 2.56-2.95 fF | 241-525 nW | pass |
| AND2_3X1 | C A B | 54 | 14 | 14 | 42 | 3.89-12.89 ps | 2.81-3.57 fF | 238-760 nW | pass |
| AND2_4X1 | C A B D | 27 | 28 | 28 | 196 | 4.76-20.95 ps | 2.37-3.67 fF | 236-542 nW | pass |
| AND4_2X1 | A B | 54 | 6 | 6 | 6 | 4.69-10.35 ps | 4.23-4.77 fF | 476-582 nW | pass |
| AND4_3X1 | C A B | 27 | 14 | 14 | 42 | 5.16-20.01 ps | 4.01-6.77 fF | 471-498 nW | pass |
| AND4_4X1 | D C A B | 27 | 28 | 28 | 196 | 5.27-26.74 ps | 4.10-8.41 fF | 471-601 nW | pass |
| EXOR1_2X1 | A B | 81 | 4 | 8 | 4 | 8.44-10.20 ps | 1.82-2.18 fF | 326-685 nW | pass |
| EXNOR1_2X1 | A B | 81 | 4 | 8 | 4 | 8.44-10.12 ps | 1.82-2.18 fF | 158-517 nW | pass |
| EXNOR1_4X1 | A B (+AN=~A BN=~B) | 27 | 4 | 8 | 4 | 7.54-9.27 ps | 0.61-0.94 fF | 47.6-222 nW | pass |
| EXOR_DIFF_GF2 | BP AP (+AN=~AP BN=~BP) | 72 | 4 | 8 | 4 | 10.07-10.07 ps | 12.72-12.72 fF | 2.44e+05-2.44e+05 nW | pass |
| EXOR_DIFF_GF3 | BP AP (+AN=~AP BN=~BP) | 108 | 4 | 8 | 4 | 4.65-4.65 ps | 7.39-7.39 fF | 2.15e+03-2.15e+03 nW | pass |
| SNGL2DIFF_1X2 | IN | 54 | 2 | 2 | 0 | 7.48-7.58 ps | 11.66-12.06 fF | 927-1.11e+03 nW | pass |
| S2DIFF_1X2 | IN | 54 | 2 | 2 | 0 | 7.48-7.58 ps | 11.66-12.06 fF | 927-1.11e+03 nW | pass |
| SE2DIFF_1X2 | IN E | 27/93 | 6 | 6 | 6 | 8.77-13.70 ps | 13.40-17.17 fF | 930-1.39e+03 nW | pass |
| SE2DIFFb_1X2 | IN E | 27/93 | 6 | 6 | 6 | 8.09-12.86 ps | 4.94-7.91 fF | 467-800 nW | pass |
| S2DIFFB_1X2 | IN | 54 | 2 | 2 | 0 | 7.48-7.58 ps | 11.66-12.06 fF | 927-1.11e+03 nW | none (S2DIFF with more drive; IN feeds a pass gate, 2026-10-27) |
| FADDR_3X2 | CIN A B | 81/108 | 20 | 44 | 12 | 10.54-23.65 ps | 6.20-8.33 fF | 460-643 nW | pass |
| FADDRB_3X2 | CIN A B | 81/108 | 20 | 44 | 12 | 9.38-25.32 ps | 4.80-9.66 fF | 482-745 nW | pass |
| FADDR | CIN A B | 81/108 | 20 | 44 | 12 | 10.54-23.65 ps | 6.20-8.33 fF | 460-643 nW | pass |
| HADDRA | A CIN | 81 | 6 | 10 | 2 | 4.77-14.01 ps | 3.62-5.71 fF | 514-816 nW | pass |
| HADDRA_2X2 | A CIN | 40 | 6 | 10 | 2 | 6.93-20.79 ps | 2.23-5.08 fF | 458-534 nW | pass |
| HADDRB | A CIN | 81 | 6 | 10 | 2 | 5.26-14.11 ps | 3.78-5.80 fF | 338-636 nW | pass |
| HADDRB_2X2 | A CIN | 44 | 6 | 10 | 2 | 6.78-19.38 ps | 2.48-4.44 fF | 217-436 nW | pass |
| HADDRC | A CIN ZERO | 54/135 | 20 | 36 | 20 | 4.90-14.08 ps | 4.33-10.39 fF | 918-1.27e+03 nW | none (new circuit, 2026-10-23, below) |
| HADDRC_3X2 | A CIN ZERO | 24/48 | 20 | 36 | 20 | 4.46-18.01 ps | 1.01-5.97 fF | 313-763 nW | C−C0 above 1.3 x CL: SUM glitch (below) |
| KM_HADDRC | A CIN ZERO | 54/81 | 20 | 36 | 20 | 4.12-14.98 ps | 0.96-6.30 fF | 346-814 nW | C−C0 above 1.3 x CL: SUM glitch (below) |
| KM_MXB4_3X1 | SN A B | 27/81 | 22 | 32 | 24 | 12.01-16.49 ps | 5.17-7.23 fF | 307-753 nW | none (new circuit, 2026-10-26; OUT = SN ? B : A) |
| KM_ENBL_BFR2A | DP ENP (+DN=~DP ENN=~ENP) | 54/63/72 | 6 | 6 | 6 | 6.84-13.25 ps | 5.04-7.75 fF | 578-951 nW | enable off (1 1 -> 1 0, 1 1 -> 0 0): C−C0 1.37-1.45 x CL, the keeper (TRY4/TRY5) fighting TRY6/TRY7; function correct (2026-10-26) |

All 63 cells pass every check of section 2.4, except three HADDRC
transitions whose SUM glitches (below). AND2_4X1, AND4_3X1,
AND4_4X1 and EXOR_DIFF_GF2 were characterized again after the designer's
corrections (below), with the same results as the `--table` run.

Library errors the function check found, corrected by the designer
(2026-10-22, 14:34-14:41; the table is of the corrected cells):

- **AND2_4X1, AND4_3X1, AND4_4X1 computed NAND, not AND.** Each was a NAND
  array followed by a non-inverting buffer (BUF2_1X1, BUF4_1X1, BUF4_1X1),
  so every one of their entries (224, 56, 224) had the output inverted,
  against their Verilog models (`DG_AND4_4X1`: `OUT = A & B & C & D`).
  AND4_4X1 was the same circuit as NAND4_4X1. Now each ends in an inverter
  (INV2_1X1, INV4_1X1, INV4_1X1). AND4_4X1 is used in KM_CNTR6_A and in
  test schematics (TST_AND4_4X1, TST_DIG_GTS2, TST_LGC_GTS), which had the
  wrong function until then.
- **EXOR_DIFF_GF2's OP was AP xnor BP**, while EXOR_DIFF_GF3's OP is
  AP xor BP. Now both are AP xor BP. They have no Verilog model.

Other findings:

- **HADDRC redesigned (designer, 2026-10-23).** N2 = A ⊕ CIN now comes from
  two KM_TRN_ARRY2B_12 fed by A, AN, CIN, CINN, and SUM = NOR(ZB, N2) with
  ZB = BUF(ZERO), so ZERO and N2 reach SUM through the same number of stages.
  No transition is flagged (the old circuit had two, 1.90 and 2.03 × CL);
  energy is about 67 % higher (mean C1 over the 56 transitions 6.70 against
  4.02 fF), leakage 918–1265 nW against 346–778 nW, Dly1 4.9–14.1 ps. The
  text below is the old circuit, as HADDRC_3X2 and KM_HADDRC still are.
- **A SUM glitch in HADDRC (old circuit), HADDRC_3X2 and KM_HADDRC (2026-10-23).**
  - *The circuit (HADDRC.sch).* Three stages lead to SUM:
    1. N1 = NOR(A, CIN) (XTARY_0, XTARY_1); COUT = INV(N1) = A | CIN;
    2. N2 = A XOR CIN (XTARY1, a complex gate: pulled down by A·CIN or by
       N1, pulled up through a PMOS gated by N1 in series with
       NAND(A, CIN)), so N2 can rise only after N1 has fallen;
    3. SUM = NOR(ZERO, N2) (XTARY1_0, XTARY1_1) = ~ZERO & ~(A XOR CIN).
    ZERO reaches SUM through one stage; CIN or A through three.
  - *The transition* (A held at 0; CIN 0 → 1 and ZERO 1 → 0 together,
    `0 0 1 -> 0 1 0`). SUM is 0 before (ZERO = 1) and 0 after (N2 = 1).
    In between (no load; times at 0.4 V, drivers switching at 10 ps):
    1. 15.6 ps CIN rises; 16.1 ps ZERO falls. SUM's NOR now has both inputs
       low (N2 is still 0), so SUM is pulled up.
    2. 18.9 ps SUM passes 0.4 V upwards.
    3. 19.9 ps N1 falls; 21.1 ps COUT rises (the correct change).
    4. 23.4 ps N2 rises, turning SUM's NOR off again.
    5. 26.2 ps SUM passes 0.4 V downwards. Peak 0.79 V (VDD = 0.8 V): a full
       pulse about 7 ps wide.
    With the INV2_1X1 load SUM peaks at 0.56 V; with the INV16_1X1 load at
    0.14 V (the load slows SUM more than the pulse lasts). A rising instead
    of CIN (`0 0 1 -> 1 0 0`) is the same. HADDRC_3X2 peaks at 0.82, 0.79
    and 0.23 V.
  - *Why the check flags it.* C1 - C0 is the extra C from loading the
    outputs; charging one switching output's load once adds about CL, so the
    check allows up to 1.3 x CL per switching output. Here only COUT
    switches, but SUM's load is charged and discharged by the pulse too:
    C1 - C0 = 1.75 fF = 1.90 x CL, against 0.86 fF (0.93 x CL) for a
    transition where COUT alone switches without a pulse (`1 1 0 -> 0 0 0`).
    At the INV2_1X1 load the transition costs 7.88 fF instead of about 7.0.
  - *Kept.* The entries are what the circuit dissipates; the final outputs
    are correct (the function check passes). The pulse occurs only when ZERO
    falls within about 7 ps of CIN or A rising. If SUM drives a latch or
    clock, the pulse could matter logically; that is the designer's call.
  - FADDR has the same parts as FADDR_3X2 (only instance names differ), and
    its entries are identical.
- **A false operating point.** For NOR1_2X1 at A = B = 1 ngspice's `op`
  reported convergence to a solution with |Vds| ~ 2e7 V (leakage 124 kW).
  Starting straight with gmin stepping (`.option noopiter`), without
  `rshunt`, or with `rshunt = 1e9` all give 136.8 nW. The gate decks add
  `noopiter` (`deck_options` in `TechCal/gate_line.yml`); the |Vds| guard
  of section 2.4 stops any deck that still finds such a solution. With
  `noopiter`, NAND2_2X1's results are unchanged to the last digit.
- **Loads add less than CL where a small stage drives a large output
  stage:** BUF6_1X1 to BUF40_1X1, NAND4_4X1, NOR4_4X1, OR4_*, AND2_4X1,
  AND4_* (C1 - C0 or C2 - C0 down to 0.25 x CL, in AND4_4X1; BUF20_1X1
  0.48-0.61). Measured on BUF8_1X1 (INV2_1X1 driving
  INV8_1X1), the output stage's short-circuit energy falls as the load
  slows the output: from no load to the INV2_1X1 load it falls 0.118 fJ
  while the load adds 0.5 CL VDD^2 = 0.295 fJ, so +0.177 fJ, against
  +0.184 fJ measured; to the INV8_1X1 load, +0.913 fJ against +0.944 fJ
  (measured when the third load was INV8_1X1's, before 2026-10-23).
  Measured again on BUF80_1X1 (INV16_1X1 driving 4 x INV20_1X1; all
  transistors `m=1`, `NF=1`), 2026-12-08, IN rising (OUT rising), from no
  load to CL = 7.369 fF: the output stage's PMOS dissipates +2.19 fJ (the
  load's 0.5 CL VDD^2 = 0.5 x 7.369 fF x 0.64 V^2 = 2.36 fJ), its NMOS,
  which carries only short-circuit current, -0.78 fJ, and the first stage
  -0.20 fJ. Net +1.21 fJ, so C2 - C0 = 2 x 1.21 fJ / 0.64 V^2 = 3.77 fF
  and K = 3.77 / 7.369 = 0.51. The line-and-reverse energy check balances
  to 1.0 %, so the |ids x vds| sum misses nothing: K < 1 is real
  dissipation, not an error. K by buffer (median `k_all`): BUF4_1X1 1.007,
  BUF8_1X1 0.902, BUF16_1X1 0.813, BUF20_1X1 0.698, BUF40_1X1 0.600,
  BUF80_1X1 0.538. Consequence for loads beyond L2 = 7.369 fF: the
  short-circuit energy that a load removes cannot fall below zero, so K
  rises towards 1 at large loads; extrapolating C0 + K x CL with K ~ 0.5
  under-counts. Resolved 2026-12-08 by measuring inverters and buffers at
  loads scaled to their output inverter (section 2.3): BUF80_1X1 at 0, 73.7,
  147.4, 294.8 fF gives K = 0.966 (rising) and 0.967 (falling).
- **Static current in EXOR_DIFF_GF2.** It has diode-connected PMOS loads
  (NMP1A, NMP1B: gate on drain), so it draws a static current in every
  state: its "leakage" is 244 uW, the same in all four. EXOR_DIFF_GF3 draws
  2.15 uW in every state. Both swing to within 45 mV of the rails.
- **Complementary inputs.** EXNOR1_4X1 (A, B, AN, BN) and the two EXOR_DIFF
  cells are driven as in section 2.1; EXNOR1_4X1 behaves as a 2-input XNOR,
  with 4 lines.
- **The converters.** S2DIFF_1X2 and SNGL2DIFF_1X2 are the same circuit:
  OUTP = IN through two inverters, OUTN = ~IN through an always-on
  transmission gate and an inverter, with a cross-coupled inverter pair
  between OUTP and OUTN. SE2DIFF_1X2 gates both paths with E (OUTP =
  IN & E, OUTN = ~(IN & E)); SE2DIFFb_1X2 is SE2DIFF_1X2 without the
  cross-coupled pair. For gates whose outputs switch together the table
  also keeps each output's delay (`dly_out_ps`); docs/FlipFlop_101.md section 2
  asks that the converters' two outputs change at the same time. The skew,
  Dly(OUTP) - Dly(OUTN), at no load / INV2_1X1 / INV8_1X1 (measured before
  2026-10-23, when the third load was INV8_1X1's; the table's third load is
  now INV16_1X1's):

| Cell | Line | OUTP | Skew |
|---|---|---|---|
| S2DIFF_1X2 | 1 (IN rises) | rises | 0.15 / 0.13 / -0.03 ps |
| S2DIFF_1X2 | 2 (IN falls) | falls | 0.61 / 0.69 / 0.89 ps |
| SE2DIFF_1X2 | 1 0 (IN rises, E = 1) | rises | 3.40 / 3.63 / 3.83 ps |
| SE2DIFF_1X2 | 0 1 (E rises, IN = 1) | rises | 2.45 / 2.69 / 2.98 ps |
| SE2DIFF_1X2 | 2 0 (IN falls, E = 1) | falls | 1.57 / 1.68 / 1.88 ps |
| SE2DIFF_1X2 | 0 2 (E falls, IN = 1) | falls | -0.08 / -0.09 / -0.02 ps |
| SE2DIFFb_1X2 | 1 0 (IN rises, E = 1) | rises | 6.64 / 6.82 / 7.30 ps |
| SE2DIFFb_1X2 | 0 1 (E rises, IN = 1) | rises | 4.75 / 4.95 / 5.48 ps |
| SE2DIFFb_1X2 | 2 0 (IN falls, E = 1) | falls | 4.27 / 4.12 / 3.91 ps |
| SE2DIFFb_1X2 | 0 2 (E falls, IN = 1) | falls | -0.95 / -0.96 / -0.97 ps |

  S2DIFF_1X2's outputs are matched to under 0.9 ps. In the enabled
  converters OUTN leads, by up to 3.8 ps with the cross-coupled pair
  (SE2DIFF_1X2) and up to 7.3 ps without it (SE2DIFFb_1X2), which the
  gated twins use as their clock converter (docs/FlipFlop_101.md section 2).
  **(open)** For the designer: acceptable at a 100 ps period?

  Each row of the skew table comes from one deck in
  `TechCal/std28/gates/`, named by the codes of section 2.4 (`1` rises,
  `2` falls, `h0` / `h1` held at 0 / 1; inputs in pin order IN, E):

| Row | Deck |
|---|---|
| 1 0 (IN rises, E = 1) | `<cell>_IN1_Eh1.sp` |
| 0 1 (E rises, IN = 1) | `<cell>_INh1_E1.sp` |
| 2 0 (IN falls, E = 1) | `<cell>_IN2_Eh1.sp` |
| 0 2 (E falls, IN = 1) | `<cell>_INh1_E2.sp` |

  with `<cell>` SE2DIFF_1X2 or SE2DIFFb_1X2 (S2DIFF_1X2 has only IN:
  `S2DIFF_1X2_IN1.sp`, `S2DIFF_1X2_IN2.sp`). To rerun one with ngspice
  alone:

  ```bash
  cd ~/IC_Design/Testbenches/NgSpice/SimLib/TechCal/std28/gates
  ngspice -b SE2DIFFb_1X2_IN1_Eh1.sp | grep "^sim"
  ```

  Each `sim` line gives Dly(OUTP) and Dly(OUTN); the skew is their
  difference (sim 1: 11.50 - 4.87 = 6.64 ps).

  These are SE2DIFFb_1X2 and SE2DIFF_1X2 as they were up to 2026-10-22.
  SE2DIFFb_1X2.sch was changed on 2026-10-22 (as saved at 20:01): its
  output inverters are 2x (XTARY1_2..3, XTARY2_8..9) instead of 4x, it has
  no cross-coupled pair, and 1.8 fF is on TR0. `gate_table.yml` has been
  re-run for this circuit; the skew table above and the stage table below
  have not.

  The two cells share one Verilog model, DG_SE2DIFF_1X2, but they are
  different circuits. Each is characterized on its own testbench, and each
  instance in a design is charged its own cell's numbers
  (docs/Library_Characterization.md, "Numbers per cell").

  Node names, from the cells' netlists. With E = 1:
  - XTARY1 is a NAND2 (IN, E) with output INV0. It pulls INV0 down through
    two 12-wide NMOS in series, gate IN on top and gate E below; SN is the
    node between them.
  - XTARY1_2..5 are four unit arrays in parallel, input INV0, output OUTP:
    one 4x inverter, 108 of gate width on INV0.
  - XTARY2 is a transmission gate from IN to TR0: one 12-wide NMOS gated by
    E and two 15-wide PMOS gated by EN (= ~E, from XX1), in parallel. Its
    NMOS from TR0 to VSS is off.
  - XTARY2_8..11 are a second 4x inverter, input TR0, output OUTN.
  - SE2DIFF_1X2 also has a cross-coupled pair: XTARY_12/13 (input OUTP,
    output OUTN, 2x) and XTARY1_14/15 (input OUTN, output OUTP, 2x).

  `~/IC_Design/Testbenches/NgSpice/TST_SE2DIFFb_1X2/SE2DIFFb_1X2_skew.sp`
  (hand-written; the netlist of `SE2DIFFb_1X2_IN1_Eh1.sp`, sim 1: IN rises,
  E = 1, no load) plots OUTP, OUTN, INV0, SN, TR0 and EN and prints the
  delay of each stage. A second copy of the cell has IN driven by a real
  INV2_1X1 instead of the ideal driver. Run `ngspice SE2DIFFb_1X2_skew.sp`
  in that directory for the plots, or `ngspice -b` for the delays only.
  Delays in ps, each from IN's 50 % crossing; the SE2DIFF_1X2 column is the
  same testbench with that cell's netlist:

| Stage | SE2DIFFb_1X2, ideal IN driver | SE2DIFFb_1X2, IN from INV2_1X1 | SE2DIFF_1X2, ideal IN driver |
|---|---|---|---|
| IN -> INV0 (NAND2, INV0 falls) | 11.15 | 12.10 | 12.63 |
| INV0 -> OUTP (4x inverter) | 0.35 | 0.30 | -1.83 |
| IN -> TR0 (transmission gate) | 2.67 | 2.61 | 2.61 |
| TR0 -> OUTN (4x inverter) | 2.19 | 2.37 | 4.79 |
| skew Dly(OUTP) - Dly(OUTN) | 6.64 | 7.42 | 3.40 |

  - **The skew is in the first stage.** Both paths end in a 4x inverter
    with the same 108 of gate width on its input. INV0 is discharged by the
    NAND2 through two series NMOS (11-13 ps). TR0 is charged from IN through
    three devices in parallel (2.6 ps). That is roughly a 6x difference in
    conductance, for a 4-5x difference in delay.
  - **The input edge is not the cause.** With IN driven by a 1 ps step
    instead of the ideal driver, SE2DIFFb_1X2's IN -> INV0 is 9.38 ps,
    IN -> TR0 is 1.73 ps, and the skew 6.31 ps. Driving IN from a real
    INV2_1X1 makes the skew larger (7.42 ps).
  - **INV0 -> OUTP is short (0.35 ps) only because INV0 falls slowly:**
    OUTP starts to switch before INV0 reaches 50 %. INV0 is still at 0.34 V
    at t = 30 ps, about 14 ps after IN's crossing.
  - **SE2DIFF_1X2's cross-coupled pair hides the skew; it doesn't remove
    it.** Its first stages are as slow as SE2DIFFb_1X2's. OUTN falls first,
    so the OUTN -> OUTP inverter starts pulling OUTP up before INV0 reaches
    50 % (INV0 -> OUTP is negative), and the OUTP -> OUTN inverter, its
    input OUTP still low, holds OUTN up (TR0 -> OUTN 2.19 -> 4.79 ps).
  - **The falling-IN row agrees.** When IN falls, the NAND pulls INV0 up
    through a single PMOS, with no stack, and SE2DIFFb_1X2's skew is
    4.27 ps instead of 6.64 ps.

## 3. Use in static analysis

The table is also the source of async-cell energy in the digital power
estimate: `docs/Power_Estimation.md` §7 (2026-10-23) charges each input
transition of an async instance its line, C(t) = C0(t) + Σ K_o(t)·C_L,o,
plus the leakage per input state × time. The interpolation below is the same
calculation for one output load.

A gate's delay at load C is interpolated in Dly0..Dly2 against C (0,
c_w x 54, c_w x 432); its dissipation, as 0.5 x VDD^2 x C, likewise from
C0..C2 (linearly). A non-switching transition's dissipation is interpolated
the same way from its entry. To these is added the leakage: each gate's
leakage power in its input state x the time in that state.

- **(open)** Where the table lives (`TechCal/<tech>/gate_table.yml` or
  `PowerConfig/gate_table.yml`) and the first gates to add.
- **(open)** The latch (LTCHSN_4X1) and the splitters: in this table, with
  setup/hold kept in `PowerConfig/block_timing.yml`, or separately.
