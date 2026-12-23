"""pin_order.py — xschem .sym pin-order parser and pinOrder.yml maintenance.

Canonical port order is defined by sim_pinnumber attributes in xschem .sym files.
pinOrder.yml files (stored in <lib>/pin/ alongside each <lib>/sym/ directory) are
kept in sync with the sym files: if a sym file's sim_pinnumber values differ from
the stored yml entry, the yml is updated automatically.
"""
import re
from pathlib import Path

import yaml

# The C parser (libyaml) when PyYAML has it: same results, about 6x faster.
_LOADER = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)

# ─── internal helpers ────────────────────────────────────────────────────────

# xschem uses NAME[start..end] range notation for bus pins, e.g. INV[0..10].
_RANGE_RE = re.compile(r'^([A-Za-z0-9_]+)\[(\d+)\.\.(\d+)\]$')

# Verilog-style bus range notation some symbols use instead, e.g. D[7:0].
# Unlike xschem's native [start..end] (which drops the brackets when expanded:
# INV[0..10] -> INV0..INV10), a colon range keeps per-bit brackets on expansion
# (D[7:0] -> D[7]..D[0]) since that's the bracketed form these symbols' own
# generated netlists use per bit.
_COLON_RANGE_RE = re.compile(r'^([A-Za-z0-9_]+)\[(\d+):(\d+)\]$')


def _expand_ports(spec: str) -> list[str]:
    """Expand a port name spec to individual port names.

    Handles:
      'VDD,VSS'     → ['VDD', 'VSS']       (comma groups)
      'INV[0..10]'  → ['INV0'..'INV10']    (xschem bus range)
      'D[7:0]'      → ['D[7]'..'D[0]']     (Verilog-style bus range, either direction)
      'CLK'         → ['CLK']
    """
    result: list[str] = []
    for token in spec.split(','):
        token = token.strip()
        if not token:
            continue
        m = _RANGE_RE.match(token)
        if m:
            base  = m.group(1)
            start = int(m.group(2))
            end   = int(m.group(3))
            result.extend(f'{base}{i}' for i in range(start, end + 1))
            continue
        m = _COLON_RANGE_RE.match(token)
        if m:
            base = m.group(1)
            hi   = int(m.group(2))
            lo   = int(m.group(3))
            step = -1 if hi >= lo else 1
            result.extend(f'{base}[{i}]' for i in range(hi, lo + step, step))
            continue
        result.append(token)
    return result


# Matches any B … { … } block (pin or decoration).
_BLOCK_RE = re.compile(r'^B\b.*?\}$', re.MULTILINE | re.DOTALL)

# Matches box-decoration blocks (B 4 … {fill=false}).  We skip these.
_BOX_RE = re.compile(r'^\{fill=false\}$', re.MULTILINE)

# Within a pin block: extract name, dir, sim_pinnumber.
# Include [ ] . : in the name character class to capture bus notation, both
# xschem-native (INV[0..10]) and Verilog-style (D[7:0]).
_NAME_RE   = re.compile(r'name=([A-Za-z0-9_,~\[\]:.]+)')
_DIR_RE    = re.compile(r'\bdir=(in|out|inout)\b')
_SIMPIN_RE = re.compile(r'\b(?:sim_)?pinnumber=(\d+)\b')


# ─── public API ──────────────────────────────────────────────────────────────

def parse_sym_pin_order(
    sym_file: Path,
) -> tuple[list[str], dict[str, str]] | None:
    """Parse an xschem .sym file and return canonical port ordering.

    Returns ``(port_list, port_dirs)`` where:
    - ``port_list`` is the list of port names sorted by ``sim_pinnumber``,
      with comma-joined groups (e.g. ``VDD,VSS``) expanded into separate entries.
    - ``port_dirs`` maps each expanded port name to ``'in'``, ``'out'``, or
      ``'inout'``.

    Returns ``None`` if no ``sim_pinnumber`` annotations are found (not a
    standard xschem symbol with numbered pins).

    Only B-type blocks that are NOT box decorations (``{fill=false}``) are
    considered.
    """
    text = sym_file.read_text(errors='replace')

    pins: list[tuple[int, str, str]] = []  # (pinnumber, name_spec, dir)

    for block in _BLOCK_RE.finditer(text):
        body = block.group(0)

        # Skip box decorations
        attrs_start = body.find('{')
        if attrs_start == -1:
            continue
        attrs = body[attrs_start:]
        if _BOX_RE.search(attrs):
            continue

        m_name   = _NAME_RE.search(attrs)
        m_dir    = _DIR_RE.search(attrs)
        m_simpin = _SIMPIN_RE.search(attrs)

        if not (m_name and m_simpin):
            continue

        name_spec = m_name.group(1)
        direction = m_dir.group(1) if m_dir else 'in'
        pinnumber = int(m_simpin.group(1))
        pins.append((pinnumber, name_spec, direction))

    if not pins:
        return None

    pins.sort(key=lambda t: t[0])

    port_list: list[str] = []
    port_dirs: dict[str, str] = {}
    for _, name_spec, direction in pins:
        for port in _expand_ports(name_spec):
            port_list.append(port)
            port_dirs[port] = direction

    return port_list, port_dirs


def assign_pin_numbers(sym_file: Path) -> None:
    """Assign 0-indexed pinnumber= values to a freshly make_symbol'd .sym.

    xschem's make_symbol never writes a pinnumber/sim_pinnumber attribute,
    so a freshly-generated symbol always fails parse_sym_pin_order. Order:
    regular inputs (existing file order) -> outputs -> inout -> power
    pin(s) last, where a pin is "power" if its name= value contains a comma
    (e.g. VDD,VSS) -- the only comma-joined pin naming convention used in
    this codebase. Idempotent: a pin block that already has a pinnumber is
    left untouched.
    """
    text = sym_file.read_text(errors='replace')

    blocks = list(_BLOCK_RE.finditer(text))
    regular_in, outs, inouts, power = [], [], [], []

    for m in blocks:
        attrs_start = m.group(0).find('{')
        if attrs_start == -1:
            continue
        attrs = m.group(0)[attrs_start:]
        if _BOX_RE.search(attrs) or _SIMPIN_RE.search(attrs):
            continue
        m_name = _NAME_RE.search(attrs)
        if not m_name:
            continue
        m_dir = _DIR_RE.search(attrs)
        direction = m_dir.group(1) if m_dir else 'in'
        if ',' in m_name.group(1):
            power.append(m)
        elif direction == 'out':
            outs.append(m)
        elif direction == 'inout':
            inouts.append(m)
        else:
            regular_in.append(m)

    ordered = regular_in + outs + inouts + power
    if not ordered:
        return

    numbering = {id(m): n for n, m in enumerate(ordered)}
    edits = [(m.end() - 1, f' pinnumber={numbering[id(m)]}')
             for m in blocks if id(m) in numbering]
    edits.sort(key=lambda t: t[0], reverse=True)

    new_text = text
    for pos, snippet in edits:
        new_text = new_text[:pos] + snippet + new_text[pos:]

    if new_text != text:
        sym_file.write_text(new_text)


_PIN_YML: dict = {}    # {path: ((mtime_ns, size), {cell: ports})} -- load_pin_order_yml


def load_pin_order_yml(pin_yml: Path) -> dict[str, list[str]]:
    """Read a pinOrder.yml and return ``{cell_name: [port, ...]}``.

    pinOrder.yml entry format:  ``[[name, dir, pinnumber, []], ...]``
    Comma-joined power groups (``VDD,VSS``) in ``name`` are expanded.
    Returns an empty dict if the file does not exist. The result is kept and shared (do not modify it) until the
    file changes: start-up looks up every cell, and re-reading took 11.7 s for TST_CORDIC4 (2026-12-17).
    """
    if not pin_yml.exists():
        return {}
    st = pin_yml.stat()
    stamp = (st.st_mtime_ns, st.st_size)
    kept = _PIN_YML.get(str(pin_yml))
    if kept and kept[0] == stamp:
        return kept[1]
    with open(pin_yml, 'r') as fp:
        data = yaml.load(fp, Loader=_LOADER) or {}
    result: dict[str, list[str]] = {}
    for cell, entries in data.items():
        ports: list[str] = []
        for entry in (entries or []):
            name_spec = entry[0] if entry else ''
            ports.extend(_expand_ports(str(name_spec)))
        result[cell] = ports
    _PIN_YML[str(pin_yml)] = (stamp, result)
    return result


def save_pin_order_yml(
    pin_yml: Path,
    cell_name: str,
    ports: list[str],
    port_dirs: dict[str, str],
) -> None:
    """Update (or add) the entry for ``cell_name`` in ``pin_yml``.

    The entry format matches the existing convention used by ``getPinOrder.py``:
    ``[[name, dir_str, pinnumber, []], ...]`` sorted by pinnumber.

    Reads the existing file (creating it if absent), replaces the cell's entry,
    and writes back — preserving all other entries.
    """
    pin_yml.parent.mkdir(parents=True, exist_ok=True)

    # Load existing data (raw, preserving other cells)
    if pin_yml.exists():
        with open(pin_yml, 'r') as fp:
            data = yaml.load(fp, Loader=_LOADER) or {}
    else:
        data = {}

    # Reconstruct comma-joined groups: find which ports were originally together.
    # Since we've expanded VDD,VSS → [VDD, VSS], we need to know they came from
    # one pin group. We detect this by checking port_dirs and collapsing adjacent
    # ports that share the same direction and were not in the original port list
    # individually. Here we store them as individual entries (simpest safe form).
    entry = []
    for i, port in enumerate(ports, start=1):
        dir_str = port_dirs.get(port, 'in').capitalize()
        if dir_str == 'In':
            dir_str = 'Input'
        elif dir_str == 'Out':
            dir_str = 'Output'
        else:
            dir_str = dir_str.capitalize()
        entry.append([port, dir_str, i, []])

    data[cell_name] = entry

    with open(pin_yml, 'w') as fp:
        yaml.dump(data, fp, default_flow_style=False, sort_keys=False)
