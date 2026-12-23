"""The changes of an iVerilog run counted during the simulation, per net bit and frame of periods (plan
~/.claude/plans/i-would-like-to-sorted-cupcake-of-c4c27f9c-0de3-46c5-9434-990d7cc309c7.md, 2026-12-17).

The Rust program vcd_count (/home/Dropbox/programming/Rust/TwosCmplt_Lib, src/bin/vcd_count.rs) reads the VCD
from a pipe while iVerilog runs and writes the folder DumpDir/TB_<M>Counts: header.json, the counts per frame
(bit.u32, count.u32, frame_ptr.u64; per signal sig.u32, sigcount.u32, sig_ptr.u64); verilogParse
vcd2swift.index_counts adds occ.json (each signal's scopes, as in TB_<M>Chngs.npz) and TB_<M>Map.json.

The power estimate (run_sim_ui._compute_digital_power_core) charges each change ½·C·VDD², C depending only on the
signal (and bit), never on the time, so a window's energy needs only how often each signal and bit changed in it.
CountChngs.window() gives that for the frames inside the window, counted by the same rules as the change list.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np


class CountChngs:
    def __init__(self, folder: str | Path):
        self.path = Path(folder)
        self.header = json.loads((self.path / 'header.json').read_text())
        self.occ = [[(list(ci), int(ni), int(nb)) for ci, ni, nb in o]
                    for o in json.loads((self.path / 'occ.json').read_text())]
        self.ids = [code for code, _w, _b in self.header['signals']]
        self.width = np.array([w for _c, w, _b in self.header['signals']], dtype=np.int64)
        self.bit0 = np.array([b for _c, _w, b in self.header['signals']], dtype=np.int64)
        self.frames = np.array(self.header['frames'], dtype=np.int64)
        self.start = float(self.header['start_per'])
        self.frame_per = float(self.header['frame_per'])
        rd = lambda n, t: np.fromfile(self.path / n, dtype=t)
        self.frame_ptr, self.sig_ptr = rd('frame_ptr.u64', '<u8'), rd('sig_ptr.u64', '<u8')
        # bit number -> signal
        self._sig_of_bit = np.repeat(np.arange(len(self.ids), dtype=np.int64), self.width)

    def _part(self, name: str, a: int, b: int) -> np.ndarray:
        """Entries a .. b-1 of a counts file. Only a window's part is read: with frames of one period the files of
        a long run are over 1 GB."""
        return np.fromfile(self.path / name, dtype='<u4', count=b - a, offset=4 * a)

    def snap(self, t_start_per: float, t_end_per: float) -> tuple[int, int, float, float]:
        """Frames k0 <= k < k1 nearest to [t_start_per, t_end_per), and their edges in periods. A window that
        starts before the first frame edge starts at it."""
        k0 = max(0, round((t_start_per - self.start) / self.frame_per))
        k1 = max(k0 + 1, round((t_end_per - self.start) / self.frame_per))
        return k0, k1, self.start + k0 * self.frame_per, self.start + k1 * self.frame_per

    def window(self, k0: int, k1: int):
        """For frames k0 <= k < k1: (node_for_idcode_scope, per_signal), with
        - node_for_idcode_scope {(circIndxs tuple, id_code): nodeIndx} of every signal of the run;
        - per_signal {id_code: (changes, {bit: changes of that bit})} of the signals that changed in the window:
          changes = instants at which any of its bits flipped (what a 1-bit or non-bus node is charged per)."""
        node_for_idcode_scope: dict[tuple[tuple[int, ...], Any], int] = {}
        for s, o in enumerate(self.occ):
            idc = self.ids[s]
            for ci, ni, _nb in o:
                node_for_idcode_scope[(tuple(ci), idc)] = ni
        sel = np.nonzero((self.frames >= k0) & (self.frames < k1))[0]
        bits, cnts, sigs, scnts = [], [], [], []
        for f in sel.tolist():
            a, b = int(self.frame_ptr[f]), int(self.frame_ptr[f + 1])
            bits.append(self._part('bit.u32', a, b)); cnts.append(self._part('count.u32', a, b))
            a, b = int(self.sig_ptr[f]), int(self.sig_ptr[f + 1])
            sigs.append(self._part('sig.u32', a, b)); scnts.append(self._part('sigcount.u32', a, b))
        per_signal: dict[Any, tuple[int, dict[int, int]]] = {}
        if not bits:
            return node_for_idcode_scope, per_signal
        nbits = int(self.header['nbits'])
        bit_tot = np.bincount(np.concatenate(bits), weights=np.concatenate(cnts), minlength=nbits).astype(np.int64)
        sig_tot = np.bincount(np.concatenate(sigs), weights=np.concatenate(scnts),
                              minlength=len(self.ids)).astype(np.int64)
        nzb = np.nonzero(bit_tot)[0]
        by_sig: dict[int, dict[int, int]] = {}
        for k, s in zip(nzb.tolist(), self._sig_of_bit[nzb].tolist()):
            by_sig.setdefault(s, {})[k - int(self.bit0[s])] = int(bit_tot[k])
        for s in np.nonzero(sig_tot)[0].tolist():
            if self.occ[s]:
                per_signal[self.ids[s]] = (int(sig_tot[s]), by_sig.get(s, {}))
        return node_for_idcode_scope, per_signal

def counts_dir(dump_dir: str | Path, module_name: str) -> Path:
    return Path(dump_dir) / f'TB_{module_name}Counts'


def is_complete(folder: Path) -> bool:
    return all((folder / n).exists() for n in ('header.json', 'occ.json', 'frame_ptr.u64', 'sig_ptr.u64'))

