#!/usr/bin/env python3
"""plot_fft.py - plot the FFTs of impulse responses of Struct netlists, from one job YAML.

A job YAML describes 1..8 simulations and the plot they share. Job keys: `title`, `ylim` ([low, high]
dB), an optional `png` (the figure's file) and `source` (a small line saying what produced the data), an optional `data_dir` (each response is also written there
as a text file lib/anal_functs.py can read: one column real, two columns real+imag), a job-wide
`normalize` (divide every response by the impulse amplitude, so |FFT| reads as gain, 0 dB = unity),
and `cases:`. Each case: a `netlist`, a stimulus `stim` (a YAML file, or the inline periods/fixed/
init/events keys), `inputs` (input-pin values for this case, overriding the stimulus' `fixed`), the
`nets` to record ({real: X5R, imag: X5Q} complex, {real: OUT} real), and optional `normalize`,
`color`, `label`, `name`. The job-wide netlist/stim/nets are defaults any case may override - so one
program plots any filter's impulse responses, real or complex, 1 to 8 curves on one plot.

A job with `freq:` is an oscillator's spectrum instead (spectrum() below): one signal, no pulse. Keys: netlist, stim, nets, title,
ylim, png, source as above; `freq` (the tone, cycles per clock period, a formula of the stimulus' `fixed` values), `start` and
`length` (the periods analysed), `zoom` (a second panel, F +- zoom), `near` (the largest spur within F +- near is reported).
Example: dsp/ported/tst_ldi_rsntr4/ldi_rsntr4_spectrum.yaml. The tone is fitted by lib/anal_functs.py fit_plot.

Usage (from the CarrySave root; vy is the project python):
  vy tools/plot_fft.py JOB.yml [--engine swift|python] [--png FILE] [--no-show]

Example: dsp/cmplx/cmplx_fltr5b_fft.yaml - the four coefficient sets of the Swift CmplxFilter5B.swift
on one plot. A job named <netlist>_fft.yaml beside its netlist is
also put into the circuit's document by tools/struct_sfg.py --doc (e.g. dsp/fltr/fltr5b_fft.yaml). The single-curve command is tools/plot_impulse.py (docs/sim_struct.md section 6).
"""
import argparse
import math
import sys
from pathlib import Path

import numpy as np
import yaml
import matplotlib.pyplot as plt

sys.path[:0] = ['lib', 'tools']               # find the repo's lib/ and tools/ - run from the root
from arch_netlist import Struct               # the structural-netlist simulator
from sim_struct import build_seq              # the stimulus builder (periods/fixed/init/events)

COLORS = ['b', 'g', 'm', 'c', 'r', 'y', 'k', 'orange']


def simulate(case, job, engine):
    """One case: its netlist + stimulus (+ this case's input overrides) -> the impulse response h."""
    stim_file = case.get('stim', job.get('stim'))
    if stim_file:
        stim = yaml.safe_load(Path(stim_file).read_text())
    else:
        stim = {k: case[k] for k in ('periods', 'fixed', 'init', 'events') if k in case}
    stim = dict(stim)
    if case.get('inputs'):
        stim['fixed'] = {**stim.get('fixed', {}), **case['inputs']}
    nets = case.get('nets', job['nets'])
    s = Struct(case.get('netlist', job['netlist']), swift=engine)
    saved = [nets['real']] + ([nets['imag']] if 'imag' in nets else [])
    rows = s.run_cycles(build_seq(stim), save=saved)
    h = [float(s.signed(r, nets['real'])) for r in rows]
    if 'imag' in nets:
        h = [a + 1j * s.signed(r, nets['imag']) for a, r in zip(h, rows)]
    n = case.get('normalize', job.get('normalize'))
    return [x / n for x in h] if n else h


def plot(job_file, engine=None, png=None):
    """Simulates every case of the job and draws the plot; writes its files. Returns the figure and, for each curve,
    {label, periods, peak, at, dc}: the peak gain (dB), its frequency (cycles per sample, -0.5 to 0.5) and the gain at 0."""
    job = yaml.safe_load(Path(job_file).read_text())
    engine = {'swift': True, 'python': False}.get(engine)
    fig, ax = plt.subplots(figsize=(10, 8))
    curves = []
    for i, case in enumerate(job['cases']):
        h = simulate(case, job, engine)
        name = case.get('name', f'case{i}')
        dB = 20.0 * np.log10(np.abs(np.fft.fft(h)) + 1e-60)     # |FFT(h)|, no 1/N: gain in dB
        label = case.get('label', name)
        ax.plot(np.arange(len(h)) / len(h), dB, color=case.get('color', COLORS[i % len(COLORS)]), label=label)
        top = int(np.argmax(dB))
        print(f'{name}: N = {len(h)}, peak {dB.max():.2f} dB at F = {top / len(h):.4f}')
        curves.append({'label': label, 'periods': len(h), 'peak': float(dB[top]), 'dc': float(dB[0]),
                       'at': top / len(h) - (1 if top > len(h) / 2 else 0)})
        if job.get('data_dir'):
            txt = ''.join(f'{x.real} {x.imag}\n' if isinstance(x, complex) else f'{x}\n' for x in h)
            (Path(job['data_dir']) / f'{Path(job_file).stem}_{name}.txt').write_text(txt)
    ax.set_title(job['title'], fontsize=20)
    ax.set_xlabel('Frequency (cycles per sample)', fontsize=14)
    ax.set_ylabel('Magnitude (dB)', fontsize=14)
    if job.get('ylim'):
        ax.set_ylim(job['ylim'])
    ax.tick_params(labelsize=12)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=12)
    if job.get('source'):                     # what produced the data, small and grey, as in tools/doc_figures.py
        fig.text(0.99, 0.01, job['source'], ha='right', va='bottom', fontsize=8, color='grey')
    png = png or job.get('png')
    if png:
        fig.savefig(png, dpi=110)
        print(f'plot written to {png}')
    return fig, curves


def spectrum(job_file, engine=None, png=None, show=False):
    """An oscillator's spectrum: simulates, fits the tone, plots the rest with the tone put back. Returns fit_plot's figures."""
    import anal_functs as AF
    job = yaml.safe_load(Path(job_file).read_text())
    fixed = yaml.safe_load(Path(job['stim']).read_text()).get('fixed', {})
    names = {k: getattr(math, k) for k in dir(math) if not k.startswith('_')} | fixed
    F = float(eval(str(job['freq']), {'__builtins__': {}}, names))
    h = simulate(job, job, {'swift': True, 'python': False}.get(engine))
    start = job.get('start', 0)
    x = h[start:start + job['length']]
    if len(x) != job['length']:
        sys.exit(f"plot_fft: {job_file}: {job['length']} periods from {start} on asked for, only {len(x)} simulated")
    data = Path('out/plot_fft') / f'{Path(job_file).stem}.txt'     # what fit_plot reads; also for lib/anal_functs.py by hand
    data.parent.mkdir(parents=True, exist_ok=True)
    data.write_text(''.join(f'{v.real:.0f} {v.imag:.0f}\n' if isinstance(v, complex) else f'{v:.0f}\n' for v in x))
    AF.TXT = yaml.safe_load(Path('lib/anal_functs.yaml').read_text())
    png = png or job.get('png')
    AF.OUT.update(png=png, show=show)
    fig = AF.fit_plot(str(data), F, job.get('ylim'), search=True, title=job['title'], zoom=job.get('zoom'),
                      source=job.get('source'), near=job.get('near'))
    if png:
        print(f'plot written to {png}')
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('job', help='the job YAML (cases + plot settings)')
    parser.add_argument('--engine', choices=('swift', 'python'), default=None,
                        help='swift (the fast port) or python; default: CARRYSAVE_SWIFT, else swift')
    parser.add_argument('--png', default=None, help='save the plot here (default: the job\'s png:)')
    parser.add_argument('--no-show', action='store_true', help='do not open the plot window')
    args = parser.parse_args()

    if 'freq' in yaml.safe_load(Path(args.job).read_text()):
        spectrum(args.job, args.engine, args.png, show=not args.no_show)
        return
    fig, _ = plot(args.job, args.engine, args.png)
    if args.no_show:
        plt.close(fig)
    else:
        plt.show()


if __name__ == '__main__':
    main()