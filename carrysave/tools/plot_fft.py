#!/usr/bin/env python3
"""plot_fft.py - plot the FFTs of impulse responses of Struct netlists, from one job YAML.

A job YAML describes 1..8 simulations and the plot they share. Job keys: `title`, `ylim` ([low, high]
dB), an optional `png` (the figure's file), an optional `data_dir` (each response is also written there
as a text file lib/anal_functs.py can read: one column real, two columns real+imag), a job-wide
`normalize` (divide every response by the impulse amplitude, so |FFT| reads as gain, 0 dB = unity),
and `cases:`. Each case: a `netlist`, a stimulus `stim` (a YAML file, or the inline periods/fixed/
init/events keys), `inputs` (input-pin values for this case, overriding the stimulus' `fixed`), the
`nets` to record ({real: X5R, imag: X5Q} complex, {real: OUT} real), and optional `normalize`,
`color`, `label`, `name`. The job-wide netlist/stim/nets are defaults any case may override - so one
program plots any filter's impulse responses, real or complex, 1 to 8 curves on one plot.

Usage (from the CarrySave root; vy is the project python):
  vy tools/plot_fft.py JOB.yml [--engine swift|python] [--png FILE] [--no-show]

Example: dsp/cmplx/cmplx_fltr5b_fft.yaml - the four coefficient sets of the Swift CmplxFilter5B.swift
on one plot. The single-curve command is tools/plot_impulse.py (docs/sim_struct.md section 6).
"""
import argparse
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


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('job', help='the job YAML (cases + plot settings)')
    parser.add_argument('--engine', choices=('swift', 'python'), default=None,
                        help='swift (the fast port) or python; default: CARRYSAVE_SWIFT, else python')
    parser.add_argument('--png', default=None, help='save the plot here (default: the job\'s png:)')
    parser.add_argument('--no-show', action='store_true', help='do not open the plot window')
    args = parser.parse_args()

    job = yaml.safe_load(Path(args.job).read_text())
    engine = {'swift': True, 'python': False}.get(args.engine)
    fig, ax = plt.subplots(figsize=(10, 8))
    for i, case in enumerate(job['cases']):
        h = simulate(case, job, engine)
        name = case.get('name', f'case{i}')
        dB = 20.0 * np.log10(np.abs(np.fft.fft(h)) + 1e-60)     # |FFT(h)|, no 1/N: gain in dB
        ax.plot(np.arange(len(h)) / len(h), dB,
                color=case.get('color', COLORS[i % len(COLORS)]),
                label=case.get('label', name))
        print(f'{name}: N = {len(h)}, peak {dB.max():.2f} dB at F = {np.argmax(dB) / len(h):.4f}')
        if job.get('data_dir'):
            txt = ''.join(f'{x.real} {x.imag}\n' if isinstance(x, complex) else f'{x}\n' for x in h)
            (Path(job['data_dir']) / f'{Path(args.job).stem}_{name}.txt').write_text(txt)
    ax.set_title(job['title'], fontsize=20)
    ax.set_xlabel('Frequency (cycles per sample)', fontsize=14)
    ax.set_ylabel('Magnitude (dB)', fontsize=14)
    if job.get('ylim'):
        ax.set_ylim(job['ylim'])
    ax.tick_params(labelsize=12)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=12)
    png = args.png or job.get('png')
    if png:
        fig.savefig(png, dpi=110)
        print(f'plot written to {png}')
    if args.no_show:
        plt.close(fig)
    else:
        plt.show()


if __name__ == '__main__':
    main()