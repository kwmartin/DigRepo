`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CSA24_A2_NEGE.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/CSA24_A2_NEGE.sym

module CSA24_A2_NEGE
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [23:0] A,
  input wire [23:0] B,
  output wire [24:0] CRY,
  input wire [23:0] C,
  input wire ENBL,
  output wire [24:0] SUM,
  input wire VDD,VSS
);
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_0 (  SUM[23]  ,  SUM[24]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_1 (  ENBL  ,  CRY[0]  ,   { VDD,VSS}    );
CSA8S_A2_NEGE #( .circuit( "async" ) )  CSSLC0 (  A[23:16]   ,  B[23:16]   ,  CRY[24:17]   ,  C[23:16]   ,  ENBL  ,  SUM[23:16]   ,   { VDD,VSS}    );
CSA8S_A3_NEGE #( .circuit( "async" ) )  CSSCLC2 (  A[7:0]   ,  B[7:0]   ,  CRY[8:1]   ,  C[7:0]   ,  ENBL  ,  SUM[7:0]   ,   { VDD,VSS}    );
CSA8S_A2_NEGE #( .circuit( "async" ) )  CSSLC1 (  A[15:8]   ,  B[15:8]   ,  CRY[16:9]   ,  C[15:8]   ,  ENBL  ,  SUM[15:8]   ,   { VDD,VSS}    );
endmodule