"""run_watch.py finds repeated reads and slow steps, and the capacitance programs have none.   vy tests/test_run_watch.py"""
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
BENCH = 'TST_CORDIC4'       # 3,900 instances of one cell: a file read once per instance is well over the limit

# Build the bench's capacitance table into a temporary folder.
BUILD = '''
import sys, shutil
from pathlib import Path
import init_static_capacitance as I
out, bench = Path(sys.argv[1]), sys.argv[2]
src = I._power_config_dir(bench) / 'input_capacitances.yml'
if src.exists():
    shutil.copy(src, out)
I._power_config_dir = lambda top: out
sys.argv = ['x', '--top', bench]
I.main()
'''
STA = ('import sys, sta_margin; sta_margin.coverage(sys.argv[1], '
       'sta_margin._read(sta_margin.SETTINGS) or {})')
SOLVE = 'import sys; from lib.folders import local; import solve_spice_calibration as s; s._discover_candidates(sys.argv[1], str(local("/home/Dropbox/programming/Swift/TwosCmplt/Resources/CircuitLib")) + "/")'


def log_of(log: Path, *cmd: str) -> str:
    env = dict(os.environ, RUN_WATCH_LOG=str(log), PYTHONPATH=f'{ROOT}:{ROOT / "lib"}')
    # a program that is not watched reports nothing: that must fail here, not pass
    cmd = (cmd[0], cmd[1] + '\nassert len(sys._simlib_run_watch.reads) > 0, "not watched"\n', *cmd[2:])
    r = subprocess.run([sys.executable, *cmd], env=env, cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-1500:]
    return log.read_text() if log.exists() else ''


def test_reads(d: Path) -> None:
    (d / 'a.yml').write_text('a: 1\n')
    code = ('import sys, os, run_watch; run_watch.install(); from lib.glbls import rd_yml\nfor i in range(int(sys.argv[2])):\n'
            '    rd_yml(sys.argv[1])\n    if len(sys.argv) > 3: os.utime(sys.argv[1], (i, i))\n')
    a = str(d / 'a.yml')
    assert log_of(d / 'l1', '-c', code, a, '20') == '', '20 reads are allowed'
    t = log_of(d / 'l2', '-c', code, a, '50')
    assert '49 unnecessary reads' in t and 'a.yml' in t and 'rd_yml' in t, t
    assert log_of(d / 'l3', '-c', code, a, '50', 'changed') == '', 'a file that changed is read rightly'


def test_slow_step(d: Path) -> None:
    import run_watch as R
    w = R.install()
    w.log, w.cfg = d / 'slow', dict(w.cfg, slow_s=1.0, sample_s=0.05, simulation_steps=['run_iverilog'])

    def spin():
        end = time.time() + 1.6
        while time.time() < end:
            sum(range(1000))
    R.step_begin('converting_vcd')
    spin()
    R.step_end()
    t = w.log.read_text()
    assert 'SLOW STEP "converting_vcd"' in t and 'test_run_watch.py:spin' in t, t
    R.step_begin('run_iverilog')
    spin()
    R.step_end()
    assert w.log.read_text() == t, 'a simulation is not reported'
    w.in_window, w.cfg = False, dict(w.cfg, slow_s=60)


def test_programs(d: Path) -> None:
    from lib.folders import in_digrepo, local
    models = local('/home/Dropbox/programming/Swift/TwosCmplt/Resources/CircuitLib') / f'{BENCH}.yml'
    if in_digrepo and not models.exists():
        print(f'SKIPPED test_programs: this DigRepo copy has not built {BENCH} yet (run it once in run_sim_ui.py)')
        return 'skipped'
    (d / 'new').mkdir()
    t = log_of(d / 'p1', '-c', BUILD, str(d / 'new'), BENCH)
    assert (d / 'new' / 'capacitances.yml').exists()
    assert t == '', t
    for name, code in (('sta_margin', STA), ('solve_spice_calibration', SOLVE)):
        t = log_of(d / name, '-c', code, BENCH)
        assert t == '', f'{name}: {t}'


def main() -> None:
    for f in (test_reads, test_slow_step, test_programs):
        with tempfile.TemporaryDirectory() as d:
            skipped = f(Path(d))
        if not skipped:
            print('PASS', f.__name__)


if __name__ == '__main__':
    main()
