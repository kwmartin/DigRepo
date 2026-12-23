"""Which folder a program uses: the designer's own, or the one inside a DigRepo copy.

    from lib.folders import local, local_text
    local('~/.xschem/simulations')      a Path: ~/.xschem/simulations here, <DigRepo>/work/simulations in a copy
    local_text(text)                    the same for every folder name inside a text

A DigRepo copy is recognised by the verilogparse folder beside simlib (`marker` in folders.yaml). There, nothing of the
designer's is read or written, also on a computer that has the designer's folders. Document: docs/folders.md.
"""
from __future__ import annotations

import os
import re
import sys
import sysconfig
from pathlib import Path
from string import Template

import yaml

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

_DESIGNER = '/home/martin'
_ROOT = Path(__file__).resolve().parent.parent.parent       # the folder that holds SimLib
_CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())
in_digrepo = (_ROOT / _CFG['marker']).is_file()


def _table() -> dict[str, str]:
    """{folder name as the programs write it: folder in this copy}; ~ also as /home/martin and the user's home."""
    names = dict(root=str(_ROOT), python=sys.executable, packages=sysconfig.get_paths()['purelib'])
    names['work'] = setTmplt(_CFG['work'], names)
    table = {}
    for name, place in _CFG['folders'].items():
        place = setTmplt(place, names)
        for home in ('~', _DESIGNER, str(Path.home())):
            table[name.replace('~', home, 1)] = place
    for folder in _CFG['make']:
        os.makedirs(os.path.join(names['work'], folder), exist_ok=True)
    os.environ['VERILOGPARSE_WORK'] = names['work']         # verilogParse's programs then use the same folder
    return table


if in_digrepo:
    _TABLE = _table()
    # a whole folder name: not followed by more of the same word; longest first. A name inside this copy is left alone.
    _NAME = re.compile('(' + re.escape(str(_ROOT)) + r'(?![\w.-]))|(?<![\w./~-])('
                       + '|'.join(re.escape(n) for n in sorted(_TABLE, key=len, reverse=True)) + r')(?![\w-]|\.\w)')


def local_text(text: str) -> str:
    """The text with the folder names of this copy; unchanged outside a DigRepo copy."""
    if not in_digrepo:
        return text
    return _NAME.sub(lambda m: m.group(1) or _TABLE[m.group(2)], text)


def local(name: str | os.PathLike) -> Path:
    """The folder or file to use for `name`, ~ expanded."""
    return Path(local_text(str(name))).expanduser()


def home_dir() -> Path:
    """Where the dated folders of replaced files (leftovers-YYYY-MM-DD) go: the home folder, or the copy's work folder."""
    return Path(_TABLE['~/.xschem']) if in_digrepo else Path.home()


# The folder with one folder per test bench: beside SimLib, or in the copy's work folder.
NGSPICE_DIR = Path(_TABLE['~/IC_Design/Testbenches/NgSpice']) if in_digrepo else _ROOT
