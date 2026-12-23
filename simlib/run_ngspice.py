import subprocess
import shutil
import os
import re
import sys
import tempfile
import threading
from pathlib import Path
import yaml

from lib import mem_cap

# Matches ngspice .meas output lines: "varname  =  1.23456e-10"
# and print/echo output: "varname = 1.23456e-10"
_MEAS_RE = re.compile(
    r'^\s*(\w+)\s*=\s*([+-]?\d[\d.]*(?:[eE][+-]?\d+)?)',
    re.MULTILINE
)

# Matches:  .include [any/path/]<name>.mdl   (case-insensitive, any leading whitespace)
_INCLUDE_MDL_RE = re.compile(
    r'^\s*\.include\s+\S*?([A-Za-z0-9_]+)\.mdl\s*$',
    re.IGNORECASE | re.MULTILINE,
)

_HERE        = Path(__file__).resolve().parent
_HELPER      = _HERE / 'obfuscation' / 'src' / 'obfsc_decrypt_server.py'
_MODEL_NAMES = ['nmos', 'pmos', 'nmos_io', 'pmos_io']


def load_models(model_names=None, timeout=10.0):
    """Decrypt and return {name: plaintext_str} for model files.

    Data flows through kernel FIFO buffers only — never written to disk.
    Call once at startup and keep the returned dict in a module-level variable.
    """
    sys.path.insert(0, str(_HERE))
    from lib.fifo_transfer import FifoConsumer

    names = model_names if model_names is not None else _MODEL_NAMES
    if not any((_HERE / 'lib' / f'{name}.enc').is_file() for name in names):
        # A DigRepo copy has no encrypted model cards. Its benches use the compiled models (std28_models.inc)
        # and need none; only a bench with an `.include <name>.mdl` line would, and ngspice names that file.
        print('[run_ngspice] no encrypted model cards here: the compiled transistor models are used')
        return {}
    with FifoConsumer(names, encoding='utf-8') as consumer:
        subprocess.Popen(
            [sys.executable, str(_HELPER)],
            env={**os.environ, 'FIFO_DIR': consumer.fifo_dir},
            cwd=str(_HERE),          # key file path in .so is relative to SimLib root
            start_new_session=True,
        )
        return consumer.receive_all(timeout=timeout)


# Matches .inc / .include lines for relative-path resolution.
_INC_RE = re.compile(r'^(\s*\.inc(?:lude)?\s+)(\S+)(.*)', re.IGNORECASE | re.MULTILINE)


def _resolve_relative_incs(netlist_text: str, cwd: str | None) -> str:
    """Convert relative .inc/.include paths to absolute using cwd.

    ngspice resolves .inc paths against the input file's directory.  When the
    netlist is in a temp directory, relative paths like .inc TST_INVRTRS.spice
    won't resolve, so we rewrite them to absolute here.
    """
    if not cwd:
        return netlist_text
    base = Path(cwd)

    def _fix(m: re.Match) -> str:
        raw = m.group(2)
        p   = raw.strip("'\"")
        if p.startswith('/'):
            return m.group(0)
        if p.startswith('~'):
            return m.group(1) + str(Path(p).expanduser()) + m.group(3)
        return m.group(1) + str(base / p) + m.group(3)

    return _INC_RE.sub(_fix, netlist_text)


def run_batch_fifo(netlist_text, models, timeout=120, cwd=None, on_start=None, bench=None):
    """Run ngspice -b on netlist_text, delivering model parameters via per-model FIFOs.

    Each .include *.mdl line is replaced with .include <fifo_path> where
    fifo_path is a kernel FIFO written by a background thread.  Model text
    flows: Python RAM → FIFO kernel buffer → ngspice anonymous O_TMPFILE
    (no VFS path) → ngspice RAM.  Model parameters never appear on any named
    filesystem path.

    The main netlist (circuit topology only) is written to a regular temp file
    so ngspice uses its normal seekable-file code path — avoiding the
    first-line-skip bug that affects FIFO-as-top-level-input.

    Any .inc paths in the netlist are rewritten to absolute (using cwd) so
    they resolve correctly from the temp directory.

    cwd: working directory for the ngspice process.
    on_start: optional callable, given the ngspice Popen as soon as it starts
              (run_sim_ui keeps it so a long run can be stopped; killing it
              makes this function raise RuntimeError for the non-zero exit).
    bench: the test bench whose memory limit applies (lib/mem_cap.py; default: the name of the folder cwd).
    Returns (stdout, {meas_name: float}).
    Raises RuntimeError on non-zero ngspice exit (mem_cap.CapExceeded when stopped at the memory limit).
    """
    tmp_dir = tempfile.mkdtemp(prefix='ng_fifo_')
    try:
        # Create one named FIFO per model
        model_fifos: dict[str, str] = {}
        for name in models:
            path = os.path.join(tmp_dir, f'{name}.mdl')
            os.mkfifo(path)
            model_fifos[name] = path

        # Replace each .include *.mdl line with .include <fifo_path>
        def _to_fifo(m: re.Match) -> str:
            name = m.group(1).lower()
            if name not in model_fifos:
                return m.group(0)
            return f'.include {model_fifos[name]}'

        netlist_out = _resolve_relative_incs(
            _INCLUDE_MDL_RE.sub(_to_fifo, netlist_text),
            cwd,
        )

        # Start one daemon writer thread per model FIFO
        write_excs: list[Exception] = []
        threads: list[threading.Thread] = []
        for name, path in model_fifos.items():
            text = models[name]
            def _write(p: str = path, t: str = text) -> None:
                try:
                    with open(p, 'w') as fh:
                        fh.write(t)
                except Exception as exc:
                    write_excs.append(exc)
            th = threading.Thread(target=_write, daemon=True)
            th.start()
            threads.append(th)

        # Write main netlist (no model text) as a regular seekable file
        nb_path = os.path.join(tmp_dir, 'netlist.sp')
        with open(nb_path, 'w') as fh:
            fh.write(netlist_out)

        cap = mem_cap.wrap(['ngspice', '-b', nb_path], bench or Path(cwd or '.').resolve().name,
                           'The SPICE simulation')
        proc = subprocess.Popen(
            cap.cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=cwd,
        )
        if on_start is not None:
            on_start(proc)
        try:
            out, err = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.communicate()
            raise
        result = subprocess.CompletedProcess(proc.args, proc.returncode, out, err)

        # Unblock any writer threads ngspice didn't reach (early exit / error).
        # Opening each FIFO as a non-blocking reader lets the writer's open()
        # return; it then gets BrokenPipeError on write, which is expected.
        for path in model_fifos.values():
            try:
                fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
                os.close(fd)
            except OSError:
                pass
        for th in threads:
            th.join(timeout=2)

    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    if cap.tripped(result.returncode):
        raise mem_cap.CapExceeded(cap.bench, cap.what)
    if result.returncode != 0:
        raise RuntimeError(
            f"ngspice failed (exit {result.returncode}):\n{result.stderr}"
        )

    # Only surface writer errors when ngspice itself succeeded
    real_write_ercs = [e for e in write_excs if not isinstance(e, BrokenPipeError)]
    if real_write_ercs:
        raise real_write_ercs[0]

    return result.stdout, _parse_meas(result.stdout)


def run_batch(netlist_path, timeout=120):
    """Run ngspice -b and return (stdout, {meas_name: float}).

    The netlist's .control block must contain the tran command, a write
    command for the .raw file, and a source command for the measure script.
    Raises RuntimeError on non-zero exit.
    """
    result = subprocess.run(
        ['ngspice', '-b', str(netlist_path)],
        capture_output=True,
        text=True,
        timeout=timeout
    )
    if result.returncode != 0:
        breakpoint()
        raise RuntimeError(
            f"ngspice failed (exit {result.returncode}):\n{result.stderr}"
        )
    return result.stdout, _parse_meas(result.stdout)

def _parse_meas(stdout):
    return {m.group(1): float(m.group(2)) for m in _MEAS_RE.finditer(stdout)}


def save_results(results_file, gate, sim_kind, meas):
    """Merge meas dict into results_file under gate → sim_kind.

    Creates the file if it does not exist; updates existing entries in place.
    """
    path = Path(results_file)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {}
    if path.exists():
        with open(path) as f:
            data = yaml.safe_load(f) or {}
    data.setdefault(gate, {})[sim_kind] = dict(meas)
    with open(path, 'w') as f:
        yaml.dump(data, f, default_flow_style=False, sort_keys=False)


def load_results(results_file, gate, sim_kind=None):
    """Return saved measurements for gate (and optionally sim_kind).

    Returns the full gate dict when sim_kind is None, or just that
    simulation's measurement dict.  Returns {} if the key is missing.
    """
    with open(results_file) as f:
        data = yaml.safe_load(f) or {}
    gate_data = data.get(gate, {})
    return gate_data.get(sim_kind, {}) if sim_kind else gate_data

def fit_slew_linear(loads, slews):
    """
    Fit tslew = t0 + load * t2 using ordinary least squares.

    Args:
        loads: list of load values (x_i)
        slews: list of slew times (y_i), same length as loads

    Returns:
        (t0, t2) as a tuple.
    """
    if len(loads) != len(slews):
        raise ValueError("loads and slews must have the same length")
    n = len(loads)
    if n == 0:
        raise ValueError("loads and slews must be non-empty")

    # Compute the needed sums
    sum_x = sum(loads)
    sum_y = sum(slews)
    sum_x2 = sum(x * x for x in loads)
    sum_xy = sum(x * y for x, y in zip(loads, slews))

    # Least-squares formulas for y = a + b x
    denom = n * sum_x2 - sum_x * sum_x
    if denom == 0:
        raise ValueError("Cannot fit line: all load values are identical")

    t2 = (n * sum_xy - sum_x * sum_y) / denom
    t0 = (sum_y - t2 * sum_x) / n

    return (t0, t2)

class NgSpicePipe:
    def __init__(self, binary=None, spice_lib_dir='/usr/local/share/ngspice'):
        if binary is None:
            binary = shutil.which('ngspice') or '/usr/local/bin/ngspice'
        env = os.environ.copy()
        env['SPICE_LIB_DIR'] = spice_lib_dir
        self.ng = subprocess.Popen(
            [binary, '-p'],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=0,      # unbuffered — critical
            env=env
        )
        self._read_until_prompt()

    def _read_until_prompt(self):
        """Read characters until the ngspice prompt '-> ' is seen."""
        buf = ''
        while True:
            ch = self.ng.stdout.read(1)
            if not ch:
                break
            buf += ch
            if buf.endswith('-> '):
                break
        return buf

    def cmd(self, command):
        self.ng.stdin.write(command + '\n')
        self.ng.stdin.flush()
        return self._read_until_prompt()

    def quit(self):
        self.ng.stdin.write('quit\n')
        self.ng.stdin.flush()
        self.ng.wait()
