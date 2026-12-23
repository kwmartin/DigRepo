`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CSADDR24P6.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/CSADDR24P6.sym

module CSADDR24P6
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
wire Z0 ;
wire ENBC ;

DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_0 (  SUM[23]  ,  SUM[24]  ,   { VDD,VSS}    );
CSSLCD #( .circuit( "async" ) )  CSSLC2 (  A[23:16]   ,  B[23:16]   ,  CRY[24:17]   ,   { Z0,C[23],C[22],C[21],C[20],C[19],C[18],C[17]}    ,  ENBC  ,  SUM[23:16]   ,   { VDD,VSS}    );
CSSLCD #( .circuit( "async" ) )  CSSLC3 (  A[15:8]   ,  B[15:8]   ,  CRY[16:9]   ,  C[16:9]   ,  ENBC  ,  SUM[15:8]   ,   { VDD,VSS}    );
CSSLCD #( .circuit( "async" ) )  CSSLC4 (  A[7:0]   ,  B[7:0]   ,  CRY[8:1]   ,  C[8:1]   ,  ENBC  ,  SUM[7:0]   ,   { VDD,VSS}    );
DG_TILO #( .circuit( "async" ) )  TILO0 (  Z0  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_1 (  Z0  ,  CRY[0]  ,   { VDD,VSS}    );
DG_BUF16_1X1 #( .circuit( "async" ) )  BUF_2 (  ENBL  ,  ENBC  ,   { VDD,VSS}    );
endmodule