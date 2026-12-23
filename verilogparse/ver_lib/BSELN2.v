`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/BSELN2.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/BSELN2.sym

module BSELN2
#(
  parameter spiceprefix = X,
  parameter circuit = "async"
)
(
  input wire S1,
  input wire D1,
  input wire S2,
  input wire D2,
  output wire OUT,
  input wire VDD,VSS
);
wire N1 ;
wire N2 ;

DG_NAND1_2X1 #( .circuit( "async" ) )  NA1 (  S1  ,  D1  ,  N1  ,   { VDD,VSS}    );
DG_NAND1_2X1 #( .circuit( "async" ) )  NA2 (  S2  ,  D2  ,  N2  ,   { VDD,VSS}    );
DG_AND2_2X1 #( .circuit( "async" ) )  ANO (  N1  ,  N2  ,  OUT  ,   { VDD,VSS}    );
endmodule