#!/usr/bin/env python3
"""Convert a bus recorder's hex file (OUT_BUS24.dat) to one decimal number per line.

  vy tools/bus_to_column.py ~/.xschem/simulations/OUT_BUS24.dat --arch dsp/filter_3e_k8.yml
  vy tools/bus_to_column.py IN.dat -o OUT.txt --bits 24 --scale 1048576 --skip 2 --count 512

Each line of IN is a two's-complement word in hex, written on a falling CLK edge. The first
--skip lines are dropped (line 0 is xxxxxx before INIT; h[0] is line 2), each word is read as a
signed --bits number and divided by --scale, so an impulse response comes out normalized to a
unit impulse: the format of CarrySave dsp_sim.py's out/<block>_impulse.txt, and what
CarrySave lib/anal_functs.py reads. --arch takes bits (block.width), scale (sim.impulse) and
count (sim.cycles) from an architecture YAML. Default output: IN with the suffix .txt.
"""
import argparse
import sys
from pathlib import Path

import yaml


def main():
  ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
  ap.add_argument('dat', help='hex file written by the recorder, e.g. OUT_BUS24.dat')
  ap.add_argument('-o', '--out', help='output file (default: DAT with suffix .txt)')
  ap.add_argument('--arch', help='architecture YAML giving bits, scale and count')
  ap.add_argument('--bits', type=int, help='word width (default 24)')
  ap.add_argument('--scale', type=float, help='divide every value by this (default 2**20)')
  ap.add_argument('--skip', type=int, default=2, help='lines dropped at the start (default 2)')
  ap.add_argument('--count', type=int, help='values written (default: all that remain)')
  a = ap.parse_args()
  bits, scale, count = 24, 2.0**20, None
  if a.arch:
    d = yaml.safe_load(Path(a.arch).read_text())
    bits, scale, count = d['block']['width'], float(d['sim']['impulse']), d['sim']['cycles']
  bits = a.bits or bits
  scale = a.scale or scale
  count = a.count or count
  sign = 1 << (bits - 1)
  lines = [l.strip() for l in Path(a.dat).read_text().splitlines() if l.strip()]
  words = lines[a.skip:]
  if count is not None:
    if len(words) < count:
      sys.exit(f'{a.dat}: {len(words)} values after skipping {a.skip} lines, {count} wanted')
    words = words[:count]
  vals = []
  for i, w in enumerate(words):
    try:
      v = int(w, 16)
    except ValueError:
      sys.exit(f'{a.dat} line {i + a.skip}: {w!r} is not a hex word (unknown bits before INIT?)')
    vals.append(str(((v ^ sign) - sign) / scale))
  out = Path(a.out) if a.out else Path(a.dat).with_suffix('.txt')
  out.write_text('\n'.join(vals) + '\n')
  sc = int(scale) if scale == int(scale) else scale
  print(f'wrote {out}: {len(vals)} values ({bits}-bit, divided by {sc}, '
        f'first {a.skip} lines skipped)')


if __name__ == '__main__':
  main()
