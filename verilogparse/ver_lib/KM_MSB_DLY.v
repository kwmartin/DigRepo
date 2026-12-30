`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_MSB_DLY.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_MSB_DLY.sym

module KM_MSB_DLY
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire RL17,
  input wire QD17,
  input wire INIT,
  input wire CLK,
  output wire RDLY17,
  output wire QDLY17,
  input wire VDD,VSS
);
wire [13:1] QQN ;
wire CLKB ;
wire [12:1] DQ ;
wire [13:1] QRN ;
wire [12:1] DR ;

DG_DX_4X2 #( .circuit( "sync" ) )  DX_1 (  QD17  ,  INIT  ,  VSS  ,  CLKB  ,  DQ[1]  ,  QQN[1]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_2 (  DQ[1]  ,  INIT  ,  VSS  ,  CLKB  ,  DQ[2]  ,  QQN[2]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_3 (  DQ[2]  ,  INIT  ,  VSS  ,  CLKB  ,  DQ[3]  ,  QQN[3]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_4 (  DQ[3]  ,  INIT  ,  VSS  ,  CLKB  ,  DQ[4]  ,  QQN[4]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_5 (  DQ[4]  ,  INIT  ,  VSS  ,  CLKB  ,  DQ[5]  ,  QQN[5]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_6 (  DQ[5]  ,  INIT  ,  VSS  ,  CLKB  ,  DQ[6]  ,  QQN[6]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_7 (  DQ[6]  ,  INIT  ,  VSS  ,  CLKB  ,  DQ[7]  ,  QQN[7]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_8 (  DQ[7]  ,  INIT  ,  VSS  ,  CLKB  ,  DQ[8]  ,  QQN[8]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_9 (  DQ[8]  ,  INIT  ,  VSS  ,  CLKB  ,  DQ[9]  ,  QQN[9]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_10 (  DQ[9]  ,  INIT  ,  VSS  ,  CLKB  ,  DQ[10]  ,  QQN[10]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_11 (  DQ[10]  ,  INIT  ,  VSS  ,  CLKB  ,  DQ[11]  ,  QQN[11]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_12 (  DQ[11]  ,  INIT  ,  VSS  ,  CLKB  ,  DQ[12]  ,  QQN[12]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_13 (  DQ[12]  ,  INIT  ,  VSS  ,  CLKB  ,  QDLY17  ,  QQN[13]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_2_1 (  RL17  ,  INIT  ,  VSS  ,  CLKB  ,  DR[1]  ,  QRN[1]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_2_2 (  DR[1]  ,  INIT  ,  VSS  ,  CLKB  ,  DR[2]  ,  QRN[2]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_2_3 (  DR[2]  ,  INIT  ,  VSS  ,  CLKB  ,  DR[3]  ,  QRN[3]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_2_4 (  DR[3]  ,  INIT  ,  VSS  ,  CLKB  ,  DR[4]  ,  QRN[4]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_2_5 (  DR[4]  ,  INIT  ,  VSS  ,  CLKB  ,  DR[5]  ,  QRN[5]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_2_6 (  DR[5]  ,  INIT  ,  VSS  ,  CLKB  ,  DR[6]  ,  QRN[6]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_2_7 (  DR[6]  ,  INIT  ,  VSS  ,  CLKB  ,  DR[7]  ,  QRN[7]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_2_8 (  DR[7]  ,  INIT  ,  VSS  ,  CLKB  ,  DR[8]  ,  QRN[8]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_2_9 (  DR[8]  ,  INIT  ,  VSS  ,  CLKB  ,  DR[9]  ,  QRN[9]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_2_10 (  DR[9]  ,  INIT  ,  VSS  ,  CLKB  ,  DR[10]  ,  QRN[10]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_2_11 (  DR[10]  ,  INIT  ,  VSS  ,  CLKB  ,  DR[11]  ,  QRN[11]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_2_12 (  DR[11]  ,  INIT  ,  VSS  ,  CLKB  ,  DR[12]  ,  QRN[12]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_2_13 (  DR[12]  ,  INIT  ,  VSS  ,  CLKB  ,  RDLY17  ,  QRN[13]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_0 (  CLK  ,  CLKB  ,   { VDD,VSS}    );
endmodule