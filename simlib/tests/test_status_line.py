"""Checks of the status line and dialog rules (docs/status_line.yml).

    vy tests/test_status_line.py

1. Every status-line text, filled with the longest real values, fits in MAX_CHARS.
   Texts filled with free text (an exception, a reason, tool output) can't be checked
   here; lib/status_line.py sends such a text to a dialog when it is too long.
2. Every message key used in run_sim_ui.py is in the YAML, with the kind it is used as.
3. The status line: "Ready" when idle and after a result; "~N s left" only for an
   operation expected to take over 4 s; a busy text nobody refreshes ends.
4. A dialog with 500 lines of text stays inside the screen and is wider than tall-narrow.
"""
from __future__ import annotations

import ast
import os
import re
import time
from pathlib import Path
from string import Template

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
ROOT = Path(__file__).resolve().parent.parent

import sys
sys.path.insert(0, str(ROOT))
from lib import status_line as sl  # noqa: E402

VER_LIB = Path.home() / '.xschem/verilogParse/ver_lib'
FREE = {'exc', 'msg', 'text', 'reason', 'last_line', 'cells', 'flip_flops', 'blocks'}


def _longest_module() -> str:
    names = [p.stem for p in VER_LIB.glob('*.v')] or ['X' * 20]
    return max(names, key=len)


def _value(name: str, mod: str) -> str:
    """Longest realistic value of a template variable, by its name."""
    if 'path' in name and 'name' not in name or name == 'inst':
        return f'{mod}/U12/{mod}/U3'                         # instance path, 2 levels
    if name.endswith('name') and name not in ('module_name', 'sym_name'):
        return f'{mod.lower()}_tb.iverilog.log'               # a file name
    if name in ('module_name', 'module', 'sym_name', 'tag', 'testbench', 'label'):
        return mod + ('.sp' if name == 'testbench' else '')
    return '12345.6789'                                       # numbers, counts, times


def _messages() -> dict:
    return sl.load_messages()


def test_texts_fit():
    mod = _longest_module()
    too_long, free = [], []
    for key, ent in _messages().items():
        if ent['kind'] == 'dialog':
            continue
        names = {m[1] or m[2] for m in Template.pattern.findall(ent['text']) if m[1] or m[2]}
        if names & FREE:
            free.append(key)
            continue
        text = Template(ent['text']).substitute({n: _value(n, mod) for n in names})
        extra = 14 if ent['kind'] == 'busy' else 0            # "  ~NN s left"
        if len(text) + extra > sl.MAX_CHARS:
            too_long.append((key, len(text) + extra, text))
    print(f'\nfree-text messages (checked at run time): {", ".join(sorted(free))}')
    assert not too_long, too_long


def test_keys_in_yaml():
    msgs = _messages()
    src = (ROOT / 'run_sim_ui.py').read_text()
    bad = []
    for node in ast.walk(ast.parse(src)):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr in ('busy', 'result', 'refusal', 'dialog')
                and ast.unparse(node.func.value) == 'self._status'):
            for k in re.findall(r"'([a-z_0-9]+)'", ast.unparse(node.args[0])):
                if k not in msgs:
                    bad.append((node.lineno, k, 'missing'))
                elif msgs[k]['kind'] != node.func.attr:
                    bad.append((node.lineno, k, f"YAML kind {msgs[k]['kind']}"))
    assert not bad, bad


def make_app():
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


def _spin(app, seconds):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        app.processEvents()
        time.sleep(0.02)


def test_status_line(app, tmp_path):
    st = sl.make_status_line(None)
    st.set_bench_dir(tmp_path)
    assert st.currentMessage() == 'Ready'
    st.busy('run_iverilog')                          # no estimate yet
    assert st.currentMessage() == 'Running iVerilog…'
    st.result('done')
    assert st.currentMessage() == 'Done'
    assert 'run_iverilog' in (tmp_path / sl.TIMES_FILE).read_text()
    st.clearMessage()
    assert st.currentMessage() == 'Ready'            # never empty
    st._times['run_iverilog'] = 3.0                  # under 4 s: no estimate shown
    st.busy('run_iverilog')
    assert 'left' not in st.currentMessage()
    st.ready()
    st._times['run_iverilog'] = 30.0                 # over 4 s: estimate shown
    st.busy('run_iverilog')
    assert st.currentMessage().startswith('Running iVerilog…  ~')
    assert st.currentMessage().endswith('s left')
    for _ in range(3):                               # kept alive: stays busy
        _spin(app, 0.4)
        st.keep_alive()
    assert st.is_busy()
    _spin(app, 2.3)                                  # nobody refreshes it: ends
    assert not st.is_busy() and st.currentMessage() == 'Ready'


def test_long_text_goes_to_dialog(app):
    from lib import fit_dialog
    shown, keep = [], fit_dialog.show_text
    fit_dialog.show_text = lambda *a, **k: shown.append(a)
    try:
        st = sl.make_status_line(None)
        st.showMessage('x' * (sl.MAX_CHARS + 1), 5000)
    finally:
        fit_dialog.show_text = keep
    assert shown and st.currentMessage() == 'Ready'


def _when_fitted(box, then, limit_s=10.0):
    """Call then() once box's long text is in its scrolling area (lib/fit_dialog.py has fitted it) and its size
    is the same at two looks in a row and wide enough (Qt sets the final size some 50 ms after the fit; until
    then the box is about 100 pixels wide), or after limit_s: the caller's checks then fail.
    A fixed wait measured the box too early on a slow or busy computer (2026-12-30)."""
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QLabel
    from lib import fit_dialog
    end = time.monotonic() + limit_s
    last = [None]

    def poll():
        b = box()
        lab = b.findChild(QLabel, 'qt_msgbox_label') if b is not None else None
        size = b.size() if lab is not None and b.layout().indexOf(lab) < 0 else None
        settled = size is not None and size == last[0] and size.width() >= fit_dialog.MIN_TEXT_W
        last[0] = size
        if settled or (b is not None and time.monotonic() > end):
            then()
        else:
            QTimer.singleShot(50, poll)
    QTimer.singleShot(50, poll)


def test_dialog_fits_screen(app):
    from PySide6.QtWidgets import QMessageBox, QApplication
    from lib import fit_dialog
    fit_dialog.install(app)
    avail = QApplication.primaryScreen().availableGeometry()
    text = '\n'.join(f'line {i}: ' + 'word ' * 15 for i in range(500))
    seen = {}

    def check(box):
        g = box.frameGeometry()
        seen['g'] = (g.x(), g.y(), g.width(), g.height())
        box.accept()
    box = QMessageBox(QMessageBox.Warning, 'Long', text)
    _when_fitted(lambda: box, lambda: check(box))
    box.exec()
    x, y, w, h = seen['g']
    assert avail.contains(x, y) and w <= avail.width() and h <= avail.height(), (seen, avail)
    assert h <= avail.height() * fit_dialog.MAX_H_FRAC + 60
    assert w >= fit_dialog.MIN_TEXT_W


def test_message_box_shown_twice():
    """A long QMessageBox that gets a second Show event is not fitted twice (crashed the UI, 2026-12-22)."""
    import gc
    from PySide6.QtCore import QTimer
    from PySide6.QtGui import QShowEvent
    from PySide6.QtWidgets import QApplication, QLabel, QMessageBox
    from lib import fit_dialog
    app = QApplication.instance() or QApplication([])
    fit_dialog.install(app)
    in_grid = []

    def again():
        gc.collect()                    # the first fit's Python wrapper of the box is gone, as in the UI
        app.sendEvent(app.activeModalWidget(), QShowEvent())
        QTimer.singleShot(250, close)

    def close():
        box = app.activeModalWidget()
        in_grid.append(box.layout().indexOf(box.findChild(QLabel, 'qt_msgbox_label')))
        box.close()
    _when_fitted(app.activeModalWidget, again)
    QMessageBox.warning(None, 't', '\n'.join(f'  TB_X.X.DATA_{i}' for i in range(30)))
    assert in_grid == [-1], in_grid     # fitted once, still open after the second Show


if __name__ == '__main__':
    import sys, tempfile, traceback
    sys.path.insert(0, str(ROOT))
    app = make_app()
    failed = 0
    for name, fn in [(n, f) for n, f in list(globals().items()) if n.startswith('test_')]:
        args = []
        if 'app' in fn.__code__.co_varnames[:fn.__code__.co_argcount]:
            args.append(app)
        if 'tmp_path' in fn.__code__.co_varnames[:fn.__code__.co_argcount]:
            args.append(Path(tempfile.mkdtemp(dir=os.environ.get('TMPDIR'))))
        try:
            fn(*args)
            print(f'PASS {name}')
        except Exception:
            failed += 1
            print(f'FAIL {name}')
            traceback.print_exc()
    sys.exit(1 if failed else 0)
