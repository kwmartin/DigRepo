`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_ACCUM4.sch

module TST_ACCUM4 #(
  parameter circuit = "subcirc"
)
(
  output wire [19:0] ACM,
  input wire VDD,VSS,
  input wire [35:0] FRQ,
  input wire CLK,
  input wire INIT
);
ACCUM5 #( .circuit( "subcirc" ) )  ACCM0 (  CLK  ,  FRQ[35:0]   ,  INIT  ,  ACM[19:0]   ,   { VDD,VSS}    );
endmodule