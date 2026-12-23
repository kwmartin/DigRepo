"""Shared duplicate-in-place for editable digital wave rows.

Ported from Swift/TwosCmplt's tools/waveform_edit.py duplicate_selected_wave
(the only file that had this feature). Only applicable to editable
canvases -- view-only canvases have no comparable use for it (SimLib's
AnalogSubplotWidget has a related-but-different "copy N selected to a new
subplot" feature already; don't conflate the two).
"""

from __future__ import annotations

from wave_data_model import Segment, DigitalWaveRow


def duplicate_digital_row(original: DigitalWaveRow) -> DigitalWaveRow:
    """Deep-copy `original`'s segments into a new, independently-editable
    row named `<original>_copy`. The new row is not inserted into any wave
    list or wired into undo/selection -- callers own placement (e.g. right
    after the original) and any undo-push/select/repaint side effects."""
    new_wave = DigitalWaveRow(
        original.label_text + "_copy",
        [Segment(s.start, s.end, s.value) for s in original.segments],
        editable=True,
        nbits=original.nbits,
    )
    new_wave.fmt = original.fmt
    return new_wave
