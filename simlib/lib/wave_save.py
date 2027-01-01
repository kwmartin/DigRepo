"""File -> Save As... of both waveform viewers (SimLib view_waveforms.py, verilogParse wave_view.py): PDF, PNG or JPG.

    ask_and_save(window, draw, panes, name)   asks for the file, saves it, says so in the status line
    save(path, draw, panes)                   the same without asking; raises OSError or ValueError

draw(device) is the viewer's own printing function; panes are the widgets it draws. Explained: docs/wv.md.
"""
from __future__ import annotations

from pathlib import Path
from string import Template

import yaml
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPageLayout
from PySide6.QtWidgets import QDialog, QFileDialog, QMessageBox

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)
CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())


def save(path: str, draw, panes: list) -> None:
    """Writes the waveforms shown; the kind of file follows the ending of its name."""
    ending = Path(path).suffix.lower()
    if ending == '.pdf':
        from PySide6.QtPrintSupport import QPrinter
        with open(path, 'ab'):                       # QPrinter itself reports no error for a place it can't write
            pass
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        printer.setResolution(CFG['pdf_dpi'])
        printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
        printer.setOutputFileName(path)
        printer.setPageOrientation(QPageLayout.Orientation.Landscape)
        draw(printer)
    elif ending in ('.png', '.jpg', '.jpeg'):
        k = CFG['picture_scale']
        image = QImage(k * max(p.width() for p in panes), k * sum(p.height() for p in panes), QImage.Format_RGB32)
        image.fill(Qt.white)
        draw(image)
        if not image.save(path, None, -1 if ending == '.png' else CFG['jpg_quality']):
            raise OSError(path)
    else:
        raise ValueError(path)


def ask_and_save(window, draw, panes: list, name: str) -> None:
    """Asks where to save (name: the one proposed, without ending), saves, and reports it in the window."""
    if not panes:
        window.statusBar().showMessage(CFG['nothing'], 8000)
        return
    endings = dict(CFG['filters'])
    dlg = QFileDialog(window, CFG['title'])
    dlg.setAcceptMode(QFileDialog.AcceptSave)        # it also asks before replacing a file
    dlg.setNameFilters(list(endings))
    dlg.setDefaultSuffix(CFG['filters'][0][1])
    dlg.filterSelected.connect(lambda text: dlg.setDefaultSuffix(endings[text]))
    dlg.selectFile(name)
    if dlg.exec() != QDialog.Accepted:
        return
    path = dlg.selectedFiles()[0]
    try:
        save(path, draw, panes)
    except (OSError, ValueError) as exc:
        text = CFG['bad_ending'] if isinstance(exc, ValueError) else CFG['failed']
        QMessageBox.warning(window, CFG['title'], setTmplt(text, {'path': path}))
        return
    window.statusBar().showMessage(setTmplt(CFG['saved'], {'path': path}), 8000)
