from .tst_templates import (HEADER, K_BLOCK, BODY_RECT, PIN_BOX,
                             PIN_STUB, PIN_LABEL, NAME_LABEL, SUPPLY_LABEL, setTmpl)
from .sym_geometry import (compute_geometry, pin_display_name,
                            X_PIN_LEFT, X_BODY_LEFT, Y_NAME_TEXT,
                            Y_BODY_TOP, Y_FIRST_PIN, Y_PIN_SPACING)

SUPPLY_NAMES = {
    'digital':    'VDD,VSS',
    'analog':     'VDDA,VSSA',
    'analog_io':  'VDDH,VDDA,VSSA',
}

SUPPLY_EXTRA = {
    'digital':    'VDD VSS',
    'analog':     'VDDA VSSA',
    'analog_io':  'VDDH VDDA VSSA',
}


def generate_sym(descriptor):
    """Return complete .sym file content for the given descriptor dict."""
    name         = descriptor['name']
    supply_type  = descriptor['supply_type']
    inputs       = descriptor['pins']['inputs']
    outputs      = descriptor['pins']['outputs']

    geo          = compute_geometry(inputs, outputs)
    supply_name  = SUPPLY_NAMES[supply_type]
    supply_extra = SUPPLY_EXTRA[supply_type]

    fmt_str  = f"@spiceprefix@name @pinlist {supply_extra} @symname"
    tmpl_str = "name=X1 spiceprefix=X " + " ".join(
        f"{v}={v}" for v in supply_extra.split()
    )
    # Use the specific path format found in existing gated symbols
    sch_path = f"../std28_lib/diglib28/sch/{name}.sch"


    out = [HEADER]

    out.append(setTmpl(K_BLOCK, {
        'ktype':    'subcircuit',
        'fmt':      fmt_str,
        'tmpl':     tmpl_str,
        'extra':    supply_extra,
        'schematic': sch_path,
    }))

    out.append(setTmpl(BODY_RECT, {
        'x1': X_BODY_LEFT,        'y1': Y_BODY_TOP,
        'x2': geo['x_body_right'], 'y2': geo['y_body_bottom'],
    }))

    out.append(setTmpl(NAME_LABEL, {
        'name': '@name',
        'x': geo['name_x'], 'y': Y_NAME_TEXT,
    }))

    # Add @symname near bottom right, above the supply pin
    out.append(setTmpl(NAME_LABEL, {
        'name': '@symname',
        'x': geo['x_body_right'] - 25, 'y': geo['y_body_bottom'] - 15,
    }))

    for i, pin in enumerate(inputs):
        pin_y = Y_FIRST_PIN + i * Y_PIN_SPACING
        dname = pin_display_name(pin)
        out.append(setTmpl(PIN_BOX, {
            'bx1': X_PIN_LEFT - 2.5, 'by1': pin_y - 2.5,
            'bx2': X_PIN_LEFT + 2.5, 'by2': pin_y + 2.5,
            'name': dname, 'dir': 'in', 'num': pin['pin_number'],
        }))
        out.append(setTmpl(PIN_STUB, {
            'x1': X_PIN_LEFT, 'y1': pin_y,
            'x2': X_BODY_LEFT, 'y2': pin_y,
        }))
        out.append(setTmpl(PIN_LABEL, {
            'name': dname, 'x': X_BODY_LEFT + 2, 'y': pin_y, 'flip': 0,
        }))

    for j, pin in enumerate(outputs):
        pin_y = Y_FIRST_PIN + j * Y_PIN_SPACING
        dname = pin_display_name(pin)
        out.append(setTmpl(PIN_BOX, {
            'bx1': geo['x_pin_right'] - 2.5, 'by1': pin_y - 2.5,
            'bx2': geo['x_pin_right'] + 2.5, 'by2': pin_y + 2.5,
            'name': dname, 'dir': 'out', 'num': pin['pin_number'],
        }))
        out.append(setTmpl(PIN_STUB, {
            'x1': geo['x_pin_right'], 'y1': pin_y,
            'x2': geo['x_body_right'], 'y2': pin_y,
        }))
        out.append(setTmpl(PIN_LABEL, {
            'name': dname, 'x': geo['x_body_right'] - 2, 'y': pin_y, 'flip': 1,
        }))

    supply_y       = geo['supply_y']
    supply_pin_num = len(inputs) + len(outputs)
    out.append(setTmpl(PIN_BOX, {
        'bx1': X_PIN_LEFT - 2.5, 'by1': supply_y - 2.5,
        'bx2': X_PIN_LEFT + 2.5, 'by2': supply_y + 2.5,
        'name': supply_name, 'dir': 'in', 'num': supply_pin_num,
    }))
    out.append(setTmpl(PIN_STUB, {
        'x1': X_PIN_LEFT, 'y1': supply_y,
        'x2': X_BODY_LEFT, 'y2': supply_y,
    }))
    # Label sits just inside the bottom-left corner of the rectangle
    out.append(setTmpl(SUPPLY_LABEL, {
        'name': supply_name, 'x': X_BODY_LEFT, 'y': supply_y - 3,
    }))

    return ''.join(out)
