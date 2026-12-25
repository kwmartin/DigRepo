"""Generate, check and simulate one structural cell end to end (plan ~/.claude/plans/signed-cmplx-schematic-gen.md
step 7; docs/procedures/flow.md stages 6-8), the same sequence for every cell:

  1. SimLib tools/dsp_schematic.py CELL.yml --out STD/km_lib --testbench --tb-out STD/km_tb_lib
     (stops if any of the four files exists: existing cells are never overwritten; --regen allows it)
  2. verilogParse lib/module_index.py refresh <CELL> and refresh TST_<CELL>   -> ver_lib/<CELL>.v, TST_<CELL>.v
  3. tools/arch_vcheck.py CELL.yml ver_lib/<CELL>.v                         (connectivity, 0 differences)
  4. xschem netlist of TST_<CELL>.sch into ~/.xschem/simulations
  5. verilogParse gen_verilog_tb.py TST_<CELL>.v --ensure-tb                  (TB_TST_<CELL>.v template)
  6. tools/arch_vectors.py write CELL.yml SPEC_DIR                          (stimulus, expected values)
  7. verilogParse makeTB.py TST_<CELL> (VERILOG_SPECS_DIR=SPEC_DIR), then arch_vectors.py compare
  8. copy the spec and expected values to SimLib Testbenches/TST_<CELL>/VerilogSpecs/

  vy tools/arch_bench.py CELL.yml SCRATCH_DIR [--regen] [--random N]

Each step prints its elapsed seconds; step 7 (iVerilog) prints its start time (TST_CMPLX_FLTR3D: 204 s for
1,625 vectors, the longest so far). Steps 5 and 7 also write the Swift TwosCmplt Resources/SimSpcs/TST_<CELL>.yml (gen_verilog_tb's sync; the
designer allowed it, 2026-11-27). Stops at the first failing step. Commits nothing.
"""
import argparse, os, shutil, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'lib'))
from arch_netlist import Struct, bench_name   # noqa: E402
from copy_folders import local                # noqa: E402

PY = str(local('/home/Dropbox/programming/Python/lib/venv312/bin/python3'))
CS = Path(__file__).resolve().parent.parent
SIMLIB = local('/home/martin/IC_Design/Testbenches/NgSpice/SimLib')
VP = local('/home/martin/.xschem/verilogParse')
STD = local('/home/martin/.xschem/verilogParse/lib/std28_lib')
SIM = local('~/.xschem/simulations')
RC = local('~/.xschem/xschemrc')


def step(n, what, cmd, cwd, log, env=None, made=None):
  """Run one step; with made=PATH, success is PATH written by this step (xschem's own exit code is not
  reliable: it can be 10 for a netlist it wrote, as ver_lib_refresh.py also assumes)."""
  t0 = time.time()
  r = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=1800)
  if made is not None:
    r.returncode = 0 if Path(made).exists() and Path(made).stat().st_mtime >= t0 - 1 else (r.returncode or 1)
  Path(log).write_text(r.stdout + r.stderr)
  last = [ln for ln in (r.stdout + r.stderr).strip().split('\n') if ln.strip()][-1:]
  print(f'{n}. {what}: rc {r.returncode}, {time.time() - t0:.0f} s  {last[0][:150] if last else ""}', flush=True)
  if r.returncode:
    sys.exit(f'stop at step {n}; log {log}')
  return r.stdout


def main():
  ap = argparse.ArgumentParser()
  ap.add_argument('cell'); ap.add_argument('scratch')
  ap.add_argument('--regen', action='store_true')
  ap.add_argument('--bench-only', action='store_true', help='existing cell: make only TST_<cell>')
  ap.add_argument('--top', action='store_true', help='the YAML is itself a bench (km_tb_lib) with recorders')
  ap.add_argument('--random', type=int, default=1000)
  ap.add_argument('--keep-sch', action='store_true',
                  help='skip step 1: the schematics exist and are kept (e.g. edited labels); steps 2-8 only')
  a = ap.parse_args()
  cell = Path(a.cell).resolve()
  st = Struct(cell); name = st.name
  tb = name if a.top else bench_name(st)   # bench: {name: ...} or TST_<cell>
  sc = Path(a.scratch); spec = sc / 'specs'; spec.mkdir(parents=True, exist_ok=True)
  files = [STD / 'km_lib' / 'sch' / f'{name}.sch', STD / 'km_lib' / 'sym' / f'{name}.sym',
           STD / 'km_tb_lib' / 'sch' / f'{tb}.sch', STD / 'km_tb_lib' / 'sym' / f'{tb}.sym']
  if a.top:
    files = files[2:] * 2
  if a.bench_only:
    if not files[1].exists(): sys.exit(f'stop: --bench-only needs the existing symbol {files[1]}')
    files_new = files[2:]
  else:
    files_new = files
  there = [str(f) for f in files_new if f.exists()]
  if a.keep_sch:
    if len(there) < len(files_new): sys.exit(f'stop: --keep-sch needs the existing {[str(f) for f in files_new]}')
    print('1. skipped (--keep-sch): schematics kept')
  elif there and not a.regen:
    sys.exit(f'stop: already exist (use --regen to overwrite): {there}')
  elif a.top:
    step(1, 'generate bench', [PY, 'tools/dsp_schematic.py', str(cell), '--out', str(STD / 'km_tb_lib')],
         SIMLIB, sc / '1_gen.log')
  else:
    step(1, 'generate cell and bench', [PY, 'tools/dsp_schematic.py', str(cell), '--out', str(STD / 'km_lib'),
         '--testbench', '--tb-out', str(STD / 'km_tb_lib'), '--spec-out', str(spec)] + (['--bench-only'] if a.bench_only else []),
         SIMLIB, sc / '1_gen.log')
  if not a.bench_only and not a.top:
    step(2, f'refresh {name}', [PY, 'lib/module_index.py', 'refresh', name], VP, sc / '2a_refresh.log')
  step(2, f'refresh {tb}', [PY, 'lib/module_index.py', 'refresh', tb], VP, sc / '2b_refresh.log')
  step(3, 'connectivity', [PY, 'tools/arch_vcheck.py', str(cell), str(VP / 'ver_lib' / f'{tb if a.top else name}.v')], CS,
       sc / '3_vcheck.log')
  step(4, 'netlist bench', ['xschem', '--rcfile', str(RC), '--tcl', f'set netlist_type verilog; set netlist_dir {SIM}',
       '-b', '-x', '-q', '-n', str(files[2])], SIM, sc / '4_xschem.log', made=SIM / f'{tb}.v')
  env = dict(os.environ, VERILOG_SPECS_DIR=str(spec) + '/')
  step(5, 'TB template', [PY, 'gen_verilog_tb.py', str(SIM / f'{tb}.v'), '--ensure-tb'], VP, sc / '5_gentb.log', env)
  step(6, 'stimulus', [PY, 'tools/arch_vectors.py', 'write', str(cell), str(spec), '--random', str(a.random)], CS,
       sc / '6_vectors.log')
  print(f'7. iVerilog starting at {time.strftime("%H:%M:%S")}: TST_CMPLX_FLTR3D took 204 s for 1,625 vectors, '
        f'KM_COEFF_GEN6 2 s for 1,005; expect seconds to a few minutes', flush=True)
  step(7, 'iVerilog', [PY, 'makeTB.py', tb], VP, sc / '7_maketb.log', env)
  out = step(7, 'compare', [PY, 'tools/arch_vectors.py', 'compare', str(cell), str(spec)], CS, sc / '7_compare.log')
  dst = SIMLIB / 'Testbenches' / tb / 'VerilogSpecs'; dst.mkdir(parents=True, exist_ok=True)
  for f in (f'{tb}.yml', f'{tb}.expected.yml'):
    shutil.copy2(spec / f, dst / f)
  print(f'8. spec kept in {dst}\n{out.strip()}')


if __name__ == '__main__':
  main()
