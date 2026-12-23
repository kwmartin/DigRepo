# cnvrt2Jsim.py: read unified netlist file and convert for simulation using Julia

import sys
import os
import argparse
import yaml
import json
import re

import pprint
pppp = pprint.PrettyPrinter(indent=2)
def pr(obj):
    pppp.pprint(obj)

import lib.glbls as glbls
from lib.moduleStrs import *

class PrettySafeLoader(yaml.SafeLoader):
    def construct_python_tuple(self, node):
        return tuple(self.construct_sequence(node))

PrettySafeLoader.add_constructor(
    u'tag:yaml.org,2002:python/tuple',
    PrettySafeLoader.construct_python_tuple)

class NoAliasDumper(yaml.SafeDumper):
    def ignore_aliases(self, data):
        return True

libDrctry = '/home/Dropbox/programming/julia/JuliaFiles/lib/modules/'
pinOrdrFl = '/home/martin/.xschem/dig_lib/pin/pinOrder.yml'
ast_modules = '/home/martin/.xschem/ast_modules/'

getCmp = lambda cmpNm, mod: [cmp for cmp in mod['components'] if cmp['name'] == cmpNm]
getMd = lambda typ, mods: [md for md in mods if md['type'] == typ][0]
chkVal = lambda cmp, val: [param['value'] == val for param in cmp['params'] if param['name'] == 'circuit'][0]
getPrts = lambda name, prts: [p for p in prts if name == p['name']]

re1 = re.compile(r'(\w+)-1')

def getPinWdth(cmp, prt, pinDct):
    type = cmp['type']
    nm = prt['name']
    pins = pinDct[type]
    pinLst = [pn for pn in pins if pn[0] == nm]
    if not(pinLst == []):
        pin = pinLst[0]
        wdth = pin[3]
    if isinstance(wdth[0], str):
        mtch = re1.match(wdth[0])
        try:
            nm = mtch.group(1)
            val = [prm['value'] for prm in cmp['params'] if prm['name'] == nm][0]
            width = [val-1, pin[3][1]]
        except:
            width = pin[3]
    else:
        width = pin[3]
    return width

def main():

    if not __name__ == '__main__':
        sys.argv = [os.path.basename(__file__)]

    with open(pinOrdrFl, 'r') as infp:
        pinOrdrDct = yaml.load(infp, Loader=PrettySafeLoader)

    parser = argparse.ArgumentParser()
    parser.add_argument("-o", "--output",
        default='save.txt', help="Directs the output to a name of your choice")
    # parser.add_argument("infile")
    args = parser.parse_args()
    # infl = args.infile
    infl = ast_modules + 'circMods.yml'

    with open(infl, 'r') as infp:
        modules = yaml.load(infp, Loader=PrettySafeLoader)
    print(f'Number of modules: {len(modules)}')

    netListFl = glbls.netDrctry + modules[0]['type'] + '.l'

    modDict = {}
    for ii, mod in enumerate(modules):
        newMod = dict()
        newMod['index'] = ii
        newMod['type'] = mod['type']
        newMod['params'] = mod['params']
        newMod['inPrts'] = []
        newMod['outPrts'] = []
        newMod['inoutPrts'] = []
        for prt in mod['io_ports']:
            if prt['direct'] == 'Input':
                newMod['inPrts'].append(prt)
            elif prt['direct'] == 'Output':
                newMod['outPrts'].append(prt)
            elif prt['direct'] == 'InOut':
                newMod['inoutPrts'].append(prt)
        newMod['aCircs'] = []
        newMod['sCircs'] = []
        newMod['cCircs'] = []
        for cmp in mod['components']:
            if chkVal(cmp, 'async'):
                prts = cmp['ports']
                md = getMd(cmp['type'], modules)
                ioPrts = md['io_ports']
                newMod['aCircs'].append({'name': cmp['name'], 'type': cmp['type'], \
                    'params': cmp['params'], 'inPrts': [], 'outPrts': [], 'ioPrts': []})
                for indx, prt in enumerate(prts):
                    iPrts = getPrts(prt['name'], ioPrts)
                    assert len(iPrts) == 1, 'Netlist Error, io_port incompatibility'
                    ioPrt = iPrts[0]
                    srcWdth = getPinWdth(cmp, prt, pinOrdrDct)
                    if ioPrt['direct'] == 'Input':
                        prt['type'] = 'Input'
                        if prt['sgmnts'][0]['seg'] == srcWdth:
                            prt['fullPrt'] = True
                        else:
                            prt['fullPrt'] = False
                        newMod['aCircs'][-1]['inPrts'].append(prt)
                    elif ioPrt['direct'] == 'Output':
                        prt['type'] = 'Output'
                        if prt['sgmnts'][0]['seg'] == srcWdth:
                            prt['fullPrt'] = True
                        else:
                            prt['fullPrt'] = False
                        newMod['aCircs'][-1]['outPrts'].append(prt)
                    elif ioPrt['direct'] == 'InOut':
                        prt['type'] = 'InOut'
                        if prt['sgmnts'][0]['seg'] == srcWdth:
                            prt['fullPrt'] = True
                        else:
                            prt['fullPrt'] = False
                        newMod['aCircs'][-1]['ioPrts'].append(prt)
                    a = 1
                a = 1
            elif chkVal(cmp, 'sync'):
                prts = cmp['ports']
                md = getMd(cmp['type'], modules)
                ioPrts = md['io_ports']
                newMod['sCircs'].append({'name': cmp['name'], 'type': cmp['type'], \
                    'params': cmp['params'], 'inPrts': [], 'outPrts': [], 'ioPrts': []})
                for indx, prt in enumerate(prts):
                    iPrts = getPrts(prt['name'], ioPrts)
                    assert len(iPrts) == 1, 'Netlist Error, io_port incompatibility'
                    ioPrt = iPrts[0]
                    srcWdth = getPinWdth(cmp, prt, pinOrdrDct)
                    if ioPrt['direct'] == 'Input':
                        prt['type'] = 'Input'
                        if prt['sgmnts'][0]['seg'] == srcWdth:
                            prt['fullPrt'] = True
                        else:
                            prt['fullPrt'] = False
                        newMod['sCircs'][-1]['inPrts'].append(prt)
                    elif ioPrt['direct'] == 'Output':
                        prt['type'] = 'Output'
                        if prt['sgmnts'][0]['seg'] == srcWdth:
                            prt['fullPrt'] = True
                        else:
                            prt['fullPrt'] = False
                        newMod['sCircs'][-1]['outPrts'].append(prt)
                    elif ioPrt['direct'] == 'InOut':
                        prt['type'] = 'InOut'
                        if prt['sgmnts'][0]['seg'] == srcWdth:
                            prt['fullPrt'] = True
                        else:
                            prt['fullPrt'] = False
                        newMod['sCircs'][-1]['ioPrts'].append(prt)
                    a = 1
                a = 1
            elif chkVal(cmp, 'subcirc'):
                prts = cmp['ports']
                md = getMd(cmp['type'], modules)
                ioPrts = md['io_ports']
                newMod['cCircs'].append({'name': cmp['name'], 'type': cmp['type'], \
                    'params': cmp['params'], 'inPrts': [], 'outPrts': [], 'ioPrts': []})
                for indx, prt in enumerate(prts):
                    iPrts = getPrts(prt['name'], ioPrts)
                    assert len(iPrts) == 1, 'Netlist Error, io_port incompatibility'
                    ioPrt = iPrts[0]
                    srcWdth = getPinWdth(cmp, prt, pinOrdrDct)
                    if ioPrt['direct'] == 'Input':
                        prt['type'] = 'Input'
                        if prt['sgmnts'][0]['seg'] == srcWdth:
                            prt['fullPrt'] = True
                        else:
                            prt['fullPrt'] = False
                        newMod['cCircs'][-1]['inPrts'].append(prt)
                    elif ioPrt['direct'] == 'Output':
                        prt['type'] = 'Output'
                        if prt['sgmnts'][0]['seg'] == srcWdth:
                            prt['fullPrt'] = True
                        else:
                            prt['fullPrt'] = False
                        newMod['cCircs'][-1]['outPrts'].append(prt)
                    elif ioPrt['direct'] == 'InOut':
                        prt['type'] = 'InOut'
                        if prt['sgmnts'][0]['seg'] == srcWdth:
                            prt['fullPrt'] = True
                        else:
                            prt['fullPrt'] = False
                        newMod['cCircs'][-1]['ioPrts'].append(prt)

                    a = 1
                a == 1
            a = 1
        modDict[mod['type']] = newMod
        a = 1

    # addr2 = getCmp('ADDR2', modules)[0]
    # pr(addr2)

    flNm = modules[0]['type'] + '.unl'
    with open(flNm, 'w') as fp:
        yaml.dump(modDict, fp, default_flow_style=False, indent=4,
            Dumper=NoAliasDumper, sort_keys=False)

    cMods = []
    for key, mod in modDict.items():
        vals = [p['value'] for p in mod['params']]
        if 'subcirc' in vals:
            cMods.append(mod)

    for mod in cMods:
        flNm = libDrctry + mod['type'] + '.yml'
        with open(flNm, 'w') as fp:
            yaml.dump(mod, fp, default_flow_style=False, indent=2,
                Dumper=NoAliasDumper, sort_keys=False)

    a = 1

if __name__ == '__main__':
    main()
