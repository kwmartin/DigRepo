#!/usr/bin/env python3
"""sim_struct.py - simulate any Struct structural netlist with the repo's Struct simulator.

A Struct netlist is a YAML file (sections block / inputs / outputs / cells / instances) describing a circuit of
library cells; lib/arch_netlist.py (class Struct) reads it and simulates it one clock period at a time, bit
exactly. This tool runs one netlist from a stimulus file and writes the chosen nets, one row per period.
docs/sim_struct.md explains the whole method and works an example through.

Usage (from the CarrySave root; vy is the project python):
  vy tools/sim_struct.py NETLIST.yml --stim STIMULUS.yml [--engine swift|python] [--out FILE]
  vy tools/sim_struct.py NETLIST.yml --stim STIMULUS.yml --net X5 --normalize 524288 --out FILE

--out writes the rows: a '# period' header, then one line per period (the period number, then each saved
net). --net X5 instead writes only that net's values, one per line and no header - the single-column file
lib/anal_functs.py plots; --normalize divides by the impulse amplitude (524288 = 2^19) so its |FFT| reads
as gain, 0 dB = unity.

STIMULUS.yml names the nets to save (save:) and the per-period inputs, either as an explicit sequence
(seq: a list of one dict per clock period) or built compactly (periods:, fixed:, init:, events:). See the
document for the format and a worked CMPLX_FLTR5B example.
"""
import sys
import argparse
from pathlib import Path

import yaml

sys.path[:0] = ['lib']                          # find the repo's lib/ - run from the CarrySave root
from arch_netlist import Struct                 # the structural-netlist simulator


def build_seq(stim):
    """The list of per-period input dicts: an explicit seq, or built from periods/fixed/init/events."""
    if 'seq' in stim:                           # explicit: one dict per clock period, used as given
        return [dict(period) for period in stim['seq']]
    seq = [dict(stim.get('fixed', {})) for _ in range(int(stim.get('periods', 1)))]
    for name, value in stim.get('init', {}).items():      # period 0 overrides (e.g. INIT, INITK high)
        seq[0][name] = value
    for event in stim.get('events', []):                   # per-period overrides, e.g. an impulse
        for name, value in event.get('set', {}).items():
            seq[int(event['at'])][name] = value
    return seq


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('netlist', help='the Struct netlist YAML to simulate')
    parser.add_argument('--stim', required=True, help='the stimulus YAML (save + inputs)')
    parser.add_argument('--engine', choices=('swift', 'python'), default=None,
                        help='swift (the fast port) or python; default: CARRYSAVE_SWIFT, else python')
    parser.add_argument('--out', default='', help='write the rows to this file (default: stdout)')
    parser.add_argument('--net', default=None,
                        help="write only this net's signed values, one per line, no header and no period column "
                             "(the single-column file lib/anal_functs.py reads); overrides the stimulus save list")
    parser.add_argument('--normalize', type=float, default=None,
                        help='with --net: divide each written value by this (the impulse amplitude, e.g. 524288 = 2^19), '
                             'so |FFT| in lib/anal_functs.py reads as gain, 0 dB = unity')
    args = parser.parse_args()
    if args.normalize is not None and args.net is None:
        parser.error('--normalize needs --net')

    stim = yaml.safe_load(Path(args.stim).read_text())
    swift = {'swift': True, 'python': False}.get(args.engine)   # None lets the environment decide
    struct = Struct(args.netlist, swift=swift)
    seq = build_seq(stim)
    save = [args.net] if args.net else (stim.get('save') or struct.outputs)   # --net records only that net
    rows = struct.run_cycles(seq, save=save)

    out = open(args.out, 'w') if args.out else sys.stdout
    if args.net:                                        # one column: the net's values, one per line, no header
        for row in rows:
            v = struct.signed(row, args.net)
            out.write((f'{v / args.normalize:.12g}' if args.normalize is not None else str(v)) + '\n')
    else:
        out.write('# period ' + ' '.join(save) + '\n')
        for i, row in enumerate(rows):
            out.write(str(i) + ' ' + ' '.join(str(struct.signed(row, net)) for net in save) + '\n')
    if args.out:
        out.close()
        print(f'wrote {len(rows)} periods to {args.out}')


if __name__ == '__main__':
    main()