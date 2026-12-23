"""Spectrum of every 24-bit variant studied on 2026-12-17 (docs/cordic_evaluation.md, "24 bits"); about 10 s. CarrySave root:
  vy models/cordic/studies/cordic_24bit/variants_report.py
Columns: largest spur of 12 output frequencies, SNR, largest and smallest result, range of r. ph = phase bits."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from variants_model import *
N = 65536
rng = np.random.default_rng(3)
FR = [848387982, 8483885321, 21588860646] + [int(v) | 1 for v in rng.integers(1 << 26, 1 << 35, 9)]
acc = [((np.arange(N, dtype=object) * f) % (1 << 36)).astype(np.int64) for f in FR]
W = dict(tab=23, mid=23, out=23, pb=24)
a = (np.arange(18) + .5)**2 / 16
def G(k):
    k = np.array(k); d = a - k; return k.astype(np.int64), (d.max() + d.min()) / 2
G1 = G([0]*7+[2]+[4]*3+[8]*4+[16]*3)
G2 = G([0]*8+[4]*4+[8]*4+[16]*2)                 # three gates: a4, a3&a2, a3&~a2
G3 = G([0]*8+[8]*8+[16]*2)
V = [('as built: 20 ph, 21-bit', {}), ('20 ph, 24-bit', dict(W, pb=20)), ('20 ph, 24-bit, butterfly', dict(W, pb=20, bf=True)),
     ('gain G1', dict(W, gc=G1)), ('gain G2', dict(W, gc=G2)), ('gain G3 (2 selects)', dict(W, gc=G3)),
     ('G2, arcsin as now', dict(W, gc=G2, coarse=True)),
     ('G2, coarse, ~v', dict(W, gc=G2, coarse=True, inv='not')),
     ('VERSION C: G2, coarse, ~v, no +1', dict(W, gc=G2, coarse=True, inv='not', bias=(0, -1))),
     ('G2, coarse, ~v, +1', dict(W, gc=G2, coarse=True, inv='not', bias=(0, 1))),
     ('G1, coarse, ~v, no +1', dict(W, gc=G1, coarse=True, inv='not', bias=(0, -1))),
     ('VERSION A: no gain, coarse, ~v', dict(W, coarse=True, inv='not')),
     ('butterfly, coarse', dict(W, bf=True, coarse=True)),
     ('VERSION B: butterfly, coarse, ~v', dict(W, bf=True, coarse=True, inv='not')),
     ('21-bit, 22 ph, coarse', dict(pb=22, coarse=True)),
     ('21-bit, 24 ph, coarse', dict(pb=24, coarse=True))]
for name, kw in V:
    info, res = {}, []
    for f, c in zip(FR, acc):
        X, Y = run(c, info=info, **kw); res.append(spec(X, Y, f, N))
    s, q = zip(*res)
    print(f'{name:38s} worst spur {max(s):7.1f}  SNR {min(q):6.1f}..{max(q):6.1f} max {info["mx"]:.7f} min {info["mn"]} r {info["r"]}', flush=True)
