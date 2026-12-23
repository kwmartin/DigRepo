# README_XSCHEM — xschem Interface Reference

This document records everything learned about interfacing with xschem programmatically,
from Python and from Tcl scripts. It is the primary reference for this project's xschem
integration layer.

---

## xschem Architecture Overview

xschem is a schematic capture tool whose entire GUI and internal logic is exposed through
a Tcl interpreter. Every menu action, keyboard shortcut, and internal operation is
implemented as either a Tcl proc or a C-backed `xschem <subcommand>` command registered
into the Tcl interpreter. This means **anything xschem can do interactively can be
scripted**.

Two files define the Tcl environment:

| File | Role |
|---|---|
| `/usr/local/share/xschem/xschem.tcl` | Full Tcl library: all procs, menu building, simulator integration, graph/raw handling |
| `/usr/local/share/xschem/xschemrc` | System defaults: paths, netlist type, grid, font settings |
| `~/.xschem/xschemrc` | User overrides: `XSCHEM_LIBRARY_PATH`, custom procs, menu additions |

---

## Running xschem Non-Interactively

```bash
# Run a Tcl script headlessly (no X display needed)
xschem --no_x --pipe --rcfile /usr/local/share/xschem/xschemrc --script my_script.tcl

# Execute a single Tcl expression and quit
xschem --no_x --pipe --quit --tcl "puts \$XSCHEM_LIBRARY_PATH"

# Load a schematic, generate a netlist, quit
xschem --no_x --quit --netlist my_cell.sch

# Flags summary:
#   --no_x          headless, no Tk/X11
#   --pipe          keep stdin open (allows interactive stdin scripting)
#   --quit / -q     exit after completing startup actions
#   --script <f>    source a Tcl script after startup
#   --tcl <cmd>     execute Tcl before any other action (after xschemrc)
#   --command <cmd> execute Tcl after completing startup
#   --preinit <cmd> execute Tcl before loading xschemrc
#   --rcfile <f>    use <f> instead of default xschemrc
#   --no_rcload     skip all xschemrc loading
#   --netlist       generate netlist for the given schematic and exit
#   -n              same as --netlist
#   -s / --spice    set netlist type to SPICE before netlisting
#   -w / --verilog  set netlist type to Verilog before netlisting
#   --netlist_path <path>  where to write the netlist
#   --tcp_port <n>  listen on TCP port n for remote Tcl commands
```

### Important: user xschemrc adds Tk menu commands

`~/.xschem/xschemrc` adds custom menu items using Tk `menu` commands. These fail in
`--no_x` mode with "invalid command name menu". Workaround: use
`--rcfile /usr/local/share/xschem/xschemrc` to load only the system rc, then manually
`source ~/.xschem/xschemrc` inside the script with `catch` around the menu-building block,
or restructure the user xschemrc to guard menu calls with `if {[info exists tk_version]}`.

---

## Key Tcl Global Variables (set by xschemrc)

These are plain Tcl variables, readable and writeable from any Tcl script running inside
xschem:

| Variable | Type | Meaning |
|---|---|---|
| `XSCHEM_LIBRARY_PATH` | string | Colon-separated symbol/schematic search path |
| `XSCHEM_SHAREDIR` | string | Installation directory (`/usr/local/share/xschem`) |
| `netlist_dir` | string | Where netlists are written (`~/.xschem/simulations`) |
| `netlist_type` | string | `spice` / `verilog` / `vhdl` |
| `netlist_file` | string | Current netlist output filename |
| `terminal` | string | Terminal emulator used for spawning processes |
| `xschem_listen_port` | int/empty | TCP port for remote Tcl commands (empty = disabled) |
| `bespice_listen_port` | int/empty | TCP port for BESpice waveform viewer connection |
| `gaw_tcp_address` | list | `{host port}` for GAW waveform viewer (`localhost 2020`) |
| `keep_symbols` | bool | If 1, loaded symbols are retained across descend/netlist |
| `hide_symbols` | bool | If 1, show only bounding box of instances |

Reading `XSCHEM_LIBRARY_PATH` from Python (TCP method — see below):
```python
paths = xschem_tcl("puts $XSCHEM_LIBRARY_PATH").split(':')
```

Reading it without a running xschem:
```bash
# Source only the system rc (no Tk), then source user rc, then print the path
timeout 5 xschem --no_x --pipe --rcfile /usr/local/share/xschem/xschemrc <<'EOF'
source ~/.xschem/xschemrc
puts $XSCHEM_LIBRARY_PATH
EOF
```

---

## The `xschem` Tcl Command — Full Subcommand Reference

All commands follow the pattern `xschem <subcommand> [args...]`. These are C-backed
commands registered into the Tcl interpreter; they are NOT Tcl procs.

### State: `get` and `set`

```tcl
xschem get <variable>       ;# read an internal variable
xschem set <variable> value ;# write an internal variable
```

**Gettable variables:**

| Variable | Returns |
|---|---|
| `current_name` | Full path of open schematic (e.g. `/home/martin/.xschem/simulations/TST_INV.sch`) |
| `current_dirname` | Directory portion of `current_name` |
| `sch_path` | Hierarchical path in dot notation of current view (e.g. `.x1.x2`) |
| `currsch` | Integer depth of current view; 0 = top level |
| `netlist_name` | Netlist output filename (basename, no path) |
| `netlist_name fallback` | Netlist filename with fallback to schematic basename |
| `netlist_type` | `spice` / `verilog` / `vhdl` |
| `netlist_dir` | Netlist output directory |
| `schname` | Short name of current schematic |
| `schsymbolprop` | Property string of the schematic's own symbol |
| `sch_path` | Full instance path to current view |
| `top_path` | Tk window path of the main window (e.g. `.drw`) |
| `topwindow` | Top-level Tk window name |
| `current_win_path` | Tk window path for the current tab/window |
| `version` | xschem version string |
| `semaphore` | Internal lock counter (used to block reentrant operations) |
| `instances` | Number of instances on current schematic |
| `lastsel` | Index of last selected object |
| `graph_lastsel` | Index of last selected graph rectangle |
| `ntabs` | Number of open tabs |
| `raw_level` | Hierarchy depth at which raw data was loaded |
| `debug_var` | Debug level |
| `ui_state` | Current UI interaction state |
| `temp_dir` | Temporary directory |
| `xschem_web_dirname` | Web directory for documentation |
| `header_text` | Schematic header text |
| `infowindow_text` | Content of the info window |

**Settable variables** (subset — `xschem set <var> <val>`):

`netlist_type`, `netlist_name`, `semaphore`, `no_draw` (suppress redraws), `no_undo`,
`flat_netlist`, `hide_symbols`, `header_text`, `schsymbolprop`, `rectcolor`, `sym_txt`,
`color_ps`, `constr_mv`, `draw_window`, `cadgrid`, `cadsnap`, `intuitive_interface`.

---

### Schematic Loading and Navigation

```tcl
xschem load <file>                            ;# load a schematic file
xschem load -gui <file>                       ;# load with GUI update
xschem load -keep_symbols -nodraw -noundoreset <file>  ;# programmatic load (no undo reset)
xschem load -undoreset -nodraw <file>         ;# load resetting undo history
xschem load_new_window <file>                 ;# open schematic in a new tab/window
xschem save                                   ;# save current schematic
xschem save fast                              ;# save without updating window title
xschem saveas <file>                          ;# save as a new file
xschem reload                                 ;# reload schematic from disk
xschem reload_symbols                         ;# reload all symbol definitions from disk
xschem remove_symbols                         ;# purge cached symbols (force reload on next use)
xschem new_schematic <file>                   ;# create a blank new schematic

xschem descend <n>                            ;# descend into instance number n (1-based)
xschem go_back                                ;# ascend one hierarchy level
xschem get currsch                            ;# current depth (0 = top)
```

---

### Netlisting

```tcl
xschem netlist                        ;# generate netlist, write to $netlist_dir/$netlist_name
xschem netlist -erc                   ;# generate netlist with electrical rule check
xschem netlist -keep_symbols          ;# retain all symbols encountered while traversing hierarchy
xschem netlist -noalert               ;# suppress dialog boxes
xschem netlist -keep_symbols -noalert ;# typical headless use

# Set type before netlisting:
xschem set netlist_type spice
xschem set netlist_type verilog
xschem set netlist_type vhdl
```

The netlist is written to `$netlist_dir/[xschem get netlist_name]`.
For SPICE: `~/.xschem/simulations/<cell>.spice` (or `.sp` depending on xschemrc).

---

### Instance / Net Inspection

```tcl
# List all instances at the current hierarchy level
# Returns flat list: {instname1 symbol1 type1  instname2 symbol2 type2 ...}
xschem instance_list

# Get a property of a specific instance (by index or name)
xschem getprop instance <i> name           ;# instance name (e.g. XINV1)
xschem getprop instance <i> cell::name     ;# symbol file path (e.g. diglib28/sym/INV12_1X1.sym)
xschem getprop instance <i> spice_sym_def  ;# inline SPICE definition if overridden
xschem getprop instance <i> cell::spice_sym_def  ;# from symbol definition
xschem getprop instance <i> <attr>         ;# any named attribute from the instance

# Get a property of a symbol (by filename)
xschem getprop symbol <symfile> type       ;# symbol type: subcircuit, device, ...
xschem getprop symbol <symfile> spice_sym_def
xschem getprop symbol <symfile> <attr>     ;# any attribute

# Set a property
xschem setprop instance <i> <attr> <value>
xschem setprop -fast instance <i> <attr> <value>      ;# no undo record
xschem setprop -fastundo instance <i> <attr> <value>  ;# fast with undo

# Net connectivity
xschem instance_net <instname> <pinname>       ;# net name connected to pin of instance
xschem instance_pin_coord <inst> <pinattr> <pinval>  ;# pixel coords of a pin
xschem instances_to_net <netname>              ;# list of instances connected to net
xschem connected_nets                          ;# highlight nets connected to selection
xschem connected_nets 1                        ;# include crossing wires

# Hierarchy traversal
xschem list_hierarchy   ;# flat list {path module  path module ...} for the whole design
                        ;# path uses dot-separated instance names: x1.x2.m3
```

The Tcl proc `list_hierarchy` (in xschem.tcl) wraps `xschem list_hierarchy` and sorts
the result for display.

---

### Symbol Search and Label Expansion

```tcl
# Find a symbol file by searching XSCHEM_LIBRARY_PATH
find_file_first <symname.sym>   ;# Tcl proc — returns first match in XSCHEM_LIBRARY_PATH
abs_sym_path <file> {.sym}      ;# return absolute path to symbol counterpart
rel_sym_path <abs_path>         ;# return path relative to XSCHEM_LIBRARY_PATH

# Expand a bus/vector label to individual net names
xschem expandlabel <label>      ;# e.g. "A[3:0]" → "A[3],A[2],A[1],A[0]"

# Selection
xschem select instance <name>            ;# select instance by name, returns 1/0
xschem select instance <name> fast nodraw
xschem select all
xschem unselect_all
xschem selected_set                      ;# list of selected instance names
xschem search exact 1 name <inst> 1     ;# search and select instance by exact name
```

---

### Simulation Data (`.raw` files)

xschem can load ngspice `.raw` binary files directly and query their contents over Tcl.
This is the fastest path to a node-name list without writing extra Python code.

```tcl
# Load a raw file
xschem raw_read <rawfile>            ;# auto-detect simulation type
xschem raw_read <rawfile> tran       ;# transient
xschem raw_read <rawfile> ac         ;# AC
xschem raw_read <rawfile> dc         ;# DC

# Check load status
xschem raw loaded          ;# returns index >= 0 if loaded, -1 if not
xschem raw_query loaded    ;# same

# Query loaded data
xschem raw_query list      ;# list of all signal names (e.g. {v(out) v(in) time ...})
xschem raw_query rawfile   ;# path of the currently loaded .raw file
xschem raw_query sim_type  ;# simulation type of the active dataset

# Multiple raw datasets
xschem raw info            ;# returns {n_datasets file1 type1  file2 type2 ...}
xschem raw switch_back     ;# restore previously active raw dataset

# Alternate load forms (used internally for graph rectangles)
xschem raw read <file> [type]
xschem raw switch <file> [type]
xschem raw table_read <file> table  ;# table-format data

# Unload
xschem raw_clear           ;# unload all raw datasets

# Push to external viewer
xschem send_to_viewer      ;# send current raw data to a connected viewer (GAW/BESpice)
```

**Getting signal names into Python** (via TCP, see below):
```python
names = xschem_tcl("puts [xschem raw_query list]").split()
# Strip the v(...) wrapper that ngspice adds:
names = [re.sub(r'^v\((.*)\)$', r'\1', n) for n in names]
```

---

### Graph Rectangles (Built-in Waveform Display)

xschem has its own built-in analog waveform display using specially-attributed rectangles
on the schematic canvas. These are distinct from the Python waveform viewer.

```tcl
xschem draw_graph <n>                        ;# redraw graph rectangle n
xschem getprop rect 2 <n> node              ;# get node name(s) shown in graph n
xschem getprop rect 2 <n> color             ;# trace color(s)
xschem getprop rect 2 <n> rawfile           ;# raw file bound to this graph
xschem getprop rect 2 <n> sim_type         ;# simulation type for this graph
xschem getprop rect 2 <n> autoload         ;# 1 = auto-reload on sim completion
xschem setprop -fast rect 2 <n> node <val>  ;# set node displayed in graph n
xschem get graph_lastsel                     ;# index of last selected graph
```

---

### `create_graph` Tcl Proc (src/create_graph.tcl)

xschem ships a `create_graph` proc that builds a waveform display on the schematic canvas
from a `.raw` file. It is in `src/create_graph.tcl` and sourced by the main Tcl library.

```tcl
# Signature:
proc create_graph {title rawfile node {analysis tran} {color {4 5 6 7 8 9 10 11 12 13 14}}}

# Example usage:
create_graph "Transient — INV output" ~/.xschem/simulations/INV.raw {v(out) v(in)} tran {4 5}
```

What it does internally:
```tcl
xschem clear force              ;# wipe canvas
xschem text 30 -350 0 0 $title {} 0.5 1  ;# add title
xschem raw_clear                ;# unload any existing raw data
xschem set rectcolor 2          ;# switch to grey layer (layer 2 = graph layer)
xschem rect 0 -300 400 0       ;# draw a 400×300 rectangle
xschem setprop rect 2 0 flags graph        ;# mark it as a graph widget
xschem raw_read $rawfile $analysis         ;# load raw data
xschem setprop rect 2 0 node $node        ;# set nodes to display
xschem setprop rect 2 0 color $color      ;# set per-trace colors (layer indices)
xschem setprop rect 2 0 linewidth_mult 0.5 ;# thinner traces
xschem zoom_full                ;# fit canvas to graph
xschem setprop rect 2 0 fullxzoom         ;# fit x-axis to data
xschem setprop rect 2 0 fullyzoom         ;# fit y-axis to data
xschem set_modify 0             ;# don't prompt to save on quit
```

**Usage from Python over TCP** — display simulation results directly in xschem's canvas:
```python
raw   = "/home/martin/.xschem/simulations/INV.raw"
nodes = "v(out) v(in)"
xschem_tcl(f'create_graph "INV tran" {raw} {{{nodes}}} tran {{4 5}}')
```

---

### Selection, Highlighting, Search

```tcl
xschem hilight                        ;# highlight selected nets
xschem hilight_netname <net>          ;# highlight a specific net by name
xschem unhilight
xschem unhilight_all
xschem select_hilight_net             ;# select all objects on highlighted net
xschem print_hilight_net              ;# print highlighted net info
xschem search exact 1 name <inst> 1  ;# find and select instance by exact name
xschem search <type> <val>           ;# general search

# Regex search — selects matching objects
xschem search regex 1 lab .          ;# select all nets/labels (lab attr matches ".")
xschem search regex 1 name {^X}      ;# select all instances whose name starts with X
xschem search regex 1 tclcommand {}  ;# find instances that have a tclcommand attribute
```

**Embedded Tcl execution from instance attributes:**
```tcl
# An instance can carry a tclcommand attribute; execute it like this:
eval [xschem getprop instance $instname tclcommand]
```

---

### View and Canvas Commands

Found in `tests/xschemtest.tcl` and `src/create_graph.tcl` in the xschem source.

```tcl
# Zoom / pan
xschem zoom_full                     ;# zoom to fit all objects on canvas
xschem zoom_box x0 y0 x1 y1        ;# zoom to a specific rectangle (schematic coordinates)
xschem get xorigin                   ;# read current view x-origin
xschem get yorigin                   ;# read current view y-origin
xschem origin x y                   ;# set view origin

# Redraw
xschem redraw                        ;# force full canvas redraw

# Clear / reset
xschem clear force                   ;# discard current schematic without asking to save

# Export schematic to file
xschem print png <outfile>          ;# render schematic as PNG
xschem print svg <outfile>          ;# render schematic as SVG
xschem print pdf <outfile>          ;# render schematic as PDF

# Clipboard
xschem copy                          ;# copy selection to clipboard
xschem paste x y                    ;# paste clipboard at schematic coordinates x,y

# Drawing primitives (used to build graph layouts programmatically)
xschem text x y rot mirror {text} {} size 1   ;# add a text label (last 1=bold)
xschem rect x0 y0 x1 y1            ;# draw a filled rectangle on current layer
xschem wire x1 y1 x2 y2            ;# draw a wire segment
xschem trim_wires                   ;# split wires at T-intersections

# Layer control
xschem set rectcolor <layer>        ;# set active drawing layer (2=grey/graph layer)

# Tabs and windows
xschem new_schematic ntabs          ;# get number of open tabs
xschem new_schematic destroy_all    ;# close all tabs and windows

# Modified flag
xschem set_modify 0                 ;# clear the "modified" flag (suppress save-on-quit prompt)

# Regression / hashing
xschem hash_file <file> 1          ;# compute a hash of a file (for regression comparisons)
```

---

### Miscellaneous Useful Commands

```tcl
xschem version                        ;# print version string
xschem netlist                        ;# generate netlist
xschem rebuild_connectivity          ;# rebuild net connectivity data
xschem check_unique_names            ;# check for duplicate instance names
xschem net_pin_mismatch              ;# find pin/net count mismatches
xschem expandlabel <label>           ;# expand bus labels
xschem list_tokens <str> <n>        ;# tokenize a string (internal use)
xschem subst_tok <str> <key> <val>  ;# substitute a token in a property string
xschem get_tok <str> <key>          ;# extract a token value from a property string
xschem hash_string <str>             ;# hash a string (internal)
xschem my_strtok_r <str> <sep> <q> <n>  ;# tokenizer for quoted strings
xschem log_write <msg>              ;# write to xschem log file
xschem is_generator <sym>           ;# returns 1 if symbol is a generator
xschem get_sch_from_sym <n> <sym>   ;# find schematic file for a symbol
```

---

## Headless Batch Netlisting (from tests/netlisting.tcl)

The xschem test suite shows the canonical way to call xschem as a subprocess for batch
netlisting without any GUI:

```bash
# Flags: -q quit after, -x no X11, -r don't load user xschemrc, -n netlist only,
#        -o <outdir> write netlist to directory
xschem $schematic_file -q -x -r -s -o $netlist_output_dir -n
# -s  →  SPICE netlist
# -w  →  Verilog netlist
# --tcl "set netlist_type vhdl" -n  →  VHDL netlist
```

Exit codes:
- `0` — success
- `10` — netlist error (ERC violations, missing symbols, etc.)

In Tcl inside xschem itself:
```tcl
# From tests/netlisting.tcl pattern:
set rc [catch {exec $xschem_cmd $fn -q -x -r -s -o $outdir -n} err]
if {$rc == 10} { puts "Netlist error: $err" }
```

---

## TCP Interface: Python ↔ xschem

xschem can listen on a TCP port and execute any Tcl command sent to it, returning the
result. This is the primary IPC mechanism for Python to drive a running xschem session.

### Setup in xschemrc

```tcl
# ~/.xschem/xschemrc  — enable TCP listener on a fixed port
set xschem_listen_port 2020

# Or let xschem pick a free port:
set xschem_listen_port 0
# After startup, the actual port is stored in $xschem_listen_port
```

At startup xschem calls `setup_tcp_xschem` which opens a `socket -server` on that port.
Each connection is handled by `xschem_getdata`: the received string is evaluated at global
Tcl scope and the result is written back before the connection is closed.

### Protocol

- Connect a TCP socket to `localhost:<xschem_listen_port>`
- Send the Tcl command string (may be multi-line)
- Read back the result string
- Server closes the connection after each command

The `puts` result capture is via `redef_puts` (an internal xschem mechanism that
temporarily redirects `puts` to an in-memory buffer). Both the return value of the
evaluated expression AND any `puts` calls within it are returned.

### Python Client

```python
import socket

def xschem_tcl(cmd: str, host: str = 'localhost', port: int = 2020) -> str:
    """Send a Tcl command to a running xschem instance and return the result."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((host, port))
        s.sendall(cmd.encode())
        s.shutdown(socket.SHUT_WR)
        chunks = []
        while True:
            data = s.recv(4096)
            if not data:
                break
            chunks.append(data)
    return b''.join(chunks).decode().strip()
```

### Useful Python → xschem calls

```python
# Read XSCHEM_LIBRARY_PATH as a Python list
paths = [p for p in xschem_tcl("puts $XSCHEM_LIBRARY_PATH").split(':') if p]

# Get the open schematic path
sch = xschem_tcl("puts [xschem get current_name]")

# Generate a SPICE netlist for the open schematic
xschem_tcl("xschem set netlist_type spice; xschem netlist")

# Get the netlist file path
netlist = xschem_tcl("""
    set dir [xschem get netlist_dir]
    set nm  [xschem get netlist_name fallback]
    puts [file join $dir $nm]
""")

# List all instance names at the top level
inst_list = xschem_tcl("puts [xschem instance_list]").split()
# Returns flat list: instname symbol type instname symbol type ...

# Get all signal names from a loaded .raw file
xschem_tcl(f"xschem raw_read {raw_path} tran")
signals = xschem_tcl("puts [xschem raw_query list]").split()

# Get full hierarchy as {path module} pairs
hierarchy = xschem_tcl("puts [xschem list_hierarchy]")

# Get the net connected to a specific pin of an instance
net = xschem_tcl(f"puts [xschem instance_net {instname} {pinname}]")

# Find which symbol a top-level instance uses
symbol = xschem_tcl(f"puts [xschem getprop instance {instname} cell::name]")
```

---

## Calling Python from xschem Tcl

The standard pattern in the user's xschemrc:

```tcl
proc make_ng_net {netlist_file} {
    xschem set netlist_type spice
    xschem netlist
    set result [exec python3 /path/to/script.py $netlist_file -t mk_ng]
    return $result
}
```

- `exec <cmd>` — synchronous; blocks until the process exits; returns stdout; raises on
  non-zero exit code
- `execute 0 <cmd>` — xschem's non-blocking subprocess wrapper (see `execute` proc in
  xschem.tcl)

For the SimLib integration the expected pattern is:
```tcl
# xschem calls Python to set up and run a simulation
set result [exec /path/to/venv312/bin/python3 run_sim_ui.py $netlist_file]
```

---

## Symbol File Format

xschem `.sym` files are text files in a custom format (not Tcl-executable). Key elements:

```
v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
P 4 5 pin_count x0 y0 x1 y1 ... {lab=PINNAME dir=in}
T {attribute_string} x y rot mirror size
B 2 x0 y0 x1 y1 {type=subcircuit name=CELLNAME ...}
```

Pin directions: `in`, `out`, `inout`.
The `type=subcircuit` attribute on the bounding box element identifies the symbol as a
circuit subcircuit (vs. a passive device, etc.).

The simplest way to extract port names from a `.sym` file without parsing this format
is to use `xschem getprop symbol <symfile> <attr>` over the TCP socket, which delegates
to xschem's built-in parser.

Alternatively, the SPICE netlist generated by `xschem netlist` contains the `.subckt`
header with the full port list in order — this is often the easier path:

```python
import re

def ports_from_spice(spice_file: str, cell_name: str) -> list[str]:
    """Extract port names from a .subckt line in a SPICE netlist."""
    text = open(spice_file).read()
    m = re.search(rf'\.subckt\s+{re.escape(cell_name)}\s+(.*)', text, re.IGNORECASE)
    if not m:
        return []
    return m.group(1).split()
```

### Backslash escaping in K-block attribute values

Full details, worked examples, and root cause:
`~/.xschem/verilogParse/XSCHEM_BACK-SLASH.md`.

Short version: when editing an attribute like `verilog_format=` or `verilog_sym_def=`
through xschem's own Symbol Properties GUI editor (not a raw text editor), xschem
**doubles every backslash you type** when it saves the value to the `.sym` file. How many
backslashes to type in the GUI depends on what precedes the quote being escaped:

- Quote preceded by a space (`... "`): type **1** backslash (`\"`) → saved as **2** (`\\"`).
- Quote *not* preceded by a space (e.g. follows another escape sequence or bracket): type
  **3** backslashes (`\\\"`) → saved as **6** (`\\\\\\"`).

This matters because `get_tok_value()` (xschem's K-block tokenizer) tracks a single
quote/escape state shared across the *whole* K block, not reset per attribute — a
miscounted backslash in one attribute (e.g. `verilog_format`) silently corrupts parsing of
every attribute listed after it in the file (e.g. `verilog_sym_def` resolving to empty, or
a `tcleval(...)` value collapsing to the literal string `?`), with no visible error. Prefer
editing these attributes through xschem's GUI rather than hand-editing the raw file.

---

## Symbol Search Path

`XSCHEM_LIBRARY_PATH` is a colon-separated list of directories. xschem searches them in
order for `.sym` and `.sch` files. The user's path (from `~/.xschem/xschemrc`) expands to:

```
~/.xschem/xschem_library
/usr/local/share/xschem/xschem_library/devices
/home/martin/.xschem/std28_lib/
/home/martin/.xschem/std_dig_lib/
/home/martin/.xschem/xschem_library/devices/
/home/martin/IC_Design/Verilog/
/home/martin/.xschem/dig_lib/
/home/martin/.xschem/proj_lib/
/home/martin/.xschem/xschem_library/examples/
/usr/local/share/doc/xschem/examples
```

Note the leading `:` in the raw Tcl value (empty first entry); strip it when splitting.

The Tcl proc `find_file_first <sym.sym>` searches this path and returns the first match.
From Python over TCP:

```python
def find_symbol(sym_name: str) -> str:
    """Return the absolute path to a symbol file, or '' if not found."""
    return xschem_tcl(f"puts [find_file_first {sym_name}.sym]")
```

---

## Hierarchy Traversal Pattern

```tcl
# Descend into a named instance path like "x1.x2.m3" and select the leaf
proc select_inst {fullinst {redraw 1}} {
    xschem set no_draw 1
    set inst [descend_hierarchy $fullinst 0]
    set res [xschem select instance $inst]
    if {!$res} { while {[xschem get currsch]} { xschem go_back } }
    xschem set no_draw 0
    if {$redraw} { xschem redraw }
    if {$res} { return $inst } else { return {} }
}

# Return to top level
while { [xschem get currsch] } { xschem go_back }
```

From Python, to walk the hierarchy and collect all instance/net information:

```python
hierarchy_raw = xschem_tcl("puts [xschem list_hierarchy]")
# Returns pairs: "x1.x2.m3  MODULE_NAME  x1.x4  OTHER_MODULE ..."
tokens = hierarchy_raw.split()
hierarchy = {tokens[i]: tokens[i+1] for i in range(0, len(tokens), 2)}
```

---

## GTKWave TCP Server (src/gtkwave_server.tcl)

**Important distinction from xschem's TCP protocol:**

| Feature | xschem TCP | GTKWave TCP |
|---|---|---|
| Port | `$xschem_listen_port` (configurable) | 2022 (fixed) |
| Connection lifetime | Close after each command | **Persistent** — kept open for entire session |
| Response format | Full result string, then close | One response line per command, connection stays open |
| Protocol | Send Tcl string, recv result, EOF | Send command line, recv result line, loop |

GTKWave's server (`gtkwave_server.tcl`) is sourced from within a running GTKWave instance.
It opens a socket on port 2022 and handles commands using a persistent file-event loop:
the socket remains open and each newline-terminated command gets a newline-terminated reply.

```python
import socket

class GtkwaveClient:
    """Persistent connection to GTKWave TCP server (port 2022)."""
    def __init__(self, host='localhost', port=2022):
        self.s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.s.connect((host, port))
        self.f = self.s.makefile('rw')

    def send(self, cmd: str) -> str:
        self.f.write(cmd + '\n')
        self.f.flush()
        return self.f.readline().rstrip('\n')

    def close(self):
        self.s.close()
```

---

## ngspice Tcl Raw File Reader (src/ngspice_backannotate.tcl)

xschem ships a Tcl-native ngspice `.raw` binary reader in the `ngspice` namespace. This
is used for **operating-point (OP) backannotation** — annotating DC voltages/currents
directly onto the schematic.

```tcl
# Read operating point from a .raw file (single-point datasets only)
ngspice::read_raw                              ;# uses default: $netlist_dir/<schname>.raw
ngspice::read_raw /path/to/custom.raw         ;# explicit path

# Low-level reader — reads one dataset from an open binary file handle:
ngspice::read_raw_dataset <arrname> <fp>
```

**What it reads:**
- Scans the ASCII header for `No. Variables:`, `No. Points:`, `Variables:` section, then `Binary:` marker
- Reads N×M 64-bit doubles from binary section
- Stores into a Tcl array keyed by lowercase node name (`:` → `.`)
- Only handles single-point datasets (operating point); multi-point datasets (transient, AC) are skipped

**After `ngspice::read_raw`:**
```tcl
# Data is in ngspice::ngspice_data array:
puts $ngspice::ngspice_data(v(out))    ;# voltage at node 'out'
puts $ngspice::ngspice_data(n\ vars)   ;# number of variables read
puts $ngspice::ngspice_data(n\ points) ;# number of points (1 for OP)

# Flag indicating an OP dataset was found:
puts $ngspice::op_point_read           ;# 1 if OP data was loaded
```

**Default raw file path** (from the proc source):
```tcl
$netlist_dir/[file rootname [file tail [xschem get schname 0]]].raw
```

> Note: For transient and AC waveforms use `xschem raw_read` + `xschem raw_query` (the C-backed
> interface) or SimLib's own reader, lib/raw_load.py. `ngspice::read_raw` is OP-only.

---

## ngspice Integration within xschem

xschem's simulation dialog (`set_sim_defaults`) configures how simulations are launched.
For the SimLib project the simulation is driven from Python directly, but the following
xschem-internal patterns are useful to know:

```tcl
# Default raw-file auto-load command placed in the ngspice simulator command:
# tclcommand="xschem raw_read $netlist_dir/[file tail [file rootname [xschem get current_name]]].raw tran"

# This Tcl command is embedded in the ngspice .control block (as a comment) and
# xschem's simulator runner evaluates it after the simulation finishes.
# Result: after ngspice completes, xschem auto-loads the .raw file.
```

For SimLib, the equivalent is: after `run_batch()` returns, call
`xschem_tcl(f"xschem raw_read {raw_path} tran")` to load the result into xschem so
its built-in graph widgets can display it if desired.

---

## Summary: Key Commands for SimLib Integration

| Task | Tcl command / method |
|---|---|
| Get `XSCHEM_LIBRARY_PATH` | `puts $XSCHEM_LIBRARY_PATH` (TCP) |
| Find a symbol file | `puts [find_file_first INV12_1X1.sym]` (TCP) |
| Get ports from netlist | `re.search(r'\.subckt ...', spice_text)` (Python) |
| Generate SPICE netlist | `xschem set netlist_type spice; xschem netlist` (TCP) |
| Headless batch netlist | `xschem file.sch -q -x -r -s -o outdir -n` (subprocess) |
| Get netlist file path | `puts [file join [xschem get netlist_dir] [xschem get netlist_name fallback]]` |
| List top-level instances | `puts [xschem instance_list]` (TCP) |
| Get net on a pin | `puts [xschem instance_net XINV1 IN]` (TCP) |
| Load `.raw` into xschem | `xschem raw_read /path/result.raw tran` (TCP) |
| Get node names from `.raw` | `puts [xschem raw_query list]` (TCP) |
| Get full hierarchy | `puts [xschem list_hierarchy]` (TCP) |
| Display waveform in xschem | `create_graph "title" rawfile {node list} tran` (TCP) |
| Export schematic image | `xschem print png /path/out.png` (TCP) |
| Regex-select schematic objects | `xschem search regex 1 lab .` (TCP) |
| Read OP backannotation data | `ngspice::read_raw` then `$ngspice::ngspice_data(v(out))` |
| Call Python from xschem | `exec /path/python3 script.py args` (inside Tcl proc) |
| Connect to GTKWave | persistent TCP socket on port 2022; send/recv lines |
