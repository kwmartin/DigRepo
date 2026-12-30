`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_SIN_GEN.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_SIN_GEN.sym

module KM_SIN_GEN
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [19:0] CS,
  input wire [19:0] SN,
  input wire [3:0] BTSA,
  input wire [3:0] BTSB,
  input wire INIT,
  input wire [1:4] CLK,
  output wire [23:0] RL,
  output wire [23:0] QD,
  input wire VDD,VSS
);
wire [23:0] QDA ;
wire [23:0] RLA ;
wire [3:0] BTSB_DLY ;

KM_DLYRG4 #( .circuit( "sync" ) )  DLY_BTSB (  BTSB[3:0]   ,  INIT  ,  CLK[1]  ,  BTSB_DLY[3:0]   ,   { VDD,VSS}    );
KM_QDB #( .circuit( "subcirc" ) )  QDB (  RLA[23:0]   ,  QDA[23:0]   ,  BTSB_DLY[3:0]   ,  INIT  ,  CLK[1:4]   ,  QD[23:0]   ,   { VDD,VSS}    );
KM_QDA #( .circuit( "subcirc" ) )  XQDA (  CS[19:0]   ,  SN[19:0]   ,  BTSA[3:0]   ,  INIT  ,  CLK[1:4]   ,  QDA[23:0]   ,   { VDD,VSS}    );
KM_RLB #( .circuit( "subcirc" ) )  RLB (  RLA[23:0]   ,  QDA[23:0]   ,  BTSB_DLY[3:0]   ,  INIT  ,  CLK[1:4]   ,  RL[23:0]   ,   { VDD,VSS}    );
KM_RLA #( .circuit( "subcirc" ) )  XRLA (  CS[19:0]   ,  SN[19:0]   ,  BTSA[3:0]   ,  INIT  ,  CLK[1:4]   ,  RLA[23:0]   ,   { VDD,VSS}    );
endmodule