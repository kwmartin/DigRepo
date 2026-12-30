`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_AND8X1.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_AND8X1.sym

module KM_AND8X1
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire [7:0] A,
  output wire OUT,
  input wire VDD,VSS
);
wire N445 ;
wire N447 ;
wire N451 ;
wire N453 ;
wire N455 ;
wire N458 ;
wire N460 ;

DG_NAND2_2X1 #( .circuit( "async" ) )  NAND_0 (  N445  ,  N447  ,  N455  ,   { VDD,VSS}    );
DG_NAND2_2X1 #( .circuit( "async" ) )  NAND_1 (  N451  ,  N453  ,  N458  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR_2 (  N455  ,  N458  ,  N460  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR_3 (  A[7]  ,  A[6]  ,  N445  ,   { VDD,VSS}    );
DG_BUF8_1X1 #( .circuit( "async" ) )  BUF_4 (  N460  ,  OUT  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR_5 (  A[5]  ,  A[4]  ,  N447  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR_6 (  A[3]  ,  A[2]  ,  N451  ,   { VDD,VSS}    );
DG_NOR2_2X1 #( .circuit( "async" ) )  NOR_7 (  A[1]  ,  A[0]  ,  N453  ,   { VDD,VSS}    );
endmodule