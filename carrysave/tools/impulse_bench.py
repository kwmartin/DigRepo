#!/usr/bin/env python3
"""One-command impulse-response bench for a filter cell (Option A, docs/procedures/analysis.md
"Impulse-response benches"): derive the impulse amplitude and the table-fill preamble from the cell YAML,
write the impulse-response VerilogSpecs stimulus (--expected additionally simulates in Python Struct for the
expected-values file, the reference tools/arch_vectors.py compare checks an iVerilog run against; off by default
because that simulation is the slow part), and optionally copy the stimulus
to the Sim UI run folder so the UI shows the impulse response.

  vy tools/impulse_bench.py CELL.yml [--pin XR] [--amplitude A] [--length L] [--out DIR] [--ui]

- amplitude: the largest power of two within the impulse pin's signed range, 2**(width-2) (a 20-bit pin ->
  262144), so h = output/amplitude is an exact scaling (|FFT(h)| reads 0 dB = unity gain). The largest value
  that fits the pin without wrapping negative is 2**(width-1)-1 (20-bit -> 524287); 262144 is not that maximum
  but the largest power of two below it, which also leaves headroom for the filter's gain on the outputs.
- preamble (the periods the input is held at 0 while the coefficient tables fill): the cell's own bench
  preamble if it has one; else KM_COEFF_GEN5 -> one UPD pulse + 3 settle periods (it loads on a driven UPD),
  KM_COEFF_GEN6 -> two 16-period self-refills = 32 (it refills itself every 16 periods, no UPD pin to drive),
  else none. The impulse is data vector 0, i.e. the period right after the preamble.
- --length: the number of impulse-response periods (default 1024). --out: where the VerilogSpecs go
  (default out/impulse_bench/<cell>/). --ui: also copy the stimulus to the Sim UI run folder
  /home/martin/IC_Design/Testbenches/NgSpice/<bench>/VerilogSpecs/.
Run from the CarrySave root."""
import argparse, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'lib')); sys.path.insert(0, str(ROOT / 'tools'))
from arch_netlist import Struct, bench_name          # noqa: E402
import arch_vectors                                  # noqa: E402

UI_RUN = Path('/home/martin/IC_Design/Testbenches/NgSpice')


def preamble_for(s):
    """The table-fill preamble: the cell's own bench preamble, else from its coefficient-table cell."""
    b = s.y.get('bench') or {}
    if b.get('preamble') is not None:
        return list(b['preamble'])
    cells = {i.get('cell') for i in s.y.get('instances', [])}
    if 'KM_COEFF_GEN5' in cells:
        return [{'UPD': 1}, {}, {}, {}]      # GEN5 loads the table on a driven UPD pulse
    if 'KM_COEFF_GEN6' in cells:
        return [{}] * 32                     # GEN6 self-refills every 16 periods; two refills
    return []


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('cell')
    ap.add_argument('--pin', default='XR', help='the impulse input (default XR)')
    ap.add_argument('--amplitude', type=int, default=None, help='impulse value (default 2**(width-2))')
    ap.add_argument('--length', type=int, default=1024, help='impulse-response periods (default 1024)')
    ap.add_argument('--expected', action='store_true',
                    help='also simulate in Python Struct to write the expected-values file (the iVerilog compare '
                         'reference); slow (~1 min for a large filter). Off by default: running the bench writes '
                         'the actual values.')
    ap.add_argument('--out', default=None, help='output folder (default out/impulse_bench/<cell>/)')
    ap.add_argument('--ui', action='store_true', help='also copy the stimulus to the Sim UI run folder')
    a = ap.parse_args()

    s = Struct(a.cell)
    if a.pin not in s.inputs:
        sys.exit(f'{a.pin} is not an input of {s.name} (inputs: {", ".join(s.inputs)})')
    w = s.width[a.pin]
    amp = a.amplitude if a.amplitude is not None else 1 << (w - 2)
    max_fit = (1 << (w - 1)) - 1
    pre = preamble_for(s)
    vs = [{a.pin: amp}] + [{a.pin: 0}] * (a.length - 1)

    out = Path(a.out) if a.out else ROOT / 'out' / 'impulse_bench' / s.name.lower()
    out.mkdir(parents=True, exist_ok=True)
    tb = bench_name(s)
    arch_vectors.write_cell(s, tb, out, out / f'{tb}.expected.yml', vs, expected=a.expected)

    print(f'{s.name}: impulse pin {a.pin} (width {w}), amplitude {amp} = 2^{w - 2}; '
          f'largest value fitting the pin = {max_fit} = 2^{w - 1} - 1')
    print(f'  preamble {len(pre)} period(s) (table fill), impulse at period {len(pre) + 1}, {a.length} response periods')
    print(f'  stimulus {out}/{tb}.yml' + (f' + expected {out}/{tb}.expected.yml' if a.expected else ''))
    if a.ui:
        ui = UI_RUN / tb / 'VerilogSpecs'
        ui.mkdir(parents=True, exist_ok=True)
        shutil.copy2(out / f'{tb}.yml', ui / f'{tb}.yml')
        print(f'  copied to the Sim UI run folder {ui}/{tb}.yml (the UI warns and prints the restoring cp)')


if __name__ == '__main__':
    main()
