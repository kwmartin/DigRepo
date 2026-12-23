`ifndef _INC_TECH_PARAMS_
`define _INC_TECH_PARAMS_

// Traditional Gates values are aproximately for a 22nm process
`define DLY_MLTPLY 1.0 // Change for different technologies
`define INIT_TIME 100.0

`define INV1 13.4
`define INV2_R 4.13  // 1.25 x SPICE (flip-flop internal load), output rise; 2026-10-21
`define INV2_F 5.05  // output fall
`define INV2 5.05  // single value for older copies of the library (was 12.3)
`define INV4 11.8
`define INV6 10.0
`define INV8 8.0
`define INV16 11.8
`define INV20 11.2
`define NAND1_2 13.6
`define NAND2_2 9.6
`define NAND1_3 14.6
`define NAND2_3 10.7
`define NAND1_4 17.5
`define AND2_2 11.5
`define AND4_2 12.1
`define AND2_3 16.0
`define AND4_3 19.6
`define AND2_4 12.5
`define AND4_4 14.1

`define NOR1_2 15.0
`define NOR2_2 14.0
`define NOR1_3 20.0
`define NOR2_3 16.0
`define NOR1_4 25.0
`define NOR4_4 32.0
`define OR2_2 11.8
`define OR4_2 13.4
`define OR2_3 15.7
`define OR4_3 30.0
`define OR2_4 36.0
`define OR4_4 38.0
`define EXOR1_R 12.19  // 1.25 x SPICE (flip-flop internal load), output rise; 2026-10-21
`define EXOR1_F 14.15  // output fall
`define EXOR1 14.15  // single value for older copies of the library (was 23.0)
`define EXOR3 24.0 // not based on simulation
`define EXNOR1 23.3
`define EXNOR3 28.0 // not based on simulation

`define NAB_C2 18.7
`define NA_BC_BD 17.0
`define NAB_AC 12.1
`define NABC_ABD 8.8
`define NAC_AD_BC_BD 14.4
`define NA_BCD 13.4
`define NAB_CDA_CDB 12.6
`define NAB_AC_BC 20.2
`define AB_AC_BC 26.0 // not based on simulation
`define AB_ANC_BNC 26.0 // not based on simulation

`define NA_BC 13.5
`define PRGT4 13.0
`define PRPA 12.3
`define PRPB 9.0

// Mux with different output buffers, muxes themselves are the same

`define MX1 18.3
`define MX2_R 11.68  // 1.25 x SPICE (flip-flop internal load), output rise; 2026-10-21
`define MX2_F 11.61  // output fall
`define MX2 11.68  // single value for older copies of the library (was 15.9)
`define MX4 19.0
`define MXN1 21.7
`define MXN2_R 5.98  // 1.25 x SPICE (flip-flop internal load), output rise; 2026-10-21
`define MXN2_F 7.18  // output fall
`define MXN2 7.18  // single value for older copies of the library (was 15.4)
`define MXB4 18.2
`define MX_2X1 14.5  // not based on simulation
`define MX_4X1 18.5
`define MX_8X1 24.0 // checked 2026-11-18: D->OUT 1.25 x SPICE at 4 x INV2_1X1 load = 22.5 rise / 23.7 fall (select->OUT not measured)
`define EMX_4X1 20.0

// Special Gates

`define MX_DIFF 11.6
`define MX_1_8X1 20.2
`define MXDIFF_20.5
`define ENBL_BFR 5.8
`define DEGLITCH_BFR 7.8
`define SW_INV 20.8
`define AND2_DIFF 10.3
`define NAND2_DIFF 10.3
`define OR2_DIFF 10.7
`define NOR2_DIFF 10.7
`define NAB_C_DIFF 11.7
`define BFR_ENBL 5.8
`define DLY_CLK_SLCT 30 // Not checked by sim
`define MXDIFF_5X1 30 // Not by sim, made larger
`define MX3X1 12.8
`define NAB_C4 11.8

// Buffers

`define BUF1 11.8
`define BUF2 13.5
`define BUF4 11.4
`define BUF6 15.0
`define BUF8 17.3
`define BUF16 18.7
`define BUF20 18.2

// Full Adder, inputs: cin,a,b and outputs sum,cout in order

`define FA11R 26.5
`define FA11F 19.5
`define FA12R 14.0
`define FA12F 12.9
`define FA21R 36.1
`define FA21F 20.7
`define FA22R 14.0
`define FA22F 21.0
`define FA31R 36.6
`define FA31F 20.9
`define FA32R 14.3
`define FA32F 21.3

// Half Adder, inputs: cin,a and outputs sum,cout in order

`define HA11R 25.9
`define HA11F 21.8
`define HA12R 17.7
`define HA12F 12.6
`define HA21R 25.6
`define HA21F 22.3
`define HA22R 18.1
`define HA22F 13.1

// Half Adder plus 1, inputs: cin,a and outputs sum,cout in order

`define HB11R 22.6
`define HB11F 20.1
`define HB12R 12.5
`define HB12F 14.5
`define HB21R 23.7
`define HB21F 20.5
`define HB22R 13.4
`define HB22F 15.6

// Half Adder plus 1 with a zero sum input, inputs: cin,a,zero and outputs sum,cout in order

`define HC11R 24.4
`define HC11F 17.7
`define HC12R 15.3
`define HC12F 12.5
`define HC21R 25.6
`define HC21F 19.4
`define HC22R 17.5
`define HC22F 13.5
`define HC31R 12.8
`define HC31F 3.9


// S2DIFF_1X2 (DG_SNGL2DIFF_1X2, DG_S2DIFF_1X2) as the clock splitter S1
// (flip-flop CLK pin in, master and slave latch clock pins as load);
// (rise, fall) of each output. block_timing.yml, 2026-10-21.
`define S2DIFF_P_R 5.55  // IN rise -> OUTP rise
`define S2DIFF_P_F 5.72  // IN fall -> OUTP fall
`define S2DIFF_N_R 4.85  // IN fall -> OUTN rise
`define S2DIFF_N_F 5.42  // IN rise -> OUTN fall

// Latch clock to qp times

`define L1_C2Q 16.9
`define L2_C2Q 21.1  // DG_LTCHR_3X1, DG_LTCHS_3X1, DG_LTCHS_4X1 (not characterized)
// LTCHR_4X1 (DG_LTCHR_4X1), from its own CP pin, in RG_3X1; (rise, fall) of QP. 2026-10-21.
`define LR4_D2Q_R 14.5  // D -> QP while transparent
`define LR4_D2Q_F 11.0
`define LR4_C2Q_R 13.2  // CP opens -> QP (also R -> QP, not yet characterized)
`define LR4_C2Q_F 8.1
`define L3_C2Q 17.9
// LTCHSN_4X1 (DG_LTCHSN_4X1), from its own CP pin; (rise, fall) of QP.
// characterize_timing.py, SimLib PowerConfig/block_timing.yml, 2026-10-21.
`define L4_D2Q_R 16.1  // D -> QP while transparent
`define L4_D2Q_F 19.0
`define L4_C2Q_R 13.3  // CP opens -> QP
`define L4_C2Q_F 16.5
// LTCHSN_6X1 (DG_LTCHSN_6X1), from its own CP pin, in DUX_5X2; (rise, fall) of QP. 2026-10-21.
`define L5_D2Q_R 16.1  // D -> QP while transparent
`define L5_D2Q_F 15.8
`define L5_C2Q_R 13.3  // CP opens -> QP (also INIT -> QP, not yet characterized)
`define L5_C2Q_F 13.3
`define L6_C2Q 18.6
`define L7_C2Q 34.8

// Divide by 2 clock to q time for dvd2_2x1

`define DVD2_C2Q 22.0

// Clock to q time for dffr_4x2 which is a little faster and gives matched outputs
// than dr_4x2

`define DFFR_C2Q 32.1

`define RG_C2Q 28.3
`define DR1_C2Q 44.1
`define DS2_C2Q 45.0
`define JKR3_C2Q 45.6
`define JKS4_C2Q 46.2
`define DR_DIFF5_C2Q 18.9
`define D_DIFF6_C2Q 20.9

// The other flip flops

`define DJKDRR_C2Q 20.6
`define DR_C2Q 31.5
`define DS_C2Q 32.6
`define JKR_C2Q 32.7

`define JKS_C2Q 32.7
`define TD_C2Q 32.7
`define JKDR_C2Q 46.3
`define JKDS_C2Q 46.2
`define TLDR_C2Q 46.0
`define JKDUR_C2Q 46.4
`define JKDUS_C2Q 46.2
`define TDB_C2Q 46.3
`define DLUR_C2Q 46.6
`define DLUS_C2Q 45.2
`define DLUSR_C2Q 48.0 // not yet really based on simulation
`define DLUX_C2Q 44.4
`define DRDIFF_C2Q 19.3
`define TLUR_C2Q 47.5
`define DUR_C2Q 45.5
`define TR_C2Q 46.4
`define TS_C2Q 46.4
`define DLR_C2Q 45.5
`define TDR_C2Q 46.3
`define TDUX_C2Q 43.0
`define JKDUX_C2Q 43.1

`define DDIFF_C2Q 21
`define D_C2Q 31.5
`define DX_C2Q 28.1

`define DIFF2SNGL 120 // not yet really based on simulation
`define BUF_HYST 19.1
`define HV2LV 350
`define LV2HV 1700
`define BF_DLY_UP 744
`define BF_DLY_DN 17.5
`define PRPLGC 13.0
`define VOTER 40 // not based on simulation
`define EXOR_DIFF 7.3

`endif
