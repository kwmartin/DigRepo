# lib/raw_load.py: reading ngspice raw files without spicelib

`lib/raw_load.py` reads the result file of an ngspice simulation (a "raw" file) into numpy arrays: one array per saved variable
(time, node voltages, source currents). It replaced the outside library spicelib on 2026-12-18, because spicelib is under the
GPL-3.0 licence (DigRepo licences plan, `licenses/plan.md` in DigRepo). Paths here are relative to SimLib's root,
`/home/martin/IC_Design/Testbenches/NgSpice/SimLib`.

The example used throughout: a transient result of 3 time points and 3 variables (time, v(a), i(vdd)), written from
`lib/raw_load.yaml` (`example:`).

Contents

- [How to run it](#how-to-run-it)
- [1. The calculation in short](#1-the-calculation-in-short)
- [1.1 The raw file](#11-the-raw-file)
- [2. What every subroutine does](#2-what-every-subroutine-does)
- [3. How it was checked against spicelib](#3-how-it-was-checked-against-spicelib)
- [4. Stepping through the example](#4-stepping-through-the-example)
- [5. Words](#5-words)
- [6. Line by line](#6-line-by-line)

The reader has one simple step, so there are no separate sections per step.

## How to run it

From SimLib's root (`vy` is the designer's alias for the project's Python):

| Command | What it does |
|---|---|
| `vy lib/raw_load.py FILE.raw` | prints the file's header fields and the first 3 values of every variable |
| `vy lib/raw_load.py --example` | writes the 3-point example file, prints its summary, then every step with its variables |
| `vy lib/raw_load.py --example --debug` | the same, then reads the example in Python's debugger |
| `vy -m unittest tests/test_raw_load.py` | the 8 unit tests (binary and text values, real and complex, names in any case, errors) |

In a program:

```python
from lib.raw_load import open_raw            # from SimLib's root
raw = open_raw('result.raw')
t = raw.get_trace('time').get_wave(0)        # numpy array
v = raw.get_trace('V(OUT)').get_wave(0)      # upper or lower case alike
```

The five debugger commands needed first: `c` (go on to the next stop), `n` (next line), `p NAME` (print a variable), `r` (run to the
end of this function), `q` (quit).

## 1. The calculation in short

Input: the path of a raw file. Output: an object whose `get_trace(name).get_wave(0)` gives a variable's values.

| Step | Where | What happens | The example |
|---|---|---|---|
| 1 | `read_header` | reads the file's start until the line `Binary:` or `Values:` | the marker at byte 179; values start at byte 187 |
| 2 | `parse_header` | the header's fields, and the name and kind of every variable | 3 variables: (time, time), (v(a), voltage), (i(vdd), current) |
| 3 | `read_values` | the values as a table, one row per point, one column per variable | 3 × 3 floats, 9 in all |
| 4 | `RawRead.__init__` | one `Trace` per column, kept under its name and its lower-case name | `v(a)` → [0.0, 0.4, 0.8] |

### 1.1 The raw file

ngspice writes a text header, one field per line:

```
Title: * example
Date: today
Command: ngspice-46
Plotname: Transient Analysis
Flags: real
No. Variables: 3
No. Points: 3
Variables:
	0	time	time
	1	v(a)	voltage
	2	i(vdd)	current
Binary:
```

Then come the values, **point by point**: all variables of the first point, then all of the second, and so on. In a binary file
each value is an 8-byte float in little-endian order (the least significant byte first, as PCs store numbers); with `Flags:
complex` (an AC analysis) each value is two floats, real part then imaginary part. After `Values:` the same numbers are written
as text: each point's number, then its values, one per line ("re,im" when complex).

So the values form a table of `No. Points` rows and `No. Variables` columns, and one variable is one column. The reader reads the
whole table in one call (`np.fromfile`) and hands out each column as a view, so all variables share one block of memory, about
the file's size.

Where the example's numbers come from: the header above is 179 bytes long, so the marker `Binary:` starts at byte 179; with its
line break it is 8 bytes long, so the values start at 179 + 8 = 187. 3 points × 3 variables × 1 float = 9 floats of 8 bytes,
72 bytes. The file is 187 + 72 = 259 bytes.

Why not spicelib's other features: SimLib only ever used spicelib to read raw files (10 programs, all through `RawRead`,
`get_trace`, `get_wave` and `get_trace_names`). Those four calls are all this file provides, under the same names, so each
program needed only its import line changed.

## 2. What every subroutine does

### `Trace` (line 35)

One variable: `name`, `whattype` (its kind from the header) and `data` (its values). Same attribute names as spicelib's trace.

### `Trace.__init__` (line 38)

Stores the three.

### `Trace.get_wave` (line 43)

Returns the values. spicelib's version took a step number for LTspice's `.step` sweeps; ngspice has none, so only 0 is allowed
and anything else raises IndexError.

### `read_header` (line 50)

Reads the start of the file, 1 MiB at a time, until a marker line is found; returns the header lines, the marker and the position
of the first value. Raises ValueError for a file with no marker. The header is decoded as latin-1, which accepts every byte.

### `parse_header` (line 67)

Splits each header line at its first colon into a field and a value, until the line `Variables:`; then takes the name and kind
from each of the next `No. Variables` lines.

### `read_values` (line 80)

Binary: reads exactly `points × count` floats (twice as many if complex) with numpy, checks that the file had them all, and
reshapes them into the table without copying. Text: splits the rest of the file into words and converts them.

### `RawRead` (line 98)

The file. Same name and calls as spicelib's RawRead.

### `RawRead.__init__` (line 101)

Runs the three steps and builds two dictionaries of Traces: by exact name and by lower-case name. Accepts and ignores
spicelib's `traces_to_read` and `verbose` arguments, which some programs still pass.

### `RawRead.get_trace_names` (line 110)

The names in the file's order.

### `RawRead.get_trace` (line 114)

The Trace for a name (exact first, then in any case) or a number; IndexError if absent, as spicelib.

### `open_raw` (line 124)

`RawRead(path)`. Kept because most of SimLib calls it (it used to ask spicelib to read every trace in one pass, to avoid spicelib
re-reading the file for each trace).

### `summary` (line 129)

The text printed when the module is run with a file name.

### `example_file` (line 137)

Writes the example of lib/raw_load.yaml as a binary raw file.

### `show` (line 146)

`--example` and `--debug`, through `show_example` and `debug` of CarrySave's lib/step_by_step.py.

### `main` (line 162)

Reads the options and runs the example or prints a file's summary.

## 3. How it was checked against spicelib

On 2026-12-18, before spicelib was removed, both readers read the same files and every variable was compared value for value
(`np.array_equal`, same shape and number type), and also looked up in upper case. The comparison script was a scratch file.

| Files | Result |
|---|---|
| 5 made-up files: binary and text values, real and complex, and a file holding two plots | identical |
| 155 real ngspice raw files: all found under /home/martin/IC_Design/Testbenches, /home/Dropbox/programming/Python/CarrySave and /home/martin/.xschem/verilogParse (14.8 GB together, up to 4.8 GB each) | identical |
| 1 real file from 2022 without a `Command:` line (/home/martin/.xschem/verilogParse/simulations/greycnt.raw) | spicelib refused it; this reader reads it |

## 4. Stepping through the example

Start it with `vy lib/raw_load.py --example --debug`. The debugger stops first at the start of `open_raw`.

| Where you are | Type | You should see |
|---|---|---|
| start of `open_raw` (line 124) | `c` | stopped at line 52 of `read_header` |
| line 52 | `c` | stopped at line 52 again: Python counts the end of the `with` block as line 52 too |
| line 52 (second time) | `c` | stopped at line 82 of `read_values` |
| line 82 | `n` three times | at line 85 |
| line 85 | `p per_value, flat.size` | `(1, 9)` |
| line 85 | `r`, then `p __return__[1]` | `array([ 1.0e-12,  4.0e-01, -2.5e-06])`, the second point |
| anywhere | `q` | the debugger ends |

The printed example (`--example`); the file is written to the folder raw_load_example in the system's temporary folder:

<!-- output: --example -->
```
/tmp/raw_load_example/example.raw
  {'title': '* example', 'date': 'today', 'command': 'ngspice-46', 'plotname': 'Transient Analysis', 'flags': 'real', 'no. variables': '3', 'no. points': '3'}
  time (time): [0.e+00 1.e-12 2.e-12] ...
  v(a) (voltage): [0.  0.4 0.8] ...
  i(vdd) (current): [-1.0e-06 -2.5e-06 -4.0e-06] ...

The steps of reading the example (above: what the program prints for it). The names are the program's variables;
compare them in the debugger (--example --debug).

read_header (line 50): finds the marker line and splits the header into lines

       pos =          179   position of the marker line in the file (bytes from the start)

parse_header (line 67): the header fields and the variables

     count =            3   number of variables (from "No. Variables")
  variables = [['time', 'time'], ['v(a)', 'voltage'], ['i(vdd)', 'current']]   (name, kind) of each variable

read_values (line 80): the values, one row per point

     start =          187   position of the first value (pos + 8, the length of "Binary:" and its line break)
    points =            3   number of points (from "No. Points")
     count =            3   number of variables
  per_value =            1   8-byte floats per value (2 if complex)
```

## 5. Words

| Word | Meaning here |
|---|---|
| raw file | ngspice's result file: header, then the values of every saved variable at every point |
| variable, trace | one saved quantity, e.g. `v(a)` (voltage of node a) or `i(vdd)` (current through source vdd); spicelib calls it a trace |
| point | one time (transient) or one frequency (AC) at which all variables were saved |
| plot | one analysis in the file; a file can hold several, one after another; only the first is read |
| little-endian 8-byte float | a double-precision number stored least significant byte first, as PCs do (numpy `'<f8'`) |
| view | a numpy array that shows part of another array's memory without copying it |
| latin-1 | a text encoding with one character per byte |
| MiB | 1,048,576 bytes (2^20) |
| GPL-3.0 | a licence that requires work distributed together with the licensed code to be under the GPL too |

## 6. Line by line

**1: `"""Reads ngspice raw files (the simulation results) into numpy arrays, with no outside library.`**

Start of the docstring, the module's own description. Its first line says what it does.

**3: `A raw file is a text header (title, flags, number of variables and points, one line per variable), then the`**

What a raw file holds, in the order it is written: the header comes first.

**4: `marker line "Binary:" or "Values:", then the values: point by point, every variable of a point together.`**

The marker line separates header and values. Values are stored point by point: all variables of the first time point, then all of the second, and so on.

**5: `Binary values are 8-byte floats (two per value when the flags say "complex"); "Values:" files hold them as text.`**

In binary files each value is an 8-byte float ("double"); a complex value (AC analysis) is two of them, real part then imaginary part.

**7: ``    from lib.raw_load import open_raw          (from SimLib's root; or `from raw_load import open_raw` with lib/ on sys.path)``**

How other programs import it. SimLib's programs import `lib.raw_load` from SimLib's root; tests and the viewer put lib/ on sys.path and import `raw_load`.

**8: `    raw = open_raw(path)`**

open_raw reads the whole file.

**9: `    raw.get_trace_names()                      ['time', 'v(a)', ...]`**

The names of the variables, as written in the file.

**10: `    raw.get_trace('v(a)').get_wave(0)          the values, a numpy array`**

The values of one variable, as a numpy array.

**12: `    vy lib/raw_load.py FILE.raw                print the header and the first values of every variable`**

Run as a program with a file name: prints a short summary of that file.

**13: `    vy lib/raw_load.py --example               print every step for the small file of lib/raw_load.yaml`**

`--example` writes a 3-point file from lib/raw_load.yaml and prints each step of reading it.

**14: `    vy lib/raw_load.py --example --debug       then step through it in Python's debugger`**

`--debug` then reads the example again in Python's debugger.

**16: `Replaces spicelib's RawRead (GPL-3.0), with the same calls (DigRepo licences plan, 2026-12-18). Only the first plot`**

Why it exists: spicelib, the outside library used before, is under GPL-3.0; this reader has the same calls, so the programs that used spicelib needed only their import line changed.

**17: `of a file is read, as RawRead did. Settings and texts: lib/raw_load.yaml. Explained: docs/raw_load.md.`**

spicelib's RawRead also answered only from the first plot (a file can hold several analyses one after another).

**18: `"""`**

The docstring ends here.

**19: `from __future__ import annotations`**

Lets type hints name classes defined later in the file (here `-> RawRead` in line 124).

**21: `import argparse`**

`argparse` reads the command-line options.

**22: `import sys`**

`sys` gives `sys.exit` and `sys.path`.

**23: `import tempfile`**

`tempfile` makes the folder for the example file.

**24: `from pathlib import Path`**

`Path` is a file path: joined with `/`, read with `read_bytes()`.

**25: `from string import Template`**

`Template` fills `$name` places in the message texts.

**27: `import numpy as np`**

numpy, the array library; the values are numpy arrays.

**28: `import yaml`**

yaml reads lib/raw_load.yaml.

**30: `setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)`**

`setTmplt(text, dictionary)` fills every `$name` of a text from the dictionary (the designer's rule for generated text).

**31: `CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())`**

CFG, the settings and texts: lib/raw_load.yaml, found by changing this file's `.py` to `.yaml`.

**32: `MARKERS = (b'Binary:\n', b'Values:\n')`**

The two marker lines, as bytes, each with its line break. The values start right after one of them.

### `Trace` (line 35)

**35: `class Trace:`**

`Trace` is one variable. It has the attributes and the method of spicelib's trace that SimLib's programs use.

**36: `    """One variable of the file: its name, its kind (time, voltage, current) and its values."""`**

Its docstring.

### `Trace.__init__` (line 38)

**38: `    def __init__(self, name, kind, values):`**

Made from a name, a kind and the values.

**39: `        self.name = name`**

name, e.g. `v(a)`.

**40: `        self.whattype = kind`**

whattype, the kind written in the header (time, voltage, current, frequency); spicelib used the same name.

**41: `        self.data = values`**

data, the numpy array of values.

### `Trace.get_wave` (line 43)

**43: `    def get_wave(self, step=0):`**

`get_wave(step)` returns the values. `step` exists because spicelib had it; every caller passes 0.

**44: `        """The values. ngspice files have no steps (.step is LTspice's), so only step 0 exists."""`**

Its docstring. LTspice files can hold several runs of a `.step` sweep; ngspice files cannot.

**45: `        if step != 0:`**

A step other than 0 cannot exist in an ngspice file.

**46: `            raise IndexError(setTmplt(CFG['texts']['no_step'], {'step': step, 'name': self.name}))`**

So it is an error, with a message from `texts: no_step`. IndexError is the error spicelib raised for a missing trace or step.

**47: `        return self.data`**

The values (a view into the table of line 89, not a copy).

### `read_header` (line 50)

**50: `def read_header(path):`**

`read_header` finds where the header ends.

**51: `    """(header lines, the marker found, the position of the first value) of the file at path."""`**

Its docstring: it returns three things.

**52: `    with open(path, 'rb') as f:`**

Opens the file for reading bytes ('rb'); `with` closes it at the end of the block.

**53: `        head = b''`**

head, the bytes read so far.

**54: `        while True:`**

Repeats until the marker is found or the file ends.

**55: `            chunk = f.read(1 << 20)`**

Reads the next 1 MiB (1 << 20 = 1,048,576 bytes). One read is enough for most files; a header of 1169 variables is about 50 kB.

**56: `            head += chunk`**

Adds it to head.

**57: `            found = [(head.find(m), m) for m in MARKERS if head.find(m) >= 0]`**

found, each marker present in head with its position. `find` gives -1 when absent, so those are left out.

**58: `            if found or not chunk:`**

Stop when a marker is found, or when the read gave nothing (end of file).

**59: `                break`**

Leaves the loop.

**60: `    if not found:`**

No marker anywhere: not a raw file.

**61: `        raise ValueError(setTmplt(CFG['texts']['no_marker'], {'path': path}))`**

Error with the file's name (`texts: no_marker`).

**62: `    pos, marker = min(found)`**

If both markers occur, the earlier one is the real one (the other could be inside the values). `min` compares the positions first.

**63: `    lines = head[:pos].decode('latin-1').split('\n')`**

lines, the header as text lines. latin-1 turns every byte into one character, so no byte can cause a decoding error.

**64: `    return lines, marker, pos + len(marker)`**

Returns the lines, the marker, and the position of the first value: the marker's position plus its length (8 bytes for both markers).

### `parse_header` (line 67)

**67: `def parse_header(lines):`**

`parse_header` turns the header lines into a dictionary of fields and a list of variables.

**68: `    """({field: value} with lower-case fields, [(name, kind)] of the variables) from the header lines."""`**

Its docstring.

**69: `    fields = {}`**

fields, e.g. {'plotname': 'Transient Analysis', 'flags': 'real', 'no. points': '3'}.

**70: `    for i, line in enumerate(lines):`**

Goes through the lines with their numbers i.

**71: `        key, _, value = line.partition(':')`**

Splits a line at its first ':' into key and value, e.g. "No. Points: 3" into "No. Points" and " 3".

**72: `        if key.strip().lower() == 'variables':`**

The line "Variables:" ends the fields; the variable lines follow it.

**73: `            break`**

Leaves the loop with i at that line.

**74: `        fields[key.strip().lower()] = value.strip()`**

Stores the field, its key in lower case so that "No. Points" and "No. points" are the same.

**75: `    count = int(fields['no. variables'])`**

count, the number of variables.

**76: `    variables = [tuple(line.split()[1:3]) for line in lines[i + 1:i + 1 + count]]`**

variables: from each of the next count lines, e.g. "\t1\tv(a)\tvoltage", the 2nd and 3rd words: ('v(a)', 'voltage'). The first word is the variable's number.

**77: `    return fields, variables`**

Returns both.

### `read_values` (line 80)

**80: `def read_values(path, start, marker, points, count, cplx):`**

`read_values` reads the values into a table.

**81: `    """The values as a table: one row per point, one column per variable (complex if cplx)."""`**

Its docstring.

**82: `    if marker == b'Binary:\n':`**

Binary values.

**83: `        per_value = 2 if cplx else 1`**

per_value, 8-byte floats per value: 2 for complex (real and imaginary part), else 1.

**84: `        flat = np.fromfile(path, dtype='<f8', count=points * count * per_value, offset=start)`**

flat: numpy reads `points × count × per_value` floats straight from the file, starting at byte `start`. '<f8' is a little-endian 8-byte float, the layout ngspice writes on PCs.

**85: `        if flat.size < points * count * per_value:`**

Fewer floats than the header promises means the file ends early (e.g. a run that was stopped).

**86: `            raise ValueError(setTmplt(CFG['texts']['short'], {'path': path, 'points': points, 'count': count}))`**

Error, with the numbers the header gave (`texts: short`).

**87: `        if cplx:`**

For complex values,

**88: `            flat = flat.view('<c16')`**

each pair of floats is seen as one complex number ('<c16', 16 bytes), without copying.

**89: `        return flat.reshape(points, count)`**

The table: one row per point, one column per variable. `reshape` does not copy either; extra plots after these values are never read.

**90: `    words = Path(path).read_bytes()[start:].decode('latin-1').split()`**

Text values ("Values:"): the rest of the file, split into words at spaces and line breaks.

**91: `    per_point = count + 1                      # the point's number, then its values`**

Each point is written as its number followed by its count values.

**92: `    rows = [words[p * per_point + 1:(p + 1) * per_point] for p in range(points)]`**

rows, for each point the words of its values (the point's number, at the start, is skipped).

**93: `    if cplx:`**

For complex values,

**94: `        return np.array([[complex(*map(float, w.split(','))) for w in row] for row in rows])`**

each word is "real,imaginary"; it becomes one Python complex number.

**95: `    return np.array(rows, dtype=float)`**

For real values, the words become floats.

### `RawRead` (line 98)

**98: `class RawRead:`**

`RawRead` is the file, read at once; the name and the calls are spicelib's, so the programs needed only a new import line.

**99: `    """An ngspice raw file, read at once. The calls are those of spicelib's RawRead that SimLib uses."""`**

Its docstring.

### `RawRead.__init__` (line 101)

**101: `    def __init__(self, path, traces_to_read='*', verbose=False, **_):`**

Arguments `traces_to_read` and `verbose` are accepted and ignored: some programs pass them to spicelib's RawRead. `**_` accepts any other.

**102: `        lines, marker, start = read_header(path)`**

Finds the header and the start of the values.

**103: `        self.fields, self.variables = parse_header(lines)`**

fields and variables, kept on the object.

**104: `        points = int(self.fields['no. points'])`**

points, the number of points.

**105: `        cplx = 'complex' in self.fields.get('flags', '').lower()`**

cplx, true when the flags say "complex" (AC analysis).

**106: `        table = read_values(path, start, marker, points, len(self.variables), cplx)`**

table, the values.

**107: `        self.traces = {name: Trace(name, kind, table[:, k]) for k, (name, kind) in enumerate(self.variables)}`**

traces, {name: Trace}; each Trace gets column k of the table, a view, so all variables share one block of memory.

**108: `        self.folded = {name.casefold(): trace for name, trace in self.traces.items()}`**

folded, the same traces under their names in lower case (casefold), for lookups in any case.

### `RawRead.get_trace_names` (line 110)

**110: `    def get_trace_names(self):`**

`get_trace_names` lists the variable names.

**111: `        """The variable names, in the order of the file."""`**

Its docstring.

**112: `        return [name for name, _ in self.variables]`**

The names, from the header's order.

### `RawRead.get_trace` (line 114)

**114: `    def get_trace(self, ref):`**

`get_trace` finds one variable.

**115: `        """The Trace named ref (upper or lower case alike), or number ref (0 = the first variable, e.g. time)."""`**

Its docstring.

**116: `        if isinstance(ref, int):`**

A number instead of a name:

**117: `            return self.traces[self.variables[ref][0]]`**

the variable at that place (0 is the first, e.g. time).

**118: `        trace = self.traces.get(ref) or self.folded.get(ref.casefold())`**

The exact name, else the name in any case (spicelib's RawRead also ignored case).

**119: `        if trace is None:`**

Neither:

**120: `            raise IndexError(setTmplt(CFG['texts']['no_trace'], {'ref': ref, 'names': self.get_trace_names()[:10]}))`**

an IndexError (as spicelib raised), with the first 10 names to help find the right one.

**121: `        return trace`**

The Trace.

### `open_raw` (line 124)

**124: `def open_raw(path, verbose: bool = False) -> RawRead:`**

`open_raw` is the call most of SimLib uses.

**125: `    """The raw file at path, every variable read in one pass (the name is kept from the spicelib version)."""`**

Its docstring. With spicelib, `open_raw` asked it to read all traces in one pass; this reader always does.

**126: `    return RawRead(path)`**

The file, read.

### `summary` (line 129)

**129: `def summary(raw, path):`**

`summary` makes the text printed for `vy lib/raw_load.py FILE.raw`.

**130: `    """The header fields and the first values of each variable, as text."""`**

Its docstring.

**131: `    head = setTmplt(CFG['texts']['summary_head'], {'path': path, 'fields': raw.fields})`**

The first line holds the path, the second the header fields (`texts: summary_head`).

**132: `    rows = [setTmplt(CFG['texts']['summary_row'], {'name': n, 'kind': k, 'first': raw.get_trace(n).get_wave(0)[:3]})`**

One line per variable with its name, kind and first 3 values (`texts: summary_row`),

**133: `            for n, k in raw.variables]`**

for each variable in the file's order.

**134: `    return '\n'.join([head] + rows)`**

All lines joined.

### `example_file` (line 137)

**137: `def example_file(top):`**

`example_file` writes the example raw file.

**138: `    """Writes the example of lib/raw_load.yaml as a binary raw file in folder top; returns its path."""`**

Its docstring.

**139: `    ex = CFG['example']`**

ex, the `example:` part of lib/raw_load.yaml.

**140: `    path = Path(top) / 'example.raw'`**

path, example.raw in the folder top.

**141: `    table = np.array(ex['values'], dtype='<f8')`**

table, the example values (3 points × 3 variables) as little-endian 8-byte floats.

**142: `    path.write_bytes(ex['header'].encode('latin-1') + table.tobytes())`**

The header text, then the values row by row: the layout ngspice writes.

**143: `    return path`**

Returns its path.

### `show` (line 146)

**146: `def show(a):`**

`show` runs `--example` and `--debug`.

**147: `    """--example: print every step of reading the example; with --debug, then read it in the debugger."""`**

Its docstring.

**148: `    for folder in CFG['step_by_step']:`**

The folders of `step_by_step:` in lib/raw_load.yaml (DigRepo's copy of CarrySave's lib/, then CarrySave itself)

**149: `        sys.path.insert(0, str((Path(__file__).parent / folder).resolve()))`**

are put first on Python's search path.

**150: `    import step_by_step as sbs`**

step_by_step (CarrySave lib/step_by_step.py) prints the steps and runs the debugger.

**151: `    top = Path(tempfile.gettempdir()) / 'raw_load_example'      # the same folder each run: the same printout`**

top, the folder raw_load_example in the system's temporary folder (/tmp on Linux): the same each run, so the printout is the same each run.

**152: `    top.mkdir(exist_ok=True)`**

Makes it if it is not there yet.

**153: `    path = example_file(top)`**

path, the example file, written into it.

**154: `    print(summary(RawRead(path), path))`**

Prints the summary of the example.

**155: `    sbs.show_example(__file__, open_raw, path, CFG, {}, {})`**

`show_example` runs `open_raw(path)`, records the variables of each function listed in `example: steps:`, and prints them with their meanings.

**156: `    if a.debug:`**

Only with `--debug`:

**157: `        stops = [s for s in a.stops.split(',') if s]`**

the functions to stop in, from `--stops` (default read_header,read_values from `example: stops:`).

**158: `        sbs.debug(__file__, open_raw, path, stops, CFG['texts']['debug_head'])`**

Runs `open_raw(path)` in Python's debugger, stopped at its start and in each stop function.

**159: `    return 0`**

Exit code 0.

### `main` (line 162)

**162: `def main(argv=None):`**

`main` reads the options.

**163: `    ap = argparse.ArgumentParser()`**

The option reader.

**164: `    ap.add_argument('raw', nargs='?', help='a raw file: print its header and first values')`**

An optional file name.

**165: `    ap.add_argument('--example', action='store_true', help='print every step for the small file of lib/raw_load.yaml')`**

`--example`.

**166: `    ap.add_argument('--debug', action='store_true', help='with --example: then step through it in the debugger')`**

`--debug`.

**167: `    ap.add_argument('--stops', default=','.join(CFG['example']['stops']), help='functions to stop in, comma-separated')`**

`--stops`.

**168: `    a = ap.parse_args(argv)`**

a holds the options.

**169: `    if a.example:`**

With `--example`,

**170: `        return show(a)`**

only the example is run.

**171: `    if not a.raw:`**

Without a file name either:

**172: `        ap.error(CFG['texts']['usage'])`**

prints the usage line (`texts: usage`) and stops with exit code 2.

**173: `    print(summary(open_raw(a.raw), a.raw))`**

Prints the summary of the file.

**174: `    return 0`**

Exit code 0.

**177: `if __name__ == '__main__':`**

True when the file is run as a program, not imported.

**178: `    sys.exit(main())`**

Runs main and passes its result to the shell as the exit code.
