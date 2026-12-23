"""Amplitude of the LDI resonator LDI_RSNTR1 over its whole orbit (docs/procedures/flow.md 3.7, TST_LDI_RSNTR1).

  vy tools/ldi_amplitude.py [--cell CELL.yml] [--check N] [--max M]     (run from the CarrySave root)

The cell (default SIMLIB/dsp/cmplx/ldi_rsntr1.yml) updates, on each falling CLK edge,
  w  <- bits [22:3] of P(~v1) + 8*w,   v1 <- bits [22:3] of P(w) + 8*v1,
where P(x) = S + C (mod 2^24) of KM_CS_MULT3 with SIG = x and the table D[j] = j*K, i.e. K*x/2^16 - (0..3).
P is taken from Struct (lib/arch_netlist.py) of SIMLIB/dsp/km_signed/km_cs_mult3.yml, once per input value.
Step 1: this map against Struct of the whole cell for N periods after INIT (default 3,000): must be 0 differences.
Step 2: the map from the start state (the bench's fixed O0_ST, O1_ST) until the state returns to it.
Each update adds a function of the other state only, so the map is one-to-one on the finite 20-bit states and
the orbit is a cycle: once it closes, the range found holds forever. Amplitude: sqrt(Q), Q = v1^2 + w^2 - k*v1*w
with k = K/2^19, which the exact (unrounded) LDI map keeps constant. Texts: tools/ldi_amplitude.yaml.
"""
import argparse, math, sys, time
from pathlib import Path
from string import Template
import yaml

sys.path.insert(0, str(Path.cwd() / 'lib'))
from arch_netlist import Struct   # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
M20, M24 = (1 << 20) - 1, (1 << 24) - 1
sx20 = lambda x: (x & M20) - (1 << 20) if (x >> 19) & 1 else x & M20


def main():
  cfg = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())
  T, nm = cfg['text'], cfg['nets']
  ap = argparse.ArgumentParser(description='LDI_RSNTR1 amplitude over its whole orbit')
  ap.add_argument('--cell', default=cfg['cell'])
  ap.add_argument('--mult', default=cfg['mult'])
  ap.add_argument('--check', type=int, default=3000, help='periods compared with Struct (step 1)')
  ap.add_argument('--max', type=int, default=30_000_000, help='longest orbit searched (step 2)')
  a = ap.parse_args()

  s = Struct(a.cell)
  b = s.y['bench']
  fx, pre = b['fixed'], b['preamble']
  K, V0, W0 = fx[nm['K']], fx[nm['v1_st']], fx[nm['w_st']]
  k = K / 2**19
  Q = lambda v, w: v * v + w * w - k * v * w
  q0 = Q(V0, W0) ** .5
  print(setTmplt(T['start'], dict(K=K, k=f'{k:.6f}', v0=V0, w0=W0, q0=f'{q0:.1f}')))

  m = Struct(a.mult)
  D = sum(((j * K) & M24) << (24 * j) for j in range(16))
  cache = {}

  def P(x):
    if x not in cache:
      r, _ = m.step({'SIG': x & M20, 'D': D}, {})
      cache[x] = (r['S'] + r['C']) & M24
    return cache[x]

  def step(v, w):
    w = sx20(((P(-v - 1) + 8 * w) & M24) >> 3)
    return sx20(((P(w) + 8 * v) & M24) >> 3), w

  # step 1: the map against Struct of the whole cell (period 0: init pins; then the preamble; then free running)
  res = s.run_cycles([{**fx, b['init']: 1}] + [{**fx, **p} for p in pre] + [dict(fx) for _ in range(a.check)])
  st = [(s.signed(r, nm['v1']), s.signed(r, nm['w'])) for r in res][len(pre) + 1:]
  v, w, bad = V0, W0, 0
  for i, x in enumerate(st):
    if x != (v, w) and not bad:
      print(setTmplt(T['first'], dict(i=i, got=x, exp=(v, w))))
    bad += x != (v, w)
    v, w = step(v, w)
  print(setTmplt(T['check'], dict(n=len(st), bad=bad)), flush=True)
  if bad:
    sys.exit(1)

  # step 2: the whole orbit
  t0, v, w, n, mv, mw = time.time(), V0, W0, 0, abs(V0), abs(W0)
  qlo = qhi = Q(V0, W0)
  while True:
    v, w = step(v, w)
    n += 1
    mv, mw = max(mv, abs(v)), max(mw, abs(w))
    q = Q(v, w)
    qlo, qhi = min(qlo, q), max(qhi, q)
    if n % 500_000 == 0:
      print(setTmplt(T['progress'], dict(n=n, t=f'{time.time() - t0:.0f}', np=len(cache),
                                         qlo=f'{qlo**.5:.1f}', qhi=f'{qhi**.5:.1f}')), flush=True)
    if (v, w) == (V0, W0) or n >= a.max:
      break
  closed = (v, w) == (V0, W0)
  per = math.pi / math.asin(k / 2)            # periods per cycle: cos(w0) = 1 - k^2/2, i.e. sin(w0/2) = k/2
  print(setTmplt(T['closed' if closed else 'open'], dict(n=n, cyc=f'{n / per:.0f}', per=f'{per:.2f}')))
  print(setTmplt(T['range'], dict(mv=mv, mw=mw, qlo=f'{qlo**.5:.1f}', qhi=f'{qhi**.5:.1f}', q0=f'{q0:.1f}',
                                  plo=f'{100 * (qlo**.5 / q0 - 1):.3f}', phi=f'{100 * (qhi**.5 / q0 - 1):.3f}')))
  sys.exit(0 if closed else 1)


if __name__ == '__main__':
  main()
