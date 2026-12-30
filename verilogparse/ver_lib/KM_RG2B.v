`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_RG2B.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_RG2B.sym

module KM_RG2B
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [1:0] D,
  input wire INIT,
  input wire CLK,
  output wire [1:0] QP,
  input wire VDD,VSS
);
DG_RG_3X1 #( .circuit( "sync" ) )  RG_1 (  D[1]  ,  INIT  ,  CLK  ,  QP[1]  ,   { VDD,VSS}    );
DG_RG_3X1 #( .circuit( "sync" ) )  RG_0 (  D[0]  ,  INIT  ,  CLK  ,  QP[0]  ,   { VDD,VSS}    );
endmodule