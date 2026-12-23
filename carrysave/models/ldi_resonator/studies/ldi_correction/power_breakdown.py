"""Where the remainder's power lies, for the LDI_RSNTR3 spectra (docs/designs/ldi_resonator.md, "Float reference").

  vy models/ldi_resonator/studies/ldi_correction/power_breakdown.py CASE ...      (CarrySave root; records out/ldi_dither/<CASE>_X.txt)

For each record (XR, XQ; 262,144 samples, written by models/ldi_resonator/ldi_rsntr3_model.py or models/ldi_resonator/ldi_reference_float.py) and its
tone-fit report <CASE>_fit.yml (F): the tone at F is fitted and removed; the remainder's FFT bins |R|^2 (LSB^2, DC
and image bins removed) are summed in total, within +-4 and +-64 bins of the tone, and beyond +-1000 bins.
"""
import sys, math
from pathlib import Path
from string import Template
import numpy as np
import yaml

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
LINE = '| $name | $tot | $p4 | $p64 | $far |'
OUT = Path('out/ldi_dither')
print('| Case | Remainder total (dB) | Within ±4 bins (%) | Within ±64 bins (%) | Beyond ±1000 bins (dB) |')
print('|---|---|---|---|---|')
for c in sys.argv[1:]:
  X = np.loadtxt(OUT / f'{c}_X.txt'); z = X[:, 0] + 1j * X[:, 1]; N = len(z); n = np.arange(N)
  F = yaml.safe_load((OUT / f'{c}_fit.yml').read_text())['F']
  e = np.exp(2j * np.pi * F * n); a = np.vdot(e, z) / N
  P = np.abs(np.fft.fft(z - a * e) / N)**2
  k0 = round(F * N); d = np.minimum((n - k0) % N, (k0 - n) % N); P[0] = 0; P[(N - k0) % N] = 0
  tot = P.sum()
  print(setTmplt(LINE, dict(name=c, tot=f'{10 * math.log10(tot):.1f}', p4=f'{100 * P[d <= 4].sum() / tot:.1f}',
                            p64=f'{100 * P[d <= 64].sum() / tot:.1f}', far=f'{10 * math.log10(P[d > 1000].sum()):.1f}')))
