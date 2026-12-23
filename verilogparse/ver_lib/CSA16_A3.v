`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CSA16_A3.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/CSA16_A3.sym

module CSA16_A3
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [15:0] A,
  input wire [15:0] B,
  input wire [15:0] C,
  output wire [16:0] SUM,
  output wire [16:0] CRY,
  input wire VDD,VSS
);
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
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_1 (  SUM[15]  ,  SUM[16]  ,   { VDD,VSS}    );
endmodule