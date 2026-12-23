`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_CNTR8D.sch

module TST_CNTR8D #(
  parameter circuit = "subcirc"
)
(
  output wire [7:0] QP,
  output wire [7:0] QN,
  output wire LD,
  input wire CLK,
  input wire VDD,VSS,
  input wire INIT,
  input wire [7:0] D
);
KM_CNTR8D #( .circuit( "subcirc" ) )  X1 (  D[7:0]   ,  INIT  ,  CLK  ,  LD  ,  QN[7:0]   ,  QP[7:0]   ,   { VDD,VSS}    );
endmodule