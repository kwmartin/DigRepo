#!/usr/bin/env python3
"""Check the cells tools/lut_gen.py made, from xschem's netlists only (docs/procedures/lut_gen.md).

  vy tools/lut_check.py out/lut_gen/<stamp> luts/A.yaml [luts/B.yaml ...]        exit 0 = every check passed

The expected numbers are read from each table's source file (the .dat), not from the generator. For each table:
  spice   the table cell's SPICE netlist is walked from each OUT<n>_ bit to its tie cell (TI_HI = 1, TI_LO = 0)
  verilog iVerilog on the table cell (all 16 outputs) and on the look-up cell (SL up, down and mixed, 48 clock
          periods): O must equal entry SL after each clock
"""
import contextlib, io, re, subprocess, sys
from pathlib import Path
from string import Template

import yaml

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
ROOT = Path(__file__).resolve().parent.parent
CFG = yaml.safe_load((ROOT / 'tools' / 'lut_gen.yaml').read_text())
VP = Path(CFG['verilog_parse'])
sys.path.insert(0, str(VP))


def netlist(run, cell, lib, kind):
  """Netlist CELL as a parent sees it: inside a schematic holding one instance of it."""
  out = run / 'net'
  out.mkdir(exist_ok=True)
  rc = out / 'xschemrc'
  rc.write_text(setTmplt(CFG['rcfile'], dict(xschemrc=CFG['xschemrc'], lib=run / 'std28_lib')))
  wrap = out / f'LUTWRAP_{cell}.sch'
  wrap.write_text(setTmplt(CFG['wrapper'], dict(sym=f'{lib}/sym/{cell}.sym')))
  name = f'{wrap.stem}.{"v" if kind == "v" else "spice"}'
  pp = subprocess.run(['xschem', '--rcfile', str(rc), '-q', '-x', '-n', '-w' if kind == 'v' else '-s',
                       '-o', str(out), '-N', name, str(wrap)], capture_output=True, text=True, timeout=120)
  if not (out / name).exists():
    sys.exit(f'xschem made no netlist for {cell}: {(pp.stderr or pp.stdout)[-300:]}')
  return (out / name).read_text()


def spice_values(text, cell, bits):
  subs, cur = {}, None
  for ln in re.sub(r'\n\+', ' ', text).splitlines():
    w = ln.split()
    if w and w[0].lower() == '.subckt':
      cur = subs[w[1]] = dict(ports=w[2:], inst=[])
    elif w and w[0].lower() == '.ends':
      cur = None
    elif cur and w and w[0][0] in 'Xx':
      cur['inst'].append(w[1:])
  bit = {}
  for *nets, word in subs[cell]['inst']:
    assert len(nets) == len(subs[word]['ports']), (word, nets)
    conn = dict(zip(subs[word]['ports'], nets))
    for out, *_, tie in subs[word]['inst']:
      net = conn[out]
      if net in bit:
        sys.exit(f'{cell}: net {net} is driven twice')
      bit[net] = {'TI_LO': 0, 'TI_HI': 1}[tie]
  vals = []
  for n in range(CFG['entries']):
    vals.append(sum(bit.pop(f'OUT{n}_[{i}]') << i for i in range(bits)))
  assert not bit, f'{cell}: extra nets {list(bit)[:5]}'
  return vals


def simulate(run, t, want):
  from circuit_defaults import apply_circuit_defaults_to_text
  from lib.verilog_fixups import fix_array_power_pins, fix_row_bus_ports
  text = fix_array_power_pins(fix_row_bus_ports(netlist(run, t['look_up_cell'], CFG['names']['look_up_lib'], 'v')))
  text = re.sub(r'\bmodule\s+LUTWRAP_\w+.*?\bendmodule\b', '', text, flags=re.DOTALL)
  with contextlib.redirect_stdout(io.StringIO()):  # it prints a line per module
    text = apply_circuit_defaults_to_text(text)    # the same repairs as the normal iVerilog flow
  text = re.sub(r'^\s*parameter spiceprefix = X,\s*\n', '', text, flags=re.MULTILINE)
  order = [n for n in reversed(range(CFG['entries']))]           # the symbol's pin order: OUT15_ first
  bench = setTmplt(CFG['bench'], dict(
    look_up=t['look_up_cell'], coeffs=t['coeffs_cell'], per=CFG['bench_period'], msb=t['bits'] - 1,
    wires=', '.join(f'W{n}' for n in order), ports=', '.join(f'W{n}' for n in order),
    fill=' '.join(f"T[{n}] = {t['bits']}'h{v:x};" for n, v in enumerate(want)),
    direct=' '.join(f"check(W{n}, T[{n}], 100 + {n});" for n in range(CFG['entries']))))
  d = run / 'sim'
  d.mkdir(exist_ok=True)
  v, exe = d / f'{t["name"]}.v', d / f'{t["name"]}.vvp'
  v.write_text(text + '\n' + bench)
  std = CFG['std28_lib']
  pp = subprocess.run(['iverilog', '-g2012', '-s', 'lut_tb', '-o', str(exe), '-I', str(VP / 'ver_lib'), '-I', std,
                       '-I', str(VP), '-y', str(VP / 'ver_lib'), '-y', std, str(v)], capture_output=True, text=True)
  if pp.returncode:
    return False, 'iverilog: ' + pp.stderr[:1500]
  out = subprocess.run(['vvp', str(exe)], capture_output=True, text=True, timeout=300).stdout
  return f'SEEN {48 + CFG["entries"]} BAD 0' in out, out.strip()[-1500:]


def main():
  run, ok = Path(sys.argv[1]).resolve(), True

  def report(good, what):
    nonlocal ok
    ok &= good
    print(setTmplt(CFG['messages']['passed' if good else 'failed'], dict(what=what)), flush=True)

  for p in sys.argv[2:]:
    t = yaml.safe_load(Path(p).read_text())
    want = [int(s, 16) for s in Path(t['source']).read_text().split()]
    got = spice_values(netlist(run, t['coeffs_cell'], CFG['names']['coeffs_lib'], 'spice'), t['coeffs_cell'], t['bits'])
    same = sum(g == w for g, w in zip(got, want))
    report(got == want, f'{t["coeffs_cell"]} spice: {same} of {len(want)} words equal {t["source"]}')
    good, out = simulate(run, t, want)
    report(good, f'{t["look_up_cell"]} iVerilog: {out}')
  return 0 if ok else 1


if __name__ == '__main__':
  sys.exit(main())
