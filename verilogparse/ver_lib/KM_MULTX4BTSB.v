`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_MULTX4BTSB.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_MULTX4BTSB.sym

module KM_MULTX4BTSB
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [23:0] IN,
  input wire [3:0] K,
  input wire INIT,
  input wire CLK,
  output wire [23:0] OUT,
  input wire VDD,VSS
);
wire [23:0] S2_ ;
wire [23:0] S0_ ;
wire CLK1 ;
wire CLK2 ;
wire [23:0] RG0_ ;
wire [23:0] N2_ ;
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
wire [23:0] N0_ ;
wire [23:0] N3_ ;
wire [23:0] N1_ ;
wire [23:0] RG1_ ;

KM_INGAT #( .circuit( "async" ) )  GT0 (   { VSS,VSS,VSS,VSS,IN[23],IN[22],IN[21],IN[20],IN[19],IN[18],IN[17],IN[16],IN[15],IN[14],IN[13],IN[12],IN[11],IN[10],IN[9],IN[8],IN[7],IN[6],IN[5],IN[4]}    ,  K[0]  ,  N0_[23:0]   ,   { VDD,VSS}    );
CLA24 #( .circuit( "async" ) )  CLA0 (  N0_[23:0]   ,  N1_[23:0]   ,  VSS  ,  C0  ,  G0  ,  P0  ,  S0_[23:0]   ,   { VDD,VSS}    );
KM_RG24 #( .circuit( "sync" ) )  REG0 (  S0_[23:0]   ,  INIT  ,  CLK2  ,  RG0_[23:0]   ,   { VDD,VSS}    );
KM_INGAT #( .circuit( "async" ) )  GT1 (   { VSS,VSS,VSS,IN[23],IN[22],IN[21],IN[20],IN[19],IN[18],IN[17],IN[16],IN[15],IN[14],IN[13],IN[12],IN[11],IN[10],IN[9],IN[8],IN[7],IN[6],IN[5],IN[4],IN[3]}    ,  K[1]  ,  N1_[23:0]   ,   { VDD,VSS}    );
KM_INGAT #( .circuit( "async" ) )  GT3 (   { VSS,IN[23],IN[22],IN[21],IN[20],IN[19],IN[18],IN[17],IN[16],IN[15],IN[14],IN[13],IN[12],IN[11],IN[10],IN[9],IN[8],IN[7],IN[6],IN[5],IN[4],IN[3],IN[2],IN[1]}    ,  K[3]  ,  N3_[23:0]   ,   { VDD,VSS}    );
CLA24 #( .circuit( "async" ) )  CLA1 (  N2_[23:0]   ,  N3_[23:0]   ,  VSS  ,  C1  ,  G1  ,  P1  ,  S1_[23:0]   ,   { VDD,VSS}    );
KM_INGAT #( .circuit( "async" ) )  GT2 (   { VSS,VSS,IN[23],IN[22],IN[21],IN[20],IN[19],IN[18],IN[17],IN[16],IN[15],IN[14],IN[13],IN[12],IN[11],IN[10],IN[9],IN[8],IN[7],IN[6],IN[5],IN[4],IN[3],IN[2]}    ,  K[2]  ,  N2_[23:0]   ,   { VDD,VSS}    );
KM_RG24 #( .circuit( "sync" ) )  REG1 (  S1_[23:0]   ,  INIT  ,  CLK2  ,  RG1_[23:0]   ,   { VDD,VSS}    );
CLA24 #( .circuit( "async" ) )  CLA2 (  RG0_[23:0]   ,  RG1_[23:0]   ,  VSS  ,  C2  ,  G2  ,  P2  ,  S2_[23:0]   ,   { VDD,VSS}    );
KM_RG24 #( .circuit( "sync" ) )  REG2 (   { VSS,VSS,VSS,S2_[23],S2_[22],S2_[21],S2_[20],S2_[19],S2_[18],S2_[17],S2_[16],S2_[15],S2_[14],S2_[13],S2_[12],S2_[11],S2_[10],S2_[9],S2_[8],S2_[7],S2_[6],S2_[5],S2_[4],S2_[3]}    ,  INIT  ,  CLK1  ,  OUT[23:0]   ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_0 (  CLK1  ,  CLK2  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_1 (  CLK1  ,  CLK2  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_2 (  CLK  ,  CLK1  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_3 (  CLK  ,  CLK1  ,   { VDD,VSS}    );
endmodule