#!/usr/bin/env python3
"""The estimated power of one block of a design, and of the parts inside it, from an iVerilog run
(designer, 2026-11-20).

    vy block_power.py                       # settings from block_power.yaml: run, then report
    vy block_power.py --no-run              # report on the last run
    vy block_power.py --block MULT.MULT     # another block (instance path below the design)

Runs the design's test bench in iVerilog (its specs file, e.g. written by sine_stimulus.py), then
uses the same computation as Simulation > Power Hierarchy Rprt (run_sim_ui._power_hierarchy_nodes)
and prints the block's power, its share of the design, its parts largest first, and its leaf cells
per cell type. The report is also written to <project>/<design>_<block>_power.txt.
How to use it: docs/Power_Reduction_MULT.md.
"""
from __future__ import annotations

import run_watch
run_watch.install()      # reports repeated reads and slow steps: docs/run_watch.md
import argparse
import os
import sys
import time
from pathlib import Path
from lib.folders import local
from string import Template

import yaml

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
_SIMLIB = Path(__file__).resolve().parent
sys.path.insert(0, str(_SIMLIB))
CFG = yaml.safe_load((_SIMLIB / 'block_power.yaml').read_text())
setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
uw = lambda w: f'{w * 1e6:.3f}'


def find(top: dict, path: str) -> dict | None:
    """The node at instance path 'MULT.MULT' below the design's top node."""
    nd = top
    for name in path.split('.'):
        nd = next((c for c in nd['children'] if c['name'].lower() == name.lower()), None)
        if nd is None:
            return None
    return nd


def report(top: dict, blk: dict, design: str, start: float, n: float, depth: int) -> str:
    total, bp = top['power_w'], blk['power_w']
    pct = lambda w: f'{100 * w / bp:.1f}' if bp else '0.0'
    out = setTmplt(CFG['head'], dict(design=design, start=f'{start:g}', end=f'{start + n:g}',
                                     n=f'{n:g}', total=uw(total), block=blk['path'], cell=blk['cell'],
                                     bpower=uw(bp), bpct=f'{100 * bp / total:.1f}' if total else '0',
                                     bleak=uw(blk['leak_w'])))

    def walk(nd, level):
        kids = sorted(nd['children'], key=lambda c: -c['power_w'])
        own = nd['power_w'] - sum(c['power_w'] for c in kids)
        rows = [(c['power_w'], setTmplt(CFG['row'], dict(indent='  ' * level, name=c['name'],
                                                         cell=c['cell'], power=uw(c['power_w']),
                                                         pct=pct(c['power_w'])))
                 + (''.join(walk(c, level + 1)) if level < depth and c['children'] else ''))
                for c in kids]
        small = [c for c in kids if bp and 100 * c['power_w'] / bp < float(CFG['min_pct'])]
        if small:
            rows = [r for r, c in zip(rows, kids) if c not in small]
            w = sum(c['power_w'] for c in small)
            rows.append((w, setTmplt(CFG['small'], dict(indent='  ' * level, count=len(small),
                                                        min=CFG['min_pct'], power=uw(w), pct=pct(w)))))
        if kids and abs(own) > 1e-12:
            rows.append((own, setTmplt(CFG['own'], dict(indent='  ' * level, name=nd['name'],
                                                        power=uw(own), pct=pct(own)))))
        return [r for _w, r in sorted(rows, key=lambda x: -x[0])]

    out += ''.join(walk(blk, 1))
    types: dict[str, list] = {}
    stack = [blk]
    while stack:
        nd = stack.pop()
        if nd['children']:
            stack += nd['children']
        else:
            types.setdefault(nd['cell'], [0, 0.0])
            types[nd['cell']][0] += 1
            types[nd['cell']][1] += nd['power_w']
    out += setTmplt(CFG['types_head'], dict(block=blk['path']))
    for cell, (cnt, w) in sorted(types.items(), key=lambda kv: -kv[1][1]):
        out += setTmplt(CFG['type_row'], dict(cell=cell, count=cnt, power=uw(w), pct=pct(w)))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--design', default=CFG['design'])
    ap.add_argument('--block', default=CFG['block'])
    ap.add_argument('--no-run', action='store_true', help='use the last iVerilog run')
    args = ap.parse_args()
    from PySide6.QtWidgets import QApplication
    import run_sim_ui as R
    from characterize_cells import _quiet_dialogs
    _quiet_dialogs()                     # message boxes are printed (an offscreen one would hang)
    win = R.build_symbol_window(args.design)
    if isinstance(win, int):
        print(f'block_power: could not open {args.design}')
        return 1
    if not args.no_run:
        vcd = local('~/.xschem/simulations') / f'{args.design.lower()}_tb.vcd'
        t1 = time.time()
        win._on_run_verilog(simulator='iVerilog')
        while (not vcd.exists() or vcd.stat().st_mtime < t1) and time.time() - t1 < 900:
            QApplication.processEvents()
            time.sleep(0.2)
    from lib.verilog_flow import _ensure_specs_file
    spec = yaml.safe_load(_ensure_specs_file(args.design, 'iVerilog').read_text())
    finish = float(str(spec.get('FinishTime', '64*PER')).split('*')[0])
    start = float(CFG['skip_periods'])
    n = float(CFG['n_periods']) or max(1.0, finish - start)
    got = win._power_hierarchy_nodes(args.design, 'iVerilog', start, n)
    if got is None:
        print('block_power: no power result (see the messages above)')
        return 1
    _nodes, top, _window = got
    blk = find(top, args.block)
    if blk is None:
        print(f'block_power: no instance {args.block} in {args.design}; '
              f'top-level parts: {", ".join(c["name"] for c in top["children"])}')
        return 1
    text = report(top, blk, args.design, start, n, int(CFG['depth']))
    print(text)
    out = win._proj_dir / f'{args.design}_{args.block.replace(".", "_")}_power.txt'
    out.write_text(text)
    print(f'[block_power] written to {out}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
