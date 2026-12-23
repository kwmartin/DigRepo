#! /usr/bin/python3

import sys
import os
import sys
import argparse
import importlib

hmDrctry = os.path.expanduser('~')
parseDrctry = hmDrctry + '/.xschem/verilogParse/'
sys.path.insert(0,parseDrctry)
import getPinOrder
import parse_verilog as parseVerilog
import parse_ast as parseAst
import cnvrt2Jsim as cnvrt2Unified

def main(infl):

  print(f'Input File: {infl}')
  # os.chdir(parseDrctry)
  getPinOrder.main()
  parseVerilog.main(infl)
  parseAst.main()
  cnvrt2Unified.main()

if __name__ == '__main__':
  parser = argparse.ArgumentParser()
  parser.add_argument("infile", help="Usage: ver2Unified verilogFile")
  args = parser.parse_args()
  infl = args.infile

  main(infl)
