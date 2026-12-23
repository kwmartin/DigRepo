`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_CSA28_A2S1E.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sym/TST_CSA28_A2S1E.sym

module TST_CSA28_A2S1E
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [27:0] A,
  input wire [27:0] B,
  input wire [27:0] C,
  input wire ENBL,
  input wire CLK,
  output wire [23:0] DATA_0,
  output wire [23:0] DATA_1,
  output wire [23:0] DATA_2,
  output wire [23:0] DATA_3,
  input wire VDD,VSS
);
wire [28:0] CRY ;
wire Z ;
wire [28:0] SUM ;

CSA28_A2S1E #( .circuit( "async" ) )  DUT (  A[27:0]   ,  B[27:0]   ,  C[27:0]   ,  ENBL  ,  SUM[28:0]   ,  CRY[28:0]   ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_Z (  Z  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CSA28_A2S1E_0.dat" ), .circuit( "sync" ) )  BS24_0 (  SUM[23:0]   ,  DATA_0[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CSA28_A2S1E_1.dat" ), .circuit( "sync" ) )  BS24_1 (   { Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,SUM[28],SUM[27],SUM[26],SUM[25],SUM[24]}    ,  DATA_1[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CSA28_A2S1E_2.dat" ), .circuit( "sync" ) )  BS24_2 (  CRY[23:0]   ,  DATA_2[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CSA28_A2S1E_3.dat" ), .circuit( "sync" ) )  BS24_3 (   { Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,CRY[28],CRY[27],CRY[26],CRY[25],CRY[24]}    ,  DATA_3[23:0]   ,  CLK  ,   { VDD,VSS}    );
endmodule