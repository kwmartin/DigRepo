# Reading xschem files with a grammar: `lib/xsch_parser.py`

The program reads xschem schematics (`.sch`) and symbols (`.sym`) into records, writes them back, and checks that nothing was lost.
It is the first part of the language of rules and transforms planned in `docs/schem_transforms.md` (section 5 there). Its settings and
texts are in `lib/xsch_parser.yaml`. All paths here are from the CarrySave folder.

Contents: [How to run it](#how-to-run-it-and-how-to-step-through-it-in-the-debugger) ·
[1. The reading in short](#1-the-reading-in-short) · [2. What every subroutine does](#2-what-every-subroutine-does) ·
[3. The lexer](#3-the-lexer-text-to-tokens) · [4. The grammar](#4-the-grammar-tokens-to-records) ·
[5. The checks](#5-the-checks-and-the-library) · [6. Stepping through the example](#6-stepping-through-the-example-in-the-debugger) ·
[7. Words and symbols](#7-words-and-symbols) · [8. Line by line](#8-line-by-line)

**The example used throughout** is a small schematic of 10 records and 322 characters (`example: text:` in `lib/xsch_parser.yaml`):

    v {xschem version=3.4.8RC file_version=1.3}
    G {}
    K {}
    N 200 170 220 170 {lab=XR[19:0]}
    C {devices/ipin.sym} 200 170 0 0 {{name=p1 lab=XR[19:0]}}
    T {gain \{x2\}}  300 100 0 0 0.4 0.4 {}
    B 5 -2.5 47.5 2.5 52.5 {name=VDD,VSS dir=in}
    L 4 0 50 6 50 {}
    P 4 4 10 10 40 30 10 50 10 10 {}
    A 4 45.000000 30.000000 5.000000 0 360 {}

It has one record of each kind the program reads, and two oddities taken from real files: the `C` line ends in `}}` (the old style of the
files converted from Viewdraw, section 3.3), and the `T` line has two spaces before `300`.

## How to run it, and how to step through it in the debugger

From the CarrySave folder (`vy` is the project's Python; `docs/README.md` says how to get it):

| Command | What it does |
|---|---|
| `vy lib/xsch_parser.py` | reads every `.sch` and `.sym` of the library (`library:` in the YAML, std28_lib), prints how many files got each verdict, writes `out/xsch_parser/report.yaml` |
| `vy lib/xsch_parser.py FOLDER` | the same for one folder, e.g. `~/.xschem/verilogParse/lib/std28_lib/km_lib` |
| `vy lib/xsch_parser.py FILE` | every step of reading one file, with its numbers |
| `vy lib/xsch_parser.py --example` | the example's steps with their numbers (section 6.3) |
| `vy lib/xsch_parser.py --debug` | the example's steps, then the same in Python's debugger, stopped at the start of `run`, then in `parse` and `round_trip` |
| `vy lib/xsch_parser.py FILE --debug --stops write` | a file of your own, stopping in other functions |

The five debugger commands needed first: `c` (continue to the next stop), `n` (next line), `s` (step into a function), `p NAME` (print a
variable), `q` (quit). More in section 6.1.

## 1. The reading in short

In: the text of one xschem file. Out: a list of records, each a dictionary of named fields, and three checks.

| Step | What happens | The example |
|---|---|---|
| 1. Lexer (`tokens_of`, used inside `parse`) | cuts the text into tokens: record letters, numbers, property strings `{...}`, ends of line | 72 tokens; the first record is `VERSION:v`, `PROP:xschem version=3.4.8RC file_version=1.3`, then an end of line |
| 2. Grammar (`parse`) | groups the tokens into records by the nine forms of section 4.1, and names every field | 10 records, letters `vGKNCTBLPA` |
| 3. Properties (`attrs`) | splits a property string into `key=value` pairs | the `C` record: `{'name': 'p1', 'lab': 'XR[19:0]'}` |
| 4. Writing (`write`) | writes every record back the one standard way: one space between fields, one record per line | 10 lines |
| 5. Checks (`round_trip`, `verdict`) | does the file's text come back whole; does reading the written text give the same records; is it byte for byte the same | 1, 1, 0: verdict `spacing` |

### 1.1 The idea: describe the file's form, and let a tool build the reader

The usual way to read a file like this is by hand: split each line at spaces and look at the first letter. That breaks on xschem files,
because a property string in braces can contain spaces, newlines and braces of its own, and can run over many lines.

Here the form of the file is written down instead, in two layers, and PLY builds the reader from that description:

- the **lexer** says what the smallest pieces (tokens) look like, each by a pattern: a number, a property string, a record letter, an
  end of line;
- the **grammar** says which sequences of tokens make a record: for example, a wire is `N`, four numbers, a property string and an end of
  line.

This is how compilers read programs, and it is what the plan needs: the grammar *is* a formal description of the xschem format, so the
rule language can name the same items (wire, instance, text, box) that the grammar produces. A new record type is one more pattern or
form, not more hand-written code.

**Why PLY** (Python Lex-Yacc, by David Beazley): the designer chose it (2026-12-19). It is pure Python, copies the classic Unix tools
lex and yacc, and gives clear errors with line numbers. **Why not `pyxschem`** (an existing xschem reader on PyPI, version 0.1.0): it was
considered and not chosen; owning the grammar is the point.

### 1.2 The idea: test a reader by writing back

How do you know a reader read everything? Write the records back and compare:

1. **Tiling**: every record keeps its exact text from the file (`raw`); put together, these must give back the whole file. Then no text
   was skipped.
2. **Same records**: the written text, read again, must give the same records. Then the writer and the reader agree.
3. **Byte-identical**: the written text equals the file. This fails, harmlessly, when the file has other spacing than the standard
   one; it is counted but is not a fault.

Running this over the whole library shows at once what the parser cannot read yet (section 5.2).

## 2. What every subroutine does

In the order of the file. The `t_` and `p_` functions are not called by the program itself: PLY collects them by name and calls them.

| Function (line) | In | Out | What it does, and why |
|---|---|---|---|
| `t_PROP` (line 39) | the lexer at a `{` | a `PROP` token | a property string up to the first `}` not escaped by a backslash; keeps the text between the braces; counts its newlines |
| `t_NUM` (line 46) | the lexer at a digit, sign or point | a `NUM` token | a number, kept as the text written |
| `t_NL` (line 51) | the lexer at the end of a record | an `NL` token | the newline(s), with any junk ending in `}` before them (section 3.3) |
| `t_VERSION` (line 57) | the lexer at a letter | a record token | turns the letter into its type (`N` -> `WIRE`); stops at letters not read yet (`[`, `]`) (`Unsupported`) or unknown (`ParseError`) |
| `t_error` (line 65) | a character no rule matches | — | stops with `ParseError` naming the line |
| `p_file` (line 70) | the list of records | the same list | the start rule: a file is a list of records |
| `p_records_more` (line 75), `p_records_one` (line 81) | records | a growing list | build the list one record at a time |
| `p_record` (line 86) | the tokens of one record | its dictionary | the nine forms of a record (section 4.1) |
| `p_numbers_more` (line 99), `p_numbers_one` (line 105) | numbers | a growing list | a polygon's coordinates, any number of them |
| `p_error` (line 110) | the token that does not fit | — | stops with `ParseError` naming the line and the token |
| `make_item` (line 115) | PLY's matched tokens `p` | one record's dictionary | names the fields from the record's template in the YAML; checks a polygon's number of coordinates; adds the line and the exact text (`raw`) |
| `tokens_of` (line 135) | a text | its tokens | only for showing the lexer in the example |
| `parse` (line 147) | a file's text | its records | runs the parser (adding a missing final newline first); used by every other part |
| `attrs` (line 159) | a property string | `{key: value}` | splits `name=p1 lab=XR[19:0]` into pairs; the rules will read these |
| `write` (line 165) | records | text | fills each record's template (a polygon's list joined by spaces); the standard spacing |
| `fields` (line 174) | records | records without `line`, `raw` | what must stay the same through writing and reading again |
| `round_trip` (line 179) | text and its records | three checks (1/0) | section 1.2 |
| `verdict` (line 190) | a file's text | one verdict and a detail | the first verdict of section 5.1 that applies |
| `check_tree` (line 205) | a folder | the files per verdict | reads every `.sch` and `.sym` under it; prints the counts; writes the report |
| `run` (line 227) | a text | the three checks | the chain of the example: tokens, records, properties, checks |
| `main` (line 237) | the command line | — | the three ways to run it |

## 3. The lexer: text to tokens

### 3.1 The records of an xschem file

An xschem file (format version 1.3, described on the xschem developer page,
<https://xschem.sourceforge.io/stefan/xschem_man/developer_info.html>) is a list of records. Each begins with one letter:

| Letter | Item | Fields after the letter | Read yet |
|---|---|---|---|
| `v` | version | `{xschem version=... file_version=...}` | yes |
| `G` `K` `V` `S` `F` `E` | global property block: general (VHDL), symbol, Verilog, SPICE, Spectre, tEDAx | `{...}` | yes |
| `N` | wire | x1 y1 x2 y2 `{props}` | yes |
| `C` | instance of a symbol | `{symbol}` x y rotation flip `{props}` | yes |
| `T` | text | `{text}` x y rotation flip xsize ysize `{props}` | yes |
| `B` | box (on layer 5: a pin of a symbol) | layer x1 y1 x2 y2 `{props}` | yes |
| `L` | line | layer x1 y1 x2 y2 `{props}` | yes |
| `P` | polygon | layer, number of points, the points, `{props}` | yes |
| `A` | arc | layer, centre, radius, start and sweep angles, `{props}` | yes |
| `[` `]` | a symbol embedded in a schematic | | not yet |

The records read yet, their item names and their field names are in `records:` of the YAML; the ones not read yet in `later:`.

### 3.2 The tokens

| Token | Pattern | The example |
|---|---|---|
| record letter (`VERSION`, `GLOBAL`, `WIRE`, `INSTANCE`, `TEXT`, `BOX`, `LINE`, `ARC`, `POLYGON`) | one letter, or `[`, `]` | `N` -> `WIRE` |
| `NUM` | optional sign, digits with an optional point, optional exponent | `200`, `-2.5`, `0.4` |
| `PROP` | `{`, then escapes or any characters but `}`, then `}` | `{lab=XR[19:0]}` -> `lab=XR[19:0]` |
| `NL` | optional junk ending in `}`, spaces, one or more newlines | `\n` |

Spaces and tabs between tokens are skipped. The example's 322 characters give 72 tokens: 3 for each of the `v`, `G`, `K` records, then
7 for `N` (letter, 4 numbers, property, end), 8 for `C`, 10 for `T`, 8 for `B`, 8 for `L`, 13 for `P` (letter, layer, number of
points, 8 coordinates, property, end), 9 for `A`: 9 + 7 + 8 + 10 + 8 + 8 + 13 + 9 = 72.

Numbers are kept as text, not converted: `45.000000` must be written back as `45.000000`, not `45.0`.

### 3.3 What the library taught about braces

The first version counted nested braces, so that `{{name=g1 ...}}` was one property. The library disproved it: several files have
`{{name=l1 author="Kenneth Martin"}` (km_lib `sch/KM_ADDR5B.sch`, its 38th line), with the braces unbalanced. xschem reads these files,
so it does not nest: **a property string ends at the first `}` without a backslash before it**, a `{` inside is plain text, and xschem
skips whatever is left on the record's line. These lines come from old schematics converted from Viewdraw, whose converter wrote an
extra pair of braces.

So in the example's `C` record the property is `{name=p1 lab=XR[19:0]` (with the stray `{`), and the last `}` is junk, taken into the
`NL` token. One file goes further, `{{name=g12 lab={} pinnumber=1}}` (km_tb_lib `sch/tst_mxr1.sch`): the property ends after `lab={`, and
` pinnumber=1}}` is junk. That is why `NL` accepts any junk that ends in `}`. Junk not ending in `}` is still reported as an error.

## 4. The grammar: tokens to records

### 4.1 The rules

    file    : records
    records : records record
            | record
    record  : VERSION PROP NL
            | GLOBAL PROP NL
            | WIRE NUM NUM NUM NUM PROP NL
            | INSTANCE PROP NUM NUM NUM NUM PROP NL
            | TEXT PROP NUM NUM NUM NUM NUM NUM PROP NL
            | BOX NUM NUM NUM NUM NUM PROP NL
            | LINE NUM NUM NUM NUM NUM PROP NL
            | ARC NUM NUM NUM NUM NUM NUM PROP NL
            | POLYGON NUM NUM numbers PROP NL
    numbers : numbers NUM
            | NUM

Read `:` as "is" and `|` as "or". A file is a list of records; a list is a list followed by one more record, or one record; a record is
one of nine sequences of tokens; `numbers` is a list of any length, for the polygon's coordinates (the
grammar cannot check that there are two per point: `make_item` does). PLY turns these rules into an LALR parser: a table-driven reader that takes the tokens one at a time
and knows, from the table, when a complete record has been seen.

### 4.2 Naming the fields

The grammar only knows token types. The names of the fields come from the record's template in the YAML:

    N: {item: wire, template: "N $x1 $y1 $x2 $y2 {$prop}"}

The `$names` in order, `x1 y1 x2 y2 prop`, are paired with the tokens between the letter and the end of line. The example's wire becomes

    {'rec': 'N', 'item': 'wire', 'x1': '200', 'y1': '170', 'x2': '220', 'y2': '170', 'prop': 'lab=XR[19:0]',
     'line': 4, 'raw': 'N 200 170 220 170 {lab=XR[19:0]}\n'}

and the same template writes it back. So each record's form is written once: the grammar rule says how many fields, the template
says their names and how to write them. (The two must agree; a later version can check that at start-up.)

### 4.3 The example, record by record

| Record | Item | Fields | Written back |
|---|---|---|---|
| `v {xschem version=3.4.8RC file_version=1.3}` | version | prop | the same |
| `G {}`, `K {}` | global | prop (empty) | the same |
| `N 200 170 220 170 {lab=XR[19:0]}` | wire | x1=200 y1=170 x2=220 y2=170 prop | the same |
| `C {devices/ipin.sym} 200 170 0 0 {{name=p1 lab=XR[19:0]}}` | instance | symbol=devices/ipin.sym x=200 y=170 rot=0 flip=0 prop=`{name=p1 lab=XR[19:0]` | `... {{name=p1 lab=XR[19:0]}`: the junk `}` is gone |
| `T {gain \{x2\}}  300 100 0 0 0.4 0.4 {}` | text | text=`gain \{x2\}` x=300 y=100 rot=0 flip=0 xscale=0.4 yscale=0.4 prop (empty) | one space before `300` |
| `B 5 -2.5 47.5 2.5 52.5 {name=VDD,VSS dir=in}` | box | layer=5 x1=-2.5 y1=47.5 x2=2.5 y2=52.5 prop | the same |
| `L 4 0 50 6 50 {}` | line | layer=4 x1=0 y1=50 x2=6 y2=50 prop (empty) | the same |
| `P 4 4 10 10 40 30 10 50 10 10 {}` | polygon | layer=4 npoints=4 points=`['10', '10', '40', '30', '10', '50', '10', '10']` prop (empty) | the same: the list joined by spaces |
| `A 4 45.000000 30.000000 5.000000 0 360 {}` | arc | layer=4 x=45.000000 y=30.000000 r=5.000000 a=0 b=360 prop (empty) | the same: the numbers as written |

The escapes `\{` and `\}` in the text stay as written, so writing back keeps them.

## 5. The checks, and the library

### 5.1 The verdicts

Each file gets one verdict, the first that applies (`verdicts:` in the YAML):

| Verdict | Meaning |
|---|---|
| `foreign` | not an xschem file: it does not begin with `v ` |
| `unsupported` | uses a record not read yet (`[`, `]`: a symbol embedded in a schematic) |
| `error` | the lexer or the grammar cannot read it; the message names the line |
| `gaps` | the records' exact texts do not give back the whole file (check 1 fails) |
| `changed` | reading the written text gives different records (check 2 fails) |
| `canonical` | read, and written back byte for byte the same |
| `spacing` | read, and written back with the same records but other spacing (check 3 fails, harmlessly) |

The example: checks 1 and 2 pass, check 3 fails (the junk `}` and the double space are gone): `spacing`.

### 5.2 The library, 2026-12-19

`vy lib/xsch_parser.py` on std28_lib (numbers from its printout and
`out/xsch_parser/report.yaml`), after `L`, `P` and `A` were added:

| Verdict | Files | What it means here |
|---|---|---|
| foreign | 49 | files of an older editor (beginning `VERSION 6`, e.g. diglib28 `sch/buf6_1x1.sch`) left in the library |
| unsupported | 0 | no file embeds a symbol |
| error | 1 | spice `sym/limiter.sym`: its 18th line is `T 0 0 0 0 0 0 0 0 0`, a text record without braces, and its polygons have the wrong number of coordinates: faults of the file |
| gaps | 0 | |
| changed | 0 | |
| canonical | 5446 | |
| spacing | 514 | files with: a stray `}` on `C` lines, 419; on `N` lines, 30; extra spaces in `P` records, 92 (the converted symbols of archive/diglib_tsmc_hvt, `P 4 4  10  10 40 ...`); no final newline, 2; a blank line, 1 (km_lib `sch/KM_COEFF_GEN6_alt3.sch`). A file can have more than one. |
| total | 6010 | 49 + 0 + 1 + 0 + 0 + 5446 + 514; read in 10.1 s |

So every xschem file of the library except one faulty file is read whole (0 gaps) and written back to the same records (0 changed).
Before `L`, `P` and `A` were read (the first version), 3105 files were `unsupported`.

## 6. Stepping through the example in the debugger

### 6.1 Debugger commands

| Type | What it does |
|---|---|
| `c` | continue to the next stop |
| `n` | the next line (over function calls) |
| `s` | step into the function called on this line |
| `unt N` | continue until line N (gets past a loop on one line) |
| `p NAME` | print a variable, e.g. `p items[4]` |
| `pp NAME` | the same, one item per line |
| `w` | where am I: the chain of calls |
| `l` | the lines around this one |
| `q` | quit |

A line that holds a list comprehension (`[... for i in items]`) runs as a loop: `n` stays on it once per item. Use `unt` with the next
line's number to get past it.

### 6.2 A route through the example

Start with `vy lib/xsch_parser.py --debug`. It prints the example's steps (section 6.3), then stops at the start of `run`.

| Where you are | Type | You should see |
|---|---|---|
| `run`, line 229 | `c` | stops in `parse`, line 149 (the first breakpoint) |
| `parse`, line 149 | `unt 154` | line 155: the parser has run (line 152) and counted the records (line 154) |
| `parse`, line 155 | `p n` | `10` |
| | `p items[4]` | the `C` record: `'prop': '{name=p1 lab=XR[19:0]'`, `'raw': 'C {devices/ipin.sym} 200 170 0 0 {{name=p1 lab=XR[19:0]}}\n'` |
| | `c` | stops in `round_trip`, line 181 |
| `round_trip`, line 181 | `unt 183` | line 184: the canonical text is written and check 1 done |
| `round_trip`, line 184 | `p tiles` | `1` |
| | `p canon` | the written text: its `C` line ends `{{name=p1 lab=XR[19:0]}` (one `}` fewer), its `T` line has one space before `300` |
| | `c` | stops in `parse` again: line 184 reads the written text |
| `parse`, line 149 | `w` | the chain: `run`, then `round_trip` at line 184, then `parse` |
| | `c` | the end |

### 6.3 What the program prints for the example

<!-- output: --example -->
```
One xschem file read step by step (322 characters). The names are the program's variables; compare them in the debugger.

tokens_of (line 135): cut the text into tokens (the lexer)
         n =           72   number of tokens
     first = ['VERSION:v', 'PROP:xschem version=3.4.8RC file_version=1.3']   the first record's tokens
parse (line 147): group the tokens into records (the grammar)
         n =           10   number of records
     kinds =   vGKNCTBLPA   their first letters, in file order
attrs (line 159): the property string of the instance (C) as key=value pairs
      prop = {name=p1 lab=XR[19:0]   the text between the braces
     pairs = {'name': 'p1', 'lab': 'XR[19:0]'}   its keys and values
write (line 165): write the records back, one space between fields
         n =           10   number of lines written
round_trip (line 179): the three verdicts
     tiles =            1   1 = the records' raw texts put together give back the file exactly
      same =            1   1 = reading the written text gives the same records
  identical =            0   1 = the written text equals the file, byte for byte

Verdict: spacing
```

## 7. Words and symbols

| Word | Meaning |
|---|---|
| xschem | the schematic editor of the designer's library; its files are text |
| record | one entry of an xschem file, beginning with a letter (section 3.1) |
| item | what a record describes: wire, instance, text, box, ... (the vocabulary of `docs/schem_transforms.md` section 4) |
| property string | the text in braces at the end of a record: `key=value` pairs such as `name=p1 lab=XR[19:0]` |
| escape | a backslash before a character, so that it counts as plain text: `\}` is a brace inside the string |
| token | the smallest piece the lexer cuts the text into: a letter, a number, a property string, an end of line |
| lexer | the part that cuts text into tokens by patterns |
| grammar | the rules that say which sequences of tokens form a record |
| parser | the program PLY builds from the grammar; it reads the tokens and applies the rules |
| LALR | look-ahead, left-to-right, rightmost derivation: the kind of table-driven parser yacc and PLY build |
| PLY | Python Lex-Yacc, the package that builds the lexer and the parser (`pip install ply`, version 3.11) |
| regular expression, pattern | a description of text: `\d+` is one or more digits, `[^}]` any character but `}` |
| canonical | written the one standard way: one space between fields, one record per line |
| tiling | the records' exact texts, put together, giving back the whole file |
| round trip | read, write, read again and compare |
| verdict | the one result per file of section 5.1 |
| Viewdraw | the older schematic editor whose files were converted to xschem; the source of the `}}` lines |
| `$name` | a place in a template, filled by `setTmplt` |

## 8. Line by line

Every line that is not blank, with what it does. Headings group the lines; each function has its own heading.

### 8.1 Description at the top of the file

**1: `"""Reads xschem schematic (.sch) and symbol (.sym) files with a PLY lexer and grammar, and writes them back.`**

Starts the file's description (a docstring: text between triple quotes, which Python keeps but does not run). The program reads the files of xschem, the schematic editor: schematics (`.sch`) and symbols (`.sym`). PLY is the Python package that builds the lexer and the grammar (section 1.1). It can also write the files back.

**2: `It reads the records v, G, K, V, S, F, E, N, C, T, B, L, P and A; a file with an embedded symbol ([ ]) is reported as unsupported.`**

Which records it reads (each record of an xschem file begins with one letter, section 3.1): all the kinds the library uses. A file with a symbol embedded in a schematic (between `[` and `]`, none in the library) gets the verdict `unsupported`.

**3: `Settings and texts: xsch_parser.yaml. Explained: docs/xsch_parser.md. The language it starts: docs/schem_transforms.md section 5.`**

Where its settings and texts are (`lib/xsch_parser.yaml`, beside the program), where it is explained (this document), and the plan it is the first part of.

**4: `Run from the project root: no path = check the whole library; a folder = check it; a file = every step of reading it."""`**

The three ways to run it ("How to run it" at the top of this document). Run from the project root, because the line 14 path depends on it.

### 8.2 Imports and settings

**6: `import argparse, re, sys, time`**

Standard modules: `argparse` reads the command line, `re` gives regular expressions (patterns for text), `sys` is used for the import path, `time` measures how long the check takes.

**7: `from pathlib import Path`**

`Path` handles file names and reads files.

**8: `from string import Template`**

`Template` fills `$name` places in a text with values (the project's rule for writing text).

**10: `import yaml`**

`yaml` reads the settings file.

**11: `import ply.lex as lex`**

PLY's lexer builder.

**12: `import ply.yacc as yacc`**

PLY's parser builder (yacc: "yet another compiler compiler", the classic Unix tool PLY copies).

**14: `lib_dir = Path.cwd() / 'lib'`**

The project's `lib/` folder, from the folder the program is started in (the project's rule: every module finds `lib/` from `Path.cwd()`).

**15: `sys.path.insert(0, str(lib_dir))`**

Puts `lib/` first on Python's import path, so that the next line finds `step_by_step.py` there.

**16: `from copy_folders import load_cfg`**

`load_cfg` reads a settings file; in a clone of DigRepo it also replaces the designer's folders by the clone's (`docs/copy_folders.md`).

**17: `import step_by_step as sbs`**

The project's helpers that print the example step by step and start the debugger (`lib/step_by_step.py`, explained in `docs/step_by_step.md`); called `sbs` here.

**19: `CFG = load_cfg(Path(__file__).with_suffix('.yaml'))`**

Reads `lib/xsch_parser.yaml` (the program's own name with `.yaml` in place of `.py`) into the dictionary `CFG`.

**20: `setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)`**

The project's helper that fills a template: `setTmplt('N $x1', {'x1': '200'})` gives `'N 200'`.

**21: `RECORDS = {rec: dict(spec, fields=re.findall(r'\$(\w+)', spec['template'])) for rec, spec in CFG['records'].items()}`**

For every record letter of `CFG['records']`, a copy of its settings with one more entry, `fields`: the `$names` of its template, in order. For `N` the template `N $x1 $y1 $x2 $y2 {$prop}` gives `['x1', 'y1', 'x2', 'y2', 'prop']`. So the field names are written once, in the YAML, and both the grammar (line 122) and the writer (line 168) use them.

**22: `TYPE_OF = {rec: spec['item'].upper() for rec, spec in RECORDS.items()}       # 'N' -> 'WIRE'`**

The token type of each record letter: the item name in capitals, `'N'` -> `'WIRE'`, `'C'` -> `'INSTANCE'`, the global blocks G, K, V, S, F, E all -> `'GLOBAL'`.

**23: `ATTR = re.compile(r'(\w+)\s*=\s*("(?:\\.|[^"\\])*"|\S*)')                    # key=value, the value quoted or up to a space`**

The pattern of one `key=value` pair in a property string: a key of letters, digits and `_`; an `=` with optional spaces around it; then a value that is either a quoted text (a backslash may escape a quote inside) or everything up to the next space.

### 8.3 The two kinds of error

#### `ParseError` (line 26)

**26: `class ParseError(Exception):`**

The error raised for a file that cannot be read. A class that only names a kind of error needs no code: its docstring is its body.

**27: `    """A file that the lexer or the grammar cannot read; the message names the line."""`**

Its description. The message always names the line of the file where reading stopped.

#### `Unsupported` (line 30)

**30: `class Unsupported(ParseError):`**

A narrower kind of `ParseError`: the file uses a record the parser does not read yet. Being a kind of `ParseError`, it is also caught where any `ParseError` is caught, but `verdict` (line 190) catches it first to give it its own verdict.

**31: `    """A file with a record the parser does not read yet (CFG later:)."""`**

Its description; the letters are those listed under `later:` in the YAML.

### 8.4 The lexer

**34: `# ---- the lexer: text -> tokens ----`**

A comment that starts the lexer's part of the file.

**35: `tokens = ('PROP', 'NUM', 'NL') + tuple(sorted(set(TYPE_OF.values())))`**

The names of all token types. PLY requires this list to be called `tokens`. Three are fixed: `PROP` (a property string in braces), `NUM` (a number), `NL` (the end of a record); the others are the record types of line 22: `ARC`, `BOX`, `GLOBAL`, `INSTANCE`, `LINE`, `POLYGON`, `TEXT`, `VERSION`, `WIRE`.

**36: `t_ignore = ' \t'`**

Characters skipped between tokens: spaces and tabs. PLY reads the name `t_ignore`. Newlines are not skipped: they end records.

#### `t_PROP` (line 39)

**39: `def t_PROP(t):`**

The rule for a property string. In PLY, a function whose name begins with `t_` is a token rule; its docstring is the pattern, and the rest of the name is the token type.

**40: `    r'\{(?:\\[\s\S]|[^\\}])*\}'`**

The pattern: an opening brace; then any number of either a backslash with any one character after it (an escape such as `\}`) or any character that is neither a backslash nor a closing brace; then the closing brace. So the string ends at the first `}` that is not escaped, and a `{` inside is plain text. This is how xschem reads it (section 3.3).

**41: `    t.lexer.lineno += t.value.count('\n')`**

A property string can run over several lines (the K block of a symbol does); count them, so that later error messages give the right line.

**42: `    t.value = t.value[1:-1]`**

Keep only the text between the braces as the token's value.

**43: `    return t`**

Hand the token to the parser.

#### `t_NUM` (line 46)

**46: `def t_NUM(t):`**

The rule for a number.

**47: `    r'[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?'`**

An optional sign; then digits with an optional point and more digits, or a point and digits (`.5`); then an optional exponent (`1e-05`). The value stays text: `'45.000000'` is kept as written, so that writing it back changes nothing.

**48: `    return t`**

Hand it on.

#### `t_NL` (line 51)

**51: `def t_NL(t):`**

The rule for the end of a record.

**52: `    r'(?:[^\n{]*\})?[ \t]*\n+'`**

Optional junk ending in `}` (xschem skips anything left on a record's line; old files converted from Viewdraw end lines with an extra `}`, section 3.3), then optional spaces, then one or more newlines (so blank lines belong to the record before them).

**53: `    t.lexer.lineno += t.value.count('\n')`**

Count the newlines, for the line numbers in messages.

**54: `    return t`**

Hand it on.

#### `t_VERSION` (line 57)

**57: `def t_VERSION(t):`**

The rule for a record's first letter. It is named `t_VERSION` because PLY only accepts a rule named for one of the token types; line 61 then sets the real type, so this one rule gives all nine record types.

**58: `    r'[A-Za-z\[\]]'`**

One letter, or `[` or `]` (the brackets that enclose a symbol embedded in a schematic, not read yet).

**59: `    if t.value in CFG['later']: raise Unsupported(f'line {t.lineno}: record {t.value} is not read yet')`**

A letter of a record not read yet (`[`, `]`, an embedded symbol): stop with `Unsupported`.

**60: `    if t.value not in TYPE_OF: raise ParseError(f'line {t.lineno}: unknown record {t.value}')`**

Any other letter is not an xschem record: stop with `ParseError`.

**61: `    t.type = TYPE_OF[t.value]`**

The token type for this letter, from line 22: `N` becomes `WIRE`.

**62: `    return t`**

Hand it on.

#### `t_error` (line 65)

**65: `def t_error(t):`**

PLY calls `t_error` when no rule matches the next character.

**66: `    raise ParseError(f'line {t.lineno}: unexpected character {t.value[0]!r}')`**

Stop with a message naming the line and the character.

### 8.5 The grammar

**69: `# ---- the grammar: tokens -> records ----`**

A comment that starts the grammar's part.

#### `p_file` (line 70)

**70: `def p_file(p):`**

The first grammar rule. In PLY a function whose name begins with `p_` is a grammar rule, and its docstring is the rule.

**71: `    'file : records'`**

A file is a list of records. The first rule in the file is the start: the whole text must be one `file`.

**72: `    p[0] = p[1]`**

`p[0]` is the value of the left side (`file`), `p[1]` the value of the first thing on the right (`records`): the file's value is the list of records.

#### `p_records_more` (line 75)

**75: `def p_records_more(p):`**

How the list grows.

**76: `    'records : records record'`**

A list of records followed by one more record is again a list of records. Written with the list first (left recursion), which an LALR parser such as PLY's handles without using more memory for a longer file.

**77: `    p[1].append(p[2])`**

Add the new record to the list built so far.

**78: `    p[0] = p[1]`**

That list is the value of the longer list.

#### `p_records_one` (line 81)

**81: `def p_records_one(p):`**

How the list starts.

**82: `    'records : record'`**

One record alone is a list of records.

**83: `    p[0] = [p[1]]`**

A Python list with that one record.

#### `p_record` (line 86)

**86: `def p_record(p):`**

The rule for one record: nine forms, one per record type. Each form is the record's letter, its fields in file order, and the end of the line.

**87: `    '''record : VERSION PROP NL`**

`v` and a property string: the version record.

**88: `              | GLOBAL PROP NL`**

`G`, `K`, `V`, `S`, `F` or `E` and a property string: a global property block.

**89: `              | WIRE NUM NUM NUM NUM PROP NL`**

`N`, four numbers (the two ends of the wire), a property string: a wire.

**90: `              | INSTANCE PROP NUM NUM NUM NUM PROP NL`**

`C`, the symbol's name in braces, x, y, rotation, flip, a property string: an instance of a symbol.

**91: `              | TEXT PROP NUM NUM NUM NUM NUM NUM PROP NL`**

`T`, the text in braces, x, y, rotation, flip, two text sizes, a property string: a text.

**92: `              | BOX NUM NUM NUM NUM NUM PROP NL`**

`B`, the layer, the two corners, a property string: a box (on layer 5, a symbol's pin).

**93: `              | LINE NUM NUM NUM NUM NUM PROP NL`**

`L`, the layer, the two ends, a property string: a line.

**94: `              | ARC NUM NUM NUM NUM NUM NUM PROP NL`**

`A`, the layer, the centre x and y, the radius, the start angle and the sweep (in degrees), a property string: an arc. `A 4 45.000000 30.000000 5.000000 0 360 {}` is a full circle of radius 5 at (45, 30), the bubble of an inverter.

**95: `              | POLYGON NUM NUM numbers PROP NL'''`**

`P`, the layer, the number of points, then the points' coordinates as one list (`numbers`, lines 99 to 107), a property string: a polygon. The list is needed because the number of coordinates differs from polygon to polygon.

**96: `    p[0] = make_item(p)`**

All nine forms are turned into a dictionary by the same function, `make_item`.

#### `p_numbers_more` (line 99)

**99: `def p_numbers_more(p):`**

How the list of a polygon's coordinates grows: the same pattern as the list of records (lines 75 to 78).

**100: `    'numbers : numbers NUM'`**

A list of numbers followed by one more number is again a list of numbers.

**101: `    p[1].append(p[2])`**

Add the number to the list.

**102: `    p[0] = p[1]`**

That list is the value.

#### `p_numbers_one` (line 105)

**105: `def p_numbers_one(p):`**

How it starts.

**106: `    'numbers : NUM'`**

One number alone is a list of numbers.

**107: `    p[0] = [p[1]]`**

A Python list with that one number. For the example's polygon the finished list is `['10', '10', '40', '30', '10', '50', '10', '10']`.

#### `p_error` (line 110)

**110: `def p_error(tok):`**

PLY calls `p_error` when the tokens do not fit the grammar. `tok` is the token that does not fit.

**111: `    if tok is None: raise ParseError('unexpected end of file')`**

No token at all: the text ended in the middle of a record (or was empty).

**112: `    raise ParseError(f'line {tok.lineno}: unexpected {tok.type} {tok.value!r}')`**

Otherwise name the line, the token's type and its value.

#### `make_item` (line 115)

**115: `def make_item(p):`**

Builds one record's dictionary from the tokens the grammar matched.

**116: `    """One record as a dict: its letter, item name, fields named by its template, line, and raw text."""`**

Its description.

**117: `    rec = p[1]`**

`p[1]` is the record's letter (the value of the first token).

**118: `    last = len(p) - 1`**

The position of the last token, always `NL`.

**119: `    values = [p[k] for k in range(2, last)]`**

The values between the letter and the `NL`: the fields, in file order (for `P`, the third is the list of coordinates).

**120: `    if rec == 'P' and len(values[2]) != 2 * int(values[1]): raise ParseError(f'line {p.lineno(1)}: polygon of {values[1]} points has {len(values[2])} numbers')`**

A polygon must have two coordinates per point. The grammar cannot count, so it is checked here: `P 0 0 0 0 0 0 0 0 0` (layer 0, 0 points, 7 numbers) stops with `ParseError`.

**121: `    item = dict(rec=rec, item=RECORDS[rec]['item'])`**

The dictionary starts with the letter (`rec`) and the item's name (`item`, from the YAML).

**122: `    item.update(zip(RECORDS[rec]['fields'], values))`**

Then each field name of the template (line 21) with its value: for `N`, `x1='200'`, `y1='170'`, ...

**123: `    start = p.lexpos(1)`**

Where in the text the record begins (the letter's position).

**124: `    end = p.lexpos(last) + len(p[last])`**

Where it ends: the `NL` token's position plus its length.

**125: `    item['line'] = p.lineno(1)`**

The line of the file where the record begins.

**126: `    item['raw'] = p.lexer.lexdata[start:end]`**

The record's exact text, as in the file: `raw`. The checks of `round_trip` use it.

**127: `    return item`**

The dictionary is the value of the `record` rule (line 96).

### 8.6 Building the lexer and the parser

**130: `LEXER = lex.lex()`**

PLY builds the lexer from the `t_` rules and `tokens` of this module.

**131: `PARSER = yacc.yacc(write_tables=False, debug=False)`**

PLY builds the parser's tables from the `p_` rules. `write_tables=False` and `debug=False` stop it from writing the files `parsetab.py` and `parser.out` into the folder it is run from.

### 8.7 Reading, writing, checking

**134: `# ---- reading, writing, checking ----`**

A comment that starts the part used by the rest of the program.

#### `tokens_of` (line 135)

**135: `def tokens_of(text):`**

Shows the lexer at work for the example; `parse` does not need it.

**136: `    """The tokens of a text, for showing the lexer at work (parse() does not need it)."""`**

Its description.

**137: `    lx = LEXER.clone()`**

A copy of the lexer, so that the one `parse` uses is not disturbed.

**138: `    lx.lineno = 1`**

Line numbers start at 1.

**139: `    lx.input(text)`**

Give it the text.

**140: `    toks = list(iter(lx.token, None))`**

All its tokens: `iter(lx.token, None)` calls `lx.token()` until it returns `None` (the end).

**141: `    n = len(toks)`**

How many tokens: 72 in the example.

**142: `    end = next(k for k, t in enumerate(toks) if t.type == 'NL')`**

The position of the first `NL` token: where the first record ends.

**143: `    first = [f'{t.type}:{t.value}' for t in toks[:end]]`**

The first record's tokens as `TYPE:value` texts, for the printed example.

**144: `    return toks`**

The list of tokens.

#### `parse` (line 147)

**147: `def parse(text):`**

Reads one file's text into its records.

**148: `    """Read one file's text; return its records, a list of dicts in file order. Raises ParseError."""`**

Its description.

**149: `    LEXER.lineno = 1`**

Line numbers start at 1 (the lexer is used again for every file).

**150: `    missing = not text.endswith('\n')`**

Does the text lack a newline after its last record? Two old symbols do (archive/diglib_tsmc_hvt `sym/AND2_2X1.sym`, `sym/CKAND4_2X1.sym`); xschem reads them, so this parser must too.

**151: `    padded = text + '\n' if missing else text`**

If so, read the text with a newline added, so that the last record ends like every other.

**152: `    items = PARSER.parse(padded, lexer=LEXER)`**

Runs the parser: it asks the lexer for tokens one at a time and applies the grammar; the result is the value of `file`, the list of records.

**153: `    if missing: items[-1]['raw'] = items[-1]['raw'][:-1]`**

Take the added newline off the last record's exact text again, so that the records still put together the file as it is (check 1 of `round_trip`). Writing it back adds the newline, so such a file gets the verdict `spacing`.

**154: `    n = len(items)`**

How many records: 10 in the example.

**155: `    kinds = ''.join([i['rec'] for i in items])`**

Their letters in one text, `vGKNCTBLPA` in the example, for the printed example.

**156: `    return items`**

The list of records.

#### `attrs` (line 159)

**159: `def attrs(prop):`**

Splits a property string into its `key=value` pairs.

**160: `    """The key=value pairs of a property string, as a dict; quotes around a value are kept."""`**

Its description.

**161: `    pairs = dict(ATTR.findall(prop))`**

All matches of the pattern of line 23, as `(key, value)` pairs, made into a dictionary. In the example's `C` record, `{name=p1 lab=XR[19:0]` gives `{'name': 'p1', 'lab': 'XR[19:0]'}` (the stray `{` is not part of any key).

**162: `    return pairs`**

The dictionary.

#### `write` (line 165)

**165: `def write(items):`**

Writes records back as text.

**166: `    """The canonical text of the records: each record's template filled from its fields, one record per line."""`**

Its description. Canonical means: written the one standard way, one space between fields, one record per line.

**167: `    flat = [{k: ' '.join(v) if isinstance(v, list) else v for k, v in i.items()} for i in items]`**

A copy of every record in which a list (the polygon's coordinates) is turned into one text, its numbers joined by single spaces, so that the template can take it.

**168: `    lines = [setTmplt(RECORDS[i['rec']]['template'], i) for i in flat]`**

For every record, its template (from the YAML) filled from its dictionary: `N $x1 $y1 $x2 $y2 {$prop}` gives `N 200 170 220 170 {lab=XR[19:0]}`. Extra entries of the dictionary (`rec`, `line`, ...) are not used by the template.

**169: `    n = len(lines)`**

How many lines: 10 in the example.

**170: `    text = '\n'.join(lines) + '\n'`**

The lines joined with newlines, and a newline at the end.

**171: `    return text`**

The text.

#### `fields` (line 174)

**174: `def fields(items):`**

The records without what is allowed to differ after writing and reading again.

**175: `    """The records without line and raw text: what must stay the same when a file is written and read again."""`**

Its description.

**176: `    return [{k: v for k, v in i.items() if k not in ('line', 'raw')} for i in items]`**

Each record's dictionary without `line` (blank lines change it) and `raw` (spacing changes it).

#### `round_trip` (line 179)

**179: `def round_trip(text, items):`**

The three checks of one file (section 5.1).

**180: `    """Three checks of one file: the raw texts tile it; reading the written text gives the same records; byte-identical."""`**

Its description.

**181: `    canon = write(items)`**

The canonical text of the records (line 165).

**182: `    raws = [i['raw'] for i in items]`**

Each record's exact text from the file.

**183: `    tiles = int(''.join(raws) == text)`**

Check 1: put together, the exact texts give back the whole file. If not, some text was skipped (1 = yes, 0 = no).

**184: `    again = parse(canon)`**

Read the canonical text again.

**185: `    same = int(fields(again) == fields(items))`**

Check 2: those records equal the first ones, field by field.

**186: `    identical = int(canon == text)`**

Check 3: the canonical text equals the file, byte for byte. 0 here is not a fault: it means the file's spacing differs from the standard one.

**187: `    return dict(tiles=tiles, same=same, identical=identical)`**

The three results.

#### `verdict` (line 190)

**190: `def verdict(text):`**

The one verdict on a file, and a detail (the error message, or nothing).

**191: `    """The verdict on one file's text (the first of CFG verdicts: that applies) and a detail, e.g. the error message."""`**

Its description. The verdicts and their meanings are in the YAML, under `verdicts:`, in the order tried.

**192: `    if not text.startswith('v '): return 'foreign', text[:20].split('\n')[0]`**

A file that does not begin with `v ` is not an xschem file (the library holds some files of an older editor beginning `VERSION 6`): verdict `foreign`, with its first 20 characters' first line as detail.

**193: `    try:`**

Try to read it.

**194: `        items = parse(text)`**

Read the records.

**195: `    except Unsupported as err:`**

A record not read yet:

**196: `        return 'unsupported', str(err)`**

verdict `unsupported`, with the message.

**197: `    except ParseError as err:`**

Any other error of the lexer or grammar:

**198: `        return 'error', str(err)`**

verdict `error`, with the message.

**199: `    checks = round_trip(text, items)`**

Read: run the three checks.

**200: `    if not checks['tiles']: return 'gaps', ''`**

Some text not covered by any record: `gaps`.

**201: `    if not checks['same']: return 'changed', ''`**

Writing and reading again changes the records: `changed`.

**202: `    return ('canonical' if checks['identical'] else 'spacing'), ''`**

Otherwise `canonical` if written back byte for byte the same, else `spacing`.

#### `check_tree` (line 205)

**205: `def check_tree(root):`**

Checks every file in a folder and its sub-folders.

**206: `    """Read every .sch and .sym under root; print how many files get each verdict; write the report YAML."""`**

Its description.

**207: `    t0 = time.time()`**

The start time.

**208: `    files = sorted(p for p in root.rglob('*') if p.suffix in ('.sch', '.sym') and p.is_file())`**

Every file under the folder whose name ends in `.sch` or `.sym`, sorted. `rglob('*')` looks in all sub-folders.

**209: `    found = {name: [] for name in CFG['verdicts']}`**

An empty list of files for each verdict, in the YAML's order.

**210: `    for path in files:`**

For each file:

**211: `        text = path.read_text(errors='surrogateescape')`**

read it. `surrogateescape` keeps a byte that is not valid UTF-8 instead of stopping.

**212: `        name, detail = verdict(text)`**

Its verdict and detail.

**213: `        found[name].append(f'{path.relative_to(root)}  {detail}'.strip())`**

Add the file's name (from the folder down) and the detail to its verdict's list.

**214: `    secs = f'{time.time() - t0:.1f}'`**

The time taken, in seconds, one decimal.

**215: `    print(setTmplt(CFG['texts']['summary_head'], dict(files=len(files), root=root, secs=secs)))`**

Print the first line of the summary (template `summary_head`).

**216: `    for name, meaning in CFG['verdicts'].items():`**

For each verdict, in the YAML's order:

**217: `        print(setTmplt(CFG['texts']['summary_row'], dict(count=f'{len(found[name]):6d}', verdict=f'{name}: {meaning}')))`**

print how many files got it, with its meaning.

**218: `    report = Path(CFG['report'])`**

The report file, `out/xsch_parser/report.yaml` (from the YAML).

**219: `    report.parent.mkdir(parents=True, exist_ok=True)`**

Make its folder if it does not exist.

**220: `    keep = CFG['report_files']`**

How many file names to list per verdict (20, `report_files` in the YAML).

**221: `    summary = {name: dict(count=len(paths), meaning=CFG['verdicts'][name], files=paths[:keep]) for name, paths in found.items()}`**

For each verdict: its count, its meaning and the first 20 file names.

**222: `    report.write_text(yaml.safe_dump(dict(root=str(root), files=len(files), seconds=float(secs), verdicts=summary), sort_keys=False))`**

Write the report as YAML. (Written by `yaml.safe_dump`, not a template: it is data for programs, not text for people.)

**223: `    print(setTmplt(CFG['texts']['summary_end'], dict(report=report)))`**

Print where the report is.

**224: `    return found`**

Return the full lists, for a program that wants them.

#### `run` (line 227)

**227: `def run(text):`**

The example's chain of steps, used by the printed example and the debugger.

**228: `    """The example chain for one text: its tokens, its records, every record's key=value pairs, the round-trip checks."""`**

Its description.

**229: `    toks = tokens_of(text)`**

The tokens (line 135).

**230: `    items = parse(text)`**

The records (line 147).

**231: `    pairs = [attrs(i['prop']) for i in items]`**

Each record's `key=value` pairs (line 159); call 4 is the `C` record's.

**232: `    checks = round_trip(text, items)`**

The three checks (line 179).

**233: `    return checks`**

Their results.

### 8.8 The program

**236: `# ---- the program ----`**

A comment that starts the program part.

#### `main` (line 237)

**237: `def main():`**

What runs when the file is started as a program.

**238: `    """No path or a folder: check every file. A file (or --example, or --debug alone: the example): every step of reading it."""`**

Its description.

**239: `    ap = argparse.ArgumentParser(description='Reads xschem .sch and .sym files with PLY: docs/xsch_parser.md')`**

The command-line reader, with the program's one-line description.

**240: `    ap.add_argument('path', nargs='?', help='a .sch or .sym file: print every step of reading it; a folder: check every file in it '`**

The optional argument `path`: a file or a folder.

**241: `                                            '(default: the library of xsch_parser.yaml)')`**

The rest of its help text.

**242: `    ap.add_argument('--example', action='store_true', help="print every step of reading the YAML's example")`**

`--example`: print every step of reading the example of the YAML, without the debugger (used for section 6.3).

**243: `    ap.add_argument('--debug', action='store_true', help='then step through it in the debugger (without a file: the example)')`**

`--debug`: also step through it in the debugger.

**244: `    ap.add_argument('--stops', default=','.join(CFG['example']['stops']), help='functions to stop in, separated by commas')`**

`--stops`: the functions the debugger stops in, by default those of the YAML (`parse`, `round_trip`).

**245: `    a = ap.parse_args()`**

Read the command line.

**246: `    path = Path(a.path) if a.path else None`**

The path as a `Path`, or `None` without one.

**247: `    if not (a.debug or a.example) and (path is None or path.is_dir()): return check_tree(path or Path(CFG['library']))`**

No path, or a folder, and neither `--example` nor `--debug`: check every file (the library of the YAML when no path is given). The program ends there.

**248: `    text = path.read_text(errors='surrogateescape') if path else CFG['example']['text']`**

Otherwise the text: of the file given, or the YAML's example.

**249: `    stops = [s for s in a.stops.split(',') if s]`**

The names given to `--stops`, as a list.

**250: `    unknown = [s for s in stops if s not in sbs.def_lines(__file__)]`**

Those that are not functions of this program.

**251: `    if unknown: ap.error(f'no function {", ".join(unknown)}; there are: {", ".join(sbs.def_lines(__file__))}')`**

If there are any, stop with a message listing the functions there are.

**252: `    found = verdict(text)`**

The file's verdict.

**253: `    if found[0] in ('foreign', 'unsupported', 'error'): ap.exit(1, f'{found[0]}: {found[1]}\n')`**

A file that cannot be read cannot be shown step by step: print its verdict and detail, and stop (exit status 1).

**254: `    sbs.show_example(__file__, run, text, CFG, dict(chars=len(text)), dict(verdict=found[0]))`**

Print the example step by step (section 6.3); the head names the number of characters, the end the verdict.

**255: `    if a.debug: sbs.debug(__file__, run, text, stops, CFG['texts']['debug_head'])`**

With `--debug`, then run it again in the debugger.

**258: `if __name__ == '__main__':`**

Python sets `__name__` to `'__main__'` when the file is run as a program, not when it is imported.

**259: `    main()`**

Then run `main`.
