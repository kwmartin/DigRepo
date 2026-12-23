#!/usr/bin/env python3
"""A/B check of the timing/power ports - Julia TpJulia and Rust tpsim - against ONE Python TimedSim reference
(tp_run.python_loop) and one Struct F3 reference (run_cycles), every result compared at relative 1e-9 (lib/tp_swift.py
compare). Written 2026-12-11 (designer: reuse one Python reference): tools/tp_jl_check.py and tools/tp_rs_check.py each
ran the 225 s Python reference and the 30 s Struct run on CMPLX_FLTR3E; they are now this tool with one port.

    vy tools/tp_ports_check.py NETLIST.yml BENCH_SPEC.yml [--ports julia,rust] [--in IN.json] [--periods N]

--periods: the first N periods of the bench (default 274, lib/tp_sim.yaml default_periods, designer 2026-12-11; 0 = all);
the request file must have been written by `tp_run.py --swift` with the same N.

The request file (default out/tp/<cell>/archtime_in.json) must match this netlist+bench (checked: periods, per,
leaves); regenerate a stale one with `vy tools/tp_run.py NETLIST.yml BENCH.yml --swift`. Each port runs as a
subprocess (it never calls Python); its result (out/tp/<cell>/julia_out.json, rust_out.json) is rebuilt exactly as
lib/tp_swift.py run() does and compared. F3 of every port against Struct's values; the power-up period and the periods
whose async-load pin rises mid-period print apart, not counted (docs/procedures/timing_power.md rule 6). Ports and
messages: tools/tp_ports_check.yaml. Exit 1 on any difference, 2 on a stale request or a missing binary.

The Python reference is run only when needed (designer, 2026-12-12: "Python should be simulated if needed, otherwise
the previous times for Python should be used"). While it runs, an audit hook records every file it reads; with the
CarrySave/SimLib modules loaded, their SHA-256 and the netlist, bench and period count are saved with its results in
out/tp/<cell>/py_reference_<N>.pkl (machine-local, not committed). The next check reuses them if every hash matches,
and runs Python again, naming the changed file, if any differs. --rerun-python forces a run.

Net changes (plan ~/.claude/plans/arch-sim-simulator-ui.md Part B item 1, 2026-12-14): a port with `changes_args` in
tools/tp_ports_check.yaml also writes every net's power-up value and each net change, {per, init: {net: value},
events: [[period, half, net, ps]]} (out/tp/<cell>/<port>_changes.json), the format of `tp_run.py --net-changes`
(python_loop); they are compared with Python's, events keyed by (period, half, net), times at relative 1e-9.
"""
import argparse, datetime, hashlib, json, os, pickle, shutil, subprocess, sys, time
from pathlib import Path
from string import Template
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'lib'))
sys.path.insert(0, str(ROOT / 'tools'))
import tp_swift                                          # noqa: E402
from tp_run import python_loop, read_bench, async_rise_periods  # noqa: E402
from tp_cells import CFG                                 # noqa: E402
from tp_netlist import Flat                              # noqa: E402
from tp_sim import TimedSim, INPUTS_NODE                 # noqa: E402
from arch_netlist import Struct                          # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
Y = yaml.safe_load((Path(__file__).with_suffix('.yaml')).read_text())
MSG, PORTS = Y['msg'], Y['ports']


def port_result(o, req, ref, apart):
    """A port's output file as the Python result's structure (as lib/tp_swift.py run())."""
    leaves, flops = req['leaves'], req['flops']
    acc = {'leaf': {(leaves[i]['name'] if i >= 0 else INPUTS_NODE): p for i, p in o['leaf']},
           'e': o['e'], 'by_cell': o['byCell'],
           'n': {k: v for k, v in o['n'].items() if k in ('transitions', 'grouped', 'fallback', 'glitches') or v},
           'setup': {}, 'hold': {}}
    for which in ('setup', 'hold'):
        for i, slack, period, pin in o[which]:
            acc[which][leaves[i]['name']] = (slack, period, flops[leaves[i]['type']]['dataNames'][pin])
    late = {req['netNames'][n]: (tv, None if pk < 0 else pk) for n, tv, pk in o['late']}
    f3, f3_pu = 0, []
    for k, (row, rf) in enumerate(zip(o['f3'], ref)):
        for x, h in zip(req['f3'], row):
            name, val = x['name'], int(h, 16)
            if val != rf[name]:
                if k == 0:
                    f3_pu.append(name)
                elif k in apart:
                    f3_pu.append(f'{name} (period {k})')
                else:
                    f3 += 1
    return {'acc': acc, 'late': late, 't_rows': o['tRows'], 'outside': o['outside'], 'f3': f3, 'f3_pu': f3_pu}


_READS = None                                        # set of files read while recording, else None


def _audit(event, args):
    """Audit hook: note every file opened for reading while _READS is a set (open, io.open, Path.read_text, imports)."""
    if _READS is None or event != 'open':
        return
    path, mode, flags = args
    if not isinstance(path, (str, bytes, os.PathLike)):
        return                                           # an open file descriptor
    if isinstance(mode, str):
        if any(c in mode for c in 'wax+'):
            return
    elif flags is not None and flags & (os.O_WRONLY | os.O_RDWR):
        return
    _READS.add(os.path.abspath(os.fsdecode(path)))


sys.addaudithook(_audit)


# The checker's own files choose the periods (in the key) and run the ports: no part of the reference, so an
# edit to them does not make Python run again (designer, 2026-12-12: an edit adding the Swift port re-ran it).
_SELF = {str(Path(__file__).resolve()), str(Path(__file__).with_suffix('.yaml').resolve())}


def _sha(path):
    """SHA-256 of a file, or None if it is gone."""
    try:
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()
    except OSError:
        return None


def _manifest(reads, odir):
    """{path: sha} of the files the reference read and of the modules loaded from outside the interpreter and venv;
    the output directory and byte-code caches are left out (they are results, not inputs)."""
    files = set(reads)
    for m in list(sys.modules.values()):
        f = getattr(m, '__file__', None)
        if f and not f.startswith((sys.prefix, sys.base_prefix)):
            files.add(os.path.abspath(f))
    keep = [f for f in files if os.path.isfile(f) and '__pycache__' not in f and not f.startswith(str(odir) + os.sep)
            and f not in _SELF]
    return {f: _sha(f) for f in sorted(keep)}


def _key(a, n):
    return {'netlist': os.path.abspath(a.netlist), 'bench': os.path.abspath(a.bench), 'periods': n}


def _saved_reference(path, key):
    """(saved record, None) if it can be reused, else (None, reason)."""
    if not path.exists():
        return None, MSG['reuse_none']
    try:
        rec = pickle.loads(path.read_bytes())
    except Exception as e:                               # noqa: BLE001 - any unreadable file means: run again
        return None, setTmplt(MSG['reuse_unreadable'], {'err': e})
    if rec.get('key') != key:
        return None, MSG['reuse_key']
    for f, h in rec['files'].items():
        if f not in _SELF and _sha(f) != h:
            return None, setTmplt(MSG['reuse_changed'], {'file': f})
    return rec, None


def changes_view(ch):
    """Net changes as compared: per, init, and {(period, half, net): ps} (order-free: ports list a half's changes in
    their own order)."""
    return {'per': float(ch['per']), 'init': ch['init'], 'events': {(k, h, n): t for k, h, n, t in ch['events']}}


def run_port(name, inp, out, changes=None):
    """Run one port; (exit code, output text)."""
    p = PORTS[name]
    sub = {'inp': str(inp), 'out': str(out), 'changes': str(changes)}
    if 'bin_default' in p:
        b = os.environ.get(p['bin_env']) or p['bin_default']
        sub['rs_bin'] = sub['sw_bin'] = b
        if not Path(b).exists():
            return 2, setTmplt(p['bin_missing'], {'bin': b})
    env = dict(os.environ, **p.get('env', {}))
    for k in p.get('env_drop', []):
        env.pop(k, None)
    cmd = [setTmplt(c, sub) for c in p['cmd'] + (p.get('changes_args', []) if changes else [])]
    if os.path.isabs(cmd[0]) and not Path(cmd[0]).exists():     # installed elsewhere on this machine (g22 juliaup,
      cmd[0] = shutil.which(Path(cmd[0]).name) or cmd[0]         # g23 /usr/local/bin): the same program on PATH
    r = subprocess.run(cmd, cwd=p.get('cwd'), capture_output=True, text=True, env=env)
    return r.returncode, (r.stdout + r.stderr).strip()[-3000:]


def main(argv=None, ports=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('netlist'); ap.add_argument('bench')
    ap.add_argument('--ports', default=','.join(PORTS), help='comma-separated: ' + ', '.join(PORTS))
    ap.add_argument('--in', dest='inp', default=None)
    ap.add_argument('--periods', type=int, default=CFG['default_periods'],
                    help=f"periods checked (default {CFG['default_periods']}, lib/tp_sim.yaml; 0 = the whole bench)")
    ap.add_argument('--rerun-python', action='store_true',
                    help='run the Python reference even if no file it reads has changed since it was saved')
    a = ap.parse_args(argv)
    names = ports or [x for x in a.ports.split(',') if x]
    t_all = time.time()
    global _READS
    _READS = set()                                       # record from here: netlist, bench, cell data, code
    f = Flat(a.netlist)
    s = Struct(a.netlist, swift=False)                   # the Python reference: never the Swift port
    per, vecs = read_bench(a.bench, f.top.inputs)
    if a.periods:
        vecs = vecs[:a.periods]
    odir = ROOT / CFG['out_dir'] / f.name.lower()
    inp = Path(a.inp) if a.inp else odir / 'archtime_in.json'
    _READS, reads = None, _READS                         # the request is the ports' input, not Python's
    req = json.loads(inp.read_text())
    if len(req['periods']) != len(vecs) or req['per'] != per or len(req['leaves']) != len(f.leaves):
        print(setTmplt(MSG['stale'], {'inp': inp, 'np': len(req['periods']), 'nv': len(vecs), 'rp': req['per'],
                                      'per': per, 'rl': len(req['leaves']), 'fl': len(f.leaves)}), file=sys.stderr)
        return 2
    saved = odir / f'py_reference_{len(vecs)}.pkl'
    key = _key(a, len(vecs))
    rec, why = (None, MSG['reuse_forced']) if a.rerun_python else _saved_reference(saved, key)
    if rec and 'changes' not in rec:
        rec, why = None, MSG['reuse_no_changes']
    if rec:
        py, ref, apart, py_ch = rec['py'], rec['ref'], rec['apart'], rec['changes']
        print(setTmplt(MSG['reference_reused'], {'cell': f.name, 'n': len(vecs), 'py': f"{rec['t_py']:.2f}",
                                                 'st': f"{rec['t_st']:.2f}", 'when': rec['when'], 'path': saved,
                                                 'nf': len(rec['files']), 'ports': ', '.join(names)}), flush=True)
    else:
        print(setTmplt(MSG['reuse_no'], {'why': why}), flush=True)
        _READS = reads
        t0 = time.time()
        sim = TimedSim(f, per)
        py_ch = {'per': per, 'init': {}, 'events': []}
        acc, late, t_rows, f3, f3_pu, outside, sta_cache, m = python_loop(f, s, sim, vecs, per, py_ch)
        py = {'acc': acc, 'late': late, 't_rows': t_rows, 'outside': outside, 'f3': f3, 'f3_pu': f3_pu}
        t1 = time.time()
        ref = s.run_cycles([v for v, _ in vecs])
        apart = async_rise_periods(f, sim, vecs)      # rule 6, extended 2026-12-10 (as tp_run.py)
        t2 = time.time()
        _READS = None
        files = _manifest(reads, odir)
        saved.write_bytes(pickle.dumps({'key': key, 'files': files, 'py': py, 'ref': ref, 'apart': apart, 'changes': py_ch,
                                        't_py': t1 - t0, 't_st': t2 - t1,
                                        'when': datetime.datetime.now().isoformat(timespec='seconds')}))
        print(setTmplt(MSG['reference'], {'cell': f.name, 'n': len(vecs), 'py': f'{t1 - t0:.2f}', 'st': f'{t2 - t1:.2f}',
                                          'ports': ', '.join(names)}), flush=True)
        print(setTmplt(MSG['reference_saved'], {'path': saved, 'nf': len(files)}), flush=True)
    nbad, rc = 0, 0
    for name in names:
        p, out = PORTS[name], odir / PORTS[name]['out']
        tp = time.time()
        chf = odir / f'{name}_changes.json' if 'changes_args' in p else None
        code, text = run_port(name, inp, out, chf)
        wall = time.time() - tp
        if code != 0:
            print(setTmplt(MSG['port_failed'], {'label': p['label'], 'rc': code}) + '\n' + text, flush=True)
            nbad += 1
            rc = max(rc, 2 if code == 2 else 1)
            continue
        o = json.loads(out.read_text())
        print(setTmplt(MSG['port_time'], {'label': p['label'], 'wall': f'{wall:.2f}', 'sim': f'{o["seconds"]:.3f}',
                                          'ms': f'{o["seconds"] / max(1, len(vecs)) * 1e3:.3f}'}), flush=True)
        bad = tp_swift.compare(py, port_result(o, req, ref, apart))
        if chf:
            pc = json.loads(chf.read_text())
            cbad = tp_swift.compare(changes_view(py_ch), changes_view(pc))
            print(setTmplt(MSG['changes'], {'label': p['label'], 'n': len(pc['events']), 'ni': len(pc['init']),
                                            'bad': len(cbad), 'file': chf}), flush=True)
            bad += [(f'changes{q}', x, y) for q, x, y in cbad]
        else:
            print(setTmplt(MSG['no_changes'], {'label': p['label']}), flush=True)
        if bad:
            print(setTmplt(MSG['differences'], {'label': p['label'], 'n': len(bad),
                                                'first': '; '.join(f'{q} py {x} port {y}' for q, x, y in bad[:8])}))
            nbad += 1
            rc = max(rc, 1)
        else:
            print(p['pass'], flush=True)
    print(setTmplt(MSG['summary'], {'n': len(names), 'bad': nbad, 'total': f'{time.time() - t_all:.2f}'}))
    return rc


if __name__ == '__main__':
    sys.exit(main())
