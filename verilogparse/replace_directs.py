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

tech_mtch = re.compile(r'`define\s([a-zA-Z_0-9]+)\s([0-9]+\.?[0-9]*)')
drctv_pat = r'(`[A-Z_0-9]+)'

# currently we don't handle directives so they are commented out
def rmIncludes(inFls):
    outFls = []
    for fl in inFls:
        (dr, bs) = os.path.split(fl)
        out_bs = '__' + bs
        with open(fl, 'r') as fp:
            lns = fp.readlines()
            lns2 = []
            for ln in lns:
                mtch = re.match(r'(^`.*)', ln)
                if mtch:
                    ln = '// ' + mtch.group(1) + '\n'
                lns2.append(ln)
        outFl = os.path.join(dr, out_bs)
        with open(outFl, 'w') as fp:
            fp.writelines(lns2)
        outFls.append(outFl)
    return outFls

def main(args):
    tech_lns = rd_file(proj_dir + "TECH_DIG.inc").split('\n')
    tech_dct = {}
    for ln in tech_lns:
        mtch = tech_mtch.match(ln)
        if mtch:
            tech_dct['`' + mtch.group(1)] = float(mtch.group(2))
    glbls.tech_dct = tech_dct

    new_lns = []
    in_file = args.input
    with open(in_file, 'r') as fp:
        lns = fp.readlines()
        for ln in lns:
            mtch = re.search(drctv_pat, ln)
            while mtch:
                ln = re.sub(mtch.group(1), f'{tech_dct[mtch.group(1)]}', ln,count=1)
                mtch = re.search(drctv_pat, ln)
            new_lns.append(ln)
        aa=0
    new_dg_lib = in_file.replace('.v', 'b.v')
    wrt_file(new_dg_lib, ''.join(new_lns))
    aa = 0

if __name__ == "__main__":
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
    args = parser.parse_args()
    main(args)
