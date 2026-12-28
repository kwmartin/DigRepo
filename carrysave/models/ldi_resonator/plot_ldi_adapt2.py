"""Plots of the netlist LDI_ADAPT2 (dsp/ldi/ldi_adapt2.yml): the isolation of the two tones, and the two frequencies against time.
What is plotted: `plots` in ldi_adapt2_model.yaml. The input comes from ldi_adapt2_model.py, and every period is compared with that model.
Run from the CarrySave root:  vy models/ldi_resonator/plot_ldi_adapt2.py [isolation|locked|tracking]"""
import math, sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')                                   # no window
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_ldi_adapt2 import CFG, compared

COLORS, INK, SOFT = ['#257de0', '#f47230'], '#191919', '#666666'
NAMES = ['input', 'output 1 (XFB1)', 'output 2 (XFB2)', 'error x_e (XE)']


def simulated(case, periods):
    """The netlist's outputs, and the tones."""
    inp = CFG['stage_input']
    tones = case.get('tones', inp['tones'])
    net, bad = next(compared(tones, inp['amps'], inp['phases'], np.array(case['start'], float)[:, None], case['mus'], case['rules'], periods))
    if bad: raise SystemExit(f'{case}: the netlist differs from the model')
    return net, tones


def tidy(ax):
    ax.grid(color='#e4e4e4', lw=0.8)
    ax.set_axisbelow(True)
    ax.spines[['top', 'right']].set_visible(False)
    ax.tick_params(colors=SOFT, labelsize=11)


def level(y):
    """Spectrum in dB, 0 dB = a tone of full scale. The length holds whole numbers of cycles of both tones; Blackman-Harris window."""
    n = len(y)
    a = 2 * math.pi * np.arange(n) / n
    w = 0.35875 - 0.48829 * np.cos(a) + 0.14128 * np.cos(2 * a) - 0.01168 * np.cos(3 * a)
    return np.arange(n // 2 + 1) / n, 20 * np.log10(np.maximum(np.abs(np.fft.rfft(y * w)) * 2 / w.sum(), 1e-9))


def spectrum(plot):
    net, tones = simulated(plot['case'], plot['case']['periods'])
    inp = CFG['stage_input']
    t = np.arange(len(net))
    x = sum(a * np.cos(2 * math.pi * (f * t + p)) for f, a, p in zip(tones, inp['amps'], inp['phases']))
    signals = [x] + [net[:, i] / 2**23 for i in (2, 3, 4)]
    fig, axes = plt.subplots(4, 1, figsize=(10, 11), sharex=True, sharey=True, layout='constrained')
    for ax, y, name in zip(axes, signals, NAMES):
        f, db = level(y[-inp['last']:])
        ax.plot(f, db, color=COLORS[0], lw=1.3)
        ax.set_title(name, loc='left', color=INK, fontsize=12)
        ax.set_ylabel('dB of full scale', color=INK, fontsize=11)
        ax.set(xlim=(0, 0.1), ylim=(-160, 5))
        tidy(ax)
        print(f'  {name}: ' + ', '.join(f'{db[round(q * inp["last"])]:.1f} dB at {q}' for q in tones))
    axes[-1].set_xlabel('frequency (cycles per clock period)', color=INK, fontsize=12)
    return fig


def track(plot):
    cases = plot['cases']
    fig, axes = plt.subplots(len(cases), 1, figsize=(10, 1 + 2.4 * len(cases)), sharex=True, layout='constrained')
    for ax, case in zip(axes, cases):
        net, tones = simulated(case, plot['periods'])
        freq = np.arcsin(net[:, :2] / 2**21) / math.pi
        for q in tones: ax.axhline(q, color=SOFT, lw=1, ls=(0, (4, 3)))
        for i in (0, 1): ax.plot(freq[:, i], color=COLORS[i], lw=2.4 - i, label=f'resonator {i + 1}')
        ax.set_title(case['label'], loc='left', color=INK, fontsize=12)
        ax.set_ylabel('cycles per period', color=INK, fontsize=11)
        ax.margins(x=0)
        tidy(ax)
        print(f"  {case['label']}: at the end {freq[-1].round(5).tolist()}")
    axes[0].legend(frameon=False, fontsize=11, labelcolor=INK, ncols=2, loc='lower right', bbox_to_anchor=(1, 1))
    axes[-1].set_xlabel('clock periods after the start (dashed: the two tones)', color=INK, fontsize=12)
    return fig


def main():
    for name in sys.argv[1:] or CFG['plots']:
        plot = CFG['plots'][name]
        print(plot['png'])
        fig = (spectrum if plot['kind'] == 'spectrum' else track)(plot)
        fig.suptitle(plot['title'], color=INK, fontsize=13, x=0.02, ha='left')
        Path(plot['png']).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(plot['png'], dpi=130)


if __name__ == '__main__': main()
