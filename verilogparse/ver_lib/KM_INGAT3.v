`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_INGAT3.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_INGAT3.sym

module KM_INGAT3
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [11:0] D,
  input wire ONE,
  output wire [11:0] Q,
  input wire VDD,VSS
);
wire ZERO ;
wire [11:0] DN ;

DG_NOR2_2X1 #( .circuit( "async" ) )  GT_11 (  DN[11]  ,  ZERO  ,  Q[11]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  GT_10 (  DN[10]  ,  ZERO  ,  Q[10]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  GT_9 (  DN[9]  ,  ZERO  ,  Q[9]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  GT_8 (  DN[8]  ,  ZERO  ,  Q[8]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  GT_7 (  DN[7]  ,  ZERO  ,  Q[7]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  GT_6 (  DN[6]  ,  ZERO  ,  Q[6]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  GT_5 (  DN[5]  ,  ZERO  ,  Q[5]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  GT_4 (  DN[4]  ,  ZERO  ,  Q[4]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  GT_3 (  DN[3]  ,  ZERO  ,  Q[3]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  GT_2 (  DN[2]  ,  ZERO  ,  Q[2]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  GT_1 (  DN[1]  ,  ZERO  ,  Q[1]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  GT_0 (  DN[0]  ,  ZERO  ,  Q[0]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_11 (  D[11]  ,  DN[11]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_10 (  D[10]  ,  DN[10]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_9 (  D[9]  ,  DN[9]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_8 (  D[8]  ,  DN[8]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_7 (  D[7]  ,  DN[7]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_6 (  D[6]  ,  DN[6]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_5 (  D[5]  ,  DN[5]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_4 (  D[4]  ,  DN[4]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_3 (  D[3]  ,  DN[3]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_2 (  D[2]  ,  DN[2]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_1 (  D[1]  ,  DN[1]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_0 (  D[0]  ,  DN[0]  ,   { VDD,VSS}    );
DG_INV20_1X1 #( .circuit( "async" ) )  INV1 (  ONE  ,  ZERO  ,   { VDD,VSS}    );
endmodule