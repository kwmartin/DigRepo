"""Builds the package of the stand-alone waveform viewer, for computers without SimLib and verilogParse.

    vy tools/build_wv.py        makes build/wv.tar.gz (about 15 s)

It copies Python, the libraries and the viewer programs listed in build_wv.yaml into one folder; nothing is downloaded or
installed. Build it again after a change of a viewer. Document: docs/wv.md.
"""
from __future__ import annotations

import compileall
import py_compile
import contextlib
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from fnmatch import fnmatch
from pathlib import Path
from string import Template

import yaml

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)
SIMLIB = Path(__file__).resolve().parent.parent
CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())
TXT = CFG['texts']


def need(path: Path, what: str) -> Path:
    if not path.exists():
        sys.exit(setTmplt(TXT['missing'], {'what': what, 'path': path}))
    return path


def copy(src: Path, dst: Path, skip=()):
    """A file or a folder, links kept, without the names in skip."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.is_dir():
        shutil.copytree(src, dst, symlinks=True, ignore=shutil.ignore_patterns(*skip), dirs_exist_ok=True)
    else:
        shutil.copy2(src, dst)


def dynamic(path: Path) -> tuple[list[str], tuple[int, ...]]:
    """(the libraries an ELF file loads, the newest glibc it asks for)."""
    text = subprocess.run(['objdump', '-p', str(path)], capture_output=True, text=True).stdout
    versions = [tuple(map(int, v.split('.'))) for v in re.findall(r'GLIBC_(\d[\d.]*)', text)]
    return re.findall(r'NEEDED\s+(\S+)', text), max(versions, default=(0,))


def copy_qt(src: Path, dst: Path):
    """The listed Qt modules and plugins, then every Qt library that these, or those libraries, load."""
    todo = []
    for name in CFG['qt_modules']:
        todo.append(need(src / f'{name}.abi3.so', 'Qt module'))
    for name in CFG['qt_plugins']:
        for f in sorted(need(src / 'Qt/plugins' / name, 'Qt plugin').rglob('*.so')):
            if not any(fnmatch(f.name, p) for p in CFG['qt_plugin_skip']):
                todo.append(f)
    todo += src.glob('libpyside6.abi3.so*')
    for f in [*src.glob('*.py'), *(p for p in [src / 'support', src / 'Qt/libexec/qt.conf'] if p.exists())]:
        copy(f, dst / f.relative_to(src), CFG['package_skip'])
    done = set()
    while todo:
        f = todo.pop()
        if f in done:
            continue
        done.add(f)
        copy(f, dst / f.relative_to(src))
        todo += [src / 'Qt/lib' / n for n in dynamic(f)[0] if (src / 'Qt/lib' / n).exists()]


def commit(repo: Path) -> str:
    git = lambda *a: subprocess.run(['git', '-C', str(repo), *a], capture_output=True, text=True).stdout.strip()
    return git('rev-parse', '--short', 'HEAD') + (' with uncommitted changes' if git('status', '--porcelain') else '')


def main() -> int:
    out = Path(setTmplt(CFG['out'], {'simlib': SIMLIB}))
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='wv_build_', dir=out) as work:      # removed at the end: only the archive stays
        return build(Path(work) / 'wv', out / 'wv.tar.gz')


def build(top: Path, archive: Path) -> int:
    """Makes the folder top, then the archive of it."""
    now = datetime.now()
    top.mkdir()
    vp, packages = Path(CFG['verilog_parse']), Path(CFG['packages'])

    copy(need(Path(CFG['python']), 'Python'), top / 'python', CFG['python_skip'])
    site = top / 'python/lib/python3.12/site-packages'
    for pattern in CFG['python_packages']:
        found = list(packages.glob(pattern))
        need(found[0] if found else packages / pattern, 'Python package')
        for f in found:
            copy(f, site / f.name, CFG['package_skip'])
    copy_qt(packages / 'PySide6', site / 'PySide6')
    for name in CFG['system_libs']:
        copy(need(Path('/lib/x86_64-linux-gnu') / name, 'system library').resolve(), site / 'PySide6/Qt/lib' / name)
    for name in CFG['extra_libs']:
        copy(need(Path('/lib/x86_64-linux-gnu') / name, 'system library').resolve(), top / 'extra' / name)
    for name in CFG['system_licences']:
        copy(need(Path('/usr/share/doc') / name / 'copyright', 'licence'), top / 'licences' / name)
    for name in CFG['simlib_files']:
        copy(need(SIMLIB / name, 'program file'), top / 'simlib' / name)
    for name, place in CFG['top_files'].items():
        copy(need(SIMLIB / name, 'guide or sample'), top / place)
    for name in CFG['verilog_parse_files']:
        copy(need(vp / name, 'program file'), top / 'verilogParse' / name)
    copy(need(Path(CFG['vcd_filter']), 'vcd_filter'), top / 'bin/vcd_filter')

    newest = (0,)
    for f in top.rglob('*'):
        if f.is_file() and not f.is_symlink() and f.parent.name != 'extra' and f.open('rb').read(4) == b'\x7fELF':
            version = dynamic(f)[1]
            if version > tuple(CFG['glibc_max']):
                sys.exit(setTmplt(TXT['too_new'], {'file': f, 'need': '.'.join(map(str, version)),
                                                   'max': '.'.join(map(str, CFG['glibc_max']))}))
            newest = max(newest, version)
    glibc = '.'.join(map(str, newest))
    (top / 'PACKAGE').write_text(setTmplt(CFG['mark'], {
        'date': now.strftime('%Y-%m-%d %H:%M'), 'simlib_commit': commit(SIMLIB), 'vp_commit': commit(vp), 'glibc': glibc}))
    (top / 'wv').write_text(setTmplt(CFG['start'], {}))
    (top / 'wv').chmod(0o755)
    with contextlib.redirect_stdout(None):
        compileall.compile_dir(top, quiet=2, workers=8, stripdir=str(top),
                               invalidation_mode=py_compile.PycInvalidationMode.UNCHECKED_HASH)
    subprocess.run(['chmod', '-R', 'a+rX', str(top)], check=True)        # readable when unpacked for everybody
    zipper = 'pigz' if shutil.which('pigz') else 'gzip'
    subprocess.run(['tar', '-C', str(top.parent), '--owner=0', '--group=0', '-I', zipper, '-cf', str(archive), 'wv'],
                   check=True)
    files = [f for f in top.rglob('*') if f.is_file() and not f.is_symlink()]
    print(setTmplt(TXT['done'], {'size': round(sum(f.stat().st_size for f in files) / 1e6),
                                 'files': len(files), 'archive': archive,
                                 'packed': round(archive.stat().st_size / 1e6), 'need': glibc}))
    return 0


if __name__ == '__main__':
    sys.exit(main())
