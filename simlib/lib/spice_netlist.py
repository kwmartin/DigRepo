"""SPICE netlist parsing shared by run_sim_ui.py and lib/wiring_caps.py:
.subckt blocks, instances, devices and xschem's *.ipin/*.opin port
directions (moved here from run_sim_ui.py)."""
from __future__ import annotations

import re
from dataclasses import dataclass, field


@dataclass
class SubcktInfo:
    name: str
    ports: list[str]
    port_dirs: dict[str, str]    # port → 'in' | 'out' | 'inout'
    instances: list[dict]        # [{name, subckt, nets}]
    devices: list[dict]          # [{name, type, nets}]
    internal_nets: list[str]
    vsrcs: list[str] = field(default_factory=list)  # V-source names (for branch current display)
    bsrcs: list[str] = field(default_factory=list)  # B-source names (behavioral models)
    children: dict[str, 'SubcktInfo'] = field(default_factory=dict)
    widths: dict[str, tuple[int, int]] = field(default_factory=dict)  # 1-d bus -> (hi, lo); Verilog only


_SUBCKT_RE = re.compile(r'^\s*\.subckt\s+(\S+)(.*)', re.IGNORECASE)
_ENDS_RE   = re.compile(r'^\s*\.ends\b', re.IGNORECASE)
_PORT_RE   = re.compile(r'^\s*\*\.(i|o|io)pin\s+(.*)', re.IGNORECASE)
_XINST_RE  = re.compile(r'^\s*(X\S+)\s+(.*)', re.IGNORECASE)
_DEV_RE    = re.compile(r'^\s*([A-WYZa-wyz]\S*)\s+(.*)')  # any device except X lines


def fix_xschem_netlist(text: str) -> str:
    """Promote xschem's **.subckt/**.ends comment-markers to real SPICE directives.

    When xschem netlists a cell's own .sch it wraps the contents in
        **.subckt NAME port,port ...
        *+ more,ports ...          ← xschem comment-continuation lines
        ...
        **.ends
    rather than a real .subckt block.  This converts those markers to proper
    .subckt/.ends and expands comma-joined port groups (VDD,VSS → VDD VSS).
    The *+ comment-continuation lines that immediately follow **.subckt are
    consumed here so the port list is complete before parse_spice_subckts runs.
    """
    lines = text.splitlines(keepends=True)
    out   = []
    i     = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r'^\*\*\.subckt\s+(\S+)(.*)', line, re.IGNORECASE)
        if m:
            name  = m.group(1)
            ports = [p for tok in m.group(2).split() for p in tok.split(',') if p]
            i += 1
            while i < len(lines) and re.match(r'^\*\+', lines[i]):
                mc = re.match(r'^\*\+\s*(.*)', lines[i])
                if mc:
                    ports.extend(
                        p for tok in mc.group(1).split()
                        for p in tok.split(',') if p
                    )
                i += 1
            out.append(f'.subckt {name} {" ".join(ports)}\n')
            continue
        if re.match(r'^\*\*\.ends\b', line, re.IGNORECASE):
            out.append('.ends\n')
            i += 1
            continue
        # Join xschem *+ comment-continuations into the preceding *.ipin/opin line
        mc = re.match(r'^\*\+\s*(.*)', line)
        if mc and out and re.match(r'^\*\.(i|o|io)pin\b', out[-1], re.IGNORECASE):
            extra = [p for tok in mc.group(1).split() for p in tok.split(',') if p]
            out[-1] = out[-1].rstrip() + ' ' + ' '.join(extra) + '\n'
            i += 1
            continue
        out.append(line)
        i += 1
    return ''.join(out)


def _join_continuations(lines: list[str]) -> list[str]:
    """Merge SPICE + continuation lines into their preceding line."""
    out: list[str] = []
    for ln in lines:
        if ln.startswith('+') and out:
            out[-1] = out[-1].rstrip() + ' ' + ln[1:].lstrip()
        else:
            out.append(ln)
    return out


def _last_nonparam_token(tokens: list[str]) -> tuple[str, list[str]]:
    """Return (last_non_param, remaining_nets) scanning right-to-left."""
    for i in range(len(tokens) - 1, -1, -1):
        if '=' not in tokens[i]:
            return tokens[i], tokens[:i]
    return '', []


def parse_spice_subckts(netlist_text: str) -> dict[str, SubcktInfo]:
    """Parse every .subckt definition from a SPICE netlist.

    Returns {subckt_name: SubcktInfo}.  Port directions are populated from
    xschem's *.ipin / *.opin annotation lines.
    """
    lines = _join_continuations(netlist_text.splitlines())
    subckts: dict[str, SubcktInfo] = {}
    current: SubcktInfo | None = None

    for raw in lines:
        line = raw.strip()
        if not line:
            continue

        # --- .subckt header ---
        m = _SUBCKT_RE.match(line)
        if m:
            name  = m.group(1)
            # Exclude tokens with '=' — those are default parameter values, not ports
            ports = [p for p in m.group(2).split() if '=' not in p]
            current = SubcktInfo(name=name, ports=ports, port_dirs={},
                                 instances=[], devices=[], internal_nets=[])
            subckts[name] = current
            continue

        # --- .ends ---
        if _ENDS_RE.match(line):
            if current:
                _compute_internal_nets(current)
            current = None
            continue

        if current is None:
            continue

        # --- port direction annotations (xschem) ---
        m = _PORT_RE.match(line)
        if m:
            typ = m.group(1).lower()
            direction = {'i': 'in', 'o': 'out', 'io': 'inout'}[typ]
            for p in re.split(r'[,\s]+', m.group(2).strip()):
                if p:
                    # xschem may annotate bus ports as INV[0:10] while the
                    # .subckt header uses plain INV — normalise to the header name.
                    key = p if p in current.ports else re.sub(r'\[.*?\]$', '', p)
                    if key:
                        current.port_dirs[key] = direction
            continue

        # skip all other comment lines
        if line.startswith('*') or line.startswith('.'):
            continue

        # --- subcircuit instance (starts with X) ---
        m = _XINST_RE.match(line)
        if m:
            inst_name = m.group(1)
            tokens    = m.group(2).split()
            subckt_ref, nets = _last_nonparam_token(tokens)
            if subckt_ref:
                current.instances.append(
                    {'name': inst_name, 'subckt': subckt_ref, 'nets': nets}
                )
            continue

        # --- passive / active device (M, R, C, N, V, I, B, …) ---
        m = _DEV_RE.match(line)
        if m:
            dev_name = m.group(1)
            tokens   = m.group(2).split()
            first_ch = dev_name[0].upper()
            if first_ch == 'B':
                # Behavioral source: B<name> <node+> <node-> V|I = <expr>
                # Only the first two tokens are nets; the rest is an expression.
                nets = tokens[:2]
                model = ''
                current.bsrcs.append(dev_name)
            elif first_ch == 'V':
                # Voltage source: track for branch-current display
                model, nets = _last_nonparam_token(tokens)
                current.vsrcs.append(dev_name)
            else:
                model, nets = _last_nonparam_token(tokens)
            current.devices.append({'name': dev_name, 'type': model, 'nets': nets})

    return subckts


def _compute_internal_nets(sc: SubcktInfo):
    """Populate sc.internal_nets: connected nets that are not declared ports."""
    port_set = set(sc.ports)
    all_nets: set[str] = set()
    for inst in sc.instances:
        all_nets.update(inst['nets'])
    for dev in sc.devices:
        all_nets.update(dev['nets'])
    sc.internal_nets = sorted(
        n for n in (all_nets - port_set)
        if n and not re.match(r'^[0-9]+$', n)
    )
