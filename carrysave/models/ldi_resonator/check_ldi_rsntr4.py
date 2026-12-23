"""Struct of LDI_RSNTR4 (SIMLIB/dsp/cmplx/ldi_rsntr4.yml, its bench stimulus) against ldi_rsntr4_model.py v2g(K, C, n, V, W, g = 4):
periods where (XR, XQ) differ. Usage (CarrySave root): vy models/ldi_resonator/check_ldi_rsntr4.py N  (N = 3000: 13 s)."""
import sys, time
sys.path[:0] = ['models/ldi_resonator', 'tools']
import ldi_rsntr4_model as V
L = V.L
t0 = time.time()
s = L.Struct(L.SIM / 'dsp/cmplx/ldi_rsntr4.yml')
b = s.y['bench']; fx = dict(b['fixed']); pre = b['preamble']; n = int(sys.argv[1])
res = s.run_cycles([{**fx, b['init']: 1}] + [{**fx, **p} for p in pre] + [dict(fx) for _ in range(n)])
got = [(s.signed(r, 'XR'), s.signed(r, 'XQ')) for r in res][len(pre) + 1:]
XR, XQ, wr = V.v2g(fx['KCOEF'], fx['CCOEF'], len(got), V.sx(fx['O0_ST'], 24), V.sx(fx['O1_ST'], 24), 4)
bad = [i for i, g in enumerate(got) if i >= 1 and g != (int(XR[i]), int(XQ[i]))]
print('periods', len(got), 'differences', len(bad), 'first', bad[:5], 'wraps', wr, 'seconds', round(time.time() - t0, 1))
print('first 4 got', got[:4]); print('first 4 ref', list(zip(XR[:4].astype(int), XQ[:4].astype(int))))
