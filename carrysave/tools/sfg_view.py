"""Look at a circuit's drawings in the browser: click a wire and its whole signal is marked, double-click a cell to look into it (docs/sfg_view.md).

  vy tools/sfg_view.py dsp/cordic/cordic_angle.yml             # writes out/view/cordic_angle.html and opens it
  vy tools/sfg_view.py dsp/cordic/cordic_angle.yml --no-open   # only writes it

The page is one file that holds everything: no server, no internet. It shows the block view, made new from the netlist, and the math and
hardware views if their figure files exist; the same for every cell below the circuit, each once. Words and settings: tools/sfg_view.yaml; the page itself: tools/sfg_view.html.
"""
import argparse
import base64
import io
import json
import os
import subprocess
import sys
from multiprocessing import Pool
from pathlib import Path
from string import Template

import cairo
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'lib'), str(ROOT / 'tools')]
import cell_function                     # noqa: E402
import sfg_blocks                        # noqa: E402
import sfg_draw                          # noqa: E402
import sfg_edits                         # noqa: E402
import sfg_graph                         # noqa: E402
import sfg_signals                       # noqa: E402
import struct_sfg                        # noqa: E402
from arch_netlist import Struct          # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
CFG = yaml.safe_load((ROOT / 'tools/sfg_view.yaml').read_text())


def figures(S, path):
  """{short name: (figure file's contents with its edits applied, number of differences from the netlist)}."""
  out = {}
  for short in CFG['views']:
    file = struct_sfg.beside(path, setTmplt(CFG['file'], {'stem': path.stem, 'short': short}))
    old = yaml.safe_load(file.read_text()) if file.exists() else {}
    if short == 'block':
      arch = {'coeffs': {}, **sfg_blocks.figure(S, struct_sfg.CFG['blocks'], struct_sfg.text_width()), 'edits': old.get('edits') or {}}
      arch['figure']['grid'] = struct_sfg.CFG['grid']
      arch = sfg_edits.applied(arch)[0]
      out[short] = arch, len(sfg_signals.compare(arch, S)[0])
    elif old:
      arch = sfg_edits.applied(old)[0]
      out[short] = arch, sfg_graph.check(arch, S, show=False)[0]
  return out


def view(arch):
  """What the page needs of one drawing, in cm from its upper left corner."""
  fig = sfg_draw.Fig(arch)
  pen, x, y, W, H = sfg_draw.page(fig)
  PT, data = sfg_draw.PT, io.BytesIO()
  surface = cairo.SVGSurface(data, W, H)
  c = cairo.Context(surface)
  c.translate(-x, -y); c.scale(PT, PT)
  sfg_draw.draw(c, fig)
  surface.finish()
  at = lambda p: [round(p[0] - x / PT, 3), round(p[1] - y / PT, 3)]
  room = CFG['around']
  box = lambda b: [*at((b[0] - room, b[1] - room)), *at((b[2] + room, b[3] + room))]
  of, info = sfg_signals.signals(arch)
  texts = pen.texts + pen.handles + [(n, b) for (kind, n), b in pen.labels if kind == 'name']
  areas = [{'signal': of[n], 'box': box(b)} for n, b in texts if n in of]
  areas += [{'signal': of[n], 'box': box(b), 'element': True} for kind, n, b in pen.boxes    # a circle or box: what it gives
            if kind == 'shape' and n in of and fig.nodes[n]['type'] not in ('block', 'input', 'dot', 'tip')]

  def end(p):
    d = fig.points[p]
    word = d.get('label') if d['type'] in ('input', 'output') else p if d['type'] != 'pin' else f"{fig.nodes[d['block']].get('name', d['block'])}.{d['label']}"
    return {'name': word, 'at': at(d['xy'])}
  names = {}
  for s, i in info.items():
    for t in (s, *i['names']): names.setdefault(t, s)
  return {'width': round(W / PT, 3), 'height': round(H / PT, 3), 'picture': base64.b64encode(data.getvalue()).decode(), 'names': names, **boxes(arch, fig, pen, box),
          'wires': [{'signal': of[b['from']], 'points': [at(p) for p in fig.path(b)]} for b in fig.branches if b['from'] in of], 'areas': areas,
          'signals': {s: {'names': i['names'], 'ends': [end(p) for p in i['ends']]} for s, i in info.items()}}


def boxes(arch, fig, pen, box):
  """{boxes: what a double-click opens: the instance, its cell, how many equal cells the box stands for, its pins; ports: the signals at the circuit's own
  inputs and outputs}: with pins and ports the page follows a signal into a cell and out of it (levels in lib/sfg_signals.py)."""
  if arch.get('view') != 'block': return {'boxes': [], 'ports': {}}
  pins, ports = sfg_signals.levels(arch)
  out = []
  for kind, n, b in pen.boxes:
    if kind == 'shape' and fig.nodes[n]['type'] == 'block':
      d = fig.nodes[n]
      cell, _, count = d['label'].partition(' ×')
      out.append({'box': box(b), 'name': d['name'], 'cell': cell, 'count': int(count or 1), 'pins': pins[n]})
  return {'boxes': out, 'ports': ports}


def basic(S, c):
  """A built-in cell: what it does, in words, formulas and a truth table."""
  cell, kinds = S.y['cells'][c], struct_sfg.CFG['doc']['models']
  return {'name': c, 'about': kinds.get(cell['model'], cell['model']), 'text': cell_function.describe(c, cell, S.cells[c]),
          'pins': [[p, w, d] for p, (w, d) in S.cells[c].items()], 'views': []}


def circuit(path):
  """All drawings of one netlist: {name, about, views, cells: {cell: its netlist, or what a built-in cell is}}. path as text, so that it can be made
  in a process of its own."""
  S = Struct(Path(path))
  views = []
  for short, (arch, bad) in figures(S, Path(path)).items():
    warning = setTmplt(CFG['page']['wrong'], {'n': bad, 'netlist': path, 'view': {'hw': 'hardware'}.get(short, short)}) if bad else ''
    views.append({'title': CFG['views'][short], 'warning': warning, **view(arch)})
  cells = {c: str(S.sub(c).source) if 'file' in S.y['cells'][c] else basic(S, c) for c in sorted({b['cell'] for b in S.y['instances']})}
  return {'name': S.name, 'about': S.y['block'].get('desc', ''), 'views': views, 'cells': cells}


def below(path):
  """The netlists of a circuit and of all cells below it, each once, the highest levels first."""
  todo = [str(path)]
  for p in todo:                                         # the list grows while it is read
    S = Struct(Path(p))
    for c in dict.fromkeys(b['cell'] for b in S.y['instances']):
      sub = str(S.sub(c).source) if 'file' in S.y['cells'][c] else None
      if sub and sub not in todo: todo.append(sub)
  return todo


def joined(paths, made):
  """The page's data: {root, cells: {key: circuit or built-in cell}}; in each view the boxes get the key of the cell they open. Circuits that would make the
  page larger than the limit are replaced by a line of text."""
  keys, cells, size, words = {}, {}, 0, CFG['page']
  for p in paths:                                        # two netlists may have the same name: then the second one's folder is added
    name = made[p]['name']
    keys[p] = name if name not in keys.values() else f'{name} ({Path(p).parent})'
  for p in paths:
    c = made[p]
    n = len(json.dumps(c['views'], ensure_ascii=False).encode())
    if cells and size + n > CFG['most'] * 1e6:
      cells[keys[p]] = {'name': c['name'], 'about': c['about'], 'views': [], 'left': setTmplt(words['toobig'], {'most': CFG['most'], 'netlist': p})}
      continue
    size += n
    key = {k: keys[v] if isinstance(v, str) else f'={k}' for k, v in c['cells'].items()}
    cells.update({key[k]: v for k, v in c['cells'].items() if not isinstance(v, str)})
    cells[keys[p]] = {'name': c['name'], 'about': c['about'], 'views': [{**v, 'boxes': [{**b, 'open': key[b['cell']]} for b in v['boxes']]} for v in c['views']]}
  return {'root': keys[paths[0]], 'cells': cells}


def write(name, data):
  """The page's file, from the data of joined()."""
  words = CFG['page']
  text = json.dumps({**data, 'words': {k: v for k, v in words.items() if k not in ('title', 'wrong', 'toobig')}}, ensure_ascii=False, separators=(',', ':'))
  out = ROOT / setTmplt(CFG['out'], {'name': name.lower()})
  out.parent.mkdir(parents=True, exist_ok=True)
  out.write_text(setTmplt((ROOT / CFG['template']).read_text(), {**{k: words[k] for k in ('help', 'search', 'all', 'signal')}, 'title': setTmplt(words['title'], {'name': name}),
                          'hit': CFG['hit'], 'mark': CFG['mark'], 'colour': CFG['colour'], 'data': text.replace('</', '<\\/')}), encoding='utf-8')
  return out


def make(paths):
  """circuit() of several netlists at the same time: {path: its drawings}."""
  with Pool(max(1, min(len(paths), (os.cpu_count() or 2) // 2))) as pool:
    return dict(zip(paths, pool.map(circuit, paths, chunksize=1)))


def page(path):
  """Writes the page of a netlist. Returns (its path, the page's data)."""
  paths = below(path)
  made = make(paths)
  data = joined(paths, made)
  out = write(made[paths[0]]['name'], data)
  shown = [c for c in data['cells'].values() if c['views']]
  print(f"sfg_view: {out} ({out.stat().st_size / 1e6:.1f} MB; {', '.join(v['title'] for v in shown[0]['views'])}; {len(shown) - 1} cells below)")
  for c in data['cells'].values():
    for v in c['views']:
      if v['warning']: print('  ' + v['warning'])
    if c.get('left'): print(f"  {c['name']}: {c['left']}")
  return out, data


def main():
  ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  ap.add_argument('netlist')
  ap.add_argument('--no-open', action='store_true', help='only write the page')
  a = ap.parse_args()
  out, _ = page(Path(a.netlist).resolve())
  if not a.no_open and (os.environ.get('DISPLAY') or os.environ.get('WAYLAND_DISPLAY')):
    subprocess.Popen(['xdg-open', str(out)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)


if __name__ == '__main__':
  main()
