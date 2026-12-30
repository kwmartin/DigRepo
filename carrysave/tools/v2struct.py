"""Convert an xschem Verilog module (e.g. verilogParse ver_lib/<CELL>.v) into a structural cell file
(docs/procedures/flow.md 3.3), so that a cell's model starts from its real connections (plan
~/.claude/plans/signed-cmplx-schematic-gen.md 9.3 step 1).

  vy tools/v2struct.py NETLIST.v CELL OUT.yml [--sub CELL=FILE.yml ...]

- Pins are matched to the cell's symbol pin order (std28_lib .sym whose MODEL= is the module name).
- Each instance gets the built-in model of its module (MODEL_OF below) or, with --sub, the structural file
  of that sub-cell; a module with neither is reported and the file is not written.
- VSS / VDD used as a logic value become 1'b0 / 1'b1. Internal 2-D nets NAME[k][j] become NAME__k[j].
- A plain multi-bit net on a narrower pin takes its low bits (Verilog's rule) and is reported: this is how a
  1-bit net with a bus's name shows up (e.g. CLA20 CO on CR while CR[19:0] is a bus).
- Instances are sorted into evaluation order; registers (state models) count as driven from the start.
"""
import functools
import argparse, re, sys
from pathlib import Path
from string import Template

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'lib'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from arch_netlist import MODELS, STD28, SEQ, SUPPLY, parse_sym, pinkey   # noqa: E402
from arch_vcheck import expand, split_top                               # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
MODEL_OF = [                       # module name -> built-in model (first match)
  (r'DG_EXOR1_3X1|EXOR_3X1', 'xor3'), (r'AB_AC_BC', 'maj3'), (r'DG_EXOR1_2X1', 'xor2'),
  (r'DG_EXNOR1_2X1', 'xnor2'), (r'DG_TILO', 'tilo'), (r'DG_TIHI', 'tihi'), (r'DG_BUF\d+_1X1', 'buf'),
  (r'DG_INV\d+(_1X1)?', 'inv'), (r'CLA\d+', 'cla'), (r'CSA\d+_A3', 'csa_a3'), (r'CSA\d+_A2S1E', 'csa_a2s1e'),
  (r'CSA\d+_A2S1', 'csa_a2s1'), (r'KM_MX_(16|8)X1B', 'mux'), (r'DG_DX_4X2', 'dx'), (r'DG_LER_4X2', 'ler'), (r'DG_DR_3X2', 'dr'),
  # KM_RGE<n>: n DG_REG_3X1 on one buffered clock, INIT clears; DG_REG_3X1: D, R (clears), CLK, QP only (2026-12-15).
  # KM_REXS: DG_DEX_4X2 (clock-gated twin of DG_DX_4X2, same function). Until 2026-12-14 this comment stood at the
  # end of the KM_RE[GX]S line and swallowed the next four entries (KM_RGE24, KM_RG*, DG_DER_4X2, DG_TER_3X2).
  (r'KM_RE[GX]S\d+', 'regs'), (r'KM_RGE\d+', 'reg'), (r'DG_REG_3X1|DG_RG_3X1', 'dr'), (r'KM_RG\d+', 'rg'), (r'DG_DER_4X2', 'der'),
  (r'OUT_BUS\d+F?', 'rec'), (r'DG_TER_3X2', 'ter'), (r'DG_SE2DIFF_1X2|DG_SNGL2DIFF_1X2', 'se2diff'), (r'DG_NAND\d+_2X\d+', 'nand2'), (r'DG_NOR\d+_2X\d+', 'nor2'),
  (r'DG_JKER_4X2', 'jk'), (r'DG_TDR_6X2', 'tdr'), (r'DG_DIFF_BFR', 'dbuf'),       # 2026-12-24
]
# pin names a model accepts for one another (lib/arch_netlist.py dbuf, tdr)
SAME_PINS = {'dbuf': {'OP': 'QP', 'ON': 'QN'}, 'tdr': {'LI': 'D'}}
HEAD = '''# $name: structural file converted by CarrySave tools/v2struct.py from
# $src
# (the cell's real connections; a model of the cell, checked by tools/arch_vcheck.py and its bench).
$notes'''
INST = '''  - {name: $name, cell: $cell, level: $level, pins: {$pins}}
'''


@functools.lru_cache(maxsize=None)           # reads every symbol: once per process
def sym_index():
  """MODEL name -> std28_lib-relative .sym path. Preferred: the stem equal to the model, minus DG_; then one that
  begins with it (DG_INV1: INV1_1X1, not KM_INV_LNA, an analog cell that also carries MODEL=DG_INV1); then the first."""
  idx, best = {}, {}
  for d in ('km_lib/sym', 'diglib28/sym', 'cstmdig28/sym', 'rom16_lib/sym', 'rom8x20_lib/sym'):
    for f in sorted((STD28 / d).glob('*.sym')):
      m = re.search(r'MODEL=(\w+)', f.read_text(errors='replace'))
      model = m[1] if m else f.stem
      rel = f'{d}/{f.name}'
      base = re.sub(r'^DG_', '', model)
      rank = 2 if f.stem == base else 1 if f.stem.startswith(base + '_') else 0
      if model not in idx or rank > best[model] or rank == best[model] == 2:
        idx[model], best[model] = rel, rank
  return idx


@functools.lru_cache(None)
def pin_names(sym):
  return [pinkey(p['name'])[0] for p in parse_sym(STD28 / sym)]


def placed(text, cell):
  """{instance: symbol} as drawn in the schematic of module CELL (its `// sch_path:` line in the Verilog TEXT); {} without one."""
  m = re.search(rf'^// sch_path: (\S+/{re.escape(cell)}\.sch)\s*$', text, re.M)
  if not m or not Path(m[1]).exists(): return {}
  return {n: s for s, n in re.findall(r'^C \{([^}]+)\} \S+ \S+ \S+ \S+ \{name=([^\s}\[]+)', Path(m[1]).read_text(errors='replace'), re.M)}


def symbol_of(mod, iname, idx, drawn):
  """The symbol of instance INAME of module MOD: the one its schematic places. Several cells share one Verilog module
  (DG_SNGL2DIFF_1X2: S2DIFF_1X2, S2D2_1X2, KM_S2D_1X2, ...), with different transistors and so different timing and power
  (TST_CNTR8D, 2026-12-24). sym_index()'s choice when there is no schematic, or when the symbol drawn is of another module or
  its pins have other names than the model knows."""
  guess = idx[mod]
  sym = drawn.get(iname) or drawn.get(re.sub(r'_\d+$', '', iname))       # INV_0: element 0 of the array INV
  if not sym or sym == guess or not (STD28 / sym).exists(): return guess
  m = re.search(r'MODEL=(\w+)', (STD28 / sym).read_text(errors='replace'))
  if (m[1] if m else Path(sym).stem) != mod: return guess
  same = SAME_PINS.get(next((mm for pat, mm in MODEL_OF if re.fullmatch(pat, mod)), None), {})
  names = lambda s: {same.get(k, k) for k in pin_names(s)}
  return sym if names(sym) == names(guess) else guess


def by_pin(order, args):
  """[bits] per symbol pin of an instance's connections `args`; order: [(pin, width)]. A pin of several nets ('OP,ON',
  'VDD,VSS') is one pin of the symbol but one connection per net in the Verilog; matched one to one, every pin after
  it got its neighbour's net (TST_KM_SCRMBLR, TST_CNTR8D, 2026-12-24)."""
  rest, out = [expand(x) for x in split_top(args)], []
  for k, _ in order:
    if not rest: break
    bits = rest.pop(0)
    while ',' in k and len(bits) <= k.count(',') and rest: bits = bits + rest.pop(0)
    out.append(bits)
  return out


def down_to_0(body):
  """The module text BODY with every 1-D bus that counts up (CLK[1:4]) and every port that does not end at 0 (BTS[17:16])
  renumbered to [n-1:0] by position, in its declaration and wherever it is used: Verilog connects by position, Struct counts from 0
  (TST_QD_DDFS24, 2026-12-30). CLK[1] of CLK[1:4] is its leftmost bit, so it becomes CLK[3]. An inner net such as WB[26:4]
  keeps its numbers."""
  for port, a, b, n in re.findall(r'^\s*(input |output )?wire \[(\d+):(\d+)\]\s*(\w+)\s*[;,]?\s*$', body, re.M):
    a, b = int(a), int(b)
    if b == 0 or a >= b and not port: continue
    at = lambda i: str(abs(int(i) - b))
    body = re.sub(rf'\b{n}\[(\d+)(?::(\d+))?\]', lambda m: f'{n}[{at(m[1])}' + (f':{at(m[2])}]' if m[2] else ']'), body)
    body = re.sub(rf'wire \[{a}:{b}\](\s*{n}\b)', rf'wire [{abs(a - b)}:0]\1', body)
  return body


def module(text, name, keep=False):
  """(ports, wires, instances) of module NAME; keep: bus ranges as drawn (draw mode), else see down_to_0."""
  m = re.search(rf'^module {name}\b(.*?)^endmodule', text, re.S | re.M)
  if not m: sys.exit(f'module {name} not found')
  body = m[1] if keep else down_to_0(m[1])
  ports = []
  for d, w, n in re.findall(r'^\s*(input|output) wire (\[[^ ]*\] )?\s*(\w+(?:,\w+)*)', body, re.M):
    dims = [int(a) - int(b) + 1 for a, b in re.findall(r'\[(\d+):(\d+)\]', w or '')]
    for part in (n.split(',') if n != SUPPLY else [n]):   # 'OP,ON' -> OP, ON
      ports.append((d, part, dims))
  wires = {n: int(a) - int(b) + 1 for a, b, n in re.findall(r'^wire \[(\d+):(\d+)\] (\w+) ;', body, re.M)}
  insts = re.findall(r'^(\w+)(?: #\(.*?\))?\s+(\w+) \((.*?)\);\s*$', body, re.M | re.S)
  return ports, wires, insts


def compress(bits):
  """MSB-first bit names -> '{A[7:4], B, 1'b0}' style text."""
  parts = []
  for b in bits:
    m = re.fullmatch(r'(\w+(?:\[\d+\])?)\[(\d+)\]', b)     # NAME[j] or one element of a 2-D bus, NAME[k][j]
    if m and parts and parts[-1][0] == m[1] and parts[-1][2] == int(m[2]) + 1:
      parts[-1][2] = int(m[2]); continue
    parts.append([m[1], int(m[2]), int(m[2])] if m else [b, None, None])
  txt = [p[0] if p[1] is None else (f'{p[0]}[{p[1]}]' if p[1] == p[2] else f'{p[0]}[{p[1]}:{p[2]}]') for p in parts]
  return txt[0] if len(txt) == 1 else '{' + ', '.join(txt) + '}'


def rows2d(expr):
  """Consecutive rows of one 2-D net, '{KC[15][23:0], KC[14][23:0], ..., KC[0][23:0]}', joined as Struct writes them,
  'KC[15:0][23:0]' (draw mode keeps 2-D names); anything else is returned unchanged."""
  parts = [x.strip() for x in expr.strip('{}').split(',')]
  m = [re.fullmatch(r'(\w+)\[(\d+)\]\[(\d+:\d+)\]', x) for x in parts]
  if len(parts) < 2 or not all(m) or len({(x[1], x[3]) for x in m}) != 1: return expr
  rows = [int(x[2]) for x in m]
  if rows != list(range(rows[0], rows[0] - len(rows), -1)): return expr
  return f'{m[0][1]}[{rows[0]}:{rows[-1]}][{m[0][3]}]'


def convert(netlist, cell, subs=None, state=(), lut=None, models=None, draw=False):
  """The structural YAML text of module CELL in the Verilog file NETLIST, and its notes.
  subs: {module: structural file} (written into `file:`); state: modules whose outputs come from registers;
  lut(module) -> {'table': {out: int}} or None: a gate with no built-in model becomes a `lut` cell
  (tools/port_bench.py); models: {module: model} chosen by the caller, before MODEL_OF. Raises ValueError
  listing every instance that has neither a model nor a file. draw: for drawing a schematic only (tools/roundtrip.py):
  such an instance becomes a black box (its symbol's pins, no model), 2-D nets keep their names NAME[k][j], and the
  file is marked `draw_only: true` (not for simulation)."""
  subs, models = subs or {}, models or {}
  class A: pass
  a = A(); a.netlist, a.cell, a.state = str(netlist), cell, list(state)
  ports, wires, insts = module(Path(a.netlist).read_text(), a.cell, keep=draw)
  wires.update({n: d[0] for _, n, d in ports if len(d) == 1})        # 1-D ports are nets too
  idx = sym_index()
  dims2 = {n: d for _, n, d in ports if len(d) == 2}
  pnames = {n for _, n, _ in ports}
  notes, cells, rows, missing = [], {}, [], []
  src_text, pin_dir = Path(a.netlist).read_text(), {}
  drawn = placed(src_text, cell)

  def bit(b):
    if b in ('VSS', 'VDD'): return "1'b0" if b == 'VSS' else "1'b1"
    m = re.fullmatch(r'(\w+)\[(\d+)\]\[(\d+)\]', b)
    if m and m[1] not in pnames and not draw: return f'{m[1]}__{m[2]}[{m[3]}]'
    return b

  for mod, iname, args in insts:
    model = models.get(mod) or next((mm for pat, mm in MODEL_OF if re.fullmatch(pat, mod)), None)
    if mod not in idx: missing.append(f'{iname}: no symbol with MODEL={mod}'); continue
    table = lut(mod) if (model is None and mod not in subs and lut) else None
    if table: model = 'lut'
    if model is None and mod not in subs and not draw: missing.append(f'{iname}: {mod} has no model and no --sub file'); continue
    sym = symbol_of(mod, iname, idx, drawn)
    spins = parse_sym(STD28 / sym)
    order = [pinkey(p['name']) for p in spins]
    cname = Path(sym).stem
    cd = {'sym': sym}
    pin_dir[cname] = {pinkey(p['name'])[0]: p['dir'] for p in spins}
    ranges = [re.fullmatch(r'\w+\[(\d+):(\d+)\]', p['name']) for p in spins]
    if mod in subs and (any(re.fullmatch(r'\w+\[\d+\]', k) for k, _ in order) or not draw and any(r and r[2] != '0' for r in ranges)) and re.search(rf'^module {mod}\b', src_text, re.M):
      # one symbol pin per row of a 2-D bus, D[15][19:0]: the flow (verilogParse fix_row_bus_ports) names the
      # module's port D15_, and Struct read the unmatched name as 0 (KM_MX_16X20, 2026-12-15). The cell's pins
      # are then taken from its own file (no `sym`), under the module's port names, matched by position.
      # The same for a symbol with a pin like CLK[1:4] or BTS[17:16], which down_to_0 renumbered in the module.
      sp = module(src_text, mod)[0]
      if len(sp) == len(order):
        order = [(SUPPLY, 2) if k == SUPPLY else (n, w) for (k, w), (_, n, _) in zip(order, sp)]
        pin_dir[cname] = {n: 'in' if d == 'input' else 'out' for d, n, _ in sp}
        del cd['sym']
        note = f'# {cname} ({sym}): pins named as the ports of module {mod}'
        if note not in notes: notes.append(note)
    if mod in subs: cd['file'] = subs[mod]
    if model: cd['model'] = model
    if table: cd['inputs'] = list(table['inputs']); cd['table'] = dict(table['table'])
    if model in SEQ or mod in a.state or (draw and model is None and mod not in subs): cd['state'] = True   # draw: a black box may hide registers
    cells[cname] = cd
    av = by_pin(order, args)
    pins, outs, ins = {}, [], []
    for (k, w), bits in zip(order, av):
      if k == SUPPLY: continue
      if len(bits) == 1 and bits[0] in wires and wires[bits[0]] > w:
        notes.append(f'# {iname}.{k}: {w}-bit pin on the {wires[bits[0]]}-bit net {bits[0]}: low bits (Verilog rule)')
        bits = [f'{bits[0]}[{i}]' for i in reversed(range(w))]
      elif len(bits) == 1 and bits[0] in wires and w > 1:
        bits = [f'{bits[0]}[{i}]' for i in reversed(range(wires[bits[0]]))]
      pins[k] = compress([bit(b) for b in bits])
      if draw: pins[k] = rows2d(pins[k])
    rows.append((iname, cname, pins, order, av))
  if missing:
    raise ValueError(f'{a.cell}: not written:\n  ' + '\n  '.join(missing))
  # evaluation order: an instance after the drivers of its inputs (state outputs count as driven)
  net_of = lambda e: set(re.findall(r'([A-Za-z_]\w*)(?:\[|\b)', re.sub(r"\d+'b[01]+", '', e)))
  drv = {}
  for iname, c, pins, *_ in rows:
    for k, e in pins.items():
      if pin_dir[c][k] == 'out':
        for n in net_of(e): drv.setdefault(n, set()).add(iname)
  state = {r[0] for r in rows if cells[r[1]].get('state')}
  done, order_out, left = set(), [], list(rows)
  while left:
    for r in left:
      need = set().union(*[net_of(e) for k, e in r[2].items() if pin_dir[r[1]][k] == 'in'] or [set()])
      if all(drv.get(n, set()) <= done | state | {r[0]} for n in need):
        order_out.append(r); done.add(r[0]); left.remove(r); break
    else:
      if draw: order_out += left; break            # black boxes hide their registers: order does not matter for drawing
      raise ValueError(f'{a.cell}: combinational loop among: ' + ', '.join(r[0] for r in left))
  level = {}
  for iname, c, pins, *_ in order_out:
    need = set().union(*[net_of(e) for k, e in pins.items() if pin_dir[c][k] == 'in'] or [set()])
    srcs = [level[d] for n in need for d in drv.get(n, ()) if d in level and d not in state]
    level[iname] = 0 if iname in state else 1 + max(srcs, default=0)
  # file
  io = lambda d: ''.join(
    f'\n  - {{name: "{n}", width: {dd if len(dd) == 2 else (dd[0] if dd else 1)}}}'
    for dr, n, dd in ports if dr == d and n != SUPPLY) or ' []'   # no inputs: a table word (WRD_xxxxx); on the key's line for the Rust reader
  out = setTmplt(HEAD, dict(name=a.cell, src=a.netlist, notes='\n'.join(notes) + ('\n' if notes else '')))
  out += f'block: {{name: {a.cell}}}\n' + ('draw_only: true\n' if draw else '') + f'inputs:{io("input")}\noutputs:{io("output")}\ncells:\n'
  for c, d in cells.items():
    out += f'  {c}: {{' + ', '.join(f'{k}: {v}' for k, v in d.items()) + '}\n'
  out += 'instances:\n'
  for iname, c, pins, *_ in order_out:
    out += setTmplt(INST, dict(name=iname, cell=c, level=level[iname],
                               pins=', '.join(f'"{k}": "{v}"' for k, v in pins.items())))
  return out, notes, len(order_out), len(cells)


def main():
  ap = argparse.ArgumentParser()
  ap.add_argument('netlist'); ap.add_argument('cell'); ap.add_argument('out')
  ap.add_argument('--sub', action='append', default=[], help='CELL=FILE.yml: use a structural file for CELL')
  ap.add_argument('--state', action='append', default=[], help='CELL whose outputs come from registers')
  ap.add_argument('--draw', action='store_true', help='for drawing only: sub-cells without a model become black boxes')
  a = ap.parse_args()
  try:
    out, notes, ni, nc = convert(a.netlist, a.cell, dict(s.split('=', 1) for s in a.sub), a.state, draw=a.draw)
  except ValueError as e:
    sys.exit(str(e))
  Path(a.out).write_text(out)
  print(f'wrote {a.out}: {ni} instances, {nc} cells' + (f'; {len(notes)} warnings' if notes else ''))
  for n in notes: print(' ', n)


if __name__ == '__main__':
  main()
