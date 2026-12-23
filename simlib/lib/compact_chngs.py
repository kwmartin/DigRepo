"""The digital event list of an iVerilog run in compact form (designer 2026-12-01, plan
~/.claude/plans/now-deal-with-issue-tingly-dijkstra-of-ac9c6b70-9212-409a-a505-f3b8d5ba3332.md, alternative B).

verilogParse vcd2swift.py writes TB_<M>Chngs.npz next to TB_<M>Chngs.json: each VCD change once (signal
number, time, value) and, per signal, the scopes it appears in. Chngs.json repeats every change once per
scope as a dict (TST_LDI_RSNTR3: 10.9 M dicts, 1.42 GB, 11.5 s to json.load, 7.8 GB of memory).

CompactChngs iterates as exactly the dicts of Chngs.json, in the same order (so any code that only loops
over the list works unchanged), and window() gives the power estimate what it needs from the whole run
without building those dicts (run_sim_ui._compute_digital_power_core).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np


class CompactChngs:
    def __init__(self, path: str | Path):
        with np.load(path, allow_pickle=False) as z:
            self.sig = z['sig']
            self.t = z['t']
            self._val = z['val']
            # values over 63 bits (val holds 0 there), by change number
            self._big = {int(i): int(v) for i, v in zip(z['big_idx'], z['big_val'])}
            self.ids = [str(x) for x in z['ids']]
            occ = json.loads(str(z['occ']))
        # per signal: [(circIndxs list, nodeIndx, nbits), ...] in Chngs.json order
        self.occ = [[(list(ci), int(ni), int(nb)) for ci, ni, nb in o] for o in occ]
        self.path = Path(path)

    def value(self, k: int) -> int:
        return self._big[k] if k in self._big else int(self._val[k])

    def __len__(self) -> int:
        counts = np.array([len(o) for o in self.occ], dtype=np.int64)
        return int(counts[self.sig].sum()) if len(self.sig) else 0

    def _events(self, k: int):
        s = int(self.sig[k])
        val, t, idc = self.value(k), float(self.t[k]), self.ids[s]
        for ci, ni, nb in self.occ[s]:
            yield {'circIndxs': list(ci), 'nodeIndx': ni, 'value': val, 'updTm': t,
                   'nbits': nb, 'capac': 0, 'id_code': idc}

    def __iter__(self):
        for k in range(len(self.sig)):
            yield from self._events(k)

    def window(self, t_start_per: float, t_end_per: float, time_scale: float = 1.0):
        """What the single pass of _compute_digital_power_core collects, for a window
        t_start_per <= updTm * time_scale < t_end_per:
        (node_for_idcode_scope, first_t_by_idcode, pre_val, win_evs), with
        - node_for_idcode_scope {(circIndxs tuple, id_code): nodeIndx} of every signal that changes;
        - first_t_by_idcode {id_code: earliest updTm} (the dump snapshot);
        - pre_val {id_code: value of its latest change before the window} (the later in file order on
          a tie, as a stable sort by time orders them);
        - win_evs: the window's events as Chngs.json dicts, in file order."""
        node_for_idcode_scope: dict[tuple[tuple[int, ...], Any], int] = {}
        changed = np.unique(self.sig)
        for s in changed.tolist():
            idc = self.ids[s]
            for ci, ni, _nb in self.occ[s]:
                node_for_idcode_scope[(tuple(ci), idc)] = ni
        first = np.full(len(self.ids), np.inf)
        np.minimum.at(first, self.sig, self.t)
        first_t_by_idcode = {self.ids[s]: float(first[s]) for s in changed.tolist()}
        ts = self.t * time_scale
        before = np.nonzero(ts < t_start_per)[0]
        pre_val: dict[Any, Any] = {}
        if len(before):
            order = before[np.lexsort((before, self.t[before]))]   # by time, then file order
            sig_o = self.sig[order]
            # the last of each signal in that order: first in the reversed order
            _u, first_rev = np.unique(sig_o[::-1], return_index=True)
            for k in order[::-1][first_rev].tolist():
                pre_val[self.ids[int(self.sig[k])]] = self.value(k)
        inside = np.nonzero((ts >= t_start_per) & (ts < t_end_per))[0]
        win_evs = [ev for k in inside.tolist() for ev in self._events(k)]
        return node_for_idcode_scope, first_t_by_idcode, pre_val, win_evs
