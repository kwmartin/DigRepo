`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CSA28_A2S1E.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/CSA28_A2S1E.sym

module CSA28_A2S1E
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [27:0] A,
  input wire [27:0] B,
  input wire [27:0] C,
  input wire ENBL,
  output wire [28:0] SUM,
  output wire [28:0] CRY,
  input wire VDD,VSS
);
wire [27:0] CB ;
wire ENBB ;
wire [27:0] CN ;

DG_BUF16_1X1 #( .circuit( "async" ) )  BUFE (  ENBL  ,  ENBB  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_27 (  C[27]  ,  ENBB  ,  CN[27]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_26 (  C[26]  ,  ENBB  ,  CN[26]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_25 (  C[25]  ,  ENBB  ,  CN[25]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_24 (  C[24]  ,  ENBB  ,  CN[24]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_23 (  C[23]  ,  ENBB  ,  CN[23]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_22 (  C[22]  ,  ENBB  ,  CN[22]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_21 (  C[21]  ,  ENBB  ,  CN[21]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_20 (  C[20]  ,  ENBB  ,  CN[20]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_19 (  C[19]  ,  ENBB  ,  CN[19]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_18 (  C[18]  ,  ENBB  ,  CN[18]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_17 (  C[17]  ,  ENBB  ,  CN[17]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_16 (  C[16]  ,  ENBB  ,  CN[16]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_15 (  C[15]  ,  ENBB  ,  CN[15]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_14 (  C[14]  ,  ENBB  ,  CN[14]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_13 (  C[13]  ,  ENBB  ,  CN[13]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_12 (  C[12]  ,  ENBB  ,  CN[12]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_11 (  C[11]  ,  ENBB  ,  CN[11]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_10 (  C[10]  ,  ENBB  ,  CN[10]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_9 (  C[9]  ,  ENBB  ,  CN[9]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_8 (  C[8]  ,  ENBB  ,  CN[8]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_7 (  C[7]  ,  ENBB  ,  CN[7]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_6 (  C[6]  ,  ENBB  ,  CN[6]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_5 (  C[5]  ,  ENBB  ,  CN[5]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_4 (  C[4]  ,  ENBB  ,  CN[4]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_3 (  C[3]  ,  ENBB  ,  CN[3]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_2 (  C[2]  ,  ENBB  ,  CN[2]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_1 (  C[1]  ,  ENBB  ,  CN[1]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_0 (  C[0]  ,  ENBB  ,  CN[0]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_27 (  CN[27]  ,  CB[27]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_26 (  CN[26]  ,  CB[26]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_25 (  CN[25]  ,  CB[25]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_24 (  CN[24]  ,  CB[24]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_23 (  CN[23]  ,  CB[23]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_22 (  CN[22]  ,  CB[22]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_21 (  CN[21]  ,  CB[21]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_20 (  CN[20]  ,  CB[20]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_19 (  CN[19]  ,  CB[19]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_18 (  CN[18]  ,  CB[18]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_17 (  CN[17]  ,  CB[17]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_16 (  CN[16]  ,  CB[16]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_15 (  CN[15]  ,  CB[15]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_14 (  CN[14]  ,  CB[14]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_13 (  CN[13]  ,  CB[13]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_12 (  CN[12]  ,  CB[12]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_11 (  CN[11]  ,  CB[11]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_10 (  CN[10]  ,  CB[10]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_9 (  CN[9]  ,  CB[9]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_8 (  CN[8]  ,  CB[8]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_7 (  CN[7]  ,  CB[7]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_6 (  CN[6]  ,  CB[6]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_5 (  CN[5]  ,  CB[5]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_4 (  CN[4]  ,  CB[4]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_3 (  CN[3]  ,  CB[3]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_2 (  CN[2]  ,  CB[2]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_1 (  CN[1]  ,  CB[1]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_0 (  CN[0]  ,  CB[0]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_27 (  A[27]  ,  B[27]  ,  CB[27]  ,  SUM[27]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_26 (  A[26]  ,  B[26]  ,  CB[26]  ,  SUM[26]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_25 (  A[25]  ,  B[25]  ,  CB[25]  ,  SUM[25]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_24 (  A[24]  ,  B[24]  ,  CB[24]  ,  SUM[24]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_23 (  A[23]  ,  B[23]  ,  CB[23]  ,  SUM[23]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_22 (  A[22]  ,  B[22]  ,  CB[22]  ,  SUM[22]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_21 (  A[21]  ,  B[21]  ,  CB[21]  ,  SUM[21]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_20 (  A[20]  ,  B[20]  ,  CB[20]  ,  SUM[20]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_19 (  A[19]  ,  B[19]  ,  CB[19]  ,  SUM[19]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_18 (  A[18]  ,  B[18]  ,  CB[18]  ,  SUM[18]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_17 (  A[17]  ,  B[17]  ,  CB[17]  ,  SUM[17]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_16 (  A[16]  ,  B[16]  ,  CB[16]  ,  SUM[16]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_15 (  A[15]  ,  B[15]  ,  CB[15]  ,  SUM[15]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_14 (  A[14]  ,  B[14]  ,  CB[14]  ,  SUM[14]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_13 (  A[13]  ,  B[13]  ,  CB[13]  ,  SUM[13]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_12 (  A[12]  ,  B[12]  ,  CB[12]  ,  SUM[12]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_11 (  A[11]  ,  B[11]  ,  CB[11]  ,  SUM[11]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_10 (  A[10]  ,  B[10]  ,  CB[10]  ,  SUM[10]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_9 (  A[9]  ,  B[9]  ,  CB[9]  ,  SUM[9]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_8 (  A[8]  ,  B[8]  ,  CB[8]  ,  SUM[8]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_7 (  A[7]  ,  B[7]  ,  CB[7]  ,  SUM[7]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_6 (  A[6]  ,  B[6]  ,  CB[6]  ,  SUM[6]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_5 (  A[5]  ,  B[5]  ,  CB[5]  ,  SUM[5]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_4 (  A[4]  ,  B[4]  ,  CB[4]  ,  SUM[4]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_3 (  A[3]  ,  B[3]  ,  CB[3]  ,  SUM[3]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_2 (  A[2]  ,  B[2]  ,  CB[2]  ,  SUM[2]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_1 (  A[1]  ,  B[1]  ,  CB[1]  ,  SUM[1]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  XOR_0 (  A[0]  ,  B[0]  ,  CB[0]  ,  SUM[0]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_27 (  A[27]  ,  B[27]  ,  CB[27]  ,  CRY[28]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_26 (  A[26]  ,  B[26]  ,  CB[26]  ,  CRY[27]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_25 (  A[25]  ,  B[25]  ,  CB[25]  ,  CRY[26]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_24 (  A[24]  ,  B[24]  ,  CB[24]  ,  CRY[25]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_23 (  A[23]  ,  B[23]  ,  CB[23]  ,  CRY[24]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_22 (  A[22]  ,  B[22]  ,  CB[22]  ,  CRY[23]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_21 (  A[21]  ,  B[21]  ,  CB[21]  ,  CRY[22]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_20 (  A[20]  ,  B[20]  ,  CB[20]  ,  CRY[21]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_19 (  A[19]  ,  B[19]  ,  CB[19]  ,  CRY[20]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_18 (  A[18]  ,  B[18]  ,  CB[18]  ,  CRY[19]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_17 (  A[17]  ,  B[17]  ,  CB[17]  ,  CRY[18]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_16 (  A[16]  ,  B[16]  ,  CB[16]  ,  CRY[17]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_15 (  A[15]  ,  B[15]  ,  CB[15]  ,  CRY[16]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_14 (  A[14]  ,  B[14]  ,  CB[14]  ,  CRY[15]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_13 (  A[13]  ,  B[13]  ,  CB[13]  ,  CRY[14]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_12 (  A[12]  ,  B[12]  ,  CB[12]  ,  CRY[13]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_11 (  A[11]  ,  B[11]  ,  CB[11]  ,  CRY[12]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_10 (  A[10]  ,  B[10]  ,  CB[10]  ,  CRY[11]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_9 (  A[9]  ,  B[9]  ,  CB[9]  ,  CRY[10]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_8 (  A[8]  ,  B[8]  ,  CB[8]  ,  CRY[9]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_7 (  A[7]  ,  B[7]  ,  CB[7]  ,  CRY[8]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_6 (  A[6]  ,  B[6]  ,  CB[6]  ,  CRY[7]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_5 (  A[5]  ,  B[5]  ,  CB[5]  ,  CRY[6]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_4 (  A[4]  ,  B[4]  ,  CB[4]  ,  CRY[5]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_3 (  A[3]  ,  B[3]  ,  CB[3]  ,  CRY[4]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_2 (  A[2]  ,  B[2]  ,  CB[2]  ,  CRY[3]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_1 (  A[1]  ,  B[1]  ,  CB[1]  ,  CRY[2]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  MAJ_0 (  A[0]  ,  B[0]  ,  CB[0]  ,  CRY[1]  ,   { VDD,VSS}    );
DG_TIHI #( .circuit( "async" ) )  TIHI_0 (  CRY[0]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_1 (  SUM[27]  ,  SUM[28]  ,   { VDD,VSS}    );
endmodule