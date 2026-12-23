#!/usr/bin/env python3
"""Keeps a line-by-line explanation of a program in step with the program.

    python tools/line_doc.py DOC.md PROGRAM.py              check; exit 1 if anything is out of step
    python tools/line_doc.py DOC.md PROGRAM.py --update     renumber first, and run the printed examples again

The document quotes each program line as  **N: `the line`**  and may hold:
  - a heading with  `name` (line N)  for each def (a function inside another: outer.inner); each must have one;
  - the program's own output:  <!-- output: ARGUMENTS -->  followed by a ``` block;
  - "line N", "lines N to M", "lines N and M" in the text: numbers of this program's lines.
Checked: every quoted line equals the program's line N, every line that is not blank is quoted, every def has its heading, every
`name` (line N) is right, and every output block equals what the program prints now.
--update finds each quoted line by its text and renumbers it, the headings and the references. A line whose text changed
cannot be found: it is listed, and its explanation has to be written by hand."""
import argparse, ast, difflib, re, subprocess, sys
from pathlib import Path

QUOTE = re.compile(r'^\*\*(\d+): (`+)(.*)\2\*\*$', re.M)
NAMED = re.compile(r'`([\w.]+)` \(line (\d+)\)')
REF = re.compile(r'\blines? \d+(?:(?:, | to | and )\d+)*')
BLOCK = re.compile(r'(<!-- output: (.*?) -->\n```\n)(.*?)(^```)', re.S | re.M)


def defs(src):
  """{name: line} of every def; a function inside another is outer.inner."""
  found = {}
  def walk(body, outer):
    for n in body:
      if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
        found[outer + n.name] = n.lineno
        walk(n.body, outer + n.name + '.')
  walk(ast.parse(src).body, '')
  return found


def output(prog, args):
  r = subprocess.run([sys.executable, str(prog), *args.split()], capture_output=True, text=True, stdin=subprocess.DEVNULL)
  return (r.stdout + r.stderr).strip('\n')


def update(doc, src, prog):
  quotes = [(int(m[1]), m[3]) for m in QUOTE.finditer(doc)]
  lines = src.splitlines()
  new = {}
  for a, b, n in difflib.SequenceMatcher(None, [q for _, q in quotes], lines, autojunk=False).get_matching_blocks():
    new.update({quotes[a + i][0]: b + i + 1 for i in range(n)})
  at = lambda m: str(new.get(int(m[0]), int(m[0])))
  names = defs(src)
  out = []
  for line in doc.split('\n'):
    if q := QUOTE.match(line):
      line = f'**{new.get(int(q[1]), int(q[1]))}: {q[2]}{q[3]}{q[2]}**'
    else:
      line = REF.sub(lambda m: re.sub(r'\d+', at, m[0]), line)
      line = NAMED.sub(lambda m: f'`{m[1]}` (line {names.get(m[1], m[2])})', line)
    out.append(line)
  return BLOCK.sub(lambda m: m[1] + output(prog, m[2]) + '\n' + m[4], '\n'.join(out))


def check(doc, src, prog):
  lines, names, bad, quoted = src.splitlines(), defs(src), [], set()
  for m in QUOTE.finditer(doc):
    n = int(m[1])
    quoted.add(n)
    if n > len(lines) or lines[n - 1] != m[3]: bad.append(f'quoted line {n} is not the program\'s: {m[3].strip()[:70]}')
  bad += [f'line {i} is not explained: {l.strip()[:70]}' for i, l in enumerate(lines, 1) if l.strip() and i not in quoted]
  for m in NAMED.finditer(doc):
    if m[1] in names and names[m[1]] != int(m[2]): bad.append(f'{m[1]} is on line {names[m[1]]}, not {m[2]}')
  heads = {m[1] for l in doc.split('\n') if l.startswith('#') for m in NAMED.finditer(l)}
  bad += [f'no heading for {n} (line {k})' for n, k in names.items() if n not in heads]
  for m in REF.finditer(doc):
    bad += [f'"{m[0]}": the program has {len(lines)} lines' for k in re.findall(r'\d+', m[0]) if int(k) > len(lines)]
  bad += [f'the output shown for "{m[2]}" is not what the program prints now' for m in BLOCK.finditer(doc) if output(prog, m[2]) + '\n' != m[3]]
  if doc.count('<!-- output:') != len(BLOCK.findall(doc)): bad.append('an output comment is not followed by a ``` block')
  return bad, len(quoted), len(names)


def main():
  ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
  ap.add_argument('doc', type=Path); ap.add_argument('program', type=Path); ap.add_argument('--update', action='store_true')
  a = ap.parse_args()
  src = a.program.read_text()
  if a.update: a.doc.write_text(update(a.doc.read_text(), src, a.program))
  bad, nq, nd = check(a.doc.read_text(), src, a.program)
  print('\n'.join(bad + [f'{a.doc}: {nq} lines and {nd} functions explained; {len(bad)} problems']))
  sys.exit(1 if bad else 0)


if __name__ == '__main__':
  main()
