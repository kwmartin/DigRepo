# ToDo

Console errors seen from `vy run_sim_ui.py Qd_DDFS_TB` (2026-08-18). All three
live in `/home/martin/.xschem/verilogParse/` — the external design-library /
Verilog-parsing toolchain, *not* this SimLib repo — so none of these are
SimLib code bugs. `module_index` in `run_sim_ui.py` already handles broken
modules gracefully (logs `FAILED` and continues; or, for modules listed in
`verilogParse/lib/module_index_skip.yml` — currently `CMPL` and `Sine`, see
below — a one-line `SKIP` with no traceback), so they did not block the
`Qd_DDFS_TB` run itself. Investigated but not fixed — needs follow-up in the
xschem library / verilogParse tool, from a machine with that install.

## 1. `CMPL` — corrupted Verilog source (confirmed root cause)

`/home/martin/.xschem/verilogParse/ver_lib/CMPL.v` (regenerated same day,
20:27) has a header/body mismatch:
- Header declares ports `INVRT`, `IN[nbits-1:0]`, `OUT[nbits-1:0]`, and an
  undeclared parameter `nbits` (only `circuit`/`spiceprefix` are declared as
  parameters) — this is what throws
  `KeyError: "eval_expr: parameter 'nbits' not found in ['circuit', 'delay']"`
  in `parse_mod.py:convert_ioprt` → `resolve_width` → `lib/utils.py:eval_expr`.
- Body instantiates gates (`NOR1`, `NAND0`, `MXN0`..`MXN3`, `INV0`..`INV7`,
  etc.) using entirely different, undeclared signal names (`INVIN`, `A[0]`..
  `A[3]`, `S[0]`..`S[3]`, `INVON`) that don't match the header ports at all.

Looks like a template-substitution failure the last time this cell was
netlisted from its xschem schematic/symbol — the header and body belong to
two different things. **Fix**: regenerate/repair the `CMPL` symbol/schematic
in xschem so header and body agree, and `nbits` either becomes a real
parameter or gets replaced with a literal width.

Note: this is a real, still-unfixed bug in the standalone `CMPL` primitive,
but it turned out **not** to be a real dependency of `KM_CMPL12`/`TST_CMPL12`
— see "Already fixed" below. `CMPL` is now listed in
`verilogParse/lib/module_index_skip.yml`, so `update-all` no longer even
attempts it (one `SKIP` line instead of a traceback) — remove it from that
file once this bug is actually fixed.

## 2. `KM_MXDIFF_5X1` / `KM_MX_1_8X1` — inconclusive

Both `.v` files
(`/home/martin/.xschem/verilogParse/ver_lib/KM_MXDIFF_5X1.v`,
`KM_MX_1_8X1.v`) are syntactically valid on their own (58 and 68 lines,
checked in full). But the parser's reported error lines (442, 458, 464) are
far past either file's actual length — `verilogParse`'s frontend is choking
somewhere in the `` `include "TECH_DIG.inc" `` expansion, not in these
files' own text.

One lead: `/home/martin/.xschem/verilogParse/TECH_DIG.inc` defines
`` `MX_1_8X1 `` **twice** — line 36 (`10.7`) and line 71 (`30`) — a
duplicate macro definition. Didn't confirm this is the actual cause; would
need to trace `parse_verilog.py`'s preprocessor/include-expansion to find
the real failing line. **Next step**: instrument or step through
`verilogParse/parse_verilog.py`'s macro-expansion to find where "input" is
unexpectedly encountered relative to a `delay(20.2*1.0)`-style assign.

## 3. `Sine` / `DG_CMPL` — downstream cascade of #1

`Sine`'s hierarchy references module `DG_CMPL` (a wrapped/parameterized
variant of `CMPL`). Since `CMPL` fails to parse (#1), `DG_CMPL` never gets
indexed, so `module_index` reports `'DG_CMPL' not in any verilog source
directory` and `parse_mod.py:cnvrt_mdl`'s
`assert md is not None, f"Error: module definition not found in
{glbls.ast_modules}"` fires. Also cascades to `run_sim_ui`'s
`[run_sim_ui] Child pipeline failed for DG_CMPL` /
`DG_NOR2_2X1T` / a foundry mux cell. **Likely resolves itself once #1 is
fixed** — recheck after fixing `CMPL`. Like `CMPL`, `Sine` is now listed in
`verilogParse/lib/module_index_skip.yml` so it no longer spams a traceback
on every run — remove it from that file once this is fixed too.

---

## Already fixed this session (for reference — committed, not pushed)

- `run_sim_ui.py:validate_hierarchy_pin_orders` — false-positive "Stale
  pinOrder.yml entries detected" dialog for every module with bus ports
  (e.g. `Qd_DDFS`/`Qd_DDFS_TB`). Root cause: compared bus-collapsed
  `ast_modules/pinOrder.yml` names against per-bit-expanded SPICE port
  names without expanding the yml side first. Fixed via new
  `_expand_pinorder_entry()` helper.
- `run_sim_ui.py:check_netlist_port_consistency` — false-positive "No
  matching net" diagnostics (128 rows) for `Qd_DDFS_TB`. Root cause: the
  `Qd_Ddfs` instance in `Qd_DDFS_TB.sch` has `name=Qd_Ddfs` (no `X` prefix),
  so `parse_spice_subckts` misclassified it as a device instead of an
  instance, and the consistency check only scanned `top.instances` for
  real nets. Fixed by also folding `top.devices`' nets into `real_nets`,
  matching the existing pattern in `_compute_internal_nets`.
- `KM_CMPL12.sym`'s Verilog netlisting was broken by an unrelated bug
  compounded with a naming collision: (1) its `verilog_format` line was
  disabled by a leading `#`, so xschem fell back to named-connection
  (`.name(net)`) generation, which chokes on the symbol's combined
  `VDD,VSS` pin box, producing invalid `.VDD,VSS( VDD, VSS )` syntax; (2)
  its `template=` line had a stale `MODEL=CMPL` default (should be
  `MODEL=KM_CMPL12`), so even after fixing (1), the Verilog instantiation
  literally called itself `CMPL` instead of `KM_CMPL12` — colliding by name
  with the *actual*, unrelated, still-broken `CMPL` primitive (issue #1
  above) and dragging its failure into anything that instantiated
  `KM_CMPL12`. Fixed by uncommenting `verilog_format` and correcting
  `MODEL=CMPL` → `MODEL=KM_CMPL12` in
  `verilogParse/lib/std28_lib/km_lib/sym/KM_CMPL12.sym`.
- `run_sim_ui.py:_expand_pinorder_entry` — crashed
  (`TypeError: 'int' object is not iterable`) on modules whose
  `ast_modules/pinOrder.yml` entry was auto-generated from Verilog port
  order rather than derived from a schematic (seen on `TST_CMPL12`, which
  had no prior entry). Those auto-generated entries store bus ranges as a
  flat `[hi, lo]` list of ints, vs. the schematic-derived `[[hi, lo]]`
  nested list of strings the function originally assumed. Fixed by
  detecting which shape `bus_range[0]` is before unpacking.

Together, these three fixes get `TST_CMPL12`/`KM_CMPL12` fully through
`vy run_sim_ui.py TST_CMPL12` (`module_index` reports `TST_CMPL12 pipeline
complete`, `gen_verilog_tb` writes `TB_TST_CMPL12.v` cleanly) — verified
2026-08-22/23. `CMPL` and `Sine` (issues #1 and #3 above) are still open,
but no longer even attempted or block anything: both are listed in
`verilogParse/lib/module_index_skip.yml`, so `update-all` prints a one-line
`SKIP` instead of a traceback for each. See `verilogParse/PIPELINE.md`
("Skipping known-broken modules") for how that registry works.
