"""Plots of the adaptive resonator's netlist LDI_ADAPT1 (dsp/ldi/ldi_adapt1.yml): k and the power of the error x_e against time.
What is plotted: `plots` in ldi_adapt1_model.yaml. The netlist is simulated (Struct in Swift); the input comes from ldi_adapt1_model.py, and every
period is compared with that model. Run from the CarrySave root:  vy models/ldi_resonator/plot_ldi_adapt1.py [start|mu|changes]"""
import math, sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')                                   # no window
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'lib')]
from arch_netlist import Struct
from check_ldi_adapt1 import NET, OUT, START, WIDTH, signed, stimulus
from ldi_adapt1_model import CFG, simulate

COLORS = ['#257de0', '#f47230', '#00b894', '#f2a600']
INK, SOFT = '#191919', '#666666'
AVERAGE = 64                                            # periods


def simulated(case):
    """One case on the netlist: frequency of the tone per period, KCOEF, x_e, amplitude per period."""
    column = lambda get: np.concatenate([np.full(s[0], get(s), dtype=float) for s in case['segments']])
    freq = column(lambda s: s[3] if len(s) > 3 else case['tone'])
    amp, mu = column(lambda s: s[1]), column(lambda s: s[2]).astype(int)
    phase = np.concatenate([[0.0], np.cumsum(freq)[:-1]])
    trace = []
    simulate(CFG['circuit'], lambda t: phase[t:t + 1], np.array([case['start']]), lambda t: amp[t], lambda t: mu[t], len(freq), case.get('noise', 0.0), 1, trace)
    model = np.array(trace)[:, :, 0]
    k0 = math.floor(2 * math.sin(math.pi * case['start']) * 2**CFG['circuit']['k_frac'])
    res = Struct(NET).run_cycles(stimulus(model[:, 0], k0, [int(m) for m in mu]), save=OUT)[START:]
    net = np.array([[signed(r[n], WIDTH[n]) for n in OUT] for r in res])
    if (net != model[:, 1:]).any(): raise SystemExit(f"{case['label']}: the netlist differs from the model")
    return freq, net[:, 0] / 2**20, net[:, 2] / 2**23, amp


def curve(panel, freq, k, xe, amp):
    if panel == 'freq': return np.arcsin(k / 2) / math.pi
    if panel == 'error': return 100 * (k / (2 * np.sin(math.pi * freq)) - 1)
    total = np.concatenate([[0.0], np.cumsum(xe**2)])
    first = np.maximum(np.arange(len(xe)) - AVERAGE + 1, 0)
    power = (total[1:] - total[first]) / (np.arange(len(xe)) + 1 - first)
    power[0] = np.nan                                   # x_e is still 0 in the first period
    return 10 * np.log10(np.maximum(power, 1e-14) / (amp**2 / 2))


def draw(plot):
    runs = [simulated(c) for c in plot['cases']]
    panels = plot['panels']
    fig, axes = plt.subplots(len(panels), 1, figsize=(10, 1 + 3.4 * len(panels)), sharex=True, squeeze=False, layout='constrained')
    for ax, panel in zip(axes[:, 0], panels):
        for color, case, r in zip(COLORS, plot['cases'], runs): ax.plot(curve(panel, *r), color=color, lw=1.6, label=case['label'])
        ax.set_ylabel(CFG['plot_axes'][panel], color=INK, fontsize=12)
        ax.grid(color='#e4e4e4', lw=0.8)
        ax.set_axisbelow(True)
        ax.spines[['top', 'right']].set_visible(False)
        ax.tick_params(colors=SOFT, labelsize=11)
        ax.margins(x=0)
    axes[0, 0].legend(frameon=False, fontsize=11, labelcolor=INK)
    if 'ylim' in plot: axes[0, 0].set_ylim(plot['ylim'])
    axes[-1, 0].set_xlabel(CFG['plot_axes']['time'], color=INK, fontsize=12)
    fig.suptitle(plot['title'], color=INK, fontsize=13)
    Path(plot['png']).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(plot['png'], dpi=130)
    print(plot['png'])
    for case, (freq, k, xe, amp) in zip(plot['cases'], runs):
        e, p = curve('error', freq, k, xe, amp), curve('power', freq, k, xe, amp)
        print(f"  {case['label']}: at the end, error of k {e[-1]:.4f} %, rms of the last 1000 periods {np.sqrt((e[-1000:]**2).mean()):.4f} %, error power {p[-1]:.1f} dB")


def main():
    for name in sys.argv[1:] or CFG['plots']: draw(CFG['plots'][name])


if __name__ == '__main__': main()
