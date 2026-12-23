"""The Verilog libraries parse whole, the way parse_verilog.py parses them (designer, 2026-11-18).

cstm_diglib28_vl.v is parsed as one file when a test bench needs one of its models (AB_AC_BC, ...),
so one module pyverilog can't read blocks all of them (KM_SLTCH's `or ~SN`, DG_BSMX8's
`output wire`, 2026-11-18). diglib28_vl.v is split into ver_lib/ first, but it is checked whole too.
Each file goes through the same steps as parse_verilog.parse_vlg: vppreproc (run in verilogParse/),
rmIncludes (its text fixes and the TECH_DIG.inc include), iverilog -E with verilogParse/ as include
folder, then pyverilog. Everything is written to a temporary folder.

Also: every `include in the libraries names TECH_DIG.inc (the one link to the technology file).

    cd /home/martin/.xschem/verilogParse
    vy -m unittest tests/test_library_parse.py
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent          # verilogParse/
sys.path.insert(0, str(HERE))
sys.argv = sys.argv[:1]

import parse_verilog as pv                               # noqa: E402
from pyverilog.vparser.parser import parse as vrlg_parse  # noqa: E402

def _std28_lib_dir() -> Path:
    """Folder with the std28_lib Verilog models + TECH_DIG.inc: the submodule checkout inside
    the working repo, or — in a DigRepo copy, where git archive does not copy the submodule —
    the std28_lib folder beside verilogparse/ (designer, 2026-12-09)."""
    p = HERE / 'lib/std28_lib'
    return p if (p / 'diglib28_vl.v').is_file() else HERE.parent / 'std28_lib'


STD28 = _std28_lib_dir()
LIBS = [STD28 / 'diglib28_vl.v', STD28 / 'cstm_diglib28_vl.v']


def parse_like_parse_verilog(src: Path, tmp: Path) -> int:
    """Return the number of modules pyverilog reads from src; raise on any failure."""
    vpp = tmp / (src.stem + '_vpp.v')
    r = subprocess.run(['vppreproc', '-I' + str(src.parent), str(src), '-o', str(vpp)],
                       cwd=HERE, capture_output=True, text=True)
    if r.returncode != 0:
        raise AssertionError(f'vppreproc failed on {src}:\n{r.stderr}')
    fixed = pv.rmIncludes([str(vpp)])[0]
    out = tmp / (src.stem + '_pp.v')
    r = subprocess.run(['iverilog', '-E', '-I', str(HERE), '-I', str(src.parent),
                        '-o', str(out), fixed], capture_output=True, text=True)
    if r.returncode != 0:
        raise AssertionError(f'iverilog -E failed on {src}:\n{r.stderr}')
    try:
        ast, _ = vrlg_parse([str(out)], preprocess_include=[str(HERE)])
    except Exception as e:                              # pyverilog ParseError
        m = re.search(r'line:(\d+)', str(e))
        ctx = ''
        if m:
            lines = out.read_text().splitlines()
            n = int(m.group(1))
            ctx = '\n'.join(f'{i + 1}: {lines[i]}' for i in range(max(0, n - 6), min(n, len(lines))))
        raise AssertionError(f'pyverilog cannot parse {src} (after parse_verilog preprocessing): '
                             f'{e}\n{ctx}') from None
    return len(ast.description.definitions)


class LibraryParse(unittest.TestCase):

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='libparse_'))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_libraries_parse_whole(self):
        for src in LIBS:
            with self.subTest(lib=src.name):
                n = parse_like_parse_verilog(src, self.tmp)
                n_src = len(re.findall(r'^\s*module\s', src.read_text(), re.M))
                self.assertEqual(n, n_src, f'{src.name}: {n} modules parsed, {n_src} in the file')

    def test_includes_name_tech_dig(self):
        for src in LIBS:
            for k, ln in enumerate(src.read_text().splitlines(), 1):
                m = re.match(r'\s*`include\s+"([^"]+)"', ln)
                if m:
                    self.assertEqual(m.group(1), 'TECH_DIG.inc', f'{src.name}:{k}: {ln.strip()}')

    def test_tech_dig_link_resolves(self):
        p = HERE / 'TECH_DIG.inc'
        if not p.is_file():      # a DigRepo copy has no TECH_DIG.inc symlink (git archive does
            p = STD28 / 'TECH_DIG.inc'    # not copy it); the real file sits beside the libs
        self.assertTrue(p.is_file(),
                        'TECH_DIG.inc is missing (checked verilogParse/ and the std28_lib folder)')


if __name__ == '__main__':
    unittest.main()
