#!/usr/bin/env python3
"""Plot the FFT of a test bench's recorded impulse response, in one call.

  vy tools/bench_fft.py TST_CMPLX_FLTR3E                  # all signals of the bench, overlaid
  vy tools/bench_fft.py TST_CMPLX_FLTR3E --signals X3     # one signal (DATA_6 + jDATA_7)
  vy tools/bench_fft.py TST_CMPLX_FLTR3E --offset 18 --lims -60 10 --no-show

After a Main UI iVerilog run, the bench's recorder files (~/.xschem/simulations/<file>.dat, one hex word per
clock period) are read from the impulse onward: the offset, in periods, is the period in which the bench's
impulse pin first becomes non-zero in its stimulus YAML (so the time spent generating coefficient registers is
skipped), or --offset. Each signal becomes a column file (real, or real and imaginary) divided by the impulse
amplitude, and CarrySave's lib/anal_functs.py plots |FFT| in dB (0 dB = unity gain) and writes its figures.
Settings and texts: tools/bench_fft.yaml. Doc: docs/Bench_FFT.md.
"""
import argparse
import math
import subprocess
import sys
from pathlib import Path
from string import Template

import yaml

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from lib.folders import local_text  # noqa: E402
CFG_PATH = HERE / 'bench_fft.yaml'


def periods(expr, consts: dict) -> float:
  """A stimulus time ('18.1*PER', 2500, ...) in periods: PER = 1, other constants scaled by PER."""
  per = float(consts.get('PER', 1))
  names = {k: float(v) / per for k, v in consts.items() if isinstance(v, (int, float))}
  return float(eval(str(expr), {'__builtins__': {}}, names)) if isinstance(expr, str) else float(expr) / per


def as_int(v) -> int:
  return int(v, 0) if isinstance(v, str) else int(v)


def find_impulse(spec: dict, pin: str):
  """(time in periods, tm as written, value) of the first non-zero value of pin, or None."""
  consts = spec.get('Constants', {})
  events = []
  for ts in spec.get('TimeSpcs', []):
    for name, val in ts.get('vls', []):
      if name == pin:
        events.append((periods(ts['tm'], consts), ts['tm'], as_int(val)))
  events.sort(key=lambda e: e[0])
  return next((e for e in events if e[2] != 0), None)


def read_words(path: Path, first: int, bits: int, scale: float, T: dict) -> list[float]:
  lines = [ln.strip() for ln in path.read_text().splitlines() if ln.strip()]
  if first >= len(lines):
    sys.exit(setTmplt(T['short'], dict(file=path, n=len(lines), line=first)))
  mask, sign = (1 << bits) - 1, 1 << (bits - 1)
  out = []
  for i, w in enumerate(lines[first:], start=first):
    try:
      v = int(w, 16) & mask
    except ValueError:
      sys.exit(setTmplt(T['bad_word'], dict(file=path, line=i, word=w)))
    out.append(((v ^ sign) - sign) / scale)
  return out


def main():
  cfg = yaml.safe_load(local_text(CFG_PATH.read_text()))
  T, P = cfg['texts'], cfg['paths']
  ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  ap.add_argument('bench', help='test bench name, e.g. TST_CMPLX_FLTR3E (an entry of tools/bench_fft.yaml)')
  ap.add_argument('--signals', nargs='+', help='signal names to plot (default: all of the bench)')
  ap.add_argument('--offset', type=int, help='period of the impulse (default: from the stimulus YAML)')
  ap.add_argument('--amplitude', type=float, help='impulse value (default: from the stimulus YAML)')
  ap.add_argument('--lims', nargs=2, type=int, metavar=('LOW', 'HIGH'), help='dB range of the plot')
  ap.add_argument('--no-show', action='store_true', help='save the plot only, no window')
  a = ap.parse_args()

  b = cfg['benches'].get(a.bench)
  if b is None:
    sys.exit(setTmplt(T['no_bench'], dict(bench=a.bench, yaml=CFG_PATH)))
  spec_path = Path(P['benches']) / a.bench / 'VerilogSpecs' / f'{a.bench}.yml'
  spec = yaml.safe_load(spec_path.read_text())
  imp = find_impulse(spec, b['impulse_pin'])
  if imp is None and (a.offset is None or a.amplitude is None):
    sys.exit(setTmplt(T['no_impulse'], dict(pin=b['impulse_pin'], spec=spec_path)))
  amplitude = a.amplitude if a.amplitude is not None else imp[2]
  if a.offset is not None:
    offset = a.offset
    print(setTmplt(T['offset_arg'], dict(offset=offset, amplitude=amplitude, pin=b['impulse_pin'], spec=spec_path)))
  else:
    offset = math.floor(imp[0])
    print(setTmplt(T['offset_spec'], dict(offset=offset, pin=b['impulse_pin'], amplitude=amplitude,
                                          spec=spec_path, tm=imp[1])))
  first = offset + cfg['line_after_period']

  rec = Path(P['recorders']).expanduser()
  out = Path(P['out']).expanduser() / a.bench
  out.mkdir(parents=True, exist_ok=True)
  wanted = a.signals or [s['name'] for s in b['signals']]
  txts = []
  for s in b['signals']:
    if s['name'] not in wanted:
      continue
    cols = [read_words(rec / f, first, b['bits'], amplitude, T) for f in s['files']]
    n = min(len(c) for c in cols)
    txt = out / f"{s['name']}.txt"
    txt.write_text(''.join(' '.join(repr(c[i]) for c in cols) + '\n' for i in range(n)))
    txts.append(txt)
    print(setTmplt(T['wrote'], dict(signal=s['name'], n=n, line=first, files=', '.join(s['files']), txt=txt)))

  png, report = out / 'impulse.png', out / 'impulse.yml'
  lims = a.lims or cfg['lims']
  cmd = [P['python'], P['anal_functs'], '-l', str(lims[0]), str(lims[1]), '--png', str(png),
         '--report', str(report)] + (['--no-show'] if a.no_show else []) + [str(t) for t in txts]
  print(setTmplt(T['plot'], dict(png=png, report=report)))
  subprocess.run(cmd, check=True)


if __name__ == '__main__':
  main()
