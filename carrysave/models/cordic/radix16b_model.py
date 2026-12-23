"""Bit-exact model of the 24-bit two-stage sine and cosine generator ("version C", designer 2026-12-17): accumulator value in,
signed 24-bit X (cosine) and Y (sine) out. The method is that of models/cordic/radix16_model.py (docs/radix16_model.md):
tables, stage 1 (rotate by a digit d), stage 2 (rotate by the small angle r that is left). What is different here:
  - 24 phase bits instead of 20, and 23 fraction bits instead of 20 on every bus; the adder rows keep the same 23
  - stage 2 subtracts g*main/2^23, which corrects its amplitude growth r*r/2
  - the negative of v is ~v = -v - 1: the result is about half an LSB low, so this is symmetrical
Settings and texts: radix16b_model.yaml. Explained: docs/radix16b_model.md. Netlist: dsp/cordic/tst_cordic4.yml, checked by
tools/cordic24_check.py. Run from the CarrySave root:
  vy models/cordic/radix16b_model.py                     range check and output spectrum
  vy models/cordic/radix16b_model.py 1693607             every step of one phase, with its numbers
  vy models/cordic/radix16b_model.py 1693607 --debug     the same, then the debugger, stopped at the start of each step
Not modelled: clocks, registers and delays."""
import argparse, math, sys
from pathlib import Path
from string import Template
import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'lib')]
import radix16_model as r16
import step_by_step as sbs
setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())
PB, FR, RF = CFG['phase_bits'], CFG['frac'], CFG['r_frac']
ANG, DIG, GAIN = r16.ANG, r16.DIG, np.array(CFG['gain'], dtype=np.int64)


# ---- the tables and the angle ----
def tables():
    """X0, Y0: cosine and sine at the 16 slice centres; the amplitude centres the growth that the gain row leaves."""
    growth = (np.arange(len(GAIN)) + 0.5)**2 / 16       # r*r/2 in units of 2^-23, at the middle of each step of |r| >> 8
    left = growth - GAIN
    centre = (left.max() + left.min()) / 2
    amplitude = (1 - centre * 2.0**-23) * (1 - CFG['headroom'] * 2.0**-20)
    c = (np.arange(16) + 0.5) * 2 * math.pi / 128
    cosine = np.floor(np.cos(c) * amplitude * 2**FR + 0.5).astype(np.int64)
    sine = np.floor(np.sin(c) * amplitude * 2**FR + 0.5).astype(np.int64)
    return cosine, sine

def angle(fine):
    """|d|, sign of d (1 = negative) and r (14 bits, LSB 2^-21 rad) from the 17 fine phase bits."""
    z = fine - (1 << (PB - 8))                          # distance from the slice's middle
    zt = z >> (PB - 14)                                 # its top 7 bits choose d
    neg = (zt < 0).astype(np.int64)
    m = np.where(neg == 1, ~zt, zt)
    mag = sum((m >= t).astype(np.int64) for t in ANG['thresholds'])
    shifts = [s + RF - (PB - 20) for s in ANG['z_shifts']]
    rows = [z << n if n >= 0 else z >> -n for n in shifts]                  # z * 3217/256, in units of r's LSB
    a = 8192 * mag + r16.EXTRA[mag]                     # arcsin(|d|/256)
    const = (np.where(neg == 1, a, -a) << RF) + (1 << (RF - 1))
    total = sum(rows) + const
    r = total >> RF
    return mag, neg, r


# ---- the two rotations ----
def stage1(main, other, mag, sub):
    """main -/+ d*other/2^8 - d*d*main/2^17; sub = 1: the d part is subtracted."""
    row_a = (DIG['a'][mag] * other) >> 8                # |d| = a + b, or a - b
    row_b = (DIG['b'][mag] * other) >> 8
    sub_b = sub ^ DIG['b_neg'][mag]
    turn_a = np.where(sub == 1, -row_a, row_a)
    turn_b = np.where(sub_b == 1, -row_b, row_b)
    row_sq1 = (DIG['sq1'][mag] * main) >> 17            # d*d = sq1 + sq2 + sq3
    row_sq2 = (DIG['sq2'][mag] * main) >> 17
    row_sq3 = (DIG['sq3'][mag] * main) >> 17
    result = main + turn_a + turn_b - row_sq1 - row_sq2 - row_sq3
    return result

def stage2(main, other, r, sub):
    """main -/+ r*other/2^21 - g*main/2^23 - 1; sub = 1: the r part is subtracted."""
    n_digs = ANG['r_bits'] // 2                         # 7 digits of 2 bits
    bit = lambda k: (r >> k) & 1 if k >= 0 else 0 * r
    digs = [bit(2 * i - 1) + bit(2 * i) - 2 * bit(2 * i + 1) for i in range(n_digs)]
    rows = []
    for i, dig in enumerate(digs):
        size = (abs(dig) * other) >> (r16.U - 2 * i)
        minus = (dig < 0) ^ (sub == 1)
        rows.append(np.where(minus, -size, size))
    step = np.where(r < 0, ~r, r) >> 8                  # |r| in steps of 2^-13 rad, 0 to 17
    g = GAIN[step]
    gain_row = (g * main) >> 23
    result = main + sum(rows) - gain_row - 1            # -1: the gain row is inverted without its +1
    return result


# ---- the whole calculation ----
def run(acc, info=None):
    """acc: 36-bit accumulator values (numpy array). Returns X, Y, signed, 23 fraction bits."""
    P = np.asarray(acc, dtype=np.int64) >> (36 - PB)
    s0, s1, s2 = (P >> (PB - 3)) & 1, (P >> (PB - 2)) & 1, (P >> (PB - 1)) & 1
    sl = ((P >> (PB - 7)) & 15) ^ (15 * s0)
    fine = P & ((1 << (PB - 7)) - 1)
    TX, TY = tables()
    swap = s0 ^ s1
    X0 = np.where(swap == 1, TY[sl], TX[sl])
    Y0 = np.where(swap == 1, TX[sl], TY[sl])
    mag, neg, r = angle(fine)
    d_neg = neg ^ s1                                    # the rotation is reversed when s1 = 1
    X1 = stage1(X0, Y0, mag, d_neg ^ 1)
    Y1 = stage1(Y0, X0, mag, d_neg)
    X2 = stage2(X1, Y1, r, s1 ^ 1)
    Y2 = stage2(Y1, X1, r, s1)
    if info is not None: info.update(lo=int(min(X2.min(), Y2.min())), hi=int(max(X2.max(), Y2.max())))
    X3 = np.where((s2 ^ s1) == 1, ~X2, X2)
    Y3 = np.where(s2 == 1, ~Y2, Y2)
    return X3, Y3


# ---- measurements ----
def spectrum(X, Y, word):
    """Largest spur (dB relative to the tone) and signal-to-noise ratio (dB) of X + jY at frequency word/2^36: the tone is
    fitted and subtracted, no window; spurs on a 4 times finer frequency grid."""
    n = len(X)
    phase = (np.arange(n, dtype=object) * word % (1 << 36)).astype(float) / 2**36
    tone = np.exp(2j * np.pi * phase)
    x = X + 1j * Y
    a = (x * tone.conj()).mean()
    rest = x - a * tone
    spur = np.abs(np.fft.fft(rest, 4 * n)).max() / n / abs(a)
    return 20 * np.log10(spur), 10 * np.log10(abs(a)**2 / (abs(rest)**2).mean())

def report():
    """Range of X, Y over random phases, then the output spectrum at the frequencies in the settings."""
    info, n = {}, 1 << 22
    run(np.random.default_rng(1).integers(0, 1 << 36, n), info)
    print(setTmplt(CFG['texts']['range'], dict(n=n, **info)))
    assert 0 <= info['lo'] and info['hi'] < 1 << FR
    n = CFG['report']['samples']
    for word in CFG['report']['words']:
        acc = (np.arange(n, dtype=object) * word % (1 << 36)).astype(np.int64)
        spur, snr = spectrum(*run(acc), word)
        print(setTmplt(CFG['texts']['line'], dict(f=f'{word / 2**36:.5f}', spur=f'{spur:.1f}', snr=f'{snr:.1f}', n=n)))


# ---- the program ----
def main():
    """No phase given: the report. A phase: its steps; with --debug, the debugger too."""
    ap = argparse.ArgumentParser(description='24-bit two-stage sine and cosine generator: docs/radix16b_model.md')
    ap.add_argument('phase', nargs='?', type=int, help='one phase, 0 to 16777215: print every step of it')
    ap.add_argument('--debug', action='store_true', help='then step through it in the debugger (without a phase: the example)')
    ap.add_argument('--stops', default=','.join(CFG['example']['stops']), help='functions to stop in, separated by commas')
    a = ap.parse_args()
    if a.phase is None and not a.debug: return report()
    P = CFG['example']['phase'] if a.phase is None else a.phase
    if not 0 <= P < 1 << PB: ap.error('the phase must be 0 to 16777215')
    stops = [s for s in a.stops.split(',') if s]
    unknown = [s for s in stops if s not in sbs.def_lines(__file__)]
    if unknown: ap.error(f'no function {", ".join(unknown)}; there are: {", ".join(sbs.def_lines(__file__))}')
    acc = P << (36 - PB)                                # the accumulator value with this phase
    t = P * 2 * math.pi / (1 << PB)
    head = dict(P=P, deg=f'{P * 360 / (1 << PB):.5f}')
    end = dict(x=f'{math.cos(t) * 2**FR:.2f}', y=f'{math.sin(t) * 2**FR:.2f}')
    sbs.show_example(__file__, run, acc, CFG, head, end)
    if a.debug: sbs.debug(__file__, run, acc, stops, CFG['texts']['debug_head'])


if __name__ == '__main__':
    main()
