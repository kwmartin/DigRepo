`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_CORDIC3.sch

module TST_CORDIC3 #(
  parameter circuit = "subcirc"
)
(
  output wire [20:0] X0_,
  output wire [20:0] Y0_,
  input wire VDD,VSS,
  input wire [35:0] FRQ,
  input wire CLK,
  input wire INIT
);
wire [19:0] ACM ;

ACCUM5 #( .circuit( "subcirc" ) )  ACCM0 (  CLK  ,  FRQ[35:0]   ,  INIT  ,  ACM[19:0]   ,   { VDD,VSS}    );
CORDIC5 #( .circuit( "subcirc" ) )  X1 (  ACM[19:0]   ,  INIT  ,  CLK  ,  X0_[20:0]   ,  Y0_[20:0]   ,   { VDD,VSS}    );
endmodule