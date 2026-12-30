`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_QD_DDFS6B.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_QD_DDFS6B.sym

module KM_QD_DDFS6B
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [1:4] CLK,
  output wire [20:0] COS,
  input wire [33:0] FRQ,
  input wire INIT,
  output wire [20:0] SIN,
  input wire VDD,VSS
);
wire [17:0] CSADDR ;
wire [17:0] SNADDR ;

KM_QDACCUM6 #( .circuit( "subcirc" ) )  ACCM0 (  CLK[1]  ,  FRQ[33:0]   ,  INIT  ,  CSADDR[17:0]   ,  SNADDR[17:0]   ,   { VDD,VSS}    );
KM_QD_GNRT6B #( .circuit( "async" ) )  QD_GNRT (  SNADDR[17:0]   ,  CSADDR[17:0]   ,  INIT  ,  CLK[1:4]   ,  COS[20:0]   ,  SIN[20:0]   ,   { VDD,VSS}    );
endmodule