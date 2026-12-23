#!/usr/bin/env python3
"""Is this machine's compiled std28 model library the committed build?

    vy tools/check_models.py            exit 0 if the .osdi exists and its SHA-256 equals the committed one, else 1
    vy tools/check_models.py --record   write the installed .osdi's SHA-256 into the record (bake_models.py runs it)

The library (bake_models.yaml `install_osdi`) is confidential and outside git; the record
(`installed_record`, tracked) carries its SHA-256, so a model change made on one machine reaches the
other as a changed checksum. devsync runs this as SimLib's postcheck on g22 and g23
(/home/martin/.xschem/verilogParse/DEV_PROCESS.md section 2.4); nightly_calibration.py runs it first.
Written 2026-12-08, after g22 ran without the library from 2026-12-02 (99 nightly SPICE failures a night).
Prints paths and checksums only, never a model value.
"""
import hashlib, socket, sys
from pathlib import Path
from string import Template
import yaml

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
HERE = Path(__file__).resolve().parent


def settings():
    cfg = yaml.safe_load((HERE / 'bake_models.yaml').read_text())
    return cfg, cfg['templates']


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def record(cfg=None):
    """Write the installed library's SHA-256 into the record; returns it."""
    cfg, T = settings() if cfg is None else (cfg, cfg['templates'])
    osdi = Path(cfg['install_osdi'])
    h = sha256(osdi)
    Path(cfg['installed_record']).write_text(setTmplt(T['installed'], dict(osdi=osdi, sha256=h,
                                                                             size=osdi.stat().st_size)))
    print(f'recorded {cfg["installed_record"]}: sha256 {h}')
    return h


def check():
    cfg, T = settings()
    osdi, rec = Path(cfg['install_osdi']), Path(cfg['installed_record'])
    d = dict(host=socket.gethostname(), osdi=osdi, record=rec)
    if not rec.exists():
        print(setTmplt(T['check_norecord'], d)); return 1
    want = yaml.safe_load(rec.read_text())['sha256']
    if not osdi.exists():
        print(setTmplt(T['check_missing'], d)); return 1
    have = sha256(osdi)
    if have != want:
        print(setTmplt(T['check_differs'], {**d, 'short': have[:12], 'want': want[:12]})); return 1
    print(setTmplt(T['check_ok'], {**d, 'short': have[:12]}))
    return 0


if __name__ == '__main__':
    if sys.argv[1:] == ['--record']:
        record()
        sys.exit(0)
    if sys.argv[1:]:
        sys.exit(__doc__)
    sys.exit(check())
