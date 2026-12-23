"""Shared row/wave multi-select state machine.

Used by SimLib's AnalogSubplotWidget and by verilogParse's/Swift's digital
WaveformCanvas classes -- previously near-line-for-line duplicated
independently in each. Generic over the item type: SimLib selects by
integer row index, the digital canvases select by WaveRow object identity
(both work unmodified since sets/dicts key on either fine).

Full model: plain click selects/toggles-off a single item; Ctrl+click
toggles add/remove and sets a new anchor; Shift+click range-selects from
the anchor to the clicked item (Ctrl+Shift unions the range into the
existing selection instead of replacing it). The anchor persists across
shift-clicks so repeated shift-clicks keep extending/shrinking from the
same starting point.
"""

from __future__ import annotations

from typing import Hashable, Sequence


def _remap_indices(items: set[int], src: int, dst: int) -> set[int]:
    """Remap a set of integer indices after moving an item from src to dst."""
    result = set()
    for i in items:
        if i == src:
            result.add(dst)
        elif src < dst:
            result.add(i - 1 if src < i <= dst else i)
        else:
            result.add(i + 1 if dst <= i < src else i)
    return result


class SelectionModel:
    def __init__(self):
        self._selected: set = set()
        self._anchor: Hashable | None = None

    @property
    def selected(self) -> set:
        return self._selected

    @property
    def anchor(self):
        return self._anchor

    def toggle(self, item, shift: bool, ctrl: bool = False,
               ordered_items: Sequence | None = None):
        """Apply one click's worth of selection state change.

        `ordered_items`: required for Shift-range-select when `item` is an
        object (not directly orderable, e.g. a WaveRow) -- supplies the
        list to locate the anchor/item's positions in and slice between
        them. Omit when `item` is already an integer index (e.g. SimLib's
        analog rows), where the range is just `range(lo, hi + 1)`.
        """
        if shift and self._anchor is not None:
            if ordered_items is not None:
                if self._anchor in ordered_items and item in ordered_items:
                    lo, hi = sorted((ordered_items.index(self._anchor),
                                      ordered_items.index(item)))
                    span = set(ordered_items[lo:hi + 1])
                else:
                    span = {item}
            else:
                lo, hi = sorted((self._anchor, item))
                span = set(range(lo, hi + 1))
            self._selected = (self._selected | span) if ctrl else span
            # anchor stays put on shift-click
        elif ctrl:
            if item in self._selected:
                self._selected.discard(item)
            else:
                self._selected.add(item)
            self._anchor = item
        else:
            if self._selected == {item}:
                self._selected.clear()
                self._anchor = None
            else:
                self._selected = {item}
                self._anchor = item

    def add(self, item):
        """Unconditionally add `item` to the selection without toggling it
        off if already present, and make it the new anchor. For callers
        that extend a selection via repeated clicks in a context where a
        second click on an already-selected item must not deselect it
        (e.g. Shift+click-add in a plot area, as opposed to toggle()'s
        Ctrl+click semantics of add-or-remove)."""
        self._selected.add(item)
        self._anchor = item

    def select_only(self, item):
        """Unconditionally select exactly this one item, with no
        toggle-off-on-reclick (unlike plain toggle() with shift=ctrl=False).
        For callers where re-clicking the same item mid-workflow (e.g. a
        plot-area click while editing that item) must never deselect it."""
        self._selected = {item}
        self._anchor = item

    def discard(self, item):
        """Remove one item from the selection (e.g. after deleting its row)."""
        self._selected.discard(item)
        if self._anchor == item:
            self._anchor = None

    def clear(self):
        self._selected.clear()
        self._anchor = None

    def remap_on_delete(self, index: int):
        """Index-based selections only: call after removing the item at
        `index` from the underlying list, to shift every remaining
        selected index above it down by one."""
        self._selected = {
            i - 1 if i > index else i for i in self._selected if i != index
        }
        if self._anchor is not None:
            if self._anchor == index:
                self._anchor = None
            elif self._anchor > index:
                self._anchor -= 1

    def remap_on_move(self, src: int, dst: int):
        """Index-based selections only: call after moving the item at
        `src` to `dst` in the underlying list."""
        self._selected = _remap_indices(self._selected, src, dst)
        if self._anchor is not None:
            tmp = _remap_indices({self._anchor}, src, dst)
            self._anchor = next(iter(tmp), None)

    def shift_indices(self, delta: int):
        """Index-based selections only: shift every selected index (and the
        anchor) by a constant delta. A keyboard-driven move_block_up/down
        (wave_reorder.py) moves the whole selected span -- contiguous or
        not -- by exactly one position via a single pop+insert, which
        shifts every previously-selected index uniformly by the same
        delta; that's a simpler transform than remap_on_move's general
        single-item src->dst case, so it gets its own method."""
        self._selected = {i + delta for i in self._selected}
        if self._anchor is not None:
            self._anchor += delta
