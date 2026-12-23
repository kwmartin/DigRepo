import os

# Read the good file and extract the inner string
with open('/home/martin/.xschem/std28_lib/diglib28/sym/INV2_1X1.sym', 'r') as f:
    for line in f:
        if 'verilog_format' in line:
            start = line.index('"') + 1
            end = line.rindex('"')
            inner = line[start:end]
            print('Inner string repr:', repr(inner))
            print('Inner string itself:', inner)
            break

# Build correct bytes
correct_bytes = (
    b'@MODEL #( '
    + b'\\\\"'          # four backslashes in literal = two actual backslashes + quote
    + b'@circuit'
    + b'\\\\\\\\\\\\"'  # twelve backslashes in literal = six actual backslashes + quote
    + b' ) @name ( @pinlist );'
)

print('Target bytes:', correct_bytes)
print('Target decoded:', correct_bytes.decode())
print('Match:', correct_bytes.decode() == inner)

# In single-quoted Python string literal:
# To write N backslashes, you need 2N backslashes in the literal.
# So for the replacement string, in a single-quoted literal:
# two backslashes + quote = \\\\
# six backslashes + quote = \\\\\\\\

literal = '@MODEL #( \\\\\\\\\"@circuit \\\\\\\\\\\\\\\\\\\\\\"@name ( @pinlist );'
print('Literal repr:', repr(literal))
print('Literal match:', literal == inner)
