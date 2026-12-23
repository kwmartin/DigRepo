`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_DVD16.sch

module TST_DVD16 #(
  parameter circuit = "subcirc"
)
(
  output wire [0:7] CLN,
  output wire [0:7] CLP,
  input wire VDD,VSS,
  input wire CLK,
  input wire INIT
);
KM_DVD16 #( .circuit( "sync" ) )  DVD (  VDD  ,  INIT  ,  CLK  ,   { CLP[0],CLP[1],CLP[2],CLP[3],CLP[4],CLP[5],CLP[6],CLP[7],CLN[0],CLN[1],CLN[2],CLN[3],CLN[4],CLN[5],CLN[6],CLN[7]}    ,   { VDD,VSS}    );
endmodule