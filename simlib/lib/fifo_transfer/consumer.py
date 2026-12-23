"""
FifoConsumer — launcher/reader side of a FIFO-based transfer.

Creates one named pipe per logical name in a private temp directory under
/tmp (tmpfs on Linux — kernel memory, never hits disk).  One reader thread
per FIFO ensures both sides can open their ends in any order without
deadlocking.
"""

import os
import tempfile
import threading
import time


class FifoConsumer:
    """
    Create FIFOs, receive content from a FifoProvider running in a subprocess.

    Parameters
    ----------
    names    : list of logical names — one FIFO is created for each
    fifo_dir : directory for FIFO files; auto-created under /tmp if omitted
    encoding : decode received bytes to str with this codec; None → raw bytes
    """

    def __init__(self, names, *, fifo_dir=None, encoding='utf-8'):
        self._names    = list(names)
        self._encoding = encoding
        self._own_dir  = fifo_dir is None
        self._dir      = fifo_dir or tempfile.mkdtemp(prefix='fifo_xfr_')
        self._paths    = {
            n: os.path.join(self._dir, n + '.fifo')
            for n in self._names
        }
        for path in self._paths.values():
            os.mkfifo(path, 0o600)   # owner-only; no other user can open

    # ── public interface ──────────────────────────────────────────────────────

    @property
    def fifo_dir(self):
        """Directory containing the FIFOs — pass this to the subprocess."""
        return self._dir

    def receive_all(self, timeout=10.0):
        """
        Block until content for every name has arrived (or timeout expires).

        Each FIFO is read in its own daemon thread so the provider can write
        them in any order.  A thread blocks on open() until the provider opens
        the write end, then reads until EOF (provider closes the write end).

        Returns
        -------
        dict {name: str}   when encoding is set  (default)
        dict {name: bytes} when encoding=None

        Raises
        ------
        RuntimeError  if any FIFO read raises an exception
        TimeoutError  if not all items arrive within *timeout* seconds
        """
        results = {}
        errors  = {}
        lock    = threading.Lock()

        def _read_one(name, path):
            try:
                with open(path, 'rb') as fh:
                    raw = fh.read()
                value = raw.decode(self._encoding) if self._encoding else raw
                with lock:
                    results[name] = value
            except Exception as exc:
                with lock:
                    errors[name] = exc

        threads = [
            threading.Thread(target=_read_one, args=(n, self._paths[n]),
                             daemon=True, name=f'fifo-reader-{n}')
            for n in self._names
        ]
        for t in threads:
            t.start()

        # Join threads sharing a single deadline so the total wait is bounded.
        deadline = time.monotonic() + timeout
        for t in threads:
            remaining = max(0.0, deadline - time.monotonic())
            t.join(timeout=remaining)

        if errors:
            raise RuntimeError(f'Errors reading FIFOs: {errors}')
        missing = set(self._names) - set(results)
        if missing:
            raise TimeoutError(f'Timed out waiting for: {missing}')
        return results

    def cleanup(self):
        """Remove FIFO files and (if we created it) the temp directory."""
        for path in self._paths.values():
            try:
                os.unlink(path)
            except FileNotFoundError:
                pass
        if self._own_dir:
            try:
                os.rmdir(self._dir)
            except OSError:
                pass

    # ── context manager ───────────────────────────────────────────────────────

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.cleanup()
