"""tc_arch_parity — the CarrySave side of the Rust port's verification: Python `Struct`
(lib/arch_netlist.py) against the Rust `archsim_run` binary over every structural YAML in
SimLib dsp/ that Struct reads (the swift_struct.py / julia_struct.py set), the family's
stimulus recipe (random.Random(1), 200 periods, INIT/R high in the first 3), both modes, plus
the gate-level pass (use_models=False, 30 periods) for the four gate cells. 0 differences
required; written 2026-12-11 when the Rust port joined the family. Run from anywhere:

    /home/Dropbox/programming/Python/lib/venv312/bin/python3 tools/tc_arch_parity.py

The Rust side must be built first (cargo build in /home/Dropbox/programming/Rust/TwosCmplt_Lib;
the debug binary is what this script runs — `--release` for timing work).
"""
import json, random, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, '/home/Dropbox/programming/Python/CarrySave/lib')
import yaml
from arch_netlist import Struct

SIMLIB = Path('/home/martin/IC_Design/Testbenches/NgSpice/SimLib')
BIN = '/home/Dropbox/programming/Rust/TwosCmplt_Lib/target/debug/archsim_run'
GATE_CELLS = ('CSA16_A3', 'CSA28_A3', 'KM_CS_MULT4', 'LDI_RSNTR4')

def structural_ymls():
    out = []
    for f in sorted((SIMLIB / 'dsp').rglob('*.yml')):
        y = yaml.safe_load(f.read_text())
        if isinstance(y, dict) and 'instances' in y and not y.get('block', {}).get('top'):
            out.append(f)
    return out

def rust_run(s, seq, mode, use_models=True):
    req = {'yml': str(Path(s.path).resolve()), 'use_models': use_models, 'mode': mode, 'save': None,
           'inputs': [{k: format(inp[k] & ((1 << s.width[k]) - 1), 'x') for k in s.inputs if k in inp} for inp in seq]}
    rq, out = '/tmp/req_full.json', '/tmp/out_full.txt'
    open(rq, 'w').write(json.dumps(req))
    r = subprocess.run([BIN, rq, out], capture_output=True, text=True)
    if r.returncode != 0:
        print(f'  {s.name}: binary failed: {r.stderr.strip()[:200]}', flush=True)
        return None
    lines = open(out).read().split('\n')
    names = lines[0].split()
    return [dict(zip(names, (int(h, 16) for h in ln.split()))) for ln in lines[1:] if ln]

def check(files, n, use_models=True):
    nbad = 0
    rnd = random.Random(1)
    for f in files:
        try:
            s = Struct(f, use_models=use_models)
        except Exception as e:
            print(f'{f}: Struct cannot read it ({str(e)[:80]}); skipped', flush=True)
            continue
        seq = [{k: rnd.getrandbits(s.width[k]) for k in s.inputs} for _ in range(n)]
        for k in range(min(3, n)):
            seq[k].update({x: 1 for x in ('INIT', 'R') if x in s.inputs})
        for mode in ('cycles', 'steps'):
            t0 = time.time()
            py = s._run_cycles_py(seq) if mode == 'cycles' else [s.step(i, {})[0] for i in seq]
            t1 = time.time()
            rs = rust_run(s, seq, mode, use_models)
            t2 = time.time()
            if rs is None:
                nbad += 1
                continue
            bad = [(k, x) for k, (a, b) in enumerate(zip(py, rs)) for x in a if a[x] != b.get(x)]
            if len(py) != len(rs):
                bad.append((min(len(py), len(rs)), 'periods'))
            rel = f.relative_to(SIMLIB) if f.is_relative_to(SIMLIB) else f.name
            tag = f'{mode}{" gate" if not use_models else ""}'
            print(f'{s.name} ({rel}) {tag}: {n} periods, {len(py[0])} nets, {len(bad)} differences;'
                  f' Python {1000*(t1-t0)/n:.2f} ms, Rust {1000*(t2-t1)/n:.3f} ms per period'
                  ' (Rust incl. start-up)'
                  + (f'; first: period {bad[0][0]} net {bad[0][1]}' if bad else ''), flush=True)
            nbad += bool(bad)
    return nbad

files = structural_ymls()
print(f'{len(files)} structural netlists found', flush=True)
nb = check(files, 200)
gate = [f for f in files if yaml.safe_load(f.read_text()).get('block', {}).get('name') in GATE_CELLS]
nb += check(gate, 30, use_models=False) if gate else 0
print(f'TOTAL {len(files)} structural + {len(gate)} gate-level netlists, {nb} with differences', flush=True)
sys.exit(1 if nb else 0)
