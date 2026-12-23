"""Shared label-elision helper for waveform viewers (analog + digital).

Waveform labels are dotted hierarchy paths like
'CNTRM8.TST_CNTRM8.CNTRM8.CNTR1.ND1', where everything before the last dot
is the instance/circuit-name prefix and the final segment is the actual
node/signal name. When a label doesn't fit the space available to display
it, only the prefix is ever shortened (replaced from the front with '...'
as needed) -- the node name at the end is never touched, so the reader can
always identify which signal a label refers to.
"""


def elide_hierarchical_label(text: str, available_width: float, fm) -> str:
    """Return `text`, shortened to fit `available_width` (per `fm`, a
    QFontMetrics) if needed. Only characters from the leading dot-separated
    circuit-name prefix are ever replaced (with a leading '...'); the
    trailing node name (the text after the last '.') is never altered,
    even if the result still doesn't fit."""
    if fm.horizontalAdvance(text) <= available_width:
        return text
    dot = text.rfind('.')
    if dot == -1:
        return text  # no circuit-name prefix to trim -- nothing we can do
    prefix, node_name = text[:dot], text[dot + 1:]
    for cut in range(1, len(prefix) + 1):
        remaining = prefix[cut:]
        candidate = f'...{remaining}.{node_name}' if remaining else f'...{node_name}'
        if fm.horizontalAdvance(candidate) <= available_width:
            return candidate
    return f'...{node_name}'
