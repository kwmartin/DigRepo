"""Architecture netlist reader and bit-accurate simulator (the one reader, plan
~/.claude/plans/signed-cmplx-schematic-gen.md step 1; format in docs/procedures/flow.md 3.3).

  a = Arch('arch/km_coeff_mult4_signed.yml')
  r = a.run(C, SIG)            # inputs by position (order of the YAML `inputs`) or by name
  r['O']                       # every net, as a signed value
  a.fanout()                   # {(net, bit): number of cell inputs it drives}

Used by tools/km_signed_arch.py, tools/km_complex_arch.py and (through sys.path) SimLib.
"""
import os
import re
from pathlib import Path
from string import Template
import yaml
import copy_folders
import struct_params

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
TOK = re.compile(r"\s*(\d+'b[01]+|\d+|[A-Za-z_]\w*|[{}\[\],:])")
IDENT = re.compile(r"(?<![\w'$])([A-Za-z_]\w*(?:\$\{k\})?)")   # a net name, or NAME${k} in MUX inputs


def expand(b, ymldir):
  """An INST block: copy blocks `from`..`to` of file `src`, prefixing every net with NAME_ except the
  nets listed in `ports` (inner name -> outer expression name)."""
  src = yaml.safe_load((ymldir / b['src']).read_text())
  names = [x['name'] for x in src['blocks']]
  sel = src['blocks'][names.index(b['from']):names.index(b['to']) + 1]
  pfx, ports = b['name'] + '_', b['ports']
  ren = lambda e: IDENT.sub(lambda m: ports.get(m.group(1), pfx + m.group(1)), e)
  out = []
  for x in sel:
    out.append({**x, 'name': pfx + x['name'], 'in': {k: ren(v) for k, v in x['in'].items()},
                'out': {k: ren(v) for k, v in x['out'].items()}, 'note': f"{b['name']}: {x['note']}"})
  return out, src['cells']


def tokens(s):
  out, pos = [], 0
  s = s.strip()
  while pos < len(s):
    m = TOK.match(s, pos)
    if not m: raise ValueError(f'bad expression {s!r} at {pos}')
    out.append(m.group(1)); pos = m.end()
  return out


class Arch:
  def __init__(self, ymlfile):
    self.y = yaml.safe_load(Path(ymlfile).read_text())
    self.width = {n: d['width'] for n, d in self.y['inputs'].items()}
    self.alias = {}                    # WIRE output net -> list of source bits, LSB first
    self.blocks = []
    cells = {}
    for b in self.y['blocks']:
      if b['cell'] == 'INST':
        sub, c = expand(b, Path(ymlfile).parent); cells.update(c)
        for x in sub: self.addBlock(x)
      else:
        self.addBlock(b)
    self.y['cells'] = {**cells, **self.y['cells']}

  # ---- expressions -> list of bit refs (net, i) or ('1', v), LSB first ----
  def bits(self, s):
    t = tokens(s); r, p = self.item(t, 0)
    if p != len(t): raise ValueError(f'trailing tokens in {s!r}')
    return r

  def item(self, t, p):
    if t[p].isdigit() and p + 1 < len(t) and t[p + 1] == '{':
      n = int(t[p]); r, p = self.concat(t, p + 1); return r * n, p
    if t[p] == '{':
      return self.concat(t, p)
    if "'b" in t[p]:
      v = t[p].split("'b")[1]; n = int(t[p].split("'")[0])
      v = v.rjust(n, '0')
      return [('1', int(ch)) for ch in reversed(v)], p + 1
    name = t[p]; p += 1
    if name not in self.width: raise ValueError(f'net {name} used before it is driven')
    lo, hi = 0, self.width[name] - 1
    if p < len(t) and t[p] == '[':
      hi = lo = int(t[p + 1]); p += 2
      if t[p] == ':': lo = int(t[p + 1]); p += 2
      assert t[p] == ']'; p += 1
    if not (0 <= lo <= hi < self.width[name]): raise ValueError(f'{name}[{hi}:{lo}] out of range')
    src = self.alias.get(name)
    return [src[i] if src else (name, i) for i in range(lo, hi + 1)], p

  def concat(self, t, p):
    assert t[p] == '{'; p += 1; parts = []
    while True:
      r, p = self.item(t, p); parts.append(r)
      if t[p] == ',': p += 1; continue
      assert t[p] == '}'; return [b for part in reversed(parts) for b in part], p + 1

  # ---- blocks ----
  def addBlock(self, b):
    w, cell, pins = b['width'], b['cell'], {}
    def need(pin, n):
      if len(pins[pin]) != n: raise ValueError(f"{b['name']}.{pin}: {len(pins[pin])} bits, cell needs {n}")
    if cell == 'MUX':
      pins['SEL'] = self.bits(b['in']['SEL'])
      n = 1 << len(pins['SEL'])
      for k in range(n):
        pins[f'IN{k}'] = self.bits(setTmplt(b['in']['IN'], {'k': k})); need(f'IN{k}', w)
    else:
      for pin, e in b['in'].items(): pins[pin] = self.bits(e)
    if cell in ('WIRE', 'INV'): need('A', w)
    if cell == 'CLA': need('A', w); need('B', w); need('CI', 1)
    if cell in ('CSA_A3', 'CSA_A2S1', 'CSA_A2S1E'):
      for pin in 'ABC': need(pin, w)
    if cell == 'CSA_A2S1E': need('ENBL', 1)
    outw = {'S': w, 'CO': w + 1, 'Y': w}
    for pin, net in b['out'].items():
      self.width[net] = outw[pin]
      if cell == 'WIRE': self.alias[net] = pins['A']
    self.blocks.append((b, pins))

  # ---- simulation ----
  def run(self, *args, **kw):
    """Input values by position (in the order of the YAML `inputs`) or by name."""
    iv = dict(zip(self.y['inputs'], args)); iv.update(kw)
    v = {n: iv[n] & ((1 << self.y['inputs'][n]['width']) - 1) for n in self.y['inputs']}
    get = lambda refs: sum((r[1] if r[0] == '1' else (v[r[0]] >> r[1]) & 1) << i for i, r in enumerate(refs))
    for b, p in self.blocks:
      w, cell, o = b['width'], b['cell'], b['out']; m = (1 << w) - 1
      if cell == 'WIRE': continue
      if cell == 'INV': v[o['Y']] = ~get(p['A']) & m
      if cell == 'CLA': v[o['Y']] = (get(p['A']) + get(p['B']) + get(p['CI'])) & m
      if cell == 'MUX': v[o['Y']] = get(p['IN%d' % get(p['SEL'])])
      if cell in ('CSA_A3', 'CSA_A2S1', 'CSA_A2S1E'):
        a, bb, c = get(p['A']), get(p['B']), get(p['C'])
        cin = 0
        if cell == 'CSA_A2S1':
          c = ~c & m; cin = 1
        if cell == 'CSA_A2S1E':
          c = ~(c & (m if get(p['ENBL']) else 0)) & m; cin = 1
        v[o['S']] = a ^ bb ^ c
        v[o['CO']] = (((a & bb) | (a & c) | (bb & c)) << 1) | cin
    for net, refs in self.alias.items(): v[net] = get(refs)
    sg = lambda net: v[net] - (1 << self.width[net]) if v[net] >> (self.width[net] - 1) else v[net]
    return {n: sg(n) for n in v}

  # ---- fan-out: loads per source bit (WIRE blocks resolved to their sources) ----
  def fanout(self):
    f = {}
    for b, p in self.blocks:
      if b['cell'] == 'WIRE': continue
      for refs in p.values():
        for r in refs:
          if r[0] != '1': f[r] = f.get(r, 0) + 1
    return f


# =====================================================================================================
# Structural format (plan step 2): a cell is a list of library-cell instances whose pins are connected
# by bit expressions. One file per cell; the same file drives simulation (Struct.run), the schematic
# generator (SimLib tools/dsp_schematic.py) and the connectivity check. Format: docs/procedures/flow.md 3.3.
#
#   block:     {name: KM_CS_MULT3, desc: ...}
#   inputs:    [{name: SIG, width: 20}, {name: D, width: [16, 24]}]    # [16, 24] = D[15:0][23:0]
#   outputs:   [{name: S, width: 24}, ...]
#   cells:     {CSA20_A3: {sym: km_lib/sym/CSA20_A3.sym, model: csa_a3},
#               CSA16_A3: {file: csa16_a3.yml, model: csa_a3}}        # file: structure; model: fast sim
#   instances: [{name: CSA1, cell: CSA20_A3, level: 5, pins: {A: "{4{S0[15]}, S0[15:0]}", ...,
#                SUM: "S1[20:0]", CRY: "CY1[20:0]"}, note: ...}]
#
# Expressions: NET, NET[i], NET[hi:lo], NET[k][hi:lo] / NET[k] (2-D), NET[a:b][hi:lo] (2-D elements a..b,
# a first), N'bBITS, {x, y} (MSB first), N{x}. An instance named NAME[hi:lo] is an array of hi-lo+1
# instances (xschem rule): a pin whose expression has the pin's width is shared by all; one with
# count x width bits gives instance NAME[i] chunk i (LSB first); an expression with ${i} is filled in per
# instance (i = its index; 'k+m' indices are added, e.g. D[15:0][${i}+16]). Output pins drive nets or slices.
# =====================================================================================================
STD28 = copy_folders.local('/home/martin/.xschem/verilogParse/lib/std28_lib')
SUPPLY = 'VDD,VSS'
ARITH = re.compile(r'(\d+)\+(\d+)')             # 3+16 -> 19, after ${i} is filled in
PINRE = re.compile(r'([A-Za-z_]\w*?)((?:\[\d+(?::\d+)?\](?:_?\[\d+(?::\d+)?\])*)?)$')   # also ViewDraw's RC[15:0]_[24:0]


def parse_sym(path):
  """Pins of an xschem .sym, in sim_pinnumber order: name, dir, num, x, y."""
  pins = []
  for ln in Path(path).read_text().splitlines():
    m = re.match(r'B 5 (\S+) (\S+) (\S+) (\S+) \{(.*)\}', ln)
    if not m:
      continue
    pr = dict(re.findall(r'(\w+)=(\S+)', m[5]))
    pins.append({'name': pr['name'], 'dir': pr['dir'], 'num': int(pr.get('sim_pinnumber', 0)),
                 'x': (float(m[1]) + float(m[3])) / 2, 'y': (float(m[2]) + float(m[4])) / 2})
  return sorted(pins, key=lambda p: p['num'])


def pinkey(name):
  """'A[19:0]' -> ('A', 20); 'D[15][23:0]' -> ('D[15]', 24); 'D[15:0][23:0]' -> ('D', 384); 'CI' -> ('CI', 1)."""
  if name == SUPPLY:
    return SUPPLY, 0
  if ',' in name:                               # e.g. 'OP,ON': one pin of several 1-bit nets
    return name, name.count(',') + 1
  m = PINRE.fullmatch(name)
  base, idx = m[1], re.findall(r'\[(\d+)(?::(\d+))?\]', m[2])
  if not idx:
    return base, 1
  if len(idx) == 1:
    hi, lo = idx[0]
    return base, int(hi) - int(lo or hi) + 1
  (a, b), (hi, lo) = idx
  if b == '':                                   # D[15][23:0]: one element, its own pin
    return f'{base}[{a}]', int(hi) - int(lo or hi) + 1
  return base, (int(a) - int(b) + 1) * (int(hi) - int(lo or hi) + 1)


# ---- built-in models: {pin key: int} -> {pin key: int}; w = {pin key: width} ----
def _csa(p, w, inv, cin, enbl=False):
  n = w['A']; m = (1 << n) - 1
  a, b, c = p['A'], p['B'], p['C']
  if enbl:
    c = ~(c & (m if p['ENBL'] else 0)) & m
  elif inv:
    c = ~c & m
  s = a ^ b ^ c
  s |= ((s >> (n - 1)) & 1) << n                 # SUM[n]: buffered copy of SUM[n-1] (sign)
  return {'SUM': s, 'CRY': (((a & b) | (a & c) | (b & c)) << 1) | cin}


def _cla(p, w):
  n = w['A']; m = (1 << n) - 1
  t = p['A'] + p['B']
  g, pr = t >> n, int((p['A'] | p['B']) == m)   # P: AND over the bits of (A or B), as CLA1's OR2_2X1
  return {'S': (t + p['CI']) & m, 'CO': (t + p['CI']) >> n, 'G': g, 'P': pr}


def _mux(p, w):
  sel = p.get('S', p.get('SL'))
  out = 'OUT' if 'OUT' in w else 'O'
  if 'D' in w:                                    # one data bus, D[n-1:0] (one bit per entry)
    wo = w[out]
    return {out: (p['D'] >> (sel * wo)) & ((1 << wo) - 1)}
  return {out: p[f'D[{sel}]']}                    # one pin per entry, D[k][..]


def _inc(p, w):
  """Incrementer (KM_INC4, KM_INC8, ...): S = (A + CI) mod 2^n, CO the carry out, PN = not all A bits 1
  (the propagate, used by the parent's carry look-ahead); the carry-in pin is CI or INC. Certified against the
  cells' gate expansion by tools/port_bench.py (lib/port_certified.yaml)."""
  n = w['A']; m = (1 << n) - 1
  t = p['A'] + p.get('CI', p.get('INC', 0))
  return {'S': t & m, 'CO': t >> n, 'PN': int(p['A'] != m)}


def _lut(p, inputs, table):
  """A logic gate from its truth table (tools/gate_luts.py, from the gate's own Verilog module): the input
  index is sum(p[inputs[j]] << j), `inputs` the cell entry's list (the symbol's order, written out so that every
  port reads the same order); table = {output pin: int}, bit `index` of the int is that output's value (at most
  5 inputs: a table fits 32 bits)."""
  idx = sum(p[k] << j for j, k in enumerate(inputs))
  return {o: (t >> idx) & 1 for o, t in table.items()}


def model_out(cell, p, w):
  """The outputs of a built-in model; `lut` takes its table from the cell's entry (cells: {X: {model: lut, inputs:, table:}})."""
  if cell['model'] == 'lut':
    return _lut(p, cell['inputs'], cell['table'])
  return MODELS[cell['model']](p, w)


MODELS = {
  'xor3': lambda p, w: {'OUT': p['A'] ^ p['B'] ^ p['C']},
  'maj3': lambda p, w: {'OUT': (p['A'] & p['B']) | (p['A'] & p['C']) | (p['B'] & p['C'])},
  'xor2': lambda p, w: {'OUT': p['A'] ^ p['B']},
  'buf': lambda p, w: {'OUT': p['IN']},
  'inv': lambda p, w: {'OUT': ~p['IN'] & 1},
  'tilo': lambda p, w: {'OUT': 0},
  'tihi': lambda p, w: {'OUT': 1},
  'dtct_zero': lambda p, w: {'ZERO': int(p['D'] == 0)},   # KM_DTCT_ZERO: ZERO = 1 when D[7:0] == 0 (designer 2026-12-20)
  'mux': _mux,
  'reg': lambda p, w: {'QP': p['D']},             # steady state: the register holds its loaded input
  'jk': lambda p, w: {'QP': 0, 'QN': 1},          # update-pulse generator, idle (steady state)
  'xnor2': lambda p, w: {'OUT': ~(p['A'] ^ p['B']) & 1},
  'nand2': lambda p, w: {'OUT': ~(p['A'] & p['B']) & 1},
  'nor2': lambda p, w: {'OUT': ~(p['A'] | p['B']) & 1},
  'se2diff': lambda p, w: {'OUTP': p['IN'] if p.get('ENBL', p.get('E', 1)) else 0,
                           'OUTN': (~p['IN'] & 1) if p.get('ENBL', p.get('E', 1)) else 1},
  # DG_DIFF_BFR, differential buffer (designer 2026-12-24); its outputs are QP, QN (DIFF_BFR) or OP, ON (DIFF_BFR3A)
  'dbuf': lambda p, w: {'QP': p['DP'], 'QN': p['DN'], 'OP': p['DP'], 'ON': p['DN']},
  'der': lambda p, w: {'QP': p['D'], 'QN': ~p['D'] & 1},
  'ter': lambda p, w: {'QP': 0, 'QN': 1},
  'tdr': lambda p, w: {'QP': 0, 'QN': 1},
  'rg': lambda p, w: {'QP': p['D']},
  'rec': lambda p, w: {k: p.get('BS', 0) for k in w if k in ('DAT_BS', 'DATA')},   # a recorder without `state: true`; with it: SEQ below. The timed netlist leaves recorders out (timing_power.md rule 9b)
  'dx': lambda p, w: {'QP': p['D'], 'QN': ~p['D'] & 1},
  'ler': lambda p, w: {'QP': p['D'], 'QN': ~p['D'] & 1},
  'dr': lambda p, w: {'QP': p['D'], 'QN': ~p['D'] & 1},
  'regs': lambda p, w: {'QP': p['IN_'], 'QN': ~p['IN_'] & ((1 << w['IN_']) - 1)},
  'csa_a3': lambda p, w: _csa(p, w, False, 0),
  'csa_a2s1': lambda p, w: _csa(p, w, True, 1),
  'csa_a2s1e': lambda p, w: _csa(p, w, False, 1, enbl=True),
  'cla': _cla,
  'inc': _inc,
  'lut': lambda p, w: (_ for _ in ()).throw(ValueError('lut: called through model_out (needs the cell table)')),
}


# ---- sequential models for Struct.run_cycles (designer's rule, 2026-11-27): (out, next) where
# out(state, w) gives the outputs from the stored value and next(p, state, w) the value loaded at the clock
# edge (falling edge of CLK, from diglib28_vl.v: DG_DX_4X2 Q <= D, INIT high loads D0; DG_DR_3X2 Q <= D,
# R high clears; KM_REGS* are DX_4X2 banks with D0 = SET_ (0 if absent); KM_RGE24 Q <= D; JKER_4X2
# Q <= Q ? ~K : J, R clears).
def _m(w, k): return (1 << w[k]) - 1
SEQ = {
  'dx': (lambda st, w: {'QP': st, 'QN': ~st & 1}, lambda p, st, w: p['D0'] if p['INIT'] else p['D']),
  'dr': (lambda st, w: {'QP': st, 'QN': ~st & 1}, lambda p, st, w: 0 if p['R'] else p['D']),
  'regs': (lambda st, w: {'QP': st, 'QN': ~st & _m(w, 'QP')},
           lambda p, st, w: p.get('SET_', 0) if p['INIT'] else p['IN_']),
  'reg': (lambda st, w: {'QP': st}, lambda p, st, w: 0 if p['INIT'] else p['D']),
  'jk': (lambda st, w: {'QP': st, 'QN': ~st & 1},
         lambda p, st, w: 0 if p['R'] else ((~p['K'] & 1) if st else p['J'])),
  # KM_COEFF_GEN3 family (diglib28_vl.v): DG_DER_4X2 Q <= D on the falling edge of CP, R clears;
  # DG_TER_3X2 Q <= Q xor T, R clears; DG_RG_3X1 (KM_RG24 / KM_RG20 bits) Q <= D, R (INIT pin) clears.
  'der': (lambda st, w: {'QP': st, 'QN': ~st & 1}, lambda p, st, w: 0 if p['R'] else p['D']),
  'ter': (lambda st, w: {'QP': st, 'QN': ~st & 1}, lambda p, st, w: 0 if p['R'] else st ^ p['T']),
  # DG_TDR_6X2 (KM_CNTR4E): on the falling edge of CP Q <= L ? LI : Q xor T, R clears (designer 2026-12-24);
  # LI is called D on TLDR_6X2, the same circuit
  'tdr': (lambda st, w: {'QP': st, 'QN': ~st & 1}, lambda p, st, w: 0 if p['R'] else p.get('LI', p.get('D')) if p['L'] else st ^ p['T']),
  'rg': (lambda st, w: {'QP': st}, lambda p, st, w: 0 if p['INIT'] else p['D']),
  # LER_4X2 (cstmdig28, model DG_LER_4X2 in std28_lib diglib28_vl.v, designer 2026-11-29): load-enable register;
  # on the falling edge of CLK Q <= L ? D : Q; R high loads D at once (posedge R) and at every edge while high.
  'ler': (lambda st, w: {'QP': st, 'QN': ~st & 1}, lambda p, st, w: p['D'] if (p['R'] or p['L']) else st),
  # recorder (OUT_BUS20, OUT_BUS24 in std28_lib: always @(negedge CLK) DATA <= BS): its output is the recorded bus
  # one period late (designer 2026-12-22)
  'rec': (lambda st, w: {k: st for k in w if k in ('DAT_BS', 'DATA')}, lambda p, st, w: p['BS']),
}
CLEAR = {'dr': 'R', 'der': 'R', 'ter': 'R', 'tdr': 'R', 'rg': 'INIT', 'reg': 'INIT', 'jk': 'R'}   # active-high clear pin
ALOAD = {'dx': ('INIT', 'D0'), 'regs': ('INIT', 'SET_'), 'ler': ('R', 'D')}   # active-high async load (diglib28_vl.v DG_DX_4X2:
                                                           # always @(negedge CLK or posedge INIT)): pin, value
CLOCK = {'ler': 'CLK', 'dx': 'CLK', 'dr': 'CLK', 'regs': 'CLK', 'reg': 'CLK', 'jk': 'CLK', 'der': 'CP', 'ter': 'CP', 'tdr': 'CP', 'rg': 'CLK', 'rec': 'CLK'}


def _split(p, sub):
  """Inputs for a sub-cell: a comma pin 'A,B' of the symbol -> the sub-file's inputs A, B (MSB first)."""
  q = {}
  for k, v in p.items():
    names = k.split(',') if ',' in k else [k]
    for i, n in enumerate(names):
      q[n] = (v >> (len(names) - 1 - i)) & 1 if len(names) > 1 else v
  return q


def _join(out, pins):
  """Outputs of a sub-cell -> the symbol's pins, joining separate outputs into a comma pin."""
  for k in pins:
    if ',' in k and k not in out:
      names = k.split(',')
      out[k] = sum(out[n] << (len(names) - 1 - i) for i, n in enumerate(names))
  return out


class Struct:
  """A structural cell file: check it, simulate it, list its connections."""
  cache = {}

  def __init__(self, ymlfile, use_models=True, swift=None, params=None):
    self.swift = swift                         # None: CARRYSAVE_SWIFT, else Swift; True / False / 'check' (lib/swift_struct.py)
    self.source, self.params = Path(ymlfile), dict(params or {})
    self.path = struct_params.resolve(self.source, self.params)   # with parameters: the file written with their values
    self.y = yaml.safe_load(self.path.read_text())
    self.name = self.y['block']['name']
    self.use_models = use_models
    self.width, self.dims = {}, {}
    for io in self.y['inputs'] + self.y['outputs']:
      wd = io['width']
      if isinstance(wd, list):
        self.dims[io['name']] = tuple(wd); wd = wd[0] * wd[1]
      self.width[io['name']] = wd
    self.inputs = [i['name'] for i in self.y['inputs']]
    self.outputs = [o['name'] for o in self.y['outputs']]
    self.cells = {c: self.cellPins(c, d) for c, d in self.y['cells'].items()}
    self.declare()
    self.late, self.bufin = [], {}
    self.insts = [self.connect(b) for b in self.y['instances']]
    # a cell clocked by a differential pair (KM_CNTR4E) has inputs CP, CN and no CLK: CP is its CLK, CN the complement
    pair = 'CLK' not in self.inputs and 'CP' in self.inputs
    self.mainclk = {'CP'} if pair else {'CLK'} if 'CLK' in self.inputs else set()
    self.midclk = {'CN'} if pair and 'CN' in self.inputs else set()
    for _ in range(4):
      for it in self.insts:
        m = self.y['cells'][it['b']['cell']].get('model')
        src = {'buf': ('IN', 'OUT'), 'se2diff': ('IN', 'OUTP'), 'dbuf': ('DP', 'QP' if 'QP' in it['con'] else 'OP')}.get(m)
        if src and src[0] in it['con'] and it['con'][src[0]][0][0][0] in self.mainclk:
          for ch in it['con'][src[1]]:
            self.mainclk.add(ch[0][0])
        inv = {'se2diff': ('IN', 'OUTN'), 'inv': ('IN', 'OUT'), 'dbuf': ('DP', 'QN' if 'QN' in it['con'] else 'ON')}.get(m)   # complement of CLK: falls mid-period
        if inv and inv[0] in it['con'] and it['con'][inv[0]][0][0][0] in self.mainclk:
          for ch in it['con'][inv[1]]:
            self.midclk.add(ch[0][0])
    for name, pin, refs in self.late:
      miss = [r for r in refs if r not in self.driver]
      if miss: raise ValueError(f'{self.name}: {name}.{pin}: {miss[0][0]}[{miss[0][1]}] never driven')
    for o in self.outputs:
      miss = [i for i in range(self.width[o]) if (o, i) not in self.driver]
      if miss: raise ValueError(f'{self.name}: output {o} bits {miss} not driven')

  # ---- cells ----
  def cellPins(self, c, d):
    """{pin key: (width, dir)} in symbol order, from the .sym or, for a new cell, its YAML file."""
    if 'sym' in d and (STD28 / d['sym']).exists():
      pins = {}
      for p in parse_sym(STD28 / d['sym']):
        k, wd = pinkey(p['name'])
        if k != SUPPLY: pins[k] = (wd, p['dir'])
      return pins
    if 'file' in d:
      sub = self.sub(c)
      return {**{i: (sub.width[i], 'in') for i in sub.inputs}, **{o: (sub.width[o], 'out') for o in sub.outputs}}
    raise ValueError(f'{c}: needs an existing sym or a file')

  def sub(self, c):
    f = (self.path.parent / self.y['cells'][c]['file']).resolve()
    key = (f, self.use_models)
    if key not in Struct.cache: Struct.cache[key] = Struct(f, self.use_models)
    return Struct.cache[key]

  # ---- nets: widths from the output connections, then drivers ----
  def declare(self):
    for b in self.y['instances']:
      for pin, e in b['pins'].items():
        if self.cells[b['cell']][pin][1] != 'out': continue
        if re.match(r'\s*\{?\s*(\w+)', e)[1] in self.dims: continue    # a declared 2-D output, e.g. D[5][23:0]
        m2 = re.fullmatch(r'\s*(\w+)\[(\d+):(\d+)\]\[(\d+):(\d+)\]\s*', e)   # an internal 2-D net, NAME[15:0][23:0]
        if m2:
          if m2[1] in self.inputs: raise ValueError(f"{b['name']}.{pin} drives the input {m2[1]}")
          self.dims[m2[1]] = (int(m2[2]) + 1, int(m2[4]) + 1)
          self.width[m2[1]] = self.dims[m2[1]][0] * self.dims[m2[1]][1]
          continue
        parts = re.split(r'\s*,\s*', e.strip('{} '))
        for part in parts:
          m = re.fullmatch(r'([A-Za-z_]\w*)(?:\[(\d+)(?::(\d+))?\])?', part.strip())
          if not m: raise ValueError(f"{b['name']}.{pin}: output {e!r} must be nets or slices")
          # a plain name alone takes the pin's width; inside a concatenation it is one bit
          wd = int(m[2]) + 1 if m[2] else (self.cells[b['cell']][pin][0] if len(parts) == 1 else 1)
          if m[1] in self.inputs: raise ValueError(f"{b['name']}.{pin} drives the input {m[1]}")
          self.width[m[1]] = max(self.width.get(m[1], 0), wd)
    self.driver = {(i, k): None for i in self.inputs for k in range(self.width[i])}
    # state cells (registers, the update-pulse JK): their outputs exist before they are evaluated,
    # so a feedback path (JK K = its own QP) is allowed; evaluated in list order like the rest
    self.state = set()
    for b in self.y['instances']:
      if self.y['cells'][b['cell']].get('state'):
        for pin, e in b['pins'].items():
          if self.cells[b['cell']][pin][1] == 'out':
            for r in self.bits(e): self.driver[r] = ('state', b['name']); self.state.add(r)

  def bits(self, s):
    t = tokens(s); r, p = self.item(t, 0)
    if p != len(t): raise ValueError(f'trailing tokens in {s!r}')
    return r

  def item(self, t, p):
    if t[p].isdigit() and p + 1 < len(t) and t[p + 1] == '{':
      n = int(t[p]); r, p = self.concat(t, p + 1); return r * n, p
    if t[p] == '{':
      return self.concat(t, p)
    if "'b" in t[p]:
      n, v = t[p].split("'b"); v = v.rjust(int(n), '0')
      return [('1', int(ch)) for ch in reversed(v)], p + 1
    name = t[p]; p += 1
    if name not in self.width: raise ValueError(f'{self.name}: net {name} not driven')
    idx = []
    while p < len(t) and t[p] == '[':
      a = b = int(t[p + 1]); p += 2
      if t[p] == ':': b = int(t[p + 1]); p += 2
      assert t[p] == ']'; p += 1; idx.append((a, b))
    if name in self.dims:                         # 2-D: [k] or [a:b], then optional [hi:lo]
      n, w = self.dims[name]
      (a, b), (hi, lo) = (idx + [(w - 1, 0)])[:2] if idx else ((n - 1, 0), (w - 1, 0))
      ks = range(b, a + 1)
      return [(name, k * w + j) for k in ks for j in range(lo, hi + 1)], p
    hi, lo = idx[0] if idx else (self.width[name] - 1, 0)
    if not 0 <= lo <= hi < self.width[name]: raise ValueError(f'{self.name}: {name}[{hi}:{lo}] out of range')
    return [(name, k) for k in range(lo, hi + 1)], p

  def concat(self, t, p):
    assert t[p] == '{'; p += 1; parts = []
    while True:
      r, p = self.item(t, p); parts.append(r)
      if t[p] == ',': p += 1; continue
      assert t[p] == '}'; return [b for part in reversed(parts) for b in part], p + 1

  # ---- instances ----
  def connect(self, b):
    m = re.fullmatch(r'(\w+)\[(\d+):(\d+)\]', b['name'])
    lo, n = (int(m[3]), int(m[2]) - int(m[3]) + 1) if m else (0, 1)
    pins = self.cells[b['cell']]
    if set(b['pins']) != set(pins):
      raise ValueError(f"{b['name']}: pins {sorted(b['pins'])} != cell {b['cell']} pins {sorted(pins)}")
    con = {}
    for pin, e in b['pins'].items():
      wd, d = pins[pin]
      if '${i}' in e:                             # per-instance template: ${i} = instance index
        chunks = [self.bits(ARITH.sub(lambda q: str(int(q[1]) + int(q[2])), setTmplt(e, {'i': lo + i})))
                  for i in range(n)]
        refs = [r for ch in chunks for r in ch]
        if any(len(ch) != wd for ch in chunks):
          raise ValueError(f"{b['name']}.{pin}: template gives {len(chunks[0])} bits for a {wd}-bit pin")
      else:
        refs = self.bits(e)
        if len(refs) not in (wd, n * wd):
          raise ValueError(f"{b['name']}.{pin}: {len(refs)} bits for a {wd}-bit pin x {n}")
        chunks = [refs] * n if len(refs) == wd else [refs[i * wd:(i + 1) * wd] for i in range(n)]
      if d == 'in' and not self.y['cells'][b['cell']].get('state'):
        for r in refs:
          if r[0] != '1' and r not in self.driver:
            raise ValueError(f"{b['name']}.{pin}: {r[0]}[{r[1]}] used before it is driven")
      elif d == 'in':                             # a register's input may be driven later in the list
        self.late.append((b['name'], pin, [r for r in refs if r[0] != '1']))
      con[pin] = chunks
    for pin, chunks in con.items():
      if pins[pin][1] != 'out': continue
      for i, ch in enumerate(chunks):
        for k, r in enumerate(ch):
          par = self.y['cells'][b['cell']].get('model') == 'buf' and self.bufin.get(r) == con['IN'][i]
          if r in self.state and self.driver[r] == ('state', b['name']):
            pass
          elif par:                                 # parallel identical buffers (more drive): allowed
            continue
          elif r in self.driver and self.driver[r] is not None or r[0] in self.inputs:
            raise ValueError(f"{b['name']}.{pin}: {r[0]}[{r[1]}] driven twice")
          self.driver[r] = (b['name'], i + lo, pin, k)
          if self.y['cells'][b['cell']].get('model') == 'buf':
            self.bufin[r] = con['IN'][i]
    return {'b': b, 'n': n, 'lo': lo, 'con': con, 'pins': pins}

  # ---- simulation ----
  def run(self, *args, **kw):
    iv = dict(zip(self.inputs, args)); iv.update(kw)
    v = {k: iv[k] & ((1 << self.width[k]) - 1) for k in self.inputs}
    get = lambda refs: sum((r[1] if r[0] == '1' else (v.get(r[0], 0) >> r[1]) & 1) << i for i, r in enumerate(refs))
    for it in self.insts:
      cell = self.y['cells'][it['b']['cell']]
      w = {k: x[0] for k, x in it['pins'].items()}
      for i in range(it['n']):
        p = {k: get(ch[i]) for k, ch in it['con'].items() if it['pins'][k][1] == 'in'}
        if 'model' in cell and (self.use_models or 'file' not in cell):
          out = model_out(cell, p, w)
        else:
          sub = self.sub(it['b']['cell'])
          out = sub.run(**_split(p, sub))
          out = _join(out, it['pins'])
        for k, ch in it['con'].items():
          if it['pins'][k][1] != 'out': continue
          val = out[k]
          for j, r in enumerate(ch[i]):
            bit = (val >> j) & 1
            v[r[0]] = (v.get(r[0], 0) & ~(1 << r[1])) | (bit << r[1])
    return {k: v.get(k, 0) for k in self.width}

  # ---- clocked simulation: one call = one clock period ----
  def step(self, inp, state):
    """One clock period (designer's rule, 2026-11-27: logic from the inputs and register outputs, then the
    registers load at the falling edge of CLK). Registers whose clock pin comes from CLK through buffers
    (self.mainclk) load at every period boundary; a register on a derived clock (PH[k], UPD, ...) loads at a
    boundary only if its clock net falls (1 in the period before, 0 in this one), taking its input from the
    period before the edge. An active clear (R / INIT high) forces the output to 0 within the period. The
    logic is re-evaluated until clears and derived loads settle. Returns (all nets, next state)."""
    st = {k: v for k, v in state.items() if not (isinstance(k, tuple) and k and k[0] in ('cprev', 'dprev'))}
    v = {}
    get = lambda refs: sum((r[1] if r[0] == '1' else (v.get(r[0], 0) >> r[1]) & 1) << i for i, r in enumerate(refs))
    def put(it, i, out):
      for k, ch in it['con'].items():
        if it['pins'][k][1] != 'out': continue
        for j, r in enumerate(ch[i]):
          v[r[0]] = (v.get(r[0], 0) & ~(1 << r[1])) | (((out[k] >> j) & 1) << r[1])
    seqs, moore, subst = [], [], {}
    for it in self.insts:
      cell = self.y['cells'][it['b']['cell']]
      w = {k: x[0] for k, x in it['pins'].items()}
      if cell.get('state') and 'file' in cell and not (self.use_models and cell.get('model') in SEQ):
        moore.append(it)
      elif cell.get('model') in SEQ and cell.get('state'):
        seqs.append((it, cell, w))
    def evaluate(forced):
      v.clear(); v.update({k: inp.get(k, 0) & ((1 << self.width[k]) - 1) for k in self.inputs})
      for it, cell, w in seqs:
        for i in range(it['n']):
          key = (it['b']['name'], i)
          put(it, i, SEQ[cell['model']][0](forced.get(key, st.get(key, 0)), w))
      for it in moore:
        sub = self.sub(it['b']['cell'])
        for i in range(it['n']):
          out, _ = sub.step({}, state.get((it['b']['name'], i), {}))
          put(it, i, _join(out, it['pins']))
      for it in self.insts:
        cell = self.y['cells'][it['b']['cell']]
        if cell.get('state') and ('file' in cell or cell.get('model') in SEQ): continue
        w = {k: x[0] for k, x in it['pins'].items()}
        for i in range(it['n']):
          p = {k: get(ch[i]) for k, ch in it['con'].items() if it['pins'][k][1] == 'in'}
          key = (it['b']['name'], i)
          if 'file' in cell and not (self.use_models and 'model' in cell):
            sub = self.sub(it['b']['cell'])
            out, subst[key] = sub.step(_split(p, sub), state.get(key, {}))
            out = _join(out, it['pins'])
          else:
            out = model_out(cell, p, w)
          put(it, i, out)
    pin_of = lambda it, i, pin: get(it['con'][pin][i]) if pin in it['con'] else 0
    clk_net = lambda it, i, m: (it['con'].get(CLOCK.get(m, 'CLK')) or [[('', 0)]])[i][0][0]
    forced, cprev = {}, {}                        # forced: state held by an active async clear or load
    dprev = {}
    if not state:                                 # power-up (diglib28_vl.v initial blocks): DG_DX_4X2 starts at
      for it, cell, w in seqs:                    # D0 (KM_REGS* at SET_); every other flip-flop at 0
        d0 = {'dx': 'D0', 'regs': 'SET_', 'ler': 'D'}.get(cell['model'])   # DG_LER_4X2: initial STATE = D
        if d0 and d0 in it['con']:
          for i in range(it['n']):
            st[(it['b']['name'], i)] = sum((r[1] if r[0] == '1' else (inp.get(r[0], 0) >> r[1]) & 1) << j
                                           for j, r in enumerate(it['con'][d0][i]))
    for it, cell, w in seqs:                      # clock and input values at the end of the previous period
      for i in range(it['n']):
        key = (it['b']['name'], i)
        cprev[key], dprev[key] = state.get(('cprev', key)), state.get(('dprev', key))
    def settle(half):
      """Evaluate; apply clears; load derived-clock registers whose clock fell since the last evaluation."""
      loaded = set()
      for _ in range(8):
        evaluate(forced)
        changed = False
        for it, cell, w in seqs:
          m = cell['model']
          for i in range(it['n']):
            key = (it['b']['name'], i)
            clr, ld = CLEAR.get(m), ALOAD.get(m)
            if clr and pin_of(it, i, clr) and forced.get(key) != 0:
              forced[key] = 0; changed = True
            if ld and pin_of(it, i, ld[0]) and forced.get(key) != pin_of(it, i, ld[1]):
              forced[key] = pin_of(it, i, ld[1]); changed = True
            ck = it['con'].get(CLOCK.get(m, 'CLK'))
            if ck and ck[i][0][0] not in self.mainclk | self.midclk and key not in loaded:
              if cprev.get(key) == 1 and get(ck[i]) == 0:     # its clock fell since the last evaluation
                st[key] = SEQ[m][1](dprev[key], st.get(key, 0), w)
                loaded.add(key); changed = True
        if not changed: break
      for it, cell, w in seqs:                      # remember clock and input values for the next edge
        m = cell['model']
        for i in range(it['n']):
          key = (it['b']['name'], i)
          ck = it['con'].get(CLOCK.get(m, 'CLK'))
          if ck:
            cprev[key] = get(ck[i])
            dprev[key] = {k: get(ch[i]) for k, ch in it['con'].items() if it['pins'][k][1] == 'in'}
    settle(0)                                       # first half: CLK low, after the falling edge
    mids = [(it, cell, w) for it, cell, w in seqs if clk_net(it, 0, cell['model']) in self.midclk]
    if mids:                                        # rising edge of CLK: registers on its complement load
      for it, cell, w in mids:
        for i in range(it['n']):
          key = (it['b']['name'], i)
          st[key] = SEQ[cell['model']][1](dprev[key], forced.get(key, st.get(key, 0)), w)
      settle(1)                                     # second half: CLK high
    nxt = dict(subst)
    for it in moore:
      sub = self.sub(it['b']['cell'])
      for i in range(it['n']):
        p = {k: get(ch[i]) for k, ch in it['con'].items() if it['pins'][k][1] == 'in'}
        key = (it['b']['name'], i)
        _, nxt[key] = sub.step(_split(p, sub), state.get(key, {}))
    for it, cell, w in seqs:
      m = cell['model']
      for i in range(it['n']):
        key = (it['b']['name'], i)
        p = {k: get(ch[i]) for k, ch in it['con'].items() if it['pins'][k][1] == 'in'}
        cur = forced.get(key, st.get(key, 0))
        ck = it['con'].get(CLOCK.get(m, 'CLK'))
        if ck is None or ck[i][0][0] in self.mainclk:
          nxt[key] = SEQ[m][1](p, cur, w)          # CLK domain: loads at the coming falling edge
        else:
          nxt[key] = cur                           # mid-period or derived clock: already handled this period
          if ck[i][0][0] not in self.midclk:
            nxt[('cprev', key)] = cprev[key]; nxt[('dprev', key)] = dprev[key]
    return {k: v.get(k, 0) for k in self.width}, nxt

  def run_cycles(self, seq, state=None, save=None):
    """seq: one input dict per period; returns the nets of each period (before its clock edge); save: only these nets.
    With no start state, simulated by the Swift port, 200-685 times faster (the default since 2026-12-22, designer);
    in Python with Struct(..., swift=False) or CARRYSAVE_SWIFT=0, and when Swift cannot, which it says on stderr
    (lib/swift_struct.py, docs/procedures/swift_sim.md)."""
    if not state:
      r = _swift().run(self, seq, 'cycles', save, lambda: self._run_cycles_py(seq))
      if r is not None: return r
    res = self._run_cycles_py(seq, state)
    return res if save is None else [{k: x[k] for k in save} for x in res]

  def _run_cycles_py(self, seq, state=None):
    state, res = state or {}, []
    for inp in seq:
      r, state = self.step(inp, state)
      res.append(r)
    return res

  def step_many(self, inputs, save=None):
    """[self.step(inp, {})[0] for inp in inputs] (each from the empty state, e.g. a multiplier checked over many
    inputs), in one Swift run unless Python is asked for (as run_cycles)."""
    r = _swift().run(self, inputs, 'steps', save, lambda: [self.step(i, {})[0] for i in inputs])
    if r is not None: return r
    res = [self.step(i, {})[0] for i in inputs]
    return res if save is None else [{k: x[k] for k in save} for x in res]

  def signed(self, r, net):
    wd = self.width[net]
    return r[net] - (1 << wd) if r[net] >> (wd - 1) else r[net]


def _swift():
  """lib/swift_struct.py, loaded on first use"""
  import importlib.util
  import sys
  if 'swift_struct' not in sys.modules:
    spec = importlib.util.spec_from_file_location('swift_struct', Path(__file__).resolve().with_name('swift_struct.py'))
    m = importlib.util.module_from_spec(spec); sys.modules['swift_struct'] = m; spec.loader.exec_module(m)
  return sys.modules['swift_struct']


PARALLEL_MODELS = ('buf', 'inv')


def parallel_arrays(y):
  """Buffers and inverters in parallel, drawn as one array instance (designer 2026-11-28; CarrySave
  docs/procedures/xschem_drawing.md item 15ii): single instances (no [..] in the name) of the same cell, whose model is
  buf or inv, with identical pins. Only these are merged; the YAML and Struct's simulation keep them separate.
  Returns {member name: (array name, index)}, e.g. BUF_24..BUF_27 -> ('BUF[3:0]', 0..3); xschem's Verilog
  netlist names the members BUF_0..BUF_3."""
  groups = {}
  for b in y['instances']:
    if '[' in b['name'] or y['cells'][b['cell']].get('model') not in PARALLEL_MODELS:
      continue
    groups.setdefault((b['cell'], tuple(sorted(b['pins'].items()))), []).append(b['name'])
  merging = {m for ms in groups.values() if len(ms) > 1 for m in ms}
  names = {b['name'] for b in y['instances']} - merging      # names an array name must not clash with
  out = {}
  for members in groups.values():
    if len(members) < 2:
      continue
    base = re.sub(r'[\d_]+$', '', os.path.commonprefix(members)) or re.sub(r'[\d_]+$', '', members[0]) or 'BUF'
    while any(n == base or re.fullmatch(rf'{base}_\d+', n) for n in names) or \
        any(a.startswith(base + '[') for a, _ in out.values()):
      base += 'P'
    for k, m in enumerate(members):
      out[m] = (f'{base}[{len(members) - 1}:0]', k)
  return out


def bench_name(s):
  """Name of the bench of structural cell s: `bench: {name: ...}` in its YAML, else TST_<cell> (designer
  2026-11-29: a changed cell's bench is a new numbered bench, docs/procedures/xschem_drawing.md item 12i)."""
  return (s.y.get('bench') or {}).get('name') or f'TST_{s.name}'


def recorder_words(s):
  """How a bench records a cell's outputs (plan signed-cmplx-schematic-gen step 6): a list of 24-bit words,
  one OUT_BUS24F recorder each. Every output wider than 1 bit gets its own word(s) (24 bits each, LSB
  first); all 1-bit outputs share one word. Each word is 24 entries, MSB first: (net, bit) or None (= Z).
  A bus in the bench's `analog` list is signed: its unused bits copy its top bit (sign extension, designer
  2026-12-01) so the recorder word is its signed value; every other bus is padded with Z (0)."""
  words, flags = [], []
  signed = set((s.y.get('bench') or {}).get('analog') or [])
  for o in s.outputs:
    w = s.width[o]
    if w == 1:
      flags.append((o, 0)); continue
    for lo in range(0, w, 24):
      bits = [(o, b) for b in range(lo, min(lo + 24, w))]
      pad = (o, w - 1) if o in signed and lo + 24 > w else None
      words.append(list(reversed(bits + [pad] * (24 - len(bits)))))
  if flags:
    words.append(list(reversed(flags + [None] * (24 - len(flags)))))
  return words


def word_value(s, r, word):
  """The 24-bit value a recorder sees for result r (Struct.run) of word (recorder_words)."""
  return sum(((r[x[0]] >> x[1]) & 1) << (23 - i) for i, x in enumerate(word) if x)
