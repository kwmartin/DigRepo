# Log: work on copyright and licence requirements

Newest entry last. Each entry: date, who, what was done or decided, and the register ids it concerns (licenses/requirements.yaml).
Decisions by the designer are quoted or summarized with the date they were made.

## 2026-12-18 — folder created; preliminary analysis (Claude, asked by the designer)

- Created `licenses/` with `README.md`, `requirements.yaml` (the register), `plan.md` (phase 1) and this log.
- Inventory of DigRepo at commit a14a00c (7843 tracked files). Commands used, from the DigRepo root:
  - licence files: `git ls-files | rg -i '(^|/)(licen[cs]e|copying|notice|copyright|authors|credits)[^/]*$'` → none.
<!-- REUSE-IgnoreStart -->
  - notices: `git ls-files -z | xargs -0 rg -i -o 'copyright...|SPDX-License-Identifier:...|GNU ... General Public License|Apache License|MIT License'`,
<!-- REUSE-IgnoreEnd -->
    tallied by text, then each kind traced to its files.
  - xschem GPL headers: `rg -l 'This file is part of XSCHEM'` → 6 files.
  - Viewdraw origin: `rg -l 'converted from Viewdraw'` on .sch/.sym → 2629 of 2692.
  - Python packages: licence fields of the installed metadata in `.venv` for each line of requirements.txt.
  - spicelib users: `rg -l '(import|from) spicelib'` → 10 files in simlib/.
  - BSIM-IMG licence: read lines 1-55 of /home/martin/IC_Design/NgSpice/Openvaf/code/bsimimg.va (the public source; no model card was read).
- Findings: see the register. Six items need the designer: own_copyright_holder, own_work_licence, model_origin, patents,
  xschem_symbols, spicelib (plus xschem_patches and contributions).
- Nothing outside `licenses/` was changed.

## 2026-12-18 — designer's decisions; phase 2 written (Claude)

- Designer: "Our copyright is owned by Granite SemiCom Inc., and we have permission for it." → `own_copyright_holder` done.
- Designer: the models "are not from a foundry or covered [by a] non-disclosure statement. They are from modified publicly available
  models; a number of different models were extrapolated and guessed in generating them." → `model_sources` (was model_origin):
  the public models used still have to be listed and their terms read (step 2, licenses/plan.md).
- Designer: the xschem symbols will be redrawn → list of 6 in the register (`xschem_symbols`, `redraw:`), with the number of
  schematics placing each (5, 205, 3, 2, 0, 0).
- New check: every tracked .sym (1382) compared with the 125 symbols of /usr/local/share/xschem/xschem_library by the share of
  identical drawing lines; 4 reached 50 % or more (bsource 82 %, lab_wire 67 %, OPIN_DISP 60 %, simlib B_BEH 50 %), all among
  the 6 with xschem's GPL header; no other symbol did.
- New check: 1300 schematics place symbols of xschem's own library (devices/lab_pin.sym 26453 times, ...); they are taken from
  the user's xschem installation, not distributed. No Icarus Verilog file is in DigRepo (file names
  matching .vvp, .vpi, vpi_user, and contents matching ivlng/vlnggen/d_cosim: none but a comment in xschem/xschemrc.tmpl).
- Designer: meet all Xschem and Icarus Verilog requirements; PySide6 requirements apply; spicelib is included → entries
  `xschem`, `icarus_verilog`, `pyside6`, `spicelib` in the register. spicelib's author is Nuno Brum (GPL-3.0, package metadata).
- Phase 2 (12 steps) written in licenses/plan.md.

## 2026-12-18 — spicelib replaced by our own .raw reader (Claude, asked by the designer)

- Designer, after spicelib was explained (a GPL-3.0 package by Nuno Brum, used only to read NgSpice .raw files): "Replace spicelib
  with our own .raw reader".
- SimLib (/home/martin/IC_Design/Testbenches/NgSpice/SimLib): lib/raw_load.py rewritten as our own reader with spicelib's calls;
  lib/raw_load.yaml (texts, example); docs/raw_load.md (python-docs procedure; line_doc: 144 lines, 15 functions, 0 problems);
  tests/test_raw_load.py (8 tests, pass); the 10 programs' imports changed to lib.raw_load; spicelib removed from SimLib's
  README.md, CLAUDE.md, AGENTS.md and three docs.
- Check before removal: both readers on 5 made-up files and 155 real raw files (14.8 GB) found under
  /home/martin/IC_Design/Testbenches, CarrySave and verilogParse: every value identical. One 2022 file without a "Command:" line
  (verilogParse simulations/greycnt.raw) was refused by spicelib and is read by the new reader.
- Not yet done: SimLib commit, DigRepo sync, removing spicelib from DigRepo's requirements.txt.

## 2026-12-18 — spicelib gone from DigRepo (Claude)

- SimLib commit b5ee95f2 (the reader); DigRepo commit ef3f98b (README description, licenses/); sync eeb63bb (simlib: 3 files
  added, 19 changed; unit tests pass); spicelib==1.6.1 removed from requirements.txt. The copy's tests/test_raw_load.py and
  tests/test_raw_strip.py pass with spicelib blocked from importing. Register entry `spicelib`: done.

## 2026-12-18 (evening, g23) — label symbols swapped onto two of our own (designer's approach, Claude)

- Designer: instead of redrawing each copied file, switch every placement of devices/lab_pin.sym, devices/lab_wire.sym and
  our GPL copy custom_devs/lab_wire.sym to std28_lib spice/sym/lab1_pin.sym and lab1_wire.sym, then redraw only those two.
- Done by licenses/swap_labels/swap_label_syms.py (DigRepo 7f497af): 3203 schematics (std28_lib 2667, SimLib 536),
  108530 placements counted before (20204 of them in CarrySave docs/sch_review/, left out: review captures DigRepo does not
  copy); SPICE and Verilog netlists identical before and after for every file. Commits std28_lib d9b0c557 (CORDIC6 edits of
  the designer separately in e009e822), SimLib 17af3321.
- The GPL header deleted from lab1_pin.sym and lab1_wire.sym; their drawing lines are still xschem's: the designer redraws
  them later; DigRepo may be synced at any time (designer).
- The process is now procedure symbol-swap: licenses/symbol_swap.md. Still to do: bsource.sym, LAB_PIN_DISP.sym,
  OPIN_DISP.sym, the two unused B_BEH.sym (delete), and three more headered files found in std28_lib (cnvrt_lib/sym/
  IOPIN_DISP.sym, IPIN_DISP.sym, LAB_WIRE_DISP.sym).

## 2026-12-19 — licences chosen (designer), notices written (Claude)

- Designer: Apache-2.0 for all our repos; std28_lib under the LaTeX Project Public License 1.3c, with renaming of
  modified files and cells required (an added condition, so std28_lib's terms are stricter than plain LPPL-1.3c).
- Written: LICENSE (top), REUSE.toml (licence by path), LICENSES/ (Apache-2.0, LPPL-1.3c, LicenseRef-LPPL-rename,
  GPL-2.0-or-later, BSD-3-Clause, MIT), std28_lib/LICENSE in the std28_lib source repo (added to sync/manifest.yaml).
- Docs are under Apache-2.0 too (designer: "all the other repos"); the CC-BY-4.0 option for docs was not taken.
- Still open: terms of models/std28_bsimimg.osdi (plan step 2), THIRD_PARTY.md, `reuse lint` (plan step 9 check).

## 2026-12-19 — model terms closed (designer)

- Step 2 of licenses/plan.md closed: nothing is to be done about the terms of models/std28_bsimimg.osdi or the sources of
  the model values. Register entries bsim_img and model_sources: closed; removed from blocking_items; the LICENSE line
  "terms still to be stated" removed.

## 2026-12-19 — reuse lint passes (Claude)

- `reuse` 6.3.0 installed on g23 with pipx (~/.local/bin/reuse). `reuse lint`: 7763 / 7763 files with copyright and licence
  information, 0 missing or unused licence texts, compliant with REUSE 3.3. Two prose lines in licenses/log.md and
  licenses/plan.md that mention SPDX tags are fenced with REUSE-IgnoreStart/End (the tool had read them as licence tags).

## 2026-12-19 — THIRD_PARTY.md (plan step 10, Claude)

- tools/third_party.py writes licenses/THIRD_PARTY.md from the register with string.Template (texts in tools/third_party.yaml):
  the third-party code whose actions name THIRD_PARTY.md (PLY, Pyverilog, the pyparsing example), our Xschem patches, the
  programs users install (Xschem, Icarus Verilog, PySide6, NgSpice, OpenVAF, GTKWave), the pip packages, and the Xschem
  library symbols our schematics place, counted at each run (1241 schematics on 2026-12-19). `--check` reports up to date.
- Documented by the python-docs procedure: docs/third_party.md (tools/line_doc.py: 0 problems; debugger route played).

## 2026-12-22 — decisions; plan steps 1, 4, 5, 6, 8, 9 done, scan of step 11 (designer, Claude)

- Designer: Apache-2.0; no action on the model file's terms or on naming the public models; no patents for now; probably no
  sign-off rule for contributions (taken as: none); "Granite Semi" in the 2009 notices is Granite SemiCom Inc. The documents
  stay under Apache-2.0 (decided 2026-12-19).
- verilogParse 5c7c0cd: ply/LICENSE, pyverilog/LICENSE, "Modified by" lines in the 5 changed files, SPDX line in the 6 xschem
  patches. Syntax trees unchanged, patches parse the same, its 8 test files pass.
- DigRepo 84fb10c: licenses/COPYRIGHT, register, REUSE.toml. Sync 701732a: 105 files added, 214 changed, 5 moved aside.
- Finding, `xschem_symbols`: the GPL comment was deleted on 2026-12-19 but the drawings are still xschem's, so the GPL still
  applies. Six files are now declared GPL-2.0-or-later (REUSE.toml, LICENSE, THIRD_PARTY.md); cccs_smsh.sym is newly found.
- Finding: simlib lib/hello.py and obfuscation/src/hello.py, whose SHA-256 is the key of the encrypted model cards, were in
  DigRepo. Now excluded from the sync, but still in DigRepo's git history (since 4d6d078). No .enc file was ever committed here.
  Before publication: publish without the old history, or make a new key and encrypt the cards again.
- Scan: no private key, token, model card, .enc, .vvp or .vpi file; no xschem header. 1412 files contain /home/martin or
  /home/Dropbox paths; 13 files (schematics
  and notes in simlib/ and elsewhere) contain names of TSMC library cells (`rg -l "BWP[0-9]+"`): to be settled before publication.
- `reuse lint`: 7866 / 7866 files with copyright and licence information. DigRepo's unit tests pass (2 skipped).

## 2026-12-22 — std_dig_lib out of DigRepo; TSMC names; history (designer, Claude)

- Designer: nothing is included in DigRepo unless it is necessary. SimLib's xschem library std_dig_lib, added on 2026-12-07
  without asking the designer, is no longer copied (89cd180, sync 61b37d9: 2586 files moved aside, 951 of them std28_lib cells
  that only it needed). SimLib's other 12 folders stay for now; the designer will go through them one by one.
- TSMC cell names: 11 of the 13 files left with std_dig_lib; the names in the other 2 (docs/FlipFlopDev.md, docs/ToDo.md) were
  removed in SimLib. tools/public_branch.sh refuses to run if such a name, an .enc file or hello.py is in the files.
- Old history: publication is from the branch `public`, made at the release by tools/public_branch.sh without main's history
  (plan step 12). main and its history stay in the private repository.
- Xschem drawings: four files left to redraw (LAB_PIN_DISP and OPIN_DISP are no longer copied).

## 2026-12-23 — xschem's symbols copied into std28_lib (designer, Claude)

- Designer: DigRepo is not to depend on xschem's `devices` library; every symbol std28_lib places is to be in std28_lib itself.
  Copying xschem's symbols with their GPL notice is accepted, so nothing is redrawn (`xschem_symbols` settled).
- In std28_lib/custom_devs/: ipin, opin, iopin, title, cccs, code, vcvs, vsource, verilog_preprocessor and verilog_timescale are
  exact copies; lab_pin and lab_wire, saved again by xschem before, got the notice back. 2698 schematics now place these
  (20008 placements). SPICE and Verilog netlists identical for 2695; in the other 3 (tst_invrtr, tst_invrtr2, tst_invrtrs) labels that
  xschem could not find before are now found.
- custom_devs/lab_wire.sym is no longer excluded from the sync. REUSE.toml and THIRD_PARTY.md list all 16 files.

## 2026-12-24 — DigRepo is public; sign-off (designer, Claude)

- Designer, plan step 11: the pictures in the documents are theirs (`figures_and_docs` done).
- Designer, plan step 12: **signed off.** GitHub reports kwmartin/DigRepo as public. It holds only the snapshots, not the history of `main`.
- Designer, licences: everything is Apache-2.0, except std28_lib, which is LPPL-1.3c. This is what LICENSE and REUSE.toml say. Files made by
  others keep their own licences, as listed there.
- LICENSE: "six symbols ... until they are redrawn" corrected to the decision of 2026-12-23: Xschem's symbols stay, under the GPL.
- US export rule (`export_control` done; Claude's reading, not a lawyer's): 15 CFR 742.15(b) asks for a notification only for "non-standard
  cryptography", that is, proprietary or unpublished methods (15 CFR 772.1). simlib/lib/enc_dec.py and simlib/obfuscation/src/enc_dec.pyx
  use only Fernet (AES-128 and HMAC-SHA256) of the public package cryptography.
- licenses/THIRD_PARTY.md written again: the counts of Xschem's symbols were out of date.
- Still open: the /home/martin and /home/Dropbox paths in the files.

## 2026-12-25 — files marked "do not distribute" taken out (designer, Claude)

- Five files of simlib/obfuscation/ begin with "CONFIDENTIAL — do not distribute this file": build_obfuscate.sh, setup_obfuscate.py,
  src/enc_dec.c, src/enc_dec.pyx and src/obfsc_decrypt_server.py. They are now excluded in sync/manifest.yaml; they stay in SimLib.
- The snapshots first published on GitHub, before this date, held them; they are gone from GitHub (last point below).
- simlib/obfuscation/src/fifo_transfer/ (consumer and provider, .pyx and .c, marked "CONFIDENTIAL — distribute only the compiled .so")
  is excluded too; it stays in SimLib.
- README_OBFUSCATE.md, the description of that folder, is taken out as well, so nothing of simlib/obfuscation/ is copied any more.
- The published snapshots were replaced twice on 2026-12-25: first by ones without the nine files, then by ones also without
  README_OBFUSCATE.md (last snapshot acfe4fd). The GitHub repository was deleted and created again the same day, so the old
  snapshots can no longer be reached there; clones made before that still hold the files.
