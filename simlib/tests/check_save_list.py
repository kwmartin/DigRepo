"""Check lib/save_list.py against ngspice's own `save all` on a real bench.

    systemd-run --user --scope -q -p MemoryMax=8G \
        vy tests/check_save_list.py ../TST_OSC_GF [--tstop 200p] [--netlist TST_OSC_GF_probed.spice]

Runs the bench's <name>_tb.sp twice for a short time (temporary files only; the bench's
own files are not touched): once with `save all`, once with the explicit list from
lib/save_list.replace_save_all. Passes when the second run has exactly the first run's
vectors minus the device-internal '#' ones, with identical values ('@' device currents
from `.options savecurrents` are reported; ngspice writes them with either save statement). Prints the ngspice
peak RAM of both runs.

Use it whenever the explicit save list is suspected of missing a signal
(designer, 2026-11-08: validated on TST_OSC_GF only; on any problem stop and re-examine).
Plan: ~/.claude/plans/vectorized-marinating-snail.md (part 4).
"""
from __future__ import annotations

import argparse
import re
import resource
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'lib'))

from lib.save_list import replace_save_all  # noqa: E402
from raw_load import open_raw  # noqa: E402

_TRAN_RE = re.compile(r'^(\s*tran\s+\S+\s+)(\S+)', re.IGNORECASE | re.MULTILINE)
_WRITE_RE = re.compile(r'^\s*write\s+\S+', re.IGNORECASE | re.MULTILINE)


def _run(tb_text: str, bench: Path, tmp: Path, tag: str) -> tuple[Path, float]:
    raw = tmp / f'{tag}.raw'
    tb = tmp / f'{tag}.sp'
    tb.write_text(_WRITE_RE.sub(f'write {raw}', tb_text))
    before = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    subprocess.run(['ngspice', '-b', str(tb)], cwd=bench, capture_output=True, text=True,
                   timeout=600, check=True)
    peak = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    return raw, max(peak, before) / 1024


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('bench', type=Path)
    ap.add_argument('--tstop', default='200p')
    ap.add_argument('--netlist', help='include this netlist instead of <name>.spice')
    ap.add_argument('--savecurrents', action='store_true',
                    help='add .options savecurrents (as run_sim_ui does with supply probes)')
    a = ap.parse_args()
    bench = a.bench.resolve()
    tb_path = next(bench.glob('*_tb.sp'))
    text = tb_path.read_text()
    if not re.search(r'^\s*save\s+all\s*$', text, re.IGNORECASE | re.MULTILINE):
        print(f'{tb_path.name} has no `save all`: nothing to check')
        return 0
    text = _TRAN_RE.sub(lambda m: m.group(1) + a.tstop, text, count=1)
    if a.netlist:
        text = re.sub(r'(?im)^(\s*\.inc(?:lude)?\s+)' + re.escape(bench.name) + r'\.spice\b',
                      r'\g<1>' + a.netlist, text)
    if a.savecurrents:
        text = re.sub(r'(?im)^(\s*\.control\b)', '.options savecurrents\n\\1', text, count=1)
    explicit, msg = replace_save_all(text, bench)
    print(msg)
    if explicit == text:
        print('FAIL: no explicit list was built')
        return 1
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        raw_all, _ = _run(text, bench, tmp, 'save_all')
        raw_exp, _ = _run(explicit, bench, tmp, 'explicit')
        ra, rb = open_raw(raw_all), open_raw(raw_exp)
        # '@' device currents (from .options savecurrents) are written by ngspice with either
        # save statement; they are reported, not required
        dev_a = [n for n in ra.get_trace_names() if '@' in n]
        dev_b = [n for n in rb.get_trace_names() if '@' in n]
        internal = [n for n in ra.get_trace_names() if '#' in n]
        want = [n for n in ra.get_trace_names() if '#' not in n and '@' not in n]
        got = [n for n in rb.get_trace_names() if '@' not in n]
        missing = sorted(set(want) - set(got))
        extra = sorted(set(got) - set(want))
        ta, tb = ra.get_trace('time').get_wave(0), rb.get_trace('time').get_wave(0)
        same_t = len(ta) == len(tb) and np.array_equal(ta, tb)
        diff = 0.0
        if same_t:
            for n in set(want) & set(got):
                diff = max(diff, float(np.max(np.abs(np.asarray(ra.get_trace(n).get_wave(0))
                                                     - np.asarray(rb.get_trace(n).get_wave(0))))))
        print(f'save all: {len(ra.get_trace_names())} vectors '
              f'({len(internal)} internal), {raw_all.stat().st_size / 1e6:.1f} MB')
        print(f'explicit: {len(got)} vectors, {raw_exp.stat().st_size / 1e6:.1f} MB')
        if dev_a or dev_b:
            print(f'device currents (savecurrents): save all {dev_a}, explicit {dev_b}')
        print(f'missing: {missing}\nextra: {extra}\nsame time points: {same_t}  max |diff|: {diff}')
        ok = not missing and not extra and same_t and diff == 0.0
        print('PASS' if ok else 'FAIL')
        return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
