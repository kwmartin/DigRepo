`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/LOOK_UP_X0C24.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/LOOK_UP_X0C24.sym

module LOOK_UP_X0C24
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [3:0] SL,
  input wire INIT,
  input wire CLK,
  output wire [23:0] O,
  input wire VDD,VSS
);
wire [23:0] D8_ ;
wire [23:0] D7_ ;
wire [23:0] D6_ ;
wire [23:0] D4_ ;
wire [23:0] D10_ ;
wire [23:0] D2_ ;
wire [23:0] D0_ ;
wire [23:0] D15_ ;
wire CLKB ;
wire [23:0] M ;
wire [23:0] D5_ ;
wire [23:0] D13_ ;
wire [23:0] D3_ ;
wire [23:0] D11_ ;
wire [23:0] D9_ ;
wire [23:0] D1_ ;
wire [23:0] D14_ ;
wire [23:0] D12_ ;

DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_0 (  CLK  ,  CLKB  ,   { VDD,VSS}    );
COEFFS_X0C24 #( .circuit( "async" ) )  X2 (  D15_[23:0]   ,  D14_[23:0]   ,  D13_[23:0]   ,  D12_[23:0]   ,  D11_[23:0]   ,  D10_[23:0]   ,  D9_[23:0]   ,  D8_[23:0]   ,  D7_[23:0]   ,  D6_[23:0]   ,  D5_[23:0]   ,  D4_[23:0]   ,  D3_[23:0]   ,  D2_[23:0]   ,  D1_[23:0]   ,  D0_[23:0]   ,   { VDD,VSS}    );
KM_MX_16X24 #( .circuit( "async" ) )  X1 (  SL[3:0]   ,  D15_[23:0]   ,  D14_[23:0]   ,  D13_[23:0]   ,  D12_[23:0]   ,  D11_[23:0]   ,  D10_[23:0]   ,  D9_[23:0]   ,  D8_[23:0]   ,  D7_[23:0]   ,  D6_[23:0]   ,  D5_[23:0]   ,  D4_[23:0]   ,  D3_[23:0]   ,  D2_[23:0]   ,  D1_[23:0]   ,  D0_[23:0]   ,  M[23:0]   ,   { VDD,VSS}    );
KM_RGE24 #( .circuit( "sync" ) )  RG1 (  M[23:0]   ,  INIT  ,  CLKB  ,  O[23:0]   ,   { VDD,VSS}    );
endmodule