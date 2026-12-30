`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_MULT201.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_MULT201.sym

module KM_MULT201
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [19:0] IN,
  input wire INIT,
  input wire CLK,
  output wire [23:0] OUT,
  input wire VDD,VSS
);
wire [23:0] S0_ ;
wire [11:0] RG2_ ;
wire CLK1 ;
wire [23:0] S3_ ;
wire [24:0] CY_ ;
wire [23:0] RG0_ ;
wire [23:0] S1_ ;
wire C0 ;
wire C1 ;
wire C2 ;
wire G0 ;
wire G1 ;
wire G2 ;
wire P0 ;
wire P1 ;
wire P2 ;
wire [24:0] SM_ ;
wire [23:0] RG1_ ;

CLA24 #( .circuit( "async" ) )  CLA0 (   { VSS,IN[19],IN[18],IN[17],IN[16],IN[15],IN[14],IN[13],IN[12],IN[11],IN[10],IN[9],IN[8],IN[7],IN[6],IN[5],IN[4],IN[3],IN[2],IN[1],IN[0],VSS,VSS,VSS}    ,   { VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,IN[19],IN[18],IN[17],IN[16],IN[15],IN[14],IN[13],IN[12],IN[11],IN[10],IN[9],IN[8],IN[7],IN[6],IN[5],IN[4]}    ,  VSS  ,  C0  ,  G0  ,  P0  ,  S0_[23:0]   ,   { VDD,VSS}    );
KM_RG24 #( .circuit( "sync" ) )  REG0 (  S0_[23:0]   ,  INIT  ,  CLK1  ,  RG0_[23:0]   ,   { VDD,VSS}    );
CLA24 #( .circuit( "async" ) )  CLA1 (   { VSS,VSS,IN[19],IN[18],IN[17],IN[16],IN[15],IN[14],IN[13],IN[12],IN[11],IN[10],IN[9],IN[8],IN[7],IN[6],IN[5],IN[4],IN[3],IN[2],IN[1],IN[0],VSS,VSS}    ,   { VSS,VSS,VSS,VSS,VSS,IN[19],IN[18],IN[17],IN[16],IN[15],IN[14],IN[13],IN[12],IN[11],IN[10],IN[9],IN[8],IN[7],IN[6],IN[5],IN[4],IN[3],IN[2],IN[1]}    ,  VSS  ,  C1  ,  G1  ,  P1  ,  S1_[23:0]   ,   { VDD,VSS}    );
KM_RG24 #( .circuit( "sync" ) )  REG1 (  S1_[23:0]   ,  INIT  ,  CLK1  ,  RG1_[23:0]   ,   { VDD,VSS}    );
KM_RG24 #( .circuit( "sync" ) )  REG3 (  S3_[23:0]   ,  INIT  ,  CLK1  ,  OUT[23:0]   ,   { VDD,VSS}    );
CLA24 #( .circuit( "async" ) )  CLA3 (  SM_[23:0]   ,  CY_[23:0]   ,  VSS  ,  C2  ,  G2  ,  P2  ,  S3_[23:0]   ,   { VDD,VSS}    );
KM_RG12 #( .circuit( "subcirc" ) )  REG2 (  IN[19:8]   ,  INIT  ,  CLK1  ,  RG2_[11:0]   ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_0 (  CLK  ,  CLK1  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_1 (  CLK  ,  CLK1  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_2 (  CLK  ,  CLK1  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_3 (  CLK  ,  CLK1  ,   { VDD,VSS}    );
CSA24_A3 #( .circuit( "async" ) )  CSA2 (  RG0_[23:0]   ,  RG1_[23:0]   ,  CY_[24:0]   ,   { VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,VSS,RG2_[11],RG2_[10],RG2_[9],RG2_[8],RG2_[7],RG2_[6],RG2_[5],RG2_[4],RG2_[3],RG2_[2],RG2_[1],RG2_[0]}    ,  SM_[24:0]   ,   { VDD,VSS}    );
endmodule