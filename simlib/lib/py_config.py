import os
import sys
import inspect
import yaml

try:
    from lib.glbls import rd_yml, wrt_yml
except ImportError as ex:
    from glbls import rd_yml, wrt_yml
__all__ = ['py_config']

def py_config():
    """Load <caller_basename>.cfg from the caller's directory as globals.

    If the YAML file contains 'interact: true', opens a PySide6 dialog so
    the user can review and edit all values before the program continues.
    Values are saved back to the .cfg file when the dialog is accepted.
    Returns silently if the file is missing or not a valid flat YAML dict.
    """
    frame = inspect.stack()[1][0]
    caller_globals = frame.f_globals
    caller_file = os.path.abspath(frame.f_code.co_filename)

    caller_dir  = os.path.dirname(caller_file)
    caller_base = os.path.splitext(os.path.basename(caller_file))[0]
    cfg_path    = os.path.join(caller_dir, caller_base + '.cfg')

    if not os.path.exists(cfg_path):
        return

    try:
        cfg = rd_yml(cfg_path)
    except Exception:
        return

    if not isinstance(cfg, dict):
        return

    for k, v in cfg.items():
        caller_globals[k] = v

    if cfg.get('interactive', False) or cfg.get('interact', False):
        _config_dialog(cfg, cfg_path, caller_globals)


def _config_dialog(cfg, cfg_path, caller_globals):
    try:
        from PySide6.QtWidgets import (QApplication, QDialog, QFormLayout,
                                       QLineEdit, QPushButton, QHBoxLayout,
                                       QVBoxLayout, QLabel)
        from PySide6.QtCore import Qt
    except ImportError:
        print('py_config: PySide6 not available — skipping interactive dialog')
        return

    app = QApplication.instance() or QApplication(sys.argv)

    dialog = QDialog()
    dialog.setWindowTitle(f'Configuration  —  {os.path.basename(cfg_path)}')
    dialog.setMinimumWidth(500)

    vbox = QVBoxLayout(dialog)

    form = QFormLayout()
    form.setLabelAlignment(Qt.AlignRight)
    form.setHorizontalSpacing(12)

    editors = {}
    for k, v in cfg.items():
        if isinstance(v, (dict, list)):
            display = yaml.dump(v, default_flow_style=True).strip()
        elif v is None:
            display = ''
        else:
            display = str(v)
        editor = QLineEdit(display)
        editor.setMinimumWidth(280)
        form.addRow(k + ':', editor)
        editors[k] = editor

    vbox.addLayout(form)
    vbox.addSpacing(8)

    btn_row = QHBoxLayout()
    save_btn  = QPushButton('Save && Close')
    close_btn = QPushButton('Close without saving')
    btn_row.addStretch()
    btn_row.addWidget(save_btn)
    btn_row.addWidget(close_btn)
    vbox.addLayout(btn_row)

    def on_save():
        updated = {}
        for k, editor in editors.items():
            val_str = editor.text().strip()
            try:
                val = yaml.safe_load(val_str)
            except Exception:
                val = val_str
            updated[k] = val
            caller_globals[k] = val
        wrt_yml(cfg_path, updated)
        dialog.accept()

    def on_close():
        dialog.reject()

    save_btn.clicked.connect(on_save)
    close_btn.clicked.connect(on_close)
    save_btn.setDefault(True)

    dialog.exec()
