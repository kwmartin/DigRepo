"""Estimate how long an ngspice transient run will take, and how big its .raw
file will be, before running it.

Measured on this machine (2026-10-16), wall time of a BSIM-IMG transient run
is close to

    wall ≈ k × transistors × time points,    k ≈ 4.5–5.1 µs

(TST_CLA2/4/8 and TST_CNTRM8: 150–1,382 transistors, ~131,000 points each),
and the binary .raw file is exactly  points × saved vectors × 8 bytes.

    transistors  -- MOS device lines (N…/M…) in the flattened netlist: the
                    testbench text plus the .inc netlists it includes.
    time points  -- ngspice never steps further than tstep (nor tmax, nor
                    tstop/50), so points ≈ tstop / that step, plus ~2 % for
                    the extra points it puts at source breakpoints.
    vectors      -- saved node voltages and currents; with `save all` and
                    `.options savecurrents` about 3.3–4.1 per transistor.

k and vectors-per-transistor are recalibrated from every finished run
(record_run), kept in ~/.xschem/sim_time_calibration.yml, so the estimate
follows this machine and these device models.
"""

from __future__ import annotations

import math
import re
from datetime import datetime
from pathlib import Path
from lib.folders import local
from statistics import median

from lib.glbls import rd_yml, wrt_yml

CALIBRATION_FILE = local('~/.xschem/sim_time_calibration.yml')
DEFAULT_K = 4.8e-6            # s per transistor per time point (fit to the runs above)
DEFAULT_VECS_PER_DEV = 3.6    # saved vectors per transistor (save all + savecurrents)
BREAKPOINT_FACTOR = 1.02      # extra points at source edges (1-2.5 % measured)
_KEEP_RUNS = 30

_SUFFIX = {'t': 1e12, 'g': 1e9, 'meg': 1e6, 'k': 1e3, 'm': 1e-3, 'mil': 25.4e-6,
           'u': 1e-6, 'n': 1e-9, 'p': 1e-12, 'f': 1e-15, 'a': 1e-18}
_NUM_RE = re.compile(r'(?<![A-Za-z_\d.])(\d+\.?\d*(?:[eE][+-]?\d+)?|\.\d+(?:[eE][+-]?\d+)?)'
                     r'(meg|mil|[tgkmunpfa])?[a-zA-Z]*', re.IGNORECASE)


# ── SPICE text helpers ───────────────────────────────────────────────────────

def _join_continuations(text: str) -> list[str]:
    lines: list[str] = []
    for raw in text.splitlines():
        if raw.startswith('+') and lines:
            lines[-1] += ' ' + raw[1:]
        else:
            lines.append(raw)
    return lines


def _num_to_py(expr: str) -> str:
    """'1.0/FCLK*130p' -> '1.0/FCLK*130e-12' (SPICE suffixes to Python floats)."""
    def sub(m):
        mult = _SUFFIX.get((m.group(2) or '').lower(), 1.0)
        return repr(float(m.group(1)) * mult)
    return _NUM_RE.sub(sub, expr)


def eval_expr(expr: str, params: dict[str, str], _depth: int = 0) -> float:
    """Evaluate a SPICE parameter expression ('130*PER', "'1.0/FCLK'", '0.1p')
    against params ({NAME: expression}, case-insensitive). Raises ValueError."""
    if _depth > 20:
        raise ValueError(f'parameter recursion too deep at {expr!r}')
    s = str(expr).strip().strip('\'"{}')
    names = {k.upper(): v for k, v in params.items()}

    def lookup(m):
        name = m.group(0)
        if name.upper() in names:
            return repr(eval_expr(names[name.upper()], params, _depth + 1))
        if name in ('sqrt', 'exp', 'log', 'pow', 'abs', 'min', 'max'):
            return name
        raise ValueError(f'unknown parameter {name!r}')

    py = _num_to_py(s)
    py = re.sub(r'(?<![\d.eE+-])\b[A-Za-z_]\w*\b', lookup, py)
    try:
        return float(eval(py, {'__builtins__': {}},
                          {'sqrt': math.sqrt, 'exp': math.exp, 'log': math.log,
                           'pow': pow, 'abs': abs, 'min': min, 'max': max}))
    except Exception as exc:
        raise ValueError(f'cannot evaluate {expr!r}: {exc}') from None


def tb_params(tb_text: str) -> dict[str, str]:
    """{NAME: expression} from every .param / .csparam card in the testbench.
    .param wins: a .csparam only copies a value into the control section
    (`.csparam per='PER'`), and SPICE names are case-insensitive, so letting
    it override PER would make PER refer to itself."""
    params: dict[str, str] = {}
    csparams: dict[str, str] = {}
    for ln in _join_continuations(tb_text):
        s = ln.strip()
        low = s.lower()
        tgt = params if low.startswith('.param') else csparams if low.startswith('.csparam') else None
        if tgt is None:
            continue
        body = s.split(None, 1)[1] if ' ' in s else ''
        for m in re.finditer(r"([A-Za-z_]\w*)\s*=\s*('[^']*'|\{[^}]*\}|\S+)", body):
            tgt[m.group(1)] = m.group(2)
    known = {k.upper() for k in params}
    return {**params, **{k: v for k, v in csparams.items() if k.upper() not in known}}


def tran_settings(tb_text: str) -> dict | None:
    """{'tstep', 'tstop', 'tstart', 'tmax'} in seconds from the testbench's
    tran command (`tran 0.1p $&__tstop__` in .control, or a .tran card),
    or None if it has none or it can't be evaluated."""
    m = None
    for ln in _join_continuations(tb_text):
        mm = re.match(r'\s*\.?tran\s+(.+)', ln, re.IGNORECASE)
        if mm:
            m = mm
    if m is None:
        return None
    args = [a for a in m.group(1).split() if a.lower() != 'uic']
    params = tb_params(tb_text)
    vals = []
    for a in args[:4]:
        a = a.lstrip('$&')
        vals.append(eval_expr(a, params))
    if len(vals) < 2:
        return None
    return {'tstep': vals[0], 'tstop': vals[1],
            'tstart': vals[2] if len(vals) > 2 else 0.0,
            'tmax': vals[3] if len(vals) > 3 else None}


def count_transistors(tb_text: str, base_dir: Path) -> int:
    """MOS devices (N…/M… lines) in the flattened circuit: the testbench plus
    every .inc/.include netlist it pulls in (model .mdl files skipped)."""
    texts = [tb_text]
    for m in re.finditer(r'^\s*\.inc(?:lude)?\s+(\S+)', tb_text, re.IGNORECASE | re.MULTILINE):
        p = Path(m.group(1).strip('\'"')).expanduser()
        if not p.is_absolute():
            p = base_dir / p
        if p.suffix.lower() == '.mdl' or not p.is_file():
            continue
        try:
            texts.append(p.read_text(errors='replace'))
        except OSError:
            continue

    subs: dict[str, list] = {'__TOP__': []}
    cur = None
    for text in texts:
        for ln in _join_continuations(text):
            t = ln.split()
            if not t or t[0].startswith('*'):
                continue
            key = t[0].lower()
            if key == '.subckt' and len(t) > 1:
                cur = t[1].upper()
                subs[cur] = []
                continue
            if key == '.ends':
                cur = None
                continue
            if key == '.control':
                cur = '__CONTROL__'
                continue
            if key == '.endc':
                cur = None
                continue
            if cur == '__CONTROL__':
                continue
            tgt = subs[cur] if cur is not None else subs['__TOP__']
            c = t[0][0].upper()
            if c in 'NM':
                tgt.append(None)
            elif c == 'X':
                model = next((w for w in reversed(t[1:]) if '=' not in w), None)
                if model:
                    tgt.append(model.upper())

    memo: dict[str, int] = {}

    def n(name: str, stack=()) -> int:
        if name in memo:
            return memo[name]
        if name in stack:
            return 0
        total = sum(1 if e is None else (n(e, stack + (name,)) if e in subs else 0)
                    for e in subs.get(name, []))
        memo[name] = total
        return total

    return n('__TOP__')


def raw_header(raw_path: Path) -> dict:
    """{'vectors', 'points'} from an ngspice .raw header (first 4 kB)."""
    try:
        with open(raw_path, 'rb') as fh:
            head = fh.read(4096).decode('latin-1')
    except OSError:
        return {}
    out = {}
    for key, name in (('No. Variables', 'vectors'), ('No. Points', 'points')):
        m = re.search(re.escape(key) + r':\s*(\d+)', head)
        if m:
            out[name] = int(m.group(1))
    return out


# ── calibration ──────────────────────────────────────────────────────────────

def _runs() -> list[dict]:
    try:
        data = rd_yml(str(CALIBRATION_FILE)) if CALIBRATION_FILE.exists() else None
    except Exception:
        data = None
    runs = (data or {}).get('runs') if isinstance(data, dict) else None
    return runs if isinstance(runs, list) else []


def calibration() -> dict:
    """{'k', 'vecs_per_dev', 'runs'}: medians of the recorded runs, or the
    built-in defaults when there are none."""
    runs = [r for r in _runs() if r.get('transistors') and r.get('points') and r.get('wall_s')]
    ks = [r['wall_s'] / (r['transistors'] * r['points']) for r in runs]
    vs = [r['vectors'] / r['transistors'] for r in runs if r.get('vectors')]
    return {'k': median(ks) if ks else DEFAULT_K,
            'vecs_per_dev': median(vs) if vs else DEFAULT_VECS_PER_DEV,
            'runs': len(runs)}


def record_run(module: str, transistors: int, points: int, vectors: int | None,
               wall_s: float, cpu_s: float | None, tstep: float | None) -> None:
    """Add a finished run to the calibration file (newest _KEEP_RUNS kept)."""
    runs = _runs()
    runs.append({'when': datetime.now().strftime('%Y-%m-%d %H:%M'), 'module': module,
                 'transistors': int(transistors), 'points': int(points),
                 'vectors': None if vectors is None else int(vectors),
                 'tstep': tstep, 'wall_s': round(float(wall_s), 2),
                 'cpu_s': None if cpu_s is None else round(float(cpu_s), 2)})
    CALIBRATION_FILE.parent.mkdir(parents=True, exist_ok=True)
    wrt_yml(str(CALIBRATION_FILE), {'runs': runs[-_KEEP_RUNS:]})


# ── the estimate ─────────────────────────────────────────────────────────────

def points_for(tran: dict, tstep: float | None = None) -> int:
    """Time points ngspice will save for these tran settings (optionally with
    a different tstep)."""
    step = tstep if tstep is not None else tran['tstep']
    span = tran['tstop'] - tran['tstart']
    limits = [step, span / 50.0] + ([tran['tmax']] if tran.get('tmax') else [])
    return int(math.ceil(span / min(limits) * BREAKPOINT_FACTOR))


def estimate(tb_text: str, base_dir: Path) -> dict | None:
    """Estimate for a transient testbench, or None (not a tran run, or its
    settings can't be evaluated):
      {'transistors', 'points', 'vectors', 'wall_s', 'raw_bytes', 'tran',
       'k', 'calibrated_runs'}"""
    try:
        tran = tran_settings(tb_text)
    except ValueError:
        return None
    if tran is None or tran['tstep'] <= 0 or tran['tstop'] <= tran['tstart']:
        return None
    devs = count_transistors(tb_text, base_dir)
    cal = calibration()
    pts = points_for(tran)
    vecs = max(1, int(round(devs * cal['vecs_per_dev'])))
    return {'transistors': devs, 'points': pts, 'vectors': vecs,
            'wall_s': cal['k'] * devs * pts, 'raw_bytes': pts * vecs * 8,
            'tran': tran, 'k': cal['k'], 'calibrated_runs': cal['runs']}


def with_tstep(est: dict, tstep: float) -> dict:
    """The same estimate for a different tstep."""
    pts = points_for(est['tran'], tstep)
    return {**est, 'points': pts, 'wall_s': est['k'] * est['transistors'] * pts,
            'raw_bytes': pts * est['vectors'] * 8}


def suggest_tstep(est: dict, max_wall_s: float, max_raw_bytes: float) -> float | None:
    """Smallest 1-2-5 series tstep (above the current one) that brings the
    estimate under both limits, or None if no tstep up to tstop/50 does."""
    cur = est['tran']['tstep']
    cap = (est['tran']['tstop'] - est['tran']['tstart']) / 50.0
    exp = math.floor(math.log10(cur))
    while True:
        for mant in (1, 2, 5):
            step = mant * 10 ** exp
            if step <= cur * 1.0001:
                continue
            if step > cap:
                return None
            e = with_tstep(est, step)
            if e['wall_s'] <= max_wall_s and e['raw_bytes'] <= max_raw_bytes:
                return step
        exp += 1


def fmt_seconds(s: float) -> str:
    s = float(s)
    if s < 60:
        return f'{s:.0f} s'
    m, sec = divmod(int(round(s)), 60)
    h, m = divmod(m, 60)
    return f'{h}:{m:02d}:{sec:02d}' if h else f'{m}:{sec:02d}'


def fmt_bytes(b: float) -> str:
    return f'{b / 1e9:.1f} GB' if b >= 1e9 else f'{b / 1e6:.0f} MB'


def fmt_time(t: float) -> str:
    """SPICE-style time: 1e-13 -> '0.1p', 5e-13 -> '0.5p', 2e-9 -> '2n'."""
    if 1e-15 <= abs(t) < 1e-12:                   # time steps: 0.1p, not 100f
        return f'{t / 1e-12:.3g}p'
    for suf, mult in (('', 1.0), ('m', 1e-3), ('u', 1e-6), ('n', 1e-9), ('p', 1e-12), ('f', 1e-15)):
        if abs(t) >= mult * 0.999:
            return f'{t / mult:.3g}{suf}'
    return f'{t:.3g}'
