"""Step fingerprints of the model pipeline (lib/deps.py; designer, 2026-11-19;
plan ~/.claude/plans/model-rebuild-content-fingerprints.md).

  V3  a changed include (TECH_DIG.inc, temporary copy -- std28_lib is not touched) makes the
      verilog step stale, and the reason names it;
  V4  a changed contained-cell .mod makes the parent's mod step stale, and only that step;
      _children_first puts every cell before the models that use it;
  code hash: comments and settings that no step uses do not make a model stale (2026-12-23);
  code list: each step loads exactly the verilogParse files deps.STEP_CODE lists
      (plus STEP_CODE_EXCLUDED), so a new import can't slip past the fingerprint.

    vy tests/test_step_fingerprints.py        (from verilogParse; plain asserts, no pytest needed)
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'lib'))

import lib.deps as d               # noqa: E402
import lib.module_index as mi      # noqa: E402


def test_include_change(tmp: Path):
    """V3: dg_mx_4x1's delay comes from `define MX_4X1 in TECH_DIG.inc."""
    shutil.copy(ROOT / 'ver_lib' / 'dg_mx_4x1.v', tmp / 'dg_mx_4x1.v')
    tech_p = ROOT / 'TECH_DIG.inc'
    if not tech_p.is_file():     # a DigRepo copy has no TECH_DIG.inc symlink (git archive does
        tech_p = ROOT.parent / 'std28_lib' / 'TECH_DIG.inc'   # not copy it); the real file ships
    tech = tech_p.read_text()    # in the std28_lib folder beside the verilogparse copy
    assert '`define MX_4X1 18.5' in tech
    (tmp / 'TECH_DIG.inc').write_text(tech)
    saved = d._SCRIPT_DIR
    d._SCRIPT_DIR = tmp                       # where includes() and vppreproc look
    try:
        vf = tmp / 'dg_mx_4x1.v'
        assert set(d.includes(vf)) == {'TECH_DIG.inc'}
        before = d.step_parts('verilog', 'dg_mx_4x1', vf)
        (tmp / 'TECH_DIG.inc').write_text(tech.replace('`define MX_4X1 18.5', '`define MX_4X1 18.6'))
        after = d.step_parts('verilog', 'dg_mx_4x1', vf)
        assert [k for k in after if after[k] != before.get(k)] == ['include:TECH_DIG.inc']
        rec = {'verilog': {'parts': before, 'out': {}}}
        step, reason = d.first_stale_step('dg_mx_4x1', vf, rec)
        assert step == 'verilog' and 'include:TECH_DIG.inc' in reason, reason
    finally:
        d._SCRIPT_DIR = saved


def test_cell_change(tmp: Path):
    """V4: KM_CNTR8D's mod step reads its cells' .mod files; its other steps don't."""
    vf = ROOT / 'ver_lib' / 'KM_CNTR8D.v'
    mods = tmp / 'mod'
    mods.mkdir()
    for f in Path(d.glbls.mod_modules).glob('*.mod'):
        shutil.copy(f, mods / f.name)
    saved = d.glbls.mod_modules
    d.glbls.mod_modules = str(mods) + '/'
    try:
        assert d.cells(mods / 'KM_CNTR8D.mod') == ['DG_INV4_1X1', 'DG_NAND1_2X1',
                                                   'DG_SNGL2DIFF_1X2', 'KM_CNTR4E']
        before = {s: d.step_parts(s, 'KM_CNTR8D', vf) for s in d.STEPS}
        with open(mods / 'KM_CNTR4E.mod', 'a') as fp:
            fp.write('# changed\n')
        after = {s: d.step_parts(s, 'KM_CNTR8D', vf) for s in d.STEPS}
        assert after['verilog'] == before['verilog'] and after['ast'] == before['ast']
        assert [k for k in after['mod'] if after['mod'][k] != before['mod'][k]] == ['cell:KM_CNTR4E']
    finally:
        d.glbls.mod_modules = saved


def test_pin_entries_only():
    """2026-11-20: a step watches only the pin-order entries it reads -- an unrelated cell's
    (a test bench's) changing must not touch KM_CNTR8D; a contained cell's must."""
    import copy
    vf = ROOT / 'ver_lib' / 'KM_CNTR8D.v'
    real = d._pin_table()
    saved = d._pin_table
    try:
        before = {s: d.step_parts(s, 'KM_CNTR8D', vf) for s in ('ast', 'mod')}
        other = copy.deepcopy(real)
        other['TST_COEFF_GEN'] = list(other.get('TST_COEFF_GEN', [])) + [['X', 'Input', 99, []]]
        d._pin_table = lambda: other
        assert {s: d.step_parts(s, 'KM_CNTR8D', vf) for s in ('ast', 'mod')} == before
        cell = copy.deepcopy(real)
        cell['KM_CNTR4E'] = list(reversed(cell['KM_CNTR4E']))
        d._pin_table = lambda: cell
        after = {s: d.step_parts(s, 'KM_CNTR8D', vf) for s in ('ast', 'mod')}
        for s in ('ast', 'mod'):
            assert [k for k in after[s] if after[s][k] != before[s][k]] == ['pins:KM_CNTR4E'], s
    finally:
        d._pin_table = saved


def test_children_first():
    index = mi.read_index()
    names = mi.reachable_modules(['TST_COEFF_GEN'], index)
    order = mi._children_first(names, index)
    assert sorted(order) == sorted(names)
    pos = {n: i for i, n in enumerate(order)}
    known = set(index['modules'])
    for n in order:
        vf = mi._verilog_path_for(index['modules'][n])
        for child in mi._module_refs(vf, known, n) & names:
            assert pos[child] < pos[n], (child, n)


def test_code_hash():
    """2026-12-23: a comment or a setting no step uses leaves every model up to date; code and used settings do not."""
    src = {f: (ROOT / f).read_text() for f in {f for s in d.STEPS for f in d.STEP_CODE[s]} | {'import_lib.py'}}
    base = {s: d._behaviour_hash(s) for s in d.STEPS}

    def stale(rel, old, new):
        text = src[rel].replace(old, new, 1) if old else src[rel] + new
        assert text != src[rel], (rel, old)
        return [s for s in d.STEPS if d._behaviour_hash(s, lambda r: text if r == rel else src[r]) != base[s]]
    g = 'lib/glbls.py'
    assert stale(g, '', '\n# a comment\nnew_setting = 5\n') == []
    assert stale(g, 'period = 1000', 'period = 2000') == []
    assert stale('parse_ast.py', '', '\n# a comment\n') == []
    assert stale(g, "'BPower:'", "'CPower:'") == list(d.STEPS)            # opr_map, used by lib/utils.py
    assert stale(g, 'eps = 2.2', 'eps = 3.2') == list(d.STEPS)            # used by parse_ast.py
    assert stale(g, 'default_flow_style=False, indent=4', 'default_flow_style=False, indent=2') == list(d.STEPS)
    assert stale('parse_mod.py', 'glbls.add_mod = True', 'glbls.add_mod = False') == ['mod']


_DUMP = '''import sys, os, runpy
script, *argv = sys.argv[1:]
sys.argv = [script] + argv
sys.path.insert(0, os.getcwd())
try: runpy.run_path(script, run_name='__main__')
except SystemExit: pass
root = os.getcwd() + '/'
fs = {os.path.realpath(m.__file__) for m in list(sys.modules.values()) if getattr(m, '__file__', None)}
print('MODS=' + ' '.join(sorted(f[len(root):] for f in fs if f.startswith(root))), file=sys.stderr)
'''


def test_step_code_lists(tmp: Path):
    """Run each step on KM_CNTR8D and compare the verilogParse modules it loaded with STEP_CODE. The outputs go to a
    scratch folder: in the designer's, this test wrote a KM_CNTR8D.yml with other pin names (2026-12-23)."""
    dump = tmp / 'dump.py'
    dump.write_text(_DUMP)
    work = tmp / 'work'
    for src, pattern in ((d.glbls.mod_modules, '*.mod'), (d.glbls.ast_modules, 'KM_CNTR8D.*'), (d.glbls.ast_modules, '*.yml')):
        to = work / Path(src).name
        to.mkdir(parents=True, exist_ok=True)
        for x in Path(src).glob(pattern):
            shutil.copy(x, to / x.name)
    args = {'verilog': 'ver_lib/KM_CNTR8D.v', 'ast': str(work / 'ast_modules/KM_CNTR8D.ast'),
            'mod': str(work / 'mod_modules/KM_CNTR8D.mod')}
    for step in d.STEPS:
        r = subprocess.run([sys.executable, str(dump), d._STEP_SCRIPT[step], args[step]],
                           cwd=ROOT, capture_output=True, text=True, env={**os.environ, 'VERILOGPARSE_WORK': str(work)})
        line = [ln for ln in r.stderr.splitlines() if ln.startswith('MODS=')]
        assert line, r.stderr[-2000:]
        loaded = {m for m in line[0][5:].split()
                  if not m.startswith(('shibokensupport/', 'signature_bootstrap'))}   # PySide's own
        loaded.add(d._STEP_SCRIPT[step])      # run as __main__, so not in sys.modules
        listed = set(d.STEP_CODE[step]) | set(d.STEP_CODE_EXCLUDED.get(step, []))
        listed.add('import_lib.py')           # hashed by _code_hash on its own (_IMPORT_LIB)
        assert loaded == listed, (step, sorted(loaded - listed), sorted(listed - loaded))


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        for sub in ('a', 'b', 'c'):
            (t / sub).mkdir()
        test_include_change(t / 'a')
        test_cell_change(t / 'b')
        test_pin_entries_only()
        test_children_first()
        test_code_hash()
        test_step_code_lists(t / 'c')
    print('6 tests passed')
