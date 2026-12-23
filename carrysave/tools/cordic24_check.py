#!/usr/bin/env python3
"""Checks the 24-bit sine and cosine generator (dsp/cordic/tst_cordic4.yml: ACCUM6 + CORDIC6) against its model
models/cordic/radix16b_model.py, then measures spectrum, shortest clock period and power.

    vy tools/cordic24_check.py [--all]      (CarrySave root; about 1 minute; --all adds every one of the 2^24 phases, some minutes, in the background)

1. Function: a new random frequency word each clock, every clock compared with the model.
   --all: the rotation and the tables' values at all 2^24 phases, registers as wires.
2. Spectrum of the netlist's own output at the model's three frequencies.
3. Static timing of each register bank and 4. power, beside the built 21-bit generator TST_CORDIC3, with the same stimulus.
Settings and texts: tools/cordic24_check.yaml. Exit 1 on any difference or failed timing run."""
import contextlib, io, os, random, re, sys
from pathlib import Path
from string import Template
import numpy as np
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / p) for p in ('lib', 'tools', 'models/cordic')]
os.environ.setdefault('CARRYSAVE_SWIFT', '1')
import cordic_struct_check as csc            # noqa: E402
import cordic_timing as ct                   # noqa: E402
import radix16b_model as model               # noqa: E402
import tp_run                                # noqa: E402
from arch_netlist import Struct              # noqa: E402
from tp_netlist import Flat                  # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())
OUT, M24 = ROOT / CFG['out'], (1 << 24) - 1
say = lambda key, **dct: print(setTmplt(CFG['texts'][key], dct), flush=True)


def simulate(s, words):
  """X, Y (signed) of the generator, one frequency word per clock; INIT in the first."""
  out = s.run_cycles([dict(FRQ=int(w), INIT=int(i == 0)) for i, w in enumerate(words)], save=['X0_', 'Y0_'])
  v = np.array([[int(o['X0_']), int(o['Y0_'])] for o in out], dtype=np.int64)
  return np.where(v >> 23 & 1, v - (1 << 24), v).T


def clocked(s, words):
  """Clocks in which the netlist differs from the model. The accumulator's low 16 bits reach the phase one clock after the
  high 20 (their carry is registered, as in ACCUM5): the same thing for a constant word, not for a changing one."""
  w = np.array([0] + words[1:], dtype=np.int64)
  high, low = np.cumsum(w >> 16), np.cumsum(w & 0xFFFF)
  acc = ((high[1:] << 16) + low[:-1]) & ((1 << 36) - 1)
  X, Y = model.run(acc)
  x, y = simulate(s, words)
  first = CFG['latency'] + 2                  # acc[i] is in the phase register in period i + 2
  n = len(words) - first
  return int(((x[first:] != X[:n]) | (y[first:] != Y[:n])).sum()), n


def all_phases(s, chunk=1 << 17):
  TX, TY = model.tables()
  bad, info = 0, dict(lo=1 << 30, hi=0)
  for a in range(0, 1 << 24, chunk):
    P = np.arange(a, a + chunk)
    s0, s1, s2 = (P >> 21) & 1, (P >> 22) & 1, (P >> 23) & 1
    sl, swap = ((P >> 17) & 15) ^ (15 * s0), s0 != s1
    o = csc.evaluate(s, dict(ZP=P & 0x1FFFF, REV=s1, INVX=s1 ^ s2, INVY=s2, INIT=0 * P, X0=np.where(swap, TY[sl], TX[sl]),
                             Y0=np.where(swap, TX[sl], TY[sl])), chunk)
    part = {}
    X, Y = model.run(P << 12, part)
    bad += int(((o['X'] != X & M24) | (o['Y'] != Y & M24)).sum())
    info = dict(lo=min(info['lo'], part['lo']), hi=max(info['hi'], part['hi']))
    if (a + chunk) % (1 << 21) == 0: say('progress', done=(a + chunk) >> 21, of=8, bad=bad)
  return bad, info


def timing(name, f):
  say('size', name=name, ff=sum(x.model == 'flop' for x in f.leaves), all=len(f.leaves))
  worst = {}
  for k, r in ct.stages(name, f, ['FRQ', 'INIT'])[0].items():
    k = re.sub(r'_\d+$', '', k)
    if k not in worst or r['need'] > worst[k]['need']: worst[k] = r
  for k in sorted(worst, key=lambda k: -worst[k]['need'])[:CFG['banks']]:
    say('bank', bank=k, **{q: f'{float(worst[k][q]):.1f}' for q in ('late', 'clock', 'setup', 'need')})


def power(name, netlist, label, words):
  n, per = len(words), CFG['per_ps']
  spcs = [dict(tm=0, vls=[['CLK', 0], ['VDD', 1], ['VSS', 0], ['INIT', 1], ['FRQ', words[0]]])]
  spcs += [dict(tm=f'{t + 0.1}*PER', vls=[['INIT', 0], ['FRQ', words[t]]]) for t in range(1, n)]
  spec = OUT / f'{name.lower()}_{label}.yml'
  spec.write_text(yaml.safe_dump(dict(module=name, Constants=dict(PER=per), FinishTime=f'{n}*PER', TimeSpcs=spcs), sort_keys=False))
  argv, sys.argv = sys.argv, ['tp_run.py', str(netlist), str(spec), '--periods', '0', '--swift', '--no-reg-activity']
  tp_run.CFG['out_dir'] = CFG['out']
  log, code = io.StringIO(), 0
  with contextlib.redirect_stdout(log):
    try: code = tp_run.main()
    except SystemExit as e: code = e.code
  sys.argv = argv
  spec.with_suffix('.log').write_text(log.getvalue())
  p = yaml.safe_load((OUT / name.lower() / 'power.yaml').read_text())
  say('power', name=name, label=label, uw=f"{p['mean_power_uW']:.0f}", per=per, leak=f"{p['mean_energy_fJ']['leakage'] / per * 1000:.0f}")
  return bool(code)


def main():
  OUT.mkdir(parents=True, exist_ok=True)
  new, built = ROOT / CFG['netlist'], ROOT / CFG['built']
  s, rnd = Struct(new), random.Random(1)
  bad, n = clocked(s, [rnd.randrange(1 << 36) for _ in range(CFG['clocked'])])
  say('clocked', name='TST_CORDIC4', bad=bad, n=n)
  if '--all' in sys.argv:
    b, info = all_phases(Struct(ROOT / CFG['rotation']))
    say('all', name='CORDIC_R16B', bad=b, n=1 << 24, **info)
    bad += b
  for w in model.CFG['report']['words']:
    n = model.CFG['report']['samples']
    x, y = simulate(s, [w] * (n + 10))
    spur, snr = model.spectrum(x[10:], y[10:], w)
    say('spectrum', name='TST_CORDIC4', f=f'{w / 2**36:.5f}', spur=f'{spur:.1f}', snr=f'{snr:.1f}')
  for name, net in (('TST_CORDIC3', built), ('TST_CORDIC4', new)): timing(name, Flat(net))
  n = CFG['periods']
  for label, words in (('random', [rnd.randrange(1 << 36) for _ in range(n)]), ('tone', [CFG['tone']] * n)):
    for name, net in (('TST_CORDIC3', built), ('TST_CORDIC4', new)): bad += power(name, net, label, words)
  sys.exit(1 if bad else 0)


if __name__ == '__main__':
  main()
