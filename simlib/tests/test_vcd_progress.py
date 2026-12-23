"""lib/vcd_progress.py: simulated time reached and time left, from a growing VCD.   vy tests/test_vcd_progress.py"""
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lib.vcd_progress import VcdProgress  # noqa: E402


def main():
    clock = [0.0]
    with tempfile.TemporaryDirectory() as d:
        kept, pipe = Path(d) / 'a.keep.vcd', Path(d) / 'a.vcd'
        os.mkfifo(pipe)                                      # a counted run: reading this would block
        p = VcdProgress([kept, pipe], finish_ps=1000, now=lambda: clock[0])
        assert p.update() is None and p.left_s() is None
        with open(kept, 'w') as f:
            f.write('$timescale 1fs $end\n#0\n0!\n')
        for t, ps in ((10, 100), (20, 200), (30, 300), (40, 350), (50, 400)):      # 10 ps/s, then 5 ps/s
            clock[0] = t
            with open(kept, 'a') as f:
                f.write(f'#{ps * 1000}\n1!\n#{ps * 10}')       # the last line is cut off: not a time yet
            assert p.update() == ps, (t, p.update())
            with open(kept, 'a') as f:
                f.write('99999\n')
                f.truncate(f.tell() - len(f'#{ps * 10}99999\n'))
        assert abs(p.left_s() - (1000 - 400) * 30 / 200) < 1e-6, p.left_s()       # speed over the last half
        clock[0] = 60
        assert abs(p.left_s() - 80) < 1e-6, 'counts down between two advances'
        old = VcdProgress([kept], 1000, started=os.stat(kept).st_mtime + 100)
        assert old.update() is None, "another run's file is ignored"
    print('test_vcd_progress: passed')


if __name__ == '__main__':
    main()
