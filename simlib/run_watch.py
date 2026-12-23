"""Finds wasted time: files read again and again, and steps that take long.

Document: docs/run_watch.md. Settings and texts: run_watch.yaml.

    vy run_watch.py                      the findings so far (results/run_watch.log)
    vy run_watch.py PROGRAM.py ARGS...   run any Python program with the watch on

Every SimLib program calls install() before its other imports, so it is watched. The main window's status line calls
step_begin() and step_end(), so there each operation is a step of its own; in any other program the whole run is one step.
"""
from __future__ import annotations

import atexit
import os
import sys
import threading
import time
from collections import Counter
from datetime import datetime
from pathlib import Path
from string import Template

import yaml

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

_HERE = Path(__file__).resolve()
SETTINGS = _HERE.with_name('run_watch.yaml')
LOG = Path(os.environ.get('RUN_WATCH_LOG') or _HERE.parent / 'results' / 'run_watch.log')
_LIBRARY = tuple({os.path.realpath(p) for p in (sys.prefix, sys.base_prefix)} | {sys.prefix, sys.base_prefix})


def _own(filename: str) -> bool:
    """A program file of ours: not Python's own, not an installed package."""
    return not filename.startswith(_LIBRARY) and 'site-packages' not in filename \
        and filename[:1] != '<' and filename != str(_HERE)


def _label(frame) -> str:
    return f'{os.path.basename(frame.f_code.co_filename)}:{frame.f_code.co_name}'


class Watch:
    def __init__(self, cfg: dict, log: Path = LOG):
        self.cfg, self.log = cfg, log
        self.skip = tuple(cfg['ignore_paths'])
        self.max_reads = cfg['max_reads']
        self.in_window = False                  # True once the status line reports steps
        self.program = os.path.basename(sys.argv[0] or 'python') if sys.argv else 'python'
        self._clear(self.program)

    def _clear(self, name: str) -> None:
        self.name, self.t0 = name, time.monotonic()
        self.reads: Counter = Counter()         # (path, mtime, size) -> times opened for reading
        self.readers: dict = {}                 # the same key -> the functions that read it once too often
        self.where: Counter = Counter()         # function -> samples in which it was working
        self.samples = self.waiting = 0

    # ── detector 1: repeated reads ───────────────────────────────────────────
    def on_event(self, event: str, args) -> None:
        """Python calls this for everything it audits (sys.addaudithook); only opening a file to read it counts."""
        if event != 'open':
            return
        path, mode = args[0], args[1]
        if not isinstance(path, str) or not mode or 'r' not in mode or '+' in mode or path.startswith(self.skip):
            return
        try:
            st = os.stat(path)
        except OSError:
            return
        if self.in_window and self.name == '' and time.monotonic() - self.t0 > self.cfg['between_steps_s']:
            self.finish('')                     # between two steps of the window: a new count every few seconds
        key = (path, st.st_mtime_ns, st.st_size)
        self.reads[key] += 1
        if self.reads[key] == self.max_reads + 1:
            self.readers[key] = self._callers(sys._getframe(1))

    @staticmethod
    def _callers(frame, n: int = 4) -> str:
        """The n innermost functions of ours that led here, innermost first."""
        out: list[str] = []
        while frame is not None and len(out) < n:
            if _own(frame.f_code.co_filename) and _label(frame) not in out:
                out.append(_label(frame))
            frame = frame.f_back
        return ' < '.join(out)

    # ── detector 2: where a long step spends its time ────────────────────────
    def sample(self) -> None:
        """Look once at what every thread is doing."""
        me, busy, waits = threading.get_ident(), [], False
        for ident, frame in sys._current_frames().items():
            if ident == me:
                continue
            inner, f, ours, program = frame, frame, None, False
            while f is not None:
                fn = f.f_code.co_filename
                program = program or fn.endswith('/subprocess.py')
                if ours is None and _own(fn):
                    ours = f
                f = f.f_back
            if ours is None:
                continue
            if program or ours.f_code.co_name in self.cfg['waiting_functions']:
                waits = True
            elif not inner.f_code.co_filename.endswith(('/threading.py', '/selectors.py', '/queue.py')):
                name = _label(ours)
                busy.append(name if inner is ours else f'{name} (in {_label(inner)})')
        self.samples += 1
        self.where.update(set(busy))
        self.waiting += not busy and waits

    def _sampler(self) -> None:
        while True:
            time.sleep(self.cfg['sample_s'])
            try:
                self.sample()
            except Exception:                   # the watch must never disturb the program
                pass

    # ── steps and findings ───────────────────────────────────────────────────
    def findings(self) -> list[str]:
        out, texts = [], self.cfg['texts']
        name = self.name or self.cfg['between_steps_name']
        took = time.monotonic() - self.t0
        # list(): another thread may open a file meanwhile
        many = sorted(((n, k) for k, n in list(self.reads.items()) if n > self.max_reads), reverse=True)
        if many:
            n, key = many[0]
            out.append(setTmplt(texts['repeated'], dict(
                step=name, limit=self.max_reads, files=len(many), extra=sum(c - 1 for c, _k in many), file=key[0], n=n,
                size=f'{key[2] / 1024:.0f}', by=self.readers.get(key, '?'))))
        work = took * (1 - self.waiting / self.samples) if self.samples else took
        # The window's simulations take what they take. Another program is asked for its own work only: a program
        # it waits for is a simulator, or is watched itself.
        slow = (self.name and self.name not in self.cfg['simulation_steps'] and took) if self.in_window else work
        if slow and slow > self.cfg['slow_s'] and self.samples:
            parts = [(c, f) for f, c in self.where.most_common(self.cfg['functions_shown'])]
            if self.waiting:
                parts.append((self.waiting, self.cfg['waiting_name']))
            out.append(setTmplt(texts['slow'], dict(step=name, s=f'{took:.0f}', where='; '.join(
                f'{c / self.samples * took:.0f} s {f}' for c, f in sorted(parts, reverse=True)))))
        return out

    def finish(self, next_name: str) -> list[str]:
        """End the step: write its findings to the log, and start counting for next_name."""
        found = self.findings()
        self._clear(next_name)
        if found:
            stamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            try:
                self.log.parent.mkdir(exist_ok=True)
                with open(self.log, 'a') as fp:
                    fp.writelines(f'{stamp} {self.program}: {t}\n' for t in found)
            except OSError:
                pass
            if self.in_window:                  # other programs' output may be read by their caller
                for t in found:
                    print(f'[run_watch] {t}')
        return found


def install() -> Watch | None:
    """Start the watch, once per process (programs also import each other)."""
    w = getattr(sys, '_simlib_run_watch', None)
    if w is None:
        w = sys._simlib_run_watch = Watch(yaml.safe_load(SETTINGS.read_text()))
        sys.addaudithook(w.on_event)
        threading.Thread(target=w._sampler, name='run_watch', daemon=True).start()
        atexit.register(w.finish, '')
        os.register_at_fork(after_in_child=lambda: w._clear(w.name))
    return w


def step_begin(name: str) -> None:
    w = getattr(sys, '_simlib_run_watch', None)
    if w is not None:
        if not w.in_window:                     # the window's start-up is not a step
            w._clear('')
            w.in_window = True
        w.finish(name)


def step_end() -> None:
    w = getattr(sys, '_simlib_run_watch', None)
    if w is not None and w.name:
        w.finish('')


def main() -> None:
    if len(sys.argv) < 2:
        print(LOG.read_text() if LOG.exists() else f'no findings ({LOG} does not exist)')
        return
    import runpy
    sys.argv = sys.argv[1:]
    sys.path[0] = str(Path(sys.argv[0]).resolve().parent)
    install()
    runpy.run_path(sys.argv[0], run_name='__main__')


if __name__ == '__main__':
    main()
