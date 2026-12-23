`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CSA8S_A2S1EM1.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/CSA8S_A2S1EM1.sym

module CSA8S_A2S1EM1
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [7:0] A,
  input wire [7:0] B,
  output wire [7:0] CRY,
  input wire [7:0] C,
  input wire ENBL,
  output wire [7:0] SUM,
  input wire VDD,VSS
);
wire [7:0] CB ;
wire [7:0] CN ;
wire ENBLB ;

DG_BUF16_1X1 #( .circuit( "async" ) )  INV_CLK (  ENBL  ,  ENBLB  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  CRG_7 (  A[7]  ,  B[7]  ,  CB[7]  ,  CRY[7]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  CRG_6 (  A[6]  ,  B[6]  ,  CB[6]  ,  CRY[6]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  CRG_5 (  A[5]  ,  B[5]  ,  CB[5]  ,  CRY[5]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  CRG_4 (  A[4]  ,  B[4]  ,  CB[4]  ,  CRY[4]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  CRG_3 (  A[3]  ,  B[3]  ,  CB[3]  ,  CRY[3]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  CRG_2 (  A[2]  ,  B[2]  ,  CB[2]  ,  CRY[2]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  CRG_1 (  A[1]  ,  B[1]  ,  CB[1]  ,  CRY[1]  ,   { VDD,VSS}    );
AB_AC_BC #( .circuit( "async" ) )  CRG_0 (  A[0]  ,  B[0]  ,  CB[0]  ,  CRY[0]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  EXOR1_7 (  A[7]  ,  B[7]  ,  CB[7]  ,  SUM[7]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  EXOR1_6 (  A[6]  ,  B[6]  ,  CB[6]  ,  SUM[6]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  EXOR1_5 (  A[5]  ,  B[5]  ,  CB[5]  ,  SUM[5]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  EXOR1_4 (  A[4]  ,  B[4]  ,  CB[4]  ,  SUM[4]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  EXOR1_3 (  A[3]  ,  B[3]  ,  CB[3]  ,  SUM[3]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  EXOR1_2 (  A[2]  ,  B[2]  ,  CB[2]  ,  SUM[2]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  EXOR1_1 (  A[1]  ,  B[1]  ,  CB[1]  ,  SUM[1]  ,   { VDD,VSS}    );
DG_EXOR1_3X1 #( .circuit( "async" ) )  EXOR1_0 (  A[0]  ,  B[0]  ,  CB[0]  ,  SUM[0]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_7 (  C[7]  ,  ENBLB  ,  CN[7]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_6 (  C[6]  ,  ENBLB  ,  CN[6]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_5 (  C[5]  ,  ENBLB  ,  CN[5]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_4 (  C[4]  ,  ENBLB  ,  CN[4]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_3 (  C[3]  ,  ENBLB  ,  CN[3]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_2 (  C[2]  ,  ENBLB  ,  CN[2]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_1 (  C[1]  ,  ENBLB  ,  CN[1]  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  ND_0 (  C[0]  ,  ENBLB  ,  CN[0]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_7 (  CN[7]  ,  CB[7]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_6 (  CN[6]  ,  CB[6]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_5 (  CN[5]  ,  CB[5]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_4 (  CN[4]  ,  CB[4]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_3 (  CN[3]  ,  CB[3]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_2 (  CN[2]  ,  CB[2]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_1 (  CN[1]  ,  CB[1]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BFR_0 (  CN[0]  ,  CB[0]  ,   { VDD,VSS}    );
endmodule