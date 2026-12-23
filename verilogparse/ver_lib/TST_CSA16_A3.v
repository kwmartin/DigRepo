`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_CSA16_A3.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sym/TST_CSA16_A3.sym

module TST_CSA16_A3
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [15:0] A,
  input wire [15:0] B,
  input wire [15:0] C,
  input wire CLK,
  output wire [23:0] DATA_0,
  output wire [23:0] DATA_1,
  input wire VDD,VSS
);
wire [16:0] CRY ;
wire Z ;
wire [16:0] SUM ;

CSA16_A3 #( .circuit( "async" ) )  DUT (  A[15:0]   ,  B[15:0]   ,  C[15:0]   ,  SUM[16:0]   ,  CRY[16:0]   ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_Z (  Z  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CSA16_A3_0.dat" ), .circuit( "sync" ) )  BS24_0 (   { Z,Z,Z,Z,Z,Z,Z,SUM[16],SUM[15],SUM[14],SUM[13],SUM[12],SUM[11],SUM[10],SUM[9],SUM[8],SUM[7],SUM[6],SUM[5],SUM[4],SUM[3],SUM[2],SUM[1],SUM[0]}    ,  DATA_0[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CSA16_A3_1.dat" ), .circuit( "sync" ) )  BS24_1 (   { Z,Z,Z,Z,Z,Z,Z,CRY[16],CRY[15],CRY[14],CRY[13],CRY[12],CRY[11],CRY[10],CRY[9],CRY[8],CRY[7],CRY[6],CRY[5],CRY[4],CRY[3],CRY[2],CRY[1],CRY[0]}    ,  DATA_1[23:0]   ,  CLK  ,   { VDD,VSS}    );
endmodule