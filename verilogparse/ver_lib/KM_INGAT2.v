`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_INGAT2.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_INGAT2.sym

module KM_INGAT2
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [11:0] A,
  input wire EIGHT,
  input wire [11:0] B,
  input wire SIXTEEN,
  output wire [11:0] Q,
  input wire VDD,VSS
);
wire [11:0] BN ;
wire [11:0] AN ;
wire SLCT0 ;
wire SLCT8 ;
wire SLCT16 ;
wire N1444 ;
wire N1454 ;

DG_BUF16_1X1 #( .circuit( "async" ) )  BUF_12 (  EIGHT  ,  SLCT8  ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  BUF_13 (  SIXTEEN  ,  SLCT16  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR_14 (  EIGHT  ,  SIXTEEN  ,  N1444  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_11 (  SLCT0  ,  N1454  ,  Q[11]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_10 (  SLCT0  ,  N1454  ,  Q[10]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_9 (  SLCT0  ,  N1454  ,  Q[9]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_8 (  SLCT0  ,  N1454  ,  Q[8]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_7 (  SLCT0  ,  N1454  ,  Q[7]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_6 (  SLCT0  ,  N1454  ,  Q[6]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_5 (  SLCT0  ,  N1454  ,  Q[5]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_4 (  SLCT0  ,  N1454  ,  Q[4]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_3 (  SLCT0  ,  N1454  ,  Q[3]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_2 (  SLCT0  ,  N1454  ,  Q[2]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_1 (  SLCT0  ,  N1454  ,  Q[1]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_0 (  SLCT0  ,  N1454  ,  Q[0]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_11 (  B[11]  ,  BN[11]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_10 (  B[10]  ,  BN[10]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_9 (  B[9]  ,  BN[9]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_8 (  B[8]  ,  BN[8]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_7 (  B[7]  ,  BN[7]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_6 (  B[6]  ,  BN[6]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_5 (  B[5]  ,  BN[5]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_4 (  B[4]  ,  BN[4]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_3 (  B[3]  ,  BN[3]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_2 (  B[2]  ,  BN[2]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_1 (  B[1]  ,  BN[1]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_0 (  B[0]  ,  BN[0]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_2_11 (  SLCT16  ,  BN[11]  ,  Q[11]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_2_10 (  SLCT16  ,  BN[10]  ,  Q[10]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_2_9 (  SLCT16  ,  BN[9]  ,  Q[9]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_2_8 (  SLCT16  ,  BN[8]  ,  Q[8]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_2_7 (  SLCT16  ,  BN[7]  ,  Q[7]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_2_6 (  SLCT16  ,  BN[6]  ,  Q[6]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_2_5 (  SLCT16  ,  BN[5]  ,  Q[5]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_2_4 (  SLCT16  ,  BN[4]  ,  Q[4]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_2_3 (  SLCT16  ,  BN[3]  ,  Q[3]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_2_2 (  SLCT16  ,  BN[2]  ,  Q[2]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_2_1 (  SLCT16  ,  BN[1]  ,  Q[1]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_2_0 (  SLCT16  ,  BN[0]  ,  Q[0]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_2_11 (  A[11]  ,  AN[11]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_2_10 (  A[10]  ,  AN[10]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_2_9 (  A[9]  ,  AN[9]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_2_8 (  A[8]  ,  AN[8]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_2_7 (  A[7]  ,  AN[7]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_2_6 (  A[6]  ,  AN[6]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_2_5 (  A[5]  ,  AN[5]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_2_4 (  A[4]  ,  AN[4]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_2_3 (  A[3]  ,  AN[3]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_2_2 (  A[2]  ,  AN[2]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_2_1 (  A[1]  ,  AN[1]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  BUF_2_0 (  A[0]  ,  AN[0]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_3_11 (  SLCT8  ,  AN[11]  ,  Q[11]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_3_10 (  SLCT8  ,  AN[10]  ,  Q[10]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_3_9 (  SLCT8  ,  AN[9]  ,  Q[9]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_3_8 (  SLCT8  ,  AN[8]  ,  Q[8]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_3_7 (  SLCT8  ,  AN[7]  ,  Q[7]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_3_6 (  SLCT8  ,  AN[6]  ,  Q[6]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_3_5 (  SLCT8  ,  AN[5]  ,  Q[5]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_3_4 (  SLCT8  ,  AN[4]  ,  Q[4]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_3_3 (  SLCT8  ,  AN[3]  ,  Q[3]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_3_2 (  SLCT8  ,  AN[2]  ,  Q[2]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_3_1 (  SLCT8  ,  AN[1]  ,  Q[1]  ,   { VDD,VSS}    );
DG_SW_INV #( .circuit( "async" ) )  SW_INV_3_0 (  SLCT8  ,  AN[0]  ,  Q[0]  ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  BUF_15 (  N1444  ,  SLCT0  ,   { VDD,VSS}    );
DG_TIHI #( .circuit( "async" ) )  TIHI_16 (  N1454  ,   { VDD,VSS}    );
endmodule