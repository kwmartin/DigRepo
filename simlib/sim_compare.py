#!/usr/bin/env python3
"""Run testbenches in iVerilog and in Swift through run_sim_ui.py and
compare them (plan ~/.claude/plans/swift-compatibility.md).

    vy sim_compare.py TST_HADDRC TST_FADDR_3X2     # print a verdict per testbench
    vy sim_compare.py --all-characterization --md  # every characterization testbench,
                                                   # and write docs/SWIFT_COMPATIBILITY.md
    vy sim_compare.py --update TST_CMPL12          # replace these testbenches' results,
                                                   # keep the others, rewrite the document

The same testbench and spec run in both simulators, headless; each change
list is loaded by run_sim_ui's own _load_digital_chngs (testbench layout,
times in PER), so nodes are matched by (circIndxs, node name). Judged by
the designer's criteria (2026-10-27):

- values: every node just before each period boundary (after the first
  `skip_periods`), where iVerilog has a value; any difference is a FAIL,
  reported with the first one (scope, node, period);
- changes: each node's number of real changes after the first
  `skip_periods` and before FinishTime; when the
  values agree but counts differ, the difference is pulses within a period
  (Swift drops glitches): GLITCH-ONLY, not a failure;
- power: the ALL estimate of the whole testbench, Swift within
  power_tolerance of iVerilog;
- CRASH: a simulator exits non-zero or writes no change list; HANG: it runs
  past timeout_s; NO-SPEC: the testbench has no iVerilog stimulus spec here;
  SPEC-DRIFT: the two simulators were given different stimulus (the Swift
  spec in SimSpcs differs from the iVerilog spec), so nothing is compared.

Settings and the document's text: PowerConfig/sim_compare.yml.
"""

import run_watch
run_watch.install()      # reports repeated reads and slow steps: docs/run_watch.md
import argparse
import bisect
import json
import os
import sys
import time
from pathlib import Path
from string import Template

import yaml

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

SIMLIB = Path(__file__).resolve().parent
CFG = yaml.safe_load((SIMLIB / 'PowerConfig' / 'sim_compare.yml').read_text())
RESULTS_MD = SIMLIB / 'docs/SWIFT_COMPATIBILITY.md'
RESULTS_YML = SIMLIB / 'PowerConfig' / 'sim_compare_results.yml'
SIMULATORS = ('iVerilog', 'Swift')


def _ui():
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    os.environ['SIMLIB_NO_VIEWER'] = '1'
    import characterize_cells as CC
    CC._quiet_dialogs()
    import run_sim_ui as R
    return R


def run_one(R, win, tb: str, simulator: str, finish: float) -> dict:
    """One simulator on the testbench; waits on the process itself. finish:
    the spec's FinishTime in PER (the power window)."""
    from PySide6.QtWidgets import QApplication
    before = win._verilog_sim_proc
    t0 = time.time()
    win._on_run_verilog(simulator=simulator)
    proc = win._verilog_sim_proc
    if proc is None or proc is before:
        return {'status': 'CRASH', 'message': 'no simulation was started (pipeline or spec)'}
    while proc.poll() is None and time.time() - t0 < CFG['timeout_s']:
        QApplication.processEvents()
        time.sleep(0.1)
    wall = time.time() - t0
    if proc.poll() is None:
        proc.kill()
        return {'status': 'HANG', 'message': f'still running after {CFG["timeout_s"]} s', 'wall_s': wall}
    for _ in range(60):                      # let _poll_verilog_sim record the run
        QApplication.processEvents()          # (its 250 ms timer; cleared once it has)
        if win._verilog_sim_timer is None:
            break
        time.sleep(0.05)
    if proc.returncode != 0:
        return {'status': 'CRASH', 'message': f'exit {proc.returncode}', 'wall_s': wall}
    win._last_verilog_simulator = simulator
    loaded = win._load_digital_chngs(tb, simulator)
    if loaded is None:
        return {'status': 'CRASH', 'message': 'no change list could be loaded', 'wall_s': wall}
    chngs, per_ps, dump_dir, chngs_path = loaded
    mapd = json.loads(chngs_path.with_name(chngs_path.name.replace('Chngs.json', 'Map.json')).read_text())
    return {'status': 'OK', 'chngs': chngs, 'map': mapd, 'per_ps': per_ps,
            'dump_dir': dump_dir, 'wall_s': wall, 'loaded': loaded}


def power_of(win, tb: str, simulator: str, run: dict, window: float) -> float | None:
    """The ALL power estimate of the whole testbench over periods 0 .. window."""
    win._last_verilog_simulator = simulator
    core = win._compute_digital_power_core([], tb, simulator, start_after_spec=(0.0, 'PER'),
                                           n_periods=window, preloaded_chngs=run['loaded'], all_scopes=True)
    if core is not None and core[0]:
        return max(p for _ip, _l, _i, p, _c in core[0])      # the top scope holds everything
    return None


def saved_window(R, tb: str, run: dict, finish: float) -> tuple[float, str | None]:
    """The periods both simulators are judged on: FinishTime, or less when SimRun stopped saving changes
    (TwosCmplt Config.yaml maxSavedChngs; designer 2026-12-06: use only the saved window and say so)."""
    info = R.swift_tb.saved_window(tb, run['dump_dir'])
    if not (info and info.get('stopped') and info.get('stop_period') is not None):
        return finish, None
    stop = float(info['stop_period'])
    if stop >= finish:
        return finish, None
    return stop, (f"Swift saving stopped at period {info['stop_period']} of {finish:g} ({info['saved']} of "
                  f"{info['recorded']} changes saved, limit {info['limit']}): compared over periods 0 .. "
                  f"{info['stop_period']} only")


def node_events(run: dict) -> dict[tuple, list[tuple[float, int]]]:
    """{(circIndxs, node name): [(t in PER, value)]} with each list in time
    order, one value per instant."""
    names = {}
    for ent in run['map'].values():
        nodes = [n if isinstance(n, str) else n['name'] for n in ent.get('nodes') or []]
        for inst in ent.get('instances') or []:
            for ni, nm in enumerate(nodes):
                names[(tuple(inst['circIndxs']), ni)] = nm
    out = {}
    for r in run['chngs']:
        key = (tuple(r['circIndxs']), names.get((tuple(r['circIndxs']), r['nodeIndx']), str(r['nodeIndx'])))
        out.setdefault(key, []).append((float(r['updTm']), r['value']))
    for key, ev in out.items():
        ev.sort(key=lambda e: e[0])
        # one value per instant, the last: Swift writes a bus once per bit
        # when its bits change at the same time (KM_CMPL12's OUT: 12 records
        # at each edge), where the VCD holds only the final value
        last = []
        for t, v in ev:
            if last and t == last[-1][0]:
                last[-1] = (t, v)
            else:
                last.append((t, v))
        out[key] = last
    return out


def compare(a: dict, b: dict, finish: float) -> dict:
    """iVerilog (a) against Swift (b): values before each period boundary,
    then change counts."""
    ea, eb = node_events(a), node_events(b)
    eps, skip = float(CFG['sample_before_edge']), int(CFG['skip_periods'])
    n = int(finish + 1e-9)

    # each node's change times, once: the value at t is the last change
    # before t, found by binary search (re-scanning every list for every
    # period took minutes on the CLA designs)
    ta = {k: [te for te, _v in ev] for k, ev in ea.items()}
    tb = {k: [te for te, _v in ev] for k, ev in eb.items()}

    def value_at(ev, t, tl):
        i = bisect.bisect_left(tl, t) - 1
        return ev[i][1] if i >= 0 else None

    only = sorted(set(ea) ^ set(eb))
    first = None
    for k in range(skip + 1, n + 1):
        t = k - eps
        for key in sorted(set(ea) & set(eb)):
            va, vb = value_at(ea[key], t, ta[key]), value_at(eb[key], t, tb[key])
            if va is not None and va != vb:
                first = {'period': k, 'scope': list(key[0]), 'node': key[1], 'iverilog': va, 'swift': vb}
                break
        if first:
            break
    def changes(ev):
        """Real changes (the value differs from the one before) after the
        initialization periods: iVerilog's start-up x, written as 0 by
        vcd2swift, resolves with a 0 -> 0 record that is no change."""
        out, prev = [], None
        for t, v in ev:
            if v != prev and skip < t < finish:
                out.append((t, v))
            prev = v
        return out
    count = lambda ev: len(changes(ev))
    diff = {f'{list(k[0])}.{k[1]}': [count(ea[k]), count(eb[k])]
            for k in sorted(set(ea) & set(eb)) if count(ea[k]) != count(eb[k])}

    def by_period(ev):
        out = {}
        for t, v in changes(ev):
            out.setdefault(int(t), []).append((round(t, 4), v))
        return out
    # where the counts differ: the first periods, with each simulator's changes
    where = {}
    for k in sorted(set(ea) & set(eb)):
        if count(ea[k]) == count(eb[k]):
            continue
        pa, pb = by_period(ea[k]), by_period(eb[k])
        bad = [p for p in sorted(set(pa) | set(pb)) if len(pa.get(p, [])) != len(pb.get(p, []))]
        where[f'{list(k[0])}.{k[1]}'] = [{'period': p, 'iverilog': pa.get(p, []), 'swift': pb.get(p, [])}
                                          for p in bad[:3]]
    tot = (sum(count(v) for v in ea.values()), sum(count(v) for v in eb.values()))
    verdict = 'FAIL' if first else ('GLITCH-ONLY' if diff else 'PASS')
    pa, pb = a.get('power_w'), b.get('power_w')
    power_ok = pa is None or pb is None or abs(pb - pa) <= CFG['power_tolerance'] * abs(pa)
    if verdict != 'FAIL' and not power_ok:
        verdict = 'FAIL'
        first = {'power': [pa, pb]}
    return {'verdict': verdict, 'first': first, 'count_diff': diff, 'count_diff_at': where,
            'changes': list(tot),
            'only_in_one': [f'{list(k[0])}.{k[1]}' for k in only]}


def spec_drift(R, tb: str) -> list[str]:
    """The stimulus sections that differ between the iVerilog spec and the
    Swift spec (SimSpcs) after both runs (run_sim_ui._spec_stimulus): []
    when both got the same inputs."""
    ipath, spath = R._ensure_specs_file(tb, 'iVerilog'), R._SWIFT_SPECS_DIR / f'{tb}.yml'
    if not spath.exists():
        return ['no Swift spec']
    a = R._spec_stimulus(R.rd_yml(str(ipath)) or {})
    b = R._spec_stimulus(R.rd_yml(str(spath)) or {})
    return [k for k in a if a[k] != b[k]]


def compare_tb(R, tb: str) -> dict:
    win = R.build_symbol_window(tb)
    if isinstance(win, int):
        return {'tb': tb, 'verdict': 'CRASH', 'first': 'run_sim_ui could not load the testbench'}
    spec_path = R._ensure_specs_file(tb, 'iVerilog')
    if not spec_path.exists():
        return {'tb': tb, 'verdict': 'NO-SPEC',
                'first': f'no iVerilog stimulus spec ({spec_path}): the testbench was never run '
                         f'in iVerilog here; run its characterization flow first'}
    spec = R.rd_yml(str(spec_path)) or {}
    consts = spec.get('Constants') or {}
    if isinstance(consts, list):
        consts = {str(c[0]): c[1] for c in consts}
    per_ps = float(consts.get('PER', 0) or 0) or (R._per_from_params(win._params) * 1e12)
    finish = R._waveform_expr_to_ps(spec.get('FinishTime'), {'PER': per_ps}) / per_ps
    runs = {sim: run_one(R, win, tb, sim, finish) for sim in SIMULATORS}
    window, note = finish, None
    if runs['Swift']['status'] == 'OK':
        window, note = saved_window(R, tb, runs['Swift'], finish)
        if note:
            print(f'[sim_compare] {tb}: {note}', flush=True)
    for s in SIMULATORS:
        if runs[s]['status'] == 'OK':
            runs[s]['power_w'] = power_of(win, tb, s, runs[s], window)
    res = {'tb': tb, 'wall_s': [runs[s].get('wall_s') for s in SIMULATORS],
           'power_w': [runs[s].get('power_w') for s in SIMULATORS]}
    if note:
        res['note'] = note
    bad = [s for s in SIMULATORS if runs[s]['status'] != 'OK']
    if bad:
        s = bad[0]
        return {**res, 'verdict': runs[s]['status'], 'first': f"{s}: {runs[s]['message']}"}
    drift = spec_drift(R, tb)
    if drift:
        return {**res, 'verdict': 'SPEC-DRIFT',
                'first': f"the Swift spec (SimSpcs) differs from the iVerilog spec in {', '.join(drift)}"}
    return {**res, **compare(runs['iVerilog'], runs['Swift'], window)}


def characterization_testbenches() -> list[str]:
    """Every characterization testbench: PowerConfig/TST_* with a km_tb_lib
    schematic, except those marked `ignore: true` in cell_exemptions.yml."""
    from lib import cell_inventory
    skip = cell_inventory.ignored()
    return sorted(p.name for p in (SIMLIB / 'PowerConfig').glob('TST_*')
                  if (cell_inventory.TB_DIR / f'{p.name}.sch').exists()
                  and not cell_inventory.is_ignored(p.name, skip))


def fmt_first(r: dict) -> str:
    note = r.get('note')                     # Swift saving stopped: the window compared
    f = r.get('first')
    if not f:
        text = ''
    elif isinstance(f, str):
        text = f
    elif 'power' in f:
        text = f"power {f['power'][0] * 1e6:.2f} / {f['power'][1] * 1e6:.2f} uW"
    else:
        text = f"period {f['period']}: {f['scope']}.{f['node']} iVerilog {f['iverilog']} Swift {f['swift']}"
    return '; '.join(x for x in (text, note) if x)


def write_md(results: list[dict]) -> None:
    md = CFG['md']
    counts = {}
    for r in results:
        counts[r['verdict']] = counts.get(r['verdict'], 0) + 1
    uw = lambda p: f'{p * 1e6:.2f}' if p is not None else '-'
    sec = lambda s: f'{s:.1f}' if s is not None else '-'
    rows = [setTmplt(md['row'], dict(
        tb=r['tb'], verdict=f"**{r['verdict']}**" if r['verdict'] not in ('PASS', 'GLITCH-ONLY') else r['verdict'],
        first=fmt_first(r).replace('|', '/'),
        changes=' / '.join(str(x) for x in r.get('changes') or []) or '-',
        power=' / '.join(uw(p) for p in r.get('power_w') or [None, None]) + ' uW',
        time=' / '.join(sec(s) for s in r.get('wall_s') or [None, None]) + ' s'))
        for r in results]
    RESULTS_MD.write_text(setTmplt(md['head'], dict(
        timeout=CFG['timeout_s'], tol=f"{CFG['power_tolerance'] * 100:g}",
        counts='\n'.join(f'| {k} | {v} |' for k, v in sorted(counts.items())),
        rows='\n'.join(rows))))
    print(f'wrote {RESULTS_MD}')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('testbenches', nargs='*')
    ap.add_argument('--all-characterization', action='store_true',
                    help='every characterization testbench (PowerConfig/TST_* with a schematic)')
    ap.add_argument('--md', action='store_true', help='also write docs/SWIFT_COMPATIBILITY.md')
    ap.add_argument('--update', action='store_true',
                    help='merge into the existing results (these testbenches replaced, the '
                         'others kept) and rewrite docs/SWIFT_COMPATIBILITY.md from them')
    args = ap.parse_args(argv)
    tbs = list(args.testbenches) + (characterization_testbenches() if args.all_characterization else [])
    if not tbs:
        ap.error('name testbenches, or --all-characterization')
    R = _ui()
    results = []
    for tb in tbs:
        print(f'[sim_compare] {tb} ...', flush=True)
        try:
            r = compare_tb(R, tb)
        except Exception as exc:                 # one testbench never stops the inventory
            r = {'tb': tb, 'verdict': 'CRASH', 'first': f'{type(exc).__name__}: {exc}'[:200]}
        results.append(r)
        print(f"[sim_compare] {tb}: {r['verdict']}  {fmt_first(r)}  changes {r.get('changes')}"
              f"  power {r.get('power_w')}  time {r.get('wall_s')}", flush=True)
        if r.get('count_diff'):
            print('    change counts differ (iVerilog, Swift): '
                  + ', '.join(f'{k} {v}' for k, v in list(r['count_diff'].items())[:8]))
            for node, at in list((r.get('count_diff_at') or {}).items())[:2]:
                for a in at[:2]:
                    print(f"      {node} period {a['period']}: iVerilog {a['iverilog']}  Swift {a['swift']}")
    if args.update and RESULTS_YML.exists():
        new = {r['tb'] for r in results}
        kept = [r for r in yaml.safe_load(RESULTS_YML.read_text()) or [] if r['tb'] not in new]
        results = sorted(kept + results, key=lambda r: r['tb'])
    RESULTS_YML.write_text(yaml.safe_dump(
        [{k: v for k, v in r.items()} for r in results], sort_keys=False, width=110))
    if args.md or args.update:
        write_md(results)
    return 0


if __name__ == '__main__':
    sys.exit(main())
