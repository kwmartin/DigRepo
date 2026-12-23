"""2-d buses in the waveform viewer (designer, 2026-11-19; plan ~/.claude/plans/wave-view-2d-groups.md).

A small design with a packed 2-d bus `wire [3:0][7:0] C` is simulated by iverilog. The test then
follows the real path:
  parse_verilog._flatten_packed_2d records the shape -> packed_2d.yml;
  vcd_to_dat_files.convert writes `dims` into dat_files.yml;
  load_waveforms -> wave_data_model.group_from_flat gives C[3] ... C[0].
At every change, each element's value must equal its slice of the flat vector, X included.

    vy tests/test_packed_2d_display.py        (from verilogParse; plain asserts, no pytest needed)
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'lib'))
_digrepo_lib = Path(__file__).resolve().parents[2] / 'simlib' / 'lib'      # a DigRepo copy uses its own SimLib
sys.path.insert(0, str(_digrepo_lib) if _digrepo_lib.is_dir() else '/home/martin/IC_Design/Testbenches/NgSpice/SimLib/lib')

DUT = '''`timescale 1ps/1fs
module TOP (output wire [3:0][7:0] C);
  reg [31:0] r;
  assign C = r;
  initial begin
    r = 32'h00000000;
    #1000 r = 32'hA5A5_1234;
    #1000 r = 32'h0102_0304;
    #1000 r = 32'hFF00_xx0F;
    #1000 $finish;
  end
endmodule
module TB_TOP;
  wire [3:0][7:0] C;
  TOP TOP (.C(C));
  initial begin $dumpfile("t.vcd"); $dumpvars(0, TB_TOP); end
endmodule
'''


def simulate(d: Path) -> Path:
    """Simulate DUT with iverilog in d; the VCD's path."""
    (d / 'dut.v').write_text(DUT)
    subprocess.run(['iverilog', '-g2012', '-o', 'sim', 'dut.v'], cwd=d, check=True)
    subprocess.run(['vvp', 'sim'], cwd=d, check=True, capture_output=True)
    return d / 't.vcd'


def test_flatten_records_shape(tmp_path):
    import parse_verilog as pv
    pv._packed_2d.clear()
    pv._flatten_packed_2d(DUT)
    assert pv._packed_2d['TOP'] == {'C': [[3, 0], [7, 0]]}
    assert pv._packed_2d['TB_TOP'] == {'C': [[3, 0], [7, 0]]}
    out = tmp_path / 'packed_2d.yml'
    pv.save_packed_2d(str(out))
    pv._packed_2d.clear()
    pv._packed_2d['TOP'] = {}                       # TOP lost its 2-d bus: entry removed
    pv.save_packed_2d(str(out))
    assert 'TOP' not in yaml.safe_load(out.read_text())


def test_convert_and_split(vcd, tmp_path):
    import vcd_to_dat_files as v
    from load_waveforms import load_dat_files
    from wave_data_model import group_from_flat, values_to_segments

    mods = tmp_path / 'mod'
    mods.mkdir()
    (mods / 'TOP.mod').write_text('behav_blcks: []\n')
    packed = tmp_path / 'packed_2d.yml'
    packed.write_text(yaml.safe_dump({'TOP': {'C': [[3, 0], [7, 0]]}}))
    v._MOD_DIR, v._PACKED_2D_FILE = mods, packed

    specs = tmp_path / 'specs.yml'
    specs.write_text(yaml.safe_dump({'Constants': [['PER', 1000]], 'FinishTime': '4*PER'}))
    out = tmp_path / 'dat'
    yml, _ = v.convert(str(vcd), str(specs), str(out),
                       selected_signals=['TB_TOP.TOP.C'])
    entry = yaml.safe_load(Path(yml).read_text())['digital'][0]
    assert entry['dims'] == [[3, 0], [7, 0]] and entry['nbits'] == 32

    _, _, rows, _ = load_dat_files(str(yml), str(out))
    row = rows[0]
    assert row['dims'] == [[3, 0], [7, 0]]
    segs = values_to_segments([(t, val) for t, val in row['values_s']], 5e-9)
    g = group_from_flat(row['label'], segs, row['dims'], 32)
    assert g.label_text == 'TB_TOP.TOP.C[3:0][7:0]'
    assert [e.label_text for e in g.elements] == [f'TB_TOP.TOP.C[{k}]' for k in (3, 2, 1, 0)]
    assert all(e.nbits == 8 and e.fmt == 'hex' for e in g.elements)

    def at(e, t):
        return next(s.value for s in e.segments if s.start <= t < s.end)

    expect = {                                     # time (s): C[3], C[2], C[1], C[0]
        0.5e-9: [0x00, 0x00, 0x00, 0x00],
        1.5e-9: [0xA5, 0xA5, 0x12, 0x34],
        2.5e-9: [0x01, 0x02, 0x03, 0x04],
        3.5e-9: [0xFF, 0x00, 'xxxxxxxx', 0x0F],
    }
    for t, vals in expect.items():
        assert [at(e, t) for e in g.elements] == vals, t


def test_selected_elements(vcd, tmp_path):
    """Only C[2] and C[0] ticked in run_sim_ui's Nodes table (2026-11-19): the selection file
    names TB_TOP.TOP.C[2], TB_TOP.TOP.C[0]; dat_files.yml gets one C entry with shown [2, 0];
    the viewer's C group opens with only those two, each its own slice of C."""
    import os
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    import vcd_to_dat_files as v
    from load_waveforms import load_dat_files
    from PySide6.QtWidgets import QApplication
    from wave_data_model import GroupWaveRow

    mods = tmp_path / 'mod'
    mods.mkdir()
    (mods / 'TOP.mod').write_text('behav_blcks: []\n')
    packed = tmp_path / 'packed_2d.yml'
    packed.write_text(yaml.safe_dump({'TOP': {'C': [[3, 0], [7, 0]]}}))
    v._MOD_DIR, v._PACKED_2D_FILE = mods, packed
    specs = tmp_path / 'specs.yml'
    specs.write_text(yaml.safe_dump({'Constants': [['PER', 1000]], 'FinishTime': '4*PER'}))
    out = tmp_path / 'dat'
    yml, _ = v.convert(str(vcd), str(specs), str(out),
                       selected_signals=['TB_TOP.TOP.C[2]', 'TB_TOP.TOP.C[0]'])
    entries = yaml.safe_load(Path(yml).read_text())['digital']
    assert len(entries) == 1 and entries[0]['label'] == 'TB_TOP.TOP.C'
    assert entries[0]['shown'] == [2, 0] and entries[0]['dims'] == [[3, 0], [7, 0]]

    period_s, finish_s, rows, _ = load_dat_files(str(yml), str(out))
    assert rows[0]['shown'] == [2, 0]
    _app = QApplication.instance() or QApplication([])
    import wave_view
    canvas = wave_view.WaveformCanvas()
    canvas.load_from_dat_rows(rows, period_s, finish_s)
    groups = [w for w in canvas.waves if isinstance(w, GroupWaveRow)]
    assert len(groups) == 1 and groups[0].expanded
    shown = groups[0].shown_elements()
    assert [e.label_text for e in shown] == ['TB_TOP.TOP.C[2]', 'TB_TOP.TOP.C[0]']
    i = canvas.waves.index(groups[0])
    assert canvas.waves[i + 1:i + 3] == shown          # right under the group row

    def at(e, t):                                     # t in periods (PER = 1 ns)
        return next(s.value for s in e.segments if s.start <= t < s.end)

    expect = {0.5: [0x00, 0x00], 1.5: [0xA5, 0x34], 2.5: [0x02, 0x04], 3.5: [0x00, 0x0F]}
    for t, vals in expect.items():                    # C[2] = bits 23:16, C[0] = bits 7:0
        assert [at(e, t) for e in shown] == vals, t


if __name__ == '__main__':
    if not shutil.which('iverilog'):
        sys.exit('iverilog not installed')
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for sub in ('a', 'b', 'sim'):
            (tmp / sub).mkdir()
        test_flatten_records_shape(tmp / 'a')
        vcd = simulate(tmp / 'sim')
        test_convert_and_split(vcd, tmp / 'b')
        (tmp / 'c').mkdir()
        test_selected_elements(vcd, tmp / 'c')
    print('3 tests passed')
