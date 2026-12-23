#!/usr/bin/env python3
"""Fix a symbol made by xschem's `a` key (make symbol from schematic) to the standard box symbol of CarrySave
docs/procedures/xschem_drawing.md (items 0, 6viii, 7, 9), and move it from <lib>/sch to <lib>/sym.

  vy tools/fix_xsym.py LIB/sch/CELL.sch [--dry-run] [--circuit sync|async|analog] [--force]   (CarrySave root)

FILE may also be the xschem symbol itself (LIB/sch/CELL.sym), or LIB/sym/CELL.sym when the xschem symbol was
already moved there by hand (it is then fixed in place).

What xschem's `a` key makes, and what is changed (designer 2026-12-13, example km_tb_lib TST_INC16):
- the box is a polygon (P 4) centred on the origin, pins 20g outside it, VDD,VSS wherever its port was:
  replaced by one B 4 box laid out by tools/sym_pinnumber.py fix_symbol() (the pin phase's own layout: pins 20g
  apart, box height 20g*(n + 1), width the smallest 20g multiple that fits, VDD,VSS on the bottom-left corner,
  label sizes 0.2 / 0.15 / 0.1);
- pins numbered `pinnumber=` (several 0): sim_pinnumber from 0 in group order (inputs, INIT, CLK, inouts,
  outputs, VDD,VSS); within a group, the order of the schematic's port column (top-down);
- each pin's dir is taken from its schematic port (ipin / iopin / opin);
- the K block (only format and template name=x1) becomes the library's: spiceprefix, verilog_format, MODEL,
  circuit, generic_type, extra, schematic=, and verilog_netlist=true only when the cell is digital: a Verilog
  module ver_lib/<CELL>.v exists, or every circuit instance of the schematic is a subcircuit whose symbol has
  verilog_netlist=true (~/.claude/CLAUDE.md "Digital cells"); otherwise false, with the reason reported;
- circuit=sync when the cell has a CLK port, else async (--circuit overrides).

Steps (report in docs/sch_review/<CELL>/xsym_<stamp>/report.txt):
  1. Find the xschem symbol and the schematic; stop if the symbol's pins and the schematic's ports differ, or if
     <lib>/sym/<CELL>.sym already exists and is used by other schematics (pins may move: item 12ii; --force).
  2. Write a skeleton (K block, B 4 box, pins left/right) and lay it out with sym_pinnumber.fix_symbol().
  3. Write <lib>/sym/<CELL>.sym; move the xschem original into the run folder (orig/), nothing is deleted.
  4. Check: tools/sym_pinnumber.py --check must propose no further change to the symbol (it may propose the
     schematic's port column, which is reported); render the symbol to new.png (item 13).
--dry-run: the fixed symbol goes only to the run folder (sym/<CELL>.sym); std28_lib is not touched.
--review DIR: run folders in DIR instead of docs/sch_review (tests).
"""
import argparse, datetime, re, shutil, subprocess, sys
from pathlib import Path
from string import Template

import yaml

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
ROOT = Path(__file__).resolve().parent.parent
CFG = yaml.safe_load((ROOT / 'tools' / 'fix_xsym.yaml').read_text())
T, M = CFG['templates'], CFG['messages']
sys.path.insert(0, str(ROOT / 'tools'))
import sym_pinnumber as sp                                    # noqa: E402  xschem records and the box layout


def k_attrs(path):
  """type and verilog_netlist of a symbol file's K block."""
  for r in sp.split_records(Path(path).read_text(errors='replace')):
    if r.startswith('K '):
      a = sp.attrs(sp.tokens(r)[1])
      return a.get('type'), a.get('verilog_netlist', 'false').strip('"')
  return None, 'false'


def ports(sch):
  """Schematic ports in column order: [(name, dir)], ordered by y then x."""
  out = []
  for r in sp.split_records(Path(sch).read_text()):
    if not r.startswith('C '):
      continue
    t = sp.tokens(r)
    base = t[1].strip('{}').split('/')[-1]
    if base in CFG['port_syms']:
      out.append((float(t[3]), float(t[2]), sp.attrs(t[6]).get('lab', '?'), CFG['port_syms'][base]))
  return [(n, d) for _, _, n, d in sorted(out)]


def digital(cell, sch):
  """(True/False, reason): CLAUDE.md "Digital cells"."""
  v = Path(CFG['ver_lib']) / (cell + '.v')
  if v.exists():
    return True, f'Verilog module {v}'
  n = 0
  for r in sp.split_records(Path(sch).read_text()):
    if not r.startswith('C '):
      continue
    t = sp.tokens(r)
    ref, name = t[1].strip('{}'), sp.attrs(t[6]).get('name', '?')
    p = sp.sym_info(ref, sch)['path']
    if p is None:
      return False, f'instance {name}: symbol {ref} not found'
    typ, vn = k_attrs(p)
    if typ in CFG['aid_types']:
      continue
    if typ != 'subcircuit' or vn != 'true':
      return False, f'instance {name} ({ref}) is type={typ}, verilog_netlist={vn}'
    n += 1
  if n == 0:
    return False, 'the schematic has no circuit instances'
  return True, f'all {n} circuit instance(s) are digital subcircuits (verilog_netlist=true)'


def main():
  ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
  ap.add_argument('file')
  ap.add_argument('--dry-run', action='store_true', help='write the fixed symbol to the run folder only')
  ap.add_argument('--circuit', choices=['sync', 'async', 'analog'], help='default: sync if a CLK port, else async')
  ap.add_argument('--force', action='store_true', help='fix a symbol not made by the a key, or replace a used one')
  ap.add_argument('--review', help='folder for the run folders (tests); default docs/sch_review')
  args = ap.parse_args()

  f = Path(args.file).expanduser().resolve()
  lib, cell = f.parent.parent, f.stem
  if f.parent.name not in ('sch', 'sym'):
    sys.exit(setTmplt(M['usage_lib'], dict(f=f)))
  a, b, sch = lib / 'sch' / (cell + '.sym'), lib / 'sym' / (cell + '.sym'), lib / 'sch' / (cell + '.sch')
  src = a if a.exists() else b if b.exists() else None
  if src is None:
    sys.exit(setTmplt(M['no_sym'], dict(a=a, b=b)))
  if not sch.exists():
    sys.exit(setTmplt(M['no_sch'], dict(sch=sch)))
  text = src.read_text()
  if not args.force and (not re.search(r'^P 4 ', text, re.M) or re.search(r'^B 4 ', text, re.M)
                         or 'sim_pinnumber' in text):
    sys.exit(setTmplt(M['not_xschem'], dict(src=src)))

  now = datetime.datetime.now()
  run = (Path(args.review) if args.review else ROOT / CFG['review']) / cell / ('xsym_' + now.strftime('%Y%m%d-%H%M%S'))
  (run / 'orig').mkdir(parents=True)
  (run / 'sym').mkdir()
  rep = []

  def say(key, **d):
    line = setTmplt(M[key], d)
    rep.append(line)
    print(line)

  def stop(key, **d):
    say(key, **d)
    (run / 'report.txt').write_text('\n'.join(rep) + '\n')
    sys.exit(1)

  # 1. pins, ports, parents
  pins = {}
  for r in sp.split_records(text):
    if r.startswith('B 5 '):
      at = sp.attrs(sp.tokens(r)[6])
      pins[at.get('name', '?')] = at.get('dir', 'in')
  cols = ports(sch)
  only_sym = sorted(set(pins) - {n for n, _ in cols})
  only_sch = sorted({n for n, _ in cols} - set(pins))
  if only_sym or only_sch:
    stop('ports_differ', a=only_sym or 'none', b=only_sch or 'none')
  for n, d in cols:
    if n != CFG['supply'] and pins[n] != d:
      say('dir_fixed', pin=n, old=pins[n], new=d)
  rel = f'{lib.name}/sym/{cell}.sym'
  if b.exists() and not args.force:
    hits = subprocess.run(['rg', '--no-config', '-l', '-F', '{' + rel + '}', '--glob', '*.sch', CFG['std28_lib']],
                          capture_output=True, text=True).stdout.split()
    hits = [h for h in hits if Path(h).resolve() != sch.resolve()]
    if hits:
      stop('parents', dst=b, n=len(hits), list=', '.join(sorted(hits)))

  dig, why = digital(cell, sch)
  say('digital' if dig else 'analog', why=why)
  circuit = args.circuit or ('sync' if any(n == CFG['clock_pin'] for n, _ in cols) else 'async')
  say('circuit', c=circuit, why='--circuit' if args.circuit else
      (f'port {CFG["clock_pin"]}' if circuit == 'sync' else f'no {CFG["clock_pin"]} port'))

  # 2. skeleton: inputs left, inouts and outputs right, VDD,VSS bottom-left; then the pin phase's layout
  S = CFG['skeleton']
  left = [n for n, d in cols if d == 'in' and n != CFG['supply']]
  right = [n for n, d in cols if d != 'in']
  sup = [n for n, _ in cols if n == CFG['supply']]
  rows = max(len(left), len(right), 1)
  x1, y1 = S['x1'], S['y1']
  x2, y2 = x1 + 60, y1 + 20 * (rows + 1)
  dirs = dict(cols)
  recs = [setTmplt(T['head'], dict(name=cell, lib_dir=lib.name, circuit=circuit, digital='true',
                                   date=now.strftime('%Y-%m-%d'))).rstrip('\n'),
          setTmplt(T['box'], dict(x1=x1, y1=y1, x2=x2, y2=y2))]
  place = [(n, x1 - S['stub'], y1 + 20 * (k + 1)) for k, n in enumerate(left)] + \
          [(n, x2 + S['stub'], y1 + 20 * (k + 1)) for k, n in enumerate(right)] + \
          [(n, x1 - S['stub'], y2) for n in sup]
  for k, (n, x, y) in enumerate(place):
    recs.append(setTmplt(T['pin'], dict(bx1=sp.fmt(x - 2.5), by1=sp.fmt(y - 2.5), bx2=sp.fmt(x + 2.5),
                                        by2=sp.fmt(y + 2.5), pin=n, dir=dirs[n], num=k)))
  out = run / 'sym' / (cell + '.sym')
  out.write_text('\n'.join(recs) + '\n')
  doc = sp.Doc(out)

  def log(item, old, new, note=False, warn=False):
    pass                                          # every pin of the skeleton moves: the layout is reported below

  if sp.fix_symbol(doc, log) is None:
    stop('layout', line='fix_symbol() made no layout')
  new = doc.text()
  if not dig:
    new = new.replace('verilog_netlist=true', 'verilog_netlist=false', 1)
  out.write_text(new)
  order = [sp.attrs(sp.tokens(r)[6]) for r in sp.split_records(new) if r.startswith('B 5 ')]
  say('layout', line=', '.join(f'{p["sim_pinnumber"]}:{p["name"]}({p["dir"]})'
                               for p in sorted(order, key=lambda p: int(p['sim_pinnumber']))))

  # 3. install
  if args.dry_run:
    shutil.copy2(src, run / 'orig' / src.name)
    say('dry', dst=out)
    target = out
  else:
    if src == a:
      shutil.move(str(a), str(run / 'orig' / a.name))
      say('moved', src=a, dst=run / 'orig' / a.name)
    else:
      shutil.copy2(b, run / 'orig' / b.name)
      say('kept', src=b, dst=run / 'orig' / b.name)
    b.write_text(new)
    say('written', dst=b)
    target = b

  # 4. checks: the pin phase proposes nothing more for the symbol; render
  chk = subprocess.run([sys.executable, str(ROOT / 'tools' / 'sym_pinnumber.py'), str(target), '--check'],
                       capture_output=True, text=True, cwd=ROOT).stdout.splitlines()
  sym_lines = [l for l in chk if str(target) in l and ' -> ' in l]
  sch_lines = [l for l in chk if str(sch) in l and ' -> ' in l and not args.dry_run]
  if sym_lines:
    for l in sym_lines:
      say('check_sym', line=l.split(str(target), 1)[1].strip())
  else:
    say('check_ok')
  moved = sorted({re.sub(r'^port (.*?): .*', r'\1', l.split(str(sch), 1)[1].strip()) for l in sch_lines})
  if moved:
    say('check_sch', n=len(moved), ports=', '.join(moved), sch=sch)
  png = run / 'new.png'
  r = subprocess.run(['xschem', '-q', '--command', setTmplt(T['render'], dict(png=png)), str(target)],
                     cwd=CFG['std28_lib'], capture_output=True, text=True, timeout=60)
  if png.exists():
    say('render', png=png)
  else:
    say('render_fail', err=(r.stderr or r.stdout).strip()[-300:])
  say('report', path=run / 'report.txt')
  (run / 'report.txt').write_text('\n'.join(rep) + '\n')
  return 1 if sym_lines else 0


if __name__ == '__main__':
  sys.exit(main())
