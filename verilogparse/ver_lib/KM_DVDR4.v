`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_DVDR4.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_DVDR4.sym

module KM_DVDR4
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire INIT,
  input wire CLK,
  output wire [3:0] QP,
  output wire [3:0] QN,
  output wire COUT,
  input wire VDD,VSS
);
wire ND1 ;
wire ND2 ;
wire ND3 ;
wire CLKB ;
wire T_1 ;
wire T_2 ;
wire T_3 ;
wire N1143 ;

DG_NAND2_2X1 #( .circuit( "async" ) )  NAND4 (  QN[0]  ,  ND2  ,  ND3  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR5 (  QP[1]  ,  ND1  ,  ND2  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  NAND3 (  QN[2]  ,  QN[3]  ,  ND1  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV_0 (  ND3  ,  COUT  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  D0 (  QN[0]  ,  INIT  ,  CLKB  ,  QP[0]  ,  QN[0]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  X2 (  CLK  ,  CLKB  ,   { VDD,VSS}    );
DG_TER_3X2 #( .circuit( "sync" ) )  T1 (  QN[0]  ,  INIT  ,  CLKB  ,  QP[1]  ,  QN[1]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR6 (  QP[1]  ,  QP[0]  ,  T_2  ,   { VDD,VSS}    );
DG_TER_3X2 #( .circuit( "sync" ) )  T2 (  T_2  ,  INIT  ,  CLKB  ,  QP[2]  ,  QN[2]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR7 (  QP[0]  ,  N1143  ,  T_3  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  NAND5 (  QN[1]  ,  QN[2]  ,  N1143  ,   { VDD,VSS}    );
DG_TER_3X2 #( .circuit( "sync" ) )  T3 (  T_3  ,  INIT  ,  CLKB  ,  QP[3]  ,  QN[3]  ,   { VDD,VSS}    );
endmodule