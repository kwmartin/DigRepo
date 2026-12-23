`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_RGE1.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_RGE1.sym

module KM_RGE1
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire D,
  input wire INIT,
  input wire CLK,
  output wire QP,
  input wire VDD,VSS
);
DG_REG_3X1 #( .circuit( "sync" ) )  REG (  D  ,  INIT  ,  CLK  ,  QP  ,   { VDD,VSS}    );
endmodule