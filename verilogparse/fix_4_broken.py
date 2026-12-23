import os

sym_dir = '/home/martin/.xschem/std28_lib/diglib28/sym/'

# Bad pattern: #(\"@circuit\\\") - one backslash open, three backslash close, no spaces
bad = bytes([35, 40, 92, 34, 64, 99, 105, 114, 99, 117, 105, 116, 92, 92, 92, 34, 41])

# Good pattern: #( \"@circuit\\\\\\" ) - two backslash open, six backslash close, with spaces
good = bytes([35, 40, 32, 92, 92, 34, 64, 99, 105, 114, 99, 117, 105, 116, 92, 92, 92, 92, 92, 92, 34, 32, 41])

for fn in ['D_FF_S_3X2.sym', 'JK_FF_4X2.sym', 'JK_MX_3X1.sym', 'LATCH_R_4X1.sym']:
    p = os.path.join(sym_dir, fn)
    with open(p, 'rb') as f:
        content = f.read()
    if bad in content:
        content = content.replace(bad, good)
        with open(p, 'wb') as f:
            f.write(content)
        print(f'Fixed {fn}')
    else:
        print(f'{fn}: bad pattern not found')
