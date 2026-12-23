# Automated Generation of TST_ xschem Symbols and Schematics

**Reference:** [xschem Developer Info](file:///usr/local/share/doc/xschem/xschem_man/developer_info.html)

---

## Overview

This document describes the plan and conventions for automatically generating top-level
xschem testbench symbols (`TST_<cell>.sym`) and their companion schematics
(`TST_<cell>.sch`) for Granite Semi standard cell characterization in SimLib.

The generation pipeline is:

1. A YAML descriptor (`TstSchems/yaml/TST_<cell>.yml`) fully describes the cell's
   interface: pins, widths, supply type, and derived geometry.
2. `gen_tst.py` reads the YAML and writes both the `.sym` and `.sch` files.
3. An optional consistency checker validates existing TST_ files against the conventions
   below.

All Python code lives under `TstSchems/` and is **self-contained**: it has no runtime
dependency on `/home/martin/IC_Design/Viewdraw/cnvrtViewDrw/`. Functions and templates
were informed by that project for consistency, but are re-implemented here.

---

## Directory Structure

```
TstSchems/
├── APPROACH.md          ← this document
├── get_tst.py           ← entry point: generates sym + sch + yaml, opens xschem
├── check_tst.py         ← consistency validator for existing TST_ files
├── lib/
│   ├── __init__.py
│   ├── tst_templates.py ← xschem string templates (string.Template)
│   ├── sym_geometry.py  ← geometry calculations (sizes, pin positions)
│   ├── sym_gen.py       ← builds .sym file content from a descriptor dict
│   ├── sch_gen.py       ← builds .sch file content from a descriptor dict
│   └── sym_parser.py    ← parses .sym/.sch back to descriptor; keeps YAML in sync
├── sym/                 ← generated TST_*.sym files (xschem symbol library)
├── sch/                 ← generated TST_*.sch files (xschem top-level schematics)
└── yaml/                ← TST_*.yml descriptor files (source of truth)
```

---

## xschem File Format

Both `.sym` and `.sch` files share the same syntax.  The file format version we target
is **1.2** (current as of xschem 3.x).

### Coordinate System

- **X** increases to the right.
- **Y** increases **downward** (same as Xorg default — the origin is top-left).
- Objects snap to multiples of **10.0** coordinate units.
- Grid is displayed at multiples of **20.0** coordinate units.
- All coordinates are stored as double-precision floats; in practice they are integers or
  half-integers (±2.5 for pin boxes).

### Record Types

Each record begins with a single letter tag, followed by space-separated fields.
Attribute strings are enclosed in `{...}` and may span multiple lines.
Literal curly braces inside attribute strings are escaped with `\`.

| Tag | Object | Format |
|-----|--------|--------|
| `v` | Version | `v {xschem version=X.Y.Z file_version=1.2}` |
| `S` | SPICE global property | `S {<spice netlist text>}` |
| `V` | Verilog global property | `V {<verilog text>}` |
| `G` | VHDL global property | `G {}` |
| `E` | tEDAx global property | `E {}` |
| `K` | Netlisting/symbol global | `K {type=... format=... template=...}` |
| `L` | Line | `L <layer> x1 y1 x2 y2 {attrs}` |
| `B` | Rectangle / pin box | `B <layer> x1 y1 x2 y2 {attrs}` |
| `P` | Polygon | `P <layer> <npts> x1 y1 ... {attrs}` |
| `A` | Arc / circle | `A <layer> x y radius start_deg sweep_deg {attrs}` |
| `T` | Text | `T {text} x y rotation flip h_sz v_sz {attrs}` |
| `N` | Wire | `N x1 y1 x2 y2 {lab=NAME}` (schematic only) |
| `C` | Component instance | `C {sym/path.sym} x y rotation flip {name=... ...}` (schematic only) |

### Layers (predefined)

| Layer | Color | Purpose |
|-------|-------|---------|
| 0 | background | background fill |
| 1 | wire/net color | wires only (do not draw lines on layer 1) |
| 2 | selection/grid | selection highlight |
| 3 | text | text |
| 4 | green | symbol body drawing (lines, polygons, rectangles) |
| 5 | red | pin boxes |

### Text Object Details

```
T {text string} x y rotation flip h_size v_size {options}
```

- `rotation`: 0–3 (0=normal, 1=90°CW, 2=180°, 3=270°CW)
- `flip`: 0=normal, 1=mirrored
- `h_size`, `v_size`: typically 0.2 for pin labels, 0.3 for symbol names
- Common options: `vcenter=true`, `hcenter=true`, `font=Monospace`, `layer=4`
- Text anchor behavior:
  - Default anchor: top-left of text bounding box
  - With `vcenter=true`: anchor moves to vertical center of bounding box
  - With `hcenter=true`: anchor moves to horizontal center

  | rotation | flip | label position |
  |----------|------|----------------|
  | 0 | 0 | text extends right from anchor (input pin labels) |
  | 0 | 1 | text extends left from anchor (output pin labels, mirrored) |

### Pin Box (layer 5)

A symbol pin is a 5×5 rectangle on layer 5 centered on the pin connection point,
plus a stub line from the connection point to the symbol body edge:

```
B 5 {x-2.5} {y-2.5} {x+2.5} {y+2.5} {name=<pin_name> dir=in|out|inout pinnumb=<N>}
L 4 <stub_x1> <y> <stub_x2> <y> {}
T {<pin_name>} <label_x> <y> 0 <flip> 0.2 0.2 {vcenter=true font=Monospace layer=4}
```

The `pinnumb` attribute is the sequential pin number (0-based, in pin order).

### Symbol Body Rectangle

```
B 4 x1 y1 x2 y2 {fill=false}
```

### K{} Global Block

For a testbench subcircuit symbol the K block defines SPICE netlisting rules:

```
K {
type=subcircuit
format="@spiceprefix@name @pinlist @symname"
template="name=X1 spiceprefix=X VDD=VDD VSS=VSS"
schematic=../sch/TST_CELLNAME.sch
}
```

Key `K{}` attributes:

| Attribute | Meaning |
|-----------|---------|
| `type` | `subcircuit` for hierarchical cells; `primitive` for leaf cells |
| `format` | SPICE format: `@spiceprefix@name @pinlist @symname` |
| `template` | Default attribute values shown in instance dialog |
| `schematic` | Relative path to the companion `.sch` file |
| `extra` | Space-separated list of implicit global nets (for power) |
| `verilog_netlist` | `true` to enable Verilog netlisting |

`@pinlist` expands to all signal pins **in pin number order**, excluding any pins listed
in `extra=`.

### Component Instance in Schematic

```
C {relative/path/to/symbol.sym} x y rotation flip {name=<refdes> key=val ...}
```

- `x`, `y` are the schematic coordinates of the symbol's **origin point** (0,0 in the
  symbol's local coordinate system).
- `rotation`: 0=0°, 1=90°CW, 2=180°, 3=270°CW
- `flip`: 0=no mirror, 1=horizontally mirrored
- The `name=` attribute is mandatory and must be unique.

---

## TST_ Symbol Conventions

### Naming

- Symbol file: `TstSchems/sym/TST_<CELL>.sym`
- Cell name portion is uppercase: `TST_INV`, `TST_DFF_P`, etc.

### Geometry and Layout

All coordinates use **10-unit grid snap**.

```
        20 units (name text space)
   ┌──────────────────────────────────────┐  ← Y_top = 20
   │  TST_CELLNAME                        │
   │                                      │
10─┤─◄─ I stub ─────────────────────┤      │  Y_first_pin = Y_top + 10 = 30
   │  input_label                         │
20─┤─◄─ I stub ────...                    ├─► output_stub ─►─ 10 ← X_pin_right
   │  ...                                 │     output_label
   │                                      │
   └──────────────────────────────────────┘  ← Y_bottom
   0   10  20                      W  W+10
       │    │                      │   │
       │    X_body_left=20         │   X_pin_right = X_body_right + 10
       X_pin_left=10               X_body_right (computed)
```

**Key coordinate constants:**

| Variable | Value | Description |
|----------|-------|-------------|
| `X_pin_left` | 10 | Input pin connection point x |
| `X_body_left` | 20 | Left edge of body rectangle |
| `Y_name_text` | 10 | Y for symbol name text (above body) |
| `Y_body_top` | 20 | Top edge of body rectangle |
| `Y_first_pin` | 30 | Y of first input pin |
| `Y_pin_spacing` | 10 | Vertical distance between pins |
| `stub_length` | 10 | Pin stub length (body edge to connection point) |

**Body width calculation:**

```python
CHAR_WIDTH = 5      # approximate pixel width per character at text_size=0.2
MIN_BODY_W = 60     # minimum body width

def snap10(x):
    return int((x + 9) // 10) * 10   # round up to next multiple of 10

max_in_chars  = max(len(pin_display_name(p)) for p in inputs)  + 1
max_out_chars = max(len(pin_display_name(p)) for p in outputs) + 1
body_width = max(MIN_BODY_W,
                 snap10(max_in_chars  * CHAR_WIDTH) +
                 snap10(max_out_chars * CHAR_WIDTH) + 20)
```

where `pin_display_name(p)` is the pin name with bus suffix appended when `nbits > 1`,
e.g. `"A[7:0]"` for an 8-bit input named `A`.

**Body height calculation:**

```python
n_left  = len(inputs) + 1   # +1 for the power supply bus pin at bottom-left
n_right = len(outputs)
n_rows  = max(n_left, n_right) + 1   # +1 for top/bottom margins
body_height = n_rows * 10
Y_body_bottom = Y_body_top + body_height
```

**X_body_right:**

```python
X_body_right = X_body_left + body_width
X_pin_right  = X_body_right + stub_length
```

### Input Pin Placement

For the i-th input pin (0-indexed), pin_y = Y_first_pin + i * Y_pin_spacing:

```
B 5  {X_pin_left-2.5}  {pin_y-2.5}  {X_pin_left+2.5}  {pin_y+2.5}
     {name=<pin_name> dir=in pinnumb=<i>}
L 4  {X_pin_left} {pin_y}  {X_body_left} {pin_y}  {}
T {<pin_name>}  {X_body_left} {pin_y}  0  0  0.2  0.2  {vcenter=true font=Monospace layer=4}
```

### Output Pin Placement

For the j-th output pin (0-indexed), pin_y = Y_first_pin + j * Y_pin_spacing:

```
B 5  {X_pin_right-2.5}  {pin_y-2.5}  {X_pin_right+2.5}  {pin_y+2.5}
     {name=<pin_name> dir=out pinnumb=<pin_num>}
L 4  {X_pin_right} {pin_y}  {X_body_right} {pin_y}  {}
T {<pin_name>}  {X_body_right} {pin_y}  0  1  0.2  0.2  {vcenter=true font=Monospace layer=4}
```

### Power Supply Bus Pin

The power supply pin is **always the last pin** (highest pinnumb), placed at the
bottom-left of the symbol, after all regular input pins:

```python
supply_y = Y_first_pin + len(inputs) * Y_pin_spacing
supply_pin_num = len(inputs) + len(outputs)
```

Pin placement (same format as input pins but with supply_name):
```
B 5  {X_pin_left-2.5}  {supply_y-2.5}  {X_pin_left+2.5}  {supply_y+2.5}
     {name=<supply_name> dir=in pinnumb=<supply_pin_num>}
L 4  {X_pin_left} {supply_y}  {X_body_left} {supply_y}  {}
T {<supply_name>}  {X_body_left} {supply_y}  0  0  0.2  0.2  {vcenter=true font=Monospace layer=4}
```

**Supply name by supply_type:**

| `supply_type` | `supply_name` | Bit-blast to |
|---------------|---------------|--------------|
| `digital` | `VDD,VSS` | VDD VSS |
| `analog` | `VDDA,VSSA` | VDDA VSSA |
| `analog_io` | `VDDH,VDDA,VSSA` | VDDH VDDA VSSA |

### Pin Order Rule

Pin numbers are assigned in this strict order:
1. Inputs (in the order listed in the YAML `inputs` list)
2. Outputs (in the order listed in the YAML `outputs` list)
3. Supply bus (always last)

### Symbol Name Text

The symbol name `TST_CELLNAME` is displayed in a nice location **above** the rectangle,
centered horizontally:

```python
name_x = X_body_left + body_width // 2
name_y = Y_name_text   # = 10
```

```
T {TST_CELLNAME}  {name_x}  {name_y}  0  0  0.3  0.3  {hcenter=true font=Monospace layer=4}
```

### K{} Block by Supply Type

**Digital (VDD, VSS):**
```
K {
type=subcircuit
format="@spiceprefix@name @pinlist VDD VSS @symname"
template="name=X1 spiceprefix=X VDD=VDD VSS=VSS"
extra="VDD VSS"
schematic=../sch/TST_CELLNAME.sch
}
```

**Analog (VDDA, VSSA):**
```
K {
type=subcircuit
format="@spiceprefix@name @pinlist VDDA VSSA @symname"
template="name=X1 spiceprefix=X VDDA=VDDA VSSA=VSSA"
extra="VDDA VSSA"
schematic=../sch/TST_CELLNAME.sch
}
```

**Analog with I/O supply (VDDH, VDDA, VSSA):**
```
K {
type=subcircuit
format="@spiceprefix@name @pinlist VDDH VDDA VSSA @symname"
template="name=X1 spiceprefix=X VDDH=VDDH VDDA=VDDA VSSA=VSSA"
extra="VDDH VDDA VSSA"
schematic=../sch/TST_CELLNAME.sch
}
```

### Complete .sym File Structure

```
v {xschem version=3.1.0 file_version=1.2}
S {}
V {}
E {}
K {
type=subcircuit
format="@spiceprefix@name @pinlist <supply_pins> @symname"
template="name=X1 spiceprefix=X <supply=supply>"
extra="<supply_pins>"
schematic=../sch/TST_CELLNAME.sch
}
B 4 {x_body_left} {y_body_top} {x_body_right} {y_body_bottom} {fill=false}
T {TST_CELLNAME} {name_x} {name_y} 0 0 0.3 0.3 {hcenter=true font=Monospace layer=4}
<input pins (B5, L4, T) for each input>
<output pins (B5, L4, T) for each output>
<supply pin (B5, L4, T)>
```

---

## TST_ Schematic Conventions

### File

```
TstSchems/sch/TST_<CELL>.sch
```

### Contents

The top-level schematic contains **only**:
1. One instance of `TST_<CELL>.sym`
2. One `devices/ipin.sym` per input pin (placed at the input pin connection points)
3. One `devices/opin.sym` per output pin (placed at the output pin connection points)
4. No wires — `ipin.sym` and `opin.sym` are placed directly on the symbol pin points

### Symbol Placement

The TST_ symbol is placed near the top-left corner of the schematic, leaving room for
the ipin labels to extend to the left:

```python
# leave room for longest input pin label to extend left
SYM_MARGIN_LEFT = snap10(max_in_chars * CHAR_WIDTH) + 30
x_sym = SYM_MARGIN_LEFT
y_sym = 20
```

So `C {../sym/TST_CELLNAME.sym} {x_sym} {y_sym} 0 0 {name=X1 spiceprefix=X ...}`

### Input Pin (ipin.sym) Placement

Each `devices/ipin.sym` is placed at the exact input pin connection point in schematic
coordinates. This point is `(x_sym + X_pin_left, y_sym + pin_y_in_sym)`:

```
C {custom_devs/ipin.sym} {x_sym + X_pin_left} {y_sym + pin_y} 0 0
  {name=p<n> lab=<pin_name>}
```

- rotation=0, flip=0: the ipin arrow points right (into the symbol)
- No wire needed — coincident placement establishes connectivity in xschem

### Output Pin (opin.sym) Placement

Each `devices/opin.sym` is placed at the output pin connection point:

```
C {custom_devs/opin.sym} {x_sym + X_pin_right} {y_sym + pin_y} 0 0
  {name=p<n> lab=<pin_name>}
```

- rotation=0, flip=0: the opin arrow points right (out of the symbol)

### Power Supply Pin Handling

The power supply bus pin appears in the symbol as a single bus (e.g., `VDD,VSS`). In
the schematic, two separate `devices/ipin.sym` instances are placed at the supply pin
point — one labeled `VDD` and one labeled `VSS` (or the analog equivalents). These will
be stacked (same x, same y); xschem accepts coincident labels and correctly bit-blasts
the bus.

Alternatively, a single `devices/ipin.sym` labeled `VDD,VSS` can be placed if the
schematic is used only for SPICE simulation (ngspice will bit-blast it). This simpler
approach is used in the initial implementation.

### Two-Column Pin Layout

All ipins form a vertical column on the left of the TST_ symbol; all opins form a
vertical column on the right. The user sees "two rows near the top left" of the
schematic because the symbol is placed in the upper-left quadrant and both pin columns
are there:

```
  ← ipin labels →│← TST body ────────────────────│← opin labels →
  VDD,VSS          ─────────────────────────────────
  IN0              ──── IN0                           OUT0 ────────── OUT0
  IN1              ──── IN1                           OUT1 ────────── OUT1
  ...                   ...                            ...
```

### Complete .sch File Structure

```
v {xschem version=3.1.0 file_version=1.2}
S {}
V {}
E {}
C {../sym/TST_CELLNAME.sym} {x_sym} {y_sym} 0 0 {name=X1 spiceprefix=X <supply>=<supply>}
C {custom_devs/ipin.sym} {x_sym+X_pin_left} {y_sym+pin_y_0} 0 0 {name=p0 lab=IN0}
C {custom_devs/ipin.sym} {x_sym+X_pin_left} {y_sym+pin_y_1} 0 0 {name=p1 lab=IN1}
...
C {custom_devs/opin.sym} {x_sym+X_pin_right} {y_sym+pin_y_0} 0 0 {name=p<m> lab=OUT0}
...
C {custom_devs/ipin.sym} {x_sym+X_pin_left} {y_sym+supply_y} 0 0 {name=p<last> lab=VDD,VSS}
```

---

## YAML Descriptor Format

The YAML descriptor is both the **input** to the generator and the **record** of the
symbol's essential geometry for future automated schematic generation.

File: `TstSchems/yaml/TST_<CELL>.yml`

```yaml
name: TST_CELLNAME
cell_under_test: CELLNAME
supply_type: digital          # digital | analog | analog_io

pins:
  inputs:
    - name: IN
      nbits: 1
      pin_number: 0
    - name: CLK
      nbits: 1
      pin_number: 1
  outputs:
    - name: OUT
      nbits: 1
      pin_number: 2
    - name: Q
      nbits: 1
      pin_number: 3
  supply:
    name: VDD,VSS             # comma-separated for bus; no spaces
    pin_number: 4             # always last

# Geometry (filled in by generator, can be used by future placement tools)
symbol:
  body:
    x1: 20
    y1: 20
    x2: 100                   # X_body_right (computed)
    y2: 70                    # Y_body_bottom (computed)
  name_text:
    x: 60
    y: 10
  pins:
    IN:
      connection: [10, 30]    # [X_pin_left, pin_y] — the "hot" point for wiring
      box_center: [10, 30]
      direction: in
    OUT:
      connection: [110, 30]   # [X_pin_right, pin_y]
      box_center: [110, 30]
      direction: out
    VDD,VSS:
      connection: [10, 60]
      box_center: [10, 60]
      direction: in

# K{} template fields (what gets placed in the xschem K{} global block)
xschem_globals:
  type: subcircuit
  format: "@spiceprefix@name @pinlist VDD VSS @symname"
  template: "name=X1 spiceprefix=X VDD=VDD VSS=VSS"
  extra: "VDD VSS"
  schematic: ../sch/TST_CELLNAME.sch
```

The `symbol.pins.<name>.connection` coordinates are in the **symbol's local coordinate
system** (the coordinates written into the `.sym` file). When the symbol is placed at
`(x_sym, y_sym)` in a schematic, the wire connection point in schematic space is
`(x_sym + connection[0], y_sym + connection[1])`.

---

## Code Architecture

### `get_tst.py` — Entry Point

```
usage: get_tst.py --new <cell_name> [--supply digital|analog|analog_io]
                  [--in NAME[NBITS],...] [--out NAME[NBITS],...]
       get_tst.py <yaml_file>
```

- `--new`: builds the YAML from the command-line pin spec, then generates sym and sch
- with a YAML argument: reads existing YAML, regenerates sym and sch
- After generating files, launches xschem and shows the interactive review dialog (see below)

### `lib/tst_templates.py` — xschem String Templates

Uses `string.Template` for all xschem record types.  Templates are defined as module-level
string constants identical in style to the cnvrtViewDrw `templates.py` but scoped to
what TST_ generation needs:

```python
from string import Template

setTmpl = lambda tmpl, dct: Template(tmpl).substitute(dct)

header = 'v {xschem version=3.1.0 file_version=1.2}\nS {}\nV {}\nE {}\n'

k_block = '''K {
type=${type}
format="${format}"
template="${template}"
extra="${extra}"
schematic=${schematic}
}
'''

body_rect  = 'B 4 ${x1} ${y1} ${x2} ${y2} {fill=false}\n'
pin_box    = 'B 5 ${bx1} ${by1} ${bx2} ${by2} {name=${name} dir=${dir} pinnumb=${num}}\n'
pin_stub   = 'L 4 ${x1} ${y1} ${x2} ${y2} {}\n'
pin_label  = 'T {${name}} ${x} ${y} 0 ${flip} 0.2 0.2 {vcenter=true font=Monospace layer=4}\n'
name_label = 'T {${name}} ${x} ${y} 0 0 0.3 0.3 {hcenter=true font=Monospace layer=4}\n'
component  = 'C {${sym}} ${x} ${y} ${rot} ${flip} {${attrs}}\n'
```

### `lib/sym_geometry.py` — Layout Calculations

Key functions:

```python
def snap10(x) -> int:
    """Round x up to the nearest multiple of 10."""
    return int((x + 9) // 10) * 10

def pin_display_name(pin: dict) -> str:
    """Return 'NAME' or 'NAME[N-1:0]' depending on nbits."""

def compute_geometry(inputs, outputs) -> dict:
    """Return body bounds, pin y-coordinates, X_body_right, supply_y."""

def compute_sch_sym_x(max_in_chars: int) -> int:
    """Return x_sym offset for schematic placement."""
```

### `lib/sym_gen.py` — Symbol Generator

```python
def generate_sym(descriptor: dict) -> str:
    """Generate complete .sym file content from a descriptor dict.
    Returns the string to write to TST_CELLNAME.sym."""
```

Steps:
1. Write header
2. Write K{} block
3. Write body rectangle (layer 4)
4. Write symbol name text
5. For each input pin: write pin_box + pin_stub + pin_label
6. For each output pin: write pin_box + pin_stub + pin_label
7. Write supply bus pin: pin_box + pin_stub + pin_label

### `lib/sch_gen.py` — Schematic Generator

```python
def generate_sch(descriptor: dict) -> str:
    """Generate complete .sch file content from a descriptor dict."""
```

Steps:
1. Write header
2. Write TST_ symbol component instance at computed position
3. For each input pin: write ipin.sym component at (x_sym + connection_x, y_sym + connection_y)
4. For each output pin: write opin.sym component at same strategy
5. Write supply ipin.sym at supply connection point

---

## Interactive Generation Workflow

After `get_tst.py` writes the `.sym`, `.sch`, and `.yml` files it immediately:

1. **Opens xschem** with the generated `.sch` file as a subprocess
   (`xschem TstSchems/sch/TST_<CELL>.sch`).

2. **Shows a PySide6 dialog** with the message:

   > "Top level generated. Edit the schematic in xschem to make desired
   > changes. When finished, click **Done — Note Changes** and edits will
   > be noted and persisted, or click **No Changes** to accept as generated.
   > *(Default — Enter key: No Changes)*"

3. **Button behavior:**
   - **Done — Note Changes** — signals that the user edited the files in
     xschem. The script compares file hashes before and after; if either
     `.sym` or `.sch` changed on disk it reports which files were modified.
   - **No Changes** *(default, activated by the Enter key)* — accepts the
     generated files as-is and exits without checking for changes.

4. **File persistence and YAML sync:** xschem saves edits to disk directly
   when the user presses Ctrl+S inside xschem. After either dialog button is
   clicked, `get_tst.py` compares MD5 hashes of the `.sym` and `.sch` files
   against what was originally generated. If either file changed, the script
   re-parses both files (`lib/sym_parser.py`) and rewrites the YAML descriptor
   so it always reflects the actual on-disk state of the symbol and schematic.
   The YAML is therefore always in sync with the files after every run.

---

## Generation Algorithm (Step-by-Step)

### From `--new` command line

1. Parse `--in` and `--out` pin specs (format: `NAME` or `NAME(NBITS)`)
2. Determine supply names from `--supply` type
3. Assign pin numbers: inputs 0..N_in-1, outputs N_in..N_in+N_out-1, supply last
4. Call `compute_geometry()` → body bounds, pin positions, symbol origin offsets
5. Build descriptor dict matching the YAML schema above
6. Call `generate_sym(descriptor)` → write `TstSchems/sym/TST_CELL.sym`
7. Call `generate_sch(descriptor)` → write `TstSchems/sch/TST_CELL.sch`
8. Write descriptor to `TstSchems/yaml/TST_CELL.yml` (ruyaml if available, else PyYAML)
9. Launch xschem and show the interactive review dialog (see Interactive Generation Workflow)

### From existing YAML

1. Load YAML → descriptor dict (validate required keys)
2. Re-run geometry computation (override stored geometry or use stored)
3. Generate sym and sch (overwrite if files exist)

---

## Consistency Checker (`check_tst.py`)

For each existing `TST_*.sym` file:

1. Parse the raw `.sym` file to extract:
   - K{} block attributes
   - Pin boxes (layer 5) — name, dir, pinnumb, center coordinates
   - Body rectangle (layer 4, no pin attrs) — bounds
   - Text records — content, position
2. Compare against the conventions:
   - Inputs on left side (`x_box_center == X_pin_left`)
   - Outputs on right side (`x_box_center == X_pin_right`)
   - Supply pin is last (highest pinnumb) and on left side
   - Pin spacing is exactly 10 units
   - Body is layer 4 with `fill=false`
   - Name text is above body (text y < body y1)
   - Corresponding `.sch` file exists
3. Report discrepancies; suggest corrective generation command

---

## Design Decisions and Rationale

**Why `ipin.sym`/`opin.sym` in the schematic rather than `lab_pin.sym`?**  
`ipin.sym` and `opin.sym` create named port declarations that make the schematic usable
as a hierarchical block if ever needed. `lab_pin.sym` creates only a net label/probe
and does not establish a port. For testbenches that will be netlisted to SPICE by ngspice,
either works; using `ipin`/`opin` is more informative and forward-compatible.

**Why a single VDD,VSS bus pin rather than separate VDD and VSS pins?**  
A single bus pin at the bottom-left keeps the symbol compact and visually clean.
xschem and ngspice both support bus notation and bit-blasting (the comma-separated
`VDD,VSS` name is bit-blasted to separate VDD and VSS nets in the SPICE subcircuit port
list via the `extra=` and `format=` attributes in the K{} block).

**Why not reuse cnvrtViewDrw code directly?**  
That project has many dependencies (`lib/glbls.py`, `lib/glblsStore.py`, `inputspec.py`,
various state globals) specific to Viewdraw conversion. Reusing it would complicate
deployment. The xschem file format is simple enough that a clean, minimal re-implementation
is preferable. The template strings and geometry patterns are informed by that project for
visual consistency.

**Pin order: inputs → outputs → supply**  
This is the convention established in the existing cnvrtViewDrw-generated symbols for
digital cells (e.g., `nor1_3x1.sym`). It places the supply pin last so its `pinnumb` is
easy to predict, and keeps it visually separated at the bottom-left.

**Grid snap of 10 units for all coordinates**  
This is xschem's default snap interval. Using it everywhere ensures all symbols align
correctly when placed in schematics.

---

## Example: TST_INV

**Spec:** 1-input, 1-output digital inverter, supply = VDD/VSS

**Computed geometry:**
- input: `IN` (1 bit), output: `OUT` (1 bit)
- body_width = max(60, snap10(2*5) + snap10(3*5) + 20) = max(60, 10+20+20) = 60
- n_left = 2 (IN + supply), n_right = 1 (OUT), n_rows = 3
- body_height = 30, Y_body_bottom = 50
- X_body_right = 80, X_pin_right = 90
- IN: y=30, OUT: y=30, VDD,VSS: y=40

**Resulting TST_INV.sym:**
```
v {xschem version=3.1.0 file_version=1.2}
S {}
V {}
E {}
K {
type=subcircuit
format="@spiceprefix@name @pinlist VDD VSS @symname"
template="name=X1 spiceprefix=X VDD=VDD VSS=VSS"
extra="VDD VSS"
schematic=../sch/TST_INV.sch
}
B 4 20 20 80 50 {fill=false}
T {TST_INV} 50 10 0 0 0.3 0.3 {hcenter=true font=Monospace layer=4}
B 5 7.5 27.5 12.5 32.5 {name=IN dir=in pinnumb=0}
L 4 10 30 20 30 {}
T {IN} 20 30 0 0 0.2 0.2 {vcenter=true font=Monospace layer=4}
B 5 87.5 27.5 92.5 32.5 {name=OUT dir=out pinnumb=1}
L 4 90 30 80 30 {}
T {OUT} 80 30 0 1 0.2 0.2 {vcenter=true font=Monospace layer=4}
B 5 7.5 37.5 12.5 42.5 {name=VDD,VSS dir=in pinnumb=2}
L 4 10 40 20 40 {}
T {VDD,VSS} 20 40 0 0 0.2 0.2 {vcenter=true font=Monospace layer=4}
```

**Resulting TST_INV.sch (sym placed at x_sym=40, y_sym=20):**
```
v {xschem version=3.1.0 file_version=1.2}
S {}
V {}
E {}
C {../sym/TST_INV.sym} 40 20 0 0 {name=X1 spiceprefix=X VDD=VDD VSS=VSS}
C {custom_devs/ipin.sym}  50 50 0 0 {name=p0 lab=IN}
C {custom_devs/opin.sym} 130 50 0 0 {name=p1 lab=OUT}
C {custom_devs/ipin.sym}  50 60 0 0 {name=p2 lab=VDD,VSS}
```
(coordinates: p0 at x_sym+X_pin_left=40+10=50, y_sym+30=50; p1 at x_sym+X_pin_right=40+90=130, etc.)

---

## Future Extensions

This initial version generates testbench shells for single DUTs. Planned extensions:
- Automatic wiring from input stimulus sources to the TST_ symbol input ports
- Multiple DUT support in one schematic
- Parameterized supply voltages in the template
- Batch generation from a library YAML manifest
- LVS consistency check between TST_ schematic subcircuit and the target cell SPICE model
