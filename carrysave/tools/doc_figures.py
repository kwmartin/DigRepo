"""Figures for the documentation: every entry of docs/figures.yaml (designer, 2026-12-03).

  vy tools/doc_figures.py [NAME ...] [--remake] [--show]      (CarrySave root)

For each figure (all, or the NAMEs given): make its data file if it is missing (or --remake) with its `make`
entry, then plot the fitted-tone spectrum (lib/anal_functs.py fit_plot) with the short `doc_title`, optional zoom
panel, and write the PNG; then join each pair (docs/figures.yaml `pairs`) side by side, and draw each entry of `panels`
(several spectra under each other in one figure, PNG and PDF, for papers). A NAME may be a pair or a panels figure. Figures and texts are in docs/figures.yaml; texts printed here in TXT below.
"""
import math, sys
from pathlib import Path
from string import Template
import numpy as np
import yaml

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
ROOT = Path.cwd()
CFG = yaml.safe_load((ROOT / 'docs/figures.yaml').read_text())
TXT = {'made': 'made $data ($n samples, $how)', 'wrote': 'wrote $png', 'unknown': 'no figure or pair named $name'}


def ldi_v2g(g, P=None, case=None):
  """LDI_RSNTR4's datapath in Python (models/ldi_resonator/ldi_rsntr4_model.py v2g, g guard bits), as ldi_rsntr4_model.py --mult:
  P samples per cycle, or case = a name of ldi_rsntr4_model.yaml cases (pNN, or a models/ldi_resonator/ldi_rsntr3_model.yaml case whose
  K4 = round(ldi_reference_bbit.coef(case, 28)/128)); pNN and P: K4 = round(2 sin(pi/P) 2^20). C = round(sqrt(1 - k^2/4) 2^19),
  k = K4/2^20; ldi_rsntr4_model.yaml n samples, 20-bit outputs floor(X/16). Returns (columns XR, XQ, tone F = asin(k/2)/pi,
  description)."""
  sys.path.insert(0, str(ROOT / 'models/ldi_resonator'))
  import ldi_rsntr4_model as V
  c = V.CFG; n, sk, st = c['n'] + c['skip'], c['skip'], c['start']
  if case is not None and case[0] == 'p':
    P = int(case[1:])
  K4 = round(2 * math.sin(math.pi / P) * 2**20) if P is not None else round(V.A.coef(case, 28) / 128)
  k = K4 / 2**20; C = round(math.sqrt(1 - k**2 / 4) * 2**19)
  YR, YQ, _ = V.v2g(K4, C, n, st['v1'] * 16, st['w'] * 16, g)
  cols = np.column_stack([np.floor(YR / 16)[sk:], np.floor(YQ / 16)[sk:]])
  return cols, math.asin(k / 2) / math.pi, setTmplt('ldi_rsntr4_model v2g, K4 $K, C $C, g $g', dict(K=K4, C=C, g=g))


def ldi_allwidth(case, B):
  """The reference loop with every add, subtract and multiply in B-bit two's complement, exact floored products
  (models/ldi_resonator/ldi_reference_bbit.py run; docs/designs/ldi_resonator.md, "24-bit arithmetic everywhere"):
  K = ldi_reference_bbit.coef(case, B) (pP: round(2 sin(pi/P) 2^(B-1))). Returns (XR, XQ, F = asin(K/2^B)/pi, description)."""
  sys.path.insert(0, str(ROOT / 'tools')); sys.path.insert(0, str(ROOT / 'models/ldi_resonator'))
  import ldi_reference_bbit as A
  K = A.coef(case, B)
  XR, XQ, _ = A.run(K, B)
  return np.column_stack([XR, XQ]), math.asin(K / 2**B) / math.pi, setTmplt('ldi_allwidth run, K $K, B $B', dict(K=K, B=B))


def analysis(name, signal, freq):
  """A circuit's bench output from its analysis (analysis/<name>.yaml): runs vy tools/analyze.py NAME --rerun --check
  --no-show (iVerilog, minutes) and returns out/analysis/<name>/<signal>.txt; freq: the tone F (cycles per sample)."""
  import subprocess
  subprocess.run([sys.executable, 'tools/analyze.py', name, '--rerun', '--check', '--no-show'], cwd=ROOT, check=True)
  cols = np.loadtxt(ROOT / 'out/analysis' / name / (signal + '.txt'), ndmin=2)
  return cols, freq, setTmplt('tools/analyze.py $name, signal $signal', dict(name=name, signal=signal))


def generator(netlist, frq, n, latency, bits):
  """The sine and cosine generator's own netlist (Struct, in its Swift port) with a constant 36-bit frequency word frq:
  n samples of its outputs X0_, Y0_ (`bits` bits, signed) after `latency` + 2 start-up periods. Returns (columns X, Y, tone F = frq/2^36,
  description)."""
  import os
  os.environ.setdefault('CARRYSAVE_SWIFT', '1')
  sys.path[:0] = [str(ROOT / 'lib'), str(ROOT / 'tools')]
  from arch_netlist import Struct
  skip = latency + 2
  out = Struct(str(ROOT / netlist)).run_cycles([dict(FRQ=frq, INIT=int(i == 0)) for i in range(n + skip)])
  cols = np.array([[int(o['X0_']), int(o['Y0_'])] for o in out[skip:]], dtype=np.int64)
  cols = np.where(cols >> (bits - 1) & 1, cols - (1 << bits), cols)
  return cols, frq / 2**36, setTmplt('$y, FRQ $f', dict(y=netlist, f=hex(frq)))


makers = {'ldi_v2g': ldi_v2g, 'ldi_allwidth': ldi_allwidth, 'analysis': analysis, 'generator': generator}


def spectrum(cols, F):
  """Spectrum of X + jY relative to its tone, as anal_functs.fit_plot: fit the tone at F by least squares, subtract it, FFT of the
  remainder / N, then the tone put back as one line. No window. Returns f (-0.5 ... 0.5), dBc per bin, and the figures
  spur_db, spur_f (largest remainder line, on a 4 times finer frequency grid) and snr."""
  z = cols[:, 0] + 1j * cols[:, 1]
  n = len(z)
  e = np.exp(2j * np.pi * np.mod(np.arange(n) * F, 1.0))
  a = (z * e.conj()).mean()
  rem = z - a * e
  db = lambda v: 20 * np.log10(np.maximum(np.abs(v), 1e-300) / abs(a))
  fine = db(np.fft.fft(rem, 4 * n) / n)
  k = int(fine.argmax())
  f = np.fft.fftshift(np.fft.fftfreq(n))
  return f, np.fft.fftshift(db(np.fft.fft(rem) / n)), dict(spur_db=fine[k], spur_f=(k / (4 * n) + 0.5) % 1 - 0.5,
         snr=10 * np.log10(abs(a)**2 / (np.abs(rem)**2).mean()), n=n, F=F)


def panels(p, plt):
  """One figure of several spectra under each other (docs/figures.yaml `panels`); written as each file of p['files']."""
  st, rows = p['style'], []
  for q in p['panels']:
    data = ROOT / q['data']
    if '--remake' in sys.argv or not data.exists():
      mk = {**p['make'], **q['make']}
      cols, F, how = makers[mk.pop('maker')](**mk)
      data.parent.mkdir(parents=True, exist_ok=True)
      np.savetxt(data, cols, fmt='%d')
      print(setTmplt(TXT['made'], dict(data=q['data'], n=len(cols), how=how)))
    rows.append(spectrum(np.loadtxt(data), q['make']['frq'] / 2**36))
  with plt.rc_context(st['rc']):
    fig, axs = plt.subplots(len(rows), 1, sharex=True, figsize=st['size'], layout='constrained')
    fig.suptitle(p['doc_title'], fontsize=st['title_size'])
    for ax, q, (f, d, v) in zip(axs, p['panels'], rows):
      lo, hi = p['lims']
      ax.plot(f, d, color=st['color'], lw=0.4, rasterized=True)
      ax.plot([v['F'], v['F']], [lo, 0], color=st['tone'], lw=1.4)
      ax.axhline(v['spur_db'], color=st['ink'], lw=0.7, ls=(0, (5, 3)))
      txt = dict(F=f"{v['F']:.5f}", spur=f"{-v['spur_db']:.1f}", spur_f=f"{v['spur_f']:+.4f}", snr=f"{v['snr']:.1f}", n=f"{v['n']:,}")
      ax.set_title(setTmplt(q['title'], txt), loc='left')
      ax.text(0.5 if v['F'] < 0.2 else -0.5, v['spur_db'] + 4, setTmplt(p['note'], txt), ha='right' if v['F'] < 0.2 else 'left', va='bottom')
      ax.set(xlim=(-0.5, 0.5), ylim=(lo, hi), ylabel=p['ylabel'], yticks=range(lo, 1, st['ystep']))
      ax.grid(color=st['grid'], lw=0.5); ax.set_axisbelow(True); ax.spines[['top', 'right']].set_visible(False)
      print(setTmplt(p['report'], {**txt, 'title': setTmplt(q['title'], txt)}))
    axs[-1].set_xlabel(p['xlabel'])
    for nm in p['files']:
      fig.savefig(ROOT / nm, dpi=st['dpi']); print(setTmplt(TXT['wrote'], dict(png=nm)))
    plt.close(fig)


def main():
  names = [a for a in sys.argv[1:] if not a.startswith('--')]
  byname = {f['name']: f for f in CFG['figures']}
  pairs = [p for p in CFG.get('pairs', []) if not names or p['name'] in names]
  need = {s for p in pairs for s in (p['left'], p['right']) if names and not (ROOT / byname[s]['png']).exists()}
  figs = [f for f in CFG['figures'] if not names or f['name'] in names or f['name'] in need]
  for nm in set(names) - {f['name'] for f in figs} - {p['name'] for p in pairs} - {p['name'] for p in CFG.get('panels', [])}:
    print(setTmplt(TXT['unknown'], dict(name=nm)))
  sys.path.insert(0, str(ROOT / 'lib'))
  import anal_functs as AF
  AF.TXT = yaml.safe_load((ROOT / 'lib/anal_functs.yaml').read_text())
  AF.RANGE = slice(None, None)
  if '--show' not in sys.argv:
    AF.plt.switch_backend('Agg')
  for f in figs:
    data, freq = ROOT / f['data'], f.get('freq')
    if '--remake' in sys.argv or not data.exists() or freq is None:
      mk = dict(f['make']); cols, F, how = makers[mk.pop('maker')](**mk)
      if '--remake' in sys.argv or not data.exists():
        data.parent.mkdir(parents=True, exist_ok=True)
        np.savetxt(data, cols, fmt='%d')
        print(setTmplt(TXT['made'], dict(data=f['data'], n=len(cols), how=how)))
      freq = freq if freq is not None else F
    png = ROOT / f['png']; png.parent.mkdir(parents=True, exist_ok=True)
    AF.OUT['png'], AF.OUT['show'] = str(png), '--show' in sys.argv
    AF.fit_plot(str(data), freq, f['lims'], title=f['doc_title'], zoom=f.get('zoom'), source=f.get('source'))
    print(setTmplt(TXT['wrote'], dict(png=f['png'])))
  for p in pairs:
    pair(byname[p['left']]['png'], byname[p['right']]['png'], p['png'])
    print(setTmplt(TXT['wrote'], dict(png=p['png'])))
  for p in CFG.get('panels', []):
    if not names or p['name'] in names:
      panels(p, AF.plt)


def pair(left, right, png):
  """Join two figure PNGs side by side (white background, tops aligned)."""
  from PIL import Image
  a, b = Image.open(ROOT / left), Image.open(ROOT / right)
  im = Image.new('RGB', (a.width + b.width, max(a.height, b.height)), 'white')
  im.paste(a, (0, 0)); im.paste(b, (a.width, 0))
  im.save(ROOT / png)


if __name__ == '__main__':
  main()
