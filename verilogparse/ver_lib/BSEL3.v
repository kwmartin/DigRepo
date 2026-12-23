`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/BSEL3.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/BSEL3.sym

module BSEL3
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire S1,
  input wire D1,
  input wire S2,
  input wire D2,
  input wire S3,
  input wire D3,
  output wire OUT,
  input wire VDD,VSS
);
wire N1 ;
wire N2 ;
wire N3 ;

DG_NAND1_2X1 #( .circuit( "async" ) )  NA1 (  S1  ,  D1  ,  N1  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  NA2 (  S2  ,  D2  ,  N2  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  NA3 (  S3  ,  D3  ,  N3  ,   { VDD,VSS}    );
DG_NAND1_3X1 #( .circuit( "async" ) )  NAO (  N1  ,  N2  ,  N3  ,  OUT  ,   { VDD,VSS}    );
endmodule