`include "TECH_DIG.inc"

// sch_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sch/LOOK_UP_X0C.sch
// sym_path: /home/martin/.xschem/verilogParse/lib/std28_lib/km_lib/sym/LOOK_UP_X0C.sym

module LOOK_UP_X0C
#(
  parameter spiceprefix = X,
  parameter circuit = "subcirc"
)
(
  input wire [3:0] SL,
  input wire INIT,
  input wire CLK,
  output wire [19:0] O,
  input wire VDD,VSS
);
wire [19:0] D8_ ;
wire [19:0] D6_ ;
wire [19:0] D4_ ;
wire [19:0] D10_ ;
wire [19:0] D2_ ;
wire [19:0] D0_ ;
wire [19:0] D15_ ;
wire CLKB ;
wire [19:0] M ;
wire [19:0] D5_ ;
wire [19:0] D13_ ;
wire [19:0] D3_ ;
wire [19:0] D11_ ;
wire [19:0] D9_ ;
wire [19:0] D7_ ;
wire [19:0] D1_ ;
wire [19:0] D14_ ;
wire [19:0] D12_ ;

DG_BUF20_1X1 #( .circuit( "async" ) )  BUF_0 (  CLK  ,  CLKB  ,   { VDD,VSS}    );
COEFFS_X0C #( .circuit( "async" ) )  X2 (  D15_[19:0]   ,  D14_[19:0]   ,  D13_[19:0]   ,  D12_[19:0]   ,  D11_[19:0]   ,  D10_[19:0]   ,  D9_[19:0]   ,  D8_[19:0]   ,  D7_[19:0]   ,  D6_[19:0]   ,  D5_[19:0]   ,  D4_[19:0]   ,  D3_[19:0]   ,  D2_[19:0]   ,  D1_[19:0]   ,  D0_[19:0]   ,   { VDD,VSS}    );
KM_MX_16X20 #( .circuit( "async" ) )  X1 (  SL[3:0]   ,  D15_[19:0]   ,  D14_[19:0]   ,  D13_[19:0]   ,  D12_[19:0]   ,  D11_[19:0]   ,  D10_[19:0]   ,  D9_[19:0]   ,  D8_[19:0]   ,  D7_[19:0]   ,  D6_[19:0]   ,  D5_[19:0]   ,  D4_[19:0]   ,  D3_[19:0]   ,  D2_[19:0]   ,  D1_[19:0]   ,  D0_[19:0]   ,  M[19:0]   ,   { VDD,VSS}    );
KM_RGE20 #( .circuit( "sync" ) )  RG1 (  M[19:0]   ,  INIT  ,  CLKB  ,  O[19:0]   ,   { VDD,VSS}    );
endmodule