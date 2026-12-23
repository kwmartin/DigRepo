`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_INC2.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_INC2.sym

module KM_INC2
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [1:0] A,
  input wire CI,
  output wire [1:0] S,
  output wire CO,
  output wire PN,
  input wire VDD,VSS
);
wire NOR_1 ;
wire NAND_1 ;
wire A0N ;
wire A1N ;
wire CIN ;

DG_MXN1_3X1 #( .circuit( "async" ) )  MXN0 (  CIN  ,  A0N  ,  A[0]  ,  S[0]  ,   { VDD,VSS}    );
DG_MXN1_3X1 #( .circuit( "async" ) )  MXN1 (  NAND_1  ,  A1N  ,  A[1]  ,  S[1]  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV1 (  CI  ,  CIN  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  NAND1 (  CI  ,  A[0]  ,  NAND_1  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV4 (  A[0]  ,  A0N  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV5 (  A[1]  ,  A1N  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  NAND5 (  A[0]  ,  A[1]  ,  PN  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  AND2 (  CI  ,  NOR_1  ,  CO  ,   { VDD,VSS}    );
DG_NOR1_2X1 #( .circuit( "async" ) )  NOR3 (  A0N  ,  A1N  ,  NOR_1  ,   { VDD,VSS}    );
endmodule