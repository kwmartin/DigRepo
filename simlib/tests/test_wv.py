"""Tests of the stand-alone viewer (wv.py; docs/wv.md).

    vy tests/test_wv.py                  small files made here: clock, finish time, messages, signal list
    vy tests/test_wv.py BENCH [BENCH..]  also: the bench's VCD converted with wv's specs and with its real specs file
                                         must give the same signals, values and times, and the same period
    vy tests/test_wv.py FILE.raw ...     also: every signal of the raw file, in the window, equals raw_load's values
"""
import contextlib
import filecmp
import io
import os
import subprocess
import sys
import tempfile
from pathlib import Path

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
ROOT = Path(__file__).resolve().parent.parent
VP = Path('/home/martin/.xschem/verilogParse')
SIMS = Path('/home/martin/.xschem/simulations')
sys.path[:0] = [str(VP)]
import vcd_open as O                     # noqa: E402
import vcd_to_dat_files as V             # noqa: E402

HEAD = ('$timescale 1ps $end\n$scope module TB $end\n$var reg 1 ! CLK $end\n$var reg 1 " RST $end\n'
        '$var wire 4 # A [3:0] $end\n$scope module X $end\n$var wire 1 $ Q $end\n$upscope $end\n$upscope $end\n'
        '$enddefinitions $end\n')


def body(clk='!', per=500, n=10, delay=0):
    out = ['#0', f'0{clk}', '1"', 'bx #', 'z$']
    for k in range(n):
        out += [f'#{delay + per // 2 + k * per}', f'1{clk}', f'b{k % 16:b} #', f'{k % 2}$',
                f'#{delay + per + k * per}', f'0{clk}']
    return '\n'.join(out) + '\n'


def write(top, name, text):
    p = Path(top) / name
    p.write_text(text)
    return p


def fails(call, *args):
    try:
        call(*args)
    except O.VcdError as exc:
        return str(exc)
    raise AssertionError('no error')


def test_small(top):
    f = O.VcdFile(write(top, 'a.vcd', HEAD + body(delay=30)))
    assert (f.clock, f.per_ps, f.finish_ps) == ('TB.CLK', 500, 5030), f.info()
    assert f.names == ['TB.CLK', 'TB.RST', 'TB.A', 'TB.X.Q'] and len(f.top_names()) == 3
    times = V.clock_sample_times(f.specs(), {'PER': 500.0}, 5030e-12)['times_s']
    assert abs(times[0] - (280 - 25) * 1e-12) < 1e-18                # 0.05 period before the first rise, at 280 ps
    assert O.VcdFile(f.path, 200).per_ps == 200
    f = O.VcdFile(write(top, 'fs.vcd', HEAD.replace('1ps', '1fs') + body(per=500000)))
    assert (f.per_ps, f.finish_ps) == (500, 5000)
    f = O.VcdFile(write(top, 'ck.vcd', HEAD.replace('CLK', 'strobe') + body()))
    assert f.clock is None and f.per_ps == 250                       # no clock's name: the time between input changes
    f = O.VcdFile(write(top, 'none.vcd', HEAD + '#0\n0!\n#70\nb1 #\n'))
    assert f.clock is None and f.per_ps == 1000 and 'Clock' not in f.specs()
    f = O.VcdFile(write(top, 'cut.vcd', HEAD + body() + '#99'))      # still being written: no complete last line
    assert f.finish_ps == 5000
    big = body() + ''.join('b1 #\n' for _ in range(40000)) + '#5100\n' + 'b1 #\n' * 40000
    assert O.VcdFile(write(top, 'tail.vcd', HEAD + big)).finish_ps == 5100
    assert 'does not end' in fails(O.VcdFile, write(top, 'h.vcd', HEAD[:60]))
    assert 'no simulated time' in fails(O.VcdFile, write(top, 't.vcd', HEAD))


def test_messages(top):
    sys.path.insert(1, str(ROOT))
    import wv
    for name, text, want in (('e.vcd', '', 'empty'), ('x.txt', 'hello', 'neither')):
        try:
            wv.kind_of(write(top, name, text))
        except wv.NotShown as exc:
            assert want in str(exc)
        else:
            raise AssertionError(name)
    assert wv.kind_of(write(top, 'noend', HEAD)) == 'vcd'
    groups = wv.raw_groups([('time', 'time'), ('v(a)', 'voltage'), ('i(v1)', 'current')], ['v(a)', 'i(v1)'])
    assert [g['label'] for g in groups] == ['Voltages', 'Currents']


def test_window(top):
    """A VCD in the real window: rows, an added signal, the time span kept, nothing written beside the file."""
    code = f'''
import sys; sys.path.insert(0, {str(VP)!r})
import vcd_open as O, wave_view as W
from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox
app = QApplication([])
s = O.VcdSource(O.VcdFile({str(Path(top) / 'only/a.vcd')!r}), {str(Path(top) / 'work')!r}, lambda: None)
W._glbls.data_dir = s.data_dir
s.show(None)
w = W.MainWindow(source=s); w.show(); app.processEvents()
names = lambda: [r.label_text for r in w.viewer.waves]
assert names() == ['TB.A', 'TB.CLK', 'TB.RST'], names()
import signal_picker
signal_picker.pick_signals = lambda *a: ['TB.X.Q']
w.viewer.show_range(2, 4); before = w.viewer.left_time, w.viewer.visible_time_span()
w._on_add_signals(); app.processEvents()
assert 'TB.X.Q' in names(), names()
assert abs(w.viewer.left_time - before[0]) < .01 and abs(w.viewer.visible_time_span() - before[1]) < .01
assert w._check_stale() is None
# saving: the three kinds, and the window looks the same afterwards
import wave_save
before = w.grab().toImage()
for e, head in (('pdf', b'%PDF'), ('png', b'\\x89PNG'), ('jpg', b'\\xff\\xd8')):
    q = {str(Path(top) / 'work')!r} + '/saved.' + e
    wave_save.save(q, w._render_to_printer, w._printed_panes())
    assert open(q, 'rb').read(4).startswith(head), e
app.processEvents()
assert w.grab().toImage() == before
from PySide6.QtGui import QImage
pic = QImage({str(Path(top) / 'work')!r} + '/saved.png')
assert pic.pixelColor(4, pic.height() // 2).name() == '#ffffff'      # the name column too
'''
    only = Path(top) / 'only'
    only.mkdir()
    (Path(top) / 'work').mkdir()
    write(only, 'a.vcd', HEAD + body())
    r = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True, cwd=only)
    assert r.returncode == 0, r.stderr[-2000:]
    assert os.listdir(only) == ['a.vcd']


def test_picker():
    sys.path.insert(1, str(ROOT / 'lib'))
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    import signal_picker as P
    d = P.SignalPicker(None, ['TB.X.DATA', 'TB.CLK', 'TB.Y.data2'])
    assert not d.add.isEnabled() and app
    d.search.setText('data y')
    assert d.chosen() == ['TB.Y.data2'] and d.add.isEnabled()
    d.search.setText('nothing')
    assert d.chosen() == [] and not d.add.isEnabled()


def test_samples():
    """The samples of the package give what the tutorial in docs/wv_README.md says."""
    f = O.VcdFile(ROOT / 'samples/counter.vcd')
    assert (f.clock, f.per_ps, f.finish_ps, len(f.top_names())) == ('TB_COUNTER.CLK', 1000, 100000, 4)
    sys.path.insert(1, str(ROOT))
    import wv
    from raw_load import parse_header, read_header
    variables = parse_header(read_header(ROOT / 'samples/inverter.raw')[0])[1]
    assert [len(g['waves']) for g in wv.raw_groups(variables, [n for n, _ in variables[1:]])] == [3, 2]


def compare_bench(bench, top):
    """The same VCD converted twice: with the bench's own specs file, and with the one wv makes."""
    vcd = SIMS / f'{bench.lower()}_tb.vcd'
    real = ROOT.parent / bench / 'VerilogSpecs' / f'{bench}.yml'
    f = O.VcdFile(vcd)
    (Path(top) / bench).mkdir()
    src = O.VcdSource(f, Path(top) / bench, None)
    other = Path(top) / bench / 'real'
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        names = f.top_names()                         # an entry each, also when the test bench's own were not recorded
        src.show(names)
        V.ensure(str(vcd), str(real), str(other), names)
        V.select(str(other), names)
    a, b = (V.rd_yml(str(Path(d) / 'dat_files.yml')) for d in (src.data_dir, other))
    same = a['digital'] == b['digital'] and all(
        filecmp.cmp(Path(src.data_dir) / 'digital' / f"{e['file']}.dat", other / 'digital' / f"{e['file']}.dat", False)
        for e in a['digital'])
    xz = any(e.get('values') or e.get('nbits', 1) > 1 and any(c in open(other / 'digital' / f"{e['file']}.dat").read()
             for c in 'xz') for e in b['digital'])
    at = [(d.get('sampling') or {}).get('times_s') or [] for d in (a, b)]
    per = [float(d['period_s']) * 1e12 for d in (a, b)]
    fin = [float(d['finish_s']) * 1e12 for d in (a, b)]
    sampled = len(at[0]) == len(at[1]) and all(abs(float(x) - float(y)) < 1e-15 for x, y in zip(*at))
    print(f"{bench:22s} {vcd.stat().st_size / 1e6:8.1f} MB  signals {len(a['digital']):3d} "
          f"{'identical' if same else 'DIFFERENT'}  x/z {'yes' if xz else 'no '}  period {per[0]:g}/{per[1]:g}  "
          f"finish {fin[0]:.10g}/{fin[1]:.10g}  curve sampling {'same' if sampled else 'differs'}", flush=True)
    return same and a['digital'] and abs(per[0] - per[1]) < 1e-6


def compare_raw(path):
    """Every signal of the raw file added to the window holds the values that raw_load reads (own process: SimLib's lib)."""
    code = f'''
import sys; sys.path.insert(0, {str(ROOT)!r})
import wv, view_waveforms as V, numpy as np
from pathlib import Path
from raw_load import open_raw, parse_header, read_header
from PySide6.QtWidgets import QApplication
app = QApplication([])
path = Path({str(path)!r})
src = wv.RawSource(path, parse_header(read_header(path)[0])[1])
names = src.names[:40]                          # a window with every signal of a large bench is not its use
win = V.WaveformViewer(str(path), src.groups(names[:5]), source=src); win.show(); app.processEvents()
win.add_waves(src.path, src.groups(names[5:]))
app.processEvents()
raw = open_raw(path)
got = {{w.raw_trace_name: w.pipeline for sp in win._subplots for w in sp.analog_waves}}
assert sorted(got) == sorted(names), set(names) ^ set(got)
t = raw.get_trace("time").get_wave(0)
for n in names:
    arrays = [v for v in vars(got[n]).values() if isinstance(v, np.ndarray) and v.shape == t.shape]
    assert any(np.array_equal(a, t) for a in arrays) and any(np.array_equal(a, raw.get_trace(n).get_wave(0)) for a in arrays), n
print(path.name, len(src.names), "signals in the file;", len(names), "compared, identical; graphs:",
      [l.text() for _, l, _ in win._subplot_rows])
'''
    r = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True)
    print(r.stdout.strip() or r.stderr[-1500:], flush=True)
    return r.returncode == 0


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(prefix='test_wv_') as tmp:
        test_small(tmp)
        test_messages(tmp)
        test_picker()
        test_window(tmp)
        test_samples()
        print('small files: ok')
        bad = [b for b in sys.argv[1:] if not (compare_raw(b) if b.endswith('.raw') else compare_bench(b, tmp))]
    sys.exit(f'FAILED: {bad}' if bad else 0)
