`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/LDI_ADAPT1.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/LDI_ADAPT1.sym

module LDI_ADAPT1
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [23:0] XIN,
  input wire [2:0] MU,
  input wire [23:0] K_ST,
  input wire INITK,
  input wire INIT,
  input wire CLK,
  output wire [23:0] XFB,
  output wire [23:0] XE,
  output wire [23:0] XS,
  output wire [19:0] KCOEF,
  input wire VDD,VSS
);
wire CLKB ;
wire INITB ;
wire UPD ;
wire CO ;
wire [11:0] MEAN ;
wire [3:0] CD ;
wire [23:0] ACCH ;
wire Z ;
wire [3:0] CU ;
wire [3:0] CNT ;

DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_0 (  CLK  ,  CLKB  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_I (  INIT  ,  INITB  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_0 (  Z  ,   { VDD,VSS}    );
KM_DVDR4 #( .circuit( "sync" ) )  CNTR (  INITB  ,  CLKB  ,  CD[3:0]   ,  CU[3:0]   ,  CO  ,   { VDD,VSS}    );
DG_BUF8_1X1 #( .circuit( "async" ) )  BUFC_3 (  CU[3]  ,  CNT[3]  ,   { VDD,VSS}    );
DG_BUF8_1X1 #( .circuit( "async" ) )  BUFC_2 (  CU[2]  ,  CNT[2]  ,   { VDD,VSS}    );
DG_BUF8_1X1 #( .circuit( "async" ) )  BUFC_1 (  CU[1]  ,  CNT[1]  ,   { VDD,VSS}    );
DG_BUF8_1X1 #( .circuit( "async" ) )  BUFC_0 (  CU[0]  ,  CNT[0]  ,   { VDD,VSS}    );
LDI_CORR #( .circuit( "sync" ) )  CORR (  XE[23:0]   ,  XS[23:0]   ,  CNT[3:0]   ,  INITB  ,  CLKB  ,  ACCH[23:0]   ,  MEAN[11:0]   ,   { VDD,VSS}    );
LDI_UPDT #( .circuit( "sync" ) )  UPDT (  ACCH[23:0]   ,  MEAN[11:0]   ,  CNT[3:0]   ,  MU[2:0]   ,  K_ST[23:0]   ,  INITB  ,  CLKB  ,  KCOEF[19:0]   ,  UPD  ,   { VDD,VSS}    );
LDI_RSNTR6 #( .circuit( "sync" ) )  RSN (  XIN[23:0]   ,  KCOEF[19:0]   ,   { Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z}    ,   { Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z}    ,  UPD  ,  INITK  ,  INITB  ,  CLKB  ,  XFB[23:0]   ,  XE[23:0]   ,  XS[23:0]   ,   { VDD,VSS}    );
endmodule