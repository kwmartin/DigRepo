"""
Parse .sym and .sch files back into descriptor dicts so the YAML can be
kept in sync after a user edits the generated files in xschem.
"""
import re

_SUPPLY_TYPES = {
    frozenset({'VDD', 'VSS'}):           'digital',
    frozenset({'VDDA', 'VSSA'}):         'analog',
    frozenset({'VDDH', 'VDDA', 'VSSA'}): 'analog_io',
}


# ── low-level parsers ─────────────────────────────────────────────────────────

def _parse_k_block(content):
    """Extract K{} block as {key: value} dict.  Values are stripped of quotes."""
    m = re.search(r'K \{([^}]*)\}', content, re.DOTALL)
    if not m:
        return {}
    attrs = {}
    for line in m.group(1).strip().splitlines():
        line = line.strip()
        if not line or '=' not in line:
            continue
        key, _, rest = line.partition('=')
        rest = rest.strip()
        attrs[key.strip()] = rest[1:-1] if rest.startswith('"') else rest
    return attrs


def _parse_pin_boxes(content):
    """Return layer-5 pin records sorted by pinnumb."""
    pins = []
    for m in re.finditer(
        r'B 5 ([\d.\-]+) ([\d.\-]+) ([\d.\-]+) ([\d.\-]+) \{([^}]*)\}',
        content,
    ):
        bx1, by1 = float(m.group(1)), float(m.group(2))
        bx2, by2 = float(m.group(3)), float(m.group(4))
        a = m.group(5)
        nm = re.search(r'name=([^\s}]+)', a)
        dm = re.search(r'dir=([^\s}]+)', a)
        pm = re.search(r'pinnumb=(\d+)', a)
        pins.append({
            'raw_name': nm.group(1) if nm else '',
            'dir':      dm.group(1) if dm else 'in',
            'pinnumb':  int(pm.group(1)) if pm else 0,
            'cx': (bx1 + bx2) / 2,
            'cy': (by1 + by2) / 2,
        })
    return sorted(pins, key=lambda p: p['pinnumb'])


def _parse_body_rect(content):
    """Return the layer-4 body rectangle (fill=false) or None."""
    for m in re.finditer(
        r'B 4 ([\d.\-]+) ([\d.\-]+) ([\d.\-]+) ([\d.\-]+) \{([^}]*)\}',
        content,
    ):
        if 'fill=false' in m.group(5):
            return {
                'x1': float(m.group(1)), 'y1': float(m.group(2)),
                'x2': float(m.group(3)), 'y2': float(m.group(4)),
            }
    return None


def _parse_name_text(content):
    """Return the hcenter=true text record (symbol name label) or None."""
    for m in re.finditer(
        r'T \{([^}]*)\} ([\d.\-]+) ([\d.\-]+) \d+ \d+ [\d.]+ [\d.]+ \{([^}]*)\}',
        content,
    ):
        if 'hcenter=true' in m.group(4):
            return {
                'text': m.group(1),
                'x': float(m.group(2)),
                'y': float(m.group(3)),
            }
    return None


def _parse_pin_name(display_name):
    """'DATA[7:0]' → ('DATA', 8);  'IN' → ('IN', 1)."""
    m = re.match(r'^([A-Za-z_][A-Za-z0-9_]*)\[(\d+):(\d+)\]$', display_name)
    if m:
        hi, lo = int(m.group(2)), int(m.group(3))
        return m.group(1), hi - lo + 1
    return display_name, 1


def _clean_coord(v):
    """Return int when v is a whole number, else float (cleaner YAML)."""
    i = int(v)
    return i if v == i else v


# ── public API ────────────────────────────────────────────────────────────────

def parse_sym_file(sym_path):
    """Parse a .sym file; return raw extracted data."""
    with open(sym_path) as f:
        content = f.read()
    return {
        'k_attrs':   _parse_k_block(content),
        'pins':      _parse_pin_boxes(content),
        'body':      _parse_body_rect(content),
        'name_text': _parse_name_text(content),
    }


def parse_sch_sym_origin(sch_path, tst_name):
    """Return (x, y) placement of TST_ symbol instance in the schematic, or (None, None)."""
    with open(sch_path) as f:
        content = f.read()
    # C {../sym/TST_INV.sym} 40 20 0 0 {attrs}
    m = re.search(
        r'C \{[^}]*' + re.escape(tst_name) + r'\.sym\} ([\d.\-]+) ([\d.\-]+)',
        content,
    )
    if m:
        return float(m.group(1)), float(m.group(2))
    return None, None


def rebuild_descriptor_from_sym(descriptor, sym_data, sch_x=None, sch_y=None):
    """
    Update descriptor in-place using freshly parsed .sym (and optionally .sch)
    data so the YAML stays in sync with what is actually on disk.
    Returns the modified descriptor.
    """
    k    = sym_data['k_attrs']
    pins = sym_data['pins']
    body = sym_data['body']
    nt   = sym_data['name_text']

    # ── supply_type from K{} extra ────────────────────────────────────────────
    extra_nets = frozenset(k.get('extra', '').split())
    descriptor['supply_type'] = next(
        (st for nets, st in _SUPPLY_TYPES.items() if nets == extra_nets),
        descriptor.get('supply_type', 'digital'),
    )

    # ── classify pins ─────────────────────────────────────────────────────────
    supply_raw   = ','.join(k.get('extra', '').split())   # 'VDD,VSS'
    input_pins   = []
    output_pins  = []
    supply_pin   = None
    for p in pins:
        if p['raw_name'] == supply_raw:
            supply_pin = p
        elif p['dir'] == 'out':
            output_pins.append(p)
        else:
            input_pins.append(p)

    # ── rebuild pins section ──────────────────────────────────────────────────
    def _pin_dict(p):
        base, nb = _parse_pin_name(p['raw_name'])
        return {'name': base, 'nbits': nb, 'pin_number': p['pinnumb']}

    descriptor['pins']['inputs']  = [_pin_dict(p) for p in input_pins]
    descriptor['pins']['outputs'] = [_pin_dict(p) for p in output_pins]
    if supply_pin:
        descriptor['pins']['supply'] = {
            'name':       supply_pin['raw_name'],
            'pin_number': supply_pin['pinnumb'],
        }

    # ── rebuild symbol geometry ───────────────────────────────────────────────
    if body:
        descriptor['symbol']['body'] = {
            k2: _clean_coord(v) for k2, v in body.items()
        }
    if nt:
        descriptor['symbol']['name_text'] = {
            'x': _clean_coord(nt['x']),
            'y': _clean_coord(nt['y']),
        }
    if sch_x is not None:
        descriptor['symbol']['schematic_sym_origin'] = {
            'x': _clean_coord(sch_x),
            'y': _clean_coord(sch_y),
        }

    # pin connection coordinates (box center = connection point)
    pins_geo = {}
    for p in pins:
        cx = _clean_coord(p['cx'])
        cy = _clean_coord(p['cy'])
        pins_geo[p['raw_name']] = {
            'connection': [cx, cy],
            'box_center': [cx, cy],
            'direction':  p['dir'],
        }
    descriptor['symbol']['pins'] = pins_geo

    # ── update xschem_globals ─────────────────────────────────────────────────
    if k:
        descriptor['xschem_globals'] = {
            'type':      k.get('type', 'subcircuit'),
            'format':    k.get('format', ''),
            'template':  k.get('template', ''),
            'extra':     k.get('extra', ''),
            'schematic': k.get('schematic', ''),
        }

    return descriptor
