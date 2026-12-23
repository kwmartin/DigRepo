'''
Take parse_ast.py output, convert operator names, and copy to TwosCmplt/Resources/CircuitLib
'''

import os
import sys
import re
from pathlib import Path

import lib.glbls as glbls
from lib.glbls import rd_file, wrt_file, rd_yml, wrt_yml, wrtyml
from lib.utils import *
from lib.IOyaml import *

import argparse
import difflib
import inspect
sys.path.insert(100,'/home/Dropbox/programming/Python/lib/')
from import_lib import import_filename

gtsrc = lambda fn: inspect.getsource(fn)
gtsig = lambda fn: inspect.signature(fn)
gtprms = lambda fn: list(inspect.signature(fn).parameters.items())

def gtfile(ob):
    fl = None
    try:
        fl = inspect.getfile(ob)
    except TypeError:
        fl = inspect.getfile(type(ob))
    return fl

# Set up a logging object
import logging
logging.basicConfig(
    level = logging.DEBUG,
    filename = "parselog.txt",
    filemode = "w",
    format = "%(filename)10s:%(lineno)4d:%(message)s"
)
log = logging.getLogger()

import pprint
pppp = pprint.PrettyPrinter(indent=2)
def pr(obj):
    pprint.PrettyPrinter(indent=2).pprint(obj)

from debug_helpers import *
from lib.lambda_fncts import *

def prepare_yml(in_fil):
    # One CircuitLib writer: copy_mod_to_circlib also maps operator names and
    # subcirc -> sync, names ports and splits xschem pin pairs ({CP,CN});
    # writing here without them miswired every cell embedded in a testbench
    # netlist (KM_CNTR8D, TST_CNTR8D, 2026-10-28).
    if not glbls.pinOrdrDct:
        glbls.pinOrdrDct = rd_yml(glbls.pinFile)
    copy_mod_to_circlib(in_fil, Path(in_fil).stem)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    '''
    parser.add_argument(
        "-i",
        "--input",
        default=None,
        help="Specifies the input file",
    )
    '''
    parser.add_argument("infile")
    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help="Directs the output to a name of your choice",
    )
    args = parser.parse_args()
    in_fil = args.infile
    prepare_yml(in_fil)
