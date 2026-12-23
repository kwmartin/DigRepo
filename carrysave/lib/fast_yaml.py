"""Importing this module makes yaml.safe_load fast in the whole process, whoever calls it: libyaml's C loader (the same
data as the Python one), and a text over 50 KB parsed once and kept as a pickle in out/yaml_cache/, named by the text's
SHA-256, so a changed file is always parsed again. Arch Sim + Timing on TST_CORDIC4 spent about half of its Python time
parsing YAML (2026-12-17). The cache may be deleted at any time.
"""
import hashlib, os, pickle
from pathlib import Path
import yaml

CACHE = Path(__file__).resolve().parent.parent / 'out' / 'yaml_cache'
_LOADER = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)


def load(text):
  """yaml.safe_load(text)."""
  if not isinstance(text, str) or len(text) < 50_000:
    return yaml.load(text, Loader=_LOADER)
  f = CACHE / (hashlib.sha256(text.encode()).hexdigest() + '.pkl')
  try:
    return pickle.loads(f.read_bytes())
  except (OSError, EOFError, pickle.UnpicklingError):
    data = yaml.load(text, Loader=_LOADER)
  CACHE.mkdir(parents=True, exist_ok=True)
  part = f.with_suffix(f'.{os.getpid()}')      # renamed when complete: two processes may write it at once
  part.write_bytes(pickle.dumps(data, protocol=5))
  part.replace(f)
  return data


yaml.safe_load = load
