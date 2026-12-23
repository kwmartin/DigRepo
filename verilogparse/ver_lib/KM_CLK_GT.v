`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_CLK_GT.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_CLK_GT.sym

module KM_CLK_GT
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire CIP,CIN,
  output wire COP,CON,
  input wire INIT,
  input wire RUN,
  input wire VDD,VSS
);
wire PDN ;
wire PDP ;
wire CBN ;
wire CBP ;
wire D1N ;
wire D1P ;

DG_DR_4X2 #( .circuit( "sync" ) )  DR1 (  RUN  ,  INIT  ,  CIP  ,  CIN  ,  D1P  ,  D1N  ,   { VDD,VSS}    );
DG_DR_4X2 #( .circuit( "sync" ) )  DR2 (  D1P  ,  INIT  ,  CIP  ,  CIN  ,  PDN  ,  PDP  ,   { VDD,VSS}    );
DG_DIFF_BFR #( .circuit( "async" ) )  BFR2 (  CBP  ,  CBN  ,  COP  ,  CON  ,   { VDD,VSS}    );
ENBL_BFRC #( .circuit( "async" ) )  BFR1 (   CIP, CIN    ,   PDN, PDP    ,   CBP, CBN    ,   { VDD,VSS}    );
endmodule