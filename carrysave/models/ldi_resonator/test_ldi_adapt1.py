"""Tests of the adaptive resonator's netlist LDI_ADAPT1 (dsp/ldi/ldi_adapt1.yml) under changing conditions: steps of frequency and amplitude, a lost tone,
no input, noise, mu changed while running. Cases: `tests` in ldi_adapt1_model.yaml, each with the 30 pairs of start and tone frequency.
Every period of the netlist is compared with the integer model; the model with an exact division instead of the two divider steps is the reference.
Run from the CarrySave root:  vy models/ldi_resonator/test_ldi_adapt1.py [part of a case name]"""
import math, os, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'lib')]
from arch_netlist import Struct
from check_ldi_adapt1 import NET, OUT, START, WIDTH, signed, stimulus
from ldi_adapt1_model import CFG, pairs, simulate


def signals(case, i, tone, start):
    """Per period: phase in cycles (continuous when the frequency changes), amplitude, mu, frequency; and where the last segment begins."""
    seg = [list(s) for s in case['segments']]
    if len(seg) > 1: seg[0][0] += 7 * i
    column = lambda values: np.concatenate([np.full(s[0], v) for s, v in zip(seg, values)])
    freq = column([start if s[3] == 'start' else tone for s in seg])
    phase = np.concatenate([[0.0], np.cumsum(freq)[:-1]])
    return phase, column([s[1] for s in seg]), column([s[2] for s in seg]), freq, len(freq) - seg[-1][0]


def figures(k20, freq, last):
    """Of the last segment, in % of 2 sin(pi f): periods until k stays within the limit, largest error, rms error over its last half; k right at the end?"""
    err = k20[last:] / 2**20 / (2 * np.sin(math.pi * freq[last:])) - 1
    outside = np.nonzero(np.abs(err) > CFG['test']['settled'])[0]
    half = err[len(err) // 2:]
    return int(outside[-1]) + 1 if len(outside) else 0, 100 * np.abs(err).max(), 100 * math.sqrt((half**2).mean()), 100 * abs(half.mean())


def run(args):
    """One pair of one case: periods, periods that differ, figures of the netlist, figures of the exact division."""
    case, i, tone, start = args
    phase, amp, mu, freq, last = signals(case, i, tone, start)
    n, noise, c = len(freq), case.get('noise', 0.0), CFG['circuit']
    def model(c):
        trace = []
        simulate(c, lambda t: phase[t:t + 1], np.array([start]), lambda t: amp[t], lambda t: mu[t], n, noise, i, trace)
        return np.array(trace)[:, :, 0]
    m, exact = model(c), model(c | {'exact_division': True})
    k0 = math.floor(2 * math.sin(math.pi * start) * 2**c['k_frac'])
    res = Struct(NET).run_cycles(stimulus(m[:, 0], k0, [int(x) for x in mu]), save=OUT)[START:]
    net = np.array([[signed(r[q], WIDTH[q]) for q in OUT] for r in res])
    return n, int((net != m[:, 1:]).any(1).sum()), figures(net[:, 0], freq, last), figures(exact[:, 1], freq, last)


def main():
    part = sys.argv[1] if len(sys.argv) > 1 else ''
    tones, starts = pairs(CFG['test'])
    cases = [c for c in CFG['tests'] if part in c['name']]
    tasks = [(c, i, f, s) for c in cases for i, (f, s) in enumerate(zip(tones, starts))]
    with ProcessPoolExecutor(min(16, os.cpu_count())) as ex: results = list(ex.map(run, tasks))
    print('Worst of 30 pairs, in the last segment of each case: periods until k stays within 1 %; largest, final rms and final mean error of k in %.')
    bad = 0
    for j, c in enumerate(cases):
        r = results[30 * j:30 * j + 30]
        d = sum(x[1] for x in r); bad += d
        worst = lambda q: '%5d  %8.3f  %7.4f  %7.4f' % tuple(max(x[q][v] for x in r) for v in range(4))
        print(f"{c['name']:38s} netlist {worst(2)} | exact division {worst(3)} | {sum(x[0] for x in r)} periods, {d} differ from the model")
    sys.exit(bool(bad))


if __name__ == '__main__': main()
