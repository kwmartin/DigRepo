"""iverilog's compile warnings for the run's warning dialog (designer, 2026-11-14).

verilogParse's run template (lib/testBenchTmplts.py runTmplt) writes iverilog's stderr to
<sim dir>/<module lower>_tb.iverilog.log. A port width mismatch is the usual cause of a bus
that is wrong without being X/Z (TST_MX_16X16B: a single DG_BUF16_1X1 on a 4-bit bus drives
bit 0 and pads the other bits with 0), and iverilog says so only in these warnings:

    TST_MX_16X16B_tb.v:197: warning: Port 2 (OUT) of module DG_BUF16_1X1 expects 1 bit(s), given 4.
    TST_MX_16X16B_tb.v:197:        : Padding 3 high bits of the expression.

compile_warnings returns each warning joined with its continuation lines, and names the
module and instance on that line of the generated test bench (KM_MX_16X16B instance X1),
which is what the designer can find in xschem.
Plan: ~/.claude/plans/vectorized-marinating-snail.md (part 6).
"""
from __future__ import annotations

import re
from pathlib import Path

_WARN_RE = re.compile(r'^(?P<loc>\S+:\d+): warning: (?P<msg>.*)$')
_CONT_RE = re.compile(r'^(?P<loc>\S+:\d+):\s+: (?P<msg>.*)$')
_MODULE_RE = re.compile(r'^\s*module\s+(\w+)')
# `CELL #( ... ) NAME (` or `CELL NAME (`: the instance name is the token before its '('
_INST_RE = re.compile(r'^\s*(\w+)\s*(?:#\s*\(.*?\)\s*\)\s*|\s+)(\S+)\s*\(')


def log_path(sim_dir: Path, module_name: str) -> Path:
    return Path(sim_dir) / f'{module_name.lower()}_tb.iverilog.log'


def where(loc: str) -> str:
    """'in module M, instance I' for 'file:line' of a Verilog file ('' when unknown)."""
    path, _, num = loc.rpartition(':')
    try:
        lines = Path(path).read_text(errors='replace').splitlines()
        n = int(num)
    except (OSError, ValueError):
        return ''
    if not 1 <= n <= len(lines):
        return ''
    module = next((m.group(1) for ln in reversed(lines[:n]) if (m := _MODULE_RE.match(ln))), None)
    inst = _INST_RE.match(lines[n - 1])
    parts = ([f'module {module}'] if module else []) + \
            ([f'instance {inst.group(2)} ({inst.group(1)})'] if inst else [])
    return ('in ' + ', '.join(parts)) if parts else ''


def parse_warnings(text: str) -> list[str]:
    """'file:line: message (continuation) [in module M, instance I]' for every warning
    in iverilog's stderr text."""
    out: list[str] = []
    for line in text.splitlines():
        m = _WARN_RE.match(line)
        if m:
            w = where(m['loc'])
            out.append(f"{m['loc']}: {m['msg'].strip()}" + (f' [{w}]' if w else ''))
            continue
        c = _CONT_RE.match(line)
        if c and out and out[-1].startswith(c['loc'] + ':'):
            out[-1] += f" ({c['msg'].strip()})"
    return out


def compile_warnings(sim_dir: Path, module_name: str) -> list[str]:
    """The warnings of the last iverilog compile of module_name ([] when there is no log)."""
    p = log_path(sim_dir, module_name)
    try:
        return parse_warnings(p.read_text(errors='replace'))
    except OSError:
        return []
