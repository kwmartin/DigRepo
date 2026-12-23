`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_SCRMBLR.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_SCRMBLR.sym

module KM_SCRMBLR
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire DIN,
  input wire INIT,
  input wire CLK,
  output wire OP,ON,
  input wire VDD,VSS
);
wire [16:0] QP ;
wire [16:0] QN ;
wire EXNR1 ;
wire EXR2 ;

DG_EXOR1_2X1 #( .circuit( "async" ) )  EXOR2 (  EXNR1  ,  DIN  ,  EXR2  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  DR17 (  EXR2  ,  INIT  ,  CLK  ,  OP  ,  ON  ,   { VDD,VSS}    );
DG_EXNOR1_2X1 #( .circuit( "async" ) )  EXNOR1 (  QP[13]  ,  QP[16]  ,  EXNR1  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  DR_0 (  EXR2  ,  INIT  ,  CLK  ,  QP[0]  ,  QN[0]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  DR_1 (  QP[0]  ,  INIT  ,  CLK  ,  QP[1]  ,  QN[1]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  DR_2 (  QP[1]  ,  INIT  ,  CLK  ,  QP[2]  ,  QN[2]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  DR_3 (  QP[2]  ,  INIT  ,  CLK  ,  QP[3]  ,  QN[3]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  DR_4 (  QP[3]  ,  INIT  ,  CLK  ,  QP[4]  ,  QN[4]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  DR_5 (  QP[4]  ,  INIT  ,  CLK  ,  QP[5]  ,  QN[5]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  DR_6 (  QP[5]  ,  INIT  ,  CLK  ,  QP[6]  ,  QN[6]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  DR_7 (  QP[6]  ,  INIT  ,  CLK  ,  QP[7]  ,  QN[7]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  DR_8 (  QP[7]  ,  INIT  ,  CLK  ,  QP[8]  ,  QN[8]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  DR_9 (  QP[8]  ,  INIT  ,  CLK  ,  QP[9]  ,  QN[9]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  DR_10 (  QP[9]  ,  INIT  ,  CLK  ,  QP[10]  ,  QN[10]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  DR_11 (  QP[10]  ,  INIT  ,  CLK  ,  QP[11]  ,  QN[11]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  DR_12 (  QP[11]  ,  INIT  ,  CLK  ,  QP[12]  ,  QN[12]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  DR_13 (  QP[12]  ,  INIT  ,  CLK  ,  QP[13]  ,  QN[13]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  DR_14 (  QP[13]  ,  INIT  ,  CLK  ,  QP[14]  ,  QN[14]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  DR_15 (  QP[14]  ,  INIT  ,  CLK  ,  QP[15]  ,  QN[15]  ,   { VDD,VSS}    );
DG_DR_3X2 #( .circuit( "sync" ) )  DR_16 (  QP[15]  ,  INIT  ,  CLK  ,  QP[16]  ,  QN[16]  ,   { VDD,VSS}    );
endmodule