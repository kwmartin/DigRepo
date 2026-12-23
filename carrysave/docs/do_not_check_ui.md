# The do_not_check list in a window: `tools/do_not_check_ui.py`

`tools/do_not_check_ui.py` opens a window for moving schematic and symbol pairs on and off the **do_not_check list**, the list of pairs
the checks leave alone while they are being drawn (`docs/xsch_skip.md`; the list is `lib/do_not_check.yaml`). The window has a search box,
and below it every pair of km_lib and km_tb_lib with a tick box: ticked = on the list. A change is saved the moment it is made. The example
throughout is the search `cntr8g`.

Contents: [How to run it](#how-to-run-it-and-how-to-step-through-it-in-the-debugger) · [1. In short](#1-in-short) ·
[2. What every subroutine does](#2-what-every-subroutine-does) · [3. The fuzzy search](#3-the-fuzzy-search) ·
[4. Stepping through the example](#4-stepping-through-the-example-in-the-debugger) · [5. Words](#5-words) · [6. Line by line](#6-line-by-line)

## How to run it, and how to step through it in the debugger

From `/home/Dropbox/programming/Python/CarrySave` (`vy` = the project's Python, `/home/Dropbox/programming/Python/lib/venv312/bin/python3`):

| Command | What it does |
|---|---|
| `vy tools/do_not_check_ui.py` | opens the window |
| `vy tools/do_not_check_ui.py --example` | the fuzzy search for `cntr8g`, step by step, with the program's own values |
| `vy tools/do_not_check_ui.py --debug` | the same, then Python's debugger, stopped in `run` and at `fuzzy` |

In the window:

| Do | What happens |
|---|---|
| type letters of a name, e.g. `rom20` | only the pairs whose name holds those letters in that order are shown, the closest first |
| click a tick box | the pair goes on the list (ticked) or comes off it (unticked); saved at once; the status line says so |
| Return in the search box, then Space | ticks or unticks the first pair shown, without the mouse; the arrow keys choose another |
| tick "show only pairs on the list" | shows only the listed pairs, e.g. to see what is not being checked |

Each row shows the key, the files the pair has (`sch/sym`, `sch` or `sym`) and, if listed, since when and why. Unticking a pair counts
as asking for its check: it stays off the list while its files are unchanged (`docs/xsch_skip.md` section 3).

In the debugger: `c` goes on to the next stop, `n` runs one line, `unt N` runs on to line N, `r` runs to the end of the subroutine,
`p NAME` prints a variable, `q` quits.

## 1. In short

| Step | What happens | The example |
|---|---|---|
| 1 | The window opens: every pair (`xs.all_keys`), the list brought up to date (`xs.refresh`) | 1,657 pairs, 3 on the list (2026-12-20) |
| 2 | Each letter typed scores every name (`fuzzy`) and shows those that match, best first (`fill`) | `cntr8g`: CNTR8G 30.94, TST_CNTR8G 25.90 |
| 3 | A tick or untick writes the list (`changed`, `xs.set_listed`) | ticking `km_tb_lib/TST_STR` lists it |

## 2. What every subroutine does

| Subroutine | Takes | Gives | What it does |
|---|---|---|---|
| `fuzzy` (line 21) | what was typed, a name | a score, or None | whether the letters appear in the name in order, and how closely (section 3) |
| `Dialog` (line 40) | | | the window |
| `Dialog.__init__` (line 43) | | | builds it: reads the pairs and the list, makes the search box, tick box, list and status line, and connects them |
| `Dialog.fill` (line 64) | | | shows the pairs that match the search, best first, each ticked if listed; runs at each letter typed |
| `Dialog.to_list` (line 88) | | | Return in the search box: the first pair is chosen, so Space ticks it |
| `Dialog.changed` (line 93) | the item ticked | | puts its pair on the list or takes it off, saves, updates the row and the status line |
| `run` (line 108) | what was typed | the ranking | the example: the YAML's names scored, without the window |
| `main` (line 117) | the command line | | the window, or the example |

## 3. The fuzzy search

A plain search finds names that contain what was typed as it is: `cntr8g` finds `CNTR8G` but `cnt8g` finds nothing. A **fuzzy** search,
as in editors' "go to file" boxes, asks only that the letters appear in the name in the same order, with anything between them; so a few
letters remembered from a name are enough. Many names then match, so they are ranked: letters side by side, a match at the start of the
name and the whole query appearing as it is score more; shorter names come first among equals.

The score (`fuzzy`): for each letter of the query, found at the first place after the previous one: 1 point, or 3 if it is right after
the previous letter; 5 more if it is the name's first letter; at the end 10 more if the whole query appears in the name, then less 0.01
per letter of the name. The example, by hand:

| Name | Where the letters c n t r 8 g are found | Points | Score |
|---|---|---|---|
| CNTR8G | 0 1 2 3 4 5 | c: 1 + 5 (start); n t r 8 g: 3 each = 15; whole: 10 | 31 - 6 x 0.01 = 30.94 |
| TST_CNTR8G | 4 5 6 7 8 9 | c: 1; n t r 8 g: 3 each = 15; whole: 10 | 26 - 10 x 0.01 = 25.90 |
| KM_CNTR4G | c n t r at 3 4 5 6; no 8 after them | | None: not shown |

Why this rule and not a library: the rule is eleven lines, needs no package outside the venv, and ranks the way a name is remembered
(the start of a name, letters in runs). Well-known alternatives (edit distance, as in `difflib`) also match names with letters missing or
swapped, which here shows many wrong cells.

## 4. Stepping through the example in the debugger

`vy tools/do_not_check_ui.py --debug` stops in `run` at line 110.

| Where | Type | You see |
|---|---|---|
| `run`, line 110 | `c` | stops in `fuzzy`, line 25 |
| `fuzzy`, line 25 | `p query, name` | `('cntr8g', 'CNTR8G')` |
| | `unt 37` | line 37, the last |
| `fuzzy`, line 37 | `p score, last, pos` | `(31.0, 5, 6)`: 31 points; the last letter at place 5; 31 - 6 x 0.01 = 30.94 is returned |
| | `c` | stops in `fuzzy` again: `TST_CNTR8G` |
| | `unt 37`, then `p score` | `26.0`: 26 - 10 x 0.01 = 25.90 is returned |
| | `c` | stops in `fuzzy` again: `KM_CNTR4G` |
| | `r` | `--Return--` ... `->None`: no 8 after `cntr`, so no match |
| | `c` | the end |

The program's printed example:

<!-- output: --example -->
```
The fuzzy search for cntr8g, step by step:

fuzzy (line 21): cntr8g against CNTR8G
         n =       cntr8g   the name, in small letters
     score =           31   the score before the length term (less 0.01 per letter of the name)
      last =            5   where the last letter matched

fuzzy (line 21): cntr8g against TST_CNTR8G
         n =   tst_cntr8g   the name, in small letters
     score =           26   the score before the length term (less 0.01 per letter of the name)
      last =            9   where the last letter matched

Ranked: [(30.94, 'CNTR8G'), (25.9, 'TST_CNTR8G')]
```

## 5. Words

| Word | Meaning here |
|---|---|
| pair, key, do_not_check list | as in `docs/xsch_skip.md` section 6: a cell's schematic and symbol; its name LIBRARY/NAME; the pairs not checked |
| fuzzy search | finding names that hold the typed letters in order, not necessarily side by side, and ranking them (section 3) |
| Qt, PyQt6 | the window library and its Python binding (in the project's venv) |
| signal, `connect` | Qt's way of running a subroutine when something happens (a letter typed, a box ticked) |
| `blockSignals` | stops those signals for a moment, so that the program's own ticks are not taken for the designer's |

## 6. Line by line

Every line that is not blank, with what it does.

### 6.1 Description at the top of the file

**1: `"""The do_not_check list in a window (designer 2026-12-20): a search box over every schematic and symbol pair of the libraries, and a tick`**

The description of the program: a window with a search box and a tick box on each pair;

**2: `box on each; a tick puts the pair on the list (lib/do_not_check.yaml), no tick takes it off. Every change is saved at once.`**

a tick puts the pair on the do_not_check list, no tick takes it off; saved at once.

**4: `The search is fuzzy: the letters typed must appear in the name in that order, not necessarily side by side (cntr8g finds CNTR8G and`**

The search: the letters typed, in order, but not necessarily side by side;

**5: `TST_CNTR8G); names where they are side by side, or at the start, come first. Run from the CarrySave root: vy tools/do_not_check_ui.py.`**

the closest matches first; how to run it.

**6: `Explained in docs/do_not_check_ui.md; the list itself in docs/xsch_skip.md."""`**

This document, and the one for the list.

### 6.2 Imports and settings

**7: `import argparse, sys`**

Standard modules: the command line, the module search path.

**8: `from pathlib import Path`**

File paths.

**9: `from string import Template`**

`string.Template`, for the texts of the YAML file.

**11: `sys.path.insert(0, str(Path.cwd() / 'lib'))`**

The project's `lib/` folder is searched for modules.

**12: `import step_by_step as sbs`**

`step_by_step`: the printed example and the debugger.

**13: `import xsch_skip as xs`**

The list itself (`lib/xsch_skip.py`, `docs/xsch_skip.md`).

**14: `from PyQt6.QtCore import Qt`**

Qt's constants (tick states, item roles). Qt is the window library; PyQt6 is its Python binding, in the project's venv.

**15: `from PyQt6.QtWidgets import QApplication, QCheckBox, QLabel, QLineEdit, QListWidget, QListWidgetItem, QVBoxLayout, QWidget`**

The parts of the window: the application, a tick box, a text line, a text box, a list and its items, a column layout, a window.

**17: `setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)`**

`setTmplt`: fills a template's `$name` from a dictionary.

**18: `UI = xs.CFG['ui']`**

The window's settings and texts: the `ui:` part of `lib/xsch_skip.yaml`.

### 6.3 The fuzzy search

#### `fuzzy` (line 21)

**21: `def fuzzy(query, name):`**

How well a name matches what was typed.

**22: `    """How well name matches what was typed: None if the letters of query do not all appear in name in that order (case ignored).`**

Its description: None if the letters do not all appear in the name in that order;

**23: `    Otherwise a score: 1 for each letter, 3 if it follows the one before directly, 5 more if the match starts the name, 10 more if query`**

otherwise a score: a point per letter, three if it directly follows the one before, five more for a match at the start of the name, ten more

**24: `    appears whole; less a hundredth per letter of the name, so shorter names come first among equals."""`**

if the whole query appears as it is; less a hundredth per letter of the name.

**25: `    q = query.lower()`**

The query in small letters (case does not matter);

**26: `    n = name.lower()`**

the name too.

**27: `    if not q: return 0.0`**

Nothing typed: every name matches equally (0), so the window shows every pair.

**28: `    score, pos, last = 0.0, 0, -2`**

The score so far, where to look for the next letter, and where the last letter was found (-2: none yet, so the first letter never counts as following one).

**29: `    for ch in q:`**

For each letter typed:

**30: `        at = n.find(ch, pos)`**

its first place in the name at or after `pos`;

**31: `        if at < 0: return None`**

not there: the name does not match.

**32: `        score += 3 if at == last + 1 else 1`**

3 points if it is right after the last letter found (letters side by side), else 1;

**33: `        if at == 0: score += 5`**

5 more if it is the name's first letter (`cntr` should find `CNTR8G` before `TST_CNTR8G`);

**34: `        last = at`**

where it was found;

**35: `        pos = at + 1`**

the next letter is looked for after it.

**36: `    if q in n: score += 10`**

10 more if the query appears whole in the name.

**37: `    return score - len(n) / 100`**

Less 0.01 per letter of the name: of two equal matches the shorter name comes first.

### 6.4 The window

#### `Dialog` (line 40)

**40: `class Dialog(QWidget):`**

The window.

**41: `    """The window: the search box, the tick box "show only pairs on the list", the list of pairs, and a status line."""`**

Its description.

#### `Dialog.__init__` (line 43)

**43: `    def __init__(self):`**

Builds it.

**44: `        super().__init__()`**

As every Qt window.

**45: `        self.setWindowTitle(UI['title'])`**

Its title, from the YAML.

**46: `        self.resize(720, 640)`**

Its size: 720 by 640 pixels.

**47: `        self.keys = xs.all_keys()`**

Every pair of the libraries (`xs.all_keys`), about 1,660.

**48: `        self.files = {k: '/'.join(sorted(p.suffix[1:] for p in xs.files_of(k))) for k in self.keys}`**

For each pair, which files it has, as `sch/sym`, `sch` or `sym`, shown beside its name.

**49: `        self.data = xs.refresh()`**

The list, brought up to date first (`xs.refresh`), so pairs being developed are ticked when the window opens.

**50: `        self.search = QLineEdit()`**

The search box,

**51: `        self.search.setPlaceholderText(UI['search'])`**

with a hint in grey while empty.

**52: `        self.only = QCheckBox(UI['only'])`**

The tick box "show only pairs on the list".

**53: `        self.items = QListWidget()`**

The list of pairs.

**54: `        self.status = QLabel()`**

The status line at the bottom,

**55: `        self.status.setWordWrap(True)`**

wrapped if long.

**56: `        layout = QVBoxLayout(self)`**

The four in a column:

**57: `        for widget in (self.search, self.only, self.items, self.status): layout.addWidget(widget)`**

search box, tick box, list, status line.

**58: `        self.search.textChanged.connect(self.fill)`**

Typing in the search box shows the list again (`fill`);

**59: `        self.search.returnPressed.connect(self.to_list)`**

Return in it goes to the list (`to_list`);

**60: `        self.only.toggled.connect(self.fill)`**

the tick box shows the list again;

**61: `        self.items.itemChanged.connect(self.changed)`**

ticking or unticking a pair saves the list (`changed`).

**62: `        self.fill()`**

The list shown for the first time.

#### `Dialog.fill` (line 64)

**64: `    def fill(self):`**

Shows the pairs.

**65: `        """Show the pairs that match the search, best first; those on the list first among equals; each ticked if it is on the list."""`**

Its description.

**66: `        query = self.search.text().strip()`**

What was typed, without spaces at the ends;

**67: `        listed = self.data['do_not_check']`**

the pairs on the list.

**68: `        ranked = []`**

The pairs to show.

**69: `        for key in self.keys:`**

For each pair:

**70: `            score = fuzzy(query, key.split('/')[1])`**

its name (without the library) scored against what was typed (`fuzzy`);

**71: `            if score is None: continue`**

no match: not shown;

**72: `            if self.only.isChecked() and key not in listed: continue`**

"show only pairs on the list" ticked and this one not listed: not shown;

**73: `            ranked.append((-score, key not in listed, key))`**

otherwise kept with what it is sorted by: the score, highest first (hence the minus), then listed before not listed, then the key.

**74: `        ranked.sort()`**

Sorted.

**75: `        self.items.blockSignals(True)`**

While the list is filled, ticking an item must not count as the designer's tick:

**76: `        self.items.clear()`**

the old items removed.

**77: `        for _, _, key in ranked:`**

For each pair to show:

**78: `            entry = listed.get(key)`**

its entry on the list (None if not listed);

**79: `            since = setTmplt(UI['since'], entry) if entry else ''`**

if listed, "on the list since DATE: REASON";

**80: `            item = QListWidgetItem(setTmplt(UI['row'], dict(key=key, files=self.files[key], since=since)))`**

the item's text: key, files and that note;

**81: `            item.setData(Qt.ItemDataRole.UserRole, key)`**

the key kept in the item, for `changed`;

**82: `            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)`**

the item gets a tick box;

**83: `            item.setCheckState(Qt.CheckState.Checked if entry else Qt.CheckState.Unchecked)`**

ticked if the pair is listed;

**84: `            self.items.addItem(item)`**

and shown.

**85: `        self.items.blockSignals(False)`**

Ticks count again.

**86: `        self.status.setText(setTmplt(UI['status'], dict(shown=len(ranked), total=len(self.keys), listed=len(listed))))`**

The status line: how many pairs shown, of how many, and how many listed; and the keys to use.

#### `Dialog.to_list` (line 88)

**88: `    def to_list(self):`**

Return in the search box.

**89: `        """Return in the search box: go to the first pair shown, so that Space ticks it."""`**

Its description.

**90: `        self.items.setFocus()`**

The list gets the keyboard;

**91: `        self.items.setCurrentRow(0)`**

its first item is chosen; Space then ticks or unticks it (Qt's own key for a tick box).

#### `Dialog.changed` (line 93)

**93: `    def changed(self, item):`**

A tick changed.

**94: `        """A tick changed: put the pair on the list or take it off, save, and say so."""`**

Its description.

**95: `        key = item.data(Qt.ItemDataRole.UserRole)`**

The pair's key, kept in the item;

**96: `        on = item.checkState() == Qt.CheckState.Checked`**

ticked or not;

**97: `        xs.set_listed(key, on, UI['why'])`**

put on the list or taken off (`xs.set_listed`); saved at once;

**98: `        self.data = xs.load()`**

the list read again.

**99: `        entry = self.data['do_not_check'].get(key)`**

Its entry now (None if taken off);

**100: `        since = setTmplt(UI['since'], entry) if entry else ''`**

the note beside the name,

**101: `        self.items.blockSignals(True)`**

(changing the text is not a tick)

**102: `        item.setText(setTmplt(UI['row'], dict(key=key, files=self.files[key], since=since)))`**

the item's text brought up to date,

**103: `        self.items.blockSignals(False)`**

ticks count again.

**104: `        what = UI['put_on'] if on else UI['taken_off']`**

"put on the list" or "taken off the list",

**105: `        self.status.setText(setTmplt(UI['saved'], dict(key=key, what=what)))`**

said in the status line.

### 6.5 The example

#### `run` (line 108)

**108: `def run(query):`**

The example: the fuzzy search without the window.

**109: `    """The example: the names of ui: example in xsch_skip.yaml scored against query, best first (None: no match), as the window ranks them."""`**

Its description.

**110: `    names = UI['example']['names']`**

The names of the example, from the YAML: CNTR8G, TST_CNTR8G, KM_CNTR4G.

**111: `    scores = [fuzzy(query, name) for name in names]`**

Each one's score (`fuzzy`), None for no match;

**112: `    found = [(score, name) for score, name in zip(scores, names) if score is not None]`**

those that match, with their names;

**113: `    ranked = sorted(found, reverse=True)`**

best first.

**114: `    return ranked`**

The result.

### 6.6 The program

#### `main` (line 117)

**117: `def main():`**

The program.

**118: `    """Open the window. --example: the fuzzy search of the YAML's example printed step by step; --debug: then in the debugger."""`**

Its description: the window, or the example.

**119: `    ap = argparse.ArgumentParser(description='The do_not_check list in a window: docs/do_not_check_ui.md')`**

The command line;

**120: `    ap.add_argument('--example', action='store_true', help="print the fuzzy search of the YAML's example, step by step")`**

`--example`: the fuzzy search of the YAML's example, step by step;

**121: `    ap.add_argument('--debug', action='store_true', help='then step through it in the debugger')`**

`--debug`: then the debugger;

**122: `    ap.add_argument('--stops', default=','.join(UI['example']['stops']), help='functions to stop in, separated by commas')`**

`--stops`: where the debugger stops (from the YAML: `fuzzy`).

**123: `    a = ap.parse_args()`**

Read.

**124: `    if a.example or a.debug:`**

The example asked for:

**125: `        query = UI['example']['query']`**

what is typed, from the YAML: `cntr8g`;

**126: `        ranked = run(query)`**

the ranking (`run`);

**127: `        sbs.show_example(__file__, run, query, UI, dict(query=query), dict(ranked=ranked))`**

every step printed (`show_example`);

**128: `        if a.debug: sbs.debug(__file__, run, query, [s for s in a.stops.split(',') if s], UI['texts']['debug_head'])`**

with `--debug`, the same in the debugger.

**129: `        return`**

Done.

**130: `    app = QApplication(sys.argv)`**

Otherwise the window: the Qt application,

**131: `    dialog = Dialog()`**

the window,

**132: `    dialog.show()`**

shown;

**133: `    sys.exit(app.exec())`**

Qt runs it until it is closed.

**136: `if __name__ == '__main__':`**

Run as a program (not imported): `main`.

**137: `    main()`**

(continued)
