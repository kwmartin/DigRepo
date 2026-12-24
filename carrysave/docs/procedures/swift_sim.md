# Fast simulations: Struct in Swift (procedure swift-sim)

`Struct` (`lib/arch_netlist.py`), the cycle-by-cycle simulator of the structural SimLib YAML files, has a port in Swift:
`ArchSim`, in the Swift package `/home/Dropbox/programming/Swift/TwosCmplt` (`Sources/TwosCmplt/ArchStruct.swift`). It
performs the same two's complement operations, expression for expression, and gives the same value on every net in
every period; it is 60-680 times faster. Written 2026-12-05 (plan `~/.claude/plans/carrysave-swift-struct-2026-12-05.md`).

Run every command from the project root, `/home/Dropbox/programming/Python/CarrySave`. `vy` is the shared venv's
python, `/home/Dropbox/programming/Python/lib/venv312/bin/python3`.

## 1. Using it

Swift is the default since 2026-12-22 (designer: a program that did not ask for Swift ran in Python without saying so;
the Sim UI's comparison with iVerilog took 130 s instead of 0.8 s). One environment variable changes it:

```
vy models/ldi_resonator/check_ldi_rsntr4.py 3000           # Swift
CARRYSAVE_SWIFT=0 vy models/ldi_resonator/check_ldi_rsntr4.py 3000     # Python
CARRYSAVE_SWIFT=check vy tools/signed_c/gen7_check.py      # both, every net compared, Python's results used
```

| Setting | Effect |
|---|---|
| `CARRYSAVE_SWIFT=0` | Python |
| `CARRYSAVE_SWIFT` unset, empty or `1` | `Struct.run_cycles` and `Struct.step_many` run in Swift; Python when Swift cannot (one line on stderr says why) |
| `CARRYSAVE_SWIFT=check` | both run; one line per call: periods, nets, differences (must be 0), Python and Swift seconds |
| `Struct(yml, swift=True)` / `swift=False` / `swift='check'` | the same for one `Struct`, whatever the environment (`tools/tp_ports_check.py` uses `swift=False`: its reference is Python) |

What runs in Swift:

- `s.run_cycles(seq)`: whole runs from the empty state (a start `state` given: Python).
- `s.run_cycles(seq, save=['XR', 'XQ'])`: only those nets come back. Use it for long runs: every net of every period
  is passed back as text and turned into Python ints, which can take longer than the simulation.
- `s.step_many(inputs)`: `[s.step(inp, {})[0] for inp in inputs]` in one call (vectors applied each from the empty
  state, e.g. a multiplier checked on random inputs).
- Not `s.step(inp, state)` called in a Python loop: each call would start ArchSim (about 12 ms). Replace such a loop
  by `run_cycles` (when it chains the state from `{}`) or `step_many` (when every call starts from `{}`). Done
  2026-12-05 in `tools/signed_c/mult4_check.py`, `tools/signed_c/gen7_check.py`, `tools/signed_c/rsntr2_run.py` and
  `models/ldi_resonator/ldi_rsntr3_model.py` (`spot_check`). Left in Python: `tools/ldi_amplitude.py` `P(x)` (a
  cache filled one product at a time) and `tools/km_struct_check.py` (one `step` per case).

Measured on g23, 2026-12-05:

| Run | Python | Swift | Ratio |
|---|---|---|---|
| `models/ldi_resonator/check_ldi_rsntr4.py 3000`, whole script | 16.3 s | 0.41 s | 40 |
| the same, the simulation alone (3,018 periods, 60 nets returned) | 16.05 s | 0.26 s | 62 |
| `tools/signed_c/gen7_check.py`, whole script | 28.4 s | 1.19 s | 24 |
| LDI_RSNTR4 in Swift alone (TwosCmplt `LdiRsntr4 --struct`, generated code), per period | 5.404 ms | 0.0079 ms | 684 |

The whole-script ratios are lower because Python still runs the rest of the script, ArchSim starts once per call
(about 12 ms), and every returned net is converted to a Python int.

## 2. When Swift is not used

`Struct` falls back to Python, with one line on stderr (`swift_struct: ...`), when:

1. ArchSim cannot be built (`lib/swift_struct.py` builds it on first use, and again whenever a Swift source is newer
   than the binary; about 1 min).
2. `lib/arch_netlist.py` has a model (`MODELS` or `SEQ`) that ArchSim does not (`ArchSim --models` lists its own).
3. `lib/arch_netlist.py` changed since the port was last checked: the SHA-256 of its simulation part (from `SUPPLY =`
   to `PARALLEL_MODELS =`) differs from `accepted_hash` in `lib/swift_struct.yaml`.
4. ArchSim cannot read or simulate the netlist (it says why).

`vy lib/swift_struct.py status` tells whether Swift can be used now, and why not.

## 3. Checking it

```
vy lib/swift_struct.py check               # every structural YAML in SimLib dsp/ that Struct reads
vy lib/swift_struct.py check SIMLIB/dsp/cmplx/ldi_rsntr4.yml
vy lib/swift_struct.py accept              # only after check reports 0 differences
```

`check` runs each netlist on 200 periods of random inputs (INIT and R high in the first 3), both as `run_cycles` and
as `step_many`, and compares every net of every period. 2026-12-05: 34 netlists, 0 differences (about 1 min). Gate
level (`Struct(yml, use_models=False)`): CSA16_A3, CSA28_A3, KM_CS_MULT4, LDI_RSNTR4, 30 periods each, 0 differences.
`accept` records the hash of `lib/arch_netlist.py` (rule 3 of section 2) in `lib/swift_struct.yaml`.

## 4. Fastest: generated code

Without generated code ArchSim interprets precompiled tables (about 0.03 ms per period for LDI_RSNTR4, 200 times
Python). For the cells used most, it can write their evaluation as straight-line Swift:

```
vy lib/swift_struct.py gen SIMLIB/dsp/cmplx/ldi_rsntr4.yml     # adds it to the set, rebuilds (about 1 min)
```

The set is listed in `TwosCmplt/Resources/archsim_gen.txt`; the code is `TwosCmplt/Sources/TwosCmplt/ArchStructGen.swift`
(generated, committed in TwosCmplt). Each generated cell carries a fingerprint of its netlist; if the netlist
changes, ArchSim says so and interprets it until `gen` is run again.

## 5. Extending: when the Python changes

The Swift port follows `lib/arch_netlist.py` by hand. After a change to its simulation part, `Struct` uses Python
(section 2, rules 2 and 3) until the Swift side matches. What to change, all in
`/home/Dropbox/programming/Swift/TwosCmplt/Sources/TwosCmplt/`:

| Python change (`lib/arch_netlist.py`) | Swift change |
|---|---|
| a new combinational model in `MODELS` | `ArchStruct.swift`: a case in `enum K` (named as the Python key); new pin names in `INROLES` (inputs) / `OUTROLES` (outputs) with their `r...` / `o...` constants; `gives(_:)` (the outputs it writes); `model(_:_:)` (the expression, copied from Python). `ArchStructCodegen.swift`: the same expression in `genInst` |
| a new sequential model in `SEQ` (and `CLEAR`, `ALOAD`, `CLOCK`) | `ArchStruct.swift`: the case in `enum K` and `gives(_:)`; `SEQ`, `CLEAR`, `ALOAD`, `CLOCK` (top of the file); `seqOut` (SEQ[m][0]) and `seqNext` (SEQ[m][1]); the power-up value in `stepCore` if it starts from a pin (as `dx` from D0). `ArchStructCodegen.swift`: its QN expression in `genInst` (phase 0) |
| a change to an existing model's expression (`_csa`, `_cla`, `_mux`, ...) | the same expression in `model(_:_:)` and in `genInst` |
| `Struct.step` (settling, clock edges, power-up, sub-cells), `_split` / `_join` | `evaluate`, `settle`, `stepCore`, `callSub` in `ArchStruct.swift`; `genSettle` / `genInst` in `ArchStructCodegen.swift` |
| reading the netlist (`declare`, `connect`, `cellPins`, `parse_sym`, regexes) | the functions of the same names in `ArchStruct.swift` |
| a new model that passes the clock on (`buf`, `se2diff`, `inv`, `dbuf`) | the tracing of the clock nets, `mainclk` and `midclk`, in `init`; the same in Julia `ArchStruct.jl` (`Struct`) and Rust `reader.rs`; `async_inputs` in CarrySave `tools/port_bench.py` |
| a comment or a part Swift does not follow | nothing; run `check`, then `accept` |

Then, in order:

1. `vy lib/swift_struct.py status` (rebuilds ArchSim; a missing model is named).
2. `vy lib/swift_struct.py check`: 0 differences on every netlist, including one that uses the new model or path (add
   a small YAML in SimLib if none does).
3. `vy lib/swift_struct.py accept`.
4. If the change touches a cell in the generated set, `vy lib/swift_struct.py gen` (regenerates the whole set).
5. Commit both repositories (TwosCmplt: the Swift files and `ArchStructGen.swift`; CarrySave: `lib/swift_struct.yaml`
   with the new hash).

Why by hand: the Swift operations must be the Python ones, verified, not translated automatically; `check` is what
proves them equal.

## 6. Julia and Rust

`Struct` has two more ports: Julia (`/home/Dropbox/programming/julia/TwosCmpltLib`, `archsim/src`) and Rust
(`/home/Dropbox/programming/Rust/TwosCmplt_Lib`, `src/archsim`). They run only when asked for by name (2026-12-24, designer):
`Struct(yml, swift='julia')`, `CARRYSAVE_SWIFT=rust vy SCRIPT ...`, or `vy tools/arch_run.py BENCH --mode functional --engine rust`.
Settings: `ports` in `lib/swift_struct.yaml`.

- **No other language is used in their place.** A port that cannot run raises `PortError`; `tools/arch_run.py` prints why and exits 2.
- **A port is used only if it was checked since `lib/arch_netlist.py` last changed** (its simulation part, as for Swift, section 2
  rule 3). Without this a port gives wrong values and says nothing: from 2026-12-22 to 24 Julia's recorders gave 0, and only a
  comparison showed it. After a change of a model, change all three ports, then for each:
  `vy lib/swift_struct.py check --port julia`, 0 differences, and `vy lib/swift_struct.py accept --port julia` (the same with `rust`).
  `status --port julia` says whether it can be used now.
- Rust is built again when a source is newer than the program (about 5 s).
- Julia starts from a prebuilt image, `archsim/archstruct_sysimage.so` (not in git, one per machine), in about 0.3 s. An image older than
  the sources is not used: the start then takes about 10 s, and the message gives the command that makes a new one. One Julia
  process answers every request of a run (`archsim/run.jl --serve`), because Arch Sim simulates each inner cell separately.

Added 2026-12-24 in all four languages: `tdr` (`DG_TDR_6X2`: on the falling edge of CP, Q <= L ? LI : Q xor T; R clears) and `dbuf` (`DG_DIFF_BFR`,
the differential buffer). A cell with inputs CP and CN and no CLK (`KM_CNTR4E`) takes CP as its clock and CN as the complement.
The timing part (`lib/tp_swift.py`) passes each input value as hexadecimal text, so a bus may have any width.

Where a new model goes: Julia `ArchStruct.jl` (`MODELS`, `SEQ`, `CLEAR`, `ALOAD`, `CLOCK`), `FastModels.jl` (the same tables and the
expressions), `FastCompile.jl` (pins that may be absent), `gen_code.jl`; Rust `models.rs`, `reader.rs` (`compile_mkind`, `compile_skind`), `codegen.rs`, `mod.rs`.

## 7. Files

| File | What |
|---|---|
| `lib/swift_struct.py`, `lib/swift_struct.yaml` | runner: build, checks, `status`, `check`, `accept`, `gen`; settings and accepted hash |
| `lib/arch_netlist.py` `Struct.run_cycles`, `Struct.step_many`, `_swift()` | where Python hands over to Swift |
| TwosCmplt `Examples/ArchSim/main.swift` | the ArchSim program: `--models`, `run REQUEST OUT`, `gen [YML ...]` |
| TwosCmplt `Sources/TwosCmplt/ArchSimRun.swift` | the request format (JSON in, net names and hex values out) |
| TwosCmplt `Sources/TwosCmplt/ArchStruct.swift` | the port of `Struct` |
| TwosCmplt `Sources/TwosCmplt/ArchStructCodegen.swift`, `ArchStructGen.swift`, `Resources/archsim_gen.txt` | code generation, the generated code, the generated set |
