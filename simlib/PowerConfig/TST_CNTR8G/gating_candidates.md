# Clock-gating candidates: CNTR8G in TST_CNTR8G

Written by `vy sta_margin.py --write CNTR8G --tb TST_CNTR8G` on 2026-11-21 (plan
~/.claude/plans/sta-margin-for-clock-gating.md, steps 6-9). Data: `gating_candidates.yml`
and `timing_margins.yml` in this folder.

- Period 150.0 ps, KMARGIN 0.25: margin = period - (1 + KMARGIN) * D - clock-to-Q - setup.
- Activity a = changes of QP per clock cycle in `/home/martin/.xschem/simulations/tst_cntr8g_tb.vcd` (513 cycles).
- Gating one flip-flop (n = 1) replaces it by its self-clock-gated twin; it is
  recommended when the design still meets timing and the power saved is > 0.
- Timing borrowed: TLDR_6X2 uses TDR_6X2 (ff_sta.yml).
- Timing borrowed: TLDER_6X2 uses TDER_6X2 (ff_sta.yml).
- Energy model: TLDR_6X2 -> TLDR_6X2 (DG_TDR_6X2 variant TLDR_6X2), twin -> TLDER_6X2 (DG_TDER_6X2 variant TLDER_6X2).
- Not included: area, the clock-net load of the pins (assumed equal), groups n > 1.

| flip-flop | cell | twin | margin ps | gated: margin ps | a | saved uW | saved % | recommended |
|---|---|---|---:|---:|---:|---:|---:|---|
| CNTR0/TLD1 | TLDR_6X2 | TLDER_6X2 | 34.10 | 6.79 | 0.499 | -20.39 | -42.3 | no |
| CNTR0/TLD0 | TLDR_6X2 | TLDER_6X2 | 34.10 | 6.79 | 0.998 | -52.99 | -65.8 | no |
| CNTR0/TLD2 | TLDER_6X2 | is gated | 6.79 | - | 0.250 | - | - | - |
| CNTR0/XLD3 | TLDER_6X2 | is gated | 6.79 | - | 0.125 | - | - | - |
| CNTR1/TLD0 | TLDER_6X2 | is gated | 18.75 | - | 0.062 | - | - | - |
| CNTR1/TLD1 | TLDER_6X2 | is gated | 18.75 | - | 0.031 | - | - | - |
| CNTR1/TLD2 | TLDER_6X2 | is gated | 18.75 | - | 0.016 | - | - | - |
| CNTR1/TLD3 | TLDER_6X2 | is gated | 18.75 | - | 0.008 | - | - | - |

Recommended: 0 flip-flops, 0.00 uW saved of 128.66 uW (these flip-flops, at 150.0 ps).
All recommended ones gated together: none.
