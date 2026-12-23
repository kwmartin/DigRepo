# xschem's own commands: what there is, how to call them from Python, and whether to use them

xschem can be driven by commands: Tcl commands that all start with the word `xschem` (`xschem select instance x3`). They are what its
menus and keys call, so almost everything the editor does can also be done by a program. Before we write an operation on schematics
ourselves (grouping objects, moving them, placing labels), we should know whether xschem already does it. This document lists every
command (227 in XSCHEM V3.4.8RC), says how our Python programs can call them, and gives a verdict for each.

The commands are described in xschem's manual, "Developer info", section "XSCHEM command reference documentation":
http://repo.hu/projects/xschem/xschem_man/developer_info.html. The same page is installed with xschem at
`/usr/local/share/doc/xschem/xschem_man/developer_info.html`; this document is generated from that local copy by `vy tools/xschem_commands_doc.py` (2026-12-20, XSCHEM V3.4.8RC), so it
matches the installed version. Do not edit it by hand: change `tools/xschem_commands_doc.yaml` and run the tool again (also after every
xschem update; `--check` says whether that is needed). The tables in section 5 quote the manual's first sentence of each command.

Contents: [1. In short](#1-in-short) · [2. Calling xschem from Python](#2-calling-xschem-from-python) ·
[3. Helper functions we would need](#3-helper-functions-we-would-need) · [4. Selecting, bounding boxes and moving](#4-selecting-bounding-boxes-and-moving) ·
[5. Every command](#5-every-command) · [6. Decisions for the designer](#6-decisions-for-the-designer) · [7. Words](#7-words)

## 1. In short

| Question | Answer |
|---|---|
| How many commands | 227; verdicts: use 9, check 24, live 16, maybe 55, no 123 |
| Verdicts | **use**: we use it now or should; **check**: use it as an independent check (an oracle) of our own Python code, on samples; **live**: for the designer's open xschem window, to show what an operation will touch (select, highlight, zoom); **maybe**: useful when an operation needs it; **no**: GUI-only (needs the mouse or a dialog), simulation and waveforms, debugging, internals |
| How to call them | a batch run per job (`xschem -q -x -r --script FILE.tcl FILE.sch`, about 0.04 s), or a session that stays open (xschem on a virtual display, commands over TCP, about 1 ms each); section 2 |
| Selecting a group of objects | **our own Python selection**, with xschem's `select`, `select_inside` and `connected_nets` as a check on samples and to show a selection in the designer's window; section 4 |
| Bounding box of a selection | **our own**, from the parsed symbols, checked against xschem's `instance_bbox` and `get bbox_selected`; section 4 |
| Moving | **our own** for rigid moves (everything connected moves together, as the title move did on 440 schematics); xschem's `move_objects dx dy stretch` when wires must stretch to follow, with the netlist check after it; section 4 |

What the commands are best at for us: the checks we already rely on (`netlist`, `saveas` after `rebuild_connectivity`, `print`), and
independent answers to compare our parser with (`instance_nodemap`, `instances_to_net`, `expandlabel`, `instance_pin_coord`,
`select_dangling_nets`, `check_unique_names`). What they are weak at for us: returning exactly which objects they touched (a selection
of wires comes back only as net names), and anything that needs the mouse.

## 2. Calling xschem from Python

All ways were tried on 2026-12-20 on a scratch copy of `km_lib/sch/CMPLX_REG2.sch`, from std28_lib
(`/home/martin/.xschem/verilogParse/lib/std28_lib`, whose `xschemrc` sets xschem's library search path).

| Way | How | Time | Use for |
|---|---|---|---|
| **Batch run** | write the commands to a `.tcl` file ending in `exit`; run `xschem -q -x -r --script FILE.tcl FILE.sch` from std28_lib; results are what the script `puts` to standard output | 0.03-0.04 s per run for CMPLX_REG2 (52 instances), measured 3 times | most jobs: one file, a few commands; what `lib/xsch_rate.py` already does for netlists (`xschem -q -x -n -s -o DIR FILE`) |
| **Session** | start `xvfb-run -a xschem -r --command 'setup_tcp_xschem PORT' FILE.sch` (Xvfb: a display server with no screen, so nothing appears on the designer's desktop); send each command to `127.0.0.1:PORT` over TCP; the reply is the result | start about 1 s; then 0.1-8 ms per command (`select_inside` 0.4 ms, `move_objects` 7.6 ms) | many commands on one file, or trying things step by step |
| **Designer's window** | the designer's running xschem listens on TCP port 2021 (`set xschem_listen_port 2021` in std28_lib's `xschemrc`); same protocol | as the session | only to show something (select, highlight, zoom), and only when the designer asks; never to edit the file the designer has open |
| Standard input | `xschem -x ... --pipe` with commands on standard input | | **does not work**: without a window xschem ignores standard input (tried with and without `--pipe` and `-i`) |

What `-q -x -r` mean: `-q` quit after the script's work is done, `-x` no window (command mode only), `-r` no tclreadline (needed when
standard input and output are not a terminal).

Things learned while trying them:

- **The Custom menu error.** std28_lib's `xschemrc` adds a "Custom" menu; without a window (`-x`) Tcl has no `menu` command and prints
  `invalid command name "menu"`. Harmless; the rest of the start-up runs. Likewise `tk scaling failed` and `can't read "simulate_bg"`
  after `move_objects` and `saveas` without a window.
- **An error stops a batch script.** The first failing command ends the script (`Tcl_AppInit() error: can not execute ...`). Wrap each
  command: `if {[catch {CMD} r]} {puts "ERR $r"} else {puts "OK $r"}`.
- **TCP replies carry no error flag.** xschem's server (`xschem_getdata` in `/usr/local/share/xschem/xschem.tcl`) runs the text it
  receives with `uplevel #0`, replies with the result or with the error message, and closes the connection. `xschem nosuch` replies
  `xschem nosuch: invalid command.`, which looks like any other text; the same `catch` wrapper tells them apart. Text printed with
  `puts` comes first in the reply (`puts hello; expr 7` replies `hello` and `7`).
- **The port option.** `--tcp-port N` did not open a port here (std28_lib's `xschemrc` sets port 2021 afterwards, which the designer's
  xschem already holds: `problems finding a free TCP port`); calling `setup_tcp_xschem PORT` in `--command`, after start-up, works.
- **Names inside braces.** Bus names contain `[` and `]`, which Tcl treats as commands: pass every name in braces, `{XR[19:0]}`. Results
  are Tcl lists; Python's own Tcl interpreter splits them: `tkinter.Tcl().splitlist(reply)`.
- **Broken property strings.** `km_lib/sch/CNTR8G.sch` writes its instances' properties as `{\{name=g2 ...}`; xschem then reads every
  instance name as empty (`instance_list` gave `{}`), so commands that take an instance name cannot find them. Our parser reads them; this
  is a finding about the file, to look at separately.
- **The open port.** The designer's xschem listens on port 2021 on every network interface (`0.0.0.0:2021`), and runs whatever Tcl it
  receives; Tcl can run any program (`exec`). Anyone who can reach this machine on that port can run commands as the designer. xschem's
  `setup_tcp_xschem` cannot limit it to this machine; a firewall rule or turning the port off when it is not needed would. The designer's
  decision (section 6).

## 3. Helper functions we would need

Not written yet: what a small module `lib/xschem_tcl.py` would hold, so that every program calls xschem the same way. Each function
would be documented by the python-docs procedure when it is written.

| Function | What it does |
|---|---|
| `tcl_quote(text)` | puts a name or value in Tcl braces, escaping what must be escaped, so `XR[19:0]` reaches xschem as one word |
| `split_list(reply)` | turns a Tcl list reply into a Python list (`tkinter.Tcl().splitlist`) |
| `batch(sch, commands)` | writes the commands, each wrapped in `catch`, to a scratch `.tcl` file with `exit`; runs xschem from std28_lib on `sch`; returns one `(ok, text)` per command; for `saveas` and `print` the caller names an output file outside std28_lib unless the change is meant |
| `Session(sch)` | starts xschem on a virtual display with a free port (`setup_tcp_xschem 0` lets Tcl choose one); `ask(command)` returns `(ok, text)`; `close()` stops xschem and Xvfb |
| `show(names, port=2021)` | in the designer's window: unselect all, select the given instances, zoom to them; nothing is changed or saved |

A batch run is fast enough (0.04 s) that most programs need only `batch`; a session is for long interactive work.

## 4. Selecting, bounding boxes and moving

The first operations to develop are grouping objects and moving a group, as the title move did (2026-12-19/20: the title, then the whole
drawing, moved by `move_title` in `lib/xsch_rate.py`, each record shifted by `shifted` in `lib/xsch_items.py`, then the netlists
compared). Once a group is selected, many operations need its bounding box: the smallest rectangle around it, to place it, align it, or
keep it clear of others.

### 4.1 What xschem's selection commands do

Tried on CMPLX_REG2 (results as xschem gave them):

| Command | Result |
|---|---|
| `xschem select instance l1` | selects the title (instance `l1`); returns 1 |
| `xschem selected_set` | `{l1}`: the names of the selected instances |
| `xschem get bbox_selected` | `30 40 1615 102`: x1 y1 x2 y2 of the selection, texts included |
| `xschem instance_bbox l1` | `Instance: 30 40 1615 102`, `Symbol: -160 -30 1020 30` (the title symbol spans x-160 .. x+1020, as item 10i of `docs/procedures/xschem_drawing.md` says) |
| `xschem select_inside 0 0 400 400` | selects every object wholly inside the rectangle: the 8 ports and their 8 labels, and their wires; not the title, which only starts inside it |
| `xschem selected_wire` | `{XR[19:0]} {XQ[19:0]} ... {XRO[19:0]}`: the net names of the selected wires, not which wires |
| `xschem get bbox_selected` | `85.25 161.25 323.5 390.875`: the box of those ports, labels and wires, texts included |
| `xschem move_objects 100 50` | moves the selection by (100, 50); the box became `185.25 211.25 423.5 440.875` without a window, `185.251 211.25 423.499 440.258` with one: text sizes are estimated slightly differently with and without a display |
| `xschem connected_nets` | selects the wires and labels attached to the selected instance (manual; options stop at junctions or take only directly attached wires) |
| `xschem search regex 1 cell::name INV` | selects every instance whose symbol name matches (manual) |

### 4.2 Our own selection or xschem's?

| | xschem's `select` and friends | Our own, in Python |
|---|---|---|
| What can be selected | one object by name or index; a rectangle (wholly inside); attribute search; wires attached to an instance | anything we can describe: a block (an instance with its stub wires and labels, as `tools/fix_in_place.py` and the title move use it), the port column, everything on one net, everything right of x, a rectangle wholly or partly inside |
| Telling the caller what was selected | instance names; wires only as net names; other objects only by layer and index through separate commands | the exact records (index in the file), so an operation knows precisely what it changes |
| Doing the operation | inside xschem (`move_objects`, `rotate`, `delete`, then `saveas`) | on the file text, record by record (`shifted`), then the netlist check |
| Speed | a batch run (0.04 s) or a session (about 1 ms per command) | in the program, no process; the file is already parsed |
| Checking and explaining | xschem's behaviour, documented by its manual only | our rules, written in our documents and steppable in the debugger |
| Risk | xschem's rules change with its version; GUI side effects in batch runs (the warnings of section 2) | we must match xschem's meaning where we claim to (what is "inside" uses the symbol's box with texts in xschem) |

**Recommendation: our own selection**, because our operations need to know exactly which records they change, and xschem cannot report
that for wires. Use xschem's commands in two places: (1) as a check, on a sample of schematics, that our selection agrees with xschem's
where both claim the same thing (`select_inside` against our rectangle selection; `connected_nets` against our block); (2) to show a
selection to the designer in the open window (`select` each instance, `zoom_selected`) before an operation is applied.

### 4.3 Bounding boxes

Three different boxes are useful, and should not be mixed up:

| Box | What it covers | Where it comes from |
|---|---|---|
| connection box | wire ends and pin points | what the rating already uses (`points` in `lib/xsch_rate.py`): enough for "every coordinate positive" and the aspect ratio |
| graphic box | the symbols' drawn shapes (boxes, lines, polygons, arcs), rotated and flipped with each instance | the `.sym` files, parsed once per symbol by `lib/xsch_parser.py`; what spacing and collision rules need |
| box with texts | the above plus label and attribute texts | needs the width of each text in its font; xschem estimates it (and gets slightly different numbers without a window, 4.1); SimLib `tools/dsp_schematic.py` `text_w()` measures with the real font (Sans via fc-match) |

**Recommendation: our own** `bbox(records)` giving the graphic box, with texts added through `text_w()` where an operation needs them,
checked once on a sample against xschem's `instance_bbox` (the symbol part) and `get bbox_selected`.

### 4.4 Moving

- A **rigid move** (everything connected to a group moves with it) changes only places: our `shifted`, as for the 440 title moves, with
  the netlist compared before and after. No wire needs to change shape.
- A **move that stretches wires** (the group moves, the wires to the rest of the drawing follow): xschem's `move_objects dx dy stretch`
  does it, and doing it ourselves means re-routing wires. Use xschem for it (a batch run: select, `move_objects dx dy stretch`,
  `saveas`), with the same netlist check.

## 5. Every command

The command, the manual's first sentence, the verdict (section 1) and, where useful, why or what for. Groups in the order of a typical
job: files, hierarchy, selecting, transforming, creating, attributes, queries, checks, highlighting, view, then what we do not need.

### 5.1 Files, windows and tabs (28)

| Command | What it does (from the manual) | Verdict | Why, or what for |
|---|---|---|---|
| `check_loaded n <filename>` | check if schematic / symbol file is already opened and return window path the loaded schematic is in | no |  |
| `clear [force] [symbol\|schematic]` | Clear current schematic window | maybe |  |
| `clear_drawing` | Clears drawing but does not purge symbols | maybe |  |
| `compare_schematics [sch_file]` | Compare currently loaded schematic with another 'sch_file' schematic | check | xschem's own drawing diff, to compare an original with our result |
| `delete_files` | Bring up a file selector the user can use to delete files | no |  |
| `destroy_all [force]` | Close all additional windows/tabs | no |  |
| `edit_file` | Edit xschem file of current schematic if nothing is selected | no |  |
| `exit [exit_code] [closewindow] [force]` | Exit the program, ask for confirm if current file modified | use | end of every batch script |
| `fork_sch what sch_name [flags]` | what: 1 or "store"    : insert current schematic 2 or "copy"     : insert copy of current schematic 3 or "restore"  : lookup schematic indicated ... | no |  |
| `hash_file file [skip_path_lines]` | Do a simple hash of 'file' 'skip_path_lines' is an integer (default: 0) passed to hash_file() | maybe |  |
| `hash_string str` | Do a simple hashing of string 'str' | no |  |
| `list_hierarchy` | List all schematics at or below current hierarchy with modification times | maybe |  |
| `load [-nosymbols\|-gui\|-noundoreset\|-nofullzoom\|-nodraw\|-keep_symbols] f1 f2 ...` | Load a new file 'f'. '-gui': ask to save modified file or warn if opening an already open file or opening a new(not existing) file | use | open a file in a session (`-nosymbols`, `-nodraw` for speed) |
| `load_new_window [-lastclosed \| -lastopened] [f]` | Load schematic in a new tab/window | no |  |
| `merge [f]` | Merge another file | maybe | insert another file: a way to paste a generated block into a schematic |
| `new_process [f]` | Start a new xschem process for a schematic | no |  |
| `new_schematic create\|destroy\|destroy_all\|switch win_path file [draw]` | Open/destroy a new tab or window create: create new empty window or with 'file' loaded if 'file' given | no |  |
| `preview_window create\|draw\|destroy\|close [win_path] [file]` | destroy: will delete preview schematic data and destroy container window close: same as destroy but leave the container window | no |  |
| `reload` | Forced (be careful!) Reload current schematic from disk | maybe |  |
| `save [fast]` | Save schematic if modified | maybe |  |
| `saveas [file] [type]` | save current schematic as 'file' if file is empty ({}) use current schematic name as defalt and prompt user with file selector 'type' is used used ... | use | rewrites the file in xschem's own form; used for the re-save of stale `lab=` (`docs/xsch_items.md` 4.7) |
| `schematic_in_new_window [new_process] [nodraw] [force]` | When a symbol is selected edit corresponding schematic in a new tab/window if not already open | no |  |
| `symbol_in_new_window [new_process]` | When a symbol is selected edit it in a new tab/window if not already open | no |  |
| `swap_tabs` | swap first and second tab in tabs interface (internal command) | no |  |
| `swap_windows` | swap first and second window in window interface (internal command) | no |  |
| `switch [window_path \|schematic_name]` | Switch context to indicated window path or schematic name returns 0 if switch was successfull or 1 in case of errors (no tabs/windows present or ... | no |  |
| `tab_list` | list all windows / tabs with window pathname and associated filename | no |  |
| `windowid topwin_path` | Used by xschem.tcl for configure events (set icon) | no |  |

### 5.2 Hierarchy (12)

| Command | What it does (from the manual) | Verdict | Why, or what for |
|---|---|---|---|
| `change_sch_path n <draw>` | if descended into a vector instance change inst number we are into to 'n', (same rules as 'descend' command) without going up and descending again ... | no |  |
| `copy_hierarchy to from` | Copy hierarchy info from tab/window "from" to tab/window "to" Example: xschem copy_hierarchy .drw .x1.drw | no |  |
| `descend [n] [set_title] [instname]` | Descend into selected component instance | maybe |  |
| `descend_symbol` | Descend into the symbol view of selected component instance | maybe |  |
| `get_cell cell n_dirs` | return result of get_cell function | no |  |
| `get_cell_w_ext cell n_dirs` | return result of get_cell_w_ext function | no |  |
| `get_sch_from_sym inst [symbol]` | get schematic associated with instance 'inst' if inst==-1 and a 'symbol' name is given get sch associated with symbol | maybe |  |
| `get_sym_name inst [ndir] [ext] [abs_path]` | get symbol referenced by instance `inst`, either by the instance `schematic` attribute or by looking in instance symbol reference ... | maybe |  |
| `go_back [what]` | Go up one level (pop) in hierarchy if integer 'what' given pass it to the go_back() function what = 1: ask confirm save if current schematic modified | maybe |  |
| `hier_attr [level] [attr]` | return attribute string of parent instance when we are descended into a lower level | maybe |  |
| `preserve_undo 1\|0` | enable or disable undo caching across hierarchies | no |  |
| `resolved_net [net]` | if 'net' is given  return its topmost full hierarchy name else returns the topmost full hierarchy name of selected net/pin/label | maybe |  |

### 5.3 Selecting (16)

| Command | What it does (from the manual) | Verdict | Why, or what for |
|---|---|---|---|
| `abort_operation` | Resets UI state, unselect all and abort any pending operation | no |  |
| `closest_object` | returns index of closest object to mouse coordinates index = type layer n type = wire \| text \| line \| poly \| rect \| arc \| inst layer is the layer ... | no | needs the mouse |
| `connected_nets [0\|1\|2\|3]` | Select nets/labels  connected to currently selected instance if '1' argument is given, stop at wire junctions if '2' argument is given select only ... | check | selects the wires and labels attached to the selected instance: oracle for our "block = instance + stubs + labels" |
| `rebuild_selection` | Rebuild selection list | no |  |
| `search regex\|exact select tok val [no_match_case] [nodraw]` | Search instances / wires / rects / texts with attribute string containing 'tok' and value 'val' search can be exact ('exact') or as a regular ... | live | select or highlight by attribute (regex): e.g. every instance of one symbol |
| `select instance\|wire\|text id [clear] [fast] [nodraw]` | select rect\|line\|poly\|arc layer id [clear] [fast] Select indicated instance or wire or text, or Select indicated (layer, number) rectangle, line, ... | live | select one object by name or index (section 4) |
| `select_all` | Selects all objects in schematic | maybe |  |
| `select_dangling_nets` | Select all nets/labels that are dangling, ie not attached to any non pin/port/probe components Returns number of selected items (wires,labels) if ... | check | oracle for our loose-end and floating-label checks |
| `select_hilight_net` | Select all highlight objects (wires, labels, pins, instances) | live |  |
| `select_inside x1 y1 x2 y2 [sel]` | Select all objects inside the indicated area if [sel] is set to '0' do an unselect operation | live | select everything wholly inside a rectangle (section 4) |
| `selected_rect` | Return list of {color index} of selected rects | maybe |  |
| `selected_set [what]` | Return a list of selected instance names If what is not given or set to 'inst' return list of selected instance names If what set to 'rect' return ... | live | reads back selected instance names (wires only as net names: section 4) |
| `selected_text` | Return list of selected texts | maybe |  |
| `selected_wire` | Return list of selected nets | live | net names of the selected wires, not their indices |
| `unselect_all [draw]` | Unselect everything | live |  |
| `unselect_attached_floaters` | Unselect objects (not symbol instances) attached to some instance with a non empty name=... attribute | no |  |

### 5.4 Moving, copying, transforming (23)

| Command | What it does (from the manual) | Verdict | Why, or what for |
|---|---|---|---|
| `align` | Align currently selected objects to current snap setting | maybe | snaps the selection to the grid |
| `attach_labels [interactive]` | Attach net labels to selected component(s) instance(s) Optional integer 'interactive' (default: 0) is passed to attach_labels_to_inst() | maybe | puts a label on each pin of the selected instances |
| `break_wires [remove]` | Break wires at selected instance pins if '1' is given as 'remove' parameter broken wires that are all inside selected instances will be deleted | maybe |  |
| `change_elem_order n` | set selected object (instance, wire, line, rect, ...) to position 'n' in its respective array | no |  |
| `copy` | Copy selection to clipboard | no |  |
| `copy_objects [dx dy] [kissing] [stretch]` | if kissing is given add nets to pins that touch other instances or nets if stretch is given stretch connected nets to follow instace pins if dx ... | maybe |  |
| `cut` | Cut selection to clipboard | no |  |
| `delete` | Delete selection | maybe |  |
| `flip [x0 y0]` | Flip selection horizontally around point x0 y0 | maybe |  |
| `flip_in_place` | Flip selection horizontally, each object around its center | maybe |  |
| `flipv [x0 y0]` | Flip selection vertically around point x0 y0 | maybe |  |
| `flipv_in_place` | Flip selection vertically, each object around its center | maybe |  |
| `floaters_from_selected_inst` | flatten to current level selected instance texts | no |  |
| `instance_number inst [n]` | Return the position of instance 'inst' in the instance array If 'n' is given set indicated instance position to 'n' | no |  |
| `make_sch_from_sel` | Create an LCC instance from selection and place it instead of selection also ask if a symbol (.sym) file needs to be created | no | GUI dialog |
| `move_instance inst x y rot flip [nodraw] [noundo]` | resets instance coordinates, and rotaton/flip | maybe | sets one instance's place, rotation and flip |
| `move_objects [dx dy] [kissing] [stretch]` | Start a move operation on selection and let user terminate the operation in the GUI if kissing is given add nets to pins that touch other ... | maybe | with dx dy: moves the selection; `stretch` drags the attached wires along (section 4) |
| `paste [x y]` | Paste clipboard | maybe |  |
| `rotate [x0 y0]` | Rotate selection around point x0 y0 | maybe |  |
| `rotate_in_place` | Rotate selected objects around their 0,0 coordinate point | maybe |  |
| `snap_wire` | Start a GUI start snapped wire placement (click to start a wire to closest pin/net endpoint) | no | GUI |
| `trim_wires` | Remove operlapping wires, join lines, trim wires at intersections | check | joins and trims overlapping wires: compare with our own wire cleanup before trusting either |
| `wire_cut [x y] [noalign]` | start a wire cut operation | maybe |  |

### 5.5 Creating objects (18)

| Command | What it does (from the manual) | Verdict | Why, or what for |
|---|---|---|---|
| `add_symbol_pin [x y name dir [draw]]` | place a symbol pin | maybe |  |
| `add_graph` | Start a GUI placement of a graph object | no |  |
| `add_image` | Ask user to choose a png/jpg file and start a GUI placement of the image | no |  |
| `arc [x y r a b layer prop]` | if arguments are given (center x and y, radius r, start angle a, end angle b, layer number) place specified arc, otherwise start a GUI placement ... | maybe |  |
| `circle` | Start a GUI placement of a circle | no | GUI |
| `image [invert\|white_transp\|black_transp\|transp_white\|transp_black\|write_back\|` | blend_white\|blend_black] Apply required changes to selected images invert: invert colors white_transp: transform white color to transparent ... | no |  |
| `instance sym_name x y rot flip [prop] [n]` | Place a new instance of symbol 'sym_name' at position x,y, rotation and flip  set to 'rot', 'flip' if 'prop' is given it is the new instance ... | maybe | places an instance at x y with rotation, flip and attributes |
| `line [x1 y1 x2 y2] [pos] [propstring] [draw]` | line line gui if 'x1 y1 x2 y2'is given place line on current layer (rectcolor) at indicated coordinates | maybe |  |
| `make_sch` | Make a schematic from selected symbol | maybe |  |
| `make_symbol` | From current schematic (circuit.sch) create a symbol (circuit.sym) using ipin.sym, opin.sym, iopin.sym in schematic to deduce symbol interface pins. | no | replaced by `tools/fix_xsym.py`, which lays the box out by our rules (`docs/procedures/xschem_drawing.md` item 0viii) |
| `net_label [type]` | Place a new net label 'type': 1: place a 'lab_pin.sym' label 0: place a 'lab_wire.sym' label User should complete the placement in the GUI. | no | GUI |
| `place_symbol [sym_name] [prop]` | Start a GUI placement operation of specified 'sym_name' symbol | no | GUI |
| `place_text` | Start a GUI placement of a text object | no | GUI |
| `polygon [gui]` | Start a GUI placement of a polygon if `gui` argument is given start a polygon GUI placement with 1st point set to current mouse coordinates | no | GUI |
| `rect ...` | rect [x1 y1 x2 y2] [pos] [propstring] [draw] if 'x1 y1 x2 y2'is given place recangle on current layer (rectcolor) at indicated coordinates | maybe |  |
| `show_unconnected_pins` | Add a "lab_show.sym" to all instance pins that are not connected to anything | check | marks open pins: oracle for our open-pin list |
| `text x y rot flip text props size draw` | Create a text object x, y, rot, flip specify the position and orientation text is the text string props is the attribute string size sets the size ... | maybe |  |
| `wire [x1 y1 x2 y2] [pos] [prop] [sel]` | wire wire gui Place a new wire if no coordinates are given start a GUI wire placement if `gui` argument is given start a GUI placement of a wire ... | maybe |  |

### 5.6 Attributes and strings (29)

| Command | What it does (from the manual) | Verdict | Why, or what for |
|---|---|---|---|
| `count_items string separator quoting_chars` | Debug command | no | debug |
| `edit_prop` | Edit global schematic/symbol attributes or attributes of currently selected instances | no | GUI |
| `edit_vi_prop` | Edit global schematic/symbol attributes or attributes of currently selected instances using a text editor (defined in tcl 'editor' variable) | no | GUI |
| `embed_rawfile raw_file` | Embed base 64 encoded 'raw_file' into currently selected element as a 'spice_data' attribute. | no |  |
| `escape_chars source [charset]` | escape tcl special characters with backslash if charset is given escape characters in charset | no |  |
| `eval_expr str` | debug function: evaluate arithmetic expression in str | no | debug |
| `expandlabel lab` | Expand vectored labels/instance names: xschem expandlabel {2*A[3:0]} --> A[3],A[2],A[1],A[0],A[3],A[2],A[1],A[0] 8 last field is the number of ... | check | expands a bus name as xschem does (2*A[3:0] gives 8 bits): oracle for our `bits()` in `lib/xsch_items.py` |
| `find_nth string sep quote keep_quote n` | Find n-th field string separated by characters in sep | no |  |
| `getprop instance\|instance_pin\|symbol\|text ref` | getprop instance inst Get the full attribute string of 'inst' getprop instance inst attr Get the value of attribute 'attr' If 'attr has the form ... | maybe |  |
| `get_tok str tok [with_quotes]` | get value of token 'tok' in string 'str' 'with_quotes' (default:0) is an integer passed to get_tok_value() | no |  |
| `get_tok_size` | Get length of last looked up attribute name (not its value) if returned value is 0 it means that last searched attribute did not exist | no |  |
| `list_tokens str with_quotes` | List tokens in string 'str' with_quotes: 0: eat non escaped quotes (") 1: return unescaped quotes as part of the token value if they are present ... | no |  |
| `my_strtok_r str delim quote keep_quote` | test for my_strtok_r() function | no | debug |
| `parse_cmd` | debug command to test parse_cmd_string() splits a command string into argv-like arguments return # of args in *argc argv[*argc] is always set to NULL | no | debug |
| `parselabel str` | Debug command to test vector net syntax parser | check | xschem's bus-name parser |
| `replace_symbol inst new_symbol [fast]` | Replace 'inst' symbol with 'new_symbol' If doing multiple substitutions set 'fast' to {} on first call and 'fast' on next calls for faster operation | maybe | swaps an instance's symbol (the "new cells swap in" rule, `docs/procedures/xschem_drawing.md` item 12i) |
| `reset_inst_prop inst` | Reset instance attribute string taking it from symbol template string | maybe |  |
| `reset_symbol inst symref` | This is a low level command, it merely changes the xctx->inst[...].name field | no | low level |
| `round_to_n_digits i n` | round number 'i' to 'n' digits | no |  |
| `set_different_tok str new_str old_str` | Return string 'str' replacing/adding/removing tokens that are different between 'new_str' and 'old_str' | no |  |
| `setprop [-fast\|-fastundo] instance\|symbol\|text\|rect\|wire ref tok [val]` | setprop [-fast] instance inst [tok] [val] set attribute 'tok' of instance (name or number) 'inst' to value 'val' If 'tok' set to 'allprops' ... | maybe | sets one attribute of an instance, symbol, text, rect or wire |
| `str_replace str rep with [escape] [count]` | replace 'rep' with 'with' in string 'str' if rep not preceeded by an 'escape' character | no |  |
| `subst_tok str tok newval` | Return string 'str' with 'tok' attribute value replaced with 'newval' | no | we parse attributes ourselves (`lib/xsch_parser.py`) |
| `toggle_ignore` | toggle *_ignore=true attribute on selected instances * = {spice,verilog,vhdl,tedax} depending on current netlist mode | maybe |  |
| `touch x1 y1 x2 y2 x0 y0` | returns 1 if line {x1 y1 x2 y2} touches point {x0 y0}, 0 otherwise | check | does a line touch a point: oracle for our wire geometry |
| `translate n str` | Translate string 'str' replacing @xxx tokens with values in instance 'n' attributes Example: xschem translate vref {the voltage is @value} the ... | maybe | expands @attr in a text as xschem shows it |
| `translate3 [-eat_escapes <1\|0>] [-inst <inst_n>] str s1 [s2] [s3] [s4]` | Translate string 'str' replacing @xxx tokens with values in string s1 or if not found in string s2 or if not found in string s3 -eat_escapes ... | no |  |
| `trim_chars str sep` | Remove leading and trailing chars matching any character in 'sep' from str | no |  |
| `view_prop` | View attributes of selected element (read only) if multiple selection show the first element (in xschem  array order) | no | GUI |

### 5.7 Queries: geometry and connectivity (25)

| Command | What it does (from the manual) | Verdict | Why, or what for |
|---|---|---|---|
| `bbox begin\|end` | Start/end bounding box calculation: parameter is either 'begin' or 'end' | no | internal: begin/end of a redraw area, not a query |
| `check_symbols` | List all used symbols in current schematic and warn if some symbol is newer | check |  |
| `get var` | Get C variable/constant 'var' | use | `get bbox_selected` gives the selection's bounding box; `get bbox` the drawing's; also `instances`, `lastsel`, `schname` (section 4) |
| `get_additional_symbols what` | create new symbols for instance based implementation selection | no |  |
| `get_sym_type symname` | get "type" value from global attributes of symbol, looking frst in loaded symbols, then looking in symbol file symbols that are not already loaded ... | maybe |  |
| `globals` | Return various global variables used in the program | no |  |
| `instance_bbox inst` | return instance and symbol bounding boxes 'inst' can be an instance name or number | use | an instance's bounding box and its symbol's, texts included (section 4) |
| `instance_coord [instance]` | Return instance name, symbol name, x placement coord, y placement coord, rotation and flip of selected instances if 'instance' is given (instance ... | check |  |
| `instance_list` | Return a list of 3-items | check |  |
| `instance_net inst pin` | Return the name of the net attached to pin 'pin' of instance 'inst' Example: xschem instance_net x3 MINUS --> REF | check |  |
| `instance_nodemap inst [pin]` | Return the instance name followed by a list of 'pin net' associations example:  xschem instance_nodemap x3 --> x3 PLUS LED OUT LEVEL MINUS REF ... | check | every pin of an instance with its net: oracle for our connectivity |
| `instance_pin_coord inst attr value` | Return the name and coordinates of pin with attribute 'attr' set to 'value' of instance 'inst' 'inst can be an instance name or a number Example: ... | check | a pin's place: oracle for our pin positions |
| `instance_pins inst` | Return list of pins of instance 'inst' 'inst can be an instance name or a number | check |  |
| `instance_pos inst` | Get number (position) of instance name 'inst' | no |  |
| `instances_to_net net` | Return list of instances names and pins attached to net 'net' Example: xschem instances_to_net PANEL --> { {Vsw} {plus} {580} {-560} } { {p2} {p} ... | check | every instance pin on a net |
| `is_generator symbol` | tell if 'symbol' is a generator (symbol(param1,param2,...) | no |  |
| `list_nets` | List all nets with type (in / out / inout / net) | check |  |
| `load_symbol [symbol_file]` | Load specified symbol_file Returns: >= 0: symbol is already loaded or has been loaded <  0: symbol was not loaded | maybe |  |
| `pinlist inst [attr]` | List all pins of instance 'inst' if no 'attr' is given return full attribute string, else return value for attribute 'attr'. Example: xschem ... | check |  |
| `sch_pinlist` | List a 2-item list of all pins  and directions of current schematic Example: xschem sch_pinlist -->  {PLUS} {in} {OUT} {out} {MINUS} {in} {VCC} ... | check |  |
| `set var value` | Set C variable 'var' to 'value' | maybe | `set no_undo 1`, `set no_draw 1` speed up batch edits |
| `symbol_base_name n` | Return the base_name field of a symbol with name or number `n` Normally this is empty | no |  |
| `symbols [n \| 'derived_symbols']` | if 'n' given list symbol with name or number 'n', else list all if 'derived_symbols' is given list also symbols derived from base symbol due to ... | maybe |  |
| `text_string n` | get text string of text object 'n' | no |  |
| `wire_coord n` | return 4 coordinates of wire[n] | check |  |

### 5.8 Connectivity, netlists and checks (8)

| Command | What it does (from the manual) | Verdict | Why, or what for |
|---|---|---|---|
| `check_unique_names [1\|0]` | Check if all instances have a unique refdes (name attribute in xschem), highlight such instances | check | oracle for our unique-names fault |
| `drc_check [i]` | Perform DRC rulecheck of instances | maybe | runs the `drc` attributes of symbols (none in std28_lib) |
| `net_pin_mismatch` | Highlight nets attached to selected symbols with a different name than symbol pin | check |  |
| `netlist [-keep_symbols\|-noalert\|-messages\|-erc \| -nohier] [filename]` | do a netlist of current schematic in currently defined netlist format if 'filename'is given use specified name for the netlist if 'filename' ... | use | the check that an edit kept the circuit (we compare SPICE netlists) |
| `print_spice_element inst` | Print spice raw netlist line for instance (number or name) 'inst' | check |  |
| `rebuild_connectivity` | Rebuild logical connectivity abstraction of schematic | use | before `saveas`, so wire `lab=` is rewritten |
| `record_global_node n node` | call the record_global_node function (list of netlist global nodes) | no | internal |
| `warning_overlapped_symbols [sel]` | Highlight or select (if 'sel' set to 1) perfectly overlapped instances this is usually an error and difficult to grasp visually | check | instances drawn exactly on top of each other: a fault we do not check yet |

### 5.9 Highlighting (13)

| Command | What it does (from the manual) | Verdict | Why, or what for |
|---|---|---|---|
| `copy_hilights` | Copy hilights hash table from previous schematic to new created tab/window | no |  |
| `display_hilights [nets\|instances]` | Print a list of highlighted objects (nets, net labels/pins, instances) if 'instances' is specified list only instance highlights if 'nets' is ... | no |  |
| `draw_hilight_net [1\|0]` | Redraw only hilight colors on nets and instances the parameter specifies if drawing on window or only on back buffer | no |  |
| `hilight [drill]` | Highlight selected element/pins/labels/nets if 'drill' is given propagate net highlights through conducting elements (elements that have the ... | live |  |
| `hilight_instname [-fast] inst` | Highlight instance 'inst' if '-fast' is specified do not redraw 'inst' can be an instance name or number | live | show an instance to the designer |
| `hilight_netname [-fast] net` | Highlight net name 'net' if '-fast' is given do not redraw hilights after operation | live | show a net to the designer |
| `list_hilights [sep \| all \| all_nets \| all_inst]` | Sorted list of non port or non top level current level highlight nets, separated by character 'sep' (default: space) if `all_inst` is given list ... | no |  |
| `only_probes` | dim schematic to better show highlights | live |  |
| `print_hilight_net show` | from highlighted nets/pins/labels: show == 0   ==> create pins from highlight nets show == 1   ==> show list of highlight net in a dialog box show ... | no |  |
| `propagate_hilights [set clear]` | Debug: wrapper to propagate_hilights() function | no | debug |
| `unhilight_all [fast]` | if 'fast' is given do not redraw Clear all highlights | live |  |
| `unhilight` | Unhighlight selected nets/pins | live |  |
| `zoom_hilighted` | Zoom to highlighted objects | live |  |

### 5.10 View and images (27)

| Command | What it does (from the manual) | Verdict | Why, or what for |
|---|---|---|---|
| `build_colors` | Rebuild color palette using values of tcl vars dim_value and dim_bg | no |  |
| `callback win_path event mx my key button aux state` | Invoke the callback event dispatcher with a software event | no | internal |
| `case_insensitive 1\|0` | Set case insensitive symbol lookup | no |  |
| `color_dim value` | Dim colors or brite colors depending on value parameter: -5 <= value <= 5 | no |  |
| `cursor n e` | enable or disable cursors | no |  |
| `enable_layers` | Enable/disable layers depending on tcl array variable enable_layer() | no |  |
| `fill_reset [nodraw]` | After setting tcl array pixdata(n) reset fill patterns on all layers If 'nodraw' is given do not redraw window. | no |  |
| `fill_type n fill_type [nodraw]` | Set fill type for layer 'n', fill_type may be 'solid' or 'stipple' or 'empty' If 'nodraw' is given do not redraw window. | no |  |
| `fullscreen` | Toggle fullscreen modes: fullscreen with menu & status, fullscreen, normal | no |  |
| `grabscreen` | grab root window | no |  |
| `hier_psprint [file]` | Hierarchical postscript / pdf print if 'file' is not given show a fileselector dialog box | no |  |
| `line_width n` | set line width to floating point number 'n' | no |  |
| `origin x y [zoom]` | Move origin to 'x, y', optionally changing zoom level to 'zoom' A dash ('-') given for x or y will keep existing value | no |  |
| `print png\|svg\|ps\|pdf\|ps_full\|pdf_full img_file [img_x img_y] [x1 y1 x2 y2]` | If img_x and img_y are set to 0 (recommended for svg and ps/pdf) they will be calculated by xschem automatically if img_x and img_y are given they ... | use | png/svg/pdf of the drawing or of an area: the renders of `docs/procedures/xschem_drawing.md` item 13i |
| `redraw` | redraw window | no |  |
| `reload_symbols` | Reload all used symbols from disk | maybe |  |
| `remove_symbols` | Internal command: remove all symbol definitions | no | internal |
| `reset_caches` | Reset cached instance and symbol cached flags (inst->flags, sym->flags) | no |  |
| `resetwin create_pixmap clear_pixmap force w h` | internal command: calls resetwin() | no | internal |
| `swap_cursors` | swap cursor A (1)  and cursor B (2) positions. | no |  |
| `toggle_colorscheme` | Toggle dark/light colorscheme | no |  |
| `update_all_sym_bboxes` | Update all symbol bounding boxes | maybe |  |
| `zoom_box [x1 y1 x2 y2] [factor]` | Zoom to specified coordinates, if 'factor' is given reduce view (factor < 1.0) or add border (factor > 1.0) If no coordinates are given start GUI ... | live |  |
| `zoom_full [center\|nodraw\|nolinewidth]` | Set full view | use | before `print` |
| `zoom_in` | Zoom in drawing | no |  |
| `zoom_out` | Zoom out drawing | no |  |
| `zoom_selected` | Zoom to selection | live | show the designer what an operation will move |

### 5.11 Simulation, waveforms and logic simulation (15)

| Command | What it does (from the manual) | Verdict | Why, or what for |
|---|---|---|---|
| `annotate_op [raw_file] [level] [sim_type]` | Annotate operating point data into current schematic | no |  |
| `create_plot_cmd` | Create an xplot file in netlist/simulation directory with the list of highlighted nodes in a format the selected waveform viewer understands ... | no |  |
| `draw_graph [n] [flags]` | Redraw graph rectangle number 'n'. If the optional 'flags' integer is given it will be used as the flags bitmask to use while drawing (can be used ... | no |  |
| `get_fqdevice instname param modelparam` | get the full pathname of "instname" device modelparam: 0: current, 1: modelparam, 2: modelvoltage param: device parameter, like ib, gm, vth set ... | no |  |
| `logic_get_net net_name` | Get logic state of net named 'net_name' Returns 0, 1, 2, 3 for logic levels 0, 1, X, Z or nothing if no net found. | no |  |
| `logic_set_net net_name n [num]` | set 'net_name' to logic level 'n' 'num' times | no |  |
| `logic_set n [num]` | set selected nets, net labels or pins to logic level 'n' 'num' times | no |  |
| `raw what ...` | what = add \| clear \| datasets \| index \| info \| loaded \| list \| new \| points \| rawfile \| del \| read \| set \| rename \| sim_type \| switch \| ... | no |  |
| `raw_clear` | Unload all simulation raw files You can use xschem raw clear as well. | no |  |
| `raw_read [file] [sim] [sweep1 sweep2]` | If a raw file is already loaded delete from memory then load specified file and analysis 'sim' (dc, ac, tran, op, ...) If 'sim' not specified load ... | no |  |
| `raw_read_from_attr [sim]` | If a simulation raw file is already loaded delete from memory else read section 'sim' (tran, dc, ac, op, ...) of base64 encoded data from a ... | no |  |
| `send_to_viewer` | Send selected wires/net labels/pins/voltage source or ammeter currents to current open viewer (gaw or bespice) | no |  |
| `simulate [callback]` | Run a simulation (start simulator configured as default in Tools -> Configure simulators and tools) If 'callback' procedure name is given execute ... | no |  |
| `table_read [table_file]` | If a simulation raw file is lodaded unload from memory | no |  |
| `update_op` | update tcl ngspice::ngspice array data from raw file point 0 | no |  |

### 5.12 Undo, logging, debugging (13)

| Command | What it does (from the manual) | Verdict | Why, or what for |
|---|---|---|---|
| `debug n` | Set xschem in debug mode.'n' is the debug level (0=no debug) | no |  |
| `delete_undo` | debug command: call xctx->delete_undo() | no | debug |
| `help` | Print command help | no |  |
| `log f` | If 'f' is given output stderr messages to file 'f' if 'f' is not given and a file log is open, close log file and resume logging to stderr | maybe | send xschem's messages to a file in a batch run |
| `log_write text` | write given string to log file, so tcl can write messages on the log file | no |  |
| `push_undo [what]` | Push current state on undo stack if `what == 1` is given do a push on slot pointed by cur_undo_ptr without changing cur_undo_ptr | no |  |
| `redo` | Redo last undone action | no |  |
| `save_undo_table what [sch_name] [undo_dirname]` | debug hook to test the save_undo_table() undo hash table wrapper function | no | debug |
| `set_modify [n]` | Force modify status on current schematic integer 'n': 0 : clear modified flag, update title and tab names, upd | no |  |
| `test` | Testmode ... | no |  |
| `undo  [redo [set_modify]]` | Undo last action | maybe | in a session: undo a trial edit |
| `undo_type disk\|memory` | Use disk file ('disk') or RAM ('memory') for undo buffer | no |  |
| `xcb_info` | For debug | no | debug |

## 6. Decisions for the designer

1. **Selection: our own, with xschem as a check and for showing** (section 4.2). Alternative: do operations inside xschem (select, then
   `move_objects` and `saveas`), which needs no selection code but cannot tell us exactly what changed.
2. **Bounding box: our own graphic box, texts by `text_w()` when needed** (section 4.3). Alternative: ask xschem (`instance_bbox`) for
   each symbol once and cache it, which matches xschem exactly but carries its text estimates.
3. **Stretching moves: xschem's `move_objects ... stretch`** (section 4.4), until we have a reason to route wires ourselves.
4. **The helper module `lib/xschem_tcl.py`** (section 3): to be written with the first operation that needs it.
5. **Port 2021 open to the network** (section 2): leave it, limit it with a firewall rule, or turn it off when not needed.

## 7. Words

| Word | Meaning here |
|---|---|
| Tcl | the scripting language xschem is built on; its commands are words separated by spaces, `[...]` runs a command, `{...}` quotes |
| xschem command | a Tcl command starting with `xschem` (`xschem select ...`); section 5 lists all |
| batch run | one xschem process for one job: start, run a script, exit |
| session | one xschem process kept running, receiving commands over TCP |
| TCP port | a numbered network endpoint; xschem's server answers on it |
| Xvfb | a display server with no screen; xschem draws into it, so a session needs no window on the desktop |
| selection | the objects an operation will act on |
| oracle | an independent program whose answers we compare ours with, on samples, to find our mistakes |
| bounding box | the smallest rectangle (x1 y1 x2 y2) containing a set of objects; three kinds in section 4.3 |
| rigid move | every object of the group and everything attached to it moves by the same amount; no wire changes shape |
| stretch | a move in which wires attached to the moved group keep their other end and change shape |
