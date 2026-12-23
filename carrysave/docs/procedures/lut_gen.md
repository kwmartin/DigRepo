# Look-up table generator: 16 words of 20 or 24 bits (procedure lut-gen)

Makes the xschem cells of a fixed look-up table from a YAML file. First used 2026-12-15 for the X0 and Y0 start values of
the Cordic (`/home/Dropbox/programming/Swift/TwosCmplt/Examples/Cordic3/Cordic3.swift`; Python model
`models/cordic/butterfly_model.py`). Plan:
`~/.claude/plans/i-m-working-on-implementing-joyful-pie-of-254f9d1c-cd2e-4e5f-9b46-917e6af05d29.md`.
Run from the CarrySave root; `vy` is `/home/Dropbox/programming/Python/lib/venv312/bin/python3`.

## 1. Rules

1. **Generated cells are not edited by hand.** Change the YAML or the template and generate again.
2. **Entry n of the table is on `OUT<n>_`**, so select SL = n reads entry n (KM_MX_16X20 passes D[SL]), as in both models.
3. **Nothing is installed unless every check of section 4 passes.** An existing cell that differs needs `--replace`; look at
   the difference and commit the old cell first.
4. A word cell is named by its value, `WRD_` + 5 hex digits (20 bits) or `WRD24_` + 6 hex digits (24 bits), and is shared by
   all tables. Any other width also goes in the name.
5. The width of a table is `bits:` in its YAML; the widths there are templates for are `widths:` in `tools/lut_gen.yaml`.

## 2. Commands

| Command | Does |
|---|---|
| `vy tools/lut_gen.py import FILE.dat --name X0 --out luts/cordic3_x0.yaml` | `.dat` file (one hex value a line, entry 0 first) to a table YAML; `--bits 24` for 24 bits (20 if not given) |
| `vy tools/lut_gen.py make luts/A.yaml [luts/B.yaml ...]` | makes and checks the cells in a new folder `out/lut_gen/<stamp>/`; installs nothing |
| the same with `--install [--replace]` | then copies them to std28_lib |
| `vy tools/lut_check.py out/lut_gen/<stamp> luts/A.yaml ...` | the checks alone |
| `vy tools/lut_gen.py templates` | remakes the templates from the designer's drawings |

A new application needs a new `.dat` file, `import` with a new `--name`, and `make`.

Tables made so far:

| Tables | `.dat` files | Use |
|---|---|---|
| X0, Y0 | `/home/Dropbox/programming/Swift/TwosCmplt/Examples/Resources/Xtable.dat`, `Ytable.dat` | Cordic with 14 butterflies: cos, sin at the start of each slice |
| X0C, Y0C (C = centre; 2026-12-16) | `luts/cordic_r16_x0.dat`, `luts/cordic_r16_y0.dat` | two-stage rotation (`docs/radix16_model.md`): cos, sin at the middle of each slice, amplitude as in `tables()` of `models/cordic/radix16_model.py` |
| X0C24, Y0C24 (2026-12-17) | `luts/cordic_r16b_x0.dat`, `luts/cordic_r16b_y0.dat` | the same for the 24-bit generator (`docs/radix16b_model.md`), 23 fraction bits: `tables()` of `models/cordic/radix16b_model.py` |

The `.dat` files of X0C and Y0C are written from the model itself, with its chosen widths:

```
vy -c "
import sys; sys.path.insert(0, 'models/cordic')
import radix16_model as m
for n, t in zip('xy', m.tables(m.CFG['chosen']['tab'], m.CFG['chosen']['drop'])):
    open(f'luts/cordic_r16_{n}0.dat', 'w').write(''.join(f'0x{v:05x}\n' for v in t.tolist()))
"
```

Those of X0C24 and Y0C24 the same way, with `import radix16b_model as m`, `m.tables()` without arguments, the names
`cordic_r16b_{n}0.dat` and 6 hex digits (`06x`).

## 3. What is made

For the table named `<name>`:

| Cell | Library | Contents |
|---|---|---|
| `WRD_<hex>` | rom16_lib | 20 tie cells: TI_HI (output tied high) where the bit is 1, TI_LO (tied low) where it is 0 |
| `COEFFS_<name>` | rom16_lib | 16 words, outputs `OUT15_[19:0]` ... `OUT0_[19:0]` |
| `LOOK_UP_<name>` | km_lib | COEFFS_<name>, the multiplexer KM_MX_16X20 and the register KM_RGE20; `O[19:0]` is the register's output. One clock of delay from SL to O |

The templates `tools/lut_templates/*.tmpl` (filled with `setTmplt`) come from the designer's WRD_0X20, COEFFS_X0 and LOOK_UP
at std28_lib commit 510f9be3. Every change made to those drawings is listed in `tools/lut_gen.yaml`, section `templates`;
its `symbols` list puts std28_lib's own symbols (`custom_devs/`) in place of xschem's (`devices/`) that those drawings had.
To change a drawing: draw and commit it, set `commit:` there, run `templates`, then `make`.

A 24-bit table has `WRD24_<hex>` with 24 tie cells, `[23:0]` for `[19:0]`, KM_MX_16X24 and KM_RGE24. Its templates,
`tools/lut_templates/24/*.tmpl`, are made by the same `templates` command from the 20-bit ones, by the replacements listed in
`tools/lut_gen.yaml`, section `wide`; a change to the designer's drawings therefore reaches both widths.

The output of a 20-bit table is 20 bits (designer, 2026-12-15; it was 22, bits 21 and 20 tied low). If tied bits are needed again, use one
TI_LO per bit, not an array: xschem's Verilog netlist drops a power pin on arrays of cells that are not listed in
verilogParse `lib/verilog_fixups.yml`.

## 4. Checks (`tools/lut_check.py`)

The expected values are read from the `.dat` file named in the YAML (`source:`), not from the generator.

1. SPICE netlist of COEFFS_<name>: every output bit is traced to its tie cell; 16 of 16 words must be equal.
2. iVerilog: the 16 outputs of COEFFS_<name>, then LOOK_UP_<name> for 48 clock periods of 2000 ps (SL up, down, then
   mixed); 64 comparisons, 0 wrong.

Result 2026-12-15, X0 and Y0: all passed, in the run folder and again on the installed cells. With one bit of WRD_FFD56
changed on purpose, both checks failed, as they should. Also checked once: the word template filled with 0 equals WRD_0X20
byte for byte, and the generated WRD_FFD56 has the same 20 tie cells as the hand-made one.

Result 2026-12-17, X0C24 and Y0C24: all passed in the run folder. With bit 0 of WRD24_7FF5FE changed on purpose, both checks
failed.

Not covered: timing, and the transistor level.

## 5. Limits

- Only 20 or 24 bits and 16 entries. Another width needs an entry in `widths:`, `names: word:` and `wide:` of
  `tools/lut_gen.yaml`, and a multiplexer and register of that width.
- `tools/sym_pinnumber.py --check` proposes to move ports and to widen the word symbol; the cells keep the designer's layout.
