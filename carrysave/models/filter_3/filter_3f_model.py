"""FILTER_3F, bit-accurate: FILTER_3E (dsp/filter_3e.yml) with each coefficient k = c/2 made by a multiplier
(designer, 2026-12-06; plan ~/.claude/plans/look-at-km-lib-sch-filter-3e-s-golden-platypus-of-ec647548-df5d-4fab-a15f-bcfb385fb6ec.md).

  vy models/filter_3/filter_3f_model.py [--no-plot]        (CarrySave root; settings and texts in filter_3f_model.yaml)

All coefficients equal c, so each signal is multiplied once (4 multipliers, table D[j] = j*C of KM_COEFF_GEN6, C = c*2^19):
  PX = k*X, P1 = k*R1, P3 = k*R3, P4 = k*R4
  R1 <- R1 + PX - P3;  C = R2 + P1 - P3, R2 <- C;  R3 <- C + PX;  R4 <- R4 + P3 - P4
Each sum is exact in carry-save form (CSA rows, then one CLA), mod 2^width. Variants (decision D2):
  M3: KM_CS_MULT3, SIG = R[23:4]: P = C*SIG/2^16 - (0..3) = k*R at the 24-bit scale (models/ldi_resonator/ldi_rsntr3_model.py
      Model.prod); 24-bit sums.
  M4: KM_CS_MULT4, SIG = R[23:0]: P = 16*k*R - (0..5) at scale 2^4, 28 bits (models/ldi_resonator/ldi_rsntr4_model.py
      mult24, g = 4); 28-bit sums with the registers as {R, 4'b0}; each register loads its CLA's bits [27:4] (floor).
OUT = R4, recorded each cycle before the registers load (as dsp_sim.py), normalized to a unit impulse.
"""
import argparse, math, sys
from pathlib import Path
from string import Template
import numpy as np
import yaml

ROOT = Path(__file__).resolve().parent.parent.parent      # models/filter_3/ -> CarrySave root
sys.path[:0] = [str(ROOT / 'lib'), str(ROOT / 'models' / 'ldi_resonator')]
from arch_netlist import Struct                           # noqa: E402
from ldi_rsntr3_model import Model                        # noqa: E402
from ldi_rsntr4_model import mult24, table                # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())
T = CFG['text']
SIM = Path(CFG['paths']['simlib'])
sx = lambda x, b: ((x + (1 << (b - 1))) & ((1 << b) - 1)) - (1 << (b - 1))
M20, M24 = (1 << 20) - 1, (1 << 24) - 1


def products(name, e, g):
  """The product function of variant name, signed, at its scale."""
  if name == 'M3':
    return lambda r: sx(Model.prod(e, r >> 4), 24)
  return lambda r: mult24(e, r, g)


def run(name, C, n, x0, g):
  """Impulse response of variant name ('M3', 'M4' or 'float'): R4 per cycle / x0."""
  return np.array(run_seq(name, C, [x0] + [0] * (n - 1), g), dtype=float) / x0


def run_seq(name, C, xs, g):
  """OUT = R4 of each cycle (before the registers load) for the input sequence xs, from all registers 0."""
  if name == 'float':
    k = CFG['k_float']
    P, W, sh = (lambda r: k * r), None, 0
  else:
    P = products(name, table(C), g)
    sh = 0 if name == 'M3' else g
    W = 24 + sh
  fit = (lambda v: v) if W is None else (lambda v: sx(v, W))
  load = (lambda v: v) if W is None else (lambda v: sx(v >> sh, 24))
  R1 = R2 = R3 = R4 = 0
  h = []
  for X in xs:
    h.append(R4)
    PX, P1, P3, P4 = P(X), P(R1), P(R3), P(R4)
    up = (lambda R: R) if W is None else (lambda R: R << sh)
    cf = fit(up(R2) + P1 - P3)                  # C, full width (carry-save, then CLA)
    R1, R2, R3, R4 = (load(fit(up(R1) + PX - P3)), load(cf), load(fit(cf + PX)), load(fit(up(R4) + P3 - P4)))
  return h


def spot_check(C, n, g, seed=11):
  """n random products of each multiplier against Struct of its cell: mismatches per cell."""
  import random
  random.seed(seed)
  e = table(C)
  D = sum((v & M24) << (24 * j) for j, v in enumerate(e))
  out = {}
  for name, key, bits, mask in (('M3', 'mult3', 20, M20), ('M4', 'mult4', 24, M24)):
    m, P = Struct(SIM / CFG['paths'][key]), products(name, e, g)
    xs = [random.randrange(-(1 << 23), 1 << 23) for _ in range(n)]
    sig = [(x >> 4) & mask if name == 'M3' else x & mask for x in xs]
    w = 24 if name == 'M3' else 24 + g
    res = m.step_many([{'SIG': s, 'D': D} for s in sig])
    out[name] = sum(sx(r['S'] + r['C'], w) != P(x) for x, r in zip(xs, res))
    print(setTmplt(T['spot'], dict(name=name, n=n, file=CFG['paths'][key], bad=out[name])))
  return out


def main():
  ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
  ap.add_argument('--no-plot', action='store_true')
  a = ap.parse_args()
  C, n, x0, g = CFG['coef'], CFG['cycles'], CFG['impulse'], CFG['guard']
  lsb = 2**20
  print(setTmplt(T['head'], dict(impulse=x0, cycles=n, coef=C, k=CFG['k_float'])))
  spot_check(C, CFG['spot_check'], g)
  hf = run('float', C, n, x0, g)
  ref3e = np.loadtxt(ROOT / CFG['paths']['filter_3e'])[:n]
  odir = ROOT / CFG['paths']['out_dir']
  odir.mkdir(parents=True, exist_ok=True)
  db = lambda h: 20 * math.log10(h.sum())
  print(setTmplt(T['floatrow'], dict(dc=f'{db(hf):+.3f}', k=CFG['k_float'])))
  files, curves = [], {}
  for name in ('M3', 'M4'):
    h = run(name, C, n, x0, g)
    curves[name] = h
    nd = int(np.sum(np.round(h * lsb) != np.round(ref3e * lsb)))
    print(setTmplt(T['row'], dict(name=name, dc=f'{db(h):+.3f}', err=f'{np.max(np.abs(h - hf)) * lsb:.2f}',
                                  tail=f'{h[-1] * lsb:+.0f}', ndiff=nd, cycles=n)))
    f = odir / f'filter_3f_{name.lower()}_impulse.txt'
    np.savetxt(f, h); files.append(str(f))
  curves['FILTER_3E'] = ref3e
  print(setTmplt(T['row'], dict(name='3E', dc=f'{db(ref3e):+.3f}', err=f'{np.max(np.abs(ref3e - hf)) * lsb:.2f}',
                                tail=f'{ref3e[-1] * lsb:+.0f}', ndiff=0, cycles=n)))
  f = odir / 'filter_3f_float_impulse.txt'
  np.savetxt(f, hf); files.append(str(f))
  if not a.no_plot:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(9, 5))
    for name, h in curves.items():
      ax.plot((h - hf) * lsb, label=name)
    ax.set(title=T['plot_title'], xlabel=T['plot_x'], ylabel=T['plot_y'])
    ax.grid(True); ax.legend()
    p = odir / 'filter_3f_error.png'
    fig.savefig(p, dpi=110); files.append(str(p))
  print(setTmplt(T['files'], dict(files=', '.join(files))))


if __name__ == '__main__':
  main()
