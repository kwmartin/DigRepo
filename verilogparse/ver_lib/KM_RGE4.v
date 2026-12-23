`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/KM_RGE4.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/KM_RGE4.sym

module KM_RGE4
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [3:0] D,
  input wire INIT,
  input wire CLK,
  output wire [3:0] QP,
  input wire VDD,VSS
);
wire CLKB ;

DG_REG_3X1 #( .circuit( "sync" ) )  REG_3 (  D[3]  ,  INIT  ,  CLKB  ,  QP[3]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_2 (  D[2]  ,  INIT  ,  CLKB  ,  QP[2]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_1 (  D[1]  ,  INIT  ,  CLKB  ,  QP[1]  ,   { VDD,VSS}    );
DG_REG_3X1 #( .circuit( "sync" ) )  REG_0 (  D[0]  ,  INIT  ,  CLKB  ,  QP[0]  ,   { VDD,VSS}    );
DG_BUF6_1X1 #( .circuit( "async" ) )  BUF_0 (  CLK  ,  CLKB  ,   { VDD,VSS}    );
endmodule