# The dependency window (`sync/deps_ui.py`)

A window that shows what the test benches and programs in DigRepo depend on and what has changed since the last update. You choose in it which
test benches of std28_lib DigRepo follows, see what an update would do, and update.
Your choice is kept in one file, `sync/updates.yml`. The source repos are never changed.

Contents: [How to run it](#how-to-run-it) · [1. The idea](#1-the-idea) · [2. The window](#2-the-window) ·
[3. What the marks mean](#3-what-the-marks-mean) · [4. An example](#4-an-example) · [5. Faults](#5-faults) ·
[6. The files](#6-the-files) · [7. From the marks to DigRepo](#7-from-the-marks-to-digrepo) ·
[8. What every subroutine does](#8-what-every-subroutine-does) · [9. The programs](#9-the-programs) · [10. Limits](#10-limits)

## How to run it

    cd /home/Dropbox/IC_Design/DigRepo
    vy sync/sync.py

Without arguments, `sync/sync.py` opens this window. `vy` is the alias for `/home/Dropbox/programming/Python/lib/venv312/bin/python3`. 
Ctrl-Q closes the window. The folders of the source repos come from the file named by `sources_file:` in `sync/deps_ui.yaml`;
`vy sync/deps_ui.py --sources FILE` uses another one. (`vy sync/sync.py` *with* arguments opens no window: it does a sync at once.)

The tests, about one second, no screen needed: `vy sync/tests/test_deps_ui.py`. To step through one of them in Python's debugger:
`vy -m pdb sync/tests/test_deps_ui.py ChoiceTest.test_partial_beneath_include`, then `b sync/dep_graph.py:LINE` with a line of section 8, and `c`.

## 1. The idea

This section is about the test benches of std28_lib. The other repos hold programs; section 9 explains them.

You mark test benches; the program works out the files. A test bench is a schematic that places symbols; each symbol has a schematic that
places further symbols, and so on. Following this from one test bench down gives every cell it needs. (A *cell* is a schematic and
its symbol together, for example `km_lib/sch/CLA8.sch` and `km_lib/sym/CLA8.sym`, written `km_lib/CLA8`.)

The program reads the schematics themselves at every start and again whenever you come back to the window, so the tree is
never out of date, whether or not anything is marked.

## 2. The window

- **Help, top right (F1):** shows `docs/Help.md`, the short guide to using the window. The menu has one line for each `## ` heading of that file.
- **Tree, left:** repo, then the folder with the test benches, then each test bench, then the cells it uses, level by level. Only the first
  branch is open at the first start; later starts show the branches as you left them.
- **Change, the last column:** what is different in DigRepo: the state of the row's own files, then how many files or cells beneath it differ. The
  repo's own row counts files. The states are listed in `docs/Help.md` and at the top of `sync/prog_graph.py`.
- **Check boxes, right:** Include, Exclude, Partial (std28_lib only). At most one is ticked. A *filled* box was ticked on that row; an *outlined* box with a tick
  follows from another mark, and its tooltip says from which.
- **Include shows what DigRepo has:** every test bench that is in DigRepo is ticked, also one that came there without a mark; a new tick brings a
  test bench in at the next Update. The tick can't be taken away by a click on Include: tick Exclude and press Update to remove the test bench.
- **Several rows at once:** select rows with Shift or Ctrl and a click (dragging the mouse selects nothing); a click on a box of a selected row counts for all of them,
  except the repo and folder rows among them. A repo or folder is marked only by a click on its own row, and then that click counts for it alone.
- **Filter line, above the tree:** shows only the test benches whose name contains the text, capitals or not; Ctrl-F goes there. While it is in
  use, a mark on the folder or the repo counts only for the test benches shown. Hidden rows are never marked.
- **Broken TBs, button at the bottom left:** shows only the test benches with a fault (section 5); the status line gives their number. Open one and
  follow the red rows to the fault. Pressed again, everything is shown as before. It works together with the filter line, and a mark on the folder or
  the repo then counts only for the test benches shown. After a repair a test bench leaves the list when you come back to the window.
- **Refresh, beside it (or F5):** reads all files again and finds all dependencies and faults anew; the marks and the open branches stay. The status
  line gives the time, the number of test benches and how many are broken. Saved changes in the repo are also noticed without it, when you come back to
  the window; the button is for a file outside the repo that came or went, and for being sure.
- **In DigRepo without a mark:** the second branch of a repo lists the files DigRepo has now that no mark covers, by folder. They are neither
  updated nor removed, so they go out of date; include or exclude them here, one by one or a whole folder. The number follows every
  click; a row just marked stays, so that a wrong click can be undone, until the branch is closed and opened again or Update is pressed. The filter
  line works here too. Files that are not schematics or symbols (`.yml`, `LICENSE`, ...) are shown in white, with their own mark.
- **Right click:** Update all, Exclude all, Ignore all. They do the same as the boxes, and also take away every different mark beneath the branch.
- **Dry-run:** lists the files an update of DigRepo would add, change and remove. Nothing is written.
- **Update:** shows the same list and asks. After *Update DigRepo* it copies the files, tests the result and commits it (about 5 seconds), and shows
  the report. With *Cancel* nothing happens. Marks not used in an update yet are kept when the window is closed; the status line says so.

## 3. What the marks mean

| Mark | Meaning for an update of DigRepo |
|---|---|
| Include | the branch is compared with the source repo; what is new or changed is copied |
| Exclude | the branch is removed from DigRepo; after the update the tick is gone (below) |
| Partial | the branch is left alone by the automatic update; you update it by hand |
| none | ignored: neither updated nor removed |

A mark belongs to the cell, not to one row. `INV2_1X1` is used by hundreds of cells; wherever it appears it shows the same mark.
So two test benches with different marks can meet in the same cell. The stronger one counts, in this order:

1. the cell's own mark;
2. needed by an included cell;
3. beneath a partial cell;
4. beneath an excluded cell.

Because 2 is stronger than 4, excluding a test bench never takes a cell away from an included one. Two marks that contradict each other
are refused with a dialog: excluding a cell that an included test bench needs, and including a test bench that needs an excluded cell.

Excluding a cell also excludes what it uses, down to the standard cells, unless an included cell needs them. Include the test benches first
and exclude leftovers afterwards; the outlined boxes and the dry run show what goes.

**An Exclude is done once.** Until Update is pressed, both Include and Exclude are ticked. When it has removed the files, both ticks go away, and the mark is taken out of
`sync/updates.yml`: a file without a mark is never copied, so nothing has to keep it out. If DigRepo did not have the cell, the tick goes away too and the
status line says that there was nothing to remove. One case keeps its tick: when another mark would bring the cell back, such as Include on the
folder of an excluded test bench.

A test bench that is in DigRepo but has a fault can't be updated; its Include box has an outlined tick, and its tooltip says so.

## 4. An example

The made-up repo of the tests: `TST_1` uses `A` and `C`; `A` uses `B`; `TST_2` uses `B` and `D`; `C` has a Verilog module in `models.v`.

| Marks | Included | Excluded | Partial |
|---|---|---|---|
| Include `TST_1` | `TST_1`, `A`, `B`, `C`, `models.v` | | |
| also Exclude `TST_2` | the same: `B` stays, `TST_1` needs it | `TST_2`, `D` | |
| instead, Include `TST_1` and Partial `A` | `TST_1`, `C`, `models.v` | | `A`, `B` |

These are the tests `test_include_covers_all_beneath`, `test_exclude_keeps_what_an_included_bench_needs` and
`test_partial_beneath_include` in `sync/tests/test_deps_ui.py`.

## 5. Faults

A test bench can't be included when something beneath it names a file that does not exist, or one that exists on this computer but lies outside
the repo (DigRepo would not have it). It is shown in red, and so is every branch that leads to the fault. Ticking Include
leaves it unticked and opens a dialog with the full name of the missing file, of the file that names it, and of every schematic on the way there.
After the repair, come back to the window: the red is gone and it can be included. An included test bench that gets a fault later
loses its mark, with the same dialog.

In the tree, the row of such a file gives the cell's name, then the file and what is wrong: `S2DIFF_1X2   (diglib/sym/S2DIFF_1X2.sym is outside
std28_lib)`. The repo can have another cell with the same name in another folder (`diglib28/sym/S2DIFF_1X2.sym`); the tooltip names it.

When a whole folder is included, its faulty test benches are left out and listed, each once.

These messages, the dry-run list and the report of an update stay open beside the window until you close them; the window can be used meanwhile. A
new message takes the place of the one with the same title. Only the question of the Update button makes the window wait for an answer.

## 6. The files

| File | What it is |
|---|---|
| `sync/deps_ui.py` | the window |
| `sync/dep_graph.py` | the graph and the meaning of the marks; no window code |
| `sync/prog_graph.py` | what the programs use, and what of it differs from DigRepo's copy; no window code |
| `sync/prog_deps.yaml` | the uses that can't be read from the programs (section 9) |
| `sync/marks.py` | the marks applied to the source's last commit, for `sync/sync.py` |
| `sync/deps_ui.yaml` | settings, colours and all texts; a new repo or folder is added under `repos:` |
| `sync/updates.yml` | the result: per repo, the cells or folders of each mark. `ignore` lists rows without a mark beneath a marked folder |
| `work/deps_ui_state.yml` | open branches, marks not used in an update yet, window size (not in git) |

If `sync/updates.yml` was changed outside the window since the last start, it wins over the marks not used in an update yet.

## 7. From the marks to DigRepo

The Update button does this:

| Step | What happens |
|---|---|
| 1 | the marks are applied to the *last commit* of the source, and the result is compared with DigRepo's copy |
| 2 | the files to add, change and remove are listed, and you are asked; if something must be solved first, the list says what, and it stops here |
| 3 | the marks are written to `sync/updates.yml` |
| 4 | `sync/sync.py --only std28_lib simlib ... --accept-new` runs, with all repos of the tree: it builds the new DigRepo in `work/staging/`, checks and tests it there, then copies the files |
| 5 | the Exclude marks that are done are taken out of `sync/updates.yml`; the files and the marks are committed together in DigRepo; nothing is pushed |

- An update covers every repo of the tree (since 2026-12-24; before, only std28_lib). For the repos with programs it copies what the rules of
  `sync/manifest.yaml` and `sync/extras.yaml` say; the list you are asked about names each file.
- `--accept-new` allows cells DigRepo has never had. You have just seen them in the list.
- Removed files are moved to `work/removed/`, not deleted.
- **Ticking Include looks at the files as they are now; Dry-run and Update use the source's last commit**, so that the lock file can name the
  commit DigRepo came from. If a fault is corrected in the files but not committed yet, the window lists the files to commit and stops.
- Other changes that are not committed in the source are not copied. The list names the files concerned.
- An update is refused when an included cell has a fault, is not committed, needs a file that `sync/manifest.yaml` excludes, or uses a Partial cell that
  DigRepo lacks. It is also refused when DigRepo has uncommitted changes of its own.
- Schematics without a mark that use symbols DigRepo does not have are counted in a note, not refused.
- While an update runs, the window can't be closed and nothing can be marked.

`sync/sync.py` follows the marks for every source whose entry in `sync/manifest.yaml` says `marks: true`; now that is std28_lib.

Without the window: `vy sync/sync.py --dry-run`, then `vy sync/sync.py --accept-new`.

`vy sync/sync.py --move-aside std28_lib km_lib` takes a folder out of the copy: its files go to `work/removed/`, and the removal is
committed. Unlike Exclude it is done once and leaves no mark, so a later Include brings back what is needed.

## 8. What every subroutine does

`sync/deps_ui.py`:

| Line | Subroutine | What it does |
|---:|---|---|
| 49 | `load` | Content of a YAML file, or {}. |
| 54 | `dump` | Data as YAML text. |
| 59 | `selection` | (files sync.py copies of a repo by the rules of the manifest and the extras, files these name that are not there). |
| 68 | `dark_palette` | Dark window, so that the bright colours of the tree have a high contrast. |
| 81 | `Boxes` | Draws the check boxes. Filled: marked here. Outline with a tick: follows from another mark. |
| 88 | `Boxes.sizeHint` | A little more height than the text needs, so that the rows are not cramped. |
| 94 | `Boxes.paint` | One check box; the state is asked from Choice each time, so every place of a cell shows the same. |
| 123 | `Boxes.helpEvent` | Tooltip of a check box: why the row has a mark that was not set on it. |
| 129 | `Tree` | A click on a check box marks; it doesn't change which rows are selected. |
| 136 | `Tree.mousePressEvent` | A left click in a box column goes to Window.click. |
| 146 | `Tree.mouseMoveEvent` | Moving the mouse with a button down selects nothing: only Shift or Ctrl with a click selects several rows. |
| 151 | `Tree.mouseDoubleClickEvent` | Opens or closes a branch, except in a box column. |
| 202 | `Window._build` | Tree, colour legend, Help menu, four buttons and status line. |
| 292 | `Window.add` | One row. key None: a row without check boxes. |
| 304 | `Window.fill` | The top of the tree; a branch's children are made when it is opened. |
| 317 | `Window.fill_children` | The rows beneath one branch, made the first time it is opened. |
| 328 | `Window.fill_programs` | fill_children for the repos with programs: programs, tests, files nothing leads to, and what each file uses. |
| 350 | `Window.group` | The files in a branch that is not a file itself: to update, tests, not used (all, or those of one folder). |
| 358 | `Window.add_group` | The row of such a branch; none if it is empty. |
| 366 | `Window.add_node` | One file, folder or Swift module; REPO stays that of the branch, the row says when the file is in another repo. |
| 390 | `Window.fill_cells` | fill_children for a repo with marks. |
| 432 | `Window.fault_texts` | (row, tooltip) of a file that is not in the repo: the cell's name as in the other rows, then the file and what is wrong with it. The tooltip also names the repo's cells with the same name, which are other files. |
| 444 | `Window.on_expanded` | A branch was opened. |
| 450 | `Window.on_collapsed` | A branch was closed. The one without marks is made anew at the next opening. |
| 458 | `Window.read_copies` | The files DigRepo has now of one repo. Returns True if they changed. |
| 467 | `Window.in_digrepo` | True if the row is a test bench of which DigRepo has a file now. |
| 472 | `Window.include_copies` | Mark Include every test bench DigRepo has that has no mark, so that the ticks in Include show what DigRepo has. One with a fault can't be included; box() shows it. |
| 480 | `Window.show_unmarked_count` | The number of files without a mark, in the row of that branch. |
| 493 | `Window.find_changes` | Compare DigRepo's copy of the repos with marks with their sources; the programs do it in their scan(). |
| 498 | `Window.states` | (the STATES of the row's own file or cell, Counter of those beneath it) |
| 518 | `Window.counted` | 2 changed, 1 new |
| 522 | `Window.show_changes` | Fill in the column Change of the rows beneath a branch, or of all rows. |
| 546 | `Window.matches` | True if a name contains the text of the filter line (capitals or not). |
| 550 | `Window.filtering` | True if the filter line or the button 'Broken TBs' hides test benches. |
| 554 | `Window.shown` | True if the filter line and the button 'Broken TBs' let this test bench be seen. |
| 559 | `Window.on_broken` | The button 'Broken TBs': only the broken test benches, or everything again as it was before. |
| 575 | `Window.on_filter` | What the filter shows has changed: open the test benches and show those that match. |
| 589 | `Window.apply_filter` | Hide the test benches and the files without a mark whose name doesn't match, and folders left empty. With 'Broken TBs' on, also the test benches without a fault and the whole branch without marks. |
| 609 | `Window.filter_programs` | apply_filter for a repo with programs: a program, test or unused file is shown if its name matches. |
| 619 | `Window.members` | The cells a mark on this row is given to: the row itself, but the cells in a folder without marks, and while a filter is in use only the test benches shown instead of their folder or repo. |
| 631 | `Window.status_of` | (mark, set by hand here?) of a row; a folder without marks has the mark all its cells got. |
| 639 | `Window.box` | (ticked, filled) of a check box. Include stays ticked as long as DigRepo has the test bench: also when it is marked Exclude, until Update has removed it, and when a fault keeps it from being updated (outlined). |
| 647 | `Window.fit_width` | The first and the last column as wide as their widest row, and the window wide enough for all columns. |
| 665 | `Window.rows` | (item, depth) of every row whose branches above are open. |
| 677 | `Window.open_paths` | Open the branches named, each a list of names from the repo down; one that is gone is left out. |
| 692 | `Window.targets` | The selected rows when item is one of them, else item alone: [(repo, cell)], each once. A repo or folder is marked only by a click on its own row, and then alone: a block of selected rows must not mark everything by accident. A row hidden by the filter is never marked. |
| 703 | `Window.is_folder` | True for a row that stands for many cells: a repo, its test bench folder, a folder without marks. |
| 709 | `Window.hidden` | True if the filter hides the row or a branch above it. |
| 717 | `Window.click` | A click on a check box; on a selected row it counts for all selected rows but folders. |
| 724 | `Window.apply` | Give each target the mark (None: no mark). whole: '... all', marks beneath it are taken away first. |
| 774 | `Window.context_menu` | Right click on a branch. |
| 785 | `Window.mark_all` | Update all, Exclude all, Ignore all: the branch and everything beneath it. |
| 791 | `Window.tell` | A dialog with the text; no line is broken, so a full file name can be read and copied. Without action: a message; it stays open beside the window, which can be used meanwhile. A new message takes the place of the one with the same title. action: the text of a button that goes on; the window waits, and True is returned if it was pressed. |
| 821 | `Window.open_beside` | Open a dialog that stays beside the window, in the place of the one with the same title. |
| 828 | `Window.help_menu` | The Help menu: the whole of docs/Help.md (F1), then one line for each of its sections. |
| 840 | `Window.show_help` | Show docs/Help.md beside the window, at the section with this heading or at the top. |
| 862 | `Window.names` | Short list of cell names: A, B, C and 4 more. |
| 867 | `Window.problem_text` | Everything that stops one cell from being included, with full file names. |
| 884 | `Window.refusal` | Text of the dialog for the cells that can't be included. |
| 892 | `Window.show_status` | The status line: a note, else the number of included test benches and their files. |
| 908 | `Window.due` | For the status line: the repos whose copy in DigRepo is not up to date. |
| 915 | `Window.why` | Why a row has its mark. |
| 931 | `Window._marks` | {key: mark} from a repo's entry in updates.yml ({mark: [keys]}). |
| 935 | `Window.as_file` | The content of updates.yml: per repo, the cells of each mark. |
| 945 | `Window.unwritten` | True if the marks differ from updates.yml. |
| 949 | `Window.opened` | The open branches, each a list of names from the repo down. |
| 960 | `Window.save_state` | What the next start needs: open branches, marks, window size. |
| 968 | `Window.refresh_all` | The Refresh button: read everything again, changed or not, and say when and what was found. |
| 974 | `Window.refresh` | Read the schematics again if they changed; an included cell that got a fault loses its mark. everything: also if none changed, because a file outside the repo may have come or gone. |
| 1002 | `Window.rebuild` | Make the rows anew, with the same branches open. |
| 1012 | `Window.write_marks` | Write updates.yml. |
| 1019 | `Window.plans` | {repo: marks.plan() with the marks of the window}: exactly what sync.py would do, at the source's last commit. |
| 1037 | `Window.corrected` | True if a problem of the source's last commit is gone in the files as they are now: only a commit is missing. |
| 1048 | `Window.program_plans` | {repo: Programs.plan()} for the repos with programs, with the reasons to refuse as in plans(). |
| 1055 | `Window.program_text` | The plans of the repos with programs as text; those with nothing to do share one line. |
| 1075 | `Window.plan_text` | The plans as text: reasons to refuse first, then the files. |
| 1095 | `Window.dry_run` | The Dry-run button. |
| 1100 | `Window.update_digrepo` | The Update button: show what will happen, ask, write the marks and let sync.py do it. |
| 1123 | `Window.sync_command` | The arguments of sync.py: the repos of this window. New cells were shown and accepted just now. |
| 1128 | `Window.run_sync` | Start sync.py; the window stays usable to look at, but its buttons and boxes wait. |
| 1137 | `Window.set_busy` | While DigRepo is being updated nothing can be marked or started. |
| 1144 | `Window.sync_done` | sync.py has ended: show its report. Exit code 0: DigRepo is updated and committed, and the Exclude marks that are done have been taken out of updates.yml (marks.finish); the window does the same. |
| 1161 | `Window.showEvent` | The window appears, with the size of the last time: widen it if the columns need more now. |
| 1166 | `Window.changeEvent` | Coming back to the window, e.g. after a repair in xschem: the tree follows the schematics. |
| 1172 | `Window.closeEvent` | The window is closed, and its messages with it: keep its state. Not while DigRepo is being changed. |
| 1183 | `main` | Reads the sources file, checks that the folders exist and opens the window. |

`sync/dep_graph.py`:

| Line | Subroutine | What it does |
|---:|---|---|
| 36 | `Cell` | One cell: its files, the cells it uses, its kind (bench, circuit, symbol, label, verilog, file), its faults. Kind file: a file of DigRepo's copy that is neither a schematic nor a symbol; its key is its path. |
| 48 | `Cell.name` | The cell's name without its folder. |
| 53 | `git` | Output of a git command in repo, as text. |
| 60 | `natural` | Sort key that puts CLA8 before CLA16. |
| 66 | `key_of` | km_lib/sym/CLA8.sym -> km_lib/CLA8; a file that is not in a sch or sym folder keeps its folder. A file in the other kind's folder (km_lib/sym/X.sch) is a cell of its own, named by its whole path: most such files are leftovers, so it belongs to a branch only where a schematic really uses it. |
| 79 | `library_folders` | The folders of XSCHEM_LIBRARY_PATH in the user's xschemrc: where xschem looks on this machine. |
| 88 | `Graph` | All cells of one source repo. cfg: this repo's entry in deps_ui.yaml. |
| 100 | `Graph._paths` | Every schematic, symbol and top-level Verilog model file, relative to the repo. |
| 111 | `Graph._stamp` | Changes whenever a file is added, removed or saved. |
| 119 | `Graph._resolve` | What xschem finds for a name written in a schematic: a path in this repo, '' (xschem's own file), or None (not in the repo and not part of xschem). Remembered, as the same names come back often. |
| 126 | `Graph._look_up` | _resolve without the memory. |
| 135 | `Graph._outside` | Full path of the file outside the repo that this machine's xschem uses for ref, or ''. |
| 141 | `Graph.scan` | Read all files again if any of them changed, or always. Returns True if the graph was rebuilt. |
| 172 | `Graph._read_cell` | Fill in uses, kind and faults of one cell from the text of its files. |
| 217 | `Graph._find_benches` | The cells of bench_folder that start with bench_prefix and have a schematic, in natural order. |
| 224 | `Graph.add_files` | Make a cell of kind file for each path (files of DigRepo's copy) that no cell has yet. |
| 232 | `Graph.order` | Order of the children of a branch: circuits, plain symbols, labels, Verilog models; then by name. |
| 242 | `Graph.reach` | The cells of start and everything beneath them; a cell in stop is not entered. |
| 253 | `Graph.faults` | [(chain of cells from the test bench down, Fault)] for everything beneath a test bench. |
| 265 | `Graph.full` | Fully qualified name of a file of the repo. |
| 270 | `Choice` | The marks set by hand on one graph, and what they mean for every cell. A mark belongs to a cell, not to one place in the tree: the cell has it wherever it appears. Order, strongest first: the cell's own mark; needed by an included cell; beneath a partial one; beneath an excluded one. So excluding a branch never takes away what an included test bench needs. |
| 282 | `Choice.refresh` | Work out the state of every cell from the marks. |
| 306 | `Choice.status` | (mark or None, set by hand here?) |
| 311 | `Choice.of` | The cells whose state is mark, sorted. |
| 315 | `Choice.needed_by` | The included test benches (or other cells included by hand) that use the cell. |
| 322 | `Choice.problems` | Why a cell can't be included: faults beneath it, and cells beneath it marked exclude by hand. |
| 328 | `Choice.set` | Give a cell or a folder its own mark; None takes its own mark away. |
| 336 | `Choice.clear_beneath` | Take away every mark set by hand beneath a branch ('... all' in the context menu). |
| 349 | `unmarked` | The files of DigRepo's copy that have no mark: {group: {cell: its files in the copy}}, in natural order. The group is the folder the cell is in; '.' is the top folder of the copy. |
| 361 | `git_blobs` | {path: content hash} from git ls-tree or git ls-files; equal hashes mean equal files. |
| 371 | `copy_blobs` | {path in dest: content hash} of DigRepo's copy of one repo; a file moved aside, but not committed yet, is gone. |
| 377 | `compare` | What an update of DigRepo's folder dest would do with this choice. Nothing is changed. Returns lists of paths: add, change, remove, same, manual (partial, differs), left (in DigRepo, no mark), uncommitted (needed, but its latest version is not committed in the source, so not copied), barred (needed, but the manifest's exclude patterns forbid it: never copied). |
| 407 | `changes` | What is different in DigRepo's copy, for the column Change of the window: ({cell: its states}, {cell: Counter of the states beneath it}, Counter of the states of all files). The states are those of sync/prog_graph.py. |

`sync/prog_graph.py`:

| Line | Subroutine | What it does |
|---:|---|---|
| 50 | `named` | The refs in one text of a program: ('name', file name), ('built', program), ('folder', name). A folder counts where it is a whole part of a relative path, or the end of a full one: '/x/Testbenches/NgSpice' does not mean SimLib's Testbenches. |
| 60 | `read_python` | (refs, how it runs) of a Python file. refs: ('import', module, level, names) and those of named(). How it runs: MAIN, it has an `if __name__ == '__main__'` part; LINES, it has other statements that run; '' neither. Documentation strings are left out: they mention programs that the file does not use. |
| 88 | `is_path_line` | True for a line such as sys.path.insert(...), which modules have too. |
| 93 | `read_rust` | The same for Rust: `mod x;` and the modules named in paths such as crate::archsim::R. |
| 101 | `read_julia` | The same for Julia: the files it includes and the modules it uses. One that defines a module is not run by itself. |
| 108 | `read_plain` | The same for a settings file or a shell script: the files named outside its comments. |
| 117 | `balanced` | The text from the bracket at start to the one that closes it. |
| 127 | `swift_targets` | {module: (kind, folder, modules it uses)} from Package.swift; kind: target, executableTarget or testTarget. |
| 144 | `count_below` | {key: Counter of the states of everything beneath it}, from {key: its STATES} and {key: what uses it}. |
| 161 | `Node` | One row of the tree. imports: what it can't run without; names: the files its text names or prog_deps.yaml lists. |
| 170 | `Node.uses` | Everything it uses: code first, then other files, each in natural order. |
| 176 | `Programs` | The graph of all repos that the manifest copies by file and folder. repos: their entries in deps_ui.yaml (name, dest, look_in); sources: {name: folder}; digrepo: DigRepo's folder; select(name, folder): the files the manifest copies, and those it names that the source does not have; extra: the content of sync/prog_deps.yaml. |
| 190 | `Programs.full` | Full name of a file in its source repo. |
| 197 | `Programs.scan` | Read what changed since the last time. Returns True if anything did. |
| 234 | `Programs._read_git` | What git knows of the sources and of DigRepo's copy. Returns a stamp that changes when a file does. |
| 241 | `Programs._read_repo` | _read_git for one repo. |
| 258 | `Programs._time` | (time, size) of a file; None if it is gone. |
| 266 | `Programs._node` | The node of a file, made if there is none yet. |
| 275 | `Programs._swift` | A node for each module of a Swift package. Package.swift names the modules, not which file uses which file. |
| 288 | `Programs._listed` | The uses listed in prog_deps.yaml; a name that ends in / is a folder: all files of it that are copied. |
| 302 | `Programs._find` | The node with a key written as in prog_deps.yaml, or None. |
| 318 | `Programs._read_node` | Fill in what a file uses. |
| 341 | `Programs._beside` | Files that belong to a code file without being named: its settings (same name, other ending), and for a Rust or Julia program the files above it that say how to build it. |
| 354 | `Programs._settings` | The settings files whose text is searched for file names: those beside the programs, not the data. |
| 361 | `Programs._resolve` | The nodes of one reference; none for a package that is not in these repos. |
| 388 | `Programs._first` | [the node of the first of these files that exists] |
| 395 | `Programs._python` | import MODULE, or from MODULE import NAMES: the module's file, and each name that is a file of its own. |
| 409 | `Programs._module` | The file of a Python module: beside the user, in the folders of look_in, then in the other repos the same way. anywhere: else a file of that name in any folder of the user's repo, for programs that add a folder while running. |
| 426 | `Programs._packages` | The __init__.py files Python runs on the way to a module: importing a/b/c.py runs those of a and a/b. |
| 431 | `Programs._named` | The file a text names: the nearest that fits. One in the same folder comes first, then one of the same repo, then one of the others; within a repo a file that is copied, then one in the folders of look_in. None if it stays unclear. |
| 455 | `Programs._users` | users: what uses each node; reached: everything a program or a test uses, itself included. |
| 478 | `Programs.programs` | The programs of a repo: what can be run and no other module imports, and every file with a part `if __name__ == '__main__'` that is not in a folder of modules (libraries: in prog_deps.yaml). |
| 483 | `Programs.tests` | The test programs and test modules of a repo that no other test imports. |
| 490 | `Programs.unused` | {folder: [keys]} of the files in DigRepo, or copied by the next update, that no program or test leads to. |
| 500 | `Programs._sorted` | Keys in natural order, the files in the top folder of the repo first. |
| 504 | `Programs.reach` | Everything the nodes of start use, level by level, themselves included. |
| 516 | `Programs._states` | state: {key: its STATES}; below: {key: Counter of the states of everything beneath it}. |
| 526 | `Programs._state` | The STATES of one file, the most important first. |
| 544 | `Programs.total` | Counter of the states of a repo's own files. |
| 549 | `Programs.inside` | Counter of the states of these files and everything beneath them, each file once. |
| 553 | `Programs.due` | The files of a repo that differ from DigRepo's copy, or are not committed, in natural order. |
| 557 | `Programs.plan` | What an update does with a repo: the same parts as marks.plan(), and missing: used, but not copied. |

`sync/marks.py`:

| Line | Subroutine | What it does |
|---:|---|---|
| 15 | `read_marks` | {cell: mark} of one source from updates.yml in the folder sync_dir; no file: no marks. |
| 22 | `settings` | The source's entry in sync_dir/deps_ui.yaml: its folders, test benches and Verilog model files. |
| 28 | `choice_at_head` | The marks applied to the graph of the source's last commit. stage: sync.py's stage(); sync_dir: the folder with updates.yml and deps_ui.yaml. cfg, given: the settings and marks when they don't come from these files. |
| 46 | `plan` | What the sync does: dep_graph.compare() plus cells the included cells, {folder: [names]}, for the lock file new included cells of which DigRepo has no file yet; gone: cells whose files are removed problems reasons to refuse, as (key of the text in sync.yaml, values) done cells and folders whose Exclude has no more to do after the update (done()) |
| 80 | `done` | The Exclude marks that are not needed once their files are gone from DigRepo: a file without a mark is never copied. An Exclude stays if another mark would bring the cell back: a test bench whose folder or repo is marked, a cell beneath an included or partial one. |
| 92 | `finish` | After an update: take the Exclude marks that are done out of updates.yml. plans: {source: plan()'s result}. |

The document has no line-by-line part: the program is a window around the rules of section 3, without a calculation to follow; `sync/prog_graph.py` is explained in section 9.

## 9. The programs

`sync/manifest.yaml` copies the other six repos by file and folder. The tree shows what their programs use, so that you can see which programs a change
concerns. It does not decide what is copied.

**What a file uses is read from the file itself**, at every start and when a file changed:

| File | What is read |
|---|---|
| Python | `import` lines, also inside functions; the file names, folder names and built programs (`release/ArchSim`) in its texts, but not in its documentation strings; `arch_run.yaml` beside `arch_run.py` |
| Rust | `mod x;`, and paths such as `crate::archsim::R`; `Cargo.toml` and `Cargo.lock` for a program |
| Julia | `include("x.jl")`, `using X`; the file names in its texts; `Project.toml` and `Manifest.toml` for a program |
| Swift | `Package.swift`: which module uses which. A module is a folder of files; the files don't say which other files they use |
| settings files (`.yaml`, `.yml`) and `.sh` | the file names outside comments. Only files beside the programs (`look_in` in `sync/deps_ui.yaml`), not data |

A module is looked for beside the file, then in the folders of `look_in`, then the same way in the other repos, and at last by its name alone in the
whole repo. When a name in a text fits several files, the one in the same folder counts, then one in the same repo. If that does not decide it, it is
left out, and the tooltip of the row lists the name.

**A program** is a file with a part `if __name__ == '__main__'` (Rust: `fn main`; Swift: an executable module), or one that has statements to run
and that nothing imports. In a folder of modules (`lib`) it also counts only if nothing imports it.

**What can't be read** is in `sync/prog_deps.yaml`: `folders` (a folder of data: a program that has its name in a path uses all its files), `uses`
(single uses that no text shows), `generated` (what the programs write), `libraries` (folders of modules), and if needed `programs` (files to show as
programs) and `not_used` (a name in a text that is not a use). Dry-run names entries that fit no file.

**How well it fits,** checked on 2026-12-24: the files that two real runs opened in a clone were recorded with `strace` and compared with the tree
beneath `run_sim_ui.py` and `arch_run.py`. The runs were `TST_CNTR8D` in iVerilog, and `TST_KM_COEFF_GEN6` in iVerilog and in Arch Sim, functional and
with timing, in all four languages. Of the 970 files of these six repos that they opened, 969 were in the tree. The last one, `pyverilog/VERSION`,
is now in `sync/prog_deps.yaml`.

The other way round the tree shows more than one run needs: it has everything a program may use, and all files of a data folder.

## 10. Limits

- A file name that a program puts together while it runs is not seen, unless it is in `sync/prog_deps.yaml`.
- What programs use of std28_lib (`diglib28_vl.v`, `TECH_DIG.inc`) is not shown beneath them.
- Not detected as a fault: a cell without a Verilog model. Some of them still simulate, in SPICE or with a model made by the
  simulation program, so it can't be decided from the schematics.
- `cstm_diglib28_vl.v` (Verilog models) can be listed for a test bench that simulates without it, when a cell deep in the tree has a module there.
