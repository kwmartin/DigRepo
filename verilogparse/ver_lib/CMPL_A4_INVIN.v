`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CMPL.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/CMPL_A4_INVIN.sym

module CMPL_A4_INVIN
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire INVIN,
  input wire [3:0] A,
  output wire INVON,
  output wire [3:0] S,
  input wire VDD,VSS
);
wire INVI ;
wire NAND_0 ;
wire NAND_1 ;
wire NAND_2 ;
wire NAND_3 ;
wire A0N ;
wire A1N ;
wire A2N ;
wire A3N ;
wire N151 ;
wire N152 ;
wire N242 ;
wire N252 ;
wire N277 ;
wire N291 ;

DG_NOR1_2X1 #( .circuit( "async" ) )  NOR1 (  A[2]  ,  A[3]  ,  N151  ,   { VDD,VSS}    );
DG_NOR1_2X1 #( .circuit( "async" ) )  NOR0 (  A[0]  ,  A[1]  ,  N152  ,   { VDD,VSS}    );
DG_NAND1_3X1 #( .circuit( "async" ) )  NAND0 (  INVIN  ,  N152  ,  N151  ,  NAND_0  ,   { VDD,VSS}    );
DG_MXN1_3X1 #( .circuit( "async" ) )  MXN0 (  INVI  ,  A[0]  ,  A0N  ,  S[0]  ,   { VDD,VSS}    );
DG_MXN1_3X1 #( .circuit( "async" ) )  MXN1 (  NAND_1  ,  A[1]  ,  A1N  ,  S[1]  ,   { VDD,VSS}    );
DG_MXN1_3X1 #( .circuit( "async" ) )  MXN2 (  NAND_2  ,  A[2]  ,  A2N  ,  S[2]  ,   { VDD,VSS}    );
DG_MXN1_3X1 #( .circuit( "async" ) )  MXN3 (  NAND_3  ,  A[3]  ,  A3N  ,  S[3]  ,   { VDD,VSS}    );
DG_NOR1_2X1 #( .circuit( "async" ) )  NOR3 (  A[1]  ,  A[2]  ,  N242  ,   { VDD,VSS}    );
DG_INV4_1X1 #( .circuit( "async" ) )  INV1 (  INVIN  ,  INVI  ,   { VDD,VSS}    );
DG_NOR1_2X1 #( .circuit( "async" ) )  NOR2 (  A[0]  ,  A[1]  ,  N252  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  NAND2 (  INVIN  ,  N252  ,  NAND_2  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  NAND1 (  INVIN  ,  N277  ,  NAND_1  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV2 (  A[0]  ,  N277  ,   { VDD,VSS}    );
DG_INV8_1X1 #( .circuit( "async" ) )  INV0 (  NAND_0  ,  INVON  ,   { VDD,VSS}    );
DG_NAND1_3X1 #( .circuit( "async" ) )  NAND3 (  INVIN  ,  N291  ,  N242  ,  NAND_3  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV3 (  A[0]  ,  N291  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV4 (  A[0]  ,  A0N  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV5 (  A[1]  ,  A1N  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV6 (  A[2]  ,  A2N  ,   { VDD,VSS}    );
DG_INV2_1X1 #( .circuit( "async" ) )  INV7 (  A[3]  ,  A3N  ,   { VDD,VSS}    );
endmodule