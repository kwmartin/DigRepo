"""cell_check.py: the mechanical Verilog checks of a designer-drawn cell (procedure cell-check, CarrySave
docs/procedures/cell_check.md checks C1-C4; plan ~/.claude/plans/lucid-verilog-sentry.md). First iteration: Verilog only.

  vy tools/cell_check.py km_lib/CMPLX_RSNTR1 --out SCRATCH/cmplx_rsntr1_rev6

CELL is <lib>/<NAME> (or <lib>/sch/<NAME>.sch) under std28_lib. Read-only on std28_lib and ver_lib; every
file it writes goes under --out. Steps:
  1. netlist: `xschem -q -x -n -w` of the cell (or --netlist FILE, an existing xschem Verilog netlist);
  2. the flow's own fix-ups, imported from verilogParse (never copied), in the flow's order;
  3. the flow's file list (lib/testBenchTmplts.py inCmd, filled as makeTB.py does) and
     `iverilog -tnull -s CELL`: port widths/counts (C1), missing modules (C2), syntax and undeclared names
     (C3) of the cell and of every model it uses;
  4. MODEL attributes of every instance in the cell's schematic hierarchy against its symbol's template (C1);
  5. hierarchical modules of the netlist without verilogParse/ver_lib/<M>.v (C2, info);
  6. verilator lint of the models this cell uses whose text differs from git HEAD (C3, C4), or --lint M1,M2.
--diglib FILE replaces std28_lib/diglib28_vl.v in the file list (validation with seeded errors only).
Prints the report and writes it to OUT/cell_check.txt. Exit 0: no errors and no checks; 1: findings.
"""
import argparse
import datetime
import re
import subprocess
import sys
from pathlib import Path
from string import Template

import yaml

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
sys.path.append(str(Path(__file__).resolve().parent.parent / 'lib'))     # last: verilogParse has modules of the same names
from copy_folders import load_cfg, xschem_rc  # noqa: E402
CFG = load_cfg(Path(__file__).with_suffix('.yaml'))
VP = Path(CFG['verilog_parse'])
STD = Path(CFG['std28_lib'])
M = CFG['msg']
MODULE_RE = re.compile(r'^\s*module\s+(\w+)\b.*?^\s*endmodule\b[^\n]*\n?', re.M | re.S)
INST_RE = re.compile(r'^\s*(\w+)\s*(?:#\s*\(.*?\)\s*)?(\w+)\s*\(', re.M | re.S)
KEYWORDS = {'module', 'input', 'output', 'inout', 'wire', 'reg', 'assign', 'parameter', 'always', 'initial',
            'begin', 'end', 'if', 'else', 'specify', 'endspecify', 'localparam', 'integer', 'genvar', 'for'}


def run(cmd, cwd=None):
  """Run cmd (list); (returncode, stdout+stderr). A missing tool or a timeout is returncode -1."""
  try:
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=CFG['timeout'])
    return r.returncode, r.stdout + r.stderr
  except (OSError, subprocess.TimeoutExpired) as e:
    return -1, str(e)


class Report:
  """Findings by section; severity error, check (the designer decides) or info."""
  def __init__(self):
    self.text, self.n = '', dict(error=0, check=0, info=0)

  def section(self, key):
    self.text += setTmplt(M['section'], dict(title=CFG['titles'][key]))

  def add(self, sev, check, text, where=None, line=None):
    self.n[sev] += 1
    self.text += setTmplt(M['finding'], dict(check=f'{check} {sev}', text=text))
    if where:
      self.text += setTmplt(M['where'], dict(where=where))
    if line:
      self.text += setTmplt(M['line'], dict(line=line.strip()[:200]))

  def raw(self, s):
    self.text += s


def cell_paths(cell):
  """(name, schematic path) of CELL given as <lib>/<NAME> or <lib>/sch/<NAME>.sch."""
  p = Path(cell)
  name = p.stem
  lib = p.parent.parent if p.parent.name == 'sch' else p.parent
  return name, STD / lib / 'sch' / f'{name}.sch'


def flow_netlist(text):
  """The flow's fix-ups of an xschem Verilog netlist, in the order gen_verilog_tb.py and makeTB.py apply them."""
  for d in (str(VP), str(VP / 'lib')):
    if d not in sys.path:
      sys.path.insert(0, d)
  import circuit_defaults
  import gen_verilog_tb as g
  import makeTB
  from lib.part_select_fix import fix_reversed_part_selects
  from lib.utils import split_netlist_pairs
  from lib.verilog_fixups import fix_array_power_pins, fix_row_bus_ports
  t = fix_array_power_pins(fix_row_bus_ports(text))                 # run_pipeline, netlist file in place
  t = circuit_defaults.apply_circuit_defaults_to_text(t)           # parameter circuit of every module
  t = re.sub(r'(\bparameter\s+spiceprefix\s*=\s*)X\b', r'\1"X"', t)   # write_tb_file
  t = g._reorder_assigns_after_wire_decls(t)
  t = fix_row_bus_ports(t)
  t = split_netlist_pairs(t)                                        # makeTB { A[1],B[1]} pairs on two 1-bit ports
  t = '\n'.join(makeTB.substitute_ln(ln, makeTB.re1) for ln in t.split('\n'))   # makeTB { A,B} pairs
  t, _ = fix_reversed_part_selects(t)
  return t


def file_list(netlist, diglib=None):
  """The flow's iverilog -c file (lib/testBenchTmplts.py inCmd, filled as makeTB.py fills it)."""
  import glbls
  import makeTB
  from lib.testBenchTmplts import inCmd
  tb = netlist.parent / (netlist.stem + '_tb.v')        # inCmd's first line is ${ntLstDir}${base}_tb.v
  tb.write_text(netlist.read_text())
  txt = setTmplt(inCmd, dict(ntLstDir=str(netlist.parent) + '/', projDir=glbls.proj_dir, verLib=glbls.std28_lib,
                             libDir=glbls.lib_dir, instDir=str(glbls.INSTALL_DIR) + '/', cellLib=glbls.ver_lib,
                             extraVerilog=makeTB.extra_verilog(), base=netlist.stem))
  if diglib:
    txt = txt.replace('-l ' + glbls.std28_lib + 'diglib28_vl.v', '-l ' + str(Path(diglib).resolve()))
  f = netlist.parent / 'in_files'
  f.write_text(txt)
  return f


def classify(msg):
  for check, pat in CFG['classify']:
    if re.search(pat, msg):
      return check
  return 'C3'


def balanced(text, i):
  """(content, end) of the parenthesized group starting at text[i] == '('."""
  depth = 0
  for j in range(i, len(text)):
    depth += {'(': 1, ')': -1}.get(text[j], 0)
    if depth == 0:
      return text[i + 1:j], j + 1
  return text[i + 1:], len(text)


def items(group):
  """Top-level comma-separated items of a port list or a connection list (inside (), [] and {} kept)."""
  out, depth, cur = [], 0, ''
  for ch in group:
    depth += {'(': 1, '[': 1, '{': 1, ')': -1, ']': -1, '}': -1}.get(ch, 0)
    if ch == ',' and depth == 0:
      out.append(cur)
      cur = ''
    else:
      cur += ch
  out.append(cur)
  return [x.strip() for x in out if x.strip()]


def port_count(mod_text):
  """Number of ports in a module header (ANSI or not), or None."""
  m = re.match(r'\s*module\s+\w+\s*', mod_text)
  if not m:
    return None
  i = m.end()
  if mod_text[i:].lstrip().startswith('#'):
    i = mod_text.index('(', i)
    _, i = balanced(mod_text, i)
  j = mod_text.find('(', i)
  if j < 0 or mod_text[i:j].strip():
    return 0
  return len(items(balanced(mod_text, j)[0]))


def port_counts(text):
  """{module: port count} of every module the flow can resolve: the netlist's own, the model files, ver_lib."""
  n = {}
  for path in [STD / lib for lib in CFG['model_libs']]:
    for m in MODULE_RE.finditer(path.read_text(errors='replace')):
      n.setdefault(m.group(1), port_count(m.group(0)))
  for m in MODULE_RE.finditer(text):                  # the netlist's own modules win, as in the flow
    n[m.group(1)] = port_count(m.group(0))
  return n


def check_ports(rep, text, nl_lines):
  """Positional instances whose connection count differs from the module's port count (C1). iverilog
  leaves missing trailing ports unconnected without a word (seen 2026-11-29: a 9-port model on 7 pins)."""
  counts = port_counts(text)
  bad = 0
  for m in re.finditer(r'^(\w+)\s*(#\s*\()?', text, re.M):
    mod = m.group(1)
    if mod in KEYWORDS or mod == 'endmodule':
      continue
    i = m.end()
    if m.group(2):
      _, i = balanced(text, i - 1)
    inst = re.match(r'\s*(\w+)\s*\(', text[i:])
    if not inst:
      continue
    conns = items(balanced(text, i + inst.end() - 1)[0])
    if any(c.startswith('.') for c in conns):          # named connections: iverilog checks those itself
      continue
    want = counts.get(mod)
    vl = VP / 'ver_lib' / f'{mod}.v'
    if want is None and vl.exists():
      # the module named MOD, not the first of the file (OUT_BUS21.v begins with a helper module without ports, 2026-12-30)
      mt = next((x for x in MODULE_RE.finditer(vl.read_text(errors='replace')) if x.group(1) == mod), None)
      want = port_count(mt.group(0)) if mt else None
    if want is not None and want != len(conns):
      bad += 1
      num = text[:m.start()].count('\n') + 1
      rep.add('error', 'C1', setTmplt(M['port_count'], dict(inst=inst.group(1), mod=mod, got=len(conns), want=want)),
              where=f'netlist line {num}', line=nl_lines[num - 1])
  return bad


def elaborate(rep, top, netlist, flist, nl_lines):
  """iverilog elaboration; each error/warning becomes a finding, with the netlist line it points at.
  Modules of the netlist that nothing instantiates (a stale MODEL= makes the parent use another module)
  are reported and elaborated as extra roots, so their contents are checked too."""
  rep.section('elaborate')
  text = '\n'.join(nl_lines)
  defined = [m.group(1) for m in MODULE_RE.finditer(text)]
  used = {m.group(1) for m in INST_RE.finditer(text)}
  orphans = [m for m in defined if m != top and m not in used]
  for m in orphans:
    rep.add('check', 'C1', setTmplt(M['orphan'], dict(mod=m)))
  roots = sum((['-s', m] for m in [top] + orphans), [])
  rc, out = run(CFG['iverilog'] + roots + ['-c', str(flist)], cwd=netlist.parent)
  check_ports(rep, text, nl_lines)
  if rc == -1:
    rep.raw(setTmplt(M['tool_fail'], dict(tool='iverilog', err=out)))
    rep.n['error'] += 1
    return
  lines = [ln for ln in out.split('\n') if ln.strip()]
  for i, ln in enumerate(lines):
    m = re.match(r'(.+?):(\d+): (error|warning|sorry): (.*)', ln)
    if not m and re.match(r'(.+?):(\d+): (syntax error|.*)$', ln) and 'error' in ln.lower():
      m = re.match(r'(.+?):(\d+): ()(.*)', ln)
    if not m:
      continue
    path, num, kind, text = m.group(1), int(m.group(2)), m.group(3), m.group(4)
    if i + 1 < len(lines) and lines[i + 1].lstrip().startswith(':'):     # iverilog's continuation line
      text += ' ' + lines[i + 1].split(':', 2)[-1].strip()
    check = classify(text)
    sev = 'check' if kind == 'warning' and check not in ('C1', 'C2') else 'error'
    ours = Path(path).resolve() in (netlist.resolve(), flist.parent.joinpath(netlist.stem + '_tb.v').resolve())
    src = nl_lines[num - 1] if ours and num <= len(nl_lines) else None
    rep.add(sev, check, text, where=f'{path}:{num}', line=src)
  if rc != 0 and not rep.n['error']:
    rep.add('error', 'C3', f'iverilog exit {rc}', line=lines[-1] if lines else '')


def sym_attrs(sym):
  """(template MODEL, verilog_primitive, schematic attribute) of a symbol file."""
  t = sym.read_text(errors='replace')
  m = re.search(r'template="[^"]*?\bMODEL=(\w+)', t)
  sch = re.search(r'^schematic=(\S+)', t, re.M)
  return (m.group(1) if m else None, bool(re.search(r'verilog_primitive\s*=\s*true', t)),
          sch.group(1) if sch else None)


def check_models(rep, sch, seen=None):
  """Every instance below sch whose MODEL= differs from its symbol's template MODEL (C1)."""
  top = seen is None
  if top:
    rep.section('models')
    seen = set()
  if sch in seen or not sch.exists():
    return
  seen.add(sch)
  for m in re.finditer(r'^C \{([^}]+\.sym)\}\s+\S+\s+\S+\s+\S+\s+\S+\s+\{(.*?)\}\s*$',
                       sch.read_text(errors='replace'), re.M | re.S):
    ref, attrs = m.group(1), m.group(2)
    sym = STD / ref
    if not sym.exists():                                 # devices/*.sym and other libraries: not checked
      continue
    tmpl, prim, _ = sym_attrs(sym)
    model = re.search(r'\bMODEL=(\w+)', attrs)
    name = re.search(r'\bname=(\S+)', attrs)
    if model and tmpl and model.group(1) != tmpl:
      rep.add('check', 'C1', setTmplt(M['model_override'], dict(
        inst=name.group(1) if name else '?', sch=sch.relative_to(STD), model=model.group(1), sym=ref, tmpl=tmpl)))
    child = sym.parent.parent / 'sch' / (sym.stem + '.sch')
    if not prim and child.exists():
      check_models(rep, child, seen)
  if top and not any(k in rep.text.split(CFG['titles']['models'])[-1] for k in ('C1 check', 'C1 error')):
    rep.raw('  none\n')


def check_ver_lib(rep, top, text):
  """Hierarchical modules defined in the netlist with no ver_lib/<M>.v (C2, info)."""
  rep.section('ver_lib')
  mods = [m.group(1) for m in MODULE_RE.finditer(text)]
  missing = [m for m in mods if m != top and not (VP / 'ver_lib' / f'{m}.v').exists()]
  for m in missing:
    rep.add('info', 'C2', setTmplt(M['no_ver_lib'], dict(mod=m, file=f'ver_lib/{m}.v', vp=VP)))
  if not missing:
    rep.raw('  none\n')


def git_head(repo, rel):
  rc, out = run(['git', '-C', str(repo), 'show', f'HEAD:./{rel}'])      # ./ : repo may be a folder inside its repository (a DigRepo copy)
  return out if rc == 0 else ''


def changed_models(used):
  """{module: source text} of the models in `used` whose text differs from git HEAD (std28_lib model files,
  ver_lib files of verilogParse), new ones included."""
  out = {}
  for lib in CFG['model_libs']:
    now = {m.group(1): m.group(0) for m in MODULE_RE.finditer((STD / lib).read_text(errors='replace'))}
    old = {m.group(1): m.group(0) for m in MODULE_RE.finditer(git_head(STD, lib))}
    out.update({k: v for k, v in now.items() if k in used and old.get(k) != v})
  for mod in used:
    f = VP / 'ver_lib' / f'{mod}.v'
    if f.exists() and mod not in out and f.read_text(errors='replace') != git_head(VP, f'ver_lib/{mod}.v'):
      out[mod] = f.read_text(errors='replace')
  return out


def model_text(mod):
  for lib in CFG['model_libs']:
    for m in MODULE_RE.finditer((STD / lib).read_text(errors='replace')):
      if m.group(1) == mod:
        return m.group(0)
  f = VP / 'ver_lib' / f'{mod}.v'
  return f.read_text(errors='replace') if f.exists() else None


def sensitivity(src):
  """Signals read inside a level-sensitive `always @(a or b)` block (no posedge/negedge) but missing from
  its list (C4): the simulation then misses changes of that signal. A heuristic on the text: the block is
  one statement or a begin..end; identifiers read on right-hand sides and in if() conditions count;
  macros (`X), numbers and keywords do not."""
  out = []
  code = re.sub(r"\d*'[sS]?[bBhHdDoO][0-9a-fA-FxXzZ_]+", '0', re.sub(r'//[^\n]*', '', src))   # no 1'B0 -> B0
  # Models that split one process over several always blocks (the latches: one block per event) read in
  # one block what another block's list holds: only a signal in no list of the module is reported.
  anywhere = set(re.findall(r'\w+', ' '.join(re.findall(r'\balways\s*@\s*\(([^)]*)\)', code))))
  for m in re.finditer(r'\balways\s*@\s*\(([^)]*)\)', code):
    lst = m.group(1)
    if re.search(r'\b(posedge|negedge)\b|\*', lst):
      continue
    listed = set(re.findall(r'\w+', lst)) - {'or'}
    rest = code[m.end():]
    if re.match(r'\s*begin\b', rest):
      depth, i = 0, 0
      for t in re.finditer(r'\b(begin|end)\b', rest):
        depth += 1 if t.group(1) == 'begin' else -1
        if depth == 0:
          i = t.end()
          break
      body = rest[:i]
    else:
      body = rest[:rest.find(';') + 1]
    read = set()
    # Variables the block itself assigns (loop counters, temporaries such as B0) are not inputs of it.
    local = set(re.findall(r'(?<![\w.])([A-Za-z_]\w*)\s*(?:\[[^\]]*\])?\s*(?:<=|(?<![=!<>])=(?!=))', body))
    for st in re.split(r';', body):
      rhs = re.split(r'<=|(?<![=!<>])=(?!=)', st, maxsplit=1)
      for part in ([rhs[1]] if len(rhs) == 2 else []) + re.findall(r'\bif\s*\((.*?)\)', st):
        read |= set(re.findall(r'(?<![`$\w])([A-Za-z_]\w*)', re.sub(r'#\s*\([^)]*\)', '', part)))
    missing = sorted(read - listed - anywhere - local - KEYWORDS - {'begin', 'end', 'if', 'else'})
    if missing:
      line = code[:m.start()].count('\n') + 1
      out.append((line, lst.strip(), missing))
  return out


def lint(rep, mods, out):
  """verilator --lint-only of each model, with TECH_DIG.inc in front and the house-style suppressions."""
  rep.section('lint')
  if not mods:
    rep.raw(M['lint_none'])
    return
  d = out / 'lint'
  d.mkdir(exist_ok=True)
  vlt = d / 'house_style.vlt'
  vlt.write_text(CFG['verilator_config'])
  inc = [f'+incdir+{p}' for p in (VP / 'ver_lib', STD, VP / 'lib', VP)]
  for mod, src in sorted(mods.items()):
    if src is None:
      rep.add('error', 'C2', f'{mod}: no source found to lint')
      continue
    f = d / f'{mod}.v'
    body = re.sub(r'^\s*`include\s+"TECH_DIG\.inc"\s*$', '', src, flags=re.M)
    f.write_text(f'`include "{CFG["tech_include"]}"\n`timescale 1ps/1fs\n{body}')
    rc, txt = run(CFG['verilator'] + inc + [str(vlt), str(f)], cwd=d)
    if rc == -1:
      rep.raw(setTmplt(M['tool_fail'], dict(tool='verilator', err=txt)))
      continue
    found = 0
    src_lines = f.read_text().split('\n')
    for ln in txt.split('\n'):
      m = re.match(r'%(Error|Warning)(?:-(\w+))?: (.+?):(\d+):(\d+): (.*)', ln)
      if not m:
        continue
      found += 1
      num, at = int(m.group(4)), Path(m.group(3))
      at_lines = src_lines if at.name == f.name else []
      rep.add('error' if m.group(1) == 'Error' else 'check', 'C3' if m.group(1) == 'Error' else 'C4',
              f'{mod}: {m.group(6)}' + (f' [{m.group(2)}]' if m.group(2) else ''),
              where=f'{at if at.is_absolute() else d / at}:{num}', line=at_lines[num - 1] if num <= len(at_lines) else None)
    for line, lst, missing in sensitivity(f.read_text()):
      found += 1
      rep.add('check', 'C4', setTmplt(M['sensitivity'], dict(mod=mod, lst=lst, missing=', '.join(missing))),
              where=f'{f}:{line}', line=src_lines[line - 1] if line <= len(src_lines) else None)
    if not found:
      rep.raw(setTmplt(M['lint_ok'], dict(mod=mod)))


def main():
  ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  ap.add_argument('cell', help='<lib>/<NAME> under std28_lib, e.g. km_lib/CMPLX_RSNTR1')
  ap.add_argument('--out', required=True, help='new scratch folder for this round')
  ap.add_argument('--netlist', help='use this xschem Verilog netlist instead of netlisting the cell')
  ap.add_argument('--diglib', help='replace std28_lib/diglib28_vl.v in the file list (validation only)')
  ap.add_argument('--lint', help='comma-separated models to lint (default: the changed models the cell uses)')
  a = ap.parse_args()
  name, sch = cell_paths(a.cell)
  out = Path(a.out).resolve()
  out.mkdir(parents=True, exist_ok=True)
  rep = Report()
  if a.netlist:
    raw = Path(a.netlist).read_text()
  else:
    rc, txt = run(['xschem', *xschem_rc(), '-q', '-x', '-n', '-w', '-o', str(out), str(sch)], cwd=STD)
    f = out / f'{name}.v'
    if not f.exists():
      sys.exit(f'xschem wrote no {f}: {txt[-500:]}')
    raw = f.read_text()
  netlist = out / f'{name}_flow.v'
  netlist.write_text(flow_netlist(raw))
  text = netlist.read_text()
  head = setTmplt(M['header'], dict(cell=a.cell, when=datetime.datetime.now().strftime('%Y-%m-%d %H:%M'),
                                    netlist=netlist, report=out / 'cell_check.txt'))
  elaborate(rep, name, netlist, file_list(netlist, a.diglib), text.split('\n'))
  check_models(rep, sch)
  check_ver_lib(rep, name, text)
  defined = {m.group(1) for m in MODULE_RE.finditer(text)}
  used = {m.group(1) for m in INST_RE.finditer(text) if m.group(1) not in KEYWORDS} - defined
  if a.lint:
    mods = {m: model_text(m) for m in a.lint.split(',')}
  elif a.diglib:                                        # validation: lint the models of the replaced file
    mods = {m.group(1): m.group(0) for m in MODULE_RE.finditer(Path(a.diglib).read_text())
            if m.group(1) in used and m.group(0) != model_text(m.group(1))}
  else:
    mods = changed_models(used)
  lint(rep, mods, out)
  code = 1 if rep.n['error'] or rep.n['check'] else 0
  report = head + rep.text + setTmplt(M['summary'], dict(nerr=rep.n['error'], ncheck=rep.n['check'],
                                                        ninfo=rep.n['info'], code=code))
  (out / 'cell_check.txt').write_text(report)
  print(report)
  sys.exit(code)


if __name__ == '__main__':
  main()
