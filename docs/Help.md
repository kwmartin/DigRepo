# Help: the DigRepo dependencies window

In this window you see what the programs and test benches in DigRepo depend on, and which of it has changed since DigRepo was last updated.
You choose which test benches of `std28_lib` are in DigRepo, and bring DigRepo up to date. Open it with:

    cd /home/Dropbox/IC_Design/DigRepo
    vy sync/sync.py

The source repos (`std28_lib`, `simlib`, ...) are never changed by this window.

## Quick start

| To do this | Do that |
|---|---|
| Add a test bench to DigRepo | tick **Include**, press **Update** |
| See if DigRepo must be updated | look at the column **Change**, or at *To update* in the bottom line |
| Bring everything in DigRepo up to date | commit your changes in the source repos, press **Update** |
| Remove a test bench from DigRepo | tick **Exclude**, press **Update** |
| See first what an update would do | press **Dry-run** |
| Find a test bench or program | type a part of its name in the filter line (Ctrl-F) |
| See which test benches are broken | press **Broken TBs** |

Everything a test bench uses comes with it: its circuits, symbols and Verilog models.

## The tree

Each row is a test bench, a program, or something it uses. Click the small arrow of a row to see what is beneath it. The colours:

| Colour | Meaning |
|---|---|
| yellow | test bench; program or test program |
| blue | circuit: a symbol with a schematic; module: a file with code that a program uses |
| green | symbol only, without a schematic |
| pink | label |
| orange | Verilog model |
| white | folder, or another kind of file |
| light red | has a fault: something it needs is missing (see *Broken test benches*) |
| grey | a file that a program names, but that is not copied to DigRepo |

Hold the mouse on a row to see its full file names.

## Programs

The repos `simlib`, `verilogparse`, `carrysave` and the simulators in Swift, Julia and Rust open to their programs. Beneath a program are the modules
and files it uses, and beneath each of those what it uses in turn. *(in verilogparse)* after a name means that the file is in another repo.

- **To update:** the files of this repo that differ from DigRepo. This row is only there when there are some.
- **Tests:** the test programs.
- **Not used by a program or test:** files in DigRepo that no program leads to, such as documents.

These rows have no boxes: which files of these repos are copied is written in `sync/manifest.yaml`. In Swift the tree shows modules (folders of
files), because Swift files do not say which other files they use.

## The column Change

Empty means up to date. Otherwise the row's own state comes first, then what is beneath it: *beneath: 2 changed* means that two files somewhere
below this row have changed.

| Change | Meaning | What Update does |
|---|---|---|
| changed | the source has a newer version than DigRepo | copies it |
| new | DigRepo does not have it yet | copies it |
| not committed | it was edited in the source and not committed | copies the committed version: commit first |
| no longer copied | it is in DigRepo, but was taken out of the manifest | moves it aside |
| missing in DigRepo | a file in DigRepo imports it, but the manifest does not copy it | nothing: add it to `sync/manifest.yaml` |
| not copied | a program names it, but it is not copied; often the program writes the file itself | nothing |

## Include, Exclude and Partial

These boxes are for the test benches of `std28_lib` and what they use.

- **Include:** the test bench is in DigRepo, or will be after the next Update, and is updated when its files change.
  All test benches that are in DigRepo have this tick.
- **Exclude:** the next Update removes it from DigRepo. Until then Include stays ticked too; afterwards both ticks are gone.
  To change your mind before the Update, click Exclude again.
- **Partial:** Update leaves it alone; you update it by hand.
- **No tick:** a test bench that is not in DigRepo, and stays out.

A click on Include does not untick a test bench that is in DigRepo: use Exclude and Update to remove it.

A *filled* box was ticked on that row. An *outlined* box with a tick follows from something else, for example a circuit that an included
test bench needs; hold the mouse on it to see why.

A circuit that an included test bench needs is never removed, and can't be excluded.

## Marking several rows at once

- Hold **Ctrl** and click to add single rows to the selection, or **Shift** and click for all rows in between. Then click a box of one
  of the selected rows: it counts for all of them.
- The box of the folder `km_tb_lib` or of `std28_lib` counts for all test benches in it. Broken ones are left out and listed.
- **Right-click** a row for *Update all*, *Exclude all* and *Ignore all*. They also take away different marks beneath that row.
  *Ignore all* means no marks; test benches that are in DigRepo keep Include.

## Dry-run and Update

**Dry-run** lists the files that would be added, changed and removed. Nothing is written.

**Update** shows the same list and asks. If you agree, it copies the files, tests the result and commits it in DigRepo. Nothing is sent to GitHub.
Removed files are moved to `work/removed/`, not deleted.

Both cover all repos in the tree.

**Commit in the source repo first.** Update copies the last commit of each repo, not the files as they are now. If a file of `std28_lib` must be
committed first, the window lists it and stops. DigRepo itself must not have uncommitted changes either.

*Marks changed: press Update* in the bottom line means that you ticked something that has not been used in an update yet. These marks are kept when
you close the window.

## Broken test benches

A test bench is shown in light red when a file it needs is missing, or lies outside `std28_lib`, so that DigRepo would not have it. It can't be included.

1. Press **Broken TBs** to see only these. Press it again to see everything.
2. Open the test bench and follow the red rows down to the fault. That row names the file.
3. Repair the schematic in xschem and save it.
4. Come back to the window: it has read the change, and the red is gone.

*Broken* only means that a file is not there. A test bench can still fail to simulate for another reason.

## Filter and Refresh

- **Filter line:** shows only the test benches, programs, tests and unused files whose name contains the text. While it or *Broken TBs* is in use, a mark on a folder counts only for the
  test benches shown.
- **Refresh:** reads all files again. Changes in the source repos are also noticed without it, when you come back to the window.

## In DigRepo without a mark

This branch, below the test benches, lists files that are in DigRepo but that no included test bench uses. Update neither updates nor removes them. Tick
Exclude to remove them, for a single row or for a whole folder.

## Keys

| Key | What it does |
|---|---|
| F1 | this help |
| F5 | Refresh |
| Ctrl-F | go to the filter line |
| Ctrl-Q | close the window |

How the program works inside is explained in `docs/deps_ui.md`.
