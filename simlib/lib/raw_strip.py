"""Drop device-internal vectors from an ngspice binary raw file after a run.

`save all` (and `save allv`) also save every OSDI device's internal nodes,
named with '#' (`v(xosc.xph_bf[0].nmn1#di)`, `#si`, `#ge`). They are not
circuit nodes and are never displayed, but in TST_OSC_GF.raw they were 1038
of 1169 vectors (89 % of 60 MB). ngspice can't leave them out by itself, so
the file is rewritten without them right after the run: same header, same
time points and values for every vector kept, fewer columns.

The file is left as it is (and None returned) unless it is a single-plot
real binary raw whose data size matches its header exactly.

Plan: ~/.claude/plans/vectorized-marinating-snail.md (part 3, B).
"""
from __future__ import annotations

import os
import re
from pathlib import Path

import numpy as np

_VAR_RE = re.compile(r'^\s+(\d+)\s+(\S+)\s+(\S+)(.*)$')


def is_internal(name: str) -> bool:
    """A device-internal vector: its name contains '#'."""
    return '#' in name


def strip_internal(path) -> tuple[int, int, int, int] | None:
    """Rewrite `path` without device-internal vectors.

    Returns (vectors before, after, bytes before, after), or None when the
    file was left unchanged (nothing to drop, or a layout not handled here).
    """
    path = Path(path)
    blob = path.read_bytes()
    marker = b'Binary:\n'
    pos = blob.find(marker)
    if pos < 0:
        return None
    header = blob[:pos].decode('latin-1').split('\n')
    data = blob[pos + len(marker):]

    def field(key):
        for i, line in enumerate(header):
            if line.lower().startswith(key):
                return i, line.split(':', 1)[1].strip()
        return None, None

    _, flags = field('flags:')
    i_nv, nv = field('no. variables:')
    i_np, npts = field('no. points:')
    i_vars, _ = field('variables:')
    if None in (flags, i_nv, i_np, i_vars) or 'complex' in flags.lower():
        return None
    nv, npts = int(nv), int(npts)
    var_lines = header[i_vars + 1:i_vars + 1 + nv]
    parsed = [_VAR_RE.match(line) for line in var_lines]
    if len(parsed) != nv or not all(parsed):
        return None
    if len(data) != nv * npts * 8:
        return None                       # several plots, padding, or not float64
    keep = [k for k, m in enumerate(parsed) if k == 0 or not is_internal(m.group(2))]
    if len(keep) == nv:
        return None

    table = np.frombuffer(data, dtype='<f8').reshape(npts, nv)
    new_data = np.ascontiguousarray(table[:, keep]).tobytes()
    new_vars = [f'\t{j}\t{parsed[k].group(2)}\t{parsed[k].group(3)}{parsed[k].group(4)}'
                for j, k in enumerate(keep)]
    new_header = (header[:i_nv] + [f'No. Variables: {len(keep)}'] + header[i_nv + 1:i_vars + 1]
                  + new_vars + header[i_vars + 1 + nv:])
    out = '\n'.join(new_header).encode('latin-1') + marker + new_data

    tmp = path.with_name(path.name + '.strip_tmp')
    tmp.write_bytes(out)
    os.replace(tmp, path)
    return nv, len(keep), len(blob), len(out)
