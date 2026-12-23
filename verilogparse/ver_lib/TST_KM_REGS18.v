`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_KM_REGS18.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sym/TST_KM_REGS18.sym

module TST_KM_REGS18
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [17:0] IN_,
  input wire INIT,
  input wire CLK,
  output wire [23:0] DATA_0,
  output wire [23:0] DATA_1,
  input wire VDD,VSS
);
wire [17:0] QP ;
wire [17:0] QN ;
wire Z ;

KM_REGS18 #( .circuit( "sync" ) )  DUT (  CLK  ,  INIT  ,  IN_[17:0]   ,  QN[17:0]   ,  QP[17:0]   ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_Z (  Z  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_KM_REGS18_0.dat" ), .circuit( "sync" ) )  BS24_0 (   { Z,Z,Z,Z,Z,Z,QN[17],QN[16],QN[15],QN[14],QN[13],QN[12],QN[11],QN[10],QN[9],QN[8],QN[7],QN[6],QN[5],QN[4],QN[3],QN[2],QN[1],QN[0]}    ,  DATA_0[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_KM_REGS18_1.dat" ), .circuit( "sync" ) )  BS24_1 (   { Z,Z,Z,Z,Z,Z,QP[17],QP[16],QP[15],QP[14],QP[13],QP[12],QP[11],QP[10],QP[9],QP[8],QP[7],QP[6],QP[5],QP[4],QP[3],QP[2],QP[1],QP[0]}    ,  DATA_1[23:0]   ,  CLK  ,   { VDD,VSS}    );
endmodule