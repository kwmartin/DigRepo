"""The cell inventory: every library cell, the testbench that characterizes
its own circuit, and the numbers it gets (docs/Library_Characterization.md S1).

A *cell* is a symbol in diglib28, cstmdig28 or km_lib whose MODEL= is a module
of the aggregate libraries (lib.flip_flops.LIB_FILES). Several cells can share
one MODEL (SE2DIFF_1X2 and SE2DIFFb_1X2: DG_SE2DIFF_1X2); the Verilog model is
shared, but each cell is characterized on its own circuit.

Numbers are stored by MODEL in PowerConfig/_cell_capacitances.yml, with the
cell they were measured on (`characterized_on`) and other cells' numbers
under `variants: {<cell>: ...}`; cell_numbers() picks the right one.

Pure/headless: no Qt. cell_inventory.py at the repo root is the command line.
"""
from __future__ import annotations

import glob
import os
import re
from collections import defaultdict
from pathlib import Path
from lib.folders import local

import yaml

from lib import flip_flops as ff

LIB_ROOT = local('/home/martin/.xschem/verilogParse/lib/std28_lib')
CELL_LIBS = ('diglib28', 'cstmdig28', 'km_lib')
TB_DIR = LIB_ROOT / 'km_tb_lib' / 'sch'
_SIMLIB = Path(__file__).resolve().parent.parent
EXEMPTIONS = _SIMLIB / 'PowerConfig' / 'cell_exemptions.yml'
DEFERRED = _SIMLIB / 'PowerConfig' / 'cell_deferred.yml'
EQUIVALENTS = _SIMLIB / 'PowerConfig' / 'cell_equivalents.yml'
# Cells characterized from TechCal decks rather than a km_tb_lib testbench:
# the dividers (characterize_divider.py).
SYNC_TABLE = _SIMLIB / 'TechCal' / 'std28' / 'sync_table.yml'
COVERAGE_MD = _SIMLIB / 'docs/CELL_COVERAGE.md'
COVERAGE_TEXT = _SIMLIB / 'PowerConfig' / 'cell_coverage_text.yml'
SHARED = _SIMLIB / 'PowerConfig' / '_cell_capacitances.yml'

_INST_RE = re.compile(r'^C \{([^}]+\.sym)\}[^\n]*?\{([^}]*)\}', re.M)
_MODEL_RE = re.compile(r'\bMODEL=(\w+)')
_NAME_RE = re.compile(r'\bname=(\S+)')
# Symbols that are never a cell under test: wiring, sources, loads.
_NOT_CELL_DIRS = ('devices/', 'custom_devs/', 'spice/')


def is_behavioural(cell: str) -> bool:
    """Ideal drivers (IDL_INV1, ...): stimulus, not circuit."""
    return cell.startswith('IDL_')


def _symbol_model(path: Path) -> str | None:
    try:
        m = _MODEL_RE.search(path.read_text(errors='replace'))
    except OSError:
        return None
    return m.group(1) if m else None


def library_cells() -> dict[str, dict]:
    """{cell: {lib, symbol, model, circuit}} of every cell (see module doc)."""
    mods = ff.library_modules()
    cells: dict[str, dict] = {}
    for lib in CELL_LIBS:
        for sym in sorted((LIB_ROOT / lib / 'sym').glob('*.sym')):
            model = _symbol_model(sym)
            if model not in mods:
                continue
            if sym.stem in cells:
                # Same name in two libraries (SPICE names a subcircuit by the
                # name alone): the first library wins, a different model is a
                # collision to report.
                if model != cells[sym.stem]['model']:
                    cells[sym.stem]['collides'].append(f'{lib}/sym/{sym.name} (MODEL={model})')
                continue
            cells[sym.stem] = {'lib': lib, 'symbol': f'{lib}/sym/{sym.name}',
                               'model': model, 'circuit': mods[model], 'collides': []}
    return cells


def registry_testbenches() -> dict[str, str]:
    """{testbench: symbol} of the flip-flop pairs (PowerConfig/flip_flops.yml)."""
    out = {}
    for pair in ff.registry().get('pairs') or []:
        for side in ('ungated', 'gated'):
            e = pair.get(side) or {}
            if e.get('testbench') and e.get('symbol'):
                out[e['testbench']] = e['symbol']
    return out


def hand_built_testbenches() -> dict[str, str]:
    """{testbench: model} of the hand-built characterization testbenches
    gen_tst_schematic.py uses instead of generating one (TST_NAB_C: KM_NAB_C2)."""
    import gen_tst_schematic
    return {tb: model for model, tb in gen_tst_schematic.EXISTING_TESTBENCHES.items()}


def instances(sch: Path) -> list[dict]:
    """[{name, cell, symbol, model}] of a schematic's symbol instances. model is
    the instance's own MODEL= if it sets one, else None (the symbol's applies)."""
    out = []
    for sym, attrs in _INST_RE.findall(sch.read_text(errors='replace')):
        n, m = _NAME_RE.search(attrs), _MODEL_RE.search(attrs)
        out.append({'name': n.group(1) if n else '', 'cell': Path(sym).stem, 'symbol': sym,
                    'model': m.group(1) if m else None})
    return out


def testbench_cell(tb: Path, cells: dict[str, dict], registry: dict[str, str] | None = None,
                   hand_built: dict[str, str] | None = None) -> str | None:
    """The cell a characterization testbench characterizes, or None if it
    isn't one (a design's testbench, TST_CNTR3) or can't be told.

    The symbol PowerConfig/flip_flops.yml names for it; else, of the library
    cells it places (less ideal drivers), the one it is named after
    (TST_<cell>..., TST_<model without DG_>...) or, for a hand-built
    testbench of gen_tst_schematic.py, the one of its model; else, in a
    testbench gen_tst_schematic.py built, the one it names CELL or FF (TST_INV16
    places INV16_1X1, whose model became DG_INV16_1X1).
    """
    reg = registry_testbenches() if registry is None else registry
    hand = hand_built_testbenches() if hand_built is None else hand_built
    if reg.get(tb.stem) in cells:
        return reg[tb.stem]
    insts = [i for i in instances(tb)
             if i['cell'] in cells and not is_behavioural(i['cell'])
             and not i['symbol'].startswith(_NOT_CELL_DIRS)]
    cands = {i['cell'] for i in insts}
    name = tb.stem.upper()
    named = [c for c in cands
             if name.startswith('TST_' + c.upper())
             or name.startswith('TST_' + cells[c]['model'].upper().removeprefix('DG_'))
             or hand.get(tb.stem) == cells[c]['model']]
    if len(named) == 1:
        return named[0]
    if not named and 'gen_tst_schematic' in tb.read_text(errors='replace'):
        dut = {i['cell'] for i in insts if i['name'] in ('CELL', 'FF')}
        if len(dut) == 1:
            return dut.pop()
    return None


def testbenches(cells: dict[str, dict]) -> dict[str, str | None]:
    """{testbench: cell under test} over km_tb_lib/sch."""
    reg, hand = registry_testbenches(), hand_built_testbenches()
    return {tb.stem: testbench_cell(tb, cells, reg, hand) for tb in sorted(TB_DIR.glob('*.sch'))}


def design_usage(cells: dict[str, dict]) -> dict[str, int]:
    """{cell: number of design schematics placing it}, testbenches (TST_*,
    tst_*) and the cells' own schematics left out (as ff.usage())."""
    count: dict[str, int] = defaultdict(int)
    seen: set[str] = set()
    for root in ff.SCH_ROOTS:
        for s in glob.glob(root + '/**/*.sch', recursive=True):
            real, name = os.path.realpath(s), Path(s).stem
            if real in seen:
                continue
            seen.add(real)
            if name.upper().startswith('TST_') or name in cells:
                continue
            for c in {i['cell'] for i in instances(Path(s))}:
                if c in cells:
                    count[c] += 1
    return dict(count)


def _exemption_entries(path: Path = EXEMPTIONS) -> dict:
    if not path.exists():
        return {}
    return {str(k): v for k, v in (yaml.safe_load(path.read_text()) or {}).items()}


def exemptions(path: Path = EXEMPTIONS) -> dict[str, str]:
    """{cell: reason} of cells deliberately not characterized. An entry is a
    reason, or {reason: ..., ignore: true} for a design every tool ignores."""
    return {k: str(v.get('reason', '')) if isinstance(v, dict) else str(v)
            for k, v in _exemption_entries(path).items()}


LIBRARY_STATUS = _SIMLIB / 'PowerConfig' / 'library_status.yml'


def power_exempt_cells(path: Path = LIBRARY_STATUS) -> set[str]:
    """Cell modules with no power to estimate (tie cells, resistors, dummies,
    capacitors, level shifters: state 'exempt' in PowerConfig/library_status.yml,
    written by characterize_library.py from cell_exemptions.yml). Power reports
    and the placeholder-capacitance warning leave them out (designer, 2026-11-20).
    Deferred cells are not in it: they draw power, estimated with placeholders."""
    if not path.exists():
        return set()
    data = yaml.safe_load(path.read_text()) or {}
    return {str(e['cell']) for group in data.values() if isinstance(group, list)
            for e in group if isinstance(e, dict) and e.get('state') == 'exempt'}


def ignored(path: Path = EXEMPTIONS) -> set[str]:
    """Cells the designer marked `ignore: true` (obsolete designs, e.g.
    JK_FF_R_4X2): not rebuilt, compared or reported by any tool."""
    return {k for k, v in _exemption_entries(path).items()
            if isinstance(v, dict) and v.get('ignore') is True}


def is_ignored(name: str, names: set[str] | None = None) -> bool:
    """True for an ignored cell, its model DG_<cell> or its testbench TST_<cell>."""
    names = ignored() if names is None else names
    return any(name == p + c for c in names for p in ('', 'DG_', 'TST_'))


def equivalents(path: Path = EQUIVALENTS) -> dict[str, dict]:
    """{cell: {same_as, checked, how}}: cells found to be the same circuit as a
    characterized cell (lib/cell_equiv.py), which take its numbers."""
    if not path.exists():
        return {}
    return {str(k): v for k, v in (yaml.safe_load(path.read_text()) or {}).items()}


def schematic(cell: str, cells: dict[str, dict] | None = None) -> Path:
    """The cell's schematic: <lib>/sch/<cell>.sch beside its symbol."""
    info = (cells or library_cells())[cell]
    return LIB_ROOT / info['lib'] / 'sch' / f'{cell}.sch'


def symbol(cell: str, cells: dict[str, dict] | None = None) -> Path:
    return LIB_ROOT / (cells or library_cells())[cell]['symbol']


def deferred_reason(cell: str, model: str, path: Path = DEFERRED) -> str | None:
    """Why `cell` is not characterized at this time (PowerConfig/cell_deferred.yml), or None."""
    if not path.exists():
        return None
    for rule in (yaml.safe_load(path.read_text()) or {}).get('rules', []):
        if cell in rule.get('except', []) or model in rule.get('except', []):
            continue
        if re.search(rule['match'], cell) or re.search(rule['match'], model):
            return str(rule['reason'])
    return None


_CELLS: dict[str, dict] | None = None


def measured_cell(top: str) -> str | None:
    """The cell testbench `top` characterizes (testbench_cell of
    km_tb_lib/sch/<top>.sch), or None if it isn't a characterization testbench."""
    global _CELLS
    tb = TB_DIR / f'{top}.sch'
    if not tb.exists():
        return None
    if _CELLS is None:
        _CELLS = library_cells()
    return testbench_cell(tb, _CELLS)


# Keys of an entry that hold measured numbers (not bookkeeping).
_NUMBER_KEYS = ('capacitances_f', 'input_capacitances_f', 'input_internal_capacitances_f',
                'output_internal_capacitances_f', 'regs_total_capac_f', 'leakage_w')


def shared_slot(shared: dict, model: str, cell: str | None) -> dict:
    """Where numbers of `model` measured on `cell` go in _cell_capacitances.yml.

    The model's entry if it is recorded as measured on `cell`, or holds no
    numbers yet (then `characterized_on: cell` is recorded); otherwise
    variants[cell], so measuring one cell never overwrites another cell's
    numbers. With cell None (not known), the model's entry, as before.
    """
    entry = shared.setdefault(model, {})
    if cell is None:
        return entry
    on = entry.get('characterized_on')
    if on == cell:
        return entry
    if on is None and not any(k in entry for k in _NUMBER_KEYS):
        entry['characterized_on'] = cell
        return entry
    return entry.setdefault('variants', {}).setdefault(cell, {})


def producers() -> dict[str, set[str]]:
    """{model: testbenches whose PowerConfig/<tb>/ results name it}: the
    `cell:` of leakage.yml, transition_energy.yml, power_classes.yml, and the
    flip-flop registry's cell for a spice_calibration.yml."""
    out: dict[str, set[str]] = defaultdict(set)
    reg_cell = {}
    for pair in ff.registry().get('pairs') or []:
        for side in ('ungated', 'gated'):
            e = pair.get(side) or {}
            if e.get('testbench'):
                reg_cell[e['testbench']] = e.get('cell')
    for d in sorted(p for p in SHARED.parent.iterdir() if p.is_dir()):
        for f in ('leakage.yml', 'transition_energy.yml', 'power_classes.yml'):
            p = d / f
            if p.exists():
                m = re.search(r'^cell:\s*(\S+)', p.read_text(errors='replace'), re.M)
                if m:
                    out[m.group(1)].add(d.name)
        if (d / 'spice_calibration.yml').exists() and reg_cell.get(d.name):
            out[reg_cell[d.name]].add(d.name)
    return dict(out)


def reference_testbench(top: str, model: str, shared: dict) -> str | None:
    """For a testbench that measures a variant (a cell of `model` other than
    the one its entry was measured on): the testbench of that cell, with a
    class spec (PowerConfig/<tb>/power_classes.yml). A model has one Verilog
    power model and so one set of classes, the reference cell's; a variant
    is fitted on those. None when `top` measures the reference cell itself
    or none is recorded."""
    cell, on = measured_cell(top), (shared.get(model) or {}).get('characterized_on')
    if not cell or not on or on == cell:
        return None
    for tb in sorted(producers().get(model, ())):
        if measured_cell(tb) == on and (SHARED.parent / tb / 'power_classes.yml').exists():
            return tb
    return None


def backfill(shared: dict) -> tuple[dict[str, str], dict[str, dict[str, list[str]]]]:
    """Record `characterized_on` on the entries that lack it, from the
    testbenches that produced them. Returns ({model: cell} set,
    {model: {cell: testbenches}} left unset because several cells produced it)."""
    done, unclear = {}, {}
    prod = producers()
    for model, entry in shared.items():
        if not isinstance(entry, dict) or entry.get('characterized_on'):
            continue
        by_cell: dict[str, list[str]] = defaultdict(list)
        for tb in sorted(prod.get(model, ())):
            by_cell[measured_cell(tb) or '?'].append(tb)
        known = [c for c in by_cell if c != '?']
        if len(known) == 1:
            entry['characterized_on'] = done[model] = known[0]
        elif by_cell:
            unclear[model] = dict(by_cell)
    return done, unclear


def cell_numbers(shared: dict, model: str, cell: str | None) -> tuple[dict | None, str | None]:
    """(entry, measured_on) for an instance of `model` that is `cell`.

    variants[cell] if present; else the model's entry, whose `characterized_on`
    names the cell it was measured on (None if not recorded). When that isn't
    `cell`, the caller reports that the cell uses another circuit's numbers.
    """
    entry = shared.get(model)
    if not isinstance(entry, dict):
        return None, None
    var = (entry.get('variants') or {}).get(cell) if cell else None
    if var is not None:
        return var, cell
    return entry, entry.get('characterized_on')


def _figures(entry: dict) -> dict[str, float]:
    """Comparable totals of an entry: sum of class/node capacitances, sum of
    pin capacitances, mean leakage."""
    out = {}
    for key, name in (('capacitances_f', 'C classes/nodes'), ('input_capacitances_f', 'C pins'),
                      ('output_internal_capacitances_f', 'C out internal')):
        vals = [float(v) for v in (entry.get(key) or {}).values()]
        if vals:
            out[name] = sum(vals)
    if (entry.get('leakage_w') or {}).get('mean') is not None:
        out['leakage'] = float(entry['leakage_w']['mean'])
    return out


def variant_report(shared: dict, tol: float = 0.25) -> list[dict]:
    """For every model with variants: each figure of each variant against the
    cell the model's entry was measured on, flagged when they differ by more
    than tol (relative to the measured-on cell)."""
    rows = []
    for model, entry in sorted(shared.items()):
        if not isinstance(entry, dict) or not entry.get('variants'):
            continue
        ref = _figures(entry)
        for cell, var in sorted(entry['variants'].items()):
            for name, v in _figures(var).items():
                r = ref.get(name)
                rel = (v - r) / abs(r) if r else None
                rows.append({'model': model, 'cell': cell, 'measured_on': entry.get('characterized_on'),
                             'figure': name, 'cell_value': v, 'ref_value': r, 'rel': rel,
                             'agree': rel is not None and abs(rel) <= tol})
    return rows


def inventory() -> dict[str, dict]:
    """{cell: {lib, model, circuit, testbenches, designs, status, note}}.

    status: 'covered' (a testbench characterizes its own circuit, or the cell is
    the same circuit as one that is, PowerConfig/cell_equivalents.yml), 'exempt'
    (PowerConfig/cell_exemptions.yml or an ideal driver), 'deferred' (not at
    this time, PowerConfig/cell_deferred.yml), or 'to do'.
    """
    cells = library_cells()
    tbs = testbenches(cells)
    by_cell: dict[str, list[str]] = defaultdict(list)
    for tb, c in tbs.items():
        if c:
            by_cell[c].append(tb)
    by_model: dict[str, list[str]] = defaultdict(list)
    for c, info in cells.items():
        by_model[info['model']].append(c)
    use = design_usage(cells)
    exempt = exemptions()
    same = equivalents()
    decks = {c for c, r in ((yaml.safe_load(SYNC_TABLE.read_text()) or {}).get('cells') or {}).items()
             if r.get('pass')} if SYNC_TABLE.exists() else set()
    shared = yaml.safe_load(SHARED.read_text()) if SHARED.exists() else {}
    out = {}
    for c, info in sorted(cells.items()):
        others = [o for o in by_model[info['model']] if o != c]
        _, measured_on = cell_numbers(shared, info['model'], c)
        row = {**info, 'testbenches': by_cell.get(c, []), 'designs': use.get(c, 0),
               'shares_model_with': others, 'numbers_from': measured_on}
        if is_behavioural(c):
            row['status'], row['note'] = 'exempt', 'ideal driver: stimulus, not circuit'
        elif c in exempt:
            row['status'], row['note'] = 'exempt', exempt[c]
        elif row['testbenches']:
            row['status'], row['note'] = 'covered', ''
        elif c in decks:
            row['status'], row['note'] = 'covered', 'characterize_divider.py (TechCal/std28/sync_table.yml)'
            row['testbenches'] = ['TechCal/std28/sync']
        elif c in same and by_cell.get(same[c]['same_as']):
            row['status'] = 'covered'
            row['note'] = f"same circuit as {same[c]['same_as']} ({same[c]['checked']})"
            row['testbenches'] = by_cell[same[c]['same_as']]
        elif deferred_reason(c, info['model']):
            row['status'], row['note'] = 'deferred', deferred_reason(c, info['model'])
        else:
            tested = [o for o in others if by_cell.get(o)]
            row['status'] = 'to do'
            row['note'] = (f"no testbench of its own; {info['model']} measured on "
                           f"{', '.join(tested)}" if tested else 'no testbench')
        if info['collides']:
            row['note'] += ('; ' if row['note'] else '') + \
                f"name also in {', '.join(info['collides'])}"
        out[c] = row
    return out


def gate_inputs_of(spec: dict, gate: dict) -> dict[str, str]:
    """{testbench input name: gate-table input name}. By name; otherwise by the
    testbench's net (`v(e)` -> E); otherwise the one left over on each side.
    A complementary pin (the gate's `complements`, KM_ENBL_BFR2A's DN) is
    not a table input: it is its true pin's inverse."""
    gin = list(gate['inputs'])
    comp = gate.get('complements') or {}
    out = {n: n for n in spec['inputs'] if n in gin}
    for n, sig in spec['inputs'].items():
        if n in comp:
            continue
        net = re.sub(r'^v\((.*)\)$', r'\1', sig).upper()
        if n not in out and net in gin and net not in out.values():
            out[n] = net
    left = [n for n in spec['inputs'] if n not in out and n not in comp]
    free = [g for g in gin if g not in out.values()]
    if len(left) == 1 and len(free) == 1:
        out[left[0]] = free[0]
    if sorted(out.values()) != sorted(gin):
        raise ValueError(f"inputs {list(spec['inputs'])} don't match the gate table's {gin}")
    return out


def gate_c_at_load(line: dict, load_f: float, cw: float, load_widths: list) -> float:
    """C (F) of a gate-table line with every output at load_f: a straight line
    from no load through the nearer measured load (docs/Power_Estimation.md 7.2)."""
    c = [x * 1e-15 for x in line['c_fF']]
    loads = [w * cw for w in load_widths]          # 3 or 4 loads, the first 0
    # the nearest measured load (the later of two equally near)
    n = min(range(1, len(loads)), key=lambda i: (abs(load_f - loads[i]), -i))
    return c[0] + (c[n] - c[0]) * load_f / loads[n]


def vs_gate_table(rows: list, spec: dict, gate: dict, cw: float, load_widths: list,
                  class_pairs: dict | None = None, classes: dict | None = None,
                  e_pins: dict | None = None) -> dict:
    """A testbench's energies against the gate table, per closed cycle (a pair
    of input vectors A -> B -> A), as C = 2E/VDD^2 at the testbench's load.

    rows: characterize_cell_power.period_energies() rows (k, old, new, E, load):
    E is the energy from VDD in the period, leakage removed, loads included.
    class_pairs, classes: transition_energy.yml `pairs` and `classes` (load
    energy removed); the class model's C for a pair is its class's mean plus
    the load energy put back. e_pins: {period k: energy (J) into the cell through
    its input pins}; with it, `meas_pins` = VDD's energy plus the pins'. Over a
    closed cycle that is the energy dissipated in the cell, the gate table's
    measure; it matters where an input drives a pass gate (SE2DIFFb_1X2).
    """
    from statistics import mean, median
    names = list(spec['inputs'])
    to_gate = gate_inputs_of(spec, gate)
    gin = list(gate['inputs'])
    vdd = float(spec['vdd_v'])
    loads = {o: float(v.get('load_f', 0.0)) for o, v in spec['outputs'].items()}
    load_f = mean(loads.values())
    as_c = lambda e: 2 * e / vdd ** 2

    comp = gate.get('complements') or {}

    def bits(vec):
        b = {n: (vec >> (len(names) - 1 - k)) & 1 for k, n in enumerate(names)}
        return {to_gate[n]: v for n, v in b.items() if n in to_gate}

    gkey = lambda b: ' '.join(str(b[g]) for g in gin)
    # the class model's key has every pin, complements included
    level = lambda b, n: 1 - b[to_gate[comp[n]]] if n in comp else b[to_gate[n]]
    ckey = lambda b: ''.join(str(level(b, n)) for n in names)
    meas: dict = {}
    pins: dict = {}
    for k, old, new, e, _load in rows:
        if old != new:
            meas.setdefault((gkey(bits(old)), gkey(bits(new))), []).append(e)
            pins.setdefault((gkey(bits(old)), gkey(bits(new))), []).append(
                e + e_pins[k] if e_pins is not None else None)
    trans = {}
    for (a, b), es in meas.items():
        line = gate['transitions'].get(f'{a} -> {b}')
        if line is None:
            continue
        ba = dict(zip(gin, map(int, a.split()))); bb = dict(zip(gin, map(int, b.split())))
        cls = None
        if class_pairs and classes:
            p = class_pairs.get(f'{ckey(ba)}->{ckey(bb)}')
            if p is not None and p.get('class') in classes:
                put_back = sum(0.5 * loads[o] * vdd ** 2 for o in line.get('switching', []))
                cls = as_c(classes[p['class']]['mean_energy_j'] + put_back)
        mp = pins[(a, b)]
        trans[(a, b)] = {'n': len(es), 'meas': as_c(mean(es)), 'cls': cls,
                         'meas_pins': as_c(mean(mp)) if None not in mp else None,
                         'gate': gate_c_at_load(line, load_f, cw, load_widths),
                         'switching': line.get('switching', [])}
    cycles = []
    for (a, b), t in sorted(trans.items()):
        r = trans.get((b, a))
        if r is None or (b, a) < (a, b):
            continue
        g = t['gate'] + r['gate']
        m = t['meas'] + r['meas']
        c = t['cls'] + r['cls'] if t['cls'] is not None and r['cls'] is not None else None
        mp = t['meas_pins'] + r['meas_pins'] if t['meas_pins'] is not None and r['meas_pins'] is not None else None
        cycles.append({'a': a, 'b': b, 'switching': t['switching'] or r['switching'],
                       'gate': g, 'meas': m, 'cls': c, 'meas_pins': mp,
                       'rel_meas': m / g - 1 if g else None,
                       'rel_pins': mp / g - 1 if mp is not None and g else None,
                       'rel_cls': c / g - 1 if c is not None and g else None})
    rel = [c['rel_meas'] for c in cycles if c['switching'] and c['rel_meas'] is not None]
    relc = [c['rel_cls'] for c in cycles if c['switching'] and c['rel_cls'] is not None]
    relp = [c['rel_pins'] for c in cycles if c['switching'] and c['rel_pins'] is not None]
    return {'load_f': load_f, 'inputs': to_gate, 'transitions': trans, 'cycles': cycles,
            'median_meas': median(rel) if rel else None, 'max_meas': max(rel, key=abs) if rel else None,
            'median_cls': median(relc) if relc else None, 'max_cls': max(relc, key=abs) if relc else None,
            'median_pins': median(relp) if relp else None, 'max_pins': max(relp, key=abs) if relp else None}
