# Replacing a third-party symbol by one of our own (procedure symbol-swap)

How a symbol that is a copy of someone else's (e.g. xschem's GPL symbols, list in `licenses/requirements.yaml`,
`xschem_symbols`) is removed from our schematics. Learned on 2026-12-18 on the label symbols: 108530 placements of
`devices/lab_pin.sym`, `devices/lab_wire.sym` and our GPL copy `custom_devs/lab_wire.sym` were switched to
std28_lib `spice/sym/lab1_pin.sym` and `lab1_wire.sym` (std28_lib d9b0c557, SimLib 17af3321), so that only those two
files needed redrawing. The designer had to point this approach out; this document is so that it is not missed again.

## The idea

Don't redraw each copied file where it is. Find every symbol that does the same job, move all their placements onto
**one** symbol of ours, and redraw only that one. One file to change, nothing of the other party left in use.

## Steps

1. **Find what does the same job.** For the copied symbol, look in std28_lib, SimLib and xschem's library
   (`/usr/local/share/xschem/xschem_library`) for symbols with the same K block (`type`, `format`, `template`) and the
   same pins (names, positions, directions). Look beyond the list in requirements.yaml: other copies may exist
   (`rg -l 'This file is part of XSCHEM'` over the source repos; on 2026-12-18 std28_lib also had
   cnvrt_lib/sym/IOPIN_DISP.sym, IPIN_DISP.sym, LAB_WIRE_DISP.sym, not copied to DigRepo).
2. **Count the placements** of each such symbol in the source repos' tracked .sch files (not DigRepo's copies, which
   come by sync). Leave out CarrySave `docs/sch_review/` (review captures; DigRepo does not copy them). A symbol placed
   nowhere is deleted instead of swapped (the two B_BEH.sym).
3. **Choose the one target symbol** in std28_lib: an existing one of ours if there is one, else a new file. It must be
   electrically identical to the symbols it replaces (same K block lines and pins), so netlists don't change.
4. **Swap** with `licenses/swap_labels/swap_label_syms.py` (settings in its `.yaml`: `repos`, the `swap:` map
   old -> new, `new_symbol_root`):
   - `count`, then `run --dry-run --out <scratchpad>/...`, then `run --out <scratchpad>/...`;
   - every changed schematic is netlisted (SPICE and Verilog) before and after and written back if either differs;
     schematics with uncommitted changes are skipped;
   - expect about 80 s for 3200 schematics (16 parallel jobs);
   - if a run is interrupted: files it changed but did not log as `ok` are checked against `git show HEAD:<file>`
     (text = exact swap of the committed text, netlists identical), then the run is repeated; it only picks up files
     that still place an old symbol.
5. **Commit** per repo; any uncommitted work of the designer that was there before goes in a commit of its own.
6. **Delete the other party's header** from the target symbol. The designer redraws its appearance later (a visible
   change of their own: drawn anew, not edited from the other party's file); keep the pins and K block.
7. **Afterwards:** remove the old copied symbol once nothing places it; update the generators that write the old name
   and every program that recognises a symbol by its path, or it stops seeing the pins and labels. Where they are
   (all switched to `custom_devs/` on 2026-12-23): cnvrtViewDrw lib/displaysyms.py (`house()`, `base()`), lib/pinfix.py,
   regress/drc.py; SimLib gen_tst_schematic.py, tools/dsp_schematic.py and .yml, lib/templates.py,
   lib/cell_inventory.py, TstSchems/lib/sch_gen.py; CarrySave tools/lut_gen.yaml (`symbols`, then
   `vy tools/lut_gen.py templates`), tools/fix_in_place.yaml, lib/cla_model.py. Then update requirements.yaml
   and licenses/log.md.

## Still to do (2026-12-22)

Four symbols in DigRepo still have xschem's drawing (the header alone was deleted, step 6): bsource, cccs_smsh, lab1_pin and
lab1_wire (std28_lib/custom_devs/). LAB_PIN_DISP and OPIN_DISP (cnvrt_lib/sym/ in the std28_lib repository) have it too, but are
no longer copied to DigRepo. Until a symbol is redrawn it stays under
the GPL: keep it on the list in REUSE.toml, and take it off once it is drawn anew.
