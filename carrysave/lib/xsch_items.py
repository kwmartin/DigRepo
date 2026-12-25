"""The derived items of an xschem schematic, from the records lib/xsch_parser.py reads: each instance's kind (port, label, title
or instance, from its symbol's type), its symbol's pins moved to their places in the schematic, and the wires.
Settings and texts: xsch_items.yaml. Explained: docs/xsch_items.md. The vocabulary it builds: docs/schem_transforms.md section 4.
Run from the project root: no path = check km_lib; a folder = check it; a .sch file = every step of deriving its items."""

import argparse, collections, re, sys, time
from functools import cache
from pathlib import Path
from string import Template

import yaml

lib_dir = Path.cwd() / 'lib'
sys.path.insert(0, str(lib_dir))
from copy_folders import load_cfg
import step_by_step as sbs
import xsch_parser as xp
import xsch_skip as xs

CFG = load_cfg(Path(__file__).with_suffix('.yaml'))
setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)


def find_symbol(name):
    """The file of a symbol name such as devices/ipin.sym: the first folder of the search path that has it; None if none has."""
    for folder in CFG['search_path']:
        path = Path(folder) / name
        if path.is_file(): return path
    return None


@cache
def load_symbol(path):
    """A symbol file's kind (from type= in its K block) and its pins: [(name, x, y)], each the centre of a pin box."""
    text = Path(path).read_text(errors='surrogateescape')
    if xp.verdict(text)[0] in ('foreign', 'unsupported', 'error'): return 'unreadable', ()
    items = xp.parse(text)
    k_blocks = [xp.attrs(i['prop']) for i in items if i['rec'] == 'K']
    sym_type = k_blocks[0].get('type', '') if k_blocks else ''
    kind = CFG['kinds'].get(sym_type, 'instance')
    boxes = [i for i in items if i['rec'] == 'B' and i['layer'] == str(CFG['pin_layer'])]
    pins = []
    for box in boxes:
        name = xp.attrs(box['prop']).get('name', '')
        x = (float(box['x1']) + float(box['x2'])) / 2
        y = (float(box['y1']) + float(box['y2'])) / 2
        pins.append((name, x, y))
    names = [p[0] for p in pins]
    first = pins[0] if pins else None
    return kind, tuple(pins)


def place(x, y, inst):
    """A point (x, y) of a symbol, moved to the schematic by the instance's flip, rotation (quarter turns) and position."""
    rot = int(inst['rot'])
    flip = int(inst['flip'])
    sx = -x if flip else x
    rx, ry = [(sx, y), (-y, sx), (-sx, -y), (y, -sx)][rot]
    return rx + float(inst['x']), ry + float(inst['y'])


def derive(text):
    """The derived items of a schematic's text: instances (kind, name, symbol, pins in the schematic) and wires; symbols not found."""
    items = xp.parse(text)
    insts, missing = [], []
    for at, rec in [(n, i) for n, i in enumerate(items) if i['rec'] == 'C']:
        path = find_symbol(rec['symbol'])
        if path is None: missing.append(rec['symbol'])
        kind, pins = load_symbol(path) if path else ('instance', ())
        if kind == 'unreadable': missing.append(f"{rec['symbol']} (cannot be read)")
        props = xp.attrs(rec['prop'])
        moved = [(name, *place(x, y, rec)) for name, x, y in pins]
        insts.append(dict(kind=kind, name=props.get('name', ''), lab=props.get('lab', ''), symbol=rec['symbol'], pins=moved, at=at))
    wires = [tuple(float(w[k]) for k in ('x1', 'y1', 'x2', 'y2')) for w in items if w['rec'] == 'N']
    wire_recs = [(w['line'], w['raw'].strip()) for w in items if w['rec'] == 'N']
    wire_at = [n for n, w in enumerate(items) if w['rec'] == 'N']
    counts = {kind: sum(1 for i in insts if i['kind'] == kind) for kind in ('port', 'label', 'title', 'instance')}
    return dict(insts=insts, wires=wires, wire_recs=wire_recs, wire_at=wire_at, missing=missing, items=items)


def on_wire(px, py, wire):
    """1 if the point lies on the wire (its ends included); wires are straight segments, usually horizontal or vertical."""
    x1, y1, x2, y2 = wire
    cross = (x2 - x1) * (py - y1) - (y2 - y1) * (px - x1)
    inside = min(x1, x2) <= px <= max(x1, x2) and min(y1, y2) <= py <= max(y1, y2)
    return int(abs(cross) < 1e-6 and inside)


def dangling(found):
    """The wire ends that touch no pin and no other wire. In a schematic drawn on the grid there should be none (or a few detached stubs)."""
    wires = found['wires']
    pins = {(round(x, 3), round(y, 3)) for inst in found['insts'] for _, x, y in inst['pins']}
    ends = [(w[0], w[1], k) for k, w in enumerate(wires)] + [(w[2], w[3], k) for k, w in enumerate(wires)]
    n_ends = len(ends)
    loose = []
    for x, y, k in ends:
        at_pin = (round(x, 3), round(y, 3)) in pins
        at_wire = any(on_wire(x, y, w) for j, w in enumerate(wires) if j != k)
        if not (at_pin or at_wire): loose.append((x, y, k))
    return loose


def floating(found):
    """The pins that touch no wire and no other pin: (kind, instance, pin, x, y, lab). A label or port must never float; an instance
    pin may be left open on purpose (an unused output, xschem_drawing.md item 10v), so it is reported but not counted as a fault."""
    wires = found['wires']
    places = collections.Counter((round(x, 3), round(y, 3)) for inst in found['insts'] for _, x, y in inst['pins'])
    alone = []
    for inst in found['insts']:
        for name, x, y in inst['pins']:
            shared = places[(round(x, 3), round(y, 3))] > 1
            on_any = any(on_wire(x, y, w) for w in wires)
            if not (shared or on_any): alone.append((inst['kind'], inst['name'], name, x, y, inst['lab']))
    faults = sum(1 for a in alone if a[0] in ('label', 'port'))
    return alone


def bits(lab):
    """The single nets a label's name stands for, as xschem expands them: 'A[2:0],2*CLK' -> {'A[2]', 'A[1]', 'A[0]', 'CLK'}; every range
    in a name is expanded, the first one outermost: 'D[1:0][7]' -> {'D[1][7]', 'D[0][7]'}, 'RG[1:0]_0' -> {'RG[1]_0', 'RG[0]_0'}."""
    out = set()
    for part in lab.split(','):
        part = re.sub(r'^\d+\*', '', part.strip())
        pieces = re.split(r'(\[\d+:\d+(?::\d+)?\])', part)
        names = ['']
        for piece in pieces:
            m = re.fullmatch(r'\[(\d+):(\d+)(?::(\d+))?\]', piece)
            if not m:
                names = [n + piece for n in names]
                continue
            hi, lo, step = int(m[1]), int(m[2]), int(m[3] or 1)
            way = -1 if hi >= lo else 1
            names = [n + f'[{b}]' for n in names for b in range(hi, lo + way, way * step)]
        out |= {n for n in names if n}
    return out


def ranges(nets):
    """Single nets written short again: {'A[3]', 'A[2]', 'A[0]', 'CLK'} -> 'A[3:2],A[0],CLK' (for a report line)."""
    buses = collections.defaultdict(list)
    for net in nets:
        m = re.fullmatch(r'(.*)\[(\d+)\]', net)
        buses[m[1] if m else net].append(int(m[2]) if m else None)
    out = []
    for name in sorted(buses):
        idx = sorted((i for i in buses[name] if i is not None), reverse=True)
        if None in buses[name]: out.append(name)
        runs = []
        for i in idx:
            if runs and runs[-1][1] == i + 1: runs[-1][1] = i
            else: runs.append([i, i])
        out += [name + (f'[{hi}]' if hi == lo else f'[{hi}:{lo}]') for hi, lo in runs]
    return ','.join(out)


def sort_floating(found, alone):
    """Sort the pins that touch nothing into (faults, joined, open). A floating label or port every one of whose nets is also named
    by a label or port that does touch something is joined to it by name (xschem joins equal names): not a fault. A fault carries
    the nets named nowhere else."""
    floats = {a[1] for a in alone if a[0] in ('label', 'port')}
    named = set().union(*[bits(i['lab']) for i in found['insts'] if i['kind'] in ('label', 'port') and i['name'] not in floats])
    faults, joined, open_pins = [], [], []
    for a in alone:
        if a[0] not in ('label', 'port'): open_pins.append(a)
        elif bits(a[5]) <= named: joined.append(a)
        else: faults.append(a + (ranges(bits(a[5]) - named),))
    return faults, joined, open_pins


def groups(found):
    """The wires joined into groups: two wires are in one group if an end of one lies on the other. A list of sets of wire numbers."""
    wires = found['wires']
    group = list(range(len(wires)))
    def top(k):
        while group[k] != k: k = group[k]
        return k
    for k, w in enumerate(wires):
        for j, v in enumerate(wires):
            if j != k and (on_wire(w[0], w[1], v) or on_wire(w[2], w[3], v)): group[top(k)] = top(j)
    sets = collections.defaultdict(set)
    for k in range(len(wires)): sets[top(k)].add(k)
    return list(sets.values())


def touches(wires, x, y):
    """1 if the point lies on any of the wires."""
    return int(any(on_wire(x, y, w) for w in wires))


def detached(found, loose):
    """The detached stubs: groups of wires that touch no instance pin, have a loose end and are short (stub max_length in the YAML).
    Each is (wire numbers, loose ends, numbers of the labels and ports on it)."""
    wires = found['wires']
    insts = found['insts']
    inst_pins = [(x, y) for inst in insts if inst['kind'] == 'instance' for _, x, y in inst['pins']]
    loose_at = collections.defaultdict(list)
    for x, y, k in loose: loose_at[k].append((x, y))
    stubs = []
    for g in groups(found):
        mine = [wires[k] for k in g]
        length = sum(abs(w[2] - w[0]) + abs(w[3] - w[1]) for w in mine)
        attached = any(touches(mine, x, y) for x, y in inst_pins)
        ends = [e for k in sorted(g) for e in loose_at[k]]
        if attached or not ends or length > CFG['stub']['max_length']: continue
        names = [n for n, inst in enumerate(insts) if inst['kind'] in ('label', 'port')
                 for _, x, y in inst['pins'] if touches(mine, x, y)]
        stubs.append((g, ends, names))
    return stubs


def stub_moves(found, loose, alone):
    """Stubs moved off their pins by accident (designer 2026-12-19): a detached stub that, shifted, puts a loose end exactly on an open
    instance pin and touches nothing else that is connected (clear). For each instance the shift with the highest score summed over
    its open pins is taken (score: 1 for a fit, plus 1 for each floating label the moved stub joins); a move is kept only if it is the
    one choice for its pin and for its stub. A stub's labels must have the pin's net count (width), and an instance that already has a
    label of the wrong net count on a pin (its symbol has probably changed) gets no moves.
    Returns (moves, unsure): a move is (instance, pin, dx, dy, wire numbers, label numbers)."""
    floats = {a[1] for a in alone if a[0] in ('label', 'port')}
    changed = {bad[0] for bad in width_faults(found)}
    open_pins = [a[1:5] for a in alone if a[0] not in ('label', 'port')]
    stubs = detached(found, loose)
    cands = collections.defaultdict(list)
    for inst, pin, px, py in open_pins:
        if inst in changed: continue
        fit = (width(pin), width(pin) * copies(inst))
        for s, (g, ends, names) in enumerate(stubs):
            if any(width(found['insts'][n]['lab']) not in fit for n in names): continue
            for ex, ey in ends:
                dx, dy = px - ex, py - ey
                if abs(dx) + abs(dy) > CFG['stub']['max_move']: continue
                score = clear(found, g, names, dx, dy, (px, py), floats)
                if score: cands[inst].append((pin, s, dx, dy, score))
    moves, unsure = [], set()
    for inst, fits in cands.items():
        shifts = collections.Counter()
        for _, _, dx, dy, score in fits: shifts[(dx, dy)] += score
        ranked = shifts.most_common()
        if len(ranked) > 1 and ranked[0][1] == ranked[1][1]:
            unsure |= {(inst, pin) for pin, *_ in fits}
            continue
        dx, dy = ranked[0][0]
        chosen = [(pin, s) for pin, s, x, y, _ in fits if (x, y) == (dx, dy)]
        per_pin = collections.Counter(pin for pin, _ in chosen)
        per_stub = collections.Counter(s for _, s in chosen)
        for pin, s in chosen:
            if per_pin[pin] > 1 or per_stub[s] > 1: unsure.add((inst, pin))
            else: moves.append((inst, pin, dx, dy, s))
    used = collections.Counter(m[4] for m in moves)
    kept = [(inst, pin, dx, dy, sorted(stubs[s][0]), stubs[s][2]) for inst, pin, dx, dy, s in moves if used[s] == 1]
    unsure |= {(inst, pin) for inst, pin, dx, dy, s in moves if used[s] > 1}
    unsure |= {(inst, pin) for inst, pin, *_ in open_pins if inst in changed}
    return kept, sorted(unsure)


def whole_moves(found, moves):
    """Moves that are really one instance moved off its stubs: every pin of the instance open and every stub shifted the same way.
    Then the instance is moved back (by minus the shift) and its stubs stay. Returns (stub moves left, instance moves)."""
    by_inst = collections.defaultdict(list)
    for m in moves: by_inst[m[0]].append(m)
    left, whole = [], []
    for name, ms in by_inst.items():
        inst = next(i for i in found['insts'] if i['name'] == name and i['kind'] == 'instance')
        shifts = {(m[2], m[3]) for m in ms}
        if len(ms) == len(inst['pins']) > 1 and len(shifts) == 1: whole.append((name, 0.0 - ms[0][2], 0.0 - ms[0][3], inst['at']))
        else: left += ms
    return left, whole


def clear(found, g, names, dx, dy, pin, floats):
    """0 unless the stub g with its labels, shifted by (dx, dy), touches no instance pin but the one it is meant for, no other wire,
    and no label or port other than its own and the floating ones; else 1 + the number of floating labels it then joins."""
    moved = [(w[0] + dx, w[1] + dy, w[2] + dx, w[3] + dy) for k, w in enumerate(found['wires']) if k in g]
    others = [w for k, w in enumerate(found['wires']) if k not in g]
    joins = 0
    for n, inst in enumerate(found['insts']):
        for _, x, y in inst['pins']:
            if not touches(moved, x, y): continue
            mine = n in names
            if inst['kind'] == 'instance' and (x, y) != pin: return 0
            if inst['kind'] in ('label', 'port') and not mine and inst['name'] not in floats: return 0
            if inst['kind'] in ('label', 'port') and not mine: joins += 1
    for w in moved:
        if touches(others, w[0], w[1]) or touches(others, w[2], w[3]): return 0
    for w in others:
        if touches(moved, w[0], w[1]) or touches(moved, w[2], w[3]): return 0
    return 1 + joins


def shifted(raw, rec, dx, dy, item):
    """One record's text with its place shifted: a wire's four numbers, or an instance's x and y; the rest of the text unchanged."""
    if rec == 'N':
        ends = [float(item[k]) + d for k, d in (('x1', dx), ('y1', dy), ('x2', dx), ('y2', dy))]
        new = ' '.join(f'{v:g}' for v in ends)
        return re.sub(r'^N\s+\S+\s+\S+\s+\S+\s+\S+', 'N ' + new, raw)
    new = f"{float(item['x']) + dx:g} {float(item['y']) + dy:g}"
    return re.sub(r'^(C\s+\{[^}]*\}\s+)\S+\s+\S+', lambda m: m[1] + new, raw)


def apply_moves(found, moves, whole):
    """The schematic's text with each move made: the stubs' wires and labels shifted, each instance moved back; nothing else changed."""
    items = found['items']
    raws = [i['raw'] for i in items]
    for name, dx, dy, n in whole:
        raws[n] = shifted(raws[n], 'C', dx, dy, items[n])
    for inst, pin, dx, dy, wires, names in moves:
        at = [found['wire_at'][k] for k in wires] + [found['insts'][k]['at'] for k in names]
        for n in at: raws[n] = shifted(raws[n], items[n]['rec'], dx, dy, items[n])
    return ''.join(raws)


def width(lab):
    """How many nets a name stands for, copies counted: 'A[2:0],2*CLK' -> 5; a range anywhere in a name counts, and two multiply:
    'IN_[7:0]_0' -> 8, 'D[15:0][7]' -> 16 (bits counts 'CLK' once; a pin joins nets in order, so copies count here)."""
    n = 0
    for part in lab.split(','):
        m = re.fullmatch(r'(\d+)\*(.*)', part.strip())
        times, rest = (int(m[1]), m[2]) if m else (1, part.strip())
        each = 1
        for hi, lo, step in re.findall(r'\[(\d+):(\d+)(?::(\d+))?\]', rest):
            each *= abs(int(hi) - int(lo)) // int(step or 1) + 1
        n += times * each
    return n


def copies(name):
    """How many copies an instance name stands for: 'BFR[0:3]' -> 4, 'MX[0:6]5' -> 7, 'X1' -> 1 (an array instance)."""
    return width(name)


def pin_nets(found):
    """For each instance pin, the labels and ports joined to it through wires (or put on it): (instance, pin, x, y, pin width, copies,
    [(label number, its net name)])."""
    insts = found['insts']
    wires = found['wires']
    groups_at = groups(found)
    out = []
    for inst in insts:
        if inst['kind'] != 'instance': continue
        for name, x, y in inst['pins']:
            mine = [wires[k] for g in groups_at for k in g if touches([wires[j] for j in g], x, y)]
            labs = [(n, i['lab']) for n, i in enumerate(insts) if i['kind'] in ('label', 'port')
                    for _, lx, ly in i['pins'] if (lx, ly) == (x, y) or touches(mine, lx, ly)]
            out.append((inst['name'], name, x, y, width(name), copies(inst['name']), labs))
    return out


def width_faults(found):
    """The labels whose net count fits neither the pin's width nor the pin's width times the instance's copies (designer 2026-12-19,
    RD_DCO5_AMS: labels one pin off). Each is (instance, pin, x, y, pin width, copies, label's net name, label's net count)."""
    bad = []
    for inst, pin, x, y, w, n, labs in pin_nets(found):
        for _, lab in labs:
            if width(lab) not in (w, w * n): bad.append((inst, pin, x, y, w, n, lab, width(lab)))
    return bad


def stale_labs(found):
    """Wires whose lab= (xschem's note of the net name, written when it saves) names none of the labels and ports on their group of
    wires: left over from an earlier label (designer 2026-12-19, RD_DCO5_AMS line 70). A warning, not a fault: xschem ignores the note
    when it netlists. Each is (file line, the wire's text, the names of the labels on its group)."""
    insts = found['insts']
    wires = found['wires']
    out = []
    for g in groups(found):
        mine = [wires[k] for k in g]
        names = {i['lab'] for i in insts if i['kind'] in ('label', 'port') for _, x, y in i['pins'] if touches(mine, x, y)}
        if not names: continue
        for k in sorted(g):
            item = found['items'][found['wire_at'][k]]
            lab = xp.attrs(item['prop']).get('lab')
            if lab and lab not in names: out.append((item['line'], item['raw'].strip(), ', '.join(sorted(names))))
    return out


def reaching(found):
    """The single nets that reach an instance pin: named by a label or port that sits on an instance pin, or on a group of wires that
    touches one (xschem then joins every label of that name)."""
    insts = found['insts']
    wires = found['wires']
    inst_pins = {(x, y) for i in insts if i['kind'] == 'instance' for _, x, y in i['pins']}
    live = [[wires[k] for k in g] for g in groups(found)]
    live = [g for g in live if any(touches(g, x, y) for x, y in inst_pins)]
    nets = set()
    for i in insts:
        if i['kind'] not in ('label', 'port'): continue
        x, y = i['pins'][0][1:]
        if (x, y) in inst_pins or any(touches(g, x, y) for g in live): nets |= bits(i['lab'])
    return nets


def dead_ports(found):
    """Ports whose nets reach no instance pin (designer 2026-12-19, RD_DCO5_AMS inputs DOSC, TDOSC): (port, net name, x, y, the nets
    that reach nothing, as ranges, 1 if that is all of them). A whole port reaching nothing is a fault; some of its bits only (bits of
    a bus left unused on purpose, such as dropped LSBs) a warning."""
    nets = reaching(found)
    out = []
    for i in found['insts']:
        if i['kind'] != 'port': continue
        lost = bits(i['lab']) - nets
        whole = int(lost == bits(i['lab']))
        if lost: out.append((i['name'], i['lab'], *i['pins'][0][1:], ranges(lost), whole))
    return out


def shorts(found):
    """Groups of connected wires that carry labels or ports of different nets: xschem joins them into one net under one of the names
    (an alias, KM_DVDR4: T_1 on QN[0]); a short if both names were meant as different signals. A warning. Each is (the names, the
    place of the first label). Two names are different if their single nets differ (bits)."""
    out = []
    insts = found['insts']
    wires = found['wires']
    for g in groups(found):
        mine = [wires[k] for k in g]
        on = [i for i in insts if i['kind'] in ('label', 'port') for _, x, y in i['pins'] if touches(mine, x, y)]
        kinds = {frozenset(bits(i['lab'])) for i in on}
        if len(kinds) > 1: out.append((', '.join(sorted({i['lab'] for i in on})), *on[0]['pins'][0][1:]))
    return out


def duplicates(found):
    """Names used twice: instances (a fault: two subcircuits of one name in the netlist), ports of one net name (a fault: the cell's
    pin listed twice), labels (a warning: xschem warns, the netlist is unaffected). Each is (kind, name, how many)."""
    out = []
    for kind, key in (('instance', 'name'), ('port', 'lab'), ('label', 'name')):
        seen = collections.Counter(i[key] for i in found['insts'] if i['kind'] == kind and i[key])
        out += [(kind, name, n) for name, n in sorted(seen.items()) if n > 1]
    return out


def zero_wires(found):
    """Wires of zero length (both ends at one point): meaningless; xschem drops them when it writes the file. (file line, text)."""
    return [found['wire_recs'][k] for k, w in enumerate(found['wires']) if (w[0], w[1]) == (w[2], w[3])]


def nearest(x, y, found):
    """The instance pin nearest to (x, y), other than one at (x, y) itself, as a text for a report: where the stub probably belongs."""
    pins = [(abs(px - x) + abs(py - y), inst['name'], name, px, py) for inst in found['insts'] if inst['kind'] == 'instance'
            for name, px, py in inst['pins'] if (px, py) != (x, y)]
    if not pins: return 'none'
    dist, inst, name, px, py = min(pins)
    return setTmplt(CFG['texts']['near'], dict(inst=inst, pin=name, x=f'{px:g}', y=f'{py:g}', dist=f'{dist:g}'))


def check_file(path, fix=False):
    """Design rule check of one schematic (a relative path not found is looked for under the library root, CFG lib_root):
    print every fault, one per line; return 1 if it has any (open instance pins and labels joined by name are listed,
    not counted). Faults: loose wire ends, floating labels and ports with a net named nowhere else, symbols not found, a file the
    parser cannot read. Stubs moved off their pins by accident (stub_moves) are listed as FIX?; with fix they are put back and the
    file is written (write_fix)."""
    T = CFG['texts']
    if not path.is_file(): path = Path(CFG['lib_root']) / path
    if not path.is_file():
        print(setTmplt(T['check_nofile'], dict(file=path)))
        return 1
    text = path.read_text(errors='surrogateescape')
    verdict, detail = xp.verdict(text)
    if verdict in ('foreign', 'unsupported', 'error'):
        print(setTmplt(T['check_unread'], dict(file=path, verdict=verdict, detail=detail)))
        return 1
    found = derive(text)
    loose = dangling(found)
    alone = floating(found)
    moves, unsure = stub_moves(found, loose, alone)
    moves, whole = whole_moves(found, moves)
    if fix and (moves or whole): return write_fix(path, text, found, moves, whole)
    faults, joined, open_pins = sort_floating(found, alone)
    widths = width_faults(found)
    stale = stale_labs(found)
    dead = dead_ports(found)
    short = shorts(found)
    dups = duplicates(found)
    zeros = zero_wires(found)
    lines = [setTmplt(T['check_missing'], dict(symbol=name)) for name in found['missing']]
    for x, y, k in loose:
        line, wire = found['wire_recs'][k]
        lines.append(setTmplt(T['check_loose'], dict(x=f'{x:g}', y=f'{y:g}', line=line, wire=wire, near=nearest(x, y, found))))
    for kind, inst, pin, x, y, lab, nowhere in faults:
        lines.append(setTmplt(T['check_floating'], dict(kind=kind, inst=inst, lab=lab, nowhere=nowhere, x=f'{x:g}', y=f'{y:g}',
                                                       near=nearest(x, y, found))))
    for kind, inst, pin, x, y, lab in joined:
        lines.append(setTmplt(T['check_joined'], dict(kind=kind, inst=inst, lab=lab, x=f'{x:g}', y=f'{y:g}')))
    for kind, inst, pin, x, y, lab in open_pins:
        lines.append(setTmplt(T['check_open'], dict(inst=inst, pin=pin, x=f'{x:g}', y=f'{y:g}')))
    for name, lab, x, y, lost, all_bits in dead:
        lines.append(setTmplt(T['check_dead' if all_bits else 'check_dead_bits'], dict(name=name, lab=lab, x=f'{x:g}', y=f'{y:g}', lost=lost)))
    for names, x, y in short:
        lines.append(setTmplt(T['check_short'], dict(names=names, x=f'{x:g}', y=f'{y:g}')))
    for kind, name, n in dups:
        lines.append(setTmplt(T['check_dup_label' if kind == 'label' else 'check_dup'], dict(kind=kind, name=name, n=n)))
    for line, wire in zeros:
        lines.append(setTmplt(T['check_zero'], dict(line=line, wire=wire)))
    for line, wire, names in stale:
        lines.append(setTmplt(T['check_stale'], dict(line=line, wire=wire, names=names)))
    for inst, pin, x, y, w, n, lab, lw in widths:
        lines.append(setTmplt(T['check_width'], dict(inst=inst, pin=pin, x=f'{x:g}', y=f'{y:g}', w=w, n=n, lab=lab, lw=lw)))
    n_dups = sum(1 for d in dups if d[0] != 'label')
    n_dead = sum(d[5] for d in dead)
    n_faults = len(found['missing']) + len(loose) + len(faults) + len(widths) + n_dead + n_dups
    print(setTmplt(T['check_head'], dict(file=path, faults=n_faults, joined=len(joined), open=len(open_pins))))
    for line in lines: print(line)
    for name, dx, dy, n in whole:
        line = found['items'][n]['line']
        print(setTmplt(T['check_fixable_inst'], dict(inst=name, dx=f'{dx:g}', dy=f'{dy:g}', line=line)))
    for inst, pin, dx, dy, wires, names in moves:
        lines = stub_lines(found, wires, names)
        print(setTmplt(T['check_fixable'], dict(inst=inst, pin=pin, dx=f'{dx:g}', dy=f'{dy:g}', lines=lines)))
    for inst, pin in unsure: print(setTmplt(T['check_unsure'], dict(inst=inst, pin=pin)))
    return int(n_faults > 0)


def stub_lines(found, wires, names):
    """The file lines of a stub's wires and labels, as a text for a report."""
    nums = [found['wire_recs'][k][0] for k in wires] + [found['items'][found['insts'][k]['at']]['line'] for k in names]
    return ', '.join(str(n) for n in sorted(nums))


def write_fix(path, text, found, moves, whole):
    """Make the moves; check that the new text reads and that each pin is now connected; keep a copy of the old file (stub fix_folder
    in the YAML); write the new one; list the moves; check the file again."""
    T = CFG['texts']
    new = apply_moves(found, moves, whole)
    still = {(a[1], a[2]) for a in floating(derive(new))}
    bad = [(inst, pin) for inst, pin, *_ in moves if (inst, pin) in still]
    bad += [(name, 'all') for name, *_ in whole if name in {inst for inst, _ in still}]
    if bad or xp.verdict(new)[0] in ('foreign', 'unsupported', 'error'):
        print(setTmplt(T['fix_failed'], dict(file=path, pins=bad)))
        return 1
    keep = Path(CFG['stub']['fix_folder']) / f"{path.stem}.{time.strftime('%Y%m%d-%H%M%S')}.sch"
    keep.parent.mkdir(parents=True, exist_ok=True)
    keep.write_text(text, errors='surrogateescape')
    path.write_text(new, errors='surrogateescape')
    for name, dx, dy, n in whole:
        line = found['items'][n]['line']
        print(setTmplt(T['fixed_inst'], dict(file=path.name, inst=name, dx=f'{dx:g}', dy=f'{dy:g}', line=line)))
    for inst, pin, dx, dy, wires, names in moves:
        lines = stub_lines(found, wires, names)
        print(setTmplt(T['fixed'], dict(file=path.name, inst=inst, pin=pin, dx=f'{dx:g}', dy=f'{dy:g}', lines=lines)))
    print(setTmplt(T['fix_kept'], dict(keep=keep)))
    return check_file(path)


def check_tree(root):
    """Derive the items of every .sch under root; print the totals; write the report: missing symbols, files with loose wire ends."""
    t0 = time.time()
    every = sorted(p for p in root.rglob('*.sch') if p.is_file())
    skip = xs.refresh()
    files = [p for p in every if not xs.skipped(p, skip)]
    held = {xs.key_of(p) for p in every if xs.skipped(p, skip)}
    print(setTmplt(xs.CFG['texts']['skipped'], dict(n=len(held))))
    insts = ends = open_pins = n_joined = n_stale = 0
    stale_files = []
    more = dict(dead=[], dead_bits=0, short=[], dup=[], dup_labels=0, zero=0)
    missing, loose_files, float_files, unread = {}, [], [], []
    for path in files:
        text = path.read_text(errors='surrogateescape')
        if xp.verdict(text)[0] in ('foreign', 'unsupported', 'error'):
            unread.append(str(path.relative_to(root)))
            continue
        found = derive(text)
        loose = dangling(found)
        alone = floating(found)
        faults, joined, opens = sort_floating(found, alone)
        open_pins += len(opens)
        n_joined += len(joined)
        stale = stale_labs(found)
        n_stale += len(stale)
        if stale: stale_files.append((len(stale), str(path.relative_to(root))))
        name = str(path.relative_to(root))
        dead = dead_ports(found)
        whole = sum(d[5] for d in dead)
        more['dead_bits'] += len(dead) - whole
        if whole: more['dead'].append((whole, name))
        short = shorts(found)
        if short: more['short'].append((len(short), name))
        dups = duplicates(found)
        n_dup = sum(1 for d in dups if d[0] != 'label')
        more['dup_labels'] += len(dups) - n_dup
        if n_dup: more['dup'].append((n_dup, name))
        more['zero'] += len(zero_wires(found))
        insts += len(found['insts'])
        ends += 2 * len(found['wires'])
        for name in found['missing']: missing[name] = missing.get(name, 0) + 1
        if loose: loose_files.append((len(loose), str(path.relative_to(root))))
        if faults: float_files.append((len(faults), str(path.relative_to(root))))
    n_loose = sum(n for n, _ in loose_files)
    n_float = sum(n for n, _ in float_files)
    secs = f'{time.time() - t0:.1f}'
    print(setTmplt(CFG['texts']['summary'], dict(files=len(files), root=root, secs=secs, insts=insts, missing=sum(missing.values()),
                                                 ends=ends, loose=n_loose, floating=n_float, joined=n_joined, open_pins=open_pins, stale=n_stale, stale_files=len(stale_files),
                                                 dead=sum(n for n, _ in more['dead']), dead_files=len(more['dead']), dead_bits=more['dead_bits'],
                                                 shorts=sum(n for n, _ in more['short']), dups=sum(n for n, _ in more['dup']),
                                                 dup_labels=more['dup_labels'], zero=more['zero'])))
    report = Path(CFG['report'])
    report.parent.mkdir(parents=True, exist_ok=True)
    worst = [f'{n:5d}  {name}' for n, name in sorted(loose_files, reverse=True)[:CFG['report_files']]]
    worst_float = [f'{n:5d}  {name}' for n, name in sorted(float_files, reverse=True)[:CFG['report_files']]]
    out = dict(root=str(root), schematics=len(files), not_read=unread, seconds=float(secs), instances=insts, missing_symbols=missing,
               wire_ends=ends, loose_ends=n_loose, files_with_loose_ends=len(loose_files), most_loose_ends=worst,
               floating_labels_ports=n_float, files_with_floating=len(float_files), most_floating=worst_float,
               joined_by_name=n_joined, open_instance_pins=open_pins, stale_wire_labs=n_stale,
               most_stale=[f'{n:5d}  {name}' for n, name in sorted(stale_files, reverse=True)[:CFG['report_files']]],
               dead_ports=sum(n for n, _ in more['dead']), most_dead_ports=[f'{n:5d}  {name}' for n, name in sorted(more['dead'], reverse=True)[:CFG['report_files']]],
               ports_with_dead_bits=more['dead_bits'], shorts=[f'{n:5d}  {name}' for n, name in sorted(more['short'], reverse=True)],
               duplicate_names=[f'{n:5d}  {name}' for n, name in sorted(more['dup'], reverse=True)], duplicate_labels=more['dup_labels'],
               zero_length_wires=more['zero'])
    report.write_text(yaml.safe_dump(out, sort_keys=False))
    print(setTmplt(CFG['texts']['summary_end'], dict(report=report)))
    return out


def run(text):
    """The example chain for one schematic's text: its derived items, its loose wire ends, its pins that touch nothing."""
    found = derive(text)
    loose = dangling(found)
    alone = floating(found)
    return found, loose, alone


# ---- the program ----
def main():
    """No path or a folder: check every schematic. A file (or --example, or --debug alone: the example): every step."""
    ap = argparse.ArgumentParser(description='The derived items of xschem schematics: docs/xsch_items.md')
    ap.add_argument('path', nargs='?', help='a .sch file: print every step of deriving its items; a folder: check every schematic in it '
                                            '(default: the library of xsch_items.yaml)')
    ap.add_argument('--check', nargs='+', metavar='SCH', help='design rule check of these schematics: every fault listed; exit status 1 if any')
    ap.add_argument('--fix', nargs='+', metavar='SCH', help='--check, and first put back stubs moved off their pins (each move listed)')
    ap.add_argument('--example', action='store_true', help="print every step for the YAML's example schematic")
    ap.add_argument('--debug', action='store_true', help='then step through it in the debugger (without a file: the example)')
    ap.add_argument('--stops', default=','.join(CFG['example']['stops']), help='functions to stop in, separated by commas')
    a = ap.parse_args()
    files = [(f, False) for f in a.check or []] + [(f, True) for f in a.fix or []]
    for f, _ in files: xs.requested(Path(f))
    if files: sys.exit(max(check_file(Path(f), fix) for f, fix in files))
    path = Path(a.path) if a.path else None
    if not (a.debug or a.example) and (path is None or path.is_dir()): return check_tree(path or Path(CFG['library']))
    path = path or Path(CFG['example']['file'])
    text = path.read_text(errors='surrogateescape')
    stops = [s for s in a.stops.split(',') if s]
    unknown = [s for s in stops if s not in sbs.def_lines(__file__)]
    if unknown: ap.error(f'no function {", ".join(unknown)}; there are: {", ".join(sbs.def_lines(__file__))}')
    load_symbol.cache_clear()
    found, loose, alone = run(text)
    kinds = [i['kind'] for i in found['insts']]
    faults, joined, opens = sort_floating(found, alone)
    end = dict(ports=kinds.count('port'), labels=kinds.count('label'), instances=kinds.count('instance'), loose=len(loose),
               ends=2 * len(found['wires']), floating=len(faults), joined=len(joined), open_pins=len(opens))
    load_symbol.cache_clear()
    sbs.show_example(__file__, run, text, CFG, dict(file=path), end)
    if a.debug:
        load_symbol.cache_clear()
        sbs.debug(__file__, run, text, stops, CFG['texts']['debug_head'])


if __name__ == '__main__':
    main()
