"""Signal-flow-graph figures from a DSP block YAML (plan ~/.claude/plans/binary-knitting-firefly-of-c487c3d4-...md;
docs/procedures/sfg_figures.md).

  vy tools/sfg_draw.py dsp/filter_3e.yml                 # writes <figure.out>.pdf, .svg, .png
  vy tools/sfg_draw.py dsp/filter_3e.yml --check         # also: the figure computes the same filter as `operations`
  vy tools/sfg_draw.py dsp/filter_3e.yml --compare /home/Dropbox/doc/Papers/IEEE/CMPLX_MLTPLY/Figs/Filter_3E.odg

The YAML's `figure:` section lists nodes (input, output, adder, mult, delay, dot, block) at grid positions and the branches between
them; the look (sizes, strokes, fonts) is in tools/sfg_style.yaml, measured from the designer's hand drawing. Drawn
with pycairo: one drawing function, `draw()`, is replayed on a PDF, an SVG and a PNG surface.

pycairo in brief (the calls used here): a Context `ctx` draws on a Surface. Build a path (move_to, line_to, arc,
rectangle), then `stroke()` it (outline, width set_line_width) or `fill()` it; both clear the path. Units are those of
the surface (points for PDF/SVG: 1 cm = 72 / 2.54 pt), changed by `scale()` / `translate()`. Text: select_font_face,
set_font_size, `text_extents(s)` measures the string in the real font (x_bearing, y_bearing, width, height,
x_advance, y_advance), move_to the baseline start, `show_text(s)`. A RecordingSurface records the drawing so its
`ink_extents()` give the bounding box before any file is written.
"""
import argparse, math, subprocess, sys
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

import cairo
import yaml

ROOT = Path(__file__).resolve().parents[1]
STYLE = yaml.safe_load((ROOT / 'tools/sfg_style.yaml').read_text())
PT = 72 / 2.54                                   # points per cm
# names allowed in decode `define`, table `expr` and `assert` (Python expressions): bit(v, k) = bit k in two's
# complement (0 for k < 0); cosd, sind of an angle in degrees; str for text cells of a table
ENV = {'__builtins__': {}, 'abs': abs, 'str': str, 'round': round, 'bit': lambda v, k: 0 if k < 0 else (v >> k) & 1,
       'cosd': lambda a: math.cos(math.radians(a)), 'sind': lambda a: math.sin(math.radians(a))}


# ── geometry of the figure (cm) ───────────────────────────────────────────────────────────────────────────────────
class Fig:
  """The figure section of a block YAML, in cm."""

  def __init__(self, arch):
    f = arch['figure']
    g = f['grid']
    self.arch, self.f, self.g = arch, f, g
    self.nodes = {n: {**d, 'xy': (d['at'][0] * g, d['at'][1] * g)} for n, d in f['nodes'].items()}
    self.pins = {}                                  # 'BLOCK.port': a block's pin, a point on its outline
    for n, d in self.nodes.items():
      if d['type'] != 'block':
        continue
      x, y = d['xy']
      w, h = d['size'][0] * g, d['size'][1] * g
      d['box'] = (x - w / 2, y - h / 2, w, h)
      for p, spec in d.get('ports', {}).items():   # port: [side, column (top/bottom) or row (left/right), label, bits, 'level']
        side, at = spec[0], spec[1] * g
        xy = {'left': (x - w / 2, at), 'right': (x + w / 2, at), 'top': (at, y - h / 2), 'bottom': (at, y + h / 2)}[side]
        self.pins[f'{n}.{p}'] = {'type': 'pin', 'xy': xy, 'side': side, 'block': n, 'port': p,
                                 'label': spec[2] if len(spec) > 2 else '', 'takes': spec[3] if len(spec) > 3 else '', 'level': len(spec) > 4,
                                 'out': p in d.get('expr', {})}
    self.points = {**{n: d for n, d in self.nodes.items() if d['type'] != 'block'}, **self.pins}
    self.branches = f['branches']
    for b in self.branches:
      for end in ('from', 'to'):
        if b[end] not in self.points:
          sys.exit(f"sfg_draw: branch {b['from']} -> {b['to']}: no node {b[end]}")
      if b.get('gain') and b['gain'] not in arch['coeffs']:
        sys.exit(f"sfg_draw: branch {b['from']} -> {b['to']}: gain {b['gain']} is not in coeffs")

  def edge(self, name, d):
    """The point where a wire leaving node `name` in direction d (a unit vector) crosses the node's outline."""
    n = self.points[name]
    x, y = n['xy']
    r = {'adder': STYLE['adder']['diameter'] / 2, 'mult': STYLE['adder']['diameter'] / 2,
         'csa': STYLE['csa']['size'] / 2, 'cpa': STYLE['cpa']['size'] / 2,
         'delay': STYLE['delay']['size'] / 2, 'input': look(n, 'input')['diameter'] / 2}.get(n['type'], 0)
    return x + r * d[0], y + r * d[1]

  def path(self, b):
    """Wire points of branch b: from the source's outline, through the bends, to the target's outline."""
    g = self.g
    p = [self.points[b['from']]['xy']] + [(c * g, r * g) for c, r in b.get('via', [])] + [self.points[b['to']]['xy']]
    p[0] = self.edge(b['from'], unit(p[0], p[1]))
    p[-1] = self.edge(b['to'], unit(p[-1], p[-2]))
    return p


def look(node, kind):
  """The sizes of a node: STYLE[kind], or those of the node's `style:` (the block view's `cells`)."""
  return STYLE[node.get('style', kind)]


def unit(a, b):
  dx, dy = b[0] - a[0], b[1] - a[1]
  n = math.hypot(dx, dy) or 1
  return dx / n, dy / n


# ── drawing primitives (pycairo; cm, the context is scaled by PT) ──────────────────────────────────────────────────
class Pen:
  """Draws the elements and records each one (type, position, text) for --compare."""

  def __init__(self, ctx):
    self.ctx, self.drawn = ctx, []
    self.handles = []                            # (input or output, box with its label): what sfg_edit can pick
    self.labels = []                             # (('gain', branch number) or ('name', node), box): what sfg_edit can drag
    self.texts = []                              # (input, output or block pin, box of a text beside it): what sfg_view can click
    self.boxes = []                              # (shape or text, its name, (x0, y0, x1, y1)) for sfg_place.measures
    ctx.select_font_face(STYLE['font'], cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_line_cap(cairo.LINE_CAP_BUTT)
    ctx.set_line_join(cairo.LINE_JOIN_MITER)

  def colour(self, rgb):
    self.ctx.set_source_rgb(*rgb)

  def adder(self, x, y):
    """Circle with a "+" inside."""
    s, c = STYLE['adder'], self.ctx
    self.colour(STYLE['line_rgb'])
    c.set_line_width(s['stroke'])
    c.new_sub_path(); c.arc(x, y, s['diameter'] / 2, 0, 2 * math.pi); c.stroke()
    h = s['plus'] / 2
    c.set_line_width(s['plus_stroke'])
    c.move_to(x - h, y); c.line_to(x + h, y); c.move_to(x, y - h); c.line_to(x, y + h); c.stroke()
    self.drawn.append(('adder', (x, y)))

  def mult(self, x, y):
    """Circle with a "×" inside: a variable gain, the product of its incoming branches (a signal and a control
    input such as a); same size as the adder."""
    s, c = STYLE['adder'], self.ctx
    self.colour(STYLE['line_rgb'])
    c.set_line_width(s['stroke'])
    c.new_sub_path(); c.arc(x, y, s['diameter'] / 2, 0, 2 * math.pi); c.stroke()
    h = s['plus'] / 2 / math.sqrt(2) * 1.25
    c.set_line_width(s['plus_stroke'])
    c.move_to(x - h, y - h); c.line_to(x + h, y + h); c.move_to(x - h, y + h); c.line_to(x + h, y - h); c.stroke()
    self.drawn.append(('mult', (x, y)))

  def delay(self, x, y):
    """Square box with z^-1 centred inside."""
    s, c = STYLE['delay'], self.ctx
    h = s['size'] / 2
    self.colour(STYLE['line_rgb'])
    c.set_line_width(s['stroke'])
    c.rectangle(x - h, y - h, s['size'], s['size']); c.stroke()
    self.rich([(s['text'], 1, 0), (s['sup'], STYLE['script']['scale'], STYLE['script']['sup_rise'])], s['pt'], x, y)
    self.drawn.append(('delay', (x, y)))

  def block(self, x0, y0, w, h):
    """Rectangle of a block (its label and pin labels are drawn by `rich`)."""
    c = self.ctx
    self.colour(STYLE['line_rgb'])
    c.set_line_width(STYLE['block']['stroke'])
    c.rectangle(x0, y0, w, h); c.stroke()
    self.drawn.append(('block', (x0 + w / 2, y0 + h / 2)))

  def wire(self, pts, arrow, bold=False):
    """Polyline; with `arrow`, it stops at the base of a filled triangle whose tip is the last point. bold: a complex signal."""
    k = STYLE['complex'] if bold else STYLE
    a, c = k['arrow'], self.ctx
    self.colour(STYLE['line_rgb'])
    c.set_line_width(k['wire'])
    end = pts[-1]
    if arrow:                                    # shorten the last segment to the arrow's base
      ux, uy = unit(pts[-2], pts[-1])
      pts = pts[:-1] + [(end[0] - ux * a['length'], end[1] - uy * a['length'])]
    c.move_to(*pts[0])
    for p in pts[1:]:
      c.line_to(*p)
    c.stroke()
    if arrow:
      bx, by = pts[-1]
      w = a['width'] / 2
      c.move_to(*end); c.line_to(bx - uy * w, by + ux * w); c.line_to(bx + uy * w, by - ux * w); c.close_path()
      c.fill()
      self.drawn.append(('arrow', end))
    self.drawn.append(('wire', pts[:-1] + [end]))   # the whole wire, up to the arrow's tip

  def pair(self, pts, arrow, bold=False):
    """A sum/carry pair: one double line, with one arrow. bold: of a complex signal."""
    k = STYLE['complex'] if bold else STYLE
    a, c, h = k['arrow'], self.ctx, k['pair']['gap'] / 2
    self.colour(STYLE['line_rgb'])
    c.set_line_width(k['pair'].get('wire', k['wire']))
    end = pts[-1]
    line = list(pts)
    if arrow:
      ux, uy = unit(pts[-2], end)
      line[-1] = (end[0] - ux * a['length'], end[1] - uy * a['length'])
    ways = [unit(p, q) for p, q in zip(line, line[1:])]
    for side in (h, -h):
      for i, (x, y) in enumerate(line):          # each point moved sideways, at a corner by both directions' amounts
        near = {(-w[1], w[0]) for w in ways[max(0, i - 1):i + 1]}
        x, y = x + side * sum(n[0] for n in near), y + side * sum(n[1] for n in near)
        c.line_to(x, y) if i else c.move_to(x, y)
      c.stroke()
    if arrow:
      (bx, by), w = line[-1], a['width'] / 2
      c.move_to(*end); c.line_to(bx - uy * w, by + ux * w); c.line_to(bx + uy * w, by - ux * w); c.close_path(); c.fill()
      self.drawn.append(('arrow', end))
    self.drawn.append(('wire', list(pts)))

  def box(self, kind, x, y):
    """Square box of a carry-save (csa) or carry-propagate (cpa) adder with its name inside."""
    s, c = STYLE[kind], self.ctx
    self.colour(STYLE['line_rgb'])
    c.set_line_width(s['stroke'])
    c.rectangle(x - s['size'] / 2, y - s['size'] / 2, s['size'], s['size']); c.stroke()
    self.rich([(s['text'], 1, 0)], s['pt'], x, y)
    self.drawn.append((kind, (x, y)))

  def dot(self, x, y, bold=False):
    """Filled pick-off point."""
    self.colour(STYLE['line_rgb'])
    self.ctx.new_sub_path(); self.ctx.arc(x, y, (STYLE['complex'] if bold else STYLE)['dot']['diameter'] / 2, 0, 2 * math.pi); self.ctx.fill()
    self.drawn.append(('dot', (x, y)))

  def terminal(self, x, y, diameter=None):
    """Open circle of the input."""
    s, c = {**STYLE['input'], **({'diameter': diameter} if diameter else {})}, self.ctx
    self.colour(STYLE['line_rgb'])
    c.set_line_width(s['stroke'])
    c.new_sub_path(); c.arc(x, y, s['diameter'] / 2, 0, 2 * math.pi); c.stroke()
    self.drawn.append(('input', (x, y)))

  def minus(self, x, y):
    """A short horizontal line: "−" beside a subtracting input."""
    s, c = STYLE['minus'], self.ctx
    self.colour(STYLE['line_rgb'])
    c.set_line_width(s['stroke'])
    c.move_to(x - s['length'] / 2, y); c.line_to(x + s['length'] / 2, y); c.stroke()
    self.drawn.append(('minus', (x, y)))

  def rich(self, runs, pt, x, y, align='centre', record=True):
    """Text of runs (string, size factor, rise as a fraction of pt; negative = subscript), its ink box centred
    on (x, y) (align 'centre'), or starting at x / ending at x ('left' / 'right'), centred on y. Returns the box."""
    c = self.ctx
    size = pt / PT                               # font size in cm (the context is in cm)
    pen, x0, y0, x1, y1 = 0.0, math.inf, math.inf, -math.inf, -math.inf
    placed = []
    for s, k, rise in runs:                       # measure, with the baseline at y = 0
      c.set_font_size(size * k)
      e = c.text_extents(s)
      dy = -rise * size
      placed.append((s, k, pen, dy))
      x0, x1 = min(x0, pen + e.x_bearing), max(x1, pen + e.x_bearing + e.width)
      y0, y1 = min(y0, dy + e.y_bearing), max(y1, dy + e.y_bearing + e.height)
      pen += e.x_advance
    ox = {'centre': x - (x0 + x1) / 2, 'left': x - x0, 'right': x - x1}[align]
    oy = y - (y0 + y1) / 2
    self.colour(STYLE['text_rgb'])
    for s, k, px, dy in placed:
      c.set_font_size(size * k)
      c.move_to(ox + px, oy + dy)
      c.show_text(s)
    box = (ox + x0, oy + y0, ox + x1, oy + y1)
    self.boxes.append(('text', ''.join(r[0] for r in runs), box))
    if record:
      self.drawn.append(('text', ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), ''.join(r[0] for r in runs)))
    return box


def subscripted(name):
  """'k12' -> runs 'k' + subscript '12' (a coefficient name with its trailing digits as subscript)."""
  i = len(name.rstrip('0123456789'))
  sc = STYLE['script']
  return [(name[:i], 1, 0)] + ([(name[i:], sc['scale'], -sc['sub_drop'])] if name[i:] else [])


def markup(text):
  """'d^{2}·2^{−17}' -> runs: plain text, ^{...} superscript, _{...} subscript."""
  sc, runs, i = STYLE['script'], [], 0
  while i < len(text):
    if text[i] in '^_' and text[i + 1:i + 2] == '{':
      j = text.index('}', i)
      runs.append((text[i + 2:j], sc['scale'], sc['sup_rise'] if text[i] == '^' else -sc['sub_drop']))
      i = j + 1
    else:
      j = min([k for k in (text.find('^{', i), text.find('_{', i)) if k >= 0] or [len(text)])
      runs.append((text[i:j], 1, 0))
      i = j
  return runs


def gain_runs(coeff, name):
  """A gain's label: the coefficient's `label` (markup) if it has one, else its name with a subscript."""
  return markup(coeff['label']) if coeff.get('label') else subscripted(name)


# ── the whole figure ──────────────────────────────────────────────────────────────────────────────────────────────
def draw(ctx, fig):
  """Every element of the figure on ctx (in cm). Returns the Pen (its `drawn` list)."""
  pen = Pen(ctx)
  bold = {n for b in fig.branches if b.get('complex') for n in (b['from'], b['to'])}   # points on a complex signal
  for ib, b in enumerate(fig.branches):
    pts = fig.path(b)
    to = fig.points[b['to']]
    (pen.pair if b.get('pair') else pen.wire)(pts, arrow=to['type'] in ('adder', 'mult', 'csa', 'cpa', 'delay', 'output') or (to['type'] == 'pin' and not to['out']),
                                                    bold=b.get('complex', False))
    if b.get('gain'):
      if b.get('gain_at'):
        gx, gy = b['gain_at'][0] * fig.g, b['gain_at'][1] * fig.g
      else:                                      # above the middle of the longest horizontal segment
        segs = [(abs(q[0] - p[0]), p, q) for p, q in zip(pts, pts[1:]) if abs(q[1] - p[1]) < 1e-9]
        _, p, q = max(segs, key=lambda s: s[0])
        gx, gy = (p[0] + q[0]) / 2, p[1] - STYLE['label']['above']
      coeff = fig.arch['coeffs'][b['gain']]
      if b.get('stack'):                         # 'k_{1} = 2^{−3}' on two lines, for a short wire
        name, value = coeff['label'].split(' = ')
        lo = pen.rich(markup('= ' + value), STYLE['label']['pt'], gx, gy)
        hi = pen.rich(markup(name), STYLE['label']['pt'], gx, gy - STYLE['label']['line'])
        pen.labels.append((('gain', ib), (min(lo[0], hi[0]), hi[1], max(lo[2], hi[2]), lo[3])))
      else:
        pen.labels.append((('gain', ib), pen.rich(gain_runs(coeff, b['gain']), STYLE['label']['pt'], gx, gy)))
    if b.get('sign') == '-':
      tx, ty = fig.points[b['to']]['xy']
      ux, uy = unit(pts[-2], pts[-1])             # direction the wire enters the adder
      ox, oy = STYLE['csa' if to['type'] == 'csa' else 'minus'].get('minus') or STYLE['minus']['offset']   # given for a wire entering from below (ux, uy) = (0, -1)
      if b.get('complex'):
        ox -= STYLE['complex']['minus_out']      # clear of the larger arrow
      pen.minus(tx + ox * -uy + oy * -ux, ty + oy * -uy + ox * ux)
    if b.get('half'):                             # only the sum or only the carry of a pair: S or C on the other side of the arrow
      tx, ty = fig.points[b['to']]['xy']
      ux, uy = unit(pts[-2], pts[-1])
      ox, oy = STYLE['half']['offset']
      pen.rich(markup(STYLE['half'][b['half']]), STYLE['half']['pt'], tx + ox * -uy + oy * -ux, ty + oy * -uy + ox * ux)
  for n, d in fig.nodes.items():
    x, y = d['xy']
    t = d['type']
    r = {'adder': STYLE['adder']['diameter'], 'mult': STYLE['adder']['diameter'], 'delay': STYLE['delay']['size'],
         'csa': STYLE['csa']['size'], 'cpa': STYLE['cpa']['size'],
         'input': look(d, 'input')['diameter'], 'dot': STYLE['dot']['diameter']}.get(t, 0) / 2
    if t != 'output':
      bx = d.get('box', (x - r, y - r, 2 * r, 2 * r))
      pen.boxes.append(('shape', n, (bx[0], bx[1], bx[0] + bx[2], bx[1] + bx[3])))
    if t == 'adder':
      pen.adder(x, y)
    elif t == 'mult':
      pen.mult(x, y)
    elif t == 'delay':
      pen.delay(x, y)
      if d.get('label'):                         # the register's name, above its box
        lx, ly = [k * fig.g for k in d['label_at']] if d.get('label_at') else (x, y - STYLE['delay']['label_up'])
        pen.labels.append((('name', n), pen.rich(subscripted(d['label']), STYLE['delay']['label_pt'], lx, ly)))
    elif t in ('csa', 'cpa'):
      pen.box(t, x, y)
    elif t == 'dot':
      pen.dot(x, y, n in bold)
    elif t == 'input':
      s = look(d, 'input')
      pt = s.get('end_pt', STYLE['label']['pt'])
      pen.terminal(x, y, s['diameter'])
      lab = [(d['label'], 1, 0)] if d.get('style') else markup(d['label']) if '{' in d['label'] else subscripted(d['label'])
      r = s['diameter'] / 2 + s['label_gap']
      if d.get('label_side') == 'above':          # e.g. a row of control inputs too close for labels on the left
        box = pen.rich(lab, STYLE['label']['pt'], x, y - r - STYLE['label']['pt'] / PT * 0.35)
      else:
        box = pen.rich(lab, pt, x - r, y, 'right')
      r = s['diameter'] / 2
      pen.handles.append((n, (min(box[0], x - r), min(box[1], y - r), max(box[2], x + r), max(box[3], y + r))))
    elif t == 'output':
      plain = d.get('style')                     # a net's name as it is, e.g. SA1, in the block view
      box = pen.rich([(d['label'], 1, 0)] if plain else subscripted(d['label']), STYLE[plain]['end_pt'] if plain else STYLE['label']['pt'],
                     x + STYLE['output']['label_gap'], y, 'left')
      if d.get('takes'):                         # the bits it takes from its wire
        pen.texts.append((n, pen.rich([(d['takes'], 1, 0)], STYLE[plain]['net_pt'], x - STYLE[plain]['net_gap'] - STYLE['arrow']['length'] / 2, y - STYLE[plain]['net_up'], 'right')))
      pen.handles.append((n, (x - STYLE['arrow']['length'], box[1], box[2], box[3])))
    elif t == 'block':
      pen.block(*d['box'])
      lx, ly = (d['label_at'][0] * fig.g, d['label_at'][1] * fig.g) if d.get('label_at') else (x, y)
      pen.rich(markup(d['label']) if not d.get('style') else [(d['label'], 1, 0)], look(d, 'block')['pt'], lx, ly)
      if d.get('name'):                          # the instance's name, above its box
        pen.rich([(d['name'], 1, 0)], look(d, 'block')['name_pt'], x, d['box'][1] - look(d, 'block')['name_up'])
  for n, d in fig.pins.items():                  # pin labels, inside the block beside the pin
    s = look(fig.nodes[d['block']], 'block')
    if d['takes']:                               # the bits on its wire, or taken from it, outside the block
      left = d['side'] == 'left'
      pen.texts.append((n, pen.rich([(d['takes'], 1, 0)], s['net_pt'], d['xy'][0] + (-1 if left else 1) * s['net_gap'], d['xy'][1] - (0 if d['level'] else s['net_up']),
                                    'right' if left else 'left')))
    if not d['label']:
      continue
    x, y = d['xy']
    run = markup(d['label'])
    if d['side'] == 'left':
      box = pen.rich(run, s['pin_pt'], x + s['pin_gap'], y, 'left')
    elif d['side'] == 'right':
      box = pen.rich(run, s['pin_pt'], x - s['pin_gap'], y, 'right')
    else:
      box = pen.rich(run, s['pin_pt'], x, y + (s['pin_in'] if d['side'] == 'top' else -s['pin_in']))
    pen.texts.append((n, box))
  if fig.f.get('values'):
    values_block(pen, fig)
  if fig.f.get('table'):
    table(pen, fig)
  for note in fig.f.get('notes', []):          # text lines (markup), left-aligned from `at`
    ns = STYLE['notes']
    x, y = note['at'][0] * fig.g, note['at'][1] * fig.g
    for i, t in enumerate(note['lines']):
      pen.rich(markup(t), ns['pt'], x, y + i * ns['spacing'] * ns['pt'] / PT, 'left')
  return pen


def values_block(pen, fig):
  """'k1 = 1/4' lines, the coefficient values as fractions, centred on figure.values."""
  s = STYLE['values']
  lines = [f"{k} = {Fraction(v['value']).limit_denominator(1 << 20)}" for k, v in fig.arch['coeffs'].items()]
  ctx = pen.ctx
  ctx.set_font_size(s['pt'] / PT)
  wmax = max(ctx.text_extents(t).width for t in lines)
  cx, cy = fig.f['values'][0] * fig.g, fig.f['values'][1] * fig.g
  pitch = s['spacing'] * s['pt'] / PT
  y0 = cy - pitch * (len(lines) - 1) / 2
  for i, t in enumerate(lines):
    pen.rich([(t, 1, 0)], s['pt'], cx - wmax / 2, y0 + i * pitch, 'left', record=False)   # recorded as one block
  pen.drawn.append(('values', (cx, cy), '|'.join(lines)))


def shift_text(v, shift):
  """A table value: 0, 1, -1, or a power of two written as a shift (1<<4, -1<<2) when `shift`."""
  m = abs(v)
  s = f"1<<{m.bit_length() - 1}" if shift and m > 1 and m & (m - 1) == 0 else str(m)
  return ('−' if v < 0 else '') + s


def table(pen, fig):
  """figure.table: a table of the decode rows selected by `where`, one column per `columns` entry (head: markup,
  expr: Python expression of the decode symbols, shift: write powers of two as 1<<k), top-left corner at `at`.
  Generated from `decode`, so it says what --check proved."""
  t, s, c = fig.f['table'], STYLE['table'], pen.ctx
  dec = fig.arch['decode']
  env = ENV
  rows = [dict(zip(dec['symbols'], r)) for r in decode_rows(dec)]
  rows = [r for r in rows if eval(t.get('where', 'True'), env, dict(r))]
  cells = [[markup(col['head']) for col in t['columns']]]
  for r in rows:
    vals = [eval(col['expr'], env, dict(r)) for col in t['columns']]       # a str is markup, a number a value
    cells.append([markup(v) if isinstance(v, str) else [(shift_text(v, col.get('shift')), 1, 0)]
                  for v, col in zip(vals, t['columns'])])

  def width(runs):
    w = 0.0
    for txt, k, _ in runs:
      c.set_font_size(s['pt'] / PT * k)
      w += c.text_extents(txt).x_advance
    return w
  ws = [max(width(row[j]) for row in cells) + 2 * s['pad'] for j in range(len(t['columns']))]
  x0, y0 = t['at'][0] * fig.g, t['at'][1] * fig.g
  for i, row in enumerate(cells):
    x = x0
    for j, runs in enumerate(row):
      pen.rich(runs, s['pt'], x + ws[j] / 2, y0 + (i + 0.5) * s['row'])
      x += ws[j]
  W = sum(ws)
  pen.colour(STYLE['line_rgb'])
  for y, lw in ((y0, s['rule']), (y0 + s['row'], s['head_rule']), (y0 + len(cells) * s['row'], s['rule'])):
    c.set_line_width(lw); c.move_to(x0, y); c.line_to(x0 + W, y); c.stroke()


def page(fig):
  """(pen, x, y, W, H) in points: the page that holds the drawing's ink plus the margin; (x, y) is its upper left corner in the drawing."""
  rec = cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None)   # unbounded; records in points
  ctx = cairo.Context(rec); ctx.scale(PT, PT)
  pen = draw(ctx, fig)
  x, y, w, h = rec.ink_extents()                                  # bounding box of everything drawn, points
  m = STYLE['margin'] * PT
  return pen, x - m, y - m, w + 2 * m, h + 2 * m


def render(fig, out):
  """The figure as out.pdf, out.svg and out.png, cropped to its ink plus the margin."""
  pen, x, y, W, H = page(fig)
  out.parent.mkdir(parents=True, exist_ok=True)

  def on(surface, k=1.0):
    c = cairo.Context(surface)
    c.scale(k, k)
    if STYLE.get('background'):                 # fill the page first, else it stays transparent
      c.set_source_rgb(*STYLE['background']); c.paint()
    c.translate(-x, -y); c.scale(PT, PT)
    draw(c, fig)
    return c

  for ext, Surf in (('.pdf', cairo.PDFSurface), ('.svg', cairo.SVGSurface)):
    s = Surf(str(out.with_suffix(ext)), W, H)
    if ext == '.pdf':                           # a fixed date: the PDF (tracked in git) changes only with the drawing
      s.set_metadata(cairo.PDFMetadata.CREATE_DATE, '2026-01-01T00:00:00')
    on(s)
    s.finish()
  k = min(STYLE['png_dpi'] / 72, STYLE['png_most'] / max(W, H))
  img = cairo.ImageSurface(cairo.FORMAT_ARGB32, math.ceil(W * k), math.ceil(H * k))
  on(img, k)
  img.write_to_png(str(out.with_suffix('.png')))
  if fig.f.get('doc_png'):                      # a copy for a Markdown document (docs/figures/ is in git)
    img.write_to_png(str(ROOT / fig.f['doc_png']))
  print(f"sfg_draw: {out}.pdf, .svg, .png ({W / PT:.2f} x {H / PT:.2f} cm)")
  return pen


# ── check 1: the figure computes the same filter as `operations` ──────────────────────────────────────────────────
def check(fig):
  import sympy as sp
  arch = fig.arch
  zi = sp.Symbol('zi')                                            # z^-1
  k = {n: sp.sympify(c['expr']) if c.get('expr') else sp.Symbol(n) for n, c in arch['coeffs'].items()}   # expr: e.g. d/256
  # the figure: each node's (and block pin's) value from its incoming branches; a block's output pin is its `expr`
  # of the block's input pins
  pts = fig.points
  V = {n: sp.Symbol('v_' + n) for n in pts}
  inc = defaultdict(list)
  for b in fig.branches:
    inc[b['to']].append(b)
  eqs = []
  for n, d in pts.items():
    if d['type'] == 'input':
      continue
    if d['type'] == 'pin' and d['out']:
      blk = fig.nodes[d['block']]
      ports = {p: sp.Symbol(p) for p in blk['ports']}
      e = sp.sympify(str(blk['expr'][d['port']]), locals=ports)
      eqs.append(V[n] - e.subs({ports[p]: V[f"{d['block']}.{p}"] for p in blk['ports'] if p not in blk['expr']},
                               simultaneous=True))
      continue
    terms = [(-1 if b.get('sign') == '-' else 1) * (k[b['gain']] if b.get('gain') else 1) * V[b['from']] for b in inc[n]]
    s = sum(terms)
    if d['type'] == 'mult':                                       # product: a signal times a control input
      if len(terms) != 2:
        sys.exit(f'sfg_draw --check: multiplier {n} has {len(terms)} inputs, not 2')
      s = terms[0] * terms[1]
    if d['type'] == 'delay':
      if len(inc[n]) != 1:
        sys.exit(f'sfg_draw --check: delay {n} has {len(inc[n])} inputs, not 1')
      s = zi * s
    elif d['type'] in ('dot', 'output', 'pin') and len(inc[n]) != 1:
      sys.exit(f"sfg_draw --check: {d['type']} {n} has {len(inc[n])} inputs, not 1")
    eqs.append(V[n] - s)
  inp_all = [n for n, d in pts.items() if d['type'] == 'input']
  ctl = {V[n]: sp.Symbol(pts[n]['symbol']) for n in inp_all if pts[n].get('symbol')}   # control input, e.g. d
  eqs = [e.subs(ctl) for e in eqs]
  sol_f = sp.solve(eqs, [V[n] for n in pts if n not in inp_all], dict=True)[0]
  inp = [n for n in inp_all if not pts[n].get('symbol')]
  sol_f.update({V[n]: V[n] for n in inp})
  # decode: rows of values of symbols (e.g. d and the decoder's outputs); a difference must vanish in every row
  dec = arch.get('decode')
  rows = decode_rows(dec) if dec else []
  dsyms = [sp.Symbol(k) for k in dec['symbols']] if dec else []

  def zero(e):
    """e == 0 in every decode row, exactly: e's numerator is a polynomial in the other symbols (nets, controls) whose
    coefficients, integer polynomials in the decode symbols, are evaluated in Python integers row by row."""
    if not rows:
      return sp.simplify(e) == 0
    num, _ = sp.fraction(sp.together(sp.sympify(e)))
    num = sp.expand(num)
    others = sorted(num.free_symbols - set(dsyms), key=str)
    coeffs = sp.Poly(num, *others).coeffs() if others else [num]
    fs = [sp.lambdify(dsyms, c, modules=[{}]) for c in coeffs]
    return all(f(*r) == 0 for r in rows for f in fs)
  # the hardware: registers R = z^-1 * d, operations in order
  N = {i['name']: sp.Symbol('net_' + i['name']) for i in arch['inputs']}
  R = {r: sp.Symbol('reg_' + r) for r in arch['registers']}
  N.update(R)
  for op in arch['operations']:
    if op['op'] == 'coef':
      N[op['out']] = k[op['coeff']] * N[op['in']]
    elif op['op'] == 'csa':                                          # sum + carry: keep the total in `sum`
      N[op['out'][0]] = sum(N[p] for p in op['plus']) - sum(N[m] for m in op.get('minus', []))
      N[op['out'][1]] = 0
    elif op['op'] == 'cpa':
      N[op['out']] = N[op['in'][0]] + N[op['in'][1]]
  sol_h = sp.solve([R[r] - zi * N[d['d']] for r, d in arch['registers'].items()], list(R.values()), dict=True)[0] \
      if R else {}                                                 # a combinational block has no registers
  for o in arch['outputs']:
    N[o['name']] = N[o['from']]

  def hw(net):
    return sp.sympify(N[net]).subs(sol_h)

  # each figure input is the hardware input net it names; with several inputs the block must be linear, and both
  # sides are compared as one expression in the inputs (the transfer function from each is its coefficient)
  if sorted(pts[n]['net'] for n in inp) != sorted(i['name'] for i in arch['inputs']):
    sys.exit('sfg_draw --check: the figure\'s inputs (net:) must be the YAML\'s inputs')
  to_hw = {V[n]: N[pts[n]['net']] for n in inp}
  hins = [N[pts[n]['net']] for n in inp]
  bad = 0
  for n, d in pts.items():
    if not d.get('net') or d['type'] == 'input':
      continue
    hf = sp.sympify(sol_f[V[n]]).subs(to_hw)
    hh = sp.sympify(hw(d['net']))
    same = zero(hf - hh)
    bad += not same
    shown = sp.factor(hh / hins[0]) if len(hins) == 1 else sp.collect(sp.expand(hh), hins)
    name = f"{d['net']}/{pts[inp[0]]['net']}" if len(hins) == 1 else d['net']
    print(f"  {n} = {d['net']}: {'same' if same else 'DIFFERENT'}  {name} = {shown}")
    if rows:
      print(f"    figure: {d['net']} = {sp.collect(sp.expand(hf), hins)}")
  # function: each output net against a stated formula (input names and decode symbols), e.g. the whole stage
  names = {i['name']: N[i['name']] for i in arch['inputs']}
  names.update({str(k): k for k in dsyms})
  names.update({str(k): k for c in k.values() for k in sp.sympify(c).free_symbols if str(k) not in names})
  for net, e in arch.get('function', {}).items():
    same = zero(sp.sympify(hw(net)) - sp.sympify(str(e), locals=names))
    bad += not same
    print(f"  {net} = {e}: {'same' if same else 'DIFFERENT'}")
  how = f"in each of the {len(rows)} rows of decode, exactly" if rows else 'coefficients as symbols'
  print(f"sfg_draw --check: {'0 differences' if not bad else f'{bad} DIFFERENT'} (figure vs operations"
        f"{' and function' if arch.get('function') else ''}, as expressions in "
        f"{', '.join(pts[n]['net'] for n in inp)}, {how})")
  return bad == 0


def decode_rows(dec):
  """The decode table as tuples of ints in the order of `symbols`: `rows` as written, or generated: every combination
  of `over` (symbol: [first, last]) with the other symbols from `define` (Python expressions; bit(v, k) = bit k of v
  in two's complement, 0 for k < 0)."""
  if 'rows' in dec:
    return [tuple(r) for r in dec['rows']]
  import itertools
  env = ENV
  names = list(dec['over'])
  rows = []
  for vals in itertools.product(*[range(a, b + 1) for a, b in dec['over'].values()]):
    v = dict(zip(names, vals))
    for k, e in dec.get('define', {}).items():
      v[k] = eval(e, env, dict(v))
    rows.append(tuple(v[k] for k in dec['symbols']))
  return rows


# ── check 2: positions against the hand drawing (.odg) ────────────────────────────────────────────────────────────
NS = {'draw': 'urn:oasis:names:tc:opendocument:xmlns:drawing:1.0',
      'svg': 'urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0',
      'style': 'urn:oasis:names:tc:opendocument:xmlns:style:1.0',
      'text': 'urn:oasis:names:tc:opendocument:xmlns:text:1.0'}


def q(ns, tag):
  return f'{{{NS[ns]}}}{tag}'


def read_odg(path):
  """The hand drawing's elements as the Pen records them: adder, delay, minus, dot, input, arrow, wire, text."""
  root = ET.fromstring(zipfile.ZipFile(path).read('content.xml'))
  cm = lambda e, a: float(e.get(q('svg', a), '0cm').replace('cm', ''))
  marks = {}
  for st in root.iter(q('style', 'style')):
    gp = st.find(q('style', 'graphic-properties'))
    if gp is not None:
      marks[st.get(q('style', 'name'))] = (gp.get(q('draw', 'marker-start')) or '', gp.get(q('draw', 'marker-end')) or '',
                                           cm(gp, 'stroke-width'))
  els, plus = [], []
  for e in root.iter():
    tag = e.tag.split('}')[1]
    ms, me, sw = marks.get(e.get(q('draw', 'style-name')), ('', '', 0))
    if tag == 'line':
      p, r = (cm(e, 'x1'), cm(e, 'y1')), (cm(e, 'x2'), cm(e, 'y2'))
      if abs(sw - STYLE['adder']['plus_stroke']) < 1e-6 and math.dist(p, r) < 0.3:
        plus.append(p)                                              # the "+" strokes inside an adder
        continue
      if abs(sw - STYLE['minus']['stroke']) < 1e-6 or (p[1] == r[1] and math.dist(p, r) < 0.4 and not me):
        els.append(('minus', ((p[0] + r[0]) / 2, (p[1] + r[1]) / 2)))
        continue
      if ms.startswith('Circle') and ms != 'Circle':               # the input's open circle covers the line's start:
        u = unit(p, r); rad = STYLE['input']['diameter'] / 2      # the visible line starts at its outline
        els.append(('wire', [(p[0] + u[0] * rad, p[1] + u[1] * rad), r]))
      else:
        els.append(('wire', [p, r]))
      if ms == 'Circle':
        els.append(('dot', p))
      elif ms.startswith('Circle'):
        els.append(('input', p))
      if me == 'Triangle':
        els.append(('arrow', r))
    elif tag == 'custom-shape':
      g = e.find(q('draw', 'enhanced-geometry'))
      kind = {'ellipse': 'adder', 'rectangle': 'delay'}[g.get(q('draw', 'type'))]
      els.append((kind, (cm(e, 'x') + cm(e, 'width') / 2, cm(e, 'y') + cm(e, 'height') / 2)))
    elif tag == 'frame':
      lines = ['' .join(p.itertext()).strip() for p in e.iter(q('text', 'p'))]
      lines = [t for t in lines if t]
      c = (cm(e, 'x') + cm(e, 'width') / 2, cm(e, 'y') + cm(e, 'height') / 2)
      els.append(('values', c, '|'.join(lines)) if len(lines) > 1 else ('text', c, lines[0] if lines else ''))
  return els


def seg_dist(p, a, b):
  ax, ay, bx, by = *a, *b
  L = (bx - ax) ** 2 + (by - ay) ** 2
  t = 0 if L == 0 else max(0, min(1, ((p[0] - ax) * (bx - ax) + (p[1] - ay) * (by - ay)) / L))
  return math.dist(p, (ax + t * (bx - ax), ay + t * (by - ay)))


def wire_points(wires, step=0.05):
  for w in wires:
    for a, b in zip(w, w[1:]):
      n = max(1, int(math.dist(a, b) / step))
      for i in range(n + 1):
        yield (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n), (a, b)


def compare(drawn, odg_path, tol):
  """Largest distance of each kind of element between the hand drawing and ours; True when all within tol."""
  hand = read_odg(odg_path)
  ok, rows = True, []
  for kind in ('adder', 'delay', 'dot', 'input', 'arrow', 'minus', 'text', 'values'):
    H = [e for e in hand if e[0] == kind]
    M = [e for e in drawn if e[0] == kind]
    worst, where, miss = 0.0, '', []
    pool = list(M)
    for h in H:
      cands = [m for m in pool if kind not in ('text',) or m[2] == h[2]]
      if not cands:
        miss.append(f"hand {h[2] if len(h) > 2 else ''}@({h[1][0]:.2f},{h[1][1]:.2f})")
        continue
      m = min(cands, key=lambda m: math.dist(m[1], h[1]))
      pool.remove(m)
      d = math.dist(m[1], h[1])
      if d > worst:
        worst, where = d, f"{h[2] if len(h) > 2 else kind} at ({h[1][0]:.3f}, {h[1][1]:.3f})"
    miss += [f"ours {m[2] if len(m) > 2 else ''}@({m[1][0]:.2f},{m[1][1]:.2f})" for m in pool]
    good = worst <= tol and not miss
    ok &= good
    rows.append((kind, len(H), len(M), worst, where, miss))
  # wires: every point of a hand wire near one of ours, and the reverse
  hw_ = [e[1] for e in hand if e[0] == 'wire']
  mw = [e[1] for e in drawn if e[0] == 'wire']
  segs = lambda ws: [(a, b) for w in ws for a, b in zip(w, w[1:])]
  far = lambda pts, S: max(((min(seg_dist(p, a, b) for a, b in S), p) for p, _ in pts), key=lambda t: t[0])
  d1, p1 = far(wire_points(hw_), segs(mw))
  d2, p2 = far(wire_points(mw), segs(hw_))
  ok &= max(d1, d2) <= tol
  rows.append(('wire', len(hw_), len(mw), max(d1, d2), f"near ({(p1 if d1 >= d2 else p2)[0]:.3f}, "
               f"{(p1 if d1 >= d2 else p2)[1]:.3f}) {'hand' if d1 >= d2 else 'ours'} wire", []))
  print(f'sfg_draw --compare {odg_path} (tolerance {tol} cm):')
  print(f"  {'element':8} {'hand':>4} {'ours':>4}  largest distance (cm)")
  for kind, nh, nm, worst, where, miss in rows:
    flag = '' if worst <= tol and not miss else '  OVER' if worst > tol else ''
    print(f'  {kind:8} {nh:4} {nm:4}  {worst:.3f} {where}{flag}')
    for x in miss:
      print(f'           unmatched: {x}')
  print(f"sfg_draw --compare: {'all within' if ok else 'NOT all within'} {tol} cm")
  return ok


def overlay(fig, pdf, out):
  """The hand PDF as an image with our figure drawn over it in red, at the hand drawing's own coordinates."""
  dpi = 100
  base = out.parent / (out.name + '_hand')
  subprocess.run(['pdftoppm', '-png', '-r', str(dpi), '-singlefile', str(pdf), str(base)], check=True)
  img = cairo.ImageSurface.create_from_png(str(base) + '.png')
  c = cairo.Context(img)
  c.scale(dpi / 2.54, dpi / 2.54)
  c.push_group()                               # draw ours into a group (an off-screen pattern) ...
  draw(c, fig)
  ours = c.pop_group()
  c.set_source_rgba(1, 0, 0, 0.6)              # ... and paint red, 60 % opaque, wherever it has ink
  c.mask(ours)
  path = Path(str(out) + '_overlay.png')
  img.write_to_png(str(path))
  print(f'sfg_draw: overlay {path} (hand drawing {pdf} in black, ours over it in red)')


def main():
  ap = argparse.ArgumentParser(description='Signal-flow-graph figure of a DSP block YAML (figure: section).')
  ap.add_argument('yaml')
  ap.add_argument('--check', action='store_true', help='the figure computes the same filter as `operations`')
  ap.add_argument('--compare', metavar='ODG', help='positions against a hand drawing (.odg); overlay with its .pdf')
  ap.add_argument('--tol', type=float, default=0.125, help='largest distance allowed by --compare, cm')
  a = ap.parse_args()
  arch = yaml.safe_load((ROOT / a.yaml).read_text() if not Path(a.yaml).is_absolute() else Path(a.yaml).read_text())
  if 'figure' not in arch:
    sys.exit(f'sfg_draw: {a.yaml} has no figure: section')
  if arch.get('edits'):                        # the designer's changes, made with tools/sfg_edit.py
    sys.path.insert(0, str(ROOT / 'lib'))
    import sfg_edits
    arch, unused = sfg_edits.applied(arch)
    for k in unused:
      print(f'sfg_draw: edit of {k}: not in the figure any more; kept, not used')
  if arch.get('decode_from'):                  # a table figure takes the decode of the figure it explains
    arch['decode'] = yaml.safe_load((ROOT / arch['decode_from']).read_text())['decode']
  fig = Fig(arch)
  out = ROOT / fig.f['out']
  pen = render(fig, out)
  ok = True
  if a.check and (arch.get('netlist') or 'instances' in arch):   # drawn from a Struct netlist: against its simulation
    sys.path.insert(0, str(ROOT / 'lib'))
    import sfg_graph
    from arch_netlist import Struct
    ok &= sfg_graph.check(arch, Struct(ROOT / arch.get('netlist', a.yaml)))[0] == 0
  elif a.check and not arch.get('operations'):
    tbl = fig.f.get('table', {})
    if tbl.get('assert'):                      # relations that must hold in every decode row (e.g. gates vs digit)
      env = ENV
      rows = [dict(zip(arch['decode']['symbols'], r)) for r in decode_rows(arch['decode'])]
      bad = [(e, r) for e in tbl['assert'] for r in rows if not eval(e, env, dict(r))]
      for e, r in bad[:10]:
        print(f'  DIFFERENT: {e} fails at {r}')
      print(f"sfg_draw --check: {'0 differences' if not bad else f'{len(bad)} DIFFERENT'} "
            f"({len(tbl['assert'])} relations in each of the {len(rows)} rows of decode)")
      ok &= not bad
    else:
      print(f"sfg_draw --check: nothing to check (no operations); the table is generated from the decode of "
            f"{arch.get('decode_from', a.yaml)}, which that figure's --check proves")
  elif a.check:
    ok &= check(fig)
  if a.compare:
    ok &= compare(pen.drawn, a.compare, a.tol)
    pdf = Path(a.compare).with_suffix('.pdf')
    if pdf.exists():
      overlay(fig, pdf, out)
  sys.exit(0 if ok else 1)


if __name__ == '__main__':
  main()
