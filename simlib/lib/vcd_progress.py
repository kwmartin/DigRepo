"""How far an iVerilog run has got, from the end of the waveform file (VCD) it is writing, and the time it still needs.

    p = VcdProgress([kept_vcd, vcd], finish_ps)
    ps = p.update()            # simulated time reached in ps, None until the file says so
    s = p.left_s()             # seconds still needed at the recent speed, None until known

A VCD line "#533500000" is a simulated time, in units of the file's $timescale. A counted run (Count Power) writes
<tb>_tb.keep.vcd, and its <tb>_tb.vcd is a pipe, which must not be read here: only regular files are.
"""
from __future__ import annotations

import re
import time
from pathlib import Path

_UNIT_PS = {'s': 1e12, 'ms': 1e9, 'us': 1e6, 'ns': 1e3, 'ps': 1.0, 'fs': 1e-3}
_TAIL = 1 << 16
RECENT = 0.5            # the speed is taken over the last half of the run so far: a filter is quiet at first


class VcdProgress:
    def __init__(self, paths, finish_ps: float, now=time.monotonic, started: float | None = None):
        self.paths, self.finish_ps, self.now = [Path(p) for p in paths], float(finish_ps), now
        self.t0 = now()
        self.started = time.time() if started is None else started     # files older than this are another run's
        self.scale: dict[Path, float] = {}
        self.samples = [(self.t0, 0.0)]         # (clock, simulated ps), one per advance

    def _read(self, path: Path) -> float | None:
        if not path.is_file() or path.stat().st_mtime < self.started - 1:
            return None
        with open(path, 'rb') as f:
            if path not in self.scale:
                m = re.search(rb'\$timescale\s+(\d+)\s*([munpf]?s)\s+\$end', f.read(4096))
                if not m:
                    return None
                self.scale[path] = int(m[1]) * _UNIT_PS[m[2].decode()]
            size = f.seek(0, 2)
            f.seek(max(0, size - _TAIL))
            times = re.findall(rb'\n#(\d+)(?=\n)', f.read())       # whole lines only
        return int(times[-1]) * self.scale[path] if times else None

    def update(self) -> float | None:
        for p in self.paths:
            try:
                ps = self._read(p)
            except OSError:
                ps = None
            if ps is not None:
                if ps > self.samples[-1][1]:
                    self.samples.append((self.now(), min(ps, self.finish_ps)))
                return self.samples[-1][1]
        return None

    def left_s(self) -> float | None:
        if len(self.samples) < 3 or self.finish_ps <= 0:       # one advance says nothing about the speed
            return None
        t1, ps1 = self.samples[-1]
        since = self.t0 + (t1 - self.t0) * (1 - RECENT)
        i = max((k for k, (t, _) in enumerate(self.samples[:-1]) if t <= since), default=0)
        t, ps = self.samples[max(i, 1)] if len(self.samples) - 1 > max(i, 1) else self.samples[i]
        if t1 <= t or ps1 <= ps:
            return None
        return max(0.0, (self.finish_ps - ps1) * (t1 - t) / (ps1 - ps) - (self.now() - t1))
