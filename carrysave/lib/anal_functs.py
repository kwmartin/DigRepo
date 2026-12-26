# anal_functs.py
#
# This script is primarilly intended to be a utility app to analyze impulse responses
# by plotting the magnitude response of FFTs.
#
# At this time, the script is working but very rough. There is a lot of extraneous routines, imports, etc.
# that were used during development and trying differenet alternatives. These will be removed
# in the future, but this has not happened yet. For the curious, they might be of minor interest? For example,
# fltrAllPass() can be used to obtain a 90 degree phase shift in a positive pass filter, to isolate the positive
# frequency component of a cisoid (this is completely tangent to using this app in analyzing impulse responses).
# Also, we have not yet decided whether to use matplotlib or pyqtgraph? Currently, we are using
# matplotlib because of the ease of saving to a *.png file (right most icon).
#
# Notes: 1) If there are broad skirts, you have not analyzed an exact integer of periods of the input signal.
#        2) If you see the output at 0 is an anomoly, it is due to a dc offset.
#        3) I think the file IO stuff, might be useful for others as an example, especially np.genfromtxt(), and
#           from scipy.io import savemat
#
# Summary: save this somewhere if you are into complex signal processing; when I clean it, everything
# extraneous will be deleted.
#

import sys, os
import numpy as np
from cmath import *
from math import *
from scipy.signal import *
from string import Template
from scipy.io import savemat
from io import StringIO
from scipy import io, integrate, linalg, signal
from scipy.sparse.linalg import cg, eigs
import inspect
import argparse
import textwrap
from time import sleep
import subprocess
from pathlib import Path

import matplotlib

# matplotlib.use("TkAgg")
import matplotlib.pyplot as plt  # matplotlib.use('TkAgg')
matplotlib.rcParams["path.simplify"] = False   # long spectra: simplification drops narrow peaks (a +11 dB bin was drawn at -30 dB)

import pyqtgraph as pg
from pyqtgraph.Qt import QtCore
import pyqtgraph.multiprocess as mp

proc = mp.QtProcess(processRequests=False)
rpg = proc._import("pyqtgraph")
app = rpg.mkQApp("PyQtGraph Plot")
win = None
qtplt = None

import trace

hx2byts = lambda hx: bytes.fromhex(hx)
byts2hx = lambda byts: bytes.hex(byts)
str2byts = lambda str: str.encode("utf_8")
byts2str = lambda byts: byts.decode("utf-8")
rnPrcs = lambda args: subprocess.run(
    args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60
)
rnPrcsOut = lambda args: byts2str(
    subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout,
    timeout=60,
)
pltCoid = lambda coid: drwPlt(coid.real, coid.imag)


def trnc(dat, per):
    np = per * int(len(dat) / per)
    return dat[-np:]


def applyTmplt(str, dct, strip=False):
    rtrnStr = Template(str).substitute(dct)
    if strip:
        rtrnStr = rtrnStr.rstrip()
    return rtrnStr


def hermition(A, **kwargs):
    return np.conj(A, **kwargs).T


H = hermition


def trace_main():
    # create a Trace object, telling it what to ignore, and whether to
    # do tracing or line-counting or both.
    tracer = trace.Trace(ignoredirs=[sys.prefix, sys.exec_prefix], trace=0, count=1)

    # run the new command using the given tracer
    tracer.run("main()")

    # make a report, placing output in the current directory
    r = tracer.results()
    r.write_results(show_missing=True, coverdir=".")


def get_file_data(fileNm: str, columns: list, nmb2skip=0):
    with open(fileNm, "r") as flPt:
        clmns = tuple(range(len(columns)))
        dat = flPt.read()
        inDat = np.genfromtxt(StringIO(dat), usecols=clmns, skip_header=nmb2skip)
        inpDat = {}
        for i, clmn in enumerate(columns):
            try:
                if inDat.ndim == 2:
                    inpDat[clmn] = inDat[:, clmns[i]]
                else:
                    inpDat[clmn] = inDat[:]
            except:
                print(f"Error reading data from {fileNm}")
    return inpDat


def get_real_data(fileNm: str, columns: list, nmb2skip=0):
    inpDat = _get_real_data(fileNm, columns, nmb2skip)
    return {k: v[RANGE] for k, v in inpDat.items()}   # --start/--end (all samples by default)


def _get_real_data(fileNm: str, columns: list, nmb2skip=0):
    with open(fileNm, "r") as flPt:
        clmns = tuple(range(len(columns)))
        dat = flPt.read()
        inDat = np.genfromtxt(StringIO(dat), usecols=clmns, skip_header=nmb2skip)
        inpDat = {}
        for i, clmn in enumerate(columns):
            try:
                if inDat.ndim == 2:
                    inpDat[clmn] = inDat[:, clmns[i]]
                else:
                    inpDat[clmn] = inDat[:]
            except:
                print(f"Error reading data from {fileNm}")
    return inpDat


def move_figure(f, x, y):
    """Move figure's upper left corner to pixel (x, y)"""
    backend = matplotlib.get_backend()
    if not hasattr(f.canvas.manager, "window"):   # no window (--no-show: Agg backend)
        return
    if backend == "TkAgg":
        f.canvas.manager.window.wm_geometry("+%d+%d" % (x, y))
    elif backend == "WXAgg":
        f.canvas.manager.window.SetPosition((x, y))
    else:
        # This works for QT and GTK
        # You can also use window.setGeometry
        f.canvas.manager.window.move(x, y)


def qtPlt(x=None, y=[], title="Magnitude Plot", xlim=None, ylim=None):
    global rpg, win, qtplt
    aa = 0
    if not isinstance(y, np.ndarray):
        ydat = np.array(y)
    else:
        ydat = y
    if x == []:
        xaxis = None
    else:
        xaxis = x

    rpg.setConfigOption("background", "w")
    rpg.setConfigOption("foreground", "b")
    rpg.mkPen(cosmetic=False, width=2.5, color="b")

    win = rpg.GraphicsLayoutWidget(show=True, title=title)
    win.resize(1000, 800)
    win.setWindowTitle(title)

    # Enable antialiasing for prettier plots
    rpg.setConfigOptions(antialias=True)

    colors = ["r", "b", "g", "y"]
    plt = win.addPlot()

    if ydat.ndim == 1:
        plt.plot(x=xaxis, y=ydat, pen="r")
    else:
        for i, y in enumerate(ydat):
            plt.plot(x=xaxis, y=y, pen=colors[i])

    plt.setLabel("left", "Magnitude")
    plt.setLabel("bottom", "Freq")

    if not ylim == None:
        plt.setYRange(ylim[0], ylim[1])

    if not xlim == None:
        plt.setXRange(xlim[0], xlim[1])

    return plt


def drwPlt(cs, sn):
    fig = plt.figure(figsize=(8, 6))
    move_figure(fig, 500, 200)
    n = np.size(sn)
    rng = np.arange(0, n)
    plt.plot(rng, sn, label="sine")
    plt.plot(rng, cs, label="cos")
    plt.title("Plot of Sine and Cosine Functions")
    plt.legend(loc="upper right", bbox_to_anchor=(1.0, 1.0))
    plt.show(block=True)
    a = 0


def pltArry(arry):
    fig = plt.figure(figsize=(8, 6))
    move_figure(fig, 500, 200)
    n = np.size(arry)
    rng = np.arange(0, n)
    plt.plot(rng, arry, label="Array")
    plt.title("Plot of Array")
    plt.legend(loc="upper right", bbox_to_anchor=(1.0, 1.0))
    plt.show(block=True)
    a = 0


def magFFT(vals, Nlen=False):
    N = len(vals)
    if Nlen == False:
        FFT = np.fft.fft(vals)
    else:
        N = Nlen
        FFT = np.fft.fft(vals, n=Nlen)

    AFFT = abs(FFT) / N
    AdB = 20.0 * np.log10(AFFT + 1e-60)
    xaxis = list(map(lambda x: float(x) / float(N), range(N)))
    return (xaxis, AdB)


def make_base_plot(xaxis, AdB, ylim=None, title=None, color="b"):
    fig, ax = plt.subplots(figsize=(10, 8))
    ax.plot(xaxis, AdB, color=color)
    ax.set_ylabel("Magnitude (dB)", fontsize=22)      # larger axis label
    ax.set_xlabel("Frequency", fontsize=22)      # larger axis label
    if title is not None:
        ax.set_title(title, fontsize=26)         # larger title

    if ylim is not None:
        ax.set_ylim(ylim)

    # Increase tick label font size (numbers on axes)
    ax.tick_params(axis='both', which='major', labelsize=20)

    # Reduce number of y-axis ticks (e.g., ~5 ticks)
    ax.locator_params(axis='y', nbins=6)

    return fig, ax

def add_curve(ax, xaxis2, AdB2, color="red", **plot_kwargs):
    ax.plot(xaxis2, AdB2, color=color, **plot_kwargs)


def on_key(event):
    # any key closes and lets the script finish
    plt.close(event.canvas.figure)


def close_on_key(event):
    if event.key == "q":  # or 'enter', 'escape', etc.
        plt.close(event.canvas.figure)


def datPlt(data, ylim=None, title=None, ax=None, color="r"):
    N = len(data)

    if ax is None:
        fig, ax = plt.subplots(figsize=(10, 8))
        ax.plot(data, color=color)
        if not ylim is None:
            ax.set_ylim(ylim)
        if not title is None:
            ax.set_title(title)
        move_figure(fig, 700, 400)
        return fig, ax
    else:
        ax.plot(data, color=color)
        return ax


def fftPlt(
    vals, ylim=[-80, 1], Nlen=False, title=None, Offset=False, ax=None, color="r",
    impulse=False,
):
    # impulse=True: vals is an impulse response h normalized to a unit impulse, so |FFT(h)| is
    # the filter's gain |H| for a sinusoid at each bin; no 1/N (passband of a unity-gain filter = 0 dB).
    # impulse=False: vals is a periodic signal; 1/N gives the amplitude of each component.
    if Offset:
        vals = vals - vals[-1]

    N = len(vals)

    if Nlen == False:
        FFT = np.fft.fft(vals)
    else:
        N = Nlen
        FFT = np.fft.fft(vals, n=Nlen)

    AFFT = abs(FFT) if impulse else abs(FFT) / N
    AdB = 20.0 * np.log10(AFFT + 1e-60)
    xaxis = list(map(lambda x: float(x) / float(N), range(N)))

    # plt.ion()               # turn on interactive mode

    if ax is None:
        fig, ax = make_base_plot(xaxis, AdB, ylim, title, color="b")
        move_figure(fig, 500, 200)
        return fig, ax
    else:
        ax.plot(xaxis, AdB, color=color)
        return ax
    # plt.draw()
    # plt.pause(0.001)

    # plt.savefig("/home/Dropbox/programming/Python/cmplxApprx/figs/FFT.pdf")
    # plt.savefig("/home/Dropbox/programming/Python/cmplxApprx/figs/FFT.png")


def fltrAllPass(fpT, data):
    wpT = 2 * tan(pi * fpT)
    K = (1 - 2 / wpT) / (1 + 2 / wpT)
    A = [1, K]
    B = [K, 1]
    y = lfilter(B, A, data)
    return y


def anal_cis(file_nm, per):
    inDat = get_file_data(file_nm, ["cos", "sin"], nmb2skip=11)
    cs = trnc(inDat["cos"], per)
    sn = trnc(inDat["sin"], per)

    cmplxOid = cs + 1.0j * sn

    # specify number of signal periods in FFT so it is exactly periodic
    NPER = 256
    dB_min = -10
    fig, ax = fftPlt(
        cmplxOid, ylim=[dB_min, 130], Nlen=per * NPER, title="FFT Magnitude"
    )

    (xaxis, absFFT) = magFFT(cmplxOid)
    qtplt = qtPlt(x=xaxis, y=absFFT, title="Magnitude FFT", ylim=[dB_min, 130])

    savemat("inDat.mat", inDat)

    while 1:
        sleep(0.1)

    aa = 0


def data_plot(file_nms):
    file_nm = file_nms[0]
    path = Path(file_nm)
    with path.open() as f:
        first_ln = f.readline().strip()
        n_cols = len(first_ln.split())

    if n_cols == 2:
        inDat = get_real_data(file_nm, ["X", "Y"], nmb2skip=0)
        dat1 = inDat["X"]
        dat2 = inDat["Y"]

        fig, ax = datPlt(dat1, color="b")
        ax = datPlt(dat2, color='r', ax=ax)

    elif n_cols == 1:
        inDat = get_real_data(file_nm, ["X"], nmb2skip=0)
        dat = inDat["X"]

        fig, ax = datPlt(dat, color="b")

    if len(file_nms) > 1:
        colors = ["r", "g", "m", "c"]
        for i in range(1, len(file_nms)):
            file_nm = file_nms[i]
            path = Path(file_nm)
            with path.open() as f:
                first_ln = f.readline().strip()
                n_cols = len(first_ln.split())

            if n_cols == 2:
                inDat2 = get_real_data(file_nm, ["X", "Y"], nmb2skip=0)
                dat3 = inDat2["X"]
                dat4 = inDat2["Y"]

                ax = datPlt(dat3, color="g", ax=ax)
                ax = datPlt(dat4, color='m', ax=ax)

            elif n_cols == 1:
                inDat3 = get_real_data(file_nm, ["X"], nmb2skip=0)
                dat5 = inDat3["X"]

                ax = datPlt(dat5, color=colors[i], ax=ax)

    finish(fig)
    aa = 0


def cmplx_plot(file_nms, per, lims):
    file_nm = file_nms[0]
    path = Path(file_nm)
    with path.open() as f:
        first_ln = f.readline().strip()
        n_cols = len(first_ln.split())

    if n_cols == 2:
        inDat = get_real_data(file_nm, ["X", "Y"], nmb2skip=0)
        cs = inDat["X"]
        sn = inDat["Y"]

        cmplxOid = cs + 1.0j * sn

        # specify number of signal periods in FFT so it is exactly periodic
        dat_len = len(cs)
        nlen = (dat_len // per) * per
        # NPER = 256
        # fig, ax = fftPlt(cmplxOid, ylim=lims, Nlen=per * NPER, title="FFT Magnitude")
        fig, ax = fftPlt(cmplxOid, ylim=lims, Nlen=nlen, title="FFT Magnitude")
    elif n_cols == 1:
        inDat = get_real_data(file_nm, ["X"], nmb2skip=0)
        dat = inDat["X"]
        dB_min = -30
        dB_max = 120

        # if plotting an impulse response, and there is an anomoly at dc, try setting
        # Offset=True. This assumes all data has an offset of the last element and removes
        # this offset.
        fig, ax = fftPlt(dat, ylim=lims, title="FFT Magnitude", Offset=False)

        aa = 0
    finish(fig)
    aa=0


def filter_plot(file_nms, lims):
    file_nm = file_nms[0]
    path = Path(file_nm)
    with path.open() as f:
        first_ln = f.readline().strip()
        n_cols = len(first_ln.split())

    if n_cols == 2:
        inDat = get_real_data(file_nm, ["X", "Y"], nmb2skip=0)
        cs = inDat["X"]
        sn = inDat["Y"]

        cmplxOid = cs + 1.0j * sn

        fig, ax = fftPlt(cmplxOid, ylim=lims, title="FFT Magnitude", Offset=False, impulse=True)
    elif n_cols == 1:
        inDat = get_real_data(file_nm, ["X"], nmb2skip=0)
        dat = inDat["X"]

        # if plotting an impulse response, and there is an anomoly at dc, try setting
        # Offset=True. This assumes all data has an offset of the last element and removes
        # the offset.
        fig, ax = fftPlt(dat, ylim=lims, title="FFT Magnitude", Offset=False, impulse=True)

    if len(file_nms) > 1:
        colors = ["r", "g", "m", "c", "b", "crimson", "y"]
        for i in range(1, len(file_nms)):
            file_nm = file_nms[i]
            path = Path(file_nm)
            with path.open() as f:
                first_ln = f.readline().strip()
                n_cols = len(first_ln.split())

            if n_cols == 2:
                inDat = get_real_data(file_nm, ["X", "Y"], nmb2skip=0)
                cs = inDat["X"]
                sn = inDat["Y"]

                cmplxOid = cs + 1.0j * sn

                ax = fftPlt(
                    cmplxOid,
                    ylim=lims,
                    title="FFT Magnitude",
                    Offset=False,
                    impulse=True,
                    ax=ax,
                    color=colors[i],
                )
            elif n_cols == 1:
                inDat = get_real_data(file_nm, ["X"], nmb2skip=0)
                dat = inDat["X"]

                # if plotting an impulse response, and there is an anomoly at dc, try setting
                # Offset=True. This assumes all data has an offset of the last element and removes
                # the offset.
                ax = fftPlt(
                    dat,
                    ylim=lims,
                    title="FFT Magnitude",
                    Offset=False,
                    impulse=True,
                    ax=ax,
                    color=colors[i],
                )

    finish(fig)

    # plt.pause(0.001)

    # plt.waitforbuttonpress()   # returns when input happens [web:83][web:89]
    # plt.close(fig)             # closes the window

    aa = 0


# ---- Settings of a run (set in __main__ from the options) and the fit method of --freq ----
RANGE = slice(None)                     # --start/--end: the samples analysed
OUT = {"png": None, "show": True}       # --png FILE, --no-show
TXT = None                              # texts of lib/anal_functs.yaml (string.Template)


def finish(fig):
    """Save the plot (--png) and show it until 'q' (unless --no-show)."""
    if OUT["png"]:
        fig.savefig(OUT["png"], dpi=110)
    if OUT["show"]:
        fig.canvas.mpl_connect("key_press_event", close_on_key)
        plt.show()
    else:
        plt.close(fig)


def read_record(file_nm):
    """The record of one file: 1 column = real, 2 columns = X + jY; the --start/--end range."""
    with Path(file_nm).open() as f:
        n_cols = len(f.readline().split())
    if n_cols >= 2:
        d = get_real_data(file_nm, ["X", "Y"])
        return d["X"] + 1.0j * d["Y"]
    return get_real_data(file_nm, ["X"])["X"]


def tone_fit(x, F, fit_image=False):
    """Least-squares fit of the record x[n] with a perfect tone of F cycles per sample (designer, 2026-12-01).
    Complex x: a*e^{j w n} (fit_image: + b*e^{-j w n}); real x: c*cos(w n) + s*sin(w n), as the complex tone
    a = c - j s. Returns (a, b or None, the fitted waveform)."""
    n = np.arange(len(x))
    e = np.exp(2j * np.pi * F * n)
    if np.iscomplexobj(x):
        if not fit_image:
            a = np.vdot(e, x) / len(x)                       # e^H x / N: exact least squares, |e[n]| = 1
            return a, None, a * e
        B = np.column_stack([e, np.conj(e)])
        (a, b), *_ = np.linalg.lstsq(B, x, rcond=None)
        return a, b, B @ np.array([a, b])
    B = np.column_stack([e.real, e.imag])
    (c, s), *_ = np.linalg.lstsq(B, x, rcond=None)
    return c - 1j * s, None, B @ np.array([c, s])


def freq_search(x, F):
    """The F within +-1 bin of the given one that maximizes the fitted tone amplitude (golden-section search)."""
    N = len(x)
    amp = lambda f: abs(tone_fit(x, f)[0])
    lo, hi = F - 1.0 / N, F + 1.0 / N
    g = (sqrt(5) - 1) / 2
    for _ in range(80):
        m1, m2 = hi - g * (hi - lo), lo + g * (hi - lo)
        if amp(m1) < amp(m2):
            lo = m1
        else:
            hi = m2
    return (lo + hi) / 2


def db(v):
    return 20.0 * np.log10(abs(v) + 1e-60)


def fit_plot(file_nm, F, lims, fit_image=False, search=False, report=None, title=None, zoom=None, source=None, near=None):
    """--freq: (a) fit the perfect tone, (b) subtract it, (c) FFT of the remainder (amplitude per bin, 1/N),
    (d) plot it with the tone added back as an impulse of its amplitude at F. The quadrature error is the
    remainder's bin at -F (1 - F on the 0...1 axis). Prints and (--report) saves the figures.
    title: the plot title ($file = the file name; default TXT fit_title). zoom: a second panel F +- zoom.
    source: a small grey line in the bottom right corner saying what produced the data.
    near: also the largest spur within F +- near (cycles per sample), DC and image left out: near_spur_dB, near_spur_F."""
    x = read_record(file_nm)
    N = len(x)
    F_given = F
    if search:
        F = freq_search(x, F)
    a, b, w = tone_fit(x, F, fit_image)
    r = x - w
    R = np.fft.fft(r) / N
    cplx = np.iscomplexobj(x)
    A = abs(a) if cplx else abs(a)                         # tone amplitude (LSB): |a| (real: the cosine's amplitude)
    p_tone = A ** 2 if cplx else A ** 2 / 2
    p_rem = float(np.mean(abs(r) ** 2))
    kimg = int(round(((-F) % 1) * N)) % N                  # the bin at -F
    img = b if b is not None else (R[kimg] if cplx else None)
    mag = abs(R)
    kmax = int(np.argmax(mag))
    excl = {0, kimg} if cplx else {0}
    mag2 = mag.copy(); mag2[list(excl)] = 0
    kspur = int(np.argmax(mag2))
    fig = {"file": str(file_nm), "N": N, "F": float(F), "F_given": float(F_given),
           "F_search_minus_given_bins": float((F - F_given) * N),
           "cycles": float(F * N), "complex": bool(cplx),
           "tone_amplitude": float(A), "tone_dB": float(db(A)), "tone_phase_deg": float(np.degrees(np.angle(a))),
           "image_dB": None if img is None else float(db(img)),
           "image_dBc": None if img is None else float(db(img) - db(A)),
           "image_from": "fit" if b is not None else ("remainder FFT bin %d" % kimg if cplx else "none (real record)"),
           "image_bin_offset": float(kimg - ((-F) % 1) * N) if cplx else None,
           "dc_dB": float(db(R[0])),
           "largest_bin_dB": float(db(mag[kmax])), "largest_bin_F": kmax / N,
           "largest_spur_dB": float(db(mag2[kspur])), "largest_spur_F": kspur / N,
           "sfdr_dB": float(db(A) - db(mag[kmax])),
           "snr_dB": float(10 * np.log10(p_tone / max(p_rem, 1e-300)))}
    if near:
        dist = abs((np.arange(N) / N - F + 0.5) % 1 - 0.5)
        knear = int(np.argmax(np.where(dist <= near, mag2, 0)))
        fig |= {"near": near, "near_spur_dB": float(db(mag2[knear])), "near_spur_F": knear / N}
    print(applyTmplt(TXT["fit_report"], {k: ("-" if v is None else (f"{v:.6g}" if isinstance(v, float) else v))
                                       for k, v in fig.items()}))
    if report:
        import yaml
        Path(report).write_text(yaml.safe_dump(fig, sort_keys=False))
    xaxis = np.arange(N) / N
    ttl = applyTmplt(title or TXT["fit_title"], {"file": Path(file_nm).name})
    if zoom:
        f, axs = plt.subplots(2, 1, figsize=(10, 10))
        axs[0].plot(xaxis, db(R), color="b", linewidth=0.6)
        axs[0].set_title(ttl, fontsize=22)
        fz = F % 1
        xs = ((xaxis - fz + 0.5) % 1) - 0.5 + fz          # wrapped about F: a zoom past 0 shows negative frequencies
        o = np.argsort(xs); xs, Rz = xs[o], db(R)[o]
        m = (xs >= fz - zoom) & (xs <= fz + zoom)
        axs[1].plot(xs[m], Rz[m], color="b", linewidth=0.8)
        axs[1].set_xlim(fz - zoom, fz + zoom)
        axs[1].set_title(applyTmplt(TXT["zoom_title"], {"zoom": f"{zoom:g}"}), fontsize=18)
        for a_ in axs:
            a_.set_ylim(lims); a_.set_ylabel(TXT["y_label"], fontsize=16); a_.set_xlabel(TXT["x_label"], fontsize=16)
            a_.tick_params(axis="both", which="major", labelsize=14); a_.grid(alpha=0.3)
        f.tight_layout()
    else:
        f, ax = make_base_plot(xaxis, db(R), ylim=lims, title=ttl)
        axs = [ax]
    bottom = lims[0] if lims else min(db(R))
    for ax in axs:
        ax.vlines([F % 1], bottom, [db(A)], colors="r", linewidth=2, label=TXT["tone_label"])   # F < 0: at 1 + F
        if b is not None:
            ax.vlines([(-F) % 1], bottom, [db(b)], colors="m", linewidth=2, label=TXT["image_label"])
        ax.legend(loc="upper right", fontsize=14)
    if source:
        f.text(0.98, 0.006, source, ha="right", va="bottom", fontsize=12, color="0.35")
    move_figure(f, 500, 200)
    finish(f)
    return fig


def impulse_report(file_nms, report):
    """--report without --freq: figures of each impulse response h (|H| = |FFT(h)|, no 1/N)."""
    import yaml
    out = []
    for fn in file_nms:
        h = read_record(fn)
        H = db(np.fft.fft(h))
        k = int(np.argmax(H))
        lo = k
        while H[lo - 1] > H[k] - 3 and lo - 1 > k - len(H):
            lo -= 1
        hi = k
        while H[(hi + 1) % len(H)] > H[k] - 3 and hi + 1 < k + len(H):
            hi += 1
        out.append({"file": str(fn), "N": len(h), "peak_dB": float(H[k]), "peak_F": k / len(H),
                    "dc_dB": float(H[0]), "band_lo": lo / len(H), "band_hi": hi / len(H),
                    "tail_dB": float(db(h[-1]))})
    Path(report).write_text(yaml.safe_dump(out, sort_keys=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=textwrap.dedent(
            """\
          Analze a data signal using an FFT.
          The data file should be a column or columns
          generated by a simulation. If --period is not
          specified, it is assumed the data comes from an
          impulse response analysis of a filter. If --period
          is specified, (followed by the period), it is assumed
          the data is an integer number of periods from an oscillator.
        """
        ),
        formatter_class=argparse.RawTextHelpFormatter,
    )

    parser.add_argument(
        "file_nms",
        nargs="+",
        help=f"Specify the name of the data file",
    )

    parser.add_argument(
        "-p",
        "--period",
        type=int,
        default=None,
        help="Specify the period when the data input is periodic",
    )

    parser.add_argument(
        "-d",
        "--data",
        action="store_true",
        help="Specify -d to plot two data waveforms for comparison",
    )

    parser.add_argument(
        "-l",
        "--lims",
        nargs=2,
        type=int,
        metavar=("LOW", "HIGH"),
        default=None,
        help="Lower and upper limits in dB",
    )

    parser.add_argument(
        "-np",
        "--npers",
        type=int,
        default=None,
        help="number of periods to analyze using FFT",
    )

    parser.add_argument("--freq", type=float, default=None,
                        help="exact tone frequency (cycles per sample; < 0 for a tone turning clockwise): fit the tone, subtract it, FFT the remainder,\n"
                             "plot it with the tone added back as an impulse (first file only)")
    parser.add_argument("--fit-image", action="store_true", help="with --freq: fit tone and image (-F) together")
    parser.add_argument("--freq-search", action="store_true",
                        help="with --freq: refine F (within +-1 bin) to the largest fitted tone; reports the difference")
    parser.add_argument("--start", type=int, default=None, help="first sample analysed (index after the header)")
    parser.add_argument("--end", type=int, default=None, help="end sample (Python slice end, exclusive)")
    parser.add_argument("--report", default=None, help="with --freq: write the figures as YAML to this file")
    parser.add_argument("--title", default=None, help="with --freq: plot title ($file = the file name)")
    parser.add_argument("--zoom", type=float, default=None, help="with --freq: add a panel of F +- ZOOM cycles per sample")
    parser.add_argument("--png", default=None, help="also save the plot to this PNG file")
    parser.add_argument("--no-show", action="store_true", help="do not open the plot window (with --png)")

    args = parser.parse_args()
    import yaml
    TXT = yaml.safe_load((Path(__file__).resolve().parent / "anal_functs.yaml").read_text())
    RANGE = slice(args.start, args.end)
    OUT["png"], OUT["show"] = args.png, not args.no_show
    if args.no_show:
        plt.switch_backend("Agg")
    if args.lims is not None:
        lims = args.lims
    else:
        lims = [-40, 60]

    if args.npers is not None:
        npers = args.npers
    else:
        npers = 1024

    if args.freq is not None:
        fit_plot(args.file_nms[0], args.freq, args.lims or [-40, 130], args.fit_image, args.freq_search, args.report,
                 args.title, args.zoom)
    elif args.data == True:
        data_plot(args.file_nms)
    elif args.period is not None:
        cmplx_plot(args.file_nms, args.period, lims)
        # or we might want to change to
        # anal_cis(args.file_nm, args.period)
    else:
        if args.report:
            impulse_report(args.file_nms, args.report)
        filter_plot(args.file_nms, lims)
