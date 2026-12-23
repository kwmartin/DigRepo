"""
fifo_transfer — deliver in-memory content between processes via Linux FIFOs.

Nothing is written to a real filesystem; data passes through the kernel pipe
buffer only.  Drop-in replacement for the temp-file pattern wherever you want
content to stay off disk.

Typical use
-----------
Launcher (consumer) side::

    from lib.fifo_transfer import FifoConsumer

    with FifoConsumer(['modelA', 'modelB']) as c:
        subprocess.Popen([sys.executable, 'helper.py'],
                         env={**os.environ, 'FIFO_DIR': c.fifo_dir})
        data = c.receive_all(timeout=10.0)
    # data = {'modelA': '...text...', 'modelB': '...text...'}

Helper (provider) side::

    from lib.fifo_transfer import FifoProvider

    p = FifoProvider(os.environ['FIFO_DIR'], ['modelA', 'modelB'])
    p.send('modelA', plaintext_str_or_bytes)
    p.send('modelB', plaintext_str_or_bytes)
"""

from .consumer import FifoConsumer
from .provider import FifoProvider

__all__ = ['FifoConsumer', 'FifoProvider']
