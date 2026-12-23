"""Label compaction for generated xschem schematics (CarrySave doc/dsp_generate.md item 16, designer
2026-11-29), used by tools/dsp_schematic.py and tools/struct_schematic.py on every label before placement:
bit-blasted buses are rejoined into ranges and runs of one repeated net written k*NET, so
Z,Z,Z,Z,XR[19],...,XR[0] becomes 4*Z,XR[19:0]; C[0][23],...,C[0][0] becomes C[0][23:0] (2026-11-30). Plans
~/.claude/plans/amber-tidy-heron.md, simlib-generator-item15-layout.md.
"""
import re

# NAME may carry fixed earlier indices (C[0]); only the last bracket is the bit or range (designer 2026-11-30:
# C[0][23],...,C[0][0] -> C[0][23:0]). A range in an earlier index (C[15:0][23:0]) does not match: kept as written.
_BIT = re.compile(r'^([A-Za-z_]\w*(?:\[\d+\])*?)(?:\[(\d+)(?::(\d+))?\])?$')


def _items(lab):
  """A comma-separated xschem label as a list of items: ('b', NAME, i) one bus bit, ('s', NAME) a scalar net,
  ('o', TEXT) anything else (names with a range in an earlier index such as C[15:0][23:0], k*X), kept as
  written. A bus NAME may itself carry fixed indices: C[0][23] is bit 23 of bus C[0]."""
  out = []
  for part in lab.split(','):
    m = _BIT.match(part)
    if not m:
      out.append(('o', part))
    elif m[2] is None:
      out.append(('s', m[1]))
    else:
      a, b = int(m[2]), int(m[3] if m[3] is not None else m[2])
      step = -1 if a > b else 1
      out += [('b', m[1], i) for i in range(a, b + step, step)]
  return out


def _txt(it):
  return f'{it[1]}[{it[2]}]' if it[0] == 'b' else it[1]


def expand_label(lab):
  """The nets a label stands for, one per bit, in order (k*X repeated k times)."""
  nets = []
  for part in lab.split(','):
    m = re.match(r'^(\d+)\*(.+)$', part)
    k, part = (int(m[1]), m[2]) if m else (1, part)
    nets += [_txt(it) for it in _items(part)] * k
  return nets


def compact_label(lab):
  """Shortest equivalent label (designer 2026-11-29): consecutive bits of one bus -> NAME[hi:lo] (or [lo:hi]);
  a run of k >= 2 copies of one single net -> k*NET (single nets only, never groups). Sign extension
  XR[19],XR[19],XR[19],XR[19],XR[18],...,XR[0] -> 3*XR[19],XR[19:0]: the last copy starts the range.
  Expanding the result gives exactly the nets of the input (checked)."""
  its = _items(lab)
  parts, i, n = [], 0, len(its)
  while i < n:
    j = i
    while j + 1 < n and its[j + 1] == its[i]:
      j += 1
    k = j - i + 1                                     # copies of its[i]
    if k >= 2:
      nxt = its[j + 1] if j + 1 < n else None         # leave the last copy to a following range
      if its[i][0] == 'b' and nxt and nxt[0] == 'b' and nxt[1] == its[i][1] and abs(nxt[2] - its[i][2]) == 1:
        parts.append(f'{k - 1}*{_txt(its[i])}' if k > 2 else _txt(its[i]))
        i = j
      else:
        parts.append(f'{k}*{_txt(its[i])}')
        i = j + 1
      continue
    if its[i][0] != 'b':
      parts.append(_txt(its[i])); i += 1; continue
    nm, a = its[i][1], its[i][2]                       # a range of one bus, step -1 or +1
    j, step = i, None
    while j + 1 < n and its[j + 1][0] == 'b' and its[j + 1][1] == nm:
      d = its[j + 1][2] - its[j][2]
      if abs(d) != 1 or (step is not None and d != step):
        break
      if j + 2 < n and its[j + 2] == its[j + 1]:      # the next bit repeats: it starts a k*NET run
        break
      step = d; j += 1
    parts.append(f'{nm}[{a}:{its[j][2]}]' if j > i else _txt(its[i]))
    i = j + 1
  out = ','.join(parts)
  if expand_label(out) != expand_label(lab):
    raise ValueError(f'compact_label changed the nets: {lab!r} -> {out!r}')
  return out
