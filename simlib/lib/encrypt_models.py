# launcher.py
from pathlib import Path
import sys
from time import time

# ── path setup ────────────────────────────────────────────────────────────────
_SCRIPT_DIR   = Path(__file__).resolve().parent
_NGSPICE_ROOT = _SCRIPT_DIR.parent              # .../NgSpice/
_LIB_DIR      = _SCRIPT_DIR / 'lib'

# PySide6 and other packages live in a non-standard venv; keep consistent with view_waveforms.py
_VENV_SITE = '/home/Dropbox/programming/Python/lib/venv312/lib/python3.12/site-packages'
if _VENV_SITE not in sys.path:
    sys.path.insert(0, _VENV_SITE)
# Insert _SCRIPT_DIR last so it lands at index 0, ensuring our lib/ package
# is found before any same-named package elsewhere on the path.
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

from string import Template

import glbls
from glbls import rd_file, wrt_file, rd_yml, wrt_yml, sv2glbls, rfsh_glbls
from enc_dec import enc_sha256, dec_sha256
import hashlib

def md5_file(path: str, chunk_size: int = 4096) -> str:
    """Return the hex MD5 digest of the file at `path`."""
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(chunk_size), b""):
            h.update(chunk)
    return h.hexdigest()

_XSCHEMRC     = Path('~/.xschem/xschemrc').expanduser()
_SYS_XSCHEMRC = Path('/usr/local/share/xschem/xschemrc')

sys.path.insert(100,'/home/Dropbox/programming/Python/lib/')
from mk_key import enCrypt, deCrypt, sltFile, kyFile, pwFile

base_dir = Path(__file__).resolve().parent
cipher_file = base_dir / "model.enc"
helper = base_dir / "helper_daemon.py"

tm1 = time()
mdl_drctry = '/home/martin/IC_Design/Models/OpenVAF/bsim-img/'
lib_drctry = './lib/'
mdl_nms = ['nmos', 'pmos', 'nmos_io', 'pmos_io']
models = {}
encrypt_models = {}
for mdl_nm in mdl_nms:
    models[mdl_nm] = rd_file(mdl_drctry + mdl_nm + '.mdl')
    encrypt_models[mdl_nm] = enc_sha256(__file__, models[mdl_nm])
    with open(lib_drctry + mdl_nm + '.enc', 'wb') as fp:
        fp.write(encrypt_models[mdl_nm])

models = {}
encrypt_models = {}
for mdl_nm in mdl_nms:
    with open(lib_drctry + mdl_nm + '.enc', 'rb') as fp:
        encrypt_models[mdl_nm] = fp.read()
    models[mdl_nm] = dec_sha256(__file__, encrypt_models[mdl_nm])

print(f'Round trip took {time() - tm1}s')
