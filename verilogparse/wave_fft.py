"""FFT of a bus's impulse response in the waveform viewer (wave_view.py, right-click a bus: "FFT...").

The bus is sampled as for "Show as analog curve" (dat_files.yml `sampling`: 0.05 PER before each
active clock edge; sample k is taken at (k + 0.45)*PER for a rising edge and equals the bench
recorder's line k). The impulse response starts at sample p + 1, p being the period in which the
impulse is applied (its stimulus time tm satisfies p*PER <= tm < (p+1)*PER): the same rule as SimLib
tools/bench_fft.py, checked on TST_CMPLX_FLTR3E (the viewer's DATA_6 + jDATA_7 equal bench_fft's X3
on all 1015 samples, 2026-12-11). The offset p skips the periods the bench spends generating its
coefficient registers and resetting the filter; it is found in the stimulus (the earliest input that
is non-zero for one stretch and then returns to 0) or typed in the dialog.

Samples are two's-complement words of the bus width less its tie-low padding (tie_padding_bits),
divided by the impulse amplitude: |FFT(h)| in dB then reads 0 dB at unity gain, as CarrySave's
lib/anal_functs.py (no 1/N). Figures, as anal_functs --report: peak gain and its frequency F (cycles
per sample, 0..1), the gain at F = 0, the -3 dB band, the last sample. Doc: SimLib docs/Bench_FFT.md.

A stimulus without an impulse (TST_QD_DDFS24, an oscillator) is taken as a sine test (designer
2026-12-30): sine_spectrum uses a whole number of repetitions of the samples, or a Kaiser window if they
do not repeat, and scales so that 0 dB is a full-scale sine; F is plotted from -0.5 to 0.5.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import NamedTuple

import numpy as np
import yaml
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QComboBox, QDialog, QDialogButtonBox, QFormLayout, QLabel,
                               QLineEdit, QSpinBox, QVBoxLayout)

LINE_AFTER_PERIOD = 1      # sample 0 of a value applied in period p is sample p + 1


def specs_path_from_catalog(data_dir: str) -> Path | None:
    """The stimulus YAML the viewer's data was made from (catalog.json stamp, vcd_to_dat_files)."""
    try:
        cat = json.loads((Path(data_dir) / 'catalog.json').read_text())
        return Path(cat['stamp']['specs'][0])
    except (OSError, KeyError, ValueError, IndexError, TypeError):
        return None


def find_impulse(specs: dict) -> dict | None:
    """The impulse of a stimulus: the earliest data input (wider than 1 bit in `Signals`) whose value
    becomes non-zero at one TimeSpcs time and returns to 0 at the next. {pin, period (float), tm (as
    written), value} or None."""
    from vcd_to_dat_files import _build_constants_map, _expr_to_abs
    consts = _build_constants_map(specs.get('Constants'))
    per = consts.get('PER', 1000.0)
    events: dict[str, list] = {}
    for ts in specs.get('TimeSpcs') or []:
        try:
            t = _expr_to_abs(ts['tm'], consts) / per
        except (ValueError, KeyError):
            continue
        for item in ts.get('vls') or []:
            if len(item) < 2:
                continue
            try:
                v = int(item[1], 0) if isinstance(item[1], str) else int(item[1])
            except (TypeError, ValueError):
                continue
            events.setdefault(str(item[0]), []).append((t, ts['tm'], v))
    clocks = {str(c.get('clkNm')) for c in specs.get('Clock') or [] if isinstance(c, dict)}
    widths = specs.get('Signals') or {}
    best = None
    for pin, ev in events.items():
        # data inputs only: clocks and 1-bit controls (INIT, UPD, ...) pulse too
        if pin in clocks or int(widths.get(pin, 1) or 1) <= 1:
            continue
        ev.sort(key=lambda e: e[0])
        for i, (t, tm, v) in enumerate(ev):
            if v != 0 and i + 1 < len(ev) and ev[i + 1][2] == 0 and (i == 0 or ev[i - 1][2] == 0):
                if best is None or t < best['period']:
                    best = {'pin': pin, 'period': t, 'tm': tm, 'value': v}
                break
    return best


def signed_samples(vals: list, nbits: int) -> list[float]:
    """Sampled bus values as two's-complement numbers of nbits; x/z values count as 0."""
    mask, sign = (1 << nbits) - 1, 1 << (nbits - 1)
    out = []
    for v in vals:
        if not isinstance(v, int):
            out.append(0.0)
            continue
        v &= mask
        out.append(float((v ^ sign) - sign))
    return out


def fft_figures(h: np.ndarray) -> dict:
    """|FFT(h)| in dB (no 1/N) and the figures of CarrySave anal_functs.impulse_report."""
    H = 20 * np.log10(np.maximum(np.abs(np.fft.fft(h)), 1e-300))
    k = int(np.argmax(H))
    n = len(H)
    lo = k
    while H[lo - 1] > H[k] - 3 and lo - 1 > k - n:
        lo -= 1
    hi = k
    while H[(hi + 1) % n] > H[k] - 3 and hi + 1 < k + n:
        hi += 1
    return {'H': H, 'N': n, 'peak_dB': float(H[k]), 'peak_F': k / n, 'dc_dB': float(H[0]),
            'band_lo': lo / n, 'band_hi': hi / n,
            'tail_dB': float(20 * np.log10(max(abs(h[-1]), 1e-300)))}


KAISER_BETA = 20.0         # window of a record that does not repeat: leakage below about -150 dB


def repeat_length(h: np.ndarray) -> tuple[int, int] | None:
    """(P, n): the last n samples repeat exactly every P samples (smallest P). n covers at least two
    repetitions and half the record, so a start-up at the beginning is left out and a few equal
    samples at a sine's peak are not mistaken for a repetition. None if there is no such P."""
    N = len(h)
    for P in range(1, N // 2 + 1):
        if h[-1] != h[-1 - P]:
            continue
        differ = np.flatnonzero(h[P:] != h[:-P])
        n = N - (int(differ[-1]) + 1 if len(differ) else 0)
        if n >= max(2 * P, N / 2):
            return P, n
    return None


def sine_spectrum(h: np.ndarray) -> dict:
    """The spectrum of a steady signal, h = samples / full-scale amplitude: 0 dB = a full-scale sine.
    A real sine has half its amplitude at +F and half at -F, so a real signal is doubled (not at F = 0
    and 0.5). F runs from -0.5 to 0.5. other_dB, other_F: the largest line but the peak (and, for a
    real signal, its mirror image)."""
    rep = repeat_length(h)
    if rep:
        P, n = rep
        N = n // P * P
        w, near = np.ones(N), 0
        how = f'the last {N} samples, {N // P} repetitions of {P}'
    else:
        N = len(h)
        w, near = np.kaiser(N, KAISER_BETA), 8         # the window widens a line to about +-7 points
        how = f'all {N} samples, which do not repeat exactly: Kaiser window (beta {KAISER_BETA:g})'
    X = np.abs(np.fft.fft(h[-N:] * w)) / w.sum()
    real = not np.any(np.imag(h))
    if real:
        X[1:(N + 1) // 2] *= 2
        X[N // 2 + 1:] *= 2
    H = 20 * np.log10(np.maximum(X, 1e-20))            # floor -400 dB: exact zeros stay plottable
    k = int(np.argmax(H))
    rest = H.copy()
    for c in {k, -k % N} if real else {k}:
        rest[(np.arange(c - near, c + near + 1)) % N] = -np.inf
    o = int(np.argmax(rest))
    F = np.fft.fftfreq(N)
    return {'F': np.fft.fftshift(F), 'H': np.fft.fftshift(H), 'N': N, 'how': how,
            'peak_dB': float(H[k]), 'peak_F': float(abs(F[k]) if real else F[k]), 'dc_dB': float(H[0]),
            'other_dB': float(rest[o]), 'other_F': float(abs(F[o]) if real else F[o])}


class PlotRange(NamedTuple):
    """The plot's Y range in dB, and whether the signal is a sine test (no impulse in the stimulus)."""
    ymin: float
    ymax: float
    sine: bool = False


SINE_YLIM = (-160.0, 10.0)        # dB, a sine test
DEFAULT_YLIM = (-80.0, 10.0)      # dB, the same as SimLib tools/bench_fft.yaml `lims`

# The dialog's entries as last plotted, one file per test bench (designer 2026-12-23): <bench>/fft_prefs.yml,
# beside the bench's other settings. Data without a bench folder: kept while the viewer is open.
PREFS_NAME = 'fft_prefs.yml'
_session_prefs: dict = {}


def prefs_path(specs_path: Path | None) -> Path | None:
    """<bench>/fft_prefs.yml for the stimulus <bench>/VerilogSpecs/<bench>.yml; None if not in a bench."""
    if specs_path is None or specs_path.parent.name != 'VerilogSpecs' or not specs_path.parent.is_dir():
        return None
    return specs_path.parent.parent / PREFS_NAME


def load_prefs(specs_path: Path | None) -> dict:
    """The entries last plotted for this bench; {} if none, or if the file is unreadable."""
    path = prefs_path(specs_path)
    if path is None:
        return dict(_session_prefs)
    try:
        prefs = yaml.safe_load(path.read_text())
    except (OSError, ValueError, yaml.YAMLError):
        return {}
    return prefs if isinstance(prefs, dict) else {}


def save_prefs(specs_path: Path | None, prefs: dict) -> str | None:
    """Keep the entries for this bench; the error text if the file cannot be written."""
    path = prefs_path(specs_path)
    if path is None:
        _session_prefs.clear()
        _session_prefs.update(prefs)
        return None
    try:
        path.write_text(yaml.safe_dump(prefs, sort_keys=False, allow_unicode=True))
    except OSError as e:
        return str(e)
    return None


def _number(v, default: float) -> float:
    try:
        v = float(v)
    except (TypeError, ValueError):
        return default
    return v if math.isfinite(v) else default


def default_title(real: str | None, imag: str | None) -> str:
    return f'FFT of {real}' + (f' + j{imag}' if imag else '')


class FftDialog(QDialog):
    """Choose the real part, the imaginary part, the offset (periods), the impulse amplitude and the plot's title.

    buses: (name, width) of every bus shown; real: the one first chosen; guess(name, names): the
    likely imaginary part of a bus (by name: DATA_6 -> DATA_7, X3R -> X3Q), proposed again each
    time the real part changes. The imaginary list holds the buses of the real part's width.

    prefs: the entries last plotted for this bench (load_prefs), proposed again: the title and Y range
    always; the imaginary part if the real part is the same; the offset and amplitude only if the
    stimulus still has the same impulse, since old ones would give a wrong FFT."""

    def __init__(self, parent, buses: list[tuple[str, int]], real: str, guess,
                 impulse: dict | None, specs_path: Path | None, n_samples: int,
                 prefs: dict | None = None):
        super().__init__(parent)
        self.setWindowTitle('FFT of a recorded impulse response')
        self._buses, self._guess, self._impulse = buses, guess, impulse
        self._sine = impulse is None
        prefs = prefs or {}
        lay = QVBoxLayout(self)
        form = QFormLayout()
        self.real = QComboBox()
        for n, w in buses:
            self.real.addItem(f'{n}  [{w} bits]', n)
        self.imag = QComboBox()
        self.title = QLineEdit()
        self.title.setToolTip('The title of the plot and its window. Until you change it, it follows the '
                              'chosen signals; clear it to go back to that.')
        self.real.currentIndexChanged.connect(self._fill_imag)
        self.imag.currentIndexChanged.connect(self._fill_title)
        names = [n for n, _ in buses]
        self.real.setCurrentIndex(names.index(real) if real in names else 0)
        self._fill_imag()
        if prefs.get('real') and prefs['real'] == self.real.currentData():
            i = self.imag.findData(prefs['imag']) if prefs.get('imag') else 0
            if i >= 0:
                self.imag.setCurrentIndex(i)
        if prefs.get('title'):
            self.title.setText(str(prefs['title']))
            self.title.setModified(True)          # typed earlier: it doesn't follow the signals
        form.addRow('Plot title:', self.title)
        form.addRow('Real part:', self.real)
        form.addRow('Imaginary part:', self.imag)
        hint = QLabel('The imaginary part is guessed from the name (next number, or R -> Q); '
                      'choose another bus of the same width if it is wrong, or "(none)" for a '
                      'real signal.')
        hint.setWordWrap(True)
        form.addRow('', hint)
        self.offset = QSpinBox()
        self.offset.setRange(0, max(0, n_samples - 2))
        # entries kept before sine tests existed have no 'sine': their amplitude (1) is not proposed again
        same = ('offset' in prefs and prefs.get('impulse') == self._impulse_id()
                and prefs.get('sine', False) == self._sine)
        self.offset.setValue(int(_number(prefs['offset'], 0)) if same
                             else math.floor(impulse['period']) if impulse else 0)
        self.offset.setToolTip('The period in which the impulse is applied; sample 0 of the '
                               'response is the value sampled one period later.')
        form.addRow('Offset (periods):', self.offset)
        self.amp = QLineEdit(str(impulse['value']) if impulse else '')
        if self._sine:
            self.offset.setToolTip('Periods skipped at the start; the start-up is also left out '
                                   'automatically if the samples repeat.')
            self.amp.setToolTip('The largest value of the sine: 0 dB = a sine of this amplitude. Until you '
                                'change it, it is 2^(bits - 1) of the real part. If the top bits of the bus are '
                                'only padding, enter 2^(used bits - 1).')
            self._fill_amp()
            self.real.currentIndexChanged.connect(self._fill_amp)
        else:
            self.amp.setToolTip('The impulse value: the samples are divided by it, so 0 dB = unity gain.')
        if same and 'amplitude' in prefs and (not self._sine or prefs.get('real') == self.real.currentData()):
            if str(prefs['amplitude']) != self.amp.text():
                self.amp.setText(str(prefs['amplitude']))
                self.amp.setModified(True)        # typed earlier: it doesn't follow the real part
        form.addRow('Full-scale amplitude:' if self._sine else 'Impulse amplitude:', self.amp)
        ylim = SINE_YLIM if self._sine else DEFAULT_YLIM
        self.ymax = QLineEdit(f'{_number(prefs.get('ymax'), ylim[1]):g}')
        self.ymin = QLineEdit(f'{_number(prefs.get('ymin'), ylim[0]):g}')
        for w in (self.ymax, self.ymin):
            w.setToolTip(f'Y range of the plot in dB (default {ylim[0]:g} to '
                         f'{ylim[1]:g}); the last values used for this test bench are proposed next time.')
        form.addRow('Y max (dB):', self.ymax)
        form.addRow('Y min (dB):', self.ymin)
        lay.addLayout(form)
        if impulse:
            src = (f"Impulse: {impulse['pin']} = {impulse['value']} at tm = {impulse['tm']}, "
                   f"period {math.floor(impulse['period'])}\n(from {specs_path})")
        else:
            src = (f'No impulse found in the stimulus ({specs_path or "not found"}): '
                   'the signal is taken as a sine; 0 dB = a sine of the full-scale amplitude.')
        note = QLabel(src)
        note.setWordWrap(True)
        lay.addWidget(note)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Ok).setText('Plot')
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb)

    def _impulse_id(self) -> list | None:
        """The stimulus's impulse as kept in the prefs: [pin, period, value]."""
        i = self._impulse
        return [i['pin'], round(float(i['period']), 6), i['value']] if i else None

    def prefs(self) -> dict:
        """The entries to keep for this bench; title '' = the default one, which follows the signals."""
        real, imag = self.real.currentData(), self.imag.currentData()
        title = self.title.text().strip()
        return {'title': '' if title == default_title(real, imag) else title, 'real': real, 'imag': imag,
                'offset': self.offset.value(), 'amplitude': self.amp.text().strip(),
                'ymax': float(self.ymax.text()), 'ymin': float(self.ymin.text()),
                'impulse': self._impulse_id(), 'sine': self._sine}

    def _fill_amp(self, *_):
        """Sine test: the full-scale amplitude of the real part's width, unless another was typed."""
        if not (self.amp.isModified() and self.amp.text().strip()):
            self.amp.setText(str(1 << (dict(self._buses).get(self.real.currentData(), 1) - 1)))

    def _fill_imag(self, *_):
        real = self.real.currentData()
        width = dict(self._buses).get(real)
        partners = [n for n, w in self._buses if n != real and w == width]
        self.imag.clear()
        self.imag.addItem('(none: real signal)', None)
        for p in partners:
            self.imag.addItem(p, p)
        g = self._guess(real, partners) if real else None
        if g in partners:
            self.imag.setCurrentIndex(partners.index(g) + 1)

    def _fill_title(self, *_):
        """The default title of the chosen signals, unless the designer typed another."""
        if not (self.title.isModified() and self.title.text().strip()):
            self.title.setText(default_title(self.real.currentData(), self.imag.currentData()))

    def values(self) -> tuple[str, str | None, int, float, PlotRange, str] | None:
        """(real, imaginary, offset, amplitude, PlotRange, title); None if a number is unreadable
        or Y min is not below Y max."""
        try:
            amp = float(self.amp.text())
            ylim = (float(self.ymin.text()), float(self.ymax.text()))
        except ValueError:
            return None
        if ylim[0] >= ylim[1]:
            return None
        real, imag = self.real.currentData(), self.imag.currentData()
        return (real, imag, self.offset.value(), amp if amp != 0 else 1.0,
                PlotRange(*ylim, self._sine),
                self.title.text().strip() or default_title(real, imag))


class FftWindow(QDialog):
    """|FFT| in dB against F (cycles per sample), with the figures below and the matplotlib
    toolbar (zoom, pan, save as PNG). Not modal: several can stay open. ylim.sine: a sine test
    (sine_spectrum) instead of an impulse response."""

    def __init__(self, parent, title: str, h: np.ndarray, info: str,
                 ylim: PlotRange | None = None):
        super().__init__(parent)
        import matplotlib
        from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg, NavigationToolbar2QT
        from matplotlib.figure import Figure
        self.setWindowTitle(title)
        self.setAttribute(Qt.WA_DeleteOnClose)
        matplotlib.rcParams['path.simplify'] = False     # simplification can drop a line one point wide
        sine = ylim is not None and ylim.sine
        self.fig_data = f = sine_spectrum(h) if sine else fft_figures(h)
        fig = Figure(figsize=(8, 5))
        ax = fig.add_subplot(111)
        F = f['F'] if sine else np.arange(f['N']) / f['N']
        ax.plot(F, f['H'], color='b')
        if ylim is None:                       # no range given: 100 dB ending 10-20 dB above the peak
            top = 10 * math.ceil(f['peak_dB'] / 10) + 10
            ylim = PlotRange(top - 100, top)
        ax.set_ylim(ylim.ymin, ylim.ymax)
        ax.set_xlim(*((-0.5, 0.5) if sine else (0, 1)))
        ax.grid(True, alpha=0.3)
        ax.set_xlabel('Frequency F (cycles per sample)')
        ax.set_ylabel(f"|FFT| (dB, 0 dB = {'full-scale sine' if sine else 'unity gain'})")
        ax.set_title(title, parse_math=False, wrap=True)      # as typed: a $ is not a formula
        fig.tight_layout()
        self.canvas = FigureCanvasQTAgg(fig)
        lay = QVBoxLayout(self)
        lay.addWidget(NavigationToolbar2QT(self.canvas, self))
        lay.addWidget(self.canvas)
        if sine:
            text = (f"{info}\nSine test: {f['how']}. Peak {f['peak_dB']:.3f} dB at F = {f['peak_F']:.6f}; largest "
                    f"other line {f['other_dB']:.1f} dB at F = {f['other_F']:.6f}; F = 0: {f['dc_dB']:.1f} dB")
        else:
            text = (f"{info}\nN = {f['N']} samples; peak {f['peak_dB']:.3f} dB at F = {f['peak_F']:.4f}; "
                    f"F = 0: {f['dc_dB']:.2f} dB; -3 dB band F = {f['band_lo']:.4f} to {f['band_hi']:.4f}; "
                    f"last sample {f['tail_dB']:.1f} dB")
        lbl = QLabel(text)
        lbl.setTextInteractionFlags(Qt.TextSelectableByMouse)
        lbl.setWordWrap(True)
        lay.addWidget(lbl)
        self.figure = fig
        self.resize(820, 600)
