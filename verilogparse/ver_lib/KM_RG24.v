`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_RG24.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_RG24.sym

module KM_RG24
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [23:0] D,
  input wire INIT,
  input wire CLK,
  output wire [23:0] QP,
  input wire VDD,VSS
);
wire CLKB ;
wire INITB ;

DG_RG_3X1 #( .circuit( "sync" ) )  RG_23 (  D[23]  ,  INITB  ,  CLKB  ,  QP[23]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_22 (  D[22]  ,  INITB  ,  CLKB  ,  QP[22]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_21 (  D[21]  ,  INITB  ,  CLKB  ,  QP[21]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_20 (  D[20]  ,  INITB  ,  CLKB  ,  QP[20]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_19 (  D[19]  ,  INITB  ,  CLKB  ,  QP[19]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_18 (  D[18]  ,  INITB  ,  CLKB  ,  QP[18]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_17 (  D[17]  ,  INITB  ,  CLKB  ,  QP[17]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_16 (  D[16]  ,  INITB  ,  CLKB  ,  QP[16]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_15 (  D[15]  ,  INITB  ,  CLKB  ,  QP[15]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_14 (  D[14]  ,  INITB  ,  CLKB  ,  QP[14]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_13 (  D[13]  ,  INITB  ,  CLKB  ,  QP[13]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_12 (  D[12]  ,  INITB  ,  CLKB  ,  QP[12]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_11 (  D[11]  ,  INITB  ,  CLKB  ,  QP[11]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_10 (  D[10]  ,  INITB  ,  CLKB  ,  QP[10]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_9 (  D[9]  ,  INITB  ,  CLKB  ,  QP[9]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_8 (  D[8]  ,  INITB  ,  CLKB  ,  QP[8]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_7 (  D[7]  ,  INITB  ,  CLKB  ,  QP[7]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_6 (  D[6]  ,  INITB  ,  CLKB  ,  QP[6]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_5 (  D[5]  ,  INITB  ,  CLKB  ,  QP[5]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_4 (  D[4]  ,  INITB  ,  CLKB  ,  QP[4]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_3 (  D[3]  ,  INITB  ,  CLKB  ,  QP[3]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_2 (  D[2]  ,  INITB  ,  CLKB  ,  QP[2]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_1 (  D[1]  ,  INITB  ,  CLKB  ,  QP[1]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_0 (  D[0]  ,  INITB  ,  CLKB  ,  QP[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_0 (  CLK  ,  CLKB  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_1 (  INIT  ,  INITB  ,   { VDD,VSS}    );
endmodule