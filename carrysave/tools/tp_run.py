#!/usr/bin/env python3
"""Timing and power of a Struct netlist for a bench's vectors (docs/procedures/timing_power.md; plan step 5).

    vy tools/tp_run.py NETLIST.yml BENCH_SPEC.yml [--periods N] [--swift [check]]

--periods N: the first N periods of the bench (default 274, lib/tp_sim.yaml default_periods, designer 2026-12-11;
0 = the whole bench, as the committed out/tp/<cell>/ reports of the add-circuit records).

--power-from K, --power-periods N: the power is the mean over periods K .. K+N-1 (period k starts at k * PER, as in
SimLib's Measure -> Power); the timing checks still cover every period run. Default: every period after power-up.

--swift (or TP_SWIFT=1): the periods run in the Swift executable ArchTime (lib/tp_swift.py), F3 against
Struct.run_cycles (in Swift too with CARRYSAVE_SWIFT=1); --swift check (TP_SWIFT=check): both, every result compared.

BENCH_SPEC: the bench's VerilogSpecs/TST_<cell>.yml (tools/arch_vectors.py). Each input takes the time of its
change within the period from the spec (older specs: 0.5 PER, from 2026-12-07: 0.1 PER). Writes, under
out/tp/<cell>/: timing.yaml (per output bit: latest vector arrival and its period, STA early/late, the STA
critical path of the latest output), power.yaml (mean energy per period by kind and by cell, mean power, counts),
periods.npz (per period: energies, latest output arrival); and under results/<cell>/: register_activity.yaml and
.html (each register's changes per clock, most active first; --no-reg-activity leaves them out, rule 13). Exit 1 if a check fails (F3, or a vector arrival
outside the STA window).
"""
import argparse, copy, json, math, os, re, sys, time
from pathlib import Path
from string import Template
import numpy as np
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'lib'))
from arch_netlist import Struct          # noqa: E402
from tp_cells import CFG                 # noqa: E402
from tp_netlist import Flat              # noqa: E402
from tp_sim import TimedSim, new_acc     # noqa: E402
import tp_power_tree                      # noqa: E402
import tp_reg_activity                    # noqa: E402
import tp_swift                           # noqa: E402
from tp_sta import sta, path             # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
# libyaml's C dumper when installed (the reports' text is the same as yaml.safe_dump's)
dump_yaml = lambda d, **kw: yaml.dump(d, Dumper=getattr(yaml, 'CSafeDumper', yaml.SafeDumper), **kw)
MSG = CFG['messages']


def read_bench(spec, inputs):
  """(PER, [(values {input: int}, times {input: ps in the period})]) from a VerilogSpecs file."""
  y = yaml.safe_load(Path(spec).read_text())
  per = float(y['Constants']['PER'])
  tm = lambda s: float(eval(str(s), {'__builtins__': {}}, {'PER': per}))
  periods, cur = {}, {i: 0 for i in inputs}
  for e in y['TimeSpcs']:
    t = tm(e['tm'])
    n = int(math.floor(t / per + 1e-9))
    for name, v in e['vls']:
      if name in inputs:
        periods.setdefault(n, {})[name] = (int(str(v), 0), t - n * per)
  out = []
  n_end = max(periods) + 1                      # through FinishTime, the last inputs held (an impulse response)
  if 'FinishTime' in y:
    n_end = max(n_end, int(math.floor(tm(y['FinishTime']) / per + 1e-9)))
  for n in range(n_end):
    times = {i: CFG['input_arrival_per'] * per for i in inputs}
    for name, (v, t) in periods.get(n, {}).items():
      cur[name] = v
      times[name] = t
    out.append((dict(cur), times))
  return per, out


def async_rise_periods(f, sim, vecs):
  """The periods (k > 0) in which a flip-flop's async load or clear pin rises mid-period: a rise =
  the pin's net changed in the period (t_in > 0) to 1. Struct's cycle-granular model shows such a
  load one period late (rule 6, extended 2026-12-10 - TST_CMPLX_RSNTR3's period 17, XR, INIT
  rising at 17.1*PER), so those periods' differences are printed apart, not counted."""
  pins = set()
  for lf in f.order:
    if lf.model == 'flop':
      sp = sim.flops[lf.name].spec
      al = sp.get('aload')
      ps = ([al[0]] if al else []) + ([sp['clear']] if sp.get('clear') else [])
      pins.update(lf.ins[p] for p in ps if p in lf.ins)
  # top-level input nets carry a bit suffix in the flat graph ('INIT[0]') while the bench's change
  # times are keyed by the Struct input name ('INIT'); match on the base name. Internal async pins
  # are never in t_in and simply never match.
  bases = {n.split('[')[0] for n in pins}
  return {k for k, (inp, t_in) in enumerate(vecs)
          if k and any(b in t_in and t_in[b] > 0 and inp.get(b, 0) == 1 for b in bases)}


def power_window(first, n, total):
  """(first period, periods) of --power-from / --power-periods, checked; None = every period after power-up.
  Period k starts at k * PER, as in SimLib's Measure -> Power; period 0 is the power-up, never charged."""
  if first is None and n is None:
    return None
  first = 1 if first is None else first
  n = total - first if n is None else n
  if first < 1 or n < 1 or first + n > total:
    raise SystemExit(setTmplt(MSG['bad_window'], {'a': first, 'n': n, 'last': total - 1}))
  return None if (first, n) == (1, total - 1) else (first, n)


def energy_between(before, after):
  """after - before: the energies and counts charged between two points of one run (acc of tp_sim.new_acc: running
  sums from period 1). Setup and hold slacks are not sums: after's are kept. before None = nothing charged yet."""
  if before is None:
    return after
  sub = lambda a, b: {k: v - b.get(k, 0) for k, v in a.items()}
  none = [0.0] * 4
  return {**after, 'e': sub(after['e'], before['e']), 'by_cell': sub(after['by_cell'], before['by_cell']),
          'n': sub(after['n'], before['n']),
          'leaf': {k: [x - y for x, y in zip(v, before['leaf'].get(k, none))] for k, v in after['leaf'].items()}}


def python_loop(f, s, sim, vecs, per, changes=None, marks=None):
  """TimedSim period by period, F3 against Struct.step, vector arrivals against STA. changes: a dict that receives
  the power-up values ('init') and every net change ('events': [period, half, net, ps in the period]), for
  tools/arch_run.py's timed waveforms (each change flips its bit: one transition per net per half, rule 2). marks:
  {k: None}: each is set to a copy of acc after the first k periods (a power window's two ends)."""
  acc = new_acc()
  outs = f.outputs
  late = {n: (-1.0, None) for n in outs}
  t_rows, f3, outside, state, m = [], 0, 0, {}, 0
  sta_cache = {}
  clocks, f3_pu = set(s.mainclk) | set(s.midclk), []
  apart = async_rise_periods(f, sim, vecs)          # rule 6, extended 2026-12-10
  for k, (inp, t_in) in enumerate(vecs):
    ref, state = s.step(inp, state)
    r = sim.step(inp, t_in, acc)
    vals = sim.old
    for name, w in s.width.items():
      if name in clocks:                            # Struct gives a clock net its input value; ours ends half B high
        continue
      bits = [vals.get(f'{name}[{j}]') for j in range(w)]
      if None not in bits and sum(b << j for j, b in enumerate(bits)) != ref[name]:
        if k == 0:                                  # power-up period: Struct's start values (rule 3, F3 note)
          f3_pu.append(name)
        elif k in apart:                            # an async-load pin rose mid-period: Struct shows the load a period late
          f3_pu.append(f'{name} (period {k})')
        else:
          f3 += 1
    if r is None:
      if changes is not None:
        changes['init'] = dict(sim.old)
      continue
    if changes is not None:
      changes['events'] += [[k, h, n, tv] for h, th in enumerate(r[1]) for n, tv in th.items()]
    m += 1
    for h, th in enumerate(r[1]):
      key = (h, tuple(sorted(t_in.items())))
      if key not in sta_cache:
        sta_cache[key] = sta(f, t_in, h, per)
      arr = sta_cache[key]
      for n, tv in th.items():
        e, l, _ = arr.get(n, (None, None, None))
        if e is None or not e - 1e-9 <= tv <= l + 1e-9:
          outside += 1
    tt = {**r[1][0], **r[1][1]}
    for n in outs:
      if n in tt and tt[n] > late[n][0]:
        late[n] = (tt[n], k)
    t_rows.append(max([tt[n] for n in outs if n in tt], default=np.nan))
    if marks and k + 1 in marks:
      marks[k + 1] = copy.deepcopy(acc)
  return acc, late, t_rows, f3, f3_pu, outside, sta_cache, m


def main(argv=None):
  ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
  ap.add_argument('netlist'); ap.add_argument('bench'); ap.add_argument('--periods', type=int, default=CFG['default_periods'],
                  help=f"periods run (default {CFG['default_periods']}, lib/tp_sim.yaml default_periods; 0 = the whole bench)")
  ap.add_argument('--depth', type=int, default=2, help='power tree levels printed')
  ap.add_argument('--top', type=int, default=8, help='largest children per node printed; the rest summed; 0 = all')
  ap.add_argument('--order', choices=('power', 'name'), default='power', help='tree children largest first, or by name')
  ap.add_argument('--swift', nargs='?', const='1', default=None,
                  help='run the periods in Swift ArchTime (lib/tp_swift.py); check: both, every result compared')
  ap.add_argument('--reg-activity', action=argparse.BooleanOptionalAction, default=CFG['reg_activity']['default'],
                  help='count each register\'s changes and write register_activity.yaml/.html (default on, lib/tp_sim.yaml reg_activity)')
  ap.add_argument('--port', choices=('swift', 'julia', 'rust'), default=None,
                  help='run the periods in this port (swift = --swift; julia, rust: tools/tp_ports_check.yaml commands)')
  ap.add_argument('--net-changes', metavar='JSON', help='write every net change (Python, or the port that runs the periods; tools/arch_run.py)')
  ap.add_argument('--power-from', type=int, metavar='K', help='charge power from period K on (default 1, the first after power-up)')
  ap.add_argument('--power-periods', type=int, metavar='N', help='charge power over N periods (default: to the end); timing is always over all')
  a = ap.parse_args(argv)
  f = Flat(a.netlist)
  s = Struct(a.netlist)
  per, vecs = read_bench(a.bench, f.top.inputs)
  vecs = vecs[:a.periods] if a.periods else vecs
  win = power_window(a.power_from, a.power_periods, len(vecs))
  ends = (win[0], sum(win)) if win else ()          # the window = the first ends[1] periods less the first ends[0]
  marks = {k: None for k in ends if 1 < k}
  print(setTmplt(MSG['run'], {'cell': f.name, 'n': len(vecs), 'per': per, 'bench': a.bench, 'leaves': len(f.leaves)}))
  sim = TimedSim(f, per)
  outs = f.outputs
  mode = a.swift or ('1' if a.port else '') or os.environ.get('TP_SWIFT') or ''
  port = a.port or 'swift'
  t0 = time.time()
  if mode in ('', '0', 'check'):
    changes = {'per': per, 'init': {}, 'events': []} if a.net_changes else None
    acc, late, t_rows, f3, f3_pu, outside, sta_cache, m = python_loop(f, s, sim, vecs, per, changes, marks)
    if changes is not None and mode in ('', '0'):  # check: the port writes them (below)
      Path(a.net_changes).write_text(json.dumps(changes))
  t1 = time.time()
  if mode not in ('', '0'):
    sim_sw = TimedSim(f, per)
    odir0 = ROOT / CFG['out_dir'] / f.name.lower()
    odir0.mkdir(parents=True, exist_ok=True)
    sw_cache = {}
    def sta_fn(ff, t_in, h, pr):
      key = (h, tuple(sorted(t_in.items())))
      if key not in sw_cache:
        sw_cache[key] = sta(ff, t_in, h, pr)
      return sw_cache[key]
    s_acc, s_late, s_rows, s_out, vals, secs = tp_swift.run(f, sim_sw, s, vecs, per, sta_fn, odir0, a.net_changes, port)
    ref = s.run_cycles([inp for inp, _ in vecs])
    s_f3, s_pu = 0, []
    apart = async_rise_periods(f, sim_sw, vecs)     # rule 6, extended 2026-12-10
    for k, (row, rf) in enumerate(zip(vals, ref)):
      for name, x in row.items():
        if x != rf[name]:
          if k == 0:
            s_pu.append(name)
          elif k in apart:                          # an async-load pin rose mid-period: Struct shows the load a period late
            s_pu.append(f'{name} (period {k})')
          else:
            s_f3 += 1
    t2 = time.time()
    print(setTmplt(MSG['swift_time' if port == 'swift' else 'port_time'], {'port': port, 't': f'{t2 - t1:.2f}', 'exp': f"{secs['export']:.2f}", 'sw': f"{secs['swift']:.2f}",
                                       'sim': f"{secs['swift_sim']:.3f}", 'rd': f"{secs['read']:.2f}",
                                       'n': len(vecs), 'per_ms': f"{secs['swift_sim'] / max(1, len(vecs)) * 1e3:.4f}"}))
    if mode == 'check':
      py = {'acc': acc, 'late': late, 't_rows': t_rows, 'outside': outside, 'f3': f3, 'f3_pu': f3_pu}
      sw = {'acc': s_acc, 'late': s_late, 't_rows': s_rows, 'outside': s_out, 'f3': s_f3, 'f3_pu': s_pu}
      bad = tp_swift.compare(py, sw)
      print(setTmplt(MSG['swift_check'], {'n': len(bad), 'py': f'{t1 - t0:.2f}', 'sw': f'{t2 - t1:.2f}',
                                          'first': '; first: ' + '; '.join(f'{x} py {y} sw {z}' for x, y, z in bad[:5]) if bad else ''}))
      if bad:
        return 1
    acc, late, t_rows, outside, f3, f3_pu, sta_cache, m = s_acc, s_late, s_rows, s_out, s_f3, s_pu, sw_cache, len(vecs) - 1
  else:
    print(setTmplt(MSG['python_time'], {'t': f'{t1 - t0:.2f}', 'n': len(vecs)}))
  if win:
    if mode not in ('', '0'):                       # a port returns only its final sums: run it to each end
      wdir = odir0 / 'window'
      wdir.mkdir(exist_ok=True)
      for k in marks:
        marks[k] = acc if k == len(vecs) else tp_swift.run(f, TimedSim(f, per), s, vecs[:k], per, sta_fn, wdir, None, port)[0]
    slacks = {k: acc[k] for k in ('setup', 'hold')}   # timing: the whole run's
    acc, m = {**energy_between(marks.get(ends[0]), marks[ends[1]]), **slacks}, win[1]
    print(setTmplt(MSG['power_window'], {'a': win[0], 'b': ends[1] - 1, 'n': m}))
  arr = sta_cache[next(iter(sta_cache))] if sta_cache else {}
  arrB = sta_cache.get((1, next(iter(sta_cache))[1]), {}) if sta_cache else {}
  sta_late = lambda n: max([a[n][1] for a in (arr, arrB) if n in a], default=None)
  worst = max(late, key=lambda n: late[n][0], default=None)    # None: no timed outputs (only recorders)
  sta_worst = max((n for n in outs if sta_late(n) is not None), key=sta_late, default=None)
  odir = ROOT / CFG['out_dir'] / f.name.lower()
  odir.mkdir(parents=True, exist_ok=True)
  rnd = lambda x: None if x is None else round(float(x), 3)
  tot = acc['e']
  src = arr if sta_worst in arr and arr[sta_worst][1] == sta_late(sta_worst) else arrB
  (odir / 'timing.yaml').write_text(dump_yaml({
      'netlist': str(Path(a.netlist).resolve()), 'bench': str(Path(a.bench).resolve()), 'per_ps': per,
      'periods': len(vecs), 'note': 'times in ps from the falling CLK edge; STA per half period (A from 0, B from PER/2)',
      'outputs': {n: {'vector_latest_ps': rnd(late[n][0]) if late[n][1] is not None else None, 'period': late[n][1],
                      'sta_late_ps': rnd(sta_late(n))} for n in outs},
      'sta_critical_path': [{'net': n, 'late_ps': rnd(l), 'via': v} for n, l, v in path(f, src, sta_worst)] if sta_worst else [],
  }, sort_keys=False, width=110))
  regs = {'setup': {k: {'slack_ps': rnd(x[0]), 'period': x[1], 'pin': x[2]} for k, x in sorted(acc['setup'].items(), key=lambda kv: kv[1][0])},
          'hold': {k: {'slack_ps': rnd(x[0]), 'period': x[1], 'pin': x[2]} for k, x in sorted(acc['hold'].items(), key=lambda kv: kv[1][0])}}
  (odir / 'registers.yaml').write_text(dump_yaml(regs, sort_keys=False, width=110))
  (odir / 'power.yaml').write_text(dump_yaml({
      'periods_charged': m, **({'power_window': {'first_period': win[0], 'last_period': ends[1] - 1}} if win else {}), 'per_ps': per,
      'mean_energy_fJ': {k: rnd(v / m) for k, v in tot.items()},
      'mean_power_uW': rnd(sum(tot.values()) / m / per * 1e3),
      'by_cell_fJ_per_period': {c: rnd(v / m) for c, v in sorted(acc['by_cell'].items(), key=lambda x: -x[1])},
      'counts': acc['n'],
      'not_modelled': 'glitch propagation (rule 2); input slew (one input edge, rule 4)',
  }, sort_keys=False, width=110))
  np.savez(odir / 'periods.npz', latest_output_ps=np.array(t_rows))
  tree = tp_power_tree.build(f, acc, m, per)
  if win:
    tree['window'] = setTmplt(MSG['window'], {'a': win[0], 'b': ends[1] - 1})
  (odir / 'power_tree.yaml').write_text(dump_yaml(tree, sort_keys=False, width=110, allow_unicode=True))
  (odir / 'power_tree.html').write_text(tp_power_tree.html(tree))
  ra = tp_reg_activity.build(f, sim if mode in ('', '0') else sim_sw, acc, m, per) if a.reg_activity else None
  if ra and win:
    ra['note'] = f"{setTmplt(MSG['window'], {'a': win[0], 'b': ends[1] - 1}).capitalize()} of the run. {ra['note']}"
  if ra:                                            # results/<cell>/, not out/ (designer, 2026-12-13)
    rdir = ROOT / CFG['reg_activity']['results_dir'] / f.name.lower()
    rdir.mkdir(parents=True, exist_ok=True)
    (rdir / 'register_activity.yaml').write_text(dump_yaml(ra, sort_keys=False, width=110))
    (rdir / 'register_activity.html').write_text(tp_reg_activity.html(ra))
  e_tot = sum(tot.values()) / m
  if worst is not None:
    print(setTmplt(MSG['timing'], {'t_vec': rnd(late[worst][0]), 'net': worst, 'period': late[worst][1],
                                   't_sta': rnd(sta_late(sta_worst)) if sta_worst else '-', 'sta_net': sta_worst}))
  else:
    print(MSG['no_outputs'])
  print(setTmplt(MSG['power'], {'e_in': rnd(tot['inputs'] / m), 'e_g': rnd(tot['gates'] / m), 'e_ff': rnd(tot['flops'] / m),
                                'e_ffn': rnd(tot['flop_nets'] / m), 'e_leak': rnd(tot['leakage'] / m), 'e_tot': rnd(e_tot),
                                'p_uW': rnd(e_tot / per * 1e3)}))
  if acc['setup'] or acc['hold']:
    ws = min(acc['setup'].items(), key=lambda kv: kv[1][0], default=(None, (None, None, None)))
    wh = min(acc['hold'].items(), key=lambda kv: kv[1][0], default=(None, (None, None, None)))
    print(setTmplt(MSG['regs'], {'n': len(sim.flops), 'setup': rnd(ws[1][0]), 's_ff': ws[0], 's_pin': ws[1][2], 's_per': ws[1][1],
                                 'hold': rnd(wh[1][0]), 'h_ff': wh[0], 'h_pin': wh[1][2], 'h_per': wh[1][1]}))
  print(setTmplt(MSG['counts'], {k: acc['n'].get(k, 0) for k in ('transitions', 'grouped', 'fallback', 'glitches')}))
  print(setTmplt(MSG['checks'], {'f3': f3, 'outside': outside}))
  if f3_pu:
    print(setTmplt(MSG['f3_powerup'], {'nets': ', '.join(f3_pu)}))
  bad, d_top, d_grp = tp_power_tree.check(tree, sum(tot.values()) / m)
  print(setTmplt(MSG['tree_check'], {'bad': len(bad), 'd_top': f'{d_top:.2e}', 'd_grp': f'{d_grp:.2e}',
                                     'file': odir / 'power_tree.yaml'}))
  print(tp_power_tree.show(tree, a.depth, a.top, a.order))
  if ra:
    print(tp_reg_activity.summary(ra))
  print(setTmplt(MSG['reports'], {'dir': odir}))
  return 1 if f3 or outside else 0


if __name__ == '__main__':
  sys.exit(main())
