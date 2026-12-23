"""Rename one family of carry-save cells (tools/csa_rename.yaml) everywhere it is named, or archive
the unused ones (docs/records/csa_rename_2026-11-26.md).

  vy tools/csa_rename.py FAMILY            # dry run: every move and every changed line
  vy tools/csa_rename.py FAMILY --apply    # do it (git mv; files rewritten); nothing is committed
  vy tools/csa_rename.py archive [--apply] # move the unused cells to std28_lib archive/

Names are replaced only where they stand alone (not inside CSADDR24M or TST_CSADDR24).
"""
import re, subprocess, sys
from pathlib import Path
from string import Template
import yaml

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
HERE = Path(__file__).parent
CFG = yaml.safe_load((HERE / 'csa_rename.yaml').read_text())
STD28, VP, CNV = Path(CFG['std28']), Path(CFG['verilogParse']), Path(CFG['cnvrt'])
PROJ = HERE.parent
RENAME_LINE = '  ${lib}:${old}: ${new}\n'
EXCLUDE_LINE = '  - ${lib}:${old}   # renamed ${new} in std28_lib (lib/renames.yaml; 2026-11-26)\n'
ARCHIVE_LINE = '  - ${lib}:${old}   # unused, moved to std28_lib archive/ (2026-11-26)\n'
EXCLUDE_BEGIN = '  # BEGIN carry-save rename (CarrySave tools/csa_rename.py)\n'
EXCLUDE_END = '  # END carry-save rename\n'


def word(old):
  return re.compile(r'(?<![A-Za-z0-9_])' + re.escape(old) + r'(?![A-Za-z0-9_])')


def text_files():
  """Every file whose text may name a cell, by repository root."""
  s = [p for p in STD28.glob('*/sch/*.sch') if p.parts[-3] != 'archive']
  s += [p for p in STD28.glob('*/sym/*.sym') if p.parts[-3] != 'archive']
  s += list(STD28.glob('*/pin/*.yml'))
  s += [p for p in STD28.glob('*/*.sch') if p.parts[-2] != 'archive']   # stray copies (km_lib/KM_CS_MULT2.sch)
  s += [p for p in (STD28 / 'merge').glob('*') if p.suffix in ('.yaml', '.md') and p.name != 'log.md']
  v = list((VP / 'ver_lib').glob('*.v')) + [VP / 'lib' / 'verilog_fixups.yml']
  c = list(CNV.glob('out/*/sch/*.sch')) + list(CNV.glob('out/*/sym/*.sym')) + list(CNV.glob('out/wide/*/sym/*.sym'))
  p = [PROJ / 'km_coeff_mult4.py'] + [d for d in (PROJ / 'docs').rglob('*.md') if d.name not in ('csa_naming.md', 'csa_rename_2026-11-26.md')]
  return [(STD28, s), (VP, v), (CNV, c), (PROJ, p)]


def cell_files(name):
  """(repo, path, view) of the cell's own files: std28_lib .sch/.sym, ver_lib .v, out/ .sch/.sym"""
  out = []
  for lib in CFG['cell_libs']:
    for view in ('sch', 'sym'):
      for root, base in ((STD28, STD28), (CNV, CNV / 'out')):
        f = base / lib / view / f'{name}.{view}'
        if f.exists():
          out.append((root, f, lib))
  v = VP / 'ver_lib' / f'{name}.v'
  if v.exists():
    out.append((VP, v, None))
  return out


def git(repo, *args, apply=False):
  print('  git -C', repo.name, *[str(a) for a in args])
  if apply:
    subprocess.run(['git', '-C', str(repo), *map(str, args)], check=True)


def moves(cells, apply):
  """git mv every cell file OLD -> NEW. Returns {old: lib} (the std28_lib library of each cell)."""
  libs = {}
  for old, new in cells.items():
    fs = cell_files(old)
    if not fs:
      done = [lib for repo, f, lib in cell_files(new) if repo == STD28 and lib]
      if not done:
        sys.exit(f'{old}: no files found')
      print(f'  {old}: already moved to {new}')
      libs[old] = done[0]
      continue
    for repo, f, lib in fs:
      if repo == STD28 and lib:
        libs[old] = lib
      dst = f.with_name(new + f.suffix)
      if dst.exists():
        sys.exit(f'{dst} exists already')
      git(repo, 'mv', f.relative_to(repo), dst.relative_to(repo), apply=apply)
  return libs


def replace(cells, apply):
  pats = [(word(o), n) for o, n in cells.items()]
  n_files = n_lines = 0
  for repo, files in text_files():
    for f in files:
      text = f.read_text(errors='surrogateescape')
      if not any(p.search(text) for p, _ in pats):
        continue
      lines = text.splitlines(keepends=True)
      new_lines = []
      for i, ln in enumerate(lines, 1):
        nl = ln
        for p, n in pats:
          nl = p.sub(n, nl)
        if nl != ln:
          n_lines += 1
          print(f'  {f}:{i}: {ln.strip()[:110]}\n  {" " * len(str(f))}  -> {nl.strip()[:110]}')
        new_lines.append(nl)
      n_files += 1
      if apply:
        mode = f.stat().st_mode
        f.chmod(mode | 0o200)        # ver_lib files are kept read-only (verilogParse write_modules)
        f.write_text(''.join(new_lines), errors='surrogateescape')
        f.chmod(mode)
  print(f'{n_lines} lines in {n_files} files')


def add_lines(path, lines, after, apply, block=False):
  """Add lines to a converter YAML: after the line `after`, or into the rename block."""
  text = path.read_text()
  if block and EXCLUDE_BEGIN not in text:
    text = text.replace(after, after + EXCLUDE_BEGIN + EXCLUDE_END, 1)
  anchor = EXCLUDE_END if block else None
  lines = [l for l in lines if l not in text]   # a rerun adds nothing twice
  add = ''.join(lines)
  print(f'  {path}: +\n' + ''.join('    ' + l for l in lines), end='')
  text = text.replace(anchor, add + anchor, 1) if anchor else text.rstrip('\n') + '\n' + add
  if apply:
    path.write_text(text)


def converter(cells, libs, apply):
  ren = [setTmplt(RENAME_LINE, {'lib': libs[o], 'old': o, 'new': n}) for o, n in cells.items()]
  exc = [setTmplt(EXCLUDE_LINE, {'lib': libs[o], 'old': o.lower(), 'new': n}) for o, n in cells.items()]
  add_lines(CNV / 'lib' / 'renames.yaml', ren, None, apply)
  add_lines(CNV / 'lib' / 'exclude_cells.yaml', exc, 'cells:\n', apply, block=True)


def archive(apply):
  exc = []
  for old in CFG['archive']:
    for repo, f, lib in cell_files(old):
      if repo == STD28:
        dst = STD28 / 'archive' / lib / f.parent.name / f.name
        print(f'  mkdir {dst.parent}')
        if apply:
          dst.parent.mkdir(parents=True, exist_ok=True)
        git(repo, 'mv', f.relative_to(repo), dst.relative_to(repo), apply=apply)
        if f.suffix == '.sch':
          exc.append(setTmplt(ARCHIVE_LINE, {'lib': lib, 'old': old.lower()}))
      else:
        print(f'  by hand (a deletion, at most three at a time): git -C {repo.name} rm {f.relative_to(repo)}')
  add_lines(CNV / 'lib' / 'exclude_cells.yaml', exc, 'cells:\n', apply, block=True)


def main():
  fam, apply = sys.argv[1], '--apply' in sys.argv
  print('APPLY' if apply else 'DRY RUN (nothing changed)')
  if fam == 'archive':
    archive(apply)
    return
  cells = next(f['cells'] for f in CFG['families'] if f['name'] == fam)
  print('moves:')
  libs = moves(cells, apply)
  print('references:')
  replace(cells, apply)
  print('converter (option a and b):')
  converter(cells, libs, apply)


if __name__ == '__main__':
  main()
