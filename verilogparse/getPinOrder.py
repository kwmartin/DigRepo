# getPinOrder.py: read symbol file get pin orders using regular expression matching
import sys
import os
import argparse
import yaml
import json
import re

import lib.glbls as glbls
from lib.glbls import rd_file, wrt_file, rd_yml, wrt_yml
from lib.IOyaml import write_pin_order

import pprint
pppp = pprint.PrettyPrinter(indent=2)
def pr(obj):
    pprint.PrettyPrinter(indent=2).pprint(obj)
from debug_helpers import pp

class PrettySafeLoader(getattr(yaml, 'CSafeLoader', yaml.SafeLoader)):   # C reader (libyaml), 2026-11-19
    def construct_python_tuple(self, node):
        return tuple(self.construct_sequence(node))

PrettySafeLoader.add_constructor(
    u'tag:yaml.org,2002:python/tuple',
    PrettySafeLoader.construct_python_tuple)

class NoAliasDumper(getattr(yaml, 'CSafeDumper', yaml.SafeDumper)):   # C writer, same output, 2026-11-19
    def ignore_aliases(self, data):
        return True

digLib = '/home/martin/.xschem/dig_lib/'
stdDigLib = '/home/martin/.xschem/std_dig_lib/'
projLib = '/home/martin/.xschem/proj_lib/'

re0 = re.compile(r'^B\s(\d+\s+)+{(?:fill=false)?}$', flags=re.M|re.S)
re1 = re.compile(r'^B.*?}$', flags=re.M|re.S)
re2 = re.compile(r'^B.*?{name=(\w+)([^]]+])*(?:.*)dir=(\w+)(?:.*)(?:verilog_type=reg(?:.*))?(?:pinnumber|pinnumb)=(\d+)(?:.*)}',
    flags=re.M|re.S)
re3 = re.compile(r'\[(.*):(\d+)\]')
pin_pattern = r'~?[A-Za-z_][A-Za-z0-9_]*'

def getPinInfo(symNms, libDir):
    circPinDct = {}
    for circNm in symNms:
        infl = libDir + 'sym/' + circNm + '.sym'

        with open(infl, 'r') as infp:
            symText = infp.read()

        pinStrs = re1.findall(symText)
        if pinStrs == "":
            continue
        crcPinLst = []
        for pin in pinStrs:
            mtch = re0.match(pin)
            if mtch: # it's a box
                continue
            m = re.search(r'name=([A-Za-z0-9_,~]+)', pin)
            if m:
                nms = [m.group(1)]
            else:
                nms = []

            #assert len(nm)==1, 'name not found'
            wdth = re.findall(r'\[(\d+):(\d+)\]', pin)
            dir = re.findall(r'dir=(\w+)', pin)
            assert len(dir) == 1, 'direction not found'
            match dir[0]:
                case 'in':
                    typ = 'Input'
                case 'out':
                    typ = 'Output'
                case 'inout':
                    typ = 'Inout'
            pinnmb = re.findall(r'(?:verilog_type=reg(?:.*))?(?:pinnumber|pinnumb)=(\d+)', pin)
            assert len(pinnmb) == 1, 'matching for pinnumber failed; maybe pins did not have pinnumbers added'
            crcPinLst.append((nms[0], typ, int(pinnmb[0]), wdth))

        crcPinLst.sort(key=lambda tup: tup[2])

        if not crcPinLst == []:
            pin_nm = crcPinLst[-1][0][0]
            if len(pin_nm.split(',')) == 2:
                pin_nms = pin_nm.split(',')
                if pin_nms[0] == 'VDD':
                    old_pin = crcPinLst.pop()
                    pin1 = ('VDD', 'Input', old_pin[2], [])
                    pin2 = ('VSS', 'Input', old_pin[2] + 1, [])
                    crcPinLst = crcPinLst + [pin1, pin2]
                    aa=0
                aa=0

            circPinDct[circNm] = crcPinLst
        a = 1
    a = 1
    return circPinDct

def getCircPins(libDir):
    symDir = libDir + 'sym/'
    allFiles = [f for f in listdir(symDir) if isfile(join(symDir, f))]
    symFiles = [f for f in allFiles if f.endswith('.sym')]
    symNms = []
    for fl in symFiles:
        symNms.append( fl.rsplit('.', 1)[0] )

    symNms.sort()
    outFile = libDir + 'pin/pinOrder.yml'

    directory = os.path.dirname(outFile)

    # Create the directory if it doesn't exist
    if directory:  # Ensures directory part of path isn't empty
        os.makedirs(directory, exist_ok=True)

    circPins = getPinInfo(symNms, libDir)

    write_pin_order(outFile, circPins)
    return circPins

from os import listdir
from os.path import isfile, join

def main():

    pins = {}
    for lib in glbls.libs:
        libPins = getCircPins(lib)
        pins.update(libPins)
    current_pins = rd_yml(glbls.pinFile)
    if current_pins is not None and current_pins:
        current_pins = {**current_pins, **pins}
    else:
        current_pins = pins
    write_pin_order(glbls.pinFile, current_pins)
    a = 1

if __name__ == '__main__':
    main()
