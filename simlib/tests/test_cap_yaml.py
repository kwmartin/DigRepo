"""lib/cap_yaml.py writes exactly what the general YAML writer (lib/glbls.py wrt_yml) writes.   vy tests/test_cap_yaml.py"""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ruyaml.comments import CommentedMap  # noqa: E402

from lib.cap_yaml import read_tables, write_capacitances, write_wiring  # noqa: E402
from lib.glbls import wrt_yml  # noqa: E402
from lib.power_utils import _cap_tables_from_yaml  # noqa: E402


def entry(name, *caps, **more):
    return {'node_index': 0, 'node_name': name, 'sink_capac': caps[0], 'wiring_capac': caps[1], 'total_capac': caps[2],
            **more}


def main():
    names = ['CLK', 'Y', 'N', 'on', 'NO', 'null', '1', '1e3', '0x1F', 'A[3]', '\\esc ', 'a: b', '#x', '~', 'net-1', '=',
             'L0_IN', '', "it's", '*', '{b}', '1_000', '12:30', '.5', '-']
    caps = {(0, 0): {i: entry(n, 0.0, 3.667947512755228, 1e-05, nbits=2, bit_capac=[0.0, 6.732, 1e-07, 1e22, 0, 12])
                     for i, n in enumerate(names)},
            (0, 0, 1): {3: entry('Q', 1e16, 123456789.125, 5.0, driver_capac=2.5)},
            (0, 0, 10, 2): {0: entry('P', 2, 3, 0.1)}, (0, 0, 2): {0: entry('S', 0.1, 0.2, 0.3)}}
    paths = {(0, 0): 'TB_T.T', (0, 0, 1): 'TB_T.T.X1', (0, 0, 10, 2): 'TB_T.T.X10.Y2'}      # (0, 0, 2) has none
    with tempfile.TemporaryDirectory() as d:
        a, b = Path(d) / 'a.yml', Path(d) / 'b.yml'
        sec = CommentedMap()
        for ci, c in sorted(caps.items()):
            sec[repr(ci)] = CommentedMap({str(i): e for i, e in c.items()})
            if ci in paths:
                sec.yaml_add_eol_comment(paths[ci], repr(ci))
        wrt_yml(str(a), CommentedMap(capacitances=sec))
        write_capacitances(b, caps, paths)
        for x, y in zip(a.read_text().splitlines(), b.read_text().splitlines()):
            assert x == y, (x, y)
        assert a.read_bytes() == b.read_bytes()
        t = _cap_tables_from_yaml(str(b))
        assert read_tables(b) == t, 'the fast reader gives what the YAML reader gives'
        assert t[1][((0, 0), 3)] == 'on'
        b.write_text(b.read_text() + '    other: 1\n')
        assert read_tables(b) is None, 'an unknown line: read as YAML instead'
        nodes = {(0, 0): {0: 'A', 1: 'B'}, (0, 0, 1): {}, (0, 0, 2): {5: 'C'}}
        wrt_yml(str(a), {'wiring_capacitances': {repr(ci): {str(i): 5.0 for i in n} for ci, n in nodes.items()}})
        write_wiring(b, nodes, 5.0)
        assert a.read_bytes() == b.read_bytes(), b.read_text()
    print('test_cap_yaml: passed')


if __name__ == '__main__':
    main()
