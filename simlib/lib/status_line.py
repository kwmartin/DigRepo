"""Status line of run_sim_ui.py (rules and texts: docs/status_line.yml).

The line is never empty ("Ready" when idle) and never holds more than MAX_CHARS
characters; a longer text goes to a dialog (lib/fit_dialog.py) instead.

    status.busy(key, **values)     "<operation>…" until the next call; "~N s left" when the
                                   operation is expected to take over BUSY_ESTIMATE_S
    status.result(key, **values)   shown RESULT_MS, then "Ready"
    status.refusal(key, **values)  shown REFUSAL_MS, then "Ready"
    status.dialog(key, **values)   a dialog; the line shows "Ready"
    status.ready()                 "Ready"
    status.keep_alive()            an operation that lets the window run (event loop) calls
                                   this at least once a second; a busy text not refreshed
                                   between two ticks of the 1 s timer is over: "Ready".
                                   (An operation that blocks the window gets no ticks, so
                                   its text stays; once it returns, the next tick ends it.)

key names a message under `messages:` in docs/status_line.yml, whose text is a
string.Template filled with values.  The duration of every busy operation is kept
per bench in <bench>/status_times.yml and is the next estimate.
"""
from __future__ import annotations

import time
from pathlib import Path
from string import Template

import yaml

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

YAML_PATH = Path(__file__).resolve().parent.parent / 'docs' / 'status_line.yml'
MAX_CHARS = 90
BUSY_ESTIMATE_S = 4.0
RESULT_MS = 8000
REFUSAL_MS = 15000
READY = 'Ready'
TIMES_FILE = 'status_times.yml'


def load_messages(path: Path = YAML_PATH) -> dict:
    with open(path) as fp:
        return yaml.safe_load(fp)['messages']


def fmt_left(seconds: float) -> str:
    s = max(1, int(round(seconds)))
    return f'~{s} s left' if s < 120 else f'~{(s + 30) // 60} min left'


def make_status_line(parent_window=None):
    """The QStatusBar subclass, built lazily so this module imports without Qt."""
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QStatusBar
    import run_watch
    from lib import fit_dialog

    class StatusLine(QStatusBar):
        def __init__(self):
            super().__init__()
            self._msgs = load_messages()
            self._bench_dir: Path | None = None
            self._times: dict = {}
            self._busy = None          # dict(key, text, t0, est, done, total)
            self._win = parent_window
            self._tick = QTimer(self)
            self._tick.setInterval(1000)
            self._tick.timeout.connect(self._refresh_busy)
            self.messageChanged.connect(self._never_empty)
            QStatusBar.showMessage(self, READY)

        # ── bench (where operation times are kept) ───────────────────────────
        def set_bench_dir(self, path) -> None:
            self._bench_dir = Path(path) if path else None
            self._times = {}
            f = self._times_path()
            if f is not None and f.exists():
                try:
                    self._times = yaml.safe_load(f.read_text()) or {}
                except Exception:
                    self._times = {}

        def _times_path(self):
            return self._bench_dir / TIMES_FILE if self._bench_dir else None

        # ── texts ────────────────────────────────────────────────────────────
        def text(self, key: str, **values) -> str:
            ent = self._msgs.get(key)
            if ent is None:                       # a key missing from the YAML: say so
                return f'[{key}]'
            return setTmplt(ent['text'], {k: str(v) for k, v in values.items()})

        # ── public calls ─────────────────────────────────────────────────────
        def busy(self, key: str, est_s: float | None = None, done: int | None = None,
                 total: int | None = None, text_key: str | None = None, **values) -> None:
            """text_key: the message shown, when not key's own; the time is still kept under key."""
            text = self.text(text_key or key, **values)
            if len(text) > MAX_CHARS - 14:        # room for "  ~NN s left"
                text = self.text(text_key or key, **{k: '' for k in values}).replace('  ', ' ')
            b = self._busy
            if b is None or b['key'] != key:
                self._end_busy()
                run_watch.step_begin(key)
                est = est_s if est_s is not None else self._times.get(key)
                b = self._busy = dict(key=key, t0=time.monotonic(), est=est)
                self._tick.start()
            elif est_s is not None:
                b['est'] = est_s
            b.update(text=text, done=done, total=total, seen=time.monotonic())
            self._refresh_busy()

        def keep_alive(self) -> None:
            if self._busy is not None:
                self._busy['seen'] = time.monotonic()

        def result(self, key: str, **values) -> None:
            self._show(self.text(key, **values), RESULT_MS)

        def refusal(self, key: str, **values) -> None:
            self._show(self.text(key, **values), REFUSAL_MS)

        def dialog(self, key: str, title: str | None = None, **values) -> None:
            self.ready()
            ent = self._msgs.get(key, {})
            fit_dialog.show_text(self._win, title or ent.get('title', 'SimLib'),
                                 self.text(key, **values))

        def ready(self) -> None:
            self._end_busy()
            QStatusBar.showMessage(self, READY)

        def is_busy(self) -> bool:
            return self._busy is not None

        def is_busy_with(self, key: str) -> bool:
            return self._busy is not None and self._busy['key'] == key

        def showMessage(self, text: str, timeout: int = 0) -> None:
            """Direct use (old code, other modules): same limits as result()."""
            self._end_busy()
            self._show(text, timeout or RESULT_MS)

        # ── internals ────────────────────────────────────────────────────────
        def _show(self, text: str, ms: int) -> None:
            self._end_busy()
            if len(text) > MAX_CHARS or '\n' in text:
                print(f'[status] {text}')
                QStatusBar.showMessage(self, READY)
                fit_dialog.show_text(self._win, 'SimLib', text)
                return
            QStatusBar.showMessage(self, text, ms)

        def _refresh_busy(self) -> None:
            b = self._busy
            if b is None:
                self._tick.stop()
                return
            now = time.monotonic()
            if self.sender() is self._tick:
                if b['seen'] <= b.get('last_tick', b['t0']):
                    self.ready()          # nothing refreshed it since the last tick
                    return
                b['last_tick'] = now
            el = time.monotonic() - b['t0']
            left = None
            if b.get('total') and b.get('done'):
                left = el / b['done'] * (b['total'] - b['done'])
                total_est = el + left
            else:
                total_est = b.get('est')
                if total_est is not None:
                    left = total_est - el
            txt = b['text']
            if total_est is not None and total_est > BUSY_ESTIMATE_S and left is not None:
                txt = f'{txt}  {fmt_left(left)}'
            QStatusBar.showMessage(self, txt, 0)

        def _end_busy(self) -> None:
            b, self._busy = self._busy, None
            self._tick.stop()
            if b is None:
                return
            run_watch.step_end()
            self._times[b['key']] = round(time.monotonic() - b['t0'], 2)
            f = self._times_path()
            if f is not None:
                try:
                    f.write_text(yaml.safe_dump(self._times, sort_keys=True))
                except Exception as exc:
                    print(f'[status] could not save {f}: {exc}')

        def _never_empty(self, text: str) -> None:
            if not text:
                QStatusBar.showMessage(self, READY)

    return StatusLine()
