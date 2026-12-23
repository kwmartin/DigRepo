#!/usr/bin/env python3
"""Generate an xschem schematic and symbol from a structural cell file (CarrySave doc/Flow.md 3.3), e.g.
dsp/km_signed/km_cs_mult3.yml. Called by tools/dsp_schematic.py when the YAML has `instances:`.

  vy tools/dsp_schematic.py dsp/km_signed/km_cs_mult3.yml --dry-run
  vy tools/dsp_schematic.py dsp/km_signed/km_cs_mult3.yml --out <dir>     # <dir>/sch, <dir>/sym

Rules: CarrySave doc/dsp_generate.md (read it before changing any schematic or symbol): items 6-8 and
9 (symbol), 10 (schematic layout), 11 (test benches), 12 (changing a cell), 13 (checking a drawing).
Layout: instances placed by tools/place.py (strategies scored by a cost, the lowest kept; item 10); every pin
gets a stub and a label (the pin's bit expression in xschem syntax), so no wire runs between instances.
Labels are compacted first (tools/sch_labels.compact_label, item 16): ranges and k*NET, e.g. 4*Z,XR[19:0].
Buffers and inverters with identical connections are drawn as one array instance (arch_netlist.parallel_arrays,
item 15ii), e.g. BUF_24..BUF_27 (CLK -> CLKB) as BUF[3:0]; tools/arch_vcheck.py expects the same names.
Ports in one column at the left: inputs in pin_order() (INIT, then CLK last), VDD,VSS, outputs. The symbol is
drawn by dsp_schematic.Gen.symbol() (items 7, 9). --testbench writes TST_<cell> (testbench()): the cell plus
one OUT_BUS24F recorder per recorder word, its inputs also through pin_order(). Symbols of cells not yet in
std28_lib are taken from <out>/sym (generate bottom-up). The file is read and checked by Struct
(CarrySave lib/arch_netlist.py) first. Plan ~/.claude/plans/signed-cmplx-schematic-gen.md step 4.
"""
import re
import sys
from pathlib import Path
from string import Template

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lib.folders import local  # noqa: E402
sys.path.insert(0, str(local('/home/Dropbox/programming/Python/CarrySave/lib')))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sch_labels import compact_label   # noqa: E402  (doc/dsp_generate.md item 16)
from arch_netlist import ARITH, SUPPLY, Struct, bench_name, parallel_arrays, parse_sym, recorder_words, tokens   # noqa: E402


def pin_order(ins):
  """Left-column order (designer 2026-11-27): the other inputs as listed, then INIT, then CLK just above
  the VDD,VSS pin. Same rule as dsp_schematic.pin_order."""
  rest = [n for n in ins if n not in ('INIT', 'CLK', SUPPLY)]
  return rest + [n for n in ('INIT', 'CLK') if n in ins] + ([SUPPLY] if SUPPLY in ins else [])

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)


def port_column(g, tx, ty, ins, outs, pw, P):
  """The port column as the pin phase writes it (CarrySave doc/dsp_generate.md item 10ii, tools/sym_pinnumber.yaml
  `sch`): first port at (title x + dx, title y + dy); inputs (INIT, CLK last) `pitch` apart, `group_gap`, outputs,
  `group_gap`, VDD,VSS. Returns (x, first y, last y, rectangles of the ports and their labels)."""
  import sch_geom as G
  px, y = tx + P['dx'], ty + P['dy']
  y_first, rects, k = y, [], 0
  groups = [('ipin', [i for i in ins if i != SUPPLY]), ('opin', outs), ('ipin', [i for i in ins if i == SUPPLY])]
  first = True
  for kind, labs in groups:
    if not labs:
      continue
    if not first:
      y += P['group_gap'] - P['pitch']
    first = False
    for lab in labs:
      k += 1
      g.emit(kind, x=px, y=y, name=f'p{k}', lab=lab)
      if kind == 'ipin':
        g.wire(px, y, px + pw, y, lab); g.label(px + pw, y, lab, 1); rects.append(G.label_rect(px + pw, y, lab, True))
      else:
        g.wire(px - pw, y, px, y, lab); g.label(px - pw, y, lab, 0); rects.append(G.label_rect(px - pw, y, lab, False))
      rects.append(G.port_rect(px, y, lab))
      y += P['pitch']
  return px, y_first, y - P['pitch'], rects


class StructGen:
  def __init__(self, path, lay, gen_cls, out=None):
    """Read and check the structural file (Struct), set the symbol's `circuit` and library, and borrow
    dsp_schematic.Gen's drawing methods (emit, label, stub_label, symbol, check_wires)."""
    self.src, self.lay, self.T = str(path), dict(lay), lay['templates']
    self.s = Struct(path)
    self.y = self.s.y
    self.name = self.y['block']['name']
    self.out = Path(out) if out else None
    self.lay['sym'] = dict(lay['sym'], circuit=self.y['block'].get('circuit', 'async'))
    if self.out and self.out.name in ('km_lib', 'km_tb_lib'):     # the symbol points at its own library
      self.lay['lib_dir'] = self.out.name
    self.lines, self.nlab, self.segs = [], 0, []
    self.g = gen_cls.__new__(gen_cls)            # borrow emit / label / stub_label / symbol / check_wires
    for k in ('lay', 'T', 'lines', 'segs', 'src', 'name'):
      setattr(self.g, k, getattr(self, k))
    self.g.nlab = 0
    S = lay['struct']
    self.tie = {0: S['tie_low_net'], 1: S['tie_high_net']}
    self.ties_used = set()

  # ---- expressions -> xschem label text ----
  def label(self, e, inst_idx=None):
    """A bit expression of the YAML (with ${i} = instance index, and N{...} repeats) as xschem label text."""
    if '${i}' in e:
      e = ARITH.sub(lambda q: str(int(q[1]) + int(q[2])), setTmplt(e, {'i': inst_idx}))
    t = tokens(e)
    parts, p = self.item(t, 0)
    if p != len(t): raise ValueError(f'trailing tokens in {e!r}')
    return compact_label(','.join(parts))

  def item(self, t, p):
    """Parse one item of token list t at position p (a repeat N{...}, a {...} concatenation, a constant or a
    net slice); return (list of label parts, next position)."""
    if t[p].isdigit() and p + 1 < len(t) and t[p + 1] == '{':
      n = int(t[p]); r, p = self.concat(t, p + 1); return r * n, p
    if t[p] == '{':
      return self.concat(t, p)
    if "'b" in t[p]:
      n, v = t[p].split("'b"); v = v.rjust(int(n), '0')
      self.ties_used |= {int(ch) for ch in v}
      return [self.tie[int(ch)] for ch in v], p + 1
    name = t[p]; p += 1; txt = name; nidx = 0
    while p < len(t) and t[p] == '[':
      a = t[p + 1]; p += 2
      if t[p] == ':': a += ':' + t[p + 1]; p += 2
      p += 1; txt += f'[{a}]'; nidx += 1
    if nidx == 0 and name in self.s.dims:
      n, w = self.s.dims[name]; txt += f'[{n - 1}:0][{w - 1}:0]'
    elif nidx == 0 and self.s.width.get(name, 1) > 1:
      txt += f'[{self.s.width[name] - 1}:0]'
    return [txt], p

  def concat(self, t, p):
    """Parse a {a, b, ...} concatenation starting at t[p] == '{'; return (parts, position after '}')."""
    p += 1; parts = []
    while True:
      r, p = self.item(t, p); parts += r
      if t[p] == ',': p += 1; continue
      return parts, p + 1

  def pin_label(self, b, pin, it):
    """Label for one symbol pin of instance b (an array gets the chunks of all its instances, MSB first)."""
    e = b['pins'][pin]
    if '${i}' in e:
      return compact_label(','.join(self.label(e, it['lo'] + i) for i in reversed(range(it['n']))))
    return self.label(e)

  # ---- ports ----
  def port_label(self, io):
    """The label of a port: NAME, NAME[w-1:0], or NAME[n-1:0][w-1:0] for an array."""
    nm = io['name']
    if nm in self.s.dims:
      n, w = self.s.dims[nm]; return f'{nm}[{n - 1}:0][{w - 1}:0]'
    return nm if self.s.width[nm] == 1 else f'{nm}[{self.s.width[nm] - 1}:0]'

  def sym_path(self, cell):
    """(file to read, path written in the .sch) of a cell's symbol: <out>/sym first (cells generated in this
    run, bottom-up), else std28_lib."""
    rel = self.y['cells'][cell].get('sym', f'km_lib/sym/{cell}.sym')
    if self.out and (self.out / 'sym' / Path(rel).name).exists():
      return self.out / 'sym' / Path(rel).name, rel
    return Path(self.lay['std28_lib']) / rel, rel

  # ---- drawing ----
  def draw(self):
    """The whole .sch text: title, port column (inputs, VDD,VSS, outputs; doc/dsp_generate.md item 10ii),
    instances placed by place.py (item 10), tie cells, a stub and label on every pin."""
    L, S, g = self.lay, self.lay['struct'], self.g
    g.lines.append(setTmplt(self.T['sch_head'], {'src': self.src}).rstrip('\n'))
    tx, ty = S['title_xy']
    g.emit('title', x=tx, y=ty, author=L['author'])
    ins = pin_order([self.port_label(i) for i in self.y['inputs']] + [SUPPLY])   # INIT, CLK last (designer)
    outs = [self.port_label(o) for o in self.y['outputs']]
    pw = L['pin_wire']
    px, py0, py1, prects = port_column(g, tx, ty, ins, outs, pw, L['ports'])
    g.ports = (ins, outs)
    # instances: placed by tools/place.py (fuzzy rules, five strategies, the lowest cost kept)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import place
    import sch_geom as G
    GAP = S['gap']
    items, blocks = [], []
    merged = parallel_arrays(self.y)     # parallel buffers/inverters -> one array instance (dsp_generate.md 15ii)
    for it in self.s.insts:
      b = it['b']
      if b['name'] in merged:
        if merged[b['name']][1]: continue                 # drawn once, by the group's first member
        b = dict(b, name=merged[b['name']][0])
      path, rel = self.sym_path(b['cell']); pins = parse_sym(path)
      mid = max(p['x'] for p in pins) / 2
      labs = [(p, SUPPLY if p['name'] == SUPPLY else self.pin_label(b, self.key(p['name']), it)) for p in pins]
      # real geometry (sch_geom): the symbol body and every label at its real font width, relative to the origin
      rs = [G.sym_box(path)] + [G.label_rect(p['x'] + (-L['stub'] if p['x'] < mid else L['stub']), p['y'], l,
                                             p['x'] >= mid) for p, l in labs]
      bb = G.bbox(rs)
      ins_n = {r[0] for k, ch in it['con'].items() if it['pins'][k][1] == 'in' for c in ch for r in c}
      outs_n = {r[0] for k, ch in it['con'].items() if it['pins'][k][1] == 'out' for c in ch for r in c}
      blk = place.Block(b['name'], b['cell'], bb[2] - bb[0], bb[3] - bb[1], b.get('level', 0), ins_n, outs_n)
      blk.state = bool(self.y['cells'][b['cell']].get('state'))
      items.append((b, rel, labs, mid, bb)); blocks.append(blk)
    pb = G.bbox(prects)
    pbox = (pb[0], pb[1], pb[2] - pb[0], pb[3] - pb[1])
    fixed = [G.title_rect(tx, ty)] + prects
    frame = (tx - 160, ty + S['area_dy'], tx + 1020)
    if getattr(self, 'positions', None):           # --positions FROM.sch: take the placement, score it (step 7)
      for (b, rel, labs, mid, bb), blk in zip(items, blocks):
        nm = b['name']
        if nm not in self.positions:                 # an array written the other way round: BUFFR_[0:4] = BUFFR_[4:0]
          import re
          m = re.fullmatch(r'(.*)\[(\d+):(\d+)\]', nm)
          nm = f'{m[1]}[{m[3]}:{m[2]}]' if m else nm
        x, y = self.positions[nm]
        blk.x, blk.y = x + bb[0], y + bb[1]
      allb = blocks + [place.ports_block(pbox)]
      costs, best = {}, 'from ' + self.positions_file
      place.place.last = dict(strategy=best, variant=None, score=place.score15(allb, frame, fixed=fixed))
    else:
      costs, best = place.place(blocks, frame, pbox, target=S['target_aspect'], gap=GAP, fixed=fixed)
    self.placed = []
    for (b, rel, labs, mid, bb), blk in zip(items, blocks):
      x = round((blk.x - bb[0]) / 10) * 10; y = round((blk.y - bb[1]) / 10) * 10
      self.emit_inst(g, rel, x, y, b)
      for p, lab in labs:
        g.stub_label(x + p['x'], y + p['y'], lab, p['x'] < mid)
      self.placed.append((b['name'], b['cell'], x, y))
    xs1 = max(b.x + b.w for b in blocks); ys1 = max(b.y + b.h for b in blocks)
    self.layout = dict(strategy=best, costs=costs, score=place.place.last['score'], variant=place.place.last['variant'],
                       width=xs1 - frame[0], height=ys1 - (ty - 25),
                       aspect=(xs1 - frame[0]) / (ys1 - (ty - 25)), frame_right=frame[2], right=xs1)
    ycol = {0: max(ys1, pbox[1] + pbox[3])}
    self.add_ties(px, max(ycol.values()) + S['gap'])
    return '\n'.join(g.lines) + '\n'

  def add_ties(self, x, y):
    """Constant bits are labelled Z / H; when the file itself drives neither, add TILO_Z / TIHI_H
    (tools/arch_vcheck.py expects exactly these)."""
    L, g = self.lay, self.g
    for v, sym, iname in ((0, L['tie_low'], 'TILO_Z'), (1, 'diglib28/sym/TI_HI.sym', 'TIHI_H')):
      net = self.tie[v]
      if v not in self.ties_used or any(r[0] == net for r in self.s.driver if self.s.driver[r]): continue
      g.emit('inst', sym=sym, x=x, y=y, name=iname)
      for p in parse_sym(Path(L['std28_lib']) / sym):
        g.stub_label(x + p['x'], y + p['y'], net if p['name'] == 'OUT' else SUPPLY, p['x'] < 30)
      self.placed.append((iname, Path(sym).stem, x, y))
      x += 200

  def emit_inst(self, g, rel, x, y, b):
    """An instance line; `props:` of the YAML instance (e.g. FILENAME of a recorder) become xschem attributes."""
    extra = ''.join(f' {k}={v}' for k, v in b.get('props', {}).items())
    g.lines.append(setTmplt('C {$sym} $x $y 0 0 {name=$name spiceprefix=X$extra}',
                            dict(sym=rel, x=x, y=y, name=b['name'], extra=extra)))

  @staticmethod
  def key(pin):
    """Base name of a pin (arch_netlist.pinkey), used to match .sym pins with the YAML."""
    from arch_netlist import pinkey
    return pinkey(pin)[0]

  def symbol(self):
    """The .sym text, drawn by dsp_schematic.Gen.symbol() (doc/dsp_generate.md items 7 and 9)."""
    return self.g.symbol()

  def check_wires(self):
    """(crossings, endpoints on another net), from dsp_schematic.Gen.check_wires()."""
    return self.g.check_wires()


def read_positions(path):
  """{instance name: (x, y)} of the components of an existing schematic (--positions)."""
  import re
  out = {}
  for l in Path(path).read_text().split('\n'):
    m = re.match(r'C \{\S+\} (\S+) (\S+) \S+ \S+ \{.*?name=([^ }]+)', l)
    if m:
      out[m.group(3)] = (float(m.group(1)), float(m.group(2)))
  return out


def run(args, lay, gen_cls):
  sg = StructGen(args.arch, lay, gen_cls, args.out)
  if getattr(args, 'positions', None):
    sg.positions, sg.positions_file = read_positions(args.positions), Path(args.positions).name
  sch = sg.draw()
  sym = sg.symbol()
  cross, shorts = sg.check_wires()
  print(f'{sg.name}: {len(sg.placed)} instances: ' + ' '.join(n for n, *_ in sg.placed))
  print(f'  ports in: {sg.g.ports[0]}, out: {sg.g.ports[1]}')
  print(f'  wires {len(sg.g.segs)}, crossings {cross}, endpoints on another net {shorts}')
  lo = sg.layout
  print(f"  layout: strategy {lo['strategy']} (costs {lo['costs']}); drawing {lo['width']:.0f} x {lo['height']:.0f}, "
        f"aspect {lo['aspect']:.2f}, right edge {lo['right']:.0f} (title ends at {lo['frame_right']:.0f})")
  sc = lo.get('score')
  if sc:
    print(f"  item 15.8 score {sc[0]:.1f}/120 {sc[1]}" + (f"; BREAKS {sc[2]}" if sc[2] else '; breaks none of 1-4, 6')
          + (f"; group variant {lo['variant']}" if lo.get('variant') else ''))
  print('  layout review required before use (CarrySave doc/dsp_generate.md item 15; procedure xschem-drawing)')
  if shorts:
    sys.exit('stop: a wire end touches another net')
  if args.dry_run or not args.out:
    return
  o = Path(args.out)
  if getattr(args, 'bench_only', False):
    print(f'  --bench-only: {sg.name} itself not written')
  else:
    (o / 'sch').mkdir(parents=True, exist_ok=True)
    (o / 'sym').mkdir(parents=True, exist_ok=True)
    (o / 'sch' / f'{sg.name}.sch').write_text(sch)
    (o / 'sym' / f'{sg.name}.sym').write_text(sym)
    print(f'  wrote {o}/sch/{sg.name}.sch, {o}/sym/{sg.name}.sym')
  if args.testbench:
    t, tsch, tsym = testbench(sg, lay)
    o = Path(args.tb_out or o)
    (o / 'sch').mkdir(parents=True, exist_ok=True)
    (o / 'sym').mkdir(parents=True, exist_ok=True)
    (o / 'sch' / f'{t.name}.sch').write_text(tsch)
    (o / 'sym' / f'{t.name}.sym').write_text(tsym)
    print(f'  wrote {o}/sch/{t.name}.sch, {o}/sym/{t.name}.sym (stimulus: CarrySave tools/arch_vectors.py)')


def testbench(sg, lay):
  """TST_<cell> (or the YAML's bench: {name: ...}): the cell, one OUT_BUS24F recorder per recorder word (arch_netlist.recorder_words), each
  writing <tb>_<k>.dat; ports: the cell's inputs, CLK (the recorders' clock), VDD,VSS; outputs DATA_<k>.
  The stimulus and expected values come from CarrySave tools/arch_vectors.py."""
  L, B, S = lay, lay['testbench'], lay['struct']
  g = sg.g.__class__.__new__(sg.g.__class__)
  g.lay = dict(L, lib_dir=B['lib_dir'], sym=dict(L['sym'], circuit=B['circuit']))
  g.T, g.src, g.lines, g.nlab, g.segs = L['templates'], sg.src, [], 0, []
  g.name = bench_name(sg.s)                  # bench: {name: ...} in the YAML, else TST_<cell>
  dut_in = [sg.port_label(i) for i in sg.y['inputs']]
  words = recorder_words(sg.s)
  rec = [f'DATA_{k}[23:0]' for k in range(len(words))]
  ins = pin_order(dut_in + ([] if 'CLK' in sg.s.inputs else ['CLK']) + [SUPPLY])   # INIT, CLK last (designer)
  g.ports = (ins, rec)
  g.lines.append(setTmplt(g.T['sch_head'], {'src': sg.src}).rstrip('\n'))
  g.emit('title', x=L['title_xy'][0], y=L['title_xy'][1], author=L['author'])
  pw = L['pin_wire']
  px, py0, y_last, _ = port_column(g, L['title_xy'][0], L['title_xy'][1], ins, rec, pw, L['ports'])   # item 10ii
  import sch_geom as G
  # Labels first (compacted, doc/dsp_generate.md item 16), then the positions from their widths: the DUT just
  # right of the port column, the recorders right of the DUT, top-aligned with it (designer's TST_CMPLX_RSNTR2).
  CW, GAP, ST = S['label_char_w'], B['gap'], L['stub']
  snap = lambda v: int(-(-v // 10) * 10)                                   # up to the 10g grid
  lw = lambda labs: max([len(t) * CW for t in labs] or [0])
  dsym = (sg.out / 'sym' / f'{sg.name}.sym') if sg.out else Path(L['std28_lib']) / L['lib_dir'] / 'sym' / f'{sg.name}.sym'
  dp = parse_sym(dsym); w = max(p['x'] for p in dp)
  dl, dr = [p for p in dp if p['x'] < w / 2], [p for p in dp if p['x'] >= w / 2]
  rp = parse_sym(Path(L['std28_lib']) / B['recorder_f']); rw = max(p['x'] for p in rp)
  bitlab = lambda e: 'Z' if e is None else (e[0] if sg.s.width[e[0]] == 1 else
                                            (f'{e[0]}[{e[1] // sg.s.dims[e[0]][1]}][{e[1] % sg.s.dims[e[0]][1]}]'
                                             if e[0] in sg.s.dims else f'{e[0]}[{e[1]}]'))
  cons = [{'BS[23:0]': compact_label(','.join(bitlab(e) for e in word)), 'DAT_BS[23:0]': rec[k], 'CLK': 'CLK',
           SUPPLY: SUPPLY} for k, word in enumerate(words)]
  rl = [p for p in rp if p['x'] < rw / 2]
  x0 = snap(px + pw + lw(ins) + GAP + ST + lw([p['name'] for p in dl]) - min([p['x'] for p in dl] or [0]))
  y0 = snap(py0 - 10 - G.sym_box(dsym)[1])         # the DUT's top aligned with the first port (item 16iii)
  x = snap(x0 + max([p['x'] for p in dr] or [w]) + ST + lw([p['name'] for p in dr]) + GAP
           + ST + lw([c[p['name']] for c in cons for p in rl]) - min([p['x'] for p in rl] or [0]))
  # the cell
  g.emit('inst', sym=f'{L["lib_dir"]}/sym/{sg.name}.sym', x=x0, y=y0, name='DUT')
  for p in dp:
    g.stub_label(x0 + p['x'], y0 + p['y'], p['name'], p['x'] < w / 2)
  # the tie for the unused recorder bits: under the port column (item 10iv)
  tz = Path(L['std28_lib']) / L['tie_low']
  tx, ty = px + B['tie_dx'], y_last + S['gap']
  g.emit('inst', sym=L['tie_low'], x=tx, y=ty, name='TILO_Z')
  for p in parse_sym(tz):
    g.stub_label(tx + p['x'], ty + p['y'], 'Z' if p['name'] == 'OUT' else SUPPLY, p['x'] < 30)
  # recorders: an aligned grid, filled column by column, with the number of columns whose drawing (title block
  # included) comes nearest width:height 1.5..1.86 (fewer columns on a tie); item 16iii governs benches over item
  # 15 guideline 6 (CarrySave doc/dsp_generate.md, designer 2026-11-30)
  n = len(cons)
  rsym = Path(L['std28_lib']) / B['recorder_f']
  rbox = G.bbox([G.sym_box(rsym)] + [G.label_rect(p['x'] + (-ST if p['x'] < rw / 2 else ST), p['y'], 'X', p['x'] >= rw / 2)
                                     for p in rp])
  pitch = snap(rbox[3] - rbox[1] + 20)            # real recorder height (body, name, labels) + 20g: aligned rows
  ry0 = y0 + G.sym_box(dsym)[1] - G.sym_box(rsym)[1]   # recorders' tops aligned with the DUT's
  rr = max([len(r) * CW for r in rec] or [0]) + ST                         # right labels (DATA_k)
  ll = lw([c[p['name']] for c in cons for p in rl]) + ST                    # left labels
  colw = snap(rw + rr + GAP + ll)
  tx0, ty0 = L['title_xy']
  left, top, tright = tx0 - 160, ty0 - 25, tx0 + 1020
  rh = max(p['y'] for p in rp) + 20
  def ratio(cols):
    rows = -(-n // cols)
    right = max(tright, x + (cols - 1) * colw + rw + rr)
    bottom = max(ty + 60, ry0 + (rows - 1) * pitch + rh)
    r = (right - left) / (bottom - top)
    return 0 if 1.5 <= r <= 1.86 else min(abs(r - 1.5), abs(r - 1.86))
  cols = min(range(1, n + 1), key=lambda c: (round(ratio(c), 3), c))
  rows = -(-n // cols)
  for k, con in enumerate(cons):
    xk, yk = x + (k // rows) * colw, ry0 + (k % rows) * pitch
    g.lines.append(setTmplt(B['recorder_inst'], dict(sym=B['recorder_f'], x=xk, y=yk, name=f'BS24_{k}',
                                                     file=f'{g.name}_{k}.dat')))
    for p in rp:
      g.stub_label(xk + p['x'], yk + p['y'], con[p['name']], p['x'] < rw / 2)
  g.rec_cols = cols
  return g, '\n'.join(g.lines) + '\n', g.symbol()
