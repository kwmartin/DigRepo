# Adding a circuit to the flow (procedure add-circuit)

**Read this when adding a circuit to the flow** - a new cell's bench, or a bench variant of an existing
cell (its own name, stimulus or PER): verifying the iVerilog bench against expected values, matching the
Python / Swift / Julia / Rust simulations, analysing the outputs, producing the power, timing and
simulation-time tables, and finalising the results into git. Written 2026-12-10 from the first example,
TST_CMPLX_RSNTR3 (the finished-work log: `docs/records/add_circuit_cmplx_rsntr3_2026-12-10.md`; the plan
with every step and gate: `~/.claude/plans/circuit-addition-tst-cmplx-rsntr3.md`). Rules are not
repeated here: each step names the document that owns them.

## 0. Ground truth first

Establish what the circuit and its bench are before any run: the cell (a structural YAML in SimLib
`dsp/` - or a variant bench of an existing cell: TST_CMPLX_RSNTR3 is CMPLX_RSNTR1's bench, not a new
cell), the bench spec (`Testbenches/TST_<bench>/VerilogSpecs/TST_<bench>.yml`: PER, FinishTime, the
input times), the recorders (their FILENAME property - which `.dat` files the bench writes; and whether
they are wired `4*Z,<bus>[w-1:0]` (zero-padded) or `4*<bus>[w-1],<bus>[w-1:0]` (the analog sign
extension the five `analog` benches received in place on 2026-12-01, flow.md 3.7)), and any SimLib
documentation of the bench family (e.g. `SIMLIB/docs/Resonator_Benches.md`). The stimulus has a working
copy (`/home/martin/IC_Design/Testbenches/NgSpice/<bench>/VerilogSpecs/`, which run_sim_ui copies over
the checked-in one) and a checked-in copy - compare them before a CLI run (Resonator_Benches.md
"Which file is used").

**PER = 1000 ps, always** (designer, 2026-12-11): every bench, the iVerilog power measurement and the tables
use PER = 1000 ps. Check `Constants: PER` in both stimulus copies, and in an iVerilog measurement
(`Measurements.yml`: PER = energy_j / (pwr_w x n_periods)), before comparing: dynamic power scales as 1/PER and
leakage does not, so a comparison across PERs is wrong (CMPLX_FLTR3E, 2026-12-11: iVerilog at 1000 ps against tp
at 2500 ps looked like tp missing half the dynamic power; at the same PER tp was 24 % above).

**A circuit drawn by hand and simulated in iVerilog first** (designer, 2026-12-14): `vy tools/port_bench.py BENCH`
writes its `Struct` YAMLs (the input of phase 2 below) and checks them against the iVerilog run, 0 differences required
(`docs/procedures/flow.md` 3.9). Phase 1's check against expected values is then this comparison.

## 1. Inventory - before any simulation

`vy tools/tp_inventory.py NETLIST.yml` - exit 1 names every leaf cell without data. A leaf without data
stops the run (timing_power.md rule 1): combinational cells by `vy gate_line.py std28 <cell> --all`
(SimLib), flip-flops by a method agreed with the designer first. A cell that IS characterized but not
registered is registered by the inventory itself (`tools/tp_add_flop.py`, timing_power.md rule 1, since
2026-12-11), into `lib/tp_sim.yaml`'s `flops:` section (symbol -> {next, clock, aload, init, ff_sta, energy,
gated}); a form TimedSim lacks stops with what to add. A FILE-based register bank (`{file: ...}`, e.g.
CMPLX_RSNTR1's KM_REGS20) walks inside the cell and needs every flop registered; a built-in bank model
(`model: regs` - LDI_RSNTR4's KM_REGS24, FILTER_3E's KM_REXS24) never walks inside, which is why
unregistered flops never surfaced before. Evidence for a spec: the cell's Verilog module plus its
sibling entries (DX_4X2 from `DG_DX_4X2.v`, mirroring KM_DX_4X2, 2026-12-10).

## 2. The five phases - each verified against the previous

1. **iVerilog**: run the bench (verilogParse `makeTB.py <bench>` with `VERILOG_SPECS_DIR=<the spec
   dir>/`, flow.md 3.7 step 7) and compare its recorder files with expected values.
   `tools/arch_vectors.py` write/compare works only for a bench the cell YAML names (`bench_name(s)`);
   for a variant bench, generate the expected values from `Struct` of the cell YAML on the spec's
   periods - a scratch driver reusing `tp_run.read_bench` and `arch_netlist.word_value` - and compare
   (0 mismatches). Recorder conventions: the expected file's `lines` entries are 0-based recorder
   indices (`rec[i]` = period i-1; `rec[0]` is the `zxxxxx` placeholder at time 0), and the words are
   packed per the bench's wiring (zero-padded for `4*Z`). Then the bench family's own sanity check if
   it has one (Resonator_Benches.md step 5: oscillation from the load period, one cycle per N periods,
   the quadrature outputs a quarter cycle N/4 apart).
2. **Python architectural simulation**: `Struct` of the cell YAML (python_sim.md route B). For a
   variant bench the phase-1 expected values ARE `Struct`'s results, so the comparison is the
   verification; record its time (table c).
3. **Swift**: `CARRYSAVE_SWIFT=check` on the same vectors (swift_sim.md; precondition
   `vy lib/swift_struct.py status`: the binary present and the accepted hash current) - 0 differences
   required.
4. **Julia**: `vy lib/julia_struct.py status` + `check CELL.yml`, then the bench vectors through
   `julia_struct.julia_run` (a comparison peer - Struct keeps running in Python, no hand-over):
   0 differences vs Python net by net, and the packed words vs the phase-1 expected values. ArchStruct
   runs its interpreter path unless the netlist is in the codegen gen-set
   (`/home/Dropbox/programming/julia/TwosCmpltLib/archsim/gen_set.txt`).
5. **Rust** (added 2026-12-11, when the Rust port joined): the bench vectors through the release binary
   `/home/Dropbox/programming/Rust/TwosCmplt_Lib/target/release/archsim_run REQ.json OUT.txt` (the request
   of `tools/tc_arch_parity.py rust_run`: `yml`, `use_models`, `mode: cycles`, `inputs` in hex; build it
   first with `cargo build --release` in that crate) - a comparison peer like Julia: 0 differences vs
   Python net by net, and the packed words vs the phase-1 expected values. `vy tools/tc_arch_parity.py`
   (every structural netlist, random inputs) is the port's general check, not this phase. Like Swift's
   ArchSim (generated set `Resources/archsim_gen.txt`), archsim_run runs generated code for the cells of the
   netlists in `/home/Dropbox/programming/Rust/TwosCmplt_Lib/archsim_gen.txt` (2026-12-11: about half the
   time); a circuit whose simulation time matters is added to both sets (Swift: `ArchSim gen YML`, then
   rebuild; Rust: `cargo run --release --bin archsim_gen YML`, then `cargo build --release`) and checked with
   tc_arch_parity.py, once as is and once with `ARCH_NOGEN=1`.

## 3. Analysis

`analysis/<name>.yaml` per analysis.md (its format, the tone fit, the report). Two variant-bench notes
from the first example: `bits:` sign-extends from bit `bits-1`, so a zero-padded recorder is read with
`bits:` = the bus width (20 for XR/XQ); and run WITHOUT `--rerun` when the bench's PER differs from
arch_vectors' fixed PER = 2500 (analyze.py's rerun regenerates the stimulus at 2500) - copy the
bench's record files into `out/analysis/<name>/run/` by hand. analyze.py's report is labelled with
`bench_name(s)` (the cell YAML's bench name), so state the real bench in the YAML's comments.

## 4. The tables

`vy tools/tp_run.py CELL.yml BENCH_SPEC.yml` (Python; the first 274 periods by default, `--periods 0` for the whole bench), with `--swift` (ArchTime; at PER 1000 ps on CMPLX_FLTR3E 39 s),
the Julia and Rust ports against one Python reference: `vy tools/tp_ports_check.py CELL.yml BENCH_SPEC.yml` (the same periods as tp_run),
plus the TpJulia driver's `--summary --netlist` (timing_power.md §3, §3.1, §3.3; each
port 0 differences at relative 1e-9) give a) power (`power.yaml`), b) timing (`timing.yaml`,
`registers.yaml`; rule 6's printed-apart list: the power-up period and the periods whose async-load
pin rises mid-period), c) simulation times (the phase seconds per simulator; also added as the circuit's rows
to the one table of simulation times, timing_power.md section 3.5). The reports land in
`out/tp/<cell>/` - tracked in git as with the other characterized cells.

## 5. Finalise into git

Copy the described result files into `results/<name>/` (the plot + report.md); a `developments.yml`
section (one entry per result file: date, png, shows, simulated); a `results/circuits.yaml` entry
(name, model, bench, result, design -> the records log, sections, files, unsaved); the finished-work
log `docs/records/<topic>_<date>.md`; then `vy tools/results_doc.py` (regenerates `docs/results.md`)
and `vy tools/docs_check.py` (0 problems).

## Known gaps (the first example's difficulty log - all 13 items are in the plan file)

- `tools/arch_vectors.py` cannot target a variant bench (its bench name comes from the cell YAML); the
  expected values came from a scratch driver. It needs a `--bench` override or a documented variant path.
- `tools/analyze.py --rerun` is pinned to arch_vectors' PER = 2500, and its report labels use
  `bench_name(s)`.
- `lib/julia_struct.py` has no procedure document yet (`docs/future_work.md` item 1); this document
  covers its add-circuit usage, the tool's full description is still open.
- Three INIT-timing variants coexist for CMPLX_RSNTR1 (the checked-in spec 17.1*PER,
  Resonator_Benches.md's example 17.5*PER, the cell-bench preamble convention 18.1*PER): the documents
  should converge.
- Drivers of the flow tools must run from the CarrySave root (the CWD `lib_dir` convention, CLAUDE.md).