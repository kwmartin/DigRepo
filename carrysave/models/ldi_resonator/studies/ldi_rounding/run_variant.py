"""Scratch: LDI_RSNTR3 in Struct with a rounding constant in the 3 low bits of ADD1/ADD2's state input (C).
usage: NAME ADD1_BITS ADD2_BITS   (e.g. r65 110 101); writes NAME.npz (O0_, O1_, XR, XQ per data vector)."""
import sys, re, numpy as np
from pathlib import Path
sys.path.insert(0, 'lib'); sys.path.insert(0, 'tools')
import analyze, arch_vectors
from arch_netlist import Struct
name, b1, b2 = sys.argv[1:4]
src = Path('/home/martin/IC_Design/Testbenches/NgSpice/SimLib/dsp/cmplx/ldi_rsntr3.yml')
t = src.read_text()
t = re.sub(r'file: (\S+?\.yml)', lambda m: f'file: {(src.parent / m.group(1)).resolve()}', t)   # absolute cell files
c1, c2 = '"{O1_[19], O1_[19:0], 3{Z}}"', '"{O0_[19], O0_[19:0], 3{Z}}"'
assert c1 in t and c2 in t
if b1 != '000': t = t.replace(c1, f'"{{O1_[19], O1_[19:0], 3\'b{b1}}}"')
if b2 != '000': t = t.replace(c2, f'"{{O0_[19], O0_[19:0], 3\'b{b2}}}"')
here = Path('results/ldi_rounding')   # its YAML copies and .npz records stay with the results; y = here / f'{name}.yml'; y.write_text(t)
an = {'yaml': str(y), 'set': {'fixed': {'KCOEF': 51652, 'CCOEF': 'round(sqrt(1 - (KCOEF/2**20)**2) * 2**19)'}, 'run': 16390}}
analyze.CFG['paths']['simlib'] = '/'                       # an['yaml'] is absolute
s = analyze.bench_struct(an); b = s.y['bench']
fx, pre = b['fixed'], b.get('preamble', [])
per = [{**fx, **{x: 1 for x in arch_vectors._inits(b)}}] + [{**fx, **p} for p in pre] + [dict(fx) for _ in range(b['run'])]
res = s.run_cycles(per)[1 + len(pre):]
sg = lambda v: v - (1 << 20) if v >> 19 else v
np.savez(here / f'{name}.npz', **{k: np.array([sg(r[k]) for r in res]) for k in ('O0_', 'O1_', 'XR', 'XQ')})
print(name, 'done', len(res))
