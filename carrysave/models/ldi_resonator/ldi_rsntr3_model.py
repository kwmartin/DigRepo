"""Coefficient dither in the LDI resonator LDI_RSNTR3, bit-accurate (designer, 2026-12-02; docs/designs/ldi_resonator.md).

  vy models/ldi_resonator/ldi_rsntr3_model.py [CASE ...] [--long N] [--check N] [--no-show]     (CarrySave root; cases in models/ldi_resonator/ldi_rsntr3_model.yaml)

Dither as in KM_COEFF_GEN7 (docs/designs/signed_coefficient.md 11): the coefficient has 8 more fraction bits (K28 = KCOEF*256 +
KFRAC); an 8-bit accumulator adds KFRAC at each table refill (one period in 16) and its carry DCI makes the rebuilt
table j*(KCOEF + DCI). MLT1 and MLT2 share one table (instance GEN), so one KM_COEFF_GEN7 dithers both; MLT3 (gain c)
has its own table (GENC). Per case:
 1. The table of every period from Struct of KM_COEFF_GEN7 (KM_COEFF_GEN6 behaviour when FRAC = 0), recorded until it
    repeats (256 refills = 4096 periods).
 2. A fast model of the cell's loop and outputs: w <- [P(~v1) + 8w + r1]/8, v1 <- [P(w') + 8v1 + r2]/8 (bits 22:3),
    P = S + C of KM_CS_MULT3 as integer arithmetic (Model.prod; spot-checked against Struct); XR = ADDZ's (WS/2 + 4w)/8, XQ = P_c(v1)/8.
 3. The model against Struct of the variant cell (LDI_RSNTR3 with GEN, and for gain_dither GENC, made KM_COEFF_GEN7;
    YAML written to out/ldi_dither/) for --check periods: 0 differences required.
 4. A long run: F_meas (fitted-tone maximum), amplitude |XR + jXQ| range and drift, DC; a spectrum of fft_n samples
    by lib/anal_functs.py (the tone-fit method). Report out/ldi_dither/report.md (texts in models/ldi_resonator/ldi_rsntr3_model.yaml).
"""
import argparse, math, re, subprocess, sys, time
from pathlib import Path
from string import Template
import numpy as np
import yaml

ROOT = Path(__file__).resolve().parent.parent.parent   # models/ldi_resonator/ -> CarrySave root
sys.path.insert(0, str(ROOT / 'lib'))
from arch_netlist import Struct   # noqa: E402
from copy_folders import load_cfg  # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
CFG = load_cfg(Path(__file__).with_suffix('.yaml'))
T = CFG['text']
SIM = Path(CFG['paths']['simlib'])
M20, M23, M24 = (1 << 20) - 1, (1 << 23) - 1, (1 << 24) - 1
sx20 = lambda x: (x & M20) - (1 << 20) if (x >> 19) & 1 else x & M20
PRE = 17                     # the bench's preamble: INITK in period 0, INIT in period 17 (ldi_rsntr3.yml bench)


def coefficients(cs):
  """KCOEF, KFRAC, CCOEF, CFRAC, F wanted for a case."""
  if 'kcoef' in cs:
    K, KF = cs['kcoef'], 0
    F = 2 * math.asin(K / 2**20) / (2 * math.pi)
  elif 'grid' in cs:                         # F = M/2^m: N = 2^m periods hold exactly M cycles
    F = cs['grid'][0] / 2**cs['grid'][1]
    k = 2 * math.sin(math.pi * F)
    K28 = round(k * 2**27); K, KF = (K28 >> 8, K28 & 255) if cs['loop_dither'] else (round(k * 2**19), 0)
  elif 'k28' in cs:
    K, KF = cs['k28'] >> 8, cs['k28'] & 255
    F = math.asin(cs['k28'] / 2**28) / math.pi
  else:
    F = cs['F']
    k = 2 * math.sin(math.pi * F)
    if cs['loop_dither']:
      K28 = round(k * 2**27); K, KF = K28 >> 8, K28 & 255
    else:
      K, KF = round(k * 2**19), 0
  k_used = (K * 256 + KF) / 2**27
  c = math.sqrt(1 - k_used**2 / 4)
  if cs.get('gain_dither'):
    C28 = round(c * 2**27); C, CF = C28 >> 8, C28 & 255
  else:
    C, CF = round(c * 2**19), 0
  return K, KF, C, CF, F


# ---------------------------------------------------------------- 1. tables
def table_sequence(coeff, frac, n_min):
  """Table (16 x 24 bits, packed) of KM_COEFF_GEN7 in every period from INIT (period 0), until it repeats."""
  g = Struct(SIM / CFG['paths']['gen7'])
  n = n_min + 4096 + 64
  res = g.run_cycles([{'INIT': 1, 'COEFF': coeff, 'FRAC': frac}] + [{'COEFF': coeff, 'FRAC': frac} for _ in range(n - 1)])
  seq = [r['C'] for r in res]
  w0 = 64                                    # after start-up: the sequence repeats every 4096 periods (256 refills)
  per = 4096 if all(seq[i] == seq[i + 4096] for i in range(w0, n - 4096)) else None
  if per is None:
    sys.exit(f'table sequence of COEFF {coeff}, FRAC {frac} does not repeat every 4096 periods')
  return seq, w0, per


class Tables:
  def __init__(self, coeff, frac):
    self.seq, self.w0, self.per = table_sequence(coeff, frac, CFG['check_periods'] + PRE + 64)
    ids = {}
    self.idx = np.array([ids.setdefault(t, len(ids)) for t in self.seq], dtype=np.int32)
    self.tab = list(ids)                     # id -> packed table
    self.n = len(ids)

  def at(self, p):
    if p >= len(self.idx):
      p = self.w0 + (p - self.w0) % self.per
    return self.idx[p]


# ---------------------------------------------------------------- 2. the fast model
class Model:
  """KM_CS_MULT3's product as integer arithmetic: the five rows V0..V4 of KM_COEFF_MUX3 (entries D[SIG nibble], each
  shifted right by 16, 12, 8, 4, 0 bits: floor, two's complement) added exactly by the carry-save chain, minus D[8]
  (= 8C) when SIG[19] = 1, mod 2^24. Checked against Struct of KM_CS_MULT3 on every run (spot_check)."""
  def __init__(self, tk, tc, r1=0, r2=0, corr=None, kfrac=0, pdither=None, tk1=None):
    self.tk, self.tc, self.r1, self.r2 = tk, tc, r1, r2
    # Per-period dither (docs/designs/ldi_resonator.md, "Per-period dither"): an 8-bit accumulator ACC <- ACC + KFRAC mod 256 every
    # clock; its carry DCI selects KCOEF (DCI = 0) or KCOEF + 1 (DCI = 1) for both loop products of that period.
    #   table: the product from a KCOEF + 1 table when DCI = 1 (tk1: KM_COEFF_GEN6 table of KCOEF + 1), the ideal form;
    #   word:  the KCOEF product plus DCI*X[19:16] O LSB in an extra CSA24_A3 row (X[19:16] signed = floor(X/2^16) =
    #          the extra product (KCOEF+1)*X/2^16 - KCOEF*X/2^16, floored): the rejected correction word of
    #          docs/designs/signed_coefficient.md 11, W = CO_c*X[19:16].
    self.pdither, self.kfrac, self.tk1 = pdither, kfrac, tk1
    for tb in (tk1,) if tk1 else ():
      tb.ent = [[((D >> (24 * j)) & M24) - (1 << 24) if (D >> (24 * j + 23)) & 1 else (D >> (24 * j)) & M24
                 for j in range(16)] for D in tb.tab]
    # Correction word (docs/designs/ldi_resonator.md, "Correction word"): an extra CSA24_A3 row adds W(X) to each loop product, in
    # O LSB (1/8 Y LSB), so the loop coefficient is KCOEF + KFRAC/256 in every period (no dither).
    #   exact:  W = floor(X*KFRAC/2^24), the whole extra product;  nibble: W = floor(X[19:16]*KFRAC/2^8), X[19:16] signed.
    self.W = {None: lambda x: 0, 'exact': lambda x: (x * kfrac) >> 24, 'nibble': lambda x: ((x >> 16) * kfrac) >> 8}[corr]
    sx24 = lambda e: e - (1 << 24) if e >> 23 else e
    for tb in (tk, tc):
      tb.ent = [[sx24((D >> (24 * j)) & M24) for j in range(16)] for D in tb.tab]

  @staticmethod
  def prod(e, x):
    s = x & M20
    v = e[(s >> 16) & 7] + (e[(s >> 12) & 15] >> 4) + (e[(s >> 8) & 15] >> 8) + (e[(s >> 4) & 15] >> 12) + (e[s & 15] >> 16)
    return (v - e[8] if s >> 19 else v) & M24

  def P(self, tables, t, x):
    return self.prod(tables.ent[t], x)

  def spot_check(self, n, seed=5):
    """n random products on random tables of this case against Struct of KM_CS_MULT3: number of mismatches."""
    import random
    random.seed(seed)
    m = Struct(SIM / CFG['paths']['mult'])
    bad, vec = 0, []
    for _ in range(n):
      tb = random.choice((self.tk, self.tc)); vec.append((tb, random.randrange(tb.n), random.randrange(-(1 << 19), 1 << 19)))
    for (tb, t, x), r in zip(vec, m.step_many([{'SIG': x & M20, 'D': tb.tab[t]} for tb, t, x in vec])):   # one call
      bad += ((r['S'] + r['C']) & M24) != self.P(tb, t, x)
    return bad

  def run(self, n, v, w, p0):
    """n periods from the state (v1, w) loaded by INIT; period p0 is the first. Returns arrays v1, w, XR, XQ."""
    V, W, XR, XQ = (np.empty(n, dtype=np.int32) for _ in range(4))
    xr = xq = acc = 0
    pd, kf = self.pdither, self.kfrac
    for i in range(n):
      V[i], W[i], XR[i], XQ[i] = v, w, xr, xq
      p = p0 + i
      a, c = self.tk.at(p), self.tc.at(p)
      if pd:                                                              # per-period dither: DCI of this period
        acc += kf; dci = acc >> 8; acc &= 255
        if pd == 'table':
          lp = lambda x: self.P(self.tk1, self.tk1.at(p), x) if dci else self.P(self.tk, a, x)
        else:
          lp = lambda x: self.P(self.tk, a, x) + (dci * (x >> 16))
      else:
        lp = lambda x: self.P(self.tk, a, x) + self.W(x)
      ws = (lp(-v - 1) + 8 * w + self.r1) & M24                           # CPA1: WS
      w2 = sx20(ws >> 3)
      xr = sx20((((ws >> 1) & M23) + ((w * 4) & M23)) >> 3)                # ADDZ: (WS/2 + 4w)/8 -> R3
      xq = sx20(self.P(self.tc, c, v) >> 3)                                # MLT3 + CPA3 -> R4
      v = sx20(((lp(w2) + 8 * v + self.r2) & M24) >> 3)  # CPA2: VS -> R1
      w = w2
    return V, W, XR, XQ


# ---------------------------------------------------------------- 3. the variant cell for the Struct check
def variant_yaml(cs, K, KF, C, CF, out):
  src = SIM / CFG['paths']['cell']
  t = src.read_text()
  t = re.sub(r'file: (\S+?\.yml)', lambda m: f'file: {(src.parent / m.group(1)).resolve()}', t)
  gen7 = (SIM / CFG['paths']['gen7']).resolve()
  t = t.replace('cells:\n', f'cells:\n  KM_COEFF_GEN7: {{file: {gen7}, sym: km_lib/sym/KM_COEFF_GEN7.sym}}\n', 1)
  ins = '  - {name: CCOEF, width: 20}\n'
  assert ins in t
  t = t.replace(ins, ins + '  - {name: KFRAC, width: 8}\n' + ('  - {name: CFRAC, width: 8}\n' if cs.get('gain_dither') else ''))
  g = 'cell: KM_COEFF_GEN6, level: 2, pins: {COEFF: "KCFF[19:0]",'
  assert g in t
  t = t.replace(g, 'cell: KM_COEFF_GEN7, level: 2, pins: {COEFF: "KCFF[19:0]", FRAC: "KFRAC[7:0]",')
  if cs.get('gain_dither'):
    g = 'cell: KM_COEFF_GEN6, level: 2, pins: {COEFF: "CCFF[19:0]",'
    assert g in t
    t = t.replace(g, 'cell: KM_COEFF_GEN7, level: 2, pins: {COEFF: "CCFF[19:0]", FRAC: "CFRAC[7:0]",')
  for i, net in enumerate(('O1_', 'O0_')):
    r = (cs.get('round') or [0, 0])[i]
    if r:
      old = f'"{{{net}[19], {net}[19:0], 3{{Z}}}}"'
      assert old in t
      t = t.replace(old, f'"{{{net}[19], {net}[19:0], 3\'b{r:03b}}}"')
  y = out / f"{cs['name']}_cell.yml"
  y.write_text(t)
  return y


def struct_check(cs, y, K, KF, C, CF, model, n):
  s = Struct(y)
  b = s.y['bench']
  fx = {**b['fixed'], 'KCOEF': K, 'CCOEF': C, 'KFRAC': KF}
  if cs.get('gain_dither'):
    fx['CFRAC'] = CF
  pre = b['preamble']
  res = s.run_cycles([{**fx, b['init']: 1}] + [{**fx, **p} for p in pre] + [dict(fx) for _ in range(n)])
  got = [tuple(s.signed(r, x) for x in ('O0_', 'O1_', 'XR', 'XQ')) for r in res][len(pre) + 1:]
  v0, w0 = fx['O0_ST'], fx['O1_ST']
  V, W, XR, XQ = model.run(len(got), v0, w0, len(pre) + 1)
  bad, first = 0, None
  for i, g in enumerate(got):
    e = (int(V[i]), int(W[i]), int(XR[i]), int(XQ[i]))
    if i >= 1 and g != e:                    # period 0 of the data: XR, XQ registers not yet loaded from the state
      bad += 1
      first = first or (i, e, g)
  if first:
    print(setTmplt(T['first'], dict(i=first[0], what='(O0_, O1_, XR, XQ)', got=first[1], exp=first[2])))
  return bad


# ---------------------------------------------------------------- 4. measurements
def measure(cs, XR, XQ, F, out, show):
  skip, nf = CFG['skip'], CFG['fft_n']
  z = (XR[skip:] + 1j * XQ[skip:]).astype(complex)
  n = np.arange(len(z))
  amp_at = lambda f: abs(np.vdot(np.exp(2j * np.pi * f * n), z)) / len(z)
  lo, hi, g = F - 2 / len(z), F + 2 / len(z), (math.sqrt(5) - 1) / 2
  for _ in range(100):                        # golden-section search of the fitted-tone maximum (F_meas)
    m1, m2 = hi - g * (hi - lo), lo + g * (hi - lo)
    lo, hi = (m1, hi) if amp_at(m1) < amp_at(m2) else (lo, m2)
  Fm = (lo + hi) / 2
  e = np.exp(2j * np.pi * Fm * n)
  (_, _, dc), *_ = np.linalg.lstsq(np.column_stack([e, np.conj(e), np.ones(len(z))]), z, rcond=None)
  A = np.abs(z)
  blk = len(A) // 16
  drift = A[-blk:].mean() - A[:blk].mean()
  txt = out / f"{cs['name']}_X.txt"
  np.savetxt(txt, np.column_stack([XR[skip:skip + nf], XQ[skip:skip + nf]]), fmt='%d')
  rep, png = out / f"{cs['name']}_fit.yml", out / f"{cs['name']}.png"
  subprocess.run([CFG['paths']['python'], str(ROOT / 'lib/anal_functs.py'), '--freq', repr(Fm), '--report', str(rep),
                  '--png', str(png)] + [str(o) for o in CFG['anal_functs']] + ([] if show else ['--no-show']) + [str(txt)],
                 check=True, stdout=subprocess.DEVNULL)
  r = yaml.safe_load(rep.read_text())
  return dict(Fm=Fm, amin=int(A.min()), amax=int(A.max()), drift=f'{drift:+.1f}', dcr=f'{dc.real:+.2f}',
              dcq=f'{dc.imag:+.2f}', img=f"{r['image_dBc']:.1f}", near=near_tone(z[:nf], Fm),
              sfdr=f"{r['sfdr_dB']:.1f}", snr=f"{r['snr_dB']:.1f}")


def near_tone(z, F):
  N = len(z); n = np.arange(N); e = np.exp(2j * np.pi * F * n)
  R = np.fft.fft(z - (np.vdot(e, z) / N) * e) / N
  k0 = round(F * N)
  return f'{20 * math.log10(max(abs(R[q % N]) for q in range(k0 - 4, k0 + 5) if q != k0)):.1f}'


def main():
  ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  ap.add_argument('cases', nargs='*', help='case names (default: all in models/ldi_resonator/ldi_rsntr3_model.yaml)')
  ap.add_argument('--long', type=int, default=CFG['long_n'])
  ap.add_argument('--check', type=int, default=CFG['check_periods'])
  ap.add_argument('--no-show', action='store_true')
  a = ap.parse_args()
  out = ROOT / CFG['paths']['out']; out.mkdir(parents=True, exist_ok=True)
  cases = [c for c in CFG['cases'] if not a.cases or c['name'] in a.cases]
  rows, res_lines = [], []
  for cs in cases:
    K, KF, C, CF, F = coefficients(cs)
    rnd = cs.get('round') or [0, 0]
    print(setTmplt(T['case'], dict(name=cs['name'], note=cs.get('note', ''), F=f'{F:.12g}', KCOEF=K, KFRAC=KF,
                                   CCOEF=C, CFRAC=CF, round=rnd)), flush=True)
    corr, pd = cs.get('corr'), cs.get('pdither')   # correction word / per-period dither: loop table not refill-dithered
    tk, tc = Tables(K, 0 if corr or pd else KF), Tables(C, CF)
    tk1 = Tables(K + 1, 0) if pd == 'table' else None
    print(setTmplt(T['tables'], dict(nk=tk.n, pk=tk.per, nc=tc.n, pc=tc.per)), flush=True)
    model = Model(tk, tc, rnd[0], rnd[1], corr, KF, pd, tk1)
    sp = model.spot_check(CFG['spot_products'])
    print(setTmplt(T['spot'], dict(n=CFG['spot_products'], bad=sp)), flush=True)
    if corr or pd:                            # no cell holds these: no Struct check of the loop
      bad = 'n/a'
      print(setTmplt(T['nocheck'], dict(corr=corr or f'per-period dither, {pd}')), flush=True)
    else:
      bad = struct_check(cs, variant_yaml(cs, K, KF, C, CF, out), K, KF, C, CF, model, a.check)
      print(setTmplt(T['check'], dict(n=a.check, bad=bad)), flush=True)
    acc = cs.get('dc_acc')
    extra = acc['start'] + (1 << acc['m']) if acc else 0
    t0 = time.time()
    V, W, XR, XQ = model.run(a.long + CFG['skip'] + extra, CFG['start']['v1'], CFG['start']['w'], PRE + 1)
    print(setTmplt(T['long'], dict(n=a.long, t=f'{time.time() - t0:.0f}')), flush=True)
    if acc:                                   # sum of 2^m outputs from data period `start`, rounded, shifted right by m:
      s0, N = acc['start'], 1 << acc['m']     # a 20-bit estimate, subtracted from each output from then on
      est = [(int(x[s0:s0 + N].sum()) + (N >> 1)) >> acc['m'] for x in (XR, XQ)]
      XR, XQ = XR[s0 + N:] - est[0], XQ[s0 + N:] - est[1]
      print(setTmplt(T['acc'], dict(m=acc['m'], N=N, s0=s0, er=est[0], eq=est[1])), flush=True)
    m = measure(cs, XR, XQ, F, out, not a.no_show)
    dF = m['Fm'] - F
    rows.append(setTmplt(T['report_row'], dict(name=cs['name'], KCOEF=K, KFRAC=KF, CCOEF=C, CFRAC=CF, F=f'{F:.10g}',
                                               dF=f'{dF:+.3e}', dFppm=f'{1e6 * dF / F:+.3f}', bad=bad, check=a.check,
                                               **{k: v for k, v in m.items() if k != 'Fm'})))
  k = 2 * math.sin(math.pi * cases[-1].get('F', 0.0156860))
  dk = 1 / (math.pi * 2**20 * math.sqrt(1 - (k / 2)**2))       # dF/dK at this F: F = asin(K/2^20)/pi
  rep = setTmplt(T['report_head'], dict(gen7=CFG['paths']['gen7'], cell=CFG['paths']['cell'], check=a.check,
                                        long_n=a.long, fft_n=CFG['fft_n'])) + '\n'.join(rows) + '\n' + \
        setTmplt(T['resolution'], dict(dk=f'{dk:.3e}', dkf=f'{dk / 256:.3e}'))
  (out / 'report.md').write_text(rep)
  print(rep)


if __name__ == '__main__':
  main()
