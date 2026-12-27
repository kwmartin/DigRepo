"""Checks the complete adaptive resonator LDI_ADAPT1 (dsp/ldi/ldi_adapt1.yml) against the integer model ldi_adapt1_model.py, and against the designer's
limits. Run from the CarrySave root:  vy models/ldi_resonator/check_ldi_adapt1.py
1. the 30 pairs of start and tone frequency, amplitude 0.5, mu = 2^-10, 16000 periods each: KCOEF, XFB, XE, XS in every period; settling and error of
   k from the netlist's KCOEF
2. the 30 pairs again, 4000 periods, each with an amplitude, a mu that may change, noise or an amplitude jump of its own
3. Python against Swift, every net of the top level"""
import math, os, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'lib')]
from arch_netlist import Struct
from ldi_adapt1_model import CFG, pairs, simulate

NET, OUT, START = 'dsp/ldi/ldi_adapt1.yml', ['KCOEF', 'XFB', 'XE', 'XS'], 5      # START: periods with INIT
WIDTH = dict(KCOEF=20, XFB=24, XE=24, XS=24)
TEST = CFG['test']


def stimulus(xin, k_start, mu):
    """mu: one value (10, 11 or 12) per period."""
    first = dict(XIN=0, MU=1 << 12 - mu[0], K_ST=k_start, INITK=0, INIT=1, CLK=0)
    return [first | dict(INITK=int(t == 0)) for t in range(START)] + [
        dict(XIN=int(x) & 0xffffff, MU=1 << 12 - m, K_ST=k_start, INITK=0, INIT=0, CLK=0) for x, m in zip(xin, mu)]


def signed(v, n): return v - (1 << n) if v >> (n - 1) else v


def run(case):
    """One case: periods, periods with any difference, last period outside 1 %, mean error of k over the last quarter."""
    tone, start, periods, amps, mus, noise, seed = case
    step = periods // 2
    amp = lambda t: amps[t >= step]
    mu = [mus[t >= step] for t in range(periods)]
    trace = []
    simulate(CFG['circuit'], np.array([tone]), np.array([start]), amp, lambda t: mu[t], periods, noise, seed, trace)
    model = np.array(trace)[:, :, 0]
    k0 = math.floor(2 * math.sin(math.pi * start) * 2**CFG['circuit']['k_frac'])
    res = Struct(NET).run_cycles(stimulus(model[:, 0], k0, mu), save=OUT)[START:]
    net = np.array([[signed(r[n], WIDTH[n]) for n in OUT] for r in res])
    bad = int((net != model[:, 1:]).any(1).sum()) + abs(len(net) - periods)
    err = net[:, 0] / 2**20 / (2 * math.sin(math.pi * tone)) - 1
    outside = np.nonzero(np.abs(err) > TEST['settled'])[0]
    return periods, bad, int(outside[-1]) + 1 if len(outside) else 0, abs(err[periods * 3 // 4:].mean())


def main():
    tones, starts = pairs(TEST)
    first = [(f, s, TEST['periods'], (0.5, 0.5), (10, 10), 0.0, 1) for f, s in zip(tones, starts)]
    kinds = [((0.05, 0.05), (10, 10), 0.0), ((0.01, 0.01), (10, 10), 0.0), ((0.5, 0.5), (10, 12), 0.05), ((0.01, 0.7), (11, 11), 0.0), ((0.5, 0.0), (10, 10), 0.0),
             ((0.7, 0.05), (12, 10), 0.02)]
    second = [(f, s, 4000, *kinds[i % 6], i) for i, (f, s) in enumerate(zip(tones, starts))]
    with ProcessPoolExecutor(min(16, os.cpu_count())) as ex: results = list(ex.map(run, first + second))
    a, b = results[:len(first)], results[len(first):]
    bad = sum(r[1] for r in results)
    print(f'1 amplitude 0.5, mu 2^-10: {len(a)} pairs, {sum(r[0] for r in a)} periods, {sum(r[1] for r in a)} with a difference between netlist and model')
    slow, err, lim = max(r[2] for r in a), max(r[3] for r in a), TEST['limits']
    good = slow <= lim['periods'] and err <= lim['error']
    print(f"  k from the netlist: slowest settling {slow} periods (limit {lim['periods']}), largest error {100 * err:.4f} % (limit {100 * lim['error']:.2f} %): "
          + ('met' if good else 'NOT met'))
    print(f'2 other amplitudes, mu, noise, jumps: {len(b)} runs, {sum(r[0] for r in b)} periods, {sum(r[1] for r in b)} with a difference')
    x = [round(0.5 * 2**23 * math.cos(2 * math.pi * 0.0156 * t)) for t in range(80)]
    seq = stimulus(x, 2**20, [10] * 80)
    py, sw = (Struct(NET, swift=w).run_cycles(seq) for w in (False, True))
    d = sum(p[n] != q[n] for p, q in zip(py, sw) for n in p)
    print(f'3 Python against Swift: {len(seq)} periods, {len(py[0])} nets, {d} differences')
    sys.exit(bool(bad or d or not good))


if __name__ == '__main__': main()
