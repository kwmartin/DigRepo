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

from import_lib import import_filename

import re
glbls = import_filename(lib_dir + "glbls.py")
from glbls import rd_file, wrt_file, rd_yml, wrt_yml

lambda_fncts = import_filename(lib_dir + "lambda_fncts.py")
from lambda_fncts import *
from lambda_fncts import now2DT as now2DT

from TwosCmpltLib import *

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

  b = TwoCmplt(127, 20, signed=True)

  a = TwoCmplt(-11,8, signed=True)

  sm1 = a + 3
  assert sm1 == TwoCmplt(-8, 8, signed=True), f'Error, sm1 != -8'

  sm2 = a + TwoCmplt(3,4, signed=True)
  assert sm2 == TwoCmplt(-8, 8, signed=True), f'Error, sm2 != -8'

  print(f'sm1: {sm1}, sm2: {sm2}')

  c = TwoCmplt(255, 8, signed=False)
  sm2 = c + TwoCmplt(3, 8, signed=True)

  sb1 = 3 - a
  print(f'sb1: {sb1}')

  d = a.slctBts(4,1)

  e = TwoCmplt(16,6, signed=True)
  f = a*e

  g = a.multN(e, rshift=6)

  h = a.joinBts(e)

  i = a>> 4

  x = TwoCmplt(250,8, signed=True)
  k = TwoCmplt(100,8, signed=True)
  x_k = x*k
  sm = x_k>>8

  return 0

if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "-i",
        "--input",
        default=None,
        help=f"Specifies an optional input file",
    )

    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help="Directs the output to a name of your choice",
    )
    args = parser.parse_args()

    main(args)
