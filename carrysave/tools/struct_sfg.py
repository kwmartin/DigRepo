"""The signal-flow graph of a Struct netlist: its figure file, its drawing, its check and its measures
(docs/procedures/sfg_figures.md; plan struct-to-sfg-figures-editor.md).

  vy tools/struct_sfg.py dsp/fltr/fltr5b.yml                   # math view: one circle per sum
  vy tools/struct_sfg.py dsp/fltr/fltr5b.yml --view hardware   # every carry-save and carry-propagate adder
  vy tools/struct_sfg.py dsp/cmplx/km_coeff_gen6.yml --view block    # every cell a box, every bus a wire: any circuit
  vy tools/struct_sfg.py --all                                 # block view of every circuit, drawn, checked and rated in out/blocks/
  vy tools/struct_sfg.py dsp/fltr/fltr5b.yml --doc             # both views, the response plot, and docs/figures/fltr5b_sfg.md
  vy tools/struct_sfg.py dsp/fltr/fltr5b.yml --debug CS0       # follow the element CS0 in the debugger (docs/struct_sfg.md)

Writes <netlist>_sfg_math.yaml (_sfg_hw.yaml) beside the netlist, never the netlist itself, and out/figures/<name>_sfg_math
(_sfg_hw).pdf, .svg, .png; stops with status 1 if the figure and the netlist's simulation differ. Settings: tools/struct_sfg.yaml.
"""
import argparse
import ast
import bdb
import itertools
import os
import pdb
import sys
from multiprocessing import Pool
from pathlib import Path
from string import Template

import cairo
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'lib'), str(ROOT / 'tools')]
import sfg_blocks                        # noqa: E402
import sfg_doc                           # noqa: E402
import sfg_draw                          # noqa: E402
import sfg_edits                         # noqa: E402
import sfg_graph                         # noqa: E402
import sfg_layers                        # noqa: E402
import sfg_place                         # noqa: E402
import sfg_rate                          # noqa: E402
from arch_netlist import Struct          # noqa: E402

CFG = yaml.safe_load((ROOT / 'tools/struct_sfg.yaml').read_text())
setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)


def beside(path, name):
  """The place of a file that belongs to this netlist: beside it; for a netlist outside CarrySave, which is only read, the folder `outside`."""
  return path.with_name(name) if path.is_relative_to(ROOT) else ROOT / CFG['outside'] / name


def make(S, path, view):
  """Writes, draws, measures and checks the figure of one view. Returns what the document needs of it."""
  hw = sfg_graph.graph(S)
  g = sfg_graph.math(hw)
  hard = view == 'hardware'
  cfg = {**CFG['place'], **(CFG['hardware'] if hard else {}), **(CFG['complex'][view] if g.get('complex') else {}), **(CFG['layers'] if g.get('layers') else {})}
  words = {'name': S.name.lower(), 'view': view, 'short': 'hw' if hard else 'math', 'stem': path.stem}
  file = beside(path, setTmplt(CFG['file'], words))
  old = yaml.safe_load(file.read_text()) if file.exists() else {}
  given = old.get('names')
  if given is None and hard:                             # a new hardware figure starts with the math figure's names
    other = beside(path, setTmplt(CFG['file'], {**words, 'short': 'math'}))
    given = yaml.safe_load(other.read_text()).get('names') if other.exists() else None
  names, unknown = sfg_place.gain_names(g, given or {}, cfg['gain'])
  for k in unknown:
    print(f'  names: {k} is not in the netlist; kept, not used')
  if hard:
    called = {e['id']: e.get('name') for e in g['edges']}
    for e in hw['edges']:
      e['name'] = called.get(e['id'])
  put = sfg_layers.place if g.get('layers') else sfg_place.place_stepped if hard and cfg['layout'] == 'stepped' else sfg_place.place
  try:
    nodes, branches, coeffs = put(hw if hard else g, cfg)
  except sfg_graph.NotDrawable:                          # not one row with loops: in columns, as a resonator
    if g.get('layers'): raise
    cfg = {**cfg, **CFG['layers'], 'gain': cfg['gain']}
    nodes, branches, coeffs = sfg_layers.place(hw if hard else g, cfg)
  rel = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
  arch = {'netlist': str(rel), 'coeffs': coeffs,
          'figure': {'grid': CFG['grid'], 'out': setTmplt(CFG['out'], words), 'doc_png': setTmplt(CFG['doc_png'], words),
                     'nodes': nodes, 'branches': branches},
          **({'start': g['start']} if g.get('start') else {}), 'names': names, 'edits': old.get('edits') or {}}
  file.write_text(setTmplt(CFG['header'], {**words, 'name': S.name, 'netlist': rel}) + sfg_edits.dump(arch))
  print(f'struct_sfg: {file}')
  print('\n'.join('  ' + q for q in sfg_graph.equations(g)))
  hidden = [o for o in g['outputs'] if 'Out_' + o not in nodes]
  if hidden:
    print(f"  outputs shown by their register's label, without an arrow: {', '.join(hidden)}")
  arch, unused = sfg_edits.applied(arch)
  for k in unused:
    print(f'  edit of {k}: not in the figure any more; kept, not used')
  fig = sfg_draw.Fig(arch)
  pen = sfg_draw.render(fig, ROOT / arch['figure']['out'])
  table, bad = sfg_place.measures(fig, pen, cfg)
  for k, v in table.items():
    print(f'  {k}: {v}')
  for what, x, y in bad:
    print(f'    {what} at column {x}, row {y}')
  print('\n'.join('  ' + q for q in sfg_rate.lines(sfg_rate.rate(fig, pen))))
  bad, compared, worst = sfg_graph.check(arch, S, CFG['periods'])
  return {'short': words['short'], 'graph': hw if hard else g, **result(arch, file.relative_to(ROOT), bad, compared, worst)}


def text_width():
  """A function (text, kind) -> its width in grid steps, kind: 'pin', 'net', 'name' or 'cell' (sizes: `cells` in tools/sfg_style.yaml)."""
  s = sfg_draw.STYLE['cells']
  size = {'pin': s['pin_pt'], 'net': s['net_pt'], 'name': s['name_pt'], 'cell': s['pt']}
  c = cairo.Context(cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None))
  c.scale(sfg_draw.PT, sfg_draw.PT); c.select_font_face(sfg_draw.STYLE['font'])

  def width(text, kind):
    c.set_font_size(size[kind] / sfg_draw.PT)
    return c.text_extents(text).x_advance / CFG['grid']
  return width


def make_block(S, path, doc=False, out=None):
  """The block view: writes, draws, checks and rates it. out: only draw it there, without a figure file (--all)."""
  words = {'name': S.name.lower(), 'view': 'block', 'short': 'block', 'stem': path.stem}
  inside = path.is_relative_to(ROOT)                     # a netlist elsewhere is only read: beside()
  rel = path.relative_to(ROOT) if inside else path
  arch = {'netlist': str(rel), 'coeffs': {}, **sfg_blocks.figure(S, CFG['blocks'], text_width())}
  arch['figure'] = {'grid': CFG['grid'], 'out': out or setTmplt(CFG['out'], words), **arch['figure']}
  file = None
  if not out:
    png = setTmplt(CFG['doc_png'], words)
    if doc or (ROOT / png).exists(): arch['figure']['doc_png'] = png
    name = setTmplt(CFG['file'], words)
    file = beside(path, name)
    old = yaml.safe_load(file.read_text()) if file.exists() else {}
    arch['edits'] = old.get('edits') or {}
    file.write_text(setTmplt(CFG['header'], {**words, 'name': S.name, 'netlist': rel}) + sfg_edits.dump(arch))
    print(f'struct_sfg: {file}')
    arch, unused = sfg_edits.applied(arch)
    for k in unused:
      print(f'  edit of {k}: not in the figure any more; kept, not used')
  fig = sfg_draw.Fig(arch)
  pen = sfg_draw.render(fig, ROOT / arch['figure']['out'])
  mark = sfg_rate.rate(fig, pen)
  bad, compared = sfg_blocks.check(arch, S)
  if not out:
    print('\n'.join('  ' + q for q in sfg_rate.lines(mark)))
    print(f'  check: {len(bad)} differences ({compared} bits of pins and outputs against the netlist)')
    for q in bad[:10]: print(f'    {q}')
  return {'short': 'block', 'differences': len(bad), 'compared': compared, 'worst': 0, 'mark': mark, 'png': Path(setTmplt(CFG['doc_png'], words)).name,
          'boxes': sum(d['type'] == 'block' for d in arch['figure']['nodes'].values())}


def circuits():
  """{circuit: its netlist} of every netlist with instances in the folders of block_all, each circuit once."""
  found = {}
  for folder in CFG['block_all']['folders']:
    for f in sorted((ROOT / folder).rglob('*.yml')):
      if CFG['block_all']['skip'] in f.parts or '\ninstances:' not in f.read_text(errors='ignore'): continue
      y = yaml.safe_load(f.read_text())
      if isinstance(y, dict) and 'block' in y: found.setdefault(y['block']['name'], f)
  return found


def one_of_all(job):
  name, path = job
  try:
    got = make_block(Struct(path), path, out=setTmplt(CFG['block_all']['out'], {'name': name.lower()}))
    return name, {'netlist': str(path), 'boxes': got['boxes'], 'differences': got['differences'], 'bits': got['compared'],
                  'rating': round(got['mark']['rating'], 2), 'faults': [q[0] for q in got['mark']['faults']],
                  'rules': {k: round(v[0], 2) for k, v in got['mark']['rules'].items()}}
  except Exception as e:                                 # one circuit must not stop the others; it is reported
    return name, {'netlist': str(path), 'error': f'{type(e).__name__}: {e}'}


def make_all():
  """Every circuit's block view in out/blocks/, and a report. Returns the number of circuits with an error or a difference."""
  with Pool(max(1, (os.cpu_count() or 2) // 2)) as pool:
    got = dict(pool.imap(one_of_all, circuits().items()))
  file = ROOT / CFG['block_all']['report']
  file.write_text(yaml.safe_dump(got, sort_keys=True, width=200))
  wrong = {n: r for n, r in got.items() if r.get('error') or r['differences']}
  good = sorted(((r['rating'], n, len(r['faults']), min(r['rules'], key=r['rules'].get)) for n, r in got.items() if 'rating' in r))
  print(f'{len(got)} circuits, {len(wrong)} with an error or a difference; {sum(q[2] > 0 for q in good)} with faults in the drawing')
  for n, r in wrong.items(): print(f"  {n}: {r.get('error') or r['differences']}")
  print(f'rating: lowest {good[0][0]}, middle {good[len(good) // 2][0]}, highest {good[-1][0]}')
  for mark, n, faults, rule in good[:15]: print(f'  {mark:5.2f}  {n}, faults {faults}, lowest rule {rule}')
  print(f'report: {file}')
  return len(wrong)


def stateless(S):
  """Whether S is pure logic: no registers in it or in its cells."""
  return not any(c.get('state') or ('file' in c and not stateless(S.sub(n))) for n, c in S.y['cells'].items())


def truth(S):
  """(head, rows) of the truth table of a logic cell with few input bits, else None."""
  bits = sum(S.width[i] for i in S.inputs)
  if not 0 < bits <= CFG['truth_bits'] or not stateless(S): return None
  show = lambda v, n: format(v & ((1 << S.width[n]) - 1), f'0{S.width[n]}b')
  rows = []
  for vals in itertools.product(*[range(1 << S.width[i]) for i in S.inputs]):
    out = S.run(*vals)
    rows.append([show(v, i) for v, i in zip(vals, S.inputs)] + [show(out[o], o) for o in S.outputs])
  return [*S.inputs, *S.outputs], rows


def result(arch, file, bad, compared, worst):
  return {'differences': bad, 'elements': len(compared), 'worst': worst, 'periods': sum(sfg_graph.active(arch, CFG['periods'])), 'file': file,
          'pdf': arch['figure']['out'] + '.pdf', 'png': Path(arch['figure']['doc_png']).name}


def cell_figures(S):
  """Draws and checks the hand-placed figure of each cell of S that has one. Returns what the document needs of each."""
  made = []
  for name, cell in S.y['cells'].items():
    path = (S.path.parent / cell['file']).resolve() if 'file' in cell else None
    file = path.with_name(setTmplt(CFG['cell_file'], {'stem': path.stem})) if path else None
    if not file or not file.exists():
      continue
    arch, unused = sfg_edits.applied(yaml.safe_load(file.read_text()))
    print(f'cell {name}: {file}')
    for k in unused:
      print(f'  edit of {k}: not in the figure any more; kept, not used')
    sfg_draw.render(sfg_draw.Fig(arch), ROOT / arch['figure']['out'])
    bad, compared, worst = sfg_graph.check(arch, S.sub(name), CFG['periods'])
    made.append({'cell': name, 'about': arch['about'], **result(arch, file.relative_to(ROOT), bad, compared, worst)})
  return made


def plots(path):
  """Draws the frequency response and the spectrum of the circuit, each if it has a plot file beside the netlist. Returns what the
  document needs of each: {response: {...}, spectrum: {...}}."""
  made = {}
  for kind, name in CFG['plot_files'].items():
    file = beside(path, setTmplt(name, {'stem': path.stem}))
    if not file.exists():
      continue
    job = yaml.safe_load(file.read_text())
    used = {c.get('netlist', job.get('netlist')) for c in job.get('cases', [{}])}
    if {(ROOT / n).resolve() for n in used} != {path}:   # a plot of another circuit must not get into this document
      sys.exit(f"struct_sfg: {file} simulates {', '.join(sorted(map(str, used)))}, not {path}")
    if ('freq' in job) != (kind == 'spectrum'):
      sys.exit(f"struct_sfg: {file}: a spectrum has `freq:`, a frequency response has not")
    import matplotlib
    matplotlib.use('Agg')                                # no window
    import plot_fft
    made[kind] = {'job': file.relative_to(ROOT), 'png': Path(job['png']).name, 'about': job.get('about', '')}
    if kind == 'spectrum':
      made[kind]['tone'] = plot_fft.spectrum(file)
    else:
      made[kind]['curves'] = plot_fft.plot(file)[1]
  if not made:
    print(setTmplt(CFG['no_plots'], {'files': ', '.join(setTmplt(n, {'stem': path.stem}) for n in CFG['plot_files'].values())}))
  return made


def debug(S, path, view, name):
  """make() in Python's debugger. Stops at the last line of recognise, for each input of the element `name`, and at the last line of
  check's total, for this element in each clock period: there everything they calculated can be printed."""
  file = sfg_graph.__file__
  last = {n.name: n.body[-1].lineno for n in ast.walk(ast.parse(Path(file).read_text())) if isinstance(n, ast.FunctionDef)}
  dbg = pdb.Pdb()
  dbg.set_break(file, last['recognise'], cond=f"where.startswith('{name}.')")
  dbg.set_break(file, last['total'], cond=f"n == '{name}'")
  try:
    dbg.runcall(make, S, path, view)
  except bdb.BdbQuit:
    pass


def main():
  ap = argparse.ArgumentParser(description='Signal-flow graph of a Struct netlist.')
  ap.add_argument('netlist', nargs='?')
  ap.add_argument('--all', action='store_true', help='the block view of every circuit, in out/blocks/, checked and rated')
  ap.add_argument('--view', choices=['math', 'hardware', 'block'], default='math')
  ap.add_argument('--doc', action='store_true', help='the document of the circuit: both views as far as they can be drawn, its frequency response (<netlist>_fft.yaml) or spectrum (<netlist>_spectrum.yaml)')
  ap.add_argument('--debug', metavar='ELEMENT', help='follow one element in the debugger, e.g. CS0')
  a = ap.parse_args()
  if a.all:
    sys.exit(1 if make_all() else 0)
  if not a.netlist:
    ap.error('which netlist? (or --all)')
  path = Path(a.netlist).resolve()
  S = Struct(path)
  if a.view == 'block' and not a.doc:
    sys.exit(1 if make_block(S, path)['differences'] else 0)
  if a.debug:
    return debug(S, path, a.view, a.debug)
  made, missing = {}, {}
  for v in ['math', 'hardware'] if a.doc else [a.view]:
    try:
      made[v] = make(S, path, v)
    except sfg_graph.NotDrawable as e:                   # a document can do without; a figure asked for by itself cannot
      if not a.doc:
        sys.exit(f'struct_sfg: no figure: {e}')
      missing[v] = str(e)
      print(f'no {v} view: {e}')
  if a.doc and ('hardware' in missing or beside(path, setTmplt(CFG['file'], {'stem': path.stem, 'short': 'block'})).exists()):    # every circuit can be drawn as blocks
    made['block'] = make_block(S, path, doc=True)
  cells = cell_figures(S) if a.doc else []
  bad = sum(m['differences'] for m in [*made.values(), *cells])
  if a.doc and not bad:                                  # a wrong figure gets no document
    words = {'name': S.name.lower(), 'netlist': path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}
    file = ROOT / setTmplt(CFG['doc_file'], words)
    page = lambda c: ROOT / setTmplt(CFG['doc_file'], {'name': c.lower()})
    links = {c: page(c).name for c in S.y['cells'] if page(c).exists()}
    file.write_text(sfg_doc.text(S, made, missing, cells, plots(path), words, CFG['doc'], links, truth(S)))
    print(f'document: {file}')
  sys.exit(1 if bad else 0)


if __name__ == '__main__':
  main()
