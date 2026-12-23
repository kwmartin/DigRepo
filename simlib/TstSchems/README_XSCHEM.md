# README_XSCHEM — TST_ Symbol and Schematic Generator

Documents the calling flow, file roles, coordinate system, and all
layout constants used by the generator so future refactors can reproduce
or adjust the current visual style.

---

## 1. Calling Flow

```
get_tst.py --from-sym <cell.sym>
    │
    ├─ build_descriptor_from_source_sym()
    │       Parse source .sym for pins (B5 records → cx, cy, dir)
    │       Detect supply type from K{} extra= (VDD VSS → digital, etc.)
    │       Store source pin map in descriptor['source']['pins']
    │       → descriptor dict
    │
    ├─ generate_files(descriptor)
    │       Inject descriptor['_dut_sym_sch_path']
    │         = relpath(source sym, TstSchems/sch/)
    │         (avoids self-referential recursion in the netlist)
    │       │
    │       ├─ generate_sym(descriptor)  → lib/sym_gen.py
    │       │       Writes TstSchems/sym/TST_<CELL>.sym
    │       │
    │       ├─ generate_sch(descriptor)  → lib/sch_gen.py
    │       │       Writes TstSchems/sch/TST_<CELL>.sch
    │       │
    │       └─ write_yaml(descriptor)
    │               Writes TstSchems/yaml/TST_<CELL>.yml
    │               (_dut_sym_sch_path removed before writing)
    │
    └─ launch_and_sync(descriptor, ...)
            Launch xschem from sch/ as cwd (required — xschem resolves
            paths relative to its working directory, not the .sch file)
            Show PySide6 dialog (WindowStaysOnTopHint; Enter = No Changes)
            │
            ├─ [user edits in xschem, saves, clicks "Done"]
            │       Detect changed files by MD5 hash comparison
            │       parse_sym_file() + parse_sch_sym_origin()
            │       rebuild_descriptor_from_sym() — updates YAML in-place
            │       write_yaml()
            │
            └─ Auto-launch run_sim_ui.py <TST_NAME>
```

### Other entry points

```bash
# From an explicit pin list (no source sym):
vy TstSchems/get_tst.py --new MYCELL --in A,B,CLK --out Q(4),COUT

# Re-generate from a saved YAML descriptor:
vy TstSchems/get_tst.py TstSchems/yaml/TST_MYCELL.yml
```

---

## 2. File Roles

| File | Role |
|---|---|
| `get_tst.py` | CLI entry point; orchestrates build → generate → dialog → sync |
| `lib/sym_geometry.py` | All coordinate constants; `compute_geometry()` for body/pin math |
| `lib/tst_templates.py` | xschem record templates as `string.Template` strings |
| `lib/sym_gen.py` | Writes the TST_ `.sym` file |
| `lib/sch_gen.py` | Writes the TST_ `.sch` file |
| `lib/sym_parser.py` | Reads `.sym` / `.sch` back; rebuilds descriptor after user edits |

---

## 3. xschem File Format Basics

xschem `.sym` / `.sch` files are line-oriented text. Record types used:

| Record | Meaning |
|---|---|
| `v {…}` | File header (version) |
| `K {…}` | Symbol properties (type, format, template, extra, schematic) |
| `B 4 x1 y1 x2 y2 {…}` | Layer-4 (green) graphic — body rectangle or pin stub box |
| `B 5 x1 y1 x2 y2 {name=… dir=… pinnumb=…}` | Layer-5 (red) pin connection box |
| `L 4 x1 y1 x2 y2 {}` | Layer-4 line — pin stub |
| `T {text} x y rot flip sx sy {opts}` | Text label |
| `N x1 y1 x2 y2 {lab=…}` | Wire (schematic only) |
| `C {path/to.sym} x y rot flip {attrs}` | Component instance (schematic only) |

**K{} first-line rule**: The first attribute must be on the same line as
the opening brace, i.e. `K {type=subcircuit\n…}`. A bare `K {\n` leaves
a blank first line in xschem's property editor.

**Pin box center**: xschem's electrical connection point is the center of
the B5 box. Pin boxes are ±2.5 units around the pin center, so a pin at
`(cx, cy)` has `B 5 cx-2.5 cy-2.5 cx+2.5 cy+2.5`.

**Coordinate system**: Y increases downward. The snap grid is 10 units;
the default display grid is 20 units (two snaps). All placement should
be on 10-unit boundaries.

---

## 4. Symbol Layout (`lib/sym_geometry.py` + `lib/sym_gen.py`)

### Constants

```python
# sym_geometry.py
X_PIN_LEFT   = 10    # x of input pin boxes / stub endpoints (left edge)
X_BODY_LEFT  = 20    # x of body rectangle left edge / pin stub right end
Y_NAME_TEXT  = 10    # y of cell name label (above body top)
Y_BODY_TOP   = 20    # y of body rectangle top edge
Y_FIRST_PIN  = 30    # y of first input pin (and first output pin)
Y_PIN_SPACING = 20   # vertical step between consecutive pins (2 snaps)
STUB_LENGTH  = 10    # length of pin stub line from body edge to pin box
MIN_BODY_W   = 60    # minimum body width
CHAR_WIDTH   = 5     # pixels-per-character used to size body width
```

### Body width formula

```
body_width = max(MIN_BODY_W,
                 snap10((max_in_chars + 1) * CHAR_WIDTH) +
                 snap10((max_out_chars + 1) * CHAR_WIDTH) + 20)
x_body_right = X_BODY_LEFT + body_width
x_pin_right  = x_body_right + STUB_LENGTH
```

### Body height formula

```
n_rows      = max(n_inputs + 1, n_outputs) + 1   # +1 for supply on left
body_height = n_rows * Y_PIN_SPACING
y_body_bottom = Y_BODY_TOP + body_height
```

### Pin placement

- **Input pins**: y = `Y_FIRST_PIN + i * Y_PIN_SPACING`, x_box = `X_PIN_LEFT`,
  stub from `X_PIN_LEFT` → `X_BODY_LEFT`, label at `X_BODY_LEFT` flip=0
- **Output pins**: same y formula, x_box = `x_pin_right`,
  stub from `x_pin_right` → `x_body_right`, label at `x_body_right` flip=1
- **Supply pin**: y = `Y_FIRST_PIN + n_inputs * Y_PIN_SPACING` (below last input,
  left side), label text = comma-joined supply net names e.g. `VDD,VSS`

### Text sizes in generated .sym

```
# tst_templates.py
PIN_LABEL  = 'T {…} … 0 ${flip} 0.2 0.2 {vcenter=true font=Monospace layer=4}'
NAME_LABEL = 'T {…} … 0 0        0.2 0.2 {hcenter=true font=Monospace layer=4}'
```

Both use **0.2 × 0.2** size. This was chosen to avoid label overlap at
the 20-unit pin spacing. (0.3 × 0.3 was too large and caused the symbol
name to approach the body rectangle at Y_NAME_TEXT=10 / Y_BODY_TOP=20.)

### Text sizes in device symbols (`~/.xschem/xschem_library/devices/`)

These are hand-edited personal library files (not system packages):

| Symbol | Text size |
|---|---|
| `ipin.sym` | 0.25 × 0.25 |
| `opin.sym` | 0.25 × 0.25 |
| `lab_pin.sym` | 0.25 × 0.25 |
| `lab_pin2.sym` | 0.175 × 0.175 (bus labels stay compact) |

---

## 5. Schematic Layout (`lib/sch_gen.py`)

The schematic has two visual sections side by side.

### Layout constants

```python
# ── Left section: port declarations ──────────────────────────────────────────
_X_IPIN     = 80    # ipin.sym x for inputs; lab_pin.sym x for supply stub
_LEFT_STUB  = 20    # wire stub length (same for inputs and outputs)
_X_LAB      = 100   # lab_pin.sym x (flip=1) right end of input stubs
_X_OUT_IPIN = 70    # lab_pin.sym x (flip=0) for output rows (10 left of inputs)
_X_OUT_LAB  = 90    # opin.sym x for output rows
_LY_START   = 40    # y of supply (topmost) row
_LY_SPACE   = 20    # vertical row spacing (one grid snap)

# ── Right section: DUT symbol ─────────────────────────────────────────────────
_X_SYM     = 240    # DUT symbol origin x
_Y_SYM     = 50     # DUT symbol origin y
_IN_STUB   = 20     # stub from lab_pin to DUT input pin (left side)
_OUT_STUB  = 20     # stub from DUT output pin to lab_pin (right side)
```

### Left section build order

```
y = _LY_START (= 40)

Supply row:   ipin at (_X_IPIN, y)  →  wire  →  lab_pin2 at (_X_LAB, y)  ; y += 20
Input rows:   ipin at (_X_IPIN, y)  →  wire  →  lab_pin  at (_X_LAB, y)  ; y += 20  (×N)
              [one extra y += 20 gap here]
Output rows:  lab_pin at (_X_OUT_IPIN, y)  →  wire  →  opin at (_X_OUT_LAB, y) ; y += 20 (×M)
```

The **40-unit gap** between the last input and first output (= 2 × 20)
arises because the loop already advances y by 20 after each input, then
one additional `y += _LY_SPACE` is applied before the output loop.

Why outputs use different x (`_X_OUT_IPIN=70`, `_X_OUT_LAB=90`) while
inputs use (`_X_IPIN=80`, `_X_LAB=100`): the opin arrow tip extends
slightly right of `_X_OUT_LAB`, and the ipin body extends slightly left
of `_X_IPIN`. Shifting outputs 10 units left aligns the visible text
left-edges of input labels and output labels at roughly the same x.

### Right section: DUT pin connections

Pin coordinates in the right section come from `descriptor['source']['pins']`,
which holds the B5 box-center positions parsed from the actual DUT `.sym`
file. Each connection point:

```
schematic_x = _X_SYM + pin['cx']
schematic_y = _Y_SYM + pin['cy']
```

**Input side** (lab_pin left of DUT): lab_pin placed at `(pin_x - _IN_STUB, pin_y)`,
wire runs from there to `(pin_x, pin_y)`.

**Output side** (lab_pin right of DUT, flip=1): wire runs from `(pin_x, pin_y)`
to `(pin_x + _OUT_STUB, pin_y)`, lab_pin placed at the far end.

### DUT instance attrs

```
C {path/to/JKR_4X2.sym} 240 50 0 0 {name=1}
```

`name=1` (not `name=X1`) is required. The symbol's `format=` string
already contains `@spiceprefix` which expands to `X`, so the SPICE
instance name becomes `X1`. Using `name=X1` would produce `XX1`.

### Recursion avoidance

The schematic uses the **actual DUT** symbol (e.g. `JKR_4X2.sym`), not
`TST_JKR_4X2.sym`. The relative path to the DUT is injected via the
transient key `_dut_sym_sch_path` and removed before the YAML is written.
If the schematic pointed at the TST_ symbol, xschem would expand the
`.sch` reference inside it and instantiate the DUT a second time, producing
duplicate subcircuit instances in the netlist.

---

## 6. K{} Block Format

```
K {type=subcircuit
format="@spiceprefix@name @pinlist VDD VSS @symname"
template="name=X1 spiceprefix=X VDD=VDD VSS=VSS"
extra="VDD VSS"
schematic=../sch/TST_MYCELL.sch
}
```

- `extra=` lists supply nets that are excluded from `@pinlist` (they appear
  explicitly in `format=` instead so they come after all signal pins).
- `schematic=` points to the `.sch` file; xschem opens it when the user
  presses `e` to descend into the symbol.
- Supply type is auto-detected from the `extra=` set:
  `{VDD, VSS}` → digital; `{VDDA, VSSA}` → analog;
  `{VDDH, VDDA, VSSA}` → analog_io.

---

## 7. Post-Edit YAML Sync

After the user edits the generated files in xschem and clicks "Done",
the generator compares MD5 hashes of `.sym` and `.sch` to detect changes.
If changed:

1. `parse_sym_file()` — re-reads K{}, B5 pin boxes, B4 body rect, name text
2. `parse_sch_sym_origin()` — finds `C {…TST_NAME.sym} x y …` to get schematic placement
3. `rebuild_descriptor_from_sym()` — updates `descriptor` in-place with
   real geometry from disk, then `write_yaml()` persists it

This keeps the YAML authoritative without requiring the user to manually
maintain it alongside the xschem files.
