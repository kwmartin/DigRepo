"""Checks the three new cells of LDI_ADAPT2 against the integer model ldi_adapt2_model.py, each with random inputs.
Run from the CarrySave root:  vy models/ldi_resonator/check_ldi_adapt2_cells.py
1. LDI_ERR2 (dsp/ldi/ldi_err2.yml): x_e
2. LDI_RSNTR7 (dsp/ldi/ldi_rsntr7.yml): XFB, XS and SF + CF in every period, with a random error and a k that changes every 16 periods
3. LDI_RSNTR7 with its own error x_in - x_fb: the same outputs as LDI_RSNTR6, at G = 2^-4 and 2^-5
4. LDI_CTL2 (dsp/ldi/ldi_ctl2.yml): GO in every period, for the four settings of RULE, with k1 that jumps, creeps or stands still
5. Python and Swift: every net of the three cells"""
import random, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'lib')]
from arch_netlist import Struct
import ldi_adapt1_model as one
import ldi_adapt2_model as two

ERR, RSN, OLD, CTL = (f'dsp/ldi/{n}.yml' for n in ('ldi_err2', 'ldi_rsntr7', 'ldi_rsntr6', 'ldi_ctl2'))
M28, START = (1 << 28) - 1, 5                           # START: periods with INIT
signed = lambda v, n: v - (1 << n) if v >> (n - 1) else v


def check_err(rng, n=20000):
    vec = [dict(XIN=rng.getrandbits(24), **{p: rng.getrandbits(28) for p in ('SF1', 'CF1', 'SF2', 'CF2')}) for _ in range(n)]
    out = Struct(ERR).step_many(vec, save=['XES'])
    return n, sum(o['XES'] != ((v['XIN'] << 4) + v['SF1'] + v['CF1'] + v['SF2'] + v['CF2']) & M28 for v, o in zip(vec, out))


def resonator_inputs(k0, changes, n, **signals):
    """signals: input name -> list of n values. A change in period t is used by the table from t + 2 on."""
    base = dict(KCOEF=k0, O0_ST=0, O1_ST=0, UPD=0, INITK=0, INIT=1, CLK=0) | {s: 0 for s in signals}
    seq, k = [base | dict(INITK=1), base | dict(UPD=1)] + [base] * (START - 2), k0
    for t in range(n):
        k = changes.get(t, k)
        seq.append(base | dict(KCOEF=k, UPD=int(t in changes), INIT=0) | {s: v[t] for s, v in signals.items()})
    return seq


def check_resonator(rng, sg, n=12000):
    changes = {t: rng.randrange(1 << 15, 1 << 19) for t in range(0, n, 16)}
    xes = [rng.getrandbits(28) for _ in range(n)]
    res = Struct(RSN, params={'SG': sg}).run_cycles(resonator_inputs(150000, changes, n, XES=xes), save=['XFB', 'XS', 'SF', 'CF'])[START:]
    o0 = o1 = xfb = xs = bad = 0
    k = 150000
    for t, r in enumerate(res):
        k = changes.get(t - 2, k)
        ws, pr2, fbn = two.sums(o0, o1, k)
        bad += (signed(r['XFB'], 24), signed(r['XS'], 24), signed((r['SF'] + r['CF']) & M28, 28)) != (xfb, xs, fbn)
        o0, o1, xfb, xs = two.new_o0(o0, pr2, signed(xes[t], 28), sg), ws >> 4, ~(fbn >> 4), one.sx(ws >> 3, 24)
    return n, bad


def check_against_old(rng, sg, n=6000):
    """LDI_RSNTR6 is given x_in; LDI_RSNTR7 the 28-bit error that LDI_RSNTR6 formed inside."""
    changes = {t: rng.randrange(1 << 15, 1 << 19) for t in range(0, n, 16)}
    xin = [rng.randrange(-2**22, 2**22) & 0xffffff for _ in range(n)]
    old = Struct(OLD, params={'SG': sg}).run_cycles(resonator_inputs(150000, changes, n, XIN=xin), save=['XFB', 'XS', 'XES'])[START:]
    new = Struct(RSN, params={'SG': sg}).run_cycles(resonator_inputs(150000, changes, n, XES=[r['XES'] for r in old]), save=['XFB', 'XS'])[START:]
    return n, sum((a['XFB'], a['XS']) != (b['XFB'], b['XS']) for a, b in zip(old, new))


def control_inputs(rng, rule, updates):
    """k1 and k2, a new pair after period 5 of every 16, as LDI_UPDT gives them. k1: spells of jumps, creeping about the limit, or no change."""
    k1, k2, kind, rows = 150000, 200000, 0, []
    for u in range(updates):
        if u % 24 == 0: kind = rng.randrange(4)
        k1 += [0, rng.randrange(-60, 61), rng.randrange(-300, 301), rng.randrange(-40000, 40001)][kind]
        k1 = min(max(k1, 1 << 15), (1 << 19) - 1)
        if rng.random() < 0.3: k2 = min(max(k1 + rng.choice([65535, 65536, 65537, -65536, -65537, -65538, rng.randrange(-140000, 140000)]), 1 << 15), (1 << 19) - 1)
        rows.append((k1, k2))
    base = dict(K1=150000, K2=200000, CNT=15, RULE=rule, INIT=1, CLK=0)
    k = lambda t: rows[(t - 6) // 16] if t >= 6 else (150000, 200000)
    return [base] * START + [base | dict(K1=k(t)[0], K2=k(t)[1], CNT=(t + 15) & 15, INIT=0) for t in range(16 * updates)]


def check_control(rng, rule, updates=1500):
    seq = control_inputs(rng, rule, updates)
    res = Struct(CTL).run_cycles(seq, save=['GO'])[START:]
    ctl, bad, ones, turns = two.Control(two.CIRCUIT, (bool(rule & 1), bool(rule & 2)), np.int64(0)), 0, 0, 0
    before = int(ctl.go)
    for s, r in zip(seq[START:], res):
        go = int(ctl.go)
        bad += r['GO'] != go; ones += go; turns += go != before
        before = go
        ctl.step(s['CNT'], np.int64(s['K1']), np.int64(s['K2']))
    return len(res), bad, ones, turns


def main():
    rng, total = random.Random(2), 0
    n, bad = check_err(rng); total += bad
    print(f'1 LDI_ERR2: {n} random inputs, {bad} differences')
    for sg in (4, 5):
        n, bad = check_resonator(rng, sg); total += bad
        print(f'2 LDI_RSNTR7, G = 2^-{sg}: {n} periods, {bad} with a difference')
    for sg in (4, 5):
        n, bad = check_against_old(rng, sg); total += bad
        print(f'3 LDI_RSNTR7 against LDI_RSNTR6, G = 2^-{sg}: {n} periods, {bad} with a difference')
    for rule in range(4):
        n, bad, ones, turns = check_control(rng, rule); total += bad
        print(f'4 LDI_CTL2, RULE = {rule:02b}: {n} periods, {bad} with a difference; GO = 1 in {ones}, changes {turns} times')
    x = lambda bits: [rng.getrandbits(bits) for _ in range(150)]
    seqs = {ERR: [dict(XIN=a, SF1=b, CF1=c, SF2=d, CF2=e) for a, b, c, d, e in zip(x(24), x(28), x(28), x(28), x(28))],
            RSN: resonator_inputs(150000, {t: rng.randrange(1 << 15, 1 << 19) for t in range(0, 150, 16)}, 150, XES=x(28)), CTL: control_inputs(rng, 2, 20)}
    for net, seq in seqs.items():
        py, sw = (Struct(net, swift=w).run_cycles(seq) for w in (False, True))
        bad = sum(a[k] != b[k] for a, b in zip(py, sw) for k in a); total += bad
        print(f'5 Python against Swift, {net}: {len(seq)} periods, {len(py[0])} nets, {bad} differences')
    sys.exit(bool(total))


if __name__ == '__main__': main()
