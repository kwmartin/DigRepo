"""Run iVerilog on SimLib test benches from the command line, as the main window's Run Simulation does.

What it does, for each test bench TB (folder /home/martin/IC_Design/Testbenches/NgSpice/TB), in the order of
run_sim_ui's Run Simulation (SimMainWindow._run_verilog_sim):
  1. the structural Verilog netlist from TB's schematic (lib/verilog_flow.gen_verilog_netlist -> TB/verilog/TB.v);
  2. the cell models the netlist uses (_sync_child_verilog_libraries, in its own process, as the window does);
  3. a stop if a cell has no Verilog module or an instance is analog;
  4. the verilogParse pipeline (gen_verilog_tb.py --ensure-tb);
  5. the stimulus spec TB/VerilogSpecs/TB.yml (_ensure_specs_file: restored from the checked-in copy in
     SimLib/Testbenches when missing; a warning when it differs from the verified one);
  6. the window's own choices, from its methods on a stand-in object: which cells run as power models
     (TB/power_models.yml, or every class-model cell) and what goes into the VCD (TB/save_prefs.yml,
     TB/verilog_display_nodes.yml and the digital probes in TB/probes.yml);
  7. makeTB.py (iverilog compile + simulation), timed as the window times it for <proj>/last_sim_time.yml.
It writes a START and an END line to TB/verilog/sim.log, prints one RESULT line per bench (exit status, wall and
CPU time, periods, ms per period) and a summary table at the end. It opens no viewer, converts no VCD and computes
no power (that is Measure -> Power in the window). Allowed for the architectural timing/power tables (CarrySave
docs/procedures/timing_power.md 3.5) and when the designer asks for a simulation (designer, 2026-12-12).

Usage:  vy tools/iv_run.py TB [TB ...] [--count | --no-count]
  --count: count every net bit's changes during the run (Count Power, docs/Power_Estimation.md 2.6) for this run.
Example (from SimLib):
  vy tools/iv_run.py TST_CMPLX_FLTR3E TST_CSA16_A3
  ...
  [  235.2 s] TST_CMPLX_FLTR3E: RESULT exit 0, wall 94.44 s, cpu 94.34 s, 1032 periods, 91.52 ms per period; ...
Documented in docs/Power_Estimation.md 2.5.
"""
import argparse
import json
import os
import resource
import subprocess
import sys
import time
import types
from pathlib import Path

SIMLIB = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SIMLIB))
from lib.folders import NGSPICE_DIR as NGSPICE  # noqa: E402
os.chdir(SIMLIB)
import run_sim_ui as R  # noqa: E402
from lib import verilog_flow as V  # noqa: E402
from lib import mem_cap  # noqa: E402
from lib.sim_common import (parse_xschem_lib_paths, find_symbol_file, find_sch_for_sym,  # noqa: E402
                            find_sch_in_library, rd_yml)

T0 = time.time()


def say(m):
    print(f'[{time.time() - T0:7.1f} s] {m}', flush=True)


def cpu():
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime + r.ru_stime


def run(tb, no_run=False, count=None):
    """Run one bench; returns (wall s, cpu s, periods)."""
    proj = NGSPICE / tb
    lp = parse_xschem_lib_paths()
    sym = find_symbol_file(tb, lp)
    sch = (find_sch_for_sym(sym) if sym else None) or find_sch_in_library(tb, lp)
    if sch is None:
        raise RuntimeError(f'no {tb}.sym / {tb}.sch in XSCHEM_LIBRARY_PATH')
    t = time.time()
    vf = V.gen_verilog_netlist(sch, proj / 'verilog')
    if vf is None:
        raise RuntimeError(f'xschem could not netlist {sch}')
    say(f'{tb}: netlist {vf} ({time.time() - t:.1f} s)')
    env = dict(os.environ)
    env['PYTHONPATH'] = str(V._GEN_VERILOG_TB_DIR) + (':' + env['PYTHONPATH'] if 'PYTHONPATH' in env else '')
    say(f'{tb}: checking the cell models (about 1 s; 1 to 4 min when the library or the converter has changed)')
    t = time.time()
    code = ('import sys, json; from pathlib import Path; '
            'from lib.verilog_flow import _sync_child_verilog_libraries as f; '
            'f(set(json.loads(sys.argv[1])), Path(sys.argv[2]) if sys.argv[2] else None)')
    r = subprocess.run([R._VENV_PYTHON, '-c', code, json.dumps(sorted(V._verilog_module_refs(vf))), str(vf)],
                       cwd=str(SIMLIB), capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f'cell models failed:\n{r.stderr[-1500:]}')
    say(f'{tb}: cell models ({time.time() - t:.1f} s)')
    miss = V.missing_verilog_modules(vf)
    if miss:
        raise RuntimeError(f'cells without a Verilog module: {sorted(miss)[:10]}')
    say(f'{tb}: checking the testbench and its circuit file')
    t = time.time()
    ok, err = V._ensure_pipeline_core(vf, tb, env)
    if not ok:
        raise RuntimeError(f'pipeline failed:\n{err[-1500:]}')
    say(f'{tb}: pipeline ({time.time() - t:.1f} s)')
    analog = V.analog_instances(tb)
    if analog:
        raise RuntimeError(f'analog instances: {analog[:10]}')
    V._set_verilog_specs_dir(proj)
    env['VERILOG_SPECS_DIR'] = os.environ['VERILOG_SPECS_DIR']
    spec = V._ensure_specs_file(tb, 'iVerilog')
    if not spec.exists():
        raise RuntimeError(f'no stimulus spec {spec}: open the bench once in the main window')
    periods = R._specs_periods(spec)
    # the window's choices, from its own methods on a stand-in carrying what they read
    w = types.SimpleNamespace(_proj_dir=proj, _sym_name=tb, _verilog_top=V.build_verilog_hierarchy(tb))
    sp = proj / 'save_prefs.yml'
    w._save_prefs = (rd_yml(str(sp)) if sp.exists() else {}) or {}
    if count is not None:                  # --count / --no-count: this run only, save_prefs.yml unchanged
        w._save_prefs = {**w._save_prefs, 'count_power': count}
    for m in ('_swapped_power_model_cells', '_class_cells_in_design', '_verilog_dump_plan', '_iverilog_dump_plan',
              '_verilog_sc_at', '_verilog_scope_for_path', '_save_only_shown_enabled',
              '_count_power_args', '_count_power_on', '_module_has_own_calibration'):
        setattr(w, m, types.MethodType(getattr(R.SimMainWindow, m), w))
    pr = proj / 'probes.yml'
    R._digital_power_selections.clear()
    R._digital_power_selections.update(((rd_yml(str(pr)) if pr.exists() else {}) or {}).get('digital') or [])
    cmd = [R._VENV_PYTHON, str(V._MAKE_TB_SCRIPT), tb] + (['--no-run'] if no_run else [])
    swap, _ = w._swapped_power_model_cells(tb, iverilog=True)
    if swap:
        cmd += ['--power-models', ','.join(map(str, swap))]
    dump, bits = w._iverilog_dump_plan(tb, w._save_only_shown_enabled())
    if dump:
        cmd += ['--dump', ','.join(dump)]
    pm = proj / 'power_meas_prefs.yml'
    w._power_meas_prefs = (rd_yml(str(pm)) if pm.exists() else {}) or {}
    cmd += w._count_power_args(tb)         # Count Power (save_prefs.yml count_power), as the window
    say(f'{tb}: makeTB, {periods:g} periods, power models {len(swap)}, '
        f'dump {len(dump) or "whole testbench"} ({bits} bits)')
    if not no_run:
        V.sim_log(proj, f'START iVerilog (tools/iv_run.py) {tb}: {" ".join(map(str, cmd))}')
    t, c = time.perf_counter(), cpu()
    cap = mem_cap.wrap(cmd, tb, 'The iVerilog simulation')
    r = subprocess.run(cap.cmd, cwd=str(V._GEN_VERILOG_TB_DIR), env=env, capture_output=True, text=True)
    wall, cp = time.perf_counter() - t, cpu() - c
    if cap.tripped(r.returncode):
        raise mem_cap.CapExceeded(tb, cap.what)
    out = r.stdout + r.stderr
    for ln in out.splitlines():
        if ln.startswith('[sim_run]'):         # the run's yml file and its inputs (verilogParse docs/sim_run.md)
            print(ln, flush=True)
    bad = [ln for ln in out.splitlines() if 'error' in ln.lower() and 'errors: 0' not in ln.lower()]
    if not no_run:
        V.sim_log(proj, f'END iVerilog (tools/iv_run.py) {tb}: exit {r.returncode}, wall {wall:.2f} s, cpu {cp:.2f} s')
    say(f'{tb}: RESULT exit {r.returncode}, wall {wall:.2f} s, cpu {cp:.2f} s, {periods:g} periods, '
        f'{1000 * wall / periods:.2f} ms per period; error lines {len(bad)} {bad[:2]}')
    if r.returncode != 0 or bad:
        print('\n'.join(out.splitlines()[-15:]), flush=True)
        raise RuntimeError('makeTB.py reported errors (above)')
    return wall, cp, periods


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('benches', nargs='+', metavar='TB', help='test bench name, e.g. TST_CMPLX_FLTR3E')
    ap.add_argument('--no-run', action='store_true',
                    help='steps 1-6 and the testbench only, iVerilog not run (CarrySave tools/arch_run.py, Arch Sim)')
    ap.add_argument('--count', action='store_true', default=None,
                    help='count power during the run (makeTB.py --count-power), whatever save_prefs.yml says')
    ap.add_argument('--no-count', dest='count', action='store_false',
                    help='write and keep the whole VCD, whatever save_prefs.yml says')
    args = ap.parse_args()
    rows, failed = [], 0
    for tb in args.benches:
        try:
            rows.append((tb,) + run(tb, args.no_run, args.count))
        except Exception as e:  # noqa: BLE001 -- one bench failing doesn't stop the others
            failed += 1
            say(f'{tb}: FAILED {type(e).__name__}: {e}')
    print('\nbench | wall s | cpu s | periods | ms per period')
    for tb, wall, cp, per in rows:
        print(f'{tb} | {wall:.2f} | {cp:.2f} | {per:g} | {1000 * wall / per:.2f}')
    say(f'done, {len(rows)} ok, {failed} failed')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
