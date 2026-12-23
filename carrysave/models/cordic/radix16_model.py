"""Bit-exact model of the Cordic rotation done in two stages after the X0/Y0 tables, in place of the 14 butterflies of
models/cordic/butterfly_model.py:
  stage 1: rotate by the angle whose sine is d/256, d = -6..6 from the top 7 bits of the fine angle z
           X1 = X0 - d*Y0/2^8 - d*d*X0/2^17     Y1 = Y0 + d*X0/2^8 - d*d*Y0/2^17
  stage 2: rotate by what is left, r (14 bits, LSB 2^-21 rad)
           X2 = X1 - r*Y1/2^21                  Y2 = Y1 + r*X1/2^21
Every sum is formed as the hardware would: shifted copies (rows), negative ones inverted with their +1 put in a free
carry bit, carry-save adders, then one carry-propagate adder, all modulo 2^width. Settings, widths and texts:
radix16_model.yaml beside this file. Explained, with a worked example: docs/radix16_model.md. Run from the CarrySave root:
  vy models/cordic/radix16_model.py                    the checks and the accuracy table
  vy models/cordic/radix16_model.py 105850             every step of one phase, with its numbers
  vy models/cordic/radix16_model.py 105850 --debug     the same, then the debugger, stopped at the start of each step
Not modelled: clocks, registers, delays and the phase accumulator. P is the 20-bit phase ACM[19:0]."""
import argparse, math, sys
from pathlib import Path
from string import Template
import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'lib')]
import step_by_step as sbs
setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)
CFG = yaml.safe_load((HERE / 'radix16_model.yaml').read_text())
ANG, DIG = CFG['angle'], {k: np.array(v, dtype=np.int64) for k, v in CFG['digit'].items()}
EXTRA = np.array(ANG['arcsin_extra'], dtype=np.int64)
U = ANG['units']
ONE = 1 << 20                                   # one turn in phase units, and the unit of the reported errors


# ---- adders ----
def signed(v, w):
    v = v & ((1 << w) - 1)
    return v - ((v >> (w - 1)) << w)

def csa(a, b, c, w, inj=0):
    """Carry-save adder: sum + carry = a + b + c + inj (mod 2^w); inj (0 or 1) uses the free carry bit 0."""
    total = a ^ b ^ c
    carry = (a & b) | (a & c) | (b & c)
    return total, ((carry << 1) & ((1 << w) - 1)) | inj

def add_rows(rows, ones, w):
    """Sum of rows and of the single bits `ones` (mod 2^w), signed."""
    rows, ones = [r & ((1 << w) - 1) for r in rows], list(ones)
    while len(rows) > 2:
        nxt, k = [], len(rows) // 3
        for i in range(k):
            nxt += csa(*rows[3 * i:3 * i + 3], w, ones.pop() if ones else 0)
        rows = nxt + rows[3 * k:]
    cin = ones.pop() if ones else 0
    assert not ones, 'more +1 bits than free carry positions: one more row is needed'
    return signed(rows[0] + rows[1] + cin, w)


# ---- tables and the angle path ----
def tables(frac, drop=0):
    """X0, Y0 entries; amplitude 1 - drop*2^-20."""
    c = (np.arange(16) + 0.5) * 2 * math.pi / 128
    s = (1 - 2.0 ** CFG['table']['gain_log2'] / 4) * (1 - drop / ONE) * 2 ** frac
    return np.floor(np.cos(c) * s + 0.5).astype(np.int64), np.floor(np.sin(c) * s + 0.5).astype(np.int64)

def angle(P):
    """|d|, sign of d (1 = negative), r."""
    z = signed((P & 0x1FFF) ^ 0x1000, 13)       # ACM[12:0] - 4096: bit 12 inverted
    zt = z >> 6
    neg = (zt < 0).astype(np.int64)
    m = np.where(neg == 1, ~zt, zt)
    mag = sum((m >= t).astype(np.int64) for t in ANG['thresholds'])
    f = ANG['frac']
    a = 8192 * mag + EXTRA[mag]                 # arcsin(|d|/256)
    const = (np.where(neg == 1, a, -a) << f) + (1 << (f - 1))       # one word per d, the rounding bit below it
    rows = [z << (f + s) for s in ANG['z_shifts']] + [const]
    total = add_rows(rows, [], ANG['r_bits'] + f)
    r = total >> f
    return mag, neg, r


# ---- the two rotations ----
def copy(v, gain, shift, fi, F):
    """gain*v*2^-shift, v with fi fraction bits, truncated to F fraction bits."""
    n = F - fi - shift
    return (gain * v) << n if n >= 0 else (gain * v) >> -n

def finish(main, terms, fi, F, fo):
    """main + sum of terms (row, 1 = subtract), rounded from F to fo fraction bits. Returns (value, rows, fits?)."""
    w, rnd = F + 1, 1 << (F - fo - 1)
    rows = [(main << (F - fi)) + (rnd if fo >= fi else 0)]          # the rounding bit fits below main's LSB
    rows += [np.where(n == 1, ~t, t) for t, n in terms]
    if fo < fi: rows.append(np.full_like(main, rnd))                # it does not: a row of its own
    s = add_rows(rows, [n for _, n in terms], w)
    true = (main << (F - fi)) + rnd + sum(np.where(n == 1, -t, t) for t, n in terms)
    result = s >> (F - fo)
    return result, len(rows), s == true

def stage1(X, Y, mag, neg, fi, fo, F):
    F = fi + 17 if F == 'full' else F
    one = np.ones_like(X)
    def half(main, other, sgn):
        row_a = copy(other, DIG['a'][mag], 8, fi, F)            # |d| = a + b, or a - b
        row_b = copy(other, DIG['b'][mag], 8, fi, F)
        sub_b = sgn ^ DIG['b_neg'][mag]
        row_sq1 = copy(main, DIG['sq1'][mag], 17, fi, F)        # d*d = sq1 + sq2 + sq3
        row_sq2 = copy(main, DIG['sq2'][mag], 17, fi, F)
        row_sq3 = copy(main, DIG['sq3'][mag], 17, fi, F)
        t = [(row_a, sgn), (row_b, sub_b), (row_sq1, one), (row_sq2, one), (row_sq3, one)]
        return finish(main, t, fi, F, fo)
    out_x = half(X, Y, neg ^ 1)
    out_y = half(Y, X, neg)
    return out_x, out_y

def stage2(X, Y, r, rev, fi, fo, F):
    """Radix-4 Booth recoding of r: digit i = r[2i-1] + r[2i] - 2*r[2i+1], in -2..2, weight 4^i."""
    F = fi + U if F == 'full' else F
    bit = lambda k: (r >> k) & 1 if k >= 0 else np.zeros_like(r)
    digs = [bit(2 * i - 1) + bit(2 * i) - 2 * bit(2 * i + 1) for i in range(ANG['r_bits'] // 2)]
    def half(main, other, flip):
        t = []
        for i, g in enumerate(digs):
            row = copy(other, np.abs(g), U - 2 * i, fi, F)
            sub = (g < 0).astype(np.int64) ^ flip
            t.append((row, sub))
        return finish(main, t, fi, F, fo)
    out_x = half(X, Y, rev ^ 1)
    out_y = half(Y, X, rev)
    return out_x, out_y

def run(P, info=None, name=None, **widths):
    """P: phases, 20 bits = one turn (numpy array). widths: tab, mid, out, row1, row2, drop, each by default the
    designer's choice (`chosen:` in the YAML). Returns X, Y with `out` fraction bits."""
    tab, mid, out, row1, row2, drop = ({**CFG['chosen'], **widths}[k] for k in ('tab', 'mid', 'out', 'row1', 'row2', 'drop'))
    P = np.asarray(P, dtype=np.int64)
    s0, s1, s2 = (P >> 17) & 1, (P >> 18) & 1, (P >> 19) & 1
    sl = np.where(s0 == 1, ((P >> 13) & 15) ^ 15, (P >> 13) & 15)
    TX, TY = tables(tab, drop)
    swap = s0 ^ s1                              # the one swap, before the rotation (docs/future_work.md section 8)
    X0, Y0 = np.where(swap == 1, TY[sl], TX[sl]), np.where(swap == 1, TX[sl], TY[sl])
    mag, neg, r = angle(P)                      # rotation reversed when SECTOR[1] = 1: only the row signs change
    (X1, n1, ok1), (Y1, _, ok2) = stage1(X0, Y0, mag, neg ^ s1, tab, mid, row1)
    (X2, n2, ok3), (Y2, _, ok4) = stage2(X1, Y1, r, s1, mid, out, row2)
    if info is not None:
        k = 2.0 ** (20 - out)
        info.update(rows=(n1, n2), over=sum(int((~ok).sum()) for ok in (ok1, ok2, ok3, ok4)),
                    rng=(min(X2.min(), Y2.min()) * k, max(X2.max(), Y2.max()) * k))
    X3, Y3 = np.where((s2 ^ s1) == 1, -X2, X2), np.where(s2 == 1, -Y2, Y2)
    return X3, Y3


# ---- checks and measurements ----
def direct(P):
    """The same arithmetic written as formulas (no rows), 20 fraction bits, for checking run(). Returns X, Y, d, r."""
    s0, s1, s2 = (P >> 17) & 1, (P >> 18) & 1, (P >> 19) & 1
    sl = np.where(s0 == 1, ((P >> 13) & 15) ^ 15, (P >> 13) & 15)
    TX, TY = tables(20)
    X0, Y0 = np.where(s0 != s1, TY[sl], TX[sl]), np.where(s0 != s1, TX[sl], TY[sl])
    z = (P & 8191) - 4096
    m = np.where(z < 0, -1 - (z >> 6), z >> 6)
    d = np.searchsorted(ANG['thresholds'], m, side='right') * np.where(z < 0, -1, 1)
    r = ((3217 * z + 128) >> 8) - 8192 * d - np.sign(d) * EXTRA[abs(d)]
    q = 1 - 2 * s1                              # rotation direction
    X1 = (X0 * 2**17 - 512 * q * d * Y0 - d * d * X0 + 2**16) >> 17
    Y1 = (Y0 * 2**17 + 512 * q * d * X0 - d * d * Y0 + 2**16) >> 17
    X2, Y2 = (X1 * 2**21 - q * r * Y1 + 2**20) >> 21, (Y1 * 2**21 + q * r * X1 + 2**20) >> 21
    return X2 * (1 - 2 * (s1 ^ s2)), Y2 * (1 - 2 * s2), d, r

def check_csa(n=2000, w=24):
    from TwosCmpltLib import TwoCmplt, csA3
    v = np.random.default_rng(1).integers(0, 1 << w, (n, 3))
    bad = 0
    for a, b, c in v.tolist():
        s, cy = csA3(*(TwoCmplt(k, nbits=w) for k in (a, b, c)))
        bad += (s.val, cy.val) != csa(a, b, c, w)
    return bad, n

def measure(P, X, Y, frac, drop=0):
    k = 2.0 ** (20 - frac)
    a = P * 2 * math.pi / ONE
    A = ONE - drop
    e = np.concatenate([X * k - np.cos(a) * A, Y * k - np.sin(a) * A])
    def spur(v, tone):
        f = np.abs(np.fft.fft(v))
        t = f[1]
        f[tone] = 0
        return 20 * math.log10(f.max() / t)
    return dict(mx=f'{abs(e).max():7.2f}', rms=f'{math.sqrt((e**2).mean()):6.3f}', mean=f'{e.mean():+7.3f}',
                spc=f'{spur(X + 1j * Y, [1]):9.1f}', spx=f'{spur(X.astype(float), [1, ONE - 1]):7.1f}')


# ---- one phase, step by step (lib/step_by_step.py) ----
def show_example(P):
    """Print every step of one phase: the names are the program's own variables, the numbers those of this run."""
    a = P * 2 * math.pi / ONE
    head = dict(P=P, deg=f'{P * 360 / ONE:.4f}')
    end = dict(x=f'{math.cos(a) * ONE:.2f}', y=f'{math.sin(a) * ONE:.2f}')
    sbs.show_example(__file__, run, P, CFG, head, end)

def debug(P, stops):
    """Run one phase in Python's debugger, stopped at the start of run and at each function named in stops."""
    sbs.debug(__file__, run, P, stops, CFG['texts']['debug_head'])


# ---- the program ----
def report():
    """The checks, and the accuracy of every variant."""
    assert [round(math.asin(k / 256) * 2**U) - 8192 * k for k in range(7)] == EXTRA.tolist()
    assert (DIG['a'] + DIG['b'] * (1 - 2 * DIG['b_neg'])).tolist() == list(range(7))
    assert (DIG['sq1'] + DIG['sq2'] + DIG['sq3']).tolist() == [k * k for k in range(7)]
    import butterfly_model as bm
    P, txt, w = np.arange(ONE), CFG['texts'], 24
    xd, yd, d, rd = direct(P)
    x, y = run(P, row1='full', row2='full', drop=0)
    bad, n = check_csa()
    print(setTmplt(txt['checks'], dict(n=ONE, csa=bad, ncsa=n, rbad=int((angle(P)[2] != rd).sum()),
                                       xybad=int(((x != xd) | (y != yd)).sum()),
                                       drng=f'{d.min()}..{d.max()}', rrng=f'{rd.min()}..{rd.max()}')))
    print(setTmplt(txt['header'], dict(n=ONE, name=f'{"variant":{w}s}')))
    def show(name, X, Y, frac, rows='-', over='-', rng='-', drop=0):
        print(setTmplt(txt['row'], dict(name=f'{name:{w}s}', rows=f'{rows:>5s}', over=f'{over:>6s}', rng=rng,
                                        **measure(P, X, Y, frac, drop))))
    a = P * 2 * math.pi / ONE
    show('exact, rounded to 20', *(np.floor(f(a) * ONE + 0.5) for f in (np.cos, np.sin)), 20)
    X, Y = bm.run(P)
    X1, Y1 = bm.run(P & 0x1FFFF)                # first eighth-turn: no swap or inversion after the butterflies
    show('14 butterflies', X, Y, 20, rng='%d..%d' % (min(X1.min(), Y1.min()), max(X1.max(), Y1.max())))
    for v in CFG['variants']:
        info = {}
        X, Y = run(P, info=info, **v)
        show(v['name'], X, Y, v['out'], '%d+%d' % info['rows'], str(info['over']), '%.0f..%.0f' % info['rng'], v.get('drop', 0))

def main():
    """No phase given: the checks and the table. A phase: its steps; with --debug, the debugger too."""
    ap = argparse.ArgumentParser(description='Two-stage Cordic rotation: docs/radix16_model.md')
    ap.add_argument('phase', nargs='?', type=int, help='one phase, 0 to 1048575: print every step of it')
    ap.add_argument('--debug', action='store_true', help='then step through it in the debugger (without a phase: the example)')
    ap.add_argument('--stops', default=','.join(CFG['example']['stops']), help='functions to stop in, separated by commas')
    a = ap.parse_args()
    if a.phase is None and not a.debug: return report()
    P = CFG['example']['phase'] if a.phase is None else a.phase
    if not 0 <= P < ONE: ap.error('the phase must be 0 to 1048575')
    stops = [s for s in a.stops.split(',') if s]
    unknown = [s for s in stops if s not in sbs.def_lines(__file__)]
    if unknown: ap.error(f'no function {", ".join(unknown)}; there are: {", ".join(sbs.def_lines(__file__))}')
    show_example(P)
    if a.debug: debug(P, stops)


if __name__ == '__main__':
    main()
