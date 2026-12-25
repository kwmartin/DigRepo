#!/usr/bin/env python3
"""Generate an xschem schematic and symbol for a DSP block from its architecture YAML.

  vy tools/dsp_schematic.py dsp/filter_3e.yml --dry-run          # placement, nets, crossings
  vy tools/dsp_schematic.py dsp/filter_3e.yml --out <dir>        # writes <dir>/sch, <dir>/sym
  vy tools/dsp_schematic.py dsp/filter_3e.yml --groups 1 --name FILTER_3E_ROW1 --out <dir>

Rules: CarrySave doc/dsp_generate.md (read it before changing any schematic or symbol): items 6-8, 9 (symbol),
10 (layout), 11 (test benches), 12 (changing a cell), 13 (checking a drawing); plan
~/.claude/plans/dsp-filter3e-schematic.md.
Layout numbers and text templates: tools/dsp_schematic.yml.
--groups keeps only the operations and registers whose name ends in those digits; a net used but
not driven inside becomes an input pin, and the kept registers become outputs.
"""
import argparse
import re
import sys
from pathlib import Path
from string import Template

import yaml

from sch_labels import compact_label   # noqa: E402  (doc/dsp_generate.md item 16)

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
HERE = Path(__file__).resolve().parent
SUPPLY = 'VDD,VSS'
TEXT_SCALE = 0.083                     # symbol units per pixel of Sans at size 100, text size 0.2


def bus(name):
  """'A[23:0]' -> ('A', 24); 'CI' -> ('CI', 1)."""
  m = re.fullmatch(r'(\w+)\[(\d+):(\d+)\]', name)
  return (m[1], int(m[2]) - int(m[3]) + 1) if m else (name, 1)


def digit(name):
  """Trailing digits of a name ('R12' -> '12'), '' if none: the register group of an operation or register."""
  m = re.search(r'(\d+)$', name)
  return m[1] if m else ''


def parse_sym(path):
  """Pins of a .sym: name, dir, x, y (box centre), sim_pinnumber."""
  pins = []
  for ln in Path(path).read_text().splitlines():
    m = re.match(r'B 5 (\S+) (\S+) (\S+) (\S+) \{(.*)\}', ln)
    if not m:
      continue
    props = dict(re.findall(r'(\w+)=(\S+)', m[5]))
    pins.append({'name': props['name'], 'dir': props['dir'],
                 'num': int(props['sim_pinnumber']),
                 'x': (float(m[1]) + float(m[3])) / 2, 'y': (float(m[2]) + float(m[4])) / 2})
  return sorted(pins, key=lambda p: p['num'])


_FONT = None


def text_w(t, ts):
  """Width in symbol units of text t at xschem text size ts: the Sans font (fc-match) at size 100 gives
  pixels, scaled by text_scale (0.083 at ts 0.2, measured on 5 labels rendered by xschem, 2026-11-27)."""
  global _FONT
  if not t:
    return 0.0
  if _FONT is None:
    import subprocess
    from PIL import ImageFont
    _FONT = ImageFont.truetype(subprocess.run(['fc-match', '-f', '%{file}', 'Sans'], capture_output=True,
                                              text=True, check=True).stdout, 100)
  return _FONT.getlength(t) * TEXT_SCALE * ts / 0.2


def pin_order(ins):
  """Left-column order (designer 2026-11-27): the other inputs as listed, then INIT, then CLK just above
  the VDD,VSS pin."""
  rest = [n for n in ins if n not in ('INIT', 'CLK', SUPPLY)]
  return rest + [n for n in ('INIT', 'CLK') if n in ins] + ([SUPPLY] if SUPPLY in ins else [])


def fmt(v):
  """A coordinate or size as text: no '.0' on whole numbers."""
  return str(int(v)) if float(v).is_integer() else str(v)


class Gen:
  def __init__(self, arch_path, lay, groups=None, name=None):
    """Read the DSP YAML and the layout (dsp_schematic.yml), keep only --groups if given, read every cell's .sym
    and check its pins against the YAML."""
    self.src = arch_path
    self.arch = yaml.safe_load(Path(arch_path).read_text())
    self.lay = lay
    self.T = lay['templates']
    self.W = self.arch['block']['width']
    self.name = name or self.arch['block']['name']
    self.lines, self.nlab, self.segs = [], 0, []
    self.syms = {c: parse_sym(Path(lay['std28_lib']) / p) for c, p in lay['cell_paths'].items()}
    self.check_pins()
    self.select(groups)
    self.name_nets()

  # ---- the architecture -------------------------------------------------------------------
  def check_pins(self):
    """Stop if a cell's pins in its placed .sym (name, ' out' for outputs, in order) differ from `cells.<cell>.pins`
    in the YAML."""
    for cell, d in self.arch['cells'].items():
      got = [p['name'] + (' out' if p['dir'] == 'out' else '') for p in self.syms[cell]]
      if got != d['pins']:
        sys.exit(f'{cell}: YAML pins {d["pins"]} != .sym pins {got}')

  def select(self, groups):
    """Keep the operations and registers whose name ends in one of `groups`; a net used but not driven inside
    becomes an input pin, and the kept registers become outputs."""
    a = self.arch
    regs = list(a['registers'])
    ops = [o for o in a['operations'] if o['op'] != 'coef']
    self.coef = {o['out']: o for o in a['operations'] if o['op'] == 'coef'}
    if groups:
      regs = [r for r in regs if digit(r) in groups]
      ops = [o for o in ops if digit(o['name']) in groups]
    # one row: for each register, its operations (same digit), then the register
    self.blocks = []
    for r in regs:
      for o in ops:
        if digit(o['name']) == digit(r):
          self.blocks.append(('op', o))
      self.blocks.append(('reg', r))
    left = [o['name'] for o in ops if not any(b[1] is o for b in self.blocks)]
    if left:
      sys.exit(f'operations not grouped with a register: {left}')
    self.regs = regs
    if groups:
      self.outputs = [{'name': r, 'from': r} for r in regs]
    else:
      self.outputs = a['outputs']

  def name_nets(self):
    """YAML net -> schematic bus name and width; driven nets only."""
    W, n = self.W, {}
    for i in self.arch['inputs']:
      n[i['name']] = (i['name'], i['width'])
    outname = {o['from']: o['name'] for o in self.outputs}
    for r in self.regs:
      n[r] = (outname.get(r, r), W)
    for kind, b in self.blocks:
      if kind == 'op':
        d = digit(b['name'])
        if b['op'] == 'csa':
          n[b['out'][0]] = (f'SUM{d}', W + 1)
          n[b['out'][1]] = (f'CRY{d}', W + 1)
        else:
          n[b['out']] = (f'S{d}', W)
    self.driven = dict(n)
    # nets used but not driven (only with --groups): become input pins
    self.extra_in = []
    for kind, b in self.blocks:
      for src in self.uses(kind, b):
        src = self.coef[src]['in'] if src in self.coef else src
        if src not in n:
          n[src] = (src, W)
          self.extra_in.append(src)
    self.net = n
    self.bufs = []                       # coef sources, in order of first use
    for kind, b in self.blocks:
      for s in self.uses(kind, b):
        if s in self.coef and self.coef[s]['in'] not in self.bufs:
          self.bufs.append(self.coef[s]['in'])

  def uses(self, kind, b):
    """Nets a block reads: a register its D input; an operation its plus, minus or other operands."""
    if kind == 'reg':
      return [self.arch['registers'][b]['d']]
    if b['op'] == 'csa':
      return b['plus'] + b['minus']
    return b['in']

  # ---- pin connections --------------------------------------------------------------------
  def expr(self, src, width):
    """Label text for the input `src` on a pin of `width` bits."""
    if src in self.coef:
      c = self.coef[src]
      s = self.arch['coeffs'][c['coeff']]['shift']
      base, w = self.net[c['in']]
      return compact_label(','.join([f'{c["in"]}B'] * s + [f'{base}[{w - 1}:{s}]']))
    base, w = self.net[src]
    return base if width == 1 else f'{base}[{width - 1}:0]'

  def connect(self, kind, b):
    """{pin name: (label text, yaml source net or None)} for one block."""
    W, Z = self.W, self.lay['tie_net']
    if kind == 'reg':
      reg = self.arch['registers'][b]
      if reg['init_value'] != 0:
        sys.exit(f'{b}: init_value {reg["init_value"]}: only 0 (tie low) is supported')
      d = digit(b)
      base = self.net[b][0]
      return {'CLK': ('CLK', None), 'INIT': ('INIT', None),
              'IN_[23:0]': (self.expr(reg['d'], W), reg['d']),
              'QN[23:0]': (f'QN{d}[{W - 1}:0]', None), 'QP[23:0]': (f'{base}[{W - 1}:0]', b),
              'SET_[23:0]': (f'{Z}[{W - 1}:0]', None), SUPPLY: (SUPPLY, None)}
    d = digit(b['name'])
    if b['op'] == 'csa':
      third = b['minus'][0] if b['cell'] == 'CSA24_A2S1' else b['plus'][2]
      a, bb = b['plus'][0], b['plus'][1]
      s, c = b['out']
      return {'A[23:0]': (self.expr(a, W), a), 'B[23:0]': (self.expr(bb, W), bb),
              'C[23:0]': (self.expr(third, W), third),
              'SUM[24:0]': (f'SUM{d}[{W}:0]', s), 'CRY[24:0]': (f'CRY{d}[{W}:0]', c),
              SUPPLY: (SUPPLY, None)}
    a, bb = b['in']
    return {'A[23:0]': (self.expr(a, W), a), 'B[23:0]': (self.expr(bb, W), bb),
            'CI': (f'{Z}[0]', None), 'CO': (f'CO{d}', None), 'G': (f'G{d}', None),
            'P': (f'P{d}', None), 'S[23:0]': (f'S{d}[{W - 1}:0]', b['out']),
            SUPPLY: (SUPPLY, None)}

  # ---- drawing ---------------------------------------------------------------------------
  def emit(self, key, **d):
    """Append one schematic line from template `key` (dsp_schematic.yml `templates:`), numbers through fmt()."""
    self.lines.append(setTmplt(self.T[key], {k: fmt(v) if isinstance(v, (int, float)) else v
                                             for k, v in d.items()}))

  def wire(self, x1, y1, x2, y2, lab):
    self.emit('wire', x1=x1, y1=y1, x2=x2, y2=y2, lab=lab)
    self.segs.append((x1, y1, x2, y2, lab))

  def label(self, x, y, lab, flip):
    """Place a net label (lab1_pin.sym; lab_pin2.sym for VDD,VSS) at (x, y)."""
    self.nlab += 1
    sym = 'lab_pin2.sym' if lab == SUPPLY else 'lab1_pin.sym'
    self.emit('lab_pin', sym=sym, x=x, y=y, flip=flip, name=f'g{self.nlab}', lab=lab)

  def stub_label(self, x, y, lab, left):
    """A pin stub (`stub` long, outward from the pin at (x, y)) with the net label at its end
    (doc/dsp_generate.md item 10v: connections are made by labels)."""
    s = self.lay['stub']
    xe = x - s if left else x + s
    self.wire(min(x, xe), y, max(x, xe), y, lab)
    self.label(xe, y, lab, 0 if left else 1)

  def place(self):
    """Positions of the blocks: one row per register group, stacked (`row_pitch`), blocks left to right
    `block_gap` apart; fills self.pos."""
    L = self.lay
    x, row = L['row_x0'], 0
    self.pos = []
    for kind, b in self.blocks:                   # one row per register group, stacked
      cell = self.arch['registers'][b]['cell'] if kind == 'reg' else b['cell']
      pins = self.syms[cell]
      w = max(p['x'] for p in pins)
      self.pos.append({'kind': kind, 'b': b, 'cell': cell, 'x': x, 'row': row, 'w': w,
                       'y': L['row_y0'] + row * L['row_pitch'],
                       'inst': f'REG{digit(b)}' if kind == 'reg' else b['name'].upper(),
                       'pins': pins})   # REGn: an instance may not share its net's name (R1)
      x += w + L['block_gap']
      if kind == 'reg':
        x, row = L['row_x0'], row + 1

  def side_pins(self, blk, left):
    """The pins of a placed block on its left (left=True) or right side."""
    mid = blk['w'] / 2
    return [p for p in blk['pins'] if (p['x'] < mid) == left]

  def routes(self):
    """Nets drawn as wires: an output pin to an input pin of the same full width."""
    drv = {}                                     # yaml net -> (block index, pin)
    for i, blk in enumerate(self.pos):
      for pname, (lab, src) in self.connect(blk['kind'], blk['b']).items():
        p = next(q for q in blk['pins'] if q['name'] == pname)
        if p['dir'] == 'out' and src:
          drv[src] = (i, p)
    out = []
    for j, blk in enumerate(self.pos):
      for pname, (lab, src) in self.connect(blk['kind'], blk['b']).items():
        p = next(q for q in blk['pins'] if q['name'] == pname)
        if p['dir'] != 'in' or src not in drv or src in self.coef:
          continue
        i, q = drv[src]
        if self.pos[i]['row'] != blk['row']:
          continue                                # another row: a label
        if bus(q['name'])[1] != bus(p['name'])[1]:
          continue                                # e.g. SUM[24:0] -> A[23:0]: a label
        tops_in = min(r['y'] for r in self.side_pins(blk, True))
        tops_out = min(r['y'] for r in self.side_pins(self.pos[i], False))
        if j == i + 1:
          out.append(('gap', i, q, j, p, lab))
        elif j < i and p['y'] == tops_in and q['y'] == tops_out:
          out.append(('above', i, q, j, p, lab))   # rule 6iv: from a following block, on top
    return out

  def draw(self):
    """The whole .sch text: title, port column (inputs, VDD,VSS, outputs; item 6vi), blocks, sign buffers and
    tie cells at the top, labels on every pin, routed wires."""
    L, T = self.lay, self.T
    self.place()
    self.lines.append(setTmplt(T['sch_head'], {'src': self.src}).rstrip('\n'))
    self.emit('title', x=L['title_xy'][0], y=L['title_xy'][1], author=L['author'])
    # pins column: inputs, control, VDD,VSS, then outputs (rule 6vi)
    ins = [self.expr(i['name'], i['width']) for i in self.arch['inputs']]
    ins += [f'{n}[{self.W - 1}:0]' for n in self.extra_in]
    ins += [self.arch['control']['clock'], self.arch['control']['init'], SUPPLY]
    ins = pin_order(ins)
    outs = [f'{self.net[o["from"]][0]}[{self.W - 1}:0]' for o in self.outputs]
    y, px, pw = L['pin_y0'], L['pin_x'], L['pin_wire']
    for k, lab in enumerate(ins):
      self.emit('ipin', x=px, y=y, name=f'p{k + 1}', lab=lab)
      self.wire(px, y, px + pw, y, lab)
      self.label(px + pw, y, lab, 1)
      y += L['pin_pitch']
    for k, lab in enumerate(outs):
      self.emit('opin', x=px, y=y, name=f'p{len(ins) + k + 1}', lab=lab)
      self.wire(px - pw, y, px, y, lab)
      self.label(px - pw, y, lab, 0)
      y += L['pin_pitch']
    self.ports = (ins, outs)
    # blocks
    routed_in, routed_out = set(), set()
    rts = self.routes()
    for kind, i, q, j, p, lab in rts:
      routed_in.add((j, p['name']))
      routed_out.add((i, q['name']))
    for i, blk in enumerate(self.pos):
      self.emit('inst', sym=L['cell_paths'][blk['cell']], x=blk['x'], y=blk['y'], name=blk['inst'])
      for pname, (lab, src) in self.connect(blk['kind'], blk['b']).items():
        p = next(q for q in blk['pins'] if q['name'] == pname)
        if (i, pname) in routed_in or (i, pname) in routed_out:
          continue
        self.stub_label(blk['x'] + p['x'], blk['y'] + p['y'], lab, p['x'] < blk['w'] / 2)
    self.draw_routes(rts)
    self.draw_aux()
    return '\n'.join(self.lines) + '\n'

  def draw_routes(self, rts):
    """Draw the routed nets on tracks above the row (below if it avoids crossings; items 6iii-iv), nearest
    pairs first."""
    L = self.lay
    tracks = []                                   # (x1, x2) per track, above
    for kind, i, q, j, p, lab in sorted(rts, key=lambda r: abs(r[3] - r[1])):
      bo, bi = self.pos[i], self.pos[j]
      xo, yo = bo['x'] + q['x'], bo['y'] + q['y']
      xi, yi = bi['x'] + p['x'], bi['y'] + p['y']
      if kind == 'gap':
        xm = round((xo + xi) / 20) * 10
        pts = [(xo, yo), (xm, yo), (xm, yi), (xi, yi)]
        lx, ly = (xm + xi) / 2, yi
      else:
        x1, x2 = xi - L['stub'] - L['route_in'], xo + L['route_out']
        top = bo['y'] + min(p['y'] for b in self.pos if b['row'] == bo['row'] for p in b['pins'])
        k = 0
        while any(not (x2 < a or x1 > b) for a, b in (t for t, kk, r in tracks
                                                     if kk == k and r == bo['row'])):
          k += 1
        tracks.append(((x1, x2), k, bo['row']))
        yt = top - L['track_clear'] - k * L['track_pitch']
        pts = [(xo, yo), (x2, yo), (x2, yt), (x1, yt), (x1, yi), (xi, yi)]
        lx, ly = (x1 + x2) / 2, yt
      for (a, b), (c, d) in zip(pts, pts[1:]):
        self.wire(min(a, c), min(b, d), max(a, c), max(b, d), lab)
      self.nlab += 1
      self.emit('lab_wire', x=round(lx / 10) * 10, y=ly, name=f'l{self.nlab}', lab=lab)

  def draw_aux(self):
    """Sign-bit buffers (one per shifted signal) and the tie-low array."""
    L = self.lay
    x, y = L['aux_x0'], L['aux_y']
    bpins = parse_sym(Path(L['std28_lib']) / L['sign_buffer'])
    for s in self.bufs:
      base, w = self.net[s]
      self.emit('inst', sym=L['sign_buffer'], x=x, y=y, name=f'BUF_{s}')
      con = {'IN': f'{base}[{w - 1}]', 'OUT': f'{s}B', SUPPLY: SUPPLY}
      for p in bpins:
        self.stub_label(x + p['x'], y + p['y'], con[p['name']], p['x'] < 30)
      x += L['aux_gap']
    tpins = parse_sym(Path(L['std28_lib']) / L['tie_low'])
    self.emit('inst', sym=L['tie_low'], x=x, y=y, name=f'TILO[{self.W - 1}:0]')
    con = {'OUT': f'{L["tie_net"]}[{self.W - 1}:0]', SUPPLY: SUPPLY}
    for p in tpins:
      self.stub_label(x + p['x'], y + p['y'], con[p['name']], p['x'] < 30)

  # ---- checks ----------------------------------------------------------------------------
  def check_wires(self):
    """Crossings between different nets; endpoints touching another net (a short)."""
    def on(px, py, s):
      """True if point (px, py) lies on segment s (axis-parallel)."""
      x1, y1, x2, y2, _ = s
      return x1 <= px <= x2 and y1 <= py <= y2
    cross = shorts = 0
    S = self.segs
    for a in range(len(S)):
      for b in range(a + 1, len(S)):
        s, t = S[a], S[b]
        if s[4] == t[4]:
          continue
        for px, py in ((s[0], s[1]), (s[2], s[3])):
          if on(px, py, t):
            shorts += 1
        for px, py in ((t[0], t[1]), (t[2], t[3])):
          if on(px, py, s):
            shorts += 1
        h, v = (s, t) if s[1] == s[3] else (t, s)
        if h[1] == h[3] and v[0] == v[2] and h[0] < v[0] < h[2] and v[1] < h[1] < v[3]:
          cross += 1
    return cross, shorts

  # ---- symbol -----------------------------------------------------------------------------
  def symbol(self):
    """The .sym text (CarrySave doc/dsp_generate.md items 6vii-viii, 7 and 9): box 20g*(n + 1) high, width the
    smallest `width_step` multiple that fits the labels, inputs left in pin_order(), outputs right, VDD,VSS on
    the bottom-left corner, sim_pinnumber from 0, @name and @symname."""
    S, T = self.lay['sym'], self.T
    ins, outs = self.ports
    left = [n for n in ins if n != SUPPLY]
    order = left + outs + [SUPPLY]                # rule 6viii
    out = [setTmplt(T['sym_head'], {'src': self.src, 'circuit': S['circuit'],
                                    'name': self.name, 'lib_dir': self.lay['lib_dir']}).rstrip('\n')]
    # width: no larger than needed (rule 7, designer 2026-11-27): on every row the left and right labels
    # side by side, and on the bottom row the VDD,VSS label and the right-aligned cell name, in width_step steps
    ts, tss, g = S['text_size'], S['supply_text_size'], S['min_text_gap']
    m = 2 * (S['pin_text_in'] - S['stub'])
    rows_w = [text_w(left[k] if k < len(left) else '', ts) + text_w(outs[k] if k < len(outs) else '', ts)
              for k in range(max(len(left), len(outs)))]
    need = max([S['min_width']] + [w + m + g for w in rows_w] +
               [text_w(SUPPLY, tss) + text_w(self.name, S['symname_text_size']) + m + g])
    width = -(-need // S['width_step']) * S['width_step']
    xl, xr = 0, S['left'] + width + S['stub']
    rows = [(n, 'in', xl, S['top'] + S['pitch'] * (k + 1)) for k, n in enumerate(left)]
    rows += [(n, 'out', xr, S['top'] + S['pitch'] * (k + 1)) for k, n in enumerate(outs)]
    # VDD,VSS sits on the box's bottom-left corner; the box is one pitch below the lowest signal pin
    # (height = 20g * (n + 1), n = the longer pin column; designer 2026-11-27)
    ysup = S['top'] + S['pitch'] * (max(len(left), len(outs)) + 1)
    rows.append((SUPPLY, 'in', xl, ysup))
    for n, d, x, y in rows:
      lx = x + S['stub'] if x == xl else x - S['stub']
      tx = x + S['pin_text_in'] if x == xl else x - S['pin_text_in']
      key = 'sym_pin_supply' if n == SUPPLY else 'sym_pin'
      out.append(setTmplt(T[key], {k: fmt(v) if isinstance(v, (int, float)) else v for k, v in dict(
        bx1=x - 2.5, by1=y - 2.5, bx2=x + 2.5, by2=y + 2.5, pin=n, dir=d, num=order.index(n),                     # sim_pinnumber starts at 0 (designer 2026-11-27)
       
        x=x, y=y, lx=lx, tx=tx, tflip=0 if x == xl else 1, ts=S['text_size'],
        tss=S['supply_text_size'], ty=y - S['supply_label_dy'],
        stx=x + S['pin_text_in'] + S['supply_label_dx']).items()}).rstrip('\n'))
    bottom = ysup                                 # signal pins >= 20g from the box edges
    out.append(setTmplt(T['sym_body'], {k: fmt(v) for k, v in dict(
      x1=S['left'], y1=S['top'], x2=S['left'] + width, y2=bottom, nx=S['name_xy'][0],
      ny=S['name_xy'][1], sx=round(S['pin_text_in'] + text_w(SUPPLY, S['supply_text_size']) + S['left'] + width) / 2,
      sy=bottom - S['symname_dy'], tsn=S['symname_text_size'],
      ts=S['text_size']).items()}).rstrip('\n'))
    return '\n'.join(out) + '\n'


def testbench(g, lay):
  """TST_<block>: pins drive the block; OUT_BUS24 records its output on every falling CLK."""
  L, B = lay, lay['testbench']
  t = Gen.__new__(Gen)
  t.lay, t.T, t.src, t.lines, t.nlab, t.segs, t.W = L, L['templates'], g.src, [], 0, [], g.W
  t.name = f'TST_{g.name}'
  ins, outs = g.ports
  rec_out = f'{B["recorder_out"]}[{g.W - 1}:0]'
  t.ports = (ins, outs + [rec_out])
  t.lines.append(setTmplt(t.T['sch_head'], {'src': g.src}).rstrip('\n'))
  t.emit('title', x=L['title_xy'][0], y=L['title_xy'][1], author=L['author'])
  y, px, pw = L['pin_y0'], L['pin_x'], L['pin_wire']
  for k, lab in enumerate(ins):
    t.emit('ipin', x=px, y=y, name=f'p{k + 1}', lab=lab)
    t.wire(px, y, px + pw, y, lab); t.label(px + pw, y, lab, 1); y += L['pin_pitch']
  for k, lab in enumerate(t.ports[1]):
    t.emit('opin', x=px, y=y, name=f'p{len(ins) + k + 1}', lab=lab)
    t.wire(px - pw, y, px, y, lab); t.label(px - pw, y, lab, 0); y += L['pin_pitch']
  dsym = Path(L['std28_lib']) / L['lib_dir'] / 'sym' / f'{g.name}.sym'
  x0, y0 = B['dut_xy']
  t.emit('inst', sym=f'{L["lib_dir"]}/sym/{g.name}.sym', x=x0, y=y0, name='DUT')
  dp = parse_sym(dsym)
  w = max(p['x'] for p in dp)
  for p in dp:                          # pins carry their own names: X[23:0], CLK, ...
    t.stub_label(x0 + p['x'], y0 + p['y'], p['name'], p['x'] < w / 2)
  rp = parse_sym(Path(L['std28_lib']) / B['recorder'])
  x0, y0 = B['recorder_xy']
  t.emit('inst', sym=B['recorder'], x=x0, y=y0, name=B['recorder_name'])
  con = {'BS[23:0]': outs[0], 'DAT_BS[23:0]': rec_out, 'CLK': 'CLK', SUPPLY: SUPPLY}
  w = max(p['x'] for p in rp)
  for p in rp:
    t.stub_label(x0 + p['x'], y0 + p['y'], con[p['name']], p['x'] < w / 2)
  t.lay = dict(L, lib_dir=B['lib_dir'], sym=dict(L['sym'], circuit=B['circuit']))
  arch = g.arch
  spec = setTmplt(B['spec'], dict(tb=t.name, per=B['per'], clk=arch['control']['clock'],
                                  init=arch['control']['init'], x=arch['inputs'][0]['name'],
                                  finish=arch['sim']['cycles'] + 3,
                                  impulse=f"0x{arch['sim']['impulse']:x}"))
  return t, '\n'.join(t.lines) + '\n', t.symbol(), spec


def main():
  """Command line: see the module docstring and SimLib docs/DSP_Schematic.md; a YAML with `instances:` goes
  to struct_schematic.run()."""
  ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
  ap.add_argument('arch')
  ap.add_argument('--out', help='output directory (gets sch/ and sym/)')
  ap.add_argument('--dry-run', action='store_true')
  ap.add_argument('--groups', help='digits of the register groups to keep, e.g. 1 or 1,2')
  ap.add_argument('--name', help='block name (default: block.name in the YAML)')
  ap.add_argument('--testbench', action='store_true', help='also write TST_<name> (km_tb_lib)')
  ap.add_argument('--positions', help='structural cells: take the instance positions from this .sch instead of '
                  'placing, and report its item 15.8 score (with --dry-run: the score only)')
  ap.add_argument('--tb-out', help='output directory of the test bench (gets sch/ and sym/)')
  ap.add_argument('--layout', default=str(HERE / 'dsp_schematic.yml'))
  ap.add_argument('--bench-only', action='store_true',
                  help='structural files: write only the bench TST_<cell> (the cell exists; it is not rewritten)')
  ap.add_argument('--spec-out', help='directory for the bench VerilogSpecs file (default: SimLib '
                  'Testbenches/<TB>/VerilogSpecs; give a scratch directory for trial runs)')
  a = ap.parse_args()
  sys.path.insert(0, str(HERE.parent))
  from lib.folders import local_text              # the folders of a DigRepo clone, if this is one
  lay = yaml.safe_load(local_text(Path(a.layout).read_text()))
  if 'instances' in yaml.safe_load(Path(a.arch).read_text()):   # structural cell file (struct_schematic.py)
    sys.path.insert(0, str(HERE))
    import struct_schematic
    return struct_schematic.run(a, lay, Gen)
  g = Gen(a.arch, lay, a.groups.split(',') if a.groups else None, a.name)
  sch = g.draw()
  sym = g.symbol()
  cross, shorts = g.check_wires()
  print(f'{g.name}: {len(g.pos)} blocks: ' + ' '.join(b['inst'] for b in g.pos))
  print(f'  sign buffers: {", ".join(s + "B" for s in g.bufs)}; ports in: {g.ports[0]}, '
        f'out: {g.ports[1]}')
  print(f'  wires {len(g.segs)}, crossings {cross}, endpoints on another net {shorts}')
  if shorts:
    sys.exit('stop: a wire end touches another net')
  if a.dry_run or not a.out:
    return
  o = Path(a.out)
  (o / 'sch').mkdir(parents=True, exist_ok=True)
  (o / 'sym').mkdir(parents=True, exist_ok=True)
  (o / 'sch' / f'{g.name}.sch').write_text(sch)
  (o / 'sym' / f'{g.name}.sym').write_text(sym)
  print(f'  wrote {o}/sch/{g.name}.sch, {o}/sym/{g.name}.sym')
  if a.testbench:
    t, tsch, tsym, spec = testbench(g, lay)
    o = Path(a.tb_out or o)
    (o / 'sch').mkdir(parents=True, exist_ok=True)
    (o / 'sym').mkdir(parents=True, exist_ok=True)
    (o / 'sch' / f'{t.name}.sch').write_text(tsch)
    (o / 'sym' / f'{t.name}.sym').write_text(tsym)
    print(f'  wrote {o}/sch/{t.name}.sch, {o}/sym/{t.name}.sym')
    sp = (Path(a.spec_out) / f'{t.name}.yml' if a.spec_out else
          HERE.parent / lay['testbench']['spec_dir'] / t.name / 'VerilogSpecs' / f'{t.name}.yml')
    sp.parent.mkdir(parents=True, exist_ok=True)
    sp.write_text(spec)
    print(f'  wrote {sp}')


if __name__ == '__main__':
  main()
