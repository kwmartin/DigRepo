"""
FifoProvider — helper/daemon side of a FIFO-based transfer.

Given the FIFO directory created by FifoConsumer, writes content into each
named pipe.  Each send() blocks on open() until the consumer's reader thread
opens its end, then writes all data and closes the pipe (signalling EOF so
the reader knows the transfer is complete).
"""

import os


class FifoProvider:
    """
    Write content to FIFOs that were created by a FifoConsumer.

    Parameters
    ----------
    fifo_dir : path received from FifoConsumer.fifo_dir (e.g. via FIFO_DIR env var)
    names    : same list of logical names used by the consumer
    """

    def __init__(self, fifo_dir, names):
        self._dir   = fifo_dir
        self._names = list(names)

    def send(self, name, data):
        """
        Send data for one named item.

        data may be str (encoded to UTF-8) or bytes.
        Blocks until the consumer has opened its read end, then writes and
        closes the pipe.  The close signals EOF to the reader.
        """
        if isinstance(data, str):
            data = data.encode('utf-8')
        path = os.path.join(self._dir, name + '.fifo')
        with open(path, 'wb') as fh:
            fh.write(data)

    def send_all(self, items):
        """
        Send all items in a dict {name: data}.

        Items are sent sequentially.  Because the consumer opens all read ends
        in parallel threads, the order here does not cause deadlock.
        """
        for name, data in items.items():
            self.send(name, data)
