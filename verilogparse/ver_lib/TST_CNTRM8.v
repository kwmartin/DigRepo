`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_CNTRM8.sch

module TST_CNTRM8 #(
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
CNTRM8 #( .circuit( "subcirc" ) )  CNTRM8 (  D[7:0]   ,  INIT  ,  CLK  ,  QP[7:0]   ,  QN[7:0]   ,   { VDD,VSS}    );
endmodule