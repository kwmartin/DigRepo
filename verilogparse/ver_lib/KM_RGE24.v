`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_RGE24.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_RGE24.sym

module KM_RGE24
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

DG_REG_3X1 #( .circuit( "sync" ) )  REG_23 (  D[23]  ,  INIT  ,  CLKB  ,  QP[23]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_22 (  D[22]  ,  INIT  ,  CLKB  ,  QP[22]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_21 (  D[21]  ,  INIT  ,  CLKB  ,  QP[21]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_20 (  D[20]  ,  INIT  ,  CLKB  ,  QP[20]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_19 (  D[19]  ,  INIT  ,  CLKB  ,  QP[19]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_18 (  D[18]  ,  INIT  ,  CLKB  ,  QP[18]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_17 (  D[17]  ,  INIT  ,  CLKB  ,  QP[17]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_16 (  D[16]  ,  INIT  ,  CLKB  ,  QP[16]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_15 (  D[15]  ,  INIT  ,  CLKB  ,  QP[15]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_14 (  D[14]  ,  INIT  ,  CLKB  ,  QP[14]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_13 (  D[13]  ,  INIT  ,  CLKB  ,  QP[13]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_12 (  D[12]  ,  INIT  ,  CLKB  ,  QP[12]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_11 (  D[11]  ,  INIT  ,  CLKB  ,  QP[11]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_10 (  D[10]  ,  INIT  ,  CLKB  ,  QP[10]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_9 (  D[9]  ,  INIT  ,  CLKB  ,  QP[9]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_8 (  D[8]  ,  INIT  ,  CLKB  ,  QP[8]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_7 (  D[7]  ,  INIT  ,  CLKB  ,  QP[7]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_6 (  D[6]  ,  INIT  ,  CLKB  ,  QP[6]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_5 (  D[5]  ,  INIT  ,  CLKB  ,  QP[5]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_4 (  D[4]  ,  INIT  ,  CLKB  ,  QP[4]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_3 (  D[3]  ,  INIT  ,  CLKB  ,  QP[3]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_2 (  D[2]  ,  INIT  ,  CLKB  ,  QP[2]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_1 (  D[1]  ,  INIT  ,  CLKB  ,  QP[1]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_0 (  D[0]  ,  INIT  ,  CLKB  ,  QP[0]  ,   { VDD,VSS}    );
DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_0 (  CLK  ,  CLKB  ,   { VDD,VSS}    );
endmodule