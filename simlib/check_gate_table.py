"""Check every gate in TechCal/<tech>/gate_table.yml (docs/StaticAnalysis_101.md 2.4,
2.5) and print a markdown summary row per gate.

    vy check_gate_table.py std28            # the cells of table_cells
    vy check_gate_table.py std28 NAND2_2X1  # just these
"""
import re
import sys
from functools import reduce
from pathlib import Path
from string import Template

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import gate_table  # noqa: E402

# the function a cell's name promises, of its independent inputs, per output
FUNCS = [(r"^INV", lambda v: {"OUT": 1 - v[0]}),
         (r"^BUF", lambda v: {"OUT": v[0]}),
         (r"^NAND", lambda v: {"OUT": 1 - min(v)}),
         (r"^NOR", lambda v: {"OUT": 1 - max(v)}),
         (r"^AND", lambda v: {"OUT": min(v)}),
         (r"^OR", lambda v: {"OUT": max(v)}),
         (r"^(S2DIFF|SNGL2DIFF)", lambda v: {"OUTP": v[0], "OUTN": 1 - v[0]}),
         (r"^SE2DIFF", lambda v: {"OUTP": v[0] & v[1], "OUTN": 1 - (v[0] & v[1])}),   # IN, E
         (r"^EXOR_DIFF", lambda v: {"OP": v[0] ^ v[1], "ON": 1 - (v[0] ^ v[1])}),
         (r"^EXOR", lambda v: {"OUT": reduce(lambda a, b: a ^ b, v)}),
         (r"^EXNOR1_4X1", lambda v: {"Z": 1 - (v[0] ^ v[1])}),
         (r"^EXNOR", lambda v: {"OUT": 1 - reduce(lambda a, b: a ^ b, v)}),
         (r"^FADDR", lambda v: {"SUM": v[0] ^ v[1] ^ v[2],                          # CIN, A, B
                                "COUT": int(v[0] + v[1] + v[2] >= 2)}),
         (r"^HADDRA", lambda v: {"SUM": v[0] ^ v[1], "COUT": v[0] & v[1]}),            # A, CIN
         (r"^HADDRB", lambda v: {"SUM": 1 - (v[0] ^ v[1]), "COUT": v[0] | v[1]}),
         (r"^(KM_)?HADDRC", lambda v: {"SUM": (1 - (v[0] ^ v[1])) & (1 - v[2]),       # A, CIN, ZERO
                                       "COUT": v[0] | v[1]}),
         (r"^(KM_)?MXB4", lambda v: {"OUT": v[2] if v[0] else v[1]}),                 # SN, A, B
         (r"^KM_ENBL_BFR2A", lambda v: {"QP": v[0] & v[1], "QN": 1 - (v[0] & v[1])})]  # DP, ENP


def function_issues(name, g):
    """Entries whose switching disagrees with the function of the cell's name."""
    f = next((f for r, f in FUNCS if re.match(r, name)), None)
    if f is None:
        return ["no function known for the name"]
    out = []
    for k, e in (g.get("transitions") or {}).items():
        old, _, new = k.partition(" -> ")
        before, after = f([int(x) for x in old.split()]), f([int(x) for x in new.split()])
        want = {o: [before[o], after[o]] for o in before}
        if e.get("out_levels") != want:
            out.append(f"FUNCTION {k}: simulated {e.get('out_levels')}, the name's function gives {want}")
    return out

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
ROW = "| $g | $ins | $w | $nl | $ns | $nn | $d1 | $c0 | $leak | $issues |"

TECHCAL = Path(__file__).resolve().parent / "TechCal"
t = yaml.safe_load((TECHCAL / sys.argv[1] / "gate_table.yml").read_text())
cw = t["c_w_F_per_width"] * 1e15
cells = sys.argv[2:] or [c for cs in yaml.safe_load((TECHCAL / "gate_line.yml").read_text())
                         ["table_cells"].values() for c in cs]
print("| Gate | Inputs | Widths | Codes | Switching | Non-sw. | Dly1 range | C0 range | Leakage range | Issues |")
print("|---|---|---|---|---|---|---|---|---|---|")
for name in cells:
    g = t["gates"].get(name)
    if g is None:
        print(setTmplt(ROW, dict(g=name, ins="", w="", nl="", ns="", nn="", d1="", c0="", leak="", issues="not in table")))
        continue
    issues = [] if "transitions" in g else ["old format (lines): rebuild with gate_line.py --all"]
    lw = g.get("load_widths", t["load_widths"])          # this cell's loads, as input widths
    sw, nsw, slow = gate_table.switching(g), gate_table.non_switching(g), gate_table.slowest_per_code(g)
    for k, ln in sw.items():
        d, c = ln["dly_ps"], ln["c_fF"]
        if any(x >= y for x, y in zip(d, d[1:])):
            issues.append(f"{k}: Dly not increasing {d}")
        if any(x >= y for x, y in zip(c, c[1:])):
            issues.append(f"{k}: C not increasing {c}")
        n = len(ln["switching"])
        for i, w in enumerate(lw[1:], 1):                # every load (3 or 4 of them)
            r = (c[i] - c[0]) / (n * w * cw)
            if not 0 < r < 1.3:
                issues.append(f"{k}: C{i}-C0 = {r:.2f} x CL")
        if min(c) < 0:
            issues.append(f"{k}: C < 0")
    for k, e in nsw.items():
        if min(e["c_fF"]) < -0.01:
            issues.append(f"non-sw {k}: C < 0 {e['c_fF']}")
    issues = function_issues(name, g) + issues
    # the ranges over the slowest transition of each code, as before 2026-10-23
    d1 = [ln["dly_ps"][1] for ln in slow.values()]
    c0 = [ln["c_fF"][0] for ln in slow.values()]
    lk = list(g["leakage_nW"].values())
    comp = g.get("complements")
    ins = " ".join(g["inputs"]) + (" (+" + " ".join(f"{c}=~{p}" for c, p in comp.items()) + ")" if comp else "")
    ws = sorted(set(g["widths"].values()))
    print(setTmplt(ROW, dict(
        g=name, ins=ins, w="/".join(f"{w:g}" for w in ws), nl=len(slow), ns=len(sw), nn=len(nsw),
        d1=f"{min(d1):.2f}-{max(d1):.2f} ps" if d1 else "-",
        c0=f"{min(c0):.2f}-{max(c0):.2f} fF" if c0 else "-",
        leak=f"{min(lk):.3g}-{max(lk):.3g} nW",
        issues="; ".join(issues) if issues else "none")))
