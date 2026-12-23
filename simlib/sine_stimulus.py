#!/usr/bin/env python3
"""Write a sampled sine (plus optional noise) into TST_COEFF_MLTPLY's specs file as the SIG input of
KM_COEFF_MULT3 (designer, 2026-11-20).

    vy sine_stimulus.py                 # settings from sine_stimulus.yaml
    vy sine_stimulus.py --print         # show the samples, write nothing
    vy sine_stimulus.py --config my.yaml

s(n) = round(A * (2^19 - 1) * sin(2 pi n / P + phase)) + noise(n), n = 0 .. N-1, a 20-bit two's
complement SIG value. In the test bench SIG = RG_[23:4] and INV = RG_[23] of the accumulator
RG_ <- RG_ + IN (INIT loads RG_ <- D0_), so the specs file gets D0_ = 16 s(0) and, at clock n,
IN = 16 (s(n) - s(n-1)) mod 2^24. Every other entry of the specs file is kept; IN and D0_ entries
after t = 0 are replaced, and FinishTime is set to (N + 1)*PER. How to use it:
docs/Power_Reduction_MULT.md.
"""
from __future__ import annotations

import run_watch
run_watch.install()      # reports repeated reads and slow steps: docs/run_watch.md
import argparse
import math
import random
import sys
from pathlib import Path

import yaml

_SIMLIB = Path(__file__).resolve().parent
sys.path.insert(0, str(_SIMLIB))
SIG_BITS, RG_BITS, SHIFT = 20, 24, 4          # SIG = RG_[23:4]


def samples(cfg: dict) -> list[int]:
    """The N signed SIG samples."""
    full = (1 << (SIG_BITS - 1)) - 1
    rng = random.Random(cfg.get('seed', 1))
    noise = int(cfg.get('noise_lsb') or 0)
    out = []
    for n in range(int(cfg['n_clocks'])):
        v = round(cfg['amplitude'] * full *
                  math.sin(2 * math.pi * n / cfg['period_clocks'] + math.radians(cfg['phase_deg'])))
        if noise:
            v += rng.randint(-noise, noise)
        out.append(max(-full - 1, min(full, v)))
    return out


def stimulus(sig: list[int]) -> tuple[int, list[int]]:
    """(D0_ value, [IN value at clocks 1 .. N-1]) as unsigned 24-bit numbers."""
    mask = (1 << RG_BITS) - 1
    d0 = (sig[0] << SHIFT) & mask
    ins = [((sig[n] - sig[n - 1]) << SHIFT) & mask for n in range(1, len(sig))]
    return d0, ins


def write_specs(path: Path, cfg: dict, d0: int, ins: list[int]) -> None:
    from lib.glbls import rd_yml, wrt_yml
    spec = rd_yml(str(path)) or {}
    tms = spec.get('TimeSpcs') or []
    kept = []
    for e in tms:
        vls = [v for v in e.get('vls', []) if not (v[0] in ('IN', 'D0_') and str(e['tm']) != '0')]
        if str(e['tm']) == '0':
            vls = [v for v in vls if v[0] not in ('IN', 'D0_', 'COEF' if cfg.get('coef') else '')]
            vls += [['D0_', hex(d0)], ['IN', '0x0']]
            if cfg.get('coef'):
                vls.append(['COEF', str(cfg['coef'])])
        if vls:
            kept.append({'tm': e['tm'], 'vls': vls})
    # CLK starts low, rises at (n - 0.5)*PER and falls at n*PER; the flip-flops sample on the
    # falling edge. IN for sample n changes on the rising edge before it, (n - 0.5)*PER, so the
    # adder has half a period to settle (changing it at n*PER raced the edge: carries were lost).
    kept += [{'tm': f'{n - 0.5}*PER', 'vls': [['IN', hex(v)]]} for n, v in enumerate(ins, start=1)]
    spec['TimeSpcs'] = kept
    spec['FinishTime'] = f"{int(cfg['n_clocks']) + 1}*PER"
    # drawn as a curve of their signed value in the waveform viewer (vcd_to_dat_files AnalogBuses)
    spec['AnalogBuses'] = list(cfg.get('analog_buses') or ['SIG', 'RG_', 'O'])
    wrt_yml(str(path), spec)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--config', default=str(_SIMLIB / 'sine_stimulus.yaml'))
    ap.add_argument('--print', action='store_true', help='show the samples, write nothing')
    args = ap.parse_args()
    cfg = yaml.safe_load(Path(args.config).read_text())
    sig = samples(cfg)
    d0, ins = stimulus(sig)
    if args.print:
        for n, s in enumerate(sig):
            print(f'{n:4d}  SIG {s:8d}  IN {"-" if n == 0 else hex(ins[n - 1])}')
        return 0
    path = _SIMLIB / cfg['specs']
    write_specs(path, cfg, d0, ins)
    print(f'[sine_stimulus] {path}: {len(sig)} samples, amplitude {cfg["amplitude"]}, '
          f'period {cfg["period_clocks"]} clocks, phase {cfg["phase_deg"]} deg, '
          f'noise {cfg.get("noise_lsb") or 0} LSB; FinishTime {len(sig) + 1}*PER')
    return 0


if __name__ == '__main__':
    sys.exit(main())
