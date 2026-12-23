`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_tb_lib/sch/TST_OSC_GF2.sch

module TST_OSC_GF2 #(
  parameter circuit = "subcirc"
)
(
  output wire [0:3] PHBN,
  output wire [0:3] PHBP,
  output wire QP,QN,
  output wire RP,RN,
  output wire OP,ON,
  input wire INIT,
  input wire VDDA,VSSA,
  input wire VOSC
);
KM_OSCD_GF #( .circuit( "analog" ) )  OSC (  VOSC  ,  INIT  ,  PHBP[0:3]   ,  PHBN[0:3]   ,   RP, RN    ,   QP, QN    ,   OP, ON    ,   VDDA, VSSA    );
endmodule