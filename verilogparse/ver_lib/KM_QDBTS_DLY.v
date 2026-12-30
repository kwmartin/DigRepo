`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_QDBTS_DLY.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_QDBTS_DLY.sym

module KM_QDBTS_DLY
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [17:16] BTS,
  input wire INIT,
  input wire CLK,
  output wire [17:16] BDLY,
  input wire VDD,VSS
);
wire [14:1] QQN ;
wire CLKB ;
wire [13:1] DA ;
wire [14:1] QRN ;
wire [13:1] DB ;

DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_0 (  CLK  ,  CLKB  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_0 (  BTS[16]  ,  INIT  ,  VSS  ,  CLKB  ,  DB[1]  ,  QQN[1]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_1 (  DB[1]  ,  INIT  ,  VSS  ,  CLKB  ,  DB[2]  ,  QQN[2]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_2 (  DB[2]  ,  INIT  ,  VSS  ,  CLKB  ,  DB[3]  ,  QQN[3]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_3 (  DB[3]  ,  INIT  ,  VSS  ,  CLKB  ,  DB[4]  ,  QQN[4]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_4 (  DB[4]  ,  INIT  ,  VSS  ,  CLKB  ,  DB[5]  ,  QQN[5]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_5 (  DB[5]  ,  INIT  ,  VSS  ,  CLKB  ,  DB[6]  ,  QQN[6]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_6 (  DB[6]  ,  INIT  ,  VSS  ,  CLKB  ,  DB[7]  ,  QQN[7]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_7 (  DB[7]  ,  INIT  ,  VSS  ,  CLKB  ,  DB[8]  ,  QQN[8]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_8 (  DB[8]  ,  INIT  ,  VSS  ,  CLKB  ,  DB[9]  ,  QQN[9]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_9 (  DB[9]  ,  INIT  ,  VSS  ,  CLKB  ,  DB[10]  ,  QQN[10]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_10 (  DB[10]  ,  INIT  ,  VSS  ,  CLKB  ,  DB[11]  ,  QQN[11]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_11 (  DB[11]  ,  INIT  ,  VSS  ,  CLKB  ,  DB[12]  ,  QQN[12]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_12 (  DB[12]  ,  INIT  ,  VSS  ,  CLKB  ,  DB[13]  ,  QQN[13]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_13 (  DB[13]  ,  INIT  ,  VSS  ,  CLKB  ,  BDLY[16]  ,  QQN[14]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_14 (  BTS[17]  ,  INIT  ,  VSS  ,  CLKB  ,  DA[1]  ,  QRN[1]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_15 (  DA[1]  ,  INIT  ,  VSS  ,  CLKB  ,  DA[2]  ,  QRN[2]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_16 (  DA[2]  ,  INIT  ,  VSS  ,  CLKB  ,  DA[3]  ,  QRN[3]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_17 (  DA[3]  ,  INIT  ,  VSS  ,  CLKB  ,  DA[4]  ,  QRN[4]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_18 (  DA[4]  ,  INIT  ,  VSS  ,  CLKB  ,  DA[5]  ,  QRN[5]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_19 (  DA[5]  ,  INIT  ,  VSS  ,  CLKB  ,  DA[6]  ,  QRN[6]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_20 (  DA[6]  ,  INIT  ,  VSS  ,  CLKB  ,  DA[7]  ,  QRN[7]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_21 (  DA[7]  ,  INIT  ,  VSS  ,  CLKB  ,  DA[8]  ,  QRN[8]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_22 (  DA[8]  ,  INIT  ,  VSS  ,  CLKB  ,  DA[9]  ,  QRN[9]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_23 (  DA[9]  ,  INIT  ,  VSS  ,  CLKB  ,  DA[10]  ,  QRN[10]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_24 (  DA[10]  ,  INIT  ,  VSS  ,  CLKB  ,  DA[11]  ,  QRN[11]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_25 (  DA[11]  ,  INIT  ,  VSS  ,  CLKB  ,  DA[12]  ,  QRN[12]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_26 (  DA[12]  ,  INIT  ,  VSS  ,  CLKB  ,  DA[13]  ,  QRN[13]  ,   { VDD,VSS}    );
DG_DX_4X2 #( .circuit( "sync" ) )  DX_27 (  DA[13]  ,  INIT  ,  VSS  ,  CLKB  ,  BDLY[17]  ,  QRN[14]  ,   { VDD,VSS}    );
endmodule