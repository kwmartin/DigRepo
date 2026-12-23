"""Bit-exact model of the Cordic2b (old butterFly) and Cordic3 (new butterFlyR) datapaths of
/home/Dropbox/programming/Swift/TwosCmplt/Examples, to compute the examples of docs/ButterFly_Updates.md
(run from the CarrySave root: vy models/cordic/butterfly_model.py; checked bit for bit against the Swift Cordic3
output tools/Cordic3.dat, 71,715 periods, 0 differences, 2026-12-13).
Variants switch the three changes on one at a time: zbits (extra Z fraction bits), consts (per-stage atan),
rnd (rounded shifts)."""
import math, sys
import numpy as np

RES = '/home/Dropbox/programming/Swift/TwosCmplt/Examples/Resources/'
XT = [int(l, 16) for l in open(RES + 'Xtable.dat').read().split()]
YT = [int(l, 16) for l in open(RES + 'Ytable.dat').read().split()]
NST, K0 = 14, 5

def consts(zbits, per_stage):
    if per_stage:
        return [round(math.atan(2.0 ** -(j + K0)) * 2 ** (20 + zbits) / (2 * math.pi)) for j in range(NST)]
    start = math.atan(2.0 ** -K0) * 2 ** (20 + zbits) / (2 * math.pi)       # 5213.4925 for zbits = 0
    return [round(start / 2 ** j) for j in range(NST)]

def run(P, zbits=3, per_stage=True, rnd=True, trace=None):
    """P: phase(s), 20 bits = one turn (numpy array or int). Returns X, Y (ints, 2^20 = 1.0)."""
    P = np.asarray(P, dtype=np.int64)
    sector = (P >> 17) & 7
    b0, b1, b2 = sector & 1, (sector >> 1) & 1, (sector >> 2) & 1
    slct = (P >> 13) & 0xF
    slct = np.where(b0 == 1, slct ^ 0xF, slct)
    xt, yt = np.array(XT), np.array(YT)
    X = np.where(b0 == 1, yt[slct], xt[slct]).astype(np.int64)
    Y = np.where(b0 == 1, xt[slct], yt[slct]).astype(np.int64)
    Z = (P & ((1 << 13) - 1)) << zbits
    Z = np.where(b0 == 1, Z - (1 << (13 + zbits)), Z)
    rot = consts(zbits, per_stage)
    for j in range(NST):
        k = j + K0
        half = (1 << (k - 1)) if rnd else 0
        Ysh, Xsh = (Y + half) >> k, (X + half) >> k
        pos = Z >= 0
        if trace is not None:
            trace.append(dict(k=k, rot=rot[j], X=int(X), Y=int(Y), Z=int(Z), Xsh=int(Xsh), Ysh=int(Ysh), pos=bool(pos)))
        X, Y, Z = np.where(pos, X - Ysh, X + Ysh), np.where(pos, Y + Xsh, Y - Xsh), np.where(pos, Z - rot[j], Z + rot[j])
    if trace is not None:
        trace.append(dict(k=None, X=int(X), Y=int(Y), Z=int(Z)))
    X, Y = np.where(b1 == 1, Y, X), np.where(b1 == 1, X, Y)
    X = np.where((b2 ^ b1) == 1, -X, X)
    Y = np.where(b2 == 1, -Y, Y)
    return X, Y

def ideal(P):
    a = 2 * np.pi * np.asarray(P, dtype=np.float64) / 2 ** 20
    return np.round(2 ** 20 * np.cos(a)).astype(np.int64), np.round(2 ** 20 * np.sin(a)).astype(np.int64)

if __name__ == '__main__':
    P = np.arange(1 << 20)
    xi, yi = ideal(P)
    for name, kw in [('old (Cordic2b)', dict(zbits=0, per_stage=False, rnd=False)),
                     ('+ zbits only', dict(zbits=3, per_stage=False, rnd=False)),
                     ('+ per-stage consts only', dict(zbits=0, per_stage=True, rnd=False)),
                     ('+ rounding only', dict(zbits=0, per_stage=False, rnd=True)),
                     ('zbits + consts', dict(zbits=3, per_stage=True, rnd=False)),
                     ('new (Cordic3)', dict(zbits=3, per_stage=True, rnd=True))]:
        x, y = run(P, **kw)
        ex, ey = x - xi, y - yi
        print(f'{name:26s} X max|e| {abs(ex).max():3d} mean {ex.mean():+.3f} sd {ex.std():.3f} | '
              f'Y max|e| {abs(ey).max():3d} mean {ey.mean():+.3f} sd {ey.std():.3f}')
