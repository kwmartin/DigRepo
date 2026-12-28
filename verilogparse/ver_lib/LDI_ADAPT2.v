`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/LDI_ADAPT2.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/LDI_ADAPT2.sym

module LDI_ADAPT2
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [23:0] XIN,
  input wire [2:0] MU1,
  input wire [2:0] MU2,
  input wire [23:0] K_ST1,
  input wire [23:0] K_ST2,
  input wire [1:0] RULE,
  input wire INITK,
  input wire INIT,
  input wire CLK,
  output wire [23:0] XFB1,
  output wire [23:0] XFB2,
  output wire [23:0] XE,
  output wire [23:0] XS1,
  output wire [23:0] XS2,
  output wire [19:0] K1,
  output wire [19:0] K2,
  output wire GO,
  input wire VDD,VSS
);
wire [2:0] CLKB ;
wire [27:0] CF2 ;
wire [23:0] XEN ;
wire [27:0] CF1 ;
wire [23:0] ACCH1 ;
wire CO ;
wire [11:0] MEAN1 ;
wire [23:0] ACCH2 ;
wire [27:0] SF2 ;
wire [3:0] CD ;
wire [2:0] INITB ;
wire Z ;
wire [27:0] SF1 ;
wire UPD1 ;
wire UPD2 ;
wire [2:0] MUG ;
wire [3:0] CU ;
wire [27:0] XES ;
wire [11:0] MEAN2 ;
wire [2:0] MUA ;
wire [3:0] CNT ;

DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_0_2 (  CLK  ,  CLKB[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_0_1 (  CLK  ,  CLKB[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_0_0 (  CLK  ,  CLKB[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_I_2 (  INIT  ,  INITB[2]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_I_1 (  INIT  ,  INITB[1]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_I_0 (  INIT  ,  INITB[0]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_0 (  Z  ,   { VDD,VSS}    );
KM_DVDR4 #( .circuit( "sync" ) )  CNTR (  INITB[0]  ,  CLKB[0]  ,  CD[3:0]   ,  CU[3:0]   ,  CO  ,   { VDD,VSS}    );
DG_BUF8_1X1 #( .circuit( "async" ) )  BUFC_2 (  CU[2]  ,  CNT[2]  ,   { VDD,VSS}    );
DG_BUF8_1X1 #( .circuit( "async" ) )  BUFC_1 (  CU[1]  ,  CNT[1]  ,   { VDD,VSS}    );
DG_BUF8_1X1 #( .circuit( "async" ) )  BUFC_0 (  CU[0]  ,  CNT[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUFC3 (  CU[3]  ,  CNT[3]  ,   { VDD,VSS}    );
LDI_CTL2 #( .circuit( "sync" ) )  CTL (  K1[19:0]   ,  K2[19:0]   ,  CNT[3:0]   ,  RULE[1:0]   ,  INITB[0]  ,  CLKB[0]  ,  GO  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  ANDM_2 (  MU2[2]  ,  GO  ,  MUA[2]  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  ANDM_1 (  MU2[1]  ,  GO  ,  MUA[1]  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  ANDM_0 (  MU2[0]  ,  GO  ,  MUA[0]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFM_2 (  MUA[2]  ,  MUG[2]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFM_1 (  MUA[1]  ,  MUG[1]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUFM_0 (  MUA[0]  ,  MUG[0]  ,   { VDD,VSS}    );
LDI_CORR #( .circuit( "sync" ) )  CORR1 (  XE[23:0]   ,  XS1[23:0]   ,  CNT[3:0]   ,  INITB[1]  ,  CLKB[1]  ,  ACCH1[23:0]   ,  MEAN1[11:0]   ,   { VDD,VSS}    );
LDI_UPDT #( .circuit( "sync" ) )  UPDT1 (  ACCH1[23:0]   ,  MEAN1[11:0]   ,  CNT[3:0]   ,  MU1[2:0]   ,  K_ST1[23:0]   ,  INITB[1]  ,  CLKB[1]  ,  K1[19:0]   ,  UPD1  ,   { VDD,VSS}    );
LDI_RSNTR7 #( .circuit( "sync" ) )  RSN1 (  XES[27:0]   ,  K1[19:0]   ,   { Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z}    ,   { Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z}    ,  UPD1  ,  INITK  ,  INITB[1]  ,  CLKB[1]  ,  XFB1[23:0]   ,  XS1[23:0]   ,  SF1[27:0]   ,  CF1[27:0]   ,   { VDD,VSS}    );
LDI_CORR #( .circuit( "sync" ) )  CORR2 (  XE[23:0]   ,  XS2[23:0]   ,  CNT[3:0]   ,  INITB[2]  ,  CLKB[2]  ,  ACCH2[23:0]   ,  MEAN2[11:0]   ,   { VDD,VSS}    );
LDI_UPDT #( .circuit( "sync" ) )  UPDT2 (  ACCH2[23:0]   ,  MEAN2[11:0]   ,  CNT[3:0]   ,  MUG[2:0]   ,  K_ST2[23:0]   ,  INITB[2]  ,  CLKB[2]  ,  K2[19:0]   ,  UPD2  ,   { VDD,VSS}    );
LDI_RSNTR7 #( .circuit( "sync" ) )  RSN2 (  XES[27:0]   ,  K2[19:0]   ,   { Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z}    ,   { Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z}    ,  UPD2  ,  INITK  ,  INITB[2]  ,  CLKB[2]  ,  XFB2[23:0]   ,  XS2[23:0]   ,  SF2[27:0]   ,  CF2[27:0]   ,   { VDD,VSS}    );
LDI_ERR2 #( .circuit( "comb" ) )  ERR (  XIN[23:0]   ,  SF1[27:0]   ,  CF1[27:0]   ,  SF2[27:0]   ,  CF2[27:0]   ,  XES[27:0]   ,   { VDD,VSS}    );
KM_REGS24 #( .circuit( "sync" ) )  RE (  CLKB[0]  ,  INITB[0]  ,  XES[27:4]   ,  XEN[23:0]   ,  XE[23:0]   ,   { Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z,Z}    ,   { VDD,VSS}    );
endmodule