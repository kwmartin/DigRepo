"""Shared keyboard-driven block-reorder for row/wave lists.

Used by SimLib's AnalogSubplotWidget and the digital WaveformCanvas
classes -- ported from Swift/TwosCmplt's tools/wave_view.py and
tools/waveform_edit.py (previously byte-identical between those two
files), generalized to plain index lists so callers with either
object-identity-based selection (the digital canvases) or integer-index
selection (SimLib's analog subplot) can both use it.

Moves the whole selected span -- contiguous or not -- by exactly one
position via a single pop+insert of the row immediately above/below it.
That single-item pop+insert has a uniform side effect worth noting: every
previously-selected index shifts by exactly the same +-1 delta, which is
what makes SelectionModel.shift_indices() sufficient for index-based
callers instead of needing a general remap.
"""

from __future__ import annotations


def move_block_up(rows: list, indices: list[int]) -> bool:
    """Move the row(s) at `indices` up by one position. Mutates `rows` in
    place. `indices` must be pre-sorted ascending (e.g. sorted(selected)
    or sorted(i for i, r in enumerate(rows) if r in selected)). Returns
    False (no-op) if `indices` is empty or the topmost index is already
    at position 0."""
    if not indices or indices[0] == 0:
        return False
    above = rows.pop(indices[0] - 1)
    rows.insert(indices[-1], above)
    return True


def move_block_down(rows: list, indices: list[int]) -> bool:
    """Move the row(s) at `indices` down by one position. Mutates `rows`
    in place. Returns False (no-op) if `indices` is empty or the bottommost
    index is already at the end of `rows`."""
    if not indices or indices[-1] >= len(rows) - 1:
        return False
    below = rows.pop(indices[-1] + 1)
    rows.insert(indices[0], below)
    return True
