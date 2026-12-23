"""Struct of FILTER_3F (SIMLIB/dsp/filters/filter_3f.yml, its bench's INITK/INIT preamble) against
filter_3f_model.py run_seq('M4', ...): periods where OUT differs (route B step 4, docs/procedures/python_sim.md).
Usage (CarrySave root): vy models/filter_3/check_filter_3f.py [N]   N random X periods after the impulse (default 1000).
Inputs: an impulse X = 2^20 then 511 zeros (the step 1 response), then N random X in [-2^22, 2^22)."""
import random, sys, time
sys.path.insert(0, 'models/filter_3')
import filter_3f_model as F

t0 = time.time()
n = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
random.seed(7)
xs = [F.CFG['impulse']] + [0] * (F.CFG['cycles'] - 1) + [random.randrange(-(1 << 22), 1 << 22) for _ in range(n)]
s = F.Struct(F.SIM / 'dsp/filters/filter_3f.yml')
b = s.y['bench']; fx = dict(b['fixed']); pre = b['preamble']
res = s.run_cycles([{**fx, b['init']: 1, 'X': 0}] + [{**fx, 'X': 0, **p} for p in pre] + [{**fx, 'X': x & 0xFFFFFF} for x in xs])
got = [s.signed(r, 'OUT') for r in res][len(pre) + 1:]
ref = F.run_seq('M4', fx['COEFF'], xs, F.CFG['guard'])
bad = [i for i, (g, r) in enumerate(zip(got, ref)) if g != r]
print('periods', len(got), 'differences', len(bad), 'first', bad[:5], 'seconds', round(time.time() - t0, 1))
print('impulse OUT, periods 0-7: Struct', got[:8], 'model', ref[:8])
