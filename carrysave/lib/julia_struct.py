"""Struct (lib/arch_netlist.py) simulated by its Julia port, ArchStruct in
/home/Dropbox/programming/julia/TwosCmpltLib (archsim/src/ArchStruct.jl): the same two's
complement operations, checked net by net, period by period. The Julia peer of the Swift port
(ArchSim); the port pattern and the check protocol: docs/procedures/swift_sim.md. The Julia
program is a comparison peer — Struct keeps running in Python (no CARRYSAVE_JULIA hand-over).

  vy lib/julia_struct.py status           can Julia be used now? (model names Julia knows)
  vy lib/julia_struct.py check [YML...]   Python against Julia on random inputs (default: every
                                          structural YAML in SimLib dsp/ that Struct reads);
                                          0 differences required; then the gate-level pass
                                          (CSA16_A3, CSA28_A3, KM_CS_MULT4, LDI_RSNTR4,
                                          use_models=False, 30 periods, as swift_sim.md section 3)

Run from the CarrySave root. Julia runs as `julia --project=archsim archsim/run.jl REQ OUT`
(the ArchSim-style JSON request / hex-text response of ArchSimRun.swift), with JULIA_BINDIR
removed and JULIA_DEPOT_PATH set, so it works whatever the shell's julia environment is.
"""
import json
import os
import random
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from copy_folders import local            # noqa: E402
JULIA_PROJ = local('/home/Dropbox/programming/julia/TwosCmpltLib')
SIMLIB = local('/home/martin/IC_Design/Testbenches/NgSpice/SimLib')
JULIA_EXE = 'julia'
# the PackageCompiler sysimage (archsim/build_sysimage.jl) when built: removes the per-process
# JIT; absent it, run.jl still works, just slower to start
SYSSO = JULIA_PROJ / 'archsim' / 'archstruct_sysimage.so'
JBASE = [JULIA_EXE, '--startup-file=no'] + (['-J', str(SYSSO)] if SYSSO.exists() else [])
GATE_CELLS = ('CSA16_A3', 'CSA28_A3', 'KM_CS_MULT4', 'LDI_RSNTR4')
JENV = dict(os.environ)
JENV.pop('JULIA_BINDIR', None)          # the inherited value may point at a broken install
JENV.pop('JULIA_DEPOT_PATH', None)      # then Julia uses ~/.julia
JENV['ARCHJL_STRICT'] = '1'             # the fast Julia path must not fall back silently:
                                        # runRequest re-throws, so a failure shows as a difference


def structural_ymls():
    """Every structural YAML in SimLib dsp/ that Struct reads (as swift_struct.py)."""
    out = []
    for f in sorted((SIMLIB / 'dsp').rglob('*.yml')):
        y = yaml.safe_load(f.read_text())
        if isinstance(y, dict) and 'instances' in y and not y.get('block', {}).get('top'):
            out.append(f)
    return out


def status():
    """(True, '') when Julia can be used: run.jl starts and knows every Python model."""
    sys.path.insert(0, str(HERE))
    from arch_netlist import MODELS, SEQ
    r = subprocess.run(JBASE + ['--project=archsim', 'archsim/run.jl', '--models'],
                       cwd=JULIA_PROJ, capture_output=True, text=True, env=JENV)
    if r.returncode != 0:
        why = (r.stderr.strip().splitlines() or ['exit status %d' % r.returncode])[-1][:300]
        return False, f'Julia could not be used: {why}'
    miss = sorted((set(MODELS) | set(SEQ)) - set(r.stdout.split()))
    if miss:
        return False, f'models in lib/arch_netlist.py that the Julia port lacks: {", ".join(miss)}'
    return True, ''


def julia_run(s, seq, how, save):
    """ArchStruct on Struct s: how = 'cycles' (run_cycles from the empty state) or 'steps'
    (step(inp, {}) each); returns one dict per period, or None (with the reason on stderr)."""
    masks = {k: (1 << s.width[k]) - 1 for k in s.inputs}
    req = {'yml': str(Path(s.path).resolve()), 'use_models': s.use_models, 'mode': how, 'save': save,
           'inputs': [{k: format(inp[k] & masks[k], 'x') for k in s.inputs if k in inp} for inp in seq]}
    with tempfile.TemporaryDirectory(prefix='archjl_') as d:
        rq, out = Path(d) / 'req.json', Path(d) / 'out.txt'
        rq.write_text(json.dumps(req))
        r = subprocess.run(JBASE + ['--project=archsim', 'archsim/run.jl',
                                    str(rq), str(out)], cwd=JULIA_PROJ, capture_output=True,
                           text=True, env=JENV)
        if r.returncode != 0:
            why = (r.stderr.strip().splitlines() or ['exit status %d' % r.returncode])[-1][:300]
            print(f'julia_struct: {s.name}: Julia could not simulate it ({why})', file=sys.stderr, flush=True)
            return None
        lines = out.read_text().split('\n')
    names = lines[0].split()
    return [dict(zip(names, (int(h, 16) for h in ln.split()))) for ln in lines[1:] if ln]


def check(files, n, use_models=True):
    """Python against Julia on random inputs: every net of every period. Returns the number of
    netlists that differ. The inputs and the reset start are exactly swift_struct.py's."""
    sys.path.insert(0, str(HERE))
    from arch_netlist import Struct
    ok, why = status()
    if not ok:
        print(f'julia_struct: {why}'); return len(files)
    nbad, rnd = 0, random.Random(1)
    for f in files:
        try:
            s = Struct(f, use_models=use_models)
        except Exception as e:
            print(f'{f}: Struct cannot read it ({str(e)[:80]}); skipped'); continue
        seq = [{k: rnd.getrandbits(s.width[k]) for k in s.inputs} for _ in range(n)]
        for k in range(min(3, n)):
            seq[k].update({x: 1 for x in ('INIT', 'R') if x in s.inputs})   # a reset start
        for how in ('cycles', 'steps'):
            t0 = time.time()
            py = s._run_cycles_py(seq) if how == 'cycles' else [s.step(i, {})[0] for i in seq]
            t1 = time.time()
            jl = julia_run(s, seq, how, None)
            t2 = time.time()
            if jl is None:
                print(f'{s.name} ({f.name}) {how}: Julia could not simulate it'); nbad += 1; continue
            bad = [(k, x) for k, (a, b) in enumerate(zip(py, jl)) for x in a if a[x] != b.get(x)]
            if len(py) != len(jl):
                bad.append((min(len(py), len(jl)), 'number of periods'))
            rel = f.relative_to(SIMLIB) if f.is_relative_to(SIMLIB) else f.name
            print(f'{s.name} ({rel}) {how}: {n} periods, {len(py[0])} nets, {len(bad)} differences;'
                  f' Python {1000 * (t1 - t0) / n:.2f} ms, Julia {1000 * (t2 - t1) / n:.3f} ms per period'
                  ' (Julia incl. start-up)' + (f'; first: period {bad[0][0]} net {bad[0][1]}' if bad else ''),
                  flush=True)
            nbad += bool(bad)
    return nbad


def main():
    a = sys.argv[1:]
    if not a or a[0] == 'status':
        ok, why = status()
        print('Julia can be used' if ok else f'Julia cannot be used now: {why}')
        sys.exit(0 if ok else 1)
    elif a[0] == 'check':
        files = [Path(x) for x in a[1:]] or structural_ymls()
        nb = check(files, 200)
        gate = [f for f in structural_ymls()
                if yaml.safe_load(f.read_text()).get('block', {}).get('name') in GATE_CELLS]
        nb += check(gate, 30, use_models=False) if gate else 0
        print(f'{len(files)} structural + {len(gate)} gate-level netlists, {nb} with differences')
        sys.exit(1 if nb else 0)
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == '__main__':
    main()