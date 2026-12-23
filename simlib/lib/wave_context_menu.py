"""Shared label-panel right-click menu builder for digital wave canvases.

Ported out of verilogParse's and Swift/TwosCmplt's `show_label_context_menu`
methods (view and edit variants) once Tier 7 of the waveform-widget
consolidation left all four with ~90%-identical bodies: a delete action
(bulk-worded if the right-clicked wave is part of a multi-selection, else
single-worded), an optional duplicate action, a separator, then Move
Up/Move Down. Only the callables backing each action differ per file.

Unlike the other `wave_*.py` shared modules, this one *does* depend on Qt
(`QMenu`) -- menu construction is the thing being shared here, not pure
data/selection logic, so there's no way around it.

Deliberately NOT used by SimLib's `AnalogSubplotWidget.contextMenuEvent`:
that menu lists every wave in the label panel for individual delete (not
just the right-clicked one) and adds a "copy selected to new subplot"
action with no equivalent here, so its shape is a real UX difference, not
incidental duplication -- forcing it onto this builder would either lose
those features or bend the builder to fit one outlier caller.
"""

from __future__ import annotations

from typing import Callable, Sequence

from PySide6.QtWidgets import QMenu


def show_label_menu(parent, wave, global_pos, *, selected: Sequence,
                     delete_single_fn: Callable, delete_bulk_fn: Callable,
                     move_up_fn: Callable, move_down_fn: Callable,
                     duplicate_fn: Callable | None = None,
                     extra_actions: Sequence | None = None):
    """Build and show the standard label right-click menu for `wave`.

    `selected`: the current selection, already filtered to live waves (as
    each caller already did before this was extracted) -- used only for
    `len()` and an `in` check, so a set or list both work.
    `delete_single_fn`/`duplicate_fn`: called with the wave as their only
    argument. `delete_bulk_fn`/`move_up_fn`/`move_down_fn`: called with no
    arguments (they act on the canvas's current selection).
    `duplicate_fn=None` omits the duplicate action entirely (view-only
    canvases, or a wave type that isn't duplicable).
    `extra_actions`: [(text, fn)] added at the top, then a separator (wave_view.py's
    2-d bus groups: Hide, Show all, Expand/Collapse; 2026-11-19).
    """
    menu = QMenu(parent)
    for text, fn in extra_actions or ():
        act = menu.addAction(text)
        act.triggered.connect(lambda checked=False, f=fn: f())
    if extra_actions:
        menu.addSeparator()
    if len(selected) > 1 and wave in selected:
        act = menu.addAction(f'Delete {len(selected)} selected signals')
        act.triggered.connect(delete_bulk_fn)
    else:
        act = menu.addAction(f'Delete signal: {wave.label_text}')
        act.triggered.connect(lambda checked=False, w=wave: delete_single_fn(w))
    if duplicate_fn is not None:
        dup_act = menu.addAction(f'Duplicate: {wave.label_text}')
        dup_act.triggered.connect(lambda checked=False, w=wave: duplicate_fn(w))
    menu.addSeparator()
    move_up_act = menu.addAction('Move Up\tCtrl+Up')
    move_up_act.triggered.connect(move_up_fn)
    move_down_act = menu.addAction('Move Down\tCtrl+Down')
    move_down_act.triggered.connect(move_down_fn)
    menu.exec(global_pos)
