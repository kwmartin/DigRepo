"""Checks the netlist LDI_RSNTR6 (dsp/ldi/ldi_rsntr6.yml) against the integer model `resonator` of ldi_adapt1_model.py while k changes.
Run from the CarrySave root:  vy models/ldi_resonator/check_ldi_rsntr6.py
1. k changes every 16 periods, by small or full-range steps; random or sine input at amplitudes 0.5 and 0.01; XFB, XE, XS and the table compared
2. UPD every 2 periods (the fastest possible), and KCOEF changing without UPD, which must have no effect
3. k constant: the same outputs as LDI_RSNTR5
4. Python and Swift: every net"""
import math, random, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'lib')]
from arch_netlist import Struct
from ldi_adapt1_model import resonator

NET, OLD = 'dsp/ldi/ldi_rsntr6.yml', 'dsp/ldi/ldi_rsntr5.yml'
OUT = ['XFB', 'XE', 'XS']
BASE = dict(XIN=0, KCOEF=0, O0_ST=0, O1_ST=0, UPD=0, INITK=0, INIT=0, CLK=0)
START = 4                                               # first period without INIT


def stimulus(xin, k0, changes, idle=None):
    """changes: {period of xin: new k}, UPD in that period; idle: {period: KCOEF without UPD}. k0 is loaded during INIT."""
    seq = [dict(BASE, KCOEF=k0, INITK=1, INIT=1), dict(BASE, KCOEF=k0, UPD=1, INIT=1)] + [dict(BASE, KCOEF=k0, INIT=1)] * (START - 2)
    k = k0
    for t, x in enumerate(xin):
        k = changes.get(t, (idle or {}).get(t, k))
        seq.append(dict(BASE, XIN=x & 0xffffff, KCOEF=k, UPD=int(t in changes)))
    return seq + [dict(BASE, KCOEF=k)]


def expected(xin, k0, changes):
    """Outputs of the model, and the k of the table, in each period; a change in period t is used from t + 2 on."""
    a = o = 0
    k, rows, ks = k0, [], []
    for t, x in enumerate(xin):
        k = changes.get(t - 2, k)
        a, o, xe, xs, xfb = resonator(x, a, o, k, 4)
        rows.append((xfb, xe, xs)); ks.append(k)
    return rows, ks


def compare(s, xin, k0, changes, idle=None):
    res = s.run_cycles(stimulus(xin, k0, changes, idle), save=OUT + ['KC'])
    rows, ks = expected(xin, k0, changes)
    signed = lambda v: v - (1 << 24) if v >> 23 else v
    bad = sum(tuple(signed(r[n]) for n in OUT) != e for r, e in zip(res[START + 1:], rows))             # outputs one period later
    table = sum(any((r['KC'] >> 24 * z) & 0xffffff != z * k for z in range(16)) for r, k in zip(res[START:], ks))
    return len(rows), bad, table


def main():
    s, rng = Struct(NET), random.Random(1)
    total = [0, 0, 0]
    def add(name, *args):
        r = compare(s, *args)
        for i in range(3): total[i] += r[i]
        print(f'{name}: {r[0]} periods, {len(args[2])} changes of k; periods with a different output {r[1]}, with a different table {r[2]}')
    n = 3200
    for amp in (0.5, 0.01):
        noise = [rng.randrange(-int(amp * 2**23), int(amp * 2**23)) for _ in range(n)]
        sine = [round(amp * 2**23 * math.cos(2 * math.pi * 0.0156 * t)) for t in range(n)]
        for name, xin in (('random', noise), ('sine', sine)):
            k, small = 102902, {}
            for t in range(0, n, 16):
                k = min(max(k + rng.randrange(-3000, 3001), 32768), 2**19 - 1); small[t] = k
            add(f'1 {name} {amp}, small steps', xin, 102902, small)
            add(f'1 {name} {amp}, any k', xin, 102902, {t: rng.randrange(1, 2**19) for t in range(0, n, 16)})
    add('2 UPD every 2 periods', noise, 102902, {t: rng.randrange(1, 2**19) for t in range(0, n, 2)})
    add('2 KCOEF moves without UPD', noise, 102902, {1600: 300001}, {t: rng.randrange(1, 2**19) for t in range(3, n, 16) if t != 1603} | {1601: 300001})
    print('total:', *total)

    pulse = [0] * 10 + [2**22] + [0] * 2000
    old_in = [dict({k: v for k, v in BASE.items() if k != 'UPD'}, KCOEF=102902, INITK=int(t == 0), INIT=1) for t in range(18)]
    old_in += [{k: v for k, v in q.items() if k != 'UPD'} for q in stimulus(pulse, 102902, {})[START:]]
    old = Struct(OLD).run_cycles(old_in, save=OUT)[18:]
    new = s.run_cycles(stimulus(pulse, 102902, {}), save=OUT)[START:]
    d3 = sum(a != b for a, b in zip(old, new))
    print(f'3 constant k, LDI_RSNTR5 against LDI_RSNTR6: {len(new)} periods, {d3} differences')

    seq = stimulus(noise[:200], 102902, {t: rng.randrange(1, 2**19) for t in range(0, 200, 16)})
    py, sw = (Struct(NET, swift=w).run_cycles(seq) for w in (False, True))
    d4 = sum(a[k] != b[k] for a, b in zip(py, sw) for k in a)
    print(f'4 Python against Swift: {len(seq)} periods, {len(py[0])} nets, {d4} differences')
    sys.exit(bool(total[1] or total[2] or d3 or d4))


if __name__ == '__main__': main()
