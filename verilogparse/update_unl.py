#!/usr/bin/env python3
"""update_unl.py — regenerate pipeline output for one module or all stale modules.

Usage:
    vy update_unl.py <path/to/MODULE.v>          # update one module
    vy update_unl.py --check                      # report stale modules
    vy update_unl.py --update-all                 # re-run all stale modules
    vy update_unl.py --update-all --dry-run       # show what would run

Pipeline: parse_verilog → parse_ast → parse_mod → copy to CircuitLib → write .unl
Dep file: glbls.twos_cmplt_dir/pipeline_deps.yml
"""
import sys
import argparse
from pathlib import Path

from gen_verilog_tb import run_pipeline, extract_module_name
import lib.glbls as glbls
from lib.deps import DEP_FILE, read_deps, is_stale, stale_modules


def parse_args():
    p = argparse.ArgumentParser(
        description='Re-run the parse pipeline to update module .unl files.')
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('verilog_file', nargs='?',
                      help='Verilog netlist to process (e.g. ../simulations/QD_DDFS5.v)')
    mode.add_argument('--check', action='store_true',
                      help='Report all modules whose pipeline output is out of date')
    mode.add_argument('--update-all', action='store_true',
                      help='Re-run the pipeline for every stale module')
    p.add_argument('--dry-run', action='store_true',
                   help='With --update-all: show what would run without running it')
    return p.parse_args()


def cmd_check(deps):
    modules = deps.get('modules', {})
    if not modules:
        print(f'[update_unl] No entries in {DEP_FILE}')
        return
    stale = stale_modules(deps)
    if not stale:
        print(f'[update_unl] All {len(modules)} module(s) up to date.')
    else:
        print(f'[update_unl] {len(stale)} / {len(modules)} module(s) stale:')
        for name, entry, reason in stale:
            print(f'  {name:<22}  {reason:<36}  {entry.get("verilog", "?")}')


def cmd_update_all(deps, dry_run=False):
    modules = deps.get('modules', {})
    if not modules:
        print(f'[update_unl] No entries in {DEP_FILE}')
        return
    stale = stale_modules(deps)
    if not stale:
        print(f'[update_unl] All {len(modules)} module(s) up to date.')
        return

    tag = '[dry-run] ' if dry_run else ''
    print(f'[update_unl] {tag}{len(stale)} stale module(s):')
    for name, entry, reason in stale:
        print(f'  {name:<22}  {reason:<36}  {entry.get("verilog", "?")}')

    if dry_run:
        return

    n_ok = n_fail = n_skip = 0
    for name, entry, _reason in stale:
        vf = entry.get('verilog')
        if not vf or not Path(vf).exists():
            print(f'[update_unl] SKIP {name}: verilog not found ({vf})')
            n_skip += 1
            continue
        print(f'[update_unl] Updating {name}...')
        try:
            run_pipeline(vf, name)
            print(f'[update_unl] {name} OK')
            n_ok += 1
        except RuntimeError as exc:
            print(f'[update_unl] {name} FAILED: {exc}')
            n_fail += 1

    print(f'[update_unl] Done — {n_ok} updated, {n_fail} failed, {n_skip} skipped')


def main():
    args = parse_args()

    if args.check:
        cmd_check(read_deps())
        return

    if args.update_all:
        cmd_update_all(read_deps(), dry_run=args.dry_run)
        return

    verilog_file = args.verilog_file
    if not verilog_file:
        print('[update_unl] ERROR: provide a verilog file or use --check / --update-all',
              file=sys.stderr)
        sys.exit(1)

    if not Path(verilog_file).exists():
        print(f'[update_unl] ERROR: file not found: {verilog_file}', file=sys.stderr)
        sys.exit(1)

    module_name = extract_module_name(verilog_file)
    print(f'[update_unl] Module   : {module_name}')
    print(f'[update_unl] Source   : {verilog_file}')
    print(f'[update_unl] .unl dir : {glbls.libDrctry}')

    run_pipeline(verilog_file, module_name)

    unl_path = glbls.libDrctry + module_name + '.unl'
    print(f'[update_unl] Done — {unl_path}')


if __name__ == '__main__':
    main()
