"""Helper for tests/test_wave_xz.py, run as a subprocess: verilogParse's wave_view.py imports
verilogParse's own `lib` package, which can't share a process with SimLib's `lib`.

    vy tests/xz_check.py OUT_DIR      -> prints one JSON object

It writes a small VCD (scalar 0->x->1->z, a bus with one X bit then all Z, a bus never driven,
a 0/1-only scalar, E and E_ whose file names clash), converts it with vcd_to_dat_files, loads it with load_waveforms, builds
the Native viewer's WaveformCanvas offscreen and samples pixel colours.
Plan: ~/.claude/plans/vectorized-marinating-snail.md (part 6).
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

VP = Path('/home/martin/.xschem/verilogParse')
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
os.chdir(VP)
sys.path.insert(0, str(VP))

VCD = """$timescale 1ns $end
$scope module TB $end
$var wire 1 ! A $end
$var wire 4 " B [3:0] $end
$var wire 4 # C [3:0] $end
$var wire 1 $ D $end
$var wire 1 % E $end
$var wire 1 & E_ $end
$upscope $end
$enddefinitions $end
#0
0!
b0 "
bz #
0$
0%
x&
#10
x!
b1x00 "
1$
1%
#20
1!
bz "
0$
#30
z!
b101 "
"""
SPECS = "Constants:\n  PER: 1000\nFinishTime: 40*PER\n"


def main(out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    (out / 'x.vcd').write_text(VCD)
    (out / 'specs.yml').write_text(SPECS)
    import vcd_to_dat_files
    from load_waveforms import load_dat_files
    yml, stuck = vcd_to_dat_files.convert(str(out / 'x.vcd'), str(out / 'specs.yml'), str(out / 'dat'))
    period_s, finish_s, rows, _ = load_dat_files(str(yml), str(out / 'dat'))
    res = {'entries': __import__('yaml').safe_load(Path(yml).read_text())['digital'],
           'rows': rows, 'stuck': stuck,
           'files': {p.name: p.read_text() for p in sorted((out / 'dat' / 'digital').iterdir())}}

    from PySide6.QtWidgets import QApplication
    from PySide6.QtGui import QImage, QColor
    app = QApplication.instance() or QApplication([])
    import wave_view
    c = wave_view.WaveformCanvas()
    c.resize(1400, 400)
    c.load_from_dat_rows(rows, period_s, finish_s)
    c.show()
    app.processEvents()
    c.left_time = 0.0                                   # the whole 40 ns across the plot
    c.major_grid_px = c.waveform_width() / c.finishTm
    c.update()
    app.processEvents()
    img = c.grab().toImage()
    labels = [w.label_text for w in c.waves]
    samples = {}
    for name, t_pu in (('A', 15), ('A', 35), ('A', 5), ('B', 15), ('B', 25), ('C', 15), ('D', 5)):
        i = labels.index(f'TB.{name}')
        r = c.wave_rect(i)
        y_high = r.top() + c.track_height * 0.25
        y_low = r.top() + c.track_height * 0.75
        x = int(c.time_to_x(float(t_pu)))
        if not (c.waveform_left_x() < x < c.waveform_right_x()):
            samples[f'{name}@{t_pu}'] = 'offscreen'
            continue
        pts = {'mid': (y_high + y_low) / 2, 'high': y_high, 'low': y_low}
        samples[f'{name}@{t_pu}'] = {k: QColor(img.pixel(x, int(round(y)))).name() for k, y in pts.items()}
    res['labels'] = labels
    res['samples'] = samples
    res['readout'] = {f'{n}@{t}': c._value_at_time(c.waves[labels.index(f'TB.{n}')], t)
                      for n, t in (('A', 15), ('A', 35), ('B', 15), ('B', 25), ('C', 5), ('B', 35))}
    return res


if __name__ == '__main__':
    print(json.dumps(main(Path(sys.argv[1])), default=str))
