"""The do_not_check list (designer 2026-12-20): schematic and symbol pairs that the checks leave alone, kept in lib/do_not_check.yaml.

A pair being developed (a .sch or .sym untracked or changed and not committed in std28_lib's git) is put on the list by itself; asking
for a check of one of its files takes it off. The checks of whole libraries (vy lib/xsch_items.py, vy lib/xsch_rate.py, its --improve and
--worklist) skip every pair on the list. vy tools/do_not_check_ui.py moves pairs on and off it in a window. Explained in docs/xsch_skip.md."""
import argparse, hashlib, subprocess, sys, time
from pathlib import Path
from string import Template

import yaml

sys.path.insert(0, str(Path.cwd() / 'lib'))
from copy_folders import load_cfg
import step_by_step as sbs

CFG = load_cfg(Path(__file__).with_suffix('.yaml'))
setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
LIB_ROOT = Path(CFG['lib_root'])


def key_of(path):
    """The pair's key, LIBRARY/NAME, of a file under lib_root (km_tb_lib/sch/TST_STR.sch gives km_tb_lib/TST_STR); None outside it."""
    full = Path(path).resolve()
    root = LIB_ROOT.resolve()
    if root not in full.parents: return None
    lib = full.relative_to(root).parts[0]
    return f'{lib}/{full.stem}'


def files_of(key):
    """The pair's files that exist: LIBRARY/sch/NAME.sch and LIBRARY/sym/NAME.sym, or either in LIBRARY itself."""
    lib, name = key.split('/')
    places = [LIB_ROOT / lib / sub / (name + ext) for sub in CFG['subfolders'] for ext in ('.sch', '.sym')]
    return [p for p in places if p.is_file()]


def digest(key):
    """A short hash of the pair's files: tells whether they changed since its check was requested."""
    h = hashlib.sha1()
    for path in files_of(key):
        h.update(path.read_bytes())
    return h.hexdigest()[:12]


def load():
    """The list: {'do_not_check': {key: {since, why}}, 'checked': {key: hash of its files when its check was requested}}."""
    path = Path(CFG['list'])
    data = yaml.safe_load(path.read_text()) if path.exists() else None
    data = data or {}
    return {'do_not_check': data.get('do_not_check') or {}, 'checked': data.get('checked') or {}}


def save(data):
    """Write the list, with its explanation at the top."""
    head = setTmplt(CFG['texts']['list_head'], dict(date=time.strftime('%Y-%m-%d')))
    Path(CFG['list']).write_text(head + yaml.safe_dump(data, sort_keys=True))


def developing():
    """The keys of the pairs being developed: a .sch or .sym of the libraries untracked, or changed and not committed, in std28_lib."""
    cmd = ['git', 'status', '--porcelain', '--untracked-files=all', '--', *CFG['libraries']]
    out = subprocess.run(cmd, cwd=LIB_ROOT, capture_output=True, text=True).stdout
    keys = set()
    for line in out.splitlines():
        name = line[3:].split(' -> ')[-1].strip('"')
        if Path(name).suffix in ('.sch', '.sym'): keys.add(key_of(LIB_ROOT / name))
    return keys


def refresh():
    """The list brought up to date, and returned: each pair being developed is added, unless its check was requested and its files have
    not changed since. The hash of a pair no longer being developed (committed) is dropped: it is not needed any more. Called at the start
    of every check of a whole library."""
    data = load()
    added = []
    busy = developing()
    stale = [key for key in data['checked'] if key not in busy]
    for key in stale: del data['checked'][key]
    for key in sorted(busy):
        if key in data['do_not_check']: continue
        if data['checked'].get(key) == digest(key): continue
        data['do_not_check'][key] = dict(since=time.strftime('%Y-%m-%d'), why=CFG['texts']['why_auto'])
        added.append(key)
    if added or stale: save(data)
    if added:
        print(setTmplt(CFG['texts']['added'], dict(n=len(added), keys=', '.join(added), list=CFG['list'])))
    return data


def skipped(path, data):
    """True if the file's pair is on the list (data from refresh or load)."""
    return key_of(path) in data['do_not_check']


def requested(path):
    """A check of this one file was asked for: its pair comes off the list (said so), and the hash of its files is kept if it is listed or
    being developed, so that it is not put back until they change. Files outside lib_root (scratch copies) are ignored. A relative path
    not found from the CarrySave root is looked for under lib_root, as the checks do (km_lib/sch/CELL.sch)."""
    on_disk = Path(path) if Path(path).exists() else LIB_ROOT / path
    key = key_of(on_disk)
    if key is None: return
    data = load()
    listed = data['do_not_check'].pop(key, None)
    if listed is None and key not in developing(): return
    data['checked'][key] = digest(key)
    save(data)
    if listed is not None: print(setTmplt(CFG['texts']['removed'], dict(key=key, list=CFG['list'])))


def set_listed(key, on, why):
    """Put a pair on the list (on) or take it off; taking it off counts as asking for its check (its hash is kept)."""
    data = load()
    if on:
        data['do_not_check'][key] = dict(since=time.strftime('%Y-%m-%d'), why=why)
        data['checked'].pop(key, None)
    else:
        data['do_not_check'].pop(key, None)
        data['checked'][key] = digest(key)
    save(data)


def all_keys():
    """Every pair of the libraries, by key, sorted: one for each name that has a .sch or a .sym."""
    keys = set()
    for lib in CFG['libraries']:
        for path in (LIB_ROOT / lib).rglob('*.sch'): keys.add(f'{lib}/{path.stem}')
        for path in (LIB_ROOT / lib).rglob('*.sym'): keys.add(f'{lib}/{path.stem}')
    return sorted(keys)


def pair_key(given):
    """The key of a pair given on the command line: LIBRARY/NAME as it is, or a .sch or .sym file (absolute, from the CarrySave root, or
    under lib_root) turned into its key."""
    if Path(given).suffix not in ('.sch', '.sym'): return given
    path = Path(given)
    if not path.exists(): path = LIB_ROOT / given
    return key_of(path)


def run(key):
    """One pair's state, nothing changed: its files, whether it is listed, its hash now and when its check was asked for, whether it is
    being developed, and so whether refresh would add it."""
    data = load()
    files = [str(p.relative_to(LIB_ROOT)) for p in files_of(key)]
    listed = key in data['do_not_check']
    now = digest(key)
    then = data['checked'].get(key)
    busy = key in developing()
    would_add = busy and not listed and then != now
    return files, listed, would_add


def main():
    """No argument: show the list. --add / --remove: keys (LIBRARY/NAME) or files. --refresh: add the pairs being developed."""
    ap = argparse.ArgumentParser(description='The do_not_check list of schematic and symbol pairs: docs/xsch_skip.md')
    ap.add_argument('--add', nargs='+', metavar='PAIR', help='put these pairs on the list: LIBRARY/NAME (km_tb_lib/TST_STR) or a file')
    ap.add_argument('--remove', nargs='+', metavar='PAIR', help='take these pairs off the list (as if their check were asked for)')
    ap.add_argument('--why', default=CFG['texts']['why_hand'], help='with --add: the reason written beside them')
    ap.add_argument('--refresh', action='store_true', help='add the pairs being developed (uncommitted in std28_lib)')
    ap.add_argument('--example', action='store_true', help="print every step for the YAML's example pair")
    ap.add_argument('--debug', action='store_true', help='then step through it in the debugger')
    ap.add_argument('--stops', default=','.join(CFG['example']['stops']), help='functions to stop in, separated by commas')
    a = ap.parse_args()
    if a.example or a.debug:
        key = CFG['example']['key']
        files, listed, would_add = run(key)
        sbs.show_example(__file__, run, key, CFG, dict(key=key), dict(listed=listed, would_add=would_add))
        if a.debug: sbs.debug(__file__, run, key, [s for s in a.stops.split(',') if s], CFG['texts']['debug_head'])
        return
    for on, given in ((True, a.add or []), (False, a.remove or [])):
        for pair in given:
            key = pair_key(pair)
            if not files_of(key):
                print(setTmplt(CFG['texts']['nopair'], dict(key=key)))
                continue
            set_listed(key, on, a.why)
            print(setTmplt(CFG['texts']['listed_on' if on else 'listed_off'], dict(key=key)))
    data = refresh() if a.refresh else load()
    print(setTmplt(CFG['texts']['show_head'], dict(n=len(data['do_not_check']), list=CFG['list'])))
    for key, entry in sorted(data['do_not_check'].items()):
        print(setTmplt(CFG['texts']['show_row'], dict(key=key, since=entry['since'], why=entry['why'])))


if __name__ == '__main__':
    main()
