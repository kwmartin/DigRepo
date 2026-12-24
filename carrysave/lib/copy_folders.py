"""The folders CarrySave uses: the designer's own, or, inside a DigRepo copy, the copy's.

    from copy_folders import local, local_text, load_cfg, xschem_rc
    load_cfg(file)          a settings file (.yaml) with the folder names of this copy
    local(name)             the folder or file to use for a name
    local_text(text)        every folder name inside a text
    xschem_rc()             the options that make xschem read the copy's settings; none outside a copy

A copy is recognised by the folders simlib and verilogparse beside CarrySave. The table of names is SimLib's lib/folders.yaml,
read by SimLib's lib/folders.py, so there is only one. Outside a copy nothing changes. Document: docs/copy_folders.md.
"""
import importlib.util
import os
from pathlib import Path

import yaml

_BESIDE = Path(__file__).resolve().parent.parent.parent
_SIMLIB = _BESIDE / 'simlib' / 'lib' / 'folders.py'
in_digrepo = _SIMLIB.is_file() and (_BESIDE / 'verilogparse' / 'lib' / 'glbls.py').is_file()

if in_digrepo:
  _spec = importlib.util.spec_from_file_location('simlib_folders', _SIMLIB)
  _folders = importlib.util.module_from_spec(_spec)
  _spec.loader.exec_module(_folders)


def local_text(text):
  return _folders.local_text(text) if in_digrepo else text


def local(name):
  return Path(local_text(str(name))).expanduser()


def load_cfg(file):
  return yaml.safe_load(local_text(Path(file).read_text()))


def xschem_rc():
  return ['--rcfile', str(local('~/.xschem/xschemrc'))] if in_digrepo else []


if in_digrepo:                              # the Swift, Julia and Rust simulators read the cell symbols from here
  os.environ['TWOSCMLTPLIB_STD28'] = str(local('~/.xschem/verilogParse/lib/std28_lib'))
