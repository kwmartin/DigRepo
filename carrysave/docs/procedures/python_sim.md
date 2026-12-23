# Simulating a circuit in Python (procedure dsp-sim)

How to simulate a DSP circuit bit-accurately in Python before (and after) it is built. There are two routes:

| Route | For | Model | Section |
|---|---|---|---|
| A | filters whose coefficients are shifts (k = 2^−shift) | a DSP block YAML in `dsp/`, simulated by `dsp_sim.py` | 1, 2 |
| B | resonators, oscillators, anything with multipliers (e.g. LDI_RSNTR4) | an integer model, a program under `models/<circuit family>/`, checked against `Struct` of the cell's SimLib YAML | 3 |

Both routes end the same way: the outputs are analysed (spectrum or frequency response) as in
`docs/procedures/analysis.md`, and every result file and plot is recorded in `developments.yml` and listed in
`docs/results.md`. The worked example of route A is the third-order filter of `docs/designs/Filter_3E.pdf` (results:
`docs/designs/filter_3e.md`). The rules for generating the schematic afterwards are in
`docs/procedures/xschem_drawing.md`.

Run every command from the project root, `/home/Dropbox/programming/Python/CarrySave`: the
scripts find `lib/` from the current directory. `vy` is the designer's alias for the shared venv's
python, `/home/Dropbox/programming/Python/lib/venv312/bin/python3`.

## 1. Making the YAML file

One file describes the block's architecture. It drives the Python simulation now and the
schematic generation later (in SimLib). Example: `dsp/filter_3e.yml`.

1. Write the difference equations from the figure. Name the registers R1, R2, ... from left to
   right. For Filter_3E (x = In, Out = R4):

   ```
   R1_in = R1 + k1*x  - k1*R3
   C     = R2 + k2*R1 - k2*R3
   R2_in = C
   R3_in = C + k3*x
   R4_in = R4 + k4*R3 - k4*R4
   ```

2. Fill in the sections:

   | section | contents |
   |---|---|
   | `block` | `name` (it also names the output files, in lower case), `figure`, `width` (datapath bits, two's complement) |
   | `coeffs` | each k: `shift` (the arithmetic shift right used now) and `value` (2**-shift, used by the float model and later by multipliers) |
   | `cells` | each library cell the block uses: `kind` (csa, cpa or reg), `py` (the `lib/TwosCmpltLib.py` function the simulation calls, for csa cells), `function` |
   | `inputs`, `outputs` | data pins; an output names the register it comes `from` |
   | `control`, `supply` | CLK, INIT; VDD, VSS (schematic only) |
   | `registers` | each register: `cell`, `d` (the net driving its input), `init_value` (loaded by INIT) |
   | `operations` | the combinational logic, in evaluation order (see below) |
   | `sim` | `cycles`, `impulse` (the value of X at cycle 0; X is 0 afterwards), `out_dir` |
   | `figure` | optional: the signal-flow-graph figure for papers, drawn by `tools/sfg_draw.py` (`docs/procedures/sfg_figures.md`) |

3. List the `operations` so that a net is used only after the operation that drives it:

   - `coef`: `out = in * coeff`; at present `in >> shift`, sign-extended. Give every use of a
     coefficient its own operation (x·k1 and x·k3 are separate), so that each can later become its
     own multiplier. Shifts are applied to each operand before the add or subtract.
   - `csa`: a carry-save adder with `plus: [...]`, `minus: [...]` and `out: [sum, carry]`, where
     sum + carry = Σplus − Σminus. The `cell` must take the terms in that order: CSA24_A2S1 is
     plus[0] + plus[1] − minus[0], and CSA24_A3 is plus[0] + plus[1] + plus[2].
   - `cpa`: a carry-propagate adder (CLA24), `out = in[0] + in[1]`. Every register is loaded
     from a cpa output, a resolved value.

   In Filter_3E, R3_in is taken from C's carry-save pair (s2, c2) plus x·k3 through a CSA24_A3,
   so it doesn't wait for C's carry-propagate adder.

4. **Every word width, truncation and rounding is a decision for the designer, made before the YAML is used to
   generate anything** (designer, 2026-12-03; required step). List each place where bits are dropped or a width is
   chosen: register widths, which bits of a sum load a register (e.g. `WS[22:3]`), multiplier input and output
   slices, coefficient widths, truncation or rounding to nearest. For each, give at least one alternative that keeps
   the bits (e.g. a 24-bit register, KM_REGS24, feeding its top 20 bits to a 20-bit multiplier input), simulate both
   in Python and report the difference by the figure of merit (for oscillators and resonators: the largest spur near
   the frequency of interest, `docs/designs/ldi_resonator.md`). The designer chooses. Record the choice and its reason in the
   block's entry in `docs/procedures/flow.md`. When no reason is recorded for an existing choice, say "no recorded reason";
   never construct one. Why: LDI_RSNTR1 and LDI_RSNTR2 were generated with 20-bit loop registers loaded from
   `VS[22:3]`, `WS[22:3]` (3 bits below the output unit dropped every period) without this step; the Python
   24-bit loop later left 17–27 dB less noise (`docs/designs/ldi_resonator.md`, "24-bit loop").

5. For a variant, copy the file and change only what differs. `dsp/filter_3e_k8.yml` differs
   from `dsp/filter_3e.yml` only in `block.name` (FILTER_3E_K8) and `coeffs` (shift 3, value 0.125).

6. **Example: `dsp/filter_3e.yml` in full**, as of commit d649003 (2026-12-07). The values, the part written for
   each block, are in **bold**; everything else (keys, layout, comments) is the template, the same in every block
   YAML. The `figure:` section is optional (step 2, `docs/procedures/sfg_figures.md`).

<pre>
# Architecture of the third-order filter in docs/designs/Filter_3E.pdf.
# One file drives both the Python simulation and (later, in SimLib) the schematic generation.
# Equations and update rule: docs/procedures/xschem_drawing.md, section "Filter_3E".

block:
  name: <b>FILTER_3E</b>
  figure: <b>docs/designs/Filter_3E.pdf</b>
  width: <b>24</b>                 # every datapath word, two's complement
  python_lib: <b>lib/TwosCmpltLib.py</b>

# Coefficients. Now: arithmetic shift right by `shift` bits (k = 2**-shift).
# Later: replaced by a multiplier cell, with `value` used instead of `shift`.
coeffs:
  k1: {shift: <b>2</b>, value: <b>0.25</b>}
  k2: {shift: <b>2</b>, value: <b>0.25</b>}
  k3: {shift: <b>2</b>, value: <b>0.25</b>}
  k4: {shift: <b>2</b>, value: <b>0.25</b>}

# Library cells the generator may place (std28_lib km_lib/sym/&lt;cell&gt;.sym). `py` is the
# TwosCmpltLib function the simulation calls; `function` is what SUM + CRY (or OUT) equals.
# `pins`: in sim_pinnumber order (1, 2, ...), as in the .sym (checked 2026-11-26).
# CSA CRY is already shifted (CRY[0] is a tie: high in A2S1, low in A3), so SUM + CRY needs no
# extra wiring. KM_REGS24: Q &lt;= IN_ on the falling edge of CLK; INIT high loads SET_.
cells:
  CSA24_A3:
    {kind: <b>csa</b>, py: <b>csA3</b>,   function: <b>"A + B + C"</b>,
     pins: [<b>"A[23:0]"</b>, <b>"B[23:0]"</b>, <b>"CRY[24:0] out"</b>, <b>"C[23:0]"</b>, <b>"SUM[24:0] out"</b>, <b>"VDD,VSS"</b>]}
  CSA24_A2S1:
    {kind: <b>csa</b>, py: <b>csA2S1</b>, function: <b>"A + B - C"</b>,
     pins: [<b>"A[23:0]"</b>, <b>"B[23:0]"</b>, <b>"CRY[24:0] out"</b>, <b>"C[23:0]"</b>, <b>"SUM[24:0] out"</b>, <b>"VDD,VSS"</b>]}
  CLA24:
    {kind: <b>cpa</b>, function: <b>"S = A + B + CI"</b>,
     pins: [<b>"A[23:0]"</b>, <b>"B[23:0]"</b>, <b>"CI"</b>, <b>"CO out"</b>, <b>"G out"</b>, <b>"P out"</b>, <b>"S[23:0] out"</b>, <b>"VDD,VSS"</b>]}
  KM_REGS24:
    {kind: <b>reg</b>, function: <b>"Q &lt;= D on clock edge"</b>,
     pins: [<b>"CLK"</b>, <b>"INIT"</b>, <b>"IN_[23:0]"</b>, <b>"QN[23:0] out"</b>, <b>"QP[23:0] out"</b>, <b>"SET_[23:0]"</b>, <b>"VDD,VSS"</b>]}

inputs:
  - {name: <b>X</b>, width: <b>24</b>}
control:                    # not part of the arithmetic; wired to every register
  clock: <b>CLK</b>
  init: <b>INIT</b>                # loads every register with its `init_value` below
supply: [<b>VDD</b>, <b>VSS</b>]
outputs:
  - {name: <b>OUT</b>, from: <b>R4</b>}

# Registers, left to right in the figure. `d` names the net driving the register input.
registers:
  R1: {cell: <b>KM_REGS24</b>, d: <b>r1_d</b>, init_value: <b>0</b>}
  R2: {cell: <b>KM_REGS24</b>, d: <b>r2_d</b>, init_value: <b>0</b>}   # z^-1 in the second integrator's feedback
  R3: {cell: <b>KM_REGS24</b>, d: <b>r3_d</b>, init_value: <b>0</b>}
  R4: {cell: <b>KM_REGS24</b>, d: <b>r4_d</b>, init_value: <b>0</b>}

# Combinational operations, in evaluation order. A net is used only after the operation that
# drives it. Each coefficient use is its own operation, so each can later become its own multiplier.
#   coef: out = in * coeff     (now: in &gt;&gt; shift, sign extended; in a schematic, bus wiring only)
#   csa:  (sum, carry) with sum + carry = plus[0] + plus[1] ... - minus[0] ...
#   cpa:  out = in[0] + in[1]
operations:
  # coefficient terms
  - {name: <b>x_k1</b>,  op: <b>coef</b>, coeff: <b>k1</b>, in: <b>X</b>,  out: <b>x_k1</b>}
  - {name: <b>r3_k1</b>, op: <b>coef</b>, coeff: <b>k1</b>, in: <b>R3</b>, out: <b>r3_k1</b>}
  - {name: <b>r1_k2</b>, op: <b>coef</b>, coeff: <b>k2</b>, in: <b>R1</b>, out: <b>r1_k2</b>}
  - {name: <b>r3_k2</b>, op: <b>coef</b>, coeff: <b>k2</b>, in: <b>R3</b>, out: <b>r3_k2</b>}
  - {name: <b>x_k3</b>,  op: <b>coef</b>, coeff: <b>k3</b>, in: <b>X</b>,  out: <b>x_k3</b>}
  - {name: <b>r3_k4</b>, op: <b>coef</b>, coeff: <b>k4</b>, in: <b>R3</b>, out: <b>r3_k4</b>}
  - {name: <b>r4_k4</b>, op: <b>coef</b>, coeff: <b>k4</b>, in: <b>R4</b>, out: <b>r4_k4</b>}

  # R1_in = R1 + k1*X - k1*R3
  - {name: <b>csa1</b>, op: <b>csa</b>, cell: <b>CSA24_A2S1</b>, plus: [<b>R1</b>, <b>x_k1</b>], minus: [<b>r3_k1</b>], out: [<b>s1</b>, <b>c1</b>]}
  - {name: <b>cpa1</b>, op: <b>cpa</b>, cell: <b>CLA24</b>, in: [<b>s1</b>, <b>c1</b>], out: <b>r1_d</b>}

  # C = R2_in = R2 + k2*R1 - k2*R3
  - {name: <b>csa2</b>, op: <b>csa</b>, cell: <b>CSA24_A2S1</b>, plus: [<b>R2</b>, <b>r1_k2</b>], minus: [<b>r3_k2</b>], out: [<b>s2</b>, <b>c2</b>]}
  - {name: <b>cpa2</b>, op: <b>cpa</b>, cell: <b>CLA24</b>, in: [<b>s2</b>, <b>c2</b>], out: <b>r2_d</b>}

  # R3_in = C + k3*X, taken from C's carry-save form so it doesn't wait for cpa2
  - {name: <b>csa3</b>, op: <b>csa</b>, cell: <b>CSA24_A3</b>, plus: [<b>s2</b>, <b>c2</b>, <b>x_k3</b>], minus: [], out: [<b>s3</b>, <b>c3</b>]}
  - {name: <b>cpa3</b>, op: <b>cpa</b>, cell: <b>CLA24</b>, in: [<b>s3</b>, <b>c3</b>], out: <b>r3_d</b>}

  # R4_in = R4 + k4*R3 - k4*R4
  - {name: <b>csa4</b>, op: <b>csa</b>, cell: <b>CSA24_A2S1</b>, plus: [<b>R4</b>, <b>r3_k4</b>], minus: [<b>r4_k4</b>], out: [<b>s4</b>, <b>c4</b>]}
  - {name: <b>cpa4</b>, op: <b>cpa</b>, cell: <b>CLA24</b>, in: [<b>s4</b>, <b>c4</b>], out: <b>r4_d</b>}

# Each cycle: evaluate `operations` in order from the current register outputs and X, then load
# every register from its `d` net at once.

# Python simulation (dsp_sim.py): impulse response, analyzed with lib/anal_functs.py (FFT).
sim:
  cycles: <b>512</b>
  impulse: <b>1048576</b>          # X = 2**20 at cycle 0, then 0; leaves 3 bits of headroom in 24
  out_dir: <b>out</b>

# Signal-flow-graph figure (tools/sfg_draw.py, docs/procedures/sfg_figures.md): the filter as the designer draws it,
# k1*(In - R3) with one adder per sum, not the hardware above (k1*X - k1*R3, carry-save + carry-propagate pairs).
# `sfg_draw.py --check` proves it computes the same filter as `operations`. Positions [column, row] in grid steps
# (cm / grid), taken from the hand drawing /home/Dropbox/doc/Papers/IEEE/CMPLX_MLTPLY/Figs/Filter_3E.odg (main row
# y = 5 cm = row 20). Node types: input, output, adder, delay, dot (pick-off point). `net`: the net of this file
# the node equals (checked). Branch: from -&gt; to through the bends `via`; `gain`: a coefficient of `coeffs`, written
# above the branch (or at `gain_at`); `sign: '-'`: subtracted at the adder it enters.
figure:
  grid: <b>0.25</b>                         # cm
  out: <b>out/figures/filter_3e_sfg</b>     # .pdf, .svg, .png
  values: [<b>50</b>, <b>35.5</b>]                 # centre of the "k1 = 1/4" block
  nodes:
    In:    {type: <b>input</b>,  at: [<b>11</b>, <b>20</b>], label: <b>In</b>, net: <b>X</b>}
    P_In:  {type: <b>dot</b>,    at: [<b>14</b>, <b>20</b>]}
    A1:    {type: <b>adder</b>,  at: [<b>18</b>, <b>20</b>]}
    A2:    {type: <b>adder</b>,  at: [<b>26</b>, <b>20</b>]}
    D1:    {type: <b>delay</b>,  at: [<b>31.5</b>, <b>20</b>], net: <b>R1</b>}
    P_R1:  {type: <b>dot</b>,    at: [<b>36</b>, <b>20</b>]}
    A3:    {type: <b>adder</b>,  at: [<b>40</b>, <b>20</b>]}
    A4:    {type: <b>adder</b>,  at: [<b>48</b>, <b>20</b>]}
    D2:    {type: <b>delay</b>,  at: [<b>53</b>, <b>24</b>], net: <b>R2</b>}
    P_C:   {type: <b>dot</b>,    at: [<b>58</b>, <b>20</b>]}
    A5:    {type: <b>adder</b>,  at: [<b>62</b>, <b>20</b>]}
    D3:    {type: <b>delay</b>,  at: [<b>67.5</b>, <b>20</b>], net: <b>R3</b>}
    P_R3:  {type: <b>dot</b>,    at: [<b>71</b>, <b>20</b>]}
    P_R3b: {type: <b>dot</b>,    at: [<b>40</b>, <b>28</b>]}
    A6:    {type: <b>adder</b>,  at: [<b>78</b>, <b>20</b>]}
    A7:    {type: <b>adder</b>,  at: [<b>86</b>, <b>20</b>]}
    D4:    {type: <b>delay</b>,  at: [<b>91.5</b>, <b>20</b>], net: <b>R4</b>}
    P_Out: {type: <b>dot</b>,    at: [<b>96</b>, <b>20</b>]}
    P_R4:  {type: <b>dot</b>,    at: [<b>96</b>, <b>24</b>]}
    Out:   {type: <b>output</b>, at: [<b>99</b>, <b>20</b>], label: <b>Out</b>, net: <b>OUT</b>}
  branches:
    - {from: <b>In</b>,    to: <b>P_In</b>}
    - {from: <b>P_In</b>,  to: <b>A1</b>}
    - {from: <b>A1</b>,    to: <b>A2</b>, gain: <b>k1</b>}
    - {from: <b>A2</b>,    to: <b>D1</b>}
    - {from: <b>D1</b>,    to: <b>P_R1</b>}
    - {from: <b>P_R1</b>,  to: <b>A3</b>}
    - {from: <b>P_R1</b>,  to: <b>A2</b>, via: [[<b>36</b>, <b>24</b>], [<b>26</b>, <b>24</b>]]}
    - {from: <b>A3</b>,    to: <b>A4</b>, gain: <b>k2</b>}
    - {from: <b>A4</b>,    to: <b>P_C</b>}
    - {from: <b>P_C</b>,   to: <b>A5</b>}
    - {from: <b>P_C</b>,   to: <b>D2</b>, via: [[<b>58</b>, <b>24</b>]]}
    - {from: <b>D2</b>,    to: <b>A4</b>, via: [[<b>48</b>, <b>24</b>]]}
    - {from: <b>P_In</b>,  to: <b>A5</b>, via: [[<b>14</b>, <b>14</b>], [<b>62</b>, <b>14</b>]], gain: <b>k3</b>, gain_at: [<b>43.5</b>, <b>12.5</b>]}
    - {from: <b>A5</b>,    to: <b>D3</b>}
    - {from: <b>D3</b>,    to: <b>P_R3</b>}
    - {from: <b>P_R3</b>,  to: <b>A6</b>}
    - {from: <b>P_R3</b>,  to: <b>P_R3b</b>, via: [[<b>71</b>, <b>28</b>]]}
    - {from: <b>P_R3b</b>, to: <b>A1</b>, via: [[<b>18</b>, <b>28</b>]], sign: <b>'-'</b>}
    - {from: <b>P_R3b</b>, to: <b>A3</b>, sign: <b>'-'</b>}
    - {from: <b>A6</b>,    to: <b>A7</b>, gain: <b>k4</b>}
    - {from: <b>A7</b>,    to: <b>D4</b>}
    - {from: <b>D4</b>,    to: <b>P_Out</b>}
    - {from: <b>P_Out</b>, to: <b>Out</b>}
    - {from: <b>P_Out</b>, to: <b>P_R4</b>}
    - {from: <b>P_R4</b>,  to: <b>A7</b>, via: [[<b>86</b>, <b>24</b>]]}
    - {from: <b>P_R4</b>,  to: <b>A6</b>, via: [[<b>96</b>, <b>28</b>], [<b>78</b>, <b>28</b>]], sign: <b>'-'</b>}
</pre>


## 2. Running the simulation

```
vy dsp_sim.py dsp/filter_3e.yml
vy dsp_sim.py dsp/filter_3e_k8.yml
```

`dsp_sim.py` runs INIT and then, each cycle, evaluates every operation from the register
outputs and X before loading all the registers at once. It runs the same operation list twice:
bit-accurate (using `TwoCmplt` and the CSA functions) and in floating point (each `>>` replaced
by `* value`). It prints the DC gain (Σh) of each and their largest difference. Each run writes
one column per model, normalized to a unit impulse, to `out/`:

| run | bit-accurate | float |
|---|---|---|
| filter_3e.yml | `out/filter_3e_impulse.txt` | `out/filter_3e_impulse_float.txt` |
| filter_3e_k8.yml | `out/filter_3e_k8_impulse.txt` | `out/filter_3e_k8_impulse_float.txt` |

To change the number of cycles or the size of the impulse, edit `sim:` in the YAML file.

## 3. Route B: a hand-written model checked against the cell (resonators, multipliers)

Used for the LDI resonators (LDI_RSNTR1–4) and the complex resonators. `dsp_sim.py` cannot describe them: their
coefficients are multiplier inputs, not shifts, and they are judged by their output spectrum, not an impulse response.

1. **Model.** Write the datapath as integer arithmetic in a program under `models/<circuit family>/` (in git), named
   after the cell it models, one function per variant, with its settings and texts in a YAML of the same name beside
   it. Programs live in `models/`; `results/` holds only results (plots, reports, records) (designer, 2026-12-04).
   One-off studies go in `models/<circuit family>/studies/<development>/`. Example: `models/ldi_resonator/ldi_rsntr4_model.py`
   (settings `ldi_rsntr4_model.yaml`); its function `v2g(K4, C, n, V, W, g)` is LDI_RSNTR4's datapath. Shared pieces:
   `models/ldi_resonator/ldi_rsntr3_model.py` (the multiplier product of KM_CS_MULT3, `Model.prod`, and the tables of KM_COEFF_GEN6/7) and
   `models/ldi_resonator/ldi_reference_bbit.py` (the reference: every operation B bits wide; `measure()` gives the
   spectrum figures).
2. **Widths and truncations are the designer's decision** (section 1, step 4): simulate each alternative and report
   the figure of merit, for resonators the largest spur near the tone (`docs/designs/ldi_resonator.md`).
3. **The cell's netlist.** The architecture of the chosen variant is written as a structural YAML in SimLib
   (`SIMLIB/dsp/cmplx/<cell>.yml`, format in `docs/procedures/flow.md` 3.3) and simulated cycle by cycle by `Struct`
   (`lib/arch_netlist.py`). `Struct` runs in its Swift port (Python: `CARRYSAVE_SWIFT=0`), 60-680 times faster, the same on every
   net (`docs/procedures/swift_sim.md`).
4. **Check model = netlist.** A short script runs `Struct` on the YAML's bench stimulus and the model with the same
   coefficients and start state, and counts the periods where the outputs differ; it must be 0. Example:
   `vy models/ldi_resonator/check_ldi_rsntr4.py 3000` (3,000 periods, 0 differences, 13 s).
5. **Long runs and spectra** use the model (fast); the spectra are made as in `docs/procedures/analysis.md`, and the
   figures for documents by `tools/doc_figures.py` (makers `ldi_v2g`, `ldi_allwidth`).
6. **Record** each result file in `developments.yml` (and copy it into `results/<development>/`); regenerate
   `docs/results.md` with `vy tools/results_doc.py`.
7. The cell then goes through the flow, `docs/procedures/flow.md` 3.7 (`tools/arch_bench.py`): iVerilog must match
   `Struct` with 0 mismatches.
