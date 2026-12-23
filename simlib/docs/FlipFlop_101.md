# Flip-flops 101: how the std28 flip-flops work

This note states the behaviour of the flip-flops in the std28 library
(`diglib28`, `cstmdig28`) with truth tables and equations. The equations
from it are the ones the Verilog models and `TstSchems/ff_generation_list.yml`
must implement.

Notation: `QP` in an equation is the flip-flop's present output value. `L0_IN` is the value at
the input of the master latch: the next value, which QP takes at the falling
edge of CLK (the name the Verilog models use). `A ? B : C` means "B if A is
1, else C". `~` is NOT.

## 1. The building block: a latch

A D latch is transparent while its clock is active and holds otherwise.

| Latch clock | Output |
|---|---|
| active | follows D |
| inactive | holds the last value |

## 2. The master–slave D flip-flop

Two latches in series, clocked in opposite phases:

- **Master** latch: transparent while CLK is high.
- **Slave** latch: transparent while CLK is low.

While CLK is high the master follows its input and the slave holds its
value. When CLK falls, the master closes on the value its input had just
before the edge, and the slave opens and passes it on. So the flip-flop
takes its input at the **falling edge** of CLK (all std28 flip-flops sample
on the falling edge) and its output changes only then.

**The output is set by the slave latch.** The flip-flop's output value is
always uniquely determined by the output of the slave (second) latch, `L1`.
A flip-flop with both QP and QN outputs has one of them equal to `L1` and
the other equal to `~L1`; which one depends on the type of flip-flop
(JKLUR_7X2: QN = L1, QP = ~L1, through the S2D output buffer). A
single-output cell (RG_3X1) has only QP. Either way, QN = ~QP.

**One latch type: reset high.** For practical reasons, latches that always
reset (set) high are more convenient than latches that reset low, and this
lets a single type of latch be used for almost all flip-flops: `LTCHSN_4X1`,
whose active-low SN input forces its output high. Both latches of a
flip-flop get the same SN, so an asynchronous control makes `L1 = 1`. Whether
that means the flip-flop is reset or set is decided by which output L1 drives,
and the circuit in front of the master latch is given the matching polarity:

| Cell type | SN driven by | Asynchronous control gives | Outputs | Master latch input | Example |
|---|---|---|---|---|---|
| R (reset low) | `~R` | L1 = 1, QP = 0 | QN = L1, QP = ~L1 | `~L0_IN` | JKLUR_7X2: JK_MX then the inverting MXN |
| S (set high) | `~S` | L1 = 1, QP = 1 | QP = L1, QN = ~L1 | `L0_IN` | JKLUS_7X2: the inverting JK_MXN then the inverting MXN |

The exceptions are the special cases. The X cells (DUX_5X2, DLUX_7X2) use
`LTCHSN_6X1`, which while INIT is high loads a value instead of always going
high, so that INIT can initialize the flip-flop high or low per D0.

**Single-ended to differential converters.** Many flip-flops require a
single-ended to differential converter, `S2DIFF_1X2` (model
`DG_SNGL2DIFF_1X2`, input IN, outputs OUTP = IN and OUTN = ~IN). In
JKLUR_7X2 one (S1) turns CLK into the latch clocks CP and CN, and another
(S2D) turns L1 into QP and QN. The gated twins use an enabled variant,
`SE2DIFFb_1X2`, in place of the clock converter. This block should, to the
degree possible, have the same delay from a change at its input to the change
at each output; that is, to the degree possible both outputs should change at
the same time. This helps keep the duty cycles close to 50%.

| CLK | QP after the falling edge |
|---|---|
| falling edge | D |
| low, high, rising edge | QP (no change) |

The input must be settled to its final value a margin before the falling
edge; the output is valid a clock-to-Q delay after it.

## 3. Every flip-flop = asynchronous logic + the D flip-flop

Every flip-flop in the library is the master–slave D flip-flop with an
**asynchronous (combinational) circuit in front of the master latch**. That
circuit computes the next value `L0_IN` from the flip-flop's inputs and its own
present output `QP` (fed back from the slave latch):

    L0_IN = function of (inputs, QP)        QP = L0_IN after the falling edge of CLK

So a flip-flop is defined completely by:
1. its next-value function `L0_IN`, and
2. its asynchronous controls (R, S or INIT), which act directly on the
   latches, not through `L0_IN`.

The circuit in front of the master may produce `~L0_IN` instead of `L0_IN` (an
inverting mux); the inversion is undone between slave and output, so the
behaviour is the same.

## 4. The input letters

### D — data
    L0_IN = D

### T — toggle
    L0_IN = T ? ~QP : QP

| T | QP after the falling edge |
|---|---|
| 0 | QP (hold) |
| 1 | ~QP (toggle) |

### J, K — JK
    L0_IN = QP ? ~K : J

| J | K | QP after the falling edge |
|---|---|---|
| 0 | 0 | QP (hold) |
| 0 | 1 | 0 (reset) |
| 1 | 0 | 1 (set) |
| 1 | 1 | ~QP (toggle) |

### L, LI — load
L is exclusively a load input. When L is high, the flip-flop is loaded with
the value on LI at the clock edge; when L is low it does its normal function
(its D, T or JK function):

    L0_IN = L ? LI : <D, T or JK function>

| L | QP after the falling edge |
|---|---|
| 0 | the D, T or JK function |
| 1 | LI (load) |

A cell with L but no LI pin loads its D pin (TLDR_5X2:
`L0_IN = L ? D : (T ? ~QP : QP)`).

Use: programmable counters. At the end of each counting sequence L goes
high and loads a specified value into the flip-flops; that value sets the
count the counter is programmed to.

### U — update
A flip-flop with a U input is the standard flip-flop without the U, plus
one rule: when U is high it operates exactly as the standard flip-flop
(including its load); when U is low its value does not change.

    L0_IN = U ? <L0_IN of the standard flip-flop> : QP

| U | QP after the falling edge |
|---|---|
| 0 | QP (hold, whatever the other inputs are) |
| 1 | the standard flip-flop's L0_IN |

Combining the letters, U is outermost, then L, then the function:

    L0_IN = U ? (L ? LI : <D, T or JK function>) : QP

### R, S, INIT — asynchronous controls
These act immediately, independent of the clock, U, L and the data inputs.
They also set the flip-flop's initial value.

| Control (active high) | Effect, immediately | Initial value |
|---|---|---|
| R (reset) | QP = 0 | low |
| S (set) | QP = 1 | high |
| INIT with D0 (the **X** cells) | QP = D0 | high or low, per D0 |

The X cells' D0 pin is named `Q0` on the DUX_5X2 and DLUX_7X2 symbols.

**INIT is used only to initialize the circuit.** It is asserted at
start-up, before normal operation, and is never asserted during normal
operation. A flip-flop that must be set to a value while the circuit is
running uses a version with L and LI instead: the value is loaded
synchronously, on the clock edge (L, LI above; programmable counters).
This is accepted good design practice. So:
- no circuit drives INIT from a clocked signal, or changes it near an
  active clock edge;
- INIT's timing relative to the clock is not a timing case for a design.
  Only the initial state it sets matters (§9: the initial state is
  uniquely determined by INIT, R and S).

### Polarity: every flip-flop is non-inverting
All the flip-flops in the library follow the standard polarity:
- a 1 on D or LI gives QP = 1 after the edge (QP follows them, never inverted);
- R high gives QP = 0;
- S high gives QP = 1;
- in the X cells, D0 = 1 gives QP = 1 (and D0 = 0 gives QP = 0).

So, knowing a flip-flop's inputs just before the falling edge and its
present QP, its QP after the edge has settled follows from its `L0_IN`
equation (§6) alone, and QN = ~QP. Inversions inside the cell (an
inverting mux in front of the master latch, QP = ~L1 in an R cell, §2)
always cancel.

### INIT_TIME and the initial state
The Verilog models force an initial value while `$time < INIT_TIME`. This is
to some degree historical: it made it easier to have an initial condition
when INIT, S, R etc. were not used. In good circuit design the initial state
is always uniquely determined by INIT, S, R etc., and it is an error if it
is not. The value a model forces before `INIT_TIME` must therefore be the
same one its asynchronous control gives: 0 for an R cell, 1 for an S cell,
D0 for an X cell.

Checked 2026-10-20 against the Verilog models of all 18 flip-flops in §6.
One error: `DG_JKDUS_7X2` forces QP = 0 before `INIT_TIME`; as an S cell it
should be QP = 1. It is to be corrected (its template form starts high, as
DG_JKS_4X2 already does). In a properly designed circuit the error has no
effect after `INIT_TIME`, because INIT, R and/or S then determine the state.

## 5. Pin order

When a flip-flop's pins are connected by position (the symbols'
`@pinlist`, the Verilog port list), the definitive order is the **symbol
file**: each pin box's `sim_pinnumber` with its `name`. The Verilog module
and any list of inputs follow the symbol, not the other way round. The
Verilog may name a pin differently (symbol `LI` / `CLK`, Verilog `D` / `CP`);
the position is what connects them.

## 6. The library's flip-flops

Pins in symbol (`sim_pinnumber`) order; QN = ~QP.

| Model | Symbol | Pins | L0_IN | Async | Initial |
|---|---|---|---|---|---|
| DG_DR_3X2 | DR_3X2 | D R CLK | D | R | 0 |
| DG_DS_3X2 | DS_3X2 | D S CLK | D | S | 1 |
| DG_DX_4X2 | DX_4X2 | D INIT D0 CLK | D | INIT→D0 | D0 |
| DG_RG_3X1 | RG_3X1 | D R CLK (QP only) | D | R | 0 |
| DG_DR_4X2 | DR_4X2 | D R CP CN | D | R | 0 |
| DG_TR_FF | TR_3X2 | T R CLK | T ? ~QP : QP | R | 0 |
| DG_JKR_4X2 | JKR_4X2 | J K R CLK | QP ? ~K : J | R | 0 |
| DG_JKS_4X2 | JKS_4X2 | J K S CLK | QP ? ~K : J | S | 1 |
| DG_DLR_5X2 | DLR_5X2 | L D LI R CLK | L ? LI : D | R | 0 |
| DG_TLDR_5X2 | TLDR_5X2 | L D T R CLK | L ? D : (T ? ~QP : QP) | R | 0 |
| DG_TDR_6X2 | TDR_6X2 | L LI T R CP CN | L ? LI : (T ? ~QP : QP) | R | 0 |
| DG_JKDR_6X2 | JKLR_6X2 | L LI J K R CLK | L ? LI : (QP ? ~K : J) | R | 0 |
| DG_DUR_4X2 | DUR_4X2 | U D R CLK | U ? D : QP | R | 0 |
| DG_DUX_5X2 | DUX_5X2 | U D INIT Q0 CLK | U ? D : QP | INIT→Q0 | Q0 |
| DG_DLUR_6X2 | DLUR_6X2 | U L LI D R CLK | U ? (L ? LI : D) : QP | R | 0 |
| DG_DLUX_7X2 | DLUX_7X2 | U L LI D INIT Q0 CLK | U ? (L ? LI : D) : QP | INIT→Q0 | Q0 |
| DG_JKDUR_7X2 | JKLUR_7X2 | U L LI J K R CLK | U ? (L ? LI : (QP ? ~K : J)) : QP | R | 0 |
| DG_JKDUS_7X2 | JKLUS_7X2 | U L LI J K S CLK | U ? (L ? LI : (QP ? ~K : J)) : QP | S | 1 |

## 7. Worked example: JKLUR_7X2 (DG_JKDUR_7X2)

Traced from `cstmdig28/sch/JKLUR_7X2.sch`:

| Stage | Instance | Output |
|---|---|---|
| JK + load mux | JK_MX (JK_MX_6X1) | JKMX = L ? LI : (QP ? ~K : J) |
| update mux, inverting | MXN (MXN2_3X1, S=U) | MX2 = U ? ~JKMX : ~QP |
| master latch (CLK high) | LTCH0 | L0 = MX2 |
| slave latch (CLK low) | LTCH1 | L1 = L0 |
| output buffer | S2D | QP = ~L1, QN = L1 |
| reset | INV_2: SN = ~R, sets both latches | L1 = 1, so QP = 0 |

JK_MX and MXN are the asynchronous circuit in front of the master latch.
The result is `L0_IN = U ? (L ? LI : (QP ? ~K : J)) : QP`, which QP takes at
the falling edge; R resets QP to 0.

## 8. The gated twin

The self-clock-gated twin of a flip-flop is the same cell plus an EXOR and
an enabled clock feeder. The EXOR compares the master latch's input (`L0_IN`)
with the flip-flop's present output, which the slave latch sets:

    ENBL = (L0_IN != QP)        internal clock = CLK & ENBL

When the next value equals the present one, the internal clock does not
toggle and the latches are not clocked, and QP is unchanged either way, so
the twin behaves the same as the ungated cell. For a U cell with U low,
`L0_IN = QP`, so the internal clock is fully quiet.
In JKLUR_7X2 the master's input is MX2 = `~L0_IN` and the slave's output
is L1 = `~QP`; EXOR(MX2, L1) is still `L0_IN != QP`.

**Net label `L0_IN` in the schematics.** Where the master latch's input net
has no name of its own, the gated twin labels it `L0_IN` (DLEUR_6X2,
DEUX_5X2, DLEUX_7X2), so that the EXOR can connect to it. The label names
the net, not its value:
- in DLEUX_7X2 (QP = L1) the net carries `L0_IN`;
- in DLEUR_6X2 and DEUX_5X2 (QN = L1, QP = ~L1) the net named `L0_IN`
  carries the complement, `~L0_IN`.

The EXOR is correct either way, because it compares the net with L1, which
has the same polarity.

## 9. How a digital circuit works: tracing it edge by edge

A normal digital circuit is asynchronous (combinational) logic followed by
flip-flops, often in a pipeline. Given that:
- the initial state is uniquely determined by INIT, R and S (§4), and
- all signals are settled before the active (falling) clock edge,

the circuit's behaviour is a sequence of states, one per clock edge, each
computed exactly from the one before:

1. **State.** The state is the vector of all flip-flops' QP (QN = ~QP).
   Every other net is a function of the state and the primary inputs.
2. **Initial state.** INIT, R or S set every QP uniquely: R cells 0, S cells
   1, X cells D0. This is state 0.
3. **Before each falling edge.** Evaluate the asynchronous logic as Boolean
   functions of the present QPs and the primary inputs' values just before
   the edge. This gives every flip-flop input (D, LI, L, U, T, J, K).
4. **At the edge.** Each flip-flop's QP becomes its `L0_IN` (§6), computed
   from those inputs and its own present QP. All flip-flops update together
   from values settled before the edge, so in a pipeline each stage takes
   the previous stage's old output, never its new one.
5. **After the edge has settled.** The new QP vector is the next state; the
   asynchronous logic's outputs follow from it. Repeat from step 3.
6. **Asynchronous controls during a run.** If R, S or INIT goes high, the
   affected QPs take their forced values immediately and hold them while
   the control is high, independent of the clock.

What this needs:
- the primary inputs' values at each edge (the stimulus);
- no feedback loops in the asynchronous logic except through flip-flops;
  otherwise it is not purely combinational and its outputs need not be a
  function of its inputs.

A gated twin gives the same QP after every edge as its ungated cell (§8),
so it does not change the trace; this is why the two can be swapped. The
trace is a cycle-by-cycle reference, independent of any simulator, against
which an iVerilog or SPICE run can be checked at each falling edge once its
outputs have settled.

## 10. Proposal (not implemented): a cycle-based predictor

Under the assumptions of §9, a program can predict the circuit's state
after every edge exactly and quickly: a zero-delay, two-valued (0/1)
cycle-based simulator.

1. Read the netlist (the Verilog netlist xschem exports). Cell functions:
   async cells from their `assign` equations in `diglib28_vl.v`; flip-flops
   from their `L0_IN` equations (§6).
2. Levelize the asynchronous logic: order the gates so each is evaluated
   after its inputs. This also detects any feedback loop not through a
   flip-flop, which is reported as an error.
3. Compile the levelized logic into straight-line code, one Boolean
   operation per gate.
4. Run it edge by edge: evaluate the logic, update every QP to its `L0_IN`,
   repeat (§9).
5. Pack 64 independent stimulus sequences into each 64-bit word, so every
   gate operation evaluates 64 of them at once.

Language: Julia (generates native code for step 3 at run time; suits
interactive use), or Rust (as fast, but generated code needs a build step).
Python with NumPy 64-bit words would be a first version in the project's own
language.

Limits: no timing. It assumes everything settles before the edge, so it
shows neither TC_late violations nor glitches. Glitches cost power, so its
change counts undercount activity where the asynchronous logic glitches.
Timing stays with the iVerilog/SPICE verification.

Adding timing: the project's Swift simulator (TwosCmplt, `docs/Power_Estimation.md`
§11) adds timing to this kind of simulation, and is the example of how it can
be done. It is to be ported to Julia later.

Uses: a fast reference for checking iVerilog and SPICE runs at every edge;
confirming that a gated-twin swap leaves every QP unchanged; fast per-net
change counts for the power estimate and minimization (without glitches).
