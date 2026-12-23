"""Bit-accurate simulation of a DSP block described by a YAML architecture file (dsp/*.yml).

Run from the project root:
    vy dsp_sim.py dsp/filter_3e.yml
Writes the impulse response (one column, normalized to the impulse) to <out_dir>/<name>_impulse.txt
and the float reference to <out_dir>/<name>_impulse_float.txt; analyze with
    vy lib/anal_functs.py out/filter_3e_impulse.txt
"""
import os, sys, argparse
from pathlib import Path
from string import Template
import yaml

lib_dir = os.getcwd() + "/lib/"
if lib_dir not in sys.path:
  sys.path.insert(0, lib_dir)
import TwosCmpltLib as tc
from TwosCmpltLib import TwoCmplt

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
LINE = "$val\n"
REPORT = """$name: $cycles cycles, impulse $impulse
  sum of h (DC gain): bit-accurate $dc_bit, float $dc_flt
  max |bit-accurate - float|: $maxerr LSB (of the impulse)
  wrote $f_bit
        $f_flt
"""

class Block:
  def __init__(self, arch):
    self.arch = arch
    self.W = arch['block']['width']
    self.cells = arch['cells']
    self.coeffs = arch['coeffs']
    self.ops = arch['operations']
    self.regs = arch['registers']
    self.inputs = [i['name'] for i in arch['inputs']]

  def init(self, flt=False):
    """INIT: every register takes its init_value."""
    self.q = {r: (float(v['init_value']) if flt else TwoCmplt(v['init_value'], self.W, signed=True))
              for r, v in self.regs.items()}

  def step(self, xin, flt=False):
    """One clock: evaluate every operation from the register outputs, then load all registers."""
    nets = dict(self.q)
    nets.update(xin)
    for op in self.ops:
      kind = op['op']
      if kind == 'coef':
        k = self.coeffs[op['coeff']]
        v = nets[op['in']]
        nets[op['out']] = v * k['value'] if flt else v >> k['shift']
      elif kind == 'csa':
        args = [nets[n] for n in op['plus'] + op['minus']]
        if flt:
          nets[op['out'][0]] = sum(nets[n] for n in op['plus']) - sum(nets[n] for n in op['minus'])
          nets[op['out'][1]] = 0.0
        else:
          fn = getattr(tc, self.cells[op['cell']]['py'])
          nets[op['out'][0]], nets[op['out'][1]] = fn(*args)
      elif kind == 'cpa':
        a, b = (nets[n] for n in op['in'])
        nets[op['out']] = a + b if flt else TwoCmplt(int(a) + int(b), self.W, signed=True)
      else:
        raise ValueError(f"Error: unknown op {kind!r} in {op['name']}")
    self.q = {r: nets[v['d']] for r, v in self.regs.items()}   # all registers load at once
    return nets

  def impulse(self, cycles, amp, flt=False):
    self.init(flt)
    out = self.arch['outputs'][0]['from']
    h = []
    for n in range(cycles):
      x = amp if n == 0 else 0
      xin = {self.inputs[0]: float(x) if flt else TwoCmplt(x, self.W, signed=True)}
      h.append(float(self.q[out]) if flt else int(self.q[out]))   # output before the clock edge
      self.step(xin, flt)
    return h

def write_col(fn, vals):
  with open(fn, 'w') as f:
    f.write(''.join(setTmplt(LINE, {'val': repr(v)}) for v in vals))

def main():
  ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
  ap.add_argument('arch', help='architecture YAML, e.g. dsp/filter_3e.yml')
  args = ap.parse_args()
  arch = yaml.safe_load(open(args.arch))
  sim = arch['sim']
  blk = Block(arch)
  amp, N = sim['impulse'], sim['cycles']
  hb = [v / amp for v in blk.impulse(N, amp)]
  hf = [v / amp for v in blk.impulse(N, float(amp), flt=True)]
  Path(sim['out_dir']).mkdir(exist_ok=True)
  name = arch['block']['name'].lower()
  f_bit = f"{sim['out_dir']}/{name}_impulse.txt"
  f_flt = f"{sim['out_dir']}/{name}_impulse_float.txt"
  write_col(f_bit, hb)
  write_col(f_flt, hf)
  print(setTmplt(REPORT, dict(name=arch['block']['name'], cycles=N, impulse=amp,
        dc_bit=f"{sum(hb):.6f}", dc_flt=f"{sum(hf):.6f}",
        maxerr=f"{max(abs(a - b) for a, b in zip(hb, hf)) * amp:.2f}", f_bit=f_bit, f_flt=f_flt)))

if __name__ == '__main__':
  main()
