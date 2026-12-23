"""Shared snapshot-based undo/redo stack.

Ported from Swift/TwosCmplt's tools/waveform_edit.py (the only file that
had this feature) -- generalized to be agnostic of what a "snapshot"
actually contains, since verilogParse's and Swift's editable canvases
don't have identical document-state shapes. The owning canvas supplies
`snapshot_fn`/`restore_fn`; this class only owns the two stacks and the
push/undo/redo/depth-cap bookkeeping. No Qt dependency -- the canvas emits
its own `undo_changed`-style signal around calls into this class.
"""

from __future__ import annotations

from typing import Callable


class UndoStack:
    def __init__(self, snapshot_fn: Callable[[], object],
                 restore_fn: Callable[[object], None], max_depth: int = 100):
        self._snapshot_fn = snapshot_fn
        self._restore_fn = restore_fn
        self._max_depth = max_depth
        self._undo_stack: list = []
        self._redo_stack: list = []

    @property
    def can_undo(self) -> bool:
        return bool(self._undo_stack)

    @property
    def can_redo(self) -> bool:
        return bool(self._redo_stack)

    def push(self):
        """Record the current state as an undo point. Call BEFORE mutating,
        not after. Clears the redo stack, matching normal editor semantics
        (a fresh edit invalidates any previously-undone redo history)."""
        self._undo_stack.append(self._snapshot_fn())
        if len(self._undo_stack) > self._max_depth:
            self._undo_stack.pop(0)
        self._redo_stack.clear()

    def undo(self) -> bool:
        """Returns False (no-op) if there's nothing to undo."""
        if not self._undo_stack:
            return False
        self._redo_stack.append(self._snapshot_fn())
        snap = self._undo_stack.pop()
        self._restore_fn(snap)
        return True

    def redo(self) -> bool:
        """Returns False (no-op) if there's nothing to redo."""
        if not self._redo_stack:
            return False
        self._undo_stack.append(self._snapshot_fn())
        snap = self._redo_stack.pop()
        self._restore_fn(snap)
        return True
