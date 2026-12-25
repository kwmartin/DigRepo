"""The memory limit of simulations (docs/mem_cap.md; settings: lib/memory_cap.yaml).

A program that SimLib starts runs in a systemd scope of its own (a group of processes whose memory the kernel counts
together). When the group needs more than the limit, the kernel stops all of it, and only it. The main window cannot be
stopped like that without losing its explanation, so its own limit makes the allocation fail instead: MemoryError.

    c = mem_cap.wrap(cmd, bench, 'The iVerilog simulation')
    p = subprocess.Popen(c.cmd); p.wait()
    if c.tripped(p.returncode): show(mem_cap.message(bench, c.what))
    mem_cap.limit_self(bench)          # the calling process itself

Command line (from SimLib):
    vy lib/mem_cap.py status [BENCH]           the limit, the waived benches, and whether the kernel limit can be used
    vy lib/mem_cap.py run BENCH COMMAND ...    run any command under BENCH's limit
    vy lib/mem_cap.py example [--debug]        the example of docs/mem_cap.md: a program needing 1 GB, limit 0.3 GB
"""
from __future__ import annotations

import itertools
import os
import resource
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path
from string import Template

import yaml

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

CFG_PATH = Path(__file__).resolve().parent / 'memory_cap.yaml'
DEFAULT_GB = 20.0              # used when memory_cap.yaml is missing or has a mistake in it
GB = 1024 ** 3
_count = itertools.count(1)
_kernel_ok: bool | None = None


class CapExceeded(RuntimeError):
    """A program was stopped at the memory limit; str() is the full explanation."""
    def __init__(self, bench: str, what: str):
        super().__init__(message(bench, what))
        self.bench, self.what = bench, what


def settings() -> tuple[float, list[str]]:
    """(limit in GB, waived benches) from memory_cap.yaml, read at every call. A mistake in the file never removes
    the limit: DEFAULT_GB applies, nothing is waived, and the mistake is printed."""
    try:
        y = yaml.safe_load(CFG_PATH.read_text()) or {}
        cap, waived = float(y.get('cap_gb', DEFAULT_GB)), y.get('waived') or []
        if not 0 < cap < float('inf') or not isinstance(waived, list):
            raise ValueError('cap_gb must be a number above 0, and waived a list ("  - TST_NAME" per line)')
        return cap, [str(b).strip() for b in waived]
    except Exception as exc:  # noqa: BLE001 -- any mistake in a hand-edited file
        print(f'[mem_cap] {CFG_PATH}: {exc}; using {DEFAULT_GB:g} GB, nothing waived', file=sys.stderr)
        return DEFAULT_GB, []


def cap_bytes(bench: str | None) -> int | None:
    """The limit of BENCH in bytes, or None when it is waived."""
    cap, waived = settings()
    return None if bench in waived else int(cap * GB)


def kernel_cap_ok() -> bool:
    """Whether systemd can make a limited scope here (tried once per process; not so without a login session)."""
    global _kernel_ok
    if _kernel_ok is None:
        try:
            r = subprocess.run(['systemd-run', '--user', '--scope', '--quiet', '-p', 'MemoryMax=100M', '--', 'true'],
                               capture_output=True, timeout=10)
            _kernel_ok = r.returncode == 0
        except (OSError, subprocess.TimeoutExpired):
            _kernel_ok = False
    return _kernel_ok


class Capped:
    """A command with its limit. cmd: what to start; unit: its systemd scope ('' = no kernel limit)."""
    def __init__(self, cmd: list[str], bench: str, what: str, unit: str = ''):
        self.cmd, self.bench, self.what, self.unit = cmd, bench, what, unit

    def tripped(self, returncode: int | None = None) -> bool:
        """After the command ended: was it stopped at the limit? systemd notes the reason (Result=oom-kill) at about
        the moment the program dies, so it is asked for up to 0.5 s."""
        if not self.unit or returncode in (0, -signal.SIGTERM):      # ended normally, or closed by the window
            return False
        for _ in range(10):
            r = subprocess.run(['systemctl', '--user', 'show', self.unit, '-p', 'Result', '--value'],
                               capture_output=True, text=True)
            if r.stdout.strip() == 'oom-kill':
                subprocess.run(['systemctl', '--user', 'reset-failed', self.unit], capture_output=True)
                self.unit = ''
                return True
            time.sleep(0.05)
        return False


def wrap(cmd: list, bench: str | None, what: str) -> Capped:
    """CMD under the limit of BENCH. The process id, output and exit status stay the command's own. Waived: only the
    limit inherited from the main window is lifted. A command that does not exist is returned as it is, so that
    starting it raises FileNotFoundError as before."""
    cmd, bench = [str(c) for c in cmd], bench or ''
    if shutil.which(cmd[0]) is None:
        return Capped(cmd, bench, what)
    cap = cap_bytes(bench)
    lift = ['prlimit', '--data=unlimited:unlimited', '--']      # undo limit_self() of the parent
    if cap is None:
        return Capped(lift + cmd, bench, what)
    if not kernel_cap_ok():                                     # each process limited on its own instead
        print('[mem_cap] no systemd user session: limiting each process instead of the whole group', file=sys.stderr)
        return Capped(['prlimit', f'--data={cap}:unlimited', '--'] + cmd, bench, what)
    unit = f'simlib-cap-{os.getpid()}-{next(_count)}.scope'
    scope = ['systemd-run', '--user', '--scope', '--quiet', f'--unit={unit}', '-p', f'MemoryMax={cap}',
             '-p', 'MemorySwapMax=0', '-p', 'OOMPolicy=kill',
             '-p', 'KillSignal=SIGKILL', '--']      # else systemd may send SIGTERM first, which tripped() takes for a closed run
    return Capped(scope + lift + cmd, bench, what, unit)


def limit_self(bench: str | None) -> int | None:
    """Limit the calling process's own data: more raises MemoryError. Returns the limit, None when waived."""
    cap = cap_bytes(bench)
    hard = resource.getrlimit(resource.RLIMIT_DATA)[1]
    soft = hard if cap is None else cap if hard == resource.RLIM_INFINITY else min(cap, hard)
    resource.setrlimit(resource.RLIMIT_DATA, (soft, hard))
    return cap


def values(bench: str | None, what: str) -> dict:
    """What the message `memory_cap` of docs/status_line.yml is filled with."""
    ram = os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES') / GB
    return {'what': what, 'bench': bench or 'this bench', 'cap': f'{settings()[0]:g}', 'ram': f'{ram:.0f}',
            'file': CFG_PATH}


def message(bench: str | None, what: str) -> str:
    """The explanation shown when the limit is reached, with how to waive it."""
    from lib.status_line import load_messages
    return setTmplt(load_messages()['memory_cap']['text'], values(bench, what))


def example(debug: bool = False) -> int:
    """A program that asks for 1 GB in 100 steps, under a limit of 0.3 GB: stopped, and the reason found."""
    global cap_bytes
    real, limit = cap_bytes, int(0.3 * GB)
    cap_bytes = lambda bench: limit
    if debug:
        breakpoint()                   # n (next line), s (into a function), p NAME (print), c (continue), q (quit)
    greedy = 'x = []\nfor k in range(100):\n    x.append(bytearray(10737418))\nprint("got 1 GB")'
    c = wrap([sys.executable, '-c', greedy], 'TST_EXAMPLE', 'The example')
    r = subprocess.run(c.cmd)
    hit = c.tripped(r.returncode)
    cap_bytes = real
    print(f'limit {limit} bytes; exit status {r.returncode}; stopped at the limit: {hit}')
    return 0 if hit else 1


def main() -> int:
    a = sys.argv[1:]
    if a[:1] == ['example']:
        return example('--debug' in a)
    if a[:1] == ['run'] and len(a) > 2:
        c = wrap(a[2:], a[1], a[2])
        rc = subprocess.run(c.cmd).returncode
        if c.tripped(rc):
            print(message(a[1], c.what), file=sys.stderr)
        return rc if rc >= 0 else 128 - rc
    if a[:1] in ([], ['status']):
        cap, waived = settings()
        print(f'limit {cap:g} GB; waived: {", ".join(waived) or "none"}; settings: {CFG_PATH}')
        print('kernel limit: ' + ('available' if kernel_cap_ok() else 'not available (each process limited instead)'))
        if len(a) > 1:
            print(f'{a[1]}: ' + ('waived, no limit' if a[1] in waived else f'{cap:g} GB'))
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.path[0] = str(Path(__file__).resolve().parent.parent)   # SimLib, not lib/
    sys.exit(main())
