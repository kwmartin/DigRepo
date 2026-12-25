"""Analysis of a bench's outputs (plan ~/.claude/plans/output-analysis-fft-fit.md; docs/procedures/analysis.md).

  vy tools/analyze.py NAME [--rerun] [--check] [--no-show] [--ylim LOW HIGH]   # CarrySave root; reads analysis/NAME.yaml

NAME.yaml names the bench and its YAML (SimLib dsp/), changes to the bench section (`set`; strings are
expressions of the bench's fixed values), optional explicit vectors (`impulse`), the signals (recorder files,
bits, sample range), the tone frequency (`freq`, an expression) and the lib/anal_functs.py options.
Steps: 1 stimulus into out/analysis/NAME/VerilogSpecs (never SimLib's verified folder); 2 (--rerun) iVerilog
by verilogParse makeTB.py with that stimulus, the recorder files copied to out/analysis/NAME/run, (--check)
compared with Struct; 3 each signal as signed decimal columns, out/analysis/NAME/<signal>.txt; 4 lib/anal_functs.py
per signal (--freq: tone fit) or once for all (impulse responses); report out/analysis/NAME/report.md.
`source: struct` in NAME.yaml (a cell without an iVerilog bench, e.g. CMPLX_FLTR3E): steps 1-2 are replaced by
Struct of the cell YAML with the same stimulus, run in its Swift port (docs/procedures/swift_sim.md); the signals
name nets (`nets: [real, imaginary]`) instead of recorder files; --rerun and --check do not apply.
Texts and paths: tools/analyze.yaml.
"""
import argparse, math, os, shutil, subprocess, sys, time
from pathlib import Path
from string import Template
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'lib'))
sys.path.insert(0, str(ROOT / 'tools'))
from arch_netlist import Struct, bench_name          # noqa: E402
import arch_vectors                                 # noqa: E402
from copy_folders import load_cfg                   # noqa: E402

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
CFG = load_cfg(ROOT / 'tools/analyze.yaml')
MATH = {k: getattr(math, k) for k in dir(math) if not k.startswith('_')} | {'round': round, 'abs': abs}


def ev(v, env):
  """A number, or an expression string of the names in env (the bench's fixed values) and math."""
  return eval(v, {'__builtins__': {}}, {**MATH, **env}) if isinstance(v, str) else v


def bench_struct(an):
  """Struct of the bench YAML with the `set` changes applied to its bench section (in memory only)."""
  # source: struct: Swift unless CARRYSAVE_SWIFT is set (0: Python, check: both compared; docs/procedures/swift_sim.md)
  sw = (os.environ.get('CARRYSAVE_SWIFT') or True) if an.get('source') == 'struct' else None
  s = Struct(Path(CFG['paths']['simlib']) / an['yaml'], swift=sw)
  b = s.y['bench']
  for k, v in (an.get('set') or {}).items():
    if k == 'fixed':
      fx = dict(b.get('fixed', {}))
      for name, x in v.items():                   # in order: later expressions may use earlier values
        fx[name] = int(ev(x, fx))
      b['fixed'] = fx
    else:
      b[k] = v
  return s


def vectors(s, an):
  """The data vectors: an impulse (one period of the given values, then zeros) or the bench's own rule."""
  imp = an.get('impulse')
  if imp:
    # the bench's data pins; a `run: N` bench has none: the pins the impulse names (CMPLX_FLTR3E, 2026-12-11: without
    # this the impulse was silently dropped)
    names = s.y['bench'].get('data') or list(imp['values'])
    first = {x: imp['values'].get(x, 0) for x in names}
    return [first] + [{x: 0 for x in names} for _ in range(imp['length'] - 1)]
  return arch_vectors.vectors(s, 0)


def write_stimulus(s, an, d, check):
  d.mkdir(parents=True, exist_ok=True)
  vs = vectors(s, an)
  top = s.y['block'].get('top')
  tb = s.name if top else bench_name(s)
  exp = d / f'{tb}.expected.yml'
  sp = (arch_vectors.write_top(s, d, exp, vs, expected=check) if top
        else arch_vectors.write_cell(s, tb, d, exp, vs, expected=check))
  if an.get('dump'):                              # VCD of one signal only: the full dump is ~0.27 MB a period
    sp['DumpModule'] = f"TB_{tb}.{an['dump']}"
    sp['vcdFile'] = setTmplt(CFG['vcd_file'], dict(bench=tb.lower()))
    (d / f'{tb}.yml').write_text(yaml.safe_dump(sp, sort_keys=False))
  return tb, len(vs), len(s.y['bench'].get('preamble', []))


def run(tb, an, d, run_dir, check):
  P = CFG['paths']
  env = dict(os.environ, VERILOG_SPECS_DIR=str(d.resolve()) + '/')
  t0 = time.time()
  r = subprocess.run([P['python'], 'makeTB.py', tb], cwd=P['verilogparse'], env=env, capture_output=True, text=True)
  print(setTmplt(CFG['ran'], dict(bench=tb, s=f'{time.time() - t0:.0f}', rc=r.returncode)))
  if r.returncode:
    print(r.stdout[-2000:], r.stderr[-2000:]); sys.exit(1)
  run_dir.mkdir(parents=True, exist_ok=True)
  sim = Path(P['sim_dir']).expanduser()
  for f in sorted({f for sg in an['signals'] for f in sg['files']} | {f.name for f in sim.glob(f'{tb}_*.dat')}):
    shutil.copy2(sim / f, run_dir / f)            # every recorder of the bench (--check compares them all)
  if check:
    r = subprocess.run([P['python'], 'tools/arch_vectors.py', 'compare', str(Path(P['simlib']) / an['yaml']), str(d),
                        '--dat-dir', str(run_dir)], cwd=ROOT, capture_output=True, text=True)
    print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-500:])


def struct_run(s, an, vs):
  """Struct over the bench protocol (period 0 init pins high, the preamble, vector n in period P + n + 1, as
  tools/arch_vectors.py write_cell), plus one period, so that the output after the last vector's edge exists."""
  b = s.y['bench']
  fx, pre = b.get('fixed', {}), b.get('preamble', [])
  full = lambda v: {x: v.get(x, 0) for x in s.inputs}
  per = ([{**fx, **{x: 1 for x in arch_vectors._inits(b)}}] + [{**fx, **p} for p in pre]
         + [{**full(v), **fx} for v in vs + [{}]])
  t0 = time.time()
  res = s.run_cycles(per, save=[n for sg in an['signals'] for n in sg['nets']])
  return res, time.time() - t0


def write_cols(cols, out):
  n = min(len(c) for c in cols)
  out.write_text('\n'.join(' '.join(repr(c[i]) for c in cols) for i in range(n)) + '\n')
  return n


def struct_file(sg, s, res, first, out, scale):
  """Periods first + start ... of Struct's nets as signed decimal columns (real, imaginary)."""
  a = first + sg.get('start', 0)
  sel = res[a:a + sg['length']] if sg.get('length') else res[a:]
  return write_cols([[s.signed(r, n) * scale for r in sel] for n in sg['nets']], out)


def signed(h, bits):
  v = int(h, 16) & ((1 << bits) - 1)
  return v - (1 << bits) if v >> (bits - 1) else v


def decimal_file(sg, run_dir, first, out, scale):
  """Lines first + start ... of the recorder file(s) as signed decimal columns (real, imaginary)."""
  cols = []
  for f in sg['files']:
    lines = [ln.strip() for ln in (run_dir / f).read_text().split('\n') if ln.strip()]
    a = first + sg.get('start', 0)
    sel = lines[a:a + sg['length']] if sg.get('length') else lines[a:]
    bad = [i for i, h in enumerate(sel) if any(c not in '0123456789abcdefABCDEF' for c in h)]
    if bad:
      sys.exit(setTmplt(CFG['bad_line'], dict(file=f, line=a + bad[0] + 1, text=sel[bad[0]])))
    cols.append([signed(h, sg['bits']) * scale for h in sel])
  return write_cols(cols, out)


def main():
  ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  ap.add_argument('name')
  ap.add_argument('--rerun', action='store_true', help='run the bench in iVerilog with the analysis stimulus')
  ap.add_argument('--check', action='store_true', help='also write the expected values (Struct) and compare')
  ap.add_argument('--no-show', action='store_true', help='save the plots only')
  ap.add_argument('--ylim', nargs=2, type=int, metavar=('LOW', 'HIGH'),
                  help='y-axis limits in dB, in place of -l in NAME.yaml anal_functs (designer 2026-12-06)')
  a = ap.parse_args()
  an = load_cfg(ROOT / CFG['paths']['analysis'] / f'{a.name}.yaml')
  out = ROOT / CFG['paths']['out'] / a.name
  d, run_dir = out / 'VerilogSpecs', out / 'run'
  s = bench_struct(an)
  struct = an.get('source') == 'struct'
  if struct:                                      # no bench: Struct of the cell YAML (Swift by default)
    if a.rerun or a.check:
      sys.exit(CFG['struct_flags'])
    vs = vectors(s, an)
    nv, P = len(vs), len(s.y['bench'].get('preamble', []))
    res, secs = struct_run(s, an, vs)
    from arch_netlist import _swift
    tb = setTmplt(CFG['struct_bench'], dict(cell=s.name, n=len(res), s=f'{secs:.2f}',
                                            engine=CFG['struct_engine'][_swift().mode(s)]))
    print(tb)
    out.mkdir(parents=True, exist_ok=True)
  else:
    tb, nv, P = write_stimulus(s, an, d, a.check)
    if a.rerun:
      run(tb, an, d, run_dir, a.check)
  fx = s.y['bench'].get('fixed', {})
  first = P + 2                                   # recorder line (0-based) of data vector 0 (arch_vectors spec());
                                                  # for Struct the same: the period after vector 0's clock edge
  imp = an.get('impulse')
  scale = 1.0 / imp['amplitude'] if imp else 1.0
  F = ev(an['freq'], fx) if an.get('freq') else None
  P_AF = [CFG['paths']['python'], str(ROOT / 'lib/anal_functs.py')]
  opts = [str(o) for o in an.get('anal_functs', [])]
  if a.ylim:                                      # --ylim replaces the YAML's -l / --lims LOW HIGH
    for flag in ('-l', '--lims'):
      while flag in opts:
        i = opts.index(flag); del opts[i:i + 3]
    opts += ['-l', *map(str, a.ylim)]
  opts += ['--no-show'] if a.no_show else []
  rows, files = [], []
  for sg in an['signals']:
    txt = out / f"{sg['name']}.txt"
    n = (struct_file(sg, s, res, first, txt, scale) if struct
         else decimal_file(sg, run_dir, first, txt, scale))
    files.append(txt)
    if F is not None:
      rep, png = out / f"{sg['name']}.fit.yml", out / f"{sg['name']}.png"
      subprocess.run(P_AF + ['--freq', repr(F * sg.get('sign', 1)), '--report', str(rep), '--png', str(png)] + opts + [str(txt)], check=True)
      r = yaml.safe_load(rep.read_text())
      fmt = {k: ('-' if v is None else (f'{v:.6g}' if isinstance(v, float) else v)) for k, v in r.items()}
      rows.append(setTmplt(CFG['fit_row'], {**fmt, 'signal': sg['title'], 'png': png.name}))
  if F is None:                                   # impulse responses: one plot of all signals
    png, rep = out / 'impulse.png', out / 'impulse.yml'
    subprocess.run(P_AF + ['--png', str(png), '--report', str(rep)] + opts + [str(f) for f in files], check=True)
    for sg, r in zip(an['signals'], yaml.safe_load(rep.read_text())):
      fmt = {k: (f'{v:.6g}' if isinstance(v, float) else v) for k, v in r.items()}
      rows.append(setTmplt(CFG['impulse_row'], {**fmt, 'signal': sg['title']}))
  rep = setTmplt(CFG['report_fit' if F is not None else 'report_impulse'],
                 dict(name=a.name, bench=tb, yaml=an['yaml'], fixed=fx, vectors=nv, F=repr(F), out=out,
                      rows='\n'.join(rows), freq=an.get('freq', '-'), amp=imp['amplitude'] if imp else '-'))
  (out / 'report.md').write_text(rep)
  print(rep)


if __name__ == '__main__':
  main()
