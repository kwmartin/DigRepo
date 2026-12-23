"""Display decimation of analog waveforms (min/max per equal-time bucket).

A time window [t_lo, t_hi] holding n samples is
  - returned as it is when n < RAW_LIMIT (2000);
  - otherwise split into `buckets` (1000) equal-time buckets, and each
    non-empty bucket gives its minimum and maximum sample in time order,
    so at most 2 * buckets points are drawn.  Peaks, glitches and edges are
    kept (unlike keeping every k-th sample), and buckets of equal *time*
    spread the points evenly across the screen even though ngspice's adaptive
    time steps crowd the samples onto the edges.
The samples just outside the window are included so a line drawn from the
result reaches the edges of the plot.

Plan: ~/.claude/plans/vectorized-marinating-snail.md (step 1; designer 2026-11-08).
"""
from __future__ import annotations

import numpy as np

BUCKETS = 1000
RAW_LIMIT = 2 * BUCKETS


def decimate(t: np.ndarray, y: np.ndarray, t_lo: float, t_hi: float,
             buckets: int = BUCKETS) -> tuple[np.ndarray, np.ndarray]:
    """Points to draw for the samples of (t, y) in [t_lo, t_hi]; t ascending."""
    n_all = len(t)
    if n_all == 0:
        return t[:0], y[:0]
    i0 = max(int(np.searchsorted(t, t_lo, side='left')) - 1, 0)
    i1 = min(int(np.searchsorted(t, t_hi, side='right')) + 1, n_all)
    if i1 - i0 < 2 * buckets or not t_hi > t_lo:
        return t[i0:i1], y[i0:i1]

    tw, yw = t[i0:i1], y[i0:i1]
    # bucket index of every sample; the outside samples clip to the end buckets
    bid = ((tw - t_lo) * (buckets / (t_hi - t_lo))).astype(np.int64)
    np.clip(bid, 0, buckets - 1, out=bid)
    # sorted by (bucket, y): first of each bucket = its argmin, last = its argmax
    order = np.lexsort((yw, bid))
    b_sorted = bid[order]
    starts = np.flatnonzero(np.r_[True, b_sorted[1:] != b_sorted[:-1]])
    ends = np.r_[starts[1:], len(order)] - 1
    i_min = order[starts]
    i_max = order[ends]
    keep = np.unique(np.concatenate((i_min, i_max, [0, len(tw) - 1])))
    return tw[keep], yw[keep]
