#!/usr/bin/env python3
"""The pin phase (CarrySave docs/procedures/xschem_drawing.md step 0): check and fix, automatically, the pins of a digital
cell's symbol and the port column of its schematic, repair the parents of any symbol pin that moved, and log
every change to logs/sym_pinnumber.log.

  vy tools/sym_pinnumber.py FILE [--check]      (run from the CarrySave root)

FILE is a .sch or a .sym; the other file of the pair is <lib>/sym/X.sym <-> <lib>/sch/X.sch.
--check: report what would change, write nothing.

Rules (designer, 2026-11-28; numbers in tools/sym_pinnumber.yaml):
- Only digital cells: symbols with verilog_netlist=true. Others are skipped (logged).
- Groups, in this order everywhere: inputs (INIT, CLK the last two), inouts, outputs, VDD,VSS.
- Box symbol (one B 4 rectangle, no arcs or polygons): inputs in the left column, inouts then outputs in the
  right column; a pin's group comes from dir=inout, else its side (left = input, right = output), else (top,
  bottom) its dir. Pins 10g outside the box on stubs, first 20g below the top, 20g pitch; box height
  20g*(n + 1); width the smallest 20g multiple fitting the labels; VDD,VSS on the bottom-left corner.
  Shape symbols (gates drawn with arcs or polygons): only dir-based numbering, geometry untouched.
- sim_pinnumber from 0 in group order.
- Schematic: ports in one column at (title_x + 20, title_y + 120), 15g apart, 20g between groups, in the
  symbol's order. Port names must equal the symbol's pin names, else nothing in the pair is changed.
- What is connected to a moved pin or port only through wires and labels moves with it; anything else is
  reconnected by an added wire. Every changed schematic is netlisted by xschem before and after: if any pin's
  nets differ, all files are written back as they were, and a dialog says so.
"""
import argparse, datetime, math, os, re, shutil, subprocess, sys, tempfile
from collections import Counter
from pathlib import Path
from string import Template

import yaml

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT / 'lib'))
from copy_folders import load_cfg, local, xschem_rc           # noqa: E402
CFG = load_cfg(ROOT / 'tools' / 'sym_pinnumber.yaml')
T = CFG['templates']
SUP = CFG['supply']
GROUPS = ['in', 'inout', 'out', 'sup']


def it(key, **d):
  """A change description from sym_pinnumber.yaml `items:` (shown in the dialog and the log)."""
  return setTmplt(CFG['items'][key], d)


def fmt(v):
  """A number as xschem text: no '.0' on whole numbers."""
  v = round(float(v), 4)
  return str(int(v)) if v == int(v) else repr(v)


# ---------------------------------------------------------------- xschem file records

def split_records(text):
  """Top-level records of an xschem file: a tag letter, then fields; braces may span lines (\\{ escapes)."""
  recs, cur, depth, i = [], [], 0, 0
  for line in text.splitlines(keepends=True):
    cur.append(line)
    j = 0
    while j < len(line):
      c = line[j]
      if c == '\\':
        j += 2
        continue
      depth += (c == '{') - (c == '}')
      j += 1
    if depth <= 0:
      recs.append(''.join(cur).rstrip('\n'))
      cur, depth = [], 0
  if cur:
    recs.append(''.join(cur).rstrip('\n'))
  return recs


def tokens(rec):
  """Fields of a record; a {...} group is one token (with its braces)."""
  out, i, n = [], 0, len(rec)
  while i < n:
    if rec[i].isspace():
      i += 1
      continue
    if rec[i] == '{':
      d, j = 0, i
      while j < n:
        if rec[j] == '\\':
          j += 2
          continue
        d += (rec[j] == '{') - (rec[j] == '}')
        j += 1
        if d == 0:
          break
      out.append(rec[i:j])
      i = j
    else:
      j = i
      while j < n and not rec[j].isspace():
        j += 1
      out.append(rec[i:j])
      i = j
  return out


def attrs(tok):
  return dict(re.findall(r'(\w+)=("(?:[^"\\]|\\.)*"|[^\s}]+)', tok))


class Doc:
  """An xschem file as records; records are replaced in place, removed (None) or appended."""
  def __init__(self, path):
    self.path = Path(path)
    self.orig = self.path.read_text()
    self.recs = split_records(self.orig)

  def of(self, tag):
    return [(i, r) for i, r in enumerate(self.recs) if r is not None and r.startswith(tag + ' ')]

  def text(self):
    return '\n'.join(r for r in self.recs if r is not None) + '\n'

  def changed(self):
    return self.text() != self.orig


# ---------------------------------------------------------------- geometry

def rot(r, f, x, y):
  """xschem ROTATION about the origin: flip mirrors x, then r quarter turns."""
  x = -x if f else x
  return [(x, y), (-y, x), (-x, -y), (y, -x)][r % 4]


def on_seg(p, a, b):
  (px, py), (ax, ay), (bx, by) = p, a, b
  if ax == bx:
    return px == ax and min(ay, by) <= py <= max(ay, by)
  if ay == by:
    return py == ay and min(ax, bx) <= px <= max(ax, bx)
  cr = (bx - ax) * (py - ay) - (by - ay) * (px - ax)
  return abs(cr) < 1e-6 and min(ax, bx) <= px <= max(ax, bx) and min(ay, by) <= py <= max(ay, by)


_SYMS = {}


def sym_info(ref, near):
  """Pins (name -> (x, y)) and type of a referenced symbol, resolved like xschem's library path."""
  if ref in _SYMS:
    return _SYMS[ref]
  cands = [Path(ref)] if Path(ref).is_absolute() else \
    [Path(near).parent / ref] + [Path(d) / ref for d in CFG['library_path']]
  p = next((c for c in cands if c.is_file()), None)
  info = {'pins': {}, 'type': None, 'path': p}
  if p:
    for r in split_records(p.read_text(errors='replace')):
      t = tokens(r)
      if r.startswith('B 5 '):
        a = attrs(t[6])
        info['pins'][a.get('name', '?')] = ((float(t[2]) + float(t[4])) / 2, (float(t[3]) + float(t[5])) / 2)
      elif r.startswith('K '):
        info['type'] = attrs(t[1]).get('type')
  _SYMS[ref] = info
  return info


def snapshot(doc):
  """A frozen copy of a Doc's records (same indices), for judging connectivity before any change."""
  s = Doc.__new__(Doc)
  s.path, s.orig, s.recs = doc.path, doc.orig, list(doc.recs)
  return s


class Sch:
  """Connectivity view of a schematic Doc: wires, instances and their pin points."""
  def __init__(self, doc):
    self.doc = doc

  def wires(self):
    out = []
    for i, r in self.doc.of('N'):
      t = tokens(r)
      out.append((i, (float(t[1]), float(t[2])), (float(t[3]), float(t[4])), t[5] if len(t) > 5 else '{}'))
    return out

  def insts(self):
    out = []
    for i, r in self.doc.of('C'):
      t = tokens(r)
      ref = t[1][1:-1]
      x, y, ro, fl = float(t[2]), float(t[3]), int(t[4]), int(t[5])
      info = sym_info(ref, self.doc.path)
      pts = {n: (x + rot(ro, fl, px, py)[0], y + rot(ro, fl, px, py)[1]) for n, (px, py) in info['pins'].items()}
      out.append({'i': i, 'ref': ref, 'x': x, 'y': y, 'rot': ro, 'flip': fl, 'pins': pts,
                  'type': info['type'], 'a': attrs(t[6]) if len(t) > 6 else {}})
    return out

  def component(self, p, skip_inst):
    """Everything joined to point p by wires: (wire indices, [(inst, pin)] touching it), skipping skip_inst."""
    ws = self.wires()
    pts, comp = {p}, set()
    grow = True
    while grow:
      grow = False
      for i, a, b, _ in ws:
        if i in comp:
          continue
        if any(on_seg(q, a, b) for q in pts) or any(on_seg(e, ca, cb) for e in (a, b)
                                                     for j, ca, cb, _ in ws if j in comp):
          comp.add(i)
          pts |= {a, b}
          grow = True
    segs = [(a, b) for i, a, b, _ in ws if i in comp]
    touch = []
    for ins in self.insts():
      if ins['i'] == skip_inst:
        continue
      for n, q in ins['pins'].items():
        if q == p or any(on_seg(q, a, b) for a, b in segs):
          touch.append((ins, n))
    return comp, touch


def move_component(doc, sch, p, delta, skip_inst, lab, k, outward, log):
  """Make whatever was connected at p connect at p + delta. Wires and labels only: moved rigidly.
  Otherwise an orthogonal wire from the new point out to x = outward + k*step, across, and back to p.
  sch is a snapshot of the file before any move, so every connection is judged on the original drawing."""
  dx, dy = delta
  comp, touch = sch.component(p, skip_inst)
  if all(ins['type'] == 'label' for ins, _ in touch):
    for i in comp:
      t = tokens(sch.doc.recs[i])
      doc.recs[i] = ' '.join(['N', fmt(float(t[1]) + dx), fmt(float(t[2]) + dy), fmt(float(t[3]) + dx),
                              fmt(float(t[4]) + dy)] + t[5:])
    for ins, _ in touch:
      t = tokens(doc.recs[ins['i']])
      doc.recs[ins['i']] = ' '.join(t[:2] + [fmt(ins['x'] + dx), fmt(ins['y'] + dy)] + t[4:])
    log(it('moved_rigid', w=len(comp), l=len(touch)), f'{fmt(p[0])},{fmt(p[1])}',
        f'{fmt(p[0] + dx)},{fmt(p[1] + dy)}')
    return
  q = (p[0] + dx, p[1] + dy)
  xo = outward + k * CFG['sch']['route_step']
  path = [q, (xo, q[1]), (xo, p[1]), p]
  for a, b in zip(path, path[1:]):
    if a != b:
      doc.recs.append(setTmplt(T['wire'], dict(x1=fmt(a[0]), y1=fmt(a[1]), x2=fmt(b[0]), y2=fmt(b[1]), lab=lab)))
  log(it('added_wire'), f'{fmt(p[0])},{fmt(p[1])}', f'{fmt(q[0])},{fmt(q[1])}')


# ---------------------------------------------------------------- the symbol

def pin_order(pins):
  """Group order; inside a group top-down (ties left-right); INIT, CLK last among the inputs."""
  out = []
  for g in GROUPS:
    ps = sorted([p for p in pins if p['grp'] == g], key=lambda p: (p['y'], p['x']))
    if g == 'in':
      last = [n for n in CFG['last_inputs'] if any(p['name'] == n for p in ps)]
      ps = [p for p in ps if p['name'] not in last] + [p for n in last for p in ps if p['name'] == n]
    if g == 'sup':
      ps.sort(key=lambda p: (p['name'] != SUP, p['name'] != 'VDD', p['name']))
    out += ps
  return out


def fix_symbol(doc, log):
  """Fix the symbol Doc in place. Returns (pin order by name, {name: (old point, new point)}) or None."""
  S = CFG['sym']
  K = ''.join(r for _, r in doc.of('K'))
  if not re.search(r'(^|\s)verilog_netlist=true', K):
    log(it('skip_digital'), '', '', note=True)
    return None
  pins = []
  for i, r in doc.of('B'):
    t = tokens(r)
    if t[1] != '5':
      continue
    a = attrs(t[6])
    pins.append({'i': i, 'name': a.get('name', '?'), 'dir': a.get('dir', 'in'), 'num': a.get('sim_pinnumber'),
                 'x': (float(t[2]) + float(t[4])) / 2, 'y': (float(t[3]) + float(t[5])) / 2})
  boxes = [(i, r) for i, r in doc.of('B') if tokens(r)[1] == '4']
  shape = len(boxes) != 1 or doc.of('A') or doc.of('P')
  if shape:
    log(it('skip_box'), '', '', note=True)
    return None
  bi, br = boxes[0]
  t = tokens(br)
  x1, x2 = sorted((float(t[2]), float(t[4])))
  y1, y2 = sorted((float(t[3]), float(t[5])))
  for p in pins:
    if p['name'] in (SUP, 'VDD', 'VSS'):
      p['grp'] = 'sup'
    elif p['dir'] == 'inout':
      p['grp'] = 'inout'
    elif p['x'] < x1:
      p['grp'] = 'in'
    elif p['x'] > x2:
      p['grp'] = 'out'
    else:
      p['grp'] = 'out' if p['dir'] == 'out' else 'in'
  order = pin_order(pins)
  moves = {}
  # box symbol: the layout of docs/procedures/xschem_drawing.md 6viii, 7, 9
  sys.path.insert(0, CFG['simlib_tools'])
  from dsp_schematic import text_w
  left = [p for p in order if p['grp'] == 'in' or (p['grp'] == 'sup' and p['name'] != SUP)]
  right = [p for p in order if p['grp'] in ('inout', 'out')]
  sup = [p for p in order if p['name'] == SUP]
  n = max(len(left), len(right), 1)
  ts, tss, g = S['text_size'], S['supply_text_size'], S['min_text_gap']
  m = 2 * (S['pin_text_in'] - S['stub'])
  rows = [text_w(left[k]['name'] if k < len(left) else '', ts) + text_w(right[k]['name'] if k < len(right) else '', ts)
          for k in range(n)]
  cell = doc.path.stem
  need = max([S['min_width']] + [w + m + g for w in rows] +
             [text_w(SUP if sup else '', tss) + text_w(cell, S['symname_text_size']) + m + g])
  width = math.ceil(need / S['width_step'] - 1e-9) * S['width_step']
  nx1, ny1 = x1, y1
  nx2, ny2 = nx1 + width, ny1 + S['pitch'] * (n + 1)
  xl, xr = nx1 - S['stub'], nx2 + S['stub']
  want = {}
  for k, p in enumerate(left):
    want[p['name']] = (xl, ny1 + S['pitch'] * (k + 1), 'in' if p['grp'] == 'in' else p['dir'])
  for k, p in enumerate(right):
    want[p['name']] = (xr, ny1 + S['pitch'] * (k + 1), p['grp'])
  for p in sup:
    want[p['name']] = (xl, ny2, 'in')
  # records that belong to pins: stubs (L ending on the pin point) and labels (T with the pin's name)
  lines = [(i, tokens(r)) for i, r in doc.of('L')]
  texts = [(i, tokens(r)) for i, r in doc.of('T')]
  new_recs, sup_label = [], False
  for k, p in enumerate(order):
    x, y, d = want[p['name']]
    old = (p['x'], p['y'])
    rec = setTmplt(T['pin'], dict(bx1=fmt(x - 2.5), by1=fmt(y - 2.5), bx2=fmt(x + 2.5), by2=fmt(y + 2.5),
                                  pin=p['name'], dir=d, num=k))
    left_side = x == xl
    stub = setTmplt(T['stub'], dict(x1=fmt(x), x2=fmt(x + S['stub'] if left_side else x - S['stub']), y=fmt(y)))
    if p['name'] == SUP:
      lab = setTmplt(T['label'], dict(text=p['name'], x=fmt(x + S['pin_text_in'] + S['supply_label_dx']),
                                      y=fmt(y - S['supply_label_dy']), flip=0, ts=fmt(tss)))
    else:
      lab = setTmplt(T['label'], dict(text=p['name'], x=fmt(x + S['pin_text_in'] if left_side else x - S['pin_text_in']),
                                      y=fmt(y), flip=0 if left_side else 1, ts=fmt(ts)))
    if old != (x, y):
      moves[p['name']] = (old, (x, y))
      log(it('pin_position', pin=p['name']), f'{fmt(old[0])},{fmt(old[1])}', f'{fmt(x)},{fmt(y)}')
    if p['dir'] != d:
      log(it('pin_dir', pin=p['name']), p['dir'], d)
    if p['num'] != str(k):
      log(it('pin_num', pin=p['name']), p['num'], k)
    if same(doc.recs[p['i']], rec):
      pass
    else:
      doc.recs[p['i']] = rec
    st = [i for i, t in lines if doc.recs[i] is not None and t[1] == '4' and
          old in ((float(t[2]), float(t[3])), (float(t[4]), float(t[5])))]
    if not (len(st) == 1 and same_line(doc.recs[st[0]], stub)):
      for i in st:
        doc.recs[i] = None
      new_recs.append(stub)
      log(it('pin_stub', pin=p['name']), f'{len(st)} line(s)', 'redrawn')
    lb = [i for i, t in texts if doc.recs[i] is not None and t[1] == '{' + p['name'] + '}']
    if p['name'] == SUP and not lb:
      continue                                    # the VDD,VSS label is optional
    if p['name'] == SUP:
      sup_label = True
    if not (len(lb) == 1 and same(doc.recs[lb[0]], lab)):
      for i in lb:
        doc.recs[i] = None
      new_recs.append(lab)
      log(it('pin_label', pin=p['name']), f'{len(lb)} text(s)', 'redrawn' if lb else 'added')
  box = setTmplt(T['box'], dict(x1=fmt(nx1), y1=fmt(ny1), x2=fmt(nx2), y2=fmt(ny2)))
  if not same(doc.recs[bi], box):
    log(it('box'), f'{fmt(x1)},{fmt(y1)},{fmt(x2)},{fmt(y2)}', f'{fmt(nx1)},{fmt(ny1)},{fmt(nx2)},{fmt(ny2)}')
    doc.recs[bi] = box
  if sup_label:                                   # item 9iv: between the VDD,VSS label and the right edge
    sx = round((xl + S['pin_text_in'] + text_w(SUP, tss) + nx2) / 2)
  else:                                           # no VDD,VSS label: centred under @name (designer 2026-12-13)
    sx = round(nx1 + S['name_dxy'][0] + text_w('@name', ts) / 2)
  sy = ny2 - S['symname_dy']
  symname = setTmplt(T['symname'], dict(x=fmt(sx), y=fmt(sy), ts=fmt(S['symname_text_size'])))
  sn = [i for i, t in texts if doc.recs[i] is not None and t[1] == '{@symname}']
  tol = S['symname_tol']                          # a hand-placed @symname this close is the designer's: kept
  near = len(sn) == 1 and abs(float(tokens(doc.recs[sn[0]])[2]) - sx) <= tol and \
    abs(float(tokens(doc.recs[sn[0]])[3]) - sy) <= tol and tokens(doc.recs[sn[0]])[6:8] == [fmt(S['symname_text_size'])] * 2
  if not (len(sn) == 1 and (same(doc.recs[sn[0]], symname) or near)):
    for i in sn:
      doc.recs[i] = None
    new_recs.append(symname)
    log(it('symname'), f'{len(sn)} text(s)', 'redrawn' if sn else 'added')
  if not any(t[1] == '{@name}' for i, t in texts if doc.recs[i] is not None):
    new_recs.append(setTmplt(T['name'], dict(x=fmt(nx1 + S['name_dxy'][0]), y=fmt(ny1 + S['name_dxy'][1]), ts=fmt(ts))))
    log(it('name'), 'none', 'added')
  doc.recs += new_recs
  seen = []                                       # exact duplicate lines and texts (an old stub where a new one goes)
  for i, r in enumerate(doc.recs):
    if r is None or r[0] not in 'LT':
      continue
    if any(same(r, q) for q in seen):
      doc.recs[i] = None
      log(it('duplicate'), r.split('{')[0].strip() if r[0] == 'L' else r[:40], 'none')
    else:
      seen.append(r)
  # graphics left outside the new box (other than pins, stubs, labels): warn
  out = []
  for i, r in enumerate(doc.recs):
    if r is None or r.startswith(('B 5', 'v ', 'K ', 'G ', 'V ', 'S ', 'F ', 'E ')) or r in new_recs:
      continue
    t = tokens(r)
    try:
      xs = [float(t[2]), float(t[4])] if r[0] in 'LB' else [float(t[2])] if r[0] == 'T' else []
    except (ValueError, IndexError):
      xs = []
    if r[0] == 'T':
      xs = [float(t[2])]
    if any(v < xl - 1e-6 or v > xr + 1e-6 for v in xs):
      out.append(r.split('{')[0].strip())
  if out:
    log(it('graphics_out'), '; '.join(out), 'check by eye', warn=True)
  return [p['name'] for p in order], moves


def same_line(a, b):
  """same(), also when a line's two end points are written in the other order (xschem does that on save)."""
  if same(a, b):
    return True
  t = tokens(b)
  return len(t) == 7 and same(a, ' '.join([t[0], t[1], t[4], t[5], t[2], t[3], t[6]]))


def same(a, b):
  """Two records equal field by field, numbers compared as numbers."""
  ta, tb = tokens(a), tokens(b)
  if len(ta) != len(tb):
    return False
  for x, y in zip(ta, tb):
    if x == y:
      continue
    try:
      if abs(float(x) - float(y)) > 1e-6:
        return False
    except ValueError:
      if x.startswith('{') and y.startswith('{') and attrs(x) == attrs(y) and len(attrs(x)) > 0:
        continue
      return False
  return True


def set_attr(tok, key, val):
  body = tok[1:-1]
  pat = re.compile(r'(?<![\w])' + key + r'=("(?:[^"\\]|\\.)*"|[^\s}]+)')
  body = pat.sub(f'{key}={val}', body) if pat.search(body) else (body + f' {key}={val}').strip()
  return '{' + body + '}'


# ---------------------------------------------------------------- the schematic port column

def fix_ports(doc, order, groups, log):
  """Fix the port column of the cell's own schematic Doc. order: pin names in symbol order."""
  S = CFG['sch']
  sch = Sch(snapshot(doc))
  insts = sch.insts()
  ports = [ins for ins in insts if Path(ins['ref']).name in CFG['port_syms']]
  names = Counter(ins['a'].get('lab', '?') for ins in ports)
  if set(names) != set(order) or any(v > 1 for v in names.values()):
    return f"port names {sorted(names)} differ from symbol pins {sorted(order)}"
  title = [ins for ins in insts if Path(ins['ref']).name == 'title.sym']
  if title:
    x0, y0 = title[0]['x'] + S['dx'], title[0]['y'] + S['dy']
  else:
    x0, y0 = min(p['x'] for p in ports), min(p['y'] for p in ports)
    log(it('no_title'), '', f'{fmt(x0)},{fmt(y0)}', note=True)
  by = {ins['a'].get('lab'): ins for ins in ports}
  y, prev, k = y0, None, 0
  plan = []
  for n in order:
    g = groups[n]
    if prev is not None:
      y += S['pitch'] if g == prev else S['group_gap']
    prev = g
    ins = by[n]
    plan.append((ins, (x0, y)))
  for ins, (x, y) in plan:
    want = {'in': 'ipin.sym', 'inout': 'iopin.sym', 'out': 'opin.sym', 'sup': 'ipin.sym'}[groups[ins['a']['lab']]]
    if Path(ins['ref']).name != want:
      log(it('port_type', lab=ins['a']['lab']), Path(ins['ref']).name, want)
      t = tokens(doc.recs[ins['i']])
      t[1] = '{' + str(Path(ins['ref']).with_name(want)) + '}'
      doc.recs[ins['i']] = ' '.join(t)
    if (ins['x'], ins['y']) == (x, y):
      continue
    lab = ins['a']['lab']
    move_component(doc, sch, (ins['x'], ins['y']), (x - ins['x'], y - ins['y']), ins['i'], lab, k,
                   x0 - 40, lambda i, o, nw, **kw: log(it('port_conn', lab=lab, what=i), o, nw, **kw))
    k += 1
    t = tokens(doc.recs[ins['i']])
    doc.recs[ins['i']] = ' '.join(t[:2] + [fmt(x), fmt(y)] + t[4:])
    log(it('port_position', lab=lab), f"{fmt(ins['x'])},{fmt(ins['y'])}", f'{fmt(x)},{fmt(y)}')
  return None


def fix_parent(doc, ref, moves, log):
  """Reconnect every instance of the symbol ref in a parent Doc whose pins moved (moves: name -> (old, new))."""
  sch = Sch(snapshot(doc))
  k = 0
  for ins in sch.insts():
    if ins['ref'] != ref:
      continue
    for n, q in ins['pins'].items():              # labels whose width differs from the pin's: a wiring fault
      _, touch = sch.component(q, ins['i'])
      for lab_ins, _ in touch:
        lab = lab_ins['a'].get('lab', '')
        if lab_ins['type'] == 'label' and width(lab) != width(n):
          log(it('label_width', inst=ins['a'].get('name', '?'), pin=n, w=width(n)), lab,
              it('label_width_new', w=width(lab)), warn=True)
    for n, (o, nw) in moves.items():
      po = rot(ins['rot'], ins['flip'], *o)
      pn = rot(ins['rot'], ins['flip'], *nw)
      p = (ins['x'] + po[0], ins['y'] + po[1])
      delta = (pn[0] - po[0], pn[1] - po[1])
      right = ins['x'] + pn[0] > ins['x']         # pin on the instance's right: route outward to the right
      out = max(p[0], p[0] + delta[0]) + 40 if right else min(p[0], p[0] + delta[0]) - 40
      name = ins['a'].get('name', '?')
      move_component(doc, sch, p, delta, ins['i'], n, k, out,
                     lambda i, a, b, **kw: log(it('inst_conn', inst=name, pin=n, what=i), a, b, **kw))
      k += 1


# ---------------------------------------------------------------- verification by netlist

def width(name):
  """Number of nets a pin name expands to: 'A[3:0]' 4, 'C[15:0][23:0]' 384, 'VDD,VSS' 2, '4*Z,XR[19:0]' 24
  (k*NET: docs/procedures/xschem_drawing.md item 16)."""
  tot = 0
  for part in name.split(','):
    m = re.match(r'^(\d+)\*(.+)$', part)
    w, part = (int(m[1]), m[2]) if m else (1, part)
    for a, b in re.findall(r'\[(\d+):(\d+)\]', part):
      w *= abs(int(a) - int(b)) + 1
    tot += w
  return tot


SANDBOX = None                                    # --sandbox: a std28_lib-like folder searched first


def netlist(sch_path, out_dir, tag):
  out = Path(out_dir) / f'{tag}.spice'
  cmd = ['xschem', *([] if SANDBOX else xschem_rc()), '-q', '-x', '-n', '-s', '-o', str(out_dir), '-N', out.name]
  if SANDBOX:
    rc = Path(out_dir) / 'xschemrc'
    rc.write_text(f'source {local("~/.xschem/xschemrc")}\nset XSCHEM_LIBRARY_PATH "{SANDBOX}:$XSCHEM_LIBRARY_PATH"\n')
    cmd += ['--rcfile', str(rc)]
  subprocess.run(cmd + [str(sch_path)], cwd=CFG['std28_lib'], capture_output=True, text=True, timeout=300)
  if not out.exists():
    raise RuntimeError(f'xschem made no netlist for {sch_path}')
  lines, cur = [], ''
  for ln in out.read_text().splitlines():
    if ln.startswith('+'):
      cur += ' ' + ln[1:].strip()
    else:
      if cur:
        lines.append(cur)
      cur = ln.strip()
  if cur:
    lines.append(cur)
  return lines


def normalize(lines, cell, before_order, after_order, which):
  """Lines as a multiset; instance lines of `cell` and its .subckt header become pin -> nets maps."""
  order = before_order if which == 'before' else after_order
  out = Counter()
  for ln in lines:
    t = ln.split()
    if not t or ln.startswith('** sch_path'):
      continue
    if order and t[0].upper().startswith('X') and t[-1] == cell:
      out[(t[0], pinmap(t[1:-1], order))] += 1
    elif order and t[0] in ('.subckt', '**.subckt') and len(t) > 1 and t[1] == cell:
      out[('.subckt', pinmap(t[2:], order))] += 1
    else:
      out[ln] += 1
  return out


def pinmap(nets, order):
  m, k = [], 0
  for n in order:
    w = width(n)
    m.append((n, tuple(nets[k:k + w])))
    k += w
  return tuple(sorted(m)) if k == len(nets) else ('length mismatch', tuple(nets))


# ---------------------------------------------------------------- main

def leave_path():
  return Path(SANDBOX or CFG['std28_lib']) / CFG['leave_list']


def leave_list():
  """Cells the designer chose Leave for: never changed automatically (std28_lib pin/pin_phase_leave.yml)."""
  lp = leave_path()
  return (yaml.safe_load(lp.read_text()) or {}).get('leave', []) if lp.exists() else []


def add_leave(cell, now):
  """Append a cell to the leave list (a YAML data file, written with yaml.safe_dump: no text template needed)."""
  lp = leave_path()
  d = (yaml.safe_load(lp.read_text()) or {}) if lp.exists() else {}
  d.setdefault('leave', []).append({'cell': cell, 'date': now})
  lp.parent.mkdir(parents=True, exist_ok=True)
  lp.write_text(CFG['leave_header'] + yaml.safe_dump(d, sort_keys=False))


def ask(cell, rows):
  """The dialog: every proposed change, one per row; Accept / Defer / Leave. No answer in time = Defer."""
  if not (shutil.which('zenity') and (os.environ.get('DISPLAY') or os.environ.get('WAYLAND_DISPLAY'))):
    return 'defer'
  D = CFG['dialog']
  cmd = ['zenity', '--list', '--title', setTmplt(T['dialog_title'], dict(cell=cell)),
         '--text', setTmplt(T['dialog_text'], dict(cell=cell, n=len(rows))),
         '--width', str(D['width']), '--height', str(D['height']), '--timeout', str(D['timeout']),
         '--ok-label', 'Accept', '--cancel-label', 'Defer', '--extra-button', 'Leave']
  for c in D['columns']:
    cmd += ['--column', c]
  for r in rows:
    cmd += [str(v) for v in r]
  res = subprocess.run(cmd, capture_output=True, text=True)
  if res.returncode == 0:
    return 'accept'
  return 'leave' if res.stdout.strip() == 'Leave' else 'defer'


def explain(cell, old, new, vfile):
  """Before the change list: why a new pin order matters (netlists match pins by position). Waits for OK."""
  if not (shutil.which('zenity') and (os.environ.get('DISPLAY') or os.environ.get('WAYLAND_DISPLAY'))):
    return
  vtxt = setTmplt(T['order_vfile' if vfile.exists() else 'order_novfile'], dict(vfile=vfile))
  txt = setTmplt(T['order_text'], dict(cell=cell, old=', '.join(old), new=', '.join(new), vtxt=vtxt))
  subprocess.run(['zenity', '--info', '--no-wrap', '--title', setTmplt(T['order_title'], dict(cell=cell)),
                  '--text', txt, '--timeout', str(CFG['dialog']['timeout'])], capture_output=True)


def notify(title, text):
  """A non-blocking message (warnings, a reverted fix)."""
  if shutil.which('zenity') and (os.environ.get('DISPLAY') or os.environ.get('WAYLAND_DISPLAY')):
    subprocess.Popen(['zenity', '--warning', '--no-wrap', '--title', title, '--text', text],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)


def offset_batch(root, log_p, now, check):
  """One-off (designer 2026-11-28): box symbols of digital cells numbered exactly 1..n are renumbered 0..n-1.
  The order is unchanged, so every netlist stays identical. Cells on the leave list are skipped."""
  left = {e['cell'] for e in leave_list()}
  out, n = [], 0
  for sp in sorted(Path(root).rglob('*.sym')):
    if '.git' in sp.parts or sp.parent.name != 'sym' or f'{sp.parent.parent.name}/{sp.stem}' in left:
      continue
    d = Doc(sp)
    K = ''.join(r for _, r in d.of('K'))
    boxes = [r for _, r in d.of('B') if tokens(r)[1] == '4']
    if not re.search(r'(^|\s)verilog_netlist=true', K) or len(boxes) != 1 or d.of('A') or d.of('P'):
      continue
    pins = [(i, tokens(r)) for i, r in d.of('B') if tokens(r)[1] == '5']
    nums = [attrs(t[6]).get('sim_pinnumber') for _, t in pins]
    if not pins or sorted(nums, key=lambda v: (len(v or ''), v or '')) != [str(k) for k in range(1, len(pins) + 1)]:
      continue
    for i, t in pins:
      t[6] = set_attr(t[6], 'sim_pinnumber', str(int(attrs(t[6])['sim_pinnumber']) - 1))
      d.recs[i] = ' '.join(t)
    n += 1
    out.append(setTmplt(T['log'], dict(time=now, file=str(sp), item='sim_pinnumber offset', old='1..' + str(len(pins)),
                                       new='0..' + str(len(pins) - 1))))
    if not check:
      sp.write_text(d.text())
  out.append(setTmplt(T['note'], dict(time=now, file=str(root), item=f'offset batch: {n} symbol(s)'
                                      + (' would be renumbered (--check)' if check else ' renumbered'))))
  if not check:
    with open(log_p, 'a') as fh:
      fh.write('\n'.join(out) + '\n')
  print(out[-1])
  return 0


def main():
  ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
  ap.add_argument('file', nargs='?')
  ap.add_argument('--check', action='store_true', help='report only, write nothing, no dialog')
  ap.add_argument('--yes', action='store_true', help='accept without the dialog (tests)')
  ap.add_argument('--log', default=None, help='log file (default from sym_pinnumber.yaml)')
  ap.add_argument('--sandbox', default=None, help='a std28_lib-like folder (tests): symbols resolve there first, '
                  'parents are searched and the leave list kept only there')
  ap.add_argument('--offset-batch', action='store_true', help='one-off: renumber 1..n box symbols to 0..n-1')
  args = ap.parse_args()
  global SANDBOX
  if args.sandbox:
    SANDBOX = str(Path(args.sandbox).resolve())
    CFG['library_path'].insert(0, SANDBOX)
  log_p = Path(args.log) if args.log else ROOT / CFG['log']
  log_p.parent.mkdir(parents=True, exist_ok=True)
  now = datetime.datetime.now().isoformat(timespec='seconds')
  if args.offset_batch:
    return offset_batch(SANDBOX or CFG['std28_lib'], log_p, now, args.check)
  f = Path(args.file).resolve()
  base = f.parent.parent
  sym_p, sch_p = base / 'sym' / (f.stem + '.sym'), base / 'sch' / (f.stem + '.sch')
  cell = f'{base.name}/{f.stem}'
  entries, warns, rows = [], [], []

  def logger(path):
    rel = Path(path).relative_to(SANDBOX or CFG['std28_lib']) if str(path).startswith(SANDBOX or CFG['std28_lib']) \
      else Path(path)
    def log(item, old, new, note=False, warn=False):
      d = dict(time=now, file=str(path), item=item, old=old, new=new)
      entries.append(setTmplt(T['note'] if note else T['log'], d))
      if warn:
        warns.append(f'{rel}: {item} {old} {new}')
      if not note:
        rows.append((rel, item, old, new))
    return log

  def finish(verdict, code=0):
    entries.append(setTmplt(T['note'], dict(time=now, file=str(sym_p), item='result: ' + verdict)))
    if not args.check:
      with open(log_p, 'a') as fh:
        fh.write('\n'.join(entries) + '\n')
    print('\n'.join(entries))
    return code

  if not sym_p.exists():
    print(f'no symbol {sym_p}')
    return 0
  if cell in {e['cell'] for e in leave_list()}:
    return finish(f'skipped: {cell} is on the leave list {leave_path()}')
  sdoc = Doc(sym_p)
  res = fix_symbol(sdoc, logger(sym_p))
  if not res:
    return finish('no change')
  docs = [sdoc]
  order, moves = res
  groups = {}
  for i, r in sdoc.of('B'):
    t = tokens(r)
    if t[1] == '5':
      a = attrs(t[6])
      groups[a['name']] = 'sup' if a['name'] in (SUP, 'VDD', 'VSS') else a['dir']
  try:
    old_order = [a['name'] for a in sorted((attrs(tokens(r)[6]) for r in split_records(sdoc.orig)
                                            if r.startswith('B 5 ')), key=lambda a: int(a.get('sim_pinnumber', 999)))]
  except ValueError:
    old_order = None
  if sch_p.exists():
    cdoc = Doc(sch_p)
    err = fix_ports(cdoc, order, groups, logger(sch_p))
    if err:
      warns.append(f'{sch_p.name}: {err}; nothing in this pair was changed')
      notify(setTmplt(T['dialog_title'], dict(cell=cell)), '\n'.join(warns))
      return finish('NOT CHANGED: ' + err)
    docs.append(cdoc)
  ref = f'{base.name}/sym/{sym_p.name}'           # parents: repaired if pins moved, always checked for label widths
  hits = subprocess.run(['rg', '-l', '-F', '{' + ref + '}', '--glob', '*.sch', str(SANDBOX or CFG['std28_lib'])],
                        capture_output=True, text=True).stdout.split()
  for h in sorted(hits):
    if Path(h).resolve() != sch_p.resolve():
      pdoc = Doc(h)
      fix_parent(pdoc, ref, moves, logger(h))
      docs.append(pdoc)
  changed = [d for d in docs if d.changed()]
  if not changed:
    if warns and not args.check:
      notify(setTmplt(T['dialog_title'], dict(cell=cell)), '\n'.join(warns))
    return finish('no change' + (f'; {len(warns)} warning(s)' if warns else ''))
  if args.check:
    return finish(f'--check: would change {len(changed)} file(s)')
  if not args.yes and old_order and old_order != order:
    vf = Path(CFG['ver_lib']) / (sym_p.stem + '.v')
    explain(cell, old_order, order, vf)
  answer = 'accept' if args.yes else ask(cell, rows)
  if answer == 'defer':
    return finish(f'deferred: {len(rows)} proposed change(s) not made')
  if answer == 'leave':
    add_leave(cell, now)
    return finish(f'left: {cell} added to {leave_path()}; nothing changed')
  schs = [d for d in changed if d.path.suffix == '.sch']
  with tempfile.TemporaryDirectory(prefix='pin_phase_') as tmp:
    before = {d.path: netlist(d.path, tmp, f'b{k}') for k, d in enumerate(schs)}
    for d in changed:
      d.path.write_text(d.text())
    bad = []
    try:
      for k, d in enumerate(schs):
        after = netlist(d.path, tmp, f'a{k}')
        if normalize(before[d.path], sym_p.stem, old_order, order, 'before') != \
           normalize(after, sym_p.stem, old_order, order, 'after'):
          bad.append(str(d.path))
    except Exception as e:                        # a netlist that fails counts as a failed check
      bad.append(f'netlist failed: {e}')
  if bad:
    for d in changed:
      d.path.write_text(d.orig)
    verdict = f'REVERTED: netlist differs after the fix in {", ".join(bad)}'
    notify(setTmplt(T['dialog_title'], dict(cell=cell)), verdict)
    return finish(verdict, 1)
  if warns:
    notify(setTmplt(T['dialog_title'], dict(cell=cell)), '\n'.join(warns))
  return finish(f'accepted: changed {len(changed)} file(s); netlist check passed on {len(schs)} schematic(s)')


if __name__ == '__main__':
  sys.exit(main())
