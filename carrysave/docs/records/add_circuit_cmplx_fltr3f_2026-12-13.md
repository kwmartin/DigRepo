# Adding a circuit to the flow: TST_CMPLX_FLTR3F (CMPLX_FLTR3F) - 2026-12-13

The third circuit taken through `docs/procedures/add_circuit.md` (before it: `add_circuit_cmplx_rsntr3_2026-12-10.md`,
`add_circuit_cmplx_fltr3e_2026-12-11.md`). Its purpose is the comparison with CMPLX_FLTR3E: the same filter with
self-clock-gated registers.

## The circuit and its bench

CMPLX_FLTR3F (designer, 2026-12-13; `SIMLIB/dsp/cmplx/cmplx_fltr3f.yml`) is CMPLX_FLTR3E with the core CMPLX_FLTR3D
replaced by CMPLX_FLTR3_COREF, whose four complex registers CMPLX_REGF use KM_REXS20 in place of KM_REGS20:
20 KM_DEX_4X2 (Verilog model DG_DEX_4X2: on the falling CLK edge Q <= D, INIT loads D0; its internal clock is
CLK & (D xor Q), so it clocks only when its value changes) and a BUF16_1X1 clock buffer, against 20 DX_4X2 (the
ungated twin) and a BUF8_1X1. 8 registers x 20 bits = 160 gated flip-flops. Pins, connections and function are
CMPLX_FLTR3E's. Review of the schematics: `docs/sch_review/CMPLX_FLTR3F/check.md` (procedure cell-check, two rounds).

The bench TST_CMPLX_FLTR3F (std28_lib km_tb_lib) is TST_CMPLX_FLTR3E with the DUT and the recorder file names
changed: PER 1000 ps, 1032 periods; INIT and INITK high in period 0, one UPD pulse, the impulse XR = 2^18 in
period 5, then 1,024 periods of zeros; RCOEF = 402769, QCOEF = 335641 (Q1.19, c + jd = e^(+j*39.806 deg)). Eight
OUT_BUS24F recorders, zero-padded (`4*Z`), write `~/.xschem/simulations/TST_CMPLX_FLTR3F_0..7.dat`. The SimLib
stimulus and the run folder's copy are identical; it is TST_CMPLX_FLTR3E's stimulus (same entries; YAML layout and
the order inside one time entry differ).

## Inventory (section 1)

`vy tools/tp_inventory.py SIMLIB/dsp/cmplx/cmplx_fltr3f.yml`: 30,969 leaf instance-bits (882 flip-flops, of them
160 KM_DEX_4X2), every one with data, exit 0. KM_DEX_4X2 was registered for FILTER_3E (2026-12-09).

## The five phases (section 2) - iVerilog == Python == Swift == Julia == Rust

1. **iVerilog** (the designer's run in the SimLib UI, 2026-12-13 09:44, 94.05 s wall): `vy tools/arch_vectors.py
   compare SIMLIB/dsp/cmplx/cmplx_fltr3f.yml SPEC` with the expected values written by `arch_vectors.py write` to a
   scratch folder (the bench had no `.expected.yml`): 1,024 vectors, 8 recorder words, **0 mismatches**.
2. **Python** `Struct` on the bench's 1,030 periods: 35.86 s = 34.81 ms per period; its recorder words equal the
   expected values: 8 x 1,024, **0 mismatches**.
3. **Swift** ArchSim: 0.112 s = 0.108 ms per period; 19 nets x 1,030 periods, **0 differences** from Python.
4. **Julia** ArchStruct (`lib/julia_struct.py julia_run`, interpreter path): 0.520 s = 0.504 ms per period including
   start-up; **0 differences**.
5. **Rust** archsim_run (release binary, interpreted: CMPLX_FLTR3F is not in `archsim_gen.txt`): 0.058 s = 0.056 ms
   per period including start-up; **0 differences**.

And CMPLX_FLTR3E (Struct in Swift) on the same 1,030 periods: 19 nets, **0 differences** from CMPLX_FLTR3F.
Driver: a scratch script (session scratchpad, `fltr3f_phases.py`), the bench protocol of `tools/arch_vectors.py
write_cell`.

## The analysis (section 3)

`analysis/cmplx_fltr3f.yaml` (cmplx_fltr3e's settings), `vy tools/analyze.py cmplx_fltr3f`: the table equals
`results/cmplx_fltr3e/report.md` digit for digit (X3 peak +0.0137 dB at F = 0.0928, -25.90 dB at F = 0). Plot and
table: `results/cmplx_fltr3f/impulse.png`, `report.md`.

## The tables (section 4; 2026-12-13, g23, the bench's 1032 periods at PER = 1000 ps)

tp: `vy tools/tp_run.py SIMLIB/dsp/cmplx/cmplx_fltr3f.yml SIMLIB/Testbenches/TST_CMPLX_FLTR3F/VerilogSpecs/TST_CMPLX_FLTR3F.yml
--periods 0 --swift` (reports `out/tp/cmplx_fltr3f/`); CMPLX_FLTR3E run again the same way the same day: its reports
came out identical to the committed ones (`out/tp/cmplx_fltr3e/`, 2026-12-12), and it gained its register activity
report. Mean of periods 1-1031 (period 0, power-up, not charged).

a) **power** (uW), CMPLX_FLTR3E against CMPLX_FLTR3F

| | CMPLX_FLTR3E | CMPLX_FLTR3F | F - E |
|---|---|---|---|
| **total** | **26930.3** | **25801.9** | **-1128.5 (-4.2 %)** |
| registers (group) | 3440.1 | 2491.5 | -948.6 (-27.6 %) |
| clock network (group) | 694.5 | 515.3 | -179.2 (-25.8 %) |
| combinational (group) | 22792.8 | 22792.4 | -0.4 |
| bench inputs (group) | 3.0 | 2.7 | -0.3 (INIT drives DEX_4X2's INIT pin: c_w x width, rule 1) |
| leakage (all) | 14918.4 | 14924.2 | +5.8 |

Energy per period (fJ = uW at 1000 ps, `out/tp/<cell>/power.yaml`): flip-flops 1367.361 -> 418.682, the nets they drive
89.123 both, gates 10552.457 -> 10367.125. By cell: DX_4X2 283.538 + its clock 1080.9 (ungated: C_CLKB charged on
every clock edge) -> KM_DEX_4X2 415.712 (gated: 2 x C_CLKB per Q change, timing_power.md rule 8, in the internal
column); the register clock buffers BUF8_1X1 488.033 -> BUF16_1X1 297.721 (362.539 - the 64.818 of the BUF16_1X1
elsewhere, in KM_COEFF_GEN5): a larger buffer, but DEX_4X2's CLK pin (1.3632 fF, borrowed from TST_DEX_4X2) is a
smaller load. The X registers change on 0.208-0.313 of the clocks per bit (register activity, both cells equal), so
the gated flip-flops clock on that fraction.

Not modelled: the gate inside each KM_DEX_4X2 (EXOR1_2X1 on D xor Q, SE2DIFFb_1X2) is part of the flip-flop's
characterized energy (`DG_DEX_4X2` in SimLib PowerConfig/_cell_capacitances.yml); a D change that does not change
Q (a glitch on D, or D changing and returning within the period) costs the EXOR's energy in the circuit and
nothing here (rule 2, glitches not propagated). Not checked against ngspice (rule 7 validated CSA16_A3 and
LDI_RSNTR4 only).

Over iVerilog's measurement windows (tp: the runs of the first N periods, energy summed over the window's periods;
iVerilog: the designer's UI measurements, `/home/martin/IC_Design/Testbenches/NgSpice/TST_<bench>/Measurements.yml`,
ALL capacitances, PER = energy_j / (pwr_w x n_periods) = 1000 ps in both):

| window | | tp E | tp F | iVerilog |
|---|---|---|---|---|
| periods 6-38 (32) | dynamic / leakage / total | 26149.2 / 14905.9 / 41055.1 | 25134.7 / 14911.8 / 40046.4 | F: 37920.5 / 14529.6 / 52450.1 (2026-12-13 09:56) |
| periods 8-24 (16) | dynamic / leakage / total | 26686.4 / 14907.0 / 41593.4 | 25680.8 / 14912.8 / 40593.6 | E: 39232.9 / 14523.8 / 53756.7 (2026-12-11 20:41) |

tp's F - E in the windows: -1008.7 uW (6-38), -999.8 uW (8-24). iVerilog's two measurements cover different windows,
so they give no F - E yet: an iVerilog measurement of TST_CMPLX_FLTR3E over periods 6-38 would. tp's dynamic power is
now 34 % (F, 6-38) and 32 % (E, 8-24) below iVerilog's; on 2026-12-11, with the old wiring rule (2 fF + 1 fF per input),
it was 24 % above (`add_circuit_cmplx_fltr3e_2026-12-11.md`). Which is closer to the transistor level is still open
(rule 7: ngspice).

b) **timing** (ps after the falling CLK edge)

| | CMPLX_FLTR3E | CMPLX_FLTR3F |
|---|---|---|
| worst setup slack | 474.659 (FLTR/CXRG3/REGQ/DX__19 pin D, period 90) | 451.008 (FLTR/CXRG3/REGQ/XDEX_[19] pin D, period 90) |
| setup limit (SimLib PowerConfig/ff_sta.yml, t_latest - 100 ps reference period) | DX_4X2 83.3 - 100 = -16.7 | DEX_4X2 61.0 - 100 = -39.0 (limit: the enable path E) |
| worst hold slack | 100.281 (GENQ/X2, JKER_4X2 pin J, period 1) | 100.281 (the same) |
| latest output arrival | 105.468 (X2R[19], period 8); STA 605.56 | 88.895 (X2R[19], period 8); STA 588.986 |

The 23.651 ps of setup slack lost: 22.3 from DEX_4X2's earlier setup limit (83.3 - 61.0), 1.35 from D arriving later.
The outputs arrive 16.6 ps earlier: BUF16_1X1 drives the 20 register clock pins faster than BUF8_1X1 did.
F3 0 and vector arrivals outside STA 0 in both.

c) **simulation times**: one table, `docs/procedures/timing_power.md` section 3.5 (CMPLX_FLTR3F rows). Timing + power, ms per
period over 1032 periods: Python TimedSim 248.5 (256.42 s), Swift ArchTime 0.788, Julia TpJulia 1.029, Rust tpsim
0.605 (each 0 differences at relative 1e-9; `tools/tp_ports_check.py --periods 0 --ports julia,rust,swift`, 299 s
wall); iVerilog 91.1 (the UI run's 94.05 s wall, compile + run, `TST_CMPLX_FLTR3F/last_sim_time.yml`). Functional
(1,030 periods, the phase driver; Julia and Rust include their start-up): Struct 34.81, Swift ArchSim 0.108, Julia
ArchStruct 0.504, Rust archsim_run 0.056.

## Files

`results/cmplx_fltr3f/impulse.png`, `report.md`, `register_activity.yaml`, `.html`;
`results/cmplx_fltr3e/register_activity.yaml`, `.html` (new); the tp reports `out/tp/cmplx_fltr3f/`;
`analysis/cmplx_fltr3f.yaml`; `dsp/cmplx/cmplx_regf.yml`, `cmplx_fltr3_coref.yml`, `cmplx_fltr3f.yml` (copies of the
SimLib masters); entries in `developments.yml` and `results/circuits.yaml`.
