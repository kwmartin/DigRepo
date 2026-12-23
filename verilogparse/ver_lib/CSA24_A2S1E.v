`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CSA24_A2S1E.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/CSA24_A2S1E.sym

module CSA24_A2S1E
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
wire H0 ;
wire ENBC ;

DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_0 (  SUM[23]  ,  SUM[24]  ,   { VDD,VSS}    );
CSA8S_A2S1EM1 #( .circuit( "async" ) )  CSSLC2 (  A[23:16]   ,  B[23:16]   ,  CRY[24:17]   ,  C[23:16]   ,  ENBC  ,  SUM[23:16]   ,   { VDD,VSS}    );
CSA8S_A2S1EM1 #( .circuit( "async" ) )  CSSLC3 (  A[15:8]   ,  B[15:8]   ,  CRY[16:9]   ,  C[15:8]   ,  ENBC  ,  SUM[15:8]   ,   { VDD,VSS}    );
CSA8S_A2S1EM1 #( .circuit( "async" ) )  CSSLC4 (  A[7:0]   ,  B[7:0]   ,  CRY[8:1]   ,  C[7:0]   ,  ENBC  ,  SUM[7:0]   ,   { VDD,VSS}    );
DG_TIHI #( .circuit( "async" ) )  TIHI0 (  H0  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_1 (  H0  ,  CRY[0]  ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  BUF_2 (  ENBL  ,  ENBC  ,   { VDD,VSS}    );
endmodule