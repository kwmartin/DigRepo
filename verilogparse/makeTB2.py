# makeTB.py: make simple verilog testbench adding clock, input signals, and display nodes

import sys
import os
import argparse
import yaml
import json
import re
from string import Template
from math import *

import lib.glbls as glbls

import pprint
pppp = pprint.PrettyPrinter(indent=2)
def pr(obj):
    pppp.pprint(obj)

sp = lambda n : ' '*n
setTmpl = lambda tmpl, dct : Template(tmpl).substitute(dct) 

class PrettySafeLoader(getattr(yaml, 'CSafeLoader', yaml.SafeLoader)):   # C reader (libyaml), 2026-11-19
    def construct_python_tuple(self, node):
        return tuple(self.construct_sequence(node))

PrettySafeLoader.add_constructor(
    u'tag:yaml.org,2002:python/tuple',
    PrettySafeLoader.construct_python_tuple)

class NoAliasDumper(getattr(yaml, 'CSafeDumper', yaml.SafeDumper)):   # C writer, same output, 2026-11-19
    def ignore_aliases(self, data):
        return True

projDir = glbls.projDir
libDir = glbls.libDir

inputSpcsFil = glbls.ymlDir + glbls.ymlSpcsFile

from lib.testBenchTmplts import *

def parseTm(tm):
    rtrn = tm
    if isinstance(tm,str):
        inputSpcs = glbls.inputSpcs
        if tm in inputSpcs['Constants']:
            rtrn = inputSpcs['Constants'][tm]
        else:
            mtch1 = re.match(r'(\d+\.?\d*)\*(\w+)', str(tm))
            mtch2 = re.match(r'(\w+)\*(\d+\.?\d*)', str(tm))
            if mtch1:
                vl = f"{float(mtch1.group(1))*inputSpcs['Constants'][mtch1.group(2)]}"
                rtrn = floor(float(vl))
            elif mtch2:
                vl = f"{float(mtch2.group(2))*inputSpcs['Constants'][mtch2.group(1)]}"
                rtrn = floor(float(vl))
            else:
                rtrn = inputSpcs['Constants']['PER']
    return rtrn

def parseVl(vl1):
    rtrn = vl1
    mtch1 = re.match(r'(\d+)([h,d,o,b,H,D,O,B,s,S])([a-f,A-F,0-9]+)', vl1)
    if mtch1:
        if mtch1.group(2) == 's' or mtch1.group(2) == 'S':
            rtrn = '$signed(' + mtch1.group(1) + "'" + 'd' + mtch1.group(3) + ')'
        else:
            rtrn = mtch1.group(1) + "'" + mtch1.group(2) + mtch1.group(3)
    return rtrn

def main():
    if not __name__ == '__main__':
        sys.argv = [os.path.basename(__file__)]

    with open(inputSpcsFil, 'r') as infp:
        inputSpcs = yaml.load(infp, Loader=PrettySafeLoader)
        glbls.inputSpcs = inputSpcs

    inputNetLst = glbls.ntLstDir + inputSpcs['Infile']
    with open(inputNetLst, 'r') as infp:
        netLstTmpl = infp.read()

    parser = argparse.ArgumentParser()

    parser = argparse.ArgumentParser()
    defOutFl = glbls.ntLstDir + inputSpcs['Outfile']

    parser.add_argument("-o", "--output",
        default=defOutFl, help="Directs the output to a netlist file of your choice")
    args = parser.parse_args()

    baseName = glbls.baseName
    if 'SetNames' in inputSpcs and inputSpcs['SetNames'] == True:
        Module = baseName.upper()
        Name = Module + '0'
        dumpModule = Name
        inFile = Module + '_TB.v'
        outFile = baseName + '_tb.v'
        dsplyFile = baseName + '.out'
        vcdFile = baseName + '.vcd'
        libDir = os.getenv('XSCHEM_BASE') + 'proj_lib/lib/'
    else:
        dsplyFile = inputSpcs['Displayfile']
        vcdFile = inputSpcs['Vcdfile']
        dumpModule = inputSpcs['Name']

    dct = {"projDir": projDir,
           "ntLstDir": glbls.ntLstDir,
           "libDir":libDir,
           "cellLib": glbls.ver_lib,
           "extraVerilog": '',
           "base": baseName}

    inCmds = setTmpl(inCmd, dct)
    inCmdFile = glbls.ntLstDir + 'in_files'
    with open(inCmdFile, 'w') as fp:
        fp.write(inCmds)

    # tstBnchCode = modDef
    tstBnchCode = ''

    # Clock Definition
    if 'Clock' in inputSpcs and not inputSpcs['Clock'] == None:
        hasClock = True
        clkDefs=[]
        for clkDct in inputSpcs['Clock']:
            if clkDct['per'] == 'PER':
                clkDct['per'] = inputSpcs['Constants']['PER']
            clkDefs.append({'clkNm': clkDct['clkNm'], 'initVal':clkDct['initVal'],
                'halfPer':clkDct['per']/2, 'delay':clkDct['delay'], 'nmbPers': clkDct['nmbPers']})

        for df in clkDefs:
            tmplt = Template(clkTmplt)
            code = tmplt.substitute(**df)
            tstBnchCode = tstBnchCode + code
    else:
        hasClock = False

    # Display Loop
    dsplyIncr = inputSpcs['DisplayIncr']
    if not dsplyIncr == 0 and 'DisplayNds' in inputSpcs and not inputSpcs['DisplayNds'] == None:
        dsplyNds = inputSpcs['DisplayNds']
        hdrSpaces = {}
        hdrOffst = 10
        hdrStr = '"     time     '
        dsplyStr1 = '"%t'
        space = '     '
        for i,dct in enumerate(dsplyNds):
            nd = dct['name']
            frmt = dct['format']
            hdrStr = hdrStr + ' ' + nd
            if not frmt == 's' or frmt == 'S':
                dsplyStr1 = dsplyStr1 + space + f'%{frmt}'
            else:
                dsplyStr1 = dsplyStr1 + space + f'%d'
            space = ' '*len(nd)
        hdrStr = hdrStr + '"'
        dsplyStr1 = dsplyStr1  + '"'
        dsplyStr2 = '$realtime, '
        for dct in dsplyNds:
            frmt = dct['format']
            if not frmt == 's' or frmt == 'S':
                dsplyStr2 = dsplyStr2 + dct['name'] + ', '
            else:
                dsplyStr2 = dsplyStr2 + '$signed(' + dct['name'] + '), '
            dsplyStr = '      $display(' + dsplyStr1 + ', ' + dsplyStr2[:-2] + ');\n'
            fdsplyStr = '      $fdisplay(dsplyFile, ' + dsplyStr1 + ', ' + dsplyStr2[:-2] + ');\n'
        DsplyLines = dsplyStr + fdsplyStr
        tmplt = Template(displayLoop)
        dct = {
            "displayFile": dsplyFile,
            "headerStr": hdrStr,
            "dsplyIncr": dsplyIncr,
            "dsplyLines": DsplyLines[:-1]
        }
        code = tmplt.substitute(dct)
        tstBnchCode = tstBnchCode + code


    tmplt = Template(dumpBlk)
    dct = {
        "vcdFile": vcdFile,
        "dumpModule": dumpModule,
    }
    code = tmplt.substitute(dct)
    tstBnchCode = tstBnchCode + code

    # Time Spcs
    if 'TimeSpcs' in inputSpcs and not inputSpcs['TimeSpcs'] == None:
        lastTm = 0
        tmSpcLns = ''
        tmSpcs = inputSpcs['TimeSpcs']
        for spc in tmSpcs:
            spcStr = ''
            spcTm = parseTm(spc['tm'])
            deltaTm = spcTm - lastTm
            spcStr = spcStr + f'    #({deltaTm})\n'
            for vl in spc['vls']:
                val1 = parseVl(str(vl[1]))
                spcStr = spcStr + f'    {vl[0]}={val1};\n'
            tmSpcLns = tmSpcLns + spcStr
            lastTm = spcTm
            a = 1

        if hasClock:
            clk = inputSpcs['Clock']
            endTime = clk[0]['per']*clk[0]['nmbPers']
        elif 'FinishTime' in inputSpcs:
            endTime = parseTm(inputSpcs['FinishTime'])
        else:
            endTime = parseTm('1*PER')

        tmplt = Template(inSpcs)
        code = tmplt.substitute(vcdFile = inputSpcs['Vcdfile'], \
            dumpModule = inputSpcs['Name'], \
            specLines = tmSpcLns[:-1], \
            endTime = endTime - lastTm
            )
        # tstBnchCode = tstBnchCode + code + modEnd
        tstBnchCode = tstBnchCode + code

    if 'CodeLoop' in inputSpcs and not inputSpcs['CodeLoop'] == None:
        tmplt = Template(codeLoop)
        vals = inputSpcs['CodeLoop']
        dct = {
            "init": vals['init'],
            "final": vals['final'],
            "var": vals['var'],
            "timeIncr": parseTm(vals['timeIncr']),
            "varIncr": parseTm(vals['varIncr']),
        }
        code = tmplt.substitute(dct)
        tstBnchCode = tstBnchCode + code

    if 'CodeBlock' in inputSpcs and not inputSpcs['CodeBlock'] == None:
        blck = inputSpcs['CodeBlock']
        lst1 = blck.split('\n')
        lst2 = ['  ' + x for x in lst1]
        blkStr = '\n' + '\n'.join(lst2)
        tstBnchCode = tstBnchCode + blkStr

    # Add tstBnchCode to test bench
    tb_hdr = ''
    for key,val in inputSpcs['Constants'].items():
        tb_hdr = tb_hdr + '`define ' + key + ' ' + str(val) + '\n'

    netLstTmplt = Template(netLstTmpl)
    ntLstStr = netLstTmplt.substitute(TB_HEADER = tb_hdr, TB_BODY = tstBnchCode)
    pr(ntLstStr)

    with open(args.output, 'w') as outfp:
        outfp.write(ntLstStr)

    runCmd = setTmpl(runTmplt, {"base": glbls.baseName})
    print(runCmd)

    os.system(runCmd)

    a = 1

if __name__ == '__main__':
    baseDir = os.getenv('XSCHEM_BASE')
    if not baseDir:
        baseDir = os.path.expanduser( '~' ) + '/.xschem'
        os.environ['XSCHEM_BASE'] = baseDir
    rtrnDir = os.getcwd()
    os.chdir(baseDir + '/simulations/')

    main()
    os.chdir(rtrnDir)
