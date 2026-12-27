`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CSA32_A3.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/CSA32_A3.sym

module CSA32_A3
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [31:0] A,
  input wire [31:0] B,
  input wire [31:0] C,
  output wire [32:0] SUM,
  output wire [32:0] CRY,
  input wire VDD,VSS
);
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_31 (  A[31]  ,  B[31]  ,  C[31]  ,  SUM[31]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_30 (  A[30]  ,  B[30]  ,  C[30]  ,  SUM[30]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_29 (  A[29]  ,  B[29]  ,  C[29]  ,  SUM[29]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_28 (  A[28]  ,  B[28]  ,  C[28]  ,  SUM[28]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_27 (  A[27]  ,  B[27]  ,  C[27]  ,  SUM[27]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_26 (  A[26]  ,  B[26]  ,  C[26]  ,  SUM[26]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_25 (  A[25]  ,  B[25]  ,  C[25]  ,  SUM[25]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_24 (  A[24]  ,  B[24]  ,  C[24]  ,  SUM[24]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_23 (  A[23]  ,  B[23]  ,  C[23]  ,  SUM[23]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_22 (  A[22]  ,  B[22]  ,  C[22]  ,  SUM[22]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_21 (  A[21]  ,  B[21]  ,  C[21]  ,  SUM[21]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_20 (  A[20]  ,  B[20]  ,  C[20]  ,  SUM[20]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_19 (  A[19]  ,  B[19]  ,  C[19]  ,  SUM[19]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_18 (  A[18]  ,  B[18]  ,  C[18]  ,  SUM[18]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_17 (  A[17]  ,  B[17]  ,  C[17]  ,  SUM[17]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_16 (  A[16]  ,  B[16]  ,  C[16]  ,  SUM[16]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_15 (  A[15]  ,  B[15]  ,  C[15]  ,  SUM[15]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_14 (  A[14]  ,  B[14]  ,  C[14]  ,  SUM[14]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_13 (  A[13]  ,  B[13]  ,  C[13]  ,  SUM[13]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_12 (  A[12]  ,  B[12]  ,  C[12]  ,  SUM[12]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_11 (  A[11]  ,  B[11]  ,  C[11]  ,  SUM[11]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_10 (  A[10]  ,  B[10]  ,  C[10]  ,  SUM[10]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_9 (  A[9]  ,  B[9]  ,  C[9]  ,  SUM[9]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_8 (  A[8]  ,  B[8]  ,  C[8]  ,  SUM[8]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_7 (  A[7]  ,  B[7]  ,  C[7]  ,  SUM[7]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_6 (  A[6]  ,  B[6]  ,  C[6]  ,  SUM[6]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_5 (  A[5]  ,  B[5]  ,  C[5]  ,  SUM[5]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_4 (  A[4]  ,  B[4]  ,  C[4]  ,  SUM[4]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_3 (  A[3]  ,  B[3]  ,  C[3]  ,  SUM[3]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_2 (  A[2]  ,  B[2]  ,  C[2]  ,  SUM[2]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_1 (  A[1]  ,  B[1]  ,  C[1]  ,  SUM[1]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_0 (  A[0]  ,  B[0]  ,  C[0]  ,  SUM[0]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_31 (  A[31]  ,  B[31]  ,  C[31]  ,  CRY[32]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_30 (  A[30]  ,  B[30]  ,  C[30]  ,  CRY[31]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_29 (  A[29]  ,  B[29]  ,  C[29]  ,  CRY[30]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_28 (  A[28]  ,  B[28]  ,  C[28]  ,  CRY[29]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_27 (  A[27]  ,  B[27]  ,  C[27]  ,  CRY[28]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_26 (  A[26]  ,  B[26]  ,  C[26]  ,  CRY[27]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_25 (  A[25]  ,  B[25]  ,  C[25]  ,  CRY[26]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_24 (  A[24]  ,  B[24]  ,  C[24]  ,  CRY[25]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_23 (  A[23]  ,  B[23]  ,  C[23]  ,  CRY[24]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_22 (  A[22]  ,  B[22]  ,  C[22]  ,  CRY[23]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_21 (  A[21]  ,  B[21]  ,  C[21]  ,  CRY[22]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_20 (  A[20]  ,  B[20]  ,  C[20]  ,  CRY[21]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_19 (  A[19]  ,  B[19]  ,  C[19]  ,  CRY[20]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_18 (  A[18]  ,  B[18]  ,  C[18]  ,  CRY[19]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_17 (  A[17]  ,  B[17]  ,  C[17]  ,  CRY[18]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_16 (  A[16]  ,  B[16]  ,  C[16]  ,  CRY[17]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_15 (  A[15]  ,  B[15]  ,  C[15]  ,  CRY[16]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_14 (  A[14]  ,  B[14]  ,  C[14]  ,  CRY[15]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_13 (  A[13]  ,  B[13]  ,  C[13]  ,  CRY[14]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_12 (  A[12]  ,  B[12]  ,  C[12]  ,  CRY[13]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_11 (  A[11]  ,  B[11]  ,  C[11]  ,  CRY[12]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_10 (  A[10]  ,  B[10]  ,  C[10]  ,  CRY[11]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_9 (  A[9]  ,  B[9]  ,  C[9]  ,  CRY[10]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_8 (  A[8]  ,  B[8]  ,  C[8]  ,  CRY[9]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_7 (  A[7]  ,  B[7]  ,  C[7]  ,  CRY[8]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_6 (  A[6]  ,  B[6]  ,  C[6]  ,  CRY[7]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_5 (  A[5]  ,  B[5]  ,  C[5]  ,  CRY[6]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_4 (  A[4]  ,  B[4]  ,  C[4]  ,  CRY[5]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_3 (  A[3]  ,  B[3]  ,  C[3]  ,  CRY[4]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_2 (  A[2]  ,  B[2]  ,  C[2]  ,  CRY[3]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_1 (  A[1]  ,  B[1]  ,  C[1]  ,  CRY[2]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_0 (  A[0]  ,  B[0]  ,  C[0]  ,  CRY[1]  ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO_0 (  CRY[0]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_1 (  SUM[31]  ,  SUM[32]  ,   { VDD,VSS}    );
endmodule