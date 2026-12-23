"""Reads ngspice raw files (the simulation results) into numpy arrays, with no outside library.

A raw file is a text header (title, flags, number of variables and points, one line per variable), then the
marker line "Binary:" or "Values:", then the values: point by point, every variable of a point together.
Binary values are 8-byte floats (two per value when the flags say "complex"); "Values:" files hold them as text.

    from lib.raw_load import open_raw          (from SimLib's root; or `from raw_load import open_raw` with lib/ on sys.path)
    raw = open_raw(path)
    raw.get_trace_names()                      ['time', 'v(a)', ...]
    raw.get_trace('v(a)').get_wave(0)          the values, a numpy array

    vy lib/raw_load.py FILE.raw                print the header and the first values of every variable
    vy lib/raw_load.py --example               print every step for the small file of lib/raw_load.yaml
    vy lib/raw_load.py --example --debug       then step through it in Python's debugger

Replaces spicelib's RawRead (GPL-3.0), with the same calls (DigRepo licences plan, 2026-12-18). Only the first plot
of a file is read, as RawRead did. Settings and texts: lib/raw_load.yaml. Explained: docs/raw_load.md.
"""
from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path
from string import Template

import numpy as np
import yaml

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())
MARKERS = (b'Binary:\n', b'Values:\n')


class Trace:
    """One variable of the file: its name, its kind (time, voltage, current) and its values."""

    def __init__(self, name, kind, values):
        self.name = name
        self.whattype = kind
        self.data = values

    def get_wave(self, step=0):
        """The values. ngspice files have no steps (.step is LTspice's), so only step 0 exists."""
        if step != 0:
            raise IndexError(setTmplt(CFG['texts']['no_step'], {'step': step, 'name': self.name}))
        return self.data


def read_header(path):
    """(header lines, the marker found, the position of the first value) of the file at path."""
    with open(path, 'rb') as f:
        head = b''
        while True:
            chunk = f.read(1 << 20)
            head += chunk
            found = [(head.find(m), m) for m in MARKERS if head.find(m) >= 0]
            if found or not chunk:
                break
    if not found:
        raise ValueError(setTmplt(CFG['texts']['no_marker'], {'path': path}))
    pos, marker = min(found)
    lines = head[:pos].decode('latin-1').split('\n')
    return lines, marker, pos + len(marker)


def parse_header(lines):
    """({field: value} with lower-case fields, [(name, kind)] of the variables) from the header lines."""
    fields = {}
    for i, line in enumerate(lines):
        key, _, value = line.partition(':')
        if key.strip().lower() == 'variables':
            break
        fields[key.strip().lower()] = value.strip()
    count = int(fields['no. variables'])
    variables = [tuple(line.split()[1:3]) for line in lines[i + 1:i + 1 + count]]
    return fields, variables


def read_values(path, start, marker, points, count, cplx):
    """The values as a table: one row per point, one column per variable (complex if cplx)."""
    if marker == b'Binary:\n':
        per_value = 2 if cplx else 1
        flat = np.fromfile(path, dtype='<f8', count=points * count * per_value, offset=start)
        if flat.size < points * count * per_value:
            raise ValueError(setTmplt(CFG['texts']['short'], {'path': path, 'points': points, 'count': count}))
        if cplx:
            flat = flat.view('<c16')
        return flat.reshape(points, count)
    words = Path(path).read_bytes()[start:].decode('latin-1').split()
    per_point = count + 1                      # the point's number, then its values
    rows = [words[p * per_point + 1:(p + 1) * per_point] for p in range(points)]
    if cplx:
        return np.array([[complex(*map(float, w.split(','))) for w in row] for row in rows])
    return np.array(rows, dtype=float)


class RawRead:
    """An ngspice raw file, read at once. The calls are those of spicelib's RawRead that SimLib uses."""

    def __init__(self, path, traces_to_read='*', verbose=False, **_):
        lines, marker, start = read_header(path)
        self.fields, self.variables = parse_header(lines)
        points = int(self.fields['no. points'])
        cplx = 'complex' in self.fields.get('flags', '').lower()
        table = read_values(path, start, marker, points, len(self.variables), cplx)
        self.traces = {name: Trace(name, kind, table[:, k]) for k, (name, kind) in enumerate(self.variables)}
        self.folded = {name.casefold(): trace for name, trace in self.traces.items()}

    def get_trace_names(self):
        """The variable names, in the order of the file."""
        return [name for name, _ in self.variables]

    def get_trace(self, ref):
        """The Trace named ref (upper or lower case alike), or number ref (0 = the first variable, e.g. time)."""
        if isinstance(ref, int):
            return self.traces[self.variables[ref][0]]
        trace = self.traces.get(ref) or self.folded.get(ref.casefold())
        if trace is None:
            raise IndexError(setTmplt(CFG['texts']['no_trace'], {'ref': ref, 'names': self.get_trace_names()[:10]}))
        return trace


def open_raw(path, verbose: bool = False) -> RawRead:
    """The raw file at path, every variable read in one pass (the name is kept from the spicelib version)."""
    return RawRead(path)


def summary(raw, path):
    """The header fields and the first values of each variable, as text."""
    head = setTmplt(CFG['texts']['summary_head'], {'path': path, 'fields': raw.fields})
    rows = [setTmplt(CFG['texts']['summary_row'], {'name': n, 'kind': k, 'first': raw.get_trace(n).get_wave(0)[:3]})
            for n, k in raw.variables]
    return '\n'.join([head] + rows)


def example_file(top):
    """Writes the example of lib/raw_load.yaml as a binary raw file in folder top; returns its path."""
    ex = CFG['example']
    path = Path(top) / 'example.raw'
    table = np.array(ex['values'], dtype='<f8')
    path.write_bytes(ex['header'].encode('latin-1') + table.tobytes())
    return path


def show(a):
    """--example: print every step of reading the example; with --debug, then read it in the debugger."""
    for folder in CFG['step_by_step']:
        sys.path.insert(0, str((Path(__file__).parent / folder).resolve()))
    import step_by_step as sbs
    top = Path(tempfile.gettempdir()) / 'raw_load_example'      # the same folder each run: the same printout
    top.mkdir(exist_ok=True)
    path = example_file(top)
    print(summary(RawRead(path), path))
    sbs.show_example(__file__, open_raw, path, CFG, {}, {})
    if a.debug:
        stops = [s for s in a.stops.split(',') if s]
        sbs.debug(__file__, open_raw, path, stops, CFG['texts']['debug_head'])
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('raw', nargs='?', help='a raw file: print its header and first values')
    ap.add_argument('--example', action='store_true', help='print every step for the small file of lib/raw_load.yaml')
    ap.add_argument('--debug', action='store_true', help='with --example: then step through it in the debugger')
    ap.add_argument('--stops', default=','.join(CFG['example']['stops']), help='functions to stop in, comma-separated')
    a = ap.parse_args(argv)
    if a.example:
        return show(a)
    if not a.raw:
        ap.error(CFG['texts']['usage'])
    print(summary(open_raw(a.raw), a.raw))
    return 0


if __name__ == '__main__':
    sys.exit(main())
