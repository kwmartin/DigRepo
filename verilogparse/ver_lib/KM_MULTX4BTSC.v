`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_MULTX4BTSC.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_MULTX4BTSC.sym

module KM_MULTX4BTSC
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [19:0] IN,
  input wire [3:0] K,
  input wire INIT,
  input wire CLK,
  output wire [23:0] OUT,
  input wire VDD,VSS
);
wire [24:0] SM0_ ;
wire CLK1 ;
wire [23:0] N2_ ;
wire [23:0] S1_ ;
wire C1 ;
wire G1 ;
wire [24:0] CR1_ ;
wire P1 ;
wire [24:0] SM1_ ;
wire [23:0] N0_ ;
wire [23:0] N3_ ;
wire [23:0] N1_ ;
wire [24:0] CR0_ ;

KM_INGAT #( .circuit( "async" ) )  GT0 (   { VSS,VSS,VSS,VSS,IN[19],IN[18],IN[17],IN[16],IN[15],IN[14],IN[13],IN[12],IN[11],IN[10],IN[9],IN[8],IN[7],IN[6],IN[5],IN[4],IN[3],IN[2],IN[1],IN[0]}    ,  K[0]  ,  N0_[23:0]   ,   { VDD,VSS}    );
KM_INGAT #( .circuit( "async" ) )  GT1 (   { VSS,VSS,VSS,IN[19],IN[18],IN[17],IN[16],IN[15],IN[14],IN[13],IN[12],IN[11],IN[10],IN[9],IN[8],IN[7],IN[6],IN[5],IN[4],IN[3],IN[2],IN[1],IN[0],VSS}    ,  K[1]  ,  N1_[23:0]   ,   { VDD,VSS}    );
KM_INGAT #( .circuit( "async" ) )  GT3 (   { VSS,IN[19],IN[18],IN[17],IN[16],IN[15],IN[14],IN[13],IN[12],IN[11],IN[10],IN[9],IN[8],IN[7],IN[6],IN[5],IN[4],IN[3],IN[2],IN[1],IN[0],VSS,VSS,VSS}    ,  K[3]  ,  N3_[23:0]   ,   { VDD,VSS}    );
KM_INGAT #( .circuit( "async" ) )  GT2 (   { VSS,VSS,IN[19],IN[18],IN[17],IN[16],IN[15],IN[14],IN[13],IN[12],IN[11],IN[10],IN[9],IN[8],IN[7],IN[6],IN[5],IN[4],IN[3],IN[2],IN[1],IN[0],VSS,VSS}    ,  K[2]  ,  N2_[23:0]   ,   { VDD,VSS}    );
CLA24 #( .circuit( "async" ) )  CGP1 (  SM1_[23:0]   ,  CR1_[23:0]   ,  VSS  ,  C1  ,  G1  ,  P1  ,  S1_[23:0]   ,   { VDD,VSS}    );
KM_RG24 #( .circuit( "sync" ) )  REG2 (  S1_[23:0]   ,  INIT  ,  CLK1  ,  OUT[23:0]   ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_0 (  CLK  ,  CLK1  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_1 (  CLK  ,  CLK1  ,   { VDD,VSS}    );
CSA24_A3 #( .circuit( "async" ) )  CSADDR0 (  N0_[23:0]   ,  N1_[23:0]   ,  CR0_[24:0]   ,  N2_[23:0]   ,  SM0_[24:0]   ,   { VDD,VSS}    );
CSA24_A3 #( .circuit( "async" ) )  CSADDR1 (  SM0_[23:0]   ,  CR0_[23:0]   ,  CR1_[24:0]   ,  N3_[23:0]   ,  SM1_[24:0]   ,   { VDD,VSS}    );
endmodule