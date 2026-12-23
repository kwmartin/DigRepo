# Record: the carry-save adder rename (2026-11-26)

How the rename of `docs/procedures/csa_naming.md` was planned and carried out; moved unchanged from that file (2026-12-04).

## 4. Planning the rename: phase 1 (how the plan will be made), 2026-11-26

Phase 1 of the global two-phase planning rule (`~/.claude/CLAUDE.md`, "Planning in two phases").
Phase 2, the plan itself, starts only after the designer approves this section.

### 4.1 Practice the plan must follow

- A cell rename in xschem is a rename of the `.sym`/`.sch` pair plus every instance reference
  (`C {std28_lib/CSADDR24.sym} ...`), the `schematic=` and `MODEL=`/`verilog` attributes, and the
  netlisted subcircuit/module name. Instance names and pins are not changed.
- The Verilog model is renamed with the cell: module name, file name
  (`~/.xschem/verilogParse/ver_lib/CSADDR24*.v`, CSSLCA/B/D.v, and modules that instantiate them:
  KM_CS_MULT1/2.v, KM_COEFF_GEN2.v, KM_MULTX4BTSC.v), plus `lib/verilog_fixups.yml` and
  `lib/std28_lib/km_lib/pin/pinOrder.yml`.
- A rename must not change any circuit: proof is netlist equivalence, not inspection.
- One cell per commit (or one small family), so each can be checked and reverted alone.

### 4.2 Known, and still to learn

Known: the cells, functions and reference counts (sections 1–2); std28_lib is a git submodule of
`~/.xschem/verilogParse` with an uncommitted change (the CSADDR24P/P2 label fix, section 3).

To learn before phase 2:
1. Every file kind that names these cells (xschem, Verilog, YAML, Python, SimLib, gate_table.yml,
   test benches), by `rg` over the measured roots, venvs/.git excluded.
2. Which test benches in `~/IC_Design/Testbenches` are live and which are old copies.
3. Whether Swift/TwosCmplt `Resources/CircuitLib` and `module_index.yml` regenerate from the
   netlists (decided: not edited by hand), and what reruns that pipeline.
4. How `devsync` (`~/.xschem/verilogParse/DEV_PROCESS.md`) handles the submodule, so g22 and g23
   stay identical.

### 4.3 Decisions for the designer

1. **Who edits std28_lib and ver_lib.** g22's memory says source libraries are read-and-suggest
   only. Options: Claude writes a rename script and the designer runs it; or the designer
   authorizes Claude to run it on named cells.
2. **Old names:** removed outright, or kept for a while as thin wrapper symbols/modules?
3. **Scope of test benches:** all of `~/IC_Design/Testbenches`, or only the live ones?
4. **Commit the label fix first** (CSADDR24P/P2), as its own commit, before any rename.
5. **Order:** proposed CSADDR24P6/CSSLCD first (fewest references, already used by
   KM_COEFF_MULT4), then 24M, 24P5, 24P3, 24P2, 20/20M, 24 last (most references); P4/CSSLCA/B
   anywhere (decided renamable); CSADDR24P, CSSLCC, CX_CSA2MB to `archive/`.
6. **Success criterion:** for each cell, the netlists of every top-level test bench before and
   after are identical once old→new names are mapped; the Verilog library still compiles; and
   the random-vector check of section 1 gives the same function under the new name.

### 4.4 How the plan will be checked

- Dry run first: the script lists every file and line it would change; the designer reviews it.
- Trial on CSADDR24P6/CSSLCD alone, checked by the criterion above, before the rest.
- Simpler alternative considered: keep the old cell names and add the new names only in the
  docs. Cheap, but the confusion the rename is for remains.

### 4.5 Designer's answers (2026-11-26)

1. Claude makes the changes in std28_lib (too many for the designer to do by hand and get right).
2. Old names are deleted; no wrappers.
3. Every test bench that names a renamed cell is relabelled.
5. The order of 4.3 item 5 is accepted. "You can start."

Not answered: item 4 (label fix committed first) and item 6 (success criterion). The plan below
assumes both as proposed.

## 5. The rename plan (phase 2), 2026-11-26

### 5.1 What names the cells (search of 2026-11-26)

Searched `~/.xschem` (6.2 GB), `~/IC_Design/Testbenches` (206 GB) and `/home/Dropbox/programming`
(92 GB) with `rg`, text files only, `.git`/venvs excluded; no errors. Hits by kind:

| kind | where | what to do |
|---|---|---|
| source: cells | std28_lib `km_lib/{sch,sym}` (36 files), `mult_lib/sch/COEFF_GEN3.sch`, other km_lib parents | rename files (`git mv`) and every reference |
| source: test benches | std28_lib `km_tb_lib`: TST_CSADDR24 (.sch/.sym), TST_CMPLX_FLTR3A.sch | relabel; TST_CSADDR24 becomes TST_CSA24 (it tests CSADDR24 and CSADDR24M) |
| source: pin orders | std28_lib `km_lib/pin/pinOrder.yml` | rename the keys |
| source: register | std28_lib `merge/` (cells.yaml/.md, locks.yaml, ledger.yaml) | rename the entries, so the locks stay (5.2) |
| netlisted, tracked | `verilogParse/ver_lib/<cell>.v` (header `// sch_path:`) | `git mv` and rename the module, then `lib/ver_lib_refresh.py` re-netlists them |
| comments | `verilogParse/lib/verilog_fixups.yml` | update the comments |
| CarrySave | `docs/*.md`, `km_coeff_mult4.py` | update |
| generated | `~/.xschem/{ast_store,ast_modules,unl_modules,mod_modules,simulations}`; Testbenches `NgSpice/TST_*` netlists, `SimLib/PowerConfig/*`, SimLib's `lib/glbls.py` pin-order cache and `docs/`; Swift `Resources/CircuitLib` | rebuilt by their own tools, not edited |
| legacy | Testbenches `tst_*/` (Viewdraw .nsx/.rpt/.units), `~/IC_Design/Viewdraw`, `xschem_patches/` | left alone |

### 5.2 The one open question: the Viewdraw converter

`cnvrtViewDrw` (`~/IC_Design/Viewdraw/cnvrtViewDrw`) matches cells by name and has no rename map
(README: "the converter does not apply renames yet"). After the rename, the next full conversion
would see `km_lib:CSADDR24P6` etc. as missing from std28_lib and **add the old-named cells back**;
`merge.py register` would list the new names as unlocked cells with no Viewdraw source.
Options (designer to choose):

- **a. Exclude list (recommended):** add the old names to cnvrtViewDrw `lib/exclude_cells.yaml`, so
  they are never converted again, and rename their entries in std28_lib `merge/locks.yaml` so the
  new names stay locked. Small; parents are locked, so none needs the old cells.
- **b. Rename map in the converter** (a `renames.yaml` read by the converter and merge): the
  durable fix, but new code in cnvrtViewDrw.
- **c. Rename in Viewdraw too:** contradicts "Viewdraw left alone".

a and b change cnvrtViewDrw, outside std28_lib: they need the designer's permission.

### 5.3 Steps

0. **Before:** commit the CSADDR24P/P2 label fix in std28_lib on its own. Netlist every top-level
   test bench that places a carry-save cell (xschem batch; spice and Verilog) into a new scratch
   folder: the "before" netlists.
1. **The tool:** `tools/csa_rename.py` in CarrySave, the map in `tools/csa_rename.yaml` (old → new,
   files to archive). Token replacement only where the name stands alone
   (`(?<![A-Za-z0-9_])OLD(?![A-Za-z0-9_])`, so CSADDR24 never matches CSADDR24M or TST_CSADDR24);
   `git mv` for files. `--dry-run` (default) lists every file, line and move; `--apply` does it.
2. **Dry run** for the first family (CSADDR24P6, CSSLCD); the designer reviews the list.
3. **Apply** it, run `ver_lib_refresh.py`, netlist again ("after"), and check the success criterion
   (4.3 item 6): the after-netlists equal the before-netlists once names are mapped; the Verilog
   still compiles (iverilog); the section-1 random-vector check gives the same function. Commit.
4. **The rest**, one family per commit, in the order of 4.3 item 5; then archive CSADDR24P, CSSLCC
   and CX_CSA2MB (`git mv` to `archive/`).
5. **Rebuild the generated files** (ast_store etc., NgSpice netlists, SimLib caches, Swift
   CircuitLib), then search again: no old name may remain outside the legacy and archive folders.
6. `devsync` at the end, which registers the changed cells.

### 5.4 Status (2026-11-26)

Done, steps 0–4 (this document, 5.3), each family checked and committed on its own in std28_lib,
verilogParse and cnvrtViewDrw: label fix 51ef504 (std28_lib); families p6, m, p5, p3, p2, a20, p4, a24
(std28_lib bcc9d6f … b81bc48); archive b401fcf. Each family: no old name left in std28_lib, ver_lib or
cnvrtViewDrw `out/` (except the converter's `out/*.json` records, which log Viewdraw names); the 86
netlists (43 schematics × spice/Verilog) identical to the before-netlists once names are mapped; the
section-1 random-vector function the same. Raw xschem Verilog netlists give the same iverilog result
before and after (they are not compiled directly by the design flow).

Converter (5.2, options a and b, both done): `cnvrtViewDrw/lib/renames.py` + `lib/renames.yaml` (the
map, applied to out/ after every conversion, before out/ is committed); old names in
`lib/exclude_cells.yaml` (block `carry-save rename`); README.md and docs/reference.md updated.

Tools: `tools/csa_rename.py` + `tools/csa_rename.yaml` (rename), `tools/csa_netlists.py`
(before/after netlists), `tools/csa_compare.py` (comparison).

Open:
- cnvrtViewDrw `out/` still holds the archived cells' converted files (9: CSADDR24P, CSSLCC,
  CX_CSA2MB .sch/.sym and `out/wide/` symbols): deleting them needs the designer's permission.
- `out/km_lib/sch/STORE.sch` (Viewdraw's STORE) places CX_CSA2MB; std28_lib's STORE does not, and
  nothing places STORE.
- `std28_lib/km_lib/KM_CS_MULT2.sch`: a stray copy outside `sch/` (committed 2026-11-25); its
  references were renamed too.
- Step 5: rebuild the generated files (`~/.xschem/{ast_store,ast_modules,unl_modules,mod_modules}`,
  Testbenches NgSpice netlists, SimLib caches, Swift CircuitLib); the old-named generated files stay
  until then. Step 6: `devsync` (registers the changed cells; g23 is behind).
