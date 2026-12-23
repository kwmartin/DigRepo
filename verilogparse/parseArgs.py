import argparse
import os, sys

digLib = '/home/martin/.xschem/dig_lib/'

if not __name__ == '__main__':
    sys.argv = [os.path.basename(__file__)]
    parser = argparse.ArgumentParser()
    defOutFl = digLib + 'pin/pinOrder.yml'
    parser.add_argument("-o", "--output",
        default=defOutFl, help="Directs the output to a name of your choice")
    args = parser.parse_args()

    # args.output is normally defOutFl
