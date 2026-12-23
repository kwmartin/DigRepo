CHAR_WIDTH   = 5
MIN_BODY_W   = 60
X_PIN_LEFT   = 10
X_BODY_LEFT  = 20
Y_NAME_TEXT  = 10
Y_BODY_TOP   = 20
Y_FIRST_PIN  = 40
Y_PIN_SPACING = 20
STUB_LENGTH  = 10


def snap10(x):
    """Round x up to the nearest multiple of 10."""
    return int((x + 9) // 10) * 10


def pin_display_name(pin):
    """Return 'NAME' or 'NAME[N-1:0]' depending on nbits."""
    n = pin.get('nbits', 1)
    return f"{pin['name']}[{n-1}:0]" if n > 1 else pin['name']


def compute_geometry(inputs, outputs):
    """Return body bounds, pin coordinates, and label widths."""
    max_in_label  = max((len(pin_display_name(p)) for p in inputs),  default=0)
    max_out_label = max((len(pin_display_name(p)) for p in outputs), default=0)
    max_in_chars  = max_in_label  + 1
    max_out_chars = max_out_label + 1

    body_width = max(MIN_BODY_W - 20,
                     snap10(max_in_chars  * CHAR_WIDTH) +
                     snap10(max_out_chars * CHAR_WIDTH))


    n_rows  = max(len(inputs), len(outputs)) + 1
    body_height = n_rows * Y_PIN_SPACING

    x_body_right  = X_BODY_LEFT + body_width
    x_pin_right   = x_body_right + STUB_LENGTH
    y_body_bottom = Y_BODY_TOP + body_height
    name_x        = X_BODY_LEFT + body_width // 2
    supply_y      = y_body_bottom   # anchored to bottom-left corner

    return {
        'body_width':    body_width,
        'body_height':   body_height,
        'x_body_right':  x_body_right,
        'x_pin_right':   x_pin_right,
        'y_body_bottom': y_body_bottom,
        'name_x':        name_x,
        'supply_y':      supply_y,
        'max_in_label':  max_in_label,
    }


def compute_sch_sym_x(max_in_label):
    """Return the schematic x offset for the TST_ symbol instance."""
    return snap10(max_in_label * CHAR_WIDTH) + 30
