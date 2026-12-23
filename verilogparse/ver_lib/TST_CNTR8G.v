`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_CNTR8G.sch

module TST_CNTR8G #(
  parameter circuit = "subcirc"
)
(
  output wire [7:0] QP,
  output wire [7:0] QN,
  input wire CLK,
  input wire VDD,VSS,
  input wire INIT,
  input wire [7:0] D
);
CNTR8G #( .circuit( "subcirc" ) )  CNTR8 (  D[7:0]   ,  INIT  ,  CLK  ,  QP[7:0]   ,  QN[7:0]   ,   { VDD,VSS}    );
endmodule