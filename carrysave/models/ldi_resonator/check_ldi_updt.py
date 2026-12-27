"""Checks the netlists LDI_CORR and LDI_UPDT (dsp/ldi/ldi_corr.yml, ldi_updt.yml) against the classes Correlator and Update of ldi_adapt1_model.py.
Run from the CarrySave root:  vy models/ldi_resonator/check_ldi_updt.py [--loads]
1. LDI_CORR: random and sine x_e, x_s, from very small to full range; ACCH in every period, MEAN in period 0
2. LDI_UPDT: random ACCH, MEAN and MU, small to large; P, MUN, K, KCOEF in every period, UPD; counts how often each limit was reached
3. the two connected by the program: ACCH and MEAN of LDI_CORR into LDI_UPDT, against the two classes
4. CSA32_A3 from its gates; Python against Swift, every net
--loads: load ratios over 4 (pins only, no wiring), with the rules of tools/cordic_struct_check.py"""
import math, random, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / 'lib'), str(ROOT / 'tools')]
from arch_netlist import Struct
from ldi_adapt1_model import CFG, Correlator, Update

C = CFG['circuit']
M24, FULL = 0xffffff, 1 << 23
signed = lambda v, n: v - (1 << n) if v >> (n - 1) else v
one = lambda v: np.array([v], dtype=np.int64)


def corr_model(xe, xs):
    m, rows = Correlator(C, one(0)), []
    for t, (e, s) in enumerate(zip(xe, xs)):
        rows.append((int(m.acc_hold[0]), int(m.mean()[0]) if t % 16 == 0 else None))
        m.step(t % 16, one(e), one(s))
    return rows


def corr_net(net, xe, xs):
    seq = [dict(XE=0, XS=0, CNT=15, INIT=1, CLK=0)] + [dict(XE=e & M24, XS=s & M24, CNT=t % 16, INIT=0, CLK=0) for t, (e, s) in enumerate(zip(xe, xs))]
    return [(signed(r['ACCH'], 24), r['MEAN'] if t % 16 == 0 else None) for t, r in enumerate(net.run_cycles(seq, save=['ACCH', 'MEAN'])[1:])]


def updt_model(k0, windows, hits):
    """windows: (ACCH used in periods 1..0, MEAN read in period 0 before them, bit of MU). Registers before each period."""
    u, rows = Update(C, one(k0), one(1 << 8 + windows[0][2])), []
    acc = 0
    for t in range(16 * len(windows)):
        w, slot = windows[t // 16], t % 16
        if slot == 1: acc = w[0]
        rows.append((int(u.p[0]), int(u.mun[0]), int(u.k[0]), int(u.k[0]) >> 4, int(slot == 5 or t == 0)))      # UPD = 1 from INIT until the first clock edge
        if slot == 0: hits['P rises at once' if w[1] >= rows[-1][0] else 'P falls slowly'] += 1
        if slot == 0: hits['divisor at its limit'] += w[1] + 5 > 4095
        u.step(slot, one(acc), one(w[1]), one(1 << 8 + w[2]))
        if slot == 5: hits['K at its lower limit'] += int(u.k[0]) == 1 << 19; hits['K at its upper limit'] += int(u.k[0]) == FULL - 1
        if slot in (11, 15): hits['largest MUN'] = max(hits['largest MUN'], int(u.mun[0]))
    return rows


def updt_net(net, k0, windows):
    seq = [dict(ACCH=0, MEAN=0, CNT=15, MU=1 << windows[0][2], K_ST=k0, INIT=1, CLK=0)]
    acc = 0
    for t in range(16 * len(windows)):
        w, slot = windows[t // 16], t % 16
        if slot == 1: acc = w[0]
        seq.append(dict(ACCH=acc & M24, MEAN=w[1] if slot == 0 else (w[1] * 7 + slot) & 4095, CNT=slot, MU=1 << w[2], K_ST=k0, INIT=0, CLK=0))
    return [tuple(r[n] for n in ('P', 'MUN', 'K', 'KCOEF', 'UPD')) for r in net.run_cycles(seq, save=['P', 'MUN', 'K', 'KCOEF', 'UPD'])[1:]]


def main():
    rng, bad = random.Random(2), 0
    corr, updt = Struct('dsp/ldi/ldi_corr.yml'), Struct('dsp/ldi/ldi_updt.yml')
    def report(name, got, want):
        nonlocal bad
        d = sum(a != b for a, b in zip(got, want)) + abs(len(got) - len(want)); bad += d
        print(f'{name}: {len(want)} periods, {d} differences')

    sig = lambda n, a: [rng.randrange(-a, a) for _ in range(n)]
    n = 4000
    for name, xe, xs in (('small', sig(n, 40), sig(n, 40)), ('medium', sig(n, 2**17), sig(n, 2**17)), ('full range', sig(n, FULL), sig(n, FULL)),
                         ('sines 0.7', *([round(0.7 * FULL * math.sin(0.1 * t + p)) for t in range(n)] for p in (0.3, 1.5))),
                         ('largest sums', [FULL - 1] * n, [(-FULL, FULL - 1)[t // 64 % 2] for t in range(n)])):
        report(f'1 LDI_CORR, {name}', corr_net(corr, xe, xs), corr_model(xe, xs))

    hits = dict.fromkeys(['P rises at once', 'P falls slowly', 'divisor at its limit', 'K at its lower limit', 'K at its upper limit', 'largest MUN'], 0)
    for name, a, p in (('small', 2**10, 40), ('medium', 2**17, 600), ('large', 2**22, 4096), ('largest', 2**23, 4096), ('no signal', 1, 1), ('large after quiet', 2**20, 0)):
        win = []
        for i in range(1500 if name == 'no signal' else 250):               # long enough for MUN to reach its largest value
            mean = rng.randrange(p) if p else (4095 if i % 50 > 47 else 0)
            win.append((rng.randrange(-a, a), mean, 2 if a < 2**10 or i < 80 else rng.randrange(3)))
        k0 = rng.randrange(2**19, 2**23)
        report(f'2 LDI_UPDT, {name}', updt_net(updt, k0, win), updt_model(k0, win, hits))
    print('  reached:', ', '.join(f'{k} {v}' for k, v in hits.items()))

    xe, xs = ([round(a * FULL * math.sin(0.1 * t + p)) for t in range(n)] for a, p in ((0.05, 0.3), (0.5, 0.35)))
    f, g = corr_net(corr, xe, xs), corr_model(xe, xs)
    windows = lambda r: [(r[16 * i + 1][0], r[16 * i][1], 2) for i in range(n // 16)]
    report('3 LDI_CORR into LDI_UPDT', updt_net(updt, 2**21, windows(f)), updt_model(2**21, windows(g), hits))

    csa, m32 = Struct('dsp/ldi/csa32_a3.yml', use_models=False), 0xffffffff
    x = [dict(zip('ABC', (rng.getrandbits(32) for _ in range(3)))) for _ in range(2000)]
    d = sum((r['SUM'] + r['CRY']) & m32 != sum(i.values()) & m32 or r['SUM'] >> 32 != (r['SUM'] >> 31) & 1 for i, r in zip(x, csa.step_many(x))); bad += d
    print(f'4 CSA32_A3 from its gates: {len(x)} cases, {d} differences')
    for name, seq in (('ldi_corr', [dict(XE=rng.getrandbits(24), XS=rng.getrandbits(24), CNT=t % 16, INIT=int(t < 1), CLK=0) for t in range(80)]),
                      ('ldi_updt', [dict(ACCH=(t // 16) * 54321, MEAN=t * 50, CNT=t % 16, MU=4, K_ST=2**21, INIT=int(t < 1), CLK=0) for t in range(80)])):
        py, sw = (Struct(f'dsp/ldi/{name}.yml', swift=w).run_cycles(seq) for w in (False, True))
        d = sum(p[k] != q[k] for p, q in zip(py, sw) for k in p); bad += d
        print(f'4 {name.upper()}, Python against Swift: {len(seq)} periods, {len(py[0])} nets, {d} differences')
    if '--loads' in sys.argv:
        import cordic_struct_check as loads
        for name in ('ldi_corr', 'ldi_updt'): loads.loads(name.upper(), {'file': f'dsp/ldi/{name}.yml'})
    sys.exit(bool(bad))


if __name__ == '__main__': main()
