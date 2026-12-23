# Schematic work list

Generated 2026-12-20 by `vy lib/xsch_rate.py --worklist` (CarrySave; 81 s) from the rating of `docs/xsch_rate.md`: do not edit by hand,
run it again. Libraries: km_lib, km_tb_lib (under std28_lib). 194 files have a fault; 150 more are rated low.

- **(a) Faults**: a fault of the design rule check (`vy lib/xsch_items.py --check FILE` lists each with its place); each costs 1 point
  of the rating. Most faults first.
- **(b) Rated low, no fault**: below the threshold in the section's heading, lowest first. "Rules below 1" are the rules (score
  0..1) that pull the rating down; "Automatic" is a change `vy lib/xsch_rate.py --improve --apply FILE` can make, with the rating
  after it.

## km_lib

Not checked: 2 pairs on the do_not_check list (`lib/do_not_check.yaml`; `vy tools/do_not_check_ui.py`): `KM_ROMPPLN_8X20`, `KM_ROM_DCDR20`.

Not listed: 16 lowercase files with an uppercase twin (e.g. `sch/tst_lgc_gts.sch` beside `sch/TST_LGC_GTS.sch`; old copies,
their lowercase symbol names mostly no longer exist).

### (a) Faults: 143 files

| Faults | Rating | File | Type | Fault rules (violations) | Other rules below 1 (score) |
|---|---|---|---|---|---|
| 132 | 0.0 | `sch/TM_PDI_DIG10_BU.sch` | cell | no-detached-stubs 121, ports-reach-instances 11 | positive-coordinates 0.00 |
| 119 | 0.0 | `sch/TM_PDI_DIG11.sch` | cell | no-detached-stubs 108, ports-reach-instances 11 | positive-coordinates 0.00 |
| 108 | 0.0 | `sch/GRANITE_PLL_DIG_28HPM_4GHZ.sch` | cell | no-detached-stubs 66, ports-reach-instances 42 | aspect-ratio 0.05 |
| 108 | 0.0 | `sch/GRANITE_PLL_DIG_28HPM_4GHZ_BEH.sch` | cell | no-detached-stubs 66, ports-reach-instances 42 | aspect-ratio 0.00 |
| 108 | 0.0 | `sch/GRANITE_PLL_DIG_28HPM_4GHZ_VLG.sch` | cell | no-detached-stubs 66, ports-reach-instances 42 | aspect-ratio 0.00 |
| 85 | 0.0 | `sch/DIG_PLL28.sch` | cell | subcircuits-exist 2, no-detached-stubs 64, ports-reach-instances 19 | title-top-left 0.00, port-column 0.54, aspect-ratio 0.81 |
| 85 | 0.0 | `sch/DIG_PLL28_VLG.sch` | cell | subcircuits-exist 2, no-detached-stubs 64, ports-reach-instances 19 | title-top-left 0.00, port-column 0.54, aspect-ratio 0.80 |
| 83 | 0.0 | `sch/DIG_PLL28_BEH.sch` | cell | no-detached-stubs 64, ports-reach-instances 19 | positive-coordinates 0.00 |
| 66 | 0.0 | `sch/KM_CMU28_VLG.sch` | cell | subcircuits-exist 1, no-detached-stubs 40, ports-reach-instances 25 | title-top-left 0.00, port-column 0.58 |
| 65 | 0.0 | `sch/KM_CMU28.sch` | cell | no-detached-stubs 40, ports-reach-instances 25 | aspect-ratio 0.00 |
| 65 | 0.0 | `sch/KM_CMU28_BEH.sch` | cell | no-detached-stubs 40, ports-reach-instances 25 | aspect-ratio 0.00 |
| 35 | 0.0 | `sch/KM_HS_LGC5.sch` | cell | no-detached-stubs 22, ports-reach-instances 13 | positive-coordinates 0.00, aspect-ratio 0.14 |
| 34 | 0.0 | `sch/ADAPT2D.sch` | cell | no-floating-labels 17, ports-reach-instances 17 | positive-coordinates 0.00, port-column 0.94 |
| 32 | 0.0 | `sch/KM_REG_SLCT28C.sch` | cell | ports-reach-instances 32 | aspect-ratio 0.35 |
| 29 | 0.0 | `sch/KM_CLK_CHPPR_CVR.sch` | cell | no-detached-stubs 20, ports-reach-instances 9 | aspect-ratio 0.91 |
| 16 | 0.0 | `sch/KM_NDAC5.sch` | cell | no-detached-stubs 11, ports-reach-instances 5 | - |
| 16 | 0.0 | `sch/KM_NDAC5_NR.sch` | cell | no-detached-stubs 11, ports-reach-instances 5 | - |
| 16 | 0.0 | `sch/MLT8X8.sch` | cell | no-detached-stubs 16 | - |
| 14 | 0.0 | `sch/KM_FREQ_SYNTHI.sch` | cell | no-detached-stubs 9, ports-reach-instances 5 | - |
| 13 | 0.0 | `sch/KM_GAIN_BLK.sch` | cell | no-detached-stubs 13 | title-top-left 0.00, port-column 0.75, aspect-ratio 0.33 |
| 11 | 0.0 | `sch/KM_MXD_DVDR3.sch` | cell | no-detached-stubs 7, ports-reach-instances 4 | aspect-ratio 0.22 |
| 11 | 0.0 | `sch/KM_OUT_MX_DVDR.sch` | cell | no-detached-stubs 7, ports-reach-instances 4 | - |
| 10 | 0.0 | `sch/KM_LN2SIN.sch` | cell | no-detached-stubs 10 | title-top-left 0.00, port-column 0.88 |
| 10 | 0.0 | `sch/KM_OUT_MXDVDR2.sch` | cell | no-detached-stubs 7, ports-reach-instances 3 | positive-coordinates 0.00 |
| 10 | 0.0 | `sch/TST_ACCUM.sch` | bench | no-detached-stubs 10 | - |
| 8 | 1.3 | `sch/KM_OSC_DVDR4.sch` | cell | no-detached-stubs 7, ports-reach-instances 1 | positive-coordinates 0.00 |
| 8 | 1.4 | `sch/DIG_PLL28B.sch` | cell | no-detached-stubs 7, ports-reach-instances 1 | positive-coordinates 0.00 |
| 8 | 1.8 | `sch/KM_NOISE_SHP5.sch` | cell | label-width-matches-pin 8 | - |
| 7 | 1.0 | `sym/AMP_BEH2.sch` | cell | no-floating-labels 3, ports-reach-instances 3, unique-names 1 | - |
| 7 | 2.1 | `sch/DIG_PLL_28_BEH_BU.sch` | cell | label-width-matches-pin 3, ports-reach-instances 4 | title-top-left 0.00, port-column 0.59, aspect-ratio 0.98 |
| 7 | 2.4 | `sch/KM_QD_GNRT6B.sch` | cell | no-detached-stubs 7 | positive-coordinates 0.00 |
| 7 | 2.4 | `sch/KM_QD_DDF3.sch` | cell | ports-reach-instances 7 | - |
| 6 | 2.8 | `sch/KM_CMUDCO2_NO_OSC1.sch` | cell | ports-reach-instances 6 | positive-coordinates 0.00, aspect-ratio 0.26 |
| 6 | 3.4 | `sch/KM_HS_LGC3.sch` | cell | no-detached-stubs 3, label-width-matches-pin 1, ports-reach-instances 2 | positive-coordinates 0.00 |
| 6 | 3.4 | `sch/KM_HS_LGC4.sch` | cell | no-detached-stubs 3, label-width-matches-pin 1, ports-reach-instances 2 | positive-coordinates 0.00 |
| 6 | 3.7 | `sch/RD_DCO5_AMS.sch` | cell | ports-reach-instances 6 | - |
| 6 | 3.7 | `sch/KM_CMUDCO2_VLG.sch` | cell | ports-reach-instances 6 | - |
| 5 | 4.2 | `sch/KM_CMUDCO2_BEH.sch` | cell | ports-reach-instances 5 | positive-coordinates 0.00 |
| 4 | 4.8 | `sch/M1M_MULT_MX2.sch` | cell | ports-reach-instances 4 | aspect-ratio 0.00 |
| 4 | 4.8 | `sch/M3M_MULT_MX2.sch` | cell | ports-reach-instances 4 | aspect-ratio 0.00 |
| 4 | 5.0 | `sch/M4M_MULT_MX2.sch` | cell | ports-reach-instances 4 | aspect-ratio 0.31 |
| 4 | 5.0 | `sch/MTCH4_custom.sch` | cell | label-width-matches-pin 2, ports-reach-instances 2 | positive-coordinates 0.00, aspect-ratio 0.91 |
| 4 | 5.0 | `sch/GYR_BH.sch` | cell | unique-names 4 | positive-coordinates 0.00 |
| 4 | 5.1 | `sch/KM_MULT_MX2.sch` | cell | ports-reach-instances 4 | aspect-ratio 0.52 |
| 4 | 5.2 | `sch/KM_PHASE_DTCTR.sch` | cell | no-detached-stubs 3, unique-names 1 | positive-coordinates 0.00, port-column 0.71 |
| 4 | 5.4 | `sch/M2M_MULT_MX2.sch` | cell | ports-reach-instances 4 | - |
| 4 | 5.4 | `sch/DIG_PLL_CVR_BEH.sch` | cell | no-detached-stubs 1, label-width-matches-pin 3 | aspect-ratio 0.04 |
| 4 | 5.5 | `sch/KM_QDBTS_DLY.sch` | cell | label-width-matches-pin 2, ports-reach-instances 2 | - |
| 4 | 5.5 | `sch/KM_MX_1_8X1.sch` | cell | ports-reach-instances 4 | - |
| 4 | 5.6 | `sch/KM_PDBFR_DIFF.sch` | cell | no-detached-stubs 4 | aspect-ratio 0.24 |
| 4 | 5.6 | `sch/MULT_DIFF1.sch` | cell | no-detached-stubs 4 | aspect-ratio 0.33 |
| 4 | 5.8 | `sch/KM_QDACCUM2.sch` | cell | no-detached-stubs 2, ports-reach-instances 2 | - |
| 4 | 6.0 | `sch/KM_DEGLITCH5.sch` | cell | no-detached-stubs 4 | - |
| 3 | 5.6 | `sch/KM_OSC_DVDR2.sch` | cell | ports-reach-instances 3 | one-name-per-net 0.94, positive-coordinates 0.00, aspect-ratio 0.00 |
| 3 | 6.1 | `sch/KM_OSC_STG2.sch` | cell | no-detached-stubs 3 | positive-coordinates 0.00, aspect-ratio 0.41 |
| 3 | 6.2 | `sch/KM_OSC_STG_LP1.sch` | cell | no-detached-stubs 3 | no-zero-wires 0.98, positive-coordinates 0.00, aspect-ratio 0.53 |
| 3 | 6.2 | `sch/DIG_PLL_CVR1.sch` | cell | label-width-matches-pin 3 | title-top-left 0.00, port-column 0.68 |
| 3 | 6.2 | `sch/DIG_PLL_CVR_VLG.sch` | cell | label-width-matches-pin 3 | title-top-left 0.00, port-column 0.68 |
| 3 | 6.3 | `sch/KM_OSC_INDCTR_STG1.sch` | cell | no-detached-stubs 3 | title-top-left 0.00, port-column 0.75 |
| 3 | 6.4 | `sch/KM_QD_GNRT6.sch` | cell | no-detached-stubs 3 | positive-coordinates 0.00, aspect-ratio 0.93 |
| 3 | 6.4 | `sch/KM_CMU3.sch` | cell | label-width-matches-pin 2, ports-reach-instances 1 | aspect-ratio 0.00 |
| 3 | 6.6 | `sch/KM_QDACCUM3.sch` | cell | ports-reach-instances 3 | aspect-ratio 0.84 |
| 2 | 6.9 | `sch/KM_ROM_MEM.sch` | cell | ports-reach-instances 2 | - |
| 2 | 7.0 | `sch/KM_OUTDVDR2.sch` | cell | no-detached-stubs 1, ports-reach-instances 1 | title-top-left 0.00, port-column 0.71, aspect-ratio 0.71 |
| 2 | 7.1 | `sch/MTCH4.sch` | cell | ports-reach-instances 2 | positive-coordinates 0.00 |
| 2 | 7.1 | `sch/MTCH8.sch` | cell | ports-reach-instances 2 | title-top-left 0.00 |
| 2 | 7.1 | `sch/KM_BIAS_RCV4.sch` | cell | no-detached-stubs 2 | title-top-left 0.00, port-column 0.55, aspect-ratio 0.84 |
| 2 | 7.1 | `sch/KM_CNTR9B.sch` | cell | label-width-matches-pin 2 | title-top-left 0.00, port-column 0.50 |
| 2 | 7.2 | `sch/KM_INPUT_MX.sch` | cell | no-detached-stubs 1, ports-reach-instances 1 | title-top-left 0.00, port-column 0.90, aspect-ratio 0.81 |
| 2 | 7.2 | `sch/KM_CMPLX_MULT.sch` | cell | no-detached-stubs 1, unique-names 1 | positive-coordinates 0.00, port-column 0.62 |
| 2 | 7.2 | `sch/KM_OUTDVDR3.sch` | cell | no-detached-stubs 1, ports-reach-instances 1 | title-top-left 0.00, port-column 0.71, aspect-ratio 0.95 |
| 2 | 7.2 | `sch/KM_CMU3_BEH.sch` | cell | label-width-matches-pin 2 | title-top-left 0.00, port-column 0.60 |
| 2 | 7.4 | `sch/KM_CNST_VLT4.sch` | cell | no-detached-stubs 2 | positive-coordinates 0.00 |
| 2 | 7.4 | `sch/KM_AMX_VLG.sch` | cell | ports-reach-instances 2 | - |
| 2 | 7.6 | `sch/KM_INTGRT_DIFF.sch` | cell | no-detached-stubs 2 | aspect-ratio 0.34 |
| 2 | 7.7 | `sch/KM_SATBLCK13.sch` | cell | ports-reach-instances 2 | - |
| 2 | 7.7 | `sch/KM_SATBLCK16U.sch` | cell | ports-reach-instances 2 | - |
| 2 | 7.7 | `sch/KM_SATBLCK18_2.sch` | cell | ports-reach-instances 2 | - |
| 2 | 7.7 | `sch/KM_SATBLCK8_2.sch` | cell | ports-reach-instances 2 | - |
| 2 | 7.7 | `sch/KM_SATBLCK9_2.sch` | cell | ports-reach-instances 2 | - |
| 2 | 7.7 | `sch/KM_SWAPNOREG.sch` | cell | ports-reach-instances 2 | - |
| 2 | 7.7 | `sch/KM_TRNSF2NOREG.sch` | cell | ports-reach-instances 2 | - |
| 2 | 7.8 | `sch/KM_MULT2.sch` | cell | label-width-matches-pin 2 | aspect-ratio 0.66 |
| 2 | 7.8 | `sch/KM_LOOP_FLTR1.sch` | cell | no-detached-stubs 2 | port-column 0.75 |
| 2 | 7.9 | `sch/GYR_V2I.sch` | cell | no-detached-stubs 2 | - |
| 2 | 7.9 | `sch/MLT16X16.sch` | cell | label-width-matches-pin 2 | aspect-ratio 0.91 |
| 2 | 7.9 | `sch/KM_BG_STRTUP.sch` | cell | no-detached-stubs 2 | aspect-ratio 0.89 |
| 2 | 8.0 | `sch/KM_SATADDR18.sch` | cell | no-detached-stubs 2 | - |
| 2 | 8.0 | `sch/TST_DIG_FLPS28C.sch` | bench | no-floating-labels 2 | - |
| 1 | 7.6 | `sch/KM_MPH_OUT.sch` | cell | ports-reach-instances 1 | positive-coordinates 0.00, aspect-ratio 0.00 |
| 1 | 7.8 | `sch/KM_CMUDCO2_NR.sch` | cell | ports-reach-instances 1 | positive-coordinates 0.00, aspect-ratio 0.00 |
| 1 | 7.8 | `sch/KM_CMUDCO2.sch` | cell | ports-reach-instances 1 | positive-coordinates 0.00, aspect-ratio 0.00 |
| 1 | 7.9 | `sch/KM_DIFF_AMP_BEH1.sch` | cell | ports-reach-instances 1 | title-top-left 0.00, port-column 0.60, aspect-ratio 0.73 |
| 1 | 8.0 | `sch/KM_I_O_REGS28.sch` | cell | label-width-matches-pin 1 | title-top-left 0.00, port-column 0.58, aspect-ratio 0.57 |
| 1 | 8.0 | `sch/KM_GYR2.sch` | cell | ports-reach-instances 1 | positive-coordinates 0.00, aspect-ratio 0.51 |
| 1 | 8.0 | `sch/KM_BIAS_RCVR.sch` | cell | ports-reach-instances 1 | title-top-left 0.00, port-column 0.75 |
| 1 | 8.1 | `sch/KM_I_O_REGS28C.sch` | cell | ports-reach-instances 1 | title-top-left 0.00, port-column 0.61, aspect-ratio 0.72 |
| 1 | 8.1 | `sch/KM_NOISE_SHP3.sch` | cell | ports-reach-instances 1 | positive-coordinates 0.00, aspect-ratio 0.64 |
| 1 | 8.1 | `sch/KM_REF_SMPL.sch` | cell | ports-reach-instances 1 | positive-coordinates 0.00, aspect-ratio 0.70 |
| 1 | 8.1 | `sch/KM_CLK_DVDR3.sch` | cell | ports-reach-instances 1 | positive-coordinates 0.00, aspect-ratio 0.70 |
| 1 | 8.2 | `sch/KM_COEFF_MULT2.sch` | cell | ports-reach-instances 1 | positive-coordinates 0.00 |
| 1 | 8.2 | `sch/KM_MXD_DVDR2.sch` | cell | label-width-matches-pin 1 | title-top-left 0.00, port-column 0.62 |
| 1 | 8.2 | `sch/KM_MX_DVDR3.sch` | cell | label-width-matches-pin 1 | title-top-left 0.00, port-column 0.62 |
| 1 | 8.2 | `sch/KM_LN2SIN3.sch` | cell | ports-reach-instances 1 | title-top-left 0.00, port-column 0.87 |
| 1 | 8.3 | `sch/M2M_ROM_DCDR.sch` | cell | ports-reach-instances 1 | aspect-ratio 0.00 |
| 1 | 8.3 | `sch/KM_CLK_GT_DIFF.sch` | cell | no-detached-stubs 1 | positive-coordinates 0.00, aspect-ratio 0.68 |
| 1 | 8.3 | `sch/TST_LOSC_GF1.sch` | bench | label-width-matches-pin 1 | positive-coordinates 0.00 |
| 1 | 8.3 | `sch/KM_CLK_DVD3.sch` | cell | ports-reach-instances 1 | positive-coordinates 0.00 |
| 1 | 8.4 | `sch/M1M_MLT25P1.sch` | cell | ports-reach-instances 1 | aspect-ratio 0.42 |
| 1 | 8.4 | `sch/M1M_MULT_MX.sch` | cell | ports-reach-instances 1 | aspect-ratio 0.42 |
| 1 | 8.4 | `sch/KM_CLK_ONE_SHT.sch` | cell | no-detached-stubs 1 | aspect-ratio 0.00 |
| 1 | 8.5 | `sch/M3M_MULT_MX.sch` | cell | ports-reach-instances 1 | aspect-ratio 0.52 |
| 1 | 8.5 | `sch/KM_OSC_STG_GF2.sch` | cell | no-floating-labels 1 | aspect-ratio 0.18 |
| 1 | 8.6 | `sch/KM_ROM1_DCDR.sch` | cell | ports-reach-instances 1 | aspect-ratio 0.56 |
| 1 | 8.6 | `sch/KM_SWTCH1_0.sch` | cell | ports-reach-instances 1 | - |
| 1 | 8.6 | `sch/M1M_SWTCH1_0.sch` | cell | ports-reach-instances 1 | - |
| 1 | 8.6 | `sch/M2M_SWTCH1_0.sch` | cell | ports-reach-instances 1 | - |
| 1 | 8.6 | `sch/M4M_SWTCH1_0.sch` | cell | ports-reach-instances 1 | - |
| 1 | 8.7 | `sch/KM_RD_REGS.sch` | cell | ports-reach-instances 1 | aspect-ratio 0.64 |
| 1 | 8.7 | `sch/KM_RD_REGS28C.sch` | cell | ports-reach-instances 1 | aspect-ratio 0.64 |
| 1 | 8.7 | `sch/KM_MULT_MX.sch` | cell | ports-reach-instances 1 | - |
| 1 | 8.7 | `sch/M4M_MULT_MX.sch` | cell | ports-reach-instances 1 | - |
| 1 | 8.7 | `sch/KM_MLT_DCDR.sch` | cell | no-detached-stubs 1 | aspect-ratio 0.51 |
| 1 | 8.8 | `sch/KM_NOISE_SHP2.sch` | cell | ports-reach-instances 1 | - |
| 1 | 8.8 | `sch/KM_ROM_DCDR.sch` | cell | ports-reach-instances 1 | - |
| 1 | 8.8 | `sch/KM_TRN_3N.sch` | cell | ports-reach-instances 1 | - |
| 1 | 8.8 | `sch/CSA8S_A2_NEGE.sch` | cell | ports-reach-instances 1 | - |
| 1 | 8.8 | `sch/KM_CLK_DVDR1.sch` | cell | ports-reach-instances 1 | - |
| 1 | 8.8 | `sch/KM_CLK_DVDR2.sch` | cell | ports-reach-instances 1 | - |
| 1 | 8.8 | `sch/KM_DG_INTGRT1.sch` | cell | ports-reach-instances 1 | - |
| 1 | 8.8 | `sch/KM_NOISE_BLK1.sch` | cell | ports-reach-instances 1 | - |
| 1 | 8.9 | `sch/KM_OSCC.sch` | cell | ports-reach-instances 1 | - |
| 1 | 8.9 | `sch/KM_BG_REF4_VLG.sch` | cell | ports-reach-instances 1 | - |
| 1 | 8.9 | `sch/KM_CMPL11.sch` | cell | label-width-matches-pin 1 | - |
| 1 | 9.0 | `sch/KM_NAB_C.sch` | cell | no-detached-stubs 1 | - |
| 1 | 9.0 | `sch/KM_DIFF_BFR1.sch` | cell | no-detached-stubs 1 | - |
| 1 | 9.0 | `sch/KM_DIFF_BFR2.sch` | cell | no-detached-stubs 1 | - |
| 1 | 9.0 | `sch/KM_DIFF_BFR2_8.sch` | cell | no-detached-stubs 1 | - |
| 1 | 9.0 | `sch/KM_DIFF_BFR8.sch` | cell | no-detached-stubs 1 | - |
| 1 | 9.0 | `sch/KM_DIFF1.sch` | cell | no-detached-stubs 1 | - |
| 1 | 9.0 | `sch/KM_MULT1.sch` | cell | no-detached-stubs 1 | - |
| 1 | 9.0 | `sch/KM_LTCHC_DIFF.sch` | cell | no-detached-stubs 1 | - |
| 1 | 9.0 | `sch/TST_DIG_FLPS28A.sch` | bench | no-floating-labels 1 | - |

### (b) No fault, to improve: 91 files (cells and benches below 9.0, symbols below 6.0, an automatic change, or the title misplaced)

| Rating | File | Type | Rules below 1 (score) | Automatic |
|---|---|---|---|---|
| 3.9 | `sym/MULT_DIFF2.sym` | sym | pin-pitch 0.33, box-height 0.00, supply-pin-corner 0.00, text-size-hierarchy 0.00 | - |
| 4.4 | `sym/KM_DIFF1.sym` | sym | pin-pitch 0.00, box-height 0.00, supply-pin-corner 0.00, text-size-hierarchy 0.66 | - |
| 4.4 | `sym/KM_OSC_CAP1.sym` | sym | pin-pitch 0.50, pins-off-edges 0.50, box-height 0.00, supply-pin-corner 0.00, text-size-hierarchy 0.66 | - |
| 4.4 | `sym/KM_OSC_CAP2.sym` | sym | pin-pitch 0.50, pins-off-edges 0.50, box-height 0.00, supply-pin-corner 0.00, text-size-hierarchy 0.66 | - |
| 4.4 | `sym/KM_OSC_CAP4.sym` | sym | pin-pitch 0.50, pins-off-edges 0.50, box-height 0.00, supply-pin-corner 0.00, text-size-hierarchy 0.66 | - |
| 4.4 | `sym/KM_OSC_CAP_GF.sym` | sym | pin-pitch 0.50, pins-off-edges 0.50, box-height 0.00, supply-pin-corner 0.00, text-size-hierarchy 0.66 | - |
| 4.6 | `sym/KM_MULT1.sym` | sym | pin-pitch 0.00, box-height 0.00, supply-pin-corner 0.00, text-size-hierarchy 0.75 | - |
| 5.8 | `sym/KM_ROM_MEM.sym` | sym | pin-pitch 0.00, box-height 0.00, text-size-hierarchy 0.50 | - |
| 8.7 | `sch/KM_CNTER8.sch` | cell | title-top-left 0.00, port-column 0.57, aspect-ratio 0.00 | move-title -> 9.2 |
| 8.7 | `sch/KM_CNTR8D.sch` | cell | title-top-left 0.00, port-column 0.57, aspect-ratio 0.00 | move-title -> 9.2 |
| 8.7 | `sch/KM_S2D_1X2.sch` | cell | title-top-left 0.00, port-column 0.50, aspect-ratio 0.21 | move-title -> 9.3 |
| 8.8 | `sch/KM_CNTR8C.sch` | cell | title-top-left 0.00, port-column 0.57, aspect-ratio 0.26 | move-title -> 9.5 |
| 8.8 | `sch/KM_CNTR9C.sch` | cell | title-top-left 0.00, port-column 0.57, aspect-ratio 0.26 | move-title -> 9.5 |
| 8.8 | `sch/KM_SUM.sch` | cell | title-top-left 0.00, port-column 0.75, aspect-ratio 0.16 | move-title -> 9.5 |
| 8.9 | `sch/KM_GM2.sch` | cell | title-top-left 0.00, port-column 0.66, aspect-ratio 0.30 | move-title -> 9.5 |
| 8.9 | `sch/KM_ADDR5B.sch` | cell | title-top-left 0.00, port-column 0.60, aspect-ratio 0.41 | move-title -> 9.5 |
| 8.9 | `sch/KM_N_ARRY4A_12.sch` | cell | title-top-left 0.00, port-column 0.50, aspect-ratio 0.53 | move-title -> 9.7 |
| 8.9 | `sch/KM_DIFF.sch` | cell | title-top-left 0.00, port-column 0.75, aspect-ratio 0.31 | move-title -> 9.5 |
| 8.9 | `sch/KM_I_O_REGS28B.sch` | cell | title-top-left 0.00, port-column 0.50, aspect-ratio 0.59 | move-title -> 9.5 |
| 9.0 | `sch/KM_ADDR18.sch` | cell | title-top-left 0.00, port-column 0.60, aspect-ratio 0.60 | move-title -> 9.6 |
| 9.0 | `sch/KM_CNTR6_A.sch` | cell | title-top-left 0.00, port-column 0.57, aspect-ratio 0.65 | move-title -> 9.6 |
| 9.0 | `sch/KM_I_O_REGS4.sch` | cell | title-top-left 0.00, port-column 0.57, aspect-ratio 0.70 | - |
| 9.1 | `sch/KM_CMPL12.sch` | cell | title-top-left 0.00, port-column 0.75, aspect-ratio 0.56 | move-title -> 9.7 |
| 9.1 | `sch/CNTRE4.sch` | cell | title-top-left 0.00, port-column 0.66, aspect-ratio 0.72 | move-title -> 9.7 |
| 9.1 | `sch/KM_CNTER4.sch` | cell | title-top-left 0.00, port-column 0.66, aspect-ratio 0.72 | move-title -> 9.7 |
| 9.1 | `sch/KM_CNTR4E.sch` | cell | title-top-left 0.00, port-column 0.66, aspect-ratio 0.72 | move-title -> 9.7 |
| 9.1 | `sch/KM_CNTR4G.sch` | cell | title-top-left 0.00, port-column 0.66, aspect-ratio 0.72 | move-title -> 9.7 |
| 9.1 | `sch/KM_CL_I2.sch` | cell | title-top-left 0.00, port-column 0.80, aspect-ratio 0.62 | move-title -> 9.7 |
| 9.1 | `sch/KM_CL_I6.sch` | cell | title-top-left 0.00, port-column 0.80, aspect-ratio 0.62 | move-title -> 9.7 |
| 9.1 | `sch/M4M_SWTCH1_7.sch` | cell | title-top-left 0.00, port-column 0.66, aspect-ratio 0.76 | move-title -> 9.7 |
| 9.1 | `sch/KM_CL_I1.sch` | cell | title-top-left 0.00, port-column 0.80, aspect-ratio 0.63 | move-title -> 9.7 |
| 9.1 | `sch/KM_CL_I4.sch` | cell | title-top-left 0.00, port-column 0.80, aspect-ratio 0.63 | move-title -> 9.8 |
| 9.1 | `sch/DIG_PLL3_BEH.sch` | cell | title-top-left 0.00, port-column 0.55, aspect-ratio 0.89 | - |
| 9.1 | `sch/KM_CL_I3.sch` | cell | title-top-left 0.00, port-column 0.80, aspect-ratio 0.65 | move-title -> 9.8 |
| 9.1 | `sch/KM_FREQ_CMP2.sch` | cell | title-top-left 0.00, port-column 0.66, aspect-ratio 0.78 | move-title -> 9.6 |
| 9.2 | `sch/KM_LVLSHFT_GF.sch` | cell | title-top-left 0.00, port-column 0.50, aspect-ratio 0.98 | move-title -> 9.7 |
| 9.2 | `sch/KM_LVTO1P8.sch` | cell | title-top-left 0.00, port-column 0.50, aspect-ratio 0.98 | move-title -> 9.7 |
| 9.2 | `sch/KM_CL_I5.sch` | cell | title-top-left 0.00, port-column 0.80, aspect-ratio 0.68 | move-title -> 9.8 |
| 9.2 | `sch/KM_LOSC_STGA.sch` | cell | title-top-left 0.00, port-column 0.77, aspect-ratio 0.70 | move-title -> 9.8 |
| 9.2 | `sch/KM_OSC_STG6.sch` | cell | title-top-left 0.00, port-column 0.77, aspect-ratio 0.70 | move-title -> 9.8 |
| 9.2 | `sch/KM_OSC_STG8.sch` | cell | title-top-left 0.00, port-column 0.77, aspect-ratio 0.70 | move-title -> 9.8 |
| 9.2 | `sch/KM_OSC_STG_GF.sch` | cell | title-top-left 0.00, port-column 0.77, aspect-ratio 0.70 | move-title -> 9.8 |
| 9.2 | `sch/KM_OSC_STG_GF1.sch` | cell | title-top-left 0.00, port-column 0.77, aspect-ratio 0.70 | move-title -> 9.8 |
| 9.2 | `sch/CLA18.sch` | cell | title-top-left 0.00, port-column 0.50 | move-title -> 9.7 |
| 9.2 | `sch/KM_CNTR8B.sch` | cell | title-top-left 0.00, port-column 0.50 | move-title -> 9.7 |
| 9.2 | `sch/KM_LOSC_GF1.sch` | cell | title-top-left 0.00, port-column 0.55, aspect-ratio 0.95 | move-title -> 9.7 |
| 9.2 | `sch/KM_DXb_4X2.sch` | cell | title-top-left 0.00, port-column 0.71, aspect-ratio 0.81 | move-title -> 9.6 |
| 9.2 | `sch/KM_4TO1_MX.sch` | cell | title-top-left 0.00, port-column 0.75, aspect-ratio 0.78 | move-title -> 9.8 |
| 9.2 | `sch/KM_CNTR3.sch` | cell | title-top-left 0.00, port-column 0.55 | move-title -> 9.8 |
| 9.2 | `sch/KM_CNTR8A.sch` | cell | title-top-left 0.00, port-column 0.57 | - |
| 9.2 | `sch/KM_PST_DVDR1.sch` | cell | title-top-left 0.00, port-column 0.57 | move-title -> 9.8 |
| 9.2 | `sch/KM_QD_GNRT2.sch` | cell | title-top-left 0.00, port-column 0.80, aspect-ratio 0.77 | move-title -> 9.8 |
| 9.2 | `sch/KM_CNTR4C.sch` | cell | title-top-left 0.00, port-column 0.60 | move-title -> 9.8 |
| 9.2 | `sch/KM_DR_DIFF.sch` | cell | title-top-left 0.00, port-column 0.60 | move-title -> 9.8 |
| 9.2 | `sch/KM_OSC_STG_GF3.sch` | cell | title-top-left 0.00, port-column 0.60 | move-title -> 9.8 |
| 9.2 | `sch/KM_CRYSLCT4.sch` | cell | title-top-left 0.00, port-column 0.66, aspect-ratio 0.95 | move-title -> 9.8 |
| 9.2 | `sch/EXOR_DIFF_GF3.sch` | cell | title-top-left 0.00, port-column 0.75, aspect-ratio 0.87 | move-title -> 9.8 |
| 9.2 | `sch/KM_EXOR_DIFF.sch` | cell | title-top-left 0.00, port-column 0.75, aspect-ratio 0.87 | move-title -> 9.8 |
| 9.2 | `sch/KM_CLK_DVD4.sch` | cell | title-top-left 0.00, port-column 0.71, aspect-ratio 0.91 | move-title -> 9.8 |
| 9.2 | `sch/KM_MUX2_DIFF.sch` | cell | title-top-left 0.00, port-column 0.75, aspect-ratio 0.89 | move-title -> 9.8 |
| 9.2 | `sch/KM_DXc_4X2.sch` | cell | title-top-left 0.00, port-column 0.71, aspect-ratio 0.93 | move-title -> 9.7 |
| 9.3 | `sch/KM_OUTDRVR1.sch` | cell | title-top-left 0.00, port-column 0.75, aspect-ratio 0.90 | move-title -> 9.8 |
| 9.3 | `sch/KM_MUXB2_DIFF.sch` | cell | title-top-left 0.00, port-column 0.75, aspect-ratio 0.91 | move-title -> 9.8 |
| 9.3 | `sch/KM_PH_CMP_.sch` | cell | title-top-left 0.00, port-column 0.66 | move-title -> 9.8 |
| 9.3 | `sch/KM_THRM_3DCDR.sch` | cell | title-top-left 0.00, port-column 0.66 | move-title -> 9.8 |
| 9.3 | `sch/KM_THRM_DCDRA.sch` | cell | title-top-left 0.00, port-column 0.66 | move-title -> 9.8 |
| 9.3 | `sch/KM_CLK_OUTMX.sch` | cell | title-top-left 0.00, port-column 0.87, aspect-ratio 0.82 | move-title -> 9.8 |
| 9.3 | `sch/M1M_QD_GNRT5.sch` | cell | title-top-left 0.00, port-column 0.71 | move-title -> 9.8 |
| 9.3 | `sch/M2M_ROM_8X16.sch` | cell | title-top-left 0.00, port-column 0.71 | move-title -> 9.8 |
| 9.3 | `sch/EXOR_DIFF_GF2.sch` | cell | title-top-left 0.00, port-column 0.75 | move-title -> 9.9 |
| 9.3 | `sch/KM_MTCH_5.sch` | cell | title-top-left 0.00, port-column 0.75 | move-title -> 9.9 |
| 9.3 | `sch/KM_MX_2X1.sch` | cell | title-top-left 0.00, port-column 0.75 | move-title -> 9.5 |
| 9.3 | `sch/KM_MX_4X1.sch` | cell | title-top-left 0.00, port-column 0.75 | move-title -> 9.9 |
| 9.3 | `sch/KM_OSC_STG4B.sch` | cell | title-top-left 0.00, port-column 0.75 | move-title -> 9.9 |
| 9.3 | `sch/KM_OSC_STG4D.sch` | cell | title-top-left 0.00, port-column 0.75 | move-title -> 9.9 |
| 9.3 | `sch/KM_PH_RTR2.sch` | cell | title-top-left 0.00, port-column 0.75 | move-title -> 9.8 |
| 9.3 | `sch/KM_PREDVD2.sch` | cell | title-top-left 0.00, port-column 0.75 | move-title -> 9.9 |
| 9.3 | `sch/KM_UD_CNTR8C.sch` | cell | title-top-left 0.00, port-column 0.75 | move-title -> 9.9 |
| 9.3 | `sch/MULT_DIFF2.sch` | cell | title-top-left 0.00, port-column 0.75 | move-title -> 9.9 |
| 9.3 | `sch/KM_OSC_STG7.sch` | cell | title-top-left 0.00, port-column 0.77 | move-title -> 9.9 |
| 9.3 | `sch/KM_CNTR6A.sch` | cell | title-top-left 0.00, port-column 0.80 | move-title -> 9.9 |
| 9.3 | `sch/KM_NAB_C_DIFF.sch` | cell | title-top-left 0.00, port-column 0.80 | move-title -> 9.9 |
| 9.3 | `sch/KM_QD_GNRT1.sch` | cell | title-top-left 0.00, port-column 0.80 | move-title -> 9.9 |
| 9.3 | `sch/M2M_MULT_RTR.sch` | cell | title-top-left 0.00, port-column 0.80 | - |
| 9.3 | `sch/TST_2CMPL_INVRT.sch` | bench | title-top-left 0.00 | move-title -> 10.0 |
| 9.4 | `sch/KM_MX_16X1PPLN.sch` | cell | title-top-left 0.00, port-column 0.83 | move-title -> 9.9 |
| 9.4 | `sch/MLT4X4PPLN.sch` | cell | title-top-left 0.00, port-column 0.83 | move-title -> 9.9 |
| 9.4 | `sch/KM_LN2SIN2.sch` | cell | title-top-left 0.00, port-column 0.88 | move-title -> 9.9 |
| 9.4 | `sch/KM_OSCD_GF.sch` | cell | title-top-left 0.00, aspect-ratio 0.89 | move-title -> 10.0 |
| 9.4 | `sch/KM_OSC_GF2.sch` | cell | title-top-left 0.00 | move-title -> 10.0 |
| 9.4 | `sym/KM_TRN_ARRY1_12.sch` | cell | title-top-left 0.00 | move-title -> 9.7 |

## km_tb_lib

Not checked: 1 pairs on the do_not_check list (`lib/do_not_check.yaml`; `vy tools/do_not_check_ui.py`): `TST_STR`.

Not listed: 174 lowercase files with an uppercase twin (e.g. `sch/tst_lgc_gts.sch` beside `sch/TST_LGC_GTS.sch`; old copies,
their lowercase symbol names mostly no longer exist).

### (a) Faults: 51 files

| Faults | Rating | File | Type | Fault rules (violations) | Other rules below 1 (score) |
|---|---|---|---|---|---|
| 232 | 0.0 | `sch/TST_TSMC_VRLG_BLCKS3.sch` | bench | subcircuits-exist 10, no-detached-stubs 222 | wire-lab-current 0.99, title-top-left 0.00, aspect-ratio 0.23 |
| 78 | 0.0 | `sch/TST_SER_LD2.sch` | bench | no-detached-stubs 78 | positive-coordinates 0.00, aspect-ratio 0.88 |
| 69 | 0.0 | `sch/TST_DAC_CAL7.sch` | bench | no-detached-stubs 69 | wire-lab-current 0.98, aspect-ratio 0.87 |
| 59 | 0.0 | `sch/TST_CMU_PD11.sch` | bench | no-detached-stubs 59 | wire-lab-current 0.99, positive-coordinates 0.00 |
| 58 | 0.0 | `sch/TST_VRLG_BLCKS2.sch` | bench | subcircuits-exist 1, no-detached-stubs 57 | title-top-left 0.00 |
| 57 | 0.0 | `sch/TST_CAL_LGC_H_BU.sch` | bench | no-detached-stubs 57 | - |
| 57 | 0.0 | `sch/TST_IO_REGS_AFS.sch` | bench | no-detached-stubs 57 | aspect-ratio 0.67 |
| 57 | 0.0 | `sch/TST_I_O_REGS.sch` | bench | no-detached-stubs 57 | positive-coordinates 0.00, aspect-ratio 0.75 |
| 57 | 0.0 | `sch/TST_TM_LS_LGC5.sch` | bench | no-detached-stubs 57 | positive-coordinates 0.00, aspect-ratio 0.97 |
| 55 | 0.0 | `sch/TST_DACS1.sch` | bench | no-detached-stubs 55 | one-name-per-net 0.98, no-zero-wires 0.96, wire-lab-current 0.96, title-top-left 0.00, aspect-ratio 0.86 |
| 53 | 0.0 | `sch/TST_DIG_FLPS2.sch` | bench | no-detached-stubs 53 | positive-coordinates 0.00, aspect-ratio 0.40 |
| 51 | 0.0 | `sch/TST_CMU_PD12.sch` | bench | no-detached-stubs 51 | wire-lab-current 0.99, aspect-ratio 0.69 |
| 41 | 0.0 | `sch/TST_INTGR_LGC5_AFS.sch` | bench | subcircuits-exist 1, no-detached-stubs 40 | title-top-left 0.00, aspect-ratio 0.17 |
| 41 | 0.0 | `sch/TST_LS_LGC5_AFS.sch` | bench | subcircuits-exist 1, no-detached-stubs 40 | title-top-left 0.00, aspect-ratio 0.17 |
| 41 | 0.0 | `sch/TST_VRLG_BLCKS3.sch` | bench | subcircuits-exist 1, no-detached-stubs 40 | title-top-left 0.00 |
| 40 | 0.0 | `sch/TST_CMU_PD13.sch` | bench | no-detached-stubs 40 | aspect-ratio 0.27 |
| 40 | 0.0 | `sch/TST_LS_LGC5.sch` | bench | no-detached-stubs 40 | positive-coordinates 0.00 |
| 28 | 0.0 | `sch/TST4.sch` | cell | no-detached-stubs 28 | - |
| 26 | 0.0 | `sch/TST1.sch` | cell | no-detached-stubs 26 | - |
| 22 | 0.0 | `sch/TST_INTGR_LGC5.sch` | bench | no-detached-stubs 22 | - |
| 22 | 0.0 | `sch/TST_LP_OSC1.sch` | bench | no-detached-stubs 22 | wire-lab-current 0.90 |
| 19 | 0.0 | `sch/KM_ADDR5B.sch` | cell | no-detached-stubs 18, ports-reach-instances 1 | positive-coordinates 0.00, aspect-ratio 0.00 |
| 18 | 0.0 | `sch/TST_CAL_LGC_H2.sch` | bench | subcircuits-exist 1, no-detached-stubs 17 | aspect-ratio 0.20 |
| 17 | 0.0 | `sch/TST_CAL_LGC_H.sch` | bench | no-detached-stubs 17 | - |
| 9 | 0.0 | `sch/tst_invrtr2.sch` | bench | subcircuits-exist 3, no-detached-stubs 4, no-floating-labels 2 | - |
| 9 | 0.6 | `sch/TST_DRFT_ADJ.sch` | bench | no-detached-stubs 9 | - |
| 8 | 1.2 | `sch/TST_CMU_DACS.sch` | bench | label-width-matches-pin 8 | wire-lab-current 0.94, positive-coordinates 0.00 |
| 7 | 0.0 | `sch/TST_CMPL_.sch` | bench | subcircuits-exist 1, no-floating-labels 6 | - |
| 7 | 2.1 | `sch/TST_ROMQD20.sch` | bench | no-detached-stubs 7 | positive-coordinates 0.00, aspect-ratio 0.84 |
| 7 | 2.2 | `sch/TST_RL2.sch` | bench | no-detached-stubs 7 | wire-lab-current 0.83, positive-coordinates 0.00 |
| 5 | 3.7 | `sch/TST_CNTR3.sch` | bench | no-detached-stubs 1, label-width-matches-pin 4 | title-top-left 0.00, aspect-ratio 0.12 |
| 5 | 4.1 | `sch/TST_CAL_DAC1.sch` | bench | no-detached-stubs 5 | wire-lab-current 0.97, title-top-left 0.00, aspect-ratio 0.76 |
| 5 | 4.2 | `sch/TST_COEFF_GEN_bu.sch` | bench | no-detached-stubs 5 | aspect-ratio 0.00 |
| 5 | 4.5 | `sch/TST_DCO_BEH.sch` | bench | no-detached-stubs 3, label-width-matches-pin 2 | one-name-per-net 0.96, wire-lab-current 0.93, aspect-ratio 0.46 |
| 5 | 4.7 | `sch/TST_ROMQD20_BU.sch` | bench | no-detached-stubs 5 | aspect-ratio 0.63 |
| 5 | 4.8 | `sch/TST_ROM0.sch` | bench | no-detached-stubs 5 | - |
| 4 | 5.3 | `sch/TST_FREQ_SYNTHH.sch` | bench | no-detached-stubs 4 | wire-lab-current 0.96, positive-coordinates 0.00 |
| 4 | 5.3 | `sch/TST_ACCUM.sch` | bench | no-detached-stubs 4 | positive-coordinates 0.00 |
| 4 | 5.8 | `sch/TST_DIG_PLL3_BEH.sch` | bench | no-detached-stubs 1, label-width-matches-pin 3 | aspect-ratio 0.76 |
| 3 | 5.7 | `sch/TST_INVRTRS.sch` | bench | label-width-matches-pin 1, unique-names 2 | title-top-left 0.00, aspect-ratio 0.37 |
| 3 | 6.5 | `sch/TST_CMPLX_MLTPLY.sch` | bench | no-detached-stubs 3 | aspect-ratio 0.30 |
| 2 | 7.2 | `sch/TST_INVRTR.sch` | bench | no-detached-stubs 2 | title-top-left 0.00, aspect-ratio 0.86 |
| 2 | 7.3 | `sch/TST_CXFLTR3.sch` | bench | no-detached-stubs 2 | positive-coordinates 0.00 |
| 2 | 7.4 | `sch/TST_CXFLTR_BEH2.sch` | bench | no-detached-stubs 2 | aspect-ratio 0.11 |
| 2 | 7.8 | `sch/TST6.sch` | cell | no-floating-labels 1, ports-reach-instances 1 | aspect-ratio 0.85 |
| 2 | 7.8 | `sch/TST_DIG2.sch` | bench | no-floating-labels 2 | - |
| 2 | 7.9 | `sch/TST_ROTATE1.sch` | bench | label-width-matches-pin 2 | - |
| 2 | 8.0 | `sch/TST_COEFF_MLTPLY.sch` | bench | label-width-matches-pin 2 | - |
| 1 | 8.1 | `sch/TST_CAL_DAC5_GC.sch` | bench | no-detached-stubs 1 | wire-lab-current 0.95, title-top-left 0.00, aspect-ratio 0.64 |
| 1 | 8.1 | `sch/TST_CAL_DAC5.sch` | bench | no-detached-stubs 1 | wire-lab-current 0.97, title-top-left 0.00, aspect-ratio 0.64 |
| 1 | 8.3 | `sch/TST_CXFLTR3_BU2.sch` | bench | no-detached-stubs 1 | positive-coordinates 0.00 |

### (b) No fault, to improve: 59 files (cells and benches below 9.0, symbols below 6.0, an automatic change, or the title misplaced)

| Rating | File | Type | Rules below 1 (score) | Automatic |
|---|---|---|---|---|
| 5.8 | `sym/TST_CAL_LGC_H.sym` | sym | box-height 0.00, supply-pin-corner 0.00, text-size-hierarchy 0.50 | - |
| 5.8 | `sym/TST_CAL_LGC_H_BU.sym` | sym | box-height 0.00, supply-pin-corner 0.00, text-size-hierarchy 0.50 | - |
| 5.8 | `sym/TST_LS_LGC5.sym` | sym | box-height 0.00, supply-pin-corner 0.00, text-size-hierarchy 0.50 | - |
| 5.8 | `sym/TST_TM_LS_LGC5.sym` | sym | box-height 0.00, supply-pin-corner 0.00, text-size-hierarchy 0.50 | - |
| 8.7 | `sch/TST_CLA16.sch` | bench | title-top-left 0.00, aspect-ratio 0.00 | move-title -> 9.3 |
| 8.7 | `sch/TST_CLA8.sch` | bench | title-top-left 0.00, aspect-ratio 0.00 | move-title -> 9.3 |
| 8.8 | `sch/TST_DIG_GTS.sch` | bench | title-top-left 0.00, aspect-ratio 0.14 | - |
| 8.8 | `sch/TST_CSTM_GTS.sch` | bench | title-top-left 0.00, aspect-ratio 0.15 | - |
| 8.8 | `sch/TST_DA1.sch` | bench | title-top-left 0.00, aspect-ratio 0.24 | - |
| 8.9 | `sch/TST_LOSC_GF2.sch` | bench | wire-lab-current 0.92, title-top-left 0.00, aspect-ratio 0.34 | - |
| 8.9 | `sch/TST_ROM0_PPLN.sch` | bench | title-top-left 0.00, aspect-ratio 0.31 | - |
| 8.9 | `sch/TST_DA9.sch` | bench | wire-lab-current 0.97, title-top-left 0.00, aspect-ratio 0.40 | - |
| 8.9 | `sch/TST_LCR_QD.sch` | bench | title-top-left 0.00, aspect-ratio 0.39 | - |
| 9.0 | `sch/TST_DA11_NOSC.sch` | bench | title-top-left 0.00, aspect-ratio 0.43 | - |
| 9.0 | `sch/TST_ROM1_PPLN.sch` | bench | title-top-left 0.00, aspect-ratio 0.44 | - |
| 9.0 | `sch/TST_CXFLTR_BEH.sch` | bench | title-top-left 0.00, aspect-ratio 0.48 | - |
| 9.0 | `sch/TST_BIAS_NS.sch` | bench | wire-lab-current 0.92, title-top-left 0.00, aspect-ratio 0.60 | - |
| 9.1 | `sch/TST_OUT_SLCT.sch` | bench | title-top-left 0.00, aspect-ratio 0.59 | move-title -> 9.3 |
| 9.1 | `sch/TST_DA11_BEH.sch` | bench | wire-lab-current 0.98, title-top-left 0.00, aspect-ratio 0.62 | - |
| 9.1 | `sch/TST_DA11.sch` | bench | wire-lab-current 0.98, title-top-left 0.00, aspect-ratio 0.62 | - |
| 9.1 | `sch/TST_DIG_GTSbu.sch` | bench | title-top-left 0.00, aspect-ratio 0.63 | - |
| 9.1 | `sch/TST_DPLL.sch` | bench | title-top-left 0.00, aspect-ratio 0.69 | - |
| 9.1 | `sch/tst_clk_fltr3.sch` | bench | title-top-left 0.00, aspect-ratio 0.69 | - |
| 9.1 | `sch/DPLL_VLG.sch` | cell | title-top-left 0.00, aspect-ratio 0.45 | move-title -> 9.7 |
| 9.1 | `sch/TST_INJCT_LOCK1.sch` | bench | wire-lab-current 0.95, title-top-left 0.00, aspect-ratio 0.74 | - |
| 9.2 | `sch/TST_OSC2.sch` | bench | title-top-left 0.00, aspect-ratio 0.73 | - |
| 9.2 | `sch/TST_KM_DEGLITCH.sch` | bench | title-top-left 0.00, aspect-ratio 0.74 | move-title -> 9.3 |
| 9.2 | `sch/TST_LGC_GTS.sch` | bench | title-top-left 0.00, aspect-ratio 0.75 | move-title -> 9.8 |
| 9.2 | `sch/TST_DIG_FLPS28C.sch` | bench | title-top-left 0.00, aspect-ratio 0.76 | move-title -> 9.8 |
| 9.2 | `sch/TST_BIAS_NS_BU.sch` | bench | wire-lab-current 0.92, title-top-left 0.00, aspect-ratio 0.82 | - |
| 9.2 | `sch/TST_DIG_FLPS28A.sch` | bench | title-top-left 0.00, aspect-ratio 0.79 | move-title -> 9.8 |
| 9.2 | `sch/TST_CXFLTR3_BU.sch` | bench | title-top-left 0.00, aspect-ratio 0.81 | - |
| 9.3 | `sch/TST_DIG_FLPS28.sch` | bench | title-top-left 0.00, aspect-ratio 0.87 | move-title -> 9.9 |
| 9.3 | `sch/TST_ADDRS.sch` | bench | title-top-left 0.00, aspect-ratio 0.88 | move-title -> 10.0 |
| 9.3 | `sch/TST_CLA4.sch` | bench | title-top-left 0.00, aspect-ratio 0.92 | move-title -> 9.5 |
| 9.3 | `sch/TST_LOSC_GF3.sch` | bench | title-top-left 0.00, aspect-ratio 0.94 | - |
| 9.3 | `sch/TST_MLT16X16PPLN.sch` | bench | title-top-left 0.00, aspect-ratio 0.94 | - |
| 9.3 | `sch/TST_CLA2.sch` | bench | title-top-left 0.00, aspect-ratio 0.95 | move-title -> 10.0 |
| 9.3 | `sch/TST_DIG_PLL3.sch` | bench | wire-lab-current 0.96, title-top-left 0.00 | - |
| 9.3 | `sch/TST_DIG_PLL4.sch` | bench | wire-lab-current 0.96, title-top-left 0.00 | - |
| 9.3 | `sch/TST_VREF.sch` | bench | wire-lab-current 0.98, title-top-left 0.00 | - |
| 9.3 | `sch/TST_2CMPL_INVRT.sch` | bench | wire-lab-current 0.98, title-top-left 0.00 | move-title -> 10.0 |
| 9.3 | `sch/MAKE_SVT_NETLIST.sch` | cell | title-top-left 0.00 | - |
| 9.3 | `sch/TST_CXFLTR2.sch` | bench | title-top-left 0.00 | - |
| 9.3 | `sch/TST_CXFLTR4.sch` | bench | title-top-left 0.00 | - |
| 9.3 | `sch/TST_DIG_FLPS28B.sch` | bench | title-top-left 0.00 | move-title -> 10.0 |
| 9.3 | `sch/TST_DPLL_BEH.sch` | bench | title-top-left 0.00 | - |
| 9.3 | `sch/TST_DPLL_JCLN_BEH.sch` | bench | title-top-left 0.00 | - |
| 9.3 | `sch/TST_GML_OSC.sch` | bench | title-top-left 0.00 | - |
| 9.3 | `sch/TST_KM_ENBL_BFR.sch` | bench | title-top-left 0.00 | move-title -> 9.7 |
| 9.3 | `sch/TST_KM_ENBL_BFR2A.sch` | bench | title-top-left 0.00 | move-title -> 9.7 |
| 9.3 | `sch/TST_LCR_QD_NG.sch` | bench | title-top-left 0.00 | - |
| 9.3 | `sch/TST_LOSC_GF1.sch` | bench | title-top-left 0.00 | - |
| 9.3 | `sch/TST_MLT16X16D.sch` | bench | title-top-left 0.00 | - |
| 9.3 | `sch/TST_MLTPLYR3.sch` | bench | title-top-left 0.00 | - |
| 9.3 | `sch/TST_NOISE_BEH.sch` | bench | title-top-left 0.00 | - |
| 9.3 | `sch/TST_OUT_BLCKS1.sch` | bench | title-top-left 0.00 | - |
| 9.3 | `sch/tst_clk_fltr1.sch` | bench | title-top-left 0.00 | - |
| 9.3 | `sch/tst_clk_fltr2.sch` | bench | title-top-left 0.00 | - |
