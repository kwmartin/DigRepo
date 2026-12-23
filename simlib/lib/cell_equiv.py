"""Are two cells the same circuit? (docs/Library_Characterization.md, "Cell and model").

Two cells that share a Verilog model can be the same circuit under other names
(TDR_5X2 and TLDR_5X2) or differ (D_FF_3X2's clock splitter has a cross-coupled
pair that DR_3X2's lacks). A cell that is the same circuit as a characterized
cell takes its numbers; one that differs needs its own testbench.

Each cell is netlisted with xschem and flattened to its transistors and
capacitors. The two device-net graphs are compared with net and instance names
ignored:
- a device is labelled by its kind and sizes (model, W, L, NF; C value);
- a MOS transistor's drain and source are interchangeable, its gate and bulk
  are not;
- the cell's pins (and the supplies) keep their names; the second cell's pins
  are first renamed to the first's by position, the symbols' sim_pinnumber
  order (the pin-order authority: TDR_6X2's LI is TLDR_6X2's D);
- the labels are refined from neighbours (Weisfeiler-Lehman) until they
  settle, and the two multisets of labels are compared.

Equal multisets are a strong test, not a proof; different ones prove the
circuits differ. Pure (no Qt); cell_inventory.py --same-circuit is the
command line.
"""
from __future__ import annotations

import hashlib
import re
import subprocess
import tempfile
from collections import Counter
from pathlib import Path

_MOS_MODELS = ('NMOS', 'PMOS')
_SUPPLIES = ('VDD', 'VSS')


def netlist(sch: Path, out_dir: Path) -> str:
    """xschem's SPICE netlist of schematic `sch` (its exit status is nonzero
    even on success, so the netlist file is what's tested)."""
    out = out_dir / f'{sch.stem}.spice'
    p = subprocess.run(['xschem', '-q', '-x', '-n', '-s', '-o', str(out_dir), sch.name],
                       cwd=sch.parent, capture_output=True, text=True, timeout=120)
    if not out.exists():
        raise RuntimeError(f'xschem did not netlist {sch}:\n{p.stdout}{p.stderr}')
    return out.read_text()


def _subckts(text: str) -> tuple[str, dict[str, dict]]:
    """(top cell, {name: {ports, lines}}): xschem writes the top as '**.subckt'."""
    text = text.replace('**.subckt', '.subckt').replace('**.ends', '.ends')
    lines: list[str] = []
    for line in text.splitlines():
        if line.startswith('+') and lines:
            lines[-1] += ' ' + line[1:]
        else:
            lines.append(line)
    subs: dict[str, dict] = {}
    top, cur = None, None
    for line in lines:
        if line.startswith('.subckt'):
            p = line.split()
            cur = p[1]
            top = top or cur
            ports = [q for x in p[2:] if '=' not in x for q in x.split(',')]
            subs[cur] = {'ports': ports, 'lines': []}
        elif line.startswith('.ends'):
            cur = None
        elif cur and line.strip() and not line.startswith('*'):
            subs[cur]['lines'].append(line)
    return top, subs


def _kv(tokens: list[str]) -> dict[str, str]:
    return dict(t.split('=', 1) for t in tokens if '=' in t)


def flatten(text: str) -> tuple[list[tuple[str, list[tuple[str, str]]]], list[str]]:
    """([(device label, [(terminal role, net)])], top pins) of the top cell.
    Internal nets get hierarchical names; pins and supplies keep theirs."""
    top, subs = _subckts(text)
    devices: list[tuple[str, list[tuple[str, str]]]] = []

    def walk(name: str, conn: dict[str, str], path: str) -> None:
        for line in subs[name]['lines']:
            p = line.split()
            inst = p[0]
            pos = [x for x in p[1:] if '=' not in x]
            kv = _kv(p[1:])
            net = lambda n: n if n in _SUPPLIES else conn.get(n, f'{path}/{n}')
            if inst[0] in 'NMnm' and len(pos) >= 5 and pos[4].upper() in _MOS_MODELS:
                d, g, s, b = (net(x) for x in pos[:4])
                label = '|'.join((pos[4].upper(), kv.get('W', ''), kv.get('L', ''), kv.get('NF', '1'),
                                   kv.get('M', kv.get('m', '1'))))      # fingers as m copies (2026-11-20)
                devices.append((label, [('ds', d), ('g', g), ('ds', s), ('b', b)]))
            elif inst[0] in 'Cc' and len(pos) >= 3:
                devices.append((f'C|{pos[2]}', [('c', net(pos[0])), ('c', net(pos[1]))]))
            elif inst[0] in 'Xx':
                sub = pos[-1]
                if sub not in subs:
                    devices.append((f'X|{sub}', [(f'p{i}', net(n)) for i, n in enumerate(pos[:-1])]))
                    continue
                ports = subs[sub]['ports']
                args = [q for a in pos[:-1] for q in a.split(',')]
                inner = {pt: net(a) for pt, a in zip(ports, args)}
                for k in range(int(kv.get('M', kv.get('m', '1')))):
                    walk(sub, inner, f'{path}/{inst}#{k}')
            # anything else (sources, behavioural lines) is not part of a cell

    pins = subs[top]['ports']
    walk(top, {p: p for p in pins}, '')
    return devices, pins


def _signature(devices, pins) -> Counter:
    """Multiset of refined labels of every device and net (Weisfeiler-Lehman)."""
    h = lambda s: hashlib.sha1(s.encode()).hexdigest()[:16]
    named = set(pins) | set(_SUPPLIES)
    nets = {n for _l, ts in devices for _r, n in ts}
    dlab = [h(label) for label, _ts in devices]
    nlab = {n: h('pin:' + n if n in named else 'net') for n in nets}
    on_net: dict[str, list[tuple[int, str]]] = {n: [] for n in nets}
    for i, (_l, ts) in enumerate(devices):
        for role, n in ts:
            on_net[n].append((i, role))
    prev = None
    for _ in range(len(devices) + 2):
        dlab = [h(dlab[i] + '(' + ','.join(sorted(r + ':' + nlab[n] for r, n in ts)) + ')')
                for i, (_l, ts) in enumerate(devices)]
        nlab = {n: h(nlab[n] + '[' + ','.join(sorted(r + ':' + dlab[i] for i, r in on_net[n])) + ']')
                for n in nets}
        classes = len(set(dlab)) + len(set(nlab.values()))
        if prev == classes:
            break
        prev = classes
    return Counter(dlab) + Counter(nlab.values())


_PIN_RE = re.compile(r'^B 5 [^{]*\{[^}]*\bname=(\S+)[^}]*\bsim_pinnumber=(\d+)', re.M)


def symbol_pins(sym: Path) -> list[str]:
    """The symbol's pins in sim_pinnumber order ('VDD,VSS' is one pin)."""
    return [n for _k, n in sorted((int(k), n) for n, k in _PIN_RE.findall(sym.read_text()))]


def compare(sch_a: Path, sch_b: Path, sym_a: Path | None = None, sym_b: Path | None = None) -> dict:
    """{'same': bool, 'why': str, 'devices': (n_a, n_b), 'count_diff': {label: (n_a, n_b)},
    'pin_map': {b pin: a pin}}. With the symbols, b's pins are renamed to a's by position."""
    for sch in (sch_a, sch_b):
        if not sch.exists():
            return {'same': False, 'why': f'no schematic: {sch}', 'devices': (0, 0),
                    'count_diff': {}, 'pin_map': {}}
    pin_map: dict[str, str] = {}
    if sym_a is not None and sym_b is not None:
        qa, qb = symbol_pins(sym_a), symbol_pins(sym_b)
        if len(qa) != len(qb):
            return {'same': False, 'why': f'pin counts differ: {qa} vs {qb}', 'devices': (0, 0),
                    'count_diff': {}, 'pin_map': {}}
        pin_map = {b: a for a, b in zip(qa, qb) if a != b}
    with tempfile.TemporaryDirectory() as d:
        da, pa = flatten(netlist(sch_a, Path(d)))
        db, pb = flatten(netlist(sch_b, Path(d)))
    if pin_map:
        ren = lambda n: pin_map.get(n, n)
        db = [(l, [(r, ren(n)) for r, n in ts]) for l, ts in db]
        pb = [ren(n) for n in pb]
    ca, cb = Counter(l for l, _ in da), Counter(l for l, _ in db)
    diff = {k: (ca[k], cb[k]) for k in sorted(set(ca) | set(cb)) if ca[k] != cb[k]}
    res = {'devices': (len(da), len(db)), 'count_diff': diff, 'pin_map': pin_map}
    if sorted(pa) != sorted(pb):
        return {**res, 'same': False, 'why': f'pins differ: {pa} vs {pb}'}
    if diff:
        return {**res, 'same': False, 'why': 'devices differ'}
    if _signature(da, pa) != _signature(db, pb):
        return {**res, 'same': False, 'why': 'same devices, different wiring'}
    return {**res, 'same': True, 'why': 'same devices and wiring (names ignored)'}
