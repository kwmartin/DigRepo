"""Generalised bit-exact model of the two-stage generator (study of 2026-12-17, docs/cordic_evaluation.md "24 bits"). acc: 36-bit accumulator values.
pb phase bits used; R: r's LSB is 2^-R rad; tab/mid/out: fraction bits of the buses; F1/F2: of the adder rows;
bf: final butterfly by 2^-10, sign from r; gc=(table, centre): gain-correction row in stage 2; inv: exact or ~v."""
import sys, math
import numpy as np
sys.path[:0] = ['models/cordic', 'lib', 'tools']
import radix16_model as rm
D = rm.DIG


def tables(frac, gain):
    c = (np.arange(16) + .5) * 2 * math.pi / 128
    return [np.floor(f(c) * gain * 2**frac + .5).astype(np.int64) for f in (np.cos, np.sin)]


def copy(v, g, n):
    return (g * v) << n if n >= 0 else (g * v) >> -n


def fin(main, terms, fi, F, fo, bias=0):
    s = (main << (F - fi)) + sum(np.where(n == 1, -t, t) for t, n in terms)
    return (s + ((1 << (F - fo - 1)) if F > fo else bias)) >> (F - fo)


def run(acc, pb=20, R=21, tab=20, mid=20, out=20, F1=23, F2=23, drop=4, bf=False, gc=None, inv='exact', bias=(0, 0),
        info=None, coarse=False):
    P = acc >> (36 - pb)
    s0, s1, s2 = (P >> (pb - 3)) & 1, (P >> (pb - 2)) & 1, (P >> (pb - 1)) & 1
    k = pb - 7
    sl = ((P >> k) & 15) ^ (15 * s0)
    z = (P & ((1 << k) - 1)) - (1 << (k - 1))
    m = z >> (k - 7)
    neg = (m < 0).astype(np.int64)
    m = np.where(neg == 1, ~m, m)
    mag = sum((m >= t).astype(np.int64) for t in rm.ANG['thresholds'])
    AF = 24 - (R - 7)                                   # fraction bits of r in the 24-bit angle adder (R=21: 10, 23: 8)
    if R == 21 and pb == 20: AF = 8                     # as built
    rows = [copy(z, 1, p - 8 + 8 - 8 + AF + (R - 21) - (pb - 20)) for p in (11, 10, 7, 4, 0)]
    if R == 21 and pb == 20: asn = np.array([8192 * i + rm.EXTRA[i] for i in range(7)], dtype=np.int64) << AF
    else: asn = np.array([round(math.asin(i / 256) * 2**(R + AF)) for i in range(7)], dtype=np.int64)
    if coarse: asn = np.array([8192 * i * 2**(R - 21) + rm.EXTRA[i] for i in range(7)], dtype=np.int64) << AF
    r = (sum(rows) + np.where(neg == 1, asn[mag], -asn[mag]) + (1 << (AF - 1))) >> AF
    g = 1 - 2.0**-17.74 / 4
    if bf:
        sg = (r < 0).astype(np.int64)
        r = r - np.where(sg == 1, -1, 1) * (1 << (R - 10))
        g = (1 - (2430 / 2**21)**2 / 4) * (1 - 2.0**-21)
    if gc is not None:
        ar = np.where(r < 0, ~r, r) >> (R - 13)         # |r| in units of 2^-13 rad, 0..17
        kk = gc[0][ar]
        g = 1 - gc[1] * 2.0**-23
    TX, TY = tables(tab, g * (1 - drop / 2**20))
    sw = s0 ^ s1
    X0, Y0 = np.where(sw == 1, TY[sl], TX[sl]), np.where(sw == 1, TX[sl], TY[sl])
    one, n1 = np.ones_like(P), neg ^ s1

    def h1(M, O, sgn):
        t = [(copy(O, D['a'][mag], F1 - tab - 8), sgn), (copy(O, D['b'][mag], F1 - tab - 8), sgn ^ D['b_neg'][mag])]
        t += [(copy(M, D[q][mag], F1 - tab - 17), one) for q in ('sq1', 'sq2', 'sq3')]
        return fin(M, t, tab, F1, mid, bias[0])
    X1, Y1 = h1(X0, Y0, n1 ^ 1), h1(Y0, X0, n1)
    bit = lambda i: (r >> i) & 1 if i >= 0 else 0 * r
    dg = [bit(2 * i - 1) + bit(2 * i) - 2 * bit(2 * i + 1) for i in range((R - 7) // 2)]

    def h2(M, O, flip):
        t = [(copy(O, abs(q), F2 - mid - R + 2 * i), (q < 0).astype(np.int64) ^ flip) for i, q in enumerate(dg)]
        if gc is not None: t.append((copy(M, kk, F2 - mid - 23), one))
        return fin(M, t, mid, F2, out, bias[1])
    X2, Y2 = h2(X1, Y1, s1 ^ 1), h2(Y1, X1, s1)
    if bf:                                              # direction: that of r's sign, reversed when s1
        q = np.where((sg ^ s1) == 1, -1, 1)
        X2, Y2 = X2 - q * (Y2 >> 10), Y2 + q * (X2 >> 10)
    if info is not None:
        info.update(r=(int(r.min()), int(r.max())), mx=int(max(X2.max(), Y2.max())) / 2**out, mn=int(min(X2.min(), Y2.min())))
    q = (lambda v: -v) if inv == 'exact' else (lambda v: ~v)
    return np.where((s2 ^ s1) == 1, q(X2), X2), np.where(s2 == 1, q(Y2), Y2)


def spec(X, Y, frq, n):
    """Largest spur (dBc) and SNR (dB): tone fitted and subtracted, no window, as tools/doc_figures.py."""
    x = X + 1j * Y
    t = np.exp(2j * np.pi * ((np.arange(n, dtype=object) * frq) % (1 << 36)).astype(float) / 2**36)
    a = (x * t.conj()).mean()
    e = x - a * t
    f = np.abs(np.fft.fft(e, 4 * n)) / n / abs(a)
    return 20 * np.log10(f.max()), -10 * np.log10((abs(e)**2).mean() / abs(a)**2)
