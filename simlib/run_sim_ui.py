"""run_sim_ui.py — NgSpice simulation interface for standard cell characterization.

Usage:
    python run_sim_ui.py <symbol_name>
    python run_sim_ui.py               # opens a symbol-chooser dialog

<symbol_name> is the top-level xschem symbol (e.g. INV12_1X1).  The file
locates the corresponding .sym and .sch files via XSCHEM_LIBRARY_PATH, runs
xschem to produce a SPICE netlist, parses the circuit hierarchy from that
netlist, then opens the simulation control window.
"""

import run_watch
run_watch.install()      # reports repeated reads and slow steps: docs/run_watch.md
import sys
import os
import re
import json
import resource
import threading
import signal
import time
import traceback
import shutil
import argparse
import subprocess
from datetime import datetime
from pathlib import Path
from lib.folders import NGSPICE_DIR, in_digrepo, local, local_text
from collections import defaultdict, Counter
from typing import Any

# ── path setup ────────────────────────────────────────────────────────────────
_SCRIPT_DIR   = Path(__file__).resolve().parent
_NGSPICE_ROOT = NGSPICE_DIR                     # .../NgSpice/
_LIB_DIR      = _SCRIPT_DIR / 'lib'

# PySide6 lives in a non-standard venv; keep consistent with view_waveforms.py
_VENV_PYTHON = str(local('/home/Dropbox/programming/Python/lib/venv312/bin/python3'))
_VENV_SITE   = str(local('/home/Dropbox/programming/Python/lib/venv312/lib/python3.12/site-packages'))
# Arch Sim button: CarrySave tools/port_bench.py ports the bench just run in iVerilog to the
# architectural simulator (Struct) and compares every net, period by period (CarrySave
# docs/procedures/flow.md 3.9; designer, 2026-12-14).
_CARRYSAVE_DIR = str(local('/home/Dropbox/programming/Python/CarrySave'))
# Count Power's tooltip (the check box is greyed out unless iVerilog is chosen; docs/Power_Estimation.md 2.6)
_COUNT_POWER_TIP = (
    'iVerilog only. On: every net bit\'s changes are counted while the simulation runs (the VCD goes '
    'through a pipe into vcd_count), per clock period (count_frame in save_prefs.yml: per that '
    'many periods); Measure Power and the Power Hierarchy report then use the '
    'counts: the same numbers, for any window of whole periods. The waveform file keeps only '
    'the displayed nodes (all with Save All Nodes). Off: the whole VCD is written and converted, as '
    'before. Arch Sim + Timing does not need it: it always calculates power (Disp Meas, Arch Power Tree). '
    'docs/Power_Estimation.md section 2.6. Saved per project in save_prefs.yml.')
# In a DigRepo copy the counting program (Rust, vcd_count) is absent unless $VCD_COUNT_BIN names one: always off then.
_COUNT_POWER_ABSENT = in_digrepo and not os.access(os.environ.get('VCD_COUNT_BIN', ''), os.X_OK)
_COUNT_POWER_NONE = ('Not available: it needs the program vcd_count, which is not part of DigRepo. Without it the whole '
                     'waveform file is written, and Measure Power reads that.')
_COUNT_POWER_WHY = {        # why it is greyed out, by simulator
    'Arch Sim + Timing': 'Arch Sim + Timing always calculates power as part of the run, over the periods you enter when it starts: '
                         'see Disp Meas, Arch Power Tree.',
    'Arch Sim': 'Arch Sim does not calculate power: choose Arch Sim + Timing for that.',
    'Swift': 'Swift records every change itself: use Measure Power after the run.',
    'Spice': 'Spice simulates the currents themselves: use Measure Power after the run.',
}
# Arch Sim (designer 2026-12-14; plan ~/.claude/plans/arch-sim-simulator-ui.md): CarrySave tools/arch_run.py,
# functional (Struct) or with timing and power (TimedSim); digital simulators like iVerilog and Swift
_ARCH_SIMS = ('Arch Sim', 'Arch Sim + Timing')
_DIGITAL_SIMS = ('iVerilog', 'Swift') + _ARCH_SIMS
_ARCH_ENGINES = ('swift', 'python', 'julia', 'rust')
if _VENV_SITE not in sys.path:
    sys.path.insert(0, _VENV_SITE)
# Insert _SCRIPT_DIR last so it lands at index 0, ensuring our lib/ package
# is found before any same-named package elsewhere on the path.
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

from string import Template

import lib.glbls as glbls
import lib.power_utils as power_utils
import lib.cell_identity as cell_identity
import lib.cell_inventory as cell_inventory
import lib.pwr_classes as pwr_classes
import lib.pwr_events as pwr_events
import lib.swift_tb as swift_tb
from lib.compact_chngs import CompactChngs
from lib import count_chngs
from lib import mem_cap
from lib import run_yml
from lib.vcd_progress import VcdProgress
from lib.status_line import MAX_CHARS
from lib.count_chngs import CountChngs
from lib.glbls import rd_file, wrt_file, rd_yml, wrt_yml, sv2glbls, rfsh_glbls
from lib.py_config import py_config
from lib.templates import testbench_tb
from lib.sim_kind import sim_kind, ANALOG, DIGITAL
from lib.model_check import model_mismatches, report as model_report, items as model_items
from lib.iverilog_log import compile_warnings
# moved to lib/ (stage 2 of ~/.claude/plans/analog-digital-sim-split.md); imported back so that
# run_sim_ui.<name> keeps working for the scripts that import it
import lib.sim_common as sim_common
from lib.sim_common import (  # noqa: F401
    _ANALYSIS_CMD_RE,
    _CONTROL_RE,
    _DIGITAL_LIB_TOKENS,
    _DIG_LIB_SEL,
    _LET_AN_RE,
    _NET_DISPLAY_NAMES,
    _PWR_UNIT_FACTORS_S,
    _SPICE_EXTS,
    _SUPPLY_PREFIXES,
    _SUPPLY_RAIL_NODES,
    _SYS_XSCHEMRC,
    _TERM_EDITORS,
    _XSCHEMRC,
    _apply_wave_order,
    _archive_to_dir,
    _attach_children,
    _behavioral_probing,
    _build_key_maps,
    _build_probe_specs,
    _children_cpu,
    _collect_display_wave_groups,
    _collect_groups_recursive,
    _collect_op_recursive,
    _count_instances,
    _diag_token_from_raw_sig,
    _extract_control_block,
    _find_subckt,
    _flat_raw_name,
    _init_states_recursive,
    _inject_netlist_probes,
    _inject_tb_probes,
    _inst_subckt,
    _instances_parallel,
    _is_digital_library,
    _is_file_mode,
    _label_to_inst_path,
    _load_raw_trace_names,
    _natural_sort_key,
    _net_display,
    _ng_error_context,
    _ngspice_inst_path,
    _node_states,
    _open_in_editor,
    _ordered_children,
    _parse_op_raw,
    _per_from_params,
    _persist_node_states,
    _read_viewer_wave_order,
    _rename_tokens_in_line,
    _require_pyside6,
    _sorted_nodes,
    _spec_to_periods,
    _spice_safe,
    _supply_meas_signals,
    _supply_probing,
    _supply_wave_group,
    _sv2node_states_persist,
    _vdd_token,
    _walk_count,
    _write_dig_lib_sel,
    build_hierarchy,
    build_pin_order_cache,
    check_netlist_port_consistency,
    check_raw_coverage,
    check_saved_nodes,
    collect_display_nodes,
    collect_save_nodes,
    set_full_save,
    full_save_on,
    node_is_saved,
    clear_nosave,
    detect_supply_ports,
    find_pin_order,
    find_sch_for_sym,
    find_sch_in_library,
    find_symbol_file,
    fix_model_subckt_names,
    gen_spice_netlist,
    generate_symbol_from_schematic,
    get_node_states,
    init_node_states,
    load_or_init_yml,
    open_in_editor,
    parse_tb_for_sym_and_netlist,
    parse_xschem_lib_paths,
    project_dir,
    read_op_results,
    reorder_subckt_header,
    setup_project,
    write_op_yaml,
)
from lib.spice_tb import (  # noqa: F401
    _ACTIVE_LOW_RE,
    _BUS_PORT_RE,
    _CLK_EXACT,
    _NG_PROGRESS_RE,
    _RESET_TOKS,
    _SPICE_UNITS,
    _chunk_save_tokens,
    _collect_hier_saves,
    _collect_vsrc_saves,
    _csparam_ref,
    _detect_buses,
    _eng_fmt,
    _gen_analysis_csparams,
    _has_param_refs,
    _port_type,
    _project_tran_path,
    _quiet_ngspice_stdout,
    _save_measurement,
    _source_net_name,
    _spice_expr,
    _spice_level,
    _spice_val_to_float,
    _suggest_source_spec,
    _ui_save_tokens,
    _waveform_expr_to_ps,
    _waveform_yaml_to_pwl,
    analysis_params,
    build_analysis_line,
    gen_dut_line,
    gen_options_lines,
    gen_param_lines,
    gen_save_lines,
    gen_set_lines,
    gen_source_lines,
    gen_testbench,
)
from lib.verilog_flow import (  # noqa: F401
    _CHECKED_IN_SPECS_DIR,
    _EXIT_INPUTS_SAVED,
    _GEN_DEFAULT_INPUT_CAPS_SCRIPT,
    _GEN_VERILOG_TB_DIR,
    _GEN_VERILOG_TB_SCRIPT,
    _INIT_STATIC_CAPACITANCE_SCRIPT,
    _IVERILOG_SPECS_DIR_SHARED,
    _LEGACY_VERILOG_SPECS_DIR,
    _MAKE_TB_SCRIPT,
    _MOD_DIR_MAP,
    _MOD_INST_KINDS,
    _MOD_MODULES_DIR,
    _NATIVE_VIEWER_DATA_DIR,
    _PARSE_VERILOG_CFG,
    _PIN_ORDER_PATH,
    _REGEN_POWER_TB_SCRIPT,
    _SHARED_SPEC_SECTIONS,
    _SOLVE_SPICE_CALIBRATION_SCRIPT,
    _STIMULUS_SECTIONS,
    _SWIFT_CFG_PATH,
    _SWIFT_IVERILOG_CFG,
    _SWIFT_SPECS_DIR,
    _VERILOG_DECL_RE,
    _VERILOG_INST_RE,
    _VERILOG_KEYWORDS,
    _VERILOG_LIB_DIR,
    _VERILOG_SIM_DIR,
    _WAVE_DISPLAY_PY,
    _WAVE_VIEW_SCRIPT,
    _auto_repair_stale_pin_orders,
    _checked_in_spec,
    _count_scope_node_transitions,
    _index_node_times,
    _count_transitions_in_window,
    _ensure_pipeline_core,
    _ensure_specs_file,
    _ensure_specs_file_in_folder,
    _expand_pinorder_entry,
    _flatten_mod_decls,
    _import_vcd2swift,
    _iverilog_specs_dir,
    _load_mod_dict,
    _mod_to_subckt,
    _parse_vcd_final_chngs,
    _reconcile_tstop_and_finishtime,
    _set_parse_verilog_simulator,
    _set_verilog_specs_dir,
    _spec_stimulus,
    _swift_paths,
    _sync_child_verilog_libraries,
    _sync_specs_sections,
    _sync_swift_from_iverilog,
    _verilog_declared_nets,
    _verilog_internal_nets,
    _verilog_module_refs,
    _verilog_sim_viewer_config,
    _whole_int_constants,
    analog_instances,
    missing_verilog_modules,
    record_needs_verilog,
    sim_log,
    write_sim_error,
    locate_verilog_errors,
    fix_instance_models,
    _SIM_ERROR_YAML,
    build_verilog_hierarchy,
    gen_verilog_netlist,
    validate_hierarchy_pin_orders,
)
from lib.tb_parser import (
    ParsedTestbench, parse_testbench,
    source_vals_from_parsed, update_parsed_sources,
    strip_bus_brackets,
)
from lib.pwl_wave_editor import PwlEditorDialog
import lib.coverage as coverage
from lib.wiring_caps import add_wiring_caps
from run_ngspice import load_models, run_batch_fifo
from lib.wave_data_model import dim_indices

# Each module's 2-d buses, written by parse_verilog: {module: {bus: [[15, 0], [23, 0]]}}
_PACKED_2D_FILE = local('/home/martin/.xschem/ast_modules/packed_2d.yml')
_packed_2d_cache: dict = {'mtime': None, 'data': {}}


def _packed_2d_dims(module: str, node: str):
    """[[l1, r1], [l2, r2]] when `node` is a 2-d bus of Verilog module `module`, else None."""
    try:
        mtime = _PACKED_2D_FILE.stat().st_mtime
    except OSError:
        return None
    if _packed_2d_cache['mtime'] != mtime:
        _packed_2d_cache['data'] = rd_yml(str(_PACKED_2D_FILE)) or {}
        _packed_2d_cache['mtime'] = mtime
    return (_packed_2d_cache['data'].get(module) or {}).get(node)


# ══════════════════════════════════════════════════════════════════════════════
# Group 1 — Argument handling
# ══════════════════════════════════════════════════════════════════════════════

def _check_step_records() -> None:
    """Report models whose .ast, .ast YAML or .mod differs from the build record in
    TwosCmplt's pipeline_steps.json (verilogParse lib/deps.py output_mismatches): the record
    comes from the other machine by devsync, the files don't. Each is rebuilt when next used;
    this only says which, so a slow first update isn't a surprise."""
    code = ('import json, lib.deps as d; print(json.dumps(d.output_mismatches()))')
    try:
        r = subprocess.run([_VENV_PYTHON, '-c', code], cwd=str(_GEN_VERILOG_TB_DIR),
                           capture_output=True, text=True, timeout=60)
        bad = json.loads(r.stdout.strip().splitlines()[-1]) if r.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired, ValueError, IndexError):
        bad = None
    if bad is None:
        print('[run_sim_ui] model build-record check could not run')
    elif bad:
        print(f'[run_sim_ui] {len(bad)} model(s) differ from their build record and will be '
              f'rebuilt when next used: {", ".join(sorted(bad))}')


def parse_args():
    p = argparse.ArgumentParser(
        description='NgSpice sim UI — supply a symbol name or an existing testbench file.')
    p.add_argument('symbol', nargs='?', default=None,
                   help='Top-level xschem symbol (e.g. INV12_1X1) or path to an '
                        'existing testbench (.sp/.spice/.cir/.circ)')
    p.add_argument('--refresh-verilog', nargs='*', metavar='CELL', default=None,
                   help='Re-netlist schematic-derived cells (symbol has '
                        'verilog_netlist=true) into verilogParse/ver_lib and rebuild '
                        'their pipeline output, then exit. No CELL (or "all"): every '
                        'cell whose .sch/.sym is newer than its ver_lib file. '
                        'Startup does this automatically; this forces it.')
    return p.parse_args()


# ══════════════════════════════════════════════════════════════════════════════
# Group 3 — Circuit hierarchy parsing from SPICE netlist
# ══════════════════════════════════════════════════════════════════════════════

from lib.spice_netlist import (  # noqa: F401  (re-exported)
    SubcktInfo, _SUBCKT_RE, _ENDS_RE, _PORT_RE, _XINST_RE, _DEV_RE,
    fix_xschem_netlist, _join_continuations, _last_nonparam_token,
    parse_spice_subckts, _compute_internal_nets,
)
_flat_file_mode: bool = False  # True when testbench is a flat xschem **.subckt circuit
# inst_path → [(display_label, raw_ngspice_signal), ...]
# Used for subcircuits that model supply current via internal B-sources
# rather than drawing from a VDD port (e.g. behavioural inverter models).
# The existing V-sources inside those subcircuits (placed by the model
# author to measure B-source output) are used as-is — no VCP injection.

_digital_power_selections: set[str] = set()


# Per-parameter tooltips shown in the Sim Params dialog.
_PARAM_HINTS: dict[str, dict[str, str]] = {
    'tran': {
        'tstep':  'Output print step (e.g. 0.1p, 1n)',
        'tstop':  'Simulation stop time (e.g. 24p, 1u)',
        'tstart': 'Start time for output (default 0)',
        'tmax':   'Maximum internal timestep — leave empty to default to tstep',
    },
    'ac': {
        'variation': 'Sweep type: dec (decade), oct (octave), or lin (linear)',
        'nd':        'Points per decade/octave, or total points for lin',
        'fstart':    'Start frequency (e.g. 1k, 100)',
        'fstop':     'Stop frequency (e.g. 100g, 1meg)',
    },
    'dc': {
        'srcnam': 'Source name to sweep (voltage/current source, e.g. VIN)',
        'vstart': 'Sweep start value',
        'vstop':  'Sweep stop value',
        'vincr':  'Sweep increment',
    },
}


class SimParamsDialog:
    """Modal dialog for editing ngspice analysis parameters for one sim type.

    Fields correspond exactly to arguments on the .tran/.ac/.dc/.op line.
    Reads from / writes back to glbls.sim_params via sv2glbls so edits
    survive across sessions.  The resulting command line is shown as a preview.
    A testbench with its own tran.yml (proj_dir) edits that file instead.
    """

    def __init__(self, sim_type: str, parent=None, module_name: str | None = None,
                 status_callback=None, proj_dir: Path | None = None):
        from PySide6.QtWidgets import (
            QDialog, QFormLayout, QLineEdit, QPushButton,
            QHBoxLayout, QVBoxLayout, QLabel,
        )
        from PySide6.QtCore import Qt

        self._sim_type = sim_type
        self._module_name = module_name
        self._status_callback = status_callback
        self._own_path = _project_tran_path(proj_dir) if sim_type == 'tran' else None

        reconcile_msg = None
        if sim_type == 'tran' and module_name and self._own_path is None:
            reconcile_msg = _reconcile_tstop_and_finishtime(module_name)

        params = dict(analysis_params(sim_type, proj_dir))
        hints  = _PARAM_HINTS.get(sim_type, {})

        self.dlg = QDialog(parent)
        title = f'Simulation Parameters — .{sim_type}'
        if self._own_path is not None:
            title += f'  ({self._own_path.parent.name}/{self._own_path.name})'
        self.dlg.setWindowTitle(title)
        self.dlg.setMinimumWidth(420)

        root = QVBoxLayout(self.dlg)

        self._editors: dict[str, QLineEdit] = {}

        if not params:
            # .op — no parameters
            root.addWidget(QLabel(
                f'<b>.op</b> — operating-point analysis takes no arguments.'
            ))
        else:
            root.addWidget(QLabel(f'<b>.{sim_type}</b> parameters:'))
            root.addSpacing(4)
            form = QFormLayout()
            form.setLabelAlignment(Qt.AlignRight)
            form.setHorizontalSpacing(12)
            for key, val in params.items():
                ed = QLineEdit(str(val))
                ed.setMinimumWidth(180)
                if key in hints:
                    ed.setToolTip(hints[key])
                form.addRow(key + ':', ed)
                self._editors[key] = ed
                ed.textChanged.connect(self._update_preview)
            root.addLayout(form)
            root.addSpacing(8)

            root.addWidget(QLabel('Preview:'))
            self._preview = QLabel()
            self._preview.setStyleSheet(
                'font-family: monospace; color: #88ccff; padding: 2px 4px;'
            )
            root.addWidget(self._preview)
            self._update_preview()

        self._info_label = QLabel()
        self._info_label.setWordWrap(True)
        self._info_label.setStyleSheet('color: #d4a000; padding: 2px 4px;')
        self._info_label.setVisible(False)
        root.addWidget(self._info_label)
        if reconcile_msg:
            self._info_label.setText(reconcile_msg)
            self._info_label.setVisible(True)

        root.addSpacing(8)
        btn_row = QHBoxLayout()
        save_btn  = QPushButton('Save && Close')
        close_btn = QPushButton('Cancel')
        btn_row.addStretch()
        btn_row.addWidget(save_btn)
        btn_row.addWidget(close_btn)
        root.addLayout(btn_row)

        save_btn.clicked.connect(self._on_save)
        close_btn.clicked.connect(self.dlg.reject)
        save_btn.setDefault(True)

    def _current_params(self) -> dict:
        import yaml as _yaml
        result = {}
        for key, ed in self._editors.items():
            raw = ed.text().strip()
            try:
                val = _yaml.safe_load(raw)
            except Exception:
                val = raw
            result[key] = val
        return result

    def _update_preview(self):
        if not hasattr(self, '_preview'):
            return
        try:
            line = build_analysis_line(self._sim_type, self._current_params())
        except Exception:
            line = '(invalid)'
        self._preview.setText(line)

    def _on_save(self):
        updated = self._current_params()
        if self._own_path is not None:
            wrt_yml(str(self._own_path), updated)
            return
        glbls.sim_params[self._sim_type] = updated
        sv2glbls('sim_params')

        if self._sim_type == 'tran' and self._module_name:
            glbls.tstop_saved_at = time.time()
            sv2glbls('tstop_saved_at')
            msg = _reconcile_tstop_and_finishtime(self._module_name)
            if msg and self._status_callback:
                self._status_callback(msg, 8000)

        rfsh_glbls()
        self.dlg.accept()

    def exec(self):
        return self.dlg.exec()


# ── Calibration-window dialog (fills in spice_calibration.yml windows) ─────────

# Same `Template(...).substitute(dct)`-via-lambda pattern used throughout this
# codebase (verilogParse/makeTB.py, TstSchems/lib/sym_gen.py) for building
# text from a template + dict. Defined locally rather than imported from
# lib/lambda_fncts.py, which depends on an `import_lib` module not on this
# project's path and fails to import standalone.
setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)

_CALIB_WINDOW_PREVIEW_TMPLT = (
    "name: $name\n"
    "start_after: {value: $start_val, unit: $start_unit}\n"
    "n_periods: $n_periods\n"
    "measured_power_w: $power_w\n"
    "transitions:\n"
    "$transitions_block"
)


class CalibrationWindowDialog:
    """Fills in one PowerConfig/<Top>/spice_calibration.yml window entry
    (Active or Quiet) without hand-editing YAML.

    CLK's transition count is computed deterministically (a top-level clock
    input toggles twice per period, so 2 * n_periods -- never looked up; it
    can't be internally gated). Every other node relevant to the solve
    (known_capacitances_f/solve_for), including CLKB -- which CAN be
    internally gated and so is never assumed -- is counted from the
    already-loaded Chngs.yml event list for the chosen window via
    _count_transitions_in_window(). The only value the user must type in
    directly is the window's measured average power, in microwatts, read off
    a separate SPICE measurement recorded elsewhere.
    """

    _ALL_WINDOW_NAMES = ('active', 'quiet')

    def __init__(
        self, module_name: str, calib_path: Path, node_names: set[str],
        chngs: list[dict], node_name_lookup: dict[tuple[tuple[int, ...], int], str],
        time_scale: float, existing_windows: dict[str, dict] | None = None,
        default_start: tuple[float, str] = (1.9, 'PER'),
        default_n_periods: float = 1.0, parent=None,
    ):
        from PySide6.QtWidgets import (
            QDialog, QFormLayout, QLineEdit, QPushButton, QRadioButton,
            QHBoxLayout, QVBoxLayout, QLabel, QButtonGroup,
        )
        from PySide6.QtGui import QDoubleValidator

        self._module_name = module_name
        self._calib_path = calib_path
        self._node_names = node_names
        self._chngs = chngs
        self._node_name_lookup = node_name_lookup
        self._time_scale = time_scale
        self._existing_windows = existing_windows or {}
        self._computed_window: dict | None = None
        self.status_message: str | None = None  # set on successful Save, for caller to show
        self.saved: bool = False  # True once Save has committed a window (vs. Cancel/close)
        self.saved_window: dict | None = None  # the window dict Save committed, if any

        self.dlg = QDialog(parent)
        self.dlg.setWindowTitle(f'Add Calibration Window — {module_name}')
        self.dlg.setMinimumWidth(480)

        root = QVBoxLayout(self.dlg)

        recorded = sorted(self._existing_windows)
        missing = [n for n in self._ALL_WINDOW_NAMES if n not in self._existing_windows]
        status_line = QLabel(
            f'<b>Recorded:</b> {", ".join(recorded) or "(none yet)"} &nbsp;&nbsp; '
            f'<b>Still needed:</b> {", ".join(missing) or "none — all windows recorded"}'
        )
        status_line.setStyleSheet('color: #9fd3ff; padding: 2px 4px 8px 4px;')
        root.addWidget(status_line)

        form = QFormLayout()
        form.setHorizontalSpacing(12)

        self._start_edit = QLineEdit(f'{default_start[0]:g}*{default_start[1]}')
        self._start_edit.setToolTip('Window start, e.g. 2*PER')
        form.addRow('Start:', self._start_edit)

        self._nper_edit = QLineEdit(f'{default_n_periods:g}')
        self._nper_edit.setValidator(QDoubleValidator(0.1, 1000.0, 3))
        form.addRow('# of Periods:', self._nper_edit)

        radio_row = QHBoxLayout()
        self._active_radio = QRadioButton('Active')
        self._quiet_radio = QRadioButton('Quiet')
        # Default to whichever window is still missing, so re-opening this
        # dialog to record the second window doesn't require an extra click.
        if 'active' not in self._existing_windows and 'quiet' in self._existing_windows:
            self._quiet_radio.setChecked(True)
        else:
            self._active_radio.setChecked(True)
        radio_group = QButtonGroup(self.dlg)
        radio_group.addButton(self._active_radio)
        radio_group.addButton(self._quiet_radio)
        radio_row.addWidget(self._active_radio)
        radio_row.addWidget(self._quiet_radio)
        radio_row.addStretch()
        form.addRow('Window:', radio_row)

        self._power_edit = QLineEdit()
        self._power_edit.setValidator(QDoubleValidator(0.0, 1.0e9, 6))
        self._power_edit.setToolTip(
            'Measured average power over this window, in microwatts (e.g. 192.52)')
        form.addRow('Power (µW):', self._power_edit)

        root.addLayout(form)
        root.addSpacing(8)

        root.addWidget(QLabel('Preview:'))
        self._preview = QLabel('(press Calc)')
        self._preview.setWordWrap(True)
        self._preview.setStyleSheet(
            'font-family: monospace; color: #88ccff; padding: 2px 4px;'
        )
        root.addWidget(self._preview)

        self._error_label = QLabel()
        self._error_label.setWordWrap(True)
        self._error_label.setStyleSheet('color: #d4a000; padding: 2px 4px;')
        self._error_label.setVisible(False)
        root.addWidget(self._error_label)

        self._warning_label = QLabel()
        self._warning_label.setWordWrap(True)
        self._warning_label.setStyleSheet('color: #ff8080; padding: 2px 4px;')
        self._warning_label.setVisible(False)
        root.addWidget(self._warning_label)

        root.addSpacing(8)
        btn_row = QHBoxLayout()
        calc_btn   = QPushButton('Calc')
        save_btn   = QPushButton('Save')
        cancel_btn = QPushButton('Cancel')
        save_btn.setEnabled(False)
        btn_row.addStretch()
        btn_row.addWidget(calc_btn)
        btn_row.addWidget(save_btn)
        btn_row.addWidget(cancel_btn)
        root.addLayout(btn_row)

        calc_btn.clicked.connect(self._on_calc)
        save_btn.clicked.connect(self._on_save)
        cancel_btn.clicked.connect(self.dlg.reject)
        self._save_btn = save_btn

    def _parse_start(self) -> tuple[float, str] | None:
        text = self._start_edit.text().strip()
        m = re.match(r'^([\d.]+)\s*\*\s*(\w+)$', text)
        if m:
            return float(m.group(1)), m.group(2)
        try:
            return float(text), 'PER'
        except ValueError:
            return None

    def _show_error(self, msg: str):
        self._error_label.setText(msg)
        self._error_label.setVisible(True)
        self._save_btn.setEnabled(False)

    def _on_calc(self):
        self._error_label.setVisible(False)
        self._warning_label.setVisible(False)

        start = self._parse_start()
        if start is None:
            self._show_error(
                f'Could not parse Start "{self._start_edit.text()}" — expected e.g. "2*PER".')
            return
        start_val, start_unit = start
        if start_unit.upper() != 'PER':
            self._show_error(f'Only PER-relative Start is supported today (got "{start_unit}").')
            return
        try:
            n_periods = float(self._nper_edit.text())
        except ValueError:
            self._show_error('# of Periods must be a number.')
            return
        try:
            power_w = float(self._power_edit.text()) * 1e-6
        except ValueError:
            self._show_error('Power (µW) must be a number.')
            return

        t_start_per = start_val
        t_end_per = start_val + n_periods

        transitions: dict[str, int] = {}
        # Only the top-level CLK input is guaranteed to toggle exactly
        # 2 * n_periods times -- it can't be internally gated. CLKB is NOT
        # given the same shortcut: in a clock-gated flip-flop (e.g.
        # TST_DER_3X2), CLKB is suppressed by the enable logic while idle,
        # so it must be counted from Chngs.yml like every other internal
        # node, not assumed. (Verified against real TB_TST_DER_3X2Chngs.yml:
        # CLK matches 2*n_periods exactly; CLKB does not, when gated.)
        if 'CLK' in self._node_names:
            transitions['CLK'] = round(2 * n_periods)

        other_names = self._node_names - {'CLK'}
        if other_names:
            transitions.update(_count_transitions_in_window(
                self._chngs, self._node_name_lookup,
                t_start_per, t_end_per, self._time_scale, other_names,
            ))

        window_name = 'active' if self._active_radio.isChecked() else 'quiet'
        self._computed_window = {
            'name': window_name,
            'start_after': {'value': start_val, 'unit': start_unit},
            'n_periods': n_periods,
            'measured_power_w': power_w,
            'transitions': transitions,
        }

        # ── Sanity checks -- warn, don't block; these are heuristics that can
        # have legitimate exceptions, but usually catch a wrong window/typo. ──
        warnings: list[str] = []

        # CLK's real Chngs.yml count should match the 2*n_periods formula
        # exactly. A mismatch means either the window doesn't actually align
        # with the clock (wrong Start), or something is gating CLK itself --
        # either way, worth flagging before the formula-derived value is
        # trusted blindly.
        real_clk = _count_transitions_in_window(
            self._chngs, self._node_name_lookup, t_start_per, t_end_per,
            self._time_scale, {'CLK'},
        )
        expected_clk = transitions.get('CLK')
        if expected_clk is not None and real_clk.get('CLK', 0) != expected_clk:
            warnings.append(
                f'CLK real count ({real_clk.get("CLK", 0)}) does not match the '
                f'expected 2×n_periods ({expected_clk}) -- check Start/#-of-Periods.'
            )

        # An "active" window where the data output never toggles usually means
        # the window doesn't actually land where the design is active.
        if window_name == 'active' and 'QP1' in transitions and transitions['QP1'] == 0:
            warnings.append(
                'QP1 has 0 transitions in this Active window -- it may not '
                'actually be in the active/data-toggling region.'
            )

        # Quiet power should be well below active power -- if a sibling
        # window is already recorded, cross-check the ratio.
        sibling_name = 'quiet' if window_name == 'active' else 'active'
        sibling = self._existing_windows.get(sibling_name)
        if sibling and 'measured_power_w' in sibling:
            active_p, quiet_p = (
                (power_w, sibling['measured_power_w']) if window_name == 'active'
                else (sibling['measured_power_w'], power_w)
            )
            if active_p > 0 and quiet_p >= 0.5 * active_p:
                warnings.append(
                    f'Quiet power ({quiet_p * 1e6:g} µW) is not well below Active '
                    f'power ({active_p * 1e6:g} µW) -- expected quiet < 0.5× active.'
                )

        if warnings:
            self._warning_label.setText('⚠ ' + '\n⚠ '.join(warnings))
            self._warning_label.setVisible(True)

        transitions_block = ''.join(
            f'    {k}: {v}\n' for k, v in sorted(transitions.items())
        ) or '    {}\n'
        self._preview.setText(setTmplt(_CALIB_WINDOW_PREVIEW_TMPLT, {
            'name': window_name,
            'start_val': f'{start_val:g}',
            'start_unit': start_unit,
            'n_periods': f'{n_periods:g}',
            'power_w': f'{power_w:.6e}',
            'transitions_block': transitions_block,
        }))
        self._save_btn.setEnabled(True)

    def _on_save(self):
        if self._computed_window is None:
            return
        data = rd_yml(str(self._calib_path)) or {}
        windows = data.get('windows')
        if not isinstance(windows, list):
            windows = []
        name = self._computed_window['name']
        for i, w in enumerate(windows):
            if isinstance(w, dict) and w.get('name') == name:
                windows[i] = self._computed_window
                break
        else:
            windows.append(self._computed_window)
        data['windows'] = windows
        wrt_yml(str(self._calib_path), data)

        recorded_now = {w.get('name') for w in windows if isinstance(w, dict)}
        missing = [n for n in self._ALL_WINDOW_NAMES if n not in recorded_now]
        if missing:
            self.status_message = (
                f"Saved '{name}' window for {self._module_name}. Still need: "
                f"{', '.join(missing)} -- run Measurements→Power again to record it."
            )
        else:
            self.status_message = (
                f"Saved '{name}' window for {self._module_name} -- all windows "
                f"recorded. Run solve_spice_calibration.py --apply to calibrate."
            )
        self.saved = True
        self.saved_window = self._computed_window
        self.dlg.accept()

    def exec(self):
        return self.dlg.exec()


# ── Power measurement dialog ───────────────────────────────────────────────────

_TIME_UNIT_S = {'ps': 1e-12, 'ns': 1e-9, 'µs': 1e-6}


def _spec_seconds(spec: tuple[float, str], per_s: float) -> float:
    """(value, unit) from a PER/ps/ns/µs field -> seconds (PER = per_s)."""
    val, unit = spec
    return val * per_s if unit == 'PER' else val * _TIME_UNIT_S.get(unit, 1e-12)


def _signals_for_inst(inst_path: str) -> list[tuple[str, str]]:
    """Return (display_label, raw_ngspice_signal) for a single inst_path's active probe."""
    signals: list[tuple[str, str]] = []
    specs = _supply_probing.get(inst_path)
    if specs:
        inst_tag = _spice_safe(inst_path.rsplit('.', 1)[-1].upper())
        path_no_xdut = inst_path.removeprefix('xdut.')
        ngspice_prefix = path_no_xdut.rsplit('.', 1)[0] if '.' in path_no_xdut else ''
        for _port, orig_net, vsrc_name in specs:
            label   = f'{inst_tag}: {_net_display(orig_net)}'
            vsrc_lo = vsrc_name.lower()
            raw_sig = f'i(v.{ngspice_prefix}.{vsrc_lo})' if ngspice_prefix else f'i({vsrc_lo})'
            signals.append((label, raw_sig))
    bsigs = _behavioral_probing.get(inst_path)
    if bsigs:
        signals.extend(bsigs)
    return signals


class PowerMeasDialog:
    """Dialog listing DUT children with checkboxes for power measurement.

    In SPICE mode, circuits with active supply probes are pre-checked and
    enabled; circuits without probes are greyed out.  In digital mode, the DUT
    and every direct child are enabled and pre-checked because power is
    estimated from node transitions rather than injected current probes.

    exec() → bool; selected_inst_paths() → list of checked inst_paths.
    """

    def __init__(self, top: 'SubcktInfo', parent=None, prefs=None,
                 mode: str = 'spice', root_key: str = 'xdut',
                 preselected: set[str] | None = None):
        # `capac_mode` ('ALL'/'REGS', seeded from `prefs` below) controls which
        # capacitance-table nodes contribute in digital mode -- unrelated to the
        # `mode` param above, which selects the spice-vs-digital circuit list UI.
        from PySide6.QtWidgets import (
            QDialog, QVBoxLayout, QHBoxLayout, QScrollArea, QApplication,
            QWidget, QCheckBox, QLabel, QPushButton, QLineEdit, QComboBox,
        )
        from PySide6.QtCore import Qt
        from PySide6.QtGui import QDoubleValidator, QFontMetrics

        prefs = prefs or {}
        self.dlg = QDialog(parent)
        self.dlg.setWindowTitle('Power Measurement')

        root = QVBoxLayout(self.dlg)

        scroll_widget = QWidget()
        scroll_layout = QVBoxLayout(scroll_widget)
        scroll_layout.setSpacing(4)
        self._checkboxes: list[tuple[QCheckBox, str]] = []  # (widget, inst_path)
        label_texts: list[str] = []  # every checkbox's text, for width sizing

        if mode == 'digital':
            root.addWidget(QLabel(
                '<b>Select circuits for digital power estimation:</b><br>'
                '<small>Power is computed from all node transitions inside the '
                'selected circuit and its descendants.</small>'
            ))
            root.addSpacing(6)

            preselected_set = preselected or set()
            has_preselected = bool(preselected_set)

            top_path = root_key
            top_text = top.name.upper()
            cb = QCheckBox(top_text)
            cb.setChecked(top_path in preselected_set if has_preselected else True)
            cb.setEnabled(True)
            cb.setToolTip(top_path)
            scroll_layout.addWidget(cb)
            self._checkboxes.append((cb, top_path))
            label_texts.append(top_text)

            for inst in top.instances:
                inst_path = f'{root_key}.{inst["name"].lower()}'
                text = inst['name'].upper()
                cb = QCheckBox(text)
                cb.setChecked(inst_path in preselected_set if has_preselected else True)
                cb.setEnabled(True)
                cb.setToolTip(inst_path)
                scroll_layout.addWidget(cb)
                self._checkboxes.append((cb, inst_path))
                label_texts.append(text)

            # Deeper "Probe Power" selections (e.g. the children of DUT): listed too, checked,
            # labelled by their path below the root (DUT.ADDZ). Before 2026-12-01 only the root
            # and its direct children had checkboxes, so these were silently dropped.
            listed = {ip for _cb, ip in self._checkboxes}
            for inst_path in sorted(preselected_set - listed):
                if not inst_path.startswith(root_key + '.'):
                    continue
                text = inst_path.removeprefix(root_key + '.').upper()
                cb = QCheckBox(text)
                cb.setChecked(True)
                cb.setEnabled(True)
                cb.setToolTip(inst_path)
                scroll_layout.addWidget(cb)
                self._checkboxes.append((cb, inst_path))
                label_texts.append(text)
        else:
            root.addWidget(QLabel(
                '<b>Select circuits to measure Iavg / Pwr / Ceq:</b><br>'
                '<small>Greyed circuits have no active supply probe — enable via the '
                'hierarchy tree and re-run the simulation first.</small>'
            ))
            root.addSpacing(6)

            probed_paths = sorted(
                set(_supply_probing.keys()) | set(_behavioral_probing.keys())
            )
            for inst_path in probed_paths:
                full_tag = inst_path.removeprefix('xdut.').upper()
                sigs = _signals_for_inst(inst_path)
                label_parts = [full_tag]
                if sigs:
                    label_parts.append(f'({", ".join(s[0].split(": ", 1)[-1] for s in sigs)})')
                text = ' '.join(label_parts)
                cb = QCheckBox(text)
                cb.setChecked(True)
                cb.setEnabled(True)
                cb.setToolTip(inst_path)
                scroll_layout.addWidget(cb)
                self._checkboxes.append((cb, inst_path))
                label_texts.append(text)

            probed_set = set(probed_paths)
            for inst in top.instances:
                inst_path = f'xdut.{inst["name"].lower()}'
                if inst_path in probed_set:
                    continue
                text = inst['name'].upper()
                cb = QCheckBox(text)
                cb.setChecked(False)
                cb.setEnabled(False)
                cb.setToolTip(
                    'Enable "Probe Power" in the hierarchy tree '
                    'and re-run the simulation to make this circuit available.'
                )
                scroll_layout.addWidget(cb)
                self._checkboxes.append((cb, inst_path))
                label_texts.append(text)

        scroll_layout.addStretch()
        scroll = QScrollArea()
        scroll.setWidget(scroll_widget)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(scroll.Shape.NoFrame)
        root.addWidget(scroll)

        # Size the dialog to fit the widest fully-qualified label so nothing
        # is truncated. If that exceeds the available screen width, cap it
        # there instead — the QScrollArea above grows a horizontal scrollbar
        # on its own once its content no longer fits.
        fm = QFontMetrics(self.dlg.font())
        max_label_w = max((fm.horizontalAdvance(t) for t in label_texts), default=0)
        content_w = max_label_w + 80  # checkbox indicator + margins + scrollbar gutter
        screen = self.dlg.screen() or QApplication.primaryScreen()
        max_w = int(screen.availableGeometry().width() * 0.9) if screen else 1200
        self.dlg.setMinimumWidth(min(max(content_w, 420), max_w))

        root.addSpacing(8)
        timing_row = QHBoxLayout()
        timing_row.addWidget(QLabel('Start after:'))
        self._start_edit = QLineEdit(prefs.get('start_after_val', '1.9'))
        self._start_edit.setFixedWidth(60)
        self._start_edit.setValidator(QDoubleValidator(0.0, 1e9, 6))
        self._start_edit.setAlignment(Qt.AlignRight)
        self._start_unit = QComboBox()
        self._start_unit.addItems(['PER', 'ps', 'ns', 'µs'])
        self._start_unit.setCurrentText(prefs.get('start_after_unit', 'PER'))
        self._start_unit.setFixedWidth(55)
        timing_row.addWidget(self._start_edit)
        timing_row.addWidget(self._start_unit)
        timing_row.addSpacing(16)
        # Analysis interval: a number of PER (digital, clocked circuits) or an
        # absolute time (analog circuits with no fixed clock). Older prefs files
        # only have n_periods_val, which is in PER.
        timing_row.addWidget(QLabel('Analysis Interval:'))
        self._interval_edit = QLineEdit(
            prefs.get('interval_val') or prefs.get('n_periods_val', '1'))
        self._interval_edit.setFixedWidth(60)
        self._interval_edit.setValidator(QDoubleValidator(0.0, 1e9, 6))
        self._interval_edit.setAlignment(Qt.AlignRight)
        self._interval_unit = QComboBox()
        self._interval_unit.addItems(['PER', 'ps', 'ns', 'µs'])
        self._interval_unit.setCurrentText(prefs.get('interval_unit', 'PER'))
        self._interval_unit.setFixedWidth(55)
        self._interval_edit.setToolTip(
            'Length of the measurement window, after Start after:\n'
            'a number of PER (clocked circuits) or a time in ps / ns / µs.')
        timing_row.addWidget(self._interval_edit)
        timing_row.addWidget(self._interval_unit)

        self._events_edit = None
        if mode != 'digital':
            timing_row.addSpacing(16)
            timing_row.addWidget(QLabel('Events/period:'))
            self._events_edit = QLineEdit(prefs.get('events_per_period_val', ''))
            self._events_edit.setFixedWidth(50)
            self._events_edit.setPlaceholderText('auto')
            self._events_edit.setValidator(QDoubleValidator(0.01, 1000.0, 2))
            self._events_edit.setAlignment(Qt.AlignRight)
            self._events_edit.setToolTip(
                'Number of real switching/charging events per period, for Ceq.\n'
                'Leave blank to estimate automatically from the current trace\n'
                '(can mis-count on ringing or overlapping pulses). Set this when\n'
                'the circuit\'s transition count per period is known -- e.g. a\n'
                'flip-flop/toggle output with exactly 1 transition per period.'
            )
            timing_row.addWidget(self._events_edit)

        self._capac_mode_combo = None
        if mode == 'digital':
            timing_row.addSpacing(16)
            timing_row.addWidget(QLabel('Model:'))
            self._capac_mode_combo = QComboBox()
            self._capac_mode_combo.addItems(['ALL', 'REGS'])
            self._capac_mode_combo.setCurrentText(prefs.get('capac_mode', 'ALL'))
            self._capac_mode_combo.setToolTip(
                'ALL: every node, accurate absolute power.\n'
                'REGS: CLK/CP/CN/CLKB/STATE only, relative comparison for '
                'ranking flip-flops as clock-gating candidates -- not absolute power.'
            )
            timing_row.addWidget(self._capac_mode_combo)

        timing_row.addStretch()
        root.addLayout(timing_row)

        root.addSpacing(8)
        btn_row = QHBoxLayout()
        cancel_meas_btn = QPushButton('Cancel Measurements')
        ok_btn          = QPushButton('OK')
        cancel_btn      = QPushButton('Cancel')
        btn_row.addWidget(cancel_meas_btn)
        btn_row.addStretch()
        btn_row.addWidget(ok_btn)
        btn_row.addWidget(cancel_btn)
        root.addLayout(btn_row)

        self._cancel_meas_clicked = False
        cancel_meas_btn.clicked.connect(self._on_cancel_meas)
        ok_btn.clicked.connect(self.dlg.accept)
        cancel_btn.clicked.connect(self.dlg.reject)
        ok_btn.setDefault(True)

    def _on_cancel_meas(self):
        self._cancel_meas_clicked = True
        self.dlg.accept()

    def cancel_meas_requested(self) -> bool:
        return self._cancel_meas_clicked

    def selected_inst_paths(self) -> list[str]:
        return [ip for cb, ip in self._checkboxes if cb.isChecked() and cb.isEnabled()]

    def start_after_spec(self) -> tuple[float, str]:
        """Return (value, unit) for the 'Start after' field. Unit is one of PER/ps/ns/µs."""
        try:
            val = float(self._start_edit.text())
        except ValueError:
            val = 1.9
        return val, self._start_unit.currentText()

    def interval_spec(self) -> tuple[float, str]:
        """Return (value, unit) for the 'Analysis Interval' field (PER/ps/ns/µs)."""
        try:
            val = float(self._interval_edit.text())
        except ValueError:
            val = 1.0
        if val <= 0:
            val = 1.0
        return val, self._interval_unit.currentText()

    def events_per_period(self) -> float | None:
        """User-specified transition/switching-event count per period, or
        None to keep the automatic trace-based estimate (blank/unset/invalid)."""
        if self._events_edit is None:
            return None
        text = self._events_edit.text().strip()
        if not text:
            return None
        try:
            return max(0.01, float(text))
        except ValueError:
            return None

    def capac_mode(self) -> str:
        """'ALL' or 'REGS' -- only meaningful in digital mode; 'ALL' otherwise."""
        return self._capac_mode_combo.currentText() if self._capac_mode_combo else 'ALL'

    def save_prefs(self) -> dict:
        prefs = {
            'start_after_val':  self._start_edit.text(),
            'start_after_unit': self._start_unit.currentText(),
            'interval_val':     self._interval_edit.text(),
            'interval_unit':    self._interval_unit.currentText(),
        }
        if self._events_edit is not None:
            prefs['events_per_period_val'] = self._events_edit.text()
        if self._capac_mode_combo is not None:
            prefs['capac_mode'] = self._capac_mode_combo.currentText()
        return prefs

    def exec(self) -> bool:
        return bool(self.dlg.exec())


# ── Activity report window dialog ──────────────────────────────────────────────

class ActivityWindowDialog:
    """Start-after / duration prompt for Simulation -> Activity Rprt.

    Same (value, unit) pattern as PowerMeasDialog's timing row -- unit is
    'PER' or an absolute time ('ps'/'ns'/'µs') -- but here *both* fields
    take either, since the activity/transition counts (unlike Measure ->
    Power's fixed-periods-only duration) are computed directly from the
    event list for whatever window is requested and so support the same
    absolute-or-periods choice on both ends.
    """

    def __init__(self, parent=None, prefs: dict | None = None,
                 default_duration_periods: float = 1.0,
                 title: str = 'Activity Report Window'):
        from PySide6.QtWidgets import (
            QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
            QComboBox, QPushButton,
        )
        from PySide6.QtGui import QDoubleValidator
        from PySide6.QtCore import Qt

        prefs = prefs or {}
        self.dlg = QDialog(parent)
        self.dlg.setWindowTitle(title)

        root = QVBoxLayout(self.dlg)
        root.addWidget(QLabel(
            '<b>Window for the activity/power report:</b><br>'
            '<small>Both fields accept an absolute time or a period count '
            '(same units as Measure → Power).</small>'
        ))
        root.addSpacing(6)

        def _row(label_text, val_default, unit_default):
            row = QHBoxLayout()
            row.addWidget(QLabel(label_text))
            edit = QLineEdit(val_default)
            edit.setFixedWidth(70)
            edit.setValidator(QDoubleValidator(0.0, 1e9, 6))
            edit.setAlignment(Qt.AlignRight)
            unit = QComboBox()
            unit.addItems(['PER', 'ps', 'ns', 'µs'])
            unit.setCurrentText(unit_default)
            unit.setFixedWidth(55)
            row.addWidget(edit)
            row.addWidget(unit)
            row.addStretch()
            root.addLayout(row)
            return edit, unit

        self._start_edit, self._start_unit = _row(
            'Start after:', prefs.get('start_after_val', '0'),
            prefs.get('start_after_unit', 'PER'))
        default_dur_val = prefs.get('duration_val') or f'{default_duration_periods:g}'
        self._dur_edit, self._dur_unit = _row(
            'Duration:', default_dur_val, prefs.get('duration_unit', 'PER'))

        root.addSpacing(8)
        btn_row = QHBoxLayout()
        ok_btn = QPushButton('OK')
        cancel_btn = QPushButton('Cancel')
        btn_row.addStretch()
        btn_row.addWidget(ok_btn)
        btn_row.addWidget(cancel_btn)
        root.addLayout(btn_row)

        ok_btn.clicked.connect(self.dlg.accept)
        cancel_btn.clicked.connect(self.dlg.reject)
        ok_btn.setDefault(True)

    def start_after_spec(self) -> tuple[float, str]:
        try:
            val = float(self._start_edit.text())
        except ValueError:
            val = 0.0
        return val, self._start_unit.currentText()

    def duration_spec(self) -> tuple[float, str]:
        try:
            val = float(self._dur_edit.text())
        except ValueError:
            val = 1.0
        return val, self._dur_unit.currentText()

    def save_prefs(self) -> dict:
        return {
            'start_after_val':  self._start_edit.text(),
            'start_after_unit': self._start_unit.currentText(),
            'duration_val':     self._dur_edit.text(),
            'duration_unit':    self._dur_unit.currentText(),
        }

    def exec(self) -> bool:
        return bool(self.dlg.exec())


# ── Delay measurement dialog ───────────────────────────────────────────────────

class DelayMeasDialog:
    """Two-column (Trigger / Target) node-picker dialog for delay measurement.

    Each column shows all currently-displayed signal (label, raw_sig) pairs.
    Each row has a radio button to select the node and a Rise/Fall/Cross combo.
    Selecting two triggers treats them as a differential pair (times averaged).
    Selecting two targets measures each independently and reports the max.

    Selections are pre-populated from `prefs` (if provided) so state persists
    across Redo Netlist / re-simulate cycles.

    exec() → bool
    trigger_spec()    → [(raw_sig, edge, node_label), ...]   (1 or 2 entries)
    target_spec()     → [(raw_sig, edge, node_label), ...]   (1 or 2 entries)
    check_two_edges() → bool
    save_prefs()      → dict  (pass back to next __init__ call)
    """

    def __init__(self, wave_pairs: list[tuple[str, str]], parent=None,
                 prefs: dict | None = None, per_s: float | None = None):
        from PySide6.QtWidgets import (
            QDialog, QVBoxLayout, QHBoxLayout, QGridLayout,
            QScrollArea, QWidget, QRadioButton, QComboBox,
            QLabel, QPushButton, QButtonGroup, QLineEdit, QCheckBox,
        )
        from PySide6.QtCore import Qt
        from PySide6.QtGui import QDoubleValidator

        self.dlg = QDialog(parent)
        self.dlg.setWindowTitle('Delay Measurement')
        self.dlg.setMinimumWidth(700)
        self.dlg.setMinimumHeight(420)

        # wave_pairs: [(display_label, raw_sig), ...]
        self._wave_pairs = wave_pairs
        self._per_s = per_s
        prefs = prefs or {}

        root = QVBoxLayout(self.dlg)

        # Column headers
        header_row = QHBoxLayout()
        trig_hdr = QLabel('<b>TRIGGER</b>')
        targ_hdr = QLabel('<b>TARGET</b>')
        trig_hdr.setAlignment(Qt.AlignCenter)
        targ_hdr.setAlignment(Qt.AlignCenter)
        header_row.addWidget(trig_hdr)
        header_row.addSpacing(20)
        header_row.addWidget(targ_hdr)
        root.addLayout(header_row)

        # Two scroll areas side by side
        col_container = QHBoxLayout()

        self._trig_group = QButtonGroup()
        self._targ_group = QButtonGroup()
        self._trig_group.setExclusive(False)
        self._targ_group.setExclusive(False)

        self._trig_rows: list[tuple[QRadioButton, QComboBox]] = []
        self._targ_rows: list[tuple[QRadioButton, QComboBox]] = []

        # Build lookup: display_label → (edge) for pre-selecting from prefs
        saved_trig = {lbl: edge for lbl, edge in prefs.get('triggers', [])}
        saved_targ = {lbl: edge for lbl, edge in prefs.get('targets',  [])}

        for col_idx, (rows, btn_group, saved) in enumerate([
            (self._trig_rows, self._trig_group, saved_trig),
            (self._targ_rows, self._targ_group, saved_targ),
        ]):
            col_widget = QWidget()
            col_layout = QGridLayout(col_widget)
            col_layout.setSpacing(3)
            col_layout.setColumnStretch(0, 1)

            edge_items = ['Rise', 'Fall'] if col_idx == 0 else ['Rise', 'Fall', 'Cross']
            for row_i, (label, _raw_sig) in enumerate(wave_pairs):
                rb = QRadioButton(label)
                edge_combo = QComboBox()
                edge_combo.addItems(edge_items)
                edge_combo.setFixedWidth(60)
                if label in saved:
                    rb.setChecked(True)
                    saved_edge = saved[label].capitalize()
                    if saved_edge in edge_items:
                        edge_combo.setCurrentText(saved_edge)
                col_layout.addWidget(rb,         row_i, 0)
                col_layout.addWidget(edge_combo, row_i, 1)
                btn_group.addButton(rb)
                rows.append((rb, edge_combo))

            scroll = QScrollArea()
            scroll.setWidget(col_widget)
            scroll.setWidgetResizable(True)
            scroll.setMinimumWidth(300)
            col_container.addWidget(scroll)
            if col_idx == 0:
                col_container.addSpacing(20)

        root.addLayout(col_container)
        root.addSpacing(8)

        # "Measure after" + "Check 2 Edges" row
        delay_row = QHBoxLayout()
        delay_row.addStretch()
        delay_row.addWidget(QLabel('Measure after:'))
        self._delay_edit = QLineEdit(prefs.get('delay_after_val', '0'))
        self._delay_edit.setFixedWidth(70)
        self._delay_edit.setValidator(QDoubleValidator(0.0, 1e9, 6))
        self._delay_edit.setAlignment(Qt.AlignRight)
        self._delay_unit = QComboBox()
        self._delay_unit.addItems(['Per', 'ps', 'ns', 'µs'])
        self._delay_unit.setCurrentText(prefs.get('delay_unit', 'Per'))
        self._delay_unit.setFixedWidth(50)
        delay_row.addWidget(self._delay_edit)
        delay_row.addWidget(self._delay_unit)
        delay_row.addSpacing(20)
        self._check_two_edges = QCheckBox('Check 2 Edges')
        self._check_two_edges.setChecked(prefs.get('check_two_edges', False))
        delay_row.addWidget(self._check_two_edges)
        delay_row.addStretch()
        root.addLayout(delay_row)
        root.addSpacing(4)

        btn_row = QHBoxLayout()
        ok_btn     = QPushButton('OK')
        cancel_btn = QPushButton('Cancel')
        btn_row.addStretch()
        btn_row.addWidget(ok_btn)
        btn_row.addWidget(cancel_btn)
        root.addLayout(btn_row)

        ok_btn.clicked.connect(self.dlg.accept)
        cancel_btn.clicked.connect(self.dlg.reject)
        ok_btn.setDefault(True)

    def _selected_specs(self, rows: list) -> list[tuple[str, str, str]]:
        """Return [(raw_sig, edge, node_label), ...] for checked rows.

        node_label is the node name with original case from the netlist,
        extracted from the display label 'GroupName: NodeName'.
        """
        specs = []
        for i, (rb, combo) in enumerate(rows):
            if rb.isChecked():
                display_label, raw_sig = self._wave_pairs[i]
                node_label = display_label.split(': ', 1)[-1]
                text = combo.currentText()
                edge = 'rise' if text == 'Rise' else ('fall' if text == 'Fall' else 'cross')
                specs.append((raw_sig, edge, node_label))
        return specs

    def trigger_spec(self) -> list[tuple[str, str, str]]:
        return self._selected_specs(self._trig_rows)

    def target_spec(self) -> list[tuple[str, str, str]]:
        return self._selected_specs(self._targ_rows)

    def delay_after_s(self) -> float:
        """Return the 'measure after' time in seconds (0.0 if blank or invalid)."""
        try:
            val = float(self._delay_edit.text())
        except ValueError:
            return 0.0
        unit = self._delay_unit.currentText()
        if unit == 'Per':
            return val * (self._per_s or 0.0)
        return val * {'ps': 1e-12, 'ns': 1e-9, 'µs': 1e-6}.get(unit, 1e-9)

    def check_two_edges(self) -> bool:
        return self._check_two_edges.isChecked()

    def save_prefs(self) -> dict:
        """Return current dialog state for persistence across dialog opens."""
        return {
            'triggers':      [(lbl, edge) for _, edge, lbl in self.trigger_spec()],
            'targets':       [(lbl, edge) for _, edge, lbl in self.target_spec()],
            'delay_after_val': self._delay_edit.text(),
            'delay_unit':    self._delay_unit.currentText(),
            'check_two_edges': self._check_two_edges.isChecked(),
        }

    def exec(self) -> bool:
        return bool(self.dlg.exec())


class SymbolChooserDialog:
    """Simple dialog to choose a symbol name when none is supplied on the CLI."""

    def __init__(self, lib_paths: list[str]):
        from PySide6.QtWidgets import (
            QDialog, QVBoxLayout, QHBoxLayout, QLabel,
            QLineEdit, QCompleter, QPushButton,
        )
        from PySide6.QtCore import Qt

        self.dlg = QDialog()
        self.dlg.setWindowTitle('Choose Top-Level Symbol')
        self.dlg.setMinimumWidth(340)
        self.result: str = ''

        # Gather .sym names for autocomplete
        sym_names = []
        for d in lib_paths:
            for hit in Path(d).rglob('*.sym'):
                sym_names.append(hit.stem)
        sym_names = sorted(set(sym_names))

        root = QVBoxLayout(self.dlg)
        root.addWidget(QLabel('Symbol name (e.g. INV12_1X1):'))
        self._edit = QLineEdit()
        completer = QCompleter(sym_names)
        completer.setCaseSensitivity(Qt.CaseInsensitive)
        self._edit.setCompleter(completer)
        root.addWidget(self._edit)
        root.addSpacing(8)

        btn_row = QHBoxLayout()
        ok_btn     = QPushButton('OK')
        cancel_btn = QPushButton('Cancel')
        btn_row.addStretch()
        btn_row.addWidget(ok_btn)
        btn_row.addWidget(cancel_btn)
        root.addLayout(btn_row)

        ok_btn.clicked.connect(self._on_ok)
        cancel_btn.clicked.connect(self.dlg.reject)
        ok_btn.setDefault(True)

    def _on_ok(self):
        self.result = self._edit.text().strip()
        if self.result:
            self.dlg.accept()

    def exec(self) -> str | None:
        if self.dlg.exec():
            return self.result
        return None


def _spice_netlist_unchanged(nl_path: Path) -> bool:
    """True when the schematic named by <nl_path>'s `** sch_path:` header netlists (xschem, into a
    temporary directory, ~0.1 s) to the same SPICE text as <nl_path>, comment lines (`*`) and blank
    lines ignored: a schematic edit that only moved a wire or label (designer 2026-12-14). False when
    there is no header (a hand-written netlist), xschem fails, or the netlists differ."""
    import tempfile
    try:
        text = nl_path.read_text(errors='replace')
    except OSError:
        return False
    m = re.search(r'^\*\*\s*sch_path:\s*(\S+)', '\n'.join(text.splitlines()[:5]), re.M | re.I)
    if not m or not Path(m.group(1)).exists():
        return False
    body = lambda t: [ln.rstrip() for ln in t.splitlines() if ln.strip() and not ln.lstrip().startswith('*')]
    with tempfile.TemporaryDirectory(prefix='spice_fp_') as tmp:
        try:
            fresh = gen_spice_netlist(Path(m.group(1)), Path(tmp))
            return fresh is not None and body(fresh.read_text(errors='replace')) == body(text)
        except Exception as exc:
            print(f'[run_sim_ui] netlisting {m.group(1)} for comparison failed: {exc}', flush=True)
            return False


class SimulationStopped(Exception):
    """Raised by SimMainWindow._run_spice_responsive when the user stops a run."""


# Called with (simulator, module_name, wall_s, cpu_s) after every simulator
# run; SimMainWindow sets it to update the "Last run" label in its status bar.
_sim_time_listener = None


# iVerilog waveform-dump size estimate (designer, 2026-12-07), measured on TST_FILTER_3F's
# full dump of 2026-12-07 (/home/martin/.xschem/simulations/tst_filter_3f_tb.vcd):
#  - bytes per bit per period: 341,501,187 B / (113,730 hierarchy bits x 1025 periods) = 2.93;
#    replaced by each bench's own value after its first run (<proj>/verilog/dump_size.yml);
#  - viewer conversion (vcd_to_dat_files.convert): 116.8 s, peak memory 3,538,180 kB, so
#    2.92 MB/s and 10.6 bytes of memory per byte of dump;
#  - since 2026-12-07 the first view after a run converts every signal once
#    (vcd_to_dat_files.convert_all: 146,553 .dat files, 967 MB): 164.5 s, peak 3,664,312 kB,
#    so 341,235,883 B / 164.5 s = 2.07 MB/s (another conversion ran beside it for 139 s);
#    later Display clicks only select from its catalog.json (0.23 s);
#  - since 2026-12-22 only the displayed signals are converted (vcd_to_dat_files.ensure): the Rust vcd_filter copies
#    them out of the VCD first, 1,782,447,823 B in 5.5 s on TST_CMPLX_FLTR5 = 326 MB/s. The figures above then count
#    for the displayed bits' share of the file only; for all of it while vcd_filter is not built.
_VCD_BYTES_PER_BIT_PERIOD = 2.93
_VCD_CONVERT_BYTES_PER_S = 2.07e6
_VCD_RAM_PER_BYTE = 10.6
_VCD_FILTER_BYTES_PER_S = 3.2e8
_VCD_NOTICE_BYTES = 1 << 30           # notify above 1 GB of memory (designer, 2026-12-07)


_CONVERT_VCD_CODE = '''
import sys, json
sys.path.insert(0, sys.argv[1])
import vcd_to_dat_files as v
sel = json.loads(sys.argv[5])
v.ensure(sys.argv[2], sys.argv[3], sys.argv[4], sel or None)
r = v.select(sys.argv[4], sel or None)
print('@@RESULT@@' + json.dumps({'stuck': list(r[1]),
                                 'missing': list(getattr(v, 'MISSING_SELECTED', []))},
                                default=str))
'''


def _convert_vcd_in_process(vcd_path, specs_path, dat_dir, selected_signals, bench=None) -> dict:
    """vcd_to_dat_files.ensure (converts the selected signals its catalog does not hold yet) and
    select, in their own Python process: in a thread of the UI process the conversion holds the
    GIL and the window stops (designer, 2026-12-07). {'stuck': [...], 'missing': [...]}."""
    cap = mem_cap.wrap([_VENV_PYTHON, '-c', _CONVERT_VCD_CODE, str(_GEN_VERILOG_TB_DIR),
                        str(vcd_path), str(specs_path), str(dat_dir),
                        json.dumps(list(selected_signals or []))],
                       bench, 'Converting the waveforms for the viewer')
    r = subprocess.run(cap.cmd, cwd=str(_GEN_VERILOG_TB_DIR), capture_output=True, text=True)
    out = r.stdout.splitlines()
    for line in out:
        if not line.startswith('@@RESULT@@'):
            print(line)
    if cap.tripped(r.returncode):
        raise mem_cap.CapExceeded(cap.bench, cap.what)
    if r.returncode != 0:
        raise RuntimeError(f'vcd_to_dat_files.convert exited {r.returncode}:\n'
                           + r.stderr[-3000:])
    res = next((l for l in reversed(out) if l.startswith('@@RESULT@@')), None)
    if res is None:
        raise RuntimeError('vcd_to_dat_files.convert gave no result:\n' + r.stderr[-3000:])
    return json.loads(res[len('@@RESULT@@'):])


def _vcd_filter_built() -> bool:
    """Whether the viewer's conversion reads only the displayed signals (vcd_to_dat_files.filter_built)."""
    if str(_GEN_VERILOG_TB_DIR) not in sys.path:
        sys.path.insert(0, str(_GEN_VERILOG_TB_DIR))
    import vcd_to_dat_files
    return vcd_to_dat_files.filter_built()


def _fmt_bytes(n: float) -> str:
    for unit in ('B', 'kB', 'MB', 'GB', 'TB'):
        if n < 1000 or unit == 'TB':
            return f'{n:.0f} {unit}' if unit == 'B' else f'{n:.1f} {unit}'
        n /= 1000.0
    return f'{n:.1f} TB'


def _hier_net_width(sc, net: str) -> int:
    w = sc.widths.get(net)
    return abs(w[0] - w[1]) + 1 if w else 1


def _hier_bits(sc, memo: dict | None = None) -> int:
    """Bits of every port and net of sc and of every instance below it (a 2-d bus counts
    1 bit per name, as SubcktInfo.widths holds only 1-d buses; the calibration absorbs it)."""
    memo = {} if memo is None else memo
    if sc.name in memo:
        return memo[sc.name]
    n = sum(_hier_net_width(sc, x) for x in set(sc.ports) | set(sc.internal_nets))
    for inst in sc.instances:
        ch = sc.children.get(inst['subckt'])
        if ch is not None:
            n += _hier_bits(ch, memo)
    memo[sc.name] = n
    return n


def _specs_periods(specs_path: Path) -> float | None:
    """FinishTime of an iVerilog spec YAML in periods (e.g. '1025*PER' -> 1025)."""
    try:
        spec = rd_yml(str(specs_path)) or {}
        const = spec.get('Constants') or {}
        if isinstance(const, list):
            const = {k: v for k, v in const}
        per = float(const.get('PER', 0)) or None
        expr = str(spec.get('FinishTime', ''))
        if per is None or not expr:
            return None
        expr = re.sub(r'\bPER\b', repr(per), expr)
        if not re.fullmatch(r'[\d.\s*+\-/()eE]+', expr):
            return None
        return float(eval(expr, {'__builtins__': {}})) / per
    except Exception:
        return None


_RESULTS_TXT = '''$title
$info
Saved $when from $bench

$table
'''


def _save_results_table(parent, tbl, title: str, info: str, bench_dir: Path, stem: str) -> None:
    """Save… of a results window: the table as aligned text (.txt) or CSV (.csv), with the
    window's title and measurement window above it."""
    from PySide6.QtWidgets import QFileDialog
    from string import Template
    default = Path(bench_dir) / f'{stem}_{time.strftime("%Y%m%d_%H%M")}.txt'
    path, _ = QFileDialog.getSaveFileName(parent, f'Save {title}', str(default),
                                          'Text (*.txt);;CSV (*.csv)')
    if not path:
        return
    headers = [tbl.horizontalHeaderItem(c).text() for c in range(tbl.columnCount())]
    rows = [[(tbl.item(r, c).text() if tbl.item(r, c) is not None else '')
             for c in range(tbl.columnCount())] for r in range(tbl.rowCount())]
    if path.lower().endswith('.csv'):
        import csv
        with open(path, 'w', newline='') as fp:
            w = csv.writer(fp)
            w.writerow(headers)
            w.writerows(rows)
    else:
        widths = [max(len(x) for x in col) for col in zip(headers, *rows)]
        line = lambda cells: '  '.join(c.ljust(n) for c, n in zip(cells, widths)).rstrip()
        table = '\n'.join([line(headers), line(['-' * n for n in widths])] + [line(r) for r in rows])
        Path(path).write_text(Template(_RESULTS_TXT).substitute(
            title=title, info=info, when=time.strftime('%Y-%m-%d %H:%M'),
            bench=str(bench_dir), table=table))
    print(f'[run_sim_ui] {title} saved to {path}')


def _report_sim_wall_time(simulator: str, module_name: str, seconds: float,
                          cpu: float | None = None) -> None:
    """Print one simulator run's wall-clock (and CPU) time, in a fixed format
    so runs of SPICE, iVerilog and Swift can be compared (grep '^[sim_time]').

    SPICE: the ngspice -b run only. iVerilog: makeTB.py (iverilog compile +
    vvp + vcd2fst); its VCD -> change-list conversion afterwards is reported
    separately as iVerilog-VCD-convert. Swift: the SimRun process (circuit
    load + simulation + writing its change list). CPU is user + system time
    of the simulator process(es); above wall time means several cores.
    """
    cpu_txt = f' (CPU {cpu:.2f} s)' if cpu is not None else ''
    print(f'[sim_time] {simulator} {module_name}: {seconds:.2f} s{cpu_txt}', flush=True)
    if _sim_time_listener is not None:
        try:
            _sim_time_listener(simulator, module_name, seconds, cpu)
        except Exception as exc:                      # never break a run over a label
            print(f'[run_sim_ui] last-run label update failed: {exc}')


# ══════════════════════════════════════════════════════════════════════════════
# Group 5a — Source parameter dialogs (PULSE, SINE, PWL)
# ══════════════════════════════════════════════════════════════════════════════

class PulseParamsDialog:
    """Modal form for PULSE(V1 V2 TD TR TF PW PER NP) parameters."""

    _FIELDS = [
        ('v1',  'V1  (initial value)',      '0'),
        ('v2',  'V2  (pulsed value)',       "'VDD'"),
        ('td',  'TD  (delay)',              '0'),
        ('tr',  'TR  (rise time)',          '1p'),
        ('tf',  'TF  (fall time)',          '1p'),
        ('pw',  'PW  (pulse width)',        '4p'),
        ('per', 'PER (period)',             '10p'),
        ('np',  'NP  (# pulses, blank=∞)', ''),
    ]

    def __init__(self, spec: dict, parent=None, defaults_key: str = 'pulse_defaults'):
        from PySide6.QtWidgets import (
            QDialog, QFormLayout, QVBoxLayout, QHBoxLayout,
            QLineEdit, QPushButton, QLabel,
        )
        self._defaults_key = defaults_key
        self._dlg = QDialog(parent)
        self._dlg.setWindowTitle('PULSE Parameters')
        self._dlg.setMinimumWidth(360)

        vbox = QVBoxLayout(self._dlg)
        form = QFormLayout()
        self._edits: dict[str, QLineEdit] = {}
        gd = getattr(glbls, defaults_key, glbls.pulse_defaults)
        for key, label, hardcoded_default in self._FIELDS:
            edit = QLineEdit(str(spec.get(key, gd.get(key, hardcoded_default))))
            self._edits[key] = edit
            form.addRow(label, edit)
        vbox.addLayout(form)

        self._preview = QLabel()
        self._preview.setWordWrap(True)
        vbox.addWidget(self._preview)
        for edit in self._edits.values():
            edit.textChanged.connect(self._refresh_preview)
        self._refresh_preview()

        btn_row = QHBoxLayout()
        inv_btn = QPushButton('Invert V1↔V2')
        inv_btn.clicked.connect(self._invert_v1v2)
        ok_btn = QPushButton('OK');  ok_btn.setDefault(True)
        ca_btn = QPushButton('Cancel')
        btn_row.addWidget(inv_btn)
        btn_row.addStretch()
        btn_row.addWidget(ok_btn)
        btn_row.addWidget(ca_btn)
        vbox.addLayout(btn_row)
        ok_btn.clicked.connect(self._dlg.accept)
        ca_btn.clicked.connect(self._dlg.reject)

    def _invert_v1v2(self):
        v1 = self._edits['v1'].text()
        self._edits['v1'].setText(self._edits['v2'].text())
        self._edits['v2'].setText(v1)

    def _refresh_preview(self):
        v = {k: e.text().strip() for k, e in self._edits.items()}
        args = f'{v["v1"]} {v["v2"]} {v["td"]} {v["tr"]} {v["tf"]} {v["pw"]} {v["per"]}'
        if v['np']:
            args += f' {v["np"]}'
        self._preview.setText(f'<code>PULSE({args})</code>')

    def exec(self) -> dict | None:
        if self._dlg.exec():
            result = {k: e.text().strip() for k, e in self._edits.items()}
            setattr(glbls, self._defaults_key, result)
            sv2glbls(self._defaults_key)
            return result
        return None


class SineParamsDialog:
    """Modal form for SIN(VO VA FREQ TD THETA PHASE) parameters."""

    _FIELDS = [
        ('vo',    'VO    (DC offset)',   '0'),
        ('va',    'VA    (amplitude)',   "'VDD'"),
        ('freq',  'FREQ  (frequency)',   '1g'),
        ('td',    'TD    (delay)',       '0'),
        ('theta', 'THETA (damping)',     '0'),
        ('phase', 'PHASE (degrees)',     '0'),
    ]

    def __init__(self, spec: dict, parent=None):
        from PySide6.QtWidgets import (
            QDialog, QFormLayout, QVBoxLayout, QHBoxLayout,
            QLineEdit, QPushButton, QLabel,
        )
        self._dlg = QDialog(parent)
        self._dlg.setWindowTitle('SIN Parameters')
        self._dlg.setMinimumWidth(360)

        vbox = QVBoxLayout(self._dlg)
        form = QFormLayout()
        self._edits: dict[str, QLineEdit] = {}
        gd = glbls.sine_defaults
        for key, label, hardcoded_default in self._FIELDS:
            edit = QLineEdit(str(spec.get(key, gd.get(key, hardcoded_default))))
            self._edits[key] = edit
            form.addRow(label, edit)
        vbox.addLayout(form)

        self._preview = QLabel()
        self._preview.setWordWrap(True)
        vbox.addWidget(self._preview)
        for edit in self._edits.values():
            edit.textChanged.connect(self._refresh_preview)
        self._refresh_preview()

        btn_row = QHBoxLayout()
        ok_btn = QPushButton('OK');  ok_btn.setDefault(True)
        ca_btn = QPushButton('Cancel')
        btn_row.addStretch()
        btn_row.addWidget(ok_btn)
        btn_row.addWidget(ca_btn)
        vbox.addLayout(btn_row)
        ok_btn.clicked.connect(self._dlg.accept)
        ca_btn.clicked.connect(self._dlg.reject)

    def _refresh_preview(self):
        v = {k: e.text().strip() for k, e in self._edits.items()}
        self._preview.setText(
            f'<code>SIN({v["vo"]} {v["va"]} {v["freq"]} '
            f'{v["td"]} {v["theta"]} {v["phase"]})</code>'
        )

    def exec(self) -> dict | None:
        if self._dlg.exec():
            result = {k: e.text().strip() for k, e in self._edits.items()}
            glbls.sine_defaults = result
            sv2glbls('sine_defaults')
            return result
        return None


class PwlDialog:
    """Dialog for specifying PWL source data — two tabs plus a persistent
    'Edit Graphically…' action:

    • File      — YAML file path; accepts [[t, v], …] lists or waveform_edit format.
    • Table     — editable (time, voltage) rows with + / − buttons.
    • Edit Graphically… — a button below the tabs (present regardless of
      which tab is active) that opens the in-process "Waveform Edit"
      continuous-voltage editor (lib.pwl_wave_editor.PwlEditorDialog).
      It is the dialog's default button, so a single Enter right after
      "Edit…" is clicked on a PWL row opens the graphical editor directly
      -- it deliberately does NOT live inside a tab page, since a
      tab-page button is only reachable if that specific tab happens to
      be showing, which defeats "a single Enter always works".

    OK always returns points from whichever tab (File/Table) is currently
    active; the graphical editor's own Save writes its result into the
    Table tab, so OK-after-graphical-edit reads it from there.
    """

    def __init__(self, port: str, spec: dict, params: dict,
                 tstop_str: str, per_s: float | None = None, parent=None):
        from PySide6.QtWidgets import (
            QDialog, QTabWidget, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
            QLineEdit, QPushButton, QLabel, QTableWidget, QTableWidgetItem,
            QHeaderView,
        )
        from PySide6.QtCore import Qt

        self._port      = port
        self._params    = params
        self._per_s     = per_s
        self._tstop_str = tstop_str
        self._vdd_v = _vdd_token(params)
        try:
            self._tr_s = _spice_val_to_float(str(params.get('TR', '1p')))
        except ValueError:
            self._tr_s = 1e-12

        self._dlg = QDialog(parent)
        self._dlg.setWindowTitle(f'PWL Editor — {port}')
        self._dlg.setMinimumSize(500, 380)

        outer = QVBoxLayout(self._dlg)
        tabs  = QTabWidget()
        outer.addWidget(tabs, stretch=1)
        self._tabs = tabs

        # ── Tab 1: File ───────────────────────────────────────────────────────
        file_w      = QWidget()
        file_layout = QGridLayout(file_w)
        file_layout.addWidget(QLabel('YAML file path:'), 0, 0)
        self._file_edit = QLineEdit()
        file_layout.addWidget(self._file_edit, 0, 1)
        browse_btn = QPushButton('Browse…')
        browse_btn.clicked.connect(self._browse_file)
        file_layout.addWidget(browse_btn, 0, 2)
        file_layout.addWidget(
            QLabel('Accepts [[t, v], …] or waveform_edit YAML (Constants/TimeSpcs).'),
            1, 0, 1, 3,
        )
        file_layout.setRowStretch(2, 1)
        tabs.addTab(file_w, 'File')

        # ── Tab 2: Table ──────────────────────────────────────────────────────
        tbl_w    = QWidget()
        tbl_vbox = QVBoxLayout(tbl_w)
        self._tbl = QTableWidget(0, 2)
        self._tbl.setHorizontalHeaderLabels(['Time', 'Voltage'])
        self._tbl.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self._tbl.verticalHeader().setVisible(False)
        tbl_vbox.addWidget(self._tbl)
        tbl_btn_row = QHBoxLayout()
        add_btn = QPushButton('+  Add row')
        del_btn = QPushButton('−  Delete last row')
        add_btn.clicked.connect(lambda: self._add_table_row())
        del_btn.clicked.connect(self._del_table_row)
        tbl_btn_row.addWidget(add_btn)
        tbl_btn_row.addWidget(del_btn)
        tbl_btn_row.addStretch()
        tbl_vbox.addLayout(tbl_btn_row)
        tabs.addTab(tbl_w, 'Table')

        # Pre-populate table from existing PWL spec
        init_points = (
            spec.get('points', [])
            if isinstance(spec, dict) and spec.get('type') == 'PWL' else []
        )
        if init_points:
            for t_str, v_str in init_points:
                self._add_table_row(str(t_str), str(v_str))
        else:
            self._add_table_row('0', '0')
            self._add_table_row()   # time defaults to '1*PER' — see _add_table_row

        # ── Edit Graphically… (persistent, default button — see class docstring) ──
        gfx_row = QHBoxLayout()
        gfx_btn = QPushButton('Edit Graphically…')
        gfx_btn.setDefault(True)
        gfx_btn.setAutoDefault(True)
        gfx_btn.clicked.connect(self._launch_gfx)
        gfx_row.addWidget(gfx_btn)
        gfx_row.addWidget(QLabel(
            f'Continuous-voltage PWL editor for <b>{port}</b> '
            f'(finish = {tstop_str}). Press Enter to open it.'
        ))
        gfx_row.addStretch()
        outer.addLayout(gfx_row)

        # ── OK / Cancel ───────────────────────────────────────────────────────
        btn_row = QHBoxLayout()
        ok_btn  = QPushButton('OK')
        ok_btn.setAutoDefault(False)
        ok_btn.setDefault(False)
        ca_btn  = QPushButton('Cancel')
        ca_btn.setAutoDefault(False)
        btn_row.addStretch()
        btn_row.addWidget(ok_btn)
        btn_row.addWidget(ca_btn)
        outer.addLayout(btn_row)
        ok_btn.clicked.connect(self._dlg.accept)
        ca_btn.clicked.connect(self._dlg.reject)

        # Default to the Table tab — File is a rarely-needed bulk-import
        # path and shouldn't be the first thing a user sees/has to figure
        # out; Table is the quickest way to just type in a couple of points.
        tabs.setCurrentIndex(1)

    def _browse_file(self):
        from PySide6.QtWidgets import QFileDialog
        path, _ = QFileDialog.getOpenFileName(
            self._dlg, 'Open YAML', '', 'YAML Files (*.yml *.yaml);;All Files (*)'
        )
        if path:
            self._file_edit.setText(path)

    def _add_table_row(self, t_val: str | None = None, v_val: str = ''):
        """Add a Table-tab row. With no explicit t_val (e.g. "+ Add row"),
        default the Time cell to an N*PER expression rather than leaving it
        blank — PER is already a real .param in these testbenches, so
        typing period-relative times (which the Table tab already accepts
        verbatim, passed straight through into the SPICE PWL(...) source)
        is the natural default rather than something the user has to
        already know to try."""
        from PySide6.QtWidgets import QTableWidgetItem
        r = self._tbl.rowCount()
        if t_val is None:
            t_val = '0' if r == 0 else f'{r}*PER'
        self._tbl.insertRow(r)
        self._tbl.setItem(r, 0, QTableWidgetItem(t_val))
        self._tbl.setItem(r, 1, QTableWidgetItem(v_val))

    def _del_table_row(self):
        if self._tbl.rowCount() > 1:
            self._tbl.removeRow(self._tbl.rowCount() - 1)

    def _launch_gfx(self):
        prev_points = self._collect_table_points()
        prev_spec   = {'type': 'PWL', 'points': prev_points} if prev_points else {}
        result = PwlEditorDialog(
            self._port, prev_spec, self._tstop_str, self._vdd_v,
            per_s=self._per_s, parent=self._dlg,
        ).exec_result()
        if result is not None:
            gfx_points = result.get('points', [])
            # Reflect the new points on the Table tab, which is what OK
            # reads from afterward (see class docstring).
            self._tbl.setRowCount(0)
            for t_str, v_str in gfx_points:
                self._add_table_row(str(t_str), str(v_str))
            self._tabs.setCurrentIndex(1)

    def _collect_table_points(self) -> list:
        points = []
        for r in range(self._tbl.rowCount()):
            t_item = self._tbl.item(r, 0)
            v_item = self._tbl.item(r, 1)
            t = t_item.text().strip() if t_item else ''
            v = v_item.text().strip() if v_item else ''
            if t and v:
                points.append([t, v])
        return points

    def _collect_file_points(self) -> list | None:
        path = self._file_edit.text().strip()
        if not path:
            return None
        try:
            data = rd_yml(path)
        except Exception:
            return None
        if isinstance(data, list):
            pts = []
            for item in data:
                if isinstance(item, (list, tuple)) and len(item) >= 2:
                    pts.append([str(item[0]), str(item[1])])
            return pts or None
        if isinstance(data, dict):
            return _waveform_yaml_to_pwl(data, self._port, self._vdd_v, tr_s=self._tr_s)
        return None

    def exec(self) -> dict | None:
        if not self._dlg.exec():
            return None
        # Only File (0) and Table (1) remain as tabs; Edit Graphically…
        # writes its result into the Table tab (see _launch_gfx), so OK
        # after a graphical edit reads it from there like any manual edit.
        if self._tabs.currentIndex() == 0:
            points = self._collect_file_points()
        else:
            points = self._collect_table_points()
        if not points:
            return None
        return {'type': 'PWL', 'points': points}


class ParamsDialog:
    """Modal dialog for editing the per-symbol .param values.

    Shows every parameter as an editable row (name | value | − button).
    A '+ Add' button appends a new empty row.
    Save & Close writes the result back to params.yml and updates the caller's
    params dict; Cancel discards all changes.
    """

    def __init__(self, params: dict, parent=None):
        from PySide6.QtWidgets import (
            QDialog, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
            QPushButton, QHeaderView, QLabel,
        )
        from PySide6.QtCore import Qt

        self._dlg = QDialog(parent)
        self._dlg.setWindowTitle('Circuit Parameters')
        self._dlg.setMinimumWidth(440)
        self._dlg.setMinimumHeight(340)

        root = QVBoxLayout(self._dlg)
        root.addWidget(QLabel('Edit .param values used in sources and testbench:'))
        root.addSpacing(4)

        self._tbl = QTableWidget(0, 3)
        self._tbl.setHorizontalHeaderLabels(['Parameter', 'Value', ''])
        hdr = self._tbl.horizontalHeader()
        hdr.setSectionResizeMode(0, QHeaderView.Stretch)
        hdr.setSectionResizeMode(1, QHeaderView.Stretch)
        hdr.setSectionResizeMode(2, QHeaderView.Fixed)
        self._tbl.setColumnWidth(2, 32)
        self._tbl.verticalHeader().setVisible(False)
        root.addWidget(self._tbl, stretch=1)

        for name, val in params.items():
            self._add_row(str(name), str(val))

        add_btn = QPushButton('+  Add parameter')
        add_btn.clicked.connect(lambda: self._add_row('', ''))
        root.addWidget(add_btn)
        root.addSpacing(4)

        btn_row = QHBoxLayout()
        save_btn = QPushButton('Save && Close')
        ca_btn   = QPushButton('Cancel')
        btn_row.addStretch()
        btn_row.addWidget(save_btn)
        btn_row.addWidget(ca_btn)
        root.addLayout(btn_row)

        save_btn.clicked.connect(self._dlg.accept)
        ca_btn.clicked.connect(self._dlg.reject)
        save_btn.setDefault(True)

    def _add_row(self, name: str, val: str):
        from PySide6.QtWidgets import QTableWidgetItem, QPushButton
        row = self._tbl.rowCount()
        self._tbl.insertRow(row)
        self._tbl.setItem(row, 0, QTableWidgetItem(name))
        self._tbl.setItem(row, 1, QTableWidgetItem(val))
        del_btn = QPushButton('−')
        del_btn.setFixedWidth(28)
        del_btn.clicked.connect(lambda _, b=del_btn: self._del_row_by_widget(b))
        self._tbl.setCellWidget(row, 2, del_btn)

    def _del_row_by_widget(self, widget):
        for row in range(self._tbl.rowCount()):
            if self._tbl.cellWidget(row, 2) is widget:
                self._tbl.removeRow(row)
                break

    def get_params(self) -> dict:
        result = {}
        for row in range(self._tbl.rowCount()):
            name_item = self._tbl.item(row, 0)
            val_item  = self._tbl.item(row, 1)
            name = name_item.text().strip() if name_item else ''
            val  = val_item.text().strip() if val_item else ''
            if name:
                result[name] = val
        return result

    def exec(self) -> dict | None:
        if self._dlg.exec():
            return self.get_params()
        return None


class NodesetDialog:
    """Modal dialog for the bench's initial node voltages (<bench>/nodeset.yml).

    Rows are node | value | −. A node is typed with completion from the netlist's
    nodes; a bus range (xosc.php[0:3]) stands for every bit. Values may be numbers
    or .param expressions (VDD, VOSC*0.5). The mode chooses between .nodeset
    (a starting guess for the operating point) and .ic + uic (the voltages at
    t = 0; the operating point is skipped). Save & Close refuses names that are
    not nodes of the netlist. Plan: ~/.claude/plans/nodeset-initial-node-voltages.md.
    """

    _MODES = [('nodeset', '.nodeset: starting guess for the operating point'),
              ('ic',      '.ic + uic: voltages at t = 0, no operating point')]

    def __init__(self, nodeset: dict, known_nodes: set[str], parent=None):
        from PySide6.QtWidgets import (
            QDialog, QVBoxLayout, QHBoxLayout, QTableWidget, QPushButton,
            QHeaderView, QLabel, QComboBox,
        )
        self._known = known_nodes
        self._dlg = QDialog(parent)
        self._dlg.setWindowTitle('Initial Node Voltages')
        self._dlg.setMinimumWidth(520)
        self._dlg.setMinimumHeight(340)

        root = QVBoxLayout(self._dlg)
        root.addWidget(QLabel('Node (bus ranges like xosc.php[0:3] allowed) and its voltage '
                              '(number or .param expression):'))
        self._mode = QComboBox()
        for key, text in self._MODES:
            self._mode.addItem(text, key)
        self._mode.setCurrentIndex(1 if nodeset.get('mode') == 'ic' else 0)
        root.addWidget(self._mode)

        self._tbl = QTableWidget(0, 3)
        self._tbl.setHorizontalHeaderLabels(['Node', 'Value', ''])
        hdr = self._tbl.horizontalHeader()
        hdr.setSectionResizeMode(0, QHeaderView.Stretch)
        hdr.setSectionResizeMode(1, QHeaderView.Stretch)
        hdr.setSectionResizeMode(2, QHeaderView.Fixed)
        self._tbl.setColumnWidth(2, 32)
        self._tbl.verticalHeader().setVisible(False)
        root.addWidget(self._tbl, stretch=1)

        for name, val in nodeset.get('nodes', {}).items():
            self._add_row(str(name), str(val))

        add_btn = QPushButton('+  Add node')
        add_btn.clicked.connect(lambda: self._add_row('', ''))
        root.addWidget(add_btn)

        btn_row = QHBoxLayout()
        save_btn = QPushButton('Save && Close')
        ca_btn   = QPushButton('Cancel')
        btn_row.addStretch()
        btn_row.addWidget(save_btn)
        btn_row.addWidget(ca_btn)
        root.addLayout(btn_row)
        save_btn.clicked.connect(self._on_save)
        ca_btn.clicked.connect(self._dlg.reject)
        save_btn.setDefault(True)

    def _add_row(self, name: str, val: str):
        from PySide6.QtWidgets import QLineEdit, QPushButton, QCompleter
        from PySide6.QtCore import Qt
        row = self._tbl.rowCount()
        self._tbl.insertRow(row)
        node_ed = QLineEdit(name)
        comp = QCompleter(sorted(self._known), node_ed)
        comp.setCaseSensitivity(Qt.CaseInsensitive)
        comp.setFilterMode(Qt.MatchContains)
        node_ed.setCompleter(comp)
        self._tbl.setCellWidget(row, 0, node_ed)
        self._tbl.setCellWidget(row, 1, QLineEdit(val))
        del_btn = QPushButton('−')
        del_btn.setFixedWidth(28)
        del_btn.clicked.connect(lambda _, b=del_btn: self._del_row_by_widget(b))
        self._tbl.setCellWidget(row, 2, del_btn)
        if not name:
            node_ed.setFocus()

    def _del_row_by_widget(self, widget):
        for row in range(self._tbl.rowCount()):
            if self._tbl.cellWidget(row, 2) is widget:
                self._tbl.removeRow(row)
                break

    def get_nodeset(self) -> dict:
        nodes = {}
        for row in range(self._tbl.rowCount()):
            name = self._tbl.cellWidget(row, 0).text().strip().lower()
            val  = self._tbl.cellWidget(row, 1).text().strip()
            if name and val:
                nodes[name] = val
        return {'mode': self._mode.currentData(), 'nodes': nodes}

    def _on_save(self):
        from PySide6.QtWidgets import QMessageBox
        from lib.spice_tb import expand_node_range
        bad = [n for name in self.get_nodeset()['nodes']
               for n in expand_node_range(name) if n not in self._known]
        if bad and self._known:
            QMessageBox.warning(self._dlg, 'Initial Node Voltages',
                                'Not nodes of the netlist:\n  ' + '\n  '.join(bad[:20]))
            return
        self._dlg.accept()

    def exec(self) -> dict | None:
        if self._dlg.exec():
            return self.get_nodeset()
        return None


class SourcesDialog:
    """Configure independent voltage sources for each DUT port.

    Columns: Port | Dir | Type | Value / Edit
    Type choices: DC, PULSE, SINE, PWL, Placeholder.
    For non-tran sim types, type defaults to DC but remains editable.
    """

    _TYPES = ('DC', 'PULSE', 'SINE', 'PWL', 'Placeholder', 'NODE')

    def __init__(self, top: SubcktInfo, source_vals: dict, params: dict,
                 sim_type: str = 'op', parent=None):
        from PySide6.QtWidgets import (
            QDialog, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
            QPushButton, QHeaderView, QComboBox, QLineEdit, QLabel,
        )
        from PySide6.QtCore import Qt

        self._top      = top
        self._params   = params
        self._sim_type = sim_type
        self._ports    = top.ports

        # Per-row direction list — used by _refresh_value_widget and _on_type_changed.
        self._directions: list[str] = [
            top.port_dirs.get(p, 'in') for p in self._ports
        ]

        # Internal state: one mutable dict per port.
        # Output ports are forced to the neutral empty-DC spec so no V source
        # is ever emitted for them, overriding any stale saved value.
        self._specs: list[dict] = []
        for port, direction in zip(self._ports, self._directions):
            if direction == 'out':
                self._specs.append({'type': 'DC', 'v': ''})
            else:
                raw = source_vals.get(port)
                if isinstance(raw, dict):
                    self._specs.append(dict(raw))
                elif isinstance(raw, str):
                    self._specs.append({'type': 'DC', 'v': raw})
                else:
                    self._specs.append(
                        _suggest_source_spec(port, direction, params)
                    )

        self._dlg = QDialog(parent)
        self._dlg.setWindowTitle('Edit Input Signals')
        self._dlg.setMinimumWidth(580)
        self._dlg.setMinimumHeight(300)

        root = QVBoxLayout(self._dlg)

        self._table = QTableWidget(len(self._ports), 4)
        self._table.setHorizontalHeaderLabels(['Port', 'Dir', 'Type', 'Value / Edit'])
        hdr = self._table.horizontalHeader()
        hdr.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        hdr.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        hdr.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        hdr.setSectionResizeMode(3, QHeaderView.Stretch)
        self._table.verticalHeader().setVisible(False)

        for row, (port, direction) in enumerate(zip(self._ports, self._directions)):
            port_item = QTableWidgetItem(port)
            port_item.setFlags(Qt.ItemIsEnabled)
            dir_item  = QTableWidgetItem(direction)
            dir_item.setFlags(Qt.ItemIsEnabled)
            self._table.setItem(row, 0, port_item)
            self._table.setItem(row, 1, dir_item)

            combo = QComboBox()
            combo.addItems(self._TYPES)
            combo.setCurrentText(self._specs[row].get('type', 'DC'))
            if direction == 'out':
                combo.setEnabled(False)
            combo.currentTextChanged.connect(
                lambda t, r=row: self._on_type_changed(r, t)
            )
            self._table.setCellWidget(row, 2, combo)
            self._refresh_value_widget(row)

        root.addWidget(self._table)

        self._buses = _detect_buses(self._ports, self._top.port_dirs)
        for base, members in self._buses.items():
            hi, lo = members[0][0], members[-1][0]
            bus_row = QHBoxLayout()
            bus_row.addWidget(QLabel(f'{base}[{hi}:{lo}] hex:'))
            edit = QLineEdit()
            edit.setPlaceholderText('0x...')
            readback = self._bus_hex_readback(members)
            if readback is not None:
                edit.setText(readback)
            apply_btn = QPushButton('Apply')
            apply_btn.clicked.connect(
                lambda _, m=members, e=edit: self._apply_bus_hex(m, e)
            )
            edit.returnPressed.connect(apply_btn.click)
            bus_row.addWidget(edit)
            bus_row.addWidget(apply_btn)
            bus_row.addStretch()
            root.addLayout(bus_row)

        btn_row = QHBoxLayout()
        sv_btn  = QPushButton('Save Inputs');  sv_btn.setDefault(True)
        ca_btn  = QPushButton('Cancel')
        btn_row.addStretch()
        btn_row.addWidget(sv_btn)
        btn_row.addWidget(ca_btn)
        root.addLayout(btn_row)
        sv_btn.clicked.connect(self._dlg.accept)
        ca_btn.clicked.connect(self._dlg.reject)

    def _on_type_changed(self, row: int, type_str: str):
        if self._directions[row] == 'out':
            return
        self._specs[row]['type'] = type_str
        self._refresh_value_widget(row)

    def _refresh_value_widget(self, row: int):
        from PySide6.QtWidgets import QLineEdit, QPushButton, QLabel
        from PySide6.QtCore import Qt
        if self._directions[row] == 'out':
            lbl = QLabel('  N/A')
            lbl.setEnabled(False)
            self._table.setCellWidget(row, 3, lbl)
            return
        spec  = self._specs[row]
        stype = spec.get('type', 'DC')
        if stype == 'DC':
            edit = QLineEdit(spec.get('v', ''))
            edit.textChanged.connect(lambda t, r=row: self._specs[r].update({'v': t}))
            self._table.setCellWidget(row, 3, edit)
        elif stype in ('PULSE', 'SINE'):
            btn = QPushButton('Edit…')
            btn.clicked.connect(lambda _, r=row, t=stype: self._open_param_dlg(r, t))
            self._table.setCellWidget(row, 3, btn)
        elif stype == 'PWL':
            btn = QPushButton('Edit…')
            btn.clicked.connect(lambda _, r=row: self._open_pwl_dlg(r))
            self._table.setCellWidget(row, 3, btn)
        elif stype == 'NODE':
            edit = QLineEdit(spec.get('node', ''))
            edit.setPlaceholderText('node name (e.g. QN)')
            edit.textChanged.connect(lambda t, r=row: self._specs[r].update({'node': t}))
            self._table.setCellWidget(row, 3, edit)
        else:  # Placeholder
            lbl = QLabel('  placeholder')
            lbl.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)
            self._table.setCellWidget(row, 3, lbl)

    def _open_param_dlg(self, row: int, stype: str):
        spec = self._specs[row]
        if stype == 'PULSE':
            ptype = _port_type(self._ports[row])
            dk = ('clk_defaults' if ptype == 'clk'
                  else 'reset_defaults' if ptype == 'reset'
                  else 'pulse_defaults')
            result = PulseParamsDialog(spec, parent=self._dlg, defaults_key=dk).exec()
        else:
            result = SineParamsDialog(spec, parent=self._dlg).exec()
        if result is not None:
            self._specs[row].update(result)

    def _open_pwl_dlg(self, row: int):
        tstop  = str(glbls.sim_params.get('tran', {}).get('tstop', '24p'))
        # Resolve PER the same way the rest of this codebase does (FCLK
        # first, e.g. glbls.Per = _per_from_params(...)) rather than a
        # naive params['PER'] float-parse -- PER is commonly a symbolic
        # expression like '1.0/FCLK', not a plain number.
        per_s = _per_from_params(self._params)
        result = PwlDialog(
            self._ports[row], self._specs[row], self._params, tstop,
            per_s=per_s, parent=self._dlg,
        ).exec()
        if result is not None:
            self._specs[row] = result

    def _bus_hex_readback(self, members: list[tuple[int, str]]) -> str | None:
        """Return the current hex value for a bus if every bit is a clean DC 0/VDD spec."""
        val = 0
        for idx, port in members:
            spec = self._specs[self._ports.index(port)]
            if spec.get('type') != 'DC':
                return None
            v = spec.get('v', '').strip()
            if v == "'VDD'":
                val |= (1 << idx)
            elif v != '0':
                return None
        return f'0x{val:X}'

    def _apply_bus_hex(self, members: list[tuple[int, str]], edit):
        text = edit.text().strip()
        try:
            val = int(text, 16) if text else 0
        except ValueError:
            return
        for idx, port in members:
            row = self._ports.index(port)
            bit = (val >> idx) & 1
            self._specs[row] = {'type': 'DC', 'v': "'VDD'" if bit else '0'}
            combo = self._table.cellWidget(row, 2)
            if combo is not None:
                combo.blockSignals(True)
                combo.setCurrentText('DC')
                combo.blockSignals(False)
            self._refresh_value_widget(row)

    def get_source_vals(self) -> dict[str, dict]:
        return {port: dict(spec) for port, spec in zip(self._ports, self._specs)}

    def exec(self) -> dict | None:
        if self._dlg.exec():
            return self.get_source_vals()
        return None


class CoverageDialog:
    """Configure a Coverage stimulus-generation run for the DUT's driven
    input ports (see docs/Coverage_Testbenches.md). exec() returns
    {'mode': 'binary'|'gray'|'random'|'all_pairs', 'num_periods': int, 'seed': int|str|None,
     'invert': bool} or None on cancel.
    """

    _MODES = (
        ('binary', 'Binary Count'),
        ('gray',   'Gray Code Count'),
        ('random', 'Random Inputs'),
        ('all_pairs', 'All (old, new) Input Pairs'),
    )

    # Used when the project has no saved Coverage settings yet.
    _DEFAULTS = {'mode': 'random', 'invert': True, 'num_periods': 130}

    def __init__(self, circuit: str, driven_ports: list[str], saved: dict, parent=None):
        from PySide6.QtWidgets import (
            QDialog, QVBoxLayout, QHBoxLayout, QLabel, QRadioButton,
            QButtonGroup, QLineEdit, QPushButton, QGroupBox, QCheckBox,
        )

        self._dlg = QDialog(parent)
        self._dlg.setWindowTitle('Coverage Testbench')
        self._dlg.setMinimumWidth(420)

        root = QVBoxLayout(self._dlg)
        root.addWidget(QLabel(f'circuit = <b>{circuit}</b>'))
        ports_str = ', '.join(driven_ports) if driven_ports else '(none)'
        info = QLabel(f'Driven inputs ({len(driven_ports)}): {ports_str}')
        info.setWordWrap(True)
        root.addWidget(info)

        mode_box  = QGroupBox('Mode')
        mode_vbox = QVBoxLayout(mode_box)
        self._mode_group   = QButtonGroup(self._dlg)
        self._mode_buttons = {}
        saved_mode = saved.get('mode', self._DEFAULTS['mode'])
        for key, label in self._MODES:
            rb = QRadioButton(label)
            if key == saved_mode:
                rb.setChecked(True)
            self._mode_group.addButton(rb)
            self._mode_buttons[key] = rb
            mode_vbox.addWidget(rb)
        if not any(rb.isChecked() for rb in self._mode_buttons.values()):
            self._mode_buttons[self._DEFAULTS['mode']].setChecked(True)
        root.addWidget(mode_box)

        # Independent of the mode selection above -- many driven inputs feed
        # behavioral inverters used to estimate input capacitance, so the
        # value actually reaching the DUT is the complement of what's
        # generated here. This flips every generated bit so the DUT-side
        # value can be made to start at 0 as needed.
        self._invert_cb = QCheckBox('Invert Values')
        self._invert_cb.setChecked(bool(saved.get('invert', self._DEFAULTS['invert'])))
        root.addWidget(self._invert_cb)

        periods_row = QHBoxLayout()
        periods_row.addWidget(QLabel('Number of periods:'))
        self._periods_edit = QLineEdit(str(saved.get('num_periods', self._DEFAULTS['num_periods'])))
        periods_row.addWidget(self._periods_edit)
        root.addLayout(periods_row)

        seed_row = QHBoxLayout()
        seed_row.addWidget(QLabel('Random seed (optional):'))
        seed_val = saved.get('seed')
        self._seed_edit = QLineEdit('' if seed_val is None else str(seed_val))
        self._seed_edit.setPlaceholderText('blank = non-reproducible')
        seed_row.addWidget(self._seed_edit)
        root.addLayout(seed_row)

        def _sync_seed_enabled():
            self._seed_edit.setEnabled(self._mode_buttons['random'].isChecked()
                                       or self._mode_buttons['all_pairs'].isChecked())
        for rb in self._mode_buttons.values():
            rb.toggled.connect(_sync_seed_enabled)
        _sync_seed_enabled()

        btn_row = QHBoxLayout()
        gen_btn = QPushButton('Generate')
        gen_btn.setDefault(True)
        ca_btn  = QPushButton('Cancel')
        btn_row.addStretch()
        btn_row.addWidget(gen_btn)
        btn_row.addWidget(ca_btn)
        root.addLayout(btn_row)
        gen_btn.clicked.connect(self._dlg.accept)
        ca_btn.clicked.connect(self._dlg.reject)

    def exec(self) -> dict | None:
        if not self._dlg.exec():
            return None
        mode = next((k for k, rb in self._mode_buttons.items() if rb.isChecked()), self._DEFAULTS['mode'])
        try:
            num_periods = max(1, int(self._periods_edit.text().strip()))
        except ValueError:
            num_periods = self._DEFAULTS['num_periods']
        seed_text = self._seed_edit.text().strip()
        seed: int | str | None = None
        if seed_text:
            try:
                seed = int(seed_text)
            except ValueError:
                seed = seed_text  # random.Random() accepts any hashable seed
        return {'mode': mode, 'num_periods': num_periods, 'seed': seed,
                'invert': self._invert_cb.isChecked()}


class DiagnosticsDialog:
    """Non-modal panel listing netlist/UI signal-name mismatches (Check A/B).

    Columns: Signal | Reason | Fix, plus per-row fix buttons for findings
    marked fixable=True, and a bulk "Add All to Save List" action for the
    common dozens-of-signals case (e.g. many supply-current probes at once).
    Never blocks the main window or a running simulation — shown via
    .show(), not .exec(). A second batch of findings updates the same
    window rather than piling up duplicate dialogs (see
    SimMainWindow._show_diagnostics).
    """

    _REASON_LABELS = {
        'not_in_save_list': 'Not saved',
        'save_disabled':    'Save disabled',
        'no_matching_net':  'Pin connected to nothing',
        'stale_node':       'Saved node no longer exists',
    }
    _FIXED_ADD_COLOR    = (210, 255, 210)   # light green — added, pending re-run
    _FIXED_DISPLAY_COLOR = (210, 230, 255)  # light blue  — display turned off

    def __init__(self, main_win, findings: list[dict], parent=None):
        from PySide6.QtWidgets import (
            QDialog, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
            QPushButton, QHeaderView,
        )

        self._main_win = main_win
        self._findings = list(findings)
        self._fixed: list[bool] = [False] * len(self._findings)

        self._dlg = QDialog(parent)
        self._dlg.setWindowTitle('Diagnostics')
        self._dlg.setMinimumWidth(760)
        self._dlg.setMinimumHeight(400)

        root = QVBoxLayout(self._dlg)

        self._table = QTableWidget(0, 3)
        self._table.setHorizontalHeaderLabels(['Signal', 'Reason', 'Fix'])
        hdr = self._table.horizontalHeader()
        hdr.setSectionResizeMode(0, QHeaderView.Interactive)
        hdr.setSectionResizeMode(1, QHeaderView.Stretch)
        # Stretch, not ResizeToContents: a long Fix text wraps instead of being cut off
        hdr.setSectionResizeMode(2, QHeaderView.Stretch)
        self._table.setColumnWidth(0, 300)
        self._table.setWordWrap(True)
        self._table.verticalHeader().setVisible(False)
        root.addWidget(self._table)

        for finding in list(self._findings):
            self._add_row(finding)
        self._table.resizeRowsToContents()   # rows tall enough for the wrapped text

        btn_row = QHBoxLayout()
        self._add_all_btn = QPushButton('Add All to Save List')
        self._add_all_btn.clicked.connect(self._apply_fix_all)
        close_btn = QPushButton('Close')
        close_btn.setDefault(True)
        close_btn.clicked.connect(self._dlg.close)
        btn_row.addWidget(self._add_all_btn)
        btn_row.addStretch()
        btn_row.addWidget(close_btn)
        root.addLayout(btn_row)
        self._update_add_all_enabled()

    def _reason_label(self, finding: dict) -> str:
        return self._REASON_LABELS.get(finding.get('reason', ''), 'Issue')

    def _add_row(self, finding: dict):
        from PySide6.QtWidgets import QTableWidgetItem, QWidget, QHBoxLayout, QPushButton
        from PySide6.QtCore import Qt

        row = self._table.rowCount()
        self._table.insertRow(row)
        sig_item = QTableWidgetItem(finding.get('signal', ''))
        sig_item.setFlags(Qt.ItemIsEnabled)
        sig_item.setToolTip(finding.get('signal', ''))
        # The full message is shown, not only the short label: the label alone
        # ("Pin connected to nothing") doesn't say which pin or where.
        reason_item = QTableWidgetItem(finding.get('message') or self._reason_label(finding))
        reason_item.setFlags(Qt.ItemIsEnabled)
        tooltip = finding.get('message', '')
        suggestion = finding.get('suggestion', '')
        if suggestion:
            tooltip = f'{tooltip}\n\n{suggestion}'
        reason_item.setToolTip(tooltip)
        self._table.setItem(row, 0, sig_item)
        self._table.setItem(row, 1, reason_item)

        if not finding.get('fixable'):
            fix_item = QTableWidgetItem(finding.get('suggestion', ''))
            fix_item.setFlags(Qt.ItemIsEnabled)
            fix_item.setToolTip(finding.get('suggestion', ''))
            self._table.setItem(row, 2, fix_item)
            return

        cell = QWidget()
        lay = QHBoxLayout(cell)
        lay.setContentsMargins(2, 2, 2, 2)
        fix_actions = finding.get('fix_actions', [])
        if 'add_to_save' in fix_actions:
            btn = QPushButton('Add to save list')
            btn.clicked.connect(lambda _, f=finding, r=row: self._apply_fix(f, 'add_to_save', r))
            lay.addWidget(btn)
        if 'turn_off_display' in fix_actions:
            btn = QPushButton('Turn off Display')
            btn.clicked.connect(lambda _, f=finding, r=row: self._apply_fix(f, 'turn_off_display', r))
            lay.addWidget(btn)
        self._table.setCellWidget(row, 2, cell)

    def _mark_row_fixed(self, row: int, label_text: str, color: tuple[int, int, int]):
        from PySide6.QtWidgets import QLabel
        from PySide6.QtGui import QColor

        self._fixed[row] = True
        lbl = QLabel(label_text)
        lbl.setEnabled(False)
        lbl.setStyleSheet('padding-left: 4px;')
        self._table.setCellWidget(row, 2, lbl)
        bg = QColor(*color)
        for col in range(3):
            item = self._table.item(row, col)
            if item is not None:
                item.setBackground(bg)

    def _apply_fix(self, finding: dict, action: str, row: int):
        if action == 'add_to_save':
            ok, msg = self._main_win.diag_fix_add_to_save(finding)
            if ok:
                self._mark_row_fixed(row, '✓ Added — re-run to apply', self._FIXED_ADD_COLOR)
                self._update_add_all_enabled()
                return
        elif action == 'turn_off_display':
            ok, msg = self._main_win.diag_fix_turn_off_display(finding)
            if ok:
                self._mark_row_fixed(row, '✓ Display off', self._FIXED_DISPLAY_COLOR)
                return
        else:
            return
        # Fix failed or was a no-op (e.g. already in save list) — show why,
        # without claiming the row is fixed.
        from PySide6.QtWidgets import QLabel
        lbl = QLabel(msg)
        lbl.setStyleSheet('padding-left: 4px; color: gray;')
        self._table.setCellWidget(row, 2, lbl)

    def _fixable_add_rows(self) -> list[int]:
        return [
            row for row, finding in enumerate(self._findings)
            if not self._fixed[row]
            and finding.get('fixable')
            and 'add_to_save' in finding.get('fix_actions', [])
        ]

    def _update_add_all_enabled(self):
        self._add_all_btn.setEnabled(bool(self._fixable_add_rows()))

    def _apply_fix_all(self):
        from PySide6.QtWidgets import QLabel

        rows = self._fixable_add_rows()
        if not rows:
            return
        findings = [self._findings[r] for r in rows]
        added_tokens, _msg = self._main_win.diag_fix_add_to_save_many(findings)
        for row in rows:
            token = _diag_token_from_raw_sig(self._findings[row].get('signal', ''))
            if token in added_tokens:
                self._mark_row_fixed(row, '✓ Added — re-run to apply', self._FIXED_ADD_COLOR)
            else:
                lbl = QLabel('Already in save list')
                lbl.setStyleSheet('padding-left: 4px; color: gray;')
                self._table.setCellWidget(row, 2, lbl)
        self._update_add_all_enabled()

    def show(self):
        self._dlg.show()
        self._dlg.raise_()
        self._dlg.activateWindow()


class _ViewerCloser:
    """Event filter that closes all waveform viewer windows when the main
    window receives a close event, so closing the sim UI also closes viewers."""

    def __new__(cls, sim_win, parent_qobj):
        # Import here so Qt is available; return a proper QObject subclass.
        from PySide6.QtCore import QObject, QEvent

        class _Impl(QObject):
            def __init__(self, sim_win, parent):
                super().__init__(parent)
                self._sim_win = sim_win

            def eventFilter(self, obj, event):
                if event.type() == QEvent.Type.Close:
                    sw = self._sim_win
                    if hasattr(sw, '_save_wave_order'):
                        sw._save_wave_order()
                    for v in getattr(sw, '_viewers', []):
                        try:
                            v.close()
                        except RuntimeError:
                            pass
                    # Verilog-simulator viewer is a separate OS process (wave_view.py),
                    # not a QWidget in _viewers -- terminate it directly.
                    verilog_viewer_proc = getattr(sw, '_verilog_viewer_proc', None)
                    if verilog_viewer_proc is not None and verilog_viewer_proc.poll() is None:
                        try:
                            verilog_viewer_proc.terminate()
                        except Exception:
                            pass
                return False  # don't block the close event

        return _Impl(sim_win, parent_qobj)


class _EnterClicksFilter:
    """Event filter: Return/Enter on a focused QPushButton clicks it. Outside
    a QDialog Qt only maps Space to a button, and Run Simulation is focused
    after Save Inputs precisely so Enter runs the simulation."""

    def __new__(cls, parent_qobj):
        from PySide6.QtCore import QObject, QEvent, Qt

        class _Impl(QObject):
            def eventFilter(self, obj, event):
                if (event.type() == QEvent.Type.KeyPress
                        and event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter)):
                    obj.click()
                    return True
                return False

        return _Impl(parent_qobj)


class _QuitFilter:
    """Event filter that handles the revert/keep dialog when closing in editor mode.

    Intercepts the Close event on the main window.  If the testbench file has
    been modified since startup, asks the user whether to revert to the backup
    or keep the current version.  Sets sim_win._no_restore so show() does not
    also act on the file.
    """

    def __new__(cls, sim_win, parent_qobj):
        from PySide6.QtCore import QObject, QEvent

        class _Impl(QObject):
            def __init__(self, sim_win, parent):
                super().__init__(parent)
                self._sw = sim_win

            def eventFilter(self, obj, event):
                if event.type() != QEvent.Type.Close:
                    return False
                sw = self._sw
                if (sw._existing_tb_path is None
                        or sw._original_tb_text is None
                        or not sw._editor_mode):
                    return False
                try:
                    current = rd_file(str(sw._existing_tb_path))
                except Exception:
                    return False
                if current == sw._original_tb_text:
                    return False  # unchanged — close without dialog
                from PySide6.QtWidgets import QMessageBox
                box = QMessageBox(obj)
                box.setWindowTitle('Testbench Modified')
                box.setText(
                    f'<b>{sw._existing_tb_path.name}</b> has been modified '
                    f'since this session started.'
                )
                box.setInformativeText(
                    'Revert to the original backup, or keep the current version?'
                )
                revert_btn = box.addButton('Revert to Original',
                                           QMessageBox.ButtonRole.DestructiveRole)
                keep_btn   = box.addButton('Keep Current',
                                           QMessageBox.ButtonRole.AcceptRole)
                box.setDefaultButton(keep_btn)
                box.exec()
                if box.clickedButton() is revert_btn:
                    wrt_file(str(sw._existing_tb_path), sw._original_tb_text)
                    print(f'[run_sim_ui] Reverted: {sw._existing_tb_path.name}')
                else:
                    print(f'[run_sim_ui] Kept modified: {sw._existing_tb_path.name}')
                sw._no_restore = True  # prevent show() from acting again
                return False           # let close proceed

        return _Impl(sim_win, parent_qobj)


def _name_ranges(names: list) -> str:
    """'DATA_0 to DATA_11, X' for DATA_0, DATA_1 … DATA_11, X (runs of three or more)."""
    runs: list = []                     # [stem, first number, last number]; number None: no number
    for name in names:
        m = re.fullmatch(r'(.*?)(0|[1-9]\d*)', name)
        stem, num = (m[1], int(m[2])) if m else (name, None)
        if num is not None and runs and runs[-1][0] == stem and runs[-1][2] == num - 1:
            runs[-1][2] = num
        else:
            runs.append([stem, num, num])
    out = []
    for stem, lo, hi in runs:
        if lo is None:
            out.append(stem)
        elif hi - lo >= 2:
            out.append(f'{stem}{lo} to {stem}{hi}')
        else:
            out += [f'{stem}{k}' for k in range(lo, hi + 1)]
    return ', '.join(out)


def _vcd_records(vcd_path: Path, names: list) -> bool:
    """True when the VCD's header declares every name (TB.top.signal). Reads the header only."""
    left, scope = set(names), []
    try:
        with open(vcd_path, errors='replace') as fh:
            for line in fh:
                w = line.split()
                if not w:
                    continue
                if w[0] == '$scope':
                    scope.append(w[2])
                elif w[0] == '$upscope':
                    scope.pop()
                elif w[0] == '$var':
                    left.discard('.'.join(scope + [w[4]]))
                    if not left:
                        return True
                elif w[0] == '$enddefinitions':
                    break
    except (OSError, IndexError):
        pass
    return False


class SimMainWindow:
    """Primary simulation control window.

    Left panel  — circuit hierarchy tree (instance paths).
    Right panel — node table for the selected instance, with Save and
                  Display check-boxes per node.
    Bottom bar  — simulation-type combo, Sim Params button, Run button.

    Right-click on a tree item shows a context menu:
      • Save All    — mark every node of THIS instance only for saving
                       (does not recurse into children)
      • Display All — mark every node of THIS instance only for display
                       (does not recurse into children)
      • Save All (+ Children)    — mark THIS instance and its direct
                                    children (one level down) for saving
      • Display All (+ Children) — mark THIS instance and its direct
                                    children (one level down) for display
      • Clear Display — clear display for THIS instance only
      • Clear Saves — clear save for THIS instance and every descendant
                       instance (recursive)
    """

    def __init__(self, top: SubcktInfo, sym_name: str,
                 proj_dir: Path, params: dict, options: dict, set_vals: dict,
                 models: dict | None = None,
                 existing_tb_path: Path | None = None,
                 original_tb_text: str | None = None,
                 raw_file_path: Path | None = None,
                 editor_mode: bool = True,
                 parsed_tb: 'ParsedTestbench | None' = None,
                 sim_kind: tuple[str, str] | None = None):
        from PySide6.QtWidgets import (
            QApplication, QMainWindow, QWidget, QSplitter,
            QTreeWidget, QTreeWidgetItem, QTableWidget, QTableWidgetItem,
            QCheckBox, QGroupBox, QVBoxLayout, QHBoxLayout,
            QComboBox, QPushButton, QLabel, QStatusBar, QHeaderView,
            QMenuBar, QMenu,
        )
        from PySide6.QtCore import Qt, QSettings
        from PySide6.QtGui import QAction

        self._top      = top
        self._spice_top   = top   # original Spice hierarchy, kept so the toggle
        self._verilog_top = None  # can switch back without re-parsing the netlist
        self._root_key = 'xdut'        # 'xdut' for Spice hierarchy, 'vdut' for Verilog
        self._hierarchy_kind = 'spice'  # namespaces glbls.node_states_persist
        self._sym_name = sym_name
        self._proj_dir = proj_dir
        # (DIGITAL | ANALOG, reason) from lib/sim_kind.py: an analog bench is SPICE only
        # and never reaches the Verilog code (designer, 2026-11-07)
        self._sim_kind = sim_kind or (DIGITAL, '')
        self._analog = self._sim_kind[0] == ANALOG
        _set_verilog_specs_dir(proj_dir)
        self._params   = params
        glbls.Per      = _per_from_params(params) or 1e-9
        self._options  = options
        self._set_vals = set_vals
        self._models   = models or {}
        self._existing_tb_path = existing_tb_path
        self._original_tb_text = original_tb_text
        self._raw_file_path    = raw_file_path
        self._editor_mode      = editor_mode and (existing_tb_path is not None)
        self._no_restore       = False
        self._parsed_tb        = parsed_tb   # non-None in file mode

        # Netlist path for supply-probe injection (nested instances)
        if parsed_tb is not None and getattr(parsed_tb, 'netlist_inc', None):
            self._netlist_path: Path | None = Path(parsed_tb.netlist_inc)
        else:
            self._netlist_path = next(
                (proj_dir / (sym_name + ext)
                 for ext in ('.spice', '.sp')
                 if (proj_dir / (sym_name + ext)).exists()),
                None,
            )

        self._sources_path = proj_dir / 'sources.yml'
        self._probes_path  = proj_dir / 'probes.yml'

        if parsed_tb is not None:
            # File mode: source specs come from the parsed testbench, not sources.yml
            parsed_sv = source_vals_from_parsed(parsed_tb.sources, top.ports)
            _saved_sources = rd_yml(str(self._sources_path)) if self._sources_path.exists() else {}
            self._source_vals = {
                port: (
                    parsed_sv[port]
                    if port in parsed_sv
                    else (
                        _saved_sources[port]
                        if isinstance(_saved_sources.get(port), dict)
                        else _suggest_source_spec(port, top.port_dirs.get(port, 'in'), params)
                    )
                )
                for port in top.ports
            }
        else:
            _saved_sources = rd_yml(str(self._sources_path)) if self._sources_path.exists() else {}
            self._source_vals = {
                port: (
                    _saved_sources[port]
                    if isinstance(_saved_sources.get(port), dict)
                    else _suggest_source_spec(port, top.port_dirs.get(port, 'in'), params)
                )
                for port in top.ports
            }
        self._Qt    = Qt
        self._TWI   = QTreeWidgetItem
        self._TW    = QTableWidget
        self._TWItem = QTableWidgetItem
        self._CBox  = QCheckBox
        self._Menu  = QMenu

        # Interrupt key (SIGINT) ends the program even while Qt's C++ event loop is idle: Python's default handler
        # only acts when Python code runs, so the key did nothing (designer, 2026-11-30).
        signal.signal(signal.SIGINT, signal.SIG_DFL)
        app = QApplication.instance() or QApplication(sys.argv)
        self._app = app
        from lib import fit_dialog
        fit_dialog.install(app)

        self._win = QMainWindow()
        if existing_tb_path is not None:
            self._win.setWindowTitle(
                f'NgSpice Sim UI — {sym_name}  [{existing_tb_path.name}]'
            )
        else:
            self._win.setWindowTitle(f'NgSpice Sim UI — {sym_name}')
        self._viewers: list = []
        self._current_viewer = None
        self._last_raw_path: Path | None = None
        self._last_tb_path:  Path | None = None
        self._last_verilog_module:   str | None = None
        self._last_verilog_simulator: str | None = None
        self._last_verilog_specs_path: Path | None = None
        self._verilog_sim_proc:    subprocess.Popen | None = None
        self._verilog_sim_timer                             = None
        self._verilog_viewer_proc: subprocess.Popen | None = None
        self._verilog_viewer_watch_timer                    = None
        self._review_dialog_procs: list[subprocess.Popen] = []  # gen_verilog_tb --review-only windows
        self._review_reap_timer = None
        self._diag_dialog = None   # DiagnosticsDialog — reused/updated across checks
        self._delay_meas_prefs: dict = {}   # persisted across dialog opens
        _pwr_prefs_defaults = {'start_after_val': '1.9', 'start_after_unit': 'PER', 'n_periods_val': '1'}
        self._power_meas_prefs: dict = load_or_init_yml(
            proj_dir / 'power_meas_prefs.yml', _pwr_prefs_defaults)
        self._power_meas_prefs_path = proj_dir / 'power_meas_prefs.yml'
        # Save All Nodes switch (SPICE): lib/sim_common.py, set_full_save()
        self._save_prefs_path = proj_dir / 'save_prefs.yml'
        self._save_prefs: dict = load_or_init_yml(self._save_prefs_path,
                                                  {'save_all_nodes': False})
        set_full_save(self._save_prefs.get('save_all_nodes', False))
        _activity_prefs_defaults = {
            'start_after_val': '0', 'start_after_unit': 'PER',
            'duration_val': '', 'duration_unit': 'PER',  # blank duration_val -> whole run
        }
        self._activity_rprt_prefs: dict = load_or_init_yml(
            proj_dir / 'activity_rprt_prefs.yml', _activity_prefs_defaults)
        self._activity_rprt_prefs_path = proj_dir / 'activity_rprt_prefs.yml'
        # (module_name, simulator, str(chngs_path)) -> (chngs_path_mtime, result)
        # -- avoids re-running vcd2swift.convert() and re-reading its
        # Chngs.json every time Measure->Power/Activity Rprt is invoked again
        # for the same, unchanged simulation. See _load_digital_chngs.
        self._period_changed_at: dict[str, float] = {}     # module -> when Sim Params changed its period
        self._chngs_cache: dict[tuple[str, str, str], tuple[float, tuple]] = {}
        self._hidden_groups: dict[str, bool] = {}   # group_label → hidden
        self._wave_order_path = proj_dir / 'wave_order.json'
        try:
            self._wave_order: dict[str, list[str]] = (
                json.loads(self._wave_order_path.read_text())
                if self._wave_order_path.exists() else {}
            )
        except Exception:
            self._wave_order = {}
        self._netlist_deps_path  = proj_dir / 'netlist_deps.json'
        self._last_sync_time: float | None = None
        self._netlist_dep_files: list[Path] = []
        self._init_netlist_deps()
        self._viewer_closer = _ViewerCloser(self, self._win)
        self._win.installEventFilter(self._viewer_closer)
        if self._editor_mode:
            self._quit_filter = _QuitFilter(self, self._win)
            self._win.installEventFilter(self._quit_filter)

        # ── menu bar ──────────────────────────────────────────────────────────
        menubar = self._win.menuBar()
        file_menu = menubar.addMenu('File')
        if existing_tb_path is not None:
            save_as_act = QAction('Save As…', self._win)
            save_as_act.setShortcut('Ctrl+Shift+S')
            save_as_act.triggered.connect(self._on_save_as)
            file_menu.addAction(save_as_act)
            file_menu.addSeparator()
        exit_act = QAction('Exit', self._win)
        exit_act.setShortcut('Ctrl+Q')
        exit_act.triggered.connect(self._win.close)
        file_menu.addAction(exit_act)

        sim_menu = menubar.addMenu('Simulation')
        run_act = QAction('Run Simulation', self._win)
        run_act.setShortcut('Ctrl+R')
        run_act.triggered.connect(self._on_run_dispatch)
        sim_menu.addAction(run_act)
        edit_verilog_act = QAction('Edit Verilog', self._win)
        edit_verilog_act.setShortcut('Ctrl+V')
        edit_verilog_act.triggered.connect(self._on_edit_verilog)
        sim_menu.addAction(edit_verilog_act)
        activity_act = QAction('Activity Rprt', self._win)
        activity_act.triggered.connect(self._on_activity_report)
        sim_menu.addAction(activity_act)
        pwr_hier_act = QAction('Power Hierarchy Rprt', self._win)
        pwr_hier_act.setToolTip('Power of every instance (async cells included), '
                                'each level sorted from most to least')
        pwr_hier_act.triggered.connect(self._on_power_hierarchy_report)
        sim_menu.addAction(pwr_hier_act)
        write_yaml_act = QAction('Write Yaml', self._win)
        write_yaml_act.triggered.connect(self._on_write_chngs_yaml)
        sim_menu.addAction(write_yaml_act)
        regen_tb_act = QAction('Regenerate CircuitLib && Capacitances', self._win)
        regen_tb_act.setToolTip('Regenerate this testbench\'s CircuitLib entry and rebuild its '
                                'capacitances.yml (regen_power_testbench.py)')
        regen_tb_act.triggered.connect(self._on_regen_power_testbench)
        sim_menu.addAction(regen_tb_act)
        self._digital_acts = [edit_verilog_act, activity_act, pwr_hier_act, write_yaml_act, regen_tb_act]
        sim_menu.addSeparator()
        sim_menu.addAction('Arch Sim Engine…', self._on_arch_engine)
        sim_menu.addAction('Compare Arch Sim with iVerilog', lambda: self._on_arch_sim())
        sim_menu.addSeparator()
        editor = os.environ.get('EDITOR', 'nano')
        self._sim_specs_act = QAction(f'Open Input Specs File (in {editor})', self._win)
        self._sim_specs_act.setToolTip('Open the iVerilog/Swift stimulus spec YAML (the file that '
                                       'sets every input of the simulation) in the editor named '
                                       'by $EDITOR; the same as Edit Inputs ▾ → View Specs File')
        self._sim_specs_act.triggered.connect(lambda: self._on_view_specs_file())
        sim_menu.addAction(self._sim_specs_act)
        wiring_act = QAction(f'Add Wiring Capacitance ({power_utils.WIRING_FRACTION:g} × driven input capacitance)',
                             self._win)
        wiring_act.setToolTip('SPICE runs get the digital estimator\'s wiring rule as a capacitor on every '
                              'net: the fraction (PowerConfig/wiring_rule.yml) x the input pins of the leaf '
                              'cells it reaches (lib/wiring_caps.py); saved per project in spice_wiring.yml')
        wiring_act.setCheckable(True)
        wiring_act.setChecked(self._spice_wiring_enabled())
        wiring_act.toggled.connect(self._on_toggle_spice_wiring)
        sim_menu.addAction(wiring_act)

        help_menu = menubar.addMenu('&Help')
        help_act = QAction('&Help\tF1', self._win)
        help_act.triggered.connect(self._show_help)
        help_menu.addAction(help_act)
        from PySide6.QtGui import QShortcut, QKeySequence
        from PySide6.QtCore import Qt as _Qt
        QShortcut(QKeySequence('F1'), self._win,
                  context=_Qt.WindowShortcut).activated.connect(self._show_help)
        help_menu.addSeparator()
        about_act = QAction('&About', self._win)
        about_act.triggered.connect(self._show_about)
        help_menu.addAction(about_act)

        # ── central splitter ─────────────────────────────────────────────────
        central = QWidget()
        self._win.setCentralWidget(central)
        outer = QVBoxLayout(central)
        outer.setContentsMargins(6, 4, 6, 4)

        splitter = QSplitter(Qt.Horizontal)
        outer.addWidget(splitter, stretch=1)

        # Left: circuit hierarchy
        left_box = QGroupBox('Circuit Hierarchy')
        left_vbox = QVBoxLayout(left_box)
        hier_row = QHBoxLayout()
        hier_row.addWidget(QLabel('Hierarchy:'))
        self._hierarchy_combo = QComboBox()
        self._hierarchy_combo.addItems(['Spice', 'Verilog'])
        self._hierarchy_combo.currentTextChanged.connect(self._on_hierarchy_combo_changed)
        hier_row.addWidget(self._hierarchy_combo)
        hier_row.addStretch()
        left_vbox.addLayout(hier_row)
        self._tree = QTreeWidget()
        self._tree.setHeaderLabels(['Instance', 'Type'])
        hdr = self._tree.header()
        hdr.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        hdr.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        hdr.setStretchLastSection(False)
        self._tree.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self._tree.setContextMenuPolicy(Qt.CustomContextMenu)
        self._tree.customContextMenuRequested.connect(self._on_tree_context_menu)
        self._tree.currentItemChanged.connect(self._on_tree_selection)
        self._tree.itemExpanded.connect(self._on_tree_item_expanded)
        self._tree_populating = False
        left_vbox.addWidget(self._tree)
        splitter.addWidget(left_box)

        # Right: node table
        right_box = QGroupBox('Nodes')
        right_vbox = QVBoxLayout(right_box)
        self._hide_cb = QCheckBox('Hide subplot')
        self._hide_cb.setVisible(False)
        self._hide_cb.stateChanged.connect(self._on_hide_cb)
        right_vbox.addWidget(self._hide_cb)
        self._node_table = QTableWidget(0, 3)
        self._node_table.setHorizontalHeaderLabels(['Node', 'Save', 'Display'])
        nh = self._node_table.horizontalHeader()
        nh.setSectionResizeMode(0, QHeaderView.Stretch)
        nh.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        nh.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        # 2-d buses (C[15:0][23:0]): clicking ▸/▾ on the name opens one row per C[k]
        self._open_2d: set[tuple[str, str]] = set()   # (inst_path, node) shown open
        self._node_table.cellClicked.connect(self._on_node_cell_clicked)
        # Rows can be selected with Shift / Ctrl as usual; a Save or Display tick on a selected
        # row, or the right-click menu, applies to every selected row (designer 2026-12-14)
        from PySide6.QtWidgets import QAbstractItemView
        self._node_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self._node_table.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self._node_table.setContextMenuPolicy(self._Qt.CustomContextMenu)
        self._node_table.customContextMenuRequested.connect(self._on_node_table_menu)
        right_vbox.addWidget(self._node_table)
        splitter.addWidget(right_box)

        splitter.setSizes([340, 560])

        # ── bottom bar ────────────────────────────────────────────────────────
        bot = QHBoxLayout()
        bot.addWidget(QLabel('Simulator:'))
        self._simulator_combo = QComboBox()
        self._simulator_combo.addItems(['Spice', 'iVerilog', 'Swift'] + list(_ARCH_SIMS))
        self._simulator_combo.setToolTip(
            'Spice: ngspice transient on the SPICE netlist · '
            'iVerilog: Icarus Verilog testbench on the Verilog netlist · '
            'Swift: Swift simulator on the Verilog netlist'
        )
        self._simulator_combo.currentTextChanged.connect(self._on_simulator_changed)
        bot.addWidget(self._simulator_combo)
        bot.addSpacing(12)
        bot.addWidget(QLabel('Analysis:'))
        self._sim_combo = QComboBox()
        self._sim_combo.addItems(glbls.sim_types)
        if parsed_tb is not None and parsed_tb.analysis is not None:
            idx = self._sim_combo.findText(parsed_tb.analysis.sim_type)
            if idx >= 0:
                self._sim_combo.setCurrentIndex(idx)
        bot.addWidget(self._sim_combo)
        bot.addSpacing(12)
        params_btn = QPushButton('Sim Params…')
        params_btn.clicked.connect(self._on_sim_params)
        bot.addWidget(params_btn)
        ckt_params_btn = QPushButton('Params…')
        ckt_params_btn.clicked.connect(self._on_ckt_params)
        bot.addWidget(ckt_params_btn)
        self._init_nodes_btn = QPushButton('Init Nodes…')
        self._init_nodes_btn.setToolTip(
            'Initial node voltages (nodeset.yml): .nodeset, or .ic + uic. SPICE only.')
        self._init_nodes_btn.clicked.connect(self._on_init_nodes)
        self._init_nodes_btn.setEnabled(
            self._simulator_combo.currentText() not in _DIGITAL_SIMS)
        bot.addWidget(self._init_nodes_btn)
        from PySide6.QtWidgets import QCheckBox
        self._save_all_cb = QCheckBox('Save All Nodes')
        self._save_all_cb.setToolTip(
            'On: every node is saved (whole-circuit power estimation, '
            'calibration). Off: SPICE saves only nodes with Save or Display ticked and the '
            'supply-current probes; iVerilog and Swift save only nodes with Display ticked and the '
            'instances chosen for power probing (every node inside them). Smaller files, '
            'faster loading; Measure Power then covers only what was saved. Always on in '
            'headless SPICE runs (characterize_cells.py, run_record.py, ...). '
            'Saved per project in save_prefs.yml.')
        self._save_all_cb.setChecked(bool(self._save_prefs.get('save_all_nodes', False)))
        self._save_all_cb.toggled.connect(self._on_save_all_toggled)
        bot.addWidget(self._save_all_cb)
        self._count_power_cb = QCheckBox('Count Power')
        self._count_power_cb.setChecked(self._count_power_on())
        self._count_power_cb.toggled.connect(self._on_count_power_toggled)
        bot.addWidget(self._count_power_cb)
        from PySide6.QtWidgets import QToolButton, QMenu
        sources_btn = QToolButton()
        sources_btn.setText('Edit Inputs ▾')
        sources_btn.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        sources_menu = QMenu(sources_btn)
        sources_menu.addAction('Edit Sigs', self._on_edit_signals)
        sources_menu.addAction('Coverage…', self._on_coverage)
        sources_menu.addSeparator()
        self._view_specs_act = sources_menu.addAction('View Specs File', self._on_view_specs_file)
        self._view_specs_act.setToolTip('Open the iVerilog/Swift stimulus spec YAML in $EDITOR')
        self._view_specs_act.setEnabled(
            self._simulator_combo.currentText() in _DIGITAL_SIMS)
        self._sim_specs_act.setEnabled(self._view_specs_act.isEnabled())
        sources_btn.setMenu(sources_menu)
        self._sources_menu = sources_menu
        bot.addWidget(sources_btn)

        meas_btn = QToolButton()
        meas_btn.setText('Measure ▾')
        meas_btn.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        meas_menu = QMenu(meas_btn)           # parent keeps C++ object alive
        meas_menu.addAction('Power…',              self._on_measure_power)
        meas_menu.addAction('Delay…',              self._on_measure_delay)
        meas_menu.addSeparator()
        meas_menu.addAction('Cancel Measurements', self._on_cancel_meas)
        meas_btn.setMenu(meas_menu)
        self._meas_btn  = meas_btn
        self._meas_menu = meas_menu           # keep Python ref to prevent GC
        bot.addWidget(meas_btn)
        bot.addStretch()
        display_btn = QPushButton('Display')
        # Wrap in a lambda: QPushButton.clicked emits a `checked` bool that
        # would otherwise land in _on_display_btn's raise_viewer parameter
        # (positionally), silently forcing it False and suppressing the
        # raise()/activateWindow() call below every time the button is
        # actually clicked by the user.
        display_btn.clicked.connect(lambda: self._on_display_btn())
        bot.addWidget(display_btn)
        disp_meas_btn = QToolButton()
        disp_meas_btn.setText('Disp Meas ▾')
        disp_meas_btn.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        disp_meas_menu = QMenu(disp_meas_btn)
        rfsh_glbls()
        glbls.Per = _per_from_params(self._params) or 1e-9  # restore after rfsh_glbls
        pwr_action = disp_meas_menu.addAction('Display Pwr', self._on_display_pwr_btn)
        pwr_action.setEnabled(bool(getattr(glbls, 'supply_meas_results', [])))
        disp_meas_menu.addAction('Display Delay', self._on_display_delay_btn)
        disp_meas_menu.addSeparator()
        disp_meas_menu.addAction('Arch Timing Rprt', lambda: self._open_arch_report('registers.yaml'))
        disp_meas_menu.addAction('Arch Power Tree', lambda: self._open_arch_report('power_tree.html'))
        disp_meas_btn.setMenu(disp_meas_menu)
        self._pwr_action    = pwr_action
        self._disp_meas_menu = disp_meas_menu   # keep ref to prevent GC
        bot.addWidget(disp_meas_btn)
        netlist_btn = QPushButton('Show Netlist')
        netlist_btn.clicked.connect(self._on_show_netlist)
        bot.addWidget(netlist_btn)
        redo_btn = QPushButton('Redo Netlist')
        redo_btn.clicked.connect(self._on_redo_netlist)
        redo_btn.setVisible(self._existing_tb_path is None)
        bot.addWidget(redo_btn)
        reload_btn = QPushButton('Reload Ntlst')
        reload_btn.clicked.connect(self._on_reload_netlist)
        reload_btn.setVisible(self._existing_tb_path is not None)
        reload_btn.setToolTip('Re-read netlist from disk and refresh hierarchy (use after editing in xschem)')
        bot.addWidget(reload_btn)
        revert_probe_btn = QPushButton('Revert Ntlst')
        revert_probe_btn.clicked.connect(self._on_revert_probes)
        revert_probe_btn.setEnabled(False)
        self._probe_ntlst_btn = revert_probe_btn
        bot.addWidget(revert_probe_btn)
        run_btn = QPushButton('Run Simulation')
        run_btn.clicked.connect(self._on_run_dispatch)
        bot.addWidget(run_btn)
        self._run_btn = run_btn
        arch_btn = QPushButton('Arch Sim')
        arch_btn.setToolTip('Port this bench, as last run in iVerilog, to the architectural simulator '
                            '(CarrySave tools/port_bench.py): design-rule checks, then every net compared '
                            'with the iVerilog run, period by period')
        arch_btn.clicked.connect(self._on_arch_sim)
        arch_btn.setVisible(False)       # replaced by Simulation -> Compare Arch Sim with iVerilog (designer 2026-12-14)
        bot.addWidget(arch_btn)
        self._arch_btn = arch_btn
        self._arch_dlg = None
        self._run_btn_enter_filter = _EnterClicksFilter(run_btn)
        run_btn.installEventFilter(self._run_btn_enter_filter)
        self._bot_layout = bot
        outer.addLayout(bot)

        # ── status bar ────────────────────────────────────────────────────────
        from lib.status_line import make_status_line
        self._status = make_status_line(self._win)
        self._status.set_bench_dir(self._proj_dir)
        self._win.setStatusBar(self._status)

        # A SPICE run in progress (see _run_spice_responsive); None when idle.
        self._spice_run: dict | None = None

        # Wall and CPU time of every simulator run go to <project>/last_sim_time.yml.
        global _sim_time_listener
        _sim_time_listener = self._on_sim_time
        from PySide6.QtWidgets import QApplication
        QApplication.instance().aboutToQuit.connect(self._stop_spice)

        # ── restore geometry ─────────────────────────────────────────────────
        self._settings = QSettings('GraniteSemi', 'SimLib')
        geom = self._settings.value('main/geometry')
        if geom:
            self._win.restoreGeometry(geom)
        else:
            self._win.resize(960, 640)

        # ── restore simulator ──────────────────────────────────────────────────
        # Per-symbol memory first, then global fallback, then digital-library heuristic.
        lib_paths = parse_xschem_lib_paths()
        sym_file  = find_symbol_file(self._sym_name, lib_paths)
        default_sim = 'iVerilog' if _is_digital_library(sym_file) else 'Spice'

        def _migrate_mode(key: str) -> str | None:
            old = self._settings.value(key, None)
            if old == 'Analog':
                return 'Spice'
            if old == 'Digital':
                # Preserve the old Digital default as iVerilog; Swift can be selected explicitly.
                return 'iVerilog'
            return None

        saved_sim = self._settings.value(f'symbols/{self._sym_name}/simulator', None)
        if saved_sim not in (('Spice',) + _DIGITAL_SIMS):
            saved_sim = self._settings.value('main/simulator', None)
        if saved_sim not in (('Spice',) + _DIGITAL_SIMS):
            saved_sim = _migrate_mode(f'symbols/{self._sym_name}/mode')
        if saved_sim not in (('Spice',) + _DIGITAL_SIMS):
            saved_sim = _migrate_mode('main/mode')
        if saved_sim not in (('Spice',) + _DIGITAL_SIMS):
            saved_sim = default_sim
        if self._analog:
            saved_sim = default_sim = 'Spice'

        self._install_memory_cap()
        self._simulator_combo.blockSignals(True)
        self._simulator_combo.setCurrentText(saved_sim)
        self._simulator_combo.blockSignals(False)
        self._on_simulator_changed(self._simulator_combo.currentText())
        if self._analog:
            self._spice_only()

        if saved_sim != default_sim:
            pass
        elif default_sim == 'iVerilog':
            pass


        # ── populate tree ─────────────────────────────────────────────────────
        self._populate_tree()
        self._restore_probes()

        if self._existing_tb_path is not None:
            self._status.result('file_mode', testbench=self._existing_tb_path.name)

    # ── simulator selector change ────────────────────────────────────────────

    def _spice_only(self):
        """An analog bench (lib/sim_kind.py): only Spice can be chosen, and the Verilog-only
        actions are disabled, each with the reason as its tooltip."""
        why = f'Analog simulation, SPICE only: {self._sim_kind[1]}'
        for combo, keep in ((self._simulator_combo, 'Spice'), (self._hierarchy_combo, 'Spice')):
            model = combo.model()
            for i in range(combo.count()):
                if combo.itemText(i) != keep:
                    model.item(i).setEnabled(False)
                    model.item(i).setToolTip(why)
        for act in self._digital_acts:
            act.setEnabled(False)
            act.setToolTip(why)
        for act in (getattr(self, '_view_specs_act', None), getattr(self, '_sim_specs_act', None)):
            if act is not None:
                act.setEnabled(False)

    def _on_simulator_changed(self, text: str):
        # Keep the Hierarchy combo in lockstep with the simulator: the Verilog
        # simulator exposes behavioral internal nodes, while ngspice exposes the
        # SPICE netlist nodes. Letting the simulator and hierarchy drift meant
        # selecting display nodes in one naming space while running the other
        # simulator, which produced blank traces.
        target_hierarchy = 'Verilog' if text in _DIGITAL_SIMS else 'Spice'
        if self._hierarchy_combo.currentText() != target_hierarchy:
            self._hierarchy_combo.blockSignals(True)
            self._hierarchy_combo.setCurrentText(target_hierarchy)
            self._hierarchy_combo.blockSignals(False)
            self._on_hierarchy_combo_changed(target_hierarchy)
        # gen_verilog_tb.py and makeTB.py read parse_verilog.cfg to choose
        # output paths and defaults. Keep it aligned with the UI simulator --
        # not in a headless run (SIMLIB_NO_VIEWER), where restoring a
        # testbench's last simulator would change the designer's setting.
        if text in _DIGITAL_SIMS and not os.environ.get('SIMLIB_NO_VIEWER'):
            _set_parse_verilog_simulator(text)
        for act in (getattr(self, '_view_specs_act', None), getattr(self, '_sim_specs_act', None)):
            if act is not None:
                act.setEnabled(text in _DIGITAL_SIMS)
        if getattr(self, '_init_nodes_btn', None) is not None:
            self._init_nodes_btn.setEnabled(text not in _DIGITAL_SIMS)
        self._update_count_power_box(text)
        if text == 'Spice':
            # Digital power selections are keyed to the Verilog hierarchy (vdut…);
            # they become stale/irrelevant once we switch back to SPICE probing.
            for ip in list(_digital_power_selections):
                self._update_probe_tree_mark(ip, False)
            _digital_power_selections.clear()
        self._settings.setValue(f'symbols/{self._sym_name}/simulator', text)

    def _ask_arch_power_window(self, bench: str):
        """Before Arch Sim + Timing: the periods its power is counted over (designer, 2026-12-22: compared with
        Measure -> Power over other periods, the two powers differed by 1.9 times). Start and number are the ones of
        Measure -> Power and are saved there, so both cover the same periods. Returns tools/arch_run.py's options
        ([] = every period), or None for Cancel."""
        from PySide6.QtWidgets import (QCheckBox, QDialog, QDialogButtonBox, QFormLayout, QLabel, QSpinBox, QVBoxLayout)
        spec = _ensure_specs_file(bench, 'iVerilog')
        total = int(_specs_periods(spec) or 0)
        if total < 2:                           # no stop time to choose within: the whole run
            return []
        last = total - 1                        # period k starts at k*PER; period 0 is the power-up, never counted
        const = (rd_yml(str(spec)) or {}).get('Constants') or {}
        per = float(dict(const).get('PER', 0) or 0)
        prefs = self._power_meas_prefs

        def periods(val, unit, default):
            """A Measure -> Power entry in whole periods."""
            try:
                v = float(val)
            except (TypeError, ValueError):
                return default
            to_ps = {'ps': 1.0, 'ns': 1e3, 'µs': 1e6}.get(str(unit))
            return int(round(v * to_ps / per)) if to_ps and per else int(round(v))
        start0, n0 = 1, last                    # nothing entered in Measure -> Power yet: every period
        if prefs.get('interval_val'):
            start0 = min(max(periods(prefs.get('start_after_val'), prefs.get('start_after_unit', 'PER'), 1), 1), last)
            n0 = min(max(periods(prefs['interval_val'], prefs.get('interval_unit', 'PER'), last), 1), total - start0)
        dlg = QDialog(self._win)
        dlg.setWindowTitle(f'Arch Sim + Timing: {bench}')
        root, form = QVBoxLayout(dlg), QFormLayout()
        root.addWidget(QLabel('Count the power over:'))
        start, num, whole, info = QSpinBox(), QSpinBox(), QCheckBox('Whole run'), QLabel()
        start.setRange(1, last); start.setValue(start0)
        num.setRange(1, total - start0); num.setValue(n0)
        start.setToolTip('The first period counted; period k starts at k × PER (period 0, the power-up, is never counted)')
        num.setToolTip('How many periods are counted, from the start period on')
        form.addRow('Start period:', start); form.addRow('Number of periods:', num); form.addRow('', whole)
        root.addLayout(form); root.addWidget(info)

        def show():
            num.setMaximum(total - start.value())
            start.setEnabled(not whole.isChecked()); num.setEnabled(not whole.isChecked())
            a, n = (1, last) if whole.isChecked() else (start.value(), num.value())
            info.setText(f'Counts periods {a} to {a + n - 1} of a run of {total} periods.\n'
                         'The whole run is simulated and its timing checked.\n'
                         'Start and number of periods are shared with Measure → Power.')
        for sig in (start.valueChanged, num.valueChanged, whole.toggled):
            sig.connect(lambda *_: show())
        whole.setChecked(bool(self._save_prefs.get('arch_power_whole_run', False)))
        show()
        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Cancel)
        run = bb.addButton('Run', QDialogButtonBox.ButtonRole.AcceptRole)
        bb.accepted.connect(dlg.accept); bb.rejected.connect(dlg.reject)
        root.addWidget(bb)
        bb.button(QDialogButtonBox.StandardButton.Cancel).setAutoDefault(False)
        run.setDefault(True)                    # Enter = Run; once in the dialog, or Cancel took it
        start.setFocus(); start.selectAll()
        if not dlg.exec():
            return None
        if whole.isChecked() != bool(self._save_prefs.get('arch_power_whole_run', False)):
            self._save_prefs['arch_power_whole_run'] = whole.isChecked()
            wrt_yml(str(self._save_prefs_path), self._save_prefs)
        if whole.isChecked():
            return []
        a, n = start.value(), num.value()
        if (a, n) != (start0, n0):              # an entry such as 1.9 PER is kept unless changed here
            prefs.update(start_after_val=str(a), start_after_unit='PER', interval_val=str(n), interval_unit='PER')
            wrt_yml(str(self._power_meas_prefs_path), prefs)
        return ['--power-from', str(a), '--power-periods', str(n)]

    def _on_arch_sim(self, run_mode=None):
        """Arch Sim: run CarrySave tools/port_bench.py on this bench in a QProcess (the UI stays
        live), its output streamed into a log window; the verdict goes in the window title.
        port_bench itself stops when the schematic is newer than the iVerilog run, or when a
        design-rule check (cell_check.py, the two-driver / no-driver net check) finds anything."""
        import time
        from PySide6.QtCore import QProcess, QTimer
        from PySide6.QtGui import QFont, QTextCursor
        from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPlainTextEdit, QPushButton,
                                       QLabel, QMessageBox)
        bench = self._sym_name
        engine = str(self._settings.value('main/arch_engine', 'swift'))
        if run_mode:     # Run Simulation with Arch Sim / Arch Sim + Timing: CarrySave tools/arch_run.py
            tool = ['tools/arch_run.py', bench, '--mode', run_mode, '--engine', engine]
            label = 'Arch Sim + Timing' if run_mode == 'timing' else 'Arch Sim'
        else:            # Simulation -> Compare Arch Sim with iVerilog: tools/port_bench.py
            tool, label = ['tools/port_bench.py', bench], 'Compare Arch Sim with iVerilog'
        if self._arch_dlg is not None and self._arch_dlg.property('running'):
            self._arch_dlg.raise_(); self._arch_dlg.activateWindow()
            return
        window = self._ask_arch_power_window(bench) if run_mode == 'timing' else []
        if window is None:
            return

        class RunDialog(QDialog):
            def reject(self):
                """Close, Esc and the window's x: ask first while the run is going (closing stops it; designer
                2026-12-17: closed during a rebuild, so no waveforms appeared)."""
                if self.property('running'):
                    box = QMessageBox(QMessageBox.Icon.Question, label,
                                      f'{bench} is still running. Closing this window stops it, and no waveforms '
                                      'will be shown.', parent=self)
                    stop = box.addButton('Stop the Run', QMessageBox.ButtonRole.DestructiveRole)
                    keep = box.addButton('Keep Running', QMessageBox.ButtonRole.RejectRole)
                    box.setDefaultButton(keep)
                    box.exec()
                    if box.clickedButton() is not stop and self.property('running'):
                        return
                super().reject()

        dlg = RunDialog(self._win)
        dlg.setWindowTitle(f'{label}: {bench} (running)')
        dlg.resize(1000, 600)
        dlg.setSizeGripEnabled(True)
        root = QVBoxLayout(dlg)
        log = QPlainTextEdit(dlg)
        log.setReadOnly(True)
        log.setFont(QFont('Monospace', 10))
        log.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        root.addWidget(log)
        row = QHBoxLayout()
        clock_lbl = QLabel('', dlg)          # elapsed time, so a long silent step is seen to be running
        row.addWidget(clock_lbl)
        row.addStretch(1)
        save_btn = QPushButton('Save…')
        save_btn.setToolTip('Save this window\'s text to a file')
        rerun_btn = QPushButton('Run Again')
        close_btn = QPushButton('Close')
        tree_btn = QPushButton('Power Tree')      # as Disp Meas -> Arch Power Tree (designer 2026-12-17)
        tree_btn.setToolTip('Open the chart of the power of every block of this run (click a block to zoom in)')
        tree_btn.setVisible(run_mode == 'timing')
        tree_btn.setEnabled(False)                # until the run has made it
        row.addWidget(tree_btn); row.addWidget(save_btn); row.addWidget(rerun_btn); row.addWidget(close_btn)
        root.addLayout(row)
        report = Path(_CARRYSAVE_DIR) / 'out' / 'port' / bench.lower() / 'compare.yaml'
        save_dir = Path(_CARRYSAVE_DIR) / 'out' / ('tp' if run_mode == 'timing' else 'port' if not run_mode else 'arch') / bench.lower()
        save_name = f"{bench}_{(run_mode or 'compare')}_{engine if run_mode else 'iverilog'}.txt"

        def save():
            from PySide6.QtWidgets import QFileDialog
            save_dir.mkdir(parents=True, exist_ok=True)
            fn, _ = QFileDialog.getSaveFileName(dlg, f'Save {label} results', str(save_dir / save_name),
                                                'Text files (*.txt);;All files (*)')
            if fn:
                Path(fn).write_text(log.toPlainText())
                self._status.showMessage(f'{label} {bench}: saved to {fn}', 15000)

        proc = QProcess(dlg)
        proc.setWorkingDirectory(_CARRYSAVE_DIR)
        proc.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        state = {'last': '', 't0': 0.0, 'step': 0.0}
        timer = QTimer(dlg)
        timer.setInterval(1000)

        def tick():
            now = time.monotonic()
            clock_lbl.setText(f'Running: {now - state["t0"]:.0f} s, this step {now - state["step"]:.0f} s')

        def emit(text):
            log.moveCursor(QTextCursor.MoveOperation.End)
            log.insertPlainText(text)
            log.moveCursor(QTextCursor.MoveOperation.End)

        def on_out():
            t = bytes(proc.readAllStandardOutput()).decode(errors='replace')
            emit(t)
            for ln in t.splitlines():
                if ln.strip():
                    state['last'] = ln.strip()
                    state['step'] = time.monotonic()

        def again():
            nonlocal window
            w = self._ask_arch_power_window(bench) if run_mode == 'timing' else []
            if w is not None:
                window = w
                start()

        def start():
            log.clear()
            args = list(tool) + window
            if run_mode:     # the displayed nodes; all with Save All Nodes ticked or nothing displayed (designer
                # 2026-12-17). Not the probed instances: Arch Sim's power does not come from this file, and a
                # probe on the whole cell (TST_CORDIC4, X1) saved all 80 MB
                self._save_shown_nodes()        # the Display ticks as they are now, as for iVerilog and Swift
                dump, _bits = self._verilog_dump_plan(bench, self._save_only_shown_enabled(), probes=False)
                if dump:
                    args += ['--save', ','.join(dump)]
            emit(f'$ cd {_CARRYSAVE_DIR}\n$ vy {" ".join(args)}\n\n')
            dlg.setProperty('running', True)
            dlg.setWindowTitle(f'{label}: {bench} (running)')
            rerun_btn.setEnabled(False)
            tree_btn.setEnabled(False)
            self._arch_btn.setEnabled(False)
            self._status.showMessage(f'{label}: {bench} ...')
            state['t0'] = state['step'] = time.monotonic()
            tick(); timer.start()
            mem_cap.limit_self(bench)               # memory_cap.yaml may have changed since the last run
            state['cap'] = mem_cap.wrap([_VENV_PYTHON, '-u'] + args, bench, f'The {label} run')
            proc.start(state['cap'].cmd[0], state['cap'].cmd[1:])

        def ended():
            timer.stop()
            clock_lbl.setText(f'Ended after {time.monotonic() - state["t0"]:.0f} s')

        def done(code, _status):
            on_out()
            ended()
            dlg.setProperty('running', False)
            rerun_btn.setEnabled(True)
            self._arch_btn.setEnabled(True)
            capped = state['cap'].tripped(code)
            if capped:
                verdict = 'stopped at the memory limit'
                emit('\n' + mem_cap.message(bench, state['cap'].what) + '\n')
                code = -1
            elif code == 0:
                verdict = 'done' if run_mode else '0 differences'
            elif code == 1:
                verdict = 'DIFFERENCES (first ones listed above)'
            elif code == 3:
                verdict = 'cells without timing data (listed above): characterize them, then run again'
            else:
                verdict = f'stopped: {state["last"]}'
            emit(f'\n== {verdict}\n')
            if code in (0, 1) and not run_mode:
                emit(f'report: {report}\n')
            tree_btn.setEnabled(run_mode == 'timing' and code == 0)
            if run_mode == 'timing' and code == 0:
                emit(f'reports: {Path(_CARRYSAVE_DIR) / "out" / "tp" / bench.lower()}/ (Disp Meas: Arch Timing Rprt, Arch Power Tree)\n')
            dlg.setWindowTitle(f'{label}: {bench}: {verdict}')
            self._status.showMessage(f'{label} {bench}: {verdict}', 15000)
            if capped:
                self._memory_cap_dialog(state['cap'].what)
            if run_mode and code == 0:
                self._last_verilog_simulator = label    # Display reopens these; the combo may have changed since
                self._save_shown_nodes()        # nodes ticked during the run
                self._open_verilog_viewer(bench, _ensure_specs_file(bench, 'iVerilog'),
                                          simulator=self._last_verilog_simulator)

        def errored(_err):
            if _err == QProcess.ProcessError.FailedToStart and dlg.property('running'):   # a crash: done()
                ended()
                dlg.setProperty('running', False)
                rerun_btn.setEnabled(True)
                self._arch_btn.setEnabled(True)
                emit(f'\n== could not start: {proc.errorString()}\n')
                dlg.setWindowTitle(f'{label}: {bench}: could not start')

        def closing(_res):
            if proc.state() != QProcess.ProcessState.NotRunning:
                proc.kill(); proc.waitForFinished(2000)
            self._arch_btn.setEnabled(True)

        timer.timeout.connect(tick)
        proc.readyReadStandardOutput.connect(on_out)
        proc.finished.connect(done)
        proc.errorOccurred.connect(errored)
        rerun_btn.clicked.connect(lambda: again())
        tree_btn.clicked.connect(lambda: self._open_arch_report('power_tree.html'))
        save_btn.clicked.connect(save)
        close_btn.clicked.connect(dlg.close)
        dlg.finished.connect(closing)
        self._arch_dlg = dlg
        dlg.show()
        start()

    def _on_arch_engine(self):
        """Simulation -> Arch Sim Engine...: which program runs Arch Sim (Struct) and Arch Sim + Timing
        (TimedSim); saved (main/arch_engine). Every engine gives timed waveforms (CarrySave tools/arch_run.yaml
        timed_events) and runs Arch Sim itself; Julia or Rust, when it cannot run, stops and says why."""
        from PySide6.QtWidgets import QDialog, QVBoxLayout, QRadioButton, QDialogButtonBox, QLabel
        dlg = QDialog(self._win)
        dlg.setWindowTitle('Arch Sim Engine')
        lay = QVBoxLayout(dlg)
        lay.addWidget(QLabel('Engine for Arch Sim and Arch Sim + Timing\n'
                             '(the same results; only the speed differs).\n'
                             'Timed waveforms (each net at its own time): every engine.\n'
                             'Functional (Arch Sim): every engine.'))
        cur = str(self._settings.value('main/arch_engine', 'swift'))
        buttons = {}
        for e in _ARCH_ENGINES:
            rb = QRadioButton(e.capitalize(), dlg)
            rb.setChecked(e == cur)
            lay.addWidget(rb); buttons[e] = rb
        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        bb.accepted.connect(dlg.accept); bb.rejected.connect(dlg.reject)
        lay.addWidget(bb)
        if dlg.exec():
            e = next(k for k, rb in buttons.items() if rb.isChecked())
            self._settings.setValue('main/arch_engine', e)
            self._status.showMessage(f'Arch Sim engine: {e}', 8000)

    def _open_arch_report(self, name):
        """Disp Meas -> Arch Timing Rprt / Arch Power Tree: a report of the last Arch Sim + Timing run
        (CarrySave out/tp/<bench>/), opened with the desktop's program for it."""
        from PySide6.QtCore import QUrl
        from PySide6.QtGui import QDesktopServices
        f = Path(_CARRYSAVE_DIR) / 'out' / 'tp' / self._sym_name.lower() / name
        if not f.exists():
            self._status.showMessage(f'{f}: none yet (run Arch Sim + Timing first)', 10000)
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(f)))

    def _on_run_dispatch(self):
        # While a SPICE run is in progress the Run button (and Ctrl+R) reads
        # "Stop Simulation" and stops it instead.
        if self._spice_run is not None:
            self._stop_spice()
            return
        sim = self._simulator_combo.currentText()
        if self._blocked_cells_abort(sim):
            return
        if sim != 'Spice' and self._model_mismatch_abort(sim):
            return
        if sim in _ARCH_SIMS:
            self._on_arch_sim(run_mode='timing' if sim == 'Arch Sim + Timing' else 'functional')
            return
        if sim == 'Spice':
            # For SPICE, the hierarchy source must be Spice so the node table
            # and display groups map to the SPICE raw file.
            if self._hierarchy_combo.currentText() != 'Spice':
                self._hierarchy_combo.blockSignals(True)
                self._hierarchy_combo.setCurrentText('Spice')
                self._hierarchy_combo.blockSignals(False)
                self._on_hierarchy_combo_changed('Spice')
            self._on_run()
        else:
            # For Verilog simulators, do not force the hierarchy switch here.
            # _on_run_verilog generates the netlist, runs the parse_verilog
            # pipeline (which creates the .mod files), and then builds the
            # Verilog hierarchy tree and refreshes the UI. Forcing the switch
            # before the pipeline runs produced a blocking "Verilog hierarchy
            # not found" error.
            self._on_run_verilog(simulator=sim)

    def _model_mismatch_abort(self, sim: str) -> bool:
        """True (and SimError.md written, dialog shown) when an instance at any depth of the
        bench has a MODEL naming another cell than the one it places (lib/model_check.py):
        the Verilog netlist would call that other module (designer, 2026-11-25). Digital
        simulators only: a SPICE netlist calls the symbol's name, not MODEL."""
        lib_paths = parse_xschem_lib_paths()
        sym = find_symbol_file(self._sym_name, lib_paths) if self._sym_name else None
        sch = ((find_sch_for_sym(sym) if sym is not None else None)
               or (find_sch_in_library(self._sym_name, lib_paths) if self._sym_name else None))
        if sch is None:
            return False
        found = model_mismatches(sch, lib_paths, find_sch_for_sym)
        if not found:
            return False
        hits = model_items(found)
        path, head = write_sim_error('model_mismatch', self._sym_name, sim, self._proj_dir,
                                     items=hits, netlist=sch)
        self._abort_dialog('Instances call another cell\'s model', head +
                           '\nThese instances name the wrong MODEL:\n\n'
                           + '\n\n'.join(hits[:10])
                           + (f'\n… {len(hits) - 10} more (all in SimError.md)'
                              if len(hits) > 10 else ''))
        return True

    def _blocked_cells_abort(self, sim: str) -> bool:
        """True (and SimError.md written, dialog shown) when the test bench places a cell listed
        in lib/blocked_cells.yaml -- cells not to be simulated until fixed (designer, 2026-11-19).
        Applies to every simulator. A bench whose schematic can't be found is not checked."""
        from lib.blocked_cells import blocked_instances
        lib_paths = parse_xschem_lib_paths()
        sym = find_symbol_file(self._sym_name, lib_paths) if self._sym_name else None
        sch = ((find_sch_for_sym(sym) if sym is not None else None)
               or (find_sch_in_library(self._sym_name, lib_paths) if self._sym_name else None))
        if sch is None:
            print(f'[run_sim_ui] blocked-cells check skipped: no schematic for {self._sym_name}')
            return False
        hits = blocked_instances(sch, lib_paths, find_sch_for_sym)
        if not hits:
            return False
        path, head = write_sim_error('blocked', self._sym_name, sim, self._proj_dir,
                                     items=hits, netlist=sch)
        self._abort_dialog('Cells not to be simulated until fixed', head +
                           '\nThe test bench places these cells:\n\n'
                           + '\n'.join(hits[:15])
                           + (f'\n… {len(hits) - 15} more (all in SimError.md)'
                              if len(hits) > 15 else ''))
        return True

    # ── hierarchy source toggle ───────────────────────────────────────────────

    def _on_hierarchy_combo_changed(self, text: str):
        kind = text.lower()
        if kind == self._hierarchy_kind:
            return

        if kind == 'verilog':
            if self._verilog_top is None:
                # Run the full "make sure it's fresh" sequence (regenerate
                # netlist, sync child libraries, run the pipeline) rather than
                # just reading whatever .mod files already happen to be on
                # disk -- this is what makes the first switch to Verilog
                # hierarchy in a session (including at startup, since
                # _on_simulator_changed triggers this for iVerilog/Swift
                # DUTs) reflect the current schematic instead of silently
                # showing a stale tree from before the last edit.
                vtop = self._ensure_verilog_hierarchy_fresh()
                if vtop is None:
                    # Netlist/pipeline generation failed outright (e.g. no
                    # schematic found). Don't block with a modal warning;
                    # just stay on the SPICE hierarchy and tell the user.
                    self._hierarchy_combo.blockSignals(True)
                    self._hierarchy_combo.setCurrentText('Spice')
                    self._hierarchy_combo.blockSignals(False)
                    self._status.refusal('on_hierarchy_combo_changed', sym_name=self._sym_name)
                    return
                self._verilog_top = vtop
            self._top = self._verilog_top
            self._root_key = 'vdut'
            self._hierarchy_kind = 'verilog'
        else:
            self._top = self._spice_top
            self._root_key = 'xdut'
            self._hierarchy_kind = 'spice'

        sim_common._group_parallel_instances = (kind == 'spice')
        init_node_states(self._top, root_key=self._root_key, kind=self._hierarchy_kind)
        self._populate_tree()
        self._reapply_probe_tree_marks()

    # ── tree population ───────────────────────────────────────────────────────

    def _populate_tree(self):
        self._tree.clear()
        top = self._top
        root_key = getattr(self, '_root_key', 'xdut')
        root_item = self._TWI(self._tree, [top.name, '(top)'])
        root_item.setData(0, self._Qt.UserRole, root_key)
        self._add_children_to_tree(root_item, top, root_key)
        self._tree_populating = True
        self._tree.expandItem(root_item)     # only the top level open
        self._tree_populating = False

    def _add_children_to_tree(self, parent_item, sc: SubcktInfo, parent_path: str):
        """Add tree items for every child instance of sc.

        Distinct instances (different net connections) → one item each, labelled
        by instance name.  Parallel instances (identical connections) → one item
        labelled by circuit type with a ×N count.
        """
        for child_label, child_sc, inst_suffix, is_parallel, count in _ordered_children(sc):
            child_path = f'{parent_path}.{inst_suffix}'
            if is_parallel:
                display_label = f'{child_label} (×{count})'
                item = self._TWI(parent_item, [display_label, inst_suffix.upper()])
            else:
                item = self._TWI(parent_item, [child_label, child_sc.name])
            item.setData(0, self._Qt.UserRole, child_path)
            if child_sc:
                self._add_children_to_tree(item, child_sc, child_path)

    # ── tree selection → node table ───────────────────────────────────────────

    def _on_tree_item_expanded(self, item):
        if self._tree_populating:
            return
        for i in range(item.childCount()):
            self._tree.collapseItem(item.child(i))

    def _on_tree_selection(self, current, _previous):
        if current is None:
            return
        inst_path = current.data(0, self._Qt.UserRole)
        if inst_path:
            self._populate_node_table(inst_path)

    def _populate_node_table(self, inst_path: str):
        # Flush any in-progress edits from the previous table
        self._flush_node_table()

        states = get_node_states(inst_path)
        if not states:
            self._node_table.setRowCount(0)
            self._hide_cb.setVisible(False)
            return

        self._current_circuit = inst_path

        # Update the Hide checkbox — block signals to avoid re-entry
        group_label = self._get_group_label(inst_path)
        self._hide_cb.blockSignals(True)
        self._hide_cb.setChecked(bool(self._hidden_groups.get(group_label, False)))
        self._hide_cb.blockSignals(False)
        self._hide_cb.setVisible(group_label is not None)
        self._node_table.setRowCount(0)
        self._node_table.blockSignals(True)

        # Use _inst_subckt for port ordering (avoids searching by type name)
        sc = _inst_subckt.get(inst_path)
        port_set = set(sc.ports) if sc else set()

        rows = []
        # Ports first (symbol pin order), then internal nets in natural order
        # (R9 before R10; designer, 2026-12-07), then V-source branch currents
        if sc:
            rows += [(p, 'port') for p in sc.ports]
            rows += [(n, 'net')  for n in sorted(sc.internal_nets, key=_natural_sort_key)]
            rows += [(f'I({v})', 'current') for v in sc.vsrcs]
        else:
            rows = [(n, 'net') for n in sorted(states.keys())]

        # 2-d buses get ▸/▾ and, when open, one Display-only row per outer index
        module = sc.name if (sc and self._hierarchy_kind == 'verilog') else None
        table_rows = []
        for node, kind in rows:
            dims = _packed_2d_dims(module, node) if module else None
            table_rows.append((node, kind, dims, None))
            if dims and (inst_path, node) in self._open_2d:
                table_rows += [(node, 'element', dims, k) for k in dim_indices(*dims[0])]

        self._node_table.setRowCount(len(table_rows))
        for row, (node, kind, dims, k) in enumerate(table_rows):
            st = states.get(node, {'save': False, 'display': False})
            if kind == 'element':
                self._add_element_row(row, inst_path, node, dims, k, st)
                continue

            if dims:
                arrow = '▾ ' if (inst_path, node) in self._open_2d else '▸ '
                name_item = self._TWItem(f'{arrow}{node}[{dims[0][0]}:{dims[0][1]}]'
                                         f'[{dims[1][0]}:{dims[1][1]}]')
                name_item.setData(self._Qt.UserRole, node)
                name_item.setToolTip(f'Click to show one row per {node}[k]')
            elif sc and len(sc.widths.get(node) or ()) == 2:
                hi, lo = sc.widths[node]
                name_item = self._TWItem(f'{node}[{hi}:{lo}]')
            else:
                name_item = self._TWItem(node)
            name_item.setFlags(self._Qt.ItemIsEnabled | self._Qt.ItemIsSelectable)
            name_item.setData(self._Qt.UserRole + 1, node)     # the node, for multi-row selection
            if kind == 'port':
                name_item.setForeground(
                    self._node_table.palette().highlight().color()
                )
            elif kind == 'current':
                # Italicise to distinguish branch currents from voltage nodes
                font = name_item.font()
                font.setItalic(True)
                name_item.setFont(font)
            self._node_table.setItem(row, 0, name_item)

            for col, key in ((1, 'save'), (2, 'display')):
                cb = self._CBox()
                if key == 'display' and dims and st.get('elements') is not None:
                    # Some elements only: shown as partly checked; a click sets all/none
                    cb.setTristate(True)
                    cb.setCheckState(self._Qt.PartiallyChecked)
                    cb.clicked.connect(
                        lambda _=False, n=node: self._on_node_checkbox(n, 'display', True))
                elif key == 'save' and st.get('display'):
                    # Displayed nodes are always saved (designer 2026-12-14)
                    cb.setChecked(True)
                    cb.setEnabled(False)
                    cb.setToolTip('Saved because Display is ticked.')
                elif key == 'save' and full_save_on():
                    # Save All Nodes is ticked: saved unless excluded here or by a Clear in the
                    # Circuit Hierarchy menu ('nosave'); unticking it keeps only the nodes saved by
                    # hand (designer 2026-12-14, TST_INCA)
                    cb.setChecked(node_is_saved(st))
                    cb.setToolTip('Save All Nodes is ticked: untick to leave this node out.')
                    cb.stateChanged.connect(
                        lambda checked, n=node: self._on_node_checkbox(n, 'save', bool(checked)))
                else:
                    cb.setChecked(st[key])
                    cb.stateChanged.connect(
                        lambda checked, n=node, k=key: self._on_node_checkbox(n, k, bool(checked))
                    )
                self._node_table.setCellWidget(row, col, cb)

        self._node_table.blockSignals(False)

    def _add_element_row(self, row: int, inst_path: str, node: str, dims, k: int, st: dict):
        """Row `row` of the Nodes table: element node[k] of a 2-d bus. Display only (iVerilog
        records every signal, so Save has nothing to choose); ticked when the bus is displayed
        whole, or when k is in its 'elements' list."""
        item = self._TWItem(f'      {node}[{k}]')
        item.setFlags(self._Qt.ItemIsEnabled)
        self._node_table.setItem(row, 0, item)
        blank = self._TWItem('')
        blank.setFlags(self._Qt.NoItemFlags)
        self._node_table.setItem(row, 1, blank)
        sel = st.get('elements')
        cb = self._CBox()
        cb.setChecked(bool(st['display']) and (sel is None or k in sel))
        cb.stateChanged.connect(
            lambda checked, n=node, d=dims, kk=k: self._on_element_checkbox(n, d, kk, bool(checked)))
        self._node_table.setCellWidget(row, 2, cb)

    def _on_node_cell_clicked(self, row: int, col: int):
        """A click on a 2-d bus's name opens or closes its element rows."""
        item = self._node_table.item(row, 0)
        node = item.data(self._Qt.UserRole) if (item is not None and col == 0) else None
        circuit = getattr(self, '_current_circuit', None)
        if not node or not circuit:
            return
        key = (circuit, node)
        self._open_2d.symmetric_difference_update({key})
        self._populate_node_table(circuit)

    def _on_element_checkbox(self, node: str, dims, k: int, checked: bool):
        """Display tick of node[k]: all ticked → the whole bus; none → not displayed;
        otherwise display=True with 'elements' listing the ticked outer indices."""
        circuit = getattr(self, '_current_circuit', None)
        st = _node_states.get(circuit, {}).get(node)
        if st is None:
            return
        every = dim_indices(*dims[0])
        sel = set(every if st.get('elements') is None and st['display'] else
                  (st.get('elements') or []))
        sel = (sel | {k}) if checked else (sel - {k})
        st.pop('elements', None)
        st['display'] = bool(sel)
        if sel and len(sel) < len(every):
            st['elements'] = [i for i in every if i in sel]
        _persist_node_states()
        self._repopulate_node_table_later(circuit)

    def _repopulate_node_table_later(self, circuit: str):
        """Rebuild the Nodes table after the clicked checkbox's signal returns (rebuilding
        inside it would delete the checkbox while Qt is still using it)."""
        from PySide6.QtCore import QTimer
        QTimer.singleShot(0, lambda: getattr(self, '_current_circuit', None) == circuit
                          and self._populate_node_table(circuit))

    def _flush_node_table(self):
        """No-op placeholder; checkboxes update state directly via signals."""
        pass

    def _selected_nodes(self) -> list[str]:
        """The nodes of the selected rows of the Nodes table (element rows left out)."""
        rows = sorted({i.row() for i in self._node_table.selectionModel().selectedRows()})
        out = []
        for r in rows:
            it = self._node_table.item(r, 0)
            n = it.data(self._Qt.UserRole + 1) if it is not None else None
            if n:
                out.append(n)
        return out

    @staticmethod
    def _set_node_flag(st: dict, key: str, value: bool):
        """Save or Display of one node. Save while Save All Nodes is on also sets the
        exclusion: unticked = left out of Save All ('nosave')."""
        if key == 'display':
            st['display'] = value
            st.pop('elements', None)
            return
        st['save'] = value
        if value or not full_save_on():
            st.pop('nosave', None)
        else:
            st['nosave'] = True

    def _on_node_checkbox(self, node: str, key: str, checked: bool):
        circuit = getattr(self, '_current_circuit', None)
        if circuit and circuit in _node_states:
            if node in _node_states[circuit]:
                sel = self._selected_nodes()
                targets = sel if node in sel else [node]      # a tick on a selected row: all of them
                for n in targets:
                    if n in _node_states[circuit]:
                        self._set_node_flag(_node_states[circuit][n], key, checked)
                _persist_node_states()
                self._repopulate_node_table_later(circuit)    # Save boxes follow Display, rows follow

    def _on_node_table_menu(self, pos):
        """Right-click in the Nodes table: Save / Display for every selected row."""
        circuit = getattr(self, '_current_circuit', None)
        row = self._node_table.rowAt(pos.y())
        if row >= 0 and not self._node_table.item(row, 0).isSelected():
            self._node_table.selectRow(row)
        nodes = [n for n in self._selected_nodes() if circuit in _node_states and n in _node_states[circuit]]
        if not nodes:
            return
        menu = self._Menu(self._node_table)
        acts = {menu.addAction(f'Save ({len(nodes)} selected)'): ('save', True),
                menu.addAction(f'Don\'t Save ({len(nodes)} selected)'): ('save', False),
                menu.addAction(f'Display ({len(nodes)} selected)'): ('display', True),
                menu.addAction(f'Clear Display ({len(nodes)} selected)'): ('display', False)}
        act = menu.exec(self._node_table.viewport().mapToGlobal(pos))
        if act not in acts:
            return
        key, val = acts[act]
        for n in nodes:
            self._set_node_flag(_node_states[circuit][n], key, val)
        _persist_node_states()
        self._populate_node_table(circuit)
        if key == 'display':
            self._on_display_btn(raise_viewer=False)

    # ── right-click context menu ──────────────────────────────────────────────

    def _on_tree_context_menu(self, pos):
        item = self._tree.itemAt(pos)
        if item is None:
            return
        inst_path = item.data(0, self._Qt.UserRole)
        if not inst_path:
            return

        menu = self._Menu(self._tree)
        save_act           = menu.addAction('Save All')
        display_act        = menu.addAction('Display All')
        save_act_children       = menu.addAction('Save All (+ Children)')
        display_act_children    = menu.addAction('Display All (+ Children)')
        menu.addSeparator()
        clear_disp_act = menu.addAction('Clear Display')
        clear_save_act = menu.addAction('Clear Saves')
        clear_all_children_act  = menu.addAction('Clear All (+ Children)')
        clear_disp_children_act = menu.addAction('Clear Display (+ Children)')
        menu.addSeparator()
        simulator = self._simulator_combo.currentText()
        is_digital = simulator in _DIGITAL_SIMS
        if is_digital:
            is_probed = inst_path in _digital_power_selections
            children_probed_set = _digital_power_selections
        else:
            is_probed = inst_path in _supply_probing or inst_path in _behavioral_probing
            children_probed_set = set(_supply_probing) | set(_behavioral_probing)
        probe_act  = menu.addAction('Probe Power')
        probe_act.setCheckable(True)
        probe_act.setChecked(is_probed)
        menu.addSeparator()
        sc_item = _inst_subckt.get(inst_path)
        child_entries = list(_ordered_children(sc_item)) if sc_item else []
        has_children  = bool(child_entries)
        child_prefix  = inst_path + '.'
        children_probed = any(
            ip.startswith(child_prefix)
            for ip in children_probed_set
        )
        probe_children_act = menu.addAction('Probe Children')
        probe_children_act.setEnabled(has_children)
        clear_children_act = menu.addAction('Clear Children')
        clear_children_act.setEnabled(children_probed)

        action = menu.exec(self._tree.viewport().mapToGlobal(pos))
        if action == save_act:
            self._set_all(inst_path, 'save', True)
        elif action == display_act:
            self._set_all(inst_path, 'display', True)
        elif action == save_act_children:
            # every level below (designer 2026-12-14: power of one circuit and its children)
            self._set_recursive(inst_path, 'save', True)
        elif action == display_act_children:
            self._set_all_one_level(inst_path, child_entries, 'display', True)
        elif action == clear_disp_act:
            self._set_all(inst_path, 'display', False)
        elif action == clear_save_act:
            self._set_recursive(inst_path, 'save', False)
        elif action == clear_all_children_act:
            self._set_recursive(inst_path, 'save', False)
            self._set_recursive(inst_path, 'display', False)
            # and the power probes, which also save nodes (designer 2026-12-17, TST_CORDIC4)
            if is_digital:
                self._clear_digital_children(inst_path)
                if is_probed:
                    self._remove_digital_power_selection(inst_path)
            else:
                self._clear_children(inst_path)
                if is_probed:
                    self._remove_supply_probe(inst_path)
        elif action == clear_disp_children_act:
            self._set_recursive(inst_path, 'display', False)
        elif action == probe_act:
            if is_probed:
                if is_digital:
                    self._remove_digital_power_selection(inst_path)
                else:
                    self._remove_supply_probe(inst_path)
            else:
                if is_digital:
                    self._add_digital_power_selection(inst_path)
                else:
                    self._add_supply_probe(inst_path)
        elif action == probe_children_act:
            if is_digital:
                self._select_digital_children(inst_path, child_entries)
            else:
                self._probe_children(inst_path, child_entries)
        elif action == clear_children_act:
            if is_digital:
                self._clear_digital_children(inst_path)
            else:
                self._clear_children(inst_path)

        cur = getattr(self, '_current_circuit', None)
        if cur is not None and (cur == inst_path or cur.startswith(inst_path + '.')):
            self._populate_node_table(cur)

        # Not Probe Children with a digital simulator: it only marks instances for the power
        # calculation, so the open viewer has nothing new to show (designer, 2026-12-22).
        if action in (display_act, display_act_children, clear_disp_act,
                      clear_all_children_act, clear_disp_children_act):
            self._on_display_btn(raise_viewer=False)

    def _set_all(self, inst_path: str, key: str, value: bool, persist: bool = True):
        if inst_path in _node_states:
            for node in _node_states[inst_path]:
                if key == 'display' and value and node.upper() in _SUPPLY_RAIL_NODES:
                    continue
                self._set_node_flag(_node_states[inst_path][node], key, value)
            if persist:
                _persist_node_states()

    def _set_all_one_level(
        self, inst_path: str, child_entries: list, key: str, value: bool,
    ):
        """Set node_states[key] = value for inst_path itself and its direct
        children only (one level down) -- does not recurse further."""
        self._set_all(inst_path, key, value, persist=False)
        for _, child_sc, inst_suffix, _, _ in child_entries:
            if child_sc is None:
                continue
            self._set_all(f'{inst_path}.{inst_suffix}', key, value, persist=False)
        _persist_node_states()

    def _set_nodes(
        self, inst_path: str, node_names: list[str], key: str, value: bool,
        persist: bool = True,
    ):
        """Set node_states[key] = value for only the given node names within
        inst_path, leaving every other node (e.g. ports, when node_names is
        internal nets, or vice versa) untouched."""
        if inst_path in _node_states:
            states = _node_states[inst_path]
            for name in node_names:
                if key == 'display' and value and name.upper() in _SUPPLY_RAIL_NODES:
                    continue
                if name in states:
                    states[name][key] = value
                    if key == 'display':
                        states[name].pop('elements', None)
            if persist:
                _persist_node_states()

    def _set_recursive(self, inst_path: str, key: str, value: bool):
        """Set node_states[key] = value for inst_path and all descendant paths."""
        prefix = inst_path + '.'
        changed = False
        for path, states in _node_states.items():
            if path == inst_path or path.startswith(prefix):
                for node, st in states.items():
                    if key == 'display' and value and node.upper() in _SUPPLY_RAIL_NODES:
                        continue
                    self._set_node_flag(st, key, value)
                changed = True
        if changed:
            _persist_node_states()

    # ── supply-current / power probing ─────────────────────────────────────────

    def _persist_probes(self):
        """Write the current probe selection to probes.yml so it survives a
        Main Simulation Interface restart (see _restore_probes)."""
        data = {
            'supply':  sorted(set(_supply_probing) | set(_behavioral_probing)),
            'digital': sorted(_digital_power_selections),
        }
        wrt_yml(str(self._probes_path), data)

    def _restore_probes(self):
        """Re-apply the circuits probed in a previous session (probes.yml),
        so they don't have to be chosen again after restarting. Instance
        paths that no longer exist in the current hierarchy (e.g. after a
        schematic edit) are silently skipped."""
        if not self._probes_path.exists():
            return
        saved = rd_yml(str(self._probes_path)) or {}
        restored = 0
        for inst_path in saved.get('supply', []):
            if inst_path == 'xdut' or inst_path in _inst_subckt:
                self._add_supply_probe(inst_path, silent=True)
                restored += 1
        for inst_path in saved.get('digital', []):
            if inst_path == 'xdut' or inst_path in _inst_subckt:
                self._add_digital_power_selection(inst_path, silent=True)
                restored += 1
        if restored:
            pass

    def _prune_stale_probes(self) -> int:
        """Remove supply/behavioral/digital-power probes whose instance no
        longer exists in the freshly-rebuilt hierarchy. Call after any
        hierarchy rebuild (Redo Netlist / Redo Verilog Netlist) so a
        renamed/deleted instance's stale probe doesn't linger and later
        surface as a bogus "Not saved" Diagnostics finding — check_raw_coverage
        has no hierarchy-membership check of its own. Returns the number removed."""
        stale_supply = [
            ip for ip in set(_supply_probing) | set(_behavioral_probing)
            if ip != 'xdut' and ip not in _inst_subckt
        ]
        for ip in stale_supply:
            self._remove_supply_probe(ip)
        stale_digital = [
            ip for ip in _digital_power_selections
            if ip != 'xdut' and ip not in _inst_subckt
        ]
        for ip in stale_digital:
            self._remove_digital_power_selection(ip)
        total = len(stale_supply) + len(stale_digital)
        if total:
            self._status.result('prune_stale_probes', total=total)
        return total

    def _add_digital_power_selection(self, inst_path: str, silent: bool = False):
        """Mark inst_path for digital power estimation and update UI state."""
        _digital_power_selections.add(inst_path)
        self._update_probe_tree_mark(inst_path, True)
        self._persist_probes()
        if not silent:
            tag = inst_path.rsplit('.', 1)[-1].upper() if '.' in inst_path else inst_path.upper()

    def _remove_digital_power_selection(self, inst_path: str):
        """Unmark inst_path for digital power estimation and update UI state."""
        _digital_power_selections.discard(inst_path)
        self._update_probe_tree_mark(inst_path, False)
        self._persist_probes()
        tag = inst_path.rsplit('.', 1)[-1].upper() if '.' in inst_path else inst_path.upper()

    def _select_digital_children(self, inst_path: str, child_entries: list):
        added = 0
        for _, child_sc, inst_suffix, _, _ in child_entries:
            if child_sc is None:
                continue
            child_path = f'{inst_path}.{inst_suffix}'
            if child_path not in _digital_power_selections:
                _digital_power_selections.add(child_path)
                self._update_probe_tree_mark(child_path, True)
                added += 1
        self._persist_probes()
        tag = inst_path.rsplit('.', 1)[-1].upper() if '.' in inst_path else inst_path.upper()

    def _clear_digital_children(self, inst_path: str):
        """Clear power-estimation selections from every descendant of inst_path
        (children, grandchildren, ...), not just its direct children."""
        prefix = inst_path + '.'
        to_clear = [
            ip for ip in _digital_power_selections
            if ip.startswith(prefix)
        ]
        for ip in to_clear:
            _digital_power_selections.discard(ip)
            self._update_probe_tree_mark(ip, False)
        self._persist_probes()
        tag = inst_path.rsplit('.', 1)[-1].upper() if '.' in inst_path else inst_path.upper()

    def _probe_children(self, inst_path: str, child_entries: list):
        added = 0
        for _, child_sc, inst_suffix, _, _ in child_entries:
            if child_sc is None:
                continue
            child_path = f'{inst_path}.{inst_suffix}'
            if child_path not in _supply_probing and child_path not in _behavioral_probing:
                self._add_supply_probe(child_path)
                added += 1
            # Children's own nodes (ports and internal nets) are deliberately
            # left untouched — only their supply-current probe is wanted,
            # and that's already guaranteed to be saved via _supply_meas_signals()
            # in _on_run(), independent of _node_states.

        # Save + display the *clicked* circuit's own internal nets (not its
        # ports, and not anything belonging to its children) — this is the
        # circuit being probed, as opposed to what current is being probed
        # from its children.
        sc = _inst_subckt.get(inst_path)
        if sc is not None:
            self._set_nodes(inst_path, sc.internal_nets, 'save', True, persist=False)
            self._set_nodes(inst_path, sc.internal_nets, 'display', True, persist=False)
        _persist_node_states()
        tag = inst_path.rsplit('.', 1)[-1].upper()

    def _clear_children(self, inst_path: str):
        """Clear supply/behavioral probes from every descendant of inst_path
        (children, grandchildren, ...), not just its direct children."""
        prefix = inst_path + '.'
        to_clear = [
            ip for ip in set(list(_supply_probing) + list(_behavioral_probing))
            if ip.startswith(prefix)
        ]
        for ip in to_clear:
            self._remove_supply_probe(ip)
        tag = inst_path.rsplit('.', 1)[-1].upper()

    def _add_supply_probe(self, inst_path: str, silent: bool = False):
        """Enable supply-current probing for inst_path and update UI state."""
        if inst_path == 'xdut':
            sc        = self._top
            inst_nets = list(self._top.ports)
            inst_name = 'XDUT'
        elif '.' in inst_path:
            parent_path = inst_path.rsplit('.', 1)[0]
            inst_suffix = inst_path.rsplit('.', 1)[1]
            parent_sc   = _inst_subckt.get(parent_path)
            sc          = _inst_subckt.get(inst_path)
            if parent_sc is None or sc is None:
                if not silent:
                    self._status.refusal('cannot_probe_supply', inst=inst_path)
                return
            inst_info = next(
                (i for i in parent_sc.instances
                 if i['name'].lower() == inst_suffix),
                None,
            )
            if inst_info is None:
                if not silent:
                    self._status.refusal('cannot_probe_supply', inst=inst_path)
                return
            inst_nets = inst_info['nets']
            inst_name = _spice_safe(inst_info['name'].upper())
        else:
            if not silent:
                self._status.refusal('cannot_probe_supply', inst=inst_path)
            return

        inst_tag = _spice_safe(inst_name)

        # --- Behavioural subcircuit: supply current via internal B-sources ----------
        # When a model is implemented as B-sources (rather than transistors drawing
        # from VDD), VDD draws zero current.  Use the model's own V-source current
        # probes (placed by the model author to measure B-source output) instead.
        if sc.bsrcs and sc.vsrcs:
            ng_path = _ngspice_inst_path(inst_path)
            full_tag = inst_path.removeprefix('xdut.').upper()
            sigs: list[tuple[str, str]] = []
            for vsrc in sc.vsrcs:
                display = f'{full_tag}: {_net_display(vsrc)}'
                if ng_path:
                    raw_sig = f'i(v.{ng_path}.{vsrc.lower()})'
                else:
                    raw_sig = f'i({vsrc.lower()})'
                sigs.append((display, raw_sig))
            _behavioral_probing[inst_path] = sigs
            self._probe_ntlst_btn.setEnabled(True)
            self._update_probe_tree_mark(inst_path, True)
            self._persist_probes()
            if not silent:
                names = ', '.join(v for v in sc.vsrcs)
            return

        # --- Standard subcircuit: inject 0 V ammeter (VCP) in series with VDD ------
        supply_ports = detect_supply_ports(sc, inst_nets)
        if not supply_ports:
            if not silent:
                self._status.refusal('add_supply_probe', inst_path=inst_path)
            return

        # Deduplicate by net name (multiple ports may share the same supply net)
        seen_nets: dict[str, str] = {}
        specs: list[tuple[str, str, str]] = []
        for port, net in supply_ports:
            if net not in seen_nets:
                vsrc_name = f'VCP_{inst_name}_{_spice_safe(net.upper())}'
                seen_nets[net] = vsrc_name
                specs.append((port, net, vsrc_name))

        _supply_probing[inst_path] = specs
        self._probe_ntlst_btn.setEnabled(True)
        self._update_probe_tree_mark(inst_path, True)
        self._persist_probes()
        if not silent:
            names = ', '.join(vsrc for _, _, vsrc in specs)

    def _remove_supply_probe(self, inst_path: str):
        """Disable supply-current probing for inst_path."""
        _supply_probing.pop(inst_path, None)
        _behavioral_probing.pop(inst_path, None)
        self._update_probe_tree_mark(inst_path, False)
        if not _supply_probing and not _behavioral_probing:
            self._probe_ntlst_btn.setEnabled(False)
        self._persist_probes()

    def _on_revert_probes(self):
        """Clear all supply probing and clean up any probed netlist file."""
        for ip in list(_supply_probing.keys()) + list(_behavioral_probing.keys()):
            self._update_probe_tree_mark(ip, False)
        _supply_probing.clear()
        _behavioral_probing.clear()
        probed_path = self._proj_dir / (self._sym_name + '_probed.spice')
        if probed_path.exists():
            try:
                probed_path.unlink()
            except OSError:
                pass
        self._probe_ntlst_btn.setEnabled(False)
        self._persist_probes()

    def _update_probe_tree_mark(self, inst_path: str, probed: bool):
        """Set/clear amber foreground on the tree item for inst_path."""
        from PySide6.QtGui import QColor, QBrush
        amber   = QBrush(QColor('#d4a000'))
        default = QBrush()

        def _walk(item) -> bool:
            if item.data(0, self._Qt.UserRole) == inst_path:
                for col in range(item.columnCount()):
                    item.setForeground(col, amber if probed else default)
                return True
            for i in range(item.childCount()):
                if _walk(item.child(i)):
                    return True
            return False

        root = self._tree.invisibleRootItem()
        for i in range(root.childCount()):
            _walk(root.child(i))

    def _reapply_probe_tree_marks(self):
        """Re-apply amber tree coloring for every instance still actively
        probed. Must be called after any _populate_tree() rebuild, since new
        QTreeWidgetItems always start with default (non-amber) foreground --
        _update_probe_tree_mark() only ever mutates existing items, it
        doesn't persist across a full tree rebuild. Safe to call
        unconditionally for both probe kinds regardless of which hierarchy
        is currently displayed: _update_probe_tree_mark()'s tree walk is a
        no-op for any inst_path not present in the current tree."""
        for ip in set(_supply_probing) | set(_behavioral_probing):
            self._update_probe_tree_mark(ip, True)
        for ip in _digital_power_selections:
            self._update_probe_tree_mark(ip, True)

    # ── sim params dialog ─────────────────────────────────────────────────────

    def _on_sim_params(self):
        if self._simulator_combo.currentText() in _DIGITAL_SIMS:
            self._on_verilog_stop_time()
            return
        sim_type = self._sim_combo.currentText()
        dlg = SimParamsDialog(sim_type, parent=self._win, module_name=self._sym_name,
                               status_callback=self._status.showMessage,
                               proj_dir=self._proj_dir)
        dlg.exec()

    def _on_verilog_stop_time(self):
        """Sim Params in iVerilog / Swift mode (designer, 2026-11-20; the period too,
        2026-12-22): the stop time and the clock period -- FinishTime and Constants PER in the
        bench's Verilog specs file, the same values Edit Inputs shows, so the two always agree
        and they persist in that file. NgSpice's tstop is set to the same stop time; its period
        (FCLK/PER in params.yml, the Params… dialog) is its own and is not changed."""
        from PySide6.QtWidgets import (QDialog, QFormLayout, QLineEdit, QLabel, QPushButton,
                                       QHBoxLayout, QVBoxLayout, QMessageBox)
        from lib.wave_data_model import expr_to_abs_time
        simulator = self._simulator_combo.currentText()
        module_name = self._last_verilog_module or self._sym_name
        specs_path = _ensure_specs_file(module_name, simulator)
        if not specs_path.exists():
            self._status.refusal('on_verilog_stop_time', module_name=module_name)
            return
        # The iVerilog spec is the source of the Swift one, which every Swift run brings in step with it
        # (_sync_swift_from_iverilog): a value saved in the Swift spec alone would be replaced.
        iv_path = _ensure_specs_file(module_name, 'iVerilog') if simulator == 'Swift' else specs_path
        if iv_path != specs_path and iv_path.exists() and (rd_yml(str(iv_path)) or {}).get('TimeSpcs'):
            specs_path = iv_path
        specs = rd_yml(str(specs_path)) or {}
        raw = specs.get('Constants') or {}
        constants = ({str(k): v for k, v in raw.items()} if isinstance(raw, dict) else
                     {str(i[0]): i[1] for i in raw if isinstance(i, (list, tuple)) and len(i) == 2})
        consts = {k: float(v) for k, v in constants.items()
                  if isinstance(v, (int, float)) or str(v).replace('.', '', 1).isdigit()}
        finish = str(specs.get('FinishTime', '64*PER'))

        dlg = QDialog(self._win)
        dlg.setWindowTitle(f'Simulation Parameters — {simulator}')
        dlg.setMinimumWidth(440)
        root = QVBoxLayout(dlg)
        form = QFormLayout()
        ed = QLineEdit(finish)
        ed.setToolTip('A time in ps, or a multiple of a constant, e.g. 64*PER')
        form.addRow('Stop time (FinishTime):', ed)
        per = consts.get('PER')
        per_ed = QLineEdit(f'{per:.12g}' if per is not None else '')
        per_ed.setToolTip('The clock period in ps, a whole number, e.g. 1000')
        form.addRow('Clock period PER (ps):', per_ed)
        root.addLayout(form)
        value_lbl = QLabel()
        root.addWidget(value_lbl)
        note = QLabel('The same values as FinishTime and PER in Edit Inputs: changing either changes both. '
                      'Input changes given in PER move with the period. SPICE has its own period (Params…). '
                      f'Saved in {specs_path}.')
        note.setWordWrap(True)
        note.setStyleSheet('color: #888888;')
        root.addWidget(note)

        def show_value():
            """Check both fields and show what they give; the new period in ps, or None if either is wrong."""
            txt = per_ed.text().strip()
            if not (txt.isascii() and txt.isdigit() and int(txt) > 0):
                value_lbl.setText('Not a valid period: a whole number of ps above 0, e.g. 1000')
                return None
            new_per = int(txt)
            try:
                ps = expr_to_abs_time(ed.text().strip(), {**consts, 'PER': float(new_per)})
            except ValueError as exc:
                value_lbl.setText(f'Not a valid time: {exc}')
                return None
            text = f'= {ps:.12g} ps = {ps / new_per:g} clock periods, clock frequency {1e6 / new_per:g} MHz'
            if new_per != per:
                text += '\nRun the simulation again before measuring power: the last results have the old period.'
            value_lbl.setText(text)
            return new_per
        value_lbl.setWordWrap(True)
        ed.textChanged.connect(lambda _t: show_value())
        per_ed.textChanged.connect(lambda _t: show_value())
        show_value()

        row = QHBoxLayout()
        save_btn, cancel_btn = QPushButton('Save && Close'), QPushButton('Cancel')
        row.addStretch(); row.addWidget(save_btn); row.addWidget(cancel_btn)
        root.addLayout(row)
        cancel_btn.clicked.connect(dlg.reject)
        save_btn.setDefault(True)

        def save():
            new_per = show_value()
            if new_per is None:
                return
            if any(p.poll() is None for p in getattr(self, '_review_dialog_procs', [])):
                # its Save Inputs would write the old value back over this one
                QMessageBox.warning(dlg, 'Edit Inputs is open',
                                    'The Edit Input Signals window is open. Change the stop time '
                                    'and period there (FinishTime, PER), or close it first and try again.')
                return
            new = ed.text().strip()
            data = rd_yml(str(specs_path)) or {}
            data['FinishTime'] = new
            if new_per != per:
                c = data.get('Constants') or {}
                if isinstance(c, dict):
                    c['PER'] = new_per
                else:                                       # the [[name, value], ...] form
                    c = [[k, v] for k, v in c if str(k) != 'PER'] + [['PER', new_per]]
                data['Constants'] = c
                self._period_changed_at[module_name] = time.time()
            wrt_yml(str(specs_path), data)
            _ensure_specs_file(module_name, simulator)      # copy to SimLib/Testbenches too
            glbls.sim_params.setdefault('tran', {})['tstop'] = new
            sv2glbls('sim_params')
            glbls.tstop_saved_at = time.time()
            sv2glbls('tstop_saved_at')
            dlg.accept()
        save_btn.clicked.connect(save)
        dlg.exec()

    # ── circuit params dialog ─────────────────────────────────────────────────

    def _on_ckt_params(self):
        dlg = ParamsDialog(self._params, parent=self._win)
        result = dlg.exec()
        if result is not None:
            self._params = result
            glbls.Per    = _per_from_params(result) or 1e-9
            if self._parsed_tb is not None:
                # File mode: params will be written to the testbench on Run
                self._parsed_tb.params = result
            else:
                wrt_yml(str(self._proj_dir / 'params.yml'), result)

    def _on_init_nodes(self):
        """Edit <bench>/nodeset.yml (initial node voltages for the generated SPICE testbench)."""
        from lib.spice_tb import load_nodeset, save_nodeset, netlist_node_names
        if self._parsed_tb is not None:
            self._status.refusal('on_init_nodes')
            return
        top = getattr(self, '_spice_top', None) or self._top
        known = netlist_node_names(top) if top is not None else set()
        result = NodesetDialog(load_nodeset(self._proj_dir), known, parent=self._win).exec()
        if result is not None:
            save_nodeset(self._proj_dir, result)
            n = len(result['nodes'])

    # ── sources / waveform editing dropdown ─────────────────────────────────

    def _on_save_all_toggled(self, on: bool):
        """Save All Nodes switch: store it in <bench>/save_prefs.yml and apply it
        to the next SPICE run (lib/sim_common.py, set_full_save()) and iVerilog or
        Swift run (_save_only_shown_enabled())."""
        self._save_prefs['save_all_nodes'] = bool(on)
        wrt_yml(str(self._save_prefs_path), self._save_prefs)
        set_full_save(on)
        clear_nosave()                                  # exclusions start afresh either way
        _persist_node_states()
        if getattr(self, '_current_circuit', None):     # the Save column shows the switch
            self._populate_node_table(self._current_circuit)

    def _update_count_power_box(self, simulator: str):
        """Count Power works in iVerilog only: greyed out, with the reason, for every other simulator. Its tick (the
        saved setting) stays as it is (designer, 2026-12-22)."""
        cb = getattr(self, '_count_power_cb', None)
        if cb is None:
            return
        if _COUNT_POWER_ABSENT:
            cb.setEnabled(False)
            cb.setToolTip(_COUNT_POWER_NONE)
            return
        on = simulator == 'iVerilog'
        cb.setEnabled(on)
        cb.setToolTip(_COUNT_POWER_TIP if on else
                      f'Used by iVerilog only. {_COUNT_POWER_WHY.get(simulator, "")} Your setting is kept for iVerilog.')

    def _on_count_power_toggled(self, on: bool):
        """Count Power switch (iVerilog): stored in <bench>/save_prefs.yml, used by the next run."""
        self._save_prefs['count_power'] = bool(on)
        wrt_yml(str(self._save_prefs_path), self._save_prefs)

    def _count_power_on(self, module_name: str | None = None) -> bool:
        """Count Power: save_prefs.yml count_power when set; otherwise on (designer, 2026-12-18), except for a
        bench with its own SPICE calibration (_module_has_own_calibration), which reads the full change list."""
        if _COUNT_POWER_ABSENT:
            return False
        prefs = getattr(self, '_save_prefs', {}) or {}
        if 'count_power' in prefs:
            return bool(prefs['count_power'])
        name = module_name or getattr(self, '_sym_name', None) or ''
        try:
            return not (name and self._module_has_own_calibration(name))
        except Exception:  # noqa: BLE001 -- no calibration readable: the default stands
            return True

    def _count_power_args(self, module_name: str) -> list[str]:
        """makeTB.py's --count-power arguments when Count Power is on, else []: the counts folder
        (DumpDir/TB_<M>Counts), frames of count_frame periods (save_prefs.yml, default 1). Their edges are
        at the fraction of a period of the Measure Power dialog's Start after (1.9 -> 0.9, 1.9, 2.9, ...), so any
        window of whole periods can be measured afterwards."""
        prefs = getattr(self, '_save_prefs', {}) or {}
        if not self._count_power_on(module_name):
            return []
        mp = getattr(self, '_power_meas_prefs', {}) or {}
        start = 0.0
        if mp.get('start_after_unit', 'PER') == 'PER':
            try:
                start = float(mp.get('start_after_val', 0))
            except (TypeError, ValueError):
                start = 0.0
        start = round(start % 1.0, 6)
        frame = float(prefs.get('count_frame', 1))
        cdir = count_chngs.counts_dir(_swift_paths()['dump_dir'], module_name)
        return ['--count-power', str(cdir), '--count-frame', f'{frame:g}', '--count-start', f'{start:g}']

    def _on_edit_signals(self):
        if self._simulator_combo.currentText() in _DIGITAL_SIMS:
            # Verilog simulators have no SPICE-style source specs -- the
            # equivalent per-port stimulus (init values, clock/reset shape)
            # lives in the persisted Verilog specs, edited via the same
            # review dialog (now called Edit Input Signals).
            self._on_edit_verilog()
            return
        sim_type = self._sim_combo.currentText()
        dlg = SourcesDialog(self._top, self._source_vals, self._params,
                            sim_type=sim_type, parent=self._win)
        result = dlg.exec()
        if result is not None:
            self._source_vals = result
            if self._parsed_tb is not None:
                # File mode: push edits back into parsed_tb for render on Run
                update_parsed_sources(self._parsed_tb, result)
            else:
                wrt_yml(str(self._sources_path), result)

    def _on_view_specs_file(self):
        """Open the current testbench's iVerilog/Swift spec YAML -- the same
        file Edit Input Signals, the Waveform Editor and Run Simulation use."""
        simulator = self._simulator_combo.currentText()
        if simulator not in _DIGITAL_SIMS:
            return
        module_name = self._last_verilog_module or self._sym_name
        specs_path = _ensure_specs_file(module_name, simulator)
        if not specs_path.exists():
            self._status.refusal('on_view_specs_file', module_name=module_name)
            return
        _open_in_editor(specs_path)

    def _on_coverage(self):
        """Generate Binary Count / Gray Code Count / Random Inputs stimulus
        for the DUT's driven inputs. See docs/Coverage_Testbenches.md. Writes
        PWL sources (Spice) or TimeSpcs digital stimulus (iVerilog/Swift)
        for whichever Simulator is currently selected. Meant for a single
        async cell; a sync circuit gets a warning listing what would be
        driven, defaulting to Cancel.
        """
        try:
            circuit = coverage.find_dut_circuit(self._top)
        except coverage.DutResolutionError as exc:
            self._status.dialog('on_coverage', exc=exc)
            return

        driven = coverage.driven_inputs(self._top.ports, self._top.port_dirs, circuit)
        if not driven:
            self._status.refusal('on_coverage_2')
            return

        # Coverage exercises every input combination of a single async cell
        # (transition-class power characterization). For a sync circuit --
        # a flip-flop, or a composite like TST_CNTRM8 -- it would only drive
        # the non-clock/reset inputs (e.g. a counter's load value D, read once
        # per wrap), so say exactly what it would drive and default to Cancel.
        if circuit == 'sync':
            from PySide6.QtWidgets import QMessageBox
            kept = [p for p in self._top.ports
                    if self._top.port_dirs.get(p, 'in') == 'in' and p not in driven]
            msg = QMessageBox(self._win)
            msg.setIcon(QMessageBox.Warning)
            msg.setWindowTitle(f'Coverage on a Sync Circuit — {self._top.name}')
            msg.setText(
                f'Coverage is meant for a single async cell; {self._top.name} is sync.\n\n'
                f'It would replace the stimulus on: {", ".join(driven)}\n'
                f'and leave unchanged: {", ".join(kept) or "(none)"}.')
            msg.setInformativeText('Generate Coverage stimulus for these inputs anyway?')
            go_btn = msg.addButton('Continue Anyway', QMessageBox.AcceptRole)
            cancel_btn = msg.addButton('Cancel', QMessageBox.RejectRole)
            msg.setDefaultButton(cancel_btn)
            msg.exec()
            if msg.clickedButton() is not go_btn:
                return

        per_s = _per_from_params(self._params)
        if not per_s or per_s <= 0:
            self._status.refusal('coverage_no_period')
            return

        cov_path = self._proj_dir / 'coverage.yml'
        defaults = {**CoverageDialog._DEFAULTS, 'seed': None}
        saved = load_or_init_yml(cov_path, defaults)

        dlg = CoverageDialog(circuit, driven, saved, parent=self._win)
        result = dlg.exec()
        if result is None:
            return
        wrt_yml(str(cov_path), result)

        self._apply_coverage(driven, result, per_s)

    def _apply_coverage(self, driven: list[str], result: dict, per_s: float) -> None:
        """Generate the Coverage stimulus described by *result* ({'mode',
        'num_periods', 'seed', 'invert'}, optionally 'one_hot': {'ports',
        'active'} and 'complements': [[port, its complement port], ...])
        for the *driven* inputs and write it
        to the SPICE sources and the Verilog specs. Dialog-free: shared by
        _on_coverage and the batch cell characterization
        (characterize_cells.py)."""
        # complements: the second port of each pair is the first's inverse,
        # so the sequence is generated over the independent ports only.
        comp = {c: t for t, c in (result.get('complements') or [])}
        free = [p for p in driven if p not in comp]
        n           = len(free)
        num_periods = result['num_periods']
        # Hold the last generated value for a full period rather than an
        # instant, so it is visible up to (and past) the simulation's tstop.
        finish_pu = float(num_periods) + 1.0
        if result['mode'] == 'binary':
            values = coverage.binary_count_values(num_periods, n)
        elif result['mode'] == 'gray':
            values = coverage.gray_count_values(num_periods, n)
        elif result['mode'] == 'all_pairs':
            values = coverage.all_pairs_values(num_periods, n, seed=result.get('seed'))
        elif result['mode'] == 'single':
            values = coverage.single_change_values(num_periods, n, seed=result.get('seed'))
        else:
            values = coverage.random_values(num_periods, n, seed=result.get('seed'))
        if result.get('invert'):
            values = coverage.invert_values(values, n)
        # one_hot: {'ports': [...], 'active': 0|1} -- a group of the driven
        # inputs kept one-hot (or one-cold) every period (a mux's selects).
        oh = result.get('one_hot')
        if oh:
            values = coverage.one_hot_values(
                values, [free.index(p) for p in oh['ports']], oh.get('active', 1),
                seed=result.get('seed'))
        if comp:
            values = coverage.complement_values(
                values, [(free.index(comp.get(p, p)), p in comp) for p in driven])
        segs = coverage.port_segments(values, driven, finish_pu)

        # The same sequence goes to SPICE *and* the Verilog specs whichever
        # simulator is active, so a SPICE and a digital power measurement of
        # one Coverage run always see identical stimulus -- even with a blank
        # (non-reproducible) seed.
        sim = self._simulator_combo.currentText()
        period_ps = per_s * 1e12
        vdd_token = _vdd_token(self._params)
        new_vals  = coverage.spice_source_vals(segs, vdd_token, period_ps)
        self._source_vals.update(new_vals)
        if self._parsed_tb is not None:
            update_parsed_sources(self._parsed_tb, self._source_vals)
        else:
            wrt_yml(str(self._sources_path), self._source_vals)
        written = ['SPICE sources']

        verilog_file = self._gen_verilog_netlist_for_dut()
        if verilog_file is not None:
            module_name = verilog_file.stem
            # Swift's spec is written whenever it exists, whichever simulator is
            # selected, so a later Swift run can't use stale stimulus or PER.
            # A missing one is synced from the iVerilog spec at the Swift run.
            swift_spec = _SWIFT_SPECS_DIR / f'{module_name}.yml'
            vsims = ('iVerilog', 'Swift') if sim == 'Swift' or swift_spec.exists() else ('iVerilog',)
            for vsim in vsims:
                specs_path = _ensure_specs_file(module_name, vsim)
                coverage.write_verilog_specs(specs_path, module_name, segs, period_ps, finish_pu)
                written.append(f'{vsim} {specs_path.name}')
        self._status.result('coverage_written', n=n, periods=num_periods)

    # ── measure dropdown handlers ─────────────────────────────────────────────

    def _raw_file_guard(self) -> bool:
        """Return True if a valid raw file from the last simulation exists."""
        if self._last_raw_path is None or not self._last_raw_path.exists():
            self._status.refusal('raw_file_guard')
            return False
        return True

    def _on_cancel_meas(self):
        """Clear all supply probing, digital power selections, and measurement state."""
        for ip in list(_supply_probing.keys()) + list(_behavioral_probing.keys()):
            self._update_probe_tree_mark(ip, False)
        _supply_probing.clear()
        _behavioral_probing.clear()
        for ip in list(_digital_power_selections):
            self._update_probe_tree_mark(ip, False)
        _digital_power_selections.clear()
        self._probe_ntlst_btn.setEnabled(False)
        self._pwr_action.setEnabled(False)
        self._persist_probes()

    def _on_measure_power(self):
        """Open Power dialog and compute Iavg/Pwr/Ceq from the last simulation."""
        simulator = self._simulator_combo.currentText()
        if simulator == 'Spice':
            if not self._raw_file_guard():
                return
            dlg = PowerMeasDialog(self._top, parent=self._win, prefs=self._power_meas_prefs)
        else:
            if self._last_verilog_module is None:
                self._status.refusal('on_measure_power')
                return
            dlg = PowerMeasDialog(
                self._top, parent=self._win, prefs=self._power_meas_prefs,
                mode='digital', root_key=self._root_key,
                preselected=_digital_power_selections,
            )
        if not dlg.exec():
            return
        if dlg.cancel_meas_requested():
            self._on_cancel_meas()
            return
        inst_paths = dlg.selected_inst_paths()
        if not inst_paths:
            self._status.refusal('on_measure_power_2')
            return
        self._power_meas_prefs = dlg.save_prefs()
        wrt_yml(str(self._power_meas_prefs_path), self._power_meas_prefs)
        per_s = _per_from_params(self._params) or 1e-9
        interval_s = _spec_seconds(dlg.interval_spec(), per_s)
        if simulator == 'Spice':
            self._compute_power_from_raw(inst_paths, self._last_raw_path,
                                         start_after_spec=dlg.start_after_spec(),
                                         n_periods=interval_s / per_s,
                                         events_per_period=dlg.events_per_period(),
                                         interval_s=interval_s)
        else:
            self._compute_power_from_digital(
                inst_paths,
                self._last_verilog_module,
                self._last_verilog_simulator,
                start_after_spec=dlg.start_after_spec(),
                n_periods=interval_s / per_s,
                capac_mode=dlg.capac_mode(),
            )

    def _on_measure_delay(self):
        """Open Delay dialog and compute propagation delay from the last raw file."""
        if not self._raw_file_guard():
            return
        wave_groups = _collect_display_wave_groups(
            self._top, _load_raw_trace_names(self._last_raw_path)
        )
        wave_pairs: list[tuple[str, str]] = []
        for grp in wave_groups:
            wave_pairs.extend(grp.get('waves', []))
        if not wave_pairs:
            self._status.refusal('on_measure_delay')
            return
        dlg = DelayMeasDialog(wave_pairs, parent=self._win,
                              prefs=self._delay_meas_prefs, per_s=glbls.Per)
        if not dlg.exec():
            return
        trig_specs      = dlg.trigger_spec()
        targ_specs      = dlg.target_spec()
        delay_after     = dlg.delay_after_s()
        check_two_edges = dlg.check_two_edges()
        if not trig_specs or not targ_specs:
            self._status.refusal('on_measure_delay_2')
            return
        self._delay_meas_prefs = dlg.save_prefs()
        self._compute_delay_from_raw(trig_specs, targ_specs, self._last_raw_path,
                                     delay_after=delay_after,
                                     check_two_edges=check_two_edges)

    # ── post-simulation compute methods ──────────────────────────────────────

    def _compute_power_from_raw(self, inst_paths: list[str], raw_path: 'Path',
                                 start_after_spec: tuple[float, str] = (1.9, 'PER'),
                                 n_periods: float = 1.0,
                                 events_per_period: float | None = None,
                                 interval_s: float | None = None):
        """Integrate VCP/behavioral current signals from raw file; show results.

        interval_s: the window length in seconds (Power dialog 'Analysis Interval'
        in ps/ns/µs, or PER converted). None keeps the old rule: n_periods
        rounded to a whole number of PER.

        events_per_period: when given (e.g. for a flip-flop known to switch
        exactly once per clock period), overrides _count_events()'s heuristic
        transition-count estimate with events_per_period * (window / PER) -- the
        heuristic segments the current trace by amplitude/sign and can
        mis-count real transitions that ring or run into each other with no
        gap. None (the default) keeps the heuristic for circuits without a
        known, fixed transitions-per-period count.
        """
        try:
            import numpy as np
            from lib.raw_load import RawRead
        except ImportError as exc:
            self._status.dialog('compute_power_from_raw', exc=exc)
            return

        self._status.busy('computing_power')
        self._win.repaint()

        try:
            from lib.raw_load import open_raw
            raw  = open_raw(raw_path)   # all traces in one pass (lib/raw_load.py)
            time = np.array(raw.get_trace('time').get_wave(0))
        except Exception as exc:
            self._status.dialog('compute_power_from_raw_2', exc=exc)
            return

        vdd_key = next((k for k in self._params if k.upper() == 'VDD'), None)
        vdd = float(self._params[vdd_key]) if vdd_key else 0.8
        # Derive Per from params directly — glbls.Per can be stale if rfsh_glbls()
        # was called after the init assignment (it reloads the file default 1e-9).
        T = _per_from_params(self._params) or 1e-9

        _sa_val, _sa_unit = start_after_spec
        t_start  = _spec_seconds(start_after_spec, T)
        if interval_s is not None and interval_s > 0:
            T_window = interval_s
        else:
            T_window = max(1, round(n_periods)) * T
        t_end    = t_start + T_window
        events_override = (max(1, round(events_per_period * T_window / T))
                            if events_per_period is not None else None)

        if t_end > time[-1]:
            try:
                with open(self._proj_dir / 'power_meas_debug.log', 'a') as _lf:
                    _lf.write(
                        f'=== Power measurement {datetime.now().isoformat(timespec="seconds")} ===\n'
                        f'EARLY EXIT: simulation too short\n'
                        f'raw_file={raw_path}\n'
                        f'glbls.Per={T*1e12:.3f} ps  t_start={t_start*1e12:.3f} ps  '
                        f't_end={t_end*1e12:.3f} ps  time[-1]={time[-1]*1e12:.3f} ps\n'
                        f'inst_paths={inst_paths}  n_periods={n_periods}\n'
                    )
            except OSError:
                pass
            from PySide6.QtWidgets import QMessageBox
            self._status.refusal('compute_power_from_raw_3', t_end_ps=f'{t_end * 1000000000000.0:.0f}')
            QMessageBox.warning(
                self._win, 'Power Measurement Failed',
                f'Simulation is too short for the requested measurement window.\n\n'
                f'Need: t_end = {t_end*1e12:.0f} ps\n'
                f'Got:  tstop = {time[-1]*1e12:.0f} ps\n\n'
                f'Reduce "Start after" or "Analysis Interval", or increase tstop in the '
                f'simulation parameters.'
            )
            return

        def _integ(trace_arr, t_lo, t_hi):
            mask = (time >= t_lo) & (time <= t_hi)
            return float(np.trapezoid(trace_arr[mask], time[mask]))

        def _count_events(trace_arr, t_lo, t_hi, amp_frac=0.1, charge_frac=0.35):
            """Count real switching transitions in a current trace, for use as
            the Ceq divisor. Segments the window into contiguous same-sign
            pulses above an amplitude noise floor (amp_frac of the window's
            peak |i|), splitting at sign changes even when current never
            drops to zero between them (adjacent charge/discharge pulses can
            run into each other with no gap). A pulse only counts as a real
            transition if its |charge| is at least charge_frac of the
            largest pulse's charge in the window — this filters out small
            artifacts (short-circuit-current blips, DC leakage/bias
            baselines) that would otherwise be miscounted as transitions.
            Do NOT assume a fixed edge count (e.g. 2 per clock period): the
            testbench's actual pulse period can differ from PER (seen in
            TST_INVRTRS: VCLK period is 2*PER, one edge per PER, not two),
            and individual cells may only respond to one edge direction.
            """
            mask = (time >= t_lo) & (time <= t_hi)
            t = time[mask]
            raw_v = trace_arr[mask]
            v = np.abs(raw_v)
            if len(v) == 0 or v.max() == 0:
                return 0
            active = v > amp_frac * v.max()
            sign = np.sign(raw_v)
            segs = []
            in_seg = False
            seg_sign = 0
            start_i = 0
            for i in range(len(active)):
                if in_seg and (not active[i] or (sign[i] != 0 and sign[i] != seg_sign)):
                    if i > start_i:
                        segs.append(float(np.trapezoid(v[start_i:i], t[start_i:i])))
                    in_seg = False
                if active[i] and not in_seg:
                    start_i = i
                    in_seg = True
                    seg_sign = sign[i] if sign[i] != 0 else 1
            if in_seg:
                segs.append(float(np.trapezoid(v[start_i:], t[start_i:])))
            if not segs:
                return 0
            q_max = max(segs)
            return sum(1 for q in segs if q >= charge_frac * q_max)

        try:
            vdd_trace = np.array(raw.get_trace('v(vdd)').get_wave(0))
        except Exception:
            vdd_trace = None

        results      = []
        meas_records = []   # parallel list for Measurements.yml
        missing_sigs: list[str] = []   # signals not found in raw
        ts = datetime.now().isoformat(timespec='seconds')

        # ── Diagnostic log ────────────────────────────────────────────────────
        _log_path = self._proj_dir / 'power_meas_debug.log'
        _log_lines: list[str] = [
            f'=== Power measurement {ts} ===',
            f'raw_file:        {raw_path}',
            f'inst_paths:      {inst_paths}',
            f'glbls.Per:       {T*1e12:.3f} ps',
            f'start_after:     {_sa_val} {_sa_unit}',
            f't_start:         {t_start*1e12:.3f} ps',
            f't_end:           {t_end*1e12:.3f} ps',
            f'time[-1]:        {time[-1]*1e12:.3f} ps',
            f'n_periods:       {n_periods}',
            f'events_per_period: {events_per_period} (events_override={events_override})',
            f'supply_probing keys:    {list(_supply_probing.keys())}',
            f'behavioral_probing keys:{list(_behavioral_probing.keys())}',
            f'vdd:             {vdd}',
        ]

        for inst_path in inst_paths:

            # ── Case 1: VCP supply current probe ──────────────────────────────
            specs = _supply_probing.get(inst_path)
            _log_lines.append(f'--- inst_path: {inst_path}')
            _log_lines.append(f'    supply specs: {specs}')
            if specs:
                inst_tag = _spice_safe(inst_path.rsplit('.', 1)[-1].upper())
                full_tag = inst_path.removeprefix('xdut.').upper()
                ng_prefix = _ngspice_inst_path(inst_path.rsplit('.', 1)[0]) if '.' in inst_path else ''
                for _port, orig_net, vsrc_name in specs:
                    label   = f'{full_tag}: {_net_display(orig_net)}'
                    vsrc_lo = vsrc_name.lower()
                    raw_sig = f'i(v.{ng_prefix}.{vsrc_lo})' if ng_prefix else f'i({vsrc_lo})'
                    _log_lines.append(f'    raw_sig: {raw_sig}')
                    try:
                        trace = np.array(raw.get_trace(raw_sig).get_wave(0))
                        _log_lines.append(f'    signal found — {len(trace)} points')
                    except Exception as _exc:
                        _log_lines.append(f'    SIGNAL NOT FOUND: {_exc}')
                        print(f'[run_sim_ui] signal not found in raw: {raw_sig}')
                        missing_sigs.append(raw_sig)
                        continue
                    Q = _integ(trace, t_start, t_end)
                    if vdd_trace is not None:
                        mask = (time >= t_start) & (time <= t_end)
                        E = float(np.trapezoid(-trace[mask] * vdd_trace[mask], time[mask]))
                    else:
                        E = abs(Q) * vdd
                    iavg_a = Q / T_window
                    pwr_w  = E / T_window
                    # Ceq divides total charge by the number of real charging
                    # events actually detected in the window — a real static
                    # CMOS output only draws supply current on the charging
                    # (not discharging) transition, so this is normally 1 per
                    # full output cycle, not 1 per period; un-normalized Q
                    # over a window spanning multiple cycles would otherwise
                    # overstate Ceq in proportion to N periods.
                    # breakpoint()
                    n_events = (events_override if events_override is not None
                                else _count_events(trace, t_start, t_end))
                    ceq_f  = abs(Q) / (max(1, n_events) * vdd)
                    _log_lines.append(
                        f'    result: Q={Q:.4e} C, n_events={n_events}, '
                        f'iavg={iavg_a*1e6:.3f} µA, '
                        f'pwr={pwr_w*1e6:.3f} µW, ceq={ceq_f*1e15:.3f} fF'
                    )
                    results.append((label, iavg_a, pwr_w, ceq_f))
                    meas_records.append({
                        '_key':             f'{inst_tag} I({orig_net}) vcp',
                        'circuit':          inst_tag,
                        'supply_node':      orig_net,
                        'measurement_type': 'vcp',
                        'wiring_caps':      self._last_run_wiring(),
                        'iavg_a':           iavg_a,
                        'pwr_w':            pwr_w,
                        'ceq_f':            ceq_f,
                        'vdd_v':            vdd,
                        'timestamp':        ts,
                        'raw_file':         raw_path.name,
                    })

            # ── Case 2: behavioral (B-source) probe ───────────────────────────
            bsigs = _behavioral_probing.get(inst_path)
            _log_lines.append(f'    behavioral sigs: {bsigs}')
            if bsigs:
                sc = _inst_subckt.get(inst_path)
                if sc is None or not (sc.bsrcs and sc.vsrcs):
                    _log_lines.append(
                        f'    SKIP behavioral: sc={sc.name if sc else "none"} '
                        f'lacks bsrcs/vsrcs'
                    )
                    print(f'[run_sim_ui] unknown behavioral type for {inst_path}: '
                          f'{sc.name if sc else "none"} — skipping')
                    continue
                for label, raw_sig in bsigs:
                    _log_lines.append(f'    behavioral raw_sig: {raw_sig}')
                    try:
                        trace = np.array(raw.get_trace(raw_sig).get_wave(0))
                        _log_lines.append(f'    behavioral signal found — {len(trace)} points')
                    except Exception as _exc:
                        _log_lines.append(f'    BEHAVIORAL SIGNAL NOT FOUND: {_exc}')
                        print(f'[run_sim_ui] signal not found in raw: {raw_sig}')
                        missing_sigs.append(raw_sig)
                        continue
                    # Total unsigned charge moved in the window. Energy dissipated
                    # per switching event is C*(dV)^2/2 = |dQ|*VDD/2 regardless of
                    # direction (charge vs discharge), so summing |i(t)| pointwise
                    # (rather than signed current in fixed rise/fall half-period
                    # buckets) can never let a charge event cancel a discharge
                    # event — it just adds their magnitudes, wherever they fall.
                    q_abs_total = _integ(np.abs(trace), t_start, t_end)
                    # Ceq divides total unsigned charge by the number of real
                    # switching events actually detected in the window — do
                    # NOT assume a fixed count like "2 per period" (1 rise +
                    # 1 fall): the testbench's actual pulse period can differ
                    # from PER (e.g. TST_INVRTRS's VCLK period is 2*PER, one
                    # edge per PER not two), and individual cells may only
                    # respond to one edge direction (seen on XINV_IDL5/6).
                    n_events = (events_override if events_override is not None
                                else _count_events(trace, t_start, t_end))
                    ceq_f  = q_abs_total / (max(1, n_events) * vdd)
                    iavg_a = -q_abs_total / (2.0 * T_window)
                    pwr_w  = 0.5 * vdd * q_abs_total / T_window
                    _log_lines.append(f'    n_events={n_events}, q_abs={q_abs_total:.4e} C')
                    results.append((label, iavg_a, pwr_w, ceq_f))
                    # breakpoint()
                    meas_records.append({
                        '_key':             f'{label} behavioral',
                        'circuit':          label,
                        'measurement_type': 'behavioral',
                        'wiring_caps':      self._last_run_wiring(),
                        'iavg_a':           iavg_a,
                        'pwr_w':            pwr_w,
                        'ceq_f':            ceq_f,
                        'vdd_v':            vdd,
                        'timestamp':        ts,
                        'raw_file':         raw_path.name,
                    })

        _log_lines.append(f'total results: {len(results)}')
        for r in results:
            _log_lines.append(f'  {r[0]}: iavg={r[1]*1e6:.3f} µA, pwr={r[2]*1e6:.3f} µW')
        try:
            with open(_log_path, 'a') as _lf:
                _lf.write('\n'.join(_log_lines) + '\n')
        except OSError as _exc:
            print(f'[run_sim_ui] could not write debug log: {_exc}')

        if not results:
            from PySide6.QtWidgets import QMessageBox
            if missing_sigs:
                detail = '\n'.join(f'  {s}' for s in missing_sigs)
                msg = (
                    'Power measurement found no results.\n\n'
                    'The following signals were not found in the raw file:\n'
                    f'{detail}\n\n'
                    'This usually means the probed netlist was not used for '
                    'the last simulation. Re-enable supply probing and run again.'
                )
            else:
                msg = (
                    'Power measurement found no results.\n\n'
                    'No probe signals were active for the selected circuits.\n'
                    'Enable "Probe Power" in the hierarchy tree and '
                    're-run the simulation.'
                )
            self._status.ready()
            QMessageBox.warning(self._win, 'Power Measurement Failed', msg)
            return

        # Persist results to Measurements.yml
        meas_path = self._proj_dir / 'Measurements.yml'
        for rec in meas_records:
            key = rec['_key']
            _save_measurement(meas_path, 'power', key,
                              {k: v for k, v in rec.items() if k != '_key'})

        window = {
            't_start':  t_start,
            't_end':    t_end,
            'T_per':    T,
            'n_periods': n_periods,
            'raw_file': raw_path.name,
        }

        glbls.supply_meas_results = [list(r) for r in results]
        glbls.supply_meas_window  = window
        try:
            sv2glbls('supply_meas_results')
        except Exception as exc:
            print(f'[run_sim_ui] supply_meas_results save failed: {exc}')
        self._pwr_action.setEnabled(True)
        self._show_supply_results(results, window=window)

    def _run_regen_power_testbench(self, module_name: str) -> bool:
        """Run regen_power_testbench.py for module_name; report the result.

        It rebuilds the CircuitLib entries of the cells the testbench uses and
        CircuitLib/<module>.yml, rebuilds PowerConfig/<module>/capacitances.yml,
        keeps the result only if every capacitance is unchanged by name
        (otherwise it restores its backups and this asks), then re-runs
        iVerilog and Swift (sim_compare.py). Returns True on success.
        """
        from PySide6.QtWidgets import QMessageBox

        def _run(extra: list[str]):
            self._status.busy('regenerating_circuit_data', module=module_name)
            self._win.repaint()
            r = subprocess.run(
                [_VENV_PYTHON, str(_REGEN_POWER_TB_SCRIPT), module_name, *extra],
                capture_output=True, text=True, cwd=str(_SCRIPT_DIR),
            )
            o = (r.stdout + r.stderr).rstrip()
            if o:
                print(o)
            return r, o

        result, out = _run([])
        if result.returncode == 2:
            # Capacitances differ by name. Expected for a table computed from
            # the netlist once CircuitLib was corrected (e.g. TST_CNTRM8's LD,
            # wrongly wired before); for a SPICE-calibrated one, check first.
            msg = QMessageBox(self._win)
            msg.setWindowTitle(f'Capacitances Would Change — {module_name}')
            msg.setText(out[-3000:])
            msg.setInformativeText(
                'The old files have been restored. Apply the regeneration with these '
                'changes?')
            apply_btn = msg.addButton('Apply These Changes', QMessageBox.AcceptRole)
            cancel_btn = msg.addButton('Cancel', QMessageBox.RejectRole)
            msg.setDefaultButton(cancel_btn)
            if self._exec_with_regen_help(msg) is not apply_btn:
                self._status.ready()
                return False
            result, out = _run(['--accept-changes'])
        if result.returncode != 0:
            msg = QMessageBox(QMessageBox.Warning, f'Regeneration Not Applied — {module_name}',
                              out[-3000:] or f'exit code {result.returncode}',
                              QMessageBox.Ok, self._win)
            self._exec_with_regen_help(msg)
            self._status.ready()
            return False
        self._chngs_cache.clear()
        # the last line says whether iVerilog and Swift were re-run (sim_compare.py)
        QMessageBox.information(self._win, f'Regenerated — {module_name}', out[-3000:])
        self._status.ready()
        return True

    def _exec_with_regen_help(self, msg):
        """msg.exec() with a Help button that opens docs/Power_Estimation.md §3.7
        in the help viewer and keeps msg up (window-modal, so the help window
        scrolls). Returns the button clicked."""
        from PySide6.QtCore import Qt
        from PySide6.QtWidgets import QMessageBox
        from lib.help_viewer import MarkdownHelpWindow
        help_btn = msg.addButton('Help', QMessageBox.HelpRole)
        msg.setWindowModality(Qt.WindowModal)
        while True:
            msg.exec()
            if msg.clickedButton() is not help_btn:
                return msg.clickedButton()
            win = MarkdownHelpWindow(_SCRIPT_DIR / 'docs/Power_Estimation.md', None,
                                     title='Keeping the Capacitance Table Current — Help',
                                     section='3.7 Keeping the table current')
            win.show()
            self._regen_help_win = win      # keep it alive

    # ── SPICE wiring capacitance (lib/wiring_caps.py) ─────────────────────────
    def _spice_wiring_path(self) -> Path | None:
        proj = getattr(self, '_proj_dir', None)
        return Path(proj) / 'spice_wiring.yml' if proj else None

    def _spice_wiring_state(self) -> dict:
        p = self._spice_wiring_path()
        try:
            return (rd_yml(str(p)) or {}) if p and p.exists() else {}
        except Exception:
            return {}

    def _save_only_shown_enabled(self) -> bool:
        """iVerilog and Swift save only displayed and probed nodes, Arch Sim displayed ones, unless Save All Nodes is ticked
        (<proj>/save_prefs.yml, the same switch as SPICE; designer 2026-12-11). The former
        menu item and its verilog_save.yml are no longer read."""
        return not bool(getattr(self, '_save_prefs', {}).get('save_all_nodes', False))

    def _verilog_sc_at(self, segs: list[str]):
        """SubcktInfo reached from the Verilog top through instance names segs (exact case)."""
        sc = self._verilog_top
        for seg in segs:
            inst = next((i for i in sc.instances if i['name'] == seg), None)
            if inst is None or inst['subckt'] not in sc.children:
                return None
            sc = sc.children[inst['subckt']]
        return sc

    def _verilog_dump_plan(self, module_name: str, only_shown: bool,
                           probes: bool = True) -> tuple[list[str], int | None]:
        """(scopes/signals for makeTB --dump, bits they hold). ([], bits) means the whole
        testbench. Displayed nodes come from verilog_display_nodes.yml, probed instances from
        the digital power probes (left out with probes=False); a node inside a probed instance isn't
        listed twice."""
        top = getattr(self, '_verilog_top', None)
        if top is None:
            return [], None
        if not only_shown:
            return [], _hier_bits(top)
        root = f'TB_{module_name}.{module_name}'
        memo: dict = {}
        scopes = []
        for ip in sorted(_digital_power_selections) if probes else ():
            sc_path = self._verilog_scope_for_path(ip)
            if not sc_path:
                continue
            segs = sc_path.split('.')[2:]
            sc = self._verilog_sc_at(segs)
            if sc is not None:
                scopes.append((sc_path, sc))
        scopes = [(a, sc) for a, sc in scopes
                  if not any(a.startswith(b + '.') for b, _ in scopes)]
        sel_path = self._proj_dir / 'verilog_display_nodes.yml'
        shown = [str(n) for n in ((rd_yml(str(sel_path)) or []) if sel_path.exists() else [])]
        signals = [n for n in shown if not any(n == a or n.startswith(a + '.') for a, _ in scopes)]
        bits = sum(_hier_bits(sc, memo) for _, sc in scopes)
        for n in signals:
            segs = n.split('.')
            sc = self._verilog_sc_at(segs[2:-1]) if n.startswith(root + '.') else None
            bits += _hier_net_width(sc, segs[-1]) if sc is not None else 24
        dump = [a for a, _ in scopes] + signals
        return (dump, bits) if dump else ([], _hier_bits(top))

    def _iverilog_dump_plan(self, module_name: str, only_shown: bool) -> tuple[list[str], int | None]:
        """_verilog_dump_plan for an iVerilog run. With Count Power on, power comes from the counts, not from the
        waveform file, so probed instances are not saved in it: only the displayed nodes, or the top schematic's own
        nodes when none is displayed (designer, 2026-12-22: probing CXRG0 of TST_CMPLX_FLTR5 made the file 321 MB)."""
        if not (only_shown and self._count_power_on(module_name)):
            return self._verilog_dump_plan(module_name, only_shown)
        dump, bits = self._verilog_dump_plan(module_name, True, probes=False)
        top = getattr(self, '_verilog_top', None)
        nets = sorted(set(top.ports) | set(top.internal_nets)) if top is not None and not dump else []
        if not nets:
            return dump, bits
        return ([f'TB_{module_name}.{module_name}.{n}' for n in nets], sum(_hier_net_width(top, n) for n in nets))

    def _swift_save_list(self, module_name: str, specs_path: Path) -> Path | None:
        """SimRun's --save-list file for this run, <bench>/verilog/swift_save_list.yml: the instances and nodes an
        iVerilog run would save (the whole design with Save All Nodes ticked, or nothing displayed or probed), then
        every displayed node and the specs' SaveNds by name: those SimRun goes on saving when it reaches its limit
        (maxSavedChngs). None, every node without such a distinction, in a headless run (sim_compare.py)."""
        if os.environ.get('SIMLIB_NO_VIEWER'):
            return None
        dump, _bits = self._verilog_dump_plan(module_name, self._save_only_shown_enabled())
        sel_path = self._proj_dir / 'verilog_display_nodes.yml'
        shown = (rd_yml(str(sel_path)) or []) if sel_path.exists() else []
        specs = rd_yml(str(specs_path)) or {}
        names = [n.get('name', '') if isinstance(n, dict) else n for n in specs.get('SaveNds') or []]
        path = self._proj_dir / 'verilog' / 'swift_save_list.yml'
        path.parent.mkdir(exist_ok=True)
        wrt_yml(str(path), list(dict.fromkeys(
            str(n) for n in [*(dump or [f'TB_{module_name}.{module_name}']), *shown, *names] if n)))
        return path

    def _swift_cut_short(self, module_name: str, dump_dir, nodes: list[str]) -> tuple[int | None, list[str]]:
        """(period, the displayed nodes the last Swift run saved only up to it): SimRun reached its limit, and
        these were not displayed when it ran. The viewer draws them flat from there."""
        info = swift_tb.saved_window(module_name, dump_dir) or {}
        if not info.get('stopped') or info.get('stop_period') is None:
            return None, []
        if info.get('kept_stop_period') is not None:
            return info['kept_stop_period'], list(nodes)
        if info.get('save_only') is None:
            return info['stop_period'], list(nodes)
        bare = lambda s: re.sub(r'\[[^\]]*\]$', '', s)
        listed = {bare(n) for n in info['save_only']}
        root = f'TB_{module_name}.{module_name}'
        return info['stop_period'], [n for n in nodes if bare(n) not in listed and n.rpartition('.')[0] != root]

    def _swift_unsaved_instances(self, module_name: str, dump_dir, scopes: list[str]) -> list[str]:
        """The instances ('TB_<M>.<M>.X1.ACCM0') of which the last Swift run did not save every node
        (<M>ChngsInfo.json save_only, not_found): they would look as if they hardly switched."""
        info = swift_tb.saved_window(module_name, dump_dir) or {}
        if info.get('save_only') is None:
            return []
        kept = set(info['save_only']) - set(info.get('not_found') or [])
        return [s for s in scopes if s not in kept and not any(s.startswith(k + '.') for k in kept)]

    def _swift_unsaved(self, module_name: str, dump_dir, scopes: list[str]) -> list[str]:
        """The nodes ('TB_<M>.<M>.X1.ACM') whose changes the last Swift run did not save; the top level's
        own nodes always are."""
        info = swift_tb.saved_window(module_name, dump_dir) or {}
        if info.get('save_only') is None:
            return []
        kept = set(info['save_only']) - set(info.get('not_found') or [])
        root = f'TB_{module_name}.{module_name}'
        bare = lambda s: re.sub(r'\[[^\]]*\]$', '', s)
        kept |= {bare(k) for k in kept}
        return [s for s in scopes
                if bare(s) not in kept and not any(s.startswith(k + '.') for k in kept)
                and s.rpartition('.')[0] != root]

    def _dump_size_record(self) -> Path:
        return self._proj_dir / 'verilog' / 'dump_size.yml'

    def _shown_bits(self, module_name: str) -> int:
        """Bits of the nodes ticked in Display, or of the test bench's own signals when none is: what the viewer's
        conversion reads (vcd_to_dat_files.ensure)."""
        dump, bits = self._verilog_dump_plan(module_name, True, probes=False)
        top = getattr(self, '_verilog_top', None)
        if dump or top is None:
            return bits or 0
        return sum(_hier_net_width(top, n) for n in set(top.ports) | set(top.internal_nets))

    def _estimate_dump(self, bits: int | None, periods: float | None, shown: int | None = None) -> dict | None:
        """Waveform-file size and viewer-conversion memory of an iVerilog run:
        file = bits x periods x bytes per bit-period (this bench's last run, else 2.93),
        memory = converted part x 10.6 (both measured, see _VCD_BYTES_PER_BIT_PERIOD). The converted part is the share
        of the shown bits (_shown_bits), or the whole file when shown is None (vcd_filter not built)."""
        if not bits or not periods:
            return None
        factor, source = _VCD_BYTES_PER_BIT_PERIOD, 'TST_FILTER_3F, 2026-12-07'
        rec_path = self._dump_size_record()
        try:
            rec = rd_yml(str(rec_path)) if rec_path.exists() else None
            if rec and rec.get('bits') and rec.get('periods') and rec.get('bytes'):
                factor = rec['bytes'] / (rec['bits'] * rec['periods'])
                source = f'this bench\'s run of {rec.get("when", "?")}'
        except Exception:
            pass
        size = bits * periods * factor
        conv = size if shown is None else size * min(1.0, shown / bits)
        return dict(bits=bits, periods=periods, factor=factor, source=source, bytes=size, shown=shown,
                    ram=conv * _VCD_RAM_PER_BYTE,
                    convert_s=conv / _VCD_CONVERT_BYTES_PER_S
                    + (0.0 if shown is None else size / _VCD_FILTER_BYTES_PER_S))

    def _dump_notice(self, est: dict, only_shown: bool) -> str:
        """Above 1 GB of memory: ask. 'run', 'shown' (save only displayed & probed, then
        run) or 'cancel'."""
        from PySide6.QtWidgets import QMessageBox
        text = (
            f'The waveform file of this run is estimated at {_fmt_bytes(est["bytes"])}, and '
            f'converting it for the Waveform Viewer at about {_fmt_bytes(est["ram"])} of memory '
            f'and {est["convert_s"]:.0f} s.\n\n'
            f'Estimate: {est["bits"]:,} saved bits x {est["periods"]:g} periods x '
            f'{est["factor"]:.2f} bytes per bit per period ({est["source"]}); memory = '
            + ('file' if est['shown'] is None else f'the {est["shown"]:,} displayed bits\' part of it')
            + f' x {_VCD_RAM_PER_BYTE} (measured).\n\n'
            + ('Only the displayed nodes are being saved (Count Power is on). Fewer Display ticks, or a '
               'shorter FinishTime, makes it smaller.' if only_shown and self._count_power_on() else
               'Only displayed and probed nodes are being saved, but a probed instance saves '
               'every node inside it, and these are probed for power: '
               + (', '.join(sorted(_digital_power_selections)[:6])
                  + (' …' if len(_digital_power_selections) > 6 else '')
                  if _digital_power_selections else 'none')
               + '. Ticking Count Power (probed instances are then counted, not saved), removing '
               'probes (or Display ticks), or a shorter FinishTime, makes it '
               'smaller.' if only_shown else
               'Save All Nodes is ticked, so every node of the design is being saved. '
               'Unticking it saves only the nodes ticked in Display'
               + ('' if self._count_power_on() else ' and the probed instances') + ', '
               'which makes the file smaller.'))
        box = QMessageBox(self._win)
        box.setIcon(QMessageBox.Warning)
        box.setWindowTitle('Large waveform file')
        import textwrap        # Qt doesn't wrap a long probe list: keep the dialog on screen
        box.setText('\n\n'.join(textwrap.fill(par, 90) for par in text.split('\n\n')))
        shown_btn = None if only_shown else box.addButton('Untick Save All Nodes, Run',
                                                          QMessageBox.AcceptRole)
        run_btn = box.addButton('Run Anyway', QMessageBox.AcceptRole)
        cancel_btn = box.addButton('Cancel', QMessageBox.RejectRole)
        box.setDefaultButton(shown_btn or cancel_btn)
        box.exec()
        clicked = box.clickedButton()
        if clicked is shown_btn and shown_btn is not None:
            return 'shown'
        return 'run' if clicked is run_btn else 'cancel'

    def _run_in_worker(self, fn, key: str, est_s: float | None = None, **values):
        """fn() in a thread while the window keeps handling events (every 50 ms) and the
        status line counts down; returns fn's result or raises its exception."""
        from PySide6.QtCore import QEventLoop
        from PySide6.QtWidgets import QApplication
        res: dict = {}

        def work():
            try:
                res['v'] = fn()
            except BaseException as exc:      # re-raised below, in the UI thread
                res['e'] = exc
        t = threading.Thread(target=work, name=key, daemon=True)
        self._status.busy(key, est_s=est_s, **values)
        t.start()
        while t.is_alive():
            QApplication.processEvents(QEventLoop.AllEvents, 50)
            t.join(0.05)
            self._status.keep_alive()
        self._status.ready()
        if 'e' in res:
            raise res['e']
        return res.get('v')

    def _spice_wiring_enabled(self) -> bool:
        """Simulation -> Add Wiring Capacitance, saved per project."""
        return bool(self._spice_wiring_state().get('enabled', False))

    def _save_spice_wiring_state(self, **changes) -> None:
        p = self._spice_wiring_path()
        if p is None:
            return
        state = self._spice_wiring_state()
        state.update(changes)
        wrt_yml(str(p), state)

    def _on_toggle_spice_wiring(self, checked: bool) -> None:
        self._save_spice_wiring_state(enabled=bool(checked))

    def _last_run_wiring(self) -> bool:
        """Whether the last SPICE run (the .raw being measured) had wiring."""
        return bool(self._spice_wiring_state().get('last_run_wiring', False))

    def _report_spice_wiring(self, summary: dict) -> None:
        """Print/show what add_wiring_caps added, and warn about per-instance
        wiring_capacitances.yml values a per-subckt capacitor can't follow."""
        per = ', '.join(f'{n} {k}×{ff:g} fF' for n, (k, ff) in summary['by_subckt'].items())
        msg = (f'Wiring capacitance: {summary["n_caps"]} capacitors '
               f'({summary["flat_total_ff"]:g} fF over all instances) -- {per}')
        if summary.get('placeholder_pins'):
            msg += (f'; {len(summary["placeholder_pins"])} pins without a measured capacitance took the '
                    f'2 fF placeholder (first: {summary["placeholder_pins"][:4]})')
        print(f'[run_sim_ui] {msg}')
        self._status.dialog('report_spice_wiring', msg=msg)
        wpath = _SCRIPT_DIR / 'PowerConfig' / (self._sym_name or '') / 'wiring_capacitances.yml'
        if wpath.exists():
            vals = (rd_yml(str(wpath)) or {}).get('wiring_capacitances') or {}
            explicit = [(ci, ni, v) for ci, nodes in vals.items() for ni, v in (nodes or {}).items()
                        if float(v) != float(power_utils.DEFAULT_WIRING_CAPAC)]
            if explicit:
                print(f'[run_sim_ui] WARNING: {len(explicit)} explicit wiring values in '
                      f'{wpath.name} are per instance; the SPICE netlist uses the rule '
                      f'instead (first: {explicit[:3]})')

    def _on_regen_power_testbench(self):
        """Simulation -> Regenerate CircuitLib && Capacitances."""
        from PySide6.QtWidgets import QMessageBox
        module_name = self._last_verilog_module or self._sym_name
        if not module_name:
            self._status.refusal('on_regen_power_testbench')
            return
        if not (_SCRIPT_DIR / 'PowerConfig' / module_name / 'capacitances.yml').exists():
            QMessageBox.information(
                self._win, f'No Capacitance Table — {module_name}',
                f'PowerConfig/{module_name}/capacitances.yml does not exist yet; the first '
                'digital Power measurement builds it.')
            return
        ok = QMessageBox.question(
            self._win, f'Regenerate — {module_name}',
            f'Regenerate CircuitLib/{module_name}.yml from ver_lib/{module_name}.v and rebuild '
            f'PowerConfig/{module_name}/capacitances.yml?\n\nEvery capacitance must come out '
            'unchanged by node name, or the old files are restored. Backups go to '
            '~/leftovers-<date>/regen-power-testbench/.')
        if ok == QMessageBox.Yes:
            self._run_regen_power_testbench(module_name)

    def _check_capacitance_table_current(self, module_name: str) -> bool:
        """False (after a dialog) if capacitances.yml is out of step with
        CircuitLib and the measurement shouldn't go ahead.

        The table identifies nodes by index; regenerating the testbench's or
        a submodule's CircuitLib entry can move ports (e.g. VDD,VSS last), so
        an old table would charge some nodes another node's capacitance.
        """
        from PySide6.QtWidgets import QMessageBox
        try:
            import regen_power_testbench as rpt
            stale, checked, mods = rpt.stale_entries(module_name)
        except Exception as exc:
            print(f'[run_sim_ui] capacitance-table check skipped: {exc}')
            return True
        if not stale:
            return True
        msg = QMessageBox(self._win)
        msg.setWindowTitle(f'Capacitance Table Out of Date — {module_name}')
        msg.setText(
            f'{stale} of {checked} entries in PowerConfig/{module_name}/capacitances.yml '
            f'no longer match CircuitLib (in {", ".join(mods)}): those nodes would be '
            'charged another node\'s capacitance.')
        msg.setInformativeText(
            'Regenerate CircuitLib and rebuild the table now? You will then need to '
            're-run the simulation before measuring.')
        regen_btn = msg.addButton('Regenerate Now', QMessageBox.AcceptRole)
        _continue_btn = msg.addButton('Continue Anyway', QMessageBox.NoRole)
        cancel_btn = msg.addButton('Cancel', QMessageBox.RejectRole)
        msg.setDefaultButton(regen_btn)
        clicked = self._exec_with_regen_help(msg)
        if clicked is cancel_btn:
            return False
        if clicked is regen_btn:
            self._run_regen_power_testbench(module_name)
            return False    # measure again: the run re-simulated, this measurement's data is old
        return True

    def _ensure_capacitance_table(self, module_name: str) -> tuple[bool, bool]:
        """Auto-build PowerConfig/<module>/capacitances.yml if it's missing,
        via generate_default_input_capacitances.py + init_static_capacitance.py
        -- both are deterministic over data already on disk (ver_lib/*.v and
        CircuitLib), so there's no reason to make the user run them by hand.

        Returns (ok, used_default_input_caps). used_default_input_caps is True
        only when input_capacitances.yml itself had to be freshly created here
        with placeholder values (2 fF/pin) -- an existing (possibly
        hand-calibrated) input_capacitances.yml is never touched or
        regenerated, only capacitances.yml gets (re)built from it.
        """
        cap_path = _SCRIPT_DIR / 'PowerConfig' / module_name / 'capacitances.yml'
        if cap_path.exists():
            return True, False

        input_caps_path = _SCRIPT_DIR / 'PowerConfig' / module_name / 'input_capacitances.yml'
        used_defaults = False
        if not input_caps_path.exists():
            self._status.busy('preparing_input_caps')
            self._win.repaint()
            result = subprocess.run(
                [_VENV_PYTHON, str(_GEN_DEFAULT_INPUT_CAPS_SCRIPT), '--top', module_name],
                capture_output=True, text=True,
            )
            if result.stdout.strip():
                print(result.stdout.rstrip())
            if result.returncode != 0:
                self._status.dialog('ensure_capacitance_table', module_name=module_name)
                print(f'[run_sim_ui] generate_default_input_capacitances failed '
                      f'(exit {result.returncode}):\n{result.stderr.rstrip()}')
                return False, False
            used_defaults = True

        self._status.busy('preparing_cap_table')
        self._win.repaint()
        result = self._run_in_worker(lambda: subprocess.run(
            [_VENV_PYTHON, str(_INIT_STATIC_CAPACITANCE_SCRIPT), '--top', module_name],
            capture_output=True, text=True), 'preparing_cap_table')
        if result.stdout.strip():
            print(result.stdout.rstrip())
        if result.returncode != 0 or not cap_path.exists():
            self._status.dialog('ensure_capacitance_table_2', module_name=module_name)
            print(f'[run_sim_ui] init_static_capacitance failed '
                  f'(exit {result.returncode}):\n{result.stderr.rstrip()}')
            return False, False

        return True, used_defaults

    def _module_has_own_calibration(self, module_name: str) -> bool:
        """True if module_name has been through solve_spice_calibration.py
        itself (spice_calibration.yml exists with a non-empty solve_for) --
        the same test _check_spice_calibration uses to decide whether a
        module's own capacitances.yml reflects real SPICE values or is still
        an unsolved placeholder table. Unlike _ensure_capacitance_table's
        used_default_caps (which only answers "did I just create the file in
        this call"), this stays correct for a placeholder file that was
        generated in some earlier, unrelated call/session.
        """
        calib_path = _SCRIPT_DIR / 'PowerConfig' / module_name / 'spice_calibration.yml'
        if not calib_path.exists():
            return False
        try:
            solve_for = (rd_yml(str(calib_path)) or {}).get('solve_for') or []
        except Exception:
            return False
        return bool(solve_for)

    def _regs_known_cell_types(
        self, module_name: str, circuit_lib_dir: Path,
    ) -> tuple[set[str], set[str]]:
        """Return (candidate_types, known_types) for REGS-mode shared-library coverage.

        candidate_types: every instance type in module_name's hierarchy
        (deeper than the DUT's own top-level scope) that's a synchronous
        standard cell per diglib28_vl.v -- the register cells REGS mode
        reports on. SPICE calibration is restricted to these pre-
        characterized primitive cells (see docs/Power_Minimize.md); composite
        modules are never themselves calibrated or cached.
        known_types: the subset already present, with a STATE capacitance, in
        the shared PowerConfig/_cell_capacitances.yml library.
        """
        _read_yml = power_utils.read_yml_cached

        candidate_types: set[str] = set()
        for circ_indxs, module, _circ_data in power_utils.walk_hierarchy(
            module_name, circuit_lib_dir, _read_yml,
        ):
            if len(circ_indxs) <= 2:
                continue
            if coverage.diglib28_circuit_param(module) == 'sync':
                candidate_types.add(module)

        shared_path = _SCRIPT_DIR / 'PowerConfig' / '_cell_capacitances.yml'
        shared_data = (rd_yml(str(shared_path)) if shared_path.exists() else {}) or {}
        known_types = {
            t for t in candidate_types
            if 'STATE' in ((shared_data.get(t) or {}).get('capacitances_f') or {})
        }
        return candidate_types, known_types

    def _uncharacterized_cells(self, module_name: str, circuit_lib_dir: Path) -> list[str]:
        """Standard cells (circuit=async|sync in diglib28_vl.v) in
        module_name's hierarchy with nothing characterized in the shared
        _cell_capacitances.yml (a flip-flop: no STATE). Their pins fall back
        to the 2 fF placeholder; [] means the estimate rests on measured
        cell values only."""
        read = power_utils.read_yml_cached
        shared_path = _SCRIPT_DIR / 'PowerConfig' / '_cell_capacitances.yml'
        shared = (rd_yml(str(shared_path)) if shared_path.exists() else {}) or {}
        found: set[str] = set()
        exempt = cell_inventory.power_exempt_cells()   # tie cells, RES, ...: no power
        for ci, mod, _d in power_utils.walk_hierarchy(module_name, circuit_lib_dir, read):
            if len(ci) <= 2 or mod in found or mod in exempt:
                continue
            kind = coverage.diglib28_circuit_param(mod)
            ent = shared.get(mod) or {}
            # a sync cell: a flip-flop's STATE, or energy per pin toggle (a
            # latch, characterize_latch.py; a divider's clock pin,
            # characterize_divider.py)
            if kind == 'sync' and 'STATE' not in (ent.get('capacitances_f') or {}) \
                    and not (ent.get('output_internal_capacitances_f')
                             or ent.get('input_internal_capacitances_f')):
                found.add(mod)
            elif kind == 'async' and not (ent.get('input_capacitances_f') or ent.get('capacitances_f')
                                          or ent.get('output_internal_capacitances_f')):
                found.add(mod)
        return sorted(found)

    @staticmethod
    def _power_model_node_caps(
        map_path: Path,
        cap_lookup: dict[tuple[tuple[int, ...], int], float],
        node_name_lookup: dict[tuple[tuple[int, ...], int], str],
        cell_by_scope: dict[tuple[int, ...], str | None] | None = None,
    ) -> set[tuple[tuple[int, ...], int]]:
        """Charge power-model E_* nodes their class capacitance (fF), in place.

        Map.json lists every module type's nodes in nodeIndx order -- CircuitLib
        nodes first, then nodes found only in the VCD, which is where a power
        model's E_* regs land -- plus the circIndxs of each instance. Every
        E_* node of a module type with a matching entry in
        PowerConfig/_cell_capacitances.yml's capacitances_f gets that value at
        every instance, from that instance's cell (cell_by_scope: a variant
        such as SE2DIFFb_1X2 has its own; an ideal driver gets none). Returns
        the (circIndxs, nodeIndx) keys set.
        """
        shared_path = _SCRIPT_DIR / 'PowerConfig' / '_cell_capacitances.yml'
        if not map_path.exists() or not shared_path.exists():
            return set()
        shared = rd_yml(str(shared_path)) or {}
        try:
            map_data = json.loads(map_path.read_text())
        except Exception as exc:
            print(f'[run_sim_ui] could not read {map_path}: {exc}')
            return set()
        keys: set[tuple[tuple[int, ...], int]] = set()
        cells = cell_by_scope or {}
        for mod_type, entry in map_data.items():
            if not shared.get(mod_type):
                continue
            for ni, node in enumerate(entry.get('nodes') or []):
                name = node['name'] if isinstance(node, dict) else str(node)
                if not name.startswith('E_'):
                    continue
                for inst in entry.get('instances') or []:
                    ci = tuple(inst['circIndxs'])
                    num, _note = cell_identity.numbers_for_scope(shared, mod_type, cells.get(ci))
                    caps_f = (num or {}).get('capacitances_f') or {}
                    if name not in caps_f:
                        continue
                    k = (ci, ni)
                    cap_lookup[k] = float(caps_f[name]) * 1e15   # Farads -> fF
                    node_name_lookup[k] = name
                    keys.add(k)
        return keys

    def _swapped_power_model_cells(
        self, module_name: str | None = None, iverilog: bool = False,
    ) -> tuple[list[str], list[str]]:
        """(cells, missing): the async cells that run as transition-class power
        models, and those of them with no E_* class capacitance in
        _cell_capacitances.yml yet (characterize_cell_power.py --apply not run).

        <proj>/power_models.yml, when present, decides (`swap: []` turns the
        models off). Without it, every class-model cell -- one with E_*
        capacitances -- that occurs in module_name's hierarchy is used, so a
        design built from calibrated cells (CLA2: DG_NA_BCD, ...) needs no
        setup. iverilog: only cells that have a generated Verilog power model
        in pwr_diglib28_vl.v (a ver_lib cell such as KM_NAB_C2 has none; Swift
        synthesizes its events either way)."""
        shared_path = _SCRIPT_DIR / 'PowerConfig' / '_cell_capacitances.yml'
        shared = (rd_yml(str(shared_path)) if shared_path.exists() else {}) or {}
        has_classes = lambda c: any(str(k).startswith('E_')
                                    for k in ((shared.get(c) or {}).get('capacitances_f') or {}))
        pm_path = self._proj_dir / 'power_models.yml'
        if pm_path.exists():
            cells = [str(m) for m in ((rd_yml(str(pm_path)) or {}).get('swap') or [])]
        else:
            cells = self._class_cells_in_design(module_name, has_classes)
        if iverilog and cells:
            import gen_pwr_model
            lib = gen_pwr_model.PWR_LIB.read_text() if gen_pwr_model.PWR_LIB.exists() else ''
            cells = [c for c in cells if f'`ifdef PWR_{c}\n' in lib]
        return cells, [c for c in cells if not has_classes(c)]

    def _class_cells_in_design(self, module_name: str | None, has_classes) -> list[str]:
        """Class-model cells (has_classes) instantiated anywhere below
        module_name, per CircuitLib; [] if it can't be walked."""
        module_name = module_name or self._sym_name
        circuit_lib_dir = Path(_swift_paths()['dump_dir']).parent / 'CircuitLib'
        read = power_utils.read_yml_cached
        try:
            mods = {m for _ci, m, _d in power_utils.walk_hierarchy(module_name, circuit_lib_dir, read)}
        except (FileNotFoundError, OSError, ValueError):
            return []
        return sorted(m for m in mods if m != module_name and has_classes(m))

    @staticmethod
    def _apply_power_class_tb_nodes(
        module_name: str,
        cap_lookup: dict[tuple[tuple[int, ...], int], float],
        node_name_lookup: dict[tuple[tuple[int, ...], int], str],
    ) -> None:
        """Set module_name's own top-level nets (circIndxs of length 2) from
        PowerConfig/<module>/power_classes.yml, in place: outputs.<OUT>.load_f
        for each output net, 0 for each zero_nodes net. No-op without a spec."""
        spec_path = _SCRIPT_DIR / 'PowerConfig' / module_name / 'power_classes.yml'
        if not spec_path.exists():
            return
        spec = rd_yml(str(spec_path)) or {}
        caps_ff = {str(o).upper(): float(od.get('load_f', 0.0)) * 1e15
                   for o, od in (spec.get('outputs') or {}).items()}
        # Input nets: exactly the cell's characterized pin capacitance -- the
        # testbench's behavioral drivers add no wiring of their own.
        shared_path = _SCRIPT_DIR / 'PowerConfig' / '_cell_capacitances.yml'
        shared = (rd_yml(str(shared_path)) if shared_path.exists() else {}) or {}
        pins_f = ((shared.get(spec.get('cell')) or {}).get('input_capacitances_f')) or {}
        caps_ff.update({str(p).upper(): float(c) * 1e15 for p, c in pins_f.items()
                        if p in (spec.get('input_drive_traces') or {})})
        # Plain-gate model (characterize_cell_power.py --toggle): the output
        # net also carries the cell's internal energy per toggle.
        if spec.get('model') == 'toggle':
            internal = ((shared.get(spec.get('cell')) or {})
                        .get('output_internal_capacitances_f')) or {}
            for o, c in internal.items():
                if str(o).upper() in caps_ff:
                    caps_ff[str(o).upper()] += float(c) * 1e15
            in_internal = ((shared.get(spec.get('cell')) or {})
                           .get('input_internal_capacitances_f')) or {}
            for p_, c in in_internal.items():
                if str(p_).upper() in caps_ff:
                    caps_ff[str(p_).upper()] += float(c) * 1e15
        caps_ff.update({str(n).upper(): 0.0 for n in (spec.get('zero_nodes') or [])})
        for k, name in node_name_lookup.items():
            if len(k[0]) == 2 and name.upper() in caps_ff:
                cap_lookup[k] = caps_ff[name.upper()]

    def _check_spice_calibration(
        self, module_name: str, chngs: list[dict], time_scale: float,
        start_after_spec: tuple[float, str], n_periods: float,
        capac_mode: str = 'ALL',
    ) -> bool:
        """Check PowerConfig/<module>/spice_calibration.yml and prompt as needed.

        - Missing: auto-generate a scaffold (solve_spice_calibration.py
          --write-template) and tell the user where to fill it in.
        - Present but known_capacitances_f/solve_for not set up yet: remind
          the user every time, same message -- this one-time setup step is
          still manual (see docs/Verilog_Power_Estimate.md), no action possible.
        - Present, solve_for set up, but missing an Active or Quiet window:
          open CalibrationWindowDialog so the user fills in one window
          without hand-editing YAML (transitions auto-derived from `chngs`,
          CLK from n_periods; only the measured power is typed in).
        - Present, both windows recorded, and newer than capacitances.yml:
          offer to run the solver now (mirrors the "Netlist May Be Stale"
          3-button dialog).
        - Otherwise (up to date): silent, no dialog.

        REGS mode is exempt from all of the above whenever every register
        cell type instantiated by module_name is already present in the
        shared PowerConfig/_cell_capacitances.yml library (populated by
        other modules' own calibrations) -- REGS power for a module built
        entirely from already-known cell types works immediately, no
        per-module calibration needed. ALL mode is unaffected -- it always
        needs this module's own top-level pins characterized.

        Returns False only when the user cancels the "unapplied changes"
        prompt, or the solver fails when invoked from it -- callers should
        abort the measurement in that case, same as _ensure_capacitance_table.
        """
        from PySide6.QtWidgets import QMessageBox

        # A headless run (SIMLIB_NO_VIEWER: sim_compare.py, run_record.py)
        # can't answer the prompts below -- the Calibration Window dialog
        # blocked sim_compare.py on TST_TDR_6X2 -- so it estimates with the
        # values already stored.
        if os.environ.get('SIMLIB_NO_VIEWER'):
            print(f'[run_sim_ui] {module_name}: SPICE calibration not checked (headless run)')
            return True

        pdir = _SCRIPT_DIR / 'PowerConfig' / module_name
        calib_path = pdir / 'spice_calibration.yml'
        cap_path = pdir / 'capacitances.yml'

        # Flip-flops are calibrated per cell (docs/Library_Characterization.md, S6),
        # never per design: a design whose flip-flop types are all in the
        # shared _cell_capacitances.yml needs no calibration of its own, in
        # ALL or REGS mode. A testbench with a calibration of its own (one
        # being characterized) keeps the flow below.
        swift = _swift_paths()
        circuit_lib_dir = Path(swift['dump_dir']).parent / 'CircuitLib'
        candidate_types, known_types = self._regs_known_cell_types(module_name, circuit_lib_dir)
        if candidate_types <= known_types and not self._module_has_own_calibration(module_name):
            if candidate_types:
                self._status.ready()
            return True
        if not self._module_has_own_calibration(module_name):
            missing = sorted(candidate_types - known_types)
            QMessageBox.information(
                self._win, f'Flip-flops not characterized — {module_name}',
                'These flip-flops have no calibration in PowerConfig/_cell_capacitances.yml:'
                f'\n\n  {", ".join(missing)}\n\nCharacterize them per cell, gated '
                'twin first (docs/Library_Characterization.md, stage S6):\n\n'
                '  vy characterize_ff.py --pair <cell>\n  vy characterize_library.py\n\n'
                'Until then their energy uses placeholder values.')
            return True

        if not calib_path.exists():
            self._status.busy('preparing_calibration')
            self._win.repaint()
            result = subprocess.run(
                [_VENV_PYTHON, str(_SOLVE_SPICE_CALIBRATION_SCRIPT),
                 '--top', module_name, '--write-template'],
                capture_output=True, text=True,
            )
            if result.stdout.strip():
                print(result.stdout.rstrip())
            if result.returncode != 0:
                print(f'[run_sim_ui] solve_spice_calibration --write-template failed '
                      f'(exit {result.returncode}):\n{result.stderr.rstrip()}')
                return True  # non-fatal — proceed with whatever capacitances exist
            QMessageBox.information(
                self._win, f'Calibration template created — {module_name}',
                f'A SPICE calibration template was created at:\n\n{calib_path}\n\n'
                'Fill in known_capacitances_f and solve_for by hand (see '
                'docs/Verilog_Power_Estimate.md) -- this is a one-time setup step. '
                'After that, measure again: a dialog will walk you through '
                'recording each Active/Quiet window (Start, # of Periods, '
                'measured power) without any further hand-editing of this file.',
            )
            return True

        try:
            calib_data = rd_yml(str(calib_path)) or {}
        except Exception as exc:
            print(f'[run_sim_ui] could not read {calib_path}: {exc}')
            return True

        windows = calib_data.get('windows') or []
        solve_for = calib_data.get('solve_for') or []
        known_names = set((calib_data.get('known_capacitances_f') or {}).keys())
        node_names = known_names | set(solve_for)

        if not solve_for:
            QMessageBox.information(
                self._win, f'Calibration not yet set up — {module_name}',
                f'{calib_path}\n\nstill needs known_capacitances_f and solve_for '
                'filled in by hand (see docs/Verilog_Power_Estimate.md) -- this is a '
                'one-time setup step. Once solve_for is non-empty, measuring '
                'again will open a dialog to record each Active/Quiet window '
                'automatically -- no further hand-editing of windows needed.',
            )
            return True

        existing_windows = {w['name']: w for w in windows if isinstance(w, dict) and 'name' in w}
        if {'active', 'quiet'} - set(existing_windows):
            cap_data = rd_yml(str(cap_path)) or {}
            raw_caps = cap_data.get('capacitances', {})
            node_name_lookup: dict[tuple[tuple[int, ...], int], str] = {}
            for key, circ_entry in raw_caps.items():
                try:
                    ci = tuple(int(x) for x in key.strip('()').split(',') if x != '')
                except Exception:
                    continue
                for ni_str, entry in circ_entry.items():
                    try:
                        node_name_lookup[(ci, int(ni_str))] = str(entry.get('node_name', ''))
                    except Exception:
                        continue

            # Loop so that saving one window (e.g. Active) immediately re-opens
            # the dialog for whatever's still missing (e.g. Quiet), instead of
            # requiring the user to re-trigger Measure > Power / Activity Rprt
            # from scratch for each window.
            while {'active', 'quiet'} - set(existing_windows):
                dlg = CalibrationWindowDialog(
                    module_name, calib_path, node_names, chngs, node_name_lookup,
                    time_scale, existing_windows=existing_windows,
                    default_start=start_after_spec,
                    default_n_periods=n_periods, parent=self._win,
                )
                dlg.exec()
                if dlg.status_message:
                    self._status.result('check_spice_calibration', text=dlg.status_message)
                if not dlg.saved:
                    break  # Cancel/close -- stop instead of looping forever
                existing_windows = dict(existing_windows)
                existing_windows[dlg.saved_window['name']] = dlg.saved_window
            return True

        calib_mtime = calib_path.stat().st_mtime
        cap_mtime = cap_path.stat().st_mtime if cap_path.exists() else -1.0
        if calib_mtime <= cap_mtime:
            return True  # up to date

        msg = QMessageBox(self._win)
        msg.setWindowTitle('Calibration Has Unapplied Changes')
        msg.setText(
            f'{calib_path}\n\nhas changed since capacitances.yml was last '
            f'generated, and solves for: {", ".join(solve_for)}.'
        )
        msg.setInformativeText('Run the calibration solver now to apply it?')
        run_btn = msg.addButton('Run Solver Now', QMessageBox.AcceptRole)
        _continue_btn = msg.addButton('Continue Without Calibrating', QMessageBox.NoRole)
        cancel_btn = msg.addButton('Cancel', QMessageBox.RejectRole)
        msg.setDefaultButton(cancel_btn)
        msg.exec()
        clicked = msg.clickedButton()
        if clicked is cancel_btn:
            return False
        if clicked is run_btn:
            self._status.busy('calibrating_power')
            self._win.repaint()
            result = subprocess.run(
                [_VENV_PYTHON, str(_SOLVE_SPICE_CALIBRATION_SCRIPT),
                 '--top', module_name, '--apply'],
                capture_output=True, text=True,
            )
            if result.stdout.strip():
                print(result.stdout.rstrip())
            if result.returncode != 0:
                QMessageBox.critical(
                    self._win, f'Calibration Solver Failed — {module_name}',
                    result.stderr.rstrip() or f'exit code {result.returncode}',
                )
                return False
        return True

    def _load_digital_chngs(
        self, module_name: str, simulator: str, compact: bool = False,
    ) -> tuple[list[dict], float, str, Path] | None:
        """Ensure module_name's VCD/Chngs.json pipeline is up to date and return
        (chngs, per_ps, dump_dir, chngs_path). Shared by
        _compute_digital_power_core and _on_activity_report so both work from
        one identical, freshly-converted event list instead of re-running the
        (slow) iVerilog VCD conversion once per caller.

        Chngs/Map are JSON, not YAML -- Chngs can run into the tens of
        thousands of events, and YAML (both ruyaml's round-trip writer and
        PyYAML's pure-Python reader) took ~20s combined for a single
        round-trip at that size versus ~0.2s for JSON (see the plan file for
        the measurements). A human-readable YAML copy can still be produced
        on demand via the Simulation menu's "Write Yaml" action
        (_on_write_chngs_yaml) without paying that cost on every
        simulation/measurement.

        Two further performance shortcuts, both keyed off file mtimes (a
        VCD-driven PER change always produces a new VCD via re-simulation,
        so mtime alone is a safe staleness signal):
        - Skips vcd2swift.convert() entirely when Map.json/Chngs.json are
          already at least as new as the VCD (avoids re-running the
          conversion on every repeat measurement of the same simulation).
        - Caches the parsed chngs list in self._chngs_cache, keyed by
          (module_name, simulator, chngs_path) + that file's mtime, so a
          second call in the same session for the same unchanged file skips
          the re-read entirely.

        Returns None after showing a status message on any failure -- same
        early-exit convention as _compute_digital_power_core.
        """
        swift = _swift_paths()
        dump_dir = swift['dump_dir']

        # Clock period in picoseconds, used for iVerilog VCD conversion and for
        # normalising Swift-native Chngs.json times (which are in raw ps) to PER units.
        specs_path = self._last_verilog_specs_path or _ensure_specs_file(
            module_name, simulator)
        specs_dict = rd_yml(str(specs_path)) or {}
        per_ps = 1000.0
        constants = specs_dict.get('Constants')
        if isinstance(constants, dict):
            per_ps = float(constants.get('PER', per_ps))
        else:
            for item in constants or []:
                if (isinstance(item, (list, tuple)) and len(item) == 2
                        and str(item[0]) == 'PER'):
                    per_ps = float(item[1])
                    break

        changed = self._period_changed_at.get(module_name)
        if changed is not None:         # results of the old period, divided by the new one, would be wrong
            made = ([_VERILOG_SIM_DIR / f'{module_name.lower()}_tb.vcd',
                     count_chngs.counts_dir(dump_dir, module_name) / 'header.json'] if simulator == 'iVerilog'
                    else [swift_tb.swift_paths(module_name, dump_dir)[1]])
            made = [p.stat().st_mtime for p in made if p.exists()]
            if made and max(made) < changed:
                self._status.dialog('period_changed', module_name=module_name)
                return None

        if simulator == 'iVerilog':
            vcd_path = _VERILOG_SIM_DIR / f'{module_name.lower()}_tb.vcd'
            # Counted during the run (makeTB.py --count-power; lib/count_chngs.py): used for power when newer than
            # the VCD, which then holds only the displayed nodes.
            cdir = count_chngs.counts_dir(dump_dir, module_name)
            hdr = cdir / 'header.json'
            counted = hdr.exists() and (not vcd_path.exists() or hdr.stat().st_mtime >= vcd_path.stat().st_mtime)
            if counted and not compact:
                msg = (f'{module_name}: the last run counted power during the run (Count Power); its VCD holds only '
                       'the displayed nodes, so this report covers only those. Run with Count Power off '
                       'for every node (docs/Power_Estimation.md 2.6).')
                print(f'[run_sim_ui] {msg}')
                self._status.showMessage(msg)
            if compact and counted:
                occ = cdir / 'occ.json'
                try:
                    if not occ.exists() or occ.stat().st_mtime < hdr.stat().st_mtime:
                        _import_vcd2swift().index_counts(str(cdir), module_name, f'TB_{module_name}', dump_dir)
                    ckey = (module_name, simulator, str(cdir))
                    cached = self._chngs_cache.get(ckey)
                    if cached is not None and cached[0] == occ.stat().st_mtime:
                        return cached[1]
                    result = (CountChngs(cdir), per_ps, dump_dir, hdr)
                except MemoryError:
                    raise                               # the memory limit: _install_memory_cap's dialog
                except Exception as exc:
                    print(f'[run_sim_ui] counts {cdir} unreadable ({exc}); using the VCD')
                    traceback.print_exc()
                else:
                    self._chngs_cache[ckey] = (occ.stat().st_mtime, result)
                    return result
            if not vcd_path.exists():
                self._status.refusal('load_digital_chngs', vcd_path_name=vcd_path.name)
                return None

            chngs_name = f'TB_{module_name}Chngs.json'
            chngs_path = Path(dump_dir) / chngs_name
            map_path = Path(dump_dir) / f'TB_{module_name}Map.json'
            vcd_mtime = vcd_path.stat().st_mtime
            up_to_date = (
                chngs_path.exists() and map_path.exists()
                and chngs_path.stat().st_mtime >= vcd_mtime
                and map_path.stat().st_mtime >= vcd_mtime
            )
            if not up_to_date:
                try:
                    vcd2swift = _import_vcd2swift()
                    t0, c0 = time.perf_counter(), time.process_time()
                    vcd2swift.convert(
                        str(vcd_path), module_name, f'TB_{module_name}',
                        dump_dir, per_ps, specs_lib=swift['iverilog_specs'],
                    )
                    _report_sim_wall_time('iVerilog-VCD-convert', module_name,
                                          time.perf_counter() - t0,
                                          cpu=time.process_time() - c0)
                except MemoryError:
                    raise                               # the memory limit: _install_memory_cap's dialog
                except Exception as exc:
                    self._status.dialog('load_digital_chngs_2', exc=exc)
                    print(f'[run_sim_ui] vcd2swift error: {exc}')
                    traceback.print_exc()
                    return None
        else:
            # Swift's own <M>Map/Chngs.json have the DUT at [0], times in ps,
            # no id_code and no t=0 snapshot; swift_tb rewrites them in
            # vcd2swift's TB layout (SW_TB_<M>*) so every consumer below sees
            # the same thing as for iVerilog, and pwr_events adds the E_*
            # transition-class events of the power_models.yml cells, which
            # Swift can't swap in. See docs/SwiftPowerSim.md.
            sw_map_path, sw_chngs_path = swift_tb.swift_paths(module_name, dump_dir)
            map_path, chngs_path = swift_tb.tb_paths(module_name, dump_dir)
            chngs_name = chngs_path.name
            if not (sw_map_path.exists() and sw_chngs_path.exists()):
                self._status.refusal('load_digital_chngs_3', sw_chngs_path_name=sw_chngs_path.name)
                return None
            deps = [sw_map_path, sw_chngs_path, self._proj_dir / 'power_models.yml',
                    *(_SCRIPT_DIR / 'PowerConfig').glob('*/power_classes.yml')]
            newest = max(p.stat().st_mtime for p in deps if p.exists())
            up_to_date = (
                chngs_path.exists() and map_path.exists()
                and chngs_path.stat().st_mtime >= newest
                and map_path.stat().st_mtime >= newest
            )
            if not up_to_date:
                try:
                    vcd2swift = _import_vcd2swift()
                    map_data, chngs = swift_tb.adapt_swift(
                        module_name, dump_dir, per_ps, vcd2swift.build_map,
                        Path(dump_dir).parent / 'CircuitLib',
                        lambda p: rd_yml(str(p)) if Path(p).exists() else None)
                    pm_cells, _pm_missing = self._swapped_power_model_cells(module_name)
                    if pm_cells:
                        specs = pwr_classes.load_cell_specs(_SCRIPT_DIR / 'PowerConfig', rd_yml)
                        # Sample up to the run's end, not its last change, as
                        # the Verilog power model does.
                        finish = specs_dict.get('FinishTime')
                        t_end = (_waveform_expr_to_ps(finish, {'PER': per_ps}) / per_ps
                                 if finish is not None and per_ps > 0.0 else None)
                        report = pwr_events.add_power_events(
                            map_data, chngs, pm_cells, specs, t_end=t_end)
                        for cell, rep in report.items():
                            print(f'[run_sim_ui] Swift power model {cell}: {rep}')
                            if rep.get('status') != 'ok':
                                pass
                    swift_tb.write_tb(module_name, dump_dir, map_data, chngs)
                except MemoryError:
                    raise                               # the memory limit: _install_memory_cap's dialog
                except Exception as exc:
                    self._status.dialog('load_digital_chngs_4', exc=exc)
                    print(f'[run_sim_ui] swift_tb error: {exc}')
                    return None

        if not chngs_path.exists():
            self._status.refusal('load_digital_chngs_5', chngs_name=chngs_name)
            return None

        chngs_mtime = chngs_path.stat().st_mtime
        # The compact form (TB_<M>Chngs.npz, lib/compact_chngs.py), for callers that only compute
        # power (compact=True): loaded in seconds instead of json.load of the whole Chngs.json.
        npz_path = chngs_path.with_suffix('.npz')
        if (compact and npz_path.exists() and npz_path.stat().st_mtime >= chngs_mtime):
            ckey = (module_name, simulator, str(npz_path))
            cached = self._chngs_cache.get(ckey)
            if cached is not None and cached[0] == npz_path.stat().st_mtime:
                return cached[1]
            try:
                result = (CompactChngs(npz_path), per_ps, dump_dir, chngs_path)
            except MemoryError:
                raise                               # the memory limit: _install_memory_cap's dialog
            except Exception as exc:
                print(f'[run_sim_ui] {npz_path.name} unreadable ({exc}); reading {chngs_name}')
            else:
                self._chngs_cache[ckey] = (npz_path.stat().st_mtime, result)
                return result
        cache_key = (module_name, simulator, str(chngs_path))
        cached = self._chngs_cache.get(cache_key)
        if cached is not None and cached[0] == chngs_mtime:
            return cached[1]

        try:
            with open(chngs_path) as f:
                chngs = json.load(f)
        except MemoryError:
            raise                               # the memory limit: _install_memory_cap's dialog
        except Exception as exc:
            self._status.dialog('load_digital_chngs_6', chngs_name=chngs_name, exc=exc)
            return None
        if not isinstance(chngs, list):
            self._status.refusal('load_digital_chngs_7', chngs_name=chngs_name)
            return None

        result = (chngs, per_ps, dump_dir, chngs_path)
        self._chngs_cache[cache_key] = (chngs_mtime, result)
        return result

    def _compute_digital_power_core(
        self,
        inst_paths: list[str],
        module_name: str,
        simulator: str,
        start_after_spec: tuple[float, str] = (1.9, 'PER'),
        n_periods: float = 1.0,
        capac_mode: str = 'ALL',
        preloaded_chngs: tuple[list[dict], float, str, Path] | None = None,
        all_scopes: bool = False,
    ) -> tuple[list[tuple[str, str, float, float, float]], dict, int] | None:
        """Estimate average power from a digital simulation using static capacitances.

        Energy per transition is 0.5 * total_capac(node) * VDD^2.  Events are
        filtered to the requested start time / N-period window, then energy is
        summed over each selected circuit and all of its descendants.

        capac_mode:
          'ALL'  -- every node contributes (accurate absolute power; default).
          'REGS' -- only CLK/CP/CN/CLKB/STATE nodes contribute. A deliberately partial,
                    relative-only estimate for ranking flip-flops as clock-gating
                    candidates -- never compare REGS numbers to Spice or to ALL.

        Pure computation, no UI side effects beyond the status-bar/dialog calls
        already needed along early-exit paths (each of which is self-explanatory
        to the user on its own). Returns ``(results, window, skipped_events)``
        where ``results`` is ``[(inst_path, label, iavg_a, pwr_w, ceq_f), ...]``
        for every inst_path with nonzero switching energy in the window --
        callers decide how to handle an empty list. Returns ``None`` only on an
        unrecoverable early exit (a status message/dialog has already been shown).

        all_scopes=True (ALL mode only; inst_paths is ignored) measures every
        instance in the hierarchy at once, each exactly as if selected on its
        own, and also returns the zero-power ones -- the Power Hierarchy
        report (_on_power_hierarchy_report). It uses a one-pass attribution
        (each edge's shallowest occurrence under every ancestor prefix),
        since the per-circuit loop below is O(instances x events).
        """
        from PySide6.QtWidgets import QMessageBox

        if all_scopes:
            capac_mode = 'ALL'
        self._status.busy('computing_digital_power')
        self._win.repaint()

        vdd_key = next((k for k in self._params if k.upper() == 'VDD'), None)
        vdd = float(self._params[vdd_key]) if vdd_key else 0.8

        if preloaded_chngs is not None:
            chngs, per_ps, dump_dir, chngs_path = preloaded_chngs
        else:
            loaded = self._load_digital_chngs(module_name, simulator, compact=True)
            if loaded is None:
                return None
            chngs, per_ps, dump_dir, chngs_path = loaded
        # The clock period of the digital run itself: the specs' PER (Constants), which
        # _load_digital_chngs used to put the events in PER units. The UI's PER (params.yml,
        # e.g. 1/FCLK for SPICE) can differ: TST_LDI_RSNTR3 has FCLK = 10e9 (100 ps) in params.yml
        # but PER = 2500 ps in its specs, which made every Pwr and I-Avg 25x too high
        # (designer 2026-12-01). The params' PER is used only when the specs give none.
        T = (float(per_ps) * 1e-12 if per_ps else None) or _per_from_params(self._params) or 1e-9

        if simulator == 'Swift':            # an instance that was not saved would read as no power
            scopes = [f'TB_{module_name}.{module_name}'] if all_scopes else [
                s for s in (self._verilog_scope_for_path(ip) for ip in inst_paths) if s]
            unsaved = self._swift_unsaved_instances(module_name, dump_dir, scopes)
            if unsaved:
                self._status.dialog('power_not_saved', scopes=', '.join(unsaved))
                return None

        _pwr_unit_factors = {'ps': 1e-12, 'ns': 1e-9, 'µs': 1e-6}
        _sa_val, _sa_unit = start_after_spec
        if _sa_unit == 'PER':
            t_start_per = float(_sa_val)
            t_start_s   = t_start_per * T
        else:
            factor = _pwr_unit_factors.get(_sa_unit, 1e-12)
            t_start_s   = float(_sa_val) * factor
            t_start_per = t_start_s / T if T else 0.0
        n_periods = max(0.1, float(n_periods))
        # SimRun's saving limit (TwosCmplt Config.yaml maxSavedChngs, designer 2026-12-06): its saved changes end
        # at stop_period, so a window past it would count the unsaved changes as no switching. Use only the saved
        # periods, and say so.
        saving_stopped = None
        if simulator == 'Swift':
            info = swift_tb.saved_window(module_name, dump_dir)
            if info and info.get('stopped') and info.get('stop_period') is not None:
                stop = float(info['stop_period'])
                if t_start_per + n_periods > stop:
                    saving_stopped = info
                    n_periods = max(0.1, stop - t_start_per)
                    msg = (f'Swift saving stopped at period {stop:g} ({info["saved"]} of {info["recorded"]} changes '
                           f'saved, limit {info["limit"]}): power over periods {t_start_per:g} .. {stop:g} only')
                    print(f'[run_sim_ui] {msg}')
                    self._status.showMessage(msg)
        t_end_per = t_start_per + n_periods
        count_frames, window_note = None, ''
        if isinstance(chngs, CountChngs):    # counted during the run: whole frames only (lib/count_chngs.py)
            k0, k1, s0, s1 = chngs.snap(t_start_per, t_end_per)
            if abs(s0 - t_start_per) > 1e-6 or abs(s1 - t_end_per) > 1e-6:      # shown with the results
                window_note = self._status.text(
                    'counted_window', s0=f'{s0:g}', s1=f'{s1:g}', a0=f'{t_start_per:g}', a1=f'{t_end_per:g}',
                    frame=f'{chngs.frame_per:g}', start=f'{chngs.start:g}')
                print(f'[run_sim_ui] {window_note}')
            count_frames = (k0, k1)
            t_start_per, t_end_per, n_periods = s0, s1, s1 - s0
            t_start_s = t_start_per * T
        t_end_s   = t_start_s + n_periods * T
        window_s  = t_end_s - t_start_s

        window = {
            't_start':    t_start_s,
            't_end':      t_end_s,
            'T_per':      T,
            'n_periods':  n_periods,
            'saving_stopped': saving_stopped,
            'note':       window_note,
            'raw_file':   chngs_path.name,
            'capac_mode': capac_mode.upper(),
        }

        # ── Load the static capacitance table (auto-built if missing) ──────────
        cap_path = _SCRIPT_DIR / 'PowerConfig' / module_name / 'capacitances.yml'
        cap_ok, used_default_caps = self._ensure_capacitance_table(module_name)
        if not cap_ok:
            return None
        if not self._check_capacitance_table_current(module_name):
            return None
        # Both simulators' change lists are in PER units (Swift's via swift_tb).
        time_scale = 1.0
        # Cells swapped for their power models (power_models.yml) carry their
        # own SPICE calibration (characterize_cell_power.py --apply), so the
        # flip-flop solve_for/windows calibration below doesn't apply.
        pm_cells, pm_missing = self._swapped_power_model_cells(module_name)
        if pm_missing:
            self._status.dialog('compute_digital_power_core', cells=', '.join(pm_missing))
        # The power models replace the flip-flop calibration only in a design
        # with no sync cells (CLA2, a TST_<cell>): a mixed design (TST_CNTRM8,
        # whose S2D2 holds class-model buffers) still needs its own checks.
        if pm_cells and not pm_missing:
            sync_types, _known = self._regs_known_cell_types(
                module_name, Path(dump_dir).parent / 'CircuitLib')
            if sync_types:
                pm_cells = []
        if pm_cells and not pm_missing:
            self._status.ready()
        elif not self._check_spice_calibration(
            module_name, chngs, time_scale, start_after_spec, n_periods,
            capac_mode=capac_mode,
        ):
            return None
        module_has_own_calibration = self._module_has_own_calibration(module_name)
        uncharacterized = ([] if module_has_own_calibration else
                           self._uncharacterized_cells(module_name, Path(dump_dir).parent / 'CircuitLib'))
        if uncharacterized:
            QMessageBox.warning(
                self._win, f'Using placeholder capacitances — {module_name}',
                'These cells have no characterized values in '
                'PowerConfig/_cell_capacitances.yml, so their pins use the 2 fF '
                f'placeholder:\n\n  {", ".join(uncharacterized)}\n\n'
                'Treat the estimate as rough until they are characterized '
                '(vy characterize_library.py).',
            )
        # Lookups from capacitances.yml, kept in memory while the file is unchanged
        # (power_utils.capacitance_tables); copies, since the code below edits them.
        cap_lookup, node_name_lookup, regs_cap_override, bus_nodes = \
            power_utils.capacitance_tables(cap_path)
        bit_caps = power_utils.bit_capac_table(cap_path)   # bus nodes: fF per bit, lsb first

        circuit_lib_dir = Path(dump_dir).parent / 'CircuitLib'

        _read_yml_for_types = power_utils.read_yml_cached

        # circIndxs -> instantiated module type, for every scope in module_name's
        # hierarchy. Needed both by the shared-cell-capacitance fallback below and
        # by REGS-mode's cell-ownership filtering further down.
        type_by_scope: dict[tuple[int, ...], str] = {
            ci: mod for ci, mod, _data in
            power_utils.walk_hierarchy(module_name, circuit_lib_dir, _read_yml_for_types)
        }
        # circIndxs -> cell (the xschem symbol, from the parent's schematic): an
        # SE2DIFFb_1X2 and an SE2DIFF_1X2 share DG_SE2DIFF_1X2 above, but each
        # takes its own cell's numbers (lib/cell_identity.py). cell_notes says
        # which instances use another cell's numbers, or aren't counted.
        cell_by_scope = cell_identity.cell_by_scope(
            module_name, circuit_lib_dir, _read_yml_for_types)
        cell_notes: set[str] = set()

        def _cell_numbers(shared: dict, ci: tuple[int, ...]) -> dict | None:
            entry, note = cell_identity.numbers_for_scope(
                shared, type_by_scope.get(ci), cell_by_scope.get(ci))
            if note:
                cell_notes.add(note)
            return entry
        # Only flip-flops of an allowed gated/ungated pair may be analyzed
        # (docs/Flip_Flops.md, PowerConfig/flip_flops.yml).
        from lib import flip_flops as _ff
        ff_bad = _ff.violations(type_by_scope)
        if ff_bad:
            inst_names = power_utils.build_inst_paths(
                module_name, circuit_lib_dir, _read_yml_for_types)
            detail = '\n'.join(
                f'  {cell} ({len(cis)}): '
                + ', '.join(inst_names.get(ci, str(ci)).split('.', 2)[-1] for ci in cis[:8])
                + (' …' if len(cis) > 8 else '')
                for cell, cis in sorted(ff_bad.items()))
            QMessageBox.critical(
                self._win, f'Flip-flops not allowed — {module_name}',
                'Designs analyzed for power may use only the flip-flops of an allowed '
                'gated/ungated pair (docs/Flip_Flops.md). This design also uses:\n\n'
                + detail + '\n\nReplace them with allowed flip-flops, or add the missing '
                'gated twin and its pair to PowerConfig/flip_flops.yml.')
            self._status.dialog('compute_digital_power_core_2', flip_flops=', '.join(sorted(ff_bad)))
            return None
        ff_exempt = _ff.exempt_scopes(type_by_scope)
        window['minimization_eligible'] = not ff_exempt
        if ff_exempt:
            self._status.dialog('compute_digital_power_core_3', module_name=module_name, blocks=', '.join(sorted(ff_exempt)))
        _sync_cache: dict[str, bool] = {}

        def _is_sync_cell(module_type: str | None) -> bool:
            if not module_type:
                return False
            if module_type not in _sync_cache:
                _sync_cache[module_type] = coverage.diglib28_circuit_param(module_type) == 'sync'
            return _sync_cache[module_type]

        # ── Fallback: reuse shared per-cell-type capacitances ───────────────────
        # When this module has no SPICE calibration of its own, any internal
        # node whose owning instance type has already been characterized
        # through a *different* testbench (e.g. DG_TDR_6X2 via TST_TDR_IN_6X2)
        # borrows that real value instead of the placeholder. Populated by
        # solve_spice_calibration.py --apply.
        if not module_has_own_calibration:
            shared_cell_path = _SCRIPT_DIR / 'PowerConfig' / '_cell_capacitances.yml'
            shared_cell_caps = (
                power_utils.read_yml_cached(shared_cell_path)
            ) or {}
            if shared_cell_caps:
                for k, name in node_name_lookup.items():
                    ci, ni = k
                    if len(ci) <= 2 or not name:
                        continue  # top-level pins belong to module_name itself, not a reusable cell
                    cell = _cell_numbers(shared_cell_caps, ci)
                    if not cell:
                        continue
                    uname = name.upper()
                    cap_f = (cell.get('capacitances_f') or {}).get(uname)
                    if cap_f is not None:
                        cap_lookup[k] = float(cap_f) * 1e15  # Farads -> fF
                    regs_f = (cell.get('regs_total_capac_f') or {}).get(uname)
                    if regs_f is not None:
                        regs_cap_override[k] = float(regs_f) * 1e15

        # ── Calibrated flip-flops: internal nodes are the calibration's ────────
        # solve_spice_calibration.py fits a sync cell's internal energy onto
        # the nodes in its capacitances_f (STATE, CLKB). Any other internal
        # node of the Verilog model (L0_IN, ENBL, ...) was not in the fit, so
        # a 2 fF placeholder on it counts that energy a second time; it gets
        # 0. The testbench's own table can also hold a stale placeholder for
        # a fitted node (TST_TLDER_5X2: CLKB 2 fF, fitted 0). Ports keep their
        # entries: they are charged in the parent.
        _cal_path = _SCRIPT_DIR / 'PowerConfig' / '_cell_capacitances.yml'
        _cal_cells = power_utils.read_yml_cached(_cal_path) or {}
        _ports_by_type: dict[str, set[str]] = {}
        for k, name in node_name_lookup.items():
            ci, _ni = k
            mod = type_by_scope.get(ci) or ''
            if len(ci) > 2 and name and cell_inventory.is_behavioural(cell_by_scope.get(ci) or ''):
                # An ideal driver (IDL_INV1) is stimulus, not circuit: its own
                # nodes get nothing. Its pins are charged on the parent's nets.
                if mod not in _ports_by_type:
                    data = _read_yml_for_types(circuit_lib_dir / f'{mod}.yml')
                    _ports_by_type[mod] = set(power_utils.port_directions(data)) if data else set()
                if name not in _ports_by_type[mod]:
                    cap_lookup[k] = 0.0
                continue
            fitted = (_cell_numbers(_cal_cells, ci) or {}).get('capacitances_f') or {}
            if len(ci) <= 2 or not name or 'STATE' not in fitted or not _is_sync_cell(mod):
                continue
            if mod not in _ports_by_type:
                data = _read_yml_for_types(circuit_lib_dir / f'{mod}.yml')
                _ports_by_type[mod] = set(power_utils.port_directions(data)) if data else set()
            if name in _ports_by_type[mod]:
                continue
            cap_lookup[k] = float(fitted.get(name.upper(), 0.0)) * 1e15

        # ── Async-cell power models: E_* transition-class energy nodes ──────────
        # A cell swapped for its power model (makeTB.py --power-models, models in
        # verilogParse/lib/pwr_lib/pwr_diglib28_vl.v) toggles one fictitious E_*
        # reg per classified input change. Those regs aren't in CircuitLib, so
        # they exist only as VCD-captured nodes in Map.json; each is charged its
        # class energy, stored as C = E/(0.5*VDD^2) in _cell_capacitances.yml by
        # characterize_cell_power.py --apply. Applies whether or not this module
        # has its own calibration, in ALL and REGS mode alike.
        power_model_keys = self._power_model_node_caps(
            (Path(dump_dir) / f'TB_{module_name}Map.json' if isinstance(chngs, CountChngs)
             else chngs_path.with_name(chngs_path.name.replace('Chngs.json', 'Map.json'))),
            cap_lookup, node_name_lookup, cell_by_scope)

        # A power-model characterization testbench (it has a power_classes.yml)
        # gets its own top-level nets set from that spec rather than the
        # 2 fF + 5 fF placeholders: each output net its real load (outputs.
        # <OUT>.load_f, the energy characterize_cell_power.py took *out* of the
        # class energies), and the dummy-load rails (zero_nodes) zero, as they
        # are a separate calibration rail outside the probed cell supply.
        self._apply_power_class_tb_nodes(module_name, cap_lookup, node_name_lookup)

        if capac_mode.upper() == 'REGS':
            # REGS mode reports each selected instance's *total* power using only
            # three lumped terms (CLK/CP/CN/CLKB toggling + STATE change) instead of
            # modeling every real load individually. STATE's REGS-mode value is
            # therefore calibrated larger than ALL mode's -- it absorbs whatever
            # ALL mode attributes separately to QP1/QN1/D (data-input/output
            # driving, which doesn't change with clock gating and so doesn't need
            # its own line item here) so the instance-level total still matches
            # true absolute power. See regs_total_capac in capacitances.yml.
            # CP/CN are the differential-clock equivalent of CLK for modules
            # whose external clock input isn't a single-ended CLK node (e.g.
            # T1/DG_TDR_6X2) -- they toggle every period regardless of data
            # activity, same as CLK, so they belong in the kept set for the
            # same reason CLK does (real, window-independent clock-network
            # power that shouldn't be lumped into STATE's regs_total_capac).
            #
            # A bare name match alone isn't enough: a composite wrapper (e.g.
            # a multi-bit counter's own top-level CP/CN pass-through, or the
            # testbench's own external CLK pin) can carry these same names
            # without being a flip-flop itself, and must not contribute REGS
            # energy -- only nodes whose own scope is an actual circuit=sync
            # standard cell (diglib28_vl.v) count.
            # Power-model E_* nodes lump a whole async cell's energy per input
            # change, so they are kept too (see power_model_keys above).
            _regs_keep = {'CLK', 'CP', 'CN', 'CLKB', 'STATE'}
            for k, name in node_name_lookup.items():
                ci, _ni = k
                if k in power_model_keys:
                    continue
                if name.upper() not in _regs_keep or not _is_sync_cell(type_by_scope.get(ci)):
                    cap_lookup[k] = 0.0
                elif k in regs_cap_override:
                    cap_lookup[k] = regs_cap_override[k]

        # ── Map selected instance paths to CircuitLib tuples ────────────────────
        _read_yml = power_utils.read_yml_cached

        selected_circuits: list[tuple[str, tuple[int, ...]]] = []
        if all_scopes:
            inst_names = power_utils.build_inst_paths(
                module_name, circuit_lib_dir, _read_yml)
            for ci in sorted(type_by_scope):
                if len(ci) < 2 or ci not in inst_names:
                    continue
                segs = inst_names[ci].split('.')[2:]  # drop TB_<M>.<M>
                selected_circuits.append(
                    ('.'.join([self._root_key] + [x.lower() for x in segs]), ci))
            inst_paths = []
        for ip in inst_paths:
            ci = power_utils.inst_path_to_circ_indxs(
                module_name, circuit_lib_dir, _read_yml, ip,
                root_key=self._root_key,
            )
            if ci is None:
                print(f'[run_sim_ui] could not map {ip} to circIndxs')
                continue
            selected_circuits.append((ip, ci))

        if not selected_circuits:
            self._status.refusal('compute_digital_power_core_4')
            return None

        if capac_mode.upper() == 'REGS':
            # REGS mode's per-instance total is only meaningful if a STATE
            # node exists to hold the (larger) regs_total_capac value that
            # absorbs what ALL mode tracks separately via the real output/
            # data-input nodes. A CLKB node without a matching STATE node in
            # the same scope means the Verilog behavioral model tracks a
            # clock/enable phase but never exposes the register's actual
            # held value under that name -- a structurally incomplete model
            # for REGS purposes (found via TST_TDR_6X2/DG_TDR_6X2, whose
            # `reg QP,QN;` hold state directly with no separate STATE reg).
            # This is not "REGS doesn't apply to this circuit" (e.g. a
            # purely combinational selection, which legitimately has no
            # CLK/CP/CN/CLKB/STATE at all and should just report ~0 W) -- it's
            # specifically a clocked-register model that's missing the one
            # node REGS mode needs, so silently reporting a flat,
            # window-independent number would be actively misleading.
            names_by_scope: dict[tuple[int, ...], set[str]] = defaultdict(set)
            for (ci_key, _ni), name in node_name_lookup.items():
                names_by_scope[ci_key].add(name.upper())
            broken: list[tuple[str, tuple[int, ...]]] = []
            for ip, ci in selected_circuits:
                for scope, names in names_by_scope.items():
                    if (len(scope) >= len(ci) and scope[:len(ci)] == ci
                            and 'CLKB' in names and 'STATE' not in names):
                        broken.append((ip, scope))
            if broken:
                detail = '\n'.join(f'  {ip}  (circIndxs {scope})' for ip, scope in broken)
                QMessageBox.critical(
                    self._win, 'REGS Mode Unavailable — Incomplete Register Model',
                    'REGS mode needs a node named STATE to hold each clocked '
                    "register's per-instance total power, but the following "
                    'selected circuit(s) have an internal CLKB node with no '
                    'matching STATE node in the same scope:\n\n' + detail +
                    '\n\nThe Verilog behavioral model for this module tracks a '
                    'clock/enable phase (CLKB) but never exposes the register\'s '
                    'held value as STATE, so REGS mode cannot report a meaningful '
                    'per-instance total for it -- fix the Verilog model (add a '
                    'STATE register, or rename the existing state-holding reg to '
                    'STATE) before using REGS mode here. ALL mode is unaffected.'
                )
                self._status.refusal('compute_digital_power_core_5')
                return None

        # ── Accumulate transition energy per selected circuit ───────────────────
        # A physical transition (shared net) can appear in multiple hierarchy
        # scopes.  To avoid double-counting a single physical edge while still
        # attributing a child instance's own clock/output load to that child, we
        # de-duplicate *per selected circuit subtree*.  For each physical edge
        # we pick the shallowest scope inside the subtree.  If that scope's own
        # capacitance is zero (e.g. a child port whose load was modelled at the
        # parent), we walk up through ancestors until we find a non-zero
        # capacitance for the same physical net.  This matches Spice VDD-probe
        # semantics: the energy of the nets a child drives (its outputs) is
        # reported as part of the child instance's power; the nets on its
        # inputs are their drivers' (in REGS mode clock inputs stay the
        # child's -- see _cap_for_idcode_at_or_above).
        # (time_scale computed earlier, before _check_spice_calibration.)

        # One pass over every event of the run (designer 2026-12-01: 10.9 M events for TST_LDI_RSNTR3,
        # 10 % of them in a 32-period window; the old code made three passes and sorted all of them):
        # - (scope, id_code) -> nodeIndx lets us look up capacitance at any ancestor;
        # - first_t_by_idcode: each signal's dump snapshot time (excluded below);
        # - pre_val: each signal's last value before the window start, the latest event before it
        #   (the later record on a tie, as the stable sort below orders them), so the bits flipped
        #   inside the window are counted exactly as a sort of the whole run would;
        # - win_evs: the events inside the window, in file order.
        sig_of = lambda e: (e.get('id_code') if e.get('id_code') is not None
                            else (tuple(e.get('circIndxs', [])), e.get('nodeIndx')))
        node_for_idcode_scope: dict[tuple[tuple[int, ...], Any], int] = {}
        first_t_by_idcode: dict[Any, float] = {}
        pre_t: dict[Any, float] = {}
        pre_val: dict[Any, Any] = {}
        win_evs: list[dict] = []
        count_sig: dict[Any, tuple[int, dict[int, int]]] = {}
        if isinstance(chngs, CompactChngs):          # TB_<M>Chngs.npz (lib/compact_chngs.py)
            node_for_idcode_scope, first_t_by_idcode, pre_val, win_evs = chngs.window(
                t_start_per, t_end_per, time_scale)
        elif isinstance(chngs, CountChngs):          # TB_<M>Counts (lib/count_chngs.py)
            node_for_idcode_scope, count_sig = chngs.window(*count_frames)
        for ev in (() if isinstance(chngs, (CompactChngs, CountChngs)) else chngs):
            id_code = ev.get('id_code')
            t = ev.get('updTm')
            if id_code is not None:
                ni = ev.get('nodeIndx')
                if ni is not None:
                    node_for_idcode_scope[(tuple(ev.get('circIndxs', [])), id_code)] = int(ni)
                if t is not None and (id_code not in first_t_by_idcode
                                      or t < first_t_by_idcode[id_code]):
                    first_t_by_idcode[id_code] = t
            if t is None:
                continue
            if t * time_scale < t_start_per:
                sig = sig_of(ev)
                if sig not in pre_t or t >= pre_t[sig]:
                    pre_t[sig], pre_val[sig] = t, ev.get('value')
            elif t * time_scale < t_end_per:
                win_evs.append(ev)

        # Cache circuit data and port directions so we can tell whether a child
        # port is a data input (energy is supplied by the driver, not the child
        # VDD) or a clock/output (energy is drawn by the child).
        _circ_cache: dict[str, dict[str, Any] | None] = {}
        _port_dirs_cache: dict[tuple[int, ...], dict[str, str]] = {}

        def _read_circ(module: str) -> dict[str, Any] | None:
            if module not in _circ_cache:
                p = circuit_lib_dir / f'{module}.yml'
                _circ_cache[module] = _read_yml(p) if p.exists() else None
            return _circ_cache[module]

        _ports_of_module: dict[str, dict[str, str]] = {}

        def _port_dirs(scope: tuple[int, ...]) -> dict[str, str]:
            if scope not in _port_dirs_cache:
                mod = module_name if len(scope) <= 2 else type_by_scope.get(scope)
                if mod not in _ports_of_module:
                    data = _read_circ(mod) if mod else None
                    _ports_of_module[mod] = power_utils.port_directions(data) if data else {}
                _port_dirs_cache[scope] = _ports_of_module[mod]
            return _port_dirs_cache[scope]

        def _cap_for_idcode_at_or_above(
            id_code: Any, scope: tuple[int, ...]
        ) -> tuple[float, tuple[int, ...] | None, int | None]:
            """Return the first non-zero capacitance for id_code starting at scope
            and walking up through ancestors.  Inputs at child scopes are
            skipped because their charge energy comes from the external driver,
            not the child's VDD pin."""
            # Reject inputs on child ports (deeper than DUT): the net is the
            # driver's load, charged where it is owned (the parent). In ALL
            # mode this holds for clock inputs too -- the clock net is the
            # clock driver's power, and the SPICE calibration takes CLK as 0.
            # REGS mode keeps clock inputs ('clk' substring: CLK/CLKB; CP/CN,
            # the differential pair, T1/DG_TDER_6X2), walked up to the
            # ancestor scope where their capacitance lives: its relative
            # ranking of clock-gating candidates counts the clock network.
            if len(scope) > 2:
                start_ni = node_for_idcode_scope.get((scope, id_code))
                if start_ni is not None:
                    name = node_name_lookup.get((scope, int(start_ni)), '')
                    direction = _port_dirs(scope).get(name)
                    is_clock = 'clk' in name.lower() or name.upper() in ('CP', 'CN')
                    if direction == 'input' and (capac_mode.upper() != 'REGS' or not is_clock):
                        return 0.0, None, None
            s = scope
            while True:
                ni = node_for_idcode_scope.get((s, id_code))
                if ni is not None:
                    cap = cap_lookup.get((s, int(ni)), 0.0)
                    # A class-model E_* energy may be negative (a fitted
                    # value; only sums over a run mean anything), so it is
                    # charged as is rather than dropped.
                    if cap > 0.0 or (cap != 0.0 and (s, int(ni)) in power_model_keys):
                        return cap, s, int(ni)
                if len(s) <= 1:
                    break
                s = s[:-1]
            return 0.0, None, None

        # Every VCD signal gets one entry at its globally-earliest timestamp
        # recording the $dumpvars power-up snapshot, not an observed edge --
        # confirmed directly against real Chngs.yml data: literally every
        # id_code's first-ever event lands at the same instant (typically
        # t=0). first_t_by_idcode (the pass above) keeps it per id_code so it
        # is excluded below, whichever window is measured.

        # Bits flipped at each instant of each signal: the value just before
        # the instant against the last value recorded at it (popcount of old ^
        # new), the same for every record of that signal at that instant.
        # - Swift writes a bus once per bit when several bits change at one
        #   instant; charging the first record's bits alone charged
        #   TST_PRPB's A 0011 -> 0100 as 1 bit, not 3 (Swift 15 bit charges
        #   for 26 bit toggles).
        # - A record that doesn't change the value (an iVerilog x resolving to
        #   the value already held) flips 0 bits and isn't charged, so a 1-bit
        #   net is charged once per real transition (designer, 2026-10-28).
        # A signal's first event has no previous value; it is the dump
        # snapshot, excluded below anyway. Only the window's events are sorted,
        # starting from each signal's last value before the window (pre_val).
        def _int0(v) -> int:
            try:
                return int(v or 0)
            except (TypeError, ValueError):
                return 0
        nflip_at: dict[tuple[Any, float], int] = {}
        xor_at: dict[tuple[Any, float], int] = {}     # which bits flipped (prev ^ new), for per-bit capacitances
        last_val: dict[Any, int] = {sig: _int0(v) for sig, v in pre_val.items()}
        before: dict[tuple[Any, float], int | None] = {}
        for ev in sorted(win_evs, key=lambda e: e['updTm']):
            sig, t = sig_of(ev), ev['updTm']
            try:
                val = int(ev.get('value') or 0)
            except (TypeError, ValueError):
                val = 0
            if (sig, t) not in before:
                before[(sig, t)] = last_val.get(sig)
            prev = before[(sig, t)]
            nflip_at[(sig, t)] = 1 if prev is None else bin(prev ^ val).count('1')
            if prev is not None:
                xor_at[(sig, t)] = prev ^ val
            last_val[sig] = val

        def _nflip(charge_scope, ni, ev) -> float:
            """Multiplier of the node's capacitance for this event: 1 for a 1-bit net; for a bus the bits flipped,
            or, when capacitances.yml gives per-bit capacitances (bit_capac, total_capac = their mean), the sum of
            the flipped bits' capacitances over that mean (unless the capacitance was overridden above)."""
            if '__counts' in ev:     # counted run: every change of the signal in the window at once
                nchg, by_bit = ev['__counts']
                if charge_scope is None or (charge_scope, ni) not in bus_nodes:
                    return nchg
                bc = bit_caps.get((charge_scope, ni))
                if bc:
                    mean = sum(bc) / len(bc)
                    if mean > 0.0 and abs(cap_lookup.get((charge_scope, ni), 0.0) - mean) <= 1e-3 * mean:
                        return sum(c * bc[k] for k, c in by_bit.items() if k < len(bc)) / mean
                return sum(by_bit.values())
            key = (sig_of(ev), ev.get('updTm'))
            n = nflip_at.get(key, 1)
            if charge_scope is None or (charge_scope, ni) not in bus_nodes:
                return min(n, 1)
            bc = bit_caps.get((charge_scope, ni))
            if bc and key in xor_at:
                mean = sum(bc) / len(bc)
                if mean > 0.0 and abs(cap_lookup.get((charge_scope, ni), 0.0) - mean) <= 1e-3 * mean:
                    x = xor_at[key]
                    return sum(c for k, c in enumerate(bc) if (x >> k) & 1) / mean
            return n

        # Collect every window event, keyed by physical transition.
        events_by_key: dict[Any, list[tuple[tuple[int, ...], dict]]] = defaultdict(list)
        # A counted run: one key per signal, standing for all its changes in the window (_nflip multiplies).
        for s_ix, idc in enumerate(chngs.ids if count_sig else ()):
            if idc not in count_sig:
                continue
            pseudo = {'__counts': count_sig[idc], 'id_code': idc}
            for ci_l, _ni, _nb in chngs.occ[s_ix]:
                if tuple(ci_l) != (0,):
                    events_by_key[(idc, '__counts')].append((tuple(ci_l), {**pseudo, 'nodeIndx': _ni}))
        for ev in win_evs:
            t = ev.get('updTm')
            if t is None:
                continue
            t_per = t * time_scale
            # Half-open interval: include the start boundary, exclude the end
            # boundary. This prevents double-counting the event at t_end when
            # the user measures consecutive one-period windows.
            if not (t_start_per <= t_per < t_end_per):
                continue
            ci = tuple(ev.get('circIndxs', []))
            # The implicit testbench wrapper (0,) is not part of the DUT hierarchy.
            if ci == (0,):
                continue
            ni = ev.get('nodeIndx')
            if ni is None:
                continue
            id_code = ev.get('id_code')
            if id_code is None:
                # Swift-native Chngs.yml may not carry id_code; treat each event as unique.
                key = ('__no_id__', round(float(t_per), 12), len(events_by_key))
            else:
                if t == first_t_by_idcode.get(id_code):
                    continue  # initial-dump snapshot, not a real transition
                key = (id_code, round(float(t_per), 12))
            events_by_key[key].append((ci, ev))

        # For each selected circuit, attribute transitions within its subtree and
        # look up capacitance at the shallowest non-zero ancestor.
        _is_regs_mode = capac_mode.upper() == 'REGS'
        circuit_energies: dict[tuple[int, ...], dict[tuple[int, ...], float]] = {}
        skipped_events = 0
        if all_scopes:
            # Same result as the loop below for every circuit: for each
            # ancestor prefix of an edge's occurrences, its shallowest
            # occurrence under that prefix (first in occurrence order on a
            # tie, as min() picks) is charged.
            wanted = {ci for _ip, ci in selected_circuits}
            for ci in wanted:
                circuit_energies[ci] = defaultdict(float)
            for key, occurrences in events_by_key.items():
                id_code = key[0]
                order = sorted(range(len(occurrences)),
                               key=lambda i: len(occurrences[i][0]))
                charged: dict[tuple[int, ...], float] = {}
                assigned: set[tuple[int, ...]] = set()
                for i in order:
                    s, ev = occurrences[i]
                    for L in range(2, len(s) + 1):
                        pre = s[:L]
                        if pre in assigned or pre not in wanted:
                            continue
                        assigned.add(pre)
                        if s not in charged:
                            cap, _cs, _ni = _cap_for_idcode_at_or_above(id_code, s)
                            charged[s] = (0.5 * cap * vdd * vdd * _nflip(_cs, _ni, ev)
                                          if cap != 0.0 else 0.0)
                        if charged[s] != 0.0:
                            circuit_energies[pre][s] += charged[s]
                if charged and not any(e != 0.0 for e in charged.values()):
                    skipped_events += 1
            selected_for_loop: list[tuple[str, tuple[int, ...]]] = []
        else:
            selected_for_loop = selected_circuits
        # Keys with an occurrence inside each selected subtree, in
        # events_by_key order (so sums add in the same order as a full
        # scan): each circuit visits only its own events instead of all of
        # them (3823 flip-flops x ~1 M keys hung the Activity Report).
        keys_by_ci: dict[tuple[int, ...], list] = defaultdict(list)
        if selected_for_loop:
            loop_cis = {ci for _ip, ci in selected_for_loop}
            for key, occurrences in events_by_key.items():
                hit: set[tuple[int, ...]] = set()
                for s, _ev in occurrences:
                    for L in range(len(s) + 1):
                        pre = s[:L]
                        if pre in loop_cis and pre not in hit:
                            hit.add(pre)
                            keys_by_ci[pre].append(key)
        for _ip, ci in selected_for_loop:
            energy_by_scope: dict[tuple[int, ...], float] = defaultdict(float)
            for key in keys_by_ci.get(ci, ()):
                occurrences = events_by_key[key]
                id_code = key[0]
                # Candidate scopes that lie inside this selected subtree.
                candidates = [s for s, _ev in occurrences
                              if len(s) >= len(ci) and s[:len(ci)] == ci]
                if not candidates:
                    continue
                # REGS mode: a single physical clock/state net can be visible
                # at several depths at once (its own scope, plus every
                # ancestor it passes through on the way down, e.g. a shared
                # clock buffer feeding several sibling flip-flops). Charging
                # only the shallowest occurrence would either miscount it
                # against a non-flip-flop wrapper scope, or (if that
                # wrapper's own node name isn't in _regs_keep) drop it
                # entirely, since the walk-up in _cap_for_idcode_at_or_above
                # never looks back down into a more specific descendant.
                # Charge every flip-flop-owned (circuit=sync) candidate
                # independently instead -- this is what actually happens
                # physically (each real flip-flop gate has its own
                # capacitance charged by the same edge) and is exactly what
                # measuring each flip-flop one at a time already computes, so
                # a parent-circuit selection now agrees with the sum of its
                # children's individual REGS measurements.
                sync_candidates = (
                    [s for s in candidates if _is_sync_cell(type_by_scope.get(s))]
                    if _is_regs_mode else []
                )
                if sync_candidates:
                    for s in sync_candidates:
                        cap, _cs, _ni = _cap_for_idcode_at_or_above(id_code, s)
                        if cap == 0.0:
                            continue
                        ev_s = next(e for sc, e in occurrences if sc == s)
                        energy_by_scope[s] += 0.5 * cap * vdd * vdd * _nflip(_cs, _ni, ev_s)
                    continue
                shallowest = min(candidates, key=lambda s: len(s))
                cap, _charge_scope, _ni = _cap_for_idcode_at_or_above(id_code, shallowest)
                if cap == 0.0:
                    skipped_events += 1
                    continue
                ev_sh = next(e for sc, e in occurrences if sc == shallowest)
                # Standard dynamic-power energy per transition: 0.5 * C * VDD^2,
                # times the bits flipped for a bus node (its cap is per bit).
                # The VCD records one event per observed edge, so the total energy
                # over the measurement window is the sum of per-edge energies.
                energy_by_scope[shallowest] += (0.5 * cap * vdd * vdd   # fF * V^2
                                                * _nflip(_charge_scope, _ni, ev_sh))
            circuit_energies[ci] = energy_by_scope

        # ── Static (leakage) power per leaf cell ───────────────────────────────
        # leakage_w.mean from characterize_leakage.py --apply, per instance of a
        # characterized cell; the class/toggle energies above exclude it.
        shared_leak_path = _SCRIPT_DIR / 'PowerConfig' / '_cell_capacitances.yml'
        shared_leak = power_utils.read_yml_cached(shared_leak_path) or {}
        leak_by_scope: dict[tuple[int, ...], float] = {}
        no_leak_types: set[str] = set()
        for scope, mod in type_by_scope.items():
            if len(scope) <= 2:
                continue
            lw = (_cell_numbers(shared_leak, scope) or {}).get('leakage_w')
            if lw:
                leak_by_scope[scope] = float(lw['mean'])
            elif mod in shared_leak and not cell_inventory.is_behavioural(
                    cell_by_scope.get(scope) or ''):
                no_leak_types.add(mod)
        # A cell whose leakage was measured whole covers its children.
        leak_by_scope = {sc: w for sc, w in leak_by_scope.items()
                         if not any(sc[:n] in leak_by_scope for n in range(3, len(sc)))}
        if no_leak_types:
            self._status.dialog('compute_digital_power_core_6', cells=', '.join(sorted(no_leak_types)))
        window['cell_notes'] = sorted(cell_notes)
        for note in window['cell_notes']:
            print(f'[run_sim_ui] power estimate, {module_name}: {note}')
        window['leak_w'], window['dyn_w'] = {}, {}
        # Leakage of each scope's subtree, added once to every prefix of each cell's scope: the same sums as
        # sum(w for scope in leak_by_scope if scope[:len(ci)] == ci) per circuit, which took 149 s for the
        # 44,937 instances of TST_CMPLX_FLTR3E's Power Hierarchy report (2026-12-18).
        leak_subtree: dict[tuple[int, ...], float] = defaultdict(float)
        for scope, w in leak_by_scope.items():
            for n in range(len(scope) + 1):
                leak_subtree[scope[:n]] += w

        # ── Sum energy over each selected circuit and its descendants ───────────
        results_full: list[tuple[str, str, float, float, float]] = []

        for ip, ci in selected_circuits:
            energy_by_scope = circuit_energies.get(ci, {})
            total_E = sum(
                E for scope, E in energy_by_scope.items()
                if len(scope) >= len(ci) and scope[:len(ci)] == ci
            )
            # In ALL mode every real transition has some load, so exactly-zero
            # energy despite selected circuits almost always means a
            # capacitance-table gap -- worth surfacing as a failure. In REGS
            # mode, zero is a legitimate, meaningful result (a clock-gated or
            # purely combinational window with no CLK/CP/CN/CLKB/STATE activity --
            # see the "should just report ~0 W" comment above), so it must be
            # reported rather than silently dropped into the "no results"
            # failure dialog. A characterized circuit (leakage known) with no
            # switching is legitimate in ALL mode too: a gated flip-flop with
            # only the clock running (its clock input is the driver's), so it
            # is reported with its leakage alone.
            leak_w   = leak_subtree.get(ci, 0.0)
            if (total_E <= 0.0 and capac_mode.upper() != 'REGS' and not all_scopes
                    and leak_w <= 0.0):
                continue
            energy_j = total_E * 1e-15               # fF·V^2 → J
            dyn_w    = energy_j / window_s if window_s else 0.0
            pwr_w    = dyn_w + leak_w
            iavg_a   = pwr_w / vdd if vdd else 0.0
            ceq_f    = energy_j / (vdd * vdd) if vdd else 0.0   # switching only
            window['leak_w'][ip], window['dyn_w'][ip] = leak_w, dyn_w
            label    = ip.rsplit('.', 1)[-1].upper() if '.' in ip else ip.upper()
            results_full.append((ip, label, iavg_a, pwr_w, ceq_f))

        return results_full, window, skipped_events

    def _compute_power_from_digital(
        self,
        inst_paths: list[str],
        module_name: str,
        simulator: str,
        start_after_spec: tuple[float, str] = (1.9, 'PER'),
        n_periods: float = 1.0,
        capac_mode: str = 'ALL',
    ):
        """Estimate average power from a digital simulation and show/persist results.

        Thin wrapper around _compute_digital_power_core(): does the same
        computation, then persists to Measurements.yml and opens the
        Average Supply Current-style results window, exactly as before this
        was split out (see _compute_digital_power_core for callers -- e.g. the
        Activity Report -- that want the numbers without those side effects).
        """
        from PySide6.QtWidgets import QMessageBox

        core = self._compute_digital_power_core(
            inst_paths, module_name, simulator,
            start_after_spec, n_periods, capac_mode,
        )
        if core is None:
            return
        results_full, window, skipped_events = core

        if not results_full:
            detail = ''
            if skipped_events:
                detail = (
                    f'{skipped_events} transitions fell outside the capacitance table.\n'
                    'Make sure init_static_capacitance.py has been run for this top module.'
                )
            t_start_per = window['t_start'] / window['T_per'] if window['T_per'] else 0.0
            t_end_per = window['t_end'] / window['T_per'] if window['T_per'] else 0.0
            QMessageBox.warning(
                self._win, 'Digital Power Measurement Failed',
                f'No switching energy was found in the requested window.\n\n'
                f'Window: {t_start_per:.2f} – {t_end_per:.2f} PER\n'
                f'Circuits: {", ".join(ip.rsplit(".", 1)[-1].upper() for ip in inst_paths)}'
                f'\n{detail}'
            )
            self._status.refusal('compute_power_from_digital')
            return

        vdd_key = next((k for k in self._params if k.upper() == 'VDD'), None)
        vdd = float(self._params[vdd_key]) if vdd_key else 0.8
        window_s = window['t_end'] - window['t_start']
        t_start_per = window['t_start'] / window['T_per'] if window['T_per'] else 0.0
        t_end_per = window['t_end'] / window['T_per'] if window['T_per'] else 0.0
        ts = datetime.now().isoformat(timespec='seconds')
        capac_mode_u = window['capac_mode']

        results: list[tuple[str, float, float, float]] = []
        meas_records: list[dict] = []
        for _ip, label, iavg_a, pwr_w, ceq_f in results_full:
            results.append((label, iavg_a, pwr_w, ceq_f))
            energy_j = pwr_w * window_s
            key_suffix = '' if capac_mode_u == 'ALL' else f' [{capac_mode_u}]'
            meas_records.append({
                '_key':             f'{label}{key_suffix} ({t_start_per:.2f}–{t_end_per:.2f} PER)',
                'circuit':          label,
                'simulator':        simulator,
                'measurement_type': 'digital',
                'capac_mode':       capac_mode_u,
                'energy_j':         energy_j,
                'pwr_w':            pwr_w,
                'dyn_w':            window['dyn_w'].get(_ip, pwr_w),
                'leak_w':           window['leak_w'].get(_ip, 0.0),
                'minimization_eligible': window.get('minimization_eligible', True),
                'iavg_a':           iavg_a,
                'ceq_f':            ceq_f,
                'vdd_v':            vdd,
                't_start_per':      t_start_per,
                't_end_per':        t_end_per,
                'n_periods':        window['n_periods'],
                'timestamp':        ts,
                'raw_file':         window['raw_file'],
            })

        # Persist results.
        meas_path = self._proj_dir / 'Measurements.yml'
        for rec in meas_records:
            key = rec['_key']
            _save_measurement(meas_path, 'power_digital', key,
                              {k: v for k, v in rec.items() if k != '_key'})

        glbls.supply_meas_results = [list(r) for r in results]
        glbls.supply_meas_window  = window
        try:
            sv2glbls('supply_meas_results')
        except Exception as exc:
            print(f'[run_sim_ui] supply_meas_results save failed: {exc}')
        self._pwr_action.setEnabled(True)
        self._show_supply_results(results, window=window)

    def _compute_delay_from_raw(
        self,
        trig_specs:      list[tuple[str, str]],
        targ_specs:      list[tuple[str, str]],
        raw_path:        'Path',
        delay_after:     float = 0.0,
        check_two_edges: bool  = False,
    ):
        """Find threshold crossings in raw file; display propagation delay.

        delay_after     — ignore crossings before this time (seconds).
        trig_specs      — 1 or 2 entries; if 2, their crossing times are averaged.
        targ_specs      — 1 or 2 entries; if 2, each is measured independently and
                          the maximum delay is also reported under a common-prefix key.
        check_two_edges — if True, each target is measured at both its 1st and 2nd
                          consecutive threshold crossings; the larger delay is used.
        Edge values: 'rise', 'fall', or 'cross' (first crossing in either direction).
        """
        try:
            import numpy as np
            from lib.raw_load import RawRead
        except ImportError as exc:
            self._status.dialog('compute_delay_from_raw', exc=exc)
            return

        try:
            from lib.raw_load import open_raw
            raw  = open_raw(raw_path)   # all traces in one pass (lib/raw_load.py)
            time = np.array(raw.get_trace('time').get_wave(0))
        except Exception as exc:
            self._status.dialog('compute_delay_from_raw_2', exc=exc)
            return

        vdd_key   = next((k for k in self._params if k.upper() == 'VDD'), None)
        vdd       = float(self._params[vdd_key]) if vdd_key else 0.8
        threshold = vdd / 2.0

        def _find_crossing(wave: 'np.ndarray', edge: str,
                           after: float = delay_after) -> float | None:
            """Return interpolated time of first threshold crossing, searching after `after`."""
            start = int(np.searchsorted(time, after)) if after > 0.0 else 0
            t_win = time[start:]
            w_win = wave[start:]
            if edge == 'rise':
                idx = np.where((w_win[:-1] < threshold) & (w_win[1:] >= threshold))[0]
            elif edge == 'fall':
                idx = np.where((w_win[:-1] > threshold) & (w_win[1:] <= threshold))[0]
            else:  # 'cross' — first crossing in either direction
                rise_i = np.where((w_win[:-1] < threshold) & (w_win[1:] >= threshold))[0]
                fall_i = np.where((w_win[:-1] > threshold) & (w_win[1:] <= threshold))[0]
                candidates = []
                if len(rise_i): candidates.append(int(rise_i[0]))
                if len(fall_i): candidates.append(int(fall_i[0]))
                idx = np.array([min(candidates)], dtype=int) if candidates else np.array([], dtype=int)
            if not len(idx):
                return None
            i = int(idx[0])
            dv = float(w_win[i + 1] - w_win[i])
            if dv == 0:
                return float(t_win[i])
            return float(t_win[i]) + (threshold - float(w_win[i])) / dv * float(t_win[i + 1] - t_win[i])

        def _sig_label(raw_sig: str) -> str:
            s = raw_sig.strip()
            if (s.startswith('v(') or s.startswith('i(')) and s.endswith(')'):
                return s[2:-1]
            return s

        _missing_sigs: list[str] = []
        _waves_cache: dict[str, 'np.ndarray'] = {}

        def _get_wave(raw_sig: str) -> 'np.ndarray | None':
            if raw_sig not in _waves_cache:
                try:
                    _waves_cache[raw_sig] = np.array(raw.get_trace(raw_sig).get_wave(0))
                except Exception:
                    print(f'[delay] signal not found in raw: {raw_sig!r}')
                    _missing_sigs.append(raw_sig)
                    _waves_cache[raw_sig] = None
            return _waves_cache[raw_sig]

        def _crossing_time(raw_sig: str, edge: str,
                           after: float = delay_after) -> float | None:
            wave = _get_wave(raw_sig)
            if wave is None:
                return None
            t = _find_crossing(wave, edge, after=after)
            if t is None:
                print(f'[delay] no {edge} crossing after {after:.3e}s for {raw_sig!r}')
            return t

        def _common_prefix(a: str, b: str) -> str:
            i = 0
            while i < min(len(a), len(b)) and a[i] == b[i]:
                i += 1
            return a[:i]

        # Trigger: 1 or 2 specs averaged (differential trigger support)
        trig_times = [_crossing_time(sig, edge) for sig, edge, *_ in trig_specs]
        if any(t is None for t in trig_times):
            if _missing_sigs:
                from PySide6.QtWidgets import QMessageBox
                QMessageBox.critical(None, 'Delay Measurement',
                                     f'Signal(s) not found in raw file:\n'
                                     + '\n'.join(f'  {s}' for s in _missing_sigs))
            else:
                self._show_delay_debug_subplot(
                    trig_specs, targ_specs, raw, time, threshold, delay_after)
            return
        t_trig = float(np.mean(trig_times))

        # Targets: each measured independently; optionally also at 2nd crossing
        targ_times1 = [_crossing_time(sig, edge) for sig, edge, *_ in targ_specs]
        if any(t is None for t in targ_times1):
            if _missing_sigs:
                from PySide6.QtWidgets import QMessageBox
                QMessageBox.critical(None, 'Delay Measurement',
                                     f'Signal(s) not found in raw file:\n'
                                     + '\n'.join(f'  {s}' for s in _missing_sigs))
            else:
                self._show_delay_debug_subplot(
                    trig_specs, targ_specs, raw, time, threshold, delay_after)
            return

        # Second trigger and target crossings for "Check 2 Edges" mode.
        # The 2nd trigger uses the same edge direction as the 1st, found after t_trig.
        # The 2nd delay for each target is measured relative to that 2nd trigger time.
        t_trig_2: float | None = None
        targ_times2: list[float | None] = [None] * len(targ_specs)
        if check_two_edges:
            trig_times2 = [
                _crossing_time(sig, edge, after=t1 + 1e-15)
                for (sig, edge, *_), t1 in zip(trig_specs, trig_times)
            ]
            if all(t is not None for t in trig_times2):
                t_trig_2 = float(np.mean(trig_times2))
                for i, (sig, *_) in enumerate(targ_specs):
                    targ_times2[i] = _crossing_time(sig, 'cross',
                                                    after=targ_times1[i] + 1e-15)

        ts         = datetime.now().isoformat(timespec='seconds')
        trig_label = trig_specs[0][2] if len(trig_specs[0]) > 2 else _sig_label(trig_specs[0][0])
        trig_name  = trig_label.upper()
        trig_edge  = trig_specs[0][1]
        after_line = (f'  (crossings after {_eng_fmt(delay_after, "s")})\n\n'
                      if delay_after > 0.0 else '\n')

        # Per-target: pick the larger delay across edge1 (and edge2 if check_two_edges)
        targ_labels = [
            spec[2] if len(spec) > 2 else _sig_label(spec[0])
            for spec in targ_specs
        ]
        targ_names  = [lbl.upper() for lbl in targ_labels]
        delays1 = [t - t_trig for t in targ_times1]
        delays2 = [
            (t - t_trig_2 if (t is not None and t_trig_2 is not None) else None)
            for t in targ_times2
        ]
        # best delay per target = max(edge1, edge2) when check_two_edges, else edge1
        best_delays = [
            max(d1, d2) if d2 is not None else d1
            for d1, d2 in zip(delays1, delays2)
        ]

        from PySide6.QtWidgets import QMessageBox

        meas_yml = self._proj_dir / 'Measurements.yml'

        def _base_rec(targ_lbl, targ_edge, t_targ, delay):
            return {
                'trigger_waveform': trig_label,
                'trigger_edge':     trig_edge,
                'target_waveform':  targ_lbl,
                'target_edge':      targ_edge,
                'delay_after_s':    delay_after if delay_after > 0.0 else None,
                't_trigger_s':      t_trig,
                't_target_s':       t_targ,
                'delay_s':          delay,
                'timestamp':        ts,
                'raw_file':         raw_path.name,
            }

        if len(targ_specs) == 1:
            raw_sig, targ_edge, *rest = targ_specs[0]
            targ_lbl  = targ_labels[0]
            meas_key  = f'D{trig_name}2{targ_names[0]}'
            best_t    = targ_times1[0] if delays2[0] is None or delays1[0] >= delays2[0] else targ_times2[0]
            rec       = _base_rec(targ_lbl, targ_edge, best_t, best_delays[0])
            if check_two_edges and delays2[0] is not None:
                rec['edge1_delay_s'] = delays1[0]
                rec['edge2_delay_s'] = delays2[0]
            _save_measurement(meas_yml, 'delay', meas_key, rec)

            trig_line = f'  Trigger: {trig_label}  →  t1 = {_eng_fmt(t_trig, "s")}'
            if check_two_edges and t_trig_2 is not None:
                trig_line += f',  t2 = {_eng_fmt(t_trig_2, "s")}'
            lines = [f'Propagation delay\n{after_line}{trig_line}\n']
            if check_two_edges and delays2[0] is not None:
                lines.append(f'  {meas_key} edge1 = {_eng_fmt(delays1[0], "s")}')
                lines.append(f'  {meas_key} edge2 = {_eng_fmt(delays2[0], "s")}')
                lines.append(f'\n  {meas_key} = {_eng_fmt(best_delays[0], "s")}  (max)')
            else:
                lines.append(
                    f'  Target: {targ_lbl}  →  t = {_eng_fmt(targ_times1[0], "s")}\n\n'
                    f'  {meas_key} = {_eng_fmt(best_delays[0], "s")}'
                )
            QMessageBox.information(None, 'Delay Measurement', '\n'.join(lines))

        else:
            # Two targets: individual best delays + max under common-prefix key
            keys    = [f'D{trig_name}2{n}' for n in targ_names]
            common  = _common_prefix(targ_names[0], targ_names[1])
            key_max = f'D{trig_name}2{common}' if common else f'D{trig_name}2MAX'
            overall_max  = max(best_delays)
            overall_idx  = best_delays.index(overall_max)

            for i, spec in enumerate(targ_specs):
                raw_sig, targ_edge = spec[0], spec[1]
                best_t = (targ_times1[i] if delays2[i] is None or delays1[i] >= delays2[i]
                          else targ_times2[i])
                rec = _base_rec(targ_labels[i], targ_edge, best_t, best_delays[i])
                if check_two_edges and delays2[i] is not None:
                    rec['edge1_delay_s'] = delays1[i]
                    rec['edge2_delay_s'] = delays2[i]
                _save_measurement(meas_yml, 'delay', keys[i], rec)

            best_t_max = (targ_times1[overall_idx]
                          if delays2[overall_idx] is None or
                             delays1[overall_idx] >= delays2[overall_idx]
                          else targ_times2[overall_idx])
            max_rec = {
                'trigger_waveform': trig_label,
                'trigger_edge':     trig_edge,
                'target_waveforms': targ_labels,
                'max_of':           keys,
                'delay_after_s':    delay_after if delay_after > 0.0 else None,
                't_trigger_s':      t_trig,
                't_target_s':       best_t_max,
                'delay_s':          overall_max,
                'timestamp':        ts,
                'raw_file':         raw_path.name,
            }
            _save_measurement(meas_yml, 'delay', key_max, max_rec)

            trig_line = f'  Trigger: {trig_label}  →  t1 = {_eng_fmt(t_trig, "s")}'
            if check_two_edges and t_trig_2 is not None:
                trig_line += f',  t2 = {_eng_fmt(t_trig_2, "s")}'
            lines = [f'Propagation delay\n{after_line}{trig_line}\n']
            for i, spec in enumerate(targ_specs):
                if check_two_edges and delays2[i] is not None:
                    lines.append(
                        f'  {keys[i]} edge1 = {_eng_fmt(delays1[i], "s")}'
                        f'  ({targ_labels[i]} @ t = {_eng_fmt(targ_times1[i], "s")})'
                    )
                    lines.append(
                        f'  {keys[i]} edge2 = {_eng_fmt(delays2[i], "s")}'
                        f'  ({targ_labels[i]} @ t = {_eng_fmt(targ_times2[i], "s")})'
                    )
                    lines.append(f'  {keys[i]} = {_eng_fmt(best_delays[i], "s")}  (max)')
                else:
                    lines.append(
                        f'  {keys[i]} = {_eng_fmt(best_delays[i], "s")}'
                        f'  ({targ_labels[i]} @ t = {_eng_fmt(targ_times1[i], "s")})'
                    )
            lines.append(f'\n  {key_max} = {_eng_fmt(overall_max, "s")}  (max)')
            QMessageBox.information(None, 'Delay Measurement', '\n'.join(lines))

    def _show_delay_debug_subplot(
        self,
        trig_specs:  list[tuple[str, str]],
        targ_specs:  list[tuple[str, str]],
        raw,
        time:        'np.ndarray',
        threshold:   float,
        delay_after: float,
    ):
        """Add a diagnostic subplot showing trigger/target signals + threshold lines.

        Called when a delay crossing is not found so the user can see visually
        why (e.g. signal never crosses VDD/2 in the search window).
        """
        viewer = self._current_viewer
        if viewer is None or not getattr(viewer, 'isVisible', lambda: False)():
            self._status.refusal('show_delay_debug_subplot')
            return

        import numpy as np
        from view_waveforms import SpiceWaveRow, SpiceRawPipeline

        def _sig_label(raw_sig: str) -> str:
            s = raw_sig.strip()
            if (s.startswith('v(') or s.startswith('i(')) and s.endswith(')'):
                return s[2:-1]
            return s

        thresh_y = np.full_like(time, threshold)
        rows: list[SpiceWaveRow] = []

        for specs, role in [(trig_specs, 'Trig'), (targ_specs, 'Targ')]:
            for spec in specs:
                raw_sig, edge = spec[0], spec[1]
                node_label = spec[2] if len(spec) > 2 else _sig_label(raw_sig)
                try:
                    y = np.array(raw.get_trace(raw_sig).get_wave(0))
                    rows.append(SpiceWaveRow(
                        f'{role}: {node_label} ({edge})',
                        SpiceRawPipeline(time, y),
                    ))
                except Exception:
                    pass
                rows.append(SpiceWaveRow(
                    f'{role} threshold ({threshold:.3f} V)',
                    SpiceRawPipeline(time, thresh_y.copy()),
                ))

        if not rows:
            self._status.refusal('show_delay_debug_subplot_2')
            return

        after_suffix = f' — after {_eng_fmt(delay_after, "s")}' if delay_after > 0.0 else ''
        viewer._add_subplot(rows, label=f'Delay Debug{after_suffix}')
        viewer.raise_()
        viewer.activateWindow()

    def _show_supply_results(self, results: list, window: dict | None = None):
        """Display the supply current / power / Ceq results in a table dialog.

        window (optional): {'t_start': float, 't_end': float, 'T_per': float,
                            'n_periods': float, 'raw_file': str}
        """
        from PySide6.QtWidgets import (
            QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
            QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
        )
        from PySide6.QtCore import Qt

        capac_mode = (window or {}).get('capac_mode')
        title = 'Average Supply Current / Power'
        if capac_mode == 'REGS':
            title += ' — REGS mode'
        dlg = QDialog(self._win)
        dlg.setWindowTitle(title)
        dlg.setMinimumWidth(700)
        dlg.resize(900, 500)
        root = QVBoxLayout(dlg)
        root.setContentsMargins(10, 10, 10, 10)

        if capac_mode == 'REGS':
            regs_lbl = QLabel(
                '<b>REGS mode:</b> CLK/CP/CN/CLKB/STATE only — relative comparison for '
                'ranking clock-gating candidates, not absolute power.'
            )
            regs_lbl.setWordWrap(True)
            regs_lbl.setStyleSheet('color: #b45309;')
            root.addWidget(regs_lbl)
            root.addSpacing(4)

        if window:
            t0   = window['t_start']
            t1   = window['t_end']
            T    = window['T_per']
            nper = window['n_periods']
            raw  = window.get('raw_file', '')
            per_ps = T * 1e12
            info = (
                f'<b>Window:</b> {t0*1e12:.2f} – {t1*1e12:.2f} ps'
                f'  ({t0/T:.2f} – {t1/T:.2f} × Per,  Per = {per_ps:.2f} ps,  '
                f'N = {nper:.4g})'
            )
            if raw:
                info += f'<br><b>Raw file:</b> {raw}'
            if window.get('note'):
                info += f'<br><b>Note:</b> {window["note"]}'
            lbl = QLabel(info)
            lbl.setWordWrap(True)
            root.addWidget(lbl)
            root.addSpacing(6)

        headers = ['Circuit', 'I-Avg (µA)', 'Pwr (µW)', 'Ceq (fF)']
        tbl = QTableWidget(len(results), len(headers))
        tbl.setHorizontalHeaderLabels(headers)
        tbl.setEditTriggers(QAbstractItemView.NoEditTriggers)
        tbl.setSelectionMode(QAbstractItemView.SingleSelection)
        tbl.verticalHeader().setVisible(False)
        tbl.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        hdr = tbl.horizontalHeader()
        hdr.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        hdr.setStretchLastSection(False)
        for col in (1, 2, 3):
            hdr.setSectionResizeMode(col, QHeaderView.ResizeToContents)

        for row, entry in enumerate(results):
            label = entry[0]
            if len(entry) == 4:
                # Current format: (label, iavg_a, pwr_w, ceq_f) — pre-computed SI values
                iavg_ua = abs(entry[1]) * 1e6
                pwr_uw  = entry[2] * 1e6
                ceq_ff  = entry[3] * 1e15
            elif len(entry) >= 5:
                # Legacy format: (label, iavg, pwr, sa, sb, per, vdd)
                iavg_ua = abs(entry[1]) * 1e6
                pwr_uw  = abs(entry[2]) * 1e6
                ceq_ff  = float('nan')
            else:
                iavg_ua = abs(entry[1]) * 1e6
                pwr_uw  = abs(entry[2]) * 1e6
                ceq_ff  = float('nan')

            def _cell(text, align=Qt.AlignRight | Qt.AlignVCenter):
                item = QTableWidgetItem(text)
                item.setTextAlignment(align)
                return item

            tbl.setItem(row, 0, _cell(label, Qt.AlignLeft | Qt.AlignVCenter))
            tbl.setItem(row, 1, _cell(f'{iavg_ua:.2f}'))
            tbl.setItem(row, 2, _cell(f'{pwr_uw:.2f}'))
            tbl.setItem(row, 3, _cell('—' if ceq_ff != ceq_ff else f'{ceq_ff:.2f}'))

        tbl.resizeRowsToContents()
        root.addWidget(tbl)

        root.addSpacing(8)
        btn_row = QHBoxLayout()
        save_btn = QPushButton('Save…')
        save_btn.setToolTip('Save these results to a text (.txt) or CSV (.csv) file')
        info_txt = ''
        if window:
            info_txt = (f'Window: {window["t_start"]*1e12:.2f} - {window["t_end"]*1e12:.2f} ps '
                        f'({window["n_periods"]:.4g} periods of {window["T_per"]*1e12:.2f} ps)'
                        + (f'; raw file {window.get("raw_file")}' if window.get('raw_file') else ''))
        save_btn.clicked.connect(lambda: _save_results_table(
            dlg, tbl, title, info_txt, self._proj_dir, 'power_results'))
        close_btn = QPushButton('Close')
        close_btn.clicked.connect(dlg.accept)
        btn_row.addStretch()
        btn_row.addWidget(save_btn)
        btn_row.addWidget(close_btn)
        root.addLayout(btn_row)

        dlg.exec()

    def _on_display_pwr_btn(self):
        """Re-display the supply current / power results from the last simulation."""
        rfsh_glbls()
        results = getattr(glbls, 'supply_meas_results', [])
        if not results:
            self._status.refusal('on_display_pwr_btn')
            return
        window = getattr(glbls, 'supply_meas_window', None)
        self._show_supply_results(results, window=window)

    def _on_display_delay_btn(self):
        """Show all saved delay measurements from Measurements.yml in a table dialog."""
        from PySide6.QtWidgets import (
            QDialog, QVBoxLayout, QHBoxLayout, QPushButton,
            QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
        )
        from PySide6.QtCore import Qt

        meas_path = self._proj_dir / 'Measurements.yml'
        if not meas_path.exists():
            self._status.refusal('on_display_delay_btn')
            return
        try:
            data = rd_yml(str(meas_path))
        except Exception as exc:
            self._status.dialog('on_display_delay_btn_2', exc=exc)
            return

        delay_data = (data or {}).get('delay', {})
        if not isinstance(delay_data, dict) or not delay_data:
            self._status.refusal('on_display_delay_btn_3')
            return

        dlg = QDialog(self._win)
        dlg.setWindowTitle('Delay Measurements')
        dlg.setMinimumWidth(720)
        root = QVBoxLayout(dlg)
        root.setContentsMargins(10, 10, 10, 10)

        entries = list(delay_data.items())
        headers = ['Measurement', 'Delay', 'T-trigger', 'T-target', 'After', 'Timestamp']
        tbl = QTableWidget(len(entries), len(headers))
        tbl.setHorizontalHeaderLabels(headers)
        tbl.setEditTriggers(QAbstractItemView.NoEditTriggers)
        tbl.setSelectionMode(QAbstractItemView.SingleSelection)
        tbl.verticalHeader().setVisible(False)
        hdr = tbl.horizontalHeader()
        hdr.setSectionResizeMode(0, QHeaderView.Stretch)
        for col in range(1, len(headers)):
            hdr.setSectionResizeMode(col, QHeaderView.ResizeToContents)

        for row, (key, val) in enumerate(entries):
            tbl.setItem(row, 0, QTableWidgetItem(str(key)))
            if not isinstance(val, dict):
                continue
            def _fmt(v):
                return _eng_fmt(v, 's') if v is not None else '—'
            tbl.setItem(row, 1, QTableWidgetItem(_fmt(val.get('delay_s'))))
            tbl.setItem(row, 2, QTableWidgetItem(_fmt(val.get('t_trigger_s'))))
            tbl.setItem(row, 3, QTableWidgetItem(_fmt(val.get('t_target_s'))))
            tbl.setItem(row, 4, QTableWidgetItem(_fmt(val.get('delay_after_s'))))
            tbl.setItem(row, 5, QTableWidgetItem(str(val.get('timestamp', ''))))

        root.addWidget(tbl)

        close_row = QHBoxLayout()
        close_row.addStretch()
        save_btn = QPushButton('Save…')
        save_btn.setToolTip('Save these measurements to a text (.txt) or CSV (.csv) file')
        save_btn.clicked.connect(lambda: _save_results_table(
            dlg, tbl, 'Delay Measurements', f'From {meas_path}', self._proj_dir, 'delay_results'))
        close_row.addWidget(save_btn)
        close_btn = QPushButton('Close')
        close_btn.clicked.connect(dlg.accept)
        close_row.addWidget(close_btn)
        root.addLayout(close_row)

        dlg.exec()

    # ── save as (file mode only) ──────────────────────────────────────────────

    def _on_save_as(self):
        from PySide6.QtWidgets import QFileDialog
        if self._existing_tb_path is None:
            return
        start = str(self._existing_tb_path.parent)
        path, _ = QFileDialog.getSaveFileName(
            self._win, 'Save Testbench As', start,
            'SPICE Files (*.sp *.spice *.cir *.circ);;All Files (*)',
        )
        if not path:
            return
        dest = Path(path)
        try:
            content = rd_file(str(self._existing_tb_path))
            wrt_file(str(dest), content)
            if dest.resolve() == self._existing_tb_path.resolve():
                self._no_restore = True
            self._status.result('on_save_as', dest_name=dest.name)
        except Exception as exc:
            self._status.dialog('on_save_as_2', exc=exc)

    # ── show netlist ──────────────────────────────────────────────────────────

    def _on_show_netlist(self):
        if self._simulator_combo.currentText() in _DIGITAL_SIMS:
            self._on_show_verilog_netlist()
            return
        if self._existing_tb_path is not None:
            if self._parsed_tb is not None:
                # Render current UI state to disk before opening so the editor
                # shows the same content that would be run.
                sim_type            = self._sim_combo.currentText()
                sim_analysis_params = analysis_params(sim_type, self._proj_dir)
                self._parsed_tb.params = self._params
                update_parsed_sources(self._parsed_tb, self._source_vals)
                if self._parsed_tb.analysis is not None:
                    self._parsed_tb.analysis.sim_type = sim_type
                    self._parsed_tb.analysis.params   = dict(sim_analysis_params)
                try:
                    old_text = rd_file(str(self._existing_tb_path))
                    new_text = self._parsed_tb.render()
                    wrt_file(str(self._existing_tb_path), new_text)
                    self._parsed_tb = parse_testbench(self._existing_tb_path)
                    if new_text != old_text:
                        self._flag_results_stale('Testbench settings changed')
                except Exception as exc:
                    print(f'[run_sim_ui] render for show-netlist failed: {exc}')
            open_in_editor(self._existing_tb_path)
            return
        sim_type            = self._sim_combo.currentText()
        sim_analysis_params = analysis_params(sim_type, self._proj_dir)
        try:
            tb_path = gen_testbench(
                self._sym_name, self._proj_dir, self._top,
                self._params, self._options, self._source_vals,
                self._set_vals,
                sim_type, sim_analysis_params,
            )
        except Exception as exc:
            self._status.dialog('on_show_netlist', exc=exc)
            print(f'[run_sim_ui] gen_testbench error: {exc}')
            return
        self._last_tb_path = tb_path
        open_in_editor(tb_path)

    def _on_show_verilog_netlist(self):
        """Open the top-level Verilog netlist (iVerilog / Swift mode).

        Prefers the makeTB.py-generated testbench wrapper if it already exists,
        otherwise falls back to the schematic-exported DUT netlist.  If the DUT
        netlist is missing too, regenerate it from the current schematic first.
        """
        tb_file = _VERILOG_SIM_DIR / f'{self._sym_name}_tb.v'
        if tb_file.exists():
            open_in_editor(tb_file)
            return

        dut_file = self._proj_dir / 'verilog' / f'{self._sym_name}.v'
        if not dut_file.exists():
            dut_file = self._gen_verilog_netlist_for_dut()
            if dut_file is None:
                return

        # Also open the per-module source for every referenced child module so
        # the user can verify that edited standard cells (e.g. DG_DER_3X2) are
        # actually being picked up, not just see the top-level instantiation list.
        # dut_file goes last so it ends up as the focused tab.
        child_refs = _verilog_module_refs(dut_file)
        opened_children: list[str] = []
        to_open: list[Path] = []
        for child in sorted(child_refs):
            child_v = _VERILOG_LIB_DIR / f'{child}.v'
            if child_v.exists():
                to_open.append(child_v)
                opened_children.append(child_v.name)
        to_open.append(dut_file)
        open_in_editor(to_open)

        status_msg = f'Opened {dut_file.name}'
        if opened_children:
            status_msg += ' and ' + ', '.join(opened_children)

    # ── redo netlist ─────────────────────────────────────────────────────────

    def _on_redo_netlist(self):
        """Re-run xschem to regenerate the SPICE netlist from the current schematic.

        Equivalent to closing the UI, editing the schematic, and restarting —
        but without closing the window.  Only meaningful in symbol mode.
        """
        if self._simulator_combo.currentText() in _DIGITAL_SIMS:
            self._on_redo_verilog_netlist()
            return

        from PySide6.QtWidgets import QMessageBox

        lib_paths = parse_xschem_lib_paths()
        sym_file  = find_symbol_file(self._sym_name, lib_paths)
        sch_file  = find_sch_for_sym(sym_file) if sym_file is not None else None
        if sch_file is None:
            sch_file = find_sch_in_library(self._sym_name, lib_paths)
        if sch_file is None:
            QMessageBox.critical(self._win, 'Schematic not found',
                f'Could not find {self._sym_name}.sym or {self._sym_name}.sch '
                f'in XSCHEM_LIBRARY_PATH.')
            return

        self._status.busy('regenerating_netlist')
        self._win.repaint()

        netlist_file = gen_spice_netlist(sch_file, self._proj_dir)
        if netlist_file is None:
            QMessageBox.critical(self._win, 'Netlist generation failed',
                f'xschem failed to generate a SPICE netlist for:\n{sch_file}')
            self._status.dialog('on_redo_netlist')
            return

        raw_text     = rd_file(str(netlist_file))
        # Keep **.subckt flat (ngspice treats it as a comment, so the circuit
        # elements are at the top level — OUTP/OUTN are reachable by save all).
        # Only fix sub-component model names on disk; apply fix_xschem_netlist
        # in-memory only so the parser can see real .subckt/.ends boundaries.
        disk_text    = fix_model_subckt_names(raw_text, lib_paths, self._sym_name)
        wrt_file(str(netlist_file), disk_text)
        netlist_text = fix_xschem_netlist(disk_text)

        rfsh_glbls()
        subckts_pre = parse_spice_subckts(netlist_text)
        pin_orders  = build_pin_order_cache(
            list(subckts_pre.keys()), self._sym_name, lib_paths
        )
        if self._sym_name in pin_orders:
            netlist_text = reorder_subckt_header(
                netlist_text, self._sym_name, pin_orders[self._sym_name]
            )

        subckts = parse_spice_subckts(netlist_text)
        if not subckts:
            QMessageBox.critical(self._win, 'Parse error',
                f'No .subckt definitions found in {netlist_file}')
            return

        top = build_hierarchy(subckts, self._sym_name)
        if top is None:
            top = next(iter(subckts.values()))
            build_hierarchy(subckts, top.name)

        self._root_key = 'xdut'
        self._hierarchy_kind = 'spice'
        self._spice_top = top
        self._verilog_top = None  # stale after a netlist reload; rebuilt on next Verilog switch
        self._hierarchy_combo.blockSignals(True)
        self._hierarchy_combo.setCurrentText('Spice')
        self._hierarchy_combo.blockSignals(False)
        init_node_states(top)
        glbls.Per = _per_from_params(self._params) or 1e-9  # restore after rfsh_glbls in init_node_states
        self._top = top
        self._prune_stale_probes()
        self._show_diagnostics(
            check_netlist_port_consistency(top) + check_saved_nodes(top)
        )

        # Refresh source specs: keep values for ports that still exist,
        # generate defaults for any newly added ports.
        _saved_sources = rd_yml(str(self._sources_path)) if self._sources_path.exists() else {}
        self._source_vals = {
            port: (
                self._source_vals[port]
                if port in self._source_vals
                else (
                    _saved_sources[port]
                    if isinstance(_saved_sources.get(port), dict)
                    else _suggest_source_spec(port, top.port_dirs.get(port, 'in'), self._params)
                )
            )
            for port in top.ports
        }

        self._populate_tree()
        self._reapply_probe_tree_marks()
        # the Nodes table too: it kept the old circuit's nodes (designer 2026-12-14, TST_INCA:
        # SB[15:0], COB0-3 added and not shown); the Verilog Redo got this on 2026-11-20
        cur = getattr(self, '_current_circuit', None)
        if cur:
            self._populate_node_table(cur if cur in _node_states else 'xdut')
        self._last_sync_time = time.time()
        self._save_netlist_deps_state()       # new child schematics join the stale check
        self._status.result('netlist_regenerated')

    def _gen_verilog_netlist_for_dut(self) -> Path | None:
        """Resolve this DUT's schematic and (re)generate its top-level Verilog netlist.

        Shared by Run Simulation and Edit Verilog (iVerilog / Swift mode). Shows an
        error dialog and returns None if the schematic can't be found or
        xschem fails.
        """
        from PySide6.QtWidgets import QMessageBox

        lib_paths = parse_xschem_lib_paths()
        sym_file  = find_symbol_file(self._sym_name, lib_paths)
        sch_file  = find_sch_for_sym(sym_file) if sym_file is not None else None
        if sch_file is None:
            sch_file = find_sch_in_library(self._sym_name, lib_paths)
        if sch_file is None:
            QMessageBox.critical(self._win, 'Schematic not found',
                f'Could not find {self._sym_name}.sym or {self._sym_name}.sch '
                f'in XSCHEM_LIBRARY_PATH.')
            return None

        self._status.busy('generating_verilog_netlist')
        self._win.repaint()

        verilog_dir  = self._proj_dir / 'verilog'
        verilog_file = gen_verilog_netlist(sch_file, verilog_dir)
        if verilog_file is None:
            QMessageBox.critical(self._win, 'Netlist generation failed',
                f'xschem failed to generate a Verilog netlist for:\n{sch_file}')
            self._status.dialog('gen_verilog_netlist_for_dut')
            return None
        # An instantiation whose own MODEL= names a model with other pins than its symbol's:
        # netlisted with the symbol's model, the run goes on, the designer is told how to fix
        # the schematic (designer, 2026-11-22).
        fixes = fix_instance_models(verilog_file)
        if fixes:
            cfg = rd_yml(str(_SIM_ERROR_YAML))
            from string import Template
            head = Template(cfg['model_fix_head']).substitute(module=verilog_file.stem)
            text = head + '\n' + '\n'.join(fixes)
            sim_log(self._proj_dir, 'MODEL FIX ' + text)
            print(f'[run_sim_ui] {text}')
            QMessageBox.warning(self._win, cfg['model_fix_title'], text)
        return verilog_file

    # ── memory limit (lib/mem_cap.py, docs/mem_cap.md) ───────────────────────
    def _memory_cap_dialog(self, what: str):
        """The explanation shown when a program, or the window itself, reached the limit: how to waive it."""
        print('[run_sim_ui] ' + mem_cap.message(self._sym_name, what))
        self._status.dialog('memory_cap', **mem_cap.values(self._sym_name, what))

    def _install_memory_cap(self):
        """Limit the window's own memory; an allocation beyond the limit raises MemoryError, which reaches
        sys.excepthook from any click, and is explained in the dialog instead of ending in the terminal only."""
        mem_cap.limit_self(self._sym_name)
        if os.environ.get('SIMLIB_NO_VIEWER'):      # automated runs: no dialogs
            return
        before = sys.excepthook

        def hook(kind, exc, tb):
            before(kind, exc, tb)
            if issubclass(kind, MemoryError):
                exc.__traceback__ = None            # frees what the failed step had loaded
                self._chngs_cache.clear()
                self._memory_cap_dialog('Loading the results into the main window')
        sys.excepthook = hook

    def _abort_dialog(self, title: str, text: str):
        """The dialog of an aborted digital simulation; text starts with where SimError.md is."""
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.critical(self._win, title, text)

    def _ensure_pipeline(self, verilog_file: Path, module_name: str, env: dict,
                         simulator: str | None = None) -> bool:
        """Run the Verilog → CircuitLib pipeline once if stale, then refresh the
        TB_<module>.v template if its embedded netlist snapshot has drifted from
        the current schematic (e.g. after an instance rename) -- via --ensure-tb.
        Leaves the specs file (Clock/Classifications/TimeSpcs/etc.) untouched,
        *unless* its classified ports no longer match the module's current I/O
        ports -- a schematic edit that added/removed/repurposed a port -- in
        which case the specs file is regenerated too, since a wrong port list
        invalidates the whole spec regardless of what else it contains.
        Returns True on success.
        """
        # the same command as _ensure_pipeline_core, run so the window stays responsive
        rc, _out, err = self._run_streaming(
            [_VENV_PYTHON, str(_GEN_VERILOG_TB_SCRIPT), str(verilog_file), '--ensure-tb'],
            cwd=str(_GEN_VERILOG_TB_DIR), env=env,
            label=f'Updating circuit model for {module_name}')
        ok, stderr_text = rc == 0, err.rstrip()
        if not ok:
            print(f'[run_sim_ui] pipeline ensure failed for {module_name} (exit {rc}):\n{stderr_text}')
            if simulator:      # a simulation run: aborted, explained in SimError.md
                path, head = write_sim_error('pipeline', module_name, simulator, self._proj_dir,
                                             details=stderr_text, netlist=verilog_file)
                self._abort_dialog('Circuit Model Update Failed',
                                   head + f'\n{stderr_text[:2000]}')
                return False
            self._status.dialog('ensure_pipeline', module_name=module_name)
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.critical(
                self._win, 'Circuit Model Update Failed',
                f'Failed to update circuit model for {module_name}:\n\n{stderr_text[:2000]}'
            )
            return False
        return True

    def _launch_review_dialog(self, verilog_file: Path, module_name: str, env: dict):
        """Open the Run Generated Settings review dialog without re-running the pipeline."""
        per_ps = round(glbls.Per * 1e12)
        proc = subprocess.Popen(
            [_VENV_PYTHON, str(_GEN_VERILOG_TB_SCRIPT), str(verilog_file),
             '--per', str(per_ps), '--review-only'],
            cwd=str(_GEN_VERILOG_TB_DIR), env=env,
        )
        proc.module_name = module_name
        self._review_dialog_procs.append(proc)
        if self._review_reap_timer is None:
            from PySide6.QtCore import QTimer
            self._review_reap_timer = QTimer(self._win)
            self._review_reap_timer.setInterval(500)
            self._review_reap_timer.timeout.connect(self._reap_review_dialogs)
        self._review_reap_timer.start()

    def _reap_review_dialogs(self):
        """Drop exited Edit Input Signals processes; when one exited with
        _EXIT_INPUTS_SAVED (Save Inputs there or in the Waveform Editor), bring
        the Main UI forward with Run Simulation focused, so Enter runs."""
        saved = None
        for proc in list(self._review_dialog_procs):
            if proc.poll() is None:
                continue
            self._review_dialog_procs.remove(proc)
            if proc.returncode == _EXIT_INPUTS_SAVED:
                saved = proc
        if not self._review_dialog_procs:
            self._review_reap_timer.stop()
        if saved is None:
            return
        self._win.showNormal()
        self._win.raise_()
        self._win.activateWindow()
        self._run_btn.setFocus()
        # GNOME's focus-stealing prevention can ignore activateWindow() from
        # a background app; the session is X11, so xdotool can force it.
        try:
            subprocess.Popen(['xdotool', 'windowactivate', str(int(self._win.winId()))],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except (FileNotFoundError, OSError):
            pass
        self._status.result('inputs_saved')

    def _on_run_verilog(self, simulator: str | None = None):
        """Run the Verilog testbench (_run_verilog_impl). A headless run
        (SIMLIB_NO_VIEWER: characterize_ff.py, run_record.py --check,
        sim_compare.py) that names a simulator puts parse_verilog.cfg's
        `simulator:` back once the run is started, so batch runs leave the
        designer's setting as it was; an interactive choice is kept, as
        before. Only gen_verilog_tb.py reads the setting, and it runs inside
        _run_verilog_impl, before the simulation process starts."""
        self._warn_if_ignored()
        old = _verilog_sim_viewer_config()[0]
        restore = (simulator is not None and simulator != old
                   and bool(os.environ.get('SIMLIB_NO_VIEWER')))
        try:
            self._run_verilog_impl(simulator)
        finally:
            if restore:
                _set_parse_verilog_simulator(old)

    def _run_verilog_impl(self, simulator: str | None = None):
        """Generate the Verilog netlist and run its testbench.

        The pipeline (parse_verilog → parse_ast → parse_mod → CircuitLib) is
        run at most once per schematic change thanks to the dependency manifest
        in Resources/CircuitLib/pipeline_deps.yml. The review dialog reuses the
        already-generated .unl/CircuitLib files via --review-only.

        Args:
            simulator: Optional override ('iVerilog' or 'Swift'). When None,
                       the value from parse_verilog.cfg is used (legacy behaviour
                       for the Edit-Verilog review dialog).
        """
        verilog_file = self._gen_verilog_netlist_for_dut()
        if verilog_file is None:
            path, _ = write_sim_error('netlist', self._sym_name, simulator or 'Verilog',
                                      self._proj_dir)
            self._status.ready()
            return

        module_name = verilog_file.stem
        cfg_sim, cfg_view = _verilog_sim_viewer_config()
        if simulator is None:
            simulator = cfg_sim
        else:
            # Keep the external gen_verilog_tb.py config aligned with the UI choice
            # so its review dialog and output paths match the selected simulator.
            _set_parse_verilog_simulator(simulator)
            cfg_sim, cfg_view = _verilog_sim_viewer_config()
        viewer = cfg_view
        env = dict(os.environ)
        env['PYTHONPATH'] = str(_GEN_VERILOG_TB_DIR) + (
            ':' + env['PYTHONPATH'] if 'PYTHONPATH' in env else '')

        # Keep child standard-cell sources / pipelines in sync with the top level
        # so simulation data reflects edits to nested library cells. Must run
        # BEFORE _ensure_pipeline: if the top-level netlist references a child
        # module that has never been split out of the aggregate library before
        # (e.g. a standard cell used in a Verilog-simulated testbench for the
        # first time), the top level's own parse_mod.py run needs that child
        # already resolvable via module_index -- otherwise it fails with
        # "<child> not in any verilog source directory" even though nothing
        # is actually wrong with the child cell itself.
        referenced = _verilog_module_refs(verilog_file)
        self._ensure_child_libraries(referenced, verilog_file, skip_if_unchanged=True)

        # Every cell at every depth must be described by a Verilog module: a cell placed in a
        # digital simulation is digital, and one with no module aborts the run, goes on the
        # needs-Verilog list and is explained in SimError.md (designer, 2026-11-19).
        sim_name = simulator or cfg_sim
        missing = missing_verilog_modules(verilog_file)
        if missing:
            listed = record_needs_verilog(missing, f'SimLib {module_name}')
            items = [f'{mod}: ' + ', '.join(paths[:5])
                     + (f' (+{len(paths) - 5} more)' if len(paths) > 5 else '')
                     for mod, paths in missing.items()]
            path, head = write_sim_error('missing_modules', module_name, sim_name, self._proj_dir,
                                         items=items, netlist=verilog_file,
                                         details=f'Added to {listed}' if listed else '')
            self._abort_dialog('Cells need Verilog modules', head +
                               '\nThese cells need Verilog module definitions:\n\n'
                               + '\n'.join(items[:15])
                               + (f'\n… {len(items) - 15} more (all in SimError.md)'
                                  if len(items) > 15 else ''))
            return

        if not self._ensure_pipeline(verilog_file, module_name, env, simulator=sim_name):
            return

        # iVerilog and Swift simulate digital cells only: an analog cell is a fatal error
        # (designer, 2026-11-18), never silently left out of the simulation or hierarchy.
        analog = analog_instances(module_name)
        if analog:
            path, head = write_sim_error('analog', module_name, sim_name, self._proj_dir,
                                         items=analog, netlist=verilog_file)
            self._abort_dialog('Analog cells in a digital simulation', head +
                               '\nThese instances are circuit="analog":\n\n'
                               + '\n'.join(analog[:15])
                               + (f'\n… {len(analog) - 15} more (all in SimError.md)'
                                  if len(analog) > 15 else ''))
            return

        # Rebuild the hierarchy now that child .mod files may have changed.
        domain_note = ''
        vtop = build_verilog_hierarchy(module_name)
        if vtop is not None:
            self._verilog_top = vtop
            self._top = vtop
            ns_status = init_node_states(vtop, root_key='vdut', kind='verilog')
            self._populate_tree()
            self._reapply_probe_tree_marks()
            # init_node_states() can silently reset/rewrite Save+Display state
            # for any instance whose (inst_path, node) keys no longer match what
            # was persisted (e.g. right after an instance rename) -- without this,
            # the Nodes table on the right keeps showing whatever checkboxes were
            # rendered before this rebuild, which can now be stale relative to the
            # real _node_states the Display button actually reads from.
            if getattr(self, '_current_circuit', None):
                self._populate_node_table(self._current_circuit)
            # Surface a reset to the user instead of leaving it as a terminal-only
            # print -- switching to the Verilog domain (or a hierarchy rebuild that
            # shifted node identities) silently drops back to defaults (top-level
            # ports only), which otherwise looks exactly like lost selections.
            if ns_status['first_init']:
                domain_note = ('Verilog display selections reset to defaults '
                                '(top-level ports only) — ')
            elif ns_status['dropped']:
                domain_note = (f'{ns_status["dropped"]} Verilog node selection(s) '
                                'reset to defaults — ')

        specs_path = _ensure_specs_file(module_name, simulator)
        if not specs_path.exists():
            # First run or deleted specs: open the review dialog so the user can
            # classify ports and Generate the TB template. Without the generated
            # specs + TB file, makeTB.py cannot run.
            if domain_note:
                self._status.ready()
            self._launch_review_dialog(verilog_file, module_name, env)
            return

        # Fold the currently-checked Display nodes into the saved selection so
        # the run (and the subsequent viewer) uses the live UI state, even if
        # the user pressed Run Simulation without first pressing Display/Save.
        self._save_verilog_display_selection()

        if self._verilog_sim_proc is not None and self._verilog_sim_proc.poll() is None:
            self._status.refusal('verilog_sim_running')
            return

        if simulator == 'Swift':
            swift = _swift_paths()
            cmd = [swift['sim_runner'], module_name, str(_SWIFT_CFG_PATH),
                   '--spec', str(specs_path)]
            sim_label = 'Swift'
            save_list = self._swift_save_list(module_name, specs_path)
            if save_list is not None:
                cmd += ['--save-list', str(save_list)]
            # Swift can't swap cells: the power_models.yml cells' E_* events
            # are synthesized from the dump afterwards (_load_digital_chngs).
            swap, _ = self._swapped_power_model_cells(module_name)
            if swap:
                sim_label = f'Swift (power models: {", ".join(map(str, swap))})'
        else:
            cmd = [_VENV_PYTHON, str(_MAKE_TB_SCRIPT), module_name]
            sim_label = 'iVerilog'
            # Cells listed in <proj>/power_models.yml (swap: [FADDR_3X2, ...]) run
            # as their transition-class power models (docs/Verilog_Power_Estimate.md).
            swap, _ = self._swapped_power_model_cells(module_name, iverilog=True)
            if swap:
                cmd += ['--power-models', ','.join(str(m) for m in swap)]
                sim_label = f'iVerilog (power models: {", ".join(map(str, swap))})'
            # What goes into the VCD, and how big it will be (designer, 2026-12-07).
            only_shown = self._save_only_shown_enabled()
            dump, bits = self._iverilog_dump_plan(module_name, only_shown)
            periods = _specs_periods(specs_path)
            shown = self._shown_bits(module_name) if _vcd_filter_built() else None
            est = self._estimate_dump(bits, periods, shown)
            if est is not None:
                print(f'[run_sim_ui] waveform file estimate: {_fmt_bytes(est["bytes"])} '
                      f'({bits:,} bits x {periods:g} periods x {est["factor"]:.2f} B), '
                      f'viewer memory {_fmt_bytes(est["ram"])}')
            while est is not None and est['ram'] > _VCD_NOTICE_BYTES:
                choice = self._dump_notice(est, only_shown)
                if choice == 'cancel':
                    self._status.ready()
                    return
                if choice == 'run':
                    break
                self._save_all_cb.setChecked(False)            # also saves save_prefs.yml
                only_shown = True
                dump, bits = self._iverilog_dump_plan(module_name, True)
                est = self._estimate_dump(bits, periods, shown)       # still large: asked again
            if dump:
                cmd += ['--dump', ','.join(dump)]
                sim_label += f' (saving {len(dump)} displayed/probed scope(s) and node(s))'
            count_args = self._count_power_args(module_name)
            if count_args:
                cmd += count_args
                sim_label += ' (power counted during the run)'
            dump_bits, dump_periods = bits, periods

        # The run's yml file, <project>/sim_runs/<date>_<time>_Swift.yml (makeTB.py writes the one of an iVerilog run).
        record = (run_yml.start_swift(self._proj_dir, module_name, specs_path, swift['sim_runner'], save_list, swap)
                  if simulator == 'Swift' else None)
        # The output still goes to the terminal, and is kept for SimError.md if the run fails.
        mem_cap.limit_self(self._sym_name)          # memory_cap.yaml may have changed since the last run
        cap = mem_cap.wrap(cmd, self._sym_name,
                           f'The {"Swift" if sim_label.startswith("Swift") else "iVerilog"} simulation')
        proc = subprocess.Popen(cap.cmd, cwd=str(_GEN_VERILOG_TB_DIR), env=env, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, bufsize=1)
        proc.cap = cap
        proc.run_yml = record
        proc.out_lines = []

        def _tee(p=proc):
            for line in p.stdout:
                print(line, end='')
                p.out_lines.append(line)
        threading.Thread(target=_tee, daemon=True).start()
        sim_log(self._proj_dir, f'START {sim_label} {module_name}: {" ".join(map(str, cmd))}')
        proc.start_time = time.perf_counter()
        proc.start_cpu = _children_cpu()
        proc.dump_bits = locals().get('dump_bits')
        proc.dump_periods = locals().get('dump_periods')
        self._verilog_sim_proc = proc
        if sim_label.startswith('Swift'):
            self._status.busy('run_swift')
        else:
            self._status.busy('run_iverilog')
            if dump_periods:            # how far the run is, from the waveform file it writes (in periods)
                stem = str(_VERILOG_SIM_DIR / f'{module_name.lower()}_tb')
                per_ps = float(dict((rd_yml(str(specs_path)) or {}).get('Constants') or {}).get('PER', 0) or 0)
                if per_ps > 0:
                    proc.progress = VcdProgress([stem + '.keep.vcd', stem + '.vcd'], dump_periods * per_ps)
                    proc.per_ps = per_ps
        self._await_verilog_sim(proc, module_name, specs_path, simulator=simulator)

    def _await_verilog_sim(self, proc, module_name: str, specs_path: Path,
                           simulator: str):
        """Poll a detached makeTB.py run and open the viewer once it finishes.

        makeTB.py runs the iverilog simulation synchronously inside its own
        process (os.system at the end of its main()), so completion can only
        be observed by polling -- mirrors gen_verilog_tb.py's own _sim_timer
        (same 250ms cadence).
        """
        from PySide6.QtCore import QTimer

        timer = QTimer(self._win)
        timer.setInterval(250)
        timer.timeout.connect(
            lambda: self._poll_verilog_sim(timer, proc, module_name, specs_path,
                                           simulator)
        )
        timer.start()
        self._verilog_sim_timer = timer

    def _poll_verilog_sim(self, timer, proc, module_name: str, specs_path: Path,
                          simulator: str):
        if proc.poll() is None:
            prog = getattr(proc, 'progress', None)
            ps = prog.update() if prog is not None else None
            if ps and self._status.is_busy_with('run_iverilog'):
                left = prog.left_s()
                est = None if left is None else time.perf_counter() - proc.start_time + left
                self._status.busy('run_iverilog', est_s=est, text_key='run_iverilog_at',
                                  n=f'{ps / proc.per_ps:.0f}', periods=f'{proc.dump_periods:g}')
            self._status.keep_alive()
            return
        timer.stop()
        self._verilog_sim_timer = None
        run_yml.finish(proc.run_yml, proc.returncode == 0)
        # Polled every 250 ms, so the wall time is good to about 0.25 s.
        _report_sim_wall_time(simulator, module_name,
                              time.perf_counter() - proc.start_time,
                              cpu=_children_cpu() - proc.start_cpu)
        if proc.cap.tripped(proc.returncode):
            sim_log(self._proj_dir, f'STOPPED {simulator} {module_name}: memory limit')
            self._memory_cap_dialog(proc.cap.what)
            return
        if proc.returncode != 0:
            lines = getattr(proc, 'out_lines', [])
            errs = [l.rstrip() for l in lines if re.search(r'error|fatal|syntax', l, re.I)][:20]
            errs = locate_verilog_errors(errs)    # module, instance, path and schematic of each
            path, head = write_sim_error('run_failed', module_name, simulator, self._proj_dir,
                                         items=errs or [f'exit status {proc.returncode}'],
                                         details=''.join(lines[-300:]))
            self._abort_dialog(f'{simulator} run failed', head + '\n' + '\n'.join(errs[:15]))
            return
        sim_log(self._proj_dir, f'DONE {simulator} {module_name}')
        vcd = _VERILOG_SIM_DIR / f'{module_name.lower()}_tb.vcd'
        if simulator != 'Swift' and getattr(proc, 'dump_bits', None) and \
                getattr(proc, 'dump_periods', None) and vcd.exists():
            try:
                wrt_yml(str(self._dump_size_record()),
                        {'bits': int(proc.dump_bits), 'periods': float(proc.dump_periods),
                         'bytes': vcd.stat().st_size,
                         'when': time.strftime('%Y-%m-%d %H:%M')})
            except Exception as exc:
                print(f'[run_sim_ui] could not save dump_size.yml: {exc}')
        self._last_verilog_module = module_name
        self._last_verilog_simulator = simulator
        self._last_verilog_specs_path = specs_path
        self._open_verilog_viewer(module_name, specs_path, simulator=simulator)

    def _read_bus_label_warnings(self, module_name: str) -> list:
        """Read the sidecar gen_verilog_tb.py's write_tb_file() (re)writes on
        every TB regeneration -- see bus_label_check.py. Empty list both when
        the schematic is clean and when no TB has been built yet."""
        path = _VERILOG_SIM_DIR / f'TB_{module_name}.v.bus_label_warnings.yml'
        if not path.exists():
            return []
        return rd_yml(str(path)) or []

    def _maybe_warn_waveform_issues(self, module_name: str, bus_label_hits: list,
                                    stuck_lines: list, compile_lines: list | None = None,
                                    missing_lines: list | None = None):
        """Surface schematic-wiring / dead-signal problems in a dialog that
        can't be scrolled past, instead of only a stderr print buried in the
        terminal log (both checks already run unconditionally -- this just
        makes their findings visible). compile_lines: iverilog's compile
        warnings (lib/iverilog_log.py), listed first: a port width mismatch
        makes a bus wrong without making it X/Z (designer, 2026-11-14)."""
        compile_lines = compile_lines or []
        missing_lines = missing_lines or []
        if (not bus_label_hits and not stuck_lines and not compile_lines
                and not missing_lines):
            return
        from PySide6.QtWidgets import QMessageBox
        sections = []
        if compile_lines:
            sections.append(
                'iverilog compile warnings — a port given a wider or narrower bus '
                'connects only some bits (the rest are cut off or padded with 0):\n'
                + '\n'.join(f'  {ln}' for ln in compile_lines)
            )
        if bus_label_hits:
            lines = [
                f'  {h["file"]}:{h["line"]}  {h["bad_label"]} → should be '
                f'{h["suggested_label"]}'
                for h in bus_label_hits
            ]
            sections.append(
                'Schematic net-label typo — a bus wired with "[MSB..LSB]" instead '
                'of "[MSB:LSB]" creates a silently disconnected, permanently x/z '
                'net (no elaboration error):\n' + '\n'.join(lines)
            )
        if missing_lines:
            # Selected in the Nodes table but not in the simulation output, so
            # not shown (designer, 2026-11-22).
            sections.append(
                'Selected signal(s) not in the simulation output, so not shown:\n'
                + '\n'.join(missing_lines))
        if stuck_lines:
            sections.append(
                'Signal(s) that end the run at x/z — shown in the Waveform Viewer '
                '(X red, Z yellow):\n' + '\n'.join(stuck_lines)
            )
        QMessageBox.warning(
            self._win, f'Waveform data warnings — {module_name}',
            '\n\n'.join(sections),
        )

    def _open_verilog_viewer(self, module_name: str, specs_path: Path,
                             simulator: str | None = None):
        """Open the viewer configured in parse_verilog.cfg for the fresh results.

        Mirrors gen_verilog_tb.py's on_view_sim() dispatch (Native / Swift /
        GtkWave, cross-checked against which simulator actually ran) so Run
        Simulation shows results the same way the review dialog's manual
        "View Sim" button does -- without requiring that dialog to be open.
        """
        cfg_sim, viewer = _verilog_sim_viewer_config()
        if simulator is None:
            simulator = cfg_sim

        bus_label_hits = self._read_bus_label_warnings(module_name)
        compile_lines = (compile_warnings(_VERILOG_SIM_DIR, module_name)
                         if simulator != 'Swift' else [])

        if viewer == 'Swift':
            self._maybe_warn_waveform_issues(module_name, bus_label_hits, [], compile_lines)
            self._open_swift_viewer(module_name, specs_path, simulator)
            return

        if viewer != 'Native':
            # GtkWave (moved here from Edit Input Signals' removed View Sim).
            if simulator == 'Swift':
                self._status.dialog('open_verilog_viewer')
                return
            self._maybe_warn_waveform_issues(module_name, bus_label_hits, [], compile_lines)
            fst = _VERILOG_SIM_DIR / f'{module_name.lower()}_tb.fst'
            gtkw = fst.with_suffix('.gtkw')
            cmd = ['gtkwave'] + (['-a', str(gtkw)] if gtkw.exists() else []) + [str(fst)]
            try:
                subprocess.Popen(cmd)
            except FileNotFoundError:
                self._status.refusal('open_verilog_viewer_2')
            return

        # Native viewer: convert this simulator's raw output to dat_files.yml,
        # then launch wave_view.py --data-dir <dat_dir> -- same viewer either way,
        # so Swift and iVerilog runs look identical (only the conversion source
        # differs: a VCD for iVerilog, Swift's own Map/Chngs dump for Swift).
        sel_path = self._proj_dir / 'verilog_display_nodes.yml'
        selected_signals = rd_yml(str(sel_path)) if sel_path.exists() else None

        # One folder per kind of simulator: in a shared one Swift overwrote iVerilog's signal files and was
        # compared with iVerilog's record, a false "out of date" warning (designer 2026-12-17, TST_CORDIC4).
        suffix = '_swift' if simulator == 'Swift' else '_arch' if simulator in _ARCH_SIMS else ''
        dat_dir = _NATIVE_VIEWER_DATA_DIR / (module_name + suffix)
        stuck_lines: list = []
        # The open viewer shows the previous data, about to be rebuilt; a new viewer opens below.
        # Close it first: otherwise it warns "waveforms may be out of date" while this converts, and
        # it covers this window's own warning dialog (missing or stuck signals), which waits for OK
        # before the new viewer opens (designer 2026-12-13, TST_INC16).
        self._retire_verilog_viewer()
        try:
            tb_dir = str(_GEN_VERILOG_TB_DIR)
            if tb_dir not in sys.path:
                sys.path.insert(0, tb_dir)

            if simulator == 'Swift':
                swift = _swift_paths()
                import swift_to_dat_files
                swift_to_dat_files.convert(
                    swift['dump_dir'], module_name, str(specs_path), str(dat_dir),
                    selected_signals=selected_signals or None,
                )
                # Swift's dump format has no x/z concept -- every node always
                # has a concrete value -- so there's no equivalent stuck-signal
                # check to run here.
            else:
                vcd_path = _VERILOG_SIM_DIR / (f'{module_name.lower()}_arch.vcd' if simulator in _ARCH_SIMS
                                               else f'{module_name.lower()}_tb.vcd')
                if not vcd_path.exists():
                    # makeTB.py exits 0 even when iverilog fails: its log says why
                    ilog = _VERILOG_SIM_DIR / f'{module_name.lower()}_tb.iverilog.log'
                    text = ilog.read_text(errors='replace') if ilog.exists() else ''
                    errs = [l.strip() for l in text.splitlines()
                            if re.search(r'\berror\b|syntax|not found|fatal', l, re.I)][:20]
                    path, head = write_sim_error(
                        'no_vcd', module_name, simulator, self._proj_dir,
                        items=errs + [f'expected {vcd_path}', f'iverilog log: {ilog}'],
                        details=text[-6000:])
                    self._abort_dialog('No waveform file', head + '\n' + '\n'.join(errs[:10]))
                    return
                import vcd_to_dat_files
                if vcd_to_dat_files.covers(vcd_path, specs_path, dat_dir, selected_signals or None):
                    # Every selected signal was converted since the run: only the viewer's
                    # signal list is rewritten (designer, 2026-12-07).
                    _yml, stuck_lines = vcd_to_dat_files.select(str(dat_dir),
                                                                selected_signals or None)
                else:
                    # In a worker process: a 342 MB VCD took 117 s and froze the window
                    # (TST_FILTER_3F, 2026-12-07); now the status line counts down instead.
                    if getattr(self, '_converting_vcd', False):
                        # a newer run ended (or Display) meanwhile: shown when this conversion ends. It was
                        # ignored, so the viewer opened with the older run and a warning (designer 2026-12-17)
                        self._viewer_next = (module_name, specs_path, simulator)
                        print('[run_sim_ui] waveforms are still being converted; the newest run is opened next')
                        return
                    size = vcd_path.stat().st_size
                    rate = (_VCD_FILTER_BYTES_PER_S if vcd_to_dat_files.filter_built()
                            else _VCD_CONVERT_BYTES_PER_S)
                    self._converting_vcd = True
                    try:
                        res = self._run_in_worker(
                            lambda: _convert_vcd_in_process(vcd_path, specs_path, dat_dir,
                                                            selected_signals, self._sym_name),
                            'converting_vcd', est_s=size / rate,
                            size=_fmt_bytes(size))
                    finally:
                        self._converting_vcd = False
                        nxt, self._viewer_next = getattr(self, '_viewer_next', None), None
                    if nxt:
                        return self._open_verilog_viewer(*nxt)
                    stuck_lines = res['stuck']
                    vcd_to_dat_files.MISSING_SELECTED = res['missing']   # read below
        except mem_cap.CapExceeded as exc:
            self._memory_cap_dialog(exc.what)
            return
        except MemoryError:
            raise                               # _install_memory_cap's dialog
        except Exception as exc:
            import traceback
            print(f'[run_sim_ui] {simulator} -> dat_files conversion error: {exc}')
            path, head = write_sim_error('conversion', module_name, simulator, self._proj_dir,
                                         items=[str(exc)], details=traceback.format_exc())
            self._abort_dialog('Waveform conversion failed', head + f'\n{exc}')
            return

        missing_lines: list = []
        not_recorded: list = []         # told on the status line, not in the dialog
        if simulator == 'Swift':
            missing_lines = [f'  {n}' for n in self._swift_unsaved(
                module_name, swift['dump_dir'], [str(n) for n in selected_signals or []])]
            if missing_lines:
                missing_lines.append('  (drawn as a constant: the run did not save them; run the simulation again)')
            stop, cut = self._swift_cut_short(module_name, swift['dump_dir'], [str(n) for n in selected_signals or []])
            if cut:
                missing_lines += [f'  {n}' for n in cut if f'  {n}' not in missing_lines]
                missing_lines.append(f'  (saved only up to period {stop}, flat after it: the limit on saved changes, '
                                     'maxSavedChngs in TwosCmplt Config.yaml, was reached; nodes displayed before '
                                     'the run are saved to its end)')
        else:
            import vcd_to_dat_files
            not_recorded = list(getattr(vcd_to_dat_files, 'MISSING_SELECTED', []))
            # A VCD older than the netlist shows an earlier design (TST_COEFF_MLTPLY,
            # 2026-11-22: VCD of 11-20, DVD added 11-22) -- say so (designer).
            netlist_v = _VERILOG_LIB_DIR / f'{module_name}.v'
            try:
                if netlist_v.exists() and vcd_path.stat().st_mtime < netlist_v.stat().st_mtime:
                    from datetime import datetime as _dt
                    _f = lambda q: _dt.fromtimestamp(q.stat().st_mtime).strftime('%Y-%m-%d %H:%M')
                    missing_lines = [f'  {n}' for n in not_recorded]
                    not_recorded = []
                    missing_lines.insert(0,
                        f'  (the simulation output {vcd_path.name}, {_f(vcd_path)}, is older than the '
                        f'netlist {netlist_v.name}, {_f(netlist_v)}: run the simulation again)')
            except OSError:
                pass
        self._maybe_warn_waveform_issues(module_name, bus_label_hits, stuck_lines,
                                         compile_lines, missing_lines)

        self._launch_verilog_viewer_proc(
            [_VENV_PYTHON, str(_WAVE_VIEW_SCRIPT), '--data-dir', str(dat_dir)],
            f'Done — Waveform Viewer opened ({module_name})',
        )
        if not_recorded:                # after the launch, whose own message would replace it
            self._tell_not_recorded(not_recorded, module_name, simulator)

    def _tell_not_recorded(self, names: list, module_name: str, simulator: str):
        """One status line for the displayed signals this run did not record. It was a dialog to close
        at every refresh of the viewer, with nothing for the designer to do (designer, 2026-12-22)."""
        arch = simulator in _ARCH_SIMS
        sim = 'Arch Sim' if arch else simulator
        print(f'[run_sim_ui] not recorded by {sim}, so not shown: {", ".join(names)}')
        key = 'not_recorded'
        if arch and _vcd_records(_VERILOG_SIM_DIR / f'{module_name.lower()}_tb.vcd', names):
            key = 'not_recorded_iverilog'
        short = _name_ranges([n.split('.', 2)[-1] for n in names])
        if len(self._status.text(key, sim=sim, signals=short)) > MAX_CHARS:
            short = f'{len(names)} displayed signal(s)'
        self._status.refusal(key, sim=sim, signals=short)

    def _open_swift_viewer(self, module_name: str, specs_path: Path, simulator: str):
        """Open Swift's own wave_display.py viewer (viewer: Swift in parse_verilog.cfg).

        Mirrors gen_verilog_tb.py's on_view_sim() Swift-viewer branch: if the
        simulator was also Swift, its Map/Chngs output is already in the
        format wave_display.py reads, so it's opened directly; if the
        simulator was iVerilog, the VCD is first converted via vcd2swift.
        """
        swift = _swift_paths()

        if simulator == 'Swift':
            cmd = [_VENV_PYTHON, str(_WAVE_DISPLAY_PY), module_name,
                   '--config', str(_SWIFT_CFG_PATH), '--spec', str(specs_path)]
        else:
            vcd_path = _VERILOG_SIM_DIR / f'{module_name.lower()}_tb.vcd'
            if not vcd_path.exists():
                path, head = write_sim_error('no_vcd', module_name, simulator, self._proj_dir,
                                             items=[f'expected {vcd_path}'])
                self._abort_dialog('No waveform file', head)
                return

            specs_dict = rd_yml(str(specs_path)) or {}
            per_val = 1000.0
            constants = specs_dict.get('Constants')
            if isinstance(constants, dict):
                per_val = float(constants.get('PER', per_val))
            else:
                for item in constants or []:
                    if isinstance(item, (list, tuple)) and len(item) == 2 and str(item[0]) == 'PER':
                        per_val = float(item[1])
                        break

            circuit_name = f'TB_{module_name}'
            try:
                vcd2swift = _import_vcd2swift()
                t0, c0 = time.perf_counter(), time.process_time()
                vcd2swift.convert(
                    str(vcd_path), module_name, circuit_name,
                    swift['dump_dir'], per_val, specs_lib=swift['iverilog_specs'],
                )
                _report_sim_wall_time('iVerilog-VCD-convert', module_name,
                                      time.perf_counter() - t0,
                                      cpu=time.process_time() - c0)
            except Exception as exc:
                self._status.dialog('open_swift_viewer', exc=exc)
                print(f'[run_sim_ui] vcd2swift error: {exc}')
                traceback.print_exc()
                return

            iverilog_spec = str(Path(swift['iverilog_specs']) / f'{circuit_name}.yml')
            cmd = [_VENV_PYTHON, str(_WAVE_DISPLAY_PY), circuit_name,
                   '--config', str(_SWIFT_IVERILOG_CFG), '--spec', iverilog_spec]

        self._launch_verilog_viewer_proc(
            cmd, f'Done — Swift Waveform Viewer opened ({module_name})',
        )

    def _retire_verilog_viewer(self):
        """Close the open Verilog-simulator viewer before its data are replaced by a new run's.
        It is forgotten first, so its exit does not close the main window (_poll_verilog_viewer)."""
        old = self._verilog_viewer_proc
        if old is not None and old.poll() is None:
            self._verilog_viewer_proc = None
            old.terminate()

    def _launch_verilog_viewer_proc(self, cmd: list, done_message: str):
        if os.environ.get('SIMLIB_NO_VIEWER'):      # automated characterization
            self._status.result('done_viewer_disabled')
            return
        if self._verilog_viewer_proc is not None and self._verilog_viewer_proc.poll() is None:
            self._verilog_viewer_proc.terminate()
        # stdout to /dev/null: the viewer must never hold a caller's stdout pipe.
        cap = mem_cap.wrap(cmd, self._sym_name, 'The Waveform Viewer')
        self._verilog_viewer_proc = subprocess.Popen(cap.cmd, cwd=str(_GEN_VERILOG_TB_DIR),
                                                     stdout=subprocess.DEVNULL)
        self._verilog_viewer_proc.cap = cap
        self._watch_verilog_viewer(self._verilog_viewer_proc)
        self._status.result('done')

    def _watch_verilog_viewer(self, proc):
        """Poll the Verilog-simulator viewer subprocess and forget it when it exits. Closing the
        viewer leaves the main UI open (designer 2026-12-13: it used to close it too, so a
        circuit could not be changed and rerun without restarting the UI). The viewer is a separate
        OS process, so polling is the only way to see it close.
        """
        from PySide6.QtCore import QTimer

        timer = QTimer(self._win)
        timer.setInterval(400)
        timer.timeout.connect(lambda: self._poll_verilog_viewer(timer, proc))
        timer.start()
        self._verilog_viewer_watch_timer = timer

    def _poll_verilog_viewer(self, timer, proc):
        if proc.poll() is None:
            return
        timer.stop()
        if self._verilog_viewer_watch_timer is timer:
            self._verilog_viewer_watch_timer = None
        if proc is self._verilog_viewer_proc:     # not one already replaced by a newer viewer
            self._verilog_viewer_proc = None
        if proc.cap.tripped(proc.returncode):
            self._memory_cap_dialog(proc.cap.what)

    def _on_edit_verilog(self):
        """Open the Run Generated Settings review dialog on demand (Ctrl+V).

        The pipeline is refreshed only if the dependency manifest says it is
        stale; otherwise the existing .unl/CircuitLib files are reused.
        """
        verilog_file = self._gen_verilog_netlist_for_dut()
        if verilog_file is None:
            return

        module_name = verilog_file.stem
        env = dict(os.environ)
        env['PYTHONPATH'] = str(_GEN_VERILOG_TB_DIR) + (
            ':' + env['PYTHONPATH'] if 'PYTHONPATH' in env else '')

        # See _on_run_verilog for why this must run before _ensure_pipeline:
        # a child module referenced for the first time needs to already be
        # split out of the aggregate library and indexed, or the top-level
        # parse_mod.py run fails trying to resolve it.
        referenced = _verilog_module_refs(verilog_file)
        self._ensure_child_libraries(referenced, verilog_file)

        if not self._ensure_pipeline(verilog_file, module_name, env):
            return

        cfg_sim, _ = _verilog_sim_viewer_config()
        _ensure_specs_file(module_name, cfg_sim)
        self._launch_review_dialog(verilog_file, module_name, env)

    def _ensure_child_libraries(self, referenced: set[str],
                                verilog_file: Path | None = None,
                                skip_if_unchanged: bool = False) -> None:
        """Re-split the aggregate library and run the pipeline for referenced
        children. See module-level _sync_child_verilog_libraries() for the
        full explanation. Runs it in a separate Python process (designer,
        2026-11-20: Redo Netlist froze the window while 55 models were rebuilt),
        so the window stays responsive and the status bar shows its progress;
        a separate process, not a thread, because the function swaps the `lib`
        package in sys.modules while it runs.

        skip_if_unchanged (Run Simulation, designer 2026-11-28): skip the ~5 s
        update when child_lib_fingerprint() -- the netlist's content and the
        size/mtime of every input file -- equals the one taken after the last
        successful update of this netlist in this window.
        """
        from lib.verilog_flow import child_lib_fingerprint
        key = str(verilog_file or '')
        stamps = self.__dict__.setdefault('_child_lib_stamps', {})
        if skip_if_unchanged and verilog_file is not None:
            fp = child_lib_fingerprint(verilog_file)
            if fp and stamps.get(key) == fp:
                print('[run_sim_ui] cell models: nothing changed since the last update -- skipped')
                return
        code = ('import sys, json; from pathlib import Path; '
                'from lib.verilog_flow import _sync_child_verilog_libraries as f; '
                'f(set(json.loads(sys.argv[1])), Path(sys.argv[2]) if sys.argv[2] else None)')
        rc, _out, err = self._run_streaming(
            [_VENV_PYTHON, '-c', code, json.dumps(sorted(referenced)), str(verilog_file or '')],
            cwd=str(_SCRIPT_DIR), label='Updating cell models')
        if rc != 0:
            stamps.pop(key, None)
            print(f'[run_sim_ui] child library update failed (exit {rc}):\n{err[-2000:]}')
        elif verilog_file is not None:
            stamps[key] = child_lib_fingerprint(verilog_file)

    def _run_streaming(self, cmd: list[str], cwd: str, label: str,
                       env: dict | None = None) -> tuple[int, str, str]:
        """Run cmd as a separate process while the window stays responsive: its controls
        are disabled, the status bar shows progress parsed from the verilogParse lines it
        prints ('[module_index] N module(s) not clean:', '... Updating X...', 'parse_ast
        (X.ast)...'), and every line is echoed to the terminal as before.
        Returns (exit code, stdout, stderr)."""
        import threading
        from PySide6.QtCore import Qt as _Qt
        from PySide6.QtWidgets import QApplication
        state = {'total': 0, 'done': 0, 'cell': '', 'step': ''}
        out_lines: list[str] = []
        err_lines: list[str] = []
        re_total = re.compile(r'\[module_index\] (\d+) module\(s\) not clean:')
        re_upd = re.compile(r'\[module_index\] Updating (\S+?)\.\.\.')
        re_step = re.compile(r'\[(?:module_index|gen_verilog_tb)\] (parse_\w+)\s*\(([^)]*)\)\.\.\.')

        def read_out(stream):
            for line in stream:
                out_lines.append(line)
                print(line, end='', flush=True)
                if (m := re_total.search(line)):
                    state['total'] += int(m.group(1))
                elif (m := re_upd.search(line)):
                    state['done'] += 1
                    state['cell'] = m.group(1)
                    state['step'] = ''
                elif (m := re_step.search(line)):
                    state['step'] = f'{m.group(1)} {m.group(2)}'

        def read_err(stream):
            for line in stream:
                err_lines.append(line)
                print(line, end='', file=sys.stderr, flush=True)

        proc = subprocess.Popen(cmd, cwd=cwd, env=env, text=True, bufsize=1,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        threads = [threading.Thread(target=read_out, args=(proc.stdout,), daemon=True),
                   threading.Thread(target=read_err, args=(proc.stderr,), daemon=True)]
        for t in threads:
            t.start()
        app = QApplication.instance()
        win = getattr(self, '_win', None)       # also runs while the window is being built
        widgets = [w for w in ((win.centralWidget(), win.menuBar()) if win is not None else ())
                   if w is not None]
        for w in widgets:
            w.setEnabled(False)
        QApplication.setOverrideCursor(_Qt.BusyCursor)
        t0 = time.time()
        try:
            while proc.poll() is None or any(t.is_alive() for t in threads):
                for t in threads:
                    t.join(0.05)
                total = max(state['total'], state['done'])
                if getattr(self, '_status', None) is not None:
                    if total:
                        self._status.busy('updating_models', done=state['done'], total=total,
                                          label=label, n_done=state['done'], n_total=total)
                    else:
                        self._status.busy('updating_models_start', label=label)
                if app is not None:
                    app.processEvents()
        finally:
            QApplication.restoreOverrideCursor()
            for w in widgets:
                w.setEnabled(True)
            if getattr(self, '_status', None) is not None:
                self._status.ready()
        return proc.returncode, ''.join(out_lines), ''.join(err_lines)

    def _ensure_verilog_hierarchy_fresh(self) -> 'SubcktInfo | None':
        """Regenerate the netlist and rebuild the Verilog hierarchy from scratch.

        This is the "make sure everything reflects the current schematic"
        sequence Redo Netlist runs: regenerate the top-level DUT Verilog via
        xschem, sync/split child standard-cell libraries so every referenced
        module (including ones xschem inlines for the first time via
        verilog_netlist=true) is resolvable, run the verilogParse pipeline,
        then rebuild the hierarchy tree from the fresh .mod files.

        Factored out of _on_redo_verilog_netlist so _on_hierarchy_combo_changed
        can run the same full check the first time Verilog hierarchy is
        requested in a session -- otherwise that path only ever reads whatever
        .mod files happen to already be on disk, which can be stale (e.g.
        right after a schematic edit) until the user manually clicks Redo
        Netlist.

        Returns the rebuilt SubcktInfo, or None if netlist/pipeline generation
        failed (caller decides how to report that).
        """
        verilog_file = self._gen_verilog_netlist_for_dut()
        if verilog_file is None:
            return None

        module_name = verilog_file.stem
        env = dict(os.environ)
        env['PYTHONPATH'] = str(_GEN_VERILOG_TB_DIR) + (
            ':' + env['PYTHONPATH'] if 'PYTHONPATH' in env else '')

        self._status.busy('updating_circuit_model')
        self._win.repaint()

        # xschem regenerates child-module .v files in ver_lib as a side effect
        # of netlisting the top level.  Re-split the aggregate standard-cell
        # library (diglib28_vl.v) and ensure the pipeline is up to date for every
        # referenced child module, so edits to nested schematics / library cells
        # are reflected in both the hierarchy tree and the simulation data.
        #
        # Must run BEFORE the top-level pipeline: a child referenced for the
        # first time has to already be split out and indexed, or parse_mod.py
        # fails trying to resolve it while processing the top-level module.
        referenced = _verilog_module_refs(verilog_file)
        self._ensure_child_libraries(referenced, verilog_file)

        if not self._ensure_pipeline(verilog_file, module_name, env):
            return None

        return build_verilog_hierarchy(module_name)

    def _on_redo_verilog_netlist(self):
        """Re-run xschem to regenerate the Verilog netlist (iVerilog / Swift mode).

        The Verilog-simulator equivalent of _on_redo_netlist.  Regenerates the
        top-level DUT Verilog, then ensures the verilogParse pipeline is up to
        date for the DUT and for every module it instantiates, so edits to
        nested schematics are reflected.  Finally rebuilds the Verilog
        hierarchy tree.
        """
        vtop = self._ensure_verilog_hierarchy_fresh()
        if vtop is None:
            return

        self._verilog_top = vtop
        self._top = vtop
        init_node_states(vtop, root_key='vdut', kind='verilog')
        self._prune_stale_probes()
        self._populate_tree()
        self._reapply_probe_tree_marks()
        # the Nodes table too: it kept the old nodes (RG_23 after its pin was deleted,
        # 2026-11-20) until a simulation was run
        if getattr(self, '_current_circuit', None):
            self._populate_node_table(self._current_circuit)

        self._last_sync_time = time.time()
        self._save_netlist_deps_state()
        self._status.result('verilog_netlist_regenerated')

    def _on_reload_netlist(self):
        """Re-read the netlist from disk and refresh the circuit hierarchy.

        For xschem-generated netlists (** sch_path: header present), re-runs
        xschem to pick up any schematic edits made since the last export before
        re-parsing.  Clears stale supply-probing state since the circuit changed.
        Only available in file mode.
        """

        nl_path = self._netlist_path
        if nl_path is None or not nl_path.exists():
            self._status.refusal('on_reload_netlist')
            return

        self._status.busy('reloading_netlist')
        self._win.repaint()

        netlist_text = rd_file(str(nl_path))

        # If the file carries a ** sch_path: header, re-run xschem so that
        # schematic changes that haven't been manually exported are picked up.
        _SCH_RE = re.compile(r'^\*\*\s*sch_path:\s*(\S+)', re.IGNORECASE)
        for line in netlist_text.splitlines()[:5]:
            m = _SCH_RE.match(line)
            if m:
                sch_file = Path(m.group(1))
                if sch_file.exists():
                    regen = gen_spice_netlist(sch_file, nl_path.parent)
                    if regen and regen.exists():
                        netlist_text = rd_file(str(regen))
                        self._status.ready()
                        self._win.repaint()
                break

        netlist_text = fix_xschem_netlist(netlist_text)

        subckts = parse_spice_subckts(netlist_text)
        if not subckts:
            self._status.refusal('on_reload_netlist_2', nl_path_name=nl_path.name)
            return

        top = build_hierarchy(subckts, self._sym_name)
        if top is None:
            top = next(iter(subckts.values()))
            build_hierarchy(subckts, top.name)

        self._root_key = 'xdut'
        self._hierarchy_kind = 'spice'
        self._spice_top = top
        self._verilog_top = None  # stale after a netlist reload; rebuilt on next Verilog switch
        self._hierarchy_combo.blockSignals(True)
        self._hierarchy_combo.setCurrentText('Spice')
        self._hierarchy_combo.blockSignals(False)
        init_node_states(top)
        glbls.Per = _per_from_params(self._params) or 1e-9  # restore after rfsh_glbls in init_node_states
        self._top = top
        self._show_diagnostics(
            check_netlist_port_consistency(top) + check_saved_nodes(top)
        )

        # Clear all supply-probe state: the circuit changed so existing probe
        # specs target stale instance names / nets.
        for ip in list(_supply_probing.keys()) + list(_behavioral_probing.keys()):
            pass  # tree is rebuilt below; no need to un-mark individual items
        _supply_probing.clear()
        _behavioral_probing.clear()
        self._probe_ntlst_btn.setEnabled(False)

        # Clean up any probed netlist written by a previous run
        probed_path = self._proj_dir / (self._sym_name + '_probed.spice')
        if probed_path.exists():
            try:
                probed_path.unlink()
            except OSError:
                pass

        self._populate_tree()
        self._reapply_probe_tree_marks()
        self._last_sync_time = time.time()
        self._save_netlist_deps_state()
        self._status.result('netlist_reloaded')

    # ── netlist dependency tracking ───────────────────────────────────────────

    def _gather_netlist_deps(self) -> list[Path]:
        """Return source files whose mtime change should trigger a reload warning.

        Tracks the top-level schematic plus every child schematic referenced via
        xschem's `** sch_path:` expansion comments.  The netlist itself is a
        generated artefact; its mtime changes whenever xschem runs and is not
        a reliable indicator of user intent.  When no schematic header is
        present (hand-written netlist) we track the netlist directly.
        The testbench is written by _on_run() on every simulation, so it is
        excluded here to avoid spurious warnings.
        """
        nl = self._netlist_path
        if nl is None or not nl.exists():
            return []
        _SCH_RE = re.compile(r'^\*\*\s*sch_path:\s*(\S+)', re.IGNORECASE)
        try:
            text = rd_file(str(nl))
        except Exception:
            return [nl]
        deps: list[Path] = []
        seen: set[Path] = set()
        for line in text.splitlines():
            m = _SCH_RE.match(line)
            if not m:
                continue
            sch = Path(m.group(1))
            if sch.exists() and sch not in seen:
                seen.add(sch)
                deps.append(sch)
        if deps:
            return deps
        return [nl]   # no schematic header — track the netlist itself

    def _save_netlist_deps_state(self):
        """Refresh the dep-file list and persist it along with last_sync_time."""
        self._netlist_dep_files = self._gather_netlist_deps()
        try:
            self._netlist_deps_path.write_text(json.dumps({
                'deps':      [str(p) for p in self._netlist_dep_files],
                'last_sync': self._last_sync_time,
            }, indent=2))
        except Exception:
            pass

    def _init_netlist_deps(self):
        """Load last_sync_time from disk, then refresh and save the dep-file list."""
        try:
            data = json.loads(self._netlist_deps_path.read_text())
            ts   = data.get('last_sync')
            self._last_sync_time = float(ts) if ts is not None else None
        except Exception:
            self._last_sync_time = None
        self._save_netlist_deps_state()

    # ── run ───────────────────────────────────────────────────────────────────

    @staticmethod
    def _fmt_dur(seconds: float) -> str:
        s = int(round(seconds))
        if s < 60:
            return f'{seconds:.1f} s'
        h, rem = divmod(s, 3600)
        m, sec = divmod(rem, 60)
        return f'{h}:{m:02d}:{sec:02d}' if h else f'{m}:{sec:02d}'

    def _on_sim_time(self, simulator: str, module_name: str, wall_s: float,
                     cpu_s: float | None) -> None:
        """_report_sim_wall_time listener: remember the run's times.
        Post-processing steps (iVerilog-VCD-convert) don't replace the run."""
        if simulator.endswith('-convert'):
            return
        rec = {'simulator': simulator, 'module': module_name,
               'when': datetime.now().strftime('%Y-%m-%d %H:%M'),
               'wall_s': round(wall_s, 2),
               'cpu_s': None if cpu_s is None else round(cpu_s, 2)}
        if self._proj_dir:
            try:
                wrt_yml(str(self._proj_dir / 'last_sim_time.yml'), rec)
            except Exception as exc:
                print(f'[run_sim_ui] could not save last_sim_time.yml: {exc}')

    def _spice_estimate_check(self, tb_text: str, sim_type: str, timeout: float):
        """Estimate a transient run before starting it (lib/sim_estimate.py).

        Returns the estimate dict (None if not a tran run or it can't be
        worked out), or False if the user chose not to run. A run estimated
        over sim_warn_minutes (run_sim_ui.cfg, default 5), over sim_warn_raw_gb
        of .raw (default 2), or over ngspice_timeout asks first.
        """
        if sim_type != 'tran':
            return None
        from lib import sim_estimate as se
        try:
            est = se.estimate(tb_text, self._proj_dir)
        except Exception as exc:
            print(f'[sim_estimate] no estimate: {exc}')
            return None
        if est is None or not est['transistors']:
            return None
        tr = est['tran']
        summary = (f"~{se.fmt_seconds(est['wall_s'])}, .raw ~{se.fmt_bytes(est['raw_bytes'])} "
                   f"({est['transistors']:,} transistors × {est['points']:,} time points; "
                   f"tstep {se.fmt_time(tr['tstep'])}, tstop {se.fmt_time(tr['tstop'])})")
        print(f'[sim_estimate] {self._sym_name}: {summary}  '
              f"[k={est['k'] * 1e6:.2f} µs from {est['calibrated_runs']} run(s)]")

        warn_s = float(globals().get('sim_warn_minutes', 5)) * 60
        warn_b = float(globals().get('sim_warn_raw_gb', 2)) * 1e9
        reasons = []
        if est['wall_s'] > timeout:
            reasons.append(f'longer than ngspice_timeout ({se.fmt_seconds(timeout)}) '
                           f'-- it would be stopped before finishing')
        elif est['wall_s'] > warn_s:
            reasons.append(f'longer than {se.fmt_seconds(warn_s)}')
        if est['raw_bytes'] > warn_b:
            reasons.append(f'.raw larger than {se.fmt_bytes(warn_b)}')
        if not reasons:
            base = self._status.currentMessage() or f'Running {self._sym_name} …'
            self._status.busy('run_ngspice', est_s=est['wall_s'])
            return est

        from PySide6.QtCore import Qt
        from PySide6.QtWidgets import QMessageBox
        # Worded so the suggested step can't be read as the present one (designer 2026-12-13: on
        # TST_INC16 "At tstep 1p" was read as "1 ps is too large", and the step was made smaller).
        cur = se.fmt_time(tr['tstep'])
        lines = [f"With the present time step, tstep {cur} (stop time {se.fmt_time(tr['tstop'])}), "
                 f"this run is estimated to take ~{se.fmt_seconds(est['wall_s'])} (minutes:seconds) and to "
                 f"write a .raw file of ~{se.fmt_bytes(est['raw_bytes'])} ({est['transistors']:,} "
                 f"transistors × {est['points']:,} time points).", '',
                 'That is ' + ' and '.join(reasons) + '.']
        step = se.suggest_tstep(est, min(warn_s, timeout), warn_b)
        if step is not None:
            alt = se.with_tstep(est, step)
            lines += ['', f"A LARGER time step makes the run shorter: tstep {se.fmt_time(step)} would take "
                          f"~{se.fmt_seconds(alt['wall_s'])}, .raw ~{se.fmt_bytes(alt['raw_bytes'])} "
                          f"({alt['points']:,} time points). Use it if {se.fmt_time(step)} still "
                          f"resolves the fastest edges you care about. A smaller step than {cur} "
                          f"would make the run longer still."]
        lines += ['', f"Change time step… opens Sim Params (the tran line's tstep); "
                      f"Run anyway runs with tstep {cur}."]
        msg = QMessageBox(self._win)
        msg.setIcon(QMessageBox.Warning)
        msg.setWindowTitle('Long simulation')
        msg.setText('\n'.join(lines))
        msg.setTextInteractionFlags(Qt.TextSelectableByMouse)
        run_btn = msg.addButton('Run anyway', QMessageBox.AcceptRole)
        step_btn = msg.addButton('Change time step…', QMessageBox.ActionRole)
        msg.addButton('Cancel', QMessageBox.RejectRole)
        msg.setDefaultButton(step_btn)
        msg.exec()
        clicked = msg.clickedButton()
        if clicked is run_btn:
            print(f'[sim_estimate] {self._sym_name}: running anyway')
            base = self._status.currentMessage() or f'Running {self._sym_name} …'
            self._status.busy('run_ngspice', est_s=est['wall_s'])
            return est
        self._status.ready()
        if clicked is step_btn:
            self._on_sim_params()
        return False

    def _record_spice_run(self, est, wall_s: float, cpu_s: float) -> None:
        """After a finished tran run: print estimate vs actual and add the run
        to the estimator's calibration (lib/sim_estimate.py)."""
        if not est:
            return
        from lib import sim_estimate as se
        raw_path = (self._raw_file_path if self._raw_file_path is not None
                    else self._proj_dir / (self._sym_name + '.raw'))
        hdr = se.raw_header(raw_path) if raw_path is not None and raw_path.exists() else {}
        points = hdr.get('points', est['points'])
        print(f"[sim_estimate] {self._sym_name}: estimated {se.fmt_seconds(est['wall_s'])}, "
              f"took {se.fmt_seconds(wall_s)} ({est['wall_s'] / wall_s - 1:+.0%}); "
              f"points est {est['points']:,} actual {points:,}")
        try:
            se.record_run(self._sym_name, est['transistors'], points, hdr.get('vectors'),
                          wall_s, cpu_s, est['tran']['tstep'])
        except Exception as exc:
            print(f'[sim_estimate] could not record run: {exc}')

    def _stop_spice(self) -> None:
        """Stop the SPICE run in progress, if any (Stop button / app quit)."""
        run = self._spice_run
        if run is None:
            return
        run['stopped'] = True
        proc = run.get('proc')
        if proc is not None and proc.poll() is None:
            proc.kill()
        self._status.busy('stopping_ngspice')

    def _run_spice_responsive(self, tb_text: str, timeout: float):
        """run_batch_fifo() on a worker thread while the GUI thread keeps
        processing events, so a long ngspice run doesn't freeze the window
        (and trigger the desktop's "not responding" dialog). The status bar
        shows elapsed time; the Run button becomes "Stop Simulation". Other
        controls are disabled until the run ends, so nothing can change the
        netlist or start a second run under it.

        Returns run_batch_fifo()'s result, re-raises its exceptions, or raises
        SimulationStopped if the user stopped the run.
        """
        from PySide6.QtCore import QEventLoop
        from PySide6.QtWidgets import QApplication

        run: dict = {}

        def _work():
            try:
                run['result'] = run_batch_fifo(
                    tb_text, self._models, cwd=str(self._proj_dir),
                    timeout=timeout,
                    on_start=lambda proc: run.__setitem__('proc', proc), bench=self._sym_name)
            except BaseException as exc:          # handed back to the GUI thread
                run['exc'] = exc

        others = [self._bot_layout.itemAt(i).widget()
                  for i in range(self._bot_layout.count())]
        others.append(getattr(self, '_hierarchy_combo', None))
        others = [w for w in others if w is not None and w is not self._run_btn
                  and w.isEnabled()]
        menubar = self._win.menuBar()
        base = self._status.currentMessage() or 'Running ngspice …'

        self._spice_run = run
        self._run_btn.setText('Stop Simulation')
        for w in others:
            w.setEnabled(False)
        menubar.setEnabled(False)
        worker = threading.Thread(target=_work, name='ngspice-run', daemon=True)
        t0 = time.perf_counter()
        worker.start()
        try:
            while worker.is_alive():
                QApplication.processEvents(QEventLoop.AllEvents, 50)
                worker.join(0.1)
                self._status.keep_alive()
        finally:
            self._spice_run = None
            try:
                self._run_btn.setText('Run Simulation')
                for w in others:
                    w.setEnabled(True)
                menubar.setEnabled(True)
            except RuntimeError:          # window already closed (app quitting)
                pass

        if run.get('stopped'):
            raise SimulationStopped()
        if 'exc' in run:
            raise run['exc']
        return run['result']

    def _warn_if_ignored(self):
        """Warn, without stopping the run, when this testbench's design is
        marked `ignore: true` in PowerConfig/cell_exemptions.yml."""
        tb = Path(self._proj_dir).name if self._proj_dir else ''
        if tb and cell_inventory.is_ignored(tb):
            msg = (f'{tb} is marked ignore: true in PowerConfig/cell_exemptions.yml '
                   f'(an obsolete design) -- running it anyway')
            print(f'[run_sim_ui] WARNING: {msg}')
            self._status.dialog('warn_if_ignored', msg=msg)

    def _on_run(self):
        self._warn_if_ignored()
        sim_type            = self._sim_combo.currentText()
        sim_analysis_params = analysis_params(sim_type, self._proj_dir)

        if self._existing_tb_path is not None:
            tb_path = self._existing_tb_path
            if not tb_path.exists():
                msg = f'Testbench file not found:\n{tb_path}'
                self._status.refusal('on_run')
                if self._editor_mode:
                    from PySide6.QtWidgets import QMessageBox
                    QMessageBox.critical(self._win, 'File Not Found', msg)
                return

            # Check whether any schematic changed since the SPICE netlist was written. Compared with
            # the netlist file's own time, not with the last sync: a Verilog Redo Netlist (or a run)
            # also set that, and the SPICE netlist then stayed old unnoticed (designer 2026-12-13,
            # TST_INC16: INC port added at 19:37, TST_INC16.spice of 19:28 still had CLK).
            nl = self._netlist_path
            if (self._netlist_dep_files and nl is not None and nl.exists()
                    and self._netlist_dep_files != [nl]):
                ref = nl.stat().st_mtime
                since = f'the SPICE netlist {nl.name} was written ({time.strftime("%H:%M", time.localtime(ref))})'
            else:                                   # a hand-written netlist: tracked by itself
                ref = self._last_sync_time
                since = 'the last simulation'
            if ref is not None and self._netlist_dep_files:
                changed = [
                    p for p in self._netlist_dep_files
                    if p.exists() and p.stat().st_mtime > ref
                ]
                if changed and nl is not None and _spice_netlist_unchanged(nl):
                    # only drawing changed (a moved wire or label): the netlist xschem writes now is
                    # the one on disk, so there is nothing to reload (designer 2026-12-14)
                    print(f'[run_sim_ui] {len(changed)} schematic(s) changed since {since}, '
                          f'but they netlist the same as {nl.name}: no reload needed', flush=True)
                    changed = []
                if changed and not (_supply_probing or _behavioral_probing):
                    # the netlist really changed and no probe would be lost: reload it without
                    # asking (designer 2026-12-14). With probes set, reloading clears them, so ask.
                    print(f'[run_sim_ui] the netlist of {nl.name if nl else "the bench"} changed '
                          f'({", ".join(p.name for p in changed)}): reloading it', flush=True)
                    self._on_reload_netlist()
                    changed = []
                if changed:
                    from PySide6.QtWidgets import QMessageBox
                    msg = QMessageBox(self._win)
                    msg.setWindowTitle('Netlist May Be Stale')
                    names = '\n'.join(
                        f'  • {p.name} ({time.strftime("%H:%M", time.localtime(p.stat().st_mtime))})'
                        for p in changed)
                    msg.setText(
                        f'The following files have changed since {since}:\n\n'
                        + names
                    )
                    msg.setInformativeText(
                        'Their netlist has changed. Reloading it clears the supply and behavioral '
                        'probes you have set (their instance names may no longer exist). '
                        'Reload the netlist now?'
                    )
                    reload_btn = msg.addButton('Reload && Simulate',
                                               QMessageBox.AcceptRole)
                    _skip_btn  = msg.addButton('Simulate Without Reloading',
                                               QMessageBox.NoRole)
                    cancel_btn = msg.addButton('Cancel', QMessageBox.RejectRole)
                    msg.setDefaultButton(reload_btn)
                    msg.exec()
                    clicked = msg.clickedButton()
                    if clicked is cancel_btn:
                        return
                    if clicked is reload_btn:
                        self._on_reload_netlist()

            if self._parsed_tb is not None:
                # File mode with parser: sync UI state → parsed_tb → render → write
                self._parsed_tb.params = self._params
                update_parsed_sources(self._parsed_tb, self._source_vals)

                # Sync the analysis command from the sim combo + glbls.sim_params
                if self._parsed_tb.analysis is not None:
                    self._parsed_tb.analysis.sim_type = sim_type
                    self._parsed_tb.analysis.params   = dict(sim_analysis_params)
                else:
                    # No analysis line found in original — we cannot insert one
                    # reliably without knowing the right position; warn the user.
                    from PySide6.QtWidgets import QMessageBox
                    QMessageBox.warning(
                        self._win, 'No Analysis Command',
                        'No tran/ac/dc/op line was found in the .control block.\n'
                        'Add one manually via Show Netlist, then re-run.'
                    )
                    return

                # Ensure a write path exists so the viewer can open the raw file
                if self._parsed_tb.write_path is None:
                    self._parsed_tb.write_path = str(
                        tb_path.parent / (self._sym_name + '.raw')
                    )

                # Fold every currently Display=True or Save=True node into the
                # save list so the Node table (and actions like Probe Children)
                # take effect on this very run, rather than requiring the
                # Diagnostics dialog's reactive 'Add to save list' afterward.
                for token in _ui_save_tokens(self._top):
                    if token not in self._parsed_tb.save_signals:
                        self._parsed_tb.save_signals.append(token)

                new_text = self._parsed_tb.render()
                wrt_file(str(tb_path), new_text)
                # Re-parse to refresh line spans for subsequent runs
                try:
                    self._parsed_tb = parse_testbench(tb_path)
                except ValueError:
                    pass  # keep stale parsed_tb; next render will still work

                # Update the raw path from the (possibly newly inserted) write command
                if self._parsed_tb.write_path:
                    self._raw_file_path = Path(self._parsed_tb.write_path)

            print(f'[run_sim_ui] File mode — running: {tb_path}')
        else:
            try:
                tb_path = gen_testbench(
                    self._sym_name, self._proj_dir, self._top,
                    self._params, self._options, self._source_vals,
                    self._set_vals,
                    sim_type, sim_analysis_params,
                )
            except Exception as exc:
                self._status.dialog('on_run_2', exc=exc)
                print(f'[run_sim_ui] gen_testbench error: {exc}')
                return

        self._last_tb_path = tb_path
        print(f'[run_sim_ui] Testbench: {tb_path}')
        self._status.busy('run_ngspice')
        self._win.repaint()

        try:
            tb_text = rd_file(str(tb_path))

            # Netlist rewrites (in-memory; <Top>.spice stays raw xschem output):
            # wiring capacitance first, then supply-current probe injection,
            # written to <Top>_probed.spice (or _wired.spice) and .inc'd instead.
            probe_specs = {}
            if _supply_probing:
                if 'xdut' in _supply_probing:
                    tb_text = _inject_tb_probes(tb_text, _supply_probing['xdut'])
                probe_specs = _build_probe_specs()
            wiring_on = self._spice_wiring_enabled()
            if probe_specs or wiring_on:
                nl_path = self._netlist_path
                if nl_path and nl_path.exists():
                    nl_text = rd_file(str(nl_path))
                    suffix  = '_probed.spice' if probe_specs else '_wired.spice'
                    if wiring_on:
                        nl_text, wsum = add_wiring_caps(nl_text)
                        self._report_spice_wiring(wsum)
                        self._save_spice_wiring_state(
                            last_run_wiring=True, last_run_caps=wsum['n_caps'],
                            last_run_flat_total_ff=wsum['flat_total_ff'])
                    if probe_specs:
                        nl_text = _inject_netlist_probes(nl_text, probe_specs)
                    run_nl_path = self._proj_dir / (self._sym_name + suffix)
                    wrt_file(str(run_nl_path), nl_text)
                    tb_text = re.sub(
                        r'(?im)^(\s*\.inc\s+)\S+',   # line start: not the .inc ending .include ...std28_models.inc
                        lambda m: m.group(1) + run_nl_path.name,
                        tb_text, count=1,
                    )
                else:
                    self._status.refusal('on_run_3')
            if not wiring_on and self._spice_wiring_state():
                self._save_spice_wiring_state(last_run_wiring=False)
            if _supply_probing:
                # Guarantee .options savecurrents is present so VCP V-source
                # currents are written to the .raw file (only _inject_tb_probes
                # adds it; nested-only probing would otherwise omit it).
                if not re.search(r'\.options\s+savecurrents\b', tb_text, re.IGNORECASE):
                    tb_text = re.sub(
                        r'(?i)(\.control\b)',
                        '.options savecurrents\n\\1',
                        tb_text, count=1,
                    )

            # Ensure every currently-probed supply-current signal is actually
            # captured, regardless of the testbench's own `save` statement —
            # otherwise a probe selected after the save list was written (or
            # never covered by it) silently produces no data (see Diagnostics
            # Check B). `save` is cumulative in ngspice, so an extra explicit
            # `save` line is always safe to add alongside the existing one.
            probe_sigs = list(dict.fromkeys(
                raw_sig for _label, raw_sig in _supply_meas_signals()
            ))
            if probe_sigs:
                save_line = 'save ' + ' '.join(probe_sigs) + '\n'
                tb_text = re.sub(
                    r'(?i)(\.control\b.*\n)',
                    lambda m: m.group(1) + save_line,
                    tb_text, count=1,
                )

            # `save all` -> explicit list without OSDI device-internal '#' nodes:
            # same vectors and values, ~5x less ngspice RAM, ~9x smaller .raw
            # (lib/save_list.py; validated on TST_OSC_GF only -- on any problem
            # stop and re-examine with tests/check_save_list.py).
            if sim_type == 'tran':
                from lib.save_list import replace_save_all
                tb_text, _save_msg = replace_save_all(tb_text, self._proj_dir)
                if _save_msg:
                    print(f'[run_sim_ui] {_save_msg}')

            _timeout = globals().get('ngspice_timeout', 120)
            # Estimate run time and .raw size first; a long or huge run asks
            # before starting (Run anyway / Change time step… / Cancel).
            est = self._spice_estimate_check(tb_text, sim_type, _timeout)
            if est is False:
                return
            t0, c0 = time.perf_counter(), _children_cpu()
            record = run_yml.start_spice(self._proj_dir, self._sym_name, tb_text, self._models)
            ran = False
            try:
                stdout, _ = self._run_spice_responsive(tb_text, _timeout)
                ran = True
            finally:
                run_yml.finish(record, ran)
            _wall, _cpu = time.perf_counter() - t0, _children_cpu() - c0
            _report_sim_wall_time('SPICE', self._sym_name, _wall, cpu=_cpu)
            self._record_spice_run(est, _wall, _cpu)
        except SimulationStopped:
            el = time.perf_counter() - t0
            print(f'[run_sim_ui] SPICE run of {self._sym_name} stopped by user after {el:.1f} s')
            self._status.refusal('on_run_4', elapsed_s=f'{el:.0f}')
            return
        except subprocess.TimeoutExpired:
            _timeout = globals().get('ngspice_timeout', 120)
            self._status.refusal('on_run_5', timeout=_timeout)
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.warning(self._win, 'Simulation Timeout',
                f'ngspice timed out after {_timeout} s.\n\n'
                f'Increase ngspice_timeout in run_sim_ui.cfg to allow more time.')
            return
        except FileNotFoundError:
            self._status.refusal('on_run_6')
            if self._editor_mode:
                from PySide6.QtWidgets import QMessageBox
                QMessageBox.critical(self._win, 'ngspice Not Found',
                    'ngspice was not found on PATH.\n\n'
                    'Check that ngspice is installed and on your PATH.')
            return
        except mem_cap.CapExceeded as exc:
            self._memory_cap_dialog(exc.what)
            return
        except RuntimeError as exc:
            err_text = str(exc)
            print(f'[run_sim_ui] {err_text}')
            self._status.ready()
            from PySide6.QtWidgets import QMessageBox
            ctx = _ng_error_context(tb_text, self._proj_dir, err_text)
            detail = err_text[:1200]
            if ctx:
                detail += f'\n\n{ctx}'
            QMessageBox.critical(self._win, 'Simulation Failed',
                f'ngspice failed:\n\n{detail}')
            return

        print(_quiet_ngspice_stdout(stdout))

        # Simulation succeeded — update sync timestamp so the next Run won't
        # warn about files that were already present when this run started.
        self._last_sync_time = time.time()
        self._save_netlist_deps_state()

        raw_path = (
            self._raw_file_path
            if self._raw_file_path is not None
            else self._proj_dir / (self._sym_name + '.raw')
        )
        if sim_type == 'tran' and raw_path.exists():
            # Drop OSDI device-internal '#' vectors that `save all` writes
            # (89 % of TST_OSC_GF.raw); every circuit node and current is kept.
            try:
                from lib.raw_strip import strip_internal
                res = strip_internal(raw_path)
                if res:
                    nv0, nv1, b0, b1 = res
                    print(f'[run_sim_ui] {raw_path.name}: dropped {nv0 - nv1} device-internal '
                          f'vectors ({b0 / 1e6:.1f} -> {b1 / 1e6:.1f} MB)')
            except Exception as exc:
                print(f'[run_sim_ui] raw strip skipped: {exc}')
        if sim_type == 'op' and raw_path.exists():
            try:
                op_results = read_op_results(raw_path, self._top, self._set_vals)
                if op_results:
                    op_path = self._proj_dir / (self._sym_name + '.op')
                    numdgt = int(self._set_vals.get('numdgt', 6))
                    write_op_yaml(op_path, op_results, numdgt)
                    self._status.result('done')
                    open_in_editor(op_path)
                else:
                    self._status.result('on_run_7')
                self._show_diagnostics(check_raw_coverage(
                    raw_path,
                    _collect_display_wave_groups(self._top, _load_raw_trace_names(raw_path)),
                ))
            except Exception as exc:
                self._status.dialog('on_run_8', exc=exc)
                print(f'[run_sim_ui] op result error: {exc}')
        elif sim_type == 'tran' and raw_path.exists():
            self._open_tran_viewer(raw_path)
        else:
            self._status.result('done')

    # ── tran viewer ───────────────────────────────────────────────────────────

    def _tag_viewer_stale(self, reason: str):
        """Mark any open Waveform Viewer as showing results from before this
        change, via its window title and its own status bar — a transient
        message in the main window's status bar alone is easy to miss if
        focus is on the Viewer, which is exactly what happened when a
        period-count change was synced to disk via Show Netlist with no
        re-run, leaving the Viewer silently showing a shorter, stale run.
        """
        if self._current_viewer is None:
            return
        try:
            if not self._current_viewer.isVisible():
                return
            title = self._current_viewer.windowTitle()
            tag = ' [STALE — re-run to update]'
            if not title.endswith(tag):
                self._current_viewer.setWindowTitle(title + tag)
            self._current_viewer.statusBar().showMessage(
                f'{reason} — re-run the simulation to refresh these results', 0)
        except RuntimeError:
            self._current_viewer = None

    def _flag_results_stale(self, reason: str):
        """Warn that the testbench was just written to disk without running it,
        so any currently-displayed waveforms (and the file itself) no longer
        reflect a completed simulation — a re-run is needed to catch up.
        Several actions render+write the testbench without invoking ngspice
        (Show Netlist, converting waveform-editor input to PWL sources); each
        is a point where an already-open Viewer can silently go stale.
        """
        self._status.result('flag_results_stale', reason=reason)
        self._tag_viewer_stale(reason)

    def _open_tran_viewer(self, raw_path: Path):
        """Open (or reload) the waveform viewer for a completed .tran simulation.

        In editor mode, reloads data into the existing viewer window so the user's
        subplot layout, zoom, pan, highlights, and copy panels are all preserved.
        If no viewer is open yet (or it has been closed), a new one is created.

        In symbol mode, each run opens a fresh viewer window.

        With SIMLIB_NO_VIEWER set (the automated characterization), no viewer
        opens; only the raw path is recorded for the caller.
        """
        if os.environ.get('SIMLIB_NO_VIEWER'):
            self._last_raw_path = raw_path
            self._status.result('done_viewer_disabled')
            return
        try:
            from view_waveforms import WaveformViewer
        except Exception as exc:
            self._status.dialog('open_tran_viewer', exc=exc)
            print(f'[run_sim_ui] viewer import error: {exc}')
            return

        # Editor mode: reuse the existing viewer if it is still alive and visible.
        if self._editor_mode and self._current_viewer is not None:
            try:
                alive = self._current_viewer.isVisible()
            except RuntimeError:
                alive = False
                self._current_viewer = None
            if alive:
                try:
                    signal_groups = _apply_wave_order(
                        _collect_display_wave_groups(
                            self._top, _load_raw_trace_names(raw_path)
                        ),
                        self._wave_order,
                    )
                    supply_grp = _supply_wave_group(_flat_file_mode)
                    if supply_grp:
                        signal_groups = [supply_grp] + signal_groups
                    self._current_viewer.reload_raw(str(raw_path))
                    self._current_viewer.sync_display(str(raw_path), signal_groups)
                    self._last_raw_path = raw_path
                    self._status.result('done')
                    self._current_viewer.raise_()
                    self._current_viewer.activateWindow()
                    self._show_diagnostics(check_raw_coverage(raw_path, signal_groups))
                    return
                except Exception as exc:
                    print(f'[run_sim_ui] viewer reload error: {exc}')
                    self._current_viewer = None   # fall through to open a new one

        # Capture wave order from any open viewer before replacing it.
        self._save_wave_order()

        # Close any existing viewer windows before opening the new one,
        # without triggering the viewer's "close all windows" cascade.
        for _old in list(self._viewers):
            try:
                _old._suppress_close_cascade = True
                _old.close()
            except RuntimeError:
                pass
        self._viewers.clear()
        self._current_viewer = None

        signal_groups = _apply_wave_order(
            _collect_display_wave_groups(self._top, _load_raw_trace_names(raw_path)),
            self._wave_order,
        )
        supply_grp = _supply_wave_group(_flat_file_mode)
        if supply_grp:
            signal_groups = [supply_grp] + signal_groups
        if signal_groups:
            all_waves = [w for grp in signal_groups for w in grp.get('waves', [])]
            print(f'[run_sim_ui] opening viewer with {len(all_waves)} selected signal(s): '
                  + ', '.join(raw for _, raw in all_waves))
        else:
            print('[run_sim_ui] no display nodes selected — viewer will open empty')
        try:
            hidden = {k for k, v in self._hidden_groups.items() if v}
            def _focus_main():
                self._win.raise_()
                self._win.activateWindow()
            viewer = WaveformViewer(
                raw_file=str(raw_path),
                signal_groups=signal_groups,
                hidden_subplot_labels=hidden or None,
                focus_main_window_cb=_focus_main,
                per_s=_per_from_params(self._params) or 1e-9,
            )
            # Closing the viewer leaves the Sim UI open, to change the circuit and run again
            # (designer 2026-12-13; it used to close every window). Display shows it again.
            viewer._suppress_close_cascade = True
            viewer.show()
            viewer.raise_()
            viewer.activateWindow()
            self._viewers.append(viewer)
            self._current_viewer = viewer
            self._last_raw_path  = raw_path
            viewer.display_changed.connect(self._on_viewer_display_changed)
            viewer.subplot_hidden.connect(self._on_viewer_subplot_hidden)
            self._show_diagnostics(check_raw_coverage(raw_path, signal_groups))
        except Exception as exc:
            self._status.dialog('open_tran_viewer_2', exc=exc)
            print(f'[run_sim_ui] viewer error: {exc}')

    def _save_wave_order(self):
        """Capture current viewer wave order and write to wave_order.json."""
        for v in self._viewers:
            try:
                if v.isVisible():
                    self._wave_order.update(_read_viewer_wave_order(v))
            except RuntimeError:
                pass
        if self._wave_order:
            try:
                self._wave_order_path.write_text(
                    json.dumps(self._wave_order, indent=2)
                )
            except Exception:
                pass

    # ── subplot hide/unhide ───────────────────────────────────────────────────

    def _get_group_label(self, inst_path: str) -> str | None:
        """Return the viewer group label for inst_path, or None if not in current mapping."""
        for label, path in _label_to_inst_path.items():
            if path == inst_path:
                return label
        return None

    def _on_hide_cb(self, state):
        inst_path = getattr(self, '_current_circuit', None)
        if inst_path is None:
            return
        group_label = self._get_group_label(inst_path)
        if group_label is None:
            return
        hidden = bool(state)
        self._hidden_groups[group_label] = hidden
        for v in self._viewers:
            try:
                v.set_subplot_hidden(group_label, hidden)
            except RuntimeError:
                pass

    def _on_viewer_subplot_hidden(self, group_label: str, hidden: bool):
        self._hidden_groups[group_label] = hidden
        inst_path = _label_to_inst_path.get(group_label)
        if inst_path and getattr(self, '_current_circuit', None) == inst_path:
            self._hide_cb.blockSignals(True)
            self._hide_cb.setChecked(hidden)
            self._hide_cb.blockSignals(False)

    # ── viewer ↔ main-UI sync ─────────────────────────────────────────────────

    def _on_viewer_display_changed(self, label: str, is_displayed: bool):
        # label is 'InstanceName: NodeName' — resolve to inst_path via _label_to_inst_path
        if ': ' not in label:
            return
        group_label, node = label.split(': ', 1)
        inst_path = _label_to_inst_path.get(group_label)
        if inst_path and node in _node_states.get(inst_path, {}):
            _node_states[inst_path][node]['display'] = is_displayed
            _node_states[inst_path][node].pop('elements', None)
            _persist_node_states()
            if getattr(self, '_current_circuit', None) == inst_path:
                self._populate_node_table(inst_path)

    # ── diagnostics (Check A / Check B) ─────────────────────────────────────────

    def _show_diagnostics(self, findings: list[dict]):
        """Pop or update the non-modal Diagnostics dialog. No-op if findings is empty."""
        if not findings:
            return
        if self._diag_dialog is not None:
            try:
                self._diag_dialog._dlg.close()
            except RuntimeError:
                pass
        self._diag_dialog = DiagnosticsDialog(self, findings, parent=self._win)
        self._diag_dialog.show()

    def diag_fix_add_to_save(self, finding: dict) -> tuple[bool, str]:
        """Append the missing signal's token to the testbench's save list."""
        if self._parsed_tb is None or self._last_tb_path is None:
            return False, 'No parsed testbench available — fix manually'
        token = _diag_token_from_raw_sig(finding.get('signal', ''))
        if token in self._parsed_tb.save_signals:
            return False, 'Already in save list'
        self._parsed_tb.save_signals.append(token)
        try:
            new_text = self._parsed_tb.render()
            wrt_file(str(self._last_tb_path), new_text)
            self._parsed_tb = parse_testbench(self._last_tb_path)
        except Exception as exc:
            return False, f'Write failed: {exc}'
        self._status.result('added_to_save_list', signal=token)
        self._tag_viewer_stale(f"Added '{token}' to save list")
        return True, f"Added '{token}' — re-run to apply"

    def diag_fix_add_to_save_many(self, findings: list[dict]) -> tuple[set[str], str]:
        """Append every not-already-present finding's token to the save list
        in one pass, with a single render()/write()/re-parse (not one per
        signal — avoids re-parsing the testbench N times for N findings).

        Returns the set of tokens actually newly added (not the finding
        count) so callers can tell genuinely-fixed rows apart from rows whose
        token was already in the save list — a no-op that must not be
        reported as fixed, since "already saved" and "still missing from the
        raw file" both look identical here and the difference matters (see
        the ngspice 'save: too many args' failure mode this surfaced)."""
        if self._parsed_tb is None or self._last_tb_path is None:
            return set(), 'No parsed testbench available — fix manually'
        added_tokens: set[str] = set()
        for finding in findings:
            token = _diag_token_from_raw_sig(finding.get('signal', ''))
            if token not in self._parsed_tb.save_signals:
                self._parsed_tb.save_signals.append(token)
                added_tokens.add(token)
        if not added_tokens:
            return set(), 'Already in save list'
        try:
            new_text = self._parsed_tb.render()
            wrt_file(str(self._last_tb_path), new_text)
            self._parsed_tb = parse_testbench(self._last_tb_path)
        except Exception as exc:
            return set(), f'Write failed: {exc}'
        msg = (f"Added {len(added_tokens)} signal(s) to save list in "
               f"{self._last_tb_path.name} — re-run to apply")
        self._status.result('diag_fix_add_to_save_many', msg=msg)
        self._tag_viewer_stale(f"Added {len(added_tokens)} signal(s) to save list")
        return added_tokens, msg

    def diag_fix_turn_off_display(self, finding: dict) -> tuple[bool, str]:
        """Turn off Display for the node behind this finding (reuses the exact
        code path a manual Display-checkbox uncheck already goes through)."""
        label = finding.get('label')
        if not label or ': ' not in label:
            return False, 'Cannot resolve node — fix manually'
        self._on_viewer_display_changed(label, False)
        return True, 'Display turned off'

    def _verilog_scope_for_path(self, inst_path: str) -> str | None:
        """Translate an inst_path ('vdut.accm0.addr0r') into its real VCD
        scope path. Tree/inst_path segments are lowercased by
        _ordered_children (fine for case-insensitive Spice instance names),
        but Verilog instance names -- and VCD scope names -- are
        case-sensitive, so each segment must be resolved back to its true
        case via the actual Verilog hierarchy. The DUT instance inside the
        TB wrapper is always named identically to its own module name (see
        build_tb_module in gen_verilog_tb.py).
        """
        segs = inst_path.split('.')[1:]  # drop the 'vdut' root
        scope = f'TB_{self._sym_name}.{self._sym_name}'
        sc = self._verilog_top
        for seg in segs:
            for _, child_sc, inst_suffix, _, _ in _ordered_children(sc):
                if inst_suffix == seg:
                    real_name = next(
                        (i['name'] for i in sc.instances if i['name'].lower() == seg),
                        None)
                    if real_name is None:
                        return None
                    scope += f'.{real_name}'
                    sc = child_sc
                    break
            else:
                return None  # inst_path doesn't match this tree — shouldn't happen
        return scope

    def _verilog_inst_path_from_scope(self, scope_path: str) -> tuple[str | None, str | None]:
        """Map a VCD scope path to a SimLib inst_path and a display label.

        'TB_SYM.SYM.X.Y' → ('vdut.x.y', 'X.Y').  Returns (None, None) if the
        scope path doesn't match the expected TB wrapper.
        """
        prefix = f'TB_{self._sym_name}.{self._sym_name}'
        if not scope_path.startswith(prefix):
            return None, None
        suffix = scope_path[len(prefix):].strip('.')
        if not suffix:
            return 'vdut', self._sym_name
        segs = suffix.split('.')
        inst_path = 'vdut.' + '.'.join(s.lower() for s in segs)
        label = '.'.join(segs)
        return inst_path, label

    def _on_activity_report(self):
        """Prompt for a start/duration window, then generate and display an
        iVerilog flip-flop activity report over exactly that window.

        Discovers flip-flop instances the same way as before (every VCD scope
        declaring an `integer chngs` counter), but each instance's own
        'chngs'/'activity' figures are now counted directly from the window's
        real transitions on that instance's own STATE node (see
        _count_scope_node_transitions) instead of reading the VCD counter's
        whole-run final value, which can't be restricted to a sub-window.
        Also estimates each flip-flop's REGS-mode power over the same window
        (see _compute_digital_power_core) and reports their sum.
        """
        from PySide6.QtWidgets import (
            QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
            QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
        )
        from PySide6.QtGui import QFont
        from PySide6.QtCore import Qt

        module_name = self._last_verilog_module or self._sym_name
        simulator = self._last_verilog_simulator
        vcd_path = _VERILOG_SIM_DIR / f'{module_name.lower()}_tb.vcd'

        if simulator is not None and simulator != 'iVerilog':
            self._status.refusal('activity_report_iverilog_only')
            return

        if not vcd_path.exists():
            self._status.refusal('on_activity_report', vcd_path_name=vcd_path.name)
            return

        specs_path = self._last_verilog_specs_path
        if specs_path is None or not specs_path.exists():
            # Fall back to the spec makeTB.py reads (VerilogSpecs)
            specs_path = _iverilog_specs_dir() / f'{module_name}.yml'
        if not specs_path.exists():
            self._status.refusal('on_activity_report_2', module_name=module_name)
            return

        specs = rd_yml(str(specs_path)) or {}
        constants = specs.get('Constants', {})
        per_val = None
        if isinstance(constants, dict):
            per_val = constants.get('PER')
        else:
            for item in constants or []:
                if isinstance(item, (list, tuple)) and len(item) == 2 and str(item[0]) == 'PER':
                    per_val = item[1]
                    break
        finish_expr = specs.get('FinishTime', '64*PER')
        try:
            per_f = float(per_val) if per_val is not None else 1.0
            if isinstance(finish_expr, str) and '*' in finish_expr:
                finish_f = per_f * float(finish_expr.split('*')[0].strip())
            else:
                finish_f = float(finish_expr)
            full_run_n_periods = finish_f / per_f if per_f else 1.0
        except Exception as exc:
            self._status.dialog('on_activity_report_3', exc=exc)
            return

        win_dlg = ActivityWindowDialog(
            parent=self._win, prefs=self._activity_rprt_prefs,
            default_duration_periods=full_run_n_periods,
        )
        if not win_dlg.exec():
            return
        self._activity_rprt_prefs = win_dlg.save_prefs()
        wrt_yml(str(self._activity_rprt_prefs_path), self._activity_rprt_prefs)

        T = _per_from_params(self._params) or 1e-9
        t_start_per = _spec_to_periods(win_dlg.start_after_spec(), T)
        n_periods   = max(0.1, _spec_to_periods(win_dlg.duration_spec(), T))
        t_end_per   = t_start_per + n_periods

        self._status.busy('activity_report')
        self._win.repaint()

        chngs_final = _parse_vcd_final_chngs(vcd_path)
        if not chngs_final:
            self._status.refusal('no_activity_counters')
            return

        loaded = self._load_digital_chngs(module_name, simulator or 'iVerilog')
        if loaded is None:
            return
        chngs, per_ps, dump_dir, chngs_path = loaded
        circuit_lib_dir = Path(dump_dir).parent / 'CircuitLib'

        _read_yml_ci = power_utils.read_yml_cached

        # node_name_lookup: needed to find each instance's own STATE node
        # index (structural -- present even if the capacitance *values* are
        # still placeholder). Building capacitances.yml here (if missing) is
        # idempotent with _compute_digital_power_core's own call below.
        cap_path = _SCRIPT_DIR / 'PowerConfig' / module_name / 'capacitances.yml'
        cap_ok, _used_defaults = self._ensure_capacitance_table(module_name)
        node_name_lookup: dict[tuple[tuple[int, ...], int], str] = {}
        if cap_ok:
            cap_data = rd_yml(str(cap_path)) or {}
            for key, circ_entry in (cap_data.get('capacitances', {}) or {}).items():
                try:
                    ci = tuple(int(x) for x in key.strip('()').split(',') if x != '')
                except Exception:
                    continue
                for ni_str, entry in circ_entry.items():
                    try:
                        node_name_lookup[(ci, int(ni_str))] = str(entry.get('node_name', ''))
                    except Exception:
                        continue

        # STATE node per scope, and each node's event times, built once
        # instead of scanned per flip-flop.
        state_ni_by_ci: dict[tuple[int, ...], int] = {}
        for (s, ni), nm in node_name_lookup.items():
            if nm.upper() == 'STATE' and s not in state_ni_by_ci:
                state_ni_by_ci[s] = ni
        times_index = _index_node_times(chngs)

        report_items = []
        for scope_path, chngs_final_val in chngs_final.items():
            clean_scope = (scope_path[:-len('.chngs')]
                           if scope_path.endswith('.chngs') else scope_path)
            inst_path, label = self._verilog_inst_path_from_scope(clean_scope)
            if inst_path is None:
                label = scope_path

            if not isinstance(chngs_final_val, int):
                # 'x'/'z' -- the module's `integer chngs` was never given an
                # initial value, so it can never leave the undefined state.
                report_items.append({
                    'instance': label, 'inst_path': inst_path,
                    'chngs': f'undefined ({chngs_final_val})',
                    'n_periods': float(n_periods), 'activity': None,
                })
                continue

            state_ni = None
            ci = (power_utils.inst_path_to_circ_indxs(
                    module_name, circuit_lib_dir, _read_yml_ci, inst_path,
                    root_key=self._root_key)
                  if inst_path else None)
            if ci is not None:
                state_ni = state_ni_by_ci.get(ci)

            if state_ni is None:
                # No node literally named STATE at this instance's own scope
                # -- can't be windowed the same way (see _compute_digital_
                # power_core's own "CLKB without STATE" note for the same
                # underlying modeling gap). Report it rather than guessing.
                report_items.append({
                    'instance': label, 'inst_path': inst_path,
                    'chngs': 'n/a (no STATE node)',
                    'n_periods': float(n_periods), 'activity': None,
                })
                continue

            windowed_count = _count_scope_node_transitions(
                chngs, ci, state_ni, t_start_per, t_end_per, time_scale=1.0,
                times_index=times_index)
            activity = windowed_count / n_periods if n_periods else 0.0
            report_items.append({
                'instance': label, 'inst_path': inst_path,
                'chngs': windowed_count, 'n_periods': float(n_periods),
                'activity': float(activity),
            })

        # ── Estimate each flip-flop's power (REGS mode: CLK/CP/CN/CLKB/STATE only) ────
        # Best-effort: an uncalibrated/missing capacitances.yml or a cancelled
        # calibration prompt shouldn't block the activity numbers themselves,
        # so a power_w of None just shows as 'n/a' rather than aborting.
        core_inst_paths = [item['inst_path'] for item in report_items
                            if item['inst_path'] and item['activity'] is not None]
        pwr_by_path: dict[str, float] = {}
        if core_inst_paths:
            core = self._compute_digital_power_core(
                core_inst_paths, module_name, simulator or 'iVerilog',
                start_after_spec=(t_start_per, 'PER'), n_periods=n_periods,
                capac_mode='REGS', preloaded_chngs=(chngs, per_ps, dump_dir, chngs_path),
            )
            if core is not None:
                results_full, _window, _skipped = core
                pwr_by_path = {ip: pwr_w for ip, _label, _iavg, pwr_w, _ceq in results_full}
        total_power_w = 0.0
        for item in report_items:
            if item['activity'] is None:
                item['power_w'] = None
            else:
                item['power_w'] = pwr_by_path.get(item['inst_path'], 0.0)
                total_power_w += item['power_w']

        # Instances with no activity figure (no STATE node, or an undefined
        # chngs counter: combinational blocks that declare `integer chngs`)
        # are left out of the report; only their number is shown
        # (designer, 2026-11-22).
        n_total = len(report_items)
        report_items = [item for item in report_items if item['activity'] is not None]
        n_omitted = n_total - len(report_items)
        report_items.sort(key=lambda x: -x['activity'])

        report_path = self._proj_dir / f'{module_name}_activity.yml'
        report_data = {
            'module': module_name,
            'simulator': simulator or 'iVerilog',
            'per': float(per_f),
            't_start_per': float(t_start_per),
            'n_periods': float(n_periods),
            'total_power_w': float(total_power_w),
            'vcd_file': str(vcd_path),
            'omitted_no_activity': n_omitted,
            'flip_flops': report_items,
        }
        try:
            wrt_yml(str(report_path), report_data)
        except Exception as exc:
            self._status.dialog('on_activity_report_4', exc=exc)
            return

        if not report_items:
            self._status.refusal('no_state_node')
        else:
            self._status.result('on_activity_report_5', power_uw=f'{total_power_w * 1000000.0:.4f}')

        # Show results in a small table dialog
        dlg = QDialog(self._win)
        dlg.setWindowTitle(f'Flip-Flop Activity Report — {module_name}')
        dlg.setMinimumWidth(500)
        dlg.resize(600, 420)
        root = QVBoxLayout(dlg)
        root.setContentsMargins(10, 10, 10, 10)

        info = QLabel(
            f'<b>Window:</b> {t_start_per:g}–{t_end_per:g} PER '
            f'({n_periods:g} periods, PER = {per_f:g})<br>'
            f'<b>Total flip-flop power:</b> {total_power_w * 1e6:.4f} µW<br>'
            + (f'<b>Not listed:</b> {n_omitted} instances with no STATE node '
               f'or an undefined change counter<br>' if n_omitted else '')
            + f'<b>Report file:</b> {report_path.name}'
        )
        info.setWordWrap(True)
        root.addWidget(info)
        root.addSpacing(6)

        headers = ['Instance', 'Changes', 'Activity', 'Power (µW)']
        tbl = QTableWidget(len(report_items) + 1, len(headers))
        tbl.setHorizontalHeaderLabels(headers)
        tbl.setEditTriggers(QAbstractItemView.NoEditTriggers)
        tbl.setSelectionMode(QAbstractItemView.SingleSelection)
        tbl.verticalHeader().setVisible(False)
        tbl.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        hdr = tbl.horizontalHeader()
        hdr.setSectionResizeMode(0, QHeaderView.Stretch)
        hdr.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        hdr.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        hdr.setSectionResizeMode(3, QHeaderView.ResizeToContents)

        def _cell(text, align=Qt.AlignRight | Qt.AlignVCenter, bold=False):
            item = QTableWidgetItem(text)
            item.setTextAlignment(align)
            if bold:
                font = QFont(item.font())
                font.setBold(True)
                item.setFont(font)
            return item

        for row, item in enumerate(report_items):
            activity_text = f"{item['activity']:.4f}" if item['activity'] is not None else 'n/a'
            power_w = item.get('power_w')
            power_text = f"{power_w * 1e6:.4f}" if power_w is not None else 'n/a'
            tbl.setItem(row, 0, _cell(item['instance'], Qt.AlignLeft | Qt.AlignVCenter))
            tbl.setItem(row, 1, _cell(str(item['chngs'])))
            tbl.setItem(row, 2, _cell(activity_text))
            tbl.setItem(row, 3, _cell(power_text))

        total_row = len(report_items)
        tbl.setItem(total_row, 0, _cell('TOTAL', Qt.AlignLeft | Qt.AlignVCenter, bold=True))
        tbl.setItem(total_row, 1, _cell('', bold=True))
        tbl.setItem(total_row, 2, _cell('', bold=True))
        tbl.setItem(total_row, 3, _cell(f'{total_power_w * 1e6:.4f}', bold=True))

        tbl.resizeRowsToContents()
        root.addWidget(tbl)

        root.addSpacing(8)
        btn_row = QHBoxLayout()
        close_btn = QPushButton('Close')
        close_btn.clicked.connect(dlg.accept)
        btn_row.addStretch()
        btn_row.addWidget(close_btn)
        root.addLayout(btn_row)

        dlg.exec()

    def _power_hierarchy_nodes(self, module_name: str, simulator: str,
                               t_start_per: float, n_periods: float):
        """(nodes, top, window) of the Power Hierarchy report for the last digital run, without a
        dialog: nodes {circIndxs: {path, name, cell, power_w, leak_w, children}}, top the design's
        node. Shared by Simulation > Power Hierarchy Rprt and block_power.py (2026-11-20)."""
        loaded = self._load_digital_chngs(module_name, simulator, compact=True)
        if loaded is None:
            return None
        core = self._compute_digital_power_core(
            [], module_name, simulator,
            start_after_spec=(t_start_per, 'PER'), n_periods=n_periods,
            preloaded_chngs=loaded, all_scopes=True,
        )
        if core is None:
            return None
        results_full, window, _skipped = core
        pwr_by_path = {ip: pwr_w for ip, _label, _iavg, pwr_w, _ceq in results_full}

        # circIndxs -> (inst_path, instance name, cell type), as the core built them.
        circuit_lib_dir = Path(loaded[2]).parent / 'CircuitLib'

        _read_yml = power_utils.read_yml_cached

        type_by_scope = {ci: mod for ci, mod, _d in
                         power_utils.walk_hierarchy(module_name, circuit_lib_dir, _read_yml)}
        names = power_utils.build_inst_paths(module_name, circuit_lib_dir, _read_yml)
        nodes: dict[tuple[int, ...], dict] = {}
        for ci, full in names.items():
            if len(ci) < 2 or ci not in type_by_scope:
                continue
            segs = full.split('.')[2:]
            ip = '.'.join([self._root_key] + [x.lower() for x in segs])
            nodes[ci] = {
                'ci': ci, 'path': '.'.join(segs) or module_name,
                'name': segs[-1] if segs else module_name,
                'cell': type_by_scope[ci], 'power_w': pwr_by_path.get(ip, 0.0),
                'leak_w': (window.get('leak_w') or {}).get(ip, 0.0),
                'children': [],
            }
        # Cells with no power to estimate (DG_TILO, DG_TIHI, RES, ...: exempt in
        # library_status.yml) are left out, with everything below them.
        exempt = cell_inventory.power_exempt_cells()
        drop = [ci for ci, nd in nodes.items() if nd['cell'] in exempt]
        nodes = {ci: nd for ci, nd in nodes.items()
                 if not any(ci[:len(d)] == d for d in drop)}
        for ci, nd in nodes.items():
            if len(ci) > 2 and ci[:-1] in nodes:
                nodes[ci[:-1]]['children'].append(nd)
        for nd in nodes.values():
            nd['children'].sort(key=lambda c: -c['power_w'])
        top = nodes.get((0, 0))
        if top is None:
            self._status.refusal('power_hierarchy_nodes', module_name=module_name)
            return None
        return nodes, top, window

    def _on_power_hierarchy_report(self):
        """Simulation -> Power Hierarchy Rprt: ALL-mode power of every
        instance in the last iVerilog/Swift run, as a tree with each level
        sorted from most to least power, plus flat leaf-cell and per-cell-
        type rankings. Unlike the Activity Report (flip-flops only, REGS
        mode) it covers async cells, so it works for a design with no
        registers (TST_CLA16). Each instance's number is what Measure ->
        Power reports for it selected on its own (_compute_digital_power_
        core, all_scopes=True); written to <project>/<module>_power_hier.yml.
        """
        from PySide6.QtWidgets import (
            QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QTabWidget,
            QTreeWidget, QTreeWidgetItem, QTableWidget, QTableWidgetItem,
            QHeaderView, QAbstractItemView,
        )
        from PySide6.QtGui import QColor
        from PySide6.QtCore import Qt

        if self._last_verilog_module is None:
            self._status.refusal('on_power_hierarchy_report')
            return
        module_name = self._last_verilog_module
        simulator = self._last_verilog_simulator or 'iVerilog'

        specs_path = self._last_verilog_specs_path or _ensure_specs_file(
            module_name, simulator)
        specs = (rd_yml(str(specs_path)) if Path(specs_path).exists() else {}) or {}
        constants = specs.get('Constants') or {}
        if not isinstance(constants, dict):
            constants = {str(it[0]): it[1] for it in constants
                         if isinstance(it, (list, tuple)) and len(it) == 2}
        full_run_n_periods = 1.0
        try:
            per_ps = float(constants.get('PER', 1000.0))
            full_run_n_periods = _waveform_expr_to_ps(
                specs.get('FinishTime', '64*PER'), {'PER': per_ps}) / per_ps
        except Exception:
            pass

        win_dlg = ActivityWindowDialog(
            parent=self._win, prefs=self._activity_rprt_prefs,
            default_duration_periods=full_run_n_periods,
            title='Power Hierarchy Report Window',
        )
        if not win_dlg.exec():
            return
        self._activity_rprt_prefs = win_dlg.save_prefs()
        wrt_yml(str(self._activity_rprt_prefs_path), self._activity_rprt_prefs)

        T = _per_from_params(self._params) or 1e-9
        t_start_per = _spec_to_periods(win_dlg.start_after_spec(), T)
        n_periods = max(0.1, _spec_to_periods(win_dlg.duration_spec(), T))

        got = self._power_hierarchy_nodes(module_name, simulator, t_start_per, n_periods)
        if got is None:
            return
        nodes, top, window = got
        total_w = top['power_w']

        def _pct(w):
            return 100.0 * w / total_w if total_w else 0.0

        # Energy on nets owned by an instance itself (driven from outside its
        # children, e.g. the testbench's inputs into the top level): the gap
        # between it and the sum of its children.
        def _own_w(nd):
            return nd['power_w'] - sum(c['power_w'] for c in nd['children'])

        leaves = sorted((nd for nd in nodes.values() if not nd['children']),
                        key=lambda nd: -nd['power_w'])
        by_type: dict[str, dict] = {}
        for nd in leaves:
            ent = by_type.setdefault(nd['cell'], {'count': 0, 'power_w': 0.0})
            ent['count'] += 1
            ent['power_w'] += nd['power_w']
        type_rows = sorted(by_type.items(), key=lambda kv: -kv[1]['power_w'])

        def _yml_tree(nd):
            out = {'instance': nd['path'], 'cell': nd['cell'],
                   'power_w': float(nd['power_w']), 'leak_w': float(nd['leak_w']),
                   'pct': round(_pct(nd['power_w']), 3)}
            if nd['children']:
                out['own_nets_w'] = float(_own_w(nd))
                out['children'] = [_yml_tree(c) for c in nd['children']]
            return out

        report_path = self._proj_dir / f'{module_name}_power_hier.yml'
        try:
            wrt_yml(str(report_path), {
                'module': module_name,
                'simulator': simulator,
                'capac_mode': 'ALL',
                't_start_per': float(t_start_per),
                'n_periods': float(n_periods),
                'raw_file': window['raw_file'],
                'total_power_w': float(total_w),
                'total_leak_w': float(top['leak_w']),
                'by_cell_type': [
                    {'cell': cell, 'count': ent['count'], 'power_w': float(ent['power_w']),
                     'pct': round(_pct(ent['power_w']), 3)} for cell, ent in type_rows],
                'leaf_cells': [
                    {'instance': nd['path'], 'cell': nd['cell'],
                     'power_w': float(nd['power_w']), 'leak_w': float(nd['leak_w']),
                     'pct': round(_pct(nd['power_w']), 3)}
                    for nd in leaves],
                'hierarchy': _yml_tree(top),
            })
        except Exception as exc:
            self._status.dialog('on_power_hierarchy_report_2', exc=exc)
            return
        self._status.result('on_power_hierarchy_report_3', module_name=module_name, power_uw=f'{total_w * 1000000.0:.4f}')

        # ── Dialog: hierarchy tree / leaf cells / by cell type ─────────────────
        dlg = QDialog(self._win)
        dlg.setWindowTitle(f'Power Hierarchy Report — {module_name}')
        dlg.resize(760, 560)
        root = QVBoxLayout(dlg)
        root.setContentsMargins(10, 10, 10, 10)
        info = QLabel(
            f'<b>Window:</b> {t_start_per:g}–{t_start_per + n_periods:g} PER '
            f'({n_periods:g} periods) &nbsp; <b>Simulator:</b> {simulator} '
            f'&nbsp; <b>Mode:</b> ALL<br>'
            f'<b>Total power:</b> {total_w * 1e6:.4f} µW &nbsp; '
            f'<b>Report file:</b> {report_path.name}')
        info.setWordWrap(True)
        root.addWidget(info)

        _num = Qt.AlignRight | Qt.AlignVCenter
        tabs = QTabWidget()
        root.addWidget(tabs)

        tree = QTreeWidget()
        tree.setHeaderLabels(['Instance', 'Cell', 'Power (µW)', '% of total'])
        tree.setUniformRowHeights(True)

        def _add(parent_item, nd, depth):
            it = QTreeWidgetItem(parent_item, [
                nd['name'], nd['cell'], f"{nd['power_w'] * 1e6:.4f}",
                f"{_pct(nd['power_w']):.1f}"])
            it.setTextAlignment(2, _num)
            it.setTextAlignment(3, _num)
            it.setToolTip(0, nd['path'])
            if nd['children']:
                own = _own_w(nd)
                if abs(own) > 1e-3 * max(abs(nd['power_w']), 1e-18):
                    rows = nd['children'] + [{'own': own}]
                    rows.sort(key=lambda c: -(c['own'] if 'own' in c else c['power_w']))
                else:
                    rows = nd['children']
                for c in rows:
                    if 'own' in c:
                        o = QTreeWidgetItem(it, [
                            '(nets at this level)', '', f"{c['own'] * 1e6:.4f}",
                            f"{_pct(c['own']):.1f}"])
                        o.setTextAlignment(2, _num)
                        o.setTextAlignment(3, _num)
                        o.setForeground(0, QColor('gray'))
                    else:
                        _add(it, c, depth + 1)
            it.setExpanded(depth < 1)
            return it

        _add(tree, top, 0)
        tree.header().setSectionResizeMode(0, QHeaderView.Stretch)
        for col in (1, 2, 3):
            tree.header().setSectionResizeMode(col, QHeaderView.ResizeToContents)
        tabs.addTab(tree, 'Hierarchy')

        def _table(headers, rows):
            tbl = QTableWidget(len(rows), len(headers))
            tbl.setHorizontalHeaderLabels(headers)
            tbl.setEditTriggers(QAbstractItemView.NoEditTriggers)
            tbl.verticalHeader().setVisible(False)
            for r, vals in enumerate(rows):
                for c, v in enumerate(vals):
                    cell = QTableWidgetItem(v)
                    cell.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter if c < 2 else _num)
                    tbl.setItem(r, c, cell)
            tbl.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
            for c in range(1, len(headers)):
                tbl.horizontalHeader().setSectionResizeMode(c, QHeaderView.ResizeToContents)
            tbl.resizeRowsToContents()
            return tbl

        tabs.addTab(_table(
            ['Instance', 'Cell', 'Power (µW)', '% of total'],
            [[nd['path'], nd['cell'], f"{nd['power_w'] * 1e6:.4f}",
              f"{_pct(nd['power_w']):.1f}"] for nd in leaves]), 'Leaf cells')
        tabs.addTab(_table(
            ['Cell', 'Count', 'Total (µW)', 'Avg (µW)', '% of total'],
            [[cell, str(ent['count']), f"{ent['power_w'] * 1e6:.4f}",
              f"{ent['power_w'] / ent['count'] * 1e6:.4f}", f"{_pct(ent['power_w']):.1f}"]
             for cell, ent in type_rows]), 'By cell type')

        btn_row = QHBoxLayout()
        expand_btn = QPushButton('Expand All')
        expand_btn.clicked.connect(tree.expandAll)
        close_btn = QPushButton('Close')
        close_btn.clicked.connect(dlg.accept)
        btn_row.addWidget(expand_btn)
        btn_row.addStretch()
        btn_row.addWidget(close_btn)
        root.addLayout(btn_row)
        dlg.exec()

    def _on_write_chngs_yaml(self):
        """Simulation menu -> Write Yaml: export the current Chngs/Map JSON
        dump as human-readable YAML, on demand.

        Chngs.json/Map.json (see _load_digital_chngs) are the working format
        because a large Chngs dump makes YAML's read/write cost dominate
        every measurement; this action pays that cost exactly once, only
        when a human actually wants to inspect the file, writing
        `<...>Chngs.yml` / `<...>Map.yml` alongside the JSON via the same
        wrt_yml() used everywhere else in this codebase for hand-inspectable
        YAML -- the on-disk *content* is unaffected by this feature, only
        the format and how often it's produced.
        """
        module_name = self._last_verilog_module or self._sym_name
        simulator = self._last_verilog_simulator or 'iVerilog'

        loaded = self._load_digital_chngs(module_name, simulator)
        if loaded is None:
            return
        chngs, _per_ps, _dump_dir, chngs_path = loaded

        map_path = chngs_path.parent / chngs_path.name.replace('Chngs.json', 'Map.json')
        map_data = {}
        if map_path.exists():
            try:
                with open(map_path) as f:
                    map_data = json.load(f)
            except Exception as exc:
                self._status.dialog('on_write_chngs_yaml', map_path_name=map_path.name, exc=exc)
                return

        chngs_yaml_path = chngs_path.with_suffix('.yml')
        map_yaml_path = map_path.with_suffix('.yml')
        try:
            wrt_yml(str(chngs_yaml_path), chngs)
            wrt_yml(str(map_yaml_path), map_data)
        except Exception as exc:
            self._status.dialog('on_write_chngs_yaml_2', exc=exc)
            return

        self._status.result('wrote_chngs', chngs=chngs_yaml_path.name, map=map_yaml_path.name)

    def _save_verilog_display_selection(self):
        """Write the checked Display nodes (Verilog hierarchy) to a file that
        gen_verilog_tb.py's independent process reads at View Sim time, so
        the Native viewer shows exactly the signals selected here — at any
        depth — instead of falling back to its built-in top-level-only
        heuristic.
        """
        display_nodes = collect_display_nodes()  # {inst_path: [node, ...]}
        signals: list[str] = []
        for inst_path, nodes in display_nodes.items():
            if not inst_path.startswith(self._root_key):
                continue
            scope = self._verilog_scope_for_path(inst_path)
            if scope is None:
                continue
            for node in nodes:
                if node.startswith('I('):  # branch currents: no Verilog analog
                    continue
                sel = _node_states[inst_path][node].get('elements')
                if sel:         # some elements of a 2-d bus only: C[3], C[0]
                    signals += [f'{scope}.{node}[{k}]' for k in sel]
                else:
                    signals.append(f'{scope}.{node}')

        sel_path = self._proj_dir / 'verilog_display_nodes.yml'
        wrt_yml(str(sel_path), signals)

    def _save_shown_nodes(self):
        """Arch Sim: write the Display ticks before a run and before its viewer opens (designer, 2026-12-28:
        XE of TST_LDI_ADAPT2 was ticked but not shown). In the Spice hierarchy the ticks are Spice nodes: the
        list of the last Verilog selection is kept."""
        if self._hierarchy_kind == 'verilog':
            self._save_verilog_display_selection()

    def _on_display_btn(self, raise_viewer: bool = True):
        if self._hierarchy_kind == 'verilog':
            self._save_verilog_display_selection()
            module_name = self._last_verilog_module
            specs_path  = self._last_verilog_specs_path
            if self._last_verilog_simulator in _ARCH_SIMS:
                # an Arch Sim run leaves _last_verilog_module alone (Measure Power needs an iVerilog or Swift run)
                module_name, specs_path = self._sym_name, _ensure_specs_file(self._sym_name, 'iVerilog')
            if module_name is None or specs_path is None:
                self._status.refusal('on_display_btn')
                return
            # Re-derive dat_files from the existing VCD/dump and refresh the
            # already-open viewer -- no re-simulation needed, since the newly
            # checked nodes were already recorded by the last run.
            self._open_verilog_viewer(
                module_name, specs_path, simulator=self._last_verilog_simulator
            )
            return
        viewer = self._current_viewer
        if viewer is None:
            # No viewer yet this session: open the project's existing results
            # (e.g. a long run from an earlier session) instead of refusing.
            raw_path = (self._raw_file_path if self._raw_file_path is not None
                        else self._proj_dir / (self._sym_name + '.raw'))
            if raw_path is None or not raw_path.exists():
                self._status.refusal('on_display_btn_2')
                return
            try:
                with open(raw_path, 'rb') as fh:
                    header = fh.read(1024).decode('latin-1')
            except OSError as exc:
                self._status.dialog('on_display_btn_3', raw_path_name=raw_path.name, exc=exc)
                return
            if 'Plotname: Transient Analysis' not in header:
                self._status.refusal('on_display_btn_4', raw_path_name=raw_path.name)
                return
            stamp = datetime.fromtimestamp(raw_path.stat().st_mtime).strftime('%Y-%m-%d %H:%M')
            size_mb = raw_path.stat().st_size / 1e6
            print(f'[run_sim_ui] Display: opening existing {raw_path} '
                  f'({size_mb:,.0f} MB, written {stamp})')
            self._status.busy('opening_results', size=f'{size_mb:,.0f}')
            self._win.repaint()
            self._open_tran_viewer(raw_path)
            return
        raw_path = self._last_raw_path
        if raw_path is None or not raw_path.exists():
            self._status.refusal('on_display_btn_5')
            return
        signal_groups = _collect_display_wave_groups(
            self._top, _load_raw_trace_names(raw_path)
        )
        supply_grp = _supply_wave_group(_flat_file_mode)
        if supply_grp:
            signal_groups = [supply_grp] + signal_groups
        viewer.sync_display(str(raw_path), signal_groups)
        if raise_viewer:
            if viewer.isMinimized():
                viewer.showNormal()
            else:
                viewer.show()
            viewer.raise_()
            viewer.activateWindow()
        if signal_groups:
            self._status.ready()
        else:
            self._status.refusal('on_display_btn_6')

    # ── help / about ──────────────────────────────────────────────────────────

    def _show_help(self):
        from PySide6.QtWidgets import (
            QDialog, QVBoxLayout, QHBoxLayout, QTextEdit, QPushButton,
        )
        from PySide6.QtGui import QFont

        help_text = (
            'NgSpice Sim UI — Operating Modes\n'
            '══════════════════════════════════════════\n\n'
            'QUICK START: CREATING A DIGITAL TESTBENCH\n'
            '  This example walks through generating a new Verilog testbench for a\n'
            '  digital cell and editing an input waveform before simulation.\n\n'
            '  1. Switch the Simulator combo at the bottom of the window to iVerilog or Swift.\n'
            '  2. Click Simulation → Edit Verilog (Ctrl+V).  The first time a module\n'
            '     is edited, the "Run Generated Settings" dialog opens.  Use it to:\n'
            '       • Classify each port as clock / reset / data input / output.\n'
            '       • Set PER (clock period) and FinishTime.\n'
            '       • Set the initial value of each input at time 0.\n'
            '     Closing the dialog saves the specs file automatically.\n'
            '  3. Edit the input waveforms.  In the waveform editor, select an input\n'
            '     row and use one of these approaches:\n\n'
            '       a) Edit edges directly:\n'
            '            • Shift+click or a+click on a waveform to add a transition.\n'
            '            • Ctrl+click or d+click on an edge to delete it.\n'
            '            • Drag an edge left/right to move it; all edits snap to 0.1 PER.\n'
            '            • Press Ctrl+S to save your edits.\n\n'
            '       b) Generate a counting sequence:\n'
            '            • Right-click an editable input row and choose\n'
            '              Generate Counting Sequence…, or use Waves → Generate\n'
            '              Counting Sequence… in the menu.\n'
            '            • Fill in: Start value, Final value, Time increment (e.g. 1*PER),\n'
            '              and Value increment (e.g. 1).\n'
            '            • Choose Replace to overwrite the selected signal, or Merge to\n'
            '              combine the sequence with existing transitions.\n'
            '            • Values are masked to the signal width; a 1-bit signal counting\n'
            '              from 0 to 16 produces 0, 1, 0, 1, …\n'
            '            • Press Ctrl+S to save.\n\n'
            '       c) Create a repeating periodic pattern:\n'
            '            • Right-click an editable input row and choose Set Repeating\n'
            '              Pattern…, or use Waves → Set Repeating Pattern… in the menu.\n'
            '            • Set CLK periods per input period (default 8, range 1–256).\n'
            '            • Set Pattern delay (default 0).  This many clock periods keep\n'
            '              the signal at its initial value before the first repeating\n'
            '              period begins.\n'
            '            • Edit one period inside the dialog with the same Shift+click,\n'
            '              a+click, Ctrl+click, drag, etc. gestures as the main editor.\n'
            '            • Click OK.  The single period is tiled from time 0 to FinishTime.\n'
            '            • Press Ctrl+S to save.\n'
            '  4. Choose the simulator.  Use the Simulator combo at the bottom\n'
            '     of the main window (Spice / iVerilog / Swift).  The same choice\n'
            '     is reflected in the Run Generated Settings dialog.\n'
            '  5. Press Run Simulation (Ctrl+R).  The testbench is generated and run,\n'
            '     and the waveform viewer opens with the selected output nodes.\n'
            '  6. To change inputs later, re-open Edit Verilog, click Edit Sigs…, or\n'
            '     right-click an input row in the waveform editor.\n\n'
            '──────────────────────────────────────────\n\n'
            'SYMBOL MODE  (vy run_sim_ui.py INV4_1X1)\n'
            '  Symbol Mode is intended to help quickly generate top-level\n'
            '  testbenches for simple circuits.  Before using it:\n'
            '    1. Create an xschem schematic with ipins, opins (and iopins\n'
            '       as needed) and the circuit to be tested.\n'
            '    2. In xschem, press "a" to generate a symbol (.sym) for the\n'
            '       top-level schematic.  The symbol is created in the same\n'
            '       directory; you may move it (e.g. to ../sym) and edit it.\n'
            '    3. Run:  vy run_sim_ui.py <Symbol_Name>\n'
            '       This generates a testbench in a new ../<Symbol_Name>/\n'
            '       directory and opens the UI.\n\n'
            '  The UI locates the .sym/.sch files, runs xschem to generate\n'
            '  a SPICE netlist, and opens the hierarchy tree.\n'
            '  • "Redo Netlist" re-invokes xschem to pick up schematic edits.\n'
            '  • No testbench file is written to disk until Run is pressed.\n\n'
            'FILE MODE  (vy run_sim_ui.py path/to/testbench.sp)\n'
            '  Provide a path to an existing testbench file (.sp/.spice/.cir).\n'
            '  The UI parses the testbench and the .inc netlist for hierarchy.\n'
            '  If the netlist carries a "** sch_path:" header, xschem is\n'
            '  invoked automatically to refresh it from the current schematic.\n'
            '  • "Reload Ntlst" re-reads the netlist from disk after external\n'
            '    edits (e.g. saved from xschem) without re-running the full UI.\n'
            '  • "Save As…" (File menu) saves the testbench under a new name.\n\n'
            'NO-ARG MODE  (vy run_sim_ui.py)\n'
            '  A symbol chooser dialog opens so you can browse xschem library\n'
            '  paths and pick a cell interactively.\n\n'
            'VERILOG CELL REFRESH  (vy run_sim_ui.py --refresh-verilog [CELL ...])\n'
            '  Cells whose symbol sets verilog_netlist=true (MTCH4, CNTRM8, …)\n'
            '  are netlisted by xschem into verilogParse/ver_lib/<Cell>.v.\n'
            '  Every Verilog run (startup, Run Simulation, Redo Ntlst)\n'
            '  re-netlists any such cell whose .sch/.sym is newer than its\n'
            '  ver_lib file — look for "[ver_lib] … re-netlisting" in the log.\n'
            '  --refresh-verilog forces it for the named cells (or every\n'
            '  stale cell if none are named) and exits.\n'
            '  Only modules this testbench uses are rebuilt; other not-clean\n'
            '  ver_lib modules are listed once as "left alone".\n'
            '  See docs/Regen_Verilog.md.\n\n'
            '──────────────────────────────────────────\n'
            'SIMULATOR SELECTOR  (Simulator combo, bottom bar)\n'
            '  Selects which simulator Run Simulation (Ctrl+R) will invoke.\n'
            '  The Hierarchy combo is kept in sync (Spice ↔ Verilog) because\n'
            '  the displayed node names must match the simulator\'s naming.\n\n'
            '  "Run Simulation" (Ctrl+R) dispatches by simulator:\n'
            '    Spice    — runs ngspice on the SPICE netlist and opens the\n'
            '               NgSpice Waveform Viewer. The window stays live\n'
            '               while ngspice runs: the status bar shows elapsed\n'
            '               time and the button reads "Stop Simulation"\n'
            '               (also Ctrl+R) to abort; other controls are\n'
            '               disabled until the run ends. ngspice\'s per-time-\n'
            '               point "Reference value" lines are not echoed\n'
            '               to the terminal (only a count of them).\n'
            '  Before a Spice .tran run starts, its run time and .raw size\n'
            '  are estimated (≈ k × transistors × time points, time points\n'
            '  ≈ tstop / tstep; .raw = points × saved vectors × 8 bytes) and\n'
            '  printed as "[sim_estimate] …". If the run would take longer\n'
            '  than sim_warn_minutes (default 5) or ngspice_timeout, or write\n'
            '  more than sim_warn_raw_gb of .raw (default 2) — both settable\n'
            '  in run_sim_ui.cfg — a dialog offers Run anyway / Change time\n'
            '  step… / Cancel, with the tstep that would fit. k recalibrates\n'
            '  from every finished run (~/.xschem/sim_time_calibration.yml);\n'
            '  after each run the terminal shows estimated vs actual time.\n'
            '  The last run\'s wall and CPU time (any simulator) are kept\n'
            '  per project in <project>/last_sim_time.yml, and the terminal\n'
            '  shows them as "[sim_time] … s (CPU … s)"; CPU above wall time\n'
            '  means several cores were used. While a run takes over 4 s\n'
            '  the status line shows "~N s left" (docs/status_line.yml).\n'
            '    iVerilog — regenerates the Verilog netlist, then runs the\n'
            '               Icarus Verilog testbench.\n'
            '    Swift    — regenerates the Verilog netlist, then runs the\n'
            '               Swift/TwosCmplt simulator.\n'
            '      • First run for a module (no <tb>/VerilogSpecs/ or SimSpcs/<module>.yml\n'
            '        yet) — opens gen_verilog_tb.py\'s "Run Generated Settings"\n'
            '        review dialog so port classifications, PER/FinishTime,\n'
            '        and init values can be configured before anything runs.\n'
            '      • Every later run — skips that dialog, re-expands and\n'
            '        re-runs the testbench directly from the persisted specs,\n'
            '        then automatically opens the waveform viewer\n'
            '        showing whichever nodes are checked Display in the tree.\n\n'
            '  "Edit Verilog" (Simulation menu, Ctrl+V) — always opens the\n'
            '  review dialog on demand, to change port classifications, PER,\n'
            '  FinishTime, or a port\'s init value (e.g. FRQ). Save Inputs (there\n'
            '  or in its Waveform Editor) saves, closes and returns here with\n'
            '  Run Simulation focused; Close/X/Ctrl+Q/Esc discard. It does not\n'
            '  simulate -- Run Simulation is the only place that does.\n\n'
            '  "Edit Inputs ▾ → View Specs File" opens the spec YAML\n'
            '  (<tb>/VerilogSpecs/<module>.yml for iVerilog) in $EDITOR.\n\n'
            '  "Edit Inputs ▾ → Coverage…" (any simulator) generates Binary\n'
            '  Count / Gray Code Count / Random Inputs stimulus for every\n'
            '  driven input (all inputs except VDD/VSS, or except VDD/VSS/\n'
            '  INIT/CP/CN/CLK when circuit=sync) — written as PWL sources in\n'
            '  Spice mode, or as digital TimeSpcs stimulus in iVerilog/Swift\n'
            '  mode. See docs/Coverage_Testbenches.md at the repo root.\n\n'
            '  In iVerilog / Swift mode:\n'
            '    "Edit Sigs…" opens the same review dialog as Edit Verilog\n'
            '      (there is no SPICE-style source dialog for Verilog ports).\n'
            '    "Redo Ntlst" regenerates only the Verilog netlist — it does\n'
            '      not touch SPICE state or flip Hierarchy back to Spice.\n'
            '    "Show Netlist" opens the actual simulated testbench\n'
            '      (~/.xschem/simulations/<module>_tb.v), not the raw\n'
            '      schematic-exported netlist.\n\n'
            '  Closing the waveform viewer window leaves this main window\n'
            '  open (change the circuit, run again; Display reopens it).\n'
            '  Both viewers share the same Ctrl+W "close" shortcut.\n\n'
            '──────────────────────────────────────────\n'
            'TREE CONTEXT MENU  (right-click an instance)\n'
            '  Save All / Display All        — mark every node of THIS\n'
            '    instance only (does not recurse into children).\n'
            '  Save All (+ Children) / Display All (+ Children) — mark THIS\n'
            '    instance and its direct children (one level down only).\n'
            '  Clear Display                 — clear display for THIS\n'
            '    instance only.\n'
            '  Clear Saves                   — clear save for THIS instance\n'
            '    and every descendant instance (fully recursive).\n'
            '  Clear All (+ Children)        — clear save, display and power\n'
            '    probes for THIS instance and every descendant instance.\n'
            '  Probe Power / Probe Children — inject VCP probes on\n'
            '    this instance, or on every direct child, for power measurement.\n\n'
            '──────────────────────────────────────────\n'
            'COMMON WORKFLOW\n'
            '  1. Select nodes in the hierarchy tree to add Display / Supply\n'
            '     Current probes.\n'
            '  2. Configure sources and parameters in the right-hand panel.\n'
            '  3. Press "Run Simulation" (Ctrl+R).\n'
            '  4. Press "Display" to open the waveform viewer.\n'
            '  5. Press "Display Pwr" to review supply current / power / Ceq.\n'
            '  6. "Revert Ntlst" removes injected VCP probes from the netlist.\n\n'
            '──────────────────────────────────────────\n'
            'MEASUREMENTS  (Measure menu)\n\n'
            'DELAY  (Measure > Delay...)\n'
            '  Before opening the dialog, run a simulation and press Display\n'
            '  so the waveform viewer is open with at least two signals visible.\n\n'
            '  The dialog has two columns — TRIGGER and TARGET — each listing\n'
            '  every currently-displayed signal.  Select one signal per column\n'
            '  with a radio button and choose the edge direction:\n'
            '    Rise  — threshold crossing from low to high\n'
            '    Fall  — threshold crossing from high to low\n'
            '    Cross — either edge (first crossing in either direction)\n\n'
            '  Two targets may be selected simultaneously.  When two targets\n'
            '  are chosen (e.g. QP1 and QN1), the dialog reports individual\n'
            '  delays (DCLK2QP1, DCLK2QN1) and the larger of the two under a\n'
            '  common-prefix key (DCLK2Q).\n\n'
            '  "Measure after" — crossings before this time are ignored.  Use\n'
            '  this to skip the settling transient at the start of the run.\n'
            '  Units: Per (clock periods, default), ps, ns, µs.\n'
            '  "Per" multiplies the entered number by the clock period read from\n'
            '  the PER or FCLK circuit parameter.  Example: 1.5 Per waits 1.5\n'
            '  clock periods before the measurement window opens.\n\n'
            '  "Check 2 Edges" (flip-flop mode) — when checked, each target is\n'
            '  measured at two consecutive threshold crossings.  The first delay\n'
            '  uses the 1st trigger edge as reference; the second delay uses the\n'
            '  next trigger edge (same direction) as reference.  The larger of\n'
            '  the two delays is reported for each target, capturing the\n'
            '  difference between CLK→Q-rise and CLK→Q-fall in a single run.\n\n'
            '  Dialog selections (trigger, target, edges, "Measure after",\n'
            '  "Check 2 Edges") are remembered across Redo Netlist / re-simulate\n'
            '  cycles so the same measurement can be repeated without re-clicking.\n\n'
            '  The crossing threshold is VDD/2.  Delay is measured from the\n'
            '  trigger crossing to the target crossing.\n\n'
            '  Outcomes:\n'
            '    Success — a result dialog reports trigger time(s), target time(s),\n'
            '      and delay(s).  Results are saved to Measurements.yml.\n'
            '    No crossing found — a "Delay Debug" subplot is appended to the\n'
            '      waveform viewer showing both waveforms with their VDD/2 threshold\n'
            '      lines so you can see why the crossing was missed ("Measure after"\n'
            '      past the last transition, signal does not reach threshold, etc.).\n'
            '      Delete the subplot when done (Shift+DblClick its label).\n'
            '    Signal not in raw file — an error dialog names the missing signal.\n'
            '      Enable Display for that node and re-run the simulation.\n\n'
            'POWER  (Measure > Power...)\n'
            '  Before measuring, ensure supply probes are active and the\n'
            '  simulation has been run.  Two probe types are supported:\n\n'
            '  VCP (supply current probe)\n'
            '    Right-click a circuit in the hierarchy tree and choose\n'
            '    "Add Supply Probe".  This injects a 0 V series voltage source\n'
            '    (VCP) into the netlist at the supply pin.  Re-run the simulation,\n'
            '    then open Measure > Power and select the probed instance.\n'
            '    "Revert Ntlst" removes all injected VCP probes.\n\n'
            '  Behavioral probe (IDL_INV1)\n'
            '    For cells that export a behavioral current signal (IDL_INV1 type).\n'
            '    The unsigned charge |Q| = integral of |i(t)| dt over the window\n'
            '    is used directly, so a charge pulse and a discharge pulse always\n'
            '    add rather than risk cancelling (each contributes positive energy\n'
            '    C*(dV)^2/2, regardless of current direction or which half-period\n'
            '    it falls in).\n\n'
            '  Ceq (both probe types)\n'
            '    Ceq = |Q| / (n_events * VDD), where n_events is the number of\n'
            '    real switching transitions actually detected in the current\n'
            '    trace — NOT a fixed "2 per period" or "1 per period" guess.\n'
            '    Different testbenches use different clock-pulse conventions\n'
            '    and different cells only respond to one edge direction, so the\n'
            '    edge count is measured, not assumed.  See docs/ceq_formulas.md for\n'
            '    the detection heuristic and its known limitations.  Iavg and\n'
            '    Pwr do not depend on n_events — they are already correct time\n'
            '    averages over the window regardless of transition count.\n\n'
            '  Integration window parameters (bottom of dialog):\n\n'
            '  "Start after" — time before which the integration does not start.\n'
            '    Unit options: PER (clock periods), ps, ns, µs.\n'
            '    Default: 1.9 PER — starts 0.1 period before the 2nd CLK rising\n'
            '    edge, where supply current is near zero, giving a clean window.\n'
            '    Increase this to skip additional settling periods if needed.\n\n'
            '  "N periods" — number of complete clock periods to average over.\n'
            '    Default: 1.  Increase to reduce noise in the averaged result.\n'
            '    The full window is integrated for both probe types.\n\n'
            '  Window settings are remembered across dialog opens.\n\n'
            '  Average current (Iavg), power, and equivalent load capacitance\n'
            '  Ceq are computed and shown in a table.  Results are saved to\n'
            '  Measurements.yml.\n\n'
            'POWER — DIGITAL MODE  (Simulator: iVerilog/Swift, Measure > Power...)\n'
            '  A faster, capacitance-based power estimate driven by VCD transition\n'
            '  counts instead of a fresh SPICE run — this is a different mode from\n'
            '  the VCP/behavioral SPICE probes described above, selected\n'
            '  automatically when the Simulator combo is iVerilog or Swift.\n\n'
            '  Ground-truth SPICE power is measured once per flip-flop and used to\n'
            '  calibrate a per-node capacitance table\n'
            '  (PowerConfig/<TopModule>/capacitances.yml); that table is then\n'
            '  reused for any circuit built from those characterized cells,\n'
            '  without re-running SPICE. Choose ALL mode (every node contributes —\n'
            '  the accurate per-component total) or REGS mode (only CLK/CP/CN/CLKB/STATE\n'
            '  contribute — a cheaper relative estimate for ranking flip-flops as\n'
            '  clock-gating candidates; never compare REGS numbers to SPICE or ALL).\n\n'
            '  The first time a module is measured this way, PowerConfig/<Top>/ and\n'
            '  a spice_calibration.yml scaffold (candidate node names discovered\n'
            '  from the circuit, listed as comments) are created automatically,\n'
            '  with a dialog telling you where to fill in your SPICE measurements.\n'
            '  A later dialog offers to run the calibration solver once the file\n'
            '  has measurements in it but hasn\'t been applied yet.\n\n'
            '  For the full step-by-step procedure — xschem schematic conventions,\n'
            '  SPICE calibration windows, the spice_calibration.yml schema, and\n'
            '  solve_spice_calibration.py — see docs/Verilog_Power_Estimate.md in the\n'
            '  SimLib directory. For the underlying capacitance/energy model and\n'
            '  the ALL vs REGS modes in more depth, see docs/Power_Minimize.md.\n\n'
            'POWER HIERARCHY REPORT  (Simulation > Power Hierarchy Rprt)\n'
            '  iVerilog or Swift. ALL-mode power of every instance -- async\n'
            '  cells included, so it works for a design with no registers --\n'
            '  over a start/duration window. Three tabs:\n'
            '    Hierarchy    -- tree, each level sorted from most to least power;\n'
            '                    "(nets at this level)" is the instance\'s power\n'
            '                    not in any child (nets no child drives, e.g. the\n'
            '                    testbench inputs).\n'
            '    Leaf cells   -- every leaf instance, sorted.\n'
            '    By cell type -- leaf power summed per cell type.\n'
            '  Each instance\'s number is what Measure > Power gives for it alone.\n'
            '  Written to <project>/<module>_power_hier.yml.\n'
            '  (Activity Rprt is the flip-flop-only REGS ranking, iVerilog only.)\n\n'
            'MEASUREMENTS.YML  (written to the project directory)\n'
            '  Every successful measurement is upserted into this file so other\n'
            '  tools can read results without re-running the simulation.\n'
            '  Delay keys use the form D<TRIG>2<TARG> (e.g. DCLK2QP1).\n'
            '  Power VCP key:    "<CIRCUIT> I(<NET>) vcp"  e.g. "XNAND0 I(VDD) vcp"\n'
            '  Power behavioral: "<circuit_label> behavioral"\n'
            '  Re-running the same measurement overwrites the existing entry.\n\n'
            '──────────────────────────────────────────\n'
            'CLOCK PERIOD (PER / FCLK parameter)\n'
            '  Most circuits define a clock period in the .param block:\n'
            '    .param FCLK=10e9          → period = 1/FCLK = 100 ps\n'
            '    .param PER=\'1.0/FCLK\'   → period read directly\n\n'
            '  The period is used throughout the UI:\n'
            '    • Delay dialog: "Measure after" units default to "Per".\n'
            '    • Power dialog: "Start after" and "N periods" use Per.\n'
            '    • Waveform viewer: opens showing the first 20 clock periods\n'
            '      (or the full waveform if shorter), and Ctrl+N normalises\n'
            '      the view to 2 periods centred on the current position.\n\n'
            '  If neither PER nor FCLK is found in the loaded circuit, a\n'
            '  warning dialog appears on startup and 1 ns is assumed.\n\n'
            '──────────────────────────────────────────\n'
            'DIGITAL LIBRARY SELECTION\n'
            '  run_sim_ui.cfg (in the SimLib directory) controls which xschem\n'
            '  digital symbol library is active:\n\n'
            '    dig_lib_path: /path/to/library\n\n'
            '  On startup, run_sim_ui.py writes ~/.xschem/dig_lib_sel.tcl with\n'
            '  this path.  xschemrc sources that file at position 3 in\n'
            '  XSCHEM_LIBRARY_PATH, so xschem picks up the new library on its\n'
            '  next restart.\n\n'
            '  Typical values:\n'
            '    Private source library (default):\n'
            '      /home/martin/.xschem/std28_lib\n'
            '    Distributable library:\n'
            '      /home/martin/IC_Design/Testbenches/NgSpice/SimLib/std_dig_lib\n\n'
            '  To switch: edit dig_lib_path in run_sim_ui.cfg, restart\n'
            '  run_sim_ui.py, then restart xschem.\n\n'
            'Press F1 to show this help at any time.'
        )

        dlg = QDialog(self._win)
        dlg.setWindowTitle('NgSpice Sim UI — Help')
        dlg.setModal(True)
        dlg.resize(900, 750)
        dlg.setSizeGripEnabled(True)
        root = QVBoxLayout(dlg)
        root.setContentsMargins(10, 10, 10, 10)

        text = QTextEdit(dlg)
        text.setReadOnly(True)
        text.setPlainText(local_text(help_text))
        text.setFont(QFont('Monospace', 10))
        text.setLineWrapMode(QTextEdit.LineWrapMode.WidgetWidth)
        root.addWidget(text)

        btn_row = QHBoxLayout()
        btn_row.addStretch(1)
        close_btn = QPushButton('Close')
        close_btn.setDefault(True)
        close_btn.clicked.connect(dlg.accept)
        btn_row.addWidget(close_btn)
        root.addLayout(btn_row)

        dlg.exec()

    def _show_about(self):
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.about(
            self._win,
            'About NgSpice Sim UI',
            'NgSpice Sim UI\n\n'
            'Interactive simulation controller for ngspice batch runs.\n\n'
            'Drives ngspice via a generated testbench, accumulates\n'
            'waveform measurements, and displays results in the\n'
            'NgSpice Waveform Viewer.\n\n'
            'Granite Semi — SimLib',
        )

    # ── close ─────────────────────────────────────────────────────────────────

    def _warn_no_per(self):
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.warning(
            self._win,
            'Period Parameter Missing',
            'Warning: circuit parameter PER not found.\n\n'
            'The period will be assumed to be 1 ns.\n\n'
            'If this is not appropriate, add the parameter PER\n'
            '(or FCLK) to the circuit parameters.',
        )

    def show(self):
        self._win.show()
        if _per_from_params(self._params) is None:
            from PySide6.QtCore import QTimer
            QTimer.singleShot(0, self._warn_no_per)
        result = self._app.exec()
        self._close_review_dialogs()
        self._settings.setValue('main/geometry', self._win.saveGeometry())
        self._settings.setValue('main/simulator', self._simulator_combo.currentText())
        if (self._original_tb_text is not None
                and self._existing_tb_path is not None
                and not self._no_restore
                and not self._editor_mode):
            # editor_mode handles restore/keep via the _QuitFilter dialog
            wrt_file(str(self._existing_tb_path), self._original_tb_text)
            print(f'[run_sim_ui] Restored original: {self._existing_tb_path.name}')
        return result

    def _close_review_dialogs(self):
        """Terminate any open Run Generated Settings (gen_verilog_tb) windows."""
        for proc in self._review_dialog_procs:
            try:
                if proc.poll() is None:
                    proc.terminate()
                    try:
                        proc.wait(timeout=2)
                    except Exception:
                        proc.kill()
            except Exception:
                pass
        self._review_dialog_procs.clear()


# ══════════════════════════════════════════════════════════════════════════════
# Group 6 — Entry point
# ══════════════════════════════════════════════════════════════════════════════

def _main_symbol_mode(sym_name_arg: str | None, app) -> int:
    """Symbol mode: find .sym → run xschem → build hierarchy → open UI."""
    win = build_symbol_window(sym_name_arg)
    if isinstance(win, int):
        return win
    return win.show()


def build_symbol_window(sym_name_arg: str | None):
    """Find the symbol, netlist it with xschem, build the hierarchy and return
    the SimMainWindow -- without entering the Qt event loop (so a batch tool
    such as characterize_cells.py can drive it). Returns an exit code (int)
    on failure, after the same error dialogs as before."""
    from PySide6.QtWidgets import QMessageBox

    lib_paths = parse_xschem_lib_paths()
    if not lib_paths:
        QMessageBox.critical(None, 'Error',
            f'Could not parse XSCHEM_LIBRARY_PATH from {_XSCHEMRC}')
        return 1

    sym_name = sym_name_arg
    if not sym_name:
        chooser = SymbolChooserDialog(lib_paths)
        sym_name = chooser.exec()
        if not sym_name:
            return 0

    print(f'[run_sim_ui] Looking for symbol: {sym_name}')

    sym_file = find_symbol_file(sym_name, lib_paths)
    if sym_file is not None:
        print(f'[run_sim_ui] Found symbol: {sym_file}')
        sch_file = find_sch_for_sym(sym_file)
    else:
        sch_file = None

    if sch_file is None:
        # No .sym, or .sym exists but no matching .sch: search for .sch directly.
        # This covers testbench schematics that have ipin/opin ports but no .sym yet.
        sch_file = find_sch_in_library(sym_name, lib_paths)
        if sch_file is not None:
            print(f'[run_sim_ui] No .sym found; using .sch directly: {sch_file}')
            if sym_file is None:
                generated = generate_symbol_from_schematic(sch_file)
                if generated is not None:
                    sym_file = generated
                    print(f'[run_sim_ui] Generated symbol: {generated}')

    if sch_file is None:
        QMessageBox.critical(None, 'Symbol/Schematic not found',
            f'Could not find {sym_name}.sym or {sym_name}.sch in XSCHEM_LIBRARY_PATH.\n\n'
            f'Searched:\n' + '\n'.join(lib_paths[:6]))
        return 1
    print(f'[run_sim_ui] Found schematic: {sch_file}')
    kind = sim_kind(sch_file, lib_paths, find_sch_for_sym)
    print(f'[run_sim_ui] {kind[0]} simulation: {kind[1]}')
    if kind[0] == DIGITAL:        # lib/model_check.py: a MODEL naming another cell
        for _ln in model_report(model_mismatches(sch_file, lib_paths, find_sch_for_sym)):
            print(_ln)

    pdir, params, options, set_vals = setup_project(sym_name)
    print(f'[run_sim_ui] Project dir: {pdir}')

    print(f'[run_sim_ui] Generating netlist → {pdir}')
    netlist_file = gen_spice_netlist(sch_file, pdir)
    if netlist_file is None:
        QMessageBox.critical(None, 'Netlist generation failed',
            f'xschem failed to generate a SPICE netlist for:\n{sch_file}')
        return 1
    print(f'[run_sim_ui] Netlist: {netlist_file}')

    netlist_text = rd_file(str(netlist_file))
    netlist_text = fix_xschem_netlist(netlist_text)
    netlist_text = fix_model_subckt_names(netlist_text, lib_paths, sym_name)

    rfsh_glbls()
    subckts_pre = parse_spice_subckts(netlist_text)
    pin_orders  = build_pin_order_cache(list(subckts_pre.keys()), sym_name, lib_paths)
    if sym_name in pin_orders:
        netlist_text = reorder_subckt_header(netlist_text, sym_name, pin_orders[sym_name])

    subckts = parse_spice_subckts(netlist_text)
    if not subckts:
        QMessageBox.critical(None, 'Parse error',
            f'No .subckt definitions found in {netlist_file}')
        return 1

    top = build_hierarchy(subckts, sym_name)
    if top is None:
        top = next(iter(subckts.values()))
        build_hierarchy(subckts, top.name)

    # an analog bench has no Verilog modules: ast_modules/pinOrder.yml doesn't apply to it
    _pin_errors = [] if kind[0] == ANALOG else validate_hierarchy_pin_orders(subckts)
    if _pin_errors:
        if _auto_repair_stale_pin_orders(sym_name, sch_file, pdir):
            _pin_errors = validate_hierarchy_pin_orders(subckts)
    if _pin_errors:
        err_msg = ('Stale pinOrder.yml entries detected '
                   '(SPICE vs ast_modules/pinOrder.yml):\n\n'
                   + '\n'.join(_pin_errors[:10])
                   + (f'\n… {len(_pin_errors) - 10} more (all listed in the terminal)'
                      if len(_pin_errors) > 10 else ''))
        print('[run_sim_ui] Stale pinOrder.yml entries (SPICE vs ast_modules/pinOrder.yml):\n  ' + '\n  '.join(_pin_errors))
        QMessageBox.critical(None, 'Pin Order Mismatch',
            err_msg + '\n\nAttempted to auto-repair by re-running the Verilog '
            'pipeline, but the mismatch persists.\n\n'
            'Re-run the Verilog pipeline for the listed modules '
            'or edit\nast_modules/pinOrder.yml manually.')
        return 1

    print(f'[run_sim_ui] Hierarchy root: {top.name} '
          f'({len(subckts)} unique subcircuit types)')

    init_node_states(top)

    print('[run_sim_ui] Loading model parameters...')
    try:
        models = load_models()
    except Exception as exc:
        QMessageBox.critical(None, 'Model load failed',
            f'Could not load encrypted model files:\n{exc}')
        return 1
    print(f'[run_sim_ui] Models loaded: {list(models.keys())}')

    win = SimMainWindow(top, sym_name, pdir, params, options, set_vals, models=models, sim_kind=kind)
    win._show_diagnostics(check_netlist_port_consistency(top))
    return win


def _main_file_mode(tb_path: Path, app) -> int:
    """File mode: parse existing testbench → open UI without xschem."""
    from PySide6.QtWidgets import QMessageBox

    if not tb_path.exists():
        QMessageBox.critical(None, 'File not found',
            f'Testbench file not found:\n{tb_path}')
        return 1

    original_text = rd_file(str(tb_path))

    # Parse the four editable sections from the testbench
    try:
        parsed_tb = parse_testbench(tb_path)
    except ValueError as exc:
        QMessageBox.critical(None, 'Parse error', str(exc))
        return 1

    sym_name     = parsed_tb.sym_name
    netlist_file = parsed_tb.netlist_inc
    raw_file_path = (Path(parsed_tb.write_path)
                     if parsed_tb.write_path else None)

    print(f'[run_sim_ui] File mode: sym={sym_name}, netlist={netlist_file}')

    pdir = tb_path.parent

    # Parse circuit hierarchy from the netlist; fall back to the testbench itself
    parse_source = netlist_file if netlist_file is not None else tb_path
    netlist_text = rd_file(str(parse_source))

    # If the netlist was generated by xschem it carries a '** sch_path:' header.
    # Re-run xschem to regenerate from the current schematic so that any edits
    # made since the last export are picked up.
    _SCH_PATH_RE = re.compile(r'^\*\*\s*sch_path:\s*(\S+)', re.IGNORECASE)
    for line in netlist_text.splitlines()[:5]:
        m = _SCH_PATH_RE.match(line)
        if m:
            sch_file = Path(m.group(1))
            if sch_file.exists():
                print(f'[run_sim_ui] Regenerating netlist from {sch_file}')
                regen = gen_spice_netlist(sch_file, parse_source.parent)
                if regen and regen.exists():
                    netlist_text = rd_file(str(regen))
                    print(f'[run_sim_ui] Netlist regenerated: {regen}')
                else:
                    print(f'[run_sim_ui] xschem regeneration failed; using existing netlist')
            break

    netlist_text = fix_xschem_netlist(netlist_text)

    subckts = parse_spice_subckts(netlist_text)
    if not subckts:
        QMessageBox.critical(None, 'Parse error',
            f'No .subckt definitions found in:\n{parse_source}')
        return 1

    top = build_hierarchy(subckts, sym_name)
    if top is None:
        top = next(iter(subckts.values()))
        build_hierarchy(subckts, top.name)
        sym_name = top.name
        parsed_tb.sym_name = sym_name

    # The bench's schematic decides analog or digital (lib/sim_kind.py): the sch_path header's,
    # else the symbol's. With no schematic it is treated as before (digital checks).
    _lib_paths = parse_xschem_lib_paths()
    _kind_sch = locals().get('sch_file')
    if _kind_sch is None and _lib_paths:
        _kind_sym = find_symbol_file(sym_name, _lib_paths)
        _kind_sch = (find_sch_for_sym(_kind_sym) if _kind_sym is not None else None) \
            or find_sch_in_library(sym_name, _lib_paths)
    kind = sim_kind(_kind_sch, _lib_paths, find_sch_for_sym) if _kind_sch is not None else (DIGITAL, '')
    if _kind_sch is not None:
        print(f'[run_sim_ui] {kind[0]} simulation: {kind[1]}')
    if _kind_sch is not None and kind[0] == DIGITAL:    # lib/model_check.py
        for _ln in model_report(model_mismatches(_kind_sch, _lib_paths, find_sch_for_sym)):
            print(_ln)
    _pin_errors = [] if kind[0] == ANALOG else validate_hierarchy_pin_orders(subckts)
    if _pin_errors:
        _repair_sch_file = locals().get('sch_file')
        if _repair_sch_file is None:
            _lib_paths = parse_xschem_lib_paths()
            _sym_file  = find_symbol_file(sym_name, _lib_paths) if _lib_paths else None
            _repair_sch_file = find_sch_for_sym(_sym_file) if _sym_file is not None else None
            if _repair_sch_file is None and _lib_paths:
                _repair_sch_file = find_sch_in_library(sym_name, _lib_paths)
        if _repair_sch_file is not None and _auto_repair_stale_pin_orders(
                sym_name, _repair_sch_file, pdir):
            _pin_errors = validate_hierarchy_pin_orders(subckts)
    if _pin_errors:
        err_msg = ('Stale pinOrder.yml entries detected '
                   '(SPICE vs ast_modules/pinOrder.yml):\n\n'
                   + '\n'.join(_pin_errors[:10])
                   + (f'\n… {len(_pin_errors) - 10} more (all listed in the terminal)'
                      if len(_pin_errors) > 10 else ''))
        print('[run_sim_ui] Stale pinOrder.yml entries (SPICE vs ast_modules/pinOrder.yml):\n  ' + '\n  '.join(_pin_errors))
        QMessageBox.critical(None, 'Pin Order Mismatch',
            err_msg + '\n\nRe-run the Verilog pipeline for the listed modules '
            'or edit\nast_modules/pinOrder.yml manually.')
        return 1

    print(f'[run_sim_ui] Hierarchy root: {top.name} '
          f'({len(subckts)} unique subcircuit types)')

    # Params come from the parsed testbench, not params.yml
    params   = dict(parsed_tb.params)
    options  = load_or_init_yml(pdir / 'options.yml', glbls.tb_options)
    set_vals = load_or_init_yml(pdir / 'set.yml',     glbls.tb_set)

    # Seed glbls.sim_params with the parsed analysis values so SimParamsDialog
    # shows the correct current values on first open.
    if parsed_tb.analysis is not None:
        rfsh_glbls()
        glbls.sim_params[parsed_tb.analysis.sim_type] = dict(parsed_tb.analysis.params)

    # The **.subckt wrapper in xschem-generated files is a comment in ngspice,
    # so the circuit runs flat — raw signal names have no 'xdut.' prefix.
    global _flat_file_mode
    _flat_file_mode = True

    init_node_states(top)

    print('[run_sim_ui] Loading model parameters...')
    try:
        models = load_models()
    except Exception as exc:
        QMessageBox.critical(None, 'Model load failed',
            f'Could not load encrypted model files:\n{exc}')
        return 1
    print(f'[run_sim_ui] Models loaded: {list(models.keys())}')

    win = SimMainWindow(
        top, sym_name, pdir, params, options, set_vals,
        models=models,
        existing_tb_path=tb_path,
        original_tb_text=original_text,
        raw_file_path=raw_file_path,
        parsed_tb=parsed_tb,
        sim_kind=kind,
    )
    win._show_diagnostics(check_netlist_port_consistency(top))
    return win.show()


def _refresh_verilog_cli(cells: list[str]) -> int:
    """--refresh-verilog: run verilogParse's `module_index.py refresh`
    (ver_lib_refresh.refresh + ensure_clean) in its own process, so its
    `lib` package never collides with SimLib's."""
    cmd = [sys.executable, str(_GEN_VERILOG_TB_DIR / 'lib' / 'module_index.py'),
           'refresh', *cells]
    return subprocess.run(cmd, cwd=str(_GEN_VERILOG_TB_DIR)).returncode


def main():
    args = parse_args()
    if args.refresh_verilog is not None:
        sys.exit(_refresh_verilog_cli(args.refresh_verilog))
    py_config()
    _write_dig_lib_sel()

    if not _require_pyside6():
        sys.exit(1)

    from PySide6.QtWidgets import QApplication
    # Interrupt key (SIGINT) ends the program even while Qt's C++ event loop is idle: Python's default handler
    # only acts when Python code runs, so the key did nothing (designer, 2026-11-30).
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    app = QApplication.instance() or QApplication(sys.argv)

    # xschem updated without xsup (local patches lost) or not updated: offer to run xsup first
    # (designer, 2026-11-18; lib/xschem_update_check.py)
    from lib.xschem_update_check import offer_xsup
    if not offer_xsup():
        sys.exit(0)

    # Model build records that don't match this machine's files (designer, 2026-11-27): in the
    # background, so start-up doesn't wait; about 0.1 s for 110 models.
    threading.Thread(target=_check_step_records, daemon=True).start()

    sym_arg = args.symbol
    if sym_arg and Path(sym_arg).suffix in ('.sch', '.sym'):   # 'sim X.sch' = 'sim X' (designer, 2026-11-27)
        sym_arg = Path(sym_arg).stem
    if sym_arg and _is_file_mode(sym_arg):
        sys.exit(_main_file_mode(Path(sym_arg).resolve(), app))
    else:
        sys.exit(_main_symbol_mode(sym_arg, app))


if __name__ == '__main__':
    main()
