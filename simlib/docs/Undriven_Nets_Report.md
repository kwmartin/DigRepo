# Undriven nets found in the 260 digital km_tb_lib test benches (2026-11-19)

Each net below is connected only to instance input pins inside the cell: in a digital simulation
it floats (z) and what it feeds is unknown (x). Found by SimLib/lib/undriven_nets.py on netlists
written by xschem the way Run Simulation writes them. Not yet checked one by one: a flag can be a
schematic error (e.g. label SIG19 for SIG[19]), a model whose port order differs from its symbol
(DG_DLUSR_7X2), a deliberately unfinished cell, or a mistake of the check.

88 cells, 509 nets.

## KM_OSC_DVDR4

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_OSC_DVDR4.sch
- Used in 9 bench(es): MAKE_SVT_NETLIST, TST_FREQ_SYNTHG, TST_FREQ_SYNTHH, TST_FREQ_SYNTHI, TST_FREQ_SYNTHI_AFS, TST_OUTPUT_DIG, TST_OUTPUT_DIG2, TST_VRLG_BLCKS2 ...

  - `LD` -- pins: S2D_9.IN
  - `OSC0` -- pins: DFF1.CN; this cell has bus OSC[0:3]: did you mean OSC[0]?
  - `OSC2` -- pins: DFF1.CP; this cell has bus OSC[0:3]: did you mean OSC[2]?
  - `PH_` -- pins: PH_DVDR.PH

## KM_MPH_OUT

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_MPH_OUT.sch
- Used in 9 bench(es): MAKE_SVT_NETLIST, TST_FREQ_SYNTHG, TST_FREQ_SYNTHH, TST_FREQ_SYNTHI, TST_FREQ_SYNTHI_AFS, TST_OUTPUT_DIG, TST_OUTPUT_DIG2, TST_VRLG_BLCKS2 ...

  - `N` -- pins: BFR_4.DP, BFR_4.DN, BFR_5.DP, BFR_5.DN, BFR_6.DP, BFR_6.DN, BFR_7.DP, BFR_7.DN
  - `PH0` -- pins: L2.CN, L0.CP; this cell has bus PH[0:3]: did you mean PH[0]?
  - `PH1` -- pins: L1.CP, L3.CN; this cell has bus PH[0:3]: did you mean PH[1]?
  - `PH2` -- pins: L2.CP, L0.CN; this cell has bus PH[0:3]: did you mean PH[2]?
  - `PH3` -- pins: L1.CN, L3.CP; this cell has bus PH[0:3]: did you mean PH[3]?

## KM_CLK_DVDR1

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_CLK_DVDR1.sch
- Used in 9 bench(es): MAKE_SVT_NETLIST, TST_FREQ_SYNTHG, TST_FREQ_SYNTHH, TST_FREQ_SYNTHI, TST_FREQ_SYNTHI_AFS, TST_OUTPUT_DIG, TST_OUTPUT_DIG2, TST_VRLG_BLCKS2 ...

  - `DV0` -- pins: AND0.BP, AND1.BP; this cell has bus DV[1:0]: did you mean DV[0]?
  - `DV1` -- pins: MX1.SN, MX4.SP; this cell has bus DV[1:0]: did you mean DV[1]?
  - `PH0` -- pins: BFR0.DP, MX2.SP, MX3.SP; this cell has bus PH[0:3]: did you mean PH[0]?
  - `PH1` -- pins: BFR1.DP; this cell has bus PH[0:3]: did you mean PH[1]?
  - `PH2` -- pins: BFR0.DN, MX2.SN, MX3.SN; this cell has bus PH[0:3]: did you mean PH[2]?
  - `PH3` -- pins: BFR1.DN; this cell has bus PH[0:3]: did you mean PH[3]?

## KM_OUT_MXDVDR2

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_OUT_MXDVDR2.sch
- Used in 4 bench(es): MAKE_SVT_NETLIST, TST_OUTPUT_DIG, TST_OUTPUT_DIG2, TST_VRLG_BLCKS3

  - `O__N` -- pins: MX1.AN, L1.DN
  - `O__P` -- pins: MX1.AP, L1.DP

## KM_FREQ_SYNTHI

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_FREQ_SYNTHI.sch
- Used in 4 bench(es): TST_FREQ_SYNTHI, TST_FREQ_SYNTHI_AFS, TST_VRLG_BLCKS2, TST_VRLG_BLCKS3

  - `PH_SL` -- pins: PH_SLCT.PH_SL

## KM_NOISE_BLK1

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_NOISE_BLK1.sch
- Used in 3 bench(es): TST_FREQ_SYNTHG, TST_FREQ_SYNTHH, TST_OVR_SMPL1

  - `A16` -- pins: KM_SATADDR18S_1.A; this cell has bus A[19:16]: did you mean A[16]?
  - `A17` -- pins: KM_SATADDR18S_1.A; this cell has bus A[19:16]: did you mean A[17]?
  - `A18` -- pins: KM_SATADDR18S_1.A; this cell has bus A[19:16]: did you mean A[18]?
  - `FB0` -- pins: ADD3BT.A; this cell has bus FB[1:0]: did you mean FB[0]?
  - `FB1` -- pins: ADD3BT.A; this cell has bus FB[1:0]: did you mean FB[1]?
  - `IN16` -- pins: ADD3BT.B; this cell has bus IN[17:0]: did you mean IN[16]?
  - `IN17` -- pins: ADD3BT.B; this cell has bus IN[17:0]: did you mean IN[17]?

## KM_SATADDR18S

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_SATADDR18S.sch
- Used in 3 bench(es): TST_FREQ_SYNTHG, TST_FREQ_SYNTHH, TST_OVR_SMPL1

  - `A17` -- pins: SATDTCT.MSBA; this cell has bus A[17:0]: did you mean A[17]?
  - `B17` -- pins: SATDTCT.MSBB; this cell has bus B[17:0]: did you mean B[17]?
  - `S17` -- pins: SATDTCT.MSBS; this cell has bus S[17:0]: did you mean S[17]?

## KM_CLK_CHPPR_CVR

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_CLK_CHPPR_CVR.sch
- Used in 2 bench(es): TST_CLK_CHOPPER, TST_VRLG_BLCKS3

  - `BP_ENABN` -- pins: KM_CLK_CHPPR1_1.BP_ENABN
  - `FSTN` -- pins: KM_CLK_CHPPR1_1.FSTN
  - `FSTP` -- pins: KM_CLK_CHPPR1_1.FSTP
  - `MN` -- pins: KM_CLK_CHPPR1_1.MN
  - `MP` -- pins: KM_CLK_CHPPR1_1.MP
  - `SBN` -- pins: KM_CLK_CHPPR1_1.SBN
  - `SBP` -- pins: KM_CLK_CHPPR1_1.SBP
  - `SCLKN` -- pins: KM_CLK_CHPPR1_1.SCLKN
  - `SCLKP` -- pins: KM_CLK_CHPPR1_1.SCLKP
  - `SLWN` -- pins: KM_CLK_CHPPR1_1.SLWN
  - `SLWP` -- pins: KM_CLK_CHPPR1_1.SLWP
  - `TST_ENABN` -- pins: KM_CLK_CHPPR1_1.TST_ENABN

## KM_OUT_MX_DVDR

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_OUT_MX_DVDR.sch
- Used in 2 bench(es): TST_CNTR3, TST_VRLG_BLCKS2

  - `O__N` -- pins: OUT_SLCT.BN
  - `O__P` -- pins: OUT_SLCT.BP

## KM_NOISE_SHP1

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_NOISE_SHP1.sch
- Used in 2 bench(es): TST_FREQ_SYNTHG, TST_FREQ_SYNTHH

  - `B16` -- pins: EX_NOR_2.B, NAND_3.B; this cell has bus B[17:0]: did you mean B[16]?
  - `B17` -- pins: NAND_1.A, EX_NOR_2.A; this cell has bus B[17:0]: did you mean B[17]?
  - `BN16` -- pins: NAND_1.B; this cell has bus BN[17:0]: did you mean BN[16]?
  - `BN17` -- pins: NAND_3.A; this cell has bus BN[17:0]: did you mean BN[17]?

## KM_INTGR_LGC2

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_INTGR_LGC2.sch
- Used in 2 bench(es): TST_INTGR_LGC2, TST_VRLG_BLCKS2

  - `ACCELN` -- pins: NAND_21.B, NAND_24.B
  - `B17` -- pins: INV_34.IN; this cell has bus B[17:0]: did you mean B[17]?
  - `O10` -- pins: EXOR_32.A; this cell has bus O[17:0]: did you mean O[10]?
  - `OP10` -- pins: EXOR_32.B; this cell has bus OP[17:0]: did you mean OP[10]?

## KM_GAIN_BLK

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_GAIN_BLK.sch
- Used in 2 bench(es): TST_INTGR_LGC2, TST_VRLG_BLCKS2

  - `IN0` -- pins: MUX0.D, MUX1.D, MUX2.D, MUX5.D; this cell has bus IN[5:0]: did you mean IN[0]?
  - `IN1` -- pins: MUX1.D, MUX2.D, MUX3.D, MUX6.D; this cell has bus IN[5:0]: did you mean IN[1]?
  - `IN2` -- pins: MUX2.D, MUX3.D, MUX4.D, MUX7.D; this cell has bus IN[5:0]: did you mean IN[2]?
  - `IN3` -- pins: MUX3.D, MUX4.D, MUX5.D, MUX8.D; this cell has bus IN[5:0]: did you mean IN[3]?
  - `IN4` -- pins: MUX4.D, MUX5.D, MUX6.D, MUX9.D; this cell has bus IN[5:0]: did you mean IN[4]?
  - `IN5` -- pins: MUX5.D, MUX6.D, MUX7.D, MUX8.D, MUX9.D, MUX10.D, MUX11.D, MUX12.D; this cell has bus IN[5:0]: did you mean IN[5]?

## KM_UD_CNTR6A

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_UD_CNTR6A.sch
- Used in 2 bench(es): TST_INTGR_LGC2, TST_VRLG_BLCKS2

  - `QN` -- pins: DLU_5.LI, DLU_4.LI, DLU_3.LI, DLU_2.LI, DLU_1.LI, DLU_0.LI
  - `QP` -- pins: ADD_SBT.A, DLU_5.L, DLU_4.L, DLU_3.L, DLU_2.L, DLU_1.L, DLU_0.L

## KM_OUTDVDR1

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_OUTDVDR1.sch
- Used in 2 bench(es): TST_OUT_DVDRS, TST_VRLG_BLCKS2

  - `P` -- pins: INV_0.IN, INV_1.IN, INV_2.IN, INV_3.IN, INV_4.IN, INV_5.IN, INV_6.IN, INV_7.IN, INV_8.IN, INV_9.IN, INV_10.IN, INV_11.IN
  - `SA0N` -- pins: OUT_SLCTA.SN, SLCTA.S0N
  - `SA0P` -- pins: OUT_SLCTA.SP, SLCTA.S0P
  - `SA1N` -- pins: SLCTA.S1N
  - `SA1P` -- pins: SLCTA.S1P
  - `SA2N` -- pins: SLCTA.S2N
  - `SA2P` -- pins: SLCTA.S2P
  - `SB0N` -- pins: SLCTB.S0N, OUT_SLCTB.SN
  - `SB0P` -- pins: SLCTB.S0P, OUT_SLCTB.SP
  - `SB1N` -- pins: SLCTB.S1N
  - `SB1P` -- pins: SLCTB.S1P
  - `SB2N` -- pins: SLCTB.S2N
  - `SB2P` -- pins: SLCTB.S2P
  - `SC0N` -- pins: SLCTC.S0N, OUT_SLCTC.SN
  - `SC0P` -- pins: SLCTC.S0P, OUT_SLCTC.SP
  - `SC1N` -- pins: SLCTC.S1N
  - `SC1P` -- pins: SLCTC.S1P
  - `SC2N` -- pins: SLCTC.S2N
  - `SC2P` -- pins: SLCTC.S2P

## KM_SATADDR16U

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_SATADDR16U.sch
- Used in 2 bench(es): TST_OVR_SMPL1, TST_VRLG_BLCKS2

  - `A15` -- pins: SATDTCT.MSBA; this cell has bus A[15:0]: did you mean A[15]?
  - `B15` -- pins: SATDTCT.MSBB; this cell has bus B[15:0]: did you mean B[15]?
  - `S15` -- pins: SATDTCT.MSBS; this cell has bus S[15:0]: did you mean S[15]?

## KM_REF_SMPL

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_REF_SMPL.sch
- Used in 2 bench(es): TST_VRLG_BLCKS2, TST_VRLG_BLCKS3

  - `PH0` -- pins: L1.CP, L2.CN; this cell has bus PH[0:7]: did you mean PH[0]?
  - `PH4` -- pins: L1.CN, L2.CP; this cell has bus PH[0:7]: did you mean PH[4]?

## KM_HS_LGC5

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_HS_LGC5.sch
- Used in 2 bench(es): TST_VRLG_BLCKS2, TST_VRLG_BLCKS3

  - `PH_0` -- pins: BFR_0.DP; this cell has bus PH_[7:0]: did you mean PH_[0]?
  - `PH_1` -- pins: BFR_1.DP; this cell has bus PH_[7:0]: did you mean PH_[1]?
  - `PH_2` -- pins: BFR_2.DP; this cell has bus PH_[7:0]: did you mean PH_[2]?
  - `PH_3` -- pins: BFR_3.DP; this cell has bus PH_[7:0]: did you mean PH_[3]?
  - `PH_4` -- pins: BFR_0.DN; this cell has bus PH_[7:0]: did you mean PH_[4]?
  - `PH_5` -- pins: BFR_1.DN; this cell has bus PH_[7:0]: did you mean PH_[5]?
  - `PH_6` -- pins: BFR_2.DN; this cell has bus PH_[7:0]: did you mean PH_[6]?
  - `PH_7` -- pins: BFR_3.DN; this cell has bus PH_[7:0]: did you mean PH_[7]?
  - `PH__0` -- pins: DVD2.CP; this cell has bus PH__[6:0]: did you mean PH__[0]?
  - `PH__4` -- pins: DVD2.CN; this cell has bus PH__[6:0]: did you mean PH__[4]?
  - `SYNC_INIT` -- pins: KM_DVDR_LGC4_3.INIT

## MAKE_SVT_NETLIST

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/MAKE_SVT_NETLIST.sch
- Used in 1 bench(es): MAKE_SVT_NETLIST

  - `BY1N` -- pins: OUT_BLK.BY1N
  - `BY1P` -- pins: OUT_BLK.BY1P
  - `BY1_ENN` -- pins: OUT_BLK.BY1_ENN
  - `BY1_ENP` -- pins: OUT_BLK.BY1_ENP
  - `BY2N` -- pins: OUT_BLK.BY2N
  - `BY2P` -- pins: OUT_BLK.BY2P
  - `BY2_ENN` -- pins: OUT_BLK.BY2_ENN
  - `BY2_ENP` -- pins: OUT_BLK.BY2_ENP
  - `CN` -- pins: OUT_BLK.CN, MX_DVDR.CN
  - `CP` -- pins: OUT_BLK.CP, MX_DVDR.CP
  - `D` -- pins: MX_DVDR.D
  - `DV` -- pins: OSC_DVDR.DV
  - `EMLTPH` -- pins: OSC_DVDR.EMLTPH
  - `EN_DVDR` -- pins: MX_DVDR.EN_DVDR
  - `ESYNTH` -- pins: OSC_DVDR.ESYNTH
  - `FBB` -- pins: OSC_DVDR.FBB
  - `FB_DVD` -- pins: OSC_DVDR.FB_DVD
  - `FB_SLCT` -- pins: OSC_DVDR.FB_SLCT
  - `INIT` -- pins: OUT_BLK.INIT, OSC_DVDR.INIT, MX_DVDR.INIT
  - `INN` -- pins: OUT_BLK.INN, MX_DVDR.INN
  - `INP` -- pins: OUT_BLK.INP, MX_DVDR.INP
  - `ODIV2_ENB` -- pins: OUT_BLK.ODIV2_ENAB
  - `ODSBL` -- pins: OUT_BLK.ODSBL
  - `OSC` -- pins: OSC_DVDR.OSC
  - `OUT_SLCT` -- pins: OUT_BLK.OUT_SLCT
  - `PST_DIV2_RG` -- pins: OUT_BLK.PST_DIV2_RG
  - `PST_DIV2_SL` -- pins: OUT_BLK.PST_DIV2_SL
  - `RIN` -- pins: OSC_DVDR.RIN
  - `RIP` -- pins: OSC_DVDR.RIP
  - `VDD` -- pins: OSC_DVDR.VDD
  - `VDDA` -- pins: OUT_BLK.VDD, MX_DVDR.VDD
  - `VSS` -- pins: OSC_DVDR.VSS
  - `VSSA` -- pins: OUT_BLK.VSS, MX_DVDR.VSS

## KM_INC16

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_INC16.sch
- Used in 1 bench(es): TST_2CMPL_INVRT

  - `net1_0` -- pins: INC_3.VSS
  - `net1_1` -- pins: INC_3.VDD

## KM_COEFMLT_4X4

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_COEFMLT_4X4.sch
- Used in 1 bench(es): TST_4X4_MLTPLYR

  - `P` -- pins: MX_O_5.D, MX_O_4.D, MX_O_6.D, MX_O_7.D, MX_O_3.D, MX_O_0.D, MX_O_1.D, MX_O_2.D

## TST_ACCUM2

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_ACCUM2.sch
- Used in 1 bench(es): TST_ACCUM2

  - `ADDR3B_` -- pins: LIN2SIN.ADDR3B_
  - `FRQ` -- pins: ACCM.FRQ
  - `INIT` -- pins: ACCM.INIT, LIN2SIN.INIT
  - `REG0_SET` -- pins: ACCM.R0_SET
  - `REG1_SET` -- pins: ACCM.R1_SET
  - `REG2_SET0` -- pins: LIN2SIN.R2_SET0
  - `REG5_SET` -- pins: LIN2SIN.R5_SET
  - `REG6_SET` -- pins: LIN2SIN.R6_SET

## KM_LN2SIN

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_LN2SIN.sch
- Used in 1 bench(es): TST_ACCUM2

  - `REG3_` -- pins: ADDR2.A
  - `REG4_` -- pins: ADDR2.B

## TST_CAL_LGC_H

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_CAL_LGC_H.sch
- Used in 1 bench(es): TST_CAL_LGC_H

  - `INIT` -- pins: DVD2.R
  - `PH0` -- pins: DVD2.CP; this cell has bus PH[7:0]: did you mean PH[0]?
  - `PH4` -- pins: DVD2.CN; this cell has bus PH[7:0]: did you mean PH[4]?

## TST_CAL_LGC_H_BU

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_CAL_LGC_H_BU.sch
- Used in 1 bench(es): TST_CAL_LGC_H_BU

  - `INIT` -- pins: DVD2.R
  - `PH0` -- pins: DVD2.CP; this cell has bus PH[7:0]: did you mean PH[0]?
  - `PH4` -- pins: DVD2.CN; this cell has bus PH[7:0]: did you mean PH[4]?

## CMPLX_FLTR3B

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CMPLX_FLTR3B.sch
- Used in 1 bench(es): TST_CMPLX_FLTR3B

  - `X0Q19` -- pins: BUF_12.IN; this cell has bus X0Q[19:0]: did you mean X0Q[19]?
  - `X0R19` -- pins: BUF_13.IN; this cell has bus X0R[19:0]: did you mean X0R[19]?
  - `X2Q19` -- pins: BUF_11.IN; this cell has bus X2Q[19:0]: did you mean X2Q[19]?
  - `X3Q19` -- pins: BUF_9.IN; this cell has bus X3Q[19:0]: did you mean X3Q[19]?
  - `X3R19` -- pins: BUF_8.IN; this cell has bus X3R[19:0]: did you mean X3R[19]?

## CX_CSA2MC

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CX_CSA2MC.sch
- Used in 1 bench(es): TST_CMPLX_FLTR3B

  - `S0Q19` -- pins: CSQ.A; this cell has bus S0Q[19:0]: did you mean S0Q[19]?
  - `S0R19` -- pins: CSR.A; this cell has bus S0R[19:0]: did you mean S0R[19]?
  - `S2Q19` -- pins: CSQ.C; this cell has bus S2Q[19:0]: did you mean S2Q[19]?
  - `S2R19` -- pins: CSR.C; this cell has bus S2R[19:0]: did you mean S2R[19]?

## TST_CMPL_

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_CMPL_.sch
- Used in 1 bench(es): TST_CMPL_

  - `net1_0` -- pins: CMPL0.VSS
  - `net1_1` -- pins: CMPL0.VDD

## KM_CLK_GEN

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_CLK_GEN.sch
- Used in 1 bench(es): TST_CNTR

  - `P1P` -- pins: NOR_2.B, NOR_4.B

## TST_CNTR3

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_CNTR3.sch
- Used in 1 bench(es): TST_CNTR3

  - `BY1N` -- pins: OUT_BLK.BY1N
  - `BY1P` -- pins: OUT_BLK.BY1P
  - `BY1_EN` -- pins: OUT_BLK.OMXSL
  - `BY2N` -- pins: OUT_BLK.BY2N
  - `BY2P` -- pins: OUT_BLK.BY2P
  - `BY2_EN` -- pins: OUT_BLK.OMXSL
  - `DIV2_ENB` -- pins: OUT_BLK.ODIV2_ENAB
  - `D_` -- pins: CNTRF.LD_
  - `EN_DVDR` -- pins: MXD_DVDR.EN_DVDR
  - `MXSL0` -- pins: OUT_BLK.OMXSL
  - `MXSL1` -- pins: OUT_BLK.OMXSL
  - `ODSBL` -- pins: OUT_BLK.ODSBL
  - `OUT_SLCT` -- pins: OMXD_DVDR.EN_DVDR
  - `REFN` -- pins: OUT_BLK.RFN
  - `REFP` -- pins: OUT_BLK.RFP
  - `SCANB` -- pins: OUT_BLK.OSCAN

## KM_CNTR9

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_CNTR9.sch
- Used in 1 bench(es): TST_CNTR3

  - `D0` -- pins: AND.BP; this cell has bus D[8:0]: did you mean D[0]?

## KM_OUTDVDR2

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_OUTDVDR2.sch
- Used in 1 bench(es): TST_CNTR3

  - `P` -- pins: INV_00.IN, INV_10.IN, INV_20.IN, INV_30.IN, INV_44.IN, INV_54.IN, INV_64.IN, INV_74.IN
  - `SA0N` -- pins: OUT_SLCTA.SN, SLCTA.S0N
  - `SA0P` -- pins: OUT_SLCTA.SP, SLCTA.S0P
  - `SA1N` -- pins: SLCTA.S1N
  - `SA1P` -- pins: SLCTA.S1P
  - `SA2N` -- pins: SLCTA.S2N
  - `SA2P` -- pins: SLCTA.S2P
  - `SB0N` -- pins: SLCTB.S0N, OUT_SLCTB.SN
  - `SB0P` -- pins: SLCTB.S0P, OUT_SLCTB.SP
  - `SB1N` -- pins: SLCTB.S1N
  - `SB1P` -- pins: SLCTB.S1P
  - `SB2N` -- pins: SLCTB.S2N
  - `SB2P` -- pins: SLCTB.S2P
  - `net1_0` -- pins: CLK_DVDR.CN
  - `net1_1` -- pins: CLK_DVDR.CP

## TST_CSTM_GTS

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_CSTM_GTS.sch
- Used in 1 bench(es): TST_CSTM_GTS

  - `CLK` -- pins: INV_2.IN, INV_4.IN, INV_6.IN, S2D__8.IN, S2D__10.IN, S2D__14.IN, S2D__16.IN, INV_19.IN, S2D__22.IN, INV_30.IN, INV_33.IN, INV_35.IN, INV_37.IN, INV_40.IN, INV_41.IN, INV_44.IN, BUF__47.IN, DX7.CLK, DLY_50.IN, DLY_51.IN, INV_52.IN
  - `CLKQ` -- pins: S2D__11.IN
  - `RST` -- pins: DX7.INIT

## TST_DDFS1

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_DDFS1.sch
- Used in 1 bench(es): TST_DDFS1

  - `FRQ` -- pins: ACCM.FRQ
  - `INIT` -- pins: ACCM.INIT, LIN2SIN.INIT
  - `REG0_SET` -- pins: ACCM.R0_SET
  - `REG1_SET` -- pins: ACCM.R1_SET
  - `REG2_SET0` -- pins: LIN2SIN.R2_SET0
  - `REG5_SET` -- pins: LIN2SIN.R5_SET
  - `REG6_SET` -- pins: LIN2SIN.R6_SET

## TST_DIG2

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_DIG2.sch
- Used in 1 bench(es): TST_DIG2

  - `CLK` -- pins: INV44.IN, INV107.IN

## TST_DIG_FLPS2

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_DIG_FLPS2.sch
- Used in 1 bench(es): TST_DIG_FLPS2

  - `CLN` -- pins: DR_DIFF5.CN
  - `CLP` -- pins: DR_DIFF5.CP

## TST_DIG_GATES

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_DIG_GATES.sch
- Used in 1 bench(es): TST_DIG_GATES

  - `CLK` -- pins: INV1.IN, INV2.IN, INV3.IN, INV9.IN, INV10.IN, INV11.IN, INV19.IN, INV20.IN, INV23.IN, INV24.IN, INV28.IN, INV33.IN, INV34.IN, INV35.IN, INV39.IN, INV42.IN, INV44.IN, INV61.IN, INV62.IN, INV68.IN, INV73.IN, INV75.IN, INV76.IN, INV78.IN, INV89.IN, INV97.IN, INV98.IN, INV102.IN, INV107.IN, INV109.IN, INV111.IN, INV48.IN, INV49.IN, INV50.IN, INV51.IN, INV52.IN, INV79.IN, INV80.IN, INV81.IN, INV92.IN, INV94.IN, INV104.IN, INV119.IN

## TST_DIG_GTS

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_DIG_GTS.sch
- Used in 1 bench(es): TST_DIG_GTS

  - `CLK` -- pins: INV_1.IN, INV_2.IN, INV_3.IN, INV_9.IN, INV_10.IN, INV_11.IN, INV_19.IN, INV_20.IN, INV_23.IN, INV_24.IN, INV_28.IN, INV_33.IN, INV_34.IN, INV_35.IN, INV_39.IN, INV_42.IN, INV_44.IN, INV_48.IN, INV_49.IN, INV_50.IN, INV_51.IN, INV_52.IN, INV_61.IN, INV_62.IN, INV_68.IN, INV_73.IN, INV_75.IN, INV_76.IN, INV_78.IN, INV_79.IN, INV_80.IN, INV_81.IN, INV_89.IN, INV_92.IN, INV_94.IN, INV_97.IN, INV_98.IN, INV_102.IN, INV_104.IN, INV_107.IN, INV_109.IN, INV_111.IN, INV_119.IN

## TST_DIG_GTSbu

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_DIG_GTSbu.sch
- Used in 1 bench(es): TST_DIG_GTSbu

  - `CLK` -- pins: INV1.IN, INV2.IN, INV3.IN, INV9.IN, INV10.IN, INV11.IN, INV19.IN, INV20.IN, INV23.IN, INV24.IN, INV28.IN, INV33.IN, INV34.IN, INV35.IN, INV39.IN, INV42.IN, INV44.IN, INV48.IN, INV49.IN, INV50.IN, INV51.IN, INV52.IN, INV61.IN, INV62.IN, INV68.IN, INV73.IN, INV75.IN, INV76.IN, INV78.IN, INV79.IN, INV80.IN, INV81.IN, INV89.IN, INV92.IN, INV94.IN, INV97.IN, INV98.IN, INV102.IN, INV104.IN, INV107.IN, INV109.IN, INV111.IN, INV119.IN, INV6.IN, INV15.IN, INV16.IN

## TST_DIGa

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_DIGa.sch
- Used in 1 bench(es): TST_DIGa

  - `CLK` -- pins: INV1.IN
  - `VDD` -- pins: INV1.VDD, INV58.VDD, INV64.VDD
  - `VSS` -- pins: INV1.VSS, INV58.VSS, INV64.VSS

## TST_DIGb

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_DIGb.sch
- Used in 1 bench(es): TST_DIGb

  - `CLK` -- pins: INV1.IN
  - `VDD` -- pins: INV1.VDD, INV58.VDD, INV64.VDD
  - `VSS` -- pins: INV1.VSS, INV58.VSS, INV64.VSS

## TST_FINE_MLTPLY

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_FINE_MLTPLY.sch
- Used in 1 bench(es): TST_FINE_MLTPLY

  - `IN` -- pins: FINE_MLTPLY.IN
  - `K` -- pins: FINE_MLTPLY.K
  - `VDD` -- pins: FINE_MLTPLY.VDD
  - `VSS` -- pins: FINE_MLTPLY.VSS

## M2M_MULTX4BTS

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/M2M_MULTX4BTS.sch
- Used in 1 bench(es): TST_FINE_MLTPLY

  - `O` -- pins: MX_1.IN_

## M4M_MULTX4BTS

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/M4M_MULTX4BTS.sch
- Used in 1 bench(es): TST_FINE_MLTPLY

  - `O` -- pins: MX_1.IN_

## M3M_MULT_MX2

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/M3M_MULT_MX2.sch
- Used in 1 bench(es): TST_FINE_MLTPLY

  - `IN_` -- pins: MUX_0.D, MUX_1.D, MUX_2.D, MUX_3.D, MUX_7.D, MUX_6.D, MUX_5.D, MUX_4.D, MUX_9.D, MUX_8.D

## M4M_MULT_MX2

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/M4M_MULT_MX2.sch
- Used in 1 bench(es): TST_FINE_MLTPLY

  - `IN_` -- pins: MUX_0.D, MUX_1.D, MUX_2.D, MUX_3.D, MUX_5.D, MUX_4.D

## KM_FREQ_SYNTHG

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_FREQ_SYNTHG.sch
- Used in 1 bench(es): TST_FREQ_SYNTHG

  - `OVR_SMPL1` -- pins: MX_2_2.B; this cell has bus OVR_SMPL[1:0]: did you mean OVR_SMPL[1]?

## KM_PRGM_DVD

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_PRGM_DVD.sch
- Used in 1 bench(es): TST_FREQ_SYNTHG

  - `SP0` -- pins: MXB__0.SP, MXB__1.SP, MXB__2.SP, MXB__3.SP; this cell has bus SP[1:0]: did you mean SP[0]?
  - `SP1` -- pins: MXA__0.SP, MXA__1.SP, MXA__2.SP, MXA__3.SP; this cell has bus SP[1:0]: did you mean SP[1]?

## KM_PREDVD2

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_PREDVD2.sch
- Used in 1 bench(es): TST_FREQ_SYNTHG

  - `INB0` -- pins: DVD2.CP; this cell has bus INB[7:0]: did you mean INB[0]?
  - `INB4` -- pins: DVD2.CN; this cell has bus INB[7:0]: did you mean INB[4]?

## KM_PH_GENC

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_PH_GENC.sch
- Used in 1 bench(es): TST_FREQ_SYNTHG

  - `N` -- pins: BFR_4.DP, BFR_4.DN, BFR_5.DP, BFR_5.DN, BFR_6.DP, BFR_6.DN, BFR_7.DP, BFR_7.DN
  - `PHB0` -- pins: L2.CN, L0.CP; this cell has bus PHB[7:0]: did you mean PHB[0]?
  - `PHB2` -- pins: L1.CP, L3.CN; this cell has bus PHB[7:0]: did you mean PHB[2]?
  - `PHB4` -- pins: L2.CP, L0.CN; this cell has bus PHB[7:0]: did you mean PHB[4]?
  - `PHB6` -- pins: L1.CN, L3.CP; this cell has bus PHB[7:0]: did you mean PHB[6]?

## TST_FREQ_SYNTHH

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_FREQ_SYNTHH.sch
- Used in 1 bench(es): TST_FREQ_SYNTHH

  - `DVDRP` -- pins: PH_CMP.OSC
  - `PH_` -- pins: KM_FREQ_SYNTHH_2.PH

## KM_FREQ_SYNTHH

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_FREQ_SYNTHH.sch
- Used in 1 bench(es): TST_FREQ_SYNTHH

  - `OVR_SMPL1` -- pins: MX_2_2.B; this cell has bus OVR_SMPL[1:0]: did you mean OVR_SMPL[1]?

## TST_INTGR_LGC2

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_INTGR_LGC2.sch
- Used in 1 bench(es): TST_INTGR_LGC2

  - `CNFG` -- pins: INTGR_LGC.CNFG

## TST_INVRTR

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_INVRTR.sch
- Used in 1 bench(es): TST_INVRTR

  - `INV0` -- pins: INV_1.IN, INV_IDL1.IN
  - `net1` -- pins: X1.IN
  - `net10_0` -- pins: X2.VSS
  - `net10_1` -- pins: X2.VDD
  - `net2` -- pins: X1.ENBL
  - `net5_0` -- pins: X1.VSS
  - `net5_1` -- pins: X1.VDD
  - `net6` -- pins: X2.IN
  - `net7` -- pins: X2.ENBL

## JK_FF_R_4X2

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/diglib28/sch/JK_FF_R_4X2.sch
- Used in 1 bench(es): TST_JK_FF_R_4X2

  - `net1_0` -- pins: INV_1.VSS
  - `net1_1` -- pins: INV_1.VDD
  - `net2_0` -- pins: INV_0.VSS
  - `net2_1` -- pins: INV_0.VDD

## TST_LNA4

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_LNA4.sch
- Used in 1 bench(es): TST_LNA4

  - `N6` -- pins: C4.P, C5.P, C6.P
  - `NF7` -- pins: CF7.P, CF6.P, CF5.N

## TST_LS_LGC5

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_LS_LGC5.sch
- Used in 1 bench(es): TST_LS_LGC5

  - `PHA0` -- pins: DVD2.CP; this cell has bus PHA[7:0]: did you mean PHA[0]?
  - `PHA4` -- pins: DVD2.CN; this cell has bus PHA[7:0]: did you mean PHA[4]?
  - `SYNC_INIT` -- pins: DVD2.R

## TST_MLT16X16D

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_MLT16X16D.sch
- Used in 1 bench(es): TST_MLT16X16D

  - `A` -- pins: MLT2.A
  - `CLK` -- pins: CNTR1.CLK, REG1.CLK
  - `INIT` -- pins: CNTR1.INIT, REG1.RST
  - `VDD` -- pins: MLT2.VDD, CNTR1.VDD, REG1.VDD, BUF_01.VDD, BUF_11.VDD, BUF_21.VDD, BUF_31.VDD, BUF_41.VDD, BUF_51.VDD, BUF_61.VDD, BUF_71.VDD
  - `VSS` -- pins: MLT2.VSS, CNTR1.VSS, REG1.VSS, BUF_01.VSS, BUF_11.VSS, BUF_21.VSS, BUF_31.VSS, BUF_41.VSS, BUF_51.VSS, BUF_61.VSS, BUF_71.VSS

## TST_MLT16X16PPLN

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_MLT16X16PPLN.sch
- Used in 1 bench(es): TST_MLT16X16PPLN

  - `A` -- pins: MLT.A
  - `CLK` -- pins: MLT.CLK, CNTR1.CLK, REG1.CLK
  - `INIT` -- pins: MLT.INIT, CNTR1.INIT, REG1.RST
  - `VDD` -- pins: MLT.VDD, CNTR1.VDD, REG1.VDD, BFRS.VDD
  - `VSS` -- pins: MLT.VSS, CNTR1.VSS, REG1.VSS, BFRS.VSS

## TST_MLTPLYR

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_MLTPLYR.sch
- Used in 1 bench(es): TST_MLTPLYR

  - `INIT` -- pins: REG_1.INIT, REG_2.INIT

## TST_MLTPLYR3

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_MLTPLYR3.sch
- Used in 1 bench(es): TST_MLTPLYR3

  - `INIT` -- pins: QD_OSC.INIT

## MLT8X8D

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/MLT8X8D.sch
- Used in 1 bench(es): TST_MLTPLYR_8X8

  - `net1_0` -- pins: MLT_1.A
  - `net1_1` -- pins: MLT_1.A
  - `net1_2` -- pins: MLT_1.A
  - `net1_3` -- pins: MLT_1.A
  - `net2_0` -- pins: MLT_1.B
  - `net2_1` -- pins: MLT_1.B
  - `net2_2` -- pins: MLT_1.B
  - `net2_3` -- pins: MLT_1.B
  - `net3` -- pins: MLT_1.CLK
  - `net4` -- pins: MLT_1.INIT
  - `net6_0` -- pins: MLT_1.VSS
  - `net6_1` -- pins: MLT_1.VDD

## MTCH8

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/MTCH8.sch
- Used in 1 bench(es): TST_MTCH8

  - `A0` -- pins: X0.A; this cell has bus A[7:0]: did you mean A[0]?
  - `A1` -- pins: X1.A; this cell has bus A[7:0]: did you mean A[1]?
  - `A2` -- pins: X2.A, X2.B; this cell has bus A[7:0]: did you mean A[2]?
  - `A3` -- pins: X3.A; this cell has bus A[7:0]: did you mean A[3]?
  - `A4` -- pins: X4.A; this cell has bus A[7:0]: did you mean A[4]?
  - `A5` -- pins: X5.A; this cell has bus A[7:0]: did you mean A[5]?
  - `A6` -- pins: X6.A; this cell has bus A[7:0]: did you mean A[6]?
  - `A7` -- pins: X7.A; this cell has bus A[7:0]: did you mean A[7]?
  - `B0` -- pins: X0.B; this cell has bus B[7:0]: did you mean B[0]?
  - `B1` -- pins: X1.B; this cell has bus B[7:0]: did you mean B[1]?
  - `B3` -- pins: X3.B; this cell has bus B[7:0]: did you mean B[3]?
  - `B4` -- pins: X4.B; this cell has bus B[7:0]: did you mean B[4]?
  - `B5` -- pins: X5.B; this cell has bus B[7:0]: did you mean B[5]?
  - `B6` -- pins: X6.B; this cell has bus B[7:0]: did you mean B[6]?
  - `B7` -- pins: X7.B; this cell has bus B[7:0]: did you mean B[7]?

## M1M_MULTX4BTS

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/M1M_MULTX4BTS.sch
- Used in 1 bench(es): TST_MULTX4BTS

  - `O` -- pins: MX_1.IN_

## M1M_MULT_MX2

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/M1M_MULT_MX2.sch
- Used in 1 bench(es): TST_MULTX4BTS

  - `IN_` -- pins: MUX_0.D, MUX_1.D, MUX_2.D, MUX_3.D, MUX_7.D, MUX_6.D, MUX_5.D, MUX_4.D, MUX_15.D, MUX_14.D, MUX_13.D, MUX_12.D, MUX_11.D, MUX_10.D, MUX_9.D, MUX_8.D

## TST_OUTPUT_DIG

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_OUTPUT_DIG.sch
- Used in 1 bench(es): TST_OUTPUT_DIG

  - `BY1N` -- pins: OUT_BLK.BY1N
  - `BY1P` -- pins: OUT_BLK.BY1P
  - `BY1_ENN` -- pins: OUT_BLK.BY1_ENN
  - `BY1_ENP` -- pins: OUT_BLK.BY1_ENP
  - `BY2N` -- pins: OUT_BLK.BY2N
  - `BY2P` -- pins: OUT_BLK.BY2P
  - `BY2_ENN` -- pins: OUT_BLK.BY2_ENN
  - `BY2_ENP` -- pins: OUT_BLK.BY2_ENP
  - `DIV2_ENB` -- pins: OUT_BLK.ODIV2_ENAB
  - `DV` -- pins: OSC_DVDR.DV
  - `EMLTPH` -- pins: OSC_DVDR.EMLTPH
  - `ESYNTH` -- pins: OSC_DVDR.ESYNTH
  - `FBB` -- pins: OSC_DVDR.FBB
  - `FB_DVD` -- pins: OSC_DVDR.FB_DVD
  - `FB_SLCT` -- pins: OSC_DVDR.FB_SLCT
  - `INIT` -- pins: OSC_DVDR.INIT
  - `ODSBL` -- pins: OUT_BLK.ODSBL
  - `OUT_SLCT` -- pins: MX_DVDR.EN_DVDR, OUT_BLK.OUT_SLCT
  - `PH0` -- pins: BUF_2.DP
  - `PH2` -- pins: BUF_3.DP
  - `PH4` -- pins: BUF_2.DN
  - `PH6` -- pins: BUF_3.DN
  - `PHA` -- pins: OSC_DVDR.OSC
  - `PST_DIV2_RG` -- pins: OUT_BLK.PST_DIV2_RG
  - `PST_DIV2_SL` -- pins: OUT_BLK.PST_DIV2_SL
  - `PST_DVD` -- pins: MX_DVDR.D
  - `SYN` -- pins: OSC_DVDR.RIN
  - `SYNC_INIT` -- pins: MX_DVDR.INIT, OUT_BLK.INIT
  - `SYP` -- pins: OSC_DVDR.RIP
  - `VDD` -- pins: OSC_DVDR.VDD, MX_DVDR.VDD, OUT_BLK.VDD, BUF_1.VDD, BUF_2.VDD, BUF_3.VDD, BUF_4.VDD
  - `VSS` -- pins: OSC_DVDR.VSS, MX_DVDR.VSS, OUT_BLK.VSS, BUF_1.VSS, BUF_2.VSS, BUF_3.VSS, BUF_4.VSS

## KM_OUT_BLK

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_OUT_BLK.sch
- Used in 1 bench(es): TST_OUT_DVDRS

  - `P` -- pins: INV_0.IN, INV_1.IN, INV_2.IN, INV_3.IN
  - `S0N` -- pins: OSLCT3.SN, OSLCT2.S0N
  - `S0P` -- pins: OSLCT3.SP, OSLCT2.S0P
  - `S1N` -- pins: OSLCT2.S1N
  - `S1P` -- pins: OSLCT2.S1P
  - `S2N` -- pins: OSLCT2.S2N
  - `S2P` -- pins: OSLCT2.S2P

## KM_NOISE_SHP5

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_NOISE_SHP5.sch
- Used in 1 bench(es): TST_OVR_SMPL1

  - `B17` -- pins: INV_18.IN, BUF_20.IN; this cell has bus B[17:0]: did you mean B[17]?

## KM_DG_INTGRT1

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_DG_INTGRT1.sch
- Used in 1 bench(es): TST_OVR_SMPL1

  - `A2` -- pins: ADDR5.A; this cell has bus A[5:2]: did you mean A[2]?
  - `A3` -- pins: ADDR5.A; this cell has bus A[5:2]: did you mean A[3]?
  - `A4` -- pins: ADDR5.A; this cell has bus A[5:2]: did you mean A[4]?
  - `FB0` -- pins: ADD3BT.A; this cell has bus FB[1:0]: did you mean FB[0]?
  - `FB1` -- pins: ADD3BT.A; this cell has bus FB[1:0]: did you mean FB[1]?

## KM_NOISE_BLK4

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_NOISE_BLK4.sch
- Used in 1 bench(es): TST_OVR_SMPL1

  - `A14` -- pins: ADDR16.B; this cell has bus A[14:6]: did you mean A[14]?

## TST_ROM0

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_ROM0.sch
- Used in 1 bench(es): TST_ROM0

  - `INIT` -- pins: CNTR1.INIT

## TST_ROM0_PPLN

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_ROM0_PPLN.sch
- Used in 1 bench(es): TST_ROM0_PPLN

  - `INIT` -- pins: REG1.RST, CNTR1.INIT, ROM0.INIT

## KM_ROMPPLN_8X12B

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_ROMPPLN_8X12B.sch
- Used in 1 bench(es): TST_ROM0_PPLN

  - `O` -- pins: ROM_DCDR.O

## TST_ROTATE1

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_ROTATE1.sch
- Used in 1 bench(es): TST_ROTATE1

  - `IN` -- pins: MLT.IN, MLT_1.IN
  - `K` -- pins: MLT.K, MLT_1.K
  - `OUT19` -- pins: BUF_4.VDD, BUF_4.VSS, BUF_5.VDD, BUF_5.VSS; this cell has bus OUT[23:0]: did you mean OUT[19]?

## TST_TM_LS_LGC5

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_TM_LS_LGC5.sch
- Used in 1 bench(es): TST_TM_LS_LGC5

  - `INIT` -- pins: DVD2.R
  - `PH0` -- pins: DVD2.CP; this cell has bus PH[7:0]: did you mean PH[0]?
  - `PH4` -- pins: DVD2.CN; this cell has bus PH[7:0]: did you mean PH[4]?

## TST_VRLG_BLCKS2

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_VRLG_BLCKS2.sch
- Used in 1 bench(es): TST_VRLG_BLCKS2

  - `BYN` -- pins: O_BLK.BYN
  - `BYP` -- pins: O_BLK.BYP
  - `CLDIV1_BY` -- pins: IN_BFRS.CLDIV1_BY
  - `CLDIV2_BY` -- pins: IN_BFRS.CLDIV2_BY
  - `CLK` -- pins: NS_SHP2.CLK, NS_SHP3.CLK
  - `CN` -- pins: CNTR.CN
  - `CP` -- pins: CNTR.CP
  - `D` -- pins: CNTR.D
  - `DIV1_BY_EN` -- pins: IN_BFRS.DIV1_BY_EN
  - `DIV2_BY_EN` -- pins: IN_BFRS.DIV2_BY_EN
  - `DIV2_ENAB` -- pins: OUT_BLK.ODIV2_ENAB, IN_BFRS.DIV2_ENAB
  - `DTST_` -- pins: KM_EBFR_ARRY_1.IN
  - `DVDRP_` -- pins: KM_EBFR_ARRY_1.IN
  - `DVD_CNTL` -- pins: O_BLK.DVD_CNTL
  - `ECALADJ` -- pins: LS_LGC6.ECALADJ, LS_LGC.ECALADJ
  - `EXT_ADDR` -- pins: I_O_REGS0.EXT_ADDR, IN_BFRS.EXT_ADDR
  - `EXT_CLK` -- pins: I_O_REGS0.EXT_CLK, IN_BFRS.EXT_CLK
  - `EXT_CNTL` -- pins: I_O_REGS0.EXT_CNTL, IN_BFRS.EXT_CNTL
  - `EXT_RD` -- pins: I_O_REGS0.EXT_RD
  - `EXT_WRT` -- pins: I_O_REGS0.EXT_WRT, IN_BFRS.EXT_WRT
  - `FB` -- pins: IN_BFRS.FB
  - `FB_DVD` -- pins: HS_LGC.FB_DVD
  - `FB_SLCT` -- pins: HS_LGC.FB_SLCT
  - `IBUS_` -- pins: I_O_REGS0.IBUS_, IN_BFRS.IBUS_
  - `IN` -- pins: NS_SHP2.IN, NS_SHP3.IN
  - `INIT` -- pins: NS_SHP2.INIT, NS_SHP3.INIT, LS_LGC6.INIT, O_BLK.INIT, CNTR.INIT, LS_LGC.INIT, HS_LGC.INIT
  - `INITN` -- pins: IN_BFRS.INITN
  - `IN_DVD` -- pins: INPUT_MX.IN_DVD
  - `IN_SLCT` -- pins: INPUT_MX.IN_SLCT
  - `MXSL` -- pins: O_BLK.MXSL
  - `ODSBL` -- pins: OUT_BLK.ODSBL
  - `OENBL` -- pins: O_BLK.ENBL
  - `OUT_SLCT` -- pins: OMXD_DVDR.EN_DVDR
  - `PDVDP` -- pins: DMX.DPROBE
  - `PD_EXT` -- pins: IN_BFRS.PD_EXT
  - `PD_OUT0` -- pins: DMX.DPROBE; this cell has bus PD_OUT[5:0]: did you mean PD_OUT[0]?
  - `PHA` -- pins: REFSMPL.PH, HS_LGC.PH
  - `PWR_DN` -- pins: I_O_REGS0.PD_OUT_, PH_CMP1.PD, HS_LGC.PWR_DN
  - `REF` -- pins: IN_BFRS.REF
  - `REFAN` -- pins: PH_CMP1.REFAN
  - `REFAP` -- pins: PH_CMP1.REFAP
  - `REFBN` -- pins: PH_CMP1.REFBN
  - `REFBP` -- pins: PH_CMP1.REFBP
  - `REFBS` -- pins: PH_CMP1.IBIAS
  - `REFB_` -- pins: KM_EBFR_ARRY_1.IN
  - `REFC` -- pins: PH_CMP1.REFC
  - `REFD` -- pins: PH_CMP1.REFD
  - `REFIN` -- pins: PH_CMP2.REF_IN
  - `REF_B` -- pins: INPUT_MX.REF
  - `SCAN` -- pins: OUT_BLK.OSCAN
  - `SER_CLK` -- pins: I_O_REGS0.SER_CLK, IN_BFRS.SER_CLK
  - `SER_IN` -- pins: I_O_REGS0.SER_IN, IN_BFRS.SER_IN
  - `SER_INIT` -- pins: I_O_REGS0.SER_INIT
  - `SER_INITN` -- pins: IN_BFRS.SER_INITN
  - `SGN_INVRT` -- pins: PH_CMP1.SGN_INVRT
  - `SWCSC` -- pins: IN_BFRS.SWCSC
  - `VDD` -- pins: INTGR_LGC.VDD, NS_SHP2.VDD, NS_SHP3.CIN, NS_SHP3.VDD, CNTR.VDD
  - `VDDA` -- pins: DMX.VDD, I_O_REGS0.VDD, KM_EBFR_ARRY_1.VDD, PH_CMP1.VDDA, REFSMPL.ETURBO, REFSMPL.VDD, LS_LGC6.VDD, PH_CMP2.VDDA, O_BLK.VDD, DLY.VDD, LS_LGC.VDD, HS_LGC.VDD, INPUT_MX.VDDA, OMXD_DVDR.VDD, OUT_BLK.VDD, IN_BFRS.VDDA
  - `VSS` -- pins: INTGR_LGC.VSS, NS_SHP2.CIN, NS_SHP2.VSS, NS_SHP3.VSS, CNTR.VSS
  - `VSSA` -- pins: DMX.VSS, I_O_REGS0.CAL_LSB_, I_O_REGS0.PD_OUT_, I_O_REGS0.VSS, KM_EBFR_ARRY_1.VSS, PH_CMP1.VSSA, REFSMPL.VSS, LS_LGC6.VSS, PH_CMP2.VSSA, O_BLK.VSS, DLY.VSS, LS_LGC.VSS, HS_LGC.VSS, INPUT_MX.VSSA, OMXD_DVDR.VSS, OUT_BLK.VSS, IN_BFRS.VSSA

## KM_OUTDVDR3

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_OUTDVDR3.sch
- Used in 1 bench(es): TST_VRLG_BLCKS2

  - `net1_0` -- pins: CLK_DVDR.CN
  - `net1_1` -- pins: CLK_DVDR.CP

## KM_SER_MCHN4

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_SER_MCHN4.sch
- Used in 1 bench(es): TST_VRLG_BLCKS2

  - `A6` -- pins: DLR_2_0.D; this cell has bus A[6:0]: did you mean A[6]?

## KM_INPUT_MX

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_INPUT_MX.sch
- Used in 1 bench(es): TST_VRLG_BLCKS2

  - `AOP` -- pins: MUX.D
  - `BOP` -- pins: MUX.D
  - `CO` -- pins: MUX.D

## KM_NOISE_BLK2

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_NOISE_BLK2.sch
- Used in 1 bench(es): TST_VRLG_BLCKS2

  - `A11` -- pins: ADDR13.B; this cell has bus A[11:4]: did you mean A[11]?

## KM_NOISE_BLK3

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_NOISE_BLK3.sch
- Used in 1 bench(es): TST_VRLG_BLCKS2

  - `A14` -- pins: ADDR16.B; this cell has bus A[14:6]: did you mean A[14]?

## KM_SATADDR13

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_SATADDR13.sch
- Used in 1 bench(es): TST_VRLG_BLCKS2

  - `A12` -- pins: SATDTCT.MSBA; this cell has bus A[12:0]: did you mean A[12]?
  - `B12` -- pins: SATDTCT.MSBB; this cell has bus B[12:0]: did you mean B[12]?
  - `S12` -- pins: SATDTCT.MSBS; this cell has bus S[12:0]: did you mean S[12]?

## KM_UD_CNTR6B

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_UD_CNTR6B.sch
- Used in 1 bench(es): TST_VRLG_BLCKS2

  - `QN` -- pins: DLU_5.LI, DLU_4.LI, DLU_3.LI, DLU_2.LI, DLU_1.LI, DLU_0.LI
  - `QP` -- pins: ADD_SBT.A, DLU_5.L, DLU_4.L, DLU_3.L, DLU_2.L, DLU_1.L, DLU_0.L

## KM_ADD_SBT_8C

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_ADD_SBT_8C.sch
- Used in 1 bench(es): TST_VRLG_BLCKS2

  - `N260` -- pins: KM_CNT_SAT_1.NN, KM_DTCT_CNT_SAT_2.UNDN
  - `OVR` -- pins: KM_CNT_SAT_1.P, KM_DTCT_CNT_SAT_2.OVR
  - `UND` -- pins: KM_DTCT_CNT_SAT_2.UND

## KM_DTCT_CNT_SAT

- Schematic: ~/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_DTCT_CNT_SAT.sch
- Used in 1 bench(es): TST_VRLG_BLCKS2

  - `DEC` -- pins: INV_2.IN, NAND_5.C
  - `MSBA` -- pins: INV_3.IN, NAND_4.A
  - `MSBS` -- pins: INV_1.IN, NAND_5.B
  - `VDD` -- pins: INV_1.VDD, INV_2.VDD, INV_3.VDD, NAND_4.VDD, NAND_5.VDD, INV_6.VDD, INV_7.VDD, INV_8.VDD
  - `VSS` -- pins: INV_1.VSS, INV_2.VSS, INV_3.VSS, NAND_4.VSS, NAND_5.VSS, INV_6.VSS, INV_7.VSS, INV_8.VSS

## TST_VRLG_BLCKS3

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_VRLG_BLCKS3.sch
- Used in 1 bench(es): TST_VRLG_BLCKS3

  - `CALFIN_N` -- pins: HS_LGC.CALFIN_N
  - `CLDIV1_BY` -- pins: IN_BFRS.CLDIV1_BY
  - `CLDIV2_BY` -- pins: IN_BFRS.CLDIV2_BY
  - `CLK16` -- pins: DMX.DPROBE
  - `CLK_ENAB` -- pins: KM_CLK_CHPPR_TOP_3.CLK_ENAB
  - `DIS_Q6_FEEDFOR` -- pins: KM_CLK_CHPPR_TOP_3.DIS_Q6_FEEDFOR
  - `DIS_SE_FEEDFOR` -- pins: KM_CLK_CHPPR_TOP_3.DIS_SE_FEEDFOR
  - `DIV1_BY_EN` -- pins: IN_BFRS.DIV1_BY_EN
  - `DIV2_BY_EN` -- pins: IN_BFRS.DIV2_BY_EN
  - `DIV2_ENAB` -- pins: IN_BFRS.DIV2_ENAB, OUT_BLK.ODIV2_ENAB
  - `DMUX` -- pins: DMX.DMX
  - `DV` -- pins: HS_LGC.DV
  - `DVDRP_` -- pins: KM_EBFR_ARRY_1.IN
  - `EMLTPH` -- pins: HS_LGC.EMLTPH
  - `ESYNTH` -- pins: HS_LGC.ESYNTH
  - `ETURBO` -- pins: REFSMPL.ETURBO
  - `EXT_ADDR` -- pins: IN_BFRS.EXT_ADDR
  - `EXT_CLK` -- pins: IN_BFRS.EXT_CLK
  - `EXT_CNTL` -- pins: IN_BFRS.EXT_CNTL
  - `EXT_WRT` -- pins: IN_BFRS.EXT_WRT
  - `FB` -- pins: IN_BFRS.FB
  - `FB_DVD` -- pins: HS_LGC.FB_DVD
  - `FB_SLCT` -- pins: HS_LGC.FB_SLCT
  - `FRC_ON` -- pins: HS_LGC.FRC_ON
  - `FRZ` -- pins: HS_LGC.FRZ
  - `FULL_RT` -- pins: MX_DVDR.FULL_RT, OUT_BLK.FULL_RT
  - `HIGH_RATE` -- pins: HS_LGC.HIGH_RATE
  - `IBUS_` -- pins: IN_BFRS.IBUS_
  - `INIT` -- pins: HS_LGC.INIT
  - `INITN` -- pins: IN_BFRS.INITN
  - `ODSBL` -- pins: OUT_BLK.ODSBL
  - `OUT_CNFG_` -- pins: KM_EBFR_ARRY_1.ENBL
  - `OUT_SLCT` -- pins: MX_DVDR.EN_DVDR, OUT_BLK.OUT_SLCT
  - `PD_EXT` -- pins: IN_BFRS.PD_EXT
  - `PD_OUT0` -- pins: DMX.DPROBE; this cell has bus PD_OUT[5:0]: did you mean PD_OUT[0]?
  - `PHA` -- pins: REFSMPL.PH, HS_LGC.PH
  - `PHB0` -- pins: MX_DVDR.CP, OUT_BLK.CP
  - `PHB4` -- pins: MX_DVDR.CN, OUT_BLK.CN
  - `PLL_BP_ENAB1` -- pins: KM_CLK_CHPPR_TOP_3.PLL_BP_ENAB1
  - `PLL_BP_ENAB2` -- pins: KM_CLK_CHPPR_TOP_3.PLL_BP_ENAB2
  - `PST_DIV2_RG` -- pins: OUT_BLK.PST_DIV2_RG
  - `PST_DIV2_SL` -- pins: OUT_BLK.PST_DIV2_SL
  - `PST_DVD` -- pins: MX_DVDR.D
  - `PWR_DN` -- pins: HS_LGC.PWR_DN
  - `REF` -- pins: IN_BFRS.REF
  - `REFB_` -- pins: KM_EBFR_ARRY_1.IN
  - `REF_IN` -- pins: KM_PHDTCT2_2.REF_IN, BUFF.IN
  - `RESETN` -- pins: KM_CLK_CHPPR_TOP_3.RESETN
  - `SCLK_ENAB1` -- pins: KM_CLK_CHPPR_TOP_3.SCLK_ENAB1
  - `SCLK_ENAB2` -- pins: KM_CLK_CHPPR_TOP_3.SCLK_ENAB2
  - `SEL_MET3_MET4N` -- pins: KM_CLK_CHPPR_TOP_3.SEL_MET3_MET4N
  - `SER_CLK` -- pins: IN_BFRS.SER_CLK
  - `SER_IN` -- pins: IN_BFRS.SER_IN
  - `SER_INITN` -- pins: IN_BFRS.SER_INITN
  - `SF_INIT` -- pins: IN_BFRS.SF_INIT
  - `SLOW_CLK` -- pins: KM_CLK_CHPPR_TOP_3.SLOW_CLK
  - `SWCSC` -- pins: IN_BFRS.SWCSC
  - `SYNCNTL` -- pins: HS_LGC.SYNCNTL
  - `SYNTHD` -- pins: HS_LGC.SYNTHD
  - `TST_ENAB1` -- pins: KM_CLK_CHPPR_TOP_3.TST_ENAB1
  - `TST_ENAB2` -- pins: KM_CLK_CHPPR_TOP_3.TST_ENAB2
  - `TST_IN` -- pins: HS_LGC.TST_IN
  - `TST_SE1` -- pins: KM_CLK_CHPPR_TOP_3.TST_SE1
  - `TST_SE2` -- pins: KM_CLK_CHPPR_TOP_3.TST_SE2
  - `VDD` -- pins: KM_CLK_CHPPR_TOP_3.VDD
  - `VDDA` -- pins: IN_BFRS.VDDA, KM_EBFR_ARRY_1.VDD, DMX.VDD, REFSMPL.VDD, KM_PHDTCT2_2.VDDA, BUFF.VDD, HS_LGC.VDD, MX_DVDR.VDD, OUT_BLK.VDD
  - `VSS` -- pins: KM_CLK_CHPPR_TOP_3.VSS
  - `VSSA` -- pins: IN_BFRS.VSSA, KM_EBFR_ARRY_1.VSS, DMX.VSS, REFSMPL.VSS, KM_PHDTCT2_2.VSSA, BUFF.VSS, HS_LGC.VSS, MX_DVDR.VSS, OUT_BLK.VSS
  - `net3_0` -- pins: KM_CLK_CHPPR_TOP_3.FAST_CLK1N
  - `net3_1` -- pins: KM_CLK_CHPPR_TOP_3.FAST_CLK1P
  - `net4_0` -- pins: KM_CLK_CHPPR_TOP_3.FAST_CLK2N
  - `net4_1` -- pins: KM_CLK_CHPPR_TOP_3.FAST_CLK2P

## tst_invrtr

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/tst_invrtr.sch
- Used in 1 bench(es): tst_invrtr

  - `VDD` -- pins: x1.VDD
  - `VSS` -- pins: x1.VSS
  - `net2` -- pins: x1.IN

## tst_invrtr2

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/tst_invrtr2.sch
- Used in 1 bench(es): tst_invrtr2

  - `VDD` -- pins: inv0.VDD
  - `VSS` -- pins: inv0.VSS
  - `net2` -- pins: inv0.IN
  - `net3` -- pins: C1.N

## tst_invrtrs

- Schematic: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/tst_invrtrs.sch
- Used in 1 bench(es): tst_invrtrs

  - `VDD` -- pins: BUF1.VDD, BUF3.VDD, x1.VDD, BUF2.VDD, BUF4.VDD, INV0.VDD, BUF5.VDD, INV6.VDD
  - `VSS` -- pins: BUF1.VSS, BUF3.VSS, x1.VSS, BUF2.VSS, BUF4.VSS, INV0.VSS, BUF5.VSS, INV6.VSS
  - `net2` -- pins: x1.IN
