"""Location lookup: loc('verilog') -> Path. Names and paths come from paths.yaml, found in this
module's own folder, else the folder above. ${root} = that folder; ${name} = another entry."""
from pathlib import Path
from string import Template
import yaml

_HERE = Path(__file__).resolve().parent


def _root():
  for d in (_HERE, _HERE.parent):
    if (d / 'paths.yaml').is_file():
      return d
  raise FileNotFoundError(f'paths.yaml not in {_HERE} or {_HERE.parent}')


def table(root=None):
  """All names resolved to absolute Paths (entries may refer to each other in any order)."""
  root = Path(root) if root else _root()
  raw = yaml.safe_load((root / 'paths.yaml').read_text())
  done = {'root': str(root)}
  todo = dict(raw)
  while todo:
    progress = False
    for k, v in list(todo.items()):
      try:
        done[k] = str(Path(Template(str(v)).substitute(done)).expanduser())
      except KeyError:
        continue
      del todo[k]; progress = True
    if not progress:
      raise KeyError(f'paths.yaml: unresolved or circular names: {sorted(todo)}')
  return {k: Path(v) for k, v in done.items()}


def loc(name, root=None):
  return table(root)[name]
