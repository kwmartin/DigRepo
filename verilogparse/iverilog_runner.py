"""iverilog_runner.py — Re-simulate via makeTB.py when wave_display.py clicks Simulate.

Called by wave_display.py as the simRunner:
    iverilog_runner.py <circuit_name> <config_path> [--spec <tmp_spec.yml>]

Workflow:
    1. Read context (module_name, vcd_path, per_value_ps, dump_dir, specs_lib)
       from specsLib/{circuit_name}_context.yml (written by vcd2swift.convert).
    2. If --spec provided: take the edited TimeSpcs and SaveNds from the temp spec
       (where times are in period units, i.e. produced with PER=1), scale them
       back to simulator ticks using per_value_ps, and merge into the production
       spec at glbls.spcs_dir/{module_name}.yml.
    3. Run makeTB.py to regenerate the testbench and re-run iVerilog.
    4. Call vcd2swift.convert to update the Chngs.json (and re-write Map/spec).
"""

import sys
import os
import argparse
import subprocess
from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent
_LIB_DIR    = str(_SCRIPT_DIR / 'lib') + '/'
if _LIB_DIR not in sys.path:
    sys.path.insert(0, _LIB_DIR)

import glbls
from glbls import rd_yml, wrt_yml
import vcd2swift


def _scale_time(tm, per_value_ps):
    """Convert a period-unit time (float from the editor) to simulator ticks."""
    if isinstance(tm, (int, float)):
        return float(tm) * per_value_ps
    return tm  # leave string expressions like '1*PER' unchanged


def _update_production_spec(module_name, tmp_spec, per_value_ps):
    """Merge edited TimeSpcs and SaveNds from the temp spec into the production spec.

    The tmp_spec was built from the IVerilogSpcs copy which has PER=1.
    Times are in period units (editor output).  We scale them to simulator ticks
    and merge into glbls.spcs_dir/{module_name}.yml which has the real PER.
    """
    prod_path = glbls.spcs_dir + module_name + '.yml'
    prod_spec = rd_yml(prod_path)
    if prod_spec is None:
        print(f'[iverilog_runner] WARNING: no production spec at {prod_path}; using tmp_spec')
        prod_spec = dict(tmp_spec)
        constants = prod_spec.get('Constants', {})
        if isinstance(constants, dict):
            constants['PER'] = int(per_value_ps)
        else:
            prod_spec['Constants'] = {'PER': int(per_value_ps)}

    # Scale TimeSpcs times from period units → simulator ticks.
    edited_ts = tmp_spec.get('TimeSpcs', [])
    scaled_ts = []
    for entry in edited_ts:
        if not isinstance(entry, dict):
            scaled_ts.append(entry)
            continue
        entry = dict(entry)
        entry['tm'] = _scale_time(entry.get('tm', 0), per_value_ps)
        scaled_ts.append(entry)

    if scaled_ts:
        prod_spec['TimeSpcs'] = scaled_ts

    # Carry over SaveNds if the editor produced any.
    save_nds = tmp_spec.get('SaveNds')
    if save_nds:
        prod_spec['SaveNds'] = save_nds

    wrt_yml(prod_path, prod_spec)
    print(f'[iverilog_runner] Updated production spec: {prod_path}')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('circuit_name', help='e.g. TB_DVDR4')
    ap.add_argument('config_path',  help='path to swift_iverilog_config.yaml')
    ap.add_argument('--spec',       default=None, help='temp spec from wave_display.py')
    args = ap.parse_args()

    # ── Read context ─────────────────────────────────────────────────────────
    cfg       = rd_yml(args.config_path) or {}
    specs_lib = cfg.get('directories', {}).get('specsLib', '')
    dump_dir  = cfg.get('directories', {}).get('dumpDir',  '')

    ctx_path = specs_lib.rstrip('/') + '/' + args.circuit_name + '_context.yml'
    ctx = rd_yml(ctx_path)
    if ctx is None:
        sys.exit(f'[iverilog_runner] ERROR: context not found: {ctx_path}\n'
                 f'  Run "View Sim" from gen_verilog_tb.py at least once first.')

    module_name  = ctx['module_name']
    vcd_path     = ctx['vcd_path']
    per_value_ps = float(ctx['per_value_ps'])
    dump_dir     = ctx.get('dump_dir', dump_dir)
    specs_lib    = ctx.get('specs_lib', specs_lib)

    # ── Merge edited waveforms into production spec ───────────────────────────
    if args.spec:
        tmp_spec = rd_yml(args.spec)
        if tmp_spec is None:
            sys.exit(f'[iverilog_runner] ERROR: cannot read temp spec: {args.spec}')
        _update_production_spec(module_name, tmp_spec, per_value_ps)

    # ── Re-run makeTB.py (generates TB + runs iVerilog) ──────────────────────
    print(f'[iverilog_runner] Running makeTB.py {module_name}…')
    result = subprocess.run(
        [glbls.vpython, str(_SCRIPT_DIR / 'makeTB.py'), module_name],
        cwd=str(_SCRIPT_DIR),
    )
    if result.returncode != 0:
        sys.exit(f'[iverilog_runner] makeTB.py failed (exit {result.returncode})')

    # ── Convert new VCD → Chngs.json ──────────────────────────────────────────
    if not os.path.isfile(vcd_path):
        sys.exit(f'[iverilog_runner] ERROR: VCD not found after simulation: {vcd_path}')

    print(f'[iverilog_runner] Converting VCD → Swift YAML…')
    vcd2swift.convert(vcd_path, module_name, args.circuit_name,
                      dump_dir, per_value_ps, specs_lib=specs_lib)
    print('[iverilog_runner] Done.')


if __name__ == '__main__':
    main()
