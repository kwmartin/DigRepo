`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_INC4.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_INC4.sym

module KM_INC4
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [3:0] A,
  input wire CI,
  output wire [3:0] S,
  output wire CO,
  output wire PN,
  input wire VDD,VSS
);
wire NOR_4 ;
wire NAND_1 ;
wire NAND_2 ;
wire NAND_3 ;
wire NAND_6 ;
wire NAND_7 ;
wire A0N ;
wire A1N ;
wire A2N ;
wire A3N ;
wire N242 ;
wire N252 ;
wire CIN ;
wire N277 ;
wire N291 ;
wire N315 ;
wire N316 ;

DG_MXN1_3X1 #( .circuit( "async" ) )  MXN0 (  CIN  ,  A0N  ,  A[0]  ,  S[0]  ,   { VDD,VSS}    );
DG_MXN1_3X1 #( .circuit( "async" ) )  MXN1 (  NAND_1  ,  A1N  ,  A[1]  ,  S[1]  ,   { VDD,VSS}    );
DG_MXN1_3X1 #( .circuit( "async" ) )  MXN2 (  NAND_2  ,  A2N  ,  A[2]  ,  S[2]  ,   { VDD,VSS}    );
DG_MXN1_3X1 #( .circuit( "async" ) )  MXN3 (  NAND_3  ,  A3N  ,  A[3]  ,  S[3]  ,   { VDD,VSS}    );
DG_NOR1_2X1 #( .circuit( "async" ) )  NOR3 (  A1N  ,  A2N  ,  N242  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV1 (  CI  ,  CIN  ,   { VDD,VSS}    );
DG_NOR1_2X1 #( .circuit( "async" ) )  NOR2 (  A0N  ,  A1N  ,  N252  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  NAND2 (  CI  ,  N252  ,  NAND_2  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  NAND1 (  CI  ,  N277  ,  NAND_1  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV2 (  A0N  ,  N277  ,   { VDD,VSS}    );
DG_NAND2_3X1 #( .circuit( "async" ) )  NAND3 (  CI  ,  N291  ,  N242  ,  NAND_3  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV3 (  A0N  ,  N291  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV4 (  A[0]  ,  A0N  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV5 (  A[1]  ,  A1N  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV6 (  A[2]  ,  A2N  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV7 (  A[3]  ,  A3N  ,   { VDD,VSS}    );
DG_NOR1_2X1 #( .circuit( "async" ) )  NOR5 (  A2N  ,  A3N  ,  N315  ,   { VDD,VSS}    );
DG_NOR1_2X1 #( .circuit( "async" ) )  NOR4 (  A0N  ,  A1N  ,  N316  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  NAND5 (  N316  ,  N315  ,  PN  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  NAND6 (  A[0]  ,  A[1]  ,  NAND_6  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  NAND7 (  A[2]  ,  A[3]  ,  NAND_7  ,   { VDD,VSS}    );
DG_NOR2_3X1  NOR0 (  CIN  ,  NAND_6  ,  NAND_7  ,  NOR_4  ,   { VDD,VSS}    );
DG_BUF8_1X1 #( .circuit( "async" ) )  BUF0 (  NOR_4  ,  CO  ,   { VDD,VSS}    );
endmodule