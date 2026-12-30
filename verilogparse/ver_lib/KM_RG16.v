`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_RG16.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_RG16.sym

module KM_RG16
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [15:0] D,
  input wire INIT,
  input wire CLK,
  output wire [15:0] QP,
  input wire VDD,VSS
);
DG_RG_3X1 #( .circuit( "sync" ) )  RG_15 (  D[15]  ,  INIT  ,  CLK  ,  QP[15]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_14 (  D[14]  ,  INIT  ,  CLK  ,  QP[14]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_13 (  D[13]  ,  INIT  ,  CLK  ,  QP[13]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_12 (  D[12]  ,  INIT  ,  CLK  ,  QP[12]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_11 (  D[11]  ,  INIT  ,  CLK  ,  QP[11]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_10 (  D[10]  ,  INIT  ,  CLK  ,  QP[10]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_9 (  D[9]  ,  INIT  ,  CLK  ,  QP[9]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_8 (  D[8]  ,  INIT  ,  CLK  ,  QP[8]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_7 (  D[7]  ,  INIT  ,  CLK  ,  QP[7]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_6 (  D[6]  ,  INIT  ,  CLK  ,  QP[6]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_5 (  D[5]  ,  INIT  ,  CLK  ,  QP[5]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_4 (  D[4]  ,  INIT  ,  CLK  ,  QP[4]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_3 (  D[3]  ,  INIT  ,  CLK  ,  QP[3]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_2 (  D[2]  ,  INIT  ,  CLK  ,  QP[2]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_1 (  D[1]  ,  INIT  ,  CLK  ,  QP[1]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_0 (  D[0]  ,  INIT  ,  CLK  ,  QP[0]  ,   { VDD,VSS}    );
endmodule