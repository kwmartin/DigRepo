`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_RGE3.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_RGE3.sym

module KM_RGE3
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [2:0] D,
  input wire INIT,
  input wire CLK,
  output wire [2:0] QP,
  input wire VDD,VSS
);
wire CLKB ;

DG_REG_3X1 #( .circuit( "sync" ) )  REG_2 (  D[2]  ,  INIT  ,  CLKB  ,  QP[2]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_1 (  D[1]  ,  INIT  ,  CLKB  ,  QP[1]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_0 (  D[0]  ,  INIT  ,  CLKB  ,  QP[0]  ,   { VDD,VSS}    );
DG_BUF4_1X1 #( .circuit( "async" ) )  BUF_0 (  CLK  ,  CLKB  ,   { VDD,VSS}    );
endmodule