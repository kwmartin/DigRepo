from pathlib import Path

import yaml

from analog_graph import AnalogDataPipeline, AnalogWaveRow


def _dat_value(v_str: str):
    """An int, or for X/Z (vcd_to_dat_files, 2026-11-14) the lower-case string:
    'x'/'z' for a scalar, a bit string such as '000z' for a bus."""
    try:
        return int(v_str)
    except ValueError:
        return v_str.lower()


def _read_points(path: Path) -> list[tuple[float, object]]:
    values: list[tuple[float, object]] = []
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            t_str, v_str = line.split()
            values.append((float(t_str), _dat_value(v_str)))
    return values


def load_dat_files(
    dat_yml_path: str,
    data_dir: str,
) -> tuple[float, float, list[dict], list[list[AnalogWaveRow]]]:
    """Read dat_files.yml and load all waveform data.

    Returns
    -------
    period_s      : clock period in seconds (from ``period_s`` key, default 1 ns)
    finish_s      : simulation end time in seconds
    digital_rows  : list of {'label': str, 'transitions_s': list[float]}, or for buses
                    and X/Z scalars {'label', 'nbits', 'values_s': [(time_s, value)]}
                    (value an int, or 'x'/'z'/a bit string)
    analog_groups : list of list[AnalogWaveRow], one inner list per subplot
    """
    with open(dat_yml_path) as f:
        cfg = yaml.safe_load(f)

    period_s = float(cfg.get('period_s', 1e-9))

    digital_rows: list[dict] = []
    for entry in cfg.get('digital', []):
        label = entry.get('label', '?')
        fname = entry.get('file', '')
        path  = Path(data_dir) / 'digital' / f'{fname}.dat'
        if not path.exists():
            continue
        nbits = int(entry.get('nbits', 1))
        if nbits > 1:
            # Bus signal: each line is "<time_s> <value>" (an explicit value at
            # that time), not a toggle -- unlike the scalar time-only format.
            row = {'label': label, 'nbits': nbits, 'values_s': _read_points(path)}
            if entry.get('dims'):        # a 2-d bus: [[15, 0], [23, 0]] (vcd_to_dat_files)
                row['dims'] = entry['dims']
            if entry.get('range'):       # declared [msb, lsb] (vcd_to_dat_files)
                row['range'] = entry['range']
                if entry.get('shown'):   # only these elements ticked in run_sim_ui: [3, 0]
                    row['shown'] = entry['shown']
            digital_rows.append(row)
        elif entry.get('values'):
            # Scalar with X/Z: "<time> <value>" pairs, value 0/1/x/z.
            digital_rows.append({'label': label, 'nbits': 1, 'values_s': _read_points(path)})
        else:
            init_val = int(entry.get('init', 0))
            transitions: list[float] = []
            with open(path) as fh:
                for line in fh:
                    line = line.strip()
                    if line:
                        transitions.append(float(line))
            digital_rows.append({'label': label, 'transitions_s': transitions, 'init': init_val})

    def _row_max_t(row: dict) -> float:
        if 'values_s' in row:
            return row['values_s'][-1][0] if row['values_s'] else 0.0
        return row['transitions_s'][-1] if row['transitions_s'] else 0.0

    max_t = max((_row_max_t(row) for row in digital_rows), default=0.0)
    finish_s = float(cfg.get('finish_s', max_t * 1.05 if max_t > 0 else 32e-9))

    analog_groups: list[list[AnalogWaveRow]] = []
    for group in cfg.get('analog', []):
        waves: list[AnalogWaveRow] = []
        for sig in group.get('signals', []):
            label = sig.get('label', '?')
            fname = sig.get('file', '')
            path  = Path(data_dir) / 'analog' / f'{fname}.dat'
            if not path.exists():
                continue
            pipeline = AnalogDataPipeline(str(path))
            if pipeline.valid:
                waves.append(AnalogWaveRow(label, pipeline))
        if waves:
            analog_groups.append(waves)

    return period_s, finish_s, digital_rows, analog_groups
