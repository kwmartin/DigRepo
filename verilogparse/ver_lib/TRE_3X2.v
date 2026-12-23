`include "TECH_DIG.inc"

// sch_path: /home/martin/IC_Design/Testbenches/NgSpice/SimLib/diglib28/sym/TRE_3X2.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/diglib28/sym/TRE_3X2.sym

module TRE_3X2 #(
  parameter circuit = "subcirc"
)
(
  input wire T,
  input wire R,
  input wire CLK,
  output wire QP,
  output wire QN,
  input wire VDD,VSS
);
endmodule