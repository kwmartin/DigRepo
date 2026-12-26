"""The document of a circuit made from its Struct netlist: both signal-flow graphs, the equations and the tables of its inputs,
outputs, registers, gains and adders (docs/procedures/sfg_figures.md 2a; plan struct-to-sfg-figures-editor.md, step 6).

  text(S, made, missing, cells, plots, words, T, links, truth)   the Markdown text. made: {view: what make() of tools/struct_sfg.py returned}, the views that could be drawn;
                            missing: {view: why it could not be drawn};
                            cells: the same for each cell with a figure of its own, with its
                            name and `about`; plots: what plots() of tools/struct_sfg.py returned; words: name, netlist;
                            links: {cell: its own document}; truth: (head, rows) of a logic cell's truth table; T: `doc:` in tools/struct_sfg.yaml

All words are in T; this program only fills them in (string.Template).
"""
import re
from collections import Counter
from string import Template

from sfg_graph import COEFFICIENT, HOLDS, REAL_PRODUCTS, TABLES

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)


def table(t, rows):
  """A Markdown table. t: {head: [...], row: template, none: text when there are no rows}; rows: one dictionary per row."""
  if not rows:
    return t['none']
  head = '| ' + ' | '.join(t['head']) + ' |'
  return '\n'.join([head, '|' + '---|' * len(t['head'])] + [setTmplt(t['row'], r) for r in rows])


def full(name, d, T):
  """A complex signal with its two halves, X5 (X5R, X5Q); a real one by its name alone."""
  return setTmplt(T['both'], {'name': name, 'nets': ', '.join(d)}) if d else name


def label(g, n, T):
  """The name of an element's result: its net, or both nets of a sum/carry pair."""
  d = g['nodes'][n]
  if d.get('coefficient') and not all(d.get('pair') or [None]):
    e = next(e for e in g['edges'] if e['dst'] == n)
    return setTmplt(T['term']['gain'], {'k': d['coefficient']['name'], 'x': label(g, e['src'], T)})
  if d.get('frac') and d['net']:                         # the bits that are used, in units of the registers' last bit
    return setTmplt(T['bits'], {'net': d['net'], 'hi': d['width'] + d['frac'] - 1, 'lo': d['frac']})
  if d['type'] == 'mult' and not d.get('coefficient'):
    return f'({COEFFICIENT})·' + label(g, next(e['src'] for e in g['edges'] if e['dst'] == n), T)
  if d['net'] or d.get('label'): return d['net'] or d['label']
  if all(d.get('pair') or [None]): return setTmplt(T['pair'], {'sum': d['pair'][0], 'carry': d['pair'][1]})
  return setTmplt(T['inside'], {'inst': ', '.join(d['inst'])})             # a net that stays inside a cell


def terms(g, n, T, named):
  """The sum n as text, added terms first; each gain by its name (named) or as a shift."""
  out = ''
  for e in sorted((e for e in g['edges'] if e['dst'] == n), key=lambda e: e['sign'] < 0):
    kind = 'plain' if not e['shift'] else 'gain' if named else 'right' if e['shift'] > 0 else 'left'
    sign = T['minus'] if e['sign'] < 0 else T['plus'] if out else ''
    out += sign + setTmplt(T['term'][kind], {'x': g['nodes'][e['src']]['pair'][e['half'] == 'CRY'] if e.get('half') else label(g, e['src'], T), 'k': e.get('name'), 's': abs(e['shift'])})
  return out.strip()


def curves(resp):
  """The rows of a frequency response: one for each curve."""
  return [{'label': c['label'], 'periods': c['periods'], 'peak': f"{c['peak']:.2f}", 'dc': f"{c['dc']:.2f}", 'at': f"{c['at']:.4f}"}
          for c in resp['curves']]


def tone(spec, T):
  """The rows of a spectrum: one for each quantity of T['tone'] that was measured."""
  return [{'what': r['what'], 'value': format(spec['tone'][k], r['format']), 'meaning': setTmplt(r['meaning'], {q: f'{v:.3g}' if isinstance(v, float) and abs(v) < 1 else f'{v:.3f}' if isinstance(v, float) else v
                                                                                   for q, v in spec['tone'].items()})}
          for k, r in T['tone'].items() if spec['tone'].get(k) is not None]


def text(S, made, missing, cells, plots, words, T, links={}, truth=None):
  """The page: the sections of T['sections'] that this circuit has, numbered in that order."""
  g = made['math']['graph'] if 'math' in made else None
  link = lambda c: setTmplt(T['linked'], {'cell': c, 'file': links[c]}) if c in links else c
  model = lambda c: S.y['cells'][c].get('model')
  what = lambda c: T['models'].get(model(c), model(c)) or setTmplt(T['own'], S.y['cells'][c])
  count = Counter()
  for it in S.insts:
    count[it['b']['cell']] += it['n']
  rows = {'ports_in': [{'name': i, 'width': S.width[i]} for i in S.inputs],
          'ports_out': [{'name': o, 'width': S.width[o]} for o in S.outputs],
          'cells_all': [{'cell': link(c), 'count': k, 'what': what(c)} for c, k in count.items()]}
  if g:
    rows |= drawn(S, g, made, count, model, what, T)
  if 'response' in plots:
    rows['curves'] = curves(plots['response'])
  if 'spectrum' in plots:
    rows['tone'] = tone(plots['spectrum'], T)
  rows['checks'] = [{**m, 'figure': T['views'][v]} for v, m in made.items() if v != 'block'] + [{**m, 'figure': setTmplt(T['cell_name'], m)} for m in cells]
  if truth:
    head, body = truth
    fill_truth = '\n'.join(['| ' + ' | '.join(r) + ' |' for r in (head, ['---'] * len(head), *body)])
  desc = S.y['block'].get('desc') or next((p['about'] for p in plots.values() if p['about']), T['no_desc'])
  fill = {**words, 'title': S.name, 'desc': desc}
  fill |= {'t_' + k: table(T['tables'][k], r) for k, r in rows.items()}
  if truth: fill['t_truth'] = fill_truth
  for m in made.values():
    fill |= {f"{m['short']}_png": m['png']}
  if 'block' in made: fill['block_compared'] = made['block']['compared']
  if g and g.get('coefficients'): fill['real'] = setTmplt(T['real'], {'names': T['comma'].join(setTmplt(T['is'], {'name': c['name'], 'input': i, 's': c['scale']}) for i, c in g['coefficients'].items())})
  for k, m in plots.items():
    fill |= {f'{k}_png': m['png'], f'{k}_job': m['job']}
  real = bool(g and g.get('coefficients'))
  fill.setdefault('real', '')
  full_, bits = g and g.get('complex'), max([d['width'] for d in g['nodes'].values()]) if g else 0
  worst = max([m['worst'] for m in [*made.values(), *cells]], default=0)
  made_inside, turn = bool(g and g.get('numbers')), g and g.get('coef', {}).get('turn')
  if full_:
    few = {'width': bits, 'c': g['numbers'][0], 'd': g['numbers'][1], 's': g['coef']['scale'], 'turn': turn} if made_inside else {'width': bits, 'c': g['tables']['c'], 'd': g['tables']['d'], 's': g['coef']['scale'], 'turn': turn}
    parts = ['complex', ('numbers' if made_inside else 'tables') + ('_turned' if turn else '')]
    parts += ['constant'] * any('constant' in d for d in g['nodes'].values()) + ['unsigned'] * any(d.get('unsigned') for d in g['nodes'].values())
    few['x'] = T['comma'].join(n for d in g['nodes'].values() if d.get('unsigned') for n in d.get('nets') or [d['net']])
    text_c = ''.join(setTmplt(T['complex_parts'][p], few) for p in parts)
  hw = made['hardware']['graph'] if 'hardware' in made else {'edges': [], 'nodes': {}}
  fill |= {'complex': text_c if full_ else '', 'halves': T['halves'] if any(e.get('half') for e in hw['edges']) else '',
           'products': setTmplt(T['products'], {'worst': worst}) + (T['start_check'] if g.get('start') else '') + (T['inverted_check'] if any(d.get('inverted') for d in g['nodes'].values()) else '') if full_ or real else '',
           'cells_detail': '\n'.join(setTmplt(T['cell_section'], m) for m in cells),
           'missing': '\n'.join(setTmplt(T['missing'], {'view': T['and'].join(T['views'][v] for v in missing if missing[v] == why), 'why': why})
                                  for why in dict.fromkeys(missing.values())),
           'holds': T['holds']['drawn' if g else 'blocks' if 'block' in made else 'not_drawn']}
  if not rows.get('products'): fill['t_products'] = ''
  has = {'math': bool(g), 'response': 'response' in plots, 'spectrum': 'spectrum' in plots, 'hardware': 'hardware' in made, 'blocks': 'block' in made, 'truth': bool(truth),
         'ports': bool(g), 'ports_only': not g, 'cells': bool(g), 'cells_only': not g, 'details': bool(cells), 'check': bool(rows['checks'])}
  out, number = [setTmplt(T['page'], fill)], 0
  for k, s in T['sections'].items():
    if has[k]:
      number += 1
      out.append(f"## {number}. {s['title']}\n\n" + setTmplt(s['text'], fill))
  return re.sub(r'\n{3,}', '\n\n', '\n'.join(out))                 # a part left out leaves no gap


def drawn(S, g, made, count, model, what, T):
  """The rows of the tables that come from the reading of the netlist as a graph."""
  hw = made['hardware']['graph'] if 'hardware' in made else None
  of = lambda gr, *types: [(n, d) for n, d in gr['nodes'].items() if d['type'] in types]
  source = lambda n: terms(g, n, T, True)
  coef = {t: c for c, t in g['tables'].items()}
  st, use = g.get('start') or {}, {}
  if st:
    use = {i: setTmplt(T['numbers'], {'name': c['name'], 's': c['scale']}) for i, c in g.get('coefficients', {}).items()}
    if g.get('numbers'): use = {i: setTmplt(T['numbers_complex'], {'name': c}) for i, c in zip(g['numbers'], 'cd')}
    if 'update' in st: use[st['update']] = T['update']
    use |= {i: setTmplt(T['start'], {'net': n, 'load': st['load']}) for i, n in st['values'].items()}
    use |= {st['load']: T['load'], st['clear']: setTmplt(T['clear'], {'fill': st['fill']})}
  if g.get('coef', {}).get('turn'): use[g['coef']['turn']] = T['turn']
  as_part = lambda c: T['one_product'] if c in REAL_PRODUCTS else T['coefficient_part'] if c in {**TABLES, **HOLDS} else None
  def factor(n, d):                                      # what a multiplier multiplies
    e = next(e for e in hw['edges'] if e['dst'] == n)
    x = label(hw, e['src'], T)
    return setTmplt(T['term']['gain'], {'k': d['coefficient']['name'], 'x': setTmplt(T['negative'], {'x': x}) if e['sign'] < 0 else x})
  gains = {}
  for e in g['edges']:
    if e['shift']:
      where = setTmplt(T['use'], {'src': label(g, e['src'], T), 'dst': label(g, e['dst'], T)})
      gains.setdefault(e['name'], (e['shift'], []))[1].append(where)
  return {
    'sums': [{'sum': label(g, n, T), 'width': d['width'], 'named': terms(g, n, T, True), 'shifts': terms(g, n, T, False)}
             for n, d in of(g, 'adder')],
    'gains': [{'name': k, 'value': 2.0 ** -s, 'made': setTmplt(T['made']['right' if s > 0 else 'left'], {'s': abs(s)}),
               'used': ', '.join(u)} for k, (s, u) in sorted(gains.items())],
    'inputs': [{'name': i, 'width': S.width[i], 
                'use': use[i] if i in use else setTmplt(T['coefficient'], {'name': coef[i]}) if i in coef else T['control' if i in g['controls'] else 'data']} for i in S.inputs],
    'outputs': [{'name': full(o, g.get('out_nets', {}).get(o), T), 'width': g['nodes'][n]['width'], 'source': label(g, n, T), 'type': T['types'][g['nodes'][n]['type']]}
                for o, n in g['outputs'].items()],
    'registers': [{'name': full(d['net'], d.get('nets'), T), 'instance': ', '.join(d['inst']), 'width': d['width'], 'source': source(n)} for n, d in of(g, 'delay')],
    'adders': [{'name': ', '.join(d['inst']), 'type': T['types'][d['type']], 'cell': d['cell'], 'inputs': terms(hw, n, T, False),
                'out': label(hw, n, T)} for n, d in (of(hw, 'csa', 'cpa') if hw else [])],
    'products': [{'name': n, 'cell': d['cell'], 'inputs': factor(n, d), 'out': label(hw, n, T)}
                 for n, d in (of(hw, 'mult') if hw else []) if d.get('coefficient')],
    'cells': [{'cell': c, 'count': k, 'what': what(c),
               'drawn': as_part(c) or T['opened' if not model(c) else 'hidden' if model(c) in T['not_drawn'] else 'drawn']} for c, k in count.items()],
  }
