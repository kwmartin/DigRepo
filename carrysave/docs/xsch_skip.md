# The do_not_check list: `lib/xsch_skip.py`

`lib/xsch_skip.py` keeps the **do_not_check list**: the schematic and symbol pairs of std28_lib that the checks leave alone, because they
are being drawn and are not ready to be judged (designer, 2026-12-20). The list is the file `lib/do_not_check.yaml` (committed in
CarrySave). A pair is a cell's schematic and symbol together, named LIBRARY/NAME: `km_tb_lib/TST_STR` stands for
`km_tb_lib/sch/TST_STR.sch` and `km_tb_lib/sym/TST_STR.sym`, whichever exist. The example throughout is `km_tb_lib/TST_STR`, which the
designer put on the list.

Contents: [How to run it](#how-to-run-it-and-how-to-step-through-it-in-the-debugger) · [1. In short](#1-in-short) ·
[2. What every subroutine does](#2-what-every-subroutine-does) · [3. On and off the list](#3-on-and-off-the-list) ·
[4. Which programs use it](#4-which-programs-use-it) · [5. Stepping through the example](#5-stepping-through-the-example-in-the-debugger) ·
[6. Words](#6-words) · [7. Line by line](#7-line-by-line)

## How to run it, and how to step through it in the debugger

From the CarrySave folder (`vy` is the project's Python; `docs/README.md` says how to get it):

| Command | What it does |
|---|---|
| `vy tools/do_not_check_ui.py` | **the simple way**: a window with a search box; tick a pair to put it on the list, untick to take it off (`docs/do_not_check_ui.md`) |
| `vy lib/xsch_skip.py` | shows the list |
| `vy lib/xsch_skip.py --add km_tb_lib/TST_STR --why "REASON"` | puts pairs on the list (keys, or files such as `km_tb_lib/sch/TST_STR.sch`) |
| `vy lib/xsch_skip.py --remove km_tb_lib/TST_STR` | takes pairs off |
| `vy lib/xsch_skip.py --refresh` | adds the pairs being developed now, and shows the list |
| `vy lib/xsch_skip.py --example` | the example's state, step by step, with the program's own values |
| `vy lib/xsch_skip.py --debug` | the same, then Python's debugger, stopped in `run` and at `files_of`, `digest`, `developing` |

In the debugger: `c` goes on to the next stop, `n` runs one line, `unt N` runs on to line N, `r` runs to the end of the subroutine,
`p NAME` prints a variable, `q` quits.

### Checking a cell you have been developing

From the CarrySave folder, with the files' paths under std28_lib (KM_ROM_DCDR20 as the example):

| Command | What it prints |
|---|---|
| `vy lib/xsch_items.py --check km_lib/sch/KM_ROM_DCDR20.sch` | the design rule check (`docs/procedures/xschem_drawing.md` item 13v, `docs/xsch_items.md` 4.4): a head line with the number of faults, then one `FAULT` line per fault with its place (loose wire ends also give the file line of the wire and the nearest instance pin; `FIX?` where `--fix` could put a stub back), then `warn` lines (not faults); exit status 1 if there is any fault. It must report 0 faults before the cell is committed or used by a bench |
| `vy lib/xsch_rate.py km_lib/sch/KM_ROM_DCDR20.sch km_lib/sym/KM_ROM_DCDR20.sym` | the rating (`docs/xsch_rate.md`): per file, the rating 0-10, then each rule's score 0-1 with its violations; the symbol's rules too (the design rule check reads only schematics) |
| `vy lib/xsch_rate.py --improve km_lib/sch/KM_ROM_DCDR20.sch` | the automatic changes that would raise the rating; nothing written (`--apply` writes them) |

Each command takes the cell off the do_not_check list first (`requested`, section 3) and says so: "do_not_check: km_lib/KM_ROM_DCDR20
taken off the list, since its check was asked for". If you then edit the cell again before committing it, the next check of a whole
library puts it back on. Results appear only on the screen; nothing is written except the list. After fixing, run the same command again.

## 1. In short

The checks (the design rule check of `lib/xsch_items.py` and the rating of `lib/xsch_rate.py`) judge every schematic and symbol of a
library. A cell that is half drawn fails them all the time, and fills the work list (`docs/schematic_worklist.md`) with faults that are
not faults yet. So such cells go on a list that the checks skip, and come off it when the designer asks for the first check.

| Event | What happens to the pair |
|---|---|
| A schematic or symbol is new or changed and not committed in std28_lib ("being developed") | put on the list by itself, at the next check of a whole library (`refresh`) |
| The designer ticks it in the window, or runs `--add` | put on the list |
| A check of one of its files is asked for (`vy lib/xsch_items.py --check FILE`, `vy lib/xsch_rate.py FILE`), or it is unticked, or `--remove` | taken off; the hash of its files is kept, so it is not put back while they stay the same |
| It changes again before it is committed | put back on the list by itself (it is being developed again) |
| A check of a whole library (`vy lib/xsch_items.py`, `vy lib/xsch_rate.py`, `--improve`, `--worklist`) | skipped while on the list; the work list names the pairs skipped |

Why "uncommitted" means "being developed": the designer commits a cell in std28_lib when it is ready; until then git reports it as new or
changed, which a program can see without being told. Why the hash: without it, asking for the first check of a cell that is still
uncommitted would take it off the list only until the next check of the library, which would put it straight back.

## 2. What every subroutine does

| Subroutine | Takes | Gives | What it does, and who uses it |
|---|---|---|---|
| `key_of` (line 21) | a file path | LIBRARY/NAME, or None | the pair a file belongs to; None outside std28_lib (scratch copies) |
| `files_of` (line 30) | a key | its files | the schematic and symbol that exist, in `sch/`, `sym/` or the library itself |
| `digest` (line 37) | a key | 12 hexadecimal digits | a hash of the pair's files: changes when a file changes |
| `load` (line 45) | | the list | reads `lib/do_not_check.yaml`: `do_not_check` (pairs listed, with date and reason) and `checked` (hash when the check was asked for) |
| `save` (line 53) | the list | | writes it, with an explanation at the top |
| `developing` (line 59) | | keys | the pairs with a new or changed, uncommitted file in std28_lib (`git status`) |
| `refresh` (line 70) | | the list | adds the pairs being developed, except those checked since their last change; called by every check of a whole library |
| `skipped` (line 90) | a path, the list | True or False | whether the file's pair is listed; used by the checks of whole libraries |
| `requested` (line 95) | a path | | a check of this file was asked for: its pair comes off the list; used by the checks of single files |
| `set_listed` (line 110) | a key, on or off, a reason | | puts a pair on the list or takes it off; used by the window and by `--add` / `--remove` |
| `all_keys` (line 122) | | keys | every pair of km_lib and km_tb_lib; used by the window |
| `pair_key` (line 131) | a key or a file | a key | what `--add` and `--remove` were given, as a key |
| `run` (line 140) | a key | files, listed, would_add | the example: one pair's state, nothing changed |
| `main` (line 153) | the command line | | the ways to run it |

## 3. On and off the list

**On by itself.** `refresh` asks git in std28_lib which files of km_lib and km_tb_lib are new or changed:
`git status --porcelain --untracked-files=all -- km_lib km_tb_lib`. On 2026-12-20 it gave

    M km_lib/sch/KM_ROMPPLN_8X20.sch
    ?? km_lib/sch/KM_ROM_DCDR20.sch
    ?? km_lib/sym/KM_ROM_DCDR20.sym

(`M`: changed; `??`: new). These are three files of two pairs, `km_lib/KM_ROMPPLN_8X20` and `km_lib/KM_ROM_DCDR20`, the cells the designer
is drawing. Neither was on the list or checked, so both were added with the reason "being developed (uncommitted in std28_lib)".

**Off.** Asking for a check of one file, e.g. `vy lib/xsch_rate.py km_lib/sch/KM_ROM_DCDR20.sch`, calls `requested` before the check: the
pair leaves the list and `checked` keeps the hash of its two files, say `4f0c...`. The next `refresh` still sees the files uncommitted,
but their hash equals the one kept, so the pair stays off. If the designer then edits the schematic, the hash changes and `refresh` puts the
pair back: it is being developed again, and needs another check asked for. Once committed, git no longer reports it and it stays off. Its hash is then dropped from `checked` by the next `refresh`, which keeps only the hashes of pairs still uncommitted.

**By hand.** The designer put `km_tb_lib/TST_STR` on the list on 2026-12-20 (it is committed, so `refresh` would never add it). The
window and `--add` / `--remove` call `set_listed`; unticking counts as asking for a check, so the hash is kept as above.

**What is not done.** A check of a file outside std28_lib (a scratch copy) changes nothing. A check of a committed cell that is not on the
list writes nothing, so `checked` holds only cells that were listed or being developed. `--improve --apply` refuses a listed file (it would
change a drawing that is not finished); it must be taken off first.

## 4. Which programs use it

| Program | Whole library | One file |
|---|---|---|
| `lib/xsch_items.py` (design rule check, `docs/xsch_items.md`) | `vy lib/xsch_items.py`: listed pairs skipped, their number printed | `--check FILE`, `--fix FILE`: `requested` first |
| `lib/xsch_rate.py` (rating, `docs/xsch_rate.md`) | `vy lib/xsch_rate.py`, `--improve`, `--worklist`: listed pairs skipped; the work list names them under each library | `vy lib/xsch_rate.py FILE`: `requested` first; `--improve FILE`: refused while listed; `--apply`: `requested` after |
| `tools/do_not_check_ui.py` (the window, `docs/do_not_check_ui.md`) | `refresh` when it opens | each tick: `set_listed` |

## 5. Stepping through the example in the debugger

`vy lib/xsch_skip.py --debug` stops in `run` at line 143. What `developing` finds depends on what is uncommitted in std28_lib when you
run it; the values below are those of 2026-12-20.

| Where | Type | You see |
|---|---|---|
| `run`, line 143 | `p key` | `'km_tb_lib/TST_STR'` |
| | `c` | stops in `files_of`, line 32 |
| `files_of`, line 32 | `unt 33` | line 34 |
| `files_of`, line 34 | `p lib, name, len(places)` | `('km_tb_lib', 'TST_STR', 6)`: six places looked at |
| | `c` | stops in `digest`, line 39 |
| | `c` | stops in `files_of` again, line 32: `digest` reads the files |
| | `c` | stops in `developing`, line 61 |
| `developing`, line 61 | `unt 66` | line 67 |
| `developing`, line 67 | `p sorted(keys)` | `['km_lib/KM_ROMPPLN_8X20', 'km_lib/KM_ROM_DCDR20']` |
| | `r`, `n`, `n` | back in `run`, line 150 |
| `run`, line 150 | `p files, listed, now, then, busy, would_add` | `(['km_tb_lib/sch/TST_STR.sch'], True, '66abcb5356ec', None, False, False)`: one file (it has no symbol); listed; never checked; not being developed; so `refresh` would not add it (it is listed already) |
| | `c` | the end |

The program's printed example:

<!-- output: --example -->
```
The do_not_check state of km_tb_lib/TST_STR, step by step:

run (line 140): the pair's state, nothing changed
     files = ['km_tb_lib/sch/TST_STR.sch']   its files under std28_lib
    listed =            1   on the list
       now = 7f0a7effee35   hash of its files now
      then =         None   hash when its check was asked for (None: never)
      busy =            0   being developed (uncommitted)
  would_add =            0   refresh would put it on the list

On the list: True; refresh would add it: False
```

## 6. Words

| Word | Meaning here |
|---|---|
| pair | a cell's schematic and symbol, named LIBRARY/NAME (`km_tb_lib/TST_STR`); either may be missing |
| key | that name, LIBRARY/NAME |
| do_not_check list | `lib/do_not_check.yaml`, part `do_not_check`: the pairs the checks of whole libraries skip |
| being developed | a file of the pair is new (untracked) or changed and not committed in std28_lib's git |
| check asked for | the check of one named file (`--check FILE`, `xsch_rate.py FILE`), or unticking in the window, or `--remove` |
| hash | a short fingerprint of the pair's files (the first 12 hexadecimal digits of SHA-1): any change of a file changes it |
| `checked` | the part of the list that keeps the hash of each pair whose check was asked for |
| untracked | a file git does not know yet (never committed) |
| porcelain | git's short, stable output format, one line per file, meant for programs |

## 7. Line by line

Every line that is not blank, with what it does.

### 7.1 Description at the top of the file

**1: `"""The do_not_check list (designer 2026-12-20): schematic and symbol pairs that the checks leave alone, kept in lib/do_not_check.yaml.`**

The description of the program: what the list is and where it is kept,

**3: `A pair being developed (a .sch or .sym untracked or changed and not committed in std28_lib's git) is put on the list by itself; asking`**

how a pair gets on it by itself (being developed: not yet committed in std28_lib),

**4: `for a check of one of its files takes it off. The checks of whole libraries (vy lib/xsch_items.py, vy lib/xsch_rate.py, its --improve and`**

how it comes off (a check asked for), and which checks skip it:

**5: `--worklist) skip every pair on the list. vy tools/do_not_check_ui.py moves pairs on and off it in a window. Explained in docs/xsch_skip.md."""`**

every check of a whole library; the window that changes it; this document.

### 7.2 Imports and settings

**6: `import argparse, hashlib, subprocess, sys, time`**

Standard modules: the command line, the hash of a file, running git, the module search path, the date.

**7: `from pathlib import Path`**

File paths.

**8: `from string import Template`**

`string.Template`, for the texts of the YAML file.

**10: `import yaml`**

YAML files: the settings and the list itself.

**12: `sys.path.insert(0, str(Path.cwd() / 'lib'))`**

The project's `lib/` folder is searched for modules (the program is run from the CarrySave root).

**13: `from copy_folders import load_cfg`**

`load_cfg` reads a settings file; in a clone of DigRepo it also replaces the designer's folders by the clone's (`docs/copy_folders.md`).

**14: `import step_by_step as sbs`**

`step_by_step`: the printed example and the debugger (`docs/step_by_step.md`).

**16: `CFG = load_cfg(Path(__file__).with_suffix('.yaml'))`**

The settings, from `lib/xsch_skip.yaml` beside the program.

**17: `setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)`**

`setTmplt`: fills a template's `$name` from a dictionary.

**18: `LIB_ROOT = Path(CFG['lib_root'])`**

The folder of the libraries, std28_lib.

### 7.3 A pair and its files

#### `key_of` (line 21)

**21: `def key_of(path):`**

The key of a file's pair.

**22: `    """The pair's key, LIBRARY/NAME, of a file under lib_root (km_tb_lib/sch/TST_STR.sch gives km_tb_lib/TST_STR); None outside it."""`**

Its description: LIBRARY/NAME, the library and the file name without `.sch` or `.sym`; None for a file outside std28_lib.

**23: `    full = Path(path).resolve()`**

The file's full path, with links followed (so a path given as `km_lib/../km_lib/sch/X.sch` gives the same key);

**24: `    root = LIB_ROOT.resolve()`**

std28_lib's full path, the same way.

**25: `    if root not in full.parents: return None`**

Not inside std28_lib (a scratch copy, for instance): no key.

**26: `    lib = full.relative_to(root).parts[0]`**

The library: the first folder below std28_lib (`km_tb_lib` for `km_tb_lib/sch/TST_STR.sch`);

**27: `    return f'{lib}/{full.stem}'`**

the key: library, `/`, the name (`km_tb_lib/TST_STR`). The schematic and the symbol of a cell have the same key: they are one pair.

#### `files_of` (line 30)

**30: `def files_of(key):`**

The files of a pair.

**31: `    """The pair's files that exist: LIBRARY/sch/NAME.sch and LIBRARY/sym/NAME.sym, or either in LIBRARY itself."""`**

Its description: the schematic and symbol that exist, in the usual folders or in the library itself.

**32: `    lib, name = key.split('/')`**

The library and the name, from the key.

**33: `    places = [LIB_ROOT / lib / sub / (name + ext) for sub in CFG['subfolders'] for ext in ('.sch', '.sym')]`**

The six places a pair's files can be: `sch/`, `sym/` and the library itself (`subfolders`), each with `.sch` and `.sym`.

**34: `    return [p for p in places if p.is_file()]`**

Those that exist. km_tb_lib has a few benches in the library itself (`TST_HADDRC_BU.sch`), hence the third place.

#### `digest` (line 37)

**37: `def digest(key):`**

A short hash of a pair's files.

**38: `    """A short hash of the pair's files: tells whether they changed since its check was requested."""`**

Its description: it tells whether the files changed after the pair's check was asked for.

**39: `    h = hashlib.sha1()`**

SHA-1, a standard hash: any change of a file gives a different value.

**40: `    for path in files_of(key):`**

Each file of the pair

**41: `        h.update(path.read_bytes())`**

is added to the hash, byte for byte.

**42: `    return h.hexdigest()[:12]`**

The first 12 hexadecimal digits: enough to tell versions of one file apart.

### 7.4 The list file

#### `load` (line 45)

**45: `def load():`**

Reads the list.

**46: `    """The list: {'do_not_check': {key: {since, why}}, 'checked': {key: hash of its files when its check was requested}}."""`**

Its description: two parts, the pairs on the list (with the date and the reason) and the pairs whose check was asked for (with the hash of their files then).

**47: `    path = Path(CFG['list'])`**

The list's file, `lib/do_not_check.yaml`;

**48: `    data = yaml.safe_load(path.read_text()) if path.exists() else None`**

read if it exists;

**49: `    data = data or {}`**

an empty file counts as an empty list;

**50: `    return {'do_not_check': data.get('do_not_check') or {}, 'checked': data.get('checked') or {}}`**

both parts, empty if missing.

#### `save` (line 53)

**53: `def save(data):`**

Writes the list.

**54: `    """Write the list, with its explanation at the top."""`**

Its description.

**55: `    head = setTmplt(CFG['texts']['list_head'], dict(date=time.strftime('%Y-%m-%d')))`**

The explanation at the top of the file (`list_head`: what the parts mean, and the two ways to change it), with today's date;

**56: `    Path(CFG['list']).write_text(head + yaml.safe_dump(data, sort_keys=True))`**

then the two parts, sorted by key, so that a change shows as a small difference in git.

### 7.5 Being developed

#### `developing` (line 59)

**59: `def developing():`**

The pairs being developed.

**60: `    """The keys of the pairs being developed: a .sch or .sym of the libraries untracked, or changed and not committed, in std28_lib."""`**

Its description: a schematic or symbol of the libraries that git in std28_lib reports as new (untracked) or changed and not committed.

**61: `    cmd = ['git', 'status', '--porcelain', '--untracked-files=all', '--', *CFG['libraries']]`**

The git command: `git status --porcelain` gives one short line per file; `--untracked-files=all` names each new file, not only its new folder; only the libraries of the YAML (km_lib, km_tb_lib).

**62: `    out = subprocess.run(cmd, cwd=LIB_ROOT, capture_output=True, text=True).stdout`**

Run in std28_lib; its output.

**63: `    keys = set()`**

The keys found.

**64: `    for line in out.splitlines():`**

For each line of the output (e.g. `?? km_lib/sch/KM_ROM_DCDR20.sch`):

**65: `        name = line[3:].split(' -> ')[-1].strip('"')`**

the file name after the two status letters and the space; for a renamed file the new name after ` -> `; quotes removed;

**66: `        if Path(name).suffix in ('.sch', '.sym'): keys.add(key_of(LIB_ROOT / name))`**

a schematic or symbol: its key.

**67: `    return keys`**

The keys; a cell whose schematic and symbol both changed counts once.

### 7.6 On and off the list

#### `refresh` (line 70)

**70: `def refresh():`**

Brings the list up to date.

**71: `    """The list brought up to date, and returned: each pair being developed is added, unless its check was requested and its files have`**

Its description: each pair being developed is added,

**72: `    not changed since. The hash of a pair no longer being developed (committed) is dropped: it is not needed any more. Called at the start`**

unless its check was asked for and its files have not changed since; the hash of a committed pair is dropped,

**73: `    of every check of a whole library."""`**

since it is not needed any more; every check of a whole library calls it first.

**74: `    data = load()`**

The list.

**75: `    added = []`**

The pairs added now.

**76: `    busy = developing()`**

The pairs being developed (`developing`).

**77: `    stale = [key for key in data['checked'] if key not in busy]`**

The hashes kept for pairs that are not being developed any more (committed since): without this, `checked` would keep one entry for every cell ever changed by `--improve --apply` (268 on 2026-12-20);

**78: `    for key in stale: del data['checked'][key]`**

they are dropped.

**79: `    for key in sorted(busy):`**

For each pair being developed:

**80: `        if key in data['do_not_check']: continue`**

on the list already: nothing to do;

**81: `        if data['checked'].get(key) == digest(key): continue`**

its check was asked for and its files are as they were then: not added again (otherwise asking for a check of an uncommitted cell would not keep it off);

**82: `        data['do_not_check'][key] = dict(since=time.strftime('%Y-%m-%d'), why=CFG['texts']['why_auto'])`**

otherwise it goes on the list, with today's date and the reason "being developed (uncommitted in std28_lib)";

**83: `        added.append(key)`**

and is counted.

**84: `    if added or stale: save(data)`**

If anything was added or dropped, the list is written.

**85: `    if added:`**

If any pair was added,

**86: `        print(setTmplt(CFG['texts']['added'], dict(n=len(added), keys=', '.join(added), list=CFG['list'])))`**

they are named on the screen.

**87: `    return data`**

The list, for the caller to test files against.

#### `skipped` (line 90)

**90: `def skipped(path, data):`**

Whether a file is to be skipped.

**91: `    """True if the file's pair is on the list (data from refresh or load)."""`**

Its description.

**92: `    return key_of(path) in data['do_not_check']`**

Its pair is on the list.

#### `requested` (line 95)

**95: `def requested(path):`**

A check of one file was asked for.

**96: `    """A check of this one file was asked for: its pair comes off the list (said so), and the hash of its files is kept if it is listed or`**

Its description: its pair comes off the list, and the hash of its files is kept if it was listed or is being developed,

**97: `    being developed, so that it is not put back until they change. Files outside lib_root (scratch copies) are ignored. A relative path`**

so `refresh` does not put it back until the files change; files outside std28_lib are ignored;

**98: `    not found from the CarrySave root is looked for under lib_root, as the checks do (km_lib/sch/CELL.sch)."""`**

a path relative to std28_lib (`km_lib/sch/CELL.sch`) counts as the checks count it.

**99: `    on_disk = Path(path) if Path(path).exists() else LIB_ROOT / path`**

The file on disk: as given if it exists from the CarrySave root, otherwise under std28_lib (as `check_file` and `xsch_rate.py` look for it; before 2026-12-20 a relative path given to `--check` left the pair on the list).

**100: `    key = key_of(on_disk)`**

The file's pair;

**101: `    if key is None: return`**

outside std28_lib: nothing to do.

**102: `    data = load()`**

The list;

**103: `    listed = data['do_not_check'].pop(key, None)`**

the pair taken off it (None if it was not on it).

**104: `    if listed is None and key not in developing(): return`**

Not listed and not being developed (a committed cell): nothing is written, so the list does not fill with every cell ever checked.

**105: `    data['checked'][key] = digest(key)`**

The hash of its files now is kept,

**106: `    save(data)`**

the list written,

**107: `    if listed is not None: print(setTmplt(CFG['texts']['removed'], dict(key=key, list=CFG['list'])))`**

and, if it was on the list, the screen says it was taken off.

#### `set_listed` (line 110)

**110: `def set_listed(key, on, why):`**

Puts a pair on the list or takes it off, by hand (the window, or `--add` / `--remove`).

**111: `    """Put a pair on the list (on) or take it off; taking it off counts as asking for its check (its hash is kept)."""`**

Its description.

**112: `    data = load()`**

The list.

**113: `    if on:`**

On:

**114: `        data['do_not_check'][key] = dict(since=time.strftime('%Y-%m-%d'), why=why)`**

the pair is listed with today's date and the reason given;

**115: `        data['checked'].pop(key, None)`**

an earlier hash is forgotten.

**116: `    else:`**

Off:

**117: `        data['do_not_check'].pop(key, None)`**

the pair leaves the list,

**118: `        data['checked'][key] = digest(key)`**

and the hash of its files is kept, as for a check asked for: it stays off while the files are unchanged.

**119: `    save(data)`**

The list is written.

### 7.7 The window's and the command line's helpers

#### `all_keys` (line 122)

**122: `def all_keys():`**

Every pair of the libraries, for the window.

**123: `    """Every pair of the libraries, by key, sorted: one for each name that has a .sch or a .sym."""`**

Its description.

**124: `    keys = set()`**

The keys found.

**125: `    for lib in CFG['libraries']:`**

For each library (km_lib, km_tb_lib):

**126: `        for path in (LIB_ROOT / lib).rglob('*.sch'): keys.add(f'{lib}/{path.stem}')`**

each schematic, anywhere below it, gives a key;

**127: `        for path in (LIB_ROOT / lib).rglob('*.sym'): keys.add(f'{lib}/{path.stem}')`**

each symbol too (a cell with both gives one key).

**128: `    return sorted(keys)`**

Sorted.

#### `pair_key` (line 131)

**131: `def pair_key(given):`**

The key of a pair named on the command line.

**132: `    """The key of a pair given on the command line: LIBRARY/NAME as it is, or a .sch or .sym file (absolute, from the CarrySave root, or`**

Its description: a key as it is,

**133: `    under lib_root) turned into its key."""`**

or a file turned into its key.

**134: `    if Path(given).suffix not in ('.sch', '.sym'): return given`**

Not a `.sch` or `.sym` file: taken as a key (`km_tb_lib/TST_STR`).

**135: `    path = Path(given)`**

A file:

**136: `    if not path.exists(): path = LIB_ROOT / given`**

not found from the CarrySave root: looked for under std28_lib (`km_tb_lib/sch/TST_STR.sch`);

**137: `    return key_of(path)`**

its key.

### 7.8 The example

#### `run` (line 140)

**140: `def run(key):`**

The example: one pair's state.

**141: `    """One pair's state, nothing changed: its files, whether it is listed, its hash now and when its check was asked for, whether it is`**

Its description: what the other subroutines say about it,

**142: `    being developed, and so whether refresh would add it."""`**

and so whether `refresh` would add it; nothing is changed.

**143: `    data = load()`**

The list.

**144: `    files = [str(p.relative_to(LIB_ROOT)) for p in files_of(key)]`**

The pair's files, from std28_lib (`files_of`).

**145: `    listed = key in data['do_not_check']`**

Whether it is on the list.

**146: `    now = digest(key)`**

The hash of its files now (`digest`);

**147: `    then = data['checked'].get(key)`**

the hash kept when its check was asked for (None: never).

**148: `    busy = key in developing()`**

Whether it is being developed (`developing`).

**149: `    would_add = busy and not listed and then != now`**

`refresh` would add it if it is being developed, not listed, and not checked in its present state (the test of lines 80 and 81).

**150: `    return files, listed, would_add`**

The three results the example ends with.

### 7.9 The program

#### `main` (line 153)

**153: `def main():`**

The program.

**154: `    """No argument: show the list. --add / --remove: keys (LIBRARY/NAME) or files. --refresh: add the pairs being developed."""`**

Its description: the ways to run it.

**155: `    ap = argparse.ArgumentParser(description='The do_not_check list of schematic and symbol pairs: docs/xsch_skip.md')`**

The command line;

**156: `    ap.add_argument('--add', nargs='+', metavar='PAIR', help='put these pairs on the list: LIBRARY/NAME (km_tb_lib/TST_STR) or a file')`**

`--add`: pairs to put on the list, as keys or files;

**157: `    ap.add_argument('--remove', nargs='+', metavar='PAIR', help='take these pairs off the list (as if their check were asked for)')`**

`--remove`: pairs to take off;

**158: `    ap.add_argument('--why', default=CFG['texts']['why_hand'], help='with --add: the reason written beside them')`**

`--why`: the reason written beside the pairs added;

**159: `    ap.add_argument('--refresh', action='store_true', help='add the pairs being developed (uncommitted in std28_lib)')`**

`--refresh`: add the pairs being developed now (every check of a library does this anyway);

**160: `    ap.add_argument('--example', action='store_true', help="print every step for the YAML's example pair")`**

`--example`: the example, step by step;

**161: `    ap.add_argument('--debug', action='store_true', help='then step through it in the debugger')`**

`--debug`: then the debugger;

**162: `    ap.add_argument('--stops', default=','.join(CFG['example']['stops']), help='functions to stop in, separated by commas')`**

`--stops`: where the debugger stops (from the YAML: `run`, `files_of`, `digest`, `developing`).

**163: `    a = ap.parse_args()`**

Read.

**164: `    if a.example or a.debug:`**

The example asked for:

**165: `        key = CFG['example']['key']`**

its pair, from the YAML (`km_tb_lib/TST_STR`);

**166: `        files, listed, would_add = run(key)`**

its state (`run`);

**167: `        sbs.show_example(__file__, run, key, CFG, dict(key=key), dict(listed=listed, would_add=would_add))`**

every step printed (`show_example`);

**168: `        if a.debug: sbs.debug(__file__, run, key, [s for s in a.stops.split(',') if s], CFG['texts']['debug_head'])`**

with `--debug`, the same in the debugger.

**169: `        return`**

Done.

**170: `    for on, given in ((True, a.add or []), (False, a.remove or [])):`**

The pairs to add, then those to remove:

**171: `        for pair in given:`**

each one given

**172: `            key = pair_key(pair)`**

turned into a key (`pair_key`);

**173: `            if not files_of(key):`**

with no file: said so,

**174: `                print(setTmplt(CFG['texts']['nopair'], dict(key=key)))`**

and skipped.

**175: `                continue`**

(continued)

**176: `            set_listed(key, on, a.why)`**

Put on or taken off (`set_listed`),

**177: `            print(setTmplt(CFG['texts']['listed_on' if on else 'listed_off'], dict(key=key)))`**

and said so.

**178: `    data = refresh() if a.refresh else load()`**

The list, brought up to date first with `--refresh`;

**179: `    print(setTmplt(CFG['texts']['show_head'], dict(n=len(data['do_not_check']), list=CFG['list'])))`**

shown: how many pairs,

**180: `    for key, entry in sorted(data['do_not_check'].items()):`**

then each,

**181: `        print(setTmplt(CFG['texts']['show_row'], dict(key=key, since=entry['since'], why=entry['why'])))`**

with the date it was listed and why.

**184: `if __name__ == '__main__':`**

Run as a program (not imported): `main`.

**185: `    main()`**

(continued)
