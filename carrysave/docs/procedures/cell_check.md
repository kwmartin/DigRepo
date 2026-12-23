# Checking a designer-made cell (procedure cell-check)

Designer, 2026-11-29, after four review rounds of km_lib CMPLX_RSNTR1 (new input registers KM_LRG20 built
from the new latch cell cstmdig28 LER_4X2): "this process worked well". This file is the one place for the
procedure; `~/.claude/PROCEDURES.yaml` entry `cell-check` says when to read it. It is step 18 of the
recommended process in `docs/procedures/xschem_drawing.md`.

**When:** the designer has drawn or changed a symbol and schematic by hand (a new cell, or new sub-cells
under an existing one) and asks for them to be checked ("look at the changes", "iterate another time").
Read `docs/procedures/xschem_drawing.md` too (procedure xschem-drawing) before changing any .sch or .sym.

Terms used below:
- **std28_lib**: `/home/martin/.xschem/std28_lib` (a git repo; `km_lib/`, `cstmdig28/`, `diglib28/`, ...).
- **ver_lib**: `/home/martin/.xschem/verilogParse/ver_lib/`, one Verilog module per file (`DG_<CELL>.v` for
  leaf cells, `<CELL>.v` for hierarchical ones); `std28_lib/diglib28_vl.v` holds the leaf-cell models and is
  split into ver_lib by `vy /home/martin/.xschem/verilogParse/lib/module_index.py refresh <CELL>`.
- **pin offset**: a symbol pin's position relative to the instance origin, from the `B 5 x1 y1 x2 y2
  {name=...}` line (centre = ((x1+x2)/2, (y1+y2)/2)); absolute pin position = instance (x, y) + offset
  (rotation 0, no flip; otherwise rotate/flip the offset first).
- **load ratio**: load capacitance of a net / input capacitance of the inverter that drives it; limit 4
  (`~/.claude/CLAUDE.md`, "Design decisions and buffering", rule 3).
- **round**: one check of the files as saved, then one report.

## 0. Before the first round (agreed improvements 2 and 5, designer 2026-11-29)

1. **A one-line spec for every new cell**, written before checking, in the header comment of its Verilog
   model (or a `T {}` text on the symbol if it has no model yet), e.g. "LER_4X2: R high -> Q = D;
   L = 1 at CLK falling -> Q = D; else hold". Check B2 compares the schematic with this line. If a new cell
   has none, ask the designer for it (or propose one from the model and ask them to confirm) in the first
   report.
2. **A check file** `docs/sch_review/<CELL>/check.md` (CarrySave) for the top cell under review: by round,
   the open items, the fixed items, and the scratch folders. Each report says what it added there.

## 1. Each round

1. **What changed.** `cd std28_lib; git status --short; git diff --stat`, and
   `fd -t f --changed-within 1h . std28_lib ver_lib` for files saved since the last round. List the new
   (untracked) cells. If the cell's file time is older than the designer's last message, say so: the edit may
   not be saved yet.
   **Snapshot** (improvement 4): copy every file of the cell and its new or changed sub-cells (.sch, .sym,
   their models) into the round's scratch folder, `SCRATCH/<cell>_revN/files/`, and `diff -r` it with the
   previous round's snapshot: that is the exact change since the last round. (The designer may also make a
   work-in-progress commit in std28_lib between rounds; Claude never commits there.)
2. **Netlist to a new scratch folder** (a new folder each round, never delete the old one):
   `cd std28_lib && timeout 100 xschem -q -x -n -s -o SCRATCH/<cell>_revN km_lib/sch/<CELL>.sch`. The
   SPICE netlist includes every sub-circuit below the cell, so new sub-cells are checked from the same file.
   Quote netlist lines as evidence in the report.
   **Then run the Verilog tool** (from the CarrySave root; about 1 s):
   `vy tools/cell_check.py km_lib/<CELL> --out SCRATCH/<cell>_revN/vcheck`. It does checks C1-C4 (below)
   and writes `cell_check.txt` there; exit 0 = no findings. Its findings go into the report with their
   evidence lines. The Verilog netlist finds errors the SPICE netlist hides: on 2026-11-29 its first run
   found LR/LQ in CMPLX_RSNTR1.sch carrying MODEL=KM_REGS20 on the KM_LRG20 symbol, missed by four manual
   rounds that read only the SPICE netlist. The connectivity checks marked (tool) in section A are still
   done by hand from the SPICE netlist (section 6, improvement 1).
3. Run the checks of section 2, in order. Earlier sections weigh more: connectivity before function before
   Verilog before loading before cosmetics.
4. **Fix or report** (section 3). After a fix, netlist again and show that only the intended lines changed.
5. **Report** (section 4). Then wait for the designer's next round; begin the next round with step 1.

## 2. Checks

### A. Connectivity of the cell

A0. (tool, first, every round; designer 2026-12-19) **Design rule check.** `vy lib/xsch_items.py --check
    LIB/sch/CELL.sch` (CarrySave root) on the cell and on each new or changed sub-cell schematic: 0 faults required
    (loose wire ends, floating labels and ports with a net named nowhere else, labels whose net count differs from the pin's
    width, symbols not found; docs/procedures/xschem_drawing.md item 13v). Each
    fault is reported with its place, file line and nearest instance pin. It computes every pin's absolute position
    (instance rotation and mirror included), so the position part of A1 is done by it; the listed open instance pins
    are then judged under A1.
A1. **Pin map.** For each instance: read its symbol's pins (`rg -n 'name=' <lib>/sym/<SUB>.sym`), compute
    every absolute pin position, and find the label or wire at each. A pin with no label is fine
    (docs/procedures/xschem_drawing.md item 10v) unless the YAML or the function needs it (an unconnected output the YAML
    lists, e.g. UPD of KM_COEFF_GEN6).
A2. (tool) **Wrong-net labels.** Compare each label with the intended net. Paired structures (R and Q halves,
    GENR/GENQ, LR/LQ) must be mirror images: a label of the other half (RC on GENQ's C output, RCOEF on LQ's
    data input) is an error. One net with two drivers, or an input pin (ipin) that reaches nothing, is the
    symptom to look for in the netlist.
A3. (tool) **Bus widths.** A 1-bit instance on an n-bit bus connects only one bit: the netlist shows
    `XLR ... RCOEF[19] ... RCFF[19]` and bits 18:0 float. The instance must be an array (`LR[19:0]`), or a
    bus-wide cell used. Check that every label's net count (k*NET counts k, docs/procedures/xschem_drawing.md item 16) equals
    its pin's width times the instance count.
A4. (tool) **Undriven internal nets.** Every net inside a new sub-cell is driven by a port or a cell output. A
    label naming a signal that is not a port (INIT inside LER_5X2) is a floating net.
A5. (tool) **Names.** Instance names unique (also the label instances gN: duplicates make xschem warn; netlist
    unaffected); an instance not named like a net (KM_REGS24 instances REG1.. beside nets R1..; a latch named
    L1 driving net L1 is legal in SPICE but confusing); letter O vs digit 0 (`LO` vs `L0`).
A6. (tool) **Symbol vs schematic.** Port names and order of the .sch equal the .sym pins (the pin phase, item 0 of
    docs/procedures/xschem_drawing.md, runs `tools/sym_pinnumber.py`); `sim_pinnumber` from 0 with no gaps (LER_5X2 had 0,2,3..).

### B. Function

B1. **Trace polarity through the models.** For every new leaf-level sub-cell, follow each path through the
    Verilog models of its parts (ver_lib `DG_*.v`, or `diglib28_vl.v`): muxes (DG_MXN1_3X1: OUT = S&~A | ~S&~B,
    inverting), latches (DG_LTCHSN_6X1: transparent while CP&~CN, INIT loads ~SN), single-to-differential
    converters (S2DIFF_1X2 pins IN, OUTP, OUTN). Write a small table per operating case and check that all
    cases agree: hold, load, reset/initialize (LER_4X2's initialize path once loaded ~D while load gave D).
B2. **Compare with the cell's own model.** The cell's Verilog model (the spec, e.g. `STATE <= D` on R) and
    the schematic must do the same thing in every case of B1.
B3. **Start-up and initialization.** What every register holds after INIT/INITK and before the first update
    (input latches reset to 0 while the parent loads its coefficients at INIT gave zero coefficients).
B4. **Timing order between registers** clocked by different signals (KM_COEFF_GEN6's internal KM_RG20
    clocked by UPD against an outer register loaded at CLKB while UPD is high): say what must be checked
    in simulation; don't guess a race.

B5. **Clock skew between registers of one clock** (2026-12-16, CORDIC5): count the buffers from the clock pin to each register,
    sub-cells included. Where one register feeds another with little or no logic between, the receiving one must not be clocked
    later than the sending one's clock-to-Q allows. Simulate without and with `-gspecify` (flip-flop delay): both must be right.

### C. Verilog (done by `tools/cell_check.py`, settings and messages in `tools/cell_check.yaml`)

How the tool works: it netlists the cell as Verilog (`xschem -q -x -n -w`), applies the flow's own fix-ups
(imported from verilogParse: gen_verilog_tb.py, circuit_defaults.py, makeTB.py, lib/verilog_fixups.py,
lib/part_select_fix.py, lib/utils.py `split_netlist_pairs` (a pair of bus bits such as {SP[0],SN[0]}, or of supplies on signal pins such as {VSS,VDD} on AP,AN, is split
where the cell has two separate 1-bit ports, 2026-12-17); the raw xschem netlist does not elaborate without them), writes the flow's file
list (lib/testBenchTmplts.py `inCmd`, as makeTB.py fills it), and elaborates with
`iverilog -g2012 -pfileline=1 -tnull`. It reads std28_lib and ver_lib only; it writes only under --out.

C1. (tool) **Instances against modules.**
    a) MODEL= of every instance in the cell's schematic hierarchy against its symbol's template
       (`check`: may be intended, e.g. DG_MXN2_3X1 on a MXN1_3X1 symbol; MODEL=KM_REGS20 on KM_LRG20 was not).
    b) Positional connection count against the module's port count (`error`). iverilog itself is silent
       when an instance has fewer connections than the module has ports: it leaves the last ports
       unconnected (DG_DLER_5X2, 9 ports, on the 8 pins of LER_4X2's connection list).
    c) Port widths (iverilog: "Port 3 (IN_) of module KM_REGS20 expects 20 bit(s), given 1": `error`).
    d) Modules in the netlist that nothing instantiates (`check`): usually a parent's stale MODEL=; they
       are elaborated as extra roots so their contents are checked too.
C2. (tool) **Modules exist:** "Unknown module type" from iverilog (`error`); a hierarchical module of the
    netlist without `ver_lib/<M>.v` (`info`, with the `module_index.py refresh` command).
C3. (tool) **Models compile:** syntax errors and undeclared names, from the elaboration and from verilator
    lint (missing comma, missing semicolon, CP for CLK: all caught, 2026-11-29).
C4. (tool, partly) **Model details:** for the models this cell uses whose text differs from git HEAD
    (std28_lib diglib28_vl.v / cstm_diglib28_vl.v, verilogParse ver_lib; or `--lint M1,M2`):
    verilator `--lint-only -Wall` (the library's house style suppressed in cell_check.yaml), and a
    sensitivity-list check: a signal read in a level-sensitive `always @(...)` that is in no always list
    of the module (`@(L0_IN)` reading STATE: caught). By hand: initial values (`STATE = D` at time 0 with
    D undriven), comments and the `endmodule //` name.
    Known gap found by the sensitivity check (not yet reported to the designer as a fix): DG_LTCHSN_5X1 and
    DG_LTCHSN_6X1 read SN in blocks whose lists lack it, so a change of SN while INIT is high is missed.

Validation (2026-11-29, scratch copies only; plan ~/.claude/plans/lucid-verilog-sentry.md): seeded
errors all caught (comma, semicolon, CP, sensitivity list via `--diglib`; DG_DLER_5X2 for DG_LER_4X2 and an
unknown module via `--netlist`); the committed cells CMPLX_FLTR3, KM_COEFF_GEN6, CMPLX_REG3 and
KM_COEFF_MULT4 give 0 findings.

### D. Loading and buffering

D1. For every new or grown fan-out, count the pins a net drives and what each is (an MXN1_3X1 select = an
    INV4_1X1 plus two transmission-gate gates). Flag nets whose load ratio is likely above 4 (20 selects
    driven straight from UPD), and name the buffer that would fix it, preferably inside the cell that has
    the fan-out (KM_LRG20's CKBFR1 on CLK, CKBFR2 on LD). Once the input-capacitance table of section 6
    (improvement 7) exists, compute the ratio instead: sum of the input capacitances of the driven pins /
    input capacitance of the driver's last inverter, each value with its table row.
D2. **The ratio of 4 is a guideline, weighed against what can't be quantified** (designer 2026-12-03, on
    BUF20_1X1's internal INV4 -> INV20 = 5.0, also in BUF40/BUF80): before calling a ratio over 4 inadequate,
    weigh the other considerations, which often matter more than a 25 % excess: adjacent stages (almost no
    wiring capacitance); a smaller first stage keeps the cell's input load down; odd sizes (BUF3) make layout
    harder; how easy the change is to make later; whether the net switches at all (INIT: power-on only, so
    leakage, not dynamic power, is the cost). A small excess with such reasons is an accepted trade-off: report
    it as such (one line), not as an inadequacy. BUF20_1X1, BUF40_1X1, BUF80_1X1 at 5.0 are accepted.
    Predictability also counts: the excess is on the internal node, whose wiring is negligible, so its delay
    (and the penalty) is accurately known; a larger output inverter makes the less predictable delay, the one
    into the external (wired) load, smaller. Better-predicted delay can be worth a slightly longer one.

### F. Leaf-cell bench (improvement 3)

F1. When a new **leaf** cell (transistors below it, e.g. LER_4X2) has no definite error left, and before its
    parent is simulated: a bench `km_tb_lib/sch/TST_<LEAF>.sch` (one cell, docs/procedures/xschem_drawing.md item 11) drives
    the operating cases of B1 (hold, load, initialize/reset, each with D = 0 and 1) and is run both in
    ngspice (the transistor schematic) and in iVerilog (the model), from the Main UI (`run_sim_ui.py`,
    CarrySave docs/procedures/flow.md). The recorded outputs must agree at every falling CLK edge. A polarity or
    initialization error then shows in the leaf, not in the resonator. Existing leaf benches (e.g.
    TST_DLER_5X2, TST_LTCHSN_6X1 in ver_lib) are the pattern.

### E. Consistency with the rest of the flow

E1. **Parents** of a changed symbol (`rg -l "sym/<CELL>.sym" --glob '*.sch'` over std28_lib): pins moved?
    (docs/procedures/xschem_drawing.md item 12ii.)
E2. **The architecture YAML** (SimLib `dsp/**/<cell>.yml`) lists every pin of every cell (CarrySave
    `lib/arch_netlist.py` Struct refuses otherwise) and the new cells and nets; say what must be added
    before the bench can be regenerated. **Every round** (improvement 6), once the YAML loads: netlist the
    cell as Verilog (`xschem -q -x -n -w -o SCRATCH/<cell>_revN FILE`) and run
    `vy tools/arch_vcheck.py <cell>.yml SCRATCH/<cell>_revN/<CELL>.v` from the CarrySave root (it compares
    every pin bit of every instance with the YAML; exit 1 on a difference). A difference is reported: either
    the schematic or the YAML is behind.
E3. **Uncommitted files**: list them; committing is the designer's.

## 3. Fixing directly or reporting

Designer, 2026-11-29: a fix known with high confidence may be made directly in the new symbol and schematic
(std28_lib); everything else is reported, the designer fixes it, and the next round checks it.

**Made directly** (each verified by netlisting before and after; only the expected lines may differ; listed
in the report under "Fixed by Claude"):
- syntax errors in a Verilog model with one obvious repair (missing comma or semicolon, a port name used
  under another spelling when the module has exactly one candidate);
- duplicate label-instance names gN: rename to unused numbers (netlist identical);
- the `endmodule //` comment and comments that misname the module or a signal.

**Reported, never fixed directly** (the designer's decision; give the suggested fix):
- anything that changes a net: wrong-net labels, even in an obvious mirror pair; arraying an instance;
  connecting an unconnected pin;
- polarity, initialization, reset and timing;
- buffering and sizing;
- MODEL overrides, new modules, pin order, symbol geometry;
- anything in a cell that is not new or under development in this series of rounds (existing cells are
  changed only by making a new numbered cell, docs/procedures/xschem_drawing.md item 12i).

When in doubt, report. Never commit std28_lib; never delete a file.

## 4. The report

- First line: how many earlier items are fixed, and how many remain; the netlist folder (full path).
- **Fixed** since the last round (one line each).
- **Fixed by Claude** (section 3), with the netlist evidence that nothing else changed.
- **Definite errors**, numbered, each with: file (full path), instance/label name and coordinates, the
  netlist line as evidence, what it causes, the suggested fix.
- **Likely functional problems**, with the reasoning (the B1 table) and the suggested fix.
- **To check in simulation** (B4, D1).
- **Minor** items (A5, C4).
- What comes next (ver_lib refresh, YAML update, bench regeneration) and the question to the designer.
Define every term and number as `~/.claude/CLAUDE.md` "Defining terms" requires.

## 5. Record

The reports go in the conversation and are summarized, by round, in `docs/sch_review/<CELL>/check.md`
(section 0). Rules learned in a round go into this file, not into memory.

## 6. Agreed improvements (designer 2026-11-29, all seven agreed)

Done in this file: 2 (spec line, section 0), 3 (leaf bench, check F1), 4 (snapshot per round, step 1.1),
5 (check file, section 0), 6 (arch_vcheck every round, check E2). Still to build (each a plan of its own,
made in two phases as `~/.claude/CLAUDE.md` requires, before any code):

1. **`tools/cell_check.py CELL`** (CarrySave). First iteration done 2026-11-29: the Verilog checks C1-C4
   (section 2 C). Still to add: from the cell's SPICE netlist and the symbols' pin directions, 1-bit
   instances on buses (A3: a label wider than pin width x instance count), nets with no driver or two
   drivers (A2, A4), duplicate instance and label names (A5), sim_pinnumber gaps (A6), and fan-out per net
   (D1). Claude then does only the judgment checks (B, D, E). Until then the (tool) checks of A are by hand.
   **A2 and A4 exist since 2026-12-14** in `tools/port_bench.py` (`net_check()`, step 0 of `docs/procedures/flow.md`
   3.9), on the Verilog netlist iVerilog compiled: nets with two drivers (parallel buffers on one input allowed) or
   none. `vy tools/port_bench.py BENCH --no-compare` runs it, with `cell_check.py`, on a bench already run in
   iVerilog; moving `net_check()` into cell_check.py is the remaining step.
7. **An input-capacitance table** of the library cells' input pins (from characterization), so that D1
   computes load ratios. Source and format to be decided with the designer.
