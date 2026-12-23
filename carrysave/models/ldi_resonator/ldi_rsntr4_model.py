"""LDI resonator with 24-bit loop registers and the existing 20-bit multiplier: variant V1 (designer, 2026-12-03).

Bit-exact integer models of two cells, each with KM_CS_MULT3's product P(x) = S + C mod 2^24 (models/ldi_resonator/ldi_rsntr3_model.py
Model.prod: K*x/2^16 minus its truncation 0..3, x = the 20-bit SIG) and tables D[j] = j*K of KM_COEFF_GEN6:
  cell20 (LDI_RSNTR3, the validation): R1, R2 load VS[22:3], WS[22:3]:
      WS = P_K(~v1) + 8w,  w' = WS[22:3];  VS = P_K(w') + 8v1,  v1' = VS[22:3]
      XR = (WS/2 + 4w)[22:3] (ADDZ),  XQ = P_C(v1)[22:3]                         (outputs in output units)
  V1 (LDI_RSNTR4 to be): state V, W = 24-bit, 3 bits below the output unit; R1, R2 load VS[23:0], WS[23:0] whole:
      WS = P_K(~V[22:3]) + W, W' = WS;  VS = P_K(W'[22:3]) + V, V' = VS
      XR = floor((WS + W)/2) (ADDZ),  XQ = P_C(V[22:3])                         (24-bit, units of 1/8 output unit)
XR, XQ are registered (one period behind). 20-bit coefficients: K = round(2 sin(pi/P) 2^19) (pP) or round(K28/256)
(models/ldi_resonator/ldi_rsntr3_model.yaml cases, no dither, no rounding constants); C = round(sqrt(1 - k^2/4) 2^19), k = K/2^19.
Spectra by ldi_reference_bbit.measure (largest spur, SFDR, remainder in dB re 1 output unit^2). V1 is measured twice:
outputs truncated to 20 bits (floor(X/8), like for like with ldi_allwidth B = 24) and its whole 24-bit outputs (X/8).

  vy models/ldi_resonator/ldi_rsntr4_model.py            (CarrySave root; about 1 min; records out/ldi_v1/, not in git)
  vy models/ldi_resonator/ldi_rsntr4_model.py --diag     (cause: V1 with floor products / 24-bit SIG / 24-bit coefficient)
  vy models/ldi_resonator/ldi_rsntr4_model.py --f4       (V1 with 4 fraction bits: KCOEF = round(k 2^20), SIG = state[23:4])
  vy models/ldi_resonator/ldi_rsntr4_model.py --f4 --wide   (V2F4: as --f4 with a 24-bit SIG multiplier, one floor at the end)
  vy models/ldi_resonator/ldi_rsntr4_model.py --mult     (the 24-bit-SIG multiplier, every CSA 24 + g bits, g = guard_bits)
  vy models/ldi_resonator/ldi_rsntr4_model.py --sweep    (g = sweep.g against B = 24 at sweep.count frequencies)
"""
import math, sys
from pathlib import Path
from string import Template
import numpy as np
import yaml
sys.path.insert(0, 'tools'); sys.path.insert(0, 'models/ldi_resonator')
import ldi_rsntr3_model as L
import ldi_reference_bbit as A

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())
T = {**CFG['text'], **CFG['text2']}
M24 = (1 << 24) - 1
sx = lambda x, b: ((x + (1 << (b - 1))) & ((1 << b) - 1)) - (1 << (b - 1))
prod = L.Model.prod


def table(K):
  return [sx(j * K, 24) for j in range(16)]


def coefs(name):
  if name[0] == 'p':
    K = round(2 * math.sin(math.pi / int(name[1:])) * 2**19)
  else:
    K = round(A.coef(name, 28) / 256)
  return K, round(math.sqrt(1 - (K / 2**19)**2 / 4) * 2**19)


def cell20(K, C, n, v, w):
  ek, ec = table(K), table(C)
  XR, XQ, xr, xq = np.empty(n), np.empty(n), 0, 0
  for i in range(n):
    XR[i], XQ[i] = xr, xq
    ws = (prod(ek, -v - 1) + 8 * w) & M24
    w2 = sx(ws >> 3, 20)
    xr = sx((((ws >> 1) & 0x7FFFFF) + ((4 * w) & 0x7FFFFF)) >> 3, 20)
    xq = sx(prod(ec, v) >> 3, 20)
    v = sx(((prod(ek, w2) + 8 * v) & M24) >> 3, 20)
    w = w2
  return XR, XQ


def v1(K, C, n, V, W):
  ek, ec = table(K), table(C)
  XR, XQ, xr, xq = np.empty(n), np.empty(n), 0, 0
  for i in range(n):
    XR[i], XQ[i] = xr, xq
    W2 = sx(prod(ek, -(V >> 3) - 1) + W, 24)
    xr = sx(W2 + W, 24) >> 1
    xq = sx(prod(ec, V >> 3), 24)
    V = sx(prod(ek, W2 >> 3) + V, 24)
    W = W2
  return XR, XQ


def vgen(n, V, W, pk, pc):
  """V1's loop with product functions pk, pc of the 24-bit state (units of 1/8 output unit): diagnostic variants."""
  XR, XQ, xr, xq = np.empty(n), np.empty(n), 0, 0
  for i in range(n):
    XR[i], XQ[i] = xr, xq
    W2 = sx(pk(-V - 1) + W, 24)
    xr = sx(W2 + W, 24) >> 1
    xq = sx(pc(V), 24)
    V = sx(pk(W2) + V, 24)
    W = W2
  return XR, XQ


def diag_variants(name, K, C):
  """One change at a time from V1, and all three. Products floor where no cell exists (24-bit SIG or coefficient).
  ~V[22:3] = (-V-1) >> 3 = (~V) >> 3, so every product takes the state's ~V or V as its argument."""
  ek, ec = table(K), table(C)
  if name[0] == 'p':
    K24 = round(2 * math.sin(math.pi / int(name[1:])) * 2**23)
  else:
    K24 = round(A.coef(name, 28) / 16)
  C24 = round(math.sqrt(1 - (K24 / 2**23)**2 / 4) * 2**23)
  return {
    'V1 (KM_CS_MULT3)        ': (lambda x: prod(ek, x >> 3), lambda x: prod(ec, x >> 3)),
    'a floor product         ': (lambda x: (K * (x >> 3)) >> 16, lambda x: (C * (x >> 3)) >> 16),
    'b 24-bit input (floor)  ': (lambda x: (K * x) >> 19, lambda x: (C * x) >> 19),
    'c 24-bit coef (floor)   ': (lambda x: (K24 * (x >> 3)) >> 20, lambda x: (C24 * (x >> 3)) >> 20),
    'd b + c (floor)         ': (lambda x: (K24 * x) >> 23, lambda x: (C24 * x) >> 23),
  }, K24


def diag():
  n, sk, st = CFG['n'] + CFG['skip'], CFG['skip'], CFG['start']
  for name in CFG['cases']:
    K, C = coefs(name)
    vs, K24 = diag_variants(name, K, C)
    for model, (pk, pc) in vs.items():
      k = (K24 / 2**23) if model[0] in 'cd' else K / 2**19
      F0 = math.asin(k / 2) / math.pi
      YR, YQ = vgen(n, st['v1'] * 8, st['w'] * 8, pk, pc)
      m = A.measure((np.floor(YR / 8) + 1j * np.floor(YQ / 8))[sk:], F0)
      print(setTmplt(T['diag'], dict(case=f'{name:14s}', model=model, b24=CFG['b24_spur'][name], **m)), flush=True)


def v1f4(K4, C, n, V, W, wide=False):
  """V1 with 4 fraction bits (designer, 2026-12-03): state V, W in units of 1/16 output unit (24-bit registers);
  KCOEF = K4 = round(k 2^20) (k > 0 and k < 0.5: COEFF[19] = 0, so KM_COEFF_GEN6 as it is), SIG = state[23:4], so
  KM_CS_MULT3's product K4*SIG/2^16 - (0..3) is in 1/16 units. XR = (WS + W)/2 exact (25-bit sum, then halved),
  XQ = P_C(V[23:4]) * 2 (C at 2^19: product in 1/8 units). Returns XR, XQ (1/16 units) and the wrap count."""
  # wide: the multiplier to be designed (KM_CS_MULT4?): 24-bit SIG = the whole state, one floor at the end:
  #   P = floor(K4*x/2^20) (1/16 units), XQ = floor(C*V/2^19) (1/16 units).
  ek, ec = table(K4), table(C)
  if wide:
    pk, pc = (lambda x: (K4 * x) >> 20), (lambda x: (C * x) >> 19)
  else:
    pk, pc = (lambda x: sx(prod(ek, x >> 4), 24)), (lambda x: sx(prod(ec, x >> 4), 24) * 2)
  XR, XQ, xr, xq, wr = np.empty(n), np.empty(n), 0, 0, 0
  for i in range(n):
    XR[i], XQ[i] = xr, xq
    a = pk(-V - 1) + W; W2 = sx(a, 24); wr += a != W2
    xr = (W2 + W) >> 1; wr += xr != sx(xr, 24)
    xq = pc(V)
    b = pk(W2) + V; V2 = sx(b, 24); wr += b != V2
    V, W = V2, W2
  return XR, XQ, wr


def f4(wide=False):
  tag = 'V2F4' if wide else 'V1F4'
  n, sk, st = CFG['n'] + CFG['skip'], CFG['skip'], CFG['start']
  verdicts = []
  for name in CFG['cases']:
    K4 = (round(2 * math.sin(math.pi / int(name[1:])) * 2**20) if name[0] == 'p' else round(A.coef(name, 28) / 128))
    assert 0 < K4 < 2**19 and 15 * K4 < 2**23
    k = K4 / 2**20; C = round(math.sqrt(1 - k**2 / 4) * 2**19); F0 = math.asin(k / 2) / math.pi
    YR, YQ, wr = v1f4(K4, C, n, st['v1'] * 16, st['w'] * 16, wide)
    np.savetxt(L.ROOT / 'out/ldi_v1' / f'{name}_{tag}_X.txt', np.column_stack([YR[sk:], YQ[sk:]]), fmt='%d')
    for model, z in {tag + ' trunc20': np.floor(YR / 16) + 1j * np.floor(YQ / 16), tag + ' 24-bit ': (YR + 1j * YQ) / 16}.items():
      m = A.measure(z[sk:], F0)
      print(setTmplt(T['f4row'], dict(case=f'{name:14s}', K=K4, C=C, P=f'{1 / F0:.4f}', model=model, wr=wr, **m)), flush=True)
      if model.endswith('trunc20'):
        b = CFG['b24_spur'][name]; d = float(m['spur']) - b
        verdicts.append(setTmplt(T['f4verdict'], dict(case=name, tag=tag, v1=m['spur'], b24=b, diff=f'{d:+.1f}',
                                                      ok='pass' if d <= CFG['limit_db'] else 'FAIL')))
  print('\n'.join(verdicts))


def mult24(e, x, g):
  """The 24-bit-SIG multiplier to be designed (KM_CS_MULT3 extended by one nibble row; designer, 2026-12-03: every
  carry-save adder inside it is W = 24 + g bits wide). x = SIG (24-bit), e = KM_COEFF_GEN6 table D[j] = j*K (24-bit).
  Rows: nibble i of SIG (i = 0..5, weight 2^(4i)) selects D[nibble], scaled by 2^g and floored by 20 - 4i bits:
  row_i = floor(D*2^(g + 4i - 20)); the top nibble uses SIG[22:20] and subtracts D[8] = 8K when SIG[23] = 1 (as
  KM_CS_MULT3). The carry-save sum of the rows mod 2^W is exact, so S + C = sum of rows (mod 2^W): the product
  K*SIG/2^20 at scale 2^g, each of the 5 lower rows floored (truncation 0..5 units of 2^-g). Returns S + C, signed."""
  s = x & M24
  v = sum((e[(s >> (4 * i)) & 15] << g) >> (20 - 4 * i) for i in range(5)) + (e[(s >> 20) & 7] << g)
  if s >> 23:
    v -= e[8] << g
  return sx(v, 24 + g)


def v2g(K4, C, n, V, W, g):
  """LDI_RSNTR4 candidate: V2F4 with the multiplier mult24 of g guard bits; the parent adds the state at scale 2^g
  (CSA and CPA of 24 + g bits) and the register loads CPA[23+g:g] = W + floor((S + C)/2^g).
  XQ = CPA3[22+g:g-1] = floor(C*V/2^19) from the same multiplier (C at 2^19, needs g >= 1)."""
  ek, ec = table(K4), table(C)
  pk = lambda x: mult24(ek, x, g) >> g
  XR, XQ, xr, xq, wr = np.empty(n), np.empty(n), 0, 0, 0
  for i in range(n):
    XR[i], XQ[i] = xr, xq
    a = pk(-V - 1) + W; W2 = sx(a, 24); wr += a != W2
    xr = (W2 + W) >> 1
    xq = sx(mult24(ec, V, g) >> (g - 1), 24)
    b = pk(W2) + V; V2 = sx(b, 24); wr += b != V2
    V, W = V2, W2
  return XR, XQ, wr


def mult():
  import random
  random.seed(3)
  for _ in range(20000):                                     # with many guard bits, mult24 = the exact floor
    K = random.randrange(1, 2**19 // 15 * 15 // 15); x = random.randrange(-2**23, 2**23)
    assert mult24(table(K), x, 24) >> 24 == (K * x) >> 20
  n, sk, st = CFG['n'] + CFG['skip'], CFG['skip'], CFG['start']
  for g in CFG['guard_bits']:
    for name in CFG['cases']:
      K4 = (round(2 * math.sin(math.pi / int(name[1:])) * 2**20) if name[0] == 'p' else round(A.coef(name, 28) / 128))
      k = K4 / 2**20; C = round(math.sqrt(1 - k**2 / 4) * 2**19); F0 = math.asin(k / 2) / math.pi
      YR, YQ, wr = v2g(K4, C, n, st['v1'] * 16, st['w'] * 16, g)
      m = A.measure((np.floor(YR / 16) + 1j * np.floor(YQ / 16))[sk:], F0)
      print(setTmplt(T['grow'], dict(case=f'{name:14s}', g=g, W=24 + g, wr=wr, b24=CFG['b24_spur'][name], **m)), flush=True)


def sweep():
  """g = sweep.g against B = 24 (models/ldi_resonator/ldi_reference_bbit.py run) at sweep.count periods per cycle P,
  log-spaced from p_min to p_max; K4 = round(2 sin(pi/P) 2^20), K24 = round(2 sin(pi/P) 2^23)."""
  sw = CFG['sweep']; g = sw['g']
  n, sk, st = CFG['n'] + CFG['skip'], CFG['skip'], CFG['start']
  diffs = []
  for i in range(sw['count']):
    P = sw['p_min'] * (sw['p_max'] / sw['p_min'])**(i / (sw['count'] - 1))
    K4 = round(2 * math.sin(math.pi / P) * 2**20); K24 = round(2 * math.sin(math.pi / P) * 2**23)
    assert 0 < K4 < 2**19 and 15 * K4 < 2**23
    k = K4 / 2**20; C = round(math.sqrt(1 - k**2 / 4) * 2**19)
    YR, YQ, wr = v2g(K4, C, n, st['v1'] * 16, st['w'] * 16, g)
    mg = A.measure((np.floor(YR / 16) + 1j * np.floor(YQ / 16))[sk:], math.asin(k / 2) / math.pi)
    XR, XQ, wb = A.run(K24, 24)
    mb = A.measure(XR + 1j * XQ, math.asin(K24 / 2**24) / math.pi)
    d = float(mg['spur']) - float(mb['spur']); diffs.append(d)
    print(setTmplt(T['srow'], dict(P=f'{P:7.2f}', g=g, K4=K4, K24=K24, wr=wr + wb, sg=mg['spur'], sb=mb['spur'],
                                   d=f'{d:+.1f}', ok='pass' if d <= CFG['limit_db'] else 'FAIL',
                                   rg=mg['tot'], rb=mb['tot'])), flush=True)
  print(setTmplt(T['ssum'], dict(g=g, mean=f'{np.mean(diffs):+.1f}', worst=f'{max(diffs):+.1f}',
                                 npass=sum(d <= CFG['limit_db'] for d in diffs), n=len(diffs))))


def struct_check(n):
  """cell20 against Struct of LDI_RSNTR3 with its bench stimulus: periods where (XR, XQ) differ."""
  s = L.Struct(L.SIM / L.CFG['paths']['cell'])
  b = s.y['bench']; fx = dict(b['fixed']); pre = b['preamble']
  res = s.run_cycles([{**fx, b['init']: 1}] + [{**fx, **p} for p in pre] + [dict(fx) for _ in range(n)])
  got = [(s.signed(r, 'XR'), s.signed(r, 'XQ')) for r in res][len(pre) + 1:]
  XR, XQ = cell20(fx['KCOEF'], fx['CCOEF'], len(got), fx['O0_ST'], fx['O1_ST'])
  bad = sum(g != (int(XR[i]), int(XQ[i])) for i, g in enumerate(got) if i >= 1)
  print(setTmplt(T['check'], dict(K=fx['KCOEF'], n=len(got), bad=bad)), flush=True)
  return bad


def main():
  out = L.ROOT / 'out/ldi_v1'; out.mkdir(parents=True, exist_ok=True)
  if struct_check(CFG['check_periods']):
    sys.exit('20-bit model differs from Struct: stop')
  n, sk, st = CFG['n'] + CFG['skip'], CFG['skip'], CFG['start']
  verdicts = []
  for name in CFG['cases']:
    K, C = coefs(name); F0 = math.asin(K / 2**20) / math.pi
    XR, XQ = cell20(K, C, n, st['v1'], st['w'])
    YR, YQ = v1(K, C, n, st['v1'] * 8, st['w'] * 8)
    runs = {'cell20      ': XR + 1j * XQ, 'V1 trunc20  ': np.floor(YR / 8) + 1j * np.floor(YQ / 8),
            'V1 24-bit   ': (YR + 1j * YQ) / 8}
    np.savetxt(out / f'{name}_V1_X.txt', np.column_stack([YR[sk:], YQ[sk:]]), fmt='%d')
    for model, z in runs.items():
      m = A.measure(z[sk:], F0)
      print(setTmplt(T['row'], dict(case=f'{name:14s}', K=K, C=C, P=f'{1 / F0:.4f}', model=model, **m)), flush=True)
      if model.startswith('V1 trunc20'):
        b = CFG['b24_spur'][name]; d = float(m['spur']) - b
        verdicts.append(setTmplt(T['verdict'], dict(case=name, v1=m['spur'], b24=b, diff=f'{d:+.1f}',
                                                    ok='pass' if d <= CFG['limit_db'] else 'FAIL')))
  print('\n'.join(verdicts))


if __name__ == '__main__':
  sweep() if '--sweep' in sys.argv else mult() if '--mult' in sys.argv else diag() if '--diag' in sys.argv else f4('--wide' in sys.argv) if '--f4' in sys.argv else main()
