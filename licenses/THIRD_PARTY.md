# Third-party software and credits

This file is written by `tools/third_party.py` from the licence register `licenses/requirements.yaml`: do not edit it by
hand. DigRepo's own work is under Apache-2.0, and `std28_lib/` under LPPL-1.3c with required renaming (`LICENSE`,
`REUSE.toml`). The full licence texts are in `LICENSES/`.

## Third-party code included in DigRepo

These files are not ours. They keep their authors' copyright and licence.

### PLY (Python Lex-Yacc), version 2022_01_02, used by the Verilog parser

- Files: `verilogparse/ply/ (__init__.py, lex.py, yacc.py)`
- Copyright: David M. Beazley (Dabeaz LLC), 2001-2022
- Licence: BSD-3-Clause (full text in `LICENSES/`)

### Pyverilog 1.3.0, a Verilog parser and code generator; our copy has diverged (modified)

- Files: `verilogparse/pyverilog/`
- Copyright: Shinya Takamaeda-Yamazaki and contributors, 2013-2015
- Licence: Apache-2.0 (full text in `LICENSES/`)

### the Verilog grammar example from pyparsing, on which our parsers are based

- Files: `verilogparse/verilog_parse.py, verilogparse/pyverilog_parse.py`
- Copyright: Paul T. McGuire, 2004-2011
- Licence: MIT (full text in `LICENSES/`)

### symbols of std28_lib whose drawing is copied from Xschem's own library

- Files: `std28_lib/custom_devs/ (bsource, cccs_smsh, lab1_pin, lab1_wire, cccs, code, iopin, ipin, lab_pin, lab_wire, opin, title, vcvs, verilog_preprocessor, verilog_timescale, vsource)`
- Copyright: Stefan Frederik Schippers, 1998-2026
- Licence: GPL-2.0-or-later (full text in `LICENSES/`)

## Our changes to Xschem

Patches to Xschem's own source code. Because they change GPL code, they are under the GPL.

| Files | What | Licence |
|---|---|---|
| `verilogparse/xschem_patches/*.patch (4, plus 2 superseded)` | our patches to xschem's source code | GPL-2.0-or-later (a change to GPL code is under the GPL when distributed) |

## Programs DigRepo uses but does not include

Each user installs these separately; DigRepo runs them as separate programs and does not copy their code.

| Program | Licence |
|---|---|
| Xschem (schematic editor) | GPL-2.0-or-later |
| Icarus Verilog (iverilog, vvp) | GPL-2.0-or-later |
| PySide6 6.11.1 (Qt for Python) and the Qt libraries in its wheels | LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only (we use it under LGPL-3.0) |
| NgSpice | BSD-3-Clause (mostly; some parts other licences) |
| OpenVAF | GPL-3.0 |
| GTKWave | GPL-2.0-or-later |

## Python packages installed with pip

Listed in `requirements.txt` and installed from PyPI by each user; none is copied into DigRepo.

| Package | Licence |
|---|---|
| numpy | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 |
| scipy | BSD-3-Clause |
| PyYAML | MIT |
| ruyaml | MIT |
| pillow | MIT-CMU |
| matplotlib | PSF-based (matplotlib licence) |
| pyqtgraph | MIT |
| pyvcd | MIT |
| dill | BSD-3-Clause |
| Jinja2 | BSD-3-Clause |
| cryptography | Apache-2.0 OR BSD-3-Clause |
| PyJWT | MIT |
| pbkdf2 | MIT |
| python-dateutil | Apache-2.0 OR BSD-3-Clause |
| pyparsing | MIT |
| PySide6 | LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only |
| Cython | Apache-2.0 |

## Symbols of Xschem's own library named in our schematics

307 of our schematics place symbols from Xschem's own library (`devices/`). These symbols are not copied into
DigRepo: Xschem finds them in each user's own Xschem installation (`xschem/xschemrc.tmpl` adds
`${XSCHEM_SHAREDIR}/xschem_library/devices` to the library path).

| Symbol | Placements |
|---|---|
| `devices/ipin.sym` | 1286 |
| `devices/opin.sym` | 484 |
| `devices/title.sym` | 300 |
| `devices/iopin.sym` | 63 |
| `devices/vcvs.sym` | 4 |
| `devices/vsource.sym` | 3 |
| `devices/cccs.sym` | 1 |
