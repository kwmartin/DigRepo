`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CSA8S_A3_NEGE.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/CSA8S_A3_NEGE.sym

module CSA8S_A3_NEGE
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
wire [7:0] SUMB_ ;
wire [7:0] CRYB_ ;
wire [7:0] SUMA_ ;
wire [7:0] CRYA_ ;
wire ENBLB ;

DG_MX4_3X1 #( .circuit( "async" ) )  MX_7 (  ENBLB  ,  SUMA_[7]  ,  SUMB_[7]  ,  SUM[7]  ,   { VDD,VSS}    );
DG_MX4_3X1 #( .circuit( "async" ) )  MX_6 (  ENBLB  ,  SUMA_[6]  ,  SUMB_[6]  ,  SUM[6]  ,   { VDD,VSS}    );
DG_MX4_3X1 #( .circuit( "async" ) )  MX_5 (  ENBLB  ,  SUMA_[5]  ,  SUMB_[5]  ,  SUM[5]  ,   { VDD,VSS}    );
DG_MX4_3X1 #( .circuit( "async" ) )  MX_4 (  ENBLB  ,  SUMA_[4]  ,  SUMB_[4]  ,  SUM[4]  ,   { VDD,VSS}    );
DG_MX4_3X1 #( .circuit( "async" ) )  MX_3 (  ENBLB  ,  SUMA_[3]  ,  SUMB_[3]  ,  SUM[3]  ,   { VDD,VSS}    );
DG_MX4_3X1 #( .circuit( "async" ) )  MX_2 (  ENBLB  ,  SUMA_[2]  ,  SUMB_[2]  ,  SUM[2]  ,   { VDD,VSS}    );
DG_MX4_3X1 #( .circuit( "async" ) )  MX_1 (  ENBLB  ,  SUMA_[1]  ,  SUMB_[1]  ,  SUM[1]  ,   { VDD,VSS}    );
DG_MX4_3X1 #( .circuit( "async" ) )  MX_0 (  ENBLB  ,  SUMA_[0]  ,  SUMB_[0]  ,  SUM[0]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXNORB_3X1_7 (  A[7]  ,  B[7]  ,  C[7]  ,  SUMA_[7]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXNORB_3X1_6 (  A[6]  ,  B[6]  ,  C[6]  ,  SUMA_[6]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXNORB_3X1_5 (  A[5]  ,  B[5]  ,  C[5]  ,  SUMA_[5]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXNORB_3X1_4 (  A[4]  ,  B[4]  ,  C[4]  ,  SUMA_[4]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXNORB_3X1_3 (  A[3]  ,  B[3]  ,  C[3]  ,  SUMA_[3]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXNORB_3X1_2 (  A[2]  ,  B[2]  ,  C[2]  ,  SUMA_[2]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXNORB_3X1_1 (  A[1]  ,  B[1]  ,  C[1]  ,  SUMA_[1]  ,   { VDD,VSS}    );
DG_EXNOR1_3X1 #( .circuit( "async" ) )  EXNORB_3X1_0 (  A[0]  ,  B[0]  ,  C[0]  ,  SUMA_[0]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  EXOR_7 (  A[7]  ,  B[7]  ,  SUMB_[7]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  EXOR_6 (  A[6]  ,  B[6]  ,  SUMB_[6]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  EXOR_5 (  A[5]  ,  B[5]  ,  SUMB_[5]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  EXOR_4 (  A[4]  ,  B[4]  ,  SUMB_[4]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  EXOR_3 (  A[3]  ,  B[3]  ,  SUMB_[3]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  EXOR_2 (  A[2]  ,  B[2]  ,  SUMB_[2]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  EXOR_1 (  A[1]  ,  B[1]  ,  SUMB_[1]  ,   { VDD,VSS}    );
DG_EXOR1_2X1 #( .circuit( "async" ) )  EXOR_0 (  A[0]  ,  B[0]  ,  SUMB_[0]  ,   { VDD,VSS}    );
DG_BUF8_1X1 #( .circuit( "async" ) )  INV_0 (  ENBL  ,  ENBLB  ,   { VDD,VSS}    );
DG_MX4_3X1 #( .circuit( "async" ) )  MX_2_7 (  ENBLB  ,  CRYA_[7]  ,  CRYB_[7]  ,  CRY[7]  ,   { VDD,VSS}    );
DG_MX4_3X1 #( .circuit( "async" ) )  MX_2_6 (  ENBLB  ,  CRYA_[6]  ,  CRYB_[6]  ,  CRY[6]  ,   { VDD,VSS}    );
DG_MX4_3X1 #( .circuit( "async" ) )  MX_2_5 (  ENBLB  ,  CRYA_[5]  ,  CRYB_[5]  ,  CRY[5]  ,   { VDD,VSS}    );
DG_MX4_3X1 #( .circuit( "async" ) )  MX_2_4 (  ENBLB  ,  CRYA_[4]  ,  CRYB_[4]  ,  CRY[4]  ,   { VDD,VSS}    );
DG_MX4_3X1 #( .circuit( "async" ) )  MX_2_3 (  ENBLB  ,  CRYA_[3]  ,  CRYB_[3]  ,  CRY[3]  ,   { VDD,VSS}    );
DG_MX4_3X1 #( .circuit( "async" ) )  MX_2_2 (  ENBLB  ,  CRYA_[2]  ,  CRYB_[2]  ,  CRY[2]  ,   { VDD,VSS}    );
DG_MX4_3X1 #( .circuit( "async" ) )  MX_2_1 (  ENBLB  ,  CRYA_[1]  ,  CRYB_[1]  ,  CRY[1]  ,   { VDD,VSS}    );
DG_MX4_3X1 #( .circuit( "async" ) )  MX_2_0 (  ENBLB  ,  CRYA_[0]  ,  CRYB_[0]  ,  CRY[0]  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  EXOR_2_7 (  A[7]  ,  B[7]  ,  CRYB_[7]  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  EXOR_2_6 (  A[6]  ,  B[6]  ,  CRYB_[6]  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  EXOR_2_5 (  A[5]  ,  B[5]  ,  CRYB_[5]  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  EXOR_2_4 (  A[4]  ,  B[4]  ,  CRYB_[4]  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  EXOR_2_3 (  A[3]  ,  B[3]  ,  CRYB_[3]  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  EXOR_2_2 (  A[2]  ,  B[2]  ,  CRYB_[2]  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  EXOR_2_1 (  A[1]  ,  B[1]  ,  CRYB_[1]  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  EXOR_2_0 (  A[0]  ,  B[0]  ,  CRYB_[0]  ,   { VDD,VSS}    );
DG_NAB_AC_BC #( .circuit( "async" ) )  N_AB_AC_BC_7 (  A[7]  ,  B[7]  ,  C[7]  ,  CRYA_[7]  ,   { VDD,VSS}    );
DG_NAB_AC_BC #( .circuit( "async" ) )  N_AB_AC_BC_6 (  A[6]  ,  B[6]  ,  C[6]  ,  CRYA_[6]  ,   { VDD,VSS}    );
DG_NAB_AC_BC #( .circuit( "async" ) )  N_AB_AC_BC_5 (  A[5]  ,  B[5]  ,  C[5]  ,  CRYA_[5]  ,   { VDD,VSS}    );
DG_NAB_AC_BC #( .circuit( "async" ) )  N_AB_AC_BC_4 (  A[4]  ,  B[4]  ,  C[4]  ,  CRYA_[4]  ,   { VDD,VSS}    );
DG_NAB_AC_BC #( .circuit( "async" ) )  N_AB_AC_BC_3 (  A[3]  ,  B[3]  ,  C[3]  ,  CRYA_[3]  ,   { VDD,VSS}    );
DG_NAB_AC_BC #( .circuit( "async" ) )  N_AB_AC_BC_2 (  A[2]  ,  B[2]  ,  C[2]  ,  CRYA_[2]  ,   { VDD,VSS}    );
DG_NAB_AC_BC #( .circuit( "async" ) )  N_AB_AC_BC_1 (  A[1]  ,  B[1]  ,  C[1]  ,  CRYA_[1]  ,   { VDD,VSS}    );
DG_NAB_AC_BC #( .circuit( "async" ) )  N_AB_AC_BC_0 (  A[0]  ,  B[0]  ,  C[0]  ,  CRYA_[0]  ,   { VDD,VSS}    );
endmodule