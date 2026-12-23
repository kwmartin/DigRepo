#!/usr/bin/env python3
"""plot_impulse.py - simulate a Struct netlist's impulse response and plot its FFT, in one command.

A thin driver: it runs tools/sim_struct.py to write the chosen net's impulse response as a single column
(normalised by the impulse amplitude), then lib/anal_functs.py to plot |FFT| in dB. Neither tool is
changed; this only chains them. docs/sim_struct.md section 6 explains the method and the two commands it
replaces.

Usage (from the CarrySave root; vy is the project python):
  vy tools/plot_impulse.py NETLIST.yml --stim STIMULUS.yml --net NET --normalize VALUE [--engine E] [--out FILE] [-- ANAL_FUNCTS_OPTIONS]

Example - FLTR5B, the real fifth-order filter (dsp/fltr/fltr5b.yml); output register X5; impulse
2^19 = 524288 (dsp/fltr/fltr5b_sim.yaml):
  vy tools/plot_impulse.py dsp/fltr/fltr5b.yml --stim dsp/fltr/fltr5b_sim.yaml --net X5 --normalize 524288 -- -l -80 5

It writes the impulse column to out/<netlist-stem>_<net>.txt (here out/fltr5b_X5.txt) and plots it.
Everything after a bare '--' is passed on to lib/anal_functs.py (e.g. -- -l -80 5 sets the y-axis to
-80..+5 dB; --png FILE saves the figure; --no-show skips the window). Without it the plot uses
lib/anal_functs.py's default limits (-40..60 dB).
"""
import argparse
import subprocess
import sys
from pathlib import Path


def main():
    # Split the command line at the first bare '--': the left part is this tool's, the right part is
    # passed straight to lib/anal_functs.py (so its options are not re-parsed here).
    argv = sys.argv[1:]
    if '--' in argv:
        i = argv.index('--')
        my_args, anal_args = argv[:i], argv[i + 1:]
    else:
        my_args, anal_args = argv, []

    parser = argparse.ArgumentParser(
        description=__doc__.split('\n\n')[0],
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('netlist', help='the Struct netlist YAML to simulate')
    parser.add_argument('--stim', required=True, help='the stimulus YAML (the impulse response)')
    parser.add_argument('--net', required=True, help='the net to record: the filter output (e.g. X5)')
    parser.add_argument('--normalize', type=float, required=True,
                        help='the impulse amplitude to divide by (e.g. 524288 = 2^19), so the FFT reads '
                             'as gain with 0 dB = unity')
    parser.add_argument('--engine', choices=('swift', 'python'), default=None,
                        help='sim_struct.py engine: swift (fast) or python; default: CARRYSAVE_SWIFT, else python')
    parser.add_argument('--out', default=None,
                        help='where to write the impulse column (default: out/<netlist-stem>_<net>.txt)')
    args = parser.parse_args(my_args)

    stem = Path(args.netlist).stem                       # e.g. 'fltr5b'
    out = args.out or f'out/{stem}_{args.net}.txt'
    py = sys.executable                                  # the same python running this script

    # 1. simulate: write the net's impulse response as one column, normalised by the impulse amplitude
    sim = [py, 'tools/sim_struct.py', args.netlist, '--stim', args.stim,
           '--net', args.net, '--normalize', str(args.normalize), '--out', out]
    if args.engine:
        sim += ['--engine', args.engine]
    subprocess.run(sim, check=True)
    print(f'impulse response written to {out}')

    # 2. plot: |FFT| of that column with lib/anal_functs.py (its options follow the bare '--')
    subprocess.run([py, 'lib/anal_functs.py', out] + anal_args, check=True)


if __name__ == '__main__':
    main()