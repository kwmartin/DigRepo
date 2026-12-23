# Ceq / Power Measurement Formulas

> **Consolidated into [`Power_Estimation.md`](Power_Estimation.md) (§4)**
> on 2026-10-15. This file is kept for reference; where the two differ,
> `docs/Power_Estimation.md` is current.

## Clock Timing Reference

CLK is PULSE(0 VDD 0 TR TF 0.5*PER-TR PER), TR=TF=1p — **for testbenches that
use this convention**. Some testbenches drive the DUT from a pulse with
period `2*PER` instead (one edge per `PER`, not two) — see "Why Ceq no longer
assumes an edge count" below. Do not hardcode either convention into the
power-measurement code; detect the real transition count from the trace.

    T_period = 1 / FCLK  (= PER)

---

## Case 1: VCP Supply Current Probe (e.g. XNAND0, XINV_1)

Signal: i(VCP_XNAND0_VDD)  — NEGATIVE when supply delivers current to DUT.
Supply voltage: v(VDD)  — may include noise or be adaptive.

Integration window: start 0.1*T before the 2nd CLK rising edge; run for
`N` periods. In the Power dialog this is "Analysis Interval" (named "N periods" until
2026-11-08): a number of PER, or an absolute time in ps / ns / µs for analog circuits with
no fixed clock; a time is converted to `N = interval / T_period` (not rounded; a PER value
is rounded to whole periods as before).

    t_start  = 1.9 * T_period               (unless overridden by "Start after")
    T_window = N * T_period
    t_end    = t_start + T_window

    Q   = ∫ i(VCP) dt            from t_start to t_end     [signed, A·s]
    E   = ∫ -i(VCP) · v(VDD) dt  from t_start to t_end     [J; -i·V > 0 when supply delivers]

    Iavg = Q / T_window                  [A, negative for supply current]
    Pwr  = E / T_window                  [W, positive]

    n_events = count_events(i(VCP), t_start, t_end)   [see below]
    Ceq  = |Q| / (n_events * VDD_nominal)             [F]

Display: |Iavg| in µA, Pwr in µW, Ceq in fF. Since `Q = Iavg * T_window` and
`T_window = N * T_period`, `Ceq` can equivalently be written in terms of
`Iavg` — the value actually shown in the dialog — instead of `Q`:

    Ceq = |Iavg| * T_window / (n_events * VDD_nominal)
        = |Iavg| * N * T_period / (n_events * VDD_nominal)             [F]

**Why Ceq needs `n_events`:** a real static CMOS output normally draws supply
current only on its *charging* transition (0→VDD) — discharging just dumps
the load cap's stored charge to ground through the pull-down device, drawing
~0 from VDD (aside from a small short-circuit-current blip while both devices
briefly conduct during the input's finite slew). So over an `N`-period window
`Q` accumulates roughly one charging event's worth of charge per real output
cycle in that window — dividing by a plain `N` (assuming one charging event
per period) or not dividing at all (assuming exactly one event regardless of
`N`) both break for a window that doesn't contain exactly one such event.
`n_events` counts the actual charging events found in the trace instead of
assuming a fixed relationship to `N` or `T_period` — unless the "Events/period"
override is set (see `count_events` below), in which case `n_events` is
supplied directly instead of measured from the trace.

### Worked example — `TDER_6X2` / `XT1`

Real numbers from `TST_TDER_IN_6X2/power_meas_debug.log` (raw sig
`i(vcp_xt1_vdd)`, `xdut.xt1`), window: `Start after` = `10*PER`, `N periods` = `2`:

    T_period = 100 ps
    t_start  = 10 * 100 ps  = 1000 ps
    T_window = 2  * 100 ps  = 200 ps
    t_end    = 1000 ps + 200 ps = 1200 ps
    VDD_nominal = 0.8 V

Using `Iavg` directly — the value shown in the dialog's "I-Avg (µA)" column,
`249.49 µA` (magnitude; sign is dropped since only `|Iavg|` is displayed):

    Ceq = |Iavg| * N * T_period / (n_events * VDD)

    n_events (heuristic, count_events()) = 3
      Ceq = 249.49e-6 * 2 * 100e-12 / (3 * 0.8)
          = 4.9898e-14 / 2.4  = 2.0791e-14 F = 20.791 fF   (matches logged ceq=20.791 fF)

    n_events (Events/period override = 1, N = 2  →  n_events = 1*2 = 2)
      Ceq = 249.49e-6 * 2 * 100e-12 / (2 * 0.8)
          = 4.9898e-14 / 1.6  = 3.1186e-14 F = 31.186 fF

    n_events (Events/period override = 2, N = 2  →  n_events = 2*2 = 4)
      Ceq = 249.49e-6 * 2 * 100e-12 / (4 * 0.8)
          = 4.9898e-14 / 3.2  = 1.5593e-14 F = 15.593 fF   (matches a real dialog
          run with Events/period=2, see ~/tmp screenshot: Ceq=15.59 fF)

    [For reference, in terms of the underlying charge: Q = Iavg * T_window
     = -249.49e-6 * 2e-10 = -4.9898e-14 C, matching the logged Q=-4.9899e-14 C.]

`Iavg`/`Pwr` are unaffected by any of this — only `Ceq` depends on
`n_events`, and picking the wrong `n_events` changes the reported `Ceq` by
exactly the ratio of the two counts (`20.791 : 31.186 : 15.593` above is
`4 : 6 : 3`, i.e. inversely proportional to `n_events = 3 : 2 : 4`).

Which `n_events` is *physically* correct depends on how many real charging
pulses `XT1`'s aggregate VDD current actually shows in this window — not
something this doc can assert in the abstract. The calibration file's
`STATE: 2` Chngs.yml edge count over these same 2 periods (1 individual
edge/period, alternating direction) supports `n_events = 2` if `XT1` only
draws a charging pulse on one of `STATE`'s two edge directions per full
cycle — but supports `n_events = 4` instead if the cell's internal gates
each contribute their own charging pulse on *both* of `STATE`'s edges. Check
the actual `i(vcp_xt1_vdd)` waveform in this window (Waveform Viewer) to see
how many distinct charging pulses are really there before trusting either
override value.

---

## Case 2: Behavioral Probe (e.g. XINV_IDL / IDL_INV1, signal i(VPRB1))

Signal: i(VPRB1) — current into/out of the model's internal capacitance.
Sign convention (positive on rise, negative on fall, or vice versa) is
model-specific and MUST NOT be assumed.

Physics: each full-swing switching event dissipates energy

    ΔE_k = C·(ΔV)² / 2 = |ΔQ_k| · VDD / 2

regardless of whether it is a charge or discharge event (ΔV² is direction-
independent). Summing |ΔQ_k| over every event in the window — via a single
pointwise |i(t)| integral — can never let a charge event cancel a discharge
event, unlike summing the *signed* current in fixed rise/fall half-period
buckets (the original, buggy approach — see history below).

    t_start  = 1.9 * T_period
    T_window = N * T_period
    t_end    = t_start + T_window

    Q_abs    = ∫ |i(VPRB1)| dt   from t_start to t_end       [C, always ≥ 0]
    n_events = count_events(i(VPRB1), t_start, t_end)        [see below]

    Ceq  = Q_abs / (n_events * VDD_nominal)    [F]
    Iavg = -Q_abs / (2 * T_window)             [A, negative by convention]
    Pwr  = 0.5 * VDD_nominal * Q_abs / T_window   [W]

Display: |Iavg| in µA, Pwr in µW, Ceq in fF.

**`Iavg`/`Pwr` don't need `n_events`** — they're already correct as a time
average over the whole window regardless of how many transitions occurred
inside it. Only `Ceq` (an equivalent-capacitance-per-transition figure) needs
to know the real transition count.

---

## `count_events` — detecting the real transition count (both cases)

Implemented as `_count_events()` in `_compute_power_from_raw`
(`run_sim_ui.py`). Do NOT hardcode an edge count (e.g. "2 per period" or
"1 per period") — different testbenches and different cells violate either
assumption (see history below). Instead, segment the raw current trace
within the window and count real pulses:

1. Segment into contiguous same-sign regions where `|i(t)|` exceeds
   `amp_frac` (default 5%) of the window's peak `|i|` — this drops the
   trace's noise/leakage floor.
2. Split a segment at a sign change even if the current never returns to
   zero between two pulses (adjacent charge/discharge pulses can run
   directly into each other with no gap — observed on XINV_IDL7).
3. Compute each segment's `|charge| = ∫|i| dt`.
4. A segment counts as a real transition only if its `|charge|` is at least
   `charge_frac` (default 20%) of the largest segment's `|charge|` in the
   window — this filters short-circuit-current blips and small DC leakage
   baselines that would otherwise be miscounted as switching events (seen on
   XINV_1's discharge edge: 0.16fC blip vs. 1.99fC real charging event).
5. `n_events` = number of segments passing that filter. If none pass,
   treat as 1 (avoid divide-by-zero) and note the window may not contain
   the expected activity.

**Known limitation:** this is a heuristic. A genuinely smaller-but-real
second transition (< `charge_frac` of the main one) would be filtered out
and Ceq would come out too high for that case. No hardcoded assumption was
better — it was actively wrong for the specific cases documented below —
but this heuristic can still be fooled by a pathological waveform. Check
`power_meas_debug.log` (`n_events=` lines) if a Ceq value looks surprising.

### Manual override — "Events/period"

`_count_events()`'s trace-segmentation heuristic can still mis-count real
transitions that ring or run into each other with no gap (see the
`TDER_6X2`/`XT1` example above: it detected 3 segments for a window with 2
real transitions). When you already know a probed circuit's true
transitions-per-period count — e.g. from a `Chngs.yml`/digital-simulation
transition count for the relevant node, or from knowing the cell's design
(a toggle/delay register with exactly one real transition per clock
period) — set it directly in the Power Measurement dialog's **"Events/period"**
field instead of relying on the heuristic.

- Leave it **blank** (the default) to keep using `_count_events()`.
- Set a value to override: `n_events = round(events_per_period * N)`, where
  `N` is the Analysis Interval in periods (`interval / T_period`) — this is used directly for `Ceq`'s divisor in place of
  the heuristic, for both Case 1 (VCP) and Case 2 (behavioral).
- Only present in SPICE mode (not shown for digital-mode power estimation,
  which doesn't use `_count_events`/`n_events` at all).
- **`Chngs.yml`/`_count_transitions_in_window` counts each individual edge
  separately, not rise+fall pairs**: a full `0→1→0` cycle counts as `2`, not
  `1`. Confirmed by the calibration file's own `CLK: 4` over `n_periods: 2`
  (`transitions['CLK'] = round(2 * n_periods)`, i.e. 2 individual edges —
  1 rise + 1 fall — per period). `STATE: 2` over those same 2 periods is
  therefore **1 individual edge per period** (alternating direction each
  period), not a rise+fall pair per period (which would read `4`, like `CLK`).
- **The right value differs by probe type** — do not read it directly off a
  node's raw `Chngs.yml` edge count without checking which case applies:
  - Case 2 (behavioral): `n_events` is total switching events, *either*
    direction — this usually matches a signal's raw `Chngs.yml` edge count
    directly (1:1, since both already count each edge individually).
  - Case 1 (VCP): `n_events` is meant to count only real *charging* pulses
    in the physical current waveform. For a single simple inverter-like
    output that's roughly half the node's total edge count (only the rising
    edges draw current) — but for a multi-gate standard-cell instance's
    *aggregate* VDD current (like `XT1` above), different internal gates can
    each contribute their own charging pulse on different edges, so the
    right count can end up matching the node's full edge count instead of
    half of it. Base it on what you know about the actual current waveform /
    cell design, not a blanket half-of-edges rule.
- Implementation: `events_per_period` parameter on
  `_compute_power_from_raw()`, `events_edit`/`events_per_period()` on
  `PowerMeasDialog` (`run_sim_ui.py`).

---

## History — two rounds of bugs found and fixed here

**Round 1 (2026-08-24): sign cancellation in Case 2.** The original formula
split each period into a rising half `[t_start+iT, t_start+iT+0.5T]` and
falling half `[t_start+iT+0.5T, t_start+(i+1)T]`, summed the *signed*
integral in each half across all N periods, and only took `abs()`
afterward. This assumed every rise-half bucket holds exactly one
positive-going pulse and every fall-half bucket holds exactly one
negative-going pulse. That broke for **XINV_IDL7**: its two real pulses (a
negative one near the first CLK edge, a positive one near the second) both
landed in *rise-half* buckets of two different periods, with opposite sign
— so the rise-half sum came out ≈0 instead of adding their magnitudes, and
the measured Ceq/Pwr collapsed to ≈0 (Ceq briefly read as slightly
negative). Fixed by switching to a single pointwise `∫|i(t)|dt` over the
whole window (`Q_abs` above), which can't let a charge event cancel a
discharge event.

**Round 2 (2026-08-24, same day): wrong edge-count divisor in both cases.**
Round 1's fix still divided `Q_abs` by a hardcoded `n_edges = 2 * N`
(assumed: 1 rise + 1 fall every single `T_period`). Investigating a
**XINV_1 vs. XINVI_4** comparison (same input net, same nominal load,
`INV2_1X1` vs. `IDL_INV1` models) surfaced two independent problems:

- `TST_INVRTRS`'s `VCLK` source has period `2*PER`, i.e. **one edge per
  `PER`, not two** — so a 2-period window contains 2 real transitions, not
  4. Dividing by 4 read XINVI_4's Ceq as 1.30fF when the real value (matched
  by the fixed formula, and confirmed against XINV_1's own Ceq of 2.50fF) is
  ~2.6fF.
- Case 1 (`XINV_1`, VCP probe) was never divided by any period/edge count
  at all — it happened to read close to correct in that one measurement
  only because the window coincidentally contained exactly one dominant
  charging event.
- Re-checking **XINV_IDL5/IDL6** (believed fixed and correct after round 1)
  showed they *also* only exhibit one real transition in the window, not
  two — round 1's `n_edges=2*N` divisor was overdividing them by ~4x too.
  Round 2 raised their reported Ceq from ~0.05fF to ~0.20–0.26fF.

Conclusion: there is no safe fixed edge-count assumption — it must be
measured from the trace. See `count_events` above. Any *previously saved*
`Measurements.yml` Ceq entries for behavioral probes (`measurement_type:
behavioral`) computed before this round-2 fix should be treated as
suspect and re-measured; `Iavg`/`Pwr` entries were not affected by either
round's bug.

---

## How to Distinguish the Cases in Code

- Case 1 (VCP supply current): signals from `_supply_probing[inst_path]`
- Case 2 (IDL_INV1 behavioral): signals from `_behavioral_probing[inst_path]`
  where the instance's subcircuit type is specifically `IDL_INV1`.
  Other subcircuit types appearing in `_behavioral_probing` in the future
  will require their own formula; treat unknown behavioral types as an error
  or skip with a console warning.

The subcircuit type for an inst_path can be looked up via `_inst_subckt[inst_path].name`.

`_compute_power_from_raw` must check the subcircuit type and dispatch to the
correct formula.  The supply voltage signal for Case 1 is v(vdd) from the raw
file (to handle noise or adaptive supplies).
