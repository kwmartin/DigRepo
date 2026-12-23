import os
import pdb
from pathlib import Path

# Force pdb to load project .pdbrc
pdbrc = Path(__file__).resolve().parent / ".pdbrc"
os.environ["PDBRC"] = str(pdbrc)

def set_trace():
    pdb.set_trace()
