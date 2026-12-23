# Build the exact bytes we need
# From analysis of good file: 2 backslashes + quote, then 6 backslashes + quote

# In single-quoted bytes literal:
# \\ = one backslash
# \\\\ = two backslashes
# \\\\\\\\\\\\\\\\ = six backslashes

part1 = b'\\\\"'  # should be 2 backslashes + quote
part2 = b'\\\\\\\\\\\\"'  # should be 6 backslashes + quote

print('part1 length:', len(part1), 'bytes:', list(part1))
print('part2 length:', len(part2), 'bytes:', list(part2))

# Expected: part1 = [92, 92, 34], part2 = [92, 92, 92, 92, 92, 92, 34]
