#!/usr/bin/env python3
"""Regenerate a characterization testbench's CircuitLib entry and rebuild its
capacitance table in one step, verifying that no capacitance changes.

Why: the pin-order fix in verilogParse (VDD,VSS always last) changes a
testbench's port order when its CircuitLib/<TST>.yml is regenerated, and
PowerConfig/<TST>/capacitances.yml identifies nodes by *index*. Regenerating
alone would silently give, e.g., TST_HADDRC's CINN (index 4 -> 2) VDD's
capacitance. So, per testbench:

  0. rebuild the CircuitLib entry of every not-clean cell it uses
     (verilogParse lib/module_index.py update-aggregate --roots <TST>), so a
     calibration finds the cell's internal nodes (STATE, CLKB, ...);
  1. record every capacitance by (scope, node name);
  2. back up CircuitLib/<TST>.yml, pipeline_deps.yml, PowerConfig/<TST>/*.yml
     and PowerConfig/_cell_capacitances.yml;
  3. regenerate CircuitLib/<TST>.yml (verilogParse/update_unl.py on
     ver_lib/<TST>.v);
  4. rebuild capacitances.yml with the tool the docs prescribe:
     solve_spice_calibration.py --apply for a SPICE-calibrated testbench
     (spice_calibration.yml with solve_for), else init_static_capacitance.py;
  5. compare by name: every (scope, node name) should keep its total_capac
     and regs_total_capac. Any difference is listed and the backups restored
     -- unless --accept-changes. For a table computed from the netlist (no
     SPICE calibration) a corrected CircuitLib legitimately changes values,
     e.g. TST_CNTRM8's LD (wrongly wired to QN before) 5 -> 9 fF;
  6. re-run iVerilog and Swift and compare them (sim_compare.py --update):
     the old dumps (Map/Chngs) use the old node indices. --no-sim skips it.

    vy regen_power_testbench.py --dry-run TST_HADDRC TST_DR_3X2   # show what would move
    vy regen_power_testbench.py TST_HADDRC                        # do it
    vy regen_power_testbench.py --check TST_CNTRM8                # table out of step?

The NgSpice Sim UI runs this from Simulation -> Regenerate CircuitLib &&
Capacitances, and offers it when Measure -> Power finds the table out of step.
Each testbench ends with one line: regenerated, or not and the command to
run next. How-to: docs/Power_Estimation.md section 3.7.
"""
from __future__ import annotations

import run_watch
run_watch.install()      # reports repeated reads and slow steps: docs/run_watch.md
import argparse
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path
from lib.folders import home_dir, local

_SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(_SCRIPT_DIR))

from lib.glbls import rd_yml          # noqa: E402
import lib.power_utils as power_utils  # noqa: E402

VERILOG_PARSE = local('~/.xschem/verilogParse')
CIRCUIT_LIB = local('/home/Dropbox/programming/Swift/TwosCmplt/Resources/CircuitLib')
POWER_CONFIG = _SCRIPT_DIR / 'PowerConfig'
BACKUP_ROOT = home_dir() / f'leftovers-{date.today().isoformat()}' / 'regen-power-testbench'
SUPPLIES = ('VDD', 'VSS')


def caps_by_name(top: str) -> dict:
    """{(scope key, node name): (total_capac, regs_total_capac)}."""
    data = rd_yml(str(POWER_CONFIG / top / 'capacitances.yml')) or {}
    out = {}
    for scope, entries in (data.get('capacitances') or {}).items():
        for e in (entries or {}).values():
            out[(str(scope), e.get('node_name'))] = (e.get('total_capac'), e.get('regs_total_capac'))
    return out


def stale_entries(top: str) -> tuple[int, int, list[str]]:
    """(stale, checked, modules): capacitances.yml entries whose index now
    holds a different node in CircuitLib -- the table was built before the
    testbench's (or a submodule's) CircuitLib entry was regenerated. Each
    stale entry charges some node another node's capacitance."""
    from lib.power_utils import capacitance_tables, read_yml_cached as read
    caps: dict[tuple, dict[int, str]] = {}          # scope -> {node index: name}; the table is kept in memory
    for (ci, idx), name in capacitance_tables(POWER_CONFIG / top / 'capacitances.yml')[1].items():
        caps.setdefault(ci, {})[idx] = name
    if not caps:
        return 0, 0, []
    names_of: dict[str, dict[int, str]] = {}        # module -> {node index: name}
    stale = checked = 0
    where: set[str] = set()
    for ci, mod, data in power_utils.walk_hierarchy(top, CIRCUIT_LIB, read):
        if ci not in caps:
            continue
        name_at = names_of.get(mod)
        if name_at is None:
            name_at = names_of[mod] = {i: n for n, i in power_utils.build_node_index_map(data).items()}
        for idx, name in caps[ci].items():
            checked += 1
            if name_at.get(idx) != name:
                stale += 1
                where.add(mod)
    return stale, checked, sorted(where)


def io_order(top: str) -> list[str]:
    data = rd_yml(str(CIRCUIT_LIB / f'{top}.yml')) or {}
    return [p['name'] for p in data.get('io_ports') or []]


def standard(names: list[str]) -> list[str]:
    return [n for n in names if n.upper() not in SUPPLIES] + \
           [n for s in SUPPLIES for n in names if n.upper() == s]


def calibrated(top: str) -> bool:
    p = POWER_CONFIG / top / 'spice_calibration.yml'
    return p.exists() and bool((rd_yml(str(p)) or {}).get('solve_for'))


def run(cmd: list[str], cwd: Path) -> None:
    r = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f'{" ".join(cmd)} failed (exit {r.returncode}):\n{r.stdout[-1500:]}{r.stderr[-1500:]}')


def update_cells(top: str, dry_run: bool) -> str | None:
    """Rebuild the CircuitLib entry of every not-clean cell top reaches
    (module_index.py update-aggregate --roots, as a Run does). None when done,
    else the error. Not backed up: a cell's entry is rebuilt from its source,
    and the old one is what was wrong (2026-10-28: DG_DLUX_7X2 without
    STATE/CLKB made the calibration fail with 'Node name(s) not found')."""
    cmd = [sys.executable, 'lib/module_index.py', 'update-aggregate', '--roots', top]
    r = subprocess.run(cmd + (['--dry-run'] if dry_run else []), cwd=str(VERILOG_PARSE),
                       capture_output=True, text=True)
    for line in (r.stdout + r.stderr).splitlines():
        # all but the wrapped list of not-clean modules top doesn't use
        if not (line.startswith('  ') and '/' not in line and ':' not in line):
            print(f'[{top}] {line.strip()}')
    return None if r.returncode == 0 else f'{" ".join(cmd)} failed (exit {r.returncode})'


def regen(top: str, dry_run: bool, accept_changes: bool = False) -> str:
    """'ok', 'diff' (values differ; restored unless accept_changes), 'error' or 'skip'."""
    # The netlist the last Run built (with its embedded cells), as
    # pipeline_deps records it; ver_lib/<top>.v is a read-only copy of the top
    # module alone that update_unl can't rewrite (TST_ACCUM3, 2026-10-28).
    deps = rd_yml(str(CIRCUIT_LIB / 'pipeline_deps.yml')) or {}
    recorded = ((deps.get('modules') or {}).get(top) or {}).get('verilog')
    vfile = Path(recorded) if recorded and Path(recorded).exists() \
        else VERILOG_PARSE / 'ver_lib' / f'{top}.v'
    if not vfile.exists():
        print(f'[{top}] no {vfile} -- skipped')
        return 'skip'
    err = update_cells(top, dry_run)
    if err:
        print(f'[{top}] FAILED rebuilding its cells: {err}')
        return 'error'
    before = caps_by_name(top)
    cur = io_order(top)
    tool = 'solve_spice_calibration.py --apply' if calibrated(top) else 'init_static_capacitance.py'
    moved = [n for i, n in enumerate(cur) if standard(cur)[i] != n]
    print(f'[{top}] ports now: {cur}')
    print(f'[{top}] after:     {standard(cur)}  ({len(moved)} move; rebuild with {tool}; '
          f'{len(before)} capacitances; '
          f'{"SPICE-calibrated" if calibrated(top) else "not calibrated"})')
    if dry_run:
        return 'ok'

    backup = BACKUP_ROOT / top
    files = [CIRCUIT_LIB / f'{top}.yml', CIRCUIT_LIB / 'pipeline_deps.yml',
             POWER_CONFIG / '_cell_capacitances.yml', *sorted((POWER_CONFIG / top).glob('*.yml'))]
    backup.mkdir(parents=True, exist_ok=True)
    for f in files:
        if f.exists():
            shutil.copy2(f, backup / f.name)

    def restore() -> None:
        for f in files:
            if (backup / f.name).exists():
                shutil.copy2(backup / f.name, f)
        print(f'[{top}] restored from {backup}')

    try:
        run([sys.executable, 'update_unl.py', str(vfile)], VERILOG_PARSE)
        if calibrated(top):
            run([sys.executable, 'solve_spice_calibration.py', '--top', top, '--apply'], _SCRIPT_DIR)
        else:
            run([sys.executable, 'init_static_capacitance.py', '--top', top], _SCRIPT_DIR)
    except RuntimeError as exc:
        print(f'[{top}] FAILED: {exc}')
        restore()
        return 'error'

    after = caps_by_name(top)
    changed = {k: (v, after[k]) for k, v in before.items() if k in after and after[k] != v}
    removed = sorted(k for k in before if k not in after)
    added = sorted(k for k in after if k not in before)
    if changed or removed or added:
        kind = ('SPICE-calibrated -- check these against the calibration before accepting'
                if calibrated(top) else
                'computed from the netlist (not calibrated) -- differences are expected '
                'when CircuitLib was corrected')
        print(f'[{top}] capacitances differ by name ({len(changed)} changed, {len(removed)} '
              f'removed, {len(added)} new); table is {kind}:')
        for k, (b, a) in list(changed.items())[:12]:
            print(f'    {k}: {b} -> {a}')
        for k in removed[:8]:
            print(f'    removed {k}: was {before[k]}')
        for k in added[:8]:
            print(f'    new {k}: {after[k]}')
        if not accept_changes:
            print(f'[{top}] not kept (re-run with --accept-changes to keep it)')
            restore()
            return 'diff'
        print(f'[{top}] kept with these changes (--accept-changes; backup in {backup})')
        return 'ok'
    print(f'[{top}] OK: ports {io_order(top)}; all {len(before)} capacitances unchanged by name '
          f'(backup in {backup})')
    return 'ok'


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('tops', nargs='+', help='testbench modules, e.g. TST_HADDRC')
    ap.add_argument('--dry-run', action='store_true', help='show what would move; change nothing')
    ap.add_argument('--accept-changes', action='store_true',
                    help='keep the rebuilt table even if capacitances differ by name')
    ap.add_argument('--check', action='store_true',
                    help='only report capacitance-table entries out of step with CircuitLib')
    ap.add_argument('--no-sim', action='store_true',
                    help='skip re-running iVerilog and Swift (sim_compare.py) afterwards')
    args = ap.parse_args()
    if args.check:
        any_stale = False
        for t in args.tops:
            stale, checked, mods = stale_entries(t)
            any_stale |= stale > 0
            print(f'[{t}] {stale}/{checked} capacitance entries out of step with CircuitLib'
                  + (f' (in {", ".join(mods)})' if stale else ''))
        sys.exit(1 if any_stale else 0)
    res = [regen(t, args.dry_run, args.accept_changes) for t in args.tops]
    if args.dry_run:
        sys.exit(0)
    ok = [t for t, r in zip(args.tops, res) if r == 'ok']
    sim = 1
    if ok and not args.no_sim:
        # the dumps still use the old node indices: re-run both simulators
        # and compare them (docs/SWIFT_COMPATIBILITY.md updated for these only)
        print(f'\n[regen_power_testbench] re-running iVerilog and Swift: '
              f'sim_compare.py --update {" ".join(ok)}', flush=True)
        sim = subprocess.run([sys.executable, 'sim_compare.py', '--update', *ok],
                             cwd=str(_SCRIPT_DIR)).returncode
    # one closing line per testbench: what happened and what to do next
    help_ref = 'docs/Power_Estimation.md section 3.7'
    print()
    for t, r in zip(args.tops, res):
        if r == 'ok':
            print(f'{t}: regenerated. ' + (
                'Simulations re-run (see docs/SWIFT_COMPATIBILITY.md).' if sim == 0 and not args.no_sim
                else f'Re-run iVerilog and Swift before measuring: vy sim_compare.py --update {t}'))
        elif r == 'diff':
            print(f'{t}: NOT regenerated -- capacitances would change (listed above); nothing '
                  f'changed. If the new values are right: '
                  f'vy regen_power_testbench.py --accept-changes {t}')
        elif r == 'error':
            print(f'{t}: NOT regenerated -- failed (error above); nothing changed. See {help_ref}.')
        else:
            print(f'{t}: skipped (no verilogParse/ver_lib/{t}.v).')
    # 0: all done; 2: only "values differ" refusals (re-run with --accept-changes); 1: errors
    sys.exit(0 if all(r == 'ok' for r in res) else
             2 if all(r in ('ok', 'diff') for r in res) else 1)


if __name__ == '__main__':
    main()
