#!/usr/bin/env python3
"""Leaf cells of SimLib netlists at gate level, against the timing and power data (docs/procedures/timing_power.md, rule 1).

    vy tools/tp_inventory.py SIMLIB/dsp/km_signed/csa16_a3.yml [more.yml ...]

The leaf cells are those tools/tp_run.py simulates: lib/tp_netlist.py Flat's leaves, a cell without data of its own
already expanded into the gates and flip-flops of its schematic (lib/tp_expand.py; listed on a line of its own).
Each leaf type's data is looked up as the run does (lib/tp_cells.py Cells.gate, Cells.flop). Writes
out/tp/<cell>/inventory.yaml per netlist and prints one line per leaf type. Exit 1 if any leaf lacks data: the timing
and power run must not start until it is characterized. A flip-flop that is characterized but not in lib/tp_sim.yaml
flops is registered on the spot by tools/tp_add_flop.py (its entry and pin capacitances written), and the netlist read
again; a form TimedSim does not support stops with what to add.
"""
import sys
from pathlib import Path
from string import Template
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'lib'))
from tp_cells import CFG, Cells, MissingData   # noqa: E402
from tp_netlist import Flat, CONST_MODELS      # noqa: E402
from tp_expand import Unregistered             # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
from tp_add_flop import add as add_flop        # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
ROOT = Path(__file__).resolve().parent.parent
LINE = '  $cell  model $model  x$count  $source$note'
REGISTERING = '$sym: characterized but not registered - registering it (tools/tp_add_flop.py)'
EXPANDED = '  expanded from their schematics (no data of their own): $cells'


def classify(cells, sym, model):
  """(source, note) of one leaf type's data, looked up as tools/tp_run.py does."""
  if model in CONST_MODELS or model in CFG['no_data_models']:
    return 'none needed', ''
  try:
    if model == 'flop':
      fl = CFG['flops'][sym] if sym in (CFG.get('flops') or {}) else None
      cells.flop(sym)
      return 'ff_sta', f" ({fl['ff_sta']}; energy {fl['energy']})"
    cells.gate(sym)
    return 'gate_table', ''
  except MissingData as e:
    return 'MISSING', f' ({e})'


def main(paths):
  cells = Cells()
  missing_any = False
  for p in paths:
    f = None
    while f is None:
      try:
        f = Flat(p, cells)
      except Unregistered as e:
        # a characterized flip-flop not yet in lib/tp_sim.yaml flops: register it (tools/tp_add_flop.py) and retry
        print(setTmplt(REGISTERING, {'sym': e.sym}))
        try:
          add_flop(e.sym)
        except MissingData as e2:
          print(f'{p}: MISSING data: {e2}')
          break
        cells = Cells()
      except MissingData as e:
        print(f'{p}: MISSING data: {e}')
        break
    if f is None:
      missing_any = True
      continue
    count = {}
    for lf in f.leaves:
      count[(lf.sym, lf.model)] = count.get((lf.sym, lf.model), 0) + 1
    rows = []
    for (sym, model), n in sorted(count.items()):
      src, note = classify(cells, sym, model)
      missing_any |= src == 'MISSING'
      rows.append({'cell': sym, 'model': model, 'register': model == 'flop', 'count': n, 'source': src,
                   'note': note.strip(' ()')})
    expanded = sorted({Path(k).stem for k in f._exp})
    out = ROOT / CFG['out_dir'] / f.name.lower() / 'inventory.yaml'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(yaml.safe_dump({'netlist': str(Path(p).resolve()), 'cell': f.name, 'leaves': rows,
                                   'expanded_from_schematic': expanded}, sort_keys=False))
    print(f'{f.name}: {len(f.leaves)} leaf instance-bits, {out}')
    for r in rows:
      print(setTmplt(LINE, {**r, 'note': f' ({r["note"]})' if r['note'] else ''}))
    if expanded:
      print(setTmplt(EXPANDED, {'cells': ', '.join(expanded)}))
  return 1 if missing_any else 0


if __name__ == '__main__':
  sys.exit(main(sys.argv[1:]))
