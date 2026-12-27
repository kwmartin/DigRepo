`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_LDI_CORR.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sym/TST_LDI_CORR.sym

module TST_LDI_CORR
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [23:0] XE,
  input wire [23:0] XS,
  input wire [3:0] CNT,
  input wire INIT,
  input wire CLK,
  output wire [23:0] DATA_0,
  output wire [23:0] DATA_1,
  input wire VDD,VSS
);
wire [11:0] MEAN ;
wire [23:0] ACCH ;
wire Z ;

LDI_CORR #( .circuit( "sync" ) )  DUT (  XE[23:0]   ,  XS[23:0]   ,  CNT[3:0]   ,  INIT  ,  CLK  ,  ACCH[23:0]   ,  MEAN[11:0]   ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_Z (  Z  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_LDI_CORR_0.dat" ), .circuit( "sync" ) )  BS24_0 (  ACCH[23:0]   ,  DATA_0[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_LDI_CORR_1.dat" ), .circuit( "sync" ) )  BS24_1 (   { Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,MEAN[11],MEAN[10],MEAN[9],MEAN[8],MEAN[7],MEAN[6],MEAN[5],MEAN[4],MEAN[3],MEAN[2],MEAN[1],MEAN[0]}    ,  DATA_1[23:0]   ,  CLK  ,   { VDD,VSS}    );
endmodule