# Adding a circuit to the flow: TST_CMPLX_FLTR3E (CMPLX_FLTR3E) - 2026-12-11

The second circuit taken through `docs/procedures/add_circuit.md` (the first: `add_circuit_cmplx_rsntr3_2026-12-10.md`).
Started in a session that was aborted (its handoff: `~/.claude/plans/do-you-see-that-agile-emerson.md`), finished
here. Plans: `~/.claude/plans/flip-flop-registration-auto.md` (the flip-flops it needed).

## The circuit and its bench

CMPLX_FLTR3E (`SIMLIB/dsp/cmplx/cmplx_fltr3e.yml`): two signed coefficient tables KM_COEFF_GEN5 (GENR, GENQ) and the
filter core CMPLX_FLTR3D. The bench TST_CMPLX_FLTR3E is named by the YAML's bench section (so `tools/arch_vectors.py`
targets it): PER 1000 ps (2500 ps until the designer's 16:37 change, 2026-12-11), FinishTime 1032*PER; INIT and INITK high in period 0 (released at 1.1*PER), one UPD pulse
(1.1 - 2.1*PER, loads the tables), XR = XQ = 0 for 3 more periods, the impulse XR = 2^18 = 262144 at 5.1*PER for one
period, then 1,024 periods of zeros. RCOEF = 402769, QCOEF = 335641 in Q1.19: c + jd = e^(+j*39.806 deg), so the
filter is FILTER_3E shifted up by 39.806/360 = 0.1106 cycles per sample (designer, 2026-12-11). Eight OUT_BUS24
recorders write X0R, X0Q ... X3R, X3Q, zero-padded (`4*Z`), to `~/.xschem/simulations/TST_CMPLX_FLTR3E_0..7.dat`.
The two stimulus copies (SimLib `Testbenches/TST_CMPLX_FLTR3E/VerilogSpecs/` and the run folder) hold the same
stimulus; the run folder's adds the signal list, saved nodes and classes.

## Inventory (section 1)

`vy tools/tp_inventory.py SIMLIB/dsp/cmplx/cmplx_fltr3e.yml`: 30,969 leaf instance-bits (882 flip-flops), every one
with data, exit 0. The flip-flops JKER_4X2 (KM_COEFF_GEN5's update-pulse generator) and REG_3X1 (KM_RGE24's table
registers) were characterized but not registered; since 2026-12-11 the inventory registers such a flip-flop itself
(`tools/tp_add_flop.py`, timing_power.md rule 1), and it did so here, giving the entries written by hand before.

## The five phases (section 2) - iVerilog == Python == Swift == Julia == Rust

1. **iVerilog** (the runs of 2026-12-11 13:51, PER 2500 ps, and 16:39, PER 1000 ps, each): `vy tools/arch_vectors.py compare SIMLIB/dsp/cmplx/cmplx_fltr3e.yml
   SIMLIB/Testbenches/TST_CMPLX_FLTR3E/VerilogSpecs`: 1,024 vectors, 8 recorder words, **0 mismatches**.
2. **Python** `Struct` on the bench's 1,030 periods: 30.53 s = 29.64 ms per period; its recorder words equal the
   expected values (= the iVerilog record): 8 x 1,024, **0 mismatches**.
3. **Swift** ArchSim: 0.17 s = 0.161 ms per period; 19 nets x 1,030 periods, **0 differences** from Python (184 times
   faster).
4. **Julia** ArchStruct (`lib/julia_struct.py julia_run`, interpreter path): 0.49 s = 0.478 ms per period including
   start-up; **0 differences** from Python.
5. **Rust** archsim_run (release binary, added to the procedure after the designer asked why Rust had no
   functional entry): 0.68 s = 0.658 ms per period including start-up; 19 nets x 1,030 periods, **0 differences**
   from Python (45 times faster), recorder words **0 mismatches** with the expected values.

The driver is a scratch script (session scratchpad, `fltr3e_phases.py`): the bench protocol of
`tools/arch_vectors.py write_cell` (period 0 init pins high, the preamble, the run periods).

## The analysis (section 3)

`analysis/cmplx_fltr3e.yaml`, `source: struct`, brought up to the bench: its comment named the old coefficients
(0.6 - 0.5j) and 256 periods. **Fix in `tools/analyze.py`:** `vectors()` put the impulse only on the bench's `data:`
pins; this bench has `run: 1024` and no `data:` pins, so the impulse was dropped and the first analysis run measured
the preamble's own impulse with its first sample cut (X0 peak 2.51 dB instead of 3.68). Now a bench without `data:`
pins gets the impulse on the pins `impulse: values` names, and the analysis gives the preamble without its impulse
(`set:`), so the impulse is in period 5 as in the bench. Result: Struct's samples equal the iVerilog recorder samples
bit for bit (SimLib `tools/bench_fft.py` starts one recorder line earlier, a zero):

| Signal | Peak gain (dB) at F | Gain at F = 0 (dB) | -3 dB band |
|---|---|---|---|
| X0 | 3.680 at 0.0742 (a second peak within 0.001 dB at 0.147) | -10.05 | 0.059 ... 0.098 |
| X1 | 0.347 at 0.0752 | -17.87 | 0.062 ... 0.160 |
| X2 | 1.248 at 0.1406 (a second peak at 0.081) | -16.84 | 0.066 ... 0.154 |
| X3 | 0.0137 at 0.0928 | -25.90 | 0.069 ... 0.151 |

The same figures as the designer's iVerilog FFT (`SIMLIB/docs/Bench_FFT.md`, `vy tools/bench_fft.py
TST_CMPLX_FLTR3E` rerun on the 13:51 record: X0 3.680, X1 0.346, X2 1.246, X3 0.0146 dB). Plot and table:
`results/cmplx_fltr3e/impulse.png`, `report.md`.

## The tables (section 4; 2026-12-11, g22, the bench's 1032 periods at PER = 1000 ps)

PER = 1000 ps from 2026-12-11 on (designer; add_circuit.md section 0). The tables were first made at PER = 2500 ps;
energies per period are the same at both PERs, dynamic power scales as 1/PER, leakage power does not. iVerilog: the
designer's run of 16:37-16:39 (makeTB.py, power models on), its power measured in the SimLib UI
(`/home/martin/IC_Design/Testbenches/NgSpice/TST_CMPLX_FLTR3E/Measurements.yml`, 16:45, ALL capacitances), its
timing read from `~/.xschem/simulations/tst_cmplx_fltr3e_tb.vcd` (scratch scan; wires only, the power models'
`reg`/`integer` bookkeeping variables left out; periods 2 on). tp: `tools/tp_run.py --swift` (reports
`out/tp/cmplx_fltr3e/`), and a scratch TimedSim run for the window.

a) **power** (uW)

| | tp, whole run (periods 1-1031) | tp, periods 18-34 | iVerilog, periods 18-34 |
|---|---|---|---|
| dynamic (internal + switching + clock) | 16941.0 | 37702.1 | 30295.5 |
| leakage | 14918.4 | 14904.3 | 14523.8 |
| **total** | **31859.4** | **52606.4** | **44819.3** |

tp's whole run by group: combinational 27707.7 (87.0 %), registers 3501.7 (11.0 %), clock network 645.9 (2.0 %), bench
inputs 4.1; leakage 46.8 % of the total. Energy per period (fJ, whole run): inputs 4.06, gates 15418.855, flip-flops
1367.361 (+ the nets they drive 150.692), leakage 14918.429. Periods 18-34 by instance, tp / iVerilog: CXRG0 11886.3 /
9693.0, CXRG1 11911.9 / 9835.2, RG2 11918.5 / 10205.4, CXRG3 11577.3 / 10532.3, CXCS0-3 629-787 / 395-467, GENR and GENQ
1194.6 and 1202.5 / 1209.5 each (leakage only in both). tp's dynamic power is 24 % above iVerilog's although iVerilog
has about 4 times as many net changes (CXRG0, 1422 nets named alike: 31382 against 7588; flip-flop outputs equal, 268
each): iVerilog's glitches propagate, tp's stay at the gate that makes them, and iVerilog charges less energy per
change. Which is closer to the transistor level is open (timing_power.md rule 7: ngspice). iVerilog over the whole run:
not measured yet.

b) **timing** (ps after the falling CLK edge)

| | tp | iVerilog |
|---|---|---|
| latest output arrival | 103.923 (X2R[19], period 8); STA latest 604.029 | 90.1 (X2R, period 8) |
| latest flip-flop data-pin change | 624.588 (RG2/REGR/DX__19 pin D, period 46) = PER + setup limit - slack = 1000 - 16.56 - 358.852 | 624.9 (RG2/REGQ/DX__19 pin D, period 149) |
| worst setup slack | 358.852 (setup limit -16.56 ps, DX_4X2 pin D) | 358.5 with tp's setup limit (= 1000 - 16.56 - 624.9) |
| latest change of any net (settling; slack = PER - t) | not computed | 643.35 (RG2/MLT/CPAQ adder carry C1, period 149): settling slack 356.65 |
| hold | worst hold slack 100.029 (GENQ/X2, JKER_4X2 pin J, period 1): J changes 89.435 after its clock edge (hold limit -10.594) | earliest flip-flop data-pin change after the CLK edge 18.2 (GENQ net UPD_CLK, period 2) - measured from CLK, not from that flip-flop's own clock: not comparable |

F3 0; vector arrivals outside [STA early, late] 0. At PER = 2500 ps: setup slack 1858.852, hold 250.029.

c) **simulation times** (1032 periods; ms per period)

| simulator | functional | timing + power |
|---|---|---|
| iVerilog (makeTB.py: compile + run, power models on) | 88.3 (wall 91.1 s; CPU 152.26 s; `TST_CMPLX_FLTR3E/last_sim_time.yml`) - one run gives both | same run; the UI's power measurement afterwards: VCD conversion 119.9 s, power 197.2 s, capacitance table 212.4 s (`status_times.yml`, the last recorded times) |
| Python | Struct 29.40 | TimedSim 214 (221.01 s) |
| Swift | ArchSim 0.152 | ArchTime 1.21 (simulation 1.248 s; `tp_run.py --swift` 39.0 s wall, mostly Struct's F3 check) |
| Julia | ArchStruct 0.326 (incl. start-up) | TpJulia 1.84 (1.898 s, of which about 0.76 s compiling on the first call: 1.11 per period after it; 2.474 s in an earlier run; check 0 differences at PER 1000 ps) |
| Rust | archsim_run 0.658 (incl. start-up) | tpsim 0.96 (0.96-1.02 s; TwosCmplt_Lib c751ca5: `state_of` read all 64 entries of its input array, 3.71 ms before; check 0 differences) |

## What the run needed

- `tools/tp_add_flop.py` and the inventory's automatic registration (CarrySave 6f2600b): JKER_4X2, REG_3X1; their
  pin capacitances measured from TST_JKER_4X2, TST_REG_3X1.
- The `jk` next-state kind in the Swift, Julia and Rust timing ports (TwosCmplt 31c70b5, TwosCmpltLib 03f77f4,
  TwosCmplt_Lib f24e811; CarrySave 2568cf2).
- `tools/analyze.py`: the impulse on a `run:` bench (above).

## Files

`results/cmplx_fltr3e/impulse.png`, `report.md`; the tp reports `out/tp/cmplx_fltr3e/` (inventory, power, power tree,
registers, timing, periods, julia_out, rust_out; the ArchTime request and result are not committed);
`analysis/cmplx_fltr3e.yaml`; entries in `developments.yml` and `results/circuits.yaml`.
