"""Integer model, period by period, of one LDI resonator (LDI_RSNTR6, dsp/ldi/ldi_rsntr6.yml) whose k = 2 sin(pi f) follows the input tone.
Every 16 periods, with acc = sum of sign(x_s)*x_e and P = running average of |x_s|:
  k <- k - mun*acc      mun <- mun - (P + Pmin)*mun + mu   (goes to mu/(P + Pmin) without a division)
the "sign form" (designer, 2026-12-27) of the update in docs/Power_normalized_update_algorithm_for_adaptive_filters-without_divisions.pdf.
Settings: ldi_adapt1_model.yaml. Many cases are simulated side by side (numpy arrays). Run from the CarrySave root:
  vy models/ldi_resonator/ldi_adapt1_model.py            the 30 pairs of start and tone frequency, against the designer's limits
  vy models/ldi_resonator/ldi_adapt1_model.py --widths   the same for every alternative width and order in the YAML
  vy models/ldi_resonator/ldi_adapt1_model.py --jumps    the tone's amplitude jumps up, at 16 moments; the tone disappears and returns
  vy models/ldi_resonator/ldi_adapt1_model.py --example  one update with all its numbers; --debug: then in the debugger
Explained line by line: docs/ldi_adapt1_model.md. Not modelled: delays inside a period, INIT."""
import argparse, itertools, math, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'lib'))
import step_by_step as sbs

CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())
FULL = 1 << 23                                          # 1.0 in the 24-bit signals


def sx(v, n):
    """The low n bits of v as a signed number."""
    half = 1 << (n - 1)
    return ((v + half) & ((1 << n) - 1)) - half


def product(sig, k20):
    """KM_CS_MULT4's sum: sig*k with 4 fraction bits; each digit's row is cut on its own. The top digit is signed."""
    total = 0
    for i in range(6):
        digit = sig >> 20 if i == 5 else (sig >> 4 * i) & 15
        shift = 16 - 4 * i
        row = digit * k20
        total = total + (row >> shift if shift >= 0 else row << -shift)
    return total


def resonator(xin, o0, o1, k20, sg):
    """One period of LDI_RSNTR6: the new state registers, and x_e, x_s, x_fb."""
    pr1 = product(sx(~o0, 24), k20)
    ws = sx(pr1 + (o1 << 4) + 10, 28)                   # the new o1, with 4 more fraction bits
    pr2 = product(ws >> 4, k20)
    fbn = sx(pr2 + (o0 << 5) + 10, 28)                  # -x_fb
    xes = sx((xin << 4) + fbn, 28)                      # x_e = x_in - x_fb
    vs = sx(pr2 + (o0 << 4) + 10 - (xes >> sg), 28)     # the new o0
    xs = sx(ws >> 3, 24)
    return vs >> 4, ws >> 4, xes >> 4, xs, ~(fbn >> 4)


def schedule(c):
    """What the shared multiplier does in each of the 16 periods: {period: (job, digit)}; job k = mun*acc, d = divider step.
    Each job's result is loaded in the period after its last digit. A new P is there from period 1 on. After the product (order product_first) up
    to c['pause'] periods are left free, so that the circuit can choose the digit directly by bits 3, 1 and 0 of its period counter."""
    k_job = [('k', i) for i in range(c['digits_k'])] + [('load_k', 0)]
    p_digits = (c['p_frac'] + 3) // 4
    d_job = ([('d', i) for i in range(p_digits)] + [('load_d', 0)]) * c['steps']
    if len(k_job + d_job) > 16: raise ValueError(f'{len(k_job + d_job)} periods needed, 16 available')
    free = [('idle', 0)] * min(c['pause'], 15 - len(k_job + d_job))
    jobs = k_job + free + d_job if c['order'] == 'product_first' else d_job + k_job
    return {(p + 1) % 16: job for p, job in enumerate(jobs)}


class Correlator:
    """LDI_CORR: acc = sum of sign(x_s)*x_e and size = sum of |x_s| over 16 periods. In period 0 of the next 16 the sums are complete:
    acc goes to acc_hold, and mean = size/16 is read by the update."""
    def __init__(self, c, zero):
        self.c, self.zero = c, zero
        self.acc = self.size = self.acc_hold = zero

    def mean(self):
        shift = 27 - self.c['p_frac'] - (24 - self.c['corr_bits'])      # size/16 has 27 fraction bits, less the bits cut from x_s
        return self.size >> shift if shift >= 0 else self.size << -shift

    def step(self, slot, xe, xs):
        cut = 24 - self.c['corr_bits']
        neg, e = xs < 0, xe >> cut
        if slot == 0: self.acc_hold = self.acc
        self.acc = (self.zero if slot == 0 else self.acc) + np.where(neg, -e, e)
        self.size = (self.zero if slot == 0 else self.size) + (np.where(neg, ~xs, xs) >> cut)


class Update:
    """LDI_UPDT: P, mun and k, with one multiplier that takes 4 bits of one factor per period."""
    def __init__(self, c, k_start, mu):
        self.c, self.plan = c, schedule(c)
        self.k = k_start
        self.k20 = k_start >> (c['k_frac'] - 20)        # the k of the resonator's table
        self.p = 0 * k_start + (1 << c['p_frac']) - 1   # the paper's advice: start with P = 1
        self.mun = 0 * k_start + mu
        self.pr = 0 * k_start

    def step(self, slot, acc_hold, mean, mu):
        """One period: the multiplier's job, the table one period after the k register, P in period 0."""
        k_before = self.k
        job, i = self.plan.get(slot, ('idle', 0))
        if job == 'k': self.k_digit(i, acc_hold)
        elif job == 'd': self.d_digit(i)
        elif job == 'load_k': self.load_k()
        elif job == 'load_d': self.load_mun(mu)
        if self.plan.get((slot - 1) % 16, ('', 0))[0] == 'load_k':
            self.k20 = k_before >> (self.c['k_frac'] - 20)
        if slot == 0: self.load_p(mean)

    def k_digit(self, i, acc_hold):
        """Adds digit i of mun, times acc, to the multiplier's register, and shifts it down by one digit."""
        c = self.c
        place = c['mun_frac'] - 4 * c['digits_k'] + 4 * i                    # the lowest bits of mun are not used here
        digit = (self.mun >> place) & 15
        other = acc_hold << (c['guard'] + 24 - c['corr_bits'] + 1)           # acc with 24 + guard fraction bits
        before = 0 if i == 0 else self.pr
        self.pr = after = (before + digit * other) >> 4                      # 24 + guard fraction bits

    def d_digit(self, i):
        """The same with digit i of the divisor P + Pmin, times mun."""
        c = self.c
        pf = c['p_frac']
        pmin = max(c['pmin'] * 2**pf // 2**16, 1)
        divisor = np.minimum(self.p + pmin, (1 << pf) - 1)
        fill = 4 * ((pf + 3) // 4) - pf                                      # zeros below it, if p_frac is not a multiple of 4
        digit = (divisor << fill >> 4 * i) & 15
        other = self.mun << c['guard']
        before = 0 if i == 0 else self.pr
        self.pr = after = (before + digit * other) >> 4                      # mun_frac + guard fraction bits

    def load_k(self):
        """k <- k - mun*acc, kept inside its limits."""
        c, old = self.c, self.k
        drop = c['guard'] + 24 - c['k_frac']
        change = self.pr >> drop if drop >= 0 else self.pr << -drop
        low, high = int(c['k_min'] * 2**c['k_frac']), (1 << (c['k_frac'] - 1)) - 1
        self.k = new = np.clip(old - change, low, high)

    def load_mun(self, mu):
        """mun <- mun - (P + Pmin)*mun + mu: one divider step."""
        c, old = self.c, self.mun
        change = self.pr >> c['guard']
        new = old - change + mu
        if c['exact_division']:
            pf = c['p_frac']
            new = (mu << pf) // (self.p + max(c['pmin'] * 2**pf // 2**16, 1))
        self.mun = new

    def load_p(self, mean):
        """P moves a quarter of the way to the mean of the last 16 periods, or takes it at once if it is larger."""
        old = self.p
        slow = old + ((mean - old) >> self.c['avg_shift'])
        self.p = new = np.maximum(slow, mean) if self.c['fast_rise'] else slow


class Loop:
    """LDI_ADAPT1: resonator, correlator and update connected."""
    def __init__(self, c, start, mu):
        zero = np.zeros(np.shape(start), dtype=np.int64)
        k_start = np.floor(2 * np.sin(math.pi * start) * 2**c['k_frac']).astype(np.int64)
        self.c, self.corr, self.upd = c, Correlator(c, zero), Update(c, k_start, mu)
        self.o0 = self.o1 = self.xe = self.xs = self.xfb = zero

    def step(self, t, xin, mu):
        """Period t. The correlator sees the output registers xe and xs, which are one period old."""
        slot = (t + 15) & 15                            # the circuit's counter starts at 15
        new = resonator(xin, self.o0, self.o1, self.upd.k20, self.c['sg'])
        self.upd.step(slot, self.corr.acc_hold, self.corr.mean(), mu)
        self.corr.step(slot, self.xe, self.xs)
        self.o0, self.o1, self.xe, self.xs, self.xfb = new


def to_int(x):
    """A signal (1.0 = full scale) as 24-bit integers, limited to their range."""
    return np.clip(np.rint(x * FULL), -FULL, FULL - 1).astype(np.int64)


def simulate(c, tone, start, amp, mu_shift, periods, noise=0.0, seed=1, trace=None):
    """k used by the table in every period (periods x cases), as integers with 20 fraction bits. tone, start, amp, mu_shift: one value per case;
    amp and mu_shift may also be functions of the period, and tone a function that gives the phase in cycles. trace, a list, gets (xin, the k register's
    top 20 fraction bits, x_fb, x_e, x_s) of every period, the last three as the circuit's output registers show them: one period late."""
    n = len(start)
    rng = np.random.default_rng(seed)
    at = lambda v, t: v(t) if callable(v) else v
    phase = tone if callable(tone) else (lambda t: tone * t)
    mu = lambda t: np.left_shift(1, c['mun_frac'] - at(mu_shift, t))
    loop = Loop(c, start, mu(0))
    out = np.empty((periods, n), dtype=np.int32)
    for t in range(periods):
        out[t] = loop.upd.k20
        x = at(amp, t) * np.cos(2 * math.pi * phase(t))
        if noise: x = x + noise * rng.standard_normal(n)
        xin = to_int(x)
        if trace is not None: trace.append((xin, loop.upd.k >> (c['k_frac'] - 20), loop.xfb, loop.xe, loop.xs))
        loop.step(t, xin, mu(t))
    return out


def example_step(loop, t):
    """Period t of the example."""
    ex = CFG['example']
    xin = to_int(ex['amp'] * np.cos(2 * math.pi * ex['tone'] * t))
    loop.step(t, xin, 1 << CFG['circuit']['mun_frac'] - ex['mu'])


def prepare():
    """The example, simulated up to the start of the update that is shown."""
    ex = CFG['example']
    loop = Loop(CFG['circuit'], np.array(ex['start']), 1 << CFG['circuit']['mun_frac'] - ex['mu'])
    for t in range(ex['first']): example_step(loop, t)
    return loop


def run(loop):
    """The 16 periods of one update."""
    first, upd = CFG['example']['first'], loop.upd
    k_before, acc = upd.k, loop.corr.acc
    for t in range(first, first + 16): example_step(loop, t)
    k_after, k20_after, mun_after = upd.k, upd.k20, upd.mun
    return k_after


def show(args):
    """The example, printed; with --debug, also in Python's debugger."""
    ex = CFG['example']
    stops = [s for s in args.stops.split(',') if s]
    head = {n: ex[n] for n in ('tone', 'start', 'amp', 'mu', 'first')} | {'last': ex['first'] + 15}
    end = {'exact': round(2 * math.sin(math.pi * ex['tone']) * 2**24)}
    sbs.show_example(__file__, run, prepare(), CFG, head, end)
    if args.debug: sbs.debug(__file__, run, prepare(), stops, CFG['texts']['debug_head'])


def pairs(test):
    """Tone and start frequency of the 30 pairs."""
    p = [(tone, start) for start, tone in itertools.product(test['freqs'], repeat=2) if start != tone]
    return np.array(p).T


def measure(c, test, noise=0.0):
    """{(amplitude, mu): (settled pairs, slowest settling, largest mean error, largest rms)}, k relative to 2 sin(pi f)."""
    tone, start = pairs(test)
    groups = list(itertools.product(test['amplitudes'][:1] if noise else test['amplitudes'], test['mus']))
    m, n = len(tone), len(groups)
    amp, mus = (np.repeat([g[i] for g in groups], m) for i in (0, 1))
    periods = test['noise_periods' if noise else 'periods']
    k = simulate(c, np.tile(tone, n), np.tile(start, n), amp, mus, periods, noise)
    err = k / 2**20 / (2 * np.sin(math.pi * np.tile(tone, n))) - 1
    outside = np.abs(err) > test['settled']
    last = np.where(outside.any(0), periods - np.argmax(outside[::-1], 0), 0)
    end = err[periods * 3 // 4:]
    res = {}
    for g, key in enumerate(groups):
        s = slice(g * m, g * m + m)
        ok = last[s] < periods - 100
        res[key] = int(ok.sum()), int(last[s].max()), float(np.abs(end[:, s].mean(0)).max()), float(np.sqrt((end[:, s]**2).mean(0)).max())
    return res


def jump(args):
    """Amplitudes before, during and after two jumps, the first `late` periods after test.jump_at: (pairs right at the end, slowest settling)."""
    change, (a0, a1, a2), late = args
    test, (tone, start) = CFG['test'], pairs(CFG['test'])
    t1 = test['jump_at'] + late
    t2 = t1 + (test['gap'] if a1 == 0 else 0)
    end = t2 + 3000
    k = simulate(CFG['circuit'] | change, tone, start, lambda t: a0 if t < t1 else a1 if t < t2 else a2, test['mus'][0], end)
    outside = np.abs(k[t2:] / 2**20 / (2 * np.sin(math.pi * tone)) - 1) > test['settled']
    return int((~outside[-1]).sum()), int(np.where(outside.any(0), end - t2 - np.argmax(outside[::-1], 0), 0).max())


def report_jumps():
    test = CFG['test']
    tasks = [(ch, tuple(a), 37 * i) for ch in ({}, {'fast_rise': False}) for a in test['jumps'] for i in range(16)]
    with ProcessPoolExecutor(16) as ex: results = list(ex.map(jump, tasks))
    for j in range(0, len(tasks), 16):
        ch, a, _ = tasks[j]
        print(f"{ch or 'as in circuit:'} amplitude {a}: {sum(r[0] for r in results[j:j + 16])} of 480 right, slowest {max(r[1] for r in results[j:j + 16])} periods")


def run_case(args):
    change, noise = args
    try: return measure(CFG['circuit'] | change, CFG['test'], noise)
    except ValueError as e: return str(e)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--widths', action='store_true', help='every alternative of the YAML')
    ap.add_argument('--jumps', action='store_true', help='jumps of the amplitude')
    ap.add_argument('--example', action='store_true', help='print one update step by step')
    ap.add_argument('--debug', action='store_true', help='the same, then in the debugger')
    ap.add_argument('--stops', default=','.join(CFG['example']['stops']), help='functions to stop in, separated by commas')
    args = ap.parse_args()
    if args.example or args.debug: return show(args)
    if args.jumps: return report_jumps()
    changes = CFG['widths'] if args.widths else [{}]
    test, lim = CFG['test'], CFG['test']['limits']
    tasks = [(ch, nz) for ch in changes for nz in (0.0, test['noise'])]
    with ProcessPoolExecutor(min(16, len(tasks))) as ex: results = dict(zip(map(str, tasks), ex.map(run_case, tasks)))
    print(f"Each amplitude {test['amplitudes']}: pairs settled of 30, slowest settling (periods), largest mean error of k (%).")
    print(f"noise: amplitude {test['amplitudes'][0]} with noise {test['noise']} rms: pairs settled, largest rms error of k (%).")
    for ch in changes:
        clean, noisy = (results[str((ch, nz))] for nz in (0.0, test['noise']))
        print('\n' + (', '.join(f'{a} {b}' for a, b in ch.items()) or 'as in circuit:'))
        if isinstance(clean, str): print('  not possible:', clean); continue
        for mu in test['mus']:
            cells = ['%2d %5d %.4f' % (clean[a, mu][0], clean[a, mu][1], 100 * clean[a, mu][2]) for a in test['amplitudes']]
            r = noisy[test['amplitudes'][0], mu]
            print(f'  mu 2^-{mu}: ' + ' | '.join(cells) + f' | noise {r[0]} {100 * r[3]:.2f}')
        best = clean[test['amplitudes'][0], test['mus'][0]]
        good = best[0] == 30 and best[1] <= lim['periods'] and best[2] <= lim['error']
        print(f"  limits at amplitude {test['amplitudes'][0]}, mu 2^-{test['mus'][0]}: " + ('met' if good else 'NOT met'))


if __name__ == '__main__': main()
