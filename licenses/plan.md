# Plan: meeting every copyright and licence requirement before DigRepo is published

Folder: `/home/Dropbox/IC_Design/DigRepo/licenses/`. The requirements are in `licenses/requirements.yaml` (the register; each item
has an `id`, used below). The work done is recorded in `licenses/log.md`.

Goal: DigRepo can be distributed free of charge as open source, with every third-party notice and licence condition met, and with
our own work under a licence its copyright holder has chosen.

Plans are made in two phases (designer's rule): phase 1 says what matters for planning and what the designer must decide; phase 2
is the steps. Phase 1 was written on 2026-12-18; the designer answered its decisions the same day and asked for phase 2, which
follows it below.

## Phase 1: what matters for planning this

### Established practice

- **Inventory first** (a "software bill of materials"): every file that is not our own is found and listed with its holder and
  licence, in a standard naming (SPDX identifiers, https://spdx.org/licenses/). Done in a first version: licenses/requirements.yaml.
<!-- REUSE-IgnoreStart -->
- **Per-file marking:** an `SPDX-License-Identifier:` line in each file, as used by the Linux kernel and the REUSE specification
<!-- REUSE-IgnoreEnd -->
  (https://reuse.software/), which also has a checker (`reuse lint`) that reports files without licence information.
- **Top-level files** that people and tools look for: `LICENSE` (our licence), a `NOTICE` or `THIRD_PARTY` file (third-party
  credits), and the full text of every licence used (REUSE keeps them in a `LICENSES/` folder).
- **Compatibility:** each third-party licence is checked against the licence chosen for our own work.
- **Fix at the source:** in DigRepo the copied folders are changed only in their source repositories and then synced
  (sync/manifest.yaml rule). Licence files for verilogparse/ply/ and verilogparse/pyverilog/ go into verilogParse, the
  redrawn xschem symbols into std28_lib and SimLib.

### Already known (preliminary analysis, 2026-12-18)

- DigRepo has 7843 tracked files and **no licence file at all** (`git ls-files`, commit a14a00c).
- Third-party code carried: PLY (BSD-3-Clause, 3 files), Pyverilog (Apache-2.0, 155 files, modified), the pyparsing Verilog example
  (MIT, 2 files, notice present), 6 xschem symbols (GPL-2.0-or-later), and the BSIM-IMG model compiled into
  models/std28_bsimimg.osdi (UC Berkeley licence: free distribution allowed, acknowledgement required).
- The 18 Python packages are installed by pip, not distributed; only spicelib (GPL-3.0) affects the choice of our licence.
- The tools the user installs (Xschem, NgSpice, Icarus Verilog, OpenVAF) are not distributed; they need only credit.

### What must be learned first

1. (Answered 2026-12-18: Granite SemiCom Inc.) Who holds the copyright of our own work (id `own_copyright_holder`): 12 files say "Copyright 2009 Granite Semi"; 2629 of the 2692
   schematics and symbols began as Viewdraw designs.
2. (Answered 2026-12-18: no foundry or NDA material; modified public models.) Where the model parameter values came from (id `model_sources`): no NDA (non-disclosure agreement) material may be distributed,
   encrypted or not.
3. How far our Pyverilog and PLY copies differ from upstream (ids `pyverilog`, `ply`): the changed files must be marked.
4. Whether every figure and PDF in the docs is our own (id `figures_and_docs`).
5. The licence of each external tool, from its own licence file (`tools` list, status to_verify).

### Decisions for the designer

| id | Decision | Recommendation |
|---|---|---|
| `own_copyright_holder` | (decided) who holds the copyright (company or person); written authorization if a company | — |
| `own_work_licence` | licence of our code and cell library; of the documents | Apache-2.0; CC-BY-4.0 for documents |
| `model_sources` | (decided: not from a foundry) confirm the source of the values; terms for the model binary | own short licence; say that this file is not open source |
| `patents` | patent anything (e.g. the low-power flip-flops) before publication? | decide before the repository is public |
| `xschem_symbols` | (decided: redraw) redraw the 6 GPL symbols, or keep them under the GPL | redraw (removes the GPL files) |
| `spicelib` | (decided: included) replace spicelib's RawRead by our own reader, or keep it | — |
| `xschem_patches` | publish our xschem patches (GPL) or leave them out | publish, marked GPL-2.0-or-later |
| `contributions` | how outside contributions are licensed | Developer Certificate of Origin |

### How the plan will be checked

- Every entry in licenses/requirements.yaml reaches status `done` (or is explicitly accepted), with a log entry.
- `reuse lint` (or an equivalent script) reports no file without licence information in the files to be published.
- A fresh inventory scan (searching for "Copyright", "License", "SPDX" and third-party names) finds nothing that is not in the
  register; the scan commands are in licenses/log.md, 2026-12-18.
- The open questions (holder, model origin, patents) are answered in writing by the designer, and checked by a lawyer if the
  designer wishes; this analysis is not legal advice.
- The existing release gate in README.md ("Status": licence/copyright gate and a scan for confidential content) is met.

## Phase 2: the steps

### Decisions made (designer, 2026-12-18)

| id | Decision |
|---|---|
| `own_copyright_holder` | the copyright is owned by **Granite SemiCom Inc.**, which has given permission for the release |
| `model_sources` | the models are not from a foundry and not under a non-disclosure agreement: they are modified publicly available models, several extrapolated and guessed |
| `xschem_symbols` | the 6 symbols that carry xschem's GPL header are **redrawn** (list in requirements.yaml, `redraw:`) |
| `xschem`, `icarus_verilog` | every Xschem and Icarus Verilog requirement is to be met |
| `pyside6` | PySide6's requirements apply |
| `spicelib` | first "included"; then (after spicelib was explained) **replaced by our own .raw reader**: done in SimLib, lib/raw_load.py |

Still open, and settled in step 1: our licence, the documents' licence, the model binary's terms, patents, contributions.

### Rules for every step

- A file inside a copied folder (`carrysave/`, `simlib/`, `verilogparse/`, `std28_lib/`) is changed in its source repository and
  then synced (sync/manifest.yaml rule). Files in `licenses/`, the top-level `LICENSE`, `README.md` and `docs/` are DigRepo's own.
- Changes in std28_lib are made by the designer unless the designer asks Claude for a specific one.
- Each step ends with an entry in licenses/log.md and the register's `status` set to `done` for the ids it closes.

### Steps

| Step | What | Where | Register ids | Check |
|---|---|---|---|---|
| 1 | **Done 2026-12-22 (Apache-2.0, documents included; no patents for now; no sign-off rule).** **Remaining decisions.** Choose our licence (recommended: Apache-2.0 for code and cell library), the documents' licence (recommended: CC-BY-4.0), the terms of the model binary, whether anything is to be patented before publication, and the contribution rule (recommended: Developer Certificate of Origin, a `Signed-off-by:` line in each commit). | designer | `own_work_licence`, `patents`, `contributions` | answers recorded in log.md |
| 2 | **Closed (designer, 2026-12-19): no action on the model terms.** ~~Model sources.~~ The designer lists the public models the values were derived from (name, version, where obtained). Claude reads each one's terms. Write `licenses/MODELS.md`: the origin statement of 2026-12-18, the models used and their terms, the UC Berkeley acknowledgement, and the terms of `models/std28_bsimimg.osdi` (free use and unchanged redistribution, no reverse engineering of the parameters, stated as not open source in the OSI sense). Add `licenses/BSIM-IMG.txt` (the CMC in-code statement, lines 1-55 of /home/martin/IC_Design/NgSpice/Openvaf/code/bsimimg.va). | DigRepo `licenses/` | `model_sources`, `bsim_img` | no term of a source model forbids free redistribution; BSIM-IMG conditions 2 and 4 met |
| 3 | **Closed 2026-12-23 (designer): not redrawn; xschem's symbols are copied to std28_lib/custom_devs/ with their notice and credited as GPL.** Earlier: **four symbols to redraw (bsource, cccs_smsh, lab1_pin, lab1_wire in std28_lib/custom_devs/), see requirements.yaml `state_2026_12_22`; credited as GPL until then. lab_wire.sym, both B_BEH.sym, LAB_PIN_DISP.sym and OPIN_DISP.sym are no longer copied.** **Redraw the 6 xschem symbols** (std28_lib/custom_devs/bsource.sym, std28_lib/custom_devs/lab_wire.sym, std28_lib/cnvrt_lib/sym/LAB_PIN_DISP.sym, std28_lib/cnvrt_lib/sym/OPIN_DISP.sym, std28_lib/spice/sym/B_BEH.sym, simlib/std_dig_lib/spice/sym/B_BEH.sym). Drawn anew, same pins, pin order and attributes, no GPL header. The two B_BEH symbols are placed by no schematic in DigRepo, so they may be dropped instead. | std28_lib (5), SimLib (1), then sync | `xschem_symbols` | netlists of the 215 schematics that place them (5 + 205 + 3 + 2) identical before and after; `rg -l 'This file is part of XSCHEM'` finds no file; the drawing comparison of 2026-12-18 finds no symbol at 50 % or more |
| 4 | **Done 2026-12-22.** **Xschem.** Add an SPDX line `GPL-2.0-or-later` to each patch in verilogparse/xschem_patches/ (they change xschem's GPL code). Credit Xschem; state in THIRD_PARTY.md that our schematics name symbols of xschem's library (devices/lab_pin.sym and 8 others, in 1300 schematics) that come from the user's own xschem installation and are not distributed. Confirm the licence from xschem's COPYING file. | verilogParse, then sync; DigRepo `licenses/` | `xschem`, `xschem_patches` | patches marked; GPL-2.0 text present (step 9) |
| 5 | **Done 2026-12-22.** **Icarus Verilog.** Confirm its licence from its COPYING file; credit it; record that DigRepo only runs it as a program (verilogparse/iverilog_runner.py, iverilog_runner.sh) and holds none of its files. Add to the pre-release scan (step 11) a search for VPI code, .vpi and .vvp files, so a later addition is noticed. | DigRepo `licenses/` | `icarus_verilog` | scan finds no Icarus Verilog file |
| 6 | **Done 2026-12-22 (credited; no LGPL text needed while Qt is not distributed).** **PySide6 / Qt.** Credit PySide6 and Qt under LGPL-3.0; add the LGPL-3.0 and GPL-3.0 texts. Make sure the model binary's terms (step 2) name only `models/std28_bsimimg.osdi`, so no program that uses PySide6 is under no-reverse-engineering terms (LGPL-3.0 section 4). Record in THIRD_PARTY.md what a packaged application would need (licence texts, Qt notices, replaceable Qt libraries, where Qt's source is); none is planned. | DigRepo `licenses/` | `pyside6` | texts present; model terms limited to the one file |
| 7 | **spicelib, replaced.** **Done 2026-12-18**: SimLib's own reader lib/raw_load.py replaces it (SimLib b5ee95f2, DigRepo sync eeb63bb); spicelib removed from requirements.txt. | SimLib, then DigRepo | `spicelib` | `rg spicelib` in DigRepo finds only history notes; DigRepo's tests pass |
| 8 | **Done 2026-12-22 (verilogParse 5c7c0cd).** **PLY, Pyverilog, pyparsing example.** Add verilogparse/ply/LICENSE (BSD-3-Clause, from https://github.com/dabeaz/ply) and verilogparse/pyverilog/LICENSE (Apache-2.0) plus NOTICE if upstream has one (https://github.com/PyHDI/Pyverilog). Compare our Pyverilog with upstream 1.3.0 and add `Modified by Granite SemiCom Inc., <year>` to each changed file (Apache-2.0 section 4b); the same for PLY if changed. | verilogParse, then sync | `ply`, `pyverilog`, `pyparsing_verilog_example` | every changed file marked; LICENSE files present |
| 9 | **Done 2026-12-22 (the 2009 notices stay: same company, said in licenses/COPYRIGHT).** **Our own notices.** Top-level `LICENSE` (the licence of step 1). `licenses/COPYRIGHT`: Copyright 2009-2026 Granite SemiCom Inc.; which licence covers which folders; that the line "xschem is copyright ... Shippers" in our schematics names the tool, not the owner; product names used only to refer to the products. Full texts in licenses/: Apache-2.0, BSD-3-Clause, MIT, GPL-2.0, GPL-3.0, LGPL-3.0, CC-BY-4.0 (as chosen). A `REUSE.toml` at the top declaring the licence of each folder by path, so the 7843 files need no individual header. The 12 "Copyright 2009 Granite Semi" notices updated at the source if the name has changed. | DigRepo; std28_lib and SimLib for the 12 notices | `own_copyright_holder`, `xschem_file_banner`, `trademarks` | `reuse lint` reports no file without licence information |
| 10 | **Done 2026-12-19 (tools/third_party.py, docs/third_party.md).** **THIRD_PARTY.md from the register.** A small program writes `licenses/THIRD_PARTY.md` from licenses/requirements.yaml with string.Template (designer's rule for generated text), so the credits never disagree with the register. Documented by the python-docs procedure. | DigRepo `tools/` | all third-party ids | the program's `--check` reports up to date |
| 11 | **Scan done 2026-12-22; pictures confirmed as ours by the designer 2026-12-24; export rule checked 2026-12-24, no notification needed; open: /home paths (licenses/log.md).** **The rest, then the scan.** Check every figure and PDF in the docs is our own; confirm the Cython .c files are generated (or stop distributing them); check the current US export rule for open-source encryption code; optionally say in README.md that much of the code was written with Claude. Then rescan the whole tree for "Copyright", "License", "SPDX", "This file is part of XSCHEM", third-party names, VPI and .vvp files, and compare with the register. | DigRepo, sources as needed | `figures_and_docs`, `cython_generated_c`, `export_control`, `ai_generated` | the scan finds nothing that is not in the register |
| 12 | **Signed off by the designer 2026-12-24; the repository is public (licenses/log.md).** **Release gate.** Every register entry `done` or accepted by the designer; the confidential-content scan of README.md "Status" passed; the designer signs off in log.md (and a lawyer reviews, if the designer wishes). Only then is the repository made public, **without the old history**: `sh tools/public_branch.sh "message"` puts the files of `main` in a commit without parents on the branch `public`, and only that branch is pushed (`git push URL public:main`), never `main`. DigRepo keeps `github: false` in verilogParse/devsync.yaml, because devsync would push `main`. | designer | all | log.md sign-off entry |

Order: step 1 first (the licence decides steps 6 and 9); steps 2-8 in any order; 9 and 10 after them; 11 and 12 last.
Steps 3, 4 and 8 change source repositories and end with a sync of DigRepo.
