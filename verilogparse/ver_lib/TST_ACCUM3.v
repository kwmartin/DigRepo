`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_ACCUM3.sch

module TST_ACCUM3 #(
  parameter circuit = "subcirc"
)
(
  output wire [17:0] QD_,
  output wire [17:0] RL_,
  input wire VDD,VSS,
  input wire [33:0] FRQ,
  input wire CLK,
  input wire INIT
);
M1M_QDACCUM5 #( .circuit( "subcirc" ) )  ACCM0 (  CLK  ,  FRQ[33:0]   ,  INIT  ,  QD_[17:0]   ,  RL_[17:0]   ,   { VDD,VSS}    );
.include "/home/martin/.xschem/std28_lib/spice/sym/bus_drive.sp"
endmodule