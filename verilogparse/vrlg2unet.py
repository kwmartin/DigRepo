import sys
import os
import re
import argparse
import yaml
import io
from inspect import getmembers, isfunction
import json
import pathlib
from pathlib import Path
import importlib
from multiprocessing import Process
from time import sleep, time
import dill
import pwd
import shutil
import yaml
import asyncio

path_add = lambda indx, fn: (
    sys.path.insert(indx, fn) if not fn in sys.path else sys.path
)

cwd = Path.cwd()
directories = list(cwd.parts)
proj_name = directories[-1]
proj_dir = os.getcwd() + '/'
lib_dir = proj_dir + "lib/"
path_add(0, lib_dir)

path_add(100, "/home/Dropbox/programming/Python/lib")

from parse_verilog import parse_vlg
from parse_ast import parse_ast

from import_lib import import_filename

glbls = import_filename(lib_dir + "glbls.py")
from glbls import rd_file, wrt_file, rd_yml, wrt_yml

lambda_fncts = import_filename(lib_dir + "lambda_fncts.py")
from lambda_fncts import *
from lambda_fncts import now2DT as now2DT


def dill_str_mdl(mdl):
    with open(GLBLS_PCKL, "wb") as f:
        # Pickle the 'data' dictionary using the highest protocol available.
        dill.dump(mdl, f)
    aa = 0


def dill_ld_mdl():
    with open(GLBLS_PCKL, "rb") as f:
        # Pickle the 'data' dictionary using the highest protocol available.
        glbls = dill.load(f)
    return glbls


import logging

loggerDct = logging.root.manager.loggerDict
loggers = [logging.getLogger(name) for name in loggerDct]
for lggr in loggers:
    lggr.disable = True

logger = logging.getLogger(proj_name)
logger.setLevel(logging.DEBUG)
formatter = logging.Formatter(
    "%(asctime)s %(levelname)s: %(lineno)d: %(filename)s:: %(message)s"
)

fh = logging.FileHandler(proj_dir + "debug.log")
fh.setLevel(logging.DEBUG)
fh.setFormatter(formatter)
logger.addHandler(fh)

ch = logging.StreamHandler()
ch.setLevel(logging.DEBUG)
ch.setFormatter(formatter)
logger.addHandler(ch)

logger.propogate = False
lggr = logger.debug
glbls.lggr = lggr


def main(args):
    inp_fl = args.input_file
    parse_vlg(inp_fl)
    ast_file = glbls.ast_modules + 'save.ast'
    ast_str = rd_file(ast_file)

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "-i",
        "--input",
        default=None,
        help="Specifies the input file",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help="Directs the output to a name of your choice",
    )
    sys.argv = ['parse_ast', '-i', '../ast_modules/QD_DDFS5_tb.yml']
    args = parser.parse_args()
    parse_ast(args)
    aa = 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    # specify input without flag
    parser.add_argument("input_file", help="Specify input file",
                        action="store")
    ''' Alternate specify input using flag
    parser.add_argument(
        "-i",
        "--input",
        default=None,
        help="Specifies the input file",
    )
    '''
    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help="Directs the output to a name of your choice",
    )
    args = parser.parse_args()
    main(args)
