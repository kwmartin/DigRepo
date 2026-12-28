"""Integer model, period by period, of two adaptive LDI resonators that share one error (LDI_ADAPT2, dsp/ldi/ldi_adapt2.yml):
  x_e = x_in - x_fb1 - x_fb2        (Fig. 3 of docs/IIR_Adaptive.pdf with N = 2)
Each resonator has its own k = 2 sin(pi f), correlator and update, those of LDI_ADAPT1 (ldi_adapt1_model.py). New here: the shared error, and the
control (LDI_CTL2) that stops the second resonator's adaptation (mu2 = 0) by two rules of the designer (2026-12-28):
  rule 1, take turns: during the first c['wait'] updates;   rule 2, keep apart: while k1 and k2 are close and k1 still moves, it
  adapts only a small share of the time (not never: each could then wait for the other for ever).
Settings: ldi_adapt2_model.yaml. Many cases are simulated side by side (numpy arrays). Run from the CarrySave root:
  vy models/ldi_resonator/ldi_adapt2_model.py            every group of the YAML: how many start pairs lock, how fast, how exactly
  vy models/ldi_resonator/ldi_adapt2_model.py --widths   the first group for every alternative setting in the YAML
  vy models/ldi_resonator/ldi_adapt2_model.py --example  one decision of the control with its numbers; --debug: then in the debugger
Explained in docs/ldi_adapt2_model.md. Not modelled: delays inside a period, INIT."""
import argparse, itertools, math, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'lib')]
import step_by_step as sbs
import ldi_adapt1_model as one

CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())
CIRCUIT = one.CFG['circuit'] | CFG['circuit']           # LDI_ADAPT1's widths, with the changes of this circuit


def sums(o0, o1, k20):
    """The part of LDI_RSNTR7 before the error: the new o1, the product k*o1, and -x_fb, all with 4 more fraction bits."""
    pr1 = one.product(one.sx(~o0, 24), k20)
    ws = one.sx(pr1 + (o1 << 4) + 10, 28)
    pr2 = one.product(ws >> 4, k20)
    fbn = one.sx(pr2 + (o0 << 5) + 10, 28)
    return ws, pr2, fbn


def new_o0(o0, pr2, xes, sg):
    """The part after it: o0 + k*o1 - G*x_e."""
    vs = one.sx(pr2 + (o0 << 4) + 10 - (xes >> sg), 28)
    return vs >> 4


class Control:
    """LDI_CTL2: go = 1 lets the second resonator adapt. It decides once per update, in period 7 of 16."""
    def __init__(self, c, rules, zero):
        self.c, self.rules = c, rules
        self.count = 0                                  # updates since the start
        self.done = False                               # rule 1: the wait is over
        self.k_ref, self.moving = zero, zero == 0       # rule 2: k1 at the start of this window; did k1 move in the last one?
        self.go = (zero == 0) & (not rules[0])

    def step(self, slot, k1, k2):
        if slot == 7: self.decide(k1, k2)

    def decide(self, k1, k2):
        """k1, k2: 20 fraction bits. All registers load at the end of the period, so go still sees the old done and moving."""
        c = self.c
        distance = one_less_if_negative(k1 - k2)
        close = distance < 1 << c['near_bits']
        turn = (self.count >> c['turn_from'] & c['turn_mask']) == c['turn_mask']       # a share of the updates in which it adapts even so
        hold = close & self.moving & (self.rules[1] and not turn)
        waiting = self.rules[0] and not self.done
        self.go = ~hold & (not waiting)
        if self.count % c['window'] == c['window'] - 1: self.new_window(k1)
        self.done = self.done or self.count == c['wait'] - 1
        self.count += 1

    def new_window(self, k1):
        """Every c['window'] updates: has k1 changed by more than 2^-move_shift of itself?"""
        change = one_less_if_negative(k1 - self.k_ref)
        limit = self.k_ref >> self.c['move_shift']
        self.moving = change > limit
        self.k_ref = k1


def one_less_if_negative(v):
    """|v|; of a negative v 1 less, because the circuit only inverts its bits."""
    return np.where(v < 0, ~v, v)


class Loop:
    """LDI_ADAPT2: two resonators, two correlators, two updates, the shared error and the control. start: 2 x cases."""
    def __init__(self, c, start, mu, rules):
        zero = np.zeros(np.shape(start)[1:], dtype=np.int64)
        k_start = np.floor(2 * np.sin(math.pi * np.asarray(start)) * 2**c['k_frac']).astype(np.int64)
        self.c, self.ctl = c, Control(c, rules, zero)
        self.corr = [one.Correlator(c, zero) for _ in (0, 1)]
        self.upd = [one.Update(c, k_start[0], zero + mu[0]), one.Update(c, k_start[1], zero + mu[1] * self.ctl.go)]
        self.o0, self.o1, self.xs, self.xfb = [zero, zero], [zero, zero], [zero, zero], [zero, zero]
        self.xe = zero

    def step(self, t, xin, mu):
        """Period t. The correlators see the output registers xe and xs, which are one period old."""
        slot = (t + 15) & 15                            # the circuit's counter starts at 15
        parts = [sums(self.o0[i], self.o1[i], self.upd[i].k20) for i in (0, 1)]
        xes = one.sx((xin << 4) + parts[0][2] + parts[1][2], 28)        # x_e = x_in - x_fb1 - x_fb2
        mu_used = mu[0], mu[1] * self.ctl.go
        self.ctl.step(slot, *(u.k >> self.c['k_frac'] - 20 for u in self.upd))
        for i in (0, 1):
            ws, pr2, fbn = parts[i]
            self.upd[i].step(slot, self.corr[i].acc_hold, self.corr[i].mean(), mu_used[i])
            self.corr[i].step(slot, self.xe, self.xs[i])
            self.o0[i] = new_o0(self.o0[i], pr2, xes, self.c['sg'])
            self.o1[i] = ws >> 4
            self.xs[i] = one.sx(ws >> 3, 24)
            self.xfb[i] = ~(fbn >> 4)
        self.xe = xes >> 4


def step_size(c, shift):
    """mu = 2^-shift with mun_frac fraction bits; shift 0 means mu = 0: that resonator keeps its k."""
    return 1 << c['mun_frac'] - shift if shift else 0


def simulate(c, tones, amps, phases, start, shifts, rules, periods, noise=0.0, seed=1, trace=None):
    """k of both tables after every update (updates x 2 x cases), 20 fraction bits. tones, amps, phases (cycles), start: 2 x cases; shifts: mu = 2^-shift
    of each resonator. trace, a list, gets (xin, k1, k2, x_fb1, x_fb2, x_e, x_s1, x_s2, go) of every period, as the circuit's outputs show them."""
    tones, amps, phases = (np.asarray(v, float) for v in (tones, amps, phases))
    rng, mu = np.random.default_rng(seed), [step_size(c, s) for s in shifts]
    loop, out = Loop(c, start, mu, rules), []
    for t in range(periods):
        x = (amps * np.cos(2 * math.pi * (tones * t + phases))).sum(0)
        if noise: x = x + noise * rng.standard_normal(x.shape)
        xin = one.to_int(x)
        if trace is not None:
            k = [u.k >> c['k_frac'] - 20 for u in loop.upd]
            trace.append((xin, *k, *loop.xfb, loop.xe, *loop.xs, loop.ctl.go + 0))
        loop.step(t, xin, mu)
        if t % 16 == 15: out.append([u.k20 for u in loop.upd])
    return np.array(out)


def locks(k, tones, near=None):
    """One resonator on each tone, either way round? (locked, periods until k stays within `near`, swapped, mean error of k over the last quarter)."""
    near = near or CFG['test']['settled']
    right = 2 * np.sin(math.pi * np.asarray(tones, float))
    straight, crossed = (np.abs(k / 2**20 / r - 1).max(1) for r in (right, right[::-1]))
    swapped = crossed[-1] < straight[-1]
    outside = np.where(swapped, crossed, straight) > near
    n, order = len(k), np.where(swapped, right[::-1], right)
    last = np.where(outside.any(0), n - np.argmax(outside[::-1], 0), 0)
    error = np.abs((k[n * 3 // 4:] / 2**20).mean(0) / order - 1).max(0)
    return last < n - 10, 16 * last, swapped, error


def start_pairs(test):
    """Every pair of start frequencies, the equal ones too: 2 x 100."""
    return np.array(list(itertools.product(test['starts'], repeat=2))).T


def group_job(args):
    """One group with one pair of phases: (start pairs, equal ones among them) and what `locks` says."""
    group, rules, change, phase = args
    test, start = CFG['test'], start_pairs(CFG['test'])
    every = lambda pair: np.repeat(np.array(pair, float)[:, None], start.shape[1], 1)
    k = simulate(CIRCUIT | change, every(group['tones']), every(group['amps']), every(phase), start, test['mus'], rules, test['periods'], group.get('noise', 0.0))
    return locks(k, every(group['tones']), test['settled_noise'] if group.get('noise') else None)


def report(tasks, names):
    """tasks: one list of group_job arguments per line of the table. Returns the first line's figures."""
    flat = [a for t in tasks for a in t]
    with ProcessPoolExecutor(CFG['test']['processes']) as ex: results = list(ex.map(group_job, flat))
    start, lines = start_pairs(CFG['test']), []
    equal = start[0] == start[1]
    for t, name in zip(tasks, names):
        r, results = results[:len(t)], results[len(t):]
        ok, last, _, err = (np.array([x[i] for x in r]) for i in range(4))
        if not ok.any(): print(f'{name}: 0 of {ok.size}'); lines.append((0, ok.size, 0, 1)); continue
        print(f'{name}: {ok.sum()} of {ok.size} (equal starts {ok[:, equal].sum()} of {ok[:, equal].size}), '
              f'median {int(np.median(last[ok]))}, slowest {last[ok].max()} periods, largest error of k {100 * err[ok].max():.4f} %')
        lines.append((int(ok.sum()), ok.size, int(last[ok].max()), float(err[ok].max())))
    return lines


def example():
    """The example, simulated up to the period of the decision that is shown."""
    ex = CFG['example']
    mu = [step_size(CIRCUIT, s) for s in CFG['test']['mus']]
    loop = Loop(CIRCUIT, ex['start'], mu, (True, True))
    for t in range(ex['period']): loop.step(t, example_input(t), mu)
    return loop


def example_input(t):
    ex = CFG['example']
    return one.to_int(sum(a * math.cos(2 * math.pi * f * t) for f, a in zip(ex['tones'], ex['amps'])))


def run(loop):
    """The period in which the control decides."""
    t, mu = CFG['example']['period'], [step_size(CIRCUIT, s) for s in CFG['test']['mus']]
    go_before = loop.ctl.go
    loop.step(t, example_input(t), mu)
    go_after = loop.ctl.go
    return go_after


def show(args):
    """The example, printed; with --debug, also in Python's debugger."""
    ex = CFG['example']
    head = {n: ex[n] for n in ('tones', 'start', 'period')}
    sbs.show_example(__file__, run, example(), CFG, head, {})
    if args.debug: sbs.debug(__file__, run, example(), [s for s in args.stops.split(',') if s], CFG['texts']['debug_head'])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--widths', action='store_true', help='every alternative of the YAML')
    ap.add_argument('--example', action='store_true', help='print one decision of the control')
    ap.add_argument('--debug', action='store_true', help='the same, then in the debugger')
    ap.add_argument('--stops', default=','.join(CFG['example']['stops']), help='functions to stop in, separated by commas')
    args = ap.parse_args()
    if args.example or args.debug: return show(args)
    test, groups = CFG['test'], CFG['groups']
    print(f"Start pairs that lock (k within {100 * test['settled']:.0f} % to the end), {test['periods']} periods, start frequencies {test['starts']}")
    if args.widths:
        chosen = [(g, ch) for ch in CFG['widths'] for g in groups if g.get('widths')]
        tasks = [[(g, (True, True), ch, p) for p in test['phases'][:2]] for g, ch in chosen]
        report(tasks, [f"{', '.join(f'{a} {b}' for a, b in ch.items()) or 'as in circuit'} | {g['name']}" for g, ch in chosen])
        return
    rules = {'both at once': (False, False), 'rule 1': (True, False), 'rules 1 and 2': (True, True)}
    lines = [(g, n) for g in groups for n in rules]
    results = report([[(g, rules[n], {}, p) for p in test['phases']] for g, n in lines], [f"{g['name']} | {n}" for g, n in lines])
    ok, size, slow, err = results[2]
    lim = test['limits']
    good = ok >= lim['locked'] * size and err <= lim['error']
    print(f"limits for {groups[0]['name']} with rules 1 and 2 (at least {100 * lim['locked']:.0f} % lock, error {100 * lim['error']:.2f} %): " + ('met' if good else 'NOT met'))


if __name__ == '__main__': main()
