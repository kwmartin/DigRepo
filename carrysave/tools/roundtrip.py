"""Round trip of one cell: its schematic -> Verilog (xschem) -> Struct YAML (tools/v2struct.py --draw) -> a new schematic
(SimLib tools/dsp_schematic.py), then the check that the new schematic's Verilog netlist equals the original's, the design rule
check, the symbol pin order and two renders. Nothing in std28_lib is written: everything goes to the run folder
docs/sch_review/<CELL>/roundtrip_<stamp>/. Exit status 0 IDENTICAL, 1 DIFFERENT, 2 stopped at a step.
Run from the CarrySave root: vy tools/roundtrip.py CELL | LIB/sch/CELL.sch. Plan ~/.claude/plans/roundtrip-struct-to-schematic.md."""
import argparse, difflib, re, shutil, subprocess, sys, time
from pathlib import Path
from string import Template

sys.path.insert(0, str(Path.cwd() / 'lib'))
sys.path.insert(0, str(Path.cwd() / 'tools'))
from arch_netlist import parse_sym   # noqa: E402
import v2struct                       # noqa: E402
from copy_folders import load_cfg, xschem_rc   # noqa: E402

CFG = load_cfg(Path(__file__).with_suffix('.yaml'))
setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
T = CFG['texts']
STD = Path(CFG['std28'])


def locate(arg):
    """The .sch of CELL: a path as given (relative to std28_lib if not found from here), or <library>/sch/CELL.sch."""
    p = Path(arg)
    if p.suffix != '.sch': p = STD / CFG['library'] / 'sch' / f'{arg}.sch'
    elif not p.exists() and (STD / p).exists(): p = STD / p
    return p.resolve()


def netlist(sch, out):
    """xschem's Verilog netlist of sch into the folder out; returns the .v file."""
    out = out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    subprocess.run(['xschem', *xschem_rc(), '-q', '-x', '-n', '-w', '-o', str(out), str(Path(sch).resolve())], cwd=STD, capture_output=True, timeout=120)
    return out / f'{sch.stem}.v'


def instance_lines(v):
    """The netlist's statements without comments and wire declarations, spaces normalized, sorted."""
    lines = [re.sub(r'\s+', ' ', l).strip() for l in v.read_text().splitlines()]
    return sorted(l for l in lines if l and not l.startswith('//') and not l.startswith('wire '))


def pin_names(sym):
    """The symbol's pin names in its own order."""
    return [p['name'] for p in parse_sym(sym)]


def render(sch, png):
    """A picture of sch on the landscape canvas, drawn by xschem on a virtual display (xvfb-run)."""
    w, h = CFG['render']
    png = Path(png).resolve()
    cmd = f'xschem zoom_full; xschem print png {png} {w} {h}; exit'
    subprocess.run(['xvfb-run', '-a', 'xschem', *xschem_rc(), '-q', '-r', '--command', cmd, str(Path(sch).resolve())], cwd=STD, capture_output=True, timeout=120)
    return png.exists()


def run(arg):
    """The whole round trip of one cell; returns (verdict, report lines, run folder)."""
    sch = locate(arg)
    cell = sch.stem
    sym = sch.parent.parent / 'sym' / f'{cell}.sym'
    rf = Path(CFG['review']) / cell / time.strftime('roundtrip_%Y%m%d-%H%M%S')
    rf.mkdir(parents=True)
    rep = [setTmplt(T['head'], dict(cell=cell, sch=sch, run=rf))]
    say = lambda n, key, result: rep.append(setTmplt(T['step'], dict(n=n, what=T['steps'][key], result=result)))
    stop = lambda n, key, why: (say(n, key, setTmplt(T['failed'], dict(why=why))), rep.append(setTmplt(T['stopped'], dict(n=n))))
    (rf / 'orig').mkdir()
    shutil.copy2(sch, rf / 'orig')
    if sym.exists(): shutil.copy2(sym, rf / 'orig')
    say(1, 'copy', T['ok'])
    v_orig = netlist(sch, rf / 'orig_net')
    if not v_orig.exists(): stop(2, 'net_orig', 'no netlist'); return 'STOPPED', rep, rf
    say(2, 'net_orig', T['ok'])
    try:
        text, notes, ni, nc = v2struct.convert(v_orig, cell, draw=True)
    except (ValueError, SystemExit) as e:
        stop(3, 'convert', str(e)); return 'STOPPED', rep, rf
    yml = rf / f'{cell}.yml'
    yml.write_text(text)
    say(3, 'convert', f'{ni} instances, {nc} cells')
    new = rf / 'new'
    d = subprocess.run([CFG['python'], 'tools/dsp_schematic.py', str(yml.resolve()), '--out', str(new.resolve())],
                       cwd=CFG['simlib'], capture_output=True, text=True, timeout=300)
    (rf / 'draw.log').write_text(d.stdout + d.stderr)
    new_sch = new / 'sch' / f'{cell}.sch'
    if not new_sch.exists(): stop(4, 'draw', (d.stderr.strip().splitlines() or ['no schematic'])[-1]); return 'STOPPED', rep, rf
    score = next((l.strip() for l in d.stdout.splitlines() if 'score' in l), '')
    say(4, 'draw', score[:100] or T['ok'])
    v_new = netlist(new_sch, rf / 'new_net')
    if not v_new.exists(): stop(5, 'net_new', 'no netlist'); return 'STOPPED', rep, rf
    say(5, 'net_new', T['ok'])
    a, b = instance_lines(v_orig), instance_lines(v_new)
    diff = list(difflib.unified_diff(a, b, 'original', 'regenerated', lineterm=''))
    if diff: (rf / 'verilog.diff').write_text('\n'.join(diff) + '\n')
    ndiff = sum(1 for l in diff if l[:1] in '+-' and l[:3] not in ('+++', '---'))
    say(6, 'compare', setTmplt(T['lines'], dict(n=len(a), d=ndiff)))
    c = subprocess.run([CFG['python'], 'lib/xsch_items.py', '--check', str(new_sch)], capture_output=True, text=True, timeout=300)
    (rf / 'check.txt').write_text(c.stdout + c.stderr)
    m = re.search(r'(\d+) faults?', c.stdout)
    faults = int(m[1]) if m else (0 if c.returncode == 0 else -1)
    say(7, 'check', setTmplt(T['faults'], dict(n=faults)))
    pa = pin_names(sym) if sym.exists() else []
    pb = pin_names(new / 'sym' / f'{cell}.sym')
    say(8, 'pins', setTmplt(T['pins_same'], dict(n=len(pa))) if pa == pb else setTmplt(T['pins_diff'], dict(a=pa, b=pb)))
    ok = render(sch, rf / 'before.png') and render(new_sch, rf / 'after.png')
    say(9, 'render', T['ok'] if ok else setTmplt(T['failed'], dict(why='xschem print')))
    verdict = 'IDENTICAL' if ndiff == 0 and faults == 0 and pa == pb else 'DIFFERENT'
    rep.append(setTmplt(T['verdict'], dict(verdict=verdict)))
    return verdict, rep, rf


def main():
    """One cell per argument; report.txt in each run folder, printed too; exit status of the worst."""
    ap = argparse.ArgumentParser(description='Round trip schematic -> Verilog -> Struct -> schematic: docs/roundtrip.md')
    ap.add_argument('cells', nargs='+', help='CELL (in km_lib) or LIB/sch/CELL.sch')
    a = ap.parse_args()
    worst = 0
    for arg in a.cells:
        verdict, rep, rf = run(arg)
        (rf / 'report.txt').write_text('\n'.join(rep) + '\n')
        print('\n'.join(rep) + '\n')
        worst = max(worst, {'IDENTICAL': 0, 'DIFFERENT': 1}.get(verdict, 2))
    sys.exit(worst)


if __name__ == '__main__':
    main()
