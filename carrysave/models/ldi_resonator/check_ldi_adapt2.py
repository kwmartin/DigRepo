"""Checks the complete circuit of two adaptive resonators, LDI_ADAPT2 (dsp/ldi/ldi_adapt2.yml), against the integer model ldi_adapt2_model.py in every
period (K1, K2, XFB1, XFB2, XE, XS1, XS2, GO), and against the limits in ldi_adapt2_model.yaml. Run from the CarrySave root:
  vy models/ldi_resonator/check_ldi_adapt2.py          `stages` of the YAML (isolation, one adapts, both adapt, wrong start), then Python against Swift
  vy models/ldi_resonator/check_ldi_adapt2.py --pairs  every group of the YAML with the 100 pairs of start frequencies, rules 1 and 2"""
import argparse, math, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'lib')]
from arch_netlist import Struct
import ldi_adapt2_model as two

CFG, NET, START = two.CFG, 'dsp/ldi/ldi_adapt2.yml', 5  # START: periods with INIT
WIDTH = dict(K1=20, K2=20, XFB1=24, XFB2=24, XE=24, XS1=24, XS2=24, GO=1)
UNSIGNED = ('K1', 'K2', 'GO')


def stimulus(xin, start, mus, rules):
    """The inputs of every period. mus: mu = 2^-value (10, 11, 12), or 0."""
    k = [math.floor(2 * math.sin(math.pi * f) * 2**24) for f in start]
    mu = [1 << 12 - m if m else 0 for m in mus]
    base = dict(XIN=0, MU1=mu[0], MU2=mu[1], K_ST1=k[0], K_ST2=k[1], RULE=rules[0] + 2 * rules[1], INITK=0, INIT=1, CLK=0)
    return [base | dict(INITK=int(t == 0)) for t in range(START)] + [base | dict(XIN=int(x) & 0xffffff, INIT=0) for x in xin]


def netlist(xin, start, mus, rules):
    """The netlist's outputs, one column per name of WIDTH, signed where they are."""
    res = Struct(NET).run_cycles(stimulus(xin, start, mus, rules), save=list(WIDTH))[START:]
    out = np.array([[r[n] for n in WIDTH] for r in res], dtype=np.int64)
    for i, (n, w) in enumerate(WIDTH.items()):
        if n not in UNSIGNED: out[:, i] = two.one.sx(out[:, i], w)
    return out


def compared(tones, amps, phases, starts, mus, rules, periods, noise=0.0):
    """Model and netlist for each start pair (2 x cases): the model's k after every update, the netlist's outputs, periods with a difference."""
    every = lambda pair: np.repeat(np.array(pair, float)[:, None], starts.shape[1], 1)
    trace = []
    two.simulate(two.CIRCUIT, every(tones), every(amps), every(phases), starts, mus, rules, periods, noise, trace=trace)
    model = np.array(trace)                             # periods x (xin and 8 outputs) x cases
    for i in range(starts.shape[1]):
        net = netlist(model[:, 0, i], starts[:, i], mus, rules)
        yield net, int((net != model[:, 1:, i]).any(1).sum()) + abs(len(net) - periods)


def tone_and_rest(y, freq):
    """Amplitude of the tone `freq` in y (1.0 = full scale), and the rms of everything else in dB relative to that tone's rms."""
    t = 2 * math.pi * freq * np.arange(len(y))
    basis = np.array([np.cos(t), np.sin(t)]).T
    part, *_ = np.linalg.lstsq(basis, y / 2**23, rcond=None)
    amp, rest = math.hypot(*part), (y / 2**23 - basis @ part).std()
    return amp, 20 * math.log10(max(rest, 1e-12) / (amp / math.sqrt(2)))


def stage(s):
    """One stage: its results, and whether they are inside the limits."""
    inp = CFG['stage_input']
    start = np.array(s['start'], float)[:, None]
    net, bad = next(compared(inp['tones'], inp['amps'], inp['phases'], start, s['mus'], s['rules'], s['periods']))
    right = 2 * np.sin(math.pi * np.array(inp['tones']))
    err = net[:, :2] / 2**20 / right - 1
    end = net[-inp['last']:]
    parts = [tone_and_rest(end[:, 2 + i], f) for i, f in enumerate(inp['tones'])]
    xe = 20 * math.log10((end[:, 4] / 2**23).std() / (inp['amps'][0] / math.sqrt(2)))
    return bad, np.abs(err).max(0), np.abs(err[-inp['last']:].mean(0)), parts, xe


def stages():
    lim, ok, total = CFG['test']['limits'], True, 0
    print(f"Tones {CFG['stage_input']['tones']} cycles per period, amplitudes {CFG['stage_input']['amps']}; measured over the last {CFG['stage_input']['last']} periods.")
    print("rest: everything in the output but its own tone, dB relative to that tone; x_e: dB relative to one tone; k error: largest / at the end")
    with ProcessPoolExecutor(len(CFG['stages'])) as ex: results = list(ex.map(stage, CFG['stages']))
    for s, (bad, most, end, parts, xe) in zip(CFG['stages'], results):
        done = 'only resonator 1' not in s['name'] or 'wrong' not in s['name']          # in that stage nothing can take the second tone
        good = not done or (max(p[1] for p in parts) <= lim['isolation_db'] and end.max() <= lim['error'])
        ok &= good; total += bad
        print(f"{s['name']}: " + ', '.join(f'output {i + 1} tone {a:.5f}, rest {d:.1f} dB, k error {100 * m:.4f} / {100 * e:.4f} %' for i, ((a, d), m, e) in enumerate(zip(parts, most, end)))
              + f"; x_e {xe:.1f} dB; {bad} periods differ from the model; " + ('limits met' if good and done else 'not judged' if good else 'limits NOT met'))
    x = [round(0.35 * 2**23 * (math.cos(0.05 * math.pi * t) + math.cos(0.1 * math.pi * t))) for t in range(60)]
    seq = stimulus(x, (0.0156, 0.0375), (12, 12), (False, True))
    py, sw = (Struct(NET, swift=w).run_cycles(seq) for w in (False, True))
    d = sum(a[k] != b[k] for a, b in zip(py, sw) for k in a)
    print(f'Python against Swift: {len(seq)} periods, {len(py[0])} nets, {d} differences')
    return ok and not total and not d


def pairs_job(args):
    group, cases = args
    n, test = CFG['netlist_pairs'], CFG['test']
    starts = two.start_pairs(test)[:, cases]
    runs = list(compared(group['tones'], group['amps'], test['phases'][n['phase']], starts, test['mus'], (True, True), n['periods'], group.get('noise', 0.0)))
    k = np.stack([net[15::16, :2] for net, _ in runs], 2)
    tones = np.repeat(np.array(group['tones'])[:, None], len(cases), 1)
    ok, last, _, err = two.locks(k, tones, test['settled_noise'] if group.get('noise') else None)
    return [sum(b for _, b in runs), ok, last, err]


def all_pairs():
    test, n, total = CFG['test'], CFG['netlist_pairs'], 0
    size = len(test['starts'])**2
    tasks = [(g, list(range(i, size, 25))) for g in CFG['groups'] for i in range(25)]
    print(f"Netlist, {size} start pairs per group, {n['periods']} periods each, rules 1 and 2:", flush=True)
    with ProcessPoolExecutor(test['processes']) as ex:
        results = ex.map(pairs_job, tasks)
        for g in CFG['groups']:
            r = [next(results) for _ in range(25)]
            bad, (ok, last, err) = sum(x[0] for x in r), (np.concatenate([x[i] for x in r]) for i in (1, 2, 3))
            total += bad
            print(f"{g['name']}: {ok.sum()} of {size} lock, slowest {last[ok].max()} periods, largest error of k {100 * err[ok].max():.4f} %; "
                  f"{size * n['periods']} periods, {bad} differ from the model", flush=True)
            if g is CFG['groups'][0]: good = ok.sum() >= test['limits']['locked'] * size and err[ok].max() <= test['limits']['error']
    print('limits for the first group: ' + ('met' if good else 'NOT met'))
    return good and not total


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--pairs', action='store_true', help='the 100 start pairs of every group')
    sys.exit(not (all_pairs() if ap.parse_args().pairs else stages()))


if __name__ == '__main__': main()
