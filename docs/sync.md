# Copying the source repositories into DigRepo: `sync/sync.py`

How DigRepo's sync program decides what to copy, copies it, checks it and commits it, from the idea down to every line.

- [How to run it, and how to step through it in the debugger](#how-to-run-it-and-how-to-step-through-it-in-the-debugger)

1. [The sync in short](#1-the-sync-in-short)
2. [What every subroutine does](#2-what-every-subroutine-does)
3. [Step 3: the closure](#3-step-3-the-closure)
4. [Step 6: copying, moving aside, committing](#4-step-6-copying-moving-aside-committing)
5. [Stepping through the example in the debugger](#5-stepping-through-the-example-in-the-debugger)
6. [Words and symbols](#6-words-and-symbols)
7. [Line by line](#7-line-by-line)

One example is used everywhere: a made-up source with a library folder `lib/` (copied whole), a testbench `tb/TB` and five cells
`k/A`, `k/B`, `k/C`, `k/U` and `lib/INV`, described under `example:` in `sync/sync.yaml`. Every number given for it is the value of the
variable of that name in the program.

## How to run it, and how to step through it in the debugger

In a terminal, go to DigRepo's top folder first; the program is always started from there:

    cd /home/Dropbox/IC_Design/DigRepo

**To step through the example in the debugger:**

    .venv/bin/python sync/sync.py --example --debug

`.venv/bin/python` is DigRepo's own Python (made by `setup.sh`). `--example` builds the example in a new throw-away folder under
`/tmp` and prints every step of one sync with its values (section 5.3). `--debug` then builds a fresh copy of the example and runs the
same sync in Python's debugger. It stops at the start of `main` and shows `(Pdb)`, which means that the debugger is waiting for you to
type a command:

| Type | Effect |
|---|---|
| `n` | run the line marked `->` and go to the next one |
| `s` | step into the subroutine called on this line |
| `c` | continue to the next stop: the start of `stage_rules`, `grow`, `closure` or `apply_plan` |
| `r` | run to the end of this subroutine |
| `p rels` | print a variable, here rels |
| `q` | quit |

The debugger shows the example's own copy of the program (in `/tmp/sync_example_.../DigRepo/sync/sync.py`): it is the same file, so
the line numbers are the same as here.

**To stop only in some subroutines**, name them:

    .venv/bin/python sync/sync.py --example --debug --stops closure,apply_plan

**To print the steps without the debugger**, leave out `--debug`:

    .venv/bin/python sync/sync.py --example

**The real commands** (FILE is the sources file, on g22 `~/.claude/plans/digrepo-prototype/dev/sources.yaml`):

| Command | What it does |
|---|---|
| `.venv/bin/python sync/sync.py` | opens the window: choose test benches, dry-run and update there (`docs/deps_ui.md`) |
| `.venv/bin/python sync/sync.py --sources FILE --dry-run` | steps 1 to 5; nothing in DigRepo changes |
| `.venv/bin/python sync/sync.py --sources FILE` | a sync; held (exit 3) if a cell would become public for the first time |
| `.venv/bin/python sync/sync.py --sources FILE --accept-new` | a sync that publishes such cells |
| the same with `--only std28_lib` | a sync of that source only |
| `.venv/bin/python sync/sync.py --sources FILE --check` | is a sync needed? exit 0 = no, 1 = yes (about 0.1 s) |
| `.venv/bin/python sync/sync.py --sources FILE --add-extra std28_lib PATH --note "why"` | add an exception |
| `.venv/bin/python sync/sync.py --sources FILE --remove-extra std28_lib PATH` | remove one |
| `.venv/bin/python sync/sync.py --sources FILE --move-aside std28_lib km_lib` | take a folder out of the copy, once |

## 1. The sync in short

DigRepo is a **mirror**: every folder in it except its own (`sync/`, `tests/`, `tools/`, ...) is a copy of part of another
repository, a **source**: std28_lib, CarrySave, SimLib, verilogParse, and the simulators in Swift, Julia and Rust. Nobody edits the copies; a fault is fixed in the source and the
sync is run again. The program's input is four files in `sync/`, plus the sources; its output is one commit in DigRepo:

| Input | What it says |
|---|---|
| `manifest.yaml` | per source: its folder in DigRepo (`dest`), and the **rules**: single files (`files`), whole folders (`dirs`), named cells (`cells`), patterns to leave out (`exclude`), and the **roots** (`roots`: testbench cells) |
| `updates.yml` | the **marks**: for a source with `marks: true` in the manifest (std28_lib since 2026-12-23), which cells are updated, removed or left alone. They replace the rules and roots. Set in a window: `docs/deps_ui.md` |
| `extras.yaml` | the **exceptions**: files or folders copied in addition to the rules, added by hand |
| `selection.lock.yaml` | written by the last sync: the commit copied from each source, and the cells its closure chose |
| the sources file (`--sources`) | each source's folder on this machine |

The sync goes in six steps. Steps 1 to 5 only build and check a copy in a staging folder (`work/staging/<stamp>`); DigRepo itself
changes only in step 6, and only if everything passed.

| Step | What happens | Example |
|---|---|---|
| **1** | Refuse if DigRepo has uncommitted changes. | clean |
| **2** `stage_rules` | Copy each source's rule-based selection and its exceptions from the source's last commit into the staging folder. | `lib/` whole (2 files) + the exception `k/sym/U.sym`: rels = 3 files |
| **3** `grow` | For a source with roots: find every cell needed (the **closure**, section 3) and stage it. A needed cell that the lock file does not list is **new**; it is published only with `--accept-new`. | found: tb/TB, k/U, k/C; new = k/C; left = k/A, k/B |
| **4** `dep_check` | Check that every symbol a staged schematic places is staged (or is xschem's own), and so is the schematic behind every staged symbol. | need = {} (nothing missing) |
| **5** `run_tests` | Run DigRepo's unit tests on the staged copy. | no tests/ folder (passes) |
| **6** `apply_plan`, commit | Make DigRepo equal to the stage: copy new and changed files, move files no longer selected to `work/removed/<stamp>/`, write the lock file, commit. | added 2, changed 1, removed 4 |

The exit code says what happened: 0 committed (or nothing to do, or a dry run), 1 refused, 3 held. In every case but 0 after step 6,
DigRepo is unchanged.

### 1.1 Why a selection has three parts

A source holds far more than DigRepo should publish. std28_lib, for example, has about 3,400 files in the folders DigRepo uses, and
most of km_lib is not to be made public yet. Listing every cell by hand was tried first: the km_lib list grew to 228 cells, each found
by running the sync, reading its "Missing:" report and adding the cells it named.

Since 2026-12-23 std28_lib follows the marks you set in a window instead (`docs/deps_ui.md`): nothing of it is copied unless a marked
cell needs it. For a source that follows rules, and in the example of this document, the program builds the selection from three parts:

1. **Rules**, for what is copied as a whole: the libraries a downloader designs with (`diglib28`, `cstmdig28`, `spice`,
   `custom_devs`), and the code folders of the other sources.
2. **Roots**, for what follows from a choice: you name the testbenches to publish, and the program copies every cell they use,
   and every cell those cells use, down to the bottom. This is the **closure** (section 3). Adding a testbench is one line in the
   manifest.
3. **Exceptions**, for anything that fits neither: a file or folder you want public for its own sake. Listing it is the approval.

The idea is the one used by package managers (pip, npm) and build tools (make): you write down the few things you want; the tool
works out everything they depend on, and records the result in a **lock file** that is committed, so every change of the selection is
visible in DigRepo's history.

### 1.2 Held cells: nothing becomes public by accident

Because the closure follows the schematics, a change in a source can make a cell public without anyone deciding it: someone places
a new km_lib cell in a testbench, and the next sync would copy it. So a cell that the lock file does not list yet is **held**: the
sync lists it, with the schematic that needs it, changes nothing, and exits with 3. Running the sync again with `--accept-new`
publishes it. A cell that is no longer needed is not held: it is moved aside like any dropped file, and the commit message lists it.

In the example, the first sync (not shown) published TB, A, B and U. Then TB was changed to place C in place of A. The sync shown
finds C new (published, because the example runs with `--accept-new`), and A and B no longer needed (moved aside).

### 1.3 `--check`: is a sync needed?

The lock file records the commit copied from each source. `--check` asks git which files changed in each source since that commit
(`git diff --name-only`), and whether any of them is one that DigRepo takes. It also compares the manifest and the exceptions list
with the fingerprints (SHA-256) the lock file recorded. It reads nothing but git and the lock file, so it takes about 0.1 s for all
four sources (0.10 s on g22 on 2026-12-18, just after the sync 1e56358). A nightly job can run it and sync only when it exits with 1.

A change that adds a dependency is never missed: to place a new cell, a selected schematic must change, and that schematic is among
the files `--check` watches.

## 2. What every subroutine does

In the order of the file. Section 7 has a heading for each, with the line-by-line explanation.

**Small helpers**

- `git` (line 53). Runs a git command in a folder and returns what it printed, as text or (for `git archive`) as bytes. Stops the
  program if git fails, so a broken source is never half-copied. Used everywhere.
- `rel` (line 61). Writes a path inside DigRepo from DigRepo's top folder (`work/staging/...`), so that printouts are short and the same
  on every machine. Used for every printed path.
- `cell_of` (line 69). Splits a file path into its library folder and cell name: `km_lib/sym/X.sym` gives (`km_lib`, `X`). A cell is all
  files of one design in one folder (symbol, schematic, ...), so this is how files are grouped into cells.
- `excluded` (line 75). Tells whether a path matches one of the manifest's exclude patterns (shell patterns such as `*.bak`).

**Choosing and copying files**

- `select` (line 80). The files a manifest entry's rules choose: the single files, every file of the whole folders, and every file of
  the named cells, less the excluded ones. Also returns listed files the source does not track (an error).
- `stage` (line 95). Copies files from a repository's last commit into a folder, using `git archive` (so uncommitted edits are never
  copied) and unpacking the result. An exception that is a link to a file outside the source is copied as that file's contents.

**The dependency check (step 4)**

- `dep_check` (line 111). Reads every staged schematic and looks up every symbol it places, the way xschem would. Returns each symbol
  found nowhere, and each staged symbol whose schematic is not staged, with the schematics that use them.
- `dep_check.found` (line 120). Inside `dep_check`: where one symbol path is found, or None.
- `report_missing` (line 140). When `dep_check` found gaps: follows them into the source through every level, separates real gaps
  (a symbol the source does not have) from harmless ones (a primitive symbol with no schematic), and prints manifest lines. Returns
  whether anything is really missing. Since the closure was added, this fires only for sources without roots, or for a symbol a source
  lacks altogether.

**Reading the source's last commit, and the exceptions**

- `head_files` (line 177). The files of a source's last commit.
- `cat_files` (line 182). The text of many files of the last commit, read with a single git command (`git cat-file --batch`), which is
  much faster than one command per file.
- `extra_files` (line 201). Turns the exceptions list into files: an entry is a file, or a folder meaning every file under it. Returns
  the files, and entries that match nothing (an error).

**The closure (step 3)**

- `cell_index` (line 219). A table from each cell to its files, for every folder the closure may take cells from: all folders of the
  source except those copied whole.
- `closure` (line 232). Starting from the seeds (component paths written in schematics), finds every cell of the source that is needed,
  level by level (section 3). Returns each cell with who needed it first.
- `staged_refs` (line 269). Every component placed in the staged schematics of all destination folders: the seeds that make the
  SimLib and verilogParse copies, and std28_lib's whole folders (until 2026-12-23), pull in the cells they use.

**The lock file and --check**

- `sha256` (line 279). A file's SHA-256 fingerprint, or None.
- `load_yaml` (line 286). A YAML file's content, or an empty dictionary.
- `write_lock` (line 293). Writes the lock file: the fingerprints of the manifest and exceptions list, and per source its commit and
  (with roots) its cells.
- `lock_cells` (line 312). The cells the lock file records for one source.
- `check` (line 318). The `--check` command (section 1.3).

**The exceptions list commands**

- `edit_extras` (line 433). `--add-extra` and `--remove-extra`: changes `sync/extras.yaml`, refusing a path the source does not track.
- `move_aside` (line 403). `--move-aside`: takes files or folders out of the copy of a source with marks, and commits that.

**The steps of a sync**

- `marks_plan` (line 363). For a source that follows the marks of `sync/updates.yml` (std28_lib): what they ask for, compared with
  DigRepo's copy. The work is done in `sync/marks.py` and `sync/dep_graph.py`, explained in `docs/deps_ui.md`.
- `stage_marks` (line 369). Step 2 for such a source: only the files of included and excluded cells change.
- `marks_dep_check` (line 387). Step 4 for such a source: the included schematics must be complete.
- `run_tests` (line 471). Step 5: DigRepo's unit tests on the staged copy.
- `stage_rules` (line 481). Step 2, for every source.
- `grow` (line 515). Step 3: the closure of each source with roots, held cells, and the closure's files staged.
- `apply_plan` (line 567). Step 6's copying: DigRepo made equal to the stage, dropped files moved aside, counted.
- `sync` (line 594). Steps 1 to 6 in order, with the refusals, the dry run and the commit.

**The example and the program**

- `example` (line 653). Builds the example in a throw-away folder: a made-up source and a small DigRepo with a copy of this program,
  synced once; then changes the source.
- `show` (line 691). `--example`: prints the example's sync step by step, and with `--debug` runs it again in the debugger. Uses
  CarrySave's `lib/step_by_step.py` (from DigRepo's copy of CarrySave).
- `main` (line 707). Reads the command line and opens the window (no arguments), or calls `show`, `edit_extras`, `move_aside`, `check` or `sync`.

## 3. Step 3: the closure

### 3.1 The method

An xschem schematic is a text file. Each component it places is a line that starts with `C {` and the path of the component's
symbol, for example `C {k/sym/C.sym} 0 0 0 0 {name=x1}`. A symbol with a schematic behind it is a sub-circuit; its schematic places
further symbols, and so on. A cell is needed if a needed schematic places its symbol.

The closure is found in rounds, one per level of the hierarchy:

1. The first round looks at the **seeds**: a file of each root cell; every staged symbol; and every component placed in any staged
   schematic of any destination folder.
2. For each component path ("ref"): if it starts with `../` or `./` it is relative and belongs to its own folder; if xschem's own
   libraries have it (such as `devices/ipin.sym`) it is xschem's; if this source does not track it, it is not this source's. Otherwise
   its cell is found, unless it is in a folder copied whole (those cells are copied anyway).
3. The schematics of the cells found in this round are read (all at once, `cat_files`), and every component they place becomes a ref
   of the next round. A symbol's `schematic=` setting, if it names another file of the source, is followed too.
4. The rounds stop when a round finds nothing new.

Each cell is found once (the first time), so a cell used by many others costs nothing more, and a loop in the hierarchy cannot make the
rounds go on forever.

Then `grow` compares the cells found with the lock file of the last sync: **new** cells (found, not in the lock file, and not an
exception's own cell) are held unless `--accept-new`; cells in the lock file but not found are **left** (no longer needed).

### 3.2 The example, by hand

The example's source (from `example: source:` and `example: change:` in `sync/sync.yaml`), after the change:

| Cell | Its schematic places |
|---|---|
| `tb/TB` (the root) | `k/sym/C.sym`, `lib/sym/INV.sym` |
| `k/A` | `k/sym/B.sym` |
| `k/B`, `k/U` | `devices/ipin.sym` |
| `k/C` | `lib/sym/INV.sym` |
| `lib/INV` (folder `lib` copied whole) | `devices/ipin.sym` |

The exceptions list holds `k/sym/U.sym`. Step 2 has staged `lib/sch/INV.sch`, `lib/sym/INV.sym` and `k/sym/U.sym`.

The seeds are: `tb/sch/TB.sch` (the root); `k/sym/U.sym` and `lib/sym/INV.sym` (staged symbols); `devices/ipin.sym` (placed in the
staged `lib/sch/INV.sch`).

- Round 1: TB.sch gives cell `tb/TB`; U.sym gives `k/U`; INV.sym is in a folder copied whole, so it gives no cell; ipin.sym is xschem's.
  The schematics of TB and U are read: TB places C.sym and INV.sym; U places ipin.sym.
- Round 2: C.sym gives `k/C`. INV.sym and ipin.sym give nothing, as before. C's schematic is read: it places INV.sym.
- Round 3: nothing new. The closure is {tb/TB, k/U, k/C}: 3 cells.

The lock file of the first sync lists tb/TB, k/A, k/B and k/U. So new = [k/C] and left = [k/A, k/B]. A and B are not needed any more,
because TB no longer places A, and only A placed B. U stays, because it is an exception.

### 3.3 The same, as the program does it

In the debugger (section 5.2), at the end of `closure`:

    found = {('tb', 'TB'): 'root', ('k', 'U'): 'staged symbol', ('k', 'C'): 'tb/sch/TB.sch'}

and in `grow`, after line 548: `new` = `[('k', 'C')]`, `left` = `[('k', 'A'), ('k', 'B')]`. `grow` then stages the 5 files of the cells
found that step 2 has not staged (`add`: `k/sch/C.sch`, `k/sch/U.sch`, `k/sym/C.sym`, `tb/sch/TB.sch`, `tb/sym/TB.sym`), and prints
`lib closure: 3 cells, 5 more files staged (1 new, 2 no longer needed)`.

## 4. Step 6: copying, moving aside, committing

After steps 3 to 5 have passed, `apply_plan` compares, for each source, the files DigRepo holds now with the staged selection:

- a file DigRepo holds that is no longer selected is **moved** to `work/removed/<stamp>/` (never deleted; `work/` is not tracked
  by git, so the file stays on disk until you remove it);
- a selected file DigRepo does not hold is **added**; one whose bytes differ is **changed**; one with the same bytes is left alone.

In the example: C.sch and C.sym are added (2), TB.sch is changed (1), and A.sch, A.sym, B.sch, B.sym are moved aside (4). Then `sync`
writes the lock file, has git record the destination folders and the lock file, and commits with this message (from the templates
`commit_msg` and `commit_cells` in `sync.yaml`):

    sync: lib

    Copied by sync/sync.py from the source commits:
      lib 8959a7b72d7aad978325f8fad7aff4c39fd6e8af
    Added 2, changed 1, removed 4 files.
    Cells newly public (closure): k/C
    Cells no longer needed (moved aside): k/A, k/B

The source commit (8959a7b...) is the same on every run, because `example` fixes git's author names and dates.

## 5. Stepping through the example in the debugger

Run these from `/home/Dropbox/IC_Design/DigRepo`.

| Command | What it does |
|---|---|
| `.venv/bin/python sync/sync.py --example` | prints every step of the example's sync (section 5.3) |
| `.venv/bin/python sync/sync.py --example --debug` | the same, then stops in the debugger at the start of `main` |
| `.venv/bin/python sync/sync.py --example --debug --stops grow,apply_plan` | the same, stopping only in the subroutines you name |

Each run builds the example in a new folder `/tmp/sync_example_...`; the debugger's heading names it, so you can look at the files
(`source/`, `DigRepo/`) afterwards. These folders are not removed by the program.

### 5.1 Debugger commands

| Type | Effect |
|---|---|
| `n` | run this line, go to the next |
| `s` | step into the subroutine called on this line |
| `c` | continue to the next stop |
| `r` | run to the end of this subroutine; its result is shown after `->` |
| `p rels, found` | print variables |
| `a` | print the inputs of this subroutine |
| `l` | show the program around this line |
| `q` | quit |

The arrow `->` marks the line that runs **next**, so a variable can be printed only after its line has been passed. A variable called
`n`, `r`, `a`, `c` or `l` must be printed with `p`, because the letter alone is a command. Lines the program prints (such as
`lib @ 8959a7b72d: 3 files staged`) appear between the debugger's lines, when the line that prints them runs.

### 5.2 A route through the example

Starting with `.venv/bin/python sync/sync.py --example --debug`:

| At | Type | You should see |
|---|---|---|
| the start of `main` | `c` | the arrow at line 485, the start of `stage_rules` |
| `stage_rules`, line 485 | `r` | `lib @ 8959a7b72d: 3 files staged -> std28_lib/`, then `--Return--` at line 512 |
| line 512 | `p rels` | `['k/sym/U.sym', 'lib/sch/INV.sch', 'lib/sym/INV.sym']` |
| | `c` | the arrow at line 519, the start of `grow` |
| `grow`, line 519 | `c` | the arrow at line 237, the start of `closure` |
| `closure`, line 237 | `r`, then `p found` | `{('tb', 'TB'): 'root', ('k', 'U'): 'staged symbol', ('k', 'C'): 'tb/sch/TB.sch'}` |
| line 266 | `n` four times | back in `grow`, the arrow at line 549 |
| line 549 | `p new, left` | `([('k', 'C')], [('k', 'A'), ('k', 'B')])` |
| | `c` | `lib closure: 3 cells, ...`, `unit tests: pass (no tests/ folder)`, then the arrow at line 570, the start of `apply_plan` |
| `apply_plan`, line 570 | `r` | four lines `removed from selection, moved aside: ...`, then `--Return--` at line 591 |
| line 591 | `p added, changed, removed` | `(2, 1, 4)` |
| | `c` | `committed: added 2, changed 1, removed 4`, and the program ends |

### 5.3 What the program prints for the example

First the sync's own lines, then the variables of each step, recorded as each subroutine returns:

<!-- output: --example -->
```
lib @ 8959a7b72d: 3 files staged -> std28_lib/
lib closure: 3 cells, 5 more files staged (1 new, 2 no longer needed)
unit tests: pass (no tests/ folder)
removed from selection, moved aside: std28_lib/k/sch/A.sch -> work/removed/example/std28_lib/k/sch/A.sch
removed from selection, moved aside: std28_lib/k/sch/B.sch -> work/removed/example/std28_lib/k/sch/B.sch
removed from selection, moved aside: std28_lib/k/sym/A.sym -> work/removed/example/std28_lib/k/sym/A.sym
removed from selection, moved aside: std28_lib/k/sym/B.sym -> work/removed/example/std28_lib/k/sym/B.sym
committed: added 2, changed 1, removed 4

The steps of the example's sync (above: what the program prints). The names are the program's variables;
compare them in the debugger (--example --debug).

stage_rules (line 481): step 2: the rule-based selection (dirs: lib) and the exceptions, staged

      shas = {'lib': '8959a7b72d7aad978325f8fad7aff4c39fd6e8af'}   source -> its HEAD commit
      rels = ['k/sym/U.sym', 'lib/sch/INV.sch', 'lib/sym/INV.sym']   files staged: lib/ whole + the exception U.sym
   ex_keys = {'lib': {('k', 'U')}}   cells of the exceptions (approved by being listed)

closure (line 232): step 3: the cells needed, followed through every level

     seeds = [['tb/sch/TB.sch', 'root'], ['k/sym/U.sym', 'staged symbol'], ['lib/sym/INV.sym', 'staged symbol'], ['devices/ipin.sym', 'std28_lib/lib/sch/INV.sch']]   (ref, who wrote it): the root, the exceptions' symbols, refs in staged schematics
     found = {('tb', 'TB'): 'root', ('k', 'U'): 'staged symbol', ('k', 'C'): 'tb/sch/TB.sch'}   (folder, cell) -> who needs it first

grow (line 515): step 3: compared with the lock file of the first sync

       new = [['k', 'C']]   cells not public yet (published: --accept-new)
      left = [['k', 'A'], ['k', 'B']]   cells no longer needed
       add = ['k/sch/C.sch', 'k/sch/U.sch', 'k/sym/C.sym', 'tb/sch/TB.sch', 'tb/sym/TB.sym']   files staged for the closure

dep_check (line 111): step 4: anything a staged schematic uses but the stage lacks

      need =           {}   missing ref -> who uses it (empty = nothing missing)

apply_plan (line 567): step 6: DigRepo made equal to the stage

     added =            2   files new in DigRepo
   changed =            1   files whose bytes changed
   removed =            4   files moved aside

sync (line 594): step 6: the commit

       msg = sync: lib

Copied by sync/sync.py from the source commits:
  lib 8959a7b72d7aad978325f8fad7aff4c39fd6e8af
Added 2, changed 1, removed 4 files.
Cells newly public (closure): k/C
Cells no longer needed (moved aside): k/A, k/B
   the commit message
```

## 6. Words and symbols

| Word | Meaning |
|---|---|
| source | one of the repositories DigRepo copies from (std28_lib, CarrySave, SimLib, verilogParse) |
| mirror | a repository whose folders are copies made by a program, never edited by hand |
| manifest | `sync/manifest.yaml`: per source, where its copy goes and the rules of what is copied |
| rule | an entry of the manifest: `files`, `dirs` (whole folders), `cells`, `exclude` |
| cell | all files of one design in one library folder, named NAME.* (symbol, schematic, ...) |
| symbol | an xschem `.sym` file: the drawing of a component, placed in schematics |
| schematic | an xschem `.sch` file: a circuit, made of placed symbols |
| ref | a component path as written in a schematic, e.g. `k/sym/C.sym` |
| primitive | a symbol with no schematic behind it (a transistor, a pin) |
| root | a testbench cell named under `roots:` in the manifest; the closure starts from it |
| closure | every cell needed by the roots, the exceptions and the staged schematics, followed down every level |
| seed | a ref that starts the closure |
| exception | an entry of `sync/extras.yaml`: a file or folder copied in addition to the rules |
| lock file | `sync/selection.lock.yaml`: written by each sync; the commits copied and the closure's cells |
| new cell | a cell the closure needs that the lock file does not list; held until `--accept-new` |
| held | a sync stopped (exit 3) because of new cells; nothing changed |
| stage, staging folder | `work/staging/<stamp>`: the copy built and checked before DigRepo is touched |
| stamp | the run's name: the date and time, or `--stamp` |
| moved aside | moved to `work/removed/<stamp>/`, not deleted |
| HEAD | a repository's last commit |
| SHA | the 40-hex-digit name git gives a commit |
| SHA-256 | a 64-hex-digit fingerprint of a file's bytes |
| `git archive` | git's command that packs files of a commit into one tar file |
| tar file | one file holding many files with their folders |
| `xschem_roots` | extra xschem library folders (in `sync.yaml`), inside the staging folder |
| sharedir | where xschem is installed, `/usr/local/share/xschem`; its `xschem_library` holds xschem's own symbols |
| exit code | the number a program ends with: 0 = success here, 1 = refused, 3 = held |
| docstring | text between triple quotes at the start of a file or function: its description |
| `set`, `dict`, `list`, tuple | Python's collections: unordered unique items; key -> value pairs; an ordered list; a fixed group such as `('k', 'C')` |
| `|=` | add the items of the right-hand set to the left-hand one |

## 7. Line by line

Every line of the program that is not blank. "Example" means the example of section 3.2. After an edit of the program,
`.venv/bin/python /home/Dropbox/programming/Python/CarrySave/tools/line_doc.py docs/sync.md sync/sync.py --update` corrects the line
numbers and the printed example here, and lists the lines whose explanation has to be rewritten.

### 7.1 Description at the top of the file

**1: `"""Copy the manifest's selection from the source repos into DigRepo: stage, check, commit.`**

Starts the file's description (a docstring: text between triple quotes, which Python keeps as the module's help and does not run). It
says what the program does in one line: it copies what the manifest selects from the source repositories into DigRepo, in three
phases: stage (copy into a scratch folder), check, commit.

**3: `usage: sync.py                 opens the window sync/deps_ui.py: choose, dry-run and update there`**

Without arguments, the program opens the window `sync/deps_ui.py` (docs/deps_ui.md). That is the normal way to update std28_lib.

**4: `       sync.py --sources FILE [--dry-run] [--no-commit] [--accept-new]`**

With arguments it does a sync without a window. `--dry-run` stops before anything changes, `--no-commit` changes the files but makes no commit, `--accept-new` allows cells to become public for the first time.

**5: `       sync.py --sources FILE --check`**

The second way: only answer "is a sync needed?" (`check`, section 2).

**6: `       sync.py --sources FILE --add-extra SOURCE PATH... [--note TEXT]`**

The third way: add files or folders to the exceptions list `sync/extras.yaml`, with an optional note saying why.

**7: `       sync.py --sources FILE --remove-extra SOURCE PATH...`**

The fourth way: take entries out of the exceptions list.

**8: `       sync.py --sources FILE --move-aside SOURCE PATH...`**

takes files or folders out of the copy of a source that follows marks;

**9: `       sync.py --example [--debug [--stops F,G]]`**

The fifth way: the worked example of this document (section 5), optionally in the debugger, stopping in the functions named after
`--stops`.

**10: `  FILE: dev-only YAML, source name -> repo path (never copied); without --sources: sources_file in deps_ui.yaml.`**

The sources file says where each source repository is on this machine. If it is not given, the one named by `sources_file:` in `sync/deps_ui.yaml` is used.

**11: `  --only NAME...: only these sources; the copies of the others stay as they are.`**

Sync some of the sources. The window uses this with the names of all repos in its tree.

**12: `The selection of a source is: its manifest files/dirs/cells, plus its entries in sync/extras.yaml (files`**

Starts the definition of a source's selection: the rules of its manifest entry (single files, whole folders, named cells), then the
exceptions list,

**13: ``or folders added by hand), plus, for a source with `roots:` (testbench cells), the closure: every cell of``**

then, for a source that has `roots:` (testbench cells chosen by hand), the closure: every cell of that source that something needs.

**14: `that source used by the roots, the extras and every staged schematic, followed through every level. The`**

"Something" is the roots, the exceptions, or any schematic already staged; "followed through every level" means that the cells used
by a needed cell are needed too, and so on down.

**15: `closure's cells are recorded in sync/selection.lock.yaml (generated) with each source's SHA.`**

The closure's result is written to the lock file `sync/selection.lock.yaml`, with the commit (SHA) copied from each source.

**16: ``A source with `marks: true` follows sync/updates.yml instead (written by sync/deps_ui.py; sync/marks.py):``**

std28_lib is the source that has `marks: true` in the manifest. Its marks are set in the window `sync/deps_ui.py` (docs/deps_ui.md) and

**17: `included cells are updated, excluded ones removed, all other files of the copy stay as they are.`**

say what happens to each cell. A file without a mark is neither updated nor removed.

**18: `Steps: 1 refuse if DigRepo has uncommitted changes or a source isn't a git repo; 2 stage each source's`**

Starts the list of the six steps. Step 1 refuses to work on a DigRepo with uncommitted changes. Step 2 copies each source's selection
into the staging folder,

**19: `selection from its committed HEAD (git archive; working-tree edits are never copied); 3 closure of the`**

always from the source's last commit (HEAD), using `git archive`, so that a file being edited but not committed is never copied.
Step 3 computes the closure;

**20: `sources with roots; a cell not in the lock file yet is held (exit 3) unless --accept-new; 4 dependency`**

a needed cell that the lock file does not list yet is not published until a run with `--accept-new` ("held", exit code 3). Step 4
is the dependency check:

**21: `check: every symbol a staged .sch uses, and the schematic of every staged symbol it uses, is staged or is`**

every symbol that a staged schematic places must be staged too, and so must the schematic behind every staged symbol,

**22: `xschem's own; 5 run DigRepo's unit tests on the staged tree; 6 only if 3-5 pass: replace DigRepo's copy,`**

unless it belongs to xschem itself. Step 5 runs DigRepo's own unit tests on the staged copy. Step 6, only if steps 3 to 5 passed,
makes DigRepo equal to the staged copy,

**23: `move files dropped from the selection aside (work/removed/<stamp>/, never deleted), write the lock file,`**

moves each file that is no longer selected to `work/removed/<stamp>/` (it is never deleted), writes the lock file,

**24: `commit with the source SHAs. Exit 0 = committed or nothing to do; 1 = refused (nothing changed);`**

and commits, with the source commits in the message. Exit code 0 means committed or nothing to do; 1 means refused, with nothing
changed;

**25: `3 = held: new cells need --accept-new (nothing changed).`**

3 means held: new cells wait for `--accept-new`, and nothing was changed.

**26: `--move-aside: take files or folders out of the copy of a source with marks, and commit that.`**

What `--move-aside` does: once, without setting a mark.

**27: `--check: exit 0 if no selected file changed in any source since the SHA in the lock file and`**

What `--check` answers: 0 if no file that DigRepo takes has changed in any source since the commit recorded in the lock file, and
the manifest and the exceptions list are unchanged;

**28: `manifest.yaml/extras.yaml are unchanged, else 1 (reads git and the lock file only).`**

otherwise 1. It reads only git and the lock file, so it takes about 0.1 s.

**29: `--example: a sync of a tiny made-up source in a throw-away folder, every step printed (example: in`**

What `--example` does: it builds a tiny made-up source and DigRepo in a throw-away folder and shows one sync of it, step by step.

**30: `sync.yaml); with --debug, then the same run in the debugger. Explained: docs/sync.md."""`**

With `--debug` the same sync is run again, in Python's debugger. The triple quotes end the description.

### 7.2 Imports, settings and constants

**31: `import argparse, fnmatch, hashlib, importlib.util, io, os, posixpath, re, shutil, subprocess, sys, tarfile`**

Loads Python's standard modules: `argparse` reads the command line; `fnmatch` matches shell patterns such as `*.bak`; `hashlib`
computes SHA-256; `importlib.util` loads the example's copy of this file; `io` treats bytes in memory as a file; `os` sets the
example's git names and dates; `posixpath` joins paths written with `/`; `re` is regular expressions; `shutil` copies and moves
files; `subprocess` runs git; `sys` gives the path list and the exit; `tarfile` unpacks what `git archive` produces.

**32: `import tempfile, time`**

`tempfile` makes the example's throw-away folder; `time` gives the date and time for folder names.

**33: `from contextlib import redirect_stdout`**

`redirect_stdout` sends printing somewhere else for a while; the example uses it to hide its set-up sync.

**34: `from pathlib import Path`**

`Path` is a file path that can be joined with `/`.

**35: `from string import Template`**

`Template` fills `$name` placeholders in the texts of `sync.yaml`.

**36: `import yaml`**

The YAML reader and writer (PyYAML).

**38: `setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)`**

A one-line function: `setTmplt(text, values)` fills the `$name` placeholders of text from the dictionary values. All printed
texts are templates in `sync.yaml`, filled with it.

**39: `SYNC = Path(__file__).resolve().parent`**

SYNC is the folder this file is in, `DigRepo/sync`. `resolve()` turns it into an absolute path.

**40: `ROOT = SYNC.parent`**

ROOT is DigRepo's top folder, the one above `sync/`.

**41: `sys.path.insert(0, str(ROOT))`**

Puts ROOT first in the list of folders Python searches for modules, so that the next line finds `digpaths.py` there.

**42: `sys.path.insert(0, str(SYNC))`**

Lets Python find the modules in `sync/` also when this program is loaded from elsewhere (the example, the tests).

**43: `import digpaths  # noqa: E402`**

`digpaths.py` (in ROOT) turns the names of `paths.yaml` into folders, for example `xschem_libs` into `DigRepo/std28_lib`. The comment
tells the style checker that this late import is deliberate.

**44: `import marks  # noqa: E402`**

`sync/marks.py`: the marks applied to a source's last commit.

**46: `CFG = yaml.safe_load((SYNC / 'sync.yaml').read_text())`**

CFG is the content of `sync/sync.yaml`: the settings (such as `xschem_sharedir`), every printed text, and the example.

**47: `REF = re.compile(r'^C \{([^}]*)\}', re.M)`**

A regular expression that finds the components a schematic places. In an xschem schematic each placed component is a line
`C {path/of/its.sym} x y rotation flip {attributes}`; the expression captures the path between the first braces. `re.M` makes
`^` match at the start of every line.

**48: `SCH_ATTR = re.compile(r'schematic=([^\s}"]+)')`**

Finds `schematic=PATH` in a symbol file: a symbol can name the schematic behind it explicitly, when its name differs from the
symbol's.

**49: `LOCK = SYNC / 'selection.lock.yaml'`**

The lock file's path.

### 7.3 Small helpers

**50: `UPDATES = SYNC / 'updates.yml'`**

The file with the marks, written by the Update button of the window.

#### `git` (line 53)

**53: `def git(repo, *args, binary=False):`**

Defines `git`. It takes the repository folder, any git arguments, and whether the output is bytes.

**54: `  """Run git in repo; return its output (text, or bytes when binary). Stops the program if git fails."""`**

Its description: runs git in repo and returns what git printed; if git fails, the program stops with an error.

**55: `  r = subprocess.run(['git', '-C', str(repo), *args], capture_output=True, check=True)`**

Runs `git -C repo ARGS`; `-C` makes git work in that folder. `capture_output` keeps what it prints; `check=True` raises an error if
git fails.

**56: `  if binary:`**

For `git archive` the output is a tar file, which must stay bytes:

**57: `    return r.stdout`**

so it is returned as it is.

**58: `  return r.stdout.decode()`**

Otherwise it is turned into text.

#### `rel` (line 61)

**61: `def rel(path):`**

Defines `rel`, which shortens a path for printing.

**62: `  """A path inside DigRepo, written from DigRepo's top folder (shorter, and the same on every machine)."""`**

Its description: a path inside DigRepo is printed from DigRepo's top, so the same text appears on every machine.

**63: `  path = Path(path)`**

Makes sure path is a Path.

**64: `  if ROOT in path.parents:`**

If the path lies inside DigRepo,

**65: `    return str(path.relative_to(ROOT))`**

return it relative to the top, for example `work/staging/2026-12-18_132241`.

**66: `  return str(path)`**

A path outside DigRepo is returned whole.

#### `cell_of` (line 69)

**69: `def cell_of(r):`**

Defines `cell_of`.

**70: `  """(top folder, cell name) of a file path: km_lib/sym/X.sym -> ('km_lib', 'X')."""`**

Its description, with an example. A cell is all the files of one design in one library folder: its symbol, its schematic, and any
other file named after it.

**71: `  p = Path(r)`**

Makes a Path of the file path, to take it apart.

**72: `  return p.parts[0], p.name.split('.')[0]`**

Returns the first folder (the library folder, `km_lib`) and the file name up to the first dot (the cell's name, `X`).

#### `excluded` (line 75)

**75: `def excluded(r, excl):`**

Defines `excluded`.

**76: `  """True if the path matches one of the exclude patterns."""`**

Its description: tells whether a path matches one of the manifest's exclude patterns.

**77: `  return any(fnmatch.fnmatch(r, x) for x in excl)`**

Tries each pattern in turn; `fnmatch` uses shell rules, in which `*` also matches `/`, so `docs/sch_review/*` covers every
sub-folder.

### 7.4 Choosing and copying files

#### `select` (line 80)

**80: `def select(repo, spec):`**

Defines `select`. spec is the source's entry in the manifest.

**81: `  """Tracked paths of the source chosen by the rules of one manifest entry (files, dirs, cells)."""`**

Its description: the files that the manifest's rules choose. The exceptions and the closure are added later, by `stage_rules` and `grow`.

**82: `  tracked = [l for l in git(repo, 'ls-files').splitlines() if l]`**

The files git tracks in the source (one per line of `git ls-files`), as a list; empty lines are dropped.

**83: `  excl = spec.get('exclude', [])`**

The exclude patterns of this entry, or none.

**84: `  out = set(f for f in spec.get('files', []) if f in tracked)`**

Starts the selection with the single files listed under `files:`, those that git tracks.

**85: `  for d in spec.get('dirs', []):`**

For each whole folder listed under `dirs:`:

**86: `    out |= {r for r in tracked if r.startswith(d + '/') and not excluded(r, excl)}`**

add every tracked file under it that no exclude pattern matches.

**87: `  for d, cells in (spec.get('cells') or {}).items():`**

For each folder listed under `cells:` with its cell names:

**88: `    names = set(cells)`**

the names as a set, for fast lookup;

**89: `    out |= {r for r in tracked if r.startswith(d + '/') and not excluded(r, excl) and cell_of(r)[1] in names}`**

add every tracked file under that folder whose cell name is one of them.

**90: `  chosen = sorted(out)`**

The selection, sorted.

**91: `  missing = sorted(set(spec.get('files', [])) - set(tracked))`**

The files listed under `files:` that git does not track: a manifest error, reported by `stage_rules`.

**92: `  return chosen, missing`**

Returns both.

#### `stage` (line 95)

**95: `def stage(repo, rels, dst, follow=()):`**

Defines `stage`. `follow` is empty unless the caller gives the exceptions of `sync/extras.yaml`.

**96: `  """Copy the named paths (None = all) of the source's HEAD commit into the folder dst.`**

Its description: copies files from the source's last commit into a folder. rels = None means every file.

**97: `  follow: the extras. One that is a link to a full path is copied as the contents of the file it leads to."""`**

A link is a small file that only names another file. std28_lib's `OUT_BUS24.v` is a link to `/home/martin/IC_Design/Verilog/OUT_BUS24.v`,
which does not exist on another computer, so DigRepo needs the contents. Only files the designer listed as exceptions are treated this way:
a file outside the source must never get into DigRepo unnoticed.

**98: `  dst.mkdir(parents=True, exist_ok=True)`**

Makes the folder, and the folders above it, if needed.

**99: `  if rels is not None and not rels:`**

An empty list means nothing to copy:

**100: `    return`**

so it stops here. (Without this, `git archive HEAD` with no paths would copy everything.)

**101: `  data = git(repo, 'archive', 'HEAD', *(['--', *rels] if rels else []), binary=True)`**

Asks git for a tar file of the last commit, limited to the paths after `--` when there are some. A tar file is one file that holds
many, with their folders.

**102: `  if data:`**

If git produced anything,

**103: `    with tarfile.open(fileobj=io.BytesIO(data)) as t:`**

open the bytes as a tar file in memory,

**104: `      links = [m for m in t if m.issym() and m.name in follow and Path(m.linkname).is_absolute()]`**

Find the exceptions that are links to a full path (one starting with `/`). `issym()` is true for a link; `linkname` is the path it leads to.

**105: `      t.extractall(dst, [m for m in t if m not in links], filter='data')`**

Unpack everything else into dst. `filter='data'` refuses anything unsafe, such as a link pointing outside dst: any other link of that kind
still stops the sync.

**106: `      for m in links:`**

For each of those links:

**107: `        (dst / m.name).parent.mkdir(parents=True, exist_ok=True)`**

make its folder if needed,

**108: `        shutil.copyfile(m.linkname, dst / m.name)`**

and write an ordinary file with the contents of the file it leads to, as that file is now (it is outside the source's git, so there is no
committed version). If it does not exist, the sync stops with an error and DigRepo is not changed.

### 7.5 The dependency check (step 4)

#### `dep_check` (line 111)

**111: `def dep_check(lib, sharedir, roots=(), only=None):`**

Defines `dep_check`, the dependency check of step 4.

**112: `  """Return manifest lines for what staged schematics need but the stage lacks.`**

Its description: returns what the staged schematics need but the stage does not hold.

**113: `  A ref resolves like xschem does: file-relative when it starts with '../' or './' (from the`**

A component path ("ref") is looked up as xschem looks it up: a path starting `../` or `./` is relative to the schematic's own folder;

**114: `  referring schematic's folder), else against xschem_library, xschem_library/devices, the extra`**

any other path is tried in xschem's own library, then its `devices` folder,

**115: `  roots (xschem_roots: stage-relative xschem_library_path roots) and the dest folder itself.`**

then the extra library folders of `xschem_roots` in `sync.yaml`, then the destination folder itself.

**116: `  only: check these schematics of lib, not all."""`**

With `only`, just the schematics named are checked: for a source with marks, the included ones. The quotes end the description.

**117: `  libpath = [Path(sharedir) / 'xschem_library', Path(sharedir) / 'xschem_library' / 'devices', *roots, lib]`**

The folders to search, in that order. sharedir is where xschem is installed (`/usr/local/share/xschem`).

**118: `  need = {}`**

The result: missing ref -> the set of schematics that use it.

**119: `  names = {f.name for f in lib.rglob('*') if f.is_file()}`**

The names of all staged files, used to see whether a symbol's schematic is staged.

#### `dep_check.found` (line 120)

**120: `  def found(ref, sch):`**

A function inside `dep_check`: where a ref is found, or None.

**121: `    if ref.startswith('../') or ref.startswith('./'):`**

A relative ref

**122: `      return (sch.parent / ref).resolve()`**

is taken from the schematic's folder.

**123: `    return next(((d / ref) for d in libpath if (d / ref).is_file()), None)`**

Any other ref: the first library folder that holds the file, or None if none does.

**124: `  for sch in sorted(lib.rglob('*.sch') if only is None else [lib / r for r in only]):`**

For every staged schematic, or only those named in `only`,

**125: `    for ref in REF.findall(sch.read_text(errors='replace')):`**

and every component it places:

**126: `      p = found(ref, sch)`**

where the component's symbol is;

**127: `      parts = Path(ref).parts`**

the ref's parts (folder names and file name);

**128: `      user = str(sch.relative_to(lib))`**

the schematic, as a path inside the destination, to report who needs it.

**129: `      if p is None:`**

If the symbol is found nowhere,

**130: `        need.setdefault(ref, set()).add(user)`**

record it as missing, with this schematic as a user,

**131: `        continue`**

and go to the next component.

**132: `      if lib in p.parents and p.suffix == '.sym':`**

If the symbol is one of the staged files (not xschem's own),

**133: `        m = SCH_ATTR.search(p.read_text(errors='replace'))`**

look for a `schematic=` setting in it.

**134: `        cand = Path(m.group(1)).name if m else Path(ref).with_suffix('.sch').name`**

The schematic behind the symbol: the one named by `schematic=`, or else the symbol's name with `.sch`.

**135: `        if cand not in names and len(parts) > 1:`**

If that schematic is not staged (and the ref has a folder),

**136: `          need.setdefault(f'{parts[0]}/sch/{cand}', set()).add(user)`**

record `FOLDER/sch/NAME.sch` as missing. It may not exist at all (a primitive); `report_missing` sorts that out.

**137: `  return need`**

Returns what is missing; empty when nothing is.

#### `report_missing` (line 140)

**140: `def report_missing(repo, lib, need, spec, roots=()):`**

Defines `report_missing`, called by `sync` when `dep_check` found something missing.

**141: `  """Follow the missing items through the source (every level) and print them as manifest lines.`**

Its description: it follows the missing items into the source, through every level, and prints them as lines to paste into the
manifest.

**142: `  Return True if anything is missing; a schematic the source lacks too (a primitive or Verilog-only`**

It returns True if anything is truly missing. A missing schematic that the source does not have either is not counted: its symbol
is a primitive or has only a Verilog model,

**143: `  symbol, e.g. spice/sym/NMOS.sym) is not."""`**

such as `spice/sym/NMOS.sym`, which has no schematic anywhere.

**144: `  tracked = set(l for l in git(repo, 'ls-files').splitlines() if l)`**

The source's tracked files.

**145: `  cells, unknown, seen = {}, {}, set()`**

cells: folder -> cell names to add to the manifest. unknown: symbols the source does not have at all. seen: refs already handled.

**146: `  while need:`**

As long as something is missing:

**147: `    add = []`**

the files to stage in this round.

**148: `    for ref, users in need.items():`**

For each missing ref and the schematics that use it:

**149: `      if ref in seen:`**

already handled in an earlier round:

**150: `        continue`**

skip it.

**151: `      seen.add(ref)`**

Mark it handled.

**152: `      folder, cell = cell_of(ref)`**

Its library folder and cell name.

**153: `      if ref not in tracked:`**

If the source does not have the file:

**154: `        if ref.endswith('.sym'):`**

a missing symbol is a real error, to be fixed in the source,

**155: `          unknown.setdefault(ref, set()).update(users)`**

so it is recorded with its users;

**156: `        continue  # a missing .sch: the symbol is a primitive or Verilog-only, nothing to copy`**

a missing schematic means a primitive, as the comment says: nothing to copy.

**157: `      hits = [r for r in tracked if r.startswith(folder + '/') and cell_of(r)[1] == cell]`**

The source has it: every file of that cell.

**158: `      cells.setdefault(folder, set()).add(cell)`**

Record the cell for the printout,

**159: `      add += hits`**

and stage its files.

**160: `    if not add:`**

Nothing new to stage:

**161: `      break`**

stop.

**162: `    stage(repo, add, lib)`**

Copy the new cells into the stage,

**163: `    need = {k: v for k, v in dep_check(lib, CFG['xschem_sharedir'], roots).items() if k not in seen}`**

and check again: the new cells may need further cells. Refs already handled are left out.

**164: `  if not cells and not unknown:`**

Nothing at all was missing:

**165: `    return False`**

report no problem.

**166: `  print(CFG['missing_head'])`**

Prints the heading "Missing: ... Add to the manifest:".

**167: `  for folder in sorted(cells):`**

For each folder with missing cells,

**168: `    tag = '' if folder in (spec.get('cells') or {}) else '   # folder not in the manifest yet'`**

note when the folder is not yet under `cells:` in the manifest,

**169: `    print(f'    {folder}: [{", ".join(sorted(cells[folder]))}]{tag}')`**

and print a line in the manifest's own form, `folder: [A, B]`.

**170: `  if unknown:`**

If symbols are missing from the source itself,

**171: `    print('  Not in the source repo at all (fix at the source):')`**

print a second heading,

**172: `    for ref, users in sorted(unknown.items()):`**

and for each such symbol

**173: `      print(f'    {ref}    # used by {len(users)}, e.g. {sorted(users)[0]}')`**

how many schematics use it, and one of them.

**174: `  return True`**

Report that something is missing; `sync` then refuses.

### 7.6 Reading the source's last commit, and the exceptions

#### `head_files` (line 177)

**177: `def head_files(repo):`**

Defines `head_files`.

**178: `  """Paths tracked in the source's HEAD commit (what git archive HEAD copies)."""`**

Its description: the files of the last commit, which is what `git archive HEAD` copies. (`select` uses `git ls-files`, which also
lists files added but not committed; the closure must see only committed files.)

**179: `  return [l for l in git(repo, 'ls-tree', '-r', '--name-only', 'HEAD').splitlines() if l]`**

`git ls-tree -r --name-only HEAD` lists every file of that commit, one per line.

#### `cat_files` (line 182)

**182: `def cat_files(repo, rels):`**

Defines `cat_files`.

**183: `  """{rel: text} of the HEAD blobs named, read in one git cat-file --batch call."""`**

Its description: the text of many files of the last commit, read with one git command. A blob is git's word for a file's content.
Starting git once per file would be much slower: the real closure reads hundreds of schematics.

**184: `  if not rels:`**

No files asked for:

**185: `    return {}`**

nothing to read.

**186: `  rels = list(rels)`**

A list, so that the order below is fixed.

**187: `  ask = ''.join(f'HEAD:{r}\n' for r in rels).encode()`**

The request: one line `HEAD:path` per file, as bytes.

**188: `  data = subprocess.run(['git', '-C', str(repo), 'cat-file', '--batch'], input=ask, capture_output=True, check=True).stdout`**

`git cat-file --batch` reads such lines and answers each with a header line `SHA blob SIZE`, the content, and a newline (or
`PATH missing`).

**189: `  out, pos = {}, 0`**

out: the result; pos: where the next answer starts in data.

**190: `  for r in rels:`**

The answers come in the order asked:

**191: `    eol = data.index(b'\n', pos)`**

the end of the header line,

**192: `    head = data[pos:eol].split()`**

the header's words,

**193: `    pos = eol + 1`**

and the content starts after it.

**194: `    if len(head) == 3:`**

Three words: the file exists (a missing one gives two).

**195: `      size = int(head[2])`**

Its size in bytes,

**196: `      out[r] = data[pos:pos + size].decode(errors='replace')`**

its text; bytes that are not valid text become a replacement mark instead of stopping the program.

**197: `      pos += size + 1`**

Skip the content and its closing newline.

**198: `  return out`**

Returns path -> text.

#### `extra_files` (line 201)

**201: `def extra_files(tracked, entries, excl=()):`**

Defines `extra_files`, which turns the exceptions list into files.

**202: `  """Expand the extras entries (a tracked file, or a folder = every tracked file under it, minus`**

Its description: an entry is one tracked file, or a folder, meaning every tracked file under it

**203: `  the exclude patterns) -> (files, entries that match nothing)."""`**

less the exclude patterns. It returns the files, and the entries that match nothing (errors).

**204: `  files, missing = set(), []`**

The two results.

**205: `  tset = set(tracked)`**

The tracked files as a set, for fast lookup.

**206: `  for e in entries or []:`**

For each entry (none if the source has no exceptions):

**207: `    p = str(e['path']).rstrip('/')`**

its path, without a final `/`.

**208: `    if p in tset:`**

A tracked file:

**209: `      files.add(p)`**

add it,

**210: `      continue`**

and go to the next entry.

**211: `    under = {r for r in tracked if r.startswith(p + '/') and not excluded(r, excl)}`**

Otherwise take it as a folder: every tracked file under it, less the excluded ones.

**212: `    if under:`**

If there are any,

**213: `      files |= under`**

add them;

**214: `    else:`**

otherwise

**215: `      missing.append(p)`**

the entry matches nothing.

**216: `  return files, missing`**

Returns both.

### 7.7 The closure (step 3)

#### `cell_index` (line 219)

**219: `def cell_index(tracked, spec):`**

Defines `cell_index`.

**220: `  """(folder, cell) -> its tracked files, for the folders the closure may draw from: every top`**

Its description: a table from each cell to its files, for the folders the closure may take cells from: all of them except the
folders copied whole,

**221: ``  folder of the source except the whole `dirs:` folders (those are copied whole anyway)."""``**

since those are copied in full anyway (in std28_lib until 2026-12-23: diglib28, cstmdig28, spice, custom_devs).

**222: `  excl = spec.get('exclude', [])`**

The exclude patterns.

**223: `  whole = set(spec.get('dirs', []))`**

The folders copied whole.

**224: `  idx = {}`**

The table.

**225: `  for r in tracked:`**

For each tracked file:

**226: `    p = Path(r)`**

as a Path,

**227: `    if len(p.parts) > 1 and p.parts[0] not in whole and not excluded(r, excl):`**

if it is inside a folder, that folder is not copied whole, and no pattern excludes it,

**228: `      idx.setdefault(cell_of(r), []).append(r)`**

add it to its cell's list.

**229: `  return idx`**

Returns the table.

#### `closure` (line 232)

**232: `def closure(repo, spec, seeds, sharedir):`**

Defines `closure`, the heart of step 3 (section 3).

**233: `  """Cells of the source needed by the seeds, followed through every level.`**

Its description: the cells of the source that the seeds need, followed through every level.

**234: `  seeds: [(ref, user)], refs written in staged or root schematics (library-path refs such as`**

A seed is a pair: a component path as written in a schematic, and who wrote it (for the report).

**235: `  km_lib/sym/X.sym). A ref resolves as xschem does: xschem's own libraries first, then this source.`**

A ref belongs to xschem itself if xschem's libraries have it; otherwise it is looked up in this source.

**236: `  A symbol's schematic= attribute names a further cell. Returns {(folder, cell): first user}."""`**

A symbol can name its schematic with `schematic=`, which may be another cell. The result: (folder, cell) -> who needed it first.

**237: `  tracked = head_files(repo)`**

The files of the source's last commit,

**238: `  tset = set(tracked)`**

as a set,

**239: `  idx = cell_index(tracked, spec)`**

and the table of cells it may take.

**240: `  shared = [Path(sharedir) / 'xschem_library', Path(sharedir) / 'xschem_library' / 'devices']`**

xschem's own two library folders.

**241: `  found, work = {}, list(seeds)`**

found: the result. work: the refs to look at in this round, starting with the seeds.

**242: `  while work:`**

Round after round, as long as there are refs to look at (one round per level of the hierarchy):

**243: `    syms, schs, nxt = [], [], []`**

syms: symbols met in this round; schs: schematics of newly found cells; nxt: refs for the next round.

**244: `    for ref, user in work:`**

For each ref:

**245: `      if ref.startswith('../') or ref.startswith('./') or ref not in tset:`**

a relative ref, or one this source does not have, is not this source's business

**246: `        continue`**

(it is skipped).

**247: `      if any((d / ref).is_file() for d in shared):`**

A ref xschem itself has (such as `devices/ipin.sym`) is xschem's,

**248: `        continue`**

and is skipped too.

**249: `      key = cell_of(ref)`**

Its cell.

**250: `      if key in idx and key not in found:`**

A cell the closure may take, met for the first time:

**251: `        found[key] = user`**

record it, with who needed it,

**252: `        schs += [r for r in idx[key] if r.endswith('.sch')]`**

and read its schematics in this round.

**253: `      if ref.endswith('.sym'):`**

A symbol (even of a whole folder):

**254: `        syms.append((ref, user))`**

read it too, for its `schematic=`.

**255: `    text = cat_files(repo, set(schs) | {r for r, _ in syms})`**

Read all of this round's files with one git command.

**256: `    for r in schs:`**

For each new schematic,

**257: `      for ref in REF.findall(text.get(r, '')):`**

each component it places

**258: `        if ref.startswith('../') or ref.startswith('./'):`**

(a relative one

**259: `          ref = posixpath.normpath(posixpath.join(posixpath.dirname(r), ref))`**

is first written from the source's top, by joining it to the schematic's folder)

**260: `        nxt.append((ref, r))`**

is looked at in the next round, with this schematic as its user.

**261: `    for r, user in syms:`**

For each symbol,

**262: `      m = SCH_ATTR.search(text.get(r, ''))`**

look for `schematic=`;

**263: `      if m and m.group(1) in tset and cell_of(m.group(1)) not in found:`**

if it names a file of the source whose cell is not found yet,

**264: `        nxt.append((m.group(1), user))`**

look at that file in the next round.

**265: `    work = nxt`**

The next round.

**266: `  return found`**

Returns the cells found.

#### `staged_refs` (line 269)

**269: `def staged_refs(st, dests):`**

Defines `staged_refs`.

**270: `  """[(ref, user)] of every component ref in the staged schematics of the given dest folders."""`**

Its description: every component placed in the staged schematics of the given destination folders, as seeds for the closure.

**271: `  out = []`**

The result.

**272: `  for d in dests:`**

For each destination folder,

**273: `    for sch in sorted((st / d).rglob('*.sch')):`**

each staged schematic in it,

**274: `      user = str(sch.relative_to(st))`**

named from the staging folder (for example `std28_lib/km_tb_lib/sch/TST_LDI_RSNTR4.sch`),

**275: `      out += [(ref, user) for ref in REF.findall(sch.read_text(errors='replace'))]`**

and each component it places.

**276: `  return out`**

Returns the list.

### 7.8 The lock file and --check

#### `sha256` (line 279)

**279: `def sha256(path):`**

Defines `sha256`.

**280: `  """SHA-256 of a file's bytes, or None if there is no such file."""`**

Its description. SHA-256 is a 64-hex-digit fingerprint of a file: any change to the file changes it.

**281: `  if not path.is_file():`**

No such file:

**282: `    return None`**

None.

**283: `  return hashlib.sha256(path.read_bytes()).hexdigest()`**

Otherwise the fingerprint, in hexadecimal.

#### `load_yaml` (line 286)

**286: `def load_yaml(path):`**

Defines `load_yaml`.

**287: `  """The YAML file's content, or {} if it is missing or empty."""`**

Its description.

**288: `  if not path.is_file():`**

No such file:

**289: `    return {}`**

an empty dictionary.

**290: `  return yaml.safe_load(path.read_text()) or {}`**

Otherwise its content; an empty file reads as None, which becomes an empty dictionary.

#### `write_lock` (line 293)

**293: `def write_lock(shas, cells):`**

Defines `write_lock`.

**294: `  """Write sync/selection.lock.yaml: per source its SHA and (sources with roots) the closure's cells."""`**

Its description: the lock file holds, per source, the commit copied and, for a source with roots, the cells of its closure.

**295: `  sources = {}`**

The per-source part.

**296: `  for n, s in shas.items():`**

For each source and its commit:

**297: `    sources[n] = {'sha': s}`**

its commit,

**298: `    if n in cells:`**

and, if it has a closure,

**299: `      sources[n]['cells'] = {f: sorted(c) for f, c in sorted(cells[n].items())}`**

its cells: folder -> sorted names, folders sorted.

**300: `  lock = {'manifest_sha256': sha256(SYNC / 'manifest.yaml'), 'extras_sha256': sha256(SYNC / 'extras.yaml'),`**

The whole file: the fingerprints of the manifest and of the exceptions list (so that `--check` sees an edit of either),

**301: `          'updates_sha256': sha256(UPDATES), 'sources': sources}`**

and of the marks file (None if there is none), and the per-source part.

**302: `  before = load_yaml(LOCK)`**

The lock file as the last sync left it.

**303: `  names = yaml.safe_load((SYNC / 'manifest.yaml').read_text())`**

The manifest, for the names of all sources and their order.

**304: `  skipped = {n: s for n, s in (before.get('sources') or {}).items() if n in names and n not in shas}`**

The sources that are in the manifest and were recorded before, but were left out of this sync.

**305: `  if skipped:  # --only: what is recorded of the other sources stays, so --check still sees what they lack`**

If there are any,

**306: `    lock['sources'] = {n: {**skipped, **sources}[n] for n in names if n in {**skipped, **sources}}`**

their old entries are kept, in the order of the manifest,

**307: `    lock.update({k: before.get(k) for k in ('manifest_sha256', 'extras_sha256')})`**

and so are the old checksums of the manifest and of the exceptions list: a change in those may concern a source that was left out, and `--check` must still report it.

**308: `  text = yaml.safe_dump(lock, sort_keys=False, width=110, default_flow_style=None)`**

As YAML text, keys in the order given, lines up to 110 characters; `default_flow_style=None` writes each list of names on one
line, `km_lib: [A, B, ...]`.

**309: `  LOCK.write_text(CFG['lock_header'] + text)`**

Written with the header from `sync.yaml`, which says the file is generated.

#### `lock_cells` (line 312)

**312: `def lock_cells(lock, name):`**

Defines `lock_cells`.

**313: `  """{(folder, cell)} the lock file records for one source."""`**

Its description.

**314: `  entry = (lock.get('sources') or {}).get(name) or {}`**

The source's part of the lock file, or empty.

**315: `  return {(f, c) for f, cs in (entry.get('cells') or {}).items() for c in cs}`**

Its cells as (folder, cell) pairs.

#### `check` (line 318)

**318: `def check(sources, manifest, extras):`**

Defines `check`, the `--check` command (section 1.3).

**319: `  """--check: is a sync needed? Exit 0 = up to date, 1 = needed. Reads git and the lock file only."""`**

Its description: exit code 0 means no sync is needed, 1 means one is. It reads only git and the lock file.

**320: `  lock = load_yaml(LOCK)`**

The lock file.

**321: `  if not lock:`**

None yet:

**322: `    print(CFG['check_no_lock'])`**

say so,

**323: `    return 1`**

a sync is needed.

**324: `  stale = []`**

The reasons a sync is needed.

**325: `  for f in ('manifest', 'extras'):`**

For the manifest and the exceptions list:

**326: `    if lock.get(f'{f}_sha256') != sha256(SYNC / f'{f}.yaml'):`**

if the file's fingerprint differs from the one recorded,

**327: `      stale.append(setTmplt(CFG['check_edited'], {'file': f'sync/{f}.yaml'}))`**

it was edited since the last sync.

**328: `  P = digpaths.table(ROOT)`**

The DigRepo folders by name.

**329: `  for name, spec in manifest.items():`**

For each source:

**330: `    repo = Path(sources[name])`**

its folder,

**331: `    old = ((lock.get('sources') or {}).get(name) or {}).get('sha')`**

the commit last copied,

**332: `    head = git(repo, 'rev-parse', 'HEAD').strip()`**

its last commit now.

**333: `    if spec.get('marks'):`**

A source that follows marks:

**334: `      if old != head or lock.get('updates_sha256') != sha256(UPDATES):`**

if neither the source's commit nor the marks changed since the last sync, there is nothing to look at. Otherwise

**335: `        todo = marks_plan(name, repo, spec, P[spec['dest']].relative_to(ROOT))`**

work out what a sync would do (about half a second).

**336: `        if todo['add'] or todo['change'] or todo['remove']:`**

If it would change anything,

**337: `          stale.append(setTmplt(CFG['check_marks'], {'name': name, **{k: len(todo[k]) for k in ('add', 'change', 'remove')}}))`**

report how many files it would add, change and remove.

**338: `      continue`**

The rest of the loop is for sources that follow rules.

**339: `    if old == head:`**

The same:

**340: `      continue`**

nothing changed in this source.

**341: `    if not old:`**

A source the lock file does not know:

**342: `      stale.append(setTmplt(CFG['check_new_source'], {'name': name}))`**

needs a sync.

**343: `      continue`**

Next source.

**344: `    changed = [l for l in git(repo, 'diff', '--name-only', old, head).splitlines() if l]`**

The files changed between the two commits (`git diff --name-only`), deleted files included.

**345: `    tracked = head_files(repo)`**

The files of the last commit.

**346: `    sel = set(select(repo, spec)[0])`**

What DigRepo takes from it: the manifest's rules,

**347: `    sel |= extra_files(tracked, extras.get(name), spec.get('exclude', []))[0]`**

the exceptions,

**348: `    keys = lock_cells(lock, name) | {(f, c) for f, cs in (spec.get('roots') or {}).items() for c in cs}`**

the cells of the last closure and the roots,

**349: `    sel |= {r for k, rs in cell_index(tracked, spec).items() if k in keys for r in rs}`**

with all their files,

**350: `    dest_rel = P[spec['dest']].relative_to(ROOT)`**

and every file DigRepo holds now in the source's folder

**351: `    sel |= {str(Path(p).relative_to(dest_rel)) for p in git(ROOT, 'ls-files', str(dest_rel)).splitlines() if p}`**

(this catches a selected file that the source deleted).

**352: `    hits = sorted(c for c in changed if c in sel)`**

The changed files that DigRepo takes. A change in a selected schematic that places a new cell is among them, so a new
dependency is never missed.

**353: `    if hits:`**

If there are any,

**354: `      stale.append(setTmplt(CFG['check_changed'], {'name': name, 'n': len(hits), 'old': old[:10],`**

record how many, the two commits, and the first file,

**355: `                                                  'head': head[:10], 'first': hits[0]}))`**

(the rest of the values).

**356: `  if stale:`**

Any reason found:

**357: `    print('\n'.join(stale))`**

print them,

**358: `    return 1`**

and say a sync is needed.

**359: `  print(CFG['check_up_to_date'])`**

No reason: print "up to date",

**360: `  return 0`**

and return 0.

### 7.9 The exceptions list commands

#### `marks_plan` (line 363)

**363: `def marks_plan(name, repo, spec, dest_rel):`**

Defines `marks_plan`, used by the sync, by `--check` and by `tests/test_round_trip.py`.

**364: `  """What the marks of sync/updates.yml mean for one source at its last commit (marks.plan)."""`**

Its description.

**365: `  choice = marks.choice_at_head(name, repo, ROOT, str(dest_rel), CFG['xschem_sharedir'], stage, SYNC)`**

Read the source's last commit, build the graph of its cells, and apply the marks to it.

**366: `  return marks.plan(choice, ROOT, str(dest_rel), spec.get('exclude', []))`**

Compare the result with DigRepo's copy: the files to add, change and remove, and the reasons to refuse. Files that match the manifest's `exclude` patterns are never copied.

#### `stage_marks` (line 369)

**369: `def stage_marks(name, repo, spec, st, dest_rel, extra):`**

Defines `stage_marks`: step 2 for a source with marks.

**370: `  """Step 2 for a source with marks: st holds DigRepo's own copy already; take the excluded files out of it`**

Unlike a source with rules, the staged copy starts from DigRepo's own copy, because files without a mark must stay as they are.

**371: `  and put the new and changed files of the included cells (and the extras) in.`**

Only the files the marks speak of are touched.

**372: `  Returns (files now staged, marks.plan's result)."""`**

It returns every file staged for this source, and the plan.

**373: `  todo = marks_plan(name, repo, spec, dest_rel)`**

What the marks ask for.

**374: `  for r in todo['remove']:`**

Each file of an excluded cell

**375: `    if r not in extra:`**

that is not on the exceptions list

**376: `      (st / dest_rel / r).unlink()  # inside this run's own staging folder`**

is taken out of the staging folder. DigRepo's own file is moved aside later, by `apply_plan`.

**377: `  stage(repo, sorted({*todo['add'], *todo['change'], *extra}), st / dest_rel, extra)`**

The new and changed files of the included cells, and the exceptions, are copied from the source's last commit.

**378: `  for key, values in todo['problems']:`**

Each reason to refuse

**379: `    print(f'{name}: ' + setTmplt(CFG[key], values))`**

is printed; its text is in `sync.yaml`. `stage_rules` then refuses the sync.

**380: `  counts = {k: len(todo[k]) for k in ('add', 'change', 'remove', 'left')}`**

The numbers of files for the report:

**381: `  cells = sum(len(c) for c in todo['cells'].values())`**

and the number of included cells.

**382: `  print(setTmplt(CFG['marks_line'], {'name': name, 'cells': cells, **counts}))`**

One line, for example `std28_lib marks: 0 cells included; 0 files to add, ...`.

**383: `  staged = {str(p.relative_to(st / dest_rel)) for p in (st / dest_rel).rglob('*') if p.is_file()}`**

Every file now in the staged copy, named from its top folder.

**384: `  return staged, todo`**

Both results.

#### `marks_dep_check` (line 387)

**387: `def marks_dep_check(name, lib, todo, roots):`**

Defines `marks_dep_check`: step 4 for a source with marks.

**388: `  """Step 4 for a source with marks: every symbol an included schematic uses is staged. Schematics without a`**

An included schematic must be complete in DigRepo.

**389: `  mark are only counted. Returns True if something is missing."""`**

A schematic without a mark may lack a symbol: nobody asked for it to be kept up to date.

**390: `  included = [r for r in (*todo['add'], *todo['change'], *todo['same']) if r.endswith('.sch')]`**

The schematics of the included cells.

**391: `  need = dep_check(lib, CFG['xschem_sharedir'], roots, included)`**

What they use that the staged copy lacks.

**392: `  bad = {ref: users for ref, users in need.items() if ref.endswith('.sym')}   # no .sch: a primitive`**

A missing schematic is no fault here: a primitive such as NMOS has only a symbol, and the graph has already followed the others.

**393: `  for ref, users in sorted(bad.items()):`**

Each missing symbol

**394: `    print(setTmplt(CFG['marks_missing'], {'name': name, 'sch': sorted(users)[0], 'ref': ref}))`**

is printed with a schematic that uses it. This happens when a cell is marked Partial and DigRepo does not have it.

**395: `  others = [r for r in todo['left'] if r.endswith('.sch')]`**

The schematics without a mark.

**396: `  lacking = {u for ref, users in dep_check(lib, CFG['xschem_sharedir'], roots, others).items()`**

Those of them that use a symbol the copy lacks,

**397: `             if ref.endswith('.sym') for u in users}`**

each counted once.

**398: `  if lacking:`**

If there are any,

**399: `    print(setTmplt(CFG['marks_leftover'], {'name': name, 'n': len(lacking)}))`**

a note says how many.

**400: `  return bool(bad)`**

True refuses the sync.

#### `move_aside` (line 403)

**403: `def move_aside(manifest, name, paths):`**

Defines `move_aside`, the `--move-aside` command.

**404: `  """--move-aside: take files or folders out of the copy of a source with marks, and commit only that. A file`**

It commits only the files named, nothing else that may be changed in DigRepo.

**405: `  that was moved by hand already is taken as moved."""`**

So it also completes a move made by hand.

**406: `  spec = manifest.get(name) or {}`**

The source's manifest entry.

**407: `  if not spec.get('marks'):`**

A source that follows rules

**408: `    print(setTmplt(CFG['aside_not_marks'], {'name': name}))`**

would get the files back at the next sync, so this is refused:

**409: `    return 1`**

nothing is moved.

**410: `  P = digpaths.table(ROOT)`**

The folder names of `paths.yaml`.

**411: `  dest_rel = P[spec['dest']].relative_to(ROOT)`**

The source's folder in DigRepo, for example `std28_lib`.

**412: `  aside = P['work'] / 'removed' / time.strftime('%Y-%m-%d_%H%M%S')`**

Where the files go: `work/removed/` and the date and time.

**413: `  where = [str(dest_rel / p.rstrip('/')) for p in paths]`**

The paths as seen from DigRepo's top folder, for example `std28_lib/km_lib`.

**414: `  n = 0`**

The number of files, counted

**415: `  for path in where:`**

over all paths, before anything is moved.

**416: `    tracked = [r for r in git(ROOT, 'ls-files', path).splitlines() if r]`**

The files git knows under this path.

**417: `    if not tracked or Path(path) == dest_rel:`**

If there are none, or the path is the whole copy,

**418: `      print(setTmplt(CFG['aside_nothing'], {'name': name, 'path': path}))`**

say so

**419: `      return 1`**

and stop.

**420: `    n += len(tracked)`**

Otherwise add them to the count.

**421: `  for path in where:`**

Now the move: for every path

**422: `    for r in git(ROOT, 'ls-files', path).splitlines():`**

and every file git knows under it

**423: `      if (ROOT / r).is_file():`**

that has not been moved by hand already,

**424: `        (aside / r).parent.mkdir(parents=True, exist_ok=True)`**

make its folder in `work/removed/...`

**425: `        shutil.move(ROOT / r, aside / r)`**

and move it there. Nothing is deleted.

**426: `  values = {'name': name, 'paths': ', '.join(paths), 'n': n, 'aside': rel(P['work'] / 'removed')}`**

The values for the commit message:

**427: `  msg = setTmplt(CFG['aside_msg'], values)`**

its text is `aside_msg` in `sync.yaml`. It starts with `sync:`, as DigRepo's commit check requires of commits that change a copy.

**428: `  subprocess.run(['git', '-C', str(ROOT), 'commit', '-q', '-m', msg, '--', *where], check=True)`**

Commit the removal of these paths, and only that.

**429: `  print(msg)`**

Show the message

**430: `  return 0`**

and end without an error.

#### `edit_extras` (line 433)

**433: `def edit_extras(sources, name, paths, note, remove=False):`**

Defines `edit_extras`, the `--add-extra` and `--remove-extra` commands.

**434: `  """--add-extra / --remove-extra: change sync/extras.yaml (each path checked against the source)."""`**

Its description: each path added is first checked against the source.

**435: `  extras = load_yaml(SYNC / 'extras.yaml')`**

The exceptions list as it is now.

**436: `  entries = list(extras.get(name) or [])`**

This source's entries (a copy, to change).

**437: `  have = {str(e['path']).rstrip('/') for e in entries}`**

Their paths.

**438: `  bad = False`**

Set when a path cannot be added or removed.

**439: `  if remove:`**

Removing:

**440: `    gone = {p.rstrip('/') for p in paths}`**

the paths to remove;

**441: `    for p in sorted(gone - have):`**

those not in the list

**442: `      print(setTmplt(CFG['extras_not_listed'], {'name': name, 'path': p}))`**

are reported,

**443: `      bad = True`**

as an error;

**444: `    entries = [e for e in entries if str(e['path']).rstrip('/') not in gone]`**

the others are dropped from the entries.

**445: `  else:`**

Adding:

**446: `    if name not in sources:`**

a source not in the sources file

**447: `      print(setTmplt(CFG['extras_no_source'], {'name': name}))`**

is reported,

**448: `      return 1`**

and nothing is written.

**449: `    tracked = head_files(Path(sources[name]))`**

The files of the source's last commit.

**450: `    for p in paths:`**

For each path to add:

**451: `      p = p.rstrip('/')`**

without a final `/`;

**452: `      if p in have:`**

already listed:

**453: `        print(setTmplt(CFG['extras_already'], {'name': name, 'path': p}))`**

say so,

**454: `        continue`**

and skip it.

**455: `      files, missing = extra_files(tracked, [{'path': p}])`**

What the path would copy.

**456: `      if missing:`**

Nothing (not a tracked file or folder):

**457: `        print(setTmplt(CFG['extras_untracked'], {'name': name, 'path': p}))`**

report it,

**458: `        bad = True`**

as an error,

**459: `        continue`**

and skip it.

**460: `      entries.append({'path': p, 'added': time.strftime('%Y-%m-%d'), 'note': note or ''})`**

Otherwise add an entry with today's date and the note.

**461: `      print(setTmplt(CFG['extras_added'], {'name': name, 'path': p, 'n': len(files)}))`**

Report it, with the number of files it copies.

**462: `  if entries:`**

If the source has entries left,

**463: `    extras[name] = entries`**

store them;

**464: `  else:`**

otherwise

**465: `    extras.pop(name, None)`**

remove the source from the list.

**466: `  body = yaml.safe_dump(extras, sort_keys=False) if extras else ''`**

The list as YAML (nothing if empty),

**467: `  (SYNC / 'extras.yaml').write_text(CFG['extras_header'] + body)`**

written with its explanatory header from `sync.yaml`.

**468: `  return 1 if bad else 0`**

Exit code 1 if any path was wrong.

### 7.10 The steps of a sync

#### `run_tests` (line 471)

**471: `def run_tests(tree):`**

Defines `run_tests`, step 5.

**472: `  """Run DigRepo's unit tests (tests/) inside the staged tree: (passed, last line of their report)."""`**

Its description: runs DigRepo's unit tests on the staged copy; returns whether they passed, and the last line of their report.

**473: `  tests = tree / 'tests'`**

The staged copy's test folder.

**474: `  if not tests.is_dir():`**

None (as in the example):

**475: `    return True, 'no tests/ folder'`**

counts as passed.

**476: `  r = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', str(tests), '-t', str(tree)],`**

Runs `python -m unittest discover` on it, from the staged copy's top, so the tests see the staged files, not DigRepo's.

**477: `                     capture_output=True, text=True, cwd=tree)`**

(Output kept, as text; run in the staged copy.)

**478: `  return r.returncode == 0, (r.stdout + r.stderr).strip().splitlines()[-1:]`**

Passed if the exit code is 0; the report's last line, such as `OK (skipped=2)`.

#### `stage_rules` (line 481)

**481: `def stage_rules(sources, manifest, extras, st, P):`**

Defines `stage_rules`, step 2 (section 1, table).

**482: `  """Step 2: stage each source's rule-based selection plus its extras into the staging folder st.`**

Its description: copies each source's rule-based selection and its exceptions into the staging folder st.

**483: `  Returns (shas, plan, ex_keys, todos, bad): plan = [(source, dest folder, set of staged paths)],`**

It returns the source commits, the plan (per source: its name, its destination folder, the set of files staged), the cells of the exceptions,

**484: `  todos = {source with marks: marks.plan's result}."""`**

the plans of the sources with marks, and whether there was an error.

**485: `  shas, plan, ex_keys, todos, bad = {}, [], {}, {}, False`**

The five results, empty.

**486: `  for name, spec in manifest.items():`**

For each source, in the manifest's order:

**487: `    repo = Path(sources[name])`**

its folder on this machine.

**488: `    if git(repo, 'status', '--porcelain', '--untracked-files=no').strip():`**

If it has uncommitted changes,

**489: `      print(f'note: {name} has uncommitted changes; only its HEAD is copied')`**

say that only its last commit is copied (a note, not an error).

**490: `    shas[name] = git(repo, 'rev-parse', 'HEAD').strip()`**

Its last commit.

**491: `    rels, missing = select(repo, spec)`**

The manifest's rules,

**492: `    ex, ex_missing = extra_files(head_files(repo), extras.get(name), spec.get('exclude', []))`**

and its exceptions.

**493: `    if missing:`**

A file listed under `files:` that the source does not track:

**494: `      print(f'{name}: manifest files not tracked in the source: {missing}')`**

report it,

**495: `      bad = True`**

an error.

**496: `    if ex_missing:`**

An exception that matches nothing:

**497: `      print(setTmplt(CFG['extras_missing'], {'name': name, 'paths': ex_missing}))`**

report it,

**498: `      bad = True`**

an error.

**499: `    rels = sorted(set(rels) | ex)`**

Rules and exceptions together.

**500: `    ex_keys[name] = {cell_of(r) for r in ex if '/' in r}`**

The cells of the exceptions: listing one counts as approving it, so `grow` never holds them.

**501: `    dest_rel = P[spec['dest']].relative_to(ROOT)`**

The destination folder inside DigRepo, for example `std28_lib`.

**502: `    if spec.get('marks'):`**

A source that follows marks:

**503: `      staged, todos[name] = stage_marks(name, repo, spec, st, dest_rel, ex)`**

change only what the marks ask for (`stage_marks`),

**504: `      bad = bad or bool(todos[name]['problems'])`**

note whether there is a reason to refuse,

**505: `      plan.append((name, dest_rel, staged))`**

add it to the plan,

**506: `      continue`**

and go on to the next source.

**507: `    if (st / dest_rel).exists():`**

The staging folder starts as a copy of DigRepo; its old copy of this source

**508: `      shutil.rmtree(st / dest_rel)  # inside this run's own staging folder`**

is removed first. This removes only files inside this run's own staging folder, as the comment says.

**509: `    stage(repo, rels, st / dest_rel, ex)`**

Copy the selection from the source's last commit.

**510: `    print(f'{name} @ {shas[name][:10]}: {len(rels)} files staged -> {dest_rel}/')`**

Report it: `lib @ 8959a7b72d: 3 files staged -> std28_lib/` in the example.

**511: `    plan.append((name, dest_rel, set(rels)))`**

Add the source to the plan.

**512: `  return shas, plan, ex_keys, todos, bad`**

Returns the five results.

#### `grow` (line 515)

**515: `def grow(sources, manifest, plan, ex_keys, todos, st, accept_new):`**

Defines `grow`, step 3 (section 3).

**516: `  """Step 3: for each source with roots, stage every cell the roots, the extras and the staged`**

Its description: for each source with roots, stages every cell that the roots, the exceptions and the staged schematics need.

**517: `  schematics need (the closure). Cells not in the lock file yet are held unless accept_new.`**

Cells the lock file does not list are held unless `--accept-new` was given.

**518: `  Changes plan in place; returns (cells, held, news, lefts, bad)."""`**

It adds the closure's files to the plan, and returns the cells, whether anything is held, the lists of new cells and of cells no
longer needed (for the commit message), and whether there was an error.

**519: `  lock = load_yaml(LOCK)`**

The lock file of the last sync.

**520: `  cells, held, news, lefts, bad = {}, False, [], [], False`**

The five results, empty.

**521: `  for i, (name, dest_rel, rels) in enumerate(plan):`**

For each source in the plan, with its place i in the plan:

**522: `    spec = manifest[name]`**

its manifest entry.

**523: `    if name in todos:`**

For a source with marks the cells are known already (`marks.plan`):

**524: `      cells[name], new = todos[name]['cells'], todos[name]['new']`**

those included, for the lock file, and those of which DigRepo has no file yet.

**525: `      news += new`**

The new ones and

**526: `      lefts += todos[name]['gone']`**

the excluded ones whose files are removed go into the commit message.

**527: `      if new and not accept_new:`**

New cells become public only with `--accept-new`.

**528: `        held = True`**

Without it the sync stops before step 6,

**529: `        print(setTmplt(CFG['held_head'], {'name': name, 'n': len(new)}) + ''.join(f'\n    {k}' for k in new))`**

and lists them.

**530: `      continue`**

The closure below is for sources with roots.

**531: `    if 'roots' not in spec:`**

No roots (CarrySave, SimLib, verilogParse):

**532: `      continue`**

nothing to do.

**533: `    repo = Path(sources[name])`**

Its folder.

**534: `    idx = cell_index(head_files(repo), spec)`**

The table of cells the closure may take.

**535: `    seeds = []`**

The seeds: first the roots.

**536: `    for folder, names in (spec.get('roots') or {}).items():`**

For each folder of roots

**537: `      for c in names:`**

and each root cell in it:

**538: `        if (folder, c) not in idx:`**

a root the source does not have

**539: `          print(setTmplt(CFG['root_missing'], {'name': name, 'cell': f'{folder}/{c}'}))`**

is reported,

**540: `          bad = True`**

as an error;

**541: `        else:`**

otherwise

**542: `          seeds.append((idx[(folder, c)][0], 'root'))`**

one of its files is a seed: that is enough to find the cell.

**543: `    seeds += [(r, 'staged symbol') for r in sorted(rels) if r.endswith('.sym')]`**

Every staged symbol is a seed too: an exception's symbol makes its own cell found, and any symbol's `schematic=` is followed.

**544: `    seeds += staged_refs(st, [d for _, d, _ in plan])`**

And every component placed in any staged schematic, in every destination folder: this is how the SimLib and verilogParse
copies, and std28_lib's whole folders (until 2026-12-23), pull in the cells they use.

**545: `    found = closure(repo, spec, seeds, CFG['xschem_sharedir'])`**

The closure.

**546: `    before = lock_cells(lock, name)`**

The cells published by the last sync.

**547: `    new = sorted(k for k in found if k not in before and k not in ex_keys[name])  # extras: approved`**

The cells needed now but not published before, less the exceptions' own cells (approved by being listed).

**548: `    left = sorted(before - set(found))`**

The cells published before but no longer needed.

**549: `    news += [f'{f}/{c}' for f, c in new]`**

Both written as `folder/cell`, for the commit message.

**550: `    lefts += [f'{f}/{c}' for f, c in left]`**

(The second list.)

**551: `    if new and not accept_new:`**

New cells, and no `--accept-new`:

**552: `      held = True`**

the sync is held,

**553: `      print(setTmplt(CFG['held_head'], {'name': name, 'n': len(new)}))`**

with a heading,

**554: `      for k in new:`**

and, for each new cell,

**555: `        print(f'    {k[0]}/{k[1]}    # needed by {found[k]}')`**

a line naming who needs it.

**556: `    add = sorted({r for k in found for r in idx[k]} - rels)`**

The files of the cells found that are not staged yet,

**557: `    stage(repo, add, st / dest_rel)`**

are staged,

**558: `    plan[i] = (name, dest_rel, rels | set(add))`**

and added to the plan.

**559: `    cells[name] = {}`**

The cells found, by folder, for the lock file:

**560: `    for f, c in found:`**

each one

**561: `      cells[name].setdefault(f, set()).add(c)`**

under its folder.

**562: `    print(setTmplt(CFG['closure_line'], {'name': name, 'cells': len(found), 'files': len(add),`**

Report the closure: cells found, files added, new cells, cells no longer needed.

**563: `                                         'new': len(new), 'left': len(left)}))`**

(The rest of the values.)

**564: `  return cells, held, news, lefts, bad`**

Returns the five results.

#### `apply_plan` (line 567)

**567: `def apply_plan(plan, st, aside):`**

Defines `apply_plan`, the copying part of step 6.

**568: `  """Step 6: make DigRepo's copied folders equal to the stage. A file no longer selected is moved`**

Its description: makes DigRepo's copied folders the same as the staged ones. A file no longer selected is moved

**569: `  to aside (never deleted). Returns (added, changed, removed) file counts."""`**

to the folder aside, never deleted. It returns the numbers of files added, changed and moved aside.

**570: `  added = changed = removed = 0`**

The three counts.

**571: `  for name, dest_rel, rels in plan:`**

For each source:

**572: `    have = {str(Path(p).relative_to(dest_rel)) for p in git(ROOT, 'ls-files', str(dest_rel)).splitlines() if p}`**

the files DigRepo holds now in its folder.

**573: `    for r in sorted(have - rels):`**

Each one no longer selected:

**574: `      src = ROOT / dest_rel / r`**

where it is,

**575: `      tgt = aside / dest_rel / r`**

where it goes (`work/removed/<stamp>/...`),

**576: `      tgt.parent.mkdir(parents=True, exist_ok=True)`**

make the folder,

**577: `      shutil.move(src, tgt)`**

move it,

**578: `      removed += 1`**

count it,

**579: `      print(f'removed from selection, moved aside: {dest_rel / r} -> {rel(tgt)}')`**

and report it.

**580: `    for r in sorted(rels):`**

Each selected file:

**581: `      s = st / dest_rel / r`**

its staged copy,

**582: `      t = ROOT / dest_rel / r`**

its place in DigRepo.

**583: `      if not t.exists():`**

Not in DigRepo yet:

**584: `        added += 1`**

an addition.

**585: `      elif t.read_bytes() != s.read_bytes():`**

In DigRepo with other bytes:

**586: `        changed += 1`**

a change.

**587: `      else:`**

The same bytes:

**588: `        continue`**

nothing to do.

**589: `      t.parent.mkdir(parents=True, exist_ok=True)`**

Make the folder,

**590: `      shutil.copy2(s, t)`**

and copy the file (with its dates).

**591: `  return added, changed, removed`**

Returns the counts.

#### `sync` (line 594)

**594: `def sync(a, sources, manifest, extras, others=()):`**

Defines `sync`, which does steps 1 to 6.

**595: `  """Steps 1 to 6 of a sync (see the top of this file). Returns the exit code.`**

Its description: it returns the program's exit code.

**596: `  others: the manifest entries left out by --only; their copies are only checked against the new stage."""`**

`others` holds the sources left out by `--only`.

**597: `  P = digpaths.table(ROOT)`**

The DigRepo folders by name.

**598: `  own = str(UPDATES.relative_to(ROOT))  # the marks: committed with the sync that follows them`**

The marks file may be changed: pressing Update in the window does that, and this sync commits it.

**599: `  if [l for l in git(ROOT, 'status', '--porcelain', '--untracked-files=no').splitlines() if l[3:] != own]:`**

Step 1: DigRepo has uncommitted changes to any other tracked file:

**600: `    print('refused: DigRepo has uncommitted changes')`**

refuse,

**601: `    return 1`**

with exit code 1.

**602: `  stamp = a.stamp or time.strftime('%Y-%m-%d_%H%M%S')`**

The run's name: given by `--stamp`, or the date and time, for example `2026-12-18_132241`.

**603: `  st = P['work'] / 'staging' / stamp`**

The staging folder, `work/staging/<stamp>`.

**604: `  stage(ROOT, None, st)  # DigRepo's own HEAD; each source's dest is then replaced below`**

It starts as a copy of DigRepo's own last commit; each source's folder is then replaced by `stage_rules`.

**605: `  roots = [st / r for r in CFG.get('xschem_roots', ())]  # stage-relative xschem_library_path roots`**

The extra xschem library folders of `sync.yaml`, inside the staging folder (in DigRepo: only `std28_lib`).

**606: `  shas, plan, ex_keys, todos, bad = stage_rules(sources, manifest, extras, st, P)`**

Step 2.

**607: `  cells, held, news, lefts, bad_roots = grow(sources, manifest, plan, ex_keys, todos, st, a.accept_new)`**

Step 3.

**608: `  bad = bad or bad_roots`**

An error in either.

**609: `  for name, dest_rel, rels in plan:`**

Step 4, for each source:

**610: `    if name in todos:`**

For a source with marks

**611: `      bad = marks_dep_check(name, st / dest_rel, todos[name], roots) or bad`**

only the included schematics must be complete;

**612: `      continue`**

the check below is for the others.

**613: `    need = dep_check(st / dest_rel, CFG['xschem_sharedir'], roots)`**

what its staged schematics need but the stage lacks;

**614: `    if need and report_missing(Path(sources[name]), st / dest_rel, need, manifest[name], roots):`**

if anything, follow it through the source and print it;

**615: `      bad = True`**

a real gap is an error.

**616: `  for name, spec in dict(others).items():`**

For every source left out by `--only`:

**617: `    lib = st / P[spec['dest']].relative_to(ROOT)`**

its copy in the staging folder, which is DigRepo's present copy.

**618: `    need = dep_check(lib, CFG['xschem_sharedir'], roots) if lib.is_dir() and not spec.get('marks') else {}`**

What its schematics lack now. A SimLib schematic may use a std28_lib cell that this sync removes. A source with marks is not checked, because it was not changed.

**619: `    if need and report_missing(Path(sources[name]), lib, need, spec, roots):`**

If something is really missing,

**620: `      bad = True`**

the sync is refused, as for the sources that are synced.

**621: `  ok, msg = run_tests(st)`**

Step 5.

**622: `  print(f'unit tests: {"pass" if ok else "FAIL"} ({msg})')`**

Report it.

**623: `  if bad or not ok:`**

Any error, or a failed test:

**624: `    print(f'refused: nothing changed in DigRepo (stage kept in {rel(st)})')`**

refuse; the staging folder is kept for inspection,

**625: `    return 1`**

exit code 1.

**626: `  if held:`**

New cells held:

**627: `    print(setTmplt(CFG['held_tail'], {'stage': rel(st)}))`**

say so,

**628: `    return 3`**

exit code 3; nothing changed.

**629: `  if a.dry_run:`**

A dry run

**630: `    print(f'dry run: stage in {rel(st)}')`**

stops here, naming the staging folder,

**631: `    return 0`**

with exit code 0.

**632: `  added, changed, removed = apply_plan(plan, st, P['work'] / 'removed' / stamp)`**

Step 6: copy, moving dropped files to `work/removed/<stamp>`.

**633: `  write_lock(shas, cells)`**

Write the lock file.

**634: `  marks.finish(todos, SYNC)`**

Take the Exclude marks that are done out of `sync/updates.yml`: their files are gone, and a file without a mark is never copied again
(`docs/deps_ui.md`, section 3). `todos` holds the plan of each source with marks.

**635: `  dests = [str(d) for _, d, _ in plan]`**

The destination folders,

**636: `  dests += [own] if UPDATES.is_file() else []`**

The marks go into the same commit as the files they asked for.

**637: `  subprocess.run(['git', '-C', str(ROOT), 'add', '-A', '--', *dests, str(LOCK.relative_to(ROOT))], check=True)`**

which git records, with the lock file (`git add -A` also records the files moved away).

**638: `  if not git(ROOT, 'status', '--porcelain').strip():`**

Nothing differs from DigRepo's last commit:

**639: `    print('nothing to commit: DigRepo already matches the sources')`**

say so,

**640: `    return 0`**

done.

**641: `  if a.no_commit:`**

`--no-commit`:

**642: `    print('applied, not committed (--no-commit)')`**

stop before committing,

**643: `    return 0`**

done.

**644: `  cell_lines = setTmplt(CFG['commit_cells'], {'new': ', '.join(news) or '-', 'left': ', '.join(lefts) or '-'})`**

The commit message's lines about cells newly public and no longer needed (`-` for none),

**645: `  sha_lines = '\n'.join(f'  {n} {s}' for n, s in shas.items())`**

one line per source commit,

**646: `  msg = setTmplt(CFG['commit_msg'], {'sources': ', '.join(shas), 'added': added, 'changed': changed,`**

and the whole message, from the template in `sync.yaml`.

**647: `                                     'removed': removed, 'shas': sha_lines, 'cells': cell_lines})`**

(The rest of the values.)

**648: `  subprocess.run(['git', '-C', str(ROOT), 'commit', '-q', '-m', msg], check=True)`**

Commit.

**649: `  print(f'committed: added {added}, changed {changed}, removed {removed}')`**

Report the counts,

**650: `  return 0`**

exit code 0.

### 7.11 The example

#### `example` (line 653)

**653: `def example(top):`**

Defines `example`, which builds the worked example (section 5).

**654: `  """--example: build the example of sync.yaml in the folder top: a source repo, and a DigRepo made of`**

Its description: in the folder top, it makes a source repository and a small DigRepo from this DigRepo's `sync/`, `digpaths.py`,

**655: `  this DigRepo's sync/, digpaths.py, paths.yaml and .gitignore, synced once already. Then the source`**

`paths.yaml` and `.gitignore`, and syncs once. Then it changes the source and commits,

**656: `  is changed and committed. Returns (the example DigRepo's sync.py as a module, the arguments to show)."""`**

and returns the small DigRepo's copy of this program, loaded as a module, and the arguments of the sync to show.

**657: `  ex = CFG['example']`**

The example's description in `sync.yaml`.

**658: `  os.environ.update(ex['git_env'])  # fixed names and dates: the same commit SHAs on every run`**

Fixed author names and dates for git, so every run makes the same commit SHAs and prints the same text, as the comment says.

**659: `  src = top / 'source'`**

The made-up source,

**660: `  dig = top / 'DigRepo'`**

and the small DigRepo.

**661: `  for path, text in ex['source'].items():`**

Each file of the source

**662: `    (src / path).parent.mkdir(parents=True, exist_ok=True)`**

gets its folder,

**663: `    (src / path).write_text(text)`**

and its text.

**664: `  git(top, 'init', '-q', '-b', 'main', str(src))`**

The source becomes a git repository,

**665: `  git(src, 'add', '-A')`**

with every file,

**666: `  git(src, 'commit', '-q', '-m', 'example source')`**

committed.

**667: `  dig.mkdir()`**

The small DigRepo's folder.

**668: `  for f in ('digpaths.py', 'paths.yaml', '.gitignore'):`**

These three files

**669: `    shutil.copy2(ROOT / f, dig / f)`**

are copied from this DigRepo.

**670: `  skip = shutil.ignore_patterns('tests', '__pycache__', 'extras.yaml', 'selection.lock.yaml', 'manifest.yaml',`**

The files of `sync/` that the example does not take over: the tests, compiled files, and DigRepo's own lists, because the example has its own.

**671: `                                'updates.yml')`**

The marks of the real DigRepo have no place in the example.

**672: `  shutil.copytree(SYNC, dig / 'sync', ignore=skip)`**

`sync.py` and `sync.yaml`.

**673: `  (dig / 'sync/manifest.yaml').write_text(yaml.safe_dump(ex['manifest'], sort_keys=False))`**

The example's manifest,

**674: `  (dig / 'sync/extras.yaml').write_text(CFG['extras_header'] + yaml.safe_dump(ex['extras'], sort_keys=False))`**

and its exceptions list.

**675: `  sources = top / 'sources.yaml'`**

The sources file,

**676: `  sources.write_text(yaml.safe_dump({name: str(src) for name in ex['manifest']}))`**

naming the made-up source's folder.

**677: `  git(top, 'init', '-q', '-b', 'main', str(dig))`**

The small DigRepo becomes a git repository,

**678: `  git(dig, 'add', '-A')`**

with every file,

**679: `  git(dig, 'commit', '-q', '-m', 'example DigRepo')`**

committed.

**680: `  spec = importlib.util.spec_from_file_location('sync_example', dig / 'sync/sync.py')`**

The small DigRepo's `sync.py` is loaded as a module named `sync_example`, so that its own ROOT is the small DigRepo:

**681: `  copy = importlib.util.module_from_spec(spec)`**

the module,

**682: `  spec.loader.exec_module(copy)`**

run once to define its functions.

**683: `  with redirect_stdout(io.StringIO()):  # the first sync is set-up; only the second one is shown`**

Its printing is hidden for the first sync, which is only set-up:

**684: `    copy.main(['--sources', str(sources), '--accept-new', '--stamp', 'first'])`**

it publishes TB, A, B and U.

**685: `  for path, text in ex['change'].items():`**

The change:

**686: `    (src / path).write_text(text)`**

TB now places C instead of A;

**687: `  git(src, 'commit', '-q', '-am', 'example change')`**

committed.

**688: `  return copy, ['--sources', str(sources), '--accept-new', '--stamp', 'example']`**

Returns the module and the arguments of the sync to show.

#### `show` (line 691)

**691: `def show(a):`**

Defines `show`, the `--example` command.

**692: `  """--example: print every step of the example's sync; with --debug, then run it again in the debugger."""`**

Its description.

**693: `  sys.path.insert(0, str(ROOT / 'carrysave' / 'lib'))`**

The step-by-step helper is CarrySave's `lib/step_by_step.py`, found in DigRepo's copy of CarrySave:

**694: `  import step_by_step as sbs`**

it is loaded as sbs.

**695: `  top = Path(tempfile.mkdtemp(prefix='sync_example_'))`**

A new throw-away folder under `/tmp`, such as `/tmp/sync_example_qhdy9dth`.

**696: `  copy, args = example(top)`**

The example, built in it.

**697: `  sbs.show_example(copy.__file__, copy.main, args, CFG, {}, {})`**

Runs the second sync, records the variables of each function as it returns, and prints those listed under `example: steps:` in
`sync.yaml` (section 5.3).

**698: `  if a.debug:`**

With `--debug`:

**699: `    top2 = Path(tempfile.mkdtemp(prefix='sync_example_'))`**

a second throw-away folder,

**700: `    copy2, args2 = example(top2)`**

a fresh example (the first one has already been synced),

**701: `    stops = [s for s in a.stops.split(',') if s]`**

the functions to stop in,

**702: `    head = setTmplt(CFG['texts']['debug_head'], {'top': top2, 'stops': '$stops'})`**

the debugger's heading, naming the folder (`$stops` is kept for the helper to fill),

**703: `    sbs.debug(copy2.__file__, copy2.main, args2, stops, head)`**

and the same sync, run in Python's debugger.

**704: `  return 0`**

Exit code 0.

### 7.12 The program

#### `main` (line 707)

**707: `def main(argv=None):`**

Defines `main`, which reads the command line. argv = None means the real command line; the example passes its own list.

**708: `  if argv is None and len(sys.argv) == 1:`**

Started from the terminal without any argument:

**709: `    import deps_ui`**

load the window. It is loaded only here, so that a sync does not need the window library PySide6.

**710: `    return deps_ui.main()`**

Open it. The program ends when the window is closed.

**711: `  ap = argparse.ArgumentParser()`**

The command-line reader.

**712: `  ap.add_argument('--sources')`**

`--sources FILE`, the sources file.

**713: `  ap.add_argument('--dry-run', action='store_true', help='stage and check only')`**

`--dry-run`: stop after the checks.

**714: `  ap.add_argument('--only', nargs='+', metavar='SOURCE', help='only these sources')`**

`--only SOURCE...`

**715: `  ap.add_argument('--no-commit', action='store_true', help='apply to the tree, do not commit')`**

`--no-commit`: copy but do not commit.

**716: `  ap.add_argument('--accept-new', action='store_true', help='publish cells the closure newly needs')`**

`--accept-new`: publish new cells.

**717: `  ap.add_argument('--check', action='store_true', help='only report whether a sync is needed (exit 0 = no)')`**

`--check`: only say whether a sync is needed.

**718: `  ap.add_argument('--add-extra', nargs='+', metavar='SOURCE PATH', help='add paths to sync/extras.yaml')`**

`--add-extra SOURCE PATH...`: one or more words after it.

**719: `  ap.add_argument('--remove-extra', nargs='+', metavar='SOURCE PATH', help='remove paths from sync/extras.yaml')`**

`--remove-extra SOURCE PATH...`.

**720: `  ap.add_argument('--move-aside', nargs='+', metavar='SOURCE PATH', help='take files or folders out of the copy')`**

`--move-aside SOURCE PATH...`

**721: `  ap.add_argument('--note', default='', help='with --add-extra: why the paths are added')`**

`--note TEXT`, stored with an added exception.

**722: `  ap.add_argument('--stamp', help='name of the staging folder (default: date and time)')`**

`--stamp NAME`, the staging folder's name.

**723: `  ap.add_argument('--example', action='store_true', help='print every step of a small made-up sync')`**

`--example`.

**724: `  ap.add_argument('--debug', action='store_true', help='with --example: then step through it in the debugger')`**

`--debug`, with `--example`.

**725: `  ap.add_argument('--stops', default=','.join(CFG['example']['stops']), help='functions to stop in, comma-separated')`**

`--stops F,G`: by default the four functions under `example: stops:` in `sync.yaml`.

**726: `  a = ap.parse_args(argv)`**

Read the options.

**727: `  if a.example:`**

`--example`:

**728: `    return show(a)`**

show it.

**729: `  if not a.sources:`**

Everything else needs the sources file. If it was not given,

**730: `    a.sources = Path(load_yaml(SYNC / 'deps_ui.yaml')['sources_file']).expanduser()`**

take the file named in `sync/deps_ui.yaml`. `expanduser` replaces `~` by the home folder.

**731: `  sources = yaml.safe_load(Path(a.sources).read_text())`**

Source name -> folder.

**732: `  manifest = yaml.safe_load((SYNC / 'manifest.yaml').read_text())`**

The manifest.

**733: `  others = {}`**

The sources left out: none, unless

**734: `  if a.only:`**

`--only` was given.

**735: `    if set(a.only) - set(manifest):`**

A name that is not in the manifest

**736: `      ap.error(f'--only: not in the manifest: {sorted(set(a.only) - set(manifest))}')`**

is a typing mistake: say so and stop (exit code 2).

**737: `    others = {n: s for n, s in manifest.items() if n not in a.only}`**

Otherwise split the manifest: the sources left out

**738: `    manifest = {n: s for n, s in manifest.items() if n in a.only}`**

and those to sync. Everything after this sees only the second part.

**739: `  extras = load_yaml(SYNC / 'extras.yaml')`**

The exceptions list.

**740: `  if a.add_extra or a.remove_extra:`**

Adding or removing exceptions:

**741: `    args = a.add_extra or a.remove_extra`**

the words given,

**742: `    if len(args) < 2:`**

fewer than a source and one path:

**743: `      print(CFG['extras_usage'])`**

print how to use it,

**744: `      return 1`**

exit code 1;

**745: `    return edit_extras(sources, args[0], args[1:], a.note, remove=bool(a.remove_extra))`**

otherwise change the list.

**746: `  if a.move_aside:`**

`--move-aside`:

**747: `    if len(a.move_aside) < 2:`**

it needs a source and at least one path;

**748: `      print(CFG['aside_usage'])`**

otherwise its usage is printed

**749: `      return 1`**

and nothing is done.

**750: `    return move_aside(manifest, a.move_aside[0], a.move_aside[1:])`**

Move them and commit.

**751: `  if a.check:`**

`--check`:

**752: `    return check(sources, manifest, extras)`**

answer it.

**753: `  return sync(a, sources, manifest, extras, others)`**

Otherwise do a sync.

**756: `if __name__ == '__main__':`**

When the file is run as a program (not loaded as a module, as the example does):

**757: `  sys.exit(main())`**

run `main` and exit with its code.
