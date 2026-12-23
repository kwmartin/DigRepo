#!/usr/bin/env python3
"""Technology calibration from TST_INVRTR (docs/StaticAnalysis_101.md section 1).

    vy tech_calibrate.py std28            # netlist, write the deck, run it
    vy tech_calibrate.py std28 --no-run   # write the deck only

Inputs: TechCal/<tech>/tech.yml. The script netlists the technology's
TST_INVRTR schematic with xschem, and writes into TechCal/<tech>/:
  TST_INVRTR_cal.sp         the deck (from TechCal/TST_INVRTR_cal.sp.tmpl);
                            it runs directly: cd TechCal/<tech> && ngspice -b TST_INVRTR_cal.sp
  TST_INVRTR_subckts.spice  the schematic's subcircuits
  TST_INVRTR_cal.log        ngspice's output
  tech_constants.yml        TR0, TF0, IR, IF, c_w and the conditions
"""

import run_watch
run_watch.install()      # reports repeated reads and slow steps: docs/run_watch.md
import argparse
import datetime
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from lib.folders import local
from string import Template

import yaml

setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)

SIMLIB = Path(__file__).resolve().parent
TECHCAL = SIMLIB / "TechCal"
DECK, SUBCKTS, LOG, OUT = ("TST_INVRTR_cal.sp", "TST_INVRTR_subckts.spice",
                           "TST_INVRTR_cal.log", "tech_constants.yml")
SI = {"f": 1e-15, "p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "k": 1e3}
RESULTS = {"TR0": "TR0_s", "TF0": "TF0_s", "IR": "IR_A", "IF": "IF_A",
           "c_w": "c_w_F_per_width", "check_rise": "check_rise_s",
           "check_fall": "check_fall_s"}


def si(v):
    """'200p' -> 2e-10."""
    m = re.fullmatch(r"([-+0-9.eE]+)([a-zA-Z]?)", str(v).strip())
    return float(m.group(1)) * SI.get(m.group(2).lower(), 1.0)


def netlist(sch, td):
    """xschem's netlist of sch -> (top-level lines, subckt text)."""
    # xschem's exit status is nonzero even on success: test for the netlist
    p = subprocess.run(["xschem", "-q", "-x", "-n", "-s", "-o", td, str(sch)],
                       capture_output=True, text=True)
    f = Path(td) / f"{sch.stem}.spice"
    if not f.exists():
        sys.exit(f"xschem did not netlist {sch}:\n{p.stdout}{p.stderr}")
    text = f.read_text()
    head, _, rest = text.partition("**.ends")
    top = [l for l in head.splitlines()
           if l.strip() and not l.startswith("*")]
    sub = "\n".join(l for l in rest.splitlines() if l.strip() != ".end") + "\n"
    return top, sub


def top_level(lines, cfg):
    """The schematic's top level, with the IDL's IR, IF and the wiring caps
    made parameters of the deck."""
    out = []
    for l in lines:
        tok = l.split()
        if tok[0].upper() == cfg["idl_instance"].upper():
            l = re.sub(r"\bIR=\S+", "IR='IRP'", l)
            l = re.sub(r"\bIF=\S+", "IF='IFP'", l)
        elif tok[0].upper() in {c.upper() for c in cfg["wiring_caps"]}:
            tok[3] = "'CWIRE'"
            l = " ".join(tok)
        out.append(l)
    return "\n".join(out)


def deck_dict(cfg, top):
    vdd = float(cfg["vdd"])
    t_fall = si(cfg["edge_at"]) + si(cfg["edge_width"])
    return {
        "technology": cfg["technology"],
        "date": datetime.date.today().isoformat(),
        "schematic": cfg["schematic"],
        "options": cfg["options"],
        "temp_c": cfg["temp_c"],
        "model_includes": "\n".join(setTmplt(".include $m", {"m": m}) for m in cfg["models"]),
        "param_lines": "\n".join(setTmplt("+ $k=$v", {"k": k, "v": v})
                                 for k, v in cfg["params"].items()),
        "vdd": cfg["vdd"],
        "initial_current": cfg["initial_current"],
        "wiring_cap": cfg["wiring_cap"],
        "top_level": top,
        "edge_at": cfg["edge_at"],
        "edge_width": cfg["edge_width"],
        "osdi": cfg["osdi"],
        "lo": f"{0.1 * vdd:g}",
        "hi": f"{0.9 * vdd:g}",
        "inv_out": cfg["inv_out"],
        "idl_out": cfg["idl_out"],
        "inv_out_l": cfg["inv_out"].lower(),
        "idl_out_l": cfg["idl_out"].lower(),
        "idl_current": setTmplt("@b.$i.$s[i]", {"i": cfg["idl_instance"].lower(),
                                               "s": cfg["idl_out_source"].lower()}),
        # the IDL output's rising edge follows INV0's falling edge
        "q_from": f"{(t_fall - 5e-12) * 1e12:g}p",
        "q_to": f"{(t_fall + 150e-12) * 1e12:g}p",
        "load_width": cfg["load_width"],
        "tran_step": cfg["tran_step"],
        "tran_stop": cfg["tran_stop"],
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("tech", help="folder under TechCal/, e.g. std28")
    ap.add_argument("--no-run", action="store_true", help="write the deck only")
    args = ap.parse_args(argv)
    tdir = TECHCAL / args.tech
    cfg = yaml.safe_load((tdir / "tech.yml").read_text())
    sch = local(cfg["schematic"])
    with tempfile.TemporaryDirectory() as td:
        top, sub = netlist(sch, td)
    (tdir / SUBCKTS).write_text(sub)
    tmpl = (TECHCAL / "TST_INVRTR_cal.sp.tmpl").read_text()
    (tdir / DECK).write_text(setTmplt(tmpl, deck_dict(cfg, top_level(top, cfg))))
    print(f"wrote {tdir / DECK}")
    if args.no_run:
        return 0
    p = subprocess.run(["ngspice", "-b", DECK], cwd=tdir, capture_output=True, text=True)
    (tdir / LOG).write_text(p.stdout + p.stderr)
    res = {}
    for l in p.stdout.splitlines():
        tok = l.split()
        if len(tok) == 3 and tok[0] == "RESULT" and tok[1] in RESULTS:
            res[RESULTS[tok[1]]] = float(tok[2])
    if len(res) != len(RESULTS):
        print(f"ngspice did not report every RESULT; see {tdir / LOG}", file=sys.stderr)
        return 1
    err = max(abs(res["check_rise_s"] / res["TR0_s"] - 1), abs(res["check_fall_s"] / res["TF0_s"] - 1))
    out = {"technology": cfg["technology"], "date": datetime.date.today().isoformat(),
           "source": f"tech_calibrate.py, TechCal/{args.tech}/{DECK}",
           "conditions": {k: cfg[k] for k in ("vdd", "temp_c", "wiring_cap", "load_width", "schematic")},
           **{k: float(f"{v:.5g}") for k, v in res.items()},
           "check_error": float(f"{err:.3g}")}
    (tdir / OUT).write_text(yaml.safe_dump(out, sort_keys=False))
    for k, v in res.items():
        print(f"  {k:18s} {v:.5g}")
    print(f"  check error {err:.2%}  ->  {tdir / OUT}")
    return 0 if err < 0.01 else 1


if __name__ == "__main__":
    sys.exit(main())
