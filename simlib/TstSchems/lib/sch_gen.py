from .tst_templates import HEADER, COMPONENT, WIRE, setTmpl
from .sym_geometry import (compute_geometry, pin_display_name,
                            X_PIN_LEFT, Y_FIRST_PIN, Y_PIN_SPACING)

# ── Left-section layout (port declarations) ───────────────────────────────────
_X_IPIN     = 80   # ipin x (and lab_pin x for inputs)
_LEFT_STUB  = 20   # wire stub length in left column
_X_LAB      = _X_IPIN + _LEFT_STUB      # = 100  (lab_pin/opin right end for inputs)
_X_OUT_IPIN = 70   # lab_pin x for outputs (10 left of inputs — aligns label text)
_X_OUT_LAB  = _X_OUT_IPIN + _LEFT_STUB  # = 90   (opin x for outputs)
_LY_START   = 40   # y of supply row (topmost)
_LY_SPACE   = 20   # vertical spacing between rows (one grid snap = 20)

# ── Right-section layout (DUT symbol) ────────────────────────────────────────
_X_SYM    = 240   # DUT symbol origin x in schematic
_Y_SYM    = 50    # DUT symbol origin y in schematic
_IN_STUB  = 20    # wire stub from lab_pin to DUT input pin (left side)
_OUT_STUB = 20    # wire stub from DUT output pin to lab_pin (right side)

# Fallback offsets used when source pin data is not available
_FB_IN_X  = X_PIN_LEFT    # local x of input pins in generated TST_ sym


def _lab_sym(net_name):
    """lab_pin2 for bus nets (comma-separated), lab_pin for scalars."""
    return 'custom_devs/lab_pin2.sym' if ',' in net_name else 'custom_devs/lab1_pin.sym'


def _clean(v):
    """Return int if v is a whole number float, else leave as-is."""
    if isinstance(v, float):
        i = int(v)
        return i if v == float(i) else v
    return v


def generate_sch(descriptor):
    """Return complete .sch file content for the given descriptor dict."""
    name        = descriptor['name']
    inputs      = descriptor['pins']['inputs']
    outputs     = descriptor['pins']['outputs']
    supply_name = descriptor['pins']['supply']['name']

    geo = compute_geometry(inputs, outputs)

    # DUT symbol path: use source sym (avoids recursion); fall back to TST_ sym
    dut_sym = descriptor.get('_dut_sym_sch_path') or f"../sym/{name}.sym"

    # Source pin positions in the DUT's local coordinate system
    source_pins = {}
    if 'source' in descriptor:
        source_pins = descriptor['source'].get('pins', {})

    out  = [HEADER]
    ctr  = 0   # sequential instance counter for unique names

    def _dut_pin(net_name, fallback_local_x, fallback_local_y):
        """Return (pin_x, pin_y) in schematic space for a DUT pin."""
        sp = source_pins.get(net_name)
        if sp:
            return _X_SYM + _clean(sp['cx']), _Y_SYM + _clean(sp['cy'])
        return _X_SYM + fallback_local_x, _Y_SYM + fallback_local_y

    # ── RIGHT SECTION: DUT symbol with lab_pin stubs on every pin ────────────

    out.append(setTmpl(COMPONENT, {
        'sym':  dut_sym,
        'x': _X_SYM, 'y': _Y_SYM, 'rot': 0, 'flip': 0,
        'attrs': 'name=1',
    }))
    ctr += 1

    # Input pins: lab_pin stub to the left of each DUT input pin
    for i, pin in enumerate(inputs):
        dname  = pin_display_name(pin)
        fb_y   = Y_FIRST_PIN + i * Y_PIN_SPACING
        pin_x, pin_y = _dut_pin(pin['name'], _FB_IN_X, fb_y)
        lab_x  = pin_x - _IN_STUB
        lsym   = _lab_sym(dname)
        out.append(setTmpl(COMPONENT, {
            'sym': lsym, 'x': lab_x, 'y': pin_y, 'rot': 0, 'flip': 0,
            'attrs': f"name=p{ctr} lab={dname} pinnumber=1",
        }))
        ctr += 1
        out.append(setTmpl(WIRE, {
            'x1': lab_x, 'y1': pin_y, 'x2': pin_x, 'y2': pin_y,
            'lab': dname,
        }))

    # Output pins: wire from DUT output pin, lab_pin stub to the right
    fb_out_x = geo['x_pin_right']
    for j, pin in enumerate(outputs):
        dname  = pin_display_name(pin)
        fb_y   = Y_FIRST_PIN + j * Y_PIN_SPACING
        pin_x, pin_y = _dut_pin(pin['name'], fb_out_x, fb_y)
        lab_x  = pin_x + _OUT_STUB
        lsym   = _lab_sym(dname)
        out.append(setTmpl(WIRE, {
            'x1': pin_x, 'y1': pin_y, 'x2': lab_x, 'y2': pin_y,
            'lab': dname,
        }))
        out.append(setTmpl(COMPONENT, {
            'sym': lsym, 'x': lab_x, 'y': pin_y, 'rot': 0, 'flip': 1,
            'attrs': f"name=p{ctr} lab={dname} pinnumber=1",
        }))
        ctr += 1

    # Supply pin: lab_pin2 stub to the left of the DUT supply pin
    fb_sup_y = geo['supply_y']
    sup_x, sup_y = _dut_pin(supply_name, _FB_IN_X, fb_sup_y)
    sup_lab_x = sup_x - _IN_STUB
    out.append(setTmpl(COMPONENT, {
        'sym': 'custom_devs/lab_pin2.sym',
        'x': sup_lab_x, 'y': sup_y, 'rot': 0, 'flip': 0,
        'attrs': f"name=p{ctr} lab={supply_name} pinnumber=1",
    }))
    ctr += 1
    out.append(setTmpl(WIRE, {
        'x1': sup_lab_x, 'y1': sup_y, 'x2': sup_x, 'y2': sup_y,
        'lab': supply_name,
    }))

    # ── LEFT SECTION: port declarations (supply → inputs → gap → outputs) ────

    y = _LY_START

    # Supply ipin + stub + lab_pin2
    out.append(setTmpl(COMPONENT, {
        'sym': 'custom_devs/ipin.sym',
        'x': _X_IPIN, 'y': y, 'rot': 0, 'flip': 0,
        'attrs': f"name=p{ctr} lab={supply_name} pinnumber=0",
    }))
    ctr += 1
    out.append(setTmpl(WIRE, {
        'x1': _X_IPIN, 'y1': y, 'x2': _X_LAB, 'y2': y,
        'lab': supply_name,
    }))
    out.append(setTmpl(COMPONENT, {
        'sym': 'custom_devs/lab_pin2.sym',
        'x': _X_LAB, 'y': y, 'rot': 0, 'flip': 1,
        'attrs': f"name=p{ctr} lab={supply_name} pinnumber=1",
    }))
    ctr += 1
    y += _LY_SPACE

    # Input ipins + stubs + lab_pins
    for pin in inputs:
        dname = pin_display_name(pin)
        lsym  = _lab_sym(dname)
        out.append(setTmpl(COMPONENT, {
            'sym': 'custom_devs/ipin.sym',
            'x': _X_IPIN, 'y': y, 'rot': 0, 'flip': 0,
            'attrs': f"name=p{ctr} lab={dname} pinnumber=0",
        }))
        ctr += 1
        out.append(setTmpl(WIRE, {
            'x1': _X_IPIN, 'y1': y, 'x2': _X_LAB, 'y2': y,
            'lab': dname,
        }))
        out.append(setTmpl(COMPONENT, {
            'sym': lsym,
            'x': _X_LAB, 'y': y, 'rot': 0, 'flip': 1,
            'attrs': f"name=p{ctr} lab={dname} pinnumber=1",
        }))
        ctr += 1
        y += _LY_SPACE

    # One extra spacing gap (loop already advanced y by one _LY_SPACE after last input)
    y += _LY_SPACE

    # Output lab_pins + stubs + opins (shifted 10 left vs inputs to align label text)
    for pin in outputs:
        dname = pin_display_name(pin)
        lsym  = _lab_sym(dname)
        out.append(setTmpl(COMPONENT, {
            'sym': lsym,
            'x': _X_OUT_IPIN, 'y': y, 'rot': 0, 'flip': 0,
            'attrs': f"name=p{ctr} lab={dname} pinnumber=1",
        }))
        ctr += 1
        out.append(setTmpl(WIRE, {
            'x1': _X_OUT_IPIN, 'y1': y, 'x2': _X_OUT_LAB, 'y2': y,
            'lab': dname,
        }))
        out.append(setTmpl(COMPONENT, {
            'sym': 'custom_devs/opin.sym',
            'x': _X_OUT_LAB, 'y': y, 'rot': 0, 'flip': 0,
            'attrs': f"name=p{ctr} lab={dname} pinnumber=0",
        }))
        ctr += 1
        y += _LY_SPACE

    return ''.join(out)
