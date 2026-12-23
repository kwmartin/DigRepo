#!/usr/bin/env python3
"""Fills in every number of docs/Lookup_2Stage_DDFS.md (the algorithm of CORDIC4, the 24-bit sine and cosine generator) and of
its specification page docs/specs/sine_cosine_generator_24bit_spec.md, from their templates in docs/templates/.

    vy tools/ddfs_doc.py            (CarrySave root) model numbers and the gate-level runs, about 30 s
    vy tools/ddfs_doc.py --fast     model numbers only, about 3 s; the gate-level numbers from the last full run

Model numbers: models/cordic/radix16b_model.py (tables, angle split, examples, accuracy, spectrum). Gate-level numbers: the netlist
of tools/cordic24_check.yaml (static timing, power at four stimuli, cell counts, spectrum checked against the model's), saved in
results/tst_cordic4/ddfs_numbers.yaml. Settings and texts: tools/ddfs_doc.yaml. Explained: docs/ddfs_doc.md."""
import datetime, math, os, random, subprocess, sys, time
from pathlib import Path
from string import Template
import numpy as np
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / p) for p in ('lib', 'tools', 'models/cordic')]
import cordic24_check as chk                 # noqa: E402  (sets CARRYSAVE_SWIFT=1: Struct runs in Swift)
import radix16b_model as model               # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())
TXT = CFG['texts']
say = lambda key, **dct: print(setTmplt(TXT[key], dct), flush=True)
FR, PB = model.FR, model.PB
ONE, STEP, RAD = 2**FR, 360 / 2**PB, 2.0**-21          # 1.0 in X, Y; one phase step in degrees; r's unit in radians


# ---- formatting ----
def num(v, fmt='', plus=False):
    """v as text, a negative number with the minus sign −; plus: + before a positive one."""
    text = format(abs(v), fmt)
    sign = '−' if v < 0 and float(text.replace(',', '')) != 0 else ('+' if plus and v > 0 else '')
    return sign + text

deg = math.degrees                                      # radians to degrees


# ---- one phase, step by step ----
def stage1_rows(main, other, mag, sub):
    """The rows of stage 1 (model.stage1) with their signs, as (label, value); their sum is the result."""
    D = {k: int(v[mag]) for k, v in model.DIG.items()}
    rows = [('the coordinate itself', main)]
    sub_b = sub ^ D['b_neg']
    for key, s in (('a', sub), ('b', sub_b)):
        if D[key]:
            size = (D[key] * other) >> 8
            rows.append((f'⌊{D[key]}·other/2^8⌋', -size if s else size))
    for key in ('sq1', 'sq2', 'sq3'):
        if D[key]:
            rows.append((f'⌊{D[key]}·itself/2^17⌋', -((D[key] * main) >> 17)))
    return rows

def stage2_rows(main, other, r, sub):
    """Booth digits of r and the rows of stage 2 (model.stage2); the result = sum of rows - g row - 1."""
    bit = lambda k: (r >> k) & 1 if k >= 0 else 0
    digs = [bit(2 * i - 1) + bit(2 * i) - 2 * bit(2 * i + 1) for i in range(7)]
    rows = []
    for i, e in enumerate(digs):
        size = (abs(e) * other) >> (21 - 2 * i)
        rows.append(-size if (e < 0) ^ (sub == 1) else size)
    a = (~r if r < 0 else r) >> 8
    g = int(model.GAIN[a])
    return digs, rows, a, g, -((g * main) >> 23)

def example(P, n):
    """Every intermediate value of phase P, as text, keys prefixed e<n>_."""
    TX, TY = model.tables()
    s0, s1, s2 = (P >> 21) & 1, (P >> 22) & 1, (P >> 23) & 1
    k = (P >> 17) & 15
    sl = k ^ (15 * s0)
    fine = P & (2**17 - 1)
    swap = s0 ^ s1
    X0, Y0 = (int(TY[sl]), int(TX[sl])) if swap else (int(TX[sl]), int(TY[sl]))
    mag, neg, r = (int(v[0]) for v in model.angle(np.array([fine])))
    d = -mag if neg else mag
    a_units = 8192 * mag + int(model.r16.EXTRA[mag])
    dn = neg ^ s1
    rows1x, rows1y = stage1_rows(X0, Y0, mag, dn ^ 1), stage1_rows(Y0, X0, mag, dn)
    X1, Y1 = sum(v for _, v in rows1x), sum(v for _, v in rows1y)
    digs, rows2x, ga, g, grx = stage2_rows(X1, Y1, r, s1 ^ 1)
    _, rows2y, _, _, gry = stage2_rows(Y1, X1, r, s1)
    X2, Y2 = X1 + sum(rows2x) + grx - 1, Y1 + sum(rows2y) + gry - 1
    X, Y = (int(v[0]) for v in model.run(np.array([P << 12])))
    assert (X1, Y1, X2, Y2) == (int(model.stage1(*map(np.array, ([X0], [Y0], [mag], [dn ^ 1])))[0]),
                                int(model.stage1(*map(np.array, ([Y0], [X0], [mag], [dn])))[0]),
                                int(model.stage2(*map(np.array, ([X1], [Y1], [r], [s1 ^ 1])))[0]),
                                int(model.stage2(*map(np.array, ([Y1], [X1], [r], [s1])))[0]))
    assert X == (~X2 if s1 ^ s2 else X2) and Y == (~Y2 if s2 else Y2)
    A = P * 2 * math.pi / 2**PB
    theta = (P & (2**21 - 1)) * STEP
    z = fine - 65536
    turn = (math.copysign(a_units, d) + r) * RAD * (-1 if s1 else 1)
    e = dict(P=P, deg=f'{deg(A):.5f}', bits=f'{s2}{s1}{s0}', eighth=4 * s2 + 2 * s1 + s0, theta=f'{theta:.2f}',
             phi=f'{(45 - theta if s0 else theta):.2f}', k=k, sl=sl, centre=f'{(sl + 0.5) * 2.8125:.5f}', fine=fine,
             swap=swap, rev=s1, invx=s1 ^ s2, invy=s2, TX=int(TX[sl]), TY=int(TY[sl]), X0=X0, Y0=Y0,
             at0=f'{deg(math.atan2(Y0, X0)):.2f}', z=num(z), zdeg=num(z * STEP, '.5f'), zdegp=num(z * STEP, '.5f', True),
             zt=num(z >> 10), m=(~(z >> 10) if z < 0 else z >> 10), d=num(d), dang=num(deg(math.asin(d / 256)), '.5f'),
             a=a_units, z3217=f'{z * 3217 / 4096:.2f}', r=num(r), rang=num(deg(r * RAD), '.5f'),
             turn=num(deg(turn), '.5f', True) + ('° (backwards: REV = 1)' if s1 else '°'),
             X1=X1, Y1=Y1, ga=ga, g=g, growth=f'{r * r / 2**20:.2f}', X2=X2, Y2=Y2, at2=f'{deg(math.atan2(Y2, X2)):.2f}',
             X=num(X), Y=num(Y), Xinv=(f' (= ~{X2})' if s1 ^ s2 else ''), Yinv=(f' (= ~{Y2})' if s2 else ''),
             ex=num(math.cos(A) * ONE, '.2f'), ey=num(math.sin(A) * ONE, '.2f'),
             lowx=f'{math.cos(A) * ONE - X:.0f}', lowy=f'{math.sin(A) * ONE - Y:.0f}',
             digs=', '.join(num(v) for v in digs),
             digsum=' '.join((num(v * 4**i) if i == 0 else ('− ' if v < 0 else '+ ') + str(abs(v * 4**i)))
                             for i, v in enumerate(digs) if v))
    e['s1_rows'] = '\n'.join(setTmplt(TXT['s1_row'], dict(label=lx, x=num(vx, plus=i > 0), y=num(vy, plus=i > 0)))
                             for i, ((lx, vx), (_, vy)) in enumerate(zip(rows1x, rows1y)))
    rows = [setTmplt(TXT['s2_row'], dict(i='', e='', w='the coordinate itself', x=X1, y=Y1))]
    rows += [setTmplt(TXT['s2_row'], dict(i=i, e=num(v), w=num(v * 4**i), x=num(x, plus=True), y=num(y, plus=True)))
             for i, (v, x, y) in enumerate(zip(digs, rows2x, rows2y))]
    rows.append(setTmplt(TXT['s2_row'], dict(i='', e='', w=f'g row, ⌊{g}·itself/2^23⌋', x=num(grx), y=num(gry))))
    rows.append(setTmplt(TXT['s2_row'], dict(i='', e='', w='the missing +1', x='−1', y='−1')))
    e['s2_rows'] = '\n'.join(rows).replace('|  |', '| |')
    th, D = model.ANG['thresholds'], {k: int(v[mag]) for k, v in model.DIG.items()}
    e['mcmp'] = (f'≥ {th[mag - 1]}' if mag else '') + (' but ' if 0 < mag < len(th) else '') + (f'< {th[mag]}' if mag < len(th) else '')
    e['dp'] = num(d, plus=True)
    e['ddec'] = (f"{mag} = {D['a']} {'−' if D['b_neg'] else '+'} {D['b']}" if D['b'] else f"{mag} = {D['a']}") + \
                f", d² = {mag * mag} = " + ' + '.join(str(D[q]) for q in ('sq1', 'sq2', 'sq3') if D[q])
    e['odd'] = ' (odd: mirrored)' if s0 else ''
    e['slx'] = f' (= {k} xor 15)' if s0 else ''
    e['deg2'] = f'{deg(A):.2f}'
    e['c90'] = f'{90 - (sl + 0.5) * 2.8125:.5f}'
    e['sum_deg'] = f'{float(e["centre"]) + deg(math.asin(d / 256)) + deg(r * RAD):.5f}'
    return {f'e{n}_{key}': str(v) for key, v in e.items()}


# ---- numbers of the model ----
def model_numbers():
    N = {}
    TX, TY = model.tables()
    for half, ks in (('a', range(8)), ('b', range(8, 16))):
        rows = [setTmplt(TXT['table_row'], dict(head=h, cells=' | '.join(f(i) for i in ks))) for h, f in
                (('sl', str), ('centre', lambda i: f'{(i + 0.5) * 2.8125:.5f}°'), ('TX', lambda i: str(TX[i])), ('TY', lambda i: str(TY[i])))]
        rows.insert(1, '|---' * 9 + '|')
        N[f'tab_{half}'] = '\n'.join(rows)
    growth = (np.arange(len(model.GAIN)) + 0.5)**2 / 16
    left = growth - model.GAIN
    N.update(centre=f'{(left.max() + left.min()) / 2}', left_lo=f'{left.min():.2f}', left_hi=f'{left.max():.2f}',
             left_half=f'{(left.max() - left.min()) / 2:.1f}', headroom_units=model.CFG['headroom'] * 8)
    fine = np.arange(1 << 17)
    mag, neg, r = model.angle(fine)
    z, d = fine - 65536, np.where(neg == 1, -mag, mag)
    rows = []
    for k in range(7):
        s = d == k
        ang = deg(math.asin(k / 256))
        rows.append(setTmplt(TXT['d_row'], dict(d=k, z0=num(z[s].min()), z1=z[s].max(), g0=num(z[s].min() * STEP, '.4f'),
                                                g1=f'{z[s].max() * STEP:.4f}', ang=f'{ang:.5f}°' if k else '0°',
                                                a=8192 * k + int(model.r16.EXTRA[k]))))
    N['d_rows'] = '\n'.join(rows)
    exact = z * 2 * math.pi / 2**PB - np.arcsin(d / 256)
    N.update(extra=', '.join(str(int(v)) for v in model.r16.EXTRA), thresholds=', '.join(map(str, model.ANG['thresholds'])),
             per_d=f'{2**PB / (2 * math.pi * 256):.1f}', per_d10=f'{2**PB / (2 * math.pi * 256) / 1024:.2f}',
             r_lo=num(int(r.min())), r_hi=int(r.max()), r_lo_deg=num(deg(r.min() * RAD), '.4f'),
             r_hi_deg=num(deg(r.max() * RAD), '.4f', True), r_margin=f'{8192 / max(-r.min(), r.max()):.1f}',
             r_err=f'{np.abs(r * RAD - exact).max() / 1e-7:.2f}', unit_rad=f'{RAD / 1e-7:.2f}',
             unit_deg=f'{deg(RAD):.7f}', step_deg=f'{STEP:.7f}')
    rmax = max(-int(r.min()), int(r.max())) * RAD
    N.update(rho=f'{rmax:.5f}', sin_err=f'{(rmax - math.sin(rmax)) / 1e-9:.1f}', cos_err=f'{(1 - math.cos(rmax)) / 1e-6:.1f}',
             growth_max=f'{rmax**2 / 2 * ONE:.0f}', a_max=int(((~r.min()) >> 8)))
    cos_err = max((1 - k * k / 2**17 - math.sqrt(1 - k * k / 2**16)) * ONE for k in range(7))
    N['cos1_err'] = f'{cos_err:.2f}'
    info, n = {}, CFG['random_phases']
    acc = np.random.default_rng(1).integers(0, 1 << 36, n)
    X, Y = model.run(acc, info)
    t = (acc >> (36 - PB)) * 2 * math.pi / 2**PB
    ex, ey = X - np.cos(t) * ONE, Y - np.sin(t) * ONE
    N.update(n_random=f'{n:,}', ex_lo=num(ex.min(), '.1f'), ex_hi=num(ex.max(), '.1f', True), ey_lo=num(ey.min(), '.1f'),
             ey_hi=num(ey.max(), '.1f', True), hi=info['hi'])
    words = list(model.CFG['report']['words'])
    rng = np.random.default_rng(CFG['spurs']['seed'])
    more = [int(v) | 1 for v in rng.integers(1 << 26, 1 << 35, CFG['spurs']['more'])]
    spec, ns = [], model.CFG['report']['samples']
    for w in words + more:
        a = (np.arange(ns, dtype=object) * w % (1 << 36)).astype(np.int64)
        spec.append(model.spectrum(*model.run(a), w))
    spurs, snrs = zip(*spec)
    N.update(n_spur=len(spec), sfdr=f'{-max(spurs):.1f}', snr=f'{min(snrs):.1f}', samples=f'{ns:,}',
             density=num(-min(snrs) - 90, '.1f'), density0=num(-min(snrs) - 90, '.0f'),
             truncation=f'{6.02 * PB:.1f}', f3=', '.join(f'{w / 2**36:.5f}' for w in words),
             words3=f'{words[0]}, {words[1]} and {words[2]}',
             f3b=f'{words[1] / 2**36:.5f}', n_more=CFG['spurs']['more'],
             spurs3=', '.join(num(s, '.1f') for s in spurs[:3]), snrs3=', '.join(f'{v:.1f}' for v in snrs[:3]))
    for n_, P in enumerate(CFG['examples'], 1):
        N.update(example(P, n_))
    N['_words'], N['_spurs'] = words, spurs[:3]
    return N


# ---- numbers of the gate-level circuit ----
def find(tree, cell):
    """The node of the first instance of cell in the power tree (depth first)."""
    if tree.get('cell') == cell: return tree
    for c in tree.get('children', []):
        hit = find(c, cell)
        if hit: return hit
    return None

def gate_numbers(words):
    G = CFG['gate']
    net = ROOT / chk.CFG['netlist']
    f = chk.Flat(net)
    cells = {b: [lf for lf in f.leaves if lf.name.startswith(p + '/')] for b, p in G['blocks'].items()}
    out = dict(cells={b: len(v) for b, v in cells.items()}, flops={b: sum(lf.model == 'flop' for lf in v) for b, v in cells.items()})
    out['cells']['all'], out['flops']['all'] = len(f.leaves), sum(lf.model == 'flop' for lf in f.leaves)
    banks = chk.ct.stages(f.name, f, [])[0]                  # register to register: FRQ from a register on the same clock
    out['timing'] = {}
    for b, p in G['blocks'].items():
        k = max((k for k in banks if k.startswith(p + '/')), key=lambda k: banks[k]['need'])
        out['timing'][b] = {q: round(float(banks[k][q]), 1) for q in ('late', 'clock', 'setup', 'need')}
    s = chk.Struct(net)
    out['spectrum'] = []
    for w in words:
        x, y = chk.simulate(s, [w] * (model.CFG['report']['samples'] + 10))
        out['spectrum'].append(round(float(model.spectrum(x[10:], y[10:], w)[0]), 1))
    rnd = random.Random(G['random']['seed'])
    for _ in range(G['random']['skip']): rnd.randrange(1 << 36)
    n = chk.CFG['periods']
    runs = dict(random=[rnd.randrange(1 << 36) for _ in range(n)], **{f'spec_{c}': [w] * n for c, w in zip('abc', words)})
    out['power'] = {}
    for label, ws in runs.items():
        assert not chk.power(f.name, net, label, ws), f'tp_run failed: {label}'
        d = ROOT / chk.CFG['out'] / f.name.lower()
        tree = yaml.safe_load((d / 'power_tree.yaml').read_text())
        per = tree['per_ps']
        uw = lambda node, part='total': node[part] / per * 1e3
        row = dict(total=uw(tree['tree']), leak=uw(tree['tree'], 'leakage'))
        for key, cell in G['parts'].items():
            node = find(tree['tree'], cell)
            row[key], row[key + '_leak'] = uw(node), uw(node, 'leakage')
        out['power'][label] = {k: round(float(v), 3) for k, v in row.items()}
    out['date'] = datetime.date.today().isoformat()
    return out

def gate_text(g, N):
    """The gate-level numbers as text for the templates."""
    t, p, G = g['timing'], g['power'], CFG['gate']
    pb, pr, ghz = p['spec_b'], p['random'], G['clock_ghz']
    scale = lambda P, L: ((P - L) * ghz + L) / 1000
    T = dict(cells=f"{g['cells']['all']:,}", flops=g['flops']['all'], cells_acc=g['cells']['ACCUM6'], cells_c6=f"{g['cells']['CORDIC6']:,}",
             flops_acc=g['flops']['ACCUM6'], flops_c6=g['flops']['CORDIC6'],
             lat_acc=G['latency']['ACCUM6'], lat_c6=G['latency']['CORDIC6'], lat=sum(G['latency'].values()),
             late=t['CORDIC6']['late'], clk=t['CORDIC6']['clock'], setup=t['CORDIC6']['setup'], need=t['CORDIC6']['need'],
             need_acc=t['ACCUM6']['need'], fmax=f"{1e3 / t['CORDIC6']['need']:.1f}", fmax2=f"{1e3 / t['CORDIC6']['need']:.2f}",
             fmax_acc=f"{1e3 / t['ACCUM6']['need']:.1f}", fmax_c6=f"{1e3 / t['CORDIC6']['need']:.1f}",
             p_acc=f"{pb['acc'] / 1000:.2f}", p_c6=f"{pb['c6'] / 1000:.1f}", p_all=f"{pb['total'] / 1000:.1f}",
             p_a=f"{p['spec_a']['total'] / 1000:.1f}", p_c=f"{p['spec_c']['total'] / 1000:.1f}", leak=f"{pb['leak'] / 1000:.1f}",
             q_acc=f"{scale(pb['acc'], pb['acc_leak']):.1f}", q_c6=f"{scale(pb['c6'], pb['c6_leak']):.1f}",
             q_all=f"{scale(pb['total'], pb['leak']):.1f}", ghz=ghz,
             r_rot=f"{pr['rot'] / 1000:.2f}", r_tx=f"{pr['tx'] / 1000:.2f}", r_ty=f"{pr['ty'] / 1000:.2f}",
             r_acc=f"{pr['acc'] / 1000:.2f}", r_rest=f"{(pr['total'] - pr['rot'] - pr['tx'] - pr['ty'] - pr['acc']) / 1000:.2f}",
             r_all=f"{pr['total'] / 1000:.2f}", gate_date=g['date'])
    T['spec_date'] = datetime.date.fromisoformat(g['date']).strftime('%-d %B %Y')
    T['scale_eq'] = f"({T['p_all']} − {T['leak']}) × {ghz} + {T['leak']} = {T['q_all']}"
    return T


# ---- the program ----
def main():
    fast = '--fast' in sys.argv
    say('start', what='model numbers' + ('' if fast else ', then the gate-level runs'))
    t0 = time.time()
    N = model_numbers()
    say('model', s=f'{time.time() - t0:.1f}')
    saved = ROOT / CFG['saved']
    if fast:
        g = yaml.safe_load(saved.read_text())
        say('fast', path=CFG['saved'], date=g['date'])
    else:
        t0 = time.time()
        g = gate_numbers(N['_words'])
        saved.write_text(yaml.safe_dump(g, sort_keys=False))
        say('gate', s=f'{time.time() - t0:.0f}', path=CFG['saved'])
        for w, s, m in zip(N['_words'], g['spectrum'], N['_spurs']):
            assert abs(s - m) < 0.05, f'gate-level spectrum {s} differs from the model {m:.1f}'
            say('spec_same', f=f'{w / 2**36:.5f}', spur=num(s, '.1f'))
    N.update(gate_text(g, N))
    for tmpl, out in CFG['documents']:
        text = setTmplt((ROOT / tmpl).read_text(), N)
        old = (ROOT / out).read_text() if (ROOT / out).exists() else ''
        (ROOT / out).write_text(text)
        say('wrote', path=out, same='unchanged' if text == old else 'changed')
    folder, src, pdf = CFG['pdf']
    env = dict(os.environ, SOURCE_DATE_EPOCH=CFG['pdf_epoch'], FORCE_SOURCE_DATE='1')      # the same PDF for the same text
    subprocess.run(['pandoc', src, '-o', pdf, '--pdf-engine=pdflatex'], cwd=ROOT / folder, env=env, check=True)
    say('pdf', path=f'{folder}/{pdf}')


if __name__ == '__main__':
    main()
