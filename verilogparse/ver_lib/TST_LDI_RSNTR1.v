`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_LDI_RSNTR1.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sym/TST_LDI_RSNTR1.sym

module TST_LDI_RSNTR1
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [19:0] KCOEF,
  input wire [19:0] O0_ST,
  input wire [19:0] O1_ST,
  input wire INITK,
  input wire INIT,
  input wire CLK,
  output wire [23:0] DATA_0,
  output wire [23:0] DATA_1,
  input wire VDD,VSS
);
wire [19:0] O0_ ;
wire [19:0] O1_ ;
wire Z ;

LDI_RSNTR1 #( .circuit( "sync" ) )  DUT (  KCOEF[19:0]   ,  O0_ST[19:0]   ,  O1_ST[19:0]   ,  INITK  ,  INIT  ,  CLK  ,  O0_[19:0]   ,  O1_[19:0]   ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_Z (  Z  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_LDI_RSNTR1_0.dat" ), .circuit( "sync" ) )  BS24_0 (   { O0_[19],O0_[19],O0_[19],O0_[19],O0_[19],O0_[18],O0_[17],O0_[16],O0_[15],O0_[14],O0_[13],O0_[12],O0_[11],O0_[10],O0_[9],O0_[8],O0_[7],O0_[6],O0_[5],O0_[4],O0_[3],O0_[2],O0_[1],O0_[0]}    ,  DATA_0[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_LDI_RSNTR1_1.dat" ), .circuit( "sync" ) )  BS24_1 (   { O1_[19],O1_[19],O1_[19],O1_[19],O1_[19],O1_[18],O1_[17],O1_[16],O1_[15],O1_[14],O1_[13],O1_[12],O1_[11],O1_[10],O1_[9],O1_[8],O1_[7],O1_[6],O1_[5],O1_[4],O1_[3],O1_[2],O1_[1],O1_[0]}    ,  DATA_1[23:0]   ,  CLK  ,   { VDD,VSS}    );
endmodule