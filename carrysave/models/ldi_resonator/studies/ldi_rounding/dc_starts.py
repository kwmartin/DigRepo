"""Scratch: DC of XR, XQ over five start states, for the cases with and without r65 (1,048,576 periods each)."""
import sys
import numpy as np
sys.path.insert(0, 'tools'); sys.path.insert(0, 'models/ldi_resonator'); sys.path.insert(0, 'lib')
import ldi_rsntr3_model as L
N = 1 << 20
cases = {c['name']: c for c in L.CFG['cases']}
starts = [(262144, 0), (262000, 120), (261000, 5000), (250000, -7000), (200000, 0)]
for name in ('none', 'none_r65', 'loop_half_gain', 'half_gain_r65'):
  cs = cases[name]; K, KF, C, CF, F = L.coefficients(cs); r = cs.get('round') or [0, 0]
  m = L.Model(L.Tables(K, KF), L.Tables(C, CF), r[0], r[1])
  dc = []
  for v, w in starts:
    V, W, XR, XQ = m.run(N + 2, v, w, 18)
    dc.append((XR[2:].mean(), XQ[2:].mean(), V[2:].mean(), W[2:].mean()))
  d = np.array(dc)
  print(f'{name:15s} XR {np.round(d[:, 0], 2)}  XQ {np.round(d[:, 1], 2)}  |DC| {np.round(np.hypot(d[:, 0], d[:, 1]), 2)}  centre v1 {np.round(d[:, 2], 2)} w {np.round(d[:, 3], 2)}')
