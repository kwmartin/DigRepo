"""Which schematic cells ver_lib_refresh netlists again (designer, 2026-12-23): only those the test bench contains, and
only when their contents changed. xschem is replaced by a copy of the schematic's text; everything is in a scratch folder.

    vy tests/test_ver_lib_refresh.py        (from verilogParse)
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / 'lib')]

import lib.ver_lib_refresh as r    # noqa: E402

CELLS = {'TOP': ['MID'], 'MID': ['LEAF'], 'LEAF': [], 'OTHER': ['LEAF'], 'NEW': []}


def verilog(name, cells):
    return f'module {name}\n(\n  input wire A\n);\n' + ''.join(f'{c}\nx{c} (\n .A( A )\n);\n' for c in cells) + 'endmodule\n'


class Refresh(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        d = Path(t.name)
        self.lib, self.sch = d / 'ver_lib', d / 'sch'
        self.lib.mkdir(), self.sch.mkdir()
        saved = {k: getattr(r, k) for k in ('netlist_schematic', '_split_into_ver_lib', '_SOURCES_FILE',
                                            'aggregate_modules', '_walk_syms', '_netlisted_syms')}
        self.addCleanup(lambda: [setattr(r, k, v) for k, v in saved.items()])
        self.done = []
        r._SOURCES_FILE = d / 'sources.json'
        r.aggregate_modules, r._walk_syms, r._netlisted_syms = set, (lambda: None), {}
        r.netlist_schematic = lambda sch, out_dir=None: sch
        r._split_into_ver_lib = self.split
        for n, c in CELLS.items():
            (self.sch / f'{n}.sch').write_text(verilog(n, c))
            if n != 'NEW':
                self.split(self.sch / f'{n}.sch', self.lib)
        self.dates(200)
        self.done.clear()

    def split(self, sch, lib):
        self.done.append(sch.stem)
        f = lib / f'{sch.stem}.v'
        f.write_text(f'// sch_path: {sch}\n' + sch.read_text())
        return [str(f)]

    def dates(self, v):
        """The schematics are of time 100, the ver_lib files of time v."""
        for f in self.sch.iterdir():
            os.utime(f, (100, 100))
        for f in self.lib.iterdir():
            os.utime(f, (v, v))

    def refresh(self, **k):
        self.done.clear()
        r.refresh(ver_lib=self.lib, **k)
        return sorted(self.done)

    def test_only_the_cells_of_the_bench(self):
        self.dates(50)
        self.assertEqual(self.refresh(roots=['TOP']), ['LEAF', 'MID', 'TOP'])
        self.assertEqual(self.refresh(roots=['TOP']), [])
        self.assertEqual(self.refresh(roots=['OTHER']), ['OTHER'])

    def test_all_without_roots(self):
        self.dates(50)
        self.assertEqual(self.refresh(), ['LEAF', 'MID', 'OTHER', 'TOP'])

    def test_new_date_same_contents(self):
        self.assertEqual(self.refresh(roots=['TOP']), [])       # current: the contents are recorded
        self.dates(50)                                          # as after a git merge
        self.assertEqual(self.refresh(roots=['TOP']), [])
        self.assertEqual(self.refresh(), ['OTHER'])             # never recorded: judged by its date

    def test_changed_contents(self):
        self.refresh(roots=['TOP'])
        (self.sch / 'LEAF.sch').write_text(verilog('LEAF', []) + '// edited\n')
        self.assertEqual(self.refresh(roots=['TOP']), ['LEAF'])

    def test_changed_ver_lib_file(self):
        self.refresh(roots=['TOP'])
        (self.lib / 'MID.v').write_text((self.lib / 'MID.v').read_text() + '// not from the schematic\n')
        self.dates(50)
        self.assertEqual(self.refresh(roots=['TOP']), ['MID'])

    def test_cell_added_by_a_new_netlist(self):
        """A new netlist of MID contains OTHER, whose schematic changed too: found in a second pass."""
        (self.sch / 'MID.sch').write_text(verilog('MID', ['OTHER']))
        (self.sch / 'OTHER.sch').write_text(verilog('OTHER', []))
        self.assertEqual(self.refresh(roots=['TOP']), ['MID', 'OTHER'])


if __name__ == '__main__':
    unittest.main()
