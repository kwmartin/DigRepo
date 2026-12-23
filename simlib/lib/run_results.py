"""The stored results of the characterization and verification runs, one row
per judged figure, for `vy run_record.py --list` (docs/Characterization_Runs.md).

Each collector reads one flow's result files; the bands are in
PowerConfig/result_checks.yml. A row is stale when a schematic anywhere in
its testbench's hierarchy was saved after the result was written (the cell's
own schematic is not enough: SE2DIFFb_1X2, a subcell of every gated
flip-flop, changed after their verification), or when a Verilog model the
result recorded has changed since. A schematic counts as changed when its
content differs, in the library's git history, from its version at the
result's time; a re-save that only rewrites xschem's version header (or
its empty sections) doesn't count.
"""

import re
import subprocess
from datetime import datetime
from pathlib import Path

import yaml

SIMLIB = Path(__file__).resolve().parent.parent
CHECKS = SIMLIB / "PowerConfig" / "result_checks.yml"
LIBRARY = SIMLIB / "PowerConfig" / "library.yml"
CRITERIA = SIMLIB / "PowerConfig" / "verification.yml"
BENCH_DIRS = {"ff_equivalence": SIMLIB / "TstSchems" / "tb_equiv",
              "ff_directed": SIMLIB / "TstSchems" / "tb_directed"}
SYNC_TABLE = SIMLIB / "TechCal" / "std28" / "sync_table.yml"
POWER_CONFIG = SIMLIB / "PowerConfig"

_SYM_RE = re.compile(r"^C \{([^}]+?\.sym)\}", re.M)
# Lines an xschem re-save rewrites without a circuit change: the version
# header, and empty sections (file_version 1.2 drops the empty F {} of 1.3).
_HEADER_RE = re.compile(r"^(v \{xschem version=|[A-Z] \{\}\s*$)")


def _load(path):
    return yaml.safe_load(Path(path).read_text()) or {}


def _rel(path):
    path = Path(path)
    return str(path.relative_to(SIMLIB)) if path.is_relative_to(SIMLIB) else str(path)


class Hierarchy:
    """The schematics under a testbench or cell, from the .sch files
    themselves (each placed symbol's schematic, recursively)."""

    def __init__(self):
        cfg = _load(LIBRARY)
        self.root = Path(str(cfg["symbol_root"]).replace("~", str(Path.home())))
        self.index = {}
        for sch in self.root.glob("*/sch/*.sch"):
            self.index.setdefault(sch.stem, []).append(sch)
        self.tb_lib = cfg["testbench_lib"]
        self._cache = {}
        self._diffs = {}

    def sch_of(self, name):
        """The schematic(s) of a cell or testbench name: the testbench
        library's first, else every library's."""
        own = self.root / self.tb_lib / "sch" / f"{name}.sch"
        return [own] if own.exists() else list(self.index.get(name, []))

    def files(self, name):
        """Every schematic in the hierarchy under `name`."""
        if name in self._cache:
            return self._cache[name]
        seen, todo = set(), list(self.sch_of(name))
        while todo:
            sch = todo.pop()
            if sch in seen or not sch.exists():
                continue
            seen.add(sch)
            for sym in _SYM_RE.findall(sch.read_text(errors="replace")):
                todo += self.index.get(Path(sym).stem, [])
        self._cache[name] = sorted(seen)
        return self._cache[name]

    def changed_since(self, name, when):
        """The schematics under `name` whose content changed after `when`
        (a timestamp): a file saved later is compared, through the
        library's git history, with its version at `when`; a re-save that
        only rewrites xschem's version header or empty sections is not a change. A file git
        doesn't track counts as changed."""
        later = [f for f in self.files(name) if f.stat().st_mtime > when]
        if not later:
            return []
        key = (tuple(later), when)
        if key in self._diffs:
            return self._diffs[key]
        git = ["git", "-C", str(self.root)]
        rev = subprocess.run(git + ["rev-list", "-1", f"--before=@{int(when)}", "HEAD"],
                             capture_output=True, text=True).stdout.strip()
        rel = [str(f.relative_to(self.root)) for f in later]
        tracked = set(subprocess.run(git + ["ls-files", "--"] + rel, capture_output=True,
                                     text=True).stdout.split())
        changed = {f for f in rel if f not in tracked}
        if rev:
            diff = subprocess.run(git + ["diff", "--unified=0", rev, "--"] + rel,
                                  capture_output=True, text=True).stdout
            cur = None
            for ln in diff.splitlines():
                if ln.startswith("diff --git "):
                    cur = ln.split(" b/", 1)[1]
                elif ln[:1] in "+-" and not ln.startswith(("+++", "---")) \
                        and not _HEADER_RE.match(ln[1:]):
                    changed.add(cur)
        else:
            changed |= set(rel)
        out = [self.root / f for f in rel if f in changed]
        self._diffs[key] = out
        return out


def _stale(hier, name, when, models=None):
    """'' if current, else why not: the schematics in the hierarchy whose
    content changed after `when` (a timestamp), or a recorded model changed."""
    why = []
    if when is not None:
        for sch in hier.changed_since(name, when):
            why.append(f"{sch.stem}.sch {datetime.fromtimestamp(sch.stat().st_mtime):%Y-%m-%d %H:%M}")
    if models:
        import ff_equivalence as fe
        lib = fe.load_cfg()[2]
        for n, sha in models.items():
            f = fe.find_module(n, lib)
            if f and fe.module_sha(f[1]) != sha:
                why.append(f"model {n}")
    return ", ".join(why)


def judge(check, value, limit, frac):
    """PASS / MARGINAL / FAIL / NO CHECK for a value against its check."""
    kind = check["kind"]
    if kind == "none" or value is None:
        return "NO CHECK"
    if kind == "zero":
        return "PASS" if value == 0 else "FAIL"
    if kind == "min":
        if value < limit:
            return "FAIL"
        return "MARGINAL" if value < limit * (1 + frac) else "PASS"
    if kind == "abs_max":
        if abs(value) > limit:
            return "FAIL"
        return "MARGINAL" if abs(value) > limit * (1 - frac) else "PASS"
    raise ValueError(f"unknown check kind {kind}")


def _margin(check, value, limit):
    """How far from failing, as a fraction of the limit (sort key: lower is
    worse); None when not judged."""
    if value is None or check["kind"] in ("none",):
        return None
    if check["kind"] == "zero":
        return -1.0 if value else 1.0
    if check["kind"] == "min":
        return (value - limit) / limit
    return (limit - abs(value)) / limit


class Rows:
    def __init__(self):
        self.cfg = _load(CHECKS)
        self.frac = float(self.cfg["marginal_fraction"])
        crit = _load(CRITERIA)
        self.slack_limit = float(crit["failure"]["timing_min_slack_ps"])
        self.hier = Hierarchy()
        self.rows = []

    def add(self, key, value, *, cell, flow, case, testbench, source, when,
            models=None, rerun="", detail=""):
        check = self.cfg["checks"][key]
        limit = self.slack_limit if check.get("limit_from") == "verification" else check.get("limit")
        stale = _stale(self.hier, testbench, when, models)
        if stale and rerun.startswith("vy run_record.py"):
            rerun += " --current-circuit"      # the record's circuit is gone
        self.rows.append({
            "status": judge(check, value, limit, self.frac),
            "margin": _margin(check, value, limit),
            "cell": cell, "flow": flow, "case": case, "testbench": testbench,
            "check": key, "figure": check["figure"], "unit": check["unit"],
            "value": value, "limit": limit, "detail": detail,
            "stale": stale,
            "date": f"{datetime.fromtimestamp(when):%Y-%m-%d}" if when else "",
            "source": _rel(source), "rerun": rerun})


# ── Collectors, one per flow ────────────────────────────────────────────────────

def verification_benches(rows):
    """ff_equivalence and ff_directed benches: iVerilog equivalence, and the
    SPICE half's min slack and logic per cell."""
    import ff_spice_bench as fb
    for flow, root in BENCH_DIRS.items():
        for res in sorted(root.glob("*/*/results.yml")):
            bench, r = res.parent, _load(res)
            case, gated = bench.name, bench.parent.name
            stim = _load(bench / "stimulus.yml") if (bench / "stimulus.yml").exists() else {}
            models = {n: m["sha1"] for n, m in (stim.get("models") or {}).items()}
            mism = int(r.get("mismatches") or 0) + int(r.get("state_mismatches") or 0)
            rows.add("iverilog_equivalence", mism, cell=gated, flow=flow, case=case,
                     testbench=fb.testbench_of(gated), source=res, when=res.stat().st_mtime,
                     models=models)
            sp = bench / "spice" / f"results_{case}.yml"
            if not sp.exists():
                continue
            s = _load(sp)
            for cell, c in (s.get("cells") or {}).items():
                tb = fb.testbench_of(cell)
                rec = bench / "spice" / f"run_{case}_{tb}.yml"
                if flow == "ff_equivalence":
                    rerun = (f"vy run_record.py {_rel(rec)}" if rec.exists()
                             else f"vy run_record.py {_rel(bench)} --cell {cell}")
                else:
                    rerun = f"no record yet (directed); vy ff_spice_bench.py {_rel(bench)}"
                node = f"{c.get('node')} @ {round(float(c.get('edge_ps') or 0), 1)} ps"
                rows.add("spice_min_slack", c.get("min_slack_ps"), cell=cell, flow=flow,
                         case=case, testbench=tb, source=sp, when=sp.stat().st_mtime,
                         models=models, rerun=rerun, detail=node)
                if c.get("logic_mismatches"):
                    rows.add("logic_mismatches", c["logic_mismatches"], cell=cell, flow=flow,
                             case=case, testbench=tb, source=sp, when=sp.stat().st_mtime,
                             models=models, rerun=rerun)


def latches(rows):
    """characterize_latch: the out-of-sample power check (active and whole
    run; the quiet window is reported, not judged)."""
    for fit in sorted(POWER_CONFIG.glob("*/latch_fit.yml")):
        r = _load(fit)
        errs = [c["error"] for c in r.get("check") or []
                if c.get("error") is not None and c["name"] != "quiet"]
        worst = max(errs, key=abs) * 100 if errs else None
        tb = r.get("testbench") or fit.parent.name
        rows.add("latch_out_of_sample", worst, cell=r.get("cell", tb), flow="characterize_latch",
                 case=tb, testbench=tb, source=fit, when=fit.stat().st_mtime,
                 rerun=f"no record yet; vy characterize_latch.py {tb}",
                 detail=f"fit rms {r.get('rms_per_period', 0) * 100:.1f} % per period")


def dividers(rows):
    """characterize_divider: energy per cycle at the check periods against
    the nominal one, and correct outputs."""
    if not SYNC_TABLE.exists():
        return
    table = _load(SYNC_TABLE).get("cells") or {}
    for cell, r in sorted(table.items()):
        decks = list((SYNC_TABLE.parent / "sync").glob(f"{cell}_*.sp"))
        when = max((d.stat().st_mtime for d in decks), default=SYNC_TABLE.stat().st_mtime)
        checks = r.get("check") or []
        worst = max((c["vs_nominal"] for c in checks), key=abs, default=None)
        rerun = f"no record yet; vy characterize_divider.py std28 {cell}"
        rows.add("divider_out_of_sample", worst * 100 if worst is not None else None,
                 cell=cell, flow="characterize_divider", case="50/200 ps vs 100 ps",
                 testbench=cell, source=SYNC_TABLE, when=when, rerun=rerun)
        wrong = sum(not c.get("correct", True) for c in checks) + \
            sum(not x for x in (r.get("correct_at_nominal") or []))
        rows.add("divider_function", wrong, cell=cell, flow="characterize_divider",
                 case="outputs", testbench=cell, source=SYNC_TABLE, when=when, rerun=rerun)


def ff_calibrations(rows):
    """characterize_ff: the pair calibrations (no out-of-sample check)."""
    for cal in sorted(POWER_CONFIG.glob("*/spice_calibration.yml")):
        r = _load(cal)
        src = r.get("source") or {}
        cell = src.get("cell")
        if not cell:
            continue
        rows.add("ff_calibration", None, cell=cell, flow="characterize_ff",
                 case="pair calibration", testbench=cal.parent.name, source=cal,
                 when=cal.stat().st_mtime,
                 rerun=f"no record yet; vy characterize_ff.py --pair {cell}")


COLLECTORS = {"ff_equivalence": verification_benches, "characterize_latch": latches,
              "characterize_divider": dividers, "characterize_ff": ff_calibrations}


def collect():
    rows = Rows()
    for fn in dict.fromkeys(COLLECTORS.values()):
        fn(rows)
    order = {"FAIL": 0, "MARGINAL": 1, "PASS": 2, "NO CHECK": 3}
    rows.rows.sort(key=lambda r: (order[r["status"]],
                                  r["margin"] if r["margin"] is not None else 9e9,
                                  r["cell"], r["flow"], r["case"]))
    return rows
