#!/usr/bin/env python3
"""One yml file for every simulation run, with everything that decides its results and its time.

makeTB.py (iVerilog) and SimLib's run_sim_ui.py (Swift, SPICE) call start() before a run and finish() after it. The file is
<project>/sim_runs/<date>_<time>_<simulator>.yml. Two runs are compared with

    python3 lib/sim_run.py A.yml B.yml        exit status 1 if they are not the same simulation

Document: docs/sim_run.md.
"""
import hashlib
import os
import platform
import re
import resource
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import yaml

FOLDER = 'sim_runs'
# What must be equal for equal results, and what else must be equal for equal times.
FOR_RESULTS = ('bench', 'simulator', 'inputs', 'circuit', 'models', 'settings.power_models', 'settings.analysis', 'settings.options',
               'tools')
FOR_TIME = ('settings', 'computer')


class _Dumper(getattr(yaml, 'CSafeDumper', yaml.SafeDumper)):
    """Without anchors: every value is written out."""
    def ignore_aliases(self, data):
        return True


def sha(data) -> str:
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


def verilog_sha(text: str) -> str:
    """Checksum of Verilog text without comments and spacing, which do not change a simulation."""
    text = re.sub(r'/\*.*?\*/', ' ', text, flags=re.S)
    return sha(' '.join(re.sub(r'//[^\n]*', ' ', text).split()))


def spice_sha(text: str) -> str:
    """Checksum of an NgSpice file without comment lines, spacing and the folders of included files."""
    lines = [' '.join(ln.split()) for ln in text.splitlines() if ln.strip() and not ln.lstrip().startswith('*')]
    return sha('\n'.join(re.sub(r'(?i)^(\.(?:inc|include|lib)\s+)\S*/', r'\1', ln) for ln in lines))


def _number(v):
    """0, '0', '0x0' and "20'h0" are the same value: all give an int; anything else its text."""
    s = str(v).strip()
    m = re.fullmatch(r"(?:\d+)?'[hH]([0-9a-fA-F_]+)", s)
    try:
        return int(m[1], 16) if m else int(s, 0)
    except ValueError:
        return s


def _periods(t) -> float:
    """'41.1*PER' -> 41.1; other times stay as they are written."""
    m = re.fullmatch(r'\s*([\d.]+)\s*\*\s*PER\s*', str(t))
    return float(m[1]) if m else t


def inputs(spec: Path) -> dict:
    """The inputs of a spec yml: every change of every pin, whatever the file's layout. Two spec files with the same
    'checksum' drive the circuit in the same way. A value that a pin already has is not a change."""
    raw = spec.read_bytes()
    y = yaml.load(raw, getattr(yaml, 'CSafeLoader', yaml.SafeLoader)) or {}
    const = y.get('Constants') or {}
    const = dict(const) if isinstance(const, dict) else {str(a): b for a, b in const}
    at = {}                                 # time -> {pin: value}; entries at the same time are one, the last value counts
    for entry in y.get('TimeSpcs') or []:
        at.setdefault(_periods(entry['tm']), {}).update({pin: _number(v) for pin, v in entry.get('vls') or []})
    now, changes = {}, []
    for t, pins in at.items():
        for pin, value in sorted(pins.items()):
            if pin not in now or now[pin] != value:
                now[pin] = value
                changes.append([t, pin, hex(value) if isinstance(value, int) else value])
    clock = [{k: v for k, v in c.items() if not (k == 'initVal' and _number(v) == 0)} for c in y.get('Clock') or []]
    # Everything else that makes the bench; not the viewer's entries.
    other = {k: v for k, v in y.items() if k not in ('module', 'generated', 'Constants', 'Clock', 'FinishTime', 'TimeSpcs',
             'ResetRelease', 'Signals', 'SaveNds', 'Classifications', 'AnalogBuses', 'WaveWindow')}
    what = {'constants': const, 'clock': clock, 'finish': y.get('FinishTime'), 'other': other,
            'n_changes': len(changes), 'changes': changes}
    return {'checksum': sha(yaml.dump(what, Dumper=_Dumper)),
            'file': {'path': str(spec.resolve()), 'sha256': sha(raw),
                     'saved': datetime.fromtimestamp(spec.stat().st_mtime).isoformat(' ', 'seconds')}, **what}


def file_entry(path, kind: str = '') -> dict:
    """kind: 'verilog' or 'spice' leaves out comments and spacing; '' is the whole file."""
    p = Path(path)
    data = p.read_bytes()
    return {'file': p.name, 'path': str(p.resolve()),
            'checksum': {'verilog': verilog_sha, 'spice': spice_sha}.get(kind, sha)(data.decode(errors='replace') if kind else data)}


def spice_parts(deck: str, cwd, encrypted: dict = {}) -> dict:
    """inputs, circuit, models and settings of an NgSpice deck. encrypted: {name: text} of model cards that are given to
    ngspice through a pipe; only their checksums are kept."""
    lines, control, commands = [], False, []
    for ln in re.sub(r'\n\+', ' ', deck).splitlines():
        ln = ' '.join(ln.split())
        low = ln.lower()
        if not ln or ln.startswith('*'):
            continue
        if low.startswith('.control') or low.startswith('.endc'):
            control = low.startswith('.control')
        else:
            (commands if control else lines).append(ln)
    path = lambda name: (Path(cwd) / os.path.expanduser(name.strip('\'"'))).resolve()
    files = [path(ln.split()[1]) for ln in lines if re.match(r'\.(inc|include|lib)\b', ln, re.I)]
    osdi = [path(ln.split()[1]) for ln in commands if ln.lower().startswith('pre_osdi')]
    is_source = lambda ln: ln[0] in 'vViI'
    kind = lambda ln: ln.split()[0].lower()
    rest = [ln for ln in lines if not is_source(ln) and kind(ln) not in
            ('.inc', '.include', '.lib', '.param', '.csparam', '.option', '.options', '.temp', '.tran', '.save', '.end')]
    of = lambda *kinds: [ln for ln in lines if not is_source(ln) and kind(ln) in kinds]
    what = {'sources': [ln for ln in lines if is_source(ln)], 'parameters': of('.param', '.csparam')}
    return {
        'inputs': {'checksum': sha(yaml.dump(what, Dumper=_Dumper)), **what},
        'circuit': [file_entry(f, 'spice') for f in files if f.is_file() and f.parent == Path(cwd).resolve()]
                   + [{'file': 'rest of the deck', 'checksum': sha('\n'.join(rest)), 'lines': rest}],
        'models': [file_entry(f, 'spice' if f in files else '') for f in files + osdi if f.is_file() and f.parent != Path(cwd).resolve()]
                  + [{'file': n, 'checksum': sha(t)} for n, t in sorted(encrypted.items())],
        'settings': {'analysis': [ln for ln in commands if kind(ln) not in ('write', 'save', 'pre_osdi')] + of('.tran'),
                     'options': of('.option', '.options', '.temp'),
                     'saved_signals': sorted(w for ln in commands + of('.save') if kind(ln) in ('save', '.save')
                                             for w in ln.split()[1:])}}


def program(cmd: list, name: str = '') -> dict:
    """A program and the first line it prints about its version."""
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        line = next((ln.strip() for ln in (r.stdout + r.stderr).splitlines() if ln.strip(' *')), '')
    except (OSError, subprocess.TimeoutExpired) as e:
        line = f'{type(e).__name__}: {e}'
    return {'program': name or cmd[0], 'version': line}


def computer() -> dict:
    cpu = next((ln.split(':', 1)[1].strip() for ln in Path('/proc/cpuinfo').read_text().splitlines() if ln.startswith('model name')), '')
    return {'name': platform.node(), 'cpu': cpu}


def _write(path: Path, rec: dict) -> None:
    tmp = path.with_suffix('.tmp')
    tmp.write_text(yaml.dump(rec, Dumper=_Dumper, sort_keys=False, width=160, allow_unicode=True))
    os.replace(tmp, path)


def _cpu() -> float:
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime + r.ru_stime


def start(folder, bench: str, simulator: str, **parts) -> dict:
    """Write the run's file before the simulator starts; returns what finish() needs. parts: inputs, circuit, models,
    settings, tools (dictionaries or lists)."""
    folder = Path(folder) / FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    now = datetime.now()
    path = folder / f'{now:%Y-%m-%d_%H%M%S}_{simulator}.yml'
    n = 1
    while path.exists():                     # two runs in the same second
        n += 1
        path = folder / f'{now:%Y-%m-%d_%H%M%S}_{simulator}_{n}.yml'
    rec = {'bench': bench, 'simulator': simulator, 'started': now.isoformat(' ', 'seconds'), 'status': 'running',
           'result': {}, **parts, 'computer': {**computer(), 'load_at_start': round(os.getloadavg()[0], 1)}}
    _write(path, rec)
    print(f'[sim_run] {path}', flush=True)
    if 'n_changes' in parts.get('inputs', {}):
        i = parts['inputs']
        print(f"[sim_run] inputs: {i['file']['path']} ({i['n_changes']} input changes, finish {i['finish']}, "
              f"PER {i['constants'].get('PER')})", flush=True)
    return {'path': path, 'rec': rec, 't': time.perf_counter(), 'cpu': _cpu(), 'since': time.time() - 1}


def finish(run: dict, ok: bool, outputs=(), **parts) -> Path:
    """Complete the run's file: status, times, checksums of the output files written by this run, and further parts."""
    rec = run['rec']
    rec['status'] = 'done' if ok else 'failed'
    rec['result'] = {'wall_s': round(time.perf_counter() - run['t'], 2), 'cpu_s': round(_cpu() - run['cpu'], 2),
                     'outputs': [file_entry(p) for p in sorted(map(Path, outputs))
                                 if p.is_file() and p.stat().st_mtime >= run['since']]}
    rec.update(parts)
    _write(run['path'], rec)
    return run['path']


# ── Comparing two runs ───────────────────────────────────────────────────────────

def _part(rec: dict, name: str):
    """The part of a record that is compared: without paths, dates and other things that say only where a file is."""
    for key in name.split('.'):
        rec = (rec or {}).get(key)
    if name == 'inputs':
        return {k: v for k, v in (rec or {}).items() if k not in ('file', 'checksum')}
    if name in ('models', 'circuit'):
        return {e['file']: e['checksum'] for e in rec or [] if e.get('used', True)}
    if name == 'computer':
        return {k: v for k, v in (rec or {}).items() if k != 'load_at_start'}
    return rec


def _differences(a, b, where: str) -> list[str]:
    if a == b:
        return []
    if isinstance(a, dict) and isinstance(b, dict):
        return [d for k in dict.fromkeys([*a, *b]) for d in _differences(a.get(k), b.get(k), f'{where}.{k}')]
    if isinstance(a, list) and isinstance(b, list):
        k = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        show = lambda v: v[k] if k < len(v) else 'nothing'
        return [f'{where}: {len(a)} against {len(b)} entries; first difference at entry {k + 1}: {show(a)} against {show(b)}']
    return [f'{where}: {a} against {b}']


def compare(a: dict, b: dict) -> tuple[list[str], list[str], list[str]]:
    """(differences that can change the results, differences that can only change the time, output files that differ)."""
    results = [d for n in FOR_RESULTS for d in _differences(_part(a, n), _part(b, n), n)]
    times = [d for n in FOR_TIME for d in _differences(_part(a, n), _part(b, n), n) if d not in results]      # settings.* already named are left out
    out = [{e['file']: e['checksum'] for e in (r.get('result') or {}).get('outputs') or []} for r in (a, b)]
    return results, times, [f for f in sorted({*out[0], *out[1]}) if out[0].get(f) != out[1].get(f)]


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    a, b = (yaml.load(Path(p).read_text(), getattr(yaml, 'CSafeLoader', yaml.SafeLoader)) for p in sys.argv[1:])
    for name, p, r in (('A', sys.argv[1], a), ('B', sys.argv[2], b)):
        print(f"{name}: {Path(p).resolve()}\n   {r['bench']}, {r['simulator']}, {r['status']}, "
              f"{(r.get('result') or {}).get('wall_s')} s, inputs {((r.get('inputs') or {}).get('file') or {}).get('path')}")
    results, times, outputs = compare(a, b)
    if a['status'] != 'done' or b['status'] != 'done':
        results.insert(0, f"status: {a['status']} against {b['status']}")
    for title, lines in (('NOT the same simulation: these can change the results', results),
                         ('These can change only the time', times), ('Output files that differ', outputs)):
        if lines:
            print(title + ':\n' + '\n'.join('  ' + ln for ln in lines))
    if not results and not times:
        print('The same simulation with the same settings: results and times can be compared.')
    elif not results:
        print('The same simulation: the results can be compared, the times cannot.')
    return 1 if results or times else 0


if __name__ == '__main__':
    sys.exit(main())
