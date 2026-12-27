`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_LDI_UPDT.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sym/TST_LDI_UPDT.sym

module TST_LDI_UPDT
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [23:0] ACCH,
  input wire [11:0] MEAN,
  input wire [3:0] CNT,
  input wire [2:0] MU,
  input wire [23:0] K_ST,
  input wire INIT,
  input wire CLK,
  output wire [23:0] DATA_0,
  output wire [23:0] DATA_1,
  input wire VDD,VSS
);
wire [19:0] KCOEF ;
wire UPD ;
wire Z ;

LDI_UPDT #( .circuit( "sync" ) )  DUT (  ACCH[23:0]   ,  MEAN[11:0]   ,  CNT[3:0]   ,  MU[2:0]   ,  K_ST[23:0]   ,  INIT  ,  CLK  ,  KCOEF[19:0]   ,  UPD  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_Z (  Z  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_LDI_UPDT_0.dat" ), .circuit( "sync" ) )  BS24_0 (   { Z,Z,Z,Z,KCOEF[19],KCOEF[18],KCOEF[17],KCOEF[16],KCOEF[15],KCOEF[14],KCOEF[13],KCOEF[12],KCOEF[11],KCOEF[10],KCOEF[9],KCOEF[8],KCOEF[7],KCOEF[6],KCOEF[5],KCOEF[4],KCOEF[3],KCOEF[2],KCOEF[1],KCOEF[0]}    ,  DATA_0[23:0]   ,  CLK  ,   { VDD,VSS}    );
OUT_BUS24 #( .FILENAME( "TST_LDI_UPDT_1.dat" ), .circuit( "sync" ) )  BS24_1 (   { Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,UPD}    ,  DATA_1[23:0]   ,  CLK  ,   { VDD,VSS}    );
endmodule