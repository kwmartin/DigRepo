"""The yml file of a Swift or SPICE run, written by verilogParse's lib/sim_run.py (its document: docs/sim_run.md there).
iVerilog runs are recorded by makeTB.py itself."""
import importlib.util
import re
from pathlib import Path

from lib.verilog_flow import _GEN_VERILOG_TB_DIR, _SWIFT_CFG_PATH

_spec = importlib.util.spec_from_file_location('sim_run', _GEN_VERILOG_TB_DIR / 'lib' / 'sim_run.py')
sim_run = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sim_run)


def start_spice(project: Path, bench: str, deck: str, encrypted: dict) -> dict:
    return sim_run.start(project, bench, 'SPICE', **sim_run.spice_parts(deck, project, encrypted),
                         tools={'ngspice': sim_run.program(['ngspice', '--version'])})


def circuit_files(folder: Path, bench: str) -> list[Path]:
    """The bench's CircuitLib file and those of every cell named in it, down to the last."""
    todo, found = [bench], {}
    while todo:
        name = todo.pop()
        path = folder / f'{name}.yml'
        if name not in found and path.is_file():
            found[name] = path
            todo += set(re.findall(r'\b[A-Za-z]\w+\b', path.read_text())) - set(found)
    return [found[n] for n in sorted(found)]


def start_swift(project: Path, bench: str, spec: Path, runner: str, save_list: Path | None, power_models) -> dict:
    circuits = _SWIFT_CFG_PATH.parent / 'Resources' / 'CircuitLib'
    saved = sim_run.yaml.safe_load(save_list.read_text()) if save_list else ['everything']
    return sim_run.start(
        project, bench, 'Swift', inputs=sim_run.inputs(Path(spec)),
        circuit=[sim_run.file_entry(f) for f in circuit_files(circuits, bench)], models=[],
        settings={'power_models': sorted(map(str, power_models)), 'saved_signals': sorted(map(str, saved or [])),
                  'config': sim_run.file_entry(_SWIFT_CFG_PATH)['checksum']},
        tools={'SimRun': sim_run.file_entry(runner)['checksum']})


def finish(run: dict | None, ok: bool) -> None:
    if run is not None:
        sim_run.finish(run, ok)
