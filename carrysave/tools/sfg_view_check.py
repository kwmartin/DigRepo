"""Tests the viewer's pages (docs/sfg_view.md section 4).

  vy tools/sfg_view_check.py                         # Chrome and Firefox, the circuits in CIRCUITS; about half a minute
  vy tools/sfg_view_check.py --browser chrome NETLIST [NETLIST ...]
  vy tools/sfg_view_check.py --all                   # without a browser: does every box of every circuit open something, and how large are the pages

In the browser, in the drawings of a circuit and of all cells below it: every wire and every text is clicked. The page must then show the clicked signal and have
marked all of its wires and no other. What belongs to a signal is taken from lib/sfg_signals.py, not from the page. Every box is double-clicked while one of its
signals is marked: its cell must open with this signal marked, and going up again must show the same place as before, and the signal. Then: Esc, a click on empty paper, wheel, dragging, search. The pages are opened from file://, without a window.
Status 1 if anything is wrong. Chrome is driven through its debugging port, Firefox by geckodriver.
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools')]
import sfg_view                          # noqa: E402
import sfg_blocks                        # noqa: E402
import struct_sfg                        # noqa: E402
from arch_netlist import Struct          # noqa: E402

CIRCUITS = ['dsp/cmplx/km_coeff_gen6.yml', 'dsp/cordic/cordic_angle.yml', 'dsp/ported/tst_ldi_rsntr4/ldi_rsntr4.yml', 'dsp/cmplx/cmplx_fltr_core5.yml', 'dsp/cordic/cordic_24.yml']
SIZE = 1400, 900
BROWSERS = 6                             # of each kind at the same time


def post(url, body=None, method=None):
  r = urllib.request.Request(url, None if body is None else json.dumps(body).encode(), {'Content-Type': 'application/json'}, method=method)
  with urllib.request.urlopen(r, timeout=60) as f:
    return json.load(f)


def until(what, seconds=30):
  """what() as soon as it does not fail."""
  end = time.time() + seconds
  while True:
    try:
      return what()
    except Exception:
      if time.time() > end: raise
      time.sleep(0.1)


class Chrome:
  def __init__(self, folder):
    self.p = subprocess.Popen(['google-chrome', '--headless=new', '--remote-debugging-port=0', f'--user-data-dir={folder}', f'--window-size={SIZE[0]},{SIZE[1]}',
                               '--no-first-run', 'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    from websockets.sync.client import connect
    port = until(lambda: int((Path(folder) / 'DevToolsActivePort').read_text().split()[0]))
    tab = until(lambda: next(t for t in post(f'http://127.0.0.1:{port}/json') if t['type'] == 'page'))
    self.ws, self.n = connect(tab['webSocketDebuggerUrl'], max_size=None), 0

  def send(self, method, **params):
    self.n += 1
    self.ws.send(json.dumps({'id': self.n, 'method': method, 'params': params}))
    while True:
      m = json.loads(self.ws.recv(timeout=60))
      if m.get('id') == self.n:
        if 'error' in m: raise RuntimeError(m['error'])
        return m['result']

  def open(self, url, wait=True):
    self.send('Page.navigate', url=url)
    if wait: until(lambda: self.js('return document.body.dataset.place') or 1 / 0)

  def js(self, code):
    r = self.send('Runtime.evaluate', expression=f'(() => {{ {code} }})()', returnByValue=True)
    if 'exceptionDetails' in r: raise RuntimeError(r['exceptionDetails'])
    return r['result'].get('value')

  def mouse(self, *points):
    """Press at the first point, move over the others, let go at the last."""
    ev = lambda t, p, b=1: self.send('Input.dispatchMouseEvent', type=t, x=p[0], y=p[1], button='left', buttons=b, clickCount=1)
    ev('mouseMoved', points[0], 0); ev('mousePressed', points[0])
    for p in points[1:]: ev('mouseMoved', p)
    ev('mouseReleased', points[-1], 0)

  def double(self, p):
    for n in (1, 2):
      for t in ('mousePressed', 'mouseReleased'):
        self.send('Input.dispatchMouseEvent', type=t, x=p[0], y=p[1], button='left', buttons=int(t == 'mousePressed'), clickCount=n)

  def wheel(self, x, y, d):
    self.send('Input.dispatchMouseEvent', type='mouseWheel', x=x, y=y, deltaX=0, deltaY=d)

  def key(self, k):
    codes = {'Escape': 27, 'Enter': 13}
    for t in ('keyDown', 'keyUp'):
      self.send('Input.dispatchKeyEvent', type=t, key=k, **({'windowsVirtualKeyCode': codes[k]} if k in codes else {'text': k} if t == 'keyDown' else {}))

  def close(self):
    self.ws.close(); self.p.terminate(); self.p.wait(20)


class Firefox:
  def __init__(self, folder):
    import socket
    with socket.socket() as s: s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]
    self.p = subprocess.Popen(['geckodriver', '--port', str(port)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    self.base = f'http://127.0.0.1:{port}'
    until(lambda: post(self.base + '/status'))
    caps = {'capabilities': {'alwaysMatch': {'moz:firefoxOptions': {'args': ['-headless', f'--width={SIZE[0]}', f'--height={SIZE[1]}']}}}}
    self.s = f"{self.base}/session/{post(self.base + '/session', caps)['value']['sessionId']}"

  def open(self, url, wait=True):
    post(self.s + '/url', {'url': url})
    if wait: until(lambda: self.js('return document.body.dataset.place') or 1 / 0)

  def js(self, code):
    # a script has a scope of its own; eval in the page sees the page's own variables
    return post(self.s + '/execute/sync', {'script': 'return window.eval(arguments[0])', 'args': [f'(() => {{ {code} }})()']})['value']

  def act(self, kind, actions, **more):
    post(self.s + '/actions', {'actions': [{'type': kind, 'id': kind, 'actions': actions, **more}]})

  def mouse(self, *points):
    go = [{'type': 'pointerMove', 'duration': 0, 'x': round(p[0]), 'y': round(p[1])} for p in points]
    self.act('pointer', [go[0], {'type': 'pointerDown', 'button': 0}, *go[1:], {'type': 'pointerUp', 'button': 0}], parameters={'pointerType': 'mouse'})

  def double(self, p):
    down, up = ({'type': t, 'button': 0} for t in ('pointerDown', 'pointerUp'))
    self.act('pointer', [{'type': 'pointerMove', 'duration': 0, 'x': round(p[0]), 'y': round(p[1])}, down, up, down, up], parameters={'pointerType': 'mouse'})

  def wheel(self, x, y, d):
    self.act('wheel', [{'type': 'scroll', 'x': round(x), 'y': round(y), 'deltaX': 0, 'deltaY': d}])

  def key(self, k):
    k = {'Escape': '\ue00c', 'Enter': '\ue007'}.get(k, k)
    self.act('key', [{'type': 'keyDown', 'value': k}, {'type': 'keyUp', 'value': k}])

  def close(self):
    try: post(self.s, method='DELETE')
    finally: self.p.terminate(); self.p.wait(20)


MARKED = "return [document.body.dataset.chosen, [...document.querySelectorAll('#marks .wire')].map(e => e.getAttribute('points'))]"
AT = "const m = svg.getScreenCTM(); return [m.a * {0} + m.e, m.d * {1} + m.f]"
line = lambda pts: ' '.join(','.join(f'{c:g}' for c in p) for p in pts)
form = lambda ps: sorted(line([list(map(float, q.split(','))) for q in p.split()]) for p in ps)


def clearest(w, v):
  """The point on the wire w that is farthest from everything of other signals: where two wires cross, a click can only mean one of them."""
  def away(p, a, b):                                     # from an upright or level line, or a rectangle
    return max(max(min(a[k], b[k]) - p[k], p[k] - max(a[k], b[k]), 0) for k in (0, 1))
  others = [(p, q) for o in v['wires'] if o['signal'] != w['signal'] for p, q in zip(o['points'], o['points'][1:])]
  others += [(a['box'][:2], a['box'][2:]) for a in v['areas'] if a['signal'] != w['signal']]
  points = [[p[k] + (q[k] - p[k]) * i / 40 for k in (0, 1)] for p, q in zip(w['points'], w['points'][1:]) for i in range(3, 38)]
  return max(points, key=lambda p: min((away(p, a, b) for a, b in others), default=0))


def places(data):
  """{key of a circuit with drawings: the names of the boxes from the top down to it}."""
  way = {data['root']: [data['cells'][data['root']]['name']]}
  for k in (todo := [data['root']]):
    for v in data['cells'][k]['views']:
      for b in v['boxes']:
        if b['open'] not in way and data['cells'][b['open']]['views']:
          way[b['open']] = [*way[k], b['name']]; todo.append(b['open'])
  return way


def inside(data, b, signals):
  """What must be marked in the cell of the box b if these signals are marked outside: signals, or for a cell without a drawing its pins."""
  pins = {p for p, s, _ in b['pins'] if s in signals}
  views = data['cells'][b['open']]['views']
  return {s for p in pins for s in views[0]['ports'].get(p, [])} if views else pins


def outside(data, b, signals):
  views = data['cells'][b['open']]['views']
  return {s for p, s, _ in b['pins'] if s and set(views[0]['ports'].get(p, [])) & set(signals)} if views else set()


def targets(v):
  """Where to click in a drawing: [(signal, point)], every wire and every text."""
  return [(w['signal'], clearest(w, v)) for w in v['wires']] + [(a['signal'], [(a['box'][0] + a['box'][2]) / 2, (a['box'][1] + a['box'][3]) / 2]) for a in v['areas']]


def free(q, v):
  """A point in the box q as far as possible from the names in it: a click on a name marks that pin's signal instead."""
  x0, y0, x1, y1 = q['box']
  near = [a['box'] for a in v['areas'] if a['box'][0] < x1 and a['box'][2] > x0 and a['box'][1] < y1 and a['box'][3] > y0]
  points = [(x0 + (x1 - x0) * i / 20, y0 + (y1 - y0) * j / 20) for i in range(2, 19) for j in range(2, 19)]
  return max(points, key=lambda p: min((max(b[0] - p[0], p[0] - b[2], b[1] - p[1], p[1] - b[3]) for b in near), default=0))


def aimed(units):
  """The units (page, data, circuit) with the targets of the circuit's drawings, calculated at the same time in several processes."""
  views = [v for _, data, key in units for v in data['cells'][key]['views']]
  with Pool(max(1, (os.cpu_count() or 2) // 2)) as pool:
    got = iter(pool.map(targets, views, chunksize=1))
  return [(*u, [next(got) for _ in u[1]['cells'][u[2]]['views']]) for u in units]


def shares(units, n):
  """The units of aimed() in n lists that take about the same time. A large drawing is cut into parts: (page, data, circuit, targets, part, of how many)."""
  work = lambda u: sum(len(v['wires']) + len(v['areas']) + 3 * len(v['boxes']) for v in u[1]['cells'][u[2]]['views'])
  part = max(sum(map(work, units)) / n / 3, 1)
  cut = [(work(u) / k, (*u, j, k)) for u in units for k in [math.ceil(work(u) / part)] for j in range(k)]
  lists = [[0, []] for _ in range(min(n, len(cut)))]
  for w, u in sorted(cut, key=lambda q: -q[0]):            # the largest first, each to the list with the least work
    least = min(lists, key=lambda q: q[0])
    least[0] += w; least[1].append(u)
  return [q[1] for q in lists]


def run(kind, units):
  """Clicks through the drawings of the units of shares() in one browser. Returns (clicks, double-clicks, what is wrong)."""
  # Firefox is a snap here and has a /tmp of its own; geckodriver makes its own profile
  folder, bad, clicks, opened = tempfile.mkdtemp(prefix='sfg_view_') if kind == 'chrome' else None, [], 0, 0
  b = {'chrome': Chrome, 'firefox': Firefox}[kind](folder)
  here = lambda way: until(lambda: b.js('return document.body.dataset.place') == '/'.join(way) or 1 / 0, 5)
  state = lambda: b.js('return [document.body.dataset.chosen, box.x, box.y, box.w]')
  try:
    for out, data, key, aims, part, of in units:
      way = places(data)[key]
      b.open('about:blank', False); b.open(out.as_uri())
      b.js(f"location.hash = {json.dumps('/'.join(urllib.parse.quote(w, safe='') for w in way))}")
      here(way)
      for i, v in enumerate(data['cells'][key]['views']):
        b.js(f'show(cell.views[{i}])')
        where = f"{kind}, {out.stem}, {'/'.join(way)}, {v['title']}"
        want = {}
        for w in v['wires']: want.setdefault(w['signal'], []).append(line(w['points']))
        for k, (s, (x, y)) in enumerate(aims[i][part::of]):
          # not twice at the same place: that would be a double-click
          b.mouse(b.js(f'choose(null); look({x} - {10 - k % 2 * 4}, {y} - 5, 20); ' + AT.format(x, y)))
          got, wires = b.js(MARKED)
          clicks += 1
          if got != s or form(wires) != sorted(want.get(s, [])): bad.append(f'{where}: click at {x:.2f}, {y:.2f} on {s}: marked {got!r}, {len(wires)} wires')
        if v['boxes'] and not part:                        # every signal at every box, down and up, as the page calculates it
          got = b.js('return view.boxes.map(b => unique(b.pins.map(p => p[1])).filter(s => s !== null).map(s => { const d = drawing(b.open) ? inside(b, [s]) : pinsOf(b, [s]);'
                     ' return [s, d, drawing(b.open) ? outside(b, d) : []]; }))')
          for q, rows in zip(v['boxes'], got):
            if {r[0] for r in rows} != {s for _, s, _ in q['pins'] if s}: bad.append(f"{where}: {q['name']}: signals {rows}")
            for s, down, up in rows:
              d = inside(data, q, [s])
              if set(down) != d or set(up) != outside(data, q, d): bad.append(f"{where}: {s} at {q['name']}: inside {down}, outside {up}")
        for turn, q in enumerate(v['boxes'][part::of]):
          at_pins = sorted({s for _, s, _ in q['pins'] if s})
          signal = at_pins[turn % len(at_pins)] if at_pins else None
          down = inside(data, q, [signal])
          x, y = free(q, v)
          b.js(f'choose({json.dumps(signal)}); look({x} - 9, {y} - 5, 20)')
          old = state(); opened += 1
          b.double(b.js(AT.format(x, y)))
          try:
            here([*way, q['name']])
            name = data['cells'][q['open']]['name']
            seen = b.js("return [document.title, cell.views.length ? svg.querySelectorAll('image').length : byId('about').textContent.length]")
            if seen[0] != name or not seen[1]: bad.append(f"{where}: {q['name']} opens {seen}, not {name}")
            seen = b.js("return [document.body.dataset.chosen, [...document.querySelectorAll('#marks .wire')].map(e => e.getAttribute('points')), "
                        "[...document.querySelectorAll('#about tr.on')].map(e => e.cells[0].textContent)]")
            to = data['cells'][q['open']]['views']
            wires = sorted(line(w['points']) for w in to[0]['wires'] if w['signal'] in down) if to else []
            if set(filter(None, seen[0].split(' + '))) != down or form(seen[1]) != wires or (not to and set(seen[2]) != down):
              bad.append(f"{where}: {signal} followed into {q['name']}: marked {seen}, not {sorted(down)}")
            up = down and to and turn % 2                  # by the button that names the signal one level up, or by Back
            if up and not b.js("const k = document.querySelector('#status .up'); if (k) k.click(); return k !== null"):
              bad.append(f"{where}: {signal} followed into {q['name']}: no button that leads one level up"); up = False
            if not up: b.js('history.back()')
            here(way)
            back = set(filter(None, state()[0].split(' + ')))
            if not {signal} - {None} <= back or not back <= outside(data, q, down) | {signal}: bad.append(f"{where}: back from {q['name']}: {back} marked, before {signal}")
            if state()[1:] != old[1:] or b.js('return view.title') != v['title']: bad.append(f"{where}: Back from {q['name']} shows another part of the drawing")
          except ZeroDivisionError:
            bad.append(f"{where}: a double-click on {q['name']} leads to {b.js('return document.body.dataset.place')}")
            b.js(f"location.hash = {json.dumps('/'.join(urllib.parse.quote(w, safe='') for w in way))}"); here(way)
            b.js(f'show(cell.views[{i}])')
        if not aims[i] or part: continue
        # the other actions
        s, (x, y) = aims[i][0]
        tell = lambda ok, what: ok or bad.append(f'{where}: {what}')
        click = lambda k=10: (b.js(f'choose(null); look({x} - {k}, {y} - 5, 20)'), b.mouse(b.js(AT.format(x, y))))
        click(); b.key('Escape'); tell(state()[0] == '', 'Esc does not clear')
        click(6); b.js('look(-60, -60, 20)'); b.mouse((SIZE[0] / 2, 400)); tell(state()[0] == '', 'a click on empty paper does not clear')
        click(8); old = state(); at = b.js(AT.format(x, y)); b.wheel(*at, -120); until(lambda: state()[3] < old[3] or 1 / 0, 5)
        tell(max(abs(p - q) for p, q in zip(at, b.js(AT.format(x, y)))) < 2, 'the wheel moves the point under the mouse')
        old = state(); b.mouse((500, 400), (560, 420), (650, 460)); new = state()
        tell(new[0] == old[0] and new[1] < old[1] and new[2] < old[2] and new[3] == old[3], 'dragging does not move the drawing, or changes the marks')
        b.key('Escape'); b.js("byId('find').value = ''; byId('find').focus()")
        for k in s: b.key(k)
        b.key('Enter'); tell(state()[0] == s, f'search for {s} marks {state()[0]!r}')
      if key == data['root'] and not part:                              # an address that does not exist leads to the part of it that does
        b.js("location.hash = DATA.cells[DATA.root].name + '/NO_SUCH_CELL'")
        try: until(lambda: b.js("return byId('status').textContent.includes('NO_SUCH_CELL') && !location.hash.includes('NO_SUCH_CELL')") or 1 / 0, 5)
        except ZeroDivisionError: bad.append(f'{kind}, {out.stem}: a wrong address is not corrected')
  finally:
    b.close()
    if folder: shutil.rmtree(folder, ignore_errors=True)       # made above, by this run
  return clicks, opened, bad


def every():
  """Every circuit's page, without writing it: (number of boxes, what is wrong)."""
  tops = [str(p) for p in struct_sfg.circuits().values()]
  below = {p: sfg_view.below(p) for p in tops}
  made, boxes, pins, bad, sizes, there = sfg_view.make(list(dict.fromkeys(q for v in below.values() for q in v))), 0, 0, [], [], set()
  for p, cs in below.items():
    data = sfg_view.joined(cs, made)
    sizes.append((len(json.dumps(data, ensure_ascii=False).encode()) / 1e6, made[p]['name']))
    bad += [f"{made[p]['name']}: {c['name']}: {c['left']}" for c in data['cells'].values() if c.get('left')]
    bad += [f"{made[p]['name']}: {v['warning']}" for c in data['cells'].values() for v in c['views'] if v['warning']]
    for q in cs:                                           # each box against the netlist it was drawn from
      if q in there: continue
      there.add(q)
      S = Struct(Path(q))
      cell = {b['name'].split('[')[0].rstrip('0123456789'): b['cell'] for b in S.y['instances']}
      exact = {b['name']: b['cell'] for b in S.y['instances']}
      key = next(k for k, c in data['cells'].items() if c['name'] == made[q]['name'] and c['views'] and [v['picture'] for v in c['views']] == [v['picture'] for v in made[q]['views']])
      els, outs, _ = sfg_blocks.elements(sfg_blocks.arrays(S))
      left, nets = sfg_blocks.left_list(sfg_blocks.arrays(S)), lambda bits: {n for n, _ in bits if n != '1'}
      block = data['cells'][key]['views'][0]
      for o, bits in outs.items():
        if set(block['ports'][o]) != nets(bits): bad.append(f"{S.name}: output {o} is {block['ports'][o]}, netlist {nets(bits)}")
      bad += [f'{S.name}: input {i} is {s}' for i, s in block['ports'].items() if i in S.inputs and s != [i]]
      for v in data['cells'][key]['views']:
        for b in v['boxes']:
          boxes += 1
          m = re.fullmatch(r'(.*)\[(\d+):(\d+)\]', b['name'])
          ids = [i for k in range(int(m[3]), int(m[2]) + 1) for i in (f'{m[1]}[{k}]', f'{m[1]}{k}') if i in els] if m else [b['name']]
          true = {}                                        # pin -> nets, from the netlist; a pin that joins several, OP,ON, bit by bit
          for i in ids:
            for p, (d, bits) in els[i]['pins'].items():
              each = p.split(',')[::-1]
              for j, w in enumerate(bits):
                if f'{i}.{p}' not in left and f'{i}.{p}.{j}' not in left: true.setdefault(each[j] if len(each) > 1 else p, set()).update(nets([w]))
          got = {}
          for p, s, _ in b['pins']: got.setdefault(p, set()).update({s} - {None})
          pins += len(got)
          if got != true: bad.append(f"{S.name}: {b['name']}: pins {got}, netlist {true}")
          true = exact.get(b['name']) or cell.get(b['name'].split('[')[0].rstrip('0123456789'))
          to = data['cells'].get(b['open'])
          want = S.sub(true).name if 'file' in S.y['cells'][true] else true
          if not to or to['name'] != want or not (to['views'] or to.get('text', {}).get('lines') or to.get('text', {}).get('rows')):
            bad.append(f"{S.name}: {b['name']} opens {to and to['name']}, netlist {want}")
  sizes.sort()
  print(f'{len(tops)} circuits, {len(there)} different drawings, {boxes} boxes with {pins} pins, {len(bad)} wrong; largest page {sizes[-1][0]:.1f} MB ({sizes[-1][1]})')
  return bad


def main():
  ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  ap.add_argument('netlists', nargs='*', default=CIRCUITS)
  ap.add_argument('--browser', choices=['chrome', 'firefox'], action='append')
  ap.add_argument('--all', action='store_true', help='every circuit, without a browser')
  a = ap.parse_args()
  if a.all:
    bad = every()
    for q in bad[:20]: print('  ' + q)
    sys.exit(int(bool(bad)))
  units, done, wrong = [], set(), 0
  for n in a.netlists:                                     # a cell that is in several pages is clicked through in the first
    out, data = sfg_view.page(Path(n).resolve())
    new = {k for k in places(data) if k not in done}
    done |= new
    units += [(out, data, k) for k in new]
  kinds = a.browser or ['chrome', 'firefox']
  parts = shares(aimed(units), BROWSERS)
  with ThreadPoolExecutor(len(kinds) * len(parts)) as pool:
    got = {k: [pool.submit(run, k, q) for q in parts] for k in kinds}
    for kind, runs in got.items():
      clicks, opened, bad = zip(*[r.result() for r in runs])
      bad = [q for b in bad for q in b]
      print(f'{kind}: {sum(clicks)} clicks, {sum(opened)} double-clicks, {len(bad)} wrong')
      for q in bad[:10]: print('  ' + q)
      wrong += len(bad)
  sys.exit(int(bool(wrong)))


if __name__ == '__main__':
  main()
