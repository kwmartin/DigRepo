"""Synthesize transition-class E_* events for async cells from a change dump.

The iVerilog flow swaps an async cell for its generated Verilog power model
(gen_pwr_model.py), which toggles a fictitious E_<class> reg once per
classified input change. This module produces the same events after the fact,
from the cell instance's own input-port events in a Map/Chngs dump, so a
simulator that can't swap cells (Swift) still gets them. It follows the
generated model step for step:

  - the inputs are sampled at (k + sample_frac) * PER, k = 0, 1, ...;
  - the first sample only seeds the previous vector;
  - each later sample is compared with the previous one, and if any input
    changed, classify() (lib/pwr_classes.py, the same function the SPICE
    calibration used) picks the class whose E_ node toggles, at the sample
    time; 'idle' and unclassified changes toggle nothing;
  - a sample with an input still unknown (no event yet: the Verilog x) is
    skipped, and so is the comparison that follows it.

The dump must be in vcd2swift's TB layout, times in PER units (vcd2swift's
TB_<M>* or swift_tb's SW_TB_<M>*). The estimator then finds the E_ nodes by
name in the cell type's Map entry and charges each toggle 1/2*C_k*VDD^2 from
_cell_capacitances.yml (run_sim_ui.py, _power_model_node_caps). See
docs/SwiftPowerSim.md.
"""
from __future__ import annotations

import bisect
from collections import Counter, defaultdict

try:
    from lib.pwr_classes import classify
except ImportError:          # lib/ itself on sys.path (command-line scripts)
    from pwr_classes import classify


def _node_names(nodes: list) -> list[str]:
    return [n['name'] if isinstance(n, dict) else str(n) for n in nodes]


def class_events(
    map_entry: dict, chngs: list[dict], spec: dict, t_end: float,
) -> tuple[dict[tuple[int, ...], list[tuple[float, str]]], Counter, list[str]]:
    """Per instance of one cell type: [(sample time, class name), ...].

    Returns (events by circIndxs, counts by class -- 'idle' and None
    included, missing input names).
    """
    names = _node_names(map_entry['nodes'])
    ins = list(spec['inputs'])
    missing = [nm for nm in ins if nm not in names]
    counts: Counter = Counter()
    if missing:
        return {}, counts, missing
    in_idx = {names.index(nm): nm for nm in ins}
    frac = float(spec.get('sample_frac', 0.8))

    scopes = {tuple(inst['circIndxs']) for inst in map_entry['instances']}
    waves: dict[tuple, dict[str, tuple[list[float], list[int]]]] = {
        ci: {nm: ([], []) for nm in ins} for ci in scopes}
    for rec in chngs:
        ci = tuple(rec['circIndxs'])
        if ci in scopes and rec['nodeIndx'] in in_idx:
            tms, vals = waves[ci][in_idx[rec['nodeIndx']]]
            tms.append(float(rec['updTm']))
            vals.append(int(rec['value']) & 1)

    out: dict[tuple[int, ...], list[tuple[float, str]]] = {}
    for ci in sorted(scopes):
        w = waves[ci]
        for nm in ins:       # chngs are in time order, but don't rely on it
            tms, vals = w[nm]
            if any(b < a for a, b in zip(tms, tms[1:])):
                order = sorted(range(len(tms)), key=tms.__getitem__)
                w[nm] = ([tms[i] for i in order], [vals[i] for i in order])

        def sample(t: float) -> dict[str, int] | None:
            vec = {}
            for nm in ins:
                tms, vals = w[nm]
                i = bisect.bisect_right(tms, t)
                if i == 0:
                    return None
                vec[nm] = vals[i - 1]
            return vec

        evs = []
        prev = None
        k = 0
        while k + frac <= t_end:
            t = k + frac
            cur = sample(t)
            if prev is not None and cur is not None:
                cls, _env = classify(prev, cur, spec)
                counts[cls] += 1
                if cls not in (None, 'idle'):
                    evs.append((t, cls))
            prev = cur
            k += 1
        out[ci] = evs
    return out, counts, []


def add_power_events(
    map_data: dict,
    chngs: list[dict],
    cells: list[str],
    specs: dict[str, tuple[dict, object]],
    t_end: float | None = None,
) -> dict[str, dict]:
    """Append E_* nodes to map_data and their toggle events to chngs, in place.

    cells: the async cells to model (power_models.yml `swap:`). A cell whose
    Map entry already has E_* nodes came from a swapped iVerilog run and is
    left alone, so nothing is counted twice. Returns a report per cell:
    {'status': ..., 'counts': {class: n}, 'missing': [...]}.
    """
    if t_end is None:
        t_end = max((float(r['updTm']) for r in chngs), default=0.0)
    report: dict[str, dict] = {}
    added: list[dict] = []
    for cell in cells:
        ent = map_data.get(cell)
        if ent is None:
            report[cell] = {'status': 'not instantiated'}
            continue
        if cell not in specs:
            report[cell] = {'status': 'no power_classes.yml spec'}
            continue
        names = _node_names(ent['nodes'])
        if any(nm.startswith('E_') for nm in names):
            report[cell] = {'status': 'already has E_ nodes (power model in the simulation)'}
            continue
        spec = specs[cell][0]
        evs, counts, missing = class_events(ent, chngs, spec, t_end)
        if missing:
            report[cell] = {'status': 'inputs not in Map', 'missing': missing}
            continue
        e_idx = {}
        for cls in spec['classes']:
            e_idx[cls['name']] = len(ent['nodes'])
            ent['nodes'].append(cls['name'])
        for ci, ci_evs in evs.items():
            state: dict[str, int] = defaultdict(int)
            tag = '.'.join(str(i) for i in ci)
            for nm, ni in e_idx.items():
                added.append({'circIndxs': list(ci), 'nodeIndx': ni, 'value': 0, 'updTm': 0.0,
                              'nbits': 1, 'capac': 0, 'id_code': f'E{tag}:{nm}'})
            for t, nm in ci_evs:
                state[nm] ^= 1
                added.append({'circIndxs': list(ci), 'nodeIndx': e_idx[nm], 'value': state[nm],
                              'updTm': t, 'nbits': 1, 'capac': 0, 'id_code': f'E{tag}:{nm}'})
        report[cell] = {'status': 'ok', 'instances': len(evs),
                        'counts': {str(k): v for k, v in sorted(counts.items(), key=str)}}
    if added:
        chngs.extend(added)
        chngs.sort(key=lambda r: r['updTm'])
    return report
