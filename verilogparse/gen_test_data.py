#!/usr/bin/env python3
"""Generate test waveform data files for wave_edit.py.

Creates digital transition files in data_dir/digital/ and
analog sample files in data_dir/analog/, matching the structure
described in data_dir/dat_files.yml.

Digital format: one transition time (seconds, float) per line.
  The waveform starts at 0 and toggles at each listed time.

Analog format:
  Line 1: "time_step: <N.NNN>ps"
  Lines 2+: one float sample value per line (ASCII, e.g. 1.107000e-01)
"""

import os
import sys
import math
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib.glbls as glbls


def write_digital(name, transitions_s):
    path = Path(glbls.data_dir) / 'digital' / f'{name}.dat'
    with open(path, 'w') as f:
        for t in transitions_s:
            f.write(f'{t:.6e}\n')


def write_analog(name, time_step_ps, samples):
    path = Path(glbls.data_dir) / 'analog' / f'{name}.dat'
    with open(path, 'w') as f:
        f.write(f'time_step: {time_step_ps:.3f}ps\n')
        for v in samples:
            f.write(f'{v:.6e}\n')


def main():
    PER = 1e-9          # 1 ns period
    N_PERIODS = 32
    T_END = N_PERIODS * PER

    # ------------------------------------------------------------------
    # Digital waveforms — transition times in seconds
    # CLK: toggles every half period
    clk = [i * 0.5 * PER for i in range(1, N_PERIODS * 2 + 1)]
    write_digital('clk', clk)

    # INIT: starts high, drops to 0 after 1 period
    write_digital('init', [1.0 * PER])

    # CNT: low, goes high at 1.2*PER, back low at 18.1*PER
    write_digital('cnt', [1.2 * PER, 18.1 * PER])

    # A: sparse burst mid-run
    write_digital('a', [5 * PER, 7 * PER, 10 * PER, 10.5 * PER,
                         15 * PER, 20 * PER, 20.5 * PER, 25 * PER])

    # ------------------------------------------------------------------
    # Analog waveforms — 1 ps time step, 32 000 samples
    time_step_ps = 1.0
    dt = time_step_ps * 1e-12
    n = int(T_END / dt)
    two_pi = 2 * math.pi
    f0 = 1.0 / PER     # 1 GHz fundamental

    def t(i): return i * dt

    # lbl1: clean sine at f0
    write_analog('lbl1', time_step_ps,
                 [math.sin(two_pi * f0 * t(i)) for i in range(n)])

    # lbl2: cosine at f0 (quadrature)
    write_analog('lbl2', time_step_ps,
                 [math.cos(two_pi * f0 * t(i)) for i in range(n)])

    # lbl3: sine decaying with 5-period time constant
    tau = 5 * PER
    write_analog('lbl3', time_step_ps,
                 [math.sin(two_pi * f0 * t(i)) * math.exp(-t(i) / tau)
                  for i in range(n)])

    # lbl4: sine at 3*f0
    write_analog('lbl4', time_step_ps,
                 [math.sin(two_pi * 3 * f0 * t(i)) for i in range(n)])

    # lbl5: sawtooth — linear ramp −1..+1 repeating each period
    write_analog('lbl5', time_step_ps,
                 [(t(i) % PER) / PER * 2.0 - 1.0 for i in range(n)])

    # lbl6: sum of f0 and 2*f0
    write_analog('lbl6', time_step_ps,
                 [0.6 * math.sin(two_pi * f0 * t(i)) +
                  0.4 * math.sin(two_pi * 2 * f0 * t(i))
                  for i in range(n)])

    print(f"Written to {glbls.data_dir}")
    print(f"  digital/: clk  init  cnt  a")
    print(f"  analog/:  lbl1 lbl2 lbl3 lbl4 lbl5 lbl6")
    print(f"  {n:,} analog samples each  ({time_step_ps:.0f} ps step, {T_END*1e9:.0f} ns total)")


if __name__ == '__main__':
    main()
