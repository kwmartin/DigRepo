import re
import numpy as np

BUFFER_POINTS      = 4000
BUFFER_MULTIPLIER  = 4

_UNIT_MAP = {'fs': 1e-15, 'ps': 1e-12, 'ns': 1e-9, 'us': 1e-6, 'ms': 1e-3, 's': 1.0}


class AnalogDataPipeline:

    def __init__(self, filepath: str, sample_step: float | None = None):
        self.sample_step = sample_step
        self.data: np.ndarray | None = None
        self.valid = False
        self._load(filepath)

    def _load(self, filepath: str):
        with open(filepath) as f:
            first = f.readline().strip()
        if first.startswith('time_step:'):
            ts_str = first.split(':', 1)[1].strip()
            m = re.match(r'([0-9.eE+\-]+)\s*([a-zA-Z]+)', ts_str)
            if m:
                val  = float(m.group(1))
                unit = m.group(2).lower()
                self.sample_step = val * _UNIT_MAP.get(unit, 1e-12)
            self.data = np.loadtxt(filepath, skiprows=1, dtype=np.float64)
        else:
            self.data = np.loadtxt(filepath, dtype=np.float64)
        self.valid = self.data is not None and len(self.data) > 0

    # The time span of the whole signal (AnalogSubplotWidget; without it the first buffer's end
    # was taken for the end of the run).
    @property
    def data_t_lo(self) -> float:
        return 0.0

    @property
    def data_t_hi(self) -> float:
        return (len(self.data) - 1) * self.sample_step

    def generate_buffer(
        self,
        start_sample:      int,
        n_visible_samples: int,
        buffer_points:     int = BUFFER_POINTS,
        buffer_multiplier: int = BUFFER_MULTIPLIER,
    ) -> tuple[np.ndarray, np.ndarray, bool]:

        if not self.valid or self.data is None:
            return np.array([]), np.array([]), False

        n_source   = n_visible_samples * buffer_multiplier
        end_sample = min(start_sample + n_source, len(self.data))
        source     = self.data[start_sample:end_sample]
        actual_n   = len(source)

        if actual_n <= buffer_points:
            y            = source.copy()
            decim_factor = 1
        else:
            chunk_size = actual_n // buffer_points
            n_chunks   = actual_n // chunk_size
            trimmed    = source[: n_chunks * chunk_size]
            y          = np.median(trimmed.reshape(n_chunks, chunk_size), axis=1)
            decim_factor = chunk_size

        x_step = self.sample_step * decim_factor
        x_start = start_sample * self.sample_step
        x = np.arange(len(y)) * x_step + x_start

        return x, y, True


class AnalogWaveRow:
    def __init__(self, label_text: str, pipeline: AnalogDataPipeline):
        self.label_text = label_text
        self.pipeline   = pipeline
        self.valid      = pipeline.valid


if __name__ == "__main__":
    SAMPLE_STEP      = 1e-12        # 1 ps
    FREQUENCY        = 100e6        # 100 MHz
    PTS_PER_PERIOD   = 1000
    VISIBLE_PERIODS  = 8

    pipeline = AnalogDataPipeline("smpl_100MHz.dat", SAMPLE_STEP)
    print(f"Loaded {len(pipeline.data):,} samples")

    n_visible = VISIBLE_PERIODS * PTS_PER_PERIOD
    x, y, ok  = pipeline.generate_buffer(0, n_visible)

    if ok:
        chunk_size = (n_visible * BUFFER_MULTIPLIER) // BUFFER_POINTS
        print(f"Buffer points  : {len(x)}")
        print(f"Median filter  : chunk size = {chunk_size}")
        print(f"x range        : {x[0]:.3e} s  to  {x[-1]:.3e} s")
        print(f"y range        : {y.min():.6f}  to  {y.max():.6f}")
