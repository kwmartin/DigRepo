"""Does xschem need `xsup` before this run? (designer, 2026-11-18)

run_sim_ui calls offer_xsup() at start-up. xsup (verilogParse/xschem_patches/update_xschem.sh) is the
only way xschem is updated here: it takes the local patches out, pulls, puts them back, builds,
installs and checks. On 2026-11-18 xschem was updated by hand (git pull + make install), the
2-D-name patch was lost, and TST_COEFF_GEN failed much later with a pin-order error.

xsup is needed when, in the xschem clone and its install:
  1. a patch of xschem_patches/ is not applied in the clone (it would apply);
  2. a patched file is installed unpatched (share/xschem/<file> differs from the clone's src/<file>);
  3. GitHub has commits the clone has not pulled (counted from the last `git fetch`, done daily by the
     xschem-update-check timer and by devsync; no network access here).
A patch that no longer applies to the clone is reported too: xsup would stop on it, and the patch
must be redone first (xschem_patches/README.md).

The same overrides as update_xschem.sh: XSCHEM_SRC (clone), XSCHEM_PREFIX (install prefix).
SIMLIB_NO_XSUP_CHECK=1 skips the check (batch runs, tests).
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from lib.folders import in_digrepo, local

PATCH_DIR = local('/home/martin/.xschem/verilogParse/xschem_patches')
XSUP = Path(os.environ.get('XSUP_SCRIPT', PATCH_DIR / 'update_xschem.sh'))   # override: tests only


def _clone() -> Path:
    return Path(os.environ.get('XSCHEM_SRC', '/home/martin/IC_Design/Xschem/xschem'))   # not used in a DigRepo copy


def _share() -> Path:
    return Path(os.environ.get('XSCHEM_PREFIX', '/usr/local')) / 'share' / 'xschem'


def _git(clone: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(['git', '-C', str(clone), *args], capture_output=True, text=True, timeout=30)


def _patched_files(patch: Path) -> list[str]:
    out = []
    for ln in patch.read_text(errors='replace').splitlines():
        if ln.startswith('+++ b/src/'):
            out.append(ln[len('+++ b/src/'):].split()[0])
    return out


def xsup_reasons() -> tuple[list[str], list[str]]:
    """(reasons to run xsup, problems xsup cannot fix by itself). Both empty: xschem is up to date."""
    clone, share = _clone(), _share()
    if not (clone / '.git').exists() or not PATCH_DIR.is_dir():
        return [], []
    reasons, problems = [], []
    for patch in sorted(PATCH_DIR.glob('*.patch')):
        if _git(clone, 'apply', '--reverse', '--check', str(patch)).returncode == 0:
            for f in _patched_files(patch):
                inst, src = share / f, clone / 'src' / f
                if inst.is_file() and src.is_file() and inst.read_bytes() != src.read_bytes():
                    reasons.append(f'the installed {inst} is not the patched one ({patch.name})')
        elif _git(clone, 'apply', '--check', str(patch)).returncode == 0:
            reasons.append(f'{patch.name} is not applied in the xschem clone {clone}')
        else:
            problems.append(f'{patch.name} no longer applies to the xschem clone: it must be redone '
                            f'before xsup can install it (see {PATCH_DIR}/README.md)')
    up = _git(clone, 'rev-list', '--count', 'HEAD..@{u}')
    if up.returncode == 0 and up.stdout.strip() not in ('', '0'):
        fetch = clone / '.git' / 'FETCH_HEAD'
        when = time.strftime('%Y-%m-%d %H:%M', time.localtime(fetch.stat().st_mtime)) if fetch.exists() else '?'
        reasons.append(f'{up.stdout.strip()} new xschem commits on GitHub (last checked {when})')
    return reasons, problems


def _sudo_without_password() -> bool:
    """True when sudo runs without asking (the designer's NOPASSWD sudoers entry on g22 and g23)."""
    try:
        return subprocess.run(['sudo', '-n', 'true'], capture_output=True, timeout=10).returncode == 0
    except Exception:
        return False


def _run_in_window(script: Path, parent=None) -> int | None:
    """Run xsup inside run_sim_ui, its output shown live in a window; wait for it.
    Returns its exit status, or None when it could not be started."""
    from PySide6.QtCore import QProcess
    from PySide6.QtGui import QFontDatabase, QTextCursor
    from PySide6.QtWidgets import QDialog, QLabel, QPlainTextEdit, QPushButton, QVBoxLayout

    class _XsupDialog(QDialog):
        running = True

        def reject(self):                       # Escape / window close: not while xsup runs
            if not self.running:
                super().reject()

    dlg = _XsupDialog(parent)
    dlg.setWindowTitle('xsup: update xschem')
    dlg.resize(820, 480)
    lay = QVBoxLayout(dlg)
    label = QLabel('xsup is running: pull, re-apply the local patches, build, install, check '
                   '(1 to 3 minutes)...')
    label.setWordWrap(True)
    out = QPlainTextEdit()
    out.setReadOnly(True)
    out.setFont(QFontDatabase.systemFont(QFontDatabase.FixedFont))
    close_btn = QPushButton('Close and continue')
    close_btn.setEnabled(False)
    close_btn.clicked.connect(dlg.accept)
    for w in (label, out, close_btn):
        lay.addWidget(w)

    result = {'rc': None}
    proc = QProcess(dlg)
    proc.setProcessChannelMode(QProcess.MergedChannels)

    def _read():
        txt = bytes(proc.readAllStandardOutput()).decode(errors='replace')
        print(txt, end='', flush=True)          # also in run_sim_ui's terminal, for the record
        out.moveCursor(QTextCursor.End)
        out.insertPlainText(txt)
        out.moveCursor(QTextCursor.End)

    def _done(code, _status):
        _read()
        result['rc'] = code
        dlg.running = False
        label.setText('xsup finished: xschem is updated, patched and checked.' if code == 0 else
                      f'xsup stopped (status {code}): see the last lines above.')
        close_btn.setEnabled(True)
        close_btn.setFocus()

    def _error(err):
        if err == QProcess.FailedToStart:
            dlg.running = False
            label.setText(f'xsup could not be started: {script}')
            close_btn.setEnabled(True)

    proc.readyReadStandardOutput.connect(_read)
    proc.finished.connect(_done)
    proc.errorOccurred.connect(_error)
    print(f'[run_sim_ui] running xsup: {script}')
    proc.start('sh', [str(script)])
    dlg.exec()
    return result['rc']


def _run_in_terminal(script: Path) -> int | None:
    """Run xsup in a terminal window, where sudo can ask for a password; wait for it.
    Only used when sudo would ask. Returns its exit status, or None when no terminal could be opened."""
    status = Path(tempfile.mkstemp(prefix='xsup_status_')[1])
    cmd = (f'sh {script}; echo $? > {status}; echo; '
           f'printf "xsup finished. Press Enter to close this window and go back to run_sim_ui. "; read x')
    if shutil.which('gnome-terminal'):
        argv = ['gnome-terminal', '--wait', '--title', 'xsup: update xschem', '--', 'sh', '-c', cmd]
    elif shutil.which('xterm'):
        argv = ['xterm', '-title', 'xsup: update xschem', '-e', 'sh', '-c', cmd]
    else:
        status.unlink(missing_ok=True)
        return None
    subprocess.run(argv)
    try:
        txt = status.read_text().strip()
        return int(txt) if txt else None
    finally:
        status.unlink(missing_ok=True)


def offer_xsup(parent=None) -> bool:
    """Check xschem; if xsup is needed, offer to run it. Returns False if the user chose to quit."""
    if in_digrepo or os.environ.get('SIMLIB_NO_XSUP_CHECK') == '1':    # xsup updates the designer's xschem
        return True
    try:
        reasons, problems = xsup_reasons()
    except Exception as e:                              # never block a run on the check itself
        print(f'[run_sim_ui] xschem update check skipped: {e}')
        return True
    if not reasons and not problems:
        return True
    from PySide6.QtWidgets import QMessageBox

    for ln in reasons + problems:
        print(f'[run_sim_ui] xschem: {ln}')
    if problems and not reasons:
        QMessageBox.warning(parent, 'xschem patch out of date',
                            '\n\n'.join(problems) + '\n\nThe run continues with the installed xschem.')
        return True

    box = QMessageBox(QMessageBox.Question, 'xschem needs xsup',
                      'xschem should be updated with xsup before this run:\n\n- '
                      + '\n- '.join(reasons)
                      + ('\n\nAlso:\n- ' + '\n- '.join(problems) if problems else '')
                      + '\n\nRun xsup now? It pulls, re-applies the local patches, builds, installs '
                        'and checks (1 to 3 minutes); its output is shown as it runs.',
                      parent=parent)
    run_btn = box.addButton('Run xsup now', QMessageBox.AcceptRole)
    box.addButton('Continue without updating', QMessageBox.RejectRole)
    quit_btn = box.addButton('Quit', QMessageBox.DestructiveRole)
    box.setDefaultButton(run_btn)
    box.exec()
    clicked = box.clickedButton()
    if clicked is quit_btn:
        return False
    if clicked is not run_btn:
        return True

    in_window = _sudo_without_password()
    rc = _run_in_window(XSUP, parent) if in_window else _run_in_terminal(XSUP)
    if rc is None:
        QMessageBox.warning(parent, 'xsup', 'xsup could not be run here (no terminal window for the sudo '
                            'password, or it was closed early). Run it yourself in a terminal:\n\n    xsup')
        return True
    left, problems = xsup_reasons()
    if rc == 0 and not left:
        if not in_window:
            QMessageBox.information(parent, 'xsup', 'xschem is updated, patched and checked.')
        return True
    QMessageBox.warning(parent, 'xsup',
                        f'xsup ended with status {rc}. Its messages are in the '
                        f'{"xsup window and in this terminal" if in_window else "terminal window"}.\n\n'
                        + ('Still to do:\n- ' + '\n- '.join(left + problems) if left or problems else '')
                        + '\n\nThe run continues with the installed xschem.')
    return True
