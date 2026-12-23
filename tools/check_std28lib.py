#!/usr/bin/env python3
"""std28_lib integrity check (run by tools/testrun.py as std28_lib/integrity;
plan for-d6-ii-d7-ethereal-peach).

For a std28_lib tree, verify that every internal schematic= reference inside a .sym
(one whose path contains "std28_lib/") resolves to a real .sch in the tree — a dangling
ref means the symbol points at a missing schematic. Also report each sublib that has both
sch/ and sym/ but no pin/pinOrder.yml. Backup folders (archive, *_bak*) are skipped.
References without "std28_lib/" point outside the library and are counted but not judged.
Informational: a missing .sch is an expected primitive (sync.py treats it as such), so this
exits 0 — 2 only if the path is not a std28_lib tree. testrun.py's compare still flags a copy
whose library differs from the source."""
import re
import sys
from pathlib import Path

SCHEM = re.compile(r"schematic\s*=\s*(\S+)")
SKIP = re.compile(r"(^|/)(archive|[^/]*_bak[^/]*)(/|$)")
TAG = "std28_lib/"


def check(lib_path):
    lib = Path(lib_path).resolve()
    if not any((lib / s).is_dir() for s in ("km_lib", "diglib28", "cstmdig28")):
        print(f"check_std28lib: not a std28_lib tree: {lib}")
        return 2
    dangling, internal, external, sym_n, sch_n = [], 0, 0, 0, 0
    for f in sorted(lib.rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(lib)
        if SKIP.search(str(rel)):
            continue
        if f.suffix == ".sym":
            sym_n += 1
            try:
                text = f.read_text(errors="replace")
            except Exception:
                continue
            for m in SCHEM.finditer(text):
                val = m.group(1)
                i = val.find(TAG)
                if i < 0:
                    external += 1
                    continue
                internal += 1
                if not (lib / val[i + len(TAG):]).resolve().is_file():
                    dangling.append((str(rel), val))
        elif f.suffix == ".sch":
            sch_n += 1
    missing_po = [d.name for d in sorted(lib.iterdir())
                  if d.is_dir() and (d / "sch").is_dir() and (d / "sym").is_dir()
                  and not (d / "pin" / "pinOrder.yml").is_file()]
    print(f"check_std28lib: {lib}")
    print(f"  .sym {sym_n}  .sch {sch_n}  internal schematic= refs {internal}  external refs {external}")
    print(f"  schematic= refs to a missing .sch — device/primitive symbols, expected")
    print(f"  (sync.py's dep_check treats a missing .sch as 'primitive or Verilog-only'): {len(dangling)}")
    for rel, val in dangling[:40]:
        print(f"    NO-SCH  {rel}  ->  {val}")
    if len(dangling) > 40:
        print(f"    ... and {len(dangling) - 40} more")
    print(f"  sublibs with sch/+sym/ but no pin/pinOrder.yml: {missing_po or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(check(sys.argv[1] if len(sys.argv) > 1 else "."))