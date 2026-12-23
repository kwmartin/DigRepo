"""lib/mem_cap.py: the memory limit, its waiver, and mistakes in memory_cap.yaml.   vy tests/test_mem_cap.py"""
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lib import mem_cap as M  # noqa: E402

GREEDY = [sys.executable, '-c', 'x = [bytearray(10**7) for k in range(60)]; print("ok")']      # 0.6 GB


def cfg(text):
    M.CFG_PATH.write_text(text)


def run(cmd, bench):
    c = M.wrap(cmd, bench, 'The test')
    r = subprocess.run(c.cmd, capture_output=True, text=True)
    return r, c.tripped(r.returncode)


def main():
    assert M.settings() == (20.0, []), 'the committed memory_cap.yaml: 20 GB, nothing waived'
    with tempfile.TemporaryDirectory() as d:
        M.CFG_PATH = Path(d) / 'cap.yaml'
        cfg('cap_gb: 0.1\nwaived:\n  - TST_B\n')
        if M.kernel_cap_ok():
            r, hit = run(GREEDY, 'TST_A')
            assert hit and r.returncode == -9 and not r.stdout
            r, hit = run(['sh', '-c', f"{sys.executable} -c 'x = [bytearray(10**7) for k in range(60)]'; echo on"], 'TST_A')
            assert hit and not r.stdout, 'a child over the limit stops the whole group'
        r, hit = run(GREEDY, 'TST_B')
        assert not hit and r.stdout == 'ok\n', 'waived: no limit'
        r, hit = run(['sh', '-c', 'echo out; exit 3'], 'TST_A')
        assert (r.returncode, r.stdout, hit) == (3, 'out\n', False), 'an ordinary failure is not the limit'
        text = M.message('TST_A', 'The test')
        assert '- TST_A' in text and str(M.CFG_PATH) in text and '$' not in text
        for bad in ('cap_gb: lots\n', 'cap_gb: -1\n', 'waived: TST_A\n', 'cap_gb: [\n'):
            cfg(bad)
            assert M.settings() == (20.0, []), bad
        assert M.wrap(['no-such-program'], 'TST_A', 'x').cmd == ['no-such-program']
    print('test_mem_cap: passed')


if __name__ == '__main__':
    main()
