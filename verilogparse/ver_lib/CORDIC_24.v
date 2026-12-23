`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/CORDIC_24.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/CORDIC_24.sym

module CORDIC_24 #(
  parameter circuit = "subcirc"
)
(
  input wire [35:0] FRQ,
  input wire INIT,
  input wire CLK,
  output wire [23:0] X,
  output wire [23:0] Y,
  input wire VDD,VSS
);
wire [23:0] ACM ;

ACCUM6 #( .circuit( "subcirc" ) )  ACCM0 (  FRQ[35:0]   ,  INIT  ,  CLK  ,  ACM[23:0]   ,   { VDD,VSS}    );
CORDIC6 #( .circuit( "subcirc" ) )  QD_DDFS (  ACM[23:0]   ,  INIT  ,  CLK  ,  X[23:0]   ,  Y[23:0]   ,   { VDD,VSS}    );
endmodule