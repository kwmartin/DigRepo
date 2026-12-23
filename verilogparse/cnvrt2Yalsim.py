# cnvrt2Jsim.py: read unified netlist file and convert for simulation using Julia

import sys
import os
import argparse
import yaml
import json
import re
import lib.glbls as glbls

import pprint
pppp = pprint.PrettyPrinter(indent=2)
def pr(obj):
  pppp.pprint(obj)

import lib.glbls as glbls
from lib.moduleStrs import *

class PrettySafeLoader(getattr(yaml, 'CSafeLoader', yaml.SafeLoader)):   # C reader (libyaml), 2026-11-19
  def construct_python_tuple(self, node):
    return tuple(self.construct_sequence(node))

PrettySafeLoader.add_constructor(
  u'tag:yaml.org,2002:python/tuple',
  PrettySafeLoader.construct_python_tuple)

class NoAliasDumper(getattr(yaml, 'CSafeDumper', yaml.SafeDumper)):   # C writer, same output, 2026-11-19
  def ignore_aliases(self, data):
    return True

gateTypes = {
  'INVERTER',
  'BUFFER',
  'NOR',
  'NAND',
  'OR',
  'AND',
  'EXNOR',
  'EXOR',
  'NAB_C',
  'NAB_CD'
  }

circTypes = {
  'D_FF',
  'JK_FF',
  'T_FF',
  'LATCH',
  'FADDR',
  'HADDR'
  }

mdlsDrctry = glbls.mdlsDrctry
pinFl = glbls.pinFile
ast_modules = glbls.ast_modules

getCmp = lambda cmpNm, mod: [cmp for cmp in mod['components'] if cmp['name'] == cmpNm]
# getMd = lambda typ, mods: [md for md in mods if md['type'] == typ][0]
chkVal = lambda cmp, val: [param['value'] for param in cmp['params'] if param['name'] == 'circuit'] == ['async']
getPrts = lambda name, prts: [p for p in prts if name == p['name']]

def getMd(typ, mods):
  mod = []
  for md in mods:
    if md['type'] == typ:
      mod = md
  if not mod == []:
    return mod
  else:
    return None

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

def mkNetList(netListFl, modules, pinOrdrDct):

  circMods = dict()
  inPorts = []
  outPorts = []
  inOutPorts = []
  ioBuses = ''
  circuits = ''
  gates = ''

  for ii, mod in enumerate(modules):
    circMod = dict()
    circMod['inPorts'] = []
    circMod['inSpec'] = ''
    circMod['outPorts'] = []
    circMod['outSpec'] = ''
    circMod['inOutPorts'] = []
    circMod['inOutSpec'] = ''
    inBsSpecs = ''
    outBsSpecs = ''
    inOutBsSpecs = ''
    ioBuses = ''

    lnLn = 0
    for prt in mod['inPrts']:
      bsSz = abs(prt['width'][1] - prt['width'][0]) + 1
      if bsSz == 1:
        inBsSpec = f"{prt['name']},"
      else:
        inBsSpec = f"{prt['name']}({bsSz}),"
      lnLn = lnLn + len(inBsSpec)
      if lnLn >= glbls.LineLength:
        inBsSpecs = inBsSpecs + '\n      '
        lnLn = 0
      inBsSpecs = inBsSpecs + inBsSpec
      circMod['inPorts'].append(inBsSpec.strip(','))
    if len(inBsSpecs) > 0:
      inBsSpecs = inBsSpecs.strip(',')
      inBsStr = f'  INPUT ({inBsSpecs});\n'
      circMod['inSpec'] = inBsSpecs
      ioBuses = ioBuses + inBsStr

    lnLn = 0
    for prt in mod['outPrts']:
      bsSz = abs(prt['width'][1] - prt['width'][0]) + 1
      if bsSz == 1:
        outBsSpec = f"{prt['name']},"
      else:
        outBsSpec = f"{prt['name']}<{bsSz}>,"
      lnLn = lnLn + len(outBsSpec)
      if lnLn >= glbls.LineLength:
        outBsSpecs = outBsSpecs + '\n      '
        lnLn = 0
      outBsSpecs = outBsSpecs + outBsSpec
      circMod['outPorts'].append(outBsSpec.strip(','))
    if len(outBsSpecs) > 0:
      outBsSpecs = outBsSpecs.strip(',')
      outBsStr = f'  OUTPUT <{outBsSpecs}>;\n'
      circMod['outSpec'] = outBsSpecs
      ioBuses = ioBuses + outBsStr

    lnLn = 0
    for prt in mod['inoutPrts']:
      bsSz = abs(prt['width'][1] - prt['width'][0]) + 1
      if bsSz == 1:
        inOutBsSpec = f"{prt['name']},"
      else:
        inOutBsSpec = f"{prt['name']}{{{bsSz}}},"
      lnLn = lnLn + len(inOutBsSpec)
      if lnLn >= glbls.LineLength:
        inOutBsSpecs = inOutBsSpecs + '\n      '
        lnLn = 0
      inOutBsSpecs = inOutBsSpecs + inOutBsSpec
      circMod['inOutPorts'].append(inOutBsSpec.strip(','))
    if len(inOutBsSpecs) > 0:
      inOutBsSpecs = inOutBsSpecs.strip(',')
      inOutBsStr = f'  _3STATE {{{inOutBsSpecs}}};\n'
      circMod['inOutSpec'] = inOutBsSpecs
      ioBuses = ioBuses + inOutBsStr

    circMod['ioBuses'] = ioBuses
    circMod['type'] = mod['type']
    circMods[mod['type']] = circMod
    a = 1

  for ii, mod in enumerate(modules):
    type = mod['type']
    circStrs = ''
    for circ in mod['cCircs']:
      crcTyp = circ['type']
      crcNm = circ['name']
      crcPrms = circ['params']
      circMod = circMods.get(crcTyp, None)
      assert circMod != None, f'Circuit {crcTyp} not found'
      ioStr = ''
      if circMod['inPorts'] != []:
        ioStr = ioStr + f'({",".join(circMod["inPorts"])})'
      if circMod['outPorts'] != []:
        ioStr = ioStr + f'<{",".join(circMod["outPorts"])}>'
      if circMod['inOutPorts'] != []:
        ioStr = ioStr + f'{{{",".join(circMod["inOutPorts"])}}}'
      paramStrs = ''
      for param in crcPrms:
        if param['name'] != 'circuit' and param['type'] == 'Int':
          paramStr = f'{param["name"]} = {param["value"]}, '
          paramStrs = paramStrs + paramStr
      if paramStrs != '':
        paramStrs = paramStrs.strip(' ,')
        circStr = f'    CIRCUIT {crcTyp}\n      {crcNm}{ioStr} PARAM = ({paramStrs});\n'
      else:
        circStr = f'    CIRCUIT {crcTyp}\n      {crcNm}{ioStr};\n'
      circStrs = circStrs + circStr
      a = 1

    for circ in mod['sCircs']:
      crcTyp = circ['type']
      crcNm = circ['name']
      crcPrms = circ['params']
      circMod = circMods.get(crcTyp, None)
      assert circMod != None, f'Circuit {crcTyp} not found'
      ioStr = ''
      if circMod['inPorts'] != []:
        ioStr = ioStr + f'({",".join(circMod["inPorts"])})'
      if circMod['outPorts'] != []:
        ioStr = ioStr + f'<{",".join(circMod["outPorts"])}>'
      if circMod['inOutPorts'] != []:
        ioStr = ioStr + f'{{{",".join(circMod["inOutPorts"])}}}'
      paramStrs = ''
      for param in crcPrms:
        if param['name'] != 'circuit' and param['type'] == 'Int':
          paramStr = f'{param["name"]} = {param["value"]}, '
          paramStrs = paramStrs + paramStr
      if crcTyp in circTypes:
        circStr = f'    {crcTyp} {crcNm}{ioStr};\n'
      else:
        if paramStrs != '':
          paramStrs = paramStrs.strip(' ,')
          circStr = f'    CIRCUIT {crcTyp} C_FUNCT\n      {crcNm}{ioStr} PARAM = ({paramStrs});\n'
        else:
          circStr = f'    CIRCUIT {crcTyp} C_FUNCT\n      {crcNm}{ioStr};\n'
      circStrs = circStrs + circStr
      a = 1

    for circ in mod['aCircs']:
      crcTyp = circ['type']
      crcNm = circ['name']
      crcPrms = circ['params']
      circMod = circMods.get(crcTyp, None)
      assert circMod != None, f'Circuit {crcTyp} not found'
      ioStr = ''
      if circMod['inPorts'] != []:
        ioStr = ioStr + f'({",".join(circMod["inPorts"])})'
      if circMod['outPorts'] != []:
        ioStr = ioStr + f'<{",".join(circMod["outPorts"])}>'
      if circMod['inOutPorts'] != []:
        ioStr = ioStr + f'{{{",".join(circMod["inOutPorts"])}}}'
      paramStrs = ''
      for param in crcPrms:
        if param['name'] != 'circuit' and param['type'] == 'Int':
          paramStr = f'{param["name"]} = {param["value"]}, '
          paramStrs = paramStrs + paramStr
      if crcTyp in gateTypes:
        circStr = f'    {crcTyp} {crcNm}{ioStr};\n'
      else:
        if paramStrs != '':
          paramStrs = paramStrs.strip(' ,')
          circStr = f'    CIRCUIT {crcTyp} C_FUNCT\n      {crcNm}{ioStr} PARAM = ({paramStrs});\n'
        else:
          circStr = f'    CIRCUIT {crcTyp} C_FUNCT\n      {crcNm}{ioStr};\n'
      circStrs = circStrs + circStr
      a = 1

    a = 1

  return 0

def main():

  if not __name__ == '__main__':
    sys.argv = [os.path.basename(__file__)]

  with open(pinFl, 'r') as infp:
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
        if md == None:
          newMod = None
          break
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
        if md == None:
          newMod = None
          break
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
        assert not md == None, 'All sub-circuits must be defined'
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
    if not newMod == None:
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
    flNm = mdlsDrctry + mod['type'] + '.yml'
    with open(flNm, 'w') as fp:
      yaml.dump(mod, fp, default_flow_style=False, indent=2,
        Dumper=NoAliasDumper, sort_keys=False)

  netListFl = glbls.netDrctry + modules[0]['type'] + '.l'
  mkNetList(netListFl, cMods, pinOrdrDct)

  a = 1

if __name__ == '__main__':
  main()
