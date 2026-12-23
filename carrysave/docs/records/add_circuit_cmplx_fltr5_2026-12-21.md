# Adding a circuit to the flow: TST_CMPLX_FLTR5 (CMPLX_FLTR5) - 2026-12-21

CMPLX_FLTR5 (CarrySave `dsp/cmplx/cmplx_fltr5.yml`): the complex fifth-order filter, the hardware counterpart of
the Swift example CmplxFilter5B.swift - CMPLX_FLTR_CORE5 (six registers X0..X5) with two KM_COEFF_GEN6 signed
self-refilling coefficient tables (RC = k*RCOEF, QC = k*QCOEF, Q1.19, refilled every 16 periods) and a BUF20_1X1
clock buffer; 4 instances at the top, 42,518 leaf gates in the flat graph. The bench TST_CMPLX_FLTR5 (km_tb_lib):
the DUT + 12 OUT_BUS24F recorders (X0R..X5Q) + TILO_Z. The schematics, symbols and Verilog modules were generated
this session (SimLib `tools/dsp_schematic.py`; verilogParse `module_index.py refresh`); the round trip
(sch -> Verilog -> v2struct -> Struct -> sch) is identical (`docs/sch_review/CMPLX_FLTR5/`, `CMPLX_FLTR_CORE5/`).

## Ground truth (add_circuit.md section 0)

PER = 2500 ps - the convention of the arch_vectors-generated cell benches (TST_CMPLX_RSNTR5, TST_FILTER_3F,
TST_LDI_RSNTR4 are all 2500); add_circuit.md section 0 prescribes 1000 ps, a deviation disclosed here and in
`results/circuits.yaml`. The recorders are zero-padded (`4*Z,XkR[19:0]`). Coefficients: the first Swift set (a),
RCOEF = 484378, QCOEF = 200636 in Q1.19 (Swift K/2).

## The five phases (add_circuit.md section 2) - iVerilog == Python == Swift == Julia == Rust

1. iVerilog: `vy tools/arch_bench.py dsp/cmplx/cmplx_fltr5.yml <scratch> --keep-sch` (steps 2-8): connectivity
   1,866 pin bits, 0 differences; stimulus 1,025 vectors (25 corner + 1,000 random XR/XQ); iVerilog 290 s;
   compare 12 recorder words x 1,025 periods, 0 mismatches.
2. Python Struct: the expected values (arch_vectors write) are Struct's; the driver's Python words equal the
   expected file, 0 mismatches.
3. Swift ArchSim, 4. Julia ArchStruct, 5. Rust archsim_run: a scratch driver (session scratchpad `fltr5_phases.py`)
   replays the bench sequence (random.seed(13), 1,066 periods) through each; 0 net-bit differences vs Python and
   0 word mismatches vs the expected file for all three.

## The analysis (add_circuit.md section 3)

`vy tools/analyze.py cmplx_fltr5` (`analysis/cmplx_fltr5.yaml`; source: struct, impulse XR = 2^18, 1,024 periods;
Struct in Swift 0.18 s). Peaks (|FFT(h)|, 0 dB = unity): X0 +3.511 dB at F = 0.0801, X1 +0.745 at 0.0469,
X2 +1.244 at 0.0479, X3 +1.710 at 0.0479, X4 +1.291 at 0.0762, X5 +0.067 at 0.0703 cycles per sample.
Plots and report: `results/cmplx_fltr5/impulse.png`, `report.md`.

## The tables (add_circuit.md section 4)

a) power (`out/tp/cmplx_fltr5/power.yaml`): mean 37,447.5 uW at 2500 ps; per period 93,618.8 fJ
   (leakage 51,911.8 = 55.4 %, gates 39,686.2, flops 1,628.1, flop nets 355.0, inputs 37.6); by group
   combinational 33,710.4, registers 3,253.4, clock network 468.7, bench inputs 15.0 uW.
b) timing (`timing.yaml`, `registers.yaml`): 1,068 periods; worst setup slack 1,129.509 ps, worst hold 45.104 ps
   (GENQ/D_0); latest output arrival 81.434 ps (STA latest 1,331.434 ps); F3 0.
   `vy tools/tp_ports_check.py ... --periods 0 --ports julia,rust,swift`: Python TimedSim reference 498.08 s,
   Struct F3 49.84 s; Julia TpJulia 3.382 ms/period, Rust tpsim 1.659, Swift ArchTime 2.052; 3 ports 0 differences
   at relative 1e-9 (15,176,046 net-change events each, 0 differences from Python).
c) simulation times: added to `docs/procedures/timing_power.md` section 3.5 (timing + power row; the functional
   times were not separately measured for this cell).

Register activity (timing_power.md rule 13): 22 registers (1,072 flip-flops) over 1,067 charged clocks; most
active GENQ/QP 0.469, GENR/QP 0.469, X2Q 0.454, X2R 0.451, X0Q 0.438
(`results/cmplx_fltr5/register_activity.yaml`, `.html`).

## Files

`results/cmplx_fltr5/{impulse.png, report.md, register_activity.yaml, register_activity.html}`;
`analysis/cmplx_fltr5.yaml`; `out/tp/cmplx_fltr5/` (inventory.yaml, power.yaml, timing.yaml, registers.yaml,
power_tree.yaml/html; the ArchTime request/result and the Python reference pickle are not committed);
`developments.yml`, `results/circuits.yaml`, `docs/results.md` entries; std28_lib `km_lib/{sch,sym}/CMPLX_FLTR5`,
`CMPLX_FLTR_CORE5` and `km_tb_lib` TST_CMPLX_FLTR5 (committed separately); verilogParse `ver_lib` modules.
