"""Rating of xschem schematics and symbols: for each rule of docs/schem_rules_inventory.yaml that a program can measure, a score from
0 to 1 for each file (1 = conforms fully), and a weighted file rating from 0 to 10. Rules, weights and texts: xsch_rate.yaml.
Explained: docs/xsch_rate.md. Run from the project root: no path = rate km_lib; a folder = rate it; files = every rule's score."""

import argparse, collections, subprocess, sys, time
from pathlib import Path
from string import Template

import yaml

lib_dir = Path.cwd() / 'lib'
sys.path.insert(0, str(lib_dir))
from copy_folders import load_cfg
import step_by_step as sbs
import xsch_items as xi
import xsch_parser as xp
import xsch_skip as xs

CFG = load_cfg(Path(__file__).with_suffix('.yaml'))
setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)


# ---- schematics ----
def kind_of(path):
    """The schematic type of a file (docs/schem_rules_inventory.yaml applies_to): sym, bench (TST_*.sch, any case) or cell."""
    if path.suffix == '.sym': return 'sym'
    return 'bench' if path.stem.upper().startswith(CFG['bench_prefix']) else 'cell'


def sch_counts(found):
    """Every connectivity rule's (violations, items) for one schematic, from the design rule check of lib/xsch_items.py."""
    insts = found['insts']
    wires = found['wires']
    kinds = collections.Counter(i['kind'] for i in insts)
    alone = xi.floating(found)
    faults, joined, opens = xi.sort_floating(found, alone)
    dups = [d for d in xi.duplicates(found) if d[0] != 'label']
    dead = [d for d in xi.dead_ports(found) if d[5]]
    ends = 2 * len(wires)
    return {'subcircuits-exist': (len(found['missing']), kinds['instance']),
            'no-detached-stubs': (len(xi.dangling(found)), ends),
            'no-floating-labels': (len(faults), kinds['label'] + kinds['port']),
            'label-width-matches-pin': (len(xi.width_faults(found)), kinds['label'] + kinds['port']),
            'ports-reach-instances': (len(dead), kinds['port']),
            'one-name-per-net': (len(xi.shorts(found)), len(xi.groups(found))),
            'unique-names': (len(dups), kinds['instance'] + kinds['port']),
            'no-zero-wires': (len(xi.zero_wires(found)), len(wires)),
            'wire-lab-current': (len(xi.stale_labs(found)), len(wires))}


def points(found):
    """Every point of the drawing that has a place: wire ends and instance pins (a symbol's body is not read, so pins stand for it)."""
    pts = [(w[0], w[1]) for w in found['wires']] + [(w[2], w[3]) for w in found['wires']]
    return pts + [(x, y) for i in found['insts'] if i['kind'] != 'title' for _, x, y in i['pins']]


def layout_counts(found):
    """The layout rules' (violations, items), or a ratio, for one cell or bench: title at the top left, every coordinate positive (title
    included), ports in one column, aspect."""
    insts = found['insts']
    title = [i for i in insts if i['kind'] == 'title']
    pts = points(found)
    if len(title) != 1 or not pts: return {}
    item = found['items'][title[0]['at']]
    tx, ty = float(item['x']), float(item['y'])
    left, right = CFG['title']['left'], CFG['title']['right']
    tol = CFG['title']['tolerance']
    xs = [x for x, _ in pts]
    ys = [y for _, y in pts]
    above = int(min(ys) < ty - tol or min(xs) < tx + left - tol)
    ports = [i['pins'][0][1] for i in insts if i['kind'] == 'port']
    column = collections.Counter(ports).most_common(1)[0][0] if ports else 0
    off_column = sum(1 for x in ports if x != column)
    width = max(max(xs), tx + right) - min(min(xs), tx + left)
    height = max(ys) - min(min(ys), ty)
    negative = int(min(min(xs), tx + left) < 0 or min(min(ys), ty - CFG['title']['top']) < 0)
    return {'title-top-left': (above, 1), 'positive-coordinates': (negative, 1), 'port-column': (off_column, len(ports)),
            'aspect-ratio': ('ratio', width / height if height else 0.0, width <= right - left + tol)}


def aspect_score(ratio, title_wide):
    """Score of a width:height ratio: 1 inside the accepted range; falling linearly to 0 at the far limits. A drawing no wider than the
    title block is as narrow as it can be, so only a ratio below the range counts against it (xschem_drawing.md item 15.1, small cells)."""
    a = CFG['aspect']
    if a['low'] <= ratio <= a['high']: return 1.0
    if ratio > a['high']: return 1.0 if title_wide else max(0.0, (a['zero_high'] - ratio) / (a['zero_high'] - a['high']))
    return max(0.0, (ratio - a['zero_low']) / (a['low'] - a['zero_low']))


# ---- symbols ----
def sym_parts(text):
    """A box symbol's parts: its box (x1, y1, x2, y2), its pins (name, x, y), its texts (text, x, y, size). None if it is not a box
    symbol (exactly one box on layer 4, no arcs or polygons: xschem_drawing.md item 0ii)."""
    items = xp.parse(text)
    boxes = [i for i in items if i['rec'] == 'B' and i['layer'] == CFG['sym']['box_layer']]
    shaped = [i for i in items if i['rec'] in ('A', 'P')]
    if len(boxes) != 1 or shaped: return None
    b = boxes[0]
    box = tuple(float(b[k]) for k in ('x1', 'y1', 'x2', 'y2'))
    pins = [(xp.attrs(i['prop']).get('name', ''), (float(i['x1']) + float(i['x2'])) / 2, (float(i['y1']) + float(i['y2'])) / 2)
            for i in items if i['rec'] == 'B' and i['layer'] == str(CFG['pin_layer'])]
    texts = [(i['text'], float(i['x']), float(i['y']), float(i['yscale'])) for i in items if i['rec'] == 'T']
    return box, pins, texts


def sym_counts(text):
    """Every symbol rule's (violations, items) for one box symbol (xschem_drawing.md items 7, 9); {} if it is not a box symbol or has
    no VDD,VSS pin (items 7 and 9 describe the digital box symbol; analog symbols such as resistors are drawn otherwise)."""
    parts = sym_parts(text)
    if parts is None: return {}
    (x1, y1, x2, y2), pins, texts = parts
    S = CFG['sym']
    supply = [p for p in pins if p[0] == S['supply']]
    if not supply: return {}
    signal = [p for p in pins if p[0] != S['supply']]
    sides = [sorted(y for _, x, y in signal if x < x1), sorted(y for _, x, y in signal if x > x2)]
    pitch_bad = sum(1 for col in sides for k, y in enumerate(col) if y != y1 + S['pitch'] * (k + 1))
    edge_bad = sum(1 for _, x, y in signal if y < y1 + S['edge'] or y > y2 - S['edge'])
    n = max(len(c) for c in sides)
    corner_bad = sum(1 for _, x, y in supply if y != y2 or not 0 <= x1 - x <= S['stub'])
    names = [t[0] for t in texts]
    missing = sum(1 for want in ('@name', '@symname') if want not in names)
    pin_names = {p[0] for p in pins}
    want = {t: S['sizes']['symname'] if t[0] == '@symname' else S['sizes']['supply'] if t[0] == S['supply'] else S['sizes']['pin']
            for t in texts if t[0] in pin_names or t[0] == '@symname'}
    size_bad = sum(1 for t, size in want.items() if abs(t[3] - size) > 1e-6)
    return {'symbol-has-name-symname': (missing, 2), 'pin-pitch': (pitch_bad, len(signal)), 'pins-off-edges': (edge_bad, len(signal)),
            'box-height': (int(y2 - y1 != S['pitch'] * (n + 1)), 1), 'supply-pin-corner': (corner_bad, len(supply)),
            'text-size-hierarchy': (size_bad, len(want))}


# ---- rating ----
def scores(path, text):
    """The score of every rule that applies to the file: rule id -> (score 0..1, violations, items); rules with no items are left out."""
    kind = kind_of(path)
    if kind == 'sym':
        raw = sym_counts(text)
    else:
        found = xi.derive(text)
        raw = {**sch_counts(found), **layout_counts(found)}
    out = {}
    for rid, rule in CFG['rules'].items():
        if kind not in rule['applies_to'] or rid not in raw: continue
        got = raw[rid]
        if got[0] == 'ratio':
            out[rid] = (aspect_score(got[1], got[2]), round(got[1], 2), 'ratio')
        elif got[1]:
            out[rid] = (max(0.0, 1 - got[0] / got[1]), got[0], got[1])
    return out


def rating(rule_scores):
    """The file rating, 0..10: the weighted mean of its rules' scores (weights in xsch_rate.yaml), times 10, less a fixed penalty for
    each fault (designer 2026-12-19: a fault weighs much more than its fraction of items; MTCH4's two unconnected inputs cost 0.9 without it)."""
    rules = CFG['rules']
    weights = [CFG['weights'][rules[rid]['class']] for rid in rule_scores]
    total = sum(w * s[0] for w, s in zip(weights, rule_scores.values()))
    faults = sum(s[1] for rid, s in rule_scores.items() if rules[rid]['class'] == 'fault')
    mean = 10 * total / sum(weights) if weights else None
    return None if mean is None else max(0.0, mean - CFG['fault_penalty'] * faults)


# ---- improvements ----
def move_title(path, text):
    """The text with the title where item 10ii puts it from the port column (the first, top, port at (title x + 20, title y + 120)), and
    then the whole drawing shifted so the title is at title_at, (190, 70) as in the reference CMPLX_REG2: near the top left with every
    coordinate positive (designer 2026-12-20; the first version left CNTR8G's title at (100, -60)). None if there is no title or port,
    nothing would change, a wire end or pin would lie in the band the title's texts take (title_clear below its line), or the file has a
    record other than wires and instances (texts, lines, boxes, polygons, arcs: not shifted here). Only places change: the netlist cannot."""
    found = xi.derive(text)
    items = found['items']
    titles = [i for i in found['insts'] if i['kind'] == 'title']
    ports = [items[i['at']] for i in found['insts'] if i['kind'] == 'port']
    if len(titles) != 1 or not ports: return None
    column = collections.Counter(float(r['x']) for r in ports).most_common(1)[0][0]
    top = min(float(r['y']) for r in ports if float(r['x']) == column)
    n = titles[0]['at']
    dx = column - CFG['improve']['title_dx'] - float(items[n]['x'])
    dy = top - CFG['improve']['title_dy'] - float(items[n]['y'])
    tx, ty = float(items[n]['x']) + dx, float(items[n]['y']) + dy
    band = [(x, y) for x, y in points(found) if ty - CFG['title']['tolerance'] <= y < ty + CFG['improve']['title_clear']
            and tx + CFG['title']['left'] <= x <= tx + CFG['title']['right']]
    if band: return None
    if any(i['rec'] in ('T', 'L', 'B', 'P', 'A') for i in items): return None
    ax, ay = CFG['improve']['title_at']
    ex, ey = ax - tx, ay - ty
    if (dx, dy, ex, ey) == (0, 0, 0, 0): return None
    raws = [i['raw'] for i in items]
    for k, item in enumerate(items):
        if item['rec'] in ('N', 'C'): raws[k] = xi.shifted(raws[k], item['rec'], ex, ey, item)
    raws[n] = xi.shifted(items[n]['raw'], 'C', ax - float(items[n]['x']), ay - float(items[n]['y']), items[n])
    return ''.join(raws)


def fix_stubs(path, text):
    """The text with the stubs moved off their pins put back (lib/xsch_items.py --fix, docs/xsch_items.md 4.5, with its safeguards).
    None if there is none. It changes connectivity on purpose: the pins are joined again."""
    found = xi.derive(text)
    moves, unsure = xi.stub_moves(found, xi.dangling(found), xi.floating(found))
    moves, whole = xi.whole_moves(found, moves)
    if not moves and not whole: return None
    return xi.apply_moves(found, moves, whole)


IMPROVE = {'move-title': move_title, 'fix-stubs': fix_stubs}
MIN_GAIN = [CFG['improve']['min_gain']]    # --min-gain changes it for one run


def improvements(path, text):
    """Each improvement of xsch_rate.yaml tried in turn, each on the text the earlier ones left; kept if it raises the rating. Returns the
    rating before, the steps kept (name, rating after it), and the final text."""
    before = rating(scores(path, text)) if kind_of(path) != 'sym' else None
    if before is None: return None, [], text
    steps = []
    now, mark = text, before
    for name in CFG['improve']['order']:
        new = IMPROVE[name](path, now)
        if new is None or xp.verdict(new)[0] in ('foreign', 'unsupported', 'error'): continue
        after = rating(scores(path, new))
        if after is None or after <= mark: continue
        steps.append((name, after))
        now, mark = new, after
    return before, steps, now


def significant(before, after):
    """Worth making: the rating rises by more than the share of xsch_rate.yaml (designer's rule 2 of 2026-11-27: a change only if it
    improves things by more than 10 %). From a rating of 0 any rise counts."""
    return after > before * (1 + MIN_GAIN[0]) if before > 0 else after > 0


def netlist(path, text, folder):
    """xschem's SPICE netlist of the text, comment lines left out (the text is first written as folder/NAME.sch, NAME = the cell's;
    absolute paths, since xschem runs from lib_root). None if xschem wrote none: then nothing is changed."""
    folder = folder.resolve()
    folder.mkdir(parents=True, exist_ok=True)
    sch = folder / path.name
    sch.write_text(text, errors='surrogateescape')
    subprocess.run(['xschem', '-q', '-x', '-n', '-s', '-o', str(folder), str(sch)], cwd=CFG['lib_root'], capture_output=True, timeout=120)
    out = folder / (path.stem + '.spice')
    return [l for l in out.read_text(errors='replace').splitlines() if not l.startswith('**')] if out.exists() else None


def improve_file(path, apply):
    """List the improvements of one schematic that raise its rating significantly; with apply, make them: the netlist must stay the same
    (move-title) or every moved stub's pin must be joined again (fix-stubs); the old file is kept; the file is rated again."""
    T = CFG['texts']
    text = path.read_text(errors='surrogateescape')
    before, steps, new = improvements(path, text)
    if not steps or not significant(before, steps[-1][1]):
        print(setTmplt(T['improve_none'], dict(file=path, rating='-' if before is None else f'{before:.1f}')))
        return 0
    print(setTmplt(T['improve_head'], dict(file=path, before=f'{before:.1f}', after=f'{steps[-1][1]:.1f}')))
    for name, after in steps: print(setTmplt(T['improve_step'], dict(name=name, after=f'{after:.1f}', what=CFG['improve']['what'][name])))
    if not apply: return 1
    stamp = time.strftime('%Y%m%d-%H%M%S')
    work = Path(CFG['improve']['folder']) / f'{path.stem}.{stamp}'
    names = [name for name, _ in steps]
    old_net = netlist(path, text, work / 'before')
    new_net = netlist(path, new, work / 'after')
    if old_net is None or new_net is None or ('fix-stubs' not in names and old_net != new_net):
        print(setTmplt(T['improve_netlist'], dict(file=path, work=work)))
        return 1
    if 'fix-stubs' in names:
        if len(xi.dangling(xi.derive(new))) >= len(xi.dangling(xi.derive(text))):
            print(setTmplt(T['improve_netlist'], dict(file=path, work=work)))
            return 1
    keep = work / 'old' / path.name
    keep.parent.mkdir(parents=True, exist_ok=True)
    keep.write_text(text, errors='surrogateescape')
    path.write_text(new, errors='surrogateescape')
    print(setTmplt(T['improve_done'], dict(file=path, keep=keep)))
    rate_file(path)
    return 0


def improve_tree(root):
    """Count the schematics under root with significant improvements, by improvement; nothing is written. Report: out/xsch_rate/improve.yaml."""
    T = CFG['texts']
    t0 = time.time()
    found = []
    skip = xs.refresh()
    for path in sorted(root.rglob('*.sch')):
        if xs.skipped(path, skip): continue
        text = path.read_text(errors='surrogateescape')
        if xp.verdict(text)[0] in ('foreign', 'unsupported', 'error'): continue
        before, steps, _ = improvements(path, text)
        if steps and significant(before, steps[-1][1]):
            found.append((round(steps[-1][1] - before, 2), round(before, 2), [n for n, _ in steps], str(path.relative_to(root))))
    by = collections.Counter(n for *_, names, _ in found for n in names)
    print(setTmplt(T['improve_tree'], dict(files=len(found), root=root, secs=f'{time.time() - t0:.1f}', by=dict(by))))
    report = Path(CFG['improve']['report'])
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(yaml.safe_dump(dict(root=str(root), files=len(found), by_improvement=dict(by),
                                          largest=[f'+{g:4.1f} from {b:4.1f}  {"+".join(n)}  {name}' for g, b, n, name in sorted(found, reverse=True)]),
                                     sort_keys=False))
    print(setTmplt(T['tree_end'], dict(report=report)))
    return found


def rate_file(path):
    """Print every rule's score for one file and its rating; return the rating."""
    T = CFG['texts']
    text = path.read_text(errors='surrogateescape')
    if xp.verdict(text)[0] in ('foreign', 'unsupported', 'error'):
        print(setTmplt(T['unread'], dict(file=path)))
        return None
    got = scores(path, text)
    mark = rating(got)
    print(setTmplt(T['file_head'], dict(file=path, kind=kind_of(path), rating='-' if mark is None else f'{mark:.1f}', rules=len(got))))
    for rid, (score, bad, items) in got.items():
        what = setTmplt(T['ratio'], dict(ratio=bad)) if items == 'ratio' else setTmplt(T['count'], dict(bad=bad, items=items))
        print(setTmplt(T['file_rule'], dict(rule=rid, score=f'{score:.2f}', what=what, text=CFG['rules'][rid]['text'])))
    return mark


def rate_tree(root):
    """Rate every .sch and .sym under root; print each rule's mean score and the worst files; write the report."""
    T = CFG['texts']
    t0 = time.time()
    every = sorted(p for p in list(root.rglob('*.sch')) + list(root.rglob('*.sym')) if p.is_file())
    skip = xs.refresh()
    files = [p for p in every if not xs.skipped(p, skip)]
    held = {xs.key_of(p) for p in every if xs.skipped(p, skip)}
    print(setTmplt(xs.CFG['texts']['skipped'], dict(n=len(held))))
    per_rule = collections.defaultdict(list)
    marks = []
    for path in files:
        text = path.read_text(errors='surrogateescape')
        if xp.verdict(text)[0] in ('foreign', 'unsupported', 'error'): continue
        got = scores(path, text)
        for rid, (score, _, _) in got.items(): per_rule[rid].append((score, str(path.relative_to(root))))
        mark = rating(got)
        if mark is not None: marks.append((mark, kind_of(path), str(path.relative_to(root))))
    print(setTmplt(T['tree_head'], dict(files=len(marks), root=root, secs=f'{time.time() - t0:.1f}')))
    rules = {}
    for rid in CFG['rules']:
        got = per_rule.get(rid, [])
        if not got: continue
        mean = sum(s for s, _ in got) / len(got)
        full = sum(1 for s, _ in got if s == 1.0)
        print(setTmplt(T['tree_rule'], dict(rule=rid, mean=f'{mean:.3f}', full=full, files=len(got))))
        rules[rid] = dict(mean=round(mean, 4), files=len(got), conforming=full,
                          worst=[f'{s:.2f}  {name}' for s, name in sorted(got)[:CFG['report_files']]])
    by_kind = {k: sorted(m for m in marks if m[1] == k) for k in ('cell', 'bench', 'sym')}
    out = dict(root=str(root), rated=len(marks), seconds=round(time.time() - t0, 1), rules=rules,
               mean_rating={k: round(sum(m[0] for m in v) / len(v), 2) for k, v in by_kind.items() if v},
               lowest={k: [f'{m[0]:4.1f}  {m[2]}' for m in v[:CFG['report_files']]] for k, v in by_kind.items() if v})
    for k, v in out['mean_rating'].items(): print(setTmplt(T['tree_kind'], dict(kind=CFG['kind_names'][k], mean=v, files=len(by_kind[k]))))
    report = Path(CFG['report'])
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(yaml.safe_dump(out, sort_keys=False))
    print(setTmplt(T['tree_end'], dict(report=report)))
    return out


def worklist():
    """The work list (designer 2026-12-19): for each library of worklist: in xsch_rate.yaml, (a) every schematic with a fault, most faults
    first, (b) the files without a fault rated below the thresholds, or with an automatic change (--improve) that raises them, or failing a
    rule of worklist: always (title at the top left, every coordinate positive), lowest first.
    A lowercase file with an uppercase twin (km_tb_lib tst_lgc_gts.sch beside TST_LGC_GTS.sch: old copies) is only counted.
    Written as Markdown to worklist: file, from the templates of the YAML; meant to be looked at every so often."""
    W = CFG['worklist']
    T = W['texts']
    t0 = time.time()
    parts = []
    totals = collections.Counter()
    skip = xs.refresh()
    for lib in W['libraries']:
        root = Path(CFG['lib_root']) / lib
        faults, low, twins, held = [], [], 0, set()
        for path in sorted(list(root.rglob('*.sch')) + list(root.rglob('*.sym'))):
            if path.stem.islower() and path.with_name(path.stem.upper() + path.suffix).exists():
                twins += 1
                continue
            if xs.skipped(path, skip):
                held.add(xs.key_of(path))
                continue
            text = path.read_text(errors='surrogateescape')
            if xp.verdict(text)[0] in ('foreign', 'unsupported', 'error'): continue
            got = scores(path, text)
            mark = rating(got)
            if mark is None: continue
            kind = kind_of(path)
            name = str(path.relative_to(root))
            by_rule = {rid: s[1] for rid, s in got.items() if CFG['rules'][rid]['class'] == 'fault' and s[1]}
            weak = ', '.join(f'{rid} {int(s[0] * 100) / 100:.2f}' for rid, s in got.items() if s[0] < 1 and rid not in by_rule)
            if by_rule:
                faults.append((sum(by_rule.values()), mark, name, kind, ', '.join(f'{rid} {n}' for rid, n in by_rule.items()), weak))
            elif mark < 10:
                auto = auto_change(path, text, got)
                placed = all(got.get(rid, (1,))[0] == 1 for rid in W['always'])
                if mark < W['below'][kind] or auto or not placed: low.append((mark, name, kind, weak, auto))
        faults.sort(key=lambda f: (-f[0], f[1], f[2]))
        low.sort()
        totals['faults'] += len(faults)
        totals['low'] += len(low)
        rows_a = [setTmplt(T['fault_row'], dict(n=n, rating=f'{m:.1f}', file=f, kind=k, rules=r, other=o or '-')) for n, m, f, k, r, o in faults]
        rows_b = [setTmplt(T['low_row'], dict(rating=f'{m:.1f}', file=f, kind=k, rules=w or '-', auto=a or '-')) for m, f, k, w, a in low]
        not_checked = ', '.join(setTmplt(T['held_name'], dict(name=k.split('/')[1])) for k in sorted(held)) or T['nobody']
        parts.append(setTmplt(T['library'], dict(lib=lib, n_faults=len(faults), n_low=len(low), twins=twins, held=len(held), not_checked=not_checked,
                                                 below_cell=W['below']['cell'],
                                                 below_sym=W['below']['sym'],
                                                 faults='\n'.join(rows_a) or T['none'], low='\n'.join(rows_b) or T['none'])))
    out = setTmplt(T['head'], dict(date=time.strftime('%Y-%m-%d'), secs=f'{time.time() - t0:.0f}', libs=', '.join(W['libraries']),
                                   n_faults=totals['faults'], n_low=totals['low'])) + ''.join(parts)
    Path(W['file']).write_text(out)
    print(setTmplt(CFG['texts']['worklist_done'], dict(file=W['file'], n_faults=totals['faults'], n_low=totals['low'], secs=f'{time.time() - t0:.0f}')))
    return totals


def auto_change(path, text, got):
    """The automatic changes (--improve) that raise a file's rating, as text ('move-title -> 9.9'), or ''. Tried only where one can help:
    the title not at the top left, a negative coordinate, or loose wire ends."""
    if not any(got.get(rid, (1,))[0] < 1 for rid in ('title-top-left', 'positive-coordinates', 'no-detached-stubs')): return ''
    before, steps, _ = improvements(path, text)
    return ', '.join(f'{name} -> {after:.1f}' for name, after in steps)


def run(path):
    """The example chain for one file: its rules' scores and its rating."""
    text = path.read_text(errors='surrogateescape')
    got = scores(path, text)
    mark = rating(got)
    return got, mark


# ---- the program ----
def main():
    """No path or a folder: rate every file. Files: every rule's score. --example / --debug: the example, step by step."""
    ap = argparse.ArgumentParser(description='Rating of xschem schematics and symbols: docs/xsch_rate.md')
    ap.add_argument('paths', nargs='*', help='.sch or .sym files: every rule score and the rating; a folder: rate everything in it '
                                             '(default: the library of xsch_rate.yaml); a relative file not found is looked for under lib_root')
    ap.add_argument('--improve', action='store_true', help='list the simple changes that raise the rating significantly (a folder: count them)')
    ap.add_argument('--apply', action='store_true', help='with --improve and files: make those changes (netlist checked, old file kept)')
    ap.add_argument('--min-gain', type=float, help='with --improve: the share the rating must rise by, for this run (default: the YAML\'s 0.10)')
    ap.add_argument('--worklist', action='store_true', help='write the work list: schematics with faults, and those rated low (docs/schematic_worklist.md)')
    ap.add_argument('--example', action='store_true', help="print every step for the YAML's example file")
    ap.add_argument('--debug', action='store_true', help='then step through it in the debugger')
    ap.add_argument('--stops', default=','.join(CFG['example']['stops']), help='functions to stop in, separated by commas')
    a = ap.parse_args()
    if a.worklist: return worklist()
    if a.example or a.debug:
        path = Path(CFG['example']['file'])
        stops = [s for s in a.stops.split(',') if s]
        got, mark = run(path)
        end = dict(rules=len(got), rating=f'{mark:.1f}')
        sbs.show_example(__file__, run, path, CFG, dict(file=path), end)
        if a.debug: sbs.debug(__file__, run, path, stops, CFG['texts']['debug_head'])
        return
    paths = [Path(p) for p in a.paths] or [Path(CFG['library'])]
    paths = [p if p.exists() or p.is_absolute() else Path(CFG['lib_root']) / p for p in paths]
    if a.min_gain is not None: MIN_GAIN[0] = a.min_gain
    if a.improve:
        for p in paths:
            if p.is_dir(): improve_tree(p)
            elif not p.exists(): print(setTmplt(CFG['texts']['nofile'], dict(file=p)))
            elif xs.skipped(p, xs.load()): print(setTmplt(CFG['texts']['improve_held'], dict(file=p, key=xs.key_of(p))))
            else:
                improve_file(p, a.apply)
                if a.apply: xs.requested(p)
        return
    for p in paths:
        if p.is_dir(): rate_tree(p)
        elif not p.exists(): print(setTmplt(CFG['texts']['nofile'], dict(file=p)))
        else:
            xs.requested(p)
            rate_file(p)


if __name__ == '__main__':
    main()
