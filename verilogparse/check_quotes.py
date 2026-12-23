import os

for fn in ['INV8_1X1.sym', 'S2DIFFB_1X2B.sym', 'INV2_1X1.sym']:
    with open(f'/home/martin/.xschem/std28_lib/diglib28/sym/{fn}', 'r') as f:
        for line in f:
            if 'verilog_format' in line:
                print(f'{fn}: {repr(line)}')
                break
