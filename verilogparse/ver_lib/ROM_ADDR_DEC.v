`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/rom8x20_lib/sch/ROM_ADDR_DEC.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/rom8x20_lib/sym/ROM_ADDR_DEC.sym

module ROM_ADDR_DEC
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [7:0] ADDR,
  input wire INIT,
  input wire CLK,
  output wire [3:0] SA,
  output wire [3:0] SB,
  output wire [3:0] SC,
  output wire [3:0] SD,
  input wire VDD,VSS
);
wire [7:0] A2 ;
wire [7:0] A3 ;
wire [3:0] PA ;
wire [3:0] DA ;
wire [3:0] PB ;
wire [3:0] DB ;
wire [3:0] DC ;
wire [7:0] A1 ;
wire [3:0] DD ;

DG_REG_3X1 #( .circuit( "sync" ) )  REG1_7 (  ADDR[7]  ,  INIT  ,  CLK  ,  A1[7]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG1_6 (  ADDR[6]  ,  INIT  ,  CLK  ,  A1[6]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG1_5 (  ADDR[5]  ,  INIT  ,  CLK  ,  A1[5]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG1_4 (  ADDR[4]  ,  INIT  ,  CLK  ,  A1[4]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG1_3 (  ADDR[3]  ,  INIT  ,  CLK  ,  A1[3]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG1_2 (  ADDR[2]  ,  INIT  ,  CLK  ,  A1[2]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG1_1 (  ADDR[1]  ,  INIT  ,  CLK  ,  A1[1]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG1_0 (  ADDR[0]  ,  INIT  ,  CLK  ,  A1[0]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG2_7 (  A1[7]  ,  INIT  ,  CLK  ,  A2[7]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG2_6 (  A1[6]  ,  INIT  ,  CLK  ,  A2[6]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG2_5 (  A1[5]  ,  INIT  ,  CLK  ,  A2[5]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG2_4 (  A1[4]  ,  INIT  ,  CLK  ,  A2[4]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG2_3 (  A1[3]  ,  INIT  ,  CLK  ,  A2[3]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG2_2 (  A1[2]  ,  INIT  ,  CLK  ,  A2[2]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG2_1 (  A1[1]  ,  INIT  ,  CLK  ,  A2[1]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG2_0 (  A1[0]  ,  INIT  ,  CLK  ,  A2[0]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG3_7 (  A2[7]  ,  INIT  ,  CLK  ,  A3[7]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG3_6 (  A2[6]  ,  INIT  ,  CLK  ,  A3[6]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG3_5 (  A2[5]  ,  INIT  ,  CLK  ,  A3[5]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG3_4 (  A2[4]  ,  INIT  ,  CLK  ,  A3[4]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG3_3 (  A2[3]  ,  INIT  ,  CLK  ,  A3[3]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG3_2 (  A2[2]  ,  INIT  ,  CLK  ,  A3[2]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG3_1 (  A2[1]  ,  INIT  ,  CLK  ,  A3[1]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG3_0 (  A2[0]  ,  INIT  ,  CLK  ,  A3[0]  ,   { VDD,VSS}    );
KM_DEC_2X4 #( .circuit( "async" ) )  DECA (  A3[7:6]   ,  DA[3:0]   ,   { VDD,VSS}    );
KM_DEC_2X4 #( .circuit( "async" ) )  DECB (  A3[5:4]   ,  DB[3:0]   ,   { VDD,VSS}    );
KM_DEC_2X4 #( .circuit( "async" ) )  DECC (  A3[3:2]   ,  DC[3:0]   ,   { VDD,VSS}    );
KM_DEC_2X4 #( .circuit( "async" ) )  DECD (  A3[1:0]   ,  DD[3:0]   ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUFA_3 (  DA[3]  ,  PA[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUFA_2 (  DA[2]  ,  PA[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUFA_1 (  DA[1]  ,  PA[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUFA_0 (  DA[0]  ,  PA[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_79 (  PA[3]  ,  SA[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_78 (  PA[3]  ,  SA[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_77 (  PA[3]  ,  SA[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_76 (  PA[3]  ,  SA[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_75 (  PA[3]  ,  SA[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_74 (  PA[3]  ,  SA[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_73 (  PA[3]  ,  SA[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_72 (  PA[3]  ,  SA[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_71 (  PA[3]  ,  SA[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_70 (  PA[3]  ,  SA[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_69 (  PA[3]  ,  SA[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_68 (  PA[3]  ,  SA[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_67 (  PA[3]  ,  SA[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_66 (  PA[3]  ,  SA[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_65 (  PA[3]  ,  SA[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_64 (  PA[3]  ,  SA[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_63 (  PA[3]  ,  SA[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_62 (  PA[3]  ,  SA[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_61 (  PA[3]  ,  SA[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_60 (  PA[3]  ,  SA[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_59 (  PA[2]  ,  SA[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_58 (  PA[2]  ,  SA[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_57 (  PA[2]  ,  SA[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_56 (  PA[2]  ,  SA[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_55 (  PA[2]  ,  SA[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_54 (  PA[2]  ,  SA[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_53 (  PA[2]  ,  SA[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_52 (  PA[2]  ,  SA[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_51 (  PA[2]  ,  SA[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_50 (  PA[2]  ,  SA[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_49 (  PA[2]  ,  SA[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_48 (  PA[2]  ,  SA[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_47 (  PA[2]  ,  SA[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_46 (  PA[2]  ,  SA[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_45 (  PA[2]  ,  SA[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_44 (  PA[2]  ,  SA[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_43 (  PA[2]  ,  SA[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_42 (  PA[2]  ,  SA[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_41 (  PA[2]  ,  SA[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_40 (  PA[2]  ,  SA[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_39 (  PA[1]  ,  SA[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_38 (  PA[1]  ,  SA[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_37 (  PA[1]  ,  SA[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_36 (  PA[1]  ,  SA[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_35 (  PA[1]  ,  SA[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_34 (  PA[1]  ,  SA[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_33 (  PA[1]  ,  SA[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_32 (  PA[1]  ,  SA[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_31 (  PA[1]  ,  SA[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_30 (  PA[1]  ,  SA[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_29 (  PA[1]  ,  SA[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_28 (  PA[1]  ,  SA[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_27 (  PA[1]  ,  SA[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_26 (  PA[1]  ,  SA[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_25 (  PA[1]  ,  SA[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_24 (  PA[1]  ,  SA[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_23 (  PA[1]  ,  SA[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_22 (  PA[1]  ,  SA[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_21 (  PA[1]  ,  SA[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_20 (  PA[1]  ,  SA[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_19 (  PA[0]  ,  SA[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_18 (  PA[0]  ,  SA[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_17 (  PA[0]  ,  SA[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_16 (  PA[0]  ,  SA[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_15 (  PA[0]  ,  SA[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_14 (  PA[0]  ,  SA[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_13 (  PA[0]  ,  SA[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_12 (  PA[0]  ,  SA[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_11 (  PA[0]  ,  SA[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_10 (  PA[0]  ,  SA[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_9 (  PA[0]  ,  SA[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_8 (  PA[0]  ,  SA[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_7 (  PA[0]  ,  SA[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_6 (  PA[0]  ,  SA[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_5 (  PA[0]  ,  SA[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_4 (  PA[0]  ,  SA[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_3 (  PA[0]  ,  SA[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_2 (  PA[0]  ,  SA[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_1 (  PA[0]  ,  SA[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVA_0 (  PA[0]  ,  SA[0]  ,   { VDD,VSS}    );
DG_BUF6_1X1 #( .circuit( "async" ) )  BUFB_3 (  DB[3]  ,  PB[3]  ,   { VDD,VSS}    );
DG_BUF6_1X1 #( .circuit( "async" ) )  BUFB_2 (  DB[2]  ,  PB[2]  ,   { VDD,VSS}    );
DG_BUF6_1X1 #( .circuit( "async" ) )  BUFB_1 (  DB[1]  ,  PB[1]  ,   { VDD,VSS}    );
DG_BUF6_1X1 #( .circuit( "async" ) )  BUFB_0 (  DB[0]  ,  PB[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVB_19 (  PB[3]  ,  SB[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVB_18 (  PB[3]  ,  SB[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVB_17 (  PB[3]  ,  SB[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVB_16 (  PB[3]  ,  SB[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVB_15 (  PB[3]  ,  SB[3]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVB_14 (  PB[2]  ,  SB[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVB_13 (  PB[2]  ,  SB[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVB_12 (  PB[2]  ,  SB[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVB_11 (  PB[2]  ,  SB[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVB_10 (  PB[2]  ,  SB[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVB_9 (  PB[1]  ,  SB[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVB_8 (  PB[1]  ,  SB[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVB_7 (  PB[1]  ,  SB[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVB_6 (  PB[1]  ,  SB[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVB_5 (  PB[1]  ,  SB[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVB_4 (  PB[0]  ,  SB[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVB_3 (  PB[0]  ,  SB[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVB_2 (  PB[0]  ,  SB[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVB_1 (  PB[0]  ,  SB[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  DRVB_0 (  PB[0]  ,  SB[0]  ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  DRVC_7 (  DC[3]  ,  SC[3]  ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  DRVC_6 (  DC[3]  ,  SC[3]  ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  DRVC_5 (  DC[2]  ,  SC[2]  ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  DRVC_4 (  DC[2]  ,  SC[2]  ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  DRVC_3 (  DC[1]  ,  SC[1]  ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  DRVC_2 (  DC[1]  ,  SC[1]  ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  DRVC_1 (  DC[0]  ,  SC[0]  ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  DRVC_0 (  DC[0]  ,  SC[0]  ,   { VDD,VSS}    );
DG_BUF8_1X1 #( .circuit( "async" ) )  DRVD_3 (  DD[3]  ,  SD[3]  ,   { VDD,VSS}    );
DG_BUF8_1X1 #( .circuit( "async" ) )  DRVD_2 (  DD[2]  ,  SD[2]  ,   { VDD,VSS}    );
DG_BUF8_1X1 #( .circuit( "async" ) )  DRVD_1 (  DD[1]  ,  SD[1]  ,   { VDD,VSS}    );
DG_BUF8_1X1 #( .circuit( "async" ) )  DRVD_0 (  DD[0]  ,  SD[0]  ,   { VDD,VSS}    );
endmodule