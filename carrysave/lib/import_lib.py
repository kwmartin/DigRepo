"""Load a Python module from an absolute file path.

import_filename(filename) is the loader bootstrap every pinned load uses:
it builds a module from the file at `filename` (a path, not an importable
name), executes it, registers it in sys.modules and returns it, or None on
error. It is the sole function this repo needs from the former shared
/home/Dropbox/programming/Python/lib/import_lib.py; the rest of that file
(import_all, run_test) was dead code and is not copied here.

Source-of-truth note: the same module was copied back into the shared
folder on 2026-12-07, replacing the old version, so every other project
(CarrySave, verilogParse, ...) keeps resolving `from import_lib import
import_filename` unchanged. Fixing path dependencies at the source is a
DigRepo manifest rule; this copy exists so the downloaded repo carries no
hidden dependency on the shared folder.
"""
import sys
import importlib.util
from pathlib import Path


def import_filename(filename):
  modnm = Path(filename).stem
  spec = importlib.util.spec_from_file_location(modnm, filename)
  if not spec:
    return None
  new_mod = importlib.util.module_from_spec(spec)
  try:
    spec.loader.exec_module(new_mod)
    sys.modules[modnm] = new_mod
  except Exception as ex:
    print(f"Exception: {ex}")
    return None
  return new_mod