#!/usr/bin/env python3
"""Register a characterized flip-flop for the timing and power simulation (docs/procedures/timing_power.md rule 1).

    vy tools/tp_add_flop.py SYM [SYM ...]            # derive and print each entry
    vy tools/tp_add_flop.py SYM [SYM ...] --write    # also add it to lib/tp_sim.yaml (flops, ff_benches) and rerun
                                                     # tools/tp_ff_pin_caps.py
    vy tools/tp_add_flop.py --check                  # derive every registered flop and compare with its entry

tools/tp_inventory.py calls it by itself for a flip-flop that is characterized but not registered.

Nothing is read from pin names except the clock (CLK or CP, its complement CN). The entry comes from:
  - the symbol (std28_lib .sym: input pins in sim_pinnumber order, MODEL= the Verilog module), matched by position to
    the module's ports (the Verilog names may differ: DG_TDR_6X2's D is the symbol's LI, DG_JKER_4X2's CP its CLK);
  - the Verilog module itself, simulated in iVerilog over every state x input combination:
      next   the next-state table (falling clock edge, async pins low), matched against lib/tp_sim.py NEXT;
      clear / aload   each pin that changes the state with the clock still: to 0 (clear), or to another pin (aload);
      init   the power-up value (`INIT_TIME` window): 0, 1 or a pin;
      gated  whether the internal clock CLKB stays low when the next state equals the state;
  - SimLib: ff_sta and energy entry = the module (PowerConfig/ff_sta.yml, _cell_capacitances.yml); out_buffer = the
    cell driving QP in the flip-flop's subcircuit when ff_sta.yml has no clock_to_q_ps; its testbench TST_<SYM>
    (beside SimLib, with a .raw) becomes its ff_benches entry for the pin capacitances.
A form TimedSim does not support (async set, U, L with LI ...) stops with the next-state table and what to add.
"""
import datetime
import re
import subprocess
import sys
from itertools import product
from pathlib import Path
from string import Template

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'lib'))
from tp_cells import CFG, MissingData, load_yaml   # noqa: E402
from tp_sim import NEXT                            # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
from copy_folders import load_cfg            # noqa: E402
AF = load_cfg(Path(__file__).with_suffix('.yaml'))
MSG = AF['messages']
SIMLIB = Path(CFG['simlib'])
STEP_SET = '    $assign'
STEP_WAIT = '    #1;'
STEP_SHOW = '    $$display("$fmt", $args);'


class Unsupported(MissingData):
  pass


def symbol(sym):
  """(input pins in sim_pinnumber order, output pins, MODEL=) of a std28_lib symbol."""
  path = next(iter(sorted(Path(CFG['std_lib']).glob(f'*/sym/{sym}.sym'))), None)
  if path is None:
    raise MissingData(f'{sym}: no symbol under {CFG["std_lib"]}')
  txt = path.read_text()
  pins = sorted((int(m.group(3)), m.group(1), m.group(2)) for m in
                re.finditer(r'^B 5 [^{]*\{name=(\S+) dir=(\w+) sim_pinnumber=(\d+)', txt, re.M))
  pins = [(n, d) for _, n, d in pins if n not in AF['supplies']]
  model = re.search(r'MODEL=(\S+?)["\s]', txt)
  return [n for n, d in pins if d == 'in'], [n for n, d in pins if d != 'in'], model.group(1) if model else sym


def verilog(module):
  """(library file, input ports, output ports) of a Verilog module, ports in header order."""
  for lib in AF['verilog_libs']:
    txt = Path(lib).read_text()
    m = re.search(rf'^module\s+{module}\b(.*?)^endmodule', txt, re.M | re.S)
    if m:
      head = m.group(1)[:m.group(1).index(';')]
      ports = [p.strip() for p in head[head.rindex('(') + 1:head.rindex(')')].split(',')]
      body = m.group(1)
      decl = lambda kw: {x.strip() for d in re.findall(rf'^\s*{kw}\s+([^;]*);', body, re.M) for x in d.split(',')}
      ins, outs = decl('input'), decl('output')
      ports = [p for p in ports if p not in AF['supplies']]
      return lib, [p for p in ports if p in ins], [p for p in ports if p in outs]
  raise MissingData(f'{module}: no Verilog module in {AF["verilog_libs"]}')


def simulate(sym, sins, module, lib, vins, outs):
  """Run the iVerilog test bench; returns (init rows, async rows, next rows) keyed by symbol pin names."""
  vmap = dict(zip(sins, vins))                         # symbol pin -> Verilog port
  ck = next((p for p in sins if p in AF['clock_pins']), None)
  if ck is None:
    raise MissingData(f'{sym}: no clock pin ({AF["clock_pins"]}) among {sins}')
  ckn = [p for p in sins if p in AF['clock_n_pins']]
  data = [p for p in sins if p != ck and p not in ckn]
  sig = lambda p: f'p_{vmap[p]}'
  qp = 'QP' if 'QP' in outs else outs[0]
  steps = []
  set_ = lambda dct: steps.append(setTmplt(STEP_SET, {'assign': ' '.join(f'{sig(p)} = {v};' for p, v in dct.items())}))
  wait = lambda: steps.append(STEP_WAIT)
  show = lambda fmt, args: steps.append(setTmplt(STEP_SHOW, {'fmt': fmt, 'args': ', '.join(args)}))
  clock = lambda v: {ck: v, **{p: 1 - v for p in ckn}}
  state = lambda s: steps.append(f'    dut.STATE = {s};')
  # power-up (before INIT_TIME): all 0, all 1, then each pin alone at 1
  pats = [{p: 0 for p in data}, {p: 1 for p in data}] + [{q: int(q == p) for q in data} for p in data]
  set_({p: 0 for p in sins}); wait()
  for k, pat in enumerate(pats):
    set_({**pat, **clock(1)}); wait(); set_(clock(0)); wait()
    show(f'I {k} %b', [f'w_{qp}']); set_(clock(1)); wait()
  steps.append('    #300;')
  # async: each pin rising with the clock high, from each state and combination of the others
  for p in data:
    others = [q for q in data if q != p]
    for s, combo in product((0, 1), product((0, 1), repeat=len(others))):
      set_({**dict(zip(others, combo)), p: 0, **clock(1)}); wait(); state(s); wait()
      set_({p: 1}); wait()
      show(f'A {p} {s} {"".join(map(str, combo))} %b', [f'w_{qp}'])
      set_({p: 0}); wait()
  body = re.search(rf'^module\s+{module}\b.*?^endmodule', Path(lib).read_text(), re.M | re.S).group(0)
  clkb = 'dut.CLKB' if re.search(r'\bCLKB\b', body) else "1'bx"
  # next state: a falling clock edge from each state and combination of all data pins
  # (one clock pulse first: an ungated cell's CLKB follows CLK only after INIT_TIME, so it starts unknown)
  set_({p: 0 for p in data}); set_(clock(0)); wait(); set_(clock(1)); wait()
  for s, combo in product((0, 1), product((0, 1), repeat=len(data))):
    set_({**dict(zip(data, combo)), **clock(1)}); wait(); state(s); wait()
    show(f'N {s} {"".join(map(str, combo))} %b %b', [clkb, f'w_{qp}'])
    set_(clock(0)); wait(); show(f'Q {s} {"".join(map(str, combo))} %b', [f'w_{qp}'])
    set_(clock(1)); wait()
  regs = '\n'.join(f'  reg p_{v};' for v in vins)
  wires = '\n'.join(f'  wire w_{o};' for o in outs)
  conn = ', '.join([f'.{v}(p_{v})' for v in vins] + [f'.{o}(w_{o})' for o in outs])
  sup = verilog_supplies(module, lib)
  conn += ''.join(f", .{s}(1'b{int(s == 'VDD')})" for s in sup)
  tb = setTmplt(AF['tb'], {'lib': lib, 'regs': regs, 'wires': wires, 'module': module, 'conn': conn,
                           'steps': '\n'.join(steps)})
  wd = ROOT / AF['work_dir'] / sym
  wd.mkdir(parents=True, exist_ok=True)
  (wd / 'tb.v').write_text(tb)
  r = subprocess.run(['iverilog', '-I', str(Path(lib).parent), '-o', str(wd / 'tb.vvp'), str(wd / 'tb.v')], capture_output=True, text=True)
  if r.returncode:
    raise MissingData(f'{sym}: iverilog failed: {r.stderr.strip()[:500]}')
  r = subprocess.run(['vvp', '-n', str(wd / 'tb.vvp')], capture_output=True, text=True)
  (wd / 'vvp.log').write_text(r.stdout + r.stderr)
  init, asyn, nxt, clkbs = {}, [], {}, {}
  for ln in r.stdout.splitlines():
    w = ln.split()
    if not w or w[0] not in 'IAQN':
      continue
    if w[0] == 'I':
      init[int(w[1])] = w[2]
    elif w[0] == 'A':
      others = [q for q in data if q != w[1]]
      asyn.append((w[1], int(w[2]), dict(zip(others, map(int, w[3]))), w[4]))
    elif w[0] == 'N':
      clkbs[(int(w[1]), w[2])] = w[3]
    else:
      nxt[(int(w[1]), w[2])] = w[3]
  return ck, ckn, data, pats, init, asyn, nxt, clkbs


def verilog_supplies(module, lib):
  txt = Path(lib).read_text()
  m = re.search(rf'^module\s+{module}\b[^;]*;', txt, re.M | re.S)
  return [s for s in ('VDD', 'VSS') if re.search(rf'\b{s}\b', m.group(0))]


def derive(sym):
  """(entry dict, report dict) for symbol `sym`."""
  sins, souts, module = symbol(sym)
  lib, vins, vouts = verilog(module)
  if len(sins) != len(vins):
    raise MissingData(f'{sym}: {len(sins)} symbol inputs {sins} but {module} has {len(vins)} {vins}')
  ffs = load_yaml((SIMLIB / CFG['ff_sta']).read_text())
  en = load_yaml((SIMLIB / 'PowerConfig/_cell_capacitances.yml').read_text())
  ff_key = next((k for k, e in ffs.items() if isinstance(e, dict) and e.get('symbol') == sym), None)
  ff_key = ff_key or (module if module in ffs else None)
  energy = module if module in en else (ffs[ff_key]['cell'] if ff_key and ffs[ff_key].get('cell') in en else None)
  miss = [w for w, k in (('ff_sta.yml', ff_key), ('_cell_capacitances.yml', energy)) if not k]
  if miss:
    raise MissingData(setTmplt(MSG['not_char'], {'sym': sym, 'what': ' and '.join(miss)}))
  if not set(ffs[ff_key].get('inputs') or {}) <= set(sins):       # e.g. TDR_6X2's LI for TLDR_6X2, another circuit
    raise MissingData(f'{sym}: ff_sta.yml entry {ff_key} was measured on {ffs[ff_key].get("symbol")}, whose pins have other names; run  vy ff_sta.py {sym}  (SimLib)')
  ck, ckn, data, pats, init, asyn, nxt, clkbs = simulate(sym, sins, module, lib, vins, vouts)
  bad = [ln for ln in list(init.values()) + [a[3] for a in asyn] + list(nxt.values()) if ln not in ('0', '1')]
  if bad:
    raise MissingData(f'{sym}: iVerilog gave unknown values ({len(bad)} of them); see {AF["work_dir"]}/{sym}/vvp.log')
  # async pins: a rising pin that moves the state with the clock still
  apins = [p for p in data if any(int(q) != s for pp, s, _, q in asyn if pp == p)]
  spec_async, unsupported = {}, []
  for p in apins:
    rows = [(s, c, int(q)) for pp, s, c, q in asyn if pp == p and not any(c.get(o) for o in apins if o != p)]
    vals = {q for _, _, q in rows}
    if vals == {0}:
      spec_async.setdefault('clear', p)
    elif vals == {1}:
      unsupported.append(f'async set {p} (Q = 1)')
    else:
      src = next((o for o in data if o != p and all(q == c[o] for _, c, q in rows)), None)
      if src is None:
        unsupported.append(f'async pin {p} (loads neither 0 nor a pin)')
      else:
        spec_async.setdefault('aload', [p, src])
  if len([k for k in spec_async]) > 1 or ('clear' in spec_async and len(apins) > 1):
    unsupported.append(f'more than one async pin ({apins})')
  # next-state table with the async pins low
  dpins = [p for p in data if p not in apins]
  table = {}
  for (s, combo), q in nxt.items():
    v = dict(zip(data, map(int, combo)))
    if not any(v[a] for a in apins):
      table[(s, tuple(v[p] for p in dpins))] = int(q)
  kind = None
  for k, f in NEXT.items():
    try:
      if all(f(dict(zip(dpins, c)), s) == q for (s, c), q in table.items()):
        kind = k
        break
    except KeyError:
      continue
  tab_txt = ', '.join(f'{s}{"".join(map(str, c))}->{q}' for (s, c), q in sorted(table.items()))
  if kind is None:
    unsupported.append(f'the next-state function of pins {dpins}')
  # power-up value
  iv = [int(init[k]) for k in sorted(init)]
  if len(set(iv)) == 1:
    ini = iv[0]
  else:
    ini = next((p for p in data if all(iv[k] == pats[k][p] for k in range(len(pats)))), None)
    if ini is None:
      unsupported.append('the power-up value (neither constant nor a pin)')
  if unsupported:
    raise Unsupported(setTmplt(MSG['unsupported'], {'sym': sym, 'what': '; '.join(unsupported),
                                                    'kinds': ', '.join(NEXT), 'pins': ', '.join(dpins),
                                                    'table': tab_txt}))
  # gated: CLKB low (not following the clock) whenever the next state equals the state
  quiet = [clkbs[(s, combo)] for (s, combo), q in nxt.items()
           if int(q) == s and not any(int(combo[data.index(a)]) for a in apins)]
  if any(c not in ('0', '1') for c in quiet):          # no CLKB in the module: SimLib's list of flip-flops says it
    pairs = load_yaml((SIMLIB / 'PowerConfig/flip_flops.yml').read_text())['pairs']
    kinds = {k for p in pairs for k in ('gated', 'ungated') if (p.get(k) or {}).get('cell') == module}
    if len(kinds) != 1:
      raise MissingData(f'{sym}: {module} has no CLKB signal to tell gated from ungated, and SimLib PowerConfig/flip_flops.yml does not say')
    gated = kinds == {'gated'}
  else: gated = all(c == '0' for c in quiet)
  spec = {'next': kind, 'clock': ck}
  if ckn:
    spec['clock_n'] = ckn[0]
  spec.update(spec_async)
  spec['init'] = ini
  spec.update({'ff_sta': ff_key, 'energy': energy})
  if not ffs[ff_key].get('clock_to_q_ps'):     # RG_3X1, REG_3X1: {} (only clock_to_l1_ps)
    spec['out_buffer'] = out_buffer(sym)
  spec['gated'] = gated
  tb = f'TST_{sym}'
  have_tb = (SIMLIB.parent / tb / f'{tb}.raw').exists() and (SIMLIB.parent / tb / f'{tb}.spice').exists()
  summary = f'next {kind} on pins {dpins}' + (f', async {spec_async}' if spec_async else '') + f', init {ini}, ' + \
            ('self-clock-gated' if gated else 'ungated')
  return spec, {'module': module, 'vfile': Path(lib).name, 'summary': summary, 'master': ffs[ff_key]['master'],
                'testbench': tb if have_tb else None}


def out_buffer(sym):
  """The cell driving QP inside the flip-flop's subcircuit (its testbench netlist, TST_<SYM>.spice)."""
  sp = SIMLIB.parent / f'TST_{sym}' / f'TST_{sym}.spice'
  if not sp.exists():
    raise MissingData(f'{sym}: ff_sta.yml has no clock_to_q_ps and there is no {sp} to find its output buffer')
  subs, cur = {}, None
  for ln in sp.read_text().splitlines():
    w = ln.split()
    if w and w[0].lower() == '.subckt':
      cur = w[1].upper(); subs[cur] = (w[2:], [])
    elif w and w[0].lower() == '.ends':
      cur = None
    elif cur and w and w[0][:1] in 'Xx':
      subs[cur][1].append(w)
  for w in subs[sym.upper()][1]:
    cell = w[-1].upper()
    cports = subs.get(cell, ([], []))[0]
    if any(n == 'QP' and cp.upper() in ('OUT', 'Z', 'Y') for cp, n in zip(cports, w[1:-1])):
      return cell
  raise MissingData(f'{sym}: no cell drives QP in {sp}')


def entry_line(sym, spec):
  return f'{sym}: ' + yaml.safe_dump(spec, default_flow_style=True, sort_keys=False, width=1000).strip()


def write(sym, spec, rep):
  """Add the entry to lib/tp_sim.yaml (before ff_reference_per_ps) and its testbench to ff_benches; rerun the pin
  capacitances. Text insertion keeps the file's comments."""
  path = ROOT / 'lib/tp_sim.yaml'
  txt = path.read_text()
  pins_note = f'; pin capacitances from {rep["testbench"]}' if rep['testbench'] else \
              '; no testbench: pin capacitances from its transistor gates'
  ent = setTmplt(AF['entry'], {**rep, 'sym': sym, 'date': datetime.date.today().isoformat(), 'ff_sta': spec['ff_sta'],
                               'energy': spec['energy'], 'pins_note': pins_note, 'line': entry_line(sym, spec)})
  ent = ''.join('  ' + ln + '\n' for ln in ent.rstrip('\n').split('\n'))
  i = txt.index('\nff_reference_per_ps:') + 1
  txt = txt[:i] + ent + txt[i:]
  bench = ''
  if rep['testbench'] and not re.search(rf'^  {sym}:', txt.split('ff_benches:')[1].split('\n# ')[0], re.M):
    m = re.search(r'^ff_benches:\n((?:  .*\n)+)', txt, re.M)
    line = setTmplt(AF['ff_bench_line'], {'sym': sym, 'tb': rep['testbench']}) + '\n'
    txt = txt[:m.end()] + line + txt[m.end():]
    bench = f' and ff_benches ({rep["testbench"]})'
  path.write_text(txt)
  new = yaml.safe_load(txt)
  CFG['flops'] = new['flops']
  CFG['ff_benches'] = new['ff_benches']
  r = subprocess.run([sys.executable, str(ROOT / 'tools/tp_ff_pin_caps.py'), *([sym] if rep['testbench'] else [])], capture_output=True, text=True, cwd=ROOT)
  if r.returncode:
    raise MissingData(f'{sym}: tools/tp_ff_pin_caps.py failed: {r.stderr.strip()[-500:]}')
  print(setTmplt(MSG['written'], {'sym': sym, 'bench': bench}))
  print('\n'.join(ln for ln in r.stdout.splitlines() if ln.split()[:1] == [sym]))


def add(sym, do_write=True):
  """Derive, print and (do_write) register one flip-flop; raises MissingData / Unsupported."""
  spec, rep = derive(sym)
  print(setTmplt(MSG['derived'], {'sym': sym, 'line': entry_line(sym, spec)}))
  if do_write:
    write(sym, spec, rep)
  return spec


def main(argv):
  if '--check' in argv:
    bad = 0
    for sym, reg in CFG['flops'].items():
      try:
        gen, _ = derive(sym)
      except MissingData as e:
        print(f'{sym}: {e}')
        bad += 1
        continue
      if gen == reg:
        print(setTmplt(MSG['same'], {'sym': sym}))
      else:
        bad += 1
        print(setTmplt(MSG['differs'], {'sym': sym, 'gen': gen, 'reg': reg}))
    return 1 if bad else 0
  rc = 0
  for sym in [a for a in argv if not a.startswith('--')]:
    if sym in (CFG.get('flops') or {}):
      print(f'{sym}: already registered in lib/tp_sim.yaml')
      continue
    try:
      add(sym, '--write' in argv)
    except MissingData as e:
      print(e)
      rc = 1
  return rc


if __name__ == '__main__':
  sys.exit(main(sys.argv[1:]))
