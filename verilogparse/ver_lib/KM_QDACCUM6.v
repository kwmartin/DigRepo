`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_QDACCUM6.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_QDACCUM6.sym

module KM_QDACCUM6
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire CLK,
  input wire [33:0] FRQ,
  input wire INIT,
  output wire [17:0] QD_,
  output wire [17:0] RL_,
  input wire VDD,VSS
);
wire [16:0] R1NR_ ;
wire CLKB ;
wire P0R ;
wire P1R ;
wire [15:0] ADDR1R_ ;
wire [16:0] R1R_ ;
wire [17:0] ADDR0R_ ;
wire [17:0] RLN_ ;
wire C0R ;
wire C1R ;
wire G0R ;
wire G1R ;
wire N1156 ;

CLA18 #( .circuit( "async" ) )  ADDR0R (  FRQ[33:16]   ,  RL_[17:0]   ,  R1R_[16]  ,  C0R  ,  G0R  ,  P0R  ,  ADDR0R_[17:0]   ,   { VDD,VSS}    );
KM_REGS18 #( .circuit( "sync" ) )  REG0R (  CLKB  ,  INIT  ,  ADDR0R_[17:0]   ,  RLN_[17:0]   ,  RL_[17:0]   ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  BUF1 (  CLK  ,  CLKB  ,   { VDD,VSS}    );
KM_REGS17 #( .circuit( "sync" ) )  REG1R (  CLKB  ,  INIT  ,   { C1R,ADDR1R_[15],ADDR1R_[14],ADDR1R_[13],ADDR1R_[12],ADDR1R_[11],ADDR1R_[10],ADDR1R_[9],ADDR1R_[8],ADDR1R_[7],ADDR1R_[6],ADDR1R_[5],ADDR1R_[4],ADDR1R_[3],ADDR1R_[2],ADDR1R_[1],ADDR1R_[0]}    ,  R1NR_[16:0]   ,  R1R_[16:0]   ,   { VDD,VSS}    );
CLA16 #( .circuit( "async" ) )  ADDR1R (  FRQ[15:0]   ,  R1R_[15:0]   ,  VSS  ,  C1R  ,  G1R  ,  P1R  ,  ADDR1R_[15:0]   ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV1 (  RL_[16]  ,  QD_[16]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  EXOR (  RL_[17]  ,  RL_[16]  ,  N1156  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV2 (  N1156  ,  QD_[17]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFR_15 (  RL_[15]  ,  QD_[15]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFR_14 (  RL_[14]  ,  QD_[14]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFR_13 (  RL_[13]  ,  QD_[13]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFR_12 (  RL_[12]  ,  QD_[12]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFR_11 (  RL_[11]  ,  QD_[11]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFR_10 (  RL_[10]  ,  QD_[10]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFR_9 (  RL_[9]  ,  QD_[9]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFR_8 (  RL_[8]  ,  QD_[8]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFR_7 (  RL_[7]  ,  QD_[7]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFR_6 (  RL_[6]  ,  QD_[6]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFR_5 (  RL_[5]  ,  QD_[5]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFR_4 (  RL_[4]  ,  QD_[4]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFR_3 (  RL_[3]  ,  QD_[3]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFR_2 (  RL_[2]  ,  QD_[2]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFR_1 (  RL_[1]  ,  QD_[1]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFR_0 (  RL_[0]  ,  QD_[0]  ,   { VDD,VSS}    );
endmodule