`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_CMPLX_RSNTR5.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sym/TST_CMPLX_RSNTR5.sym

module TST_CMPLX_RSNTR5
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [19:0] RCOEF,
  input wire [19:0] QCOEF,
  input wire [7:0] RFRAC,
  input wire [7:0] QFRAC,
  input wire [19:0] XR0,
  input wire [19:0] XQ0,
  input wire INITK,
  input wire INIT,
  input wire CLK,
  output wire [23:0] DATA_0,
  output wire [23:0] DATA_1,
  input wire VDD,VSS
);
wire [19:0] XQ ;
wire Z ;
wire [19:0] XR ;

CMPLX_RSNTR2 #( .circuit( "sync" ) )  DUT (  RCOEF[19:0]   ,  QCOEF[19:0]   ,  RFRAC[7:0]   ,  QFRAC[7:0]   ,  XR0[19:0]   ,  XQ0[19:0]   ,  INITK  ,  INIT  ,  CLK  ,  XR[19:0]   ,  XQ[19:0]   ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_Z (  Z  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CMPLX_RSNTR5_0.dat" ), .circuit( "sync" ) )  BS24_0 (   { XR[19],XR[19],XR[19],XR[19],XR[19],XR[18],XR[17],XR[16],XR[15],XR[14],XR[13],XR[12],XR[11],XR[10],XR[9],XR[8],XR[7],XR[6],XR[5],XR[4],XR[3],XR[2],XR[1],XR[0]}    ,  DATA_0[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_CMPLX_RSNTR5_1.dat" ), .circuit( "sync" ) )  BS24_1 (   { XQ[19],XQ[19],XQ[19],XQ[19],XQ[19],XQ[18],XQ[17],XQ[16],XQ[15],XQ[14],XQ[13],XQ[12],XQ[11],XQ[10],XQ[9],XQ[8],XQ[7],XQ[6],XQ[5],XQ[4],XQ[3],XQ[2],XQ[1],XQ[0]}    ,  DATA_1[23:0]   ,  CLK  ,   { VDD,VSS}    );
endmodule