`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CSA24_A2S1.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/CSA24_A2S1.sym

module CSA24_A2S1
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [23:0] A,
  input wire [23:0] B,
  output wire [24:0] CRY,
  input wire [23:0] C,
  output wire [24:0] SUM,
  input wire VDD,VSS
);
DG_TIHI #( .circuit( "async" ) )  TILO_0 (  CRY[0]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_1 (  SUM[23]  ,  SUM[24]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXOR_23 (  A[23]  ,  B[23]  ,  C[23]  ,  SUM[23]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXOR_22 (  A[22]  ,  B[22]  ,  C[22]  ,  SUM[22]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXOR_21 (  A[21]  ,  B[21]  ,  C[21]  ,  SUM[21]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXOR_20 (  A[20]  ,  B[20]  ,  C[20]  ,  SUM[20]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXOR_19 (  A[19]  ,  B[19]  ,  C[19]  ,  SUM[19]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXOR_18 (  A[18]  ,  B[18]  ,  C[18]  ,  SUM[18]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXOR_17 (  A[17]  ,  B[17]  ,  C[17]  ,  SUM[17]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXOR_16 (  A[16]  ,  B[16]  ,  C[16]  ,  SUM[16]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXOR_15 (  A[15]  ,  B[15]  ,  C[15]  ,  SUM[15]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXOR_14 (  A[14]  ,  B[14]  ,  C[14]  ,  SUM[14]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXOR_13 (  A[13]  ,  B[13]  ,  C[13]  ,  SUM[13]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXOR_12 (  A[12]  ,  B[12]  ,  C[12]  ,  SUM[12]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXOR_11 (  A[11]  ,  B[11]  ,  C[11]  ,  SUM[11]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXOR_10 (  A[10]  ,  B[10]  ,  C[10]  ,  SUM[10]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXOR_9 (  A[9]  ,  B[9]  ,  C[9]  ,  SUM[9]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXOR_8 (  A[8]  ,  B[8]  ,  C[8]  ,  SUM[8]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXOR_7 (  A[7]  ,  B[7]  ,  C[7]  ,  SUM[7]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXOR_6 (  A[6]  ,  B[6]  ,  C[6]  ,  SUM[6]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXOR_5 (  A[5]  ,  B[5]  ,  C[5]  ,  SUM[5]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXOR_4 (  A[4]  ,  B[4]  ,  C[4]  ,  SUM[4]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXOR_3 (  A[3]  ,  B[3]  ,  C[3]  ,  SUM[3]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXOR_2 (  A[2]  ,  B[2]  ,  C[2]  ,  SUM[2]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXOR_1 (  A[1]  ,  B[1]  ,  C[1]  ,  SUM[1]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXOR_0 (  A[0]  ,  B[0]  ,  C[0]  ,  SUM[0]  ,   { VDD,VSS}    );
AB_ANC_BNC #( .circuit( "async" ) )  AB_AC_BC_24 (  A[23]  ,  B[23]  ,  C[23]  ,  CRY[24]  ,   { VDD,VSS}    );
AB_ANC_BNC #( .circuit( "async" ) )  AB_AC_BC_23 (  A[22]  ,  B[22]  ,  C[22]  ,  CRY[23]  ,   { VDD,VSS}    );
AB_ANC_BNC #( .circuit( "async" ) )  AB_AC_BC_22 (  A[21]  ,  B[21]  ,  C[21]  ,  CRY[22]  ,   { VDD,VSS}    );
AB_ANC_BNC #( .circuit( "async" ) )  AB_AC_BC_21 (  A[20]  ,  B[20]  ,  C[20]  ,  CRY[21]  ,   { VDD,VSS}    );
AB_ANC_BNC #( .circuit( "async" ) )  AB_AC_BC_20 (  A[19]  ,  B[19]  ,  C[19]  ,  CRY[20]  ,   { VDD,VSS}    );
AB_ANC_BNC #( .circuit( "async" ) )  AB_AC_BC_19 (  A[18]  ,  B[18]  ,  C[18]  ,  CRY[19]  ,   { VDD,VSS}    );
AB_ANC_BNC #( .circuit( "async" ) )  AB_AC_BC_18 (  A[17]  ,  B[17]  ,  C[17]  ,  CRY[18]  ,   { VDD,VSS}    );
AB_ANC_BNC #( .circuit( "async" ) )  AB_AC_BC_17 (  A[16]  ,  B[16]  ,  C[16]  ,  CRY[17]  ,   { VDD,VSS}    );
AB_ANC_BNC #( .circuit( "async" ) )  AB_AC_BC_16 (  A[15]  ,  B[15]  ,  C[15]  ,  CRY[16]  ,   { VDD,VSS}    );
AB_ANC_BNC #( .circuit( "async" ) )  AB_AC_BC_15 (  A[14]  ,  B[14]  ,  C[14]  ,  CRY[15]  ,   { VDD,VSS}    );
AB_ANC_BNC #( .circuit( "async" ) )  AB_AC_BC_14 (  A[13]  ,  B[13]  ,  C[13]  ,  CRY[14]  ,   { VDD,VSS}    );
AB_ANC_BNC #( .circuit( "async" ) )  AB_AC_BC_13 (  A[12]  ,  B[12]  ,  C[12]  ,  CRY[13]  ,   { VDD,VSS}    );
AB_ANC_BNC #( .circuit( "async" ) )  AB_AC_BC_12 (  A[11]  ,  B[11]  ,  C[11]  ,  CRY[12]  ,   { VDD,VSS}    );
AB_ANC_BNC #( .circuit( "async" ) )  AB_AC_BC_11 (  A[10]  ,  B[10]  ,  C[10]  ,  CRY[11]  ,   { VDD,VSS}    );
AB_ANC_BNC #( .circuit( "async" ) )  AB_AC_BC_10 (  A[9]  ,  B[9]  ,  C[9]  ,  CRY[10]  ,   { VDD,VSS}    );
AB_ANC_BNC #( .circuit( "async" ) )  AB_AC_BC_9 (  A[8]  ,  B[8]  ,  C[8]  ,  CRY[9]  ,   { VDD,VSS}    );
AB_ANC_BNC #( .circuit( "async" ) )  AB_AC_BC_8 (  A[7]  ,  B[7]  ,  C[7]  ,  CRY[8]  ,   { VDD,VSS}    );
AB_ANC_BNC #( .circuit( "async" ) )  AB_AC_BC_7 (  A[6]  ,  B[6]  ,  C[6]  ,  CRY[7]  ,   { VDD,VSS}    );
AB_ANC_BNC #( .circuit( "async" ) )  AB_AC_BC_6 (  A[5]  ,  B[5]  ,  C[5]  ,  CRY[6]  ,   { VDD,VSS}    );
AB_ANC_BNC #( .circuit( "async" ) )  AB_AC_BC_5 (  A[4]  ,  B[4]  ,  C[4]  ,  CRY[5]  ,   { VDD,VSS}    );
AB_ANC_BNC #( .circuit( "async" ) )  AB_AC_BC_4 (  A[3]  ,  B[3]  ,  C[3]  ,  CRY[4]  ,   { VDD,VSS}    );
AB_ANC_BNC #( .circuit( "async" ) )  AB_AC_BC_3 (  A[2]  ,  B[2]  ,  C[2]  ,  CRY[3]  ,   { VDD,VSS}    );
AB_ANC_BNC #( .circuit( "async" ) )  AB_AC_BC_2 (  A[1]  ,  B[1]  ,  C[1]  ,  CRY[2]  ,   { VDD,VSS}    );
AB_ANC_BNC #( .circuit( "async" ) )  AB_AC_BC_1 (  A[0]  ,  B[0]  ,  C[0]  ,  CRY[1]  ,   { VDD,VSS}    );
endmodule