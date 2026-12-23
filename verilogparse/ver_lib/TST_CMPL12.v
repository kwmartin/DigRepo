`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_CMPL12.sch

`timescale 1ps / 1fs
module TST_CMPL12 #(
  parameter circuit = "subcirc"
)
(
  output wire [11:0] OUT,
  input wire [11:0] IN,
  input wire INVRT,
  input wire VDD,VSS
);
KM_CMPL12  X1 (  INVRT  ,  IN[11:0]   ,  OUT[11:0]   ,   { VDD,VSS}    );
// asynchronous //

endmodule