`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_CORDIC4.sch

module TST_CORDIC4 #(
  parameter circuit = "subcirc"
)
(
  output wire [23:0] X0_,
  output wire [23:0] Y0_,
  input wire VDD,VSS,
  input wire [35:0] FRQ,
  input wire CLK,
  input wire INIT
);
CORDIC_24 #( .circuit( "subcirc" ) )  X1 (  FRQ[35:0]   ,  INIT  ,  CLK  ,  X0_[23:0]   ,  Y0_[23:0]   ,   { VDD,VSS}    );
endmodule