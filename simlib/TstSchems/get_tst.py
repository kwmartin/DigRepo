#!/usr/bin/env python3
"""
get_tst.py — generate TST_<CELL> xschem symbol and top-level schematic.

Usage:
    get_tst.py --from-sym <cell.sym>  [--supply digital|analog|analog_io]
    get_tst.py --new <CELL> [--supply digital|analog|analog_io]
               [--in NAME[NBITS],...]  [--out NAME[NBITS],...]
    get_tst.py <yaml_file>

Pin spec format for --new: NAME or NAME(NBITS), comma-separated.
  Example: --in A,B,CLK  --out Q(4),COUT
"""
import argparse
import hashlib
import os
import re
import subprocess
import sys

# ── venv path for ruyaml ──────────────────────────────────────────────────────
_VENV = '/home/Dropbox/programming/Python/lib/venv312/lib/python3.12/site-packages'
if _VENV not in sys.path:
    sys.path.insert(0, _VENV)

HERE   = os.path.dirname(os.path.abspath(__file__))
SYM_DIR  = os.path.join(HERE, 'sym')
SCH_DIR  = os.path.join(HERE, 'sch')
YAML_DIR = os.path.join(HERE, 'yaml')

sys.path.insert(0, HERE)
from lib.sym_geometry import compute_geometry, pin_display_name
from lib.sym_gen import generate_sym, SUPPLY_NAMES, SUPPLY_EXTRA
from lib.sch_gen import generate_sch

# ── YAML helpers ──────────────────────────────────────────────────────────────

try:
    from ruyaml import YAML as _RYAML
    _ry = _RYAML()
    _ry.default_flow_style = False

    def _write_yaml(path, data):
        with open(path, 'w') as f:
            _ry.dump(data, f)
except ImportError:
    _ry = None

import yaml as _pyyaml

def _read_yaml(path):
    with open(path) as f:
        return _pyyaml.safe_load(f)


def _write_yaml_plain(path, data):
    with open(path, 'w') as f:
        _pyyaml.dump(data, f, default_flow_style=False, sort_keys=False)

write_yaml = _write_yaml if _ry else _write_yaml_plain


# ── Pin spec parser ───────────────────────────────────────────────────────────

_PIN_RE = re.compile(r'^([A-Za-z_][A-Za-z0-9_]*)(?:\((\d+)\))?$')

def _parse_pin_spec(spec_str):
    pins = []
    for token in spec_str.split(','):
        token = token.strip()
        if not token:
            continue
        m = _PIN_RE.match(token)
        if not m:
            raise ValueError(f"Invalid pin spec: {token!r}  (expected NAME or NAME(NBITS))")
        pins.append({'name': m.group(1), 'nbits': int(m.group(2) or 1)})
    return pins


# ── Descriptor builder from existing .sym file ───────────────────────────────

_SUPPLY_FROM_EXTRA = {
    frozenset({'VDD', 'VSS'}):           'digital',
    frozenset({'VDDA', 'VSSA'}):         'analog',
    frozenset({'VDDH', 'VDDA', 'VSSA'}): 'analog_io',
}

def build_descriptor_from_source_sym(sym_path, supply_type_override=None):
    """
    Read an existing xschem .sym file, extract its pins, and build a TST_
    descriptor.  The cell name is taken from the file basename (uppercased).
    Supply type is auto-detected from the K{} extra= field unless overridden.
    """
    from lib.sym_parser import parse_sym_file, _parse_pin_name

    cell_name = os.path.splitext(os.path.basename(sym_path))[0].upper()
    if cell_name.startswith('TST_'):
        cell_name = cell_name[4:]

    sym_data = parse_sym_file(sym_path)
    k    = sym_data['k_attrs']
    pins = sym_data['pins']

    extra_nets = frozenset(k.get('extra', '').split())
    supply_type = supply_type_override or _SUPPLY_FROM_EXTRA.get(extra_nets, 'digital')
    supply_raw  = SUPPLY_NAMES[supply_type]   # e.g. 'VDD,VSS'

    input_pins  = []
    output_pins = []
    for p in pins:
        if p['raw_name'] == supply_raw:
            continue                           # handled automatically by build_descriptor
        base, nb = _parse_pin_name(p['raw_name'])
        entry = {'name': base, 'nbits': nb}
        if p['dir'] == 'out':
            output_pins.append(entry)
        else:
            input_pins.append(entry)

    descriptor = build_descriptor(cell_name, supply_type, input_pins, output_pins)

    # Store source sym path and parsed pin positions so sch_gen can use the
    # real DUT symbol (avoids self-referential recursion in the netlist).
    def _to_int(v):
        i = int(v)
        return i if float(v) == float(i) else float(v)

    source_pin_map = {
        p['raw_name']: {
            'cx':  _to_int(p['cx']),
            'cy':  _to_int(p['cy']),
            'dir': p['dir'],
        }
        for p in pins
    }
    descriptor['source'] = {
        'sym_path': os.path.abspath(str(sym_path)),
        'pins':     source_pin_map,
    }
    return descriptor


# ── Descriptor builder ────────────────────────────────────────────────────────

def build_descriptor(cell_name, supply_type, input_pins, output_pins):
    """Assemble the full descriptor dict including computed geometry."""
    tst_name = f"TST_{cell_name}"
    supply_name = SUPPLY_NAMES[supply_type]
    supply_extra = SUPPLY_EXTRA[supply_type]

    n_in  = len(input_pins)
    n_out = len(output_pins)

    for i, p in enumerate(input_pins):
        p['pin_number'] = i
    for j, p in enumerate(output_pins):
        p['pin_number'] = n_in + j
    supply_pin_num = n_in + n_out

    geo   = compute_geometry(input_pins, output_pins)
    x_sym, _y_sym = 240, 50    # matches sch_gen._X_SYM / _Y_SYM

    # Build pins geometry dict
    pins_geo = {}
    for i, p in enumerate(input_pins):
        pin_y = 30 + i * 10
        dname = pin_display_name(p)
        pins_geo[dname] = {
            'connection': [10, pin_y],
            'box_center': [10, pin_y],
            'direction':  'in',
        }
    for j, p in enumerate(output_pins):
        pin_y = 30 + j * 10
        dname = pin_display_name(p)
        pins_geo[dname] = {
            'connection': [geo['x_pin_right'], pin_y],
            'box_center': [geo['x_pin_right'], pin_y],
            'direction':  'out',
        }
    supply_y = geo['supply_y']
    pins_geo[supply_name] = {
        'connection': [10, supply_y],
        'box_center': [10, supply_y],
        'direction':  'in',
    }

    fmt_str  = f"@spiceprefix@name @pinlist {supply_extra} @symname"
    tmpl_str = "name=X1 spiceprefix=X " + " ".join(
        f"{v}={v}" for v in supply_extra.split()
    )

    return {
        'name':            tst_name,
        'cell_under_test': cell_name,
        'supply_type':     supply_type,
        'pins': {
            'inputs':  input_pins,
            'outputs': output_pins,
            'supply': {
                'name':       supply_name,
                'pin_number': supply_pin_num,
            },
        },
        'symbol': {
            'body': {
                'x1': 20, 'y1': 20,
                'x2': geo['x_body_right'],
                'y2': geo['y_body_bottom'],
            },
            'name_text': {'x': geo['name_x'], 'y': 10},
            'schematic_sym_origin': {'x': x_sym, 'y': _y_sym},
            'pins': pins_geo,
        },
        'xschem_globals': {
            'type':       'subcircuit',
            'format':     fmt_str,
            'template':   tmpl_str,
            'extra':      supply_extra,
            'schematic':  f"../sch/{tst_name}.sch",
        },
    }


# ── File generation ───────────────────────────────────────────────────────────

def generate_files(descriptor):
    """Write .sym, .sch, and .yml files; return (sym_path, sch_path, yml_path)."""
    name = descriptor['name']

    sym_path  = os.path.join(SYM_DIR,  f"{name}.sym")
    sch_path  = os.path.join(SCH_DIR,  f"{name}.sch")
    yaml_path = os.path.join(YAML_DIR, f"{name}.yml")

    # Inject transient relative path for sch_gen so it can use the real DUT sym
    # rather than the TST_ sym (which would create a recursive netlist).
    src_sym_abs = descriptor.get('source', {}).get('sym_path', '')
    if src_sym_abs and os.path.exists(src_sym_abs):
        descriptor['_dut_sym_sch_path'] = os.path.relpath(src_sym_abs, SCH_DIR)

    sym_content = generate_sym(descriptor)
    sch_content = generate_sch(descriptor)

    descriptor.pop('_dut_sym_sch_path', None)   # remove transient key before YAML

    with open(sym_path, 'w') as f:
        f.write(sym_content)
    with open(sch_path, 'w') as f:
        f.write(sch_content)
    write_yaml(yaml_path, descriptor)

    print(f"Generated: {sym_path}")
    print(f"Generated: {sch_path}")
    print(f"Generated: {yaml_path}")

    return sym_path, sch_path, yaml_path


def _file_hash(path):
    if not os.path.exists(path):
        return None
    with open(path, 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()


# ── PySide6 dialog ────────────────────────────────────────────────────────────

def _show_dialog(sym_path, sch_path):
    """
    Launch xschem with sch_path, then show a dialog so the user can edit.
    Return True if user acknowledged possible changes, False for no-changes.
    """
    from PySide6.QtWidgets import (QApplication, QDialog, QLabel,
                                   QPushButton, QVBoxLayout, QHBoxLayout)
    from PySide6.QtCore import Qt, QTimer

    try:
        # Launch xschem from the sch/ directory so that relative paths like
        # ../sym/TST_*.sym resolve correctly (xschem uses cwd, not sch file dir).
        subprocess.Popen(
            ['xschem', os.path.basename(sch_path)],
            cwd=os.path.dirname(sch_path),
        )
    except FileNotFoundError:
        print("Warning: xschem not found on PATH — skipping auto-open.")

    app = QApplication.instance() or QApplication(sys.argv)

    dlg = QDialog()
    dlg.setWindowTitle("TST_ Generation Complete")
    # Keep dialog in front of the xschem window that just launched
    dlg.setWindowFlag(Qt.WindowStaysOnTopHint, True)

    msg = QLabel(
        f"<b>Top level generated:</b><br><br>"
        f"&nbsp;&nbsp;{os.path.basename(sym_path)}<br>"
        f"&nbsp;&nbsp;{os.path.basename(sch_path)}<br><br>"
        "Edit the schematic in xschem to make desired changes.<br>"
        "When finished, click <b>Done — Note Changes</b> and edits will be<br>"
        "noted and persisted, or click <b>No Changes</b> to accept as generated.<br><br>"
        "<i>Default (Enter key): No Changes</i>"
    )
    msg.setTextFormat(Qt.RichText)

    btn_done = QPushButton("Done — Note Changes")
    btn_none = QPushButton("No Changes")
    btn_none.setDefault(True)   # Enter key fires this button

    btn_done.clicked.connect(lambda: dlg.done(1))
    btn_none.clicked.connect(lambda: dlg.done(0))

    btn_row = QHBoxLayout()
    btn_row.addStretch()
    btn_row.addWidget(btn_done)
    btn_row.addWidget(btn_none)

    layout = QVBoxLayout()
    layout.addWidget(msg)
    layout.addLayout(btn_row)
    dlg.setLayout(layout)
    dlg.setMinimumWidth(420)

    # Raise and activate after the event loop starts so the dialog lands
    # above the xschem window and the Enter key is captured immediately.
    QTimer.singleShot(200, dlg.raise_)
    QTimer.singleShot(200, dlg.activateWindow)

    result = dlg.exec()   # 1 = Done, 0 = No Changes
    return bool(result)


# ── Shared post-generation flow ───────────────────────────────────────────────

def launch_and_sync(descriptor, sym_path, sch_path, yaml_path):
    """Open xschem, show dialog, re-sync YAML if files changed. Reusable entry point."""
    from lib.sym_parser import (parse_sym_file, parse_sch_sym_origin,
                                rebuild_descriptor_from_sym)

    sym_hash_before = _file_hash(sym_path)
    sch_hash_before = _file_hash(sch_path)

    changed_by_user = _show_dialog(sym_path, sch_path)

    sym_changed = _file_hash(sym_path) != sym_hash_before
    sch_changed = _file_hash(sch_path) != sch_hash_before

    if sym_changed or sch_changed:
        sym_data = parse_sym_file(sym_path)
        sch_x, sch_y = parse_sch_sym_origin(sch_path, descriptor['name'])
        rebuild_descriptor_from_sym(descriptor, sym_data, sch_x, sch_y)
        write_yaml(yaml_path, descriptor)
        changed_names = ', '.join(
            os.path.basename(p)
            for p, chg in ((sym_path, sym_changed), (sch_path, sch_changed))
            if chg
        )
        print(f"Changes detected in: {changed_names}")
        print(f"YAML updated to match: {yaml_path}")
    elif changed_by_user:
        print("No file changes detected (files match generated content).")
    else:
        print("Accepted as generated.")

    # Auto-launch simulation UI for the generated TST_ cell
    tst_name = descriptor['name']
    sim_ui = os.path.join(os.path.dirname(HERE), 'run_sim_ui.py')
    if os.path.exists(sim_ui):
        print(f"Launching: run_sim_ui.py {tst_name}")
        subprocess.Popen([sys.executable, sim_ui, tst_name])


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description='Generate TST_ xschem symbol and schematic.',
        usage=(
            '%(prog)s --from-sym CELL.sym [--supply digital|analog|analog_io]\n'
            '       %(prog)s --new CELL [--supply digital|analog|analog_io]\n'
            '                  [--in PINSPEC] [--out PINSPEC]\n'
            '       %(prog)s <yaml_file>'
        ),
    )
    parser.add_argument('--from-sym', metavar='CELL.sym', dest='from_sym',
                        help='Read pins from an existing xschem .sym file')
    parser.add_argument('--new', metavar='CELL',
                        help='Cell name; build descriptor from explicit pin spec')
    parser.add_argument('--supply', default=None,
                        choices=['digital', 'analog', 'analog_io'],
                        help='Power supply type (default: auto-detect or digital)')
    parser.add_argument('--in',  dest='inputs',  default='',
                        metavar='PINSPEC',
                        help='Input pins: NAME or NAME(NBITS), comma-separated')
    parser.add_argument('--out', dest='outputs', default='',
                        metavar='PINSPEC',
                        help='Output pins: NAME or NAME(NBITS), comma-separated')
    parser.add_argument('yaml_file', nargs='?',
                        help='Existing YAML descriptor to regenerate from')

    args = parser.parse_args()

    if args.from_sym:
        descriptor = build_descriptor_from_source_sym(
            args.from_sym, supply_type_override=args.supply
        )
    elif args.new:
        input_pins  = _parse_pin_spec(args.inputs)  if args.inputs  else []
        output_pins = _parse_pin_spec(args.outputs) if args.outputs else []
        descriptor  = build_descriptor(args.new, args.supply or 'digital',
                                       input_pins, output_pins)
    elif args.yaml_file:
        descriptor = _read_yaml(args.yaml_file)
        ins  = descriptor['pins']['inputs']
        outs = descriptor['pins']['outputs']
        for i, p in enumerate(ins):
            p.setdefault('pin_number', i)
        for j, p in enumerate(outs):
            p.setdefault('pin_number', len(ins) + j)
    else:
        parser.print_help()
        sys.exit(1)

    sym_path, sch_path, yaml_path = generate_files(descriptor)
    launch_and_sync(descriptor, sym_path, sch_path, yaml_path)


if __name__ == '__main__':
    main()
