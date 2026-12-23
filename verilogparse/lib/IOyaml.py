import hashlib
import os
import pickle
import re
from pathlib import Path

import yaml

from lib.glbls import atomic_open   # whole-file replace: readers never see half a file

class NoAliasDumper(getattr(yaml, 'CSafeDumper', yaml.SafeDumper)):   # C writer, same output, 2026-11-19
    def ignore_aliases(self, data):
        return True

class PrettySafeLoader(getattr(yaml, 'CSafeLoader', yaml.SafeLoader)):   # C reader (libyaml), 2026-11-19
    def construct_python_tuple(self, node):
        return tuple(self.construct_sequence(node))

PrettySafeLoader.add_constructor(
    u'tag:yaml.org,2002:python/tuple',
    PrettySafeLoader.construct_python_tuple)

# SafeLoader's default bool resolver follows YAML 1.1 (on/off/yes/no/y/n all
# count as booleans), which silently turns real pin/net names like "ON"/"OFF"
# (e.g. DIFF_BFRE, KM_OSC_STG*) into Python True/False on read. Narrow it to
# YAML 1.2-style true/false only, matching what every writer in this codebase
# already assumes. (Same fix as SimLib/lib/glbls.py and
# verilogParse/lib/glbls.py -- this is a third, separate copy of the same
# loader class.)
PrettySafeLoader.yaml_implicit_resolvers = {
    k: [(tag, regexp) for tag, regexp in v if tag != 'tag:yaml.org,2002:bool']
    for k, v in PrettySafeLoader.yaml_implicit_resolvers.items()
}
PrettySafeLoader.add_implicit_resolver(
    'tag:yaml.org,2002:bool',
    re.compile(r'^(?:true|True|TRUE|false|False|FALSE)$'),
    list('tTfF'))

def readYaml(flNm):
    with open(flNm, 'r') as infp:
        pyObj = yaml.load(infp, Loader=PrettySafeLoader)
    return pyObj

def writeYaml(flNm, pyObj):
    with atomic_open(flNm) as fp:
        yaml.dump(pyObj, fp, default_flow_style=False, indent=2,
            Dumper=NoAliasDumper, sort_keys=False)


class _QuotedStrDumper(NoAliasDumper):
    """NoAliasDumper that single-quotes every string scalar."""

_QuotedStrDumper.add_representer(
    str, lambda dumper, data: dumper.represent_scalar('tag:yaml.org,2002:str', data, style="'"))


def _plain_lists(obj):
    """Tuples (getPinOrder's pin records, re.findall widths) -> lists, so the
    file is plain YAML that every loader reads back the same way."""
    if isinstance(obj, dict):
        return {k: _plain_lists(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_plain_lists(v) for v in obj]
    return obj


# The data of each pinOrder.yml, kept between processes (2026-12-22): every model update starts new programs, and
# parsing these files took 1.1 s of the 2.4 s per model. A copy counts only while the file's content is the same.
_PIN_CACHE_DIR = Path(__file__).resolve().parent.parent / '.cache'


def _pin_cache_file(flNm) -> Path:
    name = hashlib.sha256(os.path.realpath(flNm).encode()).hexdigest()[:16]
    return _PIN_CACHE_DIR / f'pin_order_{name}.pickle'


def _pin_cache_load(flNm, sha):
    """{'sha', 'data', 'written'} kept for this content of flNm, or None."""
    try:
        with open(_pin_cache_file(flNm), 'rb') as fp:
            kept = pickle.load(fp)
        return kept if kept['sha'] == sha else None
    except Exception:                 # missing or damaged: the YAML file is read instead
        return None


def _pin_cache_save(flNm, sha, data, written):
    """written: write_pin_order made this content, so writing the same data again would change nothing."""
    try:
        _PIN_CACHE_DIR.mkdir(exist_ok=True)
        path = _pin_cache_file(flNm)
        tmp = path.with_suffix(f'.{os.getpid()}.tmp')
        with open(tmp, 'wb') as fp:
            pickle.dump({'sha': sha, 'data': data, 'written': written}, fp, protocol=pickle.HIGHEST_PROTOCOL)
        os.replace(tmp, path)
    except OSError:
        pass


def read_pin_order(flNm):
    """A pinOrder.yml as readYaml gives it; parsed only when its content changed. The caller may modify the result."""
    with open(flNm, 'rb') as fp:
        text = fp.read()
    sha = hashlib.sha256(text).hexdigest()
    kept = _pin_cache_load(flNm, sha)
    if kept is not None:
        return kept['data']
    data = yaml.load(text.decode(), Loader=PrettySafeLoader)
    _pin_cache_save(flNm, sha, data, False)
    return data


def _already_written(flNm, plain) -> bool:
    """True when flNm is what write_pin_order made of this same data, in this order."""
    try:
        with open(flNm, 'rb') as fp:
            sha = hashlib.sha256(fp.read()).hexdigest()
    except OSError:
        return False
    kept = _pin_cache_load(flNm, sha)
    # repr: 1 == True in Python, but they are written differently
    return kept is not None and kept['written'] and repr(kept['data']) == repr(plain)


def write_pin_order(flNm, pin_dct):
    """Write a pinOrder.yml ({module: [[name, direction, number, widths], ...]})
    with every string quoted.

    Every pinOrder.yml writer goes through here. Pin names like ON/OFF/YES/NO
    are booleans to a YAML 1.1 reader, and ruyaml (YAML 1.2) writes them bare:
    getPinOrder.py used to write the merged file that way, the next read
    turned KM_MX_1_8X1's ON pin into True, and every later write stored it as
    `true`. Quoting every string makes the file read back as strings under
    any loader.
    """
    for mod, pins in (pin_dct or {}).items():
        for pin in pins or []:
            if pin and not isinstance(pin[0], str):
                print(f'[write_pin_order] WARNING: {mod}: pin name {pin[0]!r} is not a '
                      f'string (a YAML 1.1 boolean read back from an unquoted name?) '
                      f'-- fix it in {flNm}')
    plain = _plain_lists(pin_dct)
    if _already_written(flNm, plain):
        return
    text = yaml.dump(plain, default_flow_style=False, indent=2, Dumper=_QuotedStrDumper, sort_keys=False)
    with atomic_open(flNm) as fp:
        fp.write(text)
    _pin_cache_save(flNm, hashlib.sha256(text.encode()).hexdigest(), plain, True)
