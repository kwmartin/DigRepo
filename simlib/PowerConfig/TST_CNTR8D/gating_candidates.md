# Clock-gating candidates: KM_CNTR8D in TST_CNTR8D

Written by `vy sta_margin.py --write KM_CNTR8D --tb TST_CNTR8D` on 2026-11-21 (plan
~/.claude/plans/sta-margin-for-clock-gating.md, steps 6-9). Data: `gating_candidates.yml`
and `timing_margins.yml` in this folder.

- Period 150.0 ps, KMARGIN 0.25: margin = period - (1 + KMARGIN) * D - clock-to-Q - setup.
- Activity a = changes of QP per clock cycle in `/home/martin/.xschem/simulations/tst_cntr8d_tb.vcd` (260 cycles).
- Gating one flip-flop (n = 1) replaces it by its self-clock-gated twin; it is
  recommended when the design still meets timing and the power saved is > 0.
- Timing borrowed: TLDR_6X2 uses TDR_6X2 (ff_sta.yml).
- Timing borrowed: TLDER_6X2 uses TDER_6X2 (ff_sta.yml).
- Energy model: TLDR_6X2 -> TLDR_6X2 (DG_TDR_6X2 variant TLDR_6X2), twin -> TLDER_6X2 (DG_TDER_6X2 variant TLDER_6X2).
- Not included: area, the clock-net load of the pins (assumed equal), groups n > 1.

| flip-flop | cell | twin | margin ps | gated: margin ps | a | saved uW | saved % | recommended |
|---|---|---|---:|---:|---:|---:|---:|---|
| CNTR1/TLD3 | TLDR_6X2 | TLDER_6X2 | 45.09 | 18.32 | 0.012 | 11.45 | 69.4 | yes |
| CNTR1/TLD2 | TLDR_6X2 | TLDER_6X2 | 45.09 | 17.78 | 0.019 | 10.95 | 64.4 | yes |
| CNTR1/TLD1 | TLDR_6X2 | TLDER_6X2 | 45.09 | 17.78 | 0.035 | 9.94 | 55.2 | yes |
| CNTR1/TLD0 | TLDR_6X2 | TLDER_6X2 | 45.09 | 17.78 | 0.065 | 7.93 | 39.7 | yes |
| CNTR0/TLD3 | TLDR_6X2 | TLDER_6X2 | 45.09 | 17.78 | 0.127 | 3.91 | 16.3 | yes |
| CNTR0/TLD2 | TLDR_6X2 | TLDER_6X2 | 45.09 | 17.78 | 0.250 | -4.13 | -12.9 | no |
| CNTR0/TLD1 | TLDR_6X2 | TLDER_6X2 | 45.09 | 17.78 | 0.500 | -20.46 | -42.5 | no |
| CNTR0/TLD0 | TLDR_6X2 | TLDER_6X2 | 45.09 | 17.78 | 0.996 | -52.88 | -65.8 | no |

Recommended: 5 flip-flops, 44.19 uW saved of 256.05 uW (these flip-flops, at 150.0 ps).
All recommended ones gated together: worst margin 18.75 ps at CNTR0/TLD3/L.
