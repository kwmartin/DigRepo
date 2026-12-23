"""tb_parser.py — Parse and render top-level SPICE testbench files.

Handles the four interactively-editable sections:
    1. Parameters  (.param blocks in the netlist body)
    2. Sources     (V elements in the netlist body)
    3. Analysis    (tran / ac / dc / op line inside .control)
    4. Write path  (write <path> line inside .control)

Everything else is preserved verbatim from the original raw_lines.

Assumptions / limitations:
    - Exactly one .control / .endc block.
    - Exactly one analysis command (first tran/ac/dc/op wins).
    - No .subckt definitions in the testbench body (DUT is in a .inc file).
    - .param blocks and V sources are in the netlist body (before .control).
    - Continuation lines use the standard SPICE '+' prefix.
    - Only V sources are parsed; I sources are left as opaque text.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


def strip_bus_brackets(name: str) -> str:
    """Remove xschem bus-bracket notation ('QD_[17]' -> 'QD_17').

    Only the flat top-level testbench connects the DUT with bracket-free net
    names (the bracketed form only survives in the port list xschem exports
    as a **.subckt comment). Genuine hierarchical internal nodes keep literal
    brackets in ngspice's own dotted names and must NOT be run through this.
    """
    return name.replace('[', '').replace(']', '')


# ── Compiled regexes ──────────────────────────────────────────────────────────

_PARAM_RE   = re.compile(r'^\s*\.param(?:eters)?\b(.*)',              re.IGNORECASE)
# Matches name=value pairs; value may be 'expr', "expr", {expr}, or a bare token.
_PAIR_RE    = re.compile(r"(\w+)\s*=\s*('(?:[^']*)'|\"[^\"]*\"|\{[^}]*\}|\S+)")
_VSRC_RE    = re.compile(r'^\s*(V\S+)\s+(\S+)\s+(\S+)\s+(.*)',        re.IGNORECASE)
_CONTROL_RE = re.compile(r'^\s*\.control\b',                           re.IGNORECASE)
_ENDC_RE    = re.compile(r'^\s*\.endc\b',                              re.IGNORECASE)
_TRAN_RE    = re.compile(
    r'^\s*tran\s+(\S+)\s+(\S+)(?:\s+(?!uic\b)(\S+)(?:\s+(?!uic\b)(\S+))?)?',
    re.IGNORECASE)   # a trailing uic (nodeset.yml mode ic) is not tstart/tmax
_CSPARAM_AN_RE = re.compile(
    r'^\s*\.csparam\s+__([a-z]+)__\s*=\s*[\'"]([^\'"]*)[\'"]',        re.IGNORECASE)
_AC_RE      = re.compile(r'^\s*ac\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)',  re.IGNORECASE)
_DC_RE      = re.compile(r'^\s*dc\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)',  re.IGNORECASE)
_OP_RE      = re.compile(r'^\s*op\b',                                  re.IGNORECASE)
_WRITE_RE   = re.compile(r'^\s*write\s+(\S+)',                         re.IGNORECASE)
_SAVE_RE    = re.compile(r'^\s*save\s+(.*)',                           re.IGNORECASE)
_INC_RE     = re.compile(r'^\s*\.inc(?:lude)?\s+["\']?([^"\'>\s]+)',  re.IGNORECASE)
_XDUT_RE    = re.compile(r'^\s*XDUT\s+(.*)',                           re.IGNORECASE)
_PULSE_RE   = re.compile(r'PULSE\s*\(([^)]*)\)',                       re.IGNORECASE)
_SIN_RE     = re.compile(r'SIN\s*\(([^)]*)\)',                         re.IGNORECASE)
_PWL_RE     = re.compile(r'PWL\s*\(([^)]*)\)',                         re.IGNORECASE)


# ── Dataclasses ───────────────────────────────────────────────────────────────

@dataclass
class ParsedSource:
    """One V-source line from the testbench netlist body."""
    name:       str    # e.g. 'VIN', 'VVDD'
    node_pos:   str    # positive node
    node_neg:   str    # negative node
    spec:       dict   # SourcesDialog-compatible: {'type': 'PULSE', 'v1': …, …}
    line_first: int    # first physical line index (0-based) in raw_lines
    line_last:  int    # last physical line index (0-based, inclusive)


@dataclass
class ParsedAnalysis:
    """The single analysis command found inside .control."""
    sim_type:   str    # 'tran' | 'ac' | 'dc' | 'op'
    params:     dict   # same key set as glbls.sim_params[sim_type]
    line_first: int
    line_last:  int


@dataclass
class ParsedTestbench:
    """Structured view of a top-level SPICE testbench file.

    raw_lines holds the original file content.  render() produces a new file
    string with the four owned sections replaced by the current in-memory state;
    all other lines are preserved verbatim.
    """
    path:       Path
    raw_lines:  list[str]   # original lines, each retaining its trailing newline

    # ── Section 1: Parameters ─────────────────────────────────────────────────
    params:       dict[str, str]   # name → value string (document order)
    # Each entry: (first_lineno, last_lineno, [param_names_in_block])
    param_blocks: list[tuple[int, int, list[str]]]

    # ── Section 2: Sources ────────────────────────────────────────────────────
    sources: list[ParsedSource]    # in document order

    # ── Section 3: Analysis ───────────────────────────────────────────────────
    analysis: Optional[ParsedAnalysis]

    # ── Section 4: Write path ─────────────────────────────────────────────────
    write_path:  Optional[str]   # value of 'write <path>' (None if absent)
    write_first: Optional[int]   # physical line index, or None if absent
    write_last:  Optional[int]

    # ── Section 5: Save list ──────────────────────────────────────────────────
    save_signals:  list[str]        # tokens from 'save …'; [] means 'save all' / absent
    save_first:    Optional[int]    # physical line index, or None if absent
    save_last:     Optional[int]

    # ── Read-only control info ────────────────────────────────────────────────
    control_first: int         # line index of '.control'
    control_last:  int         # line index of '.endc'

    # ── Analysis .csparam lines in deck (.csparam __field__='expr') ───────────
    analysis_csparam_first: Optional[int]   # line index of first such line, or None
    analysis_csparam_last:  Optional[int]   # line index of last such line, or None

    # ── Metadata ──────────────────────────────────────────────────────────────
    sym_name:    str
    netlist_inc: Optional[Path]   # resolved path of the .inc'd subckt netlist

    # ─────────────────────────────────────────────────────────────────────────

    def render(self) -> str:
        """Reconstruct the testbench with current params/sources/analysis/write_path.

        Builds a list of (first, last, new_lines) replacements — one per owned
        section — then applies them in reverse line order so earlier replacements
        do not shift the indices of later ones.
        """
        replacements: list[tuple[int, int, list[str]]] = []

        # ── Params: consolidate all blocks into the first; empty the rest ─────
        if self.param_blocks:
            new_block = _render_param_block(list(self.params.keys()), self.params)
            first_f, first_l, _ = self.param_blocks[0]
            replacements.append((first_f, first_l, new_block))
            for f, l, _ in self.param_blocks[1:]:
                replacements.append((f, l, []))

        # ── Sources: replace each V-source line span ───────────────────────────
        for src in self.sources:
            replacements.append((
                src.line_first, src.line_last,
                [_render_source_line(src)],
            ))

        # ── Analysis csparams: replace or insert before .control ─────────────
        if self.analysis is not None:
            new_csparams = _render_analysis_csparams(self.analysis)
            if self.analysis_csparam_first is not None:
                replacements.append((
                    self.analysis_csparam_first, self.analysis_csparam_last,
                    new_csparams,
                ))
            elif new_csparams:
                cf = self.control_first
                replacements.append((cf, cf - 1, new_csparams))

        # ── Analysis: replace the analysis command line ───────────────────────
        if self.analysis is not None:
            replacements.append((
                self.analysis.line_first, self.analysis.line_last,
                [_render_analysis_line(self.analysis)],
            ))

        # ── Write path: replace existing line or insert after analysis ────────
        if self.write_path is not None:
            new_write = f'write {self.write_path}\n'
            if self.write_first is not None:
                replacements.append((self.write_first, self.write_last, [new_write]))
            elif self.analysis is not None:
                # Insert immediately after the analysis line (slice trick: first > last)
                al = self.analysis.line_last
                replacements.append((al + 1, al, [new_write]))

        # ── Save list: replace existing statement or insert after analysis ────
        if self.save_signals:
            new_save = _render_save_lines(self.save_signals)
            if self.save_first is not None:
                replacements.append((self.save_first, self.save_last, new_save))
            elif self.analysis is not None:
                al = self.analysis.line_last
                replacements.append((al + 1, al, new_save))

        return _apply_replacements(self.raw_lines, replacements)


# ── Public API ────────────────────────────────────────────────────────────────

def parse_testbench(path: Path) -> ParsedTestbench:
    """Parse a top-level SPICE testbench file into a ParsedTestbench.

    Raises ValueError if no .control/.endc block is found.
    """
    raw_text  = path.read_text(errors='replace')
    raw_lines = raw_text.splitlines(keepends=True)
    logical   = _join_continuations(raw_lines)

    # ── Locate .control / .endc ───────────────────────────────────────────────
    ctrl_first = ctrl_last = -1
    for text, first, last in logical:
        if _CONTROL_RE.match(text) and ctrl_first == -1:
            ctrl_first = first
        elif _ENDC_RE.match(text) and ctrl_first != -1 and ctrl_last == -1:
            ctrl_last = last
            break

    if ctrl_first == -1 or ctrl_last == -1:
        raise ValueError(f'No .control/.endc block found in {path.name}')

    # ── Section 1: Parameters (netlist body only, before .control) ────────────
    params: dict[str, str] = {}
    param_blocks: list[tuple[int, int, list[str]]] = []

    for text, first, last in logical:
        if first >= ctrl_first:
            break
        m = _PARAM_RE.match(text)
        if not m:
            continue
        rest = m.group(1).strip()
        names_in_block: list[str] = []
        for pm in _PAIR_RE.finditer(rest):
            name, val = pm.group(1), pm.group(2)
            params[name] = val
            names_in_block.append(name)
        param_blocks.append((first, last, names_in_block))

    # ── Section 2: V-sources (netlist body only) ──────────────────────────────
    sources: list[ParsedSource] = []

    for text, first, last in logical:
        if first >= ctrl_first:
            break
        m = _VSRC_RE.match(text)
        if not m:
            continue
        name, pos, neg, spec_str = (m.group(1).upper(), m.group(2),
                                    m.group(3), m.group(4).strip())
        sources.append(ParsedSource(
            name=name, node_pos=pos, node_neg=neg,
            spec=_parse_source_spec(spec_str),
            line_first=first, line_last=last,
        ))

    # ── Netlist .inc path and sym_name ────────────────────────────────────────
    # Prefer a SPICE netlist extension (.spice/.sp/.cir/.circ) over model files.
    _NETLIST_EXTS = {'.spice', '.sp', '.cir', '.circ'}
    netlist_inc: Optional[Path] = None
    _fallback_inc: Optional[Path] = None
    sym_name: str = ''

    for text, first, last in logical:
        if first >= ctrl_first:
            break
        m = _INC_RE.match(text)
        if m:
            raw_p = m.group(1).strip().strip('"\'')
            p = Path(raw_p).expanduser()
            if not p.is_absolute():
                p = (path.parent / p).resolve()
            if p.exists():
                if p.suffix.lower() in _NETLIST_EXTS:
                    if netlist_inc is None:
                        netlist_inc = p
                elif _fallback_inc is None:
                    _fallback_inc = p
        if not sym_name:
            m = _XDUT_RE.match(text)
            if m:
                tokens = [t for t in m.group(1).split() if '=' not in t]
                if tokens:
                    sym_name = tokens[-1]

    if netlist_inc is None:
        netlist_inc = _fallback_inc

    if not sym_name:
        stem = path.stem
        sym_name = stem[:-3] if stem.endswith('_tb') else stem

    # ── Scan deck for analysis .csparam lines (.csparam __field__='expr') ────
    _analysis_csparams: dict[str, str] = {}   # field -> expr
    analysis_csparam_first: Optional[int] = None
    analysis_csparam_last:  Optional[int] = None

    for text, first, last in logical:
        if first >= ctrl_first:
            break
        m = _CSPARAM_AN_RE.match(text)
        if m:
            field = m.group(1).lower()
            expr  = m.group(2).strip()
            _analysis_csparams[field] = expr
            if analysis_csparam_first is None:
                analysis_csparam_first = first
            analysis_csparam_last = last

    # ── Sections 3 & 4: Analysis + Write path (inside .control) ──────────────
    analysis:    Optional[ParsedAnalysis] = None
    write_path:  Optional[str]  = None
    write_first: Optional[int]  = None
    write_last:  Optional[int]  = None
    save_signals: list[str]     = []
    save_first:   Optional[int] = None
    save_last:    Optional[int] = None

    for text, first, last in logical:
        # Only scan lines strictly inside the .control block
        if first <= ctrl_first or (ctrl_last != -1 and first >= ctrl_last):
            continue

        if analysis is None:
            m = _TRAN_RE.match(text)
            if m:
                g = list(m.groups())
                for i, val in enumerate(['tstep', 'tstop', 'tstart', 'tmax']):
                    raw = g[i]
                    if raw is None:
                        continue
                    ref = re.match(r'^\$&__([a-z]+)__$', raw, re.IGNORECASE)
                    if ref and ref.group(1) in _analysis_csparams:
                        g[i] = _analysis_csparams[ref.group(1)]
                analysis = ParsedAnalysis(
                    sim_type='tran',
                    params={
                        'tstep':  g[0],
                        'tstop':  g[1],
                        'tstart': g[2] or '',
                        'tmax':   g[3] or '',
                    },
                    line_first=first, line_last=last,
                )
                continue
            m = _AC_RE.match(text)
            if m:
                analysis = ParsedAnalysis(
                    sim_type='ac',
                    params={
                        'variation': m.group(1), 'nd':     m.group(2),
                        'fstart':    m.group(3), 'fstop':  m.group(4),
                    },
                    line_first=first, line_last=last,
                )
                continue
            m = _DC_RE.match(text)
            if m:
                analysis = ParsedAnalysis(
                    sim_type='dc',
                    params={
                        'srcnam': m.group(1), 'vstart': m.group(2),
                        'vstop':  m.group(3), 'vincr':  m.group(4),
                    },
                    line_first=first, line_last=last,
                )
                continue
            if _OP_RE.match(text):
                analysis = ParsedAnalysis(
                    sim_type='op', params={},
                    line_first=first, line_last=last,
                )
                continue

        if write_path is None:
            m = _WRITE_RE.match(text)
            if m:
                write_path  = m.group(1)
                write_first = first
                write_last  = last
                continue

        m = _SAVE_RE.match(text)
        if m:
            # A large signal list may be split across several back-to-back
            # 'save' statements (see _render_save_lines — ngspice rejects a
            # single 'save' once its argument count crosses an internal
            # limit). Accumulate tokens from every such statement instead of
            # only the first, and track the full first..last span so
            # render() replaces all of them, not just the first.
            tokens = m.group(1).split()
            if tokens == ['all']:
                save_signals = []
            else:
                save_signals.extend(tokens)
            if save_first is None:
                save_first = first
            save_last = last

    return ParsedTestbench(
        path=path,
        raw_lines=raw_lines,
        params=params,
        param_blocks=param_blocks,
        sources=sources,
        analysis=analysis,
        write_path=write_path,
        write_first=write_first,
        write_last=write_last,
        save_signals=save_signals,
        save_first=save_first,
        save_last=save_last,
        control_first=ctrl_first,
        control_last=ctrl_last,
        analysis_csparam_first=analysis_csparam_first,
        analysis_csparam_last=analysis_csparam_last,
        sym_name=sym_name,
        netlist_inc=netlist_inc,
    )


def source_vals_from_parsed(
    sources: list[ParsedSource],
    port_names: list[str],
) -> dict[str, dict]:
    """Map ParsedSource list to a SourcesDialog-compatible {port: spec} dict.

    Two matching strategies (tried in order):
      1. Strip leading 'V' from source name → compare to port names (case-insensitive).
      2. Match source's positive node to a port name (handles non-standard naming).

    Port names are indexed both bracketed and bracket-stripped: which form a
    source's own name/net actually uses depends on the design (xschem's
    flattened bus net names aren't consistently bracketed or stripped across
    designs — see _source_net_name() in run_sim_ui.py), so matching must
    accept either.
    """
    port_upper: dict[str, str] = {}
    for p in port_names:
        port_upper[p.upper()] = p
        port_upper[strip_bus_brackets(p).upper()] = p
    result: dict[str, dict] = {}

    for src in sources:
        matched_port: Optional[str] = None

        # Strategy 1: V-prefix convention (VIN → IN, VVDD → VDD)
        if src.name[:1] == 'V' and len(src.name) > 1:
            cand = src.name[1:].upper()
            if cand in port_upper:
                matched_port = port_upper[cand]

        # Strategy 2: positive node matches a port name
        if matched_port is None:
            node_up = src.node_pos.upper()
            if node_up in port_upper:
                matched_port = port_upper[node_up]

        if matched_port is not None and matched_port not in result:
            result[matched_port] = dict(src.spec)

    return result


def update_parsed_sources(
    parsed_tb: ParsedTestbench,
    source_vals: dict[str, dict],
) -> None:
    """Apply source_vals edits back to parsed_tb.sources (in-place).

    Uses the same two-strategy matching as source_vals_from_parsed, indexed
    both bracketed and bracket-stripped (see that function's docstring).
    """
    vals_upper: dict[str, dict] = {}
    for k, v in source_vals.items():
        vals_upper[k.upper()] = v
        vals_upper[strip_bus_brackets(k).upper()] = v

    for src in parsed_tb.sources:
        matched: Optional[dict] = None

        if src.name[:1] == 'V' and len(src.name) > 1:
            cand = src.name[1:].upper()
            if cand in vals_upper:
                matched = vals_upper[cand]

        if matched is None:
            node_up = src.node_pos.upper()
            if node_up in vals_upper:
                matched = vals_upper[node_up]

        if matched is not None:
            src.spec = dict(matched)


# ── Private helpers ───────────────────────────────────────────────────────────

def _join_continuations(raw_lines: list[str]) -> list[tuple[str, int, int]]:
    """Return (joined_text, first_lineno, last_lineno) for each logical SPICE line.

    Continuation lines (first non-whitespace char is '+') are appended to the
    preceding logical line.  Line indices are 0-based physical positions in
    raw_lines.
    """
    result: list[tuple[str, int, int]] = []
    i = 0
    n = len(raw_lines)
    while i < n:
        text  = raw_lines[i].rstrip('\n\r')
        first = i
        while i + 1 < n:
            nxt = raw_lines[i + 1].lstrip()
            if nxt.startswith('+'):
                i   += 1
                text = text + ' ' + nxt[1:].lstrip().rstrip('\n\r')
            else:
                break
        result.append((text, first, i))
        i += 1
    return result


def _parse_source_spec(spec_str: str) -> dict:
    """Convert a V-source value string to a spec dict.

    Handles PULSE, SIN, PWL, and DC (bare value or 'DC value').
    """
    s = spec_str.strip()

    m = _PULSE_RE.search(s)
    if m:
        args = m.group(1).split()
        keys = ['v1', 'v2', 'td', 'tr', 'tf', 'pw', 'per', 'np']
        result: dict = {'type': 'PULSE'}
        for k, v in zip(keys, args):
            result[k] = v
        result.setdefault('np', '')
        return result

    m = _SIN_RE.search(s)
    if m:
        args = m.group(1).split()
        keys = ['vo', 'va', 'freq', 'td', 'theta', 'phase']
        result = {'type': 'SINE'}
        for k, v in zip(keys, args):
            result[k] = v
        return result

    m = _PWL_RE.search(s)
    if m:
        tokens = m.group(1).split()
        points = [[tokens[i], tokens[i + 1]]
                  for i in range(0, len(tokens) - 1, 2)]
        return {'type': 'PWL', 'points': points}

    # DC — strip optional 'DC' keyword
    dc_val = re.sub(r'^DC\s+', '', s, flags=re.IGNORECASE).strip()
    return {'type': 'DC', 'v': dc_val}


def _render_source_spec(spec: dict) -> str:
    """Render a spec dict back to a V-source value string."""
    stype = spec.get('type', 'DC')

    if stype == 'PULSE':
        v1  = spec.get('v1',  '0')
        v2  = spec.get('v2',  "'VDD'")
        td  = spec.get('td',  '0')
        tr  = spec.get('tr',  '1p')
        tf  = spec.get('tf',  '1p')
        pw  = spec.get('pw',  '4p')
        per = spec.get('per', '10p')
        np_ = str(spec.get('np', '')).strip()
        args = f'{v1} {v2} {td} {tr} {tf} {pw} {per}'
        if np_:
            args += f' {np_}'
        return f'PULSE({args})'

    if stype == 'SINE':
        return (f"SIN({spec.get('vo', '0')} {spec.get('va', chr(39)+'VDD'+chr(39))} "
                f"{spec.get('freq', '1g')} {spec.get('td', '0')} "
                f"{spec.get('theta', '0')} {spec.get('phase', '0')})")

    if stype == 'PWL':
        points = spec.get('points', [])
        if points:
            pts = ' '.join(f'{t} {v}' for t, v in points)
            return f'PWL({pts})'
        return 'PWL(0 0)'

    # DC
    v = spec.get('v', '0')
    return v if v else '0'


def _render_source_line(src: ParsedSource) -> str:
    return f'{src.name} {src.node_pos} {src.node_neg} {_render_source_spec(src.spec)}\n'


def _render_save_lines(
    names: list[str], chunk_size: int = 8, max_per_statement: int = 900
) -> list[str]:
    """Render one or more 'save' statements, chunking names across '+'
    continuation lines within each statement.

    ngspice's `save` command silently rejects the *entire* statement with
    "save: too many args." once the argument count exceeds an internal cap
    (1000 — see LOTS in ngspice's cpdefs.h). `save` is cumulative across
    separate statements, so once a signal list grows past max_per_statement
    it's split into multiple back-to-back 'save' statements instead of one
    giant one — behaviourally identical, but safely under ngspice's per-
    command limit no matter how large the list gets.
    """
    if not names:
        return []
    lines: list[str] = []
    for start in range(0, len(names), max_per_statement):
        group = names[start:start + max_per_statement]
        lines.append('save\n')
        for i in range(0, len(group), chunk_size):
            chunk = group[i:i + chunk_size]
            lines.append('+ ' + ' '.join(chunk) + '\n')
    return lines


def _render_param_block(names: list[str], params: dict[str, str]) -> list[str]:
    """Render the given param names as a .param block with one continuation per param."""
    if not names:
        return []
    lines = ['.param\n']
    for name in names:
        lines.append(f'+ {name}={params[name]}\n')
    return lines


def _has_param_refs(v: str) -> bool:
    """True if v contains standalone .param identifier tokens (needs .csparam)."""
    s = str(v).strip().strip('{}').strip()
    if not s:
        return False
    if re.match(r'^\$&__[a-z]+__$', s, re.IGNORECASE):
        return False   # already a resolved csparam ref
    normalized = re.sub(r'\$&', '', s)
    converted  = re.sub(r'\b([A-Za-z_][A-Za-z_0-9]*)\b', '\x00', normalized)
    return converted != normalized


def _csparam_ref(field: str, v: str) -> str:
    """Return $&__field__ if v has .param refs, else return v stripped of artifacts."""
    s = str(v).strip().strip('{}').strip()
    return f'$&__{field}__' if _has_param_refs(s) else s


def _render_analysis_csparams(analysis: ParsedAnalysis) -> list[str]:
    """Return .csparam __field__='expr' lines for params that are expressions."""
    _blank = lambda v: not v or str(v).strip().lower() in ('none', '')
    p = analysis.params
    lines: list[str] = []
    if analysis.sim_type == 'tran':
        fields = [('tstep', '1p'), ('tstop', '10n'), ('tstart', ''), ('tmax', '')]
    elif analysis.sim_type == 'ac':
        fields = [('nd', '10'), ('fstart', '1k'), ('fstop', '100g')]
    elif analysis.sim_type == 'dc':
        fields = [('vstart', '0'), ('vstop', '1'), ('vincr', '0.01')]
    else:
        fields = []
    for field, default in fields:
        raw = p.get(field, default)
        if _blank(raw):
            continue
        v = str(raw).strip().strip('{}').strip()
        if v and _has_param_refs(v):
            lines.append(f".csparam __{field}__='{v}'\n")
    return lines


def _render_analysis_line(analysis: ParsedAnalysis) -> str:
    """Render the analysis command for use inside a .control block (no leading dot).

    Expression parameters use $&__field__ to reference deck-level .csparam values.
    """
    p = analysis.params
    if analysis.sim_type == 'tran':
        _blank = lambda v: not v or str(v).strip().lower() in ('none', '')
        tstep  = _csparam_ref('tstep',  p.get('tstep',  '1p'))
        tstop  = _csparam_ref('tstop',  p.get('tstop',  '10n'))
        tstart_raw = str(p.get('tstart', '')).strip()
        tmax_raw   = str(p.get('tmax',   '')).strip()
        tstart = '' if _blank(tstart_raw) else _csparam_ref('tstart', tstart_raw)
        tmax   = '' if _blank(tmax_raw)   else _csparam_ref('tmax',   tmax_raw)
        parts = ['tran', tstep, tstop]
        if tstart and tstart != '0':
            parts.append(tstart)
            if tmax:
                parts.append(tmax)
        elif tmax:
            parts += ['0', tmax]
        return ' '.join(parts) + '\n'

    if analysis.sim_type == 'ac':
        nd     = _csparam_ref('nd',     p.get('nd',     '10'))
        fstart = _csparam_ref('fstart', p.get('fstart', '1k'))
        fstop  = _csparam_ref('fstop',  p.get('fstop',  '100g'))
        return f"ac {p.get('variation','dec')} {nd} {fstart} {fstop}\n"

    if analysis.sim_type == 'dc':
        vstart = _csparam_ref('vstart', p.get('vstart', '0'))
        vstop  = _csparam_ref('vstop',  p.get('vstop',  '1'))
        vincr  = _csparam_ref('vincr',  p.get('vincr',  '0.01'))
        return f"dc {p.get('srcnam','V1')} {vstart} {vstop} {vincr}\n"

    if analysis.sim_type == 'op':
        return 'op\n'

    return f'{analysis.sim_type}\n'


def _apply_replacements(
    raw_lines: list[str],
    replacements: list[tuple[int, int, list[str]]],
) -> str:
    """Apply (first, last, new_lines) replacements to raw_lines in reverse order.

    Reverse order ensures that replacing an earlier span does not shift the
    indices of later spans.  When last < first the replacement is a pure
    insertion (lines[first:first] = new_lines).
    """
    lines = list(raw_lines)
    for first, last, new_lines in sorted(replacements, key=lambda x: x[0], reverse=True):
        lines[first:last + 1] = new_lines
    return ''.join(lines)
