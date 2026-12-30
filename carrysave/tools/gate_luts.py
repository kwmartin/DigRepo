"""A logic gate's truth table from its own Verilog module, for the `lut` model of lib/arch_netlist.py.

  vy tools/gate_luts.py MODULE [MODULE ...] [--force]     (CarrySave root)

iVerilog runs the module, found as iVerilog finds it in a bench (ver_lib first, then std28_lib; settings in
tools/gate_luts.yaml), over all 2^n combinations of its inputs. Inputs and outputs are the pins of the gate's
symbol (std28_lib .sym with MODEL=MODULE), in symbol order, supplies left out; VDD = 1, VSS = 0. The input
index is sum(bit of input j << j); each output's table is an int whose bit `index` is the output's value.
An output that is x or z for any combination is refused, and so is a clocked module (not a plain logic gate).

Results are cached in lib/gate_luts.yaml, each with the SHA-256 of the module's source file, and recomputed
when the source changes (or with --force). Used by tools/port_bench.py; plan
~/.claude/plans/port-bench-iverilog-to-struct.md.
"""
import argparse, hashlib, re, subprocess, sys, tempfile
from pathlib import Path
from string import Template

import yaml

sys.path.insert(0, str(Path.cwd() / 'lib'))
sys.path.insert(0, str(Path.cwd() / 'tools'))
from arch_netlist import STD28, SUPPLY, parse_sym, pinkey   # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
from copy_folders import load_cfg            # noqa: E402
CFG = load_cfg(Path(__file__).with_suffix('.yaml'))


def module_source(module):
  """The file iVerilog takes MODULE from: ydirs/MODULE.v first, then the library files."""
  for d in CFG['ydirs']:
    f = Path(d) / f'{module}.v'
    if f.exists(): return f
  for f in CFG['libfiles']:
    if re.search(rf'^\s*module\s+{module}\b', Path(f).read_text(errors='replace'), re.M): return Path(f)
  return None


def sym_pins(module):
  """[(pin, dir)] of the gate's symbol, supplies left out; None if no symbol names MODULE."""
  from v2struct import sym_index
  rel = sym_index().get(module)
  if rel is None: return None
  pins = []
  for p in parse_sym(STD28 / rel):
    k, wd = pinkey(p['name'])
    if k == SUPPLY or k in ('VDD', 'VSS'): continue
    if wd != 1: raise ValueError(f'{module}: pin {k} is {wd} bits; a gate has 1-bit pins')
    pins.append((k, p['dir']))
  return pins


def truth_table(module):
  """{'inputs': [...], 'table': {out: int}, 'source': path, 'sha256': ...} by an exhaustive iVerilog run."""
  src = module_source(module)
  if src is None: raise ValueError(f'{module}: no Verilog source found')
  body = re.search(rf'^\s*module\s+{module}\b.*?^\s*endmodule', re.sub(r'//.*', '', src.read_text(errors='replace')), re.S | re.M)
  if body and re.search(r'\b(posedge|negedge)\b', body[0]):    # DG_RG_3X1 got the table QP = 0, 2026-12-30
    raise ValueError(f'{module}: clocked (posedge/negedge in its Verilog), not a gate')
  pins = sym_pins(module)
  if pins is None: raise ValueError(f'{module}: no symbol with MODEL={module}')
  ins = [k for k, d in pins if d == 'in']
  outs = [k for k, d in pins if d == 'out']
  n = len(ins)
  if not outs or n > CFG['max_inputs']: raise ValueError(f'{module}: {n} inputs, {len(outs)} outputs: not a gate')
  conns = [f'.{k}(x[{j}])' for j, k in enumerate(ins)] + [f'.{o}(o_{o})' for o in outs]
  text = src.read_text(errors='replace')
  hdr = re.search(rf'module\s+{module}\b.*?\((.*?)\)\s*;', text, re.S)
  ports = re.sub(r'\s', '', hdr[1]).split(',') if hdr else []
  conns += [f'.{s}(1\'b{1 if s == "VDD" else 0})' for s in ('VDD', 'VSS') if s in ports]
  tb = setTmplt(CFG['tb'], dict(nm1=max(n - 1, 0), module=module, ncomb=1 << n, settle=CFG['settle_ps'],
                                wires=' '.join(f'wire o_{o};' for o in outs), conns=', '.join(conns),
                                fmt=' '.join('%b' for _ in outs), show=', '.join(f'o_{o}' for o in outs)))
  with tempfile.TemporaryDirectory() as td:
    tbf = Path(td) / 'tb.v'; tbf.write_text(tb)
    cmd = ['iverilog', '-o', str(Path(td) / 'tb.vvp')]
    for d in CFG['incdirs']: cmd += ['-I', d]
    for d in CFG['ydirs']: cmd += ['-y', d]
    for f in CFG['libfiles']: cmd += ['-l', f]
    r = subprocess.run(cmd + [str(tbf)], capture_output=True, text=True)
    if r.returncode: raise ValueError(f'{module}: iverilog failed:\n{r.stderr.strip()}')
    r = subprocess.run(['vvp', '-n', str(Path(td) / 'tb.vvp')], capture_output=True, text=True)
  table = {o: 0 for o in outs}
  seen = 0
  for line in r.stdout.splitlines():
    f = line.split()
    if not f or f[0] != 'LUT': continue
    idx = int(f[1]); seen += 1
    for o, v in zip(outs, f[2:]):
      if v not in ('0', '1'): raise ValueError(f'{module}: output {o} is {v} for input index {idx}')
      table[o] |= int(v) << idx
  if seen != 1 << n: raise ValueError(f'{module}: {seen} of {1 << n} combinations read')
  return {'inputs': ins, 'table': table, 'source': str(src),
          'sha256': hashlib.sha256(src.read_bytes()).hexdigest()}


def lookup(module, force=False):
  """The cached truth table of MODULE, recomputed when its source changed."""
  cache_f = Path.cwd() / CFG['cache']
  cache = yaml.safe_load(cache_f.read_text()) if cache_f.exists() else {}
  e = cache.get(module)
  src = module_source(module)
  if force or not e or src is None or e['sha256'] != hashlib.sha256(src.read_bytes()).hexdigest():
    e = truth_table(module)
    cache[module] = e
    cache_f.write_text('# Truth tables of logic gates for the lut model (lib/arch_netlist.py), written by\n'
                       '# tools/gate_luts.py from each gate\'s own Verilog module; do not edit.\n'
                       + yaml.safe_dump(dict(sorted(cache.items())), sort_keys=False))
  return e


def main():
  ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
  ap.add_argument('modules', nargs='+'); ap.add_argument('--force', action='store_true')
  a = ap.parse_args()
  for m in a.modules:
    e = lookup(m, a.force)
    print(m, 'inputs', e['inputs'], {o: f'{t:#x}' for o, t in e['table'].items()})


if __name__ == '__main__':
  main()
