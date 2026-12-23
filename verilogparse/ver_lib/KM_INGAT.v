`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_INGAT.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_INGAT.sym

module KM_INGAT
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [23:0] D,
  input wire ONE,
  output wire [23:0] Q,
  input wire VDD,VSS
);
wire ZERO ;
wire [23:0] DN ;

DG_NOR2_2X1 #( .circuit( "async" ) )  GT_23 (  DN[23]  ,  ZERO  ,  Q[23]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  GT_22 (  DN[22]  ,  ZERO  ,  Q[22]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  GT_21 (  DN[21]  ,  ZERO  ,  Q[21]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  GT_20 (  DN[20]  ,  ZERO  ,  Q[20]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  GT_19 (  DN[19]  ,  ZERO  ,  Q[19]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  GT_18 (  DN[18]  ,  ZERO  ,  Q[18]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  GT_17 (  DN[17]  ,  ZERO  ,  Q[17]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  GT_16 (  DN[16]  ,  ZERO  ,  Q[16]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  GT_15 (  DN[15]  ,  ZERO  ,  Q[15]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  GT_14 (  DN[14]  ,  ZERO  ,  Q[14]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  GT_13 (  DN[13]  ,  ZERO  ,  Q[13]  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  GT_12 (  DN[12]  ,  ZERO  ,  Q[12]  ,   { VDD,VSS}    );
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
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_23 (  D[23]  ,  DN[23]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_22 (  D[22]  ,  DN[22]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_21 (  D[21]  ,  DN[21]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_20 (  D[20]  ,  DN[20]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_19 (  D[19]  ,  DN[19]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_18 (  D[18]  ,  DN[18]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_17 (  D[17]  ,  DN[17]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_16 (  D[16]  ,  DN[16]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_15 (  D[15]  ,  DN[15]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_14 (  D[14]  ,  DN[14]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_13 (  D[13]  ,  DN[13]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_12 (  D[12]  ,  DN[12]  ,   { VDD,VSS}    );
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