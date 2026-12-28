"""Input files for the timing and power simulation (tools/tp_run.py) of LDI_ADAPT1 with one tone and LDI_ADAPT2 with two, each adapting from a wrong
start. Run from the CarrySave root:  vy models/ldi_resonator/bench_ldi_adapt2.py [PERIODS] [PER_PS]
Writes out/ldi_adapt2/ldi_adapt1_bench.yml and ldi_adapt2_bench.yml, and prints the two tp_run commands. Default 600 periods of 2500 ps."""
import math, sys
from pathlib import Path
import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'lib')]
import check_ldi_adapt1 as one
import check_ldi_adapt2 as two


def write(cell, seq, per):
    """Only the inputs that change are listed in each period; they change at 0.1 of the period."""
    specs, last = [dict(tm=0, vls=[['CLK', 0], ['VDD', 1], ['VSS', 0]] + [[k, v] for k, v in seq[0].items() if k != 'CLK'])], seq[0]
    for t, row in enumerate(seq[1:], 1):
        change = [[k, v] for k, v in row.items() if v != last[k]]
        if change: specs.append(dict(tm=f'{t}.1*PER', vls=change))
        last = row
    p = Path(f'out/ldi_adapt2/{cell}_bench.yml')
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(yaml.safe_dump(dict(module=f'TST_{cell.upper()}', Constants=dict(PER=per), FinishTime=f'{len(seq)}*PER', TimeSpcs=specs),
                                sort_keys=False, default_flow_style=None, width=160))
    print(f'vy tools/tp_run.py dsp/ldi/{cell}.yml {p} --periods 0 --swift --no-reg-activity')


def main():
    periods, per = (int(a) for a in (sys.argv[1:] + ['600', '2500'][len(sys.argv) - 1:]))
    inp = two.CFG['stage_input']
    tones = [np.rint(a * 2**23 * np.cos(2 * math.pi * f * np.arange(periods))).astype(int) for f, a in zip(inp['tones'], inp['amps'])]
    write('ldi_adapt1', one.stimulus(tones[0], math.floor(2 * math.sin(math.pi * 0.0156) * 2**24), [12] * periods), per)
    write('ldi_adapt2', two.stimulus(tones[0] + tones[1], (0.0156, 0.0375), (12, 12), (False, True)), per)


if __name__ == '__main__': main()
