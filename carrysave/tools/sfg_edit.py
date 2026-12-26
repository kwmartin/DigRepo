"""Mouse editor for the appearance of a signal-flow-graph figure (docs/procedures/sfg_figures.md).

  vy tools/sfg_edit.py dsp/fltr/fltr5b_sfg_math.yaml

The file is one written by tools/struct_sfg.py. The picture is drawn by tools/sfg_draw.py itself, so it is what the PDF will
show. Only positions can be changed (lib/sfg_edits.py), never connections. Saving writes the file's `edits:` section, which
tools/struct_sfg.py keeps, and the PDF, SVG and PNG. Words and keys: tools/sfg_edit.yaml.
"""
import argparse
import sys
from pathlib import Path
from string import Template

import cairo
import yaml
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QAction, QColor, QImage, QKeySequence, QPainter, QPen
from PyQt6.QtWidgets import QApplication, QLabel, QMainWindow, QMenu, QMessageBox, QWidget

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'lib'), str(ROOT / 'tools')]
import sfg_draw                          # noqa: E402
import sfg_edits                         # noqa: E402
import sfg_place                         # noqa: E402
import sfg_rate                          # noqa: E402

CFG = yaml.safe_load((ROOT / 'tools/sfg_edit.yaml').read_text())
PLACE = yaml.safe_load((ROOT / 'tools/struct_sfg.yaml').read_text())['place']
setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
PT = sfg_draw.PT


class Canvas(QWidget):
  """The figure, and what the mouse does to it. Positions: pixels -> cm (origin, zoom) -> grid steps."""

  def __init__(self, drawing, tell):
    super().__init__()
    self.d, self.tell = drawing, tell                  # tell(text): a message in the status line
    self.zoom, self.origin = 40.0, QPointF(0, 0)       # pixels per cm; the pixel of cm (0, 0)
    self.nodes, self.lines = set(), set()              # selected elements, and wire segments (wire, segment)
    self.press = self.mode = self.band = None
    self.changed = lambda: None
    self.setMouseTracking(True)
    self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
    self.setMinimumSize(600, 300)
    self.refresh()

  # ---- drawing ----
  def refresh(self):
    """After every change: the figure's geometry, labels and measures."""
    self.fig = sfg_draw.Fig(self.d.now)
    rec = cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None)
    ctx = cairo.Context(rec); ctx.scale(PT, PT)
    self.pen = sfg_draw.draw(ctx, self.fig)
    self.ink = [v / PT for v in rec.ink_extents()]
    self.table, self.bad = sfg_place.measures(self.fig, self.pen, PLACE)
    if self.press is None: self.mark = sfg_rate.rate(self.fig, self.pen)     # not at every movement of the mouse
    self.changed()
    self.update()

  def shapes(self):
    """Every element the mouse can pick, with its box; an input's and an output's box includes its label."""
    own = dict(self.pen.handles)
    return [(n, b) for kind, n, b in self.pen.boxes if kind == 'shape' and n not in own] + self.pen.handles

  def fit(self):
    x, y, w, h = self.ink
    m = CFG['margin']
    self.zoom = min(self.width() / (w + 2 * m), self.height() / (h + 2 * m))
    self.origin = QPointF(self.width() / 2 - (x + w / 2) * self.zoom, self.height() / 2 - (y + h / 2) * self.zoom)
    self.update()

  def paintEvent(self, _):
    k = self.devicePixelRatioF()
    img = QImage(int(self.width() * k), int(self.height() * k), QImage.Format.Format_RGB32)
    ptr = img.bits(); ptr.setsize(img.sizeInBytes())
    surf = cairo.ImageSurface.create_for_data(ptr, cairo.FORMAT_RGB24, img.width(), img.height(), img.bytesPerLine())
    c = cairo.Context(surf)
    c.set_source_rgb(1, 1, 1); c.paint()
    c.scale(k, k); c.translate(self.origin.x(), self.origin.y()); c.scale(self.zoom, self.zoom)
    sfg_draw.draw(c, self.fig)
    surf.finish()
    img.setDevicePixelRatio(k)
    p = QPainter(self)
    p.drawImage(0, 0, img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    col = {n: QColor(*v) for n, v in CFG['colours'].items()}
    boxes = dict(self.shapes())
    for n in self.nodes:
      if n in boxes: p.fillRect(self.rect(boxes[n], 0.08), col['select'])
    p.setPen(QPen(col['line'], 5))
    for i, j in self.lines:
      q = self.d.points(i)
      if j < len(q) - 1: p.drawLine(self.pixel(q[j]), self.pixel(q[j + 1]))
    p.setPen(QPen(col['bad'], 2))
    for _, x, y in self.bad:
      p.drawEllipse(self.pixel((x, y)), 12, 12)
    if self.band:
      p.setPen(QPen(col['line'], 1)); p.setBrush(col['box']); p.drawRect(self.band)
    p.end()

  def pixel(self, at):
    g = self.fig.g
    return QPointF(at[0] * g * self.zoom + self.origin.x(), at[1] * g * self.zoom + self.origin.y())

  def cm(self, pos):
    return (pos.x() - self.origin.x()) / self.zoom, (pos.y() - self.origin.y()) / self.zoom

  def rect(self, b, m=0.0):
    z, o = self.zoom, self.origin
    return QRectF((b[0] - m) * z + o.x(), (b[1] - m) * z + o.y(), (b[2] - b[0] + 2 * m) * z, (b[3] - b[1] + 2 * m) * z)

  # ---- what is under the mouse ----
  def hit(self, pos):
    """('node', name), ('label', which), ('line', (wire, segment)) or None. Dots before labels before elements before wires."""
    x, y = self.cm(pos)
    near = CFG['grab'] / self.zoom
    inside = lambda b, m: b[0] - m <= x <= b[2] + m and b[1] - m <= y <= b[3] + m
    shapes = self.shapes()
    for n, b in shapes:
      if self.d.nodes[n]['type'] == 'dot' and inside(b, near / 2): return 'node', n
    for which, b in self.pen.labels:
      if inside(b, 0): return 'label', which
    for n, b in shapes:
      if self.d.nodes[n]['type'] != 'dot' and inside(b, 0): return 'node', n
    best = None
    for i, b in enumerate(self.d.branches):
      p = [(q[0] * self.fig.g, q[1] * self.fig.g) for q in self.d.points(i)]
      for j, (a, c) in enumerate(zip(p, p[1:])):
        dist = sfg_draw.seg_dist((x, y), a, c)
        if dist < near and (best is None or dist < best[0]): best = dist, (i, j)
    return ('line', best[1]) if best else None

  # ---- mouse ----
  def mousePressEvent(self, e):
    pos, more = e.position(), bool(e.modifiers() & Qt.KeyboardModifier.ShiftModifier)
    self.press, self.origin0 = pos, QPointF(self.origin)
    if e.button() == Qt.MouseButton.MiddleButton:
      self.mode = 'pan'; return
    got = self.hit(pos)
    if e.button() == Qt.MouseButton.RightButton:
      self.mode = None
      if got and got[0] == 'line': self.menu(got[1], pos, e.globalPosition().toPoint())
      return
    if not got:
      self.mode = 'band'
      if not more: self.nodes.clear(); self.lines.clear()
    else:
      kind, what = got
      self.mode, self.what = kind, what
      chosen = {'node': self.nodes, 'line': self.lines}.get(kind)
      if chosen is not None:
        if more:
          chosen ^= {what}
          self.mode = None
        elif what not in chosen:
          self.nodes.clear(); self.lines.clear(); chosen.add(what)
      if kind == 'label':
        self.at0 = self.label_at(what)
      self.d.begin()
    self.update()

  def label_at(self, which):
    """A label's present position as `gain_at` or `label_at` would give it, in grid steps."""
    if which[0] == 'gain':
      b = self.d.branches[which[1]]
      if b.get('gain_at'): return b['gain_at']
      (x0, y), (x1, _) = self.d.longest(which[1])
      return [(x0 + x1) / 2, y - sfg_draw.STYLE['label']['above'] / self.fig.g]
    d = self.d.nodes[which[1]]
    return d.get('label_at') or [d['at'][0], d['at'][1] - sfg_draw.STYLE['delay']['label_up'] / self.fig.g]

  def mouseMoveEvent(self, e):
    pos = e.position()
    if self.press is None or self.mode is None:
      got = self.hit(pos)
      shape = Qt.CursorShape.ArrowCursor
      if got:
        shape = Qt.CursorShape.SizeAllCursor
        if got[0] == 'line':
          i, j = got[1]
          shape = Qt.CursorShape.SizeVerCursor if self.d.seg_axis(self.d.points(i), j) == 0 else Qt.CursorShape.SizeHorCursor
      self.setCursor(shape)
      return
    s = self.zoom * self.fig.g
    fx, fy = (pos.x() - self.press.x()) / s, (pos.y() - self.press.y()) / s
    dx, dy = round(fx), round(fy)
    if self.mode == 'pan':
      self.origin = self.origin0 + pos - self.press; self.update(); return
    if self.mode == 'band':
      self.band = QRectF(self.press, pos).normalized(); self.update(); return
    self.d.again()                                     # every movement starts from the positions at the press
    if self.mode == 'node':
      self.d.move_nodes(self.nodes, dx, dy)
    elif self.mode == 'label':
      half = lambda v: round(v * 2) / 2
      self.d.move_label(self.what, (half(self.at0[0] + fx), half(self.at0[1] + fy)))
    elif self.mode == 'line':
      i, j = self.what
      step = dy if self.d.seg_axis(self.d.points(i), j) == 0 else dx
      if step and not self.d.move_line(i, j, step):
        self.d.again(); self.tell(CFG['refused'])
    self.refresh()

  def mouseReleaseEvent(self, e):
    if self.mode == 'band' and self.band:
      for n, b in self.shapes():
        if self.band.contains(self.rect(b)): self.nodes.add(n)
    elif self.mode in ('node', 'label', 'line'):
      self.d.commit()
      if self.mode == 'line' and e.position() != self.press:
        self.lines.clear()                             # the segments may be numbered differently now
        got = self.hit(e.position())
        if got and got[0] == 'line': self.lines.add(got[1])
    self.press = self.mode = self.band = None
    self.refresh()

  def wheelEvent(self, e):
    f = 1.0015 ** e.angleDelta().y()
    f = min(max(f * self.zoom, 8), 400) / self.zoom
    self.origin = e.position() + (self.origin - e.position()) * f
    self.zoom *= f
    self.update()

  def keyPressEvent(self, e):
    step = {Qt.Key.Key_Left: (-1, 0), Qt.Key.Key_Right: (1, 0), Qt.Key.Key_Up: (0, -1), Qt.Key.Key_Down: (0, 1)}.get(e.key())
    if step and self.nodes:
      self.change(lambda: self.d.move_nodes(self.nodes, *step))
    elif step and len(self.lines) == 1:
      (i, j), = self.lines
      d = step[1 - self.d.seg_axis(self.d.points(i), j)]
      if d: self.change(lambda: self.d.move_line(i, j, d), keep=True)
    elif e.key() == Qt.Key.Key_Escape:
      self.nodes.clear(); self.lines.clear(); self.update()
    else:
      super().keyPressEvent(e)

  def change(self, do, keep=False):
    """One undoable change."""
    self.d.begin()
    if do() is False:
      self.d.again(); self.tell(CFG['refused'])
    self.d.commit()
    if not keep: self.lines.clear()
    self.refresh()

  def menu(self, line, pos, at):
    i, j = line
    m = QMenu(self)
    x = [v / self.fig.g for v in self.cm(pos)]
    where = round(x[self.d.seg_axis(self.d.points(i), j)])
    acts = {'bend': lambda: self.d.add_bend(i, j, where), 'unbend': lambda: self.d.remove_bend(i, j),
            'reset': lambda: self.d.reset_wire(i)}
    for k, do in acts.items():
      m.addAction(CFG['menu'][k]).triggered.connect(lambda _, do=do: self.change(do))
    m.popup(at)

  # ---- buttons ----
  def spread(self):
    if len(self.lines) > 2:
      axes = {self.d.seg_axis(self.d.points(i), j) for i, j in self.lines}
      if len(axes) == 1: self.change(lambda: self.d.distribute_lines(self.lines))
    elif len(self.nodes) > 2:
      at = [self.d.nodes[n]['at'] for n in self.nodes]
      wide = [max(a[k] for a in at) - min(a[k] for a in at) for k in (0, 1)]
      self.change(lambda: self.d.distribute(self.nodes, 0 if wide[0] >= wide[1] else 1))

  def same(self, k):
    if len(self.nodes) > 1: self.change(lambda: self.d.align(self.nodes, k))

  def undo(self): self.lines.clear(); self.d.undo(); self.refresh()

  def redo(self): self.lines.clear(); self.d.redo(); self.refresh()


class Window(QMainWindow):
  def __init__(self, path):
    super().__init__()
    self.path = Path(path).resolve()
    arch = yaml.safe_load(self.path.read_text())
    if not arch.get('netlist'):
      sys.exit(setTmplt(CFG['not_generated'], {'file': self.path}))
    self.setWindowTitle(setTmplt(CFG['title'], {'name': self.path.name}))
    self.info = QLabel()
    self.canvas = Canvas(sfg_edits.Drawing(arch), lambda t: self.statusBar().showMessage(t, 4000))
    self.saved = self.canvas.d.edits()
    self.setCentralWidget(self.canvas)
    bar = self.addToolBar('')
    bar.setMovable(False)
    c = self.canvas
    do = {'save': self.save, 'undo': c.undo, 'redo': c.redo, 'fit': c.fit, 'row': lambda: c.same(1), 'column': lambda: c.same(0),
          'spread': c.spread}
    self.acts = {}
    for k, (text, key, tip) in CFG['actions'].items():
      a = self.acts[k] = QAction(text, self)
      a.setShortcut(QKeySequence(key)); a.setToolTip(f'{tip} ({key})')
      a.triggered.connect(lambda _, f=do[k]: f())
      bar.addAction(a)
    self.info.setContentsMargins(24, 0, 0, 0)
    self.info.setMinimumWidth(1000)                    # the tool bar does not widen it when its text grows
    bar.addWidget(self.info)
    c.changed = self.show_measures
    self.show_measures()
    self.statusBar().showMessage(CFG['hint'], 20000)
    self.resize(1500, 560)

  def showEvent(self, e):
    super().showEvent(e)
    self.canvas.fit()

  def show_measures(self):
    t = self.canvas.table
    v = list(t.values())
    self.info.setText(setTmplt(CFG['status'], {**dict(zip(('crossings', 'near', 'cols', 'rows', 'bad'), v)), 'rating': f"{self.canvas.mark['rating']:.1f}"}))
    self.info.setToolTip('\n'.join([*(f'{w}: column {x}, row {y}' for w, x, y in self.canvas.bad), *sfg_rate.lines(self.canvas.mark)]))

  def save(self):
    d = self.canvas.d
    d.save(self.path)
    self.saved = d.edits()
    sfg_draw.render(self.canvas.fig, ROOT / d.now['figure']['out'])
    self.statusBar().showMessage(f"{self.path}, {ROOT / d.now['figure']['out']}.pdf", 8000)

  def closeEvent(self, e):
    if self.canvas.d.edits() != self.saved:
      b = QMessageBox.StandardButton
      got = QMessageBox.question(self, self.windowTitle(), CFG['unsaved'], b.Save | b.Discard | b.Cancel)
      if got == b.Cancel: e.ignore(); return
      if got == b.Save: self.save()
    e.accept()


def main():
  ap = argparse.ArgumentParser(description='Mouse editor for a signal-flow-graph figure.')
  ap.add_argument('figure', help='a figure file written by tools/struct_sfg.py')
  a = ap.parse_args()
  app = QApplication(sys.argv[:1])
  w = Window(a.figure)
  w.show()
  sys.exit(app.exec())


if __name__ == '__main__':
  main()
