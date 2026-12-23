# Adding a circuit to the flow: TST_CMPLX_RSNTR3 (CMPLX_RSNTR1, N = 16) - 2026-12-10

The first example of the process for adding an additional circuit to the flow (designer, 2026-12-10: four
phases - iVerilog bench vs expected values, Python architectural simulation vs iVerilog, Swift equivalent vs
Python, Julia equivalent vs Swift; the analysis tools to verify the simulations; the tables of power, timing
and simulation times; a difficulty log; a documentation-coverage report). The plan with every step, gate and
decision: `~/.claude/plans/circuit-addition-tst-cmplx-rsntr3.md` (commits `79f3ee2` ... `51eba80` and later,
in `~/.claude`). This record is the finished work; the process document (`docs/procedures/`, to be written
from this run's lessons) is the procedure.

## The circuit and its bench

TST_CMPLX_RSNTR3 is a bench variant of the existing cell CMPLX_RSNTR1 (`SIMLIB/dsp/cmplx/cmplx_rsntr1.yml`;
no CMPLX_RSNTR3 cell exists): two OUT_BUS24F recorders, N = 16 periods per oscillation
(RCOEF = round(cos(2*pi/16)*2^19) = 484379 = `0x7641b`, QCOEF = round(sin(2*pi/16)*2^19) = 200636 =
`0x30fbc`; |(c+jd)|/2^19 = 1.00002), XR0 = 262144 (0.5 in Q1.19), XQ0 = 0, PER = 1000 ps, INITK 0 to
1.1*PER, INIT 17.1 to 18.1*PER, FinishTime 1048*PER. The bench's recorders write `TST_CMPLX_RSNTR1_0/1.dat`
(their FILENAME property) and are wired `4*Z,XR[19:0]` - zero-padded, not the analog sign extension of
TST_CMPLX_RSNTR4/5. SimLib's `/home/martin/IC_Design/Testbenches/NgSpice/SimLib/docs/Resonator_Benches.md`
documents the bench family and its inputs.

## The four phases - the chain iVerilog == Python == Swift == Julia

1. **iVerilog**: the bench ran to `$finish` at 1048000000 fs. No expected-values file existed (the variant
   bench has no name in the cell YAML, so `tools/arch_vectors.py` cannot target it), so the expected values
   were generated from `Struct(cmplx_rsntr1.yml).run_cycles` on the spec's 1048 periods by a scratch driver
   (`/tmp/circuit-add-2026-12-10/phase1.py`, reusing `read_bench` and `word_value`): 1030 lines (recorder
   lines 19..1048 <-> periods 18..1047; the expected file's `lines` entries are 0-based recorder indices,
   `rec[i]` = period i-1) x 2 zero-padded words - **0 mismatches**. Sanity per Resonator_Benches.md step 5:
   amplitude -262142..262145 (start 262144, +-3 LSB of rounding, no growth), XR peak spacing exactly 16
   recorder lines, XQ a quarter cycle (4 lines) behind.
2. **Python architectural simulation**: the same comparison is the verification - `Struct` is the
   expected-value source; 1048 periods in 6.52 s = 6.22 ms/period.
3. **Swift**: `CARRYSAVE_SWIFT=check` on the same vectors (precondition: `lib/swift_struct.py status` -
   binary present, accepted hash equal): "1048 periods, 18 nets, **0 differences**; Python 6.66 s, Swift
   0.09 s" = 0.086 ms/period (~74x faster than Python).
4. **Julia**: `lib/julia_struct.py status` + `check cmplx_rsntr1.yml` ("1 structural + 4 gate-level
   netlists, 0 with differences"); the bench vectors through `julia_run`: **1048 periods, 18 nets, 0
   differences** vs Python, and 0 mismatches vs the iVerilog-verified expected words. Julia is a comparison
   peer (no hand-over). 0.34 s wall = 0.33 ms/period incl. start-up (interpreter path - the netlist is not
   in the codegen gen_set).

## The analysis

`analysis/tst_cmplx_rsntr3.yaml` (new): XR + jXQ from the phase-1 record, `bits: 20` (sign-extends the
zero-padded words), 1024 samples = 64 whole cycles of N = 16 (no leakage correction), tone frequency
`atan2(QCOEF, RCOEF)/(2*pi)`, run without `--rerun` (analyze.py's rerun path is pinned to arch_vectors'
PER = 2500, not this bench's 1000). Result (`results/cmplx_rsntr3/`, report.md): tone 262123 LSB =
108.37 dB at F = 0.0624999 cycles/sample (the search moved 5.97e-05 bins - exactly 64 cycles); image
-136.43 dBc; DC 8.47 dB; largest remainder bin 22.69 dB one bin below the tone (the product-rounding
modulation, as LDI_RSNTR3's 23.6 dB bin); SFDR 85.68 dB; SNR 84.20 dB. The spectrum confirms the
simulation: a clean quadrature oscillation at the designed frequency and amplitude.

## The tables (2026-12-10, g22, the bench's 1048 periods)

a) **power** (mean fJ per period, 1047 periods charged; 7828 gates, 912 flip-flops; Python == Swift ==
Julia, `tp_jl_check.py` 0 differences at relative 1e-9): inputs 3.257, gates 9930.399, flip-flops 798.315
(+ the nets they drive 134.199), leakage 5197.123; **total 16063.293 fJ = 16063.293 uW** (= fJ / 1000 ps
* 1e3). By group: combinational 12403.6 uW (77.2 %), registers 2989.1 uW (18.6 %), clock network 667.3 uW
(4.2 %), bench inputs 3.3 uW. Largest cells: AND2_2X1 2607.4, BUF20_1X1 1558.5, KM_MX_4X1 1371.6, EXOR_3X1
1281.3, INV2_1X1 1171.3 fJ/period.
b) **timing**: latest output arrival 130.37 ps (XR[18], period 17); STA latest 584.813 ps (XR[0]); worst
setup slack 331.151 ps (GENR/RG13/XRG[21] pin D, period 78); worst hold slack 45.104 ps (GENQ/D_0 pin D,
period 16); rule-6 `outside` 0; F3 0 after the rule-6 extension below (before it: 1 - the period-17 XR
async-load quirk).
c) **simulation times**: functional - Python Struct 6.2-6.4 ms/period; Swift ArchSim 0.086 (~74x faster
than Python); Julia ArchStruct 0.33 incl. start-up (~19x faster than Python, ~3.8x slower than Swift).
Timing/power - Python TimedSim ~64-65 ms/period (`python_loop` 61-68 s); Swift ArchTime 0.52-0.60
simulation ms/period (whole `tp_run.py --swift` 2.8 s); Julia TpJulia ~1.05-1.15 ms/period (+ 1.36 s
request load/compile; `tp_jl_check` driver wall 9-10 s incl. start-up).

## The fixes the run needed (the full difficulty log: the plan file)

- **`lib/tp_sim.yaml` `flops:` registry** (uncommitted-then, committed with this record): `DX_4X2` added -
  CMPLX_RSNTR1's `KM_REGS20` is declared `{file: km_regs20.yml}`, which walks to its `DX_4X2` instances;
  DX_4X2 was fully characterized (ff_sta `DG_DX_4X2` verdict PASS; energy/leakage `DG_DX_4X2`; pin caps
  from its testbench TST_DX_4X2; hold from its master LTCHSN_6X1) but unregistered, so the walk fell
  through to the `LTCHSN_6X1` leaf and rule 1 stopped the run. The spec `{next: d, clock: CLK, aload:
  [INIT, D0], init: D0, ff_sta: DG_DX_4X2, energy: DG_DX_4X2, gated: false}` is evidenced by
  `DG_DX_4X2.v` ("D flip-flop with asynchronous load; ungated twin of DG_DEX_4X2 ... On the falling edge
  of CLK: Q <= D; INIT (high) loads D0"; "CLKB ... follows CLK on every edge") and mirrors `KM_DX_4X2`.
  Built-in bank models (`model: regs` - LDI_RSNTR4, FILTER_3E) never walk inside, which is why this never
  surfaced before; file-based register banks do.
- **Rule 6 extended** (designer, 2026-12-10): F3's printed-apart list now covers the power-up period *and
  the periods whose async-load (`aload`/`clear`) pin rises mid-period - `Struct`'s cycle-granular model
  shows such a load one period late (TST_CMPLX_RSNTR3's period 17, XR: INIT rises at 17.1*PER; TimedSim and
  the hardware settle within the period). Implemented as `tools/tp_run.py` `async_rise_periods` (top-level
  input nets carry a bit suffix in the flat graph - `INIT[0]` - matched against the bench's change times by
  base name), used by both tp_run branches and mirrored in `tools/tp_jl_check.py`. The Julia driver's
  in-process F3 (`--netlist`) stays the raw check (any difference fails it).
- **Process lessons** (the plan's difficulty log 1-13): run `tools/tp_inventory.py` before any `tp_run.py`
  (it names the missing cell cleanly; I went straight to the run and got a traceback); `analyze.py --rerun`
  is pinned to PER = 2500 and its report is labelled with the cell YAML's bench name; drivers must run from
  the CarrySave root (CWD `lib_dir`); three INIT-timing variants coexist (spec 17.1*PER, Resonator_Benches.md
  example 17.5*PER, the cell-bench preamble convention 18.1*PER).

## Files

- `out/tp/cmplx_rsntr1/` - the run's reports (inventory, timing, power, registers, power tree, periods,
  the ArchTime and Julia request/result files), in git as with the other characterized cells.
- `results/cmplx_rsntr3/` - X.png (the spectrum) and report.md, linked from `results/circuits.yaml` and
  `developments.yml`; `docs/results.md` regenerated by `vy tools/results_doc.py`.
- `analysis/tst_cmplx_rsntr3.yaml` - the analysis file (in git).
- The scratch drivers (not in git): `/tmp/circuit-add-2026-12-10/` (phase1.py expected values + comparison,
  phase3.py Swift check, phase4.py Julia check, f3_find.py the F3 locator, the tp_run logs).