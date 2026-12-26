"""What a built-in cell does, as text: its formulas and, for a small gate, its truth table (docs/sfg_view.md section 3).

  vy lib/cell_function.py        # compares every formula of lib/cell_function.yaml with the model that simulates the cell

  describe(name, cell, pins)     cell: its entry in a netlist's `cells:`; pins: {pin: (bits, 'in' or 'out')} -> {lines, head, rows}
"""
import itertools
import random
import re
import sys
from pathlib import Path
from string import Template

import yaml

from arch_netlist import ALOAD, CLOCK, MODELS, SEQ, model_out

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())


def formulas(model, pins):
  """The entry of a model with the names of the pins that this cell has."""
  entry = CFG['models'][model]
  has = {p.split('[')[0] for p in pins}

  def named(word):
    if word in has or word not in CFG['instead']: return word
    return next((w for w in CFG['instead'][word] if w in has or w.isdigit()), word)
  fill = lambda text: re.sub(r'[A-Za-z_]\w*', lambda m: named(m[0]), str(text))
  out = entry.get('out') or (CFG['outputs'] if 'next' in entry else {})
  return {**entry, 'let': {k: fill(v) for k, v in entry.get('let', {}).items()}, 'out': {named(k): fill(v) for k, v in out.items() if named(k) in has},
          **({'next': fill(entry['next'])} if 'next' in entry else {})}


def readable(text):
  signs = CFG['words']['signs']
  return re.sub(r'\*\*|==|!=|[\^&|~%-]', lambda m: signs[m[0]], text)


def describe(name, cell, pins):
  model, W = cell['model'], CFG['words']
  f = formulas(model, pins)
  lines = [f['note']] if f.get('note') else []
  lines += [f'{k} = {readable(v)}' for k, v in f['let'].items()]
  if 'next' in f: lines.append(setTmplt(W['next'], {'clock': next((c for c in (CLOCK[model], 'CLK') if c in pins), CLOCK[model]), 'value': readable(f['next'])}))
  lines += [f'{k} = {readable(v)}' for k, v in f['out'].items()]
  if model in ALOAD: lines.append(setTmplt(W['at_once'], {'pin': ALOAD[model][0]}))
  if f.get('signed'): lines.append(setTmplt(W['signed'], {'pins': ', '.join(p for p, (w, d) in pins.items() if d == 'in' and w > 1)}))
  lines = [re.sub(r'\bn\b(?!o)', str(pins['A'][0]), s) if 'A' in pins else s for s in lines]
  ins, outs = [p for p in pins if pins[p][1] == 'in'], [p for p in pins if pins[p][1] == 'out']
  got = {'lines': lines, 'head': [], 'rows': []}
  if model not in SEQ and 0 < sum(pins[p][0] for p in ins) <= CFG['table_bits']:
    show = lambda v, p: format(v, f'0{pins[p][0]}b')
    w = {p: pins[p][0] for p in pins}
    got['head'] = ins + outs
    for vals in itertools.product(*[range(1 << w[p]) for p in ins]):
      out = model_out(cell, dict(zip(ins, vals)), w)
      got['rows'].append([show(v, p) for p, v in zip(ins, vals)] + [show(out[p], p) for p in outs])
  return got


# ── the formulas against the models ───────────────────────────────────────────────────────────────────────────────
CASES = {                                  # pins of the cells that the circuits use; a model that is missing here is reported
  **{m: [dict(A=(n, 'in'), B=(n, 'in'), C=(n, 'in'), SUM=(n + 1, 'out'), CRY=(n + 1, 'out')) for n in (4, 24)] for m in ('csa_a3', 'csa_a2s1')},
  'csa_a2s1e': [dict(A=(n, 'in'), B=(n, 'in'), C=(n, 'in'), ENBL=(1, 'in'), SUM=(n + 1, 'out'), CRY=(n + 1, 'out')) for n in (4, 24)],
  'cla': [dict(A=(n, 'in'), B=(n, 'in'), CI=(1, 'in'), S=(n, 'out'), CO=(1, 'out'), G=(1, 'out'), P=(1, 'out')) for n in (3, 24)],
  'inc': [{'A': (n, 'in'), c: (1, 'in'), 'S': (n, 'out'), 'CO': (1, 'out'), 'PN': (1, 'out')} for n, c in ((3, 'INC'), (4, 'CI'))],
  'mux': [dict(D=(1 << k, 'in'), S=(k, 'in'), OUT=(1, 'out')) for k in (2, 3, 4)] + [{**{f'D[{k}]': (5, 'in') for k in range(4)}, 'SL': (2, 'in'), 'O': (5, 'out')}],
  **{m: [dict(A=(1, 'in'), B=(1, 'in'), OUT=(1, 'out'))] for m in ('xor2', 'xnor2', 'nand2', 'nor2')},
  **{m: [dict(A=(1, 'in'), B=(1, 'in'), C=(1, 'in'), OUT=(1, 'out'))] for m in ('xor3', 'maj3')},
  **{m: [dict(IN=(1, 'in'), OUT=(1, 'out'))] for m in ('inv', 'buf')},
  'tilo': [dict(OUT=(1, 'out'))], 'tihi': [dict(OUT=(1, 'out'))], 'dtct_zero': [dict(D=(8, 'in'), ZERO=(1, 'out'))],
  'se2diff': [{'IN': (1, 'in'), **e, 'OUTP': (1, 'out'), 'OUTN': (1, 'out')} for e in ({}, {'E': (1, 'in')}, {'ENBL': (1, 'in')})],
  'dbuf': [{'DP': (1, 'in'), 'DN': (1, 'in'), a: (1, 'out'), b: (1, 'out')} for a, b in (('QP', 'QN'), ('OP', 'ON'))],
  'dx': [dict(D=(1, 'in'), INIT=(1, 'in'), D0=(1, 'in'), QP=(1, 'out'), QN=(1, 'out'))],
  'regs': [{'IN_': (20, 'in'), 'INIT': (1, 'in'), **s, 'QP': (20, 'out'), 'QN': (20, 'out')} for s in ({}, {'SET_': (20, 'in')})],
  **{m: [dict(D=(20, 'in'), INIT=(1, 'in'), QP=(20, 'out'))] for m in ('reg', 'rg')},
  **{m: [dict(D=(1, 'in'), R=(1, 'in'), QP=(1, 'out'), QN=(1, 'out'))] for m in ('dr', 'der')},
  'ler': [dict(D=(1, 'in'), L=(1, 'in'), R=(1, 'in'), QP=(1, 'out'), QN=(1, 'out'))],
  'ter': [dict(T=(1, 'in'), R=(1, 'in'), QP=(1, 'out'), QN=(1, 'out'))],
  'tdr': [{'T': (1, 'in'), 'R': (1, 'in'), 'L': (1, 'in'), d: (1, 'in'), 'QP': (1, 'out'), 'QN': (1, 'out')} for d in ('LI', 'D')],
  'jk': [dict(J=(1, 'in'), K=(1, 'in'), R=(1, 'in'), QP=(1, 'out'), QN=(1, 'out'))],
  'rec': [dict(BS=(24, 'in'), DAT_BS=(24, 'out'))],
}


def compare(model, pins, tries=400, seed=1):
  """Number of outputs and next states that the formulas give differently from the model, of how many."""
  rnd, f, bad, n = random.Random(seed), formulas(model, pins), 0, 0
  w = {p: b for p, (b, _) in pins.items()}
  ins, outs = [p for p in pins if pins[p][1] == 'in'], [p for p in pins if pins[p][1] == 'out']
  state = w[outs[0]]
  for _ in range(tries):
    p, q = {k: rnd.choice((0, (1 << w[k]) - 1, rnd.getrandbits(w[k]))) for k in ins}, rnd.getrandbits(state)
    names = {'n': w.get('A'), 'Q': q}
    for k, v in p.items(): names[k] = v - (1 << w[k]) if f.get('signed') and w[k] > 1 and v >> (w[k] - 1) else v
    if model == 'mux':
      sel = w['S'] if 'S' in w else w['SL']
      names['D'] = [p[f'D[{k}]'] if 'D' not in p else p['D'] >> k & 1 for k in range(1 << sel)]
    value = lambda text: eval(text, {'__builtins__': {}}, names)
    for k, v in f['let'].items(): names[k] = value(v)
    true = SEQ[model][0](q, w) if model in SEQ else MODELS[model](p, w)
    for k in outs:
      n += 1; bad += k not in f['out'] or int(value(f['out'][k])) & ((1 << w[k]) - 1) != true[k]
    if model in SEQ:
      n += 1; bad += int(value(f['next'])) & ((1 << state) - 1) != SEQ[model][1](p, q, w)
  return bad, n


def main():
  wrong = total = 0
  for model in MODELS:
    if model == 'lut': continue              # has no formula: its table is made by the model itself
    if model not in CASES or model not in CFG['models']:
      print(f'{model}: no formula, or no case here'); wrong += 1; continue
    for pins in CASES[model]:
      bad, n = compare(model, pins)
      total += n; wrong += bad
      if bad: print(f'{model} {list(pins)}: {bad} of {n} different')
  print(f'{len(MODELS)} models, {total} results compared, {wrong} different')
  sys.exit(int(wrong > 0))


if __name__ == '__main__':
  main()
