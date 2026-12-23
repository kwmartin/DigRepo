"""vcd_to_dat_files.ensure (only the displayed signals, through the Rust vcd_filter) must show exactly what convert_all
(every signal) shows.   vy -m pytest tests/test_vcd_ensure.py   or   vy tests/test_vcd_ensure.py"""
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / 'lib')]
import vcd_to_dat_files as v  # noqa: E402

# TB.T.DEAD: a bus never driven, its bits recorded one scope deeper; TB.T.OWN: its bits beside it; SIG: an analog bus;
# TB.T.A and TB.T.U.P share an id; E / E_ clash as file names; X1 ends unknown; Q1 looks like a bit of Q but Q is driven
VCD = '''$date
  today
$end
$timescale
  1ps
$end
$scope module TB $end
$var wire 1 ! CLK $end
$var wire 4 " SIG [3:0] $end
$scope module T $end
$var wire 1 # A $end
$var wire 1 $ E $end
$var wire 1 % E_ $end
$var wire 1 & X1 $end
$var wire 2 ' DEAD [1:0] $end
$var wire 2 ( OWN [1:0] $end
$var wire 1 ) OWN0 $end
$var wire 1 * OWN1 $end
$var wire 2 + Q [1:0] $end
$var wire 1 , Q1 $end
$scope module U $end
$var wire 1 # P $end
$var wire 2 - DEAD [1:0] $end
$var wire 1 . DEAD0 $end
$var wire 1 / DEAD1 $end
$upscope $end
$upscope $end
$scope module EMPTY $end
$var wire 1 0 NOISE $end
$upscope $end
$upscope $end
$enddefinitions $end
#0
$dumpvars
0!
b0 "
0#
0$
1%
x&
bx '
bz (
0)
0*
b1 +
0,
bx -
0.
0/
00
$end
#500
1!
b1010 "
1#
1&
1)
#700
10
#900
00
1.
#1000
0!
b1x "
1$
x&
1*
b10 +
#1500
1!
1/
0#
#1900
10
'''
SPECS = '''Constants: {PER: 1000}
FinishTime: 2*PER
AnalogBuses: [SIG]
'''
NAMES = ['TB.SIG', 'TB.T.A', 'TB.T.U.P', 'TB.T.E', 'TB.T.E_', 'TB.T.X1', 'TB.T.DEAD', 'TB.T.OWN', 'TB.T.Q', 'TB.T.Q1',
         'TB.T.U.DEAD', 'TB.CLK', 'TB.T.Q[1]', 'TB.NOT_THERE']


def shown(out: Path, sel):
    """What the viewer gets for a selection: every entry with its file's content (the file names may differ)."""
    yml, stuck = v.select(str(out), sel)
    d = v.rd_yml(str(yml))
    dig = [({k: x for k, x in e.items() if k != 'file'}, (out / 'digital' / f"{e['file']}.dat").read_text())
           for e in d['digital']]
    ana = [({k: x for k, x in e.items() if k != 'file'}, next(out.glob(f"analog/{e['file']}*")).read_text())
           for a in d['analog'] for e in a['signals']]
    rest = {k: x for k, x in d.items() if k not in ('digital', 'analog')}
    return dig, ana, rest, stuck, list(v.MISSING_SELECTED)


def test_ensure_equals_convert_all():
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        vcd, specs, full = d / 't.vcd', d / 'specs.yml', d / 'full'
        vcd.write_text(VCD)
        specs.write_text(SPECS)
        v.convert_all(str(vcd), str(specs), str(full))
        assert len(shown(full, NAMES)[0]) == 12 and shown(full, NAMES)[1] and shown(full, NAMES)[3]
        if not v.filter_built():              # a DigRepo clone: ensure() converts every signal; that must be right too
            for sel in (NAMES, None, NAMES[:3]):
                v.ensure(str(vcd), str(specs), str(d / 'part'), sel)
                assert v.covers(str(vcd), str(specs), str(d / 'part'), sel)
                assert shown(d / 'part', sel) == shown(full, sel), sel
            print(f'SKIPPED the comparison with vcd_filter, which is not here ({v.VCD_FILTER_BIN})')
            return
        # all at once, nothing selected, and one signal after another in one folder
        for i, sels in enumerate([[NAMES], [None], [[n] for n in NAMES] + [NAMES, None], [None, NAMES]]):
            out = d / f'part{i}'
            for sel in sels:
                v.ensure(str(vcd), str(specs), str(out), sel)
                assert v.covers(str(vcd), str(specs), str(out), sel)
                assert shown(out, sel) == shown(full, sel), sel
        # covered: the VCD is not read again; a new VCD: the catalog starts afresh
        mt = (out / v.CATALOG_FILE).stat().st_mtime_ns
        v.ensure(str(vcd), str(specs), str(out), NAMES[:3])
        assert (out / v.CATALOG_FILE).stat().st_mtime_ns == mt
        vcd.write_text(VCD.replace('b10 +', 'b11 +'))
        assert not v.covers(str(vcd), str(specs), str(out), NAMES)
        v.convert_all(str(vcd), str(specs), str(full))
        v.ensure(str(vcd), str(specs), str(out), NAMES)
        assert shown(out, NAMES) == shown(full, NAMES)
        # not built: every signal is converted, as before
        built, v.VCD_FILTER_BIN = v.VCD_FILTER_BIN, str(d / 'none')
        try:
            v.ensure(str(vcd), str(specs), str(d / 'fallback'), NAMES)
        finally:
            v.VCD_FILTER_BIN = built
        assert shown(d / 'fallback', NAMES) == shown(full, NAMES)
        assert not list(d.glob('*/filter_*'))


if __name__ == '__main__':
    test_ensure_equals_convert_all()
    print('test_vcd_ensure: passed')
