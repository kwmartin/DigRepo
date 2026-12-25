#!/usr/bin/env python3
"""Fix an existing cell's schematic in place (CarrySave docs/procedures/xschem_drawing.md item 12v, designer 2026-11-29): the
cell is mostly fixed automatically and the designer continues by hand from there.

  vy tools/fix_in_place.py LIB/sch/CELL.sch [--yes] [--dry-run]      (run from the CarrySave root)

Steps, each logged to the run folder docs/sch_review/<CELL>/fix_<stamp>/ (report.txt):
  1. Save the .sch and .sym, renders (before.png) and the Verilog and SPICE netlists (orig_net/).
  2. The pin phase (tools/sym_pinnumber.py, item 0), with its own dialog unless --yes; it checks itself and may
     also repair the parents of a moved symbol pin.
  2b. The first geometry step (designer 2026-12-15): reconnect the stubs a resized symbol or the drawing left
     detached from their pins, then netlist as a gate — a schematic that does not netlist is fatal (exit 2)
     and the designer fixes it before any placement runs. It follows the pin phase because the pin phase
     moves pins and can detach stubs itself.
  3. Label compaction (item 16): every label's lab= through SimLib tools/sch_labels.py compact_label()
     (O[23],...,O[0] -> O[23:0]); the wires' lab= follow.
  4. Placement (item 10): every instance other than the title, ports and labels is a block that moves with
     its stub wires and labels (only what is joined to it through wires and labels; a block joined directly to
     another instance stops the placement). Blocks are placed by SimLib tools/place.py place().
  5. Netlist again: if the Verilog netlist differs from the baseline — the repaired schematic of steps 2b and
     3 — in any way, the .sch is written back as it was before placement (REVERTED). The SPICE netlist is
     compared and reported too; the last report line compares against the committed original.
--dry-run: the pin phase only reports (--check); the proposed .sch goes to the run folder (new/), not std28_lib.
--labels-only: steps 1, 2b, 3 and 5 only (no pin phase, no placement): the labels are compacted, detached
  stubs are repaired, and no block moves; for benches and hand-drawn schematics (item 17's first allowed
  change, designer 2026-12-10; stub repair added by the designer's 2026-12-15 process rule).
--sandbox DIR: a std28_lib-like folder for the pin phase (tools/sym_pinnumber.py --sandbox DIR): symbols resolve
  there first, parents are searched and the leave list kept only there (the sandbox mode, tools/fix_sandbox.py).
--rules FILE: the fixing rules (default tools/fix_in_place_rules.yaml). A rule with status: enforced, or given
  with --try, is applied after the placement (step 4b).
--try ID,ID: apply these rules for this run whatever their status (a sandbox trial, without editing the file).

Step 4b, the post-placement fixes (docs/procedures/xschem_drawing.md section 8): classify-first (designer
2026-12-15) tags every block before the placement — driver, peripheral or instantiation, the instantiations
grouped by fuzzy comparison (the same cell, or the same name stem with the same pin-direction signature) —
and then, after SimLib tools/place.py has placed the blocks, the enabled layout rules of the rules file fix
the placement, keep-frame-clear first among them (any unit touching the title band or the pin column moved
clear before grouping begins), then array-by-class (each classification re-formed into one uniform array,
signal order, landscape preferred — the beginning point the fixes below and the designer continue from),
then grid-aligned
(a grid of like blocks aligned on the blocks themselves, equal pitch), left-column-snug (the peripheral
blocks under the port column kept snug below it), drivers-never-bottom (buffers and inverters never at the
right or bottom: moved to the left under the ports), no-empty-band (a lone block fills the end of a partial
row). Every fix only translates blocks with their stub wires and labels, so step 5 still checks the netlist.

The .sch is edited record by record (fields replaced in place), so string.Template is used only for the
messages (tools/fix_in_place.yaml).
"""
import argparse, datetime, difflib, math, re, shutil, subprocess, sys
from pathlib import Path
from string import Template

import yaml

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT / 'lib'))
from copy_folders import load_cfg, xschem_rc                  # noqa: E402
CFG = load_cfg(ROOT / 'tools' / 'fix_in_place.yaml')
M = CFG['messages']
sys.path.insert(0, CFG['simlib_tools'])
sys.path.insert(0, str(ROOT / 'tools'))
import sym_pinnumber as sp                                    # noqa: E402  xschem records, connectivity
import place                                                  # noqa: E402  SimLib placement
from sch_labels import compact_label, expand_label            # noqa: E402  SimLib label compaction
from dsp_schematic import text_w                              # noqa: E402  real font widths


def xnet(sch, out_dir, kind):
  """Netlist sch with xschem into out_dir (kind 'v' Verilog, 'spice' SPICE); the lines, comments dropped, sorted."""
  out_dir.mkdir(parents=True, exist_ok=True)
  name = f'{sch.stem}.{kind}'
  pp = subprocess.run(['xschem', *xschem_rc(), '-q', '-x', '-n', '-w' if kind == 'v' else '-s', '-o', str(out_dir),
                       '-N', name, str(sch)], cwd=CFG['std28_lib'], capture_output=True, text=True,
                      timeout=300)
  f = out_dir / name
  if not f.exists():                     # xschem batch exits 10 even on success (observed 2026-12-15),
    raise RuntimeError(f'xschem made no netlist for {sch} (exit {pp.returncode}): '   # so the gate keys
                       f'{(pp.stderr or pp.stdout).strip()[:200]}')                   # on the file, not the code
  return sorted(ln.rstrip() for ln in f.read_text().splitlines()
                if ln.strip() and not ln.startswith(('**', '//')))


def render(path, png):
  w, h = CFG['render']
  subprocess.run(['xschem', *xschem_rc(), '-q', '--command', f'xschem zoom_full; xschem print png {png} {w} {h}; exit',
                  str(path)], cwd=CFG['std28_lib'], capture_output=True, text=True, timeout=120)


_SYM = {}


def sym_extra(ref, near):
  """(pin name -> dir, @lab text size) of a symbol."""
  if ref not in _SYM:
    p = sp.sym_info(ref, near)['path']
    dirs, ts = {}, 0.33
    for r in sp.split_records(p.read_text(errors='replace')) if p else []:
      t = sp.tokens(r)
      if r.startswith('B 5 '):
        a = sp.attrs(t[6])
        dirs[a.get('name', '?')] = a.get('dir', 'in')
      elif r.startswith('T {@lab}'):
        ts = float(t[6])
    _SYM[ref] = (dirs, ts)
  return _SYM[ref]


def compact(doc):
  """Step 3: compact every label's lab= and the matching wire lab=. Returns [(old, new)]."""
  sch, done = sp.Sch(doc), []
  for ins in sch.insts():
    lab = ins['a'].get('lab')
    if ins['type'] != 'label' or not lab:
      continue
    new = compact_label(lab)
    if new != lab:
      t = sp.tokens(doc.recs[ins['i']])
      doc.recs[ins['i']] = ' '.join(t[:6] + [sp.set_attr(t[6], 'lab', new)] + t[7:])
      done.append((lab, new))
  ren = dict(done)
  for i, r in doc.of('N'):
    t = sp.tokens(r)
    if len(t) > 5 and sp.attrs(t[5]).get('lab') in ren:
      doc.recs[i] = ' '.join(t[:5] + [sp.set_attr(t[5], 'lab', ren[sp.attrs(t[5])['lab']])] + t[6:])
  return done


def arrange(doc, rules=(), tried=()):
  """Step 4: place the blocks with their stubs and labels. Returns (message, items, ctx): items are the
  placed blocks (dicts) for the rule passes of step 4b, ctx carries the port column's box, the frame and
  the messages of the rules that ran inside (classify-first)."""
  sch = sp.Sch(doc)
  insts = sch.insts()
  title = next((i for i in insts if i['ref'].endswith(CFG['title_ref'])), None)
  if title is None:
    return setTmplt(M['not_placed'], dict(why='no title block')), [], {}
  ports = [i for i in insts if i['type'] in CFG['port_types']]
  blocks_i = [i for i in insts if i is not title and i['type'] not in CFG['port_types'] and i['type'] != 'label']
  if not blocks_i or not ports:
    return setTmplt(M['not_placed'], dict(why='no blocks or no ports')), [], {}

  def lab_x(lins):                                           # a label's text extent along x, padded: the
    _, ts = sym_extra(lins['ref'], doc.path)                 # recorded width understates the drawn ink
    w = text_w(lins['a'].get('lab', ''), ts) + CFG['place'].get('label_pad', 20)
    return (lins['x'] - w, lins['x'] + w)

  # the port column's box
  xs, ys = [], []
  for p in ports:
    for q in p['pins'].values():
      _, touch = sch.component(q, p['i'])
      xs += [q[0]]; ys += [q[1]]
      xs += [e for li, _ in touch if li['type'] == 'label' for e in lab_x(li)]
      _, ts = sym_extra(p['ref'], doc.path)
      xs += [q[0] - text_w(p['a'].get('lab', ''), ts)]
  pbox = (min(xs), min(ys) - 10, max(xs) - min(xs), max(ys) - min(ys) + 20)
  tx = title['x']
  frame = (tx + CFG['title_frame'][0], pbox[1], tx + CFG['title_frame'][1])
  title_bottom = float(title['y']) + CFG.get('title_bottom', 20)   # drawn ink bottom of this cell's title

  # blocks: an instance with what is joined to its pins only through wires and labels. A stub the drawing
  # left detached from its pin (KM_COEFF_GEN5's registers: the D[n] stub wire 40g off the QP pin) joins the
  # block of the nearest pin offering it, within stub_tol, so it moves with the block like every other stub.
  tol = CFG['place'].get('stub_tol', 50)
  items, blocks, parsed = [], [], []
  for b in blocks_i:
    dirs, _ = sym_extra(b['ref'], doc.path)
    wires, labs, ins_n, outs_n = set(), {}, set(), set()
    pxs = [q[0] for q in b['pins'].values()]; pys = [q[1] for q in b['pins'].values()]
    bxl, bxh, byl, byh = min(pxs), max(pxs), min(pys), max(pys)   # the symbol box's pin extents
    lo, hi = min(pxs), max(pxs)
    for n, q in b['pins'].items():
      comp, touch = sch.component(q, b['i'])
      other = [li['a'].get('name', '?') for li, _ in touch if li['type'] != 'label']
      if other:
        return setTmplt(M['not_placed'],
                        dict(why=f"{b['a'].get('name')} pin {n} joined directly to {other}")), [], {}
      wires |= comp
      for li, _ in touch:
        labs[li['i']] = li
        l0, l1 = lab_x(li)
        lo, hi = min(lo, l0), max(hi, l1)
        nets = set(expand_label(li['a'].get('lab', '')))
        (outs_n if dirs.get(n) == 'out' else ins_n).update(nets)
      for a in sch.wires():
        if a[0] in comp:
          lo, hi = min(lo, a[1][0], a[2][0]), max(hi, a[1][0], a[2][0])
      if not comp:                             # detached stubs offered by this pin
        parsed_floats = [(n, q, a) for a in sch.wires()
                         if min(math.hypot(a[1][0] - q[0], a[1][1] - q[1]),
                                math.hypot(a[2][0] - q[0], a[2][1] - q[1])) <= tol]
        parsed.append([b, dirs, wires, labs, ins_n, outs_n, lo, hi, pys, parsed_floats,
                       bxl, bxh, byl, byh])
        continue
      parsed.append([b, dirs, wires, labs, ins_n, outs_n, lo, hi, pys, [], bxl, bxh, byl, byh])
  # one entry per pin above; regrouped into one entry per block below (a block's pins are consecutive)
  groups_p = []
  for row in parsed:
    if groups_p and groups_p[-1][0] is row[0]:
      g = groups_p[-1]                     # fold the per-pin extents into the block entry (sets are shared)
      g[6] = min(g[6], row[6])
      g[7] = max(g[7], row[7])
      g[9].extend(row[9])
    else:
      groups_p.append(list(row))
  joined = set().union(*(p[2] for p in groups_p)) if groups_p else set()
  offers = {}
  for pi, p in enumerate(groups_p):
    for n, q, a in p[9]:
      d = min(math.hypot(a[1][0] - q[0], a[1][1] - q[1]), math.hypot(a[2][0] - q[0], a[2][1] - q[1]))
      if a[0] not in offers or d < offers[a[0]][0]:
        offers[a[0]] = (d, pi, n, a)
  win = {}
  for wi, (d, pi, n, a) in offers.items():
    if wi not in joined:                       # a wire of another pin's component never moves with a block
      win.setdefault(pi, []).append((wi, a, n))
  for pi, (b, dirs, wires, labs, ins_n, outs_n, lo, hi, pys, _fl,
            bxl, bxh, byl, byh) in enumerate(groups_p):
    for wi, a, n in sorted(win.get(pi, [])):
      wires.add(wi)
      lo, hi = min(lo, a[1][0], a[2][0]), max(hi, a[1][0], a[2][0])
      nets = set(expand_label(sp.attrs(a[3]).get('lab', '')))
      for li in sch.insts():
        if li['type'] == 'label' and li['i'] not in labs and any(sp.on_seg(q, a[1], a[2])
                                                                 for q in li['pins'].values()):
          labs[li['i']] = li
          l0, l1 = lab_x(li)
          lo, hi = min(lo, l0), max(hi, l1)
          nets |= set(expand_label(li['a'].get('lab', '')))
      (outs_n if dirs.get(n) == 'out' else ins_n).update(nets)
    name = b['a'].get('name', f"I{b['i']}")
    blk = place.Block(name, Path(b['ref']).stem, hi - lo, max(pys) - min(pys) + 20, 0, ins_n, outs_n)
    items.append(dict(i=b['i'], name=name, ref=Path(b['ref']).stem, x=float(b['x']), y=float(b['y']),
                      w=float(hi - lo), h=float(max(pys) - min(pys) + 20), ox=lo - float(b['x']),
                      oy=min(pys) - 10 - float(b['y']), wires=sorted(wires), labs=sorted(labs),
                      nin=sum(1 for d in dirs.values() if d == 'in'),
                      nout=sum(1 for d in dirs.values() if d == 'out'),
                      bxo=bxl - float(b['x']), byo=byl - float(b['y']),
                      pw=bxh - bxl, ph=byh - byl,
                      roe=float(hi) - bxh, loe=bxl - float(lo)))
    blocks.append(blk)
  # levels: longest driver chain from the ports (cycles cut after len(blocks) rounds)
  for _ in range(len(blocks)):
    for blk in blocks:
      drv = [d.lv for d in blocks if d is not blk and d.outs & blk.ins]
      blk.lv = 1 + max(drv) if drv else 0
      blk.lv = min(blk.lv, len(blocks))
  for it, blk in zip(items, blocks):
    it['lv'] = blk.lv
  enabled, by_id = _enabled(rules, tried)
  extra = []
  if enabled & {'classify-first', 'array-by-class'}:      # classify-first: before anything is placed
    extra.append(classify_first(items, (by_id.get('classify-first') or {}).get('params') or {}))
  costs, best = place.place(blocks, frame, pbox, target=CFG['place']['target_aspect'], gap=CFG['place']['gap'])

  g, moved = CFG['grid'], []
  for it, blk in zip(items, blocks):
    nx, ny = round((blk.x - it['ox']) / g) * g, round((blk.y - it['oy']) / g) * g
    dx, dy = nx - it['x'], ny - it['y']
    if not (dx or dy):
      continue
    moved.append(f"{blk.name} {sp.fmt(it['x'])},{sp.fmt(it['y'])} -> {sp.fmt(nx)},{sp.fmt(ny)}")
    move_item(doc, it, dx, dy)
  return setTmplt(M['placed'], dict(n=len(blocks), strategy=best, moved='; '.join(moved) or 'none')), \
      items, {'pbox': pbox, 'frame': frame, 'title_bottom': title_bottom, 'msgs': extra}


def move_item(doc, it, dx, dy):
  """Translate an item — its instance record, its labels and its stub wires — by (dx, dy)."""
  fm = sp.fmt
  t = sp.tokens(doc.recs[it['i']])
  doc.recs[it['i']] = ' '.join(t[:2] + [fm(float(t[2]) + dx), fm(float(t[3]) + dy)] + t[4:])
  for i in it['labs']:
    t = sp.tokens(doc.recs[i])
    doc.recs[i] = ' '.join(t[:2] + [fm(float(t[2]) + dx), fm(float(t[3]) + dy)] + t[4:])
  for i in it['wires']:
    t = sp.tokens(doc.recs[i])
    doc.recs[i] = ' '.join(['N', fm(float(t[1]) + dx), fm(float(t[2]) + dy), fm(float(t[3]) + dx),
                            fm(float(t[4]) + dy)] + t[5:])
  it['x'] += dx
  it['y'] += dy


def _clusters(vals, tol):
  """Sorted values in clusters: a gap > tol starts a new cluster (single linkage)."""
  out = []
  for v in sorted(vals):
    if out and v - out[-1][-1] <= tol:
      out[-1].append(v)
    else:
      out.append([v])
  return out


def _median(xs):
  xs = sorted(xs)
  n = len(xs)
  return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def _snap(v, g):
  return round(v / g) * g


def _in_left_band(it, pbox, margin):
  """True if the item is in the left band under the port column (item 10iv's first place)."""
  return pbox[0] - margin <= it['x'] <= pbox[0] + pbox[2] + margin


def _stem(s):
  """Fuzzy stem of an instance name: the bracketed index and the trailing digits dropped (R15 -> R,
  INV[23:0] -> INV, ADDB_1 -> ADDB_)."""
  return re.sub(r'\d+$', '', re.sub(r'\[.*$', '', s))


def _enabled(rules, tried):
  """(ids of the rules to apply, id -> rule): status enforced, or given with --try."""
  by_id = {r['id']: r for r in rules if isinstance(r, dict) and 'id' in r}
  return {rid for rid, r in by_id.items() if r.get('status') == 'enforced' or rid in tried}, by_id


def classify_first(items, p):
  """Rule classify-first (designer 2026-12-15), before anything is placed: every block is classified —
  driver (its ref starts with one of driver_prefixes), peripheral (place.PERIPH: the tie cells), or
  instantiation — and the instantiations are grouped by fuzzy comparison into similar instantiations:
  the same cell, or the same name stem with the same pin-direction signature (the counts of in/out pins).
  Tags every item with cls and grp; returns the report message."""
  dpref = tuple(p.get('driver_prefixes') or ('BUF', 'INV'))
  min_stem = p.get('min_stem', 2)
  for it in items:
    it['cls'] = ('driver' if it['ref'].startswith(dpref)
                 else 'periph' if it['ref'].startswith(place.PERIPH) else 'inst')
    it['grp'] = None
  par = list(range(len(items)))

  def find(a):
    while par[a] != a:
      par[a] = par[par[a]]
      a = par[a]
    return a

  for i in range(len(items)):
    for j in range(i + 1, len(items)):
      a, b = items[i], items[j]
      if a['cls'] != 'inst' or b['cls'] != 'inst':
        continue
      sa = _stem(a['name'])
      if a['ref'] == b['ref'] or (sa == _stem(b['name']) and len(sa) >= min_stem
                                  and (a['nin'], a['nout']) == (b['nin'], b['nout'])):
        par[find(i)] = find(j)
  groups = {}
  for i, it in enumerate(items):
    if it['cls'] == 'inst':
      it['grp'] = find(i)
      groups.setdefault(it['grp'], []).append(it)
  parts = []
  for mem in sorted(groups.values(), key=len, reverse=True):
    refs = {m['ref'] for m in mem}
    key = refs.pop() if len(refs) == 1 else '/'.join(sorted({_stem(m['name']) for m in mem}))
    parts.append(f'{key} x{len(mem)}')
  cnt = {'driver': 0, 'periph': 0, 'inst': 0}
  for it in items:
    cnt[it['cls']] += 1
  return setTmplt(M['classified'], dict(n=len(items), drivers=cnt['driver'], periph=cnt['periph'],
                                        inst=cnt['inst'], ngrp=len(groups), groups='; '.join(parts) or '-'))


def apply_rules(doc, items, ctx, rules, tried):
  """Step 4b: the post-placement fixes of the rules file, for the enabled rules. Returns the messages.
  A rule pass must never break the run: an error is reported and the placement kept as it is."""
  msgs = []
  enabled, by_id = _enabled(rules, tried)
  for rid in ('keep-frame-clear', 'array-by-class', 'grid-aligned', 'left-column-snug',
              'drivers-never-bottom', 'no-empty-band', 'close-gaps', 'check-spacing'):
    if rid not in enabled:
      continue
    fn = {'keep-frame-clear': rule_keep_frame_clear, 'array-by-class': rule_array_by_class,
          'grid-aligned': rule_grid_aligned, 'left-column-snug': rule_left_column_snug,
          'drivers-never-bottom': rule_drivers_never_bottom, 'no-empty-band': rule_no_empty_band,
          'close-gaps': rule_close_gaps, 'check-spacing': rule_check_spacing}[rid]
    try:
      msgs += fn(doc, items, ctx, by_id[rid].get('params') or {})
    except Exception as e:
      msgs.append(f'{rid}: skipped ({type(e).__name__}: {e})')
  return msgs


def pin_signatures(sch):
  """Per instance: per pin name, the sorted wire indices of its electrical component — what a move must
  leave untouched (designer 2026-12-15: verify after every move that the wires stay on their pins)."""
  out = []
  for ins in sch.insts():
    comps = {}
    for n, q in ins['pins'].items():
      comps[n] = tuple(sorted(sch.component(q, ins['i'])[0]))
    out.append((ins['i'], ins['a'].get('name', f"I{ins['i']}"), comps))
  return out


def attach_diff(before, after):
  """One line per pin whose component changed between two signatures."""
  amap = {i: (nm, pins) for i, nm, pins in after}
  bad = []
  for i, nm, pins in before:
    _an, ap = amap.get(i, (nm, {}))
    for pn, comp in pins.items():
      ac = ap.get(pn, ())
      if comp != ac:
        bad.append(f'{nm}.{pn}: component changed ({len(comp)} -> {len(ac)} wires)')
  return bad


def reconnect_stubs(doc):
  """Rule reconnect-stubs (designer 2026-12-15, KM_COEFF_GEN5 'disastrous'): a pin whose component is
  empty takes the nearest unclaimed stub wire whose end lies within stub_tol; that whole floating
  component (the wire, its labels, whatever else they join) is translated so the stub end sits exactly
  on the pin, and the pin takes the stub's net instead of a dangling net*_k. One report line each."""
  sch = sp.Sch(doc)
  tol = CFG['place'].get('stub_tol', 50)
  claimed, msgs = set(), []
  for ins in sch.insts():
    if ins['type'] in CFG['port_types'] or ins['type'] == 'label' \
            or ins['ref'].endswith(CFG['title_ref']):
      continue
    for n, q in ins['pins'].items():
      comp, touch = sch.component(q, ins['i'])
      if comp or touch:
        continue
      best = None
      for wi, wa, wb, wat in sch.wires():
        if wi in claimed:
          continue
        for e in (wa, wb):
          d = math.hypot(e[0] - q[0], e[1] - q[1])
          if d <= tol and (best is None or d < best[0]):
            best = (d, wi, e, wat)
      if best is None:
        continue
      _, wi, e, wat = best
      claimed.add(wi)
      delta = (q[0] - e[0], q[1] - e[1])
      ws2, _ = sch.component(e, ins['i'])
      labs = [li for li in sch.insts() if li['type'] == 'label'
              and any(any(sp.on_seg(pp, a, b) for pp in li['pins'].values())
                      for j, a, b, _ in sch.wires() if j in ws2)]
      for j, a, b, _ in sch.wires():
        if j not in ws2:
          continue
        t = sp.tokens(doc.recs[j])
        doc.recs[j] = ' '.join(['N', sp.fmt(a[0] + delta[0]), sp.fmt(a[1] + delta[1]),
                                sp.fmt(b[0] + delta[0]), sp.fmt(b[1] + delta[1])] + t[5:])
      for li in labs:
        t = sp.tokens(doc.recs[li['i']])
        doc.recs[li['i']] = ' '.join(t[:2] + [sp.fmt(float(t[2]) + delta[0]),
                                              sp.fmt(float(t[3]) + delta[1])] + t[4:])
        claimed.add(li['i'])
      lab = sp.attrs(wat).get('lab', '?')
      msgs.append(setTmplt(M['rejoined'], dict(block=ins['a'].get('name', f"I{ins['i']}"), pin=n,
                                               lab=lab, dx=sp.fmt(delta[0]), dy=sp.fmt(delta[1]))))
  return msgs


def rule_array_by_class(doc, items, ctx, p):
  """Rule array-by-class (designer 2026-12-15): each classification kept together in one array — members
  placed per pair, cumulatively: each starts exactly edge_gap past its predecessor's right edge, each row
  row_gap plus the name-row allowance below the previous row's tallest box — so the array takes no more
  room than it needs (item 7 / 15.8 compactness) and the configured gaps are the real gaps between
  neighbouring edges. Filled in signal order (level, then position) left to right, then down, roughly
  rectangular and preferring the landscape shape (guideline 6c). The groups are formed largest first; a group whose array
  would come within clearance of another block's box, an earlier array or the port column tries bounded
  anchor shifts (right, down, diagonal, twice right) and is left as it is only if none is clear (wire ends
  sharing a coordinate merge into one node in the netlists: KM_COEFF_GEN5 trial 2026-12-15, REVERTED on a
  COEF stub landing on X2's UPD_CLK pin)."""
  msgs, g = [], CFG['grid']
  gp = p.get('group_gap', 50)             # space between two different groups (arrays), grid units
  eg = p.get('edge_gap', 30)              # true edge-to-edge gap between neighbouring members' boxes
  rg = p.get('row_gap', 30)               # true gap below the previous row's tallest box, + name_row
  min_count = p.get('min_count', 2)
  clr = p.get('clearance', g)
  classes = set(p.get('classes') or ('inst', 'driver'))
  groups = {}
  for k, it in enumerate(items):
    if it.get('cls') == 'driver' and 'driver' in classes:
      groups.setdefault(('driver',), []).append(k)
    elif it.get('cls') == 'inst' and 'inst' in classes and it.get('grp') is not None:
      groups.setdefault(('grp', it['grp']), []).append(k)

  def box(it):                            # a block's full graphical box: stub wires and labels included
    return (it['x'] + it['ox'], it['y'] + it['oy'], it['w'], it['h'])

  pbox = ctx.get('pbox')
  head = p.get('head', 60)                 # keep the cascade clear of the title band close-gaps defends
  cur_x = pbox[0] + pbox[2] + gp if pbox else min((it['x'] for it in items), default=0)
  cur_y = pbox[1] + head if pbox else 0    # the first array starts top-left of the free area, below the
                                           # ports' top line: no unfilled corner (designer 2026-12-15)
  done, skipped, taken = [], [], []       # taken: the committed target boxes of the formed arrays
  for key, ks in sorted(groups.items(),
                        key=lambda kv: (min(items[k].get('lv', 0) for k in kv[1]), -len(kv[1]), str(kv[0]))):
    if len(ks) < min_count:
      continue
    mem = sorted((items[k] for k in ks), key=lambda it: (it.get('lv', 0), it['y'], it['x']))
    refs = {m['ref'] for m in mem}
    label = ('drivers' if key[0] == 'driver' else next(iter(refs)) if len(refs) == 1
             else '/'.join(sorted({_stem(m['name']) for m in mem})))
    n = len(mem)
    cols = n if n <= 2 else math.ceil(math.sqrt(n))
    rows = math.ceil(n / cols)
    if rows > cols:                       # prefer the landscape shape (guideline 6c)
      cols, rows = rows, cols
    nr = CFG.get('name_row', 30)          # ink xschem paints above each box; unmeasured until the
                                          # render program exists (provenance: designer 2026-12-15)
    rowh = [max(m['h'] for i, m in enumerate(mem) if divmod(i, cols)[0] == r) for r in range(rows)]

    def lay(sx, sy):
      """Cumulative per-pair placement (designer 2026-12-15, citing item 7 / 15.8 compactness): every
      member starts exactly eg past its predecessor's right edge and every row starts rg plus the
      name-row allowance past the previous row's tallest box — the array takes no more room than it
      needs, and the configured gap is the real gap between neighbouring edges."""
      lefts, tops = [], []
      for i, m in enumerate(mem):
        r, c = divmod(i, cols)
        lefts.append(cur_x + sx if c == 0 else lefts[i - 1] + mem[i - 1]['w'] + eg)
        tops.append(cur_y + sy if r == 0 else tops[-1] + rowh[r - 1] + nr + rg)
      return [(m, _snap(lf - m['ox'], g), _snap(tp - m['byo'], g))
              for m, lf, tp in zip(mem, lefts, tops)]
    members = {id(it) for it in mem}
    others = [box(it) for it in items if id(it) not in members] + taken
    if ctx.get('pbox'):
      others = others + [tuple(ctx['pbox'])]

    def clashes(plan):
      return any(ax < bx + bw + clr and bx < ax + aw + clr and ay < by + bh + clr and by < ay + ah + clr
                 for it, tx, ty in plan
                 for ax, ay, aw, ah in [(tx + it['ox'], ty + it['oy'], it['w'], it['h'])]
                 for bx, by, bw, bh in others)

    plan, shift = None, (0, 0)
    st_x = _snap(max(m['w'] for m in mem) + eg, g)     # bounded search for a clear slot, in whole-unit steps
    st_y = _snap(max(rowh) + nr + rg, g)
    for sx, sy in ((0, 0), (st_x, 0), (2 * st_x, 0), (3 * st_x, 0), (4 * st_x, 0),
                   (0, st_y), (st_x, st_y), (0, 2 * st_y)):
      cand = lay(sx, sy)
      if not clashes(cand):
        plan, shift = cand, (sx, sy)
        break
    if plan is None:
      skipped.append(f'{label} x{n} (no clear slot within {clr:g}g of another block among the tried shifts)')
      continue
    taken += [(tx + it['ox'], ty + it['oy'], it['w'], it['h']) for it, tx, ty in plan]
    for it, tx, ty in plan:
      dx, dy = tx - it['x'], ty - it['y']
      if dx or dy:
        move_item(doc, it, dx, dy)
    done.append(f'{label} x{n} {cols}x{rows}, gaps {eg:g}/{rg:g}g at {cur_x + shift[0]:g},'
                f'{cur_y + shift[1]:g}' + (f', shifted {shift[0]:g},{shift[1]:g}g' if shift != (0, 0) else ''))
    cur_y += sum(rowh) + (rows - 1) * (nr + rg) + gp   # the next group starts group_gap below this array
  if done or skipped:
    msgs.append(setTmplt(M['arrayed'], dict(detail='; '.join(done) or 'none',
                                            skipped='; '.join(skipped) or 'none')))
  return msgs


def rule_keep_frame_clear(doc, items, ctx, p):
  """Rule keep-frame-clear (designer 2026-12-15, process order: title bar first, then the pins, then move
  any group out of their way before grouping begins): the title band and the pin column are reserved
  ground. Every unit — classification, driver set, peripheral or singleton — whose graphical box touches
  either is translated by the least amount that clears both (down first, then right), in sweeps until
  nothing overlaps; the grouping rules then start from an overlap-free sheet."""
  msgs, g = [], CFG['grid']
  sep, max_move = p.get('sep', 10), p.get('max_move', 2000)
  pbox, frame = ctx.get('pbox'), ctx.get('frame')
  if not items:
    return msgs
  if not any(it.get('cls') for it in items):        # the pass needs the classification even alone
    classify_first(items, {})
  res = []
  if pbox:
    res.append(tuple(pbox))
  if frame:
    res.append((frame[0], 0, frame[2] - frame[0], max(pbox[1] if pbox else 0, 1)))
  if not res:
    return msgs

  def hit(bs, r):
    bx, by, bw, bh = bs
    rx, ry, rw, rh = r
    return bx < rx + rw + sep and rx < bx + bw + sep and by < ry + rh + sep and ry < by + bh + sep

  def units():
    gr = {}
    for k, it in enumerate(items):
        key = (('driver',) if it.get('cls') == 'driver' else
               ('grp', it.get('grp')) if it.get('cls') == 'inst' else ('periph', it['ref']))
        gr.setdefault(key, []).append(k)
    return gr

  n_moved = 0
  for _sweep in range(4):
    changed = 0
    for key, ks in sorted(units().items(), key=lambda kv: str(kv[0])):
      mem = [items[k] for k in ks]
      mine = [(m['x'] + m['ox'], m['y'] + m['oy'], m['w'], m['h']) for m in mem]
      if not any(hit(b, r) for b in mine for r in res):
        continue
      dx = dy = 0
      for t in range(g, max_move + 1, g):                 # least translation: down first, then right
        if not any(hit((bx, by + t, bw, bh), r) for bx, by, bw, bh in mine for r in res):
          dy = t
          break
      if not dy:
        for t in range(g, max_move + 1, g):
          if not any(hit((bx + t, by, bw, bh), r) for bx, by, bw, bh in mine for r in res):
            dx = t
            break
      if dx or dy:
        for m in mem:
          move_item(doc, m, dx, dy)
        changed += 1
        n_moved += 1
        label = 'drivers' if key[0] == 'driver' else (mem[0]['ref'] if len(mem) == 1 else f'{mem[0]["ref"]} x{len(mem)}')
        msgs.append(f'keep-frame-clear: {label} moved {dx:g},{dy:g} clear of the title band / pin column')
    if not changed:
      break
  if not msgs:
    msgs.append('keep-frame-clear: sheet already clear of the title band and the pin column')
  return msgs


def rule_close_gaps(doc, items, ctx, p):
  """Rule close-gaps (designer 2026-12-15: 'check for empty space and move groups to minimise it'): the last
  pass of step 4b. Every classification AND every singleton stays where place.py put it but slides, as one
  rigid unit (its internal arrangement kept), left and up as far as a margin around every box against all
  other units and the reserved port column and title band allows — up-and-left tried first, left-then-up
  only when that cannot move the unit, so units migrate toward the top-left and fill the open space
  instead of freezing behind whatever blocks one ray (KM_COEFF_GEN5: X2 climbs into the top-left hole and
  the CLA24 array seats beside it, the RGE24 grid following up below). Smallest unit first; one pass."""
  msgs, g = [], CFG['grid']
  margin, max_slide = p.get('margin', 50), p.get('max_slide', 1500)
  pbox, frame = ctx.get('pbox'), ctx.get('frame')
  if not items:
    return msgs
  # reserved: the port column and the title band, plus sheet boundaries — nothing lands left of the leftmost
  # content or above y = 0 (the port column is short, y 140..290 in KM_COEFF_GEN5, so without these walls a
  # unit could slide straight off the sheet); every other item, peripherals included, is a fixed obstacle
  lw = min([v for v in (pbox[0] if pbox else None, frame[0] if frame else None) if v is not None], default=0)
  reserved = [tuple(pbox)] if pbox else []
  if frame:
    reserved.append((frame[0], 0, frame[2] - frame[0],
                     ctx.get('title_bottom') or max(pbox[1] if pbox else 0, 1)))
  reserved.append((lw - 100000, -100000, 100000, 200000))          # left wall at x <= lw
  reserved.append((-100000, -100000, 200000, 100000))              # top wall at y <= 0

  def boxes_of(mem):
    return [(m['x'] + m['ox'], m['y'] + m['oy'], m['w'], m['h']) for m in mem]

  def apart(b1, b2, need):
    """True when the two boxes are not adjacent: they keep `need` on whichever axis separates them
    (a diagonal neighbour with one axis wide open is not a spacing violation — designer 2026-12-15)."""
    gx = max(b1[0] - (b2[0] + b2[2]), b2[0] - (b1[0] + b1[2]))
    gy = max(b1[1] - (b2[1] + b2[3]), b2[1] - (b1[1] + b1[3]))
    return gx >= need or gy >= need

  def clear(bs, others, mrg):
    return all(apart(b, o, mrg) for b in bs for o in others)

  groups = {}
  for k, it in enumerate(items):
    if it.get('cls') == 'periph':
      continue                                    # the peripheral column stays under the ports
    key = ('driver',) if it.get('cls') == 'driver' else ('grp', it.get('grp'))
    groups.setdefault(key, []).append(k)
  # smallest unit first: a lone block claims its hole before the big arrays seat against their margins
  # (designer 2026-12-15: X2 into the empty space, then the CLA array closes to its 50g margin)
  for key, ks in sorted(groups.items(), key=lambda kv: (len(kv[1]), str(kv[0]))):
    mem = [items[k] for k in ks]
    mine = boxes_of(mem)
    skip = set(ks)
    others = reserved + [(m['x'] + m['ox'], m['y'] + m['oy'], m['w'], m['h'])
                         for j, m in enumerate(items) if j not in skip]
    label = 'drivers' if key[0] == 'driver' else f'{mem[0]["ref"]} x{len(mem)}'

    def slide(order, mrg):
      """One greedy ray: 'lu' slides left then up, 'ul' up then left."""
      L = U = 0
      if order == 'lu':
        while L + g <= max_slide and clear([(bx - L - g, by, bw, bh) for bx, by, bw, bh in mine], others, mrg):
          L += g
        while U + g <= max_slide and clear([(bx - L, by - U - g, bw, bh) for bx, by, bw, bh in mine], others, mrg):
          U += g
      else:
        while U + g <= max_slide and clear([(bx, by - U - g, bw, bh) for bx, by, bw, bh in mine], others, mrg):
          U += g
        while L + g <= max_slide and clear([(bx - L - g, by, bw, bh) for bx, by, bw, bh in mine], others, mrg):
          L += g
      return L, U

    # both orders, kept only if it lands closer to the top-left: X2's minimal leftward step put the 50g
    # margin to the tie cells' labels across its climb, freezing it mid-sheet (designer 2026-12-15). If
    # neither order moves the unit at the margin, retry at the fallback separation (touching allowed):
    # a unit wedged closer than the margin must still reach the open space, and later units keep the
    # margin against where it landed
    fb = p.get('fallback_sep', 30)          # label edges must keep 30g even when wedged (designer)
    best = None
    for mrg in ((margin, fb) if fb < margin else (margin,)):
      for order in ('ul', 'lu'):            # up-and-left first, left-and-up only if that cannot move it
        cand = slide(order, mrg)
        if cand != (0, 0):
          best = cand
          break
      if best:
        break
    L, U = best or (0, 0)
    if L or U:
      for m in mem:
        move_item(doc, m, -L, -U)
      msgs.append(f'close-gaps: {label} slid left {L:g}g, up {U:g}g')
    else:
      msgs.append(f'close-gaps: {label} stays put (no slide clear within {max_slide:g}g)')
  return msgs


def rule_check_spacing(doc, items, ctx, p):
  """Rule check-spacing (designer 2026-12-15: 'do you look at spacing after doing a group move?'): the last
  pass of step 4b. Every group move was decided by precomputed clash tests against recorded boxes; this
  pass re-measures the result — every pair of blocks, padded label extents included — and reports any pair
  whose separating edge distance falls below min_gap, or that intersects."""
  msgs = []
  need = p.get('min_gap', 30)
  if len(items) < 2:
    return msgs
  bx = [(it['x'] + it['ox'], it['y'] + it['oy'], it['w'], it['h'], it['name']) for it in items]
  bad, n_pairs = [], 0
  for i in range(len(bx)):
    ax, ay, aw, ah, an = bx[i]
    for j in range(i + 1, len(bx)):
      cx, cy, cw, ch, cn = bx[j]
      n_pairs += 1
      gx = max(ax - (cx + cw), cx - (ax + aw))       # > 0: separated horizontally by gx
      gy = max(ay - (cy + ch), cy - (ay + ah))
      if gx < need and gy < need:                    # adjacent on both axes: the edges are too close
        bad.append(f'{an} & {cn}: {gx:g},{gy:g}')
  if bad:
    msgs.append(f'check-spacing: {len(bad)} of {n_pairs} pairs under {need:g}g (label edges too close): ' +
                '; '.join(bad[:12]) + ('; …' if len(bad) > 12 else ''))
  else:
    msgs.append(f'check-spacing: all {n_pairs} block pairs keep >= {need:g}g between their edges')
  return msgs


def rule_grid_aligned(doc, items, ctx, p):
  """A grid of like blocks (3+ of one cell) aligned on the blocks themselves: every column at one x, every
  row at one y, equal pitch (designer 2026-12-11, hand fix of KM_COEFF_GEN5, rule a)."""
  msgs, g = [], CFG['grid']
  tol_x, tol_y, max_snap = p.get('x_tol', 150), p.get('y_tol', 60), p.get('max_snap', 160)
  groups = {}
  for k, it in enumerate(items):
    groups.setdefault(it['ref'], []).append(k)
  n_moved = 0
  for ref, ks in sorted(groups.items()):
    if len(ks) < p.get('min_count', 3):
      continue
    cx = _clusters([items[k]['x'] for k in ks], tol_x)
    cy = _clusters([items[k]['y'] for k in ks], tol_y)
    if len(cx) < 2 and len(cy) < 2:
      continue
    rx = {v: n for n, cl in enumerate(cx) for v in cl}
    ry = {v: n for n, cl in enumerate(cy) for v in cl}

    def targets(cl):
      means = [sum(c) / len(c) for c in cl]
      if len(means) == 1:
        return means
      med = _median([means[n + 1] - means[n] for n in range(len(means) - 1)])
      return means if med <= 0 else [means[0] + n * med for n in range(len(means))]

    tx, ty = targets(cx), targets(cy)
    for k in ks:
      it = items[k]
      dx = _snap(tx[rx[it['x']]] - it['x'], g)
      dy = _snap(ty[ry[it['y']]] - it['y'], g)
      if abs(dx) > max_snap or abs(dy) > max_snap:
        msgs.append(f'grid-aligned: {it["name"]} not snapped (move {sp.fmt(dx)},{sp.fmt(dy)} '
                    f'> max_snap {max_snap}g)')
        continue
      if dx or dy:
        move_item(doc, it, dx, dy)
        n_moved += 1
  if n_moved:
    msgs.append(f'grid-aligned: {n_moved} block(s) snapped to their columns/rows at equal pitch')
  return msgs


def rule_left_column_snug(doc, items, ctx, p):
  """The left column of small blocks (tie cells, inverters, clock buffers) kept snug under the ports
  (designer 2026-12-11, hand fix of KM_COEFF_GEN5, rule c)."""
  msgs, g = [], CFG['grid']
  pbox = ctx.get('pbox')
  if not pbox or not items:
    return msgs
  margin, gap = p.get('margin', 50), p.get('gap', 20)
  y1 = pbox[1] + pbox[3]
  left = [it for it in items if it['ref'].startswith(place.PERIPH) and _in_left_band(it, pbox, margin)
          and it['y'] >= y1]
  if not left:
    return msgs
  dy = _snap(y1 + gap - min(it['y'] for it in left), g)
  if abs(dy) < g:
    return msgs
  for it in left:
    move_item(doc, it, 0, dy)
  msgs.append(f'left-column-snug: {len(left)} peripheral block(s) under the port column moved by {sp.fmt(dy)}g')
  return msgs


def rule_drivers_never_bottom(doc, items, ctx, p):
  """Buffers and drivers go near the top or near the left, never at the right or bottom (guideline 6b): a
  driver block in the bottom band or the right band is moved as one unit to the left under the ports."""
  msgs, g = [], CFG['grid']
  pbox = ctx.get('pbox')
  if not pbox or not items:
    return msgs
  margin, gap = p.get('margin', 50), p.get('gap', 20)
  tol = p.get('cluster_tol', 60)
  drivers = [k for k, it in enumerate(items) if it['ref'].startswith(('BUF', 'INV'))]
  if not drivers:
    return msgs
  cy = _clusters([it['y'] for it in items], tol)
  cx = _clusters([it['x'] for it in items], tol)
  ry = {v: n for n, cl in enumerate(cy) for v in cl}
  rx = {v: n for n, cl in enumerate(cx) for v in cl}
  bottom, right = len(cy) - 1, len(cx) - 1
  viol = [k for k in drivers if (ry[items[k]['y']] == bottom or rx[items[k]['x']] == right)
          and not _in_left_band(items[k], pbox, margin)]
  if not viol:
    return msgs
  vs = [items[k] for k in viol]
  left_per = [it for it in items if it['ref'].startswith(place.PERIPH) and _in_left_band(it, pbox, margin)]
  target_x = _median([it['x'] for it in left_per]) if left_per else pbox[0]
  target_y = max([it['y'] + it['h'] for it in left_per], default=pbox[1] + pbox[3]) + gap
  dx = _snap(target_x - min(it['x'] for it in vs), g)
  dy = _snap(target_y - min(it['y'] for it in vs), g)
  for it in vs:
    move_item(doc, it, dx, dy)
  names = ', '.join(it['name'] for it in vs[:3]) + (f' +{len(vs) - 3} more' if len(vs) > 3 else '')
  msgs.append(f'drivers-never-bottom: {len(vs)} driver block(s) ({names}) moved from the bottom/right to the '
              f'left under the ports by {sp.fmt(dx)},{sp.fmt(dy)}g')
  return msgs


def rule_no_empty_band(doc, items, ctx, p):
  """No empty band between groups: a lone block (alone in its row band) fills the end of a partial row of
  another band rather than sitting alone between the bands (designer 2026-12-11, hand fix of KM_COEFF_GEN5,
  rule b). Conservative: the band with the most room at its end is chosen."""
  msgs, g = [], CFG['grid']
  tol = p.get('y_tol', 60)
  bands = _clusters([it['y'] for it in items], tol)
  band_of = {v: n for n, cl in enumerate(bands) for v in cl}
  overall_x1 = max(it['x'] + it['w'] for it in items)
  for k, it in enumerate(items):
    n = band_of[it['y']]
    if len(bands[n]) > 1 or it['ref'].startswith(place.PERIPH):
      continue                      # not lone; peripherals are laid out last (item 15.5)
    best = None                     # (room at the end, target x, target y) of a partial row to fill
    for n2, cl2 in enumerate(bands):
      if n2 == n or len(cl2) < p.get('min_count', 2):
        continue
      ks2 = [j for j in items if band_of[items[j]['y']] == n2]
      xs2 = sorted(items[j]['x'] for j in ks2)
      med = _median([xs2[i + 1] - xs2[i] for i in range(len(xs2) - 1)])
      room = overall_x1 - (xs2[-1] + p.get('gap', 40) + it['w'])
      if room >= 0 and (best is None or room > best[0]):
        best = (room, xs2[-1] + med, _median([items[j]['y'] for j in ks2]))
    if best is None:
      msgs.append(f'no-empty-band: {it["name"]} stays alone (no partial row with room at its end)')
      continue
    ox, oy = it['x'], it['y']
    tx = _snap(min(best[1], overall_x1 - it['w']), g)
    ty = _snap(best[2], g)
    move_item(doc, it, tx - it['x'], ty - it['y'])
    msgs.append(f'no-empty-band: {it["name"]} moved from its lone row to the end of a partial row '
                f'({sp.fmt(ox)},{sp.fmt(oy)} -> {sp.fmt(it["x"])},{sp.fmt(it["y"])})')
  return msgs


def main():
  ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
  ap.add_argument('sch')
  ap.add_argument('--yes', action='store_true', help='accept the pin phase without its dialog')
  ap.add_argument('--dry-run', action='store_true', help='write nothing in std28_lib; the proposal goes to the run folder')
  ap.add_argument('--labels-only', action='store_true', help='compact labels and repair detached stubs only: '
                  'skip the pin phase and the placement (nothing moves into an array)')
  ap.add_argument('--sandbox', default=None, help='a std28_lib-like folder for the pin phase (parents searched and '
                  'leave list kept only there): sandbox mode, tools/fix_sandbox.py')
  ap.add_argument('--rules', default=None, help='the fixing rules file (default tools/fix_in_place_rules.yaml)')
  ap.add_argument('--try', dest='try_rules', default='', help='comma-separated rule ids applied for this run '
                  'whatever their status (a sandbox trial, without editing the file)')
  args = ap.parse_args()
  rules_p = Path(args.rules) if args.rules else ROOT / 'tools' / 'fix_in_place_rules.yaml'
  rules = yaml.safe_load(rules_p.read_text())['rules'] if rules_p.exists() else []
  tried = {s for s in args.try_rules.split(',') if s}
  unknown = tried - {r.get('id') for r in rules if isinstance(r, dict)}
  if unknown:
    print(f'warning: --try ids not in {rules_p}: {sorted(unknown)}')
  sch_p = Path(args.sch).expanduser()
  if not sch_p.is_file():                  # LIB/sch/CELL.sch is also looked up in std28_lib (absolute paths: unchanged)
    in_lib = Path(CFG['std28_lib']) / sch_p
    if not in_lib.is_file():
      sys.exit(setTmplt(M['no_sch'], dict(tried=sch_p.absolute(), lib=in_lib)))
    sch_p = in_lib
  sch_p = sch_p.resolve()
  sym_p = sch_p.parent.parent / 'sym' / (sch_p.stem + '.sym')
  stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
  run = ROOT / CFG['review_dir'] / setTmplt(CFG['templates']['run_dir'], dict(cell=sch_p.stem, stamp=stamp))
  run.mkdir(parents=True)
  lines = []

  def say(step, text):
    lines.append(setTmplt(CFG['templates']['line'], dict(step=step, text=text)))
    print(lines[-1], flush=True)

  # 1. originals
  shutil.copy2(sch_p, run)
  if sym_p.exists():
    shutil.copy2(sym_p, run)
  render(sch_p, run / 'before.png')
  orig = {k: xnet(sch_p, run / 'orig_net', k) for k in ('v', 'spice')}
  say(1, setTmplt(M['saved'], dict(dir=run)))

  # 2. pin phase
  if args.labels_only:
    say(2, M['skip_pins'])
    base = orig
  else:
    cmd = [CFG['python'], str(ROOT / 'tools' / 'sym_pinnumber.py'), str(sch_p)]
    if args.sandbox:
      cmd += ['--sandbox', args.sandbox]
    cmd += ['--check'] if args.dry_run else (['--yes'] if args.yes else [])
    pp = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    (run / 'pin_phase.log').write_text(pp.stdout + pp.stderr)
    verdict = next((ln.split('result: ', 1)[1] for ln in reversed(pp.stdout.splitlines()) if 'result: ' in ln),
                   f'no result (exit {pp.returncode}); see pin_phase.log')
    say(2, setTmplt(M['pin_phase'], dict(verdict=verdict)))

  # 2b. the first geometry step: reconnect the stubs a resized symbol (or the drawing) left detached, then
  #     netlist as a gate — a schematic that does not netlist is fatal and nothing is placed (designer
  #     2026-12-15). It follows the pin phase because the pin phase moves pins and can detach stubs itself.
  doc = sp.Doc(sch_p)
  for m in reconnect_stubs(doc):          # every mode: connectivity is repaired before anything else
    say('2b', m)
  gs = run / 'gate_src'                               # the gate file keeps the cell's name: xschem names
  gs.mkdir(exist_ok=True)                             # the Verilog module after the file stem
  (gs / sch_p.name).write_text(doc.text())            # before compaction: the baseline stays independent
  done = compact(doc)                                 # of how the labels are shortened
  try:
    gate = {k: xnet(gs / sch_p.name, run / 'gate_net', k) for k in ('v', 'spice')}
  except RuntimeError:
    gate = {}
  # the gate keys on both netlists being produced, non-empty, with a module line: xschem 3.4.8RC was seen
  # to exit 10 even on success and to still emit a netlist for a missing symbol or a garbage record, so
  # those corruptions are caught by the post-placement netlist diff and the step 4v check instead
  if not gate.get('v') or not gate.get('spice') \
          or not any(ln.startswith('module ') for ln in gate['v']):
    say('G', setTmplt(M['fatal_netlist'], dict(v='ok' if gate.get('v') else 'MISSING',
                                               s='ok' if gate.get('spice') else 'MISSING')))
    return 2
  base = gate                                         # placement is judged against the repaired schematic
  sig0 = None if args.labels_only else pin_signatures(sp.Sch(doc))
  say(3, setTmplt(M['labels'], dict(n=len(done), examples='; '.join(f'{a[:40]}... -> {b}' if len(a) > 40 else
                                                                      f'{a} -> {b}' for a, b in done[:3])))
      if done else M['no_labels'])
  if args.labels_only:
    say(4, M['skip_place'])
    items, ctx = [], {}
  else:
    msg, items, ctx = arrange(doc, rules, tried)
    say(4, msg)
    for m in ctx.get('msgs', []):
      say(4, m)
    if items:
      for m in apply_rules(doc, items, ctx, rules, tried):
        say('4b', m)
      bad = attach_diff(sig0, pin_signatures(sp.Sch(doc)))
      say('4v', setTmplt(M['attach_bad'], dict(detail='; '.join(bad[:8]))) if bad
          else setTmplt(M['attach_ok'], dict(n=sum(len(c) for _i, _nm, c in sig0))))

  # 5. check
  target = run / 'new' / sch_p.name if args.dry_run else sch_p
  target.parent.mkdir(parents=True, exist_ok=True)
  target.write_text(doc.text())
  after = {k: xnet(target, run / 'new_net', k) for k in ('v', 'spice')}
  if after['v'] != base['v']:
    diff = run / 'verilog.diff'
    diff.write_text('\n'.join(difflib.unified_diff(base['v'], after['v'], 'baseline', 'fixed', lineterm='')))
    if not args.dry_run:
      sch_p.write_text((gs / sch_p.name).read_text())   # back to the repaired, pre-placement state
    say(5, setTmplt(M['reverted'], dict(diff=diff)))
  else:
    say(5, setTmplt(M['same'], dict(spice='identical' if after['spice'] == base['spice'] else 'DIFFERENT')))
  if not args.dry_run:
    say(5, setTmplt(M['orig_cmp'], dict(v='identical' if after['v'] == orig['v'] else 'different',
                                        s='identical' if after['spice'] == orig['spice'] else 'different')))
  else:
    say(5, setTmplt(M['dry'], dict(path=target)))
  render(target, run / 'after.png')
  say(5, setTmplt(M['renders'], dict(before=run / 'before.png', after=run / 'after.png')))
  (run / 'report.txt').write_text('\n'.join(lines) + '\n')
  return 1 if after['v'] != base['v'] else 0


if __name__ == '__main__':
  sys.exit(main())
